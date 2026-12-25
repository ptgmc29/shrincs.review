import { readdirSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { parseFrontMatter } from "../src/frontmatter.ts";
import type { PinFrontMatter, RecordFile } from "../src/model.ts";
import {
  findingBelongsToMirror,
  isAuthoritativeMirrorTier,
  loadMirrorsConfig,
  mirrorPinKeys,
  parseMirrorSignals,
  parseUnifiedZeroDiffIndex,
  routeFindingToStackedPr,
  validateMirrorsConfig,
} from "../src/mirrors.ts";

const ROOT = resolve(import.meta.dirname, "..", "..");

function loadActivePins(root: string, current: string): RecordFile<PinFrontMatter>[] {
  const dirs = [join(root, "baseline", current), join(root, "baseline", "external")];
  const pins: RecordFile<PinFrontMatter>[] = [];
  for (const dir of dirs) {
    for (const file of readdirSync(dir)) {
      if (!file.startsWith("PIN-") || !file.endsWith(".md")) continue;
      const full = join(dir, file);
      const parsed = parseFrontMatter(readFileSync(full, "utf8"));
      pins.push({ path: full, data: parsed.data as unknown as PinFrontMatter, body: parsed.body });
    }
  }
  return pins;
}

describe("config/mirrors.yaml validation & signal parsing", () => {
  it("loads and validates the live config/mirrors.yaml cleanly against baseline/CURRENT", () => {
    const cfg = loadMirrorsConfig(ROOT);
    expect(cfg).not.toBeNull();
    expect(cfg!.mirrors.length).toBeGreaterThanOrEqual(6);
    const shrincsBip = cfg!.mirrors.find((m) => m.key === "shrincs-bip");
    expect(shrincsBip).toBeDefined();
    expect(mirrorPinKeys(shrincsBip!)).toEqual(["bip-src", "bip-impl", "bip-vectors", "bip"]);
    const current = readFileSync(join(ROOT, "baseline", "CURRENT"), "utf8").trim();
    const pins = loadActivePins(ROOT, current);
    const issues = validateMirrorsConfig(cfg!, pins, current);
    expect(issues).toEqual([]);
  });

  it("validates extra_pin_keys for unknown pins and missing license_opt_in", () => {
    const current = readFileSync(join(ROOT, "baseline", "CURRENT"), "utf8").trim();
    const pins = loadActivePins(ROOT, current);
    const issues = validateMirrorsConfig(
      {
        version: 1,
        mirror_org: "shrincsnet",
        defaults: {
          sync_mode: "pin",
          publish_states: ["accepted"],
          issue_fallback: true,
          draft_repro_prs: true,
          auto_second_look_on: ["invalid"],
          patch_writer: { enabled: false, max_files: 10, max_changed_lines: 300 },
        },
        mirrors: [
          {
            key: "bip-bad-extra",
            pin_key: "bip-src",
            extra_pin_keys: ["bip-impl", "does-not-exist"],
            source_repo: "SHRINCS/shrincs-bip",
            mirror_repo: "shrincsnet/review-shrincs-bip",
            enabled: true,
            upstream_maintainers: [],
            trusted_reviewers: [],
          },
        ],
      },
      pins,
      current,
    );
    const rules = new Set(issues.map((i) => i.rule));
    expect(rules.has("mirror.unknown-pin")).toBe(true);
    expect(rules.has("mirror.license-opt-in-required")).toBe(true);
  });

  it("rejects non-shrincsnet mirror repos (Protocol F4) and unlicensed mirrors without opt-in", () => {
    const current = readFileSync(join(ROOT, "baseline", "CURRENT"), "utf8").trim();
    const pins = loadActivePins(ROOT, current);
    const issues = validateMirrorsConfig(
      {
        version: 1,
        mirror_org: "external-org",
        defaults: {
          sync_mode: "pin",
          publish_states: ["accepted"],
          issue_fallback: true,
          draft_repro_prs: true,
          auto_second_look_on: ["invalid"],
          patch_writer: { enabled: false, max_files: 10, max_changed_lines: 300 },
        },
        mirrors: [
          {
            key: "bad-org",
            pin_key: "libshrincs",
            source_repo: "SHRINCS/libshrincs",
            mirror_repo: "SHRINCS/libshrincs",
            enabled: true,
            upstream_maintainers: [],
            trusted_reviewers: [],
          },
          {
            key: "agpl-unopted",
            pin_key: "famC-quip",
            source_repo: "QuipNetwork/hashsigs-rs",
            mirror_repo: "shrincsnet/review-hashsigs-rs",
            enabled: true,
            upstream_maintainers: [],
            trusted_reviewers: [],
          },
        ],
      },
      pins,
      current,
    );
    const rules = new Set(issues.map((i) => i.rule));
    expect(rules.has("mirror.f4-org-only")).toBe(true);
    expect(rules.has("mirror.f4-mirror-repo")).toBe(true);
    expect(rules.has("mirror.distinct-repo")).toBe(true);
    expect(rules.has("mirror.license-opt-in-required")).toBe(true);
  });

  it("normalizes GitHub labels and slash commands and distinguishes authoritative tiers", () => {
    expect(parseMirrorSignals(["useful"])).toEqual({
      usefulness: "useful",
      disposition: "confirmed",
      severity_signal: null,
      triggers_second_look: false,
    });
    expect(parseMirrorSignals(["intended-behavior", "severity-too-high"])).toEqual({
      usefulness: "not-useful",
      disposition: "intended-behavior",
      severity_signal: "lower",
      triggers_second_look: true,
    });
    expect(parseMirrorSignals([], "/invalid cannot reproduce on pinned commit")).toEqual({
      usefulness: "not-useful",
      disposition: "invalid",
      severity_signal: null,
      triggers_second_look: true,
    });
    expect(isAuthoritativeMirrorTier("upstream_maintainer")).toBe(true);
    expect(isAuthoritativeMirrorTier("implementer")).toBe(true);
    expect(isAuthoritativeMirrorTier("shrincs_maintainer")).toBe(true);
    expect(isAuthoritativeMirrorTier("trusted")).toBe(false);
    expect(isAuthoritativeMirrorTier("community")).toBe(false);
  });

  it("strictly scopes spec-only mirrors (shrincs-bip) away from external impls, misalignment rebuttals, and informational math", () => {
    const cfg = loadMirrorsConfig(ROOT)!;
    const bipMirror = cfg.mirrors.find((m) => m.key === "shrincs-bip")!;
    expect(bipMirror.scope).toBe("spec-only");

    // Genuine BIP spec defect -> INCLUDED
    expect(
      findingBelongsToMirror(
        { pinKeys: ["bip", "bip-src"], targets: ["PIN-R4-bip"], severity: "medium", findingType: "discrepancy" },
        bipMirror,
        cfg.defaults,
      ),
    ).toBe(true);

    // BIP + Security Analysis cross-check -> INCLUDED
    expect(
      findingBelongsToMirror(
        { pinKeys: ["bip", "sa"], targets: ["PIN-R4-bip", "PIN-R4-sa"], severity: "medium", findingType: "sec" },
        bipMirror,
        cfg.defaults,
      ),
    ).toBe(true);

    // External impl (hashsigs-rs / AppliedPQC / bdk-dev) citing BIP as oracle -> EXCLUDED
    expect(
      findingBelongsToMirror(
        { pinKeys: ["bip", "famC-quip"], targets: ["PIN-R4-bip", "IMP-famC-quip"], severity: "medium", findingType: "impl-bug" },
        bipMirror,
        cfg.defaults,
      ),
    ).toBe(false);

    // External target (e.g., Wasabi WabiSabi targeting COD-net-wallet-signer) even if pins only list bip-impl -> EXCLUDED
    expect(
      findingBelongsToMirror(
        { pinKeys: ["bip-impl"], targets: ["COD-net-wallet-signer", "PIN-R4-bip-impl"], severity: "medium", findingType: "discrepancy" },
        bipMirror,
        cfg.defaults,
      ),
    ).toBe(false);

    // Genuine BIP misalignment finding -> INCLUDED (meta rebuttals & external impls are filtered separately)
    expect(
      findingBelongsToMirror(
        {
          pinKeys: ["bip"],
          targets: ["PIN-R4-bip"],
          severity: "medium",
          findingType: "discrepancy",
          misalignment: true,
          title: "FORS diagram mislabels public-key compression hash as H instead of T_k",
        },
        bipMirror,
        cfg.defaults,
      ),
    ).toBe(true);

    // Meta graveyard rebuttal -> EXCLUDED
    expect(
      findingBelongsToMirror(
        {
          pinKeys: ["bip"],
          targets: ["PIN-R4-bip"],
          severity: "medium",
          findingType: "discrepancy",
          misalignment: true,
          title: "Graveyard record incorrectly universalized rejection for a specific verifier mutation",
        },
        bipMirror,
        cfg.defaults,
      ),
    ).toBe(false);

    // External impl mentioned in title on spec-only mirror -> EXCLUDED
    expect(
      findingBelongsToMirror(
        {
          pinKeys: ["bip-impl"],
          targets: ["PIN-R4-bip-impl"],
          severity: "medium",
          findingType: "discrepancy",
          misalignment: true,
          title: "Wasabi WabiSabi protocol lacks per-input vsize declaration for SHRINCS/P2MR inputs",
        },
        bipMirror,
        cfg.defaults,
      ),
    ).toBe(false);

    // Informational academic math note -> EXCLUDED
    expect(
      findingBelongsToMirror(
        { pinKeys: ["bip"], targets: ["PIN-R4-bip"], severity: "informational", findingType: "math" },
        bipMirror,
        cfg.defaults,
      ),
    ).toBe(false);
  });

  it("isolates stacked Bitcoin Hashstone and Hashstone BIPs findings per mirror and per stacked PR hunk", () => {
    const cfg = loadMirrorsConfig(ROOT)!;
    const hashstoneBitcoin = cfg.mirrors.find((m) => m.key === "ext-bitcoin-hashstone")!;
    const hashstoneBips = cfg.mirrors.find((m) => m.key === "ext-hashstone-bips")!;
    expect(hashstoneBitcoin).toBeDefined();
    expect(hashstoneBips).toBeDefined();
    expect(hashstoneBitcoin.stacked_prs?.map((p) => p.upstream_pr)).toEqual([6, 7]);
    expect(hashstoneBips.stacked_prs?.map((p) => p.upstream_pr)).toEqual([4]);

    // 1. Pure Hashstone BIPs PR 4 finding (cross-referencing BIP 363) belongs ONLY to review-hashstone-bips.
    const bipsSpecFinding = {
      pinKeys: ["ext-hashstone-bips", "ext-bip363"],
      targets: ["SPC-hashstone-tapscript-c2"],
      severity: "medium",
      findingType: "ambiguity",
      title: "Tapleaf 0xc2 validation weight assumption ignores OP_DUP key reuse",
    };
    expect(findingBelongsToMirror(bipsSpecFinding, hashstoneBips, cfg.defaults)).toBe(true);
    expect(findingBelongsToMirror(bipsSpecFinding, hashstoneBitcoin, cfg.defaults)).toBe(false);

    // 2. Post-merge C++ finding citing both C++ PR 7 and BIPs PR 4 belongs ONLY to review-bitcoin-hashstone.
    const postMergeImplFinding = {
      pinKeys: ["ext-hashstone-rest", "ext-hashstone-bips", "ext-bip363"],
      targets: ["COD-hashstone-pr7-tapscript-c2", "SPC-hashstone-tapscript-c2"],
      severity: "high",
      findingType: "sec",
      title: "IsWitnessStandard skips script item allowing 6,000-byte inline pushes in 0xc2 leaves",
    };
    expect(findingBelongsToMirror(postMergeImplFinding, hashstoneBitcoin, cfg.defaults)).toBe(true);
    expect(findingBelongsToMirror(postMergeImplFinding, hashstoneBips, cfg.defaults)).toBe(false);

    // 3. Diff-hunk router isolates findings on shared files (touched in both PR 6 and PR 7) to the exact PR hunk.
    const pr6Diff = parseUnifiedZeroDiffIndex(
      [
        "diff --git a/src/crypto/shrincs.cpp b/src/crypto/shrincs.cpp",
        "+++ b/src/crypto/shrincs.cpp",
        "@@ -0,0 +1,420 @@",
        "diff --git a/src/CMakeLists.txt b/src/CMakeLists.txt",
        "+++ b/src/CMakeLists.txt",
        "@@ -180,0 +181,6 @@",
      ].join("\n"),
    );
    const pr7Diff = parseUnifiedZeroDiffIndex(
      [
        "diff --git a/src/script/interpreter.cpp b/src/script/interpreter.cpp",
        "+++ b/src/script/interpreter.cpp",
        "@@ -540,4 +545,80 @@",
        "diff --git a/src/CMakeLists.txt b/src/CMakeLists.txt",
        "+++ b/src/CMakeLists.txt",
        "@@ -410,2 +416,9 @@",
      ].join("\n"),
    );
    const diffByPrId = new Map([
      ["pr-6", pr6Diff],
      ["pr-7", pr7Diff],
    ]);

    // Shared file src/CMakeLists.txt line 183 -> Upstream PR 6
    const rSharedPr6 = routeFindingToStackedPr(
      {
        findingId: "FND-200001",
        pins: [{ pin: "PIN-EXT-ext-hashstone-rest", path: "src/CMakeLists.txt", lines: "182-185" }],
      },
      hashstoneBitcoin,
      diffByPrId,
    );
    expect(rSharedPr6?.stackedPr.upstream_pr).toBe(6);
    expect(rSharedPr6?.reason).toBe("diff-hunk");
    expect(rSharedPr6?.anchor).toEqual({ path: "src/CMakeLists.txt", line: 182, inDiffHunk: true });

    // Shared file src/CMakeLists.txt line 420 -> Upstream PR 7
    const rSharedPr7 = routeFindingToStackedPr(
      {
        findingId: "FND-200002",
        pins: [{ pin: "PIN-EXT-ext-hashstone-rest", path: "src/CMakeLists.txt", lines: "418-422" }],
      },
      hashstoneBitcoin,
      diffByPrId,
    );
    expect(rSharedPr7?.stackedPr.upstream_pr).toBe(7);
    expect(rSharedPr7?.reason).toBe("diff-hunk");
    expect(rSharedPr7?.anchor).toEqual({ path: "src/CMakeLists.txt", line: 418, inDiffHunk: true });

    // Untouched post-merge file in src/secp521r1 delta targeting COD-hashstone-pr6-p521-subtree -> Upstream PR 6 (issue fallback)
    const rSubtreePr6 = routeFindingToStackedPr(
      {
        findingId: "FND-200003",
        pins: [
          {
            pin: "PIN-EXT-ext-hashstone-crypto",
            path: "src/secp521r1/src/field_521_64_impl.h",
            lines: "201-225",
          },
        ],
        targets: ["COD-hashstone-pr6-p521-subtree"],
      },
      hashstoneBitcoin,
      diffByPrId,
    );
    expect(rSubtreePr6?.stackedPr.upstream_pr).toBe(6);
    expect(rSubtreePr6?.anchor?.inDiffHunk).toBe(false);

    // Untouched post-merge Bitcoin Core caller targeting COD-hashstone-postmerge-core-callers -> Upstream PR 7
    const rCoreCallerPr7 = routeFindingToStackedPr(
      {
        findingId: "FND-200004",
        pins: [{ pin: "PIN-EXT-ext-hashstone-rest", path: "src/policy/truc_policy.cpp", lines: "40-65" }],
        targets: ["COD-hashstone-postmerge-core-callers"],
      },
      hashstoneBitcoin,
      diffByPrId,
    );
    expect(rCoreCallerPr7?.stackedPr.upstream_pr).toBe(7);
    expect(rCoreCallerPr7?.anchor?.inDiffHunk).toBe(false);
  });
});
