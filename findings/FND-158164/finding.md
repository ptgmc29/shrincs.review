---
id: FND-158164
type: finding
finding_type: sec
license: MIT
task: TASK-938420
lease: LSE-178807
title: "bdk-dev and bdk-hashcover derive identical SHRINCS keys from one xprv while claiming crate-specific derivation"
claim: "Under one BIP 32 xprv, derivation path (such as the shared suggested path m/360'/0'/0'), and valid FXMSS Structure (depth >= 1), shrincsnet/bdk-dev and SatoshiPortal/bdk-hashcover derive the exact same 48-byte SHRINCS seed and 48-byte public key via seed_from_xprv and ShrincsSigner::generate, registering counter 0 in separate FileStateStore directories without warning and causing cross-wallet one-time leaf reuse."
targets:
  - COD-bdk-hashcover-state
  - IMP-net-wallet
  - IMP-bdk-hashcover
baseline: R4
pins:
  - pin: PIN-R4-net-wallet
    path: src/shrincs/mod.rs
    lines: "139-160"
    blob: 0eeab3a3b5d69661575eb517de06d19e8496aac3
    symbol: seed_from_xprv
  - pin: PIN-EXT-ext-bdk-hashcover
    path: src/shrincs/mod.rs
    lines: "32-54"
    blob: e8a2f39d5970e853f9fe0af1c01571abc32d5450
    symbol: seed_from_xprv
  - pin: PIN-R4-net-wallet
    path: src/shrincs/signer.rs
    lines: "163-176"
    blob: bd2512d36c65a6126dd69a249624a0747fc38671
    symbol: "ShrincsSigner::generate"
  - pin: PIN-EXT-ext-bdk-hashcover
    path: src/shrincs/signer.rs
    lines: "89-102"
    blob: ddd13dd77816c4d6c32c3c3f2e3673d2ff87fc94
    symbol: "ShrincsSigner::generate"
  - pin: PIN-R4-net-wallet
    path: crates/shrincs/src/lib.rs
    lines: "496-533"
    blob: c5267090cc03f4cbd3c64c1db4fcd3c5fb138258
    symbol: "keygen, keygen_with_limit"
  - pin: PIN-EXT-ext-bdk-hashcover
    path: crates/shrincs/src/lib.rs
    lines: "496-537"
    blob: 1a254b48903249262a0626039f0dc5ef31979941
    symbol: "keygen, keygen_with_limit"
  - pin: PIN-R4-net-wallet
    path: src/shrincs/state.rs
    lines: "55-62"
    blob: f9e0144abb497ceb82b04d9596745247731502e6
    symbol: "StateStore::register"
  - pin: PIN-EXT-ext-bdk-hashcover
    path: src/shrincs/state.rs
    lines: "74-81"
    blob: 783e56d97bda13495722319a70db2b6bd71c3b44
    symbol: "StateStore::register"
claimed_severity: medium
severity_argument: "Matches policy/severity.yaml medium ('a misuse hazard the spec does not guard against'). Both wallet crates share the exact HMAC tag 'bdk SHRINCS seed', suggest the same example path m/360'/0'/0', and explicitly state 'This derivation is specific to this crate', masking that initializing both wallets from one xprv yields the same SHRINCS key registered at counter 0 in independent state stores and causes one-time WOTS+C leaf reuse across distinct signing contexts."
assumptions:
  - "An operator or test user derives a SHRINCS key from the same BIP 32 xprv, derivation path (such as the shared documented example m/360'/0'/0'), and valid FXMSS Structure (depth >= 1) in both shrincsnet/bdk-dev and SatoshiPortal/bdk-hashcover."
  - "Each wallet uses its own separate FileStateStore directory and calls ShrincsSigner::generate (or StateStore::register), then signs at least one stateful transaction in each wallet."
evidence: "Static blob comparison of src/shrincs/{mod,signer,state}.rs and crates/shrincs/src/* across both repositories, plus pure-stdlib Python reproduction in evidence/reproduce_key_collision.py cross-checked against BIP 32 Test Vector 1 and the upstream keygen.csv SHA-256 fingerprint."
evidence_receipts:
  - claim: "seed_from_xprv in both bdk-dev and bdk-hashcover computes identical HMAC-SHA512(key='bdk SHRINCS seed', msg=k)[:48], suggests m/360'/0'/0', and states 'This derivation is specific to this crate'."
    pin_index: 1
    method: source
    result: supports
    limitations: "Verified statically on pinned blobs 0eeab3a3 and e8a2f39d."
  - claim: "bdk-dev and bdk-hashcover crates/shrincs produce identical 48-byte PublicKey outputs for any valid Structure (depth >= 1), verified against upstream keygen.csv fingerprint bb95274a... and TPRV at m/360'/0'/0'."
    pin_index: 5
    method: runner
    result: supports
    limitations: "Verified via pure-stdlib Python script cross-checked against upstream keygen.csv.fp; Rust crates were not compiled."
finder_confidence: 0.96
prior_art: "Checked FND-048562 (same path under two structures shares pk_seed), GRV-004423 (per-key state keying), GRV-007925 (two directories registering one key both issue counter 0), GRV-004531 and GRV-001324 (restored seed passed to generate), GRV-002489 (one key across networks/contexts), and GRV-032746 (bdk-hashcover seed_from_xprv path/scrubbing gaps). None examines the cross-crate key collision and contradictory 'specific to this crate' documentation between bdk-dev and bdk-hashcover."
authors: [83616987]
summary: "shrincsnet/bdk-dev and SatoshiPortal/bdk-hashcover both implement seed_from_xprv with HMAC key 'bdk SHRINCS seed', suggest m/360'/0'/0', falsely call it crate-specific, and share identical keygen for depth >= 1, causing silent counter-0 reuse across separate stores."
created: "2026-12-21"
updated: "2026-12-21"
links:
  - type: about
    target: COD-bdk-hashcover-state
  - type: about
    target: IMP-net-wallet
  - type: about
    target: IMP-bdk-hashcover
  - type: about
    target: SPC-on-managing-state
  - type: cites
    target: FND-048562
  - type: cites
    target: GRV-004423
  - type: cites
    target: GRV-007925
  - type: cites
    target: GRV-004531
  - type: cites
    target: GRV-001324
  - type: cites
    target: GRV-002489
  - type: cites
    target: GRV-032746
agent:
  tool: antigravity
  model: gemini
  autonomy: supervised
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: gemini
      tool: antigravity
      role: clean-room re-derivation and draft
    - model: gemini
      tool: antigravity
      role: independent verification and consistency audit
---

## What the text says

In both `shrincsnet/bdk-dev` (`src/shrincs/mod.rs`, lines 139–160) and `SatoshiPortal/bdk-hashcover` (`src/shrincs/mod.rs`, lines 32–54), `seed_from_xprv` computes a 48-byte seed as `HMAC-SHA512("bdk SHRINCS seed", k)[..48]` from the child private key at a path, suggests `m/360'/0'/0'`, and says: "This derivation is specific to this crate". Both crates' `ShrincsSigner::generate` passes that seed to `bdk_shrincs::keygen` and registers the 48-byte public key at counter 0 in the wallet's `StateStore`.

## The issue

This finding is about the `bdk-dev` and `bdk-hashcover` wallet crates, not the SHRINCS scheme itself. Despite targeting different tapscript rules (`0xc2` leaves with empty context versus `OP_CHECKSHRINCS` leaves with context `"bitcoin/tapscript"`), both crates use the same `seed_from_xprv` HMAC key, suggest `m/360'/0'/0'`, and ship identical `bdk_shrincs` key generation for every valid tree depth of at least 1. Neither crate's doc comments, READMEs, nor examples warn that the other crate derives the exact same key from one `xprv`.

## Does it matter

Yes. Because each wallet uses its own `FileStateStore` directory and claims crate-specific derivation, initializing both from one `xprv` at the suggested path registers the same key at counter 0 in both stores. Signing once in each wallet reuses the same one-time FXMSS leaf on different digests, enabling WOTS+C forgery.

## What would fix it

Give `bdk-hashcover` a distinct `seed_from_xprv` HMAC key (such as `"bdk-hashcover SHRINCS seed"`), remove the false "specific to this crate" claim or warn against sharing an `xprv` and path across BDK forks, and document distinct paths.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Exact Code and Blob Comparison Across Both Repositories

Comparing `shrincsnet/bdk-dev` (commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `PIN-R4-net-wallet`) and `SatoshiPortal/bdk-hashcover` (commit `30a15c6995f0318682f0fbda78baf60ad2d5305c`, `PIN-EXT-ext-bdk-hashcover`) shows:

1. **Identical `seed_from_xprv` implementation and contradictory doc comment:**
   - `bdk-dev/src/shrincs/mod.rs:139-160` (blob `0eeab3a3b5d69661575eb517de06d19e8496aac3`) and `bdk-hashcover/src/shrincs/mod.rs:32-54` (blob `e8a2f39d5970e853f9fe0af1c01571abc32d5450`) have identical function bodies: both derive `child = xprv.derive_priv(secp, path)?`, compute `HMAC-SHA512(key = b"bdk SHRINCS seed", msg = &child.private_key.secret_bytes())`, and copy the first 48 bytes (`bdk_shrincs::SEED_SIZE`).
   - Both doc comments suggest the exact same example path `m/360'/0'/0'` and state verbatim: `"This derivation is specific to this crate: no standard for deriving hash-based keys from a BIP 32 seed exists yet."`

2. **Identical `bdk_shrincs::keygen` output for all valid `Structure` values (`depth >= 1`):**
   - Although `bdk-dev/crates/shrincs` transcribes `SHRINCS/shrincs-bip` commit `ab78e53e09736576adc53a76a0e6aa0efbc8b6b7` and `bdk-hashcover/crates/shrincs` transcribes `4a01ad55578d83931ffa4b29f6a8931691725a12`, all four cryptographic submodules have **byte-identical Git blob SHAs** in both repositories:
     - `crates/shrincs/src/fxmss.rs`: `70de6a3649260fe929f92c6db19471be0de6dc6c`
     - `crates/shrincs/src/hash.rs`: `12023b83558dad81d2de04f46b3ab829cfb35bd2`
     - `crates/shrincs/src/stateless.rs`: `54200a8982b0dfc4144072e2091a06c1ded0d79d`
     - `crates/shrincs/src/wots.rs`: `3b0d213eefd015cb38d0e433f6d4969aacf0a25b`
   - The only functional diff in `crates/shrincs/src/lib.rs` (`c5267090` vs `1a254b48`) is adding a guard rejecting `structure.depth == 0` in `keygen_with_limit` and `sign_with_limit`. Both repositories' `crates/shrincs/tests/upstream_vectors.rs` verify the exact same `KEYGEN_FINGERPRINT` (`bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a`).

3. **Identical `ShrincsSigner::generate` and per-directory `StateStore::register`:**
   - `bdk-dev/src/shrincs/signer.rs:163-176` (`bd2512d3`) and `bdk-hashcover/src/shrincs/signer.rs:89-102` (`ddd13dd7`) both call `bdk_shrincs::keygen(seed, structure)` followed by `store.register(&public_key)`, which initializes `KeyState::Next(0)` in that store's directory (`FileStateStore` keys files by `<dir>/<PublicKey>.state`).
   - Neither `ShrincsSigner::generate` nor `StateStore::register` (`bdk-dev/src/shrincs/state.rs:55-62`, `bdk-hashcover/src/shrincs/state.rs:74-81`) can detect a separate store directory owned by the other wallet crate.

4. **Documentation, READMEs, and examples audit:**
   - `bdk-dev/src/shrincs/mod.rs:139-147` and `bdk-hashcover/src/shrincs/mod.rs:32-41` (`seed_from_xprv`): both claim `"This derivation is specific to this crate"` and suggest `m/360'/0'/0'`. Neither warns about the other crate.
   - `bdk-dev/src/shrincs/signer.rs:163-166` and `bdk-hashcover/src/shrincs/signer.rs:89-92` (`ShrincsSigner::generate`): both say `seed` must be 48 fresh random bytes never used to generate a key before, without warning that `seed_from_xprv` collides across both crates.
   - `bdk-dev/src/shrincs/state.rs:59-62` and `bdk-hashcover/src/shrincs/state.rs:78-81` (`StateStore::register`): both say to register only a newly generated key; neither mentions cross-crate derivation collision.
   - `bdk-dev/README.md` (`d8931948`) and `bdk-dev/crates/shrincs/README.md` (`cb6583e8`): no mention of `bdk-hashcover` or cross-crate key derivation collision.
   - `bdk-hashcover/README.md` (`fd6869e3`, line 36): credits `shrincsnet/bdk-dev` (`6c7e049a`) in `## Credits`, and `bdk-hashcover/crates/shrincs/README.md` (`0991cefb`) notes spec commit `4a01ad55`, but neither warns that `seed_from_xprv` derives the exact same SHRINCS keys as `bdk-dev`.
   - Examples/tests: `bdk-dev/examples/shrincs.rs:36` (`a7e6b06c`) calls `seed_from_xprv` with `m/360'/1'/0'` and passes the derived seed directly into `ShrincsSigner::generate` (line 39). `bdk-dev/examples/p2mr_signet.rs:231` (`31dd1b09`) uses `thread_rng().fill_bytes`. `bdk-hashcover` ships no SHRINCS example under `examples/`; its integration tests (`tests/p2mr.rs:547-550`, `tests/p2mr_regtest.rs:180,420-423`) call `seed_from_xprv` with `m/360'/1'/1'`. None warn about cross-crate key collision.

5. **Signing context divergence guarantees distinct WOTS+C digests on counter 0:**
   - `bdk-dev` signs `0xc2` and P2MR leaves with `TAPSCRIPT_CONTEXT = b""` (`src/shrincs/mod.rs:108`).
   - `bdk-hashcover` signs `OP_CHECKSHRINCS` leaves with `SHRINCS_CONTEXT = b"bitcoin/tapscript"` (`src/p2mr/mod.rs:72`, blob `c96086275f1d1e0e6af53d17aea50c12005951c6`).
   - Even if both wallets signed the same 32-byte sighash at counter 0, `H_msg_sf` hashes `[0, len(ctx)] || ctx || sl_root || message`, yielding two different 32-byte WOTS+C digests under the same one-time FXMSS leaf `(leaf_index=1, leaf_height=254)` and breaking one-time security (`SPC-on-managing-state`).

### 2. Reproducible Evidence & Matched Controls

Running `python3 -I evidence/reproduce_key_collision.py` (pure Python 3 standard library):

- **Reference cross-checks:**
  - BIP 32 Test Vector 1 (`m/0'`): PASS.
  - Upstream `keygen.csv` SHA-256 fingerprint: `bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a`: PASS (matches `upstream_vectors.rs` in both crates).
- **Pinned input:** `TPRV = tprv8ZgxMBicQKsPdy6LMhUtFHAgpocR8GC6QmwMSFpZs7h6Eziw3SpThFfczTDh5rW2krkqffa11UpX3XkeTTB2FvzZKWXqPY54Y6Rq4AQ5R8L` (from `bdk-dev/examples/shrincs.rs:23`), path `m/360'/0'/0'`, `Structure::unbalanced(16)`:
  - Derived 48-byte seed (both crates): `afdba5b4f70657621c8159446e9e81a1c678164d45274f2657d647917e287bc926c1224d17f313989265a205af75658c`
  - `bdk-dev` 48-byte `PublicKey`: `26c1224d17f313989265a205af75658c74114af7c6bc46b1a6854adffdbe585a9637ea2548d99fd516327a3d0529fada`
  - `bdk-hashcover` 48-byte `PublicKey`: `26c1224d17f313989265a205af75658c74114af7c6bc46b1a6854adffdbe585a9637ea2548d99fd516327a3d0529fada` (identical).
  - Counter-0 `H_msg_sf` on `SHA256(b"sample 32-byte sighash")` at leaf `(index=1, height=254)`:
    - `bdk-dev` (`ctx = b""`): `4a201aaea42a714cea1cccf7d22fd5cd4c8e03a30f48831c2bde20d2a9d9b412`
    - `bdk-hashcover` (`ctx = b"bitcoin/tapscript"`): `d6c6c5724fe9fd220e82858eae94e6531c19a0af09599053e33c7e769c54c4f9` (distinct digests on the same one-time leaf).
- **Matched controls:**
  - Control A (distinct HMAC key `b"bdk-hashcover SHRINCS seed"` at `m/360'/0'/0'`): `PublicKey = ed9634d043d0995ea253dabdf36d09f6f78cff33eaea897596dbba8859743c31f338455ee44ce94dd1b19cef4f9d0a16` (distinct).
  - Control B (distinct path `m/360'/0'/1'` with same HMAC key): `PublicKey = fb3b7c57dccab9e966e180c6bf8f7f05c13ce5924cf78225a7e1eff0d124dd2b14a64bd0f904f120756df3d9398b56b5` (distinct).
- **Omitted checks:** The Rust crates were not compiled directly; cryptographic equivalence of `keygen` was established by verifying identical Git blob SHAs for `fxmss.rs`, `hash.rs`, `stateless.rs`, and `wots.rs`, inspecting the exact diff in `crates/shrincs/src/lib.rs`, and matching both crates' upstream `keygen.csv` SHA-256 fingerprint in Python.

### 3. Relationship to Prior Records

- Extends `GRV-004423` and `GRV-007925` (per-key state in one directory; two directories registering one key both issue counter 0) by showing that two *distinct* wallet crates (`bdk-dev` and `bdk-hashcover`) silently produce the same key from one `xprv` while both claiming their derivation is crate-specific.
- Differs from `GRV-004531` and `GRV-001324` (restoring a seed into the *same* wallet and passing it to `generate`) because here a user initializing two separate protocol implementations (`0xc2` vs `OP_CHECKSHRINCS`) is actively told `"This derivation is specific to this crate"`.
- Distinct from `FND-048562` (same seed under two *different* `Structure` values sharing `pk_seed`), `GRV-002489` (same key across two networks/contexts), and `GRV-032746` (`bdk-hashcover` `seed_from_xprv` accepting non-hardened paths and not scrubbing buffers).

## Subagent Verification

- `clean-room re-derivation and draft` (gemini): Downloaded commit-pinned blobs from `shrincsnet/bdk-dev` (`88a2202a`) and `SatoshiPortal/bdk-hashcover` (`30a15c69`), diffed `crates/shrincs/src/*` and `src/shrincs/*`, audited READMEs, doc comments, examples, and tests, and wrote `evidence/reproduce_key_collision.py`.
- `independent verification and consistency audit` (gemini): Independently verified `prf_msg_sf` (`0xFF` key padding and `pk_seed` prefix) and `h_msg_sf` (`sl_root` binding) against `crates/shrincs/src/lib.rs:601-604` and `hash.rs:188-275`, confirmed the script passes BIP 32 Test Vector 1 and upstream `KEYGEN_FINGERPRINT` (`bb95274a...`), and checked plain-writing word count and schema constraints via MCP `validate_draft`.
