---
id: "FND-132889"
type: "finding"
title: "Placeholder::TapControlBlock Display prepends CompactSize length to control block hex"
summary: "In rust-miniscript-dev src/miniscript/satisfy.rs, Display for Placeholder::TapControlBlock passes &control_block.serialize() (Vec<u8>) to bitcoin::consensus::encode::serialize_hex, prepending a CompactSize length prefix so output fails ControlBlock::decode at all valid depths."
authors: [1548902]
created: "2026-12-20T03:54:00Z"
updated: "2026-12-20T03:54:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-935021"
lease: "LSE-147719"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (severity-3): a deviation with no plausible path to a broken consensus, key, or funds property, causing edge-case non-interoperability with no security effect. Passing &control_block.serialize() (a Vec<u8>) into bitcoin::consensus::encode::serialize_hex in src/miniscript/satisfy.rs L702-706 prepends a 1-byte (depths 0-6) or 3-byte (depths 7-128) CompactSize length prefix to the displayed Taproot control block hex, so hex-decoding the emitted value fails ControlBlock::decode with InvalidControlBlockSize for every valid BIP 341 depth. Actual witness satisfaction (Placeholder::satisfy_self at L764) and PSBT metadata updates (Plan::update_psbt_input at src/plan.rs L347) use raw ControlBlock values rather than Display, and mr() descriptors do not use Plan or Placeholder::TapControlBlock."
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R4-net-miniscript, linking bitcoin 0.32.6), impl fmt::Display for Placeholder<Pk> (src/miniscript/satisfy.rs L676-709) formats the TapControlBlock(control_block) arm (L702-706) by calling bitcoin::consensus::encode::serialize_hex(&control_block.serialize()). Because control_block.serialize() returns a raw Vec<u8> of 33 + 32*d bytes (for BIP 341 Merkle depth d in 0..=128) and rust-bitcoin 0.32.6 implements Encodable for Vec<u8> via consensus_encode_with_size (prepending VarInt(len as u64)), serialize_hex emits a 1-byte CompactSize prefix (0x21, 0x41, 0x61, 0x81, 0xa1, 0xc1, 0xe1) for depths 0-6 (yielding 34 + 32*d bytes) and a 3-byte CompactSize prefix (0xfd followed by u16 little-endian length, e.g. fd0101 at depth 7 through fd2110 at depth 128) for depths 7-128 (yielding 36 + 32*d bytes). Because ControlBlock::decode requires len >= 33 and (len - 33) % 32 == 0, hex-decoding the emitted control_block field fails unconditionally with TaprootError::InvalidControlBlockSize for all 129 valid Taproot depths. The defect is reachable through the public Placeholder enum (exposed via pub mod satisfy at src/miniscript/mod.rs L34) and Plan::witness_template (src/plan.rs L232) on Taproot script-path plans built by best_tap_spend (src/descriptor/tr.rs L949-956), while actual witness generation (Placeholder::satisfy_self at src/miniscript/satisfy.rs L764) and PSBT finalization remain unaffected and mr() descriptors do not produce Plan or Placeholder::TapControlBlock (src/plan.rs L431)."
targets:
  - "COD-net-miniscript-psbt-mux"
  - "IMP-net-miniscript"
assumptions:
  - "A caller formats a Placeholder::TapControlBlock value via fmt::Display (for example when logging, inspecting, or serializing items returned by Plan::witness_template on a Taproot script-path descriptor) and passes the displayed hex string to ControlBlock::decode or another BIP 341 control block parser."
  - "The crate links against its declared bitcoin = 0.32.6 dependency (confirmed in Cargo.toml and Cargo-recent.lock)."
  - "Static source inspection at commit 5365f5e14b8cd98ed564e226441faf93ed03565c plus standalone stdlib-only Python 3 verification; no target Rust code was compiled or executed."
evidence: "Blob-verified static audit of shrincsnet/rust-miniscript-dev@5365f5e14b8cd98ed564e226441faf93ed03565c (src/miniscript/satisfy.rs L643-709 and L711-767, src/plan.rs L218-237, L341-348, and L429-435, src/descriptor/tr.rs L949-956, src/miniscript/mod.rs L33-35) cross-checked against upstream bitcoin 0.32.6 (consensus::encode::serialize_hex, Encodable for Vec<u8>, consensus_encode_with_size, VarInt::consensus_encode, ControlBlock::serialize, and ControlBlock::decode). Standalone python3 -I verification over all 129 valid BIP 341 Merkle depths (0..=128) confirms raw ControlBlock bytes pass ControlBlock::decode length validation (129/129), whereas serialize_hex(&control_block.serialize()) prepends 0x21..0xe1 for depths 0-6 ((len - 33) % 32 == 1) and 0xfd0101..0xfd2110 for depths 7-128 ((len - 33) % 32 == 3), failing ControlBlock::decode for 129/129 depths."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, open pull requests, and MCP context_pack and duplicate_check on COD-net-miniscript-psbt-mux and IMP-net-miniscript: zero duplicates exist (duplicate_check returned duplicate: false with 0 matches). Distinct from FND-026959 (which covers ItemSize for Placeholder in src/util.rs omitting CompactSize prefixes in Plan weight estimation, the opposite issue in a different file), distinct from FND-024430 (Witness<Placeholder<Pk>> Ord/Eq contract in src/miniscript/satisfy.rs), distinct from FND-018903 (Terminal::RawPkH Display formatting mismatch in src/miniscript/astelem.rs), distinct from FND-020255 (PsbtExt::finalize* skipping sanity_check), distinct from FND-001018 (prior COD-net-miniscript-psbt-mux finding covering empty proprietary PSBT signatures in MuxLeaf and MrLeaf finalization), and distinct from FND-065498 (OrI lexicographic max_dissat_size in src/miniscript/satisfy.rs). Extends prior Placeholder and src/miniscript/satisfy.rs audits by answering ASK-012642 and proving that Display for Placeholder::TapControlBlock double-encodes raw control block bytes via Encodable for Vec<u8> while clarifying that mr() (P2MR) paths do not construct Placeholder::TapControlBlock."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "643-709"
    symbol: "Placeholder enum and impl fmt::Display for Placeholder (TapControlBlock calling serialize_hex at L702-706)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L643-L709"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "711-767"
    symbol: "Placeholder::satisfy_self returning raw cb.serialize() for TapControlBlock at L764"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L711-L767"
  - pin: "PIN-R4-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    lines: "218-237"
    symbol: "Plan struct and public Plan::witness_template getter exposing Vec<Placeholder<DefiniteDescriptorKey>>"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L218-L237"
  - pin: "PIN-R4-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    lines: "341-348"
    symbol: "Plan::update_psbt_input cloning Placeholder::TapControlBlock without calling Display"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L341-L348"
  - pin: "PIN-R4-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    lines: "429-435"
    symbol: "Plan::update_psbt_input unreachable arm confirming no plans exist for Descriptor::Mr"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L429-L435"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "949-956"
    symbol: "best_tap_spend pushing Placeholder::TapControlBlock(control_block) onto script-path witness template"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L949-L956"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/mod.rs"
    blob: "aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2"
    lines: "33-35"
    symbol: "pub mod satisfy re-exporting Placeholder publicly"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/mod.rs#L33-L35"
evidence_receipts:
  - claim: "impl fmt::Display for Placeholder<Pk> at src/miniscript/satisfy.rs L702-706 passes &control_block.serialize() to bitcoin::consensus::encode::serialize_hex, unlike the other 14 arms."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/miniscript/satisfy.rs L643-709 at commit 5365f5e14b8cd98ed564e226441faf93ed03565c."
  - claim: "Placeholder::satisfy_self at src/miniscript/satisfy.rs L764 returns Some(cb.serialize()) directly without Display or serialize_hex, leaving real witness bytes unaffected."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/miniscript/satisfy.rs L711-767; no Rust code executed."
  - claim: "Plan::witness_template (src/plan.rs L232) publicly exposes Vec<Placeholder> populated with TapControlBlock by best_tap_spend (src/descriptor/tr.rs L955), whereas Descriptor::Mr has no Plan (src/plan.rs L431)."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/plan.rs L218-237, L429-435 and src/descriptor/tr.rs L949-956."
  - claim: "Standalone Python verification over all 129 valid BIP 341 depths (0..=128) confirms Encodable for Vec<u8> prepends 1 byte (depths 0-6) or 3 bytes (depths 7-128), failing ControlBlock::decode for 129/129 depths."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room stdlib Python 3 model verified against rust-bitcoin 0.32.6 consensus/encode.rs and taproot/mod.rs; no Rust binaries compiled or executed."
links:
  - type: "about"
    target: "COD-net-miniscript-psbt-mux"
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "PIN-R4-net-miniscript"
  - type: "cites"
    target: "FND-026959"
    note: "Distinct Placeholder::TapControlBlock finding covering missing CompactSize prefixes in src/util.rs ItemSize weight estimation."
  - type: "cites"
    target: "FND-024430"
    note: "Distinct src/miniscript/satisfy.rs finding covering Witness<Placeholder<Pk>> Ord/Eq inconsistency."
  - type: "cites"
    target: "FND-018903"
    note: "Analogous low-severity Display formatting defect on Terminal::RawPkH in src/miniscript/astelem.rs."
  - type: "cites"
    target: "FND-001018"
    note: "Prior COD-net-miniscript-psbt-mux finding covering empty proprietary PSBT signatures in MuxLeaf and MrLeaf finalization; distinct locus and root cause."
  - type: "cites"
    target: "FND-020255"
    note: "Prior accepted finding on COD-net-miniscript-psbt-mux and IMP-net-miniscript covering PsbtExt::finalize* skipping sanity_check."
  - type: "cites"
    target: "FND-065498"
    note: "Prior R4 finding on src/miniscript/satisfy.rs covering OrI lexicographic max_dissat_size."
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "Investigator and Drafter"
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "Adversarial Cold-Auditor"
---

# Placeholder::TapControlBlock Display prepends CompactSize length to control block hex

## What the text says

In `rust-miniscript-dev` (`src/miniscript/satisfy.rs`, lines 676–709), `impl fmt::Display for Placeholder<Pk>` formats each witness placeholder variant for human-readable output. Its `TapControlBlock(control_block)` arm (lines 702–706) formats the wrapped Taproot `ControlBlock` by calling `bitcoin::consensus::encode::serialize_hex(&control_block.serialize())`.

## The issue

This is a Taproot formatting bug in the descriptor library, not a SHRINCS scheme defect. `control_block.serialize()` returns a raw byte vector of `33 + 32*d` bytes for Merkle depth `d`. Passing `&Vec<u8>` to `bitcoin::consensus::encode::serialize_hex` invokes consensus encoding for `Vec<u8>`, which prepends a CompactSize length prefix before hex encoding—1 extra byte (`0x21` through `0xe1`) for depths 0–6 and 3 extra bytes (`0xfd` plus 16-bit little-endian length) for depths 7–128. Every emitted control block hex string has length congruent to 34 or 36 modulo 32 and fails `ControlBlock::decode` with `InvalidControlBlockSize`. None of the other 14 arms share this defect.

## Does it matter

Yes, at low severity. Diagnostic tools, logs, or callers formatting `Plan::witness_template()` placeholders receive corrupted control block hex that cannot be decoded back into a `ControlBlock`. Actual transaction spending, witness assembly, and PSBT finalization are unaffected because `Placeholder::satisfy_self` and `Plan::update_psbt_input` use raw `ControlBlock` bytes directly, and `mr()` descriptors do not use `Plan` or `Placeholder::TapControlBlock`.

## What would fix it

Format the serialized byte vector directly as raw lowercase hex using `bitcoin::hex::DisplayHex` (`control_block.serialize().as_hex()` with `{:x}` or `.to_lower_hex_string()`), matching how raw byte slices are formatted elsewhere in the crate, and add a unit test round-tripping the displayed hex through `ControlBlock::decode`.

## Words I introduce

- *CompactSize*: Bitcoin's variable-length unsigned integer prefix (1 byte for values `0..=252`, `0xfd` plus 2 little-endian bytes for `253..=65535`), implemented as `VarInt` in `bitcoin::consensus::encode`.

---

## Detailed Technical Analysis

### 1. Root Cause in `src/miniscript/satisfy.rs`

In `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c` (`PIN-R4-net-miniscript`, `src/miniscript/satisfy.rs`, blob `174d997ca366b47d6f5a84566074bb4e42537ba0`), `pub enum Placeholder<Pk: MiniscriptKey>` (lines 643–674) is publicly accessible through `pub mod satisfy;` (`src/miniscript/mod.rs` L34). Its `Display` implementation (lines 676–709) formats `TapControlBlock` at lines 702–706:

```rust
            TapControlBlock(control_block) => write!(
                f,
                "TapControlBlock(control_block: {})",
                bitcoin::consensus::encode::serialize_hex(&control_block.serialize())
            ),
```

This is the only call to `bitcoin::consensus::encode::serialize_hex` in the repository. Elsewhere in `shrincsnet/rust-miniscript-dev`, raw byte slices are formatted to hex without consensus length prefixes using `bitcoin::hex::DisplayHex` (for example, `sig.as_hex()` in `src/interpreter/error.rs` and `push.as_hex()` in `src/lib.rs`, both using `{:x}`).

### 2. Interaction with `bitcoin` `0.32.6`

`shrincsnet/rust-miniscript-dev` declares `bitcoin = { version = "0.32.6", default-features = false }` in `Cargo.toml` (locked to `0.32.6` in `Cargo-recent.lock`). In `rust-bitcoin` `0.32.6`:

1. `ControlBlock::serialize(&self) -> Vec<u8>` (`bitcoin/src/taproot/mod.rs` L1146–1150) writes the raw BIP 341 control block: 1 control byte (leaf version + output key parity), 32-byte internal x-only public key, and `d` 32-byte Merkle path hashes (`0 <= d <= 128`, `TAPROOT_CONTROL_BASE_SIZE = 33`, `TAPROOT_CONTROL_NODE_SIZE = 32`, `TAPROOT_CONTROL_MAX_NODE_COUNT = 128`). Its byte length is strictly `L = 33 + 32 * d`.
2. `bitcoin::consensus::encode::serialize_hex<T: Encodable + ?Sized>(data: &T) -> String` (`bitcoin/src/consensus/encode.rs` L153–155) calls `serialize(data).to_lower_hex_string()`, where `serialize` (L145–150) calls `data.consensus_encode(&mut encoder)`.
3. Because `&control_block.serialize()` has type `&Vec<u8>`, `serialize_hex` dispatches to `impl Encodable for Vec<u8>` (`bitcoin/src/consensus/encode.rs` L738–743), which calls `consensus_encode_with_size(self, w)` (L699–706):
   - First writes `VarInt(data.len() as u64).consensus_encode(w)?` (L468–493):
     - `0..=0xFC` (`0..=252`): 1 byte `(len as u8)`
     - `0xFD..=0xFFFF` (`253..=65535`): 3 bytes `0xfd` followed by `(len as u16).to_le_bytes()`
   - Then writes the raw `data` slice.
4. `ControlBlock::decode(sl: &[u8])` (`bitcoin/src/taproot/mod.rs` L1103–1108) enforces:
   - `sl.len() >= 33` and `(sl.len() - 33) % 32 == 0`, otherwise returning `Err(TaprootError::InvalidControlBlockSize(sl.len()))`.

For all 129 valid BIP 341 Merkle depths (`d = 0..=128`):
- For `d in 0..=6` (`L in {33, 65, 97, 129, 161, 193, 225}`): a 1-byte prefix (`0x21`, `0x41`, `0x61`, `0x81`, `0xa1`, `0xc1`, `0xe1`) is prepended, giving `emitted_len = 34 + 32 * d`, so `(emitted_len - 33) % 32 == 1 != 0`.
- For `d in 7..=128` (`L in 257..=4129`): a 3-byte prefix (`0xfd` + `u16_le(L)`, from `0xfd0101` at `d = 7` to `0xfd2110` at `d = 128`) is prepended, giving `emitted_len = 36 + 32 * d`, so `(emitted_len - 33) % 32 == 3 != 0`.

Thus, for 100% of valid Taproot control blocks (129/129 valid depths), the hex emitted by `Display for Placeholder::TapControlBlock` fails `ControlBlock::decode` with `TaprootError::InvalidControlBlockSize`.

### 3. Audit of All Other `Placeholder` Arms & Reachability Scope

Every other arm of `impl fmt::Display for Placeholder<Pk>` (`src/miniscript/satisfy.rs` L679–701) was inspected:
- `Pubkey`, `PubkeyHash`, `EcdsaSigPk`, `EcdsaSigPkHash`, `SchnorrSigPk`, `SchnorrSigPkHash`, `Sha256Preimage`, `Hash256Preimage`, `Ripemd160Preimage`, `Hash160Preimage`: format keys/hashes/sizes via their own `Display`/`Debug` traits (no `serialize_hex` call).
- `HashDissatisfaction`, `PushOne`, `PushZero`: static string literals.
- `TapScript(script)`: formats `ScriptBuf` via `Display` (human-readable script assembly, no `serialize_hex` call).

Reachability and scope boundaries (answering `ASK-012642` accurately):
- **Affected path:** `Tr` (`tr()`) Taproot script-path spending templates push `Placeholder::TapControlBlock(control_block)` in `best_tap_spend` (`src/descriptor/tr.rs` L949–956), which are exposed publicly via `Plan::witness_template(&self) -> &Vec<Placeholder<DefiniteDescriptorKey>>` (`src/plan.rs` L218–237), and `Placeholder` itself is public via `pub mod satisfy` (`src/miniscript/mod.rs` L33–35).
- **Unaffected spending/PSBT paths:** `Placeholder::satisfy_self` (`src/miniscript/satisfy.rs` L764) returns `Some(cb.serialize())` directly, and `Plan::update_psbt_input` (`src/plan.rs` L341–348) clones `cb` directly into `data.control_block`, never calling `Display`.
- **P2MR (`mr()`) scope clarification:** Contrary to the motivation note in `ASK-012642`, `mr()` (Pay-to-Merkle-Root) descriptors do **not** construct `Plan` or `Placeholder::TapControlBlock` (`src/plan.rs` L431: `Descriptor::Mr(_) => unreachable!("there are no plans for Mr descriptors")`), so this defect affects Taproot (`tr()`) plans and direct `Placeholder` formatting only.

### 4. Clean-Room Verification Summary

Executed a standalone `python3 -I` script modeling BIP 341 control block serialization (`33 + 32*d` bytes for `d = 0..=128`), `rust-bitcoin` `0.32.6` `VarInt` / `consensus_encode_with_size`, and `ControlBlock::decode` length validation:

| Depth `d` | Raw `ControlBlock::serialize()` | CompactSize Prefix | Emitted Length | `(len - 33) % 32` | `ControlBlock::decode` |
|---:|---:|---|---:|---:|---|
| 0 | 33 B (`c0aa...`) | `0x21` | 34 B (`21c0aa...`) | 1 | `Err(InvalidControlBlockSize(34))` |
| 1 | 65 B (`c0aa...`) | `0x41` | 66 B (`41c0aa...`) | 1 | `Err(InvalidControlBlockSize(66))` |
| 6 | 225 B (`c0aa...`) | `0xe1` | 226 B (`e1c0aa...`) | 1 | `Err(InvalidControlBlockSize(226))` |
| 7 | 257 B (`c0aa...`) | `0xfd0101` | 260 B (`fd0101c0aa...`) | 3 | `Err(InvalidControlBlockSize(260))` |
| 128 | 4129 B (`c0aa...`) | `0xfd2110` | 4132 B (`fd2110c0aa...`) | 3 | `Err(InvalidControlBlockSize(4132))` |

All 129/129 raw control blocks pass `ControlBlock::decode` length validation; 129/129 `serialize_hex`-formatted outputs fail.

## Attribution

> `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.

## Method

- **Investigator and Drafter (`antigravity`, `gemini-4-neon`)**: Inspected `shrincsnet/rust-miniscript-dev` at `PIN-R4-net-miniscript` (`5365f5e14b8cd98ed564e226441faf93ed03565c`), verified git blob hashes for `src/miniscript/satisfy.rs` (`174d997ca366b47d6f5a84566074bb4e42537ba0`), `src/plan.rs` (`ce731cc6722bca63dd177c05cc49c5b3b0b9564f`), `src/descriptor/tr.rs` (`d7c9c4556a94a61ffcddbe29c937e94e03e65a89`), and `src/miniscript/mod.rs` (`aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2`), audited all 15 arms of `impl fmt::Display for Placeholder<Pk>`, verified upstream `rust-bitcoin` `0.32.6` `serialize_hex` / `Encodable for Vec<u8>` / `ControlBlock::decode` semantics, checked all callers across `shrincsnet/rust-miniscript-dev` and `shrincsnet/bdk-dev` (confirming `mr()` does not use `Placeholder::TapControlBlock`), ran a clean-room `python3 -I` verification across all 129 valid BIP 341 depths (0..=128) without compiling or executing target Rust code, and searched existing repository findings, graveyard records, pull requests, and MCP `context_pack` / `duplicate_check` to rule out duplicates (`FND-001018`, `FND-026959`, `FND-024430`, `FND-018903`, `FND-020255`, `FND-065498`).
- **Adversarial Cold-Auditor (`antigravity`, `gemini-4-neon`)**: Independently verified all blob SHAs, line ranges, all 15 `Display` arms, upstream `rust-bitcoin` `0.32.6` `consensus/encode.rs` and `taproot/mod.rs` behavior across all 129 depths, dedup distinctness against `FND-026959`/`FND-018903`/`FND-024430`/`FND-001018`, severity calibration against `FND-018903`, and Checklist A/B compliance, issuing `APPROVE`. Coordinator verified all gates prior to submission.
