---
id: "FND-130460"
type: "finding"
title: "p521_ecdsa_sig_recover does not exist; recovery/main_impl.h is secp521r1"
summary: "TASK-097255: modinv64_impl.h:583-584 sign-folding is exact for fn, gn in {0,-1} because lower limbs are < 2^62. Merged GRV-081837 cites nonexistent p521_ecdsa_sig_recover twice (L40, L100) for recovery/main_impl.h:97 (real: secp521r1_ecdsa_sig_recover at L72)."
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
task: "TASK-097255"
lease: "LSE-145095"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects a nonexistent ECDSA recovery symbol name cited twice in merged GRV-081837 without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, sign-folding at p521/src/modinv64_impl.h:583-584 (f.v[len-2] |= (uint64_t)fn << 62; g.v[len-2] |= (uint64_t)gn << 62) is exact for fn, gn in {0, -1} because non-top limbs satisfy 0 <= v < 2^62 (top two bits 0), so ORing 0 keeps v unchanged and ORing 0xc000000000000000ULL produces exact two's-complement v - 2^62. Merged GRV-081837 cites a nonexistent symbol p521_ecdsa_sig_recover twice (where_it_broke line 40 and body line 100) as enclosing p521/src/modules/recovery/main_impl.h:97 (blob e116dd9eea4b4ca0bfdcdbc04ebc7c661d7b5991, outside manifest); repository-wide grep returns 0 matches for p521_ecdsa_sig_recover, and line 72 defines static int secp521r1_ecdsa_sig_recover."
targets:
  - "GRV-081837"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of graveyard/GRV-081837.md on upstream/main and rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository C code was compiled or executed."
evidence: "Static read of modinv64_impl.h:575-586 confirms exact two's-complement sign-folding for fn, gn in {0, -1}. Repo-wide git grep finds 0 matches for p521_ecdsa_sig_recover; recovery/main_impl.h:72-104 (blob e116dd9eea4b4ca0bfdcdbc04ebc7c661d7b5991) defines static int secp521r1_ecdsa_sig_recover calling p521_scalar_inverse_var at line 97."
finder_confidence: 0.99
prior_art: "Answers TASK-097255 and corrects merged GRV-081837 (2026-12-19). Extends prior COD-ext-libsecp521r1-field-safegcd work (FND-107468). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-081837, and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "575-586"
    symbol: "p521_modinv64_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L575-L586"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "393-402"
    symbol: "p521_scalar_inverse_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L393-L402"
evidence_receipts:
  - claim: "Sign-folding at modinv64_impl.h:583-584 preserves exact signed values for fn, gn in {0, -1} given 0 <= v < 2^62 on lower limbs."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of manifest-pinned blob b86d096474e36aac0f0ac0b19f8201af70af7ffb; no code built or run."
  - claim: "p521_ecdsa_sig_recover does not exist; p521/src/modules/recovery/main_impl.h:72-104 (blob e116dd9eea4b4ca0bfdcdbc04ebc7c661d7b5991) defines static int secp521r1_ecdsa_sig_recover."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read and repo-wide grep at commit 5576d1da62415864b2046e0e208ad63f89d95258; recovery/main_impl.h is outside the baseline manifest so cited with blob SHA in text."
links:
  - type: "cites"
    target: "GRV-081837"
    note: "Target merged graveyard record corrected by this discrepancy"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd"
follow_ups:
  - title: "Does p521_scalar_inverse_var handle a zero scalar input without invoking undefined behavior or infinite loop?"
    question: "In p521/src/scalar_impl.h lines 393-402 and 476-483, trace p521_scalar_inverse_var when the input scalar is zero on both 64-bit and 32-bit backends to confirm it terminates in one iteration and outputs zero."
    why: "Verifies zero-input safety for variable-time scalar inversion across both SafeGCD backends."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_scalar_inverse preserve constant-time execution when inverting scalar one or n minus one?"
    question: "In p521/src/scalar_impl.h lines 383-391 and 466-474, verify that constant-time p521_scalar_inverse executes the exact fixed iteration count without early exits on boundary scalars 1 and n - 1."
    why: "Confirms fixed-iteration SafeGCD scalar inversion maintains side-channel resistance at boundary values."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/modinv64_impl.h` lines 575-586, when `len > 1` and both top limbs `fn` and `gn` are `0` or `-1`, lines 583-584 OR `(uint64_t)fn << 62` and `(uint64_t)gn << 62` into limb `len - 2` and decrement `len`. Separately, an earlier review note auditing callers of `p521_scalar_inverse_var` cites `p521_ecdsa_sig_recover` twice for `p521/src/modules/recovery/main_impl.h` line 97.

## The issue

This report is about that earlier review note on `libsecp521r1`, not a bug in the C library. First, sign-folding at lines 583-584 is exact: every non-top limb lies in `[0, 2^62)`, so ORing `0` leaves `v` unchanged while ORing `((uint64_t)(-1)) << 62` sets bits 62-63 to yield exact two's-complement `v - 2^62`. Second, `p521_ecdsa_sig_recover` does not exist anywhere in `libsecp521r1`; line 72 of `p521/src/modules/recovery/main_impl.h` defines `static int secp521r1_ecdsa_sig_recover`, which calls `p521_scalar_inverse_var` at line 97.

## Does it matter

Yes, for review accuracy. Citing a nonexistent function name `p521_ecdsa_sig_recover` twice in the caller inventory breaks code search and mislabels the actual recovery helper `secp521r1_ecdsa_sig_recover`.

## What would fix it

Replace both occurrences of `p521_ecdsa_sig_recover` (lines 40 and 100 of the review note) with `secp521r1_ecdsa_sig_recover` (`p521/src/modules/recovery/main_impl.h:72-104`).

## Words I introduce

None.

## Detailed Analysis

### 1. Answer to TASK-097255 (sign-folding math at `modinv64_impl.h:583-584`)
- Lines 578-580 compute `cond = (((int64_t)len - 2) >> 63) | (fn ^ (fn >> 63)) | (gn ^ (gn >> 63))`, which is `0` if and only if `len >= 2` and `fn, gn` are each `0` or `-1`.
- Because `p521_modinv64_update_fg_62_var` masks every non-top limb with `M62 = (1ULL << 62) - 1`, `f.v[len - 2]` and `g.v[len - 2]` have bits 62-63 equal to `0`.
- When `fn == 0`, `(uint64_t)0 << 62 = 0` preserves `v`. When `fn == -1`, `(uint64_t)(-1) << 62 = 0xc000000000000000ULL`, so `v | 0xc000000000000000ULL` equals `v - 2^62` in 64-bit two's complement, matching `fn * 2^62 + v` identically (and likewise for `g.v[len - 2]`).

### 2. Discrepancy in Merged `GRV-081837`
- `GRV-081837` cites `p521_ecdsa_sig_recover` twice: in `where_it_broke` (line 40) and in body line 100 (`p521/src/modules/recovery/main_impl.h:97 (p521_ecdsa_sig_recover)`).
- Repository-wide `git grep` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns 0 matches for `p521_ecdsa_sig_recover`.
- In `p521/src/modules/recovery/main_impl.h` (blob `e116dd9eea4b4ca0bfdcdbc04ebc7c661d7b5991`), line 72 defines `static int secp521r1_ecdsa_sig_recover(...)`, which runs through line 104 and invokes `p521_scalar_inverse_var(&rn, sigr);` at line 97.
