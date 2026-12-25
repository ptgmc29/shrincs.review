---
id: "FND-125829"
type: "finding"
title: "Record puts the chance of a zero generator blinding offset at 2/2^528; the 66-byte reduction makes it 2^-521"
summary: "A merged null-result record says scalar_offset = diff - b is zero with probability 2/2^528 per re-blind, since b == diff only for the 528-bit inputs diff and diff + n. p521_scalar_set_b66_wide reduces the whole 528-bit input mod n, so 128 inputs give b == diff: probability 128/2^528 = 2^-521."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-090061"
lease: "LSE-139406"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly mislead a reader. The record states a reachability probability 64 times too small and supports it with a wrong preimage count for the library's wide scalar reduction. Its conclusion (a zero offset is handled correctly) is unaffected; the event remains negligible."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-083794 says in where_it_broke (3) that scalar_offset = diff - b (ecmult_gen_impl.h L162-164) is zero exactly when b == diff, 'that is probability 2/2^528 per re-blind', and in its body 'b == diff iff the 528-bit string is diff or diff + n'. At 5576d1da b comes from p521_scalar_set_b66_wide (scalar_impl.h L176-207), which folds the top 7 bits hi (L184-185) as hi * 2^521 = hi * NC and subtracts n once, so b = X mod n for the full 528-bit X. With n from P521_SC_N and diff = (2^528 - 1)/2 mod n, exactly 128 values X < 2^528 satisfy X = diff mod n, so the probability is 128/2^528 = 2^-521."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "As in the record, the 66 squeezed bytes are modelled as uniform and the default comb (COMB_BITS = 528) is used."
evidence: "ecmult_gen_impl.h (blob 4aff7f1c): L155-156 memcpy(nonce, blind_out + 66, 66); p521_scalar_set_b66_wide(&b, nonce); L157 b := 1 if b == 0; L162-164 scalar_offset = diff + (-b). scalar_impl.h (blob 8278df4b) L183-185: w[8] = bin[0] << 8 | bin[1]; hi = w[8] >> 9 (top 7 bits, 0..127); w[8] &= 0x1ff; L187-201 add hi * NC; L203-204 one conditional subtract of n. python3 -I with n built from P521_SC_N (curves/secp521r1.h L62, 521 bits): diff = (2^528 - 1) * 2^-1 mod n ends ...832fc4 (as the record states); count of X in [0, 2^528) with X = diff mod n is (2^528 - 1 - diff) // n + 1 = 128; log2(128/2^528) = -521.0."
prior_art: "Checked git grep over findings and graveyard for GRV-083794 (no other record cites it), gh pr list --state all for the record ID, and MCP duplicate_check (no duplicate). GRV-074707 shows scalar_offset = diff - b cancels in p521_ecmult_gen; GRV-082415 shows p521_scalar_set_b66 writes X mod n for every 66-byte X, including X >= 2n, via set_b66_wide; GRV-075486 maps the gen_blind squeeze split. None states the zero-offset probability; this finding corrects GRV-083794's figure."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "139-164"
    symbol: "p521_ecmult_gen_blind: squeeze, Z and b reductions, scalar_offset = diff - b"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L139-L164"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "176-207"
    symbol: "p521_scalar_set_b66_wide (full 528-bit reduction mod n)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L176-L207"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "62"
    symbol: "P521_SC_N"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L62-L62"
evidence_receipts:
  - claim: "p521_scalar_set_b66_wide returns X mod n for the whole 528-bit input X, so each residue has 128 or 129 preimages."
    pin_index: 1
    method: "source"
    result: "contradicts"
    limitations: "Static reading of the pinned blob."
  - claim: "Exactly 128 of the 2^528 inputs give b == diff."
    pin_index: 2
    method: "derivation"
    result: "contradicts"
    limitations: "python3 -I with n from P521_SC_N and diff = (2^528 - 1)/2 mod n; uniform squeeze output assumed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-083794"
    note: "The record whose zero-offset probability this finding corrects."
  - type: "cites"
    target: "GRV-074707"
    note: "Prior null result: scalar_offset = diff - b cancels in p521_ecmult_gen at COMB_BITS = 528."
  - type: "cites"
    target: "GRV-082415"
    note: "Prior null result: the wide reduction writes X mod n for every 66-byte X."
  - type: "cites"
    target: "GRV-075486"
    note: "Prior null result on how the gen_blind squeeze splits into the Z blind and the scalar blind."
follow_ups:
  - title: "Does any test check that two equal scalar blinds give a zero offset and still produce correct generator multiples?"
    question: "p521_ecmult_gen_blind (p521/src/ecmult_gen_impl.h L139-164) sets scalar_offset = diff - b, which is zero when the scalar blind b equals the comb constant diff = (2^528 - 1)/2 mod n. Reaching that through SHAKE output is infeasible, but a test can install the state directly. Does any pinned test set scalar_offset to 0 (with ge_offset = diff * G) and check that p521_ecmult_gen still returns gn * G for 0, 1, n - 1 and random gn, in a VERIFY build?"
    why: "The zero-offset state is handled by the same comb code as every other state, but it is never produced naturally, so only a constructed test pins that it stays correct after a change to the comb or the offset arithmetic."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does anything rely on the projective blind Z, reduced mod p from 528 bits, being more uniform than 128-129 preimages?"
    question: "p521_ecmult_gen_blind takes the projective blind f from the first 66 squeezed bytes with p521_fe_set_bytes_mod (p521/src/ecmult_gen_impl.h L150), which reduces a 528-bit value modulo p = 2^521 - 1; since 2^528 = 128p + 128, each residue has 128 or 129 preimages, and zero is replaced by 1 (L151). Does any comment, document or record at the pin assume f is exactly uniform on the nonzero residues, and does the gej rescale that uses it (p521_gej_impl_rescale) need more than this near-uniformity?"
    why: "The scalar blind and the projective blind are both reduced from 528 bits with a small, bounded bias. Stating which property each blind needs keeps later records from overstating or understating it, as happened for the zero-offset probability."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record checks how libsecp521r1's generator blinding behaves if its scalar offset ever becomes zero. That happens when the new scalar blind equals a fixed comb constant. The record says the chance is 2 in 2^528 per re-blind, because only two 528-bit inputs map to that constant.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The scalar blind is made from 66 squeezed bytes (528 bits) by a reduction that keeps all 528 bits modulo the group order (scalar_impl.h, lines 176-207). About 2^7 = 128 different 528-bit inputs therefore map to each value. Exactly 128 map to the comb constant, so the chance is 128 in 2^528, which is 2^-521, 64 times the record's figure.

## Does it matter

The record's conclusion stands: the zero offset is handled correctly and the event is negligible either way. But the stated probability and its reasoning about the reduction are wrong.

## What would fix it

State the probability as 128/2^528 = 2^-521, because the reduction maps 128 inputs to each value.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083794, `where_it_broke` (3): "scalar_offset = diff - b (mod n) (L162-164) is zero exactly when b == diff, with b
the SHAKE output bytes 66..131 reduced by p521_scalar_set_b66_wide (L176-207) and forced nonzero at L157; that is
probability 2/2^528 per re-blind". Body: "`P[scalar_offset == 0] = 2/2^528` per re-blind (`b == diff` iff the 528-bit
string is `diff` or `diff + n`)."

### What the source has

`p521/src/scalar_impl.h` (blob `8278df4b`), `p521_scalar_set_b66_wide` (L176-207):

    w[8] = ((uint64_t)bin[0] << 8) | (uint64_t)bin[1];
    hi = w[8] >> 9; /* top 7 bits in [0, 127] */        /* L184 */
    w[8] &= 0x1ffULL;                                   /* L185 */
    /* Fold hi * 2^521 == hi * NC (mod n). ... */      /* L187-201 */
    ge = p521_sc_gte_n(w);
    p521_sc_csub_n(r->d, w, ge);                        /* L203-204 */

The comment at L187-188 notes `w + hi * NC < 2n`, so the single subtraction finishes the reduction: `b` is X mod n for
the whole 528-bit X. The record cites the same bound but then counts only the inputs `diff` and `diff + n`, as if X
were below 2n. Every value of `hi` from 0 to 127 contributes.

With `python3 -I`, n built from `P521_SC_N` (`curves/secp521r1.h` L62, 521 bits), and `diff = (2^528 - 1) * 2^-1 mod n`
(the record's value, ending `...832fc4`):

    count = (2^528 - 1 - diff) // n + 1 = 128
    log2(128 / 2^528) = -521.0

The forced-nonzero `cmov` at L157 does not change this, because `diff` is not zero.

### The task question

The task asks whether the `p521/gen_blind/1` squeeze is split into two 66-byte blocks, reduced mod p for Z by
`fe_set_bytes_mod` and mod n for the scalar blind by `scalar_set_b66_wide`. It is (`ecmult_gen_impl.h`, blob
`4aff7f1c`):

- **Squeeze.** L140-146: SHAKE256 over the 16-byte tag `p521/gen_blind/1`, the 66-byte previous `scalar_offset`
  and `seed32`, squeezed to `blind_out[132]`.
- **Z.** L150-152: `p521_fe_set_bytes_mod(&f, blind_out)` on bytes 0..65 (mod p), replaced by 1 if zero (L151), stored
  as `proj_blind`.
- **Scalar blind.** L155-157: bytes 66..131 copied to `nonce`, `p521_scalar_set_b66_wide(&b, nonce)` (mod n), replaced
  by 1 if zero.
- **Offset.** L160-164: `ge_offset = b * G` and `scalar_offset = diff - b`.
- **Bias.** Both reductions take 528 bits to a 521-bit modulus, so each residue has 128 or 129 preimages (for p,
  2^528 = 128p + 128). That near-uniformity is what makes the zero-offset probability 2^-521 rather than 2^-527.
  GRV-075486 and GRV-082415 cover the split and the reduction.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the probability while auditing
merged records. I read the reduction and the blinding function in the pinned blobs and redid the count with
python3 -I myself. No upstream or contributor code was compiled or run.
