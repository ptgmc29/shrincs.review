---
id: "FND-117031"
type: "finding"
title: "sendall send_max keeps an unconfirmed output whose ancestor bump fee is larger than its value"
summary: "The send_max check of sendall compares an output only with the fee of its own input and ignores the ancestor bump fee the wallet charges for it. A 2,000 sat unconfirmed output under a low-fee parent is swept and the recipient gets less: 29,399 sat less under one stateless SHRINCS parent."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-925515"
lease: "LSE-128308"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a deviation with no plausible path to a broken property. The option that is documented as using only outputs that pay for themselves, to maximize the amount sent, keeps an output whose spending costs more than it is worth once the wallet's own ancestor bump fee is counted. The effect is a smaller amount for the recipient of the user's own sweep (367,826 sat less in the measured case, 29,399 sat less under one stateless SHRINCS parent) or a refused sweep. The extra fee goes to confirming the user's own unconfirmed parent. No consensus, relay, signature or key property is involved, and the code is Bitcoin Core wallet code that this branch did not change."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, sendall with send_max=true leaves an output out only when fee_rate.GetFee(output.input_bytes) > output.txout.nValue (src/wallet/rpc/spend.cpp line 1493). AvailableCoins has by then put the ancestor bump fee on the same COutput and lowered its effective value (src/wallet/spend.cpp lines 511-519, src/wallet/coinselection.h lines 106-114), but the check reads neither. The output is added to the sweep, and the combined bump fee is then subtracted from the amount sent (src/wallet/rpc/spend.cpp lines 1519-1520). On regtest, a wallet with one confirmed 1,000,000 sat output and one unconfirmed 2,000 sat output of a 19,394 vB parent paid at 1 sat/vB, swept at 20 sat/vB with send_max, sends 629,974 sat; the same sweep limited to confirmed outputs sends 997,800 sat. With a 100,000 sat confirmed output in place of the 1,000,000 sat one, the send_max sweep is refused with error -6 while the confirmed-only sweep sends 97,800 sat. In a watch-only wallet that tracks a P2MR address, the same happens when the parent is a SHRINCS-signed P2MR spend: 4,566 sat less with a 549-byte stateful signature element, 29,399 sat less with a 5,778-byte stateless one."
targets:
  - "COD-net-node-p2mr-output-policy"
  - "IMP-net-node"
assumptions:
  - "The wallet holds an unconfirmed output that it treats as safe to spend: change or another output of a transaction whose inputs all belong to the wallet (src/wallet/receive.cpp lines 205-236), with the default spendzeroconfchange setting."
  - "That transaction, or its unconfirmed ancestors, pay a lower feerate than the sweep, so the wallet computes a bump fee for the output that is larger than the output's value minus the fee of its own input."
  - "The user calls sendall with send_max=true and without minconf of 1 or more."
  - "For the P2MR case: the wallet has private keys disabled and tracks the P2MR address with an addr() descriptor, because the node wallet cannot sign P2MR (doc/p2mr-pqc.md lines 306-308). The parent is signed outside the node."
evidence: "Executed on regtest against a build of the pinned commit (clean tree, gcc 14.2.0, x86-64 Linux), with two scripts that use the functional test framework of the same tree. evidence/sendmax_bump_check.py: parent of 19,394 vB at 1 sat/vB, bump fee to 20 sat/vB 368,486 sat; send_max sweep 2 inputs, recipient 629,974 sat, fee 372,026 sat; control with minconf=1: 1 input, recipient 997,800 sat, fee 2,200 sat; fee difference 369,826 sat = 368,486 + 1,340 (the added 67 vB input); a 1,000 sat output of the same parent is left out, as its own input fee of 1,360 sat exceeds it; with a 100,000 sat confirmed output instead, send_max returns error -6 and the minconf=1 control sends 97,800 sat; the broadcast sweep is in the mempool at 2,101.8 sat/vB on its own and 20.00 sat/vB with its parent. evidence/sendmax_shrincs_parent_check.py: watch-only wallet, parents signed with the test-only SHRINCS signer; stateful parent 274 vB, bump 5,206 sat, recipient 993,234 against 997,800 sat; stateless parent 1,581 vB, bump 30,039 sat, recipient 969,041 against 998,440 sat; after each parent confirms, the sweep with the 2,000 sat output sends 640 sat more than without it. Output of both in evidence/run_log.txt; each script was run twice with the same figures."
finder_confidence: 0.9
prior_art: "Searched merged findings, graveyard records and leads for send_max, sendall, ancestor_bump_fees, calculateIndividualBumpFees and ApplyBumpFee, all pull requests (gh pr list --state all) for sendall, send_max and bump fee, and MCP duplicate_check (duplicate false, nearest 0.19). No record reports the send_max check. Nearest: FND-031237 (the -maxtxfee check of the same RPC leaves out total_bump_fees), FND-031300 (per-input bump fees are not combined for pre-selected inputs in SelectCoins) and GRV-078070 (the send_max loop receives an input size of -1 for unsolvable coins). Bitcoin Core master has the same comparison at the time of writing (src/wallet/rpc/spend.cpp line 1535, read 2026-12-19); I found no upstream change for it."
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "306-308"
    symbol: "Limits: no signing in the node"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L306-L308"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/p2mr.py"
    blob: "c60c44d37441c2a1f128e05fe415a28bc49f39b3"
    lines: "77-96"
    symbol: "ShrincsKey (test-only signer, stateful and stateless)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/p2mr.py#L77-L96"
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "70"
    symbol: "DEFAULT_MIN_RELAY_TX_FEE"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L70"
evidence_receipts:
  - claim: "With send_max, sendall selects the unconfirmed 2,000 sat output of a 19,394 vB parent paid at 1 sat/vB and sends 629,974 sat; limited to confirmed outputs it sends 997,800 sat. The fee difference equals the parent's bump fee plus the fee of the added input."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "Regtest, one build (gcc 14.2.0, x86-64), default wallet settings, one feerate pair. The wallet files are not among the pin's listed paths; the body cites them by blob. The pinned line is why a 1 sat/vB parent is accepted."
    evidence_path: "findings/FND-117031/evidence/sendmax_bump_check.py"
  - claim: "When the confirmed funds (100,000 sat) are smaller than the bump fee, the send_max sweep is refused with error -6, while the same sweep limited to confirmed outputs sends 97,800 sat."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "Same run and limits as above; the two confirmed outputs are switched with lockunspent."
    evidence_path: "findings/FND-117031/evidence/sendmax_bump_check.py"
  - claim: "In a watch-only wallet that tracks a P2MR address, an unconfirmed 2,000 sat output of a SHRINCS-signed P2MR spend is listed as safe and is kept by send_max: recipient 4,566 sat lower under a stateful parent of 274 vB and 29,399 sat lower under a stateless parent of 1,581 vB."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "The parents are built and signed by the test-only Python signer of the pinned tree; one P2MR input per parent; P2MR is activated on regtest with -testactivationheight. The sweep is returned as an unsigned PSBT and not broadcast."
    evidence_path: "findings/FND-117031/evidence/sendmax_shrincs_parent_check.py"
  - claim: "The figures above, as printed by both scripts."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Log lines of the test framework with timestamps removed; transaction ids differ between runs."
    evidence_path: "findings/FND-117031/evidence/run_log.txt"
links:
  - type: "about"
    target: "COD-net-node-p2mr-output-policy"
  - type: "cites"
    target: "FND-031237"
    note: "That finding shows that the -maxtxfee check of sendall compares only fee_from_size and leaves out total_bump_fees. This finding is about a different check of the same RPC, the send_max filter, which leaves out the bump fee of each output."
  - type: "cites"
    target: "GRV-078070"
    note: "That record traces the input size -1 of unsolvable coins into the same send_max comparison. It explains why, in the second script here, the P2MR output still tracked by addr() is absent from both the send_max sweep and its control, so it does not affect the comparison."
  - type: "cites"
    target: "FND-031300"
    note: "That finding shows per-input ancestor bump fees are not combined for pre-selected inputs. It bears on the fix here: the per-output bump fee overstates the cost when several outputs share an ancestor."
---

## What the text says

The help text of `sendall` says of `send_max`: "When true, only use UTXOs that can pay for their own fees to maximize the output amount." The RPC description suggests it to leave out inputs "worth less than the fees needed to spend them". In `spend.cpp`, line 1493 leaves an output out when the fee for its own input is larger than its value.

## The issue

This is about the wallet of the SHRINCSNET node, not about SHRINCS itself. When an output's parent transaction is unconfirmed and pays a low feerate, the wallet adds a bump fee so that parent and sweep together reach the chosen feerate. The `send_max` check does not count that bump fee. An output worth 2,000 sat that costs 30,000 sat or more in bump fee is still swept, and the bump fee is taken from the amount sent.

## Does it matter

A little. The recipient of the sweep gets less than if the output had been left behind, which is the opposite of what the option is for. If the confirmed funds are smaller than the bump fee, the sweep is refused. Transactions with SHRINCS signatures are large, so such bump fees are larger there. No rule of the network is affected.

## What would fix it

Leave an output out when its value does not cover its own input fee plus its ancestor bump fee. `AvailableCoins` has already computed that as the effective value of each output. A test with an unconfirmed low-fee parent would keep it that way.

## Words I introduce

- **bump fee**: the extra fee a transaction pays so that its unconfirmed parents, counted together with it, reach the chosen feerate.
- **sweep**: the transaction `sendall` builds, which spends every chosen output of the wallet to the recipients.
- **control**: the same sweep limited to confirmed outputs with `minconf=1`.

## Source locations

The wallet files below are not among the listed paths of the node pin, so they are cited here by blob at commit `d8b78453361927175ce9c3c4465bd9294659f26a` of `shrincsnet/bitcoin-dev` (the commit of PIN-R4-net-node). Hashes were recomputed with `git hash-object` in a clean tree.

| File | Lines | Blob | What |
|---|---|---|---|
| [`src/wallet/rpc/spend.cpp`](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/wallet/rpc/spend.cpp#L1490-L1503) | 1490-1503 | `c179e14f704f17a43e65431c5ecabfd715a894ea` | `sendall`: loop over `AvailableCoins` with the `send_max` check |
| [`src/wallet/rpc/spend.cpp`](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/wallet/rpc/spend.cpp#L1518-L1531) | 1518-1531 | same | `fee_from_size`, `total_bump_fees`, `effective_value`, error |
| [`src/wallet/rpc/spend.cpp`](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/wallet/rpc/spend.cpp#L1346) | 1308, 1346 | same | help text |
| [`src/wallet/spend.cpp`](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/wallet/spend.cpp#L511-L519) | 511-519 | `cf5be440f73291914b20c5de9303b81c2d0e74f9` | `AvailableCoins`: per-output bump fees |
| [`src/wallet/coinselection.h`](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/wallet/coinselection.h#L106-L114) | 106-114 | `21fe9ff74bc7313690118edce3b672005d911a7e` | `COutput::ApplyBumpFee` |
| [`src/wallet/receive.cpp`](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/wallet/receive.cpp#L205-L236) | 205-236 | `4559eb9d3f1e79ad3a79411d74afa496bc856823` | `CachedTxIsTrusted` |
| [`test/functional/wallet_sendall.py`](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/wallet_sendall.py#L185-L194) | 185-194 | `dec7173ca00e601581102224d393093e2e0b8c40` | `sendall_with_send_max` |

## Trace at the pinned commit

1. `sendall` without `inputs` calls `AvailableCoins(*pwallet, &coin_control, fee_rate, coins_params)` (`src/wallet/rpc/spend.cpp` line 1492).
2. Because a feerate is passed, `AvailableCoins` asks the mempool for the bump fee of every listed output and stores it with `output.ApplyBumpFee(...)` (`src/wallet/spend.cpp` lines 511-519). `ApplyBumpFee` sets `ancestor_bump_fees`, adds the bump fee to `fee` and recomputes `effective_value = txout.nValue - fee` (`src/wallet/coinselection.h` lines 106-114). For the 2,000 sat output of the first measurement that is 2,000 - 1,360 - 368,486, a negative number.
3. The `send_max` check is `fee_rate.GetFee(output.input_bytes) > output.txout.nValue` (line 1493): 1,360 > 2,000 is false, so the output becomes an input of the sweep. Neither `ancestor_bump_fees` nor `effective_value` is read anywhere in `sendall`.
4. After the loop, `total_bump_fees = calculateCombinedBumpFee(outpoints_spent, fee_rate)` and `effective_value = total_input_value - fee_from_size - total_bump_fees.value_or(0)` (lines 1519-1520). The bump fee leaves the amount that is split among the recipients.
5. If that amount is zero or negative, `sendall` throws the `send_max` form of the error at lines 1526-1528. It does not retry without the output.

The stock test `sendall_with_send_max` (`test/functional/wallet_sendall.py` lines 185-194) uses confirmed outputs only, so the case is not exercised.

## Measurements

All amounts in sat. Sweep feerate 20 sat/vB. "Kept" is the unconfirmed 2,000 sat output.

First script, ordinary wallet, parent with 623 outputs made by the wallet itself (19,394 vB, fee 19,394, bump fee 368,486):

| Sweep | Inputs | Recipient amount | Fee paid |
|---|---|---|---|
| `send_max` | 2 (confirmed 1,000,000 and kept) | 629,974 | 372,026 |
| control, `minconf=1` | 1 | 997,800 | 2,200 |
| `send_max`, confirmed output of 100,000 instead | none | error -6, "Total value of UTXO pool too low to pay for transaction, try using lower feerate." | none |
| control for that row | 1 | 97,800 | 2,200 |

Keeping the output lowers the recipient amount by 367,826. The fee difference, 369,826, is the bump fee plus 1,340 for the added 67 vB input. A second output of the same parent worth 1,000 is left out by line 1493, since its own input fee is 1,360: the check works for the input fee and for nothing else. The broadcast sweep sits in the mempool at 2,101.8 sat/vB on its own and at 20.00 sat/vB together with its parent.

Second script, watch-only wallet, each parent spends one P2MR output through a SHRINCS leaf at 1 sat/vB and pays 2,000 to a wpkh address of the wallet:

| Parent | Signature element | Parent size | Bump fee | `send_max` recipient | Control recipient | Difference |
|---|---|---|---|---|---|---|
| stateful SHRINCS | 549 bytes | 274 vB | 5,206 | 993,234 | 997,800 | 4,566 |
| stateless SHRINCS | 5,778 bytes | 1,581 vB | 30,039 | 969,041 | 998,440 | 29,399 |

In both rows `listunspent` shows the 2,000 output with `safe: true` while its parent is unconfirmed. After the parent confirms, sweeping it adds 640 to the recipient amount (2,000 minus its input fee), which is what `send_max` is meant to allow.

## Where SHRINCS comes in

The code path is the Bitcoin Core one; the branch changed nothing in it, and Bitcoin Core master has the same comparison. The node wallet cannot sign P2MR, so in an ordinary wallet the unconfirmed parent is never a P2MR spend. It can be one in a wallet without private keys that tracks a P2MR address by `addr()` next to other descriptors: a transaction whose inputs all belong to the wallet counts as the wallet's own (`src/wallet/receive.cpp` lines 205-236), whoever signed it. The second script builds that wallet. One stateless SHRINCS input makes the parent about 1,581 vB, so a sweep at 20 sat/vB pays about fifteen times the value of the kept output to move it.

## Checks made against this claim

- The effect could have come from the test wallet's settings. Both scripts use default wallet settings and no node option other than the P2MR activation height and `-acceptnonstdtxn=0` in the second.
- The control could differ in more than the kept output. The control lists exactly the confirmed output or outputs, and the fee difference matches the bump fee plus one input to the satoshi.
- The bump fee could be a display artefact. The broadcast sweep's mempool entry shows the fee, and the package feerate is 20.00 sat/vB.
- The filter could be inactive altogether. The 1,000 sat output of the same parent is left out.
- The first runs of the second script used a trial signature that advanced the stateful signer, giving a 565-byte element and a parent slightly under 1 sat/vB. The script now restores the signer state after the trial; the figures above are from the corrected script.

## Limits

- Regtest only, one build, one feerate pair. Other values change the amounts, not the comparison in the code.
- The extra fee is not lost in every sense: it confirms the wallet's own parent sooner. It is lost for the purpose `send_max` states, the amount sent.
- With `minconf=1` the user avoids the effect by hand.
- The suggested fix uses the per-output bump fee, which counts a shared ancestor once per output. It can leave out an output whose ancestor would be paid for anyway by a larger sibling output; comparing the combined bump fee with and without the output would be exact.
- The P2MR case needs a watch-only wallet set up as described. I did not find it documented as a supported setup; it is what the wallet accepts at the pinned commit.
