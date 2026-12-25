---
id: "FND-107482"
type: "finding"
title: "Silent Payments sender runs variable-time wNAF on t_k and scanner branches on secret label_tweak"
summary: "In rbitcoin-org/libsecp521r1, sender_create_outputs declassifies t_k into variable-time wNAF despite requiring ecmult_gen_ctx and undocumented in silentpayments.md, while recipient_scan_outputs short-circuit branches on secret label_tweak untested by ctime_tests.c."
authors: [219947]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity-cli"
      role: "Primary source auditor for libsecp521r1 Silent Payments"
      guardrail_encountered: false
    - model: "gemini-4-neon"
      tool: "antigravity-cli"
      role: "Independent adversarial skeptic gate for TASK-086511"
      guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-086511"
lease: "LSE-117972"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Under policy/severity.yaml (severity-3), low covers a deviation with no plausible path to a broken core property, defense-in-depth defects, or edge-case inconsistencies. Leaking t_k does not expose shared_secret66, seckey_sum_scalar, scan_key66, or spend_seckey (protected by SHAKE256 preimage resistance and ECDLP), and p521/doc/silentpayments.md:29-35 already discloses variable-time t_k handling on the scanner path for upstream parity. However, (1) silentpayments.md omits the sender path even though secp521r1_silentpayments_sender_create_outputs requires a built blinded ecmult_gen_ctx at L177 and leaking t_k breaks sender-to-recipient unlinkability via B_spend = P_k - t_k*G, and (2) recipient_scan_outputs L683-684 branches directly via short-circuit || on secret label_tweak without secp521r1_declassify or constant-time selection, violating secp521r1_silentpayments.h:128 and untested because ctime_tests.c:402 and L529 pass label_lookup = NULL. Because valid label_tweak values in [1, n-1] leak only validity predicates and key secrecy/unforgeability remain intact, low is the accurate conservative severity."
claim: "Under rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, (1) p521_sp_create_output_tweak (p521/src/modules/silentpayments/main_impl.h:90-110) calls secp521r1_declassify on hash_ser at L105 so p521_sp_create_output_pubkey (L112-134) runs variable-time p521_eckey_pubkey_tweak_add (p521_ecmult_wnaf_g, secret-indexed p521_pre_g lookups, and p521_fe_inv_var) on t_k during secp521r1_silentpayments_sender_create_outputs (L278), even though L177 already mandates a built constant-time ecmult_gen_ctx and p521/doc/silentpayments.md:29-35 scopes its timing caveat solely to the scanner; and (2) secp521r1_silentpayments_recipient_scan_outputs (L680-696) decodes secret label_tweak via p521_scalar_set_b66 and immediately branches with short-circuit || at L684 (if (overflow || p521_scalar_is_zero(&label_tweak_scalar))) without secp521r1_declassify or constant-time masking, contradicting secp521r1_silentpayments.h:128 ('Constant time in scan_key66 and label_tweak66') and escaping Valgrind/Checkmem detection because p521/src/ctime_tests.c:402 and L529 pass label_lookup = NULL."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "SPC-nist-sp800-186-p521"
  - "SPC-net-node-p521-schnorr"
  - "CON-ecc-primitives-p521-vs-decaf448"
assumptions:
  - "A caller invokes secp521r1_silentpayments_sender_create_outputs or secp521r1_silentpayments_recipient_scan_outputs with a non-NULL label_lookup returning a classified label_tweak66 produced by secp521r1_silentpayments_recipient_label_create."
  - "The threat model includes local timing/cache observability and Valgrind/MSan secret-branch checking as enforced in p521/src/ctime_tests.c on this constant_time_claim: true library."
  - "All cited files were verified read-only at commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1 with git hash-object matching PIN-EXT-ext-libsecp521r1; no upstream C code was compiled or executed."
evidence: "Read-only commit-pinned inspection of PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258) plus standalone clean-room python3 -I verification modeling p521_ecmult_wnaf_g (WINDOW_G=13, P521_WNAF_LEN=522), unlinkability recovery B_spend = P_k - t_k*G, and the L683-684 short-circuit label_tweak branch. Verified p521/src/modules/silentpayments/main_impl.h:177 enforces ARG_CHECK(p521_ecmult_gen_context_is_built) in sender_create_outputs and L243 uses p521_ecmult_gen, yet L278 -> L125 calls p521_eckey_pubkey_tweak_add -> p521_ecmult -> p521_ecmult_wnaf_g and p521_ge_set_gej_var (p521_fe_inv_var) on declassified t_k (L105). Clean-room wNAF trace confirms secret-dependent divergence: t_k=1 gives bits_ng=1, is_high=0, adds=1, zero_skips=509, pre_g_idx=[0]; t_k=2^520-1 gives bits_ng=521, is_high=1, adds=20, zero_skips=273, pre_g_idx[:5]=[1789, 312, 1803, 1787, 1885]; t_k=n-1 gives bits_ng=1, is_high=1, adds=1, zero_skips=509, pre_g_idx=[0]. Verified L683-684 branches on (overflow || p521_scalar_is_zero(&label_tweak_scalar)) with zero secp521r1_declassify (unlike L213, L224, L234, L590), distinguishing >= n (overflow=1, skips is_zero), 0 (overflow=0, is_zero=1), and [1, n-1] (proceeds), while ctime_tests.c:402 and L529 both pass label_lookup = NULL. All Python assertions passed."
finder_confidence: 0.96
prior_art: "Checked MCP duplicate_check (multiple phrasings), list_findings(IMP-ext-libsecp521r1), upstream/main findings/ and graveyard/, and open/merged PRs on shrincsnet/shrincs.review. Prior findings on IMP-ext-libsecp521r1 cover distinct functions: FND-106428 (keypair_tweak_add under context_static), FND-106429 (ec_pubkey_tweak_mul early overflow/zero branches and ctime_tests omission), FND-106209 (ec_pubkey_cmp zero-fill), and FND-106430 (packed66 serializers). Prior graveyard GRV-071156 checked Silent Payments point decoding only. None cover sender_create_outputs variable-time t_k handling vs silentpayments.md or recipient_scan_outputs L684 secret label_tweak branching and ctime_tests.c label_lookup=NULL coverage gap."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "90-134"
    symbol: "p521_sp_create_output_tweak, p521_sp_create_output_pubkey"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L90-L134"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "157-292"
    symbol: "secp521r1_silentpayments_sender_create_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L157-L292"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "680-696"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs (label_tweak branch)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L680-L696"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/doc/silentpayments.md"
    blob: "28fca25dbfb66ed748d91e17e01faf407d6100d3"
    lines: "29-35"
    symbol: "Constant-time scope (upstream parity)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/doc/silentpayments.md#L29-L35"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "126-144"
    symbol: "secp521r1_silentpayments_recipient_label_create"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L126-L144"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "362-408"
    symbol: "Silent Payments ctime tests (label_lookup = NULL)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L362-L408"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "111-122"
    symbol: "p521_eckey_pubkey_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L111-L122"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "134-257"
    symbol: "p521_ecmult_wnaf_g, p521_ecmult"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L134-L257"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-106428"
    note: "Adjacent libsecp521r1 constant-time finding on keypair_tweak_add static-context wNAF fallback; this finding covers Silent Payments sender t_k wNAF and recipient_scan_outputs label_tweak branching."
  - type: "cites"
    target: "FND-106429"
    note: "Adjacent low-severity libsecp521r1 finding on unguarded secret-scalar early branch and ctime_tests.c omission in ec_pubkey_tweak_mul."
  - type: "cites"
    target: "GRV-071156"
    note: "Prior Silent Payments null result on point decoding; distinct from t_k declassification and label_tweak branching."
follow_ups:
  - title: "Does p521_sp_create_shared_secret scrub intermediate Jacobian buffers before returning on invalid key?"
    question: "In p521/src/modules/silentpayments/main_impl.h, when p521_sp_create_shared_secret computes the ECDH shared secret with a 66-byte secret scalar, does it explicitly scrub all intermediate Jacobian and affine point temporaries on both success and failure exits?"
    why: "Residual Jacobian coordinates from ECDH multiplication with scan_key66 or summed sender private keys can expose secret key material in memory disclosures or core dumps."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_silentpayments_recipient_scan_outputs handle duplicate output keys with distinct labels?"
    question: "In p521/src/modules/silentpayments/main_impl.h, when a transaction contains multiple identical 66-byte packed output keys and a non-NULL label_lookup callback is provided, does secp521r1_silentpayments_recipient_scan_outputs advance the output index k and report every matching labeled output without skipping or overwriting results?"
    why: "Silent Payments scanning must track output index k accurately across repeated outputs to avoid missed recipient funds or mismatched tweak scalars."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/doc/silentpayments.md` lines 29-35, the Silent Payments constant-time note states that tweak `t_k` is declassified before variable-time `p521_eckey_pubkey_tweak_add` because matching outputs are already branched on by the scanner. In `p521/include/secp521r1_silentpayments.h` line 128, `secp521r1_silentpayments_recipient_label_create` promises constant-time execution in `scan_key66` and `label_tweak66`.

## The issue

This concerns Silent Payments in `rbitcoin-org/libsecp521r1`, not SHRINCS itself. First, `secp521r1_silentpayments_sender_create_outputs` (`p521/src/modules/silentpayments/main_impl.h`, lines 157-292) mandates a built constant-time `ecmult_gen_ctx` at line 177, yet calls `p521_sp_create_output_pubkey` (line 278), which declassifies `hash_ser` at line 105 and runs variable-time wNAF on `t_k`, outside the scanner-only caveat. Second, `secp521r1_silentpayments_recipient_scan_outputs` (lines 680-696) decodes secret `label_tweak` and branches via short-circuit `||` at line 684 without `secp521r1_declassify` or masking, while `p521/src/ctime_tests.c` lines 402 and 529 pass `label_lookup = NULL`.

## Does it matter

Leaking `t_k` does not expose `shared_secret66`, `seckey_sum_scalar`, `scan_key66`, or spend keys, so key secrecy holds. Still, a local timing observer recovering `t_k` on the sender recovers `B_spend = P_k - t_k * G`, breaking payment unlinkability, and line 684 causes an untested secret-dependent branch on `label_tweak`.

## What would fix it

In `sender_create_outputs`, compute `t_k * G + B_spend` with `p521_ecmult_gen`, `p521_gej_add_ge`, and `p521_ge_set_gej`, or document the sender caveat. At line 684, use `p521_scalar_set_b66_seckey` with constant-time masking or explicit declassification, and test non-NULL `label_lookup` in `p521/src/ctime_tests.c`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Answer to `TASK-086511` & Security Boundary

- **Does leaking `t_k` expose `shared_secret66` or `seckey_sum_scalar`?** **No.** `t_k` is derived via `SHAKE256("libp521/v4" || ... || "sp/sharedsecret", shared_secret66 || ser32(k))` (`p521/src/modules/silentpayments/main_impl.h:90-108`). Recovering `shared_secret66` from `t_k` requires inverting SHAKE256, and recovering `seckey_sum_scalar` or `scan_key66` additionally requires solving P-521 ECDLP. Core key secrecy and unforgeability therefore remain intact.
- **Scanner caveat already documented (`p521/doc/silentpayments.md:29-35`):** For the recipient scanner, `silentpayments.md` explicitly discloses declassifying `t_k` before variable-time `p521_eckey_pubkey_tweak_add` for parity with upstream `libsecp256k1` because the scanner already branches on output matches.

### 2. Defect A — Undocumented Variable-Time `t_k` Execution in `sender_create_outputs` Despite Mandatory `ecmult_gen_ctx`

1. `secp521r1_silentpayments_sender_create_outputs` (`p521/src/modules/silentpayments/main_impl.h:157-292`) performs no output scanning and **already mandates a built blinded generator context** at L177 (`ARG_CHECK(p521_ecmult_gen_context_is_built(&ctx->ecmult_gen_ctx))`, used at L243).
2. Yet at L278 it invokes `p521_sp_create_output_pubkey` (L112-134) -> `p521_sp_create_output_tweak` (L90-110), which calls `secp521r1_declassify(ctx, hash_ser, sizeof(hash_ser))` at L105 and passes `t_k_scalar` into variable-time `p521_eckey_pubkey_tweak_add` (`p521/src/eckey_impl.h:111-122`).
3. `p521_eckey_pubkey_tweak_add` calls `p521_ecmult(&pt, &pt, &one, tweak)` (`p521/src/ecmult_impl.h:176-257`). Because `na = 1` gives `bits_na = 1 != 0`, `p521_ecmult` enters L230 (`p521_ecmult_wnaf_g`, `WINDOW_G = 13`, `P521_WNAF_LEN = 522`, L134-174) with secret-dependent branches on `is_high` and zero digits, variable doubling/addition counts, and secret-indexed lookups into the 2,048-entry `p521_pre_g` table (L252-255), followed by variable-time SafeGCD field inversion `p521_ge_set_gej_var` -> `p521_fe_inv_var` (`p521/src/group_impl.h:138`).
4. On the sender host, a local timing/cache observer who recovers `t_k` can subtract `t_k * G` from the published output key `P_k` to recover the recipient's static spend pubkey `B_spend = P_k - t_k * G`, breaking sender-to-recipient payment unlinkability — yet `p521/doc/silentpayments.md:29-35` restricts its timing caveat solely to scanning. Because L177 already requires `ecmult_gen_ctx`, replacing `p521_eckey_pubkey_tweak_add` on the sender path with `p521_ecmult_gen(&ctx->ecmult_gen_ctx, &tk_j, &t_k_scalar)` + `p521_gej_add_ge(&out_j, &tk_j, &b_spend)` + `p521_ge_set_gej(&out, &out_j)` eliminates the leak with zero API or context changes.

### 3. Defect B — Unguarded Secret Branch on `label_tweak` at L684 and Missing `ctime_tests.c` Coverage

1. `p521/include/secp521r1_silentpayments.h:128` explicitly documents `label_tweak66` as secret (`"Constant time in scan_key66 and label_tweak66."`). `secp521r1_silentpayments_recipient_label_create` (`main_impl.h:341-377`) declassifies only `label` and `ret` at L374-375, leaving `label_tweak66` classified (confirmed by `p521/src/ctime_tests.c:379-382` calling `SECP256K1_CHECKMEM_DEFINE(ltweak, 66)`).
2. Every other secret-scalar validity check in `p521/src/modules/silentpayments/main_impl.h` uses `p521_scalar_set_b66_seckey` paired with explicit `secp521r1_declassify` before branching (L212-214, L223-225, L233-236, L589-591).
3. In contrast, `secp521r1_silentpayments_recipient_scan_outputs` L683-684 runs `p521_scalar_set_b66(&label_tweak_scalar, label_tweak, &overflow)` followed directly by `if (overflow || p521_scalar_is_zero(&label_tweak_scalar))` — short-circuit `||` with **neither `secp521r1_declassify` nor constant-time masking**. Under Valgrind/Checkmem, any classified `label_tweak` returned by `label_lookup` triggers an immediate CT violation and branches differently across `>= n` (`overflow = 1`, skips `is_zero`), `0` (`overflow = 0`, `is_zero = 1`), and valid `[1, n-1]`.
4. Both Silent Payments CT test call sites in `p521/src/ctime_tests.c` (L402 and L529) pass `label_lookup = NULL`, leaving L680-696 completely unexercised.

### 4. Standalone Clean-Room Verification

Executed clean-room `python3 -I` model of `p521_ecmult_wnaf_g` (`WINDOW_G = 13`, `P521_WNAF_LEN = 522`), unlinkability subtraction `B_spend = P_k - t_k * G`, and L683-684 short-circuit branch classification:

- `t_k = 1`: `bits_ng = 1, is_high = 0, adds = 1, zero_skips = 509, pre_g_idx = [0]`
- `t_k = 2^520 - 1`: `bits_ng = 521, is_high = 1, adds = 20, zero_skips = 273, pre_g_idx[:5] = [1789, 312, 1803, 1787, 1885]`
- `t_k = n - 1`: `bits_ng = 1, is_high = 1, adds = 1, zero_skips = 509, pre_g_idx = [0]`
- `label_tweak` L683-684 trace: `zero` -> `overflow=0, is_zero=1` (evaluates RHS -> `continue`); `eq_n`/`gt_n` -> `overflow=1` (short-circuits RHS -> `continue`); `valid_1`/`valid_n_minus_1` -> proceeds to point subtraction.
- Result: `ALL ASSERTIONS PASSED` (`test_network: none`, no upstream C code executed).

### Attribution (Template C)

Source: `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, https://github.com/rbitcoin-org/libsecp521r1/tree/5576d1da62415864b2046e0e208ad63f89d95258, MIT license, `libsecp521r1` and `libsecp256k1` contributors. Read-only link-and-pin inspection; no verbatim upstream code blocks copied.
