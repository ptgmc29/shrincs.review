---
id: "FND-142647"
type: "finding"
title: "Witness::cmp and Satisfaction::thresh add per-substack CompactSize varints and pick heavier stacks"
summary: "In rust-miniscript-dev src/miniscript/satisfy.rs, Witness::cmp, Satisfaction::thresh, and thresh_mall call witness_size on sub-expression stacks, adding a per-substack CompactSize varint (+2 B at >=253 items) that makes OrI and thresh pick heavier Tapscript witnesses."
authors: [12143774]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-112730"
lease: "LSE-162614"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): Witness::cmp, Satisfaction::thresh, and Satisfaction::thresh_mall add a standalone CompactSize item-count varint to every sub-expression witness stack, imposing a phantom +2-byte penalty on >=253-item sub-stacks even when sibling items push the concatenated witness past 252 items under both branches, violating Plan and Tr::get_satisfaction minimum-weight contracts on valid sane Tapscript leaves without affecting consensus validity or security."
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c, Ord for Witness<Placeholder<Pk>> (src/miniscript/satisfy.rs:786-802), Satisfaction::thresh (lines 1076-1093), and Satisfaction::thresh_mall (lines 1194-1205) compare and sort sub-expression witness stacks using witness_size(v) (src/util.rs:46-48), which adds varint_len(v.len()) (1 byte for <=252 items, 3 bytes for >=253 items) to each intermediate sub-stack even though Witness::combine (lines 933-943) and Satisfaction::concatenate_rev (lines 974-988) flatten all sub-stacks into one witness serialized with a single outer CompactSize count. Whenever sibling items already push the total witness item count to >=253 under both choices, a >=253-item sub-stack incurs a phantom +2-byte penalty relative to a <=252-item sub-stack, violating the documented minimum-weight contracts of Plan (src/plan.rs:216-218) and Tr::get_satisfaction / Tr::get_satisfaction_mall (src/descriptor/tr.rs:491-521). On two valid, sane, non-malleable Tapscript (0xc0) descriptors (s+h <= 522 <= 1000): (1) under tr(NUMS, and_v(v:or_i(multi_a(1, K_0..K_258), and_v(v:pk(X1), and_v(v:pk(X2), and_v(v:pk(X3), and_v(v:pk(X4), pk(X5)))))), multi_a(1, Y_0..Y_252))), Witness::cmp scores left 328 vs right 327 and selects the heavier right branch (18,269 vs 18,268 BIP 141 wire WU; Plan::witness_size() 18,265 vs 18,264; +2 WU with 258 keys in L); and (2) under tr(NUMS, thresh(1, utv:multi_a(1, K_0..K_253), a:and_b(pk(X1), a:and_b(pk(X2), a:and_b(pk(X3), a:and_b(pk(X4), s:pk(X5))))), a:multi_a(1, Y_0..Y_252))), both thresh and thresh_mall compute sort keys 321 vs 320 (true marginal deltas 319 vs 320) and select the heavier a:B1 branch (18,055 vs 18,054 wire WU; Plan::witness_size() 18,051 vs 18,050)."
targets:
  - "IMP-net-miniscript"
  - "COD-net-miniscript-psbt-mr-witness"
assumptions:
  - "A valid, sane, non-malleable Tapscript (0xc0) leaf contains an OrI or thresh with one >=253-item branch and one <=252-item branch alongside sibling items that keep total witness count >=253 under either branch (within Tapscript MAX_STACK_SIZE = 1000)."
  - "All signatures in both examples are 64-byte SIGHASH_DEFAULT Schnorr signatures; all keys are distinct."
  - "Static inspection of pinned sources and two independent stdlib python3 -I computations; no upstream or contributor code was compiled or executed."
evidence: "Verified at PIN-R4-net-miniscript commit 5365f5e14b8cd98ed564e226441faf93ed03565c: src/miniscript/satisfy.rs (blob 174d997c) L786-802 (Witness::cmp calls witness_size(v1)/witness_size(v2)), L933-943 (Witness::combine flattens Vec via extend), L974-988 (concatenate_rev), L1076-1093 (thresh sorts by witness_size(s) - witness_size(d)), L1194-1205 (thresh_mall), L1255/L1279 (minimum/minimum_mall); src/plan.rs (blob ce731cc6) L216-256 (Plan contract and witness_size); plus prose verification of src/util.rs L46-48 (witness_size adds varint_len(wit.len())), src/descriptor/tr.rs L491-521, and shrincsnet/bitcoin-dev (d8b78453, src/script/miniscript.h:329, miniscript.cpp:325-366) whose InputStack::size is strictly additive. Two independent python3 -I scripts (analytic ItemSize/CompactSize and explicit byte-level BIP 141 serialization) confirmed: Example 1 (s+h=515, script 17,586 B, CB 33 B): OrI sub-stack witness_size 328 vs 327 selects R (wire 18,269 vs 18,268 WU; Plan::witness_size 18,265 vs 18,264; tie with 258 keys wastes +2 WU: 18,235 vs 18,233); Example 2 (s+h=522, script 17,436 B, CB 33 B): thresh sort keys 321 vs 320 select a:B1 (wire 18,055 vs 18,054 WU; Plan::witness_size 18,051 vs 18,050)."
finder_confidence: 0.94
prior_art: "Distinct from FND-024430 (Witness Ord vs derived structural PartialEq/Eq contract on equal-weight stacks), FND-026959 (Placeholder::TapScript and TapControlBlock omitting per-item length varint prefixes in ItemSize, accounted for in our separate wire vs Plan figures), FND-005975 and FND-130407 (ItemSize for Vec<u8> omitting per-item length prefixes on P2MR/bdk-hashcover), FND-001341 on COD-net-miniscript-psbt-mr-witness (P2MR 0xc4 vs 0xc2 leaf choice), FND-019696 (thresh checking Witness::Impossible after mem::swap), FND-022146 (Terminal::Multi ECDSA excess-sig pruning), and FND-142527 (Terminal::MultiA early-break on 64- vs 65-byte Schnorr sigs). Directly answers TASK-112730 affirmatively by proving sub-stack item-count CompactSize varints in Witness::cmp, thresh, and thresh_mall invert branch selection. Checked upstream/main findings/ via git grep and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "786-802"
    symbol: "Ord for Witness<Placeholder<Pk>> (Witness::cmp)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L786-L802"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "1076-1093"
    symbol: "Satisfaction::thresh"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L1076-L1093"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "1194-1205"
    symbol: "Satisfaction::thresh_mall"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L1194-L1205"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "933-943"
    symbol: "Witness::combine"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L933-L943"
  - pin: "PIN-R4-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    lines: "216-256"
    symbol: "Plan, Plan::satisfaction_weight, Plan::witness_size"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L216-L256"
evidence_receipts:
  - claim: "Ord for Witness<Placeholder<Pk>> (Witness::cmp) compares sub-expression stacks via witness_size(v1) and witness_size(v2), each adding varint_len(v.len())."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only static inspection of src/miniscript/satisfy.rs lines 786-802 and src/util.rs lines 46-48; no Rust code compiled or executed."
  - claim: "Satisfaction::thresh and thresh_mall sort branches by witness_size(s) as i64 - witness_size(d) as i64, injecting varint_len(s.len()) - varint_len(d.len()) into each branch key."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of src/miniscript/satisfy.rs lines 1076-1093 and 1194-1205."
  - claim: "On two valid sane Tapscript descriptors, Witness::cmp and thresh select strictly heavier witnesses (18,269 vs 18,268 wire WU in OrI; 18,055 vs 18,054 wire WU in thresh)."
    pin_index: 4
    method: "derivation"
    result: "supports"
    limitations: "Verified by two independent stdlib python3 -I scripts (analytic ItemSize/CompactSize and explicit BIP 141 byte serialization)."
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "about"
    target: "COD-net-miniscript-psbt-mr-witness"
  - type: "cites"
    target: "FND-001341"
    note: "Prior witness-minimization finding on COD-net-miniscript-psbt-mr-witness covering P2MR 0xc4 vs 0xc2 leaf choice; distinct from this Tapscript sub-stack varint bug."
  - type: "cites"
    target: "FND-024430"
    note: "Covers Ord vs structural Eq inconsistency in Witness<Placeholder<Pk>>; distinct from per-substack varint_len overcharging across 252/253 items."
  - type: "cites"
    target: "FND-026959"
    note: "Covers missing per-item varint prefixes on Placeholder::TapScript and TapControlBlock in Plan::witness_size(); accounted for by reporting wire and Plan weights separately."
  - type: "cites"
    target: "FND-019696"
    note: "Covers Satisfaction::thresh checking Witness::Impossible after mem::swap; distinct from thresh/thresh_mall sort-key varint distortion."
follow_ups:
  - title: "Does Satisfaction::concatenate_rev silently accept mixed height-vs-time locktimes via cmp::max?"
    question: "In rust-miniscript-dev src/miniscript/satisfy.rs lines 974-988, Satisfaction::concatenate_rev merges timelocks via relative_timelock: cmp::max(self.relative_timelock, other.relative_timelock) and absolute_timelock: cmp::max(self.absolute_timelock, other.absolute_timelock) without checking whether the two locktimes have incompatible units (block height vs MTP time, which a single transaction nLockTime or input nSequence cannot simultaneously satisfy). On a descriptor parsed via parse_insane or combined across thresh/and_v when a satisfier returns true for both height and time locktimes, does concatenate_rev produce an unspendable satisfaction carrying only the enum-greater locktime instead of Witness::Impossible? Searched src/miniscript/satisfy.rs and src/plan.rs tests: neither tests concatenate_rev on mixed height/time locktime satisfactions."
    why: "Silently dropping one unit of a mixed-unit locktime conjunction during satisfaction or planning can emit a witness whose locktime fails consensus CLTV/CSV checks."
    targets: ["IMP-net-miniscript", "COD-net-miniscript-psbt-mr-witness"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does best_tap_spend overwrite an equal-weight leaf without checking timelocks or missing varints?"
    question: "In rust-miniscript-dev src/descriptor/tr.rs lines 948-964, best_tap_spend iterates desc.iter_scripts() and skips a candidate leaf only when min_wit_len.is_some() && Some(wit_size) > min_wit_len (line 959), unconditionally overwriting min_satisfaction on equality (Some(wit_size) == min_wit_len). When two Tapscript leaves tie in witness_size(wit) (including cases where one leaf has no timelocks and the later leaf requires an absolute/relative timelock, or where missing TapScript/TapControlBlock varint prefixes cause unequal serialized witnesses to tie), does best_tap_spend select the later timelocked or wire-heavier leaf? Searched src/descriptor/tr.rs and src/plan.rs tests: no test exercises equal-wit_size leaf tie-breaking in best_tap_spend."
    why: "Overwriting on equal wit_size can select a timelocked or wire-heavier leaf over an untimelocked or strictly cheaper sibling leaf."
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

In `rust-miniscript-dev`, `Plan` (`src/plan.rs`, lines 216-218) is documented to contain the cheapest spending path possible for the given `Assets`, and `Tr::get_satisfaction` and `Tr::get_satisfaction_mall` (`src/descriptor/tr.rs`, lines 491-521) are documented to return a satisfying witness with minimum weight.

## The issue

This finding concerns Tapscript branch weight comparison in `rust-miniscript-dev`, not SHRINCS itself. `Ord for Witness` (`src/miniscript/satisfy.rs`, lines 786-802), `Satisfaction::thresh` (lines 1076-1093), and `Satisfaction::thresh_mall` (lines 1194-1205) score intermediate sub-expression stacks using `witness_size`, which adds a standalone CompactSize item-count varint (1 byte up to 252 items, 3 bytes from 253 items) to each sub-stack. Because `Witness::combine` (lines 933-943) concatenates sub-stacks into one flat witness with only a single outer item-count varint, every sub-stack with at least 253 items suffers a phantom 2-byte penalty relative to shorter sub-stacks whenever sibling items already push the full witness past 252 items.

## Does it matter

On valid, sane, non-malleable Tapscript leaves, both `or_i` and `thresh` select a strictly heavier branch, inflating the serialized witness by 1 to 2 witness units per affected decision (scaling with `k` in `thresh`). Consensus validity and security are unaffected.

## What would fix it

Compare and sort intermediate sub-expression stacks by the sum of element sizes alone (`v.iter().map(ItemSize::size).sum()`), without adding `varint_len(v.len())`, matching Bitcoin Core's additive `InputStack::size` model; exact global wire optimality across the outer 252-to-253 item boundary would additionally require tracking item counts.

## Words I introduce

None.

## Detailed write-up

### Direct answer to TASK-112730

**Yes.** While `TASK-112730` asks about CompactSize varint discrepancies inside `Ord for Witness` (`src/miniscript/satisfy.rs:786-802`):

1. **Per-item element-length varints:** In `ItemSize for Placeholder` (`src/util.rs:19-39`, prose reference), ordinary Tapscript stack items (`SchnorrSigPk` at `size + 1` for 64/65 B, `PushZero` = 1, `PushOne` = 2, 32-byte hash preimages = 33) never cross 252 bytes; the two items that can cross 252 bytes (`Placeholder::TapScript` and `Placeholder::TapControlBlock`, `src/util.rs:35-36`) omit their element-length varint prefixes altogether, which is already recorded in `FND-026959` (and `FND-005975`/`FND-130407` for `Vec<u8>`).
2. **Per-substack item-count varints (this unfiled defect):** `Witness::cmp` (`src/miniscript/satisfy.rs:786-802`), `Satisfaction::thresh` (`L1076-1093`, specifically `L1083-1085`), and `Satisfaction::thresh_mall` (`L1194-1205`, specifically `L1201-1203`) call `witness_size(v)` (`src/util.rs:46-48`: `wit.iter().map(T::size).sum::<usize>() + varint_len(wit.len())`) on **sub-expression** stacks that are later flattened into a single witness vector by `Witness::combine` (`L933-943`) and `Satisfaction::concatenate_rev` (`L974-988`). Because a serialized witness has only **one** outer CompactSize item-count prefix, adding `varint_len(v.len())` to every sub-stack overcharges any sub-stack with `>= 253` items (`varint_len = 3`) by **`+2` bytes** relative to a sub-stack with `<= 252` items (`varint_len = 1`) whenever sibling items already push the total witness item count to `>= 253` under both alternatives.

### Two verified 100%-valid, sane, non-malleable Tapscript (`0xc0`) counterexamples

Both examples use distinct keys, 64-byte `SIGHASH_DEFAULT` Schnorr signatures, depth-0 Tapscript leaves (33-byte control block), and satisfy `ExtParams::sane()`, `Tap::check_local_consensus_validity` (`s + h <= 1000`), and `MAX_RECURSION_DEPTH = 402`. Every byte count below was confirmed by two independent clean-room `python3 -I` scripts (analytic `ItemSize`/`CompactSize` summation and explicit byte-array BIP 141 witness serialization). BIP 141 wire witness weights and `Plan::witness_size()` (`src/plan.rs:256`, which omits `varint_len(script.len())` and `varint_len(cb.len())` per `FND-026959`) are reported separately.

#### Example 1: `Witness::cmp` inversion in `OrI` (`minimum` and `minimum_mall`)

Descriptor: `tr(NUMS, and_v(v:or_i(L, R), C))` where:

- `L = multi_a(1, K_0..K_258)` (`259` keys, `B/Any/duesm`): satisfaction has 1x 64-byte sig (`65`) + 258x `PushZero` (`258`). Under `OrI` with `PushOne` (`2`), `L` has `260` items with item sum `325` B, so `witness_size(L) = 325 + varint_len(260) = 325 + 3 = 328`.
- `R = and_v(v:pk(X1), and_v(v:pk(X2), and_v(v:pk(X3), and_v(v:pk(X4), pk(X5)))))` (`5` keys, `B/AnyNonZero/ufsm`): satisfaction has 5x 64-byte sigs (`325`). Under `OrI` with `PushZero` (`1`), `R` has `6` items with item sum `326` B, so `witness_size(R) = 326 + varint_len(6) = 326 + 1 = 327`.
- `C = multi_a(1, Y_0..Y_252)` (`253` keys, `B/Any/duesm`): satisfaction has `253` items (`65 + 252 = 317` B).
- **Script sanity:** Root type `B/Any/ufsm` (`safe = true`, `non_malleable = true`), `s + h = 513 + 2 = 515 <= 1000`, `tree_height = 9 <= 402`, script size `17,586` B (`varint_len = 3`).
- **Branch inversion:** Both `Satisfaction::minimum` (`L1255`) and `Satisfaction::minimum_mall` (`L1279`) test `sat1.stack < sat2.stack` -> `328 < 327` (`false`), selecting **`R`** instead of **`L`** (both branches have `has_sig == true`, so `FND-004957` does not interfere):
  - **Concatenated script stack:** `L` = `513` items (`642 + 3 = 645` B) vs `R` = `259` items (`643 + 3 = 646` B).
  - **BIP 141 wire witness (`+2` items for TapScript + CB):** `L` = **`18,268` WU** (`515` items) vs selected `R` = **`18,269` WU** (`261` items) -> **`+1` WU waste**.
  - **`Plan::witness_size()` (`src/plan.rs:256`):** `L` = **`18,264`** vs selected `R` = **`18,265`** (**`+1` WU waste**).
  - With `258` keys in `L` (`script_size = 17,552` B), `witness_size(L) = 324 + 3 = 327 == 327 = witness_size(R)`; since `327 < 327` is `false`, `OrI` selects `R` and wastes **`+2` WU** (`18,235` vs `18,233` wire WU).

#### Example 2: `Satisfaction::thresh` and `Satisfaction::thresh_mall` inversion (strictly order-independent)

Descriptor: `tr(NUMS, thresh(1, B0, a:B1, a:B2))` where:

- `B0 = utv:multi_a(1, K_0..K_253)` (`254` keys; single colon -> `OrI(AndV(Verify(MultiA), True), False)`, `B/Any/duesm`):
  - Satisfaction `s0`: `255` items (`65 + 253 + 2 = 320` B) -> `witness_size(s0) = 320 + 3 = 323`.
  - Dissatisfaction `d0`: `1` item (`1` B) -> `witness_size(d0) = 1 + 1 = 2`.
  - Computed sort key: `323 - 2 = 321` (true marginal delta `320 - 1 = 319`; phantom `+2` penalty).
- `a:B1 = a:and_b(pk(X1), a:and_b(pk(X2), a:and_b(pk(X3), a:and_b(pk(X4), s:pk(X5)))))` (`W/Any/duesm`):
  - Satisfaction `s1`: `5` items (`325` B) -> `witness_size(s1) = 325 + 1 = 326`.
  - Dissatisfaction `d1`: `5` items (`5` B) -> `witness_size(d1) = 5 + 1 = 6`.
  - Computed sort key: `326 - 6 = 320` (true marginal delta `325 - 5 = 320`).
- `a:B2 = a:multi_a(1, Y_0..Y_252)` (`253` keys, unavailable signatures -> `s2 = Impossible`, `d2 = 253`x `PushZero`, `W/Any/duesm`).
- **Script sanity:** Root type `B/Any/duesm` (`safe = true`, `non_malleable = true`), `s + h = 513 + 9 = 522 <= 1000`, `tree_height = 11 <= 402`, script size `17,436` B (`varint_len = 3`).
- **Sort-key inversion:** `320 < 321`, so both `Satisfaction::thresh` (`L1083-1085`) and `Satisfaction::thresh_mall` (`L1201-1203`) place `a:B1` ahead of `B0` and select **`a:B1`**:
  - **Concatenated script stack:** `B0` = `513` items (`578 + 3 = 581` B) vs selected `a:B1` = `259` items (`579 + 3 = 582` B).
  - **BIP 141 wire witness:** `B0` = **`18,054` WU** (`515` items) vs selected `a:B1` = **`18,055` WU** (`261` items) -> **`+1` WU waste** (scales linearly with `k` in `thresh(k, ...)`).
  - **`Plan::witness_size()`:** `B0` = **`18,050`** vs selected `a:B1` = **`18,051`** (**`+1` WU waste**).

### Bitcoin Core comparison, fix scope, and reachability boundaries

- **Bitcoin Core contrast (prose only):** In `shrincsnet/bitcoin-dev` (`d8b78453361927175ce9c3c4465bd9294659f26a`, `src/script/miniscript.h:329`, `src/script/miniscript.cpp:325-366`), `InputStack::size` sums only element sizes (`in.size() + 1` per element) and adds `a.size += b.size` under `operator+`, never charging a per-substack item-count CompactSize varint.
- **Honest fix boundary:** Summing `v.iter().map(ItemSize::size).sum::<usize>()` without `varint_len` in `Witness::cmp`, `Satisfaction::thresh`, and `Satisfaction::thresh_mall` removes the phantom `+2`-byte penalty per sub-stack and matches Bitcoin Core's additive model. Achieving exact global wire optimality when one branch keeps the *outer* total witness count `<= 252` and the other crosses `>= 253` would require non-local item-count tracking.
- **Reachability boundaries:** Practically reachable on sane Tapscript (`0xc0`) leaves (`MAX_STACK_SIZE = 1000`); standard `Segwitv0` (`100`-item standardness cap) and `Legacy` (`201`-op / `520`-byte cap) cannot reach `>= 253` witness items in sane scripts, and `mr()` / `0xc2` `MuxLeaf` do not use `Witness::cmp` or `Satisfaction::thresh`.
