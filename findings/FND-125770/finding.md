---
id: "FND-125770"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "wolfSSL WOLFSSL_ECC_BLIND_K omits ecc_put_k wipe of key->ku on async, cofactor-OOM, and FP_WOULDBLOCK exits"
summary: "In wolfSSL f1bb58b3 wolfcrypt/src/ecc.c, WOLFSSL_ECC_BLIND_K unblinds the private key into key->ku via ecc_get_k() and wipes it via ecc_put_k(), but async ECDH/keygen/sign branches, a cofactor OOM return, and FP_WOULDBLOCK yields return without wiping key->ku."
authors: [200764]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - tool: "spark-shrincs-worker"
      model: "Qwen4-35B-A3B"
      role: "initial draft"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-923762"
lease: "LSE-139344"
targets: ["COD-ext-wolfssl-p521-sp-p521"]
pins:
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "101-106"
    symbol: "WOLFSSL_ECC_BLIND_K documentation"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L101-L106"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "429-501"
    symbol: "ecc_get_k, ecc_forcezero_k, ecc_put_k, wc_ecc_key_get_priv"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L429-L501"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "5111-5120"
    symbol: "wc_ecc_free_async"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L5111-L5120"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "5270-5312"
    symbol: "wc_ecc_shared_secret_gen_sync (cofactor OOM early return at L5299-5300)"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L5270-L5312"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "5529-5635"
    symbol: "wc_ecc_shared_secret_gen_sync errout and wc_ecc_shared_secret_gen_async"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L5529-L5635"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "6048-6154"
    symbol: "ecc_make_pub_sw"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L6048-L6154"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "8276-8437"
    symbol: "wc_ecc_sign_hash_ex (SP FP_WOULDBLOCK skip and async hardware branch)"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L8276-L8437"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfssl/wolfcrypt/ecc.h"
    blob: "977b0d9f2fd927d572598c8b82daf527daea574a"
    lines: "686-710"
    symbol: "ecc_get_k, ecc_put_k, wc_ecc_key_get_priv"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfssl/wolfcrypt/ecc.h#L686-L710"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "46079-46123"
    symbol: "sp_ecc_secret_gen_521_nb"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L46079-L46123"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "46777-46835"
    symbol: "sp_ecc_sign_521_nb"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L46777-L46835"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_int.c"
    blob: "e275dce512a4be1c5ecb6e430b79a03256a55a59"
    lines: "5618-5646"
    symbol: "sp_clear, sp_forcezero"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_int.c#L5618-L5646"
links:
  - type: "about"
    target: "COD-ext-wolfssl-p521-sp-p521"
  - type: "cites"
    target: "FND-105608"
  - type: "cites"
    target: "FND-114712"
  - type: "cites"
    target: "GRV-070566"
claim: "At wolfSSL/wolfssl commit f1bb58b3c66576dd626e5f1537071ca8dddcefec (PIN-EXT-ext-wolfssl-p521), under WOLFSSL_ECC_BLIND_K, ecc_get_k() (wolfcrypt/src/ecc.c:429-439) writes the unmasked private scalar into key->ku and ecc_put_k() (ecc.c:493-496) clears key->ku (and key->ku->raw under HAVE_WOLF_BIGINT) via mp_forcezero(), yet five exit paths in wolfcrypt/src/ecc.c return without calling ecc_put_k(): (1) wc_ecc_shared_secret_gen_async() (ecc.c:5548-5635) calls ecc_get_k() at L5581-5582/5596/5602 under HAVE_CAVIUM_V or HAVE_INTEL_QA and neither it nor ecc_shared_secret_point() (L5730-5784) / wc_ecc_free_async() (L5111-5119) calls ecc_put_k() on error or completion; (2) ecc_make_pub_sw() (ecc.c:6048-6154) calls ecc_get_k() at L6057-6058/6067/6070, and its HAVE_INTEL_QA async branch (L6064-6075) bypasses the else block holding ecc_put_k(key) at L6150; (3) wc_ecc_sign_hash_ex() async hardware branch (ecc.c:8364-8437, reached on P-521 when !WOLFSSL_HAVE_SP_ECC or !WOLFSSL_SP_521) calls ecc_get_k() at L8407-8408/8416/8422 and returns at L8434 with no ecc_put_k() there or in wc_ecc_sign_hash_async() (L7367-7464) / wc_ecc_free_async(); (4) wc_ecc_shared_secret_gen_sync() (ecc.c:5274, 5297-5301) under HAVE_ECC_CDH && WOLFSSL_SMALL_STACK on cofactor != 1 curves returns MEMORY_E directly at L5300 on XMALLOC failure, bypassing errout and ecc_put_k() at L5541; and (5) on P-521 non-blocking SP ECDH (ecc.c:5536-5542) and ECDSA (ecc.c:8281-8293), gating ecc_put_k() on err != FP_WOULDBLOCK leaves the exact unmasked 521-bit private scalar in key->ku on every yield (295 ECDH yields, 216 ECDSA yields) and persistently after cancellation via wc_ecc_set_nonblock(key, NULL), even though resumed calls re-invoke ecc_get_k() and sp_ecc_secret_gen_521_nb / sp_ecc_sign_521_nb copy the scalar into nb_ctx."
severity_argument: "low (policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). Leaving the unmasked private scalar in key->ku (and key->ku->raw.buf on async hardware paths) defeats the defense-in-depth memory-protection invariant of WOLFSSL_ECC_BLIND_K until the next synchronous ecc_put_k() or wc_ecc_free(), but does not break ECDH or ECDSA correctness and requires a separate process-memory disclosure primitive to read key->ku."
assumptions:
  - "wolfSSL/wolfssl commit f1bb58b3c66576dd626e5f1537071ca8dddcefec (PIN-EXT-ext-wolfssl-p521), compiled with WOLFSSL_ECC_BLIND_K."
  - "Async hardware omissions require WOLFSSL_ASYNC_CRYPT and WC_ASYNC_ENABLE_ECC (plus WC_ASYNC_ENABLE_ECC_KEYGEN for ecc_make_pub_sw) with HAVE_CAVIUM_V or HAVE_INTEL_QA; the wc_ecc_sign_hash_ex async hardware branch additionally requires !WOLFSSL_SP_MATH and either !WOLFSSL_HAVE_SP_ECC or !WOLFSSL_SP_521 for P-521."
  - "The cofactor OOM omission requires HAVE_ECC_CDH, WOLFSSL_SMALL_STACK, WC_ECC_FLAG_COFACTOR, a curve with cofactor != 1 (not NIST P-521, whose cofactor is 1), and XMALLOC returning NULL."
  - "The P-521 non-blocking FP_WOULDBLOCK persistence requires WC_ECC_NONBLOCK and WOLFSSL_SP_NONBLOCK (with WOLFSSL_HAVE_SP_ECC, WOLFSSL_SP_521, WOLFSSL_SP_NO_MALLOC), compiled and empirically reproduced offline inside a --network none container."
evidence: "Static full-file audit of every ecc_get_k() and ecc_put_k() call site in wolfcrypt/src/ecc.c at f1bb58b3c66576dd626e5f1537071ca8dddcefec plus clean-room empirical C reproduction (evidence/poc_blind_k_ku.c, evidence/results.txt) compiled with gcc -O2 against the pinned wolfSSL f1bb58b3 source inside a --network none Docker container. Output confirms key->ku is all-zero after synchronous export and synchronous ECDH (ku_zero=1), retains the exact unmasked 66-byte P-521 private scalar after a single FP_WOULDBLOCK yield in both wc_ecc_shared_secret and wc_ecc_sign_hash and after detaching via wc_ecc_set_nonblock(&key, NULL) (ku_zero=0, ku_used=9, matches_priv=1), and that wiping key->ku via ecc_put_k(&key) on every yield (295 ECDH yields, 216 ECDSA yields) still completes with an identical ECDH shared secret (matches_sync=1) and a verified ECDSA signature (verified=1)."
finder_confidence: 0.96
prior_art: "Checked upstream/main findings/ and graveyard/ plus MCP duplicate_check (max similarity 0.25, duplicate: false). Extends and is distinct from FND-105608 (which covers caller-owned key->nb_ctx retention in wc_ecc_free and XMEMSET in wc_ecc_set_nonblock, not WOLFSSL_ECC_BLIND_K key->ku), FND-114712 (which covers missing key->state reset in wc_ecc_set_nonblock and explicitly notes it does not claim WOLFSSL_ECC_BLIND_K key->ku zeroization), and GRV-070566 (which verified HAVE_ECC_CDH k_lcl cleanup on errout without examining the L5299-5300 early return, async hardware paths, or FP_WOULDBLOCK ecc_put_k skip)."
follow_ups:
  - title: "Do hardware-port and PKCS#11 callers of wc_ecc_key_get_priv() clear key->ku via ecc_put_k() under WOLFSSL_ECC_BLIND_K?"
    question: "In wolfSSL f1bb58b3, wolfcrypt/src/ecc.c exposes wc_ecc_key_get_priv() which invokes ecc_get_k() and unblinds the private scalar into key->ku, while ecc_put_k() is WOLFSSL_LOCAL. Do hardware-port, SAKKE, and PKCS#11 callers (such as psoc6_crypto.c:2185, nuvoton_cb_pk.c:667/755, sec_qoriq_cb.c:429/593, stm32.c:6715, sakke.c:861/906/986/1105/1388, and wc_pkcs11.c:50) clear key->ku after calling wc_ecc_key_get_priv()?"
    why: "If external port or PKCS#11 callers unblind key->ku through wc_ecc_key_get_priv() without calling ecc_put_k(), the unmasked private scalar remains in key->ku across every operation on those backends."
    targets: ["COD-ext-wolfssl-p521-sp-p521"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does ecc_sign_hash_sw() clear pubkey->ku on multi-iteration ECDSA retries under WOLFSSL_ECC_BLIND_K?"
    question: "In wolfSSL f1bb58b3 wolfcrypt/src/ecc.c:7952-8013, ecc_sign_hash_sw() calls ecc_get_k(pubkey) to unblind the ephemeral ECDSA nonce k on the temporary key and on retry calls mp_forcezero(pubkey->k) at line 8006 without calling ecc_put_k(pubkey) or ecc_forcezero_k(pubkey). Does pubkey->ku or pubkey->kb retain nonce material across loop iterations before wc_ecc_free(pubkey)?"
    why: "An uncleaned ephemeral nonce blind/unblinded scratch copy on retry could leave stale nonce limbs in memory if signing retries or terminates on an intermediate iteration."
    targets: ["COD-ext-wolfssl-p521-sp-p521"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---
## What the text says

In `wolfcrypt/src/ecc.c`, lines 101-106, `WOLFSSL_ECC_BLIND_K` states that the private key is never stored unprotected and an unmasked copy is computed each time it is needed. `ecc_get_k()` (lines 429-439) writes the unmasked scalar into `key->ku`, and `ecc_put_k()` (lines 493-496) clears `key->ku` with `mp_forcezero()`.

## The issue

This finding concerns wolfSSL, not SHRINCS itself. Five callers of `ecc_get_k()` in `wolfcrypt/src/ecc.c` return without calling `ecc_put_k()`: the async hardware branches in `wc_ecc_shared_secret_gen_async()` (lines 5548-5635), `ecc_make_pub_sw()` (lines 6057-6076), and `wc_ecc_sign_hash_ex()` (lines 8364-8437); the cofactor allocation error return in `wc_ecc_shared_secret_gen_sync()` (lines 5297-5301); and the non-blocking `FP_WOULDBLOCK` returns in `wc_ecc_shared_secret_gen_sync()` (lines 5536-5542) and `wc_ecc_sign_hash_ex()` (lines 8281-8293), even though resumed P-521 calls re-invoke `ecc_get_k()` and copy the scalar into the non-blocking context.

## Does it matter

The unmasked P-521 private scalar remains in `key->ku` (and `key->ku->raw.buf` on async hardware paths) after the call returns or is cancelled via `wc_ecc_set_nonblock(key, NULL)`, undermining the memory-protection purpose of key blinding. It is a defense-in-depth hygiene gap and does not break signing or ECDH correctness by itself.

## What would fix it

Call `ecc_put_k()` unconditionally on `FP_WOULDBLOCK` returns, route the cofactor allocation error through `errout`, and call `ecc_put_k()` on async error exits and in `wc_ecc_free_async()` after async hardware completion.

## Words I introduce

- unmasked copy: the plaintext private scalar `key->k XOR key->kb` materialized in `key->ku` by `ecc_get_k()`.
- async hardware path: the `HAVE_CAVIUM_V` and `HAVE_INTEL_QA` offload branches under `WOLFSSL_ASYNC_CRYPT` and `WC_ASYNC_ENABLE_ECC`.

## Detailed write-up

### 1. Complete `ecc_get_k()` / `ecc_put_k()` lifecycle audit at `f1bb58b3`

Under `WOLFSSL_ECC_BLIND_K` (`PIN-EXT-ext-wolfssl-p521`, `wolfcrypt/src/ecc.c` blob `ae953ca896b37bd901d143aa7ea89dac7ff0478a`, `wolfssl/wolfcrypt/ecc.h` blob `977b0d9f2fd927d572598c8b82daf527daea574a`):

- `ecc_get_k(ecc_key* key)` (`ecc.c:429-439`) computes `mp_xor_ct(key->k, key->kb, ECC_BLIND_K_BYTES(key), key->ku)` and returns `key->ku`.
- `ecc_put_k(ecc_key* key)` (`ecc.c:493-496`) calls `mp_forcezero(key->ku)`. Across all three math backends (`sp_int.c:5618-5646`, `tfm.c:5098-5122`, `integer.c:171-191`), `mp_forcezero()` calls `ForceZero()` on the digit array and, under `HAVE_WOLF_BIGINT`, also calls `wc_bigint_zero(&a->raw)`.
- Synchronous P-521 paths consistently call `ecc_put_k()` on exit: `deterministic_sign_helper` (`ecc.c:7722`), `ecc_sign_hash_sw` (`ecc.c:8013`), `ecc_check_privkey_gen` (`ecc.c:11773`), `_ecc_validate_public_key` SP and MP branches (`ecc.c:12121, 12130, 12139, 12148, 12157, 12245`), `_ecc_export_ex` (`ecc.c:12876, 12928`), and `ecc_check_privkey_range` (`ecc.c:13145, 13152, 13177`).

Auditing every `ecc_get_k()` call site in `wolfcrypt/src/ecc.c` reveals five paths that omit `ecc_put_k()`:

### 2. Async hardware offload paths (3 functions; zero `ecc_put_k()` on error or completion)

1. **`wc_ecc_shared_secret_gen_async()` (`ecc.c:5548-5635`) — applies to P-521 even with `WOLFSSL_HAVE_SP_ECC + WOLFSSL_SP_521`:**
   - `ecc_shared_secret_point()` (`ecc.c:5730-5734`) dispatches directly to `wc_ecc_shared_secret_gen_async()` whenever `WOLFSSL_ASYNC_CRYPT && WC_ASYNC_ENABLE_ECC` and `private_key->asyncDev.marker == WOLFSSL_ASYNC_MARKER_ECC`.
   - Under `HAVE_CAVIUM_V || HAVE_INTEL_QA`, `ecc.c:5581-5582` calls `wc_mp_to_bigint_sz(ecc_get_k(private_key), &ecc_get_k(private_key)->raw, keySz)` (materializing the unmasked private scalar into **both** `private_key->ku->dp` and the heap buffer `private_key->ku->raw.buf`), and `L5596` (`NitroxEcdh`) or `L5602` (`IntelQaEcdh`) invokes `ecc_get_k(private_key)` again.
   - `wc_ecc_shared_secret_gen_async()` returns at `L5634` without calling `ecc_put_k(private_key)` on immediate error (`L5581-5593`), synchronous return, or hardware completion.
   - On completion in `ecc_shared_secret_point()` (`ecc.c:5777-5783`), cleanup calls `wc_ecc_free_async(private_key)` (`ecc.c:5111-5119`), which only frees `key->r`, `key->s`, `key->e`, and `key->signK` — it never calls `ecc_put_k(private_key)`.

2. **`ecc_make_pub_sw()` (`ecc.c:6048-6154`) — applies to P-521 even with `WOLFSSL_HAVE_SP_ECC + WOLFSSL_SP_521`:**
   - `L6057-6058` unconditionally calls `ecc_get_k(key)` for range checking.
   - Under `WOLFSSL_ASYNC_CRYPT && WC_ASYNC_ENABLE_ECC_KEYGEN && HAVE_INTEL_QA`, when `err == MP_OKAY && key->asyncDev.marker == WOLFSSL_ASYNC_MARKER_ECC` (`L6064-6075`), it calls `wc_mp_to_bigint_sz(ecc_get_k(key), &ecc_get_k(key)->raw, keySz)` (`L6067`) and `IntelQaEccPointMul` (`L6069-6073`), then exits the `if` branch and **skips the `else` block (`L6078-6151`) containing `ecc_put_k(key)` at `L6150`**.
   - Neither `ecc_make_pub_ex()` (`L6256-6293`) nor `wc_ecc_make_pub_ex()` (`L6321-6345`) calls `ecc_put_k(key)`.

3. **`wc_ecc_sign_hash_ex()` async hardware branch (`ecc.c:8364-8437`) — applies to P-521 when `!WOLFSSL_HAVE_SP_ECC` or `!WOLFSSL_SP_521`:**
   - Inside `#if !defined(WOLFSSL_SP_MATH)` (after the SP dispatch at `L8276-8297`), under `WOLFSSL_ASYNC_CRYPT && WC_ASYNC_ENABLE_ECC && (HAVE_CAVIUM_V || HAVE_INTEL_QA)`, `L8407-8408` calls `wc_mp_to_bigint_sz(ecc_get_k(key), &ecc_get_k(key)->raw, keySz)` and `L8416` (`NitroxEcdsaSign`) / `L8422` (`IntelQaEcdsaSign`) passes `&ecc_get_k(key)->raw`, then returns directly at `L8434` (`return err;`) without calling `ecc_put_k(key)`.
   - Its caller `wc_ecc_sign_hash_async()` (`ecc.c:7367-7464`) calls `wc_ecc_free_async(key)` (`L7460`), which does not call `ecc_put_k(key)`.

### 3. Synchronous ECDH cofactor OOM early return (`ecc.c:5274, 5292-5301`)

- `wc_ecc_shared_secret_gen_sync()` unblinds `private_key->ku` at entry (`L5274: mp_int* k = ecc_get_k(private_key);`).
- Under `HAVE_ECC_CDH && WOLFSSL_SMALL_STACK`, when `(private_key->flags & WC_ECC_FLAG_COFACTOR)` and `cofactor != 1` (non-P-521 curves with cofactor greater than 1; NIST P-521 has `cofactor == 1`), `L5299-5300` returns `MEMORY_E` directly on `XMALLOC` failure rather than jumping to `errout:` (`L5529-5542`), bypassing `ecc_put_k(private_key)` at `L5541`. By contrast, the immediately following `mp_init(k)` failure (`L5303-5306`) sets `err = MEMORY_E; goto errout;`.

### 4. P-521 non-blocking `FP_WOULDBLOCK` yields (`ecc.c:5536-5542`, `ecc.c:8281-8293`) — empirically reproduced

Both `wc_ecc_shared_secret_gen_sync()` (`L5536-5542`) and `wc_ecc_sign_hash_ex()` (`L8281-8293`) gate `ecc_put_k()` on `if (err != FP_WOULDBLOCK)` under the comment `/* An incomplete operation still needs k. */`:

- However, on every resumed non-blocking call, `wc_ecc_shared_secret_gen_sync()` re-invokes `ecc_get_k(private_key)` at `L5274`, and `ecc_sign_hash_sp()` re-invokes `ecc_get_k(key)` at `L8134`.
- Inside `sp_c64.c`, `sp_ecc_secret_gen_521_nb()` (`L46093-46094`) copies `priv` into `ctx->k` in `case 0`, and `sp_ecc_sign_521_nb()` (`L46827`) copies `priv` into `ctx->x` in `case 3`; neither retains a pointer to `key->ku` across yields.
- Consequently, on every `FP_WOULDBLOCK` yield (295 yields for P-521 ECDH, 216 yields for P-521 ECDSA), the unmasked 521-bit private scalar remains in `key->ku`, and if the caller cancels or detaches the non-blocking context (`wc_ecc_set_nonblock(&key, NULL)`) without calling `wc_ecc_free(&key)`, `key->ku` remains unmasked indefinitely.

### 5. Offline empirical reproduction (`evidence/poc_blind_k_ku.c`, `evidence/results.txt`)

Compiled and executed `evidence/poc_blind_k_ku.c` against the pinned `wolfSSL/wolfssl` commit `f1bb58b3c66576dd626e5f1537071ca8dddcefec` (`gcc -O2`, `-DWOLFSSL_ECC_BLIND_K -DWOLFSSL_HAVE_SP_ECC -DWOLFSSL_SP_521 -DWOLFSSL_SP_MATH_ALL -DWC_ECC_NONBLOCK -DWOLFSSL_SP_NONBLOCK -DWOLFSSL_SP_NO_MALLOC`) inside an offline `--network none` container:

- **Control (synchronous export & sync ECDH):** `key->k != priv` (`1`, confirming blinding is active), and after `wc_ecc_export_private_only()` and synchronous `wc_ecc_shared_secret()`, `key->ku` is all-zero (`ku_zero=1, ku_used=0, matches_priv=0`).
- **P-521 non-blocking ECDH yield & cancel:** After the first `FP_WOULDBLOCK` (`-99`) return and even after `wc_ecc_set_nonblock(&key, NULL)`, `key->ku` holds the exact 66-byte unmasked private scalar (`ku_zero=0, ku_used=9, matches_priv=1`).
- **P-521 non-blocking ECDSA yield & cancel:** After the first `FP_WOULDBLOCK` (`-99`) return and even after `wc_ecc_set_nonblock(&key, NULL)`, `key->ku` holds the exact 66-byte unmasked private scalar (`ku_zero=0, ku_used=9, matches_priv=1`).
- **Fix verification:** Calling `ecc_put_k(&key)` after every single `FP_WOULDBLOCK` return completes P-521 ECDH in 295 yields with an identical shared secret (`ret=0, matches_sync=1`) and P-521 ECDSA in 216 yields with a verified signature (`ret=0, verified=1`), confirming that wiping `key->ku` on `FP_WOULDBLOCK` does not impair resumption.

### 6. Relation to prior work

This finding is distinct from `FND-105608` (which covers caller-owned `key->nb_ctx` cleanup in `wc_ecc_free()` and `XMEMSET` in `wc_ecc_set_nonblock()`), `FND-114712` (which covers missing `key->state` reset in `wc_ecc_set_nonblock()` and explicitly excludes `WOLFSSL_ECC_BLIND_K` `key->ku`), and `GRV-070566` (which audited `HAVE_ECC_CDH` `k_lcl` cleanup on the `errout` path without covering `L5299-5300`, the async hardware paths, or the `FP_WOULDBLOCK` `ecc_put_k()` omission).
