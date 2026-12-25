---
id: "FND-205290"
type: "finding"
title: "No bitcoind test parses or spends an mr() descriptor, and wrong leaf scripts pass the library's own tests"
summary: "No test under bitcoind-tests parses, funds or spends an mr() descriptor. Seven trial edits that make its leaf script or leaf hash differ from the documented one pass all 137 library unit tests; comparison with node vectors catches each. The unedited parser agrees with those vectors."
authors: [281766453]
agent:
  tool: "claude-code"
  model: "claude-opus-5-6"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents: [{model: "claude-fable-5-2", tool: "claude-code", role: "secondary-review"}]
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-957922"
lease: "LSE-240493"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational: a test-coverage gap with no wrong output today. At the cited commits all 24 leaf comparisons agree with the node's vectors, and so does the one whole descriptor those vectors allow. Same level as the accepted test-gap records FND-001371 and FND-109273."
claim: "At shrincsnet/rust-miniscript-dev commit 5365f5e14b8cd98ed564e226441faf93ed03565c, no test under bitcoind-tests parses an mr() string, derives its address, funds it or spends it; mr() text is parsed only by the unit tests in src/descriptor/mr.rs, which take no expected script, leaf hash, Merkle root or address from the node. Seven separate trial edits, each giving a leaf script or leaf hash that differs from the documented one, leave all 137 library unit tests passing."
targets:
  - "COD-net-miniscript-descriptor-mr-parse"
assumptions:
  - "The node's published vectors at shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a state what that node accepts. Their commitments were recomputed; their signatures were not verified and no node was run."
  - "The edits are hypothetical regressions chosen by the finder. None of them is present in the cited commit. Their effect on a spend is derived from the node's source, not from a spend."
evidence: "Source reading of the whole repository tree at the cited commit, plus a clean-room harness run in a sandbox without network. Unedited library: 24/24 leaf comparisons with node vectors agree, one whole descriptor agrees with all 8 hybrid vectors, 31/31 descriptors agree with an independent model, 2/2 negative controls behave. Edited library: 7 of 7 script or leaf-hash edits pass 137/137 library unit tests and fail the vector comparison; 3 of 3 control edits are caught by the library tests. Tables and method are in the body. No node was started and no transaction was made."
finder_confidence: 0.95
prior_art: "FND-001371 (accepted, informational) reports that the integration job skips the bitcoind-tests package; this record covers what that package would test if it ran. FND-185678 (in review) reports that no test fixes the shrincs() type byte and that bdk-dev's vector file holds only the 0x07 and 98-byte key forms; edit E1 here repeats that case and E2 to E7 are additional. Its summary and the title of FND-001371 were available when this was written, not the full text of either. FND-177588 confirms the parse and Display round trip from the same unit tests; this record shows what a round trip cannot detect. GRV-130872 traces the key and depth limits and does not compare output with the node. MCP duplicate_check was not run by the finder."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "bitcoind-tests/tests/test_desc.rs"
    blob: "26b7cddebacd5f7949214baeada0baeba174959f"
    lines: "211-244"
    symbol: "test_desc_satisfy: non-tr match, Descriptor::Mr arm at 243"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/bitcoind-tests/tests/test_desc.rs#L211-L244"
  - pin: "PIN-R4-net-miniscript"
    path: "bitcoind-tests/tests/test_desc.rs"
    blob: "26b7cddebacd5f7949214baeada0baeba174959f"
    lines: "329-419"
    symbol: "test_descs and test_satisfy: every descriptor string the file tests"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/bitcoind-tests/tests/test_desc.rs#L329-L419"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "1000-1018"
    symbol: "Descriptor::from_str"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L1000-L1018"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1147-1781"
    symbol: "mod tests: the eight unit tests of mr()"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1147-L1781"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "599-619"
    symbol: "MrLeaf::encode and MrLeaf::leaf_hash"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L599-L619"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-parse"
  - type: "cites"
    target: "FND-001371"
    note: "That record: the integration job skips bitcoind-tests. This record: the package has no mr() case even when it is run."
  - type: "cites"
    target: "FND-185678"
    note: "That record: the shrincs() type byte is not fixed by a test. It also notes that the wallet's vector file has only the 0x07 and 98-byte forms. This record repeats the type byte as edit E1 and adds six edits, a comparison with node vectors and the integration-test answer."
  - type: "cites"
    target: "FND-177588"
    note: "That record confirms the text round trip. This record shows that a round trip does not detect a wrong script or leaf hash."
  - type: "cites"
    target: "GRV-130872"
    note: "That record covers key and depth limits on the same parse path. This record covers agreement of the parsed output with the node."
evidence_receipts:
  - claim: "test_desc.rs passes no mr() string to test_desc_satisfy, and its Descriptor::Mr arm at line 243 is unreachable!()."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading. The other files of bitcoind-tests are not on the pin's path list; they were read at the same commit and are cited by blob in the body."
  - claim: "At the cited commit, mr() text gives the script, leaf version, leaf hash and scriptPubKey of the node's vectors: 24/24 leaf comparisons, and one whole descriptor against 8 vectors."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "Compared with published vectors, not a running node. The 8 hybrid vectors share one two-leaf descriptor, and 4 of them hold a signature the node rejects. Vector signatures were not verified."
  - claim: "Seven separate edits to leaf script or leaf hash construction leave all 137 library unit tests passing; three control edits do not."
    pin_index: 3
    method: "runner"
    result: "supports"
    limitations: "Default features and cargo test --lib only. The edits are examples chosen by the finder, not a complete mutation run, and none exists in the cited commit."
follow_ups:
  - title: "Does the wallet's ignored P2MR regtest test pass against the prototype node, and which mr() forms does it miss?"
    question: "In bdk-dev, tests/p2mr_regtest.rs is marked ignored and needs a fresh regtest node of the P2MR branch. When run against the prototype node, does it pass, and do mr() descriptors with shrincs(S), hybrid(S,P) and multi_mr leaves, and with trees deeper than one branch, also fund and spend when added to it?"
    why: "It is the only test found that parses an mr() string, funds its address on a node that enforces P2MR and spends it, but no automated job runs it and it covers three of the five key forms and no multi_mr leaf."
    targets: ["COD-net-miniscript-descriptor-mr-parse"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The library `rust-miniscript-dev` parses `mr()` descriptors in `src/descriptor/mr.rs`. Its `bitcoind-tests` package
funds and spends descriptors on a real node. In `bitcoind-tests/tests/test_desc.rs`, line 243, the `mr()` case is
`unreachable!("the tests have no Mr descriptors")`.

## The issue

This is about the descriptor library, not SHRINCS itself. That message is accurate: no test in that package parses,
funds or spends an `mr()` descriptor. Only the unit tests in `mr.rs` parse one, and they take no expected script,
leaf hash, root or address from the node. Seven trial edits, each giving a leaf script or leaf hash that
differs from the documented one, passed all 137 library unit tests.

## Does it matter

Nothing is wrong today: the unedited parser matched every node test vector it was compared with. The risk is a later
change. Under the node's rules, an unnoticed error of this kind could leave coins stuck, let anyone spend them, or give
an address that other software would not derive from the same text. The wallet `bdk-dev` has a node test for some `mr()` forms, but it is ignored by default.

## What would fix it

Copy the node's P2MR test vectors into the library and compare the parsed leaf script, leaf hash, root and address with
them in a normal unit test. Separately, add an `mr()` case to `bitcoind-tests` that runs against a node with P2MR active.

## Words I introduce

- Trial edit: a deliberate change to a private copy of `mr.rs`, made to see whether a test notices it.
- Documented one: the leaf script or leaf hash that the comments at the top of `mr.rs` and the node's P2MR document give.
- Node test vector: an example output and spend published with the prototype node, with the result the node expects.

## Answer to each part of the question

Commit `5365f5e14b8cd98ed564e226441faf93ed03565c` of `shrincsnet/rust-miniscript-dev` throughout, unless another
repository is named.

**Does any test under `bitcoind-tests` parse an `mr()` string, derive its address, fund it on a node that enforces P2MR
and spend it? No.** The package has two test files.

| File | Blob | Descriptors it uses |
|---|---|---|
| `bitcoind-tests/tests/test_desc.rs` | `26b7cddebacd5f7949214baeada0baeba174959f` | `tr`, `wsh`, `wpkh`, `pkh` and `sh` strings, lines 329-412 |
| `bitcoind-tests/tests/test_cpp.rs` | `0e06fd8107ece5928618a1f983555e93238aec43` | `wsh` only, built from 34 miniscripts in `tests/data/random_ms.txt` |

The strings `mr(` and `p2mr` occur nowhere in the package's text files. `parse_test_desc` in
`bitcoind-tests/tests/setup/test_util.rs` (blob `ffffe661cc1641acb5af9d5f51d4e59163f060c0`) does call
`Descriptor::from_str`, so an `mr()` string would reach `Mr::from_str` through lines 1008-1009 of
`src/descriptor/mod.rs`. No caller passes one. By reading, if one did, `test_desc_satisfy` would stop at line 243.

Two further conditions would block such a test:

- `setup/mod.rs` (blob `294b564ca662eed597d7085c6c49c7b8459b6504`) starts the bundled `bitcoind-tests/bin/bitcoind`
  (blob `39d71939aa73a330573ef1429b97c41e162a7ccb`) unless `BITCOIND_EXE` is set. A search of that binary's strings
  finds neither `p2mr` nor `shrincs`, so it does not appear to be the prototype node. It was not executed.
- `contrib/integration_test.sh` (blob `75d948ebc24276a0954beb3703ceae1bc64e525f`) runs plain `cargo test` at the
  repository root. `cargo metadata` lists only the root package as a default member, so that command does not select
  `bitcoind-tests`. This agrees with the title of FND-001371.

**Is the parse and Display path checked only by the unit tests in `mr.rs`? Within this repository, yes.** No other file
in `tests`, `examples` or `fuzz` contains `mr(`. The generic descriptor fuzz targets could produce such a string by
chance, but they have no node result to compare with.

**Do those unit tests compare the crate with itself? Mostly, with some fixed bytes.** The round-trip checks, the
`parse_script` checks and the root "computed by hand" at lines 1273-1276 all use the crate's own output. The tests do
fix some bytes as literals: control bytes `0xc3` and `0xc5` (lines 1305-1306), the output prefix `0x52 0x20` (line 1278),
the `0x07` type byte (lines 1432, 1438 and 1445) and the part order of the `0x07` and 98-byte keys (lines 1438-1441 and
1468-1469). A wrong leaf version in the control byte is therefore caught, which narrows the concern in the question.

**Is there an end-to-end test elsewhere? Yes, in part.** In `shrincsnet/bdk-dev` at commit
`88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `tests/p2mr_regtest.rs` (blob `7468687ee416dae94a2fc656b3147955fb796af4`)
creates a wallet from an `mr()` string, funds its address on a regtest node of the P2MR branch and spends it, lines
203-327. Its limits:

- It is marked `#[ignore]` at line 204, and no workflow or `justfile` recipe in that repository runs ignored tests.
- It covers the three-part `hybrid(S,P,X)`, `p521(P,X)` and `p521(P)` in two-leaf trees. It has no `shrincs(S)`, no
  two-part `hybrid(S,P)`, no `multi_mr` and no deeper tree.
- The wallet takes the library from the moving branch `p2mr`, not from a fixed commit.

The same repository's `tests/p2mr_vectors.rs` (blob `56decfc13a80948afb3e2e1c296dad4d4510f785`) runs by default and uses
the node's hybrid vectors, but starts from script bytes, not from an `mr()` string.

## Harness and results

The harness is the finder's own code: a standard-library Python model of the node's rules and a small Rust program that
prints what the library derives from a string. The pinned library and its locked dependencies were compiled and run in a
`bubblewrap` sandbox with no network. Python never executed downloaded code; it only read the JSON vectors.

Node inputs, from `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`:

- `src/test/data/p2mr_script_vectors.json`, blob `4e357b50574dc2e5c053ace195c1c0aa7d616b5c`, 152 vectors
- `src/test/data/p2mr_hybrid_secp256k1_vectors.json`, blob `8edc966210718e40727c6b632dbd650adea97970`, 8 vectors
- `doc/p2mr-pqc.md`, blob `3b020bd70810c933a4b8315e2915e1bd0ffa10ea`, for the rules of the model

The model recomputed the output commitment of all 46 script vectors that the node expects to succeed.

**A. Unedited library.** Expected values never came from the library.

| Check | Expected | Observed |
|---|---|---|
| 1. Leaf text gives the node's script, leaf version, leaf hash and, with the vector's branch, scriptPubKey | 24 | 24 agree |
| 2. One whole `mr()` string gives the scriptPubKey, leaf script, leaf hash and control block of every hybrid vector | 8 | 8 agree |
| 3. Whole `mr()` string gives the model's scriptPubKey, regtest address and every leaf; five key forms, `multi_mr`, depth 1 to 3 | 31 | 31 agree |
| 4. Negative controls: a changed key moves the output to the model's new value; a one-leaf tree is refused with the single-leaf error | 2 | 2 as expected |

Check 1 uses the 24 successful vectors whose leaf fits `pk_mr` or `multi_mr`: 9 distinct leaves, all five key forms. The
shared tree in that file also holds leaves that `mr()` cannot express, so it cannot be written as one descriptor. The 8
vectors of check 2 all use one descriptor, `mr({pk_mr(hybrid(S,P,X)),pk_mr(p521(P,X))})`. The node rejects 4 of them, for
their signatures and not for their commitment. Refusing a one-leaf tree is the library's rule: the node lets anyone spend
one.

**B. Edited library.** Each row is one edit to a private copy of `mr.rs`. The library column is
`cargo test --offline --locked --lib` with default features. The last two are checks 1 and 2 above.

| Edit | Library tests | Check 1 | Check 2 |
|---|---|---|---|
| None | 137 pass | 24/24 | 8/8 |
| E1. `shrincs()` type byte `0x01` to `0x11` | 137 pass | 14/24 | 8/8 |
| E2. Two-part `hybrid()` type byte `0x03` to `0x13` | 137 pass | 18/24 | 8/8 |
| E3. Two-part `hybrid()` writes and reads P-521 before SHRINCS | 137 pass | 18/24 | 8/8 |
| E4. `OP_CHECKSIGVERIFY` in place of `OP_CHECKSIG` | 137 pass | 0/24 | 0/8 |
| E5. `OP_NUMNOTEQUAL` in place of `OP_NUMEQUAL` | 137 pass | 18/24 | 8/8 |
| E6. Leaf hash uses version `0xc0`; control byte unchanged | 137 pass | 0/24 | 0/8 |
| E7. `multi_mr` writes and reads its keys in reverse order | 137 pass | 18/24 | 8/8 |
| Control K1. Leaf versions `0xc2` and `0xc4` swapped | 2 fail | 0/24 | 0/8 |
| Control K2. Three-part `hybrid()` type byte `0x07` to `0x17` | 1 fails | 18/24 | 0/8 |
| Control K3. Witness version 3 in place of 2 | 4 fail | 24/24 | 0/8 |

What each edit would mean for a spend, read from `src/script/interpreter.cpp` (blob
`2f3989308d270872db9e1c869b9084d232eb8925`) and `doc/p2mr-pqc.md`, not tested by spending:

- E1 and E2: the node sees an unknown key type, so any non-empty signature passes the check (lines 443-452).
- E3: the node splits the key at the wrong place, so the intended signatures do not verify.
- E4: the library's own witness fails the script.
- E5: the script accepts a number of signatures other than `k`.
- E6: the root computed from the control byte differs from the output, so the spend fails (lines 2265-2268).
- E7: the node has no rule for key order, and the same signers can still spend. Only the documented order is broken, so
  other software would derive a different address from the same text.

E1 and E2 pass the unit tests because those compare the byte with the crate's own constant (lines 1184 and 1196). E3, E4,
E5 and E7 pass because the tests write and read a script with the same code. E6 passes because no test fixes a leaf hash.
The controls fail because they touch a byte the tests fix as a literal. K3 passes check 1 because that check does not use the
library's output script.

Check 2 uses the same vector file that `bdk-dev` copies. Five of the seven edits leave it at 8/8, which agrees with the
remark in FND-185678 that this file holds only two key forms. That file alone would not cover the gap; `p2mr_script_vectors.json` is the file that catches all seven.

## What was not checked

- No node was built or started, no address was funded and no transaction was made. Agreement with the node rests on its
  published vectors.
- The signatures inside the vectors were not verified, and neither were satisfaction or PSBT finalisation.
- `bitcoind-tests` and the `bdk-dev` tests were read, not run.
- The edits are examples. They do not measure what share of possible errors the unit tests would catch.
- The library's other test target, `tests/bip-174.rs`, contains no `mr(` text. It ran on the unedited library, where it
  has 0 tests under default features, and was not rerun for each edit. Documentation tests were not run.

## Relation to prior records

- FND-001371 concerns whether the integration package runs. This record concerns what it contains. Both need fixing
  before an `mr()` spend is tested automatically.
- FND-185678 covers the `shrincs()` type byte, which is E1 here, and the two key forms of the wallet's vector file. E2 to
  E7 extend it to the hybrid type byte, part order,
  opcodes, leaf hash version and key order.
- FND-177588 confirms the text round trip at lines 1257-1259 of `mr.rs`. E1 to E7 all keep that round trip intact.
- GRV-130872 shows that parsed descriptors stay within the key and depth limits. It does not compare them with the node.

The full text of FND-001371 and FND-185678 could not be read when this was written, because the public file host was
rate-limiting requests. The comparison uses the summary of FND-185678, the title of FND-001371 and their recorded states.
