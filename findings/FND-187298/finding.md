---
id: "FND-187298"
type: "finding"
title: "pq_script_assets.json annex vectors omit P2MR leaf 0xc2, 1-item 0x50 and >520B cases"
summary: "All 168 entries classified: leaf-0xc2 annexes only on P2TR (161-164, P-521 key, 40-41 B; 165 absent annex), none on P2MR (100-110 annex-free), no 1-item 0x50 witness, no annex over 41 B, and no P2TR key-path entry."
authors: [181161977]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents:
    - model: "gpt-6.3-astra"
      tool: "codex"
      role: "crosscheck"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-148546"
lease: "LSE-217706"
finding_type: "vector-gap"
targets:
  - "COD-hashstone-pr6-shared-vectors"
  - "SPC-hashstone-tapscript-c2"
  - "COD-hashstone-pr7-tapscript-c2"
claimed_severity: "informational"
severity_argument: >-
  Informational under policy/severity.yaml severity-4: a concrete, actionable
  test-coverage defect in a pinned baseline implementation that leaves specified
  annex requirements untested. The pinned interpreter is correct at these
  boundaries (no deviation, no security or interoperability defect today); four
  concrete wrong implementations pass all 168 entries and fail only on edge
  cases stated by BIP 360 and bip-tapscript-c2.md.
claim: >-
  At bitcoin-hashstone/bitcoin PR 6 commit 99618baa373e
  (PIN-EXT-ext-hashstone-crypto), src/test/data/pq_script_assets.json
  (blob bbd10b27dfb115ee1d99ebb7a78e48ca36281e44, 168 entries, same blob at PR 7
  b469e9c9) tests leaf-0xc2 annexes only on P2TR (entries 161-164, P-521 key,
  40-41-byte annex; entry 165 commits to an absent annex) and never on P2MR (all 11 P2MR leaf-0xc2 entries 100-110 are
  annex-free; P2MR annex rows are only 94-95 in leaf 0xc0, 96 in leaf 0xc4, and
  the two-element 0x50 rejection 119). It has no 1-item witness starting 0x50, no
  annex longer than 41 bytes (hence none >520), and no P2TR key-path spend. An
  implementation that caps annex size at 520/6,000 bytes, strips a lone 0x50 item
  as an annex, or mishandles an annex only on a P2MR leaf-0xc2 spend passes every
  entry, while BIP 360 L224-227/239 and bip-tapscript-c2.md L95-103 require the
  annex to be removed before initial-stack size limits and hashed identically for
  P2TR and P2MR 0xc2 leaves (interpreter.cpp L2056-2060, L2131-2148, L2189-2252).
assumptions:
  - "Static reading and own Python classification of the pinned JSON at the pinned commits; no upstream code was built or run."
  - "Output type is read from prevouts[index].scriptPubKey (witness v1 = P2TR, witness v2 = P2MR); leaf version is control[0] & 0xfe; annex is the last item starting 0x50 under the P2TR >=2-element and P2MR >=3-element/two-element rules in interpreter.cpp L2193 and L2225-2237."
evidence: >-
  Pinned files fetched and checked with git hash-object:
  src/test/data/pq_script_assets.json = bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  (PIN-EXT-ext-hashstone-crypto, commit 99618baa373ec6071356d464ae70a91950b965db;
  identical blob at PIN-EXT-ext-hashstone-rest, commit
  b469e9c9409301429f46a1fbeda005df702e7ca0),
  src/test/pq_script_assets_tests.cpp = be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c,
  src/script/interpreter.cpp = 49112ff94aa1f95e4c4afdda35a0b3d1d7162330,
  src/script/script.h = 9d407e51e512387b7d75fb900999019b4e401f04,
  src/script/interpreter.h = f4d6ea0391e301f09bc3eb04680e8da3b3a525ab,
  test/functional/feature_p2mr.py = c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0,
  test/functional/feature_p521_tapscript.py = 1c7121fdd89c2baf8be839a70de4957ffcd21a39,
  bip-0360.mediawiki = 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b,
  bip-tapscript-c2.md = 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59.
  Own Python audit (evidence/audit_annex.py, run twice with identical output in
  evidence/audit_annex.out): 168 entries = 132 v1 (125 leaf 0xc2, 6 0xc0, 1 0xc4)
  + 36 v2 (17 0xc0, 11 0xc2, 4 0xc4, plus 4 short entries). Recognized annexes: 7
  entries total (94, 95 leaf 0xc0 len 1; 96 leaf 0xc4 len 2; 161 len 41; 162 len
  40; 163 len 41; 164 len 41). Max annex length 41. Entry 119 is the only
  trailing-0x50 row not stripped (P2MR two-element rejection). No 1-item 0x50
  witness (only 1-item entry is 118, 65-byte item starting 0xc5). P2MR leaf-0xc2
  entries 100-110 have no annex. No P2TR key-path entry exists. Producer mapping:
  feature_p521_tapscript.py L63 fixes ANNEX = 0x50 || 40 zero bytes and L304-315
  emits entries 161-165 (161-164 with annex, 165 signing over an absent annex);
  feature_p2mr.py L203-209 emits only secp (0xc0) and future (0xc4) annex rows
  94-96, L244-249 emits the short rows 117-120, L304-317 emits the annex-free
  P2MR leaf-0xc2 rows 100-105, and L336-369 emits P2MR leaf-0xc2 rows 106-110.
  The interpreter pops and hashes the annex before ExecuteTapleaf (L2195-2197,
  L2231-2233), computes validation weight from the whole witness (L2145), calls
  ExecuteTapleaf with control[0] & TAPROOT_LEAF_MASK (L2220, L2251) where L2136-2139
  selects SigVersion::TAPSCRIPT_C2 for leaf version 0xc2, and checks initial-stack
  element sizes only on the remaining stack (L2056-2060, 520 in script.h L34;
  6,000 in script.h L88, interpreter.h L222). pq_script_assets_tests.cpp L75-122
  replays all 168 entries (no row is skipped).
finder_confidence: 0.95
prior_art: >-
  GRV-119733 counted witness and leaf versions in pq_script_assets.json and
  test-vectors.json and did not classify annexes. GRV-119762 checked that a 0xc2
  leaf receives the same annex state in P2TR and P2MR and noted that the 16 P2MR
  rows of test-vectors.json carry no annex, but did not audit the 168
  pq_script_assets.json entries; its follow-up asked whether any vector spends a
  0xc2 leaf with an annex through P2MR. GRV-119874 and GRV-119981 settled the
  two-element P2MR 0x50 rejection and empty control block already present as
  entries 119 and 120. GRV-119893/GRV-119950 showed both routes reach
  ExecuteTapleaf. FND-186819 reported a related informational vector gap in the
  same file for OP_CODESEPARATOR position 0, a different rule. This finding
  extends the census to all annex boundaries in pq_script_assets.json, showing
  P2MR leaf-0xc2 annex, 1-item 0x50, >520-byte annex and P2TR key-path coverage
  are absent. MCP duplicate_check on the title returned false.
links:
  - type: "about"
    target: "COD-hashstone-pr6-shared-vectors"
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "about"
    target: "COD-hashstone-pr7-tapscript-c2"
  - type: "cites"
    target: "GRV-119733"
    note: "Prior census of witness and leaf versions in the two vector files; this finding classifies annexes in pq_script_assets.json."
  - type: "cites"
    target: "GRV-119762"
    note: "Settled annex state for c2 leaves and noted annex-free P2MR rows in test-vectors.json; this finding audits the 168 pq_script_assets.json entries and the missing size/one-item cases."
  - type: "cites"
    target: "FND-186819"
    note: "Related informational vector-gap finding for OP_CODESEPARATOR position coverage in the same artifacts."
follow_ups:
  - title: "Do any leaf 0xc2 annex vectors cover non-default SIGHASH types?"
    question: "In pq_script_assets.json, all four annex entries (161-164) use 132-byte P-521 signatures with no hash type byte (default sighash). Do any pinned vectors or functional tests combine a trailing 0x50 annex in a leaf 0xc2 spend with SIGHASH_ALL, SIGHASH_NONE, SIGHASH_SINGLE or SIGHASH_ANYONECANPAY, where the annex hash still enters the common signature message?"
    why: "An implementation that appends the annex hash only for SIGHASH_DEFAULT, or that mishandles the spend_type low bit for non-default hash types, would pass all existing annex vectors while disagreeing on other valid 0xc2 spends."
    targets: ["SPC-hashstone-tapscript-c2", "COD-hashstone-pr6-shared-vectors", "COD-hashstone-pr7-tapscript-c2"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do leaf 0xc2 vectors combine a trailing 0x50 annex with OP_SUCCESSx?"
    question: "In pq_script_assets.json and bip-tapscript-c2/test-vectors.json, OP_SUCCESSx entries (such as 73, 74 and 82) carry no annex, and every annex entry has an executable script. Does any pinned vector or functional test place an OP_SUCCESSx in a leaf 0xc2 script whose witness also carries a 0x50 annex, where the success scan must run after annex parsing and bypass all signature and weight checks?"
    why: "A verifier that checks annex size, weight or signature rules before the OP_SUCCESSx scan, or rejects an annex on the success path, would pass all existing vectors while disagreeing with consensus on a spend whose script is OP_SUCCESSx."
    targets: ["SPC-hashstone-tapscript-c2", "COD-hashstone-pr7-tapscript-c2"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
pins:
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "2952-3014"
    symbol: "p2mr/secp and p2mr/future annex entries 94-96 (leaf 0xc0, 0xc4)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L2952-L3014"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "3080-3317"
    symbol: "p2mr leaf-0xc2 entries 100-110 (no annex)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L3080-L3317"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "6477-6496"
    symbol: "entry 119 p2mr/short two elements, the last an annex"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L6477-L6496"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "7343-7449"
    symbol: "p521/tapscript entries 161-165 (P2TR leaf 0xc2 annex rows 161-164; 165 absent annex)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L7343-L7449"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    blob: "be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c"
    lines: "75-122"
    symbol: "pq_script_assets loop over all entries"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L75-L122"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2056-2060"
    symbol: "ExecuteWitnessScript initial-stack element-size check"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2056-L2060"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2131-2148"
    symbol: "ExecuteTapleaf leaf-version dispatch and validation weight"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2131-L2148"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2189-2252"
    symbol: "VerifyWitnessProgram P2TR/P2MR annex branches and dispatch"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2189-L2252"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/script.h"
    blob: "9d407e51e512387b7d75fb900999019b4e401f04"
    lines: "61-64"
    symbol: "ANNEX_TAG and >=2-element annex comment"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.h#L61-L64"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/script.h"
    blob: "9d407e51e512387b7d75fb900999019b4e401f04"
    lines: "33-34"
    symbol: "MAX_SCRIPT_ELEMENT_SIZE = 520"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.h#L33-L34"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/script.h"
    blob: "9d407e51e512387b7d75fb900999019b4e401f04"
    lines: "85-88"
    symbol: "MAX_TAPSCRIPT_C2_ELEMENT_SIZE = 6000"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.h#L85-L88"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.h"
    blob: "f4d6ea0391e301f09bc3eb04680e8da3b3a525ab"
    lines: "218-222"
    symbol: "MaxScriptElementSize"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.h#L218-L222"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "203-209"
    symbol: "P2MR annex attempts on secp (0xc0) and future (0xc4)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L203-L209"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "244-249"
    symbol: "P2MR short-witness cases including two-element 0x50"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L244-L249"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "304-317"
    symbol: "P2MR leaf-0xc2 SHRINCS and c2_drop entries 100-105 without annex"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L304-L317"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "336-369"
    symbol: "P2MR leaf-0xc2 P-521 entries 106-110 without annex"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L336-L369"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p521_tapscript.py"
    blob: "1c7121fdd89c2baf8be839a70de4957ffcd21a39"
    lines: "63"
    symbol: "ANNEX constant 41 bytes"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L63-L63"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p521_tapscript.py"
    blob: "1c7121fdd89c2baf8be839a70de4957ffcd21a39"
    lines: "304-315"
    symbol: "P-521 leaf-0xc2 annex cases emitting entries 161-165 (161-164 annex, 165 absent annex)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L304-L315"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-0360.mediawiki"
    blob: "7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b"
    lines: "224-239"
    symbol: "P2MR annex rule and initial stack excluding annex"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L224-L239"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "95-103"
    symbol: "0xc2 applies to Taproot script path and P2MR; initial stack excludes annex"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L95-L103"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "507-518"
    symbol: "vector group descriptions: annexes only in the p521/ group"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L507-L518"
---

## What the text says

BIP 360 (lines 224-227) treats a last item starting with 0x50 as an annex when three elements exist; a two-element witness ending in 0x50 fails. The leaf-version 0xc2 specification (lines 95-103) covers both Taproot script-path and P2MR spends and excludes the annex from the initial stack. The node removes the annex before initial-stack size checks (interpreter.cpp lines 2056-2060, 2193-2197, 2227-2233) and dispatches both through ExecuteTapleaf (lines 2131-2148, 2220, 2251).

## The issue

The 168-entry vector file has leaf-version 0xc2 annex rows only for Taproot outputs: entries 161-164 use a P-521 key and 40- or 41-byte annexes; entry 165 omits the annex. All 11 P2MR leaf-version 0xc2 entries (100-110) have no annex; P2MR annex rows cover only leaf versions 0xc0 and 0xc4 (94-96) and the two-element failure (119). No entry has a one-item witness starting 0x50 or an annex longer than 41 bytes.

## Does it matter

The annex is excluded from the initial stack and from the 520-byte and 6,000-byte element limits, and a lone 0x50 item is not an annex. An implementation that caps annex size, strips a lone 0x50 item, or mishandles an annex on a P2MR leaf-version 0xc2 spend passes every vector while disagreeing on edge-case validity. The node is correct; coverage is untested.

## What would fix it

Add vectors for a P2MR 0xc2 spend with a 0x50 annex (valid, and one omitting it); a one-item witness starting 0x50; a consensus-valid annex over 520 bytes (and over 6,000 for leaf version 0xc2); and a Taproot key-path spend whose signature starts with 0x50 or carries an annex.

## Words I introduce

- **leaf-0xc2**: shorthand for a script leaf whose masked control byte is 0xc2.
- **annex-boundary vector**: a test vector for a witness whose trailing 0x50 item tests the presence, size or removal rule.

## Technical details

Coverage of annexes in `src/test/data/pq_script_assets.json` at
`PIN-EXT-ext-hashstone-crypto` (commit 99618baa373ec6071356d464ae70a91950b965db, blob
`bbd10b27dfb115ee1d99ebb7a78e48ca36281e44`, identical to `PIN-EXT-ext-hashstone-rest` at
b469e9c9). Output type and leaf version come from `prevouts[index].scriptPubKey` and
`control[0] & 0xfe`; annex presence follows `interpreter.cpp` L2193 (P2TR needs at least two
witness elements) and L2225-2237 (P2MR fails on two elements ending in 0x50, strips the annex
only at three or more).

| group / boundary | entries (0-based) | what is present / missing |
|---|---|---|
| P2TR leaf-0xc2 annex | 161 (41 B), 162 (40 B), 163 (41 B), 164 (41 B); 165 (no annex) | present; P-521 key only, default sighash, 40-41 B; 165 signs over an absent annex |
| P2MR leaf-0xc2 annex | 100-110 (11 entries) | absent: every P2MR leaf-0xc2 witness ends in a control block with no trailing 0x50 item |
| P2MR annex in other leaves | 94, 95 (leaf 0xc0, 1 B); 96 (leaf 0xc4, 2 B) | present; proves only general P2MR annex stripping/hashing |
| P2MR two-element 0x50 failure | 119 | present; fails before leaf parsing |
| one-item 0x50 witness | none | absent; only one-item entry is 118 (P2MR, 65-byte item starting 0xc5) |
| annex > 41 B / > 520 B | none | absent; max annex length is 41 B |
| P2TR key-path spend | none | absent; all 132 P2TR entries are script-path spends |

### Wrong implementations that pass all 168 entries

1. Apply the initial-stack limit to the annex itself (520 B in leaf 0xc0, 6,000 B in leaf
   0xc2). Every entry has annex length at most 41 B, so it passes, but it would reject a
   consensus-valid spend with a 521 B annex under the 520 B limit, or a 6,001 B annex under
   the 6,000 B limit, because the annex is popped before the loop at `interpreter.cpp`
   L2056-2060 and excluded from the initial stack (BIP 360 L226, L239; bip-tapscript-c2.md
   L100-103).
2. Drop the `stack.size() >= 2` guard at L2193 and treat a lone witness item starting 0x50 as
   an annex. No entry has a one-item 0x50 witness, so it passes, but a valid 64/65-byte P2TR
   key-path Schnorr signature beginning with 0x50 would be stripped and rejected.
3. Ignore annex handling only on the P2MR leaf-0xc2 path (for example, do not store
   `m_annex_present` when the leaf version is 0xc2). Entries 94-95 use leaf 0xc0 and entry 96
   uses leaf 0xc4; entries 100-110 have no annex, so it passes while disagreeing on a P2MR
   leaf-0xc2 annex spend.
4. Omit or mis-hash annexes for P2TR key-path spends, or treat a key-path witness with an
   annex as a script-path spend; every P2TR entry is script-path and none carries a key-path
   annex, so all 168 entries pass.

### Producer and consumer path

- `pq_script_assets_tests.cpp` L75-122 reads all entries; no row is skipped.
- `feature_p521_tapscript.py` L63 defines `ANNEX = b"\x50" + bytes(40)` (41 bytes) and
  L304-315 emits entries 161-165 (161-164 with annex, 165 signing over an absent annex); it
  is the only P2TR leaf-0xc2 annex producer.
- `feature_p2mr.py` L203-209 emits P2MR annex attempts only for `secp` (leaf 0xc0) and
  `future` (leaf 0xc4); L244-249 emits the short rows 117-120; L304-317 emits P2MR leaf-0xc2
  rows 100-105 without annex and L336-369 emits rows 106-110.
- `feature_tapscript_c2.py` emits the SHRINCS leaf-0xc2 rows 0-77 and contains no annex case.

### Checks that would fail if the claim were wrong

`evidence/audit_annex.py` parses all 168 entries and asserts the coverage counts in
`evidence/audit_annex.out`: 132 P2TR and 36 P2MR rows, 125 P2TR leaf-0xc2 and 11 P2MR
leaf-0xc2 rows, 7 recognized annex rows with maximum length 41 bytes, no P2MR leaf-0xc2 annex
row, no one-item 0x50 witness and no P2TR key-path row. Any entry added to cover one of the
listed boundaries changes these counts.

## Method

Static reading of pinned files fetched at the pinned commits, git blob hashes checked against
the pin files, and an own Python classification script over the 168 JSON entries (run twice,
identical output). No upstream project code was built or executed. Sample analyses were written
independently by two subagents of the same author model (not listed as distinct subagent
models). Crosscheck by gpt-6.3-astra through Codex was given the survivor claim and evidence: it
answered holds on the coverage census and the code/spec boundaries, and inconclusive on the
severity label only because policy/severity.yaml is outside the pinned sources. It raised two
qualifications: a 521-byte annex tests the 520-byte limit while testing the 6,000-byte c2
limit needs an annex over 6,000 bytes, and entry 119 does pin the two-element rejection. I
checked policy/severity.yaml in the repository (informational row), agreed, and applied both
qualifications.
