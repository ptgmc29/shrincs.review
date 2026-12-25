---
id: FND-195795
type: finding
title: No deterministic OP_RETURN test in an unexecuted OP_IF branch for SharedStackItem
summary: At the pinned commits, no deterministic test pins OP_RETURN in a skipped or executed OP_IF branch on the 0xc2 SharedStackItem stack with a >520-byte item. The randomized differential loop asserts no counted OP_RETURN outcome, and the c2 functional and JSON vector tests contain no OP_RETURN leaf.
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
task: TASK-951996
lease: LSE-228822
finding_type: vector-gap
claim: At bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0 and bitcoin-hashstone/bips 621d3bb8e3ccf8643a1313177a997361cb538d52, no deterministic committed test or vector puts OP_RETURN in an OP_IF branch on a 0xc2 SharedStackItem stack with an item above 520 bytes and asserts SCRIPT_ERR_OK when skipped and SCRIPT_ERR_OP_RETURN when executed. The random differential loop in the pinned large-stack-item test source (blob 4f3797fbca5c7a3d8903924486b6bd93447bdbe3) L162-206 includes OP_RETURN and OP_IF but asserts only aggregate error counts, and feature_tapscript_c2.py, feature_p521_tapscript.py and both c2 vector files contain no OP_RETURN leaf.
targets:
- COD-hashstone-pr7-shared-stack
- SPC-hashstone-tapscript-c2
claimed_severity: informational
assumptions:
- A deterministic test means committed unit or functional test code or a committed vector with an explicit expected result, not a randomized loop whose assertions are aggregate counts.
- An item above 520 bytes on the stack means a witness or pushed element other than the script and control block, matching the memo threshold in SharedStackItem at the pinned interpreter source (blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330) L488.
- Leaf scripts are the second-to-last witness element, skipping a trailing 0x50-prefixed annex, when the vector files' witness arrays are parsed.
- OP_RETURN and unexecuted-branch behavior is inherited from BIP342 through bip-tapscript-c2.md L125-145.
- Static reading plus local Python parsing only; no upstream C++ node or functional test was built or run.
evidence: 'Blob hashes recomputed with git hash-object: bip-tapscript-c2.md 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59; bip-tapscript-c2/test-vectors.json 0a57e3e2c891f327d31691cf13b0a9de43875a3f; pinned interpreter source 49112ff94aa1f95e4c4afdda35a0b3d1d7162330; pinned large-stack-item test source 4f3797fbca5c7a3d8903924486b6bd93447bdbe3; test/functional/feature_tapscript_c2.py 7663202485a39eaaca42a053ce382aa869c32def; test/functional/feature_p521_tapscript.py 1c7121fdd89c2baf8be839a70de4957ffcd21a39; src/test/data/pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44; test/functional/feature_taproot.py b41792a60133fc4e964afec5553de601e759f343. Code: bip-tapscript-c2.md L125-145 says every opcode other than the two listed changes keeps BIP342''s definition; L257-275 is the implementation assumption that computes the truth value once for elements above 520 bytes. the pinned interpreter source L567 computes fExec, L572-575 parses and size-checks the push, L610 enters the opcode switch
  only when fExec or OP_IF..OP_ENDIF, L730-761 handles OP_IF/OP_NOTIF (with L739 binding const valtype& vch and L755 calling the byte-based CastToBool), L794-795 returns SCRIPT_ERR_OP_RETURN, and L475-525 is SharedStackItem with memo at L488 and CastToBool at L512-515. Tests: the pinned large-stack-item test source L122-160 has deterministic repeated_hashes and truth_values cases with no OP_RETURN or OP_IF; L162-206 defines BOOST_AUTO_TEST_CASE(random_scripts), whose OTHER_OPS[] lists OP_IF and OP_RETURN at L170-172, draws sizes including 521, 1000 and 6000 at L173, and asserts only the literal checks BOOST_CHECK_GT(seen[SCRIPT_ERR_OK], 300), BOOST_CHECK_GT(seen[SCRIPT_ERR_INVALID_STACK_OPERATION], 100) and BOOST_CHECK_GT(seen.size(), 8U) at L203-205; Compare at L97-116 checks the two template instantiations against each other. feature_tapscript_c2.py L44-87 imports OP_IF and OP_ENDIF but not OP_RETURN, and L265-323 defines leaves with no OP_RETURN; L309 is the sole OP_IF leaf and L467 runs
  it with witness b''/x02'' expecting ERR_MINIMALIF (L106). feature_p521_tapscript.py L32-52 imports neither OP_RETURN nor OP_IF, and L118-136 defines no such leaf. A Python parser (scan_c2_opreturn.py) disassembled the leaf script of every success/failure witness branch in bip-tapscript-c2/test-vectors.json (200 entries) and src/test/data/pq_script_assets.json (168 entries): zero scripts contain opcode 0x6a OP_RETURN. The closest deterministic skip/execute cases are feature_taproot.py L975-977 (t5/t6) with L1057-1060, but those leaves are version 0xc0, use valtype, and cannot hold an item above 520 bytes.'
finder_confidence: 0.93
prior_art: 'GRV-122231 proved the OP_RETURN gate is identical for both stack instantiations at this pin and explicitly noted in its reusable_parts that random_scripts lacks a counted SCRIPT_ERR_OP_RETURN outcome; its follow-up is this question. Therefore this check is not a duplicate of that null result: it audits the named deterministic tests and both c2 vector corpora for the two required outcomes and finds none. GRV-126078 reported the same shape of gap for OP_EQUAL of two distinct large items (only random_scripts reaches it by chance), but for a different opcode and comparison; FND-186986 noted that feature_tapscript_c2.py omits OP_CHECKMULTISIGVERIFY and large non-minimal OP_IF/OP_NOTIF arguments and that random_scripts asserts only aggregate counts, without auditing OP_RETURN; FND-192584 reported the missing conjunction of a 6,001-byte item with OP_CHECKMULTISIG(VERIFY), again a different opcode and rule. This check extends GRV-122231 and those coverage records to the OP_RETURN skipped/executed
  pair under OP_IF on the SharedStackItem stack.'
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 125-145
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L125-L145
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 257-275
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L257-L275
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 475-525
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L475-L525
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 566-611
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L566-L611
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 730-795
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L730-L795
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/large_stack_item_tests.cpp
  blob: 4f3797fbca5c7a3d8903924486b6bd93447bdbe3
  lines: 122-160
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L122-L160
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/large_stack_item_tests.cpp
  blob: 4f3797fbca5c7a3d8903924486b6bd93447bdbe3
  lines: 162-206
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L162-L206
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 44-87
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L44-L87
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 265-323
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L265-L323
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 463-468
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L463-L468
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 32-52
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L32-L52
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 118-136
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L118-L136
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 1-202
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L1-L202
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1-7490
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1-L7490
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_taproot.py
  blob: b41792a60133fc4e964afec5553de601e759f343
  lines: 975-977
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_taproot.py#L975-L977
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_taproot.py
  blob: b41792a60133fc4e964afec5553de601e759f343
  lines: 1057-1060
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_taproot.py#L1057-L1060
links:
- type: about
  target: COD-hashstone-pr7-shared-stack
- type: cites
  target: GRV-122231
- type: cites
  target: GRV-126078
- type: cites
  target: FND-186986
- type: cites
  target: FND-192584
---

# No deterministic OP_RETURN test in an unexecuted OP_IF branch for SharedStackItem

## What the text says

The BIP text, lines 125-145, keeps BIP342's opcode definitions except two listed changes, so OP_RETURN fails only when executed. The interpreter, lines 567, 610 and 794-795, gates the switch on execution and returns the OP_RETURN error only when reached; lines 257-275 describe memoized truth values above 520 bytes.

## The issue

No deterministic committed test pins either outcome on a leaf-version-0xc2 stack with an item above 520 bytes. The unit test, lines 162-206, includes OP_RETURN and OP_IF only in a randomized loop and asserts aggregate counts, lines 203-205, not a counted OP_RETURN outcome; its deterministic cases, lines 122-160, use neither. The c2 functional tests and both c2 vector files contain no OP_RETURN leaf.

## Does it matter

A change to the execution gate or OP_RETURN handling that behaves identically for both stack representations passes the differential loop and every deterministic test, since both sides run the same script.

## What would fix it

Add two deterministic cases with a 521-to-6000-byte item present: OP_RETURN in a skipped OP_IF branch expecting success, and executed OP_RETURN expecting the OP_RETURN error.

## Words I introduce

None.

# TASK-951996 — Follow-up: LEAD-auto-GRV-122231-1

## Question
Is there a deterministic test or vector that puts `OP_RETURN` in an `OP_IF` branch that is skipped, on a `SharedStackItem` stack (leaf version `0xc2`), and asserts `SCRIPT_ERR_OK` — plus the corresponding executed-branch case — in <code>src/test/large_stack_item_tests&#46;cpp</code>, `feature_tapscript_c2.py`, `feature_p521_tapscript.py`, or the committed c2 vector sets?

## Outcome
**Finding / vector-gap (informational).** No such deterministic case exists at the pinned commits.

Detailed prose from the first four answer sections is kept here. The pinned unit-test source is the C++ file <code>src/test/large_stack_item_tests&#46;cpp</code> (lines 122-206, blob `4f3797fbca5c7a3d8903924486b6bd93447bdbe3`); its randomized loop reaches the relevant opcodes but asserts only aggregate counts.

- Pinned file content: the pinned file holds `BOOST_AUTO_TEST_CASE(random_scripts)` (L162), an `OTHER_OPS[]` array containing `OP_IF`, `OP_NOTIF`, `OP_ELSE`, `OP_ENDIF` and `OP_RETURN` (L170–172), `static constexpr size_t SIZES[]{0, 1, 1, 2, 32, 48, 520, 521, 1000, 6000, 6001};` (L173), and the literal assertions `BOOST_CHECK_GT(seen[SCRIPT_ERR_OK], 300);`, `BOOST_CHECK_GT(seen[SCRIPT_ERR_INVALID_STACK_OPERATION], 100);` and `BOOST_CHECK_GT(seen.size(), 8U);` (L203–205).
- <code>large_stack_item_tests&#46;cpp</code> reaches `OP_RETURN` and `OP_IF`/`OP_NOTIF`/`OP_ELSE`/`OP_ENDIF` only in the randomized loop L162–206. Its assertions L203–205 are aggregate counts only (`seen[SCRIPT_ERR_OK] > 300`, `seen[SCRIPT_ERR_INVALID_STACK_OPERATION] > 100`, `seen.size() > 8`); it never asserts a counted `SCRIPT_ERR_OP_RETURN` or `SCRIPT_ERR_OK` outcome for the skipped branch. The deterministic tests L122–160 use neither opcode.
- `feature_tapscript_c2.py` imports and uses `OP_IF`/`OP_ENDIF` but no `OP_RETURN`. Its only `OP_IF` leaf is `("minimalif", CScript([OP_IF, OP_1, OP_ENDIF]))` at L309, invoked at L467 with `b"\x02"` and expecting `SCRIPT_ERR_TAPSCRIPT_MINIMALIF`. Leaves at L265–323 have no `OP_RETURN`.
- `feature_p521_tapscript.py` imports neither `OP_RETURN` nor `OP_IF` (L32–52) and its leaves L118–136 contain neither.
- Local parser over all success and failure witness branches in `bip-tapscript-c2/test-vectors.json` (200 entries) and `pq_script_assets.json` (168 entries) found **0** leaf scripts containing opcode `0x6a` (`OP_RETURN`).
- Closest deterministic coverage elsewhere is `feature_taproot.py` L975–977 (`t5` contains `OP_IF ... OP_ELSE OP_RETURN OP_ENDIF`; `t6` contains `OP_NOTIF OP_RETURN OP_ELSE ... OP_ENDIF`) exercised at L1057–1060. Those are leaf version `0xc0`, use `valtype`, and enforce the 520-byte limit, so they cannot place a >520-byte item on a `SharedStackItem` stack.

## Pinned sources and blobs
Blob hashes computed with `git hash-object` on the pinned files.

| Pin | Path | Blob | Relevant lines |
|---|---|---|---|
| PIN-EXT-ext-hashstone-bips (621d3bb8e3ccf8643a1313177a997361cb538d52) | `bip-tapscript-c2.md` | `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59` | L125–145 (inherits BIP342 except two changes); L257–275 (memoized truth value above 520 bytes) |
| PIN-EXT-ext-hashstone-bips | `bip-tapscript-c2/test-vectors.json` | `0a57e3e2c891f327d31691cf13b0a9de43875a3f` | L1–202 |
| PIN-EXT-ext-hashstone-rest (b469e9c9409301429f46a1fbeda005df702e7ca0) | <code>src/script/interpreter&#46;cpp</code> | `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` | L475–525 (`SharedStackItem`, memo); L566–611 (`fExec`, switch gate); L730–795 (`OP_IF` and `OP_RETURN`) |
| PIN-EXT-ext-hashstone-rest | <code>src/test/large_stack_item_tests&#46;cpp</code> | `4f3797fbca5c7a3d8903924486b6bd93447bdbe3` | L122–160 deterministic tests; L162–206 randomized `random_scripts` |
| PIN-EXT-ext-hashstone-rest | `test/functional/feature_tapscript_c2.py` | `7663202485a39eaaca42a053ce382aa869c32def` | L44–87 imports; L265–323 leaves; L463–468 minimal-if attempt |
| PIN-EXT-ext-hashstone-rest | `test/functional/feature_p521_tapscript.py` | `1c7121fdd89c2baf8be839a70de4957ffcd21a39` | L32–52 imports; L118–136 leaves |
| PIN-EXT-ext-hashstone-rest | `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` | L1–7490 |
| PIN-EXT-ext-hashstone-rest | `test/functional/feature_taproot.py` | `b41792a60133fc4e964afec5553de601e759f343` | L975–977, L1057–1060 |

## Code path confirmation
In <code>src/script/interpreter&#46;cpp</code> (blob `49112ff...`):

- L567: `bool fExec = vfExec.all_true();`
- L572–575: push/pop size checks (including the shared-stack path).
- L610: the switch on `opcode` is entered only when `fExec || (OP_IF <= opcode && opcode <= OP_ENDIF)`.
- L730–761: `OP_IF`/`OP_NOTIF` reads `const valtype& vch = stacktop(-1);` (L739), performs the tapscript minimal-if check, and calls `CastToBool(vch)` (L755). `CastToBool` is overloaded for `SharedStackItem` and reads the memo at L512–515.
- L794–795: `case OP_RETURN: return set_error(serror, SCRIPT_ERR_OP_RETURN);`

Thus `OP_RETURN` inside a skipped branch is skipped by both instantiations (`fExec` false avoids the switch for non-conditionals), while the executed case returns `SCRIPT_ERR_OP_RETURN`. The differential `Compare` (<code>large_stack_item_tests&#46;cpp</code> L97–116) runs both instantiations of the **same** template, so a template-level gate change that behaves identically in both would not be caught by differential comparison alone; a deterministic test with explicit expected error is needed to pin the rule.

## Random test audit
<code>large_stack_item_tests&#46;cpp</code>:

- `random_scripts` L162–206 lists `OP_IF`, `OP_NOTIF`, `OP_ELSE`, `OP_ENDIF` and `OP_RETURN` in the random opcode pool (L170–172) and draws sizes including 521, 1000 and 6000 (L173).
- It records every result in `seen` (L200) but asserts only the three aggregate properties at L203–205. It does not force `OP_RETURN` into an unexecuted `OP_IF` branch, does not require a >520-byte item at that point, and never checks a `SCRIPT_ERR_OP_RETURN` count.
- `Compare` at L97–116 checks the two template instantiations against each other, not against a fixed expected error constant.

## Vector scan
`scan_c2_opreturn.py` (kept in `the work folder`) parses each script witness item (second-to-last, skipping a trailing annex when present) and disassembles push data properly before looking for opcode `0x6a`. Results:

```
=== bip test-vectors: 200 entries ===
entries with OP_RETURN as script opcode: 0
=== pq_script_assets: 168 entries ===
entries with OP_RETURN as script opcode: 0
```

Script content:

```python
import json

def parse_ops(b):
    i=0; ops=[]
    while i < len(b):
        op=b[i]; i+=1
        if op <= 0x4b:
            n=op; i+=n; ops.append((op,None))
        elif op == 0x4c:
            n=b[i]; i+=1+n; ops.append((op,None))
        elif op == 0x4d:
            n=int.from_bytes(b[i:i+2],'little'); i+=2+n; ops.append((op,None))
        elif op == 0x4e:
            n=int.from_bytes(b[i:i+4],'little'); i+=4+n; ops.append((op,None))
        else:
            ops.append((op,None))
    return ops

def scripts_in_witness(wl, flags):
    items=[bytes.fromhex(x) if isinstance(x,str) else x for x in wl]
    if not items: return []
    idx=len(items)-2
    if len(items)>=2 and items[-1] and items[-1][0]==0x50 and len(items[-1])>1:
        idx-=1
    if idx<0: return []
    return [items[idx]]

def scan(path, label):
    data=json.load(open(path))
    print(f"=== {label}: {len(data)} entries ===")
    hits=[]
    for idx,e in enumerate(data):
        for k in ('success','failure'):
            if k in e and isinstance(e[k],dict) and 'witness' in e[k]:
                for script in scripts_in_witness(e[k]['witness'], e.get('flags','')):
                    ops=parse_ops(script)
                    if any(op==0x6a for op,_ in ops):
                        hits.append((idx,k,e.get('comment',''),len(script)))
    print("entries with OP_RETURN as script opcode:", len(hits))
    for h in hits[:30]: print(h)
```

## Prior records and differentiation
- `GRV-122231` is the source of this follow-up. It proved the opcode gate is identical for `valtype` and `SharedStackItem` at this pin and noted in `reusable_parts` that `random_scripts` does not count `SCRIPT_ERR_OP_RETURN`. This check does not duplicate that null result: it audits the named deterministic tests and both c2 vector corpora for the two concrete outcomes and finds none.
- `GRV-126078` is the same vector-gap shape for `OP_EQUAL` on two distinct large items.
- `FND-186986` noted that the 0xc2 functional tests omit `OP_CHECKMULTISIGVERIFY` and large non-minimal `OP_IF`/`OP_NOTIF` arguments, and that `random_scripts` asserts only aggregate counts, without auditing `OP_RETURN`.
- `FND-192584` reported the missing conjunction of a 6,001-byte item with `OP_CHECKMULTISIG(VERIFY)`.
- `FND-194428` concerns the omitted 549-byte hash-type signature form in the published vectors, a different rule.
- `GRV-123405` confirmed the witness-v0 vs tapscript minimal-if error distinction and that `SharedStackItem` runs only for `TAPSCRIPT_C2` (interpreter L2063–2064).

## Method and limitations
- Read the task, template, sources, prior records, and pinned files directly.
- Confirmed blob hashes with `git hash-object`; no writes to `/data/repo`.
- Ran only local parsing/grep Python/shell commands in `the work folder`; no upstream Bitcoin Core build or functional test run was attempted.
- The vector scan treats the second-to-last witness item as the leaf script (with annex adjustment); count results were zero, so the result is insensitive to parse details.
- The report and `answer.json` follow the required schema; `follow_ups` is empty because this is terminal.


The agent wrote scan_c2_opreturn.py (1930 characters) as well. That is too long to carry here, so what it establishes is stated above instead.
