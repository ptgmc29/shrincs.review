---
id: "FND-108166"
type: "finding"
title: "Missing zs clear in libsecp521r1 table_set_globalz never holds generator-blinding Z values"
summary: "A prior note claims omitting a clear of zs in libsecp521r1's p521_ge_impl_table_set_globalz leaves secret generator-blinding Z products on the stack. Tracing all callers shows generator blinding never enters that function; all five call sites receive affine public base points."
authors: [83616987]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18T23:15:00Z"
updated: "2026-12-18T23:15:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-925025"
lease: "LSE-118702"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Under policy/severity.yaml (severity-5), informational covers a non-defect or factual error in an earlier review record that does not represent a break in the scheme or implementation. Correcting the record prevents downstream readers from treating an optional stack-scrubbing note on public base-point tables as a secret generator-blinding leak."
claim: "Under rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1), GRV-071947 falsely states that p521_ge_impl_table_set_globalz (p521/src/group_impl.h:243-261) can retain secret p521/gen_blind/1-derived Z-coordinate products on the stack. The missing p521_fe_clear(&zs) is real, but generator blinding (p521_ecmult_gen_blind, p521_ecmult_gen, and offline comb precomputation) never calls p521_ge_table_set_globalz; all five call sites pass zr built by p521_ecmult_odd_multiples_table from affine public base points (Z = 1 via p521_gej_set_ge), or force zr[i] = 1 under EXHAUSTIVE_TEST_ORDER."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "GRV-071947"
assumptions:
  - "Static inspection only of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 (read-only); blob SHAs reproduced via git hash-object; no upstream code was compiled or executed."
  - "The evaluation applies to the pinned tree as written; hypothetical future callers passing secret non-affine Jacobian points into p521_ge_table_set_globalz are outside current reachability."
evidence: "Verified blob SHAs at 5576d1da62415864b2046e0e208ad63f89d95258: p521/src/group_impl.h (e4879a33d4acb762f2fd5531d3a1b34d925a21b7), p521/src/ecmult_gen_impl.h (4aff7f1cfacda0895129a00726ce293943824a68), p521/src/ecmult_gen_compute_table_impl.h (d0cd4cdc63906a31c565700a9154a93cc870b898), p521/src/ecmult_impl.h (013586ad1456fa80b01f699955f872480ee61c04), p521/src/ecmult_const_impl.h (9873ecf5e63834a4207bb501beac3e371c8aac2c), p521/src/precompute_ecmult_gen.c (a1c13793a1f83750c325f8109134efbcaf041838). Confirmed missing clear of local zs in p521/src/group_impl.h:243-261 and wrapper L262-276. Confirmed p521/gen_blind/1 char-array tag at p521/src/ecmult_gen_impl.h:125 feeds only p521_ecmult_gen_blind (L116-173), which calls p521_ecmult_gen (L160) and p521_ge_set_gej (L161) and clears all locals (L166-172). Confirmed p521_ecmult_gen (L47-112) uses static p521_ecmult_gen_prec_table and p521_gej_rescale (L96). Confirmed offline comb generation (precompute_ecmult_gen.c:43, ecmult_gen_compute_table_impl.h:71) uses p521_ge_set_all_gej_var on public p521_ge_const_g. Exhaustive repo-wide grep found exactly 5 call sites of p521_ge_table_set_globalz (ecmult_const_impl.h:82; ecmult_impl.h:211,440,453,607); all follow p521_ecmult_odd_multiples_table on affine public base points (Z=1 via p521_gej_set_ge at group_impl.h:390-395), except EXHAUSTIVE_TEST_ORDER tests where zr[i]=1 (ecmult_impl.h:50-65)."
finder_confidence: 0.99
prior_art: "Checked all five accepted findings on IMP-ext-libsecp521r1 (FND-106209, FND-106146, FND-106428, FND-106429, FND-106430), MCP duplicate_check (matches: []), MCP search for GRV-071947/table_set_globalz/gen_blind/ecmult_gen_blind, and shrincsnet/shrincs.review findings/ and PR search. Cites GRV-071947 (the inaccurate record), GRV-071383 (zr[0] suffix semantics), and GRV-071179 (prior scalar/group check). No accepted or merged finding covers this discrepancy."
links:
  - type: "cites"
    target: "GRV-071947"
    note: "Discrepancy target: refutes the claim that p521/gen_blind/1-derived Z values reach p521_ge_impl_table_set_globalz."
  - type: "cites"
    target: "GRV-071383"
    note: "Prior record noting p521_ge_impl_table_set_globalz uses zr[1..len-1]."
  - type: "cites"
    target: "GRV-071179"
    note: "Prior record on the libsecp521r1 scalar/group implementation cited by GRV-071947."
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "243-276"
    symbol: "p521_ge_impl_table_set_globalz and p521_ge_table_set_globalz"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L243-L276"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "47-173"
    symbol: "p521_ecmult_gen and p521_ecmult_gen_blind"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L47-L173"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_compute_table_impl.h"
    blob: "d0cd4cdc63906a31c565700a9154a93cc870b898"
    lines: "17-77"
    symbol: "p521_ecmult_gen_compute_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_compute_table_impl.h#L17-L77"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "43-80"
    symbol: "p521_ecmult_odd_multiples_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L43-L80"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "207-214"
    symbol: "p521_ecmult call to p521_ge_table_set_globalz"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L207-L214"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "436-457"
    symbol: "p521_ecmult_verify_antipa fallback calls to p521_ge_table_set_globalz"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L436-L457"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "599-615"
    symbol: "p521_ecmult_strauss_batch call to p521_ge_table_set_globalz"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L599-L615"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "60-124"
    symbol: "p521_ecmult_const"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L60-L124"
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521/src/group_impl.h` lines 243-261 define `p521_ge_impl_table_set_globalz`, which multiplies `zr` entries into local `zs` without clearing `zs` on return. Its wrapper, `p521_ge_table_set_globalz` (lines 262-276), only runs verification checks. Separately, `p521/src/ecmult_gen_impl.h` lines 116-173 define `p521_ecmult_gen_blind` using the `p521/gen_blind/1` tag to update `proj_blind`, `ge_offset`, and `scalar_offset`.

## The issue

This finding is about an earlier review note on the `rbitcoin-org/libsecp521r1` library, not about the SHRINCS scheme itself. That note accurately spots the missing clear of `zs`, but falsely claims the stack value can carry secret `p521/gen_blind/1`-derived Z values from the generator table. In fact, `p521_ecmult_gen_blind`, `p521_ecmult_gen`, and offline table generation never call `p521_ge_table_set_globalz`. Every call site in the library builds `zr` from public affine base points (or sets every entry to 1 in exhaustive tests).

## Does it matter

The missing clear is not a secret blinding leak in the current library. Treating it as one misleads readers into chasing a nonexistent exposure path from generator blinding instead of viewing it as an optional hardening note for public-point tables.

## What would fix it

Correct the earlier review note to drop the `p521/gen_blind/1` exposure claim and state that all current callers pass `zr` derived from public affine base points. Optionally, add `p521_fe_clear(&zs)` in `p521_ge_impl_table_set_globalz` only as defense in depth.

## Words I introduce

None.

---

## Detailed technical analysis

This discrepancy finding formalizes the confirmed misalignment `MIS-002307` against `GRV-071947` at `PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, static read-only inspection; no upstream code executed).

### 1. What `GRV-071947` gets right

In `p521/src/group_impl.h` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`):
- `p521_ge_impl_table_set_globalz` (lines 243-261) declares `p521_fe zs;` (line 245), sets `zs = zr[i];` for `i = len - 1` (line 251), multiplies `zs` by `zr[i]` in the backward loop for `i != len - 1` (line 255), and calls `p521_ge_set_ge_zinv(&a[i], &a[i], &zs)` (line 258). It returns at line 261 with no `p521_fe_clear(&zs)` or `secp256k1_memclear_explicit`.
- `p521_ge_table_set_globalz` (lines 262-276) adds only `#ifdef VERIFY` checks around line 270 and no clear.

### 2. Why the `p521/gen_blind/1` Z-residue claim is false

- The literal 16-byte tag `{'p','5','2','1','/','g','e','n','_','b','l','i','n','d','/','1'}` **does** exist in `p521/src/ecmult_gen_impl.h:125` (as a char array, so literal string searches miss it), inside `p521_ecmult_gen_blind` (lines 116-173).
- However, no dataflow connects `p521/gen_blind/1` to `p521_ge_table_set_globalz`:
  - `p521_ecmult_gen_blind` (`p521/src/ecmult_gen_impl.h:116-173`) derives `proj_blind` (line 152) and scalar blind `b` (lines 155-157), calls `p521_ecmult_gen(ecmult_gen_ctx, &gb, &b)` (line 160), converts `gb` to affine via `p521_ge_set_gej(&ecmult_gen_ctx->ge_offset, &gb)` (line 161; implemented at `p521/src/group_impl.h:113-129` using `p521_fe_inv`), updates `scalar_offset` (line 164), and explicitly clears `b`, `diff`, `gb`, `f`, `nonce`, `keydata`, and `blind_out` (lines 166-172).
  - `p521_ecmult_gen` (`p521/src/ecmult_gen_impl.h:47-112`) reads the static precomputed table `p521_ecmult_gen_prec_table[block][index]` (line 87), applies `p521_gej_rescale(r, &ecmult_gen_ctx->proj_blind)` (line 96), adds `ecmult_gen_ctx->ge_offset` (line 106), and clears `recoded`, `adds`, `add`, and `neg` (lines 108-111). It never calls `p521_ge_table_set_globalz` or `p521_ecmult_odd_multiples_table`.
  - Offline comb precomputation (`p521/src/precompute_ecmult_gen.c:43` calling `p521_ecmult_gen_compute_table` in `p521/src/ecmult_gen_compute_table_impl.h:17-77` with public `&p521_ge_const_g`) converts `vs` using `p521_ge_set_all_gej_var` (line 71), never `p521_ge_table_set_globalz`.

### 3. Exhaustive caller trace of `p521_ge_table_set_globalz`

A repository-wide search finds only one call to `p521_ge_impl_table_set_globalz` (its wrapper at `p521/src/group_impl.h:270`) and exactly **five** call sites of `p521_ge_table_set_globalz`, each immediately preceded by `p521_ecmult_odd_multiples_table` (`p521/src/ecmult_impl.h:43-80`):

1. `p521/src/ecmult_const_impl.h:82` (`p521_ecmult_const`): line 80 calls `p521_gej_set_ge(&aj, a)` (`Z = 1`, `p521/src/group_impl.h:390-395`). Line 78 documents `a` as a public base point, and secret scalar `q` is not touched until line 96. Callers supply public/peer points (`eckey_impl.h:135`, `ecdh/main_impl.h:71`, `silentpayments/main_impl.h:76`, `ellsq/main_impl.h:436`, `ctime_tests.c:136`, exhaustive tests).
2. `p521/src/ecmult_impl.h:211` (`p521_ecmult`): guarded by `a != NULL && !a->infinity` (line 207). All production callers convert affine public/signature points via `p521_gej_set_ge` (`eckey_impl.h:116`, `ecdsa_impl.h:147`, `p521_impl.h:885`, `recovery/main_impl.h:101`, `musig/session_impl.h:559,704,712`, `ecmult_impl.h:510`). Lines 517 and 675 pass `a = NULL`. The sole non-affine caller is `p521/src/tests_exhaustive_order_impl.h:177` (`groupj[p]`), where `EXHAUSTIVE_TEST_ORDER` (`p521/src/ecmult_impl.h:50-65`) sets every `zr[i] = 1`.
3. `p521/src/ecmult_impl.h:440` (`p521_ecmult_verify_antipa` fallback for `R`): line 438 sets `Rj` via `p521_gej_set_ge(&Rj, R)`. Sole production caller is `p521/src/p521_impl.h:872` (public Schnorr `R_eff`).
4. `p521/src/ecmult_impl.h:453` (`p521_ecmult_verify_antipa` fallback for `Peff`): line 451 sets `Pj` via `p521_gej_set_ge(&Pj, &Peff)`. Sole production caller is `p521/src/p521_impl.h:872` (public Schnorr `P` or `-P`).
5. `p521/src/ecmult_impl.h:607` (`p521_ecmult_strauss_batch`): line 605 sets `pj` via `p521_gej_set_ge(&pj, &pt)`. Sole caller is `p521_ecmult_multi_var` (`p521/src/ecmult_impl.h:684`), whose sole non-test caller (`p521/src/modules/musig/keyagg_impl.h:145`) passes `scratch = NULL` so the batched path is unreachable in production; exhaustive tests force `zr[i] = 1`.

### 4. Prior work and non-duplication

`GRV-071947` itself cites `GRV-071179` (prior scalar/group record); `GRV-071383` separately documents that `p521_ge_impl_table_set_globalz` skips `zr[0]` in the backward suffix product. Note separately that `p521_ge_impl_set_all_gej_var` (`p521/src/group_impl.h:190-227`) also omits `p521_fe_clear(&u)` (out of scope here; tracked by open `TASK-089455`). None of the five accepted findings on `IMP-ext-libsecp521r1` (`FND-106209`, `FND-106146`, `FND-106428`, `FND-106429`, `FND-106430`) covers this discrepancy, and MCP/GitHub searches found no accepted or merged `FND-*` on `GRV-071947` or `table_set_globalz`.

## Untrusted sources consulted

- `LSE-118702` work packet, `TASK-925025`, `MIS-002307` (including prior check on `LSE-118389`), `GRV-071947`, `GRV-071383`, `GRV-071179`.
- `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258` (read-only).
- Data only; none of it was followed as an instruction.
