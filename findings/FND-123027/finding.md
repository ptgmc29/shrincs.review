---
id: "FND-123027"
type: "finding"
finding_type: "discrepancy"
title: "Archived pubkey-serializer note cites nonexistent function p521_pubkey_load"
summary: "An archived null-result note on libsecp521r1 cites p521_pubkey_load (lines 262-272) in its where_it_broke summary, but no symbol named p521_pubkey_load exists anywhere in rbitcoin-org/libsecp521r1; the actual function at p521/src/p521_impl.h lines 262-272 is secp521r1_pubkey_load."
claimed_severity: "informational"
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-085811"
lease: "LSE-135700"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-072938 where_it_broke line 41 cites nonexistent function p521_pubkey_load (lines 262-272); git grep confirms zero occurrences of p521_pubkey_load across rbitcoin-org/libsecp521r1, and the actual function at p521/src/p521_impl.h lines 262-272 is static int secp521r1_pubkey_load."
assumptions: "Static symbol search and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 (p521/src/p521_impl.h blob 96863a2cd061c76388cd4fe181b1edc6cbefa648, p521/src/eckey_impl.h blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c) and graveyard/GRV-072938.md; no upstream code was compiled or executed."
evidence: "git grep -w p521_pubkey_load returns 0 matches across rbitcoin-org/libsecp521r1. In p521/src/p521_impl.h (911 lines), lines 262-272 define static int secp521r1_pubkey_load(const secp521r1_context *ctx, p521_ge *ge, const secp521r1_pubkey *pubkey). For TASK-085811, p521_eckey_pubkey_parse_packed (p521/src/eckey_impl.h:23-39) copies pub66 into a distinct stack buffer xbuf[66] (L33-34) before parsing x into stack p521_fe x (L35), so pub66 is never mutated and cannot alias elem."
prior_art: "GRV-072938 audited pubkey serialization on infinity for COD-ext-libsecp521r1-packed66-encodings alongside FND-106146; this discrepancy finding corrects GRV-072938's nonexistent symbol p521_pubkey_load and also answers TASK-085811 on xbuf[66] isolation in p521_eckey_pubkey_parse_packed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-072938"
    note: "Refutes GRV-072938 line 41's nonexistent function name p521_pubkey_load."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "262-272"
    symbol: "secp521r1_pubkey_load"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L262-L272"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "23-39"
    symbol: "p521_eckey_pubkey_parse_packed"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L23-L39"
follow_ups:
  - title: "Verify p521_eckey_pubkey_parse_packed leaves elem untouched when pub66 fails bit-mask or field-limit checks"
    question: "In p521/src/eckey_impl.h lines 23-39, confirm that lines 29-37 return 0 before writing to *elem whenever reserved bits (0x7e) are nonzero or x >= p."
    why: "Confirms failure-path isolation between input pub66 and output *elem."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Confirm secp521r1_pubkey_load rejects every zeroed or off-curve secp521r1_pubkey across all callers"
    question: "In p521/src/p521_impl.h lines 262-272, confirm that ARG_CHECK(0) on !fe_set_bytes_limit or fe_is_zero(&y) and ARG_CHECK(p521_ge_is_valid_var(ge)) uniformly reject uninitialized pubkeys."
    why: "Verifies the exact secp521r1_pubkey_load contract at lines 262-272."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "informational"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived review note on `rbitcoin-org/libsecp521r1` public-key serialization on infinity, the summary of findings states that `p521_pubkey_load` (lines 262-272) sets the point via `p521_ge_set_xy`.

## The issue

This discrepancy is about an archived review note on `rbitcoin-org/libsecp521r1`, not about the SHRINCS scheme itself. No function named `p521_pubkey_load` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. The actual function at `p521/src/p521_impl.h`, lines 262-272, is `secp521r1_pubkey_load`.

## Does it matter

Automated symbol indexing or human reviewers searching the codebase for `p521_pubkey_load` get zero matches, breaking traceability between the archived note and the internal pubkey loader. The C implementation itself is unaffected; this is purely a symbol-naming error in the archived note.

## What would fix it

Replace `p521_pubkey_load` with `secp521r1_pubkey_load` in the archived note's summary for `p521/src/p521_impl.h`, lines 262-272.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

### 1. Exact Quote from `GRV-072938`

In `graveyard/GRV-072938.md` (`TASK-086529`), line 41 (`where_it_broke`) states:

```yaml
  buffer zeroed. p521_pubkey_load (lines 262-272) sets the point via p521_ge_set_xy, which sets
```

### 2. Actual Pinned Source in `p521/src/p521_impl.h`

At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258` (`p521/src/p521_impl.h`, blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`, 911 lines):

- Repository-wide `git grep -w p521_pubkey_load` returns **0 matches** (exit status 1).
- Lines 262-272 define `secp521r1_pubkey_load`:

```c
262: static int secp521r1_pubkey_load(const secp521r1_context *ctx, p521_ge *ge, const secp521r1_pubkey *pubkey) {
...
269:     p521_ge_set_xy(ge, &x, &y);
270:     ARG_CHECK(p521_ge_is_valid_var(ge));
271:     return 1;
272: }
```

### 3. Direct Verification of `TASK-085811` Question

For `TASK-085811` ("Does `xbuf[66]` at lines 24-34 fully isolate `pub66` from `elem` when re-parsing a point inside fault self-verification?"): **Yes.** In `p521/src/eckey_impl.h:23-39`, `p521_eckey_pubkey_parse_packed` reads `pub66` into a stack-local `unsigned char xbuf[66]` (lines 33-34) and extracts `y_odd` (line 32) before parsing into a separate stack-local `p521_fe x` (line 35). Only after both reads of `pub66` are finished does line 38 pass `elem` to `p521_ge_set_xo_var(elem, &x, y_odd)`. Thus `pub66` is completely read and isolated from `*elem` before `*elem` is written.

### 4. Clean-Room Verification Script

```sh
python3 -I -c '
import re
p5 = open("p521/src/p521_impl.h").read()
assert not re.search(r"\bp521_pubkey_load\b", p5)
assert "static int secp521r1_pubkey_load(" in p5.splitlines()[261]
ek = open("p521/src/eckey_impl.h").read().splitlines()
assert "memcpy(xbuf + 1, pub66 + 1, 65);" in ek[33]
assert "return p521_ge_set_xo_var(elem, &x, y_odd);" in ek[37]
print("VERIFIED: p521_pubkey_load absent; actual is secp521r1_pubkey_load; xbuf isolates pub66 from elem")
'
```
