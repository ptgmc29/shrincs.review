---
id: "FND-120146"
type: "finding"
title: "secp521r1_preallocated.h omits alignment contract while preallocated_create casts void* directly to context*"
summary: "Unlike upstream include/secp256k1_preallocated.h, p521/include/secp521r1_preallocated.h omits any alignment requirement for void *prealloc, while p521_impl.h:165 and 192 cast prealloc directly to secp521r1_context * (containing uint64_t limbs and pointers) without checking alignment."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-086895"
lease: "LSE-131904"
finding_type: "impl-bug"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: concrete API contract omission paired with an unchecked misaligned pointer cast in caller-managed memory APIs (secp521r1_context_preallocated_create and secp521r1_context_preallocated_clone). Callers passing malloc/max_align_t-aligned buffers are unaffected, but embedded/no-malloc callers allocating a byte array based on p521/include/secp521r1_preallocated.h (which omits upstream secp256k1_preallocated.h's alignment requirement entirely) trigger ISO C misaligned-pointer UB and strict-alignment faults on 64-bit scalar/field limbs and pointers."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_context_preallocated_create (p521/src/p521_impl.h:148-171) and secp521r1_context_preallocated_clone (lines 187-195) cast caller-supplied void *prealloc directly to secp521r1_context * (lines 165 and 192) with no alignment check, while p521/include/secp521r1_preallocated.h (lines 1-36) omits all API documentation including upstream include/secp256k1_preallocated.h's explicit requirement that prealloc be 'suitably aligned to hold an object of any type' (and no other file under p521/include/, p521/README.md, or p521/doc/ mentions alignment for preallocated contexts). Because struct secp521r1_context_struct (p521/src/p521_impl.h:60-65) begins with p521_ecmult_gen_context (p521/src/ecmult_gen.h:14-19), whose first field is p521_scalar scalar_offset containing uint64_t d[9] in BOTH 9x58 and 21x25 builds (p521/src/scalar.h:18-20) alongside callback pointers and field limbs, passing an unaligned byte buffer such as unsigned char buf[size] (a natural no-malloc usage when no alignment rule is documented) triggers ISO C misaligned pointer conversion undefined behavior (C99/C11 6.3.2.3p7) and misaligned 64-bit stores/loads during p521_ecmult_gen_context_build (line 169) and blinding, causing UBSan errors and SIGBUS faults on strict-alignment architectures."
targets:
  - "IMP-ext-libsecp521r1"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-108216"
  - type: "cites"
    target: "FND-109847"
  - type: "cites"
    target: "FND-106428"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); no repository code was compiled or executed."
  - "Heap-allocated buffers from malloc() (used by secp521r1_context_create at p521_impl.h:179 and p521/src/test_link.c:55-59) are max_align_t-aligned and unaffected; the defect affects no-malloc callers supplying under-aligned byte arrays."
evidence: "Static inspection of p521/include/secp521r1_preallocated.h:1-36 (zero comments), p521/src/p521_impl.h:60-65 and 148-195, p521/src/ecmult_gen.h:14-19, and p521/src/scalar.h:17-20, contrasted with upstream include/secp256k1_preallocated.h:41-43,83-85 in the same checkout, plus exhaustive grep for align across p521/include/, p521/README.md, and p521/doc/ returning zero matches."
finder_confidence: 0.96
prior_art: "Answers TASK-086895 directly. Extends context lifecycle findings FND-108216 (missing context_is_proper checks) and FND-109847 (undocumented unblinded generator defaults) to the undocumented alignment contract and unchecked void *prealloc cast in secp521r1_context_preallocated_create and secp521r1_context_preallocated_clone. Checked upstream/main findings/ via git grep and MCP duplicate_check: zero prior findings cover prealloc alignment."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_preallocated.h"
    blob: "97fce265f9a822b2dee098ba95cb982a4e7b9157"
    lines: "1-36"
    symbol: "secp521r1_context_preallocated_create and clone declarations"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_preallocated.h#L1-L36"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "60-65"
    symbol: "struct secp521r1_context_struct"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L60-L65"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "148-195"
    symbol: "secp521r1_context_preallocated_create and secp521r1_context_preallocated_clone"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L148-L195"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen.h"
    blob: "86d4b4fd24d15604e9b2504b498d4ab4f5e7e9d3"
    lines: "14-19"
    symbol: "p521_ecmult_gen_context"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen.h#L14-L19"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar.h"
    blob: "164c97e260fc3186ec65b413963686a74d06971b"
    lines: "17-20"
    symbol: "p521_scalar (uint64_t limbs)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar.h#L17-L20"
follow_ups:
  - title: "Does secp521r1_context_preallocated_clone fail safely if prealloc overlaps ctx?"
    question: "In p521/src/p521_impl.h:187-195, secp521r1_context_preallocated_clone casts prealloc to secp521r1_context * and executes *ret = *ctx without checking whether prealloc overlaps ctx. Does C struct assignment on partially overlapping prealloc and ctx trigger undefined behavior?"
    why: "ISO C forbids struct assignment between partially overlapping objects (C99/C11 6.5.16.1p3), and secp521r1_preallocated.h documents no non-overlap rule for preallocated_clone."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_scratch_space_create align internal allocations for 64-bit P-521 limbs?"
    question: "In p521/src/p521_impl.h:236-251 and src/scratch_impl.h, does secp521r1_scratch_space_create guarantee 8-byte alignment for p521_ge, p521_scalar, and p521_fe arrays allocated inside p521_ecmult_multi_var across both 32-bit and 64-bit platforms?"
    why: "p521_scalar uses uint64_t limbs even on 32-bit platforms, so scratch sub-allocations aligned only to sizeof(void*) could misalign 64-bit scalar arrays on 32-bit strict-alignment CPUs."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521/include/secp521r1_preallocated.h` declares `secp521r1_context_preallocated_create(void *prealloc, unsigned int flags)` and `secp521r1_context_preallocated_clone(const secp521r1_context *ctx, void *prealloc)` with no comments or alignment requirements. In `p521/src/p521_impl.h` lines 148-171 and 187-195, both functions check only `prealloc != NULL`, cast `prealloc` directly to `secp521r1_context *`, and write `ecmult_gen_ctx` and callbacks through the cast pointer.

## The issue

This finding is about an undocumented alignment requirement and unchecked pointer cast in `rbitcoin-org/libsecp521r1`. Unlike upstream `include/secp256k1_preallocated.h`, `p521/include/secp521r1_preallocated.h` omits the requirement that `prealloc` be suitably aligned to hold an object of any type, and neither `preallocated_create` nor `preallocated_clone` checks alignment. Because `struct secp521r1_context_struct` begins with `p521_scalar` (`uint64_t d[9]`), casting an under-aligned caller byte array causes ISO C undefined behavior and misaligned 64-bit accesses during blinding.

## Does it matter

Yes for embedded and no-malloc callers—the primary users of `secp521r1_preallocated.h`. A caller following the header and passing a stack or static `unsigned char` buffer hits UndefinedBehaviorSanitizer failures and `SIGBUS` faults on strict-alignment targets. Callers passing `malloc` buffers are unaffected.

## What would fix it

Restore the explicit `max_align_t` alignment requirement and lifetime documentation in `p521/include/secp521r1_preallocated.h` (matching `include/secp256k1_preallocated.h`), or verify `((uintptr_t)prealloc % alignof(secp521r1_context)) == 0` via `ARG_CHECK` (or internally align within `preallocated_size`).

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Missing alignment contract vs upstream `secp256k1_preallocated.h`

- `p521/include/secp521r1_preallocated.h` (lines 1-36) contains zero documentation comments on any of its five functions. An exhaustive grep for `align` across `p521/include/`, `p521/README.md`, and `p521/doc/` returns zero matches.
- By contrast, upstream `include/secp256k1_preallocated.h` in the exact same repository explicitly warns at lines 41-43 (for `preallocated_create`) and lines 83-85 (for `preallocated_clone`): *"The caller must provide a pointer to a rewritable contiguous block of memory of size at least `secp256k1_context_preallocated_size(flags)` bytes, suitably aligned to hold an object of any type."*

### 2. Unchecked cast and `uint64_t` alignment requirement in `p521/src/p521_impl.h`

- `p521/src/p521_impl.h:148-171` checks `prealloc == NULL` (line 153), `flags` (line 157), and `declassify` (line 161), then immediately executes `ret = (secp521r1_context *)prealloc;` (line 165), writes function/data pointers `ret->illegal_callback` and `ret->error_callback` (lines 166-167), and calls `p521_ecmult_gen_context_build(&ret->ecmult_gen_ctx)` (line 169).
- `p521/src/p521_impl.h:187-195` (`secp521r1_context_preallocated_clone`) similarly casts `ret = (secp521r1_context *)prealloc;` (line 192) and executes `*ret = *ctx;` (line 193) with no alignment check.
- `struct secp521r1_context_struct` (`p521/src/p521_impl.h:60-65`) starts with `p521_ecmult_gen_context ecmult_gen_ctx` (`p521/src/ecmult_gen.h:14-19`), whose first member `p521_scalar scalar_offset` is `uint64_t d[9]` (`p521/src/scalar.h:18-20`) under BOTH the `9x58` and `21x25` field backends.
- Converting an under-aligned `void *` (such as an `unsigned char` array whose address is not 8-byte aligned) to `secp521r1_context *` violates ISO C99/C11 §6.3.2.3p7 (undefined behavior), and dereferencing `ret->ecmult_gen_ctx.scalar_offset` during `p521_ecmult_gen_context_build` and `p521_ecmult_gen_blind` performs unaligned 64-bit accesses.
