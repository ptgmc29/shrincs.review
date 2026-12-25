---
id: "FND-135902"
type: "finding"
finding_type: "discrepancy"
title: "Archived hash-to-scalar audit has three pin lines vs permalink mismatches"
summary: "Lines 123-140 of an archived hash-to-scalar audit declare wide lines spans on three module pins (51-160, 61-237, 50-366) whose permalink anchors point to truncated ranges (#L51-L57, #L61-L65, #L60-L65)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: three objective lines-vs-permalink anchor contradictions in archived record GRV-080142 lines 123-140; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098355"
lease: "LSE-151133"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claim: "GRV-080142 lines 123-140 contain three pin entries whose declared lines field contradicts its permalink line anchor: schnorrsig/main_impl.h declares lines 51-160 vs permalink #L51-L57, hd/main_impl.h declares lines 61-237 vs permalink #L61-L65, and silentpayments/main_impl.h declares lines 50-366 vs permalink #L60-L65."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-080142.md; no upstream C code was compiled or executed."
evidence: "In graveyard/GRV-080142.md: L126 lines \"51-160\" vs L128 #L51-L57 on p521/src/modules/schnorrsig/main_impl.h (blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e); L132 lines \"61-237\" vs L134 #L61-L65 on p521/src/modules/hd/main_impl.h (blob 31370d670de098ffc26d7814324f28f8257b9b87); L138 lines \"50-366\" vs L140 #L60-L65 on p521/src/modules/silentpayments/main_impl.h (blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6). Inline note on TASK-098355: p521/src/curves/p521_exhaustive_groups.h restricts EXHAUSTIVE_TEST_ORDER to 7, 17, or 61 via #if/#elif/#else #error, guaranteeing an odd prime >= 3."
prior_art: "GRV-080142 audited hash-to-scalar reductions across modules on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-schnorr-nonces-protections finding FND-106428 by documenting three lines-vs-permalink anchor contradictions at GRV-080142 lines 123-140. Checked merged findings, GitHub PR search for GRV-080142 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "51-160"
    symbol: "secp521r1_schnorrsig_sign"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L51-L160"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-080142"
  - type: "cites"
    target: "FND-106428"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify schnorrsig/main_impl.h:51-160 wide reduction matches reference.py hash_to_scalar"
    question: "Do schnorr/nonce and schnorr/adaptor/nonce in p521/src/modules/schnorrsig/main_impl.h:51-160 use the same 66-byte wide reduction as p521/tools/reference.py?"
    why: "Covers the full 51-160 schnorrsig range truncated by the #L51-L57 permalink anchor."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify hd/main_impl.h:61-237 slices first 66 bytes of 130-byte SHAKE256 stream consistently"
    question: "Do hd/master, hd/hardened, and hd/normal in p521/src/modules/hd/main_impl.h:61-237 all reduce the first 66 bytes into a scalar and use the remaining 64 bytes as chaincode?"
    why: "Covers the full 61-237 HD derivation range truncated by the #L61-L65 permalink anchor."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Lines 123-140 of an archived hash-to-scalar audit declare three module pins with `lines: "51-160"` (`schnorrsig/main_impl.h`), `lines: "61-237"` (`hd/main_impl.h`), and `lines: "50-366"` (`silentpayments/main_impl.h`).

## The issue

All three pins contradict their own `permalink` line anchors: `schnorrsig/main_impl.h` links to `#L51-L57` (omitting lines 58-160), `hd/main_impl.h` links to `#L61-L65` (omitting lines 66-237), and `silentpayments/main_impl.h` links to `#L60-L65` (mismatched at both start and end).

## Does it matter

Clicking the archived permalinks drops reviewers onto tiny 5-to-7 line slices that omit the adaptor-nonce, hardened/normal HD, and shared-secret/label reduction code claimed by the `lines` field. The C code is unaffected.

## What would fix it

Update the three `permalink` anchors on lines 128, 134, and 140 of the archived record to `#L51-L160`, `#L61-L237`, and `#L50-L366` (or split each pin by function so `lines` and `permalink` match).

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` & archived record inspection (`5576d1da62415864b2046e0e208ad63f89d95258`):**
   - `graveyard/GRV-080142.md` L126 vs L128: `lines: "51-160"` vs `#L51-L57` (`p521/src/modules/schnorrsig/main_impl.h`).
   - `graveyard/GRV-080142.md` L132 vs L134: `lines: "61-237"` vs `#L61-L65` (`p521/src/modules/hd/main_impl.h`).
   - `graveyard/GRV-080142.md` L138 vs L140: `lines: "50-366"` vs `#L60-L65` (`p521/src/modules/silentpayments/main_impl.h`).
2. **Inline answer to `TASK-098355`:** `p521/src/curves/p521_exhaustive_groups.h` lines 8-64 allow only `EXHAUSTIVE_TEST_ORDER == 7`, `17`, or `61` (falling through to `#error` otherwise), guaranteeing an odd prime `>= 3`.
