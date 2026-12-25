---
id: "FND-174567"
type: "finding"
title: "Overriding COMB_BLOCKS or COMB_TEETH compiles against the fixed 11x32 comb table"
summary: "At libsecp521r1 5576d1da, precomputed_ecmult_gen.h accepts -DCOMB_BLOCKS or -DCOMB_TEETH, but precomputed_ecmult_gen.c still initializes 11x32 entries. -DCOMB_BLOCKS=12 zero-fills the 12th row and reads it with abs 0; no #error, static assert or VERIFY_CHECK rejects a mismatch with the macros."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents: []
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-933155"
lease: "LSE-200252"
finding_type: "impl-bug"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml definitions.informational: a concrete, actionable defect in a pinned baseline implementation that can confuse an implementer. Only a non-default build that overrides COMB_BLOCKS or COMB_TEETH is affected; the shipped 11x6 configuration is unchanged. In such a build the preprocessor accepts the override while the fixed precomputed initializer is not regenerated, so C zero-fills or truncates rows and the comb reads wrong storage entries with no #error/static assert/VERIFY_CHECK. No default deployment reaches it, so informational rather than low."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/precomputed_ecmult_gen.h L29-41 allows COMB_BLOCKS and COMB_TEETH to be overridden through #ifndef guards and derives COMB_RANGE = ceil(521/(COMB_BLOCKS*COMB_TEETH)), COMB_SPACING, COMB_BITS and COMB_POINTS = 1 << (COMB_TEETH-1) from them, while p521/src/precomputed_ecmult_gen.c L1-382 ships one fixed initializer of 11 rows x 32 entries. If a build passes -DCOMB_BLOCKS=12 the declared array becomes [12][32], C zero-initializes the missing 12th row, p521_ecmult_gen (p521/src/ecmult_gen_impl.h L50-100) processes block index 11 with bits 0 so abs = 0, and adds the zero storage entry decoded by p521_ge_impl_from_storage (p521/src/group_impl.h L848-852) to x=0,y=0,infinity=0, a point not on P-521. With -DCOMB_TEETH=5 the declared row is 16 entries against 32 initializers, diagnosed as excess elements (a warning that becomes an error only with -Werror), and without -Werror the retained first 16 entries belong to the old 6-tooth spacing-8 layout while the runtime uses spacing 10. With -DCOMB_TEETH=7 or 8 the rows are partially initialized and high indices read zero entries. No #error, static assertion, or runtime VERIFY_CHECK compares the table to COMB_BLOCKS/COMB_TEETH; the only teeth check, VERIFY_CHECK(teeth >= 1 && teeth <= 8) in p521/src/ecmult_gen_compute_table_impl.h L26, and the fixed tooth_pts[8] array at L46 live in the generator function that a normal build does not call."
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static inspection of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258; the cited files match PIN-EXT-ext-libsecp521r1 blobs (precomputed_ecmult_gen.h 11994fbe, precomputed_ecmult_gen.c 64703d07, ecmult_gen_impl.h 4aff7f1c, ecmult_gen_compute_table_impl.h d0cd4cdc, group_impl.h e4879a33)."
  - "The build supplies -DCOMB_BLOCKS or -DCOMB_TEETH on the compiler command line and does not regenerate p521/src/precomputed_ecmult_gen.c with p521/src/precompute_ecmult_gen.c."
  - "No upstream code was compiled or executed; C array-initialization behavior was checked only with a stand-alone compiler probe of a small synthetic array initializer."
evidence: "Read precomputed_ecmult_gen.h L29-41 (guards and derived macros), precomputed_ecmult_gen.c L1-382 (comment naming BLOCKS=11 TEETH=6 SPACING=8; 11 rows, 352 entries), ecmult_gen_impl.h L50-100 (recoded size (COMB_BITS+31)>>5, comb bit_pos loop, abs = (bits ^ (0 - sign)) & (COMB_POINTS - 1), table[block][index] cmov), ecmult_gen_compute_table_impl.h L17-76 (tooth_pts[8], VERIFY_CHECK(teeth >= 1 && teeth <= 8) at L26, points = 1 << (teeth - 1) at L18), and group_impl.h L33-41 and L848-857. Arithmetic: COMB_RANGE = (P521_SC_BITS + B*T - 1)/(B*T) and COMB_BITS = B*T*COMB_RANGE >= 521 for every positive B,T, so the formulas never under-cover the scalar; the break is between the derived dimensions and the fixed initializer. B=12,T=6 gives COMB_RANGE=8, COMB_SPACING=8, COMB_BITS=576, COMB_POINTS=32, 12 rows; block 11 covers bit positions 535-575, all above the 521 scalar bits, so bits=0, sign=0, abs=0 and table[11][0] is a zero initializer. group_impl.h L848-852 decodes zero storage to x=0,y=0,infinity=0; P521_GE_VERIFY (group_impl.h L33-41) checks only limb magnitudes and the infinity flag, not the curve equation, so no check aborts. T=5 gives COMB_POINTS=16, COMB_RANGE=10, COMB_SPACING=10, COMB_BITS=550; 32 initializers per 16-entry row produce excess-element diagnostics and the first 16 values remain, computed for T=6/SPACING=8. T=7 gives COMB_POINTS=64, COMB_RANGE=7, COMB_BITS=539 and 32 of 64 entries initialized per row (trailing zeros); T=8 gives COMB_POINTS=128, COMB_RANGE=6, COMB_BITS=528 and 32 of 128 entries initialized. In p521_ecmult_gen, L68-90: for B=12,T=6 block 11 bit_pos starts at comb_off (7) + 11*6*8 = 535, recoded L53 is 18 words and L63 fills min(34,18)=18 words, high words zero. p521_ecmult_gen_scalar_diff L35-44 uses the overridden COMB_BITS=576, so the scalar offset adapts but the table does not. No file in the pinned tree contains a preprocessor check, _Static_assert, or VERIFY_CHECK tying p521_ecmult_gen_prec_table to COMB_BLOCKS or COMB_TEETH; precompute_ecmult_gen.c L41-52 only sizes the generated table from the macros when it is run. A stand-alone C probe confirmed gcc treats excess row initializers as a warning by default and zero-fills omitted rows without a warning."
finder_confidence: 0.93
prior_art: "GRV-077176 (TASK-091466) proved the shipped default table has external linkage in C and C++ and left its dimensions as declared; GRV-078346 analysed COMB_POINTS/cardinality and generator agreement for the default 11x6 configuration and explicitly left override safety to follow-ups. FND-115705 documents the lack of all-entry test coverage of the shipped 352-entry table at default configuration; FND-108611 concerns stack residue in p521_ecmult_gen under -O3. Searched for COMB_BLOCKS/COMB_TEETH override records and found none covering the table-versus-macro mismatch under -D overrides."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult_gen.h"
    blob: "11994fbe8a6c6aaf3ad96d3bd1933de944f7db44"
    lines: "29-41"
    symbol: "COMB_BLOCKS; COMB_TEETH; COMB_RANGE; COMB_SPACING; COMB_BITS; COMB_POINTS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult_gen.h#L29-L41"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult_gen.c"
    blob: "64703d077ba76df4e82b04769e0f1c54c05cbd42"
    lines: "1-382"
    symbol: "p521_ecmult_gen_prec_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult_gen.c#L1-L382"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "50-100"
    symbol: "p521_ecmult_gen"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L50-L100"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_compute_table_impl.h"
    blob: "d0cd4cdc63906a31c565700a9154a93cc870b898"
    lines: "17-76"
    symbol: "p521_ecmult_gen_compute_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_compute_table_impl.h#L17-L76"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "848-857"
    symbol: "p521_ge_impl_from_storage; p521_ge_from_storage"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L848-L857"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-077176"
    note: "Source follow-up record; it verified the default table's C/C++ linkage; this finding covers macro overrides against the fixed initializer."
  - type: "cites"
    target: "GRV-078346"
    note: "Analysed COMB_POINTS/table cardinality for the default 11x6 configuration and left override safety to follow-ups; this finding answers that override question."
  - type: "cites"
    target: "FND-115705"
    note: "Documents missing all-entry test coverage of the shipped default table; this finding is the table-versus-macro inconsistency under overrides."
follow_ups: []
---

## What the text says

`precomputed_ecmult_gen.h` (lines 29-41) allows `COMB_BLOCKS` and `COMB_TEETH` overrides through `#ifndef` and derives `COMB_RANGE`, `COMB_SPACING`, `COMB_BITS` and `COMB_POINTS`. `precomputed_ecmult_gen.c` (lines 1-382) ships one fixed 11-row by 32-entry initializer commented BLOCKS=11, TEETH=6, SPACING=8; `p521_ecmult_gen` (`ecmult_gen_impl.h`, lines 68-90) indexes it with a `COMB_POINTS - 1` mask.

## The issue

Overrides change the array extent, spacing and index mask, but nothing checks the shipped initializer. With `-DCOMB_BLOCKS=12`, 11 of 12 rows are initialized and C zero-fills the last; block 11 recodes to `abs = 0` and adds the zero storage point x=0, y=0 (not on P-521). With `-DCOMB_TEETH=5`, a 16-entry row receives 32 initializers: the compiler warns and keeps the first 16, computed for spacing 8, not runtime spacing 10. `-DCOMB_TEETH=7` or 8 partly zero-fills rows, so high indices read zeros. No `#error`, static assertion or `VERIFY_CHECK` ties the table to the macros; the generator's teeth check and `tooth_pts[8]` are in `p521_ecmult_gen_compute_table`, not called by a normal build.

## Does it matter

Only non-default builds overriding these macros are affected; the default 11x6 build is unchanged. Such builds can compile and silently compute wrong generator multiplications from zero or wrongly spaced entries, misleading a developer retuning the comb. It is informational because no default deployment reaches it.

## What would fix it

Add a preprocessor check rejecting `COMB_BLOCKS != 11` or `COMB_TEETH != 6` unless the table is regenerated, or have the generator emit a static assertion tying table dimensions to the macros.

## Words I introduce

None; the file, macro and function names are the source's own.

## Detailed evidence

All paths are in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`; blobs were recomputed with `git hash-object` and match `PIN-EXT-ext-libsecp521r1`:

- `p521/src/precomputed_ecmult_gen.h` (blob `11994fbe8a6c6aaf3ad96d3bd1933de944f7db44`), L29-34: `COMB_BLOCKS` (default 11) and `COMB_TEETH` (default 6) are `#ifndef`-guarded. L37-40: `COMB_RANGE = ((P521_SC_BITS + COMB_BLOCKS * COMB_TEETH - 1) / (COMB_BLOCKS * COMB_TEETH))`, `COMB_SPACING = COMB_RANGE`, `COMB_BITS = COMB_BLOCKS * COMB_TEETH * COMB_SPACING`, `COMB_POINTS = (1 << (COMB_TEETH - 1))`. L41 declares `p521_ecmult_gen_prec_table[COMB_BLOCKS][COMB_POINTS]`.
- `p521/src/precomputed_ecmult_gen.c` (blob `64703d077ba76df4e82b04769e0f1c54c05cbd42`), L1 comment `Generated by p521/src/precompute_ecmult_gen.c (BLOCKS=11 TEETH=6 SPACING=8)`; L7 defines `const p521_ge_storage p521_ecmult_gen_prec_table[COMB_BLOCKS][COMB_POINTS] = {`; L8-381 contain 11 braced rows and 352 `P521_FE_STORAGE_CONST` entries; L382 `};`.
- `p521/src/ecmult_gen_impl.h` (blob `4aff7f1cfacda0895129a00726ce293943824a68`), L53 `uint32_t recoded[(COMB_BITS + 31) >> 5];`; L63-65 fills `i < 2 * P521_SC_WORDS && i < ((COMB_BITS + 31) >> 5)`; L68-79 loops `comb_off` and block/tooth, advancing `bit_pos += COMB_SPACING`; L81-82 compute `sign` and `abs = (bits ^ ((uint32_t)0 - sign)) & (COMB_POINTS - 1)`; L86-88 cmov `p521_ecmult_gen_prec_table[block][index]`; L83-84 `VERIFY_CHECK(sign == 0 || sign == 1)` and `VERIFY_CHECK(abs < COMB_POINTS)` are tautological after the mask. L35-44 `p521_ecmult_gen_scalar_diff` loops `COMB_BITS - 1`, so the scalar offset tracks the overridden `COMB_BITS`.
- `p521/src/ecmult_gen_compute_table_impl.h` (blob `d0cd4cdc63906a31c565700a9154a93cc870b898`), L17-26: `points = (size_t)1 << (teeth - 1)`, `VERIFY_CHECK(teeth >= 1 && teeth <= 8)`; L46 `p521_gej tooth_pts[8];`; L49-54 fills `tooth_pts[tooth]` for `tooth < teeth`. This function is called by the generator `p521/src/precompute_ecmult_gen.c` L43, not by library runtime code.
- `p521/src/group_impl.h` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`), L848-852 `p521_ge_impl_from_storage` calls the two field from-storage decoders and sets `r->infinity = 0`; L853-856 `p521_ge_from_storage` adds only `P521_GE_VERIFY`, whose body (L33-41 under `VERIFY`) checks field magnitudes and `infinity` in {0,1}, not the curve equation. A zero `p521_ge_storage` therefore becomes x=0,y=0,infinity=0.

Arithmetic for the override combinations:

- General: `COMB_RANGE = ceil(521 / (B*T))`, so `COMB_BITS = B*T*ceil(521/(B*T)) >= 521` for every positive pair `(B, T)`; the macro arithmetic never under-covers the scalar by itself. The failure is between the derived dimensions/indexing and the fixed initializer.
- `-DCOMB_BLOCKS=12` (T=6): B*T=72, `COMB_RANGE=8`, `COMB_SPACING=8`, `COMB_BITS=576`, `COMB_POINTS=32`; the declared table is `[12][32]`, initialized with 11 rows so row 11 is all zero. `comb_off=7`; for block 11 tooth 0 `bit_pos = 7 + 11*6*8 = 535`, through `575` for tooth 5. All these bit positions are above the 521-bit scalar, so `bits = 0`, `sign = 0`, `abs = 0`; the code selects `prec_table[11][0]` (zero storage) and calls `p521_gej_add_ge` with the decoded (0,0,infinity=0) point. No check in L83-84 rejects it.
- `-DCOMB_TEETH=5` (B=11): `COMB_RANGE = ceil(521/55) = 10`, `COMB_SPACING=10`, `COMB_BITS=550`, `COMB_POINTS=16`; the declared rows are `[11][16]`, but each of the 11 supplied rows has 32 entries. A C compiler diagnoses excess elements per row; with default gcc this is a warning, with `-Werror` the build fails. Without `-Werror`, the first 16 entries of each row remain; those were generated by the T=6, spacing-8 layout (entry index i in [0,16) fixes the 6th tooth sign and uses tooth positions spaced 8), and the runtime now uses 5 teeth spaced 10, so values and positions are both mismatched.
- `-DCOMB_TEETH=7` (B=11): `COMB_RANGE=7`, `COMB_SPACING=7`, `COMB_BITS=539`, `COMB_POINTS=64`; `[11][64]` with 32 entries per row leaves 32 zeros at the end of every row; `abs` can reach 63 and read them. `-DCOMB_TEETH=8`: `COMB_RANGE=6`, spacing 6, `COMB_BITS=528`, `COMB_POINTS=128`, 32 of 128 entries per row initialized.
- The macro overrides also change `COMB_SPACING` (10 for T=5, 7 for T=7, 6 for T=8) relative to the spacing 8 encoded in the shipped entries, so even retained nonzero entries describe the wrong powers of G.

A stand-alone C probe (a small synthetic `int[3][2] = {{1,2},{3,4}}` and an `int[1][2]` with four initializers, compiled with gcc, not upstream code) confirmed the two C rules used above: omitted rows are zero-initialized silently, and excess initializers are a warning by default and an error under `-Werror`. No file in the pinned tree contains an `#error`, `_Static_assert`/`static_assert`, or runtime check on the relation between `p521_ecmult_gen_prec_table` and the overridden macros; `precompute_ecmult_gen.c` L41-52 sizes and prints the generated table only when the developer runs it.

## Prior records

- GRV-077176 (TASK-091466) checked the C/C++ linkage of the default `p521_ecmult_gen_prec_table` and stated the table is 11x32 at the default macros; it did not consider overriding the macros.
- GRV-078346 (TASK-092309) derived `COMB_POINTS == 1 << (COMB_TEETH - 1)` and the default 11x6 cardinality match, and explicitly deferred override safety to follow-up questions.
- FND-115705 (TASK-925529) records that no test independently checks all 352 default table entries against `p521/tools/reference.py`; it treats the default table as consistent and does not analyse macro overrides.
- FND-108611 covers stack residue of the last selected entry under gcc -O3; unrelated to macro/table consistency.
