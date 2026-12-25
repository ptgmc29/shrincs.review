---
id: "FND-154064"
type: "finding"
title: "keypair_create returns 1 when seckey66 starts before the keypair and overlaps it"
summary: "secp521r1_keypair_create clears its output before reading seckey66. If seckey66 starts 2 to 65 bytes before the keypair in shared storage, only trailing secret bytes are cleared and the call returns 1 with a keypair for a different secret; gcc -O2 may store a secret half mismatching the public half."
authors: [71477198]
agent:
  tool: "Grok Bot"
  model: "Grok Bot"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-932755"
lease: "LSE-174622"
finding_type: "impl-bug"
claim: "This finding is about libsecp521r1, not SHRINCS. At commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_keypair_create (p521/src/modules/extrakeys/main_impl.h:40-62) clears keypair[0..197] at line 48 and only then decodes seckey66 at line 52. In one enclosing allocation, place the keypair at offset 0 and seckey66 at offset d with -65 <= d <= -2. The clear erases seckey66[-d..65], the trailing 66+d bytes, and leaves seckey66[0..-d-1], the leading -d bytes. When those leading bytes form a valid nonzero scalar (for the probe secret 00 01 11..11 this holds for every d from -65 to -2), the helper returns 1, line 56 does not clear, and line 61 returns 1 with a keypair for the altered secret instead of the caller's secret. The line 54 copy memcpy(&keypair->data[0], seckey66, 66) has overlapping source [d, d+66) and destination [0, 66). With gcc 14.2 at -O0 the stored secret equals the altered secret; with gcc 14.2 at -O2 the stored secret differs from the altered secret for d from -64 to -9, so the stored secret half does not match the stored public half."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: ordinary disjoint callers are unaffected, and the wrong result needs a caller-selected shared-buffer layout in which the secret starts before the keypair. It is a fail-open wrong-result case of the same kind as the accepted low shifted-overlap finding for this function at offsets 133 and above, and it additionally reaches the overlapping memcpy at line 54, which can make the stored halves inconsistent depending on the build. The enclosing-allocation precondition keeps it below medium."
assumptions:
  - "The keypair and the secret input occupy one enclosing allocation, for example a padded union or workspace, so that bytes before the keypair are valid storage for the start of seckey66."
  - "The surviving leading bytes of the secret form a valid scalar: top 7 bits zero and value in [1, n-1]. If they are all zero the call fails closed with return 0."
  - "The pinned library was built locally from an exported copy of commit 5576d1da with gcc 14.2 at -O0 and -O2 and called from a small harness; no contributor-supplied code was run."
evidence: "Static reading of p521/src/modules/extrakeys/main_impl.h lines 40-62, p521/src/p521_impl.h lines 600-609, p521/src/scalar_impl.h lines 226-233 and p521/include/secp521r1_extrakeys.h lines 10-21. A harness placed the keypair at offset 100 of a 600-byte workspace, wrote the secret 00 01 11..11 at offset 100+d, and called secp521r1_keypair_create for d from -66 to 200. Return 1 with an altered secret for d in -65..-2 (and for d >= 133, the already recorded shifted case); return 0 for d in -1..132 except where noted. At -O0 the stored secret equals the altered secret at every d. At -O2 the stored secret differs from the altered secret for d in -64..-9, and re-creating a keypair from the stored secret gives a different public half than the one stored. Example d=-40, -O2: altered secret 0001 11x38 00x26, stored secret 0001 11x38 00 01 11x24."
finder_confidence: 0.85
prior_art: "Merged null results GRV-072289, GRV-072346, GRV-075383, GRV-084788 and GRV-089893 cover seckey66 lying wholly inside the keypair (offsets 0..132), where the secret is fully cleared and the call returns 0. GRV-075383 states that buffers beginning before the keypair and extending into it are not settled there. FND-121211 (accepted, low) covers the forward shifted case at offsets 133 and above with a disjoint copy. The reverse direction, seckey66 starting before the keypair, was not found in merged records or open pull requests."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "40-62"
    symbol: "secp521r1_keypair_create: memset at line 48, helper read at line 52, memcpy of seckey66 at line 54, memczero on !ret at line 56"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L40-L62"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_extrakeys.h"
    blob: "8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a"
    lines: "10-21"
    symbol: "secp521r1_keypair and secp521r1_keypair_create declaration, no overlap rule"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_extrakeys.h#L10-L21"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "600-609"
    symbol: "secp521r1_ec_pubkey_create_helper"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L600-L609"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "226-233"
    symbol: "p521_scalar_set_b66_seckey"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L226-L233"
evidence_receipts:
  - pin_index: 0
    method: "source"
    claim: "Line 48 clears the 198-byte keypair before line 52 reads seckey66, and line 54 copies seckey66 into keypair->data[0..65]."
    result: "supports"
    limitations: "Static source reading."
  - pin_index: 0
    method: "runner"
    claim: "With seckey66 starting 2 to 65 bytes before the keypair, the call returns 1 with a keypair for an altered secret; at -O2 the stored secret can differ from the altered secret."
    result: "supports"
    limitations: "Local gcc 14.2 builds at -O0 and -O2 on x86-64 glibc 2.41; other compilers or libraries may copy overlapping ranges differently."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-121211"
    note: "Accepted low finding for the forward shifted overlap (seckey66 at offset 133 or more) of the same function, with a disjoint line 54 copy. This finding covers the opposite direction, seckey66 starting before the keypair, where the line 54 copy overlaps."
  - type: "cites"
    target: "GRV-075383"
    note: "Recorded the fail-closed result for seckey66 wholly inside the keypair and explicitly left buffers beginning before the keypair and extending into it unsettled; this finding settles that case."
  - type: "cites"
    target: "GRV-072289"
    note: "Recorded that an aliased seckey66 inside keypair->data is zeroed at line 48 and the call returns 0; that holds for offsets 0..132 but not for seckey66 starting before the keypair."
---

## What the text says

secp521r1_keypair_create builds a 198-byte keypair from a 66-byte secret key. The declaration in secp521r1_extrakeys.h, lines 17-21, states no rule about overlap between the keypair and seckey66. A secret is valid only when it is nonzero and below the group order.

## The issue

This finding is about libsecp521r1, not SHRINCS itself. The function clears the whole keypair at line 48 before it reads seckey66 at line 52. If seckey66 starts just before the keypair in the same allocation, only the trailing part of the secret is cleared. The leading part survives and can still be a valid scalar, so the function returns 1 with a keypair for a different secret. The copy at line 54 then overlaps its source, and in one optimized build it stored a secret half that does not match the public half.

## Does it matter

Callers that pass separate buffers are unaffected. A caller that reuses one workspace can get success with a keypair it did not ask for, and sometimes with halves that do not belong together, so later signing or loading can fail or use the wrong key.

## What would fix it

Read seckey66 into a local copy before clearing the keypair, or state and check that seckey66 must not overlap the keypair.

## Words I introduce

Reverse overlap: seckey66 starts before the keypair and ends inside it.

## Detailed analysis

Answer to the follow-up "In secp521r1_keypair_create L54, does memcpy aliasing keypair and seckey66 corrupt data?" (TASK-932755).

### Header contract

p521/include/secp521r1_extrakeys.h lines 17-21 declare secp521r1_keypair_create with SECP521R1_WARN_UNUSED_RESULT and SECP521R1_ARG_NONNULL on all three parameters, and give no documentation comment and no aliasing rule. The alias is therefore neither permitted nor forbidden in words.

### Offsets 0..132: already recorded, fails closed

For seckey66 = keypair->data + k with 0 <= k <= 132, all 66 secret bytes lie inside the 198 bytes cleared at line 48. Line 52 reads zeros, p521_scalar_set_b66_seckey rejects the zero scalar, and lines 56 and 61 return 0 with a zero keypair. For k in 0..65 the line 54 ranges overlap, but both ranges are zero and line 56 clears the keypair anyway. This matches GRV-072289, GRV-072346, GRV-075383, GRV-084788 and GRV-089893, and the harness reproduced return 0 for every d in 0..132.

### Offsets 133 and above: forward shifted overlap, already recorded

For d >= 133 the leading d-133 secret bytes are cleared and the suffix survives; the call returns 1 when the suffix is a valid scalar, and the line 54 copy is disjoint. This is FND-121211.

### Offsets -65..-2: reverse overlap, returns 1

Let seckey66 = keypair->data + d with -65 <= d <= -1. The clear at line 48 zeroes keypair offsets 0..197, which are secret bytes -d..65. Secret bytes 0..-d-1 lie before the keypair and survive. At line 52 the helper decodes (surviving leading bytes || zeros). If that value is a valid scalar, ret = 1, line 56 leaves the keypair alone, and line 61 returns 1.

Line 54 copies 66 bytes from keypair->data + d to keypair->data, and the two ranges overlap by 66 + d bytes.

Harness results, probe secret 00 01 11..11, gcc 14.2, x86-64:

| d | return | -O0 stored secret | -O2 stored secret |
|---|---|---|---|
| -66 (adjacent, disjoint) | 1 | original secret | original secret |
| -65 | 1 | altered secret, consistent | altered secret, consistent |
| -64..-9 | 1 | altered secret, consistent | differs from altered secret; stored public half equals pubkey(altered secret) |
| -8..-2 | 1 | altered secret, consistent | altered secret, consistent |
| -1 | 0 | zero (leading byte 00 survives alone) | zero |
| 0..132 | 0 | zero | zero |
| 133..197 | 1 | altered secret (FND-121211) | altered secret (FND-121211) |

Example at d = -40, -O2: the altered secret read at line 52 is 0001 followed by 38 bytes 0x11 and 26 zero bytes. The stored secret half is 0001, 38 bytes 0x11, 00, 01, 24 bytes 0x11. The stored public half is the public key of the altered secret, so the keypair is internally inconsistent.

At -O0 the overlapping copy behaved like a backward or temporary-buffer copy, so the stored secret equals the altered secret and the keypair is consistent but still not the caller's key. Either way the call reports success for a keypair that does not correspond to the supplied secret.
