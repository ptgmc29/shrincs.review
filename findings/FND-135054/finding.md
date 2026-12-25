---
id: "FND-135054"
type: "finding"
title: "secp521r1_hd_master_key does not exist; function is secp521r1_hd_master"
summary: "GRV-085780 lines 52-57 label p521/src/modules/hd/main_impl.h lines 48-63 as secp521r1_hd_master_key. No function named secp521r1_hd_master_key exists in libsecp521r1; lines 47-79 define secp521r1_hd_master."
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
task: "TASK-109070"
lease: "LSE-150249"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Nonexistent C function symbol cited in a merged graveyard record pin against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-085780 lines 52-57 cite symbol secp521r1_hd_master_key for p521/src/modules/hd/main_impl.h lines 48-63, whereas secp521r1_hd_master_key appears zero times in rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; lines 47-79 define secp521r1_hd_master."
targets:
  - "GRV-085780"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "A repository-wide search for secp521r1_hd_master_key at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches. In p521/src/modules/hd/main_impl.h (blob 31370d670de098ffc26d7814324f28f8257b9b87, 356 lines), line 47 defines int secp521r1_hd_master(const secp521r1_context *ctx, secp521r1_hd_xpriv *xpriv, const unsigned char *seed, size_t seedlen) spanning lines 47-79, calling p521_shake256_v4_finish(&st, stream, 130) at line 63."
finder_confidence: 0.99
prior_art: "Differs from FND-106146 and FND-113440, which examine libsecp521r1 implementation properties rather than the discrepancy in GRV-085780."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "47-79"
    symbol: "secp521r1_hd_master (actual function name; no secp521r1_hd_master_key)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L47-L79"
evidence_receipts:
  - claim: "secp521r1_hd_master_key does not exist; p521/src/modules/hd/main_impl.h lines 47-79 define secp521r1_hd_master."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide search and source inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-085780"
    note: "Merged graveyard record whose fourth pin (L52-57) cites nonexistent symbol secp521r1_hd_master_key."
  - type: "cites"
    target: "FND-106146"
    note: "Prior accepted finding on IMP-ext-libsecp521r1."
  - type: "cites"
    target: "FND-113440"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult."
follow_ups:
  - title: "Does secp521r1_hd_master reject seeds shorter than 16 bytes or NULL when seedlen is nonzero?"
    question: "In p521/src/modules/hd/main_impl.h lines 47-79, does secp521r1_hd_master enforce minimum seed length bounds and scrub the 130-byte stream buffer on every exit path?"
    why: "Checks seed validation and stack scrubbing in the actual secp521r1_hd_master entry point."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-shake256-hash-sizing"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_hd_master zero the xpriv output when derived master scalar fails validation?"
    question: "In p521/src/modules/hd/main_impl.h lines 47-79, if the 66-byte scalar slice of stream yields 0 or >= n, does secp521r1_hd_master return 0 and leave xpriv zeroed?"
    why: "Verifies fail-closed error handling in secp521r1_hd_master on rejected scalar output."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

Lines 52-57 of a merged null-result note on `libsecp521r1` cite lines 48-63 of `p521/src/modules/hd/main_impl.h` under the symbol name `secp521r1_hd_master_key`.

## The issue

This discrepancy concerns a merged review note about the `libsecp521r1` C implementation, not a flaw in the SHRINCS scheme itself. No symbol named `secp521r1_hd_master_key` exists anywhere in the `libsecp521r1` repository. Lines 47-79 of `p521/src/modules/hd/main_impl.h` instead define `secp521r1_hd_master`.

## Does it matter

Citing a nonexistent `secp521r1_hd_master_key` symbol breaks exact symbol search and mislabels the master-key derivation entry point for downstream reviewers.

## What would fix it

Replace `secp521r1_hd_master_key` on line 56 of the record with `secp521r1_hd_master` (and extend the cited span from `48-63` to `47-63` or `47-79` to include the function signature on line 47).

## Words I introduce

None.

---

## Detailed Verification

### Exact entry in `graveyard/GRV-085780.md` (lines 52-57)

```yaml
  - pin: PIN-EXT-ext-libsecp521r1
    path: p521/src/modules/hd/main_impl.h
    blob: 31370d670de098ffc26d7814324f28f8257b9b87
    lines: "48-63"
    symbol: secp521r1_hd_master_key
    permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L48-L63
```

### Actual source in `rbitcoin-org/libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)

- Repository-wide grep for `secp521r1_hd_master_key`: **0 hits**.
- `p521/src/modules/hd/main_impl.h` (blob `31370d670de098ffc26d7814324f28f8257b9b87`):
  - Line 47: `int secp521r1_hd_master(const secp521r1_context *ctx, secp521r1_hd_xpriv *xpriv, const unsigned char *seed, size_t seedlen) {`
  - Line 63: `p521_shake256_v4_finish(&st, stream, 130);`
  - Line 79: `}`

### Clean-room reproduction

```text
$ python3 -I -c '
lines = open("p521/src/modules/hd/main_impl.h").read().splitlines()
print("L47:", lines[46])
print("L63:", lines[62].strip())
print("L79:", lines[78])
print("master_key hits:", sum("secp521r1_hd_master_key" in l for l in lines))
'
L47: int secp521r1_hd_master(const secp521r1_context *ctx, secp521r1_hd_xpriv *xpriv, const unsigned char *seed, size_t seedlen) {
L63: p521_shake256_v4_finish(&st, stream, 130);
L79: }
master_key hits: 0
```
