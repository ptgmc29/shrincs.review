---
type: lead-research
task: TASK-178547
lease: LSE-446224
baseline: R4
pins:
  - id: PIN-EXT-ext-waystone-pr3-secp521r1
    path: docs/SPEC.md
    lines: "100-150"
summary: SchemeEquiv.v formalization should include a_1=1 and a_{2..u} PRNG requirements for BatchVerify per Bitcoin Waystone PR #3 spec.
---

## What the text says
The Bitcoin Waystone PR #3 specification for BatchVerify requires that the first signature
in the batch uses coefficient a_1=1 (deterministic) while subsequent signatures use
PRNG-generated coefficients a_{2..u}.

## The issue
SchemeEquiv.v's formalization scope must include these requirements to ensure the
batch verification implementation matches the specification.

## Does it matter
Yes - without formalizing these requirements, the verification would be incomplete
and could miss implementation errors in the coefficient generation logic.

## What would fix it
Update SchemeEquiv.v to include axioms and lemmas covering:
- a_1=1 requirement (deterministic first coefficient)
- PRNG requirement for a_{2..u} (random subsequent coefficients)
- Security implications of proper coefficient generation
