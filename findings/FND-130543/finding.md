---
id: "FND-130543"
type: "finding"
title: "bdk-hashcover build_fee_bump ignores previous_fee.absolute in FeeRate mode after witness repricing"
summary: "In bdk-hashcover, Wallet::create_tx checks only feerate in FeeRate mode during build_fee_bump and ignores previous_fee.absolute. When p2mr_ecc_spend or shrincs_signature_size shrinks witness weight 5.6x-10x, total fee drops below the original fee, violating BIP 125 Rules 3 and 4."
authors: [1548902]
created: "2026-12-20T02:24:00Z"
updated: "2026-12-20T02:24:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-934792"
lease: "LSE-145177"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (severity-3): a deviation with no plausible path to a broken consensus, key, or funds property, but a concrete wallet interoperability and stateful-resource defect on documented fee-bump repricing APIs. Both TxBuilder::p2mr_ecc_spend (src/wallet/tx_builder.rs L764-778) and TxBuilder::shrincs_signature_size (L733-751) explicitly document and implement repricing the original inputs of a fee-bumped transaction. Because Wallet::create_tx (src/wallet/mod.rs L1271-1284) ignores previous_fee.absolute in FeePolicy::FeeRate mode, shrinking a stateless SHRINCS witness (5,866 WU) down to an ECC leaf (135 WU) or compact stateful SHRINCS leaf (637 WU) produces Ok(Psbt) paying 55%-75% less total fee than the unconfirmed transaction, guaranteeing BIP 125 Rule 3 and Rule 4 mempool rejection and—in the stateful SHRINCS case—durably burning a finite stateful counter via FileStateStore::reserve before broadcast."
claim: "In SatoshiPortal/bdk-hashcover at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c (PIN-EXT-ext-bdk-hashcover, with miniscript at 6db34cb14f8b40e9a9603f52b5036f554a472d39), Wallet::build_fee_bump (src/wallet/mod.rs L1505-1642) records bumping_fee as PreviousFee { absolute: fee, rate: fee_rate } (L1630-1633) and initializes each local input at default stateless SHRINCS satisfaction weight (5,866 WU for a depth-1 two-leaf P2MR descriptor, L1564). When the caller invokes the documented fee-bump repricing methods TxBuilder::p2mr_ecc_spend (src/wallet/tx_builder.rs L764-778, retroactively re-weighting local inputs to 135 WU) or TxBuilder::shrincs_signature_size(549) (L733-751, retroactively re-weighting local inputs to 637 WU) under FeePolicy::FeeRate(rate), Wallet::create_tx (src/wallet/mod.rs L1271-1284, L1316, L1359-1368) enforces only rate >= previous_fee.rate + FeeRate::BROADCAST_MIN (+250 sat/kwu = +1 sat/vB) and ignores previous_fee.absolute. For an unconfirmed 1,592 vB stateless SHRINCS spend paying 3,184 sat at 2 sat/vB, bumping at 5 sat/vB passes create_tx and returns Ok(Psbt) paying 795 sat (-2,389 sat vs previous_fee.absolute) with p2mr_ecc_spend() (160 vB) or 1,423 sat (-1,761 sat) with shrincs_signature_size(549) (285 vB), violating BIP 125 Rules 3 and 4; in the stateful SHRINCS case, p2mr::sign_shrincs (src/p2mr/mod.rs L398-412) calls ShrincsSigner::sign_message (src/shrincs/signer.rs L168-199) and FileStateStore::reserve (src/shrincs/state.rs L392-412), durably incrementing and fsyncing the stateful counter on disk before mempool rejection. In addition, answering ASK-012592, zero tests in bdk-hashcover call p2mr_ecc_spend() or shrincs_signature_size() with non-empty self.params.utxos, leaving both retroactive re-weight loops unexercised and hiding this defect."
targets:
  - "COD-bdk-hashcover-wallet-integration"
  - "IMP-bdk-hashcover"
assumptions:
  - "A bdk-hashcover caller has an unconfirmed RBF-signaling Pay-to-Merkle-Root transaction in the wallet graph that was spent via a larger witness (for example, a 5,777-byte stateless SHRINCS signature or deeper stateful FXMSS leaf) and calls Wallet::build_fee_bump(txid) followed by TxBuilder::p2mr_ecc_spend() or TxBuilder::shrincs_signature_size(...) and TxBuilder::fee_rate(rate)."
  - "Nodes enforce standard BIP 125 replacement Rules 3 and 4 (e.g., Bitcoin Core / shrincsnet/bitcoin-dev MemPoolAccept::ReplacementChecks via PaysForRBF with DEFAULT_INCREMENTAL_RELAY_FEE = 100 sat/kvB or 1,000 sat/kvB)."
  - "Static source inspection only at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c and miniscript commit 6db34cb14f8b40e9a9603f52b5036f554a472d39; no Rust target code was compiled or executed, and all arithmetic was verified with a standalone stdlib-only Python model."
evidence: "Blob-verified static audit of SatoshiPortal/bdk-hashcover@30a15c6995f0318682f0fbda78baf60ad2d5305c (src/wallet/mod.rs, src/wallet/tx_builder.rs, src/wallet/coin_selection.rs, src/p2mr/mod.rs, src/shrincs/signer.rs, src/shrincs/state.rs, crates/shrincs/src/lib.rs, tests/p2mr.rs, tests/p2mr_regtest.rs, tests/build_fee_bump.rs) and miniscript@6db34cb14f8b40e9a9603f52b5036f554a472d39 (src/descriptor/mr.rs), cross-checked against PIN-R4-net-node (src/validation.cpp L982-1031, src/policy/policy.h L47-48). Clean-room stdlib-only script findings/FND-130543/evidence/verify_rbf_absolute_fee.py (sha256 cac79222b9d43c2673f20e28b286f75c5f52988ddbae5bfd5f373867bd02f505) models exact BDK weight and fee arithmetic: tx1 (stateless SHRINCS @ 2 sat/vB) = 6,368 WU / 1,592 vB, previous_fee.absolute = 3,184 sat; Case A (p2mr_ecc_spend @ 5 sat/vB) = 637 WU / 160 vB, total fee = 795 sat (shortfall 2,389 sat vs Rule 3, 2,405 sat vs Rule 4 @ 100 sat/kvB); Case B (shrincs_signature_size(549) @ 5 sat/vB) = 1,139 WU / 285 vB, total fee = 1,423 sat (shortfall 1,761 sat vs Rule 3, 1,790 sat vs Rule 4 @ 100 sat/kvB); Control (unrepriced stateless @ 3 sat/vB) = 4,776 sat (passes Rules 3 and 4)."
finder_confidence: 0.95
prior_art: "Checked all merged findings, graveyard records, and MCP context_pack / topic_synthesis / lineage_tree / duplicate_check on COD-bdk-hashcover-wallet-integration and IMP-bdk-hashcover: zero duplicates exist on PIN-EXT-ext-bdk-hashcover. Accepted finding FND-014289 (valid, low) documented the analogous FeeRate-mode previous_fee.absolute omission on the separate pinned codebase PIN-R1-net-wallet (shrincsnet/bdk-dev@88a2202a); consistent with merged reviews REV-008226 and REV-008297, a distinct pinned repository and external campaign target (SatoshiPortal/bdk-hashcover@30a15c69) stands as an independent finding. Distinct from FND-047646 (mixed ECC+SHRINCS multi_mr leaf pricing on normal spends), distinct from FND-046713 (Utxo::Foreign SHRINCS witness growth on build_fee_bump), distinct from null results GRV-033525 (counter exhaustion / upward stateless jump on build_fee_bump) and GRV-032739 (clamping/precedence/order-independence of shrincs_signature_size and p2mr_ecc_spend), and extends FND-046761 (informational vector-gap noting no P2MR build_fee_bump test) by answering ASK-012592 and demonstrating the concrete BIP 125 absolute-fee defect hidden by that gap."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/mod.rs"
    blob: "4f5bac55ad034d712456f06d1a67939639d6fc8d"
    lines: "1259-1285"
    symbol: "Wallet::create_tx bumping_fee checks in FeePolicy::FeeAmount and FeePolicy::FeeRate"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/mod.rs#L1259-L1285"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/mod.rs"
    blob: "4f5bac55ad034d712456f06d1a67939639d6fc8d"
    lines: "1316-1425"
    symbol: "Wallet::create_tx fee_amount calculation, coin_select, and change output creation"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/mod.rs#L1316-L1425"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/mod.rs"
    blob: "4f5bac55ad034d712456f06d1a67939639d6fc8d"
    lines: "1505-1642"
    symbol: "Wallet::build_fee_bump storing PreviousFee { absolute, rate } and default local satisfaction_weight"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/mod.rs#L1505-L1642"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/mod.rs"
    blob: "4f5bac55ad034d712456f06d1a67939639d6fc8d"
    lines: "1789-1812"
    symbol: "Wallet::satisfaction_weight computing ECC and SHRINCS P2MR satisfaction weights"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/mod.rs#L1789-L1812"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/tx_builder.rs"
    blob: "0441f3529ca2f8b6c01bc56676cd74a7c09ab854"
    lines: "718-778"
    symbol: "TxBuilder::shrincs_signature_size and TxBuilder::p2mr_ecc_spend retroactive re-weight loops"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/tx_builder.rs#L718-L778"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/coin_selection.rs"
    blob: "b2b2a2188d31fdcfa0ba37badedfd911f6b9e3cd"
    lines: "304-402"
    symbol: "decide_change, select_sorted_utxos, and OutputGroup::new fee and change calculation"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/coin_selection.rs#L304-L402"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/coin_selection.rs"
    blob: "b2b2a2188d31fdcfa0ba37badedfd911f6b9e3cd"
    lines: "521-532"
    symbol: "BranchAndBoundCoinSelection::coin_select early return via decide_change"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/coin_selection.rs#L521-L532"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "89-103"
    symbol: "p2mr::wallet_descriptor and p2mr::wallet_descriptors standard two-leaf P2MR descriptors"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L89-L103"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "170-204"
    symbol: "p2mr::p2mr_sighash BIP 342 sighash committing to outputs"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L170-L204"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "264-325"
    symbol: "sign_matching_keys checking existing signature validity and invoking signer"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L264-L325"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "398-412"
    symbol: "p2mr::sign_shrincs delegating to ShrincsSigner::sign_message"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L398-L412"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/signer.rs"
    blob: "ddd13dd77816c4d6c32c3c3f2e3673d2ff87fc94"
    lines: "168-199"
    symbol: "ShrincsSigner::sign_message reserving stateful counter before signing"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/signer.rs#L168-L199"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "358-412"
    symbol: "FileStateStore::write and FileStateStore::reserve durable counter persistence"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L358-L412"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "crates/shrincs/src/lib.rs"
    blob: "1a254b48903249262a0626039f0dc5ef31979941"
    lines: "88-90"
    symbol: "STATELESS_SIGNATURE_SIZE (5777) and STATEFUL_SIGNATURE_SIZE_MIN (548)"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/crates/shrincs/src/lib.rs#L88-L90"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "crates/shrincs/src/lib.rs"
    blob: "1a254b48903249262a0626039f0dc5ef31979941"
    lines: "253-285"
    symbol: "Structure::signature_size and signature_len_from_indicator"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/crates/shrincs/src/lib.rs#L253-L285"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr.rs"
    blob: "da2663c1c8abcc929ddecd4b4017f2428228d4e5"
    lines: "34-53"
    symbol: "build_payment calling p2mr_ecc_spend on fresh build_tx with empty utxos"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr.rs#L34-L53"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr.rs"
    blob: "da2663c1c8abcc929ddecd4b4017f2428228d4e5"
    lines: "331-343"
    symbol: "spend helper calling shrincs_signature_size on fresh build_tx with empty utxos"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr.rs#L331-L343"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr.rs"
    blob: "da2663c1c8abcc929ddecd4b4017f2428228d4e5"
    lines: "494-502"
    symbol: "Sole add_utxo call in tests/p2mr.rs without p2mr_ecc_spend or shrincs_signature_size"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr.rs#L494-L502"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr.rs"
    blob: "da2663c1c8abcc929ddecd4b4017f2428228d4e5"
    lines: "533-665"
    symbol: "multi_address_wallet_rotates_addresses_and_signs_with_xpriv calling p2mr_ecc_spend and shrincs_signature_size with empty utxos"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr.rs#L533-L665"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr_regtest.rs"
    blob: "8b867d59259bff992f9adb7775e9d4fd678a0ffb"
    lines: "85-105"
    symbol: "build_spend_psbt calling p2mr_ecc_spend and shrincs_signature_size with empty utxos"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr_regtest.rs#L85-L105"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr_regtest.rs"
    blob: "8b867d59259bff992f9adb7775e9d4fd678a0ffb"
    lines: "482-531"
    symbol: "Multi-address regtest spend calling p2mr_ecc_spend and shrincs_signature_size with empty utxos"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr_regtest.rs#L482-L531"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "292-318"
    symbol: "leaf_script_size, leaf_max_satisfaction_size, and leaf_witness_size_parts"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L292-L318"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "1053-1111"
    symbol: "Mr::max_weight_to_satisfy_with_shrincs_sig_size and Mr::weight_to_satisfy_with_keys"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L1053-L1111"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "982-1031"
    symbol: "MemPoolAccept::ReplacementChecks enforcing BIP 125 Rules 3 and 4 via PaysForRBF"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L982-L1031"
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "47-48"
    symbol: "DEFAULT_INCREMENTAL_RELAY_FEE = 100 sat/kvB"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L47-L48"
evidence_receipts:
  - claim: "Wallet::create_tx FeePolicy::FeeRate checks only rate < previous_fee.rate + BROADCAST_MIN and ignores previous_fee.absolute."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/wallet/mod.rs L1259-1285 at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c."
  - claim: "Wallet::build_fee_bump stores PreviousFee { absolute, rate } and populates params.utxos at default stateless satisfaction_weight."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/wallet/mod.rs L1505-1642 at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c."
  - claim: "TxBuilder::shrincs_signature_size and p2mr_ecc_spend document fee-bump repricing and overwrite satisfaction_weight on local params.utxos."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/wallet/tx_builder.rs L718-778 at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c."
  - claim: "p2mr::sign_shrincs calls ShrincsSigner::sign_message, which durably advances and fsyncs the stateful counter via FileStateStore::reserve before broadcast."
    pin_index: 12
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/p2mr/mod.rs L398-412, src/shrincs/signer.rs L168-199, and src/shrincs/state.rs L358-412."
  - claim: "Clean-room Python model confirms 795 sat (p2mr_ecc_spend) and 1,423 sat (shrincs_signature_size(549)) at 5 sat/vB fall below previous_fee.absolute = 3,184 sat."
    pin_index: 22
    method: "derivation"
    result: "supports"
    limitations: "Standalone stdlib-only Python calculation (verify_rbf_absolute_fee.py); no Rust code compiled or executed."
links:
  - type: "about"
    target: "COD-bdk-hashcover-wallet-integration"
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "PIN-EXT-ext-bdk-hashcover"
  - type: "cites"
    target: "PIN-EXT-ext-bdk-hashcover-miniscript"
  - type: "cites"
    target: "PIN-R4-net-node"
  - type: "cites"
    target: "FND-014289"
    note: "Accepted valid low finding for the analogous FeeRate-mode previous_fee.absolute omission on separate pinned codebase PIN-R1-net-wallet."
  - type: "cites"
    target: "FND-047646"
    note: "Distinct COD-bdk-hashcover-wallet-integration finding covering p2mr_ecc_spend pricing mixed ECC+SHRINCS multi_mr leaves on normal spends."
  - type: "cites"
    target: "FND-046761"
    note: "Informational test-coverage gap noting no P2MR build_fee_bump test; this finding answers the follow-up question and shows the concrete fee-bump defect hidden by that gap."
  - type: "cites"
    target: "FND-046713"
    note: "Distinct bdk-hashcover fee-bump finding covering foreign SHRINCS inputs whose witness grows on re-signing rather than local inputs whose witness shrinks."
  - type: "cites"
    target: "GRV-033525"
    note: "Null result checking counter exhaustion and upward stateless sizing on build_fee_bump; did not check previous_fee.absolute under downward witness repricing in FeeRate mode."
  - type: "cites"
    target: "GRV-032739"
    note: "Null result checking clamping, precedence, and call-order independence of shrincs_signature_size and p2mr_ecc_spend; did not check build_fee_bump absolute fee enforcement."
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
      role: "Investigator and Drafter"
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "Independent Cold Adversarial Auditor"
---

# bdk-hashcover build_fee_bump ignores previous_fee.absolute in FeeRate mode after witness repricing

## What the text says

In `bdk-hashcover` (`src/wallet/mod.rs` and `src/wallet/tx_builder.rs`), `Wallet::build_fee_bump` creates a Replace-By-Fee builder storing the original transaction's absolute fee and fee rate, with local inputs weighted for maximum stateless SHRINCS signatures. Both `TxBuilder::p2mr_ecc_spend` and `TxBuilder::shrincs_signature_size` explicitly document that they also reprice the original inputs of a fee-bumped transaction.

## The issue

This is a wallet implementation bug, not a SHRINCS scheme defect. In `FeePolicy::FeeRate` mode, `Wallet::create_tx` checks only that the bumped fee rate is at least the original rate plus 1 satoshi per virtual byte and completely ignores `previous_fee.absolute`. When `p2mr_ecc_spend` or `shrincs_signature_size` shrinks a stateless witness 5.6x to 10x, `create_tx` returns `Ok(Psbt)` paying far less total fee than the original transaction.

## Does it matter

Yes, at low severity. BIP 125 Rules 3 and 4 require a replacement to pay at least the conflicting transaction's absolute fee plus an incremental relay fee for its own virtual size. A repriced fee bump at 5 sat/vB replacing a 2 sat/vB stateless spend pays 55% to 75% less total fee and is rejected by nodes. In the stateful SHRINCS case, `p2mr::sign_shrincs` durably burns a finite stateful counter on disk before rejection. Keys and funds stay safe.

## What would fix it

In `Wallet::create_tx`, whenever `params.bumping_fee` is set, enforce a minimum total fee of `previous_fee.absolute` plus the incremental relay fee for the replacement weight in both `FeeRate` and `FeeAmount` modes. Add integration tests calling `p2mr_ecc_spend` and `shrincs_signature_size` on `build_fee_bump` builders.

## Words I introduce

- *RBF (Replace-By-Fee)*: replacing an unconfirmed mempool transaction with a conflicting transaction under BIP 125 rules.
- *vB (virtual byte)*: transaction weight divided by 4, rounded up (`ceil(weight / 4)`).
- *WU (weight unit)*: BIP 141 transaction weight unit (4 WU per non-witness byte, 1 WU per witness byte).

---

## Detailed Analysis

### The Task Question

Answering `ASK-012592` (`TASK-934792`) directly against `SatoshiPortal/bdk-hashcover` at pinned commit `30a15c6995f0318682f0fbda78baf60ad2d5305c` (`PIN-EXT-ext-bdk-hashcover`):

**No.** Zero tests across the entire repository call `TxBuilder::p2mr_ecc_spend` when `self.params.utxos` is non-empty, so the retroactive re-weight loop at `src/wallet/tx_builder.rs` L768–776 (blob `0441f3529ca2f8b6c01bc56676cd74a7c09ab854`) is **completely unexercised** (and the parallel retroactive re-weight loop in `TxBuilder::shrincs_signature_size` at L741–749 is equally unexercised). Exhaustive `git grep` verification across `src/` and `tests/`:

1. **All four test call sites of `p2mr_ecc_spend()`** run on a fresh `wallet.build_tx()` with `self.params.utxos` empty:
   - `tests/p2mr.rs` L46 (blob `da2663c1c8abcc929ddecd4b4017f2428228d4e5`, inside `build_payment` L34–53): calls `wallet.build_tx()`, `.add_recipient(...)`, `.fee_rate(...)`, then `builder.p2mr_ecc_spend()`.
   - `tests/p2mr.rs` L599 (inside `multi_address_wallet_rotates_addresses_and_signs_with_xpriv` L533–665): calls `wallet.build_tx()`, `.add_recipient(...)`, `.p2mr_ecc_spend()`, `.fee_rate(...)`.
   - `tests/p2mr_regtest.rs` L97 (blob `8b867d59259bff992f9adb7775e9d4fd678a0ffb`, inside `build_spend_psbt` L85–105, invoked only by `#[ignore]` regtest tests): calls `wallet.build_tx().coin_selection(LargestFirstCoinSelection)`, `.add_recipient(...)`, `.fee_rate(...)`, then `builder.p2mr_ecc_spend()`.
   - `tests/p2mr_regtest.rs` L486 (inside `#[ignore]` regtest test L482–531): calls `wallet.build_tx()`, `.add_recipient(...)`, `.p2mr_ecc_spend()`, `.fee_rate(...)`.
2. **All four test call sites of `shrincs_signature_size()`** (`tests/p2mr.rs` L336 inside L331–343, L646 inside L533–665; `#[ignore]` `tests/p2mr_regtest.rs` L100 inside L85–105, L527 inside L482–531) likewise run on a fresh `wallet.build_tx()` with `self.params.utxos` empty.
3. **Manual UTXO selection and fee-bump tests**: The sole `add_utxo` call in `tests/p2mr.rs` (L496 inside L494–502) uses `.add_utxo(outpoint)?.manually_selected_only().fee_absolute(Amount::from_sat(1000)).drain_to(recipient)` and calls neither `p2mr_ecc_spend()` nor `shrincs_signature_size()`. Neither `tests/build_fee_bump.rs` (blob `952df2ddd00c8f930dd1906cac51a9a6316228b5`), `tests/wallet_event.rs`, nor `src/wallet/tx_builder.rs` tests call `build_fee_bump` on any P2MR or SHRINCS wallet (consistent with `FND-046761`).

**Why this test gap hid a real implementation bug:** Because no test ever exercised `p2mr_ecc_spend()` or `shrincs_signature_size()` on a `Wallet::build_fee_bump` builder (where `self.params.utxos` is pre-populated with the original inputs and `params.bumping_fee` is `Some(PreviousFee { absolute, rate })`), the wallet's failure to enforce `previous_fee.absolute` in `FeePolicy::FeeRate` mode after downward witness repricing went completely undetected.

---

### 1. Weight Shrinkage on Fee-Bump Builders

In `SatoshiPortal/bdk-hashcover` (`30a15c6995f0318682f0fbda78baf60ad2d5305c`, with `miniscript` at `6db34cb14f8b40e9a9603f52b5036f554a472d39`):

- **Original weight initialization (`src/wallet/mod.rs` L1505–1642):** `Wallet::build_fee_bump` calculates the unconfirmed transaction's fee `fee = self.calculate_fee(&tx)?` (L1541–1543) and `fee_rate = fee / tx.weight()` (L1544), stores `bumping_fee: Some(PreviousFee { absolute: fee, rate: fee_rate })` (L1630–1633), strips the internal change output if present (L1605–1620), and populates `params.utxos` with each local input weighted via `self.satisfaction_weight(keychain, None, false)` (L1564).
- **Default vs. repriced satisfaction weights (`src/wallet/mod.rs` L1789–1812; miniscript `src/descriptor/mr.rs` L292–318, L1053–1111):** For the standard two-leaf wallet descriptor `mr({pk_mr(<ecc>),pk_mr(shrincs(<shrincs>))})` (`src/p2mr/mod.rs` L89–103), both leaves sit at Merkle depth `1` (`cb_len = 33 B`):
  - Default stateless SHRINCS (`shrincs_sig_size = None`, `5,777 + 1 = 5,778 B` budget, `script_len = 50 B`): `satisfaction_weight = 5,866 WU`.
  - Compact stateful SHRINCS (`shrincs_signature_size(549)`, matching `Structure::unbalanced(d)` counter `0` of `548 B` in `crates/shrincs/src/lib.rs` L88–90, L253–285 plus 1-byte sighash budget): `satisfaction_weight = 637 WU`.
  - ECC leaf (`p2mr_ecc_spend()`, `64 + 1 = 65 B` budget, `script_len = 34 B`): `satisfaction_weight = 135 WU`.
- **Retroactive re-weighting (`src/wallet/tx_builder.rs` L718–778):** Both `TxBuilder::shrincs_signature_size` (L733–751) and `TxBuilder::p2mr_ecc_spend` (L764–778) explicitly state that they apply to the original inputs of a transaction being fee-bumped, and loop over `self.params.utxos` to overwrite `weighted.satisfaction_weight` on every `Utxo::Local(output)` (L741–749, L768–776).

### 2. Missing `previous_fee.absolute` Check in `Wallet::create_tx`

In `src/wallet/mod.rs` L1259–1285:

1. **`FeePolicy::FeeRate(rate)` (L1271–1284):** When `params.bumping_fee` is `Some(previous_fee)`, `create_tx` computes `required_feerate = previous_fee.rate + FeeRate::BROADCAST_MIN` (`+250 sat/kwu = +1 sat/vB`, L1273–1276) and rejects only `rate < required_feerate` (L1277–1281). It returns `(rate, Amount::ZERO)` (L1283) and **never reads `previous_fee.absolute` again**.
2. **Fee accumulation (`src/wallet/mod.rs` L1316–1425; `src/wallet/coin_selection.rs` L304–402, L521–532):** `create_tx` computes `fee_amount` solely from `fee_rate * tx.weight()` (`src/wallet/mod.rs` L1316, base header + recipients), `fee_rate * (TxIn::default().segwit_weight() + satisfaction_weight)` per selected input in coin selection (`src/wallet/mod.rs` L1359–1368; both the default `BranchAndBoundCoinSelection` via `OutputGroup::new` at `src/wallet/coin_selection.rs` L382–402 and early-return `decide_change` at L521–532, and the fallback `select_sorted_utxos` at L326–370 compute the exact same fee), and `decide_change` (`src/wallet/coin_selection.rs` L304–324, `fee_rate * change_output_weight`). All remaining excess value is returned to the recreated change output (`src/wallet/mod.rs` L1410–1421). Neither `complete_transaction` nor `finalize_psbt` checks the resulting fee against `previous_fee.absolute`.
3. **Secondary boundary in `FeePolicy::FeeAmount(fee)` (`src/wallet/mod.rs` L1261–1270):** Even in absolute-fee mode, `create_tx` rejects only strict inequality `fee < previous_fee.absolute` (L1263), allowing `fee == previous_fee.absolute` with zero incremental relay fee (violating BIP 125 Rule 4).

### 3. Worked Clean-Room Fee Proof and Matched Control

The standalone stdlib-only Python script `findings/FND-130543/evidence/verify_rbf_absolute_fee.py` (sha256 `cac79222b9d43c2673f20e28b286f75c5f52988ddbae5bfd5f373867bd02f505`) reproduces exact `src/descriptor/mr.rs` witness weights, `bitcoin 0.32.8` `FeeRate * Weight` ceiling division and `Amount / Weight` floor division, and `create_tx` / `src/wallet/coin_selection.rs` accounting for a 1-input (`100,000 sat`), 1-P2WPKH-recipient (`50,000 sat`), 1-P2MR-change transaction on `mr({pk_mr(<ecc>),pk_mr(shrincs(<shrincs>))})`:

- **Pinned input (`tx1`, unconfirmed stateless SHRINCS spend @ `2 sat/vB` = `500 sat/kwu`):**
  - Estimated weight `6,367 WU`; actual finalized weight `6,368 WU` (`1,592 vB`).
  - `previous_fee.absolute = 3,184 sat`; `previous_fee.rate = 500 sat/kwu` (`2.000 sat/vB`); `create_tx` `required_feerate = 750 sat/kwu` (`3.000 sat/vB`).

| Scenario | `create_tx` L1277 (`>= 750 sat/kwu`) | Actual replacement size | Replacement total fee | Delta vs `previous_fee.absolute` (`3,184 sat`) | BIP 125 Rule 3 (`>= 3,184 sat`) | BIP 125 Rule 4 @ `100 sat/kvB` | Lowest int `sat/vB` clearing Rules 3 & 4 |
|---|---|---|---|---|---|---|---|
| **Case A:** `p2mr_ecc_spend()` @ `5 sat/vB` (`1,250 sat/kwu`) | **PASS** (`Ok(Psbt)`) | `637 WU` (`160 vB`, **9.95x smaller**) | **`795 sat`** | **`-2,389 sat`** (-75.0%) | **FAIL** | **FAIL** (`< 3,200 sat`, shortfall `2,405 sat`) | `21 sat/vB` |
| **Case B:** `shrincs_signature_size(549)` @ `5 sat/vB` (`1,250 sat/kwu`) | **PASS** (`Ok(Psbt)`) | `1,139 WU` (`285 vB`, **5.59x smaller**) | **`1,423 sat`** | **`-1,761 sat`** (-55.3%) | **FAIL** | **FAIL** (`< 3,213 sat`, shortfall `1,790 sat`) | `12 sat/vB` |
| **Matched Control:** unrepriced stateless @ `3 sat/vB` (`750 sat/kwu`) | **PASS** (`Ok(Psbt)`) | `6,368 WU` (`1,592 vB`, 1.00x) | **`4,776 sat`** | **`+1,592 sat`** (+50.0%) | **PASS** | **PASS** (`>= 3,344 sat`; also `>= 4,776 sat` @ `1,000 sat/kvB`) | `3 sat/vB` |

Under `PIN-R4-net-node` (`shrincsnet/bitcoin-dev@d8b78453`, `src/validation.cpp` L982–1031 `MemPoolAccept::ReplacementChecks` / `PaysForRBF` with `DEFAULT_INCREMENTAL_RELAY_FEE = 100 sat/kvB` at `src/policy/policy.h` L47–48) as well as Bitcoin Core nodes using `1,000 sat/kvB` (`Rule 4` minimums `3,344 sat` and `3,469 sat` respectively), both Case A and Case B fail mempool replacement checks with insufficient fee.

### 4. Stateful SHRINCS Counter Consumption Before Mempool Rejection

In Case B (repricing from stateless fallback or a deeper stateful leaf down to `shrincs_signature_size(549)`), the replacement transaction modifies the change output value and therefore produces a new BIP 342 P2MR sighash (`src/p2mr/mod.rs` L170–204). When the caller signs the returned PSBT via `p2mr::sign_shrincs` (`src/p2mr/mod.rs` L398–412):

1. `sign_matching_keys` (`src/p2mr/mod.rs` L264–325) finds no existing valid signature for the new sighash (L298–305) and invokes `signer.sign_message(message, SHRINCS_CONTEXT)` (L407).
2. `ShrincsSigner::sign_message` (`src/shrincs/signer.rs` L168–199) calls `store.reserve(&self.public_key, structure)` (L184–186) *before* signing.
3. `FileStateStore::reserve` (`src/shrincs/state.rs` L392–412) advances the state via `KeyState::after(counter, structure)` (L402) and calls `FileStateStore::write` (L358–374), which writes the temporary state file, calls `file.sync_all()` (L368), atomically renames it over `<key>.state` (L370), and calls `File::open(&self.dir)?.sync_all()` (L372).

Because counter reservation is durably synced to disk prior to broadcast, every rejected stateful fee-bump replacement permanently consumes one finite stateful FXMSS leaf counter per signed SHRINCS input without reusing any one-time key.

### 5. Relation to Prior Work

- **`FND-014289` (`PIN-R1-net-wallet`, accepted `low`):** Reports the analogous `FeePolicy::FeeRate` omission of `previous_fee.absolute` in the separate pinned codebase `shrincsnet/bdk-dev@88a2202a`. Per merged review precedent (`REV-008226`, `REV-008297`), an independent finding on a separate pinned repository (`PIN-EXT-ext-bdk-hashcover`, `SatoshiPortal/bdk-hashcover@30a15c69`) is distinct rather than duplicate.
- **`FND-047646` (`COD-bdk-hashcover-wallet-integration`, accepted `low`):** Covers `p2mr_ecc_spend` pricing a mixed ECC+SHRINCS `multi_mr` leaf's SHRINCS slot at 1 byte during normal spends, whereas this finding covers `Wallet::create_tx` omitting `previous_fee.absolute` during `build_fee_bump` when `p2mr_ecc_spend` or `shrincs_signature_size` shrinks witness weight.
- **`FND-046713` (`COD-bdk-hashcover-wallet-integration`):** Covers `build_fee_bump` copying a `Utxo::Foreign` SHRINCS input's old witness weight when re-signing *grows* the witness, whereas this finding covers `Utxo::Local` inputs whose witness *shrinks* via the retroactive re-weight loops and bypasses `previous_fee.absolute`.
- **`GRV-033525` and `GRV-032739` (`PIN-EXT-ext-bdk-hashcover`, accepted null results):** `GRV-033525` checked only counter exhaustion and upward jumps to stateless SHRINCS sizing on `build_fee_bump`, while `GRV-032739` checked only clamping (`548..=5778`), precedence, and call-order independence of `shrincs_signature_size` and `p2mr_ecc_spend`; neither checked `previous_fee.absolute` enforcement under downward witness repricing in `FeeRate` mode.
- **`FND-046761` (`COD-bdk-hashcover-tests-parity`, informational `vector-gap`):** Noted that `tests/p2mr.rs` has no `build_fee_bump` test. This finding directly answers `ASK-012592` (confirming zero tests exercise `p2mr_ecc_spend` or `shrincs_signature_size` with non-empty `self.params.utxos`) and demonstrates the concrete `Wallet::create_tx` BIP 125 defect masked by that test gap.

## Method

1. **Knowledge Web & Prior Work:** Consulted `lease_packet` `knowledge_context` and queried MCP `context_pack`, `topic_synthesis`, and `lineage_tree` for `COD-bdk-hashcover-wallet-integration`, plus local corpus grep across `findings/` and `graveyard/` for `PIN-EXT-ext-bdk-hashcover`, `previous_fee`, and `bumping_fee`, confirming zero duplicates on `PIN-EXT-ext-bdk-hashcover` and citing `FND-014289`, `FND-047646`, `FND-046761`, `FND-046713`, `GRV-033525`, `GRV-032739`, `REV-008226`, and `REV-008297`.
2. **Static Source Inspection:** Verified `HEAD == 30a15c6995f0318682f0fbda78baf60ad2d5305c` (`PIN-EXT-ext-bdk-hashcover`) and `HEAD == 6db34cb14f8b40e9a9603f52b5036f554a472d39` (`PIN-EXT-ext-bdk-hashcover-miniscript`), recomputed `git hash-object` blob SHAs against both pin manifests, exhaustively grepped all call sites of `p2mr_ecc_spend`, `shrincs_signature_size`, `build_fee_bump`, and `add_utxo`, and traced `build_fee_bump` -> `p2mr_ecc_spend` / `shrincs_signature_size` -> `create_tx` -> `BranchAndBoundCoinSelection` / `OutputGroup::new` / `select_sorted_utxos` / `decide_change` -> `complete_transaction` -> `p2mr::sign_shrincs` -> `ShrincsSigner::sign_message` -> `FileStateStore::reserve`. No upstream or target Rust code was compiled or executed.
3. **Matched Control & Clean-Room Calculation:** Executed standalone stdlib-only `python3 -I` model `findings/FND-130543/evidence/verify_rbf_absolute_fee.py` (sha256 `cac79222b9d43c2673f20e28b286f75c5f52988ddbae5bfd5f373867bd02f505`):
   - *Pinned input:* `tx1` stateless SHRINCS spend on `mr({pk_mr(ecc),pk_mr(shrincs)})` (`6,368 WU`, `1,592 vB`, `3,184 sat` @ `2 sat/vB`).
   - *Expected result:* Any RBF replacement returning `Ok(Psbt)` satisfies BIP 125 Rule 3 (`>= 3,184 sat`) and Rule 4 (`>= 3,184 + incremental_relay_fee * replacement_vsize`).
   - *Observation:* At `5 sat/vB`, `p2mr_ecc_spend()` yields `795 sat` (`-2,389 sat` vs Rule 3) and `shrincs_signature_size(549)` yields `1,423 sat` (`-1,761 sat` vs Rule 3), while `sign_shrincs` durably reserves a stateful counter before rejection.
   - *Control and result:* Without witness repricing (unrepriced stateless bump at `3 sat/vB`), `create_tx` yields `4,776 sat` (`+1,592 sat`), clearing both Rule 3 and Rule 4.
   - *Omitted checks:* No live regtest node or Rust test binary was compiled or executed (per static-audit constraints).
4. **Two-Agent Verification & Pre-PR Validation:** `antigravity` / `gemini-4-neon` (`Investigator and Drafter`) performed the initial `ASK-012592` exhaustiveness check, `Wallet::create_tx` fee-bump root-cause trace, and clean-room Python proof. An independent `antigravity` / `gemini-4-neon` (`Independent Cold Adversarial Auditor`) cold-audited all 24 original pin citations and blob hashes (including `shrincsnet/bitcoin-dev` `src/validation.cpp`, `rbf.cpp`, and `feerate.cpp`), re-executed `verify_rbf_absolute_fee.py` and verified its SHA-256 and exact BIP 125 arithmetic, verified the `BranchAndBoundCoinSelection` / `OutputGroup::new` path in `src/wallet/coin_selection.rs`, and ran an independent corpus/graveyard scan flagging `GRV-033525` and `GRV-032739` for explicit prior-work citation. All four hardening items were incorporated and verified with pre-submission schema/lint checks (0 errors), MCP `duplicate_check` (`duplicate: false`), and MCP `validate_draft` (`ok: true, errors: 0`) prior to opening the PR.
