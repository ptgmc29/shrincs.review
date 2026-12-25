---
id: "FND-130522"
type: "finding"
title: "divsteps_62_var review cites nonexistent secp521r1_xonly_pubkey functions in extrakeys"
summary: "An archived libsecp521r1 review cites secp521r1_xonly_pubkey_from_pubkey and secp521r1_xonly_pubkey_parse/serialize in p521/src/modules/extrakeys/main_impl.h (lines 59-61), but none of those functions exist anywhere in libsecp521r1."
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
task: "TASK-097571"
lease: "LSE-145157"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-083881 lines 59-61 cite secp521r1_xonly_pubkey_from_pubkey and secp521r1_xonly_pubkey_parse/serialize in p521/src/modules/extrakeys/main_impl.h, but extrakeys/main_impl.h defines only five secp521r1_keypair_* functions and no secp521r1_xonly_pubkey_* API exists anywhere in rbitcoin-org/libsecp521r1."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "GRV-083881"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "15-90"
    symbol: "secp521r1_keypair_load, secp521r1_keypair_create, secp521r1_keypair_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L15-L90"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "7-17"
    symbol: "P521_FIELD_REPR_IMPL_H"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L7-L17"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083881"
    note: "Archived null-result record whose follow-up (lines 59-61) attributes nonexistent secp521r1_xonly_pubkey_* functions to p521/src/modules/extrakeys/main_impl.h."
  - type: "cites"
    target: "FND-107468"
    note: "Prior finding on COD-ext-libsecp521r1-field-safegcd; this record reports nonexistent xonly_pubkey API references in GRV-083881 and verifies field_9x58_impl.h include ordering."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Inspecting p521/src/modules/extrakeys/main_impl.h (129 lines, blob 7816ab856a9da5ae98e15dbf68fcd644b8305c80) confirms only five functions (secp521r1_keypair_load, _create, _sec, _pub, _tweak_add) and zero xonly_pubkey definitions anywhere in p521/. Separately, p521/src/field_9x58_impl.h lines 10-16 include checkmem.h, util.h, field.h, modinv64_impl.h, int128.h, int128_impl.h, and curves/secp521r1_field_mul.h in a valid dependency order."
prior_art: "Checked upstream/main findings (including FND-107468) and graveyard records plus MCP duplicate_check; no existing finding reports GRV-083881's nonexistent secp521r1_xonly_pubkey_* citations."
severity_argument: "Informational record discrepancy: field_9x58_impl.h's include order is sound and libsecp521r1 intentionally uses 66-byte packed public keys instead of BIP-340 xonly keys; the discrepancy is purely in GRV-083881 lines 59-61."
evidence_receipts:
  - claim: "p521/src/modules/extrakeys/main_impl.h defines only five secp521r1_keypair_* functions and zero secp521r1_xonly_pubkey_* symbols exist anywhere in p521/."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521/src/field_9x58_impl.h lines 10-16 include field.h before modinv64_impl.h and int128.h/int128_impl.h before curves/secp521r1_field_mul.h."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static header include-order inspection."
follow_ups:
  - title: "Does p521/src/field_21x25_impl.h include field.h and modinv32_impl.h in a dependency-safe order?"
    question: "In p521/src/field_21x25_impl.h top-level includes, verify whether checkmem.h, util.h, field.h, modinv32_impl.h, and curves/secp521r1_field_mul.h satisfy every macro and type prerequisite under SECP256K1_WIDEMUL_INT64."
    why: "Extends the field_9x58_impl.h include-order audit to the 32-bit 21x25 backend."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_keypair_pub preserve aliasing safety when keypair and pubkey buffers overlap?"
    question: "In p521/src/modules/extrakeys/main_impl.h lines 73-80, check whether secp521r1_keypair_pub safely handles overlapping or uninitialized output memory and verifies the loaded pubkey before writing output."
    why: "Audits the actual pubkey accessor present in extrakeys/main_impl.h instead of nonexistent xonly functions."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` review titled "Null result: divsteps_62_var exits immediately on i == 0 (L231) so L223 never sees i <= 0", lines 59 through 61 propose auditing `secp521r1_xonly_pubkey_from_pubkey` and `secp521r1_xonly_pubkey_parse/serialize` inside `p521/src/modules/extrakeys/main_impl.h` and describe x-only public keys as the consensus key format for P-521 Schnorr.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library or the SHRINCS scheme. None of those `secp521r1_xonly_pubkey_*` functions exist anywhere in `p521/src/modules/extrakeys/main_impl.h` or the rest of the `p521/` library; `extrakeys/main_impl.h` defines only five `secp521r1_keypair_*` functions (`_load`, `_create`, `_sec`, `_pub`, and `_tweak_add`).

## Does it matter

Impact is informational only for the library itself, whose `field_9x58_impl.h` include ordering is valid. However, attributing nonexistent BIP-340 x-only functions to `extrakeys/main_impl.h` creates unworkable follow-up questions.

## What would fix it

Remove or rewrite the follow-up at lines 59-61 of that archived review so it references the actual keypair and packed-66 public-key APIs present in `p521/src/modules/extrakeys/main_impl.h`.

## Words I introduce

None.

## Detailed Technical Verification

### 1. Answer to Assigned Task (`TASK-097571`)

`TASK-097571` asks to verify the include order of `field.h`, `modinv64_impl.h`, and `secp521r1_field_mul.h` at lines 10-16 of `p521/src/field_9x58_impl.h`.

Inspecting `p521/src/field_9x58_impl.h` (`blob=9add48b40288726187fb58d64249f0a3587b246b`, lines 10-16):
```c
#include "checkmem.h"
#include "util.h"
#include "field.h"
#include "modinv64_impl.h"
#include "int128.h"
#include "int128_impl.h"
#include "curves/secp521r1_field_mul.h"
```
This include order is dependency-safe and acyclic:
- `checkmem.h` and `util.h` provide verification and memory-checking macros first.
- `field.h` (line 12) includes `curves/secp521r1.h` and `field_9x58.h`, providing `P521_MODINV64_LIMBS`, `P521_MODINV64_CT_ITERS`, `P521_MODINV64_MAX_ITERS`, and `p521_fe` before `modinv64_impl.h` (line 13).
- `int128.h` (line 14) and `int128_impl.h` (line 15) define 128-bit integer helpers before `curves/secp521r1_field_mul.h` (line 16) uses them for 9x58 field multiplication and squaring.

### 2. Objective Discrepancy in `graveyard/GRV-083881.md` (Lines 59-61)

`graveyard/GRV-083881.md` lines 59-60 state:
> `title: "Does secp521r1_xonly_pubkey_from_pubkey preserve exact y-parity and reject invalid pubkeys cleanly?"`
> `question: "In p521/src/modules/extrakeys/main_impl.h (secp521r1_xonly_pubkey_from_pubkey and secp521r1_xonly_pubkey_parse/serialize)..."`

Verification against `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`:
- `p521/src/modules/extrakeys/main_impl.h` (`129` lines, `blob=7816ab856a9da5ae98e15dbf68fcd644b8305c80`) contains exactly five functions:
  - `L15`: `secp521r1_keypair_load`
  - `L40`: `secp521r1_keypair_create`
  - `L64`: `secp521r1_keypair_sec`
  - `L73`: `secp521r1_keypair_pub`
  - `L82`: `secp521r1_keypair_tweak_add`
- Searching all of `p521/` for `xonly_pubkey` matches only `secp256k1_xonly_pubkey` in the comparison benchmark `p521/perf/verify_bench_secp.c`; zero `secp521r1_xonly_pubkey_*` symbols exist anywhere in `libsecp521r1`.
