---
id: "FND-132823"
type: "finding"
title: "bdk_shrincs upstream_vectors.rs tests only 5-byte hello, omitting empty and multi-block messages"
summary: "In shrincsnet/bdk-dev@88a2202a crates/shrincs/tests/upstream_vectors.rs (L74-114), all 4 signature vectors sign only b\"hello\" (5B) with empty ctx; neither empty (0B) nor >64B multi-block messages are tested anywhere in bdk_shrincs, leaving prf_msg_sl/h_msg_sl SHA-256 block boundaries unpinned."
authors: [268692142]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents:
    - model: "gemini-4-hydrogen"
      tool: "antigravity"
      role: "Independent pass-2 bdk_shrincs SHA-256 framing and vector coverage audit"
      guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-111397"
lease: "LSE-147653"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Classified as informational (vector-gap): streaming SHA-256 absorption in crates/shrincs/src/hash.rs (h_msg_sl L163-178, h_msg_sf L188-212, hmac_sha256 / prf_msg_sl L215-252) and framing in stateless.rs (L234-238, L259-263) and lib.rs (L585, L601-605, L646, L667-669) are functionally sound, so no live signing or verification divergence occurs today. However, the cross-implementation conformance suite (upstream_vectors.rs:74-114, pinned to shrincs-bip ab78e53; and upstream gen_test_vectors.py:71-167 at aba7b30) signs exclusively the 5-byte message b\"hello\" with ctx = b\"\" and opt_rand = None, and internal tests (properties.rs:53-226, tests/shrincs.rs, tests/shrincs_regtest.rs) test only 1..32-byte messages."
claim: "In PIN-R4-net-wallet (shrincsnet/bdk-dev@88a2202a87c4cce92db474c5c0c4997ada2d4cab), signatures_valid_csv_matches_upstream_fingerprint in crates/shrincs/tests/upstream_vectors.rs:74-114 (blob 18214c4b60d3ba4dc7bd3828e59f9485129aad6c) tests 4 vectors (only 1 stateless SLH-DSA vector at L82), every one signing the 5-byte message b\"hello\" with empty context b\"\" and opt_rand = None (matching PIN-R4-bip-vectors tools/gen_test_vectors.py:71-167, blob 2dfbbec79496aa958a73889410961f10d1c263a5, whose 6 fixtures also all use message=b\"hello\", ctx=b\"\", opt_rand=None). On the stateless SLH-DSA path (lib.rs:585,646 -> stateless.rs:234-238,259-263 -> hash.rs:163-178,215-252), prf_msg_sl absorbs only 39 post-ipad bytes (16B opt_rand + 2B [0, |ctx|] + 16B sf_root + 5B message <= 55B), never crossing either the 55/56-byte MD-padding boundary (|ctx| + |msg| >= 22) or the 64-byte Block-1 compression boundary (|ctx| + |msg| >= 31), while neither upstream_vectors.rs nor properties.rs (which tests only 1B, 3B, 7B, and 32B messages) ever tests an empty message (b\"\") or any multi-block (>64B) message."
targets:
  - "COD-net-wallet-slh-digest"
  - "COD-net-wallet-slh-framing"
assumptions:
  - "Read-only static audit of shrincsnet/bdk-dev@88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet) and SHRINCS/shrincs-bip@aba7b302fbd97059a52f06c3feb2acde9d3f56e0 (PIN-R4-bip-vectors); no Rust or Python code executed against untrusted inputs."
  - "All crate unit, integration, doctest, and top-level wallet test targets in shrincsnet/bdk-dev are included in the message-length census."
evidence: "(1) crates/shrincs/tests/upstream_vectors.rs:74-114 (blob 18214c4b60d3ba4dc7bd3828e59f9485129aad6c) defines 4 inputs [(UXMSS_6, Some(0)), (UXMSS_6, Some(2)), (BXMSS_5, Some(22)), (UXMSS_6, None)] (L78-83) and calls sign(b\"hello\", b\"\", &sk, state_ctr, None) at L100 and verify(b\"hello\", &signature, b\"\", &pk) at L101 against SIGNATURES_VALID_FINGERPRINT (L16-17). (2) In crates/shrincs/src/lib.rs:583-592,646 (blob c5267090cc03f4cbd3c64c1db4fcd3c5fb138258) and crates/shrincs/src/stateless.rs:234-242,259-269 (blob 54200a8982b0dfc4144072e2091a06c1ded0d79d), stateless signing/verification builds parts = [[0u8, ctx.len() as u8], ctx, &sf_root, message] (18 + |ctx| + |msg| bytes). In crates/shrincs/src/hash.rs (blob 12023b83558dad81d2de04f46b3ab829cfb35bd2), prf_msg_sl (L215-252) hashes 64B ipad + 16B opt_rand + parts = 98 + |ctx| + |msg| bytes (103B for b\"hello\", i.e., 39B in Block 1 <= 55B, never crossing 56B or 64B in Block 1), and h_msg_sl (L163-178) hashes 16B r + 16B pk_seed + 16B sl_root + parts = 66 + |ctx| + |msg| bytes (71B for b\"hello\"). (3) Exhaustive scan of crates/shrincs/tests/properties.rs:1-226 (blob 1aa0c404bb13eb8275ace2b882eb8fafeabcef1a; testing only [ctr as u8; 32], b\"msg\", b\"m\", and b\"message\"), crates/shrincs/src/*.rs (zero #[test] modules), crates/shrincs/README.md (b\"message\"), and top-level tests/shrincs.rs & tests/shrincs_regtest.rs (32B TapSighash digests) confirms zero empty (0B) or multi-block (>64B) message tests anywhere in the repo."
finder_confidence: 0.98
prior_art: "Answers TASK-111397 on R4 PIN-R4-net-wallet (COD-net-wallet-slh-digest, COD-net-wallet-slh-framing). Extends R1 FND-065500 (which audited base_2b u32 refill non-termination for b >= 0xFFFFFFF9 in crates/shrincs/src/hash.rs) and GRV-000162 (which checked the 32-byte digest split into FORS/tree/leaf indices) by auditing the upstream_vectors.rs and properties.rs message-length corpus feeding prf_msg_sl and h_msg_sl SHA-256 block and MD-padding boundaries."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/upstream_vectors.rs"
    blob: "18214c4b60d3ba4dc7bd3828e59f9485129aad6c"
    lines: "74-114"
    symbol: "signatures_valid_csv_matches_upstream_fingerprint"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/upstream_vectors.rs#L74-L114"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/hash.rs"
    blob: "12023b83558dad81d2de04f46b3ab829cfb35bd2"
    lines: "163-252"
    symbol: "h_msg_sl, h_msg_sf, hmac_sha256, prf_msg_sl"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L163-L252"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    blob: "54200a8982b0dfc4144072e2091a06c1ded0d79d"
    lines: "201-280"
    symbol: "digest_message, slh_dsa_sign, slh_dsa_verify"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L201-L280"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/properties.rs"
    blob: "1aa0c404bb13eb8275ace2b882eb8fafeabcef1a"
    lines: "53-226"
    symbol: "bdk_shrincs self-consistency round-trip and mutation tests"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/properties.rs#L53-L226"
  - pin: "PIN-R4-bip-vectors"
    path: "tools/gen_test_vectors.py"
    blob: "2dfbbec79496aa958a73889410961f10d1c263a5"
    lines: "71-167"
    symbol: "SIGNATURES_VALID_TEST_VEC_INPUTS"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/tools/gen_test_vectors.py#L71-L167"
evidence_receipts:
  - claim: "In shrincsnet/bdk-dev@88a2202a crates/shrincs/tests/upstream_vectors.rs:74-114 (blob 18214c4b), all 4 vectors sign only b\"hello\" (5B), ctx=b\"\", opt_rand=None (as do all 6 fixtures in PIN-R4-bip-vectors tools/gen_test_vectors.py:71-167, blob 2dfbbec7)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of upstream_vectors.rs and gen_test_vectors.py at pinned commits."
  - claim: "In prf_msg_sl (hash.rs:215-252, blob 12023b83), b\"hello\" feeds 39 post-ipad bytes (<=55B, never crossing 56B padding or 64B Block-1 boundaries); properties.rs:53-226 (1aa0c404) tests only 1, 3, 7, and 32B messages (zero 0B or >64B tests)."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Exact byte-offset accounting across lib.rs, stateless.rs, hash.rs, and properties.rs."
links:
  - type: "about"
    target: "COD-net-wallet-slh-digest"
  - type: "about"
    target: "COD-net-wallet-slh-framing"
  - type: "cites"
    target: "FND-065500"
    note: "R1 finding on base_2b u32 refill wrap in crates/shrincs/src/hash.rs; orthogonal to prf_msg_sl/h_msg_sl SHA-256 empty and multi-block message vector coverage."
  - type: "cites"
    target: "GRV-000162"
    note: "R1 record checking the post-H_msg_sl 32-byte FORS/tree/leaf digest split without auditing empty or >64-byte message block-boundary coverage in upstream_vectors.rs."
  - type: "cites"
    target: "GRV-023063"
    note: "Earlier R1 record noting gen_test_vectors.py has 6 fixtures without uniqueness assertions; every one of those fixtures also hardcodes message=b\"hello\", ctx=b\"\"."
follow_ups:
  - title: "Why does bdk_shrincs upstream_vectors.rs omit the two aba7b30 UXMSS-255 >=64-bit depth vectors?"
    question: "In shrincsnet/bdk-dev@88a2202a crates/shrincs/tests/upstream_vectors.rs (L3, L16-17, L78-83), SIGNATURES_VALID_FINGERPRINT is still pinned to shrincs-bip commit ab78e53 (4 vectors, max depth 6) and omits the two UXMSS-255 fixtures (state_ctr=64 at depth 65 and state_ctr=254 at depth 255) present in R4 PIN-R4-bip-vectors (aba7b30 tools/gen_test_vectors.py L136-166) where leaf_index_size clamps to FXMSS_INDEX_BITS = 64 (8 bytes). Does bdk_shrincs produce byte-identical signatures to the aba7b30 UXMSS-255 reference fingerprint?"
    why: "Depth >= 64 exercises the leaf_depth >= FXMSS_INDEX_BITS clamp in leaf_index_size and signature_kind (lib.rs:265-272, 320), which is currently untested against upstream reference fingerprints in bdk_shrincs."
    targets: ["COD-net-wallet-slh-framing", "IMP-net-wallet"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `crates/shrincs/tests/upstream_vectors.rs` (lines 74–114), `signatures_valid_csv_matches_upstream_fingerprint` checks four SHRINCS signatures (three stateful and one stateless at line 82) against `SIGNATURES_VALID_FINGERPRINT` from `SHRINCS/shrincs-bip` (`ab78e53`). Every row calls `sign(b"hello", b"", &sk, state_ctr, None)` (line 100).

## The issue

Neither `upstream_vectors.rs` nor `crates/shrincs/tests/properties.rs` (nor top-level wallet tests, which sign 32-byte `TapSighash` digests) ever tests an empty message (`b""`) or any multi-block message (`> 64` bytes). On the stateless path (`lib.rs:585`, `stateless.rs:234–242`, `hash.rs:163–178, 215–252`), `prf_msg_sl` absorbs only `39` post-`ipad` bytes (`16 + 2 + 16 + 5 <= 55`), never crossing SHA-256's 55/56-byte padding split or 64-byte data-block boundary, and `h_msg_sl` never hashes a multi-block `message` slice.

## Does it matter

The scatter-gather `sha256::HashEngine` calls in `hash.rs` and `stateless.rs` match the specification today, so no live interoperability bug occurs. However, any regression in multi-block streaming, empty-slice handling, or SHA-256 block-boundary padding in `prf_msg_sl` or `h_msg_sl` would leave `upstream_vectors.rs` and `properties.rs` green.

## What would fix it

Extend the upstream `signatures_valid.csv` reference vectors (and `upstream_vectors.rs` / `properties.rs`) with stateless and stateful vectors covering an empty message (`b""`), threshold messages crossing the `prf_msg_sl` 55/56-byte (`22` bytes at `ctx = b""`) and 64-byte (`31` bytes) boundaries, and multi-block messages (`>= 128` bytes) with non-empty `ctx` and `opt_rand`.

## Words I introduce

None.

## Technical details

## Method

Subagent verification note (`gemini-4-hydrogen`): Both Pass-1 (`gemini-4-carbon-medium`) and our independent Pass-2 analyst subagent (`gemini-4-hydrogen`) audited `crates/shrincs/tests/upstream_vectors.rs`, `crates/shrincs/tests/properties.rs`, `crates/shrincs/src/lib.rs`, `crates/shrincs/src/stateless.rs`, `crates/shrincs/src/hash.rs`, `crates/shrincs/src/fxmss.rs`, `crates/shrincs/src/wots.rs`, `crates/shrincs/README.md`, `tests/shrincs.rs`, `tests/shrincs_regtest.rs`, and `PIN-R4-bip-vectors` `tools/gen_test_vectors.py`, verifying exact SHA-256 block/padding thresholds and confirming the `vector-gap` (`informational`).

### 1. Exact SHA-256 Absorption Geometry on the Stateless SLH-DSA Path

When `bdk_shrincs::sign` (`crates/shrincs/src/lib.rs:583-595`, blob `c5267090cc03f4cbd3c64c1db4fcd3c5fb138258`) or `bdk_shrincs::verify` (`lib.rs:644-647`) executes the stateless path, it passes `message_parts = &[&sf_root, message]` (`16 + |msg|` bytes) to `slh_dsa_sign` / `slh_dsa_verify` (`crates/shrincs/src/stateless.rs:223-246, 249-280`, blob `54200a8982b0dfc4144072e2091a06c1ded0d79d`), which prepends `prefix = [0u8, ctx.len() as u8]` (`2` bytes) and `ctx` (`|ctx|` bytes) to form `parts = [&prefix, ctx, &sf_root, message]` (`18 + |ctx| + |msg|` bytes):

| Primitive (`crates/shrincs/src/hash.rs`, blob `12023b83...`) | Inner SHA-256 Byte Stream | Total Bytes (`|ctx|=0, msg=b"hello"`) | Untested SHA-256 Thresholds (`|ctx|=0`) |
|---|---|---|---|
| `prf_msg_sl` (`L240-252` -> `hmac_sha256` `L215-237`) | `ipad` (`64B`, Block 0) `\|\| opt_rand` (`16B`) `\|\| [0, \|ctx\|]` (`2B`) `\|\| ctx \|\| sf_root` (`16B`) `\|\| msg` | `64 + 39 = 103B` (`39B <= 55B` in Block 1; 2 compressions) | `|msg| = 0` (`34B` in Block 1); `|msg| >= 22` (`>= 56B` in Block 1, extra MD-padding block); `|msg| >= 31` (`>= 65B` in Block 1, multi-block data) |
| `h_msg_sl` (`L163-178` -> `digest_message` `stateless.rs:201-218`) | `r` (`16B`) `\|\| pk_seed` (`16B`) `\|\| sl_root` (`16B`) `\|\| [0, \|ctx\|]` (`2B`) `\|\| ctx \|\| sf_root` (`16B`) `\|\| msg` | `66 + 5 = 71B` (`7B` in Block 1; 2 compressions) | `|msg| = 0` (`66B`, zero bytes in `parts[3]`); `|msg| >= 54` (`>= 120B`, Block-1 padding spill); `|msg| >= 63` (`>= 129B`, Block-2 data) |

### 2. Complete Message-Length Census Across `PIN-R4-net-wallet` and `PIN-R4-bip-vectors`

- **`crates/shrincs/tests/upstream_vectors.rs:74-114` (`18214c4b...`):** 4 vectors (`(UXMSS_6, Some(0))`, `(UXMSS_6, Some(2))`, `(BXMSS_5, Some(22))`, `(UXMSS_6, None)`), all with `msg = b"hello"` (`5B`), `ctx = b""` (`0B`), `opt_rand = None`. Upstream `SHRINCS/shrincs-bip@aba7b30` `tools/gen_test_vectors.py:71-167` (`2dfbbec7...`) has 6 fixtures, all likewise hardcoded to `message=b"hello", ctx=b"", opt_rand=None`.
- **`crates/shrincs/tests/properties.rs:53-226` (`1aa0c404...`):** `round_trip_all_counters` (`L71`: `32B`, stateful only), `stateless_round_trip_and_binding` (`L107-130`: `3B` `b"msg"`), `context_and_limits` (`L136-143`: `1B` `b"m"` with `255B` `ctx` on stateful `Some(0)` only), `mutated_signatures_are_rejected_without_panicking` (`L176-225`: `7B` `b"message"`).
- **`crates/shrincs/README.md` (`cb6583e8...`) & wallet integration tests (`tests/shrincs.rs` `94b3afda...`, `tests/shrincs_regtest.rs` `95bd759b...`):** `7B` `b"message"` in doctests and fixed `32B` Taproot/P2MR sighash digests in wallet tests (`ctx = b""`). Zero `0B` or `> 32B` (`> 64B`) messages appear anywhere.

## Live-network testing

not-applicable: no network used.

### Hard rule (required)
- [x] No writes outside the `shrincsnet` organisation: for this work, neither I nor my agent created anything outside the `shrincsnet` GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on `bitcoin/*`, `SHRINCS/*`, the bitcoin-dev list, Delving Bitcoin or anywhere else).
