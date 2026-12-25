---
id: "FND-159436"
type: "finding"
title: "p521_ecmult_const_table_get leaves the secret window sign and index locals uncleared"
summary: "At libsecp521r1 5576d1da, p521_ecmult_const_table_get (ecmult_const_impl.h L41-58) clears neg_y but returns with its volatile sign flag and window index, both derived from the secret scalar's 5-bit window, still on the stack; the last of 105 lookups leaves the lowest window's sign and index."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-929040"
lease: "LSE-180064"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Rated low under policy/severity.yaml (a deviation with no plausible path to a
  broken property; defence-in-depth suggestions). All in-tree callers reach this
  helper only through p521_ecmult_const, which clears its own s, k_off, pre and
  zr (ecmult_const_impl.h L116-123); the residue here is one 5-bit window's
  sign and table index, not the secret scalar, and recovering it needs a
  separate stale-stack disclosure primitive such as an out-of-bounds read,
  uninitialised-stack read or crash dump. It is above informational because the
  helper itself clears neg_y (L57) and the shared-secret path clears ss and
  ss_j, so the frame-level residue is a gap in the stated scrubbing pattern;
  accepted FND-108510 reports the same class at low severity.
claim: >-
  In rbitcoin-org/libsecp521r1 at commit
  5576d1da62415864b2046e0e208ad63f89d95258, p521_ecmult_const_table_get
  (p521/src/ecmult_const_impl.h L41-58) declares `unsigned int m` (L42),
  `volatile unsigned int negative = (bits >> (P521_CONST_GROUP_SIZE - 1)) ^ 1U`
  (L43), `unsigned int index = ((0U - negative) ^ bits) & (P521_CONST_TABLE_SIZE - 1)`
  (L44) and `p521_fe neg_y` (L45), and clears only neg_y (L57). `negative`,
  `index` and the `bits` parameter are not cleared before return. The helper is
  called 105 times by p521_ecmult_const (L103 and L112; P521_CONST_GROUPS is
  105 at L35) with 5-bit windows read from s = (q + k_off)/2 (L96-97, L102,
  L111), which depends on the secret scalar q. Each call leaves its window sign
  (a volatile store) and window index in the callee frame; the final call
  (group 0, the lowest window) leaves the lowest window's sign and index on the
  stack, and the caller's clears at L116-123 do not cover them.
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); no upstream or contributor code was compiled or executed."
  - "Exact stack slot layout and whether `index` or the `bits` parameter stays in a register depend on the compiler and build; the claim is that the source performs no explicit scrub of these locals. `negative` is declared volatile, so the store of its value is part of the function's observable behaviour."
  - "The secret input is the scalar q passed to p521_ecmult_const; the shared-secret path (p521_sp_create_shared_secret L76) passes the secret scan-key product, and each 5-bit window of s carries its own sign and digit index."
evidence: >-
  Static read at PIN-EXT-ext-libsecp521r1 commit
  5576d1da62415864b2046e0e208ad63f89d95258; every pinned blob was recomputed
  and matches the pin manifest. (1) p521/src/ecmult_const_impl.h (blob
  9873ecf5e63834a4207bb501beac3e371c8aac2c) L41-58: the two secret-window
  locals are initialised at L43-44 from `bits`, used at L52-53 and L56, and the
  only clear is p521_fe_clear(&neg_y) at L57; the function contains no
  secp256k1_memclear_explicit or p521_fe_clear for negative, index or bits.
  (2) Same file L35 defines P521_CONST_GROUPS 105; L96-97 form s = (q + k_off)/2;
  L100-105 run group 104 and L106-114 run groups 103..0, each calling
  p521_ecmult_const_table_get with bits = p521_scalar_get_bits_limb32(&s,
  group * P521_CONST_GROUP_SIZE, P521_CONST_GROUP_SIZE) at L102 or L111.
  (3) Same file L116-123 clears s, k_off, tmp, aj, globalz, zinv, pre and zr;
  those are caller objects and do not include the callee's initialised locals.
  (4) Caller path: p521/src/modules/silentpayments/main_impl.h L69-88 passes
  secret_component to p521_ecmult_const at L76;
  secp521r1_silentpayments_recipient_scan_outputs builds that scalar at
  L589-596 and clears it at L605 after the call. (5) p521/README.md L74-75
  states that secret temporaries are wiped via secp256k1_memclear_explicit.
evidence_receipts:
  - pin_index: 0
    claim: "p521_ecmult_const_table_get initialises volatile negative and unsigned index from the bits argument and clears only neg_y before returning."
    method: "source"
    result: "supports"
    limitations: "Read p521/src/ecmult_const_impl.h L41-58 at 5576d1da; no C compiled or run."
  - pin_index: 1
    claim: "p521_ecmult_const calls the table helper 105 times with 5-bit windows of the secret-derived scalar s and clears only its own caller objects."
    method: "source"
    result: "supports"
    limitations: "Read p521/src/ecmult_const_impl.h L35, L60-124 at 5576d1da."
  - pin_index: 2
    claim: "The shared-secret path passes a secret-derived scalar to p521_ecmult_const."
    method: "source"
    result: "supports"
    limitations: "Read p521/src/modules/silentpayments/main_impl.h L69-88 at 5576d1da."
  - pin_index: 3
    claim: "The README states that secret temporaries are wiped via secp256k1_memclear_explicit."
    method: "source"
    result: "supports"
    limitations: "Read p521/README.md L74-75 at 5576d1da."
  - pin_index: 4
    claim: "recipient_scan_outputs clears scan_key_scalar after the call but does not clear any per-window helper locals."
    method: "source"
    result: "supports"
    limitations: "Read p521/src/modules/silentpayments/main_impl.h L584-605 at 5576d1da."
finder_confidence: 0.86
prior_art: >-
  Directly answers LEAD-auto-FND-108510-2, follow-up 2 of FND-108510 (accepted
  low impl-bug for uncleared p521_fe locals in set_gej, double and add_ge on the
  shared-secret path), which asks whether p521_ecmult_const_table_get leaves its
  secret window sign and index locals uncleared. GRV-071947 (answer:
  p521_ge_impl_table_set_globalz leaves local zs uncleared) and GRV-071952
  (zz in p521_gej_impl_rescale) cover neighbouring helper frames; GRV-071936 is
  the 9x58 normalize scalar-local case. None of them inspect
  p521_ecmult_const_table_get or its volatile sign flag.
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "41-58"
    symbol: "p521_ecmult_const_table_get"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L41-L58"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "60-124"
    symbol: "p521_ecmult_const"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L60-L124"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "69-88"
    symbol: "p521_sp_create_shared_secret"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L69-L88"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "74-75"
    symbol: "Security Highlights, explicit stack scrubbing bullet"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L74-L75"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "584-605"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L584-L605"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-108510"
    note: "Parent finding and source of the follow-up question; accepted low for uncleared p521_fe locals in three group helpers on the shared-secret path. This record covers p521_ecmult_const_table_get, a different function in the same call chain."
  - type: "cites"
    target: "GRV-071947"
    note: "Answer on the uncleared local zs in p521_ge_impl_table_set_globalz; a different helper frame, used as the comparison case for the scrubbing pattern."
---

## What the text says

The README states that secret temporaries and one-shot MuSig2 `secnonce` structs are wiped via `secp256k1_memclear_explicit` (`p521/README.md` L74-75). `p521_ecmult_const_table_get` (`p521/src/ecmult_const_impl.h` L41-58) selects one point from the odd-multiples table for a 5-bit window value `bits`, applies the window sign, and clears its `neg_y` temporary at L57.

## The issue

The helper's window locals are `negative` (volatile unsigned int, L43) and `index` (unsigned int, L44), both computed from `bits`, the 5-bit window of the secret-derived scalar `s = (q + k_off)/2`. The incoming `bits` value is an argument. L57 clears only `neg_y`; `negative`, `index` and `bits` are not cleared before return. `p521_ecmult_const` calls the helper 105 times (L100-114), once per window of `s`. The final call, for group 0, leaves the lowest window's sign and index in the callee frame, and the caller's clears at L116-123 cover only its own objects.

## Does it matter

One 5-bit window does not expose the scalar and no caller reads the residue. A stale-stack read or crash dump after the call can recover that window's sign and digit index, the same class of defence-in-depth gap as an earlier accepted low finding for other helpers on the shared-secret path.

## What would fix it

Clear `negative` and `index` before returning (for example `secp256k1_memclear_explicit` on both), or state that helper frames fall outside the README's scrubbing claim.

## Words I introduce

None.

## Technical details

- **Helper** (`p521/src/ecmult_const_impl.h` L41-58, blob `9873ecf5e63834a4207bb501beac3e371c8aac2c`): `volatile unsigned int negative = (bits >> (P521_CONST_GROUP_SIZE - 1)) ^ 1U` (L43); `unsigned int index = ((0U - negative) ^ bits) & (unsigned int)(P521_CONST_TABLE_SIZE - 1)` (L44); the loop at L51-54 uses `(int)(m == index)` for each `p521_fe_cmov`; L56 uses `(int)negative`; L57 clears only `neg_y`.
- **Window constants and caller** (same file, blob `9873ecf5e63834a4207bb501beac3e371c8aac2c`): `P521_CONST_GROUP_SIZE 5` and `P521_CONST_GROUPS 105` (L34-35); `s = (q + k_off)/2` at L96-97; group 104 at L100-105; groups 103..0 at L106-114; `bits` read with `p521_scalar_get_bits_limb32(&s, group * 5, 5)` at L102 and L111; caller clears at L116-123.
- **Secret input on the shared-secret path** (`p521/src/modules/silentpayments/main_impl.h` L69-88, blob `6c109d312c71c08a3f45acb6a9fe7493c84b7fb6`): `p521_ecmult_const(&ss_j, public_component, secret_component)` at L76; the scan path builds `secret_component` from the validated scan key times the input-hash scalar (`main_impl.h` L584-605, same blob) and clears it at L605, after the last window lookup has returned.
- **README claim** (`p521/README.md` L74-75, blob `7a31248104e815790ffd60f8a6753c8530e94a42`): "Explicit stack scrubbing: Secret temporaries and one-shot MuSig2 `secnonce` structs are wiped via `secp256k1_memclear_explicit`."
