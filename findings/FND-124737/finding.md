---
id: "FND-124737"
type: "finding"
title: "Record says the packed66 point parser has exactly two callers; Schnorr verify and adaptor preverify also do"
summary: "A merged null-result record says a grep finds exactly two call sites of p521_eckey_pubkey_parse_packed (pubkey parse and HD xpub validation) and offers that caller map for reuse. At 5576d1da secp521r1_schnorrsig_verify (L109) and secp521r1_adaptor_preverify (L224) also call it on the 66-byte R."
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
task: "TASK-104893"
lease: "LSE-138003"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record offers its caller map of the packed66 parser for reuse; it omits the two signature-verification paths, which are the callers that parse attacker-chosen bytes most often."
finder_confidence: 0.98
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-082989 says 'Grepping the pinned tree shows exactly two call sites of p521_eckey_pubkey_parse_packed: p521_eckey_pubkey_parse (eckey_impl.h:57 ...) and p521_hd_validate_xpub (hd/main_impl.h:105 ...)', calls every packed66 caller 'p521_eckey_pubkey_parse L57 and p521_hd_validate_xpub L105', and offers this 'full caller map' for reuse. At 5576d1da, schnorrsig/main_impl.h L109 (secp521r1_schnorrsig_verify) and L224 (secp521r1_adaptor_preverify) also call it on the R half of a signature; tests_exhaustive.c L303 and two MuSig sites call it too."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "The MuSig call sites (session_impl.h L236, L270) are outside this review's scope and are mentioned only for completeness."
evidence: "grep -rn 'p521_eckey_pubkey_parse_packed(' p521/src at the pinned commit, excluding the definition: eckey_impl.h (blob ffa2d7c4) L57; modules/hd/main_impl.h (blob 31370d67) L105; modules/schnorrsig/main_impl.h (blob 1388b9f9) L109 'if (!p521_eckey_pubkey_parse_packed(&R, sig132)) {' and L224 'if (!p521_eckey_pubkey_parse_packed(&R, presig132)) {'; tests_exhaustive.c L303; modules/musig/session_impl.h L236, L270. eckey_impl.h L23-39 is the parser with the 0x7e check at L29-31."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate; nearest TASK-104894 at 0.41, a question, not a correction). FND-107698, cited by the record, and FND-106430 are prior findings on the packed66 encodings; this finding concerns only the record's caller census."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "98-125"
    symbol: "secp521r1_schnorrsig_verify (parse_packed on R at L109)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L98-L125"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "210-249"
    symbol: "secp521r1_adaptor_preverify (parse_packed on R at L224)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L210-L249"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "23-57"
    symbol: "p521_eckey_pubkey_parse_packed and p521_eckey_pubkey_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L23-L57"
evidence_receipts:
  - claim: "secp521r1_schnorrsig_verify parses the signature's R with p521_eckey_pubkey_parse_packed and returns 0 if it fails."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "secp521r1_adaptor_preverify parses the pre-signature's R with the same function."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The parser rejects any input with bits 6..1 of byte 0 set before reading the parity bit or x."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-082989"
    note: "The record whose caller census this finding corrects."
  - type: "cites"
    target: "FND-107698"
    note: "Prior finding on the packed66 encodings, cited by the record."
follow_ups:
  - title: "Does p521_hd_validate_xpub reject an xpub whose packed key byte 80 has reserved bits set before any child derivation?"
    question: "p521_hd_validate_xpub (p521/src/modules/hd/main_impl.h L105) passes xpub->data + 80 to p521_eckey_pubkey_parse_packed, which rejects (byte & 0x7e) != 0. Do all public HD functions that take an xpub (child derivation, serialisation, fingerprinting) call p521_hd_validate_xpub before reading data + 80, or do any read the key bytes directly and so accept a reserved-bit encoding?"
    why: "A function that reads the packed key without the validator could derive from or fingerprint an encoding the parser rejects."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Can secp521r1_adaptor_presign's self-check through adaptor_preverify fail for a pre-signature presign produced itself?"
    question: "secp521r1_adaptor_presign (p521/src/modules/schnorrsig/main_impl.h L127-209) rejects R == T and zero k, then calls secp521r1_adaptor_preverify on its own output (L188). preverify re-parses R with p521_eckey_pubkey_parse_packed (L224), recomputes R - T with the variable-time add (L237-241) and checks the equation (L248). Is there any valid input (key, adaptor point, message) for which presign's checks pass but preverify returns 0, so that presign zeroes its output and fails?"
    why: "A self-check that can fail on honest input would make pre-signing fail for some keys or messages without an error the caller can act on."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the parser for 66-byte packed points says that a search of the pinned tree finds "exactly two call sites": the general public-key parser and the HD extended-public-key validator. It offers this as the "full caller map" for reuse.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The same parser is also called by Schnorr signature verification on the first 66 bytes of every signature (schnorrsig/main_impl.h, line 109), and by adaptor pre-signature verification (line 224). The exhaustive test suite and the out-of-scope MuSig module call it as well. So the caller map misses the two in-scope paths that parse signature bytes.

## Does it matter

The library is unaffected. The extra callers use the same parser, so they get the same reserved-bit rejection the record verified. The caller map offered for reuse is incomplete.

## What would fix it

Add Schnorr verification (line 109) and adaptor pre-verification (line 224) to the caller list.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082989:
- body: "**Caller census:** Grepping the pinned tree shows exactly two call sites of `p521_eckey_pubkey_parse_packed`:
  `p521_eckey_pubkey_parse` (`eckey_impl.h:57` ...) and `p521_hd_validate_xpub` (`hd/main_impl.h:105` ...)."
- `where_it_broke`: "Every packed66 caller (p521_eckey_pubkey_parse L57 and p521_hd_validate_xpub L105) routes through it".
- `reusable_parts`: "... plus full caller map (p521_eckey_pubkey_parse and p521_hd_validate_xpub)".

### What the source has

`grep -rn 'p521_eckey_pubkey_parse_packed(' p521/src` at the pinned commit, excluding the definition:

| file | line | caller | input |
|---|---|---|---|
| `eckey_impl.h` (blob `ffa2d7c4`) | 57 | `p521_eckey_pubkey_parse` | 66-byte public key |
| `modules/hd/main_impl.h` (blob `31370d67`) | 105 | `p521_hd_validate_xpub` | xpub bytes 80..145 |
| `modules/schnorrsig/main_impl.h` (blob `1388b9f9`) | **109** | `secp521r1_schnorrsig_verify` | signature bytes 0..65 (R) |
| `modules/schnorrsig/main_impl.h` | **224** | `secp521r1_adaptor_preverify` | pre-signature bytes 0..65 (R) |
| `tests_exhaustive.c` | 303 | test | x = 0 point |
| `modules/musig/session_impl.h` | 236, 270 | MuSig (out of scope) | nonces |

### The task question

The task asks whether `p521_eckey_pubkey_parse_packed`, as called at schnorrsig L109, rejects signatures with any of
the six reserved bits of `sig132[0]` set. It does:

- `p521/src/eckey_impl.h` L29-31 return 0 when `(pub66[0] & 0x7e) != 0`, before reading the parity bit (L32) or
  copying x (L33-34).
- `secp521r1_schnorrsig_verify` then returns 0 (L109-111).
- Of the 128 possible values of byte 0, only 0x00, 0x01, 0x80 and 0x81 pass.
- Combined with the 0x01 bit being part of x and the < p check, no two accepted encodings decode to the same R. That
  answers the malleability concern in the task.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the census while auditing merged
records. I re-ran the grep on the pinned tree and read each call site myself. No upstream or contributor code was run.
