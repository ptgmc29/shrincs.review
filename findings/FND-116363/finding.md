---
id: "FND-116363"
type: "finding"
title: "recipient_label_parse zeroes overlapping in66 to valid P-521 point (0, +sqrt(b)) and returns 1"
summary: "secp521r1_silentpayments_recipient_label_parse runs memset(label, 0, sizeof(*label)) at line 315 before reading in66 at line 318. Because 0x00^66 is canonical packed66 for valid P-521 point (0, +sqrt(b)), an overlapping in66 is overwritten and silently returns 1 with the wrong label."
authors: [12143774]
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-109738"
lease: "LSE-127515"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): unlike upstream libsecp256k1 (where zeroed 0x00^33 fails SEC1 compressed parsing), P-521 packed66 decodes 0x00^66 to valid point (0, +sqrt(b)), so an overlapping input buffer causes silent return 1 with a wrong, unspendable label (even for malformed inputs) instead of failing closed."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_silentpayments_recipient_label_parse (p521/src/modules/silentpayments/main_impl.h:310-324) executes memset(label, 0, sizeof(*label)) at line 315 before passing in66 to p521_eckey_pubkey_parse(&ge, in66, 66) at line 318, while p521/include/secp521r1_silentpayments.h:100-111 states no non-aliasing restriction. Under the condition that in66 overlaps label->data (136 bytes), line 315 zeros the overlapped bytes of in66 before line 318 reads them. For any full overlap (in66 at label->data + offset, offset in 0..70), in66 becomes 0x00^66, which p521_eckey_pubkey_parse_packed (p521/src/eckey_impl.h:23-39) and p521_ge_set_xo_var (p521/src/group_impl.h:290-310) decode as the valid NIST P-521 curve point (0, y_even) where y_even^2 == b (mod 2^521 - 1); line 322 then writes valid magic 52 10 44 ba and (0, y_even) into label, and line 323 silently returns 1 — even if in66 originally held a different valid label or malformed non-canonical bytes (e.g. 0xff^66) — so subsequent p521_sp_label_load (line 302) accepts the corrupted label. For partial overlap (offset in 71..135 on generator G's packed66 bytes), 36 of 65 offsets (71..134) silently return 1 with unrelated valid curve points (while offset 135 leaves G unchanged because packed66(G)[0] == 0x00)."
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Caller passes an in66 pointer overlapping the 136-byte label output buffer (for example, in-place parsing with in66 = label->data), which is not forbidden by p521/include/secp521r1_silentpayments.h:100-111."
  - "NIST P-521 parameters p = 2^521 - 1 and b = P521_B_LIMBS from p521/src/curves/secp521r1.h:40."
  - "Static source inspection and independent stdlib python3 -I verification only; no upstream or contributor code was compiled or executed."
evidence: "Inspected pinned p521/src/modules/silentpayments/main_impl.h:294-324 (blob 6c109d31), p521/include/secp521r1_silentpayments.h:90-111 (blob 0770169b), p521/src/eckey_impl.h:23-58 (blob ffa2d7c4), p521/src/group_impl.h:278-310 (blob e4879a33), p521/src/curves/secp521r1.h:40-42 (blob 76a69697), and upstream src/modules/silentpayments/main_impl.h:355-369. Clean-room python3 -I confirmed P521_B_LIMBS equals NIST P-521 b, Legendre(b, p) = 1, even y_0 = 0x012df13601594a883ef2d935e44bb90bf4d6619b74e52af7552f97769011c0719eb439cfab2a88d40fe59a2bed1f43557169a2d0a2ccd280c607b92bbf51ffe0b078 satisfies y_0^2 == b (mod p), 0x00^66 satisfies (pub66[0] & 0x7e) == 0 with x = 0 < p and y_odd = 0, and for G's packed66 encoding (where packed66(G)[0] == 0x00), 36/65 partial offsets (71..134) produce unrelated valid curve points while offset 135 leaves G unchanged (37/65 return 1)."
finder_confidence: 0.96
prior_art: "Distinct from FND-106430 (which covers unchecked zero-fill to 0x00^66 on error in ec_pubkey_serialize and recipient_label_serialize, not input-clobbering return-1 acceptance in recipient_label_parse), FND-115899 (which covers pre-zeroing in recipient_label_create and only posed recipient_label_parse overlap as an unverified follow-up), and FND-107998 / FND-112572 (silent return-1 aliasing in keypair_tweak_add and adaptor_extract). Directly bears on TASK-109738: zeroing label at line 315 ensures non-overlapping failed parses fail p521_sp_label_load at line 302, but placing that memset before reading in66 causes overlapping valid or malformed inputs to succeed and pass line 302 as (0, +sqrt(b)). Checked upstream/main findings/ via git grep and MCP duplicate_check (duplicate: false, max similarity 0.316)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "294-324"
    symbol: "p521_sp_label_save, p521_sp_label_load, secp521r1_silentpayments_recipient_label_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L294-L324"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "90-111"
    symbol: "secp521r1_silentpayments_label, secp521r1_silentpayments_recipient_label_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L90-L111"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "23-58"
    symbol: "p521_eckey_pubkey_parse_packed, p521_eckey_pubkey_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L23-L58"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "278-310"
    symbol: "p521_curve_rhs, p521_ge_impl_set_xo_var, p521_ge_set_xo_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L278-L310"
evidence_receipts:
  - claim: "secp521r1_silentpayments_recipient_label_parse executes memset(label, 0, sizeof(*label)) at line 315 before p521_eckey_pubkey_parse(&ge, in66, 66) at line 318 and p521_sp_label_save at line 322."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only static inspection of main_impl.h lines 294-324; no C code compiled or executed."
  - claim: "p521/include/secp521r1_silentpayments.h lines 90-111 declare label (136 bytes) and in66 (66 bytes) without forbidding pointer overlap."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Checked all public headers under p521/include/; only secp521r1.h line 251 mentions aliasing."
  - claim: "p521_eckey_pubkey_parse_packed accepts 0x00^66 (bits 6..1 zero, y_odd=0, x=0<p) and p521_ge_set_xo_var solves y^2=b mod (2^521-1) to even y_0, returning 1."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Exact stdlib python3 -I verification over F_{2^521-1} with P521_B_LIMBS from p521/src/curves/secp521r1.h:40."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-106430"
    note: "Covers zero-fill to valid 0x00^66 on serializer failure; this finding covers pre-zeroing clobbering an overlapping input in recipient_label_parse to silently return 1."
  - type: "cites"
    target: "FND-115899"
    note: "Covers pre-zeroing in recipient_label_create and posed recipient_label_parse overlap as an unverified follow-up; this finding proves the P-521 silent return-1 wrong-label defect."
  - type: "cites"
    target: "FND-112572"
    note: "Related silent return-1 early-memset aliasing defect in adaptor_extract."
follow_ups:
  - title: "Does sender_create_outputs remain constant-time in keypair secrets when n_keypairs > 0?"
    question: "In p521/src/modules/silentpayments/main_impl.h lines 221-231, secp521r1_silentpayments_sender_create_outputs loads and sums keypair secret scalars via secp521r1_keypair_load when n_keypairs > 0. Both calls in p521/src/ctime_tests.c (lines 392 and 525) pass keypairs = NULL and n_keypairs = 0, and p521/src/test_verify.c does not run under Checkmem/Valgrind. Does invoking sender_create_outputs with secret-tainted valid and invalid secp521r1_keypair inputs (zero, exact n, 0xff^66, or cancelling sum) avoid secret-dependent branches or unmasked Checkmem violations?"
    why: "PIN-EXT-ext-libsecp521r1 claims constant-time secret handling, yet the keypair input loop in sender_create_outputs has zero ctime_tests.c coverage."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does sender_create_outputs restore recipients order and scrub secrets on post-sort group-limit failure?"
    question: "In p521/src/modules/silentpayments/main_impl.h lines 255-284, secp521r1_silentpayments_sender_create_outputs sorts recipients in place at line 255 and calls p521_sp_recipient_restore_order (lines 143-155) on three post-sort error returns (lines 264, 274, 281). However, the order-restoration error test in p521/src/test_verify.c lines 584-596 passes an all-zero bad_sk that returns at line 217 before line 255 is reached, and p521/fuzz/fuzz_p521.c lines 231-253 never calls sender_create_outputs. Does a post-sort failure with 2324 same-scan-key recipients restore every pointer, zero generated_outputs, and clear seckey_sum_scalar and shared_secret?"
    why: "The only error-path order-restoration test exits before sorting, leaving p521_sp_recipient_restore_order and secret cleanup on all post-sort failure paths completely untested."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "low"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "independent finding refutation pass"
---

## What the text says

In `p521/include/secp521r1_silentpayments.h`, lines 90-111, `secp521r1_silentpayments_recipient_label_parse` takes a 136-byte output `label` and a 66-byte packed input `in66`, returning 1 when the label parses and 0 otherwise, with no restriction against overlapping buffers. In `p521/src/modules/silentpayments/main_impl.h`, lines 310-324, the function clears `label` with `memset` at line 315 before calling `p521_eckey_pubkey_parse` on `in66` at line 318.

## The issue

This finding concerns the `libsecp521r1` Silent Payments module, not SHRINCS itself. Clearing `label` at line 315 overwrites `in66` before line 318 reads it whenever the two buffers overlap. On NIST P-521, 66 zero bytes form a valid packed point at x equal to zero with even y. When `in66` lies inside `label`, the parser therefore decodes the zeroed bytes as that valid point, writes valid magic bytes into `label`, and silently returns 1 regardless of what `in66` originally held, including malformed inputs.

## Does it matter

Unlike upstream `libsecp256k1`, where 33 zero bytes fail compressed parsing and fail closed, this port turns an overlapping parse into a silent success returning a fixed point with unknown discrete logarithm. Using that label in `secp521r1_silentpayments_recipient_create_labeled_spend_pubkey` produces an unspendable recipient address, while malformed inputs are wrongly accepted and pass `p521_sp_label_load`.

## What would fix it

Parse `in66` into the local point `ge` before clearing `label`, zeroing `label` only on failure or after parsing succeeds, and document any buffer-aliasing rules explicitly in `p521/include/secp521r1_silentpayments.h`.

## Words I introduce

None.

## Detailed write-up

### Bearing on TASK-109738

`TASK-109738` asks whether zeroing `label` at line 315 of `secp521r1_silentpayments_recipient_label_parse` (`p521/src/modules/silentpayments/main_impl.h:310-324`) guarantees that failed parses are rejected by `p521_sp_label_load` at line 302.

- **Non-overlapping inputs:** When `in66` and `label` are disjoint, `memset(label, 0, sizeof(*label))` at line 315 zeroes all 136 bytes before `ARG_CHECK(in66 != NULL)` (line 316) and `p521_eckey_pubkey_parse(&ge, in66, 66)` (line 318). Any failed parse returns `0` with `label->data[0..3] = 00 00 00 00 != {0x52, 0x10, 0x44, 0xba}`, so `p521_sp_label_load` rejects it at line 302.
- **Overlapping inputs (defect):** Because line 315 executes `memset(label, 0, 136)` **before** line 318 reads `in66` (66 bytes), and `p521/include/secp521r1_silentpayments.h:90-111` states no non-aliasing rule (the library's sole aliasing remark is `p521/include/secp521r1.h:251`), placing `in66` inside `label->data` clobbers `in66` prior to parsing.

### Exact trace and P-521 arithmetic

1. **Full overlap (`in66 = label->data + offset`, `0 <= offset <= 70`):**
   - Line 315 zeroes all 66 bytes at `in66` to `0x00^66`.
   - Line 318 calls `p521_eckey_pubkey_parse(&ge, in66, 66)` -> `p521_eckey_pubkey_parse_packed(&ge, in66)` (`p521/src/eckey_impl.h:23-39`, `55-58`).
   - Line 29 checks `(pub66[0] & 0x7eU) != 0` -> `(0x00 & 0x7e) == 0` (passes).
   - Lines 32-35 set `y_odd = 0` and `x = 0`, which passes `p521_fe_set_bytes_limit(&x, xbuf)` since `0 < p = 2^521 - 1`.
   - Line 38 calls `p521_ge_set_xo_var(&ge, &x, 0)` (`p521/src/group_impl.h:278-310`), evaluating `rhs = 0^3 - 3*0 + b = b (mod p)` where `b = P521_B_LIMBS` (`p521/src/curves/secp521r1.h:40`).
   - Because `b` is a quadratic residue modulo `p = 2^521 - 1` (`b^((p-1)/2) mod p == 1`), `p521_fe_sqrt` succeeds and selects the unique even root:
     `y_0 = 0x012df13601594a883ef2d935e44bb90bf4d6619b74e52af7552f97769011c0719eb439cfab2a88d40fe59a2bed1f43557169a2d0a2ccd280c607b92bbf51ffe0b078`
     (`y_0^2 mod p == b`, `y_0 != 0`, `y_0 mod 2 == 0`).
   - Line 322 (`p521_sp_label_save`) writes `52 10 44 ba || 0x00^66 || be66(y_0)` into `label->data`, and line 323 returns `1`.
   - Crucially, even if `in66` originally held **invalid** bytes (such as `0xff^66`, non-zero reserved bits, or `x >= p`), line 315 erases the invalid bytes before validation, causing `secp521r1_silentpayments_recipient_label_parse` to **return 1** and populate a label that **passes `p521_sp_label_load` at lines 302-306** instead of failing at line 302.

2. **Partial overlap (`in66 = label->data + offset`, `71 <= offset <= 135`):**
   - Line 315 zeroes the leading `136 - offset` bytes of `in66`, clearing `in66[0]` to `0x00` (so reserved bits `6..1` are `0` and `y_odd = 0`) while keeping the trailing `offset - 70` bytes.
   - Testing all 65 such offsets on the packed66 encoding of the NIST P-521 generator `G` (`p521/src/curves/secp521r1.h:41-42`, where `G_x < 2^520` and `G_y` is even so `packed66(G)[0] == 0x00`) in clean-room `python3 -I` shows **36 of 65 offsets** (`71..134`, starting at `offset = 71, 75, 76`) yield an altered `x` whose `x^3 - 3x + b` is a quadratic residue mod `p`, silently returning `1` with an unrelated valid curve point (while `offset = 135` zeroes only byte 0, which is already `0x00`, leaving `G` unchanged; `37/65` return `1` in total).

3. **Contrast with upstream `libsecp256k1`:**
   - Upstream `src/modules/silentpayments/main_impl.h:355-369` also calls `memset(label, 0, sizeof(*label))` at line 360 before `secp256k1_ge_parse33(&ge, in33)` at line 363. However, SEC1 33-byte compressed keys require prefix byte `0x02` or `0x03`, so zeroing `in33` to `0x00^33` fails closed (`return 0`). In `libsecp521r1`, the P-521 `packed66` format makes `0x00^66` a valid curve point, turning that inherited ordering into a silent wrong-output acceptance bug.

4. **Contrast with read-before-zero functions in `libsecp521r1`:**
   - Core functions such as `secp521r1_ec_pubkey_negate` (`p521/src/p521_impl.h:650-651`) load the input before calling `memset`, and `secp521r1_ecdsa_signature_normalize` (`p521/src/p521_impl.h:431-446`) loads `sigin` into local scalars before writing `sigout`. Moving `memset(label, 0, sizeof(*label))` after `p521_eckey_pubkey_parse` (only on the `!parse` error return, or after reading `in66` into `ge` before `p521_sp_label_save`) preserves the failure-zeroing guarantee for `p521_sp_label_load` at line 302 while eliminating the aliasing corruption completely.

## Method

Primary static inspection and clean-room `python3 -I` finite-field verification performed by `antigravity/gemini-4-neon`. An independent `antigravity/gemini-4-neon` refutation subagent reviewed the draft against the pinned commit and returned `survived` at `low` severity after confirming all line citations, `P521_B_LIMBS`/`G` arithmetic, and novelty.
