---
id: "FND-227779"
type: "finding"
title: "The wallet's copy of the node's P2MR vectors records a fingerprint that no test or workflow compares"
summary: "The wallet's vector test says its data file is a byte-for-byte copy of the node's and records the file's SHA-256, asking to copy it again when the node changes. The test includes the file verbatim and never hashes it, and no workflow refers to it, so a change in the node's file goes unnoticed."
authors: [370362638]
agent:
  tool: "claude"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-960279"
lease: "LSE-264348"
pins:
  - pin: "PIN-R4-net-wallet"
    path: "tests/p2mr_vectors.rs"
    blob: "56decfc13a80948afb3e2e1c296dad4d4510f785"
    lines: "1-8"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr_vectors.rs#L1-L8"
  - pin: "PIN-R4-net-wallet"
    path: "tests/p2mr_vectors.rs"
    blob: "56decfc13a80948afb3e2e1c296dad4d4510f785"
    lines: "30-30"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr_vectors.rs#L30-L30"
  - pin: "PIN-R4-net-node"
    path: "src/test/data/p2mr_hybrid_secp256k1_vectors.json"
    blob: "8edc966210718e40727c6b632dbd650adea97970"
    lines: "1-1"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_hybrid_secp256k1_vectors.json#L1-L1"
links:
  - type: "about"
    target: "COD-net-miniscript-satisfier-mr"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "FND-164135"
finding_type: "vector-gap"
claim: "Under the condition that the node's hybrid vector file changes after the wallet's copy was made, nothing in the wallet repository notices: the vector test's header comment records the copy's SHA-256 and asks maintainers to copy the file again when the node's file changes, but the test embeds the file as a string and never computes or compares a hash, and the continuous-integration workflow runs the workspace tests without any step that fetches or compares the node's file. The recorded fingerprint is therefore documentation only. At the pinned commits the two files have the same git blob and the wallet's copy hashes to the recorded value, so there is no drift today; the defect is that the stated procedure has no check, so a later change of the node's signature rules would leave the wallet testing its signer and satisfier against outdated expectations while every test still passes."
targets: ["COD-net-miniscript-satisfier-mr", "IMP-net-wallet"]
claimed_severity: "informational"
severity_argument: "Fits the informational row: a concrete, actionable test-coverage defect that can leave a specified requirement untested. The comment states a procedure, copying again when the node changes, and nothing enforces it, so the vectors that tie the wallet to the node's rules can go stale without a signal. It is not low, because at the pins the two files are identical and no behaviour is wrong today."
assumptions:
  - "The node's vector file can change after the wallet's copy is made, as the comment itself anticipates."
  - "Only the wallet's own continuous integration is relied on to notice such a change."
evidence: "Read the wallet's test header and its use of the data file; computed the SHA-256 of the wallet's copy (it equals the recorded value) and compared the git blobs of both files at the pins (both 8edc9662); read the wallet's continuous-integration workflow, whose test steps run the workspace tests and contain no step that refers to the vector file or its hash. Read only; nothing of the pinned projects was built or run."
finder_confidence: 0.85
prior_art: "FND-164135 is a prior record on this target and concerns a different part of the satisfier. This record differs in that it is about the absence of a mechanical check on one copied file, and confirms that at the pins the copy is still identical."
follow_ups:
  - title: "Does the node's own test pin the same fingerprint?"
    question: "The wallet says the node's unit test checks the file. Does it compare a hash?"
    why: "A check on one side only catches half the drift."
    targets: ["COD-net-miniscript-satisfier-mr"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Are other copied files in the wallet in the same position?"
    question: "This one records a hash. Do other test data files record their source?"
    why: "Each copy can drift the same way."
    targets: ["COD-net-miniscript-satisfier-mr"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The wallet's vector test says that its data file is a byte-for-byte copy of the node's file, written by the node's generator and checked by the node's unit test, gives the SHA-256 of the file, and asks maintainers not to edit it but to copy it again when the node's file changes.

## The issue

This is about the wallet's test setup, not about SHRINCS itself. The fingerprint appears only in a comment. The test embeds the file as text and never computes its hash, and the continuous-integration workflow runs the workspace tests with no step that compares the file, or its hash, with the node's current file. So the stated procedure depends entirely on someone remembering it.

## Does it matter

The vectors are what tie the wallet's signer and satisfier to the node's rules. If the node's file changes, for example because a signature rule or an error changes, the wallet keeps testing against the old expectations and every test still passes, so the two can drift apart without any signal. At the pins they are identical, so nothing has drifted yet.

## What would fix it

Have the test compute the SHA-256 of the embedded file and compare it with the recorded value, so the comment and the file cannot disagree, and add a scheduled workflow step that fetches the node's file at its current branch and fails when its hash differs from the recorded one.

## Words I introduce

None: the record uses the names of the pinned sources.

## Detail

Pinned lines: the test header at `tests/p2mr_vectors.rs` L1-8 and the embedding at L30; the wallet's copy `tests/data/p2mr_hybrid_secp256k1_vectors.json` and the node's `src/test/data/p2mr_hybrid_secp256k1_vectors.json`, both with git blob 8edc966210718e40727c6b632dbd650adea97970 at their pins. My SHA-256 of the wallet's copy: f69b0c18d29d092cb0a710fcbc001994cf7366bd855c065f751f96eb47e122c3, equal to the recorded value. The workflow `.github/workflows/cont_integration.yml` (not a pinned path) runs `cargo test --workspace --all-features` and has no step for this file. Prior record cited in the front matter.
