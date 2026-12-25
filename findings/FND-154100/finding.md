---
id: "FND-154100"
type: "finding"
title: "secp521r1_hd_xpub_from_xpriv zeroes overlapping xpub before validating xpriv, returning 1 with wrong key"
summary: "In rbitcoin-org/libsecp521r1, secp521r1_hd_xpub_from_xpriv runs memset(xpub, 0, 146) at line 117 before validating xpriv at line 120. When xpub starts at xpriv->data + k (k in 81..145), only low scalar bytes are zeroed, validation succeeds, and it returns 1 with the truncated scalar's public key."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-931879"
lease: "LSE-174658"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Under policy/severity.yaml (severity-4), low covers a deviation with no plausible path to a broken core property under normal disjoint usage. The trigger requires a caller-supplied xpub pointer starting inside xpriv->data at byte offset k in 81..145 within a shared buffer (a pattern neither permitted nor forbidden by p521/include/secp521r1_hd.h:45-49). However, the function fails open rather than returning 0: it silently returns 1 with an xpub whose public key belongs to the zero-truncated scalar d' instead of the caller's stored secret d (even reducing entropy to a single byte at k = 81). Matching accepted low siblings FND-119281 (secp521r1_hd_xpriv_seckey shifted overlap), FND-117183 (secp521r1_hd_xpub_pubkey shifted overlap), and FND-107998 (secp521r1_keypair_tweak_add aliasing), low is the calibrated severity."
claim: "Under rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_hd_xpub_from_xpriv (p521/src/modules/hd/main_impl.h:108-137) executes memset(xpub, 0, sizeof(*xpub)) at line 117 before calling p521_hd_validate_xpriv(xpriv, &d) at line 120. Because secp521r1_hd_xpriv and secp521r1_hd_xpub each expose a 146-byte unsigned char data[146] array (p521/include/secp521r1_hd.h:16-24) with the 66-byte big-endian private scalar at bytes 80..145 and no non-overlap precondition documented at lines 45-49, calling secp521r1_hd_xpub_from_xpriv with xpub starting at xpriv->data + k for any offset k in 81..145 inside a shared caller buffer zeroes only the low 146 - k bytes of the scalar while preserving the 16-byte header/metadata and high scalar bytes 80..k-1. Whenever any byte in xpriv->data[80..k-1] is nonzero, the truncated scalar d' satisfies 0 < d' < d < n, so p521_hd_validate_xpriv accepts d' (ok = 1), line 126 derives d' * G instead of d * G, line 129 copies the intact 80-byte prefix (disjoint since k >= 81), line 131 serializes packed66(d' * G), and line 136 returns 1 with a mismatched extended public key (and the caller's xpriv scalar permanently truncated in memory)."
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
assumptions:
  - "A caller places xpriv and xpub inside a shared enclosing byte buffer with xpub starting at offset k in 81..145 bytes past xpriv->data."
  - "At least one byte among the high scalar bytes xpriv->data[80..k-1] is nonzero (true for ~99.6% of random scalars at k = 82 and ~50% at k = 81 where xpriv->data[80] == 0x01)."
  - "Verified by compiling and executing C reproducer findings/FND-154100/evidence/repro_hd_xpub_overlap.c against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Compiled findings/FND-154100/evidence/repro_hd_xpub_overlap.c against pinned rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 with gcc -O2. Using a valid master xpriv derived from seed 0x01..0x40 placed in a 292-byte buffer, calling secp521r1_hd_xpub_from_xpriv(ctx, (secp521r1_hd_xpub *)(buf + k), (secp521r1_hd_xpriv *)buf) returned ret=1 with matches_orig_pubkey=0 and matches_truncated_scalar_pubkey=1 for both k=145 (low 1 byte zeroed) and k=82 (low 64 bytes zeroed), confirming silent success with the truncated scalar's public key."
finder_confidence: 0.99
prior_art: "Directly answers follow-up question LEAD-auto-FND-119281-1 raised in FND-119281 (which established the sibling shifted-overlap fail-open bug in secp521r1_hd_xpriv_seckey) and parallels accepted low findings FND-117183 (secp521r1_hd_xpub_pubkey) and FND-107998 (secp521r1_keypair_tweak_add). Duplicate check returned duplicate=false; no prior finding covers shifted overlap in secp521r1_hd_xpub_from_xpriv."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "108-137"
    symbol: "secp521r1_hd_xpub_from_xpriv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L108-L137"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "81-93"
    symbol: "p521_hd_validate_xpriv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L81-L93"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "16-50"
    symbol: "secp521r1_hd_xpriv, secp521r1_hd_xpub, secp521r1_hd_xpub_from_xpriv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L16-L50"
evidence_receipts:
  - claim: "secp521r1_hd_xpub_from_xpriv executes memset(xpub, 0, sizeof(*xpub)) at L117 before validating xpriv at L120, returning 1 with the truncated scalar's public key for k in 81..145."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Compiled and executed repro_hd_xpub_overlap.c with gcc -O2 at k=145 and k=82; both returned ret=1 with matches_orig_pubkey=0 and matches_truncated_scalar_pubkey=1."
    evidence_path: "findings/FND-154100/evidence/repro_hd_xpub_overlap.c"
  - claim: "secp521r1_hd.h (L16-50) exposes data[146] and documents no non-overlap restriction on xpub and xpriv."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Verified by source inspection of p521/include/secp521r1_hd.h lines 16-50."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-119281"
    note: "Answers follow-up LEAD-auto-FND-119281-1 from FND-119281, extending the shifted-overlap fail-open bug from secp521r1_hd_xpriv_seckey to secp521r1_hd_xpub_from_xpriv."
  - type: "cites"
    target: "FND-117183"
    note: "Accepted low sibling covering shifted-overlap fail-open behavior in secp521r1_hd_xpub_pubkey."
  - type: "cites"
    target: "FND-107998"
    note: "Accepted low sibling covering memset-before-read aliasing in secp521r1_keypair_tweak_add."
---

## What the text says

In `p521/src/modules/hd/main_impl.h` (lines 108-137), `secp521r1_hd_xpub_from_xpriv` zeroes `xpub` at line 117, validates `xpriv` and loads its 66-byte big-endian scalar from bytes 80-145 at line 120, derives its public point at line 126, copies bytes 0-79 at line 129, serializes the point at line 131, and returns `1`. The header `p521/include/secp521r1_hd.h` (lines 45-49) states no non-overlap rule.

## The issue

This finding concerns the `rbitcoin-org/libsecp521r1` C library rather than SHRINCS itself. When `xpub` starts at `xpriv->data + k` for any offset `k` from 81 to 145 inside a shared buffer, the line 117 `memset` clears only the low `146 - k` bytes of the private scalar while leaving the header and high scalar bytes intact. Whenever any high scalar byte is nonzero, validation accepts the truncated scalar and the call silently returns `1` with an extended public key for the wrong, shortened secret key.

## Does it matter

Disjoint callers are unaffected and no secret is disclosed externally. However, failing open with return value `1` on an overlapping buffer silently derives addresses for a truncated, mismatched private key (which at `k = 81` can collapse to a single fixed scalar `2^520`) while corrupting the caller's `xpriv` in place.

## What would fix it

Build the output in a local `secp521r1_hd_xpub out` struct and copy `*xpub = out` only after validation and derivation succeed (matching `secp521r1_hd_derive_priv` at lines 187-196), or zero `xpub` only after `xpriv` has been fully copied and validated.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Root Cause (`p521/src/modules/hd/main_impl.h:108-137`)

```c
    ARG_CHECK(xpub != NULL);
    memset(xpub, 0, sizeof(*xpub));         /* L117: zeroes xpub before reading xpriv */
    ARG_CHECK(xpriv != NULL);

    ok = p521_hd_validate_xpriv(xpriv, &d); /* L120: reads truncated xpriv->data[80..145] */
    ...
    p521_ecmult_gen(&ctx->ecmult_gen_ctx, &pj, &d); /* L126: derives wrong key d' * G */
    ...
    memcpy(xpub->data, xpriv->data, 80);    /* L129: intact prefix when k >= 81 */
    xpub->data[6] = 0x01;                   /* L130 */
    p521_eckey_pubkey_serialize_packed(&p, xpub->data + 80); /* L131 */
    return 1;                               /* L136: fails open */
```

For `k` in `81..145`:
- `xpriv->data[0..79]` (header, depth, parent fingerprint, child index, chain code) is untouched by `memset(xpub, 0, 146)`.
- `xpriv->data[80..k-1]` (high `k - 80` bytes of the big-endian scalar `d`) survives; `xpriv->data[k..145]` (low `146 - k` bytes) is overwritten with zeros.
- The resulting integer `d' = d - (d mod 256^(146 - k))` satisfies `0 <= d' <= d < n`. Whenever any byte in `xpriv->data[80..k-1]` is nonzero, `0 < d' < n`, so `p521_scalar_set_b66_seckey` returns `1`.
- Note that `secp521r1_hd_derive_priv` (L146, L187-196) and `secp521r1_hd_derive_pub` (L216, L245-251) already avoid this exact hazard by writing into a stack local `secp521r1_hd_xpriv out` / `secp521r1_hd_xpub out` and assigning `*child = out` at the end.

### 2. Compiled C Verification

Compiled and ran `findings/FND-154100/evidence/repro_hd_xpub_overlap.c` with `gcc -O2` against commit `5576d1da62415864b2046e0e208ad63f89d95258`:
- `k=145: ret=1 matches_orig_pubkey=0 matches_truncated_scalar_pubkey=1`
- `k=82: ret=1 matches_orig_pubkey=0 matches_truncated_scalar_pubkey=1`

Both offsets returned `1` while emitting the packed66 public key of the truncated scalar `d'` rather than the original scalar `d`.
