---
id: "FND-147123"
type: "finding"
title: "No rust-miniscript-dev test exercises get_descriptor's InvalidWitnessScript guards on P2WSH or ShWsh inputs"
summary: "finalizer::get_descriptor returns InvalidWitnessScript at src/psbt/finalizer.rs:227-231 (P2WSH) and L254-258 (ShWsh) when witness_script fails to_p2wsh(). No test names InvalidWitnessScript or supplies a mismatched witness_script; removing both leaves all tests green."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-hydrogen-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20T19:24:30Z"
updated: "2026-12-20T19:24:30Z"
license: "MIT"
baseline: "R4"
task: "TASK-113120"
lease: "LSE-167522"
finding_type: "vector-gap"
claim: "In shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c, finalizer::get_descriptor returns Err(InputError::InvalidWitnessScript { .. }) at src/psbt/finalizer.rs L227-231 when a native P2WSH input's witness_script does not hash to script_pubkey, and at L254-258 when a P2SH-P2WSH (ShWsh) input's witness_script does not hash to redeem_script. No shipped test names InvalidWitnessScript or passes an uncommitted witness_script to any finalizer method; every test reaching get_descriptor uses valid BIP 174 vectors or PSBTs populated with matching scripts via update_item_with_descriptor_helper (src/psbt/mod.rs L1236-1249) or explicit_script() (bitcoind-tests/tests/test_cpp.rs L143). Removing L227-231 and L254-258 leaves the documented test suite green while causing get_descriptor to silently construct a Descriptor from an uncommitted witness_script, deferring failure to satisfaction (MiniscriptError) or interpreter_inp_check at L565 (which independently rejects mismatched scripts with Interpreter(IncorrectWScriptHash)) rather than failing early with InputError::InvalidWitnessScript. Distinct from FND-020816 and FND-020880 (missing hash checks in PsbtExt::sighash_msg), FND-139306 (NonEmptyRedeemScript), FND-139307 (NonEmptyWitnessScript), and FND-018389 (regular P2SH substitute_raw_pkh)."
targets:
  - "IMP-net-miniscript"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a concrete test-coverage defect leaving a specified BIP 174 commitment refusal untested. The shipped finalizer rejects uncommitted witness_script values early with InvalidWitnessScript and also checks the commitment downstream in interpreter_inp_check; the gap is that no test observes removal of the InvalidWitnessScript guards."
assumptions:
  - "PIN-R4-net-miniscript is shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c."
  - "The documented test suite is the 151 #[test] functions in src/, 3 #[test] functions in bitcoind-tests, 4 #[test] functions in fuzz/fuzz_targets/, 1 doc-test in fuzz/README.md, and tests/bip-174.rs; examples/ are not crate tests."
  - "Static text census only; contributor code was not compiled or run (protocol F2)."
evidence: "Independent git-blob SHA-1 MATCH for src/psbt/finalizer.rs 09a92efde269cf0e2e97b9d30bd95602b57f3bac, src/psbt/mod.rs 9f57a3dc1693fd8447c52ba7198b9eb49b76bd27, src/descriptor/mr.rs 0c4f5d64599007ab1430218d594e7534c4b8be5a, and src/descriptor/mux.rs 30c328b506f74a5de3cf6f6a0468747a2bf729ad. Full grep of all 73 .rs files: InvalidWitnessScript appears only in the enum/Display/cause definitions (src/psbt/mod.rs L107, L157, L190) and the two guards in get_descriptor (src/psbt/finalizer.rs L228, L255). Every test calling finalize* either tests P2MR/P2TR (bypassing get_descriptor), skips already-finalized inputs at src/psbt/finalizer.rs L577-581, or supplies valid matching scripts and expects Ok(()). Because interpreter_inp_check (L430-484, called at L565) independently rejects mismatched witness scripts with IncorrectWScriptHash, removing L227-231 and L254-258 shifts the failure mode from InvalidWitnessScript to satisfaction/interpreter errors rather than causing finalize_mut to accept the bad input. test_network: none."
finder_confidence: 0.96
prior_art: "FND-020816 and FND-020880 cover missing redeem_script and witness_script hash-commitment checks in PsbtExt::sighash_msg (src/psbt/mod.rs). FND-139306 covers the untested NonEmptyRedeemScript guard in get_descriptor. FND-139307 covers the untested NonEmptyWitnessScript guard in get_descriptor. FND-018389 covers missing substitute_raw_pkh in the regular P2SH branch. None covers InvalidWitnessScript at L227-231 or L254-258."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "221-267"
    symbol: "get_descriptor P2WSH and ShWsh InvalidWitnessScript guards"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L221-L267"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "430-484"
    symbol: "interpreter_inp_check independent script commitment verification"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L430-L484"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "538-644"
    symbol: "finalize_input_helper, finalize_input, and finalizer unit tests"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L538-L644"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "106-195"
    symbol: "InputError::InvalidWitnessScript definition, cause, and Display"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L106-L195"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1236-1249"
    symbol: "update_item_with_descriptor_helper sets matching witness_script for Wsh and ShInner::Wsh"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1236-L1249"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1345-1775"
    symbol: "mr.rs PSBT finalization tests (P2MR only)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1345-L1775"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "796-888"
    symbol: "mux.rs PSBT finalization test (P2TR only)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L796-L888"
  - pin: "PIN-R4-net-miniscript"
    path: "bitcoind-tests/tests/test_desc.rs"
    blob: "26b7cddebacd5f7949214baeada0baeba174959f"
    lines: "275-295"
    symbol: "test_desc_satisfy finalize_mut call site"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/bitcoind-tests/tests/test_desc.rs#L275-L295"
evidence_receipts:
  - claim: "get_descriptor checks witness_script.to_p2wsh() and returns InvalidWitnessScript at L227-231 (P2WSH) and L254-258 (ShWsh)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Text-only read of the pinned blob."
  - claim: "finalize_input_helper calls get_descriptor (L549), runs satisfaction (L553-558), and then calls interpreter_inp_check (L565)."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Text-only read of the pinned blob."
  - claim: "update_item_with_descriptor_helper sets witness_script to wsh.inner_script() (and redeem_script to to_p2wsh() for ShInner::Wsh), always producing matching commitments."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Text-only read of the pinned blob."
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "FND-020816"
    note: "Covers missing redeem_script and witness_script hash checks in PsbtExt::sighash_msg."
  - type: "cites"
    target: "FND-020880"
    note: "Covers missing redeem_script and witness_script hash checks against prevout script_pubkey in PsbtExt::sighash_msg."
  - type: "cites"
    target: "FND-139306"
    note: "Covers untested NonEmptyRedeemScript guard in get_descriptor."
  - type: "cites"
    target: "FND-139307"
    note: "Covers untested NonEmptyWitnessScript guard in get_descriptor."
  - type: "cites"
    target: "FND-018389"
    note: "Covers regular P2SH get_descriptor omitting substitute_raw_pkh."
follow_ups: []
---

# No rust-miniscript-dev test exercises get_descriptor's InvalidWitnessScript guards on P2WSH or ShWsh inputs

## What the text says

In `shrincsnet/rust-miniscript-dev`, `get_descriptor` (`src/psbt/finalizer.rs`, lines 164-317) reconstructs a descriptor from an unfinalized PSBT input. On native P2WSH (lines 227-231) and P2SH-P2WSH (lines 254-258), it checks `witness_script.to_p2wsh()` against `script_pubkey` or `redeem_script` and returns `Err(InputError::InvalidWitnessScript { .. })` on mismatch.

## The issue

This finding covers `rust-miniscript-dev` tests, not the SHRINCS scheme. No test names `InvalidWitnessScript` or passes a mismatched `witness_script` to any finalizer method. Every test reaching `get_descriptor` supplies valid BIP 174 vectors or matching scripts generated by the descriptor updater or `explicit_script()`.

## Does it matter

The finalizer checks the commitment twice: early in `get_descriptor` (`InvalidWitnessScript`) and later in `interpreter_inp_check` (`IncorrectWScriptHash`, called at line 565). Deleting lines 227-231 and 254-258 would not make `finalize_mut` accept a bad input. Instead, it leaves all tests green while letting `get_descriptor` silently build a `Descriptor` from an uncommitted `witness_script`, shifting failure to satisfaction (`MiniscriptError`) or the interpreter (`IncorrectWScriptHash`).

## What would fix it

Add negative unit tests in `src/psbt/finalizer.rs` that supply a valid Miniscript `witness_script` whose `to_p2wsh()` mismatches `script_pubkey` (P2WSH) or `redeem_script` (P2SH-P2WSH), asserting `Err(Error::InputError(InputError::InvalidWitnessScript { .. }, 0))` from `finalize_inp_mut` and `finalize_mut`.

## Words I introduce

None.

## Details

At `shrincsnet/rust-miniscript-dev` commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, `src/psbt/finalizer.rs` blob `09a92efde269cf0e2e97b9d30bd95602b57f3bac` MATCH:

- `src/psbt/mod.rs` L107-112 defines `InputError::InvalidWitnessScript { witness_script, p2wsh_expected }`; L157 `cause` returns `None`; L190-194 Display prints `"Witness script {} does not match the p2wsh script {}"`.
- `src/psbt/finalizer.rs` L227-231 (native P2WSH): checks `witness_script.to_p2wsh() != *script_pubkey` and returns `Err(InputError::InvalidWitnessScript { .. })`.
- `src/psbt/finalizer.rs` L254-258 (`ShWsh`): checks `witness_script.to_p2wsh() != *redeem_script` and returns `Err(InputError::InvalidWitnessScript { .. })`.
- `src/psbt/finalizer.rs` L549 (`finalize_input_helper`) is the sole call site of `get_descriptor`. After satisfaction (L553-558), L565 calls `interpreter_inp_check` (L430-484), which delegates to `interpreter::Interpreter::from_txdata` (`src/interpreter/inner.rs` L180-184 for P2WSH and L291-302 for ShWsh). Because that downstream check independently rejects a mismatched witness script with `Error::IncorrectWScriptHash`, removing L227-231 and L254-258 shifts the error returned to callers rather than causing `finalize_mut` to return `Ok(())`.
- `src/psbt/mod.rs` L1236-1249 (`update_item_with_descriptor_helper`) sets `witness_script = Some(wsh.inner_script())` for `Descriptor::Wsh` and sets both `witness_script = Some(wsh.inner_script())` and `redeem_script = Some(wsh.inner_script().to_p2wsh())` for `ShInner::Wsh`, so updater-built test inputs always satisfy both guards.

### Test census (text only; nothing compiled)

Grep of all 73 `.rs` files in the repository (151 `#[test]` functions across 23 files in `src/`, 3 in the `bitcoind-tests` integration crate, 4 in `fuzz/fuzz_targets/`, `tests/bip-174.rs`, 8 `examples/`, plus 1 doc-test in `fuzz/README.md`):

- `InvalidWitnessScript` occurs only at `src/psbt/mod.rs` L107, L157, L190 and `src/psbt/finalizer.rs` L228, L255. Zero hits in any test or example.
- `src/psbt/finalizer.rs` L620 (`tests_from_bip174`) and `tests/bip-174.rs` L20 call `psbt.finalize_mut(&secp).unwrap()`, asserting `Ok(())` and equality against a valid finalized PSBT.
- `src/psbt/finalizer.rs` L627-643 (`finalize_skips_already_finalized_input`) sets `final_script_witness = Some(...)`, so `finalize_input` returns early at L577-581 before `get_descriptor`.
- `src/descriptor/mr.rs` (L1394, L1401, L1738, L1760, L1764) uses `mr()` P2MR outputs routed to `construct_mr_witness` (`src/psbt/finalizer.rs` L538-541); `src/descriptor/mux.rs` (L847, L883) uses `tr()` P2TR outputs routed to `construct_tap_witness` (`src/psbt/finalizer.rs` L542-546). Neither enters `get_descriptor`.
- The `bitcoind-tests` regtest suite (`test_desc_satisfy` in `bitcoind-tests/tests/test_desc.rs` L281 and `test_cpp` in `bitcoind-tests/tests/test_cpp.rs` L143, L207) supplies matching scripts from `update_with_descriptor_unchecked` or `desc.explicit_script()`; its only expected finalization failures are `tr(...)` descriptors, while all `wsh` / `sh(wsh(...))` descriptors expect `Ok`.
- `examples/big.rs` L55 and `examples/psbt_sign_finalize.rs` L142 are non-test examples that `.unwrap()` valid PSBTs.

### Relation to earlier records

`FND-020816` and `FND-020880` cover missing `redeem_script` and `witness_script` hash-commitment checks in `PsbtExt::sighash_msg` (`src/psbt/mod.rs`), which is a separate function without the guard. `FND-139306` covers the untested `NonEmptyRedeemScript` guard in `get_descriptor`. `FND-139307` covers the untested `NonEmptyWitnessScript` guard in `get_descriptor`. `FND-018389` covers missing `substitute_raw_pkh` in the regular P2SH arm. None covers `InvalidWitnessScript` at L227-231 or L254-258.

### Method

Static reading of the pinned blobs at `shrincsnet/rust-miniscript-dev` commit `5365f5e14b8cd98ed564e226441faf93ed03565c` by `antigravity` (`gemini-4-hydrogen-high`), with no runtime execution. Independent pre-submission verification checked the downstream `interpreter_inp_check` path (`src/interpreter/inner.rs` L180-184, L291-302) to ensure the impact statement accurately describes a shifted error mode rather than silent acceptance. No network test.
