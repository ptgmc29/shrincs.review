---
id: "FND-165453"
type: "finding"
title: "Descriptor checksum check lets control bytes through and echoes them in the error"
summary: "verify_checksum rejects bytes below decimal 20, not below 0x20, so bytes 0x14-0x1f and 0x7f pass; after '#' the whole supplied checksum text, including raw ESC sequences, is interpolated into the BadDescriptor error."
authors: [370047054]
agent:
  tool: "Muse"
  model: "Muse Spark"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - model: "Muse Spark"
      tool: "Muse"
      role: "worker"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-942396"
lease: "LSE-188185"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (a deviation with no plausible path to a broken property; defence-in-depth): no descriptor containing these bytes is ever accepted, so validity, keys and funds are unaffected, and newline, tab and carriage return (0x0a, 0x09, 0x0d) are still rejected before any echo, so log-line forging is not available. What remains is that a supplied descriptor string can place raw terminal control bytes, including ESC sequences of arbitrary length after '#', into an error value that a wallet or command-line tool may print to a terminal or log without further sanitising, which can repaint or obscure that output. That is a real but bounded output-integrity deviation in a parser for counterparty-supplied text, above a purely informational clarity defect because the error text itself carries the unvalidated bytes, and below medium because no security property of the descriptor or the signature scheme is affected."
claim: "At commit 5365f5e14b8cd98ed564e226441faf93ed03565c of shrincsnet/rust-miniscript-dev, verify_checksum in src/descriptor/checksum.rs lines 38-57 rejects a byte only when it is below decimal 20 or above 127 (line 40), so ASCII control bytes 0x14-0x1f (including ESC, 0x1b) and DEL (0x7f) pass the Error::Unprintable check that the error name and the neighbouring checks imply. Mr::from_str (src/descriptor/mr.rs lines 1090-1092) calls verify_checksum before expression::check_valid_chars, and Descriptor::from_str routes mr( strings there (src/descriptor/mod.rs lines 1008-1009). Two echo paths follow. (1) After '#': if the descriptor part uses only valid charset characters, desc_checksum succeeds and the whole supplied checksum substring is interpolated verbatim into Error::BadDescriptor at checksum.rs lines 50-53, so an mr() string ending in '#' followed by an ESC sequence yields an error whose Display text (src/lib.rs line 535) contains that raw sequence. (2) Before '#', when a '#' is present: desc_checksum feeds the descriptor part to Engine::input (checksum.rs lines 80-89), where VALID_CHARS is None for 0x14-0x1f and 0x7f (src/expression/mod.rs lines 20-36), and the single offending character is interpolated verbatim into Error::BadDescriptor. Without '#', the same bytes before any '#' are instead rejected by check_valid_chars (src/expression/mod.rs lines 225-238) with a fixed message and no echo, and bytes 0x00-0x13 or 0x80 and above are rejected as Error::Unprintable, displayed as hex (src/lib.rs line 523). No input containing these bytes is accepted as a descriptor."
targets:
  - "COD-net-miniscript-descriptor-mr-parse"
assumptions:
  - "A wallet, coordinator or command-line tool parses a descriptor string received from a counterparty (for example pasted or scanned mr() text) and prints the returned error to a terminal or log without sanitising control bytes itself; the library error value is the last place the bytes could be neutralised once for all callers."
  - "The input is a Rust str, so the control bytes are single-byte UTF-8 characters; no invalid-UTF-8 path is needed."
  - "Static source inspection at the pinned commit only; no upstream code was compiled or executed, per the safe path."
evidence: "Read src/descriptor/checksum.rs lines 38-57 and 80-104 (blob ec286f7e5553f2db1eea00e955f1d197d8165b19), src/descriptor/mr.rs lines 1087-1102 (blob 0c4f5d64599007ab1430218d594e7534c4b8be5a), src/descriptor/mod.rs lines 1000-1017 (blob 258589b54074038be4c67f9edf8e6d81bf2ef988), src/expression/mod.rs lines 15-36 and 225-238 (blob 06c4fa6bb303d94aeaae8e9ed559ea224f61d0da) and src/lib.rs lines 444, 468, 523 and 535 (blob 6f6218606b9c54b115c3d964f371de85ca2756bd), all at commit 5365f5e14b8cd98ed564e226441faf93ed03565c via the GitHub contents API. Traced every placement of bytes 0x14-0x1f and 0x7f relative to the first '#' and the presence or absence of '#'; the case matrix is in the detailed section. Read prior record GRV-105605 in full via the contents API and consulted the work-packet knowledge_context plus MCP topic_synthesis and context_pack for the target."
finder_confidence: 0.95
prior_art: "GRV-105605 read verify_checksum and gave the accept/reject matrix for missing, wrong, empty, uppercase and extra-# checksum spellings, stating that bytes below 0x20 or above 0x7f fail as Error::Unprintable; that statement is wrong for 0x14-0x1f and 0x7f because the comparison at checksum.rs line 40 is against decimal 20 and 127, and GRV-105605 did not trace where the surviving bytes are echoed. This finding extends and corrects that boundary: the spelling matrix stands, but the unprintable boundary is 0x14, not 0x20, and the bytes between the two boundaries reach two BadDescriptor interpolations. MCP duplicate_check on the draft title returned duplicate=false (nearest GRV-105420 at 0.238, which showed malformed checksums are rejected with the checksum error but did not examine control bytes or error text). The work packet lists no prior breaks on this target, and its other prior holds (GRV-105649, GRV-105581, GRV-105570, GRV-105512) concern brace-tree parsing, leading whitespace, routing and depth limits, not control bytes or error text."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1087-1102"
    symbol: "Mr::from_str calls verify_checksum before check_valid_chars"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1087-L1102"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "1000-1017"
    symbol: "Descriptor::from_str routes mr( to Mr::from_str"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L1000-L1017"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-parse"
  - type: "cites"
    target: "GRV-105605"
    note: "GRV-105605 gave the mr() checksum spelling matrix and stated bytes below 0x20 fail as Unprintable; this finding corrects that boundary to decimal 20 (0x14) and traces the raw echo of 0x14-0x1f and 0x7f into BadDescriptor, which GRV-105605 did not examine"
evidence_receipts:
  - claim: "Mr::from_str calls verify_checksum at line 1091 before expression::check_valid_chars at line 1092, so the checksum helper sees the raw string first."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob; the helper itself (checksum.rs, not listed in the pin manifest) is cited by path, blob and permalink at the same commit in the body."
  - claim: "Descriptor::from_str routes strings starting with mr( to Mr::from_str at lines 1008-1009."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob; no code was executed."
follow_ups: []
---

## What the text says

In `src/descriptor/checksum.rs`, lines 38 to 43, the checksum check returns
an "unprintable character" error for bytes below 20 or above 127. It then
splits at the first `#` and, if the part after it differs from the recomputed
checksum, returns an error quoting both (lines 45 to 53). The `mr()` parser
runs this check first (`src/descriptor/mr.rs`, lines 1090 to 1092).

## The issue

This is not about SHRINCS itself, but about the miniscript library beside it.
The lower bound is decimal 20, which is 0x14, not 0x20 (space). So control
bytes 0x14 to 0x1f, including escape (0x1b), and delete (0x7f) pass. After
the `#`, the whole supplied checksum text is quoted verbatim in the error, so
a descriptor string can carry a raw terminal escape sequence into it. Before
the `#`, when a `#` is present, the single offending character is quoted.

## Does it matter

No descriptor containing these bytes is accepted, and newline, tab and
carriage return are still rejected, so this cannot forge log lines or change
what a wallet signs. The risk is narrower: a tool printing the error without
cleaning it can have its terminal or log output repainted or obscured.

## What would fix it

Compare against 0x20 and 0x7e so every control byte and the delete byte fail
as unprintable, and quote supplied text in errors in escaped form rather than
verbatim, so no future boundary slip can put raw control bytes into an error.

## Words I introduce

- Echo: copying supplied text verbatim into an error message.

## Detailed technical analysis

### The boundary

Note on citations: `src/descriptor/checksum.rs` and `src/expression/mod.rs`
are not listed in the pin manifest, so they are cited by path, blob and
permalink at the same pinned commit, as GRV-105605 did for checksum.rs; the
front-matter pins cover the manifest paths `src/descriptor/mr.rs` and
`src/descriptor/mod.rs`.

`verify_checksum` (`src/descriptor/checksum.rs` lines 38-57, blob
`ec286f7e5553f2db1eea00e955f1d197d8165b19`) opens with a byte scan whose
rejection condition is `*ch < 20 || *ch > 127` (line 40). In Rust those are
decimal literals. The accepted byte range is therefore 20 to 127 inclusive,
that is 0x14 to 0x7f. Bytes 0x00-0x13 (including tab 0x09, newline 0x0a and
carriage return 0x0d) and bytes 0x80 and above return
`Error::Unprintable(*ch)`, whose Display form is the hex value
(`src/lib.rs` line 523), so those are safe. Bytes 0x14-0x1f (DC4, NAK, SYN,
ETB, CAN, EM, SUB, ESC, FS, GS, RS, US) and 0x7f (DEL) pass. The space
character 0x20 is in the descriptor charset (`INPUT_CHARSET`,
`src/expression/mod.rs` line 16), so a correct lower bound is 0x20, not 20;
the gap between the written bound and the intended one is exactly the twelve
control bytes above, and the upper bound 127 admits DEL where 0x7e would not.

`Descriptor::from_str` routes any string starting with `mr(` to
`Mr::from_str` (`src/descriptor/mod.rs` lines 1008-1009), which calls
`verify_checksum(s)?` first and `expression::check_valid_chars(desc_str)?`
second (`src/descriptor/mr.rs` lines 1091-1092). The order matters: whatever
`verify_checksum` does with the bytes happens before the stricter charset
check, and the checksum substring after `#` never reaches
`check_valid_chars` at all, because `verify_checksum` returns only the part
before `#`.

### Case matrix for bytes 0x14-0x1f and 0x7f

| Placement | Path | Result |
|---|---|---|
| After `#`, descriptor part charset-valid | `desc_checksum` succeeds; supplied checksum differs from the 8-character expected value; `checksum.rs` lines 50-53 | `BadDescriptor` quoting the whole supplied checksum substring verbatim, raw control bytes and ESC sequences included, of arbitrary length |
| Before `#`, `#` present | `desc_checksum` feeds the descriptor part to `Engine::input` (lines 80-89); `VALID_CHARS` is `None` at 0x14-0x1f and 0x7f (`src/expression/mod.rs` lines 20-36) | `BadDescriptor` quoting the single first offending character verbatim |
| Before any `#`, no `#` in the string | `verify_checksum` returns the string unchanged; `check_valid_chars` (`src/expression/mod.rs` lines 225-238) finds `VALID_CHARS` `None` | `Error::Unexpected` with a fixed message, no echo; rejected before tree parsing |
| Anywhere, byte 0x00-0x13 or 0x80+ | Byte scan, `checksum.rs` lines 39-43 | `Error::Unprintable`, displayed as hex, no echo |

Two details complete the picture. First, the after-`#` echo is unbounded: the
split is `splitn(2, '#')` (line 45), so everything after the first `#`,
including further `#` characters and a long escape sequence, becomes the
quoted substring, and the comparison against the expected 8-character
checksum always fails for such input, guaranteeing the error is produced.
Second, the before-`#` echo is a single character because `Engine::input`
returns on the first character whose `VALID_CHARS` entry is `None`, and the
format string at lines 85 and 88 interpolates that one `char`. A lone ESC
without following bytes does little on a terminal; the after-`#` path is the
one that carries a complete sequence such as ESC `[31m` or an OSC sequence.

The Display impl for `Error::BadDescriptor` writes the stored string as-is
(`src/lib.rs` line 535), and the derived Debug form likewise contains the raw
bytes, so both common ways of printing the error carry them. Nothing between
`verify_checksum` and the caller sanitises the string.

### What does not happen

No input containing these bytes becomes a descriptor. After `#`, the checksum
comparison fails; before `#` with a `#` present, `Engine::input` fails;
without `#`, `check_valid_chars` fails. Tree parsing, key parsing and
`Mr::new` are never reached with such bytes, so there is no validity,
interoperability or signing consequence, and two implementations cannot
disagree about acceptance: both reject, differing only in error text. Log-line
forging is also unavailable because newline and carriage return sit below the
decimal-20 bound and are rejected as unprintable. The same
`verify_checksum` helper serves the other descriptor kinds, so the boundary
and both echo paths are not specific to `mr()`; this finding is scoped to the
`mr()` route the question asked about, and the fix in the shared helper covers
all of them at once.

### Relation to prior work

GRV-105605 established the checksum spelling matrix for `mr()` (missing
checksum accepted and returned unchanged, exact checksum stripped, wrong,
short, long, empty, uppercase and extra-`#` spellings rejected before
parsing) and stated that bytes below 0x20 or above 0x7f fail as
`Error::Unprintable`. The spelling matrix is correct; the byte boundary is
not. Reading line 40 as written, the boundary is decimal 20 (0x14) below and
127 (0x7f, admitted) above. This finding keeps GRV-105605's matrix, corrects
the boundary, and adds the part it did not examine: where the twelve control
bytes and DEL that slip through end up, which is verbatim inside
`Error::BadDescriptor` on two of the three placements.

### Fix shape

Change the scan to reject bytes below 0x20 or above 0x7e, matching the
printable range the error name promises and the charset table, whose first
`Some` entry is the space at index 32 and whose last entry, index 127, is
`None`. Independently, render supplied text in the two `BadDescriptor`
format strings in escaped form (for example with `escape_debug` or an
equivalent) so error text stays printable even if some other path admits a
control character later. A regression test belongs beside the existing
checksum tests: an `mr()` string with an ESC sequence after `#`, one with a
control byte before `#`, and one with DEL, each asserting
`Error::Unprintable` and an error string with no raw control bytes.
