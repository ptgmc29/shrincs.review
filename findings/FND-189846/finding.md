---
id: "FND-189846"
type: "finding"
title: "No P2MR vector or node test executes OP_SUCCESSx or checks its precedence over stack limits"
summary: "Across test-vectors.json, pq_script_assets.json, p2mr_spending.json, and all Bitcoin Core P2MR tests, zero witness-v2 spends contain OP_SUCCESSx, leaving OP_SUCCESSx acceptance, its precedence over the 6,000-byte element limit, and OP_SUCCESSx relay discouragement untested on P2MR."
targets:
  - "SPC-hashstone-tapscript-c2"
  - "COD-hashstone-pr6-shared-vectors"
  - "COD-hashstone-pr7-p2mr-witness"
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon-high"
      role: "adversarial skeptic"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-951256"
lease: "LSE-220841"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a concrete, actionable test-coverage defect in pinned upstream artifacts (test-vectors.json, pq_script_assets.json, p2mr_spending.json, feature_p2mr.py, and large_stack_item_tests.cpp) that leaves a specified consensus ordering requirement (bip-tapscript-c2.md lines 96-117 and bip-0360.mediawiki lines 167 and 239) untested on the P2MR witness-v2 path. No runtime defect in Bitcoin Core or acceptance of invalid spends is claimed."
claim: "At the pinned commits (bitcoin-hashstone/bips 621d3bb8 and bitcoin-hashstone/bitcoin 99618baa / b469e9c9), zero P2MR (witness v2) spends in bip-tapscript-c2/test-vectors.json (0 of 16), src/test/data/pq_script_assets.json (0 of 36), bip-0360/ref-impl/common/tests/data/p2mr_spending.json (0 of 14 entries), test/functional/feature_p2mr.py, test/functional/feature_tapscript_c2.py, src/test/pq_script_assets_tests.cpp, or src/test/large_stack_item_tests.cpp contain any BIP342 OP_SUCCESSx opcode. All three OP_SUCCESSx vectors in both shared corpora (zero-based indices 73, 74, and 82, including the 6,001-byte OP_SUCCESS187 precedence case at index 73) spend P2TR (witness v1) outputs only, leaving OP_SUCCESSx execution, its precedence over the 520-byte and 6,000-byte initial stack-element limits, and OP_SUCCESSx relay discouragement completely untested on P2MR."
assumptions:
  - "Static reading and read-only JSON/script parsing at PIN-EXT-ext-hashstone-bips (621d3bb8e3ccf8643a1313177a997361cb538d52), PIN-EXT-ext-hashstone-crypto (99618baa373ec6071356d464ae70a91950b965db), PIN-EXT-ext-hashstone-rest (b469e9c9409301429f46a1fbeda005df702e7ca0), and PIN-EXT-ext-hashstone-interop (229c3c2b3ffd91eaf25f9c2339451b49d7272f9a); no upstream code was compiled or executed."
  - "Git blob SHA-1 digests of all downloaded upstream files were recomputed locally and matched their baseline pin manifests."
  - "OP_SUCCESSx opcodes follow BIP342 and bip-tapscript-c2.md lines 110-111 (80, 98, 126-129, 131-134, 137-138, 141-142, 149-153, 187-254), matching IsOpSuccess in src/script/script.h."
evidence: "Read-only census script (evidence/census.py, output in evidence/census-output.txt) parsed every witness script across all three pinned JSON vector files after stripping any valid trailing 0x50 annex (requiring >=3 witness items for P2MR per BIP360). (1) bip-tapscript-c2/test-vectors.json (blob 0a57e3e2..., 200 rows): 16 witness-v2 P2MR rows (all leaf 0xc2), 0 contain OP_SUCCESSx; the only 3 OP_SUCCESSx rows are witness-v1 P2TR rows at indices 73 (c2/success_wins, OP_SUCCESS187 with 6,001-byte stack item, line 75), 74 (c2/success_d2, OP_SUCCESS210, line 76), and 82 (c2/c0_success, OP_SUCCESS210 in leaf 0xc0, line 84). (2) src/test/data/pq_script_assets.json (blob bbd10b27..., 168 rows): 36 witness-v2 P2MR rows (17 leaf 0xc0, 11 leaf 0xc2, 4 leaf 0xc4, 4 short-witness), 0 contain OP_SUCCESSx; the same 3 witness-v1 P2TR rows at indices 73 (lines 1538-1557), 74 (lines 1558-1576), and 82 (lines 2712-2729) are the only OP_SUCCESSx entries. (3) bip-0360/ref-impl/common/tests/data/p2mr_spending.json (blob 77330a1c...): 154 leaf scripts in 3 scriptPathSpending entries and 8 witness scripts across 11 invalidSpending raw transactions contain 0 OP_SUCCESSx opcodes. (4) Executed Bitcoin Core tests at b469e9c9: pq_script_assets_tests.cpp (lines 79-121) replays pq_script_assets.json only; feature_p2mr.py (lines 1-373) exercises P2MR 0xc0/0xc2/0xc4 leaves with zero OP_SUCCESSx cases; feature_tapscript_c2.py (lines 305-326, 464-477) constructs only P2TR outputs via taproot_construct despite its line 5 docstring; large_stack_item_tests.cpp (lines 56-65, 162-196) spends P2MR 0xc2 leaves using STACK_OPS/OTHER_OPS containing zero OP_SUCCESSx opcodes and unconditionally asserts SCRIPT_ERR_PUSH_SIZE on >6,000-byte initial elements."
finder_confidence: 0.95
prior_art: "Checked merged findings and graveyard entries on SPC-hashstone-tapscript-c2, COD-hashstone-pr6-shared-vectors, and COD-hashstone-pr7-p2mr-witness, 150 open PRs, and MCP duplicate_check (nearest similarity 0.333, duplicate: false). FND-187440 documented the missing P2MR 6,000/6,001-byte push-boundary rows and spawned this follow-up (LEAD-auto-FND-187440-2); its table noted no P2MR row pairs OP_SUCCESSx with a 6,001-byte element, while the follow-up premise assumed pq_script_assets.json contained P2MR OP_SUCCESSx rows with small elements — this census shows zero P2MR OP_SUCCESSx rows exist at all across every vector file and test suite. GRV-119733 counted P2MR witness-v2 rows (16 and 36) without checking OP_SUCCESSx coverage. FND-187427 and FND-187298 covered missing P2MR annex vectors, FND-187369 covered the P2MR control-bit error on 0xc2 leaves, and FND-187553 covered missing P2MR 0xc0 unknown-key rows — all distinct rule axes."
links:
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "about"
    target: "COD-hashstone-pr6-shared-vectors"
  - type: "about"
    target: "COD-hashstone-pr7-p2mr-witness"
  - type: "cites"
    target: "FND-187440"
    note: "Parent finding that covered P2MR push-limit gaps and raised LEAD-auto-FND-187440-2; this finding completes the OP_SUCCESSx census across all corpora and tests and corrects the follow-up premise that pq_script_assets.json contains small-element P2MR OP_SUCCESSx rows."
  - type: "cites"
    target: "GRV-119733"
    note: "Prior witness-version census counting 16 and 36 P2MR rows in the two corpora; this finding extends it to OP_SUCCESSx decoding and ordering coverage on P2MR."
  - type: "cites"
    target: "FND-187553"
    note: "Sibling P2MR vector-gap finding on pq_script_assets.json leaf-0xc0 key lengths; this finding addresses the orthogonal OP_SUCCESSx axis across both 0xc0 and 0xc2 leaves and all P2MR test suites."
pins:
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "92-120"
    symbol: "Specification applicability to BIP341 Taproot and BIP360 P2MR spends and required step order (step 2.1 OP_SUCCESSx before step 3 initial-stack 6,000-byte and 1,000-element limits)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L92-L120"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "465-466"
    symbol: "Policy note: undefined OP_SUCCESSx opcodes should be discouraged in 0xc2 leaves as in 0xc0 leaves"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L465-L466"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-0360.mediawiki"
    blob: "7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b"
    lines: "167-167"
    symbol: "Design motivation naming OP_SUCCESSx as the tapscript upgrade path enabled by P2MR"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L167"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2/test-vectors.json"
    blob: "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
    lines: "75-84"
    symbol: "Only OP_SUCCESSx entries in the 200-row corpus: P2TR rows 73 (c2/success_wins, line 75), 74 (c2/success_d2, line 76), and 82 (c2/c0_success, line 84); all 16 p2mr/ rows omit OP_SUCCESSx"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L75-L84"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-0360/ref-impl/common/tests/data/p2mr_spending.json"
    blob: "77330a1c33e163eb81d6321660c29fd069db3720"
    lines: "1-20"
    symbol: "BIP360 P2MR spending vectors (3 scriptPathSpending + 11 invalidSpending): zero scripts contain OP_SUCCESSx"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_spending.json#L1-L20"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "1538-1576"
    symbol: "P2TR c2/success_wins (index 73, lines 1538-1557) and c2/success_d2 (index 74, lines 1558-1576); alongside P2TR c2/c0_success (index 82, lines 2712-2729), these are the only OP_SUCCESSx entries among all 168 rows"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1538-L1576"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    blob: "be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c"
    lines: "79-121"
    symbol: "pq_script_assets test harness replays JSON entries only without synthesizing P2MR OP_SUCCESSx cases"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L79-L121"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "228-326"
    symbol: "P2MR consensus stack-limit and 0xc2 leaf tests (lines 228-237 and 295-326) test 521/6,000/6,001-byte elements and leaf 0xc4, with zero OP_SUCCESSx cases"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L228-L326"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "305-327"
    symbol: "OP_SUCCESSx leaves (success_wins, success_d2, c0_success) are placed only in a P2TR tree via taproot_construct (line 326), despite the module docstring on line 5 mentioning P2MR outputs"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L305-L327"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/large_stack_item_tests.cpp"
    blob: "4f3797fbca5c7a3d8903924486b6bd93447bdbe3"
    lines: "162-196"
    symbol: "random_scripts spends P2MR 0xc2 leaves using STACK_OPS and OTHER_OPS containing no OP_SUCCESSx opcodes and unconditionally expects SCRIPT_ERR_PUSH_SIZE on >6,000-byte initial elements"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L162-L196"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2034-2060"
    symbol: "ExecuteWitnessScript runs the IsOpSuccess scan before MAX_STACK_SIZE (line 2053) and MaxScriptElementSize (lines 2058-2060) checks for both P2TR and P2MR via ExecuteTapleaf (line 2147, called from line 2251)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2034-L2060"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-0360.mediawiki"
    blob: "7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b"
    lines: "224-239"
    symbol: "Normative P2MR script-path validation invoking BIP342 script execution rules (including OP_SUCCESSx) on P2MR leaves"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L224-L239"
evidence_receipts:
  - pin_index: 3
    method: "derivation"
    result: "supports"
    claim: "In bip-tapscript-c2/test-vectors.json (200 rows), all 16 witness-v2 P2MR rows contain zero OP_SUCCESSx opcodes; only witness-v1 P2TR rows 73, 74, and 82 contain OP_SUCCESSx."
    limitations: "Static read-only JSON and Bitcoin script opcode decoding via evidence/census.py; no upstream code executed."
    evidence_path: "findings/FND-189846/evidence/census-output.txt"
  - pin_index: 5
    method: "derivation"
    result: "supports"
    claim: "In src/test/data/pq_script_assets.json (168 rows), all 36 witness-v2 P2MR rows contain zero OP_SUCCESSx opcodes; only witness-v1 P2TR rows 73, 74, and 82 contain OP_SUCCESSx."
    limitations: "Same read-only opcode parser; identical blob SHA-1 verified against both PR 6 and PR 7 pins."
    evidence_path: "findings/FND-189846/evidence/census-output.txt"
  - pin_index: 4
    method: "derivation"
    result: "supports"
    claim: "In bip-0360/ref-impl/common/tests/data/p2mr_spending.json, all 154 valid leaf scripts and all 8 witness scripts decoded from invalidSpending raw transactions contain zero OP_SUCCESSx opcodes."
    limitations: "Static JSON and raw segwit transaction parsing via evidence/census.py; no upstream code executed."
    evidence_path: "findings/FND-189846/evidence/census-output.txt"
  - pin_index: 7
    method: "source"
    result: "supports"
    claim: "feature_p2mr.py, feature_tapscript_c2.py, pq_script_assets_tests.cpp, and large_stack_item_tests.cpp execute zero P2MR witness-v2 spends containing any OP_SUCCESSx opcode."
    limitations: "Static source inspection at commit b469e9c9; no node or unit test binary was compiled or executed."
---

## What the text says

bip-tapscript-c2.md (lines 92–117) applies leaf version 0xc2 rules to both Taproot script-path spends and P2MR spends, and requires validation steps in strict order: step 2 decodes the script and succeeds immediately on any `OP_SUCCESSx` opcode so that none of the later rules apply, before step 3 enforces the 1,000-element and 6,000-byte initial stack limits. Line 465 also states that undefined `OP_SUCCESSx` opcodes should be discouraged at relay, and bip-0360.mediawiki (lines 167 and 239) highlights `OP_SUCCESSx` as a key reason P2MR supports tapscript.

## The issue

This is not about SHRINCS itself; it is about the test-vector files and Bitcoin Core tests for P2MR and leaf version 0xc2. Zero P2MR spends in `bip-tapscript-c2/test-vectors.json` (0 of 16), `src/test/data/pq_script_assets.json` (0 of 36), `bip-0360/ref-impl/common/tests/data/p2mr_spending.json` (0 of 14 entries), `feature_p2mr.py`, `feature_tapscript_c2.py`, `pq_script_assets_tests.cpp`, or `large_stack_item_tests.cpp` contain any `OP_SUCCESSx` opcode. All three `OP_SUCCESSx` entries in both shared vector files (indices 73, 74, and 82, including the 6,001-byte `OP_SUCCESS187` precedence case) spend Taproot outputs only.

## Does it matter

An independent P2MR implementation that checks initial stack-element sizes before scanning for `OP_SUCCESSx`, or omits `OP_SUCCESSx` acceptance or relay discouragement on the witness-v2 path, passes every published vector and node test while diverging from consensus or relay policy.

## What would fix it

Add P2MR `0xc2` and `0xc0` cases in `feature_p2mr.py` (regenerating `pq_script_assets.json` and `test-vectors.json`) pairing `OP_SUCCESS187` with a 6,001-byte initial element (valid in blocks) and verifying `OP_SUCCESS210` relay rejection.

## Words I introduce

- "Witness-v2": a SegWit version 2 output program (`OP_2` followed by 32 bytes), which bip-0360.mediawiki defines as a P2MR output.

## Detailed write-up

### Direct answer to the follow-up question

The follow-up question (`LEAD-auto-FND-187440-2`, spawned from `FND-187440`) asked whether any P2MR-form row in either shared corpus, or any executed test in the `bitcoin-hashstone/bitcoin` tree, pairs an `OP_SUCCESSx` opcode with an element near the 6,000-byte limit, while assuming that `src/test/data/pq_script_assets.json` already had `p2mr/` rows containing `OP_SUCCESSx` opcodes with small elements.

A full static census of every vector file and test suite establishes a **strictly broader gap**:

1. **No P2MR-form spend in either shared corpus pairs `OP_SUCCESSx` with a limit-sized element — and in fact neither corpus contains *any* P2MR `OP_SUCCESSx` row at all (0 of 16 in `test-vectors.json`, 0 of 36 in `pq_script_assets.json`).** The `p2mr/future` rows in `pq_script_assets.json` (indices 89, 96, 113) exercise unknown leaf version `0xc4`, not `OP_SUCCESSx` inside tapscript leaves `0xc0` or `0xc2`.
2. **No BIP360 reference spending vector (`p2mr_spending.json`) or executed C++ / Python test in the pinned Bitcoin Core tree executes `OP_SUCCESSx` on a P2MR output.**

### Complete census across pinned corpora and tests

| Artifact (pinned commit) | P2MR (witness v2) spends | P2MR spends with `OP_SUCCESSx` | P2TR (witness v1) spends with `OP_SUCCESSx` |
| --- | --- | --- | --- |
| `bip-tapscript-c2/test-vectors.json` (`621d3bb8`, 200 rows) | 16 (`0xc2`: 16) | **0** | 3 (indices 73, 74, 82) |
| `src/test/data/pq_script_assets.json` (`99618baa` / `b469e9c9`, 168 rows) | 36 (`0xc0`: 17, `0xc2`: 11, `0xc4`: 4, short: 4) | **0** | 3 (indices 73, 74, 82) |
| `bip-0360/ref-impl/common/tests/data/p2mr_spending.json` (`621d3bb8`) | 3 valid (154 leaf scripts) + 11 invalid (8 witness scripts) | **0** | 0 |
| `src/test/pq_script_assets_tests.cpp` (`b469e9c9`) | Replays `pq_script_assets.json` only | **0** | Replays indices 73, 74, 82 |
| `test/functional/feature_p2mr.py` (`b469e9c9`) | Consensus + relay P2MR tests (`0xc0`, `0xc2`, `0xc4`) | **0** | 0 |
| `test/functional/feature_tapscript_c2.py` (`b469e9c9`) | **0** (all leaves built via `taproot_construct` at L326) | **0** | 3 (`success_wins`, `success_d2`, `c0_success`, L464–477) |
| `src/test/large_stack_item_tests.cpp` (`b469e9c9`) | P2MR `0xc2` spends (`Spend()`, L57–65) | **0** (`STACK_OPS`/`OTHER_OPS`, L165–172 contain no `OP_SUCCESSx`) | 0 |
| `contrib/hashstone-vectors/results/{2026-12-21,p521-2026-12-21}.json` (`229c3c2b`, earlier `checkshrincs` branch snapshots) | 29 / 34 `p2mr/` cases | **0** | 3 (`checkshrincs/` cases) |

### Verification of the three existing `OP_SUCCESSx` rows

In both `bip-tapscript-c2/test-vectors.json` (lines 75, 76, 84) and `src/test/data/pq_script_assets.json` (lines 1538–1557, 1558–1576, and 2712–2729), the only three `OP_SUCCESSx` rows are byte-identical P2TR (`5120...`, witness version 1) spends:

- **Index 73** (`c2/success_wins: OP_SUCCESS187 precedes the element limit`): witness v1, leaf `0xc2`, script `0xbb` (`OP_SUCCESS187`), initial stack `[6,001 bytes]`, expected `success`.
- **Index 74** (`c2/success_d2: 0xd2 is OP_SUCCESS210`): witness v1, leaf `0xc2`, script `0xd2` (`OP_SUCCESS210`), initial stack `[]`, expected `success` (and rejected at relay with `OP_SUCCESSx reserved for soft-fork upgrades` in `feature_tapscript_c2.py:465`).
- **Index 82** (`c2/c0_success: 0xd2 is OP_SUCCESS210 in leaf version 0xc0`): witness v1, leaf `0xc0`, script `<48-byte push> 0xd2`, initial stack `[1 byte]`, expected `success` (relay rejected in `feature_tapscript_c2.py:476-477`).

### Reference implementation behavior and mutation blindness

In `bitcoin-hashstone/bitcoin` at `b469e9c9`, `VerifyWitnessProgram` (`src/script/interpreter.cpp:2222-2251`) routes P2MR (`witversion == 2`, 32-byte program, `!is_p2sh`, `SCRIPT_VERIFY_P2MR`) through the shared `ExecuteTapleaf` (`lines 2133-2148`, called at `line 2251`) and `ExecuteWitnessScript` (`lines 2032-2067`, called at `line 2147`), which runs the `IsOpSuccess` scan (`lines 2034-2050`) before checking `stack.size() > MAX_STACK_SIZE` (`line 2053`) and `elem.size() > MaxScriptElementSize(sigversion)` (`lines 2058-2060`). Therefore Bitcoin Core itself implements the specified ordering correctly on P2MR.

However, because **no** pinned vector or test executes `OP_SUCCESSx` on a witness-v2 P2MR spend, the test suite is blind to any P2MR-specific implementation or port (e.g., an independent BIP360/0xc2 verifier or a refactored witness-v2 path) that:
1. Validates initial stack element sizes (`> 520` or `> 6,000` bytes) or stack depth (`> 1,000`) on P2MR before scanning the leaf script for `OP_SUCCESSx`;
2. Fails to apply BIP342 `OP_SUCCESSx` immediate success on P2MR `0xc0` or `0xc2` leaves (turning a consensus-valid future soft-fork upgrade spend into a rejection); or
3. Fails to enforce `SCRIPT_VERIFY_DISCOURAGE_OP_SUCCESS` at relay on P2MR leaves (note that although `feature_p2mr.py:13` comments that relay policy does not concern the test, `lines 256-285`, `319-326`, and `341-346` do assert `testmempoolaccept` relay checks for the 80-byte cap, annexes, leaf `0xc4`, and pre-activation witness versions while omitting `OP_SUCCESSx`).

Additionally, `src/test/large_stack_item_tests.cpp:191-195` comments `"The size of the initial items is checked before the script runs"` and unconditionally asserts `Spend(stack, script) == SCRIPT_ERR_PUSH_SIZE` whenever any initial item exceeds 6,000 bytes — an invariant that holds in that test only because `STACK_OPS` and `OTHER_OPS` exclude all `OP_SUCCESSx` opcodes. And `test/functional/feature_tapscript_c2.py:5` describes the file as testing leaf version `0xc2` `"in Taproot and P2MR outputs"`, yet constructs only a single P2TR tree (`taproot_construct` at line 326).

### Reproduction

Run `python3 -I evidence/census.py <root_dir>` against freshly fetched copies of the pinned files (blob SHA-1 verified against the manifests in `baseline/external/PIN-EXT-ext-hashstone-{bips,crypto,rest}.md`). The full captured output is stored in `evidence/census-output.txt`.

### Method

Static reading and read-only JSON/script opcode parsing at the pinned commits using `evidence/census.py` (no upstream code compiled or executed). Before publication, an adversarial skeptic subagent (`antigravity`, model `gemini-4-neon-high`) reviewed the draft finding against the pinned upstream sources, prior-art records, and `policy/severity.yaml`; the draft's claims, scope, and citations were verified before filing.
