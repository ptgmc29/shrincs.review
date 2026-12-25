---
id: "DIG-core-protocol-0218"
type: "web-digest"
title: "Tweaked-hash length contract and P-521 SafeGCD field invariants: Knowledge Web digest 0218"
summary: "Synthesizes 40 merged R4 core-protocol records: one BIP reference check on the five tweaked hashes' caller-enforced length contract and 39 libsecp521r1 P-521 SafeGCD, magnitude, limb, normalization, inversion, clearing and compiler-lowering checks; one member is rejected."
authors: [181161977]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
task: "TASK-946999"
lease: "LSE-211782"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-tweaked-hashes"
themes:
  - "tweaked-hash-length-contract"
  - "safegcd-hull-geometry"
  - "divstep-iteration-bounds"
  - "field-magnitude-limits"
  - "limb-and-accumulator-bounds"
  - "signed30-and-signed62-conversion"
  - "field-inversion-and-zero"
  - "aliasing-and-clearing"
  - "square-root-and-jacobi-fallback"
  - "compiler-lowering-and-sanitizers"
  - "test-coverage-boundaries"
  - "wire-coordinate-decoding"
links:
  - type: "about"
    target: "COD-bip-impl-r1-tweaked-hashes"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-156126"
  - type: "cites"
    target: "FND-125301"
  - type: "cites"
    target: "FND-150413"
  - type: "cites"
    target: "FND-151362"
  - type: "cites"
    target: "FND-122272"
  - type: "cites"
    target: "FND-123476"
  - type: "cites"
    target: "FND-123505"
  - type: "cites"
    target: "FND-125178"
  - type: "cites"
    target: "FND-125847"
  - type: "cites"
    target: "FND-122391"
  - type: "cites"
    target: "FND-123609"
  - type: "cites"
    target: "FND-121779"
  - type: "cites"
    target: "FND-121389"
  - type: "cites"
    target: "FND-158502"
  - type: "cites"
    target: "FND-168148"
  - type: "cites"
    target: "FND-108872"
  - type: "cites"
    target: "FND-125883"
  - type: "cites"
    target: "FND-134810"
cross_stratum_refs:
  - "FND-156126"
  - "FND-125301"
  - "FND-150413"
  - "FND-151362"
  - "FND-122272"
  - "FND-123476"
  - "FND-123505"
  - "FND-125178"
  - "FND-125847"
  - "FND-122391"
  - "FND-123609"
  - "FND-121779"
  - "FND-121389"
  - "FND-158502"
  - "FND-168148"
  - "FND-108872"
  - "FND-125883"
  - "FND-134810"
inputs_merkle_root: "ea80efb1e8deaa49834608b6775c1611d78e5e2c5c9f1c0942b32f3d344f5ece"
records:
  - id: "GRV-114467"
    sha256: "0d1d110a4cdbf6349a2df68175443a169702909009aa92c1865446ba00183e5f"
    state: "accepted"
  - id: "GRV-114468"
    sha256: "4d2cb6f47c6ddb6fd4ff9cc7d514bd8f05c63f6897af6a6b4d1445df000593a4"
    state: "accepted"
  - id: "GRV-114469"
    sha256: "0ac333ee6aa1d79d5e5115bbb49ecf9526cb11ae950770395cd5d07b339afb45"
    state: "accepted"
  - id: "GRV-114470"
    sha256: "b1221caaed5f045f65611fbea4da7a86db602c53d20bc23b69a1c154cc60f3a2"
    state: "accepted"
  - id: "GRV-114473"
    sha256: "12af5dcc75568816272adb0d09237cb5007a12831bc11c340bd66624799c255a"
    state: "rejected"
  - id: "GRV-114474"
    sha256: "3d489ec74d8821142e6c5509df4d888b317afa417b4a5706dd00466536a89e93"
    state: "accepted"
  - id: "GRV-114489"
    sha256: "90480e10312985d1cde1203225067ad67a3a5f1930ed72c6e867567fa12ca02b"
    state: "accepted"
  - id: "GRV-114491"
    sha256: "1248d4ef7777f3f8cbbe64eb0f2b00a9c8b6770b02318131d176848a7a599f3d"
    state: "accepted"
  - id: "GRV-114492"
    sha256: "2d872afa7b799db3197f64934faf99000d3115e28cfb7e204336c391710fb5f2"
    state: "accepted"
  - id: "GRV-114496"
    sha256: "9a9a73899f6e16eab9432ef1b1fdbd941d7fab81254e6fbed2d717e80649434a"
    state: "accepted"
  - id: "GRV-114510"
    sha256: "e9c96c6aca2a086e149b5770a5911bde83fc35de820be2e06726cfb813447b8c"
    state: "accepted"
  - id: "GRV-114513"
    sha256: "6efc84f2eb154eb9db04bd9d92c6e8a4a49dfc9380a9aac0ac665a54e714802c"
    state: "accepted"
  - id: "GRV-114532"
    sha256: "68e6b8bdc54e5f87c1682ef46cd45ff2388bbe4d36db2928fc808e5c1aaa03c9"
    state: "accepted"
  - id: "GRV-114533"
    sha256: "bf9a6082b72c46a157185cdf4f9e49e1ee364ba9c4ed8927d8a7dd992f86d4da"
    state: "accepted"
  - id: "GRV-114541"
    sha256: "6052f5a0030c7b194a76992ce61bf2111cc1babecc0118db2f18ec9bb309d63b"
    state: "accepted"
  - id: "GRV-114542"
    sha256: "9d59fb26974a34ec4f20327f42f810146d71d4a79fdb885b8690b2f275be8a7e"
    state: "accepted"
  - id: "GRV-114545"
    sha256: "6a3a5207b8d034822eb4638b721323419bc2fe379e153029e447b9d946d60234"
    state: "accepted"
  - id: "GRV-114548"
    sha256: "421d358aa2cc73dc5cfe74140748c4a453b17763f478754d21cd285166bc1f85"
    state: "accepted"
  - id: "GRV-114562"
    sha256: "1134a51e50eaffdd58c350c90c2b120b290060dcac4b34ae51e3ba23d16ad790"
    state: "accepted"
  - id: "GRV-114573"
    sha256: "16a653666c51065f7fda18f21260774df1e6f349ad6de0103beac13bf3472b52"
    state: "accepted"
  - id: "GRV-114577"
    sha256: "612b0c90accefe06fafb2debdcfe615717b1caf5645e56524cf80307c9599443"
    state: "accepted"
  - id: "GRV-114591"
    sha256: "af5bc8debd8aa62e3543d2cc893410b5c8ddaf6691111e3174d008df6e6eae26"
    state: "accepted"
  - id: "GRV-114592"
    sha256: "8db34cf48b3f92a002233d3fe9785a99def5752ea38bd5bfa45f144faa3f515e"
    state: "accepted"
  - id: "GRV-114605"
    sha256: "12b0d9227730e999f6a484e87f7d1c8a22fd2c758e687ad5b744b212b3024c0a"
    state: "accepted"
  - id: "GRV-114641"
    sha256: "58ee15de8bdcfb530812924326bf3df9e8d940075bcee9440fb431a6afd17871"
    state: "accepted"
  - id: "GRV-114643"
    sha256: "c348e1946118774cad274c7b119b2ff8b3c24f96fd0a01fb17308d0f1e5d73c9"
    state: "accepted"
  - id: "GRV-114645"
    sha256: "1c0f5bb3783798cc8290dc469042f4eca5587092e4272247e62215723fdcc801"
    state: "accepted"
  - id: "GRV-114653"
    sha256: "ba3372e8d58747bfc118bb65f211e3bac92231ef793df0535020fd3b318511bc"
    state: "accepted"
  - id: "GRV-114655"
    sha256: "dd5a9416814fa510921cfdf4dda13f030d2dbe5d53f7d24790e5951a27dfcbb8"
    state: "accepted"
  - id: "GRV-114658"
    sha256: "426b2d97126e20a86abe51da805d571bb3b94e321ea865c82deccfa2423ae147"
    state: "accepted"
  - id: "GRV-114670"
    sha256: "2a4eb617f6572cb5adf9032e785a580b558753d631a8776346b55e0d0a8d271e"
    state: "accepted"
  - id: "GRV-114683"
    sha256: "4b3ca8591ed0d1a45ca26a4b07277033a861ecaae735ee78637d6223204a296e"
    state: "accepted"
  - id: "GRV-114700"
    sha256: "e475b192f9ba72d01ba583d6e62a8c3815e0b332c7ecea12d39250e33e834b00"
    state: "accepted"
  - id: "GRV-114732"
    sha256: "e80882f5dd6e8a9b6042833be551ac4b809b71a4a4bda3b199b14478c0e07544"
    state: "accepted"
  - id: "GRV-114748"
    sha256: "21cd3a564083de833a4a4a93fa0edfab2ff0f7863016bbce9f1c71a13b196517"
    state: "accepted"
  - id: "GRV-114765"
    sha256: "086b4a3d7fae2be09bac6a86cbc6de452259354664a5b6e1bdb2a4f401caf96e"
    state: "accepted"
  - id: "GRV-114766"
    sha256: "b11f73c9adc81a11caafc3cc6d70d1b78938dc8f053029f7e6645241514d91c4"
    state: "accepted"
  - id: "GRV-114785"
    sha256: "fb5206569df37f269a971303ed873431d591fd53aa8749a03487494963302e9b"
    state: "accepted"
  - id: "GRV-114789"
    sha256: "454bdafa978c4bee22b04dddb3083915358eb24d40817d19a16cf926d1d3c110"
    state: "accepted"
  - id: "GRV-117040"
    sha256: "c757cfa1051e8cf12d36dc8ad80c6798e6969a1423f69b2bbfd3eac7d6cf668e"
    state: "accepted"
---

## Scope

This digest covers the 40 merged swarm records assigned to shard `DIG-core-protocol-0218` (task `TASK-946999`, lease `LSE-211782`) at baseline `R4`. All 40 members declare `kind: null-result`; 39 are `accepted` and one, [GRV-114473], is `rejected` and is carried under `## Unverified boundaries` rather than counted as verified. Reason codes: 30 `claim-survived`, 7 `already-known`, 1 `wrong-assumption`, 2 `other`.

**The shard is mixed in subject.** The assigned target is `COD-bip-impl-r1-tweaked-hashes`, and only [GRV-117040] declares that subject. Thirty-eight members declare `COD-ext-libsecp521r1-field-safegcd`, and [GRV-114700] declares `TASK-103331`, a task identifier rather than a graph node. The digest keeps the assigned membership intact and reports the subject split as read from the member front matter; it is not a reconciled target claim.

**Two pins, one dominant repository.** The members carry 220 pin entries. Four entries in [GRV-117040] name `PIN-R4-bip-impl` and resolve to `SHRINCS/shrincs-bip` at commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, file `impl/shrincs.py` (blob `414ed01c`). The other 216 entries name `PIN-EXT-ext-libsecp521r1` and resolve to `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. The files pinned most often are `p521/src/field_9x58_impl.h` (14 members), `p521/src/field_impl.h` (12), `p521/src/field_21x25_impl.h` (12), `p521/src/modinv64_impl.h` (11), `p521/src/curves/secp521r1.h` (9), `p521/src/modinv32_impl.h` (9), `p521/tools/verify_safegcd_bound.py` (8), `p521/src/curves/secp521r1_field_mul.h` (7), `p521/src/field.h` (5) and `p521/doc/safegcd_p521.md` (5).

**What the shard is about.** One member answers a question about the five tweaked hashes in the BIP reference implementation. The other 39 answer one pinned question each about the P-521 field and SafeGCD code: the hull construction in the bound-checking script; SafeGCD iteration counts and the Jacobi budget; 9x58 and 21x25 limb bounds, carry maxima and magnitude limits; signed30 and signed62 conversion and normalization; field inversion, zero handling and square-root return values; clearing coverage; wire-coordinate decoding; compiler lowering and sanitizer behaviour; and test coverage. Most members pair static reading with a clean-room model; a few compile a verbatim excerpt or the pinned backend in a sandbox. Unless a bullet says otherwise, each invariant holds only at the pinned commit and under the input bounds declared in the pinned headers.

**Standing assumptions.** For the libsecp521r1 members, the prime is `p = 2^521 - 1`, the limb layouts are the committed 9x58 and 21x25 backends selected by `WIDEMUL_INT128` or `WIDEMUL_INT64`, the magnitude contract in `p521/src/field.h` and `p521/src/field_impl.h` is assumed, and `VERIFY`-only checks are distinguished from release behaviour. For [GRV-117040], the reference reads `impl/shrincs.py` at `aba7b302` and the Value Types section of `SHRINCS.md` at the same commit, with caller obligations for the annotated value types taken as stated there.

## Confirmed discrepancies

The shard produced no new finding of its own: all 40 members are null results. Accepted findings already on the graph bound or qualify several invariants below, and one finding remains in review. Each bullet states the finding state and severity returned for it today.

- [FND-156126] (`accepted`, `low`) records that `xmss_pubkey_from_sig`, `xmss_sign` and `hypertree_sign` omit signature and message length checks in the pinned reference; [GRV-117040] extends the same inert-annotation and caller-obligation contract to the five tweaked hashes (`T_sl`, `T_sf`, `T_k`, `F`, `H`) and records that `shrincs_verify` fixes every untrusted length before those routines run.
- [FND-125301] (`accepted`, `medium`), [FND-150413] (`accepted`, `medium`) and [FND-151362] (`accepted`, `medium`) record compiler and target lowering that sends scalar, inverse or multiply operations to libgcc routines branching on secret words on Cortex-M0, AVR and RV64I. [GRV-114489] and [GRV-114492] cite them and limit their constant-time reading to the C abstract machine; [GRV-114496] records the separate source-level sanitizer picture.
- [FND-122272] (`accepted`, `informational`) and [FND-123476] (`accepted`, `informational`) record that the 9x58 multiply and square final fold carry reaches 4096 at magnitude 8 and correct earlier lower bounds; [GRV-114510] derives the exact maximum `M + 4096` and exhibits inputs reaching it, while [GRV-114469] gives the magnitude-1 and magnitude-2 carry figures.
- [FND-123505] (`accepted`, `informational`) records that the 9x58 squaring accumulator peaks at `0.9375 * 2^128` in column 0; [GRV-114496] uses the same 0.9375 figure for the contract maximum and adds the line-labelled sanitizer analysis.
- [FND-125178] (`accepted`, `informational`) records that the 9x58 squaring rows overflow at magnitude 9 rather than magnitude 10; [GRV-114655] confirms the first failing magnitude 9 for both multiply and square and notes that [GRV-114469] and [GRV-114492] treat the magnitude-8 contract only.
- [FND-125847] (`accepted`, `informational`) records that magnitude-32 9x58 limbs reach `2^64 - 64`, not below `2^63`; [GRV-114655] uses that zero-headroom boundary, and [GRV-114789] shows the verifier's bound products stop at `2^64 - 64` and `2^31 - 64` without wrapping.
- [FND-122391] (`accepted`, `low`) records that constant-time SafeGCD omits input-dependent `zeta` from explicit clear blocks; [GRV-114643] instead resolves the shared clear helper and the eight named clears in the 9x58 inverse chain, and does not extend to compiler spills or `zeta`.
- [FND-123609] (`accepted`, `informational`) records that the `zeta` value for input zero reaches the lower bound of the modinv64 `VERIFY` check; [GRV-114645] reproduces `zeta = -1299` and final `f = modulus` for all zero aliases in its clean-room model.
- [FND-121779] (`accepted`, `informational`) records nine production call sites of `p521_fe_half`, not three; [GRV-114577] checks the three `group_impl.h` callers' magnitudes (3 to 2, 4 to 3, 7 to 4) and notes that line 798 never sees magnitude 9.
- [FND-121389] (`accepted`, `informational`) records eleven production call sites of `p521_fe_is_zero` and corrects an earlier `set_bytes_mod` census to five sites; [GRV-114641] matches that five-site census and classifies every wire-facing coordinate decoder as using `set_bytes_limit`.
- [FND-158502] (`accepted`, `low`) records that `p521_jacobi32_maybe_var` can flip the Jacobi sign on non-canonical limbs above `2^30 - 1`; [GRV-114732] covers the 64-bit sibling, whose caller normalizes and rejects zero before the call and whose escape conversion masks limbs to 62 bits.
- [FND-168148] (`in-review`, `informational`) records that C `set_bytes_mod` folds high bits and leaves `P` unnormalized; [GRV-114641] confirms that no wire-facing decoder uses that path, and [GRV-114732] notes that its caller normalizes its own copy before use.
- [FND-108872] (`accepted`, `low`) records that the 21x25 multiply and square inner routines leave the result in an uncleared local array `t`; [GRV-114643] addresses only the 9x58 inverse-chain clears, and [GRV-114785] addresses the output of `p521_fe_sqrt` on failure, so neither covers that multiply local.
- [FND-125883] (`accepted`, `informational`) records that an earlier record placed direct `p521_fe_sqrt` callers in the recovery module and that none exist there; [GRV-114785] enumerates all eight callers of `p521_fe_sqrt` by `git grep` and defines what each does with `*r` on a zero return.
- [FND-134810] (`accepted`, `informational`) records that `secp521r1.h` lines 23-32 omit `P521_MODINV64_N` at line 50; [GRV-114591] re-reads the modinv32 and modinv64 modulus macros and their line positions, and its reusable note records the same macro-placement correction.

## Verified invariants

### 1. BIP reference tweaked-hash length contract

- At `PIN-R4-bip-impl`, `T_sl`, `T_sf`, `T_k`, `F` and `H` each return `sha256(pk_seed || 0^48 || ADRS.serialize() || input)[:16]` with no runtime assertion on any length (`impl/shrincs.py` L414, L430, L446, L462, L478). `Bytes[16]` and the other annotations are inert `typing.Annotated` metadata (L199-207), and the value-type comment (L171-181) plus `SHRINCS.md` lines 482-518 make length satisfaction a caller obligation. Every untrusted length is fixed before a tweaked hash runs: `shrincs_verify` rejects `ctx` over 255 bytes, any public key other than 48 bytes and an empty signature (L1917, L1920, L1927), `slh_dsa_verify` rejects any length other than `SPHX_SIGNATURE_SIZE` (L1671), and the stateful branch bounds the total length and requires the exact FXMSS length (L1940, L1956). Conditions: static reading at `aba7b302` plus an own `hashlib` model of the expression; direct callers outside the reference public API were not surveyed [GRV-117040].

### 2. SafeGCD bound-checking script and hull geometry

- `point_in_ccw_hull` (`verify_safegcd_bound.py` L70-80) is a half-plane membership test for any counter-clockwise convex polygon with at least three vertices and needs no origin condition; `max_ray_scale` (L103-118) is called only on `P_pos` (L214-216), while `P_neg` serves only as an iteration start, an inclusion source or target, and a printed count. An exact-fraction replay converges in 13 rounds to 34 vertices for `P_pos` and 32 for `P_neg`, both strictly convex and counter-clockwise with the origin strictly inside, and all eight inclusion tests hold [GRV-114467].
- Replacing the `<= 0` pop rule in `convex_hull` with a strict `< 0` rule leaves the construction unchanged: both variants converge in 14 rounds to point-for-point identical vertex lists, 34 vertices in `P_pos` and 32 in `P_neg`, and all eight Theorem 1 inclusions hold in both runs. The count asserts therefore pin the hull shape for this seed and contraction factor, not the pop rule [GRV-114468].
- Of the 268 vertices tested by the eight Theorem 1 inclusion checks (L198-211), 64 lie exactly on a destination edge (4, 14, 14, 26, 6 in the first five rules and 0 in the other three) and 204 are strictly inside, with no negative cross product. The inclusive boundary test at L78 is therefore load-bearing, and scaling all vertices by `1/max|g|` leaves the zero count unchanged [GRV-114541].
- Replaying every pass of the L170-188 hull iteration in exact fractions gives strictly convex counter-clockwise `P_pos` hulls of 16 to 34 vertices at all 14 passes with every origin cross product positive; the seed diamond and the single-point `P_neg` start never reach `max_ray_scale` or `point_in_ccw_hull`. After scaling, the final 34-vertex and 32-vertex hulls keep smallest origin cross products 0.0794 and 0.0871, so the three `max_ray_scale` calls at L214-216 cannot trip the assert [GRV-114545].

### 3. Divstep schedules, iteration bounds and Jacobi budget

- The fixed SafeGCD schedules execute 22 x 59 = 1298 divsteps on the 64-bit path and 43 x 30 = 1290 on the 32-bit path, both above the machine-checked 1203 half-delta input-domain bound (margins +95 and +87); the variable-time `VERIFY` ceilings allow 28 x 62 = 1736 and 55 x 30 = 1650, both above the 1505 full-delta ceiling. The `VERIFY_CHECK(++i < MAX_ITERS)` counter sits after the `g == 0` break and admits `MAX_ITERS` chunks, matching the documented footnote [GRV-114489] [GRV-114492].
- Every constant-time outer iteration executes exactly 59 divsteps (64-bit) or 30 divsteps (32-bit), with no shorter first or last chunk; the constant-time drivers call each chunk `CT_ITERS` times in a plain loop. The variable-time loops count down from 62 and 30, so the totals 1298, 1290, 1736 and 1650 follow directly from the header constants and chunk lengths [GRV-114765].
- The 28-call cap for the `eta = -delta` variable-time 64-bit path is a proven worst case, not a measured figure: the path starts at `eta = -1` (`delta = 1`), Bernstein-Yang Theorem 11.2 gives at most 1505 divsteps for `f^2 + 4g^2 <= 5 * 2^(2*521)`, and 28 x 62 = 1736 and the 27-chunk pre-check 1674 both exceed it. The tightest proven cap would be 25 calls; both pinned variable-time callers pass an input already below the modulus, and the 1203 half-delta bound belongs to the separate constant-time path [GRV-114683].
- `modinv32` accepts both `gen_blind` halves, which reduce into `[1, p)` and `[1, n)`: `P521_MODINV32_P` and `P521_MODINV32_N` are 521-bit odd moduli with odd low limbs (`0x3fffffff` and `0x11386409`) and their 30-bit inverses multiply to 1 modulo `2^30`. The 32-bit margin over 1203 is +87, eight steps less than the 64-bit margin +95, so the premise of equal margins fails while both counts remain safe; an independent half-delta model reached at most 1066 steps for `p` and 1069 for `n` [GRV-114591].
- `p521_modinv32_divsteps_30_var` makes strict progress: the sentinel bit in `ctz32(g | (UINT32_MAX << i))` caps `zeros` at `i <= 30`, `g = 0` at entry gives `zeros = 30` and the matrix `(2^30, 0, 0, 1)`, and every loop top after the first strips at least one zero and reduces `i` by at least one, so a call has at most 31 tops. An `eta` sweep over `-1651..1651` (66,083,121 model calls) peaks at 17 tops at `eta = 0`, `f0 = 0x6142834b`, `g0 = 0x1450a03f`, matching a relaxation DP upper bound of 17; two sandbox runs of 3,000,000 trials each under UBSan with `VERIFY_CHECK` active saw maximum 30 zeros, matrix entries within `[-2^30, 2^30]` and no invariant failure [GRV-114592] [GRV-114573].
- No 521-bit input needing between 1121 and 1203 half-delta divsteps was found. The 19/36 pass and 18/35 abort trip table reproduces at the pin: the first 521 branch parities are in bijection with the input bits because the `x`-coefficient `D_j` is odd at every divstep, and the remaining trajectory is forced. A backward beam plus 92,090,524 exact count evaluations hill-climb from hull-pattern prefixes and plateaus at 1083 divsteps for `x mod p` and 1086 for `x mod n`, 36 to 39 steps short of 1122 [GRV-114658].
- The sole `p521/src` caller of `p521_jacobi64_maybe_var` is `p521_fe_impl_is_square_var` in the 9x58 backend (`p521_jacobi32_maybe_var` is its 21x25 twin); on the zero sentinel it falls back to `p521_fe_sqrt` on the same normalized input, an exact full exponentiation, so both paths return the same quadratic-residue predicate. No pinned bound covers the release budget of 57 chunks (3534 posdivsteps) or the 32-bit 110 chunks, so exhaustion can affect cost but not the returned predicate [GRV-114732].

### 4. 9x58 and 21x25 field arithmetic, magnitude limits and carry bounds

- For the 9x58 multiply, the final fold carry in an exact model is 15 when limbs are at most `M`, 63 or 64 when limbs are at most `2M`, 255 at `4M` and 4095 at `16M` (4096 reported at magnitude 8); the column sum is 0.0146 of `2^128` at magnitude 1 and 0.9375 at magnitude 8. Among producers of magnitude-1 values with limbs above `M`, only `p521_fe_half` on a magnitude-1 value reaches that case, and its only such production site (`ellsq/main_impl.h` L69-70) is followed by `p521_fe_normalize_weak` at L83 before any multiply or square [GRV-114469].
- At magnitude 8, the exact maximum of `r[1]` is `M + 4096` (`M = 2^58 - 1`) for both `p521_fe_mul_inner` and `p521_fe_sqr_inner`: `t1` is at most `M` and the fold is at most 4096 because the cap has `c8 >> 57 = 2^70 - 4353` before `t0`. Both attain the bound with witnesses: for the product, `a0 = 16M - 937` and `b1 = 16M - 922829379354471`; for the square, `a0 = 16M - 624239955` and `a1 = 16M - 270590921961765`, with all other limbs at the cap [GRV-114510].
- `p521_fe_equal` requires magnitude at most 1 for `a` and at most 30 for `b` (not 32 for both); under that contract `na = negate(a, 1)` plus `b` keeps the sum at most 32, limbs stay below `2^64` in 9x58 and `2^32` in 21x25, aliasing `a == b` is safe, and no data-dependent branch appears in the source. The model checked 42,000 cases across both layouts with 0 wrong answers; two magnitude-32 inputs were out of contract [GRV-114513].
- The 21x25 `p521_fe_sqr_inner` high-half loop and its `hi_mid < 20` guard enumerate exactly the terms with `i + j = k + 21` for every `k` in 0..20, with the correct squaring multiplicities and no high terms at `k = 20`; the guard is redundant but harmless. Folding by `2^(25*21 - 25*20) = 16` preserves the value modulo `p`; 2,709 model cases at magnitudes 1, 2 and 8 equal `a^2 mod p` and `p521_fe_mul_inner(a, a)`, with no 64-bit accumulator overflow below magnitude 15 [GRV-114542].
- No admissible input wraps the 9x58 or 21x25 multiply kernel when both operand magnitudes are at most 8. Outside that cap the frontiers differ: the 21x25 kernel wraps for 267 of 561 unordered magnitude pairs (first at 14 against 15, 15 against 15, and every pair of 15 or more); the 9x58 kernel wraps when `ma * mb >= 69` for first magnitude at most 16 and wraps its pre-doubled limb for any second operand above 0 from first magnitude 17. Every pair wrong on 21x25 is wrong on 9x58, while 323 of 1,089 ordered pairs are wrong on 9x58 only [GRV-114653].
- Comparing 12 `p521_fe_*` `VERIFY` magnitude caps with upstream, ten are textually equal and `add_int` is equal in effect; `p521_fe_half` is tighter (16 versus 31) and no cap is looser. A model of both layouts at each cap and one step past it confirms no wrap at the cap, while one step past 9x58 fails for multiply and square at 9, add and `mul_int` at 33, and 21x25 first fails multiply and square at 15 and `mul_int` at multiplier 65 [GRV-114655].
- The 32-bit `p521_fe_sqr_inner` reads `a[]` only inside the `k = 0..20` accumulation loop, writes only to its local `t[21]`, and writes `r[]` only at L80-82 after the last read of `a[]`; in-place `r == a` is safe without caller staging, and an executable comparison of verbatim L38-83 found zero mismatches on fixed boundary and 50,000 random inputs [GRV-114670].
- Both `p521_fe_impl_verify` variants widen `2 * magnitude` before multiplying: the outer verifier caps magnitude at 32 first, so the `int` product is at most 64, then 9x58 casts to `uint64_t` and 21x25 to `uint32_t`. The largest products are `2^64 - 64` and `2^31 - 64` (and top-limb products `2^63 - 64` and `2^27 - 64`), none wraps, and `get_bounds` uses the same casts and products [GRV-114789].
- The declared magnitude `(m >> 1) + 1` after `p521_fe_half` is a safe bound: with input limbs up to `2mM`, the added `p` limb is at most `(2m+1)M`, and the shifted limb plus carried bit is at most `(m+1)M`. The declaration allows `(m+1)M` for odd `m` and `(m+2)M` for even `m`, so it is tight for odd and half a step loose for even; at `m = 16` it allows `18M` against a true maximum of `17M`, and the three `group_impl.h` callers pass magnitudes 3, 4 and 7 and get 2, 3 and 4 [GRV-114577].

### 5. Signed30 and signed62 representation, normalization and inversion

- The 21x25 `to_signed30` and `from_signed30` conversion pair is exact on all 521 bits: the buffered-bit counts cycle 0, 25, 20, 15, 10, 5 (never above 25) in one direction and 0, 5, 10, 15, 20 in the other, keeping the 64-bit accumulator below `2^50` in both directions; the signed30 top limb is at most 11 bits (2047), and all three callers normalize first. A clean-room uint64 model over 40,528 values (including 0, 1, `p - 1` and every single-bit element) gave 0 mismatches and peak accumulator width 50 bits [GRV-114474].
- The 9x58 and 21x25 `p521_fe_inv` wrappers return the same canonical result on every unnormalized magnitude-32 input, including all zero representations: both copy and normalize the input before converting to signed62 or signed30 and running SafeGCD modulo the same prime `p`, and both set output flags from the same formulas. Zero representations map to zero, and a zero carried with nonzero magnitude gets magnitude 1 and normalized 1 on both layouts. Conditions: static composition of the wrappers with the cited normalization and SafeGCD parity records; no differential run was performed [GRV-114562].
- The 9x58 constant-time `p521_fe_impl_inv` returns `a^(p-2) mod p` on 0, 1, `p - 1`, `2^520` and unnormalized multiples of `p` up to magnitude 32; `inv(0) = 0` is specified in `modinv64.h` and tested. A clean-room model of the whole path matched `pow(a, p-2, p)` on 3,011 inputs, with 0 mismatches; on zero aliases the final `f` is the modulus and `zeta` reaches `-1299` exactly, while the nonzero edge values exercise both signs in `normalize_62` [GRV-114645].
- No release-build caller rechecks `g == 0` or `x * x^-1 == 1` after constant-time SafeGCD: every post-loop check in `p521_modinv64` and `p521_modinv32`, and the `p521_fe_inv` and `p521_fe_inv_var` wrapper checks, is a `VERIFY_CHECK` that expands to nothing without `-DVERIFY`. The variable-time paths break at runtime on `g == 0` but never check `|f| == 1` in release builds; no production caller adds a post-check. The proof assumptions (odd `f0 = p` or `n`, `0 <= g0 <= f0`, and schedule at least 1203) are the only release-time guard [GRV-114491].
- `p521_fe_from_signed62` requires non-negative 62-bit limbs with `v[8] < 2^25`, and both `p521_modinv64` and `p521_modinv64_var` satisfy it: each ends through `p521_modinv64_normalize_62`, whose unconditional postcondition is value in `[0, modulus)` with limbs in `[0, 2^62)`, and `value < 2^521 - 1` forces `v[8] <= 2^25 - 1`. A model over 37,800 values confirmed the postcondition, the exact `v[8] = 2^25` failure boundary and the `f = -1` negation branch; the requirement is real and always met [GRV-114700].
- At the end of `p521_modinv64_var`, `update_fg_62_var` masks all limbs except the top to `[0, 2^62)`, so the top limb alone carries the sign of `f` for every final length, and a length cut ORs `0` or `-1 << 62` into the new top limb with the same sign. Thus `f = +1` has top limb 0 or 1, `f = -1` has top limb -1, and the zero-input case `f = modulus` has a positive top limb; `normalize_62` negates exactly when `f = -1` [GRV-114766].
- The shared `P521_FIELD_REPR_IMPL_H` guard is deliberate mutual exclusion: `field_impl.h` selects exactly one of the 9x58 and 21x25 implementation headers under the same macro that `field.h` uses to select the matching struct, and a direct mismatched include fails visibly at compile time through `modinv32.h` `P521_MODINV32_LIMBS` or the `modinv64.h` error. A full-tree census found no other includers [GRV-114605].

### 6. Cryptographic helpers, decoding, clearing and aliasing

- The 66-byte `proj_blind` in `p521_ecmult_gen_blind` has exact distribution `P(1) = 258/2^528`, `P(r) = 129/2^528` for `r` in 2..127, and `P(r) = 128/2^528` for `r` in 128..`p - 1`; the total variation distance from uniform on `F_p*` is `(2^522 - 258) / (2^521 * (2^521 - 2)) < 2^-520`, so the 528-to-521 Mersenne fold and zero-to-one remapping introduce no meaningful projective bias [GRV-114532].
- All 14 non-test `p521_scalar_cmov` call sites pass a strict 0/1 flag in both `scalar_impl.h` and `scalar_low_impl.h`: 11 pass a C logical negation, `p521_scalar_is_zero` and `p521_scalar_set_b66` overflow return 0 or 1, and `p521_scalar_is_high` forwarded through `p521_scalar_cond_negate` returns 0 or 1. No nonzero count above 1 can reach the cmov mask [GRV-114533].
- Every 66-byte wire-facing coordinate decoder in `p521/src` uses `p521_fe_set_bytes_limit`, which rejects the encoding of `x = p` in both backends and accepts `x = p - 1`; `p521_fe_set_bytes_mod` is confined to five internal production sites (blinding, ECDSA `r` comparison, two Elligator decodes and an encoder-side sample), none a canonical wire coordinate [GRV-114641].
- In the 9x58 translation unit, `secp256k1_memclear_explicit` resolves to the shared `static inline` definition in `src/util.h`; there is no `p521/src/util.h` and no alternate definition. The helper calls `secp256k1_memzero_explicit` with GNU `memset` plus volatile asm barrier, MSVC `SecureZeroMemory`, or a volatile function-pointer `memset`, and the inverse chain has eight clear invocations (one in `normalize_62`, five in `p521_modinv64`, two in `p521_fe_impl_inv`) all passing full object sizes [GRV-114643].
- On a non-residue, `p521_fe_sqrt` returns 0 with `*r = a^(2^519)` of magnitude 1 and `r^2 = -a`; it neither clears `r` nor returns the input. All eight callers either ignore or overwrite `*r` on a zero return: `set_xo_var` fails with `y` unusable and callers check its result, Elligator overwrites `y` on its second square root, and the three Elligator branches return failure without using the output. A model over 2,008 inputs matched the Legendre symbol and `r^2 = -a` on every zero return, and `tests.c` pins `r^2 = 1` for `a = -1` [GRV-114785].
- The `n >= 64` branch of `secp256k1_u128_rshift` is exact for every `n` from 64 to 127 (`lo = hi >> (n - 64)`, `hi = 0`), and the signed variant handles the low word likewise; an executed C test reported 0 mismatches over 2,568,192 cases per function. No `p521/src` field, scalar or inverse path reaches the branch: the p521 code shifts by 57, 58 and 62 only, and the vendored upstream `field_5x52` and `scalar_4x64` code uses 64 [GRV-114748].
- The two 21x25 `p521_fe_mul_inner` and `p521_fe_sqr_inner` kernels leave the result in an uncleared local array `t`; the accepted finding concerns that residue, while the shard's aliasing check confirms only that the 32-bit square reads `a[]` before writing `r[]`. Related clearing evidence is limited to the 9x58 inverse chain [GRV-114670].

### 7. Tooling, sanitizers, fixtures and build boundaries

- Adding clang's `unsigned-shift-base` and `unsigned-integer-overflow` checks to the p521 tests or fuzzer would not run clean because of intended wraps in packing shifts, cmov and half masks, the divstep loops and conversion helpers; 13 functions need exemption. The limb arithmetic itself had 0 hits in 6,063,510 modelled operations within the magnitude contract, and the checks see limb values rather than magnitudes: at magnitude 9 they flag an oversized 9x58 square 5,000 of 5,000 times, while a sum of nine normalized elements is not flagged [GRV-114496].
- The struct `uint128` limbs match native products with an exact worst-case accumulator bound of 93.75% of `2^128` at magnitude 8, already established by prior records. CI runs struct checks, a `-DVERIFY` struct variant and three-backend Valgrind constant-time tests, while ASan/UBSan and libFuzzer run on the default backend rather than a forced struct build; MSVC `_umul128` and `__umulh` intrinsics remain a separate untested boundary [GRV-114548].
- Available group fixtures exercise nonzero products with higher-magnitude operands through final affine coordinates: the scalar-2 doubling of the generator in `tests.c` L476-491 and the zero-X point doubling in L522-531 each pass independent stored point expectations, and 19 of the 20 fixed scalars trigger a finite doubling. Neither fixture records the intermediate field product or peak accumulator, and the direct field vectors compare normalized serialized outputs rather than an independent high-magnitude product [GRV-114470].
## Unverified boundaries

- The rejected member [GRV-114473] reports that per-function field magnitude limits exist only as `VERIFY_CHECK`s in `field_impl.h` (8 for multiply, square and square root; 16 for half; 31 for negate; 15 for `sub2`; 1 and 30 for equal), while `field.h` states only the global range `[0, 32]` and the `tests.c` comment names three of them. Because the record is `rejected`, this reading is not a verified invariant; it leaves open whether any production caller exceeds a per-function magnitude limit and whether the scattered documentation is a specification discrepancy at the pinned code.
- The hull and inclusion records [GRV-114467] [GRV-114468] [GRV-114541] [GRV-114545] are exact models of the pinned construction; the repository script was read but not run, and steps after line 250 (bound search and header iteration counts) were not examined [GRV-114467] [GRV-114468] [GRV-114541] [GRV-114545].
- The magnitude-8 carry and wrap results [GRV-114469] [GRV-114510] [GRV-114513] [GRV-114542] [GRV-114653] [GRV-114655] are models of the pinned C with controls, not compiled executions of the pinned tree; reachability of the extremal inputs through real call chains, the 32-bit path where not stated, the struct 128-bit path and squaring kernels were explicitly left out.
- The divstep searches in [GRV-114658] and the 32-bit trials in [GRV-114573] are sampled, model-based or hill-climbing evidence; they found no input in the 1121-1203 range and no progress violation but do not prove the range empty or cover every input pair. The Jacobi release budget in [GRV-114732] has no pinned convergence bound, and the record notes that an instrumented run was outside its environment.
- The compiler, clearing and sanitizer records [GRV-114496] [GRV-114548] [GRV-114643] [GRV-114748] rest on source reading and targeted models or sandbox tests; no full clang run, MSVC intrinsic test, compiler-spill inspection or non-x86_64 target build was performed. The accepted lowering findings above bound what source-level constant-time statements can claim.
- The 9x58 inverse-chain records [GRV-114491] [GRV-114562] [GRV-114645] [GRV-114700] [GRV-114766] are static readings, compositions of prior proved records or clean-room models; no compiled `VERIFY` or differential run was performed under this shard. The multiply-local residue in [GRV-114670] and the accepted finding on that residue remain outside these checks.
- The wire-decoding census [GRV-114641] and caller audits [GRV-114533] [GRV-114785] cover the pinned tree by text search and static classification; dynamically constructed calls, out-of-tree callers and a proof that Elligator always finds a square were not checked.
- The BIP-reference member [GRV-117040] is static reading plus an own `hashlib` model of the hash expression; the reference itself was not executed, and direct callers of internal routines outside the public API were not surveyed.

## Method

Author `deepseek-v4.1-flash-1214` through the Builder gateway (`opencode`) for task `TASK-946999` / lease `LSE-211782`. The synthesis read the work packet, all 40 member records in the pinned clone, the MCP `context_pack` and `topic_synthesis` answers, and the current state and severity of the cited prior findings. No subagents were used; this is a graph-curation synthesis with no finding claim. Citations point to the pinned records as merged; no upstream code was built or executed for this digest.
