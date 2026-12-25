---
id: "FND-166237"
type: "finding"
title: "checksum::Engine::checksum mutates its midstate in place and corrupts subsequent checksum reads"
summary: "In shrincsnet/rust-miniscript-dev, verify_checksum stays stateless across mr() parses, but the exported descriptor::checksum::Engine::checksum_chars and checksum methods mutate self.inner in place without resetting cls or clscount, corrupting repeated or incremental checksums."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-124887"
lease: "LSE-189205"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): the public checksum::Engine API violates its documented contract ('all the data thus-far fed to the engine') by mutating its internal BCH midstate and leaving cls/clscount unreset on read, yielding invalid BIP-380 descriptor checksums rejected by Mr::from_str and Descriptor::from_str, without affecting consensus or key security."
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R4-net-miniscript), verify_checksum and desc_checksum remain stateless across repeated mr() descriptor parses because each call constructs a fresh Engine::new() and reads immutable VALID_CHARS and GEN tables. However, the public descriptor::checksum::Engine (re-exported by src/descriptor/mod.rs L51 and implemented in src/descriptor/checksum.rs L60-131) mutates self.inner in place inside checksum_chars(&mut self) (L108-125) and checksum(&mut self) (L128-130) by feeding self.cls when self.clscount > 0 and calling self.inner.input_target_residue(), without cloning the Copy inner engine and without resetting self.cls or self.clscount. Calling checksum() twice with no intervening input, or reading a checksum mid-stream ('all the data thus-far fed to the engine') before feeding more input, permanently corrupts the engine state and emits an invalid checksum rejected by Descriptor::from_str and Mr::from_str. Formatter::write_checksum(&mut self) (L162-169) inherits the same corruption if called more than once."
targets:
  - "COD-net-miniscript-mr-text"
  - "COD-net-miniscript-descriptor-mr-parse"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "51-52"
    symbol: "pub mod checksum (exports descriptor::checksum::Engine and Formatter implemented in src/descriptor/checksum.rs)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L51-L52"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1087-1115"
    symbol: "Mr::from_str and fmt::Display (invokes verify_checksum and checksum::Formatter backed by checksum::Engine)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1087-L1115"
links:
  - type: "about"
    target: "COD-net-miniscript-mr-text"
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-parse"
assumptions:
  - "Callers use the public miniscript::descriptor::checksum::Engine API according to its doc comments ('all the data thus-far fed to the engine'), either calling checksum()/checksum_chars() more than once or inspecting a prefix checksum before calling input() with additional descriptor chunks."
evidence: "Static inspection of unmodified shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (src/descriptor/mod.rs blob 258589b5, src/descriptor/mr.rs blob 0c4f5d64, supplementary src/descriptor/checksum.rs blob ec286f7e5553f2db1eea00e955f1d197d8165b19) and an executed offline Rust reproducer (evidence/repro_124887.rs, output in evidence/repro_124887_output.txt) compiled directly against the unmodified pinned crate."
evidence_receipts:
  - pin_index: 0
    method: "source"
    claim: "src/descriptor/mod.rs L51 exports mod checksum; src/descriptor/checksum.rs (blob ec286f7e L108-130, L162-169) mutates self.inner in place inside checksum_chars(&mut self) without cloning or resetting self.cls/self.clscount"
    result: "supports"
    limitations: "Static source reading verified against commit 5365f5e14b8cd98ed564e226441faf93ed03565c; supplemented by the executed runner receipt below."
  - pin_index: 1
    method: "runner"
    claim: "Offline reproducer against unmodified rust-miniscript-dev@5365f5e1 confirms verify_checksum is stateless (pv3a2fkn), while repeated Engine::checksum() returns 474axsqn/45pdw32l, mid-stream reads yield invalid 2jcxsfpe/ezfqqpl2, and double write_checksum emits #pv3a2fkn#474axsqn"
    result: "supports"
    limitations: "Offline clean-room Rust harness (evidence/repro_124887.rs, stdout in evidence/repro_124887_output.txt) compiled against unmodified pinned crate; no live network."
finder_confidence: 0.98
prior_art: "Searched findings/, graveyard/, all open/merged PRs, and MCP duplicate_check for checksum_chars, input_target_residue, clscount, and Engine::checksum. FND-021686 covers the decimal-20 unprintable-byte check in parse_key_origin (and GRV-007477 notes the same check in verify_checksum); GRV-018384 and GRV-087385 cover hex casing and full-text mr() checksums. No prior finding, graveyard entry, or PR reports the in-place midstate mutation in checksum::Engine::checksum_chars / checksum or Formatter::write_checksum (MCP duplicate_check: duplicate=false, max similarity 0.231)."
---

## What the text says

In `shrincsnet/rust-miniscript-dev` (`src/descriptor/mod.rs`, line 51; `src/descriptor/checksum.rs`, lines 106–130), `descriptor::checksum::Engine::checksum_chars` and `Engine::checksum` are documented to return the checksum of "all the data thus-far fed to the engine". `Mr::from_str` (`src/descriptor/mr.rs`, lines 1090–1091) verifies descriptor checksums through `verify_checksum`, and `Display for Mr` (lines 1108–1115) writes them through `checksum::Formatter`.

## The issue

This finding is about the SHRINCSNET `rust-miniscript-dev` descriptor library, not the SHRINCS signature scheme. Answering the task question: `verify_checksum` and `desc_checksum` do keep their static lookup and generator tables immutable across repeated `mr()` parses because each call builds a fresh `Engine::new()`. However, the public `checksum::Engine` itself mutates `self.inner` in place inside `checksum_chars(&mut self)` by pushing `self.cls` and calling `input_target_residue()`, while leaving `self.cls` and `self.clscount` unreset. Reading a checksum a second time, or continuing to stream input after reading a checksum "thus-far", permanently corrupts the engine state and produces an invalid checksum.

## Does it matter

Callers using `Engine` incrementally or reading the checksum twice receive a silently corrupted 8-character checksum that fails `Mr::from_str` and `Descriptor::from_str` verification. Repeated `Formatter::write_checksum` calls also emit two different checksums. Standard single-shot `desc_checksum`, `verify_checksum`, and `Display` calls are unaffected, and no keys or consensus rules are compromised.

## What would fix it

In `src/descriptor/checksum.rs`, copy `self.inner` (which is `Copy` in `bech32`) into a local variable inside `checksum_chars` before flushing `self.cls` and calling `input_target_residue()`, and change `checksum_chars` and `checksum` to take `&self` instead of `&mut self`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Direct Answer to the Task Question (`verify_checksum` Statelessness)

In `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`:

- `Mr::from_str` (`src/descriptor/mr.rs:1090-1091`) calls `verify_checksum(s)?`.
- `verify_checksum` (`src/descriptor/checksum.rs:38-57`, blob `ec286f7e5553f2db1eea00e955f1d197d8165b19`) calls `desc_checksum(desc_str)?`, which constructs a fresh `Engine::new()` on every invocation (`L28-32`).
- Both `VALID_CHARS` (`src/expression/mod.rs:20-36`, `const`) and `GEN` (`src/descriptor/checksum.rs:141`, `const [u64; 5]`) are immutable constants. No global mutable counters or caches exist on the `verify_checksum` path, so repeated `Mr::from_str` parses are deterministic and independent.

### 2. Concrete Defect in Public `descriptor::checksum::Engine` and `Formatter`

`src/descriptor/mod.rs:51` exports `pub mod checksum;`, exposing `Engine` (`src/descriptor/checksum.rs:60-131`) and `Formatter` (`L152-178`).

In `src/descriptor/checksum.rs:106-130`:

```rust
    /// Obtains the checksum characters of all the data thus-far fed to the
    /// engine without allocating, to get a string use [`Self::checksum`].
    pub fn checksum_chars(&mut self) -> [char; CHECKSUM_LENGTH] {
        if self.clscount > 0 {
            let fe = Fe32::try_from(self.cls).expect("cls is valid");
            self.inner.input_fe(fe);
        }
        self.inner.input_target_residue();

        let mut chars = [0 as char; CHECKSUM_LENGTH];
        let mut checksum_remaining = CHECKSUM_LENGTH;

        for checksum_ch in &mut chars {
            checksum_remaining -= 1;
            let unpacked = self.inner.residue().unpack(checksum_remaining);
            let fe = Fe32::try_from(unpacked).expect("5 bits fits in an fe32");
            *checksum_ch = fe.to_char();
        }
        chars
    }
```

Two compounding state bugs occur inside `checksum_chars(&mut self)`:

1. **In-place mutation of `self.inner`:** Even though `bech32::primitives::checksum::Engine<DescriptorChecksum>` derives `Copy` and `Clone`, `checksum_chars` feeds the trailing `self.cls` symbol and the 8 target-residue zero symbols (`input_target_residue()`) directly into `self.inner` instead of a local copy.
2. **Stale `cls` and `clscount`:** Neither `self.cls` nor `self.clscount` is cleared or preserved consistently with `self.inner`. On a second `checksum()` call (or subsequent `input()` call), a non-zero `clscount` re-flushes stale class bits into the already-finalized BCH midstate.

Consequently:
- Calling `eng.checksum()` or `eng.checksum_chars()` more than once without new input produces a different, invalid checksum on every subsequent call.
- Reading an intermediate checksum ("all the data thus-far fed to the engine") before feeding the rest of a descriptor via `eng.input(suffix)` permanently corrupts the resulting full checksum — both when `clscount > 0` (partial 3-char class group) and when `clscount == 0` (exact 3-char boundary, due to `input_target_residue()`).
- Calling `Formatter::write_checksum(&mut self)` (`src/descriptor/checksum.rs:162-169`) more than once writes a second corrupted checksum suffix.

### 3. Executed Clean-Room Reproduction

The standalone Rust reproducer [`evidence/repro_124887.rs`](evidence/repro_124887.rs) was compiled offline against unmodified `shrincsnet/rust-miniscript-dev@5365f5e14b8cd98ed564e226441faf93ed03565c` (`git status --short` clean). Full output is recorded in [`evidence/repro_124887_output.txt`](evidence/repro_124887_output.txt):

- **Valid 231-byte `mr()` descriptor** (`mr({pk_mr(shrincs(01...01)),pk_mr(shrincs(02...02))})`):
  - Expected BIP-380 checksum (`desc_checksum`): `pv3a2fkn`.
  - Repeated `Descriptor::from_str` / `Mr::from_str`: both parse identically and round-trip `Display`.
  - Consecutive `Engine::checksum()` calls with no intervening input:
    - 1st call: `pv3a2fkn` (valid)
    - 2nd call: `474axsqn` (corrupted)
    - 3rd call: `45pdw32l` (corrupted)
  - Incremental streaming split at 7 bytes (`clscount == 1` at mid-stream read):
    - Mid-stream prefix checksum: `f5sqn726` (matches `desc_checksum(prefix)`)
    - Full checksum after feeding suffix: `2jcxsfpe` (expected `pv3a2fkn`)
    - Parsing `mr_desc#2jcxsfpe` via `Descriptor::from_str` fails with: `Invalid descriptor: Invalid checksum '2jcxsfpe', expected 'pv3a2fkn'`.
  - Incremental streaming split at 6 bytes (`clscount == 0` at mid-stream read):
    - Mid-stream prefix checksum: `se8a4m2m` (matches `desc_checksum(prefix3)`)
    - Full checksum after feeding suffix: `ezfqqpl2` (expected `pv3a2fkn`).
  - Standard BIP-380 `wpkh(...)` vector: 1st call `tqz0nc62` (matches BIP-380), 2nd call `lh4pa6sh` (corrupted).
  - `checksum::Formatter::write_checksum` called twice emits `#pv3a2fkn#474axsqn`.

### 4. Supplementary Reference

- `src/descriptor/checksum.rs` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, blob `ec286f7e5553f2db1eea00e955f1d197d8165b19`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/checksum.rs#L60-L178
