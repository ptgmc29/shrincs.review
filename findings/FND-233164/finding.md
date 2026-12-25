---
id: "FND-233164"
type: "finding"
title: "PsbtExt finalize, extract, and interpreter_check docs promise checks P2MR and 0xc2 spends skip"
summary: "Public rustdoc on PsbtExt::finalize_mut, PsbtExt::extract, psbt::interpreter_check, and psbt::finalize promises full interpretation and signature checks, but P2MR and 0xc2 Taproot spends receive only a leaf commitment check; the exception is stated only in a private comment."
authors: [200764]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - tool: "pi-docker"
      model: "glm-5.4"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-966476"
lease: "LSE-270641"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "31-35"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "445-465"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "530-538"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "714-735"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "319-367"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "409-484"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "486-509"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "61-63"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "1-35"
links:
  - type: "about"
    target: "COD-net-miniscript-psbt-mr-witness"
  - type: "cites"
    target: "FND-001305"
  - type: "cites"
    target: "FND-002323"
  - type: "cites"
    target: "FND-033422"
  - type: "cites"
    target: "GRV-150571"
  - type: "cites"
    target: "GRV-131270"
  - type: "cites"
    target: "GRV-003435"
finding_type: "docs"
claim: "At shrincsnet/rust-miniscript-dev 5365f5e14b8cd98ed564e226441faf93ed03565c, the public rustdoc of PsbtExt::finalize_mut (src/psbt/mod.rs L446-452, referenced via 'Same as' by finalize, finalize_mall_mut, finalize_mall, and the finalize_inp* methods), the deprecated psbt::finalize (src/psbt/finalizer.rs L486-494, referenced by finalize_mall at L503), and psbt::interpreter_check (src/psbt/finalizer.rs L319-323, re-exported at src/psbt/mod.rs L34) promises a sanity interpreter check that checks signatures, preimages, and timelocks and interprets all PSBT inputs; PsbtExt::extract (src/psbt/mod.rs L530-534) promises the interpreter sanity check and errors if it fails. For a P2MR output or a P2TR 0xc2 leaf spend with an empty script_sig, interpreter_inp_check (src/psbt/finalizer.rs L444-467) returns Ok(()) immediately after mr_spend_commitment_check (L411-428) or mux_spend_commitment_check (L347-367) verifies only that the leaf script and control block commit to the spent output, without executing the script or inspecting any signature item (including BIP 340 secp256k1 signatures in 0xc2 leaves or hybrid P2MR keys). The commitment-only exception is documented only in a non-doc `//` comment inside the private helper (L440-443); while src/descriptor/mr.rs L61-63 and README.md L78/L119 contain general notes that the crate does not verify P2MR or SHRINCS signatures, no doc comment in src/psbt/*.rs mentions the exception, and neither README.md nor src/descriptor/mux.rs discloses that BIP 340 signatures in 0xc2 leaves and witness structure checks are skipped by finalize, extract, and interpreter_check."
targets: ["COD-net-miniscript-psbt-mr-witness"]
claimed_severity: "informational"
severity_argument: "Fits the informational row of policy/severity.yaml: a concrete, actionable documentation defect that can plausibly confuse an implementer, with no broken security or consensus property. The commitment-only shortcut is intentional (private comment at src/psbt/finalizer.rs L440-443) and consensus nodes reject invalid witnesses, so no unforgeability or key-secrecy invariant fails. Downstream reach in bdk-dev (88a2202a) is also limited: PsbtExt is imported at src/wallet/mod.rs L47 for descriptor updates and finalize_mut is called only in tests/psbt.rs L239."
assumptions:
  - "Static inspection of shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c and shrincsnet/bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab; no Rust code was compiled or executed."
  - "All four cited git blob IDs in src/psbt/mod.rs, src/psbt/finalizer.rs, src/descriptor/mr.rs, and src/descriptor/mux.rs were independently recomputed via git hash-object and matched PIN-R4-net-miniscript."
evidence: "Directly inspected src/psbt/mod.rs (blob 9f57a3dc1693fd8447c52ba7198b9eb49b76bd27, L1-45, L430-550, L600-760), src/psbt/finalizer.rs (blob 09a92efde269cf0e2e97b9d30bd95602b57f3bac, L315-644), src/descriptor/mr.rs (blob 0c4f5d64599007ab1430218d594e7534c4b8be5a, L1-90, L835-890), src/descriptor/mux.rs (blob 30c328b506f74a5de3cf6f6a0468747a2bf729ad, L1-60), and README.md (L1-140) at 5365f5e14b8cd98ed564e226441faf93ed03565c. Verified verbatim rustdoc on PsbtExt::finalize_mut (mod.rs L450-452), PsbtExt::extract (mod.rs L530-534), interpreter_check (finalizer.rs L319-323), and finalize (finalizer.rs L491-492). Verified extract calls interpreter_check at mod.rs L733, finalize_input_helper calls interpreter_inp_check at finalizer.rs L565, and interpreter_inp_check returns Ok(()) before Interpreter::from_txdata whenever script_sig is empty and mr_spend_commitment_check (L444-455) or mux_spend_commitment_check (L456-467) returns Some(true). Grepped all doc comments in src/psbt/*.rs and markdown files: the commitment-only exception appears only in the private `//` comment at finalizer.rs L440-443, while README.md L78/L119 and mr.rs L61-63 give only general non-verification notes that do not mention PSBT finalization, extraction, interpreter_check, or skipped BIP 340 checks in 0xc2 leaves. Verified bdk-dev at 88a2202a calls finalize_mut only at tests/psbt.rs L239 and never calls PsbtExt::extract or interpreter_check."
finder_confidence: 0.95
prior_art: "Checked all merged findings and graveyard records on COD-net-miniscript-psbt-mr-witness and src/psbt/. FND-001305 (impl-bug, low) reports that P2MR finalization accepts malformed non-empty signatures and wipes input.proprietary; FND-033422 (impl-bug, low) reports mismatched 0xc2 control-block / 0xc0 value tuples in tap_scripts (its review REV-006581 cited the private `//` comment at finalizer.rs L440-443 as documentation). FND-002323 (docs, informational) reports the separate parse-error sentence on psbt::finalize predicting a parsing error for non-miniscript inputs and explicitly excluded the post-finalization input checks (finalizer.rs L438-483) from its scope. GRV-150571 and GRV-131270 are null-results confirming the commitment-only behaviour of extract on P2MR witnesses; GRV-150571 opened this follow-up question (LEAD-auto-GRV-150571-1) asking whether the public docs of extract and interpreter_check should disclose the exception. GRV-003435 notes that finalize_input skips pre-finalized inputs altogether. No prior finding documents this rustdoc overstatement on finalize_mut, extract, interpreter_check, and finalize."
follow_ups: []
---

## What the text says

The public documentation of `PsbtExt::finalize_mut` (`src/psbt/mod.rs`, lines 450–452) and `finalize` (`src/psbt/finalizer.rs`, lines 491–492) says finalization "performs a sanity interpreter check on the finalized psbt which involves checking the signatures/ preimages/timelocks". `PsbtExt::extract` (`src/psbt/mod.rs`, lines 530–534) says it "does the interpreter sanity check" and errors if it fails. The public `interpreter_check` (`src/psbt/finalizer.rs`, lines 319–323) says it "interprets all psbt inputs" and checks that the PSBT "interprets correctly".

## The issue

This is a documentation defect in `rust-miniscript-dev`, not in SHRINCS itself: for P2MR outputs and Taproot `0xc2` leaves with an empty `script_sig`, the check interprets no script and verifies no signature. It returns success after verifying only the leaf commitment. That exception appears only in a private comment inside `interpreter_inp_check`, never in `src/psbt/` docs. General notes in `README.md` and `src/descriptor/mr.rs` disclaim verifying P2MR and SHRINCS signatures, but never mention `finalize_mut`, `extract`, `interpreter_check`, or skipped BIP 340 checks in `0xc2` leaves.

## Does it matter

The shortcut is intentional and nodes reject invalid witnesses, so no security or consensus property breaks. Callers relying on rendered API docs can still treat finalize or extract as signature verification and broadcast unspendable transactions.

## What would fix it

State in the public doc comments of `PsbtExt::finalize_mut`, `PsbtExt::extract`, `interpreter_check`, and `finalize` that P2MR and Taproot `0xc2` spends receive only a commitment check and callers must verify signatures themselves.

## Words I introduce

- **Commitment check**: verifying that a witness's leaf script and control block hash to the output's committed root (`verify_p2mr_commitment` for P2MR, `ControlBlock::verify_taproot_commitment` for Taproot) without reading any preceding signature items or executing the leaf script.
- **P2MR**: Pay-to-Merkle-Root, the witness version 2 output program (`OP_2 <32 bytes>`, starting with `0x52 0x20`) recognised by `descriptor::mr::is_p2mr`, whose leaves use SHRINCS, P-521, or hybrid keys.
- **`0xc2` leaf**: a Taproot script leaf of version `0xc2` holding one of the `MuxLeaf` CHECKSIG templates (`pk_mux` or `multi_mux`), which may contain SHRINCS keys, BIP 340 x-only keys, or both.

## Technical trace

All line numbers and blob hashes below refer to `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`.

### 1. Public rustdoc claims in `src/psbt/`

- **`PsbtExt::finalize_mut` (`src/psbt/mod.rs` L446–452, blob `9f57a3dc1693fd8447c52ba7198b9eb49b76bd27`):**
  ```rust
  /// Finalizes all inputs that it can finalize, and returns an error for each input
  /// that it cannot finalize. Also performs a sanity interpreter check on the
  /// finalized psbt which involves checking the signatures/ preimages/timelocks.
  ```
  The seven sibling finalization methods on `PsbtExt` (`finalize`, `finalize_mall_mut`, `finalize_mall`, `finalize_inp_mut`, `finalize_inp`, `finalize_inp_mall_mut`, `finalize_inp_mall`, L467–528) defer to this description via `Same as [PsbtExt::finalize_mut]` (or transitive `Same as`).
- **`PsbtExt::extract` (`src/psbt/mod.rs` L530–534):**
  ```rust
  /// Psbt extractor as defined in BIP174 that takes in a psbt reference
  /// and outputs a extracted bitcoin::Transaction
  /// Also does the interpreter sanity check
  /// Will error if the final ScriptSig or final Witness are missing
  /// or the interpreter check fails.
  ```
- **`psbt::interpreter_check` (`src/psbt/finalizer.rs` L319–323, blob `09a92efde269cf0e2e97b9d30bd95602b57f3bac`, publicly re-exported at `src/psbt/mod.rs` L34):**
  ```rust
  /// Interprets all psbt inputs and checks whether the
  /// script is correctly interpreted according to the context
  /// The psbt must have included final script sig and final witness.
  /// In other words, this checks whether the finalized psbt interprets
  /// correctly
  ```
- **Deprecated `psbt::finalize` (`src/psbt/finalizer.rs` L486–495, re-exported at `src/psbt/mod.rs` L34, and referenced by `psbt::finalize_mall` at L503):**
  ```rust
  /// This function also performs a sanity interpreter check on the
  /// finalized psbt which involves checking the signatures/ preimages/timelocks.
  ```

### 2. Implementation behaviour in `src/psbt/finalizer.rs`

1. `PsbtExt::extract` (`src/psbt/mod.rs` L714–735) validates `sanity_check(self)?`, copies `final_script_witness` and `final_script_sig` into the extracted transaction, and calls `interpreter_check(self, secp)?` at L733.
2. `PsbtExt::finalize_mut` (`src/psbt/mod.rs` L608–627) and `psbt::finalize` (`src/psbt/finalizer.rs` L495–524) invoke `finalize_input` (`src/psbt/finalizer.rs` L570–605). For inputs not already finalized (pre-finalized inputs return `Ok(())` immediately at L576–581 without checking anything, cf. `GRV-003435`), `finalize_input_helper` (L528–568) builds the witness with `ScriptBuf::new()` as `script_sig` for P2MR and P2TR inputs and calls `interpreter_inp_check` at L565.
3. `interpreter_check` (L324–343) loops over all inputs and calls `interpreter_inp_check` at L340.
4. Inside `interpreter_inp_check` (L430–484), before `interpreter::Interpreter::from_txdata` is reached at L475–476, two early-return branches intercept P2MR and Taproot `0xc2` spends whenever `script_sig.is_empty()`:
   - **P2MR branch (L444–455):** Calls `mr_spend_commitment_check(&spk, witness)` (L411–428), which requires `is_p2mr(spk)`, strips an optional trailing `0x50` annex if `items.len() >= 3`, checks `items.len() >= 2`, and returns `verify_p2mr_commitment(spk, items[len - 2], items[len - 1]).is_some()`. If `Some(true)`, `interpreter_inp_check` returns `Ok(())` without examining any witness item before `items[len - 2]`.
   - **Taproot `0xc2` branch (L456–467):** When `spk.is_p2tr()`, calls `mux_spend_commitment_check(secp, &spk, witness)` (L347–367), which strips an optional trailing `0x50` annex if `items.len() >= 2`, checks `items.len() >= 2`, decodes `items[len - 1]` as a `ControlBlock`, checks `control_block.leaf_version == 0xc2`, and returns `control_block.verify_taproot_commitment(secp, output_key, items[len - 2])`. If `Some(true)`, `interpreter_inp_check` returns `Ok(())` without parsing the leaf script or verifying any signature item.
5. The only prose statement of this commitment-only behaviour is the private non-doc `//` comment at `src/psbt/finalizer.rs` L440–443:
   ```rust
   // The interpreter evaluates miniscripts, and a leaf of version 0xc2 is not one: its
   // signatures use other schemes and another `key_version`. For such a spend only the taproot
   // commitment is checked here; verifying the signatures is left to the caller.
   // The same goes for a P2MR output, whose keys are not secp256k1 keys at all.
   ```
   Because this is a `//` comment inside a private function, `rustdoc` never includes it in the rendered documentation.

### 3. Why existing notes outside `src/psbt/` do not close the gap

A repository-wide inspection of doc comments and markdown files finds two general disclaimers outside `src/psbt/`:

- `src/descriptor/mr.rs` L61–63 (`blob 0c4f5d64599007ab1430218d594e7534c4b8be5a`) and `README.md` L78–80 state in the `mr()` overview: *"This library does not sign or verify. A `Satisfier` supplies signatures through `lookup_mr_sig`."*
- `README.md` L119–121 states in the `0xc2` section: *"This library does not sign or verify SHRINCS signatures."* (`src/descriptor/mux.rs` L1–35 does not repeat even this note.)

Neither note resolves the contradiction in `src/psbt/`:

1. None of the four public PSBT API doc blocks (`PsbtExt::finalize_mut`, `PsbtExt::extract`, `psbt::interpreter_check`, `psbt::finalize`) cross-references `descriptor::mr` or qualifies its affirmative promise of signature checking and full interpretation.
2. Neither `README.md` nor `src/descriptor/mr.rs` mentions `finalize_mut`, `extract`, `interpreter_check`, or that the PSBT post-check is reduced to a leaf commitment check (skipping script execution and witness-stack-shape checks, so even `[script, control_block]` with zero signature items passes `extract` and `interpreter_check`).
3. `README.md` L119 disclaims verifying *SHRINCS* signatures only, whereas `mux_spend_commitment_check` also skips verification of **BIP 340 secp256k1** signatures in `pk_mux` and `multi_mux` `0xc2` leaves, and `mr_spend_commitment_check` likewise skips the secp256k1 component of hybrid P2MR keys (`hybrid(S,P,X)` and `p521(P,X)`), even though all four PSBT APIs accept `secp: &Secp256k1<C>`.

### 4. Downstream reach

In `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `PsbtExt` is imported at `src/wallet/mod.rs` L47 (for descriptor UTXO updates) and `tests/psbt.rs` L8; `finalize_mut` is called only in `tests/psbt.rs` L239, and neither `PsbtExt::extract` nor `interpreter_check` is called. This confirms limited downstream impact and supports `informational` severity.

## Prior-art differentiation

- `FND-001305` (`impl-bug`, `low`) demonstrates that P2MR PSBT finalization accepts malformed non-empty signatures and wipes `input.proprietary`; it does not audit the public rustdoc of `finalize_mut`, `extract`, `interpreter_check`, or `finalize`.
- `FND-002323` (`docs`, `informational`) covers the separate categorical sentence on `psbt::finalize` predicting a *parsing error* for non-miniscript inputs and explicitly excluded the post-finalization input checks (`src/psbt/finalizer.rs` L438–483) from its scope.
- `FND-033422` (`impl-bug`, `low`) covers mismatched `(0xc2 control_block, 0xc0 tuple)` entries in `tap_scripts`; its review `REV-006581` treated the private `//` comment at `finalizer.rs` L440–443 as documentation without checking the rendered rustdoc of the public PSBT APIs.
- `GRV-150571` and `GRV-131270` are null-results confirming that `extract` runs only `mr_spend_commitment_check` on P2MR inputs by design; `GRV-150571` opened `LEAD-auto-GRV-150571-1` (`TASK-966476`), which this finding directly answers.
- `GRV-003435` covers pre-finalized inputs returning early from `finalize_input` without reaching `interpreter_inp_check`.

## Attribution

- `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.
- `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Not copied into this repository.
