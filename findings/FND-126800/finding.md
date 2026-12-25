---
id: "FND-126800"
type: "finding"
title: "Record says it matched all 129 bytes of hd/master.input; the vendored transcript is 131 bytes long"
summary: "A merged null-result record on the libp521/v4 SHAKE256 framing says rebuilding hd/master.input from a 64-byte seed 'matches all 129 bytes'. The vendored line in vectors/roasbeef_packed66/hd.txt is 262 hex digits, 131 bytes: 34-byte prefix, 17-byte tag frame, 8-byte length, 72-byte seed frame."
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
task: "TASK-104603"
lease: "LSE-140384"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a wrong byte count in a merged record's differential check of a hash transcript; a reader checking the framing against the stated 129 bytes would be two bytes off, although the record's conclusion (the framing matches) holds."
finder_confidence: 0.96
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-080833 says (L124) 'Reconstructing hd/master.input from seed = 0x00..0x3f via the exact p521_shake256_v4_init + p521_shake256_v4_write_frame byte sequence matches all 129 bytes of hd/master.input bit-for-bit.' The first line of p521/vectors/roasbeef_packed66/hd.txt at the pin, 'hd/master.input <hex>', has 262 hex digits, 131 bytes. The layout written by p521_shake256_v4_init (shake256_impl.h L131-140) with tag 'hd/master' and out_len 130 (hd/main_impl.h L61) followed by the seed frame (L62) is: frames of 'libp521/v4' (8 + 10) and 'SHAKE256' (8 + 8) = 34 bytes, the tag frame 8 + 9 = 17, the 8-byte out_len, and the seed frame 8 + 64 = 72, a total of 131."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git rev-parse; no upstream code was compiled or run."
evidence: "python3 -I ~/fleet/model/126800/master.py (my script; reads hd.txt at the pin and rebuilds the transcript with struct.pack): 'hd/master.input length: 131', 'rebuilt length: 131 equal: True', 'bytes 0..33 prefix (34): 000000000000000a6c6962703532312f763400000000000000085348414b45323536', 'bytes 34..50 F(tag) (17): 000000000000000968642f6d6173746572', 'bytes 51..58 U64_BE(130): 0000000000000082', 'bytes 59..130 F(seed) (72): len prefix 0000000000000040 seed starts 00010203 ends 3c3d3e3f'."
prior_art: "Checked git grep over findings and graveyard for the record ID (none besides the record), gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate). FND-106146 is a prior finding on this target's 66-byte encodings; this finding corrects the length a record gives for the master-key hash transcript."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/vectors/roasbeef_packed66/hd.txt"
    blob: "a11f6ae2cb50981605747073b1fbf6f55261cdb7"
    lines: "1"
    symbol: "hd/master.input transcript"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/vectors/roasbeef_packed66/hd.txt#L1"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "122-140"
    symbol: "p521_shake256_v4_write_frame and p521_shake256_v4_init"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256_impl.h#L122-L140"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "57-63"
    symbol: "master derivation: seed length check, v4_init('hd/master', 130), seed frame"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L57-L63"
evidence_receipts:
  - claim: "The vendored hd/master.input is 131 bytes."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Decoded with my own python3 -I script from the pinned file."
  - claim: "v4_init writes two length-prefixed domain constants, a length-prefixed tag and an 8-byte output length; write_frame prefixes each item with an 8-byte big-endian length."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "Master derivation uses tag 'hd/master' (9 bytes), out_len 130 and then frames the seed, which gives 34 + 17 + 8 + 72 = 131 bytes for a 64-byte seed."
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
    target: "GRV-080833"
    note: "The record whose byte count this finding corrects."
  - type: "cites"
    target: "FND-106146"
    note: "Prior finding on this target's 66-byte encodings."
follow_ups:
  - title: "Does any vector or test cover hd master seeds of 32 and 63 bytes, the other lengths secp521r1_hd_master accepts?"
    question: "secp521r1_hd_master (p521/src/modules/hd/main_impl.h around L57) accepts seedlen from 32 to 64 and frames the seed with its length, so the transcript length changes with seedlen (131 bytes for 64). The vendored hd.txt has only a 64-byte seed (0x00..0x3f). Does any test or vector exercise seedlen 32, 33 and 63, check that 31 and 65 return 0 with xpriv zeroed, and compare the result with an independent framing?"
    why: "The length prefix is the only thing separating seeds of different lengths in the transcript; untested lengths are where an off-by-one in the frame or the bounds check would go unnoticed."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Do the private and public hd/normal derivation paths build byte-identical SHAKE256 transcripts for the same parent?"
    question: "In p521/src/modules/hd/main_impl.h the private-key path frames the parent public key as pk_enc, freshly computed with p521_eckey_pubkey_serialize_packed from the private scalar (L163, L175), while the public-key path frames parent->data + 80, the packed key stored in the xpub (L231). Is the stored xpub key always the exact packed66 encoding that serialize_packed produces (same y-parity bit and x top bit layout), so both paths absorb the same 66 bytes and derive the same child public key, and does any test compare the two paths for one parent and index?"
    why: "Normal derivation must give the same child whether the holder has the private or only the public key; the two paths get the parent key bytes from different places."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the hash-input framing of libsecp521r1's key-derivation code rebuilds the vendored master-key transcript from a 64-byte seed. It says the rebuild "matches all 129 bytes of hd/master.input bit-for-bit".

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The vendored transcript (vectors/roasbeef_packed66/hd.txt, line 1) is 262 hex digits, which is 131 bytes, not 129. The framing code (shake256_impl.h, lines 122-140) and the master derivation (hd/main_impl.h, lines 61-62) write: two length-prefixed domain names (34 bytes), the length-prefixed tag "hd/master" (17 bytes), the 8-byte output length 130, and the length-prefixed 64-byte seed (72 bytes). That totals 131.

## Does it matter

The library is unaffected and the framing does match the transcript. But the stated length is wrong by two bytes, which would mislead anyone checking the layout.

## What would fix it

State the transcript length as 131 bytes, with the split 34 + 17 + 8 + 72.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-080833 (merged), L124: "Reconstructing `hd/master.input` from `seed = 0x00..0x3f` via the exact `p521_shake256_v4_init` +
`p521_shake256_v4_write_frame` byte sequence matches all 129 bytes of `hd/master.input` bit-for-bit."

### What the source has

- `p521/src/shake256_impl.h` (blob `c8355206`):
  - L122-129 `p521_shake256_v4_write_frame` writes an 8-byte big-endian length, then the data.
  - L131-140 `p521_shake256_v4_init` frames `libp521/v4` (10 bytes), `SHAKE256` (8 bytes) and the tag, then writes
    `out_len` as 8 big-endian bytes.
- `p521/src/modules/hd/main_impl.h` (blob `31370d67`):
  - L57 accepts `seedlen` from 32 to 64.
  - L61 is `p521_shake256_v4_init(&st, "hd/master", 9, 130);`.
  - L62 is `p521_shake256_v4_write_frame(&st, seed, seedlen);`.

My script (`~/fleet/model/126800/master.py`, `python3 -I`) reads hd.txt at the pin and rebuilds the transcript:

| bytes | content | length |
|---|---|---|
| 0-33 | `F("libp521/v4")`, `F("SHAKE256")` | 34 |
| 34-50 | `F("hd/master")` | 17 |
| 51-58 | `U64_BE(130)` = `0000000000000082` | 8 |
| 59-130 | `F(seed)`: `0000000000000040` then `00 01 ... 3f` | 72 |
| total | equal to the vendored line | 131 |

### The task question

The task asks whether bytes 51..130 of the master input encode the output length 130 and the 64-byte seed:
- **Bytes 51-58.** These are `00 00 00 00 00 00 00 82`, the big-endian 130.
- **Bytes 59-66.** These are `00 00 00 00 00 00 00 40`, the big-endian 64, the seed's length prefix.
- **Bytes 67-130.** These are the 64 seed bytes `00 .. 3f`.

So the encoding is as the C code writes it, and the transcript ends at index 130. That gives 131 bytes, which matches
the task's own byte range.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the count while auditing merged
records. I decoded the pinned vector and rebuilt it with my own script. No upstream or contributor code was run.
