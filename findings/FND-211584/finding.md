---
id: FND-211584
type: finding
title: concatenate_rev keeps timestamp and drops height lock for mixed absolute locktimes
summary: In rust-miniscript-dev, Satisfaction::concatenate_rev takes cmp::max of raw AbsLockTime values; with an AssetProvider accepting both units, a height plus time pair becomes a Plan whose absolute_timelock is only the timestamp, though no transaction can satisfy both.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-961266
lease: LSE-247640
finding_type: impl-bug
claim: In shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c, when a descriptor mixes height-based and time-based after() fragments in an and_v, and_b, or thresh conjunction and a custom AssetProvider returns true for both check_after calls, Satisfaction::concatenate_rev (src/miniscript/satisfy.rs L980-987) takes cmp::max of raw AbsLockTime values (src/primitives/absolute_locktime.rs L81-87) and keeps only the timestamp, because every time value is >= 500,000,000 and every height is below it. Descriptor::plan returns Ok with Plan::absolute_timelock equal to the timestamp instead of rejecting the unsatisfiable pair, and AssetProvider::check_after (src/plan.rs L102-106) lacks the one-unit requirement that Satisfier::check_after (src/miniscript/satisfy.rs L112-124) states.
targets:
- COD-net-miniscript-descriptor-mr-plan
- IMP-net-miniscript
claimed_severity: low
severity_argument: 'Low: with a mixed-unit descriptor that bypasses sanity_check and a custom AssetProvider whose check_after returns true for both units, Descriptor::plan returns Ok(Plan) with the height lock dropped, and a transaction built from Plan::absolute_timelock fails OP_CHECKLOCKTIMEVERIFY on the height branch. The built-in Assets provider and the Satisfier contract reject both units, so no signature/key compromise or invalid witness follows; this is an interface-validation gap on the planning path.'
assumptions:
- The descriptor reaches plan through the descriptor parser (Wsh::from_tree -> Miniscript::from_tree -> from_ast), which skips ext_check; the same mixed conjunction would be rejected by Miniscript::from_str and by Descriptor::sanity_check with HeightTimelockCombination.
- A custom type implements AssetProvider<DefiniteDescriptorKey> directly and returns true from check_after for both the height and time requirement; this is permitted because AssetProvider's documentation states no one-unit restriction.
- bitcoin 0.32.6 places height below 500,000,000 and timestamp at or above it, matching the pinned node's LOCKTIME_THRESHOLD at src/script/script.h L46-48.
- Static source inspection plus an exact Python transcription of the cited operations; the pinned crate was not compiled because no cargo/registry is available in the environment.
evidence: 'Pinned files and blob hashes: PIN-R4-net-miniscript src/miniscript/satisfy.rs 174d997ca366b47d6f5a84566074bb4e42537ba0 L112-124 (Satisfier one-unit MUST note), L980-987 (concatenate_rev cmp::max on both timelock Options), L1343-1356 (After arm sets Some(t) only when check_after true); src/plan.rs ce731cc6722bca63dd177c05cc49c5b3b0b9564f L32-43 (AssetProvider mirrors Satisfier), L102-106 (bare check_older/check_after, no one-unit note), L219-227 (Plan::absolute_timelock), L527-531 and L629-643 (Assets one stored lock and is_implied_by check); src/descriptor/mod.rs 258589b54074038be4c67f9edf8e6d81bf2ef988 L543-577 and L582-612 (plan/plan_mall return Ok only on Stack and copy merged absolute_timelock); src/miniscript/astelem.rs 7b738b9c97b73204af88302a3cf6707f3d407fd5 L261-270 (after parse); PIN-R4-net-node src/script/interpreter.cpp 2f3989308d270872db9e1c869b9084d232eb8925 L1980-2014 (CheckLockTime unit match), L636-673 (OP_CHECKLOCKTIMEVERIFY). Supplementary same-commit files read
  with blob hashes: src/primitives/absolute_locktime.rs e2373d781c31d5cf79fb55c130b843eed5853905 L45-87 (raw-u32 AbsLockTime Ord), src/script/script.h 08cd18f2a27ea968a9db49b50743c46b74eb5e30 L46-48 (LOCKTIME_THRESHOLD=500000000), src/miniscript/types/extra_props.rs 4f4a92840556d6799e5d037bc9fde0fb3171f0c6 L76-108, src/miniscript/analyzable.rs e8fa65cb7da052e90dcebc6765440c8df98fa6da L219-251, src/miniscript/mod.rs aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2 L603-667, src/descriptor/segwitv0.rs b04c1ad3a080d6202745572290c6087dede64bbf L237-250. Ran git hash-object on each pinned file and python3 check_mixed_absolute.py; output: boundary max height 499999999 < min time 500000000; custom provider accepts both -> Stack and Plan.absolute_timelock=500000001 with height 100 dropped; single stored Assets lock rejects cross-unit -> not_Stack; no nLockTime in boundary grid satisfies both CLTV checks; 999000 (height,time) pairs all pick time and fail one CLTV.'
finder_confidence: 0.93
prior_art: GRV-095792 (same commit, target IMP-net-miniscript) already traced raw AbsLockTime Ord through concatenate_rev and found that cmp::max keeps the time lock, but it concluded no defect because the Satisfier trait's one-unit note forbids a provider accepting both and built-in providers refuse cross-unit pairs; this check extends it to the AssetProvider trait actually used by Descriptor::plan, where check_after has no one-unit note, and shows Plan returns Ok with the dropped height. GRV-116628 verified only the built-in Assets provider and explicitly left custom Satisfier/AssetProvider unexamined. GRV-136122 and GRV-136216 describe Assets' single Option layout and the blanket provider for Satisfier, not a direct custom AssetProvider accepting both units. GRV-021682 noted the upstream concatenate_rev conflict fix is absent at the pin only for 0xc2/P2MR reachability. FND-030501 covers raw RelLockTime::Ord within one unit, not mixed absolute units. The remaining cited records (FND-168612,
  FND-177355, FND-177688, FND-177696, FND-177699, FND-177871, GRV-133559, GRV-133668, GRV-136139, GRV-135456, GRV-136208) concern other Mr/plan/Assets behaviours and do not address this path.
pins:
- pin: PIN-R4-net-miniscript
  path: src/miniscript/satisfy.rs
  blob: 174d997ca366b47d6f5a84566074bb4e42537ba0
  lines: 112-124
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L112-L124
- pin: PIN-R4-net-miniscript
  path: src/miniscript/satisfy.rs
  blob: 174d997ca366b47d6f5a84566074bb4e42537ba0
  lines: 980-987
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L980-L987
- pin: PIN-R4-net-miniscript
  path: src/miniscript/satisfy.rs
  blob: 174d997ca366b47d6f5a84566074bb4e42537ba0
  lines: 1343-1356
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L1343-L1356
- pin: PIN-R4-net-miniscript
  path: src/plan.rs
  blob: ce731cc6722bca63dd177c05cc49c5b3b0b9564f
  lines: 32-43
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L32-L43
- pin: PIN-R4-net-miniscript
  path: src/plan.rs
  blob: ce731cc6722bca63dd177c05cc49c5b3b0b9564f
  lines: 102-106
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L102-L106
- pin: PIN-R4-net-miniscript
  path: src/plan.rs
  blob: ce731cc6722bca63dd177c05cc49c5b3b0b9564f
  lines: 219-227
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L219-L227
- pin: PIN-R4-net-miniscript
  path: src/plan.rs
  blob: ce731cc6722bca63dd177c05cc49c5b3b0b9564f
  lines: 527-531
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L527-L531
- pin: PIN-R4-net-miniscript
  path: src/plan.rs
  blob: ce731cc6722bca63dd177c05cc49c5b3b0b9564f
  lines: 629-643
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L629-L643
- pin: PIN-R4-net-miniscript
  path: src/descriptor/mod.rs
  blob: 258589b54074038be4c67f9edf8e6d81bf2ef988
  lines: 543-577
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L543-L577
- pin: PIN-R4-net-miniscript
  path: src/descriptor/mod.rs
  blob: 258589b54074038be4c67f9edf8e6d81bf2ef988
  lines: 582-612
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L582-L612
- pin: PIN-R4-net-miniscript
  path: src/miniscript/astelem.rs
  blob: 7b738b9c97b73204af88302a3cf6707f3d407fd5
  lines: 261-270
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/astelem.rs#L261-L270
- pin: PIN-R4-net-node
  path: src/script/interpreter.cpp
  blob: 2f3989308d270872db9e1c869b9084d232eb8925
  lines: 1980-2014
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1980-L2014
- pin: PIN-R4-net-node
  path: src/script/interpreter.cpp
  blob: 2f3989308d270872db9e1c869b9084d232eb8925
  lines: 636-673
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L636-L673
links:
- type: about
  target: COD-net-miniscript-descriptor-mr-plan
- type: cites
  target: GRV-095792
- type: cites
  target: GRV-116628
- type: cites
  target: GRV-136122
- type: cites
  target: GRV-136216
- type: cites
  target: GRV-021682
- type: cites
  target: FND-030501
- type: cites
  target: FND-168612
- type: cites
  target: FND-177355
- type: cites
  target: FND-177688
- type: cites
  target: FND-177696
- type: cites
  target: FND-177699
- type: cites
  target: FND-177871
- type: cites
  target: GRV-133559
- type: cites
  target: GRV-133668
- type: cites
  target: GRV-136139
- type: cites
  target: GRV-135456
- type: cites
  target: GRV-136208
---

# concatenate_rev keeps timestamp and drops height lock for mixed absolute locktimes

## What the text says

In rust-miniscript-dev, src/miniscript/satisfy.rs lines 980-987 merges absolute timelocks with cmp::max. The absolute locktime type orders them by raw consensus value. src/descriptor/mod.rs lines 547-577 returns a plan when the merged stack is Stack and copies the merged lock into Plan::absolute_timelock. src/plan.rs lines 102-106 leaves AssetProvider::check_after without the one-unit note that src/miniscript/satisfy.rs lines 112-124 gives Satisfier::check_after.

## The issue

This is a defect in the Miniscript planning library, not the SHRINCS scheme. A block height is below 500,000,000 and a timestamp is at or above it, so cmp::max always keeps the timestamp. When a custom AssetProvider answers true to both check_after calls on and_v, and_b, or thresh of after(100) and after(500000001), both branches become Stack, concatenate_rev records only 500000001, and Descriptor::plan returns Ok with the height lock dropped instead of rejecting the conflict.

## Does it matter

A caller setting nLockTime from Plan::absolute_timelock gets a plan that reports success although no transaction can satisfy both OP_CHECKLOCKTIMEVERIFY checks. This needs a mixed-unit descriptor that bypasses sanity_check and a custom AssetProvider; the built-in Assets provider rejects the other unit today.

## What would fix it

In concatenate_rev, when both absolute timelocks are present and one is a height-based lock while the other is time-based, return Witness::Impossible instead of taking a maximum. Also give AssetProvider::check_after the one-unit requirement its Satisfier counterpart states.

## Words I introduce

None.

# Lease LSE-247640 — mixed height/time absolute timelocks in Satisfaction::concatenate_rev

Baseline R4. Pinned target: `PIN-R4-net-miniscript`, `shrincsnet/rust-miniscript-dev` at
`5365f5e14b8cd98ed564e226441faf93ed03565c`, plus `PIN-R4-net-node`, `shrincsnet/bitcoin-dev` at
`d8b78453361927175ce9c3c4465bd9294659f26a`.

## Answer

Yes. When a descriptor has a conjunction (`and_v`, `and_b`, or `thresh` with k > 1) containing a
height-based `after()` and a time-based `after()` and the caller supplies a custom `AssetProvider`
whose `check_after` returns true for both, `Satisfaction::concatenate_rev` takes `cmp::max` of the
two raw `AbsLockTime` values. Every timestamp (>= 500,000,000) sorts above every height
(< 500,000,000), so the merged `Satisfaction.absolute_timelock` is the timestamp and the height
lock is dropped. `Descriptor::plan` and `plan_mall` return `Ok(Plan)` with `Plan::absolute_timelock`
equal to the timestamp. No transaction `nLockTime` can satisfy both CLTV checks, because the node's
`CheckLockTime` requires both operands to be on the same side of `LOCKTIME_THRESHOLD`. The conflict
should make the branch `Witness::Impossible` (as upstream miniscript later did in commit
`013ad7d`, noted by GRV-021682), or `AssetProvider::check_after` should carry and enforce the
one-unit precondition the sibling `Satisfier::check_after` documents.

This is a defect in the pinned `rust-miniscript-dev` planning code, not in the SHRINCS scheme.
The built-in `Assets` provider stores only one absolute timelock and rejects the other unit through
`is_implied_by`, so ordinary callers do not hit it; the gap is the unchecked custom `AssetProvider`
extension point and the `concatenate_rev` merge.

## Pinned lines checked (allowed source list)

All blob hashes were recomputed with `git hash-object` against the pinned trees.

- `PIN-R4-net-miniscript`, `src/miniscript/satisfy.rs` (blob `174d997ca366b47d6f5a84566074bb4e42537ba0`):
  - L112-124: `Satisfier::check_older` / `check_after` NOTE requiring a mixed descriptor
    implementation to allow only one unit, "Allowing both could cause miniscript to construct an
    invalid witness."
  - L980-987: `Satisfaction::concatenate_rev` uses
    `relative_timelock: cmp::max(...)` and `absolute_timelock: cmp::max(...)`.
  - L1343-1356: `Terminal::After(t)` sets `(Witness::empty(), Some(t))` only when
    `stfr.check_after(t.into())` is true; otherwise `Impossible` (root_has_sig) or `Unavailable`.
- `PIN-R4-net-miniscript`, `src/plan.rs` (blob `ce731cc6722bca63dd177c05cc49c5b3b0b9564f`):
  - L32-43: `AssetProvider` "mirrors the Satisfier trait" but has no one-unit note anywhere.
  - L102-106: `check_older` and `check_after` are bare default-false methods with no NOTE.
  - L219-227: `Plan` fields `absolute_timelock: Option<absolute::LockTime>` and
    `relative_timelock`.
  - L629-643: `Assets::check_older` / `check_after` return `s.is_implied_by(stored)` against its one
    stored lock (same-unit implication in bitcoin 0.32.6; false across units).
  - L527-531: `Assets` has one `Option` per timelock kind.
- `PIN-R4-net-miniscript`, `src/descriptor/mod.rs` (blob `258589b54074038be4c67f9edf8e6d81bf2ef988`):
  - L543-577: `Descriptor::plan(self, provider: &P)` returns `Ok(Plan)` when the satisfaction stack
    is `Stack`, copying `satisfaction.absolute_timelock.map(Into::into)` into
    `Plan.absolute_timelock`. L582-612 is the same for `plan_mall`.
- `PIN-R4-net-miniscript`, `src/miniscript/astelem.rs` (blob `7b738b9c97b73204af88302a3cf6707f3d407fd5`):
  - L261-270: `after(n)` parses through `AbsLockTime::from_consensus(n)`.
- `PIN-R4-net-node`, `src/script/interpreter.cpp` (blob `2f3989308d270872db9e1c869b9084d232eb8925`):
  - L1980-2014: `CheckLockTime` fails unless transaction `nLockTime` and script value are on the
    same side of `LOCKTIME_THRESHOLD`, then enforces `nLockTime <= tx.nLockTime`. L636-673 is
    `OP_CHECKLOCKTIMEVERIFY`.
- `PIN-R4-net-node`, `src/script/script.h` (blob `08cd18f2a27ea968a9db49b50743c46b74eb5e30`):
  - L46-48: `LOCKTIME_THRESHOLD{500'000'000}`; below is block height, otherwise UNIX timestamp.
    (Used as supplementary same-commit file; not in `sources.txt`'s pin list.)

## Supplementary same-commit files (used for reasoning, not cited as pins)

These files are at the same pinned commits but are not among the 13/47 files `sources.txt` permits
as pins; they are named here for the next reader and for reproducibility tests that cite them as
supplementary repository files:

- `src/primitives/absolute_locktime.rs` (blob `e2373d781c31d5cf79fb55c130b843eed5853905`), L45-87:
  `AbsLockTime::from_consensus` accepts 1..=0x8000_0000; `Ord` compares
  `self.0.to_consensus_u32()` raw values; `is_block_height`/`is_block_time` delegate to bitcoin.
- `src/miniscript/types/extra_props.rs` (blob `4f4a92840556d6799e5d037bc9fde0fb3171f0c6`),
  L76-108: `TimelockInfo::combine_threshold` sets `contains_combination` when k > 1 and children
  mix height/time CLTV units (or CSV units).
- `src/miniscript/analyzable.rs` (blob `e8fa65cb7da052e90dcebc6765440c8df98fa6da`), L219-251:
  `sanity_check` and `ext_check` reject `HeightTimelockCombination` when
  `has_mixed_timelocks()`.
- `src/miniscript/mod.rs` (blob `aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2`), L603-667:
  `Miniscript::from_str` / `from_str_ext` runs `ext_check(&ExtParams::sane())`; the descriptor
  parsers call `Miniscript::from_tree` -> `from_ast`, which only type-checks. Thus descriptor
  strings can carry a mixed-unit conjunction past `Descriptor::from_str` unless the caller also
  calls `Descriptor::sanity_check`.
- `src/descriptor/segwitv0.rs` (blob `b04c1ad3a080d6202745572290c6087dede64bbf`), L237-250:
  `Wsh::from_tree` calls `Miniscript::from_tree` then `Segwitv0::top_level_checks`.

## Reproduction

`check_mixed_absolute.py` (kept alongside this report) is a Python transcription of the pinned
operations: raw `AbsLockTime::Ord`, `Option` max in `concatenate_rev`, the `After` arm, the
single-valued `Assets::is_implied_by` rule, and the node's `CheckLockTime` unit rule. Command:

```
python3 check_mixed_absolute.py
```

Output:

```
boundary: max height 499999999 < min time 500000000; raw Ord keeps time
custom provider accepts both: Stack, Plan.absolute_timelock = 500000001 (height 100 dropped)
single stored height 100: check_after(height)=True check_after(time)=False -> not_Stack
single stored time 500000001: check_after(height)=False check_after(time)=True -> not_Stack
CLTV: no nLockTime in grid satisfies both after(100) and after(500000001)
checked 999000 (height,time) pairs: max always time, never satisfies both
```

Limits: no `cargo` binary or local crates registry is present in this lease environment (only
`rustc 1.85.1`), so the pinned crate was not compiled or executed; the check is an exact
line-by-line model of the cited code plus static reading. The model does not depend on random or
networked inputs.

## Relation to prior records

- `GRV-095792` (R4, same commit, target `IMP-net-miniscript`) already asked almost the same
  question. It concluded that `cmp::max` would keep the time lock, but that every one-lock
  satisfier rejects the other unit and only a custom satisfier (forbidden by the L112-124
  `Satisfier` contract) or a two-lock tuple reaches the merge. It did not examine the
  `AssetProvider` trait used by `Descriptor::plan`, whose `check_after` has no one-unit note, nor
  the `Plan` result.
- `GRV-116628` (R4, target `COD-net-miniscript-descriptor-mr-plan`) verified `Assets` rejects
  cross-unit requirements and explicitly stopped at "Only the `Assets` provider was examined;
  custom `Satisfier` or `AssetProvider` implementations outside this question were not evaluated."
- `GRV-136122` and `GRV-136216` on this target describe `Assets` fields/derives and the blanket
  `AssetProvider` for `Satisfier`; neither treats a custom `AssetProvider` that returns true for
  both units.
- `GRV-021682` noted that upstream commit `013ad7d` "Mark timelock kind conflicts as
  Witness::Impossible in concatenate_rev" is absent at the pin, but only considered 0xc2/P2MR
  reachability.
- `FND-030501` covers raw `RelLockTime::Ord` within one unit; `FND-177871`, `FND-177696`,
  `FND-177699`, `FND-177688`, `FND-177355`, `GRV-133559`, `GRV-133668`, `GRV-136139`,
  `GRV-136208`, `GRV-135456` are adjacent planning/Mr/Assets records and do not address this
  mixed-unit absolute path.

## Files read

Context records in `context/records/`: FND-168612, FND-177355, FND-177688,
GRV-135456, GRV-136139, GRV-136208. Context metadata: 1-topic_synthesis.json, 2-context_pack.json,
3-lineage_tree.json, 4-duplicate_check.json, graveyard.md, similar.md.

Records read from `/data/repo`: GRV-095792, GRV-116628, GRV-095847, GRV-095792, GRV-113872,
GRV-117237, GRV-116990, GRV-096120, GRV-096148, GRV-021682, GRV-136122, GRV-136216, GRV-133559,
GRV-133668, FND-030501 (and review REV-005035), FND-025934, FND-167603, FND-162187, FND-177696,
FND-177699, FND-177871, TASK-112766, TASK-112598, TASK-112592.


## Script check_mixed_absolute.py

```python
#!/usr/bin/env python3
"""Exact model of the pinned rust-miniscript paths for mixed height/time after().

Lines modelled (PIN-R4-net-miniscript, commit 5365f5e1):
  src/primitives/absolute_locktime.rs L45-87: AbsLockTime range + Ord on raw u32
  src/miniscript/satisfy.rs L980-987: concatenate_rev uses cmp::max on Option<AbsLockTime>
  src/miniscript/satisfy.rs L1343-1356: After arm, Some(t) only when check_after true
  src/plan.rs L629-643: Assets::check_after via is_implied_by (same unit and req <= stored)
  src/plan.rs L102-106: AssetProvider::check_after has no one-unit requirement note
  src/descriptor/mod.rs L547-579: Plan returned iff satisfaction.stack is Stack
  PIN-R4-net-node src/script/interpreter.cpp L1980-2014: CheckLockTime unit match
"""
THRESHOLD = 500_000_000          # bitcoin absolute LOCK_TIME_THRESHOLD
MIN = 1
MAX = 0x8000_0000                # pinned MAX_ABSOLUTE_LOCKTIME

def is_height(n): return n < THRESHOLD
def is_time(n): return n >= THRESHOLD

def abs_from_consensus(n):
    return n if MIN <= n <= MAX else None

def abs_ord_cmp(a, b):
    # AbsLockTime::cmp compares to_consensus_u32 raw values
    return (a > b) - (a < b)

def opt_max(a, b):
    # Option Ord: None < Some(_), Some compared by AbsLockTime::Ord
    if a is None: return b
    if b is None: return a
    return a if abs_ord_cmp(a, b) >= 0 else b

def assets_is_implied_by(req, stored):
    # bitcoin 0.32.6 absolute::LockTime::is_implied_by:
    # same unit and req <= stored, false across units
    return (is_height(req) == is_height(stored)) and req <= stored

def after_arm(t, check_after_result):
    # Terminal::After(t)
    if check_after_result:
        return dict(stack='Stack', absolute_timelock=t)
    return dict(stack='Impossible_or_Unavailable', absolute_timelock=None)

def concatenate_rev(left, right):
    stack = 'Stack' if left['stack']=='Stack' and right['stack']=='Stack' else 'not_Stack'
    return dict(stack=stack,
                absolute_timelock=opt_max(left['absolute_timelock'], right['absolute_timelock']))

# 1. Boundary: every height < every time
assert all(h < t for h in (1, 100, THRESHOLD-1) for t in (THRESHOLD, THRESHOLD+1, MAX))
# Ord raw: time always greater
assert abs_ord_cmp(THRESHOLD-1, THRESHOLD) < 0
assert abs_ord_cmp(100, 500_000_001) < 0
print("boundary: max height %d < min time %d; raw Ord keeps time" % (THRESHOLD-1, THRESHOLD))

H, T = 100, 500_000_001
assert abs_from_consensus(H) == H and is_height(H)
assert abs_from_consensus(T) == T and is_time(T)

# 2. Custom AssetProvider returning true for both check_after calls
left = after_arm(H, True)
right = after_arm(T, True)
joined = concatenate_rev(left, right)
assert left['absolute_timelock'] == H and right['absolute_timelock'] == T
assert joined['stack'] == 'Stack'
assert joined['absolute_timelock'] == T
print("custom provider accepts both: Stack, Plan.absolute_timelock = %d (height %d dropped)" % (joined['absolute_timelock'], H))

# 3. Honest single-valued Assets provider (one stored lock) cannot make both Stacks
for stored in (H, T):
    ok_h = assets_is_implied_by(H, stored)
    ok_t = assets_is_implied_by(T, stored)
    l = after_arm(H, ok_h); r = after_arm(T, ok_t)
    j = concatenate_rev(l, r)
    assert not (ok_h and ok_t) and j['stack'] != 'Stack'
    print("single stored %s %d: check_after(height)=%s check_after(time)=%s -> %s" %
          ('height' if is_height(stored) else 'time', stored, ok_h, ok_t, j['stack']))

# 4. On-chain CheckLockTime: no nLockTime can satisfy both a height and a time CLTV
def cltv_ok(script_n, tx_nlock):
    # pinned bitcoin-dev CheckLockTime unit match then n <= locktime (ignoring finality)
    same_unit = (is_height(tx_nlock) == is_height(script_n))
    return same_unit and script_n <= tx_nlock

# exhaustive over representative grid covers both sides of threshold
grid = [0, 1, H, THRESHOLD-1, THRESHOLD, T, MAX]
assert all(not (cltv_ok(H, x) and cltv_ok(T, x)) for x in grid)
print("CLTV: no nLockTime in grid satisfies both after(%d) and after(%d)" % (H, T))

# 5. Exhaustive small consistency: for every height h in 1..999 and time t in threshold..threshold+999
#    raw max is always t, and max(t) cannot satisfy the height CLTV.
count = 0
for h in range(1, 1000):
    for t in range(THRESHOLD, THRESHOLD + 1000):
        assert opt_max(h, t) == t
        assert not (cltv_ok(h, opt_max(h, t)) and cltv_ok(t, opt_max(h, t)))
        count += 1
print("checked %d (height,time) pairs: max always time, never satisfies both" % count)
```
