---
id: "FND-160572"
type: "finding"
title: "musig_partial_sig_serialize zeroes aliased out66 at sig->data+4 and returns 1 with a zero partial signature"
summary: "secp521r1_musig_partial_sig_serialize memsets its 66-byte out66 before loading sig. With out66 = sig->data+4 in one 70-byte allocation, the 4-byte magic survives, the cleared scalar parses as 0 with overflow 0, the call returns 1 and writes 0^66 instead of the caller's value."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-933683"
lease: "LSE-181220"
finding_type: "impl-bug"
claim: >-
  This finding is about libsecp521r1, not SHRINCS. At commit
  5576d1da62415864b2046e0e208ad63f89d95258,
  secp521r1_musig_partial_sig_serialize
  (p521/src/modules/musig/session_impl.h L315-327) checks out66 != NULL at
  L318, runs memset(out66, 0, 66) at L319, checks sig != NULL at L320, loads
  the scalar with p521_musig_partial_sig_load at L322-324 and writes
  p521_scalar_get_b66(out66, &s) at L325 before returning 1 at L326. The
  declaration (p521/include/secp521r1_musig.h L92-96) says only
  "Parse and serialize 66-byte partial signatures (BE66(s_i))" and marks the
  arguments non-NULL; no public header states a non-overlap rule between
  out66 and sig. secp521r1_musig_partial_sig is struct { unsigned char
  data[70]; } (p521/include/secp521r1_musig.h L55-57), laid out by
  p521_musig_partial_sig_save (session_impl.h L214-217) as the 4-byte magic
  0xebfb1a52 at data[0..3] and the 66-byte scalar at data[4..69].
  p521_musig_partial_sig_load (L219-225) checks the magic at L221 and calls
  p521_scalar_set_b66(s, &sig->data[4], &overflow) at L222, rejecting only
  overflow at L223. If the caller passes out66 = sig->data + 4 in one
  70-byte allocation, the L319 clear zeroes data[4..69] but leaves the magic
  at data[0..3] intact. The L222 parse of 66 zero bytes yields scalar 0 with
  overflow 0 (p521/src/scalar_impl.h L209-224), so the L223 check passes,
  L325 writes BE66(0) = 0x00^66 into out66 and L326 returns 1. With a sig
  saved from scalar s = 1 the call returns 1 and outputs 0x00^66 instead of
  BE66(1), while also zeroing the caller's sig scalar. Overlaps that clear
  the magic bytes (for example out66 = sig->data) do fail closed at L221;
  the +4 offset preserves the magic and fails open with a zero partial
  signature. The sibling parse entry point is FND-159806; this record is
  for the distinct secp521r1_musig_partial_sig_serialize entry point.
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: ordinary disjoint calls are
  unaffected, and the overlap requires a caller-selected shared workspace.
  The call reports success (1) with a canonical but unintended partial
  signature of zero after destroying the caller's sig scalar, a fail-open
  wrong-result edge case rather than a broken secrecy or forgery property.
  This matches the accepted low class in FND-160409 (sibling
  musig_pubnonce_parse clear-before-parse returning 1 with a different
  nonce), FND-159806 (sibling musig_partial_sig_parse returning 1 with a
  zero signature), FND-121219 (hd_xpub_parse clears a shifted packed key and
  returns 1 with (0, +sqrt(b))), FND-121213 (hd_xpriv_parse clears a shifted
  scalar suffix and returns 1 with a different xpriv) and FND-106430
  (unchecked packed66 serializers zero-filling).
assumptions:
  - "out66 and sig occupy one caller-chosen allocation with no declared
    type (for example a 70-byte malloc block): sig at offset 0 and out66
    equal to sig->data + 4. The caller's sig is a well-formed object saved
    from a canonical nonzero scalar (model uses s = 1), so it loads before
    the call."
  - "The caller checks only the serialize return value and reads out66 as
    the 66-byte BE66 partial signature; no upstream caller is claimed to
    pass an overlapping out66 in the pinned tests."
  - "Evidence is pinned-source inspection plus an independent Python
    byte-layout and scalar model in evidence/model.py (output in
    evidence/results.txt). No upstream C code or contributor harness was
    compiled or run."
evidence: >-
  Read p521/src/modules/musig/session_impl.h L214-225 and L299-327 (blob
  b934797f42f12104fb9f2debfbb7d13e633dc9bc, recomputed; this module path is
  not listed in PIN-EXT-ext-libsecp521r1, so it is cited by path, blob and
  permalink, not as a pin) and p521/include/secp521r1_musig.h L50-96 (blob
  35dc05cad7bcebc4f5bf9810e8eef77e764471a6, likewise unlisted); pinned
  p521/src/scalar_impl.h L209-224 and L242-250 (blob
  8278df4baf268279963cdadd4825db7f699ccb2d). L319 is
  memset(out66, 0, 66); L221 is the magic memcmp; L222 is
  p521_scalar_set_b66; L325 is p521_scalar_get_b66. evidence/model.py builds
  a 70-byte sig as magic 0xebfb1a52 || BE66(1), checks it loads with scalar
  1, sets out66 to sig->data+4, applies the 66-byte clear, confirms the
  magic survived, confirms the aliased load succeeds with scalar 0 and
  overflow 0, and confirms the returned output is 0x00^66 rather than
  BE66(1). No upstream C was compiled or executed.
finder_confidence: 0.95
prior_art: >-
  Searched MCP for musig_partial_sig_serialize, musig_partial_sig_parse,
  out66, aliased and overlap; read the nearest merged records; ran
  duplicate_check on the draft title (duplicate: false; nearest
  LEAD-auto-GRV-079758-2, FND-160409, FND-121219). FND-160409 (accepted low,
  merged 2026-12-21) covers the sibling pubnonce_parse clear-before-parse;
  FND-159806 (accepted low, merged 2026-12-21) covers the sibling
  partial_sig_parse and its follow-up asks about the magic-clearing overlap
  of partial_sig_serialize, which fails closed; this record covers the
  distinct offset that preserves the magic and returns 1 with scalar 0.
  GRV-082838 examined byte usage of partial signature parse/serialize and
  assumes distinct input and output; GRV-076053 examined pubnonce_parse
  validation. FND-121219 and FND-121213 (accepted low) record clear-before-
  read overlap parses returning 1 with a different value. None covers
  secp521r1_musig_partial_sig_serialize with out66 inside sig. The claimed
  follow-up asks about musig SHAKE256 clears; this finding is in the same
  session_impl.h module and is reported in its own PR.
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "209-224"
    symbol: "p521_scalar_set_b66"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L209-L224"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "242-250"
    symbol: "p521_scalar_get_b66"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L242-L250"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-160409"
    note: "Accepted low finding on the sibling secp521r1_musig_pubnonce_parse clear-before-parse; same module and fail-open class."
  - type: "cites"
    target: "FND-159806"
    note: "Accepted low finding on the sibling secp521r1_musig_partial_sig_parse; its follow-up asks about the magic-clearing serialize overlap, not this preserving offset."
  - type: "cites"
    target: "FND-121219"
    note: "Accepted low finding where a memset-before-read path clears a packed key and returns 1 with (0, +sqrt(b))."
  - type: "cites"
    target: "FND-121213"
    note: "Accepted low finding for a clear-before-read shifted overlap returning 1 with a different parsed value."
  - type: "cites"
    target: "FND-106430"
    note: "Accepted low finding recording that unchecked packed66 serializers zero-fill."
  - type: "cites"
    target: "GRV-082838"
    note: "Prior null result on partial signature parse and serialize using all 66 bytes; assumes distinct input and output."
  - type: "cites"
    target: "FND-125894"
    note: "Prior informational finding on counter-mode nonce test coverage in the same session_impl.h module."
---

## What the text says

`secp521r1_musig_partial_sig_serialize` serializes an opaque 70-byte `secp521r1_musig_partial_sig` into 66 bytes `BE66(s_i)`. The header states only that the arguments are non-NULL and gives no non-overlap rule between `out66` and `sig`.

## The issue

This finding is about libsecp521r1, not SHRINCS. In `p521/src/modules/musig/session_impl.h`, L319 clears the 66-byte `out66` before L322 loads the scalar from `sig`. If `out66` points at `sig->data + 4`, the clear zeroes the stored scalar at `sig->data[4..69]` but leaves the 4-byte magic at `sig->data[0..3]` intact. The load at L221-223 therefore succeeds: 66 zero bytes parse as scalar 0 with overflow 0, L325 writes `BE66(0)` into `out66`, and L326 returns 1. The caller's nonzero partial signature is replaced by a canonical zero partial signature.

## Does it matter

Ordinary disjoint calls are correct. The overlap requires a caller-chosen shared buffer, which the header neither documents nor forbids. The call reports success with a zero partial signature after destroying the caller's stored scalar, the same fail-open class accepted at low severity for `hd_xpub_parse`, `hd_xpriv_parse` and the sibling `musig_pubnonce_parse` / `musig_partial_sig_parse` parsers. Overlaps that clear the magic fail closed; this offset does not. No secret is disclosed.

## What would fix it

Load the scalar from `sig` into the local `p521_scalar` before clearing `out66`, or document a non-overlap requirement between `out66` and `sig`.

## Words I introduce

None.

## Technical details

- **Function** (`p521/src/modules/musig/session_impl.h` L315-327, blob `b934797f42f12104fb9f2debfbb7d13e633dc9bc`, not in the pin manifest): L318 `ARG_CHECK(out66 != NULL)`; L319 `memset(out66, 0, 66)`; L320 `ARG_CHECK(sig != NULL)`; L322-324 `p521_musig_partial_sig_load(ctx, &s, sig)`; L325 `p521_scalar_get_b66(out66, &s)`; L326 `return 1`.
- **Save/load** (`session_impl.h` L214-225; magic at L22): save writes magic `0xeb,0xfb,0x1a,0x52` at data[0..3] and BE66(s) at data[4..69]. Load checks the magic at L221, calls `p521_scalar_set_b66(s, &sig->data[4], &overflow)` at L222 and rejects only overflow at L223.
- **Scalar encoding** (`p521/src/scalar_impl.h` L209-224, blob `8278df4baf268279963cdadd4825db7f699ccb2d`): `p521_scalar_set_b66` reads 66 big-endian bytes, sets `overflow` from the top bits and the comparison with the order, and converts; 66 zero bytes give scalar 0 with overflow 0. `p521_scalar_get_b66` (L242-250) writes 66 big-endian bytes, so scalar 0 becomes `0x00^66`.
- **Declaration and type** (`p521/include/secp521r1_musig.h` L50-96, blob `35dc05cad7bcebc4f5bf9810e8eef77e764471a6`, not in the pin manifest): `secp521r1_musig_partial_sig` is `struct { unsigned char data[70]; }` (L55-57); `secp521r1_musig_partial_sig_serialize` marks only `ctx`, `out66`, `sig` non-NULL and states no aliasing rule.
- **Evidence model** (`evidence/model.py`, output `evidence/results.txt`): builds `sig = magic || BE66(1)`, checks it loads with scalar 1, sets `out66 = sig->data + 4`, applies the 66-byte clear, confirms the magic survived and the aliased load succeeds with scalar 0 and overflow 0, and confirms the output is `0x00^66` rather than `BE66(1)`. No upstream C code was compiled or run.
- **Sibling entry point**: `secp521r1_musig_partial_sig_parse` (`session_impl.h` L299-313) is FND-159806; this record is limited to `secp521r1_musig_partial_sig_serialize`.
- **Prior records**: `findings/FND-160409/finding.md`, `findings/FND-159806/finding.md`, `findings/FND-121219/finding.md`, `findings/FND-121213/finding.md`, `findings/FND-106430/finding.md`, `graveyard/GRV-082838.md`, `findings/FND-125894/finding.md`.
