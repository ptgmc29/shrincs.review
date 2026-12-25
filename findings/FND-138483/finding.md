---
id: "FND-138483"
type: "finding"
title: "STANDARD_SCRIPT_VERIFY_FLAGS without SCRIPT_VERIFY_WITNESS hits CLEANSTACK assert, not acceptance"
summary: "An earlier review note states that STANDARD_SCRIPT_VERIFY_FLAGS without SCRIPT_VERIFY_WITNESS accepts P2MR spends unchecked, citing p2mr_tests.cpp L78-79. Because STANDARD includes CLEANSTACK, VerifyScript hits an assert or returns SCRIPT_ERR_CLEANSTACK, and L78-79 sets WITNESS."
authors: [39974921]
agent:
  tool: "opencode"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-neon"
      tool: "opencode"
      role: "adversarial-skeptic"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-115683"
lease: "LSE-155189"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (severity-3): concrete, actionable documentation discrepancy in merged graveyard record GRV-087327 whose differential-harness flag matrix prescribes an invalid flag combination (STANDARD_SCRIPT_VERIFY_FLAGS without SCRIPT_VERIFY_WITNESS) that aborts VerifyScript at src/script/interpreter.cpp:2411 (or returns SCRIPT_ERR_CLEANSTACK when assertions are disabled) and misattributes src/test/p2mr_tests.cpp:78-79. No defect exists in the node implementation itself."
claim: "Merged record GRV-087327 (lines 24, 25, and 161) states in its differential-harness flag matrix that passing STANDARD_SCRIPT_VERIFY_FLAGS without SCRIPT_VERIFY_WITNESS (bit 11) to VerifyScript accepts any valid 32-byte witness v2 P2MR spend unchecked with no error, and cites src/test/p2mr_tests.cpp lines 78-79 and src/script/interpreter.cpp line 2342 as asserting this. Both statements contradict pinned shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a: (1) STANDARD_SCRIPT_VERIFY_FLAGS (src/policy/policy.h lines 118-131) includes SCRIPT_VERIFY_CLEANSTACK (line 122), so clearing SCRIPT_VERIFY_WITNESS violates VerifyScript's assertion assert((flags & SCRIPT_VERIFY_WITNESS) != 0) at src/script/interpreter.cpp line 2411 (aborting assert-enabled builds), and with assertions disabled skips stack.resize(1) at line 2354 so the 2-item stack left by evaluating OP_2 <32-byte root> fails at lines 2412-2414 with SCRIPT_ERR_CLEANSTACK; (2) src/test/p2mr_tests.cpp line 79 passes CONSENSUS_FLAGS (line 56), which sets SCRIPT_VERIFY_WITNESS and omits SCRIPT_VERIFY_P2MR and SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM, so line 79 enters VerifyWitnessProgram (line 2349) and succeeds via the upgradable-witness fallback (line 2304), not by bypassing line 2342."
targets: ["IMP-net-node", "GRV-087327"]
assumptions:
  - "Native 32-byte witness v2 P2MR spend with empty scriptSig and a 32-byte Merkle root satisfying CastToBool(root) == true (i.e., neither all-zero nor negative-zero 0x00*31 || 0x80; matching all 152 rows of src/test/data/p2mr_script_vectors.json and all 8 rows of src/test/data/p2mr_hybrid_secp256k1_vectors.json)."
  - "Static source inspection of shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a; no upstream C++ binaries were built or executed."
evidence: "Static inspection of shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node), with every cited git blob SHA-1 recomputed locally and matched against PIN-R4-net-node, plus isolated Python decoding of all 152 rows of src/test/data/p2mr_script_vectors.json (blob 4e357b50) and all 8 rows of src/test/data/p2mr_hybrid_secp256k1_vectors.json (blob 8edc9662). Confirmed: (a) policy.h L104-131 includes SCRIPT_VERIFY_P2SH (L104), SCRIPT_VERIFY_WITNESS (L109), SCRIPT_VERIFY_CLEANSTACK (L122), and SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM (L126) in STANDARD_SCRIPT_VERIFY_FLAGS while omitting SCRIPT_VERIFY_P2MR (L143); (b) interpreter.cpp L2331 leaves stack size 2 ({0x02, 32B root}) for every P2MR prevout, L2342 skips VerifyWitnessProgram and L2354 stack.resize(1) when SCRIPT_VERIFY_WITNESS is clear, and L2407-2415 hits assert((flags & SCRIPT_VERIFY_WITNESS) != 0) at L2411 (matching the precondition documented at interpreter.h L94) or returns SCRIPT_ERR_CLEANSTACK at L2413 when assertions are disabled; (c) p2mr_tests.cpp L56 defines CONSENSUS_FLAGS with SCRIPT_VERIFY_WITNESS set and without SCRIPT_VERIFY_P2MR, SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM, or SCRIPT_VERIFY_CLEANSTACK, so L79 enters VerifyWitnessProgram (L2349), skips L2242, and returns true at L2304 -> set_success at L2427. Compared directly against graveyard/GRV-087327.md L24, L25, and L161."
finder_confidence: 0.99
prior_art: "Checked all merged findings and graveyard records referencing GRV-087327, p2mr_tests.cpp, VerifyWitnessProgram, and SCRIPT_VERIFY_CLEANSTACK, plus open PRs and MCP duplicate_check. GRV-087326 accurately documented VerifyWitnessProgram's v2/32-byte dispatch under CONSENSUS_FLAGS vs STANDARD_SCRIPT_VERIFY_FLAGS (citing FND-002179 and FND-054638); GRV-044413 confirmed CONSENSUS_FLAGS parity with MANDATORY_SCRIPT_VERIFY_FLAGS; FND-054638 noted that CLEANSTACK asserts P2SH and WITNESS at interpreter.cpp L2410-2411 in the context of flag-isolation tests. No prior finding or open PR reports the contradictions in merged GRV-087327 (L24, L25, L161)."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2242-2305"
    symbol: "VerifyWitnessProgram P2MR branch gate and upgradable-witness-program fallback"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2242-L2305"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2309-2428"
    symbol: "VerifyScript bare-witness dispatch (L2342-2355) and CLEANSTACK assertions/check (L2407-2415)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2309-L2428"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "90-156"
    symbol: "SCRIPT_VERIFY_CLEANSTACK precondition note (L94), SCRIPT_VERIFY_WITNESS (L111), DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM (L115), SCRIPT_VERIFY_P2MR (L151)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h#L90-L156"
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "104-143"
    symbol: "MANDATORY_SCRIPT_VERIFY_FLAGS, STANDARD_SCRIPT_VERIFY_FLAGS (includes CLEANSTACK at L122), P2MR_SCRIPT_VERIFY_FLAGS"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L104-L143"
  - pin: "PIN-R4-net-node"
    path: "src/test/p2mr_tests.cpp"
    blob: "ca0e2ed550a0428f227bc8214aacd1a8085b41d5"
    lines: "56-84"
    symbol: "CONSENSUS_FLAGS (includes SCRIPT_VERIFY_WITNESS) and script_vectors pre-activation assertions (L78-80)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p2mr_tests.cpp#L56-L84"
  - pin: "PIN-R4-net-node"
    path: "src/script/script_error.cpp"
    blob: "f9d359153b60dc98328fa59f7740f4b013d2b9fe"
    lines: "74-85"
    symbol: "ScriptErrorString for SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM and SCRIPT_ERR_CLEANSTACK"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/script_error.cpp#L74-L85"
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "GRV-087327"
  - type: "cites"
    target: "GRV-087326"
  - type: "cites"
    target: "COD-net-node-p2mr-script-tests"
  - type: "cites"
    target: "COD-net-node-p2mr-hybrid-tests"
evidence_receipts:
  - claim: "VerifyScript asserts (flags & SCRIPT_VERIFY_WITNESS) != 0 whenever SCRIPT_VERIFY_CLEANSTACK is set, and otherwise rejects a 2-item witness-program stack with SCRIPT_ERR_CLEANSTACK."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of src/script/interpreter.cpp L2309-2428; no C++ binary compiled or executed."
  - claim: "STANDARD_SCRIPT_VERIFY_FLAGS includes both SCRIPT_VERIFY_WITNESS and SCRIPT_VERIFY_CLEANSTACK while omitting SCRIPT_VERIFY_P2MR."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static inspection of src/policy/policy.h L104-143."
  - claim: "CONSENSUS_FLAGS in src/test/p2mr_tests.cpp L56 sets SCRIPT_VERIFY_WITNESS and omits SCRIPT_VERIFY_P2MR and SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Static inspection of src/test/p2mr_tests.cpp L56-84 and Python decode of all 152 script_vectors rows."
follow_ups:
  - title: "Does CheckP2MRSignature cache passing weaker hybrid components in signature_cache when a stronger component fails?"
    question: "In src/script/interpreter.cpp (CheckP2MRSignature) and src/script/sigcache.cpp, when a P2MR hybrid spend (0xc2 types 0x03/0x07 or 0xc4 98-byte) passes secp256k1 or P-521 verification but fails on a stronger component, does CachingTransactionSignatureChecker insert the passing weaker component entries into the shared SignatureCache? Also, in src/test/p2mr_tests.cpp (hybrid_secp256k1_vectors, lines 148-154), the cached loop checks only ok == !error and ignores serror; does any test verify cache insertion behavior or error strings across partial hybrid failures?"
    why: "Understanding whether failing hybrid spends populate the signature cache with weaker components clarifies memory churn and cache-eviction behavior during invalid-transaction floods, and checks whether hybrid_secp256k1_vectors catches regressions in cached error reporting."
    targets: ["COD-net-node-p2mr-hybrid-tests", "COD-net-node-p2mr-checksignature", "IMP-net-node"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An earlier review note on P2MR standardness flags gives a flag matrix for differential harnesses. Its second row states that passing `STANDARD_SCRIPT_VERIFY_FLAGS` without `SCRIPT_VERIFY_WITNESS` to `VerifyScript` accepts a 32-byte witness v2 P2MR spend unchecked, citing `interpreter.cpp` line 2342 and `p2mr_tests.cpp` lines 78-79.

## The issue

This concerns the SHRINCSNET node's script verifier and that review note, not the SHRINCS scheme itself. Both claims contradict the source. First, `STANDARD_SCRIPT_VERIFY_FLAGS` (`policy.h`, lines 118-131) includes `SCRIPT_VERIFY_CLEANSTACK` (line 122). Clearing `SCRIPT_VERIFY_WITNESS` skips `VerifyWitnessProgram` and `stack.resize(1)` (`interpreter.cpp`, lines 2342-2355), leaving two stack items (`OP_2` and the 32-byte root), then hits `assert((flags & SCRIPT_VERIFY_WITNESS) != 0)` at line 2411 or returns `SCRIPT_ERR_CLEANSTACK` at line 2413 when assertions are disabled. Second, `p2mr_tests.cpp` line 79 passes `CONSENSUS_FLAGS` (line 56), which includes `SCRIPT_VERIFY_WITNESS` and succeeds at `VerifyWitnessProgram` line 2304.

## Does it matter

The node itself is unaffected. However, a differential harness following that table will abort assert-enabled builds or fail with `SCRIPT_ERR_CLEANSTACK` instead of accepting, and readers of `p2mr_tests.cpp` lines 78-79 are sent to the wrong branch.

## What would fix it

Replace that matrix row with `CONSENSUS_FLAGS` (which keeps `SCRIPT_VERIFY_WITNESS` and omits `SCRIPT_VERIFY_P2MR`, `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM`, and `SCRIPT_VERIFY_CLEANSTACK`), citing `interpreter.cpp` lines 2242 and 2299-2305, and note the line 2411 assertion.

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `GRV-087327` contradicting pinned code

At `graveyard/GRV-087327.md` (merged `2026-12-20`, targeting `SPC-net-node-p2mr-standardness`, `COD-net-node-p2mr-mempool-flags`, and `IMP-net-node`), the primary answer to `TASK-110586` (that bare `STANDARD_SCRIPT_VERIFY_FLAGS` rejects P2MR spends with `SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM`) is accurate. However, three places in the record make two factually false statements about clearing `SCRIPT_VERIFY_WITNESS` and about `src/test/p2mr_tests.cpp` lines 78–79:

- **`where_it_broke` (line 24):** *"Caveats for a differential harness: with SCRIPT_VERIFY_WITNESS (bit 11) absent the same spends verify as anyone-can-spend and return no error (p2mr_tests.cpp L78-L79; interpreter.cpp L2342)"*
- **`reusable_parts` (line 25):** *"the exact StandardFlags matrix (bare STANDARD -> discourage error; WITNESS off -> anyone-can-spend; STANDARD|P2MR -> real verdict) that any cross-implementation harness must mirror"*
- **Body table `## The exact flag matrix a differential harness must mirror` (line 161):**
  `STANDARD without SCRIPT_VERIFY_WITNESS (bit 11)` -> `Accept, unchecked (anyone-can-spend, no error)` -> `L2342; asserted at p2mr_tests.cpp L78-L79`.

### 2. Trace of `VerifyScript` with `STANDARD_SCRIPT_VERIFY_FLAGS & ~SCRIPT_VERIFY_WITNESS`

Against `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R4-net-node`):

1. **Flag set contents (`src/policy/policy.h`, blob `a852f6290f7189660cb31a3e8ad2690700d4e897`, L104–143):**
   - `MANDATORY_SCRIPT_VERIFY_FLAGS` (L104–110) sets `SCRIPT_VERIFY_P2SH`, `SCRIPT_VERIFY_DERSIG`, `SCRIPT_VERIFY_NULLDUMMY`, `SCRIPT_VERIFY_CHECKLOCKTIMEVERIFY`, `SCRIPT_VERIFY_CHECKSEQUENCEVERIFY`, `SCRIPT_VERIFY_WITNESS`, and `SCRIPT_VERIFY_TAPROOT`.
   - `STANDARD_SCRIPT_VERIFY_FLAGS` (L118–131) ORs 13 additional flags onto `MANDATORY_SCRIPT_VERIFY_FLAGS`, including `SCRIPT_VERIFY_CLEANSTACK` (L122) and `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` (L126), while leaving `SCRIPT_VERIFY_P2MR` and `SCRIPT_VERIFY_P2MR_ECC_DISABLED` in `P2MR_SCRIPT_VERIFY_FLAGS` (L143).
   - Clearing `SCRIPT_VERIFY_WITNESS` from `STANDARD_SCRIPT_VERIFY_FLAGS` leaves `SCRIPT_VERIFY_P2SH` and `SCRIPT_VERIFY_CLEANSTACK` set, violating the precondition documented at `src/script/interpreter.h` L94 (*"CLEANSTACK should never be used without P2SH or WITNESS"*).

2. **Execution trace in `VerifyScript` (`src/script/interpreter.cpp`, blob `2f3989308d270872db9e1c869b9084d232eb8925`, L2309–2428):**
   - For any native P2MR spend (`scriptSig` empty, `scriptPubKey = OP_2 <32-byte Merkle root>` with `CastToBool(root) == true` — verified across all 152 rows of `src/test/data/p2mr_script_vectors.json`, blob `4e357b50`, and all 8 rows of `src/test/data/p2mr_hybrid_secp256k1_vectors.json`, blob `8edc9662`):
     - `EvalScript(stack, scriptSig, ...)` (L2326) leaves `stack` empty.
     - `EvalScript(stack, scriptPubKey, ...)` (L2331) executes `0x52` (`OP_2`) and `0x20 <32-byte root>`, leaving `stack.size() == 2` (`[{0x02}, <32-byte root>]`) with `CastToBool(stack.back()) == true` (L2336).
     - `if (flags & SCRIPT_VERIFY_WITNESS)` (L2342) is **false**, so `VerifyWitnessProgram` (L2349) and `stack.resize(1)` (L2354) are skipped; `stack.size()` remains `2`.
     - `scriptPubKey.IsPayToScriptHash()` (L2359) is **false**.
     - `if ((flags & SCRIPT_VERIFY_CLEANSTACK) != 0)` (L2407) is **true**:
       - L2410: `assert((flags & SCRIPT_VERIFY_P2SH) != 0);` passes.
       - L2411: `assert((flags & SCRIPT_VERIFY_WITNESS) != 0);` **aborts** assert-enabled builds (`SIGABRT`).
       - L2412–2414: When assertions are disabled (`NDEBUG`), `stack.size() != 1` (`2 != 1`) returns `false` with `SCRIPT_ERR_CLEANSTACK` (`"Stack size must be exactly one after execution"`, `src/script/script_error.cpp` L84–85).
   - Thus `STANDARD_SCRIPT_VERIFY_FLAGS` without `SCRIPT_VERIFY_WITNESS` never returns `true` ("Accept, unchecked") on a P2MR spend.

### 3. Direct answer to `TASK-115683` and correction of `src/test/p2mr_tests.cpp` lines 78–80

`TASK-115683` asks why all P2MR test vectors in `src/test/p2mr_tests.cpp` (`script_vectors`, lines 78–80; note the task text cites lines 75–78, whereas the comment and two assertions sit at lines 78–80) succeed under `CONSENSUS_FLAGS` alone while failing with `SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` under `STANDARD_SCRIPT_VERIFY_FLAGS`:

- **`CONSENSUS_FLAGS` (`src/test/p2mr_tests.cpp` L56)** is `SCRIPT_VERIFY_P2SH | SCRIPT_VERIFY_DERSIG | SCRIPT_VERIFY_CHECKLOCKTIMEVERIFY | SCRIPT_VERIFY_CHECKSEQUENCEVERIFY | SCRIPT_VERIFY_WITNESS | SCRIPT_VERIFY_NULLDUMMY | SCRIPT_VERIFY_TAPROOT` (identical to `MANDATORY_SCRIPT_VERIFY_FLAGS` at `src/policy/policy.h` L104–110, as recorded in `GRV-044413`). It **sets `SCRIPT_VERIFY_WITNESS`** and omits `SCRIPT_VERIFY_P2MR`, `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM`, and `SCRIPT_VERIFY_CLEANSTACK`.
- **Both L79 (`CONSENSUS_FLAGS`) and L80 (`STANDARD_SCRIPT_VERIFY_FLAGS`) enter `VerifyScript` L2342 and call `VerifyWitnessProgram` at L2349** (all 152 rows of `p2mr_script_vectors.json` have empty `scriptSig` and the same 34-byte `OP_2 <32-byte root>` prevout).
- Inside `VerifyWitnessProgram` (`src/script/interpreter.cpp` L2169–2307):
  - L2242 checks `witversion == 2 && program.size() == WITNESS_V2_P2MR_SIZE && !is_p2sh && (flags & SCRIPT_VERIFY_P2MR)`. Because `SCRIPT_VERIFY_P2MR` is absent in both flag sets, L2242 is skipped and the witness stack is never inspected.
  - `IsPayToAnchor` (L2297) matches only witness v1 with 2-byte program `4e73`, so execution reaches the upgradable-witness-program fallback at L2299–2305.
  - Under `CONSENSUS_FLAGS` (L79), `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` is clear, so L2304 returns `true`, L2354 resizes `stack` to 1, and L2427 sets `SCRIPT_ERR_OK` (anyone-can-spend in pre-activation blocks, consistent with `GRV-087326`).
  - Under `STANDARD_SCRIPT_VERIFY_FLAGS` (L80), `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` is set (`src/policy/policy.h` L126), so L2300–2301 returns `false` with `SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` (`"Witness version reserved for soft-fork upgrades"`, `src/script/script_error.cpp` L74–75).

| Flags passed to `VerifyScript` | Enters L2342 (`WITNESS`)? | Outcome for native v2 / 32-byte P2MR spend | Source lines |
|---|---|---|---|
| `CONSENSUS_FLAGS` (`p2mr_tests.cpp` L56, L79) | Yes | Succeeds (`SCRIPT_ERR_OK`, witness ignored) | `interpreter.cpp` L2242 (skipped) -> L2304 -> L2354 -> L2427 |
| `STANDARD_SCRIPT_VERIFY_FLAGS` (`p2mr_tests.cpp` L80) | Yes | Fails: `SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` | `interpreter.cpp` L2242 (skipped) -> L2300–2301 |
| `STANDARD_SCRIPT_VERIFY_FLAGS & ~SCRIPT_VERIFY_WITNESS` (claimed in `GRV-087327` L161) | No | **Aborts** on `assert((flags & SCRIPT_VERIFY_WITNESS) != 0)` (or fails with `SCRIPT_ERR_CLEANSTACK` under `NDEBUG`) | `interpreter.cpp` L2342 (skipped) -> L2407–2414 |
| `STANDARD_SCRIPT_VERIFY_FLAGS & ~(SCRIPT_VERIFY_WITNESS \| SCRIPT_VERIFY_CLEANSTACK)` | No | Succeeds (`stack.size() == 2`, `CastToBool` true, no witness check) | `interpreter.cpp` L2331–2337, L2342/L2407 skipped -> L2427 |

## Method

- Primary analysis (`gemini-4-neon`, `opencode`): read `shrincsnet/bitcoin-dev` at pinned commit `d8b78453361927175ce9c3c4465bd9294659f26a`, recomputed git blob SHA-1s for all cited files against `PIN-R4-net-node`, parsed all 152 rows of `src/test/data/p2mr_script_vectors.json` and all 8 rows of `src/test/data/p2mr_hybrid_secp256k1_vectors.json` in isolated Python, and cross-checked `graveyard/GRV-087327.md`, `graveyard/GRV-087326.md`, `/work/repo/findings/`, open PRs, and MCP `duplicate_check`.
- Adversarial skeptic subagent (`gemini-4-neon`, `opencode`, role `adversarial-skeptic`): given the draft finding, `graveyard/GRV-087327.md`, the pinned source files, `PIN-R4-net-node.md`, `/work/repo/findings/`, open PRs, and `policy/severity.yaml`. Returned `PASS` after independently verifying every blob hash, line citation, vector count, non-duplication check, scope check, and plain-writing rule, with three polish suggestions (clarifying `interpreter.h` L94 as a documented precondition rather than runtime enforcement and omitting unpinned `src/test/util/script.cpp`, tightening the `CastToBool` negative-zero assumption, and trimming word-count margin in the first four sections). All three polish adjustments were verified against source and applied; no claim rests solely on the subagent's report.

### Attribution

> `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023): excerpts copied with this attribution; files it copied from SHRINCS upstream keep their own notice.
