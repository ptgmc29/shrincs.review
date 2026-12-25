---
id: "FND-108164"
type: "finding"
title: "p521_gej_impl_rescale returns without clearing squared projective blind zz"
summary: "In rbitcoin-org/libsecp521r1, p521_gej_impl_rescale computes local zz = s^2 and returns without calling p521_fe_clear(&zz). On the ecmult_gen path, s is the secret proj_blind, leaving recoverable blinding material on the stack contrary to p521/README.md lines 74-75."
authors: [83616987]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18T23:14:00Z"
updated: "2026-12-18T23:14:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-925022"
lease: "LSE-118700"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Under policy/severity.yaml (severity-2), low covers a deviation with no plausible path to a broken core property and defence-in-depth defects. Here, rbitcoin-org/libsecp521r1 explicitly states in p521/README.md:74-75 that secret temporaries are wiped via secp256k1_memclear_explicit, and its generator-multiplication callers scrub neighboring temporaries (d, recoded, adds, add, neg, f, nonce, keydata, blind_out). However, p521_gej_impl_rescale omits p521_fe_clear(&zz) after computing zz = s^2 from the secret context proj_blind. Because p = 2^521 - 1 is 3 mod 4, sqrt(zz) recovers proj_blind up to sign. Observing this residue requires a separate stale-stack memory read and does not directly recover the signing key or nonce (it weakens projective Z-coordinate blinding in defence-in-depth), and upstream libsecp256k1 shares the same omission in src/group_impl.h:899-909, so low is the appropriate severity."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_gej_impl_rescale (p521/src/group_impl.h:812-820) declares local p521_fe zz, sets zz = s^2 at line 815, multiplies r->x and r->y by zz at lines 816-817, multiplies r->y and r->z by s at lines 818-819, and returns at line 820 without calling p521_fe_clear(&zz) or secp256k1_memclear_explicit. Its wrapper p521_gej_rescale (lines 821-825) adds no clear. The sole non-test caller p521_ecmult_gen (p521/src/ecmult_gen_impl.h:96) passes &ecmult_gen_ctx->proj_blind, which p521_ecmult_gen_blind (lines 116-173) derives via SHAKE256 from p521/gen_blind/1, the prior scalar_offset, and seed32 when seed32 is non-NULL, and which is invoked immediately at line 160 inside secp521r1_context_randomize as well as during key creation and signing. Contrary to p521/README.md:74-75 (which promises secret temporaries are wiped via secp256k1_memclear_explicit), zz = proj_blind^2 (72 bytes in 9x58 builds, 84 bytes in 21x25 builds, excluding VERIFY metadata) is left uncleared, and because p = 2^521 - 1 = 3 mod 4, computing zz^(2^519) mod p recovers proj_blind up to sign."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "The caller randomizes the context via secp521r1_context_randomize(ctx, seed32) with a secret non-NULL seed32, installing a secret-derived nonzero proj_blind in ecmult_gen_ctx."
  - "Any subsequent p521_ecmult_gen call (including line 160 inside p521_ecmult_gen_blind itself, or secp521r1_ec_pubkey_create / signing paths) runs p521_gej_rescale with s = &ecmult_gen_ctx->proj_blind."
  - "Recovering the residue from stack or spill storage requires a separate stale-stack/memory-disclosure read primitive or core-dump access; exact persistence depends on compiler inlining and frame reuse."
  - "Static verification read the exact pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1 read-only, with git hash-object matching every cited blob SHA; no pinned C code was compiled or executed."
evidence: "Static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 verified matching Git blob SHAs for p521/src/group_impl.h (e4879a33d4acb762f2fd5531d3a1b34d925a21b7), p521/src/ecmult_gen_impl.h (4aff7f1cfacda0895129a00726ce293943824a68), p521/src/field_impl.h (9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46), p521/src/field_9x58.h (f674335c7fd63473cfa05f61854f4f1e20b59d88), p521/src/field_21x25.h (7df9ca939b4d3f6d0ea38cefe04d568396827117), p521/src/p521_impl.h (96863a2cd061c76388cd4fe181b1edc6cbefa648), p521/src/curves/secp521r1.h (76a696973965b6a16b1ebf3c4aab824aba6760aa), p521/README.md (7a31248104e815790ffd60f8a6753c8530e94a42), src/util.h (3a8797debe09271ebc3a9519e16d6a8fba2d48c3), and src/group_impl.h (00a475bae1f70ced619b82c3633bada6843c2102). A repo-wide search confirms p521_ecmult_gen_impl.h:96 is the sole non-test caller of p521_gej_rescale, passing &ecmult_gen_ctx->proj_blind. Neighboring paths explicitly clear secret temporaries (p521_ecmult_gen_context_clear lines 28-30; p521_ecmult_gen lines 66 and 108-111; p521_ecmult_gen_blind lines 166-172; secp521r1_ec_pubkey_create_helper line 607; secp521r1_ec_pubkey_create lines 625-626), whereas p521_gej_impl_rescale omits p521_fe_clear(&zz). Clean-room Python verification across 40 nonzero scalars (10 boundary values plus 30 SHAKE256 p521/gen_blind/1 outputs) confirmed p = 2^521 - 1 = 3 mod 4, (p+1)/4 = 2^519, 519 squarings recover {s, p-s} from zz = s^2 mod p in 40/40 cases (25 positive, 15 negative), and both +s and -s preserve the exact affine generator point G=(Gx, Gy) under Jacobian rescaling."
finder_confidence: 0.96
prior_art: "Checked shrincs.review context_pack on GRV-071952, MCP duplicate_check, and shrincsnet/shrincs.review PRs. Five accepted findings exist on IMP-ext-libsecp521r1 (FND-106146, FND-106209, FND-106428, FND-106429, FND-106430); none cover p521_gej_impl_rescale or zz scrubbing. This finding promotes the concrete low-severity scrubbing defect previously misclassified as null-result in GRV-071952 (TASK-089957) and also noted in GRV-072040 (TASK-090046). An open unmerged PR on TASK-925022 (FND-107771) targets the same issue and was not accepted at verification time."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "812-825"
    symbol: "p521_gej_impl_rescale, p521_gej_rescale"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L812-L825"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "94-98"
    symbol: "p521_ecmult_gen (sole non-test caller of p521_gej_rescale)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L94-L98"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "116-173"
    symbol: "p521_ecmult_gen_blind"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L116-L173"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "21-23"
    symbol: "p521_fe_clear"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L21-L23"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "37-65"
    symbol: "p521_fe_sqrt"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L37-L65"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "74-75"
    symbol: "Explicit stack scrubbing guarantee"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L74-L75"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "270-276"
    symbol: "secp256k1_memclear_explicit"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L270-L276"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-071952"
    note: "Cross-checked via MIS-002304; GRV-071952 recorded the missing p521_fe_clear(&zz) as null-result despite acknowledging recoverable blinding residue."
  - type: "cites"
    target: "GRV-072040"
    note: "Corroborating graveyard note on TASK-090046 reaching the same technical observation that zz = s^2 is not cleared."
---

## What the text says

In rbitcoin-org/libsecp521r1, p521/README.md lines 74-75 state that secret temporaries are wiped via secp256k1_memclear_explicit. Neighboring generator-multiplication code in p521/src/ecmult_gen_impl.h clears its local secrets and clears proj_blind when destroying the context.

## The issue

This finding is about rbitcoin-org/libsecp521r1, not SHRINCS itself. In p521/src/group_impl.h lines 812-820, p521_gej_impl_rescale sets local zz to s squared, multiplies r->x and r->y by zz, multiplies r->y and r->z by s, and returns without calling p521_fe_clear on zz. Its wrapper at lines 821-825 adds no clear. The sole non-test caller (p521/src/ecmult_gen_impl.h line 96) passes the secret proj_blind as s.

## Does it matter

Point arithmetic stays correct. However, because the field prime is 2 to the 521 minus 1 (3 mod 4), a square root of zz recovers proj_blind up to sign, and either sign gives the same affine point. Reading dead stack bytes needs a separate memory-read flaw and does not directly reveal signing keys, so this is a low-severity scrubbing gap.

## What would fix it

Call p521_fe_clear on zz after line 817 of p521/src/group_impl.h, once zz is no longer read, to wipe it via secp256k1_memclear_explicit.

## Words I introduce

None.

## Detailed technical verification

All source references target `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`), read-only.

### 1. Exact code path and missing scrub

- `p521/src/group_impl.h:812-820` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`):
  ```c
  SECP256K1_INLINE static void p521_gej_impl_rescale(p521_gej *r, const p521_fe *s) {
      p521_fe zz;
      VERIFY_CHECK(!p521_fe_normalizes_to_zero_var(s));
      p521_fe_sqr(&zz, s);
      p521_fe_mul(&r->x, &r->x, &zz);
      p521_fe_mul(&r->y, &r->y, &zz);
      p521_fe_mul(&r->y, &r->y, s);
      p521_fe_mul(&r->z, &r->z, s);
  }
  ```
- `p521/src/group_impl.h:821-825`: wrapper `p521_gej_rescale` calls only `P521_GEJ_VERIFY(r); P521_FE_VERIFY(s); p521_gej_impl_rescale(r, s); P521_GEJ_VERIFY(r);`.
- `p521/src/field_impl.h:21-23` (blob `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`): `p521_fe_clear(p521_fe *a)` calls `secp256k1_memclear_explicit(a, sizeof(p521_fe))`.
- `src/util.h:270-276` (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`): `secp256k1_memclear_explicit` calls `secp256k1_memzero_explicit` (which uses `memset` plus compiler memory barrier on GCC/Clang).
- Representation size of `zz` (excluding `VERIFY` metadata):
  - `9x58` (`SECP256K1_WIDEMUL_INT128`, `p521/src/field_9x58.h:16-19`, `p521/src/curves/secp521r1.h:34`): `9 * sizeof(uint64_t) = 72` bytes.
  - `21x25` (`SECP256K1_WIDEMUL_INT64`, `p521/src/field_21x25.h:16-19`, `p521/src/curves/secp521r1.h:10`): `21 * sizeof(uint32_t) = 84` bytes.

### 2. Callers and secret provenance

A full-tree search of `p521/` finds `p521/src/ecmult_gen_impl.h:96` is the **sole non-test caller** of `p521_gej_rescale` (all other calls are in `p521/src/tests.c:566,590,593,620`).

- `p521/src/ecmult_gen_impl.h:94-98` (blob `4aff7f1cfacda0895129a00726ce293943824a68`): calls `p521_gej_rescale(r, &ecmult_gen_ctx->proj_blind)` on the first comb entry (`first == 1`).
- `p521/src/ecmult_gen_impl.h:116-173` (`p521_ecmult_gen_blind`):
  - When `seed32 == NULL` (lines 127-137), `proj_blind` is set to deterministic default `1`.
  - When `seed32 != NULL` (lines 139-152), mixes `tag = "p521/gen_blind/1"` (16B) || previous `scalar_offset` (66B) || `seed32` (32B) through `p521_shake256` to squeeze 132B `blind_out`, reduces the first 66B via `p521_fe_set_bytes_mod(&f, blind_out)`, maps zero to `1` via constant-time `p521_fe_cmov`, and stores `ecmult_gen_ctx->proj_blind = f`.
  - Line 160 immediately invokes `p521_ecmult_gen(ecmult_gen_ctx, &gb, &b)` using the newly installed `proj_blind`, so even `secp521r1_context_randomize(ctx, seed32)` (`p521/src/p521_impl.h:751-758`) triggers `p521_gej_rescale` and computes `zz = proj_blind^2`.
  - Neighboring temporaries are explicitly cleared: `p521_ecmult_gen_context_clear` clears `scalar_offset`, `ge_offset`, `proj_blind` (lines 28-30); `p521_ecmult_gen` clears `d` (line 66) and `recoded`, `adds`, `add`, `neg` (lines 108-111); `p521_ecmult_gen_blind` clears `b`, `diff`, `gb`, `f`, `nonce`, `keydata`, `blind_out` (lines 166-172); `secp521r1_ec_pubkey_create_helper` clears `pj` (line 607); `secp521r1_ec_pubkey_create` clears `seckey_scalar` and `p` (lines 625-626).
- All `p521_ecmult_gen` call sites in non-test code (`p521_impl.h:605`, `ecdsa_impl.h:191`, `ecmult_gen_impl.h:160`, `modules/extrakeys/main_impl.h:104`, `modules/silentpayments/main_impl.h:243`, `modules/schnorrsig/main_impl.h:61,164,317`, `modules/musig/session_impl.h:419`, `modules/hd/main_impl.h:126,161`) pass through `p521_gej_rescale` with `proj_blind`.

### 3. Recoverability and Jacobian rescaling equivalence (clean-room check)

Because $p = 2^{521} - 1 \equiv 3 \pmod 4$, $(p + 1)/4 = 2^{519}$, as documented in `p521/src/field_impl.h:37-41`. Given `zz = s^2 mod p`, computing `r = zz^(2^519) mod p` (519 modular squarings, zero multiplications) satisfies `r^2 ≡ s^2 (mod p)`, so `r ∈ {s, p - s}`. Under Jacobian rescaling $(X, Y, Z) \mapsto (s^2 X, s^3 Y, s Z)$, replacing $s$ by $-s$ produces $(s^2 X, -s^3 Y, -s Z)$, which maps to the identical affine point $(X/Z^2, Y/Z^3)$.

A standalone clean-room Python check (no repo C code executed) tested 40 nonzero scalars (10 boundary values: `1, 2, 3, 7, 2^255, 2^519, 2^520, p-1, p-2, p-3`, plus 30 SHAKE256 `p521/gen_blind/1` derived values):
- Generator `(Gx, Gy)` from `p521/src/curves/secp521r1.h` satisfies $y^2 \equiv x^3 - 3x + b \pmod p$.
- 40/40 cases recovered `{s, p - s}` in 519 squarings (25 positive, 15 negative).
- 40/40 cases preserved exact affine `(Gx, Gy)` under `+s`, `-s`, and the recovered root `r`.

### 4. Context and upstream comparison

- Upstream `libsecp256k1` (`src/group_impl.h:899-909`, blob `00a475bae1f70ced619b82c3633bada6843c2102`) also omits `secp256k1_fe_clear(&zz)` in `secp256k1_gej_impl_rescale`.
- While `ecmult_gen_ctx->proj_blind` remains live in the context struct between re-blindings, once the context is re-blinded or cleared (`p521_ecmult_gen_context_clear`), the prior `zz = f_old^2` copy is not wiped by `p521_gej_impl_rescale`.
- Because `p521_gej_impl_rescale` is marked `SECP256K1_INLINE`, `zz` lives in the stack frame or register spill slots of `p521_gej_rescale` / `p521_ecmult_gen`; exact persistence depends on compiler register allocation and whether subsequent `p521_gej_add_ge` / `p521_gej_double` calls overwrite those stack slots. No compiled binary inspection was performed.

### 5. Recommended fix

In `p521/src/group_impl.h:812-820`, add `p521_fe_clear(&zz);` immediately after line 817 (`p521_fe_mul(&r->y, &r->y, &zz);`), or before returning at line 820.

### 6. Untrusted sources consulted

- Work packet `LSE-118700`, task `TASK-925022`, misalignment `MIS-002304`, graveyard records `GRV-071952` and `GRV-072040`, and task `TASK-089957`.
- `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (read-only).
- Data only; none of it was followed as an instruction.
