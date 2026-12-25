---
id: "FND-123478"
type: "finding"
title: "Null-result record says both operands of the re-blinding cmov are normalized; the destination is not"
summary: "A merged null-result record says the re-blinding conditional move in p521_ecmult_gen_blind loses no bookkeeping because both its operands are normalized. At 5576d1da the destination f comes from p521_fe_set_bytes_mod, which marks it not normalized, so the merged result is marked not normalized."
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
task: "TASK-103324"
lease: "LSE-136190"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The code behaves safely; the record presents the re-blinding site as the one place where the merge keeps the normalized mark, which is false and would mislead a reader tracking VERIFY metadata."
finder_confidence: 0.96
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-081544 (where_it_broke and body) states that the re-blinding site 'loses nothing at all, because both of its operands are normalized and the merge therefore keeps the mark'. At 5576d1da, p521_ecmult_gen_blind sets f with p521_fe_set_bytes_mod (ecmult_gen_impl.h L150), whose wrapper sets magnitude 1 and normalized 0 (field_impl.h L168-171), and then calls p521_fe_cmov(&f, &p521_fe_one, ...) (L151). The cmov wrapper keeps r's normalized flag only when a is normalized (field_impl.h L286), so the result stays marked not normalized whatever the flag, even when it holds the canonical value one."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "The magnitude and normalized fields exist only in VERIFY builds; the finding concerns that bookkeeping, as the record does."
evidence: "ecmult_gen_impl.h (blob 4aff7f1c) L150 p521_fe_set_bytes_mod(&f, blind_out); L151 p521_fe_cmov(&f, &p521_fe_one, p521_fe_normalizes_to_zero(&f)); L152 proj_blind = f. field_impl.h (blob 9f6f1c1b) L168-171 set_bytes_mod wrapper: r->magnitude = 1; r->normalized = 0; L280-288 cmov wrapper: magnitude = max(r, a) (L285), if (!a->normalized) r->normalized = 0 (L286), i.e. r keeps its own flag when a is normalized."
prior_art: "Checked git grep over findings and graveyard for the record ID, PRs, and MCP duplicate_check (no duplicate; nearest unrelated at 0.32). No finding cites the record or names the re-blinding cmov's normalized flag. FND-108311 concerns normalizes_to_zero selectors of cmov in group addition, not this bookkeeping."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "165-172"
    symbol: "p521_fe_set_bytes_mod wrapper"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L165-L172"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "280-288"
    symbol: "p521_fe_cmov wrapper"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L280-L288"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "148-152"
    symbol: "p521_ecmult_gen_blind projective blind"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L148-L152"
evidence_receipts:
  - claim: "The set_bytes_mod wrapper marks its output magnitude 1 and normalized 0."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The cmov wrapper sets magnitude to the larger of the two and clears normalized when a is not normalized; otherwise r keeps its own flag, independent of the selector."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "At the re-blinding site the destination f comes from set_bytes_mod and the source is p521_fe_one, so the result is marked not normalized for either value of the selector."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Combines the two wrapper rules with the call order at L150-151."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "FND-108311"
    note: "Concerns p521_fe_normalizes_to_zero results used as cmov selectors in group addition; this finding concerns the VERIFY bookkeeping of the cmov at the re-blinding site, whose selector is also a normalizes_to_zero result."
  - type: "cites"
    target: "GRV-081544"
    note: "The record whose description of the re-blinding cmov this finding corrects."
follow_ups:
  - title: "Does any VERIFY check after p521_ecmult_gen_blind require proj_blind to be marked normalized?"
    question: "After p521/src/ecmult_gen_impl.h L150-152 the projective blind proj_blind is marked magnitude 1, not normalized, even when the conditional move set it to one. Its consumers include p521_gej_rescale (ecmult_gen_impl.h L96). Does any consumer of proj_blind in VERIFY builds check normalized, or only magnitude, so that the under-claimed mark can never trigger a false VERIFY failure?"
    why: "The mark is conservative today; a later consumer that asserted normalized would fail in VERIFY builds only on this path, which tests may not reach."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do p521_fe_storage_cmov and backend cmovs merge VERIFY metadata independently of the selector, like p521_fe_cmov?"
    question: "p521_fe_cmov (p521/src/field_impl.h L280-288) merges VERIFY metadata as magnitude = max and normalized = r.normalized AND a.normalized, independently of the flag. Do p521_fe_storage_cmov and any backend-specific conditional moves follow the same flag-independent rule in both field layouts, so that no VERIFY metadata depends on a secret selector?"
    why: "The rule keeps the selector out of the bookkeeping. A conditional move that set metadata from the flag would make VERIFY builds branch on a secret, which the record this corrects relies on not happening."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record about how the field conditional move merges its debug bookkeeping says that at the re-blinding step of the generator-multiplication context, the merge loses nothing because both inputs to the move are marked normalized.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. At that step the destination value is produced from random bytes by the byte-loading function, whose wrapper marks it as not normalized. The conditional move then keeps that mark, because it can only clear the normalized flag, never set it. So the result is marked not normalized whichever value is selected, even when it is exactly one.

## Does it matter

The library is safe: the mark is conservative, and the value is only used where magnitude matters. The record presents this site as the one where the merge keeps the normalized mark, which is the opposite of what happens.

## What would fix it

State that the destination is marked not normalized after loading, so the merged result at the re-blinding step is marked not normalized for either selector value.

## Words I introduce

None.

## Detailed write-up

### The task question

The task asks whether the `p521_fe_cmov` wrapper updates magnitude and normalized state across both flag paths. At
5576d1da (`p521/src/field_impl.h`, blob `9f6f1c1b`, L280-288) the wrapper calls `p521_fe_impl_cmov` and then, independently
of `flag`, sets `r->magnitude` to the larger of the two magnitudes (L285) and clears `r->normalized` if `a` is not
normalized (L286). The result's metadata is therefore a bound valid for either outcome, and it does not depend on the
selector. It never sets `normalized` to 1, so `r` keeps its own mark when `a` is normalized.

### What the record states

GRV-081544, `where_it_broke`: "The site whose selector comes from data rather than a loop index, the re-blinding, loses
nothing at all, because both of its operands are normalized and the merge therefore keeps the mark." The body repeats
"both operands are normalized, so the merge keeps the mark".

### What the source shows

- `p521/src/ecmult_gen_impl.h` (blob `4aff7f1c`) L150: `p521_fe_set_bytes_mod(&f, blind_out);` L151:
  `p521_fe_cmov(&f, &p521_fe_one, p521_fe_normalizes_to_zero(&f));` L152: `ecmult_gen_ctx->proj_blind = f;`.
- `field_impl.h` L168-171: the `p521_fe_set_bytes_mod` wrapper sets `r->magnitude = 1; r->normalized = 0;`.
- So `f` enters the move marked not normalized; `p521_fe_one` is normalized; by L286 the result keeps `f`'s mark, 0.

The record's main conclusion, that the merge keeps the secret selector out of the bookkeeping, is not affected.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) found the statement while auditing merged
records. I re-read the two wrappers and the call order myself. No upstream or contributor code was run.
