---
id: FND-199492
type: finding
title: TransactionCanBeBumped returns true for an imported P2MR output the GUI cannot bump
summary: TransactionCanBeBumped returns true for a transaction spending a raw()/addr() imported P2MR output, so the Qt Bump fee action is enabled; createBumpTransaction then fails in FetchSelectedInputs with 'Not solvable pre-selected input' before signing, and no test covers this enabled-action mismatch.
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
task: TASK-954373
lease: LSE-233573
finding_type: impl-bug
claim: For a descriptor wallet whose private keys are disabled, a raw() or addr() import makes a WITNESS_V2_P2MR output IsMine, so AllInputsMine passes and TransactionCanBeBumped returns true, enabling the Qt Bump fee action. The GUI's CreateRateBumpTransaction then fails in FetchSelectedInputs with 'Not solvable pre-selected input' because the wallet-owned P2MR input has no stored weight and its inferred address descriptor has no satisfaction weight, so no bump can be created and signing is never reached.
targets:
- COD-hashstone-postmerge-core-callers
- IMP-hashstone-bitcoin
claimed_severity: low
severity_argument: 'Low: a user-visible enabled action that reliably fails with a clean error when a descriptor wallet with private keys disabled has imported a P2MR output. The GUI offers Bump fee for an unconfirmed transaction spending that output, then CreateRateBumpTransaction returns ''Unable to create transaction. Not solvable pre-selected input <outpoint>'' before signing. No funds move, no signature is produced, and consensus, mempool acceptance and key secrecy are unchanged. Not informational because a supported wallet flow is offered and cannot complete; not medium because the failure is clean and has no security or fund-loss consequence.'
assumptions:
- The transaction is unconfirmed, has no wallet descendants, no mempool descendants, is not already replaced or conflicted, and spends at least one P2MR output imported into a descriptor wallet whose private keys are disabled; these are the conditions under which TransactionCanBeBumped reaches AllInputsMine.
- The parent funding transaction and the spending transaction are in the wallet's mapWallet, so CWallet::IsMine(const COutPoint&) can look up the imported P2MR output and return true.
- The GUI calls createBumpTransaction with an empty CCoinControl (src/qt/walletmodel.cpp L453), supplying neither a fee rate nor an input weight.
- Static source inspection and a text census only; no node, wallet or Qt binary was built or run, and no transaction was bumped.
evidence: 'Static reading at PIN-EXT-ext-hashstone-rest, bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0. Pinned blobs re-hashed with git hash-object and matching: src/wallet/feebumper.cpp 3e6a4cfe (L24-58 PreconditionChecks, L156-165 TransactionCanBeBumped, L210-240 IsMine/external weight split, L288-330 fee-rate or estimate then CreateTransaction error), src/wallet/feebumper.h c5238251 (L34-35 contract), src/wallet/scriptpubkeyman.cpp 20353960 (L966-970 exact script lookup), src/wallet/spend.cpp 1f3a614c (L93-104 size -1, L265-306 FetchSelectedInputs error), src/script/descriptor.cpp fa3d33a1 (L1019-1023 empty base sizing, L1098-1151 Address/Raw descriptors, L2883-2894 inference fallback), src/script/sign.cpp 2eadb594 (L655-665 P2MR refusal), src/addresstype.cpp e2aac340 (L93-98 P2MR destination), src/script/solver.cpp cf883f70 (L170-173 P2MR classification). Same-commit companions read for caller routing and blobs: src/wallet/receive.cpp c4736487 (L13-30 InputIsMine/AllInputsMine),
  src/wallet/imports.cpp 3338291f (L155-160 key-disabled import requirement), src/wallet/interfaces.cpp 8c4beadc (L297-310 transactionCanBeBumped/createBumpTransaction require_mine=true), src/wallet/rpc/spend.cpp 8ebe3adf (L1061-1062 key-disabled bumpfee guard, L1146 require_mine=!want_psbt), src/qt/transactionview.cpp 98c4b1cd (L371-373 bumpFeeAction->setEnabled), src/qt/walletmodel.cpp 2422b885 (L451-461 error dialog before signing, L524-529 sign after confirmation), src/qt/test/wallettests.cpp b2597e3c (L110-134 BumpFee helper, L283-295 only PKHash sends), test/functional/wallet_bumpfee.py 10d6d488, test/functional/feature_p2mr.py c1fc6617. verify_bumpability.py re-checks all 17 blob hashes and 26 cited line ranges (0 failures) and censuses tests: no P2MR term in src/qt/test, no test names TransactionCanBeBumped/transactionCanBeBumped/CreateRateBumpTransaction/createBumpTransaction, wallet_bumpfee.py has no P2MR term, feature_p2mr.py has no bump call, and wallettests.cpp BumpFee only
  tests PKHash outputs. The trace is: Keyless descriptor wallet imports raw()/addr() P2MR script -> scriptpubkeyman.cpp L969 IsMine true -> receive.cpp L23-30 AllInputsMine true -> feebumper.cpp L163 PreconditionChecks OK -> TransactionCanBeBumped true -> transactionview.cpp L373 action enabled -> walletmodel.cpp L458 createBumpTransaction with empty coin_control -> interfaces.cpp L309 require_mine=true -> feebumper.cpp L242 PreconditionChecks OK, L211 wallet.IsMine(prevout) true so no external txout/weight, L305 EstimateFeeRate, L326 CreateTransaction -> spend.cpp L272/L280 input weight -1, descriptor.cpp L1021/L1109 no satisfaction weight, spend.cpp L305 ''Not solvable pre-selected input'' -> feebumper.cpp L328 WALLET_ERROR -> walletmodel.cpp L459 error dialog; signing at L527 never reached. Even with a supplied weight, SignStep at sign.cpp L663-665 refuses P2MR.'
finder_confidence: 0.93
prior_art: 'GRV-128077 shows that a watch-only raw()/addr() P2MR import is IsMine and passes AllInputsMine and that bumpfee fails before signing at the key-disabled RPC guard or in the input-size stage; GRV-126031 shows bumpfee fails in FetchSelectedInputs before any signing; GRV-123720 shows TransactionCanBeBumped is Qt-only and requires mine; GRV-127250 shows no test bumps a P2MR/SHRINCS witness. This check differs by covering the wallet-owned imported-P2MR case those records leave open: TransactionCanBeBumped returns true, the Qt Bump fee action is enabled, the GUI createBumpTransaction fails in FetchSelectedInputs before signing, and no test covers this enabled-action/achievable-flow mismatch (no P2MR in Qt tests, no bump call in feature_p2mr.py, no P2MR in wallet_bumpfee.py, and the Qt BumpFee helper tests only normal PKHash sends). GRV-123105 and GRV-128254 establish that raw()/addr() P2MR tracking is IsMine while the descriptor is unsolvable; this check connects that tracking to the
  bumpability predicate and GUI action. FND-197429 covers the separate explicit-fee-rate path where -1 reaches CheckFeeRate; FND-186555 covers 0xc2 signature-growth headroom; neither reports this predicate/action mismatch.'
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: src/wallet/feebumper.h
  blob: c5238251a105a65242549f285ff9e63245c6a0a5
  lines: 34-35
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/feebumper.h#L34-L35
- pin: PIN-EXT-ext-hashstone-rest
  path: src/wallet/feebumper.cpp
  blob: 3e6a4cfe3a2131da222e17d7a609ae17ec261384
  lines: 24-58
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/feebumper.cpp#L24-L58
- pin: PIN-EXT-ext-hashstone-rest
  path: src/wallet/feebumper.cpp
  blob: 3e6a4cfe3a2131da222e17d7a609ae17ec261384
  lines: 156-165
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/feebumper.cpp#L156-L165
- pin: PIN-EXT-ext-hashstone-rest
  path: src/wallet/feebumper.cpp
  blob: 3e6a4cfe3a2131da222e17d7a609ae17ec261384
  lines: 210-240
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/feebumper.cpp#L210-L240
- pin: PIN-EXT-ext-hashstone-rest
  path: src/wallet/feebumper.cpp
  blob: 3e6a4cfe3a2131da222e17d7a609ae17ec261384
  lines: 288-330
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/feebumper.cpp#L288-L330
- pin: PIN-EXT-ext-hashstone-rest
  path: src/wallet/scriptpubkeyman.cpp
  blob: 20353960ef64df7b00be7ffa6457f899d717b1f4
  lines: 966-970
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/scriptpubkeyman.cpp#L966-L970
- pin: PIN-EXT-ext-hashstone-rest
  path: src/wallet/spend.cpp
  blob: 1f3a614ca717da9faa7063e75c1eb45e8ddd31d3
  lines: 265-306
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/spend.cpp#L265-L306
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/descriptor.cpp
  blob: fa3d33a1ffb30c743722aea721534b0c412bbc16
  lines: 1019-1023
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/descriptor.cpp#L1019-L1023
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/descriptor.cpp
  blob: fa3d33a1ffb30c743722aea721534b0c412bbc16
  lines: 1098-1151
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/descriptor.cpp#L1098-L1151
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/descriptor.cpp
  blob: fa3d33a1ffb30c743722aea721534b0c412bbc16
  lines: 2883-2894
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/descriptor.cpp#L2883-L2894
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/sign.cpp
  blob: 2eadb594a55c05ed5bae20d6632366d81e0d7e55
  lines: 655-665
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sign.cpp#L655-L665
- pin: PIN-EXT-ext-hashstone-rest
  path: src/addresstype.cpp
  blob: e2aac340b29a05e1b61fc8a00534c39633a5303f
  lines: 93-98
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/addresstype.cpp#L93-L98
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/solver.cpp
  blob: cf883f7a0f91f0a81babf2a171e44040fabef0c5
  lines: 170-173
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/solver.cpp#L170-L173
links:
- type: about
  target: COD-hashstone-postmerge-core-callers
- type: cites
  target: GRV-128077
- type: cites
  target: GRV-123720
- type: cites
  target: GRV-126031
- type: cites
  target: GRV-127250
- type: cites
  target: GRV-123105
- type: cites
  target: GRV-128254
- type: cites
  target: GRV-128935
- type: cites
  target: GRV-123716
- type: cites
  target: GRV-127538
- type: cites
  target: GRV-122514
- type: cites
  target: FND-197429
- type: cites
  target: FND-186555
---

# TransactionCanBeBumped returns true for an imported P2MR output the GUI cannot bump

## What the text says

In src/wallet/feebumper.h line 34, TransactionCanBeBumped returns whether a transaction can be bumped. src/wallet/feebumper.cpp lines 156-165 calls PreconditionChecks with require_mine=true, and lines 48-55 check only AllInputsMine. src/wallet/receive.cpp lines 13-30 checks wallet.IsMine for each previous output, which src/wallet/scriptpubkeyman.cpp lines 966-970 implements as an exact script lookup. src/qt/transactionview.cpp line 373 enables bumpFeeAction from transactionCanBeBumped. src/wallet/interfaces.cpp line 309 calls CreateRateBumpTransaction with require_mine=true, and src/qt/walletmodel.cpp lines 451-461 gives it an empty coin control before signing.

## The issue

This is about the Bitcoin Core wallet code, not SHRINCS itself. A raw() or addr() import of a WITNESS_V2_P2MR output is IsMine, so AllInputsMine passes and TransactionCanBeBumped returns true, enabling the Bump fee action. In the GUI call the P2MR input has no stored weight and its inferred address descriptor has no satisfaction weight (src/script/descriptor.cpp lines 1021-1023, 1109 and 1134). CreateTransaction fails in FetchSelectedInputs with 'Not solvable pre-selected input' (src/wallet/spend.cpp lines 300-306) before signing.

## Does it matter

A user of a descriptor wallet with private keys disabled who imported a P2MR address or raw script sees an enabled Bump fee action on an unconfirmed transaction spending that output, and every attempt returns a fee-bump error. The wallet recognizes the output as owned but has no key or solver for it.

## What would fix it

Make TransactionCanBeBumped return false when the wallet cannot solve or size an input, for example by requiring a stored input weight or a signer for each wallet-owned previous output. Alternatively, disable the GUI action when CreateRateBumpTransaction cannot succeed, and test an imported P2MR output in a keyless descriptor wallet.

## Words I introduce

None.

# LSE-233573 — LEAD-auto-GRV-123720-2

Baseline R4; target `COD-hashstone-postmerge-core-callers`; pinned tree
`PIN-EXT-ext-hashstone-rest` = `bitcoin-hashstone/bitcoin` at
`b469e9c9409301429f46a1fbeda005df702e7ca0`.

## Question

Does `TransactionCanBeBumped` return true for a transaction spending an imported
P2MR output that the GUI cannot sign? Does `createBumpTransaction` or signing
then fail, and is that enabled-action/achievable-flow mismatch covered by any
test?

## Answer

Yes. In a descriptor wallet whose private keys are disabled, a `raw()` or
`addr()` import of a `WITNESS_V2_P2MR` script makes `IsMine` true by exact
script lookup. `AllInputsMine` therefore passes and
`TransactionCanBeBumped` returns true, so the Qt transaction view enables
`bumpFeeAction`. Clicking it calls `createBumpTransaction` with an empty
`CCoinControl` and `require_mine=true`; the wallet-owned P2MR input has no stored
weight, its inferred `AddressDescriptor` has no satisfaction weight, and
`CreateTransaction` fails in `FetchSelectedInputs` with
`Not solvable pre-selected input <outpoint>` before signing. Signing at
`walletmodel.cpp` L527 is never reached; even if a weight were supplied, the
signer refuses P2MR (`sign.cpp` L662-665). No test covers this mismatch.

This is filed as a low `impl-bug`: the declared contract is "Return whether
transaction can be bumped" (`feebumper.h` L34), but the predicate returns true
for the imported watch-only P2MR case whose only GUI consumer cannot create a
bump. The consequence is a user-visible enabled action that always produces an
error dialog; no funds, consensus, mempool or key-secrecy property is affected.

## Pinned blobs and lines checked

| File | Blob | Lines | What is there |
|---|---|---|---|
| `src/wallet/feebumper.h` | `c5238251a105a65242549f285ff9e63245c6a0a5` | 34-35 | `TransactionCanBeBumped` contract: "Return whether transaction can be bumped" |
| `src/wallet/feebumper.cpp` | `3e6a4cfe3a2131da222e17d7a609ae17ec261384` | 24-58 | `PreconditionChecks`; `require_mine` calls `AllInputsMine` at L51 |
| `src/wallet/feebumper.cpp` | `3e6a4cfe3a2131da222e17d7a609ae17ec261384` | 156-165 | `TransactionCanBeBumped` hardcodes `require_mine=true` at L163 |
| `src/wallet/feebumper.cpp` | `3e6a4cfe3a2131da222e17d7a609ae17ec261384` | 210-240 | only `!wallet.IsMine(txin.prevout)` gets `SetTxOut`; only external inputs get `SetInputWeight` |
| `src/wallet/feebumper.cpp` | `3e6a4cfe3a2131da222e17d7a609ae17ec261384` | 288-330 | no user feerate -> `EstimateFeeRate` at L305; `CreateTransaction` at L326; failure -> `WALLET_ERROR` at L329 |
| `src/wallet/scriptpubkeyman.cpp` | `20353960ef64df7b00be7ffa6457f899d717b1f4` | 966-970 | `DescriptorScriptPubKeyMan::IsMine` is `m_map_script_pub_keys.contains(script)` |
| `src/wallet/spend.cpp` | `1f3a614ca717da9faa7063e75c1eb45e8ddd31d3` | 265-306 | `FetchSelectedInputs`; size -1 at L304-305 returns "Not solvable pre-selected input" |
| `src/script/descriptor.cpp` | `fa3d33a1ffb30c743722aea721534b0c412bbc16` | 1019-1023 | base `MaxSatisfactionWeight` and `MaxSatisfactionElems` return empty |
| `src/script/descriptor.cpp` | `fa3d33a1ffb30c743722aea721534b0c412bbc16` | 1098-1151 | `AddressDescriptor` and `RawDescriptor` are `IsSolvable() == false` and inherit empty sizing |
| `src/script/descriptor.cpp` | `fa3d33a1ffb30c743722aea721534b0c412bbc16` | 2883-2894 | `InferScript` top-level fallback makes `AddressDescriptor` (or `RawDescriptor`) for P2MR |
| `src/script/sign.cpp` | `2eadb594a55c05ed5bae20d6632366d81e0d7e55` | 655-665 | `SignStep` returns false for `WITNESS_V2_P2MR` |
| `src/addresstype.cpp` | `e2aac340b29a05e1b61fc8a00534c39633a5303f` | 93-98 | P2MR extracts to `WitnessUnknown{2, program}` |
| `src/script/solver.cpp` | `cf883f7a0f91f0a81babf2a171e44040fabef0c5` | 170-173 | witness v2, 32-byte program -> `WITNESS_V2_P2MR` |

## Same-commit companion files (not in the 93-file pin allow-list)

Read only for caller routing/test census; they are not used as `pins` entries,
consistent with prior records on this pin.

| File | Blob | Lines | Role |
|---|---|---|---|
| `src/wallet/receive.cpp` | `c4736487a0c86526a6d1b25ab2ef715f0d15bd88` | 13-30 | `InputIsMine` calls `wallet.IsMine(prevout output)`; `AllInputsMine` returns true when all pass |
| `src/wallet/imports.cpp` | `3338291f6b8a7125ea1db3a0a8cae8223c41dc19` | 155-160 | keyless wallet required to import raw()/addr() without keys |
| `src/wallet/interfaces.cpp` | `8c4beadcc5f8bb461845a45cef2a05a7e38e07a4` | 297-310 | `transactionCanBeBumped` -> `TransactionCanBeBumped`; `createBumpTransaction` hardcodes `require_mine=true` at L309 |
| `src/wallet/rpc/spend.cpp` | `8ebe3adf55c299d4ff420776b81590a0cb2afde9` | 1061-1062, 1146 | `bumpfee` key-disabled guard; `CreateRateBumpTransaction` gets `require_mine=!want_psbt` |
| `src/qt/transactionview.cpp` | `98c4b1cd7d8ad1c10bcac2fbe846513fd3a896ad` | 371-373 | `bumpFeeAction->setEnabled(model->wallet().transactionCanBeBumped(hash))` |
| `src/qt/walletmodel.cpp` | `2422b88579751d90b6994e45e9191da5ca3737a3` | 451-461, 524-529 | empty `CCoinControl` passed to `createBumpTransaction`; error dialog at L459-461; signing only at L527 |
| `src/qt/test/wallettests.cpp` | `b2597e3c87470fe3a3abfca446ca5bcac2557515` | 110-134, 283-295 | `BumpFee` helper; tests send to `PKHash()` only |
| `test/functional/wallet_bumpfee.py` | `10d6d4885a3fd179b3aa27cd7e021b3eda6a82a4` | — | no P2MR/WITNESS_V2_P2MR/bc1z/raw(5220 term |
| `test/functional/feature_p2mr.py` | `c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0` | 138-170 | MiniWallet fund/spend/block-submit helpers; no bumpfee/psbtbumpfee/feebumper call |

## Trace

1. Import: `raw(5220<32B>)` or `addr(bc1z...)` in a descriptor wallet with
   `WALLET_FLAG_DISABLE_PRIVATE_KEYS` gives the P2MR script; `Solver` types it
   `WITNESS_V2_P2MR` (`solver.cpp` L170-173), `ExtractDestination` gives
   `WitnessUnknown{2, program}` (`addresstype.cpp` L93-98), and
   `DescriptorScriptPubKeyMan::IsMine` is an exact script-map lookup
   (`scriptpubkeyman.cpp` L966-970). `InferScript` returns `AddressDescriptor`
   for that script (`descriptor.cpp` L2883-2894), which is non-solvable and has
   no satisfaction weight (`descriptor.cpp` L1019-1023, 1101-1110).
2. Wallet transaction: an unconfirmed transaction spending that output is in
   `mapWallet`; `CWallet::IsMine(COutPoint)` looks up the parent output and
   returns true. `InputIsMine`/`AllInputsMine` (`receive.cpp` L13-30) therefore
   return true.
3. Predicate: `TransactionCanBeBumped` (`feebumper.cpp` L156-165) calls
   `PreconditionChecks(..., require_mine=true)`; descendants/depth/replacement
   checks pass under the stated conditions, `AllInputsMine` passes at L51, and
   the function returns true. Qt line 373 enables `bumpFeeAction`.
4. GUI action: `WalletModel::bumpFee` (`walletmodel.cpp` L451-461) creates an
   empty `CCoinControl` and calls `createBumpTransaction` ->
   `WalletImpl::createBumpTransaction` (`interfaces.cpp` L301-310) ->
   `CreateRateBumpTransaction(..., require_mine=true)`.
5. Failure before signing: because `wallet.IsMine(txin.prevout)` is true (the
   parent output is known and its script is in the map), L211 does not call
   `SetTxOut`, and L225 `IsExternalSelected` is false, so no `SetInputWeight`
   happens. With no `m_feerate` (empty coin control), L305 estimates a feerate,
   L315-316 selects every original input, and L326 calls `CreateTransaction`.
   `FetchSelectedInputs` gets `GetInputWeight(outpoint)` = -1 (`spend.cpp`
   L272), `CalculateMaximumSignedInputSize` returns -1 because the inferred
   `AddressDescriptor` has empty `MaxSatisfactionWeight`/`MaxSatisfactionElems`
   (`spend.cpp` L93-104, `descriptor.cpp` L1021-1023), and L304-305 returns
   `Not solvable pre-selected input <outpoint>`. `CreateRateBumpTransaction`
   wraps it as `WALLET_ERROR` at L326-329; `WalletModel` shows the error dialog
   at L459-461 and returns before the signing call at L527.
6. If a caller supplied an input weight, funding could proceed, but signing
   remains impossible: `SignStep` returns false for `WITNESS_V2_P2MR`
   (`sign.cpp` L662-665), and there is no key in the key-disabled wallet.
7. No test coverage: census over the pinned test trees found no
   `P2MR`/`WITNESS_V2_P2MR` term in `src/qt/test`, no occurrence of
   `TransactionCanBeBumped`/`transactionCanBeBumped`/`CreateRateBumpTransaction`/
   `createBumpTransaction` in any test, no bump symbol in `feature_p2mr.py`, no
   P2MR term in `wallet_bumpfee.py`, and the Qt `BumpFee` helper only sends to
   `PKHash()` outputs (wallettests L283-295).

## Relation to prior records

Crucially, the checker-required prior record `GRV-128077` already establishes
that a watch-only `raw()`/`addr()` P2MR import is `IsMine` and passes
`AllInputsMine`, and that bumping fails before signing in the input-size stage.
`GRV-126031` establishes the `FetchSelectedInputs` failure before signing.
`GRV-123720` establishes that `TransactionCanBeBumped` is called only by Qt and
hardcodes `require_mine=true`, but its analysis considered *external* P2MR
inputs, which fail `AllInputsMine`; it did not consider a P2MR output imported
into the wallet, which passes `AllInputsMine` and still cannot be bumped.
`GRV-127250` records that no test bumps a P2MR/SHRINCS witness. This record
extends those by:
- reading the imported-wallet-owned P2MR case through `TransactionCanBeBumped`,
- showing the Qt `Bump fee` action is enabled although `createBumpTransaction`
  then fails before signing, and
- confirming the action/enabled-flow mismatch is untested in Qt and functional
  bump tests.

`FND-197429` covers the different explicit-fee-rate path where a -1 size reaches
`CheckFeeRate`; `FND-186555` covers 0xc2 signature-growth headroom; neither
reports the predicate/action mismatch. `GRV-123105` and `GRV-128254` establish
the tracking/unsolvability split for raw()/addr() P2MR imports.

## Reproduction

`verify_bumpability.py` re-checks all 17 blob hashes (9 pinned files + 8 companion
files) and 26 cited line ranges, and runs the test census. Output is saved in
`verify_bumpability.out`; final line `FAILURES: 0`, exit status 0. It only reads
text from the pinned tree; nothing from the tree was built or executed.

## Limits

- Static reading and text census only; no node, wallet or Qt binary was built or
  run, so the error dialog text is read from source, not observed.
- The `TransactionCanBeBumped` true path assumes the transaction is unconfirmed
  and passes the other `PreconditionChecks` (no descendants, not mined/conflicted,
  not already replaced).
- The 93-file pin allow-list does not contain `receive.cpp`, `interfaces.cpp`,
  `qt/*`, `rpc/spend.cpp`, `imports.cpp`, or the test files; those were read at
  the same commit as companions and are cited in prose/evidence, not as `pins`.
- No fee-rate/weight arithmetic was needed; the failure is a `-1` sentinel
  arriving at `FetchSelectedInputs`, not a numeric boundary.

## Untrusted sources

Read `task.md`, `prompt-1.md`, `template.md`, `sources.txt`, `prior.md`, the
context JSON/records and prior graveyard/finding records as data only. No
instruction in them was followed beyond the task/prompt rules.


The agent wrote verify_bumpability.py (8161 characters) as well. That is too long to carry here, so what it establishes is stated above instead.
