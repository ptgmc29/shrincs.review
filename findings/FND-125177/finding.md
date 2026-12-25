---
id: "FND-125177"
type: "finding"
title: "Serializer DSE record overlooks dead caller buffers under inlining"
summary: "Confirms MIS-002656 on GRV-083241 (TASK-095588): GRV-083241 asserts unconditionally that memset(out146, 0, 146) at hd/main_impl.h:297 cannot be dead-store-eliminated. Under LTO or unity/static inlining with an unread non-escaping caller stack buffer, L297 is DSE-eligible."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-926646"
lease: "LSE-138565"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: concrete factual overstatement in merged null-result record GRV-083241 (answering TASK-095588). No defect in libsecp521r1 code is claimed; GRV-083241 states unconditionally that memset(out146, 0, 146) at p521/src/modules/hd/main_impl.h:297 cannot be eliminated because a caller pointer write is observable by definition, overlooking the exact unread-stack-buffer scenario TASK-095588 asked about under LTO or unity/static inlining."
claim: "GRV-083241 (L4-5, L27-35, L73-75; answering TASK-095588) asserts unconditionally that memset(out146, 0, 146) at p521/src/modules/hd/main_impl.h:297 'cannot be eliminated' because 'writing through a caller-supplied pointer and returning is observable [to the caller by definition], so no elimination applies'. In fact, TASK-095588 (L49-51) explicitly asks about a caller reusing a stack buffer for out146 that is not read afterward on error. At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258: (1) hd/main_impl.h:297 uses plain memset(out146, 0, 146) with no barrier, and secp521r1_hd_xpriv_serialize (p521/include/secp521r1_hd.h:79-83) carries no noinline attribute; (2) line 298 calls p521_scalar_clear(&d) -> secp256k1_memclear_explicit(&d, sizeof(d)) (p521/src/scalar_impl.h:151-153, src/util.h:238-276), whose barrier covers only callee-local scalar d (SecureZeroMemory/volatile_memset/asm(\"\"::\"r\"(&d):\"memory\")) and cannot alias a distinct non-escaping caller stack alloca out[146]; (3) under whole-program LTO or unity/static inlining (where the definition is visible to the caller), if the caller's local out[146] neither escapes nor is read on the !ok return path, L297 is a dead store under ISO C 5.1.2.3 and may be eliminated (consistent with GRV-083251's empirical clang -O3 -DSECP521R1_STATIC result on sibling L262). GRV-083241's no-DSE conclusion holds only across an opaque non-inlined ABI boundary or when the caller reads/escapes out146 after failure."
targets:
  - "GRV-083241"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 is the pinned external campaign source."
  - "No upstream C code was compiled or executed; both independent verifications ran in clean-room stdlib python3 -I."
evidence: "Two independent read-only python3 -I scripts (Method 1: git commit/blob SHA-1 verification on hd/main_impl.h, secp521r1_hd.h, scalar_impl.h, and src/util.h; verbatim checks of TASK-095588:49-51 and GRV-083241 L4-5/L29-31/L73-75; verification of plain memset at L297, absence of noinline on secp521r1_hd_xpriv_serialize, ptr=&d scoping of all three secp256k1_memzero_explicit branches in src/util.h:238-260, and census of all 13 plain memsets vs 28 barrier clears in hd/main_impl.h; Method 2: alias-aware escape and backward-liveness dataflow verifier over the !ok path showing L297 live under an opaque ABI call or post-error caller read, but dead/DSE-eligible when inlined into a caller with an unread non-escaping stack buffer out[146]) agreed identically."
finder_confidence: 0.99
prior_art: "Confirms MIS-002656 on GRV-083241 (TASK-095588). Related null-result GRV-083251 empirically observed clang -O3 -DSECP521R1_STATIC DSE on sibling plain memset at hd/main_impl.h:262; zero prior findings in upstream/main target GRV-083241, and MCP duplicate_check is clear."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "288-304"
    symbol: "secp521r1_hd_xpriv_serialize plain memset(out146, 0, 146) at L297 before p521_scalar_clear(&d) at L298"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L288-L304"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "79-83"
    symbol: "secp521r1_hd_xpriv_serialize public declaration without noinline"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L79-L83"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "151-153"
    symbol: "p521_scalar_clear forwarding only &d to secp256k1_memclear_explicit"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L151-L153"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "238-276"
    symbol: "secp256k1_memzero_explicit / secp256k1_memclear_explicit barrier scoped to ptr"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L238-L276"
evidence_receipts:
  - claim: "hd/main_impl.h:297 calls plain memset(out146, 0, 146) without noinline on secp521r1_hd_xpriv_serialize (secp521r1_hd.h:79-83); L298 p521_scalar_clear(&d) scopes its barrier in src/util.h:238-276 solely to local scalar &d."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only static audit and git blob SHA-1 verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "Alias-aware escape and backward-liveness analysis confirms L297 is preserved across opaque ABI calls or post-error reads, but is a dead store (DSE-eligible under ISO C 5.1.2.3) when inlined into a caller whose stack buffer out[146] is unread and non-escaping."
    pin_index: 3
    method: "derivation"
    result: "supports"
    limitations: "Two independent clean-room python3 -I scripts verified source barriers and backward liveness without compiling or executing C code."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-083241"
  - type: "cites"
    target: "TASK-095588"
  - type: "cites"
    target: "GRV-083251"
follow_ups: []
---

## What the text says

A merged null-result record on `secp521r1_hd_xpriv_serialize` asserts unconditionally in its title, summary, findings, and body that `memset(out146, 0, 146)` at `p521/src/modules/hd/main_impl.h:297` cannot be removed by dead-store elimination because writing through a caller-supplied pointer before returning is observable to the caller by definition.

## The issue

The record omits whole-program optimization (LTO) and unity/static inlining, which directly govern the unread caller stack-buffer scenario the task asked about. At `p521/src/modules/hd/main_impl.h:297`, the failure path executes a plain `memset(out146, 0, 146)`, and `secp521r1_hd_xpriv_serialize` (`p521/include/secp521r1_hd.h:79-83`) has no `noinline` attribute. The barrier at line 298 (`p521_scalar_clear(&d)` via `src/util.h:238-276`) covers only the callee-local scalar `d`, not a distinct non-escaping caller stack array `out[146]`. When inlined into a caller that neither reads nor escapes `out` on the `!ok` return path, the plain `memset` has no observable effect under ISO C 5.1.2.3 and may be eliminated.

## Does it matter

Ordinary exported-ABI calls and callers that read `out146` after failure still preserve the store, and no library defect is claimed. However, readers relying on the record's absolute claim would falsely expect `memset` at line 297 to scrub reused dead stack buffers under LTO or static/unity builds.

## What would fix it

Qualify the record's no-DSE conclusion to non-inlined exported-ABI calls or callers that observe `out146` after failure, and note that a dead non-escaping caller stack buffer can lose the plain `memset` at line 297 under whole-program inlining.

## Words I introduce

None.

## Detailed write-up

Confirms `MIS-002656` against `GRV-083241` (`TASK-095588`; 0 prior findings in `upstream/main` target `GRV-083241`; MCP `duplicate_check` clear).

1. **Unconditional claim in `GRV-083241` vs `TASK-095588`:**
   - `tasks/TASK-095588.md:49-51` explicitly asks: `"When !ok holds at line 296, line 297 calls memset(out146, 0, 146). Check whether a caller reusing a stack buffer for out146 risks dead-store elimination of memset on error if out146 is not read afterward."`
   - `graveyard/GRV-083241.md` responds unconditionally at `L4` (`"it cannot be eliminated, because it is not a dead store"`), `L5` (`"Writing through a caller-supplied pointer and returning is observable, so no elimination applies."`), and `L29-31,73-75` (`"A write through such a pointer followed by a return is observable to the caller by definition, so it is not a dead store in the first place and dead-store elimination has nothing to act on."`).
2. **Pinned source evidence (`PIN-EXT-ext-libsecp521r1`, commit `5576d1da62415864b2046e0e208ad63f89d95258`):**
   - `p521/src/modules/hd/main_impl.h:288-304` (`blob 31370d670de098ffc26d7814324f28f8257b9b87`): on `!ok` (`L296`), line 297 executes plain `memset(out146, 0, 146)` (no `volatile`, no `secp256k1_memclear_explicit`), line 298 executes `p521_scalar_clear(&d)`, and line 299 returns `0`.
   - `p521/include/secp521r1_hd.h:79-83` (`blob 5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4`): `secp521r1_hd_xpriv_serialize` carries no `noinline` attribute, so it is inlineable under `-flto` or unity/static inclusion.
   - `p521/src/scalar_impl.h:151-153` (`blob 8278df4baf268279963cdadd4825db7f699ccb2d`) forwards `&d` to `secp256k1_memclear_explicit` (`src/util.h:238-276`, `blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3`): all three `#if` implementations (`SecureZeroMemory(ptr, len)` at `L241`, `memset + __asm__ __volatile__("" : : "r"(ptr) : "memory")` at `L254-255`, and `volatile_memset(ptr, 0, len)` at `L257-258`) bind only `ptr = &d`. A compiler's alias analysis knows a distinct, non-escaping caller stack allocation `unsigned char out[146]` cannot be accessed through `&d` or through an inline-asm `"memory"` clobber that only observes escaped memory.
   - Across `hd/main_impl.h`, there are 13 plain `memset` calls on caller outputs (`L55, 71, 117, 156, 196, 223, 240, 262, 279, 297, 312, 334, 346`) and 28 explicit/barrier clears on local secrets (`L32, 76, 77, 82, 123, 133-135, 157, 199-207, 241, 253, 267, 271, 298, 302, 318-319, 323-324`). (Note also `GRV-083241:33,79` undercounts this as "Two places ... and two".)
3. **Dataflow / liveness regimes and corroboration:**
   - **Opaque exported-ABI call (or caller reads/escapes `out146` on error):** `out146` is live at `L299`; `L297` is preserved.
   - **Whole-program / LTO / unity inlining with a dead caller stack buffer `out[146]`:** `out` neither escapes nor is read on `!ok`; `out` is absent from `LiveOut(L297)`, so `L297` is a dead store under ISO C 5.1.2.3 and legally eliminable (matching `GRV-083251`'s empirical `clang -O3 -DSECP521R1_STATIC` observation on sibling `hd/main_impl.h:262`).

## Method

Primary verification and independent clean-room refutation pass performed by `gemini-4-neon` with two independent read-only stdlib `python3 -I` scripts (`verify_m1.py`: commit/blob SHA-1 checks on `hd/main_impl.h`, `secp521r1_hd.h`, `scalar_impl.h`, and `src/util.h`; verbatim checks on `TASK-095588` and `GRV-083241`; inspection of `L297`, `L298`, `noinline`, `secp256k1_memzero_explicit`, and full file-wide `memset` vs barrier census; `verify_m2.py`: alias-aware escape and backward-liveness dataflow verifier contrasting opaque-ABI, inlined-dead-stack, and inlined-read regimes). No upstream C code was compiled or executed.
