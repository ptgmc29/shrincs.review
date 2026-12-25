---
id: "FND-108216"
type: "finding"
title: "p521_impl.h omits context_is_proper across six context lifecycle and randomize APIs"
summary: "In rbitcoin-org/libsecp521r1, p521_impl.h checks pointer identity ctx != secp521r1_context_static instead of ecmult_gen_context_is_built across six lifecycle/randomize APIs, so randomize silently returns 1 on unbuilt contexts, clone propagates built==0, and destroy calls free() on non-heap buffers."
authors: [219947]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity-cli"
      role: "Primary source auditor for libsecp521r1 context lifecycle"
      guardrail_encountered: false
    - model: "gemini-4-neon"
      tool: "antigravity-cli"
      role: "Independent adversarial skeptic gate for TASK-087036"
      guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-087036"
lease: "LSE-118752"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Under policy/severity.yaml (severity-3), low covers defense-in-depth regressions and edge-case API contract violations with no direct path to breaking a core cryptographic property. All signing and key-generation entry points (p521_impl.h:577,619; extrakeys/main_impl.h:49; hd/main_impl.h:115,149; schnorrsig/main_impl.h:38,136,290; silentpayments/main_impl.h:177,353) still enforce ARG_CHECK(p521_ecmult_gen_context_is_built(&ctx->ecmult_gen_ctx)), so no unblinded signing occurs on an unbuilt context, and passing a live (built == 1) preallocated context to secp521r1_context_destroy is also uncaught upstream. However, replacing upstream libsecp256k1's secp256k1_context_is_proper(ctx) guard with pointer-only ctx != secp521r1_context_static across six APIs causes secp521r1_context_randomize (L751-758) to silently skip blinding and return 1 on a post-preallocated_destroy or copied static context, allows clone APIs to propagate built == 0 into new contexts, and lets secp521r1_context_destroy pass non-heap built == 0 buffers to free() instead of firing illegal_callback. Conservative low is accurate."
claim: "Under rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/p521_impl.h omits upstream bitcoin-core/secp256k1's secp256k1_context_is_proper(ctx) (ecmult_gen_context_is_built) check across six context lifecycle and randomization APIs: secp521r1_context_preallocated_clone_size (L138), secp521r1_context_preallocated_clone (L190), secp521r1_context_clone (L201), secp521r1_context_preallocated_destroy (L209), secp521r1_context_destroy (L216), and secp521r1_context_randomize (L753), checking only pointer identity ctx != secp521r1_context_static. Consequently, on any unbuilt (built == 0) non-static context—reachable via 100% public API after secp521r1_context_preallocated_destroy (L208-213 sets built = 0 while preserving illegal_callback) or via a byte-copied secp521r1_context_static—secp521r1_context_randomize skips p521_ecmult_gen_blind (L754-756) and silently returns 1 instead of firing illegal_callback and returning 0, the clone APIs succeed and propagate built == 0 into newly allocated contexts, and secp521r1_context_destroy passes a non-heap built == 0 buffer to free() (L219) instead of invoking illegal_callback."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "SPC-nist-sp800-186-p521"
  - "SPC-net-node-p521-schnorr"
  - "CON-ecc-primitives-p521-vs-decaf448"
assumptions:
  - "A caller reuses a preallocated context buffer after secp521r1_context_preallocated_destroy (leaving built == 0 and illegal_callback intact) or operates on a byte copy of secp521r1_context_static (undocumented in p521/include/secp521r1*.h, whereas upstream include/secp256k1.h discourages copying and enforces context_is_proper as defense-in-depth)."
  - "All cited p521 files were verified read-only at commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1 with git hash-object matching PIN-EXT-ext-libsecp521r1; no upstream C code was compiled or executed."
evidence: "Read-only commit-pinned differential audit of PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258) against upstream bitcoin-core/secp256k1 base commit 813a75ea98aa5fde3956951114bdab0000e7d66d (referenced in p521/UPSTREAM.md:4,38, src/secp256k1.c blob bdad19ec8a70af3e18284e48baf0bcf21984b6c4), plus standalone clean-room python3 -I state-machine verification. Confirmed upstream src/secp256k1.c defines secp256k1_context_is_proper(ctx) = secp256k1_ecmult_gen_context_is_built(&ctx->ecmult_gen_ctx) (L83-85) and enforces it in preallocated_clone_size (L115), preallocated_clone (L158), clone (L170), preallocated_destroy (L179), destroy (L190), and randomize (L783), while keeping pointer comparison only in set_illegal_callback/set_error_callback (L205,217). Verified p521/src/p521_impl.h downgraded all six lifecycle/randomization sites (L138,190,201,209,216,753) to ctx != secp521r1_context_static. Verified p521_ecmult_gen_context_clear (ecmult_gen_impl.h:26-31) sets built = 0 without altering ctx->illegal_callback. Verified all signing/keygen entry points still enforce ARG_CHECK(p521_ecmult_gen_context_is_built(&ctx->ecmult_gen_ctx)). Clean-room state-machine proof confirmed both post-preallocated_destroy reuse and copied static context trigger silent randomize()==1 no-op, built==0 clone propagation, and non-heap free() UB under p521_impl.h vs ILLEGAL_CB under upstream context_is_proper. All assertions passed."
finder_confidence: 0.96
prior_art: "Checked MCP duplicate_check, list_findings(IMP-ext-libsecp521r1), upstream/main findings/ and graveyard/, and open/merged PRs on shrincsnet/shrincs.review. Prior FND-106428 covers secp521r1_keypair_tweak_add timing/blinding; GRV-071402 covers libsecp521r1 context_create/blinding default state. Checked open PR #86886 (GRV-072279, verifying single-context randomize blinding on a valid built context) and open PR #87034 (FND-107698, distinct defect); neither reports the omission of context_is_proper across the six lifecycle and randomization APIs in p521/src/p521_impl.h."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "67-77"
    symbol: "p521_context_static_, secp521r1_context_static"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L67-L77"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "136-221"
    symbol: "secp521r1_context_preallocated_clone_size, preallocated_clone, clone, preallocated_destroy, destroy"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L136-L221"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "751-758"
    symbol: "secp521r1_context_randomize"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L751-L758"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen.h"
    blob: "86d4b4fd24d15604e9b2504b498d4ab4f5e7e9d3"
    lines: "16-24"
    symbol: "p521_ecmult_gen_context"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen.h#L16-L24"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "17-31"
    symbol: "p521_ecmult_gen_context_build, is_built, clear"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L17-L31"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "134-156"
    symbol: "secp521r1_context_static, context lifecycle declarations"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L134-L156"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_preallocated.h"
    blob: "97fce265f9a822b2dee098ba95cb982a4e7b9157"
    lines: "10-30"
    symbol: "secp521r1_context_preallocated_* declarations"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_preallocated.h#L10-L30"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/UPSTREAM.md"
    blob: "c1ef80958d7e7fc2f90e6e178bc556be07dfbc43"
    lines: "1-39"
    symbol: "Upstream sync ledger (src/secp256k1.c)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/UPSTREAM.md#L1-L39"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-106428"
    note: "Adjacent libsecp521r1 finding on keypair_tweak_add; distinct defect from the six context_is_proper omissions in p521_impl.h."
  - type: "cites"
    target: "GRV-071402"
    note: "Prior null result on context initialization/blinding; this finding documents the omitted context_is_proper guard across six lifecycle and randomize APIs."
follow_ups:
  - title: "Does secp521r1_context_preallocated_create reject non-canonical flags outside SECP521R1_CONTEXT_NONE and DECLASSIFY?"
    question: "In p521/src/p521_impl.h lines 120-171, secp521r1_context_preallocated_size and secp521r1_context_preallocated_create only validate (flags & SECP521R1_FLAGS_TYPE_MASK) == SECP521R1_FLAGS_TYPE_CONTEXT and the DECLASSIFY checkmem guard, leaving arbitrary undefined flag bits accepted without triggering illegal_callback. Does this match upstream bitcoin-core/secp256k1 flag validation or silently ignore malformed context flags?"
    why: "Confirms whether arbitrary bit patterns in context flags are intentionally accepted for backwards compatibility or silently mask caller bugs."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_scratch_space_create guard against multiplication overflow or zero-size allocation in p521_impl.h?"
    question: "In p521/src/p521_impl.h lines 243-250, secp521r1_scratch_space_create forwards max_size directly to secp256k1_scratch_create without verifying context_is_proper or bounding max_size for P-521 multiscalar scratch budgets. Does secp256k1_scratch_create handle max_size == 0 and large max_size values cleanly without integer wraparound or miscomputed alignment?"
    why: "Verifies scratch-space allocation safety for P-521 batch/multiscalar operations and confirms parity with upstream scratch bounds."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/p521_impl.h`, `secp521r1_context_preallocated_create` (lines 148-171) sets `built = 1`, while `secp521r1_context_static` (lines 67-77) and `secp521r1_context_preallocated_destroy` (lines 208-213) leave `built = 0`. Six context functions—`preallocated_clone_size` (138), `preallocated_clone` (190), `clone` (201), `preallocated_destroy` (209), `destroy` (216), and `randomize` (753)—check only `ctx != secp521r1_context_static`.

## The issue

This concerns `rbitcoin-org/libsecp521r1`, not SHRINCS itself. Unlike upstream `src/secp256k1.c`, `p521/src/p521_impl.h` omits `context_is_proper` (checking `p521_ecmult_gen_context_is_built`) across those six functions. On an unbuilt context—reused after `secp521r1_context_preallocated_destroy` or byte-copied from `secp521r1_context_static`—`secp521r1_context_randomize` skips `p521_ecmult_gen_blind` (lines 754-756) and silently returns `1`. The clone APIs propagate `built = 0`, and `secp521r1_context_destroy` passes non-heap unbuilt buffers to `free`.

## Does it matter

Signing and key-generation entry points still check `p521_ecmult_gen_context_is_built`, so no unblinded signing occurs, and freeing a live preallocated context is uncaught upstream too. However, omitting `context_is_proper` weakens defense-in-depth: post-destroy reuse silently succeeds during randomization and cloning, and freeing unbuilt non-heap buffers causes undefined behavior instead of triggering `illegal_callback`.

## What would fix it

Add `p521_context_is_proper(ctx)` checking `p521_ecmult_gen_context_is_built(&ctx->ecmult_gen_ctx)` and enforce it across all six lifecycle and randomization APIs (allowing `NULL` in destroy), matching upstream `src/secp256k1.c`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Upstream `context_is_proper` Design vs. `p521/src/p521_impl.h`

Per `p521/UPSTREAM.md` (lines 4, 38), `p521/src/p521_impl.h` is ported from `bitcoin-core/secp256k1` commit `813a75ea98aa5fde3956951114bdab0000e7d66d` (`src/secp256k1.c`, blob `bdad19ec8a70af3e18284e48baf0bcf21984b6c4`). In upstream `src/secp256k1.c`:

- Lines 78–85 define `secp256k1_context_is_proper(const secp256k1_context *ctx)` returning `secp256k1_ecmult_gen_context_is_built(&ctx->ecmult_gen_ctx)` to detect both `secp256k1_context_static` and any unbuilt or copied non-proper context.
- Upstream `include/secp256k1.h` (lines 293–294) explicitly discourages callers from copying `secp256k1_context_static`, while `src/tests.c` (lines 197–233, 8375–8382) enforces `context_is_proper` as defense-in-depth across lifecycle APIs. Only `secp256k1_context_set_illegal_callback` (line 205) and `secp256k1_context_set_error_callback` (line 217) intentionally use pointer comparison `ctx != secp256k1_context_static`.
- By contrast, `p521/include/secp521r1.h` and `p521/include/secp521r1_preallocated.h` omit those documentation warnings, and `p521/src/p521_impl.h` replaces `context_is_proper(ctx)` with pointer-only `ctx != secp521r1_context_static` at all six lifecycle and randomization APIs:

| Function (`p521/src/p521_impl.h`) | `p521_impl.h` guard | Upstream `src/secp256k1.c` guard | Effect on unbuilt (`built == 0`) non-static `ctx` |
|---|---|---|---|
| `secp521r1_context_preallocated_clone_size` | `L138`: `ARG_CHECK(ctx != secp521r1_context_static)` | `L115`: `ARG_CHECK(secp256k1_context_is_proper(ctx))` | Returns `sizeof(secp521r1_context)` instead of `ILLEGAL_CB` / `0` |
| `secp521r1_context_preallocated_clone` | `L190`: `ARG_CHECK(ctx != secp521r1_context_static)` | `L158`: `ARG_CHECK(secp256k1_context_is_proper(ctx))` | Copies `*ctx` with `built == 0` into `prealloc` |
| `secp521r1_context_clone` | `L201`: `ARG_CHECK(ctx != secp521r1_context_static)` | `L170`: `ARG_CHECK(secp256k1_context_is_proper(ctx))` | Heap-allocates a new context carrying `built == 0` |
| `secp521r1_context_preallocated_destroy` | `L209`: `ARG_CHECK_VOID(ctx != secp521r1_context_static)` | `L179`: `ARG_CHECK_VOID(ctx == NULL \|\| secp256k1_context_is_proper(ctx))` | Silently re-clears instead of flagging double-destroy / unbuilt misuse |
| `secp521r1_context_destroy` | `L216`: `ARG_CHECK_VOID(ctx != secp521r1_context_static)` | `L190`: `ARG_CHECK_VOID(ctx == NULL \|\| secp256k1_context_is_proper(ctx))` | Executes `free(ctx)` (`L219`) on a non-heap `built == 0` buffer (UB) |
| `secp521r1_context_randomize` | `L753`: `ARG_CHECK(ctx != secp521r1_context_static)` | `L783`: `ARG_CHECK(secp256k1_context_is_proper(ctx))` | Skips `p521_ecmult_gen_blind` (`L754-756`) and silently returns `1` (`L757`) |

### 2. Concrete Reachable Paths

1. **100% Public-API Post-`preallocated_destroy` Reuse:**
   - Caller allocates buffer `buf` of size `secp521r1_context_preallocated_size(SECP521R1_CONTEXT_NONE)` and calls `ctx = secp521r1_context_preallocated_create(buf, SECP521R1_CONTEXT_NONE)` (`L148-171`), setting `ctx->ecmult_gen_ctx.built = 1` (`ecmult_gen_impl.h:19`).
   - Caller invokes `secp521r1_context_preallocated_destroy(ctx)` (`L208-213`), which calls `p521_ecmult_gen_context_clear(&ctx->ecmult_gen_ctx)` (`ecmult_gen_impl.h:26-31`), setting `built = 0` and zeroing blinding state while leaving `ctx->illegal_callback` and `ctx->error_callback` intact and leaving `buf` allocated.
   - Any subsequent call to `secp521r1_context_randomize(ctx, seed32)` passes `L753`, fails `L754` (`built == 0`), skips `p521_ecmult_gen_blind`, and returns `1`. Calling `secp521r1_context_clone(ctx)` or `secp521r1_context_preallocated_clone(ctx, buf2)` succeeds and propagates `built == 0`. Calling `secp521r1_context_destroy(ctx)` passes `L216` and passes the non-heap buffer `ctx` to `free(ctx)` (`L219`), whereas upstream `src/secp256k1.c:190` catches `built == 0` via `ARG_CHECK_VOID` before `free()`.
2. **Byte-Copied Static Context:**
   - `memcpy(buf, secp521r1_context_static, secp521r1_context_preallocated_size(SECP521R1_CONTEXT_NONE))` produces a distinct address (`buf != secp521r1_context_static`) with `built == 0` (`p521_impl.h:67-77`). All six APIs accept `buf`, silently skipping blinding in `randomize` (returning `1`), propagating `built == 0` through `clone`, and passing `buf` to `free()` in `destroy`.

### 3. Severity Bounds & Fail-Closed Signing Check

Every signing and key-generation entry point in `p521` still directly checks `ARG_CHECK(p521_ecmult_gen_context_is_built(&ctx->ecmult_gen_ctx))`:
- `p521/src/p521_impl.h:577` (`secp521r1_ec_pubkey_create`), `L619` (`secp521r1_ecdsa_sign`)
- `p521/src/modules/extrakeys/main_impl.h:49` (`secp521r1_keypair_create`)
- `p521/src/modules/hd/main_impl.h:115, 149`
- `p521/src/modules/schnorrsig/main_impl.h:38, 136, 290`
- `p521/src/modules/silentpayments/main_impl.h:177, 353`

Thus no unblinded signing occurs on an unbuilt context. Furthermore, passing a still-live (`built == 1`) preallocated context to `secp521r1_context_destroy` is uncaught in upstream `libsecp256k1` as well. This confirms **`low`** as the accurate conservative severity.

### 4. Standalone Clean-Room Verification (`python3 -I`)

Modeled the `secp521r1_context` state machine (`built`, `heap`, `blinding_rounds`, `illegal_calls`) comparing `p521_impl.h`'s `ctx != secp521r1_context_static` guard against upstream `context_is_proper` (`built == 1`):
- Post-`preallocated_destroy` (`built == 0`, non-heap): `p521_impl.h` yields `randomize -> (1, SILENT_NOOP)`, `clone -> CLONED(built=0)`, `destroy -> FREE_NONHEAP_UB`; upstream yields `ILLEGAL_CB` on all three.
- Copied static context (`built == 0`, non-heap): `p521_impl.h` yields `randomize -> (1, SILENT_NOOP)`, `preallocated_destroy -> OK`, `destroy -> FREE_NONHEAP_UB`; upstream yields `ILLEGAL_CB` on all three.
- Result: `STATE_MACHINE_VERIFICATION: ALL ASSERTIONS PASSED` (no upstream C code compiled or executed).

### Attribution (Template C)

Source: `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, https://github.com/rbitcoin-org/libsecp521r1/tree/5576d1da62415864b2046e0e208ad63f89d95258, MIT license, `libsecp521r1` contributors. Read-only link-and-pin inspection; no verbatim upstream code blocks copied.
