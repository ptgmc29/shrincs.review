---
id: "FND-123616"
type: "finding"
title: "Null-result record uses the adaptor presignature relation R = zG + T; the code's relation is R = zG + T - eP"
summary: "A merged null-result record says a valid presignature has zG = kG and R = zG + T, and concludes that z = n - t (completed s = 0) is impossible because R would be infinity. At 5576d1da z = e*sk + k, so zG = kG + eP and R = zG + T - eP; with z = n - t, R = -eP, a finite point, so the argument fails."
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
task: "TASK-096917"
lease: "LSE-136338"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete error in a merged record that can plausibly confuse an implementer. The library's checks are correct; the record states the wrong presignature equation and offers it as a reusable invariant, and its impossibility argument for s = 0 rests on that equation."
finder_confidence: 0.95
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claim: "GRV-081500 states 'A valid presignature has R=kG+T and z=esk+k, hence zG=kG and R=zG+T', concludes that with T=tG and z=n-t 'R=-tG+tG is the point at infinity', so 'no valid presignature for T=tG can simultaneously have z=n-t', and lists 'the R=zG+T presignature invariant' in reusable_parts. At 5576d1da presign computes R = kG + T (schnorrsig/main_impl.h L165) and z = e*sk + k (L179-180), so zG = kG + eP and R = zG + T - eP, which is the relation preverify checks: zG - eP == R - T (L247 via p521_schnorr_verify_equation). With z = n - t this gives R = -eP, a finite point that the infinity and R == T checks do not exclude."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "e = H(R || P || m) as computed by p521_schnorr_challenge; reaching z = n - t would additionally require R = -e*P, a hash coincidence, so this finding corrects the argument, not the practical conclusion."
evidence: "schnorrsig/main_impl.h (blob 1388b9f9) L164-166 R = k*G + T with infinity rejected; L172 rejects R == T; L178-180 e = challenge(R, P, m), z = e*sk + k; L211-248 adaptor_preverify: parse R (L225), reject z >= n (L228-231), load P and T (L232-235), compute R - T and reject infinity (L236-241), return p521_schnorr_verify_equation(R - T, P, e, z) (L247). p521_impl.h (blob 96863a2c) L857 onward: verify_equation checks z*G - e*P == R_eff."
prior_art: "Checked git grep over findings and graveyard for the record ID, PRs, and MCP duplicate_check (no duplicate; nearest unrelated at 0.19). No finding cites the record. GRV-072378 states the correct relation zG = kG + eP. GRV-082253 and GRV-081138 concern adapt at s = 0 and do not use the record's equation."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "160-182"
    symbol: "secp521r1_adaptor_presign: R = kG + T, z = e*sk + k"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L160-L182"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "211-248"
    symbol: "secp521r1_adaptor_preverify"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L211-L248"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "856-891"
    symbol: "p521_schnorr_verify_equation"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L856-L891"
evidence_receipts:
  - claim: "Presign forms R = k*G + T (L165) and z = e*sk + k (L179-180), so z*G = k*G + e*P and R = z*G + T - e*P."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Algebra on the pinned code; P = sk*G."
  - claim: "Preverify rejects a malformed R, z >= n, invalid P or T, and R == T, then accepts exactly when z*G - e*P == R - T."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "verify_equation checks z*G - e*P == R_eff, here with R_eff = R - T."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob; both the Antipa path and the fallback test the same equation."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-081500"
    note: "The record whose presignature relation and impossibility argument this finding corrects."
  - type: "cites"
    target: "GRV-072378"
    note: "States the correct relation zG = kG + eP."
  - type: "cites"
    target: "GRV-082253"
    note: "Concerns adapt when z + t = 0; does not rely on the record's relation."
follow_ups:
  - title: "Does adaptor_preverify treat R = -T (R + T at infinity) specially, or leave it to the verification equation?"
    question: "secp521r1_adaptor_preverify (p521/src/modules/schnorrsig/main_impl.h L211-248) rejects R == T because R - T is then infinity (L236-241), but it has no separate check for R == -T. For R = -T, R - T = -2T is finite and the result is decided by p521_schnorr_verify_equation. Can presign ever produce R = -T (it would need k*G = -2T), and is the behaviour for R = -T documented or tested?"
    why: "The task this answers asks about R + T at infinity; the code handles only R - T at infinity explicitly, so the other case is decided by the equation alone, which is worth stating and testing."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do the adaptor tests check the presignature relation z*G = R - T + e*P directly, independent of preverify?"
    question: "Presign in p521/src/modules/schnorrsig/main_impl.h L160-182 produces (R, z) with z*G = R - T + e*P. Do p521/src/test_verify.c or the vector tests check this relation with an independent computation (for example from the reference in p521/tools/reference.py), rather than only by calling secp521r1_adaptor_preverify on the output?"
    why: "A record has already stated this relation wrongly; a direct test of the equation would pin it independently of the function under test."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record about completing adaptor signatures states that a valid pre-signature satisfies z times the generator equals k times the generator, so that the commitment R equals z times the generator plus the adaptor point T. From this it argues that a secret t with z = n - t, which would give a completed signature value of zero, is impossible because R would be the point at infinity.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. Pre-signing computes z as the challenge times the secret key plus the nonce, so z times the generator also contains the challenge times the public key. The relation the code checks is R = z times the generator plus T minus the challenge times the public key. With z = n - t this gives R equal to minus the challenge times the public key, a valid finite point, so the impossibility argument fails.

## Does it matter

The library is correct: pre-verification checks the right equation. The record states the wrong equation and offers it as a reusable invariant, and its argument that a zero completed value cannot arise rests on it. That case is only unreachable because it would need a hash coincidence.

## What would fix it

Replace the relation with R = zG + T - eP and say that z = n - t is excluded only by the improbability of R = -eP, not by R being infinity.

## Words I introduce

None.

## Detailed write-up

### The task question

The task asks whether `adaptor_preverify` rejects R + T at infinity, z >= n, or invalid packed66 adaptor points. At
5576d1da (`p521/src/modules/schnorrsig/main_impl.h`, blob `1388b9f9`, L211-248):

- a malformed packed66 R is rejected by `p521_eckey_pubkey_parse_packed` (L225-227);
- z >= n is rejected through the overflow flag of `p521_scalar_set_b66` (L228-231);
- invalid P or T fail `secp521r1_pubkey_load` (L232-235);
- R - T at infinity, i.e. R == T, is rejected (L236-241);
- otherwise the result is `p521_schnorr_verify_equation(R - T, P, e, z)` (L247), which checks z*G - e*P == R - T.

There is no separate check for R + T at infinity (R = -T): R - T = -2T is finite and the equation decides it.

### What the record states

GRV-081500, body: "A valid presignature has `R=kG+T` and `z=esk+k`, hence `zG=kG` and `R=zG+T` ... If `T=tG` and `z=n-t`,
then `R=-tG+tG` is the point at infinity. Presigning rejects that result ... Therefore no valid presignature for `T=tG`
can simultaneously have `z=n-t`." `reusable_parts`: "the R=zG+T presignature invariant".

### What the source shows

Presign sets R = k*G + T (L165) and z = e*sk + k (L179-180). With P = sk*G, z*G = k*G + e*P, so R = z*G + T - e*P,
which is the equation preverify checks. Substituting z = n - t, z*G = -T, so R = -T + T - e*P = -e*P: finite, not infinity,
and not equal to T in general. The infinity check (L166) and the R == T check (L172) therefore do not exclude it; only
the requirement that R equal -H(R || P || m)*P, a hash coincidence, does. An earlier record, GRV-072378, states the correct
relation zG = kG + eP. The record's overall "no defect" conclusion stands.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) found the wrong relation while auditing merged
records. I re-read presign, preverify and the verification equation and redid the algebra myself. No upstream or
contributor code was run.
