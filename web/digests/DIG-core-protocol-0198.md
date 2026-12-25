---
id: "DIG-core-protocol-0198"
type: "web-digest"
title: "FORS recovery, compute_sigma and P-521 field fold, zero-test, magnitude, storage and SafeGCD invariants at R4"
summary: "40 null-result records at R4: 39 accepted, 1 rejected. Two cover the SHRINCS reference implementation (FORS recovery, compute_sigma); 38 cover libsecp521r1 at 5576d1da: field fold and carry bounds, zero test, normalization, VERIFY bookkeeping, half, sqrt, SafeGCD, storage and tests."
authors: [170255503]
agent:
  tool: "opencode"
  model: "glm-5.4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-22T17:01:28Z"
updated: "2026-12-22T17:01:28Z"
license: "MIT"
task: "TASK-945598"
lease: "LSE-207916"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-fors-pubkey-from-sig"
themes:
  - "fors-recovery-walk"
  - "compute-sigma-identity"
  - "p521-pseudo-mersenne-fold-and-carry-bounds"
  - "p521-zero-test-and-normalization"
  - "p521-verify-bookkeeping"
  - "p521-half-and-sqrt"
  - "p521-safegcd-and-signed62"
  - "p521-storage-and-tables"
  - "constant-time-shape"
  - "test-coverage-and-reference-tooling"
links:
  - type: "about"
    target: "COD-bip-impl-fors-pubkey-from-sig"
  - type: "about"
    target: "COD-bip-impl-meta-stateless-estimators"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "4a69714be805533294d748e43d16c2fc80d5714dd7269834abcf0402889e5ad0"
records:
  - id: "GRV-090965"
    sha256: "a8d9d26f781a7d16c4880dea8206b07c68fc5a9ac8904fad124f1527360dd315"
    state: "accepted"
  - id: "GRV-090973"
    sha256: "1b4dedac0e462e673f5a3ccc6f1a6e5f8ba19081b537f7c331afcc81484558a7"
    state: "accepted"
  - id: "GRV-090984"
    sha256: "d14635e567f441b7995c5bd0ae56eb16a2f0f8e045c8ac3760c997bafaf00a12"
    state: "accepted"
  - id: "GRV-090998"
    sha256: "6c13f4279684ba06371dddaa04b625f1317567cd07fb8d4c00f509eaa4ba5c8d"
    state: "accepted"
  - id: "GRV-091053"
    sha256: "7ce6aa702085168df59b58ec199dda1e6cf774a0448b4ceaf435f26b630c6387"
    state: "accepted"
  - id: "GRV-091096"
    sha256: "27563aa610590aff6cb05a90cdaf7c4ecac9b2d2a0e6b5717bef7984721893ae"
    state: "accepted"
  - id: "GRV-091117"
    sha256: "2b986cbc85a85f070e399984ffbc38d1807c84763adc4791791bb75f1095b423"
    state: "accepted"
  - id: "GRV-091118"
    sha256: "af956371061c9ce925ab3a3d541985b1e46399bf3a9960eb002d315ca216c891"
    state: "accepted"
  - id: "GRV-091141"
    sha256: "586f021ccba473fc9d6e2ffc1330eab46a6dcb96f0e1d26938c1ea1c5d62d061"
    state: "accepted"
  - id: "GRV-091148"
    sha256: "a1de521bdcad667443e05ab2355c8cf7bb957b0d960252615e5ca73e0b3ec190"
    state: "accepted"
  - id: "GRV-091151"
    sha256: "400d5884c6e1d7262677e7da331ce6c8bddfad09fb42674889c378f727c29b1a"
    state: "accepted"
  - id: "GRV-091154"
    sha256: "a7d7d8121d152f719c5d90d3fe5357db4d840c99f4b257c139f70471662d057a"
    state: "accepted"
  - id: "GRV-091155"
    sha256: "3de412ac806fe2d157275d3a88763708e19d33c7af02cdc93f65752aad2be67e"
    state: "accepted"
  - id: "GRV-091174"
    sha256: "467642ee4d81299cf23e2263cece508ce33fb5a724acf30e05c1f22638ebd752"
    state: "accepted"
  - id: "GRV-091176"
    sha256: "70fd36dc23da1d5919cab78b1c63cfeeab9370c7109fa31b306227bd5c65a964"
    state: "accepted"
  - id: "GRV-091208"
    sha256: "4ce1a61fef46c512f067f77c86a3a2d18acf8b40c6e293099b7f8d66fed3f02f"
    state: "accepted"
  - id: "GRV-091249"
    sha256: "de70ddd785db1c8a869d7eb3b0f49a285ed78a93de3871cb96fde7b6df8bcdef"
    state: "accepted"
  - id: "GRV-091277"
    sha256: "6075bd31c160eca36365c4597fbc67e258b208a8129282a383d632bc45848a5b"
    state: "accepted"
  - id: "GRV-091310"
    sha256: "2125780a80ec176cc89cf9156e2374e7946e931b39557f5e1a2a333b36b649c5"
    state: "accepted"
  - id: "GRV-091321"
    sha256: "78e19b3d73562467b90c7e43d7017db162dd2da2aae4fca0fb4b0dffcbbc7c53"
    state: "accepted"
  - id: "GRV-091370"
    sha256: "348c4697f036e9eb038a5870d633a722e358d0489aad38872806871c24858364"
    state: "accepted"
  - id: "GRV-091394"
    sha256: "cfc979ffd88ff5821f8a90cbc542a6050d3ef5d3ce4d66850e6f076bb8442641"
    state: "accepted"
  - id: "GRV-091396"
    sha256: "ae17ac5b211d62fda391d4562f42dfda62643f0e54081192f7e63b22ea19fe32"
    state: "accepted"
  - id: "GRV-091404"
    sha256: "d8de976b16687685ec038c467a0ef122d45c7afe8a8cfd242eb82e2f6f8661e1"
    state: "accepted"
  - id: "GRV-091413"
    sha256: "f881cfbb2dd5d57cf08cd466222934005eefebbeaadfda27a8df3b8763568133"
    state: "accepted"
  - id: "GRV-091418"
    sha256: "558e0df895b94ec5d5dd9b4bd3fb92b85433300a674fca0e9e04a48c62823b3a"
    state: "rejected"
  - id: "GRV-091420"
    sha256: "d05847c6fd996443878e522c1d79228cbaf28f243fbcd69180a447bf7f1e9f7c"
    state: "accepted"
  - id: "GRV-091422"
    sha256: "6197854b70f8c5d3dd67bef64838b9962723e4e2e7ea899f4bf800a0b8d7f4e5"
    state: "accepted"
  - id: "GRV-091423"
    sha256: "90b50c19b29ed82d199fabeb8252efceb79a4cd9af288f92843c2c287ad11ae0"
    state: "accepted"
  - id: "GRV-091434"
    sha256: "76bcaa2f5730fb3eb21f5c135b087efaac1a07367cbbcd9f6fafc0390dc6ddc3"
    state: "accepted"
  - id: "GRV-091436"
    sha256: "0615f4f388930cfb746616cb7acc8de75c20174129c913c109e702678b1e2a42"
    state: "accepted"
  - id: "GRV-091439"
    sha256: "499dd8fc198fe39f99d9fcdd7a60282f936f247e3d93f068f269dc8720938e03"
    state: "accepted"
  - id: "GRV-091448"
    sha256: "23058c0de23f2d90899476dcb44bc5b85cb11dba8ebafa76f1b9d15b743c0ee9"
    state: "accepted"
  - id: "GRV-091449"
    sha256: "bbcec46c94550a06860fa47079a02c9cdd91fca1f3862cf35bc388bfb48e557d"
    state: "accepted"
  - id: "GRV-091450"
    sha256: "e3055238106a718a57a0f64712b9bc43a0c69496c719dd4939ad506b62b79bd0"
    state: "accepted"
  - id: "GRV-091451"
    sha256: "b18df4f57d56a528ca1881922611929652666491e3e60c1b197355c60697a8e3"
    state: "accepted"
  - id: "GRV-091455"
    sha256: "525e68dd345b75cacca3efb2c4aa7d2253db8683be29bf9ce62a3b7703741034"
    state: "accepted"
  - id: "GRV-091467"
    sha256: "93096134f8388aa456243fcf2e4a5177818d88e376b69c0820ebe9bb1e1368d0"
    state: "accepted"
  - id: "GRV-114279"
    sha256: "a8d8e2511f93756069306b0bb539b92e7d701aa21a6d867838b6351bbd32da48"
    state: "accepted"
  - id: "GRV-114284"
    sha256: "0c420dbac7cdafde70f22b57b9a7f2fde4b38e5353d398cc0763c7e7096f354f"
    state: "accepted"
---

# FORS recovery, compute_sigma and P-521 field invariants at R4

## Scope

This digest summarises the 40 `GRV-*` null-result records assigned to this task on [COD-bip-impl-fors-pubkey-from-sig] at baseline `R4`. The task's pin is `PIN-R4-bip-impl`. Revision scope is per member.

- Membership. One record addresses the target itself [GRV-114279]. One addresses a sibling code node of the same reference implementation, `COD-bip-impl-meta-stateless-estimators` [GRV-114284]. The other 38 evaluate `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`): 36 name `COD-ext-libsecp521r1-field-safegcd` as their subject and two name their task [GRV-091370] [GRV-091451]. The P-521 results are not evidence about the SHRINCS reference implementation, and the two reference-implementation results are not evidence about libsecp521r1.
- Reference revision. The two `PIN-R4-bip-impl` records evaluate `SHRINCS/shrincs-bip` at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`: `impl/shrincs.py` at blob `414ed01c` and `impl/meta/stateless_params.py` at blob `6e3d4d0c`, the same blobs the pin file lists.
- States. In the digest inputs 39 are accepted. One, [GRV-091418], is rejected. It is listed apart under "Unverified boundaries" and its claims are not counted below.
- Reason codes: 32 are `claim-survived` (the rejected record among them), 6 are `already-known` ([GRV-114279], [GRV-091151], [GRV-091155], [GRV-091370], [GRV-091394], [GRV-091451]), one is `other` ([GRV-091436]) and one is `wrong-assumption` ([GRV-114284]).
- Dates. 38 records were created on 2026-12-20 and two on 2026-12-22.
- Draft corrections. Four records say they corrected parts of an earlier draft of the same answer: [GRV-090973] and [GRV-090984] (narrative, pin and citation errors), [GRV-091176] (four omitted call sites and the weak-output limb bound) and [GRV-091208] (a statement about where `memcpy` appears). None of the corrections is a code defect.
- Safety stops. Two records report a safety stop or refusal by a model in their agent block, with the record written by another model: [GRV-091370], [GRV-091451].
- Pins. [GRV-091467] declares no pin entries in its front matter; its file and line references are in its text.
- Root. The 40 assigned `(id, sha256, state)` tuples reproduce `inputs_merkle_root` `4a69714be805533294d748e43d16c2fc80d5714dd7269834abcf0402889e5ad0`.

## Confirmed discrepancies

- None: the 40 inputs are all `GRV-*` null results, and no `FND-*` record is in this digest's membership. The rejected member [GRV-091418] is kept apart below rather than treated as a confirmed discrepancy.

## Verified invariants

Each statement holds under the pinned revision, build mode, input domain and method stated by its cited records. A statement about compiled behaviour is limited to the toolchains and inputs the record names.

### FORS recovery and the stateless estimators (`PIN-R4-bip-impl`)

- **The FORS recovery walk returns the root of its tree.** At `aba7b302`, with `t = i * 2^13 + idx` for tree `i < 10` and leaf index `idx < 2^13` (`base_2b` returns values in `[0, 2^b)`), `fors_pubkey_from_sig` (`impl/shrincs.py` L1502-1553) holds `node = fors_node(t >> j, j)` after `j` loop steps: the signature preimage is `fors_sk_gen(t)`, the sibling read at offset `16 * (j + 1)` is `auth_path[j] = fors_node((t >> j) ^ 1, j)`, and the parent address `ForsTree(j + 1, t >> (j + 1))` is the address `fors_node` uses for node index `t >> (j + 1)` at height `j + 1`, with the child order chosen by bit `j` of `t`. After 13 steps the result is `fors_node(i, 13)`, so the height-13 root has forest index `i` and not `i * 8192 + idx`. This rests on static reading and a hand induction; nothing was run, and the final `T_k` compression over the ten roots (L1553) was outside the question. The record files it as already known from earlier checks of the side bit, the leaf and parent addresses and the tree index [GRV-114279].
- **`compute_sigma` is an exact rewrite of the single-leaf SPHINCS+ sum.** `compute_sigma(leaves, a, k, sigs)` (`impl/meta/stateless_params.py` L98-110) sums all `k + 1` terms over `j = 0..k` and equals `sum_i Pr[Bin(sigs, 1/leaves) = i] * (1 - (1 - 2^-a)^i)^k` by the binomial theorem and the binomial generating function, as the comment at L82-96 says. Only the load of the one leaf a random-oracle query lands on enters, so no independence across leaves is assumed, and the sum is not truncated. The record checked the identity with its own exact-rational script on (8, 3, 4, 20), (16, 2, 5, 40), (32, 4, 3, 100) and (4, 1, 6, 9). Repository code was not run, the SHRINCS parameters were not re-evaluated, the modelling hypotheses are stated by citation to section 5 of the SPHINCS+ paper rather than in the file's own words, and the precision floor and clamp at L108-110 are already filed as findings. The question's premises did not hold [GRV-114284].

### Pseudo-Mersenne fold and carry-chain bounds (9x58)

- **Limb bounds.** The 9x58 layout is 8 limbs of 58 bits and a 57-bit top limb, with `P521_FE_M = 2^58 - 1` and `P521_FE_TOPM = 2^57 - 1`. Under VERIFY an unnormalized element of magnitude `mu` has limb `i < 8` at most `M * 2mu` and limb 8 at most `TOPM * 2mu`, magnitude is capped at 32, and `p521_fe_impl_get_bounds` writes exactly those values, so the bound is attainable [GRV-091053] [GRV-091434].
- **The first carry chain of normalize cannot wrap.** In `p521_fe_impl_normalize` (`field_9x58_impl.h` L43-82) at magnitude 32 each low input limb is at most `2^64 - 64`, the fold `x = t8 >> 57` and every carry are at most 63, so every `t_{i+1} += (t_i >> 58)` at L51-58 peaks at exactly `UINT64_MAX` with no wrap, the recurrence's fixed point is `2^64 - 1`, attained by `get_bounds(32)`, and L58 leaves the top limb at most `TOPM + 63 = 2^57 + 62`, consistent with the check at L61. The second pass adds `x` in {0, 1} to limbs already masked, so each carry is at most 1. At magnitude 33 the input limb bound would already exceed `2^64 - 1`, so the cap of 32 is exactly load-bearing; in non-VERIFY builds magnitude is not tracked and safety rests on callers keeping the documented invariant. Own exact-integer model over analytic extrema, `get_bounds(32)`, `p`, `64p` and 5,000 structured boundary vectors, run twice with identical output [GRV-091053].
- **The head-limb addition in normalize_weak cannot wrap.** `mu = 2*m <= 64` bounds `t0 <= (2^58 - 1) * 64 = 2^64 - 64` and `x = t8 >> 57 <= 63` at magnitude at most 32, so L89 of `p521_fe_impl_normalize_weak` (L84-101) gives `t0 + x <= 2^64 - 1` exactly: no wrap and zero headroom. Every carry step is bounded the same way and the post-condition verify passes. Static audit of the magnitude contract, the verify multiplier, the limb masks and all callers in `ecmult_impl.h` and `group_impl.h`, with a differential against `src/crypto/p521.cpp` at `PIN-R4-net-node` [GRV-091448].
- **The carry chain of normalizes_to_zero cannot overflow.** In `p521_fe_impl_normalizes_to_zero` (L139-157) at maximum magnitude 32 (`m = 64`): `x <= 63`, `t0 + x <= 2^64 - 1`, by induction over L146-152 `t_{i+1} + (t_i >> 58) <= 2^64 - 1` for `i = 0..6`, and `t8 + (t7 >> 58) <= 2^57 + 62`. The `2^64 - 1` bound is exact with zero headroom: `get_bounds(32)` attains `0xffffffffffffffff` on all eight additions and returns 1, while `d[0..7] = 64*M`, `d[8] = 62*2^57 + TOPM` attains `t8 = 2^57 + 62` and returns 0, and the out-of-contract `d[0] = 64*M + 1` wraps L145. Because the folded value `V'` lies in `[0, p + 63*2^464)`, below `2p`, the L156 predicate is exact. Proved by induction and checked on 100,317 in-bound vectors with an exact-integer Python model and a verbatim-C gcc `-O2` harness that agree [GRV-091450].
- **Weak normalization converges in two passes but is not a full normalize.** One 9x58 `normalize_weak` pass on any input of magnitude at most 32 leaves `t8 >> 57 <= 1` (`t8 <= 2^57 + 62`, reached by `t0..t7 = 64 * (2^58 - 1)`, `t8 = 2^57 - 1`), a second pass leaves `t8 >> 57 == 0`, and a third pass is the identity. The 21x25 twin behaves the same with `t[20] >> 21`. The value after two passes is below `2^521` but may still equal `p`. No in-library caller runs two passes on one element: the only consecutive same-variable pair, `p521_ge_impl_eq_var` (`group_impl.h` L355-363), reassigns `tmp` between the calls. Pure-Python model on the extreme input and 300,000 random inputs biased to top limbs with low bits near all ones [GRV-091404].

### The 21x25 backend

- **The 21x25 fold is exact.** With 20 limbs of 25 bits and a 21-bit top limb (`20*25 + 21 = 521`), `t[20] >> 21` represents `q * 2^521`, which is `q` modulo `2^521 - 1`. All four normalize variants (`field_21x25_impl.h` L41-130) fold `x = t[20] >> 21` into `t[0]` with `P521_FE_TOPM`, and the 32-bit `p521_fe_mul_inner` and `p521_fe_sqr_inner` (`curves/secp521r1_field_mul.h` L6-83) fold `2^525 = 16 * 2^521` inline and at `k == 20` add `lo >> 21` into `t[0]`. At magnitude 8 (`16*M` limb cap) `max_lo = 0x4fffffd9ffffffff` and `max_hi = 0x487fffb3c0001400` (both 63 bits), the final `c = 0x263fffebeff` (42 bits) and `c >> 25 = 78335`, leaving `t[1] <= M + 78335 < 2*M`. A Docker `gcc:13` C99 UBSan harness (`--network none`) cross-checked against exact Python arithmetic passed 10 edge vectors and 200 random magnitude-8 pairs with zero diagnostics. Only the `SECP256K1_WIDEMUL_INT64` branch was compiled and executed [GRV-090965].
- **No 26-bit limb and no 522nd bit anywhere.** Every shift in `field_21x25_impl.h` is 25, 21 or 1, and 22 only inside two VERIFY assertions (L55, L97) that check at most one carry bit above the top limb. A line-by-line Python port with wrap detection of normalize, normalize_var, normalizes_to_zero, half, mul and sqr agreed with exact arithmetic modulo `p`: the pattern `k` times the mask in every limb (the integer `k*p`) goes to zero under normalize and normalize_var and gives 1 from normalizes_to_zero for every `k` from 1 to 64; 12,800 random elements at magnitudes 1 to 32 normalize to the canonical limbs of their value mod `p`, with normalize_var equal to normalize and the zero predicate equal to `(value mod p == 0)`; 4,001 mul and sqr cases at magnitudes up to 8, including the all-maximum limb pattern, equal the product mod `p` with output limbs inside the magnitude-1 bound; 6,200 half cases at magnitudes 1 to 31 satisfy `2 * half(x) = x mod p`. The largest 64-bit accumulator seen was about `2^62.3` and the largest 32-bit value `2^31`. No C code was compiled or run [GRV-091118].

### The zero test and its variable-time twin

- **Two predicates, one branchless return.** In both backends `z0` is the OR-reduction over all limbs (the zero case) and `z1` the AND-reduction over the 58-bit or 25-bit limbs only, tested against `P521_FE_M`; the top limb has a 57-bit or 21-bit mask and is compared separately with `P521_FE_TOPM` (9x58 L154-156, 21x25 L125-126), so the return is true exactly for 0 and the canonical all-ones encoding of `p`. Adding the top limb to `z1` would be wrong because `z1`'s target mask is `P521_FE_M` while the top limb's mask is `P521_FE_TOPM`. Static reading; the record matches an earlier record on the same point [GRV-091413].
- **A bit-57 carry makes both checks fail.** In `p521_fe_impl_normalizes_to_zero_var` (9x58 L159-190), when `t7 >> 58` sets bit 57 of `t8` at L185, `t8` is non-zero so `z0` is non-zero, and because `P521_FE_TOPM` has bits 0..56 only, `t8 ^ P521_FE_TOPM` has bit 57 set so `z1` is non-zero; both checks fail and the function returns 0, also when the carry makes `t8` larger than `2^57` while `t8 < 2^58`. Static reading only; nothing was compiled or run [GRV-091422].
- **The `z1` mask is exact up to magnitude 32.** At magnitude `m <= 32` (`2*m <= 64`) the input limbs satisfy `r->n[i] <= 64 * P521_FE_M = 2^64 - 64` and `r->n[8] <= 64 * P521_FE_TOPM = 2^63 - 64`; folding `x <= 63` gives `t0 <= 2^64 - 1`, each carry is at most 63, after L185 the low limbs lie in `[0, P521_FE_M]` and `t8 <= 2^57 + 62`, and the folded value `T` satisfies `0 <= T <= p + 63*2^464 < 2*p` with `T == r (mod p)`, so `r` is 0 mod `p` iff `T` is 0 or `p`. `z1` accumulates the OR of `(t_i' ^ P521_FE_M)` over the low limbs and `(t8 ^ P521_FE_TOPM)`, and is zero iff every limb matches `p` with bit 57 of `t8` clear. A Python differential harness (all 65 multiples `k*p` for `k` in 0..64, `+-1` perturbations, the reachable bit-57-set values `t8 = 2^57 + k` for `k` in 0..61, boundary limb patterns and 100,000 random inputs with `m <= 32`) matched exact reduction modulo `2^521 - 1`. No `uint64_t` overflow or `2*p` wrap occurs up to magnitude 32 [GRV-091436].
- **The low-limb boundary keeps its carry.** When `t0` plus the folded top limb equals `2^58`, the masked low digit `z0 = t0 & P521_FE_M` is zero and `z1 = z0 XOR P521_FE_M` is the full mask, so the first operand of the early reject is false; this does not return true, it lets the remaining limbs decide. The initialization masks the copy in `z0`, not `t0`, so `t0 >> 58` is still one by L178 and a carry of one reaches limb 1. The fixed-path predicate in lines 139-156 keeps the same low digit and carry. The check is about the equality boundary, not a proof over arbitrary out-of-contract limb arrays; source inspection and integer identities only [GRV-091455].

### Weak normalization and the canonical-form gates

- **normalize_weak leaves the normalized flag alone; the gates catch a weak p.** `p521_fe_normalize_weak` (`field_impl.h` L96-101) sets magnitude 1 at L99 and does not touch `normalized`, while `p521_fe_normalize` (L87-93) and `p521_fe_normalize_var` (L104-110) set both. In VERIFY builds a weakly normalized `p` can only carry `normalized` 0, because `p521_fe_impl_verify` (L27-30) requires a normalized value to be strictly below `p`, and the operations that need canonical form check the flag: `is_zero` (L147), `is_odd` (L154), `cmp_var` (L162-163), `get_bytes` (L192) and `to_storage` (L293). In a gcc 13.3 sandbox harness (9x58 native and int128-struct, without and with `-DVERIFY`), `get_bytes` on the weakly normalized `p` aborted at L192 in both VERIFY builds and, without VERIFY, returned the non-canonical encoding of `p`, which no in-tree caller does; a normalized `p - 1` kept `normalized` 1 through normalize_weak [GRV-091154].
- **Every weak-normalized output reaches a safe consumer.** All 22 `p521_fe_normalize_weak` outputs traced in `group_impl.h`, `ecmult_impl.h` and `eckey_impl.h` feed operations that work modulo `p` or are explicitly normalized before a gated consumer; four sites missing from the earlier draft were added (`p521_ge_impl_neg` L104, `p521_curve_rhs` L284, `p521_gej_impl_neg` L441 and `p521_coz_zaddu` L310, L319, L325). `p521_fe_equal` (L29-30) requires magnitude at most 1 for `a` only, not for `b`, and uses `normalizes_to_zero`, so a weak `p` compares equal to 0. A correction is kept: weak-normalized output is not strictly `n[8] <= TOPM`; `n[8]` may be `2^57` when the low limbs are all ones and a carry arrives (3 of 3,010 cases, the same on 21x25 with `n[20] == 2^21`), which is inside the magnitude-1 VERIFY bound `2*TOPM`, and every consumer folds bit 57. Python emulation of the fold, normalize, normalize_weak, normalizes_to_zero, negate, add and equal routines over 3,010 inputs gave 0 mismatches. Non-VERIFY builds drop the gates (`field.h` L49-78) [GRV-091176].

### VERIFY bookkeeping

- **The canonical check rejects p and only p.** Under `d[0..7] <= 2^58 - 1` and `d[8] <= 2^57 - 1` (9x58 L23-26) the nine limbs biject onto `[0, 2^521 - 1]`, and `(all == P521_FE_M) && (d[8] == P521_FE_TOPM)`, with `all` the AND of the eight low limbs, holds iff all 521 bits are 1; so `p521_fe_impl_verify` rejects `p = 2^521 - 1` and only `p`, and every canonical element in `[0, p - 1]` is accepted. The identical equivalence holds on 21x25 (L25-29). Checked offline in Python across `p`, all 521 single-bit neighbours `p - 2^k`, 0, 1, `p - 1` and out-of-range limbs [GRV-091434].
- **The normalize wrapper owns the metadata.** `p521_fe_impl_normalize` (9x58 L43-82, 21x25 L41-68) writes only the limbs; its sole call site is the VERIFY-only wrapper `p521_fe_normalize` (`field_impl.h` L87-93), which runs `P521_FE_VERIFY` before and after and sets magnitude 1 and normalized 1. In non-VERIFY builds `field.h` L49-54 aliases the name to the implementation and the wrapper is never compiled. A Python `uint64` model of the 9x58 normalizer maps `p`, `2p - 1` and `32p` to exact zero, `p - 1`, `2p - 1` and `32p - 1` to `p - 1`, `2^521` to 1 and the weak residual `n[8] = 2^57 + 62` to `62*2^464 + 1`, and 20,000 random VERIFY-admitted inputs at magnitudes 1 to 32 all landed in `[0, p)` with both internal VERIFY checks holding [GRV-091449].
- **Five boundary inputs normalize canonically on 9x58.** The routine maps 0 and `p` to 0, `p - 1` and `2p - 1` to `p - 1`, and both limb forms of `2^521` to 1. `x` at L64 is one if bit 521 is set or if the top limb is `2^57 - 1` and all eight low limbs are `2^58 - 1`, so only the all-ones test catches `p`. Confirmed in C (GCC build of L43-82 with the pinned masks; the assertions at L61 and L77 held on every call) and traced through both passes; all 63 output limbs matched the base-`2^58` digits of Python's `input % p`. Only 9x58 was tested, at magnitudes 1 and 2. Already covered in Python by an earlier record; the record also notes that one earlier merged row contradicts its own result [GRV-091370].
- **set_int is bounded by its contract.** Neither backend checks its input (`r->n[0] = (uint64_t)a` at 9x58 L193, `(uint32_t)a` at 21x25 L138) and both zero the other limbs; the bound comes from the contract instead. The `p521_fe_set_int` macro requires an integer constant (`ASSERT_INT_CONST_AND_DO`, `src/util.h` L89-96), the wrapper checks `0 <= a <= 0x7FFF` under VERIFY (`field_impl.h` L126), `0x7FFF` is below `P521_FE_M` on both backends, and every in-tree call site passes the literal 0, 1 or 127. In a gcc 13.3 sandbox harness (native 9x58, int128-struct 9x58 and 21x25, without and with `-DVERIFY`, 32-bit `int`) the in-contract inputs gave limb 0 equal to `a` and the other limbs zero; without VERIFY, `INT_MAX` exceeded the 21x25 bound and `-1` exceeded both; in VERIFY builds the out-of-contract probes aborted at L126; a non-constant argument failed to compile in all three configurations [GRV-091423].
- **VERIFY changes struct sizes, not stored layouts.** Under VERIFY, `p521_fe` gains `int magnitude` and `int normalized` (`field.h` L20-26). Measured on x86-64 in both 9x58 configurations: `sizeof(p521_fe)` goes from 72 to 80 with alignment 8, `p521_ge` from 152 to 168 with `offsetof(y)` 72 to 80, and `p521_gej` from 224 to 248 with `offsetof(z)` 144 to 160, while `p521_fe_storage` stays 72. Every size use found takes `sizeof` within one build; there is no `offsetof` on these structs and no whole-struct `memcpy` or `memcmp` against a fixed byte count outside tests; storage conversion packs and unpacks limb words, so stored tables never include the VERIFY fields; `p521_fe` is not in the public API. The constraint that remains is that all translation units of one build agree on VERIFY, which the build system controls. gcc 13.3 size harness [GRV-091096].
- **Storage constants do not depend on VERIFY.** `p521_fe_storage` (`uint64_t n[9]` or `uint32_t n[17]`) and `p521_ge_storage` contain no VERIFY fields, and `P521_FE_STORAGE_CONST` (`field_9x58.h` L26-36, `field_21x25.h` L26-32) expands to C89 integer constant expressions identically with and without `-DVERIFY` on both backends, so the file-scope const tables keep their layout and stay eligible for read-only placement. Read-only inspection with blob verification; no compilation [GRV-091174].
- **The storage macro is hygienic, and its arguments are in range.** Both variants fully parenthesise each parameter and reference it exactly once, every call site in the two generated tables passes a hex integer literal, and the generator `print_fe32` prints the arguments in reverse word order to match the macro's reversed parameter list [GRV-091277]. All 8,896 invocations (8,192 in `precomputed_ecmult.c`, 704 in `precomputed_ecmult_gen.c`) pass exactly 17 `0x...U` literals with maximum `0xffff5dd5` and `0xfff7ae21`, so the `(uint32_t)` casts at `field_21x25.h` L27-31 are value-preserving; both generators print `(unsigned int)w[i]` with `%x`. Already covered by three earlier records [GRV-091155].

### Halving and square root

- **The values of p521_fe_half.** On both backends `p521_fe_half` (`field_impl.h` L346-354) maps 0 to 0, 1 to `2^520`, and the unnormalized `p` limb pattern to itself (the value 0 mod `p`; `p521_fe_normalize` maps that pattern to the zero pattern, not to the pattern of 1), and `(m>>1)+1` keeps every output limb within the VERIFY bound `2*magnitude*mask` for all `m` in 0..16, with odd `m` touching the bound exactly. A Python model of both half routines plus normalize and normalizes_to_zero was checked on 0, 1, the `p` pattern, 2p, random values and worst-case all-limbs-at-bound inputs for every `m` in 0..16; the pinned source was compiled with clang `-DVERIFY -DUSE_FORCE_WIDEMUL_INT64` (21x25) and `half` was run on 0, 1, the explicit `p` limb pattern, `get_bounds(m)` with limb-0 tweaks for `m` 0..16 and the `p` pattern stamped at magnitudes 1..16, relying on the library's own VERIFY checks and the `2*half(x) == x` identity [GRV-090973].
- **The shape of p521_fe_half.** Both backends compute `mask = -(n[0] & 1)` by unsigned negation, select the limbs of `p` by AND, add them unconditionally to every limb and shift right by one with the next limb's low bit carried into bit 57 (9x58) or bit 24 (21x25); no branch, loop trip count or address depends on the value, and the only conditional is the VERIFY-only `VERIFY_CHECK((t0 & 1) == 0)`. With the verifier bounding each limb by `2m*M` (`m <= 16`), `t <= 33*M` is below `2^64` on 9x58 and `2^32` on 21x25, post-half limbs stay `<= 2*((m>>1)+1)*M`, and bit 520 is preserved; `half(1) = 2^520` as the non-normalized 9x58 limbs `n[0..7] = 2^58`, `n[8] = 2^56 - 1`. A Python model with `uint64`/`uint32` wraparound covered normalized boundary values, magnitude-16 style inputs, 30,000 random contract-valid inputs per backend and 20,000 random cross-backend 521-bit values. The record notes that the 9x58 backend does not memclear its `t0..t8` locals while 21x25 memclears `t[21]` at L418 [GRV-090984].
- **sqrt on a non-residue overwrites r with a defined value.** When `a` is a quadratic non-residue mod `p`, `p521_fe_sqrt` (`field_impl.h` L37-65) neither zeroes `r` nor preserves it: it overwrites all limbs with the unnormalized candidate root `a^(2^519) = a^((p+1)/4)`, which satisfies `r^2 == -a mod p`, and in VERIFY builds leaves magnitude 1 and normalized 0, passing `P521_FE_VERIFY`, intentionally unpoisoned unlike `p521_fe_set_bytes_limit`, which sets magnitude to -1 on failure. For `a = p - 1` both backends leave `r` at the non-canonical fixed point `p + 1` (`n[0] = 0`, `n[1] = M + 1`). This matches the comment at L38-41, upstream `secp256k1_fe_sqrt` and the tests at `tests.c` L127-133 and L201-210, and every in-scope caller checks the 0 return before reading the output. A clean-room Python model of both backends ran over 229 inputs (111 non-residues, 118 residues) plus magnitude-8 unnormalized inputs with pre-seeded sentinels in `r` [GRV-091141].

### SafeGCD

- **The Jacobi update is stored before the loop breaks.** In `p521_modinv64_posdivsteps_62_var` (`modinv64_impl.h` L290-354) line 308 updates `jac` before the `i == 0` break at line 310 on every iteration, line 352 writes `*jacp = jac` on every normal return, and the sentinel at line 299 gives `zeros = min(ctz64(g), i) <= i`, so every loop exit has `zeros == i >= 1` on the breaking batch and `zeros == 0` never breaks. The L308 expression toggles bit 0 exactly when `zeros` is odd and `f mod 8` is 3 or 5, the supplementary law for `(2/f)^zeros`. The caller `p521_jacobi64_maybe_var` (L622-683) passes `&jac` at line 647 and returns `1 - 2*(jac & 1)` at line 663; its sole consumer is `p521_fe_impl_is_square_var`. Own stdlib Python model run twice with identical output, including an 8,064-pair `f mod 8` and `zeros`-parity truth table; no upstream code compiled or executed [GRV-090998].
- **The divstep budget exceeds the proved bound on both paths.** `p521_fe_impl_inv` on 21x25 (`field_21x25_impl.h` L369-378) normalizes its input, so `g` lies in `[0, p - 1]`, converts to signed30 and runs `P521_MODINV32_CT_ITERS = 43` rounds of 30 divsteps (`modinv32_impl.h` L397-407), 1,290 in all; the 64-bit path runs `22 * 59 = 1,298`. Both exceed the 1,203 half-delta bound stated for 521-bit inputs (`curves/secp521r1.h` L28-32 and L52-56; `p521/doc/safegcd_p521.md` L140-145), by 87 and 95. An own count over 21,595 inputs modulo `p` (edge values, powers of two, Fibonacci numbers and 20,000 random values) needed at most 1,074 divsteps, and `f` ended at 1 or -1 in every case. Already known from earlier records; the hull verifier was not re-run [GRV-091151].
- **checkmem and signed62 fit the 9x58 layout.** `checkmem.h` never mentions limbs: its macros take a pointer and a byte length, and `SECP256K1_CHECKMEM_CHECK_VERIFY` is the real check only under VERIFY. Both 9x58 cmov sites pass `sizeof(r->n)`, 72 bytes covering all nine limbs, and the VERIFY fields after `n` stay outside the checked range. `P521_FE_N = P521_MODINV64_LIMBS = 9` is a coincidence of counts across radices (58-bit limbs against signed 62-bit limbs) and no code casts one struct to the other: `p521_fe_to_signed62` and `p521_fe_from_signed62` (L372-399) are explicit shift-and-mask repackings, bijective on 0, 1, `p - 1`, `p/2` and 200,000 random values below `p`, with the top signed62 limb below `2^25` for a normalized input; the `P521_MODINV64_P` limbs sum to `2^521 - 1`, and `p521_fe_impl_inv` normalizes before converting. Python model; no upstream code executed [GRV-091396].

### Storage and serialization

- **The 9x58 unpack tiles 521 bits.** `p521_fe_unpack_words` (`field_9x58_impl.h` L221-229) tiles bits 0..520 into `d[0..7]` (58 bits each) and `d[8]` (57 bits): `reconstruct(unpack(w))` equals the low 521 bits of the input and `pack(unpack(w)) == w`. A clean-room Python model with explicit 64-bit masking covered all 521 single-bit inputs, the boundaries 0, 1, `2^520`, `2^521 - 2`, `2^521 - 1` and 5,000 random 521-bit values (5,526 cases, 0 failures), and a matched mutant (`d[4]` right shift 39 at L225) mismatched 200 of 200, so the check discriminates. Bits 521..575 of `w[8]` are dropped by `&0x1ff` at L229 and handled by callers (`set_bytes_mod` folds `hi = w[8] >> 9` at L256; `set_bytes_limit` rejects at L269) [GRV-091467].
- **The 21x25 storage load schedule is fixed by the loop count.** `p521_fe_impl_from_storage` (`field_21x25_impl.h` L294-310) loads `w0..w15` at `i = 0, 1, 2, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16, 17, 19`, exits with `w = 16` and `bits = 12`, then loads `w16 << 12` and masks 21 bits with `P521_FE_TOPM`; so `n[20] = (w15 >> 20) | ((w16 & 0x1ff) << 12)`. A Python trace with bit-window tracing round-tripped 2,000 random 521-bit values exactly; the matching 9x58 mapping puts bit 500 at limb 8 bit 36 and bit 520 at limb 8 bit 56 [GRV-091148].
- **Storage words are endianness-independent.** `p521_fe_storage.n` is a bare integer array, read and written only through shift, OR and mask expressions by value, the volatile-flag cmov and the constant initialisers; the 21x25 `to_storage` accumulator peaks at 55 bits, and `from_storage` masks limb 20 with `P521_FE_TOPM`. Every byte-level path goes through `secp256k1_read_be64` and `secp256k1_write_be64` (`src/util.h` L428, L440) on `p521_fe`, never on a storage type, and a repository-wide search for `memcpy`, `memmove`, `memset` and `unsigned char` casts found hits only on byte buffers. Static argument with recomputed blob IDs; the byte-swapped-words simulation was not re-executed [GRV-091208].

### Constant-time shape at source level

- **The storage cmov touches every word.** `p521_fe_storage_cmov` iterates over every word of `p521_fe_storage.n`: 17 under `SECP256K1_WIDEMUL_INT64` (`field_21x25_impl.h` L312-323, where `P521_FE_WORDS` is 17) and 9 under `SECP256K1_WIDEMUL_INT128` (`field_9x58_impl.h` L359-370), each file compiled only where its hard-coded count equals the macro. The masks are computed once from a volatile copy of the flag (`vflag + ~0` and its complement, defined unsigned wraparound), the loop count is fixed at compile time, memory access is identical for flag 0 and 1, and there is no short-circuit. Its only pinned caller chain is the constant-time generator table sweep (`ecmult_gen_impl.h` L86-88, flag `index == abs`), which touches every table entry per block and supplies a binary flag. Static reading only; the hard-coded counts are a maintainability note [GRV-091117].
- **Line 156 lowers to conditional sets under one compiler.** An exact copy of `p521_fe_impl_normalizes_to_zero` L139-157, with the pinned blob verified, compiled with GCC 14.2.0 for x86-64 (`-std=c99 -fno-stack-protector -S`) at `-O0`, `-O1`, `-O2`, `-O3` and `-Os` has three `sete` instructions and zero conditional branches in all five assemblies. Nothing was linked or executed. Clang was unavailable locally, and LTO, inlining, a linked library, another architecture and timing were not tested. Already known: it repeats a covered compiler version on a standalone body [GRV-091451].
- **The normalize L64 chain is value-constant-time in source.** `x = (t8 >> 57) | (uint64_t)((int)(t8 == P521_FE_TOPM) & (int)(m == P521_FE_M))` at `field_9x58_impl.h` L64 evaluates both operands of `&` unconditionally (C11 6.5.10) and `x` feeds only fixed-iteration additions and masks (L67-78), so the output of normalize is the same whatever branch lowering a compiler chooses and value correctness cannot be affected. Whether some compiler at some optimisation level emits a value-dependent conditional jump for this chain cannot be derived from the source, and the pinned tree contains no assembly audit or compiler-flags documentation closing that gap; the 21x25 analogue is L126. Static reading only [GRV-091439].

### Test coverage and reference tooling

- **The magnitude-8 square is cross-checked only internally.** `tests.c` L138-146 builds the all-maximum vector with `p521_fe_get_bounds(8)` and squares it, comparing the result only against `p521_fe_mul(&prod, &b8, &b8b)` and `p521_fe_sqr` of the normalized copy, both from the same code. The Python ground-truth vectors (L50-70) load their operands through `p521_fe_set_bytes_limit` (magnitude 1), and the randomized loop never chains magnitude beyond 2. The CI matrix runs `tests.c` with WIDEMUL int64, int128 and int128_struct, so the stress square runs once per build but never with both backends in one process. No test compares a magnitude-8 square with an independent big-integer reduction [GRV-091249].
- **Both backends run the shared vectors.** Each field row of the 16 shared field vectors (`testdata/secp521r1.h`) checks the input, add, two subtraction formulations, multiply, square and the constant-time inverse against expected 66-byte strings, and the 16 scalar vectors receive analogous checks; constant- and variable-time inverses are compared, as are randomised inverses and the high-divstep cases, and storage round trips and both `storage_cmov` flags run on randomised inputs in each backend. The suite does not directly compare one backend with the other, does not assert expected storage words, and serialises only the constant-time inverse in the fixed vector loop. A standard-library arithmetic script checked every vector result, all 40 generated-input relations and both storage mappings on 547 values; no upstream code was compiled or run [GRV-091321].
- **normalize_var stores all nine limbs when the final reduction is skipped.** In `p521_fe_impl_normalize_var` (`field_9x58_impl.h` L103-137) the conditional at L121 closes at L133 before the nine stores at L135-136, with no early return or reload, and each store index matches its source temporary. An input with the eight low limbs `2^58 - 1` and the top limb `2^57` changes every limb: the fold clears `t8` and adds one to `t0`, each lower limb reaches `2^58`, passes one up and becomes zero, and `t8` ends at 1, so both tests at L121 are false and no stale limb remains. A Python check matched the store mapping and that input, which represents `2^521 + B^8 - 1` and reduces to `B^8 = 2^464`. No compiled C binary was tested. Already known from the earlier comparison of the two routines [GRV-091394].
- **swu_map returns in-range coordinates.** In `p521/tools/reference.py` L331-353 `u` and every intermediate are reduced modulo `P`, both inverse arguments `(P-4)*A` and `A*tv2` are non-zero mod `P`, `y` is a square root of the chosen `g(x)` (checked at L343 or asserted at L349), the negation at L352 maps `y` to `P - y` or 0, and the function has a single return of a tuple, so it never returns `None`. The two roots `tv1` of `tv1^2 + tv1 + 1 = 0` make `tv1 / (p - 4)` a non-residue, so `tv2 = p - 1` is unreachable and `x1` is never 0 through `tv2 + 1 = 0`. The function was re-typed in an independent Python script over 3,009 inputs; `reference.py` was not imported or executed [GRV-091310].
- **No caller assumes normalizes_to_zero reduces in place.** Both implementations take `const p521_fe *r`, copy the limbs into stack locals and never mutate `*r`; under VERIFY the wrapper (`field_impl.h` L113-116) does not update `normalized` or `magnitude`. All 7 non-test direct callers discard the temporary, normalise separately, keep the unnormalized magnitude bound or test a normalised copy afterward, and the 12 in-scope 21x25 callers of `p521_fe_normalizes_to_zero_var`, which delegates to the same implementation, do likewise, with `group_impl.h` L619-620 and `ecmult_impl.h` L310 calling `p521_fe_normalize_weak` afterward. Static audit across the field, group and ecmult layers [GRV-091420].

## Unverified boundaries

- Rejected record: [GRV-091418] reports that `p521_fe_impl_get_bounds` sets limb 8 to exactly `P521_FE_TOPM * 2m` at line 40, that limbwise addition and negation attain but never exceed that bound at their output magnitudes, and that multiplication masks limb 8 to at most `P521_FE_TOPM`. Its digest input state is rejected. This digest does not count its claims as verified and infers no rejection rationale.
- Counts kept as written. [GRV-091155] counts 8,896 `P521_FE_STORAGE_CONST` invocations (8,192 and 704 in the two generated tables). [GRV-091277] counts 4,096 and 352 expansions in the same two files. The records do not reconcile the two counts.
- Compiled behaviour:
  - [GRV-091451] inspected one function body on one compiler and one target (GCC 14.2.0, x86-64) at five optimisation levels. It did not test LTO, inlining, a linked library, another architecture or timing, and it is not a guarantee for every compiler.
  - [GRV-091439] gives only the source-level half for the normalize L64 chain: the requested GCC and Clang assembly inspection was out of reach because the operator machine had no C compiler and a container run was not agreed, so the question stays open for L64 and for the 21x25 L126 analogue.
  - [GRV-090984] and [GRV-091117] establish the constant-time shape of `p521_fe_half` and `p521_fe_storage_cmov` from the source only; no assembly was produced.
- VERIFY-only checks and preconditions:
  - [GRV-091154] and [GRV-091176] stress that the gates on `is_zero`, `is_odd`, `cmp_var`, `get_bytes` and `to_storage` exist only in VERIFY builds, and [GRV-091176] traced callers only inside `group_impl.h`, `ecmult_impl.h` and `eckey_impl.h`, not `p521_impl.h` or the modules.
  - [GRV-091449], [GRV-091434] and [GRV-091423] describe checks that are compiled out in release builds; [GRV-091423] notes that release builds rely on the constant-argument macro and its callers.
  - [GRV-091053] notes that the magnitude cap of 32 is exactly load-bearing and that non-VERIFY builds do not track magnitude.
- Work not run or limited:
  - [GRV-114279] is a static reading and a hand induction; nothing was run, and the final `T_k` compression over the ten roots was outside the question.
  - [GRV-114284] used its own script on small parameter sets; the SHRINCS parameters were not re-evaluated, and the modelling hypotheses are cited by reference rather than stated in the file.
  - [GRV-090965] compiled and ran only the `SECP256K1_WIDEMUL_INT64` branch; the 9x58 branches were outside its check.
  - [GRV-091118] did not compare its Python port with a compiled 32-bit build; inversion, storage conversion and byte input and output were not in its run, and magnitudes above 8 were not tried for mul and sqr.
  - [GRV-090973] compiled the pinned source only in the 21x25 configuration.
  - [GRV-091370] tested only 9x58 and only magnitudes 1 and 2.
  - [GRV-091096] measured sizes on x86-64 in the 9x58 configurations only.
  - [GRV-091449] modelled the 9x58 normalizer only and read the 21x25 twin.
  - [GRV-091151] did not re-run the hull verifier or check the proof, and its own count samples inputs, so it is evidence that the bound is not tight in practice, not a proof.
  - [GRV-091208] did not re-execute the endianness simulation.
  - [GRV-091394] modelled only the first pass in Python.
  - [GRV-091249] read a CI workflow file that is not listed in the pin manifest.
  - The following read the source and used their own Python models only, with no upstream code compiled or run: [GRV-090984], [GRV-090998], [GRV-091053], [GRV-091141], [GRV-091148], [GRV-091151], [GRV-091176], [GRV-091310], [GRV-091321], [GRV-091394], [GRV-091396], [GRV-091404], [GRV-091434], [GRV-091436], [GRV-091449], [GRV-091467].
  - The following are static readings with no model of the pinned code: [GRV-114279], [GRV-091117], [GRV-091155], [GRV-091174], [GRV-091208], [GRV-091249], [GRV-091277], [GRV-091413], [GRV-091422], [GRV-091420], [GRV-091439], [GRV-091448], [GRV-091455].
- Open: does any compiler at any optimisation level lower the 9x58 normalize L64 chain or the 21x25 L126 chain to a value-dependent conditional jump, and does the L156 result hold under Clang, LTO, inlining, a linked library or another architecture? [GRV-091439] and [GRV-091451] raise this.
- Open: does any pinned test compare a magnitude-8 square, mul or sqr against an independent big-integer reduction, or compare the two backends directly on raw storage words? [GRV-091249] and [GRV-091321] raise this.
- Open: what are `sizeof(p521_fe)`, `sizeof(p521_ge)` and `sizeof(p521_gej)` with and without VERIFY on 21x25 and on 32-bit targets? [GRV-091096] raises this.
- Open: what are the exact maxima of `x` and of every intermediate `t[i]` in the 21x25 `normalizes_to_zero` chain at magnitude 32, and can any sum wrap 32 bits? [GRV-091413] raises this.
- Open: how does `compute_sigma` behave at the SHRINCS parameter values under the cited hypotheses? [GRV-114284] did not re-evaluate them and leaves the precision floor and clamp to filed findings.
- Open: do release builds rely on any magnitude or canonical-form precondition that only VERIFY builds check? [GRV-091053] and [GRV-091176] raise this.

## Method

Every member record was read in full from upstream main. For each one the `sha256` was recomputed as path, sorted front matter as JSON, and body, and all 40 matched the task's input tuples; the `inputs_merkle_root` over the sorted `(id, sha256, state, severity)` tuples matched as well. The record states come from those tuples. The live record index was queried for all 40 IDs on 2026-12-22: each is present as a graveyard record, and [GRV-091418] carries the evidence group `disputed`, consistent with its rejected state. This digest adds no analysis of its own: each statement restates a member record. No upstream or contributor code was run. No subagents were used.
