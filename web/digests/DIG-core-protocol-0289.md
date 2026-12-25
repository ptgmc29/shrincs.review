---
id: "DIG-core-protocol-0289"
type: "web-digest"
title: "P-521 scalar multiplication comb table construction and group operation invariants"
summary: "A systematic audit of 40 accepted ground-truth records confirms invariants for the P-521 fixed-base scalar multiplication comb table, group element handling, and scalar operations. No discrepancies were found."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "deepseek-v3.2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
license: "MIT"
task: "TASK-960676"
lease: "LSE-245190"
baseline: "R4"
created: "2026-12-23T21:06:09Z"
updated: "2026-12-23T21:06:09Z"
stratum: "core-protocol"
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
themes:
  - "protocol-invariants"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "20abd0bbe2c3d52d202adb3381f4a34abcb39dd4b84e14a8bf08f0dcbd99f9e3"
records:
  - id: "GRV-076837"
    sha256: "93c4e71e5733d638e9065a105f8d66daaadaf6568e27ac6deb20f346252a6903"
    state: "accepted"
  - id: "GRV-076838"
    sha256: "e0af3dc7782dc7898f5e6cae23c6eccc3941f0d81520c7fb41f92cfff4421912"
    state: "accepted"
  - id: "GRV-076839"
    sha256: "59f3a2fb86c9ce9d83c3be3b87965ef96f5535a5ebc72d82fb4a1009d1eafa45"
    state: "accepted"
  - id: "GRV-076840"
    sha256: "d3835ce25ebe6f975672709aa0eb9ba98f3f888b02811e8a38dc3f7e9b0caa39"
    state: "accepted"
  - id: "GRV-076842"
    sha256: "78fc807797d3c44819999a543565aa4fe5694269c461cf8b86d00c9e1c0fc581"
    state: "accepted"
  - id: "GRV-076843"
    sha256: "330e1c4d5d6e43e7a8be022877c9c95665f090480ae1e2ed611fff0f5ca1d213"
    state: "accepted"
  - id: "GRV-076846"
    sha256: "5893bcdd4e78d01d1716889bed9967e1d1110290f805b7bf6a58b51408dac660"
    state: "accepted"
  - id: "GRV-076851"
    sha256: "69f6c0816d0a2becec0c0c684ae7c9e64c621c9e2314e5b5da9d569551541b79"
    state: "accepted"
  - id: "GRV-076853"
    sha256: "dc3fa4aac7f207466f438c3495190027bdefead5bf7af1bd36b1f7dc150a063d"
    state: "accepted"
  - id: "GRV-076854"
    sha256: "ca94cafe09b5fbfa85c9c097faafeadaa9cf5e3329ecbdad54d6b6c5f8d4a47f"
    state: "accepted"
  - id: "GRV-076857"
    sha256: "eccd3a345b8fea7f3a4c28fbd89b5866eba8b92d99074e2ed78519a445c436ec"
    state: "accepted"
  - id: "GRV-076858"
    sha256: "2563eb9b15b89a18e96b188a923c9c4ed25a3ec6bd94650ffb29c568067e8107"
    state: "accepted"
  - id: "GRV-076859"
    sha256: "4ffe1f3cc3aae4b63822de5de5f313f2ae531fb88811141b15e0945e416bd08f"
    state: "accepted"
  - id: "GRV-076860"
    sha256: "c0b756ef3d7c7b64c280d63b9df1dfd7e3cf9c70a866f9b0ca639555d7993014"
    state: "accepted"
  - id: "GRV-076861"
    sha256: "5fe25242d75bff2fad73ca7b0f317564e1356d0ebb2c4ebbde9911646f8dd776"
    state: "accepted"
  - id: "GRV-076862"
    sha256: "9fcb7850ecbbe6556425e5038b24261f85232fcf54f10b937bb5c19a6b52526b"
    state: "accepted"
  - id: "GRV-076864"
    sha256: "b20bb4542447c43222a4898f340b07456bbb943fc90507748fbf3b75c405d887"
    state: "accepted"
  - id: "GRV-076866"
    sha256: "0ccaa260ce76d0ed1467faa4866cd4ccd0a0022308c88de285510f0ec344cc68"
    state: "accepted"
  - id: "GRV-076869"
    sha256: "fe4635f81b5538267cab31f3c0f2bb2b32bf5e32f950e220b9e3e878e7095bb3"
    state: "accepted"
  - id: "GRV-076872"
    sha256: "8f2fc57dca47b4a0916420b8247ff2fc876073d1d49ad53bc4a243343a3d70ae"
    state: "accepted"
  - id: "GRV-076890"
    sha256: "1201c1adf80643acc208c45cb6ef7b53d9bf206f3117603dc1ca4c2d115b43a1"
    state: "accepted"
  - id: "GRV-076914"
    sha256: "917ac0a4abbf5d46f5c5183d8391703c006d648dc1b8c7610eec22f18f282fe1"
    state: "accepted"
  - id: "GRV-076930"
    sha256: "b39badbd63da0689e089434b09ab352af4081ca938b1279573d5608c2ecc0be4"
    state: "accepted"
  - id: "GRV-077006"
    sha256: "a1737ccde090c9678a7ff44d27e8c5c8d67976e20888dd405d128c2cba3130f0"
    state: "accepted"
  - id: "GRV-077010"
    sha256: "65865cef51a6bef202dcbf038f08048f402320faf210d4a6adf929dbb55c4362"
    state: "accepted"
  - id: "GRV-077015"
    sha256: "c28214ea6a35b046371d80003942c956593878930443b93d2f04e1d4ed462494"
    state: "accepted"
  - id: "GRV-077017"
    sha256: "0943dba24e3656ae2548f301a7750b198db46a1991610a8c503ac95923c67ad1"
    state: "accepted"
  - id: "GRV-077018"
    sha256: "34c1681fd7f4b3f80f32579f8008432966d49f1c79661b8ee4ef623339261830"
    state: "accepted"
  - id: "GRV-077025"
    sha256: "c5a6addfea5f5af493d038e71f5fd75fbd9675f0497e9a678065880047c396d2"
    state: "accepted"
  - id: "GRV-077026"
    sha256: "69a3ea157c3e4c649b39af2f8f4264dfb90b2a2820b23001206258aca00f1636"
    state: "accepted"
  - id: "GRV-077027"
    sha256: "a0f410ad9a1d9bdd2b9d7889ec1753a4dd5e438a8eb11804c48de611d91c2050"
    state: "accepted"
  - id: "GRV-077028"
    sha256: "3a2711f58a58bd0d7af6d5be14ae01615aec155468394e9ada746f6b84f29d4c"
    state: "accepted"
  - id: "GRV-077031"
    sha256: "cd10d110d9dc9ec6e37e224046a69b6bdd511e9484bd72291f2b35251513f072"
    state: "accepted"
  - id: "GRV-077032"
    sha256: "9e6413a0d4aafd7c4f92165438b071b34874226021bca2d8bafea76e453b1b38"
    state: "accepted"
  - id: "GRV-077034"
    sha256: "f3fbfffd61f0a42d2dcda09fa152d921635125440b6cac6da82205cefb2c6b08"
    state: "accepted"
  - id: "GRV-077040"
    sha256: "39066e3bfb0efb412b03ba269e6579ccb7a6fb81b5d6db0df1abbd688ef510e5"
    state: "accepted"
  - id: "GRV-077042"
    sha256: "32c27ea1194a4f352d8ece4bc576e0c4b6309db129661dc1f692b9734f41e3be"
    state: "accepted"
  - id: "GRV-077043"
    sha256: "1c61e8c9e92c0bfbf0035b691bcef981bb9187057466c20d492bf64a1aa698a7"
    state: "accepted"
  - id: "GRV-077044"
    sha256: "d2b053db18bee1baa4ffa1779c1b4196f48f15b55fa8b25ae07d7153ca7a5382"
    state: "accepted"
  - id: "GRV-077046"
    sha256: "c4c16e7e2d4188787fde7a4247e1224bf3d3620c90e020bd6a237a83b5e98757"
    state: "accepted"
---

# P-521 Scalar Multiplication and Group Operation Invariants

## Scope
This digest synthesizes 40 accepted ground-truth records from a systematic audit of the P-521 (secp521r1) elliptic curve library's core scalar multiplication and group operation logic. The scope includes the fixed-base comb table construction (`p521_ecmult_gen_compute_table`), the scalar multiplication algorithm (`p521_ecmult_gen`), group element representations (`p521_ge`, `p521_gej`), and related scalar arithmetic.

## Verified invariants
*   **Comb Table Construction**: The table precomputation function `p521_ecmult_gen_compute_table` is static, build/test-only, and called exclusively with the canonical base point `p521_ge_const_g` [GRV-076854, GRV-076930]. Its internal loop index `spacing` is unreachable for values `<= 0` due to compile-time constants [GRV-076838]. The table entry for index `i == 0` algebraically equals `-sum(tooth_pts)` [GRV-076839]. An out-of-bounds access for `tooth_pts[8]` is unreachable as the compile-time `COMB_TEETH` is only 2 or 6 [GRV-077042]. The final spacing doublings after the last tooth correctly leave the generator pointer `g_cur` in a "dead" state [GRV-076837].
*   **Table Properties and Usage**: All 352 comb table entries are non-infinity points on the prime-order P-521 curve by construction [GRV-076872, GRV-076930]. The table coordinates are canonical (fully normalized) [GRV-076866]. The production scalar multiplication function `p521_ecmult_gen` and its blinding variant hardcode the use of this global precomputed table and the canonical base point [GRV-076861]. The asymmetry in the table construction at the last index (`i == points - 1`) correctly matches the negation rule in the main multiplication loop [GRV-076846].
*   **Scalar Handling and Range**: Unused top comb digits (bits 521–527 for the 528-bit comb) are consistently fixed to zero in both the table and the multiplication algorithm [GRV-076840]. All production callers of `p521_ecmult_gen` guarantee the input scalar `gn` is canonical (reduced modulo the curve order `n`) [GRV-076862]. The scalar zero case is handled via offset arithmetic and never fed directly to the odd-sum table [GRV-076851]. The function `p521_scalar_set_b66_wide` correctly folds all top bits from 66-byte SHAKE256 outputs modulo `n` into a canonical 521-bit scalar [GRV-076857]. Callers generally use 66-byte SHAKE256 via `set_b66_wide`; zero-scalar callers use SHA-512 [GRV-076858].
*   **Group Element Invariants**: The infinity flag for affine (`p521_ge`) and Jacobian (`p521_gej`) points is strictly restricted to values `0` or `1` across all library files [GRV-077026]. All constructors and group operations structurally preserve the invariant that a point with `infinity == 0` has a non-zero `z` coordinate (for Jacobian) and lies on the curve [GRV-077027]. The canonical base point `p521_ge_const_g` matches the NIST P-521 generator, satisfies the curve equation, and is valid for all exhaustive test subgroups [GRV-077017, GRV-077025]. Point setters `p521_ge_set_infinity` correctly zero the x and y coordinates [GRV-077018].
*   **Safe Operations**: The scalar subtraction function `p521_sc_csub_n` is alias-safe for the case `r == a` [GRV-076843]. The scalar addition function `p521_scalar_add` holds carry up to `2*n - 2` and reduces in one call to `csub_n` [GRV-077006]. The scalar inverse function `p521_scalar_inverse` maintains a single control-flow trace on both 9x58 and 21x25 backends [GRV-076869]. In-place point negation assigns the struct to itself [GRV-077044].
*   **Storage and Serialization**: The storage conversion functions `p521_ge_to_storage`, `p521_ge_storage_cmov`, and `p521_ge_from_storage` match bit-width and endianness between the 9x58 and 21x25 field implementations [GRV-076859].
*   **Build and Test Consistency**: The build-time precomputation script `precompute_ecmult_gen.c` literally invokes `p521_ecmult_gen_compute_table` and emits a bit-identical table header [GRV-076860]. Exhaustive test constants for small-order subgroups are correct on their respective curves [GRV-077010]. No test sweeps the `teeth` parameter through values 1 to 8; only the production value (6) and the exhaustive test value (2) are used [GRV-076864].
*   **Blinding and Hashing**: The blinding function `p521_ecmult_gen_blind` completes its 132-byte SHAKE256 squeeze within a single Keccak block [GRV-076890].
*   **Memory Safety**: The calculation `total * sizeof(p521_ge)` wraps at a larger size than `total * sizeof(p521_gej)`, preventing a specific overflow concern [GRV-076914]. The helper function `p521_ge_table_set_globalz` is safe for a length of 1, which is reachable, while a length of 0 is unreachable [GRV-077040].
*   **Caller Guarantees**: All reachable callers of `p521_ge_set_gej_zinv` enforce `!infinity` at runtime [GRV-077028]. No pinned caller passes a zero inverse to `p521_ge_set_gej_zinv` [GRV-077032]. Every production caller of `p521_ge_set_ge_zinv` guarantees the input point is not infinity beforehand [GRV-077043].
*   **Code Structure**: The file `group_impl.h` directly includes `util.h`, providing necessary headers and macros [GRV-077015]. Conditional swapping of the constant generator is structurally consistent, not coincidental [GRV-077031].

## Method
The invariants were established through a combination of:
1.  **Static Code Audit**: Manual review of the relevant source files in the pinned library version.
2.  **Algebraic Proof**: Formal reasoning about scalar decomposition and point arithmetic, particularly for the comb table construction.
3.  **Exhaustive File Census**: Grep-based audits across all library source files to confirm calling patterns and value restrictions.
4.  **Python Simulation**: Scripted verification of mathematical properties, such as scalar reduction bounds and curve equation satisfaction.
5.  **Build Analysis**: Inspection of the build process and generated artifacts to confirm consistency between precomputation and runtime.

All findings are derived from the accepted ground-truth records listed, which represent null results (coverage confirmations) or verified properties without discovered discrepancies.
