---
id: "FND-122757"
type: "finding"
title: "Null-result record gives the second operand of field vector 5 as 2^512 - 1; the table holds 2^520 - 1"
summary: "A merged null-result record says line 15 of p521/src/testdata/secp521r1.h holds a vector whose b operand is 2^512 - 1, and lists that value as an untested inverse operand. At 5576d1da that b is 2^520 - 1 (one zero byte, then 65 bytes 0xff); no 2^512 - 1 occurs in the file."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-105323"
lease: "LSE-135284"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The vector table is correct; the record states the wrong value for one operand, and that value changes which subtraction path the vector exercises."
finder_confidence: 0.98
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-081858 states that 'line 15 contains the vector whose b operand is the 66-byte big-endian representation of 2^512 - 1', and repeats b = 2^512 - 1 in its summary and reusable_parts. At 5576d1da, p521/src/testdata/secp521r1.h line 15 is p521_fe_vecs[5], whose a is the curve constant b and whose b is 2^520 - 1: one 0x00 byte followed by 65 bytes 0xff. The generator input is (ref.B, (1 << 520) - 1) at p521/tools/gen_testdata.py L37. No 66-byte value equal to 2^512 - 1 appears in the file."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "Vector bytes were decoded with my own standard-library Python script reading the header as data."
evidence: "p521/src/testdata/secp521r1.h (blob 006fe2ab) line 15 decodes to a = curve b (0x0051953e...), b = 2^520 - 1 (bytes 00 ff ff ... ff), sub = (a - b) mod p with first byte 0x01. With b = 2^512 - 1 the first byte of (a - b) mod p would be 0x00, because a > 2^512 - 1 and no wrap occurs; with 2^520 - 1, a < b and the subtraction wraps. p521/src/tests.c L67 and L74 compare the computed difference with v->sub byte for byte. My re-derivation of all 16 rows from the generator inputs equals the table."
prior_art: "Checked git grep over findings and graveyard for the record ID, open and closed PRs, and MCP duplicate_check (no duplicate; nearest FND-118615 and FND-122025 concern other records). No finding cites the record. The task question itself repeats the 2^512 - 1 value."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/testdata/secp521r1.h"
    blob: "006fe2ab1327a4821093599b62f4476b074d8196"
    lines: "9-25"
    symbol: "p521_fe_vecs (row 5 at line 15)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/testdata/secp521r1.h#L9-L25"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "51-99"
    symbol: "field-vector loop in run_field_tests"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L51-L99"
evidence_receipts:
  - claim: "Line 15 of secp521r1.h is p521_fe_vecs[5]; its b field is 0x00 followed by 65 bytes 0xff, i.e. 2^520 - 1, and no 66-byte value in the file equals 2^512 - 1."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Decoded with my own Python script reading the pinned header as data."
  - claim: "The field-vector loop compares the computed difference with the stored sub bytes (tests.c L67, L74), so the vector's subtraction is checked with the wrap that 2^520 - 1 causes."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-081858"
    note: "The record whose operand value this finding corrects."
  - type: "cites"
    target: "FND-122025"
    note: "Corrects a different p521_fe_vecs statement in another record."
follow_ups:
  - title: "Which p521_fe_vecs subtractions wrap modulo p, and does any fixed vector cover the non-wrapping case with a > b > 0?"
    question: "In p521/src/testdata/secp521r1.h, the sub entry of each vector is (a - b) mod p. Row 5 (a = curve b, b = 2^520 - 1) wraps because a < b. For all 16 rows, which subtractions wrap and which do not, and do the fixed vectors include both a wrapping case and a non-wrapping case with a > b > 0 near the top of the field, so that both outcomes of the field subtraction are pinned to expected bytes?"
    why: "Field subtraction adds a multiple of p to stay non-negative. Fixed vectors that cover only one side of the wrap leave the other to randomized tests."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do the fixed p521_sc_vecs include both a sum that wraps modulo n and one that does not, pinned to expected bytes?"
    question: "The scalar vectors in p521/src/testdata/secp521r1.h (p521_sc_vecs, generated by p521/tools/gen_testdata.py from L54) store a, b, a + b mod n, a * b mod n and the inverse of a. For the 16 rows, which sums exceed n before reduction and which do not, and do the fixed vectors therefore pin both outcomes of the scalar addition's conditional subtraction of n to expected bytes?"
    why: "Scalar addition subtracts n only when the sum overflows. Fixed vectors that cover one side only leave the other to randomized tests, as for the field subtraction case of row 5."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record about field-vector inversion coverage says line 15 of p521/src/testdata/secp521r1.h holds a vector whose second operand b is 2^512 - 1, and names that value as an operand whose inverse is never tested.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. Line 15 is the sixth field vector. Its first operand is the curve constant b and its second operand is 2^520 - 1: one zero byte followed by 65 bytes of 0xff. The generator input for that row is (curve b, 2^520 - 1). No value equal to 2^512 - 1 occurs anywhere in the file.

## Does it matter

The table and the tests are correct. The wrong value matters for readers because it changes the arithmetic: with 2^520 - 1 the stored difference wraps modulo p and starts with byte 0x01, while with 2^512 - 1 it would not wrap and would start with 0x00.

## What would fix it

Replace 2^512 - 1 with 2^520 - 1 in the record's body, summary and reusable parts.

## Words I introduce

None.

## Detailed write-up

### The task question

The task asks whether `p521_fe_vecs[5].sub` (line 15) checks that (curve b - (2^512 - 1)) mod p wraps to a first byte
of 0x01. The premise has the operand wrong. Decoding line 15 with my own script:

- a = the curve constant b = `0x0051953e...3f00`;
- b = 2^520 - 1 = `00 ff ff ... ff`;
- sub = (a - b) mod p, first byte `0x01`.

Because a < 2^520 - 1, the subtraction wraps (adds p), which is why the first byte is 0x01. With 2^512 - 1 there is no
wrap (a > 2^512 - 1) and the first byte would be 0x00. `p521/src/tests.c` L67 and L74 compare the computed difference
with `v->sub` byte for byte, so the vector does check the wrapped result, for the operand 2^520 - 1.

### What the record states

GRV-081858 body: "line 15 contains the vector whose `b` operand is the 66-byte big-endian representation of
`2^512 - 1`"; its summary and `reusable_parts` repeat `b = 2^512 - 1`. Its conclusion, that the fixed-vector loop
never inverts b, is not affected.

### Source

- `p521/src/testdata/secp521r1.h` (blob `006fe2ab`), line 15: decoded as above. A scan of every 66-byte field in the
  file finds no 2^512 - 1.
- `p521/tools/gen_testdata.py` (blob `f4b915fd`, outside the pin manifest, read as data) L37: `(ref.B, (1 << 520) - 1)`.
- My re-derivation of all 16 rows from the generator's inputs and formulas equals the table.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) found the wrong value while auditing merged
records. I decoded the row, recomputed both subtractions, and re-derived the whole table myself. No upstream or
contributor code was run.
