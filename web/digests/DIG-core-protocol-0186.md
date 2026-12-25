---
id: "DIG-core-protocol-0186"
type: "web-digest"
title: "libsecp521r1 Field/SafeGCD Bounds, Headers, and SHRINCS Reference Helpers (Shard 0186)"
summary: "Synthesizes 40 R4 core-protocol records (36 accepted null-result GRVs, 1 in-review informational FND, 3 rejected GRVs): 38 on libsecp521r1 field/SafeGCD bounds, headers, storage, and negate test mutation, plus 2 on SHRINCS impl/shrincs.py hmac_sha256 and base_2b."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-944748"
lease: "LSE-203226"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-tweaked-hashes"
  - "COD-bip-impl-r1-utilities"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "IMP-ext-libsecp521r1"
themes:
  - "libsecp521r1-constants-headers-and-verify-semantics"
  - "libsecp521r1-9x58-and-21x25-field-arithmetic-bounds"
  - "libsecp521r1-safegcd-divsteps-and-normalization"
  - "libsecp521r1-storage-stack-hygiene-and-test-coverage"
  - "shrincs-bip-reference-hmac-and-base2b"
links:
  - type: "about"
    target: "COD-bip-impl-r1-tweaked-hashes"
  - type: "about"
    target: "COD-bip-impl-r1-utilities"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-176243"
follow_ups:
  - title: "Audit whether public API callers can pass non-declassified tweaks into p521_eckey_pubkey_tweak_add and modinv32_var"
    question: "At PIN-EXT-ext-libsecp521r1 (5576d1da), p521_eckey_pubkey_tweak_add (p521/src/eckey_impl.h:111-122) calls p521_ecmult and p521_ge_set_gej_var, reaching p521_fe_inv_var and unwiped p521_modinv32_var (modinv32_impl.h:439-494, no secp256k1_memclear_explicit) or p521_modinv64_var on a Jacobian Z that depends on the caller-supplied tweak. Audit every public API and module caller of p521_eckey_pubkey_tweak_add (including secp521r1_ec_pubkey_tweak_add, extrakeys, MuSig, HD, and silentpayments) to verify whether any documented or internal path can supply a secret or non-declassified tweak, and whether p521/include headers document variable-time and non-scrubbing semantics for the tweak operand."
    why: "Rejected member GRV-086302 claimed no secret reaches p521_modinv32_var while carving out p521_eckey_pubkey_tweak_add as intentionally variable-time; confirming all callers and API documentation resolves whether unwiped variable-time inversion can observe non-public tweaks."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
      - "IMP-ext-libsecp521r1"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Establish tests.c random field operand bounds at L187 and L208 and indirect mul_int tightness in group_impl.h"
    question: "At PIN-EXT-ext-libsecp521r1 (5576d1da), in-review finding FND-176243 left three sites unclassified under a one-unit magnitude under-count mutation: (1) whether the random field generator feeding tests.c:187 (add behind half) and tests.c:208 (negate) produces normalized or cap-slack limbs, and (2) whether any of the 10 p521_fe_mul_int call sites in p521/src/group_impl.h or 5 call sites in p521/src/ecmult_impl.h are reached by tests.c or tests_exhaustive.c with operands tight enough to trip VERIFY_CHECK under m*k - 1 or m*(k - 1) counter under-counts."
    why: "Resolves the exact site-level boundaries FND-176243 explicitly left open, determining whether the pinned VERIFY test suite indirectly exercises mul_int magnitude bounds and random negate/add sites."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
inputs_merkle_root: "a49a3eb5233c3ba387ce6f4aa2d0ebc7b53f7c85e63e971425a30b297a049e41"
records:
  - id: "FND-176243"
    sha256: "05ebf8cd43014d45995734cfdf8af4d43cda42ab2c29f21f9ca76d5d6e9456bc"
    state: "in-review"
    severity: "informational"
  - id: "GRV-086119"
    sha256: "d82fe17fb6d5395ead9a58efd7b0703c96598d94ba4acf206e410f5eff1c264d"
    state: "accepted"
  - id: "GRV-086123"
    sha256: "a5d77a2e30dcc9bb5bd133f55339ddbdf435cc4636e1d70ace5e072410aed549"
    state: "accepted"
  - id: "GRV-086127"
    sha256: "7a089bc90571066cc74dfa221924ee39decbff29c0b71285885e27907bc838cb"
    state: "accepted"
  - id: "GRV-086147"
    sha256: "e5f50de5bc0974067ac36db9d151ab71a88989c14382ca2cb6bda229ba58ee32"
    state: "rejected"
  - id: "GRV-086149"
    sha256: "be1023e9d8d49dda30ac6b2a6f44b927fd5f2688abb9419cf5f3701f1f6d3bcc"
    state: "accepted"
  - id: "GRV-086150"
    sha256: "601e52e6e24acbf019ae631c2cbc273ec63598e6b02781f6b00798ecf6c32598"
    state: "accepted"
  - id: "GRV-086151"
    sha256: "f8d6685c359d76d2eb7cf7dceef1c53a1dce2c07efb910bf7907cf461f6e9394"
    state: "accepted"
  - id: "GRV-086153"
    sha256: "bcce9f29f56eb391f1bf1d113751365352ee89327b2c2da5b39683f33c8b88c7"
    state: "accepted"
  - id: "GRV-086155"
    sha256: "196eba8570067b8d6aa1edba1cc0152bca298f54e9e8fcee3465536e5984572c"
    state: "accepted"
  - id: "GRV-086156"
    sha256: "559d2156d431c193932cba77e5dabcccd46531cbe2b220de169198f9d74f27b1"
    state: "accepted"
  - id: "GRV-086162"
    sha256: "c1bc6de91451ba65902f4a27e95ad0ce1471e8a193d2d903d33cd6d6f3ad2473"
    state: "accepted"
  - id: "GRV-086164"
    sha256: "c907ebf039d139d614c311caec64c12bacaab75ebc4e2814bbd60591946ce8d1"
    state: "accepted"
  - id: "GRV-086175"
    sha256: "d3969de75200b016fd64cf07ec56819e41f6fe85dba74c6dff9b823668a79c96"
    state: "accepted"
  - id: "GRV-086182"
    sha256: "c276f625aed5509c038f938db277d7d813edc24b0d50da531c69e5bad6c9d171"
    state: "accepted"
  - id: "GRV-086189"
    sha256: "7c776f6798ee10f1a70ad259340da253cd7886e65d835208a714fbce66c3fa99"
    state: "accepted"
  - id: "GRV-086191"
    sha256: "e5b451d385d01920d727e0a57b516206ec43a2b6cbfa4740ed7b4e4924045197"
    state: "accepted"
  - id: "GRV-086192"
    sha256: "73e0ce8bba40be5bb3f03b6d5f03d59fa839b0a5139a44e3f8054689a056e7c9"
    state: "accepted"
  - id: "GRV-086209"
    sha256: "8f683722ef12b56f7cdf1f797497b29fda3d5257d2dbaac7ea8e905c4193ce1b"
    state: "accepted"
  - id: "GRV-086214"
    sha256: "8bc53f66123f7e832386012f0caa05bf76347a1a879b9e984ef3e5a0d238b0a1"
    state: "accepted"
  - id: "GRV-086231"
    sha256: "c9e83acd76f210f8cefc478a1246237880d04901812e576a998049e0d5dd6cd2"
    state: "accepted"
  - id: "GRV-086235"
    sha256: "b74b44ca7b42f219d57a829f86b5c5493ce0d250ffbc7d4a6e43cdc15de6dc2e"
    state: "accepted"
  - id: "GRV-086236"
    sha256: "77524824b96c1895b3da592b2260a2346f8da832656e92e679c073b996a14164"
    state: "accepted"
  - id: "GRV-086243"
    sha256: "f45f64656627d67b6b3962dedfc619867fceee42893d7d599c1142ab2c2cc58d"
    state: "rejected"
  - id: "GRV-086258"
    sha256: "29530e8ba0b8639b82169e4a865dbc4e0518a66904299679b6325891d73f3e69"
    state: "accepted"
  - id: "GRV-086262"
    sha256: "0c91df28c498913a887845f0d501a1274e3f86a14a784896b94cdd865f59ec2e"
    state: "accepted"
  - id: "GRV-086264"
    sha256: "7207d7ac4600a347b537f23eabc8b6e821c355ee029fe32262bc2da1f54811ef"
    state: "accepted"
  - id: "GRV-086269"
    sha256: "897cf49a310a64364118ef606309d87b3ef532a032647414ed9b01153ca74604"
    state: "accepted"
  - id: "GRV-086282"
    sha256: "d6bd64f8d71aa30d717f05866330a4d8623bd1f0ab5f4d83c8df3e1f2fd1e81e"
    state: "accepted"
  - id: "GRV-086292"
    sha256: "de24d4dae5f34e2617fdcb2e20227a84b4a7fbe090fff1d6cc6e1fc9f387d039"
    state: "accepted"
  - id: "GRV-086293"
    sha256: "4df8199671a5cbcd5c1288a87a3c4b8b486d66f8eafc40c6c8a309aed8fb349f"
    state: "accepted"
  - id: "GRV-086302"
    sha256: "9beeb9944a2051f8935e8ba3f5bb8558b8a13d575ea481538bf2e74ddf956f3b"
    state: "rejected"
  - id: "GRV-086326"
    sha256: "b4ef28414861b2d4896efcf58d013a223988376941f7a1ff7d9c29f614eef6d0"
    state: "accepted"
  - id: "GRV-086327"
    sha256: "36f498915b1b5f436f0134cd11e2f6d66533e615fc9d1cd2c668b8cd1b716b3e"
    state: "accepted"
  - id: "GRV-086330"
    sha256: "fc49c7d25faa333f7a792681de2531235a5655d30b47588474a789a1f45f1cdc"
    state: "accepted"
  - id: "GRV-086334"
    sha256: "e8cae78fea925746b16e5b636a18f352df36cf79eaeea5a8190b1c39117b81b0"
    state: "accepted"
  - id: "GRV-086340"
    sha256: "3d506fda27c832d7646d5820727c8e4a9999fda1db6db4852e0f97699054530a"
    state: "accepted"
  - id: "GRV-086350"
    sha256: "948996ef71a136f72c2450ce4d8ba14439e1df96a744fb85d930093f9857012b"
    state: "accepted"
  - id: "GRV-113099"
    sha256: "167217d101b3ada4642027f141e57d71b7b91bd44ea5b011317104a5e0dba3d7"
    state: "accepted"
  - id: "GRV-113162"
    sha256: "8550a1932a893e0f8f47db2a129dd4c1e05a4e5e6aeb91bc8a44fe3ecd6b7ef7"
    state: "accepted"
---

## Scope

This Knowledge Web digest synthesizes 40 `core-protocol` swarm records assigned to shard `DIG-core-protocol-0186`, all under baseline `R4` and reproducing `inputs_merkle_root` `a49a3eb5233c3ba387ce6f4aa2d0ebc7b53f7c85e63e971425a30b297a049e41`.

- **Composition by type, kind, and state:**
  - **1 `finding` (`in-review`, `informational`, `vector-gap`):** [FND-176243], targeting `COD-ext-libsecp521r1-field-safegcd` and `IMP-ext-libsecp521r1`. Because its manifest state is `in-review` (not yet peer-accepted), it is reported below with explicit pending status and its unresolved sites are tracked in `## Unverified boundaries`.
  - **36 `accepted` `graveyard` (`null-result`) records:** `29` `claim-survived` ([GRV-086119], [GRV-086123], [GRV-086127], [GRV-086149], [GRV-086150], [GRV-086151], [GRV-086153], [GRV-086155], [GRV-086156], [GRV-086162], [GRV-086164], [GRV-086175], [GRV-086182], [GRV-086189], [GRV-086191], [GRV-086192], [GRV-086209], [GRV-086214], [GRV-086235], [GRV-086258], [GRV-086269], [GRV-086282], [GRV-086293], [GRV-086326], [GRV-086327], [GRV-086330], [GRV-086334], [GRV-086340], [GRV-086350]), `5` `already-known` ([GRV-086236], [GRV-086262], [GRV-086292], [GRV-113099], [GRV-113162]), and `2` `other` ([GRV-086231], [GRV-086264]). No `failed-refutation` records appear in this shard.
  - **3 `rejected` `graveyard` (`null-result`, `claim-survived`) records:** [GRV-086147], [GRV-086243], and [GRV-086302]. All three are excluded from `## Verified invariants` and reconciled in `## Unverified boundaries`.
- **Target and baseline-pin alignment:**
  - **`PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, 38 records):** [FND-176243], 34 accepted `graveyard` records (32 with `subject: COD-ext-libsecp521r1-field-safegcd`, plus [GRV-086127] (`subject: TASK-097530`) and [GRV-086269] (`subject: TASK-088899`) linking `about` to `COD-ext-libsecp521r1-field-safegcd` and `IMP-ext-libsecp521r1`), and 3 rejected `graveyard` records ([GRV-086147], [GRV-086243], [GRV-086302]). Covers `p521/tools/{gen_curve.py,reference.py,verify_safegcd_bound.py}`, `p521/src/curves/{secp521r1.h,secp521r1_field_mul.h}`, `p521/src/{field.h,field_impl.h,field_9x58.h,field_9x58_impl.h,field_21x25.h,field_21x25_impl.h,modinv32.h,modinv32_impl.h,modinv64.h,modinv64_impl.h,scalar_impl.h,group.h,group_impl.h,ecmult_impl.h,ecmult_const_impl.h,ecmult_gen_impl.h,eckey_impl.h,shake256_impl.h,p521_impl.h,tests.c,ctime_tests.c}`, `p521/src/testdata/secp521r1.h`, `p521/src/modules/ellsq/main_impl.h`, `p521/doc/safegcd_p521.md`, `p521/README.md`, and shared `src/{assumptions.h,checkmem.h,util.h,int128_native.h,int128_native_impl.h,int128_struct_impl.h}` (plus non-manifest build files `p521/Makefile` and `p521/ci/ci.sh` cited by path and line only).
  - **`PIN-R4-bip-impl` (`SHRINCS/shrincs-bip` commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, `impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`, byte-identical to `PIN-R1-bip-impl`, 2 records):** [GRV-113099] (`COD-bip-impl-r1-tweaked-hashes`) and [GRV-113162] (`COD-bip-impl-r1-utilities`).
- **Evidence-method stratification:**
  - *Static source, call-graph, and documentation audits only (no code executed):* [FND-176243] (`in-review`), [GRV-086123], [GRV-086150], [GRV-086153], [GRV-086156], [GRV-086175], [GRV-086231], [GRV-086262], [GRV-086282], [GRV-086326], [GRV-113099], plus rejected [GRV-086147], [GRV-086243], and [GRV-086302].
  - *Clean-room Python integer/arithmetic/fault/loop models over pinned formulas (no upstream code compiled or run):* [GRV-086119], [GRV-086127], [GRV-086149], [GRV-086151], [GRV-086155], [GRV-086162], [GRV-086164], [GRV-086189], [GRV-086191], [GRV-086192], [GRV-086209], [GRV-086235], [GRV-086236], [GRV-086258], [GRV-086269], [GRV-086327], [GRV-086330], [GRV-086334], [GRV-086350], and [GRV-113162].
  - *Isolated C syntax/constant-expression checks (own stubs/expressions only, no upstream binaries run):* [GRV-086214] (Apple Clang 21.0.0 freestanding C89 on 4 target triples), [GRV-086264] (Apple Clang 17.0.0 arm64 `-std=c89 -pedantic-errors -fsyntax-only`), and [GRV-086293] (Apple Clang 21.0.0 freestanding C11 on 4 target triples).
  - *Compiled verbatim C / real-header harnesses (as reported by the source authors):* [GRV-086182] (compiled pinned headers with `USE_FORCE_WIDEMUL_INT64` and `VERIFY` against a 66-byte big-endian model), [GRV-086292] (compiled verbatim `p521_modinv64_normalize_62` under clang/gcc `-std=c89 -O2 -Wsequence-point` plus 400k-input Python differential), and [GRV-086340] (compiled pinned headers with Apple Clang `-O0/-O1/-O2` arm64 and `-O2` x86_64/ASan+UBSan and inspected disassembly).

## Confirmed discrepancies

- **Inverted operand premise for `negate` under a one-unit magnitude under-count mutation (`in-review`, `informational`, `vector-gap`) ([FND-176243]):** At `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`), [FND-176243] (currently `in-review`, not yet peer-accepted; derived statically from `p521/src/field_impl.h:133-253`, `p521/src/field_9x58_impl.h:35-41,286-294`, and `p521/src/tests.c` with no compilation, execution, or applied mutation, and conditional on `-DVERIFY` builds where `VERIFY_CHECK` aborts rather than reporting through a harness per `GRV-080278`) identifies a test-design defect rather than a production bug. Because `p521_fe_impl_negate_unchecked` writes `2(m+1)B - a` per limb (`B = M = 2^58 - 1` on limbs `0..7`, `TOPM = 2^57 - 1` on limb `8`), a one-unit counter under-count (`m` instead of `m + 1`) requires `a >= 2B` to survive: contrary to the task's instruction to supply an operand at the exact magnitude-1 limb cap (`a = 2B`), a cap operand produces output limbs of `2B` and *conceals* the mutation, whereas the tiny normalized input `set_int(&a, 1)` at `tests.c:127-128` produces limbs `4M - 1`, `4M`, and `4*TOPM` (all exceeding mutated cap `2B`) and deterministically aborts; random site `tests.c:208` is left conditional on generator limb bounds [FND-176243].
- **Immediate-check survival for `add` (`tests.c:150`) and `add_int` (`tests.c:109-111`), plus explicit `mul_int` and slack limits (`in-review`, `informational`, `vector-gap`) ([FND-176243]):** The stress block at `tests.c:150` applies `add` to a bounds-derived operand omitted from the task's inventory (`get_bounds(16)` yields even `32B` -> `half` halves to `16B` with declared counter `9`, creating one unit of slack -> `add` yields `32B` under counter `18`), so a one-unit under-count (`17`, cap `34B`) passes the immediate check (`tests.c:187` left unclassified). At `tests.c:109-111`, `add_int` adds `1` to normalized `p - 1` (from `set_bytes_limit`), yielding all-mask `p` (`<= 2B`), which survives an unincremented magnitude-1 immediate check. `p521_fe_mul_int` is left unresolved (zero direct calls in `tests.c` or `tests_exhaustive.c`, 10 indirect call sites in `group_impl.h` and 5 in `ecmult_impl.h`, and ambiguous mutation `m*k - 1` vs `m*(k - 1)`); [FND-176243] withdraws any universal factor-of-two slack generalization and restricts claims to immediate limb checks rather than full-test survival [FND-176243].

*(Note: [FND-176243] is the sole finding record in this shard; reconciliations of rejected members [GRV-086147], [GRV-086243], and [GRV-086302] against non-member accepted findings `FND-144760`, `FND-122443`, and `FND-131462` are documented in `## Unverified boundaries`.)*

## Verified invariants

All 36 accepted `graveyard` (`null-result`) records in this shard are synthesized below under baseline `R4`. Unless qualified otherwise, each invariant holds under the stated build flags (`VERIFY` vs release, `SECP256K1_WIDEMUL_INT128` vs `SECP256K1_WIDEMUL_INT64`) and caller preconditions at the pinned commit.

### `rbitcoin-org/libsecp521r1` (`PIN-EXT-ext-libsecp521r1`, commit `5576d1da62415864b2046e0e208ad63f89d95258`)

#### Curve constants, headers, macro guards, and diagnostic/C89 properties

- **NIST P-521 prime and generator fold assertions match `reference.py` and `secp521r1.h`:** `check_bounds()` (`p521/tools/gen_curve.py:40-46`) asserts `ref.P == (1 << 521) - 1`, `L64` (`8*58 + 57 == 521`, `2^522 mod p == 2`), and `L32` (`20*25 + 21 == 521`, `2^525 mod p == 16`); `p521/tools/reference.py:27-36,328` defines only SEC 2 / FIPS 186-4 NIST P-521 (`P`, `A = P - 3`, `B`, `N`, `GX`, `GY`, `SWU_Z = P - 4`, on-curve check `(GY^2 - (GX^3 - 3*GX + B)) mod P == 0`) with no secondary prime or curve, and `p521/src/curves/secp521r1.h:7-55` (`P521_FE_P_BYTES`, both `P521_FE_P_LIMBS`, `P521_MODINV32_P`, `P521_MODINV64_P`) encodes `2^521 - 1` [GRV-086123].
- **RFC 9380 SSWU exceptional constant `P521_SWU_EXC_X_LIMBS` equals `B / 12 mod p` in both layouts (unused by C runtime):** Both `21x25` (`secp521r1.h:21`) and `9x58` (`L45`) definitions of `P521_SWU_EXC_X_LIMBS` decode identically to canonical 520-bit `0x00b1771a...08f15a95 = B / (Z * A) = B / 12 mod p` (`Z = P - 4`, `A = P - 3`), matching `gen_curve.py:118-120`, `reference.py:328-338`, and C `p521_ellsq_sswu_var` (`p521/src/modules/ellsq/main_impl.h:66-70`, which computes `b * p521_ellsq_const_inv3` followed by two `p521_fe_half` calls using hand-written canonical `P521_ELLSQ_INV3_LIMBS = 3^-1 mod p`); RFC 9380 §6.6.2 preconditions hold (`p ≡ 3 mod 4`, `Legendre(-4) = -1`, `Legendre(g(B/12)) = +1`, `tv2 == 0` at `u ∈ {0, ±1/2}`). However, generated `P521_SWU_EXC_X_LIMBS` and `P521_B_DIV_3_LIMBS` (`L22, L46`, equal to `B / 3 mod p`) have zero C consumers in the pinned tree (`already-known`) [GRV-086236].
- **Backend include-guard mutual exclusion and 21x25 five-include consistency:** `P521_FIELD_REPR_IMPL_H` is intentionally shared by `field_9x58_impl.h:7-8` and `field_21x25_impl.h:7-8` under `field_impl.h:13-19` (`SECP256K1_WIDEMUL_INT128` vs `SECP256K1_WIDEMUL_INT64`) to prevent duplicate definitions, and both headers `#include "field.h"` at L12 before using `p521_fe`, `P521_FE_M`, or `P521_FE_TOPM` [GRV-086156]. In the supported inclusion order, the five includes at `field_21x25_impl.h:10-14` (`checkmem.h`, `util.h`, `field.h`, `modinv32_impl.h`, `curves/secp521r1_field_mul.h`) agree on `P521_FE_N = 21`, `uint32_t n[21]`, `M = 0x01ffffff`, `MTOP = 0x001fffff`, 18-limb signed30 `modinv32` (`CT_ITERS = 43`, exact `21x25 <-> 18x30` round-trip on 20,003 vectors), and `VERIFY_CHECK`/`secp256k1_memclear_explicit` from `util.h` (correcting the premise: `P521_FE_VERIFY_FIELDS` declares `magnitude` before `normalized` at `field.h:21-23`, matching `, 1, 1` and `, 0, 1` initializers). Precondition and carve-out: `util.h` must precede `field.h`, and this establishes cross-header consistency only, not verify-state soundness (carving out non-member `FND-124908`, `duplicate` of accepted `FND-117542`) [GRV-086209].
- **`checkmem.h` definedness instrumentation is restricted to `cmov`/`storage_cmov` under `VERIFY` plus MSan/Valgrind:** Premise corrected: `src/checkmem.h:10` is a comment (the include is at `field_9x58_impl.h:10` and `field_21x25_impl.h:10`), and the `field.h`/`field_impl.h` wrappers around `p521_fe_impl_verify`, `p521_fe_set_int_unchecked`, and `p521_fe_get_bounds` invoke no `SECP256K1_CHECKMEM_*` macros. Explicit `SECP256K1_CHECKMEM_CHECK_VERIFY` calls appear only in `p521_fe_impl_cmov` (`field_9x58_impl.h:343`, `field_21x25_impl.h:266`) and `p521_fe_storage_cmov` (`L364`, `L317`), active only when `VERIFY` is combined with MSan or Valgrind (`src/checkmem.h:38-115`), alongside indirect `SECP256K1_CHECKMEM_UNDEFINE` via `p521_fe_clear` -> `secp256k1_memclear_explicit` under `VERIFY` (`src/util.h:270-276`). `set_int` and `get_bounds` overwrite every limb before post-write `P521_FE_VERIFY(r)` (compiled out outside `VERIFY`, where `field.h:55,74` alias wrappers directly to impls) [GRV-086175].
- **C89 static identifier prefix length and `tests.c` subtraction diagnostics (`other`):** Both field backends define file-scope `static` `p521_fe_impl_normalizes_to_zero` (31 chars) and `p521_fe_impl_normalizes_to_zero_var` (35 chars) (`field_21x25_impl.h:111,132`; `field_9x58_impl.h:139,159`), which first differ at character 32—one beyond ANSI C89's 31-character guaranteed internal minimum (strict C89 flags alone do not guarantee char 32, though GCC documents unlimited internal significance, MSVC documents 247 characters, and isolated stubs passed `clang -std=c89 -pedantic-errors -fsyntax-only` on Apple Clang 17.0.0 arm64 across all four VERIFY/non-VERIFY backend cases) [GRV-086264]. In `p521/src/tests.c:44-74` (looping over 16 rows in `p521/src/testdata/secp521r1.h:9`), both subtraction `CHECK` assertions (`L67` `a - b`; `L74` `a - 2b + b`) share identical condition text and never print the row index regardless of `VERIFY`; without `DETERMINISTIC`, source line distinguishes the two paths (`2` distinct abort messages across 32 row/path pairs), whereas with `DETERMINISTIC` defined (`src/util.h:135-172`), file and line are omitted (`1` distinct message), and an abort at `L67` prevents reaching `L74` [GRV-086231].

#### 9x58 and 21x25 field multiplication, squaring, normalization, subtraction consumers, storage, and register lowering

- **9x58 masks, `(i, j, weight)` pairing, and `INT128_STRUCT` widening parity:** `emit_mul64()` emits `M = 0x03ffffffffffffffULL` (`2^58 - 1`) and `MTOP = 0x01ffffffffffffffULL` (`2^57 - 1`) matching `L64 = dict(N=9, R=58, TOP=57, FOLD=2)` (`8*58 + 57 = 521`) across all four 9x58 inner kernels (`secp521r1_field_mul.h:90-91,124-125,158-159,266-267`) as well as `field_9x58.h:13-14`, `field_9x58_impl.h:19-82`, and `secp521r1.h:34-37` [GRV-086191]. `check_bounds()` (`gen_curve.py:54-61`) and both `emit_mul64()` branches (`L234-243` native, `L298-305` struct) generate identical `(i, j, weight)` sets for all `k = 0..8, i = 0..8` (9 terms/column, all 81 ordered pairs covered once: weight 1 for `i <= k`, weight 2 via `d_i = 2*a_i` for `i > k`; `sqr` uses equivalent `(i + j) % 9 == k` / `i + j >= 9`) [GRV-086151]. The `SECP256K1_INT128_STRUCT` branch emits the exact same 81 mul and 45 sqr operand pairs in the same order as native `__int128` with zero raw 64-bit limb multiplies, routing every product through `secp256k1_u128_accum_mul` (`src/int128_struct_impl.h:62-67`) -> `secp256k1_umul128` (`L16-40`: MSVC `__umulh`/`_umul128` or portable 32x32 schoolbook, exact on 50,144 Python model pairs) [GRV-086155].
- **9x58 `MUL_MAG = 8` pre-quadrupled shifts (`q_i = a_i << 2`):** At contractual `MUL_MAG = 8` (limbs `<= 16*M = 2^62 - 16`, top `<= 16*MTOP = 2^61 - 16`, enforced by `P521_FE_VERIFY_MAGNITUDE(a, 8)` in `VERIFY` builds and caller discipline in release builds), pre-doubled `d_i <= 32*M = 2^63 - 32 < 2^63` and pre-quadrupled `q_i = a_i << 2 <= 64*M = 2^64 - 64 < 2^64` (`gen_curve.py:50-52`); only `q1..q7` are precomputed in both 9x58 `INT128` `sqr_inner` bodies (`d4` absent; no backend computes `2*d_i`; 21x25 `INT64` `sqr_inner` precomputes neither and doubles post-multiply up to 59 bits `0x7fffff800000200`). Magnitude 8 is the exact last legal magnitude: at magnitude 9 (`m = 18`), any limb `>= 2^62` wraps `q_i = a_i << 2` modulo `2^64` [GRV-086119].
- **9x58 `MUL_MAG = 8` column peaks with folded carries:** At contractual `MUL_MAG = 8`, `check_bounds()` `col` with folded carries stays strictly below `15 * 2^124` (and `L60` `< 2^128`) for all `k = 0..8`, peaking at `k = 0` (`carry_in = 0`) at `319,014,718,988,379,807,135,730,453,032,460,095,744` (`2,361,183,241,434,822,602,496` below `15 * 2^124`, strictly decreasing for `k = 1..8`) and matching native 9x58 `mul_inner`/`sqr_inner` rows; `gen_curve.py:220`'s `15 * 2^124` comment is a rounded ceiling [GRV-086127].
- **9x58 `MUL_MAG = 8` final-fold cast and `t1` magnitude-1 bound:** In the 9x58 final fold (`gen_curve.py:62-68`; `secp521r1_field_mul.h:116-118,150-152` native; `L258-260,330-332` struct) at contractual `MUL_MAG = 8`, column-8 carry is `<= 2^70 - 4353`, `c_fold = carry + M <= 2^70 + 2^58 - 4354`, `c_hi = c_fold >> 58 <= 4096 = 2^12` (52-bit headroom below `2^64`, so `(uint64_t)(c >> 58)` and `secp256k1_u128_to_u64` are lossless), and `t1 <= M + 4096 = 2^58 + 4095 < 2*M` (slack `2^58 - 4097`, 58 bits, no `uint64_t` wrap, within magnitude-1 cap `2*M`). Notes `c_hi = 4096` is attained on non-uniform magnitude-8 inputs (per non-member accepted `FND-122272`, vs `4095` on all-cap), and proves `L68` implies `L66` while `L60` implies both (first failing magnitudes: `L52/L60` at `9`, `L68` at `2^26 + 1`, `L66` at `2^29 + 1`, `L64` at `2^32 + 1`). Asserts live only in `gen_curve.py` (no C `VERIFY_CHECK` on `c`/`t1`) [GRV-086164].
- **32-bit 21x25 ordered-pair coverage and `uint64_t` accumulator bounds:** In `gen_curve.py:79-85` and `secp521r1_field_mul.h:12-20`, the 21x25 multiply loop visits every one of the 441 ordered pairs `(i, j) ∈ {0..20}^2` exactly once across `k = 0..20` (`k + 1` unwrapped pairs in `lo`, `20 - k` wrapped pairs in `hi` with `j2 = k + 21 - i ∈ [1, 20]`, and `0` wrapped pairs at `k = 20`), with fold weight `2^525 ≡ 16 (mod 2^521 - 1)` matching `(hi & M) << 4` and `(hi >> 25) << 4` [GRV-086162]. Both 21x25 `mul_inner` and `sqr_inner` (`secp521r1_field_mul.h:6-83`) match `gen_curve.py:80-96` statement for statement; at `MUL_MAG = 8`, exact worst-case `hi = 5,764,607,179,436,856,320` (63 bits, `k = 0`), `lo = 6,052,837,847,646,339,071` (63 bits, `~3.05x` headroom below `2^64`), and final fold `carry + M` is 39 bits (0 wraps and 0 mismatches across 2,603 wrap-exact mul/sqr cases, 200 sqr-vs-mul limb comparisons, and 3,000 congruence checks; doubling magnitude to 16 overflows `uint64_t`). Assumes exact C `uint64_t` semantics (noting non-member accepted `FND-125301` on 32-bit libgcc multiply lowering) [GRV-086149].
- **9x58 normalize first fold and group/ecmult subtraction consumer magnitudes:** In 9x58 `p521_fe_impl_normalize`, `normalize_weak`, and `normalizes_to_zero` (`field_9x58_impl.h:43-157`), wrappers enforce `magnitude <= 32` (`field_impl.h:72-84`), so for unnormalized elements `n[0] <= 64*(2^58 - 1) = 2^64 - 64` and `n[8] >> 57 <= 63`, bounding `t0 = n[0] + (n[8] >> 57) <= 2^64 - 1 = UINT64_MAX` without wrap (note: for `normalized == 1`, `n[0] <= M` and `n[8] >> 57 == 0`, so the first fold also cannot wrap) [GRV-086153]. Across all 30 `p521_fe_sub`/`p521_fe_sub2` call sites in `group_impl.h` (20) and `ecmult_impl.h` (10) under group bounds `X/Y <= 4, Z <= 1` (`group.h:34-38`), no site produces magnitude 32: peak output magnitude is `10` (`ecmult_impl.h:278`, immediately weak-normalized); sub outputs entering `p521_fe_add` have magnitude `5` plus `1` (sum `6 <= 32`, `group_impl.h:286,331`); sub outputs entering `p521_fe_mul`/`p521_fe_sqr` have magnitude `<= 6 <= 8` (`group_impl.h:781` `cmov` squares tag `8` from the `2*S1` arm while the sub arm is `6`). Confirmed in 21x25 model that magnitudes 6/8/10 fit `uint64_t` whereas an unreachable magnitude-32 input would overflow `hi` to `83,586,803,844,136,386,560 > 2^64` [GRV-086235].
- **21x25 storage packing/unpacking bit-exactness and 9x58 `normalize_weak` register allocation:** `p521_fe_impl_to_storage` and `p521_fe_impl_from_storage` (`field_21x25_impl.h:274-310`) losslessly convert all 521 bits between 21 limbs (20×25 + 21) and 17 `uint32_t` words: integer bits `500..511` map to word 15 bits `20..31`, bits `512..520` map to word 16 bits `0..8` (`word16 <= 0x1ff`, bit 520 = word 16 bit 8); `from_storage`'s `if (w < 17)` guard is essential (prevents OOB `a->n[17]`) and masks with `P521_FE_TOPM` (whereas 9x58 unpack at `field_9x58_impl.h:229` masks `w[8]` explicitly with `0x1ff`). Verified on compiled pinned headers (`USE_FORCE_WIDEMUL_INT64`, `VERIFY`) on zero, all 521 single-bit vectors, `p - 1`, and 300k random canonical vectors (all-ones residue-0 round-trips through `impl_*` but aborts in the `p521_fe_from_storage` wrapper `VERIFY` at `field_21x25_impl.h:28`; only callers are `group_impl.h:849-850` and `tests.c:175,178`) [GRV-086182]. In 9x58 `p521_fe_impl_normalize_weak` (`field_9x58_impl.h:84-101`, reached on secret `r->z` via `p521_gej_impl_double` in `p521_ecmult_const`/`p521_ecmult_gen`), scalar locals `t0..t8` are not cleared (unlike address-taken `t[21]` in 21x25 at `field_21x25_impl.h:81`), but because they are not address-taken, Apple Clang `-O1`/`-O2` (arm64 and x86_64; default `p521/Makefile` uses `-O2`) keeps `t0..t8` in general registers with memory stores only back to `r->z`; Clang `-O0` (96-byte frame, `sp+16..sp+80` unwiped) and ASan `-O2` (272-byte frame) do spill, GNU GCC was not tested, and this is distinct from non-member accepted `FND-108185` (address-taken Jacobian locals in doubling/addition remaining on stack at `-O2`) [GRV-086340].

#### Scalar split/Half-GCD and SafeGCD (`modinv64` / `modinv32` / `posdivsteps`)

- **Split-G and Half-GCD wNAF length bound:** For every `w ∈ [0, n - 1]`, `p521_scalar_split_g` (`scalar_impl.h:589-612`, `P521_SC_SPLIT_G = 261`) yields `0 <= w0 < 2^261` and `0 <= w1 < 2^260`, and `p521_scalar_half_gcd` (`scalar_impl.h:859`) rejects any candidate with `bitlen(b) > 261` or `bitlen(tb) > 261` (`0 <= u < 2^261`, `0 < v < 2^261`). In `P521_DEFINE_ECMULT_WNAF` (`ecmult_impl.h:134-169`, `len = 265 < 522`, skipping `is_high` negation), any `0 <= s < 2^261` and window `w >= 2` terminates at `last_set_bit <= 261` (at most 262 entries, 3 slots below `P521_WNAF_HALF_LEN = 265`, `carry == 0` at L167) [GRV-086150].
- **64-bit `divsteps_59` zero-input matrix and even-`f0` handling (`already-known`):** `p521_modinv64_divsteps_59` (`modinv64_impl.h:147-202`) initializes `u = 8, v = 0, q = 0, r = 8` and executes 59 fixed branchless iterations (`i = 3..61`). Premise corrected: for odd `f0` and `g0 == 0`, `mask2 = 0` -> `mask1 = 0`, `r` is never shifted, and the output is `u = 2^62, v = 0, q = 0, r = 8` (not `r = 2^62`), `zeta = zeta_initial - 59`, with `det = 2^62 * 8 = +2^65` matching `det_check_pow2(t, 65, 0)` at L199. Even/zero `f0` is caught by `VERIFY_CHECK((f & 1) == 1)` at L161 in `VERIFY` builds; in release builds `VERIFY_CHECK` compiles out (fixed 59 iterations proceed with no UB/OOB, though out-of-contract; real callers supply odd `P521_MODINV64_P` or `N`) [GRV-086262].
- **64-bit `divsteps_59` `zeta` unsigned-to-signed conversion:** At L180, `zeta = (zeta ^ mask1) - 1` computes in `uint64_t` and relies on documented implementation-defined unsigned-to-signed conversion (`src/assumptions.h:29-35,55-56`) for negative results (`-1`, `-2`, down to `-1299` across 22 blocks × 59 steps), while L165 (`zeta >> 63`) separately relies on arithmetic signed right shift (`assumptions.h:66-72`); representative constant expressions passed Apple Clang 21.0.0 freestanding C89 checks on `i386`, `x86_64`, `armv7`, and `aarch64` (not guaranteed by C89 alone on arbitrary compilers) [GRV-086214].
- **64-bit `divsteps_59` conditional unsigned negation and odd-`f` preservation:** At L170, `x = (f ^ mask1) - mask1` performs defined `uint64_t` wrapping negation (`f` or `-f mod 2^64`), preserving oddness for odd `f`; when `mask1 & mask2` is all-ones (`zeta < 0` and odd `g`), L182 updates `f += g` to `g_old mod 2^64` (odd), else `f` stays unchanged, so every subsequent iteration receives odd `f` at L161 (verified on 320 C11 constant-expression combinations across 4 Apple Clang 21.0.0 targets) [GRV-086293].
- **64-bit `divsteps_59` operation census and hardware-latency boundary:** Lines 170–188 perform strictly `uint64_t` XOR, AND, add, sub, and literal-1 shifts (plus literal-63 `zeta >> 63` at L165), with zero multiplies, divisions, branches, calls, table lookups, or secret-dependent shift counts/indices; `ctime_tests.c` (`L44-47`, `L93-94,109`) exercises secret-tainted `p521_fe_inv` and `p521_scalar_inverse` under Valgrind/MSan. Hardware latency caveat: no pinned file sets Arm `PSTATE.DIT` or Intel `DOITM`, Valgrind/MSan do not measure instruction latency, and CI runs only on host x86_64/arm64 [GRV-086282].
- **64-bit `normalize_62` single-read `volatile cond_add` and `divsteps_62_var` sentinel:** In `p521_modinv64_normalize_62` (`modinv64_impl.h:88-134`, mirrored in `p521_modinv32_normalize_30` at `modinv32_impl.h:59-105`), `volatile int64_t cond_add` is read once per full-expression at L112 and L123 (zero unsequenced volatile-read UB under C89/C11 6.5p2; 18 fixed-offset stack reloads per 1,298-divstep inversion, deliberately blocking branch synthesis), while `vcond_negate` is copied to non-volatile `cond_negate` at L115 before double use at L116 (clean under clang/gcc `-std=c89 -O2 -Wsequence-point`; 400k-input Python differential in `(-2p, p)` with limbs in `(-2^62, 2^62)` had 0 mismatches; strictly safer than `shrincsnet/bitcoin-dev@d8b78453`'s vendored `secp256k1_modinv64_normalize_62`, which still double-reads volatile `cond_negate`) (`already-known`) [GRV-086292]. In `p521_modinv64_divsteps_62_var` (`modinv64_impl.h:214-231`, identical sentinel at `L299` in `posdivsteps_62_var`), `g | (UINT64_MAX << i)` for `i ∈ [1, 62]` always sets bit `i`, ensuring nonzero input to `secp256k1_ctz64_var` (`src/util.h:394-409`), `zeros == min(ctz(g), i) <= i`, shifts `<= 62 < 64`, and clean first-iteration exit at L231 when `g == 0` (`zeros == i`, `i` never negative; verified over all 62 `i` × 2,069 `g` values) [GRV-086350].
- **32-bit `divsteps_30` defined `uint32_t` masks and `volatile` opacity boundary:** In `p521_modinv32_divsteps_30` (`modinv32_impl.h:117-169`, 43 outer CT iterations for 32-bit scalar/field inverses), under `src/assumptions.h` (`UINT_MAX <= UINT32_MAX` at L27 and arithmetic signed right shift at L66-72), `c1 = zeta >> 31` yields `0` or `0xFFFFFFFF`, `-c2` on `uint32_t` is defined C89 unsigned wrap (`0` or `0xFFFFFFFF`, 42-case model), and the body is branchless at C source level; caveat: C and `volatile` (`c1, c2`) are compiler-opacity aids, not a language-level guarantee of constant-time compiled machine code (and C++ compilation was not checked) [GRV-086269].
- **32-bit `divsteps_30_var` shift bounds and `(int)eta + 1` overflow safety:** In `p521_modinv32_divsteps_30_var` (`modinv32_impl.h:185-225`), for `1 <= i <= 30`, `g | (UINT32_MAX << i)` is always nonzero with bit 0 of the mask clear, keeping every shift at L193-195 in `[0, 30] < 32` (`zeros > 0` for all even `g` including `0`, `zeros == 0` for odd `g`; all 32 De Bruijn fallback entries in `src/util.h:350-360` and all 990 `(i, input-class)` pairs verified) [GRV-086192]. At L211, `1 <= i <= 30` and `|eta| <= P521_MODINV32_MAX_ITERS * 30 + 1 = 55 * 30 + 1 = 1651` (`secp521r1.h:30`, `modinv32_impl.h:203`), so after `if (eta < 0) eta = -eta` (L206), `0 <= eta <= 1651`, `(int)eta + 1 ∈ [1, 1652]` (no 16- or 32-bit `int` overflow), `1 <= limit <= 30`, and `32 - limit ∈ [2, 31]`, keeping `UINT32_MAX >> (32 - limit)` at L213 well-defined in C89 [GRV-086326].
- **32-bit `inv256` table verification and `divsteps_30_var` low-bit cancellation:** All 128 entries of `p521_modinv32_inv256` (`modinv32_impl.h:171-183`) satisfy `(2k + 1) * inv256[k] ≡ 255 (mod 256)`, matching low-bit cancellation across all 262,144 `(odd f, g, width 1..8)` pairs and matching the 64-bit 6-bit (`modinv64_impl.h:254,329`; 196,608 checks, widths `1..6`) and 4-bit (`L264-265,335-336`; 131,072 checks, widths `1..4`) multiplier expressions at overlapping widths [GRV-086258]. At `modinv32_impl.h:211-218`, `m = (UINT32_MAX >> (32 - limit)) & 255U = 2^t - 1` (`t = min(limit, 8)` for `limit ∈ [1, 30]`), `f` remains odd through the optional `eta < 0` swap, `w = (uint16_t)((g * inv256[(f >> 1) & 127]) & m) <= 255` casts losslessly to `uint16_t`, and `uint32_t` wrap in `g += f * w` preserves `(g & m) == 0` (262,144 exhaustive low-8-bit + 200,000 full-`uint32` random cases: 0 failures; for `limit > 8`, remaining zeros are consumed by the next `ctz`) [GRV-086327].
- **32-bit `posdivsteps_30_var` `±2^30` determinant and transient-fault behavior:** In `p521_modinv32_posdivsteps_30_var` (`modinv32_impl.h:231-286`), the `eta < 0` branch intentionally performs a plain row swap without negation (keeping `f, g` positive for Jacobi reciprocity), yielding legitimate determinant `(-1)^swaps * 2^30` (`L282-283` accepts `±2^30`). Transient-fault note (not a fault-free defect; `p521_jacobi32_maybe_var` -> `p521_fe_impl_is_square_var` is test-only at this pin): dropping only the three exchange assignments (L263-265) while `eta = -eta` and the `jac` toggle (L262) execute—or dropping only L262—inverted the Legendre symbol in `28/120` random P-521 trials while all `VERIFY_CHECK`s passed and `det` remained `±2^30`, whereas skipping the whole `eta < 0` block leaves `limit <= 0`, tripping `VERIFY_CHECK(limit > 0)` at L269 (and shift UB in release) [GRV-086189].
- **32-bit `normalize_30` exact-alias safety and unreachability of `d = -modulus` / `(d = 0, f = -1)`:** `p521_modinv32_normalize_30` (`modinv32_impl.h:59-105`) copies all 18 limbs of `r->v` into local `v[18]` at L75 before the only non-`VERIFY` reads of `modinfo->modulus` at L78 and L91, and writes through `r` only at L98-101, avoiding read-after-write corruption under exact `r == &modinfo->modulus` aliasing (confirmed in aliased emulation + 5,000 valid inputs in `(-2*modulus, modulus)`); aliasing is unreachable in-tree because both static callers (`p521_modinv32` L430, `p521_modinv32_var` L492) pass stack-local `&d` and `static const` `p521_const_modinfo_fe`/`scalar` (and L72 `VERIFY` rejects `r == modulus`) [GRV-086330]. Under the `[0, modulus)` precondition (`modinv32.h:29-34`, both moduli `p` and `n` prime, enforced by `p521_scalar_verify` and field normalization), neither `p521_modinv32` nor `p521_modinv32_var` can reach `normalize_30` with `d = -modulus` or `(d = 0, f = -1)`: `x = 0` keeps the `g = 0` matrix `(2^30, 0, 0, 1)` and ends at `(d = 0, f = modulus, g = 0)`, whereas every `0 < x < modulus` ends at `f = ±1, g = 0`, where `d * x ≡ ±1 (mod modulus)` excludes both boundaries (corroborated across 1,848 states, plus out-of-contract `x = modulus` -> `d = 1, f = modulus`). The first conditional add at L77 remains live for ordinary negative coefficients (e.g., `x = n - 1` -> `d = -1, f = +1`) [GRV-086334].

### `SHRINCS/shrincs-bip` (`PIN-R4-bip-impl`, commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, `impl/shrincs.py`)

- **Reference `hmac_sha256` key-length boundary (`<= 64` bytes RFC 2104; 65 bytes rejected):** In `impl/shrincs.py:383-395` (blob `414ed01c`, byte-identical to `PIN-R1-bip-impl`), `hmac_sha256(key: Bytes[:64], ...)` agrees with RFC 2104 for keys of `1..64` bytes (zero-padding to 64 bytes; at 64 bytes `zeros(0)` leaves the key unchanged) and rejects a 65-byte key at L393 via `zeros(-1)`, whose `assert n >= 0` (`L31-34`) raises `AssertionError` before either SHA-256 call runs (caveat from prior `GRV-002812`: Python `assert` statements are stripped under `-O`, though `xor` at L54-61 also uses `assert`). The only in-file callers pass fixed 16-byte (`PRF_msg_sl` L563, L581) and 64-byte (`PRF_msg_sf` L584, L606: `sk_prf` + 48×`0xFF`) keys (`already-known`) [GRV-113099].
- **Reference `base_2b` work and byte-read bound independent of oversized inputs:** In `impl/shrincs.py:63-96`, `base_2b(x, b, out_len)` executes exactly `out_len` outer steps (L86) and reads exactly `ceil(out_len * b / 8)` bytes by index (or zero once `j >= len(x)`, L88), with neither loop bound using `len(x)` and accumulator kept below `2^(b+7)` (L92-94). Trailing bytes past `ceil(out_len * b / 8)` are never indexed, sliced, or copied, bounding work to `O(out_len * ceil(b / 8))` regardless of input length (confirmed on caller pairs `(4,32)->16`, `(4,3)->2`, `(13,10)->17`, `(4,16)->8`, `(13,1)->2`) (`already-known`) [GRV-113162].

## Unverified boundaries

- **Rejected member graveyard records (`3` records excluded from `## Verified invariants`):**
  - **[GRV-086147] (`rejected`, `null-result`, `claim-survived`):** Claimed universally that `p521_fe_negate_unchecked` (`m <= 31`) and `p521_fe_add` (`r->magnitude + a->magnitude <= 32`) prevent 64-bit limb wrap on every `VERIFY`-valid sum (`<= 2*32*M = 2^64 - 64`). Overturned by `MIS-002903` and non-member accepted `FND-144760` (`informational`, `discrepancy`; see canonical non-member accepted `FND-122443`, `low`, `discrepancy`, and duplicate `FND-144349`): `p521_fe_verify` (`field_impl.h:72-75`) allows `normalized == 1` with `magnitude == 0` while `p521_fe_impl_verify` (`field_9x58_impl.h:19-26`) uses multiplier `normalized ? 1 : 2*magnitude = 1`, admitting nonzero limbs up to `2^58 - 1`; adding such an element to `get_bounds(32)` passes `32 + 0 <= 32` and silently wraps `uint64_t`.
  - **[GRV-086243] (`rejected`, `null-result`, `claim-survived`):** Claimed the pinned `libsecp521r1` tree contains no hash-to-curve or map-to-curve function, that `p521_shake256_v4_*` appears only in ECDH and Silent Payments, and that `p521_modinv64_divsteps_62_var` inverts only field elements modulo `p` (not scalars modulo `n`). Directly contradicted at commit `5576d1da`: (a) `p521/src/modules/ellsq/main_impl.h:49-104` implements RFC 9380 §6.6.2 Simplified SWU map-to-curve `p521_ellsq_sswu_var` (also verified by accepted member [GRV-086236], calling `p521_fe_inv_var` at L74), and (b) `p521_scalar_inverse_var` (`p521/src/scalar_impl.h:393-400`) calls `p521_modinv64_var` (and thus `p521_modinv64_divsteps_62_var`) modulo scalar group order `n` (`p521_const_modinfo_scalar`), parallel to non-member accepted `FND-131462` (`informational`, `discrepancy`) on `p521_modinv32`/`p521_modinv32_var`.
  - **[GRV-086302] (`rejected`, `null-result`, `claim-survived`):** Observed that `p521_modinv32_var` (`modinv32_impl.h:439-494`) returns without clearing locals `d, e, f, g, t` (unlike `p521_modinv32` at L432-436) and claimed no secret key, nonce, or blinding factor reaches it on `WIDEMUL_INT64` builds while treating `p521_eckey_pubkey_tweak_add` (`eckey_impl.h:111-122`, which calls `p521_ecmult` and `p521_ge_set_gej_var` -> `p521_fe_inv_var` -> `p521_modinv32_var` on a Jacobian `Z` depending on the caller-supplied tweak) as intentionally variable-time. Its manifest state is `rejected` (`disputed` by designation), so its public-only reachability claim is excluded from `## Verified invariants`; whether any public API caller can pass a non-declassified tweak into `p521_eckey_pubkey_tweak_add` remains open (tracked in `follow_ups`).
- **Pending `in-review` finding and unclassified test-mutation sites ([FND-176243]):** [FND-176243] awaits peer review. Within its scope, three sites remain unclassified: `tests.c:187` (`add` behind `half` on random operand), `tests.c:208` (`negate` on random operand, conditional on generator normalization), and indirect `p521_fe_mul_int` execution across 10 `group_impl.h` and 5 `ecmult_impl.h` call sites (plus ambiguous mutation `m*k - 1` vs `m*(k - 1)`), as well as full-test (beyond immediate-check) survival (tracked in `follow_ups`).
- **Header-ordering, generator-maintenance, and cross-build VERIFY boundaries:**
  - Direct inclusion of `field_21x25.h` before `util.h` (potentially locking the `9x58` else-branch of `curves/secp521r1.h:9`) and `modinv32.h`'s lack of a `SECP256K1_WIDEMUL_INT64` compile-error guard symmetric with `modinv64.h:13-15` remain unchecked [GRV-086209].
  - `p521/src/modules/ellsq/main_impl.h` uses hand-written `P521_ELLSQ_INV3_LIMBS` (outside `check_repro.sh` regeneration) while leaving generated `P521_SWU_EXC_X_LIMBS` and `P521_B_DIV_3_LIMBS` unused [GRV-086236].
  - Whether all generated `p521_ge_storage` tables satisfy `top_word <= 0x1ff` and whether 9x58 `p521_fe_impl_verify` rejects the all-ones residue-0 storage pattern identically to 21x25 `field_21x25_impl.h:28` remain open [GRV-086182].
  - Shifted partial `r`/`modinfo` overlap in `p521_modinv32_normalize_30` (`v[18]`) and `p521_modinv32_mul_cmp_30` with `factor = -2` remain open [GRV-086330], as does whether `p521_modinv64_posdivsteps_62_var` exhibits the same dropped-exchange Jacobi inversion under green `VERIFY` checks as `posdivsteps_30_var` [GRV-086189].
- **Compiler, C++, optimization-level, and hardware-timing boundaries:**
  - Constant-time codegen for `p521_modinv32_divsteps_30`, `p521_modinv64_divsteps_59`, `p521_modinv64_normalize_62`, and `p521_modinv32_normalize_30` across GCC `-O0/-Og/-Os` (cf. non-member accepted `FND-119695` on `p521_scalar_cond_negate`), C++ integer promotions/volatile semantics on `divsteps_30`, 32-bit embedded targets lacking 64-bit barrel shifters, and CPU instruction latency (`PSTATE.DIT`/`DOITM` absent) remain outside static C-level verification [GRV-086214] [GRV-086269] [GRV-086282] [GRV-086292] [GRV-086293].
  - GNU GCC lowering of 9x58 `p521_fe_impl_normalize_weak` (`t0..t8`) and non-Apple-Clang C89 32-character internal-identifier compliance were not measured [GRV-086264] [GRV-086340].
  - Release-build caller magnitude discipline (`VERIFY_CHECK` compiled out) for unequal magnitude-8 operand pairs in 9x58 `INT128_STRUCT` mul/sqr and non-`VERIFY` callers across the full tree was not exhaustively audited by the generator-bound checks [GRV-086119] [GRV-086127] [GRV-086164].
