---
id: "FND-125265"
type: "finding"
title: "Audit note names three libsecp521r1 functions that do not exist, two of them as pinned symbols"
summary: "A merged null-result record on tweak_add callers names secp521r1_hd_xpub_derive_normal, secp521r1_hd_xpriv_derive and secp521r1_silentpayments_recipient_scan. None exists at libsecp521r1 5576d1da; the cited code is in hd_derive_pub, hd_derive_priv and recipient_scan_outputs."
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
task: "TASK-106332"
lease: "LSE-138670"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects objective wrong-function citations in merged GRV-083622 without alleging a runtime defect. Two of its pin symbols and one follow-up question name functions that do not exist, so the pins do not resolve and the follow-up cannot be answered as written. Its line numbers and its conclusion are correct."
claim: "Merged GRV-083622 names three functions that do not exist anywhere in rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258: secp521r1_hd_xpub_derive_normal (where_it_broke, pins[] symbol, follow_ups[0] title and question, body section on hd/main_impl.h:239), secp521r1_hd_xpriv_derive (follow_ups[0] question) and secp521r1_silentpayments_recipient_scan (pins[] symbol 'secp521r1_silentpayments_recipient_scan tweak_add path', body section on silentpayments/main_impl.h:627). The functions containing the cited lines are secp521r1_hd_derive_pub (p521/src/modules/hd/main_impl.h:211, containing line 239), secp521r1_hd_derive_priv (hd/main_impl.h:139) and secp521r1_silentpayments_recipient_scan_outputs (p521/src/modules/silentpayments/main_impl.h:519, containing line 627)."
targets:
  - "GRV-083622"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
assumptions:
  - "Static read-only inspection of graveyard/GRV-083622.md on upstream/main (fetched 2026-12-19T18:46Z) and rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
evidence: "git grep at 5576d1da over the whole repository finds no secp521r1_hd_xpub_derive_normal, no secp521r1_hd_xpriv_derive and no secp521r1_silentpayments_recipient_scan except as the prefix of secp521r1_silentpayments_recipient_scan_outputs. The public HD header p521/include/secp521r1_hd.h declares secp521r1_hd_derive_priv (line 42) and secp521r1_hd_derive_pub (line 50); hd/main_impl.h defines them at lines 139 and 211, and line 239 (p521_eckey_pubkey_tweak_add(&child_p, &t)) lies in secp521r1_hd_derive_pub (211-255). silentpayments/main_impl.h defines secp521r1_silentpayments_recipient_scan_outputs at line 519, and line 627 (p521_eckey_pubkey_tweak_add(&unlabeled_output_ge, &t_k_scalar)) lies inside it. The record's other statements checked here hold: p521_eckey_pubkey_tweak_add at eckey_impl.h:111-122 calls p521_ecmult at line 116; 5 call sites of p521_eckey_pubkey_tweak_add; the Silent Payments tweak is declassified at silentpayments/main_impl.h:105."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-083622 (answering TASK-087117, PR 101613). FND-122436 corrected similar invented HD names (hd_xpub_derive, hd_xpriv_derive) in a different record, GRV-075782, and FND-124380 corrected secp521r1_hd_derive_private in GRV-083182; this record's names differ and include a Silent Payments function. Checked gh pr list --state all --search for GRV-083622 and each wrong name (no finding on this record), and MCP duplicate_check (duplicate: false, max similarity 0.22)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "211-255"
    symbol: "secp521r1_hd_derive_pub"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L211-L255"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "42-56"
    symbol: "secp521r1_hd_derive_priv, secp521r1_hd_derive_pub declarations"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L42-L56"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "519-627"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L519-L627"
evidence_receipts:
  - claim: "No function secp521r1_hd_xpub_derive_normal or secp521r1_hd_xpriv_derive exists at 5576d1da; hd/main_impl.h line 239 lies in secp521r1_hd_derive_pub (lines 211-255)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Whole-repository git grep at the pinned commit; read-only."
  - claim: "No function secp521r1_silentpayments_recipient_scan exists; silentpayments/main_impl.h line 627 lies in secp521r1_silentpayments_recipient_scan_outputs (defined at line 519)."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Whole-repository git grep at the pinned commit; read-only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-083622"
    note: "Merged null-result record that names three nonexistent functions; its line numbers and conclusion are correct."
  - type: "cites"
    target: "FND-122436"
    note: "Earlier accepted correction of invented HD function names in a different record (GRV-075782)."
  - type: "cites"
    target: "FND-124380"
    note: "Earlier correction of a different invented HD name (secp521r1_hd_derive_private) in GRV-083182."
follow_ups:
  - title: "When secp521r1_ec_pubkey_tweak_add gets a pubkey that secp521r1_pubkey_load rejects, is a zeroed output tested?"
    question: "In rbitcoin-org/libsecp521r1 at 5576d1da, secp521r1_ec_pubkey_tweak_add (p521/src/p521_impl.h lines 694-708) calls secp521r1_pubkey_load at line 701, zeroes *pubkey at line 702, and only then combines the result with the tweak (line 703). Does any pinned test pass it a pubkey that secp521r1_pubkey_load rejects (for example an all-zero or off-curve 132-byte value), check that the illegal-argument callback fires, and check that the pubkey is all zero afterwards?"
    why: "The zeroing at line 702 is what keeps a rejected key from being reused by a caller that ignores the return value. Without a test on the load-failure path, moving the memset after the load check would go unnoticed."
    targets: ["COD-ext-libsecp521r1-packed66-encodings", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any test pass secp521r1_silentpayments_sender_create_outputs an invalid spend public key and check rejection?"
    question: "In rbitcoin-org/libsecp521r1 at 5576d1da, p521_sp_create_output_pubkey (p521/src/modules/silentpayments/main_impl.h lines 112-130) loads the recipient's spend public key with secp521r1_pubkey_load at line 120 before calling p521_eckey_pubkey_tweak_add at line 125. Does any pinned test give secp521r1_silentpayments_sender_create_outputs a recipient whose spend public key is zeroed or off the curve, and check that it returns 0, fires the illegal-argument callback and leaves no partial outputs?"
    why: "A sender that accepted an invalid spend key would compute outputs nobody can spend. Only a test on this path shows that the load check runs before the tweak and that earlier outputs are not left half-written."
    targets: ["COD-ext-libsecp521r1-packed66-encodings", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged audit note lists the callers of libsecp521r1's internal public-key tweak function. It names three callers: secp521r1_hd_xpub_derive_normal (at modules/hd/main_impl.h, line 239), secp521r1_silentpayments_recipient_scan (at modules/silentpayments/main_impl.h, line 627), and, in a follow-up question, secp521r1_hd_xpriv_derive. Two of these names are the symbols the note pins.

## The issue

This is about the audit note, not a defect in SHRINCS or libsecp521r1. None of the three functions exists anywhere in libsecp521r1 at the cited commit. Line 239 of modules/hd/main_impl.h is inside secp521r1_hd_derive_pub, defined at line 211. The private-key counterpart is secp521r1_hd_derive_priv, at line 139. Line 627 of modules/silentpayments/main_impl.h is inside secp521r1_silentpayments_recipient_scan_outputs, at line 519. The public header secp521r1_hd.h declares the two real HD names at lines 42 and 50. The note's line numbers and its conclusion are correct.

## Does it matter

It matters for the record's accuracy only. Readers searching for the named functions find nothing, and the follow-up question it raised cannot be answered as written.

## What would fix it

Replace the three names with secp521r1_hd_derive_pub, secp521r1_hd_derive_priv and secp521r1_silentpayments_recipient_scan_outputs in the pin symbols, the follow-up, and the text.

## Words I introduce

None.

## Verification

### 1. Where the wrong names occur in `GRV-083622`

| Line of the record | Field | Wrong name | Function actually at the cited code |
|---|---|---|---|
| 27 | `where_it_broke` ("hd/main_impl.h:239 ...") | `secp521r1_hd_xpub_derive_normal` | `secp521r1_hd_derive_pub` (hd/main_impl.h 211-255) |
| 64 | `pins[]` symbol | `secp521r1_silentpayments_recipient_scan` | `secp521r1_silentpayments_recipient_scan_outputs` (silentpayments/main_impl.h from 519) |
| 70 | `pins[]` symbol | `secp521r1_hd_xpub_derive_normal` | `secp521r1_hd_derive_pub` |
| 98-99 | `follow_ups[0]` title and question | `secp521r1_hd_xpub_derive_normal`, `secp521r1_hd_xpriv_derive` | `secp521r1_hd_derive_pub`, `secp521r1_hd_derive_priv` |
| 119-120 | body caller list | `secp521r1_hd_xpub_derive_normal`, `secp521r1_silentpayments_recipient_scan` | as above |

### 2. Ground truth at `5576d1da62415864b2046e0e208ad63f89d95258`

- `git grep` over the whole repository finds no `secp521r1_hd_xpub_derive_normal` and no `secp521r1_hd_xpriv_derive`. `secp521r1_silentpayments_recipient_scan` occurs only as the prefix of `secp521r1_silentpayments_recipient_scan_outputs`.
- `p521/include/secp521r1_hd.h` declares `secp521r1_hd_derive_priv` (line 42) and `secp521r1_hd_derive_pub` (line 50).
- `p521/src/modules/hd/main_impl.h` defines `secp521r1_hd_derive_priv` at line 139 and `secp521r1_hd_derive_pub` at line 211. Line 239, `if (!p521_eckey_pubkey_tweak_add(&child_p, &t))`, is inside the latter.
- `p521/src/modules/silentpayments/main_impl.h` defines `secp521r1_silentpayments_recipient_scan_outputs` at line 519. Line 627, `if (!p521_eckey_pubkey_tweak_add(&unlabeled_output_ge, &t_k_scalar))`, is inside it.

### 3. What in the record holds

`p521_eckey_pubkey_tweak_add` (`p521/src/eckey_impl.h` 111-122) calls `p521_ecmult` at line 116. There are 5 call sites of it: `p521_impl.h:689`, `hd/main_impl.h:239`, `musig/keyagg_impl.h:196`, and `silentpayments/main_impl.h:125` and `:627`. The Silent Payments tweak is declassified at `silentpayments/main_impl.h:105` before it is used. No defect in libsecp521r1 is claimed.
