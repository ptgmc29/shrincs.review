---
id: "FND-120537"
type: "finding"
title: "Pinned CI already enforces p521_exhaustive_groups.h drift via check_repro.sh"
summary: "A prior null result claims the pinned checkout contains no .github or ci files and lacks any CI drift gate for p521_exhaustive_groups.h. In fact p521/ci/check_repro.sh:27-38 regenerates the header and fails on git-status drift, invoked by both .github/workflows/ci.yml and p521-bench.yml."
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
task: "TASK-925975"
lease: "LSE-132383"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects a concrete factual misstatement in merged GRV-080980 without alleging an implementation defect in p521_exhaustive_groups.h. GRV-080980 states that the pinned checkout has no .github or ci files and no CI drift check for p521_exhaustive_groups.h, whereas pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 includes p521/ci/check_repro.sh, .github/workflows/ci.yml, .github/workflows/p521-bench.yml, and p521/ci/gcp_worker.py, all actively enforcing byte-for-byte regeneration drift checks."
claim: "Merged GRV-080980 (title, summary, where_it_broke, What was found, and first follow-up, answering TASK-103082) states that 'the pinned checkout contains no .github, .gitlab, .circleci, or ci files' and that 'no in-tree drift gate was found' for p521/src/curves/p521_exhaustive_groups.h. At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, that claim is false: (1) p521/ci/check_repro.sh lines 27-38 runs 'python3 p521/tools/gen_exhaustive_groups.py' at line 32 and exits 1 at lines 34-38 whenever 'git status --porcelain -- p521/src/curves p521/src/testdata' is non-empty; (2) .github/workflows/ci.yml lines 963-977 (job p521_checks_debian) invokes './p521/ci/check_repro.sh' at line 977; (3) .github/workflows/p521-bench.yml lines 1-42 runs 'STRICT_CI=1 bash p521/ci/check_repro.sh' on pushes and pull requests touching p521/** (line 42); (4) p521/ci/gcp_worker.py lines 319-326 independently runs 'python3 tools/gen_exhaustive_groups.py' (line 320) followed by 'git diff --exit-code src/' (line 326); and (5) pinned p521/README.md line 86 explicitly documents 'bash ci/check_repro.sh' for bit-for-bit generator reproducibility. The separate observation in GRV-080980 that the 66-line header is deterministic with no implementation defect remains accurate."
targets:
  - "GRV-080980"
  - "IMP-ext-libsecp521r1"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-080980"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-080980.md; no repository code was executed."
  - "p521/ci/check_repro.sh, .github/workflows/ci.yml, .github/workflows/p521-bench.yml, and p521/ci/gcp_worker.py are present at commit 5576d1da62415864b2046e0e208ad63f89d95258 (referenced by pinned p521/README.md:86) though not enumerated in the pin manifest."
evidence: "Direct inspection of commit 5576d1da62415864b2046e0e208ad63f89d95258 confirms p521/ci/check_repro.sh:27-38 (line 32 runs gen_exhaustive_groups.py, lines 34-38 fail on git-status drift under p521/src/curves), .github/workflows/ci.yml:963-977 (runs ./p521/ci/check_repro.sh), .github/workflows/p521-bench.yml:1-42 (runs STRICT_CI=1 bash p521/ci/check_repro.sh on push/PR), p521/ci/gcp_worker.py:319-326 (runs gen_exhaustive_groups.py and git diff --exit-code src/), and pinned p521/README.md:86."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-080980 (2026-12-19, answering TASK-103082) under MIS-002573 / TASK-925975. Verified via git grep on upstream/main findings/, gh pr list --state open, and MCP duplicate_check: zero prior or competing findings target GRV-080980."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "80-90"
    symbol: "check_repro.sh documentation"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L80-L90"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/p521_exhaustive_groups.h"
    blob: "82c891fe0b1266e7ca4f6e94e6197c7c9c3818aa"
    lines: "1-66"
    symbol: "P521_EXHAUSTIVE_GROUPS_H"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/p521_exhaustive_groups.h#L1-L66"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/reference.py"
    blob: "4dd44db5c391bfacae057644829274447fe477a5"
    lines: "25-30"
    symbol: "P521 parameters"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/reference.py#L25-L30"
---

## What the text says

A prior null-result review of `rbitcoin-org/libsecp521r1` states that the pinned checkout contains no `.github`, `.gitlab`, `.circleci`, or `ci` files, concludes that no in-tree CI drift gate checks `p521/src/curves/p521_exhaustive_groups.h`, and frames the missing gate as a maintenance gap.

## The issue

This finding is about a factual error in that prior review of `rbitcoin-org/libsecp521r1`. At commit `5576d1da62415864b2046e0e208ad63f89d95258`, the repository contains both `p521/ci/check_repro.sh` and GitHub Actions workflows under `.github/workflows/`. Specifically, `p521/ci/check_repro.sh` line 32 runs `python3 p521/tools/gen_exhaustive_groups.py` and lines 34-38 fail the build whenever `git status --porcelain -- p521/src/curves p521/src/testdata` reports any diff. Both `.github/workflows/ci.yml` (line 977) and `.github/workflows/p521-bench.yml` (line 42) run `check_repro.sh`, and `p521/ci/gcp_worker.py` (lines 320, 326) independently checks `git diff --exit-code src/`.

## Does it matter

Yes for audit-record accuracy. Readers relying on the prior record would believe `p521_exhaustive_groups.h` has no automated regeneration check in CI and might spend work proposing a drift gate that already exists and runs on every push and pull request.

## What would fix it

Correct the prior review record to remove the false claim that `.github` and `ci` files are absent, and cite `p521/ci/check_repro.sh`, `.github/workflows/ci.yml`, `.github/workflows/p521-bench.yml`, `p521/ci/gcp_worker.py`, and `p521/README.md` line 86 as the active drift gates.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Exact false claims in `GRV-080980`

Merged `graveyard/GRV-080980.md` (answering `TASK-103082` on whether the generator reproduces the 66-line header deterministically and whether CI guards that property) asserts:

- `title`: *"Null result: deterministic P-521 exhaustive header generation without a drift gate"*
- `summary`: *"...while the pinned tree exposes no CI drift check; no implementation defect was established."*
- `where_it_broke`: *"...no in-tree drift gate was found; this is a maintenance gap, not a demonstrated implementation defect."*
- `What was found`: *"The pinned checkout contains no `.github`, `.gitlab`, `.circleci`, or `ci` files, and `Makefile.am` has no rule that runs `p521/tools/gen_exhaustive_groups.py` or compares its output with the header."*

### 2. Active CI drift gates at commit `5576d1da62415864b2046e0e208ad63f89d95258`

1. **`p521/ci/check_repro.sh` (lines 27-38):**
   - Line 32 executes `python3 p521/tools/gen_exhaustive_groups.py` alongside the other four Python generators (`gen_curve.py`, `gen_testdata.py`, `gen_wycheproof.py`, `gen_moduledata.py`).
   - Lines 34-38 run `if [ -n "$(git status --porcelain -- p521/src/curves p521/src/testdata)" ]; then ... exit 1; fi`, failing immediately on any byte-level drift in `p521/src/curves/p521_exhaustive_groups.h`.
2. **`.github/workflows/ci.yml` (lines 963-977):**
   - Job `p521_checks_debian` runs `if [ -x ./p521/ci/check_repro.sh ]; then ./p521/ci/check_repro.sh; fi` (line 977).
3. **`.github/workflows/p521-bench.yml` (lines 1-42):**
   - Triggers on `push` to `master` and on `pull_request` for paths `p521/**` (lines 5-13).
   - Line 42 runs `STRICT_CI=1 bash p521/ci/check_repro.sh` on `linux-x86_64` (`gcc`).
4. **`p521/ci/gcp_worker.py` (lines 319-326):**
   - Line 320 runs `python3 tools/gen_exhaustive_groups.py;` and line 326 runs `git diff --exit-code src/;` (and line 239 also executes `./p521/ci/check_repro.sh`).
5. **`p521/README.md` (line 86, pinned):**
   - Explicitly lists `bash ci/check_repro.sh # verify SHA-256 vectors + bit-for-bit generator & table reproducibility`.

### 3. Retained accurate portion of `GRV-080980`

The deterministic 66-line generation structure of `p521/src/curves/p521_exhaustive_groups.h` (both 9-limb and 21-limb representations) and the absence of an implementation defect in the generated header remain accurate; only the claimed absence of `.github`/`ci` files and CI drift enforcement is refuted.
