---
id: "FND-124473"
type: "finding"
title: "Record says scalar inverse tests never compare both routines on n - 1; vector row 35 does, expecting n - 1"
summary: "A merged null-result record says the tests do not exercise n - 1 as an inverse-comparison input. testdata/secp521r1.h line 35 has a = n - 1 with inv = n - 1, and tests.c L267-271 run both inverse routines on it, compare them and check the bytes."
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
task: "TASK-097439"
lease: "LSE-137691"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record maps scalar-inverse test coverage and lists n - 1 as an untested comparison case; the pinned suite already compares both routines on n - 1 with an exact expected value."
finder_confidence: 0.98
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-082549 says the ground-truth table 'includes 0, 1, and 2' and that the suite 'does not explicitly exercise the two half-order inputs or n - 1 as inverse-comparison cases'. At 5576d1da, p521_sc_vecs row 3 (testdata/secp521r1.h L35) has a = n - 1 and inv = n - 1; tests.c L250-272 loop over every row and call p521_scalar_inverse and p521_scalar_inverse_var on a, CHECK they are equal, and memcmp the result with vec->inv. Only the half-order inputs are absent."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "Scalar vector fields are decoded in the struct order a, b, add, mul, inv (testdata/secp521r1.h L28-30)."
evidence: "testdata/secp521r1.h (blob 006fe2ab) L28-30 define p521_sc_vec {a, b, add, mul, inv}; my python3 -I decode of L33-35 gives a = 0, 1, n - 1 with inv = 0, 1, n - 1 (n from P521_SC_N, curves/secp521r1.h L62). tests.c (blob d6e5dcc2) L250 loops over all p521_sc_vecs; L267 p521_scalar_inverse(&c, &a); L268 p521_scalar_inverse_var(&d, &a); L269 CHECK(p521_scalar_eq(&c, &d)); L271 CHECK(memcmp(buf, vec->inv, 66) == 0)."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate). FND-106146 concerns the scalar decoder's range below n; this finding concerns inverse-test coverage of n - 1. FND-123739 is the analogous correction for the field inverse vectors."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/testdata/secp521r1.h"
    blob: "006fe2ab1327a4821093599b62f4476b074d8196"
    lines: "28-35"
    symbol: "p521_sc_vec layout and rows 0-2 (0, 1, n - 1)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/testdata/secp521r1.h#L28-L35"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "250-272"
    symbol: "run_scalar_tests vector loop with inverse comparison"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L250-L272"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "383-400"
    symbol: "p521_scalar_inverse and p521_scalar_inverse_var (64-bit)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L383-L400"
evidence_receipts:
  - claim: "Scalar vector row 35 has a = n - 1 and expected inverse n - 1."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Decoded with my own python3 -I script; (n - 1)^2 = 1 mod n confirms the expected value."
  - claim: "The vector loop runs both inverse routines on every row, compares them and checks the expected bytes."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "Both inverse routines copy x into a local signed62 value before writing r, so r == x aliasing is safe."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading; the 32-bit pair at L466-483 has the same structure with signed30."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082549"
    note: "The record whose coverage statement about n - 1 this finding corrects."
  - type: "cites"
    target: "FND-106146"
    note: "Prior finding on the scalar decoder's range below n."
follow_ups:
  - title: "Does any test invert the half-order scalars (n - 1)/2 and (n + 1)/2 and compare with -2 and 2^-1 mod n?"
    question: "The scalar vector table in p521/src/testdata/secp521r1.h L33-48 covers 0, 1 and n - 1 as inverse inputs but not (n - 1)/2 or (n + 1)/2, whose inverses are -2 and 2^-1 = (n + 1)/2 modulo n. Does any deterministic test in p521/src/tests.c compare p521_scalar_inverse and p521_scalar_inverse_var on these two values against those closed-form results?"
    why: "The half-order values sit at the high/low boundary that p521_scalar_is_high and the signing paths use; checking their inverses would close the gap the record correctly identified."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does the 32-bit scalar inverse pair (signed30) run the same vector loop in any CI job?"
    question: "p521/src/scalar_impl.h has 64-bit inverse routines (L383-400, signed62) and 32-bit ones (L466-483, signed30). The vector loop in p521/src/tests.c L250-272 checks whichever pair the build selects. Does any CI job build the 32-bit scalar backend and run this loop, so that n - 1 and the other rows are checked through modinv32 as well?"
    why: "Two independent inverse backends are only both covered if a CI configuration selects each of them."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the two scalar inverse routines says the fixed test vectors include 0, 1 and 2 as inputs, and that the tests "do not explicitly exercise the two half-order inputs or n - 1 as inverse-comparison cases".

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The third fixed scalar vector (testdata/secp521r1.h, line 35) has input n - 1, the largest valid scalar, and expected inverse n - 1. The vector loop (tests.c, lines 250-272) runs both the constant-time and the variable-time inverse on every vector's input, requires the two to agree, and compares the result byte for byte with the expected inverse. So n - 1 is already a tested inverse-comparison case. The half-order inputs are indeed absent, as the record says.

## Does it matter

The library is unaffected. The record's coverage map is wrong for one of its three named gaps and would lead a reader to add a test that already exists.

## What would fix it

State that n - 1 is covered by the vector at line 35 through tests.c lines 267-271, and keep only the half-order inputs as missing.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082549, body: "The table includes `0`, `1`, and `2`; the half-order pair is absent". Its conclusion says the suite "does not
explicitly exercise the two half-order inputs or `n - 1` as inverse-comparison cases."

### What the source has

`p521/src/testdata/secp521r1.h` (blob `006fe2ab`) L28-30 define `p521_sc_vec` as `{a, b, add, mul, inv}`. My
`python3 -I` decode of the first three rows:

| line | a | inv |
|---|---|---|
| 33 | 0 | 0 |
| 34 | 1 | 1 |
| 35 | n - 1 | n - 1 |

(n - 1)^2 = 1 mod n, so the expected inverse of n - 1 is n - 1. In `p521/src/tests.c` (blob `d6e5dcc2`), the loop starting
at L250 runs over all 16 rows, and for each one:

    p521_scalar_inverse(&c, &a);                    /* L267 */
    p521_scalar_inverse_var(&d, &a);                /* L268 */
    CHECK(p521_scalar_eq(&c, &d));                  /* L269 */
    p521_scalar_get_b66(buf, &c);
    CHECK(memcmp(buf, vec->inv, 66) == 0);          /* L271 */

### The task question

The task asks whether the two routines agree on 0, 1 and n - 1, and whether in-place use (r == a) is safe.

- **Agreement.** The vector loop above checks agreement and the exact expected output for all three inputs, including
  inverse(0) = 0.
- **Aliasing.** In `p521/src/scalar_impl.h` (blob `8278df4b`) L383-400 both routines first copy x into a local
  `p521_modinv64_signed62` and write r only at the end, so r == x is safe. The 32-bit pair at L466-483 does the same
  with signed30.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the statement while auditing merged
records. I decoded the vectors myself with a `python3 -I` script and read the loop and routines in the pinned blobs. No
upstream or contributor code was run.
