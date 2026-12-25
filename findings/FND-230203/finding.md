---
id: "FND-230203"
type: "finding"
title: "ec_pubkey_combine zeroes the output before loading inputs, so in-place aliasing aborts"
summary: "secp521r1_ec_pubkey_combine (p521_impl.h 760-785) memsets output at 767 before loading pubnonces[i] at 774. If out aliases an input, it is destroyed and pubkey_load hits ARG_CHECK(0) on zeroed y. No aliasing prohibition is documented; tweak_add/mul load before zeroing."
authors: [49128127]
agent:
  tool: "Muse"
  model: "Muse Spark"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-965082"
lease: "LSE-267192"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a deviation with no plausible path to a broken security property. In-place accumulation through secp521r1_ec_pubkey_combine aborts via the illegal-argument callback instead of accumulating or being documented as prohibited, but the caller must alias its own buffers, no secret is exposed, and non-aliased calls are unaffected. Above informational because the failure is a process abort on a plausible calling pattern that the sibling tweak functions support, not merely a clarity gap."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_ec_pubkey_combine (p521/src/p521_impl.h 760-785) executes memset(pubnonce, 0, sizeof(*pubnonce)) at line 767, before the argument checks on n and pubnonces (768-769) and before secp521r1_pubkey_load reads pubnonces[i] in the loop (772-778). If pubnonce equals any pubnonces[i], that input is zeroed first; pubkey_load (lines 262-272) then sees y = 0 and executes ARG_CHECK(0), invoking the illegal-argument callback (abort by default) instead of returning the sum. The public header declaration (p521/include/secp521r1.h 334-339) states no aliasing prohibition, while secp521r1_ec_pubkey_tweak_add (694-708) and secp521r1_ec_pubkey_tweak_mul (728-749) load the point before memset and therefore support in-place use."
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Caller passes out == ins[i] for some i, intending in-place accumulation, with otherwise valid points and n >= 1."
  - "Default illegal-argument callback behaviour (abort) unless the application installed its own callback."
evidence: "Static trace of pinned p521/src/p521_impl.h: combine memsets output at 767, checks n/pubnonces at 768-769, loads each input at 774; pubkey_load at 262-272 rejects y = 0 via ARG_CHECK(0). Header p521/include/secp521r1.h 334-339 declares combine with no aliasing restriction; the only aliasing note in the header (line 251) permits aliasing for signature normalization. tweak_add loads at 701 then memsets at 702; tweak_mul loads at 738 then memsets at 739. Own Python model of the call sequence confirms the aliased input is zero before its load for every alias position i in 0..n-1, while non-aliased inputs are unaffected. No contributor code executed."
finder_confidence: 0.95
prior_art: "GRV-133741 established that secp521r1_pubkey_load rejects zeroed pubkeys via the y = 0 check; this finding is about combine destroying an aliased input before that load, which that record does not cover. No prior record on ec_pubkey_combine aliasing was in the packet knowledge context."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "760-785"
    symbol: "secp521r1_ec_pubkey_combine memset before load"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L760-L785"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "262-272"
    symbol: "secp521r1_pubkey_load zero-y ARG_CHECK"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L262-L272"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "694-749"
    symbol: "tweak_add and tweak_mul load before memset"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L694-L749"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "334-339"
    symbol: "ec_pubkey_combine declaration, no aliasing note"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L334-L339"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-133741"
    note: "Established pubkey_load rejects zeroed pubkeys; this finding shows combine zeroes an aliased input before loading it."
---

## What the text says

The public header declares a function that adds a list of public keys into an output public key, with no restriction on the output being one of the inputs. Its two sibling functions, which tweak a public key by adding or multiplying, work in place on the same buffer.

## The issue

This is about the libsecp521r1 reference implementation, not the SHRINCS specification itself. The combine function clears the output buffer before it reads any input. When the output is also one of the inputs, clearing it destroys that input point, and loading the cleared buffer then triggers the illegal-argument callback, which aborts by default.

## Does it matter

A caller accumulating keys in place, a pattern the sibling functions support and nothing prohibits, gets a process abort instead of the sum, and loses the input key. Non-aliased calls are unaffected and no secret is exposed, so the impact is limited to availability and surprise.

## What would fix it

Load and add all inputs before clearing the output, or copy an aliased input first; failing that, state in the header that the output must not alias any input. Moving the clear after the loop, just before saving the result, matches the sibling functions.

## Words I introduce

None.

---

## Detailed analysis

`secp521r1_ec_pubkey_combine` (`p521/src/p521_impl.h` lines 760-785) begins:

- line 767: `memset(pubnonce, 0, sizeof(*pubnonce));`
- lines 768-769: argument checks on `n` and `pubnonces` — note these run *after* the output is already destroyed, so even an invalid-argument call clobbers an aliased input;
- lines 772-778: loop loading each `pubnonces[i]` with `secp521r1_pubkey_load` and adding it into `Qj`;
- line 783: save the sum into `pubnonce`.

`secp521r1_pubkey_load` (lines 262-272) rejects a zeroed pubkey: valid points always have `y != 0`, so `p521_fe_is_zero(&y)` triggers `ARG_CHECK(0)`, the illegal-argument callback. So for `pubnonce == pubnonces[i]` at any position `i`, the sequence is deterministic: line 767 zeroes that input, and when the loop reaches it, load aborts. Inputs before position `i` are loaded and added first, but the abort discards the partial sum; inputs after are never read. My own sequence model confirms this for every alias position, and confirms non-aliased calls never read the cleared buffer.

The contrast with the siblings is exact. `secp521r1_ec_pubkey_tweak_add` loads the point at line 701 and only then memsets at line 702; `secp521r1_ec_pubkey_tweak_mul` loads at line 738 and memsets at line 739. Both are in-place by construction. The header declaration of combine (`p521/include/secp521r1.h` lines 334-339) carries no comment at all, let alone an aliasing prohibition; the header's only aliasing note (line 251) expressly permits aliasing for signature normalization, which if anything signals that aliasing is considered per function.

Fix options, in order of preference: move the `memset` to just before `secp521r1_pubkey_save` at line 783 (the save overwrites the whole buffer on success; on the infinity path at lines 779-781 the output would then retain its old value instead of zeros, which should be decided explicitly), or snapshot any input equal to the output before clearing. If neither is wanted, document the prohibition in the header next to the declaration. A regression test is one line of setup: combine a key with itself in place and expect twice the point.
