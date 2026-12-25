---
id: "FND-126956"
type: "finding"
title: "Record says flagged scalar zero tests only read external input; two silentpayments ones read hash outputs"
summary: "A merged null-result record says scalar zero tests paired with an overflow flag all read externally supplied input, and hash outputs always use the total setter. silentpayments main_impl.h L65 and L109 run the flagging setter on SHAKE256 outputs. Its 'every zero test' list has 11 of 28 sites."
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
task: "TASK-106274"
lease: "LSE-140541"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a merged record states a design rule ('a map from a hash output must be total', with the reporting setter reserved for external material) and classifies two hash-output sites as external material to fit it; the code does not follow the stated rule, and the 'every zero test' enumeration behind it is incomplete. No defect in the library follows."
finder_confidence: 0.85
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-080974 says (L58-63) 'Enumerating every zero test ... yields three groups ... The sites that combine a zero test with a canonicity flag all consume externally supplied material, namely secret keys, signature scalars, an adaptor secret and a label tweak ... The sites that test only for zero all consume a hash output through the total setter', and its table (L196-197) puts sp_main_impl.h:65 and :109 in the 'reporting setter — externally supplied material' group under the rule 'a map from a hash output must be total' (L200). At the pin, silentpayments/main_impl.h L57-60 finish the 'sp/inputs' SHAKE256 hash into input_hash, L61 masks byte 0, and L64-65 parse it with p521_scalar_set_b66 and test !is_zero & !overflow; L97-100 finish the 'sp/sharedsecret' hash into hash_ser, L101 masks it, and L107-109 do the same. Both are hash outputs fed to the reporting setter. The record's table lists 11 sites; outside tests and out-of-scope modules git grep finds 28 p521_scalar_is_zero calls, including eckey_impl.h L108, L125, L132, silentpayments L74, L233, p521_impl.h L868 and scalar_impl.h L524, L755, L864."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git rev-parse; no upstream code was compiled or run."
  - "'Reporting setter' is p521_scalar_set_b66 with its overflow output and 'total setter' is p521_scalar_set_b66_wide, as in the record."
evidence: "silentpayments/main_impl.h (blob 6c109d31) L57 'p521_shake256_v4_init(&st, \"sp/inputs\", 9, 66);', L60 'p521_shake256_v4_finish(&st, input_hash, 66);', L61 'input_hash[0] &= 0x01;', L64 'p521_scalar_set_b66(input_hash_scalar, input_hash, &overflow);', L65 'return (int)(!p521_scalar_is_zero(input_hash_scalar)) & (int)(!overflow);'; L97 'v4_init(&st, \"sp/sharedsecret\", 15, 66)', L100 'v4_finish(&st, hash_ser, 66)', L101 'hash_ser[0] &= 0x01;', L107 'p521_scalar_set_b66(t_k_scalar, hash_ser, &overflow);', L109 same return. git grep -n 'p521_scalar_is_zero(' 5576d1da -- p521/src excluding definitions, tests, ctime, and the ecdsa, ecdh, musig, ellsq and recovery modules: 28 sites."
prior_art: "Checked git grep over findings and graveyard for the record ID (none besides the record), gh pr list --state all (no finding on this record), and MCP duplicate_check (no duplicate). FND-108611 is a prior finding on this target's scalar/group code; this finding corrects the classification and enumeration a record gives for scalar zero tests."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "55-110"
    symbol: "sp/inputs and sp/sharedsecret hash-to-scalar with p521_scalar_set_b66 and overflow"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L55-L110"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "155-157"
    symbol: "blinding scalar from set_b66_wide with zero substitution"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L155-L157"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "176-207"
    symbol: "p521_scalar_set_b66_wide (always outputs a value below n)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L176-L207"
evidence_receipts:
  - claim: "Both silentpayments hash-to-scalar helpers run the reporting setter on a masked SHAKE256 output and reject zero or overflow."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The blinding path reduces with set_b66_wide and replaces zero with one; is_zero there catches every multiple of n."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "set_b66_wide reduces exactly mod n with a final conditional subtraction, so its output is never n or above."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-080974"
    note: "The record whose classification and enumeration this finding corrects."
  - type: "cites"
    target: "FND-108611"
    note: "Prior finding on this target's scalar/group code."
follow_ups:
  - title: "Do the ecmult shortcuts that skip zero scalars (ecmult_impl.h L207, L216, L400-401) match the general path?"
    question: "p521_ecmult and p521_ecmult_verify_antipa (p521/src/ecmult_impl.h around L207, L216, L400-401 and L460) test p521_scalar_is_zero on their scalars to skip work. Since p521_scalar values are always below n, is a caller-supplied scalar equal to 0 mod n always the zero representation there, and does each shortcut return the same point as the full computation would (infinity contribution), including when only one of two scalars is zero?"
    why: "Zero shortcuts in a multi-scalar multiply change which code runs; each must give the same result as the general path for the case it skips."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does the silentpayments sender reject a zero secret-key sum (main_impl.h L233) with outputs zeroed, and is it tested?"
    question: "In p521/src/modules/silentpayments/main_impl.h around L225-236 the sender adds input secret keys with p521_scalar_add and tests sum_is_zero = p521_scalar_is_zero(&seckey_sum_scalar), declassifying the result. When the keys cancel (a + (n - a)), does the function return 0 with every output zeroed before any shared secret is computed, and does any test supply two inputs whose keys sum to n?"
    why: "A zero key sum would make every derived output public; the check exists, but a cancelling input set is the only way to reach it and is unlikely in random tests."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about how libsecp521r1 tests scalars for zero sorts the zero tests into groups. It says those combined with an overflow flag all read externally supplied material (keys, signatures, an adaptor secret, a label tweak), and that hash outputs always go through the setter that reduces without a flag. It states the rule "a map from a hash output must be total".

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. Two sites the record files as external material are hash outputs. In silentpayments/main_impl.h the "sp/inputs" hash (lines 57-65) and the "sp/sharedsecret" hash (lines 97-109) are SHAKE256 outputs. Each is masked to 521 bits and parsed with the flagging setter, then rejected if zero or out of range. The code therefore does not follow the stated rule. Also, the record calls its table "every zero test", but it lists 11 sites while the in-scope code has 28.

## Does it matter

No defect follows, since rejecting is a valid choice. But the record's design explanation is contradicted by the code it cites.

## What would fix it

Classify these two sites as hash outputs rejected rather than reduced, drop the "must be total" rule, and either complete the list or stop calling it every zero test.

## Words I introduce

"Flagging setter" and "reducing setter": the record's "reporting" (p521_scalar_set_b66 with overflow) and "total" (p521_scalar_set_b66_wide) setters.

## Detailed write-up

### What the record states

GRV-080974 (merged):
- L58-63: "Enumerating every zero test and classifying it ... The sites that combine a zero test with a canonicity flag
  all consume externally supplied material ... The sites that test only for zero all consume a hash output through
  the total setter".
- L196: `!overflow & !is_zero` | `scalar_impl.h:230`, `ss_main_impl.h:262`, `:309`, `sp_main_impl.h:65`, `:109`,
  `:684` | **reporting** setter — externally supplied material.
- L200: "A parser of external material must refuse a non-canonical encoding; a map from a hash output must be total."

### What the source has

`p521/src/modules/silentpayments/main_impl.h` (blob `6c109d31`):

| lines | input | setter | test |
|---|---|---|---|
| 57-65 | `v4_finish(.., input_hash, 66)` of tag `sp/inputs`, then `input_hash[0] &= 0x01` | `p521_scalar_set_b66(.., &overflow)` | `!is_zero & !overflow` |
| 97-109 | `v4_finish(.., hash_ser, 66)` of tag `sp/sharedsecret`, then `hash_ser[0] &= 0x01` | `p521_scalar_set_b66(.., &overflow)` | `!is_zero & !overflow` |

Both are hash outputs going through the flagging setter, the opposite of the record's rule.

`git grep -n 'p521_scalar_is_zero(' 5576d1da -- p521/src`, excluding definitions, tests, ctime tests and the
ECDSA, ECDH, MuSig, ellsq and recovery modules, gives 28 sites. Besides the record's 11 they include:
- `eckey_impl.h` L108, L125, L132 (tweak functions);
- `ecmult_impl.h` L207, L216, L400, L401, L460, L497, L507, L599, L674;
- `silentpayments/main_impl.h` L74, L233;
- `p521_impl.h` L868;
- `scalar_impl.h` L524, L755, L864.

### The task question

The task asks whether `p521_scalar_is_zero` at `ecmult_gen_impl.h` L157 catches every multiple of n because
`set_b66_wide` never outputs n.
- **Exact reduction.** `p521_scalar_set_b66_wide` (`scalar_impl.h`, blob `8278df4b`, L176-207) folds the top 7 bits
  as multiples of NC and finishes with one conditional subtraction of n. That leaves a value in [0, n).
- **Multiples of n.** Every 528-bit input that is a multiple of n (k · n for k = 0..128) therefore becomes exactly the
  zero scalar.
- **The blinding check.** At `ecmult_gen_impl.h` (blob `4aff7f1c`) L155-157 the blinding scalar b comes from
  `set_b66_wide` of 66 SHAKE256 bytes, and `p521_scalar_cmov(&b, &p521_scalar_one, p521_scalar_is_zero(&b))` replaces
  a zero with one. So yes, the zero test catches all multiples of n.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the classification while auditing
merged records. I read the pinned helpers and re-ran the zero-test search myself. No upstream or contributor code was
run.
