---
id: "FND-123872"
type: "finding"
title: "Record says the field byte parser rejects p by a memcmp against P521_FE_P_BYTES; no such comparison exists"
summary: "A merged null-result record says p521_fe_set_bytes_limit rejects x = p because x 'fails memcmp(a, P521_FE_P_BYTES, 66) >= 0'. At 5576d1da no C code uses P521_FE_P_BYTES and the field files have no memcmp; both backends reject p by testing for all-ones limbs."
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
task: "TASK-095528"
lease: "LSE-136869"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record's summary and where_it_broke name a byte comparison against a constant as the mechanism that rejects p; a reader checking or porting the parser would look for code that is not there."
finder_confidence: 0.96
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-081241 (summary and where_it_broke) says p521_fe_set_bytes_limit rejects >= P521_FE_P_BYTES and that x = p 'fails memcmp(a, P521_FE_P_BYTES, 66) >= 0'. At 5576d1da, P521_FE_P_BYTES is only defined (curves/secp521r1.h L7) and emitted by tools/gen_curve.py; no C code uses it. Both backends reject p with an all-ones limb test: field_9x58_impl.h L269 and field_21x25_impl.h L196."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "The search covered every .c, .h and .py file in the pinned tree."
evidence: "grep -rn P521_FE_P_BYTES over all .c, .h and .py files at the pinned commit returns only curves/secp521r1.h (blob 76a69697) L7, the #define, and tools/gen_curve.py L145, which writes it. grep memcmp over p521/src/field*impl.h returns nothing. field_9x58_impl.h (blob 9add48b4) L269 and field_21x25_impl.h (blob 0ba766e7) L196 set overflow from the top bits and an all-ones test on the limbs."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all, and MCP duplicate_check (no correction of this record). FND-106146, which the record cites, concerns the scalar decoder, not this field parser. FND-116370 corrects another record on the field test data; this finding instead corrects the stated rejection mechanism for p. The record's own body describes the limb check correctly; only its summary and where_it_broke name the comparison."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "262-272"
    symbol: "p521_fe_impl_set_bytes_limit (9x58)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L262-L272"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "191-198"
    symbol: "p521_fe_impl_set_bytes_limit (21x25)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L191-L198"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "7"
    symbol: "P521_FE_P_BYTES definition"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L7"
evidence_receipts:
  - claim: "The 9x58 parser rejects p by checking that limbs 0-7 are all ones and limb 8 equals the top mask, with no byte comparison."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The 21x25 parser rejects p the same way over its 21 limbs."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "P521_FE_P_BYTES is defined but referenced by no C code in the pinned tree."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "grep over all .c, .h and .py files at the pinned commit."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-081241"
    note: "The record whose stated rejection mechanism this finding corrects."
  - type: "cites"
    target: "FND-116370"
    note: "Corrects a different record about the same field test vectors; this finding concerns the parser's rejection of p."
  - type: "cites"
    target: "FND-106146"
    note: "Cited by the record; concerns the scalar decoder, not this field parser."
follow_ups:
  - title: "Can an encoded coordinate equal to p reach secp521r1_pubkey_load, and is its ARG_CHECK the intended outcome there?"
    question: "secp521r1_pubkey_load (p521/src/p521_impl.h L262-272) re-parses the stored x and y of a secp521r1_pubkey with p521_fe_set_bytes_limit and fires ARG_CHECK(0) if either equals p or more. The public parsers already reject p. Can any public API path (for example a pubkey built by tweak, combine or an extra module) store a coordinate encoding p, or is this branch reachable only through a caller-corrupted struct?"
    why: "If a valid API sequence could store p, the loader would treat a library-produced key as a caller error instead of rejecting it cleanly."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is P521_FE_P_BYTES, written by tools/gen_curve.py into curves/secp521r1.h, used anywhere, or is it dead output?"
    question: "At the pinned commit, P521_FE_P_BYTES is defined at p521/src/curves/secp521r1.h L7 and written by p521/tools/gen_curve.py L145, but no C source references it. Is it kept for a planned use, for external consumers of the header, or is it unused output that the generator could drop?"
    why: "An unused constant for p next to the real check invites readers to assume the parser compares against it, as one merged record did."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about parsing 66-byte public keys says the field parser rejects x = p, the field prime, because the input "fails memcmp(a, P521_FE_P_BYTES, 66) >= 0". That is, it describes a byte-by-byte comparison against a stored copy of p.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The parser has no such comparison. The stored constant is defined in a header and written by a generator script, but no C code uses it. Both field backends (field_9x58_impl.h, line 269; field_21x25_impl.h, line 196) reject p another way. They reject any input with bits above 520 set, and any input whose limbs are all ones, which is exactly p.

## Does it matter

The library is unaffected, and the record's conclusion that p is rejected is right. Its body describes the limb check correctly. The summary and the failure description, however, name code that does not exist.

## What would fix it

Replace the comparison with the actual check: the top-bit test, or all limbs equal to the all-ones mask.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-081241:
- summary: "L35 p521_fe_set_bytes_limit rejects >= P521_FE_P_BYTES"
- `where_it_broke`: "xbuf = 0x01||0xff^65 = 2^521 - 1 = p, which fails memcmp(a, P521_FE_P_BYTES, 66) >= 0 (and limb all-ones check) in p521_fe_set_bytes_limit, returning 0."
- `what_was_tried`: lists "P521_FE_P_BYTES" among the traced items.

### What the source has

`p521/src/field_9x58_impl.h` (blob `9add48b4`) L262-272:

    p521_bytes_to_words(w, a);
    p521_fe_unpack_words(r->n, w);
    all = r->n[0] & r->n[1] & ... & r->n[7];
    overflow = (int)((w[8] >> 9) != 0) | ((int)(all == P521_FE_M) & (int)(r->n[8] == P521_FE_TOPM));
    return !overflow;

`p521/src/field_21x25_impl.h` (blob `0ba766e7`) L191-198 does the same over 21 limbs:
`overflow = (int)((a[0] >> 1) != 0) | ((int)(all == P521_FE_M) & (int)(r->n[20] == P521_FE_TOPM))`.

The only value below 2^521 with every limb all ones is 2^521 - 1 = p, so this rejects exactly x >= p, with no byte
comparison. A grep of every `.c`, `.h` and `.py` file at the pinned commit finds `P521_FE_P_BYTES` only at:
- `p521/src/curves/secp521r1.h` (blob `76a69697`) L7, the `#define`;
- `p521/tools/gen_curve.py` L145, which writes that line.

No field implementation file contains `memcmp`.

### The task question

The task asks whether `p521_fe_set_bytes_limit` rejects the exact encoding of p. It does, in both backends, through
the all-ones limb test above. `p521/src/tests.c` (blob `d6e5dcc2`) L101-104 check this for the compiled backend.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the statement while auditing merged
records. I re-ran the grep and read both parsers in the pinned blobs. No upstream or contributor code was run.
