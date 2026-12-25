---
id: FND-198969
type: finding
title: No P2MR test calls getaddressinfo for untracked or tracked wallet states
summary: At hashstone b469e9c9, no cited P2MR test calls getaddressinfo. feature_p2mr.py gives tree.spk to MiniWallet and checks only the decodescript type for address display; unit tests stop at destination and prefix. No test covers untracked, addr(), raw(), the requested fields, or a 31-byte v2 control.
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
task: TASK-953912
lease: LSE-232949
finding_type: vector-gap
claim: At bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0 no cited P2MR test calls getaddressinfo. No test exercises an untracked wallet or watch-only addr()/raw() imports for a 32-byte bc1z address with assertions on the OP_2 scriptPubKey, ismine, solvable, iswatchonly, pubkey, embedded, or a 31-byte v2 control; a functional test matrix with those states would close the gap.
targets:
- COD-hashstone-postmerge-core-callers
- COD-hashstone-pr7-p2mr-witness
claimed_severity: informational
assumptions:
- The claim concerns deterministic tests in the cited hashstone tree (and the R4 node comparison tree); fuzzers are not treated as fixed vectors with asserted fields.
- Static source inspection only; no contributor code was built or run, and no RPC was called.
- The expected field values come from the cited destination, solver, descriptor and ownership code and from GRV-123463's field matrix; the getaddressinfo RPC assembly file is not among the pinned sources and is not relied on.
evidence: 'Census script census.py parsed the 165 files listed in sources.txt and selected the 39 test-suite files (test/, src/test/, test_framework/, unit test sources and test data). Among those 39, getaddressinfo, ismine, solvable, iswatchonly, untracked and addr( occur in 0 files; importdescriptors occurs only as the test-runner name at test/functional/test_runner.py L305; raw( occurs in net feature_p2mr.py L87 (ANYONE = raw(51)) and hashstone rpc_blockchain.py L287 (raw(55)); bc1z occurs in hashstone script_standard_tests (C++) L313 and L318 and net p2mr_tests (C++) L238; witness_v2 occurs in hashstone feature_p2mr.py L258, net p2mr_tests (C++) L246 and net feature_p2mr.py L491; validateaddress occurs in net feature_p2mr.py L566 on the tripwire output, not on a wallet getaddressinfo call. A wider search of the whole hashstone checkout test and src/test trees found no file containing both a P2MR marker (P2MR, WITNESS_V2_P2MR, witness_v2_p2mr, bc1z, bcrt1z) and getaddressinfo, and no
  file containing both a bc1z/tb1z/bcrt1z string and getaddressinfo. Pinned files checked: hashstone feature_p2mr.py (blob c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0) L138-146 funds via self.wallet.send_to(scriptPubKey=tree.spk), L172-175 creates MiniWallet, L256-260 calls only decodescript and asserts type witness_v2_p2mr; script_standard_tests (C++) (blob 21bd925c6a2c4195981992a9e37a97952735cff4) L311-318 maps OP_2 plus 32 bytes to WitnessUnknown{2,xpk} and checks only the bc1z prefix; transaction_tests (C++) (blob dd08046e9a5e0212a4dc76c27bac6e1548936b60) L1109-1127 loops versions 2-16 with a 32-byte program and has no 31-byte control and no wallet RPC. Defining behavior: solver (C++) (blob cf883f7a0f91f0a81babf2a171e44040fabef0c5) L170-180 reserves WITNESS_V2_P2MR for version 2 with 32 bytes and returns WITNESS_UNKNOWN otherwise; addresstype (C++) (blob e2aac340b29a05e1b61fc8a00534c39633a5303f) L93-101 maps both to WitnessUnknown; key_io (C++) (blob d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e)
  L195-200 accepts program sizes 2-40, so a 31-byte v2 address is valid; scriptpubkeyman (C++) (blob 20353960ef64df7b00be7ffa6457f899d717b1f4) L966-970 makes tracked ownership one exact-script map lookup; descriptor (C++) (blob fa3d33a1ffb30c743722aea721534b0c412bbc16) L1101-1109 and L1126-1134 make AddressDescriptor and RawDescriptor unsolvable, and L2887-2894 infers addr() from the generic destination. The getaddressinfo RPC assembly is not among the pinned sources, so iswatchonly, pubkey and embedded expectations are taken from the field matrix in GRV-123463 rather than from a pinned line.'
finder_confidence: 0.94
prior_art: GRV-122188 established that InferDescriptor returns addr() and solvable false for an OP_2 32-byte script, and GRV-125926 established that version-2 address tests cover only a bc1z prefix and two 2-byte vectors; neither examines getaddressinfo tests. GRV-127653 found no functional test for a funded P2MR addr() watch-only import but checks only that tracked path and not untracked getaddressinfo, raw() imports, the full field assertions or a 31-byte control. GRV-123463 established the expected field matrix and poses this follow-up. This check adds a census of all cited test files and the wider test tree, answers that no P2MR test calls getaddressinfo, and specifies the missing matrix; it does not repeat the parent's static field derivation.
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 138-146
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L138-L146
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 172-175
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L172-L175
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 256-260
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L256-L260
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/script_standard_tests.cpp
  blob: 21bd925c6a2c4195981992a9e37a97952735cff4
  lines: 311-318
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/script_standard_tests.cpp#L311-L318
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/transaction_tests.cpp
  blob: dd08046e9a5e0212a4dc76c27bac6e1548936b60
  lines: 1109-1127
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/transaction_tests.cpp#L1109-L1127
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/solver.cpp
  blob: cf883f7a0f91f0a81babf2a171e44040fabef0c5
  lines: 170-180
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/solver.cpp#L170-L180
- pin: PIN-EXT-ext-hashstone-rest
  path: src/addresstype.cpp
  blob: e2aac340b29a05e1b61fc8a00534c39633a5303f
  lines: 93-101
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/addresstype.cpp#L93-L101
- pin: PIN-EXT-ext-hashstone-rest
  path: src/key_io.cpp
  blob: d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e
  lines: 195-200
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/key_io.cpp#L195-L200
- pin: PIN-EXT-ext-hashstone-rest
  path: src/wallet/scriptpubkeyman.cpp
  blob: 20353960ef64df7b00be7ffa6457f899d717b1f4
  lines: 966-970
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/scriptpubkeyman.cpp#L966-L970
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/descriptor.cpp
  blob: fa3d33a1ffb30c743722aea721534b0c412bbc16
  lines: 1101-1109
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/descriptor.cpp#L1101-L1109
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/descriptor.cpp
  blob: fa3d33a1ffb30c743722aea721534b0c412bbc16
  lines: 1126-1134
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/descriptor.cpp#L1126-L1134
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/descriptor.cpp
  blob: fa3d33a1ffb30c743722aea721534b0c412bbc16
  lines: 2887-2894
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/descriptor.cpp#L2887-L2894
links:
- type: about
  target: COD-hashstone-postmerge-core-callers
- type: cites
  target: GRV-122188
- type: cites
  target: GRV-125926
- type: cites
  target: GRV-123463
- type: cites
  target: GRV-127653
---

# No P2MR test calls getaddressinfo for untracked or tracked wallet states

## What the text says

Within the cited tree, the P2MR functional test funds outputs by giving the script directly to MiniWallet, and its only address RPC check calls decodescript and asserts the type witness_v2_p2mr. The unit tests stop at mapping a 32-byte version-2 script to an unknown witness destination whose address begins bc1z.

## The issue

This is about the Bitcoin node implementation, not SHRINCS itself. No cited P2MR test calls getaddressinfo. The descriptor wallet's exact-script ownership check and the generic witness-unknown destination path define expected values for an untracked wallet and for watch-only addr() and raw() imports, but no test exercises them. No test checks the OP_2 script field, ismine false or true, solvable false, omitted or deprecated-false iswatchonly, absent pubkey and embedded fields, or a 31-byte version-2 control.

## Does it matter

A change that gave version-2 outputs a dedicated destination or special-cased 32-byte programs in the wallet address RPC would alter these fields while every current P2MR test still passed, because existing checks cover spending, relay and decodescript only.

## What would fix it

Add a functional test using a descriptor wallet with private keys disabled. Query getaddressinfo for a fixed 32-byte bc1z address before import, then import addr() and raw() descriptors for that script and query again. Assert the 34-byte OP_2 scriptPubKey field, ismine false then true, solvable false, iswatchonly omitted and false under the deprecated option, and absent pubkey and embedded fields. Run the same two states with a 31-byte version-2 program.

## Words I introduce

Untracked wallet: a wallet that has not imported or generated the script.

# LSE-232949 working notes — Do P2MR tests pin getaddressinfo for untracked and tracked addresses?

## Lead and outcome

- Lead: `LEAD-auto-GRV-123463-2`, follow-up of `GRV-123463`.
- Question as data: "Do P2MR tests pin getaddressinfo for untracked and tracked addresses?" and "Would a test matrix for a 32-byte bc1z address cover an untracked wallet and watch-only addr()/raw() imports, asserting the OP_2 scriptPubKey, ismine false or true, solvable false, omitted or deprecated-false iswatchonly, and absent pubkey and embedded fields, with a 31-byte v2 control?"
- Outcome: **finding**, type `vector-gap`, claimed severity `informational`.
- Short answer: **No** cited P2MR test calls `getaddressinfo` at all, and **yes**, the described matrix would cover the untracked and exact-script-tracked states and the version-2/32-byte boundary; to make the 31-byte control complete it should be run in both the untracked and imported states.

## Method

Static reading only. No contributor code was built or run, no RPC was called, and no node was started. I wrote `census.py` in this work directory to parse `sources.txt` and search every pinned file for wallet/RPC markers. I also ran read-only `grep` over the same pinned checkout's full `test/` and `src/test/` trees as context, not as pins.

### Pinned test census

`census.py` found 165 pinned files, 39 of them test-suite files (hashstone-rest and R4-net-node `test/`, `src/test/`, `test_framework/`, unit test sources, test JSON data).

| Term | Test-suite files containing it | Hits |
| --- | --- | --- |
| `getaddressinfo` | 0 | — |
| `ismine` | 0 | — |
| `solvable` | 0 | — |
| `iswatchonly` | 0 | — |
| `untracked` | 0 | — |
| `addr(` | 0 | — |
| `importdescriptors` | 1 | hashstone `test/functional/test_runner.py` L305 (a test name only) |
| `raw(` | 2 | hashstone `test/functional/rpc_blockchain.py` L287 `raw(55)`; net-node `test/functional/feature_p2mr.py` L87 `ANYONE = "raw(51)"` |
| `bc1z` | 2 | hashstone `src/test/script_standard_tests` (C++) L313, L318; net-node `src/test/p2mr_tests` (C++) L238 |
| `witness_v2` | 3 | hashstone `feature_p2mr.py` L258; net-node `src/test/p2mr_tests` (C++) L246; net-node `feature_p2mr.py` L491 |
| `WITNESS_V2_P2MR` | 4 | hashstone `script_standard_tests` (C++) L125,L128 and `transaction_tests` (C++) L1113; net-node `p2mr_tests` (C++) L97,L245,L246 and `transaction_tests` (C++) L1379 |
| `validateaddress` | 2 | hashstone `test_runner.py` L187 (a test name); net-node `feature_p2mr.py` L566 (tripwire output script check, not a wallet `getaddressinfo` call) |

Outside the test-suite selection, the only pinned file containing `getaddressinfo` is net-node `contrib/p2mr/demo.py` L127, which calls it on a freshly generated `getnewaddress` result, not a version-2/P2MR address.

### Wider same-checkout context

Read-only searches of the complete hashstone b469e9c9 checkout (not pinned) confirmed:

- No file under `test/` or `src/test/` contains both `getaddressinfo` and any of `P2MR`, `WITNESS_V2_P2MR`, `witness_v2_p2mr`, `bc1z`, `bcrt1z`.
- No file under `test/` or `src/test/` contains both `getaddressinfo` and any of `bc1z`, `tb1z`, `bcrt1z`.
- The only extra P2MR-marker test file found in the wider tree is `test/functional/rpc_validateaddress.py`; its `bc1z` strings are at L50, L72 and L148. L148 is a 16-byte version-2 program (`5210...`) and the file calls `validateaddress`, not `getaddressinfo`; GRV-128119 also recorded those rows.

## Pinned evidence for the answer

All blobs below were confirmed with `git hash-object`.

### No P2MR test calls getaddressinfo

- `test/functional/feature_p2mr.py` (blob `c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0`):
  - L138-146: `fund()` calls `self.wallet.send_to(from_node=node, scriptPubKey=tree.spk, amount=AMOUNT)` and builds the UTXO directly from `tree.spk`.
  - L172-175: `run_test()` creates `MiniWallet(self.nodes[0])` and generates with it.
  - L256-260: the only RPC assertion is `decodescript(tree.spk.hex())`, checking `type == "witness_v2_p2mr"` and absence of `p2sh`/`segwit`. The file contains no `getaddressinfo`, `importdescriptors`, `addr(`, `raw(`, `bc1z`, `ismine`, `solvable`, `iswatchonly`, or `untracked`.
- `src/test/script_standard_tests` (C++) (blob `21bd925c6a2c4195981992a9e37a97952735cff4`) L311-318: maps `OP_2` plus 32 bytes through `ExtractDestination` to `WitnessUnknown{2, xpk}` and checks only that `EncodeDestination(address)` starts with `bc1z`. It does not decode the string, check the reverse script construction, or call a wallet RPC.
- `src/test/transaction_tests` (C++) (blob `dd08046e9a5e0212a4dc76c27bac6e1548936b60`) L1109-1127: loops versions 2-16 with a 32-byte program, asserts `Solver` returns `WITNESS_V2_P2MR` only for version 2, and checks P2SH-wrapped recognition. There is no 31-byte v2 control and no wallet RPC.
- Net-node comparison: `src/test/p2mr_tests` (C++) (blob `ca0e2ed550a0428f227bc8214aacd1a8085b41d5`) L234-253 decodes the BIP 360 example address, checks the 34-byte `OP_2` script, `Solver`, `GetTxnOutputType`, extraction and re-encoding, plus a 20-byte v2 size control; `test/functional/feature_p2mr.py` (blob `3e9387acd9aec9119c7053ecd25b466d0b985882`) L484-492 calls only `decodescript`, and L560-566 calls `validateaddress` on the tripwire output. Neither calls `getaddressinfo` or imports wallet descriptors.

### Expected fields the missing test would exercise

- `src/script/solver` (C++) (blob `cf883f7a0f91f0a81babf2a171e44040fabef0c5`) L170-180: `WITNESS_V2_P2MR` requires witness version 2 and `WITNESS_V2_P2MR_SIZE` (32 bytes); other v2 sizes fall to `WITNESS_UNKNOWN`.
- `src/addresstype` (C++) (blob `e2aac340b29a05e1b61fc8a00534c39633a5303f`) L93-101: both the P2MR solver result and unknown witness programs map to `WitnessUnknown` with the same version/program; there is no dedicated destination type.
- `src/key_io` (C++) (blob `d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e`) L195-200: versions at most 16 and programs of 2-40 bytes decode to `WitnessUnknown`, so a 31-byte version-2 address is valid and still begins `bc1z`.
- `src/wallet/scriptpubkeyman` (C++) (blob `20353960ef64df7b00be7ffa6457f899d717b1f4`) L966-970: `DescriptorScriptPubKeyMan::IsMine` is one exact-script map lookup, so an imported `addr()` or `raw()` descriptor for the reconstructed `OP_2` script yields `ismine: true` while an untracked wallet yields false.
- `src/script/descriptor` (C++) (blob `fa3d33a1ffb30c743722aea721534b0c412bbc16`) L1101-1109 (`AddressDescriptor::IsSolvable` false), L1126-1134 (`RawDescriptor::IsSolvable` false), and L2887-2894 (`InferScript` falls back to `addr()` from the generic destination): the tracked states remain `solvable: false`.
- The getaddressinfo RPC assembly file is not among the pinned sources; it was read for context only as blob `3470bceee7ac7b284dc60c9784b4210dd8cd5316` L490-527 and is not relied on or pinned. In that same-checkout context `iswatchonly` is emitted only under `-deprecatedrpc=iswatchonly` and is always false, while `pubkey`/`embedded` come from the `WitnessUnknown` visitor returning an empty object; the expected field assertions are taken from GRV-123463's matrix and the pinned destination, solver, descriptor and ownership code.

## Answer to the matrix part

Yes. The described test matrix would cover the missing branches:

1. **Untracked wallet**: a private-keys-disabled descriptor wallet queried on a fixed 32-byte `bc1z` address should return `script` equal to the 34-byte hex `5220` + 32-byte root, `ismine: false`, `solvable: false`, `iswatchonly` omitted by default (false with the deprecated option), and no `pubkey` or `embedded`.
2. **Watch-only `addr()` import**: after `importdescriptors` of `addr(bc1z...)`, the same address should return the same script and `ismine: true`, `solvable: false`, with the same `iswatchonly`, `pubkey` and `embedded` results.
3. **Watch-only `raw()` import**: after importing `raw(5220...)`, the same assertions should hold for the same script.
4. **31-byte v2 control**: `Solver` classifies it as `WITNESS_UNKNOWN`, while `DecodeDestination` still accepts it and maps it to `WitnessUnknown{2, 31 bytes}`. Running it untracked and after both imports proves the behavior is keyed to version 2 plus 32 bytes, not to version 2 alone. The question's wording leaves the control state unspecified; using it in both untracked and tracked states makes the control matched.

## Differences from prior records

- `GRV-122188` (same target, prior list): established `InferDescriptor` returns `addr()` (unsolvable), not `raw()`, for an `OP_2` 32-byte script. It does not check `getaddressinfo` tests.
- `GRV-125926` (same target, prior list): established the encoder/decoder round trip and that tests cover version 2 only by a `bc1z` prefix check and 2-byte vectors, with no 32-byte round-trip vector. It does not census wallet RPC tests.
- `GRV-123463` (parent): traced the full `getaddressinfo` field matrix statically and explicitly left the RPC regression matrix to this follow-up. This record supplies the test census and answers that no test pins the matrix.
- `GRV-127653`: found no functional test funds a P2MR address and observes it from a watch-only wallet, and noted `feature_p2mr.py` calls no `importdescriptors`/`getaddressinfo`. It addressed only the tracked `addr()` balance/listunspent path, not the untracked wallet, `raw()` import, the full field assertions, or a 31-byte control.
- `GRV-128119`: found no functional test asserts `getaddressinfo`'s `script` field for a version-2 address. This record generalizes to the complete untracked/tracked field layout and the 31-byte boundary.

## Limits and notes

- The finding is a test-coverage gap only; no defect in the encoded address, script construction, or wallet field behavior is claimed.
- The full checkout search is corroborating context; the pins remain only files listed in `sources.txt`.
- No follow-ups were opened (terminal task).
- The reusable script in this work directory is `census.py`. It re-checks the pinned-file counts without executing contributor code.


## Script census.py

```python
#!/usr/bin/env python3
# Census of pinned files in sources.txt for wallet/RPC P2MR test coverage.
# Reads only local pinned files; prints counts and matching lines.
import re, os

roots = {}
for line in open('sources.txt', encoding='utf-8'):
    m = re.match(r'^(PIN-\S+) = (\S+)/\s+\(', line)
    if m:
        roots[m.group(1)] = m.group(2)
        continue
    if line.startswith('    ') and '  (lines ' in line:
        path = line.strip().split('  (lines ')[0]
        # attached to most recent root via two-pass below
# two-pass parse
pins = []
cur = None
for line in open('sources.txt', encoding='utf-8'):
    m = re.match(r'^(PIN-\S+) = (\S+)/\s+\(', line)
    if m:
        cur = (m.group(1), m.group(2))
        continue
    if cur and line.startswith('    ') and '  (lines ' in line:
        path = line.strip().split('  (lines ')[0]
        pins.append((cur[0], cur[1], path))

terms = {
    'getaddressinfo': re.compile(r'getaddressinfo'),
    'importdescriptors': re.compile(r'importdescriptors'),
    'addr(': re.compile(r'addr\('),
    'raw(': re.compile(r'raw\('),
    'bc1z': re.compile(r'bc1z'),
    'ismine': re.compile(r'ismine'),
    'solvable': re.compile(r'solvable'),
    'iswatchonly': re.compile(r'iswatchonly'),
    'untracked': re.compile(r'untracked'),
    'witness_v2': re.compile(r'witness_v2'),
    'WITNESS_V2_P2MR': re.compile(r'WITNESS_V2_P2MR'),
    'validateaddress': re.compile(r'validateaddress'),
}
testpins = []
for pin, root, path in pins:
    if '/test/' in '/' + path or path.startswith('test/') or path.endswith('_tests.cpp') or 'test_framework' in path or path.endswith('_tests.json'):
        testpins.append((pin, root, path))

print('total pinned files:', len(pins))
print('test-ish pinned files:', len(testpins))
print('--- all pinned files containing getaddressinfo ---')
for pin, root, path in pins:
    p = os.path.join(root, path)
    try:
        t = open(p, encoding='utf-8', errors='replace').read()
    except Exception as e:
        print('READERR', pin, path, e); continue
    if 'getaddressinfo' in t:
        hits = [(i+1, l.rstrip()) for i, l in enumerate(t.splitlines()) if 'getaddressinfo' in l]
        print(pin, path, hits[:10])
print('--- test-ish pinned files: term -> file:lines ---')
for term, rx in terms.items():
    found = []
    for pin, root, path in testpins:
        p = os.path.join(root, path)
        try:
            lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
        except Exception:
            continue
        hits = [i+1 for i, l in enumerate(lines) if rx.search(l)]
        if hits:
            found.append((pin, path, hits[:12], len(hits)))
    print(f'[{term}] files={len(found)}')
    for pin, path, hits, n in found:
        print('  ', pin, path, hits, 'total', n)
print('--- non-test pinned files: term -> file:lines ---')
for term in ['getaddressinfo','importdescriptors','iswatchonly','bc1z','witness_v2']:
    rx = terms[term]
    found = []
    for pin, root, path in pins:
        if (pin, root, path) in testpins: continue
        p = os.path.join(root, path)
        try:
            lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
        except Exception:
            continue
        hits = [i+1 for i, l in enumerate(lines) if rx.search(l)]
        if hits:
            found.append((pin, path, hits[:12], len(hits)))
    print(f'[{term}] files={len(found)}')
    for pin, path, hits, n in found:
        print('  ', pin, path, hits, 'total', n)
```
