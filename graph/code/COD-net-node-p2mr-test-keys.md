---
id: "COD-net-node-p2mr-test-keys"
type: "code-location"
title: "ShrincsKey wrapper, secp256k1 helpers and P2MR public-key encoders (p2mr.py)"
summary: "Wraps deterministic SHRINCS key generation and stateful/stateless signing in ShrincsKey, provides deterministic secp256k1 BIP-340 key/signing helpers, and encodes PQC (0x01, 0x03, 0x07) and ECC (98-byte) P2MR script public keys."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - tool: "claude"
      model: "claude-opus-5-5"
      role: "hostile object-review gate"
    - tool: "codex"
      model: "gpt-6.3-astra"
      role: "hostile object-review gate"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/p2mr.py"
    blob: "c60c44d37441c2a1f128e05fe415a28bc49f39b3"
    lines: "77-131"
    symbol: "ShrincsKey, generate_secp256k1_key, sign_secp256k1, pqc_shrincs_pubkey, pqc_hybrid_pubkey, pqc_hybrid_secp256k1_pubkey, ecc_hybrid_secp256k1_pubkey"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/p2mr.py#L77-L131"
links:
  - type: "part-of"
    target: "IMP-net-node"
---

# `ShrincsKey` wrapper, secp256k1 helpers and P2MR public-key encoders (`p2mr.py`)

Lines 77-131 of `test/functional/test_framework/p2mr.py` define the in-memory SHRINCS key wrapper, deterministic secp256k1 test key/signing helpers, and public-key byte-layout encoders for P2MR leaf scripts.

## Key generation and primitive signing wrappers (L77-107)

- **`ShrincsKey` (L77-95):**
  - `__init__(self, seed, *, balanced=False, depth=8)` (L80-85) encodes `self.structure = bytes([int(balanced), depth])`, derives `(self.seckey, self.pubkey)` via `shrincs.shrincs_keygen(hashlib.sha384(seed).digest(), self.structure)`, and initializes `self.counter = 0`.
  - `sign(self, msg, *, stateless=False)` (L87-95) passes `counter = None` when `stateless=True`, or otherwise consumes and increments `self.counter`, then calls `shrincs.shrincs_sign(msg, b"", self.seckey, counter, None)` with an empty context and `None` as the fifth argument.
- **`generate_secp256k1_key(seed)` (L98-102):** Derives a deterministic scalar `d = int.from_bytes(SHA256(b"P2MR test secp256k1 key" + seed), "big") % (SECP256K1_ORDER - 1) + 1`, encodes it as 32 big-endian bytes, and returns `(seckey, secp256k1_xonly_pubkey(seckey)[0])`.
- **`sign_secp256k1(seckey, msg, aux=None)` (L105-107):** Thin wrapper over `test_framework.key.sign_schnorr` producing a 64-byte BIP-340 signature.

## Script public-key encoders (L110-131)

- **`pqc_shrincs_pubkey(shrincs_key)` (L110-112):** Prepends `KEY_TYPE_SHRINCS` (`0x01`) to `shrincs_key.pubkey`.
- **`pqc_hybrid_pubkey(shrincs_key, p521_pubkey)` (L115-117):** Encodes `0x03 || shrincs_key.pubkey || p521_pubkey` using `KEY_TYPE_HYBRID`.
- **`pqc_hybrid_secp256k1_pubkey(shrincs_key, p521_pubkey, secp256k1_pubkey)` (L120-124):** Asserts `len(p521_pubkey) == p521.PUBKEY_SIZE` (66) and `len(secp256k1_pubkey) == 32`, then encodes `0x07 || shrincs_key.pubkey || p521_pubkey || secp256k1_pubkey` (147 bytes, strongest key first).
- **`ecc_hybrid_secp256k1_pubkey(p521_pubkey, secp256k1_pubkey)` (L127-131):** Asserts 66-byte P-521 and 32-byte secp256k1 lengths and concatenates `p521_pubkey || secp256k1_pubkey` (98 bytes, without a leading type byte).

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `test/functional/test_framework/p2mr.py`. It verified the L77-131 range, key layouts, and omission of a `p521` call dependency, and flagged naming the fifth `None` argument to `shrincs.shrincs_sign` (L93) as "auxiliary randomness" without pinning `crypto/shrincs.py`. Verified and changed to "the fifth argument".
- **`gpt-6.3-astra`** received the same draft and source and returned `OK` across all seven symbols, byte sizes, and link rules.
