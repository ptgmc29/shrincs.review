---
id: "FND-157195"
type: "finding"
title: "T_sl, T_sf, T_k, F, H, and PRF omit pk_seed, sk_seed, and message length checks"
summary: "In bip-XXXX/impl/shrincs.py and bip-XXXX.md, T_sl, T_sf, T_k, F, H, and PRF perform no runtime byte-length assertions. Direct calls accept 0 B, 15 B, 20 B, and oversized inputs (shifting the padded prefix off 64 B), and F collides with H on ForsTree with 32 B input."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21T04:30:14Z"
updated: "2026-12-21T04:30:14Z"
license: "MIT"
baseline: "R4"
task: "TASK-935799"
lease: "LSE-177832"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml (a deviation with no plausible path to a broken property; defence-in-depth; edge-case non-interoperability with no security effect). Top-level shrincs_keygen, shrincs_sign, and shrincs_verify pass fixed 16-byte seeds and fixed-width slices into these helpers, so full SHRINCS unforgeability is unaffected. However, these six tweaked-hash and PRF functions are normative building blocks in the BIP draft and reference implementation, and without runtime length checks direct callers get shifted SHA-256 block boundaries and an exact F/H output collision on shared ForsTree addresses."
claim: "In SHRINCS/shrincs-bip bip-XXXX/impl/shrincs.py (commit aba7b302, L400-514, byte-identical to bip-XXXX/impl/shrincs.py at SHRINCS/bips 7bfbd444) and bip-XXXX.md (L900-1070), T_sl, T_sf, T_k, F, H, and PRF annotate pk_seed: Bytes[16], sk_seed: Bytes[16], and exact message lengths (560 B, 512 B, 160 B, 16 B, and 32 B) yet perform zero runtime byte-length assertions. Direct calls with 0 B, 15 B, and 20 B pk_seed and 0 B, 100 B, 200 B, or 600 B message/sk_seed operands return 16-byte digests without error; non-16-byte pk_seed values shift the pk_seed || zeros(48) prefix length from 64 B to 63 B or 68 B, breaking SHA-256 block alignment for ADRS. Moreover, because F and H both accept ForsTree addresses (address type 3), calling F(pk_seed, ForsTree(0, 0, 0, 0, 0), bytes(range(32))) returns the byte-identical 16-byte digest 95d2ea8f99141b44c77baaec9e57ed76 as H."
targets:
  - "SPC-hash-and-prf-functions"
  - "COD-bip-impl-r1-tweaked-hashes"
  - "COD-bip-impl-r1-prfs-and-message-hashes"
  - "SPC-tweakable-hash"
assumptions:
  - "A caller invokes T_sl, T_sf, T_k, F, H, or PRF directly (as a standalone primitive API or test harness) without first checking operand lengths."
  - "Python does not enforce Bytes[N] type annotations at runtime."
evidence: "Static inspection of SHRINCS/shrincs-bip bip-XXXX/impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, L400-514) and SHRINCS/bips bip-XXXX.md (blob 1269d9fabe800d835f1cec0a09066c6c3a4cb763, L900-1070), plus deterministic clean-room python3 -I execution in evidence/verify_tweaked_hash_len.py and recorded stdout in evidence/poc_output.txt."
finder_confidence: 0.96
prior_art: "FND-002294 covered seed and secret-key slicing in top-level shrincs_keygen, shrincs_sign, and shrincs_pubkey_from_seckey, and FND-017743 addressed a separate issue on SPC-hash-and-prf-functions; prior component findings covered higher-level hypertree and WOTS verification routines. None covered omitted runtime length checks or the F/H ForsTree 32-byte collision in the six low-level tweaked-hash and PRF primitives T_sl, T_sf, T_k, F, H, and PRF."
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "400-514"
    symbol: "T_sl/T_sf/T_k/F/H/PRF"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L400-L514"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "900-1070"
    symbol: "T_sl/T_sf/T_k/F/H/PRF"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L900-L1070"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX/impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "400-514"
    symbol: "T_sl/T_sf/T_k/F/H/PRF"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/impl/shrincs.py#L400-L514"
evidence_receipts:
  - claim: "T_sl, T_sf, T_k, F, H, and PRF accept 0 B, 15 B, and 20 B pk_seed and malformed message/sk_seed lengths without error, shifting pk_seed||zeros(48) to 63 B/68 B; F and H return identical output on ForsTree with 32 B input."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Runs against pinned bip-XXXX/impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b) with deterministic inputs; top-level SHRINCS callers supply fixed-length byte strings."
    evidence_path: "findings/FND-157195/evidence/verify_tweaked_hash_len.py"
  - claim: "Recorded clean-room python3 -I stdout confirming unguarded inputs, prefix-length shift, and F/H ForsTree collision."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Deterministic Python 3 run against bip-XXXX/impl/shrincs.py at commit aba7b302."
    evidence_path: "findings/FND-157195/evidence/poc_output.txt"
links:
  - type: "about"
    target: "SPC-hash-and-prf-functions"
  - type: "about"
    target: "COD-bip-impl-r1-tweaked-hashes"
  - type: "about"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "about"
    target: "SPC-tweakable-hash"
  - type: "cites"
    target: "FND-017743"
    note: "Prior finding on SPC-hash-and-prf-functions; this finding covers omitted runtime length checks and F/H ForsTree collisions in T_sl, T_sf, T_k, F, H, and PRF."
  - type: "cites"
    target: "FND-002294"
    note: "Prior finding on omitted seed and secret-key length checks in top-level SHRINCS entrypoints; this finding covers the six low-level tweaked-hash and PRF primitives."
---

## What the text says

In `bip-XXXX/impl/shrincs.py` (L400-514) and `bip-XXXX.md` (L900-1070), `T_sl`, `T_sf`, `T_k`, `F`, `H`, and `PRF` annotate `pk_seed` and `sk_seed` as 16 bytes and specify exact message lengths of 560, 512, 160, 16, and 32 bytes. Each builds `pk_seed + zeros(48) + ADRS.serialize() + M` and truncates SHA-256 to 16 bytes.

## The issue

Python ignores type annotations at runtime, and none of these six functions checks operand lengths. Direct calls with 0-byte, 15-byte, or 20-byte `pk_seed` and empty or oversized message or `sk_seed` inputs return 16-byte hashes without raising. Non-16-byte `pk_seed` values turn the 64-byte padded prefix into 63 or 68 bytes, shifting the address off the SHA-256 block boundary. Furthermore, `F` and `H` share the `ForsTree` address type, so passing a 32-byte input to `F` produces the exact same 16-byte digest as `H`.

## Does it matter

Low severity. Top-level key generation, signing, and verification always pass fixed 16-byte seeds and fixed-width slices, so full signature security is unaffected. Still, standalone callers and ports mirroring these normative helpers silently accept malformed lengths and collapse `F` and `H` on shared FORS addresses.

## What would fix it

Assert `len(pk_seed) == 16`, `len(sk_seed) == 16`, and each function's exact message byte length before hashing in `bip-XXXX/impl/shrincs.py` and `bip-XXXX.md`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Code locations

In `SHRINCS/shrincs-bip` at commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (byte-identical to `bip-XXXX/impl/shrincs.py` at `SHRINCS/bips` `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`):

- `T_sl` (L400-414; `bip-XXXX.md` L900-901): omits `len(pk_seed) == 16` and `len(M_l) == WOTS_TW_CHAINS_SIZE` (560 B).
- `T_sf` (L416-430; `bip-XXXX.md` L922-923): omits `len(pk_seed) == 16` and `len(M_l) == WOTS_C_CHAINS_SIZE` (512 B).
- `T_k` (L432-446; `bip-XXXX.md` L944-945): omits `len(pk_seed) == 16` and `len(M_k) == SPHX_FORS_COUNT * 16` (160 B).
- `F` (L448-462; `bip-XXXX.md` L966-967): omits `len(pk_seed) == 16` and `len(M_1) == 16`.
- `H` (L464-478; `bip-XXXX.md` L988-989): omits `len(pk_seed) == 16` and `len(M_2) == 32`.
- `PRF` (L497-513; `bip-XXXX.md` L1066-1069): omits `len(pk_seed) == 16` and `len(sk_seed) == 16`.

### 2. Clean-room reproduction output

Running `python3 -I evidence/verify_tweaked_hash_len.py <path-to-bip-XXXX/impl/shrincs.py>` produces `evidence/poc_output.txt`:

```text
blob=414ed01cf03ab909cc4c3e1e248b890a33d9b04b
F(pk, ForsTree, m32) == H(pk, ForsTree, m32): True (95d2ea8f99141b44c77baaec9e57ed76)
T_sl: len=16 out=88fcdfc2e788c9c43f917f211256f1dd
T_sl_15B_pk_560B_msg: len=16 out=d5b86216f6e86490c075c42e8b80332a
T_sl_20B_pk_600B_msg: len=16 out=e3fc97b0e17768bb084a845196375384
T_sf: len=16 out=2586190fefe264059520b00f1c1d77ff
T_sf_15B_pk_512B_msg: len=16 out=4b06fe48573ade69e7c7cc1c070857d5
T_sf_20B_pk_600B_msg: len=16 out=ee5edc4334ae944a83a2a4914816ec49
T_k: len=16 out=9a6e1c7323bf002abf5562eac6c626db
T_k_15B_pk_160B_msg: len=16 out=08f2316eed22fe29f7f6adb2157dcffb
T_k_20B_pk_200B_msg: len=16 out=7a9996d93112d7e2facb0b830f5c4a9e
F_0B_pk_0B_msg: len=16 out=82fcfd5215175da9e65ca7c4fb927a1f
F_15B_pk_16B_msg: len=16 out=bf49471d8287c89205d4927f4fc93af7
F_20B_pk_100B_msg: len=16 out=cc2698b335546274b8904379a03702b0
H_0B_pk_0B_msg: len=16 out=849afac585a91552ee3fbc8d8ef37505
H_15B_pk_32B_msg: len=16 out=f2994095d7e17d5ee6248b337541bebc
H_20B_pk_100B_msg: len=16 out=431b2e16d42a2f9d71e84b5bedee3f6a
PRF_0B_pk_0B_sk: len=16 out=35b821fd703a4c5ab2f5df02b7617ff4
PRF_15B_pk_16B_sk: len=16 out=d4dfcf9322469c3eb3201db3e7f64127
PRF_20B_pk_20B_sk: len=16 out=d673f1406559bd119bdf90d99a6d942e
prefix_lengths_for_pk_seed_15_16_20=63,64,68
```


### 3. Note on `links` and prior work

`FND-002294` covers top-level keygen/sign/pubkey_from_seckey slicing and `FND-017743` addresses a distinct issue on `SPC-hash-and-prf-functions`; higher-level WOTS and hypertree routines are distinct from these six low-level tweaked-hash and PRF primitives.
