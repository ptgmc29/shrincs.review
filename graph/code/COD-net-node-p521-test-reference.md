---
id: "COD-net-node-p521-test-reference"
type: "code-location"
title: "Python P-521 Schnorr test reference (test_framework/crypto/p521.py)"
summary: "Implements test-only NIST P-521 affine arithmetic, even-Y lift_x, deterministic key derivation, and BIP-340-style P-521 Schnorr signing and verification using SHA-512 tagged hashes for the node's Python test framework."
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
    path: "test/functional/test_framework/crypto/p521.py"
    blob: "059df675256ef1f5632f3dcf8e0f214987d81d37"
    lines: "32-135"
    symbol: "tagged_hash, point_add, point_mul, lift_x, compute_xonly_pubkey, generate_key, verify_schnorr, sign_schnorr"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/p521.py#L32-L135"
links:
  - type: "part-of"
    target: "IMP-net-node"
---

# Python P-521 Schnorr test reference (`test_framework/crypto/p521.py`)

`test/functional/test_framework/crypto/p521.py` provides the test-only Python implementation of BIP-340-style Schnorr signatures over NIST P-521 (`secp521r1`), used by the P2MR functional test helpers and contrib scripts. Module-level constants at L15-30 define the SEC 2 curve parameters (`P = 2**521 - 1`, `B`, `GX`, `GY`, `ORDER`), byte sizes (`ELEMENT_SIZE = 66`, `PUBKEY_SIZE = 66`, `SIGNATURE_SIZE = 132`), `INFINITY = None`, and `G = (GX, GY)`.

## Hashing and curve arithmetic (L32-72)

- **`tagged_hash(tag, data)` (L32-35):** Computes `SHA512(SHA512(tag) || SHA512(tag) || data)` using UTF-8-encoded `tag`.
- **`point_add(a, b)` (L38-51):** Adds two affine P-521 points modulo `P`, returning `INFINITY` when `a[0] == b[0]` and `(a[1] + b[1]) % P == 0`, using `a = -3` in the doubling slope `(3 * x^2 - 3) * (2 * y)^(-1) mod P`.
- **`point_mul(k, a)` (L54-61):** Performs MSB-first double-and-add scalar multiplication over `k.bit_length()`.
- **`lift_x(x)` (L64-72):** Rejects `x >= P`, evaluates `c = (x**3 - 3 * x + B) % P`, computes `y = pow(c, (P + 1) // 4, P)` (since `P == 3 mod 4`), checks `y * y % P == c`, and returns `(x, y)` with even `y` (or `P - y` when `y` is odd).

## Key derivation, verification and signing (L75-135)

- **`compute_xonly_pubkey(seckey)` (L75-82):** Checks `len(seckey) == 66` and `0 < d < ORDER`, multiplies `d * G`, and returns `(x_bytes_66, is_y_odd)`.
- **`generate_key(seed)` (L85-90):** Hashes `b"\x00" + seed` and `b"\x01" + seed` with SHA-512, concatenates the 128-byte result, reduces modulo `ORDER - 1` and adds `1`, and returns `(seckey, xonly_pubkey)`.
- **`verify_schnorr(pubkey, sig, msg)` (L93-109):** Checks 66-byte `pubkey` and 132-byte `sig`, lifts `pubkey` into `point`, validates `r < P` and `s < ORDER`, computes the 512-bit challenge `e = int.from_bytes(tagged_hash("P521Schnorr/challenge", r_bytes + pubkey + msg), "big")` without modular reduction, computes `R = s*G + (ORDER - e)*point`, and accepts iff `R` is finite, has even `Y`, and has `R[0] == r`.
- **`sign_schnorr(seckey, msg, aux=bytes(32), flip_p=False, flip_r=False)` (L112-135):** Negates `d` when `(point[1] % 2 == 1) != flip_p`, derives `t = tagged_hash("P521Schnorr/aux", d_bytes + aux)`, concatenates two 512-bit `tagged_hash("P521Schnorr/nonce", bytes([i]) + t + pubkey + msg)` outputs into a 1024-bit integer reduced mod `ORDER`, asserts `k != 0`, negates `k` when `(R[1] % 2 == 1) != flip_r`, computes `e` with `"P521Schnorr/challenge"`, and returns `r || ((k + e * d) % ORDER)` as 132 bytes.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `test/functional/test_framework/crypto/p521.py`. It verified the L32-135 pin, curve formulas, and link set, and flagged reusing `P` (the field prime at L16) instead of `point` in the `verify_schnorr` equation at L106. Verified and accepted.
- **`gpt-6.3-astra`** received the same draft and source. It independently flagged `P` vs `point` at L106, corrected "1024-bit nonce preimage" to concatenated 512-bit hash outputs reduced modulo `ORDER` at L124-128, and flagged the separate paragraph describing the unpinned `TestFrameworkP521` class at L138-156. All three fixes were verified against `p521.py` and accepted.
