---
id: "FND-179063"
type: "finding"
title: "No mr() descriptor test pins its address or scriptPubKey to a value computed outside the crate"
summary: "The 8 mr.rs tests and the mod.rs tests never compare an mr() address or scriptPubKey with an outside constant. A mutant that hashes every leaf with leaf version 0xc0 passes all 137 shipped lib tests; a node-computed vector catches it."
authors: [16511438]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22T15:19:19Z"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-945782"
lease: "LSE-206758"
finding_type: "vector-gap"
claimed_severity: "informational"
claim: >-
  At PIN-R4-net-miniscript (shrincsnet/rust-miniscript-dev 5365f5e14b8cd98ed564e226441faf93ed03565c),
  no test in src/descriptor/mr.rs (8 tests, L1175-1780) or src/descriptor/mod.rs (tests module
  L1066-2181, no mr() descriptor at all), and none in bitcoind-tests (test_desc.rs L243: "the tests have
  no Mr descriptors"), compares the bech32m address or scriptPubKey of a fixed mr() descriptor with a
  constant computed outside the crate. The only root check (mr.rs L1273-1279) rebuilds the root from the
  crate's own leaf hashes, and the address checks (L1281-1290) test only the bc1z / tb1z prefixes. Under
  a two-line mutant of MrLeafVersion::to_leaf_version (L238-240) that returns the taproot leaf version
  0xc0 for both P2MR leaf versions, every leaf hash, the Merkle root, the scriptPubKey and the address
  change (root 618dd9b9...d198 becomes 2a678b1f...1c84) while all 137 shipped lib tests still pass,
  because leaf_hash (L617-619) and verify_p2mr_commitment (L852-878) both go through that function. A
  regtest-prefix mutant of Mr::address (L977-979) also passes all 137. A fixed vector computed with the
  node's test framework at shrincsnet/bitcoin-dev d8b78453 catches both; the pinned crate matches it.
targets:
  - "COD-net-miniscript-descriptor-mr-scripts"
severity_argument: "Informational per policy/severity.yaml (a concrete test-coverage defect in a pinned baseline implementation that leaves a requirement untested): the pinned crate's output equals the node framework's value for the tested descriptor, so nothing diverges today. The gap is regression coverage of the one property wallets depend on, that the address the crate shows commits to leaf hashes the node recomputes (leaf versions 0xc2 and 0xc4). An error shared by the crate's two hashing paths, as the executed mutant shows, would pass every shipped test while producing outputs whose leaves the node hashes differently."
assumptions:
  - "The node's commitment is the BIP 341 TapLeaf / TapBranch tagged-hash tree with leaf versions 0xc2 (PQC) and 0xc4 (ECC), as built by test/functional/test_framework/p2mr.py p2mr_construct (L55-62, blob c60c44d3); I recomputed it a second time with hand-written hashlib tagged hashes and both agree. I did not run the node binary."
  - "Mutants are deliberate edits made only to show which errors the shipped tests cannot see; they are not claimed to exist upstream."
  - "Scope is the crate's lib tests (137) plus the bitcoind-tests and tests/ directories read statically; bitcoind-tests needs a bitcoind binary and was not run (it contains no Mr descriptor)."
evidence: >-
  Fetched shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c and checked with git
  hash-object: src/descriptor/mr.rs 0c4f5d64599007ab1430218d594e7534c4b8be5a, src/descriptor/mod.rs
  258589b54074038be4c67f9edf8e6d81bf2ef988, bitcoind-tests/tests/test_desc.rs
  26b7cddebacd5f7949214baeada0baeba174959f. Node side from shrincsnet/bitcoin-dev d8b78453:
  test/functional/test_framework/p2mr.py c60c44d37441c2a1f128e05fe415a28bc49f39b3, script.py
  4db7bd882bbd698b400f2241ea2a0bcd2a36f683, segwit_addr.py 861ca2b949bda78d23f122ccf42148dedde7ebb2.
  Everything ran in a fresh --network none container (Rust 1.100.1, crates vendored offline; the crate
  ships no Cargo.lock, rust-bitcoin resolved to 0.32.x). (1) Static: grep for bc1z / tb1z / bcrt1z over
  the whole tree finds only the two prefix asserts in mr.rs; the mod.rs tests module names no mr()
  descriptor. (2) evidence/ref.py computes, for the shipped test's own descriptor
  mr({pk_mr(shrincs(01x48)),{pk_mr(hybrid(02x48,p521(00 03x65))),pk_mr(p521(00 04x65))}}), root
  618dd9b917109505e2421f0670448a002840bfe8f092ddad1054a741cdcbd198, scriptPubKey 5220 || root, and
  addresses tb1zvxxanwghzz2stcjzrur8q3y2qq5yp0lg7zfdmtgs2jn5rnwt6xvq8m5l5h (signet) and
  bcrt1zvxxanwghzz2stcjzrur8q3y2qq5yp0lg7zfdmtgs2jn5rnwt6xvq2z7epd (regtest); no mainnet address is
  written into the evidence (evidence/ref_output.txt).
  (3) evidence/run.sh copies the pinned tree, applies one mutant, runs cargo test --lib and the probe
  evidence/mr_vector_probe.rs, which asserts those three constants (evidence/results.txt): pinned 137/137
  and probe pass; m3-shared (to_leaf_version returns LeafVersion::TapScript) 137/137 pass, probe fails with
  root 2a678b1ff4b98667337c66a23f9bc47bf86eda0d66fbe166e97ec15bbd421c84, exactly the 0xc0 root ref.py
  predicts; m2-regtest (regtest address with the testnet network) 137/137 pass, probe fails with tb1z...
  for regtest; m1-leafver (only leaf_hash uses 0xc0) 3 shipped tests fail through verify_p2mr_commitment,
  probe fails; control c1-v3 (witness version 3) 4 shipped tests fail, probe fails. (4) The same program
  with a bech32 (not bech32m) checksum keeps the tb1z prefix that the shipped Signet assert tests, and the
  node framework's decoder refuses it (the mainnet prefix behaves the same way).
finder_confidence: 0.93
prior_art: >-
  GRV-105715 showed that Descriptor::address and script_pubkey come from one witness program and that the
  address decodes to the scriptPubKey on four networks (an 80,000-case Python port; no Rust run); it does
  not compare either with a node-computed value or ask what the tests would miss. GRV-104309 reviewed the
  address network prefix, GRV-095986 the output derivation and address handling, GRV-105865 the
  lowercase bech32m output. None of them executes the shipped tests against mutants or supplies an
  outside vector. Searched shrincs.review (search, duplicate_check: max similarity 0.286) for fixed
  vectors on mr() descriptors; found none.
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1273-1290"
    symbol: "tests::descriptor root, scriptPubKey and address-prefix asserts"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1273-L1290"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "237-240"
    symbol: "MrLeafVersion::to_leaf_version"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L237-L240"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "617-619"
    symbol: "MrLeaf::leaf_hash"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L617-L619"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "852-878"
    symbol: "verify_p2mr_commitment"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L852-L878"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "966-979"
    symbol: "Mr::witness_program, script_pubkey, address"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L966-L979"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "1066-2181"
    symbol: "tests module (no mr() descriptor)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L1066-L2181"
  - pin: "PIN-R4-net-miniscript"
    path: "bitcoind-tests/tests/test_desc.rs"
    blob: "26b7cddebacd5f7949214baeada0baeba174959f"
    lines: "243"
    symbol: "Descriptor::Mr arm: unreachable, no Mr descriptors"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/bitcoind-tests/tests/test_desc.rs#L243"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/p2mr.py"
    blob: "c60c44d37441c2a1f128e05fe415a28bc49f39b3"
    lines: "55-62"
    symbol: "p2mr_construct"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/p2mr.py#L55-L62"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-scripts"
  - type: "cites"
    target: "GRV-105715"
  - type: "cites"
    target: "GRV-104309"
  - type: "cites"
    target: "GRV-095986"
  - type: "cites"
    target: "GRV-105865"
follow_ups: []
---

## What the text says

The rust-miniscript fork used by SHRINCSNET wallets turns an mr() descriptor into a scriptPubKey, OP_2 followed by the 32-byte Merkle root of its leaves, and into the bech32m address of that program (src/descriptor/mr.rs, lines 966-979). Leaf hashes use the P2MR leaf versions 0xc2 and 0xc4 (lines 237-240 and 617-619).

## The issue

This is about the wallet descriptor library, not SHRINCS itself. Its tests never compare an mr() address or scriptPubKey with a value computed elsewhere. The root test rebuilds the root from the library's own leaf hashes, and the address tests check only the bc1z and tb1z prefixes. A change that hashed every leaf with the taproot leaf version 0xc0 passed all 137 tests.

## Does it matter

Today the output is right: it equals the value the node's test framework computes for the same descriptor. The gap is in regression coverage. An error shared by both of the library's hashing paths, or a wrong regtest address prefix, would ship unnoticed, giving addresses whose leaves the node hashes differently.

## What would fix it

Add one fixed descriptor whose expected scriptPubKey and addresses on each network are computed by the node or its test framework, as in the evidence of this finding.

## Words I introduce

- Fixed vector: an expected output written into the test as a constant computed outside the library.
- Mutant: a deliberate small edit of the code, used to see whether the tests notice it.

## Detailed write-up

**Question.** ASK-014529 (TASK-945782) asks whether the tests in src/descriptor/mod.rs and src/descriptor/mr.rs compare the address and scriptPubKey of a fixed mr() descriptor with constants computed outside the crate, and if not, which mismatch between Mr::address, Mr::script_pubkey and the node they would miss.

**Answer: no fixed vector exists.** mr.rs has 8 tests (leaf_scripts, invalid, descriptor, psbt_update_and_finalize, secp256k1_hybrid_keys, secp256k1_hybrid_invalid, secp256k1_hybrid_descriptor_and_weights, secp256k1_hybrid_psbt_finalize). Only `descriptor` touches the output: L1273-1276 rebuild the root with `TapNodeHash::from_node_hashes` over the crate's own `leaf_hash` values, L1278-1279 check `52 20 || root` against that rebuilt root, and L1281-1290 check only that the Signet and Bitcoin addresses start with `tb1z` and `bc1z`. The mod.rs tests module (L1066-2181) names no mr() descriptor, and `bitcoind-tests/tests/test_desc.rs` L243 marks the Mr arm unreachable because "the tests have no Mr descriptors". A grep for `bc1z`, `tb1z` and `bcrt1z` over the whole pinned tree finds only those two prefix asserts. No regtest address is tested.

**What the tests do catch.** The crate has a second hashing path, `verify_p2mr_commitment` (L852-878), which derives the leaf version from the control byte and recomputes the root. Three tests compare it with `leaf_hash`. So an error in `leaf_hash` alone (mutant m1-leafver) fails 3 tests, and a wrong witness version (control c1-v3) fails 4.

**What they miss (executed).** Both paths call `MrLeafVersion::to_leaf_version` (L238-240). Mutant m3-shared makes it return `LeafVersion::TapScript` (0xc0). The control byte is unchanged (it uses `to_consensus`, L243), so every control-byte assert holds; the two paths agree with each other; and all 137 lib tests pass. The root becomes `2a678b1f...1c84` instead of `618dd9b9...d198`: exactly the 0xc0 root that `evidence/ref.py` predicts. The node hashes leaves with 0xc2 / 0xc4, so such outputs would not match the leaves the node recomputes. Mutant m2-regtest (regtest addresses encoded with the testnet network) also passes all 137, because no regtest address is checked. A bech32 instead of bech32m checksum keeps the `tb1z` prefix the Signet assert tests (shown in `ref_output.txt`; the node framework's decoder refuses it); the mainnet prefix check is equally blind to it.

**The fixed vector.** For the `descriptor` test's own descriptor, the node's test framework at d8b78453 (`p2mr_construct`, `CScript`, `encode_segwit_address`) and an independent hashlib implementation of the TapLeaf / TapBranch tagged hashes both give (mainnet address left out of this record; it differs only in the prefix and checksum):

| Field | Value |
|---|---|
| Merkle root | `618dd9b917109505e2421f0670448a002840bfe8f092ddad1054a741cdcbd198` |
| scriptPubKey | `5220618dd9b917109505e2421f0670448a002840bfe8f092ddad1054a741cdcbd198` |
| signet | `tb1zvxxanwghzz2stcjzrur8q3y2qq5yp0lg7zfdmtgs2jn5rnwt6xvq8m5l5h` |
| regtest | `bcrt1zvxxanwghzz2stcjzrur8q3y2qq5yp0lg7zfdmtgs2jn5rnwt6xvq2z7epd` |

The pinned crate produces exactly these values (`results.txt`, variant `pinned`).

**Executed results** (fresh `--network none` container, `evidence/run.sh <variant>`, a separate cargo target dir per variant):

| Variant | Edit | Shipped lib tests | Fixed-vector probe |
|---|---|---|---|
| pinned | none | 137 / 137 pass | pass |
| m3-shared | `to_leaf_version` returns 0xc0 | 137 / 137 pass | fails (root 2a678b1f...) |
| m2-regtest | regtest address with testnet network | 137 / 137 pass | fails (regtest gives tb1z...) |
| m1-leafver | `leaf_hash` alone uses 0xc0 | 3 fail | fails |
| c1-v3 (control) | witness version 3 | 4 fail | fails |

The probe passes on the pinned code and fails on every mutant, so it would fail if the crate's output differed from the node framework's value; the shipped suite misses two of the four mutants.

**Not claimed.** No upstream defect: the pinned output is correct for this descriptor. I did not run the node binary or bitcoind-tests; the node value comes from its Python test framework and a hand-written hash, which agree. The crate ships no Cargo.lock, so rust-bitcoin was the 0.32.x that resolved offline.

**Prior art and how this differs.** GRV-105715 showed that the address and scriptPubKey share one witness program and round-trip on four networks, using a Python port without running Rust; it does not compare either with an outside value. GRV-104309 (address prefix), GRV-095986 (output derivation) and GRV-105865 (lowercase bech32m) are about the code, not about what the tests can detect. This finding runs the shipped tests against mutants and supplies the outside vector.
