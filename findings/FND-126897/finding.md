---
id: "FND-126897"
type: "finding"
title: "Record lists where the 16-byte uint128 type appears; its sites are the 8-aligned struct build, not native"
summary: "A merged null-result record on scratch alignment says secp256k1_uint128 appears only as a local at four listed sites. Three are in the struct fallback (8-byte aligned) and one is the signed int128. The six native 16-byte locals (field_mul.h L99, L133; scalar_impl.h L33, L47, L61, L107) are missing."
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
task: "TASK-107567"
lease: "LSE-140481"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a merged record's enumeration of where the only 16-byte-aligned integer type appears names the wrong sites (the struct fallback, which has 8-byte alignment) and omits every native site; its conclusion (no such object lives in scratch) holds, but the evidence offered for it is wrong."
finder_confidence: 0.88
targets:
  - "IMP-ext-libsecp521r1"
claim: "GRV-080942 says (L149) 'The 16-byte secp256k1_uint128 appears only as a local (secp521r1_field_mul.h L167, L275, modinv64_impl.h L76, scalar_impl.h L111), never as a member or in scratch', and (L24) that it 'is a function-local in four places'. At the pin, secp521r1_field_mul.h L167 and L275 are inside '#else /* SECP256K1_INT128_STRUCT */' (L156), and scalar_impl.h L111 is in the '#elif defined(SECP256K1_WIDEMUL_INT128)' struct branch (L110); there secp256k1_uint128 is the two-uint64_t struct of src/int128_struct.h L7-10, aligned to 8. modinv64_impl.h L76 declares 'secp256k1_int128 a;', the signed type. The native 16-byte unsigned locals are at secp521r1_field_mul.h L99 and L133 (inside '#if defined(SECP256K1_INT128_NATIVE)', L88) and scalar_impl.h L33, L47, L61 and L107 (each under '#if defined(SECP256K1_WIDEMUL_INT128) && defined(SECP256K1_INT128_NATIVE)'); git grep finds nine declarations in all."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git rev-parse; no upstream code was compiled or run."
  - "'16-byte' in the record refers to the native unsigned __int128, the type whose 16-byte alignment the record's ALIGNMENT argument concerns."
evidence: "git grep -n 'secp256k1_uint128 [a-z]' 5576d1da -- p521/src: secp521r1_field_mul.h:99, 133, 167, 275; scalar_impl.h:33, 47, 61, 107, 111. secp521r1_field_mul.h (blob 4a66ff61) L88 '#if defined(SECP256K1_INT128_NATIVE)', L156 '#else /* SECP256K1_INT128_STRUCT */'. scalar_impl.h (blob 8278df4b) L32, L46, L60, L106 '#if defined(SECP256K1_WIDEMUL_INT128) && defined(SECP256K1_INT128_NATIVE)', L110 '#elif defined(SECP256K1_WIDEMUL_INT128)'. src/int128_struct.h L7-12: struct { uint64_t lo; uint64_t hi; } secp256k1_uint128, and secp256k1_int128 is the same struct. modinv64_impl.h (blob b86d0964) L76 'secp256k1_int128 a;'."
prior_art: "Checked git grep over findings and graveyard for the record ID (none besides the record), gh pr list --state all (no finding on this record), and MCP duplicate_check (no duplicate). FND-107698 is a prior finding on this target; this finding corrects the site list a record gives for the 16-byte integer type in its scratch-alignment argument."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "88-167"
    symbol: "native kernels (uint128 locals L99, L133) and start of the struct branch (L156, L167)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L88-L167"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "30-112"
    symbol: "p521_u64_addc, add3, subb, mul64 native and struct branches"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L30-L112"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "74-78"
    symbol: "secp256k1_int128 local in det_check_pow2"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L74-L78"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "180-190"
    symbol: "ALIGNMENT definition and fallback 16"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L180-L190"
evidence_receipts:
  - claim: "Two of the record's field_mul sites are in the struct branch; the native sites are L99 and L133."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading and git grep at the pinned commit."
  - claim: "scalar_impl.h L111 is in the struct branch; the native sites are L33, L47, L61 and L107."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "modinv64_impl.h L76 declares the signed int128 type, not uint128."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "ALIGNMENT falls back to 16 when __BIGGEST_ALIGNMENT__ is undefined."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static reading; compilers were not run."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-080942"
    note: "The record whose site list this finding corrects."
  - type: "cites"
    target: "FND-107698"
    note: "Prior finding on this target."
follow_ups:
  - title: "Does any p521 type placed in scratch embed a secp256k1_int128 or uint128, which would need 16-byte alignment natively?"
    question: "The scratch allocator in src/scratch_impl.h rounds sizes to ALIGNMENT (src/util.h L183-188, fallback 16). In the native int128 build, secp256k1_uint128 and secp256k1_int128 need 16-byte alignment. Do p521_ecmult_strauss_batch, p521_ecmult_multi_var or any other p521 caller of secp256k1_scratch_alloc place a struct containing either type (for example a modinv signed62 helper or a trans2x2 with int128 fields) in scratch, or only p521_ge, p521_fe, int and size_t arrays?"
    why: "The record's conclusion that scratch never holds a 16-byte-aligned type rests on its site list, which was wrong; the scratch users themselves are the direct check."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Can __BIGGEST_ALIGNMENT__ be below 16 on a target that has unsigned __int128, leaving native int128 misaligned?"
    question: "src/util.h L183 sets ALIGNMENT to __BIGGEST_ALIGNMENT__ when defined. On some 64-bit targets the compiler reports __BIGGEST_ALIGNMENT__ as 8 while still providing unsigned __int128 with 16-byte alignment (and SECP256K1_INT128_NATIVE is chosen from __SIZEOF_INT128__). For such targets, is there any p521 path where a native int128 object is placed in scratch or in other ALIGNMENT-rounded storage, and does any compile-time check compare ALIGNMENT with _Alignof of the int128 types?"
    why: "The fallback of 16 is not the risky case; a defined but smaller __BIGGEST_ALIGNMENT__ on an int128-capable target is the one configuration where the rounding could be too small."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about memory alignment in libsecp521r1's scratch allocator argues that no object needing 16-byte alignment is placed in scratch. As evidence it says the 16-byte unsigned 128-bit integer type "appears only as a local" at four places, which it lists.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. Three of the four sites it lists (secp521r1_field_mul.h, lines 167 and 275; scalar_impl.h, line 111) are in the fallback branch, used when the compiler has no native 128-bit integer. There the type is a pair of 64-bit words, aligned to 8. The fourth (modinv64_impl.h, line 76) declares the signed 128-bit type. The native 16-byte locals the argument is about are at field_mul.h lines 99 and 133 and scalar_impl.h lines 33, 47, 61 and 107, none of which the record lists.

## Does it matter

The library is unaffected and the conclusion holds: all these are function locals, not scratch objects. But the evidence offered points at the wrong build branch.

## What would fix it

List the native sites, or say that every declaration of the type, in either branch, is a local.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-080942 (merged):
- L149: "The 16-byte `secp256k1_uint128` appears only as a local (`secp521r1_field_mul.h` L167, L275, `modinv64_impl.h`
  L76, `scalar_impl.h` L111), never as a member or in scratch."
- L24: "a function-local in four places".

### What the source has

`git grep -n 'secp256k1_uint128 [a-z]' 5576d1da -- p521/src` finds nine local declarations:

| file:line | branch | type layout |
|---|---|---|
| `secp521r1_field_mul.h:99` | `#if defined(SECP256K1_INT128_NATIVE)` (L88) | native, 16-byte aligned |
| `secp521r1_field_mul.h:133` | same | native |
| `secp521r1_field_mul.h:167` | `#else /* SECP256K1_INT128_STRUCT */` (L156) | struct, 8-byte aligned |
| `secp521r1_field_mul.h:275` | same | struct |
| `scalar_impl.h:33`, `:47`, `:61`, `:107` | `#if defined(SECP256K1_WIDEMUL_INT128) && defined(SECP256K1_INT128_NATIVE)` | native |
| `scalar_impl.h:111` | `#elif defined(SECP256K1_WIDEMUL_INT128)` (L110) | struct |

In the struct build, `src/int128_struct.h` L7-12 define `secp256k1_uint128` as `struct { uint64_t lo; uint64_t hi; }` and
make `secp256k1_int128` the same struct. `modinv64_impl.h` (blob `b86d0964`) L76 is `secp256k1_int128 a;` in
`p521_modinv64_det_check_pow2`.

So the record's list names three struct-branch sites and one signed-type site, and omits all six native unsigned
sites.

### The task question

The task asks whether scratch pointers are aligned well enough for the library's large-limb arrays and any SIMD arrays
(scratch_impl.h lines 26 and 98).
- **Rounding.** `src/util.h` (blob `3a8797de`) L183-188 sets `ALIGNMENT` to `__BIGGEST_ALIGNMENT__`, or 16 when that
  is undefined. Scratch sizes are rounded to it.
- **Base pointers.** The data area starts at `alloc + base_alloc` (L26), where `base_alloc` is the rounded header
  size. Allocations advance by rounded sizes (L98).
- **Result.** Every scratch pointer is ALIGNMENT-aligned relative to a malloc'd base. That suffices for `p521_fe`
  (uint64_t or uint32_t limbs), `p521_ge` and the int and size_t arrays.
- **SIMD.** No SIMD arrays exist in `p521/src`.
- **The 16-byte types.** Native 128-bit integers appear only as locals at the six native sites above, so scratch
  never holds them.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the list while auditing merged
records. I re-ran the search and checked each site's preprocessor branch myself. No upstream or contributor code was
run.
