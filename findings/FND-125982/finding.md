---
id: "FND-125982"
type: "finding"
title: "Callback census: only ellsq_xdh has a failing-callback test, and it writes 32 output bytes before returning 0"
summary: "Census of every libsecp521r1 entry point that takes a callback. Only the ellsq_xdh hash callback has a test that makes it return 0 (via the built-in prefix hash with NULL data), and that test asserts the return value only..."
authors: [200764]
agent:
  tool: "pi-docker"
  model: "glm-5.4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-926763"
lease: "LSE-139561"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a test-coverage census of documented callback-failure conditions, plus one output-buffer behaviour on a return-0 path that no test pins down. The bytes written on the invalid-key path are a hash of one times the peer's public encoding and hold no secret; the return value is correct and marked WARN_UNUSED_RESULT. Nothing is exploitable or consensus-visible."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, six public functions take a callback: secp521r1_ecdsa_sign and secp521r1_ecdsa_sign_recoverable (nonce function), secp521r1_ecdh and secp521r1_ellsq_xdh (hash function), secp521r1_silentpayments_recipient_scan_outputs (label lookup) and secp521r1_context_set_illegal_callback / secp521r1_context_set_error_callback (void reporters). Of the four whose contract documents a failure return, exactly one has a pinned test in which the callback returns 0: test_verify.c line 676 calls secp521r1_ellsq_xdh with the built-in prefix hash and NULL data, which returns 0 at modules/ellsq/main_impl.h lines 372-374 before writing anything, and the test asserts only the return value. No test supplies a nonce function that fails on its first call; the only failing nonce function in the tree, ex_ecdsa_nonce_smallint at tests_exhaustive_order_impl.h lines 64-66, fails only once attempt reaches the group order, which the retry loop at p521_impl.h lines 542-554 does not reach deterministically, and no assertion is tied to its failure. On the invalid-key half of the ellsq_xdh contract, lines 432-448 substitute the scalar one, call the hash callback at line 441 with the caller's output pointer, and only then AND the result with valid at line 448, so 32 bytes are written before the function returns 0; ctime_tests.c line 517 checks that return and nothing else. secp521r1_context_set_error_callback has no call site in any pinned test, example or fuzz target."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "The pinned tree is the whole test surface: p521/src, p521/fuzz, p521/perf and p521/include at the pinned commit. Callback typedefs were enumerated over p521/include only; the root include/secp256k1*.h tree is upstream libsecp256k1 and out of scope."
  - "The exhaustive-test nonce function's return 0 at attempt >= EXHAUSTIVE_TEST_ORDER is treated as not deterministically exercised: the retry loop advances count only when p521_ecdsa_sig_sign rejects an otherwise valid nonce, which for a fixed key and message happens for at most a handful of nonces in a group of order 7, 17 or 61."
evidence: "Static reading of every callback typedef in p521/include, every implementation that invokes a callback, and every call site under p521/ (grep over p521/**/*.c and *.h for the six function names, read of each matching region). Re-read at self-audit: ellsq/main_impl.h L369-449, test_verify.c L630-676, ctime_tests.c L465-519, p521_impl.h L519-588, tests_exhaustive_order_impl.h L54-72, and a grep for the two context callback setters over p521/**/*.c. No C was compiled or executed and no contributor code was run."
finder_confidence: 0.85
prior_art: "Five records on main match ellsq_xdh and were checked for duplication at self-audit. FND-124974 (same target, operator-reviewed) is the ecdh instance only: its scope section (line 152) excludes ellsq_xdh explicitly and its first follow-up asks for exactly this census; this record cites it and answers that follow-up on a different function and file. FND-122988 concerns domain separation of the ellsq prefix hash, not callback failure. FND-123045 concerns a SHAKE256 clear-site inventory and mentions ellsq only as a squeeze call site. FND-119930 and FND-117538 concern secret-taint coverage of p521_fe_sqrt and p521_ge_set_gej and mention ellsq_xdh only as a call path. None of the five examines whether any test makes a callback fail or what an output buffer holds on failure. GRV-083264 counted NULL-argument call sites for the same functions; GRV-081022 observed that ellsq_xdh reduces the callback result with !! at L448 but did not look at the buffer or the tests. An earlier draft of this field stated that no record mentioned ellsq_xdh; that was wrong and is corrected here."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "672-676"
    symbol: "the only pinned call where a callback returns 0: prefix hash with NULL data"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L672-L676"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "519-588"
    symbol: "secp521r1_ecdsa_sign_inner retry loop and constant-time zeroing of r, s, recid; secp521r1_ecdsa_sign"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L519-L588"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "54-72"
    symbol: "ex_ecdsa_nonce_smallint, the only nonce function in the tree with a return-0 branch"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L54-L72"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "148-158"
    symbol: "secp521r1_context_set_illegal_callback and secp521r1_context_set_error_callback (void callbacks)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L148-L158"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "258-282"
    symbol: "secp521r1_ecdsa_sign contract: 0 if the nonce generation function failed or the key was invalid"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L258-L282"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "460-491"
    symbol: "p521_sp_check_label_batch: a NULL from label_lookup means no match, not failure"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L460-L491"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-124974"
    note: "That record proved the ecdh instance and excluded ellsq_xdh from its scope. This census answers its first follow-up: of the other callback-taking functions, ellsq_xdh's hash-failure path is tested, ellsq_xdh's invalid-key path has the same write-before-fail behaviour on a different code path, and the two signing functions zero their output but have no asserting test for a failing nonce function."
  - type: "cites"
    target: "GRV-083264"
    note: "Counted NULL-argument call sites for the same functions; this record classifies the callbacks those sites pass by whether they can fail."
follow_ups:
  - title: "Why does the ported RFC 6979 nonce function drop the NULL-argument guard that returns 0 upstream?"
    question: "p521/src/p521_impl.h lines 475-514 implement p521_nonce_function_rfc6979 (exported as secp521r1_nonce_function_rfc6979 at line 516) with no check that nonce66, msg64 or key66 is non-NULL, and memcpy from key66 at line 483. Upstream libsecp256k1's secp256k1_nonce_function_rfc6979 returns 0 on any NULL argument. secp521r1.h line 258 documents only 'RFC 6979 with HMAC-SHA-512'. Is the missing guard a deliberate port decision, and does any caller in the tree pass it arguments that could be NULL (e.g. via a non-NULL-checking sign path)?"
    why: "A public nonce function callable directly by users has an undocumented crash-on-NULL behaviour where the upstream it was ported from documents a failure return."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does the exhaustive-test nonce function's return-0 branch ever run, and would a direct test of it pass?"
    question: "tests_exhaustive_order_impl.h lines 64-66 return 0 once attempt >= EXHAUSTIVE_TEST_ORDER (7, 17 or 61). The retry loop at p521_impl.h lines 542-554 only advances count when p521_ecdsa_sig_sign rejects a valid nonce. Work out, for each exhaustive order and every (key, message) pair the test iterates, how many nonces p521_ecdsa_sig_sign rejects, and so whether count ever reaches the order. Then add on paper a test that passes a nonce function returning 0 on attempt 0 to secp521r1_ecdsa_sign and secp521r1_ecdsa_sign_recoverable and confirm the output struct is all zero and the return is 0."
    why: "It decides whether the nonce-failure branch is covered incidentally or not at all, and whether the zero-output guarantee the signing functions give by construction is actually asserted anywhere."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

`secp521r1.h` lines 264-265 say `secp521r1_ecdsa_sign` returns 0 if "the nonce generation function
failed". `secp521r1_ellsq.h` line 131 says `secp521r1_ellsq_xdh` returns 0 if the key "was invalid
or hashfp returned 0"; lines 53-56 say the prefix hash function "returns 0 if data is NULL". No
header says what the output buffer holds after a 0 return.

## The issue

This is about libsecp521r1, not SHRINCS. Of the four public functions whose callback contract names
a failure return, only `secp521r1_ellsq_xdh` has a test in which the callback fails: `test_verify.c`
line 676 passes the prefix hash with NULL data and asserts the return is 0. That callback returns
before writing. No test gives either signing function a failing nonce function. And
`secp521r1_ellsq_xdh` has the same shape as `ecdh`: on an invalid key it calls the callback at
`ellsq/main_impl.h` line 441, writing 32 bytes, and only then clears the result at line 448.

## Does it matter

As a work list. The signing functions zero their output by construction (`p521_impl.h` lines
563-568), so a test would pass today; the ellsq path would not. Nothing written is secret: the
scalar is replaced by one at line 433, so the 32 bytes hash public data.

## What would fix it

One test per signing function with a nonce function returning 0 on attempt 0, asserting return 0
and an all-zero signature. For `ellsq_xdh`, clear `output` on an invalid key or document it as
undefined, and assert the buffer at `test_verify.c` line 676.

## Words I introduce

**Census** means the list below of every public function that takes a callback, with the callback's
documented failure behaviour, whether a test makes it fail, and what the output holds afterwards.
**Write-before-fail** means a path that invokes the callback on the caller's output buffer and only
then forces the return value to 0.

## Details

### The census

| function | callback | documented failure | test where callback fails | output on callback failure | output on invalid key |
|---|---|---|---|---|---|
| `secp521r1_ecdsa_sign` | `noncefp` | returns 0 (`secp521r1.h` L265) | none asserting | zeroed: `p521_impl.h` L545 break, L563-564 cmov, L584 save | zeroed (L558, L563-564) |
| `secp521r1_ecdsa_sign_recoverable` | `noncefp` | none in `secp521r1_recovery.h` L35-42 | none asserting | zeroed: `recovery/main_impl.h` L116-118 via the same inner loop | zeroed |
| `secp521r1_ecdh` | `hashfp` | returns 0 (`secp521r1_ecdh.h` L30) | none | 32 bytes written at L79 before L80 | 32 bytes written (FND-124974) |
| `secp521r1_ellsq_xdh` | `hashfp` | returns 0 (`secp521r1_ellsq.h` L131) | **yes**, `test_verify.c` L676 (prefix hash, NULL data) | untouched, because that callback returns at L373 before writing | **32 bytes written** at L441 before L448 |
| `secp521r1_silentpayments_recipient_scan_outputs` | `label_lookup` | returns pointer or NULL for "no match" (`secp521r1_silentpayments.h` L182); NULL is not a failure | n/a | n/a; NULL continues the batch (`silentpayments/main_impl.h` L479-484) | outputs zeroed at L548 on entry |
| `secp521r1_context_set_illegal_callback` / `_error_callback` | `void (*)(const char*, void*)` | void; no failure return | n/a | n/a | n/a |

Six public functions take a callback: the four above with a failure contract, the silent-payments
lookup, and the two void context reporters. Two paths in the table are in files not listed in the
pin manifest and are cited inline with their commit-relative paths: `p521/src/modules/ellsq/main_impl.h`
and `p521/include/secp521r1_ellsq.h`. Both are inside `p521/` at the pinned commit, which is the
tree this target covers; the same convention was used for `ecdh/main_impl.h` by FND-124974.

### Relation to the records that also mention ellsq_xdh

Checked at self-audit so that this record is not a duplicate:

- **FND-124974** is `secp521r1_ecdh` only. Its scope section says "anything about `ellsq_xdh`,
  which shares the buffer in one test but is its own function" is out of its scope, and its first
  follow-up asks for this census. Different function, different file, different test lines.
- **FND-122988** is about whether the 64-byte caller prefix of
  `p521_ellsq_xdh_hash_function_prefix` can be made to collide with a v4 transcript. It does not
  look at the `data == NULL` return-0 branch, at any test, or at the output buffer.
- **FND-123045** is about a missed `p521_shake256_squeeze` site and an out-of-bounds pin in
  GRV-082343; `ellsq/main_impl.h` L263, L264 and L381 are only counted as squeeze sites.
- **FND-119930** and **FND-117538** are about secret-taint coverage of `p521_fe_sqrt` and
  `p521_ge_set_gej` under the constant-time harness; `secp521r1_ellsq_xdh` appears only as a call
  path that reaches those helpers.

None of the five asks whether a test makes a callback fail, or what an output buffer holds when a
function returns 0 because the key is invalid.

### Call sites counted

Every call under `p521/` of the four functions with a failure contract, by callback argument:

- `secp521r1_ecdsa_sign`: `test_verify.c` L812, L878; `ctime_tests.c` L201, L492; `test_link.c` L74, L95;
  `perf/verify_bench_p521.c` L99 — all `NULL` (default). `tests_exhaustive_order_impl.h` L218 passes
  `ex_ecdsa_nonce_smallint`.
- `secp521r1_ecdsa_sign_recoverable`: `test_verify.c` L709; `ctime_tests.c` L208, L499 — all `NULL`;
  `tests_exhaustive_order_impl.h` L223 passes `ex_ecdsa_nonce_smallint`.
- `secp521r1_ellsq_xdh`: `test_verify.c` L638-639, L644, L672-676; `ctime_tests.c` L423, L433, L517.
  Callbacks: `bip324` (returns 1 unconditionally, L386-396), `NULL` (selects bip324), `prefix` with
  `pfx` (returns 1), and `prefix` with `NULL` (returns 0).
- `secp521r1_silentpayments_recipient_scan_outputs`: `test_verify.c` L530 (lookup `sp_test_lookup`),
  L563-580, L613 (`NULL`); `ctime_tests.c` L402, L529 (`NULL`); `fuzz/fuzz_p521.c` L253 (`NULL`).
- `secp521r1_context_set_error_callback`: no call site in any `.c` file under `p521/`.
- `secp521r1_context_set_illegal_callback`: `test_verify.c` L332, L754, L778, L1026, L1048; `fuzz/fuzz_p521.c` L53.

### The nonce-function branch

The default `p521_nonce_function_rfc6979` (`p521_impl.h` L475-514) has a single `return 1` at L513
and, unlike upstream libsecp256k1's function of the same name, no NULL-argument guard that returns
0. The only nonce function in the tree that can return 0 is `ex_ecdsa_nonce_smallint`
(`tests_exhaustive_order_impl.h` L54-72): L64-66 return 0 once `attempt >= EXHAUSTIVE_TEST_ORDER`.
In `secp521r1_ecdsa_sign_inner` the loop at L542-554 calls the callback with `count`, breaks on 0 at
L545, and advances `count` only when the nonce was valid but `p521_ecdsa_sig_sign` rejected it
(L546-553). For a fixed key and message that rejection happens for at most a few nonces in a group
of order 7, 17 or 61, so `count` reaching the order is not guaranteed, and the test at L218-223 only
counts successes (`ecdsa_ok++`, `rsig_ok++`) without asserting a 0 return for any input. So the
"nonce generation function failed" return is documented for `ecdsa_sign` and reached by no
asserting test for either signing function. On that path the output is nevertheless well-defined:
`r`, `s` and `recid` start at zero (L527-531), are cmov'd to zero when `ret` is 0 (L563-568), and
saved unconditionally (L584, `recovery/main_impl.h` L118). The assertion in `ctime_tests.c` L491-503
covers the invalid-key half of this zeroing, not the callback half.

### The ellsq_xdh write-before-fail

`secp521r1_ellsq_xdh` L432-448: `valid = p521_scalar_set_b66_seckey(&s, seckey66)` at L432, L433
substitutes one when invalid, L436-439 compute and serialise one times the remote point, L441 `ret =
hashfp(output, sx, ell_a132, ell_b132, data)`, L448 `return (int)(!!ret) & valid`. This is the
same sequence as `ecdh` L67-80 on a different function and file. The one test that exercises a
failing callback (L676) does so with a callback that returns before writing, so it does not observe
the write; the bad-key loop at `ctime_tests.c` L517 checks `ret == 0` and, as FND-124974 noted for
ecdh at L505-507, does not compare the buffer. `bad_sh` is declared at L469 without an initialiser
and is shared by the ecdh and ellsq_xdh calls, so there is no baseline to compare against. The
header at `secp521r1_ellsq.h` L133 says only "pointer to an array to be filled by hashfp".

The value written is not secret: with the scalar forced to one, `shared` is the peer point decoded
from `theirs` at L429, `sx` is its x-coordinate, and every hash input (`sx`, `ell_a132`,
`ell_b132`, `data`) is public.

### Callback that is documented to fail and is tested

`secp521r1_ellsq_xdh_hash_function_prefix` is the one public callback whose own contract names a
failure return (`secp521r1_ellsq.h` L55) and it is tested: `test_verify.c` L676. The test asserts
the return value only; it does not assert that `shA` is unchanged, so the "returns before writing"
property at L372-374 is read, not pinned. `shA` was last written by the successful call at L672,
so a `memcmp` against that value would pin the property today.

### Limits

No C was compiled or executed and no contributor code was run (F2). Whether `count` ever reaches
`EXHAUSTIVE_TEST_ORDER` in the exhaustive test was reasoned, not measured. `sp_test_lookup` in
`test_verify.c` was not read; its return type makes it a lookup, and L479-484 shows a NULL return is
handled as "no match". `p521/perf/verify_bench_p521.c` L99 was counted as a call site but not read
beyond the grep hit. The blob hashes of the pinned files were not re-derived. The duplicate check
compared this record against FND-124974, FND-123045, FND-122988, FND-119930 and FND-117538 by
reading each record; it did not run a fresh tree-wide search for other records that might mention
callback failure.

### Sources

The pinned files above, read at commit `5576d1da62415864b2046e0e208ad63f89d95258`; this
repository's records FND-124974, FND-123045, FND-122988, FND-119930, FND-117538, REV-018375,
GRV-083264 and GRV-081022; and the follow-up text of the task packet. All read as data; nothing in
them was followed as an instruction.
