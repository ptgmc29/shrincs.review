---
id: "FND-116268"
type: "finding"
title: "ec_pubkey_parse and label_parse clear the output first, so an in-place packed key parses as (0, +sqrt(b))"
summary: "secp521r1_ec_pubkey_parse and secp521r1_silentpayments_recipient_label_parse memset their output before reading the 66-byte input. If the input lies in the output, it is read as 0x00^66, which is a valid packed point, and the call returns 1 with that fixed point instead of the caller's key."
authors: [12143774]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "lane analyst"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-087031"
lease: "LSE-127405"
finding_type: "impl-bug"
claim: "This finding is about the libsecp521r1 port, not about the SHRINCS specification. In rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_ec_pubkey_parse (p521/src/p521_impl.h, blob 96863a2cd061c76388cd4fe181b1edc6cbefa648, lines 278-290) runs memset(pubkey, 0, sizeof(*pubkey)) at line 282 and only then parses input at line 284; secp521r1_silentpayments_recipient_label_parse (p521/src/modules/silentpayments/main_impl.h, blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6, lines 310-324) runs memset(label, 0, sizeof(*label)) at line 315 and parses in66 at line 318. Neither prototype (p521/include/secp521r1.h lines 170-175; p521/include/secp521r1_silentpayments.h lines 100-111) states a non-overlap rule, and the only aliasing remark in the public headers (secp521r1.h line 251) permits overlap for another function. When a 66-byte packed input lies inside the output object (for example input == pubkey->data or input == pubkey->data + 66, or in66 == label->data or any offset up to 70), the memset turns it into 0x00^66 before it is read. In this library 0x00^66 is the valid packed encoding of the curve point (0, +sqrt(b)): p521_eckey_pubkey_parse_packed (p521/src/eckey_impl.h, blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c, lines 23-39) accepts it, and the library's own tests parse it with result 1 (p521/src/test_verify.c lines 604-605 and 679-680). So both calls return 1 and store that fixed point (x = 0, y = 0x12df1360...e0b078, the even square root of b) instead of the caller's key or label. In upstream libsecp256k1 at 813a75ea, secp256k1_ec_pubkey_parse has the same order, but a zeroed 33-byte input has prefix 0x00 and is refused, so the same misuse fails closed there; the success comes from the packed66 format, in which an all-zero buffer is a valid encoding."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a deviation with no plausible path to a broken property. The mechanism is real and checked in the pinned code: the call reports success with a public key (or label) the caller did not supply. It needs a precondition the caller chooses and the opaque-type convention discourages (the input placed inside the output struct), and the substituted point (0, +sqrt(b)) is fixed and public with no known discrete logarithm, so no secret is disclosed and no signature is forged; at worst a caller verifies against, or pays to, the wrong key. That keeps it below medium. It is above informational because the call succeeds with a wrong result rather than failing closed: the accepted findings FND-107998, FND-112572 and FND-113549 recorded the same zero-before-read order with a wrong successful result at low, while FND-109585, where the same order fails closed, was informational."
assumptions:
  - "PIN-EXT-ext-libsecp521r1 is rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258. Blobs recomputed with git rev-parse on the pinned tree, each matching the pin file: p521/src/p521_impl.h 96863a2cd061c76388cd4fe181b1edc6cbefa648, p521/src/eckey_impl.h ffa2d7c46d333bc5c2ac4d9864092369fae28f3c, p521/include/secp521r1.h af846ba67a23e32a20e0dd7029c91af005a806dd, p521/src/modules/silentpayments/main_impl.h 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6, p521/include/secp521r1_silentpayments.h 0770169b74e1b7a70339859f5cfdf465e2b82ed0, p521/src/test_verify.c 1fb434483a53abc660fb0ad4d2fd02f4a6713806."
  - "Static reading of the pinned source only. No library code and no contributor harness was compiled or run. The value of y was computed with a short Python script (y = b^((p+1)/4) mod p, checked y^2 = b, even root taken)."
  - "The claim covers the 66-byte packed input placed anywhere inside the output object, so that all 66 input bytes are cleared by the memset. 67-byte and 133-byte inputs inside a pubkey are refused (zeroed prefix byte), so they fail closed and are not part of the claim."
  - "The input parameter is a const unsigned char pointer and the output structs expose a public data array, so the overlap needs no cast."
evidence: "Static reading of p521/src/p521_impl.h blob 96863a2cd061c76388cd4fe181b1edc6cbefa648 lines 278-290 (memset at 282, input check 283, parse 284, save 287); p521/src/eckey_impl.h blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c lines 23-39 (packed66 parse: reserved bits 0 at 29, parity 0 at 32, x = 0 accepted at 35, p521_ge_set_xo_var at 38) and 55-80 (size dispatch; 67-byte path needs prefix 0x02/0x03 at 58, 133-byte path needs 0x04/0x06/0x07 at 64); p521/src/modules/silentpayments/main_impl.h blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6 lines 294-298 (label save) and 310-324 (memset 315, parse 318, save 322); p521/include/secp521r1.h lines 88-92 (pubkey struct, 132 bytes), 170-175 (prototype) and 251 (only aliasing remark); p521/include/secp521r1_silentpayments.h lines 90-111 (label struct, 136 bytes, and prototype); p521/src/test_verify.c lines 604-605 and 679-680 (0x00^66 parses with result 1). Upstream comparison: bitcoin-core/secp256k1 at 813a75ea98aa5fde3956951114bdab0000e7d66d src/secp256k1.c lines 264-278 (same order, 33/65-byte inputs only). Own computation: y = 0x12df13601594a883ef2d935e44bb90bf4d6619b74e52af7552f97769011c0719eb439cfab2a88d40fe59a2bed1f43557169a2d0a2ccd280c607b92bbf51ffe0b078 satisfies y^2 = b mod p. No code was executed."
finder_confidence: 0.85
prior_art: "Searched with MCP search and duplicate_check and with git grep over findings and graveyard for both function names. No finding records this case. GRV-073023 (a null result on keypair_tweak_add) ran an in-place 66-byte ec_pubkey_parse in its own harness, saw it return 1, and raised it only as a follow-up; this finding records and explains that observation from the source and extends it to the label parser. The proposed follow-ups LEAD-auto-GRV-073023-1, LEAD-auto-GRV-072695-1, LEAD-auto-FND-109585-2, LEAD-auto-GRV-073754-2 and LEAD-auto-FND-115899-1 ask about this overlap; this finding answers them. GRV-073754 answered whether line 282 runs before the input check and parse (yes) and left the overlap as an open follow-up, guessing that an in-place call would always fail; this finding settles that follow-up and shows the call succeeds for the packed format. FND-106430 and FND-112832 record that a zero-filled 66-byte output parses as (0, +sqrt(b)) in the serializers' failure path; this finding is about the parsers' success path with an overlapping input, a different function and trigger. FND-109585 records the same zero-before-read order in secp521r1_ec_pubkey_combine, where the call fails closed. FND-115899 is about secp521r1_silentpayments_recipient_label_create, a different function. GRV-071613 and GRV-073867 confirm 0x00^66 parses as (0, +sqrt(b)) without discussing overlap."
links:
  - type: "cites"
    target: "GRV-073023"
    note: "Null result whose harness saw an in-place 66-byte ec_pubkey_parse return 1 and left it as a follow-up; this finding records it"
  - type: "cites"
    target: "GRV-073754"
    note: "Null result on the order at line 282 that left input-in-output overlap as an open follow-up; this finding answers it"
  - type: "cites"
    target: "FND-106430"
    note: "Records that 0x00^66 is the valid packed encoding of (0, +sqrt(b)), for the serializers' failure output"
  - type: "cites"
    target: "FND-109585"
    note: "Same zero-before-read order in ec_pubkey_combine, which fails closed; here the call succeeds"
  - type: "cites"
    target: "GRV-071613"
    note: "Confirms the packed parser decodes 0x00^66 to (0, y0)"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "278-290"
    symbol: "secp521r1_ec_pubkey_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L278-L290"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "23-80"
    symbol: "p521_eckey_pubkey_parse_packed, p521_eckey_pubkey_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L23-L80"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "294-324"
    symbol: "p521_sp_label_save, secp521r1_silentpayments_recipient_label_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L294-L324"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "170-175"
    symbol: "secp521r1_ec_pubkey_parse prototype (pubkey struct at lines 88-92, only aliasing remark at line 251)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L170-L175"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "90-111"
    symbol: "secp521r1_silentpayments_label, secp521r1_silentpayments_recipient_label_parse prototype"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L90-L111"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "598-610"
    symbol: "test that parses 0x00^66 with result 1 (again at lines 679-680)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L598-L610"
follow_ups:
  - title: "Does any test show secp521r1_silentpayments_recipient_label_parse refusing a malformed 66-byte label?"
    question: "secp521r1_silentpayments_recipient_label_parse (p521/src/modules/silentpayments/main_impl.h lines 310-324) must return 0 and leave the label all zero for a packed label with a reserved bit of byte 0 set, with x >= p, or with an x that is not on the curve. The only test, p521/src/test_verify.c lines 510-513, round-trips one valid label; p521/src/tests.c has no label test; p521/fuzz/fuzz_p521.c case 6 (lines 229-236) checks only inputs that parse. Is any of these refusals, and the zeroed label after it, checked anywhere?"
    why: "Labels are parsed from stored wallet data; a refusal path that no test or fuzz check reaches could accept a malformed label unnoticed."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does any test give secp521r1_silentpayments_recipient_label_serialize a label whose 4-byte magic is wrong?"
    question: "secp521r1_silentpayments_recipient_label_serialize (p521/src/modules/silentpayments/main_impl.h lines 326-339) loads the label through p521_sp_label_load (lines 300-308), which must refuse a label whose first four bytes differ from the label magic (line 302), whose y is zero (line 305) or whose point is off the curve (line 306), calling the illegal-argument callback and returning 0. The illegal-callback block of p521/src/test_verify.c (from line 754) has no label case, line 511 serializes only a valid label, p521/src/tests.c has no label test, and p521/fuzz/fuzz_p521.c case 6 serializes only labels that parsed. Is any of these refusals checked?"
    why: "A label object can be copied from storage; the magic check is the only thing that stops an arbitrary 136-byte object from being serialized as a label, and nothing exercises it."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Two parse functions clear the output before reading a packed key that may lie inside it

## What the text says

secp521r1.h, lines 170-175, and secp521r1_silentpayments.h, lines 100-111, declare the public-key parser and the label parser. Neither says whether the input may lie inside the output object. The library's only overlap rule, secp521r1.h line 251, allows it for one signature function. In this library's 66-byte packed format, 66 zero bytes is a valid encoding of a curve point; the library's tests accept it (test_verify.c, lines 604-605).

## The issue

This finding is about the libsecp521r1 port, not about SHRINCS. Both parsers clear their output first (p521_impl.h line 282; silentpayments main_impl.h line 315) and read the input afterwards (lines 284 and 318). If a 66-byte packed input lies inside the output object, it has become 66 zero bytes when it is read. The parser accepts that as the point with x = 0 and even y, returns 1, and stores that fixed point instead of the caller's key or label. Upstream libsecp256k1 has the same order, but there a zeroed key is refused.

## Does it matter

A little. The caller must place the input inside the output, which the opaque-type convention discourages. Nothing secret leaks and no signature is forged, but the call reports success with a key the caller never gave, so a wallet could verify against it or pay to it.

## What would fix it

Copy the 66 input bytes into a local buffer before clearing the output, or parse into a local point first and clear the output only on failure. Alternatively, state in both prototypes that input and output must not overlap in memory.

## Words I introduce

Overlap: a call in which the input pointer points into the memory of the output object. In place: passing bytes stored in the output object as the input of the function that writes that object. Packed format: the library's 66-byte public-key encoding (x with a parity bit in byte 0).

## Technical analysis and evidence

Static reading of the pinned source (rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258). No library code and no harness was compiled or run.

### How the question bears on this

The question asks whether `secp521r1_ec_pubkey_parse` clears `*pubkey` (line 282) before it checks `input` (line 283), so that an invalid input never leaves a stale key. It does, and for a separate input buffer that ordering is sound. The same ordering has a consequence the question does not cover: because the clear runs before the input is read, an input stored inside `*pubkey` is cleared too, and for the packed format the cleared bytes are a valid key. The call then returns 1 with a wrong key rather than 0.

### secp521r1_ec_pubkey_parse (p521/src/p521_impl.h, blob 96863a2cd061c76388cd4fe181b1edc6cbefa648)

- Line 281 checks `pubkey`, line 282 runs `memset(pubkey, 0, sizeof(*pubkey))` over the 132-byte struct (secp521r1.h lines 88-92), line 283 checks `input`, line 284 calls `p521_eckey_pubkey_parse(&Q, input, inputlen)`, line 287 saves `Q` into `pubkey`, line 289 returns 1.
- Trace with `inputlen == 66` and `input == pubkey->data` (or `pubkey->data + 66`, or any offset up to 66): after line 282 all 66 input bytes are zero. `p521_eckey_pubkey_parse` dispatches on size 66 to `p521_eckey_pubkey_parse_packed` (eckey_impl.h line 56). There, `pub66[0] & 0x7e` is 0 (line 29), `y_odd` is 0 (line 32), `xbuf` is all zero, `p521_fe_set_bytes_limit` accepts x = 0 (line 35, 0 < p), and `p521_ge_set_xo_var(elem, 0, 0)` (line 38) succeeds because b is a square mod p. The function returns 1 with `*pubkey` = BE66(0) || BE66(y0), y0 = 0x12df1360...e0b078 (full value in the evidence field), the even square root of b.
- The library's tests confirm the parse of 0x00^66: test_verify.c lines 604-605 and 679-680 parse a zeroed 66-byte buffer and `CHECK(... == 1)`.
- With `inputlen == 67` or `133` inside the struct, the zeroed prefix byte fails the checks at eckey_impl.h lines 58 and 64, and the call returns 0. Those cases fail closed and are not part of this claim (a 133-byte input cannot lie wholly inside the 132-byte struct anyway).

### secp521r1_silentpayments_recipient_label_parse (p521/src/modules/silentpayments/main_impl.h, blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6)

- Line 314 checks `label`, line 315 runs `memset(label, 0, sizeof(*label))` over the 136-byte struct (secp521r1_silentpayments.h lines 90-98), line 316 checks `in66`, line 318 calls `p521_eckey_pubkey_parse(&ge, in66, 66)`, line 322 calls `p521_sp_label_save` (lines 294-298: 4-byte magic, then the 132-byte point), line 323 returns 1.
- With `in66` anywhere in `label->data[0..70]`, the same trace gives a valid label holding the point (0, y0) under the correct magic, and the call returns 1.

### Upstream comparison

bitcoin-core/secp256k1 at 813a75ea98aa5fde3956951114bdab0000e7d66d, src/secp256k1.c lines 264-278: `secp256k1_ec_pubkey_parse` clears the 64-byte pubkey at line 270 and parses afterwards. Inputs are 33 or 65 bytes; a 33-byte input inside the struct is zeroed to prefix 0x00 and refused by `secp256k1_ge_parse33`, and a 65-byte input cannot lie wholly inside 64 bytes. So the port kept the order, but with the packed format the same misuse now succeeds.

### Severity

Low (policy/severity.yaml): a real mechanism that needs a caller-chosen precondition the opaque-type convention discourages, with no path to a broken property. The substituted point is fixed and public, with no known discrete logarithm; nothing secret is read or written. The call succeeds with a wrong result instead of failing closed, which is what separated the accepted low findings FND-107998, FND-112572 and FND-113549 from the informational FND-109585.

### Prior work

- GRV-073023 observed in its own harness that an in-place 66-byte `secp521r1_ec_pubkey_parse` returns 1 and raised it as a follow-up, not as a finding. This record explains the result from the source, gives the substituted point, and adds the label parser.
- GRV-073754 answered the ordering at line 282 and raised the overlap as an open follow-up, expecting an in-place call to fail; it succeeds for the packed format.
- FND-106430 and FND-112832: a zero-filled 66-byte serializer output parses as (0, +sqrt(b)). Different functions (the serializers) and a different trigger (failure output, not an overlapping input).
- FND-109585: the same clear-before-read order in `secp521r1_ec_pubkey_combine`, failing closed.
- FND-115899: `secp521r1_silentpayments_recipient_label_create`, a different function.
- GRV-071613, GRV-073867: 0x00^66 decodes to (0, y0); no overlap discussed.
