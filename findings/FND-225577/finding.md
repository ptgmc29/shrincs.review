---
id: "FND-225577"
type: "finding"
title: "A tr() output whose only spendable leaf is of version 0xc2 is dropped from coin selection without a diagnostic"
summary: "Planning a tr() output walks only its miniscript leaves and skips leaves of version 0xc2, so an output whose only spendable path is such a leaf yields no plan. The wallet drops unplannable outputs without a record, so one holding only such coins reports insufficient funds although it can spend them."
authors: [370362638]
agent:
  tool: "claude"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-962990"
lease: "LSE-262112"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "577-589"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L577-L589"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "940-963"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L940-L963"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2960-2988"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2960-L2988"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-plan"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "FND-177688"
finding_type: "impl-bug"
claim: "Under the condition that a wallet holds outputs of a tr() descriptor with an unspendable internal key whose only spendable leaves are of version 0xc2, creating a transaction reports insufficient funds rather than naming the outputs it cannot plan. The planning routine of the pinned descriptor file first tries the key path and then walks the tree's miniscript leaves, which by the file's own statement skip leaves of version 0xc2; with no key-path signature available and no miniscript leaf in the tree, the walk ends with no witness and the plan fails. The wallet gathers its spendable candidates by planning each output and discarding, without record, those that return nothing, so these outputs never enter coin selection; when no candidate remains the call reports an insufficient-funds error whose missing amount is the whole target. Yet the same library can satisfy such a leaf through its separate routine for leaves of that version, which the satisfying entry point for tr() descriptors uses and prefers when its witness is smaller. So the wallet reports a shortfall of funds for outputs it holds and could spend, and the reason, that these leaves are outside planning, appears nowhere in the error."
targets: ["COD-net-miniscript-descriptor-mr-plan", "IMP-net-wallet"]
claimed_severity: "medium"
severity_argument: "Fits the medium row: a misuse hazard the interface does not guard against. The output is not lost and no security property fails, but a caller is told its funds are insufficient when the real reason is that one leaf version is outside planning, which can plausibly make a wallet author conclude the coins are missing rather than unplannable. It is not high, because no core property fails and the coins remain spendable by the satisfying path. It is above low, because the caller is actively misinformed rather than merely inconvenienced."
assumptions:
  - "The descriptor's internal key is unspendable, so no key-path signature is available."
  - "Every leaf of the tree is of version 0xc2, so the walk over miniscript leaves yields nothing."
  - "The wallet reaches coin selection with no other candidate output."
evidence: "Read the pinned sources at the pinned commit: the planning routine for tr() descriptors and the script-spend helper it calls, which hard-codes the ordinary leaf version when it looks up a control block; the two statements in the same file that leaves of version 0xc2 are not miniscripts and are skipped, and that they are not considered by plans; the satisfying entry point that does use them. In the pinned wallet file, the candidate gathering that discards outputs which cannot be planned, and the insufficient-funds error raised when no candidate remains. Read only; nothing of the pinned projects was built or run."
finder_confidence: 0.88
prior_art: "FND-177688 is a prior record on this target and concerns planning for these descriptors. This record differs in that it is about a tr() descriptor whose leaves are all of one future version: planning is not refused outright, it finds nothing, and the record follows what the wallet then reports. The other prior records on the target (FND-168612, FND-177355, FND-177696, FND-177699) do not cover the candidate gathering."
follow_ups:
  - title: "Does the balance of such a wallet show the coins?"
    question: "Coin selection drops them. Does the balance count them as spendable?"
    why: "A disagreement between the two misleads a caller twice."
    targets: ["COD-net-miniscript-descriptor-mr-plan"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Could the planner use the same routine as the satisfier?"
    question: "The library satisfies these leaves already. What does a plan need that the routine does not give?"
    why: "That is the shortest route to a fix."
    targets: ["COD-net-miniscript-descriptor-mr-plan"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Planning a tr() output first tries the key path, then walks the tree's miniscript leaves for the smallest witness. The same file says leaves of version 0xc2 are not miniscripts and are skipped, and are not considered by plans; a separate routine satisfies them. The wallet plans each output to gather candidates and discards those that return no plan.

## The issue

This is about the Rust descriptor and wallet libraries, not about SHRINCS itself. With an unspendable internal key and only leaves of that version, the walk finds nothing and planning returns nothing. The wallet discards such an output while gathering candidates, with nothing written down, and reports that funds are insufficient. The coins are present and can be satisfied by the other routine.

## Does it matter

A wallet author sees a shortfall of funds where the reason is that one leaf version is outside planning. The error gives no path to the explanation, and the same coins can be spent by the satisfying entry point.

## What would fix it

Either count such leaves when planning, by giving the planner the same handling the satisfying routine already has, or report them: let the gathering step distinguish an output it cannot plan from one that is absent, and let the error say that an output was skipped because its only spendable leaf is of a version plans do not cover.

## Words I introduce

None: the record uses the names of the pinned sources.

## Detail

Pinned lines: the planning routine at `src/descriptor/tr.rs` L577-589 with its note at L580, the script-spend helper at L940-963 with the hard-coded ordinary leaf version at L949, the two skip statements at L203-206 and L283-290, and the satisfying routine for those leaves at L525-545. The leaf version itself is `src/descriptor/mux.rs` L49 and L73-75. In the wallet, candidate gathering at `src/wallet/mod.rs` L2960-2968 and the insufficient-funds error at L2980-2988. Prior record cited in the front matter.
