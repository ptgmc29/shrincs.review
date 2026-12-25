---
id: "FND-196256"
type: "finding"
title: "Integer sanitizer checks on the P-521 subtree are suppressed only by a crypto/ path match"
summary: "At 99618baa the ASan+LSan+UBSan+integer job runs p521_tests, whose verify path executes intended unsigned wraps in modinv64_impl.h; the ubsan suppressions have no secp521r1 entry and the crypto/ entries match only because the wrapper's ../../secp521r1 include leaves src/crypto/ in the recorded path."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214-unrestricted"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-954687"
lease: "LSE-229456"
finding_type: "vector-gap"
claimed_severity: "informational"
claim: >-
  At bitcoin-hashstone/bitcoin 99618baa373ec6071356d464ae70a91950b965db
  (PIN-EXT-ext-hashstone-crypto), the 'ASan + LSan + UBSan + integer' CI job
  (.github/workflows/ci.yml L549-553, file-env ci/test/00_setup_env_native_asan.sh
  L26-36 with -DSANITIZERS=address,float-divide-by-zero,integer,undefined) runs the
  unit tests, and ctest runs p521_tests (src/test/CMakeLists.txt L80; ci/test/03_test_script.sh
  L180-188). p521_tests calls secp521r1_ec_pubkey_parse and secp521r1_schnorrsig_verify
  (src/test/p521_tests.cpp L55-62, L85), and the verify path reaches field inversion:
  p521_schnorr_verify_equation -> p521_ecmult_verify_antipa -> p521_fe_inv_var
  (p521_impl.h L925-945; ecmult_impl.h L445, L453, L460, L466) -> p521_fe_impl_inv_var
  (field_9x58_impl.h L437-444) -> p521_modinv64_var -> p521_modinv64_divsteps_62_var
  (modinv64_impl.h L540-557, L216). That divsteps loop performs intended unsigned
  wraparound on uint64_t values (modinv64_impl.h L244-246, L256, L267-271), so clang's
  -fsanitize=integer instruments and would report it. test/sanitizer_suppressions/ubsan
  names no secp521r1 entry (the subtree entries name secp256k1/, L15, L24, L27, L28, L36);
  the only entries that can match this code are the crypto/ entries at L53, L60, L63,
  L65 and L67. Those entries match only because the subtree is compiled exclusively
  through three wrapper files in src/crypto/p521 (src/crypto/p521/CMakeLists.txt L10-14)
  that include it as ../../secp521r1/... (secp521r1.c L6, precomputed_ecmult.c L6,
  precomputed_ecmult_gen.c L6): the preprocessor keeps the ../.. segments in the file
  name it records, so every subtree file's recorded path contains src/crypto/ and the
  string crypto/ matches. The suppression file is unchanged from the base commit
  885e9edab6b0 (same blob d2102f0d). The integer checks therefore do not report the
  P-521 subtree, and the silence rests entirely on that include spelling.
targets:
  - "COD-hashstone-pr6-p521-subtree"
  - "IMP-ext-libsecp521r1"
severity_argument: >-
  Informational row of policy/severity.yaml (severity-4): a concrete test-coverage
  defect. No runtime output is known to be wrong and the warning sites are intended
  wraparound, but the integer sanitizer job's checks on the P-521 subtree are suppressed
  through a path substring that names no P-521 file, so a future unintended unsigned
  overflow in this subtree would be ignored while the job stays green.
assumptions:
  - "Static reading only; no compiler, sanitizer or test was run and nothing was built."
  - "Cited files were fetched raw at 99618baa373ec6071356d464ae70a91950b965db and verified with git hash-object; the pin-listed ones match PIN-EXT-ext-hashstone-crypto."
  - "Clang was not available locally. The recorded file-name spelling of a relative include was checked with a gcc 13.3 preprocessor probe on a synthetic two-file tree in the scratch directory (not upstream code); the probe printed the including path with the ../.. segments preserved. Clang's file manager likewise records the path as spelled; this was not observed on clang in this run."
  - "UBSan matches suppression patterns as substrings of the reported file path or function name; the ubsan runtime prints the path the preprocessor recorded."
  - "The CI files (workflow, ci/test, test/sanitizer_suppressions/ubsan, test/with_sanitizer_env.py.in) are in the tree at the pin but not listed in the pin manifest, so they are cited by path, blob and permalink only."
evidence: >-
  Job and test wiring: .github/workflows/ci.yml (blob 73cfe96c) L527-528 map the matrix
  to RUN_UNIT_TESTS/RUN_FUNCTIONAL_TESTS, L549-553 define the ASan+LSan+UBSan+integer
  row with no override, ci/test/00_setup_env.sh (blob 32117433) L41, L67 default
  RUN_UNIT_TESTS=true and BUILD_TARGETS="all install", and
  ci/test/00_setup_env_native_asan.sh (blob 6ee61c29) L26-36 set clang with
  -DSANITIZERS=address,float-divide-by-zero,integer,undefined. ci/test/03_test_script.sh
  (blob f8e2b814) L180-188 run ctest with no filter through
  test/with_sanitizer_env.py.in (blob 04d8d45c) L30-31, which sets
  UBSAN_OPTIONS=suppressions=.../ubsan:...:halt_on_error=1. src/test/CMakeLists.txt
  (blob 8d20e937) L80 lists p521_tests.cpp. src/test/p521_tests.cpp (blob 7cad6dec)
  L55, L61-62, L85 call secp521r1_selftest, secp521r1_ec_pubkey_parse,
  secp521r1_schnorrsig_verify and P521Verify.
  Executed path with intended wraps: src/secp521r1/src/util.h (blob 3a8797de) L326-329
  select SECP256K1_WIDEMUL_INT128 when __SIZEOF_INT128__ is defined; field_impl.h
  (blob 9f6f1c1b) L13-14 then include field_9x58_impl.h. modules/schnorrsig/main_impl.h
  (blob 46a54c4e) L104-131 calls p521_schnorr_verify_equation. p521_impl.h (blob
  29479f18) L925-945 calls p521_scalar_half_gcd and p521_ecmult_verify_antipa.
  ecmult_impl.h (blob 83c543e6) L445, L453, L460, L466 call p521_fe_inv_var.
  field_9x58_impl.h (blob e98c2943) L437-444 calls p521_modinv64_var. modinv64_impl.h
  (blob bcf0dfaa) L540-557 calls p521_modinv64_divsteps_62_var (L216), whose loop
  keeps u, v, q, r, f, g as uint64_t values mod 2^64 and negates/multiplies them at
  L244-246 (g = -tmp; etc.), L256 (f * g * (f * f - 2)), L267 (-w * g) and L269-271
  (g += f * w; q += u * w; r += v * w). These are unsigned operations whose results
  wrap, which clang's -fsanitize=integer instruments as unsigned-integer-overflow.
  Suppressions: test/sanitizer_suppressions/ubsan (blob d2102f0d) has no line containing
  secp521r1 (grep count 0); secp256k1/ entries are at L15, L24, L27, L28, L36; the
  crypto/ entries are unsigned-integer-overflow:crypto/ (L53),
  implicit-integer-sign-change:crypto/ (L60), implicit-signed-integer-truncation:crypto/
  (L63), implicit-unsigned-integer-truncation:crypto/ (L65) and shift-base:crypto/
  (L67). The same blob d2102f0d is the file at base commit 885e9edab6b0.
  Include spelling: src/crypto/p521/CMakeLists.txt (blob 2bdebe8e) L10-14 lists
  secp521r1.c, precomputed_ecmult.c and precomputed_ecmult_gen.c; L15-20 add include
  directories under ${PROJECT_SOURCE_DIR}/src/secp521r1. secp521r1.c (blob bb8d5085)
  L6 is #include "../../secp521r1/p521/src/secp521r1.c"; precomputed_ecmult.c (blob
  5e2e557a) L6 and precomputed_ecmult_gen.c (blob 4b4bea6e) L6 include their subtree
  files the same way. src/CMakeLists.txt (blob 0da8898c) L65-66 adds only crypto and
  crypto/p521; no other target compiles src/secp521r1. A gcc 13.3 -c of a synthetic
  src/crypto/p521/wrapper.c including ../../secp521r1/p521/src/amalg.c which includes
  "impl.h" printed the diagnostic path as
  .../src/crypto/p521/../../secp521r1/p521/src/impl.h, i.e. with the ../.. segments
  and the crypto/ substring kept.
finder_confidence: 0.8
prior_art: >-
  MCP duplicate_check returned duplicate=false (nearest GRV-123633's follow-up lead at
  0.273). GRV-123633 (parent) recorded the lines GRV-114496 found and noted the
  suppression file names secp256k1/ and crypto/ but not secp521r1/, leaving the path
  match unobserved; this record reads the wrapper include, the suppression list and the
  executed verify path and states the path match and its fragility. GRV-114496
  modelled the wraps in field_9x58_impl.h and modinv64_impl.h in the standalone
  libsecp521r1 tree and required suppressions first; this record concerns the Bitcoin
  tree's suppression list and the include spelling that makes it apply. GRV-126208
  established that the same CI row runs unit tests (for shrincs_tests); this record
  uses that wiring for p521_tests. No record found names the crypto/ path match.
pins:
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/p521/secp521r1.c"
    blob: "bb8d50858bae17084c5aa35c0eaaf6c5d8e9c1ac"
    lines: "1-6"
    symbol: "wrapper includes ../../secp521r1/p521/src/secp521r1.c"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/p521/secp521r1.c#L1-L6"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/p521/CMakeLists.txt"
    blob: "2bdebe8e35b63e82f15647707bbd60534b6ddf07"
    lines: "10-20"
    symbol: "bitcoin_p521 object library sources and include dirs"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/p521/CMakeLists.txt#L10-L20"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/p521/src/ecmult_impl.h"
    blob: "83c543e62a4e69a04a1954d4d6976d0a23fe6f7d"
    lines: "440-450"
    symbol: "p521_ecmult_verify_antipa batch inversion calls p521_fe_inv_var"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/ecmult_impl.h#L440-L450"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/p521/src/field_9x58_impl.h"
    blob: "e98c29436a50baeb7e472f5f58f155980d5a95e2"
    lines: "437-444"
    symbol: "p521_fe_impl_inv_var calls p521_modinv64_var"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/field_9x58_impl.h#L437-L444"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/p521/src/modinv64_impl.h"
    blob: "bcf0dfaaf658ca77b582b7ae508736de92e7db39"
    lines: "240-271"
    symbol: "p521_modinv64_divsteps_62_var intended unsigned wraps"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/modinv64_impl.h#L240-L271"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "323-329"
    symbol: "SECP256K1_WIDEMUL_INT128 when __SIZEOF_INT128__"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/src/util.h#L323-L329"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/CMakeLists.txt"
    blob: "8d20e9372b1f93f8d1d6febe1ba8ed96f0364ea2"
    lines: "79-81"
    symbol: "p521_tests.cpp in test_bitcoin sources"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/CMakeLists.txt#L79-L81"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/p521_tests.cpp"
    blob: "7cad6decf9adeb81ee9fb2b99a84af7844a0ea98"
    lines: "53-65"
    symbol: "library_vectors calls selftest, pubkey_parse and schnorrsig_verify"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/p521_tests.cpp#L53-L65"
evidence_receipts:
  - claim: "The ASan+LSan+UBSan+integer row runs the unit tests with -fsanitize=integer and a UBSan suppression file."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read of the workflow, ci env and ci script files (not pin-listed); no job was run."
  - claim: "p521_tests is part of test_bitcoin and calls the library parser and verifier."
    pin_index: 7
    method: "source"
    result: "supports"
    limitations: "Static read of src/test/CMakeLists.txt L80 and p521_tests.cpp; ctest registration from the add_boost_test regex not re-run."
  - claim: "The verify path reaches p521_modinv64_var and its divsteps loop uses intended unsigned wraparound."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Static read of the call chain; no instrumentation or execution."
  - claim: "The ubsan suppression list has no secp521r1 entry; crypto/ entries cover the five integer check families."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Static read and grep of the suppression file (not pin-listed); blob matches the base commit."
  - claim: "The subtree is compiled only through src/crypto/p521 wrappers with a ../../secp521r1 include spelling."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read of the three wrappers and src/CMakeLists.txt; no configure run."
  - claim: "The preprocessor keeps the ../.. segments in the recorded file name."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "gcc 13.3 on a synthetic two-file tree in the scratch directory; clang was not available and no upstream code was compiled."
links:
  - type: "about"
    target: "COD-hashstone-pr6-p521-subtree"
  - type: "cites"
    target: "GRV-123633"
    note: "Parent record; it noted the suppression file names secp256k1/ and crypto/ but not secp521r1/ and left the include-path match unobserved; this record states the path match."
  - type: "cites"
    target: "GRV-114496"
    note: "Prior model of the 9x58 and 21x25 wraps and the list of functions needing suppression; this record covers the Bitcoin tree suppression list and how it matches."
  - type: "cites"
    target: "GRV-126208"
    note: "Established that the same CI row runs unit tests through ctest; this record applies that wiring to p521_tests."
---
# Integer sanitizer checks on the P-521 subtree are suppressed only by a crypto/ path match

## What the text says

The Bitcoin tree compiles the vendored P-521 library only through three wrapper files
in `src/crypto/p521` (`CMakeLists.txt` L10-14), each including its subtree source with
a `../../secp521r1/...` path (`secp521r1.c` L6 and the two precomputed wrappers L6).
The `ASan + LSan + UBSan + integer` CI row runs the unit tests including `p521_tests`,
which calls the parser and verifier; `test/sanitizer_suppressions/ubsan` has no
`secp521r1` entry, only generic `crypto/` entries for the integer check families.

## The issue

Every file in the subtree matches those `crypto/` entries, because a compiler records
a quoted include with the wrapper's `../..` segments, leaving `src/crypto/` in the
name. The suppression file is unchanged from the base commit. The executed verify path
does contain intended unsigned wraparound (`modinv64_impl.h` L240-271), so the silence
is a suppression match covering the whole subtree, not clean arithmetic.

## Does it matter

An unintended unsigned conversion added later in the subtree would be suppressed the
same way while the job stays green. If a wrapper include lost the `../..` spelling, the
same paths would lose `crypto/`, and with `halt_on_error=1` the intended wraparound
would report and fail the unit-test step. No current output is known to be wrong.

## What would fix it

List the subtree explicitly in the suppression file (a `secp521r1/` entry per check
family, or function-level entries for the intended-wrap sites), so coverage does not
depend on include spelling and other functions in the subtree are still reported.

## Words I introduce

None.

# Working notes — LSE-229456 / TASK-954687 (LEAD-auto-GRV-123633-1)

## Question

At bitcoin-hashstone 99618baa373e, ci/test/00_setup_env_native_asan.sh L28 enables the
integer sanitizer group, and test/sanitizer_suppressions/ubsan names secp256k1/ and
crypto/ but not secp521r1/. Does p521_tests report anything from src/secp521r1 in that
build, and if not, is it only because the path the compiler records for the included
source contains src/crypto/?

## Answer

Nothing is reported, and yes: the only reason is the recorded path.

1. The job runs the test. `.github/workflows/ci.yml` L549-553 selects the row and
   sources `ci/test/00_setup_env_native_asan.sh`, whose `BITCOIN_CONFIG` (L26-36) uses
   clang and `-DSANITIZERS=address,float-divide-by-zero,integer,undefined`. The matrix
   leaves `run_unit_tests` unset, so `ci/test/00_setup_env.sh` L41 defaults it to true
   and L67 defaults the build targets to `all install`; `ci/test/03_test_script.sh`
   L180-188 runs `ctest` with no filter under `test/with_sanitizer_env.py.in` L30-31,
   which sets `UBSAN_OPTIONS=suppressions=.../ubsan:...:halt_on_error=1:report_error_type=1`.
   `src/test/CMakeLists.txt` L80 lists `p521_tests.cpp`, and `p521_tests.cpp` L55,
   L61-62 and L85 call `secp521r1_selftest`, `secp521r1_ec_pubkey_parse`,
   `secp521r1_schnorrsig_verify` and `P521Verify`.

2. The executed code does wrap. In the x86_64 clang build `__SIZEOF_INT128__` is set, so
   `src/secp521r1/src/util.h` L326-329 define `SECP256K1_WIDEMUL_INT128` and
   `field_impl.h` L13-14 include `field_9x58_impl.h`. `secp521r1_schnorrsig_verify`
   (`modules/schnorrsig/main_impl.h` L104-131) calls `p521_schnorr_verify_equation`
   (`p521_impl.h` L925-945), which calls `p521_ecmult_verify_antipa`; that uses batch
   inversion through `p521_fe_inv_var` (`ecmult_impl.h` L445, L453, L460, L466), which
   reaches `p521_fe_impl_inv_var` (`field_9x58_impl.h` L437-444) and
   `p521_modinv64_var` -> `p521_modinv64_divsteps_62_var` (`modinv64_impl.h` L540-557,
   L216). That loop keeps its values as `uint64_t` mod 2^64 and negates and multiplies
   them (`modinv64_impl.h` L244-246, L256, L267-271), which is intended unsigned
   wraparound.

3. The suppression that hides those reports names no P-521 file. The ubsan suppression
   file (`test/sanitizer_suppressions/ubsan`, blob `d2102f0d`, identical to the base
   commit `885e9edab6b0`) has no `secp521r1` line; its `secp256k1/` entries (L15, L24,
   L27, L28, L36) do not match `secp521r1`. Its generic repository entries match
   `crypto/`: `unsigned-integer-overflow:crypto/` (L53),
   `implicit-integer-sign-change:crypto/` (L60), `implicit-signed-integer-truncation:crypto/`
   (L63), `implicit-unsigned-integer-truncation:crypto/` (L65) and `shift-base:crypto/`
   (L67).

4. The `crypto/` substring is in the recorded path only through the wrapper's include
   spelling. The subtree is compiled only by `bitcoin_p521` (`src/crypto/p521/CMakeLists.txt`
   L10-14; `src/CMakeLists.txt` L65-66 adds only `crypto` and `crypto/p521`). Each of
   the three wrapper files includes its subtree source with `../../secp521r1/...`
   (L6 in each). A preprocessor keeps the `../..` segments in the file name it opens
   and records, so the name of every header reached through that include chain contains
   `/src/crypto/p521/../../secp521r1/...`. A gcc 13.3 probe on a synthetic two-file
   tree in the scratch directory printed the diagnostic path with `../..` preserved
   (`.../src/crypto/p521/../../secp521r1/p521/src/impl.h`). Clang was not available
   locally, so the probe is a toolchain model, not a run of the hashstone build.

5. Consequence. With the suppression matching, the integer check family contributes no
   reports from the subtree; without the `crypto/` substring in the recorded path, the
   intended wraparound above would report under `halt_on_error=1`. The pass therefore
   rests on the wrapper files being in `src/crypto/p521` and including with `../..`.

Note: this record is a vector-gap finding (informational), not a null result; it answers
the question with the same static facts a null result would carry.
