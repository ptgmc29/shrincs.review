---
id: "FND-135739"
type: "finding"
finding_type: "discrepancy"
title: "Archived pubkey-tweak follow-up cites past-EOF eckey_impl.h:130-143"
summary: "Line 62 (a follow-up question) of an archived pubkey-tweak audit cites p521_eckey_pubkey_tweak_mul at eckey_impl.h:130-143. At commit 5576d1da, p521/src/eckey_impl.h has only 141 lines and the function ends at line 139."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective past-EOF line-range error in archived record GRV-074622 line 62 (cites eckey_impl.h:130-143 on a 141-line file where p521_eckey_pubkey_tweak_mul spans L130-139); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098312"
lease: "LSE-150969"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-074622 line 62 (follow_ups[0].question) cites p521_eckey_pubkey_tweak_mul at eckey_impl.h:130-143, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521/src/eckey_impl.h has only 141 lines (ending at #endif on line 141) and p521_eckey_pubkey_tweak_mul spans lines 130-139 (lines 142-143 lie past EOF)."
assumptions:
  - "Read-only file-list and source inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-074622.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/eckey_impl.h (blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c) has 141 lines total (L141: #endif /* P521_ECKEY_IMPL_H */), and p521_eckey_pubkey_tweak_mul occupies lines 130-139 (src/eckey_impl.h is only 55 lines). Inline note on TASK-098312: p521_fe_impl_set_bytes unpacks any 66-byte input into magnitude-1 canonical limbs (<= M, top limb <= MTOP), so unvalidated 66-byte inputs cannot trigger carry overflow in p521_fe_mul_inner or p521_fe_sqr_inner."
prior_art: "GRV-074622 audited pubkey tweak failure paths on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-packed66-encodings finding FND-106430 by documenting GRV-074622 line 62's past-EOF range eckey_impl.h:130-143 on a 141-line header. Checked merged findings, GitHub PR search for GRV-074622 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "130-141"
    symbol: "p521_eckey_pubkey_tweak_mul"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L130-L141"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-074622"
  - type: "cites"
    target: "FND-106430"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify p521_eckey_pubkey_tweak_mul clears local Jacobian pt at eckey_impl.h:137"
    question: "In p521/src/eckey_impl.h:130-139, does p521_eckey_pubkey_tweak_mul zero pt via p521_gej_clear on all non-zero tweak returns?"
    why: "Checks Jacobian temporary clearing within the real 130-139 line span of p521_eckey_pubkey_tweak_mul."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_eckey_privkey_tweak_mul at eckey_impl.h:124-128 returns 0 on zero tweak"
    question: "Does p521_eckey_privkey_tweak_mul in p521/src/eckey_impl.h:124-128 leave key zeroed and return 0 when tweak is zero?"
    why: "Verifies the sibling private-key multiplicative tweak helper immediately above line 130."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 62 (a follow-up question) of an archived pubkey-tweak audit cites `p521_eckey_pubkey_tweak_mul (eckey_impl.h:130-143)`.

## The issue

At the pinned commit, `p521/src/eckey_impl.h` has only 141 lines (ending at `#endif /* P521_ECKEY_IMPL_H */` on line 141), and `p521_eckey_pubkey_tweak_mul` spans lines 130-139. Lines 142-143 lie past the end of the file.

## Does it matter

A follow-up question with a past-EOF line span breaks automated line-slice extraction and propagates invalid line bounds into spawned tasks. The C implementation is unaffected.

## What would fix it

Update line 62 of the archived record to cite `p521/src/eckey_impl.h:130-139` instead of `eckey_impl.h:130-143`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/eckey_impl.h` blob `ffa2d7c46d333bc5c2ac4d9864092369fae28f3c`):**
   - `wc -l p521/src/eckey_impl.h` = **141 lines** (L141: `#endif /* P521_ECKEY_IMPL_H */`); `src/eckey_impl.h` has 55 lines.
   - `p521_eckey_pubkey_tweak_mul` starts at L130 and closes at `}` on L139.
   - `graveyard/GRV-074622.md` L62: `question: "In p521_eckey_pubkey_tweak_mul (eckey_impl.h:130-143) ..."`
2. **Inline answer to `TASK-098312`:** `p521_fe_impl_set_bytes` unpacks arbitrary 66-byte buffers into magnitude-1 canonical limbs (`<= M`, top limb `<= MTOP`), preventing unvalidated 66-byte inputs from exceeding the magnitude bounds assumed by `p521_fe_mul_inner`/`p521_fe_sqr_inner`.
