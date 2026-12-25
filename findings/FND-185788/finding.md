---
id: "FND-185788"
type: "finding"
title: "musig_nonce_gen clears a keyagg_cache placed at its secnonce or pubnonce output and hits ARG_CHECK"
summary: "secp521r1_musig_nonce_gen memsets the 317-byte secnonce (session_impl.h:341) and 268-byte pubnonce (:343) before loading keyagg_cache at :368. With the 398-byte cache at either output address the clear zeroes its magic; keyagg_cache_load hits ARG_CHECK(0): default aborts, returning one yields 0."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214-unrestricted"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-932560"
lease: "LSE-215612"
finding_type: "impl-bug"
claim: >-
  This finding is about libsecp521r1, not SHRINCS. At commit
  5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_musig_nonce_gen
  (p521/src/modules/musig/session_impl.h L329-441) checks secnonce != NULL at
  L340 and runs memset(secnonce, 0, sizeof(*secnonce)) at L341 (317 bytes),
  then checks pubnonce != NULL at L342 and runs memset(pubnonce, 0,
  sizeof(*pubnonce)) at L343 (268 bytes), before it reads session_secrand32
  (L352), seckey66 (L358 and L381-399), pubkey (L360), msg (L385 and L413) and
  keyagg_cache (L368). secp521r1_musig_secnonce is unsigned char data[317],
  secp521r1_musig_pubnonce is unsigned char data[268] and
  secp521r1_musig_keyagg_cache is unsigned char data[398]
  (p521/include/secp521r1_musig.h L20-22 and L36-42). The declaration
  (p521/include/secp521r1_musig.h L140-150) marks only the listed pointers
  non-NULL and states no non-overlap rule between keyagg_cache and either
  output; p521/include/secp521r1.h L10-19 state no general aliasing rule
  (the only aliasing remark there is L251 for ecdsa_signature_normalize).
  p521_musig_keyagg_cache_save (p521/src/modules/musig/keyagg_impl.h L20-27)
  lays the cache out as 4-byte magic 0xf4adbb52 at data[0..3]
  (keyagg_impl.h L18), 132-byte pk at 4..135, 132-byte second_pk at 136..267,
  64-byte pks_hash at 268..331 and 66-byte tweak at 332..397.
  p521_musig_keyagg_cache_load (keyagg_impl.h L29-56) checks the magic at L33
  through ARG_CHECK(memcmp(ptr, p521_musig_keyagg_cache_magic, 4) == 0). If a
  caller places the 398-byte keyagg_cache at offset 0 of one allocation and
  passes secnonce at the same address (a 317-byte output whose clear covers
  cache bytes 0..316) or pubnonce at the same address (a 268-byte output whose
  clear covers cache bytes 0..267), the respective L341 or L343 clear zeroes
  the cache magic at 0..3, so the L368 cache load fails at L33 through
  ARG_CHECK(0). ARG_CHECK calls ctx->illegal_callback and returns 0
  (p521/src/p521_impl.h L40-45); the default callback calls abort()
  (src/util.h L109-112). With a callback that returns, cache_load returns 0
  and L369-370 clears sk and returns 0; with disjoint valid objects msg NULL,
  msglen 0, keyagg_cache non-NULL, nonce_gen continues to L440 and returns 1.
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: ordinary disjoint calls are
  unaffected, and the overlap requires a caller-selected shared buffer. With
  no documented non-overlap contract, a valid key aggregation cache supplied at
  the secnonce or pubnonce output address instead invokes the context's
  illegal-argument callback, whose default implementation aborts the process,
  and returns 0 only when a custom callback returns. This is a fail-closed
  robustness edge with no secret disclosure or broken signature property,
  matching the accepted low aliasing class in FND-160478 and FND-185174.
assumptions:
  - "One caller-chosen 398-byte allocation holds a valid keyagg_cache and the
    317-byte secnonce or 268-byte pubnonce at offset 0 (same address); the
    seckey66, pubkey and session_secrand32 inputs and the context are separate
    valid objects, with msg NULL and msglen 0 so the preprocessed mode calls the
    cache load."
  - "The context either has the default illegal callback (which calls abort)
    or a custom callback that logs and returns; no upstream caller is claimed
    to pass an overlapping keyagg_cache in the pinned tests."
  - "Evidence is pinned-source inspection plus an independent Python
    byte-layout model in evidence/model.py (output in evidence/results.txt).
    No upstream C code or contributor harness was compiled or run."
evidence: >-
  Read p521/src/modules/musig/session_impl.h L329-441 (blob
  b934797f42f12104fb9f2debfbb7d13e633dc9bc, recomputed; this module path is
  not listed in PIN-EXT-ext-libsecp521r1, so it is cited by path, blob and
  permalink, not as a pin), p521/include/secp521r1_musig.h L20-22, L36-42 and
  L140-150 (blob 35dc05cad7bcebc4f5bf9810e8eef77e764471a6, unlisted),
  p521/include/secp521r1.h L10-19 (blob
  af846ba67a23e32a20e0dd7029c91af005a806dd, unlisted), and
  p521/src/modules/musig/keyagg_impl.h L18-56 (blob
  336d3cfa235f72b1da161af375116f7b3acfba6f, unlisted). Pinned
  p521/src/p521_impl.h L40-45 (blob
  96863a2cd061c76388cd4fe181b1edc6cbefa648) defines ARG_CHECK as a callback
  call followed by return 0; pinned src/util.h L104-117 (blob
  3a8797debe09271ebc3a9519e16d6a8fba2d48c3) shows secp256k1_callback_call and
  the default illegal callback calling abort(). L340-343 are the non-NULL
  checks and the secnonce/pubnonce memsets, L352 the session_secrand32 read,
  L358-360 the seckey/pubkey reads, L367-371 the keyagg_cache load and its
  failure return, L440 the success return. evidence/model.py builds a 398-byte
  cache with the magic and nonzero pk.y, applies the 317-byte and 268-byte
  clears at offset 0, and reports the magic mismatch in both cases while the
  disjoint control keeps the magic and pk.y intact. No upstream C was compiled
  or executed.
finder_confidence: 0.9
prior_art: >-
  Searched MCP for musig_nonce_gen, keyagg_cache, secnonce, pubnonce, ARG_CHECK,
  aliased and memset; read the nearest merged records; ran duplicate_check on
  the draft title (duplicate: false; nearest FND-182730 at 0.667, FND-181865,
  FND-181949, FND-184507). FND-160478 (accepted low) covers nonce_gen clearing
  secnonce/pubnonce before an overlapping seckey66 or msg and returning 1; its
  claim lists keyagg_cache among the later reads but does not analyse a cache
  placed at either output address or the ARG_CHECK(0) path. FND-185174
  (in-review low) covers a pubkey at the same output addresses. FND-182730
  (maintainer-decision low) covers nonce_gen_counter clearing an aliased
  keyagg_cache over pubnonce or secnonce, a different function. FND-182941
  (in-review low) covers nonce_gen clearing an aliased session_secrand32
  inside keyagg_cache.
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "40-45"
    symbol: "ARG_CHECK macro (illegal callback then return 0)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L40-L45"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "104-117"
    symbol: "secp256k1_callback_call and default illegal callback"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L104-L117"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-160478"
    note: "Accepted low finding on nonce_gen clearing secnonce/pubnonce before an overlapping seckey66 or msg and returning 1; this record covers the keyagg_cache input placed at either output address, where the cache load hits ARG_CHECK(0)."
  - type: "cites"
    target: "FND-185174"
    note: "In-review low finding on nonce_gen clearing an aliased pubkey input at the same output addresses; different input pointer and loader."
  - type: "cites"
    target: "FND-182730"
    note: "Maintainer-decision low finding on nonce_gen_counter clearing an aliased keyagg_cache over pubnonce or secnonce; different function."
---

## What the text says

secp521r1_musig_nonce_gen clears its 317-byte secret nonce and 268-byte public nonce outputs before it reads the session randomness, secret key, public key, message and optional key aggregation cache. The header marks the pointer arguments non-NULL and states no rule about the cache overlapping either output.

## The issue

This finding is about libsecp521r1, not SHRINCS. At session_impl.h lines 341 and 343 the function clears both outputs before the key aggregation cache is read at line 368. If the 398-byte cache shares storage with the secnonce at offset 0, the 317-byte clear zeroes cache bytes 0..316 including the 4-byte magic; if it shares storage with the pubnonce at offset 0, the 268-byte clear zeroes cache bytes 0..267 including the magic. The cache load then executes ARG_CHECK(0) at keyagg_impl.h line 33.

## Does it matter

With disjoint buffers the call works normally. The overlap is a caller-chosen workspace that the header neither forbids nor mentions; at that address a valid cache invokes the context's illegal-argument callback, which aborts by default and returns 0 only when a custom callback returns.

## What would fix it

Load the key aggregation cache before clearing the outputs, or state and enforce a non-overlap requirement between keyagg_cache and the output buffers in the public header.

## Words I introduce

Illegal-argument callback: the context hook that ARG_CHECK calls before returning 0; the default hook aborts.

## Technical details

- **Function** (`p521/src/modules/musig/session_impl.h` L329-441, blob `b934797f42f12104fb9f2debfbb7d13e633dc9bc`, not in the pin manifest): `ARG_CHECK(secnonce != NULL)` L340, `memset(secnonce, 0, sizeof(*secnonce))` L341 (317 bytes), `ARG_CHECK(pubnonce != NULL)` L342, `memset(pubnonce, 0, sizeof(*pubnonce))` L343 (268 bytes), NULL and msg checks L344-349, `session_secrand32` zero check L352-357, seckey and pubkey reads L358-360, `p521_musig_keyagg_cache_load` L368 with failure return L369-371, success return L440.
- **Layouts**: `secp521r1_musig_keyagg_cache` is `unsigned char data[398]` (`p521/include/secp521r1_musig.h` L20-22, blob `35dc05cad7bcebc4f5bf9810e8eef77e764471a6`, not in the pin manifest), `secp521r1_musig_secnonce` is `data[317]` (header L36-38), `secp521r1_musig_pubnonce` is `data[268]` (header L40-42). `p521_musig_keyagg_cache_save` (keyagg_impl.h L20-27, blob `336d3cfa235f72b1da161af375116f7b3acfba6f`, not in the pin manifest) writes magic at 0..3, pk at 4..135, second_pk at 136..267, pks_hash at 268..331, tweak at 332..397; the magic is `p521_musig_keyagg_cache_magic` at keyagg_impl.h L18.
- **Cache loader** (`keyagg_impl.h` L29-56): `ARG_CHECK(memcmp(ptr, p521_musig_keyagg_cache_magic, 4) == 0)` at L33; pk y and second_pk y are rejected through `ARG_CHECK(0)` at L37 and L46.
- **ARG_CHECK behavior** (`p521/src/p521_impl.h` L40-45): calls `secp256k1_callback_call(&ctx->illegal_callback, #cond)` and returns 0. `src/util.h` L104-117 invokes `cb->fn`; the default illegal callback prints a message and calls `abort()`.
- **Aliased traces**: (a) keyagg_cache at the secnonce address: L341 zeroes cache bytes 0..316 including magic 0..3; L368 cache_load fails at L33, `ARG_CHECK(0)` fires; with a returning callback it returns 0 and nonce_gen returns 0 at L370. (b) keyagg_cache at the pubnonce address: L343 zeroes cache bytes 0..267 including the magic; the same L33 failure follows. Disjoint buffers with msg NULL and msglen 0 reach L440 and return 1.
- **Evidence model** (`evidence/model.py`, output `evidence/results.txt`): builds a 398-byte cache with the magic and nonzero pk.y, applies the 317-byte and 268-byte clears at offset 0, reports the magic mismatch for both, and the disjoint control keeps magic and pk.y intact. No upstream C code was compiled or executed.
- **Prior records**: `findings/FND-160478/finding.md`, `findings/FND-185174/finding.md`, `findings/FND-182730/finding.md`, `findings/FND-182941/finding.md`.
