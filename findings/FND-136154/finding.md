---
id: "FND-136154"
type: "finding"
title: "P521_SC_NC has 4 full 64-bit limbs plus nc[4]=5, not 5 full limbs"
summary: "GRV-071200 line 6 states that P521_SC_NC has '5 full + nc[4]=5 (259b)' limbs (implying 6 limbs) and bounds limb-5 carry by 128. In pinned p521/src/curves/secp521r1.h lines 63-64, P521_SC_NC_WORDS is 5: four full 64-bit limbs nc[0..3] plus nc[4]=5, giving p_hi=0 and carry <= 1 into limb 5."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-109461"
lease: "LSE-151385"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Wrong limb count ('5 full + nc[4]=5' instead of 4 full + nc[4]=5) in a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-071200 line 6 (summary) states 'NC limbs: 5 full + nc[4]=5 (259b)' (6 limbs total, 323 bits), whereas pinned p521/src/curves/secp521r1.h lines 63-64 define P521_SC_NC_WORDS as 5: four full 64-bit limbs nc[0..3] plus nc[4] = 5 (259 bits total), so at i = 4 in p521_scalar_set_b66_wide (p521/src/scalar_impl.h lines 189-195) hi * nc[4] <= 635 yields p_hi = 0 and carry into limb 5 is at most 1 (leaving w[8] <= 512)."
targets:
  - "GRV-071200"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In p521/src/curves/secp521r1.h lines 63-64 (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa), P521_SC_NC_WORDS is 5 and P521_SC_NC has five entries: four 64-bit limbs nc[0..3] plus nc[4] = 0x5 (259 bits = 4*64 + 3). In p521/src/scalar_impl.h lines 189-201 (blob 8278df4baf268279963cdadd4825db7f699ccb2d), the multiply-accumulate loop runs i = 0..4; at i = 4 with worst-case hi = 127 and all-0xff input, hi * nc[4] = 635 gives p_hi = 0, cout = 1, carry = 1 into limb 5, and final w[8] = 0x200 = 512."
finder_confidence: 0.99
prior_art: "Differs from FND-106146 and FND-113440, which analyze libsecp521r1 implementation behavior rather than the false '5 full + nc[4]=5' limb-count statement in GRV-071200."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "62-64"
    symbol: "P521_SC_N, P521_SC_NC_WORDS, P521_SC_NC"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L62-L64"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "176-207"
    symbol: "p521_scalar_set_b66_wide"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L176-L207"
evidence_receipts:
  - claim: "P521_SC_NC_WORDS is 5 with four full 64-bit limbs nc[0..3] and nc[4] = 5 (259 bits), contradicting GRV-071200's '5 full + nc[4]=5'."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of p521/src/curves/secp521r1.h lines 62-64 at commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "At i = 4 in p521_scalar_set_b66_wide, hi <= 127 times nc[4] = 5 gives p_hi = 0 and carry <= 1 into limb 5 (final w[8] <= 512)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of p521/src/scalar_impl.h lines 176-207 verified with exact clean-room Python limb arithmetic."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-071200"
    note: "Merged graveyard record whose summary (L6) miscounts P521_SC_NC as '5 full + nc[4]=5'."
  - type: "cites"
    target: "FND-106146"
    note: "Prior accepted finding on IMP-ext-libsecp521r1."
  - type: "cites"
    target: "FND-113440"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult."
follow_ups:
  - title: "Can p521_scalar_set_b66_wide carry out of limb 4 ever exceed 1?"
    question: "In p521/src/scalar_impl.h lines 189-202, after the i = 0..3 loop produces carry <= 87 into limb 4 and i = 4 multiplies hi <= 127 by p521_sc_nc[4] = 5, is the carry entering the i = 5..8 propagation loop strictly bounded by 1 for all 66-byte inputs?"
    why: "Tightens the limb-5 carry bound from the loose 128 estimate to the exact maximum 1."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_scalar_mul_512 reuse the 5-limb P521_SC_NC reduction table?"
    question: "In p521/src/scalar_impl.h, how does scalar multiplication reduce products above bit 521 using P521_SC_NC (4 full 64-bit limbs plus nc[4] = 5), and do its intermediate carry bounds rely on nc[4] = 5 being 3 bits wide?"
    why: "Checks whether other consumers of P521_SC_NC depend on the exact 4-full-plus-3-bit limb layout."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 6 of a merged null-result note on `libsecp521r1` describes the scalar complement constant `P521_SC_NC` as having `5 full + nc[4]=5 (259b)` limbs, and derives a limb-5 carry bound of 128 (`w8 <= 511+128`).

## The issue

This discrepancy concerns a merged review note about the `libsecp521r1` C implementation, not a flaw in the SHRINCS scheme itself. Describing `P521_SC_NC` as five full 64-bit limbs plus `nc[4] = 5` is off by one limb: five full limbs plus a sixth limb would be 6 limbs (323 bits), whereas `p521/src/curves/secp521r1.h` lines 63-64 define `P521_SC_NC_WORDS` as 5 total limbs — four full 64-bit limbs `nc[0..3]` plus `nc[4] = 5` (259 bits). Consequently, at iteration `i = 4` of `p521_scalar_set_b66_wide`, `hi * nc[4]` is at most `127 * 5 = 635`, giving `p_hi = 0` and a carry of at most 1 (not 128) into limb 5, with `w[8]` at most 512.

## Does it matter

The C code has no overflow bug, but the wrong limb count contradicts the 259-bit width cited in the same sentence and misstates the actual carry entering the upper limbs.

## What would fix it

Correct line 6 to state `4 full + nc[4]=5 (259b)` (5 limbs total) and note that at `i = 4`, `p_hi = 0` so the carry into limb 5 is at most 1 and `w[8] <= 512`.

## Words I introduce

None.

---

## Detailed Verification

### 1. Contradicted claim in `graveyard/GRV-071200.md`

- Line 6 (`summary`): `NC limbs: 5 full + nc[4]=5 (259b). Per limb p_hi=floor(hi*nc[i]/2^64)<=127, cout<=1 so carry<=128; limbs 5..8 add carry only (w8<=511+128 no overflow); final carry 0.`
- Lines 30-31 (`where_it_broke`): `carry always <=128 into limb5; w8 final <=511+128.`

### 2. Ground truth in pinned `libsecp521r1`

At pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. `p521/src/curves/secp521r1.h` lines 63-64:
   - `P521_SC_NC_WORDS` is `5`.
   - `P521_SC_NC` contains 5 `uint64_t` limbs: four full 64-bit limbs `nc[0..3]` (`0x449048e16ec79bf7`, `0xc44a36477663b851`, `0x8033feb708f65a2f`, `0xae79787c40d06994`) plus `nc[4] = 0x5` (3 bits). Total bit length is `4 * 64 + 3 = 259` bits (whereas 5 full 64-bit limbs plus `nc[4] = 5` would be 6 limbs = 323 bits).
2. `p521/src/scalar_impl.h` lines 189-201 (`p521_scalar_set_b66_wide`):
   - The multiply-accumulate loop runs `i = 0..4` (`i < 5`).
   - Clean-room exact worst-case trace (`bin = 0xff * 66`, `w[0..7] = 2^64 - 1`, `w[8] = 511`, `hi = 127`):
     - `i = 0`: `p_hi = 34`, `cout = 1`, `carry = 35`
     - `i = 1`: `p_hi = 97`, `cout = 1`, `carry = 98`
     - `i = 2`: `p_hi = 63`, `cout = 1`, `carry = 64`
     - `i = 3`: `p_hi = 86`, `cout = 1`, `carry = 87`
     - `i = 4`: `hi * nc[4] = 127 * 5 = 635`, so `p_hi = 0`, `cout = 1`, `carry = 1` entering limb 5
     - `i = 5..8`: propagates `carry = 1` through `w[5..7]`, giving `w[8] = 511 + 1 = 512` (`0x200`) and final `carry = 0`.
