---
id: "FND-167603"
type: "finding"
title: "Miniscript::sanity_check omits ContainsRawPkh, letting wsh, sh, and bare RawPkH descriptors pass"
summary: "In rust-miniscript-dev, Mr::new enforces height 128/129, but Miniscript::sanity_check omits the contains_raw_pkh guard enforced by ExtParams::sane. Thus wsh, sh, sh(wsh), and bare c:expr_raw_pkh descriptors pass Descriptor::from_str and sanity_check while tr() and Miniscript::parse reject them."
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
task: "TASK-116168"
lease: "LSE-190775"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): Miniscript::sanity_check omits the raw public-key-hash check enforced by ExtParams::sane, creating a parser and sanity-check divergence where non-Taproot descriptors containing experimental expr_raw_pkh pass both Descriptor::from_str and Descriptor::sanity_check while tr() and Miniscript::parse/from_str reject the exact same fragment, with no effect on SHRINCS signature security or consensus validation."
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R4-net-miniscript), Mr::new (src/descriptor/mr.rs:914-929) enforces MR_MAX_DEPTH = 128 strictly via h > MR_MAX_DEPTH (accepting height 128 and rejecting height 129 with MaxRecursiveDepthExceeded). However, Miniscript::sanity_check (src/miniscript/analyzable.rs:221-235) omits the self.contains_raw_pkh() guard that Miniscript::ext_check enforces for ExtParams::sane() (analyzable.rs:45-53, 238-252, returning AnalysisError::ContainsRawPkh), contradicting the documented equivalence in Miniscript::parse (src/miniscript/mod.rs:382-415) and Miniscript::from_str (src/miniscript/mod.rs:639-646). Because Wsh::from_tree (src/descriptor/segwitv0.rs:237-250), Sh::from_tree (src/descriptor/sh.rs:80-103), and Bare::from_tree (src/descriptor/bare.rs:174-180) parse inner scripts via Miniscript::from_tree (src/miniscript/mod.rs:630-636, which skips ext_check) rather than Miniscript::from_str, whereas TapTree::from_tree (src/descriptor/tr.rs:675-690) calls Miniscript::from_str, descriptors such as wsh(c:expr_raw_pkh(<hash>)), sh(c:expr_raw_pkh(<hash>)), sh(wsh(c:expr_raw_pkh(<hash>))), and bare c:expr_raw_pkh(<hash>) pass both Descriptor::from_str and Descriptor::sanity_check() == Ok(()), while tr(<key>,c:expr_raw_pkh(<hash>)) and Miniscript::parse(&wsh.explicit_script()) both fail with Error::AnalysisError(AnalysisError::ContainsRawPkh)."
targets:
  - "IMP-net-miniscript"
  - "COD-net-miniscript-mr-tree"
  - "COD-net-miniscript-mr-text"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/mod.rs"
    blob: "aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2"
    lines: "603-647"
    symbol: "Miniscript::from_str_ext, FromTree for Miniscript, and FromStr for Miniscript"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/mod.rs#L603-L647"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "675-690"
    symbol: "TapTree::from_tree (calls Miniscript::from_str, enforcing ExtParams::sane())"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L675-L690"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "914-929"
    symbol: "Mr::new (enforces MR_MAX_DEPTH = 128 via h > MR_MAX_DEPTH)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L914-L929"
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "about"
    target: "COD-net-miniscript-mr-tree"
  - type: "about"
    target: "COD-net-miniscript-mr-text"
  - type: "cites"
    target: "FND-030751"
  - type: "cites"
    target: "FND-144584"
assumptions:
  - "A caller or wallet validates user-supplied descriptor strings with Descriptor::from_str followed by Descriptor::sanity_check(), or validates parsed Miniscript ASTs with Miniscript::sanity_check() expecting parity with ExtParams::sane()."
  - "Verified by static inspection and offline Rust execution (cargo run --offline against unmodified commit 5365f5e1); no live network was touched."
evidence: "Static inspection of unmodified shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (src/miniscript/mod.rs blob aa92b72b L382-415 and L603-647, src/descriptor/tr.rs blob d7c9c455 L675-690, src/descriptor/mr.rs blob 0c4f5d64 L914-929; plus supplementary repository files at the same commit: src/miniscript/analyzable.rs blob e8fa65cb7da052e90dcebc6765440c8df98fa6da L45-55 and L221-252, src/descriptor/segwitv0.rs blob b04c1ad3a080d6202745572290c6087dede64bbf L56-62 and L237-250, src/descriptor/sh.rs blob c575c3476519aa7ddd9b16aefbbf468993c7f62e L80-103 and L151-159, src/descriptor/bare.rs blob 66be5d6d40364ca4a509ec108fe25691232a556a L47-51 and L174-180), confirmed by compiled offline Rust reproducer findings/FND-167603/evidence/repro_116168.rs and verbatim output in findings/FND-167603/evidence/repro_116168_output.txt."
evidence_receipts:
  - pin_index: 0
    method: "source"
    claim: "Miniscript::from_str (src/miniscript/mod.rs:639-646) and parse (L382-415) enforce ExtParams::sane() (raw_pkh: false), while FromTree (L630-636) skips ext_check and Miniscript::sanity_check (analyzable.rs:221-235) omits contains_raw_pkh()."
    result: "supports"
    limitations: "Static inspection of unmodified commit 5365f5e1; runtime discrepancy verified by the runner receipt below."
  - pin_index: 1
    method: "runner"
    claim: "Offline reproducer proves tr() and Miniscript::parse(&wsh.explicit_script()) fail with ContainsRawPkh, while wsh/sh/sh(wsh)/bare c:expr_raw_pkh pass Descriptor::from_str and sanity_check(), and ms.sanity_check() returns Ok(()) despite ext_check(&ExtParams::sane()) returning Err(ContainsRawPkh)."
    result: "supports"
    limitations: "Executed offline against unmodified shrincsnet/rust-miniscript-dev@5365f5e1; no live network."
  - pin_index: 2
    method: "runner"
    claim: "Mr::new accepts height 128 (MR_MAX_DEPTH) and rejects height 129 with Error::MaxRecursiveDepthExceeded."
    result: "supports"
    limitations: "Tested with synthetic chain MrTrees at heights 128 and 129 in evidence/repro_116168.rs."
finder_confidence: 0.98
prior_art: "Checked merged findings, graveyard records, open PRs, and MCP duplicate_check (duplicate: false, max similarity 0.235 against GRV-105464). FND-030751 covers has_repeated_keys() ignoring RawPkH; FND-018903 and FND-144584 cover Display/parsing of expr_raw_pkh; FND-018962 covers substitute_raw_pkh; FND-018930 covers Taproot RawPkH satisfaction panic; GRV-020014 and FND-031103 cover Mr::new height 128/129. No prior finding reports that Miniscript::sanity_check omits the contains_raw_pkh() check enforced by ExtParams::sane(), allowing wsh/sh/sh(wsh)/bare RawPkH descriptors to pass both Descriptor::from_str and Descriptor::sanity_check() while tr() and Miniscript::parse reject them."
follow_ups: []
---

## What the text says

In `shrincsnet/rust-miniscript-dev`, `Miniscript::from_str` (`src/miniscript/mod.rs`, lines 639-646) and `Miniscript::parse` (`src/miniscript/mod.rs`, lines 382-415) state that they reject scripts that fail `Miniscript::sanity_check`, and implement that check via `ext_check(&ExtParams::sane())`, which sets `raw_pkh: false` (`src/miniscript/analyzable.rs`, lines 45-53, 238-252) to reject experimental raw public-key-hash fragments with `AnalysisError::ContainsRawPkh`.

## The issue

This issue is in the SHRINCSNET descriptor library (`shrincsnet/rust-miniscript-dev`), not the SHRINCS signature scheme. `Miniscript::sanity_check` (`src/miniscript/analyzable.rs`, lines 221-235) checks five conditions and omits `self.contains_raw_pkh()`. Meanwhile, `Wsh::from_tree`, `Sh::from_tree`, and `Bare::from_tree` parse their inner script with `Miniscript::from_tree` (which skips `ext_check`), unlike `TapTree::from_tree` (`src/descriptor/tr.rs`, line 681), which calls `Miniscript::from_str`. As a result, `wsh`, `sh`, `sh(wsh)`, and bare descriptors containing `c:expr_raw_pkh(<hash>)` pass both `Descriptor::from_str` and `Descriptor::sanity_check()`, while `tr()` and `Miniscript::parse` reject the exact same fragment.

## Does it matter

Yes, at low severity. Wallets that gate user-supplied descriptors with `Descriptor::from_str` and `Descriptor::sanity_check()` admit experimental raw-hash descriptors that are unsupported by the descriptor specification, cannot round-trip through `Display` and `FromStr`, and fail `Miniscript::parse` when their encoded script is parsed back.

## What would fix it

Add `else if self.contains_raw_pkh() { Err(AnalysisError::ContainsRawPkh) }` to `Miniscript::sanity_check`, or delegate `sanity_check()` directly to `self.ext_check(&ExtParams::sane())`.

## Words I introduce

None. All names (`Miniscript::sanity_check`, `ExtParams::sane`, `ContainsRawPkh`, `expr_raw_pkh`, `Descriptor::from_str`, `TapTree::from_tree`, `Mr::new`, `MR_MAX_DEPTH`) come directly from `shrincsnet/rust-miniscript-dev`.

## Technical details

### 1. Verification of the `Mr::new` boundary question

In `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, `src/descriptor/mr.rs` (blob `0c4f5d64599007ab1430218d594e7534c4b8be5a`, lines 914-929) defines `Mr::new(tree: MrTree)` with:
- `0 => Err(Error::Unexpected(...))` (single leaf rejected),
- `h if h > MR_MAX_DEPTH => Err(Error::MaxRecursiveDepthExceeded)` (`MR_MAX_DEPTH = 128`),
- `_ => Ok(Mr { ... })`.

The offline Rust reproducer (`evidence/repro_116168.rs`, output in `evidence/repro_116168_output.txt`) confirms that `Mr::new` accepts a synthetic `MrTree` of height exactly `128` (`Ok`) and rejects height `129` with `Error::MaxRecursiveDepthExceeded`.

### 2. `Miniscript::sanity_check` vs `ExtParams::sane()` divergence

1. **`ExtParams::sane()` forbids `RawPkH` (`src/miniscript/analyzable.rs`, blob `e8fa65cb7da052e90dcebc6765440c8df98fa6da`, lines 40-54 and 238-252):**
   - `ExtParams::sane()` calls `ExtParams::new()`, setting `raw_pkh: false`.
   - `Miniscript::ext_check(&self, ext: &ExtParams)` checks six guards, ending with:
     `else if !ext.raw_pkh && self.contains_raw_pkh() { Err(AnalysisError::ContainsRawPkh) }`.
2. **`Miniscript::sanity_check` omits `contains_raw_pkh()` (`src/miniscript/analyzable.rs`, lines 221-235):**
   - `sanity_check(&self)` checks only `requires_sig`, `is_non_malleable`, `within_resource_limits`, `has_repeated_keys`, and `has_mixed_timelocks`, then returns `Ok(())` even when `self.contains_raw_pkh()` is `true`.
   - Because `Terminal::RawPkH` satisfies `safe = true`, `non_malleable = true`, resource limits, repeated-key check (no `Pk` elements), and timelock checks, `c:expr_raw_pkh(<20-byte-hash>)` returns `Ok(())` from `sanity_check()` in both `Segwitv0` and `Tap` contexts while `ext_check(&ExtParams::sane())` returns `Err(AnalysisError::ContainsRawPkh)`.
3. **Asymmetric descriptor parsing and sanity checking:**
   - `TapTree::from_tree` (`src/descriptor/tr.rs`, blob `d7c9c4556a94a61ffcddbe29c937e94e03e65a89`, lines 675-690) calls `Miniscript::<Pk, Tap>::from_str(name)?` (line 681), which invokes `from_str_ext(s, &ExtParams::sane())` (`src/miniscript/mod.rs`, lines 603-647) and rejects `tr(<key>,c:expr_raw_pkh(<hash>))` with `Error::AnalysisError(AnalysisError::ContainsRawPkh)`.
   - By contrast, `Wsh::from_tree` (`src/descriptor/segwitv0.rs`, blob `b04c1ad3a080d6202745572290c6087dede64bbf`, lines 237-250), `Sh::from_tree` (`src/descriptor/sh.rs`, blob `c575c3476519aa7ddd9b16aefbbf468993c7f62e`, lines 80-103), and `Bare::from_tree` (`src/descriptor/bare.rs`, blob `66be5d6d40364ca4a509ec108fe25691232a556a`, lines 174-180) all invoke `Miniscript::from_tree` (`src/miniscript/mod.rs`, lines 630-636), which calls `Miniscript::from_ast` and skips `ext_check`. Their `sanity_check()` methods (`segwitv0.rs:56-62`, `sh.rs:151-159`, `bare.rs:47-51`) delegate to `ms.sanity_check()`, which also returns `Ok(())`.
   - Encoding that "sane" `wsh(c:expr_raw_pkh(<hash>))` descriptor to Bitcoin Script via `explicit_script()` and passing it to `Miniscript::<PublicKey, Segwitv0>::parse(&script)` (`src/miniscript/mod.rs`, lines 382-415) immediately fails with `Err(Error::AnalysisError(AnalysisError::ContainsRawPkh))`.

### 3. Reproducer verification

Compiling and running `findings/FND-167603/evidence/repro_116168.rs` offline against unmodified `shrincsnet/rust-miniscript-dev@5365f5e14b8cd98ed564e226441faf93ed03565c` yields (`evidence/repro_116168_output.txt`):

```text
0. Mr::new boundary: height 128 => Ok, height 129 => Err(MaxRecursiveDepthExceeded)
1. Miniscript::from_str("c:expr_raw_pkh(0000000000000000000000000000000000000000)") => Err(Miniscript contains raw pkh)
2. Segwitv0 ms: ext_check(&ExtParams::sane()) => Err(ContainsRawPkh), sanity_check() => Ok(())
3. Tap ms:      ext_check(&ExtParams::sane()) => Err(ContainsRawPkh), sanity_check() => Ok(())
4. Descriptor::from_str("tr(79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798,c:expr_raw_pkh(0000000000000000000000000000000000000000))") => Err(Miniscript contains raw pkh)
5. Descriptor::from_str("wsh(c:expr_raw_pkh(0000000000000000000000000000000000000000))") => Ok; sanity_check() => Ok(())
5. Descriptor::from_str("sh(c:expr_raw_pkh(0000000000000000000000000000000000000000))") => Ok; sanity_check() => Ok(())
5. Descriptor::from_str("sh(wsh(c:expr_raw_pkh(0000000000000000000000000000000000000000)))") => Ok; sanity_check() => Ok(())
5. Descriptor::from_str("c:expr_raw_pkh(0000000000000000000000000000000000000000)") => Ok; sanity_check() => Ok(())
6. Miniscript::parse(&wsh.explicit_script()) => Err(AnalysisError(ContainsRawPkh))
ALL_ASSERTIONS_PASSED
```
