// Per-caller GitHub token broker (03 §2.3 D "Where private keys live" step 3; 01 REQ-762; ADR 5023).
// One zip, deployed once per caller; each deployment has a FIXED scope from its own environment. The caller's event
// can never widen or choose the scope, the repository or the installation: only `action` is read from it.
// Modes:
// - `installation-token` (default): mint an installation token restricted to CONTENT_REPO's name and BROKER_SCOPE,
//   cache it in memory for 50 minutes, return {token, expires_at, permissions}.
// - `reconciler`: never returns a token or JWT. Performs `GET /app/hook/deliveries` and
//   `POST /app/hook/deliveries/{id}/attempts` itself with an App JWT, and the lease-unverified listing
//   (`GET /repos/{o}/{r}/issues?labels=hygiene:lease-unverified`) with an internal read-only installation token
//   (RESYNC_SCOPE, label fixed here), and returns only the results (ADR 5035, 5061).
// - `reporter`: never returns a token or JWT. Accepts action-scoped bug/feature filing requests (`create-issue`,
//   `comment-issue`, `search-open-issues`, `capabilities`), validates title/body/labels against an explicit
//   allowlist, executes GitHub API calls internally with an `issues: write` (or `issues: read`) token, and returns
//   only the result ({number, html_url}, {html_url}, {issues}, or {issues_write}).
// Delivery IDs travel as decimal strings: GitHub's are int64 and a JSON number above 2^53 loses digits (ADR 5061).
import type * as Cause from "effect/Cause";
import * as Effect from "effect/Effect";
import * as Option from "effect/Option";
import * as Stream from "effect/Stream";
import { GitHubClient, assertOrgRepo, hookDeliveryId, type GhHookDelivery } from "../lib/github.ts";
import type { FetchLike, Signer, Sleep } from "../lib/ports.ts";
import { StaticTokenSource } from "../lib/broker-client.ts";

export const TOKEN_CACHE_MS = 50 * 60_000;
/** JWT lifetime: GitHub allows at most 10 minutes; iat is back-dated 60 s for clock drift. */
export const JWT_BACKDATE_S = 60;
export const JWT_LIFETIME_S = 9 * 60;
/** An App client stops reusing its JWT this long before `exp` (`exp` is whole seconds; a minute covers drift). */
export const JWT_REUSE_MARGIN_MS = 60_000;
/** At most this many redeliveries per reconciler call (GitHub API budget, REQ-762). */
export const MAX_REDELIVER = 25;
/** The labels the reconciler broker lists, and the fixed read-only scope it uses for that (ADR 5061). */
export const RESYNC_LABEL = "hygiene:lease-unverified";
export const AUTHOR_UNVERIFIED_LABEL = "hygiene:author-unverified";
export const RESYNC_SCOPE: Record<string, "read"> = { issues: "read", pull_requests: "read" };
/** Maximum GitHub issues page accepted by `list-lease-unverified` (10 × 100 = 1,000 issues). */
export const MAX_ISSUE_PAGES = 10;
/** Action-scoped reporter broker scopes and limits (never returns tokens to the caller). */
export const REPORTER_WRITE_SCOPE: Record<string, "write"> = { issues: "write" };
export const REPORTER_READ_SCOPE: Record<string, "read"> = { issues: "read" };
export const REPORTER_MAX_TITLE_LEN = 256;
export const REPORTER_MAX_BODY_LEN = 65_536;
export const REPORTER_MAX_LABELS = 10;
export const REPORTER_MAX_SEARCH_PAGES = 40;
export const REPORTER_SEARCH_LABELS = new Set(["bug", "enhancement"]);
export const REPORTER_ALLOWED_LABELS = new Set([
  "bug",
  "bug-report",
  "enhancement",
  "kind:platform",
  "needs-triage",
  "platform-bug",
  "reported-via-api",
  "trusted-reporter",
  "component:site",
  "component:api",
  "component:mcp",
  "component:gate",
  "component:merge-queue",
  "component:leases",
  "component:auth",
  "component:docs",
  "component:protocol",
  "component:other",
]);

const LEVELS: Record<string, number> = { read: 1, write: 2, admin: 3 };
const PERMISSION_NAME = /^[a-z_]{1,64}$/;

export type BrokerMode = "installation-token" | "reconciler" | "reporter";

export interface BrokerConfig {
  app: string; // informational: "bot" | "orchestrator"
  mode: BrokerMode;
  scope: Record<string, "read" | "write">;
  keyId: string;
  appId: string;
  installationId: string;
  contentRepo: string; // owner/name
  /** Optional explicit allowlist of shrincsnet/* repositories for multi-repo brokers (e.g. clean mirror bridge). */
  allowedRepos?: string[];
  apiBase?: string;
}

export interface BrokerDeps {
  signer: Signer;
  fetch?: FetchLike;
  sleep?: Sleep;
  now?: () => number;
}

export type BrokerEvent =
  | {
      action?: unknown;
      repo?: unknown;
      ids?: unknown;
      since?: unknown;
      max_pages?: unknown;
      cursor?: unknown;
      page?: unknown;
      per_page?: unknown;
      title?: unknown;
      body?: unknown;
      labels?: unknown;
      issue_number?: unknown;
      label?: unknown;
    }
  | null
  | undefined;

export interface TokenResult {
  token: string;
  expires_at: string;
  permissions: Record<string, string>;
}

export interface DeliveriesResult {
  deliveries: Pick<GhHookDelivery, "id" | "guid" | "delivered_at" | "redelivery" | "status_code" | "event" | "action">[];
  truncated: boolean;
  next_cursor?: string;
}

export interface RedeliverResult {
  results: { id: string; ok: boolean; status?: number }[];
}

export interface UnverifiedResult {
  issues: { number: number; pull_request: boolean }[];
}

export interface CreateIssueResult {
  number: number;
  html_url: string;
}

export interface CommentIssueResult {
  html_url: string;
}

export interface ReporterCapabilitiesResult {
  issues_write: boolean;
}

export interface SearchIssuesResult {
  issues: {
    number: number;
    html_url: string;
    title: string;
    labels: string[];
    body?: string | null;
    pull_request?: boolean;
  }[];
}

export class BrokerConfigError extends Error {
  override name = "BrokerConfigError";
}
export class BrokerRequestError extends Error {
  override name = "BrokerRequestError";
}

/** Parse and validate BROKER_SCOPE. Only `read`/`write` levels; `administration`, `workflows`, `actions: write` etc. are refused. */
export function parseScope(json: string | undefined, mode: BrokerMode): Record<string, "read" | "write"> {
  if (mode === "reconciler" || mode === "reporter") return {};
  let v: unknown;
  try {
    v = JSON.parse(json ?? "");
  } catch {
    throw new BrokerConfigError("BROKER_SCOPE must be a JSON object");
  }
  if (!v || typeof v !== "object" || Array.isArray(v)) throw new BrokerConfigError("BROKER_SCOPE must be a JSON object");
  const out: Record<string, "read" | "write"> = {};
  for (const [k, lvl] of Object.entries(v as Record<string, unknown>)) {
    if (!PERMISSION_NAME.test(k)) throw new BrokerConfigError(`BROKER_SCOPE: bad permission name ${JSON.stringify(k)}`);
    if (FORBIDDEN.has(k)) throw new BrokerConfigError(`BROKER_SCOPE: ${k} is never brokered`);
    if (lvl !== "read" && lvl !== "write") throw new BrokerConfigError(`BROKER_SCOPE: ${k} must be read or write`);
    if (READ_ONLY_ALLOWED.has(k) && lvl !== "read") throw new BrokerConfigError(`BROKER_SCOPE: ${k} write is never brokered`);
    out[k] = lvl;
  }
  if (Object.keys(out).length === 0) throw new BrokerConfigError("BROKER_SCOPE is empty");
  return out;
}

/** Permissions allowed only at `read` level (e.g. `actions: read` for verify_merge_group_ci, never `write`). */
const READ_ONLY_ALLOWED = new Set(["actions"]);

/** Permissions no broker ever mints (03 §2.3 D: Administration, Workflows, Secrets, Environments = None). */
const FORBIDDEN = new Set([
  "administration",
  "workflows",
  "secrets",
  "environments",
  "organization_administration",
  "members",
  "actions_variables",
  "organization_secrets",
  "organization_self_hosted_runners",
  "organization_hooks",
  "repository_hooks",
  "dependabot_secrets",
  "codespaces_secrets",
  "organization_personal_access_tokens",
]);

export const b64url = (b: Buffer | string) => Buffer.from(b).toString("base64url");

/** RS256 GitHub App JWT signed by KMS: iat = now − 60 s, exp = now + 9 min (≤ 10 min), iss = App ID. */
export async function mintAppJwt(signer: Signer, keyId: string, appId: string, nowMs: number): Promise<string> {
  const now = Math.floor(nowMs / 1000);
  const header = b64url(JSON.stringify({ alg: "RS256", typ: "JWT" }));
  const claims = b64url(JSON.stringify({ iat: now - JWT_BACKDATE_S, exp: now + JWT_LIFETIME_S, iss: appId }));
  const input = `${header}.${claims}`;
  const sig = await signer.signRs256(keyId, Buffer.from(input, "ascii"));
  return `${input}.${b64url(sig)}`;
}

/** True when `granted` stays within `scope` (GitHub always adds `metadata: read`). */
export function withinScope(granted: Record<string, string>, scope: Record<string, string>): boolean {
  if (!granted || typeof granted !== "object" || Array.isArray(granted)) return false;
  for (const [k, lvl] of Object.entries(granted)) {
    if (typeof lvl !== "string") return false;
    if (k === "metadata" && lvl === "read") continue;
    const want = scope[k];
    if (!want || (LEVELS[lvl] ?? 99) > (LEVELS[want] ?? 0)) return false;
  }
  return true;
}

export class Broker {
  private readonly cache = new Map<string, { value: TokenResult; at: number }>();
  private readonly now: () => number;
  private readonly allowedRepos: Set<string> | null;

  constructor(
    readonly config: BrokerConfig,
    private readonly deps: BrokerDeps,
  ) {
    this.now = deps.now ?? Date.now;
    if (!/^\d+$/.test(config.appId)) throw new BrokerConfigError("GITHUB_APP_ID must be numeric");
    if (!/^\d+$/.test(config.installationId)) throw new BrokerConfigError("GITHUB_INSTALLATION_ID must be numeric");
    if (!/^[^/]+\/[^/]+$/.test(config.contentRepo)) throw new BrokerConfigError("CONTENT_REPO must be owner/name");
    if (config.allowedRepos && config.allowedRepos.length > 0) {
      const normalized = new Set<string>();
      for (const r of config.allowedRepos) {
        const trimmed = r.trim();
        if (!trimmed) continue;
        try {
          assertOrgRepo(trimmed);
        } catch (err) {
          throw new BrokerConfigError(err instanceof Error ? err.message : String(err));
        }
        normalized.add(trimmed.toLowerCase());
      }
      if (normalized.size === 0) throw new BrokerConfigError("ALLOWED_REPOS is empty");
      this.allowedRepos = normalized;
    } else {
      this.allowedRepos = null;
    }
  }

  private appClient(): GitHubClient {
    // One JWT per client, reused across its requests until JWT_REUSE_MARGIN_MS before `exp`, so a list or redeliver
    // call costs one KMS Sign rather than one per GitHub request. A failed mint is not kept: the next request retries.
    // The JWT never leaves this function.
    let cached: { jwt: Promise<string>; reuseUntilMs: number } | undefined;
    const tokens = new StaticTokenSource(() => {
      const nowMs = this.now();
      if (cached && nowMs < cached.reuseUntilMs) return cached.jwt;
      const entry = {
        jwt: mintAppJwt(this.deps.signer, this.config.keyId, this.config.appId, nowMs),
        reuseUntilMs: nowMs + JWT_LIFETIME_S * 1000 - JWT_REUSE_MARGIN_MS,
      };
      cached = entry;
      entry.jwt.catch(() => {
        if (cached === entry) cached = undefined;
      });
      return entry.jwt;
    });
    return new GitHubClient({ tokens, repo: this.config.contentRepo, baseUrl: this.config.apiBase, fetch: this.deps.fetch, sleep: this.deps.sleep, budget: 60, maxWaitMs: 10_000 });
  }

  async handle(
    event: BrokerEvent,
  ): Promise<TokenResult | DeliveriesResult | RedeliverResult | UnverifiedResult | CreateIssueResult | CommentIssueResult | SearchIssuesResult | ReporterCapabilitiesResult> {
    const action = typeof event?.action === "string" ? event.action : this.config.mode === "installation-token" ? "token" : "";
    if (this.config.mode === "installation-token") {
      if (action !== "token") throw new BrokerRequestError(`unsupported action for an installation-token broker`);
      const requestedRepo = typeof event?.repo === "string" && event.repo.trim() ? event.repo.trim() : undefined;
      return this.installationToken(requestedRepo);
    }
    if (this.config.mode === "reporter") {
      if (action === "capabilities") return { issues_write: true };
      if (action === "create-issue") return this.createIssue(event);
      if (action === "comment-issue") return this.commentIssue(event);
      if (action === "search-open-issues") return this.searchOpenIssues(event);
      // Read-only fallback for api-host ReadCredential::Broker (content_sync, pull_reader, recheck-tier) when
      // enable_prelaunch_brokers=false: strictly read-only on public repo, NEVER issues:write or any write scope.
      if (action === "token" || action === "read-token") {
        return this.mint({ contents: "read", pull_requests: "read" });
      }
      throw new BrokerRequestError("reporter broker supports only create-issue, comment-issue, search-open-issues, capabilities and read-token");
    }
    let job: Effect.Effect<DeliveriesResult | RedeliverResult | UnverifiedResult, Cause.UnknownError>;
    if (action === "list-deliveries") job = this.listDeliveries(event);
    else if (action === "redeliver") job = this.redeliver(event);
    else if (action === "list-lease-unverified") job = this.listUnverified(event, RESYNC_LABEL);
    else if (action === "list-author-unverified") job = this.listUnverified(event, AUTHOR_UNVERIFIED_LABEL);
    else throw new BrokerRequestError("reconciler broker supports only list-deliveries, redeliver, list-lease-unverified and list-author-unverified");
    // Restore the original Promise rejection, including its identity, at the caller boundary.
    return Effect.runPromise(Effect.mapError(job, (error) => error.cause));
  }

  async installationToken(requestedRepo?: string): Promise<TokenResult> {
    if (this.config.mode !== "installation-token") throw new BrokerRequestError("this broker never returns tokens");
    let targetRepo = this.config.contentRepo;
    if (requestedRepo !== undefined) {
      if (!this.allowedRepos) {
        throw new BrokerRequestError("this broker is pinned to a single repository and does not accept repo selection");
      }
      if (!this.allowedRepos.has(requestedRepo.toLowerCase())) {
        throw new BrokerRequestError(`repository ${JSON.stringify(requestedRepo)} is not in ALLOWED_REPOS`);
      }
      targetRepo = requestedRepo;
    } else if (this.allowedRepos && !this.allowedRepos.has(targetRepo.toLowerCase())) {
      throw new BrokerRequestError("multi-repo broker requires an allowlisted repo parameter");
    }
    return this.mint(this.config.scope, targetRepo);
  }

  /** Mint (or reuse) an installation token for `targetRepo` with exactly `scope`. Callers decide whether it leaves. */
  private async mint(scope: Record<string, "read" | "write">, targetRepo = this.config.contentRepo): Promise<TokenResult> {
    const key = `${targetRepo.toLowerCase()}::${JSON.stringify(scope)}`;
    const c = this.cache.get(key);
    const now = this.now();
    // Reuse for 50 minutes, and never hand out a token with less than 5 minutes left.
    if (c && now - c.at < TOKEN_CACHE_MS && Date.parse(c.value.expires_at) - now > 5 * 60_000) return c.value;
    const repoName = targetRepo.split("/")[1]!;
    const r = await this.appClient().createInstallationToken(this.config.installationId, { repositories: [repoName], permissions: { ...scope } });
    if (!r.permissions || typeof r.permissions !== "object" || Array.isArray(r.permissions) || !withinScope(r.permissions, scope)) {
      throw new BrokerRequestError("GitHub granted permissions outside the fixed scope; refusing the token");
    }
    const value: TokenResult = { token: r.token, expires_at: r.expires_at, permissions: r.permissions };
    this.cache.set(key, { value, at: now });
    return value;
  }

  /** Action-scoped issue creation for `reporter` mode: mints `issues: write` internally and returns only `{ number, html_url }`. */
  private async createIssue(event: BrokerEvent): Promise<CreateIssueResult> {
    if (typeof event?.title !== "string") throw new BrokerRequestError("title must be a non-empty string");
    const title = event.title.trim();
    if (!title || title.length > REPORTER_MAX_TITLE_LEN || /[\r\n\0]/.test(title)) {
      throw new BrokerRequestError(`title must be 1..${REPORTER_MAX_TITLE_LEN} single-line characters`);
    }
    if (typeof event?.body !== "string" || event.body.length > REPORTER_MAX_BODY_LEN) {
      throw new BrokerRequestError(`body must be a string of at most ${REPORTER_MAX_BODY_LEN} characters`);
    }
    const rawLabels = event?.labels === undefined ? [] : event.labels;
    if (!Array.isArray(rawLabels) || rawLabels.length > REPORTER_MAX_LABELS) {
      throw new BrokerRequestError(`labels must be an array of at most ${REPORTER_MAX_LABELS} allowlisted labels`);
    }
    const labels: string[] = [];
    for (const item of rawLabels) {
      if (typeof item !== "string" || !REPORTER_ALLOWED_LABELS.has(item)) {
        throw new BrokerRequestError(`label ${JSON.stringify(item)} is not in the reporter allowlist`);
      }
      if (!labels.includes(item)) labels.push(item);
    }
    const t = await this.mint(REPORTER_WRITE_SCOPE);
    const gh = new GitHubClient({ tokens: new StaticTokenSource(t.token), repo: this.config.contentRepo, baseUrl: this.config.apiBase, fetch: this.deps.fetch, sleep: this.deps.sleep, budget: 5, maxWaitMs: 8_000 });
    const r = await gh.request<{ number?: unknown; html_url?: unknown }>("POST", `/repos/${this.config.contentRepo}/issues`, {
      noRetry: true,
      body: { title, body: event.body, labels },
    });
    if (typeof r.data?.number !== "number" || !Number.isSafeInteger(r.data.number) || typeof r.data?.html_url !== "string" || !r.data.html_url) {
      throw new BrokerRequestError("GitHub returned malformed issue response");
    }
    return { number: r.data.number, html_url: r.data.html_url };
  }

  /** Action-scoped issue comment for `reporter` mode: verifies target is an open bug/enhancement issue (never a PR), mints `issues: write` internally, and returns only `{ html_url }`. */
  private async commentIssue(event: BrokerEvent): Promise<CommentIssueResult> {
    const issueNumber = event?.issue_number;
    if (typeof issueNumber !== "number" || !Number.isSafeInteger(issueNumber) || issueNumber < 1 || issueNumber > 999_999_999) {
      throw new BrokerRequestError("issue_number must be a positive integer");
    }
    if (typeof event?.body !== "string" || !event.body.trim() || event.body.length > REPORTER_MAX_BODY_LEN) {
      throw new BrokerRequestError(`body must be a non-empty string of at most ${REPORTER_MAX_BODY_LEN} characters`);
    }
    const readTok = await this.mint(REPORTER_READ_SCOPE);
    const readGh = new GitHubClient({ tokens: new StaticTokenSource(readTok.token), repo: this.config.contentRepo, baseUrl: this.config.apiBase, fetch: this.deps.fetch, sleep: this.deps.sleep, budget: 5, maxWaitMs: 8_000 });
    const target = await readGh.request<{ state?: unknown; pull_request?: unknown; labels?: unknown }>("GET", `/repos/${this.config.contentRepo}/issues/${issueNumber}`);
    if (target.data?.pull_request) {
      throw new BrokerRequestError("reporter broker refuses to comment on pull requests");
    }
    if (target.data?.state !== "open") {
      throw new BrokerRequestError("reporter broker only comments on open bug or enhancement issues");
    }
    const targetLabels = Array.isArray(target.data?.labels)
      ? target.data.labels.map((l) => (typeof l === "string" ? l : l && typeof l === "object" && typeof (l as { name?: unknown }).name === "string" ? (l as { name: string }).name : ""))
      : [];
    if (!targetLabels.some((l) => REPORTER_SEARCH_LABELS.has(l))) {
      throw new BrokerRequestError("reporter broker only comments on bug or enhancement issues");
    }
    const t = await this.mint(REPORTER_WRITE_SCOPE);
    const gh = new GitHubClient({ tokens: new StaticTokenSource(t.token), repo: this.config.contentRepo, baseUrl: this.config.apiBase, fetch: this.deps.fetch, sleep: this.deps.sleep, budget: 5, maxWaitMs: 8_000 });
    const r = await gh.request<{ html_url?: unknown }>("POST", `/repos/${this.config.contentRepo}/issues/${issueNumber}/comments`, {
      noRetry: true,
      body: { body: event.body },
    });
    if (typeof r.data?.html_url !== "string" || !r.data.html_url) {
      throw new BrokerRequestError("GitHub returned malformed comment response");
    }
    return { html_url: r.data.html_url };
  }

  /** Action-scoped open-issue search for `reporter` mode: mints `issues: read` internally and returns projected rows. */
  private async searchOpenIssues(event: BrokerEvent): Promise<SearchIssuesResult> {
    const label = event?.label === undefined ? "bug" : event.label;
    if (typeof label !== "string" || !REPORTER_SEARCH_LABELS.has(label)) {
      throw new BrokerRequestError("label must be bug or enhancement");
    }
    const int = (v: unknown, d: number, max: number) => (typeof v === "number" && Number.isSafeInteger(v) && v >= 1 ? Math.min(v, max) : d);
    const t = await this.mint(REPORTER_READ_SCOPE);
    const gh = new GitHubClient({ tokens: new StaticTokenSource(t.token), repo: this.config.contentRepo, baseUrl: this.config.apiBase, fetch: this.deps.fetch, sleep: this.deps.sleep, budget: 5, maxWaitMs: 8_000 });
    const q = { state: "open", labels: label, per_page: int(event?.per_page, 100, 100), page: int(event?.page, 1, REPORTER_MAX_SEARCH_PAGES) };
    const r = await gh.request<{ number?: unknown; html_url?: unknown; title?: unknown; labels?: unknown; body?: unknown; pull_request?: unknown }[]>(
      "GET",
      `/repos/${this.config.contentRepo}/issues`,
      { query: q },
    );
    const issues: SearchIssuesResult["issues"] = [];
    for (const row of Array.isArray(r.data) ? r.data : []) {
      if (typeof row?.number !== "number" || !Number.isSafeInteger(row.number) || typeof row?.html_url !== "string" || typeof row?.title !== "string") continue;
      const labels = Array.isArray(row.labels)
        ? row.labels.map((l) => (typeof l === "string" ? l : l && typeof l === "object" && typeof (l as { name?: unknown }).name === "string" ? (l as { name: string }).name : ""))
        : [];
      issues.push({
        number: row.number,
        html_url: row.html_url,
        title: row.title,
        labels,
        ...(typeof row.body === "string" ? { body: row.body } : {}),
        ...(row.pull_request ? { pull_request: true } : {}),
      });
    }
    return { issues };
  }

  /** Open issues/PRs with one of the fixed resync labels, one page; the read-only token never leaves the broker. */
  private listUnverified(event: BrokerEvent, label: string) {
    const int = (v: unknown, d: number, max: number) => (typeof v === "number" && Number.isSafeInteger(v) && v >= 1 ? Math.min(v, max) : d);
    return Effect.gen({ self: this }, function* () {
      const t = yield* Effect.tryPromise(() => this.mint(RESYNC_SCOPE));
      const gh = new GitHubClient({ tokens: new StaticTokenSource(t.token), repo: this.config.contentRepo, baseUrl: this.config.apiBase, fetch: this.deps.fetch, sleep: this.deps.sleep, budget: 10, maxWaitMs: 10_000 });
      const q = { state: "open", labels: label, per_page: int(event?.per_page, 100, 100), page: int(event?.page, 1, MAX_ISSUE_PAGES) };
      const r = yield* Effect.tryPromise(() => gh.request<{ number: number; pull_request?: unknown }[]>("GET", `/repos/${this.config.contentRepo}/issues`, { query: q }));
      return { issues: (Array.isArray(r.data) ? r.data : []).filter((i) => Number.isSafeInteger(i?.number)).map((i) => ({ number: i.number, pull_request: !!i.pull_request })) };
    });
  }

  private listDeliveries(event: BrokerEvent) {
    const since = typeof event?.since === "string" ? Date.parse(event.since) : NaN;
    const maxPages = typeof event?.max_pages === "number" && event.max_pages >= 1 ? Math.min(5, Math.floor(event.max_pages)) : 2;
    const gh = this.appClient();
    const initial = { page: 1, cursor: typeof event?.cursor === "string" && event.cursor.length > 0 ? event.cursor : undefined };
    // Emit whole pages so even an empty final page can carry a continuation cursor.
    const pages = Stream.paginate(initial, ({ page, cursor }) =>
      Effect.map(Effect.tryPromise(() => gh.listHookDeliveries({ perPage: 100, cursor })), (r) => {
        const deliveries: DeliveriesResult["deliveries"] = [];
        for (const d of r.deliveries) {
          if (Number.isFinite(since) && Date.parse(d.delivered_at) < since) break;
          deliveries.push({ id: d.id, guid: d.guid, delivered_at: d.delivered_at, redelivery: d.redelivery, status_code: d.status_code, event: d.event, action: d.action });
        }
        const next = deliveries.length === r.deliveries.length ? r.next : undefined;
        const resume = next && page === maxPages ? { truncated: true, next_cursor: next } : { truncated: false };
        return [[{ deliveries, ...resume }], next && page < maxPages ? Option.some({ page: page + 1, cursor: next }) : Option.none()] as const;
      }),
    );
    return Stream.runFold(pages, (): DeliveriesResult => ({ deliveries: [], truncated: false }),
      (acc, page) => ({ ...page, deliveries: acc.deliveries.concat(page.deliveries) }));
  }

  private redeliver(event: BrokerEvent) {
    const raw = Array.isArray(event?.ids) ? event.ids : [];
    if (raw.length > MAX_REDELIVER) throw new BrokerRequestError(`at most ${MAX_REDELIVER} ids per call`);
    let ids: string[];
    try {
      // Decimal strings (exact int64, what list-deliveries returns) or safe-integer numbers.
      ids = raw.map(hookDeliveryId);
    } catch {
      throw new BrokerRequestError("ids must be positive int64 decimal strings (or safe integers)");
    }
    const gh = this.appClient();
    return Effect.forEach(ids, (id) =>
      Effect.match(Effect.tryPromise(() => gh.redeliverHookDelivery(id)), {
        onSuccess: () => ({ id, ok: true }),
        onFailure: ({ cause }) => ({ id, ok: false, status: (cause as { status?: number }).status }),
      }),
      { concurrency: 1 },
    ).pipe(Effect.map((results) => ({ results })));
  }
}
