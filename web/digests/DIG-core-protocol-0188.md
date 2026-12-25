---
id: "DIG-core-protocol-0188"
type: "web-digest"
title: "P-521 SafeGCD and field helper invariants, and SHRINCS counter and parameter records"
summary: "40 null results: 35 on libsecp521r1 field helpers and 30/62-bit SafeGCD and Jacobi routines at 5576d1da, 5 on the SHRINCS reference code and parameter scripts at aba7b302. No discrepancy is reported; 39 records are accepted and one (GRV-113521) is rejected."
authors: [12143774]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
license: "MIT"
task: "TASK-944929"
lease: "LSE-203916"
baseline: "R4"
created: "2026-12-22T11:02:33Z"
updated: "2026-12-22T11:02:33Z"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-meta-stateful-params"
themes:
  - "protocol-invariants"
  - "field-arithmetic-bounds"
  - "safegcd-inversion"
  - "stateful-parameters"
links:
  - type: "about"
    target: "COD-bip-impl-meta-stateful-params"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "6b15b4a02e0b02c5ea0a74c4d4dd6559f4afe4db5bc12ba8fb0d9153541caff2"
records:
  - id: "GRV-086657"
    sha256: "8c21d9880819cb04c7624409d8c803c899a621b9c029d1213de912e0b7f0eca0"
    state: "accepted"
  - id: "GRV-086661"
    sha256: "ffbdb72a2e850d40a945a6d06ba4b5afd8515266aa839d60dea9d65be2c25f16"
    state: "accepted"
  - id: "GRV-086662"
    sha256: "9f340e7792bbeee42f3c3526b66a3ac209813e157d4b902e33db83fcda26e0ee"
    state: "accepted"
  - id: "GRV-086669"
    sha256: "9188f1897ce03aed3c0654ba4ec161f2d65890ee04dfa01080878591a44b5b2b"
    state: "accepted"
  - id: "GRV-086689"
    sha256: "a3a148612222b762ff54d23cf9d798ed50c975f539926e4671b04ad8cba8fcd4"
    state: "accepted"
  - id: "GRV-086695"
    sha256: "3761fade82f618c1e413527fa40df15ae9a7ecbf631e28e0d75e2eb8bf3f1643"
    state: "accepted"
  - id: "GRV-086696"
    sha256: "0d25db34cc2fdca31c7e65fba79b451e6c4f61f2526c9f2ea3f0a01897c3f5f1"
    state: "accepted"
  - id: "GRV-086730"
    sha256: "6d6c949b70104a847b654055475dbd31398a60b9518d85246fe058c26efcca9e"
    state: "accepted"
  - id: "GRV-086756"
    sha256: "5f5720828a9803550bf8978b761bf2c568ee7a652580e8a435b70d62a6366445"
    state: "accepted"
  - id: "GRV-086767"
    sha256: "d0535c56aa14dccf0496f6f03d3828b18a90ffa3a0cf391280c16cb5817c4a37"
    state: "accepted"
  - id: "GRV-086847"
    sha256: "6a19d7597414c27fcce6f953fc6845ba64d55140af02c129c15405cc58a9174a"
    state: "accepted"
  - id: "GRV-086866"
    sha256: "c661dfbe78aa663ff2fb0dd951d74b26b034198f0c073b78dbc9b9ecbe8aa13c"
    state: "accepted"
  - id: "GRV-086918"
    sha256: "8a74c2e8eb590c6fb513620452c3de2d1d641f83071cf50d2d7cae93ad986f93"
    state: "accepted"
  - id: "GRV-086942"
    sha256: "3f547f783f27c574140e78aace6aab0a1a1185e4d78044bbaebc52085c21a756"
    state: "accepted"
  - id: "GRV-086977"
    sha256: "4a07514b029417ef5b5fbe2e8ba9c8409fdf59d94f91e80cce4ee16eba8b1827"
    state: "accepted"
  - id: "GRV-087076"
    sha256: "546b1911d6b325403eb198bec6faa68a8436f583e2b4d7866d52fe5e739d2d6e"
    state: "accepted"
  - id: "GRV-087077"
    sha256: "6708a9be7e1b1a8a1d77733454da9a68c4dc23300a7158129cf3fbf904019e63"
    state: "accepted"
  - id: "GRV-087078"
    sha256: "1aeefb7db23d608064cf579e7a38805f03cecd3f572768980351c9cd03650fbe"
    state: "accepted"
  - id: "GRV-087079"
    sha256: "1091fc26b50239ff9b3fa2a1893a80798ba20e189ddf113c3a1425f7fbe1e893"
    state: "accepted"
  - id: "GRV-087080"
    sha256: "55d301896165020e42525199c2e3f7488cb41d6e52de501bd224a0b20258198b"
    state: "accepted"
  - id: "GRV-087082"
    sha256: "1f83e46b610b12d0c37a7ca9d709c0337257fdc66647df274d8700e8e80cef4b"
    state: "accepted"
  - id: "GRV-087083"
    sha256: "c0bf6131be2cc2c61e97659be9a84df82bed4867845ac198bbc28a13f83dba73"
    state: "accepted"
  - id: "GRV-087084"
    sha256: "efeeb2c84cf7da3af4847a1f394bf7168da5399b16a4d332e4051e49d6a2bdfa"
    state: "accepted"
  - id: "GRV-087086"
    sha256: "19d814ee977514c2bc218c40e1ffaf4bd89a02f8f03b4f7619da97e3cf905974"
    state: "accepted"
  - id: "GRV-087087"
    sha256: "9501779db4ab0e07993938cf64c5889f38581cd7c790c3955b4b8b1a82c8bcb2"
    state: "accepted"
  - id: "GRV-087089"
    sha256: "b810cfde8ad41ccf2fbc637539e6607dbe3374213b93512c84637b0f7b4a816d"
    state: "accepted"
  - id: "GRV-087090"
    sha256: "f52e5aa7503d24533f87da127438bbaee972c8e6c2ba6da59b1df0888c6ce837"
    state: "accepted"
  - id: "GRV-087091"
    sha256: "6b4bb5a162bdf9b0adf15f214e1249a705cb200e992ffbbc33d80c2f627c3683"
    state: "accepted"
  - id: "GRV-087092"
    sha256: "98ab9ac711f74c20a60fea0f685d568f73e0a29cda5601044a8c76ddd5689deb"
    state: "accepted"
  - id: "GRV-087095"
    sha256: "c3ad5bfedfd019c1c7d7e73a7cae241f5a5e7bdd3139b5f122b51d5c43a3a5a9"
    state: "accepted"
  - id: "GRV-087096"
    sha256: "5f7284ac3b475c02b8817f074f77057b8bc9d706565e5690790e3656888deb33"
    state: "accepted"
  - id: "GRV-087099"
    sha256: "92942f7db58082b8e921bb8a5f145760aac8ab92bccec0b54ff9f88cbb5636e5"
    state: "accepted"
  - id: "GRV-087101"
    sha256: "42bb3276941293785a6944d5b65ea169b4a30b8ba473ddff197fb35c2559f16d"
    state: "accepted"
  - id: "GRV-087102"
    sha256: "dbffa22307e2602c52baefb806eeaffec11926d2bc6c315cbead5ae924064dd5"
    state: "accepted"
  - id: "GRV-087103"
    sha256: "9b554384505501185e5720b0fd92ef5fe09e8e60785fd9ce734ab0e298096f61"
    state: "accepted"
  - id: "GRV-113296"
    sha256: "1780191dd9eb832b4ca685342c2594bcaae046984dd36500a9e1164166c53721"
    state: "accepted"
  - id: "GRV-113337"
    sha256: "b590c8075bdddd277f68106dedf20b9933f9c247bcc65c77997a05078c54d9b5"
    state: "accepted"
  - id: "GRV-113384"
    sha256: "d632da1efc938ea33c49d3f6827b0362409eff6e38f247204d65a39a59bd180c"
    state: "accepted"
  - id: "GRV-113458"
    sha256: "9a5b2952058024cac2b58529da02515128fa06c342bb57302f33eaae41117607"
    state: "accepted"
  - id: "GRV-113521"
    sha256: "1d5822b043d18894bf0203d5a23d01071236fbd63ccb13f1cf4d08b2887bcd91"
    state: "rejected"
---

# P-521 SafeGCD and field helper invariants, and SHRINCS counter and parameter records

## Scope
This digest covers the 40 records assigned to `DIG-core-protocol-0188`. All of them are null results. 39 are in state accepted and one, [GRV-113521], is rejected. None carries a severity.

- 35 records concern `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`). 34 have the subject `COD-ext-libsecp521r1-field-safegcd` and one, [GRV-086730], answers `TASK-088399`. They cover the field-element helpers of both limb layouts (9x58 and 21x25), the 30-bit and 62-bit SafeGCD inversion and Jacobi routines, and the VERIFY-only helpers next to them.
- 5 records concern the SHRINCS reference implementation `impl/shrincs.py` and the scripts under `impl/meta/` at `aba7b302` (`PIN-R4-bip-impl`): the digest target [COD-bip-impl-meta-stateful-params], leaf selection, the value-type note and the parameter model.

What the records verified is listed below with the conditions each one states. Where a record only attempted a check, or relies on an earlier record, this digest says so.

## Confirmed discrepancies
- None. All 40 member records are null results, and no finding is a member of this digest.

## Verified invariants

### Field-element helpers (both limb layouts)
- `p521_fe_impl_cmp_var` only reads its inputs and returns 0 when both arguments are the same element. For its statement that only public verification inputs reach this variable-time comparison, the record relies on the earlier caller audits `GRV-076999` and `GRV-075648` ([GRV-086657]).
- `p521_fe_set_int_unchecked` sets `magnitude = (a != 0)` and `normalized = 1` after either backend stores `a <= 0x7FFF` in limb 0 and zeroes the upper limbs. This is static reading only ([GRV-086669]).
- With an input of magnitude 1 to 32, the 9x58 `p521_fe_impl_normalize_weak` leaves the top limb at most `2^57 + 62`, inside the magnitude-1 bound. `p521_fe_impl_add_int` and the 9x58 multiply and square keep their bounds on such inputs. The record checked this with its own Python model of the limb bounds ([GRV-086662]).
- The `p521_fe_normalize_weak` wrapper sets magnitude 1 and leaves `normalized` unchanged. Its 25 call sites in `group_impl.h` and `ecmult_impl.h` pass the result only to operations that accept magnitude 1, and never to `is_zero`, `is_odd`, `cmp_var`, `get_bytes` or `to_storage`. This is static reading ([GRV-086689]).
- `p521_fe_impl_is_zero` ORs the raw limbs, so it would not recognise the unreduced value `2^521 - 1`. Its five in-scope callers pass normalized elements. The record marks this as already known from `GRV-071471` and adds the list of callers ([GRV-086695]).
- For the three boundary loads in `tests.c` (lines 105, 116 and 122), full normalization changes the low bit for two of the inputs. For two of the three loads, the last input byte does not predict the stored low bit. The tests do not call `is_odd` on the raw loads ([GRV-086696]).
- `p521_fe_impl_normalizes_to_zero` and its `_var` form only read their argument, and all 23 library call sites pass a non-null pointer ([GRV-086756]).
- The same predicate returns 1 for every in-box multiple `m*p` with `m = 0..64`, including `2p` and `3p`, and returns 0 for nearby non-multiples, in both layouts. The record compiled the pinned headers with VERIFY and also used an exact-integer model. It marks the result as already known from `GRV-074034` ([GRV-086866]).
- The record compiled the library to assembly in 48 builds: GCC 14.2 and Clang 19.1.7, eight targets that use the 21x25 layout, three optimisation levels. In none of them does line 126 of the 21x25 zero test have a conditional branch on its operands. Nothing was assembled or run ([GRV-086977]).
- `p521_fe_add_int` requires `0 <= a <= 0x7FFF` and magnitude at most 31 before the addition, which leaves more than `2^59` of headroom below `UINT64_MAX`. All four call sites pass the constant 1 ([GRV-086767]).
- In the 21x25 `p521_fe_impl_half`, the mask `-(r->n[0] & 1)` is well defined on `uint32_t` and adds exactly `2^521 - 1` to an odd input ([GRV-087090]). The limb shifts that follow divide exactly by two ([GRV-087091]).
- The same function can turn a normalized odd input into a limb of `0x02ffffff`. That value is within the unnormalized magnitude-1 bound the wrapper records, and the callers either accept that magnitude or normalize before serialisation ([GRV-087087]). At the enforced magnitude limit of 16, the limb sums stay far below `UINT32_MAX` ([GRV-087089]).
- The 21x25 `p521_fe_impl_is_square_var` normalizes before its zero test, so it treats `2^521 - 1` as 0 and returns 1 ([GRV-087084]).
- When the 32-bit Jacobi routine stops at its iteration cap, `is_square_var` falls back to `p521_fe_sqrt`. The cap is 52 blocks in VERIFY builds and 110 otherwise. In the record's Python run over 400 random inputs, 124 needed more than 52 blocks and none needed more than 110 ([GRV-087086]).

### Conversion to and from the 30-bit SafeGCD form
- `p521_fe_from_signed30` has two callers. Both run right after `p521_modinv32_normalize_30`, which leaves every limb in `[0, 2^30 - 1]` and the value in `[0, p)` ([GRV-087076]).
- The tail loop of `p521_fe_from_signed30` ends with `in == 17` and `bits == 10`, and the top limb fits `P521_FE_TOPM` without losing a set bit ([GRV-087077]). The `(uint64_t)(uint32_t)` cast zero-extends each limb ([GRV-087078]).
- `P521_MODINV32_P` encodes `2^521 - 1` exactly as 17 limbs of `0x3fffffff` followed by `0x7ff` ([GRV-087079]). `P521_MODINV32_P_INV30 = 0x3fffffff` is the positive inverse modulo `2^30`, which is the value the cancellation in `update_de_30` requires ([GRV-087080]).
- 18 limbs of 30 bits cover both 521-bit moduli. The top-limb values in `mul_30` and `normalize_30` stay inside `int32_t` ([GRV-087095]).
- The 21x25 `p521_fe_impl_inv` and `inv_var` normalize before the conversion, so `2^521 - 1` reaches `p521_modinv32` as 0 ([GRV-087082]). `p521_fe_impl_inv(0)` runs the fixed 43 blocks and returns 0, a case that `ctime_tests.c` also exercises ([GRV-087083]).

### SafeGCD and Jacobi routines
- In `p521_modinv32_posdivsteps_30_var`, the update `g += f*w` leaves `f` unchanged and preserves the Jacobi symbol. The low bits of `g`, including `g mod 8`, change by design. The record ran a verbatim-C harness with VERIFY and found no mismatch against two independent references ([GRV-086661]).
- The entries of the 30-bit transition matrix stay within `[-2^30, 2^30]` in all three 30-step builders ([GRV-087092]). So `p521_modinv32_abs`, which checks `v > INT32_MIN` before it negates, never receives `INT32_MIN` ([GRV-087096]).
- In `p521_modinv64_divsteps_62_var`, the shift counts stay at most 62 and the matrix entries stay in `[-2^62, 2^62]`, so the `int64_t` casts are exact. The record marks this as already known from `GRV-075286`, `GRV-074982` and `GRV-078264` ([GRV-086847]).
- With factor -2, the top accumulator of the VERIFY-only `p521_modinv64_mul_62` is `-2^26` for both moduli. It cannot leave `int64_t` for inputs that pass the limb checks. The record marks this as already known from `GRV-078136` ([GRV-086730]).
- `p521_modinv32_posdivsteps_30_var` holds only scalar locals derived from public inputs. At this commit its call chain reaches only test code. The library clears locals only in its constant-time inverse paths. This is static reading ([GRV-086942]).
- The four VERIFY checks at lines 232-235 of `p521_modinv64_divsteps_62_var` hold on every correct run. They do not read `eta`, they cannot see a matrix deviation that vanishes modulo `2^64` against `(f0, g0)`, and they are skipped on the exit pass. In the record's own model, with one transient change to the routine's state in each of 100,000 runs (a flipped bit, a negated `eta` or a changed `i`), no run returned a wrong inverse without some check firing ([GRV-086918]).

### VERIFY-only helpers of the 30-bit routines
- The helper block at lines 20-57 of `modinv32_impl.h` is compiled only with VERIFY, and the library build rules do not define VERIFY ([GRV-087099]).
- `P521_SIGNED30_ONE = {{1}}` zero-initialises the other 17 limbs ([GRV-087101]).
- `p521_modinv32_mul_30` reads each limb before it writes that limb, so `r == a` is safe ([GRV-087102]). It reads no limb out of bounds for any `alen`, and all 48 call sites pass 18 or a length kept in `[1, 18]` ([GRV-087103]).

### SHRINCS reference implementation and parameter scripts
- `StatefulParameterSet` takes the largest trailing digit as `2^b - 2^pad`, which matches the `WOTS_C_CONSTANT_SUM` term in `impl/shrincs.py`. In the record's own count for widths 1 to 10, its target is a mode of the index sum: 240 at the deployed width 4. The record marks this as already known from `GRV-097320` and `GRV-104682` ([GRV-113458]).
- A SHRINCS key has one FXMSS tree and one state counter. `shrincs_sf_leaf_select` maps that counter to one leaf position, or to the stateless fallback, which keeps no counter ([GRV-113296]).
- The key holds no counter, and distinct usable values of the caller's `state_ctr` select distinct leaves. The docstring makes it the caller's duty not to reuse a counter for different messages. The record marks this as already known from `GRV-045655` and `GRV-040703` ([GRV-113384]).
- No entry assertion in `impl/shrincs.py` fails for inputs that meet the annotations of `shrincs_keygen`, `shrincs_sign` and `shrincs_verify`, because each boundary is checked before the assertion. The record marks this as already known from `GRV-104160` ([GRV-113337]).

## Corrections and disagreements in the inputs
- [GRV-086661] corrects the rationale of an earlier draft, which called `g mod 8` invariant. It keeps the no-defect conclusion and supports it with a different argument.
- [GRV-086756] corrects an earlier draft's count of call sites (13 to 23) and two blob IDs. It did not re-run that draft's 200,000-call harness, so those totals are reported but not confirmed. [GRV-086866] corrects a blob ID of the same kind.
- [GRV-086847] says the earlier wording of `GRV-072003`, that `zeros == 62` occurs only on the first pass, is incomplete. The bound itself stands.
- [GRV-086918] disagrees with its task's premise that lines 232-235 catch every mismatch.
- [GRV-087086] found no random input above the production Jacobi cap of 110. [GRV-086661] reproduces the input `2^510 - 1`, which needs 114 blocks and so takes the `p521_fe_sqrt` fallback (the case of `FND-122138`). The two results concern different inputs and are kept side by side.

## Unverified boundaries
- [GRV-113521] argued that `SHRINCS_SECURITY_BITS = 128` is a message width and that `compute_sigma` ignores `tsec`. The record is rejected, so this digest does not count its statements as verified.
- It is still open whether the production Jacobi cap of 110 blocks rests on a proven bound. [GRV-086661] asks this question, and [GRV-087086] notes that no deterministic vector forces the fallback in non-VERIFY builds.
- Several 21x25 or 32-bit results were not repeated for the 9x58 layout or the 64-bit routines: the compiled-branch census ([GRV-086977]), the local-variable and caller audit ([GRV-086942]) and the precision budget of the 64-bit Jacobi routine ([GRV-086661]).
- [GRV-086918] did not compile the C code. It also did not test whether the test suite rejects the two code mutants that passed all of its modelled checks.
- [GRV-086977] did not measure the predicated instructions that GCC emits for Cortex-M3 and Cortex-A7. Which of those instructions execute differs between inputs.
- The caller statements in [GRV-086657] and [GRV-086942] are a census at one commit. A later caller with different inputs would need a new check.

## Method
Each member record was read in full from `upstream/main`. Each `sha256` was recomputed with the repository's record-hash rule and matches the packet, and `inputs_merkle_root` was recomputed from the 40 tuples. The member records used different methods:
- [GRV-086661] and [GRV-086866] ran pinned C code in their own harnesses.
- The records from [GRV-087076] to [GRV-087103] report a C89 harness with an undefined-behaviour sanitizer plus Python checks.
- [GRV-086977] compiled to assembly only.
- The others read the source or used their own models.

This digest only reports what the records state. It adds no analysis of its own.
