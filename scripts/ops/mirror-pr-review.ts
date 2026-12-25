#!/usr/bin/env bun
/**
 * Stacked-PR mirror onboarding & PR-isolated review commentary router (`scripts/ops/mirror-pr-review.ts`).
 *
 * Supports multi-PR stacked review mirrors declared via `stacked_prs` in `config/mirrors.yaml`
 * (e.g., `shrincsnet/review-bitcoin-hashstone` mirroring Upstream PR 6 -> `main` and Upstream PR 7 -> PR 6,
 * and `shrincsnet/review-hashstone-bips` mirroring Upstream PR 4 -> `main`):
 *
 *  1. `--onboard`: Mints a scoped installation token from `shrincs-review-broker-mirror`, builds clean
 *     `.github/workflows`-stripped stacked branches, seeds `MIRROR_LABELS` + `pr: upstream-<N>` labels,
 *     ensures the Welcome Issue, and opens clean umbrella stacked Mirror PRs (with zero `FND-*` markers
 *     on the umbrella PR body so thread-level webhook feedback never cross-contaminates).
 *  2. `--publish-reviews` (or `--dry-run`): Screens `accepted` findings (`findingBelongsToMirror()`),
 *     routes each finding deterministically to its single owning stacked PR via `(path, line)` diff-hunk
 *     overlap + `COD-*`/`SPC-*` target + `pin_key` ownership (`routeFindingToStackedPr()`), and publishes
 *     idempotent diff-anchored inline review threads (or PR-labeled Decision Issues for untouched callers)
 *     passing `lintMirrorText()` (Protocol F4 & F5).
 */
import { execFileSync, spawnSync } from "node:child_process";
import { chmodSync, existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import {
  MIRROR_LABELS,
  extractMirrorFindingIds,
  lintMirrorText,
  mirrorLabelsForFinding,
  renderMirrorWelcomeIssue,
  sanitizeMirrorOutbound,
  type MirrorLabelSpec,
} from "../../checker/src/mirror-docs.ts";
import {
  findingBelongsToMirror,
  loadMirrorsConfig,
  parseUnifiedZeroDiffIndex,
  routeFindingToStackedPr,
  type MirrorEntryConfig,
  type PrDiffIndex,
} from "../../checker/src/mirrors.ts";
import { loadRepo } from "../../checker/src/loader.ts";
import type { FindingBundle } from "../../checker/src/model.ts";
import { buildZeroSecretSandboxEnv } from "../../infra/mirror-patcher/src/sandbox.ts";
import {
  collectAcceptedFindingsFromSnapshot,
  isMirrorBotAuthor,
  type PublicSnapshotData,
} from "../../infra/mirror-worker/src/runtime.ts";

const DEFAULT_REGION = process.env.AWS_REGION ?? "us-east-1";
const DEFAULT_BROKER_FN = process.env.BROKER_FUNCTION_NAME ?? "shrincs-review-broker-mirror";
const DEFAULT_SITE_ORIGIN = process.env.SITE_ORIGIN ?? "https://shrincs.review";
const DEFAULT_API_BASE = process.env.TASK_API_BASE ?? "https://shrincs.review";

const HARDENED_GIT_ARGS = [
  "-c",
  "core.hooksPath=/dev/null",
  "-c",
  "core.fsmonitor=false",
  "-c",
  "core.symlinks=false",
  "-c",
  "core.quotePath=false",
] as const;

export function renderIsolatedReviewComment(opts: {
  findingId: string;
  title: string;
  severity: string;
  findingType: string;
  upstreamPr: number;
  siteOrigin: string;
  summary: string;
  theIssue?: string;
  whatWouldFixIt?: string;
}): string {
  const cleanTitle = sanitizeMirrorOutbound(opts.title.trim());
  const cleanSummary = sanitizeMirrorOutbound(opts.summary.trim());
  const cleanIssue = opts.theIssue ? sanitizeMirrorOutbound(opts.theIssue.trim()) : "";
  const cleanFix = opts.whatWouldFixIt ? sanitizeMirrorOutbound(opts.whatWouldFixIt.trim()) : "";
  const url = `${opts.siteOrigin.replace(/\/$/, "")}/findings/${opts.findingId}/`;

  const lines = [
    `### [${opts.severity.toUpperCase()}] ${cleanTitle}`,
    "",
    `**Finding:** [${opts.findingId}](${url}) · **Category:** \`${opts.findingType}\` · **Isolated to:** Upstream PR ${opts.upstreamPr} (evaluated assuming full stack merged)`,
    "",
    cleanSummary,
  ];
  if (cleanIssue) {
    lines.push("", "**Details:**", cleanIssue);
  }
  if (cleanFix) {
    lines.push("", "**Suggested resolution:**", cleanFix);
  }
  lines.push(
    "",
    "_Reply in this thread with `/useful`, `/intended`, `/invalid`, `/fixed`, or `/severity-lower` to classify solely this finding._",
    `<!-- shrincs-finding-id: ${opts.findingId} -->`,
  );
  const body = lines.join("\n");
  const lint = lintMirrorText(body);
  if (lint.length > 0) {
    throw new Error(`Mirror F5/jargon lint failed for ${opts.findingId}: ${JSON.stringify(lint)}`);
  }
  return body;
}

function assertCleanMirrorRepo(mirrorRepo: string): void {
  if (!/^shrincsnet\/review-[A-Za-z0-9._-]+$/.test(mirrorRepo)) {
    throw new Error(`Protocol F4 violation: mirror_repo must match shrincsnet/review-*, got "${mirrorRepo}"`);
  }
}

function requestBrokerToken(mirrorRepo: string): string {
  assertCleanMirrorRepo(mirrorRepo);
  const shmBase = existsSync("/dev/shm") ? "/dev/shm" : tmpdir();
  const secretDir = mkdtempSync(join(shmBase, "shrincs-stack-broker-"));
  chmodSync(secretDir, 0o700);
  const tmp = join(secretDir, "response.json");
  try {
    execFileSync(
      "aws",
      [
        "lambda",
        "invoke",
        "--region",
        DEFAULT_REGION,
        "--function-name",
        DEFAULT_BROKER_FN,
        "--cli-binary-format",
        "raw-in-base64-out",
        "--payload",
        JSON.stringify({ action: "token", repo: mirrorRepo }),
        tmp,
      ],
      { stdio: ["ignore", "pipe", "pipe"] },
    );
    const parsed = JSON.parse(readFileSync(tmp, "utf8")) as { token?: string; error?: string; errorMessage?: string };
    if (!parsed.token) {
      throw new Error(
        `shrincs-review-broker-mirror returned no token for ${mirrorRepo}: ${parsed.error ?? parsed.errorMessage ?? "unknown"}`,
      );
    }
    return parsed.token;
  } finally {
    rmSync(secretDir, { recursive: true, force: true });
  }
}

function gitHubAuthEnv(token: string): Record<string, string> {
  const basic = Buffer.from(`x-access-token:${token}`).toString("base64");
  return {
    GIT_CONFIG_COUNT: "1",
    GIT_CONFIG_KEY_0: "http.https://github.com/.extraheader",
    GIT_CONFIG_VALUE_0: `AUTHORIZATION: basic ${basic}`,
  };
}

function runGit(args: string[], cwd: string, extraEnv?: Record<string, string>, input?: string): string {
  const env = {
    ...buildZeroSecretSandboxEnv(),
    GIT_AUTHOR_NAME: "shrincs-mirror-bot",
    GIT_AUTHOR_EMAIL: "ops+mirror@shrincs.review",
    GIT_COMMITTER_NAME: "shrincs-mirror-bot",
    GIT_COMMITTER_EMAIL: "ops+mirror@shrincs.review",
    ...(extraEnv ?? {}),
  };
  const r = spawnSync("git", [...HARDENED_GIT_ARGS, ...args], {
    cwd,
    encoding: "utf8",
    maxBuffer: 32 * 1024 * 1024,
    env,
    ...(input !== undefined ? { input } : {}),
  });
  if (r.status !== 0) {
    const cleanErr = (r.stderr || r.stdout || "")
      .replace(/x-access-token:[^@]+@/g, "***")
      .replace(/AUTHORIZATION:\s*basic\s+\S+/gi, "AUTHORIZATION: basic ***");
    throw new Error(`git ${args[0]} failed: ${cleanErr.slice(0, 400)}`);
  }
  return (r.stdout ?? "").trim();
}

async function ghApi<T>(token: string, method: string, path: string, body?: unknown): Promise<T> {
  const res = await fetch(`https://api.github.com${path}`, {
    method,
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "shrincs-mirror-pr-review",
      ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
    },
    ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`GitHub ${method} ${path} failed (${res.status}): ${text.slice(0, 300)}`);
  return text ? (JSON.parse(text) as T) : (undefined as T);
}

interface CliArgs {
  repoRoot: string;
  only?: string[];
  all: boolean;
  onboard: boolean;
  publishReviews: boolean;
  dryRun: boolean;
}

function parseArgs(argv: string[]): CliArgs {
  const out: CliArgs = {
    repoRoot: resolve(import.meta.dirname, "..", ".."),
    all: false,
    onboard: false,
    publishReviews: false,
    dryRun: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]!;
    const val = (): string => {
      const v = argv[++i];
      if (!v) throw new Error(`${a} requires a value`);
      return v;
    };
    switch (a) {
      case "--repo-root":
        out.repoRoot = resolve(val());
        break;
      case "--only":
        out.only = val()
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean);
        break;
      case "--all":
        out.all = true;
        break;
      case "--onboard":
        out.onboard = true;
        break;
      case "--publish-reviews":
        out.publishReviews = true;
        break;
      case "--dry-run":
        out.dryRun = true;
        break;
      default:
        throw new Error(`Unknown flag: ${a}`);
    }
  }
  if (!out.onboard && !out.publishReviews && !out.dryRun) {
    throw new Error(
      "Usage: bun scripts/ops/mirror-pr-review.ts (--only <key> | --all) [--onboard] [--publish-reviews] [--dry-run]",
    );
  }
  return out;
}

function buildDiffIndexesInScratch(scratchDir: string, mirror: MirrorEntryConfig): Map<string, PrDiffIndex> {
  const out = new Map<string, PrDiffIndex>();
  for (const pr of mirror.stacked_prs ?? []) {
    const diff = runGit(["diff", "--unified=0", pr.diff_base, pr.commit], scratchDir);
    out.set(pr.id, parseUnifiedZeroDiffIndex(diff));
  }
  return out;
}

async function onboardStackedMirror(mirror: MirrorEntryConfig, dryRun: boolean): Promise<void> {
  assertCleanMirrorRepo(mirror.mirror_repo);
  const stack = mirror.stacked_prs ?? [];
  if (stack.length === 0) return;

  console.log(`=== Onboarding stacked-PR mirror [${mirror.key}] (${mirror.mirror_repo}) ===`);
  const scratch = mkdtempSync(join(tmpdir(), "shrincs-stacked-onboard-"));
  chmodSync(scratch, 0o700);
  try {
    runGit(["init", "-q", "-b", "main"], scratch);
    runGit(["remote", "add", "upstream", `https://github.com/${mirror.source_repo}.git`], scratch);
    const commitsToFetch = [...new Set([stack[0]!.diff_base, ...stack.map((s) => s.commit)])];
    runGit(["fetch", "--quiet", "--depth=1", "upstream", ...commitsToFetch], scratch);

    const idxFile = join(scratch, ".git", "clean-stack.index");
    const builtShas = new Map<string, string>();

    const makeCleanCommit = (treeCommit: string, parentSha: string | null, msg: string): string => {
      const lint = lintMirrorText(msg);
      if (lint.length > 0) throw new Error(`Commit message failed mirror lint: ${JSON.stringify(lint)}`);
      const env = { GIT_INDEX_FILE: idxFile };
      runGit(["read-tree", "--empty"], scratch, env);
      runGit(["read-tree", `${treeCommit}^{tree}`], scratch, env);
      runGit(["rm", "-rf", "--cached", "--ignore-unmatch", ".github/workflows"], scratch, env);
      const treeSha = runGit(["write-tree"], scratch, env);
      const args = ["commit-tree", treeSha, ...(parentSha ? ["-p", parentSha] : [])];
      return runGit(args, scratch, env, msg);
    };

    const baseSha = makeCleanCommit(
      stack[0]!.diff_base,
      null,
      `Sync clean review mirror base to upstream ${stack[0]!.diff_base.slice(0, 12)} (workflows stripped)\n\nUpstream-Pin-Commit: ${stack[stack.length - 1]!.commit}`,
    );
    builtShas.set("main", baseSha);

    for (const pr of stack) {
      const parentSha = builtShas.get(pr.base_branch);
      if (!parentSha) {
        throw new Error(`Stacked PR ${pr.id} references unknown base_branch "${pr.base_branch}"`);
      }
      const titleSuffix = pr.title ?? `Upstream PR ${pr.upstream_pr}`;
      const sha = makeCleanCommit(
        pr.commit,
        parentSha,
        `Mirror ${titleSuffix} (${pr.commit.slice(0, 12)}, workflows stripped)`,
      );
      builtShas.set(pr.head_branch, sha);
    }

    if (dryRun) {
      console.log(`  [dry-run] built workflow-stripped stack for ${mirror.mirror_repo}:`, Object.fromEntries(builtShas));
      return;
    }

    const token = requestBrokerToken(mirror.mirror_repo);
    const pushSpecs = [...builtShas.entries()].map(([branch, sha]) => `+${sha}:refs/heads/${branch}`);
    runGit(["push", "--quiet", `https://github.com/${mirror.mirror_repo}.git`, ...pushSpecs], scratch, gitHubAuthEnv(token));
    await ghApi(token, "PATCH", `/repos/${mirror.mirror_repo}`, { default_branch: "main" });
    console.log(`  [ok] pushed stacked branches: ${[...builtShas.keys()].join(" -> ")}`);

    const prLabels: MirrorLabelSpec[] = stack
      .filter((s) => s.label)
      .map((s) => ({
        name: s.label!,
        color: "1d76db",
        description: `Commentary and proposals isolated strictly to Upstream PR ${s.upstream_pr}`,
      }));
    const allLabels = [...MIRROR_LABELS, ...prLabels];
    const existingLabels = await ghApi<Array<{ name: string; color: string }>>(
      token,
      "GET",
      `/repos/${mirror.mirror_repo}/labels?per_page=100`,
    );
    const byLower = new Map(existingLabels.map((l) => [l.name.toLowerCase(), l]));
    for (const l of allLabels) {
      if (!byLower.has(l.name.toLowerCase())) {
        await ghApi(token, "POST", `/repos/${mirror.mirror_repo}/labels`, l);
      }
    }
    console.log(`  [ok] synced ${allLabels.length} labels`);

    const topCommit = stack[stack.length - 1]!.commit;
    const issues = await ghApi<Array<{ number: number; title: string; user?: { login?: string } | null; pull_request?: unknown }>>(
      token,
      "GET",
      `/repos/${mirror.mirror_repo}/issues?state=all&per_page=20`,
    );
    if (!issues.some((i) => !i.pull_request && i.title.startsWith("Start Here:") && isMirrorBotAuthor(i.user?.login))) {
      const welcome = renderMirrorWelcomeIssue({
        sourceRepo: mirror.source_repo,
        mirrorRepo: mirror.mirror_repo,
        pinnedCommit: topCommit,
        siteOrigin: DEFAULT_SITE_ORIGIN,
        pinKey: mirror.pin_key,
      });
      const stackSummary = stack
        .map(
          (s) =>
            `- **Upstream PR ${s.upstream_pr}** (\`${s.head_branch}\` into \`${s.base_branch}\`, commit \`${s.commit.slice(0, 12)}\`)`,
        )
        .join("\n");
      const welcomeBody = `${welcome.body}\n\n---\n\n### Stacked Pull Request Isolation\n\nAll analysis evaluates the integrated post-merge codebase while isolating commentary and tested fix branches strictly to each owning pull request:\n\n${stackSummary}`;
      const lint = lintMirrorText(welcomeBody);
      if (lint.length > 0) throw new Error(`Welcome body lint failed: ${JSON.stringify(lint)}`);
      const created = await ghApi<{ number: number }>(token, "POST", `/repos/${mirror.mirror_repo}/issues`, {
        title: welcome.title,
        body: welcomeBody,
      });
      console.log(`  [ok] created Welcome Issue #${created.number}`);
    }

    const openPrs = await ghApi<Array<{ number: number; head: { ref: string }; html_url: string }>>(
      token,
      "GET",
      `/repos/${mirror.mirror_repo}/pulls?state=open&per_page=50`,
    );
    for (const pr of stack) {
      const hit = openPrs.find((p) => p.head.ref === pr.head_branch);
      if (hit) {
        console.log(`  [ok] Stacked Mirror PR #${hit.number} already open for ${pr.head_branch}`);
        continue;
      }
      const prTitle = pr.title ?? `[Upstream PR ${pr.upstream_pr}] Clean review mirror (${pr.head_branch})`;
      const prBody = [
        `Clean review mirror of **Upstream PR ${pr.upstream_pr}** (\`${pr.commit.slice(0, 12)}\` on \`${mirror.source_repo}\`, with \`.github/workflows\` stripped so zero Actions run).`,
        "",
        "### Review Isolation Rules",
        "",
        "- **Evaluated assuming merged:** Findings are verified against the integrated post-merge system across the full pull request stack and companion specifications.",
        `- **Strictly isolated commentary:** Only inline diff threads, design questions, and verified fix branches (\`proposal/${pr.id}-*\` targeting \`${pr.head_branch}\`) whose defect locus belongs to **Upstream PR ${pr.upstream_pr}** are posted here.`,
      ].join("\n");
      if (extractMirrorFindingIds(prBody).length > 0) {
        throw new Error(`Umbrella stacked PR body must not embed finding markers`);
      }
      const lint = lintMirrorText(`${prTitle}\n\n${prBody}`);
      if (lint.length > 0) throw new Error(`Umbrella PR lint failed: ${JSON.stringify(lint)}`);
      const created = await ghApi<{ number: number; html_url: string }>(token, "POST", `/repos/${mirror.mirror_repo}/pulls`, {
        title: prTitle,
        body: prBody,
        head: pr.head_branch,
        base: pr.base_branch,
        draft: false,
      });
      if (pr.label) {
        await ghApi(token, "POST", `/repos/${mirror.mirror_repo}/issues/${created.number}/labels`, {
          labels: [pr.label],
        });
      }
      console.log(`  [ok] opened Stacked Mirror PR #${created.number} (${pr.head_branch} -> ${pr.base_branch}): ${created.html_url}`);
    }
  } finally {
    rmSync(scratch, { recursive: true, force: true });
  }
}

async function publishIsolatedReviews(repoRoot: string, mirror: MirrorEntryConfig, dryRun: boolean): Promise<void> {
  const stack = mirror.stacked_prs ?? [];
  if (stack.length === 0) return;

  const cfg = loadMirrorsConfig(repoRoot);
  if (!cfg) throw new Error(`Missing config/mirrors.yaml in ${repoRoot}`);

  const snapRes = await fetch(`${DEFAULT_API_BASE.replace(/\/$/, "")}/api/v1/snapshot`);
  const snapshot = snapRes.ok ? ((await snapRes.json()) as PublicSnapshotData) : {};
  const enabledMirrorCfg = {
    ...cfg,
    mirrors: [{ ...mirror, enabled: true }],
  };
  const accepted = collectAcceptedFindingsFromSnapshot(repoRoot, enabledMirrorCfg, snapshot);
  console.log(`=== Routing ${accepted.length} accepted finding(s) across stacked PRs for [${mirror.key}] ===`);
  if (accepted.length === 0) return;

  const repo = loadRepo(repoRoot);
  const bundleById = new Map<string, FindingBundle>((repo.findings as FindingBundle[]).map((b) => [b.finding.data.id, b]));

  const scratch = mkdtempSync(join(tmpdir(), "shrincs-stacked-diff-"));
  chmodSync(scratch, 0o700);
  try {
    runGit(["init", "-q", "-b", "main"], scratch);
    runGit(["remote", "add", "upstream", `https://github.com/${mirror.source_repo}.git`], scratch);
    const commitsToFetch = [...new Set(stack.flatMap((s) => [s.diff_base, s.commit]))];
    runGit(["fetch", "--quiet", "--depth=1", "upstream", ...commitsToFetch], scratch);
    const diffByPrId = buildDiffIndexesInScratch(scratch, mirror);

    const token = dryRun ? null : requestBrokerToken(mirror.mirror_repo);
    const openPrs = token
      ? await ghApi<Array<{ number: number; head: { ref: string; sha: string } }>>(
          token,
          "GET",
          `/repos/${mirror.mirror_repo}/pulls?state=open&per_page=50`,
        )
      : [];
    const prByBranch = new Map(openPrs.map((p) => [p.head.ref, p]));

    const publishedFindingIds = new Set<string>();
    if (token) {
      for (const pr of openPrs) {
        const comments = await ghApi<Array<{ body?: string; user?: { login?: string } | null }>>(
          token,
          "GET",
          `/repos/${mirror.mirror_repo}/pulls/${pr.number}/comments?per_page=100`,
        );
        for (const c of comments) {
          if (isMirrorBotAuthor(c.user?.login) && c.body) {
            for (const fid of extractMirrorFindingIds(c.body)) publishedFindingIds.add(fid);
          }
        }
      }
      const issues = await ghApi<Array<{ body?: string; user?: { login?: string } | null }>>(
        token,
        "GET",
        `/repos/${mirror.mirror_repo}/issues?state=all&per_page=100`,
      );
      for (const i of issues) {
        if (isMirrorBotAuthor(i.user?.login) && i.body) {
          for (const fid of extractMirrorFindingIds(i.body)) publishedFindingIds.add(fid);
        }
      }
    }

    for (const item of accepted) {
      if (publishedFindingIds.has(item.findingId)) continue;
      const bundle = bundleById.get(item.findingId);
      const rawPins = ((bundle?.finding.data.pins ?? []) as Array<{ pin?: string; path?: string; lines?: string }>)
        .filter((p) => typeof p.pin === "string")
        .map((p) => ({ pin: String(p.pin), path: p.path, lines: p.lines }));
      const targets = ((bundle?.finding.data as { targets?: unknown[] } | undefined)?.targets ?? []).map(String);
      if (
        !findingBelongsToMirror(
          {
            pinKeys: rawPins.map((p) => p.pin),
            targets,
            severity: item.severity,
            findingType: item.findingType,
            misalignment: item.misalignment,
            title: item.title,
            summary: item.summary,
          },
          mirror,
          cfg.defaults,
        )
      ) {
        continue;
      }

      const route = routeFindingToStackedPr({ findingId: item.findingId, pins: rawPins, targets }, mirror, diffByPrId);
      if (!route) continue;

      const commentBody = renderIsolatedReviewComment({
        findingId: item.findingId,
        title: item.title,
        severity: item.severity,
        findingType: item.findingType,
        upstreamPr: route.stackedPr.upstream_pr,
        siteOrigin: DEFAULT_SITE_ORIGIN,
        summary: item.summary,
        theIssue: item.theIssue,
        whatWouldFixIt: item.whatWouldFixIt,
      });

      if (dryRun || !token) {
        console.log(
          `  [dry-run] ${item.findingId} (${item.severity}) -> Upstream PR ${route.stackedPr.upstream_pr} (${route.stackedPr.head_branch}) via ${route.reason}` +
            (route.anchor ? ` @ ${route.anchor.path}:${route.anchor.line} (inDiff=${route.anchor.inDiffHunk})` : ""),
        );
        continue;
      }

      const ghPr = prByBranch.get(route.stackedPr.head_branch);
      if (ghPr && route.anchor?.inDiffHunk) {
        await ghApi(token, "POST", `/repos/${mirror.mirror_repo}/pulls/${ghPr.number}/comments`, {
          body: commentBody,
          commit_id: ghPr.head.sha,
          path: route.anchor.path,
          line: route.anchor.line,
          side: "RIGHT",
        });
        console.log(
          `  [ok] posted inline diff review thread for ${item.findingId} on PR #${ghPr.number} (${route.anchor.path}:${route.anchor.line})`,
        );
      } else {
        const labels = [
          ...mirrorLabelsForFinding({ severity: item.severity, findingType: item.findingType, kind: "issue" }),
          ...(route.stackedPr.label ? [route.stackedPr.label] : []),
        ];
        const issueTitle = sanitizeMirrorOutbound(`[Upstream PR ${route.stackedPr.upstream_pr}] ${item.title}`).slice(0, 180);
        const created = await ghApi<{ number: number }>(token, "POST", `/repos/${mirror.mirror_repo}/issues`, {
          title: issueTitle,
          body: commentBody,
          labels,
        });
        console.log(`  [ok] opened PR-isolated issue #${created.number} for ${item.findingId} (${route.stackedPr.id})`);
      }
    }
  } finally {
    rmSync(scratch, { recursive: true, force: true });
  }
}

async function main(): Promise<void> {
  const args = parseArgs(process.argv.slice(2));
  const cfg = loadMirrorsConfig(args.repoRoot);
  if (!cfg) throw new Error(`Missing config/mirrors.yaml in ${args.repoRoot}`);

  const selected = cfg.mirrors.filter((m) => {
    if (!m.stacked_prs || m.stacked_prs.length === 0) return false;
    if (args.only && args.only.length > 0) return args.only.includes(m.key);
    return args.all;
  });

  if (selected.length === 0) {
    throw new Error(`No stacked-PR mirrors matched selection (pass --all or --only <key>).`);
  }

  for (const mirror of selected) {
    if (args.onboard) {
      await onboardStackedMirror(mirror, args.dryRun);
    }
    if (args.publishReviews || (!args.onboard && args.dryRun)) {
      await publishIsolatedReviews(args.repoRoot, mirror, args.dryRun);
    }
  }
}

if (import.meta.main) {
  main().catch((err) => {
    console.error(err);
    process.exit(1);
  });
}
