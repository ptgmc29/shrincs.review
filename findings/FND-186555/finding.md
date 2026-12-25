---
id: "FND-186555"
type: "finding"
title: "psbtbumpfee budgets zero signature-growth headroom for variable-size 0xc2 SHRINCS inputs"
summary: "In bitcoin-hashstone/bitcoin PR 7 (b469e9c9), STANDARD_SCRIPT_VERIFY_FLAGS runs VerifyScript on external 0xc2 SHRINCS inputs during psbtbumpfee, yet SignatureWeightChecker omits CheckShrincsSignature and SignatureWeights puts TAPSCRIPT_C2 under AssertUnreachable, budgeting 0 WU headroom."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon-high"
      role: "adversarial skeptic"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-149180"
lease: "LSE-216651"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Matches the low row of policy/severity.yaml ("A deviation with no plausible
  path to a broken property; defence-in-depth suggestions; edge-case
  non-interoperability with no security effect"), consistent with the review
  calibration of accepted low findings FND-029897 and FND-046465 on
  shrincsnet/bitcoin-dev. Consensus validation and SHRINCS key secrecy are
  unaffected (a Store-then-Sign compliant signer advances state and never
  reuses a WOTS+C leaf), and a single consecutive unbalanced-tree leaf advance
  adds only 16-17 WU (~4 vB). However, on a deeper FXMSS leaf jump or stateless
  SLH-DSA fallback (up to +5,230 WU = +1,307.5 vB per SHRINCS signature),
  psbtbumpfee budgets 0 WU headroom on external 0xc2 SHRINCS inputs, emitting
  underpriced replacement PSBTs that can drop below the original feerate or
  fail BIP 125 Rule 4 relay checks and permanently consume the stateful leaf
  used on the rejected attempt.
claim: >-
  In bitcoin-hashstone/bitcoin PR 7 at commit
  b469e9c9409301429f46a1fbeda005df702e7ca0 (PIN-EXT-ext-hashstone-rest),
  Tapscript leaf version 0xc2 introduces variable-size SHRINCS signatures
  ranging from 548 bytes (depth-1 stateful, SIGHASH_DEFAULT) to 4,615/4,616
  bytes (depth-255 stateful) and 5,777/5,778 bytes (stateless SLH-DSA fallback;
  src/crypto/shrincs.h L27-32, src/crypto/shrincs.cpp L335-341,
  src/policy/policy.h L59-62). Because BIP 363 Store-then-Sign
  (SHRINCS/bips@19e39029f73f, bip-0363.md L3035-3042, L3213-3218;
  bip-0363/docs/state.md L38-48, L181-191) requires an external SHRINCS signer
  to durably advance the FXMSS state counter (or fall back to stateless
  SLH-DSA) whenever an RBF replacement alters the SignatureHashSchnorr digest
  (key_version 0x03, tapleaf_hash over 0xc2), re-signing an external 0xc2
  SHRINCS input changes signature length by +16/+17 WU per unbalanced depth
  step and up to +5,230 WU (+1,307.5 vB) on stateless fallback. PR 7 adds
  SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_TAPSCRIPT_C2 directly to
  MANDATORY_SCRIPT_VERIFY_FLAGS and STANDARD_SCRIPT_VERIFY_FLAGS
  (src/policy/policy.h L102-131), adds
  DeferringSignatureChecker::CheckShrincsSignature (src/script/interpreter.h
  L401-404), and modifies src/wallet/feebumper.h (L96) to place
  SigVersion::TAPSCRIPT_C2 under AssertUnreachable() (L97). When psbtbumpfee
  (require_mine = false) runs feebumper::CreateRateBumpTransaction
  (src/wallet/feebumper.cpp L225-239) on an unconfirmed transaction with an
  external P2TR 0xc2 or P2MR 0xc2 SHRINCS input, VerifyScript (L235) executes
  and succeeds under STANDARD_SCRIPT_VERIFY_FLAGS, invoking
  size_checker.CheckShrincsSignature, but SignatureWeightChecker
  (src/wallet/feebumper.h L108-124) overrides only CheckECDSASignature and
  inherits DeferringSignatureChecker::CheckShrincsSignature without recording
  SHRINCS weight, while SignatureWeights::AddSigWeight (L83-99) groups
  SigVersion::TAPSCRIPT_C2 under AssertUnreachable() (not reached at runtime
  today, but structurally blocking SHRINCS wiring) and GetWeightDiffToMax()
  (L101-105) hardcodes a 72-byte ECDSA ceiling. Consequently,
  weights.GetWeightDiffToMax() (feebumper.cpp L237) always returns 0, fixing
  new_coin_control.SetInputWeight (L238) to the original witness weight and
  causing CheckFeeRate (L89-99, L298-299) and CreateTransaction (L326) to
  budget zero signature-growth headroom for external 0xc2 SHRINCS inputs.
targets:
  - "COD-hashstone-postmerge-core-callers"
  - "CON-bitcoin-state-reuse"
  - "SPC-hashstone-tapscript-c2"
assumptions:
  - "Evaluation assumes bitcoin-hashstone/bips PR 4 (621d3bb8e3cc),
    bitcoin-hashstone/bitcoin PR 6 (99618baa373e), and
    bitcoin-hashstone/bitcoin PR 7 (b469e9c94093) are merged together, with
    primary attribution pinned to PR 7 (PIN-EXT-ext-hashstone-rest) where
    src/wallet/feebumper.h, src/wallet/feebumper.cpp, src/policy/policy.h, and
    src/script/interpreter.h reside."
  - "A Bitcoin Core wallet tracks an unconfirmed replaceable transaction that
    includes at least one wallet change/recipient output or wallet input
    alongside an external P2TR 0xc2 or P2MR 0xc2 input controlled by a 48-byte
    SHRINCS key, and invokes psbtbumpfee (require_mine = false)."
  - "Static source inspection of pinned commits plus an independent read-only
    Python 3 weight/feerate arithmetic script; no upstream C++ code was built
    or executed."
evidence: >-
  Verified git blob SHAs against PIN-EXT-ext-hashstone-rest
  (bitcoin-hashstone/bitcoin@b469e9c9409301429f46a1fbeda005df702e7ca0),
  PIN-EXT-ext-bip363 (SHRINCS/bips@19e39029f73ff8a1b096ec67798d8d9675955406),
  and PIN-EXT-ext-hashstone-bips
  (bitcoin-hashstone/bips@621d3bb8e3ccf8643a1313177a997361cb538d52):
  src/wallet/feebumper.h (c5238251, L83-124), src/wallet/feebumper.cpp
  (3e6a4cfe, L89-99, L210-213, L225-239, L264, L288-303, L326),
  src/policy/policy.h (6c8fcf0c, L48, L59-62, L102-131),
  src/script/interpreter.h (f4d6ea03, L316, L378-414),
  src/script/interpreter.cpp (49112ff9, L379-407, L1603-1688, L1906-1928,
  L2059, L2244), src/crypto/shrincs.h (8030d288, L24-41),
  src/crypto/shrincs.cpp (50daa127, L335-341), src/addresstype.cpp (e2aac340,
  L93-98), src/wallet/spend.cpp (1f3a614c, L127-172), supporting file
  src/wallet/rpc/spend.cpp at b469e9c94093 (L985, L1146, L1182-1190),
  bip-0363/docs/state.md (4ef26340, L8-48, L181-191), bip-0363.md (66d8e87f,
  L324-329, L1628-1735, L3021-3042, L3213-3218), and bip-tapscript-c2.md
  (5d3b3e86, L153-163, L203-235, L433-436). Independent Python 3 arithmetic
  verification confirmed exact SHRINCS signature sizes (548 B at d=1, 564 B at
  d=2, 4,615 B at d=255, 5,777/5,778 B stateless; max delta +5,230 WU =
  +1,307.5 vB) and a concrete 2-input/2-output psbtbumpfee example with a
  valid 1-byte P2MR control block 0xc3 (orig 1,330 WU = 333 vB at 1.0 sat/vB
  bumped to 1.2 sat/vB -> budgeted 400 sat passes CheckFeeRate min 367 sat,
  but stateless re-sign at 1,640 vB fails BIP 125 Rule 4 min 497 sat by 97 sat;
  at 2.0->3.0 sat/vB, budgeted 999 sat falls to 0.740 sat/vB at d=255 and
  0.609 sat/vB stateless).
finder_confidence: 0.94
prior_art: >-
  Searched /work/repo/findings/, /work/repo/graveyard/, open PRs on
  shrincsnet/shrincs.review, and MCP duplicate_check (duplicate: false,
  similarity <= 0.714). FND-029897 (accepted valid-narrower, low) and
  FND-046465 (accepted valid, low) reported missing psbtbumpfee signature
  headroom in shrincsnet/bitcoin-dev (PIN-R1-net-node d8b78453 P2MR 0xc2/0xc4
  and branch head 52785a92 HashCover 0xc0 OP_CHECKSHRINCS*), where
  STANDARD_SCRIPT_VERIFY_FLAGS omitted the new verify flags so VerifyScript
  aborted before signature checks. This finding targets a separate external
  upstream repository and open pull request (bitcoin-hashstone/bitcoin PR 7 at
  b469e9c94093, PIN-EXT-ext-hashstone-rest) that FND-029897 and FND-046465 do
  not cover and where PR 7's own diff explicitly adds SCRIPT_VERIFY_P2MR |
  SCRIPT_VERIFY_TAPSCRIPT_C2 to STANDARD_SCRIPT_VERIFY_FLAGS (so VerifyScript
  now executes 0xc2 scripts and calls DeferringSignatureChecker::CheckShrincsSignature)
  and edits src/wallet/feebumper.h L96 to put SigVersion::TAPSCRIPT_C2 under
  AssertUnreachable(). Related graveyard records GRV-000137, GRV-000378, and
  GRV-012941 establish Store-then-Sign ordering, WOTS+C two-signature forgery
  cost (~2^38.6 H_grind calls), and ANYONECANPAY signature replay without
  counter consumption; open PR #152524 (GRV-119365, null-result) observed this
  psbtbumpfee zero-headroom behavior on b469e9c9 without filing a finding.
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/wallet/feebumper.h"
    blob: "c5238251a105a65242549f285ff9e63245c6a0a5"
    lines: "83-124"
    symbol: "SignatureWeights::AddSigWeight (TAPSCRIPT_C2 AssertUnreachable at L96-97), GetWeightDiffToMax (72B ceiling at L101-105), and SignatureWeightChecker (L108-124)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/feebumper.h#L83-L124"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/wallet/feebumper.cpp"
    blob: "3e6a4cfe3a2131da222e17d7a609ae17ec261384"
    lines: "225-239"
    symbol: "CreateRateBumpTransaction external-input VerifyScript (L235) with SignatureWeightChecker and SetInputWeight (L238)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/feebumper.cpp#L225-L239"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/policy/policy.h"
    blob: "6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d"
    lines: "59-62"
    symbol: "MAX_STANDARD_TAPSCRIPT_C2_STACK_ITEM_SIZE (5778)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/policy/policy.h#L59-L62"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/policy/policy.h"
    blob: "6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d"
    lines: "102-131"
    symbol: "MANDATORY_SCRIPT_VERIFY_FLAGS and STANDARD_SCRIPT_VERIFY_FLAGS include SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_TAPSCRIPT_C2"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/policy/policy.h#L102-L131"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.h"
    blob: "f4d6ea0391e301f09bc3eb04680e8da3b3a525ab"
    lines: "378-414"
    symbol: "DeferringSignatureChecker::CheckShrincsSignature forwarding hook (L401-404) inherited by SignatureWeightChecker"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.h#L378-L414"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/crypto/shrincs.h"
    blob: "8030d288631d7d78cd5c36cb326be894310b757e"
    lines: "24-41"
    symbol: "PUBKEY_SIZE (48), STATEFUL_SIGNATURE_SIZE_MIN (548), STATEFUL_SIGNATURE_SIZE_MAX (4615), STATELESS_SIGNATURE_SIZE (5777)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/crypto/shrincs.h#L24-L41"
  - pin: "PIN-EXT-ext-bip363"
    path: "bip-0363/docs/state.md"
    blob: "4ef263406599b7aee1272c43db573946ad1c3784"
    lines: "8-48"
    symbol: "State Management Guide: FXMSS state counter, WOTS+C reuse risk, and Store-then-Sign"
    permalink: "https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/docs/state.md#L8-L48"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "153-163"
    symbol: "Public key types table (48-byte SHRINCS, 548 to 4,615 stateful, 5,777 stateless)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L153-L163"
links:
  - type: "about"
    target: "COD-hashstone-postmerge-core-callers"
  - type: "about"
    target: "CON-bitcoin-state-reuse"
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "cites"
    target: "SPC-bip363-shrincs"
  - type: "cites"
    target: "FND-029897"
  - type: "cites"
    target: "FND-046465"
  - type: "cites"
    target: "GRV-000137"
  - type: "cites"
    target: "GRV-000378"
  - type: "cites"
    target: "GRV-012941"
follow_ups:
  - title: "Does CalculateMaximumSignedTxSize omit the 2-WU SegWit marker and flag for P2MR-only external inputs?"
    question: "In bitcoin-hashstone/bitcoin PR 7 (src/wallet/spend.cpp lines 151-158), CalculateMaximumSignedTxSize sets is_segwit by checking IsSegwit(*desc) on GetDescriptor(wallet, coin_control, txo.scriptPubKey). Because P2MR outputs map to WitnessUnknown{2, ...} (src/addresstype.cpp lines 93-98), does InferDescriptor produce an AddrDescriptor whose IsSegwit() returns false, omitting the 2-WU SegWit marker and flag when every input of a psbtbumpfee transaction is an external P2MR input?"
    why: "Underestimating witness framing weight on P2MR-only external transactions could cause exact-boundary fee-rate checks to fall short by 1 vB."
    targets:
      - "COD-hashstone-postmerge-core-callers"
      - "COD-hashstone-pr7-p2mr-witness"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Do non-mempool STANDARD_SCRIPT_VERIFY_FLAGS callers enforce P2MR and 0xc2 before DEPLOYMENT_HASHSTONE activates?"
    question: "In bitcoin-hashstone/bitcoin PR 7, src/policy/policy.h lines 102-131 add SCRIPT_VERIFY_P2MR and SCRIPT_VERIFY_TAPSCRIPT_C2 unconditionally to MANDATORY_SCRIPT_VERIFY_FLAGS and STANDARD_SCRIPT_VERIFY_FLAGS, while MemPoolAccept::PolicyScriptChecks (src/validation.cpp line 1136) strips them until DEPLOYMENT_HASHSTONE is active. Do non-mempool callers of STANDARD_SCRIPT_VERIFY_FLAGS (feebumper.cpp, psbt.cpp, sign.cpp, rawtransaction.cpp) enforce P2MR and 0xc2 rules prior to activation, diverging from mempool and pre-activation consensus?"
    why: "Divergent pre-activation script flags between mempool policy and wallet/PSBT/RPC verification can cause pre-activation P2MR or 0xc2 transactions to be accepted or rejected inconsistently across RPCs."
    targets:
      - "COD-hashstone-postmerge-core-callers"
      - "COD-hashstone-pr7-policy-deployment"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In `bitcoin-hashstone/bitcoin` PR 7 (`src/policy/policy.h`, lines 59–62 and 102–131; `src/crypto/shrincs.h`, lines 27–32), leaf version `0xc2` verifies 48-byte SHRINCS signatures ranging from 548 bytes (depth-1 stateful) to 4,615 bytes (depth-255 stateful) and 5,777 bytes (stateless, 5,778 with a hash-type byte). In `src/wallet/feebumper.cpp` (lines 225–239), `CreateRateBumpTransaction` runs `VerifyScript` with `SignatureWeightChecker` on external inputs to add maximum signature-size headroom before fee calculation.

## The issue

This finding concerns the `bitcoin-hashstone/bitcoin` PR 7 wallet fee bumper, not the SHRINCS signature scheme itself. Because PR 7 adds `SCRIPT_VERIFY_P2MR` and `SCRIPT_VERIFY_TAPSCRIPT_C2` to `STANDARD_SCRIPT_VERIFY_FLAGS`, `VerifyScript` executes external `0xc2` scripts during `psbtbumpfee` and invokes `CheckShrincsSignature`. However, `SignatureWeightChecker` (`src/wallet/feebumper.h`, lines 108–124) does not override `CheckShrincsSignature`, `SignatureWeights::AddSigWeight` (lines 83–99) places `SigVersion::TAPSCRIPT_C2` under `AssertUnreachable()`, and `GetWeightDiffToMax` (lines 101–105) hardcodes a 72-byte ceiling.

## Does it matter

Yes, at low severity. Under BIP 363 Store-then-Sign, fee-bumping an unconfirmed `0xc2` SHRINCS spend with a new sighash requires advancing the state counter or falling back to a stateless signature. Because `psbtbumpfee` budgets zero headroom, a consecutive unbalanced leaf step adds 16–17 weight units (~4 vB), while a deep jump or stateless fallback adds up to 5,230 weight units (1,307.5 vB) per signature, causing replacement transactions to underpay or fail relay and consume the stateful leaf used on the rejected attempt.

## What would fix it

Override `CheckShrincsSignature` in `SignatureWeightChecker`, remove `SigVersion::TAPSCRIPT_C2` from `AssertUnreachable()`, and budget per-signature headroom up to 5,778 bytes (or a caller-supplied maximum) in `SignatureWeights`.

## Words I introduce

- **psbtbumpfee**: Bitcoin Core's wallet RPC that builds an unsigned replacement PSBT (Partially Signed Bitcoin Transaction) via `feebumper::CreateRateBumpTransaction` with `require_mine = false`.
- **sighash**: The 32-byte transaction signature digest produced by `SignatureHashSchnorr` that a SHRINCS key signs.
- **vB**: Virtual bytes (`ceil(weight / 4)`), the size unit used for Bitcoin transaction fee rates.

---

## Detailed technical analysis

### 1. Direct answer to the Store-then-Sign and WOTS+C unforgeability question

The underlying specification and cryptographic question has a clear affirmative answer across `bip-0363.md` (`SHRINCS/bips@19e39029f73f`), `bip-0363/docs/state.md`, `bip-tapscript-c2.md` (`bitcoin-hashstone/bips@621d3bb8e3cc`), and `src/script/interpreter.cpp` (`bitcoin-hashstone/bitcoin@b469e9c94093`):

1. **RBF fee bumps change the `SignatureHashSchnorr` digest:** In `src/script/interpreter.cpp` (L1603–1688, L1906–1928), `CheckShrincsSignature` computes `SignatureHashSchnorr(..., sigversion = SigVersion::TAPSCRIPT_C2, ..., key_version = 0x03)` with `ext_flag = 1` and `tapleaf_hash` committing to leaf version `0xc2`, then verifies `shrincs::Verify(sighash, sig, "bitcoin/tapscript", pubkey)`. Any RBF replacement that modifies a change output amount, adds a fee-paying input, or changes `nLockTime` alters `SigMsg(hash_type, 1)` and yields a distinct 32-byte `sighash` (the only exception is when the original signature used `SIGHASH_SINGLE|SIGHASH_ANYONECANPAY` or `SIGHASH_NONE|SIGHASH_ANYONECANPAY` and the replacement keeps that input and paired output unchanged, allowing exact signature replay without re-signing, as recorded in `GRV-012941`).
2. **Store-then-Sign mandates advancing the FXMSS state counter before signing:** `bip-0363.md` (L324–329, L3021–3042, L3213–3218) and `bip-0363/docs/state.md` (L8–48, L181–191) require signers to increment and durably commit the FXMSS state counter in persistent, rollback-resistant storage (or durably record exhaustion and pass `state_ctr = None` to use stateless SLH-DSA) **before** invoking `shrincs_sign` on any new `(message, ctx)` pair. `bip-0363/docs/state.md` (L185) explicitly notes that even with a unique SHRINCS key per address, replacing an unconfirmed transaction via RBF is one of the primary workflows where state reuse can occur if state is mishandled.
3. **Consequence of counter reuse for WOTS+C unforgeability:** Reusing the same `state_ctr` on two distinct RBF sighashes `(msg_1, msg_2)` signs both with the identical one-time WOTS+C leaf `(leaf_height, leaf_index)`. Because `wots_c_pubkey_from_sig` only iterates each of the 32 4-bit chains forward from the signature's index `x_i` to `15` (`bip-0363.md` L1628–1735, L1830–1873), an observer who sees both signatures learns chain `i` at `m_i = min(a_i, b_i)` and can forge a valid `0xc2` signature on an arbitrary third spend message by grinding the verifier-unchecked `R` and 16-bit grinding counter until `wots_c_map_digest` outputs a constant-sum (`240`) vector `x >= m` — expected work `2^128 / N(min(a, b))` `H_grind` calls, median `~2^38.6` SHA-256 compressions (`GRV-000378`).
4. **Core wallet scope in PR 7:** `bitcoin-hashstone/bitcoin` PR 7 does not implement internal wallet SHRINCS signing (`src/script/sign.cpp` L663–665 returns `false` for `TxoutType::WITNESS_V2_P2MR`; `src/wallet/scriptpubkeyman.cpp` L100 breaks on `WITNESS_V2_P2MR`). However, Bitcoin Core's `psbtbumpfee` RPC (`src/wallet/rpc/spend.cpp` L985, L1146, L1182–1190) explicitly supports fee-bumping wallet-tracked transactions containing external inputs (`require_mine = false`), including external P2TR `0xc2` and P2MR `0xc2` SHRINCS inputs.

### 2. Concrete defect in `bitcoin-hashstone/bitcoin` PR 7 (`src/wallet/feebumper.h` & `feebumper.cpp`)

In `bitcoin-hashstone/bitcoin` PR 7 at commit `b469e9c9409301429f46a1fbeda005df702e7ca0` (`PIN-EXT-ext-hashstone-rest`), PR 7 makes four changes that directly intersect the `psbtbumpfee` external-input sizing path:

1. **PR 7 enables `SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_TAPSCRIPT_C2` in `STANDARD_SCRIPT_VERIFY_FLAGS` (`src/policy/policy.h` L102–131):** Unlike `shrincsnet/bitcoin-dev` (`FND-029897`, `FND-046465`), PR 7 adds both flags to `MANDATORY_SCRIPT_VERIFY_FLAGS` (L109–110), which `STANDARD_SCRIPT_VERIFY_FLAGS` inherits at L118.
2. **PR 7 forwards `CheckShrincsSignature` through `DeferringSignatureChecker` (`src/script/interpreter.h` L378–414):** `DeferringSignatureChecker::CheckShrincsSignature` (L401–404) delegates directly to `m_checker.CheckShrincsSignature(...)`.
3. **PR 7 maps `WITNESS_V2_P2MR` in `ExtractDestination` (`src/addresstype.cpp` L93–98):** `ExtractDestination` produces `WitnessUnknown{2, vSolutions[0]}` and returns `true`, allowing `feebumper.cpp:264` to preserve P2MR outputs when constructing a bump transaction.
4. **PR 7 edits `src/wallet/feebumper.h` L96 to place `SigVersion::TAPSCRIPT_C2` under `AssertUnreachable()` (L97):**
   - `feebumper::CreateRateBumpTransaction` (`src/wallet/feebumper.cpp` L210–213, L225–239) marks every non-wallet input (`!wallet.IsMine(txin.prevout)`, true for all external P2TR `0xc2` and P2MR `0xc2` inputs) as externally selected, initializes `input_weight = GetTransactionInputWeight(txin)` (L227), and calls `VerifyScript(txin.scriptSig, coin.out.scriptPubKey, &txin.scriptWitness, STANDARD_SCRIPT_VERIFY_FLAGS, size_checker)` (L235).
   - Because `STANDARD_SCRIPT_VERIFY_FLAGS` now includes `SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_TAPSCRIPT_C2`, `VerifyScript` executes the `0xc2` leaf script (with `MaxScriptElementSize(SigVersion::TAPSCRIPT_C2) = 6000` at `src/script/interpreter.cpp:2059`), enters `EvalChecksigTapscript` (L379, L405), calls `size_checker.CheckShrincsSignature(...)` -> `DeferringSignatureChecker::CheckShrincsSignature(...)` -> `tx_checker.CheckShrincsSignature(...)`, and returns `true`.
   - Yet `SignatureWeightChecker` (`src/wallet/feebumper.h` L108–124) overrides only `CheckECDSASignature` (L116–123) and never records SHRINCS signature weight.
   - `SignatureWeights::AddSigWeight` (L83–99) groups `SigVersion::TAPSCRIPT_C2` (L96) with fixed-size BIP 340 `TAPROOT`/`TAPSCRIPT` under `AssertUnreachable()` (L97). While `AssertUnreachable()` is not reached at runtime today (since `AddSigWeight` is only invoked from `CheckECDSASignature`), it structurally blocks wiring `CheckShrincsSignature` into `SignatureWeights`, and `GetWeightDiffToMax()` (L101–105) hardcodes `72 * m_sigs_count - m_sigs_weight`.
   - Therefore `weights.GetWeightDiffToMax()` (`feebumper.cpp` L237) always returns `0`, fixing `new_coin_control.SetInputWeight(txin.prevout, input_weight)` (L238) to the original transaction's witness weight. Both `CheckFeeRate` (via `CalculateMaximumSignedTxSize` at `feebumper.cpp` L298–299 -> `src/wallet/spend.cpp` L133–135) and `CreateTransaction` (`feebumper.cpp` L326) trust that cached input weight directly.

### 3. Exact signature-size growth under BIP 363 (`FXMSS_INDEX_BITS = 32`) and worked RBF arithmetic

Per `src/crypto/shrincs.h` (L27–32), `src/crypto/shrincs.cpp` (L335–341), and `bip-tapscript-c2.md` (L153–163, L203–216), for an indicator byte `b = sig[0]`:
- Stateful (`b < 255`, depth `d = 255 - b`): `SignatureSize(b) = 1 + 16 + ceil(min(d, 32)/8) + 2 + 512 + 16*d` bytes (`548` B at `d = 1`, `564` B at `d = 2`, `+17` B at index-width boundaries `d = 8->9`, `16->17`, `24->25`, `1,047` B at `d = 32`, `4,615` B at `d = 255`; `+1` B with an explicit non-zero `hash_type`).
- Stateless (`b = 255`): `5,777` B (`SIGHASH_DEFAULT`) or `5,778` B (with explicit `hash_type`, matching `MAX_STANDARD_TAPSCRIPT_C2_STACK_ITEM_SIZE = 5778` at `src/policy/policy.h:62`).
- Maximum single-signature witness growth for the exact same 48-byte public key: `5,778 - 548 = +5,230` WU (`+1,307.5` vB; the 3-byte CompactSize length prefix is unchanged across `[548, 5778]`).

**Worked example (verified by independent Python 3 script):**
Consider a replaceable 2-input, 2-output transaction (standard software wallet with `can_grind_r = true`):
- Non-witness framing (`154` B = `616` WU): `nVersion` (4) + `vin` count (1) + 2 inputs (82) + `vout` count (1) + 2 P2WPKH outputs (62) + `nLockTime` (4), plus SegWit marker/flag (`2` WU).
- Input 0: external P2MR `0xc2` single-key leaf (`<48B pk> OP_CHECKSIG`, 50 B script, valid 1 B P2MR control block `0xc3` = `0xc2 | 0x01` per `src/script/interpreter.cpp:2244`), originally signed at stateful depth `d = 1` (`548` B sig, `SIGHASH_DEFAULT`) -> witness weight `1 + (3 + 548) + (1 + 50) + (1 + 1) = 605` WU.
- Input 1: wallet P2WPKH input (`71` B ground-R ECDSA sig + `33` B pubkey) -> witness weight `107` WU (`108` WU when `can_grind_r = false`).
- Original weight: `616 + 2 + 605 + 107 = 1,330` WU (`333` vB).

Because `psbtbumpfee` budgets `0` WU headroom (`maxTxSize = 333` vB):
1. **Feerate collapse below original feerate:** Original pays `2.000` sat/vB (`old_fee = 666` sat). Calling `psbtbumpfee` with `fee_rate = 3` sat/vB passes `CheckFeeRate` (`999 >= 666 + 34 = 700` sat at `DEFAULT_INCREMENTAL_RELAY_FEE = 100` sat/kvB, `policy.h:48`) and deducts `999` sat. Re-signing Input 0 at `d = 2` (`1,346` WU = `337` vB) yields `2.964` sat/vB (minor shortfall), at `d = 255` (`5,397` WU = `1,350` vB) drops to **`0.740` sat/vB** (`< 2.000` sat/vB original), and on stateless fallback (`6,559`/`6,560` WU = `1,640` vB) drops to **`0.609` sat/vB**.
2. **Hard BIP 125 Rule 4 mempool rejection and stateful leaf burn:** Original pays `1.000` sat/vB (`old_fee = 333` sat). Calling `psbtbumpfee` with `fee_rate = 1.2` sat/vB budgets `400` sat (`>= 333 + 34 = 367` sat, passing `CheckFeeRate`). If the external signer exhausts its stateful tree and falls back to stateless (`1,640` vB), BIP 125 Rule 4 at `0.1` sat/vB incremental relay fee requires `333 + ceil(0.1 * 1640) = 497` sat, rejecting the signed replacement by `97` sat. When a deep stateful leaf jump fails relay or requires a re-bump, the stateful FXMSS leaf consumed before signing cannot be reused under Store-then-Sign and is permanently spent.

### 4. Attribution and relation to prior work

- Attribution: read-only static inspection of `bitcoin-hashstone/bitcoin` at commit `b469e9c9409301429f46a1fbeda005df702e7ca0` (MIT License), `bitcoin-hashstone/bips` at commit `621d3bb8e3ccf8643a1313177a997361cb538d52` (BSD-2-Clause / MIT), and `SHRINCS/bips` at commit `19e39029f73ff8a1b096ec67798d8d9675955406` (CC0-1.0 / MIT).
- Relation to prior work: `FND-029897` (P2MR `0xc2`/`0xc4`) and `FND-046465` (HashCover `0xc0` `OP_CHECKSHRINCS*`) documented analogous `feebumper` zero-headroom defects on `shrincsnet/bitcoin-dev` (`d8b78453` and `52785a92`), where `STANDARD_SCRIPT_VERIFY_FLAGS` omitted the new verify flags and aborted `VerifyScript` before signature checks. This finding documents the distinct external upstream repository and pull request `bitcoin-hashstone/bitcoin` PR 7 (`b469e9c94093`, `PIN-EXT-ext-hashstone-rest`) that `FND-029897` and `FND-046465` do not cover, where PR 7's own diff adds `SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_TAPSCRIPT_C2` to `STANDARD_SCRIPT_VERIFY_FLAGS` (so `VerifyScript` executes `0xc2` and calls `CheckShrincsSignature`) and explicitly adds `SigVersion::TAPSCRIPT_C2` under `AssertUnreachable()` in `src/wallet/feebumper.h:96-97`. `GRV-000137`, `GRV-000378`, and `GRV-012941` provide the underlying Store-then-Sign, WOTS+C reuse cost, and `ANYONECANPAY` replay references.
- Adversarial skeptic review: before commit, a fresh-context adversarial skeptic subagent (`antigravity`/`gemini-4-neon-high`) checked the draft against all pinned files in `bitcoin-hashstone/bitcoin@b469e9c9`, `bitcoin-hashstone/bips@621d3bb8`, `SHRINCS/bips@19e39029`, `/work/repo/findings/`, live open PRs, and `policy/severity.yaml`, returning `NARROW` at `low` severity. All line-number corrections (`feebumper.cpp` L210–213/L225–239/L264/L288–303/L326, `feebumper.h` L83–99/L101–105, `policy.h` L102–131, `bip-0363.md` L3213–3218, `state.md` L8–48/L181–191), the valid P2MR control block byte (`0xc3` per `interpreter.cpp:2244`), `AssertUnreachable()` runtime reachability, `can_grind_r = true` (`107` WU / `1,640` vB), pin-range splitting, and `Words I introduce` cleanup were verified and applied.
