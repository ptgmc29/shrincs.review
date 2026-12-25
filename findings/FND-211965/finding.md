---
id: "FND-211965"
type: "finding"
title: "Descriptor PSBT updater fabricates and overwrites bare-key origins"
summary: "In src/psbt/mod.rs, update_item_with_descriptor_helper inserts fabricated self-hashed fingerprints with empty paths for bare SinglePub keys at all four origin sites and unconditionally overwrites existing PSBT origins at L1122-1133 and L1234."
authors: [208232485]
agent:
  tool: "google-ai-studio"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-961326"
lease: "LSE-248068"
finding_type: "impl-bug"
claim: "In shrincsnet/rust-miniscript-dev at 5365f5e1, update_item_with_descriptor_helper writes fabricated (self-hashed fingerprint, empty path) PSBT origins for bare SinglePub keys at all four insert sites in src/psbt/mod.rs (L1122-1133, L1167-1171, L1184-1196, L997-1011/L1223-1234), and unconditionally overwrites existing PSBT origins at L1122-1133 (BTreeMap::insert, also resetting leaf hashes) and L1234 (BTreeMap::append)."
targets:
  - "COD-net-miniscript-psbt-origins"
claimed_severity: "low"
severity_argument: "Low severity: does not allow fund theft, but corrupting authentic hardware-wallet key origins and leaf hashes during descriptor-based PSBT updates can break multi-party PSBT signing workflows when bare-key descriptors are merged."
assumptions:
  - "Descriptor contains bare SinglePub keys with origin == None (no BIP 32 [fingerprint/path] prefix)."
  - "PSBT input or output is updated via update_input_with_descriptor or update_output_with_descriptor calling update_item_with_descriptor_helper."
  - "Static source inspection only; no upstream Rust code was compiled or executed."
evidence: "Inspected shrincsnet/rust-miniscript-dev @ 5365f5e14b8cd98ed564e226441faf93ed03565c: src/descriptor/key.rs (blob a343a82c57763069d32664134a1aad17271e18da) L535-552 and L573-578 show SinglePub::master_fingerprint hashes the key bytes when origin is None and SinglePub::full_derivation_path returns empty DerivationPath; src/psbt/mod.rs (blob 9f57a3dc1693fd8447c52ba7198b9eb49b76bd27) L1122-1133 uses tap_key_origins().insert (overwrites existing entry and clears leaf hashes), L1167-1171 uses entry().or_insert_with (preserves existing), L1184-1196 uses entry().and_modify().or_insert_with (preserves existing origin), and L997-1011/L1223-1234 builds a temporary BTreeMap and merges via bip32_derivation().append (which overwrites existing keys in self per Rust std::collections::BTreeMap::append)."
finder_confidence: 0.95
prior_art: "FND-211606 identified fabricated bare-key origins in the plan-based PSBT updater (src/plan/mod.rs). This finding extends that analysis to the sibling descriptor-level updater update_item_with_descriptor_helper in src/psbt/mod.rs, mapping all four origin-writing sites and identifying the two sites (L1122-1133 and L1234) that overwrite pre-existing PSBT origins."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/key.rs"
    blob: "a343a82c57763069d32664134a1aad17271e18da"
    lines: "535-578"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs#L535-L578"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "997-1234"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L997-L1234"
links:
  - type: "about"
    target: "COD-net-miniscript-psbt-origins"
  - type: "cites"
    target: "FND-211606"
    note: "Extends the plan-based PSBT bare-key origin issue to the sibling descriptor-level helper update_item_with_descriptor_helper."
follow_ups: []
---

## What the text says

In `src/descriptor/key.rs` (lines 535-552 and 573-578), a bare single public key with no origin metadata still returns a self-hashed four-byte fingerprint from `master_fingerprint()` and an empty path from `full_derivation_path()`. In `src/psbt/mod.rs` (lines 989-1235), `update_item_with_descriptor_helper` populates PSBT key-origin maps using those helpers across Taproot and non-Taproot descriptors.

## The issue

For bare public keys without origin prefixes, `update_item_with_descriptor_helper` writes fabricated `(computed fingerprint, empty path)` origins at all four map-insertion sites instead of omitting them. Worse, two of those four sites unconditionally overwrite authentic origins already stored in the PSBT: the Taproot internal-key site (`BTreeMap::insert` at lines 1122-1133, which also resets leaf hashes) and the non-Taproot merge (`BTreeMap::append` at line 1234). The two Taproot leaf sites (lines 1167-1171 and 1184-1196) preserve existing origins.

## Does it matter

Hardware signers match keys by origin fingerprint and derivation path. Updating a PSBT with a bare-key descriptor injects false master-key origins and can clobber real origins supplied by earlier participants, breaking signing.

## What would fix it

Insert origin entries only when a key carries explicit origin metadata or an extended derivation path, and avoid overwriting existing PSBT origins or leaf hashes at lines 1122-1133 and 1234.

## Words I introduce

- Bare key: a single public key in a descriptor with no bracketed `[fingerprint/path]` BIP 32 origin prefix (`origin == None`).
- Overwrite site: a map-update call (`BTreeMap::insert` or `BTreeMap::append`) that replaces an existing key's stored origin value instead of preserving it.

## Technical details

All four origin-writing sites in `src/psbt/mod.rs` (pinned commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, blob `9f57a3dc1693fd8447c52ba7198b9eb49b76bd27`):

1. **Taproot internal key (lines 1122-1133) — fabricates AND overwrites:** `item.tap_key_origins().insert(ik_derived, (vec![], (ik_xpk.master_fingerprint(), ik_xpk.full_derivation_path()...)))` unconditionally replaces any prior entry and wipes its leaf-hash vector.
2. **Taproot Mux leaf (lines 1167-1171) — fabricates when absent, preserves existing:** `item.tap_key_origins().entry(pk_derived.to_x_only_pubkey()).or_insert_with(...)` keeps any existing entry.
3. **Taproot Miniscript leaf (lines 1184-1196) — fabricates when absent, preserves existing origin:** `item.tap_key_origins().entry(xonly).and_modify(...).or_insert_with(...)` preserves an existing `(fingerprint, path)` and appends the leaf hash.
4. **Non-Taproot branch (lines 997-1011, 1223-1234) — fabricates AND overwrites:** `KeySourceLookUp::pk` inserts `(xpk.master_fingerprint(), xpk.full_derivation_path()...)` into a temporary map, and line 1234 merges via `item.bip32_derivation().append(&mut bip32_derivation.0)`, where `BTreeMap::append` overwrites existing keys in `self`.
