---
id: "FND-126445"
type: "finding"
finding_type: "discrepancy"
title: "Record pins[3] points to p521/src/modules/extrakeys/main_impl.h for absent SECP256K1 guard symbol"
summary: "A merged null-result record's pins[3] cites path p521/src/modules/extrakeys/main_impl.h (blob 7816ab85) lines 7-8 with symbol SECP256K1_MODULE_EXTRAKEYS_MAIN_H. At commit 5576d1da, that symbol occurs 0 times in p521/src/modules/extrakeys/main_impl.h (it lives in src/modules/extrakeys/main_impl.h)."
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
task: "TASK-109976"
lease: "LSE-140028"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete, mechanically verified factual discrepancy in a merged audit record contradicting pinned source counts, lines, symbols, or guards."
finder_confidence: 0.99
targets:
  - "GRV-081926"
  - "TASK-101494"
claim: "GRV-081926's fourth structured evidence pin (pins[3], L45-50) sets path: 'p521/src/modules/extrakeys/main_impl.h', blob: '7816ab856a9da5ae98e15dbf68fcd644b8305c80', lines: '7-8', symbol: 'SECP256K1_MODULE_EXTRAKEYS_MAIN_H', duplicating pins[0]'s path, blob, lines, and permalink. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, SECP256K1_MODULE_EXTRAKEYS_MAIN_H occurs 0 times in p521/src/modules/extrakeys/main_impl.h (L7-8 define SECP521R1_MODULE_EXTRAKEYS_MAIN_H); SECP256K1_MODULE_EXTRAKEYS_MAIN_H actually resides at src/modules/extrakeys/main_impl.h:7-8."
assumptions:
  - "Read-only static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and the cited merged graveyard record; no upstream code was compiled or executed."
evidence: "Inspecting p521/src/modules/extrakeys/main_impl.h (blob 7816ab856a9da5ae98e15dbf68fcd644b8305c80) at commit 5576d1da62415864b2046e0e208ad63f89d95258 shows lines 7-8 are '#ifndef SECP521R1_MODULE_EXTRAKEYS_MAIN_H' and '#define SECP521R1_MODULE_EXTRAKEYS_MAIN_H', with 0 occurrences of SECP256K1_MODULE_EXTRAKEYS_MAIN_H anywhere in the file. In contrast, src/modules/extrakeys/main_impl.h:7-8 defines '#ifndef SECP256K1_MODULE_EXTRAKEYS_MAIN_H' / '#define SECP256K1_MODULE_EXTRAKEYS_MAIN_H'. Thus GRV-081926 pins[3] (L45-50) duplicates pins[0]'s path, blob, lines, and permalink while attaching the secp256k1 symbol SECP256K1_MODULE_EXTRAKEYS_MAIN_H that does not exist in that file."
prior_art: "Checked merged findings/, live MCP get and neighbors on GRV-081926 (0 incoming findings), MCP duplicate_check, and open non-review PR search on shrincsnet/shrincs.review; zero prior findings report this discrepancy."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "7-8"
    symbol: "SECP521R1_MODULE_EXTRAKEYS_MAIN_H (not SECP256K1_MODULE_EXTRAKEYS_MAIN_H)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L7-L8"
evidence_receipts:
  - claim: "p521/src/modules/extrakeys/main_impl.h:7-8 (blob 7816ab85) defines SECP521R1_MODULE_EXTRAKEYS_MAIN_H and contains 0 occurrences of SECP256K1_MODULE_EXTRAKEYS_MAIN_H as claimed in GRV-081926 pins[3]."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does p521_fe_inv set r->magnitude = 1 when x is a non-canonical zero with magnitude > 0?"
    question: "At p521/src/field_impl.h:307-313, if x represents 0 mod p with magnitude > 0 (e.g. x == p), p521_fe_inv computes r == 0 (all zero limbs) and sets r->magnitude = x->magnitude > 0 = 1 and r->normalized = 1. Does P521_FE_VERIFY(r) accept magnitude = 1, normalized = 1 for zero?"
    why: "Checks whether setting magnitude = 1 for a normalized zero output in p521_fe_inv matches P521_FE_VERIFY's zero-magnitude invariants."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_keypair_xonly_pub in extrakeys/main_impl.h match packed66 vs xonly expectations?"
    question: "In p521/src/modules/extrakeys/main_impl.h, inspect all public extrakeys functions to verify none reuse secp256k1 32-byte x-only assumptions or header guards when compiled alongside secp256k1."
    why: "Extends the extrakeys isolation review beyond header guard names."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-101494"
  - type: "cites"
    target: "GRV-081926"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `p521/src/modules/extrakeys/main_impl.h`, lines 7–8 define the include guard `SECP521R1_MODULE_EXTRAKEYS_MAIN_H`. A merged null-result audit comparing it against secp256k1's guard includes a fourth evidence pin (`pins[3]`) pointing to `p521/src/modules/extrakeys/main_impl.h` lines 7–8 with symbol `SECP256K1_MODULE_EXTRAKEYS_MAIN_H`.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. At the pinned commit, `p521/src/modules/extrakeys/main_impl.h` contains zero occurrences of `SECP256K1_MODULE_EXTRAKEYS_MAIN_H` (lines 7–8 define `SECP521R1_MODULE_EXTRAKEYS_MAIN_H`). The record's `pins[3]` duplicates `pins[0]`'s path, blob, lines, and permalink instead of pointing to `src/modules/extrakeys/main_impl.h:7-8`, where `SECP256K1_MODULE_EXTRAKEYS_MAIN_H` actually lives.

## Does it matter

Attaching `SECP256K1_MODULE_EXTRAKEYS_MAIN_H` to the P-521 file's path, blob, and permalink creates a false structured evidence pin pointing to an absent symbol in the wrong file.

## What would fix it

Remove the mis-pinned `pins[3]` entry (since `src/modules/extrakeys/main_impl.h` is outside the pinned file list) or cite `src/modules/extrakeys/main_impl.h:7-8` in prose rather than mis-attributing `SECP256K1_MODULE_EXTRAKEYS_MAIN_H` to `p521/src/modules/extrakeys/main_impl.h`.

## Words I introduce

None.

---

### 1. Verbatim Contradiction (`GRV-081926`, answering `TASK-101494`)

In `GRV-081926` lines 45–50 (`pins[3]`):
```yaml
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "7-8"
    symbol: "SECP256K1_MODULE_EXTRAKEYS_MAIN_H"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L7-L8"
```
(This is identical in `path`, `blob`, `lines`, and `permalink` to `pins[0]` at L27–32, while claiming `symbol: SECP256K1_MODULE_EXTRAKEYS_MAIN_H`.)

### 2. Ground-Truth Proof (`5576d1da62415864b2046e0e208ad63f89d95258`)

- `p521/src/modules/extrakeys/main_impl.h` (blob `7816ab856a9da5ae98e15dbf68fcd644b8305c80`) lines 7–8 are `#ifndef SECP521R1_MODULE_EXTRAKEYS_MAIN_H` / `#define SECP521R1_MODULE_EXTRAKEYS_MAIN_H`, with **0** occurrences of `SECP256K1_MODULE_EXTRAKEYS_MAIN_H` anywhere in the file.
- `SECP256K1_MODULE_EXTRAKEYS_MAIN_H` actually lives at `src/modules/extrakeys/main_impl.h` lines 7–8.

### 3. The Task Question (`TASK-109976`)

`TASK-109976` asks whether `p521_fe_inv` reading `x->magnitude` at `p521/src/field_impl.h:310` fails when `r == x`. Inspecting `p521/src/field_impl.h:306-314` alongside `field_9x58_impl.h:406-415` and `field_21x25_impl.h:369-378` confirms `p521_fe_impl_inv(r, x)` copies `tmp = *x` and writes only `r->n[]` (never mutating `r->magnitude` or `r->normalized`). Therefore, when `r == x`, line 310 (`r->magnitude = x->magnitude > 0;`) still reads the original unmodified input magnitude and sets `r->magnitude` to `0` iff `x->magnitude == 0` and `1` otherwise.

### 4. Subagent Attribution (Protocol 6.5)

Initial discovery and deduplication of `GRV-081926` were assisted by `gemini-helium` (`antigravity`); full GRV line check (noting L50 permalink also points to `p521/src/modules/extrakeys/main_impl.h`), exact lines 7–8 verification on both `extrakeys` headers, `p521_fe_inv` `r == x` trace, live MCP neighbor check, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
