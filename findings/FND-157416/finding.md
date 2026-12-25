---
id: "FND-157416"
type: "finding"
title: "No test checks invalid secret keys or failure zeroing for seckey negate, tweak_add, or tweak_mul"
summary: "In rbitcoin-org/libsecp521r1, ctime_tests.c section 10 omits seckey_negate, seckey_tweak_add, and seckey_tweak_mul, and no test anywhere passes invalid seckeys to tweak_add/tweak_mul or asserts zeroed 66-byte output on failure, leaving p521_impl.h L678 and L721 cmov zeroing untested."
authors: [132421579]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-932688"
lease: "LSE-178053"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Fits the informational row of policy/severity.yaml (severity-4): a concrete, actionable test-coverage defect in pinned baseline implementation rbitcoin-org/libsecp521r1 that leaves specified invalid-key rejection and failure-path secret-buffer zeroing requirements untested. Static and clean-room analysis confirm the pinned production C code at p521/src/p521_impl.h lines 630-642, 659-682, and 710-726 currently rejects invalid keys, out-of-range tweaks, zero multiplicative tweaks, and zero-sum additive tweaks with zeroed 66-byte output and no C-level secret branches, so there is no runtime break today; however, dropping p521_scalar_cmov at line 678 or line 721 leaves secret-key or key-derived bytes in seckey66 on failure while every test target still passes."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, while the production C implementations of secp521r1_ec_seckey_negate (p521/src/p521_impl.h:630-642), secp521r1_ec_seckey_tweak_add (L659-682), and secp521r1_ec_seckey_tweak_mul (L710-726) currently reject invalid secret keys (0, >= n, nonzero top 7 bits), out-of-range tweaks (>= n or nonzero top 7 bits), zero multiplicative tweaks, and zero-sum additive tweaks (sec + tweak == 0 mod n) with 66 zero output bytes and no C-level secret-dependent branches, the test suite has three concrete negative-coverage gaps: (1) p521/src/ctime_tests.c section 10 (L440-534) runs bad_keys[0..2] (0, exact n, 0xff^66) under SECP256K1_CHECKMEM_UNDEFINE across 11 public APIs but omits all three seckey negate/tweak APIs, while section 2 (L182-197) calls them only on valid inputs (ret == 1) without inspecting ktmp; (2) across all test programs (test_verify.c, tests.c, test_link.c, ctime_tests.c, tests_exhaustive.c, tests_exhaustive_order_impl.h, fuzz/fuzz_p521.c), zero tests pass any invalid seckey66 to secp521r1_ec_seckey_tweak_add or secp521r1_ec_seckey_tweak_mul, and zero tests pass a nonzero-top-7-bits tweak to secp521r1_ec_seckey_tweak_add; and (3) zero tests anywhere check that seckey66 is zeroed to 0x00^66 after a failing call of any of the three APIs (test_verify.c L811, L826, L831, L836 check == 0 only), so deleting p521_scalar_cmov(&sec, &p521_scalar_zero, !ret) at p521_impl.h L678 or L721 leaks the original or tweak-derived secret scalar on failure with zero test failures."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "Read-only static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and clean-room python3 -I (stdlib only) modeling; no upstream C code was compiled, linked, or executed (Protocol F2)."
  - "Exhaustive git grep across the entire p521/ tree at commit 5576d1da confirms exactly 4 test call sites for secp521r1_ec_seckey_negate, 8 for secp521r1_ec_seckey_tweak_add, and 3 for secp521r1_ec_seckey_tweak_mul."
  - "Constant-time analysis here applies to C-level control flow and Valgrind/MSan taint propagation; architecture-specific Clang backend lowering branches on PowerPC (FND-147089), 32-bit SPARC V8 (FND-147798), and Thumb-1/PPC32 (FND-122570) are already filed separately."
evidence: "Static call-graph audit and git grep across p521/ at commit 5576d1da62415864b2046e0e208ad63f89d95258 (all 6 pinned blob hashes verified via git hash-object) plus a clean-room python3 -I (stdlib only) exact 9x64 limb model of both 128-bit and 32-bit-half arithmetic paths across p521_u64_addc/add3/subb, p521_sc_gte_n, p521_sc_csub_n, p521_mul64, p521_mul_acc, p521_scalar_set_b66(_wide/_seckey), p521_scalar_get_b66, p521_scalar_is_zero, p521_scalar_negate, p521_scalar_cmov, p521_scalar_add, p521_scalar_mul, and all three public APIs. Across 2,612 differential test vectors (bad_keys 0, n, n+1, 2^521, 0xff^66; all 127 nonzero top-7-bit prefixes; valid keys including 1, 2, 0x12345, (n-1)/2, n-1, and ctime_tests.c key; zero tweaks, zero-sum tweaks n - sk, out-of-range tweaks, and aliased seckey66 == tweak66), the unmodified model achieved 0 mismatches (ret == 0 and 0x00^66 on every invalid case, carry == 0 and m2[9] == 0 throughout) and confirmed ctime_tests.c L187/190/193 take only (1, 1, 1). Mutant simulation confirmed that dropping p521_scalar_cmov at p521_impl.h:678 leaves original sk = 0x00..012345 on test_verify.c:831 (tweak = n) and tail 0x63cf1ec4 on tweak = 0xff^66 while returning 0, and dropping L721 leaves sk = 0x00..012345 on tweak = n+1 and tail 0x0b66263b on tweak = 0xff^66 while returning 0."
finder_confidence: 0.96
prior_art: "Directly answers terminal follow-up TASK-932688 (LEAD-auto-GRV-075098-2 raised by GRV-075098). Checked wt_neon_2/findings/, libsecp521r1_existing_findings.txt, and MCP duplicate_check (duplicate: false; max similarity 0.389 against accepted finding FND-119909). Distinct from FND-115972 (missing tweak >= n in test_verify.c for tweak_mul only, without ctime_tests.c section 10, invalid seckey66 inputs, or failure zeroing), FND-119909 (secp521r1_keypair_tweak_add only; its follow-up #1 asked about seckey_tweak_add zeroing), FND-125602 (secp521r1_ec_pubkey_tweak_mul failure zeroing only; its follow-up #2 asked about seckey_tweak_mul zeroing), FND-126140 (the 11 APIs inside ctime_tests.c section 10), GRV-079217 (null result on seckey_tweak_add cancellation path only), GRV-073776 (null result on seckey_tweak_mul key == 0), and compiler-lowering findings FND-147089, FND-147798, and FND-122570."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "182-197"
    symbol: "run_api_ctime_tests (valid-only seckey negate/tweak_add/tweak_mul)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L182-L197"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "440-534"
    symbol: "run_api_ctime_tests (section 10 bad_keys loop omitting seckey negate and tweaks)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L440-L534"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "630-726"
    symbol: "secp521r1_ec_seckey_negate, secp521r1_ec_seckey_tweak_add, secp521r1_ec_seckey_tweak_mul"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L630-L726"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "783-838"
    symbol: "test_negative_and_boundary_apis (omits invalid seckey for tweak_add/tweak_mul and all failure zero checks)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L783-L838"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "106-128"
    symbol: "p521_eckey_privkey_tweak_add, p521_eckey_privkey_tweak_mul"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L106-L128"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "209-332"
    symbol: "p521_scalar_set_b66, p521_scalar_set_b66_seckey, p521_scalar_get_b66, p521_scalar_add, p521_scalar_mul"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L209-L332"
evidence_receipts:
  - claim: "p521/src/ctime_tests.c section 10 (L440-534) runs bad_keys[0..2] across 11 public APIs and omits secp521r1_ec_seckey_negate, secp521r1_ec_seckey_tweak_add, and secp521r1_ec_seckey_tweak_mul; section 2 (L182-197) runs only valid calls (ret == 1) without inspecting ktmp."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream code compiled or run."
  - claim: "Across all p521/ test and fuzz files, zero tests pass an invalid seckey66 to secp521r1_ec_seckey_tweak_add or secp521r1_ec_seckey_tweak_mul, and zero tests check 66-byte zero output after any failing call of negate, tweak_add, or tweak_mul."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Exhaustive git grep over p521/ at commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "Clean-room python3 -I 9x64 model across 2,612 vectors confirms unmodified production code rejects all invalid keys, out-of-range tweaks, zero mul tweaks, and zero-sum add tweaks with 0x00^66 and 0 mismatches, while dropping L678 or L721 cmov leaks non-zero key bytes on ret == 0."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Clean-room stdlib Python 3 model of C arithmetic and control flow; does not measure target-specific compiler codegen."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-075098"
    note: "Parent null result that raised terminal follow-up LEAD-auto-GRV-075098-2 answered here."
  - type: "cites"
    target: "FND-115972"
    note: "Prior vector-gap finding for missing tweak >= n tests on tweak_mul; this finding covers ctime_tests.c section 10 omissions, invalid seckey66 inputs, and failure-path zeroing across all three seckey APIs."
  - type: "cites"
    target: "FND-119909"
    note: "Parallel vector-gap finding on secp521r1_keypair_tweak_add whose follow-up #1 asked about seckey_tweak_add failure zeroing."
  - type: "cites"
    target: "FND-125602"
    note: "Parallel vector-gap finding on secp521r1_ec_pubkey_tweak_mul failure zeroing whose follow-up #2 asked about seckey_tweak_mul."
  - type: "cites"
    target: "GRV-079217"
    note: "Prior null result verifying secp521r1_ec_seckey_tweak_add zero-sum cancellation behavior."
  - type: "cites"
    target: "GRV-073776"
    note: "Prior null result verifying secp521r1_ec_seckey_tweak_mul rejects key == 0 via set_b66_seckey."
  - type: "cites"
    target: "FND-122570"
    note: "Separate Clang Thumb-1 and PPC32 backend lowering finding on p521_u64_subb."
follow_ups: []
---

## What the text says

In `p521/src/ctime_tests.c` (lines 440 to 534), section 10 marks three invalid secret keys (zero, exact group order `n`, and 66 `0xff` bytes) undefined and runs them across 11 public APIs, checking all-zero failure output for ECDSA signing. In `p521/src/test_verify.c` (lines 783 to 838), `test_negative_and_boundary_apis` tests invalid keys and tweak boundaries.

## The issue

This finding is about the external P-521 library `rbitcoin-org/libsecp521r1`, not SHRINCS. Both test programs omit negative coverage for `secp521r1_ec_seckey_negate`, `secp521r1_ec_seckey_tweak_add`, and `secp521r1_ec_seckey_tweak_mul` (`p521/src/p521_impl.h`, lines 630 to 726): section 10 of `ctime_tests.c` omits all three, no test passes an invalid secret key to either tweak function, and no test checks 66 zero output bytes on failure.

## Does it matter

Yes, as a regression-coverage defect. The current C code rejects invalid keys, out-of-range tweaks, zero multiplicative tweaks, and zero-sum additive tweaks without secret branches and zeroes `seckey66` via `p521_scalar_cmov`. Deleting that move at line 678 or 721 leaves original or key-derived bytes in `seckey66` on a zero return while every test still passes.

## What would fix it

Add all three secret-key functions to `p521/src/ctime_tests.c` section 10 for invalid keys, out-of-range tweaks, zero multiplicative tweaks, and zero-sum additive tweaks, and assert 66 zero output bytes after every failing call in `ctime_tests.c` and `test_verify.c`.

## Words I introduce

None.

---

## Detailed Technical Audit

### 1. Direct Answer to `LEAD-auto-GRV-075098-2` (`TASK-932688`)

1. **Yes, `p521/src/ctime_tests.c` section 10 (lines 440 to 534) omits all three APIs.** Section 10 runs `bad_keys[0..2]` (`0`, exact `n`, and `0xff^66`) under `SECP256K1_CHECKMEM_UNDEFINE` across 11 public APIs (`secp521r1_ec_seckey_verify`, `ec_pubkey_create`, `ecdsa_sign`, `ecdsa_sign_recoverable`, `ecdh`, `keypair_create`, `ellsq_create`, `ellsq_xdh`, `silentpayments_recipient_label_create`, `silentpayments_sender_create_outputs`, and `silentpayments_recipient_scan_outputs`), omitting `secp521r1_ec_seckey_negate`, `secp521r1_ec_seckey_tweak_add`, and `secp521r1_ec_seckey_tweak_mul`.
2. **In section 2 (`ctime_tests.c:182-197`), those three APIs run only on valid inputs (`ret == 1`).** `SECP256K1_CHECKMEM_UNDEFINE` does taint all 66 bytes of `ktmp` and `tweak` (including the top 7 spare bits), so Valgrind/MSan still flags data-flow-tainted branches on the success path; however, no concrete rejection path (`ret == 0`) or zeroed output (`0x00^66`) is ever exercised in `ctime_tests.c`.
3. **The current pinned C implementations (`p521/src/p521_impl.h:630-642, 659-682, 710-726`) do hold at the C source level.** Every rejection class returns `0`, writes `0x00^66` into `seckey66`, scrubs all stack scalars (`sec`, `term`, `factor`, and inner limb buffers), contains zero `secp521r1_declassify` calls, and avoids C-level secret-dependent branches (note: target-specific Clang backend lowerings on PowerPC and 32-bit SPARC V8 are already filed as `FND-147089`, `FND-147798`, and `FND-122570`).
4. **Across the entire repository, invalid secret keys for `tweak_add`/`tweak_mul` and failure-path output zeroing for all three APIs have zero test coverage.**

### 2. Complete Call-Site Census at Commit `5576d1da62415864b2046e0e208ad63f89d95258`

An exhaustive `git grep` over `p521/` finds every test call site:

| API | File & Lines | Inputs Tested | Return Checked | Zeroed `seckey66` Checked? |
| :--- | :--- | :--- | :--- | :--- |
| `secp521r1_ec_seckey_negate` | `ctime_tests.c:187` | Valid `ktmp` | `ret == 1` | N/A (not in section 10) |
| `secp521r1_ec_seckey_negate` | `test_verify.c:811` | `bad_keys[0..4]` (`0, n, n+1, 2^521, 0xff^66`) | `== 0` | **No** (`kcopy` discarded) |
| `secp521r1_ec_seckey_negate` | `test_verify.c:819, 1056` | Valid keys | `== 1` | N/A |
| `secp521r1_ec_seckey_tweak_add` | `ctime_tests.c:190` | Valid `ktmp`, valid `tweak` | `ret == 1` | N/A (not in section 10) |
| `secp521r1_ec_seckey_tweak_add` | `test_link.c:160`; `test_verify.c:540, 541, 734, 824` | Valid keys + valid/zero tweaks | `== 1` | N/A |
| `secp521r1_ec_seckey_tweak_add` | `test_verify.c:831` | Valid `sk`, `bad_keys[1]` (exact `n`, top 7 bits = 0) | `== 0` | **No** (`ktmp` overwritten at L834) |
| `secp521r1_ec_seckey_tweak_add` | `test_verify.c:836` | Valid `sk`, `neg_sk` (`-sk`) | `== 0` | **No** (`ktmp` goes out of scope) |
| `secp521r1_ec_seckey_tweak_mul` | `ctime_tests.c:193` | Valid `ktmp`, valid `tweak` | `ret == 1` | N/A (not in section 10) |
| `secp521r1_ec_seckey_tweak_mul` | `test_link.c:165` | Valid `sk_t`, valid `tweak` | `== 1` | N/A |
| `secp521r1_ec_seckey_tweak_mul` | `test_verify.c:826` | Valid `sk`, `zero66` | `== 0` | **No** (`ktmp` overwritten at L829) |

Summary of untested cases across all `p521/` test and fuzz files (`tests.c`, `test_verify.c`, `test_link.c`, `ctime_tests.c`, `tests_exhaustive.c`, `tests_exhaustive_order_impl.h`, `fuzz/fuzz_p521.c`):

- **Zero tests** pass any invalid `seckey66` (`0`, `n`, `n+1`, `2^521`, `0xff^66`) to `secp521r1_ec_seckey_tweak_add` or `secp521r1_ec_seckey_tweak_mul`.
- **Zero tests** pass a tweak with nonzero top 7 spare bits (`2^521` or `0xff^66`) to `secp521r1_ec_seckey_tweak_add` (and `FND-115972` separately noted missing `tweak >= n` for `tweak_mul`).
- **Zero tests** verify that `seckey66` equals `0x00^66` after any failing call of `secp521r1_ec_seckey_negate`, `secp521r1_ec_seckey_tweak_add`, or `secp521r1_ec_seckey_tweak_mul`.
- **Zero tests** in `ctime_tests.c` exercise any failure path (`ret == 0`) of any of the three functions.

### 3. Production C Code Verification (`p521_impl.h:630-726`, `eckey_impl.h:106-128`, `scalar_impl.h`)

1. **`secp521r1_ec_seckey_negate` (`p521_impl.h:630-642`):** Calls `p521_scalar_set_b66_seckey(&sec, seckey66)` (which sets `ov = (int)(hi != 0) | p521_sc_gte_n(w)`, reduces wide into `r`, sets `valid = (!ov) & (!is_zero(r))`, and `cmov`-zeroes `r` on `!valid`), performs `p521_scalar_cmov(&sec, &p521_scalar_zero, !ret)`, calls `p521_scalar_negate(&sec, &sec)` (masked 9-word subtraction of `p521_sc_n - a` using `volatile int vnonzero`, safe for in-place `r == a`, mapping `0 -> 0`), writes `seckey66` via `p521_scalar_get_b66`, and clears `sec`.
2. **`secp521r1_ec_seckey_tweak_add` (`p521_impl.h:659-682`, `eckey_impl.h:106-109`):** Validates `seckey66` via `p521_scalar_set_b66_seckey`, combines with bitwise `&=` (no short-circuit) against `secp521r1_ec_seckey_tweak_add_helper` (`p521_scalar_set_b66` for `overflow` on `>= n` or nonzero top 7 bits, bitwise `&` with `p521_eckey_privkey_tweak_add` which runs `p521_scalar_add` and `!p521_scalar_is_zero(key)` catching `sec + tweak == 0 mod n`), zeroes `sec` via `p521_scalar_cmov(&sec, &p521_scalar_zero, !ret)` at L678, writes `seckey66` at L679 (after all reads, so `seckey66 == tweak66` aliasing is also safe), and clears `sec` and `term`.
3. **`secp521r1_ec_seckey_tweak_mul` (`p521_impl.h:710-726`, `eckey_impl.h:124-128`):** Parses `factor` and `overflow` via `p521_scalar_set_b66`, validates `seckey66` via `p521_scalar_set_b66_seckey`, combines with bitwise `&=` and `&` against `(!overflow)` and `p521_eckey_privkey_tweak_mul` (`!p521_scalar_is_zero(tweak)` plus branchless `p521_scalar_mul`, whose prime order `n` guarantees nonzero product for valid operands), zeroes `sec` via `p521_scalar_cmov(&sec, &p521_scalar_zero, !ret)` at L721, writes `seckey66` at L722 (aliasing-safe), and clears `sec` and `factor`.

### 4. Clean-Room `python3 -I` Differential & Mutant Witness

A clean-room Python 3 (`python3 -I`, stdlib only) implementation of both the 128-bit and 32-bit-half paths of `p521_u64_addc`, `p521_u64_add3`, `p521_u64_subb`, `p521_sc_gte_n`, `p521_sc_csub_n`, `p521_mul64`, `p521_mul_acc`, `p521_scalar_set_b66(_wide/_seckey)`, `p521_scalar_get_b66`, `p521_scalar_is_zero`, `p521_scalar_negate`, `p521_scalar_cmov`, `p521_scalar_add`, `p521_scalar_mul`, and all three public APIs was executed against an exact big-integer oracle:

- **2,612 vectors checked, 0 mismatches** across `bad_keys` (`0`, `n`, `n+1`, `2^521`, `0xff^66`), all 127 nonzero top-7-bit prefixes (`hi in 1..127`), valid keys (`1`, `2`, `0x12345`, `(n-1)/2`, `n-1`, and `ctime_tests.c`'s `key`), zero tweaks, zero-sum tweaks (`n - sk`), out-of-range tweaks, and aliased `seckey66 == tweak66`. Every arithmetic invariant (`carry == 0`, `m2[9] == 0`, `flag in {0, 1}`, exact agreement between 128-bit and 32-bit-half helpers) held on all 2,612 cases.
- **Exact `ctime_tests.c` L182-197 trajectory** yielded `(r1, r2, r3) = (1, 1, 1)`.
- **Concrete mutant witness (deleting `p521_scalar_cmov` at `p521_impl.h:678` or `L721`):**
  - `secp521r1_ec_seckey_tweak_add(sk=0x12345, tw=n)` without L678: returns `0` while writing unchanged `sk = 0x00...00012345` back into `seckey66` (`test_verify.c:831` still passes).
  - `secp521r1_ec_seckey_tweak_add(sk=0x12345, tw=0xff^66)` without L678: returns `0` while writing `(sk + (2^528 - 1)) mod n` (tail `...63cf1ec4 != 0`).
  - `secp521r1_ec_seckey_tweak_mul(sk=0x12345, tw=n+1)` without L721: returns `0` while writing unchanged `sk = 0x00...00012345`.
  - `secp521r1_ec_seckey_tweak_mul(sk=0x12345, tw=0xff^66)` without L721: returns `0` while writing `(sk * (2^528 - 1)) mod n` (tail `...0b66263b != 0`).

### 5. Verified Pinned Blob Hashes (`PIN-EXT-ext-libsecp521r1`, commit `5576d1da62415864b2046e0e208ad63f89d95258`)

- `p521/src/ctime_tests.c`: `ae2df246c225fc0d39776ca1858ed25c598b32b4`
- `p521/src/p521_impl.h`: `96863a2cd061c76388cd4fe181b1edc6cbefa648`
- `p521/src/test_verify.c`: `1fb434483a53abc660fb0ad4d2fd02f4a6713806`
- `p521/src/eckey_impl.h`: `ffa2d7c46d333bc5c2ac4d9864092369fae28f3c`
- `p521/src/scalar_impl.h`: `8278df4baf268279963cdadd4825db7f699ccb2d`
- `p521/include/secp521r1.h`: `af846ba67a23e32a20e0dd7029c91af005a806dd`
