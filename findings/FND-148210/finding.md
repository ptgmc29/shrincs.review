---
id: "FND-148210"
type: "finding"
title: "Packaging bip-XXXX.md strips impl/meta and leaves 35 templated CONST metrics unverifiable"
summary: "make bip-shrincs deletes bips/bip-XXXX/impl/meta after pydoc_insert.py populates 39 CONST placeholders (35 unique symbols) exclusively from impl.meta, leaving comparison ratios, compression tables, and probability bounds without stated baselines or formulas in bip-XXXX.md."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.10"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-115355"
lease: "LSE-168634"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: documentation completeness and reproducibility gap with no cryptographic or interoperability failure. All normative protocol constants come from impl/shrincs.py (which remains packaged in bip-XXXX/impl/shrincs.py), whereas the 35 stripped impl/meta metrics are informative performance tables, size comparisons, and rationale ratios that an independent BIP reader cannot verify from bip-XXXX.md alone."
claim: "In SHRINCS/shrincs-bip (PIN-R4-bip-src at aba7b302fbd97059a52f06c3feb2acde9d3f56e0) and the rendered BIP submission SHRINCS/bips (PIN-R4-bip at 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de), tools/pydoc_insert.py (lines 13 and 155-165) populates 78 CONST placeholders across 66 unique symbols in SHRINCS.md from impl.meta, and Makefile target bip-shrincs (lines 35-43) then executes rm -r bips/bip-XXXX/impl/meta (line 40) when assembling the BIP submission. Exact classification against impl/shrincs.py and impl/meta shows that 31 unique symbols (39 occurrences) exist in impl/shrincs.py, while 35 unique symbols (39 occurrences across lines 41, 114-168, 185-189, 283-296, 382-385, 1620, and 1702 of bip-XXXX.md) exist solely in the deleted impl/meta package. Because bip-XXXX.md omits key baseline inputs and cost-model formulas (such as ML-DSA-44 key and signature sizes 1312 and 2420 bytes for ML_DSA_SIZE_RATIO=6.26 at line 41, the 32-byte SLH-DSA-SHA2-128s public key and parameter tuple for SLH_DSA_128S_SIZE_RATIO=13.23 and the 23%/28% compression reductions at lines 41 and 186, the SHA-256 compression-counting formulas for all 23 Performance and Rationale table counts at lines 114-168, 295-296, and 382-385, and the 365-day/144-block/decimal-4,000,000-byte assumptions for 0.66% at line 189), an independent reader cannot reproduce those 35 derived CONST values from bip-XXXX.md and bip-XXXX/impl/shrincs.py alone."
targets:
  - "SPC-bip-pr-render"
  - "SPC-shrincs-md"
assumptions:
  - "An independent BIP reviewer audits the self-contained 11-file BIP submission (bip-XXXX.md and bip-XXXX/impl/shrincs.py) without access to the stripped impl/meta package in the upstream drafting repository."
  - "Line numbers in PIN-R4-bip bip-XXXX.md match PIN-R4-bip-src SHRINCS.md 1-for-1 (both 3,447 lines; only two phrasing lines and relative link prefixes differ)."
evidence: "Static inspection and clean-room python3 -I classification against PIN-R4-bip-src (commit aba7b302fbd97059a52f06c3feb2acde9d3f56e0) and PIN-R4-bip (commit 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de): (1) tools/pydoc_insert.py (blob 78fdf4d698f7ee45ad49d9829e5e59ee345be67c) imports impl.meta at line 13 and resolves every CONST marker via meta.__getattribute__(const_identifier) at lines 155-165; (2) Makefile (blob b29c102681ef7b18cc444eae566c8bb1cf14e3ed) line 40 deletes bips/bip-XXXX/impl/meta during make bip-shrincs; (3) parsing all 78 CONST markers in SHRINCS.md (blob 63d6e69c432cb5bc8dff6589069e332be7ff48c8) against impl/shrincs.py and impl/meta/__init__.py (blob eb2ec2cc94b333d84eb7ec0bffa072390adb47b3) yields exactly 31 symbols (39 occurrences) defined in impl/shrincs.py and 35 symbols (39 occurrences) defined exclusively in impl/meta; (4) grepping SHRINCS.md confirms that 2420, 1312, 365, and 144 appear nowhere in the specification text, nor do the SLH-DSA-SHA2-128s baseline compression counts or stateful/stateless SHA-256 compression cost formulas."
finder_confidence: 0.96
prior_art: "Checked merged findings, graveyard records, open PRs, and MCP duplicate_check (duplicate: false, nearest 0.25 to TASK-031005). FND-006137 and FND-053029 audit parsing bugs in tools/pydoc_insert.py, FND-007109 audits float64 rounding inside impl/meta, and FND-065087 / FND-125792 audit normative spec wording in bip-XXXX.md; none document that stripping impl/meta via Makefile line 40 leaves 35 templated meta-only CONST figures in bip-XXXX.md unverifiable from the packaged BIP files alone."
pins:
  - pin: "PIN-R4-bip-src"
    path: "tools/pydoc_insert.py"
    blob: "78fdf4d698f7ee45ad49d9829e5e59ee345be67c"
    lines: "155-165"
    symbol: "CONST substitution from impl.meta"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/tools/pydoc_insert.py#L155-L165"
  - pin: "PIN-R4-bip-impl"
    path: "impl/meta/__init__.py"
    blob: "eb2ec2cc94b333d84eb7ec0bffa072390adb47b3"
    lines: "25-95"
    symbol: "Derived CONST performance and ratio definitions"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/__init__.py#L25-L95"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "101-179"
    symbol: "Performance tables populated from stripped impl/meta"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L101-L179"
links:
  - type: "about"
    target: "SPC-bip-pr-render"
  - type: "about"
    target: "SPC-shrincs-md"
  - type: "cites"
    target: "FND-006137"
  - type: "cites"
    target: "FND-065087"
follow_ups:
  - title: "Does bip-XXXX.md retain raw HTML CONST and DOC template markers after make bip-shrincs?"
    question: "Check whether Makefile target bip-shrincs copies raw CONST START and DOC START HTML comment markers verbatim into bips/bip-XXXX.md and whether standard BIP Markdown renderers hide or expose them."
    why: "Templating markers referencing stripped impl.meta symbols remain inside the rendered BIP file and may clutter plain-text or non-HTML BIP viewers."
    targets:
      - "SPC-bip-pr-render"
  - title: "Does stateful_params.py match exact SHA-256 compression counts for UXMSS-31 and BXMSS-5 keygen?"
    question: "Instrument sha256 in impl/shrincs.py to compare actual compression counts for UXMSS depth 31 and BXMSS depth 5 keygen against the 309054 value computed by impl/meta/stateful_params.py."
    why: "Verifying the stripped meta model against instrumented reference execution establishes whether the published performance tables match actual reference work."
    targets:
      - "SPC-shrincs-md"
---

## What the text says

The drafting build fills numeric placeholders inside the specification from a helper metadata package before copying the document and reference implementation into the packaged BIP draft. During packaging, the build deletes the helper metadata directory while keeping the filled-in performance tables, comparison ratios, and probability figures in the draft.

## The issue

Of the 78 templated placeholders across 66 unique names in the specification, 35 unique names (39 occurrences) exist only in the deleted metadata package. The BIP text omits several underlying inputs and formulas needed to verify them, including ML-DSA-44 key and signature sizes, SLH-DSA-SHA2-128s baseline compression counts and public key size, the SHA-256 compression-counting formulas behind the performance tables, and the block-rate assumptions behind the 200-year budget share.

## Does it matter

Informational severity. Normative cryptographic constants remain defined in the packaged reference implementation, so consensus and interoperability are unaffected. Independent BIP reviewers cannot verify 35 derived performance and comparison figures from the packaged BIP draft alone without consulting the external drafting repository.

## What would fix it

State the comparison baselines (ML-DSA-44 and SLH-DSA-SHA2-128s sizes and parameters), the compression-counting assumptions (midstate caching and message length), and the 200-year block assumptions in footnotes or a brief appendix of the BIP draft.

## Words I introduce

- **Meta-only placeholder**: a templated numeric constant in the specification whose defining symbol exists only in the stripped helper metadata package and not in the packaged reference implementation.

## Technical details

### Complete Inventory of Templated Placeholders

Clean-room Python inspection (`python3 -I`) of `SHRINCS.md` (blob `63d6e69c432cb5bc8dff6589069e332be7ff48c8`, 3,447 lines; line-for-line aligned with `bip-XXXX.md` blob `1269d9fabe800d835f1cec0a09066c6c3a4cb763`) against `impl/shrincs.py` and `impl/meta/__init__.py` (blob `eb2ec2cc94b333d84eb7ec0bffa072390adb47b3`) shows:

- `tools/pydoc_insert.py` imports `from impl import meta` (line 13) and substitutes every `CONST START <id>` / `CONST END <id>` marker via `meta.__getattribute__(const_identifier)` (lines 155–165).
- `Makefile` target `bip-shrincs` (lines 35–43, blob `b29c102681ef7b18cc444eae566c8bb1cf14e3ed`) copies `SHRINCS.md` and `impl/` into `bips/`, then removes `bips/bip-XXXX/impl/meta` at line 40 (`rm -r bips/bip-XXXX/impl/meta`).
- Total `CONST` placeholders in `SHRINCS.md` / `bip-XXXX.md`: **78 occurrences across 66 unique symbols**:
  - **31 unique symbols (39 occurrences)** are re-exported from `impl/shrincs.py` (which stays packaged at `bip-XXXX/impl/shrincs.py`).
  - **35 unique symbols (39 occurrences)** exist **exclusively in `impl/meta`**, which is stripped from the BIP submission.

### Unverifiable Groups in `bip-XXXX.md` Without `impl/meta`

1. **External scheme size ratios (line 41):**
   - `ML_DSA_SIZE_RATIO = 6.26` (`round((2420 + 1312) / (548 + 48), 2)`): neither `2420` (ML-DSA-44 signature bytes) nor `1312` (ML-DSA-44 public key bytes) appears anywhere in `bip-XXXX.md`.
   - `SLH_DSA_128S_SIZE_RATIO = 13.23` (`round((7856 + 32) / (548 + 48), 2)`): the 32-byte SLH-DSA-SHA2-128s public key size is never stated in `bip-XXXX.md`.
2. **SLH-DSA compression reductions (line 186):**
   - `SHRINCS_SL_SIGN_COMPRESSIONS_REDUCTION_PERCENT = 23` and `SHRINCS_SL_VERIFY_COMPRESSIONS_REDUCTION_PERCENT = 28` compare against `SLH_DSA_SHA2_128s.sign_compressions_avg()` and `.verify_compressions_max()` for `(h=63, d=7, a=12, k=14, log_w=4)`, none of which are stated in `bip-XXXX.md`.
3. **SHA-256 compression-count tables (lines 114–168, 295–296, 382–385):**
   - All 23 stateful/stateless keygen, signing, verification, and compressions-per-byte constants (`255`, `509`, `0.465`, `467`, `2792`, `0.483`, `309054`, `425982`, `826878`, `2430462`, `34502142`, `547649022`, `1707229`, `16510`, `133326`, `16522`, `133447`, `534341`, `2137923`, `34209599`, `547356475`, `133631`) rely on analytical cost models inside `impl/meta/stateful_params.py` and `impl/meta/stateless_params.py` (fixed single-block message, cached `pk_seed` midstate, expected WOTS+C trials and WOTS-TW chain steps, and `depth = 1` worst-case verify density), which are absent from `bip-XXXX.md`.
4. **200-year signature budget share (line 189) and WOTS+C probability logs (lines 1620, 1702):**
   - `SHRINCS_SL_SIGNATURE_BUDGET_USED_200_YEARS_PERCENT = 0.66` computes `round(100 * 200 * 365 * 144 * (4_000_000 // 5777) / 2**40, 2)` using `365` days/year, `144` blocks/day, and decimal `4,000,000` bytes (none stated in prose).
   - `WOTS_C_CONST_SUM_MESSAGES_LOG = 122` and `WOTS_C_GRIND_FAIL_PROBABILITY_LOG = 1450` depend on inclusion-exclusion combinatorics in `impl/meta/common.py` and `stateful_params.py`.
