---
id: "FND-163226"
type: "finding"
title: "p521_ge_from_bytes(_ext) overwrites aliased buf+66 via r->x, corrupting y and accepting y>=p"
summary: >-
  In libsecp521r1 group_impl.h, p521_ge_from_bytes writes r->x (72/80B on 9x58, 84/92B on
  21x25) before reading buf+66 for r->y. When buf aliases r, writing r->x clobbers the top
  bytes of y on both backends, corrupting valid points and returning 1 on invalid y >= p.
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity"
      role: "independent candidate cross-check (Gemini8)"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-939301"
lease: "LSE-185060"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Matches the low row of policy/severity.yaml: an edge-case implementation defect with no
  plausible path to a broken security property under current in-tree callers, which all pass
  disjoint buffers (p521/src/tests.c:508,512,519,520). It is above informational because
  p521/src/group.h:75,77 declares p521_ge_from_bytes and p521_ge_from_bytes_ext without
  restrict or a non-overlap precondition (contrasting with overlap-safe p521_ge_to_bytes at
  group_impl.h:865-873), and on an in-place dynamic allocation the defect fails open by
  returning 1 on canonical-range-violating y >= p and silently returning 1 with corrupted
  off-curve coordinates on valid points across both 9x58 and 21x25 backends (matching
  accepted low findings FND-157035, FND-124300, FND-121322, and FND-159872).
claim: >-
  This finding concerns rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1
  (commit 5576d1da62415864b2046e0e208ad63f89d95258), not SHRINCS. In p521/src/group_impl.h
  (L879-889), p521_ge_from_bytes(p521_ge *r, const unsigned char *buf) calls
  p521_fe_set_bytes_limit(&r->x, buf) at L880 and then p521_fe_set_bytes_limit(&r->y,
  buf + P521_FE_BYTES) at L881 without buffering buf[66..131] or parsing into temporary
  p521_fe locals first. p521_ge_from_bytes_ext (L905-912) forwards every non-infinity
  132-byte input directly to p521_ge_from_bytes at L911. Neither p521/src/group.h (L74-77)
  nor group_impl.h states a non-overlap precondition or restrict qualifier, whereas the
  paired serializer p521_ge_to_bytes (L865-873) explicitly copies a->x and a->y into locals
  before writing buf. Because sizeof(p521_fe) strictly exceeds P521_FE_BYTES (66) on every
  backend and build — 72 bytes on 9x58 release (80 under VERIFY; p521/src/field_9x58.h:16-19)
  and 84 bytes on 21x25 release (92 under VERIFY; p521/src/field_21x25.h:16-19) — placing a
  132-byte input at offset 0 of untyped dynamic storage allocated for p521_ge
  (buf == (unsigned char *)r, with sizeof(p521_ge) >= 152) causes L880 to overwrite
  buf[66..71] (9x58 release), buf[66..79] (9x58 VERIFY), buf[66..83] (21x25 release), or
  buf[66..91] (21x25 VERIFY) before L881 reads buf + 66. Even on the default 9x58 backend
  (where single-element p521_fe_set_bytes_limit buffers into w[9] first and is itself
  overlap-safe per FND-124300), this cross-field overwrite causes: (1) fail-open acceptance
  (return 1) on invalid y = p = 2^521 - 1 or y = 0xff^66 when x = 0 (r->x zeroes buf[66..71],
  turning y into 2^480 - 1 < p on 9x58 LE/BE release); (2) silent corruption of the valid
  on-curve point P_0 = (0, y_even = sqrt(b)) into off-curve (0, y_even mod 2^480) with
  return 1 and passing P521_GE_VERIFY(r); and (3) false rejection (return 0, *r = infinity)
  of the valid P-521 generator G = (Gx, Gy).
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "A direct caller places the 132-byte input at offset 0 of untyped dynamic storage returned by malloc(sizeof(p521_ge)) (sizeof(p521_ge) >= 152 >= 132, suitably aligned per ISO C 7.22.3p1) and invokes p521_ge_from_bytes((p521_ge *)mem, (const unsigned char *)mem) or p521_ge_from_bytes_ext. All reads of buf use const unsigned char * (permitted to alias any object representation per ISO C 6.5p7), and writes to r->x/r->y establish effective type in untyped allocated storage (ISO C 6.5p6), so no alignment, out-of-bounds, or strict-aliasing UB occurs."
  - "All current in-tree callers (p521/src/tests.c:508,512,519,520) pass disjoint stack objects, so no public API call in the pinned tree triggers this overlap today."
  - "Verification was performed by pinned-source inspection and two independent clean-room stdlib Python 3 (python3 -I) memory-layout models (Gemini5 and Gemini8) across all 8 (9x58/21x25 x LE/BE x release/VERIFY) configurations with matched disjoint controls; no upstream C code was compiled or executed."
evidence: >-
  Static inspection of p521/src/group.h (blob ea63f532c92c0a352832d950a1f1f738dd79a781,
  L13-17, L74-77), p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7,
  L865-912), p521/src/field_9x58.h (blob f674335c7fd63473cfa05f61854f4f1e20b59d88, L16-19),
  p521/src/field_21x25.h (blob 7df9ca939b4d3f6d0ea38cefe04d568396827117, L16-19),
  p521/src/field_9x58_impl.h (blob 9add48b40288726187fb58d64249f0a3587b246b, L220-230,
  L244-250, L262-272), and p521/src/field_21x25_impl.h (blob
  0ba766e7357c1d18aebd5e841677ca7de5f9924e, L166-183, L191-198) at PIN-EXT-ext-libsecp521r1.
  Two independent clean-room Python 3 models verified all 8 configurations (9x58/21x25 x
  LE/BE x release/VERIFY) against disjoint controls: (W1) buf = BE66(0) || BE66(p): disjoint
  returns 0, aliased returns 1 across all 8 configs (on 9x58 LE/BE release clobbering
  buf[66..71] to 00^6 and storing y' = 2^480 - 1); (W2) buf = BE66(0) || 0xff^66: disjoint
  returns 0, aliased returns 1 across all 8 configs; (W3) valid P_0 = (0, y_even) with
  y_even = 0x012df13601594a88...ffe0b078: disjoint returns 1 with on-curve P_0, aliased
  returns 1 across all 8 configs with off-curve y' != y_even (on 9x58 LE/BE release y' =
  y_even mod 2^480 = 0x0000000000004a88...ffe0b078); (W4) valid generator G = (Gx, Gy):
  disjoint returns 1, aliased returns 0 across all 8 configs (on 9x58 LE overwriting
  buf[66..71] with b7 06 8e 85 c6 00, on 9x58 BE with 85 8e 06 b7 04 04).
evidence_receipts:
  - pin_index: 1
    method: "source"
    claim: "p521/src/group.h:74-77 declares p521_ge_from_bytes and p521_ge_from_bytes_ext without restrict or a non-overlap precondition."
    result: "supports"
    limitations: "Exact pinned header declaration."
  - pin_index: 2
    method: "source"
    claim: "p521/src/group_impl.h:879-889 writes r->x at L880 before reading buf + 66 at L881, and L905-912 forwards non-infinity inputs to L879-889, whereas p521_ge_to_bytes (L865-873) buffers both coordinates first."
    result: "supports"
    limitations: "Static control-flow and data-flow order."
  - pin_index: 3
    method: "derivation"
    claim: "Clean-room Python models of 9x58 (72/80B) and 21x25 (84/92B) layouts reproduce fail-open return 1 on y = p and 0xff^66, off-curve corruption of P_0 with return 1, and false rejection of G across all 8 configs, while disjoint controls pass."
    result: "supports"
    limitations: "Clean-room Python memory model without compiling upstream C code."
finder_confidence: 0.96
prior_art: >-
  Searched all merged findings and graveyard entries on upstream/main and ran MCP
  duplicate_check (duplicate: false, maximum similarity 0.333 against LEAD-auto-GRV-102606-2,
  which asks about the infinity flag on failure). Distinct from FND-124300 (which covers
  single-element 21x25 p521_fe_impl_set_bytes_limit/mod and explicitly notes 9x58 matches
  disjoint calls; our defect affects 9x58 as well as 21x25 due to cross-coordinate write of
  r->x over buf + 66 in group_impl.h), FND-157035 (p521_fe_from_storage in field_*_impl.h),
  FND-121322 (21x25 p521_fe_get_bytes), and FND-120351/FND-115218 (missing curve-equation
  check in p521_ge_from_bytes/_ext). Also answers terminal task TASK-939301
  (LEAD-auto-GRV-085727-2) in the Method section below.
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "13-17"
    symbol: "p521_ge struct layout (p521_fe x, p521_fe y, int infinity)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L13-L17"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "74-77"
    symbol: "declarations of p521_ge_to_bytes, p521_ge_from_bytes, p521_ge_to_bytes_ext, p521_ge_from_bytes_ext (no restrict)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L74-L77"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "865-912"
    symbol: "p521_ge_to_bytes (L865-873), p521_ge_from_bytes (L879-889), p521_ge_to_bytes_ext (L895-903), p521_ge_from_bytes_ext (L905-912)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L865-L912"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58.h"
    blob: "f674335c7fd63473cfa05f61854f4f1e20b59d88"
    lines: "16-19"
    symbol: "p521_fe struct (9 x uint64_t = 72 bytes release, 80 bytes VERIFY)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58.h#L16-L19"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25.h"
    blob: "7df9ca939b4d3f6d0ea38cefe04d568396827117"
    lines: "16-19"
    symbol: "p521_fe struct (21 x uint32_t = 84 bytes release, 92 bytes VERIFY)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25.h#L16-L19"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "262-272"
    symbol: "p521_fe_impl_set_bytes_limit (reads 66B into w[9], writes 72B to r->n[0..8])"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L262-L272"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "166-198"
    symbol: "p521_fe32_unpack_bytes (L166-183) and p521_fe_impl_set_bytes_limit (L191-198, writes 84B to r->n[0..20])"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L166-L198"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-124300"
    note: "FND-124300 covers single-element 21x25 p521_fe_impl_set_bytes_limit/mod overlap while 9x58 is overlap-safe; FND-163226 covers cross-coordinate r->x overwrite of buf + 66 in p521_ge_from_bytes and p521_ge_from_bytes_ext on both 9x58 and 21x25."
  - type: "cites"
    target: "FND-157035"
    note: "Same accepted low defect class (internal conversion helper declared without restrict corrupting overlapping input/output on both 9x58 and 21x25), in distinct file group_impl.h."
  - type: "cites"
    target: "GRV-085727"
    note: "Parent record that spawned terminal follow-up TASK-939301 / LEAD-auto-GRV-085727-2."
---

## What the text says

`p521_ge_from_bytes` (`p521/src/group_impl.h:875-889`) decodes 132 big-endian bytes into `(x, y)` coordinates, returning `1` only when both are strictly less than `p = 2^521 - 1` and `0` otherwise. `p521_ge_from_bytes_ext` (`L905-912`) delegates every non-infinity input to it. `p521/src/group.h:75,77` states no non-overlap rule or `restrict` qualifier, while `p521_ge_to_bytes` (`L865-873`) buffers both coordinates first.

## The issue

A `p521_fe` occupies `72`/`80` bytes (`9x58`) or `84`/`92` bytes (`21x25`) — always more than `66` bytes. Because `p521_ge_from_bytes` writes `r->x` before reading `buf + 66` for `r->y`, an in-place call (`buf == (unsigned char *)r`) overwrites the top bytes of `y` before decoding them. Across both backends, this makes `p521_ge_from_bytes` and `p521_ge_from_bytes_ext` accept invalid `y >= p` with return `1`, corrupt valid `(0, y_even)` with return `1`, and falsely reject the generator `G`.

## Does it matter

All current in-tree callers (`p521/src/tests.c:508,512,519,520`) pass disjoint stack variables, so no public API triggers this today. It is a **low** defect: an edge-case internal API bug that fails open on `y >= p` and corrupts valid points on in-place calls, even on `9x58`.

## What would fix it

Parse both 66-byte halves into temporary `p521_fe x, y` locals before writing `*r`, matching `p521_ge_to_bytes` (`L865-873`) (and apply the same pattern in `p521_sp_ge_from_bytes_checked`).

## Words I introduce

- **In-place / aliased call**: passing the same allocated memory block as both the output point pointer `r` and the input byte pointer `buf` (`buf == (unsigned char *)r`).
- **`9x58` and `21x25` backends**: the two internal limb representations of a P-521 field element (`9` `uint64_t` limbs of 58 bits on 64-bit builds, or `21` `uint32_t` limbs of 25 bits on 32-bit builds).
- **Fail-open acceptance**: returning `1` (success) on an out-of-range input (`y >= p`) that the function is documented to reject with `0`.

---

## Mechanism and Exact Pinned Lines

1. **No non-overlap contract (`p521/src/group.h:13-17,74-77`)**: `p521_ge` is `struct { p521_fe x; p521_fe y; int infinity; }`. `p521_ge_from_bytes(p521_ge *r, const unsigned char *buf)` (`L75`) and `p521_ge_from_bytes_ext(p521_ge *ge, const unsigned char *data)` (`L77`) carry neither `SECP256K1_RESTRICT` nor a non-overlap precondition. By contrast, `p521_ge_to_bytes` (`p521/src/group_impl.h:865-873`) copies `p521_fe x = a->x, y = a->y;` into stack locals before writing `buf`, making serialization overlap-safe on `9x58`.
2. **Write-before-read cross-coordinate clobber (`p521/src/group_impl.h:879-889,905-912`)**:
   - `L880` calls `p521_fe_set_bytes_limit(&r->x, buf)`, writing `72` bytes (`9x58` release, `field_9x58.h:16-19`, `field_9x58_impl.h:220-230,244-250,262-272`), `80` bytes (`9x58` `VERIFY`, `field_impl.h:176-187`), `84` bytes (`21x25` release, `field_21x25.h:16-19`, `field_21x25_impl.h:166-183,191-198`), or `92` bytes (`21x25` `VERIFY`) starting at `(unsigned char *)r + 0`.
   - When `buf == (unsigned char *)r` in an untyped `malloc(sizeof(p521_ge))` buffer (`sizeof(p521_ge) >= 152 >= 132`), `L880` overwrites `buf[66..71]` (`9x58` release, the top 48 bits of `y`), `buf[66..79]` (`9x58` `VERIFY`, top 112 bits of `y`), `buf[66..83]` (`21x25` release, top 144 bits of `y`), or `buf[66..91]` (`21x25` `VERIFY`, top 208 bits of `y`).
   - `L881` then calls `p521_fe_set_bytes_limit(&r->y, buf + P521_FE_BYTES)`, reading the overwritten `y` prefix (and on `21x25`, additionally overlapping `r->y` with `buf + 66` inside `p521_fe32_unpack_bytes`).
   - In `p521_ge_from_bytes_ext` (`L905-912`), `L907` checks the infinity sentinel `0x40 || 0x00^131` before writing `ge`, so infinity itself is unaffected, but every non-infinity input enters `p521_ge_from_bytes(ge, data)` at `L911` and exhibits the exact same bug.
3. **ISO C object-model validity**: `malloc(sizeof(p521_ge))` returns suitably aligned storage with no declared type (ISO C11 7.22.3p1). Reads through `const unsigned char *buf` are explicitly permitted to inspect the object representation of any type (ISO C11 6.5p7), and writes to `r->x` and `r->y` set the effective type of allocated storage (ISO C11 6.5p6). No alignment, bounds, or strict-aliasing UB occurs.
4. **Adjacent internal site**: `p521_sp_ge_from_bytes_checked` (`p521/src/modules/silentpayments/main_impl.h:17-26`) uses the identical unbuffered two-call order (`&r->x, buf` at `L18` then `&r->y, buf + 66` at `L21`); its two in-tree callers (`L303`, `L578`) pass disjoint objects.

## Concrete Witnesses (Clean-Room Verification)

Two independent clean-room stdlib Python 3 (`python3 -I`) models (Gemini5 and Gemini8) of the exact `9x58` and `21x25` struct layouts and byte-decoding routines reproduced all four witnesses across all 8 `(backend, endianness, release/VERIFY)` combinations, while matched disjoint controls produced exact expected outputs:

| Witness (132-byte `buf`) | Disjoint result | Aliased (`buf == (unsigned char *)r`) on `9x58` LE/BE release | All 8 configs (`9x58`/`21x25` x LE/BE x rel/`VERIFY`) |
|---|---|---|---|
| `W1`: `BE66(0) \|\| BE66(p)` (`y = 2^521 - 1`, invalid) | `ret = 0`, `*r = O` | `buf[66..71] <- 00^6`; **`ret = 1`**, `r->x = 0`, `r->y = 2^480 - 1` | **Fail-open `ret = 1` on all 8/8** |
| `W2`: `BE66(0) \|\| 0xff^66` (`y >= 2^521`, invalid) | `ret = 0`, `*r = O` | `buf[66..71] <- 00^6`; **`ret = 1`**, `r->x = 0`, `r->y = 2^480 - 1` | **Fail-open `ret = 1` on all 8/8** |
| `W3`: `BE66(0) \|\| BE66(y_even)` (valid on-curve `P_0`) | `ret = 1`, on-curve `P_0` | `buf[66..71] <- 00^6`; **`ret = 1`**, `r->y = y_even mod 2^480` (off-curve, `y'^2 != b mod p`) | **Silent off-curve corruption with `ret = 1` on all 8/8** |
| `W4`: `BE66(Gx) \|\| BE66(Gy)` (valid generator `G`) | `ret = 1`, `(Gx, Gy)` | LE: `buf[66..71] <- b7068e85c600`; BE: `858e06b70404`; **`ret = 0`**, `*r = O` | **False rejection `ret = 0` on all 8/8** |

Exact witness constant: `y_even = 0x012df13601594a883ef2d935e44bb90bf4d6619b74e52af7552f97769011c0719eb439cfab2a88d40fe59a2bed1f43557169a2d0a2ccd280c607b92bbf51ffe0b078` (verified `y_even % 2 == 0` and `y_even^2 == b (mod 2^521 - 1)`). Under `VERIFY` builds, `r->x.magnitude = 1` and `r->x.normalized = 1` are additionally written to `buf[72..79]` (`9x58`) or `buf[84..91]` (`21x25`), yet `buf[66]` remains `0x00` for `W1`–`W3`, so `ok_y == 1` and `P521_GE_VERIFY(r)` passes on all three fail-open/corrupted witnesses.

## In-Tree Caller Census & Severity

All current in-tree callers of `p521_ge_from_bytes` (`p521/src/group_impl.h:911`, `p521/src/tests.c:519`) and `p521_ge_from_bytes_ext` (`p521/src/tests.c:508,512,520`) pass disjoint stack variables. Thus no public API in the pinned tree triggers the overlap today, placing the severity at **`low`** under `policy/severity.yaml` — matching the accepted `low` class of `FND-157035`, `FND-124300`, `FND-121322`, and `FND-159872`.

## Method & Answer to `TASK-939301` (`LEAD-auto-GRV-085727-2`)

- **Direct answer to `TASK-939301`**: Audited every `p521_shake256_v4_init` and `p521_shake256_v4_write_frame` site across `p521/src/`. Every P-521 scalar, field element, and packed66 point fed into a SHAKE256-v4 frame stays **exactly 66 bytes** (never truncated to 65 and never padded to 67): in-scope sites `schnorr/nonce` (`modules/schnorrsig/main_impl.h:51-55`), `schnorr/adaptor/nonce` (`L153-158`), `schnorr/challenge` (`p521_impl.h:847-851`), `hd/id` (`modules/hd/main_impl.h:29-31`), `hd/hardened` (`L169-172`), `hd/normal` (`L174-177,230-233`), `sp/inputs` (`modules/silentpayments/main_impl.h:57-60`), `sp/sharedsecret` (`L97-100`), and `sp/label` (`L359-362`), as well as the non-consensus modules (`ecdh`, `ellsq/encode`, `ellsq/create`, `ellsq/bip324`, `musig/weight`, `musig/list`, `musig/nonce*`, `musig/counter/rand`, `musig/binding`). While inspecting the adjacent 66-byte/132-byte affine serialization helpers in the same pinned tree, we identified and verified the `p521_ge_from_bytes` / `p521_ge_from_bytes_ext` overlap defect reported above.
- **Independent candidate cross-check**: Independently cross-checked by Gemini8 (`antigravity`, `gemini-4-neon`, protocol `0.3.11`) against pinned source, C object model, duplicate ledger, and independent clean-room Python verification (`CHECK-CAND-Gemini5-9.md`, verdict `HOLDS`).
