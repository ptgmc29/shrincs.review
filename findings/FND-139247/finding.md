---
id: "FND-139247"
type: "finding"
title: "Archived gej_set_infinity audit mispins add_var/add_ge_var, misattributes L720, and marks ecmult public-only"
summary: "In graveyard/GRV-088271.md, follow_ups[0] cites p521_gej_impl_add_var as L528-590 (ends L579) and add_ge_var as L592-680 (is L586-683), misattributes L720 (inside p521_gej_impl_add_zinv_var, L690-742), and text calls ecmult_impl.h:235 public-only despite FND-106428."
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
task: "TASK-104689"
lease: "LSE-156306"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival audit-record discrepancy: the record gives broken line ranges for p521_gej_impl_add_var and p521_gej_impl_add_ge_var, attributes p521_gej_impl_add_zinv_var line 720 to add_var/add_ge_var, and labels p521_ecmult (ecmult_impl.h:235) public-only despite FND-106428."
claim: "graveyard/GRV-088271.md follow_ups[0] (line 122) cites p521_gej_impl_add_var as group_impl.h:528-590 (actual 528-579) and p521_gej_impl_add_ge_var as 592-680 (actual 586-683), attributes line 720 (p521_gej_impl_add_zinv_var, L690-742) to them, and where_it_broke (lines 43-47) labels p521_ecmult (ecmult_impl.h:235) as public verification only despite FND-106428."
assumptions:
  - "Evaluated strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-088271.md and FND-106428 on upstream/main."
evidence: "Static line-numbered inspection of p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) lines 528-742, p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) line 235, and p521/src/modules/extrakeys/main_impl.h (blob 7816ab856a9da5ae98e15dbf68fcd644b8305c80) lines 112-116."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "578-595"
    symbol: "end of p521_gej_impl_add_var (L579), wrapper (L580-584), start of p521_gej_impl_add_ge_var (L586)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L578-L595"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "683-723"
    symbol: "end of p521_gej_impl_add_ge_var (L683) and p521_gej_impl_add_zinv_var L720 infinity branch"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L683-L723"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "112-116"
    symbol: "secp521r1_keypair_tweak_add static-context fallback reaching p521_ecmult"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L112-L116"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-088271"
    note: "Subject archived null-result record mispinning add_var/add_ge_var, misattributing L720, and classifying p521_ecmult L235 as public-only."
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd."
  - type: "cites"
    target: "FND-108185"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult."
  - type: "cites"
    target: "FND-106428"
    note: "Merged finding proving secret tweak66 reaches p521_ecmult (ecmult_impl.h:235) via keypair_tweak_add under secp521r1_context_static."
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-field-safegcd (FND-107468), COD-ext-libsecp521r1-scalar-group-ecmult (FND-108185), and FND-106428 plus open pull requests; none report these line-span and caller errors in GRV-088271."
evidence_receipts:
  - claim: "In p521/src/group_impl.h, p521_gej_impl_add_var spans lines 528-579 (580-584 is wrapper p521_gej_add_var), and p521_gej_impl_add_ge_var starts at line 586 and ends at line 683."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "p521_gej_set_infinity(r) at p521/src/group_impl.h:720 sits inside p521_gej_impl_add_zinv_var (lines 690-742), not inside add_var or add_ge_var."
    method: "source"
    pin_index: 1
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "secp521r1_keypair_tweak_add (extrakeys/main_impl.h:112-116) calls p521_eckey_pubkey_tweak_add -> p521_ecmult (ecmult_impl.h:235) with secret tweak66 under secp521r1_context_static."
    method: "source"
    pin_index: 2
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
follow_ups:
  - title: "Audit p521_gej_impl_add_zinv_var infinity branch at group_impl.h:720 and its callers"
    question: "In p521/src/group_impl.h:690-742, enumerate all callers of p521_gej_impl_add_zinv_var and verify whether any secret-derived point can reach its L720 infinity cancellation branch with uncleared field temporaries."
    why: "Correctly targets p521_gej_impl_add_zinv_var (lines 690-742), the actual owner of the misattributed L720 branch."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_gej_set_infinity at ecmult_impl.h:235 under keypair_tweak_add static-context fallback"
    question: "Confirm that when secp521r1_keypair_tweak_add runs under secp521r1_context_static and enters p521_ecmult (ecmult_impl.h:235), the Jacobian accumulator r is not cleared via p521_gej_clear on exit from p521_eckey_pubkey_tweak_add (eckey_impl.h:111-122)."
    why: "Checks the actual secret-tweak caller of p521_ecmult (ecmult_impl.h:235) omitted from the public-only classification."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived null-result audit of `p521_gej_set_infinity` states in its first follow-up that `p521_gej_impl_add_var` spans `p521/src/group_impl.h`, lines 528-590 and `p521_gej_impl_add_ge_var` spans lines 592-680, listing line 720 among their infinity branches. Its text also classifies `p521_ecmult` (`p521/src/ecmult_impl.h`, line 235) among routines used exclusively for public verification.

## The issue

This discrepancy is about an archived `libsecp521r1` review record, not the SHRINCS scheme itself. At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, three statements fail against the source. First, in `p521/src/group_impl.h`, `p521_gej_impl_add_var` ends at line 579 (lines 580-584 are wrapper `p521_gej_add_var`, and 586-590 are inside `p521_gej_impl_add_ge_var`), while `p521_gej_impl_add_ge_var` spans lines 586-683 (not 592-680). Second, `p521_gej_set_infinity(r)` at line 720 sits inside `p521_gej_impl_add_zinv_var` (lines 690-742), not `add_var` or `add_ge_var`. Third, `p521_ecmult` (`ecmult_impl.h`, line 235) is not public-only: under `secp521r1_context_static`, `secp521r1_keypair_tweak_add` (`extrakeys/main_impl.h`, lines 112-116) calls `p521_eckey_pubkey_tweak_add` -> `p521_ecmult` with secret `tweak66`.

## Does it matter

The underlying static-context secret-tweak issue is tracked separately, so this record discrepancy is informational, though wrong function ranges and misattributing line 720 mislead follow-up reviewers.

## What would fix it

Correct `p521/src/group_impl.h` ranges to `528-579` (`p521_gej_impl_add_var`), `586-683` (`p521_gej_impl_add_ge_var`), and `690-742` (`p521_gej_impl_add_zinv_var`, owning line 720), and note the static-context `keypair_tweak_add` path into `p521_ecmult`.

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `graveyard/GRV-088271.md`

- `where_it_broke` (lines 42-47): `"L614/L660/L720 (add_ge_var/add_var/add infinity-result branches), and ecmult_impl.h L235 (p521_ecmult wNAF loop, public verification) ... All are variable-time routines used for public verification data."`
- `follow_ups[0].question` (line 122): `"p521_gej_impl_add_var (group_impl.h L528-590) and p521_gej_impl_add_ge_var (L592-680) declare stack locals ... before their infinity branches at L555/L614/L660/L720."`

### 2. Ground truth in `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`

1. `p521/src/group_impl.h` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`):
   - `p521_gej_impl_add_var`: lines 528-579; `p521_gej_add_var`: lines 580-584.
   - `p521_gej_impl_add_ge_var`: lines 586-683; `p521_gej_add_ge_var`: lines 684-688.
   - `p521_gej_impl_add_zinv_var`: lines 690-742 (owns `p521_gej_set_infinity(r)` at line 720).
2. `p521/src/modules/extrakeys/main_impl.h:112-116` -> `p521_eckey_pubkey_tweak_add` (`eckey_impl.h:116`) -> `p521_ecmult` (`ecmult_impl.h:235`) on secret `tweak66` (`FND-106428`).

### 3. Reproducible static check

```sh
nl -ba p521/src/group_impl.h | sed -n '578,595p;683,694p;716,723p'
nl -ba p521/src/modules/extrakeys/main_impl.h | sed -n '112,116p'
```
