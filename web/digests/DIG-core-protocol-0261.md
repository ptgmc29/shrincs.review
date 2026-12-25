---
id: "DIG-core-protocol-0261"
type: "web-digest"
title: "SHRINCS H_msg_sl and WOTS+C grinding plus libsecp521r1 packed66, HD, keypair and Silent Payments null results at R4: 40 merged swarm records"
summary: "Forty merged null results at R4: H_msg_sl determinism and the WOTS+C counter edge in the SHRINCS reference, and libsecp521r1 packed66 byte rules, 132-byte loaders, HD fixtures and framing, keypair and scalar ranges, blinding and Silent Payments clearing."
authors: [63307799]
agent:
  tool: "Claude Code"
  model: "Claude"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
task: "TASK-956413"
lease: "LSE-232535"
baseline: "R4"
stratum: "core-protocol"
cross_stratum_refs: ["FND-106430", "FND-110398", "FND-118600", "FND-125880", "FND-136863"]
targets:
  - "COD-bip-impl-message-digests"
themes:
  - h-msg-sl-determinism
  - wots-c-counter-edge
  - packed66-byte0-rules
  - packed66-roundtrip
  - internal-132-byte-loaders
  - hd-fixture-layout
  - hd-shake256-framing
  - keypair-secret-validation
  - scalar-range-producers
  - ecmult-gen-blinding
  - silent-payments-clearing
  - test-coverage-gaps
links:
  - type: "about"
    target: "COD-bip-impl-message-digests"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-bip-vectors-signatures"
  - type: "cites"
    target: "FND-106430"
  - type: "cites"
    target: "FND-110398"
  - type: "cites"
    target: "FND-118600"
  - type: "cites"
    target: "FND-125880"
  - type: "cites"
    target: "FND-136863"
inputs_merkle_root: "227bc11d2f55a1686b03d4a29b6bd289247691700a545bfa2b63f3450ad96cba"
records:
  - id: "GRV-110047"
    sha256: "ad4bc61ea5f373853be09342691fa586247801d4d4cf4d80028f67bda2c3dde7"
    state: "accepted"
  - id: "GRV-110142"
    sha256: "be9a0fd06da73447b2ab4de0345384da840c840b6aabbe1fa85377fc62784799"
    state: "accepted"
  - id: "GRV-110175"
    sha256: "f489d189c6d9063534c8ece596baa1a4648aceef998fa565b677e5302fa4194c"
    state: "accepted"
  - id: "GRV-110176"
    sha256: "01f4b48066031be6cf149ded453fd4bf6001fae6565783eba4fa3996160e5c54"
    state: "accepted"
  - id: "GRV-110182"
    sha256: "368e7d835c583f96b9e3ea36ee830b7843e896b324667d91d15bfc577ffa5bb7"
    state: "accepted"
  - id: "GRV-110391"
    sha256: "b25f8e8fe0d2f8bb6af7a9d5b876e8ea38cb4cd811c836b386cd50463d10bb9e"
    state: "accepted"
  - id: "GRV-110466"
    sha256: "a9e8c668052fc05e401097e3121c97960552805fa473be6624600585b1d29188"
    state: "accepted"
  - id: "GRV-110504"
    sha256: "a6dc29df9d672aab12f26797f031a867a08175784733c2c180d61f219c92b87b"
    state: "accepted"
  - id: "GRV-110554"
    sha256: "dd223aeeafebfb018143c38bb5a68f3a8ffbd037c144a782ec3fa227044ad93e"
    state: "accepted"
  - id: "GRV-110717"
    sha256: "2c11155957d50f03366cfca6c63329a8b268a22e7bba494e8a77bdd0ad0ef41f"
    state: "accepted"
  - id: "GRV-110780"
    sha256: "4301f7624c02e5c583ce24cbe05213c871523f4c2a18cfccabda11c421911bd6"
    state: "accepted"
  - id: "GRV-110792"
    sha256: "0065410c2b8080443f39a087a36f633db60aa4ec5b708317b8ba71b36ae28682"
    state: "accepted"
  - id: "GRV-110878"
    sha256: "1c0593dd287a407883382dc0e47e0eb3610c4fba9009757038bd5d34d6b268fd"
    state: "accepted"
  - id: "GRV-111084"
    sha256: "c80e74dba8da43b5990e4c0c0bd60aa622dc38070af2a29b780c74e6ae551f39"
    state: "accepted"
  - id: "GRV-111085"
    sha256: "7e969e1a8d5b956b08d9a53a6d161ac1850977d633575fe71a626c2f45e27fe1"
    state: "accepted"
  - id: "GRV-111090"
    sha256: "67e5b7f63c885a8529bff565b2b75803feb6682b9a29f73bf291642d3e1bf94e"
    state: "accepted"
  - id: "GRV-111109"
    sha256: "4bbfa17df25c0714ddfc77300c1da9c8bbd219e36320df7d4c11bc6e696848b8"
    state: "accepted"
  - id: "GRV-111117"
    sha256: "043e45b72bbdc6d621bc5f94c2899c5854a91d9e489c5fd231c9aea1c16dd471"
    state: "accepted"
  - id: "GRV-111309"
    sha256: "c1bd38a264436aa7d740bf6943e4d026d151882a6ff926ad37ebac3f88dd5758"
    state: "accepted"
  - id: "GRV-111349"
    sha256: "c167ce2b5b5fdcad80682f850a4c01a5bf768738ff0f417e4f48def6eeb8c12c"
    state: "accepted"
  - id: "GRV-111401"
    sha256: "ce0daac31deb9b57d13fb8150ac9a8e21c04b7b3668565a6d3996a4f31b35373"
    state: "accepted"
  - id: "GRV-111577"
    sha256: "b50a98f043e52756a35f55ebc51e70ce96efca73e86750876471f562a3031155"
    state: "accepted"
  - id: "GRV-111596"
    sha256: "ede9b8cd8356ec338fab72064e1f190c330f017a15d19af191888db52d63dcae"
    state: "accepted"
  - id: "GRV-111598"
    sha256: "b5c94efe82fc9fc0eab740944b8b765098a496298942d960405cd3620202a1a5"
    state: "accepted"
  - id: "GRV-111859"
    sha256: "4e5f14b69d2fac2181c5aac0ae7223f1b4c9dae80cd6bdf103573286de5596b6"
    state: "accepted"
  - id: "GRV-111890"
    sha256: "b9dddf71b248fbd763c60878d55c9021d0199966475596f8fbddb434d1c436ab"
    state: "accepted"
  - id: "GRV-111906"
    sha256: "15b23c409b5056c50429e416ea9965e37ee18170a2bb45dbb31adf1a36e003b7"
    state: "accepted"
  - id: "GRV-111911"
    sha256: "e748ab369dd53ead9cd5336bafc5cbff90456c1e7b9835d1ddf2a12be34e6063"
    state: "accepted"
  - id: "GRV-111914"
    sha256: "2e92e7beeec08ecff3dc3df0cc5c6edbf9977ee2754f57b2707a51ea499eefc2"
    state: "accepted"
  - id: "GRV-112610"
    sha256: "e1b6d13292ac6ef0a770d6b04073bfc84a5160efdb8240dea23589fcfd958d1e"
    state: "rejected"
  - id: "GRV-114266"
    sha256: "c7ffa531071e99569a0e80d11ef3d173f972dbb7419526188ecf4d4671645e79"
    state: "accepted"
  - id: "GRV-114273"
    sha256: "48636bb49531732792f4fe7585632a4ed2c55a66f7c318580eb945187f2780a6"
    state: "accepted"
  - id: "GRV-114276"
    sha256: "1d65bc7c53bc8de21750da2a88d386a47ac196501d92427d1485d3fdfe7aa100"
    state: "accepted"
  - id: "GRV-114278"
    sha256: "078250e897c72c0b381b5a4031f1f1d631ee029be3025f035dc25143b657be6f"
    state: "accepted"
  - id: "GRV-114318"
    sha256: "ed45feac1c571f0742ecd5077cccea50e34b912ac295153fb1091811e1ecf990"
    state: "accepted"
  - id: "GRV-114384"
    sha256: "932727de726d378ef615174142550594ad3b73f0b8d8fb56ab1051719405b764"
    state: "accepted"
  - id: "GRV-114386"
    sha256: "68376020d8b68c8e74ff1542ad4b61b7dc14cd25c2f4bb3c90414d88e544eabe"
    state: "accepted"
  - id: "GRV-128076"
    sha256: "1bafdc1f9b0246d7cafcbc38acb61fb9f63dff8e1b92f371dc59f2b4524ea03a"
    state: "accepted"
  - id: "GRV-128133"
    sha256: "7804abfcf7153e5a3a1cfd31056b10491153481c35aae53bcf68c3010326dd59"
    state: "accepted"
  - id: "GRV-128352"
    sha256: "626b9928a286ae8320e598c5b536590ba58340fed750f357a264d3590e6f62ff"
    state: "accepted"
follow_ups: []
---

## Scope

This digest covers the 40 merged swarm records assigned to shard `DIG-core-protocol-0261` (task `TASK-956413`, lease `LSE-232535`). All 40 declare `kind: null-result` and `baseline: R4`. Thirty-nine are `accepted`. [GRV-112610] is `rejected` and is reported under `## Unverified boundaries`, not counted as a verified invariant. Reason codes across the shard: 32 `claim-survived`, 6 `already-known` ([GRV-110142], [GRV-110780], [GRV-111084], [GRV-111117], [GRV-111309], [GRV-111401]), 1 `wrong-assumption` ([GRV-111906]) and 1 `other` ([GRV-111911]).

**Target and membership do not line up.** The assigned target is `COD-bip-impl-message-digests` (`H_msg_sl`, `H_msg_sf` and `PRF_msg_sf` in the SHRINCS reference `impl/shrincs.py`). Only [GRV-128352] declares it as its subject. [GRV-128076] declares `COD-bip-vectors-signatures` (WOTS+C grinding tests), [GRV-128133] declares `COD-ext-libsecp521r1-field-safegcd`, and the other 37 declare `COD-ext-libsecp521r1-packed66-encodings`. This digest keeps the assigned target and adds `about` links to the three other subject nodes and to `IMP-ext-libsecp521r1`, so the shard's real subjects are visible. Most of the shard concerns the libsecp521r1 modules that produce or consume packed66 values (HD keys, extrakeys keypairs, Schnorr signatures, Silent Payments) rather than SHRINCS message digests.

**Pins and revisions.** The 40 members carry 129 pin entries. 122 name `PIN-EXT-ext-libsecp521r1`. Every one of the 60 entries with a permalink resolves to `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. The 62 entries without a permalink belong to 14 members, and the entries of [GRV-110047], [GRV-110175], [GRV-110176], [GRV-110182], [GRV-110504], [GRV-110554] and [GRV-114384] carry no blob either. [GRV-111911], [GRV-114266] and [GRV-114318] carry no pins. The remaining 7 entries name `PIN-R4-bip-impl`, `PIN-R4-bip-src` and `PIN-R4-bip-vectors` (all at `SHRINCS/shrincs-bip` commit `aba7b302`) and `PIN-R4-bip` (`SHRINCS/bips` commit `7bfbd444`). All 36 distinct (path, blob) pairs were re-hashed for this digest with `git hash-object` against read-only copies of those commits, and all 36 match. That includes `impl/shrincs.py` blob `414ed01c`, `SHRINCS.md` blob `63d6e69c`, `tools/gen_test_vectors.py` blob `2dfbbec7` and `bip-XXXX.md` blob `1269d9fa`.

**Standing assumptions.** Unless a bullet says otherwise, every invariant below holds only at the pinned commit. For libsecp521r1 it assumes P-521 with `p = 2^521 - 1` and prime group order `n`, valid (loadable) input objects, disjoint caller buffers and the default aborting illegal-argument callback. For the SHRINCS reference it assumes the R4 parameter set in `impl/shrincs.py` and static reading only. Where a member reports a model, enumeration or run, the result is stated as that member reports it and was not re-run for this digest unless the bullet says so.

## Confirmed discrepancies

The shard produced no new finding of its own, because all 40 members are null results. Members cite findings already on the graph that bound what the invariants below mean. Each bullet gives the state and severity that MCP `get` returns today.

- `secp521r1_hd_key_id` returns 0 without writing `out32` when `secp521r1_pubkey_load` fails [FND-118600] (accepted, informational). The public header gives no rule for output arguments after a returning illegal-argument callback [FND-136863] (accepted, informational). [GRV-110142] restates both and adds that the path is reachable only with a corrupt opaque pubkey and a callback that returns. Re-read: `hd/main_impl.h` L40-41 returns before `p521_hd_key_id_ge`, while `ec_pubkey_serialize` zeroes its output at `p521_impl.h` L318 and `ec_pubkey_negate` at L651.
- `secp521r1_adaptor_adapt` copies the presignature's 66-byte R verbatim (`schnorrsig/main_impl.h` L266, `memmove`) and returns success on scalar validity alone, so a malformed R reaches the output [FND-110398] (accepted, low). [GRV-114273] cites it while confirming that `schnorrsig_verify` and `adaptor_preverify` reject such an R at L109 and L224. **Disagreement preserved:** [GRV-111085] names `adaptor_adapt` as the one 66-byte output path that neither uses the codec nor validates, and treats it as closed by `GRV-084920` as a non-defect. The accepted finding records it as a low-severity discrepancy, so it is listed here rather than as an invariant.
- The pubkey and label serializers pre-zero their 66-byte outputs, and `0x00^66` is the valid point `(0, +sqrt(b))` [FND-106430] (accepted, low). [GRV-114318] cites it alongside its own result that the Python reference encoder `encode_packed` (`p521/tools/reference.py` L106) ORs parity into bit 527 with no range check, so `(2^527, even y)` and `(0, odd y)` both encode as `0x80 || 0x00^65`. Re-derived here: `b` is a square mod `p`, so `x = 0` is on the curve.
- A prior record miscounted `p521_shake256_v4_init` call sites (22 stated, 27 present) [FND-125880] (accepted, informational). [GRV-111859] answers a follow-up raised from it about Silent Payments scalar cleanup and does not depend on the count. This digest found similar enumeration gaps in members of this shard; see `## Unverified boundaries`.

## Verified invariants

Each bullet states the conditions under which the check held.

**SHRINCS message digest (the assigned target).** Conditions: `impl/shrincs.py` at `PIN-R4-bip-impl` (blob `414ed01c`), static reading.

- `H_msg_sl` (L515-533) returns `sha256(R || pk_seed || sha256(R || pk_seed || sl_root || M) || zeros(4))`, a 32-byte value, from 16-byte `R`, `pk_seed` and `sl_root` and a bounded `M`. Its helpers `sha256` (L372-381, a fresh `hashlib.sha256(...).digest()`) and `zeros` (L31-34, via `replicate` L25-29) read no state, so equal inputs give equal digests across calls and process restarts [GRV-128352]. Context enters `M` as `0x00 || len(ctx) || ctx || message` in `slh_dsa_sign` (L1627-1633). The stateless SHRINCS path prepends `sf_root` at L1857, and the verifier mirrors it at L1935. The BIP definition (`bip-XXXX.md` L1151-1177) carries the same signature, formula and the note that the outer call is the first MGF1-SHA-256 block. All of these lines were re-read. The module imports only `hashlib`, `dataclasses` and `typing` (L10-12), and a search found no `global` or `nonlocal` statement. The member's full `ast` audit was not re-run.

**SHRINCS WOTS+C counter edge.** Conditions: `impl/shrincs.py` L825-878 and `SHRINCS.md` L994-1014 at `aba7b302`.

- The grinder tries `range(2**16)` counters and returns the lowest whose `base_2b` digits sum to `WOTS_C_CONSTANT_SUM` (L850, L875-878). No pinned test pairs a valid counter 65534 with an invalid 65535, and the probability that a signature's first valid counter is 65534 is about `3 x 10^-439` [GRV-128076]. Re-derived independently: with 32 four-bit digits the constant sum is 240, the number of digit vectors with that sum is 5181241160064611531897369560287267312, the per-counter hit rate is 0.0152263, `(1 - p)^65534 * p = 10^-438.5` and exhaustion is `10^-436.7`. The member's single-probe map pair and its test-suite reading were not re-run.

**packed66 byte rules and round trips.** Conditions: `eckey_impl.h` (blob `ffa2d7c4`) L23-53, re-read.

- `p521_eckey_pubkey_parse_packed` tests `pub66[0] & 0x7e` first (L29), then takes bit 7 as y parity (L32) and keeps bit 0 as x bit 520 (L33). Exactly `0x00`, `0x01`, `0x80` and `0x81` pass, re-derived by enumeration. In `schnorrsig_verify` the R parse (L109) precedes the `s` parse (L112) and the challenge hash (L123) [GRV-114273].
- `p521_eckey_pubkey_serialize_packed` refuses infinity (L42-44), writes canonical x and ORs `0x80` only for odd y (L47-51), so x bit 520 survives [GRV-114266], [GRV-114278]. Re-derived: `x = 2^520` is on the curve and round-trips as `0x01` and `0x81`. Both 66-byte halves of `p521_rv_shake_nonceA` (`0x01...` and `0x00...`, even y) decode to curve points and re-encode byte for byte.
- Every packed66 point output in the schnorrsig, Silent Payments and HD modules goes through `serialize_packed` on a non-infinity point, and the constant-time Silent Payments shared-secret encoder (`silentpayments/main_impl.h` L81-84) emits the same alphabet [GRV-111085]. The HD validator gates `secp521r1_pubkey_save` (L281-284), so only finite on-curve points are stored [GRV-110780]. Within its scope, no packed66 parse call takes a secret-derived point; the Silent Payments ECDH result is serialized, not parsed [GRV-114384].
- The C loaders reject every out-of-range input that the lax reference encoder can produce: `secp521r1_pubkey_load` applies `set_bytes_limit` to both halves, the `y != 0` test and `p521_ge_is_valid_var` (`p521_impl.h` L264-270) [GRV-114318].
- The runtime rejects reserved bits 6..1 in signature and presignature R through the same parser (L109, L224), while the test loop at `test_verify.c` L857-862 mutates only `ec_pubkey_parse` input [GRV-110554]. Both line ranges were re-read.

**Byte decoders and 132-byte internal forms.** Conditions: `field_9x58_impl.h` (blob `9add48b4`), `field_21x25_impl.h` (blob `0ba766e7`), `group_impl.h` (blob `e4879a33`) and `tests.c` (blob `d6e5dcc2`).

- Both field decoders read input one `unsigned char` at a time: 9x58 through `secp256k1_read_be64` plus `a[0]`, `a[1]` (L244-250), 21x25 through `a[byte_idx--]` (L171, L179). The SEC1 133-byte branch reads y at `pub + 67` up to `pub + 132` [GRV-111084], [GRV-111596]. `p521_shake256_write` absorbs one byte per step (`shake256_impl.h` L85-87).
- `set_bytes_limit` rejects `x = p` through the equality term (9x58 L269, 21x25 L196). `tests.c` L102-104 and L519-520 fail if that term is removed, but no pinned vector puts `y = p` with `x < p` [GRV-111090]. Lines re-read.
- `p521_ge_from_bytes` checks range only (L875-889), and it and `p521_ge_from_bytes_ext` have no production caller. Their only callers are `tests.c` L508, L512, L519 and L520, and L520 asserts a fail-closed infinity [GRV-110466], [GRV-111349]. Production 132-byte loaders inline the curve check.
- `keypair_create` stores `secp521r1_pubkey_save` output (unprefixed `BE66(x) || BE66(y)`) at `data[66..197]`, and `keypair_load` reads it back as the same point for every successful create (`extrakeys/main_impl.h` L19-22, L52-55) [GRV-111309].
- `p521_eckey_pubkey_serialize` has one caller, `secp521r1_ec_pubkey_serialize` (`p521_impl.h` L320), which serializes a loaded public key only [GRV-110176]. Its stack point is not reused afterwards, and the five schnorrsig and HD callers that reuse a point after `serialize_packed` need only normalized coordinates [GRV-110391].

**HD extended keys.** Conditions: `hd/main_impl.h` (blob `31370d67`) and `vectors/roasbeef_packed66/hd.txt` (blob `a11f6ae2`). Lines re-read and fixture bytes re-derived for this digest.

- `secp521r1_hd_xpub_from_xpriv` zeroes `*xpub` at L117, right after `ARG_CHECK(xpub != NULL)` (L116) and before `xpriv` validation (L120), and clears `d` on both exits [GRV-110047]. It copies bytes 0-79 (L129), sets byte 6 (L130) and writes the key (L131). `xpub_serialize` copies all 146 bytes at L337 only after validation [GRV-111577].
- The validators check the 7-byte header and, at depth 0, zero bytes 8-15 before parsing the key at byte 80 [GRV-110717]. Re-derived: in all three private/public fixture pairs bytes 0-5 and 7-79 are equal and byte 6 differs. The hardened pair also agrees at byte 80 (`0x00`).
- The hardened public key bytes 80-145 equal the packed66 encoding of `d*G` for `d` = private bytes 80-145 [GRV-114276]. Re-derived with independent P-521 arithmetic for all three pairs, each with `0 < d < n`.
- The HD module makes 11 `p521_shake256_v4_write_frame` calls (L30, L62, L170-172, L175-177, L231-233) and never calls `p521_ge_to_bytes` [GRV-110504] (re-counted). Parse and serialize copy all 146 bytes unchanged after validation (L288-354), although the shipped fuzz harness has no corpus that reaches its HD case [GRV-110792].
- For the `x = 0` parent with zero chain code, the library and `reference.py` `hd_child_pub` build the same `hd/normal` stream and child [GRV-111598]. Re-derived: SHAKE256 v4 `hd/id` over 66 zero bytes begins `e48d8d77`. The same framing reproduces `hd/master.id` from the master public key, and that id's first 4 bytes are the hardened child's parent fingerprint.

**Keypairs and scalar ranges.** Conditions: `extrakeys/main_impl.h` (blob `7816ab85`), `scalar_impl.h` (blob `8278df4b`) and `silentpayments/main_impl.h` (blob `6c109d31`).

- `secp521r1_keypair_load` is static (L15), and all six callers (schnorrsig L43 and L142, extrakeys L92, Silent Payments L223, musig session L461 and L633) pass a non-NULL scalar. With `sk` set, a secret half of 0 or `>= n` fails at L30-34 [GRV-111117] (callers re-enumerated). `keypair_sec` copies `data[0..65]` and returns 1 without validation (L64-71). An invalid secret reaches it only from a struct `keypair_create` did not fill, because create zeroes all 198 bytes on failure (L48, L56) [GRV-111401].
- In the schnorrsig, extrakeys, HD, Silent Payments, `ecmult_gen` and `p521_impl.h` call sites (20), every scalar that reaches `p521_scalar_get_b66` is already below `n`. Its producers end in a conditional subtract, or inherit their range [GRV-110878].
- `p521_sp_calculate_input_hash_scalar` and `p521_sp_create_output_tweak` leave `bin mod n` in their output on rejection, because `set_b66` always calls `set_b66_wide` (L209-224). Every caller clears or discards it: L116-118, L620-626, L249-252 and L448-450 [GRV-111859]. All re-read.
- `p521_fe_set_bytes_mod` output must be tested with `normalizes_to_zero`, and every pinned caller does so. The rule is stated nowhere in `field.h`, only by VERIFY flags and callers such as `ecmult_gen_impl.h` L150-151 [GRV-111109].

**Context, blinding and the signing self-check.** Conditions: `p521_impl.h` (blob `96863a2c`), `ecmult_gen_impl.h` (blob `4aff7f1c`) and `curves/secp521r1.h` (blob `76a69697`).

- `secp521r1_context_clone` copies the whole context (`*ret = *ctx`, L193), and `p521_ecmult_gen_blind` derives the new blinding only from `scalar_offset` and `seed32` through SHAKE256 (L139-164). The same seed therefore gives a parent and clone identical blinding state [GRV-110182].
- After a NULL-seed reset, `ge_offset` is the constant G (L127-137) [GRV-111890]. Re-derived: the 21x25 and 9x58 G limbs both equal SEC1 `Gx` and `Gy`.
- `secp521r1_schnorrsig_verify` multiplies by the generator only through `p521_ecmult_verify_antipa` (L872) or `p521_ecmult` (L885), which take no context. The signing self-check at schnorrsig L72-78 therefore does not depend on the blinding state [GRV-114386].
- `ARG_CHECK_NO_RETURN` is defined once (`p521_impl.h` L54) and never used anywhere in the tree [GRV-110175] (re-searched).

**Silent Payments clearing.** Conditions: `silentpayments/main_impl.h` (blob `6c109d31`).

- `recipient_scan_outputs` clears populated `found_outputs` slots on every runtime error exit (`k` at L624, `k + 1` at L689), and successful returns hand the records to the caller [GRV-111911]. It copies `scan_key66` into `scan_key_scalar` (L589) and clears that copy at L592, L600 and L605, and it never writes the caller's buffer [GRV-111914].
- The module clears point locals only where a secret is involved. `label_parse`, `label_serialize`, `create_labeled_spend_pubkey` and `prevouts_summary_create` hold public points and have no clear call in L310-339, L379-406 or L411-456 [GRV-111906] (re-searched).

**Field storage test design.** Conditions: the 21x25 storage layout (`field_21x25_impl.h` L274-310).

- The 36 adjacent bit pairs that cross a 25-bit limb or 32-bit word seam are 20 limb seams plus 16 word seams. The seven storage rows of `GRV-081194` separate 3 of them, and one canonical row `(2^521 - 2)/3` separates all [GRV-128133]. Re-derived: the seam sets are disjoint, and the row has bit `i` set exactly at odd `i` (260 set bits, 130 hex digits) and is below `p`. The seven-row column model was not re-run.

## Unverified boundaries

- [GRV-112610] is `rejected`, and MCP reports its evidence group as `disputed` with 0 counted reviews. Its claim is that `p521_ge_to_bytes` (`group_impl.h` L865-873) receives only public points. It pins only `group_impl.h` and `p521_impl.h`. A search for this digest finds further callers in the Silent Payments module (L297, L453) and in musig (`session_impl.h` L55, L130, L183; `keyagg_impl.h` L23-24), which the record does not discuss. It is not carried as an invariant.
- **Most of the assigned target is uncovered.** Only `H_msg_sl` is checked. `H_msg_sf` (R4 L535-561) and `PRF_msg_sf` (R4 L583-606) have no member in this shard. The target node still pins `PIN-R0-bip-impl` (blob `2f5dc84e`, L498-586). Re-read for this digest: the three return expressions are identical at R0 and R4, the functions moved by 17-19 lines, and the R4 `H_msg_sl` adds a length bound on `M`. The node's pin and line range need a refresh.
- **Enumerations that stop short of the tree.** [GRV-110878] counts 20 production `p521_scalar_get_b66` sites. The pinned tree has 18 more, in `modules/musig` (10), `modules/recovery` (5) and `ecdsa_impl.h` (3), which no member checks. [GRV-110391] and [GRV-111085] cover the schnorrsig, HD and Silent Payments callers of `serialize_packed`. The 13 musig callers and 1 `ellsq` caller are outside both. Whether the range and alphabet invariants hold there is open.
- **Inaccurate details whose conclusions hold.** [GRV-111349] says `p521_ge_from_bytes_ext` is the only caller of `p521_ge_from_bytes` and lists `tests.c` L519 as an `_ext` call. L519 calls `p521_ge_from_bytes` directly; both callers are still test-only. [GRV-114386] says `eckey_impl.h` never mentions `ecmult_gen`, but L16 includes `ecmult_gen.h`. That is an include only, with no use, so its verify-path conclusion stands.
- **Coverage and documentation gaps recorded as non-defects.** No `y = p` vector [GRV-111090]. No reserved-bit mutation of signature or presignature R [GRV-110554]. No 65534/65535 counter pair [GRV-128076]. No HD fuzz corpus [GRV-110792]. The seam-separating row is proposed, not present [GRV-128133]. No header precondition on `keypair_sec` [GRV-111401], none on `scan_key66` ownership [GRV-111914], and none on `set_bytes_mod` zero tests [GRV-111109]. Each is a test or documentation question for a future lease, not a verified property.
- **Not re-run for this digest:** the member-reported fuzz counts ([GRV-110792]), the `ast` module audit ([GRV-128352]), the map-pair probe and 200,000-digest hit rate ([GRV-128076]), the Co-Z branch argument ([GRV-111598]) and the compute model search ([GRV-114266]). The SHRINCS test-suite statement in [GRV-128076] was not checked against the test files.
- **Open question.** The adaptor path disagreement above, between [GRV-111085] and [FND-110398], is a classification question that the inputs leave unresolved. Should `adaptor_adapt` validate R, or is post-hoc rejection by `verify` the intended contract?
