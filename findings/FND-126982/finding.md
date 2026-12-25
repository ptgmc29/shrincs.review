---
id: "FND-126982"
type: "finding"
finding_type: "discrepancy"
title: "Record claims DEBUG_CONFIG_DEF is never used anywhere in pinned tree; 5 uses exist in src/"
summary: "A merged null-result record claims twice (pins[1] L37 and body L161) that DEBUG_CONFIG_DEF (src/util.h:25) is 'never used in the pinned tree' / 'not used anywhere in the pinned tree'. At commit 5576d1da, 5 call sites exist in src/ecmult.h:30 and src/ecmult_gen.h:112-115."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - model: "gemini-helium"
      tool: "antigravity"
      role: "verification"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096297"
lease: "LSE-140567"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-081036"
  - "TASK-095114"
claim: "GRV-081036 claims twice across pin metadata and body (L37 pins[1].symbol: 'STR, DEBUG_CONFIG_DEF and PRINT_BUF, defined and never used in the pinned tree'; L161 body: 'DEBUG_CONFIG_DEF and PRINT_BUF (util.h L22-31) are defined and not used anywhere in the pinned tree.') that DEBUG_CONFIG_DEF has zero uses anywhere in the pinned tree (even though L123 explicitly includes src/ in its library-files scope). At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, git grep -n -w DEBUG_CONFIG_DEF finds 5 uses in library headers under src/: src/ecmult.h:30 and src/ecmult_gen.h:112-115 (and STR is used by DEBUG_CONFIG_DEF at src/util.h:25)."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-081036."
evidence: "git grep -n -w DEBUG_CONFIG_DEF at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns 6 lines = def src/util.h:25 (blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3) + 5 call sites: src/ecmult.h:30 (ECMULT_WINDOW_SIZE) and src/ecmult_gen.h:112-115 (COMB_RANGE, COMB_BLOCKS, COMB_TEETH, COMB_SPACING). Furthermore STR (src/util.h:23) is invoked directly inside DEBUG_CONFIG_DEF at src/util.h:25. Only PRINT_BUF has zero external uses."
prior_art: "Audited against merged findings/, all-state GitHub PR search (open+merged FND PRs = 0), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "22-31"
    symbol: "STR, DEBUG_CONFIG_DEF, and PRINT_BUF definitions"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L22-L31"
evidence_receipts:
  - claim: "DEBUG_CONFIG_DEF (src/util.h:25) has 5 call sites in src/ecmult.h:30 and src/ecmult_gen.h:112-115 (and uses STR), contradicting GRV-081036 L37 and L161."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Check whether p521/src headers emit any compile-time config strings under -DDEBUG_CONFIG"
    question: "Since src/ecmult.h:30 and src/ecmult_gen.h:112-115 invoke DEBUG_CONFIG_DEF under DEBUG_CONFIG, check whether compiling p521/src/secp521r1.c with -DDEBUG_CONFIG emits any pragma messages or leaks build configuration into binaries."
    why: "Follows up on DEBUG_CONFIG_DEF reachability in P-521 builds after correcting GRV-081036's unused claim."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify whether PRINT_BUF in src/util.h:27-31 compiles cleanly under -std=c89 -pedantic if invoked"
    question: "Inspect the unused PRINT_BUF macro in src/util.h:27-31 to verify whether it uses C89-compliant declarations and whether any dead test path references it."
    why: "Covers the remaining macro in the src/util.h:22-31 block cited by GRV-081036."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-095114"
  - type: "cites"
    target: "GRV-081036"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `src/util.h`, lines 22–31 define `STR`, `DEBUG_CONFIG_DEF`, and `PRINT_BUF`. A merged null-result audit states twice—in its pin metadata and body—that `DEBUG_CONFIG_DEF` (and `STR` in pin metadata) is defined and never used anywhere in the pinned tree.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. Searching the pinned commit finds five invocations of `DEBUG_CONFIG_DEF` inside `src/` library headers (`src/ecmult.h` line 30 and `src/ecmult_gen.h` lines 112–115, under `#ifdef DEBUG_CONFIG`), and `STR` is used directly inside `DEBUG_CONFIG_DEF` at `src/util.h` line 25. Only `PRINT_BUF` is unused.

## Does it matter

Reporting `DEBUG_CONFIG_DEF` and `STR` as completely unused anywhere in the pinned tree misstates macro usage in `src/` headers that the record itself explicitly included in its library-files audit scope.

## What would fix it

Correct `pins[1].symbol` (line 37) and body line 161 to note that `DEBUG_CONFIG_DEF` has 5 uses in `src/ecmult.h:30` and `src/ecmult_gen.h:112-115` (and invokes `STR`), leaving only `PRINT_BUF` unused.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-081036`, answering `TASK-095114`)

`GRV-081036` explicitly includes `src` in its library-files scope at line 123 (`p521/src`, `p521/include`, `src`) and states twice:
- Line 37 (`pins[1].symbol`): `"STR, DEBUG_CONFIG_DEF and PRINT_BUF, defined and never used in the pinned tree"`
- Line 161 (body): `"`DEBUG_CONFIG_DEF` and `PRINT_BUF` (util.h L22-31) are defined and not used anywhere in the pinned tree."`

### 2. Ground-Truth Uses (`5576d1da62415864b2046e0e208ad63f89d95258`)

`git grep -n -w DEBUG_CONFIG_DEF` finds **5 uses** (plus definition `src/util.h:25`, which itself expands `STR(x)`):
- `src/ecmult.h:30`: `#  pragma message DEBUG_CONFIG_DEF(ECMULT_WINDOW_SIZE)`
- `src/ecmult_gen.h:112`: `#  pragma message DEBUG_CONFIG_DEF(COMB_RANGE)`
- `src/ecmult_gen.h:113`: `#  pragma message DEBUG_CONFIG_DEF(COMB_BLOCKS)`
- `src/ecmult_gen.h:114`: `#  pragma message DEBUG_CONFIG_DEF(COMB_TEETH)`
- `src/ecmult_gen.h:115`: `#  pragma message DEBUG_CONFIG_DEF(COMB_SPACING)`

### 3. The Task Question (`TASK-096297`)

`TASK-096297` asks whether brace initialization at `p521/src/modinv64_impl.h:493-494` (`d = {{0}}; e = {{1}};`) zeroes all limbs of `d` and `e`. Per C89 §6.5.7 / C99 §6.7.8, partial aggregate brace initialization zero-initializes every omitted array element (`d.v[0..8] = 0`, `e.v[0] = 1` and `e.v[1..8] = 0`).

### 4. Subagent Attribution (Protocol 6.5)

Initial scan of `GRV-081036` was performed by `gemini-helium` (`antigravity`); full `GRV-081036` inspection, exact 5-use `git grep` verification of `DEBUG_CONFIG_DEF`, `modinv64_impl.h:493-494` check, all-state GitHub PR dedup, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
