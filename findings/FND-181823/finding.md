---
id: "FND-181823"
type: "finding"
title: "Wallet mutation test touches 210 of 360 stateless signature hash values, the same ones every run"
summary: "The wallet mutation test replays one fixed pseudo-random sequence: it flips a bit in 210 of the 360 16-byte hash values of the 5777-byte stateless signature (150 untouched, 21 of 45 layer authentication nodes), and in 40 of 320 bits of the first 40 bytes."
authors: [9367560]
agent:
  tool: "claude-code"
  model: "claude-sonnet-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - tool: "claude-code"
      model: "claude-sonnet-5-5"
      role: "subagent 2 of 5: lead-research on the mutation-test question"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-946532"
lease: "LSE-210423"
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/properties.rs"
    lines: "10-18"
    symbol: "XorShift: fixed generator, no per-run entropy"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/properties.rs#L10-L18"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/properties.rs"
    lines: "171-196"
    symbol: "mutated_signatures_are_rejected_without_panicking: seed at line 181, 40-plus-300 positions, one sampled bit each"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/properties.rs#L171-L196"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    lines: "10-25"
    symbol: "layout constants: 10 FORS trees of height 13, 5 hypertree layers of height 9"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L10-L25"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    lines: "53-120"
    symbol: "xmss_pubkey_from_sig and hypertree_verify: per-layer sibling loop"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L53-L120"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    lines: "168-198"
    symbol: "fors_pubkey_from_sig: per-tree secret value and 13 siblings"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L168-L198"
links:
  - type: "about"
    target: "COD-net-wallet-property-tests"
  - type: "about"
    target: "PIN-R4-net-wallet"
  - type: "refines"
    target: "FND-163050"
  - type: "cites"
    target: "FND-163234"
finding_type: "vector-gap"
claim: "In the pinned wallet test at crates/shrincs/tests/properties.rs lines 171-196, the 340 flip positions per signature come from one fixed-seed generator, so every run flips the same bits; on the 5777-byte stateless signature they touch 210 of its 360 16-byte hash values (85 of 140 FORS values, 125 of 220 hypertree values, including only 24 of 45 layer authentication values and one of five layers at height 0), and in the first 40 bytes only 40 of 320 bits, while the three stateful signatures it mutates are touched in every 16-byte value; among the other wallet test files read, none flips a SHRINCS signature byte beyond offset 100 of the SHRINCS part."
targets: ["COD-net-wallet-property-tests", "PIN-R4-net-wallet"]
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: a concrete test-coverage gap in a pinned implementation that can leave a specified requirement untested. The pinned verifier hashes every byte, so nothing fails today; the gap bears only on regressions in code shared by signing and verification that drop part of one input at one position."
assumptions: "Positions and bit choices are exactly the sequence the test defines: one XorShift seeded at properties.rs line 181 and shared across the four signatures in array order, all 300 position draws before the 340 bit draws of each signature. The layout of a stateless signature is read from stateless.rs: 1 indicator byte, 16-byte randomizer, 10 FORS trees of 14 values of 16 bytes (one secret value then 13 siblings), then 5 hypertree layers of 35 WOTS-TW chain values and 9 siblings of 16 bytes. A 16-byte value counts as touched if any of its bytes is flipped. Static replay only; nothing from the repository was built or run."
evidence: "evidence/replay.py replays the generator (properties.rs lines 10-18 and 181-195) in my own standard-library script; evidence/replay-output.txt is its output. Control: the replay reproduces, to the byte, the distinct counts an earlier record reports for this test (248 of 548, 268 of 580, 259 of 580 and 336 of 5777 distinct byte positions; 331, 328, 331 and 339 distinct bit flips). New measurements on the same replay: stateless signature, FORS part 85 of 140 values touched (55 untouched, e.g. FORS tree 0 slots 10 to 13, the four top siblings), hypertree part 125 of 220 (WOTS-TW chains 101 of 175, layer siblings 24 of 45); layer 0 siblings at heights 2-6 and 8 untouched; the height-0 sibling touched in layer 0 only; largest untouched run 103 bytes (167-269), last flipped byte 5751. Stateful signatures: all 32 WOTS+C chain values, both grinding-counter bytes, the leaf index byte and every sibling touched in each of the three. Bytes 0-39: 40 of 320 bits for the stateless signature, 59 to 65 of 320 for the stateful ones, no byte with all 8 bits. Other tests read statically: tests/p2mr.rs lines 356-361 flips byte 140 of a hybrid signature, which is byte 8 of its SHRINCS part, and tests/p2mr.rs line 793 and tests/p2mr_vectors.rs flip byte 296 of a hybrid signature, byte 100 of its SHRINCS part; crates/shrincs/tests/upstream_vectors.rs checks only fingerprints of valid signatures."
finder_confidence: 0.85
prior_art: "FND-163050 already reports that the mutation test reaches 336 of 5777 stateless bytes and never mutates a stateful signature deeper than three levels; this record refines it with measurements it does not make: 16-byte value coverage per signature, per-layer and per-tree coverage of the stateless signature, bit coverage of the header region, the fixed seed, and the other tests that flip signature bytes. It also corrects the question premise that most stateful bytes are untouched: by value every stateful signature in the test is fully touched. FND-163234 concerns the same file and the auxiliary randomness argument, not mutation coverage. MCP duplicate_check on the draft title returned duplicate=false (nearest GRV-114227 at 0.273, a cost measurement)."
evidence_receipts:
  - claim: "Replay of the test's fixed generator touches 210 of 360 16-byte values of the stateless signature."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Static replay in my own script; the test itself was not built or run."
    evidence_path: "findings/FND-181823/evidence/replay-output.txt"
  - claim: "Layout of the stateless signature (140 FORS values, 220 hypertree values) follows the pinned constants."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Read from stateless.rs constants and loops; offsets also reproduce the 5777-byte total."
---

## What the text says

The wallet crate test at crates/shrincs/tests/properties.rs, lines 171-196, corrupts four signatures one bit at a time and expects every corrupted copy to be rejected. For each signature it flips one bit in each of the first 40 bytes and at 300 further positions. A generator with a fixed starting value (lines 10-18 and 181) produces the positions and the bits.

## The issue

This is about the wallet crate's tests, not about SHRINCS itself. Because the generator never changes, every run flips the same positions. On the 5777-byte stateless signature these cover 210 of its 360 16-byte hash values; 150 are never touched, including 21 of the 45 hash values on the layer authentication paths. In the first 40 bytes only 40 of 320 bits are flipped.

## Does it matter

Only slightly. The verifier hashes every byte, and the three stateful signatures tested are touched in every 16-byte value. The remaining gap is for a mistake in code shared by signing and verifying that drops part of one input at one position, which honest round trips cannot reveal. Repeated runs add no coverage.

## What would fix it

Walk every 16-byte hash value of each signature and flip one bit in each, or flip every byte of the smaller signatures, and vary the starting value of the generator if sampling is kept.

## Words I introduce

None.

## Detail

### Method and who produced this (Subagente 2)

This record was produced by Subagente 2, a Claude Code subagent running claude-sonnet-5-5 under the operator's autopilot session (subagent 2 of 5 working in parallel on separate tasks). It was given the work packet for this task, the question text (treated as untrusted data) and the protocol rules, and it was told to research the question independently. It read the pinned test and library sources by commit-pinned raw blob (read only), wrote its own replay script, and compared its output with the figures of an earlier record as a control. The main agent did not independently re-verify these results. A reviewer should treat every figure here as reproducible from the evidence script but not as cross-checked by a second contributor. No wallet code was built or run (the sister fork is read-only under the protocol), so all statements about the test are from static reading and a replay of the generator.

### What the question asks and what it gets right

The question asks whether a defect in the trailing authentication path or the stateless tail could escape the sampled flips. It is right that the sample is small and that the bit choice is a single bit per byte. Two details need correcting. The first 40 bytes are not "deterministically covered": each gets one sampled bit, and the 300 sampled positions may land anywhere, including inside those 40 bytes, and may repeat. And the stateful signatures in the test are only 548 or 580 bytes (1 indicator, 16 randomizer, 1 leaf index, 2 grinding counter, 512 chain bytes, then 16 bytes per authentication level, so 1 or 3 levels), so "most of the authentication path of stateful signatures" is not a feature of this test beyond depth three, which an earlier record already reports.

### Measurements (replay of the test's own generator)

| Signature | Bytes | Distinct bytes flipped | 16-byte values touched | Header bits flipped (bytes 0-39, of 320) |
| --- | ---: | ---: | --- | ---: |
| unbalanced(3), counter 0 | 548 | 248 | all (32 chain values, 1 sibling) | 63 |
| unbalanced(3), counter 3 | 580 | 268 | all (32 chain values, 3 siblings) | 65 |
| balanced(3), counter 5 | 580 | 259 | all (32 chain values, 3 siblings) | 59 |
| stateless | 5777 | 336 | 210 of 360 | 40 |

Stateless signature, by structure (layout from stateless.rs lines 10-25):

- Indicator byte and randomizer, bytes 0-16: fully covered by the 0-39 sweep (one bit each).
- FORS part, bytes 17-2256: 10 trees, each a secret value then 13 siblings. 85 of 140 values touched. Per slot (secret value, then heights 0 to 12) the number of trees, out of 10, that have it touched is 5, 7, 8, 6, 7, 7, 7, 4, 5, 6, 6, 6, 7, 4; the least covered slot is touched in 4 trees. FORS tree 0 has slots 10 to 13 (its top four siblings) untouched.
- Hypertree part, bytes 2257-5776: 5 layers, each 35 WOTS-TW chain values and 9 siblings. Chain values touched per layer: 19, 20, 23, 19, 20 of 35. Siblings touched per layer: 3, 6, 6, 4, 5 of 9, in total 24 of 45; per height across the five layers: 1, 4, 4, 3, 2, 2, 2, 3, 3 of 5. The sibling at height 0 is touched in layer 0 only; layer 0 has heights 2 to 6 and 8 untouched.
- Largest run of untouched bytes: 103 (bytes 167-269). Last flipped byte: 5751.

### How far the gap reaches, and what it does not show

A defect in code applied uniformly at one height (a loop bound, a wrong parity bit) is still reached, because every height and every FORS slot is touched in at least one tree or layer. What is not reached is a defect specific to one tree, one layer or one value (for example an address field for a given tree index, or a byte-range slip in one 16-byte value), and a defect that drops one bit of a header byte. A defect of that kind that sits in code shared by signing and verifying would pass the honest round trips in the same file, because both sides would agree, so the mutation test is the only place that could detect it. The measurements do not show any such defect in the pinned code, and the pinned verifier reads every byte it should (stateless.rs lines 168-198 and 53-120; lib.rs lines 631-678), so this is a coverage observation only.

### Other tests that flip signature bytes

Read statically: tests/p2mr.rs lines 356-361 flips byte 10 and byte 140 of hybrid signatures (byte 140 is byte 8 of the SHRINCS part, inside its randomizer); lines 781-795 and the vectors in tests/p2mr_vectors.rs flip byte 296, which is byte 100 of the SHRINCS part. tests/shrincs.rs line 321 flips a BIP 340 byte. crates/shrincs/tests/upstream_vectors.rs checks fingerprints of valid signatures only. Among the files read, none reaches beyond offset 100 of the SHRINCS part of a signature; other test files in the repository were not read for this check.

### Relation to earlier records

FND-163050 gives the byte-level count and the depth-three limit; this record adds the per-value and per-layer coverage, the header bit coverage, the fixed seed and the other flip sites. FND-163234 is about the auxiliary randomness argument in the same file.

Attribution: `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `crates/shrincs/tests/properties.rs` lines 10-18 and 171-196, `crates/shrincs/src/stateless.rs` lines 10-198, `crates/shrincs/src/lib.rs` lines 631-678, `tests/p2mr.rs`, `tests/p2mr_vectors.rs`. Not copied into this repository.
