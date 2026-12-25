---
id: "FND-125146"
type: "finding"
title: "Record says the packed 66-byte serializer clears byte 0 with a mask; it only asserts it in debug builds"
summary: "A merged null-result record says p521_eckey_pubkey_serialize_packed leaves bits 6..1 of byte 0 zero through a 'pub66[0] &= 0xfeU guard'. At 5576d1da eckey_impl.h L48 is VERIFY_CHECK((pub66[0] & 0xfeU) == 0), compiled out in release builds; no mask is applied. Normalization alone makes the bits zero."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-107358"
lease: "LSE-138514"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly mislead a reader. The record's injectivity argument names a masking statement as the reason byte 0 has only four values; that statement does not exist, and taken literally it would also clear bit 520 of x. The library is unaffected."
finder_confidence: 0.98
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-071417 says in where_it_broke 'serialize_packed sets bit7 exactly when y is odd and leaves bits 6..1 zero (pub66[0] &= 0xfeU guard)'. At 5576d1da, p521_eckey_pubkey_serialize_packed (eckey_impl.h L41-53) contains no &= at all. L48 is VERIFY_CHECK((pub66[0] & 0xfeU) == 0), which src/util.h L167-172 defines away unless VERIFY is set. Bits 6..1 are zero because L45 normalizes x and p521_fe_get_bytes then writes a value below 2^521."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "Release build means a library build without -DVERIFY, as in the p521/Makefile rule for libsecp521r1.a."
evidence: "eckey_impl.h (blob ffa2d7c4) L41-53: infinity check (L42), p521_fe_normalize_var on x and y (L45-46), p521_fe_get_bytes(pub66, &elem->x) (L47), VERIFY_CHECK((pub66[0] & 0xfeU) == 0) (L48), pub66[0] |= 0x80U when y is odd (L49-51). src/util.h (blob 3a8797de) L167-172: VERIFY_CHECK is CHECK under VERIFY and empty otherwise. field_9x58_impl.h (blob 9add48b4) L278: r[0] = w[8] >> 8, at most 1 for a normalized input. The two release-build checks of bits 6..1 are in the fuzz harness, fuzz_p521.c (blob 6c75db8d) L78 and L268."
prior_art: "Checked git grep over findings and graveyard for GRV-071417, gh pr list --state all for the record ID (its own PR and later records citing it), GitHub code search for the quoted statement, and MCP duplicate_check (no duplicate). GRV-072710, GRV-076135 and GRV-072455 describe L48 correctly as an assertion; none of them notes the error in GRV-071417. This finding corrects that record."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "41-53"
    symbol: "p521_eckey_pubkey_serialize_packed (VERIFY_CHECK at L48)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L41-L53"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "167-172"
    symbol: "VERIFY_CHECK definition"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L167-L172"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "274-284"
    symbol: "p521_fe_impl_get_bytes (byte 0 = w[8] >> 8)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L274-L284"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "78"
    symbol: "FUZZ_CHECK((ser66[0] & 0x7eU) == 0)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L78-L78"
evidence_receipts:
  - claim: "p521_eckey_pubkey_serialize_packed applies no mask to byte 0; L48 is an assertion."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "VERIFY_CHECK expands to nothing unless VERIFY is defined."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob; build flags read from p521/Makefile."
  - claim: "For a normalized x, the 9x58 get_bytes writes byte 0 as w[8] >> 8, which is 0 or 1."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "The 21x25 get_bytes (field_21x25_impl.h L200-217) was read, not modelled; it writes the same big-endian value."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-071417"
    note: "The record whose masking statement this finding corrects."
  - type: "cites"
    target: "GRV-072710"
    note: "Prior null result that describes L48 correctly as an assertion and shows the fold makes bits 6..1 zero on both field layouts."
follow_ups:
  - title: "Are the release byte-0 checks on packed66 output in the fuzz harness ever run with the 21x25 field layout?"
    question: "In release builds the only checks that packed66 byte 0 has bits 6..1 clear are FUZZ_CHECK((ser66[0] & 0x7eU) == 0) in p521/fuzz/fuzz_p521.c (L78, L268); the serializer's own check at eckey_impl.h L48 is a VERIFY_CHECK. The fuzz targets in p521/Makefile (L138-145) are built with the default field layout, which is 9x58 wherever SECP256K1_WIDEMUL_INT128 is available. Does any CI job or make target build the fuzzer, or any release test that inspects byte 0, with the 21x25 layout (SECP256K1_WIDEMUL_INT64), whose p521_fe_impl_get_bytes (field_21x25_impl.h L200-217) produces byte 0 by different code?"
    why: "Packed66 bytes are hashed into Schnorr challenges and nonces, so a byte-0 slip in one field layout would change signatures on 32-bit builds only. If no release run covers 21x25, the layout is protected only by debug-build assertions."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Besides the debug assertion, does anything check byte 0 of packed66 keys before they enter the Schnorr challenge hash?"
    question: "secp521r1_schnorrsig_sign and secp521r1_schnorrsig_verify hash packed66 encodings of R and the public key produced by p521_eckey_pubkey_serialize_packed (eckey_impl.h L41-53). In release builds that function relies only on normalization for byte 0 to be in {0x00, 0x01, 0x80, 0x81}. Is there any release-path check (in the hash framing, the challenge function or the callers) that would refuse or detect a byte 0 outside that set before hashing, or is normalization the sole guarantee?"
    why: "The challenge must be byte-identical across implementations. Knowing whether the library has a release-path guard, or relies on one invariant, tells reviewers where a regression in normalization would surface: as an assertion, a refused input, or a silently different challenge."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record argues that libsecp521r1's packed 66-byte public key encoding is one-to-one. It says the serializer leaves bits 6 to 1 of the first byte zero by a masking statement that clears them.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The serializer has no such statement. Line 48 of eckey_impl.h is a debug assertion that those bits are already zero, and release builds compile it out (src/util.h, lines 167-172). The bits are zero only because the serializer reduces x below the field prime first (line 45). The 66-byte big-endian form of a value below 2^521 has a first byte of 0 or 1.

## Does it matter

The record's conclusion holds. But it names the wrong mechanism, and the mask it quotes would also clear the lowest bit of the first byte, which holds bit 520 of x. A reader relying on that mask would look for protection that release builds do not have.

## What would fix it

Say that the zero bits come from normalizing x before writing it, and that line 48 only asserts this in debug builds.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-071417, `where_it_broke`: "serialize_packed sets bit7 exactly when y is odd and leaves bits 6..1 zero
(`pub66[0] &= 0xfeU` guard), so byte0 has exactly four values {0x00, 0x01, 0x80, 0x81}."

### What the source has

`p521/src/eckey_impl.h` (blob `ffa2d7c4`), `p521_eckey_pubkey_serialize_packed`, L41-53:

    if (p521_ge_is_infinity(elem)) { return 0; }        /* L42-44 */
    p521_fe_normalize_var(&elem->x);                     /* L45 */
    p521_fe_normalize_var(&elem->y);                     /* L46 */
    p521_fe_get_bytes(pub66, &elem->x);                  /* L47 */
    VERIFY_CHECK((pub66[0] & 0xfeU) == 0);               /* L48 */
    if (p521_fe_is_odd(&elem->y)) { pub66[0] |= 0x80U; } /* L49-51 */

The function writes `pub66[0]` only through `get_bytes` and the `|= 0x80U`. `src/util.h` (blob `3a8797de`) L167-172
defines `VERIFY_CHECK(cond)` as `CHECK` under `VERIFY` and as nothing otherwise, and the `libsecp521r1.a` rule in
`p521/Makefile` does not pass `-DVERIFY`. In the 9x58 layout `p521_fe_impl_get_bytes` (L274-284) sets
`r[0] = w[8] >> 8`, where `w[8]` is at most `0x1ff` for a normalized element, so `r[0]` is 0 or 1. Had the mask
existed, `pub66[0] &= 0xfeU` would clear bit 0 of byte 0, which is bit 520 of x, and the encoding would lose
information for every x at or above 2^520.

### The task question

The task asks whether `p521_eckey_pubkey_serialize_packed` masks the unused leading bits to zero. It does not mask
them. It makes them zero by construction:

- **Normalization.** L45 brings x into [0, p - 1] with p = 2^521 - 1. The 66-byte big-endian encoding has 528 bits,
  so bits 527 to 521 are zero and byte 0 is 0 or 1.
- **Parity bit.** L49-51 then set bit 7 for odd y. No step writes bits 6 to 1.
- **Checks of the invariant.** In debug builds, L48 asserts bits 7 to 1 are zero before the parity bit is set. In
  release builds, the only checks are the fuzz harness's `FUZZ_CHECK((ser66[0] & 0x7eU) == 0)` (`fuzz_p521.c` L78 and
  L268), and the parser's refusal of any byte 0 with bits 6 to 1 set (`eckey_impl.h` L29-31).

This matches GRV-072710, which shows the fold makes those bits zero on both field layouts.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the quoted statement while auditing
merged records. I read the pinned blobs and the build rules myself. No upstream or contributor code was compiled or
run.
