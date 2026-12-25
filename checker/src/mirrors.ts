import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { parse } from "yaml";
import type { PinFrontMatter, RecordFile } from "./model.ts";

export type MirrorSyncMode = "pin" | "branch";
export type MirrorScope = "impl" | "spec-only";
export type MirrorPublishMode = "curated" | "issues";

export type MirrorActorTier =
  | "upstream_maintainer"
  | "implementer"
  | "shrincs_maintainer"
  | "trusted"
  | "community";

export type MirrorUsefulness = "useful" | "not-useful" | "needs-info";

export type MirrorDisposition =
  | "confirmed"
  | "already-fixed"
  | "intended-behavior"
  | "noise"
  | "invalid"
  | "needs-repro";

export type MirrorSeveritySignal = "lower" | "higher";

export interface MirrorPatchWriterConfig {
  enabled: boolean;
  test_command?: string;
  /** Optional lightweight command run when a proposal ONLY edits docs/markdown (otherwise docs-only patches skip full compilation). */
  docs_test_command?: string;
  /** Optional per-mirror test timeout in seconds (defaults to 180). */
  test_timeout_sec?: number;
  max_files?: number;
  max_changed_lines?: number;
}

export interface MirrorStackedPrConfig {
  /** Short stable identifier within the mirror (e.g. `"pr-6"`, `"pr-7"`, `"pr-4"`). */
  id: string;
  /** Upstream pull request number mirrored in isolation. */
  upstream_pr: number;
  /** Pin key corresponding to this PR's head tree. */
  pin_key: string;
  /** Clean mirror base branch for this PR (e.g. `"main"` or `"upstream/pr-6-hashstone-crypto"`). */
  base_branch: string;
  /** Clean mirror head branch for this PR. */
  head_branch: string;
  /** Upstream base commit SHA before this PR's changes. */
  diff_base: string;
  /** Upstream head commit SHA for this PR. */
  commit: string;
  /** Optional PR isolation label applied on the mirror (e.g. `"pr: upstream-6"`). */
  label?: string;
  /** Optional human-facing title for the mirrored PR. */
  title?: string;
}

export interface MirrorEntryConfig {
  key: string;
  pin_key: string;
  /** Optional additional pin keys whose findings also route to this mirror (e.g., `bip-impl`, `bip-vectors`, `bip`). */
  extra_pin_keys?: string[];
  /** `"spec-only"` excludes findings targeting external implementations that only cite the spec as reference. */
  scope?: MirrorScope;
  /** `"curated"` lets the 6h sync Lambda reconcile/track while the proposal pipeline publishes consolidated Draft PRs & grouped Decision Issues. */
  publish_mode?: MirrorPublishMode;
  source_repo: string;
  mirror_repo: string;
  enabled: boolean;
  sync_mode?: MirrorSyncMode;
  license_opt_in?: string;
  /** Optional stacked upstream PR chain mirrored as isolated clean branches/PRs for per-PR review commentary. */
  stacked_prs?: MirrorStackedPrConfig[];
  upstream_maintainers: Array<number | string>;
  trusted_reviewers: Array<number | string>;
  patch_writer?: MirrorPatchWriterConfig;
}

/** Return all unique pin keys routed to a mirror entry (primary `pin_key` first, followed by `extra_pin_keys`). */
export function mirrorPinKeys(entry: MirrorEntryConfig): string[] {
  const keys = [entry.pin_key, ...(entry.extra_pin_keys ?? [])].map((k) => k.trim()).filter(Boolean);
  return [...new Set(keys)];
}

const SPEC_REFERENCE_PINS = new Set([
  "bip",
  "bip-src",
  "bip-impl",
  "bip-vectors",
  "ext-bip363",
  "ext-hashstone-bips",
  "sa",
  "sa-lean-1",
  "sa-lean-2",
  "csm",
]);
const SPEC_ANALYSIS_COMPANION_PINS = new Set(["sa", "sa-lean-1", "sa-lean-2", "ext-bip363"]);
const PIN_ID_PREFIX_RE = /^PIN-(?:R\d+|EXT)-/;
const META_REBUTTAL_RE = /\b(?:graveyard record|the prior analysis|prior analysis['’]?s|contradicts graveyard|null-result graveyard|mutation [a-z]\b)\b/i;
const EXTERNAL_IMPL_IN_SPEC_RE =
  /\b(?:wasabi|wabisabi|appliedpqc|shrincs-mpc|hashsigs-rs|bdk-dev|bdk_shrincs|bdk wallet|wallet crate|mpc crate|family b|libshrincs|spec\.v|flockroot|chialisp|rue-shrincs|ledger_shrincs|simplicity|hashcover)\b/i;

export interface MirrorScopeFindingInput {
  pinKeys: readonly string[];
  targets?: readonly string[];
  severity: string;
  findingType?: string;
  misalignment?: boolean;
  title?: string;
  summary?: string;
}

/**
 * Determine whether a live accepted finding genuinely belongs on a given mirror repository.
 *
 * - Excludes internal graveyard/prior-analysis meta rebuttals so maintainers only see real repo findings,
 *   while keeping genuine repo-targeting misalignment findings (unless `exclude_misalignment: true`).
 * - Excludes `informational` + `math` academic parameter notes when `exclude_informational_math` is on.
 * - For `scope: "spec-only"` mirrors (e.g., `shrincsnet/review-shrincs-bip`), rejects any finding that pins,
 *   targets, or describes an external implementation repository even if it cites the BIP as a reference oracle.
 * - For `scope: "impl"` mirrors, requires the finding to pin this mirror and either have no other non-spec
 *   implementation pins or explicitly name this mirror in `targets`.
 */
export function findingBelongsToMirror(
  finding: MirrorScopeFindingInput,
  mirror: MirrorEntryConfig,
  defaults?: Partial<MirrorsDefaults>,
): boolean {
  if (defaults?.exclude_misalignment === true && finding.misalignment) return false;
  if (
    (defaults?.exclude_informational_math ?? true) &&
    finding.severity.toLowerCase() === "informational" &&
    (finding.findingType ?? "").toLowerCase() === "math"
  ) {
    return false;
  }

  const headText = `${finding.title ?? ""} ${(finding.summary ?? "").slice(0, 220)}`;
  if (META_REBUTTAL_RE.test(headText)) return false;

  const mKeys = new Set(mirrorPinKeys(mirror));
  const pins = [...new Set(finding.pinKeys.map((k) => k.replace(PIN_ID_PREFIX_RE, "").trim()).filter(Boolean))];
  if (!pins.some((k) => mKeys.has(k))) return false;

  const targets = (finding.targets ?? []).map((t) => t.trim()).filter(Boolean);

  if (mirror.scope === "spec-only") {
    if (EXTERNAL_IMPL_IN_SPEC_RE.test(headText)) return false;
    const allowedPins = new Set([...mKeys, ...SPEC_ANALYSIS_COMPANION_PINS]);
    if (pins.some((k) => !allowedPins.has(k))) return false;
    const hasExternalImplTarget = targets.some((t) => {
      if (PIN_ID_PREFIX_RE.test(t)) return !allowedPins.has(t.replace(PIN_ID_PREFIX_RE, ""));
      if (/^(?:IMP|COD)-/.test(t)) return !/^(?:IMP|COD)-(?:bip|sa)(?:-|$)/.test(t);
      return false;
    });
    return !hasExternalImplTarget;
  }

  const nonSpecPins = pins.filter((k) => !SPEC_REFERENCE_PINS.has(k));
  if (nonSpecPins.length > 0 && nonSpecPins.every((k) => mKeys.has(k))) return true;
  return targets.some((t) => {
    const cleanPin = t.replace(PIN_ID_PREFIX_RE, "");
    if (mKeys.has(cleanPin)) return true;
    for (const k of mKeys) {
      if (t === `IMP-${k}` || t === `COD-${k}` || t.startsWith(`COD-${k}-`)) return true;
    }
    return false;
  });
}

export interface MirrorsDefaults {
  sync_mode: MirrorSyncMode;
  publish_mode?: MirrorPublishMode;
  publish_states: string[];
  issue_fallback: boolean;
  draft_repro_prs: boolean;
  exclude_misalignment?: boolean;
  exclude_informational_math?: boolean;
  auto_second_look_on: MirrorDisposition[];
  patch_writer: {
    enabled: boolean;
    max_files: number;
    max_changed_lines: number;
  };
}

export interface MirrorsConfig {
  version: number;
  mirror_org: string;
  defaults: MirrorsDefaults;
  mirrors: MirrorEntryConfig[];
}

export interface MirrorConfigIssue {
  key: string;
  rule: string;
  message: string;
}

const RESTRICTED_LICENSES = new Set(["none", "none stated", "noassertion", "agpl-3.0", "agpl-3.0-only", "agpl-3.0-or-later", "unknown"]);
const REPO_RE = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;

export function loadMirrorsConfig(root: string): MirrorsConfig | null {
  const file = join(root, "config", "mirrors.yaml");
  if (!existsSync(file)) return null;
  const raw = parse(readFileSync(file, "utf8")) as Partial<MirrorsConfig> | null;
  if (!raw || typeof raw !== "object") return null;
  const defaults: MirrorsDefaults = {
    sync_mode: raw.defaults?.sync_mode === "branch" ? "branch" : "pin",
    publish_mode: raw.defaults?.publish_mode === "curated" ? "curated" : "issues",
    publish_states: Array.isArray(raw.defaults?.publish_states) ? raw.defaults.publish_states.map(String) : ["accepted"],
    issue_fallback: raw.defaults?.issue_fallback !== false,
    draft_repro_prs: raw.defaults?.draft_repro_prs !== false,
    exclude_misalignment: raw.defaults?.exclude_misalignment === true,
    exclude_informational_math: raw.defaults?.exclude_informational_math !== false,
    auto_second_look_on: Array.isArray(raw.defaults?.auto_second_look_on)
      ? (raw.defaults.auto_second_look_on as MirrorDisposition[])
      : ["invalid", "intended-behavior", "severity-too-high" as MirrorDisposition],
    patch_writer: {
      enabled: raw.defaults?.patch_writer?.enabled === true,
      max_files: typeof raw.defaults?.patch_writer?.max_files === "number" ? raw.defaults.patch_writer.max_files : 12,
      max_changed_lines:
        typeof raw.defaults?.patch_writer?.max_changed_lines === "number" ? raw.defaults.patch_writer.max_changed_lines : 400,
    },
  };
  return {
    version: Number(raw.version ?? 1),
    mirror_org: String(raw.mirror_org ?? "shrincsnet"),
    defaults,
    mirrors: Array.isArray(raw.mirrors)
      ? raw.mirrors.map((m) => {
          const extraPinKeys = Array.isArray(m.extra_pin_keys)
            ? m.extra_pin_keys.map(String).map((s) => s.trim()).filter(Boolean)
            : [];
          const stackedPrs: MirrorStackedPrConfig[] = Array.isArray(m.stacked_prs)
            ? m.stacked_prs.map((sp) => ({
                id: String(sp?.id ?? "").trim(),
                upstream_pr: Number(sp?.upstream_pr ?? 0),
                pin_key: String(sp?.pin_key ?? "").trim(),
                base_branch: String(sp?.base_branch ?? "").trim(),
                head_branch: String(sp?.head_branch ?? "").trim(),
                diff_base: String(sp?.diff_base ?? "").trim(),
                commit: String(sp?.commit ?? "").trim(),
                ...(typeof sp?.label === "string" && sp.label.trim() ? { label: sp.label.trim() } : {}),
                ...(typeof sp?.title === "string" && sp.title.trim() ? { title: sp.title.trim() } : {}),
              }))
            : [];
          return {
            key: String(m.key ?? ""),
            pin_key: String(m.pin_key ?? ""),
            ...(extraPinKeys.length > 0 ? { extra_pin_keys: extraPinKeys } : {}),
            ...(m.scope === "spec-only" || m.scope === "impl" ? { scope: m.scope } : {}),
            ...(m.publish_mode === "curated" || m.publish_mode === "issues" ? { publish_mode: m.publish_mode } : {}),
            source_repo: String(m.source_repo ?? ""),
            mirror_repo: String(m.mirror_repo ?? ""),
            enabled: m.enabled !== false,
            ...(m.sync_mode ? { sync_mode: m.sync_mode } : {}),
            ...(typeof m.license_opt_in === "string" && m.license_opt_in.trim() ? { license_opt_in: m.license_opt_in.trim() } : {}),
            ...(stackedPrs.length > 0 ? { stacked_prs: stackedPrs } : {}),
            upstream_maintainers: Array.isArray(m.upstream_maintainers) ? m.upstream_maintainers : [],
            trusted_reviewers: Array.isArray(m.trusted_reviewers) ? m.trusted_reviewers : [],
            ...(m.patch_writer ? { patch_writer: m.patch_writer } : {}),
          };
        })
      : [],
  };
}

/**
 * Validate `config/mirrors.yaml` against Protocol F4 (`shrincsnet/*` only), active pins, and license opt-in policy.
 */
export function validateMirrorsConfig(
  cfg: MirrorsConfig,
  pins: readonly RecordFile<PinFrontMatter>[],
  currentBaseline?: string,
): MirrorConfigIssue[] {
  const issues: MirrorConfigIssue[] = [];
  if (cfg.mirror_org !== "shrincsnet") {
    issues.push({
      key: "mirror_org",
      rule: "mirror.f4-org-only",
      message: `mirror_org must be "shrincsnet" (Protocol F4), got "${cfg.mirror_org}"`,
    });
  }

  const activePinsByKey = new Map<string, PinFrontMatter>();
  for (const p of pins) {
    const bl = String(p.data.baseline ?? "");
    if (!currentBaseline || bl === currentBaseline || bl === "EXT" || bl === "external") {
      activePinsByKey.set(p.data.key, p.data);
    }
  }

  const seenKeys = new Set<string>();
  const seenMirrorRepos = new Set<string>();

  for (const m of cfg.mirrors) {
    const key = m.key || "<empty>";
    if (!/^[a-z0-9][a-z0-9-]*$/.test(m.key)) {
      issues.push({ key, rule: "mirror.key-format", message: `invalid mirror key "${m.key}"` });
    }
    if (seenKeys.has(m.key)) {
      issues.push({ key, rule: "mirror.duplicate-key", message: `duplicate mirror key "${m.key}"` });
    }
    seenKeys.add(m.key);

    if (!REPO_RE.test(m.source_repo)) {
      issues.push({ key, rule: "mirror.source-repo", message: `invalid source_repo "${m.source_repo}"` });
    }
    if (!REPO_RE.test(m.mirror_repo) || !m.mirror_repo.toLowerCase().startsWith("shrincsnet/")) {
      issues.push({
        key,
        rule: "mirror.f4-mirror-repo",
        message: `mirror_repo "${m.mirror_repo}" must live inside the shrincsnet organisation (Protocol F4)`,
      });
    }
    if (m.mirror_repo.toLowerCase() === m.source_repo.toLowerCase()) {
      issues.push({
        key,
        rule: "mirror.distinct-repo",
        message: `mirror_repo "${m.mirror_repo}" must be a dedicated clean mirror fork, not the source_repo itself`,
      });
    }
    const lowerMirror = m.mirror_repo.toLowerCase();
    if (seenMirrorRepos.has(lowerMirror)) {
      issues.push({ key, rule: "mirror.duplicate-repo", message: `duplicate mirror_repo "${m.mirror_repo}"` });
    }
    seenMirrorRepos.add(lowerMirror);

    const mode = m.sync_mode ?? cfg.defaults.sync_mode;
    if (mode !== "pin" && mode !== "branch") {
      issues.push({ key, rule: "mirror.sync-mode", message: `invalid sync_mode "${String(mode)}"` });
    }

    const allPinKeys = mirrorPinKeys(m);
    if (allPinKeys.length === 0) {
      issues.push({
        key,
        rule: "mirror.unknown-pin",
        message: `pin_key "${m.pin_key}" not found in active baseline (${currentBaseline ?? "any"}) or external pins`,
      });
      continue;
    }

    for (const pk of allPinKeys) {
      const pin = activePinsByKey.get(pk);
      if (!pin) {
        issues.push({
          key,
          rule: "mirror.unknown-pin",
          message: `pin_key "${pk}" not found in active baseline (${currentBaseline ?? "any"}) or external pins`,
        });
        continue;
      }

      const lic = String(pin.license ?? "unknown").trim().toLowerCase();
      const restricted = RESTRICTED_LICENSES.has(lic) || lic.includes("agpl");
      if (m.enabled && restricted && !m.license_opt_in) {
        issues.push({
          key,
          rule: "mirror.license-opt-in-required",
          message: `pin "${pk}" has license "${pin.license}"; mirroring requires explicit license_opt_in rationale`,
        });
      }
    }

    if (m.stacked_prs && m.stacked_prs.length > 0) {
      const mirrorKeySet = new Set(allPinKeys);
      const seenStackIds = new Set<string>();
      const seenHeadBranches = new Set<string>();
      for (const sp of m.stacked_prs) {
        if (!/^[a-z0-9][a-z0-9-]*$/.test(sp.id) || seenStackIds.has(sp.id)) {
          issues.push({
            key,
            rule: "mirror.stacked-pr-id",
            message: `invalid or duplicate stacked_prs id "${sp.id}"`,
          });
        }
        seenStackIds.add(sp.id);
        if (!Number.isSafeInteger(sp.upstream_pr) || sp.upstream_pr <= 0) {
          issues.push({
            key,
            rule: "mirror.stacked-pr-number",
            message: `stacked_prs "${sp.id}" requires a positive upstream_pr number`,
          });
        }
        if (!mirrorKeySet.has(sp.pin_key)) {
          issues.push({
            key,
            rule: "mirror.stacked-pr-pin",
            message: `stacked_prs "${sp.id}" pin_key "${sp.pin_key}" must belong to mirror pin keys (${allPinKeys.join(", ")})`,
          });
        }
        if (!sp.base_branch || !sp.head_branch || sp.base_branch === sp.head_branch || seenHeadBranches.has(sp.head_branch)) {
          issues.push({
            key,
            rule: "mirror.stacked-pr-branch",
            message: `stacked_prs "${sp.id}" has invalid or duplicate base/head branches ("${sp.base_branch}" -> "${sp.head_branch}")`,
          });
        }
        seenHeadBranches.add(sp.head_branch);
        if (!/^[0-9a-f]{40}$/.test(sp.diff_base) || !/^[0-9a-f]{40}$/.test(sp.commit)) {
          issues.push({
            key,
            rule: "mirror.stacked-pr-sha",
            message: `stacked_prs "${sp.id}" requires full 40-hex diff_base and commit SHAs`,
          });
        }
      }
    }
  }

  return issues;
}

export interface ParsedMirrorSignal {
  usefulness: MirrorUsefulness | null;
  disposition: MirrorDisposition | null;
  severity_signal: MirrorSeveritySignal | null;
  triggers_second_look: boolean;
}

/**
 * Normalize GitHub labels + optional comment slash commands into canonical mirror classification signals.
 */
export function parseMirrorSignals(labels: readonly string[], body = ""): ParsedMirrorSignal {
  const set = new Set(labels.map((l) => l.trim().toLowerCase()));
  const text = body.trim();

  // Optional comment slash commands (single-word directives at start of line).
  if (/^\/useful\b/im.test(text)) set.add("useful");
  if (/^\/not-useful\b/im.test(text)) set.add("not-useful");
  if (/^\/intended\b/im.test(text)) set.add("intended-behavior");
  if (/^\/wontfix\b/im.test(text)) set.add("intended-behavior");
  if (/^\/invalid\b/im.test(text)) set.add("invalid");
  if (/^\/fixed\b/im.test(text)) set.add("already-fixed");
  if (/^\/needs-repro\b/im.test(text)) set.add("needs-repro");
  if (/^\/severity-lower\b/im.test(text)) set.add("severity-too-high");
  if (/^\/severity-higher\b/im.test(text)) set.add("severity-too-low");

  let usefulness: MirrorUsefulness | null = null;
  let disposition: MirrorDisposition | null = null;
  let severity_signal: MirrorSeveritySignal | null = null;

  if (set.has("invalid") || set.has("false-positive")) {
    usefulness = "not-useful";
    disposition = "invalid";
  } else if (set.has("intended-behavior") || set.has("wontfix")) {
    usefulness = "not-useful";
    disposition = "intended-behavior";
  } else if (set.has("not-useful") || set.has("noise")) {
    usefulness = "not-useful";
    disposition = "noise";
  } else if (set.has("already-fixed")) {
    usefulness = "useful";
    disposition = "already-fixed";
  } else if (set.has("useful")) {
    usefulness = "useful";
    disposition = "confirmed";
  } else if (set.has("needs-repro") || set.has("needs-info")) {
    usefulness = "needs-info";
    disposition = "needs-repro";
  }

  if (set.has("severity-too-high")) severity_signal = "lower";
  else if (set.has("severity-too-low")) severity_signal = "higher";

  const triggers_second_look =
    disposition === "invalid" ||
    disposition === "intended-behavior" ||
    severity_signal === "lower";

  return { usefulness, disposition, severity_signal, triggers_second_look };
}

/** True when the actor tier has final say over mirror classifications. */
export function isAuthoritativeMirrorTier(tier: MirrorActorTier): boolean {
  return tier === "upstream_maintainer" || tier === "implementer" || tier === "shrincs_maintainer";
}

export interface DiffHunkRange {
  start: number;
  end: number;
}

/** Map of normalized file path -> added/modified RIGHT-side line ranges in a PR's `diff_base..commit` unified diff. */
export type PrDiffIndex = Map<string, DiffHunkRange[]>;

/**
 * Parse `git diff --unified=0 <diff_base> <commit>` output into per-file RIGHT-side added/modified line ranges.
 */
export function parseUnifiedZeroDiffIndex(diffText: string): PrDiffIndex {
  const index: PrDiffIndex = new Map();
  let currentFile: string | null = null;
  for (const rawLine of diffText.split("\n")) {
    const line = rawLine.replace(/\r$/, "");
    if (line.startsWith("+++ ")) {
      const target = line.slice(4).trim();
      if (target === "/dev/null") {
        currentFile = null;
      } else {
        currentFile = target.startsWith("b/") ? target.slice(2) : target;
        if (!index.has(currentFile)) index.set(currentFile, []);
      }
      continue;
    }
    if (!currentFile || !line.startsWith("@@ ")) continue;
    const m = /^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@/.exec(line);
    if (!m) continue;
    const start = Number.parseInt(m[1]!, 10);
    const count = m[2] !== undefined ? Number.parseInt(m[2]!, 10) : 1;
    if (count <= 0) {
      index.get(currentFile)!.push({ start: Math.max(1, start), end: Math.max(1, start) });
    } else {
      index.get(currentFile)!.push({ start, end: start + count - 1 });
    }
  }
  return index;
}

export function parsePinLineSpan(lines: string | undefined): DiffHunkRange | null {
  if (!lines) return null;
  const m = /^(\d+)(?:-(\d+))?$/.exec(lines.trim());
  if (!m) return null;
  const start = Number.parseInt(m[1]!, 10);
  const end = m[2] ? Number.parseInt(m[2]!, 10) : start;
  if (!Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start <= 0 || end < start) return null;
  return { start, end };
}

function rangesOverlap(a: DiffHunkRange, b: DiffHunkRange): boolean {
  return a.start <= b.end && b.start <= a.end;
}

export interface FindingPinLocation {
  pin: string;
  path?: string;
  lines?: string;
}

export interface StackedPrRouteInput {
  findingId: string;
  pins: readonly FindingPinLocation[];
  targets?: readonly string[];
}

export interface StackedPrRouteDecision {
  stackedPr: MirrorStackedPrConfig;
  reason: "diff-hunk" | "diff-file" | "target-id" | "pin-key" | "fallback-top";
  anchor?: {
    path: string;
    line: number;
    inDiffHunk: boolean;
  };
}

/**
 * Deterministically isolate a finding to a single `MirrorStackedPrConfig` within a stacked-PR mirror:
 *  1. Exact `(file, line)` overlap with a PR's `diff_base..commit` hunks (handles files edited by multiple stacked PRs).
 *  2. File touched exclusively in one PR's `diff_base..commit` diff.
 *  3. Explicit target node naming the PR (`COD-*-pr6-*`, `COD-*-pr7-*`, or `PIN-EXT-<pin_key>`).
 *  4. First matching `pin_key` on `pins`.
 *  5. Top-of-stack PR fallback (for post-merge untouched callers).
 */
export function routeFindingToStackedPr(
  input: StackedPrRouteInput,
  mirror: MirrorEntryConfig,
  diffByPrId?: ReadonlyMap<string, PrDiffIndex>,
): StackedPrRouteDecision | null {
  const stack = mirror.stacked_prs ?? [];
  if (stack.length === 0) return null;

  const mirrorPins = new Set(mirrorPinKeys(mirror));
  const relevantPins = input.pins
    .map((p) => ({
      pinKey: p.pin.replace(PIN_ID_PREFIX_RE, "").trim(),
      path: p.path?.trim().replace(/^\/+/, "") || undefined,
      span: parsePinLineSpan(p.lines),
    }))
    .filter((p) => mirrorPins.has(p.pinKey));

  if (diffByPrId && diffByPrId.size > 0) {
    for (const loc of relevantPins) {
      if (!loc.path || !loc.span) continue;
      for (const pr of stack) {
        const hunks = diffByPrId.get(pr.id)?.get(loc.path);
        if (!hunks || hunks.length === 0) continue;
        const hit = hunks.find((h) => rangesOverlap(loc.span!, h));
        if (hit) {
          const anchorLine = Math.min(Math.max(loc.span.start, hit.start), hit.end);
          return {
            stackedPr: pr,
            reason: "diff-hunk",
            anchor: { path: loc.path, line: anchorLine, inDiffHunk: true },
          };
        }
      }
    }

    for (const loc of relevantPins) {
      if (!loc.path) continue;
      const touching = stack.filter((pr) => diffByPrId.get(pr.id)?.has(loc.path!));
      if (touching.length === 1) {
        const pr = touching[0]!;
        const hunks = diffByPrId.get(pr.id)!.get(loc.path)!;
        const firstHunk = hunks[0];
        return {
          stackedPr: pr,
          reason: "diff-file",
          ...(firstHunk ? { anchor: { path: loc.path, line: firstHunk.start, inDiffHunk: true } } : {}),
        };
      }
    }
  }

  const targets = (input.targets ?? []).map((t) => t.trim()).filter(Boolean);
  for (const t of targets) {
    const mPr = /(?:^|-)pr(\d+)(?:-|$)/i.exec(t);
    if (mPr) {
      const prNum = Number.parseInt(mPr[1]!, 10);
      const hit = stack.find((pr) => pr.upstream_pr === prNum);
      if (hit) {
        const loc = relevantPins.find((p) => p.path);
        return {
          stackedPr: hit,
          reason: "target-id",
          ...(loc?.path ? { anchor: { path: loc.path, line: loc.span?.start ?? 1, inDiffHunk: false } } : {}),
        };
      }
    }
    const cleanPin = t.replace(PIN_ID_PREFIX_RE, "");
    const byPinTarget = stack.find((pr) => pr.pin_key === cleanPin);
    if (byPinTarget) {
      const loc = relevantPins.find((p) => p.pinKey === cleanPin && p.path);
      return {
        stackedPr: byPinTarget,
        reason: "target-id",
        ...(loc?.path ? { anchor: { path: loc.path, line: loc.span?.start ?? 1, inDiffHunk: false } } : {}),
      };
    }
  }

  for (const loc of relevantPins) {
    const hit = stack.find((pr) => pr.pin_key === loc.pinKey);
    if (hit) {
      return {
        stackedPr: hit,
        reason: "pin-key",
        ...(loc.path ? { anchor: { path: loc.path, line: loc.span?.start ?? 1, inDiffHunk: false } } : {}),
      };
    }
  }

  const top = stack[stack.length - 1]!;
  const loc = relevantPins.find((p) => p.path);
  return {
    stackedPr: top,
    reason: "fallback-top",
    ...(loc?.path ? { anchor: { path: loc.path, line: loc.span?.start ?? 1, inDiffHunk: false } } : {}),
  };
}
