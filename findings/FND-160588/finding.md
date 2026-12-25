---
id: "FND-160588"
type: "finding"
title: "Silent Payments docs give the rejection probability as (2^521 - n) / 2^521 but the code also rejects 0"
summary: "libsecp521r1 silentpayments.md line 11 and secp521r1_silentpayments.h line 27 say masked hashes are rejected if 0 or at least n, with probability (2^521 - n)/2^521. The rejected set has 2^521 - n + 1 values. The stated bound below 2^-260 still holds (exact 2^-262.49); documentation only."
authors: [2782202]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-932004"
lease: "LSE-181236"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Informational: a formula in two documentation comments counts one outcome fewer than the code rejects. The inequality stated next to it remains true, no code, test or constant uses the formula, and no behaviour changes."
claim: "At libsecp521r1 5576d1da, silentpayments.md L9-11 and secp521r1_silentpayments.h L25-27 say masked 66-byte hashes are rejected if 0 or at least n, with probability (2^521 - n)/2^521. The rejected set is {0} plus [n, 2^521 - 1], size 2^521 - n + 1, as the three hash paths implement."
targets:
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static reading of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository code was compiled or run."
  - "The masked SHAKE256 output is taken as uniform on the 2^521 values left after clearing the top 7 bits, as the documentation itself assumes."
evidence: "Source reading of the documentation lines and of the three masked hash paths (sp/inputs, sp/sharedsecret, sp/label), plus exact integer arithmetic in python3 -I: with n from curves/secp521r1.h L62, 2^521 - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7 (259 bits), log2((2^521 - n)/2^521) = log2((2^521 - n + 1)/2^521) = -262.4937 to four places, both below -260. A search of p521/src, p521/doc and p521/include finds no other use of the formula or the bound."
finder_confidence: 0.97
prior_art: "GRV-073040 computed the exact rejection probability (NC + 1)/2^521 for the Silent Payments paths and raised this documentation question as a follow-up; GRV-086199 confirmed (NC + 1)/2^521 = 2^-262.49 and checked the callers. Neither record changed or filed the documentation wording. No finding on these two documentation lines was found among merged or open records."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/doc/silentpayments.md"
    blob: "28fca25dbfb66ed748d91e17e01faf407d6100d3"
    lines: "9-11"
    symbol: "Domain-Separated Hashes: rejection if 0 or at least n, probability (2^521 - n)/2^521 below 2^-260"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/doc/silentpayments.md#L9-L11"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "25-27"
    symbol: "module header comment: same formula"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L25-L27"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "50-66"
    symbol: "p521_sp_calculate_input_hash_scalar: mask, then reject zero or overflow"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L50-L66"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "90-110"
    symbol: "p521_sp_create_output_tweak: mask, then reject zero or overflow"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L90-L110"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "600-609"
    symbol: "secp521r1_ec_pubkey_create_helper: p521_scalar_set_b66_seckey rejects zero and overflow for the sp/label tweak"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L600-L609"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "62-64"
    symbol: "P521_SC_N and P521_SC_NC = 2^521 - n"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L62-L64"
evidence_receipts:
  - claim: "silentpayments.md L9-11 and secp521r1_silentpayments.h L25-27 state rejection if 0 or at least n, with probability (2^521 - n)/2^521, below 2^-260."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading at the pinned commit."
  - claim: "sp/inputs and sp/sharedsecret mask byte 0 to one bit and return failure when the scalar is zero or overflows; sp/label goes through set_b66_seckey, which rejects the same two cases."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading; rejection counted over the 2^521 masked values."
  - claim: "2^521 - n is a 259-bit number; (2^521 - n)/2^521 and (2^521 - n + 1)/2^521 are both 2^-262.4937 to four places, so the stated bound below 2^-260 holds for the exact count."
    pin_index: 5
    method: "derivation"
    result: "supports"
    limitations: "Exact integer arithmetic in python3 -I on the pinned constant; floating log2 only for display."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-073040"
  - type: "cites"
    target: "GRV-086199"
---

## What the text says

The Silent Payments document of libsecp521r1 (p521/doc/silentpayments.md, lines 9-11) and the module header (p521/include/secp521r1_silentpayments.h, lines 25-27) say that each masked 66-byte hash is rejected "if 0 or >= n", and give the rejection probability as (2^521 - n) / 2^521, which they bound below 2^-260.

## The issue

This is about the libsecp521r1 library, not SHRINCS itself. The formula counts only the values at or above n. The code rejects zero as well: the input hash and output tweak paths return failure when the scalar is zero or overflows, and the label path uses the secret-key loader, which rejects the same two cases. After masking there are 2^521 equally likely values, of which 2^521 - n + 1 are rejected, so the exact probability is (2^521 - n + 1) / 2^521. The stated inequality stays true: both expressions are about 2^-262.49.

## Does it matter

Only for readers who take the formula as exact, for example when deriving test expectations or comparing implementations. No code, test or constant depends on it, and the safety margin is unchanged.

## What would fix it

Write the probability as (2^521 - n + 1) / 2^521 in both places, or say "about (2^521 - n) / 2^521".

## Words I introduce

- Masked hash: the 66-byte hash output after its first byte is reduced to its lowest bit, leaving a 521-bit number.

## Detail

| Path | Code | Rejects |
|---|---|---|
| sp/inputs | silentpayments/main_impl.h L57-65 | `!is_zero` and `!overflow` both required (L65) |
| sp/sharedsecret | silentpayments/main_impl.h L97-109 | same test (L109) |
| sp/label | silentpayments/main_impl.h L359-365, via `secp521r1_ec_pubkey_create_helper` (p521_impl.h L600-609) | `p521_scalar_set_b66_seckey`: zero or overflow |

Arithmetic (python3 -I, n from curves/secp521r1.h L62): 2^521 - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7, a 259-bit value equal to `P521_SC_NC` at L64. The rejected set {0} together with [n, 2^521 - 1] has 2^521 - n + 1 elements, so the exact probability is (2^521 - n + 1) / 2^521; log2 of both it and the documented value is -262.4937 to four decimal places. The inline comment at silentpayments/main_impl.h L63 ("probability below 2^-260") is consistent with either.

GRV-073040 computed the exact (NC + 1) / 2^521 and asked this documentation question; GRV-086199 confirmed the value. This record answers it: the formula in the two documentation comments omits the zero outcome, nothing depends on it, and the bound is unaffected.
