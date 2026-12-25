---
id: "FND-132220"
type: "finding"
title: "cited lines 242-567 contradict URL L555-L567"
summary: "GRV-073565 lines 90-106 list line ranges that contradict their own GitHub permalink anchors on two citations: p521/src/scalar_impl.h lines 242-567 link to L555-L567, and p521/src/group_impl.h lines 112-873 link to L112-L144."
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
task: "TASK-934257"
lease: "LSE-147060"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Two severely mismatched lines-versus-permalink anchors in a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-073565 contains two citations whose lines field contradicts its own permalink fragment: p521/src/scalar_impl.h (lines 242-567 vs #L555-L567 at lines 90-94, omitting 313 lines including p521_scalar_get_b66) and p521/src/group_impl.h (lines 112-873 vs #L112-L144 at lines 102-106, omitting 729 lines including p521_ge_to_bytes)."
targets:
  - "GRV-073565"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In GRV-073565, two frontmatter citations disagree between lines and permalink: (1) lines 90-94 cite p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d) with lines 242-567 and symbol p521_scalar_get_b66 and p521_scalar_cmov, but permalink #L555-L567 (omitting lines 242-554 where p521_scalar_get_b66 resides); (2) lines 102-106 cite p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) with lines 112-873 and symbol p521_ge_set_gej vs var variant; p521_ge_to_bytes, but permalink #L112-L144 (omitting lines 145-873 where p521_ge_to_bytes resides)."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which analyze C runtime behavior rather than the mismatched line-range and permalink anchors in GRV-073565."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "242-567"
    symbol: "p521_scalar_get_b66 and p521_scalar_cmov"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L242-L567"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "112-873"
    symbol: "p521_ge_set_gej and p521_ge_to_bytes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L112-L873"
evidence_receipts:
  - claim: "GRV-073565 lines 90-94 pair lines 242-567 with permalink #L555-L567 on p521/src/scalar_impl.h."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static comparison of GRV-073565 frontmatter against libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "GRV-073565 lines 102-106 pair lines 112-873 with permalink #L112-L144 on p521/src/group_impl.h."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static comparison of GRV-073565 frontmatter against libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-073565"
    note: "Merged graveyard record with two lines-versus-permalink anchor mismatches at lines 90-94 and 102-106."
follow_ups:
  - title: "Verify p521_scalar_cmov copies all 9 scalar limbs under constant-time mask"
    question: "In p521/src/scalar_impl.h lines 555-567, confirm that p521_scalar_cmov conditionally updates all nine limbs using bitwise masking without branches on flag."
    why: "Confirms constant-time scalar selection across the full 521-bit representation."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Check whether extrakeys/main_impl.h clears temporary secret key buffers after keypair create"
    question: "In p521/src/modules/extrakeys/main_impl.h, verify that secp521r1_keypair_create explicitly zeroes local secret scalars and byte buffers on both success and failure."
    why: "Confirms temporary key material is not left on the stack after keypair initialization."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
---

## What the text says

Lines 90 to 94 of the merged null-result note cite `p521/src/scalar_impl.h` lines 242 to 567 for `p521_scalar_get_b66` and `p521_scalar_cmov`. Lines 102 to 106 cite `p521/src/group_impl.h` lines 112 to 873 for `p521_ge_set_gej` and `p521_ge_to_bytes`.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. On both entries, the stated line range contradicts the GitHub URL fragment in the same citation block: `242-567` links only to `#L555-L567` (omitting 313 lines, including `p521_scalar_get_b66`), and `112-873` links only to `#L112-L144` (omitting 729 lines, including `p521_ge_to_bytes`).

## Does it matter

Reviewers following either citation link never reach `p521_scalar_get_b66` or `p521_ge_to_bytes`, two of the functions explicitly named in the citation symbols and summary.

## What would fix it

Split each citation into separate entries for each function (with matching `lines` and URL anchors) or update the URL anchors on lines 94 and 106 to `#L242-L567` and `#L112-L873`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `GRV-073565` against `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **Citation 1 (`GRV-073565` lines 90–94):**
   - `path: "p521/src/scalar_impl.h"` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`)
   - `lines: "242-567"`, `symbol: "p521_scalar_get_b66 and p521_scalar_cmov"`
   - `permalink:` ends with `#L555-L567`, omitting lines 242–554 (313 lines, including `p521_scalar_get_b66` at line 242).

2. **Citation 2 (`GRV-073565` lines 102–106):**
   - `path: "p521/src/group_impl.h"` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`)
   - `lines: "112-873"`, `symbol: "p521_ge_set_gej vs var variant; p521_ge_to_bytes"`
   - `permalink:` ends with `#L112-L144`, omitting lines 145–873 (729 lines, including `p521_ge_to_bytes` at lines 865–873).
