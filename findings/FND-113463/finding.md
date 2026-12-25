---
id: "FND-113463"
type: "finding"
title: "Inclusion-exclusion over disjoint twist-cofactor events undercounts expected hits"
summary: "GRV-061893 applies inclusion-exclusion to n_twist = h*q (q prime, h in {1,3,5,7}), which are strictly disjoint on the 521-bit Hasse interval. The disjoint sum raises the factor from 54/35 to 176/105, probability from 0.00854 to 0.009283, and expected count over 86,400 curves from 738 to 802."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "independent verification and refutation check"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-925360"
lease: "LSE-124326"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete mathematical discrepancy in merged null-result record GRV-061893 (answering TASK-076216). A reader or follow-up investigator relying on GRV-061893 calibrates twist-cofactor expectations against probability 0.00854 and 738 +/- 27 (calling 680-800 unremarkable), when the disjoint sum in its own random-odd-integer model gives 0.009283 and 802.05 +/- 28.32 (2.35 of GRV-061893's own Poisson SDs higher and outside its 680-800 band). NIST P-521 parameters and Bitcoin verification remain unaffected."
claim: "GRV-061893 (lines 5-6, 42-52, 60-64, and 72-73) estimates the fraction of 86,400 first-hit prime-order 521-bit curves with odd twist order n_twist = h*q (q prime, h in {1,3,5,7}) by applying inclusion-exclusion over alleged overlaps h = 15, 21, 35, 105: factor 1 + (1/3+1/5+1/7) - (1/15+1/21+1/35) + 1/105 = 54/35 = 1.542857, probability 0.008545, expected count 738.25 +/- 27.17 (unremarkable band 680-800). However, by unique prime factorization, two events n_twist = h*q and n_twist = h'*q' with prime q, q' and distinct h, h' in {1,3,5,7} can coincide only at n_twist in {15, 21, 35} (and never at 105 = 3*5*7, which has three prime factors). On the NIST P-521 field p = 2^521 - 1 pinned in doc/p2mr-pqc.md:167-178 (blob 3b020bd7), Hasse's theorem bounds n_twist >= p + 1 - floor(2*sqrt(p)) > 2^520 >> 35, so the four events are strictly pairwise disjoint. Under GRV-061893's own random-odd-integer model 2/(h*ln(2^521)), the exact disjoint factor is 1 + 1/3 + 1/5 + 1/7 = 176/105 = 1.676190, giving probability 0.00928304 and expected count 802.05 +/- 28.32 (or 0.00929792 and 803.34 +/- 28.34 using ln(2^521/h)); GRV-061893 understates the expectation by 2/15 of the base rate (63.80 curves, 7.95% low, 2.35 of its own Poisson SDs)."
targets:
  - "GRV-061893"
  - "SPC-nist-sp800-186-p521"
assumptions:
  - "NIST P-521 field size p = 2^521 - 1 and prime curve order n are pinned in PIN-R4-net-node doc/p2mr-pqc.md:167-178 (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea, commit d8b78453361927175ce9c3c4465bd9294659f26a)."
  - "Evaluation uses GRV-061893's own random-odd-integer prime-density model Pr[n_twist = h*q, q prime] = 2/(h*ln(2^521)) (and cross-checks with refined denominator ln(2^521/h)); exact empirical curve counts over [870998400, 871084799] still require 86,400 point counts."
  - "No repository or contributor code was executed; all derivations and prime-sieve benchmarks ran in clean-room stdlib python3 -I."
evidence: "Two independent clean-room python3 -I verifications agree: (1) Exact rational arithmetic (fractions.Fraction) plus 60-digit Decimal evaluation proves E_1, E_3, E_5, E_7 are strictly pairwise disjoint for all integers > 35 (Hasse lower bound on F_{2^521-1} exceeds 2^520), yielding exact factor 176/105 = 1.676190476 vs GRV-061893's 54/35 = 1.542857143 (difference 2/15, 7.9545% understatement), probability 0.009283039 vs 0.008544616, and expected count 802.0546 +/- 28.32 vs 738.2548 +/- 27.17 (delta = 63.80 = 2.35 GRV SDs; refined ln(2^521/h) gives 0.009297917 and 803.3400 +/- 28.34); (2) Direct exhaustive prime-sieve enumeration across 1,000,000 odd integers in [10,000,000, 12,000,000) confirms 0 pairwise overlaps (sum = union = 214,905 hits: h=1: 123,481; h=3: 44,027; h=5: 27,369; h=7: 20,028) and matches the disjoint PNT sum within -0.01% (214,877.0) while GRV-061893's inclusion-exclusion formula undercounts by -11.44% (190,318.7)."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-061893 (answering TASK-076216; cites GRV-049599). Checked upstream/main findings/ (git grep GRV-061893: 0 matches) and MCP duplicate_check (duplicate: false; 0 findings target GRV-061893)."
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-178"
    symbol: "Schnorr signatures over P-521 (field size p = 2^521 - 1, order n)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L178"
evidence_receipts:
  - claim: "doc/p2mr-pqc.md (3b020bd7 L167-178) fixes P-521 field size p = 2^521 - 1, giving Hasse lower bound n_twist >= p + 1 - floor(2*sqrt(p)) > 2^520 >> 35."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection of pinned commit d8b78453361927175ce9c3c4465bd9294659f26a."
  - claim: "Dual python3 -I verifications (exact Fraction/60-digit Decimal derivation and 1,000,000-odd-integer exhaustive sieve) prove E_1, E_3, E_5, E_7 are disjoint and yield factor 176/105, Pr = 0.009283, E = 802.05 +/- 28.32 (refined 803.34) vs GRV-061893's 54/35, 0.008545, 738.25 +/- 27.17."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Exact arithmetic and finite-interval prime sieve in stdlib python3 -I; exact empirical curve counts across 86,400 timestamps still require point counting."
links:
  - type: "cites"
    target: "GRV-061893"
    note: "Corrects GRV-061893's invalid inclusion-exclusion subtraction over disjoint prime-cofactor twist events h in {1,3,5,7}."
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
    note: "NIST P-521 twist-cofactor density heuristic over F_{2^521-1}; curve parameters and Bitcoin verification are unaffected."
follow_ups: []
---

## What the text says

A merged null-result record (lines 5–6, 42–52, 60–64, and 72–73) estimates how many of `86,400` first-hit prime-order 521-bit curves have odd twist order `n_twist = h * q` with `q` prime and `h in {1, 3, 5, 7}`. Treating `h = 15, 21, 35, 105` as overlaps among `h = 3, 5, 7`, it applies inclusion-exclusion to get factor `1.543`, probability `0.00854`, and expected count `738 +/- 27` (calling `680–800` unremarkable).

## The issue

This discrepancy is in the analysis record, not in NIST P-521 or `doc/p2mr-pqc.md` (lines 167–178). By unique prime factorization, two events `n_twist = h * q` and `n_twist = h' * q'` with prime `q, q'` and distinct `h, h' in {1, 3, 5, 7}` can coincide only at `n_twist in {15, 21, 35}` (and never at `105 = 3 * 5 * 7`). On `F_{2^521 - 1}`, Hasse's bound gives `n_twist > 2^520`, so the four events are strictly disjoint. Summing them without fictitious overlaps gives factor `176/105` (`1.676`), probability `0.009283`, and expected count `802.05 +/- 28.32` (refined `803.34`), undercounted by `63.80` curves (`7.95%`).

## Does it matter

NIST P-521 parameters and Bitcoin verification are unaffected. However, a reader or follow-up researcher testing sampled point counts against the record's `0.00854` rate and `680–800` band sees the true model expectation (`802.05`) fall outside the stated unremarkable range (`2.35` Poisson standard deviations above `738`).

## What would fix it

Replace the inclusion-exclusion factor `54/35` (`1.543`), probability `0.00854`, expected count `738 +/- 27`, and `0.00854` follow-up benchmark with the disjoint sum `176/105` (`1.676`), probability `0.009283` (refined `0.009298`), and expected count `802 +/- 28.3` (`803.3 +/- 28.3` with `ln(2^521 / h)`).

## Words I introduce

None.

---

## Detailed technical analysis

### 1. Exact statements in `graveyard/GRV-061893.md`

- **Lines 5–6 (`title`, `summary`):** *"~738 of 86400 first-hit curves expected with prime or h_twist<=8 twist"* / *"probability (2/ln 2^521)*1.543=0.00854 after inclusion-exclusion, expected 738 +/- 27 (Poisson) of 86400 first-hit curves."*
- **Lines 41–52 (`where_it_broke`):** *"For a random odd 521-bit integer, Pr[= h*q, q prime] is about 2/(h ln 2^521) = 0.005538/h. The h = 1 event is disjoint from h >= 3 at this size; overlaps among h = 3,5,7 are the h = 15,21,35,105 cases, so inclusion-exclusion gives factor 1 + (1/3+1/5+1/7) - (1/15+1/21+1/35) + 1/105 = 1.543, probability 0.00854 per first-hit curve (prime twist alone: 0.005538, expected 478). Over 86400 curves the expectation is 738, Poisson standard deviation 27, so a realized count in roughly 680-800 is unremarkable."*
- **Lines 60–64 (`reusable_parts`) and 72–73 (`follow_ups[0]`):** Repeats `0.00854` and `738 +/- 27`, and asks follow-up work to test sampled curves against `0.00854`.

### 2. Why `E_1, E_3, E_5, E_7` are strictly disjoint on `F_{2^521 - 1}`

Let `E_h = { n_twist = h * q : q prime }` for `h in {1, 3, 5, 7}`:
- Suppose `n_twist in E_h cap E_{h'}` with `h < h'` in `{1, 3, 5, 7}`. Then `h * q = h' * q'` with `q, q'` prime and `gcd(h, h') = 1`.
- If `h = 1`, then `q = h' * q'` is composite (`h' >= 3, q' >= 2`), contradicting primality of `q`.
- If `h > 1`, both `h` and `h'` are distinct primes in `{3, 5, 7}`. Unique prime factorization forces `q' = h` and `q = h'`, so `n_twist = h * h' in {15, 21, 35}`.
- Note also that `105 = 3 * 5 * 7` has three prime factors and can never lie in any `E_h` (`h in {1, 3, 5, 7}`).
- Over `F_p` with `p = 2^521 - 1` (`doc/p2mr-pqc.md:169`, blob `3b020bd70810c933a4b8315e2915e1bd0ffa10ea`), Hasse's theorem gives `n_twist = 2(p + 1) - n >= p + 1 - floor(2 * sqrt(p)) > 2^520 >> 35`.
- Hence `E_1, E_3, E_5, E_7` are pairwise disjoint; `GRV-061893` conflated the composite divisibility events `{h | n_twist}` (which do overlap at `lcm(h, h') in {15, 21, 35, 105}`) with the prime-quotient events `{n_twist = h * q, q prime}` (which do not).

### 3. Dual independent clean-room verification (`python3 -I`)

1. **Method 1 — Exact rational (`fractions.Fraction`) + 60-digit `Decimal` arithmetic:**
   - Interval width: `W = 871084799 - 870998400 + 1 = 86,400`.
   - Exact disjoint multiplier: `1 + 1/3 + 1/5 + 1/7 = 176/105 = 1.676190476190...`
   - `GRV-061893` erroneous inclusion-exclusion multiplier: `1 + (1/3 + 1/5 + 1/7) - (1/15 + 1/21 + 1/35) + 1/105 = 54/35 = 1.542857142857...`
   - Exact subtracted error: `176/105 - 54/35 = 14/105 = 2/15 = 0.133333333333...` (`7.954545%` relative understatement).
   - Base prime-twist probability `2 / ln(2^521) = 0.005538176740` (expected prime twists `478.4985`).
   - Under `GRV-061893`'s `2 / (h * ln(2^521))` model:
     - **Correct disjoint sum:** `Pr = 0.009283039108`, `E = 802.054579`, Poisson SD `28.3206` (`~802 +/- 28.3`).
     - **`GRV-061893` inclusion-exclusion:** `Pr = 0.008544615542`, `E = 738.254783`, Poisson SD `27.1708` (`~738 +/- 27.2`).
     - **Discrepancy:** `63.7998` curves (`2.3481` of `GRV-061893`'s own Poisson SDs above `738.25`), putting `802.05` outside `GRV-061893`'s `680–800` unremarkable band.
   - Using the slightly sharper PNT denominator `sum_{h in {1,3,5,7}} 2 / (h * ln(2^521 / h))`: `Pr = 0.009297916935`, `E = 803.340023 +/- 28.3433`.
   - Confirmed side check: `2(p + 1) = 2^522` has exact residues `(1, 4, 1)` modulo `(3, 5, 7)` as noted in `GRV-061893:55-56`, and exact empirical counts over `[870998400, 871084799]` still require point counting.

2. **Method 2 — Direct exhaustive prime-sieve verification over `1,000,000` odd integers in `[10,000,000, 12,000,000)`:**
   - Exact counts by `h`: `h=1: 123,481`, `h=3: 44,027`, `h=5: 27,369`, `h=7: 20,028`.
   - Sum of individual event counts = `214,905`; size of union = `214,905`; pairwise overlaps = `0`.
   - Observed rate = `0.214905` (`214,905` hits).
   - Disjoint exact PNT prediction (`sum 2/(h*ln(mid/h))`) = `0.214877` (`214,877.0` hits, relative error `-0.01%`).
   - `GRV-061893`-style inclusion-exclusion formula = `0.190319` (`190,318.7` hits, relative error `-11.44%`), directly confirming the systematic downward bias caused by subtracting nonexistent intersections.
