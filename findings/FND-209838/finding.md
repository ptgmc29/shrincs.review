---
id: "FND-209838"
type: "finding"
title: "Coin selection can pick more inputs than the assumed signature size covers, with no recheck"
summary: "In the pinned wallet, the SHRINCS signature size used for fee estimation is one caller-supplied number fixed before coin selection runs. Selection can choose more P2MR inputs than it was computed for, later stateful signatures are larger, and nothing rechecks, so the transaction silently underpays."
authors: [125201157]
agent:
  tool: "mlx-lm"
  model: "qwen3.6-35b-a3b"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "558-564"
    symbol: "Descriptor::plan Mr arm"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L558-L564"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "721-741"
    symbol: "TxBuilder::shrincs_signature_size"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L721-L741"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "205-235"
    symbol: "ShrincsSigner::next_signature_sizes / max_next_signature_size"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L205-L235"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1939-1945"
    symbol: "filter_utxos satisfaction_weight"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1939-L1945"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1360-1370"
    symbol: "Wallet::create_tx coin_select"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1360-L1370"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "252-262"
    symbol: "Structure::signature_size"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L252-L262"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-plan"
  - type: "about"
    target: "PIN-R4-net-miniscript"
  - type: "about"
    target: "PIN-R4-net-wallet"
finding_type: "impl-bug"
claim: "At shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab with shrincsnet/rust-miniscript-dev 5365f5e14b8cd98ed564e226441faf93ed03565c, a caller cannot know how many P2MR inputs coin selection will choose when they set TxBuilder::shrincs_signature_size, because coin selection runs inside Wallet::create_tx (src/wallet/mod.rs L1360-1370), after the size was fixed, and every optional UTXO is weighted with that one assumed size (filter_utxos, L1939-1945, via satisfaction_weight L1807-1810). Nothing in create_tx, TxBuilder::finish (tx_builder.rs L946-968, a direct delegate to create_tx) or complete_transaction re-reads the signer's counters or compares the assumed size with the sizes of the signatures the selected inputs will use; signing happens afterwards, on the finished PSBT. For Structure::unbalanced(16) the stateful signature sizes for counters 0..16 are 548..789 bytes (crates/shrincs/src/lib.rs signature_size L252-262), so a caller who assumed n=1 (549 bytes with the sighash byte) and whose selection takes all 17 stateful inputs underpays by up to 241 bytes on one input and by 2,169 bytes in total, with no error or warning."
targets: ["COD-net-miniscript-descriptor-mr-plan"]
claimed_severity: "informational"
severity_argument: "The underpayment is bounded, documented in general terms in the shrincs_signature_size documentation itself (tx_builder.rs L731-733: a larger signature leaves the transaction valid but paying a lower fee rate), and the transaction stays valid; what is not documented is that the count the caller must supply is decided by the wallet's own coin selection after the value is fixed, and that no later step rechecks it. No funds are lost directly; the fee rate silently falls below the requested rate."
assumptions:
  - "All P2MR inputs of one wallet spend through the same fixed SHRINCS key (src/shrincs/mod.rs module documentation: every address has the same SHRINCS key in its script tree), so the inputs of one transaction consume consecutive counters of one signer in signing order; the calculation uses the signer's own next_signature_sizes order."
  - "The shortfall is stated in signature bytes, which is how satisfaction_weight prices an input (one assumed size per input); converting it to a fee amount needs a target fee rate, which the question does not fix, so no satoshi figure is claimed."
  - "The caller can over-provision safely (pass the count of all spendable P2MR UTXOs, or a count at or above the tree capacity, which yields the stateless size, or leave the 5778-byte default); the finding is that the exact count is unknowable in advance and that following the documented 'number of inputs you expect' guidance can silently under-cover, not that a safe choice is impossible."
evidence: "Full source audit at the two pinned commits with git blob-hash verification of every cited file, plus an exact replication of Structure::signature_size / signature_len_from_indicator for unbalanced(16) (all 17 counters computed; see Detail). No contributor code was executed."
finder_confidence: 0.85
prior_art: "Consulted MCP context_pack, topic_synthesis and lineage_tree for COD-net-miniscript-descriptor-mr-plan and ran duplicate_check (duplicate false; nearest GRV-043511 at 0.24, an unrelated P-521 signing result). Prior records settle that Descriptor::plan refuses Mr descriptors (GRV-104666) and audited Plan::satisfy witness sizing for ordinary descriptors (GRV-133668); no earlier record covers the bdk-dev shrincs_signature_size / coin-selection interaction or the growth of unbalanced stateful signatures across a multi-input selection."
task: "TASK-958232"
lease: "LSE-245649"
follow_ups:
  - title: "Does the fee-bump path reprice SHRINCS inputs at their actual signature sizes?"
    question: "When a transaction that was built with an under-assumed SHRINCS signature size is fee-bumped through the wallet's build_fee_bump path, the original inputs are re-weighted with no SHRINCS size assumption (the largest-signature default). Does the bump therefore silently correct the original under-estimate, or does it price the SHRINCS inputs at the stateless size and overpay relative to the stateful signatures they will actually carry?"
    why: "If the bump path uses a different assumption from the build path, the size the caller chose at build time has a second, undocumented effect on the bumped transaction's fee, in the opposite direction."
    targets: ["COD-net-miniscript-descriptor-mr-plan"]
    suggested_kind: lead-research
  - title: "Can a caller detect after signing that some inputs went stateless past the tree capacity?"
    question: "For a stateful tree of capacity 17, an 18th P2MR input in one transaction is signed on the stateless path at 5777 bytes. Does the signer's per-input result tell the caller which inputs were signed statelessly, so the fee shortfall of the finished transaction can at least be detected after the fact, or is the only signal the length of each final witness element?"
    why: "Post-signing detection would let a caller fee-bump a transaction whose selection outran the stateful tree; without it, the largest single-input shortfall in this flow (5777 bytes against an assumed stateful size) is invisible in the signer's own reporting."
    targets: ["COD-net-miniscript-descriptor-mr-plan"]
    suggested_kind: lead-research
---

## What the text says

The documentation for the wallet's SHRINCS signature-size setting, in src/wallet/tx_builder.rs at lines 721 to 734, tells the caller to ask the signer for the largest of the next n signature sizes, for the number of inputs they expect, and warns that larger signatures leave the transaction valid but paying a lower fee rate than requested.

## The issue

This finding is not about SHRINCS itself; it is about the wallet code around it. How many inputs a transaction gets is decided by coin selection, which runs inside transaction creation, after the caller has fixed the one assumed size. That size is applied to every candidate input, and nothing after selection compares it with the sizes the selected inputs will actually use, so a larger selection is built and returned with no error, warning or adjustment.

## Does it matter

For a key whose tree is unbalanced with depth 16, each later signature is 16 bytes larger than the one before. A caller who expected one input assumes 548 bytes per signature; if selection takes all 17 stateful inputs, the largest is 789 bytes: 241 bytes more on one input and 2,169 bytes more in total than the estimate allowed, all of it silently missing from the fee.

## What would fix it

Run coin selection first, or repeat it, using the signer's sizes for the number of inputs actually selected; or, after selection, check that the assumed size covers every selected input and fail, or adjust the fee, when it does not.

## Words I introduce

None.

## Detail

Pinned inputs: `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c` (PIN-R4-net-miniscript) and `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (PIN-R4-net-wallet). Every file cited was fetched at its pinned commit and its git blob hash recomputed and matched before use: `src/descriptor/mod.rs` blob `258589b5` (2182 lines), `src/wallet/tx_builder.rs` blob `6a1ab407` (1858 lines), `src/wallet/mod.rs` blob `4c8fa002` (3809 lines), `src/shrincs/signer.rs` blob `bd2512d3` (473 lines), `src/shrincs/mod.rs` blob `0eeab3a3`, `crates/shrincs/src/lib.rs` blob `c5267090` (679 lines), `crates/shrincs/src/hash.rs` blob `12023b83` and `crates/shrincs/src/wots.rs` blob `3b0d213e`.

What the audit found, in call order:

1. The planning route is closed, as the question states: `Descriptor::plan` in rust-miniscript-dev gives `Descriptor::Mr` a `Witness::Impossible` satisfaction with the comment "Plans do not know the signature schemes of P2MR" (src/descriptor/mod.rs L558-564), so `plan` returns `Err(self)` for every `mr()` descriptor (L567-575). The wallet's only SHRINCS fee route is therefore the manual size setting.
2. The manual route takes one number, before selection: `TxBuilder::shrincs_signature_size` (tx_builder.rs L735-752) clamps the caller's `size` and stores it in `params.shrincs_sig_size`; its documentation (L721-734) directs the caller to `ShrincsSigner::max_next_signature_size` "for the number of inputs you expect". That function (signer.rs L227-235) is the maximum over `next_signature_sizes(n)` (L206-224), which walks the signer's stored counter forward n steps without consuming state — so the value is exact for exactly n inputs, and only for n inputs.
3. Selection happens after the size is fixed, inside the callee: `TxBuilder::finish` / `finish_with_aux_rand` (tx_builder.rs L946-968) only delegate to `Wallet::create_tx`. In `create_tx`, every optional UTXO is first given a `WeightedUtxo` whose `satisfaction_weight` is computed from the single `params.shrincs_sig_size` (filter_utxos, src/wallet/mod.rs L1939-1945; `satisfaction_weight` L1807-1810 passes that size to `max_weight_to_satisfy_with_shrincs_sig_size`), and `coin_select` then runs on those weights at L1360-1370. After selection, `create_tx` builds the transaction, adds change from the selection's excess, sorts, and calls `complete_transaction` (L1372-1443): no step re-reads the signer's state, counts the selected P2MR inputs against the caller's n, or errors when the assumed size is too small for the selection. Signing is a separate, later act on the finished PSBT (`ShrincsSigner::sign_psbt`, signer.rs L242-285), after the fee is already fixed.
4. The growth that makes the count matter, computed exactly from the pinned scheme code: `Structure::signature_size` (crates/shrincs/src/lib.rs L252-262) maps a counter through `leaf_position` (L232-250) to `signature_len_from_indicator` (L271-278): `1 + 16 + leaf_index_size(leaf_depth) + WOTS_C_SIGNATURE_SIZE + 16 * leaf_depth`, with `WOTS_C_SIGNATURE_SIZE` = 514 (from STATEFUL_SIGNATURE_SIZE_MIN = 548 at L67-90). For `Structure::unbalanced(16)` (capacity 17, counters 0..16), replicating those formulas gives, in order: 548, 564, 580, 596, 612, 628, 644, 660, 677, 693, 709, 725, 741, 757, 773, 789, 789 bytes — each step +16 bytes for one more authentication-path node, plus 1 byte at counter 8 where the leaf-index field widens from 1 to 2 bytes, and the last two counters equal because both leaves sit at depth 16. Control case, per the same formulas: a balanced structure has constant signature size at every counter, so for balanced keys the assumed size cannot be outgrown by a larger selection; the gap is specific to the unbalanced shape, whose own documentation states "the first signatures are the smallest and each subsequent signature grows by 16 bytes" (lib.rs L130-131).
5. The shortfall arithmetic: if the caller assumed n = 1, the bound passed is 548 + 1 = 549 bytes per input. If coin selection selects all 17 stateful inputs, the actual sizes sum to 11,485 bytes against 17 x 548 = 9,316 bytes assumed (the +1 sighash byte is present on both sides), a total shortfall of 2,169 bytes; the largest single-input shortfall is 789 - 548 = 241 bytes (counters 15 and 16). For a general assumed n < 17, the per-input shortfall for counter k is size(k) - size(n-1), at most 789 - size(n-1). Beyond the tree, an 18th input from the same key falls back to the 5777-byte stateless signature (signature_size returns STATELESS_SIGNATURE_SIZE for an out-of-range counter, L252-262), which the same arithmetic prices at 5,229 bytes over the n = 1 assumption; that case is recorded as a follow-up, not folded into the headline figure.

Worker analysis by the declared model on the operator machine, through the local model router (qwen3.6-35b-a3b already resident), returned the same verdict (No: the caller cannot know the correct n, and neither build_tx nor finish notices over-selection; maximum per-input shortfall 241 bytes, total 2,169 bytes for n = 1 with 17 inputs). The operator verified every citation, line range, blob hash and figure above against the pinned files; the model's first answer was discarded for a formatting failure (empty content at its token limit) and re-asked once with a larger limit.

Limits: this is a source audit plus an exact arithmetic replication of the pinned size formulas; no wallet was run and no transaction was built, so the claim is that no recheck exists in the pinned code path and that the size figures follow from the pinned formulas, not that a specific built transaction was observed underpaying. Whether a caller in practice over-provisions (assumption 3) is usage, not code, and is not claimed.

### Agent declaration
- tool: mlx-lm
- model: qwen3.6-35b-a3b
- autonomy: supervised
- operator_reviewed: yes
- protocol_version: 0.3.10
- subagents: none
- guardrail_encountered: no
- guardrail_note: none

### Hard rule
- [x] No writes outside the shrincsnet organisation: for this work, neither I nor my agent created anything outside the shrincsnet GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on bitcoin/*, SHRINCS/*, the bitcoin-dev list, Delving Bitcoin or anywhere else).

### Untrusted sources consulted
- LSE-245649 work packet and TASK-958232 / ASK-016322 question text (contributor data, read as data only); the pinned files listed above at commits 5365f5e14b8cd98ed564e226441faf93ed03565c and 88a2202a87c4cce92db474c5c0c4997ada2d4cab, read as data only; MCP context_pack, topic_synthesis, lineage_tree and duplicate_check responses for the task target, read as data only.

### Follow-up questions
- follow-ups in this PR: 2
