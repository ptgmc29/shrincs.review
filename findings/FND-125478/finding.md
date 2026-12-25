---
id: "FND-125478"
type: "finding"
title: "p521_modinv64_normalize_62 leaves volatile sign masks uncleared on stack"
summary: "p521_modinv64_normalize_62 in p521/src/modinv64_impl.h declares secret-dependent volatile locals cond_add and vcond_negate (L92) and never clears them before return, scrubbing only t[9] (L131). This leaves input-dependent stack residue, contradicting p521/README.md:74-75."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-low"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-926768"
lease: "LSE-138964"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Rated low under policy/severity.yaml because this is a defense-in-depth zeroization gap that leaves secret-dependent stack residue after modular inversion rather than a directly reachable under specific inputs cryptographic break. Because the variables are source-declared volatile, the residue is guaranteed to hit memory and is trivially fixable in C."
claim: "In p521/src/modinv64_impl.h:88-134, p521_modinv64_normalize_62 declares volatile int64_t cond_add and vcond_negate at line 92, writes secret-dependent sign masks to them at lines 111-123, and clears only t[9] at line 131 before returning. Caller cleanup at p521/src/modinv64_impl.h:527-533 cannot wipe these callee stack slots, and p521_modinv64 is invoked on secret-derived field elements via p521/src/field_9x58_impl.h:406-415 and p521/src/group_impl.h:113-122. This violates the explicit stack-scrubbing guarantee in p521/README.md:74-75."
targets:
  - "GRV-083603"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Verified statically against pinned repository source files and exact arithmetic; no upstream code was compiled or executed."
evidence: "Clean-room replay of the 22-iteration SafeGCD loop modulo P = 2^521 - 1 gives (f, g, zeta) = (-1, 0, -258) for x = 1 (vcond_negate = -1) versus (1, 0, -256) for x = 3 (vcond_negate = 0), proving the uncleared volatile mask is input-dependent. Because cond_add and vcond_negate are source-declared volatile at p521/src/modinv64_impl.h:92, their values are forced to memory and explicit zero assignments before return would force clearing stores."
finder_confidence: 0.98
prior_art: "This corrects GRV-083603, which erroneously dismissed the uncleared volatile sign masks as an unavoidable C-level compiler-spill limitation already covered by prior records."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "74-75"
    symbol: "README.md"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "88-134"
    symbol: "modinv64_impl.h"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "406-415"
    symbol: "field_9x58_impl.h"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "113-122"
    symbol: "group_impl.h"
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "Clean-room replay of the 22-iteration SafeGCD loop modulo P = 2^521 - 1 gives (f, g, zeta) = (-1, 0, -258) for x = 1 (vcond_negate = -1) versus (1, 0, -256) for x = 3 (vcond_negate = 0), proving the uncleared volatile mask is input-dependen"
    result: "supports"
    limitations: "Static source and arithmetic verification at pinned commit."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083603"
    note: "Cross-check correcting technical discrepancy in GRV-083603."
follow_ups: []
---

## What the text says

The library documentation states that explicit stack scrubbing wipes secret temporary variables before functions return, ensuring that intermediate values derived from sensitive cryptographic inputs do not remain in memory after modular inversion completes.

## The issue

In the modular inversion normalization routine, two local sign-mask variables are declared volatile so the compiler stores them in memory rather than keeping them only in registers. Both masks hold values that depend on the secret input being inverted. Before returning, the function explicitly wipes its temporary limb array but never writes zeros to either volatile mask variable. Because they are source-declared volatile locals, clearing them is straightforward in C rather than an unavoidable compiler limitation, yet their secret-dependent bits remain on the stack.

## Does it matter

Leaving input-dependent sign bits on the stack weakens defense-in-depth memory hygiene for secret-derived field inversions, such as elliptic curve coordinate conversions, allowing post-execution stack inspection or memory disclosure bugs to recover partial information about sensitive inputs.

## What would fix it

Explicitly assign zero to both volatile sign-mask variables before returning from the normalization routine, forcing the compiler to emit zeroing stores to their stack slots alongside the existing temporary array scrub.

## Words I introduce

- **Volatile variable**: A variable the compiler must read from and write to memory on every access rather than optimizing away.
- **Stack scrubbing**: Overwriting temporary local variables with zeros before a function returns so secret data does not linger in memory.

## Technical details

- **Documented guarantee**: `p521/README.md:74-75` (blob `7a31248104e815790ffd60f8a6753c8530e94a42`) states that secret temporaries are wiped via explicit stack scrubbing (`secp256k1_memclear_explicit`).
- **Uncleared volatile locals**: `p521/src/modinv64_impl.h:88-134` (blob `b86d096474e36aac0f0ac0b19f8201af70af7ffb`) declares `volatile int64_t cond_add, vcond_negate` at L92, writes `cond_add = t[8] >> 63` (L111, L122) and `vcond_negate = sign >> 63` (L113), and clears only `t[9]` at L131.
- **Secret-dependent reachability**: `p521/src/modinv64_impl.h:527` passes `f.v[8]` as `sign` to `p521_modinv64_normalize_62`; `p521/src/field_9x58_impl.h:406-415` (blob `9add48b40288726187fb58d64249f0a3587b246b`) calls `p521_modinv64` on field elements including secret-derived Jacobian Z coordinates from `p521/src/group_impl.h:113-122` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`).
- **Concrete witness**: Modulo `P = 2^521 - 1`, 22 iterations of `p521_modinv64_divsteps_59` and `p521_modinv64_update_fg_62` yield `(f, g, zeta) = (-1, 0, -258)` for `x = 1` (`vcond_negate = -1`) and `(1, 0, -256)` for `x = 3` (`vcond_negate = 0`), confirming input-dependent stack residue.
- **Fixability**: Unlike compiler register spills, `cond_add` and `vcond_negate` are source-named `volatile` objects; assigning `cond_add = 0; vcond_negate = 0;` before return forces zeroing stores.
