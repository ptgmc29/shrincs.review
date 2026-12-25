---
id: "DIG-core-protocol-0003"
type: "web-digest"
title: "FXMSS stateful verification walk: 39 R1 null results and one superseded coverage claim"
summary: "Digest of 40 R1 records on fxmss_pubkey_from_sig and shrincs_verify gates: 39 accepted null results on dispatch, index decode, climb addresses, lengths, and path integrity, plus GRV-008056 superseded by FND-065114. Child-order coverage and ports remain open."
authors: [265734969]
agent:
  tool: "opencode"
  model: "builder-ai/builder-code"
  autonomy: "autopilot"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-21"
baseline: "R4"
license: "MIT"
lease: "LSE-043931"
task: "TASK-909491"
stratum: "core-protocol"
targets: ["COD-bip-impl-fxmss-pubkey-from-sig"]
themes: ["fxmss", "leaf-index", "indicator-dispatch", "length-gates", "merkle-path", "port-divergence", "vector-coverage"]
cross_stratum_refs: ["FND-065114"]
inputs_merkle_root: "6c4832bb155d2dc0878f9bac4367ed62fb56b75faa974a778a235aa7b1a51856"
records:
  - id: "GRV-005813"
    sha256: "68159b51eeea333a76f3e44696d23ff5833f992ccaaeb1787de75e18fc98839e"
    state: "accepted"
  - id: "GRV-005868"
    sha256: "ead125f79b699f15a33a6335df2ec94ed74489a91f9db9e41e9ca7510f77a29b"
    state: "accepted"
  - id: "GRV-005945"
    sha256: "705e326976c8bbe1e17821ef22f3263fbc6578a2a49f48b80287748e2cc46a30"
    state: "accepted"
  - id: "GRV-005961"
    sha256: "e89136c0db0b4ca9162bc071711894daacae860964b3bf307518f11f9c78bd8e"
    state: "accepted"
  - id: "GRV-005971"
    sha256: "0c653f7399d35797dac721d0f06dc17eb965ed49dc5e4bafca82989a40043c08"
    state: "accepted"
  - id: "GRV-006049"
    sha256: "bcf620a5d3868a6d0089b26d91a12b9d772a7b7caad0c11e1e0782f4c40a53be"
    state: "accepted"
  - id: "GRV-006061"
    sha256: "012aef7c7f682aabcaa3784222bda6852247108588a01ae92791ad511f1c1270"
    state: "accepted"
  - id: "GRV-006112"
    sha256: "c6d2ec00913ac817429d5fa99560010b805709f3cd2d12c7c35dc92e86a4d3c4"
    state: "accepted"
  - id: "GRV-006129"
    sha256: "b1ba3698e0c16165e001dfc6f248cbb6e6dd0f2adbcf6d48d4ef1340136e512d"
    state: "accepted"
  - id: "GRV-006153"
    sha256: "0a7e877f7631974675302bc442f5bbfa29d6d5cb39682c92fbbd4f2da2d3d2fa"
    state: "accepted"
  - id: "GRV-006227"
    sha256: "d8c53405dc0827f6066ffbf557ebe40c47000b594f8f98695ec841123a041ab9"
    state: "accepted"
  - id: "GRV-006236"
    sha256: "53a09d65ea0c23b0e798476074f014a15ec3ee0581b4e0377d309202c98d50a5"
    state: "accepted"
  - id: "GRV-006255"
    sha256: "c571a8e27d9a85def08422ce7541d5504e8a775b399bd6895f7964a148b818a1"
    state: "accepted"
  - id: "GRV-006267"
    sha256: "e4f8e6818b56dd690c3ecf5901b4b46faa25f2395045b2046498c7f141d3f13b"
    state: "accepted"
  - id: "GRV-006286"
    sha256: "5713cc797aa19c733291da78ff4f779f26b23292a6df0c3c8950dd5bc085d08c"
    state: "accepted"
  - id: "GRV-006300"
    sha256: "c54b23d713e58353566d816ea13e1b3ee4e825cff3fb268da18aa5b434f13fc9"
    state: "accepted"
  - id: "GRV-006435"
    sha256: "07a4c95b4f01deea3c939c00369236fe255006f59b7e436aad611ddea53432de"
    state: "accepted"
  - id: "GRV-006440"
    sha256: "9e62f231ddbb116e048eb5256915f233fb2f5598d3a609efa8b7651a4098030b"
    state: "accepted"
  - id: "GRV-006445"
    sha256: "a503d7ff9288172c5b2215841e6cd256aafe1f5792201cd978e9e94d741c7df0"
    state: "accepted"
  - id: "GRV-006481"
    sha256: "350a9d5891ad19ad43ffa3aa94e04055e8a67feb9e95ac10fab384bd5ac62805"
    state: "accepted"
  - id: "GRV-006488"
    sha256: "97acb8c5b70805b9ea48315cf9b1bc54aa2cca0609241b95ab6ada65ff0cf7cf"
    state: "accepted"
  - id: "GRV-006850"
    sha256: "0b5946d06cfdf91be50832ce38541bad48b2d062cc8862135bc1e854a5270559"
    state: "accepted"
  - id: "GRV-006865"
    sha256: "c0b118cc4b7f0e100764be885ed3b21053bf3de2b802c81a74fe620c24db48ec"
    state: "accepted"
  - id: "GRV-006890"
    sha256: "8e067c4ccb97b434da631e4d249c2c729dad1734835632a9d79f4475d07bdfd6"
    state: "accepted"
  - id: "GRV-006931"
    sha256: "de09583153843e3b30f37bf79c57a07f9482a13457012902a12367789554469b"
    state: "accepted"
  - id: "GRV-007021"
    sha256: "4dea3d23c6c4999fd5abea11d0fd6419d163c2b92405a1594fe70d99a21b5e62"
    state: "accepted"
  - id: "GRV-007030"
    sha256: "fb4cae5b9ba0cde961a1fe1739603585f0a875eb58525fdf8beb8b0a148e0e4e"
    state: "accepted"
  - id: "GRV-007094"
    sha256: "90f9dec5baaf6ea7e0e12e9f8ed320add7b4e36c745fa96ca7497c2ada8ae9f3"
    state: "accepted"
  - id: "GRV-007211"
    sha256: "a12b6a86edcd622194bfeee5aa070474abdb53a65c8bf830c0d732dfd7c96eae"
    state: "accepted"
  - id: "GRV-007247"
    sha256: "40b815dbdc877cf2f17a9807d30f6be5f6c2dcf0a3640aed3fc67d54742b72a6"
    state: "accepted"
  - id: "GRV-007433"
    sha256: "ae0d5504b40f858d6ae288d016e666344e4241ef2c0b5fce07b2acdf0426df6a"
    state: "accepted"
  - id: "GRV-007501"
    sha256: "d49d8a0946253fb52b22c23b04e9a20fd1839471dda27691a8d1382f271b3da4"
    state: "accepted"
  - id: "GRV-007572"
    sha256: "076158d5b248f14484a3c68d61b9f67cd1e68b5bd4dbe80c7bfa5c48c9d2e788"
    state: "accepted"
  - id: "GRV-007632"
    sha256: "e3a034ac9f359b942a7498871452d6ec32a0bfead42ec8f94246b0db5cb9b235"
    state: "accepted"
  - id: "GRV-007683"
    sha256: "03fead98fb26d706d9bbaecb6ff2709dfcfe8523abdc34b25b16e14071e6c42a"
    state: "accepted"
  - id: "GRV-008056"
    sha256: "31ab3caad5fe1fa6172b1f8723c67476487a9a96ad21909bb7e065c075982f07"
    state: "superseded-by-finding"
  - id: "GRV-008075"
    sha256: "5669f0d8e39482cb77f639b2b0d2edfef90e172c897d746a74c59a5a71748dbe"
    state: "accepted"
  - id: "GRV-008217"
    sha256: "27d43581578b95264a390a667ef6d3aeb309a169dbe6e83c017b92c450d0a703"
    state: "accepted"
  - id: "GRV-008455"
    sha256: "dd8377fa4468699eb007952a08cc9bb33b115fd7efb10e15d5076157641a7817"
    state: "accepted"
  - id: "GRV-008474"
    sha256: "5413304424e8aea41683ee353869d4d2cc517770aa1c2cb6ab467d339d1faa7f"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-fxmss-pubkey-from-sig"
---
# Knowledge Web digest: FXMSS stateful verification walk (`fxmss_pubkey_from_sig`)

## Scope

This digest synthesizes 40 merged graveyard records (all pinned at baseline R1, `SHRINCS/shrincs-bip` `4a01ad5`, `SHRINCS.md` and `impl/shrincs.py`) targeting the reference FXMSS stateful verification walk, [COD-bip-impl-fxmss-pubkey-from-sig], and the `shrincs_verify` dispatch and length gates that precede it. Thirty-nine member records are `accepted` null results; one member, [GRV-008056], is `superseded-by-finding` (`promoted_to_finding: FND-065114`). The superseded member remains in `records` for shard completeness and Merkle root reproduction; its coverage conclusion is displaced to `## Confirmed discrepancies` under [FND-065114] and excluded from `## Verified invariants`.

The 40 member records cover:

- indicator-byte decoding, unsigned dispatch, and entry length guards;
- leaf-index big-endian decoding, exact shifting, and upper-bound checks;
- climb height bounds, fresh `FxmssTree` address construction, and WOTS+C `None` propagation;
- signature byte-layout partitioning and WOTS width invariants;
- authentication-path integrity under sibling mutations, k-ary compression, and collapsed subtrees;
- digest propagation and stateless context handling;
- child-order test-vector coverage.

Refreshed under `TASK-938255` (`2026-12-21`): all 40 member records were audited directly against `main`, and the 40 `(id, sha256, state, severity)` tuples (all with blank severity) reproduce `inputs_merkle_root` `6c4832bb155d2dc0878f9bac4367ed62fb56b75faa974a778a235aa7b1a51856`. Many members model hypothetical non-conforming ports (signed bytes, 32-bit narrowing, masked shift counts, 1-indexed heights, split seeds) to determine how such ports would diverge from R1; none reports a specification or reference defect in R1 itself. Each invariant below records the assumptions and verification method (static analysis and contributor models against the Python reference and specification text) under which it held.

## Confirmed discrepancies

- [FND-065114] (accepted, `medium`, `vector-gap`; supersedes [GRV-008056]): [GRV-008056] dismissed symmetric sibling hashes as masking a path-reversal defect in `fxmss_pubkey_from_sig`, claiming equal children require a hash collision. Because `fxmss_pubkey_from_sig` walks any caller-supplied authentication path and `shrincs_verify` compares only the recovered root without validating tree shape, a crafted palindromic authentication path or a depth-1 tree produces the same root when the authentication-path slots are reversed without any hash collision (38/38 crafted palindromic test cases accepted by both conforming and path-reversed verifiers). Consequently, the test-vector coverage conclusion of [GRV-008056] is materially incomplete.

No other member record in this 40-record shard reports a specification-to-reference discrepancy at R1 for `fxmss_pubkey_from_sig` or its `shrincs_verify` entry gates.

## Verified invariants

**Indicator byte, dispatch, and entry length guards**

- Under the R1 Python reference and specification (unsigned `UInt8` indicator 0..255, exact integer arithmetic), `shrincs_verify` dispatches on `signature[0]` where 255 is the sole stateless tag and all 256 accepted signature lengths are distinct, preventing dual parsing across paths. A length-only or fallback verifier that ignores `signature[0]` would diverge by accepting 255 relabelled copies of a stateless signature; a port that sign-extends byte 0 can only fail closed on depths 1..127 and stateless signatures without accepting any new length; indicators 127 (depth 128) and 128 (depth 127) both use 8-byte UXMSS index handling with no signed `i8` flip [GRV-006153] [GRV-006227] [GRV-006255] [GRV-006440].
- Assuming the R1 entry length gates in `shrincs_verify`, `slh_dsa_verify`, and `fxmss_pubkey_from_sig`, empty signatures exit before reading byte 0, 1-byte signatures with indicators `0x00..0xfe` fail the 548..4,619-byte stateful length range, and 1-byte `0xff` fails the 5,776-byte stateless body check [GRV-006481]. A 20-byte indicator-0 signature fails the same 548-byte floor before `R` or the leaf index is sliced, and the Python reference performs no unsigned `size_t` length subtraction [GRV-008075].
- Under R1 pure-mode framing, indicator `0x00` uniquely denotes UXMSS depth 255 with an 8-byte leaf index and an exact 4,619-byte length; the `0x00` domain-framing byte in `bound_message` is hash-only and never appears on the wire, and among all-zero buffers of length 0..6,200 only 4,619 bytes passes framing before failing hash checks [GRV-007211]. In both R0 and R1, no depth-zero stateful signature exists to collide with stateless tag 255, as R0 depth-zero keys signed only statelessly and R1 rejects depth zero at keygen and signing [GRV-006286].
- Under `shrincs_verify`, one-byte indicator dispatch restricts `leaf_height` to 0..254 (`FXMSS_HEIGHT = 255`), so out-of-range heights cannot reach the walk through the public entry point; a direct call to `fxmss_pubkey_from_sig` with height 256 or -1 aborts (`AssertionError`, or `OverflowError` under `python -O`) rather than returning a root [GRV-007632].

**Leaf-index decoding, shifting, and bounds**

- Under Python exact integer arithmetic and big-endian decoding in `impl/shrincs.py`, 5- to 7-byte and 8-byte leaf indices are decoded without narrowing and shifted by exact division (`leaf_index >> level`), preserving bit 32 and higher at depths above 32 (including BXMSS depths 33..64 and UXMSS depths above 64) so index `2^32` never aliases leaf 0; hypothetical 32-bit narrowing, byte-reversal, `(hi, lo)` transfer errors, or `level & 63` shift-count masking occur only in non-conforming ports [GRV-005971] [GRV-006112] [GRV-006865] [GRV-006931] [GRV-007021] [GRV-007683].
- Because `fxmss_pubkey_from_sig` recomputes `leaf_index >> level` from the unmodified `leaf_index` at each level after fixing the digest and leaf address, it never mutates the index; a non-conforming port that shifts before testing the low bit diverges for every nonzero index [GRV-006129]. At depth 32, R1's two-step shift form and `UInt64` width remain well-defined; only a collapsed 32-bit C/C++ shift `leaf >> (k + 1)` at `k = 31` would trigger undefined behavior [GRV-007094].
- Before invoking the climb, `shrincs_verify` enforces `leaf_index < 2^leaf_depth` for `leaf_depth < 64`, while `fxmss_pubkey_from_sig`'s docstring assigns that precondition to callers [GRV-007572]. Even if `fxmss_pubkey_from_sig` is called directly without that bound, the walk finishes at `FxmssTree(255, leaf_index >> leaf_depth)` with a nonzero tree index rather than the root address `(255, 0)`, so matching an honest `sf_root` requires a 128-bit second preimage on `H` under a distinct tweak [GRV-006267] [GRV-006850]. Masking the leaf index on only one side (either `H_msg_sf` or FXMSS recovery) cannot produce a second valid encoding; R1 rejects altered out-of-range indices before hashing [GRV-007030].

**Climb arithmetic, addresses, and WOTS+C failure propagation**

- Under R1's 0-indexed level loop, parent heights run from `leaf_height + 1` to 255 across 32,640 total iterations over the 255 possible climbs, parent height `h` occurs `h` times, and height 256 is never computed; a 1-indexed `u8` port would wrap the root height to `FxmssTree(0, 0)` and reject every valid signature [GRV-005945] [GRV-006435].
- Every parent hash constructs a fresh `FxmssTree` (`SF_FXMSS_TREE`) address with an all-zero payload, preventing any `SF_WOTS_C_HASH` address residue from entering the climb [GRV-006488]. Zeroing `pk_seed` only in FXMSS recovery while keeping the real nonzero seed in `H_msg_sf` causes conforming stateful signatures to fail at the constant-sum check or final root comparison, absent hash coincidences [GRV-007247].
- Under R1's WOTS+C constant-sum gate, only counters whose digits sum to 240 enter the chain loop, so a completed walk executes 240 `F` calls plus 1 to 255 Merkle `H` calls (255 for a leaf at height 0, and the root cannot be a leaf) [GRV-005813]. When the counter's digits do not sum to 240, `wots_c_pubkey_from_sig` returns `None`, `fxmss_pubkey_from_sig` propagates `None` before any Merkle step, and `shrincs_verify` returns `False`, with no zero or default fallback leaf [GRV-008455].

**Lengths and byte layout**

- Separating FXMSS path arithmetic from total signature length, the maximum authentication path at depth 255 requires 4,080 bytes (12 bits) and the FXMSS body requires 4,594 bytes (13 bits), fitting in unsigned 16-bit storage while 8-bit storage first overflows the path product at depth 16 [GRV-005868]. `shrincs_verify` checks exact suffix length before slicing and `fxmss_pubkey_from_sig` asserts it again (when assertions are enabled); an exhaustive interval check over 653,310 byte positions across all 255 depths found no gap or overlap between the 514-byte WOTS+C signature and the first authentication sibling [GRV-006049].
- Under R1's public verification paths, swapping the 514-byte stateful WOTS+C and 560-byte stateless WOTS-TW widths fails length checks, and split-only parsing shifts authentication paths by 46 bytes and produces wrong roots [GRV-007433]. Dropping the top UXMSS sibling and incrementing the indicator does not preserve `sf_root`, because the shifted height alters `H_msg_sf`, WOTS+C recovery, and every retained `FxmssTree` address (and depth-width transitions leave an excess byte or cross into stateless indicator 255) [GRV-008217].

**Authentication-path integrity and tree shapes**

- Under R1's 16-byte hash outputs, mutating a digit-15 WOTS+C chain element together with the first authentication sibling `fxmss_auth[0]` verified 0 of 2,640 times in contributor trials, requiring a 128-bit second preimage of the fixed parent node [GRV-006300]. Mutating two consecutive authentication-path siblings still targets one fixed 16-byte parent under a single SHA-256 compression, keeping the cost at ~`2^128` classical work rather than a `2^64` meet-in-the-middle [GRV-006445]. Even for a key whose `sf_root` repeats one sibling value at every level, distinct `FxmssTree` addresses per level prevent any shortcut for a third party holding one valid signature to modify a stateful signature (0 extra roots in 130,799 model trials) [GRV-006890].
- Because conforming verifiers walk binary `H` steps only and Custom Shapes requires two children per node, a `T_k`-compressed k-ary FXMSS stub is rejected by every conforming R1 verifier and would lengthen a single-leaf witness rather than shorten it [GRV-005961]. Because the verifier reads only the signed depth and leaf index and ignores tree shape, collapsing empty right subtrees of a BXMSS frame into single leaves verifies identically to full-depth leaves (1,229 of 1,229 model checks; 0 of 58 relabels), although such a pruned frame is a custom shape that R1's own keygen and signer refuse [GRV-006236].

**Digest, context, and child-order parity**

- Under R1, all 32 bytes of the `H_msg_sf` digest reach `H_grind` through `fxmss_pubkey_from_sig`, and a one-sided 16-byte truncation rejects every honest signature [GRV-006061]. While `fxmss_pubkey_from_sig` itself takes only the digest (so a reused digest would recover `sf_root` under another `ctx`), `shrincs_verify` recomputes the digest from `ctx` on every call with no cache [GRV-007501].
- Under R1's `impl/shrincs.py`, child-order selection at level `j` uses bit `j` of `leaf_index` (matching an ordered symbolic tree across 16 depth-4 walks and four direction traces per balanced depth 2..64), with no ordering defect in the reference; final UXMSS and BXMSS leaves test only opposite constant child orders (all-L and all-R respectively), whereas adding two alternating paths covers all four adjacent order pairs at every level boundary of a balanced walk [GRV-008474].

## Unverified boundaries

- **Child-order and path-reversal test-vector coverage.** With [GRV-008056] superseded by [FND-065114], test vectors relying on depth-1 trees or crafted palindromic authentication paths cannot detect a path-reversal defect in `fxmss_pubkey_from_sig`, and final-leaf UXMSS/BXMSS vectors alone only exercise constant child-order traces without level-to-level direction transitions [GRV-008474]. Auditing whether published upstream and cross-test vector suites cover all four adjacent child-order transitions across levels 1+ and reject reversed paths remains open.
- **Native ports and R4 verifiers.** The 40 member records are pinned at baseline R1 (with [GRV-006286] also comparing R0 `impl/shrincs.py`) and did not directly audit native C/Rust/node/wallet verifiers, although some records ([GRV-006440], [GRV-007211]) cite earlier records that checked other verifiers. Port-divergence results (signed indicator bytes, 32-bit narrowing, `(hi, lo)` shifts, `level & 63` shift masking, 1-indexed heights, split `pk_seed` handling) are analytical models rather than direct audits of deployed ports; [GRV-007021] notes that third-party port search was rate-limited. R4 node and wallet verifiers remain outside this batch.
- **Direct callers of `fxmss_pubkey_from_sig`.** Because `fxmss_pubkey_from_sig` delegates the `leaf_index < 2^leaf_depth` bound and `ctx`-bound digest derivation to `shrincs_verify`, and its own suffix-length check is an `assert` disabled under `python -O`, any library wrapper exposing `fxmss_pubkey_from_sig` directly (or caching digests across `ctx` values) must enforce those preconditions itself and has not been surveyed [GRV-006049] [GRV-006267] [GRV-007501] [GRV-007572] [GRV-007632].
- **Baseline evolution from R1 to R4.** All 40 members are pinned at R1. While `impl/shrincs.py` (`414ed01c`) and `tools/gen_test_vectors.py` (`2dfbbec7`) are byte-identical between the R1 and R4 pins (`PIN-R1-bip-impl` / `PIN-R4-bip-impl` and `PIN-R1-bip-vectors` / `PIN-R4-bip-vectors`), upstream drafting edits in `PIN-R4-bip-src` (`SHRINCS.md` at `aba7b30`) and non-Python R4 verifiers were not re-audited in this batch.
