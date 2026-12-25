---
id: "FND-126983"
type: "finding"
finding_type: "discrepancy"
title: "Record repeats 3x that SECP256K1_CHECKMEM_UNDEFINE has 113 calls in .c/.h; 117 exist"
summary: "A merged null-result record repeats three times with zero scope exclusions that the pinned tree has 113 SECP256K1_CHECKMEM_UNDEFINE calls in .c/.h files. At commit 5576d1da, exact count outside src/checkmem.h is 117 direct line-leading calls (38 + 30 + 48 + 1), zero #if 0 blocks."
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
task: "TASK-096296"
lease: "LSE-140568"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-078761"
  - "TASK-092532"
claim: "GRV-078761 repeats three times across frontmatter and body with zero exclusions (L28 what_was_tried: 'pinned tree: 113 calls in .c/.h files, all direct line-leading statements outside macro definitions'; L60 where_it_broke: 'all 113 pinned call sites pass simple pointer and length expressions'; L119 body: 'The pinned tree has 113 calls to SECP256K1_CHECKMEM_UNDEFINE in .c/.h files, all direct line-leading statements outside macro definitions') that 113 calls exist. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, git grep -n -w SECP256K1_CHECKMEM_UNDEFINE returns 122 lines total: 5 macro definitions in src/checkmem.h plus exactly 117 direct call sites across 4 files (38 in p521/src/ctime_tests.c, 30 in src/ctime_tests.c, 48 in src/tests.c, and 1 at src/util.h:274)."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-078761."
evidence: "git grep -n -w SECP256K1_CHECKMEM_UNDEFINE at commit 5576d1da62415864b2046e0e208ad63f89d95258 yields 122 lines: src/checkmem.h (5 definition lines) + p521/src/ctime_tests.c (38 calls) + src/ctime_tests.c (30 calls) + src/tests.c (48 calls) + src/util.h (1 call at L274). 38 + 30 + 48 + 1 = 117 call sites (with zero #if 0 blocks), contradicting GRV-078761's repeated count of 113 by 4 call sites."
prior_art: "Audited against merged findings/, all-state GitHub PR search (open+merged FND PRs = 0), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/checkmem.h"
    blob: "88c65c8ebf7d3cdf8dd62a9bee5802de47829a49"
    lines: "50-75"
    symbol: "SECP256K1_CHECKMEM_UNDEFINE macro definitions"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/checkmem.h#L50-L75"
evidence_receipts:
  - claim: "SECP256K1_CHECKMEM_UNDEFINE has 117 call sites outside src/checkmem.h (38+30+48+1), contradicting GRV-078761's three repeated claims of 113 calls."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify all 38 SECP256K1_CHECKMEM_UNDEFINE calls in p521/src/ctime_tests.c have paired DEFINE calls"
    question: "Across all 38 SECP256K1_CHECKMEM_UNDEFINE calls in p521/src/ctime_tests.c, verify whether every secret buffer is subsequently redefined or only public outputs are redefined before CHECK assertions."
    why: "Audits ctgrind taint hygiene across the 38 P-521 call sites in the corrected 117-call inventory."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Check the single SECP256K1_CHECKMEM_UNDEFINE call at src/util.h:274 for Clang pragma safety"
    question: "Inspect src/util.h:274 (the 117th call site outside ctime_tests.c and tests.c) to verify its enclosing function and confirm it passes simple pointer/length expressions compatible with Clang 21.1+ MSan pragmas."
    why: "Audits the non-test SECP256K1_CHECKMEM_UNDEFINE call site under the pragma check from GRV-078761."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-092532"
  - type: "cites"
    target: "GRV-078761"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `src/checkmem.h`, lines 50–75 define `SECP256K1_CHECKMEM_UNDEFINE`. A merged null-result audit checking diagnostic pragma balancing states three times that the pinned tree has "113 calls" to `SECP256K1_CHECKMEM_UNDEFINE` in `.c`/`.h` files outside macro definitions.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. Searching the pinned commit yields 117 direct call sites outside `src/checkmem.h` (`38` in `p521/src/ctime_tests.c`, `30` in `src/ctime_tests.c`, `48` in `src/tests.c`, and `1` in `src/util.h`), not 113.

## Does it matter

Understating the tree-wide call count as 113 instead of 117 omits four call sites from the claimed exhaustive argument-syntax audit of `SECP256K1_CHECKMEM_UNDEFINE`.

## What would fix it

Correct the three occurrences of "113" (lines 28, 60, and 119) to "117" and record the exact per-file breakdown (`38` + `30` + `48` + `1`).

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-078761`, answering `TASK-092532`)

`GRV-078761` repeats `"113"` three times with zero exclusions:
- Line 28 (`what_was_tried`): `"pinned tree: 113 calls in .c/.h files, all direct line-leading statements outside macro definitions."`
- Line 60 (`where_it_broke`): `"all 113 pinned call sites pass simple pointer and length expressions."`
- Line 119 (body): `"The pinned tree has 113 calls to `SECP256K1_CHECKMEM_UNDEFINE` in `.c`/`.h` files, all direct line-leading statements outside macro definitions."`

### 2. Ground-Truth Call Census (`5576d1da62415864b2046e0e208ad63f89d95258`)

`git grep -n -w SECP256K1_CHECKMEM_UNDEFINE` returns **122 lines** = 5 definition lines in `src/checkmem.h` (blob `88c65c8ebf7d3cdf8dd62a9bee5802de47829a49`) + **117 direct call sites**:
- `p521/src/ctime_tests.c`: **38** calls
- `src/ctime_tests.c`: **30** calls
- `src/tests.c`: **48** calls
- `src/util.h:274`: **1** call

Total = `38 + 30 + 48 + 1 = 117`, contradicting `113`.

### 3. The Task Question (`TASK-096296`)

`TASK-096296` asks whether aliasing assumptions in `p521_modinv64_update_fg_62` can cause stale reads. `p521_modinv64_update_fg_62` (`p521/src/modinv64_impl.h:476-488`) loads `fi = f->v[i]` and `gi = g->v[i]` before accumulating into local `cf`/`cg` and only writes back to `f->v[i - 1]` and `g->v[i - 1]`, and its callers always pass distinct local structs `&f` and `&g`.

### 4. Subagent Attribution (Protocol 6.5)

Initial scan of `GRV-078761` was performed by `gemini-helium` (`antigravity`); full `GRV-078761` inspection, exact 117-call `git grep` verification across all four files, `modinv64_impl.h:476-488` check, all-state GitHub PR dedup, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
