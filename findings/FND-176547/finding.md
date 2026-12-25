---
id: "FND-176547"
type: "finding"
title: "No rust-miniscript-dev test feeds an independent 0xc4 P-521 leaf script into MrLeaf::parse_script"
summary: "Every MrLeaf::parse_script test in rust-miniscript-dev only parses scripts emitted by MrLeaf::encode and asserts no 0xc4 wire opcode or leaf-hash bytes, leaving shared template errors unverified against consensus 0xc4 P-521 scripts."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon-high"
      role: "adversarial skeptic review of draft finding"
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-125376"
lease: "LSE-203241"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml (severity-4): a concrete, actionable test-coverage defect in a pinned upstream implementation leaving a specified requirement untested. Production MrLeaf::parse_script and MrLeaf::encode agree with bitcoin-dev on minimal-push 0xc4 templates, so no active runtime defect is shown, but symmetric encoder/parser template regressions pass the entire crate test suite without any external consensus oracle."
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c, all 13 direct MrLeaf::parse_script test call sites (src/descriptor/mr.rs:1186, 1187, 1198, 1207, 1209, 1223, 1447, 1448, 1474, 1475, 1510, 1527, 1658) and both indirect PSBT finalization tests (mr.rs:1345-1415, 1692-1780 via src/psbt/finalizer.rs:389) parse only scripts emitted by MrLeaf::encode (mr.rs:600-614), and no 0xc4 test asserts any script opcode byte (OP_CHECKSIG, OP_CHECKSIGADD, OP_NUMEQUAL) or hardcoded leaf hash. Even with negative parser guards tested separately, any symmetric template deviation shared by MrLeaf::encode and MrLeaf::parse_script/parse_tail outside a finite negative blacklist (such as emitting and expecting OP_NOP instead of OP_CHECKSIG, OP_ADD instead of OP_NUMEQUAL, or an altered 66-byte P-521 wire encoding or leaf hash) passes 100% of rust-miniscript-dev tests despite failing consensus under SigVersion::P2MR_ECC, and downstream bdk-dev tests/p2mr_vectors.rs covers only single-key 98-byte P521Secp256k1 leaves (zero 66-byte P-521 leaves and zero multi_mr leaves)."
targets:
  - "COD-net-miniscript-mr-leaf"
  - "COD-net-miniscript-mr-keys"
  - "IMP-net-miniscript"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "600-712"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L600-L712"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1175-1224"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1175-L1224"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1417-1531"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1417-L1531"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1654-1689"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1654-L1689"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "372-407"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L372-L407"
  - pin: "PIN-R4-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "730-1153"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L730-L1153"
  - pin: "PIN-R4-net-wallet"
    path: "tests/p2mr_vectors.rs"
    blob: "56decfc13a80948afb3e2e1c296dad4d4510f785"
    lines: "118-160"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr_vectors.rs#L118-L160"
links:
  - type: "about"
    target: "COD-net-miniscript-mr-leaf"
  - type: "about"
    target: "COD-net-miniscript-mr-keys"
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "FND-031342"
  - type: "cites"
    target: "FND-091561"
  - type: "cites"
    target: "GRV-112692"
assumptions:
  - "Static source inspection of shrincsnet/rust-miniscript-dev (5365f5e1), shrincsnet/bitcoin-dev (d8b78453), and shrincsnet/bdk-dev (88a2202a), plus clean-room Python verification of all 50 0xc4 entries in bitcoin-dev src/test/data/p2mr_script_vectors.json; no upstream Rust or C++ code was compiled or executed."
  - "A differential consensus test for MrLeaf::parse_script requires feeding 0xc4 script bytes produced independently of MrLeaf::encode (for example from bitcoin-dev consensus vectors or fixed wire bytes verified against bitcoin-dev) and asserting recovered keys, threshold, and wire bytes."
evidence: "Exhaustive ripgrep sweep of rust-miniscript-dev finds 13 direct MrLeaf::parse_script test call sites (all in src/descriptor/mr.rs) and 2 indirect PSBT finalization tests (via construct_mr_witness in src/psbt/finalizer.rs:389), every one fed exclusively by MrLeaf::encode; bitcoind-tests/tests/test_desc.rs:243 panics on Descriptor::Mr. Zero 0xc4 unit tests check script opcode bytes or hardcoded leaf hashes. Clean-room Python model confirms current MrLeaf::parse_script/encode agree byte-for-byte with bitcoin-dev p2mr_script_vectors.json valid 0xc4 template vectors (0-based indices [91]-[93], [104]-[106], [124]-[125]), while symmetric encoder+parser template mutations pass every crate test."
finder_confidence: 0.95
prior_art: "Checked /work/repo/findings/ and /work/repo/graveyard/ plus MCP duplicate_check. Prior parser test-gap findings on src/descriptor/mr.rs (FND-004834, FND-031342, FND-091555, FND-091565, FND-092048) cover negative rejection guards when mutating only the parser; FND-001371 and FND-091561 cover skipping bitcoind-tests and its unreachable Descriptor::Mr arm; FND-070165 covers non-minimal push rejection; GRV-112692 models encode/parse_script internal round-trip consistency; FND-091564 covers SatoshiPortal/bdk-hashcover. None reports the missing positive external wire-script oracle (zero independent consensus-verified 0xc4 P-521 vectors and zero 0xc4 opcode/leaf-hash byte assertions) in rust-miniscript-dev tests."
follow_ups:
  - title: "Does any test feed independent 0xc2 PQC multi_mr leaf scripts into MrLeaf::parse_script?"
    question: "Does any test in rust-miniscript-dev or bdk-dev feed consensus-verified 0xc2 PQC multi_mr leaf scripts (with 0x01, 0x03, or 0x07 keys produced outside MrLeaf::encode) into MrLeaf::parse_script and verify the recovered keys, threshold, and leaf hash against bitcoin-dev?"
    why: "bdk-dev tests/p2mr_vectors.rs covers only single-key 0x07 pk_mr leaves and rust-miniscript-dev tests only invert MrLeaf::encode; checking whether 0xc2 multi_mr scripts have any external consensus vector coverage completes the audit of MrLeaf::parse_script differential testing across both leaf versions."
    targets:
      - "COD-net-miniscript-mr-leaf"
      - "COD-net-miniscript-mr-keys"
      - "IMP-net-miniscript"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `rust-miniscript-dev`, `src/descriptor/mr.rs` (lines 6–47 and 658–712) implements P2MR leaf scripts matching `bitcoin-dev` (`doc/p2mr-pqc.md`). For ECC leaf version `0xc4`, it defines `pk_mr` (`<KEY> OP_CHECKSIG`) and `multi_mr` (`<KEY_1> OP_CHECKSIG <KEY_2> OP_CHECKSIGADD ... <KEY_n> OP_CHECKSIGADD <k> OP_NUMEQUAL`) over 66-byte P-521 keys and 98-byte P-521+secp256k1 keys. `MrLeaf::parse_script` recovers keys and thresholds during PSBT finalization (`src/psbt/finalizer.rs`, line 389).

## The issue

This finding is about the P2MR leaf parser tests in `rust-miniscript-dev`, not the SHRINCS scheme itself. No test in `rust-miniscript-dev` feeds an independently constructed or node-verified `0xc4` P-521 script into `MrLeaf::parse_script`. Every direct and indirect test only parses scripts emitted by `MrLeaf::encode`, and no `0xc4` unit test checks any script opcode byte (`OP_CHECKSIG`, `OP_CHECKSIGADD`, `OP_NUMEQUAL`) or hardcoded leaf hash.

## Does it matter

Tests that only invert `MrLeaf::encode` lack an external wire-format oracle and miss template errors shared by `MrLeaf::encode` and `MrLeaf::parse_script`. Substituting `OP_NOP` for `OP_CHECKSIG` or `OP_ADD` for `OP_NUMEQUAL` in both functions leaves every crate test passing while producing scripts the node rejects. Downstream `bdk-dev` (`tests/p2mr_vectors.rs`) checks only single-key 98-byte `0xc4` leaves, leaving 66-byte P-521 leaves and `0xc4` `multi_mr` leaves unverified against node vectors.

## What would fix it

Add tests in `src/descriptor/mr.rs` that pass consensus-verified `0xc4` scripts from `bitcoin-dev` (`src/test/data/p2mr_script_vectors.json`, covering 66-byte `pk_mr`, 98-byte `pk_mr`, and 2-of-3 `multi_mr`) to `MrLeaf::parse_script`, asserting exact recovered keys, threshold, leaf hash, and raw script bytes.

## Words I introduce

None.

---

## Detailed analysis

### 1. Exhaustive inventory of `MrLeaf::parse_script` test call sites in `rust-miniscript-dev`

At `PIN-R4-net-miniscript` (`shrincsnet/rust-miniscript-dev` commit `5365f5e14b8cd98ed564e226441faf93ed03565c`), an exhaustive search across `src/`, `tests/`, `examples/`, and `bitcoind-tests/` finds only two production callers of `parse_script` (`src/psbt/finalizer.rs:70` for `MuxLeaf` and `src/psbt/finalizer.rs:389` for `MrLeaf`) and **13** direct test call sites for `MrLeaf::parse_script`, all inside `src/descriptor/mr.rs`:

| Test function (`src/descriptor/mr.rs`) | Call site lines | Script source | Leaf version / template | Script byte assertions |
|---|---|---|---|---|
| `leaf_scripts` (L1175–1224) | L1186, L1187 | `leaf.encode()` (L1181) | `0xc2` `pk_mr(shrincs)` | `len == 51`, `bytes[..2] == [49, 0x01]` |
| `leaf_scripts` | L1198 | `leaf.encode()` (L1193) | `0xc2` `pk_mr(hybrid)` | `len == 118`, `bytes[..3] == [0x4c, 115, 0x03]` |
| `leaf_scripts` | L1207, L1209 | `leaf.encode()` (L1204) | **`0xc4` `pk_mr(p521)`** | **`len == 68` only; zero bytes asserted** |
| `leaf_scripts` | L1223 | `leaf.encode()` (L1221) | `0xc2` `multi_mr(2, ...)` | `len == script_size()` only; zero bytes asserted |
| `secp256k1_hybrid_keys` (L1417–1531) | L1447, L1448 | `leaf.encode()` (L1442) | `0xc2` `pk_mr(hybrid+secp)` | `len == 150`, `bytes[..3] == [0x4c, 147, 0x07]` |
| `secp256k1_hybrid_keys` | L1474, L1475 | `leaf.encode()` (L1470) | **`0xc4` `pk_mr(p521+secp)`** | **`len == 101`, `bytes[..2] == [0x4c, 98]`; opcode not asserted** |
| `secp256k1_hybrid_keys` | L1510 | `leaf.encode()` (L1508) | `0xc2` `multi_mr(2, ...)` | `len == script_size()` only; zero bytes asserted |
| `secp256k1_hybrid_keys` | L1527 | `leaf.encode()` (L1525) | **`0xc4` `multi_mr(1, p521, p521+secp, p521+secp)`** | **`len == script_size()` only; zero bytes asserted** |
| `secp256k1_hybrid_descriptor_and_weights` (L1629–1689) | L1658 | `mr.leaves()` -> `leaf.encode()` (L951) | `0xc2` + **`0xc4` (`pk_mr`, `multi_mr`)** | `leaves[2].script.len() == multi_script` (L1682) only; zero bytes asserted |

In addition, two PSBT tests invoke `MrLeaf::parse_script` indirectly through `PsbtExt::finalize_mut` -> `construct_mr_witness` (`src/psbt/finalizer.rs:389`):
- `psbt_update_and_finalize` (`src/descriptor/mr.rs:1345–1415`)
- `secp256k1_hybrid_psbt_finalize` (`src/descriptor/mr.rs:1692–1780`)

In both tests, the PSBT leaf scripts are populated by `update_with_descriptor_unchecked` (`src/psbt/mod.rs:1250–1259`), which calls `mr.leaves()` -> `leaf.encode()`. Neither test feeds an externally constructed script, and `bitcoind-tests/tests/test_desc.rs:243` panics on `Descriptor::Mr` (`unreachable!("the tests have no Mr descriptors")`). No test in `src/descriptor/mr.rs` asserts any hardcoded `TapLeafHash` or `TapNodeHash` Merkle root either (only address prefix `tb1z`/`bc1z` at L1285/L1290 and self-consistency between `leaves()` and `verify_p2mr_commitment()`).

### 2. Missing positive wire-format oracle and symmetric encoder/parser blindness

Because every `0xc4` test in `rust-miniscript-dev` only feeds `MrLeaf::encode()` into `MrLeaf::parse_script()` and never pins the positive wire bytes or leaf hashes against an external consensus oracle:
1. Even if negative parser tests are added for specific malformed opcodes (as proposed in `FND-031342`), a finite negative blacklist does not pin the positive consensus `0xc4` wire format. Any symmetric template error shared by `MrLeaf::encode` (`L600–614`) and `MrLeaf::parse_script`/`parse_tail` (`L660–712`) outside that blacklist — for example emitting and expecting `OP_NOP` (`0x61`) instead of `OP_CHECKSIG` (`0xac`) at `L605`/`L683`, or `OP_ADD` (`0x93`) instead of `OP_NUMEQUAL` (`0x9c`) at `L611`/`L707`, or altering the `0xc4` key wire layout or `TapLeafHash` calculation — preserves every 1-byte opcode length (`script_size()`, L569), every prefix slice assertion (`bytes[..2]` / `bytes[..3]`), every `parse_script(&leaf.encode(), ...)` round-trip, every commitment self-check, and both PSBT finalization tests while producing scripts that fail consensus execution under `SigVersion::P2MR_ECC`.
2. This blindness is not closed by downstream tests either for 66-byte `P521` or `0xc4` `multi_mr` leaves (Section 3).

### 3. Cross-check against `bitcoin-dev` (`PIN-R4-net-node`) and `bdk-dev` (`PIN-R4-net-wallet`)

- `shrincsnet/bitcoin-dev` (`d8b78453361927175ce9c3c4465bd9294659f26a`) ships `src/test/data/p2mr_script_vectors.json` (1,218 lines; 152 consensus-verified P2MR vectors, of which 50 use leaf version `0xc4` across lines `730–1153`: 49 with `"ecc": true` at 0-based JSON array indices `[91]–[139]` on `L730–1121`, plus 1 with `"ecc": false` and control byte `0xc5` at index `[143]` on `L1146–1153`).
- Running a clean-room Python model of `MrLeaf::parse_script`, `MrKey::from_bytes`, and `MrLeaf::encode` against all 50 `0xc4` entries in `p2mr_script_vectors.json` confirms that production code currently agrees with consensus on minimal-push templates:
  - 0-based indices `[91]–[93]` (`L730–753`, `P-521`, 68-byte `PUSH(66) OP_CHECKSIG`): parse as `pk_mr(p521(...))` and re-encode byte-for-byte identically to the node's witness script; witness stack carries 1 non-empty signature matching `k = 1`.
  - 0-based indices `[104]–[106]` (`L834–857`, `P-521+secp256k1`, 101-byte `OP_PUSHDATA1 98 <key> OP_CHECKSIG`): parse as `pk_mr(p521(..., ...))` and re-encode identically.
  - 0-based indices `[124]–[125]` (`L994–1009`, `P-521+secp256k1, 2 of 3`, 272-byte `OP_PUSHDATA1 98 <P1||X1> OP_CHECKSIG OP_PUSHDATA1 98 <P2||X2> OP_CHECKSIGADD PUSH(66) <P2> OP_CHECKSIGADD OP_2 OP_NUMEQUAL`): parse as `multi_mr(2, p521(P1,X1), p521(P2,X2), p521(P2))` (keys 2 and 3 share the same P-521 x-coordinate `P2`, which `MrLeaf::multi` treats as distinct `MrKey` values per `mr.rs:1530`) and re-encode identically; witness stack carries 3 elements with 2 non-empty signatures matching `k = 2`.
  - Non-template `0xc4` scripts in `p2mr_script_vectors.json` (such as 0-based index `[94]` `L754–761` `PUSH(66) OP_CHECKSIGVERIFY PUSH(66) OP_CHECKSIG`, `[122]`/`[130]` `L978–985`/`L1042–1049` `OP_NOT`, unknown key sizes `[127]`/`[128]`/`[132]`/`[133]` `L1018–1033`/`L1058–1073`, or invalid secp256k1 key `[123]` `L986–993`) return `None` as documented.
- Downstream `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `tests/p2mr_vectors.rs:118–160`) does feed node-generated scripts from `tests/data/p2mr_hybrid_secp256k1_vectors.json` into `MrLeaf::parse_script` (`L138`), but all four `0xc4` rows in that file are single-key 98-byte `P521Secp256k1` `pk_mr` leaves (`0` 66-byte `P521` leaves, `0` `multi_mr` leaves). Even the `#[ignore]` regtest harness `tests/p2mr_regtest.rs` builds only single-key `pk_mr` leaves via `MrLeaf::encode`. Neither `rust-miniscript-dev` nor `bdk-dev` ingests `p2mr_script_vectors.json`, so 66-byte `pk_mr(p521)` and all `0xc4` `multi_mr` scripts have zero independent consensus-vector test coverage in either crate's default test suite.

### 4. Relation to prior work

- `FND-004834`, `FND-031342`, `FND-091555`, `FND-091565`, and `FND-092048` document missing **negative** parser tests in `MrLeaf::parse_script` / `parse_tail` (mutating only the parser so it accepts malformed scripts). Even after adding `FND-031342`'s negative opcode-rejection tests, `rust-miniscript-dev` still lacks a positive external wire-script / consensus-vector oracle (`p2mr_script_vectors.json`) and zero `0xc4` opcode/leaf-hash byte assertions on `MrLeaf::encode` + `MrLeaf::parse_script`.
- `FND-001371` and `FND-091561` report that CI skips `bitcoind-tests` and that `bitcoind-tests/tests/test_desc.rs:243` panics on `Descriptor::Mr`. They concern the live-node descriptor harness rather than `mr.rs` unit-level differential testing of `MrLeaf::parse_script` on independent `0xc4` scripts.
- `GRV-112692` verified internal round-trip consistency between `MrLeaf::encode` and `MrLeaf::parse_script` across 2,428 modeled scripts; this finding extends `GRV-112692` by showing that the crate's test suite relies solely on that internal round-trip without external consensus `0xc4` vectors, and checks template parity externally against `bitcoin-dev`'s 50 `0xc4` vectors.
- `FND-091564` reports a parallel missing external-vector gap on a separate repository (`SatoshiPortal/bdk-hashcover`, `PIN-EXT-ext-bdk-hashcover-miniscript`).
