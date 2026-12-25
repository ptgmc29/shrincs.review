---
id: "FND-119281"
type: "finding"
title: "secp521r1_hd_xpriv_seckey returns 1 with a truncated secret key when seckey66 starts inside the xpriv"
summary: "In libsecp521r1's HD module, secp521r1_hd_xpriv_seckey clears seckey66 before validating the xpriv. If seckey66 starts 15 to 79 bytes into the xpriv, only the high scalar bytes are cleared, validation passes, and the call returns 1 with the low bytes of the key (one byte at offset 79)."
authors: [132421579]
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
task: "TASK-107004"
lease: "LSE-130875"
finding_type: "impl-bug"
claim: "This finding is about the libsecp521r1 port, not about the SHRINCS specification. In rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_hd_xpriv_seckey (p521/src/modules/hd/main_impl.h lines 257-273, blob 31370d670de098ffc26d7814324f28f8257b9b87) runs memset(seckey66, 0, 66) at line 262, validates the xpriv with p521_hd_validate_xpriv at line 264, and copies xpriv->data + 80 into seckey66 at line 270. Let k be the byte offset of seckey66 inside xpriv->data (an unsigned char data[146] array, p521/include/secp521r1_hd.h lines 16-19). For every k from 15 to 79 the output lies entirely inside the 146-byte struct, the 7-byte header at bytes 0..6 survives, the depth-0 metadata rule (main_impl.h lines 86-91) still holds, and the memset clears only the top k - 14 bytes of the stored scalar at bytes 80..145. The remaining value d mod 256^(80 - k) is below n and is nonzero except with probability about 256^-(80 - k), so p521_scalar_set_b66_seckey (p521/src/scalar_impl.h lines 226-233) accepts it, line 270 then runs memcpy over source and destination ranges that overlap by k - 14 bytes, and the function returns 1. Under memmove-like copy semantics the output is exactly d mod 256^(80 - k): 64 bytes at k = 16, 16 bytes at k = 64 and one byte at k = 79. For k = 15 the output equals d only when the top scalar byte was already zero. The stored scalar in the caller's xpriv is overwritten as well. The exact overlap k = 80 still returns 0, as already recorded. Offsets 81 to 145, which need a larger enclosing buffer, also return 1 with a different key (the original with its low bytes cleared). The header declares no non-overlap rule for this function (secp521r1_hd.h lines 64-69); the only aliasing remark in the public headers (p521/include/secp521r1.h line 251) permits overlap for a different function."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a deviation with no plausible path to a broken property. The trigger is a caller-chosen output pointer that starts inside the caller's own xpriv at offset 15 to 79 (or 81 to 145 in a shared buffer); disjoint callers, and every documented use, are unaffected, and nothing secret is disclosed to a third party. It is above informational because the call fails open: it returns 1 with a secret key that differs from the stored one and can be as short as one byte, which a caller could then use to sign or derive. The fail-closed exact overlap of the same function was accepted at informational, and the sibling fail-open shifted overlap in secp521r1_hd_xpub_pubkey was accepted at low, so low is the calibrated row. It stays below medium because no adversary controls the overlap."
assumptions:
  - "PIN-EXT-ext-libsecp521r1 is rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258. Blobs were recomputed with git rev-parse on the pinned tree: p521/src/modules/hd/main_impl.h 31370d670de098ffc26d7814324f28f8257b9b87, p521/include/secp521r1_hd.h 5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4, p521/include/secp521r1.h af846ba67a23e32a20e0dd7029c91af005a806dd, p521/src/scalar_impl.h 8278df4baf268279963cdadd4825db7f699ccb2d, p521/vectors/roasbeef_packed66/hd.txt a11f6ae2cb50981605747073b1fbf6f55261cdb7."
  - "Static reading of the pinned source plus clean-room python3 -I (standard library only) byte models. No upstream code, test, or contributor harness was compiled or run."
  - "The overlap is created by the caller: seckey66 is a plain unsigned char pointer and xpriv->data is a public unsigned char member, so offsets 15 to 79 need no cast and stay inside the 146-byte object. Offsets 81 to 145 need an enclosing buffer that extends past the struct."
  - "The memcpy at line 270 with overlapping ranges is undefined behaviour in C (C11 7.24.2.1). The closed-form output assumes memmove-like or forward byte-order copy; a backward copy gives a different wrong output. The return value of 1 does not depend on the copy order, because it is decided at line 264 before the copy."
evidence: "Static reading of p521/src/modules/hd/main_impl.h blob 31370d670de098ffc26d7814324f28f8257b9b87: lines 11-21 (146-byte layout, scalar at bytes 80..145), lines 81-93 (p521_hd_validate_xpriv: header compare at 83, depth-0 metadata rule at 86-91, scalar check at 92), lines 257-273 (memset 262, validate 264, return 0 at 268, memcpy 270, return 1 at 272). p521/src/scalar_impl.h lines 226-233: p521_scalar_set_b66_seckey accepts any nonzero value below n. Clean-room standard-library python3 -I byte models of lines 262-270 and 81-93 verify three checks: (1) full-range sweep of every overlapping offset k from -65 to 145 with an xpriv embedded in a 400-byte buffer, 400 random keys per offset at depths 0 and 2, gives always 0 for k in [-65, 5] and k = 80, always 1 with the original key for k in [6, 14] (no scalar byte touched), and 1 with a different key for k in [15, 79] and [81, 145] (k = 15 is about half, matching the top scalar byte being 0 or 1); (2) formula check for every k in [15, 79] over 600 keys each confirms the output under memmove and forward copy equals d mod 256^(80 - k), and a backward copy gives yet another value; (3) vector check on the vendored hd/master.private vector (hd.txt line 5, stored scalar 00d9bb1e...f6e795dcf0c4) yields k = 16 returning 1 with a 512-bit key, k = 64 returning 1 with 0x9aeceff1529e98697348f6e795dcf0c4, k = 79 returning 1 with 0xc4, and k = 80 returning 0."
finder_confidence: 0.9
prior_art: "Searched findings and graveyard with git grep for secp521r1_hd_xpriv_seckey, ran the duplicate check (no duplicate; nearest FND-117183 at 0.313), and searched open pull requests. FND-115897 (informational, accepted) records the same zero-before-read order in this function but limits its claim to exact overlaps, states that other partial overlaps are not part of the claim, and concludes that no call returns 1 with a wrong key; this finding covers the shifted offsets it excluded, where the call does return 1. GRV-072600 measured one shifted offset (k = 79) returning 1 with the stored scalar shrunk to a small value and did not count it as a defect because no documented use forms that pointer; this finding enumerates the full range 15 to 79 (and 81 to 145), gives the closed form of the output, and argues, with the accepted sibling FND-117183 (secp521r1_hd_xpub_pubkey, shifted overlap returns 1 with a wrong point, low), that a success return with a wrong key is a fail-open defect even when the caller chooses the overlap. GRV-077501 read only the exact self-overlap. The proposed follow-up raised by FND-116258 asks exactly this question and is settled here."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-115897"
    note: "Same function, exact overlap only (fails closed); this finding covers the shifted offsets it excluded, which fail open"
  - type: "cites"
    target: "FND-117183"
    note: "Accepted low sibling: shifted overlap in secp521r1_hd_xpub_pubkey returns 1 with a wrong point"
  - type: "cites"
    target: "GRV-072600"
    note: "Observed one shifted offset (k = 79) returning 1 and judged it no defect; this finding enumerates the full range and gives the closed-form output"
  - type: "cites"
    target: "FND-116258"
    note: "Raised this question as a proposed follow-up"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "257-273"
    symbol: "secp521r1_hd_xpriv_seckey"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L257-L273"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "81-93"
    symbol: "p521_hd_validate_xpriv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L81-L93"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "226-233"
    symbol: "p521_scalar_set_b66_seckey"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L226-L233"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "16-69"
    symbol: "secp521r1_hd_xpriv, secp521r1_hd_xpriv_seckey prototype"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L16-L69"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "246-256"
    symbol: "secp521r1_ecdsa_signature_normalize (only aliasing remark in the public headers)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L246-L256"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/vectors/roasbeef_packed66/hd.txt"
    blob: "a11f6ae2cb50981605747073b1fbf6f55261cdb7"
    lines: "5"
    symbol: "hd/master.private"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/vectors/roasbeef_packed66/hd.txt#L5"
evidence_receipts:
  - claim: "secp521r1_hd_xpriv_seckey clears seckey66 at line 262 before validating xpriv at line 264, and copies xpriv->data + 80 to seckey66 at line 270 only after validation succeeds."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned file; no build or run."
  - claim: "For every offset k from 15 to 79 the cleared region spares the header, the shortened scalar passes the nonzero and below-n check, and the call returns 1 with d mod 256^(80 - k) under memmove or forward copy."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Clean-room python3 -I byte model of lines 262-270 and 81-93; the overlapping memcpy is undefined in C, so real output may differ, but the return value of 1 does not."
  - claim: "Enumerating every overlapping offset from -65 to 145 gives return 0 only for -65..5 and 80, the original key for 6..14, and a different key with return 1 for 15..79 and 81..145."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Random keys at depths 0 and 2, 400 per offset; models the C logic, does not execute it."
  - claim: "On the vendored hd/master.private vector, offset 79 returns 1 with the one-byte key 0xc4 and offset 80 returns 0."
    pin_index: 5
    method: "derivation"
    result: "supports"
    limitations: "Applies the byte model to the vector bytes; the C library was not run."
follow_ups:
  - title: "Does secp521r1_hd_xpub_from_xpriv return 1 with a truncated scalar's key when xpub starts inside the xpriv scalar?"
    question: "secp521r1_hd_xpub_from_xpriv (p521/src/modules/hd/main_impl.h lines 108-137) zeroes the 146-byte xpub at line 117 before it validates xpriv at line 120. If xpub starts at xpriv->data + k with k from 81 to 145 in a larger caller buffer, the header and the high scalar bytes survive and only the low scalar bytes are zeroed. Does validation then accept the shortened scalar, so that the call returns 1 with an xpub whose packed66 key at bytes 80..145 belongs to a different secret than the one the caller stored?"
    why: "A success return with a packed66 public key for the wrong secret would let a wallet hand out a receive key it cannot later match to its own xpriv; the exact-overlap case is recorded as fail-closed, but the shifted range is unchecked for this function."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_keypair_create return 1 with a truncated secret key when seckey66 overlaps the tail of the keypair?"
    question: "secp521r1_keypair_create (p521/src/modules/extrakeys/main_impl.h lines 40-62) zeroes the whole 198-byte keypair at line 48 before it reads seckey66 at lines 53-54. If seckey66 starts inside the last 65 bytes of keypair->data and runs past its end, only the high bytes of the 66-byte secret are zeroed. Does p521_scalar_set_b66_seckey then accept the shortened scalar, so that the call stores it in keypair->data[0..65], derives the matching public key, and returns 1 with a keypair whose secret differs from the caller's 66-byte key?"
    why: "keypair_create feeds the secret scalar into ecmult_gen and the stored keypair is later used for signing; a success return with a shortened scalar would silently replace a full-size key with a much smaller one."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# secp521r1_hd_xpriv_seckey returns 1 with a truncated secret key when seckey66 starts inside the xpriv

## What the text says

The header secp521r1_hd.h, lines 64-69, declares secp521r1_hd_xpriv_seckey, which extracts "the 66-byte secret key" from an extended private key. Lines 16-19 make that key a struct holding one 146-byte array; hd/main_impl.h, lines 11-21, puts the secret scalar in its last 66 bytes. The header states no overlap rule; the only overlap remark, secp521r1.h line 251, concerns another function.

## The issue

This finding is about the libsecp521r1 port, not about SHRINCS itself. In hd/main_impl.h the function clears seckey66 at line 262, validates the key at line 264, then copies the stored scalar at line 270. If seckey66 starts 15 to 79 bytes into the key's array, the clear wipes only the high bytes of the stored scalar. The shortened scalar is still nonzero and below the group order, so validation passes, the copy runs between overlapping ranges, and the call returns 1. The secret handed back keeps only the low bytes: 16 bytes at offset 64, one byte at offset 79.

## Does it matter

Only for callers who place the output inside the key, which is unusual. For them the call reports success with a different, possibly tiny secret key that may then sign or derive, and the stored key is destroyed. Exact overlap at offset 80 still refuses.

## What would fix it

Validate first and copy the scalar into a local 66-byte buffer before writing seckey66, as the derivation functions already build into a local copy. Or state in the header that seckey66 must not overlap the extended key.

## Words I introduce

Offset: the distance in bytes from the start of the extended key's 146-byte array to where seckey66 begins. Overlap: an output buffer that shares bytes with an input. Shortened scalar: the stored secret after its high bytes were set to zero.

## Detailed write-up

### Answer to the question

The task asked whether passing seckey66 = xpriv->data + 80 makes the line 262 memset corrupt the xpriv before line 264 validates it. Yes, but that exact case fails closed: the 66 scalar bytes become zero, p521_scalar_set_b66_seckey refuses zero at line 92, the function returns 0 at line 268, and line 270 is never reached. That outcome is already recorded in FND-115897 (exact overlap, informational) and was measured in GRV-072600. The header (secp521r1_hd.h lines 64-69) neither permits nor forbids the overlap; the only aliasing permission in the public headers (secp521r1.h line 251) is for secp521r1_ecdsa_signature_normalize.

The new part is what happens one byte or more before the scalar.

### Trace at commit 5576d1da62415864b2046e0e208ad63f89d95258

Source: p521/src/modules/hd/main_impl.h, blob 31370d670de098ffc26d7814324f28f8257b9b87.

1. Line 262: memset(seckey66, 0, 66). With seckey66 = xpriv->data + k this clears bytes k .. k + 65 of the xpriv.
2. Line 264: p521_hd_validate_xpriv (lines 81-93) checks bytes 0..6 against "P521", 0x04, 0x01, 0x00; if byte 7 (depth) is 0 it requires bytes 8..15 to be zero; then it calls p521_scalar_set_b66_seckey on bytes 80..145, which accepts any value v with 0 < v < n (p521/src/scalar_impl.h lines 226-233).
3. Line 270: memcpy(seckey66, xpriv->data + 80, 66), reached only when line 264 returned 1.

For 15 <= k <= 79:

- Bytes 0..6 are untouched (k >= 7), so the header compare passes. Byte 6 is the private-kind byte 0x00, so even k = 6 would keep it.
- If k <= 15 the depth or metadata bytes may be cleared, but clearing only moves them toward the depth-0 rule (all zero), so the rule still passes.
- Scalar bytes 80 .. k + 65 (the top k - 14 bytes) are cleared; bytes k + 66 .. 145 (the low 80 - k bytes) survive. The surviving value is d mod 256^(80 - k), which is below n and is zero only if all low 80 - k bytes of d were zero.
- Validation returns 1, line 270 copies 66 bytes from offset 80 to offset k. The ranges overlap by k - 14 bytes, which C leaves undefined for memcpy (C11 7.24.2.1). With memmove or forward byte-order semantics the output is d mod 256^(80 - k), left-padded with zeros to 66 bytes.
- The function returns 1 at line 272.

| k | scalar bytes cleared | low bytes kept | max key size |
|---|---|---|---|
| 15 | 1 (top byte, already 0x00 about half the time) | 65 | 520 bits |
| 16 | 2 | 64 | 512 bits |
| 40 | 26 | 40 | 320 bits |
| 64 | 50 | 16 | 128 bits |
| 79 | 65 | 1 | 8 bits |
| 80 | 66 | 0 | refused (return 0) |

For 81 <= k <= 145 the output runs past the end of the 146-byte struct, so it needs an enclosing buffer. There the top bytes survive and the low bytes are cleared; the value is nonzero unless only a zero top byte survives (k = 81 about half the time), so the call again returns 1 with a different key.

For k <= 5 (including negative offsets) the header is cleared and the call returns 0. For 6 <= k <= 14 no scalar byte is touched, the copy does not overlap, and the original key is returned, although header-adjacent metadata in the caller's xpriv is cleared.

### Clean-room checks

All checks were run with clean-room standard-library python3 -I byte models of lines 262-270 and 81-93 (no separate evidence files attached so this stays a single-file record PR):

- Full-range sweep: every offset from -65 to 145, xpriv embedded at offset 100 of a 400-byte buffer, 400 random keys per offset at depths 0 and 2. Result: return 0 always for [-65, 5] and 80; original key always for [6, 14]; return 1 with a different key observed for [15, 79] and [81, 145].
- Closed-form formula check: for each k in [15, 79], 600 keys, asserts the memmove and forward-copy outputs equal d mod 256^(80 - k); a backward-copy model gives yet another wrong value, showing the exact bytes depend on the memcpy implementation while the return value of 1 does not.
- Vendored vector check on hd/master.private (p521/vectors/roasbeef_packed66/hd.txt line 5, scalar 00d9bb1e643c...f6e795dcf0c4): k = 16 returns 1 with a 512-bit key, k = 40 with a 319-bit key, k = 64 with 0x9aeceff1529e98697348f6e795dcf0c4, k = 79 with 0xc4, k = 80 returns 0.

### Control

The disjoint call (seckey66 outside the xpriv) returns 1 with the stored scalar unchanged in every model run, and offsets 6 to 14, which overlap the xpriv but not its scalar, also return the original key. The defect needs the clear at line 262 to reach the scalar while sparing the header.

### Why this differs from the prior records

- FND-115897 covers the exact overlap in this and three other HD functions, explicitly excludes partial overlaps, and states that no call returns 1 with a wrong key. The shifted range above does.
- GRV-072600 observed k = 79 returning 1 and set it aside because no documented use forms that pointer. The accepted sibling FND-117183 shows that a shifted overlap returning 1 with a wrong value in secp521r1_hd_xpub_pubkey is treated as a low defect; the same reasoning applies here, and the wrong value here is a secret key.
- The derivation functions in the same file (lines 145 and 216) build into a local struct and write the output last, which is the fix shape suggested above.

### Suggested fix shape (not upstream code)

Run p521_hd_validate_xpriv first, serialize the validated scalar with p521_scalar_get_b66 into a local 66-byte buffer, clear the scalar, and only then write seckey66 (zero on failure, the local buffer on success), wiping the local buffer afterwards. This keeps the zero-on-failure contract and makes every overlap either refuse or return the original key.

### Process notes

Static reads at the pinned commit plus clean-room models only; no upstream code was compiled or run. The overlapping memcpy at line 270 was modelled, not executed.
