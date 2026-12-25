---
id: "FND-119344"
type: "finding"
title: "Invalid compressed Wycheproof ECDH vectors supply non-square x to p521_ge_set_xo_var"
summary: "GRV-079871 claims invalid compressed Wycheproof ECDH vectors use on-curve x-coordinates and never reach the non-square branch of p521_ge_set_xo_var. In fact, all 11 invalid 67-byte vectors (tcIds 686-696 in wycheproof_ecdh.h:11593-11603) have canonical x < p with non-square curve RHS."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-925842"
lease: "LSE-130938"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a factual catalog discrepancy in merged GRV-079871, which misclassifies all 11 invalid compressed Wycheproof ECDH vectors as on-curve when all 11 have non-square x^3 - 3x + b and reach p521_ge_set_xo_var's sqrt-failure return path; no library defect is established."
claim: "GRV-079871 closes TASK-100025 by claiming that 'The invalid compressed ECDH vectors use on-curve x-coordinates and therefore do not fill this group-level gap' and concluding that off-curve x rejection is not exercised at p521_ge_set_xo_var. At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, however, p521/src/testdata/wycheproof_ecdh.h (blob 631b05c0a428d8553ac631f0d6907613ca014c90, lines 11593-11603) contains 11 invalid (valid = 0) 67-byte compressed vectors (tcIds 686-696, pub offsets 86517-87187): 6 with prefix 0x02 and 5 with prefix 0x03, spanning 6 distinct canonical x-coordinates with 0 <= x < p (for example, tcId 686 has prefix 0x02 and x = 0x00429cb431c18f5f4e4e502f74214e6ac5ec2c3f86b830bac24de95feae142ca7d9aa8aa5b34f55af4b2848f2e6ba6df4c3ecd401a1d7b2a8287a332b202196fadbb). For all 11 vectors, rhs = (x^3 - 3*x + b) mod p is a quadratic non-residue mod p = 2^521 - 1. In p521/src/test_verify.c:118-135, test_wycheproof_ecdh calls secp521r1_ec_pubkey_parse on every vector; p521/src/eckey_impl.h:58-63 accepts the canonical x and passes (&x, pub[0] == 0x03) to p521_ge_set_xo_var, which hits !p521_fe_sqrt(&r->y, &rhs) and returns 0 at p521/src/group_impl.h:293-296. Thus indirect off-curve non-residue coverage through p521_ge_set_xo_var does exist; the actual remaining gaps are that test_verify.c:128-133 does not explicitly assert parsed == 0 and that direct group-level output-state and negated-y storage checks are absent."
targets:
  - "GRV-079871"
  - "TASK-100025"
assumptions:
  - "Inspected graveyard/GRV-079871.md and tasks/TASK-100025.md on upstream/main and rbitcoin-org/libsecp521r1 read-only at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code was compiled or executed."
  - "P-521 field and curve constants (p = 2^521 - 1, a = p - 3, b) are the NIST SP 800-186 secp521r1 constants."
evidence: "Two independent clean-room Python 3 verifications over all 662 vectors in p521/src/testdata/wycheproof_ecdh.h (blob 631b05c0a428d8553ac631f0d6907613ca014c90): exactly 12 vectors have pub_len == 67 (1 valid: tcId 2 with prefix 0x03 and quadratic-residue RHS; 11 invalid: tcIds 686-696 at lines 11593-11603, 6 with prefix 0x02 and 5 with prefix 0x03, 6 distinct x < p). (1) Euler criterion pow((x^3 - 3*x + b) % p, (p - 1) // 2, p) equals p - 1 for all 11 invalid compressed vectors. (2) P-521 square-root exponent y = pow(rhs, 2^519, p) (matching p521_fe_sqrt) yields y^2 == -rhs (mod p) != rhs for all 11 vectors. Static call-chain trace through test_verify.c:123-134, p521_impl.h:278-290, eckey_impl.h:58-63, and group_impl.h:290-310 confirms all 11 enter p521_ge_set_xo_var and take the !p521_fe_sqrt return-0 branch."
finder_confidence: 0.99
prior_art: "Confirms MIS-002535 against GRV-079871 (TASK-100025); zero prior findings on upstream/main target GRV-079871. GRV-079871 cites GRV-078261 and GRV-071717, neither of which evaluates the quadratic-residuosity of wycheproof_ecdh.h tcIds 686-696."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "118-135"
    symbol: "test_wycheproof_ecdh"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L118-L135"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "55-63"
    symbol: "p521_eckey_pubkey_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L55-L63"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "290-310"
    symbol: "p521_ge_set_xo_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L290-L310"
evidence_receipts:
  - claim: "test_wycheproof_ecdh calls secp521r1_ec_pubkey_parse on every vector in p521_wp_ecdh_vecs, including all 11 invalid 67-byte compressed vectors (tcIds 686-696)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection of pinned C source and generated Wycheproof table; no C code executed."
  - claim: "For 67-byte inputs with prefix 0x02 or 0x03 and canonical x < p, p521_eckey_pubkey_parse invokes p521_ge_set_xo_var(elem, &x, pub[0] == 0x03)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static call-chain trace at pinned commit."
  - claim: "p521_ge_set_xo_var calls p521_curve_rhs and returns 0 when p521_fe_sqrt fails on the non-square RHS of tcIds 686-696."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Two independent clean-room Python 3 arithmetic checks over NIST P-521 (Euler criterion and 2^519 square-root exponent)."
links:
  - type: "cites"
    target: "GRV-079871"
    note: "Null-result record that misclassified invalid compressed Wycheproof ECDH vectors as on-curve."
  - type: "about"
    target: "TASK-100025"
    note: "Original lead-research question on odd == 0, odd == 1, and off-curve x test coverage for p521_ge_set_xo_var."
follow_ups: []
---

## What the text says

A merged null-result record classifies the compressed Wycheproof ECDH test vectors and states that the invalid compressed vectors use on-curve x-coordinates, concluding that no compressed-parse test supplies a non-square curve right-hand side to `p521_ge_set_xo_var`.

## The issue

This discrepancy concerns that null-result record on `libsecp521r1`, not SHRINCS. All 11 invalid 67-byte compressed Wycheproof ECDH vectors (`tcIds 686–696` in `p521/src/testdata/wycheproof_ecdh.h:11593-11603`) have valid `0x02`/`0x03` prefixes, canonical `x < p`, and quadratic non-residue right-hand sides `x^3 - 3x + b (mod p)`. The test loop routes all 11 through `secp521r1_ec_pubkey_parse` and `p521_eckey_pubkey_parse` directly into `p521_ge_set_xo_var`'s square-root failure path.

## Does it matter

Readers consulting the catalog would assume the compressed-parse non-residue path is completely unexercised during test runs, missing that 11 Wycheproof vectors already execute it and obscuring the narrower real gap: `test_wycheproof_ecdh` omits an explicit `parsed == 0` check on invalid vectors.

## What would fix it

Correct the coverage catalog entry to record that `tcIds 686–696` indirectly reach `p521_ge_set_xo_var`'s non-square return path via `test_wycheproof_ecdh`, while preserving the narrower remaining gaps (no explicit `parsed == 0` assertion, no direct group-level output-state check on failure, and no direct negated-y storage round trip).

## Words I introduce

None.

## Detailed verification

Confirms `MIS-002535` against `GRV-079871` (answering `TASK-100025`, pinned to `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`).

### 1. Exact census of compressed vectors in `p521/src/testdata/wycheproof_ecdh.h`

Direct inspection and SHA-1 hashing of `p521/src/testdata/wycheproof_ecdh.h` (blob `631b05c0a428d8553ac631f0d6907613ca014c90`, 662 vectors in `p521_wp_ecdh_vecs`, 87,254 bytes in `p521_wp_ecdh_pubs`) shows exactly **12** vectors with `pub_len == 67`:

- **1 valid (`valid = 1`)**: `tcId = 2` (offset `133`, prefix `0x03`, canonical `x < p`, quadratic residue).
- **11 invalid (`valid = 0`)**: `tcIds 686–696` (lines `11593–11603`, offsets `86517, 86584, 86651, 86718, 86785, 86852, 86919, 86986, 87053, 87120, 87187`):
  - Prefixes: **6** with `0x02` (`tcIds 686, 687, 689, 691, 694, 695`) and **5** with `0x03` (`tcIds 688, 690, 692, 693, 696`).
  - All 11 satisfy `0 <= x < p` (6 distinct `x`-coordinates, 6 distinct `rhs` values). Example (`tcId 686`, offset `86517`): prefix `0x02`, `x = 0x00429cb431c18f5f4e4e502f74214e6ac5ec2c3f86b830bac24de95feae142ca7d9aa8aa5b34f55af4b2848f2e6ba6df4c3ecd401a1d7b2a8287a332b202196fadbb`.

### 2. Two independent non-residuosity verifications over NIST P-521

With `p = 2^521 - 1`, `a = p - 3`, and NIST P-521 `b`, for all 11 vectors `tcIds 686–696`, computing `rhs = (x^3 - 3*x + b) mod p`:

1. **Euler criterion / Legendre symbol**: `pow(rhs, (p - 1) // 2, p) == p - 1` for all 11 vectors (0 quadratic residues).
2. **P-521 square-root exponent `(p + 1) / 4 = 2^519` (matching `p521_fe_sqrt`)**: `y = pow(rhs, 2^519, p)` satisfies `y^2 mod p == (p - rhs) mod p != rhs` for all 11 vectors, proving `p521_fe_sqrt` returns `0` on every one of them.

### 3. Call-chain verification and remaining narrower gaps

- `p521/src/test_verify.c:123-127` calls `secp521r1_ec_pubkey_parse(ctx, &pk, &p521_wp_ecdh_pubs[v->pub_off], v->pub_len)` on every entry in `p521_wp_ecdh_vecs`.
- `p521/src/p521_impl.h:278-286` forwards to `p521_eckey_pubkey_parse(&Q, input, inputlen)`.
- `p521/src/eckey_impl.h:58-63` matches `size == 67 && (pub[0] == 0x02 || pub[0] == 0x03)`, parses `x` with `p521_fe_set_bytes_limit(&x, pub + 1)` (succeeds because `x < p`), and calls `p521_ge_set_xo_var(elem, &x, pub[0] == 0x03)`.
- `p521/src/group_impl.h:290-310` computes `p521_curve_rhs(&rhs, x)` and takes `if (!p521_fe_sqrt(&r->y, &rhs)) return 0;` on all 11 vectors.

Therefore, `GRV-079871`'s statement at line 93 that `"The invalid compressed ECDH vectors use on-curve x-coordinates"` is false. The genuine remaining test-coverage gaps are narrower: `test_verify.c:128-133` checks only `if (parsed) { CHECK(secp521r1_ecdh(...) == 0); }` without explicitly asserting `parsed == 0`, and direct group-level assertions for `p521_ge_set_xo_var` failure output state and odd-root storage round trips remain absent.
