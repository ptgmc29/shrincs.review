---
id: "FND-186658"
type: "finding"
title: "secp521r1 public header and README do not document selftest-before-static-context"
summary: "No pinned libsecp521r1 README, doc, or header states that users of secp521r1_context_static must call secp521r1_selftest first, although the Bitcoin integration comment says the library asks for this and the vendored header repeats the same gap."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-948365"
lease: "LSE-216781"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete documentation gap in the public libsecp521r1 headers and README (and the vendored subtree) for the selftest-before-static-context precondition; no runtime defect in the library is claimed."
claim: "At PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da), p521/include/secp521r1.h L132-134 declares secp521r1_selftest and secp521r1_context_static with no doc comment, and p521/README.md plus p521/UPSTREAM.md/p521/doc/* say nothing about a selftest-before-static-context precondition; the same header declarations at the PR 7 subtree (bitcoin-hashstone/bitcoin 99618baa, src/secp521r1/p521/include/secp521r1.h L132-134) carry the same absence, while src/script/p521.cpp L14-15 says self test runs \"as it asks before its static context is used\"."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-hashstone-pr6-p521-subtree"
  - "SPC-hashstone-p521-schnorr"
assumptions:
  - "Read-only inspection of pinned external files at rbitcoin-org/libsecp521r1 5576d1da and the hashstone PR 6/7 subtree; no upstream code compiled or executed."
  - "The consumer comment in src/script/p521.cpp L14-15 is the only pinned statement of the precondition in the three p521 integration callers checked (Libsecp521r1_verify.c L1-27, src/script/p521.cpp L1-34, src/test/p521_tests.cpp L54-66)."
evidence: "At PIN-EXT-ext-libsecp521r1 5576d1da: p521/include/secp521r1.h L132 is `SECP521R1_API void secp521r1_selftest(void);` immediately followed by L134 `SECP521R1_API extern const secp521r1_context *const secp521r1_context_static;` with no comments on either. A recursive grep over p521/README.md, p521/UPSTREAM.md, p521/doc/*.md and p521/include/*.h for selftest/self test/context_static finds only README L49 table row mentioning selftest, L132 declaration, and silentpayments/ellsq comments using static context for specific functions; none states that secp521r1_context_static users must call secp521r1_selftest before use. p521/src/p521_impl.h L89-118 defines p521_selftest_passes; L142-146 exports secp521r1_selftest; L148-151 calls it in context_create, while L67-77 defines context_static with no startup hook. Subtree at bitcoin-hashstone/bitcoin 99618baa / b469e9c9: src/secp521r1/p521/include/secp521r1.h blob 27a684b3 L132-134 has the identical bare declarations (diff from external shows edits only at error callback/serialize/tweak comments, not selftest/static); subtree README L52 likewise only lists selftest in the header table. Consumer: src/script/p521.cpp L14-15 comment says \"Runs the library's self test once, as it asks before its static context is used\"; L16-20 call_once secp521r1_selftest at L25 before static context at L31-32; libsecp521r1_verify.c L17/21 and test p521_tests.cpp L58-65 also call selftest first with consumer comments, not library docs. Counter-check: checked all pinned headers and docs as well as p521_impl.h comments; no library text states the requirement."
finder_confidence: 0.9
prior_art: "Searched findings/graveyard for secp521r1_selftest, static context documentation and the consumer comment. GRV-119443 records the selftest call parity and explicitly notes in Differences that the public header at 5576d1da L132-134 carries no doc comment and this is a documentation observation, not a code-path discrepancy; GRV-100981 records selftest behavior and that static context needs secp521r1_selftest; GRV-075253 records static-context verification works and raises the header-doc follow-up. No finding on docs gap was merged; FND-129619 and FND-134020 are about archived-record symbol names, not header/README docs."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "132-134"
    symbol: "selftest and context_static declarations with no comments"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L132-L134"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "43-49"
    symbol: "public headers table mentions selftest only by name"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L43-L49"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "67-151"
    symbol: "context_static definition and selftest call sites"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L67-L151"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/p521.cpp"
    blob: "b67947398fbf1a52fb771aba90e1132b339bd25b"
    lines: "13-33"
    symbol: "P521Selftest comment attributing requirement to library"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/p521.cpp#L13-L33"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/p521/include/secp521r1.h"
    blob: "27a684b3e145fb9591e338825a908729c7ea1614"
    lines: "132-134"
    symbol: "subtree header identical bare declarations"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/include/secp521r1.h#L132-L134"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-hashstone-pr6-p521-subtree"
  - type: "cites"
    target: "GRV-119443"
  - type: "cites"
    target: "GRV-100981"
  - type: "cites"
    target: "GRV-075253"
follow_ups: []
---
## What the text says

The public header secp521r1.h lines 132-134 declares secp521r1_selftest and secp521r1_context_static without comments. The p521 README lists selftest only in its header contents table, and its documentation never describes a startup self-test requirement. The Bitcoin integration src/script/p521.cpp lines 14-15 instead says self test runs "as it asks before its static context is used"; the vendored subtree header has the same uncommented declarations.

## The issue

This finding is about libsecp521r1 API documentation, not SHRINCS itself. Neither the external header nor the vendored copy documents the precondition that the consumer comment attributes to the library. A library reader sees bare selftest and static-context declarations with no statement of when one must precede the other, so the contract lives only in the consumer and cannot be checked against the library.

## Does it matter

A program that verifies only with secp521r1_context_static never creates a context; the self-test runs only if it calls secp521r1_selftest itself. Undocumented, that start-up known-answer check is easy to omit for an integrator outside the two pinned consumers.

## What would fix it

Document in secp521r1.h that static-context callers should call secp521r1_selftest before first use, summarize what it checks, repeat the note in the README and vendored header, or correct the consumer comment.

## Words I introduce

None.

## Detailed verification

At `PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`), blob `af846ba6` for `p521/include/secp521r1.h` matches the manifest. Lines 132-134 are the bare declarations:

```c
SECP521R1_API void secp521r1_selftest(void);
SECP521R1_API extern const secp521r1_context *const secp521r1_context_static;
```

A recursive search over `p521/README.md`, `p521/UPSTREAM.md`, `p521/doc/*.md` and all `p521/include/*.h` for `selftest`, `self test`, `context_static` finds only the README line 49 table row, the L132 declaration, and unrelated static-context comments in `secp521r1_silentpayments.h`/`secp521r1_ellsq.h` saying two signing functions require a non-static context. Nothing tells the reader when to call `secp521r1_selftest`. In `p521/src/p521_impl.h`, `p521_selftest_passes` is at L89-118, `secp521r1_selftest` at L142-146, and context creation calls it at L130/L150; `p521_context_static_` at L67-77 is a constant with no startup hook. Its own comments describe selftest mechanics but not a static-context documentation requirement.

The vendored subtree header at `PIN-EXT-ext-hashstone-crypto` `bitcoin-hashstone/bitcoin` 99618baa (`src/secp521r1/p521/include/secp521r1.h`, blob `27a684b3`) has the same L132-134 declarations with no comments; a diff against the external header shows additional comments only for the error callback, buffer aliasing/serialization and tweak preconditions, not for selftest/static context. The subtree README at L52 has the same contents-table mention only. The only consumer that states the convention is `src/script/p521.cpp` L14-15 ("as it asks before its static context is used"), and its `P521Selftest` call at L25 precedes the static-context calls at L31-32.

Counter-check: searched every pinned header and doc, plus implementation comments in `p521_impl.h`, for a statement of the precondition; none exists. This is a documentation gap, not a claim that the library misbehaves when `secp521r1_selftest` is omitted. `GRV-119443` recorded the same absence as a documentation observation, and `GRV-100981`/`GRV-075253` cover selftest execution and static-context verification behavior.
