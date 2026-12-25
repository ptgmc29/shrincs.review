---
id: "FND-124656"
type: "finding"
title: "Record says ecmult_const_impl.h needs three function bodies from other files; it calls 18 such functions"
summary: "A merged null-result record says ecmult_const_impl.h, on its own, reaches only prototypes for three functions it uses (p521_ge_set_xy, p521_fe_clear, p521_scalar_add). At 5576d1da it calls 18 functions whose bodies are only in field, group or scalar *_impl.h files its includes do not reach."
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
task: "TASK-108286"
lease: "LSE-137919"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record's title, summary and census table, offered for reuse, give three as the number of functions whose definitions the constant-time multiply header depends on from elsewhere; the real number is 18, so the census cannot be used to check the header's dependencies."
finder_confidence: 0.96
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-082627 says 'The P-521 library supplies three static definitions before including ecmult_const_impl.h' and that the header, in isolation, 'stops at static prototypes for three used functions', with a census of p521_ge_set_xy, p521_fe_clear and p521_scalar_add. ecmult_const_impl.h (L10-13 includes scalar.h, group.h, ecmult_const.h, ecmult_impl.h) also calls 15 more functions whose bodies are only in field_impl.h (or the field backend), group_impl.h or scalar_impl.h, e.g. p521_fe_inv (L83), p521_ge_table_set_globalz (L82), p521_gej_double (L109), p521_gej_add_ge (L113), p521_scalar_half (L97)."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "'Reached in isolation' means the transitive closure of ecmult_const_impl.h's own #include lines, as the record defines it."
evidence: "ecmult_const_impl.h (blob 9873ecf5) L10-13 includes; my python3 -I include walk from it reaches util.h, checkmem.h, field.h, group.h, scalar.h, scalar_low.h, ecmult.h, ecmult_impl.h, precomputed_ecmult.h and curve headers, and no field_impl.h, group_impl.h, scalar_impl.h or field backend *_impl.h. grep of 'p521_[a-z0-9_]*(' in the file gives 22 distinct functions; 2 are defined in it and 2 in ecmult_impl.h (L43, L84); the other 18 are declared in field.h, group.h or scalar.h and defined only in *_impl.h files. p521_impl.h (blob 96863a2c) L19-21 include field_impl.h, scalar_impl.h, group_impl.h before ecmult_const_impl.h at L27."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate; nearest the record itself at 0.23). FND-108611 is a prior finding on this target about stack clearing; this finding concerns the header's dependency census."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "10-124"
    symbol: "includes and p521_ecmult_const body"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L10-L124"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "16-30"
    symbol: "library translation unit include order"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L16-L30"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "10-90"
    symbol: "ecmult_impl.h includes, p521_ecmult_odd_multiples_table, p521_ecmult_table_apply_zinv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L10-L90"
evidence_receipts:
  - claim: "ecmult_const_impl.h calls 18 functions whose bodies are only in field, group or scalar *_impl.h files."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "grep of call sites in the pinned blob and of definitions across p521/src."
  - claim: "The library build includes field_impl.h, scalar_impl.h and group_impl.h before ecmult_const_impl.h, so all 18 bodies are available there; the record's conclusion holds."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "ecmult_impl.h, included by the header, reaches only declaration headers plus its own two table helpers."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Include walk with my own python3 -I script."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082627"
    note: "The record whose three-function census this finding corrects."
  - type: "cites"
    target: "FND-108611"
    note: "Prior finding on this target; unrelated to include structure."
follow_ups:
  - title: "Is P521_CONST_BITS times the group count enough to cover s = (q + 2^P521_CONST_BITS - 1)/2 for every q < n?"
    question: "p521_ecmult_const (p521/src/ecmult_const_impl.h L86-100) sets k_off = 2^P521_CONST_BITS - 1 mod n by repeated doubling, computes s = (q + k_off)/2 mod n, and processes P521_CONST_GROUPS groups of bits from s. For q in {0, 1, n - 1} and for q where q + k_off wraps modulo n, does the signed-digit recoding of s over the processed bits still represent exactly q, or can the top group miss a carry bit?"
    why: "The constant-time recoding is only correct if the processed width covers every s the halving can produce; the wrap cases are where that is least obvious."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "In p521_ecmult_const, is the p521_fe_inv at L83 on the table's global Z ever applied to zero?"
    question: "p521_ecmult_const (p521/src/ecmult_const_impl.h L60-124) builds the odd-multiples table, calls p521_ge_table_set_globalz (L82) and inverts globalz with p521_fe_inv (L83). The function returns early for an infinity input (L72-73). Can globalz be zero for any finite input point on P-521, and if p521_fe_inv returned 0 there, what would the table and the result become?"
    why: "Inversion of zero returns zero silently; a zero global Z would collapse every table entry to the same affine value."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the constant-time point multiplication header says that the header, read on its own, reaches only declarations for three of the functions it uses. The library therefore has to supply "three static definitions" before including it. The record lists the three in a census table offered for reuse.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The header (ecmult_const_impl.h) includes four headers at lines 10-13, and none of them, directly or indirectly, reaches the field, group or scalar implementation files. The header calls 18 functions whose bodies are only in those implementation files: the record's three plus fifteen more. Among them are field inversion (line 83), Jacobian doubling (line 109), mixed addition (line 113) and scalar halving (line 97).

## Does it matter

The library is unaffected, because its main source file includes all three implementation files before this header. The record's count and census are wrong by a factor of six.

## What would fix it

Replace "three" with eighteen and list all of them, or describe the dependency as "the header needs the field, group and scalar implementation files included first".

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082627:
- title: "The P-521 library supplies three static definitions before including ecmult_const_impl.h";
- summary: "The isolated header declares three static helpers whose definitions come from field_impl.h, scalar_impl.h and
  group_impl.h";
- `where_it_broke`: "The isolated header stops at static prototypes for three used functions."
- Its census table lists only `p521_ge_set_xy`, `p521_fe_clear` and `p521_scalar_add`.

### What the source has

`p521/src/ecmult_const_impl.h` (blob `9873ecf5`) includes `scalar.h`, `group.h`, `ecmult_const.h` and `ecmult_impl.h`
(L10-13). My `python3 -I` include walk from it reaches only declaration headers and `ecmult_impl.h`; no field, group or
scalar `*_impl.h` file.

Functions it calls whose bodies are outside that closure:

| function | call lines | defined in |
|---|---|---|
| `p521_ge_set_xy` | 50 | group_impl.h |
| `p521_fe_cmov` | 52, 53, 56 | field_impl.h |
| `p521_fe_negate` (via `p521_fe_negate_unchecked`) | 55 | field_impl.h / field backend |
| `p521_fe_clear` | 57, 120, 121 | field_impl.h |
| `p521_ge_is_infinity` | 72 | group_impl.h |
| `p521_gej_set_infinity` | 73 | group_impl.h |
| `p521_gej_set_ge` | 80, 104 | group_impl.h |
| `p521_ge_table_set_globalz` | 82 | group_impl.h |
| `p521_fe_inv` | 83 | field_impl.h |
| `p521_scalar_add` | 89, 94, 96 | scalar_impl.h |
| `p521_scalar_negate` | 93 | scalar_impl.h |
| `p521_scalar_half` | 97 | scalar_impl.h |
| `p521_scalar_get_bits_limb32` | 102, 111 | scalar_impl.h |
| `p521_gej_double` | 109 | group_impl.h |
| `p521_gej_add_ge` | 113 | group_impl.h |
| `p521_scalar_clear` | 116, 117 | scalar_impl.h |
| `p521_ge_clear` | 118 | group_impl.h |
| `p521_gej_clear` | 119 | group_impl.h |

The header defines `p521_ecmult_const_table_get` (L41) and `p521_ecmult_const` itself. It reaches
`p521_ecmult_odd_multiples_table` and `p521_ecmult_table_apply_zinv` through `ecmult_impl.h` (L43, L84).

The record's conclusion is right: `p521/src/p521_impl.h` (blob `96863a2c`) includes `field_impl.h`, `scalar_impl.h`
and `group_impl.h` at L19-21, before `ecmult_const_impl.h` at L27, so every body is present in the library build.

### The task question

The task asks whether the includes at L10-13 provide everything the header needs: `VERIFY_CHECK`, `P521_GE_VERIFY`,
`P521_SCALAR_VERIFY`, `secp256k1_memclear_explicit` and `p521_ecmult_odd_multiples_table`.

- **What the four includes provide.**
  - `VERIFY_CHECK` and `secp256k1_memclear_explicit` come from `src/util.h`, which `scalar.h` (L10) includes.
  - `P521_GE_VERIFY` comes from `group.h` (L82-86).
  - `P521_SCALAR_VERIFY` comes from `scalar.h`.
  - `p521_ecmult_odd_multiples_table` is defined in `ecmult_impl.h` (L43).
- **What they do not provide.** The 18 function bodies above. The header compiles as part of the library only because
  of the include order in `p521_impl.h`.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the census while auditing merged
records. I walked the includes with my own `python3 -I` script and grepped call sites and definitions in the pinned
tree. No upstream or contributor code was run.
