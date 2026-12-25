---
id: "FND-210736"
type: "finding"
title: "No test in rust-miniscript-dev or bdk-dev covers a P2MR PSBT input with BIP 371 Taproot fields"
summary: "Neither rust-miniscript-dev nor bdk-dev has a test constructing a P2MR PSBT input carrying BIP 371 tap_scripts or tap_internal_key fields. Static tracing shows both finalizers and the interpreter check ignore and clear them, leaving this mixed-field behavior untested."
authors: [200764]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-961007"
lease: "LSE-246626"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete test-coverage gap across both deployed Rust crates with no current runtime rejection or misinterpretation defect. Static inspection confirms both finalizers and the interpreter check ignore and clear stray tap_scripts and tap_internal_key fields on P2MR inputs, but no test in either suite exercises that mixed-field case."
targets:
  - "IMP-net-miniscript"
  - "IMP-net-wallet"
claim: "Across the pinned shrincsnet/rust-miniscript-dev (5365f5e1, 73 .rs files) and shrincsnet/bdk-dev (88a2202a, 65 .rs files) trees, no test constructs a P2MR PSBT input that also carries BIP 371 tap_scripts (PSBT_IN_TAP_LEAF_SCRIPT) or tap_internal_key (PSBT_IN_TAP_INTERNAL_KEY). In rust-miniscript-dev, src/psbt/mod.rs (6 tests, L1471-1749) and src/psbt/finalizer.rs (2 tests, L607-644) contain zero P2MR tests; bitcoind-tests/tests/test_desc.rs L243 marks Descriptor::Mr unreachable!; tests/bip-174.rs tests only the BIP 174 P2WSH vector; and the only two P2MR PSBT finalization tests, in src/descriptor/mr.rs (psbt_update_and_finalize L1345-1415 and secp256k1_hybrid_psbt_finalize L1692-1780), leave all BIP 371 Taproot fields unset. In bdk-dev, tests/p2mr.rs (11 tests) only asserts tap_scripts.is_empty() at L156 and never populates tap_scripts or tap_internal_key, while tests/p2mr_regtest.rs (1 ignored test) and tests/p2mr_vectors.rs (1 test) contain zero references to those fields. Static tracing confirms that rust-miniscript-dev finalize_input_helper, construct_mr_witness, interpreter_inp_check, mr_spend_commitment_check, finalize_input, sanity_check, and PsbtExt::extract, as well as bdk-dev Wallet::try_finalize_psbt_with, p2mr::sign_p521, p2mr::sign_pqc, p2mr::verify_finalized_psbt_input, and shrincs::signer::input_mux_leaves all ignore stray tap_scripts and tap_internal_key entries on valid P2MR inputs and strip them on finalization; however, any future regression that dispatches on Taproot fields before is_p2mr or rejects unexpected BIP 371 entries would pass every pinned test."
assumptions:
  - "Scope is the pinned commits PIN-R4-net-miniscript (shrincsnet/rust-miniscript-dev 5365f5e14b8cd98ed564e226441faf93ed03565c) and PIN-R4-net-wallet (shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab); commits outside these SHAs are out of scope."
  - "Static source reading and whole-tree Python/ripgrep census only; cargo/rustc was not executed against the crates."
  - "External upstream crates such as rust-bitcoin's Psbt::sign are not mounted in the pinned workspace and their behavior on mixed-field P2MR inputs is not verified here."
evidence: "Independent whole-tree census across all 73 .rs files in shrincsnet/rust-miniscript-dev (5365f5e1) and all 65 .rs files in shrincsnet/bdk-dev (88a2202a), plus git hash-object verification of every cited file against PIN-R4-net-miniscript and PIN-R4-net-wallet. Inspected src/psbt/mod.rs, src/psbt/finalizer.rs, src/descriptor/mr.rs, src/descriptor/mod.rs, bitcoind-tests/tests/test_desc.rs, and tests/bip-174.rs in rust-miniscript-dev, and src/wallet/mod.rs, src/p2mr/mod.rs, src/descriptor/mod.rs, src/psbt/mod.rs, src/shrincs/signer.rs, src/shrincs/sighash.rs, tests/p2mr.rs, tests/p2mr_regtest.rs, tests/p2mr_vectors.rs, and tests/psbt.rs in bdk-dev. Confirmed zero tests across both repositories populate tap_scripts or tap_internal_key on a P2MR PSBT input, and statically traced every P2MR update, signing, finalization, extraction, and verification branch."
evidence_receipts:
  - claim: "rust-miniscript-dev src/psbt/mod.rs (6 tests) and src/psbt/finalizer.rs (2 tests) contain zero P2MR tests; bitcoind-tests/tests/test_desc.rs L243 marks Descriptor::Mr unreachable."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading and whole-tree regex census across all 73 .rs files; no Rust compilation."
  - claim: "The only two P2MR PSBT finalization tests in rust-miniscript-dev (mr.rs L1345-1415 and L1692-1780) leave tap_scripts and tap_internal_key unset."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Direct inspection of both test bodies at blob 0c4f5d64."
  - claim: "rust-miniscript-dev finalize_input_helper checks is_p2mr before is_p2tr, construct_mr_witness reads only proprietary p2mr entries, interpreter_inp_check/mr_spend_commitment_check ignores BIP 371 fields, and finalize_input strips them."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static control-flow trace only; no execution."
  - claim: "bdk-dev tests/p2mr.rs asserts tap_scripts.is_empty() at L156 and none of tests/p2mr.rs, tests/p2mr_regtest.rs, or tests/p2mr_vectors.rs populate tap_scripts or tap_internal_key on a P2MR input."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Whole-tree census across all 65 .rs files; no Rust compilation."
  - claim: "bdk-dev Wallet::try_finalize_psbt_with satisfies Mr descriptors from proprietary p2mr signatures only and clears BIP 371 fields via ..Default::default(); p2mr signers/verifiers and input_mux_leaves ignore Taproot fields on valid P2MR inputs."
    pin_index: 7
    method: "source"
    result: "supports"
    limitations: "Static control-flow trace only; no execution."
finder_confidence: 0.95
prior_art: "GRV-135988 (parent record, source of follow-up LEAD-auto-GRV-135988-2) established that rust-miniscript-dev and bdk-dev store P2MR leaves and signatures in proprietary p2mr fields rather than BIP 371 Taproot fields and do not require tap_internal_key. GRV-018751 statically verified that rust-miniscript-dev ignores stale tap_internal_key/tap_merkle_root on P2MR inputs, without auditing test coverage, tap_scripts, or bdk-dev. GRV-112499 and GRV-107558 established how update_input_with_descriptor populates P2MR leaf scripts without writing tap_internal_key or BIP 32 origins. FND-020255 is the prior-break anchor on rust-miniscript-dev PSBT finalization (skipping sanity_check for ECDSA sighash). FND-172072 is a distinct informational vector-gap on rust-miniscript-dev covering Psbt::deserialize of unknown tap_scripts leaf versions (non-0xc0/0xc2) in construct_tap_witness and unrecognized proprietary records. FND-010600 is a distinct informational vector-gap on bdk-dev covering the is_p2tr gate in p2tr_output_key for non-Taproot prevouts reaching 0xc2 mux signing/verification. FND-205290 covers bitcoind-tests lacking mr() parsing/spending and unit tests lacking node script/leaf-hash vectors. FND-044167 and FND-045924 cover sign_psbt_input and sign_mux_schnorr validating prevouts/sighash for 0xc2 tap_scripts leaves not belonging to the signer. This finding answers LEAD-auto-GRV-135988-2 by completing the mixed-field P2MR test census and control-flow audit across both crates."
follow_ups: []
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1471-1749"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "372-605"
  - pin: "PIN-R4-net-miniscript"
    path: "bitcoind-tests/tests/test_desc.rs"
    blob: "26b7cddebacd5f7949214baeada0baeba174959f"
    lines: "235-250"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1344-1415"
  - pin: "PIN-R4-net-wallet"
    path: "tests/p2mr.rs"
    blob: "20a45da687b8c78f278cbf6606bbb69c8d7f517b"
    lines: "142-198"
  - pin: "PIN-R4-net-wallet"
    path: "tests/p2mr_regtest.rs"
    blob: "7468687ee416dae94a2fc656b3147955fb796af4"
    lines: "120-160"
  - pin: "PIN-R4-net-wallet"
    path: "tests/p2mr_vectors.rs"
    blob: "56decfc13a80948afb3e2e1c296dad4d4510f785"
    lines: "249-284"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1687-1785"
  - pin: "PIN-R4-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "202-235"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "29-63"
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "GRV-135988"
    note: "Parent record that established proprietary p2mr PSBT fields and raised follow-up LEAD-auto-GRV-135988-2; this finding audits mixed-field P2MR test coverage and control flow."
  - type: "cites"
    target: "GRV-018751"
    note: "Verified statically that rust-miniscript-dev ignores stale tap_internal_key/tap_merkle_root on P2MR inputs; this finding audits test coverage across both crates including tap_scripts."
  - type: "cites"
    target: "FND-020255"
    note: "Prior-break anchor on rust-miniscript-dev PSBT finalization; this finding examines the P2MR finalization and test-coverage surface instead."
  - type: "cites"
    target: "GRV-112499"
    note: "Established that update_input_with_descriptor writes proprietary P2MR leaf records and no tap_internal_key; this finding checks mixed-field inputs constructed externally."
  - type: "cites"
    target: "GRV-107558"
    note: "Established that P2MR descriptors have no BIP 32 origins and populate proprietary leaf scripts; this finding checks finalization when Taproot PSBT fields are also present."
  - type: "cites"
    target: "FND-172072"
    note: "Distinct rust-miniscript-dev vector-gap covering Psbt::deserialize of unknown tap_scripts leaf versions in construct_tap_witness; this finding covers mixed-field P2MR inputs carrying tap_scripts or tap_internal_key across both crates."
  - type: "cites"
    target: "FND-010600"
    note: "Distinct bdk-dev vector-gap covering p2tr_output_key refusing non-Taproot prevouts for 0xc2 mux signing/verification; this finding covers P2MR PSBT finalization with stray BIP 371 Taproot fields across both crates."
  - type: "cites"
    target: "FND-205290"
    note: "Distinct rust-miniscript-dev vector-gap covering bitcoind-tests lacking mr() descriptors and unit tests lacking node script/leaf-hash vectors; this finding covers mixed-field P2MR PSBT inputs."
---

## What the text says

In rust-miniscript-dev and bdk-dev, P2MR PSBT inputs store leaf scripts and signatures in proprietary fields under prefix p2mr rather than Taproot PSBT fields. The rust-miniscript-dev finalizer dispatches P2MR inputs on witness version two with a 32-byte program (`src/psbt/finalizer.rs`, lines 538-544), reads only proprietary p2mr entries, and verifies the commitment. The bdk-dev finalizer satisfies its descriptor from proprietary p2mr signatures (`src/wallet/mod.rs`, lines 1730-1763) and clears non-final input fields.

## The issue

This finding is about the rust-miniscript-dev and bdk-dev test suites, not SHRINCS itself. Across all Rust files in both crates, no test builds a P2MR PSBT input carrying Taproot leaf-script or internal-key fields. Static tracing shows both finalizers and the interpreter check currently ignore and clear those stray Taproot fields rather than misinterpreting or rejecting the input, but no test exercises that behavior.

## Does it matter

An external wallet or hardware signer may attach Taproot metadata to a P2MR PSBT input during multi-party signing. Although current code handles mixed-field inputs safely, a future change checking Taproot fields before the witness version or rejecting unexpected Taproot entries would break interoperability while every existing test still passes.

## What would fix it

Add tests in rust-miniscript-dev and bdk-dev that set Taproot leaf-script and internal-key fields on a signed P2MR PSBT input, run finalization, extraction, and verification, and assert the witness succeeds while stray Taproot fields are cleared.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Direct Answer to `LEAD-auto-GRV-135988-2`

1. **Do the pinned tests construct a P2MR PSBT input carrying BIP 371 `tap_scripts` (`PSBT_IN_TAP_LEAF_SCRIPT`) or `tap_internal_key` (`PSBT_IN_TAP_INTERNAL_KEY`)?**
   **No.** Across all 73 `.rs` files in `shrincsnet/rust-miniscript-dev` (`5365f5e14b8cd98ed564e226441faf93ed03565c`) and all 65 `.rs` files in `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`), **zero tests** populate `tap_scripts` or `tap_internal_key` on a P2MR PSBT input.
2. **Do the deployed finalizers and interpreter check ignore those fields rather than misinterpreting or rejecting the input?**
   **Yes (by static control-flow inspection).** Both crates dispatch P2MR by witness v2 `script_pubkey` / `Descriptor::Mr`, read only proprietary `p2mr` entries to build and verify the witness, and clear all BIP 371 Taproot fields upon finalization.

### 2. Whole-Tree Test Census

#### `shrincsnet/rust-miniscript-dev` (`5365f5e14b8cd98ed564e226441faf93ed03565c`, 73 `.rs` files)

| File | Blob | Tests | P2MR coverage | BIP 371 fields on P2MR input |
|---|---|---|---|---|
| `src/psbt/mod.rs` | `9f57a3dc` | 6 (`L1473`, `L1482`, `L1511`, `L1583`, `L1652`, `L1714`) | None (`tr`, `wsh`, `sh`, BIP 174 only) | None |
| `src/psbt/finalizer.rs` | `09a92efd` | 2 (`L616` `tests_from_bip174`, `L627` `finalize_skips_already_finalized_input`) | None | None |
| `bitcoind-tests/tests/test_desc.rs` | `26b7cdde` | 1 (`L415` `test_satisfy`) | Explicitly absent (`L243`: `Descriptor::Mr(_mr) => unreachable!("the tests have no Mr descriptors")`) | None |
| `tests/bip-174.rs` (unmanifested) | `a8b7e22f` | Integration binary (BIP 174 P2WSH vector) | None | None |
| `src/descriptor/mr.rs` | `0c4f5d64` | 8 (`L1176`, `L1227`, `L1249`, `L1345`, `L1418`, `L1534`, `L1629`, `L1692`); 2 PSBT tests (`L1345` `psbt_update_and_finalize`, `L1692` `secp256k1_hybrid_psbt_finalize`) | Builds `mr()` PSBTs via `update_with_descriptor_unchecked`, inserts proprietary `p2mr` signatures, calls `finalize_mut(&secp)` | None; zero occurrences of `tap_scripts`, `tap_internal_key`, `tap_key_sig`, `tap_script_sigs`, `tap_merkle_root`, or `tap_key_origins` in `mr.rs` |

Across the entire `rust-miniscript-dev` tree, `tap_scripts`/`tap_internal_key` appear only in `src/psbt/mod.rs`, `src/psbt/finalizer.rs`, `src/plan.rs`, `src/descriptor/mux.rs`, and `bitcoind-tests/tests/test_desc.rs` — none of which test `Descriptor::Mr` or P2MR PSBT inputs.

#### `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`, 65 `.rs` files)

| File | Blob | Tests | P2MR coverage | BIP 371 fields on P2MR input |
|---|---|---|---|---|
| `tests/p2mr.rs` | `20a45da6` | 11 (`L68`, `L143`, `L203`, `L225`, `L279`, `L327`, `L482`, `L538`, `L622`, `L729`, `L861`) | End-to-end `Wallet::build_tx`, `p2mr::sign_p521`, `p2mr::sign_pqc`, `Wallet::finalize_psbt`, `p2mr::verify_finalized_psbt_input` | `L156` only asserts `assert!(psbt.inputs[0].tap_scripts.is_empty());`; never sets `tap_scripts` or `tap_internal_key` |
| `tests/p2mr_regtest.rs` | `7468687e` | 1 `#[ignore]` (`L205` `secp256k1_hybrid_spends_and_the_tripwire`, helper `spend` at `L120-159`) | Regtest `build_tx` / `sign_pqc` / `sign_p521` / `finalize_psbt` / `extract_tx` | Zero references to `tap_scripts` or `tap_internal_key` |
| `tests/p2mr_vectors.rs` | `56decfc1` | 1 (`L119` `hybrid_secp256k1_vectors_of_the_node`) | `L250-283` constructs `Psbt`, sets `witness_utxo` and proprietary `p2mr` leaf script, runs `sign_pqc`/`sign_p521` (does not call `finalize_psbt`) | Zero references to `tap_scripts` or `tap_internal_key` |
| `tests/create_psbt.rs`, `tests/shrincs.rs`, `tests/wallet.rs`, `tests/psbt.rs` | — | Non-P2MR PSBT/Taproot/0xc2-mux tests | None | Only P2TR/legacy/SegWit v0 inputs |

### 3. Static Control-Flow Audit of Mixed-Field P2MR PSBT Inputs

Suppose an external wallet or hardware signer populates BIP 371 `tap_scripts` (e.g. a `0xc0` or `0xc2` entry) and/or `tap_internal_key` on an otherwise valid signed P2MR PSBT input (whose spent `witness_utxo` / `non_witness_utxo` is `OP_2 <32-byte Merkle root>` and whose proprietary `p2mr` fields contain the committed leaf script and valid signature(s)):

#### A. `shrincsnet/rust-miniscript-dev` (`5365f5e1`)

1. **PSBT input update (`src/psbt/mod.rs` L1222–1261):**
   `update_item_with_descriptor_helper` enters the non-`Tr` `else` branch for `Descriptor::Mr(mr)` (L1250–1260). It checks `item.tap_scripts().is_some()` solely to distinguish inputs from outputs (`PsbtFields::tap_scripts` returns `Some` for `psbt::Input` at L1062 and `None` for `psbt::Output` at L1035), then writes only proprietary `p2mr` leaf-script entries. Existing `tap_scripts` and `tap_internal_key` entries are neither read nor rejected.
2. **Finalizer dispatch (`src/psbt/finalizer.rs` L528–568):**
   `finalize_input_helper` inspects `spk = get_scriptpubkey(psbt, index)?` and checks `if crate::descriptor::mr::is_p2mr(&spk)` (L538) **before** `else if spk.is_p2tr()` (L542). Because `is_p2mr` matches `OP_2 <32 bytes>`, execution always routes to `construct_mr_witness` regardless of any populated `tap_scripts`, `tap_internal_key`, `tap_key_sig`, or `tap_script_sigs`.
3. **Witness construction (`src/psbt/finalizer.rs` L372–406):**
   `construct_mr_witness` iterates `&input.proprietary`, skipping everything except `key.prefix == mr::PSBT_P2MR_PREFIX && key.subtype == mr::PSBT_P2MR_LEAF_SCRIPT_SUBTYPE`. It validates each control block via `mr::verify_p2mr_commitment(spk, script, &key.key)`, parses via `mr::MrLeaf::parse_script`, and satisfies via `leaf.satisfy(sat)` -> `PsbtInputSatisfier::lookup_mr_sig` (`src/psbt/mod.rs` L283–288), which reads only `input.proprietary` subtype `0x01`. No BIP 371 field is consulted.
4. **Interpreter check (`src/psbt/finalizer.rs` L411–480):**
   `interpreter_inp_check` sees `script_sig.is_empty()` and calls `mr_spend_commitment_check(&spk, witness)` (L444–455) **before** `spk.is_p2tr()` (L456) or `interpreter::Interpreter::from_txdata` (L468). `mr_spend_commitment_check` checks only `is_p2mr(spk)` and the witness's `(script, control_block)` via `verify_p2mr_commitment`. It never inspects any PSBT input Taproot fields.
5. **Metadata stripping (`src/psbt/finalizer.rs` L570–605):**
   `finalize_input` calls `let original = mem::take(&mut psbt.inputs[index]);` (L588) and copies back **only** `non_witness_utxo`, `witness_utxo`, `final_script_sig`, and `final_script_witness` (L590–601). Stray `tap_scripts`, `tap_internal_key`, and all other BIP 371 fields (as well as `proprietary`) are dropped cleanly.
6. **Sanity check and extraction (`src/psbt/mod.rs` L398–440, L714–735):**
   `sanity_check` validates only input count and ECDSA `partial_sigs` sighash flags (never inspecting `tap_scripts` or `tap_internal_key`). `PsbtExt::extract` runs `sanity_check`, copies final witness/scriptSig, and calls `interpreter_check` -> `interpreter_inp_check` -> `mr_spend_commitment_check`, succeeding cleanly.

#### B. `shrincsnet/bdk-dev` (`88a2202a`)

1. **Wallet finalizer (`src/wallet/mod.rs` L1687–1784):**
   `Wallet::try_finalize_psbt_with` resolves the input descriptor via `self.get_descriptor_for_txout(&txout)` (L1717–1719) or fallback `desc.derive_from_psbt_input(psbt_input, psbt.get_utxo_for(n), &self.secp)` (`src/descriptor/mod.rs` L549–594, blob `c06a0a7c`, unmanifested). For an `mr()` descriptor (`Mr::for_each_key` visits no `XPub`), both `derive_from_hd_keypaths` and `derive_from_tap_key_origins` return `None`, and `DescriptorType::Mr` matches directly on `utxo.script_pubkey` (L570–575) without reading `tap_scripts` or `tap_internal_key`.
   Satisfaction calls `desc.satisfy(&mut tmp_input, PsbtInputSatisfier::new(psbt, n))` (L1731) -> `Mr::get_satisfaction` (`rust-miniscript-dev/src/descriptor/mr.rs` L1055–1071) -> `MrLeaf::satisfy` -> `lookup_mr_sig` (proprietary `p2mr` subtype `0x01` only).
   On success (L1740–1761), `mem::take(psbt_input)` retains `non_witness_utxo`, `witness_utxo`, `final_script_sig`, `final_script_witness`, `proprietary` (with `p2mr` and `shrincs` prefixes stripped), and `unknown`, resetting all BIP 371 fields (`tap_scripts`, `tap_internal_key`, etc.) via `..Default::default()`.
2. **P2MR signers and verifier (`src/p2mr/mod.rs` L202–235, L314–364, L400–473, L699–818):**
   `has_leaves`, `input_leaves`, `sign_p521`, and `sign_pqc` read only `input.proprietary` (`PSBT_P2MR_PREFIX`), `witness_utxo`/`non_witness_utxo`, and `sighash_type`. `verify_finalized_psbt_input` and `verify_p2mr_input` read only prevouts and `final_script_witness`. None read `tap_scripts` or `tap_internal_key`.
3. **Taproot 0xc2 mux signers (`src/shrincs/signer.rs` L29–63, L288–358, L396–469):**
   If a stray `tap_scripts` entry on a P2MR input carries leaf version `0xc2` (`TAPROOT_LEAF_MUX`), it passes the cheap pre-check in `ShrincsSigner::sign_psbt_input` (L305) and `sign_mux_schnorr` (L412), triggering `psbt_prevouts` and `psbt_sighash_type` (the general pre-check behavior documented in `FND-044167`/`FND-045924`). For a valid P2MR PSBT with all prevouts and a valid Taproot sighash type, `input_mux_leaves` (L38) then calls `p2tr_output_key(&prevout.script_pubkey)` (L57–62), which returns `None` for witness v2 `OP_2 <32 bytes>` (`!script_pubkey.is_p2tr()`), so both mux signers return `Ok(vec![])` without signing or burning state.

### 4. Recommended Regression Tests

1. **`rust-miniscript-dev` (`src/descriptor/mr.rs`):** Extend `psbt_update_and_finalize` (or add a companion `#[test]`) to populate `psbt.inputs[0].tap_internal_key = Some(...)` and insert a dummy `(ControlBlock, (ScriptBuf, LeafVersion::TapScript))` (and a `0xc2` entry) into `psbt.inputs[0].tap_scripts` on a signed P2MR input, call `psbt.finalize_mut(&secp)` and `psbt.extract(&secp)`, and assert both succeed with the expected P2MR witness while `tap_scripts.is_empty()` and `tap_internal_key.is_none()`.
2. **`bdk-dev` (`tests/p2mr.rs`):** Add a `#[test]` that builds a P2MR PSBT, injects both `tap_internal_key` and `tap_scripts` (including a `0xc2` entry) on `psbt.inputs[0]`, signs via `p2mr::sign_p521` / `p2mr::sign_pqc`, calls `wallet.finalize_psbt(&mut psbt)` and `p2mr::verify_finalized_psbt_input(&psbt, 0)`, and asserts finalization and verification succeed while `psbt.inputs[0].tap_scripts.is_empty()` and `psbt.inputs[0].tap_internal_key.is_none()`.

### 5. Verified Blob Hashes

- `PIN-R4-net-miniscript` (`shrincsnet/rust-miniscript-dev` @ `5365f5e14b8cd98ed564e226441faf93ed03565c`):
  - `src/psbt/mod.rs`: `9f57a3dc1693fd8447c52ba7198b9eb49b76bd27`
  - `src/psbt/finalizer.rs`: `09a92efde269cf0e2e97b9d30bd95602b57f3bac`
  - `bitcoind-tests/tests/test_desc.rs`: `26b7cddebacd5f7949214baeada0baeba174959f`
  - `src/descriptor/mr.rs`: `0c4f5d64599007ab1430218d594e7534c4b8be5a`
  - `tests/bip-174.rs` (unmanifested): `a8b7e22f4691854352c6898feef83eb8332386e0`
- `PIN-R4-net-wallet` (`shrincsnet/bdk-dev` @ `88a2202a87c4cce92db474c5c0c4997ada2d4cab`):
  - `tests/p2mr.rs`: `20a45da687b8c78f278cbf6606bbb69c8d7f517b`
  - `tests/p2mr_regtest.rs`: `7468687ee416dae94a2fc656b3147955fb796af4`
  - `tests/p2mr_vectors.rs`: `56decfc13a80948afb3e2e1c296dad4d4510f785`
  - `src/wallet/mod.rs`: `4c8fa002cf9702d5083f42ec304a3e9823705ce6`
  - `src/p2mr/mod.rs`: `12f145413f5d8f2e7dcca5eb236260eee36381f1`
  - `src/shrincs/signer.rs`: `bd2512d36c65a6126dd69a249624a0747fc38671`
  - `src/descriptor/mod.rs` (unmanifested): `c06a0a7c97daeae2a0b82cdb6bd23ea4d35bacd9`
