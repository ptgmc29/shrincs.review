---
id: "FND-139099"
type: "finding"
title: "Archived adaptor_extract audit cites nonexistent macro SECP521R1_CLASSIFY and truncates scalar_set_b66"
summary: "In graveyard/GRV-087741.md, follow_ups[1] (line 66) cites nonexistent macro SECP521R1_CLASSIFY (ctime_tests.c uses SECP256K1_CHECKMEM_UNDEFINE and already tests secp521r1_adaptor_extract at lines 254-262), and what_was_tried/body cite p521_scalar_set_b66 as scalar_impl.h:211-224 instead of 209-224."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-107255"
lease: "LSE-155804"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival metadata and line-citation discrepancy in a merged null-result record: naming a nonexistent Valgrind macro and clipping the declaration of p521_scalar_set_b66 misleads follow-up auditors without altering libsecp521r1 runtime behavior."
claim: "graveyard/GRV-087741.md follow_ups[1] (line 66) cites nonexistent macro SECP521R1_CLASSIFY (p521/src/ctime_tests.c uses SECP256K1_CHECKMEM_UNDEFINE and invokes secp521r1_adaptor_extract at lines 254-262), and what_was_tried and body line 84 cite p521_scalar_set_b66 as scalar_impl.h:211-224 instead of lines 209-224."
assumptions:
  - "Evaluated strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-087741.md on upstream/main."
evidence: "Static inspection of p521/src/ctime_tests.c (blob ae2df246c225fc0d39776ca1858ed25c598b32b4) lines 250-265 and p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d) lines 209-224 plus repository-wide grep for SECP521R1_CLASSIFY."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "254-262"
    symbol: "SECP256K1_CHECKMEM_UNDEFINE, secp521r1_adaptor_extract"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L254-L262"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "209-224"
    symbol: "p521_scalar_set_b66"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L209-L224"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-087741"
    note: "Subject archived null-result record citing nonexistent macro SECP521R1_CLASSIFY and citing p521_scalar_set_b66 as scalar_impl.h:211-224."
  - type: "cites"
    target: "FND-108185"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult."
  - type: "cites"
    target: "FND-106428"
    note: "Prior merged finding on COD-ext-libsecp521r1-schnorr-nonces-protections."
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-scalar-group-ecmult (including FND-108185) and COD-ext-libsecp521r1-schnorr-nonces-protections (including FND-106428) and open pull requests; none report the nonexistent SECP521R1_CLASSIFY macro or truncated scalar_impl.h:211-224 range in GRV-087741."
evidence_receipts:
  - claim: "Zero occurrences of SECP521R1_CLASSIFY exist in rbitcoin-org/libsecp521r1@5576d1da; p521/src/ctime_tests.c uses SECP256K1_CHECKMEM_UNDEFINE and calls secp521r1_adaptor_extract at lines 254-262."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "p521_scalar_set_b66 starts at p521/src/scalar_impl.h line 209 (with uint64_t w[9] at line 210), so citing lines 211-224 omits its signature and w[9] declaration."
    method: "source"
    pin_index: 1
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
follow_ups:
  - title: "Audit ctime_tests.c SECP256K1_CHECKMEM_UNDEFINE coverage of secp521r1_adaptor_extract error paths"
    question: "In p521/src/ctime_tests.c, verify whether secp521r1_adaptor_extract is tested under SECP256K1_CHECKMEM_UNDEFINE for both ok == 1 and ok == 0 rejection cases including t == 0 and mismatched adaptor_point."
    why: "Replaces the nonexistent SECP521R1_CLASSIFY macro with the real SECP256K1_CHECKMEM_UNDEFINE primitive used at ctime_tests.c:254-262."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_scalar_set_b66 overflow flag and zero-reduction contract at scalar_impl.h:209-224"
    question: "In p521/src/scalar_impl.h lines 209-224, verify that p521_scalar_set_b66 sets *overflow = 1 whenever the top 7 bits are nonzero or the 521-bit value is >= n while still reducing r via p521_scalar_set_b66_wide."
    why: "Uses the full p521_scalar_set_b66 span (lines 209-224) rather than the clipped 211-224 range."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived null-result audit of `secp521r1_adaptor_extract` asks in its second follow-up whether `p521/src/ctime_tests.c` calls `secp521r1_adaptor_extract` under `Valgrind/SECP521R1_CLASSIFY` across both `ok == 1` and `ok == 0` paths. In its verification summary and body, it also cites `p521_scalar_set_b66` as `p521/src/scalar_impl.h`, lines 211-224.

## The issue

This discrepancy is about an archived `libsecp521r1` review record, not the SHRINCS scheme itself. Both details disagree with `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. First, no macro named `SECP521R1_CLASSIFY` exists anywhere in the repository; `p521/src/ctime_tests.c` taints secret buffers with `SECP256K1_CHECKMEM_UNDEFINE` (and already invokes `secp521r1_adaptor_extract` under `SECP256K1_CHECKMEM_UNDEFINE` at lines 254-262). Second, `p521_scalar_set_b66` begins at line 209 of `p521/src/scalar_impl.h` (`uint64_t w[9];` on line 210), so citing lines 211-224 omits its function signature and array declaration.

## Does it matter

The runtime library code is unaffected, so the impact is informational. However, naming a nonexistent macro in a follow-up question and clipping the start of `p521_scalar_set_b66` misdirects future reviewers auditing constant-time tests and scalar parsing.

## What would fix it

Replace `SECP521R1_CLASSIFY` in the second follow-up with `SECP256K1_CHECKMEM_UNDEFINE`, and update the `p521_scalar_set_b66` range in the archived record from `211-224` to `209-224`.

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `graveyard/GRV-087741.md`

- Line 66 (`follow_ups[1].question`): `"Inspect p521/src/ctime_tests.c at PIN-EXT-ext-libsecp521r1 to verify whether secp521r1_adaptor_extract is called under Valgrind/SECP521R1_CLASSIFY across both ok == 1 and ok == 0 paths"`
- `what_was_tried` and line 84 (body): `` `p521_scalar_set_b66(&z, presig132 + 66, &overflow)` (`scalar_impl.h:211-224`) ``

### 2. Ground truth in `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`

1. **`p521/src/ctime_tests.c`** (blob `ae2df246c225fc0d39776ca1858ed25c598b32b4`): zero occurrences of `SECP521R1_CLASSIFY` in the repository. Lines 254-262 taint buffers with `SECP256K1_CHECKMEM_UNDEFINE` and call `secp521r1_adaptor_extract`:
   ```c
   254:             SECP256K1_CHECKMEM_UNDEFINE(adap_sig, sizeof(adap_sig));
   255:             SECP256K1_CHECKMEM_UNDEFINE(presig, sizeof(presig));
   256:             ret = secp521r1_adaptor_extract(ctx, extracted, adap_sig, presig, &pk2);
   ...
   262:             ret = secp521r1_adaptor_extract(ctx, extracted, adap_sig, presig, &pk);
   ```
2. **`p521/src/scalar_impl.h:209-224`** (blob `8278df4baf268279963cdadd4825db7f699ccb2d`):
   ```c
   209: static void p521_scalar_set_b66(p521_scalar *r, const unsigned char *bin, int *overflow) {
   210:     uint64_t w[9];
   211:     uint64_t hi;
   ```
   Lines 211-224 omit both the signature (line 209) and `uint64_t w[9];` (line 210).

### 3. Reproducible static check

```sh
git grep -n "SECP521R1_CLASSIFY" p521/
# -> (0 matches)
nl -ba p521/src/ctime_tests.c | sed -n '254,262p'
nl -ba p521/src/scalar_impl.h | sed -n '209,213p'
```
