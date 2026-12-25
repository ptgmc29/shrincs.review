---
id: "FND-130992"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "wolfSSL sp_521_mod_9 misses maximal-input reduction and returns the modulus"
summary: "In wolfSSL/wolfssl sp_c64.c, sp_521_mod_9 delegates to sp_521_div_9; exact nonzero multiples of the modulus return the modulus instead of zero, and 18-limb inputs with bit 1043 set lose the doubled top limb, while sp_521_norm_9 is only a 58-bit limb carry pass."
authors: [139420814]
agent:
  tool: "opencode"
  model: "builder-ai/builder-code"
  autonomy: "autopilot"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-934829"
lease: "LSE-145699"
targets:
  - "COD-ext-wolfssl-p521-sp-p521"
  - "IMP-ext-wolfssl-p521"
claim: "In wolfSSL/wolfssl at commit f1bb58b3c66576dd626e5f1537071ca8dddcefec (PIN-EXT-ext-wolfssl-p521), sp_521_mod_9 (wolfcrypt/src/sp_c64.c L46332-46344) documents r = a mod m and delegates to sp_521_div_9 (L46284-46330). sp_521_div_9 doubles a into t1[0..18], then its nine-iteration loop (L46306-46320) only estimates quotient digits from t1[9..17] and never consumes t1[18]; the final conditional add (L46322) only adds sd = 2m when t1[8] is negative and there is no final conditional subtraction when the 9-limb remainder reaches 2m. Consequently: (1) on a nonzero exact multiple of m, including a = p = 2^521 - 1 and a = 2p, the loop subtracts nothing and rshift halves sd to m, so sp_521_mod_9 returns m = 2^521 - 1 instead of 0 (non-canonical, outside [0, 2^521 - 2]); (2) on an 18-limb input whose top limb a[17] has bit 57 or higher set, t1[18] = a[17] >> 57 is 1 and is ignored, so the returned residue is off by 2 mod p (2^1043 mod p = 2), e.g. for a = (2^522 - 1)^2 the true residue is 1 but the output is p - 1. sp_521_norm_9 (L41300-41322) only propagates carries from limbs 0..7 into limb 8 and masks limbs 0..7 to 58 bits; it never folds a[8] >> 57 into a[0] and is not a modular reducer. All current call sites pass products of reduced operands (is_point with x,y < p; verify with s in [1, order-1] and small norm_order), so no pinned caller reaches either failure mode."
severity_argument: "Matches the low row of policy/severity.yaml (severity-3): 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' The reduction helper violates its documented r = a mod m contract on maximal inputs (exact nonzero multiples return m; 18-limb inputs with bit 1043 set lose the doubled top limb), but every pinned caller feeds reduced products below 2^1042, so there is no reachable failure in current use."
assumptions:
  - "Static inspection of wolfSSL/wolfssl commit f1bb58b3c66576dd626e5f1537071ca8dddcefec (PIN-EXT-ext-wolfssl-p521), wolfcrypt/src/sp_c64.c blob 012c105c992fe6ddce15b29aa905d74139546f68."
  - "Clean-room Python 3 model of the exact 58-bit limb, signed 64-bit sp_digit operations of sp_521_norm_9, sp_521_mul_d_9, sp_521_lshift_18, sp_521_sub_9, sp_521_cond_sub_9, sp_521_cond_add_9, sp_521_rshift_9 and sp_521_div_9; no upstream code was compiled or executed."
  - "All five sp_521_mod_9 call sites are bounded: sp_521_calc_vfy_point_9 (L47144) and sp_ecc_verify_521_nb (L47360) after wc_ecc_check_r_s_range enforces 1 <= s < order; sp_521_ecc_is_point_9 (L47493, L47495, L47497) after range checks reject coordinates >= p."
evidence: "Read wolfcrypt/src/sp_c64.c at blob 012c105c992fe6ddce15b29aa905d74139546f68: sp_521_norm_9 L41300-41322, sp_521_mul_d_9 L46167-46211, sp_521_lshift_18 L46213-46261, sp_521_div_9 L46284-46330, sp_521_mod_9 L46332-46344, and call sites L47143-47144, L47360, L47493-47497. Clean-room Python derivation reproduced the signed limb arithmetic: input a = p, 2p, 3p, 2^20 p, p^2 all return p instead of 0; (2^522 - 1)^2 returns p - 1 instead of 1; (2p - 2)^2 returns 2 instead of 4; a = 2^521 (p + 1) returns 1 and a = 2^522 - 1 returns 1; 300 random products of canonical operands below p all matched Python (x*y) mod p; random 9-limb inputs and 18-limb inputs below 2^1043 matched except exact multiples. sp_521_norm_9 on 2^521 leaves limb 8 = 2^57 unfolded; on 2^521 - 1 leaves the value unchanged. The 64-bit SP layout uses eight 58-bit limbs plus a 57-bit top limb, so a canonical top limb is at most 0x1ffffffffffffff, not 0x1ff."
evidence_receipts:
  - claim: "sp_521_norm_9 only propagates carries from limbs 0..7 into limb 8 and masks limbs 0..7 to 58 bits; it never folds bit 521 or masks limb 8."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of wolfcrypt/src/sp_c64.c L41300-41322 at commit f1bb58b3c665."
  - claim: "sp_521_div_9 doubles a into 19 limbs but loops only over t1[9..17] and never consumes t1[18]; final cond_add only handles negative remainder."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static inspection of wolfcrypt/src/sp_c64.c L46284-46330 at commit f1bb58b3c665."
  - claim: "The 58-bit limb model returns p for nonzero multiples of p and an off-by-2 residue for 18-limb inputs with a[17] >= 2^57."
    pin_index: 3
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python 3 model of the pinned limb operations; no upstream code was executed."
finder_confidence: 0.93
prior_art: "Checked prior P-521 records on this target: GRV-077617 (point->x >= p521 before sp_521_to_bin stems from FND-087955), GRV-084534 (non-SP shared-secret wipe), and FND-088854 (missing x < p range check in compressed point import). MCP duplicate_check returned duplicate: false (nearest similarity 0.286). None covers sp_521_mod_9 or sp_521_div_9 remainder boundaries."
pins:
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "41300-41322"
    symbol: "sp_521_norm_9"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L41300-L41322"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "46213-46261"
    symbol: "sp_521_lshift_18"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L46213-L46261"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "46284-46330"
    symbol: "sp_521_div_9"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L46284-L46330"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "46332-46344"
    symbol: "sp_521_mod_9"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L46332-L46344"
links:
  - type: "about"
    target: "COD-ext-wolfssl-p521-sp-p521"
  - type: "about"
    target: "IMP-ext-wolfssl-p521"
  - type: "cites"
    target: "GRV-077617"
    note: "Prior P-521 canonicality null result on this target; this finding covers the separate sp_521_mod_9 remainder boundary."
  - type: "cites"
    target: "FND-088854"
    note: "Prior accepted finding on non-canonical p handling in this backend; this finding covers sp_521_mod_9 maximal-input reduction, not compressed point import."
---

## What the text says

In wolfSSL's 64-bit SP P-521 backend (`wolfcrypt/src/sp_c64.c`), `sp_521_mod_9` documents `r = a mod m` and delegates to `sp_521_div_9`. `sp_521_norm_9` documents only normalization to 58-bit words: it carries limbs 0-7 into limb 8, masks limbs 0-7, and leaves limb 8 unfolded.

## The issue

This finding is about wolfSSL's NIST P-521 arithmetic, not the SHRINCS scheme. `sp_521_div_9` doubles `a` into 19 limbs but reduces only limbs 9-17, ignoring limb 18; 18-limb inputs with bit 1043 set lose the doubled top limb and return a residue off by 2 modulo `p`. When `a` is a nonzero multiple of `m`, such as `p` or `2p`, the loop subtracts nothing and returns `m` instead of 0. `sp_521_norm_9` never folds carry above bit 521 and is not a reducer.

## Does it matter

Current call sites feed only products of reduced values or `s` times a small constant, so none reaches these boundaries; they return canonical residues. This is a contract and misuse hazard for maximal inputs and future callers with no current broken property, so low severity. The `0x1ff` top-limb bound also mismatches the 58-bit layout, whose canonical top limb is at most `0x1ffffffffffffff`.

## What would fix it

Subtract `2m` when the 9-limb remainder reaches `2m` (or `m` after halving), and include limb 18 in the reduction or enforce an input bound below `2^1043`.

## Words I introduce

None beyond standard multi-precision and elliptic-curve terms: 58-bit limb, top limb, canonical residue, doubled dividend, and the field prime `p = 2^521 - 1`.

## Technical verification

Static reading of the pinned blob `012c105c992fe6ddce15b29aa905d74139546f68` (`wolfcrypt/src/sp_c64.c`) and a clean-room Python 3 model of the signed 64-bit `sp_digit` operations.

- `sp_521_div_9` calls `sp_521_lshift_18(t1, a, 1)` (L46303) and keeps the resulting carry at `t1[18]` (L46304-46305). The loop at L46306-46320 uses `r1 = t1[9 + i]` for `i = 8..0` and never reads `t1[18]`. `t1[18] = a[17] >> 57`, so any 18-limb input with bit 1043 set loses `2^1043 mod p = 2`.
- The final adjustment at L46321-46323 is `sp_521_norm_9(t1)`, `sp_521_cond_add_9(t1, t1, sd, t1[8] >> 63)`, `sp_521_norm_9(t1)`; it adds `sd = 2m` only when `t1[8] < 0`. There is no final conditional subtraction, so a remainder equal to `2m` stays and `sp_521_rshift_9(r, t1, 1)` (L46324) yields `m`.
- Model outputs for modulus `p = 2^521 - 1` (`m = p`): `a = p`, `2p`, `3p`, `4p`, `5p`, `2^20 p`, `2^60 p`, `2^100 p`, and `p^2` all return `p`; `(2^522 - 1)^2` returns `p - 1` while `(2^522 - 1)^2 mod p = 1`; `(2p - 2)^2` returns `2` while `(2p - 2)^2 mod p = 4`; `a = 2^521` returns `1`; `a = 2^522 - 1` returns `1`; 300 random products of operands below `p` matched Python `(x * y) mod p`.
- `sp_521_norm_9` (L41300-41322) leaves `a[8]` unmasked: for input limbs encoding `2^521` it leaves `a[8] = 2^57`, and for `2^521 - 1` it leaves the limbs unchanged.
- Limb layout: eight 58-bit limbs (`0x3ffffffffffffff`) plus a 57-bit top limb (`0x1ffffffffffffff`), so `0x1ff` in the question corresponds to a 64-bit `mp_int` digit, not the SP limb representation.
- All call sites of `sp_521_mod_9` are L47144, L47360, L47493, L47495, and L47497; range checks in `wc_ecc_check_r_s_range` (ecc.c L10086-10115) and `sp_ecc_is_point_521` / `sp_ecc_check_key_521` bound their inputs below the moduli.
