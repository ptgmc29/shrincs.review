---
id: "FND-182730"
type: "finding"
title: "musig_nonce_gen_counter clears an aliased keyagg_cache over pubnonce or secnonce and hits ARG_CHECK"
summary: "secp521r1_musig_nonce_gen_counter memsets secnonce (317 B) and pubnonce (268 B) at session_impl.h:454/456 before nonce_gen loads keyagg_cache. With the 398-byte cache at the output address the clear zeroes its magic, keyagg_cache_load hits ARG_CHECK(0): default aborts, returning callback yields 0."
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
task: "TASK-932254"
lease: "LSE-211587"
finding_type: "impl-bug"
claim: >-
  This finding is about libsecp521r1, not SHRINCS. At commit
  5576d1da62415864b2046e0e208ad63f89d95258,
  secp521r1_musig_nonce_gen_counter
  (p521/src/modules/musig/session_impl.h L443-484) checks secnonce != NULL at
  L453 and runs memset(secnonce, 0, sizeof(*secnonce)) at L454 (317 bytes),
  checks pubnonce != NULL at L455 and runs memset(pubnonce, 0,
  sizeof(*pubnonce)) at L456 (268 bytes), checks keypair, msg and the
  msg/keyagg_cache combination at L457-459, loads the key pair at L461 and
  calls secp521r1_musig_nonce_gen(ctx, secnonce, pubnonce, rand32, sk_bytes,
  &pub, msg, msglen, keyagg_cache) at L477. The declaration
  (p521/include/secp521r1_musig.h L152-166) marks arguments 1, 2, 3 and 5
  non-NULL and states no non-overlap rule between the outputs and
  keyagg_cache. secp521r1_musig_keyagg_cache is unsigned char data[398]
  (p521/include/secp521r1_musig.h L20-22) with the 4-byte magic 0xf4adbb52 at
  data[0..3] (p521/src/modules/musig/keyagg_impl.h L18, L20-27), checked by
  p521_musig_keyagg_cache_load at keyagg_impl.h L33 through
  ARG_CHECK(memcmp(ptr, magic, 4) == 0). Inside secp521r1_musig_nonce_gen
  (session_impl.h L329-441) the cache is loaded at L367-371, after its own
  memsets at L341 and L343. If the caller places the keyagg_cache object at
  the address of the 268-byte pubnonce or the 317-byte secnonce, the L456 or
  L454 clear (and the matching clears in nonce_gen) zero the cache magic at
  data[0..3]; the L368 load then fails at keyagg_impl.h L33 through
  ARG_CHECK(0), so a returning callback makes nonce_gen return 0 at L370 and
  nonce_gen_counter return 0 at L483. ARG_CHECK calls ctx->illegal_callback
  and returns 0 (p521/src/p521_impl.h L40-45); the default callback calls
  abort() (src/util.h L109-112). With disjoint buffers nonce_gen runs
  normally and nonce_gen_counter returns its result at L483.
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: ordinary disjoint calls are
  unaffected, and the overlap requires a caller-selected shared workspace.
  With no documented non-overlap contract, a valid keyagg cache supplied at
  the pubnonce or secnonce address instead invokes the context's
  illegal-argument callback, whose default implementation aborts the process,
  and returns 0 only when a custom callback returns. This is a fail-closed
  robustness edge with no secret disclosure or broken signature property,
  matching the accepted low aliasing class in FND-160951 and the in-review
  FND-180317, which cover the extra_input32 and msg inputs of the same
  function.
assumptions:
  - "The cache and one output occupy one caller-chosen allocation: the
    398-byte keyagg_cache at offset 0 and pubnonce at the same address (268
    bytes) or secnonce at the same address (317 bytes); the cache is a valid
    object from the key aggregation APIs and the keypair is a separate valid
    object."
  - "rand32 from the counter hash is nonzero (the all-zero return at L356 has
    negligible probability) so execution reaches the L368 cache load; the
    context either has the default illegal callback (which calls abort) or a
    custom callback that logs and returns."
  - "Evidence is pinned-source inspection plus an independent Python
    byte-layout model in evidence/model.py (output in evidence/results.txt).
    No upstream C code or contributor harness was compiled or run."
evidence: >-
  Read p521/src/modules/musig/session_impl.h L329-373 and L443-484 (blob
  b934797f42f12104fb9f2debfbb7d13e633dc9bc, recomputed; this module path is
  not listed in PIN-EXT-ext-libsecp521r1, so it is cited by path, blob and
  permalink, not as a pin), p521/src/modules/musig/keyagg_impl.h L18-56 (blob
  336d3cfa235f72b1da161af375116f7b3acfba6f, likewise unlisted) and
  p521/include/secp521r1_musig.h L20-22, L36-46 and L152-166 (blob
  35dc05cad7bcebc4f5bf9810e8eef77e764471a6, likewise unlisted). Pinned
  p521/src/p521_impl.h L40-45 (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648)
  defines ARG_CHECK as callback_call followed by return 0; pinned src/util.h
  L104-117 (blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3) shows
  secp256k1_callback_call invoking cb->fn and the default illegal callback
  printing and calling abort(). session_impl.h L454 is the 317-byte secnonce
  clear, L456 the 268-byte pubnonce clear, L368 the cache load, L370 the
  return 0; keyagg_impl.h L33 is the cache magic memcmp. evidence/model.py
  builds a 398-byte cache with magic 0xf4adbb52, applies the 268-byte and
  317-byte clears at offset 0, reports the magic destroyed in both cases and
  the keyagg_cache_load magic ARG_CHECK condition true. No upstream C was
  compiled or executed.
finder_confidence: 0.89
prior_art: >-
  Searched MCP for musig_nonce_gen_counter, keyagg_cache, pubnonce, secnonce,
  ARG_CHECK, illegal callback and aliased; read the nearest merged records;
  ran duplicate_check on the draft title (duplicate: false; nearest
  FND-160951, FND-180317). FND-160951 (accepted low) covers extra_input32
  inside secnonce, which is zeroed before hashing and returns 1 with changed
  nonces; FND-180317 (escalated review) covers msg inside secnonce, zeroed
  before nonce_gen and returning 1. Neither examines keyagg_cache: their
  claim text does not list the cache among the read inputs, and both
  demonstrated overlaps end in a returned 1. This record covers the 398-byte
  cache placed at pubnonce or secnonce: the clear destroys the cache magic
  and the call takes the ARG_CHECK(0) path at keyagg_impl.h L33 (abort by
  default, return 0 with a returning callback). FND-181865 (in review) covers
  nonce_process clearing session over keyagg_cache or aggnonce; FND-160682
  covers nonce_process msg overlap; both are different entry points.
  FND-179926 covers the nonce serializers and FND-181754 the keyagg
  accessors. GRV-082867 is the parent aggregate record on 66/132-byte
  aliasing and does not list nonce_gen_counter inputs.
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
    symbol: "secp256k1_callback_call and secp256k1_default_illegal_callback_fn"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L104-L117"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-160951"
    note: "Accepted low finding on the same function with extra_input32 aliased inside secnonce (returns 1 with changed nonces); this record covers the keyagg_cache placed at pubnonce or secnonce, which hits ARG_CHECK(0)."
  - type: "cites"
    target: "FND-180317"
    note: "In-review sibling finding on the same function with msg aliased inside secnonce (returns 1); does not cover keyagg_cache."
  - type: "cites"
    target: "FND-181865"
    note: "In-review finding on nonce_process clearing session over keyagg_cache or aggnonce; a different entry point."
  - type: "cites"
    target: "FND-179926"
    note: "In-review sibling finding on the same clear-before-load pattern in the musig nonce serializers; distinct entry point and object layout."
  - type: "cites"
    target: "GRV-082867"
    note: "Parent aggregate record on 66/132-byte buffer aliasing; does not list nonce_gen_counter inputs."
---

## What the text says

secp521r1_musig_nonce_gen_counter derives a session secret from a counter, a key pair and optional extra input, then invokes the nonce generator with a keyagg cache. The header marks the outputs non-NULL and states no rule about the outputs overlapping the cache.

## The issue

This finding is about libsecp521r1, not SHRINCS. The function clears the 317-byte secret nonce and the 268-byte public nonce before it calls the nonce generator, which loads the 398-byte keyagg cache. The loader compares a four-byte magic at the start of the cache and fails through ARG_CHECK when it differs. If the cache is placed at the address of either output, the clear zeroes its magic, so the cache load invokes the context's illegal-argument callback and returns 0; the default callback aborts the process.

## Does it matter

Ordinary disjoint calls generate nonces. The overlap uses one caller-chosen allocation that the header neither forbids nor mentions. A valid cache supplied at the output address instead reaches the illegal-argument callback, aborting by default, and returns 0 only when a custom callback returns.

## What would fix it

Load the cache before clearing the outputs, or state and enforce a non-overlap requirement between the outputs and the cache in the public header.

## Words I introduce

Illegal-argument callback: the context hook that ARG_CHECK calls before returning 0; the default hook aborts.

## Technical details

- **Function** (`p521/src/modules/musig/session_impl.h` L443-484, blob `b934797f42f12104fb9f2debfbb7d13e633dc9bc`, not in the pin manifest): `ARG_CHECK(secnonce != NULL)` L453, `memset(secnonce, 0, sizeof(*secnonce))` L454 (317 bytes), `ARG_CHECK(pubnonce != NULL)` L455, `memset(pubnonce, 0, sizeof(*pubnonce))` L456 (268 bytes), `ARG_CHECK` on keypair and msg at L457-459, `secp521r1_keypair_load` at L461, the call to `secp521r1_musig_nonce_gen` at L477, `return ret` at L483.
- **Nonce generator** (`session_impl.h` L329-441): clears `secnonce` at L341 and `pubnonce` at L343, then at L367-371 `if (keyagg_cache != NULL)` calls `p521_musig_keyagg_cache_load(ctx, &cache_i, keyagg_cache)` and returns 0 at L370 on failure.
- **Object layouts**: `secp521r1_musig_keyagg_cache` is `unsigned char data[398]` (`p521/include/secp521r1_musig.h` L20-22) with the 4-byte magic `0xf4adbb52` at data[0..3] (`p521/src/modules/musig/keyagg_impl.h` L18, L20-27, blob `336d3cfa235f72b1da161af375116f7b3acfba6f`, not in the pin manifest) checked at L33; `secp521r1_musig_pubnonce` is `data[268]` and `secp521r1_musig_secnonce` is `data[317]` (`p521/include/secp521r1_musig.h` L36-46, blob `35dc05cad7bcebc4f5bf9810e8eef77e764471a6`).
- **ARG_CHECK behavior** (`p521/src/p521_impl.h` L40-45, blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`): on the failing condition it calls `secp256k1_callback_call(&ctx->illegal_callback, #cond)` and then executes `return 0`. `src/util.h` L104-117 (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`) invokes `cb->fn`; the default illegal callback prints a message and calls `abort()`.
- **Aliased traces**: (a) keyagg_cache at the pubnonce address: the L456 clear zeroes cache data[0..267] including the magic; nonce_gen clears pubnonce again at L343, then the L368 load hits keyagg_impl.h L33 `ARG_CHECK(0)`; with a returning callback nonce_gen returns 0 at L370 and nonce_gen_counter returns 0 at L483. (b) keyagg_cache at the secnonce address: the L454 clear zeroes data[0..316] including the magic; same ARG_CHECK(0) path. Disjoint buffers return the nonce_gen result at L483.
- **Evidence model** (`evidence/model.py`, output `evidence/results.txt`): builds a 398-byte cache with magic `0xf4adbb52`, applies the 268-byte and 317-byte clears at offset 0, reports the magic destroyed in both cases and the `keyagg_cache_load` magic ARG_CHECK condition true. No upstream C code was compiled or executed.
- **Prior records**: `findings/FND-160951/finding.md`, `findings/FND-180317/finding.md`, `findings/FND-181865/finding.md`, `findings/FND-179926/finding.md`, `graveyard/GRV-082867.md`.
