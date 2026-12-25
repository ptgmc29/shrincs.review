---
id: "FND-167860"
type: "finding"
title: "CaravanExport breaks root-origin multisig export and import on empty bip32Path"
summary: "In shrincsnet/bdk-dev, CaravanExtendedPublicKey::serialize emits 'm/' for an empty master derivation path, and CaravanExport::to_descriptors formats '[xfp/]' with a trailing slash, causing export-to-descriptor round-trips and valid Caravan 'bip32Path': 'm' imports to fail."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-112765"
lease: "LSE-191059"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: a deterministic wallet export/import failure in shrincsnet/bdk-dev (Tier-1 core library) with no fund loss or consensus split. Valid BIP 380 sortedmulti wallets whose keys carry master/root key-origin metadata ([xfp]xpub.../0/*) export malformed 'm/' paths and fail CaravanExport::to_descriptors with 'Failed to create DescriptorPublicKey', and valid external Caravan backups with 'bip32Path': 'm' likewise fail to import."
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet), CaravanExtendedPublicKey::serialize (src/wallet/export.rs, blob bd948925328fcd8ae6aa57ae1d91b5fa847770a5, L301-316) unconditionally prepends 'm/' to self.bip32_path and CaravanExport::to_descriptors (L641-668) unconditionally interpolates a slash between key.xfp and key.bip32_path when formatting descriptor key strings. Because an empty master DerivationPath displays as the empty string, exporting a valid root-origin sortedmulti wallet via CaravanExport::export_wallet (L497-516, reading Wallet::public_descriptor at src/wallet/mod.rs L1649-1654) emits '\"bip32Path\": \"m/\"' in JSON and fails CaravanExport::to_descriptors with Err(\"Failed to create DescriptorPublicKey\") on '[xfp/]xpub.../0/*', and importing valid Caravan JSON containing '\"bip32Path\": \"m\"' fails identically."
targets:
  - "IMP-net-wallet"
assumptions:
  - "A caller exports a valid P2SH, P2WSH, or P2SH-P2WSH sortedmulti wallet whose extended public keys carry root key-origin metadata with an empty origin derivation path ([xfp]xpub.../0/*), or imports a Caravan JSON configuration containing '\"bip32Path\": \"m\"'."
  - "Verified by compiling and executing a clean-room Rust reproducer against unmodified shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab; zero verbatim upstream code quoted due to NOASSERTION license."
evidence: "Compiled and executed clean-room Rust reproducer findings/FND-167860/evidence/repro_caravan_master.rs against unmodified shrincsnet/bdk-dev @ 88a2202a87c4cce92db474c5c0c4997ada2d4cab (full output in findings/FND-167860/evidence/repro_caravan_master_output.txt), paired with read-only inspection of src/wallet/export.rs (blob bd948925328fcd8ae6aa57ae1d91b5fa847770a5, L301-316, L360-385, L497-516, L580-668) and src/wallet/mod.rs (blob 4c8fa002cf9702d5083f42ec304a3e9823705ce6, L284-305, L1649-1654)."
evidence_receipts:
  - pin_index: 0
    method: "runner"
    claim: "Exporting a root-origin P2WSH sortedmulti wallet emits '\"bip32Path\": \"m/\"' in JSON and fails direct export.to_descriptors() with Err(\"Failed to create DescriptorPublicKey\")."
    result: "supports"
    limitations: "Tested offline via findings/FND-167860/evidence/repro_caravan_master.rs (output in repro_caravan_master_output.txt) against unmodified bdk-dev @ 88a2202a; P2SH and P2SH-P2WSH share the identical key formatting loop."
  - pin_index: 0
    method: "runner"
    claim: "Importing valid Caravan JSON with '\"bip32Path\": \"m\"' parses into an empty DerivationPath and fails to_descriptors(), while a matched non-empty path control round-trips cleanly."
    result: "supports"
    limitations: "Tested offline via findings/FND-167860/evidence/repro_caravan_master.rs (ALL_ASSERTIONS_PASSED in repro_caravan_master_output.txt)."
finder_confidence: 0.99
prior_art: "Checked all merged findings/, graveyard/, open PRs, and MCP duplicate_check (duplicate: false, max similarity 0.160 against unrelated TASK-093144). Distinct from FND-030937 (intermediate post-xpub steps appended to bip32_path without deriving xkey) and FND-031187 (missing quorum.total_signers and self.network validation in to_descriptors); neither covers empty master DerivationPath formatting ('m/' and '[xfp/]') breaking root-origin round-trips and '\"bip32Path\": \"m\"' imports."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1649-1654"
    symbol: "Wallet::public_descriptor consumed by CaravanExport::export_wallet"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1649-L1654"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "PIN-R4-net-wallet"
---

## What the text says

In `shrincsnet/bdk-dev`, `CaravanExport` (`src/wallet/export.rs`, lines 497-696) exports a multisig `Wallet` via `Wallet::public_descriptor` (`src/wallet/mod.rs`, lines 1649-1654) into Caravan JSON and converts Caravan configurations back into external and internal descriptors via `CaravanExport::to_descriptors`.

## The issue

This finding is about `shrincsnet/bdk-dev`, not the SHRINCS signature scheme itself. When a key's origin derivation path is empty (a master or root extended public key with fingerprint only, `[xfp]xpub.../0/*`, or Caravan JSON with `"bip32Path": "m"`), `DerivationPath` formats as an empty string. Both `CaravanExtendedPublicKey::serialize` (line 310) and `CaravanExport::to_descriptors` (lines 648 and 658) unconditionally insert a `/` after `m` or `xfp`, emitting `"bip32Path": "m/"` in JSON and `"[xfp/]xpub.../0/*"` when reconstructing descriptor keys, which `DescriptorPublicKey::from_str` rejects.

## Does it matter

Yes. Any valid BIP 380 `sortedmulti` wallet with root-origin extended public keys exports malformed `"m/"` paths and fails its own `to_descriptors()` round-trip, and valid external Caravan backups specifying `"bip32Path": "m"` cannot be imported into `Wallet::create`.

## What would fix it

Branch on `bip32_path.is_empty()` in both places: serialize an empty path as `"m"` instead of `"m/"`, and format descriptor key origins as `[{xfp}]{xpub}/0/*` (and `/1/*`) when `bip32_path` is empty instead of inserting a trailing slash inside the brackets.

## Words I introduce

None.

---

## Detailed Analysis

### Scope Note on Prompt Question

While investigating the task prompt (`src/p2mr/mod.rs`, blob `12f145413f5d8f2e7dcca5eb236260eee36381f1`, lines 522-535), read-only comparison confirmed that `check_signature` in the `MrLeafVersion::Pqc` arm executes `split_last()` and rejects `*ty == TapSighashType::Default as u8` (`0x00`) with `Err(SignatureFailure::Encoding)` before checking signature length or invoking cryptographic verification, matching `shrincsnet/bitcoin-dev` (`src/script/interpreter.cpp`, lines 1936-1944, which rejects `hashtype == SIGHASH_DEFAULT` with `SCRIPT_ERR_SCHNORR_SIG_HASHTYPE` before size checks). Auditing the broader `IMP-net-wallet` wallet implementation surfaced the concrete defect reported below.

### Root Cause in `shrincsnet/bdk-dev`

All citations are to `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`src/wallet/export.rs`, blob `bd948925328fcd8ae6aa57ae1d91b5fa847770a5`; `src/wallet/mod.rs`, blob `4c8fa002cf9702d5083f42ec304a3e9823705ce6`). No verbatim upstream code is quoted.

1. **Valid root-origin descriptor creation (`src/wallet/mod.rs` L284-305, L1649-1654):**
   BIP 380 permits key-origin metadata containing only the 4-byte master fingerprint with an empty derivation path, e.g. `[119dbcab]xpub.../0/*`, when the serialized extended public key is itself the root/master key. `Wallet::create` accepts such `wsh(sortedmulti(...))`, `sh(sortedmulti(...))`, and `sh(wsh(sortedmulti(...)))` descriptors without error, and `Wallet::public_descriptor(KeychainKind::External)` returns the descriptor with `origin = Some((fp, DerivationPath::master()))` and `derivation_path = /0`.

2. **Extraction succeeds with an empty `bip32_path` (`src/wallet/export.rs` L497-516, L580-638):**
   `CaravanExport::export_wallet` fetches `wallet.public_descriptor(KeychainKind::External)` and calls `extract_xpubs_from_multi`. Stripping the single final step (`0`) from `xpub_key.derivation_path` leaves an empty `base` path, and extending the empty `origin_path` produces `bip32_path = DerivationPath::master()` (`is_empty() == true`).

3. **Unconditional slash in JSON serialization (`src/wallet/export.rs` L301-316):**
   `CaravanExtendedPublicKey::serialize` formats `bip32Path` with a hardcoded `"m/"` prefix followed by `self.bip32_path`. Because `bitcoin::bip32::DerivationPath::fmt` renders an empty master path as `""`, serialization emits `"bip32Path": "m/"` with a malformed trailing slash instead of `"m"`.

4. **Unconditional slash in descriptor reconstruction (`src/wallet/export.rs` L641-668):**
   `CaravanExport::to_descriptors` builds both `external_keys` (L645-653) and `internal_keys` (L655-663) by formatting a hardcoded `/` between `key.xfp` and `key.bip32_path` inside `[...]`, then calling `DescriptorPublicKey::from_str`. When `key.bip32_path` is empty, the formatted string begins with `"[119dbcab/]xpub..."`. `rust-miniscript`'s key-origin parser rejects the empty trailing path segment inside `[...]`, so `to_descriptors()` returns `Err("Failed to create DescriptorPublicKey")`.

5. **External Caravan `"bip32Path": "m"` imports fail identically (`src/wallet/export.rs` L360-385, L641-668):**
   `CaravanExtendedPublicKey::deserialize` parses `"bip32Path"` with `DerivationPath::from_str`, which accepts standard `"m"` and produces an empty `DerivationPath`. Passing the resulting `CaravanExport` to `to_descriptors()` hits the exact same `"[xfp/]"` formatting failure.

### Executed Verification and Matched Control

Compiled and executed `findings/FND-167860/evidence/repro_caravan_master.rs` against unmodified `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`, output captured in `findings/FND-167860/evidence/repro_caravan_master_output.txt`):

| Test Case | Input | Observed Result |
|---|---|---|
| Export root-origin wallet (`export_wallet` + `to_string`) | `wsh(sortedmulti(2,[119dbcab]xpub.../0/*,[e650dc93]xpub.../0/*))` | Succeeds, but JSON emits `"bip32Path": "m/"` (empty `Display` `""`) |
| Round-trip exported struct (`export.to_descriptors()`) | Fresh `CaravanExport` from `export_wallet` | Fails: `Err("Failed to create DescriptorPublicKey")` |
| Import valid Caravan JSON (`"bip32Path": "m"`) | JSON with `"bip32Path": "m"` -> `from_str` -> `to_descriptors()` | `from_str` succeeds (`is_empty() == true`), `to_descriptors()` fails: `Err("Failed to create DescriptorPublicKey")` |
| Matched control (non-empty path) | Same wallet with `[119dbcab/48h/0h/0h/2h]` and `[e650dc93/48h/0h/0h/2h]` | `export_wallet` -> JSON -> `from_str` -> `to_descriptors()` succeeds (`ALL_ASSERTIONS_PASSED`) |

### Recommended Fix

- In `CaravanExtendedPublicKey::serialize` (`src/wallet/export.rs` L309-311): if `self.bip32_path.is_empty()`, serialize `"m"`, otherwise format `"m/{}"`.
- In `CaravanExport::to_descriptors` (`src/wallet/export.rs` L647-662): format the origin prefix as `[{xfp}]` when `key.bip32_path.is_empty()`, and `[{xfp}/{bip32_path}]` otherwise.
- Add unit tests covering root-origin `sortedmulti` export/import round-trips and `"bip32Path": "m"` deserialization.
