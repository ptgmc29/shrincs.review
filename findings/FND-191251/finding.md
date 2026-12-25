---
id: FND-191251
type: finding
title: Leaf-0xc2 vectors leave non-index scriptSig empty and the helper misstates it
summary: All 168 entries of pq_script_assets.json have empty scriptSig on every input; the two two-input entries (index 1) fail SIGHASH_SINGLE, so 0xc2 independence from another input's scriptSig is untested. AssetDump and Verify preserve such scriptSig, contrary to the script_assets.py comment.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-148290
lease: LSE-222663
finding_type: vector-gap
claim: At bitcoin-hashstone/bitcoin PR 6 commit 99618baa and PR 7 commit b469e9c9, whose src/test/data/pq_script_assets.json is blob bbd10b27, all 168 entries have empty scriptSig on every input; the only two two-input entries (index 1, lines 62-83 and 6741-6762) fail on SIGHASH_SINGLE without an output at that index before hashing, so no stored vector tests leaf-0xc2 signature-message independence from another input's scriptSig, and the 200-entry bip-tapscript-c2/test-vectors.json is the same. AssetDump.add and the script-asset test C++ source's Verify both preserve another input's scriptSig from the transaction, contradicting script_assets.py lines 32-34, which says only the indexed input's scriptSig is recorded and other inputs have none.
targets:
- COD-hashstone-pr6-shared-vectors
- COD-hashstone-pr7-tapscript-c2
- SPC-hashstone-tapscript-c2
claimed_severity: informational
assumptions:
- Evaluation assumes bitcoin-hashstone/bips PR 4, bitcoin-hashstone/bitcoin PR 6 and PR 7 are merged together, as the task scope states; the shared pq_script_assets.json is the same blob bbd10b27 at both commits.
- All cited blobs were checked with git hash-object at the pinned checkouts.
- Only the pinned test framework's Python serializer and AssetDump.add were executed, in a synthetic round-trip; no node or C++ test was built or run.
evidence: 'Blobs: pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44 (identical at PR 6 99618baa and PR 7 b469e9c9), script_assets.py 7b5e89f587166e6d18f88e87361232c4c09f8173, the script-asset test C++ source (src/test/pq_script_assets_tests) be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c, the interpreter C++ source (src/script/interpreter) 49112ff94aa1f95e4c4afdda35a0b3d1d7162330, feature_tapscript_c2.py 7663202485a39eaaca42a053ce382aa869c32def, bip-tapscript-c2.md 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59, bip-tapscript-c2/test-vectors.json 0a57e3e2c891f327d31691cf13b0a9de43875a3f. check_scriptsig.py parses every transaction in pq_script_assets.json (168 rows) and bip-tapscript-c2/test-vectors.json (200 rows) and reports input counts, per-input scriptSig lengths, index and prevout witness version. Result: pq_script_assets.json input counts {1:166, 2:2}, index counts {0:166, 1:2}, 168/168 rows have all input scriptSigs empty, 0 rows with any nonempty scriptSig, 0 rows with nonempty
  non-index scriptSig. The two two-input rows are entry 4 (lines 62-83, comment c2/single: SIGHASH_SINGLE without an output at its index, index 1, both prevouts P2TR, requires TAPSCRIPT_C2, failure Invalid SHRINCS signature hash type) and entry 133 (lines 6741-6762, comment p521/tapscript: SIGHASH_SINGLE without an output at its index, index 1, both prevouts P2TR, requires TAPSCRIPT_C2, failure Invalid P-521 signature hash type); both have scriptSig lengths [0,0]. The BIPs vector file has input counts {1:198, 2:2}, index counts {0:198, 1:2}, 200/200 rows with all scriptSigs empty; its two two-input rows are entries 4 and 108, the same two failure cases. feature_tapscript_c2.py lines 202-214 build the only two-input spend as CTxIn(u0), CTxIn(u1) with default empty scriptSig, and a grep of the pinned feature tests finds no non-empty scriptSig assignment. script_assets.py lines 38-42 record tx.vin[index].scriptSig and tx.serialize_without_witness(); a synthetic AssetDump.add round-trip with
  index 1 and input 0 scriptSig 0x5152 dumped tx input scriptSigs [''5152'', ''''] and spend scriptSig '''', so a non-index scriptSig is retained in tx. the script-asset test C++ source lines 52-57 reset only mtx.vin[idx].scriptSig and set only mtx.vin[idx].scriptWitness, leaving other inputs'' scriptSigs from the deserialized transaction untouched. the interpreter C++ source SignatureHashSchnorr lines 1625-1687 hashes version, locktime, prevout/amount/script/sequence hashes, output hash, input index, annex hash, single-output hash, tapleaf hash, key version and codeseparator position; it never reads scriptSig. Commands: git hash-object on the pinned files; PYTHONDONTWRITEBYTECODE=1 python3 check_scriptsig.py (output saved in scriptsig_census.txt). Full working notes in report.md.'
finder_confidence: 0.95
prior_art: GRV-121311 decoded all 168 pq_script_assets.json rows and checked exact hex/trailing bytes, noting only in passing that a malformed scriptSig becomes an empty item; it did not census per-input scriptSig lengths or two-input entries. GRV-122045 checked non-index witnesses and recorded the same two two-input P2TR rows while leaving scriptSig out of its question. GRV-121686 noted that AssetDump records only the indexed input's witness and serialized transactions without witnesses, for a mixed-witness-version question. FND-187245 recorded the index distribution (166 index 0, 2 index 1) and two-input lengths. GRV-120529 observed in passing that all 168 scriptSigs are empty while asking about non-empty scriptSig at the checked input on P2MR spends. None checks whether AssetDump.add and Verify consistently preserve non-index scriptSig, whether all stored rows leave it empty, or whether a stored vector pins leaf-0xc2 signature-message independence from another input's scriptSig. This
  check adds the per-input scriptSig census, the two multi-input rows' failure-before-hashing fact, the synthetic round-trip, and the contradiction with script_assets.py lines 32-34.
follow_ups:
- title: Does any pinned test verify a valid leaf-0xc2 signature on a two-input transaction?
  question: At bitcoin-hashstone/bitcoin b469e9c9, src/test/data/pq_script_assets.json (lines 62-83 and 6741-6762) and bip-tapscript-c2/test-vectors.json have only two two-input entries, both failing SIGHASH_SINGLE without an output at the checked index; do any pinned functional or unit tests, such as test/functional/feature_tapscript_c2.py or test/functional/feature_p2mr.py, verify a valid leaf-0xc2 signature in a transaction with two or more inputs?
  why: An accepted two-input signature would exercise the multi-input prevout, amount, spent-script and sequence hashes in the signature message, whereas the two stored two-input entries fail before any signature message is hashed.
  targets:
  - COD-hashstone-pr6-shared-vectors
  - COD-hashstone-pr7-tapscript-c2
  severity_guess: informational
  suggested_kind: lead-research
- title: Does any pinned test put a non-empty scriptSig beside a leaf-0xc2 input?
  question: At bitcoin-hashstone/bitcoin b469e9c9, do any pinned functional or unit tests build a transaction where one input carries a non-empty scriptSig and another input executes a leaf-0xc2 script, and check that the leaf-0xc2 signature still verifies?
  why: All stored script-asset entries have empty scriptSig on every input, so no stored vector would notice an implementation that included another input's scriptSig in the leaf-0xc2 signature message; a covering test would close that gap.
  targets:
  - COD-hashstone-pr7-tapscript-c2
  - SPC-hashstone-tapscript-c2
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1-7490
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L1-L7490
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 62-83
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L62-L83
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 6741-6762
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L6741-L6762
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/test_framework/script_assets.py
  blob: 7b5e89f587166e6d18f88e87361232c4c09f8173
  lines: 31-54
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script_assets.py#L31-L54
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 173-214
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L173-L214
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 225-240
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L225-L240
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 493-499
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L493-L499
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 1-202
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L1-L202
links:
- type: about
  target: COD-hashstone-pr6-shared-vectors
- type: cites
  target: GRV-121311
- type: cites
  target: GRV-122045
- type: cites
  target: GRV-121686
- type: cites
  target: FND-187245
- type: cites
  target: GRV-120529
---

# Leaf-0xc2 vectors leave non-index scriptSig empty and the helper misstates it

## What the text says

bip-tapscript-c2.md, lines 225-240, defines the leaf-0xc2 signature message from transaction fields and leaf data, not scriptSig; lines 493-499 describe each entry as a witness-free transaction, an index, and that input's scriptSig and witness. script_assets.py, lines 31-34, says only the indexed input's scriptSig is recorded because witnesses are dropped, so other inputs have none.

## The issue

This concerns the node's test vectors and AssetDump, not SHRINCS itself. script_assets.py, lines 31-54, serializes every input's scriptSig, and the script-asset test C++ source, lines 49-63, replaces only the indexed input's scriptSig, so both preserve another input's scriptSig alike, contrary to lines 32-34. Yet all 168 entries of pq_script_assets.json have empty scriptSig on every input. Its only two two-input entries, lines 62-83 and 6741-6762, have index 1, P2TR prevouts, and SIGHASH_SINGLE without an output at that index, so they fail before hashing a signature message. No stored entry carries a non-empty scriptSig on another input.

## Does it matter

No current signature message reads scriptSig. A verifier changed to hash another input's scriptSig into the signature message, or a harness clearing or copying the wrong input's scriptSig, would pass every stored entry, which could change acceptance of a transaction mixing a legacy input with a leaf-0xc2 input.

## What would fix it

Add a two-input entry whose other input carries a non-empty scriptSig and whose indexed input is a valid leaf-0xc2 spend, and correct script_assets.py, lines 32-34, to say serialization keeps every input's scriptSig and drops only witnesses.

## Words I introduce

None.

# LSE-222663 working notes: non-idx scriptSig in AssetDump.add and pq_script_assets_tests (C++)

Task TASK-148290, baseline R4. Question: Do `AssetDump.add` and `pq_script_assets_tests (C++)` preserve non-idx scriptSig data consistently, and does `pq_script_assets.json` include multi-input spends with non-empty non-idx scriptSigs to confirm Tapscript 0xc2 sighash independence?

## Result

Outcome: **finding** (`vector-gap`, informational), with a contradictory docstring in `script_assets.py`.

### What holds

- `test/functional/test_framework/script_assets.py` lines 31-54 (`AssetDump.add`):
  - line 39 records the selected input's `scriptSig` and witness in the `success`/`failure` object.
  - line 41 stores `tx.serialize_without_witness().hex()`. Serialization keeps every input's `scriptSig` and drops witnesses only. A synthetic round-trip using the pinned test framework confirmed this: with `index=1` and input 0 `scriptSig = 0x5152`, the dumped `tx` decodes to input scriptSigs `['5152', '']`, while `success.scriptSig` is empty. So a non-index scriptSig is preserved in `tx`.
  - Lines 32-34 say: "Only that input's scriptSig and witness are recorded: tx is serialized without witnesses, so any other input has none". That is false about the format: all inputs' scriptSigs are serialized if present, and only witnesses are dropped. The "any other input has none" fact is true today only because the callers' transactions have empty scriptSigs on other inputs.
- `src/test/pq_script_assets_tests (C++)` lines 49-63 (`Verify`):
  - line 52 clears only `mtx.vin[idx].scriptSig`, then lines 53-54 set it from `spend["scriptSig"]`.
  - line 57 sets only `mtx.vin[idx].scriptWitness`.
  - All other inputs' `scriptSig` fields from the deserialized `tx` are left untouched.
  - Therefore `AssetDump.add` and `Verify` behave consistently with respect to non-index scriptSig: both preserve it from `tx`. They do not match the helper's comment.
- `src/script/interpreter (C++)` lines 1625-1687 (`SignatureHashSchnorr`): the leaf-0xc2 signature message hashes version, locktime, hash type, prevouts, spent amounts, spent scripts, sequences, outputs, input index, annex hash, single-output hash, tapleaf hash, key version and codeseparator position. It never reads `scriptSig`, so today's implementation is independent of non-index scriptSig. `bip-tapscript-c2.md` lines 225-240 defines the same message by reference to BIP342/BIP341 and lists the leaf-specific values.

### What does not hold / coverage gap

- All 168 entries of `src/test/data/pq_script_assets.json` (blob `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44`, identical at PR 6 `99618baa` and PR 7 `b469e9c9`) have empty `scriptSig` on **every** input.
- Input counts: 166 one-input rows, 2 two-input rows. Index distribution: 166 index 0, 2 index 1.
- The only two two-input rows are:
  - entry 4, JSON lines 62-83, comment `c2/single: SIGHASH_SINGLE without an output at its index`, index 1, both prevouts P2TR, `requires: ["TAPSCRIPT_C2"]`, failure `Invalid SHRINCS signature hash type`, scriptSig lengths `[0,0]`.
  - entry 133, JSON lines 6741-6762, comment `p521/tapscript: SIGHASH_SINGLE without an output at its index`, index 1, both prevouts P2TR, `requires: ["TAPSCRIPT_C2"]`, failure `Invalid P-521 signature hash type`, scriptSig lengths `[0,0]`.
- Both two-input rows fail because `SignatureHashSchnorr` reaches `output_type == SIGHASH_SINGLE` with `in_pos >= vout.size()` and returns false at interpreter (C++) line 1668 before computing a hash. So neither stored two-input row reaches an accepted signature message on the multi-input path.
- The 200-entry `bip-tapscript-c2/test-vectors.json` (blob `0a57e3e2c891f327d31691cf13b0a9de43875a3f`) is the same: 198 one-input rows, two two-input rows (entries 4 and 108, same two failure cases), 200/200 with all input scriptSigs empty, 0 nonempty non-index scriptSigs.
- `test/functional/feature_tapscript_c2.py` lines 202-214 build the only two-input spend as `CTxIn(u0), CTxIn(u1)`, both with default empty scriptSig; lines 173-178 build single-input spends. Grep of the pinned feature tests found no non-empty `scriptSig` assignment.
- Consequence: no stored vector pins independence of the leaf-0xc2 signature message from another input's scriptSig. A verifier that hashed another input's scriptSig into the message, or a harness that cleared/copied the wrong input's scriptSig, would pass every stored entry. That could change acceptance of a transaction with a legacy input (non-empty scriptSig) beside a leaf-0xc2 input.
- The misleading `script_assets.py` lines 32-34 comment explains why no such row exists in the corpus and contradicts the actual preservation behaviour.

## Checks run and scripts

- `check_scriptsig.py` (stdlib Python; imports pinned `test_framework.messages`, `script`, `script_assets` with `PYTHONDONTWRITEBYTECODE=1`):
  - parses all transactions as no-witness serializations, reports input counts, per-input scriptSig lengths, index distribution, prevout witness versions, multi-input rows and non-empty non-index scriptSigs for `pq_script_assets.json` (PR 6 and PR 7) and `bip-tapscript-c2/test-vectors.json`;
  - runs a synthetic `AssetDump.add` round-trip with input 0 scriptSig `0x5152` and `index=1`;
  - models the index-only reset in `Verify`.
  - Output saved in `scriptsig_census.txt`. Command: `PYTHONDONTWRITEBYTECODE=1 python3 check_scriptsig.py`.
- `git hash-object` on the pinned files confirmed blobs:
  - `pq_script_assets.json` `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` at both PR 6 and PR 7;
  - `script_assets.py` `7b5e89f587166e6d18f88e87361232c4c09f8173`;
  - `pq_script_assets_tests (C++)` `be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c`;
  - `interpreter (C++)` `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` (PR 7);
  - `feature_tapscript_c2.py` `7663202485a39eaaca42a053ce382aa869c32def`;
  - `bip-tapscript-c2.md` `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59`;
  - `bip-tapscript-c2/test-vectors.json` `0a57e3e2c891f327d31691cf13b0a9de43875a3f`.

## Boundary and notes

- No node/C++ test was built or run. The Python test-framework serializer was executed only in the synthetic round-trip. The pinned `messages.py` definition of `serialize_without_witness` (lines 649-655) is present in the pin checkout but not enumerated in `sources.txt`; its behaviour was confirmed by the round-trip and matches the lead's premise.
- The outer `grpcio`/node paths and interop consumers were not exercised.
- Prior records read include all six records in `context/records/` plus the prior-list records: FND-186486, FND-186766, FND-186992, FND-187235, FND-187264, FND-187423, GRV-121311, GRV-121631, GRV-122236, GRV-122418, GRV-122874, and additional relevant records GRV-122045, GRV-121686, GRV-120529, FND-187245, FND-188563, FND-189908.
- Closest existing record: GRV-121311 decoded all 168 rows and checked hex/trailing bytes but did not census per-input scriptSig or two-input entries; GRV-122045 checked non-index witnesses and noted the same two two-input P2TR rows while excluding scriptSig; FND-187245 noted the index distribution; GRV-120529 noted in passing that all 168 scriptSigs are empty for a different question (non-empty scriptSig at the checked P2MR input). None answers the non-index scriptSig preservation or independence question.

## Reusable fact table

| corpus | rows | input counts | index counts | rows all scriptSig empty | multi-input rows | nonempty non-index scriptSig |
|---|---:|---|---|---:|---|---:|
| PR 6/7 `pq_script_assets.json` | 168 | 166 one-input, 2 two-input | 166 index 0, 2 index 1 | 168 | 4 and 133, both index 1, both P2TR, both SIGHASH_SINGLE-without-output failure | 0 |
| BIPs `bip-tapscript-c2/test-vectors.json` | 200 | 198 one-input, 2 two-input | 198 index 0, 2 index 1 | 200 | 4 and 108, same two failure cases | 0 |


## Script check_scriptsig.py

```python
#!/usr/bin/env python3
"""Census of input scriptSigs in the pinned script-asset corpora and a
synthetic AssetDump.add round-trip showing non-index scriptSig handling.

Reads only pinned files under /data/pins and writes nothing there.
"""
import hashlib, json, sys, os

PR6 = 'pins/bitcoin-hashstone--bitcoin-99618baa373ec6071356d464ae70a91950b965db'
PR7 = 'pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0'
BIPS = 'pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52'

def git_blob_sha(path):
    b = open(path, 'rb').read()
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def read_varint(b, off):
    x = b[off]
    if x < 0xfd: return x, off + 1
    if x == 0xfd: return int.from_bytes(b[off+1:off+3], 'little'), off + 3
    if x == 0xfe: return int.from_bytes(b[off+1:off+5], 'little'), off + 5
    return int.from_bytes(b[off+1:off+9], 'little'), off + 9

def parse_tx_no_witness(hexstr):
    b = bytes.fromhex(hexstr)
    off = 0
    ver = int.from_bytes(b[off:off+4], 'little'); off += 4
    nin, off = read_varint(b, off)
    ins = []
    for _ in range(nin):
        prev = b[off:off+36]; off += 36
        slen, off = read_varint(b, off)
        ss = b[off:off+slen]; off += slen
        seq = b[off:off+4]; off += 4
        ins.append({'prevout': prev.hex(), 'scriptSig': ss})
    nout, off = read_varint(b, off)
    for _ in range(nout):
        off += 8
        slen, off = read_varint(b, off)
        off += slen
    lock = b[off:off+4]; off += 4
    assert off == len(b), (off, len(b))
    return ver, ins

def witness_version(txout_hex):
    b = bytes.fromhex(txout_hex)
    off = 8
    slen, off = read_varint(b, off)
    spk = b[off:off+slen]
    if len(spk) == 34 and spk[0] == 0x51 and spk[1] == 0x20: return 'P2TR-v1'
    if len(spk) == 34 and spk[0] == 0x52 and spk[1] == 0x20: return 'P2MR-v2'
    if len(spk) == 22 and spk[0] == 0x00 and spk[1] == 0x14: return 'P2WPKH-v0'
    if len(spk) == 34 and spk[0] == 0x00 and spk[1] == 0x20: return 'P2WSH-v0'
    return 'other'

def census(label, path):
    rows = json.load(open(path))
    print(f'== {label}')
    print('path', path)
    print('blob', git_blob_sha(path), 'rows', len(rows))
    multi = []
    any_nonempty = []
    nonidx_nonempty = []
    all_ss_empty = 0
    input_counts = {}
    idx_counts = {}
    for i, e in enumerate(rows):
        ver, ins = parse_tx_no_witness(e['tx'])
        idx = e['index']
        assert idx < len(ins) and len(ins) == len(e['prevouts'])
        input_counts[len(ins)] = input_counts.get(len(ins), 0) + 1
        idx_counts[idx] = idx_counts.get(idx, 0) + 1
        lens = [len(x['scriptSig']) for x in ins]
        if all(l == 0 for l in lens): all_ss_empty += 1
        if any(l for l in lens):
            any_nonempty.append((i, e['comment'], idx, lens))
        if len(ins) > 1:
            multi.append({
                'entry': i, 'comment': e['comment'], 'index': idx,
                'inputs': len(ins), 'scriptSig_lens': lens,
                'prevouts': [witness_version(p) for p in e['prevouts']],
                'requires': e['requires'],
                'outcome': 'success' if 'success' in e else 'failure',
                'error': e.get('error'),
            })
            if any(lens[j] for j in range(len(ins)) if j != idx):
                nonidx_nonempty.append(i)
    print('input counts', input_counts, 'index counts', idx_counts)
    print('rows with all input scriptSigs empty', all_ss_empty, '/', len(rows))
    print('rows with any nonempty input scriptSig', len(any_nonempty))
    for r in any_nonempty[:10]: print('  ', r)
    print('multi-input rows', len(multi))
    for r in multi: print('  ', r)
    print('multi-input rows with nonempty non-index scriptSig', len(nonidx_nonempty), nonidx_nonempty)
    print('multi-input rows requiring TAPSCRIPT_C2', sum('TAPSCRIPT_C2' in r['requires'] for r in multi))
    return rows

census('PR7 pq_script_assets.json', PR7 + '/src/test/data/pq_script_assets.json')
census('PR6 pq_script_assets.json', PR6 + '/src/test/data/pq_script_assets.json')
census('BIPS bip-tapscript-c2/test-vectors.json', BIPS + '/bip-tapscript-c2/test-vectors.json')

# Synthetic round-trip using the pinned test framework's AssetDump.add.
sys.path.insert(0, PR7 + '/test/functional')
from test_framework.messages import CTransaction, CTxIn, CTxOut, COutPoint, CTxInWitness
from test_framework.script import CScript
from test_framework.script_assets import AssetDump

tx = CTransaction()
tx.vin = [CTxIn(COutPoint(1, 0), scriptSig=b'\x51\x52'), CTxIn(COutPoint(2, 0), scriptSig=b'')]
tx.vout = [CTxOut(90000, b'\x51')]
tx.wit.vtxinwit = [CTxInWitness(), CTxInWitness()]
tx.wit.vtxinwit[1].scriptWitness.stack = [b'\xaa\xbb']
prevouts = [CTxOut(100000, b'\x51'), CTxOut(100000, b'\x51')]
dump = AssetDump(None)
dump.add(tx, prevouts, 1, 'FLAGS', 'synthetic non-idx scriptSig', None, [])
entry = dump.entries[0]
ver, ins = parse_tx_no_witness(entry['tx'])
print('== synthetic AssetDump.add (index=1)')
print('dumped tx input scriptSigs', [x['scriptSig'].hex() for x in ins])
print('dumped spend scriptSig', entry['success']['scriptSig'])
print('dumped witness', entry['success']['witness'])
assert ins[0]['scriptSig'] == b'\x51\x52'
assert ins[1]['scriptSig'] == b''
assert entry['success']['scriptSig'] == ''
# Model Verify lines 52-54 on this row: reset only vin[idx].scriptSig, set from spend.
mtx_ins = [bytearray(x['scriptSig']) for x in ins]
idx = 1
mtx_ins[idx] = bytearray(bytes.fromhex(entry['success']['scriptSig']))
print('after Verify-style idx-only reset, non-idx scriptSig', bytes(mtx_ins[0]).hex())
assert bytes(mtx_ins[0]) == b'\x51\x52'
```
