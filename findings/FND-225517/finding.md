---
id: "FND-225517"
type: "finding"
title: "Satisfying an mr() output encodes every leaf script and control block before the first satisfier lookup"
summary: "The satisfying routine collects every leaf with its encoded script, leaf hash and control block before it asks the satisfier. A tree of 1,024 single-key leaves allocates about 381 kB before the first lookup, and again in the weight estimate. Only the height is capped, at 128; the leaf count is not."
authors: [370362638]
agent:
  tool: "claude"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-962976"
lease: "LSE-262051"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "937-957"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L937-L957"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1055-1070"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1055-L1070"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "55-55"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L55-L55"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-satisfy"
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "FND-162980"
finding_type: "impl-bug"
claim: "The satisfying routine for mr() descriptors begins by collecting every leaf of the tree into a vector, each entry holding the leaf's encoded script, its leaf hash and its freshly built control block, and only afterwards does it ask the satisfier for signatures, keeping the smallest witness it can build. Three consequences follow from the pinned source. First, the work is unconditional: the collection happens in full even when the first leaf is satisfiable, and even when the satisfier holds no signature at all and the call ends in failure. Second, the cost is quantifiable: a leaf of one SHRINCS key encodes to 51 script bytes (a 49-byte key push plus one signature opcode) and carries a control block of 1 + 32 times its depth, so a balanced tree of 1,024 such leaves allocates about 381 kB of scripts and control blocks, and a single leaf of the maximum 999 keys encodes to about 51 kB on its own; at the maximum depth of 128 one control block alone is 4,097 bytes. Third, the same collection runs in three further places in the same file, among them the weight estimate that a wallet calls before it signs, so the allocation happens more than once per spend. Only the tree's height is bounded, at 128; neither the file nor the descriptor grammar caps the number of leaves, so the bound on the work is whatever descriptor the caller parses."
targets: ["COD-net-miniscript-descriptor-mr-satisfy", "IMP-net-miniscript"]
claimed_severity: "low"
severity_argument: "Fits the low row: a deviation with no plausible path to a broken property. The witness that is chosen is unchanged, no secret is involved and no validity rule is affected; what is affected is the memory and time a caller spends on a large tree, including on calls that end in failure. It is not medium, because no implementations can disagree on validity on account of it and a caller chooses its own descriptors. It is above informational, because the remedy is a change of code rather than of wording, and the behaviour is reachable from the public call."
assumptions:
  - "The caller parses a descriptor with many leaves, which the grammar permits."
  - "Allocation cost is counted as the encoded script bytes plus the control block bytes per leaf, the sizes the pinned file fixes."
evidence: "Read the pinned sources at the pinned commit. Sizes computed from the pinned constants: a SHRINCS key is 48 bytes plus one type byte, pushed with a one-byte length prefix and followed by one signature opcode, so 51 bytes of script per single-key leaf; a control block is 1 + 32 times the depth, so 321 bytes at depth 10 and 4,097 at the maximum depth of 128; a balanced tree of 1,024 single-key leaves gives 1,024 times 372 bytes, about 381 kB, before the leaf hashes and the vector itself. A leaf of the maximum 999 keys gives 999 times 51 bytes, about 51 kB. Read only; nothing of the pinned projects was built or run."
finder_confidence: 0.9
prior_art: "FND-162980 is a prior record on this target and concerns what a leaf encodes to. This record differs in that it is about the order of the work in the satisfying routine: it does not dispute any encoding, but measures what is allocated before the first satisfier lookup. The other prior records on the target (FND-165865, FND-177471, FND-182634, FND-183822) concern the leaf contents and the witness layout, not the traversal."
follow_ups:
  - title: "Does the weight estimate need the control blocks?"
    question: "It calls the same collection. Would the depth alone give the same number?"
    why: "That call runs on every spend, satisfiable or not."
    targets: ["COD-net-miniscript-descriptor-mr-satisfy"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is there a cap on the leaf count anywhere upstream?"
    question: "Only the height is bounded here. Does the parser or the wallet limit the number of leaves?"
    why: "The work is bounded by whatever is parsed."
    targets: ["COD-net-miniscript-descriptor-mr-satisfy"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The satisfying routine for mr() descriptors first collects every leaf of the tree, each entry carrying the leaf, its depth, its encoded script, its leaf hash and a control block built from its branch. It then asks the satisfier for each leaf's signatures and keeps the witness of least size.

## The issue

This is about the Rust library, not about SHRINCS itself. The collection is complete before the first question reaches the satisfier, so scripts and control blocks are built for leaves that contribute nothing, including every leaf when no signature is available and the call fails. The smallest witness is wanted, so every leaf must be offered to the satisfier; nothing requires its script and control block to exist before its signatures are known.

## Does it matter

The witness chosen is the same either way, so no transaction changes. What changes is the memory and time a caller spends, on a tree it may not control, and on calls that produce no witness. The weight estimate repeats the same collection, so one spend pays for it twice.

## What would fix it

Build the leaves lazily: walk the tree, ask the satisfier first, and encode the script and control block only for the leaves that answer. The order of the walk and the choice of the smallest witness, keeping the first of equal sizes, are unchanged, so the same witness is selected.

## Words I introduce

None: the record uses the names of the pinned sources.

## Detail

Pinned lines: the leaf collection at `src/descriptor/mr.rs` L937-957, the satisfying routine at L1055-1070, and the key size in `src/descriptor/mux.rs` L55. The same collection is called at L961, L999 and L1019 of the first file, which include the weight estimate. The height bound, 128, and the key bound, 999, are the constants at L127-129. Prior record cited in the front matter.
