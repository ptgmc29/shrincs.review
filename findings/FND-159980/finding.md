---
id: "FND-159980"
type: "finding"
title: "bdk_p521 README omits that SecretKey::from_seed derivation is crate-specific beside its example"
summary: "crates/p521/README.md shows SecretKey::from_seed(&[7u8; 32]) as its sole example and immediately states signing gives the same bytes as the node's Python implementation, without carrying over lib.rs L170's caveat that from_seed is crate-specific and differs from p521.py generate_key."
authors: [83616987]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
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
task: "TASK-938433"
lease: "LSE-180623"
finding_type: "docs"
claim: "In shrincsnet/bdk-dev (88a2202a), crates/p521/README.md (L1-31) presents SecretKey::from_seed(&[7u8; 32]) as its sole usage example (L16-24) immediately above a statement that signing gives the same bytes as the node's Python implementation (L26-27), while omitting the lib.rs L170 caveat that from_seed is crate-specific and diverges from bitcoin-dev test/functional/test_framework/crypto/p521.py generate_key (L85-90)."
targets:
  - "COD-net-wallet-p521-keys"
  - "COD-net-wallet-p521-sign"
claimed_severity: "informational"
severity_argument: "Matches the informational definition in policy/severity.yaml ('Clarity, documentation, test coverage or style. No known effect on any property.'). Seed-to-key derivation is local to a signer, non-consensus, and already caveated on the method doc comment in crates/p521/src/lib.rs L170; the crate README also marks bdk_p521 experimental (L29-31)."
assumptions:
  - "Evaluated against shrincsnet/bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet / PIN-R1-net-wallet) and shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node)."
  - "A reader consulting the crate landing documentation (crates/p521/README.md, referenced by crates/p521/Cargo.toml L10) ports the README example to or restores a 32-byte seed with bitcoin-dev's Python helper without first inspecting crates/p521/src/lib.rs L167-170."
evidence: "Read crates/p521/README.md (L1-31, blob 23bb4fcd7e755a7a373ea6f58477f858d16cd5a8), crates/p521/src/lib.rs (L1-271, blob 0e7cdea5cb02f43d247fb92470c5d188d0f1167b), crates/p521/Cargo.toml (L1-21), examples/p2mr_signet.rs (L101, L159-160), and shrincsnet/bitcoin-dev test/functional/test_framework/crypto/p521.py (L85-135, blob 059df675256ef1f5632f3dcf8e0f214987d81d37) and doc/p2mr-pqc.md (L167-182). Verified numerically with a standalone clean-room stdlib Python script on the README's exact inputs (&[7u8; 32], b'message', &[0u8; 32]), confirming mismatched secret keys, public keys, and cross-verification failures under seed derivation, alongside a matched passing control showing byte-identical signing when both sides import the same 66-byte secret scalar (and byte-exact reproduction of vector 0 from crates/p521/tests/vectors.json). No upstream Rust code was compiled or executed."
finder_confidence: 0.99
prior_art: "Checked prior records via MCP (context_pack, topic_synthesis, search, duplicate_check) and repository records on COD-net-wallet-p521-keys and COD-net-wallet-p521-sign. GRV-000439, GRV-000595, GRV-000846, and GRV-004556 record that SecretKey::from_seed differs from p521.py generate_key and rely on lib.rs L170 documenting it as crate-specific; GRV-001461's follow-up LEAD-auto-GRV-001461-2 asks about the code-level domain-tag and zero-scalar difference; FND-016878 reports a distinct README documentation omission (how signing replaces the BIP 340 auxiliary XOR step). None checks whether crates/p521/README.md carries over the crate-specific key-derivation caveat beside its from_seed example."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/p521/README.md"
    blob: "23bb4fcd7e755a7a373ea6f58477f858d16cd5a8"
    lines: "1-31"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/README.md#L1-L31"
  - pin: "PIN-R4-net-wallet"
    path: "crates/p521/src/lib.rs"
    blob: "0e7cdea5cb02f43d247fb92470c5d188d0f1167b"
    lines: "167-180"
    symbol: "SecretKey::from_seed"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs#L167-L180"
  - pin: "PIN-R4-net-wallet"
    path: "crates/p521/Cargo.toml"
    blob: "8b232ea1990c2a2dd298f6c92c1583d352d62d07"
    lines: "1-11"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/Cargo.toml#L1-L11"
  - pin: "PIN-R4-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "159-160"
    symbol: "Stored::p521_key"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L159-L160"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/crypto/p521.py"
    blob: "059df675256ef1f5632f3dcf8e0f214987d81d37"
    lines: "85-90"
    symbol: "generate_key"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/p521.py#L85-L90"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-182"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L182"
links:
  - type: "about"
    target: "COD-net-wallet-p521-keys"
  - type: "about"
    target: "COD-net-wallet-p521-sign"
  - type: "cites"
    target: "GRV-000439"
    note: "Noted that SecretKey::from_seed differs from p521.py generate_key and relied on lib.rs documenting it; did not inspect crates/p521/README.md."
  - type: "cites"
    target: "GRV-001461"
    note: "Follow-up LEAD-auto-GRV-001461-2 asks about code-level seed derivation differences; this finding isolates the omitted caveat in crates/p521/README.md."
  - type: "cites"
    target: "GRV-004556"
    note: "Confirmed bdk-dev defines no BIP32 P-521 derivation and relied on lib.rs documenting from_seed as crate-specific; did not inspect crates/p521/README.md."
  - type: "cites"
    target: "FND-016878"
    note: "Covers omitted BIP 340 auxiliary XOR replacement in crates/p521/README.md; this finding covers the distinct omission of the crate-specific from_seed caveat beside the README example."
---

## What the text says

In `shrincsnet/bdk-dev`, `crates/p521/README.md` (lines 16-24) shows `SecretKey::from_seed(&[7u8; 32])` as its only usage example, and lines 26-27 state that signing gives the same bytes as the node's independent Python implementation. In `crates/p521/src/lib.rs` (lines 167-170), `SecretKey::from_seed` documents its tagged-hash formula and states that the derivation is specific to this crate.

## The issue

This finding is about the SHRINCSNET wallet (`bdk-dev`), not the SHRINCS scheme itself. Nowhere in `crates/p521/README.md` (lines 1-31) does it state that `SecretKey::from_seed` is specific to `bdk_p521`, or that the node's Python implementation (`test/functional/test_framework/crypto/p521.py`, `generate_key`, lines 85-90) derives a different key from the same seed.

## Does it matter

A reader porting the README example or restoring a saved seed with the node's Python helper may assume the adjacent "same bytes" statement covers key derivation and obtain a different key and signature. Consensus and verification are unaffected; this is a documentation clarity issue.

## What would fix it

Note beside the README example or comparison sentence that `SecretKey::from_seed` is specific to `bdk_p521`, differs from the node's Python `generate_key`, and that byte-for-byte signing agreement holds when both sides use the same 66-byte secret scalar (`SecretKey::from_slice`).

## Words I introduce

None.

---

## Detailed Analysis

### 1. Side-by-side comparison of documentation and implementations

`crates/p521/Cargo.toml` line 10 sets `readme = "README.md"`, making `crates/p521/README.md` (31 lines, blob `23bb4fcd7e755a7a373ea6f58477f858d16cd5a8`) the landing documentation for `bdk_p521`. Reading `crates/p521/README.md` in full (lines 1-31) against `crates/p521/src/lib.rs` (lines 1-271, blob `0e7cdea5cb02f43d247fb92470c5d188d0f1167b`) and `shrincsnet/bitcoin-dev` (`d8b78453361927175ce9c3c4465bd9294659f26a`):

| Location | What it says or does | Caveat that seed derivation is crate-specific? |
|---|---|---|
| `crates/p521/README.md` L1-14 | Introduces P-521 Schnorr and lists four changes from BIP 340 (x-only public key, SHA-512 tagged hash, challenge, 132-byte signature). | No |
| `crates/p521/README.md` L16-24 | Sole usage example: calls `SecretKey::from_seed(&[7u8; 32])`, extracts `public_key()`, signs `b"message"` with `&[0u8; 32]`, and asserts `public_key.verify(...)`. | No |
| `crates/p521/README.md` L26-27 | States that verification is checked against the node's 64 vectors generated by its Python implementation, and that "signing gives the same bytes as that implementation." | No |
| `crates/p521/README.md` L29-31 | Marks the crate experimental, notes `p521` arithmetic and non-zeroized keys. | No |
| `crates/p521/src/lib.rs` L1-20 | Crate-level doc overview (`//!`): repeats the four BIP 340 changes and experimental notice; does not mention `from_seed`. | No |
| `crates/p521/src/lib.rs` L167-180 | `SecretKey::from_seed`: derives `int(hash_"P521Schnorr/keygen"(0x00 \|\| seed) \|\| hash_"P521Schnorr/keygen"(0x01 \|\| seed)) mod n`, asserts non-zero, and states at L170: "This derivation is specific to this crate." | Yes (L170) |
| `test/functional/test_framework/crypto/p521.py` L85-90 | `generate_key(seed)`: derives `int(SHA512(0x00 \|\| seed) \|\| SHA512(0x01 \|\| seed)) % (ORDER - 1) + 1` (untagged SHA-512, mapped into `1..ORDER-1`). | N/A (test-only helper) |
| `doc/p2mr-pqc.md` L167-182 | Specifies P-521 Schnorr verification and notes signing is outside consensus; specifies no seed-to-key derivation. | N/A |

Two concrete aspects amplify the documentation gap:

1. **Immediate juxtaposition in the README:** Lines 16-24 introduce `SecretKey::from_seed(&[7u8; 32])` as the only constructor shown in the README (`SecretKey::from_slice` is not shown), and lines 26-27 immediately follow with the statement that signing gives the same bytes as the node's Python implementation. Without the L170 caveat, a reader has no indication in the README that only `sign` (starting from an identical 66-byte secret scalar) matches the node's Python implementation byte-for-byte, whereas `from_seed` does not match `p521.py`'s `generate_key`.
2. **Wallet example persists seeds for `from_seed`:** In `examples/p2mr_signet.rs` (lines 101, 159-160), the example signet wallet stores `p521_seed: [u8; 32]` and reconstructs the key via `p521::SecretKey::from_seed(&self.p521_seed)`. Any developer or operator inspecting the README to port or recover such a 32-byte seed with the node's Python test helper would silently derive a different P-521 keypair.

### 2. Clean-room numerical verification and matched control

Using a standalone Python 3 standard-library script implementing both formulas directly from the pinned source lines (`bdk_p521::SecretKey::from_seed` from `crates/p521/src/lib.rs` L171-180 and `generate_key` from `test/functional/test_framework/crypto/p521.py` L85-90) and P-521 Schnorr signing/verification:

- **Pinned input (README example, L19-23):** `seed = 0x07 * 32` (`&[7u8; 32]`), `message = b"message"`, `aux = 0x00 * 32` (`&[0u8; 32]`).
- **Observation (seed-derived keys diverge):**
  - `bdk_p521::SecretKey::from_seed` scalar:
    `00d012fef06eba48cb3e691283c6f44b2023c721214267441ddba63df71970784e6cb9152996b62b151d4b81ac36e706e4765bddc151a1f4289e7c6930ae0b916347`
  - `bdk_p521` x-only public key:
    `00b71dfaa012adce7663310bf404562f3b5b2fa5d7c29fd5f2f3d2bf1d07f8291bbc13d4c923ff9dc986e56dcc517edc34c0e12e3261f843cd163f7ab6b0dbfec875`
  - `p521.py` `generate_key` scalar:
    `00be7887604689079c12073ce46ffa8fa601f354458a361761959a2f81ea115cac09b2a608fb087a1e4db5c116d2d16bcc84e2fe7ba454a1138dcc375a2e57d61e0c`
  - `p521.py` x-only public key:
    `000959bc3c06798bca41d2717f84a43cefe07113d194eb37977248273833fef732dd8b1a2a172d137f45176bb43931837a1785aeb473a5bd3999516c92bc0f62c6c7`
  - Resulting signatures differ (`01b14c448f5302a4241c635c1d53d774...2ac41d943b74f63fe371fde36df05942` vs `00a063046c23cd93c1f30f91fc54cc90...687b8177a88d3e33f2ee39fe9523bd34`). Each verifies under its own public key (`True`) and fails verification under the other's public key (`False`).
- **Matched passing control (shared scalar):**
  - Importing the same 66-byte secret scalar (both `d_bdk` above and `d = 1` as used in `crates/p521/tests/vectors.rs` L38-53) into both signing procedures produces byte-for-byte identical public keys and 132-byte signatures, and reproduces row 0 of `crates/p521/tests/vectors.json` (`blob b7e2538f`) byte-for-byte (`pk0 match: True`, `sig0 match: True`, `verify0: True`).
- **Omitted checks:** No upstream Rust code from `shrincsnet/bdk-dev` was compiled or executed (per protocol F2); all checks were performed via source inspection at pinned commit `88a2202a` and clean-room Python execution.

### 3. Prior-work differentiation

- `GRV-000439`, `GRV-000595`, `GRV-000846`, and `GRV-004556` all established that `SecretKey::from_seed` differs from `p521.py` `generate_key` and treated that divergence as benign specifically because `crates/p521/src/lib.rs` L170 documents the derivation as crate-specific. None inspected `crates/p521/README.md`.
- `GRV-001461` (`LEAD-auto-GRV-001461-2`) asked about code-level domain-tag and zero-scalar differences between `from_seed` and `generate_key`, not the README documentation omission.
- `FND-016878` (accepted, `docs`, `informational`) audited `crates/p521/README.md` L3-14 and `lib.rs` L1-15 for omitting how `sign` replaces BIP 340's auxiliary XOR step. This finding isolates a distinct documentation omission in `crates/p521/README.md` L16-27 regarding key derivation (`SecretKey::from_seed`).

### 4. Subagent Verification

- `gemini (clean-room re-derivation and draft)`: Independently fetched and read `crates/p521/README.md` (L1-31), `crates/p521/src/lib.rs` (L1-271), `crates/p521/Cargo.toml`, `examples/p2mr_signet.rs`, `test/functional/test_framework/crypto/p521.py`, and `doc/p2mr-pqc.md` at the pinned commits, audited prior records (`GRV-000439`, `GRV-000595`, `GRV-000846`, `GRV-001461`, `GRV-004556`, `FND-016878`), and ran the clean-room Python verification + vector-0 control script.
- `gemini (independent verification and consistency audit)`: All cited blob hashes, line numbers, numerical outputs, plain-writing bounds, and prior-work distinctions were independently checked against the pinned sources and live MCP validation before operator review.

### 5. Attribution

- `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `crates/p521/README.md` lines 1-31, `crates/p521/src/lib.rs` lines 1-271, `crates/p521/Cargo.toml` lines 1-21, `examples/p2mr_signet.rs` lines 101 and 159-160, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub (`Cargo.toml` states `MIT OR Apache-2.0`). Not copied into this repository.
- `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023).
