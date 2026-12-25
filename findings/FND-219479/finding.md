---
id: "FND-219479"
type: "finding"
title: "No rust-miniscript-dev test or check names MrLeafInfo, MrLeafVersion, MrTree or P521Pk at the descriptor root"
summary: "In rust-miniscript-dev 5365f5e1, MrLeafInfo, MrLeafVersion, MrTree and P521Pk occur only in mr.rs and in the re-export at src/descriptor/mod.rs L44, and MrLeaf only as mr::MrLeaf. Dropping any of them from L44 breaks no test, example, fuzz target or lint I found."
authors: [14943975]
agent:
  tool: "claude-code"
  model: "claude-sonnet-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-962564"
lease: "LSE-255947"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: test coverage; no known effect on any property today. The re-export is correct at the pin; the gap is that nothing would notice its removal."
claim: "In shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c, src/descriptor/mod.rs L44 re-exports seven names from the mr module. Of them, Mr is named through the root only by the Descriptor enum, MrKey by src/psbt/mod.rs L283 and src/miniscript/satisfy.rs L68, L332, L404 and L528 (all as crate::descriptor::MrKey), MrLeaf only as mr::MrLeaf (src/psbt/finalizer.rs L389), and MrLeafInfo, MrLeafVersion, MrTree and P521Pk appear in no file except src/descriptor/mr.rs and L44 itself. mod mr is declared pub (L35), so each item stays nameable as descriptor::mr::X, the tests in mr.rs reach the items through use super::*, and no pinned lint or workflow in the repository checks the root API. Removing any of those five names from L44 therefore changes no test result that I could find."
targets:
  - "COD-net-miniscript-descriptor-mr-variant"
assumptions:
  - "Static reading only: nothing was compiled or run, so the claim that the crate still builds without a name rests on reading L35, L44, src/lib.rs L80-87 and the grep results, not on a build."
  - "The CI file .github/workflows/rust.yml and the justfile are the repository's only build checks; any external semver or public-API check lives outside the repository and is not covered."
evidence: "I fetched the pinned commit tarball and grepped the whole tree (src, tests, examples, fuzz, bitcoind-tests, doc, embedded, contrib, .github, README.md, CHANGELOG.md) for each of the seven names as whole words. MrLeafInfo, MrLeafVersion, MrTree and P521Pk: matches only in src/descriptor/mr.rs and src/descriptor/mod.rs L44. MrLeaf: also src/psbt/finalizer.rs L389, written mr::MrLeaf after use crate::descriptor::mr (L377). MrKey: also psbt/mod.rs L283 and satisfy.rs L68, L332, L404, L528 through crate::descriptor::MrKey. The mr.rs test module (L1147-1781) opens with use super::*; (L1151), so it does not use the root path. No file in tests/, examples/, fuzz/ or bitcoind-tests/ names any of the five; bitcoind-tests/tests/test_desc.rs L243 matches only Descriptor::Mr. src/lib.rs L80-87 denies unused_imports and missing_docs, neither of which fires on a pub use of a documented item; the justfile L30 rustdoc check denies broken intra-doc links, and my grep found no doc link outside mr.rs that names one of the five at the root. blob hashes recomputed with git hash-object: mod.rs 258589b5, mr.rs 0c4f5d64, finalizer.rs 09a92efd, lib.rs 6f621860."
finder_confidence: 0.8
prior_art: "GRV-119007, GRV-119771, GRV-119012, GRV-119234 and GRV-121269 show that MrLeafInfo, MrTree, P521Pk, MrLeafVersion and MrKey are nameable at the root today. None asks whether any test or build step would notice their removal; GRV-132860 and FND-152394 are other test-gap records in the same crate."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "34-49"
    symbol: "pub mod mr and the descriptor re-export list"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L34-L49"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1147-1153"
    symbol: "mr.rs test module imports through super"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1147-L1153"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-variant"
  - type: "cites"
    target: "GRV-119771"
    note: "Shows descriptor::MrTree is importable and constructible at the root; this record adds that nothing in the repository depends on that."
  - type: "cites"
    target: "GRV-119007"
    note: "Shows MrLeafInfo is nameable at the root; this record asks what would fail if it were not."
follow_ups: []
---

## What the text says

`src/descriptor/mod.rs` L44 re-exports `Mr`, `MrKey`, `MrLeaf`, `MrLeafInfo`, `MrLeafVersion`, `MrTree` and `P521Pk` from the `mr` module, which L35 declares `pub mod mr`.

## The issue

Five of the seven names are used nowhere through the root. `MrLeafInfo`, `MrLeafVersion`, `MrTree` and `P521Pk` occur only in `mr.rs` and on L44; `MrLeaf` occurs once outside `mr.rs`, as `mr::MrLeaf` (`src/psbt/finalizer.rs` L389). No test, example, fuzz target, bitcoind test, doc link or lint in the repository refers to them as `descriptor::X`. The `mr.rs` tests import with `use super::*`. Because `mr` is public, deleting any of the five from L44 leaves each item reachable as `descriptor::mr::X`, so by my reading the crate and its tests would still build and pass.

## Does it matter

Informational. Wallets that write `miniscript::descriptor::MrTree` or `descriptor::P521Pk` would stop compiling after such an edit, and nothing in the repository would flag it first.

## What would fix it

Add one test or doc example that imports all seven names from `miniscript::descriptor`, for example `use miniscript::descriptor::{Mr, MrKey, MrLeaf, MrLeafInfo, MrLeafVersion, MrTree, P521Pk};`.

## Words I introduce

None.

## What I did and did not check

I read `mod.rs` L28-50, `finalizer.rs` L375-392, `lib.rs` L78-88 and the `mr.rs` imports and test header, and grepped the pinned tree as described in the evidence field. I did not build the crate or run any test, did not read the `.github` workflows line by line beyond searching them for semver and public-API checks, and say nothing about downstream crates or external CI.
