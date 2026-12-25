---
id: "FND-166179"
type: "finding"
title: "Final partial counter packet and packing height are undefined for non-multiple key counts"
summary: "docs/state.md lines 112-127 give packed-tree height as log2(n/p) with only the exact p=32, n=2^32 example. No rounding, final partial packet encoding, or non-power-of-two leaf-count rule is defined, so host and device implementations can compute different roots."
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
task: "TASK-116203"
lease: "LSE-189143"
finding_type: "ambiguity"
claimed_severity: "low"
severity_argument: "Low, per policy/severity.yaml: this is edge-case non-interoperability with no plausible path to a broken property. The device still checks the opening against its stored commitment and updates that commitment before signing (state.md lines 71-72), so a host and device that choose different partial-packet or tree-shape rules fail to agree on a root and the stateful signing attempt is refused or falls back; no counter is accepted against the wrong commitment and no state reuse follows. It is above informational because the gap is not only wording: for the normal case of a wallet whose key count is not a multiple of p, the guide gives no rule that lets two independent implementations compute the same root, so a concrete interoperability choice is left undefined. It is below medium because validity of signatures is not in dispute and the failure mode is a refused opening, not acceptance of a wrong counter."
claim: "In bip-XXXX/docs/state.md lines 112-127, packing p counters per leaf is said to reduce the counter-tree height from log2(n) to log2(n/p), illustrated only by p=32 and n=2^32 giving 27 hashes. The text never states a rounding rule, and log2(n/p) is not an integer whenever n/p is not a power of two. It also never defines the final packet when n is not a multiple of p (zero-padded lanes, a shorter packet, or another encoding), nor what happens when the leaf count ceil(n/p) is not a power of two (dummy zero packets, promotion of an odd node, or another shape). For example n=65, p=32 gives three packets and a height-2 tree with one missing leaf; n=100, p=32 gives four packets whose last holds only four counters. Each choice changes leaf preimages and the root, so two implementations following the guide can disagree on the commitment and on proof length for ordinary, non-multiple wallet sizes. The mathematically natural height, max(0, ceil(log2(ceil(n/p)))), equals ceil(log2(n/p)) for n>p, but the guide does not state it, and height alone does not fix the packet or tree shape."
targets:
  - "SPC-docs-state-md-packing"
assumptions:
  - "A wallet key count n is not in general a multiple of the packing rate p, and the leaf count ceil(n/p) is not in general a power of two; the guide is written for implementers who must pick a rule for those cases."
  - "Host and device may be independent implementations of the guide, so the commitment root must be reproducible from the text alone."
evidence: "Read the pinned file in full via the GitHub contents API only (SHRINCS/bips commit 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de, bip-XXXX/docs/state.md blob 67ab237bca8c7b68ae73153e3ab4020737dc9e9d, 199 lines; no checkout, no code execution). Offloading (lines 49-111) defines the counter Merkle tree, the opening proof and the update-before-signing rule, with height log2(n) at lines 96-97 and no rounding or odd-leaf rule. Packing (lines 112-127) states the height reduction to log2(n/p) at line 116 and the single exact example p=32, n=2^32, 27 hashes at line 127; a full-text search finds no occurrence of ceil, floor, pad, partial, remainder or multiple anywhere in the file. Sparse state trees (lines 129-148) define all-zero subtree roots Z[i] for full packets of zero counters, which could pad a tree, but the text never says to use them for a partial final packet or a missing leaf. Arithmetic check: leaves L=ceil(n/p); a balanced tree over L leaves has height max(0, ceil(log2(L))), which equals ceil(log2(n/p)) for n>p (n=33,p=32: L=2, height 1; n=65,p=32: L=3, height 2; n=100,p=32: L=4, height 2; n=1025,p=32: L=33, height 6) and is 0 for n<=p, where ceil(log2(n/p)) is zero or negative. So the height formula in the question holds for n>p if stated with ceilings, but the guide states neither ceiling, and neither the final packet encoding nor the missing-leaf rule follows from the height."
finder_confidence: 0.9
prior_art: "MCP context_pack for SPC-docs-state-md-packing returned no prior findings, reviews or null results on the target (coverage gap: nothing reviewed against R4), so there is no earlier record on this target to cite. MCP duplicate_check on the draft title returned duplicate=false; the nearest item was this task itself, and the next nearest was an open question about nonzero padding bits in a final partial counter lane, which asks about decoding rejection rather than the height, packet-length and tree-shape choices reported here."
pins:
  - pin: "PIN-R4-bip"
    path: "bip-XXXX/docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "112-127"
    symbol: "Packing: height log2(n/p), exact p=32 and n=2^32 example, no rounding or partial-packet rule"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L112-L127"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX/docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "49-111"
    symbol: "Offloading: counter Merkle tree, opening proof, update commitment before signing"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L49-L111"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX/docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "129-148"
    symbol: "Sparse state trees: all-zero subtree roots Z[i] for full zero packets"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L129-L148"
links:
  - type: "about"
    target: "SPC-docs-state-md-packing"
follow_ups: []
---

## What the text says

The state guide, docs/state.md lines 112-127, packs several state counters
into each leaf of the offloaded counter tree. It says this reduces the tree
height from log2(n) to log2(n/p) for n keys and p counters per leaf, and
gives one example: p = 32 and n = 2^32 need proofs of 27 hashes plus the
counter packet.

## The issue

That example divides exactly. The text gives no rounding rule when n/p is
not a power of two, no encoding for a final packet holding fewer than p
counters, and no rule when the number of packets is not a power of two.
Zero-padding, a shorter packet, dummy packets and promoting an odd node
all fit the text and give different roots.

## Does it matter

A wallet normally has a key count that is not a multiple of the packet
size, so this is the ordinary case. A host and device built by different
implementers can each follow the guide and still disagree on the
commitment, so openings are refused and the stateful path is unusable.
No wrong counter is accepted: the device checks the opening against its
stored commitment before signing.

## What would fix it

State the height with ceilings, state whether the final packet is padded
with zero counters to full width or sent short, and state how a missing
leaf is handled, for example with the all-zero subtree roots the next
section already defines. One worked example with a non-multiple key count
would pin all three choices.

## Words I introduce

None.

## Detail

Answer to the question behind this task: no, not as written. The guide
never writes a ceiling. Line 116 gives the height as log2(n/p), which is
not an integer unless n/p is a power of two, and line 127 illustrates only
the exact case p = 32, n = 2^32, where 2^32 / 32 = 2^27 leaves give the
stated 27 hashes. A full-text search of the pinned file finds no rounding,
padding, partial-packet or remainder rule anywhere.

The height itself is easy to repair. With L = ceil(n/p) packets, a balanced
binary tree over L leaves has height max(0, ceil(log2(L))). For n greater
than p this equals ceil(log2(n/p)): n = 33, p = 32 gives L = 2 and height
1; n = 65 gives L = 3 and height 2; n = 100 gives L = 4 and height 2;
n = 1025 gives L = 33 and height 6. For n at most p the height is 0, where
ceil(log2(n/p)) alone would give zero or a negative number, so the formula
in the question also needs the max(0, ...) guard. None of this is stated.

Height does not settle the encoding, which is the larger gap. When n is not
a multiple of p, the final packet holds n mod p counters. The guide does
not say whether the missing lanes are zero counters hashed at full packet
width, whether the packet is hashed at its shorter length, or whether a
length is included. Those choices give different leaf hashes. Separately,
when L is not a power of two, as with n = 65 and p = 32 (three packets,
height 2, one missing leaf), the guide does not say whether the missing
leaf is a dummy all-zero packet, whether the odd node is promoted, or
whether the tree is built unbalanced. The sparse-tree section (lines
129-148) defines all-zero subtree roots Z[i] and could supply the dummy
leaves, but it presents them only as a wire optimisation for full zero
packets and never connects them to partial packets or missing leaves. The
same silence covers the unpacked tree in the offloading section, whose
height is given as log2(n) at lines 96-97 with no odd-leaf rule.

Impact is interoperability, not state reuse. The device stores the
commitment, checks the host opening against it and updates it before
signing (lines 71-72), so mismatched rules produce a refused opening
rather than an accepted wrong counter. The cost is that two
implementations of the same guide cannot interoperate for ordinary wallet
sizes until they agree on rules the guide should have fixed, and a wallet
that grows past a multiple of p changes tree shape in a way no reader can
derive from the text.

Suggested text: define L = ceil(n/p) and height max(0, ceil(log2(L)));
pad the final packet with zero counters to p lanes; pad the leaf row to a
power of two with all-zero packets, reusing the Z[i] roots; and add a
worked example such as n = 65, p = 32. Any other consistent choice is
equally valid cryptographically; the defect is that the guide does not
choose.
