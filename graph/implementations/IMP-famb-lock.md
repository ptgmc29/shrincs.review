---
id: "IMP-famb-lock"
type: "implementation"
title: "shrincs-lock (CKB lock script, family B, inventory only)"
summary: "A Nervos CKB lock script that verifies family-B SHRINCS-B signatures with shrincs-rs: 32-byte public keys, stateful signatures from a 324-byte minimum up to 2,564 bytes, 2,568-byte stateless ones, README example costs near 9.5 M (stateful) and 19.4 M (stateless) CKB-VM cycles."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-12"
updated: "2026-12-20"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-lock"
    path: "."
    permalink: "https://github.com/XuJiandong/shrincs-lock/tree/d9326f524216acf3c6972e82ea600041631efeed/"
  - pin: "PIN-R1-famB-lock"
    path: "README.md"
    lines: "8-25"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/README.md#L8-L25"
  - pin: "PIN-R1-famB-lock"
    path: "contracts/shrincs-lock/src/main.rs"
    lines: "22-115"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/contracts/shrincs-lock/src/main.rs#L22-L115"
  - pin: "PIN-R1-famB-lock"
    path: "contracts/shrincs-lock/src/main.rs"
    lines: "230-271"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/contracts/shrincs-lock/src/main.rs#L230-L271"
  - pin: "PIN-R1-famB-lock"
    path: "contracts/shrincs-lock/Cargo.toml"
    lines: "9"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/contracts/shrincs-lock/Cargo.toml#L9"
  - pin: "PIN-R1-famB-lock"
    path: "tests/Cargo.toml"
    lines: "13"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/tests/Cargo.toml#L13"
  - pin: "PIN-R1-famB-lock"
    path: ".gitignore"
    lines: "4"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/.gitignore#L4"
  - pin: "PIN-R1-famB-lock"
    path: "tests/src/tests.rs"
    lines: "312-382"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/tests/src/tests.rs#L312-L382"
links:
  - type: "cites"
    target: "PIN-R1-famB-lock"
    note: "the pin of this implementation"
  - type: "implements"
    target: "SPC-famb-spec-params"
  - type: "depends-on"
    target: "IMP-famb-rs"
  - type: "cites"
    target: "SPC-famb-spec-overview"
    note: "Per-position stateful sizes for SHRINCS-B: 324 bytes at q = 1, 16 more per position, 2,564 bytes at q = 141 and 142."
  - type: "cites"
    target: "GRV-013778"
    note: "How the signature sits in WitnessArgs.lock and why no trailing bytes are accepted."
license: "MIT"
---

# shrincs-lock (CKB lock script, family B, inventory only)

- **Repository:** `XuJiandong/shrincs-lock` at `d9326f524216acf3c6972e82ea600041631efeed`. No license recorded. The
  review lists it as inventory only.
- **What it is:** a CKB lock script, presented as a smaller replacement for an earlier SPHINCS+ lock whose signatures
  were 8 to 50 KB.
- **Parameters:** SHRINCS-B, fixed when the contract is compiled (`shrincs_verify::<SHRINCS_B>`, the alias for
  shrincs-rs `verify`, `contracts/shrincs-lock/src/main.rs` line 271). The 32-byte public key is the script's args: a
  16-byte seed, then the 16-byte root (lines 256-268). Key size and signature size are separate figures.
- **Stateful signature size:** 324 bytes is the minimum, the size of the first stateful signature (q = 1). Each later
  position adds 16 bytes up to 2,564 bytes, which both q = 141 and q = 142 have (`SPC-famb-spec-overview`). The
  README's prose calls 324 bytes the smallest case, but its parameter table lists 324 bytes as the stateful size
  without that qualifier (README lines 8-19). Counting 324 bytes for every stateful spend undercounts later ones by up
  to 2,240 bytes.
- **Stateless signature size:** a fixed 2,568 bytes at every use.
- **Witness:** the signature is carried in the `lock` field of the molecule `WitnessArgs` in the script group's first
  witness (main.rs lines 233-254), so the witness is longer than the signature it wraps. The signed message is a
  personalised BLAKE2b `CKB_TX_MESSAGE_ALL` digest that leaves that field out (main.rs lines 22-23, 65-75 and
  108-115). `GRV-013778` covers the framing.
- **Cost:** about 9.5 M cycles for a stateful verification and 19.4 M for a stateless one (README lines 22-25). These
  are examples. The README does not say which signing position, message or transaction produced them. The lock's
  stateful test prints the cycles `verify_tx` reports for a whole transaction, and only at q = 1 to 3
  (`tests/src/tests.rs` lines 312-382). The specification's stateful hash count rises by one per position up to q =
  141 (`SPC-famb-spec-overview`), so the cost at later positions may differ from these figures. The pinned sources do
  not measure it.
- **Source revision:** the contract asks for the registry package `shrincs-rs` (crates.io by default; the manifest
  names no registry, git or path source) by version requirement `1.1.0` (`contracts/shrincs-lock/Cargo.toml` line 9)
  and the test crate by `1.0.0` (`tests/Cargo.toml` line 13). Cargo reads both as ranges of compatible versions, and
  `Cargo.lock` is ignored by git (`.gitignore` line 4; no lock file is in the pinned tree), so the repository does not
  fix which shrincs-rs source is compiled. The README's testnet table and
  `deployment/testnet/migrations/2026-09-07-012703.json` identify a deployed cell (transaction hash, type id, data
  hash), and `checksums.txt` records one digest for `build/release/shrincs-lock`. None of them names a shrincs-lock
  commit or a shrincs-rs revision, and nothing in the repository relates that digest to the cell's data hash. So
  neither the deployment record nor the package name and version establishes the source revision of the binary running
  on testnet. The `depends-on` link to `IMP-famb-rs` records the declared dependency, not a verified build input: the
  pinned shrincs-rs tree declares version 1.1.0 (`Cargo.toml` lines 2-3 at `PIN-R1-famB-rs`), but nothing here shows
  that a published release or the deployed binary was built from that commit.
- **Contents:** the contract (`contracts/shrincs-lock`), a written lock spec (`docs/shrincs-lock-spec.md`), tests and
  a testnet deployment. Verification comes from `IMP-famb-rs`.
- **Relevance:** another chain's deployment of family B, a separate design from the P2MR leaf versions on SHRINCSNET.
