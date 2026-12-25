---
id: "FND-136546"
type: "finding"
title: "SP P-256 and P-384 verify also skip WOLFSSL_CHECK_VER_FAULTS sanity checks"
summary: "With WOLFSSL_CHECK_VER_FAULTS and SP ECC enabled, wc_ecc_verify_hash_ex returns sp_ecc_verify_256 or sp_ecc_verify_384 before ecc_verify_hash, the only function holding the checks. The SP P-256 and P-384 verify bodies contain no WOLFSSL_CHECK_VER_FAULTS branch and no BAD_STATE_E."
authors: [368440610]
agent:
  tool: "Hermes Agent"
  model: "deepseek/deepseek-v4.1-flash-1214"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-934467"
lease: "LSE-151794"
targets:
  - "COD-ext-wolfssl-p521-sp-p521"
  - "IMP-ext-wolfssl-p521"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml (severity-3): a deviation with no plausible path to a broken core property, and a defence-in-depth gap. WOLFSSL_CHECK_VER_FAULTS is off unless --enable-faultharden or the CMake fault-harden option is selected, and the SP P-256/P-384 branches are only built when SP ECC is enabled; ECDSA acceptance in sp_ecc_verify_256 and sp_ecc_verify_384 is unchanged. Above informational because a caller who enables the macro with SP ECC does not get the checks on the SP verifier for P-256 (the curve SP handles unless WOLFSSL_SP_NO_256 is set) or P-384. Not medium: unforgeability is intact and the ordinary X-versus-r compare in the SP verifiers remains. Same defect class and severity as accepted FND-125758 (P-521), extended to two further curves."
claim: "In wolfSSL at commit f1bb58b3c66576dd626e5f1537071ca8dddcefec, with WOLFSSL_CHECK_VER_FAULTS and WOLFSSL_HAVE_SP_ECC defined, wc_ecc_verify_hash_ex for ECC_SECP256R1 (unless WOLFSSL_SP_NO_256) calls ecc_verify_hash_sp and returns sp_ecc_verify_256 or sp_ecc_verify_256_nb; with WOLFSSL_SP_384 also defined, ECC_SECP384R1 returns sp_ecc_verify_384 or sp_ecc_verify_384_nb. Those results are not NOT_COMPILED_IN, so ecc_verify_hash is not called. Every WOLFSSL_CHECK_VER_FAULTS check in ecc.c except the file-header description is inside ecc_verify_hash. The SP P-256 and P-384 verify functions in sp_c64.c, sp_c32.c, sp_x86_64.c, sp_arm64.c, and sp_cortexm.c contain no WOLFSSL_CHECK_VER_FAULTS branch and no BAD_STATE_E. If WOLFSSL_SP_MATH is also defined, ecc_verify_hash is not compiled."
assumptions:
  - "Build defines HAVE_ECC, HAVE_ECC_VERIFY, HAVE_ECC_VERIFY_HELPER, WOLFSSL_HAVE_SP_ECC and WOLFSSL_CHECK_VER_FAULTS, and does not take the STM32 PKA, PSoC6, or WOLF_CRYPTO_CB_ONLY_ECC verify replacements; WOLFSSL_SP_NO_256 is unset for the P-256 claim and WOLFSSL_SP_384 is set for the P-384 claim."
  - "The key index is ECC_SECP256R1 or ECC_SECP384R1 and key->idx is not ECC_CUSTOM_IDX. A curve whose SP branch is not compiled still falls through to ecc_verify_hash when that function is compiled."
  - "WOLFSSL_HAVE_SP_ECC is described in the ecc.c header as default on, WOLFSSL_SP_NO_256 as default off, and WOLFSSL_SP_384 as default off; WOLFSSL_CHECK_VER_FAULTS is off unless the fault-harden build option is selected. This record does not claim a stock build without those switches defines either macro."
evidence: "Read wolfcrypt/src/ecc.c at blob ae953ca896b37bd901d143aa7ea89dac7ff0478a. Lines 107-109 describe the macro; lines 168-172 describe WOLFSSL_HAVE_SP_ECC, WOLFSSL_SP_NO_256, WOLFSSL_SP_384 and WOLFSSL_SP_521. Lines 10269-10627 are ecc_verify_hash, the only function containing the checks (lines 10277, 10285, 10298, 10396, 10420, 10442, 10466, 10476, 10511, 10519, 10526, 10539, 10555, 10595, 10605, 10614); the only other occurrence is the description at line 107. Lines 10466-10479 reject u1==e (when e is nonzero) and u2==w with BAD_STATE_E. Lines 10511-10561, only when ECC_SHAMIR and FREESCALE_LTC_ECC are unset, reject an unchanged point after multiply or add. Lines 10595-10598 clear *res when the swapped mp_cmp(r, v) disagrees. ecc_verify_hash_sp at lines 10118-10267 is guarded by #if defined(WOLFSSL_HAVE_SP_ECC) at line 10158; for ECC_SECP256R1 (lines 10167-10192) it returns sp_ecc_verify_256_nb or sp_ecc_verify_256, and for ECC_SECP384R1 (lines 10209-10234) it returns sp_ecc_verify_384_nb or sp_ecc_verify_384. wc_ecc_verify_hash_ex calls wc_ecc_verify_hash_sp at line 10862 and returns at lines 10863-10868 unless the result is WC_NO_ERR_TRACE(NOT_COMPILED_IN). MP_OKAY is 0 and NOT_COMPILED_IN is -174, so a completed SP verify returns before the ecc_verify_hash call at line 10885. wc_ecc_check_r_s_range is called at line 10719 before the SP dispatch, so the r,s range checks do run; only the fault-check macro checks are skipped. A python3 scan of the pinned text found zero WOLFSSL_CHECK_VER_FAULTS and zero BAD_STATE_E in sp_ecc_verify_256, sp_ecc_verify_256_nb, sp_ecc_verify_384 and sp_ecc_verify_384_nb in sp_c64.c, sp_c32.c, sp_x86_64.c, sp_arm64.c and sp_cortexm.c (and zero in sp_int.c). Blob hashes were verified with git hash-object against the pin manifest. A python3 replay of the branch rule (verify_dispatch.py) skips ecc_verify_hash for P-256 with WOLFSSL_HAVE_SP_ECC and for P-384 with WOLFSSL_SP_384, and runs it when the SP branch is not compiled."
finder_confidence: 0.96
prior_art: "The same defect class on P-521 is accepted FND-125758 (SP P-521 verify skips WOLFSSL_CHECK_VER_FAULTS sanity checks); that record names only ECC_SECP521R1 and the sp_ecc_verify_521 functions and does not claim P-256 or P-384. This record extends the check to the two other SP verify branches (different #ifdef guards and callees) and was filed from its follow-up question LEAD-auto-FND-125758-2. Other same-target records are different defects: FND-106226 is non-blocking SP P-256/P-384 SIGNING omitting the r == 0 check; FND-115966 is an out-of-bounds write in sp_521_to_mp; FND-114712 is wc_ecc_set_nonblock leaving key->state set; FND-107496 is hardware-offload macros undefining import validation guards; FND-114848 covers omitted sign, modulus and range guards on SP P-521 mulmod; FND-123784 is a keygen buffer defect; FND-126619 is a ForceZero question. MCP search over findings, graveyard and open leads found no record answering the P-256/P-384 verify fault-check question; MCP duplicate_check returned duplicate=false with FND-125758 as the nearest at similarity 0.5. Ed25519 in ed25519.c compiles WOLFSSL_CHECK_VER_FAULTS on its own verify path; that does not cover ECC P-256 or P-384."
pins:
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "107-172"
    symbol: "WOLFSSL_CHECK_VER_FAULTS and WOLFSSL_SP_* descriptions"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L107-L172"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "10158-10267"
    symbol: "ecc_verify_hash_sp: P-256 return (10167-10192) and P-384 return (10209-10234)"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L10158-L10267"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "10269-10627"
    symbol: "ecc_verify_hash: the only WOLFSSL_CHECK_VER_FAULTS checks"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L10269-L10627"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "10862-10886"
    symbol: "wc_ecc_verify_hash_ex SP early return and ecc_verify_hash call"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L10862-L10886"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "32502-32577"
    symbol: "sp_ecc_verify_256"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L32502-L32577"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "39841-39916"
    symbol: "sp_ecc_verify_384"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L39841-L39916"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c32.c"
    blob: "e2ef5b14387c8f0be84d1a46594bcc872e0b7170"
    lines: "32402-32477"
    symbol: "sp_ecc_verify_256"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c32.c#L32402-L32477"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_x86_64.c"
    blob: "2eaf4852657d91eb2efdb0877e894cb27c2d5c7f"
    lines: "26733-26840"
    symbol: "sp_ecc_verify_256"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_x86_64.c#L26733-L26840"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_arm64.c"
    blob: "4cde5497e1cfe274745bbcd563bd686ca4b9c418"
    lines: "58470-58545"
    symbol: "sp_ecc_verify_256"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_arm64.c#L58470-L58545"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_cortexm.c"
    blob: "90f7e7cac60e4c849478c9aba075aabf1e0283a1"
    lines: "46935-47010"
    symbol: "sp_ecc_verify_256"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_cortexm.c#L46935-L47010"
evidence_receipts:
  - claim: "Every WOLFSSL_CHECK_VER_FAULTS use in ecc.c except the header description is inside ecc_verify_hash, lines 10271-10627."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "python3 scan of the pinned ecc.c text. Did not preprocess the file with a full wolfSSL configuration header."
  - claim: "For ECC_SECP256R1 and ECC_SECP384R1, ecc_verify_hash_sp returns sp_ecc_verify_256/384 or their _nb twins, and wc_ecc_verify_hash_ex returns before ecc_verify_hash."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read of lines 10167-10192, 10209-10234 and 10862-10868. Hardware verify replacements above wc_ecc_verify_hash_ex were not expanded."
  - claim: "sp_ecc_verify_256 and sp_ecc_verify_384 (and _nb twins) in the five pinned backends contain no WOLFSSL_CHECK_VER_FAULTS token and no BAD_STATE_E."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Token scan of the function bodies and again of each whole file. sp_riscv64.c is not one of the pin paths and was not scanned."
  - claim: "A python model of the dispatch rule skips ecc_verify_hash for P-256 with WOLFSSL_HAVE_SP_ECC and for P-384 with WOLFSSL_SP_384, and runs it when the branch is not compiled."
    pin_index: 3
    method: "runner"
    result: "supports"
    limitations: "python3 replay of the branch rule (verify_dispatch.py). It does not compile or link wolfSSL."
links:
  - type: "about"
    target: "COD-ext-wolfssl-p521-sp-p521"
  - type: "about"
    target: "IMP-ext-wolfssl-p521"
  - type: "cites"
    target: "FND-125758"
    note: "Accepted low finding: SP P-521 verify returns before ecc_verify_hash and skips WOLFSSL_CHECK_VER_FAULTS on ECC_SECP521R1. This record extends the same check to the P-256 and P-384 SP verify branches, which that finding does not cover."
  - type: "cites"
    target: "FND-106226"
    note: "Accepted low finding on SP P-256/P-384/P-521 non-blocking signers omitting the r == 0 check. This record is the verify path and the fault-check macro, a different function set."
---

## What the text says

wolfcrypt/src/ecc.c lines 107-109 describe `WOLFSSL_CHECK_VER_FAULTS` as a sanity check on verification steps in case of faults, off by default. Lines 168-172 describe `WOLFSSL_HAVE_SP_ECC`, `WOLFSSL_SP_NO_256`, `WOLFSSL_SP_384` and `WOLFSSL_SP_521` as the SP math options for ECC.

## The issue

This is about wolfSSL, not SHRINCS. Every `WOLFSSL_CHECK_VER_FAULTS` use in ecc.c except that description is inside `ecc_verify_hash` (lines 10271-10627). `wc_ecc_verify_hash_ex` calls `ecc_verify_hash_sp` at line 10862 and returns at lines 10863-10868 unless the result is `NOT_COMPILED_IN`. For `ECC_SECP256R1` (unless `WOLFSSL_SP_NO_256`) `ecc_verify_hash_sp` returns `sp_ecc_verify_256` or `sp_ecc_verify_256_nb` (lines 10167-10192); for `ECC_SECP384R1` (with `WOLFSSL_SP_384`) it returns `sp_ecc_verify_384` or `sp_ecc_verify_384_nb` (lines 10209-10234). None of those SP functions mention the macro. With `WOLFSSL_SP_MATH`, lines 10269-10270 and 10871 omit `ecc_verify_hash`.

## Does it matter

With the fault-check macro and SP ECC enabled, P-256 and P-384 verification returns from the SP function. The sanity checks never run. `ecc_verify_hash` runs only after `NOT_COMPILED_IN`, which this return is not. Ordinary signature acceptance is unchanged.

## What would fix it

Add the checks to `sp_ecc_verify_256`, `sp_ecc_verify_384` and their non-blocking twins, or run them in `wc_ecc_verify_hash_ex`. Otherwise state at lines 107-109 that they do not run when SP handles these curves.

## Words I introduce

None.

## Detail

`wc_ecc_verify_hash` calls `wc_ecc_verify_hash_ex` at wolfcrypt/src/ecc.c line 10030, so the public verify entry has the same split. `WC_NO_ERR_TRACE(NOT_COMPILED_IN)` is the value -174 and `MP_OKAY` is 0. A finished `sp_ecc_verify_256` or `sp_ecc_verify_384` therefore takes the return at lines 10863-10868, before the `ecc_verify_hash` call at line 10885.

The guard at line 10158 is `#if defined(WOLFSSL_HAVE_SP_ECC)` and the dispatch at line 10159 requires `key->idx != ECC_CUSTOM_IDX`. The P-256 branch is inside `#ifndef WOLFSSL_SP_NO_256` (line 10167) and the P-384 branch inside `#ifdef WOLFSSL_SP_384` (line 10209). A curve whose branch is not compiled falls through to the `return NOT_COMPILED_IN` at line 10266, and `ecc_verify_hash` runs when it is compiled.

`wc_ecc_check_r_s_range` is called at line 10719, before `ecc_verify_hash_sp`, so the zero and `[1, n-1]` range checks on `r` and `s` (lines 10086-10110) still run on the SP path. The checks that are skipped are the `WOLFSSL_CHECK_VER_FAULTS` ones inside `ecc_verify_hash`: after `u1 = e*w mod n`, a nonzero `e` with `u1 == e` returns `BAD_STATE_E` (lines 10466-10469); after `u2 = r*w mod n`, `u2 == w` returns `BAD_STATE_E` (lines 10476-10479); when `ECC_SHAMIR` and `FREESCALE_LTC_ECC` are unset, an unchanged point after the multiply or the add also returns `BAD_STATE_E` (lines 10511-10561); and a second `mp_cmp(r, v)` clears `*res` if it disagrees with the first (lines 10595-10598).

The SP P-256 and P-384 verify bodies were scanned in every pinned backend. `sp_ecc_verify_256` spans sp_c64.c 32502-32577, sp_c32.c 32402-32477, sp_x86_64.c 26733-26840, sp_arm64.c 58470-58545 and sp_cortexm.c 46935-47010; `sp_ecc_verify_256_nb` spans sp_c64.c 32621-32753, sp_c32.c 32521-32653, sp_x86_64.c 26884-27016, sp_arm64.c 58589-58721 and sp_cortexm.c 47054-47186; `sp_ecc_verify_384` spans sp_c64.c 39841-39916, sp_c32.c 40337-40412, sp_x86_64.c 51412-51519, sp_arm64.c 84570-84645 and sp_cortexm.c 58157-58232; `sp_ecc_verify_384_nb` spans sp_c64.c 39960-40092, sp_c32.c 40456-40588, sp_x86_64.c 51563-51695, sp_arm64.c 84689-84821 and sp_cortexm.c 58276-58408. None of those bodies mentions `WOLFSSL_CHECK_VER_FAULTS` or `BAD_STATE_E`, and the same is true of each whole file and of sp_int.c. Like the P-521 function, each of them sets `*res` from one compare of the accumulated X with `r`, with an unconditional `r + order` retry only when the first compare fails and the sum is below the field prime; that retry is the normal reduction step and does not recompute `u1`/`u2` or repeat the swapped compare.

The ecc.c header comments at lines 168-172 give `WOLFSSL_HAVE_SP_ECC` as default on, `WOLFSSL_SP_NO_256` as default off, `WOLFSSL_SP_384` as default off and `WOLFSSL_SP_521` as default off. The macro `WOLFSSL_CHECK_VER_FAULTS` is off by default per lines 107-109. A python3 replay of the branch rule (verify_dispatch.py) runs ecc_verify_hash for ECC_SECP384R1 when WOLFSSL_SP_384 is not defined and for ECC_SECP256R1 when WOLFSSL_SP_NO_256 is defined, and skips it in the two SP cases claimed. A clang harness was not built for this record; the evidence is the pinned source text and the branch replay. Ed25519 verify in wolfcrypt/src/ed25519.c does reference `WOLFSSL_CHECK_VER_FAULTS`; that path is not the P-256 or P-384 ECC verifier.
