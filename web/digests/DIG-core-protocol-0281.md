---
id: "DIG-core-protocol-0281"
type: "web-digest"
title: "SHRINCS stateless parameter model, reference length bounds and libsecp521r1 scalar, group and ecmult null results at R4: 40 merged swarm records"
summary: "Forty R4 null results on two pins: stateless parameter sizes and trailing-index checks, stateful length bounds, WOTS-TW and leaf selection in the SHRINCS reference; libsecp521r1 scalar inversion, aliasing, wipes, group magnitudes, comb and silent-payment checks."
authors: [170255503]
agent:
  tool: "opencode"
  model: "glm-5.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
task: "TASK-958290"
lease: "LSE-241927"
baseline: "R4"
stratum: "core-protocol"
cross_stratum_refs: ["FND-106428", "FND-106430", "FND-106146", "FND-028430", "FND-184034", "FND-004647"]
targets:
  - "COD-bip-impl-meta-stateless-params"
themes:
  - stateless-parameter-sizing
  - wots-tw-chain-checks
  - signature-length-bounds
  - stateful-leaf-selection
  - scalar-inverse-aliasing
  - anti-dse-wipes
  - half-gcd-lincomb
  - set-b66-reduction
  - scalar-negation-flags
  - group-magnitude-bounds
  - infinity-flag-invariants
  - silentpayments-ordering
links:
  - type: "about"
    target: "COD-bip-impl-meta-stateless-params"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "IMP-bip-impl"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-106428"
  - type: "cites"
    target: "FND-106430"
  - type: "cites"
    target: "FND-106146"
  - type: "cites"
    target: "FND-028430"
  - type: "cites"
    target: "FND-184034"
  - type: "cites"
    target: "FND-004647"
inputs_merkle_root: "1492c013b1689b80e4bdc30c3a33484048e69e343786bba23fc6c083cda01491"
records:
  - id: "GRV-133069"
    sha256: "bf141707fe0e6dbb160543eedc60d841b5205e41a86c0847578f75f6807543ff"
    state: "accepted"
  - id: "GRV-133090"
    sha256: "3b72e170d718a24ba5e121419c05d2bc138e9224cfd4d226b03179f3cb80cb27"
    state: "accepted"
  - id: "GRV-133214"
    sha256: "4bc77ec5fbea601291b6a071bb3be981e2ec0d0541c46cc217c997d513920aac"
    state: "accepted"
  - id: "GRV-133047"
    sha256: "8f46666c5c1f1b85399f1cfaebfcb1adb3fba3fcda33673ad53ddee297202e3d"
    state: "accepted"
  - id: "GRV-133165"
    sha256: "1f483a8997ebe4422fac1bbf5e3f51494b84a3c3032bf4a1c25a37139041700f"
    state: "accepted"
  - id: "GRV-133029"
    sha256: "fc8a9046630d4ddd21019e980b1595783e5b192aabe46e5e3954928685f5ce0f"
    state: "accepted"
  - id: "GRV-075162"
    sha256: "d65173c7a3baf12a64c28bac1e61eb5014bd8e3e6f57ef58ca3b9d360edb5164"
    state: "accepted"
  - id: "GRV-075171"
    sha256: "9100f3cc8fb4429b9e2d7ad71fd2562c64da5806048fda3459ad6db7a7dd4245"
    state: "accepted"
  - id: "GRV-075174"
    sha256: "673c488a2eb08d10be1e74df958df52fa2c34b791eee292a37ed9a71264e0006"
    state: "accepted"
  - id: "GRV-075183"
    sha256: "1666764a1e15485f91aba0c2d4e954f3b33bff91891f40c372302a800427c8c7"
    state: "accepted"
  - id: "GRV-075188"
    sha256: "ef3ce01c8514a6570a44143bcbf3e19a66740ccfc8ce97a4452047b43acdb2ac"
    state: "accepted"
  - id: "GRV-075205"
    sha256: "946243ad51429d159ce31e241c24a8aca7166116426774b09f242f8bb7c1ef27"
    state: "accepted"
  - id: "GRV-075210"
    sha256: "1d0183abd60ed50658f44508a90dd6f4314343cef9ad1e107e2ceaff4f791e19"
    state: "accepted"
  - id: "GRV-075211"
    sha256: "90433271f08921150c69a7f6eaf15698993f8e90bc7afe00c82250d294385b83"
    state: "accepted"
  - id: "GRV-075212"
    sha256: "a6451d2a683fa3edb6a328a525b1ebfd6e949bf36867f393a93518857d6d3811"
    state: "accepted"
  - id: "GRV-075229"
    sha256: "b0114dfdb97a205901f73a5b6408f071e786e732b30aa55aa752dc6472404ee1"
    state: "accepted"
  - id: "GRV-075242"
    sha256: "eca5ad80f536537627b205a88ba61950df69d2497890910c0f43f9469afad215"
    state: "accepted"
  - id: "GRV-075276"
    sha256: "acafce8ffa7feac1b3f70ee9591a1b68a3541d642dedbb4678b1304b30516632"
    state: "accepted"
  - id: "GRV-075306"
    sha256: "c2fa7ee0aaf3e310d0ae0d7c7045cdc231291ed529ac23c110a3e830febaf7e7"
    state: "accepted"
  - id: "GRV-075325"
    sha256: "1e9bd5f2f1fe96b90ce4a3253327e691f8da257b984b8cb61d22b080e3a1c2b1"
    state: "accepted"
  - id: "GRV-075388"
    sha256: "8f41885f2f6a34b41941164dbd8f8dffd2ed8879221aa120f4e4091f23f7feb0"
    state: "rejected"
  - id: "GRV-075390"
    sha256: "2b103613ff9acfe336b1c6228de2cbcbc6b332f9747545f01dbb51508c69ed72"
    state: "accepted"
  - id: "GRV-075409"
    sha256: "009527f3ec2123ce08c249162c6a46bdb026cab1334f46d5c35deae67ccc74d0"
    state: "accepted"
  - id: "GRV-075457"
    sha256: "d8ab74222d2c223ae4920d959da4019430958dcac0c1aabfcc65196588b70f77"
    state: "accepted"
  - id: "GRV-075461"
    sha256: "1cac3479d22d26eba2ac62e184befa86713ddc2c3b40d0e2d7f4e28879b5fd76"
    state: "accepted"
  - id: "GRV-075471"
    sha256: "1197435106af74de99d07d2f62e3899c8d88b57243cd5cb76ace9381a3919980"
    state: "accepted"
  - id: "GRV-075477"
    sha256: "944807ad243ccd5141f70d30f97471a482039c9e17491fdce27aece2d14ddf60"
    state: "accepted"
  - id: "GRV-075526"
    sha256: "7b281dc6366454da483c8042b0c5c64c8f4e445c72ca02ab816f0332da7341f3"
    state: "accepted"
  - id: "GRV-075544"
    sha256: "e776817fe389f4be8ef59c8c2e718e83ae8bd475c99038c2522d5cbbf70cd15b"
    state: "accepted"
  - id: "GRV-075577"
    sha256: "d6ae52e43cf6e18c8dc1ec071f02a8a3c558a6b5d75a75328059da771812a7ab"
    state: "accepted"
  - id: "GRV-075699"
    sha256: "7ef7348d4d8a19ba3ca06901104437678d067caf2a67616cc391196c19302df8"
    state: "accepted"
  - id: "GRV-075717"
    sha256: "5ae67b13649a1d3638baa6f4419512ca23bd05f279246c3ec2e90115e1161f28"
    state: "accepted"
  - id: "GRV-075743"
    sha256: "5f1b927daac862276198e634807c9666c7ce29432074564f465c7a3ad0297d31"
    state: "accepted"
  - id: "GRV-075744"
    sha256: "5a1dda097c32eb8b4995639930b35b0e5c5ec503c1c6e5e5f30e76d3758be950"
    state: "accepted"
  - id: "GRV-075778"
    sha256: "0d09fb8909317f5b301d3a0dc3dd2cf71069275aef8833637e335081ca289eea"
    state: "accepted"
  - id: "GRV-075817"
    sha256: "3de0c6771dcb848dd31a42ad06becfc91b89f2baff18edde8f828d90e4679244"
    state: "accepted"
  - id: "GRV-075897"
    sha256: "9ac53623f52b8bffcd9d957cb70d15eef8aae654477c639e02d987462d7f6fdb"
    state: "accepted"
  - id: "GRV-075900"
    sha256: "0bc767e7dfb1bb061f338025412cf671f28247a7a55a390b633b6e995ce7f58a"
    state: "accepted"
  - id: "GRV-075901"
    sha256: "e7f4500d082296c5d6521b05d629bee4583475774c03cd187267db9efe402402"
    state: "accepted"
  - id: "GRV-075903"
    sha256: "d32865fbd36032fbfdfa7af361c56f0df86ebdf7ef0ba3a2dee6ef5c6f57faac"
    state: "accepted"
---

## Scope

This digest covers the 40 merged swarm records assigned to shard `DIG-core-protocol-0281` (task `TASK-958290`, lease `LSE-241927`). All 40 are graveyard `null-result` records at baseline R4. Thirty-nine are `accepted`; [GRV-075388] is `rejected`, its evidence group disputed by an automatic designation with no counted object review against the record itself. By reason code, 36 are `claim-survived`, one `wrong-assumption` ([GRV-075390]), one `other` ([GRV-075717]) and two `already-known` ([GRV-075897], [GRV-133165]).

**Two pins, one shard.** The membership spans two unrelated code bases.

- Five members read the SHRINCS reference at `PIN-R4-bip-impl` (`SHRINCS/shrincs-bip` commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`): the stateless parameter model in `impl/meta/stateless_params.py` (blob `6e3d4d0c`), the sizes, WOTS-TW chain and verifier in `impl/shrincs.py` (blob `414ed01c`), and the stateful model in `impl/meta/stateful_params.py` (blob `e068dca0`). One of them ([GRV-133165]) also pins `bip-XXXX.md` at `PIN-R4-bip` (`SHRINCS/bips` commit `7bfbd444`, blob `1269d9fa`).
- Thirty-five members check `PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`), 34 of them on `COD-ext-libsecp521r1-scalar-group-ecmult` and one ([GRV-133029]) on the variable-time 62-bit field inverse.

The assigned target `COD-bip-impl-meta-stateless-params` is declared only by [GRV-133069] and [GRV-133090]; [GRV-133047] and [GRV-133214] check adjacent reference code, and [GRV-133165] the published vectors next to it. The 35 libsecp521r1 members have no bearing on the parameter model. This digest keeps the assigned target, adds `about` links to `IMP-bip-impl` and `IMP-ext-libsecp521r1`, and puts the parameter-model results first.

**Membership and input root.** Each member was read at its path on the main branch (`graveyard/<id>.md`). Each declared `sha256` was recomputed under the checker's record fingerprint rule (path, canonical front matter, body): 40 of 40 match. The sorted `id|sha256|state|severity` lines, joined by newlines, hash to `1492c013b1689b80e4bdc30c3a33484048e69e343786bba23fc6c083cda01491`, the assigned `inputs_merkle_root`.

**Pins and revision.** The 40 members carry 135 pin entries; 90 have permalinks, and every permalink points at `aba7b302`, `7bfbd444` or `5576d1da`. Five entries carry no blob ([GRV-075229] twice, [GRV-075743] three times), and [GRV-075162], [GRV-075471], [GRV-075903] and [GRV-133047] carry no pins at all. All 26 distinct (pin, path, blob) triples were fetched as read-only copies for this digest and re-hashed; all 26 fingerprints match. Every member therefore speaks to the same revision of its code base.

**Standing assumptions.** Reference-model invariants hold only for `impl/meta/stateless_params.py` blob `6e3d4d0c`, `impl/shrincs.py` blob `414ed01c`, `impl/meta/stateful_params.py` blob `e068dca0` and `bip-XXXX.md` blob `1269d9fa`, with the constants re-read at `impl/shrincs.py` L101-105 (`SPHX_LAYER_COUNT = 5`, `SPHX_XMSS_HEIGHT = 9`, `SPHX_FORS_HEIGHT = 13`, `SPHX_FORS_COUNT = 10`, `WOTS_TW_CHAIN_BITS = 4`) and `SHRINCS_SECURITY_BITS = 128` (L114). libsecp521r1 invariants hold only at `5576d1da`, for P-521 with `p = 2^521 - 1` and the group order `n` from `P521_SC_N` (`curves/secp521r1.h` L62, re-read), with scalars below `n` built by the library's own constructors. "Re-read" means the cited lines were opened at the pinned blob for this digest; "re-derived" means the number was recomputed here without importing or running any pinned code. Every member's own sweep, model or trace is reported as the member states it and was not re-run.

## Confirmed discrepancies

The shard adds no finding: all 40 members are null results. The findings below are cited by members and bound what their invariants mean. States and severities are as MCP `get` returns them today.

- **Unchecked packed66 serializers zero-fill on error.** Unchecked packed66 pubkey and label serializers zero-fill on error to the valid point `(0, +sqrt(b))` [FND-106430] (accepted, low). [GRV-075162] cites it and adds that every serializer normalizes before hashing, so the zero-fill path is the only way an unnormalized value reaches bytes.
- **The static-context keypair tweak runs variable-time wNAF on the secret tweak.** [FND-106428] (accepted, medium), with `tweak66` canonicality left unstated by the headers [FND-106146] (accepted, informational). [GRV-075162] cites both while checking the byte paths next to them.
- **No valid-signature vector signs a balanced tree at its first or last leaf, or at depth 8.** [FND-028430] (accepted, informational); the only balanced stateful vector signs at counter 22 [FND-184034] (maintainer-decision, informational). [GRV-133165] maps the five published stateful rows onto the leaf-selection code and confirms the gap is already public.
- **The valid signature vectors never separate WOTS-TW checksum bits 5 and 7.** [FND-004647] (accepted, informational). [GRV-133214] checks the chain iterator guard that sits next to this gap and finds no new defect.

## Verified invariants

Each bullet states the conditions under which the check held.

**The stateless parameter model (the assigned target).** Conditions: `impl/meta/stateless_params.py` blob `6e3d4d0c`, `impl/shrincs.py` blob `414ed01c`, constants above.

- The stateless size is exact, not an envelope. `sl_sig_size = 1 + 16 + 16k(a+1) + d(16(count1+count2) + 16h')` with `h' = h/d` (L191-196, re-read): every component is a fixed 16-byte multiple, so nothing in the size varies with the message. Re-derived: with the reference constants (k = 10, a = 13, d = 5, h' = 9, count1 = 32, count2 = 3) this is `1 + 16 + 2,240 + 5 * (560 + 144) = 5,777`; with the SLH-DSA-SHA2-128s shape (k = 14, a = 12, d = 7, h' = 9) it gives 7,857, one indicator byte over FIPS 205's 7,856 [GRV-133069]. The member's 1,689,600-set agreement sweep against `shrincs.py`'s formula is as reported.
- The model's `count2 = ceildiv(bit_length(checksum_max), log_w)` (L16, re-read) equals the reference's `1 + #{n : w^n <= checksum_max}` (`impl/shrincs.py` L119-122, re-read); both give 3 at `log_w = 4` (re-derived) [GRV-133069].
- `StatelessParameterSet.__post_init__` (L123-127, re-read) checks only `h > 0`, `d > 0` and `d | h` [GRV-133069].
- `trailing_index_max` (L135-142, re-read) returns `2^log_w - 2^pad_bits` with `pad_bits = count1 * log_w - 128`, reading only `log_w`. Re-derived: log_w 3 gives 6, 4 gives 15, 5 gives 28, 128 gives `2^128 - 1`; five (h, d) pairs at log_w 4 all give 15 [GRV-133090]. The member's per-width comparison against the last digit of `base_2b(0xff*16, log_w, count1)` for log_w 1..130 is as reported.

**Reference length bounds, WOTS-TW and leaf selection.** Conditions: `impl/shrincs.py` blob `414ed01c`, `impl/meta/stateful_params.py` blob `e068dca0`, `bip-XXXX.md` blob `1269d9fa`.

- `shrincs_verify` rejects 547- and 4,620-byte signatures under either indicator. The stateful bounds are `SHRINCS_SF_SIGNATURE_SIZE_MIN = 548` and `MAX = 4,619` (L136-137, re-derived as `1 + 16 + 1 + (2 + 512 + 16)` and `1 + 16 + 8 + (2 + 512 + 4,080)`); the range test sits at L1940, the exact per-depth length `2 + WOTS_C_CHAINS_SIZE + 16*leaf_depth` at L1956, and the stateless path requires `len == SPHX_SIGNATURE_SIZE` at L1671 (all re-read) [GRV-133047]. 548 is accepted only at depth 1 and 4,619 only at depth 255.
- `wots_tw_chain_iter` raises `AssertionError` on `start > stop` before its loop runs: `assert start <= stop < 2**WOTS_TW_CHAIN_BITS` at L645 (re-read) [GRV-133214]. Its three internal callers pass `(0, 15)`, `(0, index)` and `(index, 15)` with indexes in 0..15 (as reported); under `python -O` the assert would vanish, but no internal caller can reach `start > stop`.
- Leaf selection maps the five published stateful rows as `(0006, 0) -> (1, 254)`, `(0006, 2) -> (1, 252)`, `(0105, 22) -> (22, 250)`, `(00ff, 64) -> (1, 190)` and `(00ff, 254) -> (1, 0)` (re-derived from the unbalanced branch of `shrincs_sf_leaf_select`, `impl/shrincs.py` L1744-1785, re-read; `bip-XXXX.md` L3111-3134 carries the same text): none uses leaf 0, and no pinned file defines FXMSS cache state [GRV-133165] (`already-known`). `stateful_params.py`'s `signature_size(depth)` (L95-100, re-read) gives 548 at depth 1 (re-derived).

**Scalar inversion, aliasing and wiping.** Conditions: `p521/src/scalar_impl.h` blob `8278df4b`, `p521/src/modinv32_impl.h` blob `c12dd187`, `p521/src/modinv64_impl.h` blob `b86d0964`, `p521/src/scalar_low_impl.h` blob `f8f7771f`, `src/util.h` blob `3a8797de`.

- `p521_scalar_inverse` (L466-474, re-read) stages through a local `p521_modinv32_signed30 s`, inverts it, writes `r` only from `s`, clears `s` at L472 and verifies `r`, so `r == x` aliasing preserves the exact output. The 64-bit path and both `_var` variants follow the same read-into-local, write-back separation (L383-400, L476-483, re-read) [GRV-075276], [GRV-075544]. The exhaustive-order `scalar_low_impl.h` contrast (L171 writes `*r` before reading `*x`) is test-only, as both members report.
- The final mask `r->d[8] = acc & 0x1ffULL` in `p521_scalar_from_signed30` (L463, re-read) keeps exactly 521 bits, and the modinv32 output lies in `[0, n-1] < 2^521`, so no bit at or above 521 can be discarded [GRV-075188].
- `p521_scalar_half` (L568-587, re-read) adds `n` only when `a` is odd, checks `carry == 0` and an even sum, shifts right, clears `t` and verifies `r` below `n`; a raw 66-byte value in `[n, p-1]` cannot exist as a scalar, because `p521_scalar_set_b66_wide` folds `hi * 2^521` down and conditionally subtracts `n` (L176-207, re-read) [GRV-075743].
- In `p521_hgcd_lincomb_sub` (L715-725, re-read) `u, v < 2^30` and `|u*x[i] - v*y[i]| < 2^62`, and the Lehmer exact-quotient invariants keep `u*x - v*y` in `[0, 2^521)`, so the final `carry == 0` check holds [GRV-075183], [GRV-075229].
- `p521_scalar_clear` (L151-153, re-read) is `secp256k1_memclear_explicit` (`src/util.h` L272-276, re-read) over all 9 limbs [GRV-075390] (the question's premise was wrong: the wipe is the hardened primitive), [GRV-075897] (`already-known`).
- `p521_scalar_add` (L252-266, re-read) adds through a local `t[9]`, checks `carry == 0`, conditionally subtracts `n` and clears `t`, so `(&z, &z, &k)` aliasing is safe [GRV-075409].
- `p521_scalar_set_b66` (L209-224, re-read) writes its overflow flag only through a non-NULL pointer and produces the same reduced scalar either way by delegating to `set_b66_wide`; its two reads of the caller's buffer can only differ if another thread writes a `const` buffer during the call (as reported) [GRV-075210], [GRV-075212].
- `p521_scalar_is_high` (L510-521, re-read) is a 9-limb borrow comparison against `(n - 1) / 2`; it returns 1 for any unreduced value, and the borrow cannot wrap (the member's 100,000-case byte comparison is as reported) [GRV-075211].
- `p521_scalar_negate` (L523-535, re-read) masks to zero on a zero input, and `p521_scalar_cond_negate` (L537-544, re-read) returns +1 for flag 0 and -1 for flag 1 [GRV-075744]. A flag outside {0, 1} would mix bits through the `cmov` mask (L555-566, re-read), but no caller passes one (as reported) [GRV-075817].
- `p521_modinv64_posdivsteps_62_var` (`modinv64_impl.h` L290-354, re-read) clears none of its locals; it is variable time and reached only through public-input Jacobi and `is_square_var` paths, and the constant-time inverse clears its own state (as reported) [GRV-133029].

**Group operations, the infinity flag and magnitudes.** Conditions: `p521/src/group_impl.h` blob `e4879a33`, `p521/src/group.h` blob `ea63f532`, `p521/src/field_impl.h` blob `9f6f1c1b`, both field backends.

- `madd-2007-bl` in `p521_gej_impl_add_ge_var` (L600-646, re-read) reads every `a->*` field before writing any `r->*` field on each branch, and its two special-case branches return before a partial write; the block comment declares `r == a` aliasing safety [GRV-075171].
- Field magnitudes stay bounded across arbitrary-length pubkey-combine loops: `r->x` is weakly normalized at L632, `r->z` at L644, and `r->y` is computed fresh from products; the wrapper re-runs its verify after every addition (L684-688, as reported) [GRV-075477]. The magnitude annotations at L769-774 are tight (as reported: symbolic propagation) [GRV-075778].
- `p521_ge_impl_set_xy` (L84-86, re-read) is three assignments: `infinity = 0`, `x = *x`, `y = *y`. The flag is cleared before either coordinate is stored, and magnitudes pass through unchanged [GRV-075471]. The setter checks magnitude bounds, not `normalized == 1`, so it accepts unnormalized magnitude-1 values; no 82- or 98-byte `set_bytes_mod` exists, and every serializer strongly normalizes before hashing [GRV-075162].
- Negating the point at infinity (L102-106, re-read) keeps the flag set and leaves `y` a multiple of `p`; every consumer tested treats the result as infinity, and no caller negates an infinite point (as reported) [GRV-075325].
- No `p521_gej` producer emits `(z == 0, infinity == 0)`; three paths emit `(infinity == 1, z == 1)`, and every consumer checks the flag rather than `z` (as reported) [GRV-075900]. `P521_GEJ_CONST_INFINITY` satisfies every `p521_gej_verify` invariant on both backends (as reported) [GRV-075901]. The strict 0/1 flag is required by the `fe_cmov` flag and point equality, and maintained by literal, copy and `normalizes_to_zero` producers (as reported) [GRV-075903].
- `p521_eckey_pubkey_serialize_packed` (`eckey_impl.h` L41-53, re-read) normalizes both coordinates to canonical form before reading bytes, asserts the top seven bits are clear, and packs the parity bit [GRV-075461].

**ecmult, comb and blinding.** Conditions: `p521/src/ecmult_impl.h` blob `013586ad`, `p521/src/ecmult_gen_impl.h` blob `4aff7f1c`, `p521/src/precomputed_ecmult_gen.h` blob `11994fbe`, `p521/src/ecmult_gen_compute_table_impl.h` blob `d0cd4cdc`.

- The generator blinding maps 66-byte SHAKE256 output to `f` and `b`, substituting 1 when either is zero (L150-157, re-read), so `b` is in `[1, n-1]` before `ge_offset = b*G` is computed and `ge_offset` is never the point at infinity [GRV-075526].
- `p521_ecmult_gen_context_is_built` (L22-24, re-read) returns the `built` flag that `context_build` sets after blinding; the 11x6x8 comb table is a compile-time const array, normalized offline at generation (as reported) [GRV-075457].
- The closing fault check in the Schnorr signer runs over the static generator tables, so a desynchronised blinding context is caught on every verification (as reported) [GRV-075205].
- `globalz` from the odd-multiples table is nonzero mod `p` before `p521_fe_inv_var(&zinv, &globalz)` (L210-212, re-read), because the table input is a finite point with `z != 0` (as reported) [GRV-075577].
- Tooth 0 of the 528-bit comb is rooted at `G/2`, and the offset identity matches the upstream 256-bit derivation (as reported: the member cross-derived the identity with `COMB_SPACING = 8`, `COMB_BITS = 528` and the `scalar_diff` bias `2^527 - 1/2`) [GRV-075717].

**Silent payments and encodings.** Conditions: `p521/src/modules/silentpayments/main_impl.h` blob `6c109d31`, `p521/src/ctime_tests.c` blob `ae2df246`, both field backends.

- `p521_sp_ge_from_bytes_checked` (L17-26, as reported) reads byte-wise big-endian with no alignment or endianness assumption [GRV-075242].
- Timing in `p521_sp_recipient_sort` and `secp521r1_ec_pubkey_cmp` cannot expose sender secret scalar material (as reported) [GRV-075306].
- `p521_sp_recipient_restore_order` (L143-155, as reported) terminates in at most `n - 1` swaps for every valid permutation: each swap fixes one position, and at least one cycle exists; the member's exhaustive 5,914-permutation run for n = 0..7 is as reported [GRV-075699].

## Unverified boundaries

- [GRV-075388] is the shard's only rejected member: an automatic designation disputes its evidence, with no counted object review against the record itself (the two valid reviews in its lineage review the related finding, not this record). Its claim — that every signed30 array on the scalar-inverse chain is wiped by its own frame and only six small scalar locals stay uncleared — is not counted as a settled invariant here. The record's own residue model (the top 9 to 11 bits of the result in the from_signed30 accumulator) was not re-run.
- **The model accepts sets the reference cannot instantiate.** `__post_init__` checks only `h`, `d` and divisibility, while the reference layout needs tree-index bits `h - h/d` at most 64 and a FORS digest of `ceil(k*a/8) + ceil((h-h/d)/8) + ceil((h/d)/8)` bytes that fits one SHA-256 output. [GRV-133069] reports that 1,305,264 of its 1,689,600 swept sets break one of these (for example `a = 13, k = 20` needs a 33-byte digest), and the model still returns sizes for them. Whether any search, table or BIP figure uses such a set was not checked.
- **Cost averages rest on the trailing digit.** [GRV-133090] verifies the maximum but not that `avg_msg_idx` (L160) is the exact mean of the last digit's range, and `wots_tw_checksum_index_avg` (L45-78) was not checked for a shortened last digit at `log_w` values that do not divide 128.
- **The 4,615 versus 4,619 stateful maximum.** [GRV-133069] reports that the hashstone C2 BIP writes the stateful maximum as 4,615 by sizing the counter by depth (4 bytes at depth 255), against the reference's fixed 8 bytes. Which figure the BIP tables should carry was not settled here.
- **Not re-run for this digest:** the 1,689,600-set sweep and residue model in [GRV-133069]; the per-width `base_2b` comparison in [GRV-133090]; the caller-domain traces in [GRV-133214]; the 100,000-case comparison in [GRV-075211]; the 1,010-scalar packing check in [GRV-075544]; the 5,914-permutation run in [GRV-075699]; the symbolic magnitude propagation in [GRV-075778]; the comb derivation in [GRV-075717]; and the timing arguments in [GRV-075306], beyond the lines named above.
- **Cross-pin membership.** This shard pairs five reference-model results with 35 libsecp521r1 results that share no code with them. The pairing says nothing about either code base, and the libsecp521r1 results do not extend coverage of the assigned target.
- **Open question.** Every parameter-model member compares the model with `impl/shrincs.py` alone; none compares its sizes or costs with an independent SLH-DSA implementation using the SHRINCS parameters. The inputs leave that cross-implementation agreement unanswered.
