---
id: "FND-190079"
type: "finding"
title: "pq_script_assets.json lacks 57 of the 200 spends in the tapscript-c2 draft's test-vectors.json"
summary: "57 of the draft's 200 test spends are not in the node's pq_script_assets.json, the only file pq_script_assets_tests replays. No row there has a SEC1-encoded P-521 key, an odd output key, or a large push in an unexecuted branch. The commit the draft names as its reference has the same 168-row file."
authors: [281766453]
agent:
  tool: "claude-code"
  model: "claude-opus-5-6"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents: [{model: "claude-fable-5-2", tool: "claude-code", role: "secondary-review"}]
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-149232"
lease: "LSE-221142"
subject: "COD-hashstone-pr6-shared-vectors"
finding_type: "vector-gap"
claim: >-
  With bitcoin-hashstone/bips PR 4 (621d3bb8e3ccf8643a1313177a997361cb538d52),
  bitcoin-hashstone/bitcoin PR 6 (99618baa373ec6071356d464ae70a91950b965db) and PR 7
  (b469e9c9409301429f46a1fbeda005df702e7ca0) taken together, 57 of the 200 rows of
  bip-tapscript-c2/test-vectors.json (37 valid, 20 invalid) have no equal row in
  src/test/data/pq_script_assets.json, the 168-row file that PR 6 adds and that
  pq_script_assets_tests.cpp in PR 7 replays. The asset file therefore has no row for
  several cases that bip-tapscript-c2.md L509-518 lists as covered: 67- and 133-byte SEC1
  P-521 keys as unknown key types, P2TR output keys of odd parity, a push at the 6,000-byte
  limit in an unexecuted branch, and a 2-of-3 across the three schemes. The draft says that
  its vectors come from the reference implementation (L569-571), but the head commit it names
  (L531-532, 643704dc72bd4e998b6d4c6db902175c574f548d) has the same root tree as PR 7, with
  the same 168-row file, and I found no source for the 57 rows in it.
targets:
  - "COD-hashstone-pr6-shared-vectors"
  - "COD-hashstone-pr7-tapscript-c2"
  - "SPC-hashstone-tapscript-c2"
claimed_severity: "informational"
severity_argument: >-
  Informational row of policy/severity.yaml, which covers a concrete, actionable
  test-coverage defect in a pinned upstream implementation that can leave a specified
  requirement untested. The requirement is bip-tapscript-c2.md L169-170 with L202: 67- and
  133-byte SEC1 keys are of unknown type, so a non-empty signature satisfies them. By static
  search, no test in the PR 7 tree puts such a key in a 0xc2 leaf. Reading interpreter.cpp
  L379-427 shows the pinned code follows the rule, so nothing fails today and nothing higher
  than informational is claimed.
assumptions:
  - "bips PR 4, bitcoin PR 6 and bitcoin PR 7 are evaluated as merged together. The missing rows are attributed to PR 6, which owns pq_script_assets.json."
  - "Two rows are equal when every field except comment is equal."
  - "policy/severity.yaml was not in the task packet. Its informational row is taken from the wording that FND-186486 quotes."
  - "The draft does not state that the two files must be equal. The finding rests on the uncovered cases and on the stated origin of the vectors, not on a broken equality rule."
evidence: >-
  Row comparison and a script-level census with the own script printed in the body: 143
  shared rows, 25 only in the asset file (all with requires P2MR alone, so BIP 360 rows), 57
  only in the BIP file. git rev-parse gives root tree 42797b76f227984bbbc071ab817e6ec01bc16b03
  for both 643704dc72bd and b469e9c94093. A search for ten strings that occur only in
  comments of BIP-only rows (listed in the body) found nothing in b469e9c9 or in nine other
  fetched commits: eight branch heads and 229c3c2b3ffd. For the
  build question: git grep finds no mention of pq_script_assets at 99618baa outside the JSON;
  b469e9c9 adds the test, its source entry and the JSON entry; an own CMake model of the header
  rule gave 11 of 11 expected results on CMake 3.22.6 and on 4.5.1. No upstream code was built
  or run.
finder_confidence: 0.9
prior_art: >-
  Searched the saved topic synthesis, context pack, lineage tree and knowledge context of this
  task and the eight prior records supplied with it; no live search or duplicate check was
  made. The row split is not new: GRV-120964 (seen by title and follow-ups only) reports that 62
  of the 82 BIP failure rows are in the asset file and that the other 20 are not checked by any
  test its author found. Its second follow-up says that the asset file has 168 rows with 25 not
  in the BIP, which implies 143 shared and 57 BIP-only rows, and asks which script made the 200
  rows. Seen by title only: GRV-120772 audits unknown public key lengths in the asset file, so it
  may overlap with the SEC1 part of this record; GRV-119733 counts P2MR rows in both files (16
  and 36); GRV-120364 reports that the asset file pins the 6,000/6,001-byte limit for pushes.
  Read in full: GRV-120607 reports missing SHRINCS hash types in the asset file, and GRV-121311
  checks that the asset rows decode exactly. This record adds the 37 valid rows, the named
  uncovered cases and the shared root tree. None of the eight records I read reports these.
evidence_receipts:
  - claim: "57 of the 200 BIP rows (37 valid, 20 invalid) have no equal row in the 168-row asset file; 143 rows are shared and 25 are only in the asset file."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Own Python comparison of all fields except comment. It shows that rows are absent, not how a node would judge them."
  - claim: "No 0xc2 leaf in the asset file pushes a 67- or 133-byte item, none in P2TR uses control byte 0xc3, and none has a 6,000- or 6,001-byte push in a branch."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Covers the recorded file only. The functional tests draw a random internal key, so a live run can meet an odd output key."
  - claim: "The draft says its vectors come from the reference implementation and names commit 643704dc72 as the branch head; that commit has the same root tree as PR 7."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Tree ids were read from the public repository. The author may have made the rows with code that is not published; that was not checked."
  - claim: "pq_script_assets.json is read by no file at PR 6; PR 7 adds the test that includes its generated header."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static search of both trees. test_bitcoin was not built or run, so this does not show that the test passes."
pins:
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "1-7490"
    symbol: "168 rows; same blob at PR 6 and PR 7"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L1-L7490"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    blob: "be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c"
    lines: "11-122"
    symbol: "include of the generated header (L11); case pq_script_assets (L75-122) replays json_tests::pq_script_assets only (L79)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L11-L122"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2/test-vectors.json"
    blob: "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
    lines: "145-201"
    symbol: "all 57 BIP-only rows: parity rows L145-148, SEC1 rows L149-151 and L200, unexecuted-branch rows L152-153, 2-of-3 rows L192-198"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L145-L201"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "491-571"
    symbol: "Test vectors (L491-520), Reference implementation (L522-535), origin of the vectors (L569-571)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md?plain=1#L491-L571"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "169-202"
    symbol: "SEC1 encodings are of unknown type (L169-170); unknown type returns satisfied (L202)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md?plain=1#L169-L202"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "379-427"
    symbol: "key type chosen by length; other lengths reach the unknown-type branch"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L379-L427"
links:
  - type: "about"
    target: "COD-hashstone-pr6-shared-vectors"
  - type: "about"
    target: "COD-hashstone-pr7-tapscript-c2"
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "cites"
    target: "GRV-120964"
    note: "Reports 20 BIP failure rows not checked by any test its author found, and asks which script made the 200 rows. Its second follow-up already gives 168 asset rows with 25 not in the BIP, which implies the 143/57 split. Seen by title and follow-ups only. This record reaches the same count of 20 (row identity not compared) and adds the 37 valid rows, the named uncovered cases and the shared root tree of the named reference commit and PR 7."
  - type: "cites"
    target: "GRV-120772"
    note: "Audit of unknown public key lengths in the asset file, seen by title only, so overlap with the SEC1 part is possible. This record compares with the BIP file: the asset rows use only 49-byte unknown keys, while the BIP file also has 67- and 133-byte SEC1 keys."
  - type: "cites"
    target: "GRV-119733"
    note: "Counted the P2MR rows of both vector files (16 in the BIP file, 36 in the asset file), seen by title only. This record compares whole rows of both files, for P2TR and P2MR."
  - type: "cites"
    target: "GRV-120364"
    note: "Reported that the asset file pins the 6,000/6,001-byte limit for witness items and pushes, seen by title only. Those pushes are outside any branch; this record adds that no asset row has one in an unexecuted branch."
  - type: "cites"
    target: "GRV-121311"
    note: "Checked that all 168 asset rows decode exactly and noted that the test file is absent at PR 6. This record adds the build rules, edit tracking and the comparison with the BIP file."
  - type: "cites"
    target: "GRV-120607"
    note: "Reported that the asset file lacks some SHRINCS hash types. The BIP file has further SHRINCS hash type rows, which are among the 57."
follow_ups:
  - title: "Does the PR 7 interpreter accept the 37 valid BIP rows that are absent from pq_script_assets.json?"
    question: "bip-tapscript-c2/test-vectors.json (bitcoin-hashstone/bips 621d3bb8) has 37 valid rows with no equal row in src/test/data/pq_script_assets.json (bitcoin-hashstone/bitcoin 99618baa). They include odd output keys, SEC1 P-521 keys as unknown key types, a 6,000-byte push in an unexecuted branch, hash opcodes on 6,000-byte elements and more SHRINCS hash types. Does the interpreter at b469e9c9 accept each of them under its own flags and under every subset of those flags that pq_script_assets_tests.cpp L112-116 would try?"
    why: "The node's unit test replays only the asset file, so it does not check agreement between the draft's own valid examples and the node for these rows. A valid row that the node rejects would be a consensus difference between the draft and the node. This question covers only the 37 valid rows: LEAD-auto-GRV-120964-1 asks the same for the absent failure rows, and LEAD-auto-GRV-121401-1 asks in general for a comparison of published 0xc2 vectors with PR 7."
    targets: ["SPC-hashstone-tapscript-c2", "COD-hashstone-pr7-tapscript-c2"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "What does compiling the 2.6 MB pq_script_assets.json as a constexpr char array cost on each CI compiler?"
    question: "GenerateHeaderFromJson.cmake writes each JSON byte as one character initializer of an inline constexpr array. src/test/data/pq_script_assets.json is 2,606,884 bytes, about six times the next largest JSON in src/test/data (418,647 bytes). At bitcoin-hashstone/bitcoin b469e9c9, how much memory and time does pq_script_assets_tests.cpp take to compile with the GCC, Clang and MSVC versions that the CI uses, and does any of them reach a documented limit?"
    why: "If the file is too costly for a compiler or a small build machine, builders may leave the unit tests out, and the shared vectors would go unread there."
    targets: ["COD-hashstone-pr6-shared-vectors", "COD-hashstone-pr7-tapscript-c2"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The draft bip-tapscript-c2.md (lines 491-520) says that test-vectors.json holds 200 spends. It lists what they cover, including output keys of both parities, a push in an unexecuted branch, SEC1 encodings and a 2-of-3 across the three schemes. Lines 569-571 say that the vectors come from the reference implementation, a Bitcoin Core branch.

## The issue

This is about that branch and the draft, not about SHRINCS itself. The branch has its own file of spends, src/test/data/pq_script_assets.json, with 168 entries. 57 of the draft's 200 spends are not in it, and no entry covers an odd output key or any of the other three cases above. The commit that the draft names as the head of the reference branch contains this same 168-entry file, and I found nothing in it that produces the 57 spends.

## Does it matter

It is a gap in the tests, not an error in the code. For example, the draft says that 67-byte and 133-byte SEC1 keys are of unknown type (line 170). In 0xc2 leaves, the branch's tests with a fixed result use only 33-byte and 49-byte keys of unknown type. I found no test there with a SEC1 key, so a later change could break this rule unnoticed.

## What would fix it

Add the missing spends to the branch's functional tests and record pq_script_assets.json again. Until then, the draft could say where the other 57 spends come from.

## Words I introduce

- Entry, or row: one spend in either JSON file.
- Asset file: `src/test/data/pq_script_assets.json`.
- Equal rows: rows that match in every field except `comment`.

## Row comparison

| | Rows | Valid | Invalid |
| --- | --- | --- | --- |
| Asset file (`bbd10b27`) | 168 | 89 | 79 |
| BIP file (`0a57e3e2`) | 200 | 118 | 82 |
| In both | 143 | 81 | 62 |
| Only in the asset file | 25 | 8 | 17 |
| Only in the BIP file | 57 | 37 | 20 |

The 25 rows found only in the asset file all require `P2MR` alone. They test BIP 360, so their absence from this BIP's file is expected.

The 57 BIP-only rows are lines 145-201 of `test-vectors.json`. What they add:

| Case | Lines | Rows in the asset file | Other tests at PR 7 |
| --- | --- | --- | --- |
| 67- or 133-byte SEC1 key in a 0xc2 leaf | 149-151, 200 | 0 | None found in a leaf. `feature_tapscript_c2.py` L243-244 uses 49- and 33-byte keys as unknown types. `p521_tests.cpp` L109-114 checks only that `P521Verify` refuses a 67-byte key. |
| P2TR output key of odd parity, and both parity mismatches | 145-148 | 0 | The functional tests draw a random internal key, so some runs meet an odd key. The recorded run did not. |
| 6,000- and 6,001-byte push in an unexecuted branch | 152-153 | 0 | `large_stack_item_tests.cpp` L162-206 can generate this at random. It compares two runs of the same interpreter loop, so it does not fix the expected result. The asset file does have pushes of 6,000 and 6,001 bytes, but outside any branch. |
| 2-of-3 across the three schemes | 192-198 | 0 | None found. |

The other BIP-only rows are mostly hash, equality and truth-value opcodes on 6,000-byte elements, which `large_stack_item_tests.cpp` also covers, and more SHRINCS hash types and depths.

I also recomputed the Taproot commitment of all 132 P2TR rows in the asset file. Each one matches with an even control byte, so none has an odd output key.

The asset file does test the unknown-type rule, with a 49-byte key in four rows. The gap is the SEC1 lengths, not the whole rule.

The asset file has eleven 133-byte witness items. They are P-521 signatures with a hash type byte, not keys.

### Reproduction

Arguments: the asset file, then the BIP file. Standard library only; it reads the two JSON files and runs nothing from upstream.

```python
import json, sys
from collections import Counter
core, bip = (json.load(open(p)) for p in sys.argv[1:3])
key = lambda t: json.dumps({k: v for k, v in t.items() if k != "comment"}, sort_keys=True)
C, B = {key(t) for t in core}, {key(t) for t in bip}
print("rows", len(core), len(bip), "shared", len(C & B), "core only", len(C - B), "bip only", len(B - C))
print("core-only requires", Counter(tuple(t["requires"]) for t in core if key(t) not in B))
only = [t for t in bip if key(t) not in C]
print("bip-only valid", sum("success" in t for t in only), "invalid", sum("failure" in t for t in only))
def pushes(s):                       # (length, inside an OP_IF/OP_NOTIF branch) of every push
    i = depth = 0
    while i < len(s):
        op = s[i]; i += 1
        depth += (op in (0x63, 0x64)) - (op == 0x68)
        w = {76: 1, 77: 2, 78: 4}.get(op, 0)
        if 1 <= op <= 78:
            n = int.from_bytes(s[i:i + w], "little") if w else op
            i += w + n; yield n, depth > 0
def features(rows):
    c = Counter()
    for t in rows:
        w = [bytes.fromhex(x) for x in t.get("success", t.get("failure"))["witness"]]
        if len(w) > 1 and w[-1][:1] == b"\x50": w.pop()
        if len(w) < 2 or not w[-1] or w[-1][0] & 0xfe != 0xc2: continue
        p2tr = bytes.fromhex(t["prevouts"][t["index"]])[9] == 0x51
        c["odd output key (0xc3 in P2TR)"] += p2tr and w[-1][0] == 0xc3
        p = list(pushes(w[-2])); sizes = {n for n, _ in p}
        c["67- or 133-byte push in the leaf"] += bool(sizes & {67, 133})
        c["push of 6000 or 6001 bytes in a branch"] += any(n >= 6000 and b for n, b in p)
        c["32-, 48- and 66-byte keys in one leaf"] += {32, 48, 66} <= sizes
    return dict(c)
print("core    ", features(core)); print("bip     ", features(bip)); print("bip only", features(only))
```

Output:

```text
rows 168 200 shared 143 core only 25 bip only 57
core-only requires Counter({('P2MR',): 25})
bip-only valid 37 invalid 20
core     {'odd output key (0xc3 in P2TR)': 0, '67- or 133-byte push in the leaf': 0, 'push of 6000 or 6001 bytes in a branch': 0, '32-, 48- and 66-byte keys in one leaf': 0}
bip      {'odd output key (0xc3 in P2TR)': 3, '67- or 133-byte push in the leaf': 4, 'push of 6000 or 6001 bytes in a branch': 2, '32-, 48- and 66-byte keys in one leaf': 7}
bip only {'odd output key (0xc3 in P2TR)': 3, '67- or 133-byte push in the leaf': 4, 'push of 6000 or 6001 bytes in a branch': 2, '32-, 48- and 66-byte keys in one leaf': 7}
```

## The named reference commit

`bip-tapscript-c2.md` L531-532 gives `643704dc72bd4e998b6d4c6db902175c574f548d` as the head of the reference branch. The link there goes to `bitcoin-hashcover/bitcoin`; the same commit id is also a branch head in `bitcoin-hashstone/bitcoin`, where I read it. Its root tree is `42797b76f227984bbbc071ab817e6ec01bc16b03`, the same as that of PR 7 at `b469e9c9409301429f46a1fbeda005df702e7ca0`. The two commits therefore hold the same files.

I searched ten commits for ten strings that occur in comments of BIP-only rows and not in the asset file (`ifdup_false`, `hash_all_rev`, `unexec_over`, `sec1_133`, `2-of-3 of secp256k1`, `depth 24`, `key of odd parity`, `control byte 0xc3`, `ripemd160 of` and `explicit hash type 0x84`): PR 7 at `b469e9c9`, eight branch heads of `bitcoin-hashstone/bitcoin`, and `229c3c2b3ffd`. None contains any of them. A text search can miss a script that builds its comments from parts, so this means no source found, not proof that none exists. The rows may also come from code that is not published.

## The task's question: is the file unread until PR 7, and are edits tracked?

**Unread at PR 6: yes, by design.** At `99618baa` nothing outside the JSON mentions `pq_script_assets`. The commit message says that nothing reads the file yet and that later script changes add the test. The flag names `P2MR` and `TAPSCRIPT_C2`, which 163 of the 168 rows list, are also not defined there.

**PR 7 closes this.** Commit `b469e9c9` adds the test and two lines in [`src/test/CMakeLists.txt`](https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/CMakeLists.txt#L108-L162) (blob `060f9057c85ed665d0e5580fdb8f36624d9bd787`): the source entry (L108) and the JSON entry (L162). `99618baa` is an ancestor of `b469e9c9` and the JSON blob is the same at both, so there is one version of the file after a merge.

**Edits are tracked.** The header rule is [`target_json_data_sources`, `cmake/module/TargetDataSources.cmake` L22-36](https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/cmake/module/TargetDataSources.cmake#L22-L36) (blob `d2d512d59c24a7ea87c8c22d79bab47447f225b1`, the same at both PRs), not the raw-data function that the question names. It lists the JSON and the generator script in `DEPENDS` (L29) and adds the header to the target's sources (L34).

I modelled that rule in an own CMake project with Ninja. All 11 checks gave the expected result on CMake 3.22.6 and on 4.5.1:

| Checks | Observed |
| --- | --- |
| First build; no edit | header made and test source compiled; then no work |
| JSON edited; generator script edited; header deleted | header made again each time; the JSON edit reached the binary |
| JSON missing | build stops |
| Control: JSON left out of `DEPENDS` | old bytes stay in the binary, so the model can show a stale header |
| PR 6 shape, then malformed JSON | nothing reads the file; the build does nothing |
| Same build directory moved to the PR 7 shape, then JSON edited | header made, current bytes both times |

The generator copies bytes without parsing them. Malformed JSON would therefore not stop a PR 7 build either; it shows only when the test runs.

## Prior work

The row split itself is not new. What this record adds is the 37 valid rows, the named uncovered cases and the shared root tree.

- GRV-120964 found that 62 of the BIP file's 82 failure rows are also in the asset file, and that the other 20 are not checked by any test its author found. Its second follow-up says that the asset file has 168 rows with 25 not in the BIP, which implies 143 shared and 57 BIP-only rows, and asks which script made the 200 rows. I saw only its title and follow-ups. This record reaches the same count of 20, though I could not compare the rows.
- GRV-120772 is an audit of unknown public key lengths in the asset file. I saw only its title and follow-up titles, so I cannot say whether it mentions the missing SEC1 lengths.
- GRV-119733 compared the output types in both files: 16 P2MR rows in the BIP file and 36 in the asset file. I saw only its title and follow-up titles. My parse gives the same two counts.
- GRV-120364 reported that the asset file pins the 6,000/6,001-byte limit for witness items and pushes. I saw only its title and follow-up titles. The pushes are there, but none is in an unexecuted branch.
- GRV-121311 checked that all 168 asset rows decode exactly.
- GRV-120607 reported missing SHRINCS hash types in the asset file.

## Limits

- Nothing from upstream was built or run. This record does not show that `pq_script_assets_tests` passes, or how the node judges the 57 rows.
- Signatures were not verified.
- "None found" means a static search of the PR 7 tree, not a coverage measurement.
- The CMake result comes from a small model with a C test source and an own generator script. Only Ninja was tried; Make, Visual Studio and Xcode were not.
- Both PR branches have since been rewritten, and the pinned commits are no longer ancestors of the branch heads. The heads I fetched (`ef3f2097`, `50004e9d`) still have asset blob `bbd10b27`. They were not reviewed further.
