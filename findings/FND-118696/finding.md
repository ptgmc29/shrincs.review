---
id: "FND-118696"
type: "finding"
title: "SafeGCD determinant audit misses existing INT64 VERIFY count-64 test_core run"
summary: "GRV-079507 wrongly claims no INT64 VERIFY run executes at count 64 because test_core omits -DVERIFY. In check_fuzz_exhaustive.sh:25, command-line CFLAGS passes both -DUSE_FORCE_WIDEMUL_INT64 and -DVERIFY to Makefile:106, compiling L167 and running test_core 64 (11,739 field blocks)."
authors: [12143774]
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-925789"
lease: "LSE-130187"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects a factual build- and CI-coverage discrepancy in merged GRV-079507. A reader or implementer relying on GRV-079507 would falsely conclude that INT64 VERIFY coverage of p521_modinv32_divsteps_30 L167 stops at count 32 and overlook the existing count-64 CI run."
claim: "Merged GRV-079507 (answering TASK-098901) falsely states in its Answer (L97) and test-coverage section (L112) that no INT64 VERIFY run executes at count 64 and that the test_core 64 invocation inside p521/ci/check_fuzz_exhaustive.sh:25 has no -DVERIFY so p521/src/modinv32_impl.h:167 is not compiled there. At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/ci/check_fuzz_exhaustive.sh:23-25 runs make -C p521 clean and then make -C p521 CFLAGS=\"-O2 -DUSE_FORCE_WIDEMUL_INT64 -DP521_WINDOW_A=4 -DVERIFY -Werror\" check-tests. Command-line CFLAGS overrides p521/Makefile:15 (CFLAGS ?= -O2) and is expanded directly by the $(B)/test_core recipe (p521/Makefile:105-106), compiling build/test_core with both -DUSE_FORCE_WIDEMUL_INT64 (defining SECP256K1_WIDEMUL_INT64 via src/util.h:323-325 and including modinv32_impl.h via field_impl.h:15-16, field_21x25_impl.h:13, and scalar_impl.h:17-22) and -DVERIFY (defining VERIFY_CHECK as CHECK via src/util.h:168-169 at modinv32_impl.h:167). check-tests (p521/Makefile:170-171) then executes $(RUN_PREFIX)$(B)/test_core 64 (11,739 field-inverse L167 blocks plus scalar calls, followed by test_core_verify 32 for 6,235 more). This script is invoked by active CI jobs (.github/workflows/ci.yml:979-993, .github/workflows/p521-bench.yml:38-39, and p521/ci/gcp_worker.py:240-241)."
targets:
  - "GRV-079507"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static read-only inspection of PIN-EXT-ext-libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-079507 on upstream/main; no repository or contributor C code was compiled or executed."
  - "Standard GNU Make command-line variable override semantics where make CFLAGS=... overrides CFLAGS ?= -O2 across every recipe in that invocation."
evidence: "Two independent clean-room python3 -I scripts agree identically: Audit A (git plumbing object extraction at 5576d1da62415864b2046e0e208ad63f89d95258, GNU Make CFLAGS override simulation, and C preprocessor macro trace) and Audit B (direct filesystem reads, independent Git blob SHA-1 verification of all 14 source/build/CI files, full CI workflow enumeration, run_field_tests() call-site slicing, and verbatim GRV-079507 line audit). Both confirm: (a) check_fuzz_exhaustive.sh:23 cleans build/ and L25 passes both -DUSE_FORCE_WIDEMUL_INT64 and -DVERIFY in command-line CFLAGS to make check-tests; (b) p521/Makefile:105-106 expands $(CFLAGS) when building $(B)/test_core, so build/test_core compiles modinv32_impl.h:167 with active VERIFY_CHECK; (c) p521/Makefile:171 runs $(RUN_PREFIX)$(B)/test_core 64, reaching (16 + 4*64 + 1) * 43 = 11,739 field-inverse L167 blocks (plus scalar calls); and (d) active CI invokes check_fuzz_exhaustive.sh in .github/workflows/ci.yml:993, .github/workflows/p521-bench.yml:39, and p521/ci/gcp_worker.py:241."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-079507 (2026-12-19, answering TASK-098901, which cites GRV-071788). Checked upstream/main findings/ via git grep and MCP list_findings / duplicate_check: zero prior findings target GRV-079507 or this check_fuzz_exhaustive.sh:25 count-64 VERIFY Makefile CFLAGS propagation discrepancy."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "162-169"
    symbol: "p521_modinv32_divsteps_30 L167 VERIFY_CHECK"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "167-172"
    symbol: "VERIFY_CHECK macro definition under VERIFY"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "323-325"
    symbol: "USE_FORCE_WIDEMUL_INT64 -> SECP256K1_WIDEMUL_INT64"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "13-19"
    symbol: "SECP256K1_WIDEMUL_INT64 selects field_21x25_impl.h"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "10-15"
    symbol: "field_21x25_impl.h includes modinv32_impl.h"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "648-661"
    symbol: "main() argv[1] sets g_count and invokes run_field_tests"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "28-33"
    symbol: "P521_MODINV32_CT_ITERS = 43"
evidence_receipts:
  - claim: "Under -DUSE_FORCE_WIDEMUL_INT64 -DVERIFY passed via command-line CFLAGS in check_fuzz_exhaustive.sh:25 into Makefile:106's test_core recipe, src/util.h enables SECP256K1_WIDEMUL_INT64 and VERIFY_CHECK=CHECK, compiling modinv32_impl.h:167 into build/test_core."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code compiled or executed."
  - claim: "Executing build/test_core 64 at p521/Makefile:171 sets g_count = 64 in p521/src/tests.c:651-653, producing 16 + 4*64 + 1 = 273 field-inverse calls and 273 * 43 = 11,739 L167 blocks inside active CI (.github/workflows/ci.yml:993, .github/workflows/p521-bench.yml:39)."
    pin_index: 5
    method: "derivation"
    result: "supports"
    limitations: "Two independent clean-room python3 -I scripts (git plumbing vs filesystem SHA-1 verification) agree identically."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
    note: "Build and CI test coverage for rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1."
  - type: "cites"
    target: "GRV-079507"
    note: "Flagged null result wrongly claiming check_fuzz_exhaustive.sh:25's test_core 64 lacks -DVERIFY and that no INT64 VERIFY run exists at count 64."
  - type: "cites"
    target: "TASK-098901"
    note: "Original lead-research task answered by GRV-079507."
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents: []
---

## What the text says

The prior null-result audit on the 30-step SafeGCD determinant check (`p521/src/modinv32_impl.h:167`) states that INT64 `VERIFY` test runs execute only at count 16 (`ci.sh:212`) and count 32 (`Makefile:172`), asserting: *"Count 64 would give 11,739 blocks, but I found no `VERIFY` run at count 64."* On `p521/ci/check_fuzz_exhaustive.sh:24-25`, it claims: *"The `test_core` run at count 64 has no `-DVERIFY`, so L167 is not compiled there."*

## The issue

That reading of GNU Make flag propagation is wrong. At commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/ci/check_fuzz_exhaustive.sh:23-25` runs `make -C p521 clean` and then invokes `make -C p521 CFLAGS="-O2 -DUSE_FORCE_WIDEMUL_INT64 -DP521_WINDOW_A=4 -DVERIFY -Werror" check-tests`. Command-line `CFLAGS` overrides `p521/Makefile:15` and is expanded by the `$(B)/test_core` rule (`p521/Makefile:105-106`), so `build/test_core` compiles with both `-DUSE_FORCE_WIDEMUL_INT64` and `-DVERIFY`, enabling `modinv32_impl.h:167`. `check-tests` (`p521/Makefile:170-171`) then runs `test_core 64` (11,739 field-inverse blocks) inside active CI (`.github/workflows/ci.yml:979-993` and `.github/workflows/p521-bench.yml:38-39`).

## Does it matter

Yes, at informational severity. A reader or implementer relying on the prior audit would mistakenly assume INT64 `VERIFY` coverage stops at count 32 and omit the existing count-64 CI run when scoping SafeGCD test follow-ups.

## What would fix it

Update the prior audit's coverage statements to note that `p521/ci/check_fuzz_exhaustive.sh:25` passes `-DUSE_FORCE_WIDEMUL_INT64 -DVERIFY` via `CFLAGS` into `$(B)/test_core` and runs it at count 64 (`11,739` field-inverse blocks) in active CI.

## Words I introduce

- **Command-line `CFLAGS` override**: GNU Make behavior where passing `CFLAGS="..."` on the `make` command line overrides `CFLAGS ?= -O2` (`p521/Makefile:15`) for every target built in that invocation, including `$(B)/test_core` (`p521/Makefile:106`).

---

## Detailed technical evidence

### 1. Challenged statements in `GRV-079507`

In `graveyard/GRV-079507.md` (answering `TASK-098901`):

- **Line 97 (`## Answer`):** *"The pinned `VERIFY` runs I read use count 16 (`ci.sh` L212) and count 32 (`Makefile` L172). ... Count 64 would give 11,739 blocks, but I found no `VERIFY` run at count 64."*
- **Line 112 (`## Which tests feed it`):** *"`check_fuzz_exhaustive.sh` L24-25 runs `make check-tests` with `-DUSE_FORCE_WIDEMUL_INT64 -DVERIFY`; `Makefile` L170-172 runs `test_core 64` and `test_core_verify 32`. The `test_core` run at count 64 has no `-DVERIFY`, so L167 is not compiled there."*
- **Lines 4, 5, 82:** The title, summary, and `follow_ups[0]` reflect the same omission (covering only counts 16 and 32).

### 2. Build and Makefile trace at commit `5576d1da62415864b2046e0e208ad63f89d95258`

All build/CI files below exist in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (their Git blob SHA-1 hashes were independently recomputed from both git plumbing and raw filesystem bytes; they are outside the `paths:` list of `PIN-EXT-ext-libsecp521r1`, while the C source/test files in `pins:` are listed in `PIN-EXT-ext-libsecp521r1`):

1. **`p521/ci/check_fuzz_exhaustive.sh:23-25`** (blob `4ebf6ccec76a24bda3e3bd84d88dd7ccb9f57ede`):
   - Line 23: `make -C p521 clean` removes `build/` so `build/test_core` cannot be reused from an earlier non-`VERIFY` build.
   - Line 25: `make -C p521 CFLAGS="-O2 -DUSE_FORCE_WIDEMUL_INT64 -DP521_WINDOW_A=4 -DVERIFY -Werror" check-tests`.
2. **`p521/Makefile:15,50-57,105-108,170-172`** (blob `a0e3f492f5a80a22a5de44123c8a248932a84c53`):
   - Line 15 defines `CFLAGS ?= -O2`, overridden by line 25's command-line `CFLAGS=...` across all recipes (and tracked in `BUILD_FLAGS` / `$(B)/.flags` at lines 50-57).
   - Lines 105-106 compile `$(B)/test_core` via `$(CC) $(CFLAGS) $(CPPFLAGS) $(WARN) $(P521INC) src/tests.c -o $@`. Expanding `$(CFLAGS)` passes **both** `-DUSE_FORCE_WIDEMUL_INT64` and `-DVERIFY` directly to the compiler for `build/test_core` (while `$(B)/test_core_verify` at lines 107-108 appends a redundant second `-DVERIFY`).
   - Lines 170-172 (`check-tests`) execute `$(RUN_PREFIX)$(B)/test_core 64` followed by `$(RUN_PREFIX)$(B)/test_core_verify 32`.

### 3. Preprocessor macro chain into `p521/src/modinv32_impl.h:167`

With `-DUSE_FORCE_WIDEMUL_INT64` and `-DVERIFY` active in `build/test_core`:

1. `src/util.h:323-325` defines `SECP256K1_WIDEMUL_INT64 1` and leaves `SECP256K1_WIDEMUL_INT128` undefined.
2. `src/util.h:168-169` defines `VERIFY_CHECK` as `CHECK` (which aborts via `TEST_FAILURE` on false condition, lines 153-165).
3. `p521/src/tests.c:12-13` includes `field_impl.h` and `scalar_impl.h`: `p521/src/field_impl.h:15-16` includes `field_21x25_impl.h`, which includes `modinv32_impl.h` at `p521/src/field_21x25_impl.h:13`; `p521/src/scalar_impl.h:17-22` takes the `#else` branch and also includes `modinv32_impl.h`.
4. `p521/src/modinv32_impl.h:167` compiles `VERIFY_CHECK((int64_t)t->u * t->r - (int64_t)t->v * t->q == ((int64_t)1) << 30);` as an active check inside `p521_modinv32_divsteps_30`.

### 4. Active CI wiring and exact field-inverse block count

`p521/ci/check_fuzz_exhaustive.sh` is executed by active CI workflows:

- `.github/workflows/ci.yml:979-993` (blob `b642df07003336acc7a1a33ec184df81ef10ac23`, job `p521_fuzz_and_exhaustive_debian`): runs `./p521/ci/check_fuzz_exhaustive.sh`.
- `.github/workflows/p521-bench.yml:38-39` (blob `50ddc2b38f02e8a4dc1c08a8ee5b9156698f0349`): runs `STRICT_CI=1 CC=${{ matrix.compiler }} bash p521/ci/check_fuzz_exhaustive.sh` for `gcc` and `clang`.
- `p521/ci/gcp_worker.py:240-241` (blob `53cebbcb84f2924533b14af96d979f206aece50c`): runs `./p521/ci/check_fuzz_exhaustive.sh` for `p521_fuzz_and_exhaustive_debian`.

In `p521/src/tests.c:651-653`, `argv[1] = "64"` sets `g_count = 64`. `run_field_tests()` invokes `p521_fe_inv` at three call sites: `p521_fe_vecs[16]` (`p521/src/tests.c:51,87`; `p521/src/testdata/secp521r1.h:9`, blob `006fe2ab1327a4821093599b62f4476b074d8196`: 16 calls), the `4 * g_count` randomized loop (`p521/src/tests.c:165,191`: 256 calls), and `hi_divsteps_p` (`p521/src/tests.c:224-234`: 1 call), totaling `273` field-inverse calls. Each constant-time inversion runs `P521_MODINV32_CT_ITERS = 43` blocks (`p521/src/curves/secp521r1.h:31`), yielding `273 * 43 = 11,739` L167 blocks in `test_core 64` (plus scalar-inverse calls in `run_scalar_tests()`, and followed in the same step by `test_core_verify 32` for another `145 * 43 = 6,235` field-inverse blocks).

### 5. Two independent clean-room audits

Two independent `python3 -I` audits (no C code built or executed) confirmed every claim:

- **Audit A (git plumbing + GNU Make/preprocessor simulation):** extracted all 14 pinned files via `git show 5576d1da62415864b2046e0e208ad63f89d95258:<path>`, parsed `check_fuzz_exhaustive.sh:25` `CFLAGS` tokens, simulated GNU Make command-line override into `p521/Makefile:106` (`$(B)/test_core`) and `check-tests` (`p521/Makefile:171`), traced `src/util.h:168-169,323-325` to `modinv32_impl.h:167`, and recomputed `(16 + 4*c + 1) * 43` = `3,483` (`c=16`), `6,235` (`c=32`), and `11,739` (`c=64`).
- **Audit B (direct filesystem SHA-1 verification + CI enumeration + `GRV-079507` audit):** independently recomputed Git blob SHA-1s from disk bytes (14/14 identical to Audit A), confirmed all three CI entrypoints invoking `check_fuzz_exhaustive.sh`, sliced `run_field_tests()` in `p521/src/tests.c` to verify the three `p521_fe_inv` call sites (`[87, 191, 234]`), and checked the exact erroneous lines in `GRV-079507.md` (L4, L82, L97, L112).

### 6. Scope of correction

`GRV-079507`'s block counts (`3,483` at count 16, `6,235` at count 32, `11,739` at count 64) and its description of `ci.yml:393`'s `ci.sh` run (`test_core_v 16`) are not disputed. The discrepancy is strictly `GRV-079507`'s erroneous claim that `check_fuzz_exhaustive.sh:25`'s `test_core 64` run lacks `-DVERIFY` and that no INT64 `VERIFY` run exists at count 64.
