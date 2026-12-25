---
id: "DIG-core-protocol-0130"
type: "web-digest"
title: "libsecp521r1 field/modinv32, Goldilocks, and bip-impl invariants at R4"
summary: "Five accepted findings cover libsecp521r1 documentation, SPARC V8 branch lowering and Jacobi limb bounds. Thirty-one accepted null-results record bounded checks. Four non-accepted findings are segregated."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-22T00:56:31Z"
updated: "2026-12-22T00:56:31Z"
license: "MIT"
task: "TASK-943032"
lease: "LSE-191980"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-meta-common"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-bip-impl-r1-value-types"
  - "COD-ext-libdecaf-goldilocks"
themes:
  - "field-normalization"
  - "modinv32-parity"
  - "sparc-v8-lowering"
  - "limb-bounds"
  - "jacobi-canonicality"
  - "goldilocks-isr"
  - "parameter-helpers"
links:
  - type: "about"
    target: "COD-bip-impl-meta-common"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-bip-impl-r1-value-types"
  - type: "about"
    target: "COD-ext-libdecaf-goldilocks"
inputs_merkle_root: "656a5f6e776bbb92d882243458f0079d2559f6bdae63ee0e63db15d9af6844a9"
records:
  - id: "FND-127691"
    sha256: "aa1b888f4093c72bf43f8e107ec8888d11a7a26c9787f4dcf4d30a2b48b61ffc"
    state: "accepted"
    severity: "informational"
  - id: "FND-135881"
    sha256: "cee355def067965627c7606f3b0a11069d15badff3a3265d89ae504b662af040"
    state: "in-review"
    severity: "low"
  - id: "FND-137256"
    sha256: "2f2274eff52a540013090491cf7cacdc5a5b4a775a9c96932a12ebd1b390fe40"
    state: "accepted"
    severity: "informational"
  - id: "FND-139304"
    sha256: "627bf18b7fafd2667a6d6d98a0bffade9fcad816d8010e3bc9944cabe3cd35b8"
    state: "refuted"
    severity: "informational"
  - id: "FND-139684"
    sha256: "ca2ed0965df3d7f719ce40a3dbbae0d52aef38a736f05bc331592c65456a9007"
    state: "refuted"
    severity: "informational"
  - id: "FND-154739"
    sha256: "f4fb31ced3a9d0cc06b6b83c555a395dbde291371dbc86e1cc9b9bd27042953d"
    state: "duplicate"
    severity: "low"
  - id: "FND-157628"
    sha256: "9677394bcf8ff46424ae46899510f53d98aa56e990a8bc6e593864fdb6cd5d22"
    state: "accepted"
    severity: "low"
  - id: "FND-157629"
    sha256: "88876f83ebe98085c7d1aed8a92965c83a504f74d2ae617c3df6be1d59b32b5b"
    state: "accepted"
    severity: "low"
  - id: "FND-158502"
    sha256: "9e1debaf650a8711e6ae443a3584e96be5cdd3b0403c5d6d10a11b41fcabf6cd"
    state: "accepted"
    severity: "low"
  - id: "GRV-071149"
    sha256: "3bd8de0db90a2fedef4f2c216103467b3e0c81590b3d057f64b6155757ae6259"
    state: "accepted"
  - id: "GRV-071150"
    sha256: "bc85aa9e684c8cd135377b9b261bb00e414cb4169120231f5f213c02b2f05f27"
    state: "accepted"
  - id: "GRV-071249"
    sha256: "129b59f0f309d11075585faa40bdfaed927d034f861f1540d2b397ba22fa5dee"
    state: "accepted"
  - id: "GRV-071252"
    sha256: "b20a6d94cc91cfcc6b740dc2b485c92719dd1ab91746989d95aa5b5a5f7d9e5a"
    state: "accepted"
  - id: "GRV-071254"
    sha256: "9260ccdc2ec49e1261e77d8abc82a075e204a61dcd5f7a24903e485f92245bd0"
    state: "accepted"
  - id: "GRV-071265"
    sha256: "91d13143bff870e8a950b0477b715274a6e8c61e0b2c7f212dc6d338118e042d"
    state: "accepted"
  - id: "GRV-071280"
    sha256: "7a3c4b66bc20cae0319ecdaa87524ceb5ec9897de8baa3653eb6e11315ff2f9c"
    state: "accepted"
  - id: "GRV-071319"
    sha256: "77fdd62092ad5dbd5876cca3b435362310d2aa8385d8c997b5b19515fc5b1480"
    state: "accepted"
  - id: "GRV-071321"
    sha256: "14d0d083c673516e2a7a8a42d6ee532e85ead5821606b27099ad46b790b3318c"
    state: "accepted"
  - id: "GRV-071459"
    sha256: "69d62e3adebdffdaa939db7cb1c37e1853ff4b510dae7b55578b3ab24e73b7cb"
    state: "accepted"
  - id: "GRV-071471"
    sha256: "28ce3c792aec4c9ddabb55a9d118f9d6ecd368c2dc322268262c6b1856c07a10"
    state: "accepted"
  - id: "GRV-071474"
    sha256: "9aa11b42f39dad67d31d8d7a25d1b63e1284b0a67357d61ebea4798a3f77eed5"
    state: "accepted"
  - id: "GRV-071475"
    sha256: "446d4c4f450fe2589cf6f7179a62a2643156022cbbdb888d5ec3a52131060a22"
    state: "accepted"
  - id: "GRV-071518"
    sha256: "c1122b4e54956eb36543544dcba3aff91a0c76c5c590c4f5e5ad43b0642ed46e"
    state: "accepted"
  - id: "GRV-071527"
    sha256: "8a6d350c1aad157c4692cce5c3dc2d6281c69b08b3be028e99d827be1510c8fa"
    state: "accepted"
  - id: "GRV-071558"
    sha256: "b64e5d41e63adcd36f161599a02ef32228a260a09cc3fab9ce45b6c8b57cc3b9"
    state: "accepted"
  - id: "GRV-071559"
    sha256: "86cbeccecb5c1881322bea49769d1c11f25d64451289243342ca37e1d701c1e7"
    state: "accepted"
  - id: "GRV-071581"
    sha256: "b8fa9cb781ba0ff2a95e25aedf2e59af84b001cb0ed9e7596468e2aee270a013"
    state: "accepted"
  - id: "GRV-071599"
    sha256: "06a40c3f2d06ad39c2ad855cf34fc807bb7bde4dd96340a7e1dfbd820ebee319"
    state: "accepted"
  - id: "GRV-071636"
    sha256: "c57e24831db63e3984e39506728ca8794bde3e7761a8c75d7e7eb8ae38781d09"
    state: "accepted"
  - id: "GRV-071649"
    sha256: "9a90c4402f2934a5c2ae22363b3a4cf9be7dfc5b13bc1b80406041d6204a1169"
    state: "accepted"
  - id: "GRV-071722"
    sha256: "d27174a930e3f27276a3e6d1fbe6abd48a77e025965e64f3cec25708967a304f"
    state: "accepted"
  - id: "GRV-071765"
    sha256: "b86d2141d90892f7428b53452f8d8c0fcd3ad7a982de3aaf4f34c330146acb1c"
    state: "accepted"
  - id: "GRV-071873"
    sha256: "864c2346af30d0adcf296326b42d9bd77554e79cb4158d77909e37ce3abfbd5c"
    state: "accepted"
  - id: "GRV-071885"
    sha256: "5157c7a7b665d6b07796dea0448f388a6ce3375e87d957ca4fb45d03edf6718a"
    state: "accepted"
  - id: "GRV-071896"
    sha256: "c3c380a80130424200b0c17f07764fa5ec367cf6c15e275a67af1f3b2dc8ee23"
    state: "accepted"
  - id: "GRV-071904"
    sha256: "5608c57a3b77b12ac8e56c62ad7837a29f4d2a2bfc53df3a5a1d5579bb2ebb0a"
    state: "accepted"
  - id: "GRV-071996"
    sha256: "803e6558adeaeb7007ab34b725e45f7a51de41945841b036c77773f642baae13"
    state: "accepted"
  - id: "GRV-090625"
    sha256: "5fd267bde9a120f58fb456ccb025ba086251ab0546de0ed9292ec20a41042721"
    state: "accepted"
  - id: "GRV-107678"
    sha256: "8f16e1e4b54a85c28b0d686108ba547252ea6e95e3a7430aed90818bf2561680"
    state: "accepted"
  - id: "GRV-107805"
    sha256: "e98d0681006c1900a9c5d21416757d7fb3635627f9fd61ca4f9b8666414c5460"
    state: "accepted"
follow_ups:
  - title: "Verify clang Thumb MULS lowering on ARM7TDMI-class cores for p521_fe_mul_int"
    question: "Does p521_fe_mul_int(r, 3) in libsecp521r1 consistently lower to early-terminating MULS instructions across other ARM Thumb-1 targets and compiler versions?"
    why: "An in-review finding reports limb-dependent cycle counts for multiplier 3 under clang 21 -O2 Thumb, which requires independent confirmation."
    targets: ["COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Audit p521_jacobi32_maybe_var callers for non-canonical limb inputs"
    question: "Can any internal or external caller of p521_jacobi32_maybe_var supply signed30 limbs exceeding 2^30 - 1 without triggering prior normalization?"
    why: "The function omits the x->v[j] <= M30 bound check, so non-canonical inputs can flip the returned Jacobi symbol."
    targets: ["COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## Scope

This digest synthesizes 40 merged swarm records at baseline `R4` (`inputs_merkle_root`: `656a5f6e776bbb92d882243458f0079d2559f6bdae63ee0e63db15d9af6844a9`) across `COD-bip-impl-meta-common`, `COD-ext-libsecp521r1-field-safegcd`, `COD-bip-impl-r1-value-types`, and `COD-ext-libdecaf-goldilocks`. The manifest comprises 5 accepted findings, 1 in-review finding, 2 refuted findings, 1 duplicate finding, and 31 accepted null-result checks. Only accepted records support the confirmed discrepancies and verified invariants below; the four non-accepted findings are segregated and no claim here depends on them.

## Confirmed discrepancies

- **Unwiped `modinv32` helper locals (`[FND-127691]`, accepted, informational):** The `libsecp521r1` README states that secret temporaries are wiped, whereas the `modinv32` helper locals `cd`, `ce`, `md`, and `me` are not cleared after use. The record is informational: it reports a documentation-versus-code divergence, and notes that the project CHANGELOG already describes secret clearing as best-effort.
- **Undocumented `p521_fe_sqr_inner` pre-shift limit (`[FND-137256]`, accepted, informational):** The binding input limit of `p521_fe_sqr_inner` (limbs `< 2^62` for the `a_i << 2` pre-shift) is stated only in the generator, while the header advertises a looser 6.25% accumulator margin and neither the C bounds check nor the stress test catches widening past `2^62`.
- **SPARC V8 branch lowering in `p521_fe_impl_normalizes_to_zero` (`[FND-157628]`, accepted, low):** Under Debian `clang` 14.0.6 targeting SPARC V8 (default or `-mcpu=leon3`) at `-O2`/`-O3`/`-Os`, `p521_fe_impl_normalizes_to_zero` (`p521/src/field_21x25_impl.h:111-130`) lowers to three secret `be`/`bne` branches, whereas `-mcpu=v9` emits `move %icc`.
- **SPARC V8 branch lowering in `p521_fe_impl_set_bytes_limit` (`[FND-157629]`, accepted, low):** Under Debian `clang` 14.0.6 targeting SPARC V8 (default or `-mcpu=leon3`) at `-O2`/`-O3`/`-Os`, `p521_fe_impl_set_bytes_limit` (`p521/src/field_21x25_impl.h:191-198`) lowers to three data-dependent branches, whereas `-mcpu=v9` emits `movcs`/`movne`.
- **Missing limb upper bound in `p521_jacobi32_maybe_var` (`[FND-158502]`, accepted, low):** `p521_jacobi32_maybe_var` omits the `x->v[j] <= M30` upper bound in `modinv32.h` and the `VERIFY` checks, so a non-canonical input such as `{0x60000000, 1, 0...}` passes all `VERIFY` checks and returns `-1` instead of `+1`.

*Non-confirmed records (segregated):* `[FND-135881]` (in-review, low; `clang -O2` Thumb `MULS` lowering on ARM7TDMI) is pending review and is not treated as confirmed. `[FND-139304]` (refuted) and `[FND-139684]` (refuted) are not accepted conclusions, and `[FND-154739]` is a duplicate record. None of the three is used as a confirmed discrepancy or a verified invariant.

## Verified invariants

- **Empty-input block count (`[GRV-107805]`):** Assumption: baseline `R4`, helper as read in `COD-bip-impl-meta-common`, input of size zero. There are no complete data blocks, and the helper adds one block for the remainder; the padding marker, 55 zero bytes and 8 length bytes occupy exactly 64 bytes, so one block is counted. The record is an already-known null result.
- **No shipped caller handles `shrincs_sign` assertions (`[GRV-107678]`):** Assumption: the shipped `shrincs-bip` repository code at `R4` (subject `COD-bip-impl-r1-value-types`). No shipped caller wraps `shrincs_sign` in `try`/`except` or stores or logs its exception, and the repository has no `try`, `except`, traceback or logging statement, so an `AssertionError` propagates uncaught. Only the stdlib `unittest`, which is outside repository code, retains tracebacks in its results.
- **Goldilocks `gf_isr` exponent and mask (`[GRV-090625]`):** Assumption: `otrv4/libgoldilocks` at the pinned commit `PIN-EXT-ext-libdecaf`, shared `gf_isr` chain. The chain raises `x` to `(p-3)/4 = 2^446 - 2^222 - 1` (446 squarings, 13 multiplications) and returns an all-ones mask word iff `x` is a nonzero square.
- **`modinv32` parity with `modinv64` (`[GRV-071149]`):** Assumption: 18x30 `M30` limb arithmetic in `libsecp521r1`, checked by clean-room Python 3 verification and limb-bound analysis, over moduli `p` and `n` including `0 -> 0`. `p521_modinv32` avoids signed `int32`/`int64` overflow, runs `43 * 30 = 1290 >= 1203` divsteps, and matches 9x62 `modinv64` bit-exactly.
- **21x25 serialization parity with 9x58 (`[GRV-071150]`):** Assumption: the normalized precondition of `p521_fe_get_bytes` (`field_impl.h:190-194`), checked on 209 tested values. 21x25 `p521_fe_impl_get_bytes` (`20*25 + 21 = 521` bits) emits the same 66-byte big-endian output as 9x58, with `(r[0] & 0xfe) == 0`.
- **`p521_fe_add_int` overflow guard (`[GRV-071249]`):** Assumption: `p521_fe_impl_add_int` is static internal and reached only through `p521_fe_add_int` (`field_impl.h:134-142`), which checks `0 <= a <= 0x7FFF` and `mag + 1 <= 32`. Under these checks the bound `62*(2^58-1) + 32767 < 2^64` holds, so no `uint64_t` overflow is reachable; the two callers (`ellsq/main_impl.h:75,136`) both pass 1.
- **Further field and `modinv32` checks (`[GRV-071252]`, `[GRV-071254]`, `[GRV-071265]`, `[GRV-071280]`, `[GRV-071319]`, `[GRV-071321]`, `[GRV-071459]`, `[GRV-071471]`, `[GRV-071474]`, `[GRV-071475]`, `[GRV-071518]`, `[GRV-071527]`, `[GRV-071558]`, `[GRV-071559]`, `[GRV-071581]`, `[GRV-071599]`, `[GRV-071636]`, `[GRV-071649]`, `[GRV-071722]`, `[GRV-071765]`, `[GRV-071873]`, `[GRV-071885]`, `[GRV-071896]`, `[GRV-071904]`, `[GRV-071996]`):** These accepted null-results are manifest members whose conclusions hold only under the assumptions, baseline and pins stated in each record. Those assumptions are not restated here, so a reader should consult each record before relying on the conclusion.

## Unverified boundaries

- **ARM7TDMI Thumb `MULS` lowering:** Whether `p521_fe_mul_int(r, 3)` in `libsecp521r1` lowers to early-terminating `MULS` instructions across other ARM Thumb-1 targets and compiler versions remains open (`[FND-135881]` is in-review).
- **Caller reachability of non-canonical `p521_jacobi32_maybe_var` inputs:** Whether any caller of `p521_jacobi32_maybe_var` can supply `signed30` limbs exceeding `2^30 - 1` without prior normalization remains unverified (see `[FND-158502]`).
- **SPARC V8 lowering beyond the tested toolchain:** The SPARC V8 results were observed with Debian `clang` 14.0.6 only; other compilers and versions are untested (see `[FND-157628]`, `[FND-157629]`).

## Method

Inspected every assigned member record in the local repository snapshot, verified each `(id, sha256, state, severity)` tuple against the assigned `inputs_merkle_root`, and independently audited all conformance claims and segregated record states.

