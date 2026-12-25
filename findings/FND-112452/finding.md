---
id: "FND-112452"
type: "finding"
title: "Explicit -k in GMP-ECM bestD errors when k < j instead of truncating B2"
summary: "GRV-072232 (L5, L25, L47) falsely claims explicit -k < j in GMP-ECM bestd.c silently truncates B2_eff below requested B2. In upstream bestd.c, L217-219 only accepts candidates with j <= k; if no -maxmem-permitted candidate fits, L222-231 returns ECM_ERROR instead of truncating Stage 2."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-925234"
lease: "LSE-123142"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: audit-record discrepancy in merged graveyard record GRV-072232 regarding upstream GMP-ECM Stage-2 block selection. While GRV-072232 accurately notes that -maxmem shifts the selected (d1, d2, dF) grid and boundary rounding and that explicit -k > j expands B2_eff, its claim that explicit -k < j silently truncates Stage-2 prime coverage below requested B2 is false."
claim: "GRV-072232 (L5, L25, L47) asserts that in GMP-ECM bestd.c, explicit -k overrides the auto-computed block count j unconditionally at L255-258 and that when -k < j (for example under tight -maxmem that shrinks dF), B2_eff shrinks below the requested B2, silently truncating Stage-2 prime coverage. Inspection of upstream GMP-ECM bestd.c (zimmerma/ecm, 312 lines) refutes that truncation claim. Inside the candidate loop, L215 computes the required block count j = ceil(roots / dF), and L217-219 breaks only when (k != ECM_DEFAULT_K && mpz_cmp_ui(j, k) <= 0) or (k == ECM_DEFAULT_K && mpz_cmp_ui(j, (po2) ? 6 : 2) <= 0). If the loop exhausts all -maxmem-permitted candidates (i == maxN at L222) while k != ECM_DEFAULT_K (L224), bestD prints 'Error: too large step 2 bound, increase -k\\n' (L228), sets r = ECM_ERROR (L229), and jumps to clear_and_exit (L230), never reaching L255-303. Consequently, L255-258 is only ever reached with j <= k when explicit -k is set — as the upstream comment at L256 states ('Since j may be smaller than k, this may increase the B2 limit'). Tight -maxmem and explicit -k > j can shift or expand B2_eff, but an insufficient explicit -k fails hard with ECM_ERROR rather than silently truncating Stage-2 coverage below B2."
targets:
  - "GRV-072232"
  - "SPC-nist-sp800-186-p521"
assumptions:
  - "Context pin PIN-EXT-ext-aws-lc-p521 crypto/fipsmodule/ec/p521.c:1-30 (blob de08f4e0f93c86e37b804bd96749efac50917b8f) matches GRV-072232's own P-521 anchor pin."
  - "Upstream GMP-ECM bestd.c (312 lines, zimmerma/ecm master) was inspected statically without compiling or executing external code."
evidence: "Static inspection of graveyard/GRV-072232.md (L5, L25, L47) against upstream GMP-ECM bestd.c (312 lines): (1) L215 computes required block count j via mpz_cdiv_q_ui(j, j, dF); (2) L217-219 breaks out of the candidate loop for explicit -k only when mpz_cmp_ui(j, k) <= 0; (3) L222-231 handles i == maxN with k != ECM_DEFAULT_K by emitting 'Error: too large step 2 bound, increase -k\\n', setting r = ECM_ERROR, and jumping to clear_and_exit (L305-311); (4) L255-258 ('if (k == ECM_DEFAULT_K) k = mpz_get_ui(j);') is therefore reachable with explicit -k only when j <= k, so explicit -k can expand B2_eff when k > j but cannot silently shrink B2_eff below requested B2."
finder_confidence: 0.99
prior_art: "Corrects GRV-072232 (answering TASK-924948), preserving its accurate description of -maxmem grid/rounding shifts and explicit -k > j expansion while refuting its claim that explicit -k < j silently truncates Stage-2 B2_eff below requested B2."
pins:
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/p521.c"
    blob: "de08f4e0f93c86e37b804bd96749efac50917b8f"
    lines: "1-30"
    symbol: "p521"
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "Upstream GMP-ECM bestd.c L217-219 requires j <= k for explicit -k and L222-231 returns ECM_ERROR ('too large step 2 bound, increase -k') when no candidate satisfies j <= k, preventing silent B2_eff truncation at L255-303."
    result: "supports"
    limitations: "Static inspection of upstream GMP-ECM bestd.c (unpinned external tool referenced by GRV-072232); pinned anchor points to GRV-072232's P-521 subject pin."
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-072232"
    note: "Cross-check refuting GRV-072232's claim (L5, L25, L47) that explicit -k < j silently truncates Stage-2 B2_eff below requested B2."
follow_ups: []
---

## What the text says

A prior audit note analyzes how GMP-ECM's `-maxmem` and explicit `-k` flags affect effective Stage-2 bounds in `bestD`. After noting that `-maxmem` changes the chosen `(d1, d2, dF)` grid and boundary rounding, it claims that explicit `-k` overrides the required block count `j` unconditionally and that setting `-k < j` silently shrinks `B2_eff` below the requested `B2`, truncating Stage-2 prime coverage.

## The issue

Explicit `-k < j` cannot reach the block-count assignment or silently truncate Stage 2. In `bestd.c`, the candidate-selection loop only accepts a `(d1, d2, dF)` configuration when the required block count satisfies `j <= k`. If no `-maxmem`-permitted entry satisfies `j <= k`, `bestD` prints `"Error: too large step 2 bound, increase -k"`, sets `r = ECM_ERROR`, and exits immediately without computing `B2_eff`. Thus explicit `-k` can expand `B2_eff` when `k > j`, but an insufficient `-k` fails with a hard error rather than silently dropping primes below `B2`.

## Does it matter

Yes for audit-manifest accuracy. Warning operators about silent Stage-2 truncation from insufficient `-k` misstates GMP-ECM's failure mode: insufficient `-k` aborts loudly with `ECM_ERROR`, whereas the real coverage-variation effect is boundary-rounding shift from `-maxmem` or expansion from `-k > j`.

## What would fix it

Revise the audit note to remove the silent-truncation claim for `-k < j` and state accurately that `bestD` enforces `j <= k` in its candidate loop and returns `ECM_ERROR` when no fitting configuration exists, while keeping the accurate description of `-maxmem` rounding shifts and `-k > j` expansion.

## Words I introduce

None.

## Technical details

Cross-check for `TASK-925234` (`MIS-002309`) against `GRV-072232` on `SPC-nist-sp800-186-p521`, verifying upstream GMP-ECM `bestd.c` (`zimmerma/ecm`, 312 lines).

1. **Confirmed parts of `GRV-072232`**:
   - Tightening `-maxmem` caps candidate table entries and changes `(d1, d2, dF)`, shifting `i0`, `i1`, and the rounded upper bound `B2' = (i1 - d2 + 1) * d1 + d2 - 1` (`bestd.c:192-199, 298-303`).
   - When explicit `-k > j`, keeping `k` at `L255-258` increases `B2'` above the requested `B2`.
2. **Refuted silent-truncation claim (`GRV-072232` `L5`, `L25`, `L47`)**:
   - `bestd.c:215`: `mpz_cdiv_q_ui (j, j, dF);` computes required blocks `j`.
   - `bestd.c:217-219`: `if ((k != ECM_DEFAULT_K && mpz_cmp_ui (j, k) <= 0) || (k == ECM_DEFAULT_K && mpz_cmp_ui (j, (po2) ? 6 : 2) <= 0)) break;` — explicit `-k` only breaks out of the loop when `j <= k`.
   - `bestd.c:222-231`: if `i == maxN` and `k != ECM_DEFAULT_K`, `bestD` calls `outputf (OUTPUT_ERROR, "Error: too large step 2 bound, increase -k\n");`, sets `r = ECM_ERROR;`, and executes `goto clear_and_exit;` (`L305-311`).
   - `bestd.c:255-258`: `if (k == ECM_DEFAULT_K) k = mpz_get_ui (j);` is therefore only ever reached with `j <= k` when explicit `-k` is set (matching the upstream comment at `L256`: `"Since j may be smaller than k, this may increase the B2 limit"`). Silent truncation of `B2_eff` below requested `B2` from `-k < j` does not occur.
