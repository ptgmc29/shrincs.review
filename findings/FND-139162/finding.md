---
id: "FND-139162"
type: "finding"
title: "Prior note conflates p - n with P521_SC_NC (2^521 - n)"
summary: "A merged null-result asserts that P521_FE_P_MINUS_ORDER_LIMBS (p - n) equals P521_SC_NC and prints ...9bf7 as p - n. In fact p - n = (2^521 - 1) - n ends in ...9bf6, while P521_SC_NC = 2^521 - n ends in ...9bf7, so P521_SC_NC - P521_FE_P_MINUS_ORDER_LIMBS = 1."
authors: [12143774]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-936150"
lease: "LSE-155867"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: concrete factual and arithmetic discrepancy in merged null-result record GRV-087430 (lines 5, 53-57, 61, 97-101, 146, and 167-168) conflating p - n with 2^521 - n and falsely asserting P521_FE_P_MINUS_ORDER_LIMBS = P521_SC_NC. The pinned implementation constants in p521/src/curves/secp521r1.h are mutually consistent (no implementation defect is claimed)."
claim: "Merged GRV-087430 (answering TASK-097805 on PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258) correctly concludes that P521_FE_ORDER_LIMBS (21x25 line 19, 9x58 line 43) and P521_SC_N (9x64 line 62) all decode to the exact 521-bit NIST P-521 order n, but falsely asserts at lines 5, 53-57, 61, 97-101, 146, and 167-168 that P521_FE_P_MINUS_ORDER_LIMBS (lines 20 and 44) decodes to p - n = P521_SC_NC = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7. Two independent stdlib-Python verifications against pinned p521/src/curves/secp521r1.h (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa) and p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d) disprove that equality: with p = 2^521 - 1, both P521_FE_P_MINUS_ORDER_LIMBS arrays (21x25 line 20 low limb 0x00c79bf6UL; 9x58 line 44 low limb 0x009048e16ec79bf6ULL) decode to exact p - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf6, and satisfy ORDER[i] + P_MINUS_ORDER[i] = P[i] limb-by-limb with zero carries in both radixes. By contrast, P521_SC_NC (secp521r1.h:64, explicitly commented /* 2^521 - n */ and bound at scalar_impl.h:25 with the same comment, low word 0x449048e16ec79bf7ULL) decodes to exact 2^521 - n = p + 1 - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7, with 64-bit ripple-carry sum P521_SC_N + P521_SC_NC = [0,0,0,0,0,0,0,0,0x200] = 2^521. Thus P521_SC_NC - P521_FE_P_MINUS_ORDER_LIMBS = 1; GRV-087430 prints NC's ...9bf7 hex as p - n right next to its own ...9bf6 limb list at lines 54-55. As a corroborating minor inaccuracy, GRV-087430 line 44 also reports 21x25 limb10=0x00c343c1, whereas 0x00c343c1 is limb 9 and limb 10 is 0x01fffe94. The pinned library constants are mutually consistent; the off-by-one conflation lies strictly in GRV-087430."
targets:
  - "GRV-087430"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "All paths, git blob SHA-1 digests, and line numbers are verified read-only at pinned PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - "All checks ran in standalone stdlib Python (python3 -I); no repository C code was compiled or executed."
evidence: "Method 1 (verify_a.py: git commit and blob SHA-1 verification of p521/src/curves/secp521r1.h plus little-endian polynomial decoding sum(limb[i] << (r*i)) of lines 15, 19, 20, 39, 43, 44, 62, and 64 against NIST P-521 p = 2^521 - 1 and n) and Method 2 (verify_b.py: independent limb-by-limb zero-carry bitwise complement check ORDER[i] + P_MINUS_ORDER[i] = P[i] across all 21x25 and 9x58 limbs, explicit 9x64-bit ripple-carry addition P521_SC_N + P521_SC_NC = 2^521, scalar_impl.h:25 blob/line check, and line-by-line audit of GRV-087430.md) agree identically: L19, L43, and L62 all equal exact n; L20 and L44 both equal p - n = 0x5ae7...16ec79bf6; L64 equals 2^521 - n = 0x5ae7...16ec79bf7; L64 - L20 = L64 - L44 = 1; and L19 limb[9] = 0x00c343c1 while limb[10] = 0x01fffe94."
finder_confidence: 0.99
prior_art: "Corrects merged null-result GRV-087430 (confirming MIS-002807); cites GRV-073991 and GRV-080888, which previously established the order-limb equalities for n. Checked upstream/main findings/ via fresh git fetch + git grep and MCP duplicate_check: zero prior findings target GRV-087430."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "15-20"
    symbol: "21x25 P521_FE_P_LIMBS, P521_FE_ORDER_LIMBS, and P521_FE_P_MINUS_ORDER_LIMBS"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "39-44"
    symbol: "9x58 P521_FE_P_LIMBS, P521_FE_ORDER_LIMBS, and P521_FE_P_MINUS_ORDER_LIMBS"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "59-64"
    symbol: "9x64 P521_SC_N and P521_SC_NC"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "24-26"
    symbol: "p521_sc_n and p521_sc_nc"
evidence_receipts:
  - claim: "In 21x25 radix (secp521r1.h:15,19,20), P521_FE_ORDER_LIMBS decodes to exact n (with limb[9]=0x00c343c1 and limb[10]=0x01fffe94) and P521_FE_P_MINUS_ORDER_LIMBS (low limb 0x00c79bf6UL) decodes to p - n = 0x5ae7...16ec79bf6, satisfying ORDER[i] + P_MINUS_ORDER[i] = P[i] with zero carries."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Standalone stdlib Python integer and limb arithmetic at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "In 9x58 radix (secp521r1.h:39,43,44), P521_FE_ORDER_LIMBS decodes to exact n and P521_FE_P_MINUS_ORDER_LIMBS (low limb 0x009048e16ec79bf6ULL) decodes to p - n = 0x5ae7...16ec79bf6, satisfying ORDER[i] + P_MINUS_ORDER[i] = P[i] with zero carries."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Standalone stdlib Python integer and limb arithmetic."
  - claim: "In 9x64 radix (secp521r1.h:62,64), P521_SC_N decodes to exact n and P521_SC_NC (commented /* 2^521 - n */, low word 0x449048e16ec79bf7ULL) decodes to 2^521 - n = 0x5ae7...16ec79bf7, satisfying P521_SC_N + P521_SC_NC = 2^521 and P521_SC_NC - P521_FE_P_MINUS_ORDER_LIMBS = 1."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Verified independently by polynomial decoding (verify_a.py) and 64-bit ripple-carry addition (verify_b.py)."
  - claim: "p521/src/scalar_impl.h:25 binds static const uint64_t p521_sc_nc[5] = P521_SC_NC with explicit comment /* 2^521 - n */, confirming P521_SC_NC represents 2^521 - n rather than p - n."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static source inspection at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-087430"
    note: "Merged null-result record falsely equating P521_FE_P_MINUS_ORDER_LIMBS (p - n) with P521_SC_NC (2^521 - n) and printing ...9bf7 as p - n."
  - type: "cites"
    target: "GRV-073991"
    note: "Earlier record verifying P521_SC_N and P521_FE_ORDER_LIMBS against the NIST P-521 order n."
  - type: "cites"
    target: "GRV-080888"
    note: "Earlier record verifying that 21x25 line 19, 9x58 line 43, and 9x64 line 62 all equal exact n."
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents: []
---

## What the text says

In `p521/src/curves/secp521r1.h`, lines 20 and 44 define `P521_FE_P_MINUS_ORDER_LIMBS` (`p - n`) and line 64 defines `P521_SC_NC` with comment `2^521 - n`. A previous review note checking the order arrays also asserted in its summary, analysis, reusable parts, evidence receipt, and body that `P521_FE_P_MINUS_ORDER_LIMBS` equals `p - n = P521_SC_NC` and printed a hex string ending in `9bf7` as `p - n`.

## The issue

Because `p = 2^521 - 1`, `p - n` and `2^521 - n` differ by exactly `1`. Both `P521_FE_P_MINUS_ORDER_LIMBS` arrays (lines 20 and 44) decode to `p - n`, ending in `...16ec79bf6`, whereas `P521_SC_NC` (line 64, bound at `p521/src/scalar_impl.h:25`) decodes to `2^521 - n`, ending in `...16ec79bf7`. The pinned constants are mutually consistent; the off-by-one conflation and contradictory hex string (`...9bf7` beside `...9bf6` limbs) lie in the prior review note, which also mislabels 21x25 `limb[9]` (`0x00c343c1`) as `limb10`.

## Does it matter

The three order-array equalities to `n` stand, and no library bug is present. However, reusing the false identity `p - n = NC` or the misprinted `...9bf7` value introduces an off-by-one error when comparing field boundaries against scalar wrap-around constants.

## What would fix it

Narrow the prior note to retain `L19 == L43 == L62 == n`, record `P521_FE_P_MINUS_ORDER_LIMBS = p - n = P521_SC_NC - 1` (`...9bf6`) distinct from `P521_SC_NC = 2^521 - n` (`...9bf7`), and fix the `limb[9]`/`limb[10]` index.

## Words I introduce

None.

---

## Detailed Technical Verification

### 1. Claimed vs. Actual Statements in `GRV-087430`

In `graveyard/GRV-087430.md`, the false equality appears in six places:

- Line 5 (`summary`): `"Line44 p-n also equals NC."`
- Lines 53–57 (`where_it_broke`): `"P521_FE_P_MINUS_ORDER_LIMBS decode to p - n = P521_SC_NC (0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7 in 9x58 limbs [0x009048e16ec79bf6, ...])"` — internally contradictory because the low limb ends in `9bf6` while the printed hex ends in `9bf7`.
- Line 61 (`reusable_parts`): `"p-n = NC."`
- Line 97 (`evidence_receipts[3]`): `"The L20/L44 P_MINUS_ORDER arrays decode to p-n=NC, consistent with the same n."`
- Line 146 (`# Answer`): `"The complementary P_MINUS_ORDER arrays also equal p - n = NC."`
- Lines 167–168 (`## Exact order and limb decoding`): `"p - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7 = P521_SC_NC"`.

In addition, line 44 writes `limb10=0x00c343c1`, whereas in `secp521r1.h:19` `limb[9] = 0x00c343c1UL` and `limb[10] = 0x01fffe94UL`.

### 2. Independent Computation 1 (`verify_a.py` — Polynomial Decoding)

Verified at `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/curves/secp521r1.h` (blob `76a696973965b6a16b1ebf3c4aab824aba6760aa`):

- `P521_FE_P_LIMBS` (L15 21x25, L39 9x58): both decode to `p = 2^521 - 1`.
- `P521_FE_ORDER_LIMBS` (L19 21x25, L43 9x58) and `P521_SC_N` (L62 9x64): all three decode bit-for-bit to NIST P-521 order `n = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409`.
- `P521_FE_P_MINUS_ORDER_LIMBS` (L20 21x25, low limb `0x00c79bf6UL`; L44 9x58, low limb `0x009048e16ec79bf6ULL`): both decode to `p - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf6`.
- `P521_SC_NC` (L64 9x64, low word `0x449048e16ec79bf7ULL`, commented `/* 2^521 - n */`): decodes to `2^521 - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7`.
- Exact differences: `P521_SC_NC - L20 = 1` and `P521_SC_NC - L44 = 1`.

### 3. Independent Computation 2 (`verify_b.py` — Zero-Carry Complement & 64-Bit Ripple-Carry)

Without relying on polynomial decoding of `n`:

- For all `i in 0..20` in 21x25 (L15, L19, L20) and all `i in 0..8` in 9x58 (L39, L43, L44), `ORDER[i] + P_MINUS_ORDER[i] == P[i]`, `(ORDER[i] & P_MINUS_ORDER[i]) == 0`, and `(ORDER[i] | P_MINUS_ORDER[i]) == P[i]`. Thus both `P521_FE_P_MINUS_ORDER_LIMBS` arrays are exact bitwise complements of `n` in `p = 2^521 - 1`.
- Explicit 64-bit ripple-carry addition of 9-word `P521_SC_N` (L62) and zero-padded `P521_SC_NC` (L64) produces `[0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x200]` with zero final carry, i.e., `2^521 = p + 1`.
- Subtracting the two identities directly yields `P521_SC_NC - P521_FE_P_MINUS_ORDER_LIMBS = (2^521 - n) - (p - n) = 2^521 - (2^521 - 1) = 1`.
- `p521/src/scalar_impl.h:25` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`) confirms `static const uint64_t p521_sc_nc[5] = P521_SC_NC; /* 2^521 - n */`.
