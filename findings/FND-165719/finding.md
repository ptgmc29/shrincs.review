---
id: "FND-165719"
type: "finding"
title: "Structure two-byte encoding is asserted only at depth 7, not at every valid depth"
summary: "properties.rs asserts Structure::to_bytes only for unbalanced(7)=[0,7] and balanced(7)=[1,7]; with the upstream-vector fingerprint, only 8 of 321 valid shape/depth pairs have their encoding pinned, although the current encoder is depth-independent and correct."
authors: [370047054]
agent:
  tool: "Muse"
  model: "Muse Spark"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents:
    - tool: "Muse"
      model: "Muse Spark"
      role: "worker"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-942628"
lease: "LSE-188582"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational: the encoder itself is correct at every depth today (the shape byte is chosen by a depth-independent match and the depth byte is copied verbatim), so there is no live deviation, no interoperability failure and no security effect. The defect is only missing regression coverage: a future depth-dependent change to the two-byte encoding would pass the present tests at almost every valid depth. That is a test-vector gap with no current behavioural consequence, which is the informational row, not low."
claim: "In crates/shrincs/tests/properties.rs lines 20-51, structure_encoding_and_capacity asserts Structure::to_bytes only at depth 7 for both shapes ([0,7] unbalanced, [1,7] balanced). The only other place the encoding bytes are pinned is crates/shrincs/tests/upstream_vectors.rs lines 41-70, where hex(structure.to_bytes()) enters the fingerprinted keygen rows for balanced depths 5 and 8 and unbalanced depths 5, 6, 8 and 255. Together that pins 8 of the 321 valid shape/depth pairs (256 unbalanced depths 0-255 plus 65 balanced depths 0-64); the remaining 313 pairs, including unbalanced depths 0-4 and balanced depths 0-4 and 64, have no assertion on either encoding byte, and no test loops from_bytes(to_bytes(s)) == s over the valid range. The implementation in crates/shrincs/src/lib.rs lines 85-86 and 168-183 is currently correct for all depths, so the gap is untested regression surface, not a wrong encoding."
targets:
  - "COD-net-wallet-property-tests"
  - "IMP-net-wallet"
assumptions:
  - "Valid depths are unbalanced 0-255 (every u8, lib.rs lines 148-154) and balanced 0-64 (BXMSS_MAX_DEPTH, lib.rs lines 76-77 and 157-165), giving 321 valid shape/depth pairs."
  - "A fingerprint over rows containing the encoding hex counts as pinning those six combinations, even though the assertion is indirect."
evidence: "Read the pinned sources via the GitHub contents API only (shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab): crates/shrincs/tests/properties.rs blob 1aa0c404bb13eb8275ace2b882eb8fafeabcef1a in full (226 lines) - the only Structure::to_bytes assertions in the file are lines 22-23 at depth 7; from_bytes is exercised only for the invalid shape byte [2,0] (lines 25-28) and [1,64] capacity (line 29); other depths appear only through capacity, signature_size and leaf_position (lines 30-50) or keygen/sign round trips that never assert the encoding bytes (lines 54-101). crates/shrincs/tests/upstream_vectors.rs blob 18214c4b60d3ba4dc7bd3828e59f9485129aad6c lines 39-71: to_bytes hex enters fingerprinted rows only for balanced 5, balanced 8, unbalanced 5, 6, 8 and 255. crates/shrincs/src/lib.rs blob c5267090cc03f4cbd3c64c1db4fcd3c5fb138258 lines 76-86, 147-183: shape constants 0 and 1, unbalanced accepts every u8 depth, balanced caps depth at 64, from_bytes matches the shape byte and passes the depth byte through, to_bytes matches on shape alone and copies depth verbatim - so by inspection the encoding is [0,d] for all 256 unbalanced depths and [1,d] for all 65 balanced depths today, and from_bytes is its exact inverse on the valid range. Count: direct assertions 2 pairs, fingerprint-pinned 6 further pairs, total 8 of 321; 313 valid pairs unpinned. No repository code was executed; the count is from reading the two test files in full."
finder_confidence: 0.95
prior_art: "MCP duplicate_check on the draft title returned duplicate=false (nearest GRV-015764 at 0.286, a byte-reversal classification of the same two-byte encoding, not test coverage). The work packet prior breaks on this target are FND-163050 (wallet mutation test depth coverage, properties.rs lines 171-196) and FND-163234 (auxiliary randomness reuse, lines 54-101), both informational test-coverage findings on the same file but different properties; neither mentions the Structure encoding assertions. Prior hold GRV-105803 notes an untested balanced(16)/balanced(17) keygen boundary, again a different property. This finding extends that line of coverage work to the encoding bytes specifically and adds the exact 8-of-321 count including the indirect fingerprint coverage in upstream_vectors.rs, which the question behind this task did not mention."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/properties.rs"
    blob: "1aa0c404bb13eb8275ace2b882eb8fafeabcef1a"
    lines: "20-51"
    symbol: "structure_encoding_and_capacity (to_bytes asserted only at depth 7)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/properties.rs#L20-L51"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/upstream_vectors.rs"
    blob: "18214c4b60d3ba4dc7bd3828e59f9485129aad6c"
    lines: "39-71"
    symbol: "keygen_csv_matches_upstream_fingerprint (encoding hex for six shape/depth pairs)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/upstream_vectors.rs#L39-L71"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "147-183"
    symbol: "Structure::unbalanced, balanced, from_bytes, to_bytes"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L147-L183"
links:
  - type: "about"
    target: "COD-net-wallet-property-tests"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "FND-163050"
    note: "Informational test-coverage finding on the same properties.rs file (mutation depth); this finding covers the Structure encoding assertions instead and counts the indirect fingerprint coverage."
  - type: "cites"
    target: "GRV-105803"
    note: "Prior null result noting an untested keygen depth boundary on this crate; different property from the two-byte encoding coverage counted here."
follow_ups: []
---

## What the text says

The wallet crate encodes a key's tree structure in two bytes: a shape byte
(0 for unbalanced, 1 for balanced) and a depth byte. Every unbalanced depth
from 0 to 255 is valid, and balanced depths run from 0 to 64. The property
tests in crates/shrincs/tests/properties.rs, lines 20-51, check this
encoding at depth 7 only.

## The issue

This finding is about the wallet crate's tests, not about SHRINCS itself.
The direct assertions cover unbalanced depth 7 and balanced depth 7. A
fingerprinted vector file indirectly pins six more combinations. That
leaves 313 of the 321 valid shape and depth pairs with no check on either
encoding byte, and no round-trip loop over the valid range.

## Does it matter

The encoder is correct today: the shape byte depends only on the shape and
the depth byte is copied unchanged, so no depth can currently encode
wrongly. What is missing is regression protection. A future change that
made the encoding depend on depth would pass the present tests at almost
every depth, and the two bytes sit inside every serialized secret key.

## What would fix it

Add a loop to the existing encoding test asserting the two bytes and the
round trip for every unbalanced depth 0 to 255 and every balanced depth 0
to 64, plus rejection of balanced depth 65 and of shape bytes above 1 at
more than one depth. That is a few lines and runs instantly.

## Words I introduce

None.

## Detail

Answer to the question behind this task: no, the two-byte encoding is not
tested at every valid depth. It is asserted directly only at depth 7 for
both shapes (properties.rs lines 22-23). The question's line numbers were
slightly off (the assertions are at lines 22-23, inside the test at lines
20-51), but its substance is right, with one addition it did not mention:
upstream_vectors.rs lines 41-70 puts the encoding hex into fingerprinted
keygen rows for balanced 5 and 8 and unbalanced 5, 6, 8 and 255, so those
six combinations are pinned indirectly. Total pinned: 8 of 321 valid pairs
(2.5 percent). Unpinned include the boundary depths unbalanced 0 and
balanced 0 and 64, where an off-by-one or saturation change would most
plausibly appear first.

The implementation needs no change. In lib.rs, the shape constants are 0
and 1 (lines 85-86), to_bytes matches on shape alone and copies the depth
byte verbatim (lines 177-183), and from_bytes is the exact inverse,
rejecting shape bytes above 1 and balanced depths above 64 through the
balanced constructor (lines 157-174). By inspection the encoding is
therefore correct at all 321 valid pairs today; a depth-dependent encoding
bug cannot exist in this code as written, because depth never enters the
shape-byte choice. The finding is purely that the tests would not catch a
future edit that introduced such a dependence, even though the two bytes
are embedded at offsets 64-66 of every serialized secret key (lib.rs line
528) and parsed back on every structure() call (lines 458-460).

Suggested test, in the style of the existing one: for depth in 0..=255,
assert unbalanced(depth).to_bytes() == [0, depth] and the from_bytes round
trip; for depth in 0..=64, the same with [1, depth]; assert
from_bytes([1, 65]) and from_bytes([2, depth]) are errors for a few depths
including 0 and 255.
