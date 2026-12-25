---
id: "FND-195712"
type: "finding"
title: "No build or test compiles the P-521 library with ECMULT_WINDOW_SIZE above 13"
summary: "Every in-tree build fixes ECMULT_WINDOW_SIZE=13 for the P-521 library and the library's own optional script adds only windows 2 and 8; no job reaches window 16 or compiles the int32_t digit branch, so the 32767 digit limit is never run."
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
task: "TASK-952192"
lease: "LSE-228661"
finding_type: "vector-gap"
claimed_severity: "informational"
claim: >-
  At bitcoin-hashstone/bitcoin 99618baa373ec6071356d464ae70a91950b965db
  (PIN-EXT-ext-hashstone-crypto), the only definition in the tree that sets
  ECMULT_WINDOW_SIZE for the vendored P-521 library is src/crypto/p521/CMakeLists.txt
  L25-27 (ECMULT_WINDOW_SIZE=13). bitcoin_p521 is an EXCLUDE_FROM_ALL object library
  (L10-14) linked only into bitcoin_consensus (src/CMakeLists.txt L92, L97) and
  bitcoinkernel (src/kernel/CMakeLists.txt L104); test_bitcoin inherits only its
  INTERFACE include directories and definitions (src/test/CMakeLists.txt L184-185),
  that is SECP521R1_STATIC, not the private window define. No file under ci/,
  .github/, test/, src/bench or the CMake files outside the vendored tree sets
  ECMULT_WINDOW_SIZE, and no target builds src/secp521r1 as a subproject
  (src/CMakeLists.txt L65-66 adds only crypto and crypto/p521). The vendored
  subtree's own scripts request 13 (p521/ci/ci.sh L99, L145, L147;
  p521/ci/check_repro.sh L42; p521/Makefile L18) and windows 2 and 8 in its optional
  extra job (p521/ci/gcp_worker.py L310-311); the ECMULTWINDOW=15 in its workflow
  feeds only the secp256k1 configure. WINDOW_G is therefore never 16 or above: the
  int32_t p521_wnaf_g_t branch (ecmult_impl.h L126-129) and the P521_WNAF_G_MAX_W 16
  limit are never compiled or run in any build in the tree.
targets:
  - "COD-hashstone-pr6-p521-subtree"
  - "IMP-ext-libsecp521r1"
severity_argument: >-
  Informational row of policy/severity.yaml (severity-4): a concrete test-coverage
  defect in the modified vendored P-521 code. precomputed_ecmult.h L20-22 accepts
  windows 2..24 and ecmult_impl.h L123-129 defines an int32_t digit branch for 17..24,
  yet no build in the tree compiles that branch or reaches the 16/32767 boundary. No
  runtime behaviour is wrong today.
assumptions:
  - "Static reading only; no build or test was compiled or run."
  - "Cited files were fetched raw at 99618baa373ec6071356d464ae70a91950b965db and verified with git hash-object; the src, crypto/p521, test/CMakeLists.txt, kernel/CMakeLists.txt, ecmult_impl.h and precomputed_ecmult.h blobs match PIN-EXT-ext-hashstone-crypto."
  - "The nested files under src/secp521r1 (ci scripts, Makefile, .github/workflows/ci.yml) are in the tree at the pin but not listed in the pin manifest, so they are cited by path, blob and permalink only."
  - "Greps for ECMULT_WINDOW_SIZE covered the whole tree at 99618baa and the PR 7 tree at b469e9c9 with the vendored secp256k1 directory excluded; only src/crypto/p521/CMakeLists.txt L27 matched."
evidence: >-
  src/crypto/p521/CMakeLists.txt L10-14 (blob 2bdebe8e): bitcoin_p521 OBJECT
  EXCLUDE_FROM_ALL with secp521r1.c, precomputed_ecmult.c, precomputed_ecmult_gen.c;
  L22-27 comment "The tables are generated for a window of 13" and PRIVATE
  ECMULT_WINDOW_SIZE=13; L30-31 PUBLIC SECP521R1_STATIC.
  src/secp521r1/p521/src/precomputed_ecmult.h L17-22 (blob f794041d): default 13 when
  ECMULT_WINDOW_SIZE is undefined, range check 2..24.
  src/secp521r1/p521/src/ecmult_impl.h L121-129 (blob 83c543e6): int16_t p521_wnaf_g_t
  and P521_WNAF_G_MAX_W 16 for WINDOW_G <= 16, int32_t and 24 otherwise; L174 passes
  the macro to the wNAF macro; L201 STATIC_ASSERT(WINDOW_G >= 2 && WINDOW_G <=
  P521_WNAF_G_MAX_W). src/test/CMakeLists.txt L183-185 (blob 8d20e937): test_bitcoin
  takes only INTERFACE include dirs and compile definitions from bitcoin_p521;
  p521_tests.cpp (blob 7cad6dec) names no window or wnaf symbol.
  src/CMakeLists.txt L65-66, L92, L97 (blob 0da8898c): add_subdirectory(crypto) and
  add_subdirectory(crypto/p521) only; bitcoin_p521 linked only into bitcoin_consensus.
  src/kernel/CMakeLists.txt L104 (blob 9fbcd45a): bitcoinkernel links bitcoin_p521.
  Tree grep: ECMULT_WINDOW_SIZE only at src/crypto/p521/CMakeLists.txt L27 outside
  src/secp521r1 and src/secp256k1; the root .github/workflows/ci.yml, ci/ and test/
  contain no p521 or ECMULT_WINDOW_SIZE reference; src/bench has no P521 reference.
  Vendored subtree files (not in the pin manifest): p521/ci/ci.sh (blob 1c1535ab)
  L99, L145, L147 all -DECMULT_WINDOW_SIZE=13; p521/ci/check_repro.sh (blob 76a6e2d7)
  L42 make ECMULT_WINDOW_SIZE=13 precompute; p521/ci/gcp_worker.py (blob 53cebbcb)
  L310-311 make ECMULT_WINDOW_SIZE=2 and =8 check; p521/Makefile (blob 0d7fd4d7)
  L18 ECMULT_WINDOW_SIZE ?= 13; .github/workflows/ci.yml (blob 6126d821) L30
  ECMULTWINDOW: 15, passed only to the secp256k1 configure by src/secp521r1/ci/ci.sh
  L60.
finder_confidence: 0.85
prior_art: >-
  MCP duplicate_check returned duplicate=false, nearest LEAD-auto-GRV-122126-1 (the
  parent follow-up). GRV-122126 bounds the digits at window 13 and 16 by source
  reading and a Python model and asks this question; GRV-075666 and GRV-084181 bound
  the same digits at WINDOW_G 16 by models; GRV-114312 checks that no window-13
  constant remains and that the digit type switches at 17; GRV-115650 models the
  digits for 2..24; FND-121997 records that the library's own Makefile generator runs
  for any window other than 13 while no script in the repository requests 24. None of
  these records compiles the branch or states that no in-tree build reaches window 16
  or above; this check is the tree-level build and CI census at the hashstone pins.
pins:
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/p521/CMakeLists.txt"
    blob: "2bdebe8e35b63e82f15647707bbd60534b6ddf07"
    lines: "10-14"
    symbol: "bitcoin_p521 object library EXCLUDE_FROM_ALL"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/p521/CMakeLists.txt#L10-L14"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/p521/CMakeLists.txt"
    blob: "2bdebe8e35b63e82f15647707bbd60534b6ddf07"
    lines: "22-32"
    symbol: "ECMULT_WINDOW_SIZE=13 comment and target_compile_definitions"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/p521/CMakeLists.txt#L22-L32"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/p521/src/ecmult_impl.h"
    blob: "83c543e62a4e69a04a1954d4d6976d0a23fe6f7d"
    lines: "121-129"
    symbol: "p521_wnaf_g_t int16_t for WINDOW_G <= 16, int32_t for 17..24"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/ecmult_impl.h#L121-L129"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/p521/src/precomputed_ecmult.h"
    blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"
    lines: "17-22"
    symbol: "ECMULT_WINDOW_SIZE default 13 and range 2..24"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/precomputed_ecmult.h#L17-L22"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/CMakeLists.txt"
    blob: "8d20e9372b1f93f8d1d6febe1ba8ed96f0364ea2"
    lines: "183-185"
    symbol: "test_bitcoin inherits bitcoin_p521 INTERFACE include dirs and definitions"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/CMakeLists.txt#L183-L185"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/CMakeLists.txt"
    blob: "0da8898c527d23ffe6a2fe00daf4fd297125bb2c"
    lines: "89-98"
    symbol: "bitcoin_p521 linked only into bitcoin_consensus"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/CMakeLists.txt#L89-L98"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/kernel/CMakeLists.txt"
    blob: "9fbcd45ac766807af9661b908c2f343f6630e28f"
    lines: "99-105"
    symbol: "bitcoinkernel links bitcoin_p521"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/kernel/CMakeLists.txt#L99-L105"
evidence_receipts:
  - claim: "The only in-tree window definition for the P-521 library is ECMULT_WINDOW_SIZE=13 on the bitcoin_p521 object library."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read of CMakeLists.txt L22-32 and a tree-wide grep; no configure or build run."
  - claim: "ecmult_impl.h switches the wNAF digit type from int16_t to int32_t only above window 16."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read of L121-129; branch not compiled."
  - claim: "test_bitcoin inherits only the INTERFACE include dirs and definitions of bitcoin_p521."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Static read of test/CMakeLists.txt L183-185 and CMakeLists.txt L25-32; no build run."
  - claim: "The vendored library's own scripts request window 13 and, in one optional job, windows 2 and 8 only."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static read of subtree files not listed in the pin manifest; scripts not executed."
links:
  - type: "about"
    target: "COD-hashstone-pr6-p521-subtree"
  - type: "cites"
    target: "GRV-122126"
    note: "Parent record bounding the window-13 digits and asking whether any build or test uses another window."
  - type: "cites"
    target: "GRV-114312"
    note: "Prior record showing the digit type switches at window 17 and no window-13 constant remains; this record checks which windows the in-tree builds compile."
  - type: "cites"
    target: "GRV-115650"
    note: "Prior model of the digit bounds at w = 2..24; this record addresses compiled coverage of the w > 16 branch."
  - type: "cites"
    target: "FND-121997"
    note: "Prior finding on the library Makefile generator at other windows and that no script asks for 24; this record is the hashstone tree build census."
  - type: "cites"
    target: "GRV-075666"
    note: "Prior bound on the window-16 digits by model; this record notes no build compiles window 16."
---

# No build or test compiles the P-521 library with ECMULT_WINDOW_SIZE above 13

## What the text says

Bitcoin's P-521 build compiles the vendored library once, in `src/crypto/p521/CMakeLists.txt`, with the single compile definition `ECMULT_WINDOW_SIZE=13`, and the comment there says the precomputed tables are generated for a window of 13. The header `precomputed_ecmult.h` accepts 2 to 24 and defaults to 13. In `ecmult_impl.h` the generator digit type is `int16_t` for a window up to 16 and `int32_t` for windows 17 to 24; the largest digit reaches 32767 at window 16.

## The issue

This is a test-coverage gap in the project's own tree. No job, test or benchmark in the tree compiles the P-521 library at a window above 13; the library's own optional script adds only windows 2 and 8. The build sets `ECMULT_WINDOW_SIZE=13` in one place only, the object library is linked only into the consensus and kernel libraries, and the unit-test target inherits only the public `SECP521R1_STATIC` definition. The `int32_t` type and the 32767 boundary exist as text that no compiler in the tree reaches.

## Does it matter

A change to the digit type or the window handling would pass every in-tree check, since no build exercises that code. The window-16 bound has been checked only by models and source reading. No current output is known to be wrong.

## What would fix it

Add a compile-and-run job or test that builds the library at `ECMULT_WINDOW_SIZE=16` and at a value above 16 (for example 17), with the library's own table generation, and checks the digit bounds and a signature round trip.

## Words I introduce

None.

# Working notes — LSE-228661 / TASK-952192 (LEAD-auto-GRV-122126-1)

## Question

At bitcoin-hashstone/bitcoin 99618baa, src/crypto/p521/CMakeLists.txt sets ECMULT_WINDOW_SIZE=13, and the wNAF digit type changes from int16_t to int32_t above 16 (ecmult_impl.h L123-128). Does any CI job, test or bench in the tree build the library with another window, so that the int32_t branch or the w = 16 boundary is ever compiled and run?

## Answer

No. In the tree at 99618baa the P-521 library is compiled only through the bitcoin_p521 object library, whose single window definition is ECMULT_WINDOW_SIZE=13 (src/crypto/p521/CMakeLists.txt L25-27). The object library is EXCLUDE_FROM_ALL (L10-14) and linked only into bitcoin_consensus (src/CMakeLists.txt L92, L97) and bitcoinkernel (src/kernel/CMakeLists.txt L104). test_bitcoin receives only the INTERFACE include directories and compile definitions of bitcoin_p521 (src/test/CMakeLists.txt L184-185), which are SECP521R1_STATIC, so the test target does not see the private define and does not compile the library sources itself: p521_tests calls the library through its public header only.

No file outside the vendored subtree sets ECMULT_WINDOW_SIZE: a grep of the full tree at 99618baa and of the PR 7 tree at b469e9c9 finds the string only at src/crypto/p521/CMakeLists.txt L27 once the vendored secp256k1 directory is excluded; the root workflow .github/workflows/ci.yml, ci/ and test/ contain no p521 reference and src/bench has no P521 reference. Nothing adds src/secp521r1 as a subproject: src/CMakeLists.txt L65-66 adds crypto and crypto/p521 only, and the vendored subtree's own top-level CMakeLists (project libsecp256k1, default window 15 at L68) is therefore not configured by the build.

The vendored subtree does carry its own scripts and workflows. They request window 13 (p521/ci/ci.sh L99, L145, L147; p521/ci/check_repro.sh L42; p521/Makefile L18 default) and windows 2 and 8 in the optional extra GCP job (p521/ci/gcp_worker.py L310-311). The ECMULTWINDOW: 15 in src/secp521r1/.github/workflows/ci.yml L30 and its matrix values 2 and 4 are passed to the secp256k1 configure only (src/secp521r1/ci/ci.sh L60); the p521 driver hardcodes -DECMULT_WINDOW_SIZE=13. Even if those scripts ran, none reaches window 16 or above.

So WINDOW_G is 13 in every in-tree build, both the int32_t branch (ecmult_impl.h L127) and the P521_WNAF_G_MAX_W 16 boundary are never compiled or run, and no test or vector covers them. precomputed_ecmult.h L17-22 defaults the macro to 13 when it is unset and accepts only 2..24, so the branch is reachable only by an out-of-tree compile that also regenerates the tables.

Note: this record is a vector-gap finding (informational), not a null result; it answers the question above with the same static facts a null result would carry.
