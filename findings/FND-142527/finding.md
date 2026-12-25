---
id: "FND-142527"
type: "finding"
title: "Terminal::MultiA stops at k signatures and selects a 65-byte Schnorr signature over a 64-byte one"
summary: "In rust-miniscript-dev src/miniscript/satisfy.rs (lines 1592-1632), Terminal::MultiA breaks out of thresh.iter().rev() at sig_count == thresh.k() without comparing Schnorr signature sizes (64 vs 65 bytes), inflating witness weight by +1 to +k WU and flipping OrI branch selection."
authors: [12143774]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-112886"
lease: "LSE-162493"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): Terminal::MultiA early-breaks at sig_count == thresh.k() instead of selecting the k smallest available Schnorr signatures, violating the minimum-weight contracts of Tr::get_satisfaction, Tr::get_satisfaction_mall, and Plan, inflating witness weight by +1 to +k WU (up to +499 WU in Tapscript), and flipping outer OrI branch selection and PSBT key origins without affecting transaction validity or security."
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c, Satisfaction::satisfy_helper for Terminal::MultiA (src/miniscript/satisfy.rs:1592-1632) iterates thresh.iter().rev().enumerate(), stores each available signature into sigs[i], and breaks immediately when sig_count == thresh.k() (lines 1605-1607) without inspecting remaining keys or comparing Schnorr signature sizes (64 bytes for SIGHASH_DEFAULT vs 65 bytes for explicit sighash) already carried in Placeholder::SchnorrSigPk(pk, sig_type, size) (lines 818-830; populated by Satisfier at src/plan.rs:155-161 and Assets/TaprootCanSign::sig_len at src/plan.rs:465-471, 578-593). Contrary to the minimum-weight contracts of Tr::get_satisfaction (src/descriptor/tr.rs:491-502), Tr::get_satisfaction_mall (lines 504-516), and Plan (src/plan.rs:216-218), when a later key in script order provides a 65-byte signature and an earlier key provides a 64-byte signature, MultiA selects the heavier signature: (1) on tr(NUMS, multi_a(1, A, B)) with 64-byte A and 65-byte B, BIP 141 wire witness weight is 173 WU instead of 172 WU (Plan::witness_size() 171 vs 170; Plan::satisfaction_weight() 175 vs 174), scaling up to +k WU (+499 WU for multi_a(499, 998)); and (2) on tr(NUMS, or_i(multi_a(2, A, B, C, D), multi_a(2, E, F, G, H))) with 64-byte A, B and 65-byte C, D, G, H, OrI compares 137 vs 136 stack WU instead of optimal 135 vs 136, selecting the heavier right branch (452 vs 451 wire WU; Plan::witness_size() 448 vs 447) and emitting tap_key_origins for G, H instead of A, B in Plan::update_psbt_input (src/plan.rs:321-370)."
targets:
  - "IMP-net-miniscript"
  - "COD-net-miniscript-psbt-mr-witness"
assumptions:
  - "A Tapscript multi_a(k, ...) leaf has more than k available Schnorr signatures with mixed byte lengths: at least one 64-byte SIGHASH_DEFAULT signature on an earlier key and at least one 65-byte explicit-sighash signature on a later key in script order."
  - "In the Plan path, caller supplies matching per-key TaprootCanSign::sighash_default values (true for 64 B, false for 65 B) so Placeholder::satisfy_self length assertions pass."
  - "Static inspection of pinned sources and two independent stdlib python3 -I serialization computations; no upstream or contributor code was compiled or executed."
evidence: "Verified at PIN-R4-net-miniscript commit 5365f5e14b8cd98ed564e226441faf93ed03565c: src/miniscript/satisfy.rs (blob 174d997c) L818-830 (Witness::signature stores size in Placeholder::SchnorrSigPk), L1249-1290 (minimum/minimum_mall), L1502-1519 (OrI), and L1592-1632 (Terminal::MultiA early break at L1605-1607); src/plan.rs (blob ce731cc6) L155-161, L216-256, L321-370, L465-471, L578-593; src/descriptor/tr.rs (blob d7c9c455) L491-521, L930-965. Two independent python3 -I scripts (analytic ItemSize/CompactSize and explicit BIP 141 byte-array serialization) confirmed exact weights: (1) tr(NUMS, multi_a(1, A, B)) (70 B script, 33 B CB): wire witness 173 vs 172 WU (+1), wire total 177 vs 176 WU, Plan::witness_size() 171 vs 170 (+1), Plan::satisfaction_weight() 175 vs 174; (2) tr(NUMS, or_i(multi_a(2, A, B, C, D), multi_a(2, E, F, G, H))) (279 B script, 33 B CB): OrI sub-stack witness_size 137 (buggy L) vs 136 (R) vs 135 (optimal L), flipping selection to R with wire witness 452 vs 451 WU (+1), Plan::witness_size() 448 vs 447 (+1), Plan::satisfaction_weight() 452 vs 451. Contrasted with shrincsnet/bitcoin-dev (d8b78453, src/script/miniscript.h:1264-1288, src/script/miniscript.cpp:357-358), whose Fragment::MULTI_A runs DP over all keys and selects smaller signatures."
finder_confidence: 0.93
prior_art: "Distinct from FND-022146 (3/3 valid, low), which covers pre-Tapscript ECDSA Terminal::Multi at src/miniscript/satisfy.rs:1546-1591 where max_by_key(|&(_, v)| v.len()) always compares length 1 (and REV-003501 explicitly noted Terminal::MultiA at L1592 takes a different code path); unlike ECDSA EcdsaSigPk, SchnorrSigPk already stores exact size and affects both Satisfier and Plan/Assets. Distinct from FND-001341 on COD-net-miniscript-psbt-mr-witness (which covers P2MR Mr::get_satisfaction and construct_mr_witness choosing 0xc4 ECC over 0xc2 PQC leaves by witness_size, unrelated to Tapscript 0xc0 Terminal::MultiA), FND-026959 (Placeholder::TapScript/TapControlBlock missing varint prefixes in Plan::witness_size(), accounted for in our separate wire vs Plan figures), FND-021759 (Placeholder::satisfy_self debug_assert on mismatched planned vs actual sig size), and FND-004957 (inverted allow_mall in best_tap_spend, bypassed because both branches have has_sig == true). Directly answers TASK-112886 affirmatively. Checked upstream/main findings/ via git grep and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "1592-1632"
    symbol: "Satisfaction::satisfy_helper (Terminal::MultiA)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L1592-L1632"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "806-831"
    symbol: "Witness::signature"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L806-L831"
  - pin: "PIN-R4-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    lines: "216-256"
    symbol: "Plan, Plan::satisfaction_weight, Plan::witness_size"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L216-L256"
  - pin: "PIN-R4-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    lines: "453-473"
    symbol: "TaprootCanSign::sig_len"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L453-L473"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "491-521"
    symbol: "Tr::get_satisfaction, Tr::get_satisfaction_mall"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L491-L521"
evidence_receipts:
  - claim: "Satisfaction::satisfy_helper (Terminal::MultiA) breaks out of thresh.iter().rev() as soon as sig_count == thresh.k() without inspecting remaining keys or signature sizes."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only static inspection of src/miniscript/satisfy.rs lines 1592-1632; no Rust code compiled or executed."
  - claim: "Witness::signature embeds exact Schnorr signature byte length (64 or 65) into Placeholder::SchnorrSigPk for both Satisfier and Assets/Plan."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Cross-checked against src/plan.rs lines 155-161, 465-471, and 578-593."
  - claim: "Early-breaking inflates multi_a(1, A, B) from 172 to 173 wire WU (Plan::witness_size 170 to 171) and flips or_i(multi_a(2, ...), multi_a(2, ...)) from 451 to 452 wire WU."
    pin_index: 4
    method: "derivation"
    result: "supports"
    limitations: "Verified by two independent stdlib python3 -I serialization and ItemSize scripts matching src/util.rs lines 19-48."
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "about"
    target: "COD-net-miniscript-psbt-mr-witness"
  - type: "cites"
    target: "FND-001341"
    note: "Prior witness-minimization finding on COD-net-miniscript-psbt-mr-witness covering P2MR 0xc4 vs 0xc2 leaf selection; distinct from this Tapscript 0xc0 Terminal::MultiA early-break bug."
  - type: "cites"
    target: "FND-022146"
    note: "Covers ECDSA Terminal::Multi excess-signature pruning at satisfy.rs:1546-1591; distinct from Tapscript Terminal::MultiA early-break at L1592-1632."
  - type: "cites"
    target: "FND-026959"
    note: "Covers missing CompactSize length prefixes on TapScript/TapControlBlock in Plan::witness_size(); accounted for in our separated wire vs Plan figures."
  - type: "cites"
    target: "FND-021759"
    note: "Covers Placeholder::satisfy_self debug_assert on planned vs actual Schnorr sig length; distinct from MultiA choosing a 65-byte key over a 64-byte key."
follow_ups:
  - title: "Does Assets::has_taproot_script_key return 65 instead of 64 when multiple CanSign entries match a key?"
    question: "In rust-miniscript-dev src/plan.rs lines 453-473, 521, and 565-593, Assets::keys is a BTreeSet<(bip32::KeySource, CanSign)> where TaprootCanSign derives Ord with sighash_default: bool (false < true), and both Assets::has_taproot_internal_key (lines 565-576) and Assets::has_taproot_script_key (lines 578-593) call self.keys.iter().find_map(...) returning the first matching entry's sig_len(). When two matching entries exist for the same key (for example, same KeySource with sighash_default false and true, or a parent wildcard path with sighash_default false alongside an exact child path with sighash_default true), does find_map return Some(65) instead of the minimum Some(64)? Searched src/plan.rs unit tests and bitcoind-tests/tests/test_desc.rs: neither tests multiple matching CanSign entries with differing sighash_default."
    why: "Returning 65 instead of 64 for a key that can sign with SIGHASH_DEFAULT inflates Plan::witness_size() and can flip branch selection in Descriptor::plan."
    targets: ["IMP-net-miniscript", "COD-net-miniscript-psbt-mr-witness"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does Assets::append silently overwrite a larger relative or absolute timelock when merging two Assets?"
    question: "In rust-miniscript-dev src/plan.rs lines 710-736, Assets::add delegates to Assets::append, which assigns self.relative_timelock = b.relative_timelock.or(self.relative_timelock) (line 734) and self.absolute_timelock = b.absolute_timelock.or(self.absolute_timelock) (line 735). If a caller merges two Assets values that both set relative_timelock or absolute_timelock (for example, adding a second Assets carrying a smaller timelock height or a mismatched height-vs-time unit), does append silently replace the earlier larger timelock instead of taking the maximum or rejecting incompatible units, causing Descriptor::plan to drop valid timelocked spending paths? Searched src/plan.rs unit tests and bitcoind-tests/tests/test_desc.rs: no test merges two Assets that both carry timelocks."
    why: "Silently replacing an earlier timelock during Assets::add can unexpectedly make timelocked spending branches unplannable or select a more expensive fallback path."
    targets: ["IMP-net-miniscript", "COD-net-miniscript-psbt-mr-witness"]
    severity_guess: "low"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon-high"
      role: "independent finding refutation pass"
---

## What the text says

In `rust-miniscript-dev`, `Tr::get_satisfaction` and `Tr::get_satisfaction_mall` (`src/descriptor/tr.rs`, lines 491-521) are documented to return a satisfying witness with minimum weight, and `Plan` (`src/plan.rs`, lines 216-218) is documented to contain the cheapest spending path possible for the given `Assets`. For Schnorr signatures, `Witness::signature` (`src/miniscript/satisfy.rs`, lines 818-830) records each signature's exact byte length (64 or 65 bytes).

## The issue

This finding concerns Tapscript `multi_a` satisfaction in `rust-miniscript-dev`, not SHRINCS itself. In `Satisfaction::satisfy_helper` (`src/miniscript/satisfy.rs`, lines 1592-1632), `Terminal::MultiA` iterates keys in reverse order and breaks as soon as `sig_count == thresh.k()` (lines 1605-1607). It never inspects remaining keys or compares signature byte lengths, so it picks a 65-byte explicit-sighash signature on a later key over an available 64-byte default-sighash signature on an earlier key.

## Does it matter

A `multi_a` witness is inflated by 1 witness unit per misplaced signature (up to `k` witness units). Inside an `or_i` script, that inflation can reverse branch selection so `Tr::get_satisfaction` and `Plan` choose a heavier branch and `Plan::update_psbt_input` populates key origins for the wrong signers. Transaction validity and security are unaffected.

## What would fix it

Collect all available signatures across `thresh.iter().rev()`, sort or select the `thresh.k()` entries with minimum signature size (breaking ties deterministically), and fill remaining slots with `Placeholder::PushZero`.

## Words I introduce

None.

## Detailed write-up

### Direct answer to TASK-112886

**Yes.** In `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, `Satisfaction::satisfy_helper` (`src/miniscript/satisfy.rs:1592-1632`) produces a strictly heavier witness whenever a `Terminal::MultiA` leaf has more than `k` available Schnorr signatures and a later key in script order provides a 65-byte explicit-sighash signature while an earlier key provides a 64-byte `SIGHASH_DEFAULT` signature.

### Mechanism and pinned code trace

1. **Per-signature Schnorr length is already tracked by both `Satisfier` and `Assets`/`Plan`:**
   - `Witness::signature` (`src/miniscript/satisfy.rs:806-831`, specifically `L818-827`) queries `sat.provider_lookup_tap_leaf_script_sig(pk, leaf_hash)` and stores `size` inside `Placeholder::SchnorrSigPk(pk.clone(), SchnorrSigType::ScriptSpend { leaf_hash: *leaf_hash }, size)`.
   - For runtime satisfaction (`Satisfier`), `impl AssetProvider for T` (`src/plan.rs:155-161`) returns `Satisfier::lookup_tap_leaf_script_sig(self, pk, leaf_hash).map(|s| s.to_vec().len())` — `64` for `SIGHASH_DEFAULT` and `65` for explicit sighash (such as `SIGHASH_ALL`).
   - For planning (`Assets`), `TaprootCanSign::sig_len` (`src/plan.rs:465-471`) returns `64` when `sighash_default == true` and `65` when `sighash_default == false`, returned by `Assets::has_taproot_script_key` (`src/plan.rs:578-593`) via `AssetProvider::provider_lookup_tap_leaf_script_sig` (`src/plan.rs:607-613`).
   - `ItemSize for Placeholder` (`src/util.rs:25-27`, prose reference) prices `Placeholder::SchnorrSigPk(_, _, size)` at `size + 1` (`65` for a 64-byte signature, `66` for a 65-byte signature) and `Placeholder::PushZero` (`L34`) at `1`.

2. **Early break in `Terminal::MultiA` ignores signature length:**
   - At `src/miniscript/satisfy.rs:1592-1632`, `Terminal::MultiA` allocates `sigs = vec![vec![Placeholder::PushZero]; thresh.n()]`, loops `for (i, pk) in thresh.iter().rev().enumerate()` (`L1596`), assigns `sigs[i] = sig`, increments `sig_count`, and immediately executes `if sig_count == thresh.k() { break; }` (`L1605-1607`).
   - Because `rev()` walks keys from the end of script order toward the beginning, the first `k` available signatures from the right are unconditionally kept even when earlier keys have strictly smaller 64-byte signatures.

3. **Documented minimum-weight contracts violated:**
   - `Tr::get_satisfaction` (`src/descriptor/tr.rs:491-502`) and `Tr::get_satisfaction_mall` (`L504-516`) promise "witness and scriptSig with minimum weight", calling `best_tap_spend` (`L930-965`) -> `ms.build_template` / `build_template_mall`.
   - `Plan` (`src/plan.rs:216-218`) promises "containing the cheapest spending path possible (considering the `Assets` given)".

### Concrete counterexamples and independent arithmetic verification

Both examples were verified by two independent clean-room `python3 -I` scripts: (A) analytic `ItemSize`/`CompactSize` summation and (B) explicit BIP 141 witness byte-array serialization. Because `FND-026959` showed `Placeholder::TapScript` and `Placeholder::TapControlBlock` (`src/util.rs:35-36`) omit their element-length CompactSize prefixes in `Plan::witness_size()` (`src/plan.rs:256`), BIP 141 wire witness weights and `Plan` weights are reported separately below.

#### Example 1: Direct witness weight inflation on `tr(NUMS, multi_a(1, A, B))`

- **Setup:** Single depth-0 Tapscript leaf `multi_a(1, A, B)` (`<32B A> OP_CHECKSIG <32B B> OP_CHECKSIGADD OP_1 OP_NUMEQUAL` = `70` bytes; depth-0 control block = `33` bytes). Key `A` has a 64-byte `SIGHASH_DEFAULT` signature; key `B` has a 65-byte `SIGHASH_ALL` signature.
- **Execution:** `thresh.iter().rev()` visits `B` first (`i = 0`), writes the 65-byte signature to `sigs[0]`, hits `sig_count == 1 == thresh.k()`, and breaks without querying `A`.
- **Exact weights:**
  - **BIP 141 wire witness field:** buggy `[65B, 0B, 70B script, 33B CB]` = `1 + 66 + 1 + 71 + 34 = 173` WU vs optimal `[0B, 64B, 70B script, 33B CB]` = `1 + 1 + 65 + 71 + 34 = 172` WU (**`+1` WU**; total input satisfaction weight including 1-byte empty `scriptSig` = **`177` vs `176` WU**).
  - **`Plan::witness_size()` (`src/plan.rs:256`):** buggy `1 + 66 + 1 + 70 + 33 = 171` vs optimal `1 + 1 + 65 + 70 + 33 = 170` (**`+1` WU**).
  - **`Plan::satisfaction_weight()` (`src/plan.rs:236`):** buggy `171 + 4 = 175` vs optimal `170 + 4 = 174` (**`+1` WU**).
- **Scaling:** For `multi_a(k, A_1..A_k, B_1..B_k)` where `A_1..A_k` sign 64 bytes and `B_1..B_k` sign 65 bytes, `MultiA` selects all `k` 65-byte signatures and wastes **`+k` WU**. Under Tapscript's `MAX_STACK_SIZE = 1000` (`s + h = n + 2 <= 1000`, `src/miniscript/context.rs:633-641`, `src/miniscript/types/extra_props.rs:277-282`), `k = 499, n = 998` is valid and wastes **`+499` WU**.

#### Example 2: Branch-selection inversion and wrong PSBT key origins in `or_i`

- **Setup:** Single depth-0 Tapscript leaf `tr(NUMS, or_i(multi_a(2, A, B, C, D), multi_a(2, E, F, G, H)))` with 8 distinct keys (`OP_IF` + `138` B `multi_a` + `OP_ELSE` + `138` B `multi_a` + `OP_ENDIF` = `279` bytes; `varint_len(279) = 3`; depth-0 CB = `33` bytes). Keys `A, B` sign 64 bytes (`sighash_default = true`); keys `C, D, G, H` sign 65 bytes (`sighash_default = false`); keys `E, F` are unavailable.
- **Execution in `Terminal::OrI` (`src/miniscript/satisfy.rs:1502-1519`):**
  - Left `multi_a(2, A, B, C, D)` breaks after visiting `D` and `C` (both 65 B), then `OrI` appends `Placeholder::PushOne` (`2` B): buggy left stack `witness_size` = `1 + 66 + 66 + 1 + 1 + 2 = 137` WU.
  - Right `multi_a(2, E, F, G, H)` picks `H` and `G` (both 65 B), then `OrI` appends `Placeholder::PushZero` (`1` B): right stack `witness_size` = `1 + 66 + 66 + 1 + 1 + 1 = 136` WU.
  - Optimal left (`B, A`, both 64 B) + `PushOne`: `1 + 1 + 1 + 65 + 65 + 2 = 135` WU.
  - Both `Satisfaction::minimum` (`L1255`) and `Satisfaction::minimum_mall` (`L1279`) check `sat1.stack < sat2.stack` (`137 < 136` is `false`; both branches have `has_sig == true`, so `FND-004957`'s inverted `allow_mall` in `tr.rs:933-940` does not alter the comparison) and select the **Right** branch (`G, H`) over the cheaper **Left** branch (`A, B`).
- **Exact weights and PSBT side effect:**
  - **BIP 141 wire witness field:** selected Right = `1 + 66 + 66 + 1 + 1 + 1 + (3 + 279) + (1 + 33) = 452` WU vs optimal Left = `1 + 1 + 1 + 65 + 65 + 2 + 282 + 34 = 451` WU (**`+1` WU**).
  - **`Plan::witness_size()`:** selected Right = `448` vs optimal Left = `447`; **`Plan::satisfaction_weight()`:** `452` vs `451`.
  - **`Plan::update_psbt_input` (`src/plan.rs:321-370`):** populates `input.tap_key_origins` with keys `G, H` instead of `A, B`.

### Pre-emption of the `satisfy.rs:1600-1604` comment and Bitcoin Core comparison

Lines 1600-1604 of `src/miniscript/satisfy.rs` explain not permuting equal-cost signatures for privacy by referencing Bitcoin Core's `MULTISIG` logic. That comment does not justify ignoring known 64-vs-65-byte size differences:

- In `shrincsnet/bitcoin-dev` (`d8b78453361927175ce9c3c4465bd9294659f26a`, prose comparison only), `Fragment::MULTI_A` (`src/script/miniscript.h:1264-1288`) runs dynamic programming over **all** keys in reverse order and combines candidates via `operator|` (`src/script/miniscript.cpp:357-358`: `a.size <= b.size ? a : b`), strictly preferring 64-byte signatures over 65-byte signatures across all positions while keeping deterministic tie-breaking.
- Within `rust-miniscript-dev` itself, `Satisfaction::thresh` (`src/miniscript/satisfy.rs:1076-1093`) and `MrLeaf::satisfy` (`src/descriptor/mr.rs:624-656`) already evaluate all available candidates and sort by size.

### Prior art and scope boundaries

- **Distinct from `FND-022146`:** `FND-022146` covers pre-Tapscript ECDSA `Terminal::Multi` (`src/miniscript/satisfy.rs:1546-1591`), where `max_by_key(|&(_, v)| v.len())` compares 1-element placeholder vectors and `Placeholder::EcdsaSigPk` does not track byte length (so `Plan` is unaffected). `Terminal::MultiA` (`L1592-1632`) is a separate match arm with early-break logic where `Placeholder::SchnorrSigPk` already carries exact length for both `Satisfier` and `Plan`/`Assets`.
- **Distinct from `FND-026959` and `FND-021759`:** `FND-026959` concerns missing CompactSize prefixes on `TapScript`/`TapControlBlock` in `ItemSize` (we separate wire vs `Plan` weights above); `FND-021759` concerns `Placeholder::satisfy_self` panicking when planned and actual Schnorr sizes disagree (in our examples, planned `TaprootCanSign::sighash_default` matches actual signature lengths).
- **Severity rationale (`low`):** No consensus, security, or spendability failure occurs; every produced witness is valid. The defect is a deterministic runtime violation of the documented minimum-weight contracts in `Tr::get_satisfaction`, `Tr::get_satisfaction_mall`, and `Plan`, matching the `low` row of `policy/severity.yaml`.
