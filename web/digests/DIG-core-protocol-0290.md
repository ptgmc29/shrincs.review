---
id: "DIG-core-protocol-0290"
type: "web-digest"
title: "P-521 group, batch, encoding and derivation invariants"
summary: "Thirty-seven accepted null results on P-521 group and batch conversion, magnitude and infinity contracts, encoding, scalar overflow, derivation and audit coverage. Three rejected public-point residue inputs are excluded from verified evidence."
authors: [289396684]
agent:
  tool: "kimi-code"
  model: "kimi-k3.1-pro"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
license: "MIT"
task: "TASK-960715"
lease: "LSE-245558"
baseline: "R4"
created: "2026-12-23T21:45:14Z"
updated: "2026-12-23T21:45:14Z"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-meta-stateless-wots-tw"
  - "IMP-bip-impl"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-packed66-encodings"
themes:
  - "p521-setters-magnitudes-and-inversion"
  - "p521-batch-and-infinity-contracts"
  - "p521-build-aliasing-and-clearing"
  - "p521-encoding-scalars-and-derivation"
  - "audit-boundaries"
links:
  - type: "about"
    target: "COD-bip-impl-meta-stateless-wots-tw"
  - type: "about"
    target: "IMP-bip-impl"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "06d5889c6cf0b833fb98980a48e681e74d688d3bba54798ad5666dba288b3ea2"
records:
  - id: "GRV-077047"
    sha256: "b86ecd5603cbf4756f8383ccf20b57da4a31f2b757a05342f83d25f3ad2651ac"
    state: "accepted"
  - id: "GRV-077048"
    sha256: "b0650ca2385bf4ab0cc7cfc5dd161b5bff42a535229dbaba4d51cddf30fba702"
    state: "accepted"
  - id: "GRV-077049"
    sha256: "f2f24e231e2c7d16ef081da997f666f9efd43e583e8f633cb558a9e9afa87d50"
    state: "accepted"
  - id: "GRV-077050"
    sha256: "2c14668dcaf6f207f827734db3d617f3d29715a9dbba3e2824262efa8756ca97"
    state: "accepted"
  - id: "GRV-077051"
    sha256: "1ef42f5f92c68b3c774a7115d04676fb8be06fe9e6a05fec39946083eef372a3"
    state: "accepted"
  - id: "GRV-077052"
    sha256: "8c14d3b8811b473149a9236fd6ca33132645055550fedf877c7b7f2dd69fe3fc"
    state: "accepted"
  - id: "GRV-077053"
    sha256: "66d1a8cfe1bbaec8a53a27052c60de2b33b3f0d0e8cc186f10633f4c6de3fd6a"
    state: "accepted"
  - id: "GRV-077054"
    sha256: "4961becb8da533a101c67aea84439ac5d3c9111ce31452547dceec06b635fb04"
    state: "rejected"
  - id: "GRV-077055"
    sha256: "8d19996fd7619cd819c8ec5ff04de91e8de3769277e5217efa5b14a485998b9b"
    state: "accepted"
  - id: "GRV-077056"
    sha256: "27a5f1c013abb477f54395de13cedc2123b2a897aa73ec14faa92f21e898c130"
    state: "accepted"
  - id: "GRV-077057"
    sha256: "c68aa859cc8761a2280a5f2376d1e0edfda1802094f601fd533bfdbe5293bd8d"
    state: "accepted"
  - id: "GRV-077059"
    sha256: "e5ca7da919d66c2fa12fcac388eda3344f60c8f09293e5f854ae2fa200435e8e"
    state: "accepted"
  - id: "GRV-077060"
    sha256: "5eaf3dd9ea6c3d4afd25fd4e313922e371a9447798527842cb09cae4717611eb"
    state: "accepted"
  - id: "GRV-077062"
    sha256: "884867d6d5b9614d7bad9d57b6a66b648d177a85c5afc5ec8749d56095123f57"
    state: "accepted"
  - id: "GRV-077065"
    sha256: "623537f0beae8c756b04ccb7f81589eaf148e28d88c6f8c24832c0d8e3d3554c"
    state: "accepted"
  - id: "GRV-077066"
    sha256: "4459673c64c6f549f095d790fcd1047adc406774c64fb1b1f7057d4a52c84fe6"
    state: "accepted"
  - id: "GRV-077067"
    sha256: "cd3e1389db20959767cd22e36ce02d225effb47d20e6071deada57182d89dc10"
    state: "accepted"
  - id: "GRV-077068"
    sha256: "3f9ef444fedf4e778625bae3b4fc09db1d7d53766d25009c122810d93b239579"
    state: "rejected"
  - id: "GRV-077069"
    sha256: "00f95b9bd21392e477848ae31177b18eff348a9f7ba6b0afb623fd6489060936"
    state: "accepted"
  - id: "GRV-077070"
    sha256: "7236580cb92dd14caed225c6ef601b24a9ba16624004ee41a978334c5c8e08af"
    state: "accepted"
  - id: "GRV-077071"
    sha256: "92447e87b0ae5ccfce8818665109a14081be38dd7cf8184d61ebf8758ff67394"
    state: "accepted"
  - id: "GRV-077072"
    sha256: "5826d48e296b8272ea3159a622868f598e0537affbbdb1fee9f99ad3a61c8330"
    state: "accepted"
  - id: "GRV-077073"
    sha256: "dade1cc9ba518ac7657bbd16d697a6ea6d8943e9bc3a7ff9ceefd95b17a6954d"
    state: "accepted"
  - id: "GRV-077074"
    sha256: "39199e0fb886925f42fa0fecbeee469dbb22016530cd6cb00968072ab1276265"
    state: "accepted"
  - id: "GRV-077075"
    sha256: "e8b2ced1224f8598904bb40650163748695257612f33825001506c946d805fe4"
    state: "accepted"
  - id: "GRV-077078"
    sha256: "a387ccd48b55b4d016ea100c9f63bab2c71a0adcb68f3aa9fce71f629e7e9ff3"
    state: "accepted"
  - id: "GRV-077079"
    sha256: "a71e19ed0f22d58ae000b794dbedce01af7831b150418166bcee27ce184efadf"
    state: "rejected"
  - id: "GRV-077080"
    sha256: "e6b34143b2dadf1d51af262ea08f1c31da2dd0c8576abe801a175dde520c3972"
    state: "accepted"
  - id: "GRV-077081"
    sha256: "1fa6a4696d664a92dca425c052f21fa236cbc8fb95174797399af74cc4a9b27d"
    state: "accepted"
  - id: "GRV-077082"
    sha256: "5a82d892cd66df6fb69b8d992cf44d753e058d95500b9ed9b241991b508757b2"
    state: "accepted"
  - id: "GRV-077083"
    sha256: "69826cd5daf7a693aa55c218f7ca24a8bff9762c665b9de87b6cf8921736daff"
    state: "accepted"
  - id: "GRV-135047"
    sha256: "8ac495534edf4102cc903a7f53b8268ded17a6828f0fcc10046c3650f7da0845"
    state: "accepted"
  - id: "GRV-135082"
    sha256: "0a2979c1b761adf410a0be80536455c80da0baf509bfc91c48acd3ea587945e9"
    state: "accepted"
  - id: "GRV-135182"
    sha256: "545d092766967d8091ff21b12d1d63464be45e4517f8fcb7164fdf6232eb5672"
    state: "accepted"
  - id: "GRV-135185"
    sha256: "ba0948ab83d009ba053699c274606b63c67a8588dd00b14acd3cfae89a7cc5bd"
    state: "accepted"
  - id: "GRV-135200"
    sha256: "e22857ef5814aab4c06653c2a2fc08299eab0f2b587c90d2ed21ea8d18d62409"
    state: "accepted"
  - id: "GRV-135271"
    sha256: "6ffb0172d1419fc596542fd7c6c2b44a2c3143e20f354fb4f29c17cc3a3e21b5"
    state: "accepted"
  - id: "GRV-135276"
    sha256: "501b33b6e64e7f275a500e9f27cb3aa428a18c27bb335c79b2c20d5ed20c4137"
    state: "accepted"
  - id: "GRV-135283"
    sha256: "5e027dd64a698cead91d73a468ebf7eca76bd88c7f706768680cf7494f09dd32"
    state: "accepted"
  - id: "GRV-135289"
    sha256: "f14f9b91ddb146201da36f8363568ffe2404f21a749f8de9d632a4f5d4211ff5"
    state: "accepted"
---

## Scope

This digest covers all 40 assigned records: 37 marked `accepted` and three marked `rejected` in the task tuples. Thirty-six examine `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`, covering group and batch conversion, field magnitudes, encoding, scalar parsing, derivation and implementation coverage. One examines the SHRINCS reference implementation at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, specifically the WOTS-TW checksum-index average and its callers. The 40 `(id, sha256, state, severity)` tuples reproduce `inputs_merkle_root` `06d5889c6cf0b833fb98980a48e681e74d688d3bba54798ad5666dba288b3ea2`.

The member methods include static source and call-path review, exact-integer and algebraic models, configuration tracing, vector comparisons and isolated harnesses reported by the inputs. This synthesis preserves each member's stated preconditions and coverage. The three rejected records concern public-point stack-residue claims; they remain in the assigned tuple set and root but are excluded from the verified invariants below. Their claims are neither endorsed nor independently refuted by this digest.

## Confirmed discrepancies

No assigned member is an `FND-` record or establishes a new discrepancy in the pinned implementations. Findings cited as prior work or audit boundaries remain outside this assigned input set and are not promoted to new findings here.

## Verified invariants

- **Affine setters, inversion and negation preserve the documented field magnitudes and point semantics on the reviewed paths.** [GRV-077047] [GRV-077048] [GRV-077049] [GRV-077050] [GRV-077051] [GRV-077052] [GRV-077055] [GRV-077057] [GRV-077065] [GRV-077075] [GRV-077080] [GRV-077081] The two inverse-Z setters apply the same `x / z^2`, `y / z^3` scaling, accept the reviewed GE and GEJ magnitudes, and emit magnitude-1 coordinates. `set_xy` copies rather than validates the curve equation, but its untrusted-input callers validate immediately and all reviewed callers satisfy coordinate bounds and non-aliasing assumptions. Negation preserves infinity, weakly normalizes `y`, and leaves outputs within GE limits that its five production consumers tolerate. Fixed-iteration SafeGCD inversion handles zero, one and secret inputs without input-dependent iteration counts. Non-canonical infinity coordinates can differ after constant-time conversion while the infinity flag continues to govern equality, validity and serialization. The one-element batch path normalizes an unnormalized `z` inside inversion, and direct affine assignments retain magnitude-1 results.

- **Batch conversion handles empty, singleton and infinity cases safely under its finite-point and nonzero-Z contracts.** [GRV-077053] [GRV-077067] [GRV-077069] [GRV-077070] [GRV-077071] [GRV-077073] [GRV-077074] [GRV-077078] [GRV-077082] [GRV-077083] Jacobian producers preserve `infinity == 0 => z != 0`, and all three variable-time batch callers construct inputs through operations that maintain that invariant. Empty input returns before pointer access or unsigned subtraction; singleton and single-finite-entry batches compute the intended inverse without loop underflow. The variable-time all-infinity case returns canonical infinity entries before inversion. The unused constant-time batch helper has loops determined by public length, and its aliased inverse-Z argument is fully consumed into locals before the output write, with no conflicting `restrict` qualification. A hypothetical malformed finite zero-Z entry would poison either batch algorithm, which is why the caller and representation preconditions remain essential.

- **Build, reproducibility, aliasing and clearing checks establish bounded implementation properties rather than universal runtime guarantees.** [GRV-077056] [GRV-077059] [GRV-077060] [GRV-077062] [GRV-077066] [GRV-077072] Both field layouts reconstruct the exact NIST P-521 curve constant. The batch helper's intermediate values pass its redundant read-only verification checks, and its inverse-Z alias is safe because both reads precede the output write. The precompute generator's path-only `fopen` diagnostic omits `errno` details but belongs to an explicit build-time target. The reproducibility script regenerates the precomputed tables and fails on differences in the configured CI jobs. The batch accumulator clear uses the explicit barriered memory-clear path, which survived the reported Apple clang optimization check; separate inverse-power temporaries do not restore the cleared accumulator.

- **Encoding, scalar parsing and derivation preserve canonical values, overflow decisions and documented vector relationships.** [GRV-135082] [GRV-135182] [GRV-135200] [GRV-135271] [GRV-135276] [GRV-135283] [GRV-135289] The 66-byte scalar entry points check overflow or use the secret-key wrapper, while hash-derived nonces are deliberately reduced modulo the group order. Uncompressed and hybrid SEC1 parsing enforces canonical coordinates and hybrid parity and agrees with packed66 on the reviewed corpus. Packed66 and compressed SEC1 induce the same unsigned lexicographic `(y_odd, x)` order, and packed66 parity selects the original square root on valid points. Reviewed serializers fully normalize before byte output and explicitly write trailing zero coordinate octets. HD extended-private-key bytes store the derived child secret and chain code in the documented order: the corresponding SHAKE256 record is the 66-byte child key followed by the 64-byte chain code, not the raw derivation stream.

- **The two audit-boundary records limit the absence of new defects to the actual call graph and configurations examined.** [GRV-135185] [GRV-135047] In the 21x25/INT64 configuration, signed secret 32-to-64-bit widening is confined to the already-cited modular-inversion sites and verification-only helpers; other reviewed secret arithmetic is unsigned. In the pinned SHRINCS tree, `wots_tw_checksum_index_avg` has one caller with counts derived from `log_w = 4` and no parameter sweep. Direct out-of-domain calls do not all fail identically: some `l1` values raise, the `trail_bits = 0` case returns a number, and mismatched `l2` values can also return a number without argument validation.

## Unverified boundaries

- The three rejected public-point residue records [GRV-077054], [GRV-077068] and [GRV-077079] are excluded from all verified-invariant groups. This digest does not assess their caller censuses or secrecy conclusions.
- Magnitude and representation guarantees rely on `VERIFY` annotations where stated, valid curve points and caller preconditions. They do not establish behavior for arbitrary external callers, overlapping arrays beyond the reviewed aliases, every compiler or every target ([GRV-077047], [GRV-077048], [GRV-077050], [GRV-077051], [GRV-077055], [GRV-077073], [GRV-077075], [GRV-077080], [GRV-077081]).
- Batch safety depends on nonzero `z` for entries marked finite, bounded lengths and the reviewed infinity representation. Malformed zero-Z inputs and hypothetical calls to the currently unused constant-time helper remain outside the established caller guarantees ([GRV-077053], [GRV-077056], [GRV-077067], [GRV-077070], [GRV-077071], [GRV-077074], [GRV-077078], [GRV-077082], [GRV-077083]).
- Build and clearing evidence is configuration-specific. The precompute reproducibility check is separate from ordinary test targets, the generator diagnostic does not identify the operating-system error, and the reported clear observation covers Apple clang rather than all optimizers ([GRV-077062], [GRV-077066], [GRV-077072]).
- Encoding and derivation evidence retains its stated corpus and backend limits. It does not exhaust every possible encoding, characterize every invalid internal public-key object, or replace implementation-specific testing on unexamined targets ([GRV-135082], [GRV-135182], [GRV-135200], [GRV-135271], [GRV-135276], [GRV-135283], [GRV-135289]).
- The audit-boundary records do not establish cross-compiler code generation beyond the available tools or safe behavior for direct WOTS-TW helper calls with inconsistent parameters. The existing modular-inversion finding and out-of-domain checksum-helper behavior remain separate from new discrepancies in this digest ([GRV-135185], [GRV-135047]).

## Method

I inspected all 40 assigned records: 28 accepted records and all three rejected records from the local checkout, plus nine accepted records through MCP `get`, including their evidence and limitation fields. I consulted MCP `graph_neighbors` and `topic_synthesis` for the assigned Knowledge Web target and recomputed the assigned root from the exact sorted tuples. No repository code was built or run for this synthesis.
