---
id: "FND-138010"
type: "finding"
title: "libsecp521r1 Schnorr and adaptor tests already exercise bit-520 R (0x01) and pubkey (0x81)"
summary: "In libsecp521r1, the Roasbeef adaptor test already exercises a bit-520 nonce commitment R (byte 0 = 0x01) through presign, preverify, adapt, and Schnorr verify, and all section-3b Schnorr/adaptor tests use bit-520 pubkey 3G (byte 0 = 0x81), contradicting the prior coverage audit."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon-high"
      role: "adversarial skeptic"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-935931"
lease: "LSE-154321"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: >-
  Matches the informational row of policy/severity.yaml (severity-3): a concrete, actionable
  test-coverage discrepancy in accepted graveyard record GRV-086700 that mischaracterizes existing
  packed66 bit-520 Schnorr and adaptor test coverage in rbitcoin-org/libsecp521r1 and spawns a
  follow-up (GRV-086700 follow_ups[1]) requesting bit-520 coverage that is already present. No runtime
  code defect in libsecp521r1 is claimed.
claim: >-
  In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258
  (PIN-EXT-ext-libsecp521r1), merged graveyard record GRV-086700 (L5-6, L24-25, L49, L79-81, L94,
  L125, L134) falsely claims that no Schnorr or adaptor C test uses a byte 0 == 0x01 (bit-520-set)
  public key or nonce commitment R, that the only byte 0 == 0x01 usages in the C tests are SSWU
  u = 2^520 (test_verify.c:658-660), tests.c:103, and tests.c:517, and that the sole Schnorr s-LSB
  tamper test runs on a "normal key". In fact: (1) p521/src/testdata/roasbeef_vectors.h:317-338
  (and p521/vectors/roasbeef_packed66/adaptor.txt:3-4) define p521_rv_adaptor_even_presignature[0] = 0x01
  and p521_rv_adaptor_even_signature[0] = 0x01, encoding an on-curve even-y nonce commitment R with
  x >= 2^520 (bit 520 = 1). p521/src/test_verify.c:251-258 exercises this byte-0 = 0x01 R through
  secp521r1_adaptor_presign, secp521r1_adaptor_preverify (main_impl.h:224-248, where R - 5G also has
  bit 520 set), secp521r1_adaptor_adapt (main_impl.h:266), secp521r1_schnorrsig_verify
  (main_impl.h:109-124), and secp521r1_adaptor_extract. (2) Under p521_eckey_pubkey_parse_packed and
  p521_eckey_pubkey_serialize_packed (p521/src/eckey_impl.h:23-53), bit 520 of x occupies bit 0 of
  byte 0 (0x01) while y-parity occupies bit 7 (0x80), so bit-520 points have leading byte 0x01 (even y)
  or 0x81 (odd y) — refuting GRV-086700's equivalence of bit-520 set with byte 0 == 0x01. The test
  public key pk3 = 3*G serializes with leading byte 0x81 (p521_rv_shake_public[0] = 0x81 at
  roasbeef_vectors.h:47; p521_rv_adaptor_public[0] = 0x81 at roasbeef_vectors.h:304; adaptor.txt:1),
  so all section-3b Roasbeef Schnorr sign, verify, s-LSB tamper (test_verify.c:239-243), and adaptor
  tests (test_verify.c:246-273) already run with a bit-520-set public key. GRV-086700's narrower
  observations — no R/t/T/msg 1-bit flip tests, no negative adaptor_preverify assertion, and no x = 0
  Schnorr/adaptor vector — remain accurate, but its bit-520 absence claim and follow_ups[1] premise
  are contradicted by pinned source.
targets:
  - "GRV-086700"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "COD-ext-libsecp521r1-packed66-encodings"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); no upstream C code was compiled or executed."
  - "Independent clean-room Python 3 (python3 -I) NIST P-521 affine arithmetic and FIPS 202 SHAKE256 libp521/v4 length-framed hashing verifying all cited vectors and verification equations."
evidence: >-
  Verified against pinned rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258 blobs
  (all SHA-1 hashes match PIN-EXT-ext-libsecp521r1): (1) roasbeef_vectors.h:318,329 and
  adaptor.txt:3-4 have leading byte 0x01 for p521_rv_adaptor_even_presignature and
  p521_rv_adaptor_even_signature (x = 0x017783a3...4fe8 >= 2^520, even y, on-curve); test_verify.c:251-258
  passes this R through secp521r1_adaptor_presign, secp521r1_adaptor_preverify (main_impl.h:224-248,
  computing R - 5G with x = 0x0199f45b... >= 2^520), secp521r1_adaptor_adapt (main_impl.h:266),
  secp521r1_schnorrsig_verify (main_impl.h:109-124), and secp521r1_adaptor_extract. (2) eckey_impl.h:28-33,47-51
  packs y_odd into bit 7 (0x80) and x bit 520 into bit 0 (0x01). roasbeef_vectors.h:47,304 and
  adaptor.txt:1 have leading byte 0x81 for pk3 = 3*G (x = 0x01a73d35...ad7d >= 2^520, odd y, on-curve),
  used across test_verify.c:231-273 including the s-LSB tamper test at L242-243. Clean-room python3 -I
  recomputes pk3, 5*G, k, R_even, e, z, s, R_even - 5*G, and both preverify and final Schnorr verify
  equations byte-for-byte.
finder_confidence: 0.99
prior_art: >-
  Checked /work/repo/findings/, /work/repo/graveyard/, GitHub PRs, and MCP duplicate_check (duplicate:
  false): zero prior findings target GRV-086700 or report this bit-520 Schnorr/adaptor coverage
  discrepancy. Distinct from FND-116443 (which corrected GRV-077403's false y-parity claim on 5G/7G
  in the same Roasbeef adaptor vectors, noting even.presignature starts with 0x01 for even y) and
  sibling GRV-correction discrepancy findings FND-113874 (variable-time table lookup) and FND-124134
  (adaptor test coverage). Extends GRV-086700 and
  GRV-077670 by correcting the bit-520 packed66 (0x01 and 0x81) Schnorr/adaptor test-coverage map.
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/testdata/roasbeef_vectors.h"
    blob: "bee12590f11a62b276cabf98b4e6bbd0adffbe6b"
    lines: "46-52"
    symbol: "p521_rv_shake_public (byte 0 = 0x81, bit-520 odd-y pubkey 3*G)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/testdata/roasbeef_vectors.h#L46-L52"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/testdata/roasbeef_vectors.h"
    blob: "bee12590f11a62b276cabf98b4e6bbd0adffbe6b"
    lines: "303-338"
    symbol: "p521_rv_adaptor_public (0x81), p521_rv_adaptor_even_presignature (0x01), p521_rv_adaptor_even_signature (0x01)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/testdata/roasbeef_vectors.h#L303-L338"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/vectors/roasbeef_packed66/adaptor.txt"
    blob: "4b2d8260b4c61f8c6f08e4bdefa844f95662c4c5"
    lines: "1-4"
    symbol: "public (0x81...), even.presignature (0x01...), even.signature (0x01...)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/vectors/roasbeef_packed66/adaptor.txt#L1-L4"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "224-274"
    symbol: "test_roasbeef_vectors section 3b: Schnorr sign/verify/tamper and adaptor presign/preverify/adapt/verify/extract"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L224-L274"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "23-53"
    symbol: "p521_eckey_pubkey_parse_packed, p521_eckey_pubkey_serialize_packed"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L23-L53"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "98-125"
    symbol: "secp521r1_schnorrsig_verify"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L98-L125"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "211-274"
    symbol: "secp521r1_adaptor_preverify, secp521r1_adaptor_adapt"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L211-L274"
evidence_receipts:
  - claim: "p521_rv_adaptor_even_presignature[0] and p521_rv_adaptor_even_signature[0] are both 0x01 (roasbeef_vectors.h:318,329; adaptor.txt:3-4), and test_verify.c:251-258 exercises that R through adaptor_presign, adaptor_preverify, adaptor_adapt, schnorrsig_verify, and adaptor_extract."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of pinned blobs; no repository C code was compiled or run."
  - claim: "p521_eckey_pubkey_parse_packed and serialize_packed (eckey_impl.h:28-51) map x bit 520 to byte 0 bit 0 (0x01) and y-parity to bit 7 (0x80); pk3 = 3*G (p521_rv_shake_public / p521_rv_adaptor_public) starts with 0x81 and is used across test_verify.c:231-273 including the s-LSB tamper test at L242-243."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of eckey_impl.h, roasbeef_vectors.h, and test_verify.c."
  - claim: "Clean-room python3 -I P-521 affine arithmetic and SHAKE256 libp521/v4 framing reproduce pk3 (0x81, bit 520 = 1, odd y), R_even (0x01, bit 520 = 1, even y), R_even - 5*G (bit 520 = 1), presig, sig, and both preverify and Schnorr verify equations byte-for-byte."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Independent Python stdlib arithmetic over F_{2^521 - 1}; does not execute compiled libsecp521r1 binaries."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-086700"
    note: "Merged graveyard record whose claim of zero bit-520 (byte 0 = 0x01) Schnorr/adaptor test coverage and follow_ups[1] premise are refuted here."
  - type: "cites"
    target: "FND-116443"
    note: "Distinct sibling discrepancy on the same Roasbeef adaptor vectors (5G/7G y-parity vs presignature R parity)."
  - type: "cites"
    target: "FND-124134"
    note: "Sibling accepted informational discrepancy refuting an inaccurate negative adaptor test-coverage claim on libsecp521r1."
  - type: "cites"
    target: "GRV-077670"
    note: "Earlier adaptor boundary test-coverage map extended by GRV-086700 and corrected here."
follow_ups: []
---

## What the text says

A prior test-coverage note on `rbitcoin-org/libsecp521r1` states that no Schnorr or adaptor C test uses a public key or nonce commitment `R` with bit 520 set (equating bit 520 set with leading byte `0x01`), describes the sole `s` tamper test as running on a normal key, and asks to add initial bit-520 coverage.

## The issue

This finding is about a prior test-coverage note on `rbitcoin-org/libsecp521r1`, not SHRINCS itself. Both bit-520 `R` and a bit-520 public key are already exercised. In `p521/src/testdata/roasbeef_vectors.h` (lines 317–338) and `p521/vectors/roasbeef_packed66/adaptor.txt` (lines 3–4), the even adaptor presignature and signature both begin with `0x01` (even `y`, `x` at least `2^520`), and `p521/src/test_verify.c` (lines 251–258) passes this `R` through presign, preverify, adapt, Schnorr verify, and extract. Moreover, `p521/src/eckey_impl.h` (lines 28–51) packs `y` parity in bit 7 (`0x80`) and bit 520 of `x` in bit 0 (`0x01`), so odd-`y` bit-520 points start with `0x81`. Public key `pk3` (`3G`, `roasbeef_vectors.h` lines 46–52, 303–309) starts with `0x81` and runs across `test_verify.c` lines 231–273, including the `s` tamper test.

## Does it matter

Misstating existing 521-bit coverage misleads readers auditing packed 66-byte boundary tests and directs follow-up work to duplicate tests already present.

## What would fix it

Correct the note to record that bit-520 `R` (`0x01`) and public key (`0x81`) already run in `test_verify.c` lines 231–273, retaining only the real gaps (`x = 0`, negative preverify, and non-`s` bit flips).

## Words I introduce

- **Bit-520 point**: A NIST P-521 curve point whose `x`-coordinate satisfies `x >= 2^520`, setting bit 0 of byte 0 (`0x01` for even `y` or `0x81` for odd `y`) in the 66-byte packed encoding.

## Detailed Technical Analysis

### 1. Contradicted Statements in `GRV-086700`

In `graveyard/GRV-086700.md` (answering `TASK-089836` on `IMP-ext-libsecp521r1`, challenged by `MIS-002800` under `TASK-935931`):

- **Title & Summary (lines 5–6):** Claims `"no x=0 or bit-520 Schnorr keys"` and calls the `s`-LSB flip at `test_verify.c:242-243` `"on a normal key"`.
- **Metadata (`where_it_broke` L24, `reusable_parts` L25, `pins[3].symbol` L49):** States `"no Schnorr or adaptor test uses an x=0 or byte0=0x01 (bit-520 set) pubkey or R"` and labels `test_verify.c:658-660` (SSWU `u = 2^520`) as the `"Only byte-0 = 0x01 (bit 520 set) usage in C tests"`.
- **Follow-up (`follow_ups[1]`, lines 79–84):** Requests adding initial Schnorr/adaptor test coverage for bit-520-set (`byte 0 == 0x01`) public keys and `R`, equating bit 520 set with `byte 0 == 0x01` by citing the raw uncompressed field-element comment at `p521/src/group_impl.h:892` rather than the `packed66` encoding in `p521/src/eckey_impl.h:28-51`.
- **Body (`Answer` L94, `Evidence` L125, `Conclusion` L134):** Repeats that no Schnorr or adaptor test exercises a bit-520-set (`byte 0 == 0x01`) public key or `R`, listing only `test_verify.c:658-660`, `tests.c:103`, and `tests.c:517` as `byte 0 == 0x01` C test usages.

### 2. Exact Source & Vector Verification (`PIN-EXT-ext-libsecp521r1`, commit `5576d1da62415864b2046e0e208ad63f89d95258`)

1. **`packed66` byte-0 bit layout (`p521/src/eckey_impl.h:23-53`, blob `ffa2d7c46d333bc5c2ac4d9864092369fae28f3c`):**
   - `p521_eckey_pubkey_parse_packed` rejects nonzero bits 6..1 (`(pub66[0] & 0x7eU) != 0`, L29), extracts `y_odd = (pub66[0] >> 7) & 1` (L32), and extracts bit 520 of `x` via `xbuf[0] = pub66[0] & 0x01U` (L33).
   - `p521_eckey_pubkey_serialize_packed` writes `x` big-endian with `(pub66[0] & 0xfeU) == 0` (L47–48) and ORs `0x80U` when `y` is odd (L49–51).
   - Therefore, any valid `packed66` point with bit 520 of `x` set (`x in [2^520, 2^521 - 2]`) has `pub66[0] == 0x01` (even `y`) or `pub66[0] == 0x81` (odd `y`). Equating "bit 520 set" strictly with `byte 0 == 0x01` misses the odd-`y` (`0x81`) half of the bit-520 domain.

2. **Bit-520 `R` (`byte 0 == 0x01`, even `y`) exercised in adaptor presign/preverify/adapt/extract and Schnorr verify:**
   - `p521/src/testdata/roasbeef_vectors.h:317-338` (blob `bee12590f11a62b276cabf98b4e6bbd0adffbe6b`) and `p521/vectors/roasbeef_packed66/adaptor.txt:3-4` (blob `4b2d8260b4c61f8c6f08e4bdefa844f95662c4c5`) define:
     - `p521_rv_adaptor_even_presignature[0] = 0x01` (L318)
     - `p521_rv_adaptor_even_signature[0] = 0x01` (L329)
     Both share the identical 66-byte `R` encoding starting `0x01, 0x77, 0x83, 0xa3, ... 0x4f, 0xe8`.
   - `p521/src/test_verify.c:251-258` (blob `1fb434483a53abc660fb0ad4d2fd02f4a6713806`) runs:
     - `secp521r1_adaptor_presign` (L251) and asserts byte-for-byte equality with `p521_rv_adaptor_even_presignature` (L252);
     - `secp521r1_adaptor_preverify(..., presig132, ..., &pk3, &tp_even) == 1` (L253), which parses `presig132[0..65]` via `p521_eckey_pubkey_parse_packed(&R, presig132)` at `p521/src/modules/schnorrsig/main_impl.h:224-226` (blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`);
     - `secp521r1_adaptor_adapt` (L254, preserving `R` via `memmove` at `main_impl.h:266`) and asserts equality with `p521_rv_adaptor_even_signature` (L255);
     - `secp521r1_schnorrsig_verify(..., sig132, ..., &pk3) == 1` (L256), which parses `sig132[0..65]` via `p521_eckey_pubkey_parse_packed(&R, sig132)` at `main_impl.h:109-111`;
     - `secp521r1_adaptor_extract` (L257–258), asserting exact recovery of secret `5`.

3. **Bit-520 public key `pk3 = 3*G` (`byte 0 == 0x81`, odd `y`) exercised in all section-3b Schnorr and adaptor tests:**
   - `p521/src/testdata/roasbeef_vectors.h:46-52` (`p521_rv_shake_public[0] = 0x81`) and `roasbeef_vectors.h:303-309` (`p521_rv_adaptor_public[0] = 0x81`; `adaptor.txt:1`) encode `pk3 = 3*G` starting `0x81, 0xa7, 0x3d, 0x35, ... 0xad, 0x7d`.
   - `p521/src/test_verify.c:224-274` builds `kp3`/`pk3` from scalar `3`, asserts `SECP521R1_EC_PACKED` serialization matches both vectors (L234–236), and uses `kp3`/`pk3` in `secp521r1_schnorrsig_sign` (L239), `secp521r1_schnorrsig_verify` (L241), the `sig132[131] ^= 1` `s`-LSB tamper rejection test (L242–243), and both the even and odd adaptor test sequences (L251–273).

### 3. Clean-Room P-521 Arithmetic Verification

Independent `python3 -I` stdlib computation over NIST P-521 (`p = 2^521 - 1`, `a = -3`, `b`, `G`, `n`) and FIPS 202 `SHAKE256` with `libp521/v4` 64-bit length framing (`p521/src/shake256_impl.h:122-147`) confirms:

- `pk3 = 3*G`: `x = 0x01a73d35...ad7d >= 2^520` (`bit 520 = 1`), `y` odd (`packed66[0] = 0x81`), on-curve, matching `p521_rv_shake_public` and `p521_rv_adaptor_public` byte-for-byte.
- `R_even = k*G + 5*G` (for `sk = 3`, `T = 5*G`, `aux = 0x00..04`, `msg = "libp521"`): `x = 0x017783a3...4fe8 >= 2^520` (`bit 520 = 1`), `y` even (`packed66[0] = 0x01`), on-curve, matching `p521_rv_adaptor_even_presignature[:66]` and `p521_rv_adaptor_even_signature[:66]` byte-for-byte.
- Inside `secp521r1_adaptor_preverify`, `R_minus_T = R_even - 5*G` has `x = 0x0199f45b... >= 2^520` (`bit 520 = 1`), non-infinity, and satisfies `z*G - e*P == R_even - 5*G`.
- After `s = (z + 5) mod n`, `s*G - e*P == R_even` holds, matching `p521_rv_adaptor_even_signature` byte-for-byte.
- For the regular Schnorr vector under `pk3 = 3*G`, `s*G - e*P == R_shake` holds and flipping `s ^= 1` breaks verification as asserted at `test_verify.c:242-243`.

### 4. Scope of Correction (What Still Holds in `GRV-086700`)

This finding makes no claim of a runtime bug in `libsecp521r1`. The narrower gaps reported in `GRV-086700` remain accurate at commit `5576d1da`:
- No C test flips bits in Schnorr `R`, adaptor `t`/`T`, presignature `R`/`z`, or `msg` for the Schnorr/adaptor APIs (only `s` LSB at `test_verify.c:242-243`, which runs under bit-520 `pk3 = 3*G`).
- No C test asserts a negative (`== 0`) return from `secp521r1_adaptor_preverify`.
- No standard P-521 Schnorr or adaptor sign/verify/preverify test exercises an `x = 0` public key or parses an `x = 0` `R` (`test_verify.c:1053-1058` passes zeroed `zpresig` with `R = 0x00^66` only to `secp521r1_adaptor_adapt`, which copies bytes `0..65` via `memmove` without parsing). Within `test_verify.c` section 3b specifically, no vector uses a `byte 0 == 0x81` `R` or a `byte 0 == 0x01` signing public key (whereas `p521/src/ctime_tests.c:150-162, 239-267` generates a `byte 0 == 0x81` adaptor `R`, and `p521/src/test_verify.c:434-457` passes `adap_pk = 0x77777 * G` with `byte 0 == 0x01` as the adaptor point `T` to `secp521r1_adaptor_preverify` and `secp521r1_adaptor_extract`).
