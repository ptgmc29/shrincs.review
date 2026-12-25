---
id: "FND-154163"
type: "finding"
title: "test_verify.c never tests non-zero 0x7e reserved bits in sig132[0] for secp521r1_schnorrsig_verify"
summary: "In rbitcoin-org/libsecp521r1 p521/src/test_verify.c, all nine secp521r1_schnorrsig_verify calls test eight valid signatures and one s-LSB flip (sig132[131] ^= 1); reserved bits 6..1 (0x7e) are checked only on secp521r1_ec_pubkey_parse (lines 856-862), never on sig132[0]."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-933769"
lease: "LSE-174721"
finding_type: "vector-gap"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (defence-in-depth / test-coverage gap): secp521r1_schnorrsig_verify itself delegates R parsing to p521_eckey_pubkey_parse_packed, which rejects non-zero 0x7e bits, so the pinned verifier is not broken; however, no deterministic test in test_verify.c or ctime_tests.c exercises sig132[0] |= (1U << i) for i in 1..6 against secp521r1_schnorrsig_verify, leaving a regression that drops canonical R-bit enforcement in Schnorr verification undetected."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (p521/src/test_verify.c, blob 1fb434483a53abc660fb0ad4d2fd02f4a6713806), secp521r1_schnorrsig_verify is called exactly nine times (lines 241, 243, 256, 271, 347, 369, 390, 418, 456): eight calls assert acceptance (== 1) on valid signatures and only one call (line 243) asserts rejection (== 0), after flipping only sig132[131] ^= 1 (the least-significant bit of s at line 242). The reserved-bit rejection loop at lines 856-862 ('Nonzero reserved bits 6..1 in packed66 MUST be rejected!', bad66[0] |= (1U << i) for i = 1..6) tests only secp521r1_ec_pubkey_parse and never passes a mutated sig132[0] to secp521r1_schnorrsig_verify (nor do tests.c or ctime_tests.c)."
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "CI relies on test_verify.c to enforce canonical packed66 reserved-bit (0x7e) rejection across every public verification entry point."
evidence: "Static and automated audit (evidence/repro.py) of pinned p521/src/test_verify.c (blob 1fb434483a53abc660fb0ad4d2fd02f4a6713806), p521/src/tests.c (d6e5dcc2), and p521/src/ctime_tests.c (ae2df246): confirms test_verify.c contains exactly 9 secp521r1_schnorrsig_verify call sites (8 expecting 1; 1 expecting 0 at line 243 after sig132[131] ^= 1 at line 242), 0 calls mutating sig132[0] with mask 0x7e, and lines 856-862 testing bits 1..6 exclusively against secp521r1_ec_pubkey_parse; tests.c has 0 calls and ctime_tests.c has 1 positive call (line 234)."
finder_confidence: 0.99
prior_art: "Answers terminal follow-up TASK-933769 (LEAD-auto-GRV-081245-2, spawned by GRV-081245). Checked merged findings, graveyard records, and MCP duplicate_check (duplicate: false, nearest 0.600 is LEAD-auto-GRV-081245-2 itself). Distinct from FND-110398 / FND-115776 / FND-120052 (adaptor_adapt and adaptor_extract accepting non-canonical packed66 R without parsing) and FND-119148 (fuzz_p521.c packed66 round-trip)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    lines: "238-274"
    symbol: "secp521r1_schnorrsig_verify test calls (only sig132[131] ^= 1 mutated)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L238-L274"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    lines: "853-863"
    symbol: "0x7e reserved-bit loop testing only secp521r1_ec_pubkey_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L853-L863"
evidence_receipts:
  - claim: "test_verify.c has 9 secp521r1_schnorrsig_verify calls (8 positive, 1 negative mutating sig132[131] ^= 1) and never tests non-zero 0x7e reserved bits in sig132[0]; lines 856-862 test 0x7e only on secp521r1_ec_pubkey_parse."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Verified statically and via source audit script (evidence/repro.py) on pinned test_verify.c (1fb43448), tests.c (d6e5dcc2), and ctime_tests.c (ae2df246)."
    evidence_path: "findings/FND-154163/evidence/repro.py"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-081245"
  - type: "cites"
    target: "FND-110398"
  - type: "cites"
    target: "FND-119148"
follow_ups: []
---

## What the text says

In `p521/src/test_verify.c`, lines 856–862 assert that every non-zero reserved bit in bits 6..1 (`0x7e`) of a `packed66` encoding must be rejected by looping `bad66[0] |= (unsigned char)(1U << i)` for `i = 1..6` and passing `bad66` to `secp521r1_ec_pubkey_parse`. Lines 238–456 exercise `secp521r1_schnorrsig_verify` across nine call sites.

## The issue

This finding is about `libsecp521r1`'s verification test suite rather than SHRINCS itself. None of the nine `secp521r1_schnorrsig_verify` calls in `test_verify.c` (nor any call in `tests.c` or `ctime_tests.c`) tests non-zero `0x7e` reserved bits in `sig132[0]`. Eight of the nine calls expect `1` on valid signatures, and the lone negative call at line 243 flips only `sig132[131] ^= 1` (the low bit of `s`).

## Does it matter

`secp521r1_schnorrsig_verify` delegates `R` decoding to `p521_eckey_pubkey_parse_packed`, which currently rejects non-zero `0x7e` bits. However, without a dedicated negative test on `sig132[0]`, a refactor that weakens or bypasses `R` canonicality checks in `secp521r1_schnorrsig_verify` (creating 63 malleable `sig132` encodings per signature) would still pass the entire `test_verify.c` suite.

## What would fix it

Add a loop in `p521/src/test_verify.c` alongside lines 241–243 setting `bad_sig[0] |= (unsigned char)(1U << i)` for `i = 1..6` on a valid `sig132` and asserting `secp521r1_schnorrsig_verify(...) == 0` for each bit.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Exhaustive Audit of `secp521r1_schnorrsig_verify` Call Sites (`findings/FND-154163/evidence/repro.py`)

Across pinned `p521/src/test_verify.c` (blob `1fb43448`), `p521/src/tests.c` (blob `d6e5dcc2`), and `p521/src/ctime_tests.c` (blob `ae2df246`):

- **`test_verify.c` (9 calls total):**
  - Lines 241, 256, 271, 347, 369, 390, 418, 456: all 8 expect `== 1` on valid signatures.
  - Line 243: the sole negative check (`== 0`), preceded by line 242 `sig132[131] ^= 1` (mutating scalar `s`, never `sig132[0]`).
  - Lines 856–862: tests `bad66[0] |= (1U << i)` for `i = 1..6` exclusively against `secp521r1_ec_pubkey_parse`.
- **`tests.c`:** 0 calls to `secp521r1_schnorrsig_verify`.
- **`ctime_tests.c`:** 1 positive call at line 234 (`== 1`).
- **`fuzz_p521.c`:** line 128 invokes `secp521r1_schnorrsig_verify` on fuzz bytes without asserting rejection when `(buf[66] & 0x7eU) != 0`.
