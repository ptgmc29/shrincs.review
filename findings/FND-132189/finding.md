---
id: "FND-132189"
type: "finding"
title: "Null-result record cites nonexistent file p521_ecmult_impl.h"
summary: "TASK-089785: p521_ecmult_gen_blind L125,141-147 uses unique 16B tag 'p521/gen_blind/1' with raw SHAKE256, cleanly separated from hash-to-curve squeezes. Merged GRV-074817 L29 cites nonexistent file p521_ecmult_impl.h L380-489 (real: p521/src/ecmult_impl.h)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-089785"
lease: "LSE-147029"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects a nonexistent filename p521_ecmult_impl.h cited in merged GRV-074817 without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ecmult_gen_blind (p521/src/ecmult_gen_impl.h:125,141-158) squeezes 132 bytes (66B field blind + 66B scalar blind) from raw SHAKE256 prefixed with the dedicated 16-byte tag 'p521/gen_blind/1', cleanly domain-separated from hash-to-curve squeezes. Merged GRV-074817 cites nonexistent filename p521_ecmult_impl.h L380-489 in what_was_tried line 29 (while calling it ecmult_impl.h one line later at L30); repo-wide grep for p521_ecmult_impl returns 0 hits, and the real file is p521/src/ecmult_impl.h."
targets:
  - "GRV-074817"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
assumptions:
  - "Static read-only inspection of graveyard/GRV-074817.md on upstream/main and manifest-pinned blobs of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository C code was compiled or executed."
evidence: "Static read of ecmult_gen_impl.h:125,141-158 confirms unique 'p521/gen_blind/1' domain tag for the 132B blind_out squeeze. Repo-wide git grep p521_ecmult_impl returns 0 hits; the real file is p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04)."
finder_confidence: 0.99
prior_art: "Answers TASK-089785 and corrects merged GRV-074817 (2026-12-19). Extends prior COD-ext-libsecp521r1-scalar-group-ecmult work (FND-106430). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-074817, and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "125-158"
    symbol: "p521_ecmult_gen_blind tag and 132-byte blind_out squeeze"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L125-L158"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "380-400"
    symbol: "p521_ecmult_verify_antipa in p521/src/ecmult_impl.h"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L380-L400"
evidence_receipts:
  - claim: "p521_ecmult_gen_blind L125,141-147 prefixes its 132B SHAKE256 squeeze with unique 16B tag 'p521/gen_blind/1'."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of manifest-pinned blob 4aff7f1cfacda0895129a00726ce293943824a68; no code executed."
  - claim: "p521_ecmult_impl.h does not exist (0 repo hits); lines 380-489 belong to p521/src/ecmult_impl.h."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static path check and repo-wide grep at commit 5576d1da62415864b2046e0e208ad63f89d95258; no code built or run."
links:
  - type: "cites"
    target: "GRV-074817"
    note: "Target merged graveyard record corrected by this discrepancy"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "FND-106430"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult"
follow_ups:
  - title: "Does p521_ecmult_gen_blind scrub blind_out and local SHAKE256 state after deriving blinding scalar and field element?"
    question: "In p521/src/ecmult_gen_impl.h lines 140-175, verify that blind_out, keydata, nonce, b, diff, f, and st are all explicitly zeroed via secp256k1_memclear_explicit or *_clear before return."
    why: "Confirms generator blinding material does not linger on the stack after context re-blinding."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_ecmult_gen_blind retry or fallback if the 66-byte field slice of blind_out reduces to zero mod p?"
    question: "In p521/src/ecmult_gen_impl.h lines 149-158, check how p521_fe_cmov and p521_scalar_cmov handle a zero reduction of blind_out[0..65] or blind_out[66..131] in constant time."
    why: "Confirms projective and scalar blinding factors stay nonzero without introducing secret-dependent branching."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/ecmult_gen_impl.h` lines 125 and 141-158, `p521_ecmult_gen_blind` absorbs a 16-byte tag `p521/gen_blind/1`, 66-byte `keydata`, and 32-byte `seed32` into raw SHAKE256 and squeezes 132 bytes into `blind_out`. Separately, an earlier review note on `p521_scalar_half_gcd` cites `p521_ecmult_impl.h L380-489` at line 29.

## The issue

This report is about that earlier review note on `libsecp521r1`, not a bug in the C library. First, the 132-byte `blind_out` squeeze is cleanly domain-separated from hash-to-curve squeezes by its dedicated 16-byte `p521/gen_blind/1` prefix. Second, `p521_ecmult_impl.h` does not exist anywhere in `libsecp521r1`; the file is `p521/src/ecmult_impl.h` (which line 30 of the same review note writes as `ecmult_impl.h`).

## Does it matter

Yes, for file accuracy. Naming a nonexistent header `p521_ecmult_impl.h` breaks filename lookup against `p521/src/`.

## What would fix it

Replace `p521_ecmult_impl.h` on line 29 of the review note with `p521/src/ecmult_impl.h` (or `ecmult_impl.h`).

## Words I introduce

None.

## Detailed Analysis

### 1. Answer to TASK-089785 (`blind_out` 132-byte squeeze domain separation)
- In `p521/src/ecmult_gen_impl.h:125,141-158` (blob `4aff7f1cfacda0895129a00726ce293943824a68`):
  - `L125` defines `tag[16] = "p521/gen_blind/1"`, absorbed first (`L142`) followed by `keydata[66]` (`L143`) and `seed32[32]` (`L144`) via raw `p521_shake256_*` (`L145-146`), producing 132 bytes split into 66B `proj_blind` (`L150-152`) and 66B `scalar_blind` (`L155-157`).
  - No hash-to-curve or `v4` framing path shares the `"p521/gen_blind/1"` prefix (and `v4` helpers absorb length-prefixed framing), so the 132-byte blinding squeeze is cleanly domain-separated from 132B/164B/196B hash-to-curve squeezes.

### 2. Discrepancy in Merged `GRV-074817`
- `GRV-074817` `what_was_tried` (line 29) writes: `plus its caller p521_impl.h L857-891 and p521_ecmult_impl.h L380-489.`
- Repo-wide `git grep p521_ecmult_impl` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns **0 hits**, and `p521/src/p521_ecmult_impl.h` does not exist.
- The actual file is `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`), which line 30 of `GRV-074817` itself names `ecmult_impl.h 013586ad`.
