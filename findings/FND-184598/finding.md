---
id: "FND-184598"
type: "finding"
title: "musig_partial_sign clears an aliased partial_sig over keyagg_cache and hits ARG_CHECK"
summary: "secp521r1_musig_partial_sign memsets the 70-byte partial_sig (session_impl.h:604) before loading keyagg_cache at :634. With partial_sig at cache->data offset 0 the clear zeroes the 4-byte magic; at offset 70 it zeroes pk.y. cache_load hits ARG_CHECK(0): default aborts, a returning callback yields 0."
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
task: "TASK-938827"
lease: "LSE-214001"
finding_type: "impl-bug"
claim: >-
  This finding is about libsecp521r1, not SHRINCS. At commit
  5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_musig_partial_sign
  (p521/src/modules/musig/session_impl.h L582-675) copies and clears the
  caller's secnonce at L599-600, then at L603-604 runs
  if (partial_sig != NULL) memset(partial_sig, 0, sizeof(*partial_sig))
  (70 bytes; secp521r1_musig_partial_sig is unsigned char data[70] at
  p521/include/secp521r1_musig.h L55-57), before it checks the remaining
  pointers at L606-625 and loads the secnonce at L627, keypair, keyagg_cache
  and session at L633-636, saves partial_sig at L664 and returns 1 at L674.
  The declaration (p521/include/secp521r1_musig.h L191-206) marks all six
  arguments non-NULL and states no non-overlap rule between partial_sig and
  keyagg_cache. secp521r1_musig_keyagg_cache is unsigned char data[398]
  (secp521r1_musig.h L19-21) laid out by p521_musig_keyagg_cache_save at
  keyagg_impl.h L20-27 as 4-byte magic 0xf4adbb52 at data[0..3] (keyagg_impl.h
  L18), 132-byte pk at 4..135, 132-byte second_pk at 136..267, 64-byte
  pks_hash at 268..331 and 66-byte tweak at 332..397.
  p521_musig_keyagg_cache_load (keyagg_impl.h L29-56) checks the magic at L33
  through ARG_CHECK(memcmp(ptr, magic, 4) == 0), checks pk.y nonzero at L36
  through ARG_CHECK(0) at L37, and checks the same for second_pk at L45-49.
  If the caller places partial_sig at offset 0 of the same 398-byte allocation
  that holds keyagg_cache, the L604 clear zeroes cache bytes 0..69, including
  the magic; the L634 cache load then fails at L33 through ARG_CHECK(0). If
  partial_sig is at cache offset 70, the clear zeroes cache bytes 70..139,
  including the whole pk.y at 70..135, and the load fails at L36-37 through
  ARG_CHECK(0). ARG_CHECK calls ctx->illegal_callback and returns 0
  (p521/src/p521_impl.h L40-45); the default callback calls abort()
  (src/util.h L109-112), while a returning callback makes cache_load return 0
  and partial_sign clear its scalars and return 0 at L637-640. With disjoint
  buffers the secnonce copy validates, the cache and session load, and the
  function returns 1 at L674.
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: ordinary disjoint calls are
  unaffected, and the overlap requires a caller-selected shared workspace.
  With no documented non-overlap contract, a valid keyagg_cache placed in the
  partial_sig output storage instead invokes the context's illegal-argument
  callback, whose default implementation aborts the process, and returns 0
  only when a custom callback returns. This is a fail-closed robustness edge
  with no secret disclosure or broken signature property, matching the
  accepted low aliasing class in FND-161067 (partial_sig over a non-magic
  session offset) and the low ARG_CHECK findings FND-181754 and FND-182730.
assumptions:
  - "partial_sig and keyagg_cache occupy one caller-chosen 398-byte
    allocation, with partial_sig at offset 0 (magic) or offset 70 (pk.y).
    The secnonce, keypair, session and ctx are separate valid objects."
  - "The secnonce and keypair are valid and match; the context either has the
    default illegal callback (which calls abort) or a custom callback that
    logs and returns; no upstream caller is claimed to pass an overlapping
    partial_sig in the pinned tests."
  - "Evidence is pinned-source inspection plus an independent Python
    byte-layout model in evidence/model.py (output in evidence/results.txt).
    No upstream C code or contributor harness was compiled or run."
evidence: >-
  Read p521/src/modules/musig/session_impl.h L582-675 (blob
  b934797f42f12104fb9f2debfbb7d13e633dc9bc, recomputed; this module path is
  not listed in PIN-EXT-ext-libsecp521r1, so it is cited by path, blob and
  permalink, not as a pin), p521/include/secp521r1_musig.h L19-21 and L55-57
  (blob 35dc05cad7bcebc4f5bf9810e8eef77e764471a6, likewise unlisted), and
  p521/src/modules/musig/keyagg_impl.h L18-56 (blob
  336d3cfa235f72b1da161af375116f7b3acfba6f, unlisted). Pinned
  p521/src/p521_impl.h L40-45 (blob
  96863a2cd061c76388cd4fe181b1edc6cbefa648) defines ARG_CHECK as
  callback_call followed by return 0; pinned src/util.h L104-117 (blob
  3a8797debe09271ebc3a9519e16d6a8fba2d48c3) shows secp256k1_callback_call
  invoking cb->fn and the default illegal callback printing and calling
  abort(). L594 is ARG_CHECK(secnonce != NULL), L599-600 the secnonce copy
  and clear, L603-604 the partial_sig memset (70 bytes), L606-625 the
  remaining NULL checks, L627 the secnonce load, L633-636 the keypair,
  keyagg_cache and session loads plus the pubkey equality check, L637-640 the
  failure cleanup and return 0, L664 the partial_sig save and L674 return 1.
  evidence/model.py places the 70-byte partial_sig at keyagg_cache offsets 0
  and 70, applies the clear, and reports the magic mismatch at offset 0 and
  pk.y all-zero at offset 70; the disjoint control keeps both magic and y
  intact. No upstream C was compiled or executed.
finder_confidence: 0.9
prior_art: >-
  Searched MCP for musig_partial_sign, partial_sig, keyagg_cache, ARG_CHECK,
  aliased and memset; read the nearest merged records; ran duplicate_check on
  the draft title (duplicate: false; nearest FND-184507, FND-181865,
  FND-182730, FND-184478, FND-161067). FND-161067 (accepted) covers
  partial_sig at session offset 136 (noncecoef/challenge), where the session
  loads and the call returns 1 with a different s; it does not cover
  keyagg_cache. FND-182730 covers nonce_gen_counter clearing the cache over
  pubnonce or secnonce. FND-181865 covers nonce_process clearing session over
  keyagg_cache or aggnonce. FND-181754 covers pubkey_get and ec_tweak_add.
  MCP search also returned in-review FND-184478 on the same function's L600
  secnonce scrub hitting keyagg_cache, session or keypair through ARG_CHECK;
  this record is the separate L604 partial_sig clear, a distinct 70-byte
  buffer and write statement.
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
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-161067"
    note: "Accepted finding on partial_sign clearing partial_sig over session offset 136 and returning 1 with a different s; this record covers partial_sig at keyagg_cache offsets 0 and 70, where the cache load hits ARG_CHECK(0)."
  - type: "cites"
    target: "FND-182730"
    note: "Escalated-review low finding on nonce_gen_counter clearing an aliased keyagg_cache over pubnonce or secnonce through the cache magic check; different function and cleared buffer."
  - type: "cites"
    target: "FND-181865"
    note: "In-review low finding on nonce_process clearing an aliased session over keyagg_cache or aggnonce; different function and output pointer."
---

## What the text says

secp521r1_musig_partial_sign copies and clears the caller's secret nonce, then clears the 70-byte partial signature output before it checks the remaining arguments and loads the keypair, key aggregation cache and session. The header marks all arguments non-NULL and states no rule about the partial signature output overlapping an input.

## The issue

This finding is about libsecp521r1, not SHRINCS. At session_impl.h lines 603-604 the function clears partial_sig before the key aggregation cache is read at line 634. If partial_sig shares storage with the cache, the clear zeroes the cache magic at offset 0 or the public key y coordinate at offset 70. The cache load then executes ARG_CHECK(0) at keyagg_impl.h lines 33 or 37.

## Does it matter

With disjoint buffers the call works normally. The overlap is a caller-chosen workspace that the header neither forbids nor mentions; at that address a valid cache invokes the context's illegal-argument callback, which aborts by default and returns 0 only when a custom callback returns.

## What would fix it

Load the key aggregation cache and session before clearing partial_sig, or state and enforce a non-overlap requirement between partial_sig and the cache in the public header.

## Words I introduce

Illegal-argument callback: the context hook that ARG_CHECK calls before returning 0; the default hook aborts.

## Technical details

- **Function** (`p521/src/modules/musig/session_impl.h` L582-675, blob `b934797f42f12104fb9f2debfbb7d13e633dc9bc`, not in the pin manifest): `ARG_CHECK(secnonce != NULL)` L594, `secnonce_copy = *secnonce` L599, `secp256k1_memclear_explicit(secnonce, sizeof(*secnonce))` L600, `if (partial_sig != NULL) memset(partial_sig, 0, sizeof(*partial_sig))` L603-604 (70 bytes), NULL checks L606-625, secnonce load L627, `secp521r1_keypair_load`, `p521_musig_keyagg_cache_load`, `p521_musig_session_load` and the pubkey equality check at L633-636, cleanup and `return 0` L637-640, `p521_musig_partial_sig_save` L664, `return 1` L674.
- **Layouts**: partial_sig is `unsigned char data[70]` (`p521/include/secp521r1_musig.h` L55-57, blob `35dc05cad7bcebc4f5bf9810e8eef77e764471a6`, not in the pin manifest); keyagg_cache is `unsigned char data[398]` (header L19-21). `p521_musig_keyagg_cache_save` (keyagg_impl.h L20-27, blob `336d3cfa235f72b1da161af375116f7b3acfba6f`, not in the pin manifest) lays out magic at 0..3, pk at 4..135, second_pk at 136..267, pks_hash at 268..331 and tweak at 332..397; the magic is `p521_musig_keyagg_cache_magic` at keyagg_impl.h L18.
- **Cache loader** (`keyagg_impl.h` L29-56): `ARG_CHECK(memcmp(ptr, p521_musig_keyagg_cache_magic, 4) == 0)` at L33; the pk decode at L34-37 rejects zero y through `ARG_CHECK(0)` at L37; second_pk decode at L45-49 rejects zero y through `ARG_CHECK(0)` at L49.
- **ARG_CHECK behavior** (`p521/src/p521_impl.h` L40-45, blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`): on the failing condition it calls `secp256k1_callback_call(&ctx->illegal_callback, #cond)` and returns 0. `src/util.h` L104-117 (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`) invokes `cb->fn`; the default illegal callback prints a message and calls `abort()`.
- **Aliased traces**: (a) partial_sig at keyagg_cache offset 0: L604 zeroes cache bytes 0..69 including the magic; L634 cache_load fails at L33, `ARG_CHECK(0)` fires; with a returning callback it returns 0 and partial_sign returns 0 at L640. (b) partial_sig at offset 70: L604 zeroes cache bytes 70..139 including pk.y at 70..135; cache_load fails at L36-37. Disjoint buffers reach L674 and return 1.
- **Evidence model** (`evidence/model.py`, output `evidence/results.txt`): builds a 398-byte cache with the magic and nonzero pk.y, applies the 70-byte clear at offsets 0 and 70, reports the magic mismatch and the all-zero y; the disjoint control keeps magic and y intact. No upstream C code was compiled or executed.
- **Prior records**: `findings/FND-161067/finding.md`, `findings/FND-182730/finding.md`, `findings/FND-181865/finding.md`, `findings/FND-181754/finding.md`, `findings/FND-184507/finding.md`.
