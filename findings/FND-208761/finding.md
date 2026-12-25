---
id: FND-208761
type: finding
title: No positive test accepts a reference to an input index at or above 256
summary: edges.py line 81 tests index 256 only as an out-of-range rejection in a two-input transaction, and check.py never builds 257 inputs, so a verifier adding a cap of 256 passes every sharing test yet rejects a valid reference to input 256 that model.py accepts.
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
task: TASK-130902
lease: LSE-244407
finding_type: vector-gap
claim: 'The sharing tests never accept a reference with an input index at or above 256: edges.py line 81 tests index 256 only as an out-of-range rejection in a two-input transaction, and check.py builds at most 50 inputs, so a verifier that adds a cap of 256 passes every sharing test but rejects a valid reference to input 256 in a 257-input transaction that model.py accepts.'
targets:
- SPC-anthropic-000011-extensions
- SPC-anthropic-000011-vectors-lean
claimed_severity: informational
assumptions:
- 'Read at PIN-R4-anthropic-000011 (anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9). Blob hashes checked with git hash-object: model.py 29d900b21543886f97627cca8a37d82099c255d2, check.py 00660b02ae18a725dc3d4725aa31f5938773509a, edges.py 1e9fa57a627577865b31ff53f8b44d57fab785e5, mutants.py c33811fe1bc952f5413cdcc5543de4ba32b1310a, f-sharing.md a20f6201feb7cf15dac8b591e2761af8e6ff097e.'
- All test runs were made on copies of the pinned sharing scripts under the work folder; no pinned file was modified.
- The full 1,000,000-mutant check.py run was not executed. I ran check.vector, check.weights, check.attacks and check.fuzz('proposed', 1000), which is the exact set mutants.py runs, and ran edges.py separately.
- The fuzzer input bound follows from check.py line 468 (random_tx draws 1 to 5 inputs), line 589 (each mutant applies 1 to 3 mutations) and lines 541-543 (op 11 adds another transaction's inputs, at most 5), so a mutated transaction has at most 20 inputs.
evidence: 'Pinned lines and blobs: model.py 29d900b2 lines 48-49 define num as int.from_bytes(b,''little'') (unsigned), lines 240-241 decode arg[1:3] and arg[3:5] and require length==5, j < len(tx.ins) and k < len(tx.ins[j].witness), and lines 321-331 catch Invalid and return False; f-sharing.md a20f6201 line 12 fixes input index as two bytes, line 23 says integers are little-endian and an out-of-range index aborts, and line 45 says the position is unsigned; edges.py 1e9fa57a lines 76-82 build a two-input transaction and assert checked(...) is None for reference(0,2,0), reference(0,0,3), reference(0,256,0), reference(0,0,256), reference(0,1,0), i.e. index 256 appears only as an expected rejection; lines 85-87 test target first-byte record types, not index values. check.py 00660b02 lines 45-46 build references with le(i,2); line 226 weights loops n in (1,2,5,10,20,50); line 468 random_tx uses n = rng.randint(1,5); lines 522, 536-537, 541-543, 571 generate or delete references only at small
  indices. mutants.py c33811fe lines 2 and 77-93 mutate model.py source and run only check.vector, check.weights, check.attacks and check.fuzz(''proposed'',1000); its 29 harmful changes in lines 15-50 include ''bytes may follow a reference'' (line 23) but no change to the index bounds or high byte.


  Commands and results in the work folder. Baseline copies in sandbox/: unmodified edges.py passes; check.fuzz(''proposed'',1000) gives mutants 50000, accepted 959, unauthorized 0, malleated 0, chain split 0. An instrumented copy of the same 50,000 mutants observed 24,002 five-byte reference arguments, 394 with input index >= len(ins), 116 with witness element index >= len(witness[j]), and 12 with a high-bit index (largest input index 32772, largest witness index 32769); all were rejected by model.py with no IndexError.


  Wrong versions run in copies: dropping the j<len/k<len bounds raises IndexError at model.py line 242 and fails edges.py line 81; changing < to <= raises IndexError at line 241 and fails edges.py line 81; decoding only the low byte (arg[1:2], arg[3:4]) fails edges.py line 81 with AssertionError because reference(0,256,0) binds to the record at input 0; decoding both indices as signed 16-bit passes edges.py but crashes check.fuzz 1000 at model.py line 241 with IndexError on a high-bit index (so it is caught). The variant adding an extra j < 256 condition in line 241 (sb_cap256/model.py) passes edges.py and check.vector, check.weights, check.attacks and check.fuzz(''proposed'',1000) with caught=[] and the same fuzz counts as baseline. A direct probe sb_probe256.py builds a 257-input transaction with a record at input 256 and a matching 5-byte reference at index 256: the unmodified model ACCEPTS it and the cap-256 variant REJECTS it with Invalid.


  Separate observation, not part of this claim: mutants.py line 51 says of its three HARMLESS entries ''no test should notice them'', but removing the record-type check at model.py line 221 (the third entry, line 59) fails edges.py line 87 (AssertionError), while mutants.py''s own check.py functions still pass; the edges test asserts at lines 85-87 that a reference resolves only when the target element''s first byte is a record type.'
finder_confidence: 0.93
prior_art: 'GRV-119271 already records that a reference uses fixed 2-byte little-endian input and element indices and that model.py rejects out-of-range indices, including its own synthetic probe accepting index 256 in a 257-input transaction; GRV-133465 records that mutants.py builds no transactions and only edits model.py. This check extends those records by establishing the test-coverage boundary they leave open: no sharing test accepts a reference whose input index has a nonzero high byte, so a verifier adding a 256 cap survives edges.py and the check.py entry points; I verified that by running both against a modified model, and I also verified that the bounds, low-byte-truncation and signed-decode wrong versions are caught.'
follow_ups:
- title: Which harmful changes in mutants.py are caught only by edges.py?
  question: In notes/000011-bitcoin-upgrade/scripts/sharing/mutants.py lines 84-92 the runner calls check.py's vector, weights, attacks and fuzz but not edges.py; which of the 29 harmful changes in lines 15-50 fail scripts/sharing/edges.py while surviving all four check.py entry points?
  why: Any such change is missed by mutants.py's own runner but caught by the full sharing suite, which would qualify the saved 'noticed' and 'harmless' classifications and show which changes need edges.py.
  targets:
  - SPC-anthropic-000011-extensions
  - SPC-anthropic-000011-vectors-lean
  severity_guess: informational
  suggested_kind: lead-research
- title: Does Lean Witness/Sharing.lean test any reference with a nonzero or high-byte input index?
  question: In notes/000011-bitcoin-upgrade/lean/Witness/Sharing.lean line 35, ref k is [0x21, 0, 0, k, 0] with input index 0 and a UInt8 element index; does any pinned Lean witness or test construct a reference to another input, an out-of-range index, or an index with the high bit set?
  why: If the Lean witnesses only use input index 0 and a one-byte element index, then like the Python sharing tests they do not exercise the two-byte reference index range on an accepting path.
  targets:
  - SPC-anthropic-000011-vectors-lean
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/model.py
  blob: 29d900b21543886f97627cca8a37d82099c255d2
  lines: 44-49
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/model.py#L44-L49
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/model.py
  blob: 29d900b21543886f97627cca8a37d82099c255d2
  lines: 239-243
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/model.py#L239-L243
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/model.py
  blob: 29d900b21543886f97627cca8a37d82099c255d2
  lines: 321-331
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/model.py#L321-L331
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/appendices/f-sharing.md
  blob: a20f6201feb7cf15dac8b591e2761af8e6ff097e
  lines: 11-23
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/f-sharing.md#L11-L23
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/appendices/f-sharing.md
  blob: a20f6201feb7cf15dac8b591e2761af8e6ff097e
  lines: '45'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/f-sharing.md#L45
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/edges.py
  blob: 1e9fa57a627577865b31ff53f8b44d57fab785e5
  lines: 76-88
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/edges.py#L76-L88
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/check.py
  blob: 00660b02ae18a725dc3d4725aa31f5938773509a
  lines: 45-46
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/check.py#L45-L46
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/check.py
  blob: 00660b02ae18a725dc3d4725aa31f5938773509a
  lines: 92-99
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/check.py#L92-L99
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/check.py
  blob: 00660b02ae18a725dc3d4725aa31f5938773509a
  lines: 226-227
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/check.py#L226-L227
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/check.py
  blob: 00660b02ae18a725dc3d4725aa31f5938773509a
  lines: 431-438
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/check.py#L431-L438
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/check.py
  blob: 00660b02ae18a725dc3d4725aa31f5938773509a
  lines: '468'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/check.py#L468
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/check.py
  blob: 00660b02ae18a725dc3d4725aa31f5938773509a
  lines: 511-543
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/check.py#L511-L543
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/check.py
  blob: 00660b02ae18a725dc3d4725aa31f5938773509a
  lines: 562-575
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/check.py#L562-L575
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/mutants.py
  blob: c33811fe1bc952f5413cdcc5543de4ba32b1310a
  lines: 14-60
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/mutants.py#L14-L60
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/sharing/mutants.py
  blob: c33811fe1bc952f5413cdcc5543de4ba32b1310a
  lines: 77-93
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/mutants.py#L77-L93
links:
- type: about
  target: SPC-anthropic-000011-extensions
- type: cites
  target: GRV-119271
- type: cites
  target: GRV-133465
---

# No positive test accepts a reference to an input index at or above 256

## What the text says

scripts/sharing/model.py, lines 240-241, decodes a reference's input index and witness element index as 2-byte little-endian unsigned integers and requires the input index to be below the input count. appendices/f-sharing.md, line 12, gives each index two bytes, and line 23 says integers are little-endian and a reference aborts only if an index is out of range.

## The issue

The sharing tests never accept a valid reference whose input index has a nonzero high byte. scripts/sharing/edges.py, line 81, supplies index 256 only in a two-input transaction, where rejection is expected, and scripts/sharing/check.py builds transactions with at most 50 inputs in weights (line 226) and at most about 20 in the fuzzer (lines 468 and 541-543), so every accepted reference uses an index below 256. A verifier that adds an extra cap of 256 passes every sharing test while rejecting a valid reference to input 256 in a 257-input transaction, which the model accepts.

## Does it matter

A verifier implementation that treats the input index as one byte, or caps it at 256, passes all sharing tests yet disagrees with the two-byte rule on transactions with more than 256 inputs. The suite therefore does not establish the upper byte of the reference input index.

## What would fix it

Add a positive test with at least 257 inputs in scripts/sharing/edges.py that places a valid record and a matching reference at input index 256, asserting acceptance; add a mutant in scripts/sharing/mutants.py that rejects input indices at or above 256.

## Words I introduce

None.

# LSE-244407 working notes — TASK-130902

Baseline R4, pin `PIN-R4-anthropic-000011` (anthropics/crypto-notes commit
`a9d52cd52f439085d5bcb306a8c318cd258878e9`).

## Files read and blobs

| File | Blob | Lines read |
|---|---|---|
| `notes/000011-bitcoin-upgrade/scripts/sharing/model.py` | `29d900b21543886f97627cca8a37d82099c255d2` | 1-331 |
| `notes/000011-bitcoin-upgrade/scripts/sharing/check.py` | `00660b02ae18a725dc3d4725aa31f5938773509a` | 1-619 |
| `notes/000011-bitcoin-upgrade/scripts/sharing/mutants.py` | `c33811fe1bc952f5413cdcc5543de4ba32b1310a` | 1-103 |
| `notes/000011-bitcoin-upgrade/scripts/sharing/edges.py` | `1e9fa57a627577865b31ff53f8b44d57fab785e5` | 1-114 |
| `notes/000011-bitcoin-upgrade/appendices/f-sharing.md` | `a20f6201feb7cf15dac8b591e2761af8e6ff097e` | 1-101 |
| `notes/000011-bitcoin-upgrade/lean/Proof/Sharing.lean` | — | 1-111 |
| `notes/000011-bitcoin-upgrade/lean/Witness/Sharing.lean` | — | 20-60, 110-140 |

All blobs above (except Lean files) were checked with `git hash-object` against
the pinned copies. `mutants.toml` lines 21-24, `scripts/run.sh`, `check.sh`
lines 29-39 and `results/mutants-sharing.txt` were read to see which tests the
sharing suite runs.

## Lead answer: out-of-bounds, negative and overflow reference indices

- `model.py` L44-49: `le` is `n.to_bytes(width,"little")`; `num` is
  `int.from_bytes(b,"little")`, unsigned.
- `model.py` L240-241: `j, k = num(arg[1:3]), num(arg[3:5])`;
  `need(length == 5 and j < len(self.tx.ins) and k < len(self.tx.ins[j].witness))`.
  Python's short-circuit keeps `tx.ins[j]` from being indexed when `j >= len`.
- `model.py` L321-331: `valid()` catches `Invalid` and returns `False`.
- `f-sharing.md` L12 fixes two bytes per index; L23 says little-endian and
  out-of-range aborts; L45 says the position is unsigned.
- `check.py` L45-46 `reference(kind,i,slot)` packs with `le(i,2) + le(slot,2)`,
  which would raise `OverflowError` for negative or >= 2^16 indices, but no
  call site passes such values (L87, L118, L289, L363, L373, L379, L432, L522,
  L571 all use in-range indices).
- `2^16` and `0xffffffff` cannot fit a 2-byte index field: a longer payload
  fails `length == 5` at L241. Unsigned `0xffff` decodes to 65535 and is
  rejected as out of range.
- `mutants.py` builds no transactions and no references: it edits `model.py`
  source and runs `check.vector`, `check.weights`, `check.attacks` and
  `check.fuzz("proposed", 1000)` (L2, L77-93). Its 29 harmful changes include
  only the reference length mutant L23, not bounds or sign handling.

## Empirical runs (copies under the work folder)

- Baseline `edges.py`: passes. Baseline `check.fuzz("proposed", 1000)`:
  mutants 50000, accepted 959, unauthorized 0, malleated 0, chain split 0.
- Instrumented 50,000 mutants: 24,002 five-byte references, 394 with
  `j >= len(ins)`, 116 with `k >= len(witness[j])`, 12 with high-bit index
  (max input index 32772, max witness index 32769). No `IndexError`.
- Wrong-version checks:
  - bounds removed -> `edges.py` L81 `IndexError` at `model.py` L242;
  - `<` changed to `<=` -> `edges.py` L81 `IndexError` at L241;
  - low-byte-only decode (`num(arg[1:2])`, `num(arg[3:4])`) -> `edges.py`
    L81 `AssertionError` (index 256 binds to input 0's record);
  - signed 16-bit decode -> `edges.py` passes, `check.fuzz` 1000 crashes with
    `IndexError` at L241 on a high-bit index;
  - extra `j < 256` cap -> `edges.py` passes and `check.vector/weights/attacks/
    fuzz(1000)` all pass with baseline counts, but a 257-input transaction with
    a valid record and reference at input 256 is ACCEPTED by the unmodified
    model and REJECTED by the capped model (`sb_probe256.py`).

## Filed finding

Vector gap: the sharing tests never accept a reference whose input index has a
nonzero high byte. `edges.py` L81 tests index 256 only as an expected rejection
in a 2-input transaction; `check.py` uses at most 50 inputs (L226) and about 20
in fuzz (L468, L541-543, L589), so every accepted reference has `j < 256`.
A verifier adding a `j < 256` cap passes every pinned sharing test.

## Separate observation (not filed as the claim)

`mutants.py` L51 says of the three `HARMLESS` entries "no test should notice
them". Removing the record-type check at `model.py` L221 (the third entry, L59)
fails `edges.py` L87 with `AssertionError` for a non-record first byte, while
the `check.py` entry points in `mutants.py`'s runner still report it as not
noticed. Verified in `sb_harmless3/`. This is a distinct discrepancy worth
recording separately.

## Notes on prior records

The earlier contributor note in `notes.md` (same task, unfiled) said "Not a
defect: without the bounds, Python indexing would raise IndexError or read the
wrong element rather than accept silently." That is true for the bounds mutant,
and `edges.py` does catch it; the actual uncovered case is the opposite kind of
wrong version: one that adds a cap of 256 and therefore rejects a valid
high-byte index while satisfying every existing rejection test.


## Script mutants.py

```python
#!/usr/bin/env python3
"""Break model.py one line at a time, and report which parts of check.py notice (Appendix F).

python3 mutants.py    (five minutes on one core)
"""

import contextlib
import io
import sys
from multiprocessing import Pool
from pathlib import Path
from types import ModuleType

SHRINCS = "self.check_shrincs(key[:48], m, arg, length)"
MUTANTS = [  # what breaks, the text replaced, and its replacement
    ("nothing", "", ""),
    ("the sighash need not be listed", " and m in hashes)", ")"),
    ("a record's signature is unchecked", "self.verify(key, list_hash(key, hashes), e[p + 2 : end])", "pass"),
    ("only the first sighash is signed", "key, *hashes)", "key, *hashes[:1])"),
    ("the list is signed in sorted order", "key, *hashes)", "key, *sorted(hashes))"),
    ("the list is signed as a set", "key, *hashes)", "key, *sorted(set(hashes)))"),
    ("bytes may follow a record", "need(end == length)", "pass"),
    ("bytes may follow a reference", "length == 5 and ", ""),
    ("only the record flag is signed", "else kind]", "else kind & ~REFERENCE]"),
    ("only the reference flag is signed", "else kind]", "else kind & ~RECORD]"),
    ("a hybrid's EC part is unchecked", " and arg[length:] == sign(key[-66:], m, 132)", ""),
    (
        "a reference needs its target's script to run",
        "signer, hashes, _ =",
        "need(self.rules.upgraded or SUCCESS not in parse(self.tx.ins[j].parts()[1])); signer, hashes, _ =",
    ),
    ("references are cached", SHRINCS, f"(m, arg) in SEEN or {SHRINCS}; arg[0] & REFERENCE and SEEN.add((m, arg))"),
    ("records are not cached", "if e not in self.opened:", "if True:"),
    ("there is no budget", "need(budget >= 0)", "pass"),
    ("the reserved type is never enforced", "if reserved and not self.rules.upgraded", "if reserved"),
    ("old nodes reject five-byte signatures", "return 50 * bool(arg)", "need(len(arg) != 5); return 50 * bool(arg)"),
    ("hash locks are unchecked", "need(pop() == pop())", "pop(), pop()"),
    ("the Merkle path is unchecked", "need(node == x.root)", "pass"),
    ("the sighash omits the outputs", "m.append(sha(*tx.outs))", "pass"),
    ("... the one output of SINGLE", "m.append(sha(tx.outs[i]))", "pass"),
    ("... the outpoints", "lambda y: y.outpoint,", ""),
    ("... the outpoint of ANYONECANPAY", "m.append(x.outpoint + ", "m.append("),
    ("... the amounts", "lambda y: le(y.amount, 8),", ""),
    ("... the sequence numbers", "lambda y: le(y.sequence, 4),", ""),
    ("... the lock time", ", le(tx.locktime, 4)]", "]"),
    ("... the input's index", "else le(i, 4))", 'else b"")'),
    ("... the annex", "m.append(sha(var(annex)))", "pass"),
    ("... the leaf", "leaf_hash(control[0], code), b", "b"),
    ("... the code separator", "le(codesep, 4))", 'b"")'),
]
# The proofs of Appendix F hold without these parts of the rule, so no test should notice them.
HARMLESS = [
    # The check already compares the record's key with the script's, and verifies under it.
    ("the list's hash omits the key", '"SharedSig", key,', '"SharedSig",'),
    # The two hashes' inputs differ in length (see lengths). The tag keeps them apart if sighashes grow.
    ("the list's hash has the sighash's tag", '"SharedSig"', '"TapSighash"'),
    # That byte is outside the signed list. An ordinary argument cannot be altered to hold a record,
    # and a reference is too short to.
    ("a reference ignores its target's first byte", " and e[0] & FLAGS == RECORD and e[0] & ~FLAGS in TYPES", ""),
]


def lengths():
    """The lengths, modulo 32, of what is hashed to make a sighash. A key and a list give 16."""
    import model

    seen, tagged = set(), model.tagged
    model.tagged = lambda tag, *parts: seen.add((tag, len(b"".join(parts)) % 32)) or tagged(tag, *parts)
    for annex in ([], [b"\x50"]):
        tx = model.Tx([model.Input(bytes(36), bytes(32), [b"", b"\xc2"] + annex)], [b""])
        for kind in model.TYPES:
            for flag in (0, model.RECORD, model.REFERENCE):
                model.sighash(tx, 0, kind | flag)
    return sorted(n for tag, n in seen if tag == b"TapSighash")


def run(name, old, new):
    text = Path("model.py").read_text()
    assert not old or text.count(old) == 1, name
    model = sys.modules["model"] = ModuleType("model")
    exec(text.replace(old, new) + "\nSEEN = set()\n" if old else text, model.__dict__)
    import check

    caught = []
    for part in (check.vector, check.weights, check.attacks):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                part()
        except AssertionError:
            caught.append(part.__name__)
    seen = check.fuzz("proposed", 1000)
    caught += [f"{seen[c]} {c}" for c in ("unauthorized", "malleated", "chain split") if seen[c]]
    return f"{name:46}{', '.join(caught) or 'not noticed'}"


if __name__ == "__main__":
    print("Tests that fail, and what the fuzzer counts in 50,000 mutated transactions\n")
    with Pool(maxtasksperchild=1) as pool:
        rows = pool.starmap(run, MUTANTS + HARMLESS, 1)
    print(*rows[: len(MUTANTS)], "\nHarmless changes\n", *rows[len(MUTANTS) :], sep="\n")
    print("\nA sighash's input has", " or ".join(map(str, lengths())), "bytes modulo 32, and a list's has 16.")
    unnoticed = [row.endswith("not noticed") for row in rows]
    assert unnoticed == [True] + [False] * (len(MUTANTS) - 1) + [True] * len(HARMLESS) and 16 not in lengths()
```


## Script mutants.py

```python
#!/usr/bin/env python3
"""Break model.py one line at a time, and report which parts of check.py notice (Appendix F).

python3 mutants.py    (five minutes on one core)
"""

import contextlib
import io
import sys
from multiprocessing import Pool
from pathlib import Path
from types import ModuleType

SHRINCS = "self.check_shrincs(key[:48], m, arg, length)"
MUTANTS = [  # what breaks, the text replaced, and its replacement
    ("nothing", "", ""),
    ("the sighash need not be listed", " and m in hashes)", ")"),
    ("a record's signature is unchecked", "self.verify(key, list_hash(key, hashes), e[p + 2 : end])", "pass"),
    ("only the first sighash is signed", "key, *hashes)", "key, *hashes[:1])"),
    ("the list is signed in sorted order", "key, *hashes)", "key, *sorted(hashes))"),
    ("the list is signed as a set", "key, *hashes)", "key, *sorted(set(hashes)))"),
    ("bytes may follow a record", "need(end == length)", "pass"),
    ("bytes may follow a reference", "length == 5 and ", ""),
    ("only the record flag is signed", "else kind]", "else kind & ~REFERENCE]"),
    ("only the reference flag is signed", "else kind]", "else kind & ~RECORD]"),
    ("a hybrid's EC part is unchecked", " and arg[length:] == sign(key[-66:], m, 132)", ""),
    (
        "a reference needs its target's script to run",
        "signer, hashes, _ =",
        "need(self.rules.upgraded or SUCCESS not in parse(self.tx.ins[j].parts()[1])); signer, hashes, _ =",
    ),
    ("references are cached", SHRINCS, f"(m, arg) in SEEN or {SHRINCS}; arg[0] & REFERENCE and SEEN.add((m, arg))"),
    ("records are not cached", "if e not in self.opened:", "if True:"),
    ("there is no budget", "need(budget >= 0)", "pass"),
    ("the reserved type is never enforced", "if reserved and not self.rules.upgraded", "if reserved"),
    ("old nodes reject five-byte signatures", "return 50 * bool(arg)", "need(len(arg) != 5); return 50 * bool(arg)"),
    ("hash locks are unchecked", "need(pop() == pop())", "pop(), pop()"),
    ("the Merkle path is unchecked", "need(node == x.root)", "pass"),
    ("the sighash omits the outputs", "m.append(sha(*tx.outs))", "pass"),
    ("... the one output of SINGLE", "m.append(sha(tx.outs[i]))", "pass"),
    ("... the outpoints", "lambda y: y.outpoint,", ""),
    ("... the outpoint of ANYONECANPAY", "m.append(x.outpoint + ", "m.append("),
    ("... the amounts", "lambda y: le(y.amount, 8),", ""),
    ("... the sequence numbers", "lambda y: le(y.sequence, 4),", ""),
    ("... the lock time", ", le(tx.locktime, 4)]", "]"),
    ("... the input's index", "else le(i, 4))", 'else b"")'),
    ("... the annex", "m.append(sha(var(annex)))", "pass"),
    ("... the leaf", "leaf_hash(control[0], code), b", "b"),
    ("... the code separator", "le(codesep, 4))", 'b"")'),
]
# The proofs of Appendix F hold without these parts of the rule, so no test should notice them.
HARMLESS = [
    # The check already compares the record's key with the script's, and verifies under it.
    ("the list's hash omits the key", '"SharedSig", key,', '"SharedSig",'),
    # The two hashes' inputs differ in length (see lengths). The tag keeps them apart if sighashes grow.
    ("the list's hash has the sighash's tag", '"SharedSig"', '"TapSighash"'),
    # That byte is outside the signed list. An ordinary argument cannot be altered to hold a record,
    # and a reference is too short to.
    ("a reference ignores its target's first byte", " and e[0] & FLAGS == RECORD and e[0] & ~FLAGS in TYPES", ""),
]


def lengths():
    """The lengths, modulo 32, of what is hashed to make a sighash. A key and a list give 16."""
    import model

    seen, tagged = set(), model.tagged
    model.tagged = lambda tag, *parts: seen.add((tag, len(b"".join(parts)) % 32)) or tagged(tag, *parts)
    for annex in ([], [b"\x50"]):
        tx = model.Tx([model.Input(bytes(36), bytes(32), [b"", b"\xc2"] + annex)], [b""])
        for kind in model.TYPES:
            for flag in (0, model.RECORD, model.REFERENCE):
                model.sighash(tx, 0, kind | flag)
    return sorted(n for tag, n in seen if tag == b"TapSighash")


def run(name, old, new):
    text = Path("model.py").read_text()
    assert not old or text.count(old) == 1, name
    model = sys.modules["model"] = ModuleType("model")
    exec(text.replace(old, new) + "\nSEEN = set()\n" if old else text, model.__dict__)
    import check

    caught = []
    for part in (check.vector, check.weights, check.attacks):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                part()
        except AssertionError:
            caught.append(part.__name__)
    seen = check.fuzz("proposed", 1000)
    caught += [f"{seen[c]} {c}" for c in ("unauthorized", "malleated", "chain split") if seen[c]]
    return f"{name:46}{', '.join(caught) or 'not noticed'}"


if __name__ == "__main__":
    print("Tests that fail, and what the fuzzer counts in 50,000 mutated transactions\n")
    with Pool(maxtasksperchild=1) as pool:
        rows = pool.starmap(run, MUTANTS + HARMLESS, 1)
    print(*rows[: len(MUTANTS)], "\nHarmless changes\n", *rows[len(MUTANTS) :], sep="\n")
    print("\nA sighash's input has", " or ".join(map(str, lengths())), "bytes modulo 32, and a list's has 16.")
    unnoticed = [row.endswith("not noticed") for row in rows]
    assert unnoticed == [True] + [False] * (len(MUTANTS) - 1) + [True] * len(HARMLESS) and 16 not in lengths()
```


## Script sb_probe256.py

```python
import sys
sys.path.insert(0, sys.argv[1])
import model
from model import Tx, Input, Validator, REFERENCE, le, sign, list_hash
from check import record, A
m = bytes(range(32))
rec = record(0, A, [m])
ins = [Input(b"\0"*36, b"", [b""]) for _ in range(257)]
ins[256] = Input(b"\1"*36, b"", [rec])
ref256 = bytes([REFERENCE]) + le(256,2) + le(0,2)
try:
    Validator(Tx(ins, [])).check_shrincs(A, m, ref256, 5)
    print(sys.argv[1], "ACCEPTED valid reference to input 256")
except model.Invalid as e:
    print(sys.argv[1], "REJECTED valid reference to input 256 (Invalid)")
except Exception as e:
    print(sys.argv[1], "ERROR", type(e).__name__, e)
```


The agent wrote check.py (26067 characters), edges.py (7458 characters), model.py (12050 characters), check.py (26067 characters), edges.py (7458 characters), model.py (12062 characters), check.py (26067 characters), edges.py (7458 characters), model.py (11989 characters), check.py (26067 characters), edges.py (7458 characters), model.py (11996 characters), check.py (26067 characters), edges.py (7458 characters), model.py (12052 characters), check.py (26067 characters), edges.py (7458 characters), model.py (12050 characters), check.py (26067 characters), edges.py (7458 characters), model.py (12118 characters) as well. Those are too long to carry here, so what they establish is stated above instead.
