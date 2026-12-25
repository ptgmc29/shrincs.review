---
id: "FND-124380"
type: "finding"
title: "Audit note names a nonexistent secp521r1_hd_derive_private; the child-key function is secp521r1_hd_derive_priv"
summary: "A merged null-result record names secp521r1_hd_derive_private four times (pin symbol, follow-up title and question). No such function exists at libsecp521r1 5576d1da; the code it cites (hd/main_impl.h lines 139-209, scalar_add at line 184, depth at line 189) is secp521r1_hd_derive_priv."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-099734"
lease: "LSE-137514"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects an objective wrong-function citation in merged GRV-083182 without alleging a runtime defect. The record's arithmetic is correct; only the function name it pins and asks about does not exist, so its pin symbol does not resolve and its follow-up question names a function a reader cannot find."
claim: "Merged GRV-083182 (pins[2].symbol 'secp521r1_hd_derive_private (p521_scalar_add call at L184)'; follow_ups[1] title and question) names secp521r1_hd_derive_private. At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 no identifier secp521r1_hd_derive_private exists anywhere in the repository. The function at p521/src/modules/hd/main_impl.h line 139, which calls p521_scalar_add(&child_d, &d, &t) at line 184 and sets the child depth at line 189, is secp521r1_hd_derive_priv, declared in p521/include/secp521r1_hd.h line 42. The record's numeric claims (sum of hd.txt lines 3 and 9 has top word 0x204, overflow 1, result equal to hd.txt line 11) are correct and not disputed."
targets:
  - "GRV-083182"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of graveyard/GRV-083182.md on upstream/main (fetched 2026-12-19T17:49Z) and rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
evidence: "git grep -n 'secp521r1_hd_derive_private' 5576d1da (whole repository) returns no match; git grep -n 'secp521r1_hd_derive_priv(' returns the definition at p521/src/modules/hd/main_impl.h:139, the declaration at p521/include/secp521r1_hd.h:42 and the test calls at p521/src/test_verify.c:195 and 208. In GRV-083182 the string secp521r1_hd_derive_private occurs 4 times. An own python3 -I limb-exact model of p521_scalar_add reproduces the record's arithmetic (hd.txt line 3 + line 9: t[8] = 0x204, overflow 1, final carry 0, result equal to bytes 80..145 of hd.txt line 11), confirming that only the name is wrong."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-083182 (answering TASK-095434, PR 100929). Same error class as accepted FND-122825, which reported that GRV-082466 names a nonexistent secp521r1_schnorrsig_adaptor_presign; this is a different record and a different function. Checked gh pr list --state all --search GRV-083182 and --search hd_derive_private (only the record's own PR), git grep on upstream/main graveyard (the name appears only in GRV-083182), and MCP duplicate_check (duplicate: false, max similarity 0.28)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "139-209"
    symbol: "secp521r1_hd_derive_priv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L139-L209"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "42-48"
    symbol: "secp521r1_hd_derive_priv declaration"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L42-L48"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "252-267"
    symbol: "p521_scalar_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L252-L267"
evidence_receipts:
  - claim: "No identifier secp521r1_hd_derive_private exists at 5576d1da; the function at hd/main_impl.h line 139 with the scalar_add call at line 184 is secp521r1_hd_derive_priv."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Whole-repository git grep at the pinned commit; read-only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-083182"
    note: "Merged null-result record that pins and asks about the nonexistent secp521r1_hd_derive_private; its arithmetic is correct."
  - type: "cites"
    target: "FND-108185"
    note: "Prior accepted finding on the same group and scalar target (unwiped Jacobian intermediates in p521_gej_impl_add_ge and double); this finding is about a record's wrong function name for HD derivation, not about stack hygiene."
  - type: "cites"
    target: "FND-122825"
    note: "Accepted finding of the same kind (nonexistent function name) in a different record, GRV-082466."
follow_ups:
  - title: "Does any test reach the zero-child rejection in secp521r1_hd_derive_priv where parent key plus tweak equals n?"
    question: "In rbitcoin-org/libsecp521r1 at 5576d1da, secp521r1_hd_derive_priv (p521/src/modules/hd/main_impl.h line 139) adds the parent key d and the tweak t with p521_scalar_add at line 184 and rejects a zero child key at lines 185-186. Does any pinned test or vector construct a parent and index for which d + t is exactly n (so the child key is zero), and check that the function returns 0 and clears the child?"
    why: "The zero-child branch is the only rejection on the private derivation path after the depth check. If no test reaches it, a change to the reduction or to the zero test could produce a zero child key without any test failing."
    targets: ["COD-ext-libsecp521r1-scalar-group-ecmult", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does every caller of p521_scalar_add pass two scalars below n, as its VERIFY_CHECK(carry == 0) assumes?"
    question: "In rbitcoin-org/libsecp521r1 at 5576d1da, p521_scalar_add (p521/src/scalar_impl.h lines 252-267) checks carry == 0 only under VERIFY (line 261) and performs a single conditional subtraction of n (lines 262-263), which is exact only when a + b < 2n. For every call site of p521_scalar_add in p521/src, is each operand produced by a function that guarantees a value below n (for example set_b66_wide, set_b66_seckey, scalar_mul or a previous scalar_add), including in non-VERIFY builds?"
    why: "A single subtraction leaves a result at or above n if either input is unreduced. The VERIFY checks on the inputs (lines 256-257) are compiled out in release builds, so the guarantee rests on every caller."
    targets: ["COD-ext-libsecp521r1-scalar-group-ecmult", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged audit note checks a vector from libsecp521r1's key-derivation test file, hd.txt. It shows that adding the master key (line 3) to the hardened tweak (line 9) goes past 2^521, and that one reduction by the group order gives the child key on line 11. It names the function under test secp521r1_hd_derive_private.

## The issue

This is about the audit note, not a defect in SHRINCS or libsecp521r1. No function called secp521r1_hd_derive_private exists anywhere in libsecp521r1 at the cited commit. The code the note describes is secp521r1_hd_derive_priv: modules/hd/main_impl.h, line 139, which adds the keys at line 184 and sets the child depth at line 189. The public header declares it at secp521r1_hd.h, line 42. The note uses the wrong name four times, including the symbol it pins and one of its follow-up questions. Its arithmetic is correct.

## Does it matter

It matters for the record's accuracy only. A reader searching the source for the named function finds nothing, and the follow-up question it raised names a function that does not exist.

## What would fix it

Replace secp521r1_hd_derive_private with secp521r1_hd_derive_priv in the pin symbol and in the follow-up title and question.

## Words I introduce

None.

## Verification

### 1. Answer to the task and how this record relates to it

`TASK-099734` asks whether `(k_par + tweak) mod n` in `secp521r1_hd_derive_priv` (called from `p521/src/test_verify.c:195` and `:208`) propagates carries cleanly when both operands approach `n - 1`. At commit `5576d1da62415864b2046e0e208ad63f89d95258` it does. `p521_scalar_add` (`p521/src/scalar_impl.h` lines 252-267) adds nine 64-bit words with `p521_u64_addc` (lines 31-42, including the 32-bit-halves fallback). For `a, b < n` the sum is below `2n - 1 < 2^522`, so the top word is at most `0x3ff` and the final carry is 0. One `p521_sc_gte_n` / `p521_sc_csub_n` step (lines 262-263) gives `(a + b) mod n`. An own `python3 -I` limb-exact model of both carry implementations matched `(a + b) mod n` with carry 0 on 40,010 cases, including `(n-1) + (n-1)` (top word `0x3ff`, overflow 1, result `n - 2`). In `secp521r1_hd_derive_priv` both operands are below `n`: `d` from `p521_scalar_set_b66_seckey` (line 92 via line 153) and `t` from `p521_scalar_set_b66_wide` (line 183).

While checking earlier records on this addition I found that `GRV-083182` names the function incorrectly.

### 2. The wrong name in `GRV-083182`

- `pins[2]`: path `p521/src/modules/hd/main_impl.h`, lines `169-199`, symbol `"secp521r1_hd_derive_private (p521_scalar_add call at L184)"`.
- `follow_ups[1].title`: "Does secp521r1_hd_derive_private reject depth == 255 to prevent uint8_t depth wraparound?"
- `follow_ups[1].question`: "In p521/src/modules/hd/main_impl.h lines 140-198, secp521r1_hd_derive_private computes child depth ..." (named twice).

At the pinned commit:

- `git grep -n secp521r1_hd_derive_private 5576d1da` gives no match in any file.
- `p521/src/modules/hd/main_impl.h:139` is `int secp521r1_hd_derive_priv(const secp521r1_context *ctx, secp521r1_hd_xpriv *child, const secp521r1_hd_xpriv *parent, unsigned int index)`. Line 184 is `p521_scalar_add(&child_d, &d, &t);` and line 189 sets `out.data[7]` to the parent depth plus one.
- `p521/include/secp521r1_hd.h:42` declares `secp521r1_hd_derive_priv`. Its sibling is `secp521r1_hd_derive_pub` (line 50).

The follow-up's question is also already answered by the code: line 153 rejects a parent at depth 255 (`ok = p521_hd_validate_xpriv(parent, &d) & (parent->data[7] != 255)`).

### 3. The record's arithmetic is correct

Using `n = 2^521 - NC` with `NC` from `P521_SC_NC` (`p521/src/curves/secp521r1.h` line 64), the master key (hd.txt line 3) plus the hardened tweak (line 9) is a 522-bit value with top word `0x204`, so overflow is 1 and the final carry is 0. The reduced sum equals bytes 80-145 of `hd/hardened.private` (line 11). No defect in libsecp521r1 is claimed.
