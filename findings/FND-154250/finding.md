---
id: "FND-154250"
type: "finding"
title: "secp521r1_ec_pubkey_serialize zeroes *outputlen before pubkey load, letting aliased off-curve pubkey succeed"
summary: "In libsecp521r1 (5576d1da), secp521r1_ec_pubkey_serialize writes *outputlen = 0 at p521_impl.h:301 before secp521r1_pubkey_load at line 319. When outputlen aliases pubkey->data[0..7], an invalid off-curve pubkey is mutated into valid P_0=(0,+sqrt(b)) and returns 1 with 0x00^66."
authors: [81634424]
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
task: "TASK-931913"
lease: "LSE-174809"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: an implementation edge-case defect in rbitcoin-org/libsecp521r1
  (not the SHRINCS specification) with no effect on ordinary disjoint arguments. When outputlen aliases
  pubkey->data inside a caller workspace or union, writing *outputlen = 0 before secp521r1_pubkey_load
  causes fail-open acceptance of an invalid off-curve public key (returning 1 with valid 66-byte packed output
  and skipping illegal_callback) or corrupts a valid public key before rejection. This matches the accepted
  low fail-open output-overlap class on libsecp521r1 (FND-121207).
finder_confidence: 0.99
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: >-
  This finding is about rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258
  (PIN-EXT-ext-libsecp521r1), not the SHRINCS specification. In secp521r1_ec_pubkey_serialize
  (p521/src/p521_impl.h:292-326), line 300 reads len = *outputlen and line 301 unconditionally writes
  *outputlen = 0 before line 319 calls secp521r1_pubkey_load(ctx, &Q, pubkey). The public declaration in
  p521/include/secp521r1.h:177-183 states no non-overlap precondition between outputlen and pubkey.
  Consequently: (1) an invalid off-curve secp521r1_pubkey whose bytes [0..7] hold little-endian size_t 66,
  bytes [8..65] are zero, and bytes [66..131] hold +sqrt(b) is rejected with ret=0 and illegal_callback when
  outputlen is disjoint, but when outputlen == (size_t *)pubkey->data, line 301 clears bytes [0..7] to zero
  before line 319 validates the point, mutating the invalid input into valid P_0=(0,+sqrt(b)), returning 1
  with 0x00^66 packed output and zero callback hits, and then line 322 restores 66 into bytes [0..7];
  (2) a 1-byte overlap of outputlen at pubkey->data[131] inside a shared workspace mutates a valid public key's
  y-coordinate LSB to zero before load, causing rejection (ret=0) and persistent key corruption.
assumptions:
  - "Caller passes an outputlen pointer that overlaps pubkey->data within a shared allocation or workspace."
  - "Standard little-endian 64-bit host (sizeof(size_t) == 8); an analogous big-endian layout places len at bytes [0..7] with the same pre-load clearing behavior."
evidence: "Compiled and ran findings/FND-154250/evidence/repro_outlen_alias.c with gcc -O2 against commit 5576d1da62415864b2046e0e208ad63f89d95258; Case 1b turned an invalid off-curve pubkey into ret=1 with 0x00^66 packed output and cb_hits=0, and Case 2 corrupted a valid pubkey via 1-byte overlap at pk.data[131]."
prior_art: "Directly answers LEAD-auto-FND-121207-2 from FND-121207 (secp521r1_ec_pubkey_create overlap) and extends prior COD-ext-libsecp521r1-packed66-encodings records (FND-106146, GRV-071397) by proving pre-load *outputlen = 0 mutation in secp521r1_ec_pubkey_serialize."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "292-326"
    symbol: "secp521r1_ec_pubkey_serialize"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L292-L326"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "177-183"
    symbol: "secp521r1_ec_pubkey_serialize"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L177-L183"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-121207"
    note: "Source finding of follow-up LEAD-auto-FND-121207-2; this finding confirms the analogous pre-read outputlen write hazard in secp521r1_ec_pubkey_serialize."
  - type: "cites"
    target: "FND-106146"
    note: "Prior finding on COD-ext-libsecp521r1-packed66-encodings documenting undocumented API preconditions; this finding documents fail-open pre-load *outputlen = 0 aliasing in secp521r1_ec_pubkey_serialize."
  - type: "cites"
    target: "GRV-071397"
    note: "Prior record verifying secp521r1_pubkey_load rejects off-curve points; this finding shows *outputlen = 0 before secp521r1_pubkey_load can rewrite an off-curve pubkey into a valid point before validation."
---

## What the text says

The serialization routine reads the caller's buffer length, checks the flag and capacity, loads and validates the input public key on the curve, and writes the serialized bytes and final length. The public header states no non-overlap rule between the length pointer and the public key.

## The issue

The code zeroes the length output location immediately after reading the initial capacity and before loading the public key. When the length pointer overlaps the key bytes inside a shared workspace, zeroing it overwrites up to eight bytes of the point before curve validation runs. An off-curve key whose first eight bytes hold the capacity is rewritten into the valid zero-x point and succeeds without firing the illegal argument callback; a valid key overlapped at its last byte is corrupted and rejected.

## Does it matter

Disjoint buffers behave normally. Callers reusing scratch workspaces without an API non-overlap warning can fail open on a malformed key and get a valid serialization while returning success, after which writing the final length restores the invalid bytes.

## What would fix it

Load and validate the public key into a local point before zeroing the output buffer or length pointer, and document non-overlap rules in the header.

## Words I introduce

- **Aliased length pointer**: An output-length pointer that shares memory bytes with the input public key structure inside a caller workspace.

## Technical details

### Source trace (`p521/src/p521_impl.h:292-326`, commit `5576d1da`)

- Line 300: `len = *outputlen;`
- Line 301: `*outputlen = 0;` — mutates `*outputlen` **before** line 319 loads `pubkey`.
- Line 318: `memset(output, 0, len);` — also runs before line 319.
- Line 319: `if (secp521r1_pubkey_load(ctx, &Q, pubkey))` — validates the already-mutated `pubkey->data`.
- Line 322: `if (ret) { *outputlen = len; }` — writes `66` back into `*outputlen`, restoring the invalid off-curve bytes in `pubkey->data[0..7]` after returning `1`.

### Answers to both parts of `LEAD-auto-FND-121207-2`

1. **Can the `*outputlen = 0` write alter `pubkey` before validation?** Yes. Two concrete cases are demonstrated in `evidence/repro_outlen_alias.c`:
   - **Case 1 (Fail-open invalid-to-valid mutation):** Start from the valid on-curve point $P_0 = (0, +\sqrt{b})$ (66-byte packed form `0x00^66`) and write little-endian `size_t 66` into `pubkey->data[0..7]`. Because $x = 66 \cdot 2^{464}$ does not satisfy $y^2 = x^3 - 3x + b \pmod p$ for $y = +\sqrt{b}$, `secp521r1_ec_pubkey_serialize` rejects it (`ret=0`, `illegal_callback` invoked) when `outputlen` is disjoint. When `outputlen == (size_t *)pubkey->data`, line 301 zeros `pubkey->data[0..7]`, restoring $P_0$ before line 319 validates it, so the call returns **`1`** with `output = 0x00^66`, `*outputlen = 66`, and `cb_hits = 0`. Line 322 then writes `66` back into `pubkey->data[0..7]`, so a subsequent disjoint call rejects the exact same struct again.
   - **Case 2 (Valid-pubkey corruption):** Place a valid public key (`sk = 3`, `pk.data[131] = 0xe5 = 229`) at offset 5 of a zeroed 144-byte workspace and set `outputlen = (size_t *)(ws.buf + 136)` (8-byte aligned, overlapping only `pk.data[131]`, LSB of $y$). Line 300 reads `len = 229` (valid `>= 66` and `<= 256`), line 301 zeros `pk.data[131]`, and line 319 rejects the now off-curve point (`ret=0`, `cb_hits=1`, `pk_corrupted=1`).
2. **Shifted layout returning `1` with a different valid serialization:**
   - From an **invalid** input to a **valid** serialization: **Yes** (Case 1 above returns `1` with valid `0x00^66`).
   - From a **valid** on-curve point $P_1 = (x_1, y_1)$ to a **different valid** on-curve point $P_2 = (x_2, y_2)$ via `*outputlen = 0` alone: altering only $y$ requires $y_2 = p - y_1$, which cannot result from zeroing a contiguous $\le 8$-byte slice; altering only $x$ while preserving $y$ requires $x_1^2 + x_1 x_2 + x_2^2 \equiv 3 \pmod p$ with $x_1 - x_2 = \Delta$ supported solely on the zeroed bytes where the overlapped `size_t` value satisfies `len >= 66` without overflowing `output`. Exhaustive search over all 1-byte LSB overlaps (`L` in `66..255` at `pk.data[65]`) finds 0 roots with `x_2 % 256 == 0`; for multi-byte overlaps, zeroing 8 bytes of $x_2$ has probability $2^{-64}$ per candidate length. Thus valid-to-different-valid via `*outputlen = 0` alone is algebraically obstructed for bounded output buffers, whereas invalid-to-valid fail-open acceptance (Case 1) is directly constructible.

### Verification (compiled and executed)

Compiled against `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:
```
gcc -O2 -I/tmp/libsecp521r1 -I/tmp/libsecp521r1/src -I/tmp/libsecp521r1/p521/include -I/tmp/libsecp521r1/p521/src \
    findings/FND-154250/evidence/repro_outlen_alias.c \
    /tmp/libsecp521r1/p521/src/secp521r1.c \
    /tmp/libsecp521r1/p521/src/precomputed_ecmult.c \
    /tmp/libsecp521r1/p521/src/precomputed_ecmult_gen.c -o /tmp/repro_fnd_154250
/tmp/repro_fnd_154250
```
Observed output:
```
Case 1a (invalid off-curve, disjoint outputlen): ret=0 outlen=0 cb_hits=1
Case 1b (invalid off-curve, aliased outputlen==pk.data): ret=1 outlen_after=66 cb_hits=0 out_is_P0_packed=1
Case 1c (same struct re-checked with disjoint outputlen): ret=0 outlen=0 cb_hits=1
Case 2 setup: sk_lsb=3 pk.data[131]=0xe5 *aliased_len=229
Case 2 (valid pubkey, 1-byte outputlen overlap at pk.data[131]): ret=0 *aliased_len=0 cb_hits=1 pk_corrupted=1
```
