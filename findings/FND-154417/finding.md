---
id: "FND-154417"
type: "finding"
title: "secp521r1_hd_derive_priv and secp521r1_hd_derive_pub wipe valid parent keys on child == parent failure"
summary: "Both HD child derivation functions stage outputs in a local struct so child == parent succeeds in place, but execute memset(child, 0, sizeof(*child)) on validation failure, erasing a valid depth-255 parent xpriv or valid parent xpub called with a hardened index."
authors: [81634424]
created: "2026-12-21T02:10:00Z"
updated: "2026-12-21T02:10:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-932773"
lease: "LSE-174976"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low per policy/severity.yaml: an undocumented caller-input erasure bug in the HD derivation API. Callers relying on the staged out-buffer pattern for in-place derivation lose a valid depth-255 extended private key or valid extended public key when a boundary check fails, without memory corruption or key disclosure."
claim: "In secp521r1_hd_derive_priv (p521/src/modules/hd/main_impl.h:139-209) and secp521r1_hd_derive_pub (L211-255), both functions stage newly derived output in a stack local out before assigning *child = out (L194, L251), allowing child == parent in-place derivation to succeed on valid inputs. However, on every failure path both functions execute memset(child, 0, sizeof(*child)) (L156, L196, L223, L240) without checking whether child aliases parent. Live execution against pinned commit 5576d1da confirms that calling secp521r1_hd_derive_priv(ctx, &xpriv, &xpriv, 0) on a valid depth-255 xpriv returns 0 and overwrites all 146 bytes of xpriv with zeros, and calling secp521r1_hd_derive_pub(ctx, &xpub, &xpub, 0x80000000U) on a valid depth-0 xpub returns 0 and overwrites all 146 bytes of xpub with zeros. The public header secp521r1_hd.h does not prohibit aliasing child with parent or document destructive erasure of parent on error."
targets:
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "Caller passes child == parent to secp521r1_hd_derive_priv or secp521r1_hd_derive_pub for in-place hierarchical derivation, which succeeds for depths 0..254 and non-hardened indices."
  - "Compiled and executed pinned p521/src/secp521r1.c with Clang 19.1.7 -O2 -fsanitize=address,undefined on x86_64 Linux."
evidence: "Pinned rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258. (1) p521/src/modules/hd/main_impl.h:139-209: secp521r1_hd_derive_priv validates parent and parent->data[7] != 255 at L153; on failure L156 runs memset(child, 0, sizeof(*child)); on zero child scalar L196 runs memset(child, 0, sizeof(*child)); on success L188-194 stages into local out and assigns *child = out. (2) L211-255: secp521r1_hd_derive_pub checks hardened bit, depth 255, and xpub validity at L222, zeroing child at L223 on failure and at L240 on infinity child, while staging success into out at L245-251. (3) p521/include/secp521r1_hd.h:60-82 declares both functions without restrict or non-aliasing notes. (4) Live Clang 19.1.7 ASan/UBSan test: deriving 255 levels in place with secp521r1_hd_derive_priv(ctx, &xpriv, &xpriv, 0x80000000U + d) succeeded 255 times to valid depth-255 xpriv; the 256th in-place call returned 0 and left all 146 bytes of xpriv zeroed. Calling secp521r1_hd_derive_pub(ctx, &xpub, &xpub, 0x80000000U) on a valid depth-0 xpub returned 0 and left all 146 bytes of xpub zeroed."
finder_confidence: 0.98
prior_art: "MCP duplicate_check returned duplicate:false. Prior finding FND-115897 reported pre-read output zeroing in hd_xpriv_parse, hd_xpub_parse, hd_xpriv_seckey, and hd_xpub_from_xpriv, and FND-116258 reported hd_master; neither covered secp521r1_hd_derive_priv or secp521r1_hd_derive_pub, which appear in-place safe due to staging into local out on success yet destructively wipe a valid parent on failure. Also distinct from FND-109053 on this target."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "139-255"
    symbol: "secp521r1_hd_derive_priv, secp521r1_hd_derive_pub"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L139-L255"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "60-82"
    symbol: "secp521r1_hd_derive_priv, secp521r1_hd_derive_pub"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L60-L82"
evidence_receipts:
  - claim: "secp521r1_hd_derive_priv erases a valid depth-255 parent xpriv in place when child == parent fails depth validation."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Compiled and ran pinned p521/src/secp521r1.c with Clang 19.1.7 -O2 -fsanitize=address,undefined on x86_64 Linux."
  - claim: "secp521r1_hd_derive_pub erases a valid parent xpub in place when child == parent fails hardened-index validation."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Compiled and ran pinned p521/src/secp521r1.c with Clang 19.1.7 -O2 -fsanitize=address,undefined on x86_64 Linux."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-115897"
    note: "FND-115897 covered pre-read zeroing in HD parse/serialize helpers; this finding covers failure-path erasure of valid aliased parent keys in hd_derive_priv and hd_derive_pub."
  - type: "cites"
    target: "FND-109053"
    note: "Prior finding on the same target covering nonce-masking faults; distinct from HD derivation aliasing."
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
---

## What the text says

The hierarchical key derivation header declares private and public child derivation functions taking a parent key pointer, a child output pointer, and a child index, without forbidding aliased pointers or documenting that a failed call wipes the parent buffer. Both implementations stage newly derived child bytes into a local stack variable and copy them to the child output only after derivation succeeds, so calling either routine in place with the same pointer for parent and child succeeds across ordinary derivation steps.

## The issue

Whenever a boundary validation check fails—such as attempting to derive past depth two hundred fifty-five on a valid extended private key, or passing a hardened index to a valid extended public key—both derivation functions immediately overwrite the child pointer with zeros without checking whether it aliases the parent pointer. As a result, a valid caller-owned parent key is silently erased in place.

## Does it matter

Wallets that walk a derivation path by updating one key structure in place rely on the staged-copy behavior that works for two hundred fifty-five consecutive steps, and reasonably expect a rejected derivation step to leave the existing parent key intact. Silently zeroing a valid parent key on a rejected index or depth check causes unexpected in-memory key loss.

## What would fix it

Guard the failure-path zeroing so it does not overwrite the buffer when the child pointer equals the parent pointer, or explicitly document and enforce non-aliasing requirements on both public declarations.

## Words I introduce

- **In-place derivation**: Calling a child derivation routine with the same memory address for both the input parent key and the output child key.
- **Staged output buffer**: A temporary stack structure populated completely before copying into the caller's output pointer on success.

## Technical details

### Source locations

- `p521/src/modules/hd/main_impl.h:153-159, 187-197` (`secp521r1_hd_derive_priv`): stages success into local `out` (`*child = out` at L194), but runs `memset(child, 0, sizeof(*child))` at L156 (when `parent->data[7] == 255` or validation fails) and L196 (when `child_d == 0`). Note also that L156 uses plain `memset` rather than `secp256k1_memclear_explicit`; on the full path all local secrets (`out`, `d`, `t`, `child_d`, `pj`, `p`, `stream`, `pk_enc`, `key_id`) are scrubbed at L199-207 and `st` is scrubbed inside `p521_shake256_v4_finish` (`shake256_impl.h:146`).
- `p521/src/modules/hd/main_impl.h:222-225, 239-251` (`secp521r1_hd_derive_pub`): stages success into local `out` (`*child = out` at L251), but runs `memset(child, 0, sizeof(*child))` at L223 (hardened index, depth 255, or invalid xpub) and L240 (infinity child).
- `p521/include/secp521r1_hd.h:60-82`: neither prototype uses `restrict` or documents pointer aliasing restrictions.

### Live reproducer output (Clang 19.1.7, `-O2 -fsanitize=address,undefined`)

```text
REPRO1 hd_derive_priv depth=255 in-place: ret=0 parent_all_zero=1
REPRO2 hd_derive_pub hardened in-place: ret=0 parent_all_zero=1
```

In `REPRO1`, 255 successive in-place calls `secp521r1_hd_derive_priv(ctx, &xpriv, &xpriv, 0x80000000U + d)` succeeded and produced a valid depth-255 `xpriv` (verified with `secp521r1_hd_xpriv_seckey == 1`); the next in-place call at depth 255 returned `0` and wiped all 146 bytes of `xpriv` to `0x00`. In `REPRO2`, `secp521r1_hd_derive_pub(ctx, &xpub, &xpub, 0x80000000U)` on a valid depth-0 `xpub` returned `0` and wiped all 146 bytes of `xpub` to `0x00`.
