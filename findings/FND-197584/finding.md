---
id: FND-197584
type: finding
title: No integration fixture pins decoded type and address of a spent P2MR prevout
summary: The node emits witness_v2_p2mr and a Bech32m address for a spent 32-byte version-2 prevout, but only the decodescript type is asserted. No test checks the full address or exercises the prevout object through getrawtransaction verbosity 2 or getblock verbosity 3.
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
task: TASK-953040
lease: LSE-231198
finding_type: vector-gap
claim: At bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0, no integration fixture asserts that TxToUniv output contains both type witness_v2_p2mr and a Bech32m address for a spent version-2, 32-byte witness program. The only test-tree occurrence of witness_v2_p2mr is feature_p2mr.py:258, which calls decodescript (ScriptToUniv, not TxToUniv) and asserts only the type; no test asserts the address field for any P2MR script, the getblock verbosity 3 prevout assertions at rpc_blockchain.py:676-684 inspect a non-P2MR transaction and only prevout key names, and the P2MR JSON fixture pq_script_assets.json stores raw serialized prevout hex consumed by pq_script_assets_tests for VerifyScript, with no decoded type or address.
targets:
- COD-hashstone-postmerge-core-callers
- COD-hashstone-pr7-policy-deployment
claimed_severity: informational
assumptions:
- The claim covers deterministic in-tree integration tests and JSON fixtures at the named commit; fuzz targets are considered only as non-asserting coverage.
- A JSON fixture for a spent P2MR prevout means an assertion on decoded transaction JSON fields (type and address), not only raw prevout hex or script validation.
- Static source inspection only; contributor code was not built or executed and no RPC was called. The own BIP350 encoder cross-check used only vectors from the pinned tree.
evidence: 'Read the pinned tree at commit b469e9c9409301429f46a1fbeda005df702e7ca0 (PIN-EXT-ext-hashstone-rest): src/rpc/rawtransaction (blob 99bd3d53dcaa91a3995955e45705e059dbcf73a6, lines 85-95, 367-393, 507-517), src/rpc/blockchain (blob 2f255257103e6fd9baa6dc0b15ac54ca318b47c6, lines 265-280), src/addresstype (blob e2aac340b29a05e1b61fc8a00534c39633a5303f, lines 93-98), src/key_io (blob d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e, lines 70-80), src/script/solver (blob cf883f7a0f91f0a81babf2a171e44040fabef0c5, lines 29-33 and 169-173). Ran python3 census.py over the entire pinned test tree: the only occurrence of witness_v2_p2mr in src/test and test is test/functional/feature_p2mr.py:258 (feature_p2mr.py blob c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0, lines 255-259 assert decodescript type and absence of p2sh/segwit only). test/functional/rpc_blockchain.py (blob 9a1cc99ac2a822aa18175b7ddf42fbe59dee5615) lines 676-684 assert only prevout key names for send_self_transfer output and lines 715-720
  exercise verbosity 3; src/test/script_standard_tests (blob 21bd925c6a2c4195981992a9e37a97952735cff4) lines 304-318 check only that the encoded address starts with bc1z; src/test/transaction_tests (blob dd08046e9a5e0212a4dc76c27bac6e1548936b60) lines 1109-1116 check Solver only. src/test/data/pq_script_assets.json (blob bbd10b27dfb115ee1d99ebb7a78e48ca36281e44) has 36 entries with 225220 prevout scripts, but test/functional/test_framework/script_assets.py (blob 7b5e89f587166e6d18f88e87361232c4c09f8173) lines 31-47 dump only raw tx and prevout hex, and src/test/pq_script_assets_tests (blob be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c) lines 75-99 parse CTxOut and call VerifyScript, never TxToUniv. Across all functional tests, the getrawtransaction verbosity 2 calls in rpc_rawtransaction.py (lines 135, 259, 262, 269) use ordinary wallet or coinbase transactions and check hex or fee fields only, not P2MR prevout scripts; getblock verbosity 3 callers (interface_rest.py:444, feature_assumeutxo.py:644)
  do not use P2MR and compare raw hex or coinbase output; fuzz/transaction:94-102 and fuzz/script_format:32-35 call TxToUniv/ScriptToUniv without assertions. Own BIP350 model reproduced both pinned two-byte v2 key_io_valid.json rows (bc1z2rksukkjr8, bc1zmjtqxkzs89); no contributor code ran.'
finder_confidence: 0.97
prior_art: GRV-122501 established that TxToUniv passes spent prevout scripts to ScriptToUniv with address inclusion and that ExtractDestination supports WITNESS_V2_P2MR, and posed this fixture question. GRV-122556 established that the JSON emits both witness_v2_p2mr and the Bech32m address and noted that feature_p2mr.py:258 asserts only the type, but did not enumerate integration fixtures or the spent-prevout path. This check extends those records by censusing the full test tree and JSON fixtures at the pinned commit, showing that no fixture exercises TxToUniv on a P2MR spend or asserts both decoded fields, and by filing the coverage gap. FND-189368 covers descriptor addr() round trips, FND-192602 covers creation RPCs, FND-193864 and FND-194390 cover key I/O vectors, and FND-191803 covers decodepsbt assertions, all distinct from TxToUniv prevout decoding.
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: src/rpc/rawtransaction.cpp
  blob: 99bd3d53dcaa91a3995955e45705e059dbcf73a6
  lines: 85-95
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/rpc/rawtransaction.cpp#L85-L95
- pin: PIN-EXT-ext-hashstone-rest
  path: src/rpc/rawtransaction.cpp
  blob: 99bd3d53dcaa91a3995955e45705e059dbcf73a6
  lines: 367-393
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/rpc/rawtransaction.cpp#L367-L393
- pin: PIN-EXT-ext-hashstone-rest
  path: src/rpc/rawtransaction.cpp
  blob: 99bd3d53dcaa91a3995955e45705e059dbcf73a6
  lines: 507-517
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/rpc/rawtransaction.cpp#L507-L517
- pin: PIN-EXT-ext-hashstone-rest
  path: src/rpc/blockchain.cpp
  blob: 2f255257103e6fd9baa6dc0b15ac54ca318b47c6
  lines: 265-280
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/rpc/blockchain.cpp#L265-L280
- pin: PIN-EXT-ext-hashstone-rest
  path: src/addresstype.cpp
  blob: e2aac340b29a05e1b61fc8a00534c39633a5303f
  lines: 93-98
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/addresstype.cpp#L93-L98
- pin: PIN-EXT-ext-hashstone-rest
  path: src/key_io.cpp
  blob: d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e
  lines: 70-80
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/key_io.cpp#L70-L80
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/solver.cpp
  blob: cf883f7a0f91f0a81babf2a171e44040fabef0c5
  lines: 29-33
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/solver.cpp#L29-L33
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/solver.cpp
  blob: cf883f7a0f91f0a81babf2a171e44040fabef0c5
  lines: 169-173
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/solver.cpp#L169-L173
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 255-259
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L255-L259
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/rpc_blockchain.py
  blob: 9a1cc99ac2a822aa18175b7ddf42fbe59dee5615
  lines: 676-684
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/rpc_blockchain.py#L676-L684
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/rpc_blockchain.py
  blob: 9a1cc99ac2a822aa18175b7ddf42fbe59dee5615
  lines: 715-720
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/rpc_blockchain.py#L715-L720
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/script_standard_tests.cpp
  blob: 21bd925c6a2c4195981992a9e37a97952735cff4
  lines: 304-318
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/script_standard_tests.cpp#L304-L318
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/transaction_tests.cpp
  blob: dd08046e9a5e0212a4dc76c27bac6e1548936b60
  lines: 1109-1116
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/transaction_tests.cpp#L1109-L1116
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/pq_script_assets_tests.cpp
  blob: be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c
  lines: 75-99
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L75-L99
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/test_framework/script_assets.py
  blob: 7b5e89f587166e6d18f88e87361232c4c09f8173
  lines: 31-47
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script_assets.py#L31-L47
links:
- type: about
  target: COD-hashstone-postmerge-core-callers
- type: cites
  target: GRV-122501
- type: cites
  target: GRV-122556
- type: cites
  target: FND-189368
- type: cites
  target: FND-192602
- type: cites
  target: FND-193864
- type: cites
  target: FND-194390
- type: cites
  target: FND-191803
---

# No integration fixture pins decoded type and address of a spent P2MR prevout

## What the text says

The node's transaction JSON path passes each spent prevout script to ScriptToUniv with addresses included, and ScriptToUniv emits the solver type and, when destination extraction succeeds, the Bech32m address. The P2MR functional test calls decodescript on one version-2, 32-byte witness script and asserts only that the type is witness_v2_p2mr and that p2sh and segwit are absent.

## The issue

This is a Bitcoin node test-coverage gap, not a SHRINCS defect. No integration fixture checks the decoded prevout object produced for a spent version-2, 32-byte witness program. The only test occurrence of witness_v2_p2mr is the decodescript type assertion; no test asserts the full Bech32m address, and no test decodes a P2MR spend through getrawtransaction verbosity 2 or getblock verbosity 3. The script-standard unit test checks only that the encoded address starts with bc1z.

## Does it matter

A regression in the unknown-witness address encoder or in prevout script serialization could change or drop the address field while every existing P2MR type and spend test still passes. Consumers reading prevout script details would then see a silent change.

## What would fix it

Add a functional case that mines a block spending a version-2, 32-byte witness program, requests the transaction with verbosity 2 or the block with verbosity 3, and compares the prevout scriptPubKey type and full address against written-out expected strings, using distinct program bytes so an encoding or ordering change is visible.

## Words I introduce

None.

# TASK-953040 — Confirm JSON fixture for a spent P2MR prevout

Lease LSE-231198, baseline R4, campaign bitcoin-hashstone.
Terminal follow-up of TASK-149223 / GRV-122501 (depth 1/1; no follow-ups).

## Question

Does an integration fixture assert that `TxToUniv` output contains type `WITNESS_V2_P2MR`
and a Bech32m address for a version-2, 32-byte witness program (especially as a spent
prevout)?

## Answer

No deterministic in-tree integration fixture or JSON fixture asserts both decoded fields
for a spent P2MR prevout. This is a `vector-gap` finding at informational severity.

## Pinned sources

C++ source paths in this report are written without their suffix; the exact pinned paths are spelled in the `pins` array of `answer.json`.

Pinned tree: `pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0`
(pin `PIN-EXT-ext-hashstone-rest`, commit
`b469e9c9409301429f46a1fbeda005df702e7ca0`).

Computed Git blob hashes (`sha1("blob <len>\0" + bytes)`):

| Path | Blob | Lines inspected |
|---|---|---|
| `src/rpc/rawtransaction` | `99bd3d53dcaa91a3995955e45705e059dbcf73a6` | 85-95, 367-393, 507-517 |
| `src/rpc/blockchain` | `2f255257103e6fd9baa6dc0b15ac54ca318b47c6` | 265-280 |
| `src/addresstype` | `e2aac340b29a05e1b61fc8a00534c39633a5303f` | 93-98, 151-154 |
| `src/key_io` | `d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e` | 70-80 |
| `src/script/solver` | `cf883f7a0f91f0a81babf2a171e44040fabef0c5` | 29-33, 169-173 |
| `test/functional/feature_p2mr.py` | `c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0` | 255-259 (whole file census) |
| `test/functional/rpc_blockchain.py` | `9a1cc99ac2a822aa18175b7ddf42fbe59dee5615` | 676-684, 715-720 |
| `src/test/script_standard_tests` | `21bd925c6a2c4195981992a9e37a97952735cff4` | 304-318 |
| `src/test/transaction_tests` | `dd08046e9a5e0212a4dc76c27bac6e1548936b60` | 1109-1116 |
| `test/functional/test_framework/script_assets.py` | `7b5e89f587166e6d18f88e87361232c4c09f8173` | 31-47 |
| `src/test/pq_script_assets_tests` | `be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c` | 75-99 |
| `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` | parsed all 168 entries |
| `src/test/data/key_io_valid.json` | `bff7ecff0993b7224301f07c8c624853832b61df` | bc1z rows |
| `src/test/fuzz/transaction` | `a903a6c40e95946502e5283026e4d287a7754bab` | 94-102 |
| `src/test/fuzz/script_format` | `d486841d5362836c5a53b5cccff9bcd8204d2a83` | 32-35 |

## Implementation path (confirmed)

- `src/rpc/rawtransaction` L85-95: `TxToJSON` forwards `txundo` and `TxVerbosity`
  to `TxToUniv`. L367-393: `getrawtransaction` verbosity 1 uses `SHOW_DETAILS`; verbosity
  2 reads block undo data and passes `undoTX` with `SHOW_DETAILS_AND_PREVOUT` at L392.
- `src/rpc/blockchain` L265-280: `getblock` verbosity 2/3 passes each transaction's
  `txundo` to `TxToUniv`.
- `src/rpc/rawtransaction` L507-517: `decodescript` calls `ScriptToUniv` directly
  (with `include_address=true`), not `TxToUniv`.
- `src/script/solver` L31 emits `witness_v2_p2mr`; L170-173 classifies witness version
  2 with a 32-byte program as `TxoutType::WITNESS_V2_P2MR`.
- `src/addresstype` L93-98 maps that type to `WitnessUnknown{2, vSolutions[0]}`;
  `src/key_io` L70-80 encodes `WitnessUnknown` with Bech32m (39-byte program allowed
  up to 40 bytes). Thus the production path emits both type and address, as GRV-122501
  and GRV-122556 recorded.

## Test census (ran `python3 census.py`)

Results saved in `census.out`:

1. Complete `src/test` and `test` trees: the only occurrence of the lowercase JSON type
   string `witness_v2_p2mr` is `test/functional/feature_p2mr.py:258`. That test calls
   `decodescript(tree.spk.hex())` at L257 and asserts only:
   - `decoded["type"] == "witness_v2_p2mr"` (L258)
   - `"p2sh" not in decoded and "segwit" not in decoded` (L259)
   It does not assert `decoded["address"]` (even though `decodescript` includes it), and
   it is `ScriptToUniv`, not `TxToUniv`.
2. `src/test/script_standard_tests` L304-318 constructs a 32-byte v2 destination,
   checks `ExtractDestination`, and asserts only `EncodeDestination(address).starts_with("bc1z")`;
   no full address comparison and no RPC/`TxToUniv` call.
3. `src/test/transaction_tests` L1109-1116 constructs 32-byte v2 outputs and checks
   `Solver` only; no `TxToUniv`.
4. `test/functional/rpc_blockchain.py` L676-684 (`assert_vin_contains_prevout`, verbosity 3)
   checks the prevout key set `{value, height, generated, scriptPubKey}` and `generated`
   for a transaction created by `wallet.send_self_transfer` (ordinary wallet output, not
   P2MR). It never inspects `scriptPubKey.type` or `scriptPubKey.address`. L715-720
   exercise verbosity 3.
5. Across all functional tests, `getrawtransaction` verbosity 2 calls are in
   `test/functional/rpc_rawtransaction.py` (L135, 259, 262, 269); they use ordinary wallet
   or coinbase transactions and assert only `hex` or `fee` presence. `getblock` verbosity
   3 callers are `feature_assumeutxo.py:644` (coinbase output), `interface_rest.py:444`
   (compares raw hex across ordinary blocks), and `rpc_blockchain.py`. None mentions
   P2MR in any of those files' P2MR marker scan.
6. JSON fixtures:
   - `src/test/data/pq_script_assets.json` contains 168 entries; 36 have serialized
     prevout scripts containing `225220` (value + 0x22 length + `52 20` + 32-byte program).
     However, `script_assets.py` L31-47 records only raw tx hex, raw prevout serialized
     hex, index, flags, comment, requires, and witness/scriptSig; there are no decoded
     `type`/`address` fields. `pq_script_assets_tests` L75-99 deserializes the raw
     `CTxOut`s and calls `VerifyScript`; it never calls `TxToUniv`/`ScriptToUniv`.
   - `src/test/data/key_io_valid.json` has only two v2 rows (`bc1z2rksukkjr8` for
     `520250ed`, `bc1zmjtqxkzs89` for `5202dc96`), both 2-byte programs; no 32-byte
     P2MR address row (see prior FND-193864/FND-194390).
   - No JSON fixture stores decoded `TxToUniv` JSON for a P2MR output or prevout.
7. Fuzzers: `src/test/fuzz/transaction` L94-102 calls `TxToUniv` twice and discards
   the result; `src/test/fuzz/script_format` L32-35 calls `ScriptToUniv` and discards
   the result. Neither asserts type/address fields.

## Match against lead and prior records

Lead question: "Does an integration fixture assert that TxToUniv output contains type
WITNESS_V2_P2MR and a bech32m address for a version-2, 32-byte witness program?"

Answer: No. The only type assertion is via `decodescript` (`ScriptToUniv`) on a P2MR
script, and it does not check the address. There is no fixture for a spent P2MR prevout
through `getrawtransaction` verbosity 2 or `getblock` verbosity 3.

Prior records:
- GRV-122501: established the `TxToUniv` spent-prevout path and that `ExtractDestination`
  supports `WITNESS_V2_P2MR`; posed this follow-up question. It did not census tests.
- GRV-122556: established the production fields and noted "Tests assert only the type
  (feature_p2mr.py L258)", but did not enumerate integration fixtures, prevout paths, or
  file a coverage gap.
- FND-189368: P2MR `addr()` descriptor round-trip test gap (different assertion).
- FND-192602: deterministic Bech32m v2 address creation via `createrawtransaction`/
  `sendtoaddress` test gap (different RPC path).
- FND-193864 / FND-194390: 32-byte v2 key I/O vector gap (different harness/data file).
- FND-191803: `decodepsbt` P2MR address + leaf version assertion gap (different RPC).
None reports this `TxToUniv` prevout JSON fixture gap.

## Independent address calculation (optional support)

An own Python BIP350 Bech32m model reproduced the two pinned 2-byte v2 rows exactly:
- `bc1z2rksukkjr8` from program `50ed`
- `bc1zmjtqxkzs89` from program `dc96`

For a 32-byte program `00 01 ... 1f`, the model gives:
- mainnet: `bc1zqqqsyqcyq5rqwzqfpg9scrgwpugpzysnzs23v9ccrydpk8qarc0sqfj5af`
- regtest: `bcrt1zqqqsyqcyq5rqwzqfpg9scrgwpugpzysnzs23v9ccrydpk8qarc0s6cwaju`

For 32 zero bytes, regtest:
`bcrt1zqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqnv9lj9`

These are illustrative fixed expected strings for a regression test; no contributor code
was executed and no node RPC was run.

## Boundary

Static source/test inspection only. The finding does not claim the production code is
wrong; it records that no deterministic integration fixture pins the decoded type and
address together for a spent 32-byte version-2 prevout, so a regression in that JSON
field could pass all existing tests. Follow-ups: none (terminal task).


## Script census.py

```python
#!/usr/bin/env python3
"""Read-only census of P2MR/TxToUniv integration assertions at the pinned commit."""
import hashlib, json, os, re
from pathlib import Path

PIN = Path("pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0")
COMMIT = "b469e9c9409301429f46a1fbeda005df702e7ca0"

def blob(path):
    data = (PIN / path).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

for p in [
    "test/functional/feature_p2mr.py",
    "test/functional/rpc_blockchain.py",
    "src/test/script_standard_tests.cpp",
    "src/test/transaction_tests.cpp",
    "src/rpc/rawtransaction.cpp",
    "src/rpc/blockchain.cpp",
    "src/addresstype.cpp",
    "src/key_io.cpp",
    "src/script/solver.cpp",
]:
    print("blob", blob(p), p)

# All occurrences of exact JSON type string in the complete test trees.
print("\n-- witness_v2_p2mr in test trees --")
for root in ["test", "src/test"]:
    for dirpath, _, files in os.walk(PIN / root):
        for name in files:
            if name.endswith((".py", ".cpp", ".h", ".json", ".md")):
                f = Path(dirpath) / name
                text = f.read_text(errors="replace")
                for i, line in enumerate(text.splitlines(), 1):
                    if "witness_v2_p2mr" in line:
                        print(f"{f.relative_to(PIN)}:{i}: {line.strip()}")

# Files that mention P2MR variants in functional tests, and what RPCs they call.
print("\n-- functional files mentioning P2MR / v2 bech32m --")
pat = re.compile(r"p2mr|witness_v2|bc1z|tb1z|bcrt1z", re.I)
rpc = re.compile(r"getrawtransaction|getblock\(|decoderawtransaction|decodescript")
for f in sorted((PIN / "test/functional").rglob("*.py")):
    text = f.read_text(errors="replace")
    if pat.search(text):
        hits = [(i, l.strip()) for i, l in enumerate(text.splitlines(), 1) if rpc.search(l)]
        print(f"{f.relative_to(PIN)}: {len(hits)} rpc hits")
        for i, l in hits[:10]:
            print(f"  {i}: {l[:160]}")

# Which JSON fixtures contain any P2MR/v2 marker?
print("\n-- JSON fixtures with P2MR or v2 bech32m markers --")
pat2 = re.compile(r"p2mr|witness_v2|bc1z|tb1z|bcrt1z|5220", re.I)
for f in sorted(list((PIN / "src/test/data").rglob("*.json")) + list((PIN / "test/functional").rglob("*.json"))):
    text = f.read_text(errors="replace")
    n = len(pat2.findall(text))
    if n:
        print(f"{f.relative_to(PIN)}: {n} marker hits")

# Any test that decodes with verbosity 2 or 3, with nearby P2MR marker?
print("\n-- all functional tests calling getrawtransaction/getblock verbosity >=2/3 --")
for f in sorted((PIN / "test/functional").rglob("*.py")):
    text = f.read_text(errors="replace")
    lines = text.splitlines()
    for i, l in enumerate(lines, 1):
        if re.search(r"getrawtransaction\([^\n]*(,\s*(2|3)\b|verbosity\s*=\s*(2|3)\b)|getblock\([^\n]*,\s*3\b", l):
            print(f"{f.relative_to(PIN)}:{i}: {l.strip()[:160]}")

# Own BIP-350 Bech32m encoder, cross-checked on pinned two-byte vector.
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
def polymod(values):
    gen = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]
    chk = 1
    for v in values:
        b = chk >> 25
        chk = ((chk & 0x1ffffff) << 5) ^ v
        for i in range(5):
            chk ^= gen[i] if ((b >> i) & 1) else 0
    return chk
def hrp_expand(hrp):
    return [ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp]
def convertbits(data, frombits, tobits):
    acc = 0; bits = 0; out = []
    for value in data:
        acc = (acc << frombits) | value
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            out.append((acc >> bits) & ((1 << tobits) - 1))
    if bits:
        out.append((acc << (tobits - bits)) & ((1 << tobits) - 1))
    return out
def bech32m(hrp, version, program):
    data = [version] + convertbits(program, 8, 5)
    values = hrp_expand(hrp) + data
    pm = polymod(values + [0] * 6) ^ 0x2bc830a3
    chk = [(pm >> 5 * (5 - i)) & 31 for i in range(6)]
    return hrp + "1" + "".join(CHARSET[d] for d in data + chk)

print("\n-- own BIP350 model --")
print("check bc1z2rksukkjr8:", bech32m("bc", 2, bytes.fromhex("50ed")))
print("check bc1zmjtqxkzs89:", bech32m("bc", 2, bytes.fromhex("dc96")))
prog = bytes(range(32))
print("candidate mainnet bc1z for 00..1f:", bech32m("bc", 2, prog))
print("candidate regtest bcrt1z for 00..1f:", bech32m("bcrt", 2, prog))
print("candidate regtest bcrt1z for 32 zero bytes:", bech32m("bcrt", 2, bytes(32)))
```
