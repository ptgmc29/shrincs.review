---
id: FND-189421
type: finding
title: HashItem returns 32 zero bytes for an invalid opcode at 520 bytes or less but throws above
summary: The only script call into HashItem is limited to the five hash opcodes and exceptions are caught, but the direct function and the 520-byte-or-smaller path return 32 zero bytes for an invalid opcode while BaseHash throws.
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
task: TASK-148195
lease: LSE-220356
finding_type: impl-bug
claim: 'In interpreter.cpp under src/script/ at b469e9c9409301429f46a1fbeda005df702e7ca0, HashItem(const valtype&, opcodetype) (lines 448-462) has no opcode check: an opcode outside the five hash opcodes falls through and returns a 32-byte zero vector, whereas BaseHash (lines 493-499) uses std::array::at and throws std::out_of_range, so HashItem(const SharedStackItem&, opcodetype) (lines 517-524) returns 32 zero bytes for such an item at 520 bytes or less and throws above 520 bytes. The only EvalScriptImpl call (lines 1145-1157) is inside the five hash opcode cases, and catch(...) at lines 1338-1345 maps any exception to SCRIPT_ERR_UNKNOWN_ERROR, so current script validation is unaffected.'
targets:
- COD-hashstone-pr7-shared-stack
- COD-hashstone-pr7-tapscript-c2
- SPC-hashstone-tapscript-c2
- IMP-hashstone-bitcoin
claimed_severity: low
severity_argument: 'Low under the interface-validation rule: one path of the same HashItem operation, the above-520-byte path through BaseHash, rejects an opcode outside the three base hash opcodes with std::out_of_range via std::array::at, while the direct HashItem used at 520 bytes or less has no opcode check and returns a 32-byte zero digest. Every pinned caller in EvalScriptImpl is inside the five hash opcode cases (lines 1145-1157), and catch(...) at lines 1342-1345 maps any throw to SCRIPT_ERR_UNKNOWN_ERROR, so no current script validation is affected; a direct or future call with another opcode silently produces a valid-looking digest for small items and an exception for large ones.'
assumptions:
- 'The pinned files are read as given: PIN-EXT-ext-hashstone-rest b469e9c9409301429f46a1fbeda005df702e7ca0, PIN-EXT-ext-hashstone-bips 621d3bb8e3ccf8643a1313177a997361cb538d52, PIN-R4-net-node d8b78453361927175ce9c3c4465bd9294659f26a.'
- Static reading plus a standalone C++ model compiled with clang++ 19; the upstream Bitcoin Core tree was not built or run.
- The anonymous-namespace SharedStackItem and file-local static HashItem have no external call sites, and grep over all pinned trees finds HashItem only in interpreter.cpp under src/script/ at lines 448, 497, 517, 519, 521, 522 and 1154.
- The single EvalScriptImpl call site is reached only under the five case labels OP_RIPEMD160, OP_SHA1, OP_SHA256, OP_HASH160 and OP_HASH256; other opcodes take the switch default at line 1329 and return SCRIPT_ERR_BAD_OPCODE.
evidence: 'Pinned blobs recomputed with git hash-object: interpreter.cpp 49112ff94aa1f95e4c4afdda35a0b3d1d7162330, script.h 9d407e51e512387b7d75fb900999019b4e401f04, script.cpp a23b3433484458fd0d57a14415bee5b0669fd0fb. Read interpreter.cpp under src/script/ lines 447-462 (direct HashItem: output size 20 for OP_RIPEMD160/OP_SHA1/OP_HASH160 else 32, five if/else branches, no else), 492-499 (BaseHash: hashes.at(opcode - OP_RIPEMD160) with static_assert for OP_SHA1 and OP_SHA256 adjacency), 517-524 (SharedStackItem::HashItem: no memo delegates to ::HashItem; memo handles OP_HASH160/OP_HASH256 then calls BaseHash(opcode)), 1145-1158 (the only EvalScriptImpl call at line 1154, inside the five case labels), 1329-1330 (default returns SCRIPT_ERR_BAD_OPCODE), 1338-1345 (catch(scriptnum_error) and catch(...) returning SCRIPT_ERR_SCRIPTNUM and SCRIPT_ERR_UNKNOWN_ERROR). Read src/script/script.h lines 205-242 (OP_RIPEMD160=0xa6 through OP_INVALIDOPCODE=0xff) and script.cpp under src/script/ lines 361-410
  (GetScriptOp casts one script byte to opcodetype). Full grep of /data/pins found HashItem only at the seven lines in interpreter.cpp; no occurrence in src/test. Built and ran verify_hashitem.cpp with clang++ -std=c++20 -O2: direct HashItem returned 32 zero bytes for opcodes 0x00, 0xa5, 0xab, 0xac and 0xff; SharedStackItem-style memo path returned 32 zero bytes at size 520 and threw std::out_of_range at size 521 for opcode 0xff; the five valid opcodes 0xa6-0xaa succeeded at size 521. Ran check_hashitem.py; all source assertions passed and printed the blob hash and seven HashItem line numbers.'
finder_confidence: 0.94
prior_art: GRV-120050 answered the BaseHash index question and established that hashes.at(opcode - OP_RIPEMD160) throws for every opcode outside 0xa6-0xa8, that the only HashItem call at line 1154 is inside the five hash opcode cases, and that catch(...) maps a throw to SCRIPT_ERR_UNKNOWN_ERROR, but it treats the throw as unreachable and does not record the missing opcode validation in the direct HashItem or the 520-byte-or-less path. GRV-120821 and GRV-120270 verified that direct and memoized hash outputs match for valid opcodes at 520/521 and 521/1000/6000 bytes across the five hash opcodes, but did not pass an invalid opcode. GRV-119752 covers general template equivalence, and GRV-121010 confirms the memoization bound. This check extends those records by exercising an invalid opcode at sizes 520 and 521 and recording the size-dependent validation divergence as an interface defect; it also confirms the lead's crash premise is doubly blocked because the only caller restricts the five opcodes
  and EvalScriptImpl catches all exceptions.
follow_ups:
- title: Does the EvalScriptImpl catch-all map a stray helper exception to SCRIPT_ERR_UNKNOWN_ERROR rather than BAD_OPCODE?
  question: In interpreter.cpp under src/script/, when an exception escapes an opcode case inside EvalScriptImpl and reaches the catch-all at lines 1338-1345, does the returned SCRIPT_ERR_UNKNOWN_ERROR lead to the same transaction and mempool handling as SCRIPT_ERR_BAD_OPCODE from the switch default at line 1330, or can the two error codes produce different validation outcomes?
  why: Any added validation in HashItem that throws would land in this catch-all, and whether that error is handled like BAD_OPCODE determines if a future dispatch mistake is observable beyond a generic failure.
  targets:
  - IMP-hashstone-bitcoin
  - COD-hashstone-postmerge-core-callers
  - SPC-hashstone-tapscript-c2
  severity_guess: informational
  suggested_kind: lead-research
- title: Does any pinned test exercise HashItem with an opcode outside the five hash opcodes?
  question: In the pinned tree at interpreter.cpp under src/script/ lines 448-462, the direct HashItem is file-local and EvalScriptImpl calls it only from the five hash opcode cases at lines 1145-1157; does src/test/large_stack_item_tests.cpp or any other pinned test call or otherwise exercise HashItem with an opcode outside those five for both 520-byte and 521-byte items?
  why: If no pinned test exercises the interface precondition, any validation added to the direct function or the size branch would be unverified by the existing suite and would need a direct unit test or refactor.
  targets:
  - COD-hashstone-pr7-shared-stack
  - COD-hashstone-pr7-tapscript-c2
  - SPC-hashstone-tapscript-c2
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 447-462
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L447-L462
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 475-524
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L475-L524
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1145-1158
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1145-L1158
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1328-1345
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1328-L1345
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script.h
  blob: 9d407e51e512387b7d75fb900999019b4e401f04
  lines: 211-215
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.h#L211-L215
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script.cpp
  blob: a23b3433484458fd0d57a14415bee5b0669fd0fb
  lines: 361-410
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.cpp#L361-L410
links:
- type: about
  target: COD-hashstone-pr7-shared-stack
- type: cites
  target: GRV-120050
- type: cites
  target: GRV-120821
- type: cites
  target: GRV-120270
- type: cites
  target: GRV-121010
- type: cites
  target: GRV-119752
---

# HashItem returns 32 zero bytes for an invalid opcode at 520 bytes or less but throws above

## What the text says

interpreter.cpp under src/script/, lines 447-462, defines HashItem(valtype, opcode) as the result of one of the five hash opcodes, sizing its output to 20 bytes for OP_RIPEMD160, OP_SHA1 and OP_HASH160, otherwise 32. Lines 492-499 define BaseHash by indexing a three-element array with opcode minus OP_RIPEMD160. Lines 517-524 make HashItem(SharedStackItem, opcode) delegate to the direct function when the item has no memo, at 520 bytes or less, and to BaseHash when it has one, above 520 bytes.

## The issue

This is about the node implementation, not the SHRINCS specification. For an opcode outside the five hash opcodes, the direct function falls through every branch and returns 32 zero bytes, while BaseHash throws std::out_of_range from std::array::at. The direct function therefore omits the opcode check BaseHash makes for the same documented requirement, and HashItem(SharedStackItem, opcode) rejects or accepts the invalid opcode by item size. The script call at lines 1145-1157 is inside the five hash cases, so no current script reaches it; the catch at lines 1338-1345 turns any such throw into SCRIPT_ERR_UNKNOWN_ERROR.

## Does it matter

A direct or future call with another opcode gets a valid-looking zero digest for a 520-byte-or-smaller item and an exception for a larger one, so the two size paths disagree. Current script validation is unaffected.

## What would fix it

Validate the opcode in HashItem before any size branch so both paths reject opcodes outside the five hash opcodes alike, for example with an assertion or the exception BaseHash raises.

## Words I introduce

None.

# Working notes for LSE-220356 (TASK-148195)

## Question

Why does `HashItem(SharedStackItem, opcode)` throw `std::out_of_range` for invalid
opcodes when the item is >520 B, yet return 32 zero bytes when <=520 B, and are all
callers in `EvalScriptImpl` strictly limited to the five hash opcodes?

## Pinned materials checked

- `PIN-EXT-ext-hashstone-rest`, bitcoin-hashstone/bitcoin PR 7 at
  `b469e9c9409301429f46a1fbeda005df702e7ca0`
  - `interpreter.cpp under src/script/`, blob `49112ff94aa1f95e4c4afdda35a0b3d1d7162330`
  - `src/script/script.h`, blob `9d407e51e512387b7d75fb900999019b4e401f04`
  - `script.cpp under src/script/`, blob `a23b3433484458fd0d57a14415bee5b0669fd0fb`
- `PIN-EXT-ext-hashstone-bips`, bip-tapscript-c2.md at
  `621d3bb8e3ccf8643a1313177a997361cb538d52` (lines 118-148, 257-278)
- `PIN-R4-net-node`, shrincsnet/bitcoin-dev at `d8b784533619` (grep check only;
  `HashItem` does not appear in that pin)

Blob hashes were recomputed with `git hash-object`.

## Source facts

1. Direct `HashItem` (`interpreter.cpp under src/script/` lines 447-462):
   - Comment at 447: "The result of one of the five hash opcodes."
   - Line 450 sizes output 20 bytes for `OP_RIPEMD160`, `OP_SHA1`, `OP_HASH160`,
     otherwise 32 bytes.
   - Lines 451-460 contain five `if/else if` branches for the five hash opcodes.
     There is no final `else`, no assertion, no throw. For any opcode outside the
     five, `vchHash` remains the zero-initialised 32-byte vector and line 461
     returns it.
2. `SharedStackItem::BaseHash` (`interpreter.cpp under src/script/` lines 492-499):
   - Line 495 `static_assert(OP_SHA1 == OP_RIPEMD160 + 1 && OP_SHA256 == OP_RIPEMD160 + 2)`.
   - Line 496 `valtype& hash{m_data->memo->hashes.at(opcode - OP_RIPEMD160)};`
   - `std::array::at` bounds-checks the index; for any opcode outside 0xa6-0xa8 the
     index is >=3 (negative differences convert to huge `size_t`) and throws
     `std::out_of_range`. This is the only explicit validation of the opcode
     precondition on the hashing path.
   - On miss, line 497 recomputes with the direct `HashItem`.
3. `HashItem(const SharedStackItem&, opcodetype)` (`interpreter.cpp under src/script/`
   lines 517-524):
   - Line 519: no memo (item <=520 bytes) -> `::HashItem(item.m_data->bytes, opcode)`.
   - Lines 521-522: `OP_HASH160`/`OP_HASH256` with memo -> rehash cached
     `BaseHash(OP_SHA256)`.
   - Line 523: everything else with memo -> `item.BaseHash(opcode)`.
   Therefore for an invalid opcode:
   - item <=520 B returns 32 zero bytes (line 519 -> direct function);
   - item >520 B throws `std::out_of_range` (line 523 -> line 496 `.at()`).
   This confirms the lead's observation in isolation.
4. Callers in `EvalScriptImpl`:
   - A full grep of `/data/pins` finds `HashItem` only at lines 448, 497, 517, 519,
     521, 522 and 1154 of this one file.
   - Line 1154 is the only call in `EvalScriptImpl`; it sits inside the case labels
     `OP_RIPEMD160`, `OP_SHA1`, `OP_SHA256`, `OP_HASH160`, `OP_HASH256`
     (lines 1145-1149). No other caller path exists.
   - Other opcodes hit the switch default at lines 1329-1330 and return
     `SCRIPT_ERR_BAD_OPCODE`.
   - Opcodes come from one script byte: `GetScriptOp` reads an `unsigned int` byte
     and casts to `opcodetype` (`script.cpp under src/script/` lines 361-410); enum values
     `0xa6..0xaa` in `src/script/script.h` lines 211-215 are the only case labels.
5. Exception safety:
   - The opcode loop is inside `try` starting at line ~564; `catch (...)` at lines
     1342-1345 returns `SCRIPT_ERR_UNKNOWN_ERROR`. So even if `BaseHash` threw during
     script validation, it would become a script error, not an uncaught crash.
   - The lead's "why it matters" premise (uncaught exception crashes the validation
     thread) does not hold: the throw is unreachable from script dispatch and would
     be caught anyway.

## Executable check

- `verify_hashitem.cpp` mirrors the pinned functions and was compiled with
  `clang++ -std=c++20 -O2 -Wall -Wextra verify_hashitem.cpp -o verify_hashitem`.
  Output:
  ```
  direct op=0x0 size=32 allzero=1
  direct op=0xa5 size=32 allzero=1
  direct op=0xab size=32 allzero=1
  direct op=0xac size=32 allzero=1
  direct op=0xff size=32 allzero=1
  shared sz=520 op=0xff returns size=32 allzero=1
  shared sz=521 op=0xff throws std::out_of_range
  valid opcode sweep 0xa6-0xaa ok
  ```
  (g++ is not installed here; clang++ 19 and c++ are available.)
- `check_hashitem.py` re-checks the pinned source lines, blob hash, absence of test
  call sites, and line structure. Output:
  ```
  interpreter.cpp blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  HashItem lines: [448, 497, 517, 519, 521, 522, 1154]
  direct branches: [...five branches...]
  HashItem occurrences in pinned tests: []
  all source assertions passed
  ```

## Outcome decision

Finding, claimed severity `low`. The direct `HashItem` and the <=520 B path of
`HashItem(SharedStackItem, opcode)` lack the opcode validation that the >520 B path
performs through `BaseHash`/`std::array::at`, for the same documented precondition
("one of the five hash opcodes"). Callers in the pinned tree enforce the five
opcodes today and the catch-all prevents a crash, but the interface requirement
holds only through callers, which the review records at low severity.

Prior records checked:
- `GRV-120050` answered BaseHash index / reachability for TASK-148163, including the
  catch-all -> `SCRIPT_ERR_UNKNOWN_ERROR`; it did not record the missing validation
  in the direct function/<=520 B path.
- `GRV-120821`, `GRV-120270` compared valid-opcode digest equality across sizes;
  neither passed an invalid opcode.
- `GRV-119752`, `GRV-121010`, `GRV-120318`, `GRV-121064`, `GRV-119575` cover
  template equivalence, memoization bound, truth memo, stack moves, and truth values.
- `FND-187868`, `FND-187979`, `FND-188088`, `FND-188091`, `FND-188094`, `FND-187865`,
  `FND-186723`, `FND-186819`, `FND-186986`, `FND-187662` were read for prior-art
  context; none reports this invalid-opcode interface divergence.

## Boundary / what remains open

- I did not build the upstream Bitcoin Core tree or run its unit tests; the
  executable check is a standalone mirror of the pinned lines plus source scripts.
- I did not test other implementations (only pinned text was in scope).
- No pinned test calls `HashItem` with an invalid opcode, because the direct function
  is file-local and `EvalScriptImpl` never dispatches other opcodes to it.


## Script check_hashitem.py

```python
#!/usr/bin/env python3
"""Re-check the pinned source facts behind the HashItem size-path finding."""
import hashlib, pathlib, re

ROOT = pathlib.Path('pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0')
INTERP = ROOT / 'src/script/interpreter.cpp'
lines = INTERP.read_text().splitlines()
blob = hashlib.sha1(b'blob %d\0' % INTERP.stat().st_size + INTERP.read_bytes()).hexdigest()
print('interpreter.cpp blob', blob)
assert blob == '49112ff94aa1f95e4c4afdda35a0b3d1d7162330'

hits = [(i, l.strip()) for i, l in enumerate(lines, 1) if 'HashItem' in l]
print('HashItem lines:', [i for i, _ in hits])
assert [i for i, _ in hits] == [448, 497, 517, 519, 521, 522, 1154]

# Direct HashItem: five if/else branches, no final else.
assert lines[446].strip() == '/** The result of one of the five hash opcodes. */'
assert lines[449].strip().startswith('valtype vchHash(')
branches = [l.strip() for l in lines[449:461] if re.match(r'(else )?if \(opcode ==', l.strip())]
print('direct branches:', branches)
assert len(branches) == 5 and not any('else {' in l for l in lines[449:461])
assert lines[460].strip() == 'return vchHash;'

# BaseHash uses .at() on the 3-slot array.
assert 'hashes.at(opcode - OP_RIPEMD160)' in lines[495]

# SharedStackItem friend: no memo -> direct HashItem; memo -> BaseHash/HASH160/HASH256.
assert 'if (!item.m_data->memo) return ::HashItem(item.m_data->bytes, opcode);' in lines[518]
assert 'return item.BaseHash(opcode);' in lines[522]

# EvalScriptImpl's only call is inside the five hash opcode cases.
assert lines[1144].strip() == 'case OP_RIPEMD160:'
assert lines[1148].strip() == 'case OP_HASH256:'
assert 'HashItem(stacktop(-1), opcode)' in lines[1153]
# switch default returns BAD_OPCODE, and catch-all returns UNKNOWN_ERROR.
assert lines[1328].strip() == 'default:'
assert 'SCRIPT_ERR_BAD_OPCODE' in lines[1329]
assert 'catch (...)' in lines[1341]
assert 'SCRIPT_ERR_UNKNOWN_ERROR' in lines[1343]

# No HashItem uses in any pinned test file.
test_hits = []
for p in ROOT.rglob('*'):
    if p.is_file() and '/test/' in str(p):
        try:
            if 'HashItem' in p.read_text(errors='ignore'):
                test_hits.append(str(p))
        except Exception:
            pass
print('HashItem occurrences in pinned tests:', test_hits)
assert not test_hits
print('all source assertions passed')
```
