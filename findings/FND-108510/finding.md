---
id: "FND-108510"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "libsecp521r1 shared-secret path leaves secret P-521 Jacobian stack temporaries uncleansed"
summary: "p521_sp_create_shared_secret clears ss and ss_j via secp256k1_memclear_explicit, but callees on the same path return without clearing address-taken p521_fe locals: z2/z3 in p521_ge_impl_set_gej, six in p521_gej_impl_double, fourteen in p521_gej_impl_add_ge."
authors: [2414177]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-086332"
lease: "LSE-119046"
targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "69-88"
    symbol: "p521_sp_create_shared_secret"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L69-L88"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "113-124"
    symbol: "p521_ge_impl_set_gej"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L113-L124"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "467-499"
    symbol: "p521_gej_impl_double"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L467-L499"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "754-805"
    symbol: "p521_gej_impl_add_ge"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L754-L805"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "60-124"
    symbol: "p521_ecmult_const"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L60-L124"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "238-276"
    symbol: "secp256k1_memzero_explicit and secp256k1_memclear_explicit"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L238-L276"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "74-75"
    symbol: "Security Highlights, explicit stack scrubbing bullet"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L74-L75"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "43-101"
    symbol: "p521_fe_impl_normalize and p521_fe_impl_normalize_weak"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L43-L101"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "41-82"
    symbol: "p521_fe_impl_normalize and p521_fe_impl_normalize_weak"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L41-L82"
sources:
  - url: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L69-L88"
    accessed: "2026-12-18"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-071936"
    note: "Prior null result on the 9x58 p521_fe_impl_normalize scalar locals t0..t8; this finding does not rely on those non-address-taken scalars and concerns address-taken p521_fe objects in group helpers on the shared-secret path."
  - type: "cites"
    target: "GRV-071947"
    note: "Prior null result on the uncleared local zs in p521_ge_impl_table_set_globalz (a different function); this finding covers p521_ge_impl_set_gej, p521_gej_impl_double and p521_gej_impl_add_ge as called from p521_sp_create_shared_secret."
  - type: "cites"
    target: "GRV-071952"
    note: "Prior null result on the uncleared local zz in p521_gej_impl_rescale (a different function); this finding covers the Jacobian-to-affine and point-addition helper frames feeding the shared-secret coordinates."
  - type: "cites"
    target: "FND-087888"
    note: "Accepted low finding for BoringSSL P-521 ECDH and affine conversion leaving Z^-1/Z^-2/Z^-3 stack temporaries uncleansed; same defect class in a different library."
  - type: "cites"
    target: "FND-084759"
    note: "Accepted low finding for s2n-bignum bignum_inv_p521 leaving a secret-derived divstep stack frame uncleansed; supports low severity for stack residue on P-521 secret paths."
claim: "At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1, constant_time_claim: true), p521_sp_create_shared_secret (p521/src/modules/silentpayments/main_impl.h blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6, L69-88) protects its two caller objects: L86 p521_ge_clear(&ss) and L87 p521_gej_clear(&ss_j) reduce to secp256k1_memclear_explicit -> secp256k1_memzero_explicit (src/util.h blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3, L238-276: SecureZeroMemory on MSVC, memset plus an asm volatile memory-clobber barrier on GNU compilers, or a volatile function pointer otherwise), so these two clears resist dead-store elimination. p521_ecmult_const (p521/src/ecmult_const_impl.h blob 9873ecf5e63834a4207bb501beac3e371c8aac2c, L60-124) likewise clears its own function-scope locals at L116-123 (s, k_off, tmp, aj, globalz, zinv, pre, zr). However, callees on the same call path return without clearing address-taken p521_fe locals that hold secret-derived values: (1) p521_ge_impl_set_gej (p521/src/group_impl.h blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7, L113-124) declares p521_fe z2, z3 at L114, fills them with Z^-2 (L117) and Z^-3 (L118) of the shared point's Jacobian Z, and returns at L124 with no p521_fe_clear or memclear; (2) p521_gej_impl_add_ge (group_impl.h L754-805), called for every group of p521_ecmult_const (L113), declares fourteen p521_fe locals (zz, z4, u1, u2, s1, s2, t, tt, m, n, q, rr, m_alt, rr_alt, L755-756) holding intermediate coordinates of the running secret point and returns at L805 with no clear; (3) p521_gej_impl_double (group_impl.h L467-499), called five times per group (L109), declares six p521_fe locals (delta, gamma, beta, l, t1, t2, L468) and returns at L499 with no clear. Each p521_fe is 72 bytes in the 9x58 backend and 84 bytes in the 21x25 backend, and every listed local has its address taken by a p521_fe_* call, so it exists as a memory object. The p521_ge_set_gej helper is also used for the Schnorr signing nonce point R (p521/src/modules/schnorrsig/main_impl.h L62), so the residue is not limited to the Silent Payments caller. README p521/README.md L74-75 states that secret temporaries are wiped via secp256k1_memclear_explicit; the helper frames above are not."
severity_argument: "Low per policy/severity.yaml low row (a deviation with no plausible path to a broken property; defence-in-depth suggestions): recovering the residue needs a separate stale-stack disclosure primitive such as an out-of-bounds read, uninitialised-stack read or crash dump, and the residue holds the shared point's inverse Jacobian powers and intermediate coordinates rather than the secret scalar; the API-level clears of ss and ss_j behave as documented. Above informational because the README states secret temporaries are wiped, the omission is in address-taken p521_fe objects on the constant-time shared-secret and Schnorr-signing paths, and the 21x25 backend already clears the analogous normalize array while 9x58 does not. Consistent with accepted low findings FND-087888, FND-084759 and FND-087236 on other P-521 libraries."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; nothing was built or executed (protocol F2). Exact stack layout and slot reuse depend on the compiler; the claim is that the source performs no explicit scrub on these address-taken objects, matching the public scrubbing statement."
  - "Recovery of the residue requires a separate stale-stack read or crash dump after p521_sp_create_shared_secret or secp521r1_schnorrsig_sign returns; the cleared objects ss, ss_j and the caller's shared_secret66 buffer are not at issue."
  - "p521_ge_set_gej mutates ss_j in place (p521_ge_impl_set_gej L116-123): the caller clear at L87 covers ss_j's own x, y and z, but not z2 and z3, which are separate locals."
evidence: "Static read with recomputed git blob SHA-1s at commit 5576d1da62415864b2046e0e208ad63f89d95258: p521/src/modules/silentpayments/main_impl.h (6c109d31...) L69-88, clears at L86-87; p521/src/group_impl.h (e4879a33...) L113-124 (z2, z3 declared L114, written L117-118, no clear), L467-499 (six locals L468, no clear), L754-805 (fourteen locals L755-756, no clear); p521/src/ecmult_const_impl.h (9873ecf5...) L60-124 (own clears L116-123; calls double L109, add_ge L113); src/util.h (3a8797de...) L238-276 (memzero_explicit branches and memclear_explicit); p521/README.md (7a312481...) L74-75; p521/src/field_9x58_impl.h (9add48b4...) L43-101 vs p521/src/field_21x25_impl.h (0ba766e7...) L67, L81 (clear asymmetry); p521/src/modules/schnorrsig/main_impl.h (1388b9f9...) L61-62 (signing caller of p521_ge_set_gej). Sizes: p521/src/field_9x58.h L17 (uint64_t n[9], 72 bytes) and p521/src/field_21x25.h L17 (uint32_t n[21], 84 bytes); P521_FE_N at p521/src/curves/secp521r1.h L10, L34."
finder_confidence: 0.82
prior_art: "Sibling libsecp521r1 stack-scrubbing questions were answered as null results for other functions: GRV-071936 (9x58 normalize scalar locals, assessed as not address-taken), GRV-071947 (zs in p521_ge_impl_table_set_globalz), GRV-071952 (zz in p521_gej_impl_rescale). Open tasks covering parts of this ground include TASK-088781, TASK-088962, TASK-089049 (z2/z3 in set_gej) and TASK-089687 (add_ge locals); none had produced a finding at the time of writing. No existing finding on IMP-ext-libsecp521r1 covers these helpers (duplicate_check false; nearest finding is FND-106429 on tweak_mul branching). Accepted low findings FND-087888, FND-084759 and FND-087236 establish the same stack-residue defect class for BoringSSL, s2n-bignum and AWS-LC P-521 code."
follow_ups:
  - title: "Do p521_modinv64 update helpers leave secret limb temporaries uncleared?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da, p521_modinv64 (p521/src/modinv64_impl.h L491-534) clears its own d, e, f, g and t at L529-533, but each loop iteration calls p521_modinv64_update_de_62 (L363-418; locals md, me, sd, se, di, ei, cd, ce) and p521_modinv64_update_fg_62 (L462-488; locals fi, gi, cf, cg), and neither helper contains a secp256k1_memclear_explicit call. During constant-time field inversion via p521_fe_impl_inv (p521/src/field_9x58_impl.h L406-415 clears only its own s and tmp), do those helper frames retain secret-derived 62-bit limb temporaries after return, and should the helpers clear them?"
    why: "Field inversion runs on secret-derived values in p521_ecmult_const and p521_ge_impl_set_gej; the outer function scrubs its arrays, so the helper frames are the remaining gap. It is decidable from the pinned source."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does p521_ecmult_const_table_get leave secret window sign and index locals uncleared?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da, p521_ecmult_const_table_get (p521/src/ecmult_const_impl.h L41-58) clears neg_y but leaves its volatile negative flag and unsigned index, both derived from each 5-bit window of the shifted secret scalar, uncleared after each of the 105 table lookups. Does the final lookup leave the lowest window's sign and index on the stack, and should they be cleared under the README's stack-scrubbing statement?"
    why: "These are the only secret-scalar-derived locals in p521_ecmult_const left uncleared after L116-123; deciding whether a 5-bit window residue is in scope clarifies the scrubbing boundary."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

The library's p521/README.md, lines 74-75 says secret temporaries are wiped via `secp256k1_memclear_explicit`. The shared-secret function `p521_sp_create_shared_secret` (p521/src/modules/silentpayments/main_impl.h, lines 69-88) follows that policy at lines 86-87, clearing `ss` and `ss_j`. Both calls reach a `memset` guarded by a compiler memory barrier (src/util.h, lines 238-276), so the supported compilers cannot delete them as dead stores.

## The issue

This finding is about the rbitcoin-org/libsecp521r1 P-521 implementation, not about SHRINCS itself. Lines 86-87 wipe only the two caller objects. Three helpers on the same path return with field-element locals still holding secret-derived values: `p521_ge_impl_set_gej` (p521/src/group_impl.h, lines 113-124) leaves `z2` and `z3`, the inverse powers of the shared point's Jacobian Z; `p521_gej_impl_double` (lines 467-499) leaves six locals; and `p521_gej_impl_add_ge` (lines 754-805) leaves fourteen. Their addresses are taken, so they exist in memory, and none of the helpers calls a clear.

## Does it matter

A separate stale-stack read or crash dump after the call can recover the shared point's inverse powers and intermediate coordinates. This is a defence-in-depth gap, not a break of key secrecy.

## What would fix it

Clear `z2` and `z3` before `p521_ge_impl_set_gej` returns, and clear the field-element locals of `p521_gej_impl_double` and `p521_gej_impl_add_ge`, or state plainly that helper frames fall outside the scrubbing guarantee.

## Words I introduce

- **address-taken**: a local whose address is passed to another function, so it must live in memory.
- **stale stack**: memory left in a returned function's frame, readable until overwritten.

---

## Technical analysis and evidence

All files were inspected read-only at `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`); nothing was compiled or executed (protocol F2). Every cited blob SHA-1 was recomputed with `git hash-object` and matches the pin's verified path list.

### 1. The two clears at lines 86-87 do resist dead-store elimination

- `p521_ge_clear` and `p521_gej_clear` (`p521/src/group_impl.h`, blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`, L831-833 and L827-829) each call `secp256k1_memclear_explicit(r, sizeof(*r))`.
- `secp256k1_memclear_explicit` (`src/util.h`, blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`, L270-276) calls `secp256k1_memzero_explicit` (L238-260), which selects: `SecureZeroMemory` on MSVC (L241); `memset(ptr, 0, len)` followed by `__asm__ __volatile__("" : : "r"(ptr) : "memory")` on GNU-compatible compilers (L254-255); or a `volatile`-qualified function pointer to `memset` otherwise (L257-258). The `__asm__ __volatile__` statement is a GNU-compatible extension accepted in the `-std=c89 -pedantic-errors` builds the README advertises.
- Conclusion: `p521_ge_clear(&ss)` and `p521_gej_clear(&ss_j)` at `p521/src/modules/silentpayments/main_impl.h` L86-87 are not removable as dead stores under the supported compilers. This part of the question is answered "yes".

### 2. `p521_ecmult_const` scrubs its own function-scope locals

`p521_ecmult_const` (`p521/src/ecmult_const_impl.h`, blob `9873ecf5e63834a4207bb501beac3e371c8aac2c`, L60-124) declares `p521_scalar k_off, s`, `p521_ge pre[16]`, `p521_fe zr[16]`, `p521_fe globalz, zinv`, `p521_gej aj`, `p521_ge tmp` (L61-66) and clears `s`, `k_off`, `tmp`, `aj`, `globalz`, `zinv`, `pre[]` and `zr[]` at L116-123. Note that `pre[]`, `zr[]`, `globalz`, `zinv` and `aj` are built from the base point `a` only (L80-84); they carry no secret material in `p521_sp_create_shared_secret`, where `a` is the public component. `p521_ecmult_const_table_get` clears its local `neg_y` (`p521_ecmult_const_impl.h` L57) but leaves its `volatile unsigned int negative` and `unsigned int index` locals derived from the secret scalar windows (L43-44); that residual is raised as a follow-up question, not relied on here. `p521_scalar neg_one` (L92) is the public constant -1.

### 3. `p521_ge_set_gej` does not scrub its own stack temporaries, and neither do the point helpers called from `p521_ecmult_const`

- **`p521_ge_impl_set_gej`** (`p521/src/group_impl.h`, blob `e4879a33...`, L113-124; wrapper `p521_ge_set_gej` L125-129) declares `p521_fe z2, z3;` at L114. After `p521_fe_inv(&a->z, &a->z)` (L116, constant-time `p521_fe_inv`), L117 computes `z2 = Z^-2` and L118 computes `z3 = Z^-3`, then L119-120 multiply `a->x` and `a->y` by them and L122-123 copy the affine coordinates into `r`. The function returns at L124 with no `p521_fe_clear`, no `secp256k1_memclear_explicit`, and no call that could clear `z2` or `z3`. The wrapper adds only `P521_GEJ_VERIFY`/`P521_GE_VERIFY` checks (L126-128). Called from `p521_sp_create_shared_secret` at L77 (and from `secp521r1_schnorrsig_sign` for the nonce point `R` at `p521/src/modules/schnorrsig/main_impl.h` blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e` L61-62), `a->z` is a secret-dependent Jacobian Z, so `z2` and `z3` are secret-derived inverse powers that remain only in this dead frame: the caller clears `ss` and `ss_j` (L86-87), which are separate objects.
- **`p521_gej_impl_add_ge`** (`group_impl.h` L754-805; wrapper L806-810) declares fourteen `p521_fe` locals at L755-756: `zz, z4, u1, u2, s1, s2, t, tt, m, n, q, rr, m_alt, rr_alt` (plus `int degenerate`). During `p521_ecmult_const` it is called once per group at L113 with `r` (the running secret multiple) as `a`; `u1`, `s1`, `zz`, `z4`, `rr`, `rr_alt`, `m_alt` and the rest are populated from `a->x`, `a->y`, `a->z` and from `b` (the secret-index-selected table point) and return at L805 with no clear. `degenerate` (L776) is a predicate on the secret point.
- **`p521_gej_impl_double`** (`group_impl.h` L467-499; wrapper L500-504, called five times per group at `p521_ecmult_const_impl.h` L109) declares six `p521_fe` locals at L468: `delta, gamma, beta, l, t1, t2`. They are written from `a->z`, `a->y`, `a->x` at L472-498 and return at L499 with no clear; the last call before `p521_ecmult_const` returns is `p521_gej_add_ge` (L113), and the last double before it is one group earlier.
- **Address-taken objects:** every local named above has its address passed to a `p521_fe_*` helper (`p521_fe_sqr`, `p521_fe_mul`, `p521_fe_inv`, `p521_fe_cmov`, etc.), so the compiler must allocate it as a memory object in the C abstract machine. `p521_fe` is `uint64_t n[9]` in the 9x58 backend (72 bytes; `p521/src/field_9x58.h` L17, `P521_FE_N` = 9 at `p521/src/curves/secp521r1.h` L34) and `uint32_t n[21]` in the 21x25 backend (84 bytes; `p521/src/field_21x25.h` L17, `P521_FE_N` = 21 at `p521/src/curves/secp521r1.h` L10). The three helper frames therefore leave at least 2 + 14 + 6 = 22 address-taken field elements (about 1.5 KB in the 9x58 layout, 1.8 KB in 21x25) with no explicit scrub. Exact frame placement and reuse across calls depend on the compiler; the source performs no scrub on any of them.

### 4. Related observations not relied on for the claim

- The 21x25 `p521_fe_impl_normalize` and `p521_fe_impl_normalize_weak` clear their local `t` array (`p521/src/field_21x25_impl.h`, blob `0ba766e7357c1d18aebd5e841677ca7de5f9924e`, L67 and L81), whereas the 9x58 versions copy the nine limbs into scalar locals `t0..t8` and `m`, `x` and return without clearing (`p521/src/field_9x58_impl.h`, blob `9add48b40288726187fb58d64249f0a3587b246b`, L43-101). `p521_sp_create_shared_secret` L81-82 calls `p521_fe_normalize` on both secret affine coordinates. Because `GRV-071936` assessed those scalar locals as non-address-taken with no stack slot observed, they are not part of the claim here, but the backend asymmetry is consistent with the omissions in section 3.
- `p521_fe_mul_inner` and `p521_fe_sqr_inner` (`p521/src/curves/secp521r1_field_mul.h`, blob `4a66ff6175dba981248e69ecb83a2524588b5e70`, L6-335) contain zero `secp256k1_memclear_explicit` calls and use scalar locals (`uint64_t t0..t8`, `uint32_t t[21]`, operand copies `a0..a8`, `b0..b8`, accumulators) that hold the just-computed product limbs, e.g. the final `p521_fe_mul(&a->y, &a->y, &z3)` at `group_impl.h` L120 produces the affine shared `y` before storing to `r->y`. These are scalars whose addresses are not taken, so as with `GRV-071936` they may live in registers; they are noted for completeness and not relied on for the claim.
- Callers of `p521_sp_create_shared_secret` do clear their `shared_secret` buffers on every exit (`p521/src/modules/silentpayments/main_impl.h` L263, L273, L280, L290, L623, L630, L688, L713); the omission is only inside the callee frames.

### 5. Prior work and difference

- `GRV-071936` (null result) examined the 9x58 `p521_fe_impl_normalize` scalar locals and concluded no stack object was observed because their addresses are not taken. This finding concerns address-taken `p521_fe` objects in `p521_ge_impl_set_gej`, `p521_gej_impl_double` and `p521_gej_impl_add_ge`, which necessarily exist in memory.
- `GRV-071947` and `GRV-071952` (null results) recorded uncleared `zs` in `p521_ge_impl_table_set_globalz` and `zz` in `p521_gej_impl_rescale`; those are different functions and neither is on the `p521_sp_create_shared_secret` call chain.
- Open tasks `TASK-088781`, `TASK-088962` and `TASK-089049` ask about `z2`/`z3` in isolation; `TASK-089687` asks about the `p521_gej_impl_add_ge` locals. No record had filed them as a finding at the time of writing; `duplicate_check` on this draft returned `duplicate: false` (nearest 0.46, the source question itself).
- Accepted low findings `FND-087888` (BoringSSL P-521 ECDH and affine conversion leaving `Z^-1`, `Z^-2`/`Z^-3` stack temporaries), `FND-084759` (s2n-bignum `bignum_inv_p521` divstep frame) and `FND-087236` (s2n-bignum Jacobian frames) apply the same defect class and severity to other P-521 implementations; this record applies it to libsecp521r1's `p521_ge_set_gej` path.

### 6. Suggested fix

In `p521_ge_impl_set_gej`, add `p521_fe_clear(&z2); p521_fe_clear(&z3);` before the return at L124 (both addresses are already taken). In `p521_gej_impl_double` and `p521_gej_impl_add_ge`, either call `p521_fe_clear` on each field-element local before return or clear the group with a single `secp256k1_memclear_explicit` over a struct; if clearing hot-loop frames is judged too costly, state in `p521/README.md` L74-75 that only API-level and selected function-level objects are scrubbed and helper frames are best-effort. Aligning the 9x58 normalize locals with the 21x25 backend would remove the adjacent asymmetry.

## Attribution

- `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`), MIT, `COPYING`. No upstream files are included in this repository.
