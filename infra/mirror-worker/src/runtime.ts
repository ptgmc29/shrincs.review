/**
 * Shared runtime helpers for both the 6-hour AWS Lambda (`infra/lambdas/mirror-sync`) and the operator CLI
 * (`scripts/ops/mirror-sync.ts`):
 *  - Loads active pins & derives live `accepted` findings from repo content + `/api/v1/snapshot`
 *  - Paginates GitHub mirror issues/PRs and executes F4/F5-safe REST operations with secondary rate-limit handling
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import {
  conflictedAccountIds,
  deriveFinding,
  escalationClosedFromSnapshot,
  extractMirrorFindingIds,
  findingBelongsToMirror,
  hasUnverifiedExecutionCaveat,
  loadGovernance,
  loadPolicy,
  loadRepo,
  mirrorPinKeys,
  parseFrontMatter,
  requireFinalAutoReviewFromSnapshot,
  type DeriveContext,
  type FindingBundle,
  type MirrorsConfig,
  type PinFrontMatter,
} from "../../../checker/src/index.ts";
import {
  extractMirrorProposalSlug,
  isCuratedMirrorIssue,
  type AcceptedFindingForMirror,
  type ExistingMirrorIssue,
  type MirrorGitHubAdapter,
  type SyncTargetPin,
} from "./sync.ts";

const MIRROR_BOT_LOGIN_RE = /^shrincs-mirror-bot(?:\[bot\])?$/i;

/** Only mirror-bot authored items may contribute mirror finding/proposal markers. */
export function isMirrorBotAuthor(login: string | null | undefined): boolean {
  return typeof login === "string" && MIRROR_BOT_LOGIN_RE.test(login.trim());
}

const SEV_ORDER: Record<string, number> = {
  critical: 0,
  high: 1,
  medium: 2,
  low: 3,
  informational: 4,
};

export interface PublicSnapshotData {
  generated_at?: string;
  require_final_auto_review?: boolean;
  escalations_closed?: unknown;
  leases?: Array<{
    issued_at?: string;
    reserved_ids?: unknown[];
  }>;
  designations?: Array<{
    object: string;
    verdict: string;
    severity: string | null;
    effect: string;
    status?: string;
    confirmed_by?: string | null;
    confirmed?: boolean;
    finding_hash?: string | null;
    duplicate_of?: string | null;
    confidence?: number;
    reasoning?: string;
    advisory?: boolean;
    prover_verification?: { at?: string } | null;
    prover_verified_by?: string | null;
    prover_verified?: boolean;
    proof_related?: boolean | number;
    at: string;
  }>;
  people?: Array<{ id: number; tier: string }>;
}

export interface CollectMirrorFindingsOptions {
  /**
   * Also include non-terminal findings needing review/confirmation/prover verification
   * (`escalated-review`, `maintainer-decision`, `contested`, `reopened`, prover-gated or provisional `valid`,
   * and swarm-supported `in-review` findings awaiting final auto-review), tagged with `reviewNeeded: true`.
   */
  includeReviewNeeded?: boolean;
}

const REJECTED_DESIGNATION_VERDICTS = new Set(["invalid", "duplicate", "out-of-scope", "trivial"]);
const REVIEW_NEEDED_STATES = new Set(["escalated-review", "maintainer-decision", "contested", "reopened"]);

export function extractSection(body: string, heading: string): string | undefined {
  const re = new RegExp(`^##\\s+${heading}\\s*\\n([\\s\\S]*?)(?=^##\\s+|$(?!\\n))`, "im");
  const m = re.exec(body);
  return m?.[1]?.trim() || undefined;
}

export function loadActivePins(root: string): Map<string, SyncTargetPin> {
  const current = readFileSync(join(root, "baseline", "CURRENT"), "utf8").trim();
  const dirs = [join(root, "baseline", current), join(root, "baseline", "external")];
  const out = new Map<string, SyncTargetPin>();
  for (const dir of dirs) {
    for (const f of readdirSync(dir)) {
      if (!f.startsWith("PIN-") || !f.endsWith(".md")) continue;
      const parsed = parseFrontMatter(readFileSync(join(dir, f), "utf8"));
      const d = parsed.data as unknown as PinFrontMatter;
      if (d.key && d.repo && d.commit) {
        out.set(d.key, { pinKey: d.key, sourceRepo: d.repo, branch: d.branch, commit: d.commit });
      }
    }
  }
  return out;
}

/**
 * Derive all currently `accepted` findings matching any enabled mirror's `pin_key` or `extra_pin_keys`,
 * ordered deterministically by severity (critical -> informational) then newest `FND-*` ID.
 */
export function collectAcceptedFindingsFromSnapshot(
  repoRoot: string,
  cfg: MirrorsConfig,
  snapshot: PublicSnapshotData,
  opts: CollectMirrorFindingsOptions = {},
): AcceptedFindingForMirror[] {
  const repo = loadRepo(repoRoot);
  const policy = loadPolicy(repoRoot);
  const governance = loadGovernance(repoRoot);
  const badgeIds = new Set((governance.badges ?? []).filter((b) => !b.revoked).map((b) => b.id));
  const conflictIds = conflictedAccountIds(governance);
  const tierById = new Map((snapshot.people ?? []).map((p) => [p.id, p.tier]));
  const reviewLeaseIssuedAt = new Map<string, string>();
  for (const l of snapshot.leases ?? []) {
    if (!l || typeof l.issued_at !== "string") continue;
    for (const rid of l.reserved_ids ?? []) {
      if (typeof rid === "string" && rid.startsWith("REV-")) {
        const prev = reviewLeaseIssuedAt.get(rid);
        if (!prev || l.issued_at > prev) reviewLeaseIssuedAt.set(rid, l.issued_at);
      }
    }
  }
  const desigMap = new Map(
    (snapshot.designations ?? []).map((d) => {
      const proofRelated = d.proof_related === true || d.proof_related === 1;
      const proverVerified = Boolean(d.prover_verification?.at ?? d.prover_verified_by ?? d.prover_verified);
      return [
        d.object,
        {
          object: d.object,
          verdict: d.verdict as never,
          severity: d.severity as never,
          effect: d.effect as never,
          confirmed: d.status === "confirmed" || Boolean(d.confirmed_by ?? d.confirmed),
          duplicate_of: d.duplicate_of ?? null,
          finding_hash: d.finding_hash ?? null,
          proof_related: proofRelated,
          prover_verified: proverVerified,
          advisory: d.advisory === true || (proofRelated && !proverVerified),
          confidence: typeof d.confidence === "number" ? d.confidence : undefined,
          unverified_execution: hasUnverifiedExecutionCaveat(d.reasoning),
          at: d.at,
        },
      ] as const;
    }),
  );

  const deriveCtx: DeriveContext = {
    policy,
    now: new Date(),
    people: (id) => ({
      tier: (tierById.get(id) ?? "T1") as never,
      badge: badgeIds.has(id),
      conflicted: conflictIds.has(id),
    }),
    designation: (id) => desigMap.get(id),
    reviewRecordedAt: (reviewId) => reviewLeaseIssuedAt.get(reviewId),
    requireFinalAutoReview: requireFinalAutoReviewFromSnapshot(snapshot),
    escalationClosed: escalationClosedFromSnapshot(snapshot),
  };

  const enabledMirrors = cfg.mirrors.filter((m) => m.enabled);
  const rows: Array<{ sevRank: number; reviewNeededRank: number; item: AcceptedFindingForMirror }> = [];

  for (const b of repo.findings as FindingBundle[]) {
    const id = b.finding.data.id;
    const o = deriveFinding(b, deriveCtx);
    const des = desigMap.get(id);
    let reviewNeeded = false;
    let reviewNeededReason: string | undefined;

    if (o.state !== "accepted") {
      if (!opts.includeReviewNeeded) continue;
      if (des && REJECTED_DESIGNATION_VERDICTS.has(String(des.verdict))) continue;
      if (REVIEW_NEEDED_STATES.has(o.state)) {
        reviewNeeded = true;
        reviewNeededReason =
          o.state === "maintainer-decision"
            ? "awaiting maintainer decision after split review"
            : o.state === "escalated-review"
              ? "escalated review in progress"
              : o.state === "contested"
                ? "contested review awaiting escalation"
                : "reopened for further review";
      } else if (o.state === "in-review" && des && String(des.verdict) === "valid") {
        reviewNeeded = true;
        reviewNeededReason = des.proof_related && !des.prover_verified
          ? "marked valid pending formal prover verification"
          : "marked valid pending maintainer confirmation";
      } else if (o.state === "in-review" && !des && (o.support ?? 0) >= 2 && (o.support ?? 0) > (o.refute ?? 0)) {
        reviewNeeded = true;
        reviewNeededReason = "supported by peer reviews, awaiting final review";
      } else {
        continue;
      }
    }

    const sev = String(o.verified_severity ?? des?.severity ?? b.finding.data.claimed_severity ?? "low");
    const findingPins = [
      ...new Set(
        (b.finding.data.pins ?? [])
          .map((p) => String((p as { pin?: string })?.pin ?? "").replace(/^PIN-(?:R\d+|EXT)-/, ""))
          .filter(Boolean),
      ),
    ];
    if (findingPins.length === 0) continue;

    const targets = ((b.finding.data as { targets?: unknown[] }).targets ?? []).map(String);
    const findingType = String(b.finding.data.finding_type ?? "impl-bug");
    const isMis = Boolean((b.finding.data as { misalignment_origin?: unknown }).misalignment_origin);
    const title = String(b.finding.data.title ?? id);
    const summary = String(b.finding.data.summary ?? b.finding.data.claim ?? "");
    const body = b.finding.body ?? "";

    for (const mirror of enabledMirrors) {
      if (
        !findingBelongsToMirror(
          { pinKeys: findingPins, targets, severity: sev, findingType, misalignment: isMis, title, summary },
          mirror,
          cfg.defaults,
        )
      ) {
        continue;
      }
      const mKeys = new Set(mirrorPinKeys(mirror));
      const matchedPin = findingPins.find((k) => mKeys.has(k)) ?? mirror.pin_key;
      rows.push({
        sevRank: SEV_ORDER[sev] ?? 9,
        reviewNeededRank: reviewNeeded ? 1 : 0,
        item: {
          findingId: id,
          pinKey: matchedPin,
          mirrorKey: mirror.key,
          title: String(b.finding.data.title ?? id),
          severity: sev,
          findingType,
          summary: String(b.finding.data.summary ?? b.finding.data.claim ?? ""),
          whatTextSays: extractSection(body, "What the text says"),
          theIssue: extractSection(body, "The issue"),
          doesItMatter: extractSection(body, "Does it matter"),
          whatWouldFixIt: extractSection(body, "What would fix it"),
          supportingReviews: o.support ?? b.reviews.length,
          misalignment: isMis,
          reviewState: o.state,
          ...(reviewNeeded ? { reviewNeeded: true, reviewNeededReason } : {}),
        },
      });
    }
  }

  rows.sort(
    (a, b) =>
      a.reviewNeededRank - b.reviewNeededRank ||
      a.sevRank - b.sevRank ||
      a.item.findingId.localeCompare(b.item.findingId),
  );
  return rows.map((r) => r.item);
}

export const DEFAULT_MIRROR_BOT_LOGINS = ["shrincs-mirror-bot[bot]"] as const;

export interface GitHubRestAdapterOptions {
  getToken: (mirrorRepo: string) => Promise<string>;
  fetchFn?: typeof fetch;
  apiBase?: string;
  /** Optional git-backed base-branch syncer (used by CLI; Lambda defaults to REST verification). */
  syncBaseBranch?: MirrorGitHubAdapter["syncCleanBaseBranch"];
  /** GitHub logins authorized as the mirror bot (default: `["shrincs-mirror-bot[bot]"]`). */
  botLogins?: readonly string[];
  /** Safety cap on Link-paginated REST listings (fail closed if exceeded). Default 200. */
  maxPages?: number;
}

function isAuthorizedBotLogin(login: string | null | undefined, botLogins: ReadonlySet<string>): boolean {
  if (!login) return false;
  return botLogins.has(login.trim().toLowerCase());
}

function nextLinkUrl(linkHeader: string | null, expectedOrigin: string): string | undefined {
  if (!linkHeader) return undefined;
  for (const part of linkHeader.split(",")) {
    const m = /<([^>]+)>;\s*rel="next"/i.exec(part.trim());
    if (!m) continue;
    const target = new URL(m[1]!, expectedOrigin);
    if (target.origin !== expectedOrigin) {
      throw new Error(`GitHub Link rel="next" origin mismatch (${target.origin} !== ${expectedOrigin})`);
    }
    return target.toString();
  }
  return undefined;
}

export function createGitHubMirrorAdapter(opts: GitHubRestAdapterOptions): MirrorGitHubAdapter {
  const fetchFn = opts.fetchFn ?? fetch;
  const apiBase = (opts.apiBase ?? "https://api.github.com").replace(/\/$/, "");
  const apiOrigin = new URL(apiBase).origin;
  const maxPages = opts.maxPages ?? 200;
  const botLogins = new Set(
    (opts.botLogins && opts.botLogins.length > 0 ? opts.botLogins : DEFAULT_MIRROR_BOT_LOGINS).map((b) => b.trim().toLowerCase()),
  );

  async function ghApiWithHeaders<T>(
    mirrorRepo: string,
    method: string,
    pathOrUrl: string,
    body?: unknown,
  ): Promise<{ data: T; link: string | null }> {
    const tok = await opts.getToken(mirrorRepo);
    const fullUrl = pathOrUrl.startsWith("http://") || pathOrUrl.startsWith("https://")
      ? pathOrUrl
      : `${apiBase}${pathOrUrl}`;
    const res = await fetchFn(fullUrl, {
      method,
      headers: {
        Authorization: `Bearer ${tok}`,
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "shrincs-mirror-sync",
        ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
      },
      ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
    });
    if (!res.ok) {
      const errText = await res.text().catch(() => "");
      throw new Error(`GitHub ${method} ${pathOrUrl} failed (${res.status}): ${errText.slice(0, 300)}`);
    }
    if (res.status === 204) return { data: undefined as T, link: res.headers.get("link") };
    return { data: (await res.json()) as T, link: res.headers.get("link") };
  }

  async function ghApi<T>(mirrorRepo: string, method: string, path: string, body?: unknown): Promise<T> {
    return (await ghApiWithHeaders<T>(mirrorRepo, method, path, body)).data;
  }

  async function ghApiPaginate<T>(
    mirrorRepo: string,
    initialPath: string,
    pageLimit = maxPages,
    stopWhen?: (batch: T[]) => boolean,
  ): Promise<T[]> {
    const out: T[] = [];
    let nextUrl: string | undefined = `${apiBase}${initialPath}`;
    for (let page = 0; nextUrl && page < pageLimit; page++) {
      const res = await ghApiWithHeaders<T[]>(mirrorRepo, "GET", nextUrl);
      out.push(...res.data);
      if (stopWhen?.(res.data)) return out;
      nextUrl = nextLinkUrl(res.link, apiOrigin);
    }
    if (nextUrl) {
      throw new Error(`GitHub GET ${initialPath} truncated after ${pageLimit} pages (${out.length} items)`);
    }
    return out;
  }

  interface RestIssueItem {
    number: number;
    title: string;
    state: "open" | "closed";
    html_url: string;
    body?: string;
    user?: { login?: string } | null;
    labels?: Array<{ name?: string } | string>;
    pull_request?: unknown;
    draft?: boolean;
    head?: { repo?: { full_name?: string } | null } | null;
    closed_by?: { login?: string } | null;
  }

  interface RestPullItem {
    number: number;
    user?: { login?: string } | null;
    head?: { repo?: { full_name?: string } | null } | null;
  }

  async function listAllIssues(mirrorRepo: string, state: "open" | "all"): Promise<RestIssueItem[]> {
    return ghApiPaginate<RestIssueItem>(mirrorRepo, `/repos/${mirrorRepo}/issues?state=${state}&per_page=100`);
  }

  async function listAllPulls(mirrorRepo: string, state: "open" | "all"): Promise<Map<number, RestPullItem>> {
    const pulls = await ghApiPaginate<RestPullItem>(mirrorRepo, `/repos/${mirrorRepo}/pulls?state=${state}&per_page=100`);
    const byNumber = new Map<number, RestPullItem>();
    for (const pr of pulls) byNumber.set(pr.number, pr);
    return byNumber;
  }

  return {
    async syncCleanBaseBranch(args) {
      if (opts.syncBaseBranch) return opts.syncBaseBranch(args);
      // Serverless REST check: verify main already contains the pinned commit marker.
      const commit = await ghApi<{ commit?: { message?: string } }>(
        args.mirrorRepo,
        "GET",
        `/repos/${args.mirrorRepo}/commits/main`,
      );
      const msg = commit.commit?.message ?? "";
      if (!msg.includes(`Upstream-Pin-Commit: ${args.targetCommit}`)) {
        throw new Error(
          `${args.mirrorRepo}: base branch main is not synced to ${args.targetCommit.slice(0, 12)} yet; run scripts/ops/mirror-sync.ts --sync --only <key> to push clean tree`,
        );
      }
      return { syncedCommit: args.targetCommit, updated: false };
    },

    async ensureLabels(mirrorRepo, labels) {
      const existing = await ghApiPaginate<{ name: string; color?: string; description?: string | null }>(
        mirrorRepo,
        `/repos/${mirrorRepo}/labels?per_page=100`,
      );
      const byLower = new Map(existing.map((l) => [l.name.toLowerCase(), l]));
      for (const l of labels) {
        const cur = byLower.get(l.name.toLowerCase());
        if (cur) {
          if (cur.name === l.name && cur.color?.toLowerCase() === l.color.toLowerCase() && (cur.description ?? "") === l.description) {
            continue;
          }
          await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/labels/${encodeURIComponent(cur.name)}`, {
            new_name: l.name,
            color: l.color,
            description: l.description,
          });
        } else {
          await ghApi(mirrorRepo, "POST", `/repos/${mirrorRepo}/labels`, {
            name: l.name,
            color: l.color,
            description: l.description,
          });
        }
      }
    },

    async ensureWelcomeIssue(mirrorRepo, title, body) {
      let found: { number: number; title: string; body?: string; user?: { login?: string } | null } | undefined;
      await ghApiPaginate<{ number: number; title: string; body?: string; user?: { login?: string } | null; pull_request?: unknown }>(
        mirrorRepo,
        `/repos/${mirrorRepo}/issues?state=open&per_page=100&sort=created&direction=asc`,
        maxPages,
        (batch) => {
          // SEC-13: Only match Welcome Issues authored by the authorized mirror bot (never user-opened issues or PRs).
          const hit = batch.find((i) => !i.pull_request && i.title === title && isAuthorizedBotLogin(i.user?.login, botLogins));
          if (hit) {
            found = hit;
            return true;
          }
          return false;
        },
      );
      if (found) {
        if ((found.body ?? "").trim() !== body.trim()) {
          await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/issues/${found.number}`, { body });
        }
        return { number: found.number, created: false };
      }
      const created = await ghApi<{ number: number }>(mirrorRepo, "POST", `/repos/${mirrorRepo}/issues`, { title, body });
      return { number: created.number, created: true };
    },

    async listPublishedFindingIds(mirrorRepo) {
      const issues = await listAllIssues(mirrorRepo, "all");
      const botItems = issues.filter((i) => isAuthorizedBotLogin(i.user?.login, botLogins));
      const needsPullMetadata = botItems.some((i) => Boolean(i.pull_request) && !i.head?.repo?.full_name);
      const pullsByNumber = needsPullMetadata ? await listAllPulls(mirrorRepo, "all") : null;
      const expectedRepoLower = mirrorRepo.trim().toLowerCase();

      const map = new Map<string, ExistingMirrorIssue>();
      for (const i of botItems) {
        if (!isMirrorBotAuthor(i.user?.login)) continue;
        if (i.pull_request) {
          const prMeta = pullsByNumber?.get(i.number);
          const headRepo = i.head?.repo?.full_name ?? prMeta?.head?.repo?.full_name ?? "";
          if (!headRepo || headRepo.trim().toLowerCase() !== expectedRepoLower) continue;
          if (prMeta && !isAuthorizedBotLogin(prMeta.user?.login, botLogins)) continue;
        }
        const body = i.body ?? "";
        const foundIds = extractMirrorFindingIds(body);
        if (foundIds.length === 0) continue;
        const labels = (i.labels ?? [])
          .map((l) => (typeof l === "string" ? l : l.name ?? ""))
          .filter(Boolean);
        const kind: "issue" | "draft-pr" | "fix-pr" = i.pull_request ? (i.draft ? "draft-pr" : "fix-pr") : "issue";
        const proposalSlug = extractMirrorProposalSlug(body) ?? undefined;
        const curated = isCuratedMirrorIssue({ body, labels, findingIds: foundIds, proposalSlug });
        for (const fid of foundIds) {
          const prev = map.get(fid);
          // Prefer an open item over a closed item, a PR over an issue, and a curated item over a single-finding issue.
          if (prev) {
            const prevRank = (prev.state === "open" ? 4 : 0) + (prev.kind !== "issue" ? 2 : 0) + (prev.curated ? 1 : 0);
            const curRank = (i.state === "open" ? 4 : 0) + (kind !== "issue" ? 2 : 0) + (curated ? 1 : 0);
            if (prevRank >= curRank) continue;
          }
          map.set(fid, {
            number: i.number,
            url: i.html_url,
            kind,
            state: i.state,
            title: i.title,
            body,
            labels,
            closedByBot: i.state === "closed" && isAuthorizedBotLogin(i.closed_by?.login, botLogins),
            findingIds: foundIds,
            curated,
            ...(proposalSlug ? { proposalSlug } : {}),
          });
        }
      }
      return map;
    },

    async openIssue(mirrorRepo, title, body, labels) {
      const created = await ghApi<{ number: number; html_url: string }>(mirrorRepo, "POST", `/repos/${mirrorRepo}/issues`, {
        title,
        body,
        ...(labels && labels.length > 0 ? { labels } : {}),
      });
      return { number: created.number, url: created.html_url };
    },

    async openPullRequest({ mirrorRepo, title, body, headBranch, draft, labels }) {
      const created = await ghApi<{ number: number; html_url: string }>(mirrorRepo, "POST", `/repos/${mirrorRepo}/pulls`, {
        title,
        body,
        head: headBranch,
        base: "main",
        draft,
      });
      if (labels && labels.length > 0) {
        await ghApi(mirrorRepo, "POST", `/repos/${mirrorRepo}/issues/${created.number}/labels`, { labels });
      }
      return { number: created.number, url: created.html_url };
    },

    async updateIssue(mirrorRepo, number, title, body, labels) {
      await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/issues/${number}`, {
        title,
        body,
        ...(labels ? { labels } : {}),
      });
    },

    async closeIssue(mirrorRepo, number, comment) {
      await ghApi(mirrorRepo, "POST", `/repos/${mirrorRepo}/issues/${number}/comments`, { body: comment });
      await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/issues/${number}`, {
        state: "closed",
        state_reason: "not_planned",
      });
    },

    async reopenIssue(mirrorRepo, number, title, body, comment, labels) {
      await ghApi(mirrorRepo, "PATCH", `/repos/${mirrorRepo}/issues/${number}`, {
        state: "open",
        title,
        body,
        ...(labels ? { labels } : {}),
      });
      await ghApi(mirrorRepo, "POST", `/repos/${mirrorRepo}/issues/${number}/comments`, { body: comment });
    },
  };
}
