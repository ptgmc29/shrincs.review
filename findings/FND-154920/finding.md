---
id: "FND-154920"
type: "finding"
title: "secp521r1_silentpayments_recipient_label_parse clears aliased label before parsing in66, failing open to P_0"
summary: "In libsecp521r1 (5576d1da), recipient_label_parse (silentpayments/main_impl.h:310-324) zeroes 136-byte label at L315 before reading in66 at L318. Full overlap rewrites any valid or invalid in66 to 0x00^66 and returns 1 with P_0=(0,even y); shifted overlap silently returns 1 with a different point."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-931849"
lease: "LSE-175516"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: an implementation edge-case defect in rbitcoin-org/libsecp521r1
  (not the SHRINCS specification) with no effect on ordinary disjoint arguments. When in66 aliases label->data
  (permitted because p521/include/secp521r1_silentpayments.h states no non-overlap precondition), clearing label
  before reading in66 causes fail-open acceptance of arbitrary invalid inputs (such as 0xff^66) as valid curve
  point P_0=(0, even y) with return value 1, silently replaces valid labels with P_0, and turns partial overlaps
  into unrelated valid points while returning 1. Matches accepted low siblings FND-115899 and FND-121207.
finder_confidence: 0.99
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: >-
  This finding is about rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258
  (PIN-EXT-ext-libsecp521r1), not the SHRINCS specification. In secp521r1_silentpayments_recipient_label_parse
  (p521/src/modules/silentpayments/main_impl.h:310-324), line 315 executes memset(label, 0, sizeof(*label))
  (136 bytes) before line 318 reads in66 via p521_eckey_pubkey_parse(&ge, in66, 66). The public header
  p521/include/secp521r1_silentpayments.h:98-115 declares no non-overlap rule between label and in66.
  Because 0x00^66 decodes in p521_eckey_pubkey_parse_packed (p521/src/eckey_impl.h:23-39) to the valid curve
  point P_0=(0, even y): (1) any full overlap (in66 inside label->data[0..135], start offset 0..70) wipes
  arbitrary invalid inputs such as 0xff^66 to 0x00^66 and fails open with ret=1 and label=P_0; (2) full overlap
  with a valid label such as G_packed silently replaces G with P_0 while returning 1; (3) partial shifted overlap
  (label at ws+0, invalid in66 with top=0xff, lsb=1 at ws+100) zeroes in66[0..35] while keeping in66[36..65],
  turning an invalid >=p input into the valid point (x=1, even y) and returning 1.
assumptions:
  - "Caller passes an in66 pointer that overlaps label->data wholly (offset 0..70) or partially within one enclosing allocation."
evidence: "Compiled and ran findings/FND-154920/evidence/repro_label_parse_alias.c with gcc -O2 against commit 5576d1da62415864b2046e0e208ad63f89d95258; Case 1b turned invalid 0xff^66 into ret=1 (label_is_P0=1), Case 2 silently replaced valid G with P_0 (ret=1, label_is_P0=1, label_is_G=0), and Case 3b turned invalid shifted top=0xff/lsb=1 into ret=1 with parsed point x=1."
prior_art: "Directly answers LEAD-auto-FND-115899-1 from FND-115899 (label_create overlap) and extends COD-ext-libsecp521r1-packed66-encodings records (FND-106146, FND-121207) by proving fail-open P_0 and shifted-point acceptance in secp521r1_silentpayments_recipient_label_parse."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "310-324"
    symbol: "secp521r1_silentpayments_recipient_label_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L310-L324"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "98-115"
    symbol: "secp521r1_silentpayments_recipient_label_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L98-L115"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "23-39"
    symbol: "p521_eckey_pubkey_parse_packed"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L23-L39"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-115899"
    note: "Source finding of follow-up LEAD-auto-FND-115899-1; this finding confirms the fail-open overlap in secp521r1_silentpayments_recipient_label_parse."
  - type: "cites"
    target: "FND-106146"
    note: "Prior finding on COD-ext-libsecp521r1-packed66-encodings documenting undocumented API preconditions."
---

## What the text says

The silent payments label parsing function decodes a sixty-six-byte packed point into an opaque label structure, returning success for valid curve points and failure for invalid inputs. The public header states no rule forbidding the input byte buffer from overlapping the destination label structure.

## The issue

The implementation clears the entire destination label structure to zero before reading the input bytes into the point parser. Because sixty-six zero bytes decode to the valid curve point with zero x-coordinate and even y-coordinate, storing the input inside the label structure causes every invalid input to be overwritten with zeros and accepted as that valid point, while every valid input is silently replaced by that point. Partial overlap in a shared workspace zeroes the leading bytes of the input and can turn an out-of-range input into a different valid point while returning success.

## Does it matter

Ordinary disjoint buffers behave as expected. Callers that parse a label in place or reuse a scratch workspace without an explicit header prohibition experience fail-open acceptance of malformed inputs or silent substitution of an unrelated label point while receiving a success status.

## What would fix it

Parse the input bytes into the local curve point before clearing the output label structure, clearing the output only after parsing fails, and document any non-overlap constraint in the public header.

## Words I introduce

- **In-place parsing**: Passing an input byte buffer that lies wholly or partially inside the destination structure's own memory.

## Technical details

### Source trace (`p521/src/modules/silentpayments/main_impl.h:310-324`, commit `5576d1da`)

- Line 315: `memset(label, 0, sizeof(*label));` — clears all 136 bytes of `label` **before** `in66` is read.
- Line 318: `if (!p521_eckey_pubkey_parse(&ge, in66, 66))` — reads the already-zeroed (or partially zeroed) `in66` bytes.
- Line 322: `p521_sp_label_save(label, &ge);` — saves the substituted point and returns `1`.
- `p521/include/secp521r1_silentpayments.h:98-115` states no non-overlap precondition between `label` and `in66`.

### Verification (compiled and executed)

Compiled `findings/FND-154920/evidence/repro_label_parse_alias.c` with `gcc -O2 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SILENTPAYMENTS` against commit `5576d1da62415864b2046e0e208ad63f89d95258`:
```
Case 1a (invalid 0xff^66, disjoint): ret=0
Case 1b (invalid 0xff^66, in66==label.data): ret=1 label_is_P0=1
Case 2 (valid G_packed, in66==label.data): ret=1 label_is_P0=1 label_is_G=0
Case 3a (invalid shifted_in top=0xff lsb=1, disjoint): ret=0
Case 3b (invalid shifted_in at ws+100, label at ws+0): ret=1 parsed_x_top=0x00 parsed_x_lsb=1
```
