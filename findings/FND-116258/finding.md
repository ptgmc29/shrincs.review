---
id: "FND-116258"
type: "finding"
title: "secp521r1_hd_master pre-zeroes xpriv before reading seed, returning 1 with zero-seed key on overlap"
summary: "In libsecp521r1, secp521r1_hd_master runs memset(xpriv, 0, sizeof(*xpriv)) at line 55 before reading seed at line 62. When seed overlaps xpriv via a shared union buffer, line 55 wipes seed to zeros and the function returns 1 with the deterministic all-zero-seed master private key."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "Independent adversarial refuter for secp521r1_hd_master aliasing"
      guardrail_encountered: false
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-107399"
lease: "LSE-127395"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml (severity-3): a defence-in-depth implementation defect and silent wrong-result success with no plausible path to breaking key secrecy under disjoint caller buffers, because triggering requires the caller to overlap seed and xpriv (for example via a C union reusing a stack buffer). Under such overlap, however, secp521r1_hd_master does not fail closed; it silently wipes the caller's secret seed to zeros and returns 1 with a publicly computable, zero-entropy master extended private key, matching accepted low findings FND-107998 and FND-113549."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_hd_master (p521/src/modules/hd/main_impl.h:47-78) executes memset(xpriv, 0, sizeof(*xpriv)) at line 55 immediately after ARG_CHECK(xpriv != NULL) (line 54) and before reading seed via p521_shake256_v4_write_frame(&st, seed, seedlen) at line 62, even though lines 61-65 already stage the entire 130-byte digest in local stream[130] and scalar d before writing all 146 bytes of xpriv at lines 69-73. Neither p521/include/secp521r1_hd.h (lines 16-32) nor p521/include/secp521r1.h (lines 10-18) states a non-aliasing requirement between xpriv and seed, and a C89 caller using union { unsigned char seed[64]; secp521r1_hd_xpriv xpriv; } respects struct opacity with zero undefined behaviour. For every valid seedlen in 32..64, full containment of seed inside xpriv causes line 55 to wipe seed to 0x00^seedlen before line 62 hashes it; because int(D(130, \"hd/master\", [0x00^seedlen])[0..65]) mod n is nonzero for all 33 lengths in 32..64, secp521r1_hd_master fails open with return 1 and writes the deterministic, zero-entropy master key for 0x00^seedlen (and partial tail overlap silently zeroes the overlapping seed prefix while returning 1)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
assumptions:
  - "A C89 caller overlaps the input seed and output secp521r1_hd_xpriv buffer (for example through union { unsigned char seed[64]; secp521r1_hd_xpriv xpriv; } to conserve stack space or overwrite raw seed bytes in place on a constrained target, without accessing opaque struct fields)."
  - "All cited files were verified read-only at rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 with git blob SHA-1 hashes matching PIN-EXT-ext-libsecp521r1; no upstream C code was compiled or executed."
evidence: "Read-only inspection of p521/src/modules/hd/main_impl.h (L47-78), p521/include/secp521r1_hd.h (L16-32), p521/include/secp521r1.h (L10-18, L251), p521/src/p521_impl.h (L40-45), and p521/README.md (L94-120), plus two independent clean-room python3 -I evaluations of Roasbeef libp521/v4 SHAKE256 D(130, \"hd/master\", [seed]) mod n. Confirmed all 18 vendored vectors in p521/vectors/roasbeef_packed66/hd.txt bit-for-bit, verified 0 < d < n for all 33 all-zero seeds of length 32..64 (so ok == 1 in every case), and simulated full 64-byte overlap (produces fixed zero-seed scalar 00d6d270...4bd6581c and chaincode 7a0be58f...26a49534c with ret=1), full 32-byte overlap (scalar 007e749f...00707e2d with ret=1), and 32-byte partial overlap (first 32 seed bytes zeroed, scalar 01e8c8f7... with ret=1)."
finder_confidence: 0.94
prior_art: "Checked merged upstream/main findings/ via git grep (zero findings cover secp521r1_hd_master aliasing; FND-115788 covers gcc -O3 stack spills in hd_master; FND-107982 covers p521_hd_validate_xpriv constant-time branches; FND-107998 and FND-113549 are accepted low findings for pre-read memset fail-open aliasing in keypair_tweak_add and ec_pubkey_tweak_add) and MCP duplicate_check (duplicate: false, 0 matches). GRV-078063 audited secp521r1_hd_master NULL/seedlen/zero-on-error behaviour on disjoint buffers and did not check seed-xpriv overlap; GRV-072759 audited stack scrubbing and proposed unpromoted backlog follow-up LEAD-auto-GRV-072759-1. This finding directly resolves TASK-107399 on lines 54-56 memset/ARG_CHECK ordering and proves the fail-open zero-seed defect."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "47-78"
    symbol: "secp521r1_hd_master"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L47-L78"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "16-32"
    symbol: "secp521r1_hd_xpriv and secp521r1_hd_master declaration"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L16-L32"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "10-18"
    symbol: "API conventions"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L10-L18"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "40-45"
    symbol: "ARG_CHECK"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L40-L45"
evidence_receipts:
  - pin_index: 0
    method: "source"
    claim: "secp521r1_hd_master executes memset(xpriv, 0, sizeof(*xpriv)) at L55 before reading seed at L62, while already staging output into local stream[130] and scalar d before writing xpriv at L69-73."
    result: "supports"
    limitations: "Static read-only inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - pin_index: 0
    method: "derivation"
    claim: "Clean-room SHAKE256 D(130, hd/master, [0x00^seedlen]) mod n yields nonzero master scalars for all 33 valid seed lengths 32..64, so aliased calls fail open returning 1 with deterministic zero-seed keys."
    result: "supports"
    limitations: "Clean-room python3 -I computation; upstream C code not compiled or executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-078063"
    note: "Verified disjoint-buffer NULL/seedlen/zero-on-error checks in secp521r1_hd_master without auditing aliased seed-xpriv buffers."
  - type: "cites"
    target: "FND-107998"
    note: "Accepted low precedent for pre-read memset causing fail-open success on aliased input/output buffers in libsecp521r1."
follow_ups:
  - title: "Does p521_scalar_get_bits_limb32 return unsigned int and truncate ecmult_gen words on 16-bit int?"
    question: "In p521/src/scalar.h:28 and p521/src/scalar_impl.h:155-170, p521_scalar_get_bits_limb32 returns unsigned int (unlike uint32_t in scalar_low_impl.h:38 and upstream src/scalar.h:26), while p521/src/ecmult_gen_impl.h:64 calls it with count=32 to populate recoded[i] and src/assumptions.h:27 only asserts UINT_MAX <= UINT32_MAX. On a 16-bit unsigned int build, does p521_ecmult_gen silently truncate every 32-bit recoded scalar word modulo 2^16, and is this untested across tests.c, test_verify.c, and tests_exhaustive.c?"
    why: "p521_ecmult_gen backs signing, key creation, and HD private derivation; silent 16-bit truncation of recoded scalar words on 16-bit targets allowed by assumptions.h would corrupt every generator multiplication without any compile-time diagnostic."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_hd_xpriv_seckey fail open with a truncated scalar when seckey66 overlaps xpriv?"
    question: "In p521/src/modules/hd/main_impl.h:257-273, secp521r1_hd_xpriv_seckey runs memset(seckey66, 0, 66) at line 262 before p521_hd_validate_xpriv at line 264 and memcpy(seckey66, xpriv->data + 80, 66) at line 270. For a depth >= 1 xpriv whose output seckey66 starts at offset 15..79 of a shared buffer, does line 262 zero high scalar bytes at data[80..] while leaving a nonzero scalar below n so the function returns 1 with a corrupted secret key and undefined overlapping memcpy, untested in test_verify.c and fuzz_p521.c?"
    why: "Completes the aliasing audit of the HD module's secret-key extraction path, checking whether partial overlap triggers both C89 overlapping-memcpy undefined behaviour and a fail-open corrupted key return."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In `libsecp521r1`, `p521/include/secp521r1_hd.h` (lines 16–32) declares `secp521r1_hd_master(ctx, xpriv, seed, seedlen)` to derive a master extended private key from a 32-to-64-byte seed, and `p521/doc/hd.md` (lines 8–10) defines the output via SHAKE256 of that seed. Neither `secp521r1_hd.h` nor `p521/include/secp521r1.h` (lines 10–18) forbids overlapping input and output buffers, and `p521/README.md` (lines 94–120) targets stack-constrained embedded systems.

## The issue

This finding is about `libsecp521r1`, not SHRINCS itself. In `p521/src/modules/hd/main_impl.h` (lines 47–78), `secp521r1_hd_master` zeroes all 146 bytes of `xpriv` at line 55 before hashing `seed` at line 62, even though it stages the hash stream and scalar in locals before writing `xpriv` at lines 69–73. If a caller overlaps `seed` with `xpriv`—for example via a C union—line 55 silently replaces `seed` with zero bytes before hashing. For every valid length from 32 to 64 bytes, hashing all zeros yields a nonzero scalar, so the call fails open, returns 1, and outputs the fixed zero-seed master key.

## Does it matter

Disjoint buffers are unaffected. However, a caller reusing one stack buffer for `seed` and `xpriv` receives return value 1 with a publicly computable, zero-entropy master key—or reduced entropy on partial overlap—without error.

## What would fix it

Remove the eager zeroing at line 55 and zero `xpriv` only on failure: before `ARG_CHECK(seed != NULL)` when `seed` is null, on invalid `seedlen`, and when the derived scalar is zero.

## Words I introduce

- **aliasing**: passing two pointers whose memory ranges overlap (for example through a C `union` sharing storage between `seed` and `xpriv`).
- **fail open**: returning a success status (`1`) with an unintended or zero-entropy output rather than rejecting the call (`0`).

---

## Detailed Analysis

### 1. Bearing on `TASK-107399` (`ARG_CHECK` and `memset` ordering at lines 54–56)

`TASK-107399` asks to check the ordering of `ARG_CHECK` versus `memset(xpriv, 0, sizeof(*xpriv))` at `p521/src/modules/hd/main_impl.h:54-56` for a `NULL` `seed`:

- **Line 53 (`VERIFY_CHECK(ctx != NULL)`) and line 54 (`ARG_CHECK(xpriv != NULL)`):** `ARG_CHECK` (`p521/src/p521_impl.h:40-45`) invokes `ctx->illegal_callback` and immediately executes `return 0;`. In default builds (`src/util.h:109-113`), `secp256k1_default_illegal_callback_fn` calls `abort()`, so `ARG_CHECK` cannot return `0` without aborting unless a caller installs a custom returning `illegal_callback` via `secp521r1_context_set_illegal_callback` (which `p521_impl.h:328` explicitly anticipates). Regardless of callback behaviour, `xpriv` is guaranteed non-NULL by line 55 because line 54 returns `0` whenever `xpriv == NULL`.
- **Line 55 (`memset(xpriv, 0, sizeof(*xpriv))`) before line 56 (`ARG_CHECK(seed != NULL)`):** Placing `memset` at line 55 ensures `xpriv` is zeroed if `seed == NULL` under a returning `illegal_callback` or if `seedlen < 32 || seedlen > 64` (lines 57–59). **However, placing that unconditional `memset` before reading `seed` at line 62 introduces a concrete fail-open implementation defect whenever `seed` overlaps `xpriv`.**

### 2. Exact Code Trace (`p521/src/modules/hd/main_impl.h:47-78`)

At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. `p521/src/modules/hd/main_impl.h:54`: `ARG_CHECK(xpriv != NULL);`
2. `p521/src/modules/hd/main_impl.h:55`: `memset(xpriv, 0, sizeof(*xpriv));` — zeroes all 146 bytes of `*xpriv` **before** `seed` is read.
3. `p521/src/modules/hd/main_impl.h:56-59`: `ARG_CHECK(seed != NULL);` and `if (seedlen < 32 || seedlen > 64) { return 0; }`.
4. `p521/src/modules/hd/main_impl.h:61-63`: `p521_shake256_v4_init(&st, "hd/master", 9, 130);`, `p521_shake256_v4_write_frame(&st, seed, seedlen);`, `p521_shake256_v4_finish(&st, stream, 130);`.
5. `p521/src/modules/hd/main_impl.h:65-74`: `p521_scalar_set_b66_wide(&d, stream);`, `ok = !p521_scalar_is_zero(&d);`, `secp521r1_declassify(ctx, &ok, sizeof(ok));`, and when `ok != 0`, lines 69–73 overwrite all 146 bytes of `xpriv->data` (`[0..6]` header, `[7]` depth `0`, `[8..15]` zeros, `[16..79]` chaincode `stream + 66`, `[80..145]` canonical scalar `d`).

Crucially, `secp521r1_hd_master` already buffers the entire SHAKE256 output in `stream[130]` and `p521_scalar d` before touching `xpriv` at lines 69–73, so there is zero functional reason to zero `xpriv` before line 62 on valid calls.

### 3. Legality Under C89 and Struct Opacity

A caller can trigger this defect without any cast, without accessing the internal `.data` field of opaque `secp521r1_hd_xpriv`, and with zero undefined behaviour under strict C89:

```c
union {
    unsigned char seed[64];
    secp521r1_hd_xpriv xpriv;
} buf;
/* caller populates buf.seed[0..63] with secret entropy */
int ret = secp521r1_hd_master(ctx, &buf.xpriv, buf.seed, 64);
```

- `memset` writes through `unsigned char` (C89 §4.11.6.1); `p521_shake256_write` reads through `const unsigned char *` (character-type access is exempt from strict aliasing in C89 §3.3 / C99 §6.5p7 and has no trap representations); no `restrict` qualifier exists and no overlapping `memcpy` occurs.
- `p521/README.md:94-120` explicitly targets constrained MCUs and hardware wallets (e.g., 16 KB stacks), where reusing a single stack union for a temporary seed and the resulting extended private key (and overwriting the raw seed in place) is a realistic C89 pattern.

### 4. Clean-Room Verification Results

Two independent clean-room `python3 -I` implementations of Roasbeef `libp521/v4` length-framed SHAKE256 (`D(130, "hd/master", [seed])`, `d = int(stream[0..65]) mod n`, `cc = stream[66..129]`) were verified bit-for-bit against all 18 vectors in `p521/vectors/roasbeef_packed66/hd.txt` and then evaluated on all overlapping cases:

- **Disjoint 64-byte vendored seed (`0x00, 0x01, ..., 0x3f`):** `ret = 1`, `d = 00d9bb1e643c48d6073ffa51...795dcf0c4`, `cc = f0b42fa7a437084c90d76ca9...acd57d273` (matches `hd/master.private`).
- **Full overlap (`&buf.xpriv` and `buf.seed`, `seedlen = 64`):** line 55 overwrites `buf.seed[0..63]` with `0x00^64`. `secp521r1_hd_master` returns **`1`** with the deterministic zero-seed master key:
  - `sk = 00d6d270054e30c50057a7d62da8917d5090f8b9a845619a03c60a5387a790628f5793013c8e5b7182377814eca797ee38dbd15dd33e2ce98cf50ffe66554bd6581c`
  - `cc = 7a0be58f8cd978dd4e1e13a3f91f3ee4ba68386cef7216f2948906faa684f57b2d2e5c813431fbd2393c55cc04a5a415daabf0a56797fa8db26318726a49534c`
- **Full overlap (`seedlen = 32`):** line 55 overwrites `buf.seed[0..31]` with `0x00^32`. Returns **`1`** with deterministic zero-seed scalar `007e749f6cded1fd1243ad3c39da263b1684a2829296177377903cbbd3c49dd2a1bb489d4af64ba3855ce7324cd7b8961ff7742ce9c366e4ebe3a4b2720b00707e2d`.
- **All 33 valid seed lengths (`32 <= seedlen <= 64`):** verified `0 < d < n` for every `0x00^seedlen`, so `ok == 1` for every valid length.
- **Partial overlap (64-byte seed starting at byte offset 114 of a shared buffer, 32 bytes overlapping the tail of `xpriv`):** line 55 zeroes the first 32 bytes of `seed`, leaving only the trailing 32 bytes; returns **`1`** with reduced-entropy key `sk = 01e8c8f73a219e4a6520180e...` (identical to hashing `0x00^32 || seed[32..63]`).

### 5. Context Against `libsecp256k1` Conventions and Sibling HD Functions

To calibrate fairly against upstream `libsecp256k1` conventions:
- `p521/include/secp521r1.h:10-13` separates output, input/output, and input parameters, and `secp521r1.h:251` (`secp521r1_ecdsa_signature_normalize`) is the only header annotation explicitly stating `(may alias sigout)`. Upstream `libsecp256k1` commonly pre-zeroes outputs before input `ARG_CHECK`s (and in `libsecp521r1`, `secp521r1_ec_pubkey_parse`, `secp521r1_ellsq_create`, and `secp521r1_musig_nonce_gen` follow the same pre-zeroing pattern).
- However, `modules/hd/` is a **new `libsecp521r1`-only module** not copied from upstream `libsecp256k1`, and within `p521/src/modules/hd/main_impl.h` itself:
  - `secp521r1_hd_derive_priv` (L139–209) and `secp521r1_hd_derive_pub` (L211–255) explicitly stage into a local `out` struct and defer `memset(child, 0, ...)` to error exits (L156, L196, L223, L240), making aliasing safe.
  - `secp521r1_hd_xpub_from_xpriv` (L117), `secp521r1_hd_xpriv_parse` (L311), `secp521r1_hd_xpub_parse` (L345), and `secp521r1_hd_xpub_pubkey` (L279) pre-zero output, but fail **closed** (`return 0`) on full overlap because zeroing bytes `[0..6]` invalidates the `"P521"` header.
  - **`secp521r1_hd_master` uniquely fails open (`return 1`) on full containment**, replacing secret seed entropy with an all-zero seed and returning a valid, publicly computable master extended private key.

### 6. Recommended Fix Preserving `ARG_CHECK` Zero-on-Error Contract

Because `ARG_CHECK(seed != NULL)` (`p521/src/p521_impl.h:40-45`) returns `0` immediately after calling `illegal_callback`, simply moving line 55 below line 56 would leave `xpriv` unzeroed when `seed == NULL` under a returning callback. Both invariants are preserved cleanly by:

```c
VERIFY_CHECK(ctx != NULL);
ARG_CHECK(xpriv != NULL);
if (seed == NULL) {
    memset(xpriv, 0, sizeof(*xpriv));
}
ARG_CHECK(seed != NULL);
if (seedlen < 32 || seedlen > 64) {
    memset(xpriv, 0, sizeof(*xpriv));
    return 0;
}
/* ... SHAKE256 into stream[130], reduce into d ... */
if (ok) {
    /* write all 146 bytes of xpriv */
} else {
    memset(xpriv, 0, sizeof(*xpriv));
}
```

This eliminates the fail-open aliasing defect, removes a redundant 146-byte `memset` on every valid call, and keeps `xpriv` zeroed on every failure path (including `seed == NULL` with a returning `illegal_callback`, out-of-range `seedlen`, and `d == 0`).

### 7. Severity Argument & Prior Art

Under `policy/severity.yaml` (`severity-3`), **`low`** covers a deviation with no plausible path to a broken property under normal disjoint-buffer usage and defence-in-depth defects. Exploitation requires caller-side buffer overlap (`union` / shared buffer), so `medium` would overstate realistic risk; yet unlike fail-closed documentation gaps (`FND-109585`), `secp521r1_hd_master` silently fails open (`return 1`) with a zero-entropy master key, matching accepted `low` findings `FND-107998` (`secp521r1_keypair_tweak_add`) and `FND-113549` (`secp521r1_ec_pubkey_tweak_add`). Checked `upstream/main` `findings/` and MCP `duplicate_check`: no prior finding covers `secp521r1_hd_master` aliasing (`GRV-078063` tested only disjoint buffers; `GRV-072759` checked stack scrubbing; `FND-115788` covers `gcc -O3` stack spills).
