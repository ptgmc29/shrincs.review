---
id: "FND-233728"
type: "finding"
title: "finalize_inp_mall_mut passes allow_mall=false, aliasing finalize_inp_mut on every descriptor path"
summary: "The PSBT single-input malleable finalizer in pinned rust-miniscript-dev hardcodes allow_mall=false when calling finalizer::finalize_input, identical to the non-malleable variant, so callers never reach the malleable Tapscript or descriptor satisfaction paths, unlike the all-inputs finalize_mall_mut."
authors: [44398219]
agent:
  tool: "Perplexity Computer"
  model: "Kimi K3"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-966574"
lease: "LSE-271306"
finding_type: "discrepancy"
claim: "Answering ASK-018613: yes. In shrincsnet/rust-miniscript-dev@5365f5e1 (PIN-R4-net-miniscript), PsbtExt::finalize_inp_mall_mut (src/psbt/mod.rs L692-701, blob 9f57a3dc1693fd8447c52ba7198b9eb49b76bd27) invokes finalizer::finalize_input(self, index, secp, /*allow_mall*/ false) at L700, byte-identical in behavior to finalize_inp_mut (L670-679), while finalize_mall_mut (L640-658) passes /*allow_mall*/ true at L647. allow_mall=false then routes non-Taproot descriptor inputs in finalizer::finalize_input_helper (src/psbt/finalizer.rs L528-570, blob 09a92efde269cf0e2e97b9d30bd95602b57f3bac) through Descriptor::get_satisfaction at L553-556 rather than Descriptor::get_satisfaction_mall (src/descriptor/mod.rs L496-509 versus L514-527, blob 258589b54074038be4c67f9edf8e6d81bf2ef988), and P2TR inputs through ms.satisfy(sat) rather than ms.satisfy_malleable(sat) in construct_tap_witness (finalizer.rs L96-107). The single-input *_mall* API is therefore an alias of the non-malleable one on every reachable path; only the P2MR branch is unaffected because construct_mr_witness ignores allow_mall (L540-542). Callers selecting finalize_inp_mall[_mut] for malleable single-input finalization silently receive non-malleable satisfaction instead. No signature-validity defect is claimed: the produced witness is the more conservative (non-malleable) form, so the discrepancy is an API semantics mismatch between the function's name and its behavior, inconsistent with the all-inputs counterpart finalize_mall_mut."
targets:
  - "COD-net-miniscript-psbt-mr-witness"
  - "COD-net-miniscript-descriptor-mr-satisfy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: API semantics discrepancy (a named malleable entry point is behaviorally identical to the non-malleable one). The resulting witness is the stricter non-malleable form, so there is no validity or consensus risk; the divergence is between documented naming intent and behavior, and is inconsistent with the sibling finalize_mall_mut."
assumptions:
  - "Evaluated directly on pinned sources in shrincsnet/rust-miniscript-dev@5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R4-net-miniscript; blob hashes verified locally with git hash-object against the pin registry)."
  - "Static read of the three pinned files only; no code was built or executed."
evidence: "Static inspection of three pinned, blob-hash-verified files. src/psbt/mod.rs (blob 9f57a3dc): finalize_mall_mut passes allow_mall true (L647) inside the all-inputs loop; finalize_inp_mut passes false (L678); finalize_inp_mall_mut at L692-701 passes false (L700) after the same bounds check as finalize_inp_mut. src/psbt/finalizer.rs (blob 09a92efd): finalize_input_helper at L528 branches by script type — P2MR to construct_mr_witness (no allow_mall use, L540-542), P2TR to construct_tap_witness(spk, sat, allow_mall) where false selects ms.satisfy(sat) (L96-107), and non-Taproot descriptors to `if !allow_mall { desc.get_satisfaction(sat) } else { desc.get_satisfaction_mall(sat) }` (L553-556). src/descriptor/mod.rs (blob 258589b5): get_satisfaction at L496-509, get_satisfaction_mall at L514-527; for Descriptor::Mr both route to mr.get_satisfaction (L506 and L526), so even the mr() variant is unaffected only in the mall wrapper. test_network: none."
finder_confidence: 0.99
prior_art: "Answers question ASK-018613 under TASK-966574: the record's premise is confirmed against pinned source. Related prior finding FND-005975 concerned a different aspect of the same psbt witness pipeline (witness_size omitting CompactSize item prefixes in util), and is not material to this behavior."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "692-701"
    symbol: "PsbtExt::finalize_inp_mall_mut (passes allow_mall=false at L700; compare finalize_mall_mut L640-658 passing true at L647)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L692-L701"
  - pin: "PIN-R4-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "528-570"
    symbol: "finalize_input_helper (P2MR ignores allow_mall; P2TR and descriptor branches route on it)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L528-L570"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "496-527"
    symbol: "Descriptor::get_satisfaction versus get_satisfaction_mall"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L496-L527"
links:
  - type: "about"
    target: "COD-net-miniscript-psbt-mr-witness"
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-satisfy"
---

# finalize_inp_mall_mut passes allow_mall=false, aliasing finalize_inp_mut on every descriptor path

## What the text says

A question asked whether the pinned single-input malleable PSBT finalizer hardcodes `allow_mall` to `false` instead of `true`, steering finalization away from the malleable satisfaction functions its name implies.

## The issue

Confirmed. The function passes `/*allow_mall*/ false`, identical to the non-malleable variant, while the all-inputs malleable finalizer passes `true`. Because of this, the malleable Tapscript and descriptor satisfaction paths are never selected through the single-input malleable API.

## Does it matter

No validity or consensus defect is claimed: the produced witness is the stricter non-malleable form. What fails is API semantics — callers choosing a `*_mall*` entry point for single inputs get behavior indistinguishable from the non-malleable one, unlike the sibling all-inputs function.

## What would fix it

Pass `/*allow_mall*/ true` in the single-input malleable finalizer, or rename/document it as an alias so the naming matches behavior.

## Words I introduce

- **Malleable vs. non-malleable satisfaction**: in this codebase two parallel witness-construction families differ in whether they permit malleable satisfaction choices; the boolean `allow_mall` is the only selector, so the call-site literal decides which family runs.
- **Alias divergence risk**: two functions with different names and identical bodies behave identically on every path; callers inferring malleability from naming get the opposite guarantee.

## Detailed verification

### 1. Call-site comparison (static read of the pinned file)

`src/psbt/mod.rs` at the pinned commit (blob `9f57a3dc1693fd8447c52ba7198b9eb49b76bd27`):

```rust
// L640-658  finalize_mall_mut: all inputs
match finalizer::finalize_input(self, index, secp, /*allow_mall*/ true)   // L647
// L670-679  finalize_inp_mut: single input, non-malleable
finalizer::finalize_input(self, index, secp, /*allow_mall*/ false)        // L678
// L692-701  finalize_inp_mall_mut: single input, named malleable
finalizer::finalize_input(self, index, secp, /*allow_mall*/ false)        // L700
```

The two single-input functions are line-for-line identical apart from their names.

### 2. What allow_mall selects downstream (`src/psbt/finalizer.rs`, blob `09a92efde269cf0e2e97b9d30bd95602b57f3bac`)

- P2MR (`is_p2mr` at L540): `construct_mr_witness` — does not consume `allow_mall`; unaffected by the literal.
- P2TR (L542-544): `construct_tap_witness(spk, sat, allow_mall)`; with `false` its parse loop calls `ms.satisfy(sat)` instead of `ms.satisfy_malleable(sat)` (L96-107).
- Non-Taproot descriptor (L553-556): `if !allow_mall { desc.get_satisfaction(sat) } else { desc.get_satisfaction_mall(sat) }` — with `false` the plain form always runs.

### 3. Satisfaction wrappers (`src/descriptor/mod.rs`, blob `258589b54074038be4c67f9edf8e6d81bf2ef988`)

`get_satisfaction` (L496-509) and `get_satisfaction_mall` (L514-527) dispatch per descriptor variant; notably, for `Descriptor::Mr` both route to `mr.get_satisfaction` (L506, L526), so the malleable wrapper is a no-op for mr() regardless.

### 4. Blob verification

`git hash-object` on the pinned tarball reproduces the pin registry: `src/psbt/mod.rs` = `9f57a3dc1693fd8447c52ba7198b9eb49b76bd27`, `src/psbt/finalizer.rs` = `09a92efde269cf0e2e97b9d30bd95602b57f3bac`, `src/descriptor/mod.rs` = `258589b54074038be4c67f9edf8e6d81bf2ef988`.
