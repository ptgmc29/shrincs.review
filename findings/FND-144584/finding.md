---
id: "FND-144584"
type: "finding"
title: "split_expression_name omits the c-wrapper alias for expr_raw_pkh emitted by Check(RawPkH) Display"
summary: "In rust-miniscript-dev, Terminal::conditional_fmt elides the c: wrapper on Check(RawPkH) and prints expr_raw_pkh(h), including under outer wrappers. Because split_expression_name expands only pk and pkh, re-parsing Display output loses c and fails with NonTopLevel or TypeCheck."
authors: [12143774]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-112304"
lease: "LSE-164823"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): Terminal::conditional_fmt elides the 'c' wrapper on Terminal::Check(Terminal::RawPkH) both bare and under outer wrappers, while split_expression_name omits the matching 'expr_raw_pkh' alias, breaking Display-to-FromStr round-trips in Miniscript::from_str_ext and breaking Interpreter::inferred_descriptor() on standard P2WSH, P2SH, and P2SH-P2WSH pkh() spends without affecting cryptographic security or consensus validity."
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R4-net-miniscript), Terminal::conditional_fmt (src/miniscript/astelem.rs:106-149) elides the 'c' (Check) wrapper for Terminal::Check(Arc(Terminal::RawPkH(pkh))) in two places: (1) directly formatting Check(RawPkH(h)) as 'expr_raw_pkh(<h>)' at L112-119 (parallel to Check(PkK) -> 'pk(<k>)' at L109-111 and Check(PkH) -> 'pkh(<k>)' at L120-122), and (2) under any outer wrapper, matching Some(('c', ms)) with Terminal::RawPkH(_) at L133-138 to insert ':' after the outer wrappers and recurse into Check(RawPkH) at L140-144, omitting 'c' (for example formatting tvc:expr_raw_pkh(<h>) as 'tv:expr_raw_pkh(<h>)' and and_v(vc:expr_raw_pkh(<h>),older(1)) as 'and_v(v:expr_raw_pkh(<h>),older(1))'). However, split_expression_name (src/miniscript/mod.rs:554-600) expands only 'pk' -> ('pk_k', 'c') and 'pkh' -> ('pk_h', 'c') in both its bare branch (L564-575) and its wrapped branch (L576-594), and omits 'expr_raw_pkh'. Consequently, Terminal::from_tree (src/miniscript/astelem.rs:248-255, L322) parses 'expr_raw_pkh(<h>)' into unwrapped Terminal::RawPkH(h) (Base::K) without re-attaching 'c', and passes an incomplete wrapper string to wrap_into_miniscript (src/miniscript/mod.rs:605-637). Every Display string of any Check(RawPkH) Miniscript therefore fails to re-parse: (a) bare c:expr_raw_pkh(<h>) (the exact input in tests::expr_features at src/miniscript/mod.rs:1318-1334) displays as 'expr_raw_pkh(<h>)' and fails Miniscript::from_str_ext(..., &ExtParams::allow_all()) (L656-667) with Error::NonTopLevel; (b) outer-wrapped forms drop 'c' and fail wrap_into_miniscript type-checking with Error::TypeCheck (ErrorKind::ChildBase1(Base::K) for tvc:, jc:, nc:, vc: inside and_v, and ac: inside or_b; ErrorKind::ChildBase2(Base::K, Base::B) for uc: and ErrorKind::ChildBase2(Base::B, Base::K) for lc: via Correctness::or_i); and (c) without any opt-in ExtParams, Interpreter::inferred_descriptor() fails with Error::NonTopLevel or Error::TypeCheck on ordinary P2WSH, P2SH, and P2SH-P2WSH pkh() spends (wsh(pkh(K)), sh(pkh(K)), sh(wsh(pkh(K))), wsh(and_v(v:pkh(K),older(1)))) because Descriptor::from_str -> Wsh::from_tree / Sh::from_tree calls Miniscript::from_tree and top_level_checks without ext_check. Applying FND-018903's fix (changing unwrapped RawPkH at astelem.rs:50 from 'expr_raw_pk_h(' to 'expr_raw_pkh(') leaves all Check(RawPkH) round-trip failures completely unfixed."
targets:
  - "IMP-net-miniscript"
assumptions:
  - "A caller formats a valid Miniscript containing Terminal::Check(Terminal::RawPkH(h)) (constructed either via Miniscript::from_str_ext / parse_with_ext with ExtParams::allow_all() or automatically via Interpreter::from_txdata on a P2WSH, P2SH, or P2SH-P2WSH pkh() spend) and re-parses the Display string via Miniscript::from_str_ext(..., &ExtParams::allow_all()) or Interpreter::inferred_descriptor() / Descriptor::from_str."
  - "Read-only static inspection of shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c plus two independent clean-room stdlib python3 -I verification scripts; no upstream or contributor code was compiled or executed."
evidence: "Static inspection of PIN-R4-net-miniscript commit 5365f5e14b8cd98ed564e226441faf93ed03565c in src/miniscript/astelem.rs (blob 7b738b9c97b73204af88302a3cf6707f3d407fd5, L106-149 and L248-323) and src/miniscript/mod.rs (blob aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2, L554-637, L656-693, and L1318-1334). Cross-checked call chain in src/miniscript/analyzable.rs (L42-81, L219-251), src/miniscript/types/mod.rs (L422, L428-435, L455-459), src/miniscript/types/correctness.rs (L139-146, L170-278, L421-435), src/miniscript/context.rs (L273-328, L729-739), src/descriptor/mod.rs (L985-1018), src/descriptor/segwitv0.rs (L238-255), src/descriptor/sh.rs (L84-106), src/interpreter/inner.rs (L41-52, L170-188, L280-321), and src/interpreter/mod.rs (L329-355, L442-444). Verified by two independent clean-room python3 -I scripts: (1) full AST + Correctness (Base and Input) simulation showing 8/8 valid Check(RawPkH) expressions fail Display -> parse round-trip (bare fails NonTopLevel; tvc:/jc:/nc:/vc:/ac: fail ChildBase1(Base::K); uc:/lc: fail ChildBase2(Base::K, Base::B)/(Base::B, Base::K) in Correctness::or_i), 4/4 pkh controls succeed, 8/8 Check(RawPkH) cases still fail after applying FND-018903's fix at astelem.rs:50, and 8/8 round-trip identically after adding the expr_raw_pkh alias to split_expression_name; (2) programmatic source extraction confirming conditional_fmt elides 'c' for {pk, pkh, expr_raw_pkh} and inserts ':' for {PkK, PkH, RawPkH}, while split_expression_name expands only {pk, pkh} in both bare and wrapped branches."
finder_confidence: 0.96
prior_art: "Checked all merged findings and graveyard records on upstream/main and MCP duplicate_check (duplicate: false, highest finding similarity 0.27 with FND-018903). Distinct from FND-018903 (low, accepted on PIN-R1-net-miniscript): FND-018903 reported only the 1-character typo 'expr_raw_pk_h(' at src/miniscript/astelem.rs:50 for unwrapped Terminal::RawPkH (Error::Unexpected), never cited split_expression_name (src/miniscript/mod.rs:554-600) or outer-wrapper colon elision (astelem.rs:127-138), and its summary, claim, and all three accepted reviews (REV-002562, REV-002566, REV-002569) assumed Check(RawPkH) ('c:expr_raw_pkh') worked correctly; applying FND-018903's fix leaves 8/8 Check(RawPkH) round-trips broken. Also distinct from graveyard null results GRV-091293 (TASK-111614, which noted bare c:RawPkH wrapper loss in passing as a null result while mistakenly treating it as already covered by FND-018903, and omitted outer wrappers at astelem.rs:127-138, wrapped split_expression_name at mod.rs:576-594, and Interpreter::inferred_descriptor()) and GRV-090444 (TASK-112124, trailing-colon behavior in split_expression_name). Directly answers TASK-112304."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/astelem.rs"
    blob: "7b738b9c97b73204af88302a3cf6707f3d407fd5"
    lines: "106-149"
    symbol: "Terminal::conditional_fmt Check(RawPkH) c-elision and outer-wrapper colon insertion"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/astelem.rs#L106-L149"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/astelem.rs"
    blob: "7b738b9c97b73204af88302a3cf6707f3d407fd5"
    lines: "248-323"
    symbol: "FromTree for Terminal (split_expression_name, expr_raw_pkh -> Terminal::RawPkH, wrap_into_miniscript)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/astelem.rs#L248-L323"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/mod.rs"
    blob: "aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2"
    lines: "554-637"
    symbol: "split_expression_name and wrap_into_miniscript"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/mod.rs#L554-L637"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/mod.rs"
    blob: "aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2"
    lines: "656-693"
    symbol: "Miniscript::from_str_ext, FromTree for Miniscript, and Miniscript::from_str"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/mod.rs#L656-L693"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/mod.rs"
    blob: "aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2"
    lines: "1318-1334"
    symbol: "tests::expr_features"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/mod.rs#L1318-L1334"
evidence_receipts:
  - claim: "Terminal::conditional_fmt elides 'c' for Check(RawPkH) as 'expr_raw_pkh(' (L112-119) and inserts ':' after outer wrappers above Check(RawPkH) (L133-138), treating RawPkH identically to PkK and PkH."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only static inspection of src/miniscript/astelem.rs lines 106-149; no Rust code compiled or executed."
  - claim: "split_expression_name expands only 'pk' and 'pkh' to append 'c' in both its bare (L564-575) and wrapped (L576-594) branches, omitting 'expr_raw_pkh', so FromTree parses 'expr_raw_pkh' as bare RawPkH (Base::K) without Check."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Read-only static inspection of src/miniscript/mod.rs lines 554-637 and src/miniscript/astelem.rs lines 248-323."
  - claim: "All 8 tested Check(RawPkH) Display strings fail to re-parse (NonTopLevel for bare; TypeCheck for outer wrappers) both unpatched and after FND-018903's fix, breaking Interpreter::inferred_descriptor() on P2WSH/P2SH pkh() spends."
    pin_index: 3
    method: "derivation"
    result: "supports"
    limitations: "Verified by two independent clean-room python3 -I scripts cross-checked against src/miniscript/mod.rs:656-693,1318-1334 and unpinned call-chain files in PIN-R4-net-miniscript."
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "FND-018903"
    note: "Covers only the unwrapped RawPkH typo 'expr_raw_pk_h(' at astelem.rs:50; applying its fix leaves this Check(RawPkH) / split_expression_name defect completely unfixed."
  - type: "cites"
    target: "GRV-091293"
    note: "Graveyard null result on TASK-111614 that noticed bare Check(RawPkH) wrapper loss while assuming FND-018903 already covered it; does not cover outer wrappers or Interpreter::inferred_descriptor()."
  - type: "cites"
    target: "GRV-090444"
    note: "Graveyard null result on TASK-112124 examining trailing-colon behavior in split_expression_name."
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "independent finding refutation pass"
---

## What the text says

In `rust-miniscript-dev`, canonical wrapper aliases let `c:pk_k(K)` display and parse as `pk(K)` and `c:pk_h(K)` as `pkh(K)`. For scripts decoded without knowing the preimage public key, the library provides `Terminal::RawPkH` (`src/miniscript/astelem.rs`, lines 112-119 and 252-254), `ExtParams::raw_pkh`, and `Interpreter::inferred_descriptor()`.

## The issue

This finding concerns Miniscript formatting and parsing in `rust-miniscript-dev`, not SHRINCS itself. `Terminal::conditional_fmt` (`src/miniscript/astelem.rs`, lines 106-149) elides the `c` wrapper on `Check(RawPkH(h))` and prints `expr_raw_pkh(h)`—both standalone (lines 112-119) and under outer wrappers (lines 133-138, turning `tvc:expr_raw_pkh(h)` into `tv:expr_raw_pkh(h)`). However, `split_expression_name` (`src/miniscript/mod.rs`, lines 554-600) adds the implicit `c` wrapper only for `"pk"` and `"pkh"`, never for `"expr_raw_pkh"`.

## Does it matter

Every `Display` string containing a checked `RawPkH` fails to re-parse: bare `c:expr_raw_pkh(h)` fails `from_str_ext` with `Error::NonTopLevel`, and outer-wrapped forms fail with `Error::TypeCheck`. Without opt-in `ExtParams`, `Interpreter::inferred_descriptor()` fails on standard P2WSH, P2SH, and P2SH-P2WSH `pkh()` spends. Security and consensus validity are unaffected.

## What would fix it

Either add `"expr_raw_pkh"` as a `c`-wrapper alias in both branches of `split_expression_name` (renaming unwrapped `RawPkH` to `"expr_raw_pk_h"` in `FromTree`), or remove `c:` elision for `RawPkH` in `Terminal::conditional_fmt` (`astelem.rs`, lines 112-119 and 134) alongside fixing line 50 so `Check(RawPkH)` formats as `c:expr_raw_pkh(...)`.

## Words I introduce

- **Wrapper alias**: a short Miniscript fragment name that stands for a base fragment wrapped in `c:` (`CHECKSIG`), such as `pk(K)` for `c:pk_k(K)` and `pkh(K)` for `c:pk_h(K)`.
- **Base type (`B` vs `K`)**: Miniscript's static type tag distinguishing a top-level boolean expression (`B`) from a raw public key or key-hash expression (`K`) that still needs a `c:` check wrapper.
- **RawPkH**: the Miniscript AST terminal holding a 20-byte `HASH160` digest without its preimage public key, produced when decoding scripts from chain data or parsing `expr_raw_pkh(...)`.

## Answer to TASK-112304 (`tests::expr_features`)

In `tests::expr_features` (`src/miniscript/mod.rs`, lines 1318-1334), both `from_str_ext` (lines 656-667) and `parse_with_ext` (lines 316-335) enforce `ms.ext_check(ext)?`. In `src/miniscript/analyzable.rs` (lines 42-81 and 236-251):

- `ExtParams::sane()` (used by `Miniscript::from_str` at `mod.rs:690-693` and `Miniscript::parse` at `mod.rs:370-373`) sets `raw_pkh: false`.
- `ExtParams::insane()` (used by `Miniscript::from_str_insane` at `mod.rs:647-649` and `Miniscript::parse_insane` at `mod.rs:305-307`) enables the five sanity relaxations (`top_unsafe`, `resource_limitations`, `timelock_mixing`, `malleability`, `repeated_pk`) while still keeping `raw_pkh: false`.
- Only `ExtParams::allow_all()` (`analyzable.rs:72-81`, `raw_pkh: true` at line 79) or a builder call `.raw_pkh()` sets `raw_pkh: true`, bypassing the `if !ext.raw_pkh && self.contains_raw_pkh()` rejection (`AnalysisError::ContainsRawPkh`).

Crucially, `tests::expr_features` passes only because line 1321 manually writes `"c:expr_raw_pkh({})"` with an explicit `c:` prefix and never calls `Display` (`ms.to_string()`) followed by `SegwitMs::from_str_ext(&ms.to_string(), &ExtParams::allow_all())`. Doing so fails immediately because of the `conditional_fmt` / `split_expression_name` mismatch documented below.

## Exact Root Cause and Code Walkthrough

1. **Formatter elides `'c'` for `Check(RawPkH)` in two places (`src/miniscript/astelem.rs`, lines 106-149):**
   - When formatting `Terminal::Check(sub)` (`ch == 'c'`), lines 108-124 treat `PkK`, `RawPkH`, and `PkH` symmetrically:
     - `Terminal::PkK(pk)` -> `"pk(<pk>)"` (L109-111)
     - `Terminal::RawPkH(pkh)` -> `"expr_raw_pkh(<pkh>)"` (L112-119)
     - `Terminal::PkH(pk)` -> `"pkh(<pk>)"` (L120-122)
   - When an outer wrapper (`a`, `v`, `j`, `n`, `t`, `u`, `l`) sits directly above `Check(RawPkH)`, lines 127-144 write the outer wrapper character, match `Some(('c', ms))` on `Terminal::PkK(_) | Terminal::PkH(_) | Terminal::RawPkH(_)` at L133-138, emit `":"`, and recurse into `sub` at L140-144 (which hits L112-119 and drops `'c'`). Thus `tvc:expr_raw_pkh(h)` prints `"tv:expr_raw_pkh(h)"`, `and_v(vc:expr_raw_pkh(h),older(1))` prints `"and_v(v:expr_raw_pkh(h),older(1))"`, and `or_b(pk(K),ac:expr_raw_pkh(h))` prints `"or_b(pk(K),a:expr_raw_pkh(h))"`.
2. **Parser omits `'expr_raw_pkh'` in both branches of `split_expression_name` (`src/miniscript/mod.rs`, lines 554-600):**
   - In the bare branch `(Some(name), None, _)` (L564-575), only `"pk"` -> `("pk_k", "c")` and `"pkh"` -> `("pk_h", "c")` receive the `'c'` wrapper; `"expr_raw_pkh"` falls into the `else` arm and returns `("expr_raw_pkh", "")`.
   - In the wrapped branch `(Some(wrap), Some(name), None)` (L576-594), only `"pk"` and `"pkh"` push `'c'` onto `wrap`; `"tv:expr_raw_pkh"` returns `("expr_raw_pkh", "tv")` instead of `("expr_raw_pkh", "tvc")`.
3. **Unwrapped `RawPkH` has `Base::K`, causing deterministic parse failures:**
   - `Terminal::from_tree` (`src/miniscript/astelem.rs`, lines 248-255, 322) maps `("expr_raw_pkh", 1)` to `Terminal::RawPkH(h)`, whose type is `Correctness::pk_h()` (`Base::K`, `Input::AnyNonZero`, `src/miniscript/types/mod.rs:422` and `src/miniscript/types/correctness.rs:139-146`), and passes it to `wrap_into_miniscript` (`src/miniscript/mod.rs:605-637`).
   - With no outer wrapper (`frag_wrap = ""`), `wrap_into_miniscript` returns a `Base::K` Miniscript, which `Miniscript::from_str_ext` (`mod.rs:662-664`) and `ScriptContext::top_level_type_check` (`src/miniscript/context.rs:273-276`) reject with `Error::NonTopLevel`.
   - With outer wrappers `v`, `a`, `j`, `n`, or `tv`, `wrap_into_miniscript` applies the innermost remaining wrapper directly to `Base::K` instead of `Base::B`, failing `cast_verify`, `cast_alt`, `cast_nonzero`, or `cast_zeronotequal` (`src/miniscript/types/mod.rs:428-435`, `src/miniscript/types/correctness.rs:170-278`) with `Error::TypeCheck(... ChildBase1(Base::K))`.
   - With outer wrappers `u` or `l`, `wrap_into_miniscript` (`mod.rs:628-629`) constructs `Terminal::OrI(ms, FALSE)` or `Terminal::OrI(FALSE, ms)`, which `Type::type_check` (`src/miniscript/types/mod.rs:455-459`) dispatches to `Correctness::or_i` (`src/miniscript/types/correctness.rs:421-435`), failing with `ErrorKind::ChildBase2(Base::K, Base::B)` (for `u:`) or `ErrorKind::ChildBase2(Base::B, Base::K)` (for `l:`).

## Reachability Without Opt-In `ExtParams` (`Interpreter::inferred_descriptor`)

Although `astelem.rs:118` carries a stale comment (`We do not support parsing these descriptors yet`), `expr_raw_pkh` parsing is implemented (`astelem.rs:252-254`), documented on `ExtParams`, unit-tested (`tests::expr_features`), and explicitly permitted at top level by `BareCtx::other_top_level_checks` (`src/miniscript/context.rs:732`). More importantly, `Interpreter::inferred_descriptor()` is a non-experimental public API that breaks on ordinary P2WSH, P2SH, and P2SH-P2WSH `pkh()` spends:

1. `Interpreter::from_txdata` (`src/interpreter/inner.rs:41-52`, P2WSH `L170-188`, P2SH-P2WSH `L280-307`, P2SH `L309-321`) decodes a witness or redeem script containing `DUP HASH160 <20B> EQUALVERIFY CHECKSIG` (such as `wsh(pkh(K))`, `sh(pkh(K))`, `sh(wsh(pkh(K)))`, or `wsh(and_v(v:pkh(K),older(1)))`) via `Miniscript::parse_with_ext(..., &ExtParams::allow_all())`, producing `Terminal::Check(Arc(Terminal::RawPkH(h)))`. (Bare P2PKH is handled separately by `spk.is_p2pkh()` and is unaffected.)
2. `Interpreter::inferred_descriptor_string()` (`src/interpreter/mod.rs:329-355`) formats `Inner::Script(ms, ScriptType::Wsh)` as `format!("wsh({})", ms)` (similarly `sh({})` and `sh(wsh({}))`), emitting `"wsh(expr_raw_pkh(<h>))"` or `"wsh(and_v(v:expr_raw_pkh(<h>),older(1)))"`.
3. `Interpreter::inferred_descriptor()` (`src/interpreter/mod.rs:442-444`) calls `Descriptor::from_str(&self.inferred_descriptor_string())`. `Descriptor::from_str` (`src/descriptor/mod.rs:985-1018`) makes checksums optional when `#` is absent and dispatches to `Wsh::from_tree` (`src/descriptor/segwitv0.rs:238-255`) or `Sh::from_tree` (`src/descriptor/sh.rs:84-106`), which calls `Miniscript::from_tree(top)` followed by `top_level_checks(&sub)`—without calling `ext_check`.
4. Thus `"wsh(c:expr_raw_pkh(<h>))"` parses cleanly through `Descriptor::from_str`, whereas `"wsh(expr_raw_pkh(<h>))"` emitted by `inferred_descriptor_string()` fails `Segwitv0::top_level_type_check` with `Error::NonTopLevel`, and `"wsh(and_v(v:expr_raw_pkh(<h>),older(1)))"` fails `cast_verify` with `Error::TypeCheck`.

## Independent Verification Results

Two independent clean-room stdlib `python3 -I` scripts verified the defect against `PIN-R4-net-miniscript`:

| Valid Input (`H = e9f171df53e04b270fa6271b42f66b0f4a99c5a2`) | `Display` Output (`conditional_fmt`) | Re-parse (`unpatched` and after `FND-018903` fix) |
|---|---|---|
| `c:expr_raw_pkh(H)` (`tests::expr_features`) | `expr_raw_pkh(H)` | `Err(NonTopLevel)` |
| `tvc:expr_raw_pkh(H)` | `tv:expr_raw_pkh(H)` | `Err(TypeCheck(ChildBase1(K)))` (`cast_verify`) |
| `uc:expr_raw_pkh(H)` | `u:expr_raw_pkh(H)` | `Err(TypeCheck(ChildBase2(K, B)))` (`Correctness::or_i`) |
| `lc:expr_raw_pkh(H)` | `l:expr_raw_pkh(H)` | `Err(TypeCheck(ChildBase2(B, K)))` (`Correctness::or_i`) |
| `jc:expr_raw_pkh(H)` | `j:expr_raw_pkh(H)` | `Err(TypeCheck(ChildBase1(K)))` (`cast_nonzero`) |
| `nc:expr_raw_pkh(H)` | `n:expr_raw_pkh(H)` | `Err(TypeCheck(ChildBase1(K)))` (`cast_zeronotequal`) |
| `and_v(vc:expr_raw_pkh(H),older(1))` | `and_v(v:expr_raw_pkh(H),older(1))` | `Err(TypeCheck(ChildBase1(K)))` (`cast_verify`) |
| `or_b(pk(K),ac:expr_raw_pkh(H))` | `or_b(pk(K),a:expr_raw_pkh(H))` | `Err(TypeCheck(ChildBase1(K)))` (`cast_alt`) |
| Controls (`pkh(K)`, `tv:pkh(K)`, `and_v(v:pkh(K),older(1))`, `or_b(pk(K),a:pkh(K))`) | identical alias forms | `Ok` (exact AST equality on 4/4) |

1. **Verification 1 (AST + full `Correctness` Base/Input simulation):** Confirmed 8/8 `Check(RawPkH)` expressions fail to re-parse both unpatched and after applying `FND-018903`'s exact fix (`astelem.rs:50` -> `"expr_raw_pkh("`), while 4/4 `pkh` controls pass and 8/8 `Check(RawPkH)` `Display` outputs round-trip identically once `"expr_raw_pkh"` is handled as a `'c'`-alias (or `'c'`-elision is removed from `conditional_fmt`).
2. **Verification 2 (programmatic source audit of `astelem.rs` and `mod.rs`):** Confirmed `conditional_fmt` elides `'c'` for `{"pk", "pkh", "expr_raw_pkh"}` (L106-124) and suppresses `'c'` under outer wrappers for `["PkK", "PkH", "RawPkH"]` (L127-138), whereas `split_expression_name` expands only `{"pk", "pkh"}` in both bare (L564-575) and wrapped (L576-594) branches, leaving `"expr_raw_pkh"` as the sole asymmetric gap.

## Distinction from Prior Work (`FND-018903` and `GRV-091293`)

- **`FND-018903` (finding, low, accepted):** Covered only the 1-character typo `"expr_raw_pk_h("` at `src/miniscript/astelem.rs:50` for **unwrapped** `Terminal::RawPkH` (returning `Error::Unexpected`). `FND-018903` never cited `split_expression_name` (`src/miniscript/mod.rs:554-600`) or outer-wrapper colon insertion (`astelem.rs:127-138`), and all three of its accepted reviews (`REV-002562`, `REV-002566`, `REV-002569`) assumed `c:expr_raw_pkh` worked properly. Applying `FND-018903`'s fix leaves 8/8 `Check(RawPkH)` failures untouched.
- **`GRV-091293` (graveyard null result on `TASK-111614`):** Not a finding; it observed the bare `Check(RawPkH)` wrapper loss while assuming the mismatch was already recorded by `FND-018903`, and did not examine outer wrappers (`astelem.rs:127-138`), the wrapped branch of `split_expression_name` (`mod.rs:576-594`), or `Interpreter::inferred_descriptor()`.

## Suggested Fix

Either:
1. Keep `c:` elision and make `expr_raw_pkh` a true alias matching `pkh`—rename unwrapped `RawPkH` in `conditional_fmt` (`astelem.rs:50`) and `FromTree` (`astelem.rs:252`) to `"expr_raw_pk_h"` (preserving `expr_raw_pkh` as the checked alias) and add `"expr_raw_pkh"` -> `("expr_raw_pk_h", "c")` in both branches of `split_expression_name` (`src/miniscript/mod.rs:564-594`), updating `tests::expr_features` (`mod.rs:1321`) accordingly; **or**
2. Remove the `'c'`-elision for `RawPkH` in `Terminal::conditional_fmt` (`src/miniscript/astelem.rs:112-119` and `L134`) alongside fixing `L50` to `"expr_raw_pkh("`, so `Check(RawPkH)` always formats explicitly as `"c:expr_raw_pkh(<h>)"` and `"tvc:expr_raw_pkh(<h>)"`, matching the existing `tests::expr_features` spelling.
