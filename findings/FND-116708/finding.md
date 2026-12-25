---
id: "FND-116708"
type: "finding"
title: "p521_ecmult_compute_table and precompute_ecmult narrow table_size to int, breaking WINDOW_G 17..24"
summary: "In libsecp521r1, precomputed_ecmult.h allows WINDOW_G up to 24, yet ecmult_compute_table_impl.h computes int table_size = 1 << (window_g - 2) and precompute_ecmult.c narrows ECMULT_TABLE_SIZE to int. On 16-bit int hosts permitted by assumptions.h, WINDOW_G 17..24 causes shift UB and overflows."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "area code auditor"
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "strict adversarial refuter"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-105991"
lease: "LSE-127934"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml (severity-3): a build-time table-generation portability defect with no impact on standard 32-bit-int hosts or default WINDOW_G=13, yet on 16-bit int hosts (such as LP32 with 16-bit int and >=32-bit long/size_t, explicitly permitted by src/assumptions.h:27) configured with documented ECMULT_WINDOW_SIZE in 17..24 it drops upstream libsecp256k1's size_t table sizing, causing signed left-shift undefined behaviour in p521_ecmult_compute_table and narrowing table_size to negative or zero in precompute_ecmult.c."
claim: "Under rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 on a C89/C99 target with 16-bit int and >=32-bit long/size_t (LP32, permitted by src/assumptions.h:27, which asserts only UINT_MAX <= UINT32_MAX) built with a valid ECMULT_WINDOW_SIZE in 17..24 (permitted by p521/src/precomputed_ecmult.h:20-24 where ECMULT_TABLE_SIZE(w) uses 1L << (w - 2)), p521_ecmult_compute_table (p521/src/ecmult_compute_table_impl.h:20-21) drops upstream size_t and evaluates signed int 1 << (window_g - 2) (ISO C undefined behaviour for shift >= 15 on 16-bit int), while precompute_ecmult.c (lines 37-40, 53-58, 80-82) narrows ECMULT_TABLE_SIZE(WINDOW_G) to signed int, yielding -32768 at WINDOW_G=17 (wrapped malloc -> OOM exit at L59-61) and 0 at WINDOW_G=18..24 (malloc(0) followed by shift UB, an out-of-bounds table[0] write, and malformed p521_pre_g[0] codegen)."
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "A C89/C99 build host with 16-bit signed int (INT_MAX == 32767, UINT_MAX == 65535) and >=32-bit long and size_t (LP32, e.g., m68k -mshort), which satisfies src/assumptions.h:23-27 and has enough size_t range for WINDOW_G in 17..24 (4.5 MB to 604 MB per table, where upstream's size_t implementation works cleanly)."
  - "ECMULT_WINDOW_SIZE set to a value in 17..24, which passes the compile-time guard in p521/src/precomputed_ecmult.h:20-22 and triggers precompute_ecmult via p521/Makefile:61-66."
  - "All cited files were verified read-only at commit 5576d1da62415864b2046e0e208ad63f89d95258 without executing upstream C code."
evidence: "Read-only inspection of p521/src/precomputed_ecmult.h:17-24, p521/src/ecmult_compute_table_impl.h:16-35, p521/src/precompute_ecmult.c:37-83, src/assumptions.h:23-27, upstream src/ecmult.h:49, upstream src/ecmult_compute_table_impl.h:19,27, upstream src/precompute_ecmult.c:23,44-45, and p521/UPSTREAM.md. At WINDOW_G=17 on LP32 16-bit int, ECMULT_TABLE_SIZE(17) = 1L << 15 = 32768L narrows via (int) at precompute_ecmult.c:53 to -32768 (sign-extending to ~SIZE_MAX in malloc at L57-58 and aborting OOM at L59-61), while p521_ecmult_compute_table directly hits 1 << 15 signed-shift UB at ecmult_compute_table_impl.h:21. At WINDOW_G=18..24, (int)ECMULT_TABLE_SIZE(WINDOW_G) narrows to 0, calling malloc(0) at L57-58; on non-NULL malloc(0), L64 enters p521_ecmult_compute_table, executes 1 << 16..22 shift UB at L21, writes 144-byte (9x58) or 136-byte (21x25) table[0] OOB into the 0-byte allocation at L25, and L39/L80/L82 emit invalid C89 zero-length p521_pre_g[0] / p521_pre_g_261[0]."
evidence_receipts:
  - claim: "p521/src/precomputed_ecmult.h:20-24 permits ECMULT_WINDOW_SIZE in 2..24 and defines ECMULT_TABLE_SIZE(w) as (1L << ((w) - 2)) (long, at least 32 bits)."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static source verification at pinned commit."
  - claim: "p521/src/ecmult_compute_table_impl.h:20-21 uses signed int j and int table_size = 1 << (window_g - 2) instead of upstream size_t and ECMULT_TABLE_SIZE(window_g), causing signed shift UB for window_g in 17..24 on 16-bit int."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Verified against ISO C89 6.3.7 / C99 6.5.7p3-p4 and upstream src/ecmult_compute_table_impl.h:19,27."
  - claim: "p521/src/precompute_ecmult.c:37-40,53-58,80-82 casts ECMULT_TABLE_SIZE(WINDOW_G) to int, narrowing 32768L to -32768 (WINDOW_G=17, OOM exit) and 65536L..4194304L to 0 (WINDOW_G=18..24, malloc(0) + table[0] OOB write + p521_pre_g[0] codegen)."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Exact C integer conversion analysis under LP32 16-bit two's-complement int (verified by src/assumptions.h:44-47); no 16-bit compiler executed."
finder_confidence: 0.94
prior_art: "Checked upstream/main findings/ via git grep and MCP duplicate_check (duplicate: false, 0 matches). Cites FND-108611 (on COD-ext-libsecp521r1-scalar-group-ecmult), FND-113772 (OOM allocation leak in precompute_ecmult.c:57-62), and FND-115624 (16-bit unsigned int print_fe32 truncation in precompute_ecmult_gen.c:32). Distinct from FND-115624 and FND-113772 because this defect is signed-int shift UB and table-size narrowing in p521_ecmult_compute_table and precompute_ecmult.c for WINDOW_G in 17..24 rather than hex-limb printing or OOM freeing."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_compute_table_impl.h"
    blob: "6640e86d8f7bdee746e77399f99fdd5e7e4e4776"
    lines: "16-35"
    symbol: "p521_ecmult_compute_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_compute_table_impl.h#L16-L35"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precompute_ecmult.c"
    blob: "fe7c86a5d47240c88d9cd3b3a5b08fa818bf9795"
    lines: "37-83"
    symbol: "print_table, main"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precompute_ecmult.c#L37-L83"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult.h"
    blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"
    lines: "17-24"
    symbol: "ECMULT_WINDOW_SIZE, ECMULT_TABLE_SIZE"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult.h#L17-L24"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/assumptions.h"
    blob: "c87c74c9cf29e0708b29fd649cf1f818e436b625"
    lines: "23-27"
    symbol: "UINT_MAX <= UINT32_MAX"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/assumptions.h#L23-L27"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-108611"
    note: "Prior finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding instead targets table-size signed-int narrowing and shift UB in p521_ecmult_compute_table and precompute_ecmult.c."
  - type: "cites"
    target: "FND-113772"
    note: "Prior finding on precompute_ecmult.c OOM freeing; this finding instead targets int narrowing of ECMULT_TABLE_SIZE and signed left-shift UB for WINDOW_G in 17..24."
  - type: "cites"
    target: "FND-115624"
    note: "Distinct from print_fe32 limb truncation in precompute_ecmult_gen.c: here table_size itself overflows signed int and triggers shift UB in ecmult_compute_table_impl.h and precompute_ecmult.c."
follow_ups:
  - title: "Do p521_ecmult and p521_ecmult_verify_antipa truncate int32_t wNAF digits into int n when WINDOW_G > 16 on 16-bit int?"
    question: "In p521/src/ecmult_impl.h lines 126, 237, 244-254 (p521_ecmult), and lines 470, 480-486 (p521_ecmult_verify_antipa), p521_wnaf_g_t is widened to int32_t for WINDOW_G > 16 (digits up to +/-8,388,607 for WINDOW_G=24), yet both verification loops assign wnaf_ng0[i], wnaf_ng1[i], wnaf_ng[i], wnaf_w0[i], and wnaf_w1[i] into a local signed int n before passing n to p521_ecmult_table_get_ge_storage. On 16-bit int targets permitted by src/assumptions.h line 27, does int n truncate wNAF digits exceeding +/-32767 and silently break P-521 Schnorr verification? Searched p521/src/tests.c, test_verify.c, and tests_exhaustive.c: none compile or test WINDOW_G > 16."
    why: "Checks whether the runtime verification loops drop the int32_t widening promised at ecmult_impl.h lines 121-129 when built on 16-bit int targets with WINDOW_G in 17..24."
    targets:
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does p521_scalar_cadd_bit in scalar_low_impl.h hit 1U << bit UB on 16-bit int and drop bit >= 32?"
    question: "In p521/src/scalar_low_impl.h lines 65-71 (p521_scalar_cadd_bit), line 68 checks if (flag && bit < 32) and line 69 evaluates *r = (*r + (1U << bit)) % EXHAUSTIVE_TEST_ORDER. First, on 16-bit unsigned int targets (permitted by src/assumptions.h line 27), does 1U << bit trigger shift-width UB for bit in 16..31? Second, compared to full-order p521/src/scalar_impl.h line 256 (which accepts bit < 521), does silently ignoring bit in 32..520 cause EXHAUSTIVE_TEST_ORDER builds to diverge from full-order cadd_bit semantics? Searched p521/src/tests_exhaustive_order_impl.h (ex_test_scalar, lines 70-112): p521_scalar_cadd_bit is never called."
    why: "Verifies an untested scalar helper in the EXHAUSTIVE_TEST_ORDER test backend where both 16-bit shift UB and bit >= 32 truncation can silently hide defects."
    targets:
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/precomputed_ecmult.h`, lines 20 to 24, `ECMULT_WINDOW_SIZE` may be set anywhere from 2 to 24, and `ECMULT_TABLE_SIZE(w)` computes `1L << ((w) - 2)` in `long` arithmetic. Meanwhile, `src/assumptions.h`, lines 23 to 27, caps `UINT_MAX` at `UINT32_MAX` without excluding sixteen-bit `int` hosts.

## The issue

This finding concerns `libsecp521r1`, not SHRINCS itself. Unlike upstream `src/ecmult_compute_table_impl.h`, lines 19 and 27, and `src/precompute_ecmult.c`, lines 23, 44, and 45—which size and index tables with `size_t`—`p521/src/ecmult_compute_table_impl.h`, lines 20 and 21, computes `int table_size = 1 << (window_g - 2)`, and `p521/src/precompute_ecmult.c`, lines 37, 38, and 53, casts `ECMULT_TABLE_SIZE(WINDOW_G)` to `int` and passes `int size` to `print_table`. On a sixteen-bit `int` host, every permitted `ECMULT_WINDOW_SIZE` from 17 to 24 overflows sixteen-bit signed `int`, triggering undefined left-shift behaviour and negative or zero allocation sizes.

## Does it matter

Standard thirty-two-bit-`int` hosts and default `WINDOW_G = 13` are unaffected. On a sixteen-bit `int` host with thirty-two-bit `size_t` using a large window (17 to 24), `precompute_ecmult` aborts with a wrapped `malloc` at window 17, or at windows 18 to 24 hits undefined shift behaviour, writes `table[0]` past a zero-byte allocation, and emits zero-length arrays.

## What would fix it

Restore upstream `size_t` types for `ECMULT_TABLE_SIZE`, `table_size`, loop indices, and `print_table`'s `size` in `p521/src/precomputed_ecmult.h`, `p521/src/ecmult_compute_table_impl.h`, and `p521/src/precompute_ecmult.c`, printing array bounds with `%lu` and `(unsigned long)`.

## Words I introduce

None.

## Technical details

### 1. Bearing on `TASK-105991`
`TASK-105991` asks whether `precomputed_ecmult.h` and the split-G table infrastructure consistently support every allowed `WINDOW_G` up to 24 without mismatched table dimensions. While `p521/src/precomputed_ecmult.h:20-24` allows `ECMULT_WINDOW_SIZE` up to 24 and computes `ECMULT_TABLE_SIZE(w)` in `long` (`1L << ((w) - 2)`), the table generator (`p521/src/ecmult_compute_table_impl.h:20-21` and `p521/src/precompute_ecmult.c:37-40,53-58,80-82`) narrows `table_size` to signed `int` and shifts signed `int` `1 << (window_g - 2)`. On 16-bit `int` hosts permitted by `src/assumptions.h:27`, every `WINDOW_G` in `17..24` breaks table sizing and produces a dimension mismatch (`p521_pre_g[0]` vs `ECMULT_TABLE_SIZE_G = 65536..4194304`) or wrapped allocation failure.

### 2. Dropped upstream `size_t` table-size protection
- **Upstream (`src/ecmult.h:49`, `src/ecmult_compute_table_impl.h:19,27`, `src/precompute_ecmult.c:23,44-45`):** Upstream defines `#define ECMULT_TABLE_SIZE(w) ((size_t)1 << ((w)-2))`, uses `size_t j` in `secp256k1_ecmult_compute_table`, allocates with `ECMULT_TABLE_SIZE(window_g)` directly, and prints with `size_t j` in `print_table`. `p521/UPSTREAM.md` lists `ecmult_compute_table_impl.h`, `precompute_ecmult.c`, and `precomputed_ecmult.h` as adapted from commit `813a75e` and does not document narrowing these sizes to `int`.
- **Ported `p521` code:**
  - `p521/src/precomputed_ecmult.h:20-24`: permits `2 <= ECMULT_WINDOW_SIZE <= 24` and defines `#define ECMULT_TABLE_SIZE(w) (1L << ((w) - 2))` (at least 32-bit `long`, giving `1L` through `4,194,304L`).
  - `p521/src/ecmult_compute_table_impl.h:20-21`: declares `int j;` and `int table_size = 1 << (window_g - 2);` using plain signed `int` literal `1`, ignoring `ECMULT_TABLE_SIZE`.
  - `p521/src/precompute_ecmult.c:37-40,53-58,80-82`: declares `int table_size = (int)ECMULT_TABLE_SIZE(WINDOW_G);`, passes `(size_t)table_size * sizeof(*pre_g)` to `malloc`, and passes `int size` to `print_table` emitting `const p521_ge_storage %s[%d]`.
  - `src/assumptions.h:23-27`: checks `CHAR_BIT == 8` and `UINT_MAX <= UINT32_MAX` with no lower bound excluding 16-bit `int` (and `src/util.h:379-391` explicitly accommodates `unsigned int` narrower than `uint32_t`).

### 3. Concrete failure traces for `ECMULT_WINDOW_SIZE` in `17..24` on LP32 16-bit `int`
On an LP32 host (16-bit `int`, 32-bit `long` and `size_t`, e.g., `m68k -mshort`), `WINDOW_G` in `17..24` requires `4.5 MB` to `604 MB` per table (`sizeof(p521_ge_storage)` is `144` bytes on 9×58 or `136` bytes on 21×25), which fits in 32-bit `size_t` so upstream works cleanly, whereas `p521` fails as follows:
- **`ECMULT_WINDOW_SIZE = 17` (`ECMULT_TABLE_SIZE(17) = 32768L`):**
  - `p521/src/precompute_ecmult.c:53` casts `32768L` to 16-bit `int`, yielding `-32768` (`0x8000` under two's complement per `src/assumptions.h:44-47`); lines 57–58 sign-extend `-32768` to `size_t` (`0xffff8000` on 32-bit `size_t`), multiplying by `144` (or `136`) to wrap near `SIZE_MAX` (`0xffb80000` / `0xffbc0000`) and exit with `"out of memory"` at lines 59–61 before reaching line 64.
  - Calling `p521_ecmult_compute_table` directly at `window_g = 17` evaluates `1 << 15` on 16-bit signed `int` at `p521/src/ecmult_compute_table_impl.h:21`, shifting `1` into the sign bit — undefined behaviour under ISO C89 6.3.7 / C99 6.5.7p4.
- **`ECMULT_WINDOW_SIZE = 18..24` (`ECMULT_TABLE_SIZE(18) = 65536L` .. `ECMULT_TABLE_SIZE(24) = 4194304L`):**
  - `p521/src/precompute_ecmult.c:53` casts `1L << (w - 2)` to 16-bit `int`, yielding `0` (all low 16 bits are zero).
  - Lines 57–58 call `malloc(0)` for both `pre_g` and `pre_g_261`. On hosts where `malloc(0)` returns a non-NULL pointer, line 64 calls `p521_ecmult_compute_two_tables(pre_g, pre_g_261, WINDOW_G, &p521_ge_const_g)`.
  - Inside `p521_ecmult_compute_table` (`p521/src/ecmult_compute_table_impl.h:21`), `1 << (window_g - 2)` shifts a 16-bit `int` by `16..22 >= 16` bits (ISO C89 6.3.7 / C99 6.5.7p3 undefined behaviour), and line 25 unconditionally executes `p521_ge_to_storage(&table[0], &ge)`, writing `144` bytes (9×58) or `136` bytes (21×25) out of bounds into the zero-byte heap allocation.
  - Lines 80 and 82 then call `print_table(fp, ..., 0)`, emitting `const p521_ge_storage p521_pre_g[0] = {\n};` and `p521_pre_g_261[0]` (invalid C89 zero-length arrays that contradict `precomputed_ecmult.h`'s `ECMULT_TABLE_SIZE_G`).

### 4. Severity and prior art
- **Severity (`low`):** Per `policy/severity.yaml`, this is `low` ("a deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect"): it affects only offline table regeneration on 16-bit `int` hosts with large `WINDOW_G` (`17..24`), leaving standard 32-bit-`int` builds and runtime consensus verification unaffected.
- **Prior art:** Distinct from `FND-113772` (OOM leak in `precompute_ecmult.c:57-62`) and `FND-115624` (`print_fe32` limb truncation in `precompute_ecmult_gen.c:32`). No existing finding in `upstream/main` `findings/` or MCP `duplicate_check` covers `int` narrowing and signed shift UB in `p521_ecmult_compute_table` / `precompute_ecmult.c`.
