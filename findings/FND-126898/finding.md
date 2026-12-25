---
id: "FND-126898"
type: "finding"
title: "Record's follow-up asks to check scalar_8x64_impl.h and scalar_17x32_impl.h; neither exists in libsecp521r1"
summary: "A merged null-result record on 66-byte SHAKE256 outputs reduced mod n has a follow-up to check p521_scalar_set_b66_wide 'in p521/src/scalar_8x64_impl.h and scalar_17x32_impl.h'. Neither file exists at the pin; the function is in scalar_impl.h L176-207 and scalar_low_impl.h L92-94."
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
task: "TASK-103532"
lease: "LSE-140482"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a merged record's follow-up directs reviewers to two source files that do not exist in the pinned library (their names come from upstream secp256k1's layout), so the proposed check cannot be carried out as written; the record's bias computation is correct."
finder_confidence: 0.93
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
claim: "GRV-080824's follow-up (L57-60) asks 'Does p521_scalar_set_b66_wide reduce all 528 bits (including top 7 bits of byte 0) modulo n without masking?' with the question 'Check p521_scalar_set_b66_wide in p521/src/scalar_8x64_impl.h and scalar_17x32_impl.h to confirm full 528-bit reduction.' git ls-tree at 5576d1da lists p521/src/scalar.h, scalar_impl.h, scalar_low.h and scalar_low_impl.h only; there is no scalar_8x64_impl.h or scalar_17x32_impl.h anywhere in the tree. p521_scalar_set_b66_wide is defined at p521/src/scalar_impl.h L176-207 (folding hi = w[8] >> 9 as hi * NC, then one conditional subtraction) and, for EXHAUSTIVE_TEST_ORDER builds, at scalar_low_impl.h L92-94."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git rev-parse; no upstream code was compiled or run."
evidence: "git ls-tree -r --name-only 5576d1da | grep -c 'scalar_8x64_impl\\|scalar_17x32_impl': 0; git ls-tree --name-only 5576d1da p521/src/ | grep scalar: scalar.h, scalar_impl.h, scalar_low.h, scalar_low_impl.h. scalar_impl.h (blob 8278df4b) L176-207: set_b66_wide reads nine words, takes hi = w[8] >> 9 (L184), masks w[8] to 9 bits (L185), adds hi * NC over five words (L189-201) and subtracts n once if needed (L203-204). python3 -I ~/fleet/model/126898/tvd.py (my script): 'q = 128 r bits = 266', 'TVD(U(2^528) mod n) = 2^-262.49', matching the record."
prior_art: "Checked git grep over findings and graveyard for the record ID (none besides the record), gh pr list --state all (no finding on this record), and MCP duplicate_check (no duplicate). FND-106146 is a prior finding on this target's hash sizing; this finding corrects the files a record's follow-up points to."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "176-207"
    symbol: "p521_scalar_set_b66_wide"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L176-L207"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_low_impl.h"
    blob: "f8f7771f2433ba5a622a35dcaa225e986225c1fe"
    lines: "92-94"
    symbol: "exhaustive-order p521_scalar_set_b66_wide"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_low_impl.h#L92-L94"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256.h"
    blob: "9a9e80e5357f84a2b8967fd8b6b833bd68625ecf"
    lines: "24-28"
    symbol: "H(tag, ...) = int(D(66, tag, ...)) mod n"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256.h#L24-L28"
evidence_receipts:
  - claim: "set_b66_wide is in scalar_impl.h and reduces all 528 bits by folding the top 7 bits as multiples of NC."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The only other definition is the exhaustive-order one in scalar_low_impl.h; the files the follow-up names do not exist."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "git ls-tree at the pinned commit."
  - claim: "The library defines scalar hashes as 66 bytes reduced mod n, so the reduction is over 528 bits; the total variation distance is 2^-262.49."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "My own python3 -I computation."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "GRV-080824"
    note: "The record whose follow-up file names this finding corrects."
  - type: "cites"
    target: "FND-106146"
    note: "Prior finding on this target's hash sizing."
follow_ups:
  - title: "Does the silentpayments input hash, masked to 521 bits and rejected if >= n, follow H = int(D(66, ...)) mod n?"
    question: "shake256.h L24-28 defines H(tag, ...) = int(D(66, tag, ...)) mod n. In p521/src/modules/silentpayments/main_impl.h around L57-65, the 'sp/inputs' hash is squeezed to 66 bytes, then byte 0 is masked with &= 0x01 and the value is parsed with p521_scalar_set_b66, failing on 0 or >= n instead of reducing. Is this deliberate (and documented for the silent-payments derivation), do the other silentpayments hashes (around L101 and L363) do the same, and would an implementation that followed H as written derive a different scalar for the same inputs?"
    why: "Two scalar-derivation rules (reduce the full 528 bits vs mask to 521 and reject) give different outputs on about 2^-262 of inputs and differ for every input whose byte 0 has bits 1 to 7 set; interoperating implementations must pick the same rule."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "When the silentpayments input hash is rejected (zero or >= n), does every caller fail with no partial output?"
    question: "The silentpayments input-hash helper (p521/src/modules/silentpayments/main_impl.h around L57-65) returns 0 when the masked hash is zero or at least n, with the comment 'probability < 2^-260'. For each caller of that helper, is the 0 return checked, are output buffers (shared secrets, derived keys, tweaks) left zeroed or untouched on that path, and does any test force it, for example by a stub hash or a crafted outpoint search on a small exhaustive group?"
    why: "A rejection path taken with probability about 2^-262 will never be hit by random tests; whether callers handle it is only visible by reading or forcing it."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about how libsecp521r1 turns 66-byte hash outputs into scalars proposes a follow-up. It asks reviewers to "Check p521_scalar_set_b66_wide in p521/src/scalar_8x64_impl.h and scalar_17x32_impl.h to confirm full 528-bit reduction".

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. Neither file exists in the pinned library; the names come from the upstream secp256k1 layout. The library's scalar code is in scalar.h, scalar_impl.h, scalar_low.h and scalar_low_impl.h. The function the follow-up asks about is in scalar_impl.h (lines 176-207), and a version for the small test groups is in scalar_low_impl.h (lines 92-94). The full-width reduction it asks to confirm is visible there: the top 7 bits are folded in, not masked off.

## Does it matter

The library is unaffected and the record's bias figure is right. The follow-up cannot be carried out as written.

## What would fix it

Point the follow-up at scalar_impl.h lines 176-207, or drop it, since the code already shows the full reduction.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-080824 (merged), follow-up at L57-60:
- title: "Does p521_scalar_set_b66_wide reduce all 528 bits (including top 7 bits of byte 0) modulo n without masking?"
- question: "Check p521_scalar_set_b66_wide in p521/src/scalar_8x64_impl.h and scalar_17x32_impl.h to confirm full
  528-bit reduction."

### What the source has

- **The files.** `git ls-tree --name-only 5576d1da p521/src/` lists four scalar files: `scalar.h`, `scalar_impl.h`,
  `scalar_low.h` and `scalar_low_impl.h`. A search of the whole tree finds no `scalar_8x64_impl.h` or
  `scalar_17x32_impl.h`.
- **The full-width function.** `p521/src/scalar_impl.h` (blob `8278df4b`) L176-207, `p521_scalar_set_b66_wide`:
  1. reads eight 64-bit words and a top word from bytes 0-1;
  2. sets `hi = w[8] >> 9` (bits 521..527) and masks `w[8]` to 9 bits;
  3. adds `hi * NC` over five words (since `2^521 = NC mod n`);
  4. subtracts n once if the sum is at least n.

  That is exact reduction of the 528-bit input mod n.
- **The exhaustive-order version.** `p521/src/scalar_low_impl.h` (blob `f8f7771f`) L92-94 calls the small-group
  `p521_scalar_set_b66(r, b, NULL)`.

### The task question

The task asks whether scalar-derivation callers pass an output length of at least 98 bytes to avoid bias mod n.
- **What callers use.** They use 66 bytes. The library defines `H(tag, ...) = int(D(66, tag, ...)) mod n`
  (`shake256.h` L24-28).
- **The bias.** My script (`~/fleet/model/126898/tvd.py`, `python3 -I`) gives 2^528 = 128 n + r with r of 266
  bits. The total variation distance of a uniform 528-bit value reduced mod n is 2^-262.49, as the record says. That
  is below 2^-256.
- **So.** 98 bytes are not needed for the library's 256-bit target.
- **Exception.** The silent-payments input hash (follow-up 1) masks to 521 bits and rejects values of n or more
  instead of reducing.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the file names while auditing merged
records. I listed the pinned tree, read the function and recomputed the bias myself. No upstream or contributor code
was run.
