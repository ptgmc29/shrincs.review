---
id: "FND-126070"
type: "finding"
title: "Record says the table rescale never reads zr[0] and has four callers; it does at length 1, and there are five"
summary: "A merged null-result record says p521_ge_impl_table_set_globalz never reads zr[0] and lists four callers, all in ecmult_impl.h. At 5576d1da it copies zr[0] into zs when len == 1 (group_impl.h L247-251; len is 1 in the P521_WINDOW_A=2 build), and ecmult_const_impl.h L82 is a fifth caller."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-100004"
lease: "LSE-139650"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly mislead a reader. The record's title rests on 'never reads zr[0]', which fails for a supported window size, and its caller list omits the constant-time multiplication. Its conclusion (the magnitudes fed to p521_fe_mul stay within 8) is unaffected: the zr[0] copy is not used and the fifth caller has the same producer."
finder_confidence: 0.98
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-083180 says in its title that p521_ge_table_set_globalz 'never reads zr[0]', in its body 'p521_ge_impl_table_set_globalz never reads zr[0] (group_impl.h L243-259)' and 'zr[0] = d.z is dead', and lists 'Call sites of p521_ge_table_set_globalz at this commit (grep over the fetched tree): ecmult_impl.h L211, L440, L453, L607'. At 5576d1da the function sets i = len - 1 and zs = zr[i] (group_impl.h L247-251), so for len == 1 it reads zr[0]; ECMULT_TABLE_SIZE(w) = 1 << (w - 2) (precomputed_ecmult.h L24) is 1 for P521_WINDOW_A = 2, which ecmult_impl.h L30-31 allows. ecmult_const_impl.h L82 calls p521_ge_table_set_globalz(P521_CONST_TABLE_SIZE, pre, zr)."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
evidence: "group_impl.h (blob e4879a33) L243-260: if (len > 0) { i = len - 1; p521_fe_normalize_weak(&a[i].y); zs = zr[i]; while (i > 0) { if (i != len - 1) p521_fe_mul(&zs, &zs, &zr[i]); i--; p521_ge_set_ge_zinv(&a[i], &a[i], &zs); } }. L262-268: the VERIFY loop checks zr[i] only for i > 0. precomputed_ecmult.h (blob f794041d) L24: #define ECMULT_TABLE_SIZE(w) (1L << ((w) - 2)). ecmult_impl.h (blob 013586ad) L28-31: P521_WINDOW_A defaults to 6 and must be between 2 and 6. git grep -n table_set_globalz -- p521/src: ecmult_const_impl.h L82; ecmult_impl.h L211, L440, L453, L607. ecmult_const_impl.h (blob 9873ecf5) L81 fills zr with p521_ecmult_odd_multiples_table, the same producer. ecmult_impl.h L73: zr[0] = d.z."
prior_art: "Checked git grep over findings and graveyard for GRV-083180 (no other record cites it), gh pr list --state all for the record ID, and MCP duplicate_check (no duplicate). GRV-080587 already states the len == 1 read of zr[0]; FND-120720 corrected the same zr[0] claim in GRV-081112, and FND-123880 corrected the same four-caller census in GRV-080587; GRV-082540 shows the VERIFY guard covers exactly the zr entries read for len >= 2. None corrects GRV-083180, which repeats both statements."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "243-276"
    symbol: "p521_ge_impl_table_set_globalz and its VERIFY wrapper"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L243-L276"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult.h"
    blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"
    lines: "24"
    symbol: "ECMULT_TABLE_SIZE(w)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult.h#L24-L24"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "28-31"
    symbol: "P521_WINDOW_A range 2..6"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L28-L31"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "81-82"
    symbol: "p521_ecmult_const: odd-multiples table and p521_ge_table_set_globalz call"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L81-L82"
evidence_receipts:
  - claim: "For len == 1 the function reads zr[0] into zs and never uses it."
    pin_index: 0
    method: "source"
    result: "contradicts"
    limitations: "Static reading of the pinned blob."
  - claim: "The table length is 1 when P521_WINDOW_A is 2, a value the build allows."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading; the window-2 build was not compiled here."
  - claim: "p521_ecmult_const is a fifth caller."
    pin_index: 3
    method: "source"
    result: "contradicts"
    limitations: "git grep over the pinned tree."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-083180"
    note: "The record whose zr[0] statement and caller list this finding corrects."
  - type: "cites"
    target: "GRV-082540"
    note: "Prior null result: the VERIFY zr guard covers exactly the entries read."
  - type: "cites"
    target: "GRV-080587"
    note: "Prior record that states the len == 1 read of zr[0]."
  - type: "cites"
    target: "FND-120720"
    note: "Prior finding correcting the same zr[0] claim in a different record."
  - type: "cites"
    target: "FND-123880"
    note: "Prior finding correcting the same four-caller census in a different record."
follow_ups:
  - title: "In the window-2 build, does any test reach the odd-multiples fallback in Schnorr verification with a one-entry table?"
    question: "p521_ecmult_verify_antipa (p521/src/ecmult_impl.h L385-) builds its tables with the Co-Z routine and falls back to p521_ecmult_odd_multiples_table plus p521_ge_table_set_globalz when that routine reports a collision (L433-455). With P521_WINDOW_A = 2 the tables have one entry, so the fallback calls set_globalz with len == 1. CI builds that window and runs check-tests (test_core, test_verify and their VERIFY builds). Does any test in that run drive the fallback path, or does every Schnorr verification take the Co-Z path?"
    why: "The one-entry case is the only one where the rescale reads zr[0], and the fallback is the only verification path that passes such a table to it. If nothing reaches it, that combination is untested in every build."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any reader other than the global-z rescale use zr[0], which the odd-multiples builder sets to the doubled z?"
    question: "p521_ecmult_odd_multiples_table (p521/src/ecmult_impl.h L66-79) writes zr[0] = d.z, the z of the doubled point, while zr[i] for i >= 1 are the z-ratios from p521_gej_add_ge_var. p521_ge_table_set_globalz reads zr[0] only for a one-entry table and then does not use it. Do any other consumers of the zr arrays filled by this builder (in ecmult_impl.h L210-213, L439-442, L452-455, L606-608 and ecmult_const_impl.h L81-82) read zr[0], and do they treat it as a ratio or as a z value?"
    why: "zr[0] follows a different convention from the other entries. A consumer that read it as a ratio would compute a wrong table entry; confirming that none does settles whether the mixed convention is safe."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record checks the magnitudes that libsecp521r1's global-z table rescale passes to field multiplication. It says the rescale never reads the first z-ratio entry, zr[0], so that entry is dead. It also lists the rescale's call sites as four, all in ecmult_impl.h.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The rescale starts from the last entry, zr[len-1] (group_impl.h, lines 247-251). When a table has one entry, that is zr[0]. Tables have one entry when the build sets the window to 2, a value the library accepts and its CI builds. Separately, the constant-time multiplication also calls the rescale (ecmult_const_impl.h, line 82), so there are five call sites.

## Does it matter

The record's magnitude conclusion still holds: with one entry the value read is never used, and the fifth caller fills its table with the same builder. But both statements the record offers as facts are wrong, and the missing caller is the constant-time path.

## What would fix it

Say the rescale reads zr[0] only for a one-entry table and does not use it there, and add the constant-time multiplication (line 82) to the call sites.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083180, `title`: "... safe in p521_ge_table_set_globalz, which never reads zr[0] and only feeds zr[i>=1] (max magnitude
6) into p521_fe_mul (bound 8)". Body: "p521_ge_impl_table_set_globalz never reads zr[0] (group_impl.h L243-259): it seeds
zs = zr[len-1] ... zr[0] = d.z is dead". Later: "Call sites of p521_ge_table_set_globalz at this commit (grep over the
fetched tree): ecmult_impl.h L211, L440, L453, L607; all consume the same producer."

### What the source has

`p521/src/group_impl.h` (blob `e4879a33`):

    if (len > 0) {
        i = len - 1;                                   /* L248 */
        p521_fe_normalize_weak(&a[i].y);
        zs = zr[i];                                    /* L251 */
        while (i > 0) { ... }                          /* L253-259 */
    }

With `len == 1`, L251 reads `zr[0]` and the loop does not run. `precomputed_ecmult.h` (blob `f794041d`) L24 defines
`ECMULT_TABLE_SIZE(w)` as `1L << ((w) - 2)`, and `ecmult_impl.h` L28-31 accepts `P521_WINDOW_A` from 2 to 6, so a
window of 2 gives one-entry tables at all four `ecmult_impl.h` callers. The repository's CI script
`p521/ci/check_fuzz_exhaustive.sh` builds and runs `check-tests` with `-DP521_WINDOW_A=2`.

`git grep -n table_set_globalz -- p521/src` also finds `ecmult_const_impl.h` (blob `9873ecf5`) L82,
`p521_ge_table_set_globalz(P521_CONST_TABLE_SIZE, pre, zr);`, right after the same producer at L81. Its table has 16
entries in normal builds (`P521_CONST_GROUP_SIZE` 5).

### The task question

The task asks why the VERIFY wrapper skips `P521_FE_VERIFY(&zr[i])` for `i == 0` (group_impl.h L262-268).

- **What the implementation reads.** For `len >= 2` it reads `zr[len-1]` as the seed and `zr[i]` for
  `1 <= i <= len-2` in the loop; it never reads `zr[0]`. For `len == 1` it copies `zr[0]` into `zs` and stops.
- **Why the skip is safe.** Every value the implementation multiplies with is checked (`i > 0`). The one unchecked
  read, at `len == 1`, is a copy that is never used. The producer also writes a valid element there
  (`ecmult_impl.h` L73, `zr[0] = d.z`), so nothing undefined is read.
- **Why skip at all.** `zr[0]` follows a different convention (a z value, not a ratio) and plays no part in the
  computation, so the guard checks exactly what is used. GRV-082540 reaches the same view for `len >= 2`.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged both statements while auditing merged
records. I read the function, the window and table-size macros, the CI script and every call site in the pinned blobs
myself. No upstream or contributor code was compiled or run.
