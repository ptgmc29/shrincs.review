---
id: FND-211561
type: finding
title: Taproot planning short-circuits to key spend despite a cheaper script leaf
summary: Tr::plan_satisfaction returns the key-spend Satisfaction whenever provider_lookup_tap_key_spend_sig returns Some, before evaluating script leaves. A custom provider reporting a key-spend size above 131 bytes gets a heavier plan than a sane pk leaf, contrary to Plan's cheapest-path documentation.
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
task: TASK-961258
lease: LSE-247616
finding_type: impl-bug
claim: Tr::plan_satisfaction returns the key-spend Satisfaction immediately when provider_lookup_tap_key_spend_sig returns Some, without comparing its witness weight against script leaves. On a sane tr(K,pk(A)) descriptor, a custom AssetProvider reporting a key-spend size above 131 bytes receives the heavier key-spend plan even though the leaf has a smaller witness, contrary to Plan's documented cheapest-path guarantee.
targets:
- COD-net-miniscript-descriptor-mr-plan
- IMP-net-miniscript
claimed_severity: low
severity_argument: 'Low under policy/severity.yaml ("A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect"): the plan reports a heavier weight and selects a non-cheapest path only when a caller supplies a custom AssetProvider returning a key-spend size above 131 bytes (outside BIP 340''s 64/65) or builds a signature-free leaf through public unchecked constructors. Built-in Assets and the blanket Satisfier implementation return only 64 or 65, so no consensus validity, key secrecy, or theft consequence follows; the effect is overestimated plan weight and a suboptimal path choice.'
assumptions:
- A caller implements the public AssetProvider trait and returns Some(200) from provider_lookup_tap_key_spend_sig and Some(64) from provider_lookup_tap_leaf_script_sig for a sane tr(K,pk(A)) descriptor parsed normally.
- The provider-reported usize values are trusted, as the trait documents only 'return its size' and imposes no BIP 340 length check; built-in Assets and the blanket Satisfier implementation return only 64 or 65.
- The signature-free leaf trigger requires constructing an insane Miniscript (for example via from_str_insane) and passing it through TapTree::Leaf and Tr::new or Descriptor::new_tr; the normal tr() string parser rejects such a leaf as unsafe.
- No Rust build was possible because cargo is not installed and no offline dependency registry is available; verification is static reading of the pinned files plus the Python arithmetic in check_weight.py.
evidence: 'Static reading of PIN-R4-net-miniscript (shrincsnet/rust-miniscript-dev 5365f5e14b8cd98ed564e226441faf93ed03565c): src/descriptor/tr.rs (blob d7c9c4556a94a61ffcddbe29c937e94e03e65a89) L577-601 (plan_satisfaction and plan_satisfaction_mall delegate to best_tap_spend), L898-968 (best_tap_spend returns the key-spend Satisfaction at L911-921 on Some and only loops over iter_scripts at L932 in the else branch; leaf witnesses get TapScript and TapControlBlock appended and are compared with witness_size at L949-963), L492-519 and L545-574 (the satisfaction path shares the key-spend short-circuit and pick_satisfaction comments that a key spend is always cheapest); src/plan.rs (blob ce731cc6722bca63dd177c05cc49c5b3b0b9564f) L32-53 (AssetProvider lookup methods return Option<usize> with no length bound), L143-162 (blanket Satisfier impl returns s.to_vec().len()), L214-217 (Plan documented as containing the cheapest spending path possible considering the Assets given), L241-267 (satisfaction_weight
  and witness_size), L437-471 (TaprootCanSign::sig_len returns 64 or 65), L565-611 (Assets::has_taproot_internal_key and has_taproot_script_key return that sig_len); src/descriptor/mod.rs (blob 258589b54074038be4c67f9edf8e6d81bf2ef988) L254-257 (new_tr does not call sanity_check), L543-577 (plan dispatches the Tr arm to plan_satisfaction without calling sanity_check and accepts any Witness::Stack); src/miniscript/satisfy.rs (blob 174d997ca366b47d6f5a84566074bb4e42537ba0) L989-1027 (build_template) and L1397-1402 (Terminal::True yields Witness::empty); src/miniscript/mod.rs (blob aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2) L647-666 and L685-693 (from_str_insane versus sane from_str); src/util.rs (blob d73446db6145935a5c7a24d62a581136cecaf27c, an unlisted helper file in the same pin checkout) L19-39 and L46-48 (Placeholder ItemSize and witness_size); src/miniscript/analyzable.rs (blob e8fa65cb7da052e90dcebc6765440c8df98fa6da, unlisted helper) L179-181 and L235-238 (requires_sig is ty.mall.safe
  and ExtParams::sane rejects SiglessBranch). Python3 script check_weight.py (stdlib only) computed key path 202 bytes versus pk(A) leaf 133 bytes for provider sizes 200 and 64; 66/67 versus minimum signed leaf 133/134 for valid BIP 340 sizes; and signature-free leaf 1 at 35 bytes versus key path 66 bytes. Existing tests src/plan.rs L957-1068 use built-in Assets only and expect the key path 70 versus leaf weights 169, 238, and 203; no test supplies a custom oversized provider or a signature-free leaf. No Rust build or test run was possible: cargo is not installed and there is no offline crate registry.'
finder_confidence: 0.9
prior_art: 'GRV-041579 (R4) already records that best_tap_spend takes the key path exactly when provider_lookup_tap_key_spend_sig returns Some and treats that as the plan following the provider, but its subject is mux-leaf exclusion and it does not examine a provider-declared key-spend size larger than a satisfiable 0xc0 leaf or the weight guarantee in Plan''s documentation; this check answers that open weight-comparison case. GRV-136216 (R4) shows planning asks the key-spend lookup first and templates leaves only if it declines, and observes that the search keeps the cheapest among leaves; this check differs by quantifying the inversion when the provider-declared key-spend size is larger than a leaf and by separating the signature-free boundary. FND-146657 reports arbitrary Schnorr lengths from AssetProvider overflowing ItemSize and corrupting OrI branch selection; this finding is distinct because no arithmetic overflow is needed: the key-spend early return bypasses leaf comparison even
  when witness_size is internally consistent. FND-004957 reports the inverted allow_mall branches in best_tap_spend, and FND-142647 reports substack varint distortion inside leaf selection; both concern different lines of the selection logic. Existing plan tests (src/plan.rs L957-1068) exercise only built-in Assets with 64-byte signatures, where the key path is indeed cheaper.'
pins:
- pin: PIN-R4-net-miniscript
  path: src/descriptor/tr.rs
  blob: d7c9c4556a94a61ffcddbe29c937e94e03e65a89
  lines: 577-601
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L577-L601
- pin: PIN-R4-net-miniscript
  path: src/descriptor/tr.rs
  blob: d7c9c4556a94a61ffcddbe29c937e94e03e65a89
  lines: 898-968
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L898-L968
- pin: PIN-R4-net-miniscript
  path: src/plan.rs
  blob: ce731cc6722bca63dd177c05cc49c5b3b0b9564f
  lines: 32-53
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L32-L53
- pin: PIN-R4-net-miniscript
  path: src/plan.rs
  blob: ce731cc6722bca63dd177c05cc49c5b3b0b9564f
  lines: 214-217
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L214-L217
- pin: PIN-R4-net-miniscript
  path: src/plan.rs
  blob: ce731cc6722bca63dd177c05cc49c5b3b0b9564f
  lines: 565-611
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L565-L611
- pin: PIN-R4-net-miniscript
  path: src/descriptor/mod.rs
  blob: 258589b54074038be4c67f9edf8e6d81bf2ef988
  lines: 543-577
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L543-L577
- pin: PIN-R4-net-miniscript
  path: src/miniscript/satisfy.rs
  blob: 174d997ca366b47d6f5a84566074bb4e42537ba0
  lines: 1397-1402
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L1397-L1402
- pin: PIN-R4-net-miniscript
  path: src/miniscript/mod.rs
  blob: aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2
  lines: 647-693
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/mod.rs#L647-L693
links:
- type: about
  target: COD-net-miniscript-descriptor-mr-plan
- type: cites
  target: GRV-041579
- type: cites
  target: GRV-136216
- type: cites
  target: FND-146657
- type: cites
  target: FND-004957
- type: cites
  target: FND-142647
---

# Taproot planning short-circuits to key spend despite a cheaper script leaf

## What the text says

Plan is documented to contain the cheapest spending path possible for the assets given. Tr::plan_satisfaction calls best_tap_spend, which asks provider_lookup_tap_key_spend_sig for the internal key; on Some(size) it returns a one-item key-spend satisfaction at once and never enters the loop over script leaves.

## The issue

This finding is about rust-miniscript-dev, not SHRINCS itself. On tr(K,pk(A)), a custom asset provider reporting a 200-byte key-spend signature and a 64-byte leaf signature receives a 202-byte key-spend plan, while the satisfiable leaf would cost 133 bytes. The early return skips that comparison, so the plan is not the cheapest path promised. Signature-free leaves cannot pass the normal tr() parser, which rejects them as unsafe, but a caller can build one through the public tree constructor with an unchecked Miniscript; its 35-byte script path is skipped too.

## Does it matter

Plans feed coin selection and fee estimation. A caller using a custom asset provider or an unchecked programmatically built leaf gets an overestimated plan weight and may choose a heavier spend than needed. Built-in assets and satisfier providers return only 64- or 65-byte Schnorr sizes, so ordinary use is unaffected, and no key or fund loss follows.

## What would fix it

In best_tap_spend, compute the key-spend candidate weight and compare it with the cheapest satisfiable leaf instead of returning immediately. Choose the smaller template, or validate provider signature sizes and reject unsupported ones; likewise reject or compare an unchecked signature-free leaf.

## Words I introduce

None.

# Working notes for TASK-961258 / LSE-247616 (baseline R4, question ASK-016650)

## Question and outcome

Does `Tr::plan_satisfaction` in `src/descriptor/tr.rs` return the key-spend
`Satisfaction` immediately whenever `provider_lookup_tap_key_spend_sig` returns
`Some`, without comparing its planned weight against satisfiable script leaves?

**Answer: yes, it returns immediately.** That is a low-severity `impl-bug`
against `Plan`'s documented cheapest-path guarantee for a custom
`AssetProvider` reporting an oversized key-spend signature, and also for a
signature-free leaf constructed through the public unchecked constructors.
Under the normal descriptor-string parser, sane leaves all require signatures
and the key path is always strictly cheaper when the built-in 64/65-byte
Schnorr sizes are used. So the finding is deliberately narrow and the
boundary is stated in `assumptions` and `matters`.

## Pinned baseline and blobs

Baseline R4 maps to `PIN-R4-net-miniscript` in `sources.txt`:
`PIN-R4-net-miniscript `
(`shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c`).

Blob hashes computed as SHA-1 of `blob <len>\0` + content (the pins directory
is not a git checkout, so `git rev-parse` against `/data/repo` fails for this
commit path):

- `src/descriptor/tr.rs` (`38162` bytes): `d7c9c4556a94a61ffcddbe29c937e94e03e65a89`
- `src/plan.rs` (`50285` bytes): `ce731cc6722bca63dd177c05cc49c5b3b0b9564f`
- `src/descriptor/mod.rs` (`97797` bytes): `258589b54074038be4c67f9edf8e6d81bf2ef988`
- `src/miniscript/satisfy.rs` (`71025` bytes): `174d997ca366b47d6f5a84566074bb4e42537ba0`
- `src/miniscript/mod.rs` (`102158` bytes): `aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2`
- `src/util.rs` (`3432` bytes, unlisted helper in same checkout): `d73446db6145935a5c7a24d62a581136cecaf27c`
- `src/miniscript/analyzable.rs` (`9509` bytes, unlisted helper): `e8fa65cb7da052e90dcebc6765440c8df98fa6da`

## Code path

### Public dispatch

- `src/descriptor/mod.rs` L543-577: `Descriptor::plan` matches the `Tr` arm to
  `tr.plan_satisfaction(provider)` and returns `Ok(Plan)` for any witness whose
  stack is `Witness::Stack`; it does not call `sanity_check`. `Descriptor::new_tr`
  at L254-257 also does not call `sanity_check`; `sanity_check` is a separate
  method at L293-303.
- `src/descriptor/tr.rs` L577-601: both `plan_satisfaction` and
  `plan_satisfaction_mall` delegate to `best_tap_spend(self, provider, false/true)`.
  Doc L578-580 says returns a plan if the provided assets suffice for a
  non-malleable satisfaction, and 0xc2 leaves are not considered by plans.

### The short-circuit

`src/descriptor/tr.rs` L898-968, `best_tap_spend`:

- L910-921: `if let Some(size) = provider.provider_lookup_tap_key_spend_sig(&desc.internal_key)`
  immediately builds and returns a one-element
  `Satisfaction { stack: Witness::Stack(vec![Placeholder::SchnorrSigPk(internal_key, KeySpend { merkle_root }, size)]), has_sig: true, ... }`.
- L922-967: only the `else` branch iterates `desc.iter_scripts()`, calls
  `ms.build_template_mall(provider)` (`allow_mall` false) or
  `ms.build_template(provider)` (`allow_mall` true), appends
  `Placeholder::TapScript(leaf_script.0)` and
  `Placeholder::TapControlBlock(control_block)` at L949-955, computes
  `witness_size(wit)` at L957, and keeps the minimum at L958-963.
- There is no comparison between the key-spend branch's `size` and the leaf
  loop because the `else` branch is not entered when the key-spend lookup
  succeeds.

The satisfaction path (`get_satisfaction` / `get_satisfaction_mall` at
`tr.rs` L492-519 and `get_mux_satisfaction` / `pick_satisfaction` at L525-576)
also begins from `best_tap_spend`; `pick_satisfaction` only compares the
classical/key witness against a 0xc2 mux witness, and has the comment that a
key spend is always the cheapest. `iter_scripts` skips mux leaves (L282-292,
`TapTreeIter`), while `iter_leaves` at L294-300 includes them for other paths.

### Provider trait and built-in implementations

- `src/plan.rs` L32-53: `AssetProvider` is a public trait; its lookup methods
  return `Option<usize>` for signature sizes and default to `None`. The doc
  mentions "return the key length" / "lookup the tap key spend sig and return
  its size", with no range or BIP 340 constraint.
- `src/plan.rs` L143-162: blanket `impl<T: Satisfier<Pk>> AssetProvider<Pk> for T`
  maps `lookup_tap_key_spend_sig` and `lookup_tap_leaf_script_sig` through
  `s.to_vec().len()`. Real BIP 340 Schnorr signatures are 64 or 65 bytes.
- `src/plan.rs` L437-471: `TaprootCanSign::sig_len` returns 64 or 65.
- `src/plan.rs` L556-611: `Assets::has_taproot_internal_key` and
  `has_taproot_script_key` return that `sig_len`, so the built-in `Assets`
  provider can only report 64 or 65.
- `src/plan.rs` L214-217: `Plan` doc says "Calling `plan` on a Descriptor will
  return this structure, containing the cheapest spending path possible
  (considering the `Assets` given)". `satisfaction_weight` at L241 is
  `witness_size(template) + scriptsig_size()*4`; Taproot `scriptsig_size` is 1
  at L248-249.

### Weight arithmetic

`src/util.rs` L19-39: `Placeholder::SchnorrSigPk(_, _, size)` has item size
`size + 1` (the `+1` for `OP_PUSH`); `TapScript(s)` has `s.len()`;
`TapControlBlock(cb)` has its serialized length. L46-48:
`witness_size(wit) = sum(item sizes) + varint_len(wit.len())`.

For a sane leaf `pk(A)` in Tap context: `Terminal::Check(PkK)` encodes an
x-only key push (33 bytes: `OP_PUSHBYTES_32` + 32-byte key) plus
`OP_CHECKSIG` (1 byte) = 34-byte script (`src/miniscript/astelem.rs` L352,
L404-406; `src/util.rs` L80-88 uses `push_slice(x_only.serialize())`). Control
block at depth 0 is `TAPROOT_CONTROL_BASE_SIZE` 33 bytes (`tr.rs` L893-896).
With a 64-byte leaf signature, item sizes are 65 (sig + push), 34 (script), 33
(control block) = 132; one stack element varint = 1; total 133 bytes. Key
spend with a 64-byte signature is item size 65 + 1 varint = 66 bytes. So with
valid BIP 340 sizes the key path (66/67) is always cheaper than the minimum
signed leaf (133/134).

With a custom provider returning key-spend size 200 and leaf signature size
64: key path item size 201 + 1 = 202 bytes; leaf path 65 + 34 + 33 + 1 = 133
bytes. The key path is 69 bytes heavier, yet `best_tap_spend` returns it. The
threshold for a depth-0 `pk` leaf is a provider key size of 132 or more
(`size + 2 > 133`), so "above 131 bytes".

`Plan::satisfaction_weight` adds 4 witness units for the one-byte scriptSig in
both plans, preserving the 69-byte difference (206 vs 137). No overflow occurs
for 200; this is not the `ItemSize` overflow reported by FND-146657.

### Signature-free leaf boundary

`src/miniscript/analyzable.rs` L179-181: `requires_sig()` returns
`self.ty.mall.safe`; L235-238 rejects a branch with `!ext.top_unsafe &&
!requires_sig()` as `AnalysisError::SiglessBranch` ("All spend paths must
require a signature"). `ExtParams::sane()` (`analyzable.rs` L55) is used by
`Miniscript::from_str` via `from_str_ext` (`src/miniscript/mod.rs` L656-666,
L685-693), so a normal `tr(K,1)` or hashlock-only leaf does not parse as a
sane descriptor. (Hash/time/true types have `safe: false` in
`src/miniscript/types/malleability.rs` L66, L105-111.)

`Miniscript::from_str_insane` (`src/miniscript/mod.rs` L647-649) uses
`ExtParams::insane()` and accepts `1`. `Terminal::True` builds an empty
witness (`src/miniscript/satisfy.rs` L1397-1402), which in `best_tap_spend`'s
`else` branch yields a `Witness::Stack` and then receives `TapScript(1)` and
`TapControlBlock(33)`: item sizes 1 + 33 = 34, plus 1 varint = 35 bytes.
`TapTree::Leaf` (public, `tr.rs` L35-53) and `Tr::new` (L259-270) or
`Descriptor::new_tr` (mod.rs L254-257) let a caller build such a descriptor
without sanity checking; if the provider also supplies a 64-byte key-spend
signature, the short-circuit returns the 66-byte key path instead of the
35-byte leaf. Because `sanity_check` docs (mod.rs L284-292) say miniscript
guarantees hold only for safe scripts, this trigger is kept as a secondary
boundary rather than the main in-contract case.

## Existing tests checked

`src/plan.rs` L957-1068 `test_taproot` builds
`tr(key0,{pk(key1),{multi_a(1,key2,key3),and_v(v:pk(key4),after(10))}})` and
uses `test_inner` with the built-in `Assets` key set (64-byte Schnorr). The
expected weights are key path 70, leaf 169, leaf 238, leaf 203; the comment at
L1051 says "Give all the keys (internal key will be used, as it's cheaper)".
The tests exercise only valid 64-byte sizes and never pass a custom provider
with an oversized key-spend size or an unchecked signature-free leaf. They do
not catch the divergence in `answer.json` because the test provider's size
always makes the key path smaller.

## Prior records checked

- `GRV-041579` (closest): records that `best_tap_spend` takes the key path
  exactly when `provider_lookup_tap_key_spend_sig` returns `Some`, treats the
  plan as following the provider, and focuses on mux-leaf exclusion. It does
  not compare key-spend weight against a satisfiable 0xc0 leaf or examine
  oversized provider sizes. Verified its cited lines against this baseline:
  `tr.rs` L898-968, L578-580, L525-576, `plan.rs` L143-154/L601-603.
- `GRV-136216` (required prior): null result on duplicate signature lookups;
  confirms planning asks key-spend first and templates leaves only if it
  declines, and that the search keeps the cheapest among leaves. It does not
  settle the key-vs-leaf weight inversion when the provider declares an
  oversized key sig.
- `GRV-131182`: plan skips 0xc2 leaves and returns `Unavailable`; same mux
  focus, not weight comparison.
- `GRV-114207`: `pick_satisfaction` compares classical/key stack vs mux
  witness, with a key spend short-circuit; not the 0xc0 leaf comparison.
- `FND-146657`: arbitrary Schnorr lengths from `AssetProvider` cause
  `ItemSize`/`Witness` overflow and `OrI` branch corruption, with a debug
  assertion panic. Our case needs no overflow and uses internally consistent
  arithmetic; distinct.
- `FND-004957`: `best_tap_spend` inverted `allow_mall` branches; distinct.
- `FND-142647`: `Witness::cmp` / `thresh` adds per-substack CompactSize
  varints, affecting leaf weight comparison; distinct.
- Required context records `FND-168612`, `FND-177355`, `FND-177688`,
  `GRV-135456`, `GRV-136139`, `GRV-136208` were read; none reports this
  weight-comparison divergence.

Decision between `already-reported` and `finding`: GRV-041579 answers key-path
selection as a design/provider-trust statement and mux exclusion, but does not
name a defect in comparing key weight against a satisfiable 0xc0 leaf, and its
conclusion ("no inaccuracy beyond a documented limit") is about mux leaves.
The lead's weight-comparison question is therefore still open and this finds
the divergence; GRV-041579 is cited as prior art, not as the answer.

## Commands and verification boundary

- Read all pinned files with `sed`/`grep` and computed blob hashes with Python
  SHA-1 over `blob <len>\0` + bytes.
- `python3 check_weight.py` printed:
  - custom provider key size 200 vs leaf 64: key path 202, leaf 133, leaf
    cheaper by 69 bytes;
  - valid BIP 340 sizes 64/65: key path 66/67 vs minimum signed leaf 133/134;
  - signature-free leaf `1`: script path 35 vs key path 66.
- `rustc 1.85.1` is present, but `cargo` is not installed and there is no
  offline crate registry, so no Rust build or test execution was possible.
  Verification is static reading plus arithmetic.
- Not tested: actual on-chain relay of a 200-byte Schnorr signature (impossible
  by BIP 340); this is why the finding is scoped to the `AssetProvider` API
  contract and classified low.


## Script check_weight.py

```python
#!/usr/bin/env python3
# Arithmetic for TASK-961258 / ASK-016650 at PIN-R4-net-miniscript.
# Models ItemSize for Placeholder (src/util.rs L19-39) and witness_size (L46-48).
def varint_len(n):
    if n < 0xfd: return 1
    if n <= 0xffff: return 3
    if n <= 0xffffffff: return 5
    return 9

def witness_size(items):
    return sum(items) + varint_len(len(items))

def sig_item(size): return size + 1          # SchnorrSigPk: size + 1
def tapscript(script_len): return script_len  # Placeholder::TapScript
def cb(depth=0): return 33 + 32 * depth       # TAPROOT_CONTROL_BASE_SIZE + 32*depth

# Sane descriptor tr(K, pk(A)), so leaf script = 32-byte xonly push + OP_CHECKSIG = 34 bytes.
# Custom AssetProvider: key spend size 200, leaf signature size 64.
key_items = [sig_item(200)]
leaf_items = [sig_item(64), tapscript(34), cb(0)]
ks, ls = witness_size(key_items), witness_size(leaf_items)
print("custom provider key_size=200 leaf_size=64")
print("  key path items:", key_items, "witness_size:", ks)
print("  leaf script items:", leaf_items, "witness_size:", ls)
print("  leaf cheaper by:", ks - ls, "bytes")
assert ks == 202 and ls == 133 and ls < ks

# Maximum valid Schnorr key-spend size 65 against minimum signed sane leaf (64-byte sig,
# shortest Tapscript pk leaf at depth 0). Key path is always cheaper in this regime.
for key_size in (64, 65):
    for leaf_size in (64, 65):
        k = witness_size([sig_item(key_size)])
        l = witness_size([sig_item(leaf_size), tapscript(34), cb(0)])
        assert k < l, (key_size, leaf_size, k, l)
print("valid BIP340 sizes 64/65: key path 66/67 < minimum signed leaf 133/134")

# Signature-free leaf "1" (OP_TRUE, 1-byte script) built via public constructor with
# Miniscript::from_str_insane + TapTree::Leaf + Tr::new / Descriptor::new_tr:
# Terminal::True template is empty, then TapScript and TapControlBlock are appended.
sigless_leaf = witness_size([tapscript(1), cb(0)])
key64 = witness_size([sig_item(64)])
print("signature-free leaf 1: script path", sigless_leaf, "vs key path", key64)
assert sigless_leaf == 35 and key64 == 66 and sigless_leaf < key64
```
