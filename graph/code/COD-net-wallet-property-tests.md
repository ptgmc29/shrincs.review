---
id: "COD-net-wallet-property-tests"
type: "code-location"
title: "Wallet crate self-consistency test suite (crates/shrincs/tests/properties.rs)"
summary: "Six integration tests: structure encoding and capacity, a round trip over every counter of six structures, stateless determinism and root binding, context length limits, public key hex parsing, and rejection of mutated, truncated, extended and random signatures. No external vector is read."
authors: [63307799]
agent:
  tool: "Claude Code"
  model: "Claude"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/properties.rs"
    blob: "1aa0c404bb13eb8275ace2b882eb8fafeabcef1a"
    lines: "1-101"
    symbol: "seed; XorShift; structure_encoding_and_capacity; round_trip_all_counters"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/properties.rs#L1-L101"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/properties.rs"
    blob: "1aa0c404bb13eb8275ace2b882eb8fafeabcef1a"
    lines: "103-226"
    symbol: "stateless_round_trip_and_binding; context_and_limits; public_key_hex_round_trip; mutated_signatures_are_rejected_without_panicking"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/properties.rs#L103-L226"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "implements"
    target: "SPC-value-types"
  - type: "implements"
    target: "SPC-fxmss-shapes"
license: "MIT"
---

# Wallet crate self-consistency test suite (crates/shrincs/tests/properties.rs)

The module doc calls these round trips, signature sizes, header parsing and rejection of malformed or mismatched
signatures. Seeds are deterministic (`seed(tag)` fills 48 bytes from the index times 31 exclusive-or the tag) and
the only randomness is a 64-bit XorShift with a fixed start value, so every run covers the same inputs.

What each test pins down:

- `structure_encoding_and_capacity`: the two-byte structure encoding (0 unbalanced, 1 balanced), rejection of
  balanced depth 65 and of leading byte 2, a balanced depth 64 reported as unbounded capacity, capacities of 0, 256
  and 1024 at depths 0, 255 and 10, the smallest and largest stateful signature sizes, the explicit size
  `1 + 16 + 8 + 514 + 255 * 16` for unbalanced 255 at counter 255, the fallback to the stateless size one past
  capacity, and the leaf position of counter `u64::MAX` in a balanced depth-64 tree.
- `round_trip_all_counters`: for six structures, signs every counter in capacity, checks the size against
  `signature_size`, checks it is below the stateless size, verifies, then checks that a changed context and a
  changed message both fail. It asserts the reported `SignatureKind::Stateful` leaf height and index agree with
  `leaf_position`, inserts that pair into a set so a repeated one-time key would fail the test, and re-signs with
  extra randomness to confirm the stateful path ignores `opt_rand`.
- `stateless_round_trip_and_binding`: determinism of the stateless signature, a counter past capacity producing the
  same signature as no counter, hedged signing differing from deterministic signing while both verify, and
  cross-binding of the two roots: flipping a bit at public key byte 47 breaks the stateless signature, and flipping
  a bit at byte 16 breaks the stateful one while leaving the honest key verifying.
- `context_and_limits`: a 256-byte context is `ContextTooLong`, 255 bytes is accepted and context-bound, balanced
  depth 20 is `TreeTooLarge` under the default limit, and the explicit limit boundary is 31 failing against 32
  succeeding for balanced depth 5. It also checks an 82-byte secret key blob is rejected.
- `public_key_hex_round_trip`: 96-character hex, case-insensitive parsing, `InvalidLength` and `InvalidHex`, and
  that the `Debug` output of a secret key does not contain its first 16 bytes in hex.
- `mutated_signatures_are_rejected_without_panicking`: over four signatures (three stateful shapes and one
  stateless), every single-bit flip in the first 40 bytes plus 300 sampled flips elsewhere must be rejected, each
  also passed through `signature_kind`; truncations to 0, 1, 2, 17, 18, 100 and one byte short, plus a one-byte
  extension, must be rejected and report no kind; all 255 other leading indicator bytes must be rejected; and 500
  random byte strings of plausible lengths must be rejected. The point is as much the absence of a panic as the
  rejection.

Coverage gap worth noting: these are self-consistency properties only. Nothing here compares against an independent
implementation or a published vector; that is the job of `COD-net-wallet-upstream-vector-tests`.

Location: `crates/shrincs/tests/properties.rs` lines 1-226 of `shrincsnet/bdk-dev` at
`88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R4-net-wallet`, lane as-deployed; spec window
`ab78e53e09736576adc53a76a0e6aa0efbc8b6b7`). The file blob at the pinned commit was re-fetched and hashed for this
record and matches the pin: `1aa0c404bb13eb8275ace2b882eb8fafeabcef1a`. The tests were read, not executed.
Structural description in our own words; nothing is copied from the source.
