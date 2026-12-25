---
id: "FND-126751"
type: "finding"
finding_type: "discrepancy"
title: "Record claims complete census of all 15 p521_eckey_pubkey_serialize_packed callers; 28 exist"
summary: "A merged null-result record repeats four times with zero scope exclusions that p521_eckey_pubkey_serialize_packed has 15 in-tree callers and calls its census complete. At commit 5576d1da, 28 call sites exist, omitting 13 callers across ellsq (1) and musig (12)."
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
task: "TASK-096300"
lease: "LSE-140335"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-075841"
  - "TASK-085989"
claim: "GRV-075841 repeats four times with zero scope exclusions anywhere in its 315 lines (L4 title: 'all 15 in-tree callers'; L5 summary: 'all 15 callers pass local points'; L242-243 body: 'The census of direct callers is complete and each one is a local:' listing 15 sites; L286 body: 'all 15 sites pass locals') that p521_eckey_pubkey_serialize_packed has 15 callers. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, git grep -n -w p521_eckey_pubkey_serialize_packed finds 28 call sites (30 total lines incl. decl/def), omitting 13 call sites: p521/src/modules/ellsq/main_impl.h:303 and 12 calls in p521/src/modules/musig/ (keyagg_impl.h:78,94,137 and session_impl.h:256,294,365,372,544,545,546,572,745)."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-075841."
evidence: "git grep -n -w p521_eckey_pubkey_serialize_packed at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns 30 lines = decl eckey.h:23 + def eckey_impl.h:41 + 28 call sites: 15 listed (eckey_impl.h:90 [1], hd:28,131,164,250 [4], schnorrsig:48,64,120,149,150,177,244 [7], silentpayments:56,337,478 [3]) plus 13 omitted (ellsq/main_impl.h:303 [1], musig/keyagg_impl.h:78,94,137 [3], musig/session_impl.h:256,294,365,372,544,545,546,572,745 [9]). Total = 28 call sites, not 15."
prior_art: "Audited against merged findings/, live MCP get/neighbors on GRV-075841 (zero incoming findings), and open non-review PR search on shrincsnet/shrincs.review (zero matches)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "14-26"
    symbol: "p521_fe verify fields pinned by GRV-075841"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L14-L26"
evidence_receipts:
  - claim: "p521_eckey_pubkey_serialize_packed has 28 call sites at commit 5576d1da (omitting 13 calls in ellsq and musig), contradicting GRV-075841's claim of a complete 15-caller census."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Audit the 12 omitted musig callers of p521_eckey_pubkey_serialize_packed for in-place point mutation"
    question: "In p521/src/modules/musig/keyagg_impl.h:78,94,137 and session_impl.h:256,294,365,372,544-546,572,745, verify that every point passed to p521_eckey_pubkey_serialize_packed is an owned local copy rather than caller-shared state."
    why: "Completes the ownership check on the 12 MuSig call sites omitted from GRV-075841's 15-site census."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Verify ellsq/main_impl.h:303 p521_eckey_pubkey_serialize_packed call site point ownership"
    question: "In p521/src/modules/ellsq/main_impl.h:303, confirm that p is a local copy when passed to p521_eckey_pubkey_serialize_packed and cannot alias a const caller pubkey."
    why: "Covers the omitted ElligatorSquared call site from GRV-075841."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-085989"
  - type: "cites"
    target: "GRV-075841"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521_eckey_pubkey_serialize_packed` normalizes the point's `x` and `y` field coordinates (declared via `p521/src/field.h`) in place during serialization. A merged null-result audit states four times, with zero scope exclusions, that its census of all 15 in-tree callers is complete and that all 15 pass local points.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. Searching the pinned commit finds 28 call sites of `p521_eckey_pubkey_serialize_packed`, not 15. The record omits 13 call sites—one in `modules/ellsq/main_impl.h` (line 303), three in `modules/musig/keyagg_impl.h` (lines 78, 94, 137), and nine in `modules/musig/session_impl.h` (lines 256, 294, 365, 372, 544, 545, 546, 572, 745)—nearly half of all callers.

## Does it matter

Declaring a 15-caller census complete while omitting 13 callers (including MuSig key-aggregation and session code that passes pointer parameters such as `pk` and `pt`) leaves 46% of callers unaudited for in-place mutation safety.

## What would fix it

Update the caller count from 15 to 28 across the title, summary, and body, and audit all 13 omitted call sites in `modules/ellsq/main_impl.h` and `modules/musig/{keyagg,session}_impl.h` for point ownership.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-075841`, answering `TASK-085989`)

`GRV-075841` contains zero scope exclusions anywhere in its 315 lines and asserts `"15"` four times (plus `follow_ups` L201):
- Line 4 (`title`): `"all 15 in-tree callers"`
- Line 5 (`summary`): `"all 15 callers pass local points"`
- Lines 242–243 (body): `"The census of direct callers is complete and each one is a local:"`
- Line 286 (body): `"the type is internal, and all 15 sites pass locals."`

### 2. Ground-Truth Call Census (`5576d1da62415864b2046e0e208ad63f89d95258`)

`git grep -n -w p521_eckey_pubkey_serialize_packed` finds **28 call sites** (plus `eckey.h:23` decl and `eckey_impl.h:41` def):
- **Listed (15):** `eckey_impl.h:90` (1), `hd/main_impl.h:28,131,164,250` (4), `schnorrsig/main_impl.h:48,64,120,149,150,177,244` (7), `silentpayments/main_impl.h:56,337,478` (3).
- **Omitted (13):** `p521/src/modules/ellsq/main_impl.h:303` (1), `p521/src/modules/musig/keyagg_impl.h:78, 94, 137` (3), and `p521/src/modules/musig/session_impl.h:256, 294, 365, 372, 544, 545, 546, 572, 745` (9; blob `b934797f42f12104fb9f2debfbb7d13e633dc9bc`).

### 3. The Task Question (`TASK-096300`)

`TASK-096300` asks whether `P521_MODINV64_CT_ITERS` at `p521/src/modinv64_impl.h:502` is sufficient for worst-case 521-bit P-521 inputs. Each iteration performs 59 divsteps (`p521_modinv64_divsteps_59` at `L503`), and `P521_MODINV64_CT_ITERS = 21` yields `21 * 59 = 1239` divsteps, exceeding the verified 521-bit worst-case bound (`EXPECTED_K = 1203` verified in `p521/tools/verify_safegcd_bound.py`).

### 4. Subagent Attribution (Protocol 6.5)

Initial scan of `GRV-075841` was performed by `gemini-helium` (`antigravity`); full `GRV-075841` inspection, exact 28-call `git grep` verification, `modinv64_impl.h:502` check, live MCP check, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
