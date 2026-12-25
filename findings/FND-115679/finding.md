---
id: "FND-115679"
type: "finding"
title: "Mbed TLS P-521 ecp_comb_recode_scalar leaks k < 2^512 via heap reallocation"
summary: "In Mbed TLS/TF-PSA-Crypto P-521 ECDSA signing, ecp_comb_recode_scalar copies nonce k via mbedtls_mpi_copy, stripping leading zero limbs so M.n < N.n iff k < 2^512 (P = 1/512). mbedtls_mpi_safe_cond_assign then calls mbedtls_mpi_grow, triggering calloc+memcpy+free (Minerva HNP leak)."
authors: [1548902]
created: "2026-12-19T08:04:48Z"
updated: "2026-12-19T08:04:48Z"
license: "MIT"
baseline: "R4"
task: "TASK-925525"
lease: "LSE-126700"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Medium per policy/severity.yaml: breaks Mbed TLS's constant_time_claim: true during P-521 ECDSA signing (mbedtls_ecdsa_sign, mbedtls_ecdsa_sign_det_ext, mbedtls_ecdsa_sign_restartable, and mbedtls_psa_ecdsa_sign_hash) with a deterministic 1/512 nonce-bitlength heap-reallocation and timing oracle (k < 2^512, >= 9 leading zero bits). Enables Minerva-class Hidden Number Problem lattice recovery of the 521-bit ECDSA private key from ~58-68 filtered signatures (~30,000-35,000 observed signatures)."
claim: "In TF-PSA-Crypto/Mbed TLS at PIN-EXT-ext-mbedtls-p521 (commit 146811368f4f4bc754964def303b5775ab5eed42, constant_time_claim: true), ecp_comb_recode_scalar (drivers/builtin/src/ecp.c:2024-2058) breaks constant-time P-521 ECDSA nonce handling despite its comment /* execute parity fix in constant time */. All P-521 signing paths (mbedtls_psa_ecdsa_sign_hash, mbedtls_ecdsa_sign, mbedtls_ecdsa_sign_det_ext, mbedtls_ecdsa_sign_restartable) allocate nonce k with full limb count N.n (9 limbs on 64-bit, 17 on 32-bit) via mbedtls_mpi_random, then pass k into ecp_comb_recode_scalar. On both 64-bit (ciL=8, N.n=9) and 32-bit (ciL=4, N.n=17) builds, M and mm start empty (n=0): mbedtls_mpi_copy(&M, m) strips leading zero limbs so M.n <= 8 (64-bit) / <= 16 (32-bit) iff k < 2^512; mbedtls_mpi_sub_mpi(&mm, &grp->N, m) grows mm to N.n and takes an extra high-limb memcpy and shorter mbedtls_mpi_core_sub iff k < 2^512; and mbedtls_mpi_safe_cond_assign(&M, &mm, *parity_trick) unconditionally calls mbedtls_mpi_grow(&M, mm.n) before reading assign, executing mbedtls_calloc + memcpy + mbedtls_mpi_zeroize_and_free iff k < 2^512 (regardless of parity). Because P-521 group order N = 0x01FF...6409 has bitlength 521 == 9 (mod 32) == 9 (mod 64), P(1 <= k < 2^512) = (2^512 - 1)/(N - 1) = 1/512 + 1.8717e-82 (~0.1953%), enabling Minerva-class HNP recovery of the 521-bit private key from ~58-68 biased signatures (~30,000-35,000 total signatures)."
targets:
  - "COD-ext-mbedtls-p521-ecp-p521"
  - "IMP-ext-mbedtls-p521"
assumptions:
  - "Inspected TF-PSA-Crypto/Mbed TLS at PIN-EXT-ext-mbedtls-p521 commit 146811368f4f4bc754964def303b5775ab5eed42 statically with python3 -I; no C code was compiled or executed."
  - "Applies to builds with MBEDTLS_ECP_SHORT_WEIERSTRASS_ENABLED enabled, covering both 64-bit (ciL=8, N.n=9) and 32-bit (ciL=4, N.n=17) mbedtls_mpi_uint layouts."
  - "Discovered while auditing drivers/builtin/src/ecp.c under PIN-EXT-ext-mbedtls-p521; the separate follow-up question on grp->modp canonicalization is answered independently in a closing graveyard record."
  - "drivers/builtin/src/bignum.c (blob e8660f7853342e8c6fd1b54efa4bb0f23b2ada67) is outside PIN-EXT-ext-mbedtls-p521's pin paths list and is quoted verbatim below as same-commit context only."
evidence: "Verified statically against TF-PSA-Crypto/Mbed TLS 146811368f4f4bc754964def303b5775ab5eed42 (drivers/builtin/src/ecp.c blob 929f04798d6079634e4496f946321ac4ac94de7c, drivers/builtin/src/ecdsa.c blob 5dca906958c426059996f53525851136c7f92cad, drivers/builtin/src/psa_crypto_ecp.c blob f34b6e1ce82d81eff2818040933c729e86e1ed13, drivers/builtin/src/ecp_curves.c blob ecf64b98fc3d18ea65ed08137bcf1ee28584f2a9; same-commit context drivers/builtin/src/bignum.c blob e8660f7853342e8c6fd1b54efa4bb0f23b2ada67): (1) Call chain reaches drivers/builtin/src/ecp.c:2024-2058 on all P-521 ECDSA signing paths (randomized, RFC 6979 deterministic, restartable, PSA). (2) Boundary witnesses verified in python3 -I: k = 2^512 - 1 (512 bits) yields 8/9 limbs (64-bit) and 16/17 limbs (32-bit), so M.n < mm.n and mbedtls_mpi_grow reallocates; k = 2^512 (513 bits) yields 9/9 and 17/17 limbs, so mbedtls_mpi_grow is a no-op. (3) Exact probability: (2^512 - 1)/(N - 1) = 1/512 + 1.8717e-82 \u2248 0.001953125; 521/9 = 57.8889 (58 * 512 = 29,696; 68 * 512 = 34,816 total signatures)."
finder_confidence: 0.99
prior_art: "Searched existing repository findings, graveyard records, and pull requests. Novel medium sec finding in ecp_comb_recode_scalar. Distinct from merged FND-088055 (stack zeroization of k[]), merged GRV-053185 (522-bit scalar window), and scratch zeroization in mod_mul; scoped away from mbedtls_ecp_check_privkey (separate PR #87114, open as of 2026-12-19T08:00:00Z)."
pins:
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/ecp.c"
    blob: "929f04798d6079634e4496f946321ac4ac94de7c"
    lines: "2024-2058"
    symbol: "ecp_comb_recode_scalar"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/ecp.c#L2024-L2058"
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/ecp.c"
    blob: "929f04798d6079634e4496f946321ac4ac94de7c"
    lines: "2067-2117"
    symbol: "ecp_mul_comb_after_precomp"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/ecp.c#L2067-L2117"
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/ecp.c"
    blob: "929f04798d6079634e4496f946321ac4ac94de7c"
    lines: "2472-2523"
    symbol: "ecp_mul_restartable_internal"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/ecp.c#L2472-L2523"
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/ecdsa.c"
    blob: "5dca906958c426059996f53525851136c7f92cad"
    lines: "347-466"
    symbol: "mbedtls_ecdsa_sign_restartable"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/ecdsa.c#L347-L466"
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/ecdsa.c"
    blob: "5dca906958c426059996f53525851136c7f92cad"
    lines: "487-548"
    symbol: "mbedtls_ecdsa_sign_det_restartable"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/ecdsa.c#L487-L548"
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/psa_crypto_ecp.c"
    blob: "f34b6e1ce82d81eff2818040933c729e86e1ed13"
    lines: "383-452"
    symbol: "mbedtls_psa_ecdsa_sign_hash"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/psa_crypto_ecp.c#L383-L452"
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/ecp_curves.c"
    blob: "ecf64b98fc3d18ea65ed08137bcf1ee28584f2a9"
    lines: "948-958"
    symbol: "secp521r1_n"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/ecp_curves.c#L948-L958"
evidence_receipts:
  - claim: "All P-521 ECDSA signing paths reach ecp_comb_recode_scalar (drivers/builtin/src/ecp.c:2024-2058) and call mbedtls_mpi_copy, mbedtls_mpi_sub_mpi, and mbedtls_mpi_safe_cond_assign on freshly initialized M and mm."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of TF-PSA-Crypto/Mbed TLS 146811368f4f4bc754964def303b5775ab5eed42; no C code compiled or executed."
  - claim: "P-521 order N has 521 bits with top limb 0x01FF, giving P(1 <= k < 2^512) = (2^512 - 1)/(N - 1) = 1/512 + 1.8717e-82 (~0.1953%)."
    pin_index: 6
    method: "derivation"
    result: "supports"
    limitations: "Computed analytically in python3 -I from secp521r1_n; hardware timing measurement was not performed."
links:
  - type: "about"
    target: "COD-ext-mbedtls-p521-ecp-p521"
  - type: "about"
    target: "IMP-ext-mbedtls-p521"
  - type: "cites"
    target: "FND-088055"
  - type: "cites"
    target: "GRV-053185"
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-helium-high"
      role: "verify ecp_comb_recode_scalar call chain, limb stripping, and P-521 HNP math"
---

## What the text says

During elliptic-curve signing, the library picks a fresh secret random number for each signature and passes it to a scalar-recoding helper that is explicitly commented as fixing the number's parity in constant time. It copies that secret number into a temporary value, computes the group order minus the number into a second temporary value, and conditionally selects one of the two.

## The issue

The copy step strips leading zero words from the secret number, shrinking the first temporary buffer whenever the secret number happens to fit in fewer words than the curve order. On this 521-bit curve, that happens once in every 512 signatures. Immediately afterward, the conditional-select step grows the first temporary buffer back to full size before even checking the selection flag, triggering a fresh heap allocation, memory copy, wipe, and free solely on those short-number signatures. The subtraction step also takes an extra high-limb copy and shorter inner loop on the same signatures.

## Does it matter

Yes. An attacker who observes the resulting timing or allocator difference across roughly 30,000 to 35,000 signatures can identify about 58 to 68 signatures whose secret nonces have at least 9 leading zero bits, enabling full private-key recovery with standard lattice techniques. This breaks the library's constant-time claim.

## What would fix it

Pre-allocate both temporary buffers to the exact limb count of the group order before copying the secret nonce, and perform constant-width fixed-limb copy and subtraction so no allocation, copy length, or branch depends on leading zero limbs of the nonce.

## Words I introduce

None.

---

## Detailed write-up

Independent read-only audit by subagent `gemini-helium-high` against `PIN-EXT-ext-mbedtls-p521` (`146811368f4f4bc754964def303b5775ab5eed42`). Discovered while auditing `drivers/builtin/src/ecp.c`; the separate question on `grp->modp` canonicalization is answered in a separate closing graveyard record.

### Call chain (all P-521 ECDSA signing paths)

Under `MBEDTLS_ECP_SHORT_WEIERSTRASS_ENABLED`:
- `mbedtls_psa_ecdsa_sign_hash` (`drivers/builtin/src/psa_crypto_ecp.c:383-452`, lines `417`, `429`) dispatches to `mbedtls_ecdsa_sign_det_ext` or `mbedtls_ecdsa_sign`.
- `mbedtls_ecdsa_sign_det_restartable` (`drivers/builtin/src/ecdsa.c:487-548`, line `537`) invokes `mbedtls_ecdsa_sign_restartable` (`drivers/builtin/src/ecdsa.c:347-466`).
- `mbedtls_ecdsa_sign_restartable` generates nonce `k` via `mbedtls_ecp_gen_privkey` (`line 412`) -> `mbedtls_mpi_random` (which calls `mbedtls_mpi_resize_clear(X, N->n)`, so `k.n == grp->N.n`), then invokes `mbedtls_ecp_mul_restartable` (`line 421`) -> `ecp_mul_restartable_internal` (`drivers/builtin/src/ecp.c:2472-2523`, line `2510`) -> `ecp_mul_comb` -> `ecp_mul_comb_after_precomp` (`drivers/builtin/src/ecp.c:2067-2117`, line `2093`) -> `ecp_comb_recode_scalar` (`drivers/builtin/src/ecp.c:2024-2058`).

### Exact `k < 2^512` biconditional inside `ecp_comb_recode_scalar`

In `drivers/builtin/src/ecp.c:2034-2048`, `M` and `mm` are freshly initialized with `n = 0`, then:

```c
/* execute parity fix in constant time */
MBEDTLS_MPI_CHK(mbedtls_mpi_copy(&M, m));
MBEDTLS_MPI_CHK(mbedtls_mpi_sub_mpi(&mm, &grp->N, m));
MBEDTLS_MPI_CHK(mbedtls_mpi_safe_cond_assign(&M, &mm, *parity_trick));
```

Verbatim same-commit context from `drivers/builtin/src/bignum.c` (blob `e8660f7853342e8c6fd1b54efa4bb0f23b2ada67`; outside `PIN-EXT-ext-mbedtls-p521` pin paths, included here for self-contained verification):

1. **`mbedtls_mpi_random` (`drivers/builtin/src/bignum.c:1916`):**
```c
int ret = mbedtls_mpi_resize_clear(X, N->n);
```
2. **`mbedtls_mpi_copy` (`drivers/builtin/src/bignum.c:324-339`)** strips leading zero limbs so `M.n = i` (significant limbs of `k`):
```c
for (i = Y->n - 1; i > 0; i--) {
    if (Y->p[i] != 0) {
        break;
    }
}
i++;

X->s = Y->s;

if (X->n < i) {
    MBEDTLS_MPI_CHK(mbedtls_mpi_grow(X, i));
} else {
    memset(X->p + i, 0, (X->n - i) * ciL);
}

memcpy(X->p, Y->p, i * ciL);
```
3. **`mbedtls_mpi_sub_abs` (`drivers/builtin/src/bignum.c:1072-1095`)** always grows `mm` to `A->n = N.n`, and when `n < N.n` (`k < 2^512`) takes the extra high-limb `memcpy` and runs fewer limbs in `mbedtls_mpi_core_sub` (the subsequent `if (carry != 0)` branch is rare rather than iff `k < 2^512`):
```c
for (n = B->n; n > 0; n--) {
    if (B->p[n - 1] != 0) {
        break;
    }
}
...
MBEDTLS_MPI_CHK(mbedtls_mpi_grow(X, A->n));
...
if (A->n > n && A != X) {
    memcpy(X->p + n, A->p + n, (A->n - n) * ciL);
}
...
carry = mbedtls_mpi_core_sub(X->p, A->p, B->p, n);
```
4. **`mbedtls_mpi_safe_cond_assign` (`drivers/builtin/src/bignum.c:124`)** unconditionally calls `mbedtls_mpi_grow(&M, mm.n)` **before** inspecting `assign` (`*parity_trick`), so every `k < 2^512` (even or odd) hits `X->n < nblimbs` inside **`mbedtls_mpi_grow` (`drivers/builtin/src/bignum.c:217-231`)**:
```c
if (X->n < nblimbs) {
    if ((p = (mbedtls_mpi_uint *) mbedtls_calloc(nblimbs, ciL)) == NULL) {
        return MBEDTLS_ERR_MPI_ALLOC_FAILED;
    }

    if (X->p != NULL) {
        memcpy(p, X->p, X->n * ciL);
        mbedtls_mpi_zeroize_and_free(X->p, X->n);
    }

    /* nblimbs fits in n because we ensure that MBEDTLS_MPI_MAX_LIMBS
     * fits, and we've checked that nblimbs <= MBEDTLS_MPI_MAX_LIMBS. */
    X->n = (unsigned short) nblimbs;
    X->p = p;
}
```

### Boundary witnesses & HNP probability (`python3 -I`)

From `secp521r1_n` (`drivers/builtin/src/ecp_curves.c:948-958`), `N = 0x01ff...6409` (`521` bits; `N >> 512 == 0x1ff`):
- **64-bit (`ciL=8, N.n=9`) & 32-bit (`ciL=4, N.n=17`):**
  - `k = 2^512 - 1` (`512` bits): `M.n = 8` (64-bit) / `16` (32-bit) `< mm.n` (`9` / `17`) -> `mbedtls_mpi_grow` executes `calloc + memcpy + zeroize_and_free`.
  - `k = 2^512` (`513` bits): `M.n = 9` (64-bit) / `17` (32-bit) `== mm.n` -> `mbedtls_mpi_grow` is a no-op.
- **Probability:** `P(1 <= k < 2^512) = (2^512 - 1)/(N - 1) = 1/512 + 1.8717e-82 ≈ 0.001953125` (unlike P-256/P-384, where limb-stripping happens with negligible probability `2^-32`/`2^-64`).
- **Lattice recovery threshold:** `521 / 9 = 57.8889` biased signatures (`58 * 512 = 29,696`; with slack, `68 * 512 = 34,816` total observed signatures).

## Prior Art & Caveats

Searched existing repository findings, graveyard records, and pull requests. Novel `medium` `sec` finding scoped strictly to `ecp_comb_recode_scalar`. Distinct from merged `FND-088055` (PR `#69467`, PR merged `2026-12-17T19:05:41Z`, git commit `2ac09b74453176607fc4d04100c107c3abecf9da` dated `2026-12-17T19:05:26Z`, stack zeroization of `k[]`), merged `GRV-053185` (PR `#62873`, PR merged `2026-12-17T09:21:24Z`, git commit `a7bc9aeed026b196166fccf47466c2eef4cdde48` dated `2026-12-17T09:09:23Z`, 522-bit scalar window), and closed PR `#59470` (scratch zeroization in `mod_mul`).

Note on adjacent open work: PR #87114 (opened `2026-12-18T23:00:51Z`, open as of `2026-12-19T08:00:00Z`) covers a separate variable-time comparison in `mbedtls_ecp_check_privkey`; this finding intentionally excludes `mbedtls_ecp_check_privkey` and covers solely the `ecp_comb_recode_scalar` limb-stripping and heap-reallocation oracle. Static reading and `python3 -I` only; no compiler or hardware timing harness executed. Checked as of `2026-12-19T08:00:00Z`.

