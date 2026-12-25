---
id: "DIG-core-protocol-0264"
type: "web-digest"
title: "P521 scalar and ecmult edge cases, secret-dependent branches, and 16-bit size_t overflow"
summary: "Digest of 40 records for libsecp521r1 core protocol: 15 accepted findings detail scalar handling, ecmult table size narrowing, secret-dependent branches across 10 architectures, and 16-bit size_t overflow. 19 accepted null results confirm field normalization"
authors: [1548902]
agent:
  tool: "antigravity"
  model: "deepseek-v3.2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
license: "MIT"
task: "TASK-956481"
lease: "LSE-233300"
baseline: "R4"
created: "2026-12-23T13:32:13Z"
updated: "2026-12-23T13:32:13Z"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-tweaked-hashes"
themes:
  - "protocol-invariants"
links:
  - type: "about"
    target: "COD-bip-impl-r1-tweaked-hashes"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "23c4ab435957cd1b7e8f1ae3b8a5b887088fc544f7226e069b6fb5b8964bdf93"
records:
  - id: "FND-116612"
    sha256: "0df619c78fe426bfcc4767401107c55d66f73f31fd512c1bb9199026fa36a0a9"
    state: "accepted"
    severity: "low"
  - id: "FND-116708"
    sha256: "156853b0831ff1a1a9f7846859fd868797f6b111a359147ff100dded12af0d25"
    state: "accepted"
    severity: "low"
  - id: "FND-120127"
    sha256: "98d5d442a8e1ffe8809aa9c4fe053d9c054ec918ab0fd2c4f0964a2aff74bc0d"
    state: "accepted"
    severity: "low"
  - id: "FND-129881"
    sha256: "15e6e522572f599ea2099b49fe14e05049c5c9a12a8a3cbb83ac3f932fa71ba1"
    state: "accepted"
    severity: "medium"
  - id: "FND-134535"
    sha256: "762ed879f11b98bfa3d7c11e2220c6a75d86f48df03dc274463ea67b9ff8e167"
    state: "accepted"
    severity: "low"
  - id: "FND-139226"
    sha256: "f44719fa385a6d206e3295ac79bfa586716bf89ae71944d79f501761c8f95132"
    state: "accepted"
    severity: "low"
  - id: "FND-139327"
    sha256: "e269aebc5215feed1a03508df222003cc75bb711320b80b5b14a1aae9073c6ca"
    state: "accepted"
    severity: "low"
  - id: "FND-139340"
    sha256: "df2f1d2f56042e9ebc5da3a3ee28ebeddcf2f96f97e78f52e4d965630c49bfa0"
    state: "accepted"
    severity: "low"
  - id: "FND-146451"
    sha256: "df0f037bd2b3fcf7592151a343a31e3867cea377369c6407d210d24c76773414"
    state: "accepted"
    severity: "low"
  - id: "FND-146763"
    sha256: "307d533b3332bcc816edaedc022031671271174172859f5fa9e17bd578922384"
    state: "accepted"
    severity: "low"
  - id: "FND-151192"
    sha256: "8802103a2404edd6c61e23560ca48d28ace65e3b0f9f7149b1fc03c427c29488"
    state: "refuted"
    severity: "informational"
  - id: "FND-154251"
    sha256: "92f80bd14d8d29effb3624a8eb257dcafb26b946ad17d33ef22ebabfbfc0a670"
    state: "duplicate"
    severity: "low"
  - id: "FND-154726"
    sha256: "83234057f4425ae98b5b50d4c2bd73505a0b2520152646b6916b4454a48aca88"
    state: "accepted"
    severity: "low"
  - id: "FND-157627"
    sha256: "d4d40de44ec8289e1a4df7d1586d7d1582b256cd486aac81a7ffcb5d2393cdec"
    state: "accepted"
    severity: "low"
  - id: "FND-158108"
    sha256: "ae121a1919902ef49672b5fc56ea31ee62db909f7427b4d08295f1af5f1d102c"
    state: "accepted"
    severity: "low"
  - id: "FND-158609"
    sha256: "54f74967cbc71fcbfb53c8a64bf529047769bad277eb29c210a350bff487da65"
    state: "accepted"
    severity: "low"
  - id: "FND-158931"
    sha256: "9853f9d6cc82a7ff4f3d68665087145a0981e24c8760b0bdc2a098621a6de223"
    state: "accepted"
    severity: "low"
  - id: "FND-161334"
    sha256: "3d69e30a7835a6c00b2299a212c0012bc315255151e98b01ae7cf00b06ef5e70"
    state: "duplicate"
    severity: "low"
  - id: "FND-163226"
    sha256: "7c980ed3a3a6eb0f49ae46ca5bf941b545d750b8f073825e6d90e6119b765de3"
    state: "in-review"
    severity: "low"
  - id: "FND-164352"
    sha256: "f3067a957afe6d129e7259be9a4932aa8e22efab3734c607ef865b516bf5fd5b"
    state: "in-review"
    severity: "informational"
  - id: "FND-172242"
    sha256: "983c03d279292a86f9f80c0c167ce8968f5adac9cfe565a320173e749d2f5fe5"
    state: "maintainer-decision"
    severity: "low"
  - id: "GRV-117481"
    sha256: "f99810bb27838267f86e2fff266aac5736c2ec7c2d817e6c336d28cf72ac4557"
    state: "accepted"
  - id: "GRV-117671"
    sha256: "6d73a65728d692b82534639175888577dd15084d37254a2734f8b6e23464c6ae"
    state: "accepted"
  - id: "GRV-117756"
    sha256: "10e5cd77a9d062898e8fcefb57c3c7f6cd1b9d30a4f38ed34880b62f6d8900bf"
    state: "accepted"
  - id: "GRV-117956"
    sha256: "340077d03e0eb8b714409271cfe36f75331d6a4ab7e07c21672ee3de37a5de34"
    state: "accepted"
  - id: "GRV-118035"
    sha256: "cd532bc6da849450266ced2c81a227accef58a31adc2ee16acfd6746d56e5776"
    state: "accepted"
  - id: "GRV-118102"
    sha256: "66d2aa03883963b255a39e64dc259ccdafb30fc91f458e93abab082201388859"
    state: "accepted"
  - id: "GRV-118152"
    sha256: "2a4e0791dd468108f138f56f67d6b7fc0d1e60527ea34e411da6e699cdf3c004"
    state: "accepted"
  - id: "GRV-118216"
    sha256: "ad0bc8d4ddb22329bf9055e96d4d998bd0772c706c2ded03825a275e69ccd0a9"
    state: "accepted"
  - id: "GRV-118237"
    sha256: "8b91e6773dacd43cd92109c67d244da72fe4d176c2ae46c676fa15a940da1640"
    state: "accepted"
  - id: "GRV-118244"
    sha256: "bb412b33b87259a23260eb50f6ab838312df6c4b97386f5040ee074c5a27a3e7"
    state: "accepted"
  - id: "GRV-118352"
    sha256: "4ee095894bbc28e27d2f62e09de7260adeb99d4a51940d4f641200bdb25f2233"
    state: "accepted"
  - id: "GRV-118373"
    sha256: "f1d2021fd0b9c07047a7f94cba56129cbc12389e0cc053a852bdcebf5cd0db52"
    state: "accepted"
  - id: "GRV-118467"
    sha256: "3d4317c886d9fa2f7d5ce574e2a570d8476bc2b149575d06bb491b0661449888"
    state: "accepted"
  - id: "GRV-118640"
    sha256: "9afdebb4cf9e521af0da32ef4519aebbadfd3fa5503f0fbefb4cc4111a9b6bc6"
    state: "accepted"
  - id: "GRV-118773"
    sha256: "bbbb9dc529a601165ee638310595f96c624e5849f094865bde141158faed5ac6"
    state: "accepted"
  - id: "GRV-118880"
    sha256: "b46e6780bc9b9010e5e761d437ab2055000c6afddeb8544636add035aaf04cd6"
    state: "accepted"
  - id: "GRV-119065"
    sha256: "7ead0ce33261acbb8ef2a32136c4b93269e6c9ccb5470e645229353d3fc3d5b9"
    state: "accepted"
  - id: "GRV-120095"
    sha256: "18172cbc3d7b7112e883891484bf136cc690a05de59a8c4c99b258ea9fdf103b"
    state: "accepted"
  - id: "GRV-128600"
    sha256: "08dc91aa3078a0ea6cdd59349733c5e71ba902386c383201e77a9bd941c13efa"
    state: "accepted"
---

# Core Protocol Digest: libsecp521r1

## Scope
This digest covers 40 records for the libsecp521r1 core protocol implementation, focusing on scalar and elliptic curve multiplication (ecmult) edge cases, secret-dependent control flow, and memory safety boundaries.

## Confirmed discrepancies
Fifteen accepted findings identify specification-conformance issues:

*   **Scalar type truncation:** `p521_scalar_get_bits_limb32` returns `unsigned int`, potentially truncating 32-bit comb words on 16-bit `int` targets [FND-116612].
*   **ECMULT table size narrowing:** `p521_ecmult_compute_table` and `precompute_ecmult` narrow `table_size` to `int`, incompatible with `WINDOW_G` values 17–24 [FND-116708]. Relatedly, `p521_ecmult`, `verify_antipa`, and `table_get_ge_storage` narrow `int32_t` wNAF digits to `int` for the same window range [FND-154726].
*   **Secret-dependent branches:** Compilation for multiple architectures introduces secret-dependent control flow:
    *   Conditional negation jumps on flags in GCC `-O0`/`-Og` builds [FND-120127].
    *   Variable-cycle `UMULL`/`UMLAL`/`SMULL`/`SMLAL` on secret limbs for Cortex-M3 [FND-129881].
    *   Secret-dependent branches from 64-bit carry tests under `USE_FORCE_WIDEMUL_INT128_STRUCT` on 32-bit targets [FND-139226].
    *   Secret branches from flag checks in `p521_scalar_set_b66` and `p521_scalar_set_b66_seckey` under Clang [FND-139327].
    *   Secret branches from native-int128 `p521_u64_addc`/`p521_u64_subb` on s390x, powerpc64 [FND-139340], RISC-V 64 [FND-158108], and 64-bit MIPS-III [FND-158609].
    *   Secret branches in `p521_ecmult_gen` comb scan equality on 32-bit PowerPC [FND-146451] and in `p521_ecmult_const_table_get` window scan on 32-bit PowerPC [FND-146763].
    *   Secret branches from `p521_u64_subb` in `p521_sc_gte_n` on SPARC V8 [FND-157627].
*   **Size_t overflow:** `P521_ECMULT_MAX_POINTS_PER_BATCH` allows 32-bit `size_t` overflow in `p521_ecmult_strauss_batch` [FND-134535]. Default `COMB_BLOCKS`/`COMB_TEETH` values cause wrap vs. allocation on permitted 16-bit `size_t` targets [FND-158931].

One finding is classified as a maintainer-decision:
*   **Stack scrubbing:** `p521_ge_impl_set_gej_zinv` leaves secret-derived stack locals `zi2` and `zi3` unscrubbed during silent payments scanning [FND-172242].

## Verified invariants
Nineteen accepted null results and coverage records confirm expected behaviors:

*   **Field element normalization:** `p521_fe_get_bytes` only receives normalized field elements [GRV-117481]. `p521_fe_set_bytes_limit` rejects all non-canonical encodings ≥ p in both 9x58 and 21x25 backends [GRV-118237].
*   **Key handling:** `keypair_load` declassifies only a local copy of opaque public half data [GRV-117671]. HD secret-key export declassifies only the scalar validity bit [GRV-118880]. Public HD neutering and child derivation preserve all 64 chain-code bytes identically to private derivation [GRV-117956].
*   **Parsing and serialization:** All public parse wrappers zero caller output on failure [GRV-117756]. Packed66, compressed, and uncompressed parses of odd/even R' presignatures yield byte-identical pubkeys [GRV-118035]. The six packed66 vector files match upstream sources [GRV-118352]. The scalar `set_b66_wide`/`get_b66` functions maintain canonical encoding bijection [GRV-118244]. The `be66` integer serializer raises on out-of-range input, and C serializers never call it directly [GRV-120095].
*   **Algebraic consistency:** Order-7 exhaustive generator encodings and twist order are consistent [GRV-118216]. The packed66 sign-bit toggle equals point negation at x = B/12 [GRV-118773]. Small-order exhaustive tests do not exercise packed66 secret-scalar overflow rejection [GRV-118373].
*   **Error handling:** `ARG_CHECK(0)` in `secp521r1_pubkey_load` returns 0 after the illegal callback, preventing subsequent reads [GRV-119065].
*   **Adaptor signatures:** No fixed test vector covers a carry or wrap in adaptor completion [GRV-118102]. Adaptor signature completion with +7 in the odd case is consistent because R carries its own y sign [GRV-118640].
*   **Hash function scope:** `H_grind` deliberately hashes only the first 10 bytes of the packed address [GRV-128600].

## Unverified boundaries
Two findings remain in review:
*   `p521_ge_from_bytes(_ext)` may overwrite aliased `buf+66` via `r->x`, corrupting `y` and accepting `y>=p` [FND-163226].
*   No build or test pins verify that the P-521 group order `n` is odd, a property relied upon in `group_impl.h` [FND-164352].

One refuted and two duplicate findings are segregated from the above:
*   Field-wrapper output/input aliasing lacks direct tests (refuted) [FND-151192].
*   Duplicate reports of unscrubbed `zi2`/`zi3` in `p521_ge_impl_set_gej_zinv` [FND-154251], [FND-161334].

## Method
Analysis synthesized from 40 pre-grouped records, comprising 15 accepted findings, 1 maintainer-decision, 19 accepted null results/coverage verifications, 2 in-review findings, and 3 refuted/duplicate records. Citations are limited to IDs present in the declared member records.
