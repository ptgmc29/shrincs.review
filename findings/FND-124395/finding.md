---
id: "FND-124395"
type: "finding"
title: "Adaptor vector file has no point with leading byte 0x00, contrary to a merged all-four-prefixes claim"
summary: "A merged null-result record says all four admissible packed66 leading bytes occur in the adaptor vector file. At 5576d1da its six points start 0x81, 0x80, 0x01, 0x01, 0x80, 0x80; 0x00 occurs only on the two scalar secrets. The even-y, x < 2^520 prefix 0x00 is untested there."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-099469"
lease: "LSE-137573"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete test-coverage error. A merged record credits the adaptor vectors with all four packed66 point prefixes, so a reader would treat the 0x00 point prefix as covered there when it is not; its follow-up is built on that premise. No runtime defect."
finder_confidence: 0.99
targets:
  - "GRV-082812"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-082812 (where_it_broke: 'All four admissible leading bytes for the point encoding occur in this one file'; body: 'And all four admissible point leading bytes occur in this one file'; follow-up: 'This file contains all four leading bytes the point encoding admits') states that p521/vectors/roasbeef_packed66/adaptor.txt exercises point prefixes 0x00, 0x01, 0x80 and 0x81. At commit 5576d1da the file's nine lines carry six points (public, even.adaptor, the R halves of even.presignature and even.signature, odd.adaptor, and the R halves of odd.presignature and odd.signature) whose first bytes are 0x81, 0x80, 0x01, 0x01, 0x80 and 0x80. No point starts with 0x00. The only 0x00-leading values are the two adaptor secrets (scalars 5 and 7)."
assumptions:
  - "Leading bytes are read from the pinned vector file; packed66 byte 0 is 0x80 * (y odd) | (x >> 520), so the four admissible point prefixes are 0x00, 0x01, 0x80 and 0x81. The blinding check compiled the pinned library from a local clone at 5576d1da62415864b2046e0e208ad63f89d95258 with -DVERIFY, ASan and UBSan; no contributor code was run."
evidence: "First bytes per line of adaptor.txt: public 81, even.adaptor 80, even.presignature 01, even.signature 01, even.secret 00 (scalar), odd.adaptor 80, odd.presignature 80, odd.signature 80, odd.secret 00 (scalar). For TASK-099469: with keypair secret 3, adaptor secrets 5 and 7, message 'libp521' and aux 00..04 as in test_verify.c, the pinned library reproduced lines 2, 3, 6 and 7 byte for byte in 2,000 contexts (one unblinded, 1,999 after secp521r1_context_randomize with distinct seeds): 0 mismatches, leading bytes 80, 01, 80, 80."
prior_art: "Corrects merged GRV-082812 (answering TASK-095301); its classification of which fields can carry bit 7 is not disputed. Consistent with GRV-071065 (packed66 byte-0 rules). No FND targets GRV-082812 (git grep on upstream/main, gh pr list --state all, MCP duplicate_check)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/vectors/roasbeef_packed66/adaptor.txt"
    blob: "4b2d8260b4c61f8c6f08e4bdefa844f95662c4c5"
    lines: "1-9"
    symbol: "public, even/odd adaptor, presignature, signature, secret"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/vectors/roasbeef_packed66/adaptor.txt#L1-L9"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "223-270"
    symbol: "adaptor vector test inputs (sk 3, t 5 and 7, msg libp521, aux 00..04)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L223-L270"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "116-173"
    symbol: "p521_ecmult_gen_blind (context blinding)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L116-L173"
evidence_receipts:
  - claim: "The six points in adaptor.txt start with 0x81, 0x80, 0x01, 0x01, 0x80, 0x80; no point starts with 0x00."
    pin_index: 0
    method: "source"
    result: "contradicts"
    limitations: "Read from the pinned file; the 0x00-leading lines are the scalar secrets."
  - claim: "Context blinding preserves the exact bytes of lines 2, 3, 6 and 7 (including the 0x80/0x01 leading bytes) across 2,000 contexts."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "Local VERIFY/ASan/UBSan build of the pinned source; 1,999 pseudo-random randomize seeds."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-082812"
  - type: "cites"
    target: "GRV-071065"
follow_ups:
  - title: "Which pinned vector or test exercises a packed66 point with leading byte 0x00 (even y, x < 2^520) end to end?"
    question: "The adaptor vectors cover point prefixes 0x01, 0x80 and 0x81 only. Across vectors/roasbeef_packed66/*.txt, testdata/*.h, tests.c and test_verify.c, which valid point with leading byte 0x00 is parsed, serialized and used in a signature or adaptor operation, and is its result compared with an independent value?"
    why: "Even-y keys with x below 2^520 are about a quarter of all keys. If no end-to-end vector carries the 0x00 prefix, a regression in that one byte-0 case would pass the vector suite."
    targets: ["COD-ext-libsecp521r1-packed66-encodings", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do adaptor presign, adapt and extract match reference.py with other aux values and after many context randomizations?"
    question: "test_verify.c checks the adaptor vectors with one aux value (00..04) on one context. With the same keys and message, do presign and adapt give results that verify, and that equal reference.py, for other aux values, and does extract still recover 5 and 7 after the context has been randomized many times?"
    why: "Blinding changes every internal intermediate. A fixed-vector test on an unrandomized context cannot show that the outputs are independent of the blinding state."
    targets: ["COD-ext-libsecp521r1-schnorr-nonces-protections", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An earlier null-result record on `libsecp521r1` says that the adaptor
signature test-vector file contains all four possible first bytes of the
library's 66-byte point encoding.

## The issue

This is a discrepancy in an earlier record, not a defect in the library.
The file holds six points, and their first bytes are `0x81`, `0x80`,
`0x01`, `0x01`, `0x80` and `0x80`. No point starts with `0x00`, the form
for an even-y point whose x is below `2^520`. The two lines that do start
with `0x00` are secret scalars, not points.

## Does it matter

The record presents this as a coverage fact and builds a follow-up on it.
A reader would conclude the `0x00` point prefix is exercised by these
vectors when it is not, and that prefix is the most common one in
practice.

## What would fix it

State that the file covers point prefixes `0x01`, `0x80` and `0x81`, and
that `0x00` appears only on the secret scalars.

## Words I introduce

- Point prefix: the first byte of the 66-byte point encoding, which holds
  the y parity in its top bit and the highest x bit in its lowest bit.

---

## Detailed verification

### 1. Direct answer to TASK-099469

Yes. Context blinding preserves the exact final points and their header
bits. With the inputs `test_verify.c` uses (keypair secret 3, adaptor
secrets 5 and 7, message `libp521`, aux `00..04`), the pinned library
reproduced lines 2, 3, 6 and 7 byte for byte in 2,000 contexts: one
unblinded, then 1,999 after `secp521r1_context_randomize` with different
seeds.

```
2000 contexts (1 unblinded + 1999 randomized): mismatches line2 even.adaptor=0 line3 even.presignature=0 line6 odd.adaptor=0 line7 odd.presignature=0
leading bytes: line2 80 line3 01 line6 80 line7 80
```

### 2. The false statements in the earlier record

- where_it_broke: "All four admissible leading bytes for the point encoding
  occur in this one file"
- Body: "And all four admissible point leading bytes occur in this one file."
- Follow-up question: "This file contains all four leading bytes the point
  encoding admits."

### 3. First bytes in the pinned file

| Line | Field | First byte | Kind |
|---|---|---|---|
| 1 | public | 81 | point |
| 2 | even.adaptor | 80 | point |
| 3 | even.presignature (R half) | 01 | point |
| 4 | even.signature (R half) | 01 | point |
| 5 | even.secret | 00 | scalar |
| 6 | odd.adaptor | 80 | point |
| 7 | odd.presignature (R half) | 80 | point |
| 8 | odd.signature (R half) | 80 | point |
| 9 | odd.secret | 00 | scalar |
