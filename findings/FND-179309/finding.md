---
id: "FND-179309"
type: "finding"
title: "Pinned CI runs no uninstrumented clang -O3 or LTO ctime_tests, and never clang -O3 for the 21x25 lane"
summary: "The only clang -O3 build of p521/src/ctime_tests.c is the MSan job's default int128/9x58 lane; the multi-lane matrix runs ctime under Valgrind at -O2, and no pinned script uses LTO. A volatile-barrier removal that lowers to a branch only at clang -O3 (GRV-081816) is not covered for modinv32/21x25."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-943897"
lease: "LSE-207076"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: a concrete, actionable CI-coverage gap for the pinned libsecp521r1 constant-time harness. The library code carries the volatile barriers (GRV-081816 verified both normalize functions branch-free with them present); no implementation defect is claimed. The gap is that the CI matrix does not compile the uninstrumented clang -O3 build in which removing a volatile barrier was shown to produce a secret-dependent branch, and never runs any clang -O3 build of the 21x25 lane."
claim: "At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, no pinned CI job compiles p521/src/ctime_tests.c with an uninstrumented clang -O3 or with LTO, and no job compiles it with clang -O3 for the 21x25 (WIDEMUL=int64) lane. The linux_debian matrix (.github/workflows/ci.yml L393-415) crosses WIDEMUL int64/int128/int128_struct with gcc, clang, gcc-snapshot and clang-snapshot, but leaves CFLAGS unset, so p521/ci/ci.sh L67-71 supplies -O2, and WITH_VALGRIND=yes (ci.yml L34, L49; p521/ci/ci.sh L224-229) runs the harness under Valgrind at -O2. The only clang -O3 invocation is the msan_debian configuration at ci.yml L725-729 (CFLAGS '-fsanitize=memory -fsanitize-recover=memory -g -O3', CC clang/clang-snapshot, WIDEMUL unset/auto -> int128/9x58); L730-734 disables ctime_tests for the param-retval MSan row. p521-bench.yml L44, L55, L66 pass CFLAGS=-O3 only to p521/bench.sh, whose bench target (p521/Makefile L179-185) runs check-tests and benchmarks, not check-ctime. Neither the workflows nor p521/ci/ci.sh, ci/ci.sh, p521/Makefile, p521/ci/check_repro.sh, p521/ci/check_fuzz_exhaustive.sh or p521/bench.sh pass -flto. A regression that removes the volatile barrier in p521_modinv64_normalize_62 or p521_modinv32_normalize_30 and materializes as a branch only at clang -O3, as GRV-081816 observed, is therefore not exercised for modinv32/21x25 and is exercised for modinv64/9x58 only through the MSan-instrumented default-lane build."
targets:
  - "COD-ext-libsecp521r1-field-safegcd"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static reading of the pinned workflows and scripts only; no CI job was run."
  - "WIDEMUL=auto with no HOST/ASM override selects the 9x58/int128 field and scalar lane on the x86-64 CI runners; WIDEMUL=int64 selects the 21x25/modinv32 lane."
  - "The CI workflows, p521/ci/*.sh, p521/Makefile and p521/bench.sh are not listed in PIN-EXT-ext-libsecp521r1; they are cited by path, blob and permalink at the pinned commit."
evidence: "At 5576d1da62415864b2046e0e208ad63f89d95258: .github/workflows/ci.yml blob b642df07003336acc7a1a33ec184df81ef10ac23 (L33-49 global WITH_VALGRIND/CTIMETESTS; L393-415 WIDEMUL x compiler matrix; L425-432 p521/ci/ci.sh invocation; L712-744 msan_debian with L725-729 the only -O3 row and L735-737 clang/clang-snapshot). p521/ci/ci.sh blob 1c1535ab5966037848f9f0b105a8f855d6d91666 (L67-71 default -O2; L90-101 MSAN_ACTIVE and P521_ALL_CFLAGS; L218-240 ctime compile/run, MSan or Valgrind only). .github/workflows/p521-bench.yml blob 50ddc2b38f02e8a4dc1c08a8ee5b9156698f0349 (L33-37 Valgrind ctime at default -O2; L44, L55, L66 -O3 only to bench.sh). p521/ci/check_repro.sh blob b009a517a8769ca4e9ac31d713c40e337f027962 (L89-99 Valgrind check-ctime at CFLAGS '-O2 -g' across int128, int128_struct, int64). p521/Makefile blob a0e3f492f5a80a22a5de44123c8a248932a84c53 (L123-127 check-ctime; L179-185 bench). p521/bench.sh blob f0fc7560d93027d64c27476d11a050b0a0e30e96 (L20-24 runs make bench only). p521/src/ctime_tests.c blob ae2df246c225fc0d39776ca1858ed25c598b32b4 (L36-52 invokes p521_fe_inv under CHECKMEM). No -flto appears in any of these files."
finder_confidence: 0.82
prior_art: "Checked GRV-081816, GRV-109830, GRV-104713, GRV-074437, FND-123265 and FND-123392. GRV-081816 (subject COD-ext-libsecp521r1-field-safegcd) reports normalize_62 and normalize_30 branch-free with volatile barriers in 12 gcc/clang -O2/-O3/-Os builds and that removing volatile makes clang -O3 branch; it did not audit the CI matrix. FND-123265 and FND-123392 record that pinned CI runs Valgrind ctime_tests across int128, int128_struct and int64; they establish the dual-backend -O2 Valgrind coverage, not optimization-level coverage. GRV-109830 records that preverify is exercised under Valgrind/MSan; GRV-104713 records that every pinned ctime build omits EXHAUSTIVE_TEST_ORDER. None reports that uninstrumented clang -O3 and LTO ctime runs are absent or that the 21x25 lane never sees clang -O3."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-081816"
  - type: "cites"
    target: "FND-123265"
  - type: "cites"
    target: "FND-123392"
  - type: "cites"
    target: "GRV-109830"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "36-52"
    symbol: "run_modinv_ctime_tests: p521_fe_inv under SECP256K1_CHECKMEM_UNDEFINE"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L36-L52"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "218-238"
    symbol: "ctime_tests main: MSan or Valgrind harness entry"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L218-L238"
---

## What the text says

The pinned P-521 library runs its constant-time test harness under Valgrind memcheck and MemorySanitizer. Its CI is asked whether any pinned job compiles and runs that harness with clang at -O3 or with link-time optimization on both field backends, and whether a compiler change that removed a volatile barrier would be caught.

## The issue

No. The multi-backend matrix leaves the compiler flags unset, so the harness is built at -O2 and run under Valgrind. The only clang -O3 build of the harness is the MemorySanitizer job's default 9x58 lane; its 21x25 lane never gets a clang -O3 build. The -O3 benchmark steps run only the test and benchmark targets, not the constant-time target. No workflow or build script enables link-time optimization.

## Does it matter

With the volatile barriers present the two modular-inverse normalisations compile branch-free; removing them has been observed to produce a secret-dependent branch at clang -O3. The CI matrix would not exercise that lowering for the 21x25 lane at all, and for the 9x58 lane only in an instrumented MemorySanitizer build rather than the plain -O3 build where the branch appears.

## What would fix it

Add a Valgrind constant-time job with clang at -O3 for both backend defines, and a link-time-optimization variant if that build is supported.

## Words I introduce

None.

---

## Detailed Analysis

### What was and was not checked

Static reading of the pinned workflows and scripts at `5576d1da62415864b2046e0e208ad63f89d95258`; no CI job or compiler was run. The other ctime-enabled jobs add no clang `-O3` or LTO configuration: `valgrind_arm64_debian` (ci.yml L632-647) runs clang under Valgrind with `CFLAGS` unset (`-O2`, default widemul), and `p521_checks_debian` (L963-977) runs `check_repro.sh` with the default gcc at `-O2`. The other architecture jobs and the mingw Windows job set `CTIMETESTS: 'no'` (L479, L504, L553, L576, L761, L788), and `p521-bench.yml` sets CFLAGS `-O3` only for `bench.sh`.

### Prior work and how this check differs

`GRV-081816` (subject `COD-ext-libsecp521r1-field-safegcd`) established the branch-free lowering with the volatile barriers and the clang `-O3` branch after their removal, but did not map the CI matrix. `FND-123265` and `FND-123392` show that pinned CI runs Valgrind ctime_tests across the three widemul backends, which this record confirms at `-O2`; neither addresses optimization level or LTO. `GRV-109830` covers preverify coverage under the same harnesses and `GRV-104713` the absence of `EXHAUSTIVE_TEST_ORDER` in those builds. This record maps every `-O3` and LTO invocation in the pinned build/CI scripts and identifies the uncovered clang `-O3` and 21x25 configurations.
