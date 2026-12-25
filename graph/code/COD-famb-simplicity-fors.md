---
id: "COD-famb-simplicity-fors"
type: "code-location"
title: "Stateless branch and FORS verification path (shrincs-simplicity-verifier)"
summary: "Maps the R1 Simplicity verifier's stateless branch from sphincs_verify in sphincs/sphincs.simf to sphincs_get_fors_pub_key in sphincs/fors.simf: a 5-part FORS type (4 + 1 arrays of 22-sibling paths plus a zero-index 6th tree) distinct from the PORS+FP table in SPC-famb-spec-params."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20T15:40:29Z"
updated: "2026-12-20T15:40:29Z"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-simplicity"
    path: "types.simf"
    lines: "19-44"
    symbol: "SPHINCSFORSSignaturePart; SPHINCSFORSSignature; XMSSSignature; XMSSHTSignature; SPHINCSSignature; SPHINCSSignProof"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/types.simf#L19-L44"
  - pin: "PIN-R1-famB-simplicity"
    path: "sphincs/sphincs.simf"
    lines: "8-51"
    symbol: "sphincs_root_from_path_iter; ht_verify; sphincs_verify"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/sphincs/sphincs.simf#L8-L51"
  - pin: "PIN-R1-famB-simplicity"
    path: "sphincs/fors.simf"
    lines: "8-61"
    symbol: "sphincs_fors_root_from_path_iter; get_22_bits_at; sphincs_fors_root_from_path; sphincs_get_fors_pub_key"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/sphincs/fors.simf#L8-L61"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/4-params.tex"
    lines: "10-31"
    symbol: "Family B parameter table (PORS+FP: t, b, k, m_max)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L10-L31"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "1-30"
    symbol: "PORS+FP overview and single-tree structure"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L1-L30"
links:
  - type: "part-of"
    target: "IMP-famb-simplicity"
  - type: "cites"
    target: "SPC-famb-spec-params"
    note: "Family B parameter table specifying PORS+FP (t, b, k, m_max), contrasted with the verifier's fixed 5-part FORS types without asserting byte compatibility"
  - type: "cites"
    target: "SPC-famb-spec-overview"
    note: "Family B overview describing the stateless SPHINCS+ path with PORS+FP for structural comparison"
  - type: "cites"
    target: "CON-shrincs-family-b"
    note: "Family B concept page naming IMP-famb-simplicity and summarizing the PORS+FP stateless specification"
  - type: "cites"
    target: "CON-pors-fp"
    note: "concept page for single-tree PORS+FP with Octopus authentication, contrasted with this verifier's fixed multi-tree FORS path"
  - type: "cites"
    target: "PIN-R1-famB-simplicity"
    note: "R1 baseline pin for BlockstreamResearch/shrincs-simplicity-verifier"
  - type: "cites"
    target: "PIN-R1-famB-spec"
    note: "R1 baseline pin for BlockstreamResearch/shrincs-specification"
license: "MIT"
---

# Stateless branch and FORS verification path (shrincs-simplicity-verifier)

This node maps the stateless verification branch reached from the `Right(sphincs)` arm of `shrincs_verify` (`COD-famb-simplicity-proof`), tracing `SPHINCSFORSSignature` in `types.simf` through `sphincs/sphincs.simf` to `sphincs/fors.simf`, and contrasting its fixed FORS types with the PORS+FP parameter table in `PIN-R1-famB-spec`. All observations come from read-only static source inspection; the bundled prebuilt `simfony` binary was never executed.

## Stateless and FORS data types (`types.simf` L19-44)

The stateless signature type `SPHINCSSignature` pairs a fixed-size FORS signature with a 2-layer XMSS hypertree signature (`types.simf` L19-43):

- `SPHINCSFORSSignaturePart = (u128, [u128; 22])` (L21): one 16-byte secret value (`u128`) and a fixed array of 22 16-byte sibling hashes (`a = 22`).
- `SPHINCSFORSSignature = (u256, ([SPHINCSFORSSignaturePart; 4], [SPHINCSFORSSignaturePart; 1]))` (L23): a 32-byte randomizer `R` (`u256`) followed by two fixed arrays holding 4 and 1 parts respectively — 5 parts total (`k - 1` for `k = 6`), split into power-of-two array sizes to fit the `DEFINE_MAP_ARR_INV` array-mapping macros.
- `XMSSSignature = (SPHINCSWOTSTWSignature, SPHINCSMerklePath)` with `SPHINCSMerklePath = [u128; 12]` and `XMSSHTSignature = [XMSSSignature; 2]` (L32-39): `d = 2` hypertree layers of height `h' = 12` each.
- `SPHINCSSignature = (SPHINCSFORSSignature, XMSSHTSignature)` and `SPHINCSSignProof = (u256, SPHINCSPK, SPHINCSSignature)` (L41-43).

## Stateless entry point and index slicing (`sphincs/sphincs.simf` L8-51)

The file header comments (`sphincs/sphincs.simf` L8-14) state the verifier's stateless parameter set: `n = 16`, `h = 24`, `d = 2`, `a = 22`, `k = 6`, `lg(w) = 2`, and `Sw,n = 140`.

`sphincs_verify(proof: SPHINCSSignProof, midstate: u256) -> u128` (L34-51) runs in four stages:

1. **Message digest (L38, L40):** Extracts `r: u256` from `fors_signature` and computes the full 256-bit `message: u256` using `adrs_256(0, 0, 0, 14, 0, 0, 0)` (ADRS type `14`, i.e., `0x0E`), `r`, `(pk_seed, pk_root)`, and `message_hash` (bit length `1024`).
2. **Hypertree index extraction (L42-47):** Takes `leaf_part` (the upper 32 bits of the lower 128 bits of `message`), shifts left by 4 bits and right by 8 bits to read the 24-bit hypertree index `idx` immediately following the 132 FORS index bits (`6 * 22 = 132 = 128 + 4`). Splits `idx` into 12-bit `leaf_adrs = idx & 0x00000FFF` and 12-bit `idx = idx >> 12`, and computes `tree_adrs_2 = idx * 2^12 + leaf_adrs`.
3. **FORS public-key recovery (L48):** Calls `sphincs_get_fors_pub_key(fors_signature, midstate, message, 0, tree_adrs_2)` to obtain `fors_pk: u128`.
4. **Hypertree verification (L16-32, L50):** Calls `ht_verify(xmss_ht_signature, pk_seed, fors_pk, midstate, (0, idx), leaf_adrs, idx)`, which folds `sphincs_root_from_path_iter` over the 2-element `XMSSHTSignature` array (`layer_adrs = 0, 1`) and returns the 128-bit stateless root to `shrincs_verify`.

## FORS tree folding and zero-index check (`sphincs/fors.simf` L8-61)

`sphincs/fors.simf` reconstructs `fors_pk` from the five supplied parts:

1. **22-bit index slicing (`get_22_bits_at`, L23-30):** Asserts `idx < 6`, computes `shift = 234 - idx * 22`, right-shifts `message: u256` by `shift`, and masks with `0x003FFFFF`. This extracts six 22-bit big-endian indices from the top 132 bits of `message`.
2. **Sixth-tree zero-index assertion (`sphincs_get_fors_pub_key`, L55):** Asserts `jet::eq_32(get_22_bits_at(message, 5), 0)`. No secret value or authentication path is supplied for tree 5; the verifier requires its derived 22-bit index to equal zero.
3. **Per-tree root reconstruction (`sphincs_fors_root_from_path` and `sphincs_fors_root_from_path_iter`, L8-21, L35-50):** `DEFINE_MAP_ARR_INV` instantiates fixed-length mappers of sizes 4 and 1 (`L48-50`). `sphincs_get_fors_pub_key` maps `parts_4` starting at tree index `0` (`root_0..root_3`, L57) and `parts_1` starting at tree index `4` (`el`, L58). For each part `(sk_value, path)`:
   - Reads `key_idx = get_22_bits_at(message, idx_idx)` (L40).
   - Hashes `sk_value` as the leaf using `adrs_256(0, tree_adrs_1, tree_adrs_2, 6, idx_idx_32, 0, key_idx)` (ADRS type `6`, bit length `896`, L43).
   - Folds all 22 sibling hashes with `array_fold::<sphincs_fors_root_from_path_iter, 22>` starting at `height = 1` (L43), ordering `(node, el)` when `tree_idx % 2 == 0` and `(el, node)` otherwise, hashing under `adrs_256(0, tree_adrs_1, tree_adrs_2, 7, key_idx, height, tree_idx)` (ADRS type `7`, bit length `1024`, L11-19).
4. **Root compression (L60):** Hashes the five 128-bit tree roots `(root_0, root_1, root_2, root_3, el)` under `midstate` and `adrs_256(0, tree_adrs_1, tree_adrs_2, 8, 0, 0, 0)` (ADRS type `8`, bit length `1408`) via `sha256_tail_16(el, 1408)` and truncates to 128 bits.

## Distinction from PORS+FP in `PIN-R1-famB-spec` (`SPC-famb-spec-params`)

A reader following `CON-shrincs-family-b` or `SPC-famb-spec-overview` to `IMP-famb-simplicity` encounters `PORS+FP` (`CON-pors-fp`) in the Family B specification, whereas the pinned R1 Simplicity verifier reads fixed multi-tree FORS structures. This cross-reference explains why `SPC-famb-spec-params` and `shrincs_spec/content/9-pors.tex` are linked here for comparison, without asserting byte compatibility or a conformance verdict:

| Aspect | Pinned R1 Simplicity verifier (`PIN-R1-famB-simplicity`) | Active R1 Family B specification (`PIN-R1-famB-spec`, `SPC-famb-spec-params`) |
|---|---|---|
| Few-time scheme | Fixed multi-tree FORS with zero-index 6th tree (`sphincs/fors.simf` L52-61) | `PORS+FP` (`shrincs_spec/content/4-params.tex` L15; `9-pors.tex` L1-30) |
| Tree structure | 5 supplied trees of height `a = 22` (`2^22` leaves each) plus 6th index constrained to `0` | Single left-filled Merkle tree of `t` leaves (`t = 9,245,141`, `b = 24` for SHRINCS-B/L; `t = 109,571`, `b = 17` for SHRINCS-B32) |
| Witness authentication data | `([SPHINCSFORSSignaturePart; 4], [SPHINCSFORSSignaturePart; 1])`: 5 secret `u128` values and `5 * 22 = 110` fixed sibling `u128` hashes | `k` revealed secret leaves (`k = 6` for B/L, `k = 11` for B32) plus one shared Octopus authentication set bounded by `m_max` (`91` for B/L, `111` for B32), zero-padded to `(k + m_max) * n` bytes |
| Index derivation | Single SHA-256 digest (`message: u256`, ADRS type `14`) sliced directly into six 22-bit chunks plus 24 hypertree bits | Two-phase hashing (`H_msg_pors` + `PORS_XOF` rejection sampling in `9-pors.tex`) producing `k` distinct indices in `[0, t-1]` and hypertree bits |
| Root compression | Hashes 5 separate 128-bit tree roots under ADRS type `8` | Tweaked hash (`PORS_PK`) of the single tree root (`9-pors.tex` L25-30) |

## Pinned source evidence

Both `PIN-R1-famB-simplicity` and `PIN-R1-famB-spec` are tree-only baseline pins (`paths: {}`), so the verified SHA-1 Git blob IDs at the pinned R1 commits are recorded here rather than asserted as pin front-matter metadata.

| Pin | Path and lines | Verified Git blob (SHA-1) | Full-commit permalink |
|---|---|---|---|
| `PIN-R1-famB-simplicity` | `types.simf` L19-44 | `1a0bbb67eb21340361be68b891bcbfc2ce61edad` | https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/types.simf#L19-L44 |
| `PIN-R1-famB-simplicity` | `sphincs/sphincs.simf` L8-51 | `cfb29d687ec6839c1bdb5d1a75b0b2691edf624a` | https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/sphincs/sphincs.simf#L8-L51 |
| `PIN-R1-famB-simplicity` | `sphincs/fors.simf` L8-61 | `f3198ac213fccdfd1151bd6b5e2787627c2412bf` | https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/sphincs/fors.simf#L8-L61 |
| `PIN-R1-famB-spec` | `shrincs_spec/content/4-params.tex` L10-31 | `ef403636e5eee0a8c69f8b9872e93b4eaa0787fa` | https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L10-L31 |
| `PIN-R1-famB-spec` | `shrincs_spec/content/9-pors.tex` L1-30 | `c129eaa688aa83010590bdc7bc81876a5ee6b85b` | https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L1-L30 |

## Attribution and scope

- `BlockstreamResearch/shrincs-simplicity-verifier` at `9d3791a2331928d6596abf922c5125ffec58aeeb`, CC0-1.0 (no conditions; credited as a courtesy).
- `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83`, CC0-1.0 (no conditions; credited as a courtesy).
- Scope note: static source navigation only; no upstream code is copied, no binary was executed, and this node does not state a conformance verdict, security finding or benchmark comparison.
