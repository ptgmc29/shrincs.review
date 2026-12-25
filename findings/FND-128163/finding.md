---
id: "FND-128163"
type: "finding"
title: "exportwatchonlywallet keeps an unused(KEY) descriptor and marks a non-ranged change address as receive"
summary: "The exported watch-only wallet contains the unused() descriptor made by addhdkey, which importdescriptors refuses for wallets without private keys. A non-ranged descriptor imported as internal is change in the source wallet and a receive address with an empty label in the export."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-934375"
lease: "LSE-142550"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a deviation with no plausible path to a broken property; edge-case non-interoperability with no security effect. The export produces a wallet in a state the import RPC forbids, and it presents a change address as a receive address, which changes what listreceivedbyaddress, labels and the ischange field report in the watch-only copy. No funds are at risk and the watch-only wallet still tracks every output. The code is Bitcoin Core wallet code that this branch did not change."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, ExportWatchOnlyWallet adds every exported descriptor to the new wallet with AddWalletDescriptor(w_desc, dummy_keys, \"\", false) (src/wallet/export.cpp line 115). Under the condition that the source wallet holds an unused(KEY) descriptor, as addhdkey creates, the exported wallet, which has private keys disabled, contains unused(<xpub>); importdescriptors rejects exactly that with 'Cannot import unused() to wallet without private keys enabled' (src/wallet/rpc/backup.cpp lines 262-266). Under the condition that the source wallet holds a non-ranged descriptor imported with internal=true, the fixed internal=false makes AddWalletDescriptor add an address-book entry with purpose receive and the empty label for its address (src/wallet/wallet.cpp lines 3848-3863): getaddressinfo reports ischange true in the source wallet and false in the exported one, and a payment to the address appears in listreceivedbyaddress of the exported wallet only. A non-ranged descriptor imported with a label is a receive address with that label in both wallets."
targets:
  - "COD-net-node-p2mr-output-policy"
  - "IMP-net-node"
assumptions:
  - "The source wallet has an unused(KEY) descriptor, which addhdkey creates, or a non-ranged descriptor imported with internal=true."
  - "The user exports it with exportwatchonlywallet and uses the exported wallet for watching or accounting."
evidence: "Executed on regtest against a build of the pinned commit (clean tree, gcc 14.2.0, Release, x86-64 Linux) with evidence/wallet_checks.py, which uses the functional test framework of the same tree. Source wallet: default descriptors, one addhdkey call (listdescriptors then shows 9 descriptors, one of them unused()), one non-ranged wpkh descriptor imported with internal=true and one imported with the label ext. exportwatchonlywallet succeeds; the file restores with restorewallet. The restored wallet has private_keys_enabled false and 11 descriptors, one of them unused(tpub...). Importing that same descriptor into another wallet without private keys fails with 'Cannot import unused() to wallet without private keys enabled'. For the internal descriptor's address: source wallet ismine true, ischange true, no labels; exported wallet ismine true, ischange false, labels [''], listed under the empty label with purpose receive. After a payment to it, listreceivedbyaddress lists the address in the exported wallet and not in the source. The labelled control address is a receive address with label ext in both."
finder_confidence: 0.9
prior_art: "Searched merged findings and graveyard records for ExportWatchOnlyWallet, exportwatchonlywallet, addhdkey and unused(, open pull requests for exportwatchonlywallet, and MCP duplicate_check. No record reports either part. Nearest: FND-001476 (the node guide omits fixed-script P2MR tracking in a watch-only wallet), a documentation point about watch-only use, and FND-117031 (another inherited wallet path). I did not compare this function with Bitcoin Core master."
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "306-308"
    symbol: "Limits: what the node wallet does"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L306-L308"
evidence_receipts:
  - claim: "The exported watch-only wallet contains the unused() descriptor made by addhdkey, which importdescriptors refuses for wallets without private keys. A non-ranged descriptor imported as internal is change in the source wallet and a receive address with an empty label in the export."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "regtest, one build (gcc 14.2.0, x86-64), default wallet settings. The wallet files are not among the pin's listed paths; the body cites them by blob. The pinned lines describe the node wallet this concerns."
    evidence_path: "findings/FND-128163/evidence/wallet_checks.py"
  - claim: "The figures above, as printed by the script."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Log lines of the test framework with timestamps removed; keys and transaction ids differ between runs. The script also contains the check of the other wallet question asked in the same batch."
    evidence_path: "findings/FND-128163/evidence/run_log.txt"
links:
  - type: "about"
    target: "COD-net-node-p2mr-output-policy"
  - type: "cites"
    target: "FND-001476"
    note: "That finding is about what the node guide says on tracking P2MR scripts in a watch-only wallet. This one is about what the export RPC puts into the watch-only wallet it creates; the two share the watch-only setting only."
  - type: "cites"
    target: "FND-117031"
    note: "A finding on another inherited wallet path of the same node, cited for the precedent that wallet RPC behaviour of this node is in scope."
follow_ups:
  - title: "Can the descriptors of a wallet made by exportwatchonlywallet be imported into a new watch-only wallet?"
    question: "exportwatchonlywallet writes an unused(KEY) descriptor into a wallet without private keys when the source wallet has one from addhdkey. If a user reads listdescriptors from the exported wallet and passes the whole list to importdescriptors on a fresh wallet created with disable_private_keys, which entries fail, is the unused() entry reported with the error 'Cannot import unused() to wallet without private keys enabled', and do getwalletinfo, createwalletdescriptor or gethdkeys behave differently in the exported wallet because of that entry?"
    why: "A wallet that cannot be re-created from its own descriptor list breaks the usual way of moving a watch-only wallet to another node."
    targets: ["COD-net-node-p2mr-output-policy"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---
## What the text says

`importdescriptors` refuses an `unused(KEY)` descriptor in a wallet without private keys: "Cannot import unused() to wallet without private keys enabled". A descriptor imported with `internal=true` is change: the wallet gives its addresses no address-book entry.

## The issue

This is about the wallet of the SHRINCSNET node, not about SHRINCS itself. `exportwatchonlywallet` copies every descriptor of a wallet into a new wallet without private keys. It copies an `unused(KEY)` descriptor as well, so the new wallet holds something the import command would have refused. It also adds every non-ranged descriptor as if it were external, so a change address of the source wallet becomes a receive address with an empty label in the exported one.

## Does it matter

A little. The exported wallet is in a state the wallet's own import rule does not allow, and it reports change as received payments: `listreceivedbyaddress` and the `ischange` field differ between the two wallets for the same address. Balances and tracking are right. No rule of the network is affected.

## What would fix it

Skip descriptors without scripts when exporting, or apply the import rule to them; and pass the descriptor's own internal flag to `AddWalletDescriptor` for non-active descriptors too, instead of a fixed `false`.

## Words I introduce

- **source wallet**: the wallet on which `exportwatchonlywallet` is called.
- **exported wallet**: the wallet restored from the file it writes.
- **non-ranged descriptor**: a descriptor for one fixed script, such as `wpkh(KEY)`.

## Source locations

The wallet files are not among the listed paths of the node pin, so they are cited by blob at commit `d8b78453361927175ce9c3c4465bd9294659f26a` of `shrincsnet/bitcoin-dev`.

| File | Lines | Blob | What |
|---|---|---|---|
| `src/wallet/export.cpp` | 91-130 | `3f4794cc0483c568c207d2181c29428ee9b53eff` | loop over the exported descriptors; L115 `AddWalletDescriptor(w_desc, dummy_keys, "", false)` |
| `src/wallet/export.cpp` | 119-128 | same | the internal flag is used for active descriptors only |
| `src/wallet/rpc/backup.cpp` | 262-266 | `f785a603cc904037891b452acb78329681ae620d` | `importdescriptors` refuses `unused()` without private keys |
| `src/wallet/wallet.cpp` | 3848-3863 | `40fc833c723822f8c7a14c29a64e7f84929a5f23` | `AddWalletDescriptor`: receive entries for non-ranged descriptors unless `internal` |

## Measurements

Source wallet: the default descriptors, one `addhdkey` call, a non-ranged `wpkh` descriptor imported with `internal=true`, and one imported with the label `ext`.

| | Source wallet | Exported wallet |
|---|---|---|
| Private keys enabled | yes | no |
| Descriptors | 9 before the two imports | 11 |
| `unused()` descriptors | 1 | 1, as `unused(tpub...)` |
| Internal descriptor's address: `ischange` | true | false |
| Its labels | none | `""`, purpose receive |
| It appears in `listreceivedbyaddress` after a payment | no | yes |
| Labelled control address | receive, label `ext` | receive, label `ext` |

Control for the first part: `importdescriptors` of the same `unused(tpub...)` into another wallet created with `disable_private_keys` fails with code -4, "Cannot import unused() to wallet without private keys enabled".

## Where SHRINCS comes in

It does not. The code is Bitcoin Core's and the branch did not change it. It is reported here because the wallet is part of the pinned node and the question was asked of it.

## Checks made against this claim

- The `unused()` entry could be dropped on restore. It is listed by `listdescriptors` of the restored wallet.
- The relabelling could apply to every imported descriptor, which would make it a matter of labels only. The labelled control keeps its label and was a receive address in the source wallet already; only the internal one changes class.
- `ischange` could be computed differently in a wallet without keys. The control address reports `ischange` false in both wallets, and the internal one differs.

## Limits

- regtest, one build, one source wallet. Ranged internal descriptors keep their internal flag through the active-descriptor branch and were not the subject.
- I did not compare this function with Bitcoin Core master.
- What else the `unused()` entry affects in a wallet without private keys was not explored; that is the follow-up.
