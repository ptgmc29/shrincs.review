---
id: "FND-158630"
type: "finding"
title: "bdk-dev seed_from_xprv ignores xprv network, reusing SHRINCS key and leaf 0 across signet and mainnet"
summary: "In shrincsnet/bdk-dev, seed_from_xprv hashes only the derived 32-byte child private key and ignores Xpriv.network while suggesting m/360'/0'/0'. Signet and mainnet wallets from one master at that path get the same SHRINCS key, both register Next(0) in separate stores, and both reuse WOTS+C leaf 0."
authors: [83616987]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "gemini"
      tool: "antigravity"
      role: "clean-room re-derivation and draft"
    - model: "gemini"
      tool: "antigravity"
      role: "independent verification and consistency audit"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-938422"
lease: "LSE-179272"
finding_type: "sec"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, seed_from_xprv (src/shrincs/mod.rs L148-160) derives a 48-byte SHRINCS seed solely as HMAC-SHA512(b\"bdk SHRINCS seed\", child.private_key.secret_bytes())[..48] and ignores Xpriv.network, while its documentation (L139-147) suggests m/360'/0'/0' without mentioning network coin-type separation. Consequently, a signet tprv and a mainnet xprv from one BIP 32 master seed at m/360'/0'/0' yield byte-identical SHRINCS seeds and 48-byte public keys. When each wallet calls ShrincsSigner::generate (src/shrincs/signer.rs L163-176) with the same tree structure and its own per-network FileStateStore directory (src/shrincs/state.rs L251-320), both stores initialize KeyState::Next(0) (next=0), and the first stateful signature on each network consumes WOTS+C leaf 0 (leaf_height=254, leaf_index=1 for Structure::unbalanced(16)) on two distinct transaction digests, violating SHRINCS one-time leaf uniqueness and weakening the mainnet key."
targets:
  - "IMP-net-wallet"
  - "COD-net-wallet-psbt"
  - "COD-net-wallet-keys"
  - "COD-net-wallet-state"
  - "COD-net-wallet-signer"
claimed_severity: "medium"
severity_argument: "Medium row of policy/severity.yaml: 'a misuse hazard the spec does not guard against', and in-launch-scope item bitcoin-state-reuse (range medium to critical: operational state-reuse and missing HD derivation domain separation). Because seed_from_xprv accepts an Xpriv carrying network metadata yet omits Xpriv.network from its HMAC input and documents m/360'/0'/0' without noting BIP 44 coin-type separation, a user reusing one BIP 39/32 master across signet and mainnet with standard per-network state directories silently produces two valid stateful signatures on the same WOTS+C leaf 0, degrading mainnet unforgeability to ~2^38-2^44 hash work. Not high because triggering requires reusing one master seed across signet and mainnet at the same derivation path with separate state directories, and examples/shrincs.rs L36 uses m/360'/1'/0' for non-mainnet."
assumptions:
  - "A user or integrator derives both a signet tprv and a mainnet xprv from one BIP 39/32 master seed and passes the documented path m/360'/0'/0' (src/shrincs/mod.rs L143) to seed_from_xprv on both networks."
  - "Each network wallet maintains its own FileStateStore directory (standard mainnet vs signet data-directory separation) and initializes its signer via ShrincsSigner::generate with the same FXMSS tree structure."
evidence: "Static inspection of shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (src/shrincs/mod.rs L139-160, src/shrincs/signer.rs L163-176 and L242-269, src/shrincs/state.rs L251-346, examples/shrincs.rs L23-40, crates/shrincs/src/lib.rs L505-625) plus standalone pure-Python reproduction in evidence/repro_cross_network_leaf0_reuse.py exercising BIP 32 test vector 1 as tprv and xprv at m/360'/0'/0', keygen for Structure::unbalanced(16), two FileStateStore directories, stateful signing of two distinct transaction digests at counter 0 (leaf_height=254, leaf_index=1), signature verification, and two matched controls (BIP 44 coin-type separation m/360'/1'/0' vs m/360'/0'/0', and shared single-directory AlreadyRegistered rejection)."
evidence_receipts:
  - claim: "seed_from_xprv ignores Xpriv.network and hashes only child.private_key.secret_bytes() under fixed HMAC key 'bdk SHRINCS seed', while suggesting m/360'/0'/0'."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Verified statically at src/shrincs/mod.rs L139-160; Rust crate was not compiled."
  - claim: "One BIP 32 master as signet tprv and mainnet xprv at m/360'/0'/0' yields identical 48-byte seeds and public keys, two next=0 state files, and two valid 548-byte stateful signatures reusing leaf (height=254, index=1) on distinct digests."
    pin_index: 5
    method: "runner"
    result: "supports"
    limitations: "Executed pure-Python transcription of bdk_shrincs and FileStateStore in evidence/repro_cross_network_leaf0_reuse.py; Rust bdk-dev workspace was not compiled."
    evidence_path: "findings/FND-158630/evidence/repro_cross_network_leaf0_reuse.py"
finder_confidence: 0.95
prior_art: "Checked shrincs.review via MCP search and duplicate_check for seed_from_xprv, tprv, xprv, and FileStateStore. GRV-007797 (R1 null-result graveyard, reason already-known) noted statically that seed_from_xprv ignores Xpriv.network and relies on caller coin-type paths, but filed no finding and ran no keygen/signing reproduction, deferring to GRV-004423 and FND-000264. GRV-004423 and GRV-014898 are null-result graveyards showing that keying one shared state store by public key alone is the safe design when a key is shared across scripts or networks. FND-002239 covers seed_from_xprv secrecy against an ECDLP-capable adversary holding an ancestor xpub. FND-000160 covers examples/p2mr_signet.rs storing seeds and state counters in one directory. FND-000264 covers FileStateStore using plain-text files on an ordinary filesystem. FND-020904 reports four on-chain leaf-reuse pairs observed on SHRINCSNET. FND-021005 covers unscrubbed stack copies in seed_from_xprv. No prior FND-* finding records the cross-network key-derivation omission in seed_from_xprv or demonstrates end-to-end keygen, dual-store Next(0) initialization, and WOTS+C leaf-0 reuse across signet and mainnet."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "139-160"
    symbol: "seed_from_xprv"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L139-L160"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "163-176"
    symbol: "ShrincsSigner::generate"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L163-L176"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "242-269"
    symbol: "ShrincsSigner::sign_message"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L242-L269"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "251-346"
    symbol: "FileStateStore::open, register, reserve"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L251-L346"
  - pin: "PIN-R4-net-wallet"
    path: "examples/shrincs.rs"
    blob: "a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee"
    lines: "23-40"
    symbol: "main"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/shrincs.rs#L23-L40"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "505-625"
    symbol: "keygen_with_limit, sign_with_limit"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L505-L625"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "COD-net-wallet-psbt"
  - type: "about"
    target: "COD-net-wallet-keys"
  - type: "about"
    target: "COD-net-wallet-state"
  - type: "about"
    target: "COD-net-wallet-signer"
  - type: "cites"
    target: "GRV-007797"
  - type: "cites"
    target: "GRV-004423"
  - type: "cites"
    target: "GRV-014898"
  - type: "cites"
    target: "FND-002239"
  - type: "cites"
    target: "FND-000160"
  - type: "cites"
    target: "FND-000264"
  - type: "cites"
    target: "FND-020904"
follow_ups: []
---

## What the text says

In `shrincsnet/bdk-dev`, `seed_from_xprv` (`src/shrincs/mod.rs`, lines 139–160) derives a 48-byte SHRINCS seed from a BIP 32 `Xpriv` and a caller-supplied derivation path, suggesting `m/360'/0'/0'`. `ShrincsSigner::generate` (`src/shrincs/signer.rs`, lines 163–176) requires a fresh seed never used before and registers the key in a `FileStateStore` (`src/shrincs/state.rs`, lines 251–320) at `KeyState::Next(0)`.

## The issue

This is about the SHRINCSNET wallet library (`shrincsnet/bdk-dev`), not the SHRINCS scheme itself. `seed_from_xprv` hashes only the 32-byte derived child private key and ignores `Xpriv.network`, and its doc suggests `m/360'/0'/0'` without mentioning network coin-type separation. A signet `tprv` and a mainnet `xprv` from one master seed at `m/360'/0'/0'` therefore yield the exact same SHRINCS seed and public key. When each wallet calls `ShrincsSigner::generate` with its own per-network state directory, both stores start at `KeyState::Next(0)` and sign their first transactions with the same WOTS+C leaf 0 on different digests.

## Does it matter

Yes. Each WOTS+C leaf is strictly one-time. Signing a signet transaction and a mainnet transaction with the same leaf 0 exposes two sets of chain values for one keypair, weakening the mainnet key against forgery.

## What would fix it

Domain-separate `seed_from_xprv` by `Xpriv.network` (or encode the network tag in the HMAC input), and document BIP 44 coin-type separation (`0'` for mainnet, `1'` for signet and testnet) in `src/shrincs/mod.rs`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Code-Path Trace (`shrincsnet/bdk-dev` @ `88a2202a87c4cce92db474c5c0c4997ada2d4cab`)

1. **`seed_from_xprv` ignores `Xpriv.network` (`src/shrincs/mod.rs` L139–160):**
   - `seed_from_xprv` calls `let child = xprv.derive_priv(secp, path)?;` (L153).
   - Under BIP 32 (`bitcoin::bip32::Xpriv`), `Xpriv::new_master(Network::Signet, master_seed)` (`tprv...`, `NetworkKind::Test`) and `Xpriv::new_master(Network::Bitcoin, master_seed)` (`xprv...`, `NetworkKind::Main`) have identical 32-byte `private_key` and 32-byte `chain_code`, differing only in `network`. `derive_priv` preserves `network` without mixing it into child keys.
   - Lines 154–159 compute `HMAC-SHA512(key = b"bdk SHRINCS seed", msg = child.private_key.secret_bytes())` and copy the first 48 bytes. Neither `xprv.network` nor the 4-byte BIP 32 version prefix enters the HMAC.
   - Its doc comment (L142–143) recommends a hardened path `"such as m/360'/0'/0'"` with no mention of BIP 44 coin-type separation (`0'` vs `1'`), even though `examples/shrincs.rs` L36 passes `"m/360'/1'/0'"` for a regtest `tprv`.
2. **Deterministic keygen (`crates/shrincs/src/lib.rs` L505–533):**
   - `bdk_shrincs::keygen(seed, structure)` derives `(sk_seed, sk_prf, pk_seed)` by slicing the 48-byte seed into three 16-byte chunks and computes `sl_root` and `sf_root` deterministically from `(sk_seed, pk_seed, structure)`.
   - Identical seeds with the same `Structure` (e.g., `Structure::unbalanced(16)`) produce byte-identical `SecretKey` and 48-byte `PublicKey`.
3. **Independent per-network `FileStateStore` registration (`src/shrincs/signer.rs` L163–176, `src/shrincs/state.rs` L251–346):**
   - `FileStateStore::open(dir)` stores one `<pubkey_hex>.state` file in the caller-chosen directory `dir` (`state.rs` L253–262).
   - `ShrincsSigner::generate(&seed, structure, store)` computes `(secret_key, public_key)` and calls `store.register(&public_key)` (`signer.rs` L172–175).
   - `FileStateStore::register` checks only whether `<pubkey_hex>.state` already exists inside `self.dir`; if absent, it writes `next=0\n` (`KeyState::Next(0)`, `state.rs` L314–320).
   - When the signet wallet and mainnet wallet each pass their own network directory (e.g. `signet_state/` and `mainnet_state/`), both `generate` calls succeed and both write `next=0\n`.
4. **Cross-network WOTS+C leaf-0 reuse (`src/shrincs/signer.rs` L242–269, `crates/shrincs/src/lib.rs` L560–625):**
   - On the first spend in each wallet, `sign_message` calls `store.reserve(&self.public_key, structure)`, which reads `next=0`, writes `next=1\n`, and returns `Some(0)`.
   - `sign_with_limit` maps `state_ctr = Some(0)` via `structure.leaf_position(0)` to the same WOTS+C leaf `(leaf_height = 254, leaf_index = 1)` (for `Structure::unbalanced(16)`), signing two distinct transaction sighash messages under `TAPSCRIPT_CONTEXT = b""`.

### 2. Reproducible End-to-End Evidence (`evidence/repro_cross_network_leaf0_reuse.py`)

Executed with `python3 -I evidence/repro_cross_network_leaf0_reuse.py` (pure Python 3 stdlib transcription of BIP 32 hardened derivation, `seed_from_xprv`, `bdk_shrincs` keygen/sign/verify, and `FileStateStore`):

- **Synthetic BIP 32 test master seed:** `000102030405060708090a0b0c0d0e0f`
  - Signet master `tprv`: `tprv8ZgxMBicQKsPeDgjzdC36fs6bMjGApWDNLR9erAXMs5skhMv36j9MV5ecvfavji5khqjWaWSFhN3YcCUUdiKH6isR4Pwy3U5y5egddBr16m`
  - Mainnet master `xprv`: `xprv9s21ZrQH143K3QTDL4LXw2F7HEK3wJUD2nW2nRk4stbPy6cq3jPPqjiChkVvvNKmPGJxWUtg6LnF5kejMRNNU3TGtRBeJgk33yuGBxrMPHi`
- **Derived 48-byte SHRINCS seed at `m/360'/0'/0'` (identical for both):**
  `5902ecaf5a4bc960346f57681bcb0a6ad3409e0130cc5c4aa273ee0777a13366b48d29d62d7b6e41211bc7524eb841c0`
- **Derived 48-byte SHRINCS public key (`Structure::unbalanced(16)`, identical for both):**
  `b48d29d62d7b6e41211bc7524eb841c0bca727182a09ce4c8d019ee9eccad9653dd16553e4ca31c068915e5aa3e8e3e4`
- **Per-network state files after `ShrincsSigner::generate`:**
  - `signet_state/b48d29d6...e3e4.state` → `next=0`
  - `mainnet_state/b48d29d6...e3e4.state` → `next=0`
- **First stateful signature on each network (both 548 bytes, both verify `True` against the shared public key):**
  - Signet wallet: `ctr=0`, `leaf=(height=254, index=1)`, `tx_msg=98d8f9355425714d76e34ea54bed166d8fbc17f1b2cd997fe64e391de34ad7fc`, `h_msg_sf digest=dd40bd6975786894df8e7feb5c4c1cfa0f0ff51ba6c50c63ca36e6170ae771e3`, `grind_counter=69`, state after sign `next=1`.
  - Mainnet wallet: `ctr=0`, `leaf=(height=254, index=1)`, `tx_msg=abcfca0e7665fc19332b27067dc373db29273be0bbcc7bb32f456c6e77a8676f`, `h_msg_sf digest=2888be5d886d39328a9e59e434a2c5ede2cfb474a34b1013252a082417fd0770`, `grind_counter=126`, state after sign `next=1`.
  - Both signatures consume the exact same WOTS+C leaf `(height=254, index=1)` on two distinct digests, exposing differing chain positions on **31 of 32** WOTS+C hash chains.

### 3. Matched Controls (`research_method: controls`)

| Case | Pinned input | Expected | Observed |
|---|---|---|---|
| **Defect** | One master (`tprv` & `xprv`), both at `m/360'/0'/0'`, separate state dirs | Distinct keys or rejected second registration | Identical 48B seed & 48B pk; both dirs write `next=0`; both sign leaf `(254, 1)` on distinct digests (31/32 chains differ) |
| **Control A (coin-type separation)** | Signet `tprv` at `m/360'/1'/0'` (`examples/shrincs.rs` L36) vs mainnet `xprv` at `m/360'/0'/0'` | Distinct keys, no leaf reuse | Distinct 48B seed (`fd02de50...551d4`) and 48B pk (`f91774be...cc37d`); independent WOTS+C leaves |
| **Control B (shared state dir)** | Both at `m/360'/0'/0'`, one shared `FileStateStore` dir | Second `generate` rejected | Second `register` fails with `FileStateStoreError::AlreadyRegistered` (consistent with `GRV-014898`) |

**Omitted checks:** The Rust `shrincsnet/bdk-dev` crate was not compiled or executed directly; all cryptographic steps were transcribed line-by-line from the pinned Rust source blobs (`PIN-R4-net-wallet`) and verified with `verify_stateful`. No live network or real keys were used.

### 4. Relation to Prior Work

- **`GRV-007797` (R1 null-result graveyard):** Statically observed that `seed_from_xprv` omits `Xpriv.network` and relies on caller coin-type paths, but closed as `already-known` without filing a finding or running an end-to-end keygen/dual-store/leaf-0 signing reproduction. Because no `FND-*` record existed for this cross-network derivation hazard, this finding records it under R4 with executable end-to-end evidence and matched controls.
- **`GRV-004423` & `GRV-014898`:** Established that within a single `FileStateStore`, keying by 48-byte public key alone (without a network or script tag) is the safe design; Control B reproduces that protection and contrasts it with the realistic per-network directory layout.
- **`FND-002239`:** Covers `seed_from_xprv` secrecy against an ECDLP-capable adversary holding an ancestor xpub (orthogonal to cross-network domain separation).
- **`FND-000160`, `FND-000264`, `FND-020904`:** Cover `examples/p2mr_signet.rs` backup co-location, `FileStateStore` plain-text storage, and on-chain SHRINCSNET leaf reuse, respectively.

### 5. Subagent Verification

- `gemini` (`clean-room re-derivation and draft`): Fetched and verified the git blob SHAs of all six pinned `shrincsnet/bdk-dev` files at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, implemented and ran `evidence/repro_cross_network_leaf0_reuse.py`, and drafted this record.
- `gemini` (`independent verification and consistency audit`): Independently checked prior records (`GRV-007797`, `GRV-004423`, `GRV-014898`, `FND-002239`, `FND-000160`, `FND-000264`, `FND-020904`, `FND-021005`), confirmed non-duplication via MCP `duplicate_check`, verified plain-writing word count and schema constraints via MCP `validate_draft`, and confirmed all numeric outputs and matched controls.

### 6. Attribution

> `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/shrincs/mod.rs` L139–160, `src/shrincs/signer.rs` L163–176 and L242–269, `src/shrincs/state.rs` L251–346, `examples/shrincs.rs` L23–40, `crates/shrincs/src/lib.rs` L505–625, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub. Not copied into this repository.
