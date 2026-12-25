---
id: "FND-185953"
type: "finding"
title: "musig_partial_sign clears an aliased partial_sig over keypair and hits ARG_CHECK"
summary: "secp521r1_musig_partial_sign memsets the 70-byte partial_sig (session_impl.h:604) before loading keypair at :633. With partial_sig at keypair->data offset 0 the clear zeroes the 66-byte secret scalar and 4 public-key bytes; keypair_load hits ARG_CHECK(0): default aborts, returning callback yields 0."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214-unrestricted"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-933050"
lease: "LSE-215807"
finding_type: "impl-bug"
claim: >-
  This finding is about libsecp521r1, not SHRINCS. At commit
  5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_musig_partial_sign
  (p521/src/modules/musig/session_impl.h L582-674) copies and clears the
  caller's secnonce at L599-600, then at L603-604 runs
  if (partial_sig != NULL) memset(partial_sig, 0, sizeof(*partial_sig))
  (70 bytes; secp521r1_musig_partial_sig is unsigned char data[70] at
  p521/include/secp521r1_musig.h L55-57), before it checks the remaining
  pointers at L606-625 and loads the secnonce at L627, the keypair,
  keyagg_cache and session at L633-636, saves partial_sig at L664 and returns
  1 at L674. The declaration (p521/include/secp521r1_musig.h L191-206) marks
  all six arguments non-NULL and states no non-overlap rule between
  partial_sig and keypair. secp521r1_keypair is unsigned char data[198]
  (p521/include/secp521r1_extrakeys.h L10-15), laid out as the 66-byte secret
  scalar at data[0..65] followed by the 132-byte public key at data[66..197].
  secp521r1_keypair_load (p521/src/modules/extrakeys/main_impl.h L15-37)
  copies the public key from data[66..197] at L19, runs
  secp521r1_pubkey_load at L22, and then parses the secret scalar from
  data[0..65] with p521_scalar_set_b66_seckey at L30, taking ARG_CHECK(0) at
  L34 when that parse reports an invalid or zero secret. If the caller
  places partial_sig at offset 0 of the same 198-byte allocation that holds
  keypair, the L604 clear zeroes keypair bytes 0..69: the whole 66-byte
  secret scalar and the first four bytes of the public key x coordinate.
  The L633 keypair load then fails on every path: for a public key whose
  zeroed leading x bytes are off the curve, secp521r1_pubkey_load reaches
  ARG_CHECK(p521_ge_is_valid_var(ge)) at p521_impl.h L270 and calls the
  illegal callback; if that corrupted public key still passes the curve
  check, p521_scalar_set_b66_seckey on 0x00^66 returns 0 at L230 and
  keypair_load takes ARG_CHECK(0) at main_impl.h L34. ARG_CHECK calls
  ctx->illegal_callback and returns 0 (p521/src/p521_impl.h L40-45); the
  default callback calls abort() (src/util.h L109-112). With a returning
  callback keypair_load returns 0, partial_sign clears its local scalars
  and returns 0 at L637-640; with disjoint buffers the call validates and
  returns 1 at L674.
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: ordinary disjoint calls are
  unaffected, and the overlap requires a caller-selected shared workspace.
  With no documented non-overlap contract, a valid 198-byte keypair supplied
  at the 70-byte partial_sig output address instead invokes the context's
  illegal-argument callback, whose default implementation aborts the process,
  and returns 0 only when a custom callback returns; the clear also destroys
  the caller's secret scalar. This is a fail-closed robustness edge with no
  secret disclosure or broken signature property under disjoint buffers,
  matching the accepted low aliasing class in FND-161067 and the in-review
  FND-184598, which cover the same partial_sig clear over the session and
  keyagg_cache arguments.
assumptions:
  - "One caller-chosen 198-byte allocation with no declared type holds both
    the secp521r1_keypair at offset 0 and the 70-byte secp521r1_musig_partial_sig
    at offset 0 (partial_sig = (secp521r1_musig_partial_sig *)keypair); the
    keypair, secnonce, keyagg_cache and session are otherwise valid and
    matching."
  - "The context either has the default illegal callback (which calls abort)
    or a custom callback that logs and returns."
  - "Evidence is pinned-source inspection plus an independent Python
    byte-layout model in evidence/model.py (output in evidence/results.txt);
    no upstream C code was compiled or executed."
evidence: >-
  Read-only inspection of p521/src/modules/musig/session_impl.h (L582-674,
  blob b934797f42f12104fb9f2debfbb7d13e633dc9bc), p521/include/secp521r1_musig.h
  (L55-57, L191-206, blob 35dc05cad7bcebc4f5bf9810e8eef77e764471a6),
  p521/include/secp521r1_extrakeys.h (L10-15, blob
  8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a), p521/src/modules/extrakeys/main_impl.h
  (L15-37, blob 7816ab856a9da5ae98e15dbf68fcd644b8305c80), p521/src/p521_impl.h
  (L40-45, L262-272, blob 96863a2cd061c76388cd4fe181b1edc6cbefa648),
  p521/src/scalar_impl.h (L226-233, blob 8278df4baf268279963cdadd4825db7f699ccb2d),
  p521/include/secp521r1.h (L10-19, blob af846ba67a23e32a20e0dd7029c91af005a806dd)
  and src/util.h (L104-117, blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3); the
  musig files are not listed in PIN-EXT-ext-libsecp521r1 and are cited by path,
  blob and permalink. evidence/model.py applies the 70-byte clear to a valid
  P-521 generator keypair and confirms the secret scalar becomes 0x00^66, the
  first four public-key bytes become zero, the corrupted point is off-curve,
  and a disjoint keypair is unchanged.
finder_confidence: 0.93
prior_art: >-
  Searched merged findings on upstream/main and MCP search for partial_sign
  partial_sig aliasing. FND-161067 (accepted low) covers partial_sig over the
  session; FND-184598 (in-review, maintainer-decision) covers partial_sig over
  keyagg_cache; FND-184478 (in-review) covers the secnonce scrub over
  keyagg_cache, session or keypair; FND-159806 and FND-161784 cover
  partial_sig_parse. None reports partial_sig over the keypair input, which is
  the clear's remaining argument in the same function. MCP duplicate_check on
  the record title and follow-up titles returned duplicate: false.
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "40-45"
    symbol: "ARG_CHECK"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L40-L45"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "262-272"
    symbol: "secp521r1_pubkey_load"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L262-L272"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_extrakeys.h"
    blob: "8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a"
    lines: "10-15"
    symbol: "secp521r1_keypair layout"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_extrakeys.h#L10-L15"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "15-37"
    symbol: "secp521r1_keypair_load"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L15-L37"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "226-233"
    symbol: "p521_scalar_set_b66_seckey"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L226-L233"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "10-19"
    symbol: "API conventions"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L10-L19"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "104-117"
    symbol: "default illegal callback prints and aborts"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L104-L117"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-161067"
    note: "Accepted low finding on the same partial_sig memset clearing an aliased session; this record covers the keypair argument, whose 70-byte clear zeroes the secret scalar and hits ARG_CHECK in keypair_load."
  - type: "cites"
    target: "FND-184598"
    note: "In-review finding on the same partial_sig memset over keyagg_cache; this record covers partial_sig over the keypair input at the same L604 clear."
  - type: "cites"
    target: "FND-184478"
    note: "In-review finding on the secnonce scrub hitting keyagg_cache, session or keypair; this record covers the separate partial_sig output clear hitting keypair."
follow_ups: []
---

## What the text says

In `libsecp521r1`, `p521/include/secp521r1_musig.h` (lines 191–206) declares `secp521r1_musig_partial_sign` and marks all six arguments non-NULL without any non-overlap rule; `p521/include/secp521r1.h` (lines 10–19) states none either. `secp521r1_musig_partial_sig` is `unsigned char data[70]` (lines 55–57), and `secp521r1_keypair` is `unsigned char data[198]`, the 66-byte secret scalar followed by the 132-byte public key (`p521/include/secp521r1_extrakeys.h` lines 10–15).

## The issue

This finding is about `libsecp521r1`, not SHRINCS. In `p521/src/modules/musig/session_impl.h` (lines 582–674), `secp521r1_musig_partial_sign` scrubs `secnonce` at lines 599–600, then zeroes the 70-byte `partial_sig` at lines 603–604; keypair loads at line 633. If `partial_sig` overlaps the 198-byte `keypair`, the clear zeroes all 66 secret-scalar bytes and four public-key bytes. `secp521r1_keypair_load` (`p521/src/modules/extrakeys/main_impl.h` lines 15–37) reads the corrupted public key at line 19; the curve check fails at `p521_impl.h` line 270 through `ARG_CHECK`, or the zeroed secret is rejected at `main_impl.h` line 34. The default illegal callback aborts; a returning callback makes `partial_sign` return 0 at lines 637–640.

## Does it matter

Disjoint buffers behave as documented. With no non-overlap rule, a valid keypair in the output storage turns a normal call into the illegal-callback path and destroys the caller's secret scalar bytes. It fails closed, like the accepted low aliasing records for the same function's other inputs.

## What would fix it

Load `keypair` before clearing `partial_sig`, or state and enforce a non-overlap requirement in the public header.

## Words I introduce

No new terms; this uses the public API names and the `ARG_CHECK` illegal-callback path described in the pinned headers.

## Technical details

- **Function** (`p521/src/modules/musig/session_impl.h` L582-674, blob `b934797f42f12104fb9f2debfbb7d13e633dc9bc`, not in the pin manifest): `ARG_CHECK(secnonce != NULL)` L594, `secnonce_copy = *secnonce` L599, `secp256k1_memclear_explicit(secnonce, sizeof(*secnonce))` L600, `if (partial_sig != NULL) memset(partial_sig, 0, sizeof(*partial_sig))` L603-604 (70 bytes), NULL checks L606-625, secnonce load L627, `secp521r1_keypair_load`, `p521_musig_keyagg_cache_load`, `p521_musig_session_load` and the pubkey equality check at L633-636, cleanup and `return 0` L637-640, `p521_musig_partial_sig_save` L664, `return 1` L674.
- **Keypair layout** (`p521/include/secp521r1_extrakeys.h` L10-15, blob `8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a`): the comment states "secret scalar (66B) || public key (132B) = 198 bytes"; `data[198]` is the only member.
- **Keypair load** (`p521/src/modules/extrakeys/main_impl.h` L15-37, blob `7816ab856a9da5ae98e15dbf68fcd644b8305c80`): L19 copies the public key from `data[66..197]`; L22 calls `secp521r1_pubkey_load`; L30 calls `p521_scalar_set_b66_seckey(sk, keypair->data)` and L34 executes `ARG_CHECK(0)` when it returns 0. `p521_scalar_set_b66_seckey` (`p521/src/scalar_impl.h` L226-233, blob `8278df4baf268279963cdadd4825db7f699ccb2d`) accepts only `!overflow && !is_zero`, so 0x00^66 is rejected.
- **Public key load** (`p521/src/p521_impl.h` L262-272, blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`): `ARG_CHECK(p521_ge_is_valid_var(ge))` at L270 rejects an off-curve parsed point through the illegal callback.
- **ARG_CHECK behavior** (`p521/src/p521_impl.h` L40-45): calls `secp256k1_callback_call(&ctx->illegal_callback, #cond)` and returns 0. `src/util.h` L104-117 invokes `cb->fn`; the default illegal callback prints a message and calls `abort()`.
- **Declaration** (`p521/include/secp521r1_musig.h` L191-206, blob `35dc05cad7bcebc4f5bf9810e8eef77e764471a6`, not in the pin manifest): creates a partial signature, marks all six arguments non-NULL, and states no aliasing restriction.
- **Aliased trace** (`partial_sig` at `keypair->data` offset 0): the L604 clear covers keypair bytes 0..69, so the 66-byte secret scalar at 0..65 becomes zero and the first four bytes of the x coordinate at 66..69 become zero. The L633 `keypair_load` either rejects the corrupted point at `p521_impl.h` L270 or, if it passes, rejects the zero secret at `main_impl.h` L34 through `ARG_CHECK(0)`. With `partial_sig` at keypair offset 66, the clear zeroes the whole x coordinate and the first four y bytes; `p521_ge_is_valid_var` then rejects it at L270.
- **Evidence model** (`evidence/model.py`, output `evidence/results.txt`): starts from the P-521 generator keypair (`sk = 1` || `G.x` || `G.y`), applies the 70-byte clear at offset 0 and at offset 66, confirms the secret scalar is all zero, the corrupted point is off-curve, the zero secret is rejected, and a disjoint keypair is unchanged. No upstream C code was compiled or executed.
- **Prior records**: `findings/FND-161067/finding.md`, `findings/FND-184598/finding.md`, `findings/FND-184478/finding.md`, `findings/FND-159806/finding.md`, `findings/FND-161784/finding.md`.
