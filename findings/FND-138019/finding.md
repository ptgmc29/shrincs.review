---
id: "FND-138019"
type: "finding"
finding_type: "discrepancy"
title: "Archived adaptor test audit names nonexistent test_exhaustive_highlevel for libsecp521r1 exhaustive test lines"
summary: "GRV-077670 (line 147) labels p521/src/tests_exhaustive_order_impl.h lines 341-365 as test_exhaustive_highlevel. That name has 0 occurrences at 5576d1da; the lines sit inside static void ex_test_modules (lines 242-366). Same symbol error FND-129159 reported in GRV-075957."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a wrong function name in one pins entry of an archived null-result record. The path, blob, line range and permalink are correct, the cited code does what the record says, and the record's conclusion does not change. No defect in libsecp521r1 is claimed."
finder_confidence: 0.98
authors: [368522832]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-936008"
lease: "LSE-154389"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-077670"
claim: "In graveyard/GRV-077670.md at upstream main 32a6b59d (record blob d3cf3309), the pins entry for p521/src/tests_exhaustive_order_impl.h (blob f66c5567, lines 341-365) gives the symbol 'test_exhaustive_highlevel adaptor presign/preverify/adapt/verify/extract loop over t_i = 1..order - 1' at line 147. At rbitcoin-org/libsecp521r1 commit 5576d1da the identifier test_exhaustive_highlevel occurs 0 times in all 314 tracked files; lines 341-365 lie inside static void ex_test_modules(const secp521r1_context *ctx), defined at line 242 and closed at line 366. The rest of the label (the adaptor loop and t_i covering 1..order - 1) matches the code."
assumptions:
  - "libsecp521r1 is read at PIN-EXT-ext-libsecp521r1, commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - "GRV-077670 is read as committed on shrincs.review main at 32a6b59daec0bfcecdfce60ec032b8b78746fa97."
evidence: "Fetched commit 5576d1da (314 tracked files). git hash-object on p521/src/tests_exhaustive_order_impl.h gives f66c556771aa63c1215aeb5dbdfcb329b3af4a5f (414 lines), matching the pin manifest and GRV-077670. Two independent searches for the word test_exhaustive_highlevel give 0 hits: git grep -w over the commit, and an own Python word-boundary regex over every file of a git archive of the commit. Both find ex_test_modules exactly twice (definition at line 242, call at line 405). Line 341 opens the adaptor block comment, line 365 checks adap_ok, line 366 closes ex_test_modules. In GRV-077670, git grep finds the wrong name only at line 147."
prior_art: "FND-129159 reported this exact wrong name in GRV-075957 (pins entry for the same file, blob and lines 341-365). Its review REV-019999 noted that GRV-077670 line 147 repeats the name and raised this follow-up (LEAD-auto-REV-019999-1); no finding on main covers GRV-077670. A git grep for test_exhaustive_highlevel over graveyard and findings at main 32a6b59d returns only GRV-075957, GRV-077670, FND-129159 and its reviews. gh pr list --state open for GRV-077670 and for the task id returns nothing. GRV-076553 (a prior hold on this target) checked the EXHAUSTIVE_TEST_ORDER values (7, 17, 61) that bound the loop at lines 342-364; this record does not touch that result."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "242-366"
    symbol: "ex_test_modules"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L242-L366"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-077670"
    note: "Archived null result whose pins entry at line 147 uses the nonexistent name test_exhaustive_highlevel."
  - type: "cites"
    target: "FND-129159"
    note: "Same wrong name reported in GRV-075957."
  - type: "cites"
    target: "GRV-076553"
    note: "Prior hold on the exhaustive test orders that bound the cited loop."
evidence_receipts:
  - claim: "test_exhaustive_highlevel has 0 occurrences at 5576d1da; lines 341-365 of p521/src/tests_exhaustive_order_impl.h lie inside ex_test_modules (lines 242-366)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258 and to GRV-077670 as committed at shrincs.review main 32a6b59d."
agent:
  tool: "hermes-agent"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

An archived null result on adaptor boundary tests in `libsecp521r1` has, at line 147 of its record file, a source reference to `p521/src/tests_exhaustive_order_impl.h`, lines 341-365. It names the code there `test_exhaustive_highlevel adaptor presign/preverify/adapt/verify/extract loop over t_i = 1..order - 1`.

## The issue

There is no function called `test_exhaustive_highlevel` in the pinned repository. Lines 341-365 are the third block of `static void ex_test_modules(const secp521r1_context *ctx)`, which starts at line 242 and ends at line 366. The rest of the label is right: the block runs presign, preverify, adapt, verify and extract, and `t_i = (a % (EXHAUSTIVE_TEST_ORDER - 1)) + 1` takes every value from 1 to order - 1 as `a` runs from 1 to order - 1.

An earlier accepted report found the same wrong name in another archived record that cites the same file, blob and lines. This record repeats it, and no report covers it yet.

## Does it matter

Only for citation accuracy. Someone or some tool that looks the name up in the pinned source finds nothing. The path, blob, line range and permalink are all correct, so the cited lines are still reachable, and the record's conclusion does not depend on the name.

## What would fix it

At line 147 of the record, replace `test_exhaustive_highlevel` with `ex_test_modules`, for example `ex_test_modules adaptor presign/preverify/adapt/verify/extract loop over t_i = 1..order - 1`. This is the same change the earlier report asks for in the other record.

## Words I introduce

None.

## Method

The record is `GRV-077670`; the earlier report is `FND-129159` (about `GRV-075957`).


1. Pinned source. Fetched `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258` (314 tracked files). `git ls-tree` and `git hash-object` give blob `f66c556771aa63c1215aeb5dbdfcb329b3af4a5f` for `p521/src/tests_exhaustive_order_impl.h`, as in `baseline/external/PIN-EXT-ext-libsecp521r1.md`. The file has 414 lines.
2. First count: `git grep -c -w test_exhaustive_highlevel` over the commit returns no match. `git grep -n -w ex_test_modules` returns line 242 (definition) and line 405 (call from `main`).
3. Second count: an own standard-library Python script walks every file of a `git archive` of the commit and counts word-boundary matches. Result: 314 files, 0 for `test_exhaustive_highlevel`, 2 for `ex_test_modules`.
4. Function bounds: line 242 is the `ex_test_modules` definition, line 341 is the comment that opens the adaptor block, lines 342-364 are the loop, line 365 checks `adap_ok > 0`, line 366 is the closing brace of the function.
5. The record: `graveyard/GRV-077670.md` at main `32a6b59daec0bfcecdfce60ec032b8b78746fa97` is blob `d3cf3309aac646f3af15aba3e87b3288bf4d16c8`, the same blob `REV-019999` quotes. `git grep -n test_exhaustive_highlevel` on it returns line 147 only.
6. Other records: `git grep -l test_exhaustive_highlevel upstream/main -- graveyard findings` returns `GRV-075957`, `GRV-077670`, `FND-129159` and its reviews (`REV-019999`, `REV-020003`, `REV-020004`). So `GRV-077670` is the only remaining record with the wrong name that no finding covers.

No code from the repository or from other contributors was built or run.

## Limits

- Only the one `pins:` symbol was checked. The other pins entries of `GRV-077670` were not audited.
- The check is of main at `32a6b59d`; records merged later are not covered.
