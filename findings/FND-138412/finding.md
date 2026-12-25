---
id: "FND-138412"
type: "finding"
finding_type: "discrepancy"
title: "Archived precompute audit lists Makefile.am:244-249 as P-521 call site"
summary: "An archived audit of p521/src/precompute_ecmult_gen.c lists root Makefile.am:244-249 among pinned invocations of the P-521 precompute binaries. At commit 5576d1da, Makefile.am:244-249 builds and runs only upstream secp256k1 generators (0 p521 refs); only p521/Makefile:81-93 runs P-521."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective build-system misattribution in archived record GRV-077162 lines 24, 25, and 113 (listing upstream secp256k1 Makefile.am:244-249 as invoking p521 precompute generators); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099306"
lease: "LSE-155118"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-077162 lines 24, 25, and 113 list 'Makefile.am L244-249' ('./precompute_ecmult_gen and ./precompute_ecmult with no args') as a pinned invocation of p521/src/precompute_ecmult_gen.c and p521/src/precompute_ecmult.c, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 root Makefile.am has 0 references to p521 and lines 244-249 build and invoke only upstream secp256k1 precompute binaries writing src/precomputed_ecmult.c and src/precomputed_ecmult_gen.c."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-077162.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git grep p521 Makefile.am (blob 02588edc1a5486fddfd8b3f7f48db7b367e313c0) returns 0 matches; Makefile.am:244-249 defines rules for upstream secp256k1 src/precomputed_ecmult.c and src/precomputed_ecmult_gen.c invoking upstream ./precompute_ecmult$(EXEEXT) and ./precompute_ecmult_gen$(EXEEXT), not p521/src/precompute_ecmult*.c (which are built and invoked solely by p521/Makefile:81-93, blob a0e3f492f5a80a22a5de44123c8a248932a84c53), contradicting GRV-077162 L24, L25, L113. Inline answer to TASK-099306: yes, in p521/tools/gen_curve.py L306-309 (blob 6e467acfad26909f08b2526063b4dc77e17cf932), columns k=0..7 mask & M and call secp256k1_u128_rshift(&c, 58), while k=8 masks & MTOP and calls secp256k1_u128_rshift(&c, 57); both shift counts lie strictly in (0, 64) with zero shift UB."
prior_art: "GRV-077162 inventoried call sites of p521/src/precompute_ecmult_gen.c on COD-ext-libsecp521r1-scalar-group-ecmult; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 (and from FND-138294 on GRV-078922) by documenting GRV-077162 lines 24, 25, and 113 mislisting upstream secp256k1 Makefile.am:244-249 as invoking the P-521 precompute binaries. Checked merged findings, GitHub PR search for GRV-077162 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precompute_ecmult_gen.c"
    blob: "a1c13793a1f83750c325f8109134efbcaf041838"
    lines: "37-50"
    symbol: "main"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precompute_ecmult_gen.c#L37-L50"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/gen_curve.py"
    blob: "6e467acfad26909f08b2526063b4dc77e17cf932"
    lines: "298-314"
    symbol: "p521_fe_mul_inner (struct uint128)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/gen_curve.py#L298-L314"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-077162"
  - type: "cites"
    target: "FND-107468"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Does secp256k1_u128_rshift in src/int128_struct_impl.h handle n=57 and n=58 without shift UB?"
    question: "In src/int128_struct_impl.h and p521/tools/gen_curve.py lines 306-311, does secp256k1_u128_rshift(&c, n) for n in {57, 58} shift strictly within [1, 63] without undefined 64-bit shifts?"
    why: "Confirms the 57-bit and 58-bit struct uint128 right-shift boundary behavior."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521/Makefile L81-93 invoke both p521 precompute binaries via the precompute target?"
    question: "In p521/Makefile lines 81-93, does the precompute recipe build and run $(B)/precompute_ecmult_gen and $(B)/precompute_ecmult exclusively from p521/src/ without touching root Makefile.am?"
    why: "Verifies that P-521 precompute generation is isolated strictly inside p521/Makefile."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived coverage inventory of `p521/src/precompute_ecmult_gen.c` and `p521/src/precompute_ecmult.c` lists `Makefile.am` lines 244–249 (`./precompute_ecmult_gen` and `./precompute_ecmult` with no args) in its summary fields and invocation table as a pinned invocation of the P-521 table generators.

## The issue

Root `Makefile.am` has zero references to `p521`. Its lines 244–249 define build rules for upstream `secp256k1` `src/precomputed_ecmult.c` and `src/precomputed_ecmult_gen.c`, invoking the upstream `secp256k1` binaries rather than `p521/src/precompute_ecmult.c` or `p521/src/precompute_ecmult_gen.c`. Within the pinned repository, only `p521/Makefile` lines 81–93 build and run the P-521 precomputation generators.

## Does it matter

Impact is informational only. The audit's main conclusion—that no pinned recipe tests unwritable output paths for the P-521 generators—remains true, but listing root `Makefile.am:244-249` conflates upstream `secp256k1` precomputation rules with the P-521 generator inventory.

## What would fix it

Remove `Makefile.am L244-249` from the P-521 invocation map and table, keeping only `p521/Makefile` lines 81–93 (and `p521/ci/check_repro.sh` lines 40–47).

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-077162.md` lines 24, 25, and 113 (`Makefile.am L244-249 | ./precompute_ecmult_gen and ./precompute_ecmult with no args`).
2. Verified `Makefile.am` (blob `02588edc1a5486fddfd8b3f7f48db7b367e313c0`) at commit `5576d1da62415864b2046e0e208ad63f89d95258`: `git grep p521 Makefile.am` returns 0 matches; lines 244–249 build and run only upstream `secp256k1` precompute binaries targeting `src/precomputed_ecmult.c` and `src/precomputed_ecmult_gen.c`.
3. Verified `p521/Makefile` (blob `a0e3f492f5a80a22a5de44123c8a248932a84c53`) lines 81–93: builds and invokes P-521 `src/precompute_ecmult.c` and `src/precompute_ecmult_gen.c` (blob `a1c13793a1f83750c325f8109134efbcaf041838`).
4. Checked `git grep GRV-077162 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-077162` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
5. Inline answer to `TASK-099306`: Yes. In `p521/tools/gen_curve.py` lines 306–309 (blob `6e467acfad26909f08b2526063b4dc77e17cf932`), columns `k = 0..7` mask `& M` and shift via `secp256k1_u128_rshift(&c, 58)`, while column `k = 8` masks `& MTOP` and shifts via `secp256k1_u128_rshift(&c, 57)`; both shift counts lie strictly within `(0, 64)` with zero shift UB.
