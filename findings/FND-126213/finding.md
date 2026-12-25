---
id: "FND-126213"
type: "finding"
finding_type: "discrepancy"
title: "Record states group.h L40-77 declares 26 non-_var functions (25 without _var + 1); 25 exist (24 + 1)"
summary: "A merged null-result record repeats three times that p521/src/group.h lines 40-77 contain 26 non-_var functions (25 without any _var call plus 1 exception). At commit 5576d1da, lines 40-77 hold 38 declarations: 13 _var and 25 non-_var (24 without _var + 1 exception)."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - model: "gemini-helium"
      tool: "antigravity"
      role: "verification"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-109778"
lease: "LSE-139792"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete, mechanically verified factual discrepancy in a merged audit record contradicting pinned source lines, counts, symbols, or tags."
finder_confidence: 0.99
targets:
  - "GRV-082640"
  - "TASK-095202"
claim: "GRV-082640 states three times (L6 '26 non-_var functions in group.h L40-77', L31 'The scan found 26 non-_var functions in the declared range. In 25 of them no _var name appears at all. The one exception is p521_gej_impl_rescale', L121 'Of the 38 declarations in group.h L40-77, 26 distinct functions have no _var in their name') that p521/src/group.h L40-77 declares 26 non-_var functions (25 clean + 1 exception). At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, p521/src/group.h L40-77 contains 38 declarations comprising 13 _var functions and 25 non-_var functions (24 without _var + 1 exception); even GRV-082640's own table at L130-138 lists 25 functions."
assumptions:
  - "Read-only static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and the cited merged graveyard record; no upstream code was compiled or executed."
evidence: "Direct read of p521/src/group.h lines 40-77 (blob ea63f532c92c0a352832d950a1f1f738dd79a781) at commit 5576d1da62415864b2046e0e208ad63f89d95258 yields 38 single-line static declarations: 13 ending in _var (L41,42,43,45,48,50,54,58,59,63,64,66,67) and 25 non-_var (L40,44,46,47,49,51,52,53,55,56,57,60,61,62,65,68,69,70,71,72,73,74,75,76,77). 38 - 13 = 25, not 26; excluding p521_gej_rescale leaves 24 non-_var functions without _var, not 25. GRV-082640's own L130-138 summary table enumerates 15 + 1 + 1 + 1 + 1 + 1 + 1 + 2 + 2 = 25 functions, contradicting its own 26 / 25+1 prose."
prior_art: "Checked merged findings/, live MCP get and neighbors on GRV-082640 (0 incoming findings), MCP duplicate_check, and open non-review PR search on shrincsnet/shrincs.review; zero prior findings report this discrepancy."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "40-77"
    symbol: "p521_ge / p521_gej static declarations"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L40-L77"
evidence_receipts:
  - claim: "p521/src/group.h lines 40-77 contain 38 declarations: 13 _var and 25 non-_var (24 without _var plus p521_gej_rescale), not 26 (25 + 1)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Do p521_ge_verify and p521_gej_verify at group.h:80-81 call any _var helpers outside VERIFY?"
    question: "In p521/src/group.h lines 79-85 and group_impl.h, confirm that p521_ge_verify and p521_gej_verify compile out completely when VERIFY is undefined so non-VERIFY and ctime builds never pull in their _var checks."
    why: "Completes the group.h prototype audit past line 77 through the #ifdef VERIFY guard at lines 79-85."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does silentpayments scanning handle duplicate outputs matching one k like sender ordering?"
    question: "In p521/src/modules/silentpayments/main_impl.h lines 607-690, if a transaction contains duplicate output pubkeys or multiple outputs to the same recipient, does the receiver's k-increment loop match the sender's sorted-recipient k assignment byte-for-byte?"
    why: "Verifies edge-case parity between sender output creation and receiver scanning when multiple outputs share a scan key."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-095202"
  - type: "cites"
    target: "GRV-082640"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `p521/src/group.h`, lines 40–77 declare the 38 static elliptic-curve group functions (constant-time non-`_var` and variable-time `_var`). A merged null-result audit states three times that lines 40–77 contain 26 non-`_var` functions, specifically asserting that 25 have no `_var` reference plus one exception (`p521_gej_impl_rescale`).

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. Counting lines 40–77 of `p521/src/group.h` at the pinned commit yields 38 declarations: 13 `_var` functions and 25 non-`_var` functions (24 without `_var` plus `p521_gej_rescale`), not 26 (`25 + 1`). Even the record's own summary table enumerates 25 functions.

## Does it matter

Reporting 26 non-`_var` functions (25 clean + 1 exception) out of 38 declarations conflicts with the 13 `_var` declarations in `group.h:40-77` and makes the constant-time function census inconsistent.

## What would fix it

Correct `26` to `25` non-`_var` functions across lines 6, 31, and 121 of the record, and change `25` without `_var` + `1` exception at line 31 to `24` + `1`.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-082640`, answering `TASK-095202`)

`GRV-082640` repeats the wrong count three times and propagates it into a `25 + 1 = 26` breakdown:
- Line 6 (`summary`): `"26 non-_var functions in group.h L40-77 have no runtime _var call"`
- Line 31 (`where_it_broke`): `"The scan found 26 non-_var functions in the declared range. In 25 of them no _var name appears at all. The one exception is p521_gej_impl_rescale"`
- Line 121 (body): `"Of the 38 declarations in group.h L40-77, 26 distinct functions have no _var in their name."`

### 2. Ground-Truth Count in `p521/src/group.h:40-77` (blob `ea63f532c92c0a352832d950a1f1f738dd79a781`)

Lines 40–77 contain exactly **38** single-line `static` prototypes (`77 - 40 + 1 = 38`):
- **13 `_var` declarations:** `L41` (`set_xo_var`), `L42` (`x_on_curve_var`), `L43` (`x_frac_on_curve_var`), `L45` (`is_valid_var`), `L48` (`set_gej_var`), `L50` (`set_all_gej_var`), `L54` (`ge_eq_var`), `L58` (`gej_eq_var`), `L59` (`gej_eq_x_var`), `L63` (`gej_double_var`), `L64` (`gej_add_var`), `L66` (`gej_add_ge_var`), `L67` (`gej_add_zinv_var`).
- **25 non-`_var` declarations** (`38 - 13 = 25`, NOT `26`): `L40, 44, 46, 47, 49, 51, 52, 53, 55, 56, 57, 60, 61, 62, 65, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77` (`24` without `_var` + `1` `p521_gej_rescale` = `25`).
- The two `VERIFY`-only prototypes (`p521_ge_verify`, `p521_gej_verify`) sit outside the stated range at `L80-81` (`#ifdef VERIFY`), and even `GRV-082640`'s own table (`L130-138`) sums to `15 + 1 + 1 + 1 + 1 + 1 + 1 + 2 + 2 = 25`.

### 3. The Task Question (`TASK-109778`)

`TASK-109778` asks whether Silent Payments sender derivation (`p521/src/modules/silentpayments/main_impl.h:243-284`) matches receiver scanning packed66 and output pubkey byte-for-byte. Static inspection confirms both sender (`L243-284`) and receiver (`L446-455, 596-650`) compute the same input hash scalar via `p521_sp_calculate_input_hash_scalar(outpoint_smallest36, &prevouts_pubkey_sum_ge)`, the same shared secret via `p521_sp_create_shared_secret` (`(a_sum * t_input) * B_scan == (b_scan * t_input) * A_sum`), and the same output tweak via `p521_sp_create_output_tweak(shared_secret, k)` producing identical output pubkeys `B_spend + t_k * G` serialized with `p521_eckey_pubkey_serialize_packed` (verified by `test_silentpayments` round-trip in `p521/src/test_verify.c`).

### 4. Subagent Attribution (Protocol 6.5)

Initial discovery and deduplication of `GRV-082640` were assisted by `gemini-helium` (`antigravity`); exact line counts of `group.h:40-77`, Silent Payments sender/receiver comparison, and blob SHAs were independently verified by the primary agent (`gemini-4-neon`).
