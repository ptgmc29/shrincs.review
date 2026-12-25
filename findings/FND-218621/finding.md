---
id: FND-218621
type: finding
title: bounds.py labels 240 FAEST pairs as compare.py's search; compare.py searches 222
summary: 'bounds.py lines 281-297 and bounds.out lines 65-69 call 240 (tau,grind) pairs all FAEST sets compare.py searches; compare.py lines 150-153 skips 18 pairs over 131,072 leaves (222), moving three minima 0.1 bit. It has no six-set table: only four 128-bit SETS (218-223), fixing lambda=128 (121-123).'
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-24'
updated: '2026-12-24'
license: MIT
baseline: R4
task: TASK-132889
lease: LSE-255049
finding_type: discrepancy
claim: 'At commit a9d52cd52f439085d5bcb306a8c318cd258878e9, scripts/bounds/bounds.py lines 281-297 and scripts/bounds/bounds.out lines 65-69 report 240 (tau,grind) pairs under the heading ''All the FAEST sets that compare.py searches'', but scripts/frontier/compare.py lines 150-153 skips 18 pairs whose leaves exceed 131,072, leaving 222 and moving three printed minima by 0.1 bit. The six standard FAEST sets are not transcribed by bounds.py at all: it defines only four 128-bit SETS at lines 218-223 and calls ParamSet with fixed lambda=128 at lines 121-123.'
targets:
- SPC-anthropic-000011-faest-naest
- SPC-anthropic-000011-shrincs-security
claimed_severity: informational
assumptions:
- Pinned blobs at commit a9d52cd52f439085d5bcb306a8c318cd258878e9 were recomputed with git hash-object and match sources.txt for bounds.py (769d595925b36a89f3f036a2b6829dbe42ccee80), bounds.out (f99e2bd179b217a8834ab4c719a52d629bab8abe), compare.py (4a5446fb392b631ec4dfbf190cd63913f978bec9), params.py (e1395619713b40c011edd38203c4261825a225d5), crt.py (9e7eed03285f9ee558ced1af34d7272061169d36) and second.py (b676aded79030efe14064db690a4c38522f34009).
- compare.py's faest_options candidate set (lines 146-159) is what bounds.py's heading calls the FAEST sets that compare.py searches; downstream faest_set and fastest only select subsets of these candidates.
- note 000006's bound functions are used as supplied; our Python replication of bounds.py's faest and note_000006 functions reproduces the 240-set rows of bounds.out lines 66-69 exactly, so the 240-set computation is not an artifact of our code.
- compare.py line 152's leaves is params.leaves lines 34-37, computing depth and larger from 128 - grind, matching bounds.py lines 102-105.
evidence: 'Read the pinned files at commit a9d52cd52f439085d5bcb306a8c318cd258878e9 and verified blobs with git hash-object: bounds.py 769d595925b36a89f3f036a2b6829dbe42ccee80; bounds.out f99e2bd179b217a8834ab4c719a52d629bab8abe; compare.py 4a5446fb392b631ec4dfbf190cd63913f978bec9; params.py e1395619713b40c011edd38203c4261825a225d5; crt.py 9e7eed03285f9ee558ced1af34d7272061169d36; second.py b676aded79030efe14064db690a4c38522f34009; j-measurements.md 2f47092bb7964bbe435bb2660319d5600b5ef9be; l-faest-proof.md f4985c4f18b7e2097fbe8c4bc7b3994362f2f1b2.


  bounds.py lines 281-297 print ''All the FAEST sets that compare.py searches'' and build searched from every (tau,grind) with tree_moduli(t,g) for tau in range(8,27), grind in range(1,24). compare.py lines 150-153 runs the same nested loops but continues when faest.leaves(tau,grind) > faest.leaves(*PROBES[-1]); PROBES lines 44-45 ends with (8,16), whose leaves value is 131,072 (comment line 43 gives the probe range 1,600 to 131,072). params.leaves lines 34-37 gives (tau+larger)<<depth from divmod(128-grind,tau).


  Wrote and ran recheck_bounds_sets.py with python3 and PYTHONDONTWRITEBYTECODE=1 (using mpmath, no numpy). It enumerates 240 pairs for bounds.py and 222 for compare.py, with the 18 excluded pairs (8,1)-(8,15) and (9,1)-(9,3). It reproduces bounds.out lines 66-69 exactly over the 240 pairs: FAEST specification 79.0 to 79.7 / 18.2 to 18.6; FAEST multi-key 121.7 to 122.0 / 49.1 to 49.1; FAEST-EM specification 79.1 to 79.7 / 18.3 to 18.6; FAEST-EM multi-key 121.7 to 122.1 / 48.8 to 48.8. Over compare.py''s 222 pairs the corresponding rows are: FAEST specification 79.0 to 79.7 / 18.3 to 18.6; FAEST multi-key 121.8 to 122.0 / 49.1 to 49.1; FAEST-EM specification unchanged at 79.1 to 79.7 / 18.3 to 18.6; FAEST-EM multi-key 121.8 to 122.1 / 48.8 to 48.8. Every pair satisfies bounds.py lines 289-291 side conditions. second.py lines 805-820 independently enumerates the same 240-set grid using irreducible counts and reads the bounds.out row by the string ''FAEST, 240 sets'', so it does not catch the
  mismatch with compare.py.


  Lead premise check: bounds.py lines 121-123 call parameters.ParamSet with fixed lam=128, ell=640 if em else 960, and t_open=128; bounds.py lines 218-223 SETS has only FAEST-128s, FAEST-128f, FAEST-EM-128s and FAEST-EM-128f. params.py lines 20-25 STANDARD also has only those four 128-bit tuples. appendices/l-faest-proof.md line 3 states ''Sizes are for security category 1'', and appendices/j-measurements.md line 3 states FAEST is version 3 at NIST security category 1 with fast and small sets named 128f and 128s. The imported note 000006 module defines twelve sets including 192/256, but bounds.py never iterates them; its own param_set hard-codes lambda=128. A quick check of crt.py line 116 returned gate_count(16,12)=312 and tree_moduli(24,8)=None, which is why the higher-set tooling is raised in follow-up 2 rather than claimed as a bounds.py row.'
finder_confidence: 0.97
prior_art: GRV-125805 confirmed bounds.py's Kudinov Table 5/6 values and examined second.py's scope, but did not inspect the final FAEST survey row. GRV-131938 records that 16-naest.md fixes FAEST's 128-bit sets and evaluates no 192/256 set; GRV-136307 models voleith.h's slice geometry on six 128-bit sets and 731 pairs. GRV-135434 read bounds.py and compare.py for cost normalization and GATES, not the leaves filter in compare.py's faest_options. GRV-122929 records category-1 scope in Appendix L, Chapter 17, params.py and pitfalls.py. None reports the 240-versus-222 mismatch or the shifted minima. This check extends those records by enumerating both scripts' pair sets and recomputing all 2^40-signature levels; the lead's six-set transcription premise is also wrong because bounds.py has only the four 128-bit SETS and a fixed lambda=128 ParamSet call.
follow_ups:
- title: Does bounds.py reject 192- and 256-bit (tau,grind) pairs when it fixes lambda to 128?
  question: In notes/000011-bitcoin-upgrade/scripts/bounds/bounds.py, lines 121-126 pass every (tau, grind) to parameters.ParamSet with lam=128, ell=640 or 960 and t_open=128; if a caller supplies the standard 192-bit or 256-bit pairs (16,12), (24,8), (22,6) or (33,8), does the script silently return a 128-bit parameter set rather than reject that pair, and should param_set assert the intended lambda?
  why: The survey loop uses tau up to 26 and grind up to 23, and the standard higher-category sets use some of the same pairs; a valid-looking row for the wrong lambda would mislead anyone extending the bounds table to the six standard sets.
  targets:
  - SPC-anthropic-000011-faest-naest
  severity_guess: low
  suggested_kind: lead-research
- title: Does crt.py's fixed 128-bit field make its tables wrong for 192/256-bit (tau,grind) pairs?
  question: In notes/000011-bitcoin-upgrade/scripts/faest/crt.py, line 2 says the script derives FAEST v3's CRT tables for any parameters, but line 18 fixes FIELD to 1 << 128 | 0x87 and line 116 targets 127 gates; for a 192-bit or 256-bit set whose (tau,grind) pair still passes tree_moduli, such as (16,12), is the returned 312-gate table the higher set's needed table, or does the wider witness field require a different modulus and gate count?
  why: The script is imported by params.py and bounds.py; if its tables are category-1-only despite the docstring, reusing it for the six standard FAEST sets would produce a wrong gate count before any bound is evaluated.
  targets:
  - SPC-anthropic-000011-faest-naest
  severity_guess: low
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/bounds/bounds.py
  blob: 769d595925b36a89f3f036a2b6829dbe42ccee80
  lines: 281-297
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/bounds/bounds.py#L281-L297
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/bounds/bounds.out
  blob: f99e2bd179b217a8834ab4c719a52d629bab8abe
  lines: 65-69
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/bounds/bounds.out#L65-L69
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/frontier/compare.py
  blob: 4a5446fb392b631ec4dfbf190cd63913f978bec9
  lines: 43-45
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/frontier/compare.py#L43-L45
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/frontier/compare.py
  blob: 4a5446fb392b631ec4dfbf190cd63913f978bec9
  lines: 146-159
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/frontier/compare.py#L146-L159
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/params.py
  blob: e1395619713b40c011edd38203c4261825a225d5
  lines: 34-37
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/params.py#L34-L37
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/bounds/bounds.py
  blob: 769d595925b36a89f3f036a2b6829dbe42ccee80
  lines: 121-123
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/bounds/bounds.py#L121-L123
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/bounds/bounds.py
  blob: 769d595925b36a89f3f036a2b6829dbe42ccee80
  lines: 218-223
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/bounds/bounds.py#L218-L223
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/params.py
  blob: e1395619713b40c011edd38203c4261825a225d5
  lines: 20-25
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/params.py#L20-L25
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/appendices/j-measurements.md
  blob: 2f47092bb7964bbe435bb2660319d5600b5ef9be
  lines: 3-3
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/j-measurements.md#L3-L3
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/appendices/l-faest-proof.md
  blob: f4985c4f18b7e2097fbe8c4bc7b3994362f2f1b2
  lines: 3-3
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/l-faest-proof.md#L3-L3
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/bounds/second.py
  blob: b676aded79030efe14064db690a4c38522f34009
  lines: 805-820
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/bounds/second.py#L805-L820
links:
- type: about
  target: SPC-anthropic-000011-faest-naest
- type: cites
  target: GRV-125805
- type: cites
  target: GRV-131938
- type: cites
  target: GRV-136307
- type: cites
  target: GRV-135434
- type: cites
  target: GRV-122929
---

# bounds.py labels 240 FAEST pairs as compare.py's search; compare.py searches 222

## What the text says

At lines 281-296 of scripts/bounds/bounds.py, the heading says "All the FAEST sets that compare.py searches, after 2^40 signatures: least and greatest", and the script builds searched from every (tau, grind) pair whose tree moduli exist. scripts/bounds/bounds.out lines 65-69 print these as 240 sets with their least and greatest levels.

## The issue

This is about the note's bounds script, not the scheme. scripts/frontier/compare.py lines 150-153 starts from the same tree-modulus pairs, then skips pairs with more leaves than the largest timing probe, leaves(8,16) = 131,072. That removes 18 pairs, leaving 222. The heading and rows cover 18 pairs compare.py never searches; over its 222 pairs, FAEST's specification quantum minimum is 18.3 not 18.2, and both FAEST and FAEST-EM multi-key classical minima are 121.8 not 121.7.

## Does it matter

The rows summarize the least and greatest bounds over the parameter search, so comparing them with compare.py gets the set size wrong and three minima off by 0.1 bit. No security level, proof or implementation changes; the excluded pairs were skipped only because the timing model stops at 131,072 leaves.

## What would fix it

Either change the heading to say the list is the unfiltered tree-modulus grid, or apply compare.py's leaves limit and update bounds.py, second.py's survey and bounds.out lines 65-69 to 222 sets and corrected minima. An assertion tying the list length to compare.py's candidate count would prevent drift.

## Words I introduce

tree-modulus grid: the (tau, grind) pairs for which the script can build distinct moduli. leaves limit: the comparison in compare.py line 152 that drops pairs with more leaves than the largest timing probe. unfiltered: all pairs before the leaves limit. candidate count: the 222 pairs that pass the leaves limit.

# Working notes — LSE-255049 / TASK-132889 (baseline R4)

## Lead

> Does `scripts/bounds/bounds.py` accurately transcribe FAEST v3.0 VOLE-itH (tau, k, B, w)
> parameters for all six FAEST v3.0 sets?

The lead's premise is false as stated: `scripts/bounds/bounds.py` does not contain a
six-set parameter table. Its own `SETS` (L218–223) has only the four category-1 sets
(`FAEST-128s/128f` and `FAEST-EM-128s/128f`), and `param_set` (L121–123) constructs
`parameters.ParamSet` with fixed `lam=128`, `ell=640/960` and `t_open=128`. The imported
note 000006 module defines twelve sets, but `bounds.py` never iterates the 192/256 rows.
`params.py` `STANDARD` (L20–25) is likewise four 128-bit tuples, and Appendix L
(`appendices/l-faest-proof.md` L3) and Appendix J (`appendices/j-measurements.md` L3)
state security category 1.

While checking the survey row, I found a concrete discrepancy in `bounds.py`'s own
claim about the sets compared against `compare.py`:

**Outcome: finding (`discrepancy`, informational).** `bounds.py` L281–282 and
`bounds.out` L65–69 label 240 `(tau, grind)` pairs as "All the FAEST sets that
compare.py searches". `compare.py` L150–153 skips 18 of those pairs (222 remain)
because their leaves exceed the largest timing probe (131,072 leaves), and three
printed minima move by 0.1 bit. `bounds.py`'s numeric computation over its 240-pair
grid is correct and reproduces `bounds.out`; the defect is the scope/heading claim
and the resulting count/ranges relative to `compare.py`.

## Pinned files and blobs

All cited paths are under `PIN-R4-anthropic-000011`
(`PIN-R4-anthropic-000011 `).
`git hash-object` confirmed:

| path | blob |
|---|---|
| `notes/000011-bitcoin-upgrade/scripts/bounds/bounds.py` | `769d595925b36a89f3f036a2b6829dbe42ccee80` |
| `notes/000011-bitcoin-upgrade/scripts/bounds/bounds.out` | `f99e2bd179b217a8834ab4c719a52d629bab8abe` |
| `notes/000011-bitcoin-upgrade/scripts/frontier/compare.py` | `4a5446fb392b631ec4dfbf190cd63913f978bec9` |
| `notes/000011-bitcoin-upgrade/scripts/faest/params.py` | `e1395619713b40c011edd38203c4261825a225d5` |
| `notes/000011-bitcoin-upgrade/scripts/faest/crt.py` | `9e7eed03285f9ee558ced1af34d7272061169d36` |
| `notes/000011-bitcoin-upgrade/scripts/bounds/second.py` | `b676aded79030efe14064db690a4c38522f34009` |
| `notes/000011-bitcoin-upgrade/scripts/bounds/second.out` | `658901464b026669f963e650b8adc0e276423898` |
| `notes/000011-bitcoin-upgrade/appendices/j-measurements.md` | `2f47092bb7964bbe435bb2660319d5600b5ef9be` |
| `notes/000011-bitcoin-upgrade/appendices/l-faest-proof.md` | `f4985c4f18b7e2097fbe8c4bc7b3994362f2f1b2` |

The note 000006 files imported by `bounds.py` L22–26, `second.py` L30–34, and
`naest/quantum.py` are in the same `anthropics/crypto-notes` checkout at commit
`a9d52cd52f439085d5bcb306a8c318cd258878e9`, but are not listed in `sources.txt`; they
were read only as the dependency those pinned scripts import.

## Exact lines

- `bounds.py` L281:
  `All the FAEST sets that compare.py searches, after 2^40 signatures: least and greatest`
- `bounds.py` L282:
  `searched = [(t, g) for t in range(8, 27) for g in range(1, 24) if tree_moduli(t, g)]`
- `bounds.py` L293–296: computes `level(..., keys=1, sigs=2^40, b)` over `searched`
  and prints `len(searched)` and the min/max for classical/quantum.
- `bounds.out` L65–69:
  ```
  All the FAEST sets that compare.py searches, after 2^40 signatures: least and greatest
    FAEST, 240 sets, specification: 79.0 to 79.7 / 18.2 to 18.6
    FAEST, 240 sets, note 000006, multi-key: 121.7 to 122.0 / 49.1 to 49.1
    FAEST-EM, 240 sets, specification: 79.1 to 79.7 / 18.3 to 18.6
    FAEST-EM, 240 sets, note 000006, multi-key: 121.7 to 122.1 / 48.8 to 48.8
  ```
- `compare.py` L43–45: `PROBES` covers 1,600 to 131,072 leaves, with `(8, 16)` last.
- `compare.py` L150–153: same nested `range(8,27)` / `range(1,24)` with
  `crt.tree_moduli(tau, grind)`, then
  `if faest.leaves(tau, grind) > faest.leaves(*PROBES[-1]): continue`.
- `params.py` L34–37: `leaves(tau, grind)` is `(tau + larger) << depth` with
  `depth, larger = divmod(128 - grind, tau)`.
- `bounds.py` L218–223: only `FAEST-128s`, `FAEST-128f`, `FAEST-EM-128s`,
  `FAEST-EM-128f`.
- `bounds.py` L121–123:
  `parameters.ParamSet("EM" * em, 128, 640 if em else 960, tau, grind, 128, gate_count(tau, grind))`.
- `params.py` L20–25: `STANDARD` has the same four 128-bit tuples.
- `second.py` L805–820: its `survey()` independently enumerates the 240 tree-modulus
  pairs from irreducible counts and reads the `bounds.out` row by the string
  `FAEST, 240 sets`; it therefore agrees with the 240-set computation and does not
  catch the mismatch with `compare.py`.

## Own computation

Script kept at `recheck_bounds_sets.py` (run with
`PYTHONDONTWRITEBYTECODE=1 python3 recheck_bounds_sets.py`; only
`mpmath` is needed). It imports note 000006's `parameters`, `qrom`, `rom`,
`specification` and `crt.py` from the pinned tree, copies `bounds.py`'s `faest`,
`param_set`, `path`, `leaves`, `bits` and `level`, and enumerates the two pair sets.
Key output:

```
bounds.py L282 tree_moduli pairs: 240
compare.py L150-153 leaves <= 131072: 222
excluded: 18: [(9, 3), (8, 15), ..., (8, 1)]
em=False specification:
  all 240: 18.2 to 79.7   (classical 79.0..79.7, quantum 18.2..18.6)
  cmp 222: 18.3 to 79.7   (classical 79.0..79.7, quantum 18.3..18.6)
em=False note 000006, multi-key:
  all 240: 49.1 to 122.0  (classical 121.7..122.0, quantum 49.1..49.1)
  cmp 222: 49.1 to 122.0  (classical 121.8..122.0, quantum 49.1..49.1)
em=True specification:
  all 240: 18.3 to 79.7   (classical 79.1..79.7, quantum 18.3..18.6)
  cmp 222: 18.3 to 79.7   (classical 79.1..79.7, quantum 18.3..18.6)
em=True note 000006, multi-key:
  all 240: 48.8 to 122.1  (classical 121.7..122.1, quantum 48.8..48.8)
  cmp 222: 48.8 to 122.1  (classical 121.8..122.1, quantum 48.8..48.8)
```

The 18 excluded pairs are `(8, 1)` through `(8, 15)` and `(9, 1)` through
`(9, 3)`; all satisfy the side conditions at `bounds.py` L289–291. The script also
confirmed `second.py`'s survey count is the same 240-pair set.

Lead-premise additional checks:
- `crt.gate_count(16, 12)` returns 312; `crt.tree_moduli` returns `None` for
  `(24, 8)`, `(22, 6)` and `(33, 8)`. This is mentioned in follow-up 2; it is not a
  `bounds.py` row issue because `bounds.py` never passes those pairs to `crt` in its
  own `SETS`.
- `appendices/l-faest-proof.md` L3: "Sizes are for security category 1."
- `appendices/j-measurements.md` L3: "FAEST is version 3, at NIST security category 1
  and with randomized signing. Its fast and small sets are named 128f and 128s."

## Relation to prior records

- **GRV-125805**: confirmed `bounds.py`'s Kudinov Table 5/6 values and examined
  `second.py` scope; it did not inspect the final FAEST survey row or compare its
  count with `compare.py`.
- **GRV-131938**, **GRV-136307**: establish that 16-naest.md fixes the 128-bit sets
  and that voleith.h's slice geometry was modelled on six 128-bit sets and 731 pairs;
  neither compares `bounds.py`'s `searched` list with `compare.py`.
- **GRV-135434**: read `bounds.py` and `compare.py` for oracle-cost normalization and
  `GATES`; it did not examine the `leaves` filter in `faest_options`.
- **GRV-122929**: records category-1 scope in Appendix L, Chapter 17, `params.py` and
  `pitfalls.py`, not the survey-row count.
- **GRV-130183**: mutation audit of `bounds.py`/`second.py`; did not report this
  heading/count mismatch.

Delta: this record enumerates both scripts' pair sets and recomputes every
2^40-signature level; none of the prior records reports the 240-versus-222 mismatch
or the shifted minima.

## Follow-ups (exactly two)

1. **Does bounds.py reject 192- and 256-bit (tau,grind) pairs when it fixes lambda to
   128?** `bounds.py` L121–126 always passes `lam=128`, `ell=640/960`, `t_open=128`
   to `ParamSet`; a caller supplying `(16,12)`, `(24,8)`, `(22,6)` or `(33,8)` would
   get a valid-looking 128-bit row rather than a rejection. This is a validation
   question about unsupported inputs, not a claim that `bounds.py` has a six-set
   table.
2. **Does crt.py's fixed 128-bit field make its tables wrong for 192/256-bit
   (tau,grind) pairs?** `crt.py` L2 says "for any parameters", but L18 fixes
   `FIELD = 1 << 128 | 0x87` and L116 solves for 127 gates. For `(16,12)`,
   `gate_count` returns 312; for `(24,8)`, `(22,6)`, `(33,8)`, `tree_moduli` returns
   `None`. Whether the higher sets need a different field width/gate count is left
   open.

## Stop point

Read-only source inspection plus the Python replication above. No contributor C,
Lean or generated CRT table was compiled or executed. The note 000006 dependency was
read as supplied, not proof-audited. The finding's numeric comparison is limited to
the 2^40-signature rows printed by `bounds.py`; other signature counts and other
scripts were not exhaustively re-evaluated.


## Script recheck_bounds_sets.py

```python
#!/usr/bin/env python3
"""Recheck the 'all the FAEST sets compare.py searches' row in scripts/bounds/bounds.py.

Enumerates (tau, grind) exactly as bounds.py L282 and compare.py L150-153 do,
and recomputes the 2^40-signature levels at the pinned files' fixed lambda=128.
"""
import math, sys, time
from math import ceil, exp, expm1, lgamma, log, log1p, sqrt, log2

ROOT = "pins/anthropics--crypto-notes-a9d52cd52f439085d5bcb306a8c318cd258878e9/notes"
sys.path.insert(0, ROOT + "/000006-faest/faest-v3-security/python/bounds")
sys.path.insert(0, ROOT + "/000011-bitcoin-upgrade/scripts/faest")
import parameters, qrom, rom, specification
from crt import gate_count, tree_moduli
import mpmath

N = 2.0**128
DEGREE = 7
H = 45; K = 10; A = 13

def search(q, quantum):
    return (4 * q * q if quantum else q) / N

def bits(bound):
    lo, hi = 0.0, 130.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if bound(2.0**mid) < 1 else (lo, mid)
    return lo

def leaves(tau, grind):
    k, larger = divmod(128 - grind, tau)
    return (tau + larger) * 2**k

def path(tau, grind, em):
    return ceil(log2(leaves(tau, grind))) - 1 + (1 if em else 2)

def per_signature(tau, grind, em=False):
    return 2 * (3 + (tau + 1) * path(tau, grind, em))

def param_set(tau, grind, em):
    return parameters.ParamSet("EM" * em, 128, 640 if em else 960, tau, grind, 128, gate_count(tau, grind))

def faest(tau, grind, em=False, repaired=False, charged=False, by_iv=False, tree=True, prf=True):
    GATES, signer = gate_count(tau, grind), param_set(tau, grind, em).W
    def at(sigs, quantum):
        def bound(q):
            prp, rounds = search(q, quantum) + charged * sigs * signer / N, DEGREE + (0 if em else tau)
            inject = ((q**3 if quantum else q * q) / N**2 + leaves(tau, grind) / N) * em
            if quantum:
                total = q + (tau + 4) * sigs
                sound = 10 * (tau + 1) * total**3 / N**2 + 10 * rounds * total**2 / N + inject
                program = (
                    2 * sigs * q * q / N
                    + 24 * GATES * sqrt(q + GATES * sigs)
                    + 3 * sigs * sqrt(128 * GATES * q)
                ) / N
                if by_iv:
                    program += 3 * sigs * sqrt((q + sigs) / N)
                else:
                    program += 6 * sigs * sqrt((path(tau, grind, em) + 1) * prp + 3 * sqrt(q) / N + q / N**2)
            else:
                sound = 2 * q * q / N**2 + rounds * q / N + q * inject
                program = (260 * sigs * q + q * q + (2 * tau + 3) * sigs**2) / N**2 + 16 * q / N
            program += 2 * sigs / N + 512 * GATES * sigs**2 / N**2
            key_only = 4 * (sound + 4 / 3 * prp)
            if repaired and quantum:
                key_only *= 2.01 * 130
                program += 20 * (q + sigs + 3) ** 3 / N**2
                program += 20 * sigs * (q + 2) ** 2 / N**3 / 2**64
            elif repaired:
                key_only += 4 * 4 / 3 * 6 * prp
                program -= 16 * q / N
            return 2 * key_only + sigs * (tree * (per_signature(tau, grind, em) - 2) + prf * 2) * prp + program
        return bound
    return at

def note_000006(tau, grind, em=False, hiding="A2", messages="repeated", test_cost=1):
    p = param_set(tau, grind, em)
    def at(sigs, quantum):
        sigs = parameters.mpf(sigs)
        if quantum:
            return lambda q: qrom.bound(p, parameters.mpf(q), sigs, messages, prp=hiding == "PRP", test_cost=test_cost)
        return lambda q: rom.bound(p, parameters.mpf(q), sigs, "A0", hiding)
    return at

def level(scheme, keys, sigs, quantum):
    bound = scheme(sigs, quantum)
    return bits(lambda q: keys * bound(q))

def main():
    pairs = [(t, g) for t in range(8, 27) for g in range(1, 24) if tree_moduli(t, g)]
    cut = leaves(8, 16)
    compared = [p for p in pairs if leaves(*p) <= cut]
    excluded = sorted(set(pairs) - set(compared), key=lambda p: (leaves(*p), p))
    print(f"bounds.py L282 tree_moduli pairs: {len(pairs)}")
    print(f"compare.py L150-153 leaves <= {cut}: {len(compared)}")
    print(f"excluded: {len(excluded)}: {excluded}")
    assert len(pairs) == 240 and len(compared) == 222 and len(excluded) == 18

    # Check all side conditions and recompute levels for every pair.
    overall = {}
    for em in (False, True):
        for tau, grind in pairs:
            p = param_set(tau, grind, em)
            assert (tau + 1) * 2 ** max(p.d) < 2**31 and p.L + tau < 2**31 and p.ell + 6 <= 2**12
            assert all((2 if em else 3) * 2**d != 2 * tau for d in p.d)
            assert specification.rho_cma_exponent(p, 2**64) < log(2)
        for name, scheme in (("specification", faest), ("note 000006, multi-key", note_000006)):
            t0 = time.time()
            vals = {}
            for idx, (tau, grind) in enumerate(pairs):
                vals[(tau, grind)] = [level(scheme(tau, grind, em), 1, 2.0**40, b) for b in (False, True)]
                if (idx + 1) % 40 == 0:
                    print(f"  progress em={em} {name}: {idx+1}/{len(pairs)} ({time.time()-t0:.1f}s)", flush=True)
            allv = [v for xy in vals.values() for v in xy]
            cmpv = [v for k, xy in vals.items() if k in set(compared) for v in xy]
            print(f"em={em} {name}:")
            print(f"  all 240: {min(allv):.1f} to {max(allv):.1f}")
            print(f"  cmp 222: {min(cmpv):.1f} to {max(cmpv):.1f}")
            # per quantum/classical too
            for qi, lab in enumerate(("classical", "quantum")):
                a = [xy[qi] for xy in vals.values()]
                c = [xy[qi] for k, xy in vals.items() if k in set(compared)]
                ex = [vals[k][qi] for k in excluded]
                print(f"  {lab}: all {min(a):.1f}..{max(a):.1f}; cmp {min(c):.1f}..{max(c):.1f}; excluded {min(ex):.1f}..{max(ex):.1f}")
            overall[(em, name)] = (vals, compared, excluded)
    print("DONE", time.time())

if __name__ == "__main__":
    main()
```
