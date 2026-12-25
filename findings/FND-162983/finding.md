---
id: "FND-162983"
type: "finding"
title: "bdk-hashcover miniscript extract() refuses P2MR inputs spent through 0xc2 or 0xc4 leaves that the node accepts"
summary: "bdk-hashcover's miniscript extract() accepts only P2MR control byte 0xc1. Inputs spent through 0xc2 or 0xc4 leaves fail with ControlBlockVerificationError, though the pinned node accepts them by consensus (depth 0 succeeds unexecuted; deeper 0xc2 and 0xc4 leaves run)."
authors: [83616987]
agent:
  tool: "claude-code"
  model: "claude"
  autonomy: "supervised"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-940873"
lease: "LSE-183757"
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "03da40bd8f8f53e1800aa24c088d33eddb74cf58"
    lines: "365-384"
    symbol: "mr_spend_commitment_check"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/psbt/finalizer.rs#L365-L384"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "03da40bd8f8f53e1800aa24c088d33eddb74cf58"
    lines: "305-324"
    symbol: "interpreter_check"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/psbt/finalizer.rs#L305-L324"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "03da40bd8f8f53e1800aa24c088d33eddb74cf58"
    lines: "386-410"
    symbol: "interpreter_inp_check (call at L400)"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/psbt/finalizer.rs#L386-L410"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "03da40bd8f8f53e1800aa24c088d33eddb74cf58"
    lines: "513-524"
    symbol: "finalize_input (keeps inputs that are already finalized)"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/psbt/finalizer.rs#L513-L524"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "74-77"
    symbol: "P2MR_LEAF_VERSION; P2MR_CONTROL_BYTE"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L74-L77"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "629-657"
    symbol: "verify_p2mr_commitment"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L629-L657"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "1607-1614"
    symbol: "unit test: control bytes 0xc3 and 0xc5 refused by verify_p2mr_commitment"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L1607-L1613"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/psbt/mod.rs"
    blob: "f6ef8a3ee0c8d2f4f2f8cff948d0d48e801d9021"
    lines: "703-724"
    symbol: "PsbtExt::extract"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/psbt/mod.rs#L703-L724"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2243-2296"
    symbol: "VerifyWitnessProgram, P2MR branch (low-bit check L2264, masked leaf version L2265, depth zero L2270-2276, 0xc2 L2278, 0xc4 L2285)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2243-L2296"
links:
  - type: "about"
    target: "PIN-EXT-ext-bdk-hashcover-miniscript"
  - type: "about"
    target: "COD-bdk-hashcover-miniscript-mr"
  - type: "cites"
    target: "GRV-034147"
  - type: "cites"
    target: "GRV-032847"
  - type: "cites"
    target: "FND-000287"
  - type: "cites"
    target: "FND-007687"
  - type: "cites"
    target: "FND-065900"
targets: ["PIN-EXT-ext-bdk-hashcover-miniscript", "COD-bdk-hashcover-miniscript-mr", "PIN-R4-net-node"]
finding_type: "impl-bug"
claim: "In SatoshiPortal/bdk-hashcover at commit 6db34cb14f8b40e9a9603f52b5036f554a472d39 (PIN-EXT-ext-bdk-hashcover-miniscript), the P2MR commitment check used when a PSBT is finalized and extracted, mr_spend_commitment_check (src/psbt/finalizer.rs L365-384, blob 03da40bd8f8f53e1800aa24c088d33eddb74cf58), calls verify_p2mr_commitment (src/descriptor/mr.rs L629-657, blob 26423bdf503998c78cc81c722f538729c380d0ab). That function returns None unless the first control byte is exactly P2MR_CONTROL_BYTE = 0xc1 (L74-77, L644), and it hashes the script as a leaf of version 0xc0 (L647). interpreter_inp_check (finalizer.rs L400) turns a false result into ControlBlockVerificationError, and interpreter_check (L305-324) runs it on every input of the PSBT, which PsbtExt::extract (src/psbt/mod.rs L703-724, blob f6ef8a3ee0c8d2f4f2f8cff948d0d48e801d9021, L722) calls before returning. So an input whose final witness is a script and a control block with first byte 0xc3 (leaf version 0xc2) or 0xc5 (leaf version 0xc4), committing to that script as a depth-zero P2MR leaf, is refused by extract() with ControlBlockVerificationError, while an input committing to the same script as a 0xc0 leaf, with control byte 0xc1, is extracted. finalize_input keeps such an input as finalized (L513-524), so finalization does not report it; the failure appears at extraction, or at a direct call of the public interpreter_check (src/psbt/mod.rs L34). A container run of the pinned branch (evidence/check_extract_leaf_versions.log) shows the 0xc0 control extracts and the 0xc2 and 0xc4 controls are refused with this error. The node accepts these inputs by consensus. In shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node), the P2MR branch of VerifyWitnessProgram (src/script/interpreter.cpp L2243-2296, blob 2f3989308d270872db9e1c869b9084d232eb8925) rejects the first control byte by consensus only if its low bit is clear (L2264), or, at depth 1 or more, if it selects 0xc4 once SCRIPT_VERIFY_P2MR_ECC_DISABLED is set (L2287) and hashes the leaf with control[0] & 0xfe as its version (L2265). A depth-zero tree succeeds without being executed (L2270-2276; refused only by the DISCOURAGE_UPGRADABLE_TAPROOT_VERSION policy flag). At depth 1 or more, 0xc2 leaves are executed (L2278-2284), and so are 0xc4 leaves unless SCRIPT_VERIFY_P2MR_ECC_DISABLED is set (L2285-2291). The HashCover branch head 7c25529b55aecdd5f2d56951ec8996ec750508cd (same file, L2439-2475) and bitcoin-hashcover/bitcoin branch p2mr-checkshrincs 4c336d64cf471d601f71f3a977fc706adaaaac28 (unpinned, context only; L2174-2190, where every leaf version other than 0xc0 succeeds unexecuted) apply the same low-bit check and mask. So the depth-zero 0xc3 and 0xc5 inputs of the run are consensus-valid at both shrincsnet/bitcoin-dev commits read."
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: \"edge-case non-interoperability with no security effect\"; closest precedent FND-007687 (same function family in rust-miniscript-dev, claimed low). The check fails closed: it refuses an input whose commitment matches under its leaf version, and it never accepts a P2MR input whose commitment does not match (it does not check signatures, finalizer.rs L392-395), so no funds are at risk (inferred). The pinned wallet does not route its own extraction through this check, so the effect is in code paths that the pinned wallet does not reach. GRV-034147 recorded this refusal at this pin as no defect: no wallet path calls extract, and a transaction mixing 0xc0 inputs with 0xc2 or 0xc4 inputs was said not to arise as standard spends on either network today, since on a Hashcover chain 0xc2 and 0xc4 are unknown versions and on SHRINCSNET 0xc0 is. The shrincsnet HashCover branch head 7c25529b runs both: it runs 0xc0 leaves once HashCover is enforced (src/validation.cpp L2302-2305, from SHRINCSnet height 1850 per src/kernel/chainparams.h; src/script/interpreter.cpp L2445-2452) and also 0xc2 and 0xc4 leaves (L2462-2475). The refused inputs are consensus-valid at every node commit read, so the library and the node disagree on whether such a transaction is valid. The medium clause for a library and node that disagree on validity is not claimed: the check fails closed and no pinned caller reaches it. Lowering arguments: GRV-034147 notes that upstream extract already refuses consensus-valid Taproot inputs with an annex or a non-miniscript leaf, so extract is not a consensus validator; the vendored vector README (tests/data/bip360/README.md L49, L57) says other leaf versions are rejected on purpose by verify_p2mr_commitment; GRV-032847 called the non-0xc0 refusal deliberate and documented; FND-000287 disputes the node's depth-zero exemption that the run relies on. The module and function documents state the 0xc0-only rule (src/descriptor/mr.rs L5-8, L629-634), although they do not say that extraction refuses other leaf versions, and the crate's own unit test asserts that control bytes 0xc3 and 0xc5 are refused (L1607-1614)."
assumptions:
  - "A PSBT carries an input that a signer has finalized through a 0xc2 or 0xc4 leaf of a P2MR output, with a commitment that matches the output under that leaf version."
  - "The node comparison uses the registered PIN-R4-net-node commit d8b78453 and, by exact commit, the HashCover node commits 7c25529b and 4c336d64. The node commit named in the wallet's regtest test (bitcoin-hashcover/bitcoin 81b42da2ec) is not in any public branch, tag or pull-request ref, so it was not read."
  - "The PSBT is passed to PsbtExt::extract from this miniscript branch, and not to the wallet's own extraction, which does not call this check."
evidence: "Test source evidence/check_extract_leaf_versions.rs, run notes in evidence/check_extract_leaf_versions.sh, lock file evidence/check_extract_leaf_versions.Cargo.lock, and full output in evidence/check_extract_leaf_versions.log. The test builds a one-input PSBT whose prevout is a depth-zero P2MR output for a single OP_TRUE leaf, and calls PsbtExt::extract from the pinned branch. It ran inside a container with no network access, a read-only root filesystem and dropped capabilities, with the crate's dependencies downloaded on the host by cargo vendor. Controls: a 0xc0 leaf with control byte 0xc1 extracts. Claim: a 0xc2 leaf with control byte 0xc3, and a 0xc4 leaf with control byte 0xc5, are refused with ControlBlockVerificationError at index 0."
evidence_receipts:
  - claim: "PsbtExt::extract refuses a depth-zero P2MR input whose control byte is 0xc3 or 0xc5, with ControlBlockVerificationError, and extracts an input committing to the same script as a 0xc0 leaf with control byte 0xc1 (control)."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Tested with a one-leaf tree and a single OP_TRUE script; multi-leaf trees and other leaf versions (for example 0xc6) were not run. The test was added to a copy of the pinned crate with the workspace members removed from the manifest of the copy; the pinned tree itself was not changed."
  - claim: "verify_p2mr_commitment accepts only control byte 0xc1 and hashes the leaf as version 0xc0."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Read at the pinned commit; the runner receipt above covers the behaviour."
  - claim: "The pinned node masks the first control byte, lets depth-zero trees succeed, and executes 0xc2 and 0xc4 leaves at depth 1 or more, so the refused inputs are consensus-valid."
    pin_index: 8
    method: "source"
    result: "supports"
    limitations: "Read only; no node was built or run. 0xc4 execution stops once SCRIPT_VERIFY_P2MR_ECC_DISABLED is set. Depth-zero spends of other leaf versions are refused by standard relay policy, so they need a miner to include them."
finder_confidence: 0.75
prior_art: "GRV-034147 (graveyard, this pin) recorded the refusal as no defect because no wallet path calls extract and, it said, mixing both leaf kinds as standard spends does not arise on either network today; the shrincsnet HashCover branch head 7c25529b runs both, and the refused inputs are consensus-valid at every node commit read. Closest finding FND-007687 (claimed low): mr_spend_commitment_check in rust-miniscript-dev rejects valid 0xc0, upgradable and depth-zero P2MR leaves in PSBT extraction, a different refused set (there 0xc0, depth zero and upgradable versions; here 0xc2, 0xc4 and other non-0xc0 versions at any depth). That finding is about another repository's code, with a different accepted set. This draft is about the bdk-hashcover miniscript branch, where 0xc0 and depth zero are accepted and 0xc2, 0xc4 and other upgradable leaf versions are refused. The two findings describe the same function family and should be cross-linked if both are filed. Prior records on this same branch, such as FND-065900 (Mr::new can exhaust the call stack on a deep combine-built chain before its depth check), concern other code; none covers the leaf-version check at extraction."
---

# bdk-hashcover miniscript `extract()` refuses P2MR inputs spent through 0xc2 or 0xc4 leaves that the node accepts

## What the text says

In the miniscript branch of `bdk-hashcover`, `PsbtExt::extract` (`src/psbt/mod.rs` lines 703-724) checks every P2MR input against its control block first. The check, `verify_p2mr_commitment` (`src/descriptor/mr.rs` lines 629-657), accepts only control byte `0xc1`, so only leaf version `0xc0`.

## The issue

An input finalized through a `0xc2` or `0xc4` leaf, with a matching commitment, is refused with `ControlBlockVerificationError`. The node accepts the same input. It only requires the low bit of the control byte, and it hashes the leaf with the masked byte as its version. A test run on the pinned code confirms the refusal, and a `0xc0` control input extracts.

## Does it matter

A little. The check fails closed, no funds are at risk (inferred), and the pinned wallet does not call it. An earlier null-result record found that no wallet path reaches the refusal, and said that mixing both leaf kinds as standard spends did not arise. The shrincsnet HashCover branch, enforced on SHRINCSnet from height 1850, runs both.

## What would fix it

Read the leaf version from the control block, accept any version whose commitment matches, and hash the script with that version. Document which versions the check accepts.

## Words I introduce

None.

---

## Detailed technical analysis

### 1. The commitment check (`PIN-EXT-ext-bdk-hashcover-miniscript`, blob `26423bdf503998c78cc81c722f538729c380d0ab` for `src/descriptor/mr.rs`)

- `P2MR_LEAF_VERSION = 0xc0` and `P2MR_CONTROL_BYTE = 0xc1` (L74-77).
- `verify_p2mr_commitment` (L629-657): requires `first == P2MR_CONTROL_BYTE` (L644), a branch whose length is a multiple of 32 up to `MR_MAX_DEPTH` (L644), hashes the script as `TapScript` (L647), and compares the root (L652). A control block of `[0xc1]` (depth zero) is accepted.

### 2. Finalization and extraction (`PIN-EXT-ext-bdk-hashcover-miniscript`, `src/psbt/finalizer.rs`, blob `03da40bd8f8f53e1800aa24c088d33eddb74cf58`, and `src/psbt/mod.rs`, blob `f6ef8a3ee0c8d2f4f2f8cff948d0d48e801d9021`)

- `mr_spend_commitment_check` (L365-384): for a P2MR output with a script-path witness, returns the result of `verify_p2mr_commitment`.
- `interpreter_inp_check` (L386-410): when the final script sig is empty, returns `ControlBlockVerificationError` on a `false` result (L400-408).
- `interpreter_check` (L305-324): runs `interpreter_inp_check` for every input.
- `PsbtExt::extract` (L703-724): refuses inputs with no final witness or script sig (L711-713), copies the witnesses, and calls `interpreter_check` (L722).
- `finalize_input` (L513-524): returns early for inputs that already have a final witness or script sig.

### 3. The node accepts the refused inputs (`PIN-R4-net-node`, `src/script/interpreter.cpp`, blob `2f3989308d270872db9e1c869b9084d232eb8925`)

- L2264: before the commitment, the only test on the first control byte is that its low bit is set.
- L2265: the leaf hash uses `control[0] & TAPROOT_LEAF_MASK` (`0xfe`) as the leaf version.
- L2270-2276: a depth-zero tree succeeds without being executed (refused only under the discourage-upgradable policy flag).
- L2278-2291: at depth 1 or more, `0xc2` leaves are executed, and `0xc4` leaves unless the P-521 disable flag is set.
- The HashCover branch head `7c25529b` (L2439-2475) applies the same low-bit check and mask, runs `0xc0` leaves once HashCover is enforced (L2445-2452; `src/validation.cpp` L2302-2305), and still runs `0xc2` and `0xc4` (L2462-2475).
- bitcoin-hashcover `p2mr-checkshrincs` `4c336d64` (L2174-2190) applies the same check and mask, and lets every leaf version but `0xc0` succeed unexecuted.

### 4. Run result (`evidence/check_extract_leaf_versions.log`)

- `control 0xc0 (control byte 0xc1)`: extracted.
- `claim 0xc2 (control byte 0xc3)`: `Interpreter: Control block verification failed at index 0`.
- `claim 0xc4 (control byte 0xc5)`: the same error.

### 5. Prior records

GRV-034147 recorded the refusal at this pin as no defect: no wallet path calls `extract`, and mixing both leaf kinds as standard spends was said not to arise on either network today; section 3 shows the HashCover branch head runs both. GRV-032847, its parent record, called the non-`0xc0` refusal deliberate and documented. FND-007687 is the same check in `rust-miniscript-dev`, with a different accepted set. FND-000287 disputes the node's depth-zero exemption, on which the run's depth-zero inputs rely.

### 6. Annex (the task's other part)

Neither side treats a trailing annex as part of the control block. `mr_spend_commitment_check` drops a last item starting `0x50` when there are 3 or more items (`src/psbt/finalizer.rs` L372-375). The node drops it when there are 2 or more items and refuses exactly 2 (`src/script/interpreter.cpp` L2247-2253 at `PIN-R4-net-node`). With 2 items both refuse: the library reads the `0x50` item as a control block and fails the `0xc1` test at `src/descriptor/mr.rs` L644. FND-065900, on this same branch, is about `Mr::new` exhausting the call stack on a deep chain before its depth check. Neither covers the leaf-version check at extraction.

## Method

Container run of the pinned miniscript branch, with a unit test in a copy of the crate, plus static reading of the pinned lines and of the node's P2MR branch at three commits (nothing on the node side was built or run). The container had no network access, a read-only root filesystem and dropped capabilities. The crate's dependencies were downloaded with `cargo vendor` on the host and not built there.
