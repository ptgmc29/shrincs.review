---
id: "FND-174445"
type: "finding"
title: "No shipped test asserts rejection in secp521r1_adaptor_preverify, leaving forged and R == T inputs unguarded"
summary: >-
  At libsecp521r1 5576d1da, secp521r1_adaptor_preverify has four unit-test calls
  (test_verify.c:253,268,454; tests_exhaustive_order_impl.h:358) and one fuzz
  call (fuzz_p521.c:129). None asserts == 0, leaving all six reachable rejection
  paths untested.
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
task: "TASK-938475"
lease: "LSE-199890"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: >-
  Rated informational under policy/severity.yaml (severity-4): a concrete,
  actionable test-coverage defect in pinned baseline implementation
  rbitcoin-org/libsecp521r1 that leaves every reachable rejection check of
  public verifier secp521r1_adaptor_preverify completely unguarded by any
  shipped test assertion. Production code at commit 5576d1da currently enforces
  packed66 R parsing, z < n range checks, pubkey/adaptor_point loading, R != T
  infinity rejection, and the verification equation, so this is a
  mutation-blindness and regression-coverage gap rather than a current runtime
  forgery break.
claim: >-
  In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258
  (PIN-EXT-ext-libsecp521r1), public verifier secp521r1_adaptor_preverify
  (p521/include/secp521r1_schnorrsig.h:47-55;
  p521/src/modules/schnorrsig/main_impl.h:211-249) has zero negative test
  assertions anywhere in the repository. Across all shipped C test and fuzz
  files, secp521r1_adaptor_preverify is invoked at only five sites: three
  valid-input calls in p521/src/test_verify.c (lines 253, 268, 454, each
  asserting == 1), one valid-input loop call in
  p521/src/tests_exhaustive_order_impl.h (line 358, asserting == 1 under
  EXHAUSTIVE_TEST_ORDER only, while p521/src/tests_exhaustive.c has zero calls),
  and one fuzz call in p521/fuzz/fuzz_p521.c (line 129, whose sole assertion at
  line 130 checks a_ok == 0 || a_ok == 1, passes &pk for both pubkey and
  adaptor_point, and receives 0 hits in check-fuzz and the five 5000-run
  libFuzzer seeds measured in FND-121906), with zero direct calls in
  p521/src/tests.c, p521/src/ctime_tests.c (which only reaches it indirectly
  via valid self-verification inside secp521r1_adaptor_presign at
  main_impl.h:188), or p521/src/test_link.c. Likewise, p521/tools/reference.py
  (def at line 248, call at line 481) asserts only positive adaptor_preverify
  acceptance on the two Roasbeef vectors. Consequently, none of the six
  reachable rejection paths in secp521r1_adaptor_preverify is verified by any
  test: (1) malformed packed66(R) rejection (nonzero 0x7e bits, x >= p, or
  off-curve x at main_impl.h:224-226); (2) scalar overflow z >= n rejection
  (main_impl.h:227-230); (3) invalid or zeroed pubkey or adaptor_point rejection
  (main_impl.h:231-234); (4) degenerate R == T infinity rejection
  (main_impl.h:236-241); (5) invalid equation rejection for corrupted z, flipped
  R, wrong message, wrong pubkey, or wrong adaptor_point (main_impl.h:248; note
  L244-246 is an unreachable defensive check after L231 succeeds); or (6) NULL
  pointer ARG_CHECK guards (main_impl.h:219-222) and secp521r1_context_static
  compatibility (tested for schnorrsig_verify at test_verify.c:241-243 but never
  for adaptor_preverify). Replacing main_impl.h:224-248 with an unconditional
  return 1 would leave every shipped test suite (tests.c, test_verify.c,
  tests_exhaustive.c / tests_exhaustive_order_impl.h, ctime_tests.c) and fuzz
  assertion passing.
targets:
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); no upstream C code was compiled or executed."
  - "CI relies on tests.c, test_verify.c, ctime_tests.c, tests_exhaustive.c / tests_exhaustive_order_impl.h, fuzz_p521.c, and tools/reference.py to catch verifier regressions."
  - "For the direct TASK-938475 / LEAD-auto-FND-120052-2 question on whether adding p521_eckey_pubkey_parse_packed to secp521r1_adaptor_adapt preserves constant-time guarantees for adaptor_secret66, Detailed Verification Section 1 proves the invariant holds for public presig132 (provided parsing is not short-circuited after p521_scalar_set_b66_seckey); this finding reports the distinct, unfiled vector-gap defect on sibling verifier secp521r1_adaptor_preverify in the same leased file."
evidence: >-
  Exhaustive repository-wide search for adaptor_preverify at pinned commit
  5576d1da62415864b2046e0e208ad63f89d95258 (all blob SHAs verified via git
  hash-object against PIN-EXT-ext-libsecp521r1): returns 8 C code occurrences
  (excluding a comment in unpinned p521/include/secp521r1_musig.h:224 and doc
  mention in p521/doc/musig.md:70) — 1 declaration
  (p521/include/secp521r1_schnorrsig.h:48, blob
  41155acf4828642b2cef74ea8528b48c5abc656a), 1 definition
  (p521/src/modules/schnorrsig/main_impl.h:211, blob
  1388b9f9aba2f0ae14d5b561a090cee6b1fba50e), 1 internal self-verify call
  (main_impl.h:188), 3 positive unit-test calls in p521/src/test_verify.c
  (lines 253, 268, 454, all asserting == 1, blob
  1fb434483a53abc660fb0ad4d2fd02f4a6713806), 1 positive small-order loop call in
  p521/src/tests_exhaustive_order_impl.h (line 358, asserting == 1, blob
  f66c556771aa63c1215aeb5dbdfcb329b3af4a5f), and 1 fuzz call in
  p521/fuzz/fuzz_p521.c (line 129, checking only a_ok == 0 || a_ok == 1 at line
  130, blob 6c75db8d26b8f794849b686633cebd1f22950f40). Zero calls appear in
  p521/src/tests.c (d6e5dcc2728174aebed50d5a26c335980b8f4d4a),
  p521/src/tests_exhaustive.c (a4103913247912650e4b8c754f15e8a5b29041a9), or
  p521/src/ctime_tests.c (ae2df246c225fc0d39776ca1858ed25c598b32b4). In
  p521/tools/reference.py (4dd44db5c391bfacae057644829274447fe477a5),
  adaptor_preverify is defined at line 248 and called only at line 481,
  asserting positive acceptance only. Direct answer to TASK-938475 /
  LEAD-auto-FND-120052-2 is documented in Detailed Verification Section 1.
finder_confidence: 0.99
prior_art: >-
  Directly answers terminal follow-up TASK-938475 (LEAD-auto-FND-120052-2, raised
  in FND-120052): validating public presig132[0..65] via
  p521_eckey_pubkey_parse_packed (eckey_impl.h:23-39) inside
  secp521r1_adaptor_adapt (main_impl.h:251-274) preserves constant-time
  guarantees for adaptor_secret66 provided parsing is evaluated unconditionally
  (or before loading adaptor_secret66) and combined via bitwise &, never
  short-circuited after p521_scalar_set_b66_seckey. Auditing the same leased
  file (p521/src/modules/schnorrsig/main_impl.h) across all shipped test suites
  identifies a distinct, unfiled vector-gap finding on sibling verifier
  secp521r1_adaptor_preverify: no prior FND-* record reports this repository-wide
  negative-test gap. Prior graveyard null-result records GRV-079783 (noting
  test_verify.c adaptor lines 245-274 are positive-only and preverify has no
  negative test) and GRV-077865 (noting no unit test feeds verify/preverify high
  bits, x = p, s/z = n, or R == T), along with GRV-073118 and GRV-073154 (which
  statically verified main_impl.h:224-241 rejection code), are graveyard records
  rather than filed findings; this finding formalizes the vector-gap defect and
  adds the complete zero-call census of tests.c and full-order
  tests_exhaustive.c, the NULL ARG_CHECK and secp521r1_context_static omissions,
  and the unconditional return-1 mutation-blindness proof. Distinct from
  FND-116107 (fuzz_p521.c case 2 passing &pk, &pk), FND-121906 (0 CI fuzz hits),
  FND-120912 (boundary R/s gaps in secp521r1_schnorrsig_verify, which has a
  bit-flip negative test at test_verify.c:242-243), FND-132734 (x = p across
  parse_packed tests), and FND-172237 (test-coverage gap on
  secp521r1_adaptor_extract). Confirmed non-duplicate via repo-wide search, open
  PR search, and MCP duplicate_check (duplicate: false).
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_schnorrsig.h"
    blob: "41155acf4828642b2cef74ea8528b48c5abc656a"
    lines: "47-55"
    symbol: "secp521r1_adaptor_preverify public declaration"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_schnorrsig.h#L47-L55"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "211-249"
    symbol: "secp521r1_adaptor_preverify implementation (six untested reachable rejection paths)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L211-L249"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "240-274"
    symbol: "test_verify.c Roasbeef Schnorr/adaptor checks (L253, L268 positive-only adaptor_preverify vs L242-243 negative schnorrsig_verify)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L240-L274"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "452-460"
    symbol: "test_verify.c MuSig2 adaptor_preverify call (L454 positive-only)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L452-L460"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "348-365"
    symbol: "tests_exhaustive_order_impl.h adaptor_preverify call (L358 positive-only)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L348-L365"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "123-134"
    symbol: "fuzz_p521.c case 2 adaptor_preverify call (L129-130 checks only 0 || 1 with &pk, &pk)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L123-L134"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/reference.py"
    blob: "4dd44db5c391bfacae057644829274447fe477a5"
    lines: "474-487"
    symbol: "reference.py adaptor.txt check (L481 positive-only adaptor_preverify)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/reference.py#L474-L487"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "251-274"
    symbol: "secp521r1_adaptor_adapt (direct answer to LEAD-auto-FND-120052-2)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L251-L274"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "23-39"
    symbol: "p521_eckey_pubkey_parse_packed (constant-time analysis for LEAD-auto-FND-120052-2)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L23-L39"
evidence_receipts:
  - pin_index: 1
    method: "source"
    claim: "secp521r1_adaptor_preverify (main_impl.h:211-249) enforces pointer ARG_CHECKs (L219-222), packed66 R parsing (L224-226), z < n overflow check (L227-230), pubkey and adaptor_point loading (L231-234), R != T infinity rejection (L236-241), and the Schnorr verification equation (L248)."
    result: "supports"
    limitations: "Static read-only inspection at commit 5576d1da; no C compilation or execution performed."
  - pin_index: 2
    method: "source"
    claim: "Repo-wide search finds 4 unit-test calls to secp521r1_adaptor_preverify (test_verify.c:253,268,454; tests_exhaustive_order_impl.h:358), all asserting == 1, plus fuzz_p521.c:129 (0 || 1) and reference.py:481 (True); 0 direct calls in tests.c, tests_exhaustive.c, ctime_tests.c."
    result: "supports"
    limitations: "Static repository-wide search and line-by-line inspection of every call site at commit 5576d1da."
  - pin_index: 7
    method: "source"
    claim: "p521_eckey_pubkey_parse_packed (eckey_impl.h:23-39) reads only presig132[0..65] and never accesses adaptor_secret66, so calling it unconditionally or before loading adaptor_secret66 in secp521r1_adaptor_adapt (main_impl.h:251-274) introduces no secret-dependent branch on adaptor_secret66."
    result: "supports"
    limitations: "Static control-flow and data-flow inspection of eckey_impl.h:23-39, group_impl.h:290-310, field_impl.h:37-65,176-187, and schnorrsig/main_impl.h:251-274."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-120052"
    note: "Parent finding that spawned LEAD-auto-FND-120052-2 (answered directly in Detailed Verification Section 1)."
  - type: "cites"
    target: "FND-116107"
    note: "Audited fuzz_p521.c case 2 passing &pk as both pubkey and adaptor_point; this finding covers the repository-wide absence of any negative assertion on secp521r1_adaptor_preverify across all unit tests and reference.py."
  - type: "cites"
    target: "FND-121906"
    note: "Showed CI check-fuzz and five 5000-run libFuzzer seeds execute secp521r1_adaptor_preverify 0 times; this finding shows that across tests.c, test_verify.c, tests_exhaustive.c, tests_exhaustive_order_impl.h, ctime_tests.c, and reference.py, zero negative assertions exist."
  - type: "cites"
    target: "FND-120912"
    note: "Reported boundary R/s encoding gaps in secp521r1_schnorrsig_verify (which has a bit-flip rejection test at test_verify.c:242-243); secp521r1_adaptor_preverify lacks even a single bit-flip or R == T rejection test."
  - type: "cites"
    target: "FND-172237"
    note: "Reported test-coverage gaps on sibling API secp521r1_adaptor_extract; this finding reports the corresponding total absence of negative test assertions on secp521r1_adaptor_preverify."
  - type: "cites"
    target: "GRV-079783"
    note: "Prior graveyard null-result observing that test_verify.c adaptor lines 245-274 are positive-only and preverify has no negative test; this finding formalizes the vector-gap defect and adds tests.c/tests_exhaustive.c zero-call census, NULL ARG_CHECK and static-context gaps, and return-1 mutation blindness."
  - type: "cites"
    target: "GRV-077865"
    note: "Prior graveyard null-result observing that no unit test feeds verify or preverify high bits, x = p, s/z = n, or R == T; this finding files the formal vector-gap finding for secp521r1_adaptor_preverify."
  - type: "cites"
    target: "GRV-073118"
    note: "Statically confirmed secp521r1_adaptor_preverify rejects malformed R and z >= n before hashing; this finding shows none of those checks is exercised by any test."
  - type: "cites"
    target: "GRV-073154"
    note: "Statically confirmed secp521r1_adaptor_preverify rejects R == T via R - T == infinity; this finding shows that R == T guard is never tested."
follow_ups: []
---

## What the text says

In `p521/include/secp521r1_schnorrsig.h` (lines 47–55) and `p521/src/modules/schnorrsig/main_impl.h` (lines 211–249), `secp521r1_adaptor_preverify` checks non-null arguments, parses the 66-byte packed nonce point `R`, rejects `z >= n`, loads the public key and adaptor point, rejects `R == T` (where `R - T` is infinity), and checks the Schnorr verification equation.

## The issue

This finding concerns the external P-521 library `libsecp521r1`, not SHRINCS. Across all shipped C test suites and the Python reference script, no test asserts that `secp521r1_adaptor_preverify` returns `0`. Its four unit-test calls (`test_verify.c:253, 268, 454`; `tests_exhaustive_order_impl.h:358`) all assert `== 1`; `tests.c`, `tests_exhaustive.c`, and `ctime_tests.c` have zero direct calls; `fuzz_p521.c:129–130` checks only `0 || 1`; and `reference.py:481` checks only positive vectors. None of its six reachable rejection paths or `secp521r1_context_static` compatibility is tested.

## Does it matter

The pinned code currently runs all six checks, so there is no immediate runtime forgery break. However, replacing lines 224–248 with `return 1;` leaves every shipped test suite and fuzz assertion passing, allowing regressions in `R == T`, canonical encoding, or equation verification to go undetected.

## What would fix it

Add `== 0` tests in `p521/src/test_verify.c` (including `secp521r1_context_static`) covering: (1) flipped `z`/`R`, wrong message, wrong key, or wrong adaptor point; (2) malformed packed `R` (`0x7e` bits, `x == p`, off-curve `x`); (3) `z >= n` (including `z_valid + n`); (4) invalid/zeroed keys; (5) `R == T`; and (6) null-pointer `ARG_CHECK` guards via `counting_illegal_cb`.

## Words I introduce

None.

---

## Detailed Verification

### 1. Direct Answer to `TASK-938475` (`LEAD-auto-FND-120052-2`)

`LEAD-auto-FND-120052-2` (raised in `FND-120052`) asks:
> Determine whether validating `presig132[0..65]` via `p521_eckey_pubkey_parse_packed` in `secp521r1_adaptor_adapt` preserves constant-time guarantees for `adaptor_secret66`, since `presig132` is public.

Static control-flow and data-flow inspection of `secp521r1_adaptor_adapt` (`p521/src/modules/schnorrsig/main_impl.h:251-274`, blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`) and `p521_eckey_pubkey_parse_packed` (`p521/src/eckey_impl.h:23-39`, blob `ffa2d7c46d333bc5c2ac4d9864092369fae28f3c`) confirms:

- **Yes — for public `presig132` (disjoint from `adaptor_secret66`), validating `presig132[0..65]` via `p521_eckey_pubkey_parse_packed` preserves constant-time guarantees for `adaptor_secret66`, provided the parse is NOT short-circuited after `p521_scalar_set_b66_seckey`.**
- **Data-flow independence:** `p521_eckey_pubkey_parse_packed(&R, presig132)` reads only `pub66[0..65]` (`presig132[0..65]`), checks `(pub66[0] & 0x7eU) != 0` (L29), calls `p521_fe_set_bytes_limit(&x, xbuf)` (`field_impl.h:176-187`, L35), and calls `p521_ge_set_xo_var(elem, &x, y_odd)` (`group_impl.h:290-310`, calling `p521_fe_sqrt` at `field_impl.h:37-65`, `p521_fe_normalize_var` at L298, and conditional `p521_fe_negate` at L299-301). None of these operations reads `adaptor_secret66`, `t`, `s`, or the secret validity flag.
- **Safe integration pattern:** Evaluating `int r_ok = p521_eckey_pubkey_parse_packed(&R, presig132);` unconditionally and combining it via bitwise `&`:
  ```c
  valid = r_ok & (int)(!overflow) & p521_scalar_set_b66_seckey(&t, adaptor_secret66);
  ```
  (or failing closed before reading `adaptor_secret66` via `if (!r_ok) { memset(sig132, 0, 132); return 0; }`) introduces zero secret-dependent branches or memory accesses on `adaptor_secret66`.
- **Implementation pitfalls to avoid:**
  1. **Do not short-circuit on `t` validity:** Writing `valid = p521_scalar_set_b66_seckey(&t, adaptor_secret66) && p521_eckey_pubkey_parse_packed(&R, presig132)` would skip the 519-squaring `p521_fe_sqrt` when `adaptor_secret66` is `0` or `>= n`, leaking secret key validity via timing.
  2. **`presig132` must remain public:** `p521_eckey_pubkey_parse_packed` is explicitly variable-time in `presig132[0..65]` (early returns at `eckey_impl.h:29,35` and `_var` normalization/parity branch at `group_impl.h:298-301`). In `p521/src/ctime_tests.c:241,245-249`, `presig` is defined (public) and only `key2` (`adaptor_secret66`) is marked undefined; however, if a caller ever treated `presig132` as secret or aliased `presig132` with `adaptor_secret66`, `p521_eckey_pubkey_parse_packed` would violate constant-time execution on those bytes.
  3. **Existing `valid` classification / lowering:** `secp521r1_adaptor_adapt` already keeps `valid` and `sig132` classified (matching `p521_impl.h:556-557`, with `ctime_tests.c:247-248` declassifying at the call site), and non-x86 Clang lowering of `valid` is already tracked in `FND-154834` and `FND-157988`.

### 2. Exhaustive Call-Site Census for `secp521r1_adaptor_preverify`

Repository-wide search for `adaptor_preverify` at commit `5576d1da62415864b2046e0e208ad63f89d95258` yields 8 C code occurrences (excluding a comment in unpinned `p521/include/secp521r1_musig.h:224` and a doc mention in `p521/doc/musig.md:70`) plus 2 lines in `p521/tools/reference.py`:

| File | Blob SHA-1 | Line(s) | Context / Assertion | Tests `== 0`? |
|---|---|---|---|---|
| `p521/include/secp521r1_schnorrsig.h` | `41155acf4828642b2cef74ea8528b48c5abc656a` | 48 | Public API declaration | N/A |
| `p521/src/modules/schnorrsig/main_impl.h` | `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e` | 211–249 | Definition (6 reachable rejection paths) | N/A |
| `p521/src/modules/schnorrsig/main_impl.h` | `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e` | 188 | Self-verify inside `secp521r1_adaptor_presign` (expects `1`) | No |
| `p521/src/test_verify.c` | `1fb434483a53abc660fb0ad4d2fd02f4a6713806` | 253 | Roasbeef even-adaptor vector: `CHECK(... == 1)` | No |
| `p521/src/test_verify.c` | `1fb434483a53abc660fb0ad4d2fd02f4a6713806` | 268 | Roasbeef odd-adaptor vector: `CHECK(... == 1)` | No |
| `p521/src/test_verify.c` | `1fb434483a53abc660fb0ad4d2fd02f4a6713806` | 454 | MuSig2 adaptor transcript: `CHECK(... == 1)` | No |
| `p521/src/tests_exhaustive_order_impl.h` | `f66c556771aa63c1215aeb5dbdfcb329b3af4a5f` | 358 | Small-order loop: `CHECK_EX(... == 1, ...)` | No |
| `p521/fuzz/fuzz_p521.c` | `6c75db8d26b8f794849b686633cebd1f22950f40` | 129–130 | `FUZZ_CHECK((s_ok == 0 \|\| s_ok == 1) && (a_ok == 0 \|\| a_ok == 1))` with `&pk, &pk`; 0 hits in `check-fuzz` and the five 5000-run libFuzzer seeds in `FND-121906` | No |
| `p521/src/tests.c` | `d6e5dcc2728174aebed50d5a26c335980b8f4d4a` | — | 0 calls | No |
| `p521/src/tests_exhaustive.c` | `a4103913247912650e4b8c754f15e8a5b29041a9` | — | 0 calls (full-order `#else` branch) | No |
| `p521/src/ctime_tests.c` | `ae2df246c225fc0d39776ca1858ed25c598b32b4` | — | 0 direct calls (only valid self-verify via L239 `adaptor_presign`) | No |
| `p521/tools/reference.py` | `4dd44db5c391bfacae057644829274447fe477a5` | 248, 481 | `def adaptor_preverify` (L248); `assert adaptor_preverify(...)` (L481) on valid `even`/`odd` vectors only | No |

### 3. Six Untested Reachable Rejection Paths in `secp521r1_adaptor_preverify`

In `p521/src/modules/schnorrsig/main_impl.h:211-249`, none of the following six reachable failure paths is asserted by any test (a seventh `return 0` at L244–246 for `!p521_eckey_pubkey_serialize_packed(&P, pk_enc)` is defensive/unreachable once `secp521r1_pubkey_load` succeeds at L231):

1. **NULL pointer `ARG_CHECK` guards (L219–222):** `presig132 == NULL`, `msg == NULL && msglen > 0`, `pubkey == NULL`, `adaptor_point == NULL`.
2. **Malformed `packed66(R)` (L224–226):** `!p521_eckey_pubkey_parse_packed(&R, presig132)` — nonzero reserved bits `(presig132[0] & 0x7eU) != 0`, `x >= p` (`0x01 || 0xff^65`), or off-curve `x`.
3. **Scalar overflow `z >= n` (L227–230):** `p521_scalar_set_b66(&z, presig132 + 66, &overflow); if (overflow) return 0;`.
4. **Invalid or zeroed `pubkey` / `adaptor_point` (L231–234):** `!secp521r1_pubkey_load(ctx, &P, pubkey) || !secp521r1_pubkey_load(ctx, &T, adaptor_point)`.
5. **Degenerate `R == T` infinity guard (L236–241):** `p521_gej_add_ge_var(&Rj, &Rj, &neg_T, NULL); if (p521_gej_is_infinity(&Rj)) return 0;`, which blocks zero-effective-nonce pre-signatures (`R - T = O`, `GRV-073154`).
6. **Failed verification equation (L248):** `p521_schnorr_verify_equation(&R_minus_T, &P, &e, &z) == 0` for bit-flipped `z`, flipped `R` parity/bytes, wrong `msg`, wrong `pubkey`, or wrong `adaptor_point`.

Additionally, whereas `secp521r1_schnorrsig_verify` is tested under `secp521r1_context_static` at `test_verify.c:241-243`, every call to `secp521r1_adaptor_preverify` passes a dynamically allocated `ctx` (or `fuzz_ctx`), leaving `secp521r1_context_static` compatibility untested for `secp521r1_adaptor_preverify`. Replacing lines 224–248 with `return 1;` leaves every shipped C test suite (`tests.c`, `test_verify.c`, `tests_exhaustive.c` / `tests_exhaustive_order_impl.h`, `ctime_tests.c`) and every `fuzz_p521.c` assertion passing.
