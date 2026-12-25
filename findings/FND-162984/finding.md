---
id: "FND-162984"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "schnorr448 JS nonceGen and counterNonceGen ignore unknown option keys and non-plain opts"
summary: "In BP-WG/schnorr448 (96710ea2), js/src/musig2.js nonceGen accepts any non-null object as opts and neither nonceGen nor counterNonceGen rejects unknown option keys, silently dropping seckey, aggPubkey, digest, or extraIn."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-helium-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21T15:39:41Z"
updated: "2026-12-21T15:39:41Z"
license: "MIT"
baseline: "R4"
task: "TASK-940843"
lease: "LSE-184790"
targets:
  - "IMP-ext-schnorr448"
claim: "In BP-WG/schnorr448 at commit 96710ea251eceb396934b4457f611421f7b0b9f8 (PIN-EXT-ext-schnorr448), neither nonceGen (js/src/musig2.js, blob 3f8481bd8d5e4a0c24711f4410207971b51f225f, lines 737-809) nor counterNonceGen (lines 815-910) inspects or rejects unknown keys in options objects, and nonceGen checks only `opts === null || typeof opts !== 'object'` (lines 742-744). Consequently, at runtime (for plain JS callers, casts, or non-fresh object references/spreads bypassing TypeScript's weak-type literal checks): (1) misspelled keys such as `secretKey`, `secKey`, `aggKey`, `agg_pk`, `msg`, or `extra` are silently ignored and leave the corresponding optional nonce-generation inputs (`seckey`, `aggPubkey`, `digest`, `extraIn`) as `null`, forwarding NULL pointers and `extraLen = 0` to schnorr448_musig2_nonce_gen (src/c_api.zig lines 533-588) and schnorr448_musig2_counter_nonce_gen (lines 594-642); (2) in nonceGen, passing a non-plain object such as a SecretKey, PublicKey, Uint8Array, or Array directly as the 3rd argument satisfies `typeof opts === 'object'` and silently clears all four optional inputs including `seckey`, causing src/musig2.zig nonceGenInto (lines 853-865) to omit the `musig_aux`-masked secret-key XOR (rand_len_byte 32 instead of 56); (3) nullish-coalescing alias chains (`opts.seckey ?? opts.sk ?? null`, `opts.aggPubkey ?? opts.agg_pubkey ?? opts.aggpk ?? null`, `opts.extraIn ?? opts.extra_in ?? null`) accept conflicting aliases silently and override an explicit `null` when an alias key is also present; and (4) js/src/index.d.ts (blob 5fa1c807d5813c6f73d1797ca4d6a13ab9961a03, lines 463-468) declares only `seckey`, `aggPubkey`, `digest`, and `extraIn` in `NonceGenOptions`, omitting the undocumented runtime aliases `sk`, `agg_pubkey`, `aggpk`, and `extra_in`."
severity_argument: "Matches the low row of policy/severity.yaml (severity-4): a defence-in-depth invariant defect with no direct path to breaking unforgeability when sessionRand is genuinely fresh (for nonceGen) or counters are strictly monotonic (for counterNonceGen). Dropping seckey removes the BIP-0327 hedging XOR against weak or reused sessionRand, and dropping aggPubkey, digest, or extraIn removes transcript domain-binding safeguards silently without raising TypeError. Severity is anchored on sub-claims (1) and (2); the undocumented aliases (4) alone would be informational and nullish-coalescing precedence (3) is minor."
assumptions:
  - "Inspected BP-WG/schnorr448 statically at pinned commit 96710ea251eceb396934b4457f611421f7b0b9f8; no upstream JavaScript or Zig code was compiled or executed."
  - "PIN-EXT-ext-schnorr448's manifest lists core Zig, header, and README files and omits js/src/*; pins reference README.md (JS wrapper table), include/schnorr448.h, src/c_api.zig, and src/musig2.zig, while js/src/musig2.js, js/src/_wasm.js, and js/src/index.d.ts blob SHA-1s are cited directly."
  - "TypeScript callers passing fresh object literals or direct SecretKey/PublicKey/Uint8Array/Array values to nonceGen are caught at compile time by NonceGenOptions (weak type with all-optional properties); the runtime defect affects plain JS callers, casts, or non-fresh object references and spreads."
evidence: "Static inspection of js/src/musig2.js (blob 3f8481bd8d5e4a0c24711f4410207971b51f225f): nonceGen (L737-809) checks only `opts === null || typeof opts !== 'object'` (L742-744) and extracts `opts.seckey ?? opts.sk ?? null`, `opts.aggPubkey ?? opts.agg_pubkey ?? opts.aggpk ?? null`, `opts.digest ?? null`, and `opts.extraIn ?? opts.extra_in ?? null` (L746-749) with no `Object.keys` allowlist check; counterNonceGen (L815-910) extracts `opts.aggPubkey ?? opts.agg_pubkey ?? opts.aggpk ?? null`, `opts.digest ?? null`, and `opts.extraIn ?? opts.extra_in ?? null` (L843-853) with no allowlist check. arena.allocNullableBytes (js/src/_wasm.js L742-747) returns NULL_PTR for null or undefined. Static inspection of src/c_api.zig (L533-588, L594-642) and src/musig2.zig (L853-890) confirms omitted inputs succeed with SCHNORR448_OK and that `sk == null` omits the `musig_aux`-masked secret-key XOR (`rand_len_byte = 32` instead of `56`)."
evidence_receipts:
  - claim: "README.md lines 402-414 list js/ as a single-package binding delegating cryptographic operations to the compiled Zig C ABI with ESM and .d.ts types."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of README.md at 96710ea251ec; js/src/musig2.js, js/src/_wasm.js, and js/src/index.d.ts are unlisted in the pin manifest and verified directly at the same commit."
  - claim: "include/schnorr448.h declares sk, aggpk, digest, and extra_in (when extra_in_len == 0) as nullable defense-in-depth inputs."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of include/schnorr448.h at 96710ea251ec."
  - claim: "src/c_api.zig schnorr448_musig2_nonce_gen and schnorr448_musig2_counter_nonce_gen accept C NULL optional inputs and return SCHNORR448_OK."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/c_api.zig at 96710ea251ec."
  - claim: "src/musig2.zig nonceGenInto accepts Zig optional null for sk, aggpk, digest, and extra_in, and null sk drops the musig_aux-masked secret-key XOR (rand_len_byte 32 instead of 56)."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/musig2.zig at 96710ea251ec; no upstream code was executed."
finder_confidence: 0.94
prior_art: "Checked repository findings and graveyard records for js/src/musig2.js, nonceGen, counterNonceGen, and unknown keys, open PRs, and MCP duplicate_check (duplicate: false, similarity 0.333 to LEAD-auto-FND-154946-1 and 0.278 to FND-154946). FND-154946 covers counterNonceGen coercing any non-PublicKey 4th positional argument to opts, dropping positional digest/extraIn, and omitting an options overload in index.d.ts; it does not cover unknown-key acceptance in either function, nonceGen accepting non-plain objects (including SecretKey) and silently dropping seckey, nullish-coalescing alias fallthrough/conflict, or undocumented NonceGenOptions aliases. GRV-103876 covers Python, Swift, and Kotlin counterNonceGen parameter forwarding. FND-087717 covers mismatched (sk, pk) in the Zig C API; FND-073399 covers collapsed C key-error statuses."
pins:
  - pin: "PIN-EXT-ext-schnorr448"
    path: "README.md"
    blob: "f2dbc42172cb42bdf9b40dd12523da6d4e4929a1"
    lines: "402-414"
    symbol: "Swift, Kotlin, Python & JavaScript Wrappers"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/README.md#L402-L414"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "include/schnorr448.h"
    blob: "56882da8c8b8f608b5ac078170f5919a707eefa6"
    lines: "429-493"
    symbol: "schnorr448_musig2_nonce_gen, schnorr448_musig2_counter_nonce_gen"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h#L429-L493"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "533-642"
    symbol: "schnorr448_musig2_nonce_gen, schnorr448_musig2_counter_nonce_gen"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L533-L642"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "825-941"
    symbol: "raw.nonceGenInto, raw.counterNonceGenInto"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L825-L941"
links:
  - type: "about"
    target: "IMP-ext-schnorr448"
  - type: "cites"
    target: "FND-154946"
    note: "Parent finding on counterNonceGen treating non-PublicKey 4th positional args as opts and dropping positional digest/extraIn; this finding addresses unknown-key acceptance in both functions, nonceGen non-plain opts dropping seckey, alias precedence, and undocumented NonceGenOptions aliases."
  - type: "cites"
    target: "GRV-103876"
    note: "Sibling null result verifying Python, Swift, and Kotlin counterNonceGen forward optional binding arguments."
  - type: "cites"
    target: "FND-087717"
    note: "Prior C API nonce_gen/counter_nonce_gen (sk, pk) mismatch; distinct layer and mechanism."
  - type: "cites"
    target: "GRV-047854"
    note: "Prior verification of nonceGenInto optional-input encoding and 32-vs-56 byte sk length prefix; this finding builds on that encoding to show silent omission in the JS wrapper."
follow_ups:
  - title: "Does schnorr448 Python nonce_gen reject non-NonceGenOptions objects passed as opts?"
    question: "Audit python/src/schnorr448/musig2.py nonce_gen (around lines 716-735) when callers pass a SecretKey, dict, or object lacking NonceGenOptions type, and check whether Python, Swift, and Kotlin wrappers validate extra_in length against UINT32_MAX."
    why: "Checks whether the same runtime opts-type acceptance or silent optional-input omission exists in the non-JS nonce_gen wrappers."
    targets: ["IMP-ext-schnorr448"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does JS KeyAggContext.fromBytes match Zig validateKeyAggContext checks?"
    question: "Compare js/src/musig2.js KeyAggContext.fromBytes (lines 370-387) against src/musig2.zig validateKeyAggContext (line 260) on all 200 bytes including tweak_acc, second_key, and non-canonical encodings."
    why: "Ensures client-side deserialization validation in the JS wrapper does not accept contexts the Zig core rejects or vice versa."
    targets: ["IMP-ext-schnorr448"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

The C header `include/schnorr448.h` (lines 429-493) marks `sk`, `aggpk`, `digest`, and `extra_in` (when `extra_in_len == 0`) as optional defense-in-depth inputs. In `src/musig2.zig` (lines 853-865), providing `sk` XORs it into the masked nonce seed (length byte `56`); omitting it skips the XOR (length byte `32`). `NonceGenOptions` in `js/src/index.d.ts` (lines 463-468) declares only `seckey`, `aggPubkey`, `digest`, and `extraIn`.

## The issue

In `js/src/musig2.js`, neither `nonceGen` (lines 737-809) nor `counterNonceGen` (lines 815-910) rejects unknown keys in options objects. Both extract hardcoded names via `??` and default missing fields to `null`, so typos like `secretKey`, `aggKey`, `msg`, or `extra` silently forward NULL pointers and `extra_in_len = 0` to the C ABI. In `nonceGen`, lines 742-744 check only `opts === null || typeof opts !== 'object'`, so a `SecretKey`, `PublicKey`, `Uint8Array`, or `Array` silently clears all four inputs including `seckey` (TypeScript weak-type checks catch fresh object literals and direct wrong types, not plain JS, casts, or non-fresh objects). Alias chains accept conflicting aliases, override explicit `null`, and recognize four aliases (`sk`, `agg_pubkey`, `aggpk`, `extra_in`) omitted from `NonceGenOptions`.

## Does it matter

With fresh `sessionRand` or strictly monotonic counters, omission does not directly break unforgeability. It silently removes defense-in-depth safeguards: `seckey` hedging against weak randomness, and `aggPubkey`, `digest`, and `extraIn` transcript binding across sessions and messages.

## What would fix it

Reject non-plain objects, reject unknown keys and conflicting aliases with `TypeError`, respect explicit `null`, and align `NonceGenOptions` with the accepted aliases.

## Words I introduce

None.

---

## Detailed write-up

### Affected files at commit `96710ea251eceb396934b4457f611421f7b0b9f8`

`PIN-EXT-ext-schnorr448` enumerates core Zig, C header, and top-level `README.md` paths only; the JavaScript wrapper files inspected read-only at the same commit are:
- [`js/src/musig2.js` (lines 737-809, 815-910)](https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/js/src/musig2.js#L737-L809), blob `3f8481bd8d5e4a0c24711f4410207971b51f225f`
- [`js/src/index.d.ts` (lines 463-494)](https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/js/src/index.d.ts#L463-L494), blob `5fa1c807d5813c6f73d1797ca4d6a13ab9961a03`
- [`js/src/_wasm.js` (lines 742-747)](https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/js/src/_wasm.js#L742-L747), blob `d87ef8baa1339d28f9d9593e392caeea8da3f286`

### Observed code paths (static inspection)

1. **`nonceGen` (`js/src/musig2.js:737-809`):**
   - L742-744: rejects only `opts === null || typeof opts !== 'object'`. Any non-null object (`SecretKey`, `PublicKey`, `Uint8Array`, `Array`, etc.) passes; `SecretKey` and `PublicKey` (`js/src/keys.js`) store only private `#bytes` fields and expose none of the eight read property names.
   - L746-749: reads `opts.seckey ?? opts.sk ?? null`, `opts.aggPubkey ?? opts.agg_pubkey ?? opts.aggpk ?? null`, `opts.digest ?? null`, and `opts.extraIn ?? opts.extra_in ?? null`. No `Object.keys(opts)` or allowlist check is performed.
   - L751-765: validates only the four extracted local variables; when each is `null`, validation passes.
   - L773-778: passes `arena.allocNullableBytes(skBytes, true)` for `skPtr` and `arena.allocNullableBytes(digest)` for `digestPtr` (both returning `NULL_PTR` when `null` or `undefined` per `js/src/_wasm.js:742-747`), `ffi.NULL_PTR` for `aggPtr`, and `extraLen = 0` / `ffi.NULL_PTR` for `extraPtr` into `schnorr448_musig2_nonce_gen` (L780-790).
   - In `src/musig2.zig:853-865`, `sk == null` selects `rand_len_byte = 32` and uses `session_rand` directly without XORing `sk` with `expandTagged56(hash.tags.musig_aux, &.{session_rand})`.

2. **`counterNonceGen` (`js/src/musig2.js:815-910`):**
   - L843-853: when a non-`PublicKey` object is passed as the 4th argument, rebinds `opts = aggPubkey` and reads `opts.aggPubkey ?? opts.agg_pubkey ?? opts.aggpk ?? null`, `opts.digest ?? null`, and `opts.extraIn ?? opts.extra_in ?? null` with no unknown-key check, then forwards `NULL_PTR` / `0` into `schnorr448_musig2_counter_nonce_gen` (L875-893). Misspelled keys (such as `aggKey`, `extra`, `msg`) and irrelevant keys (such as `seckey`) are silently ignored.
   - (The separate coercion bug where non-`PublicKey` 4th positional arguments enter this branch and overwrite positional `digest`/`extraIn` is already recorded in `FND-154946`.)

3. **Alias drift and nullish-coalescing precedence:**
   - `js/src/index.d.ts:463-468` declares `NonceGenOptions` with only `{ seckey?, aggPubkey?, digest?, extraIn? }`; the runtime aliases `sk`, `agg_pubkey`, `aggpk`, and `extra_in` are undocumented in the TypeScript interface.
   - Because extraction uses `??`, `{ seckey: null, sk: otherSk }` silently selects `otherSk` instead of treating `seckey` as explicitly `null`, and `{ seckey: sk1, sk: sk2 }` silently discards `sk2`.

### Limitations

Upstream JavaScript and Zig source files were audited statically without compilation or execution. No runtime reproduction script was run against `BP-WG/schnorr448`.
