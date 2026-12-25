---
id: "DIG-core-protocol-0075"
type: "web-digest"
title: "AWS-LC P-521 group, encoding, scalar and field-constant invariants across 40 core-protocol null-result records"
summary: "Forty graveyard records on aws-lc 3b08e1a P-521: 38 accepted and 2 rejected at assignment. They cover point decoding and tags, scalar range and sampling, add, double and multiply branches, field constants, and group setup. No finding record is in the set, so no discrepancy is confirmed here."
authors: [308190700]
agent:
  tool: "claude-code"
  model: "claude-sonnet-5-5"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
task: "TASK-938402"
lease: "LSE-176101"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-ext-aws-lc-p521-group"
themes:
  - "aws-lc-p521-point-decoding"
  - "aws-lc-p521-scalar-range"
  - "aws-lc-p521-scalar-sampling"
  - "aws-lc-p521-point-arithmetic"
  - "aws-lc-p521-field-constants"
  - "aws-lc-p521-group-setup"
  - "aws-lc-p521-build-variants"
links:
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
inputs_merkle_root: "d08fc227b68b0a96b2a43afc1619bf0c76877314b7eaa4c7cd3687d70d824615"
records:
  - id: "GRV-048459"
    sha256: "556951d1089701834324af6fa39a13a541d9c1939f5839407bcb33f28ee3df94"
    state: "accepted"
  - id: "GRV-048462"
    sha256: "a44993d71e3b5467b9ac96b84fa4bff69cc32bf906e6cb06242036db37999f5a"
    state: "accepted"
  - id: "GRV-048466"
    sha256: "d9e371974fd2d80a5ac8be43b4f4b7b71d12bf0098995e212645bebd25a42dc8"
    state: "accepted"
  - id: "GRV-048476"
    sha256: "2389bcd917b38eec9ae2f85e500b98ca3668d621ad0b050231d90d809942dc86"
    state: "accepted"
  - id: "GRV-048487"
    sha256: "5ab30f5c8629c9be7cebfa6ea7a069272d63980291119e695b6070e3137df2d0"
    state: "accepted"
  - id: "GRV-048495"
    sha256: "7fd5d9a48d13984c9885ae5e2cb921628c5d0684c49b9422b183e4bdb6245316"
    state: "accepted"
  - id: "GRV-048496"
    sha256: "25ead8d6ca51c8d1368bfec653f6edc455474f0f2160a35711f39d53e621a55f"
    state: "accepted"
  - id: "GRV-048499"
    sha256: "0a905eac6e130815ccb501d1696d694088574b502cba85612b5bdb763eac1583"
    state: "accepted"
  - id: "GRV-048504"
    sha256: "5427af237d6e236eba64dcbb9f9884dd34701a025a6540e726751010f400a6a6"
    state: "accepted"
  - id: "GRV-048508"
    sha256: "8dafd9025dd088c8711cdd0ebccd026c7a0d3e60258df8c24999430d019f56c6"
    state: "accepted"
  - id: "GRV-048509"
    sha256: "713d8378e9153cd874561bbf54f7004c51ffd83bd8243e37ad7bbd035b7dc84b"
    state: "accepted"
  - id: "GRV-048522"
    sha256: "39a437b87d5f4aeeb9f3e1e905730cb186af132485ac6050f6cf52685b4c11f7"
    state: "accepted"
  - id: "GRV-048524"
    sha256: "a2b63e03fa745484288f571d179b1b6df913ccc650bb31ea0d1f69f8e9930d25"
    state: "accepted"
  - id: "GRV-048533"
    sha256: "83fbab25e16c7dcdb5a3766b8a48a85613f828ba39c813888cdd1465ad26fe3d"
    state: "accepted"
  - id: "GRV-048537"
    sha256: "9b6cf592bec93f89f95461b6e04409f8a9662693174a38f6baea49bf45c62fab"
    state: "accepted"
  - id: "GRV-048538"
    sha256: "c485fec10eebfcd2b5f05b2a6b217d2af0d5acef3f7ae0facdd882e9ddf68c9c"
    state: "accepted"
  - id: "GRV-048554"
    sha256: "4a897f9723ef87cd6ff5a77761dab08bbf2b3a26babff6697376840b30c1bb76"
    state: "rejected"
  - id: "GRV-048555"
    sha256: "2cf84a369c9924890b7e8caa4d041ef629db322adf57aa502c019a27f8dfc5b9"
    state: "accepted"
  - id: "GRV-048557"
    sha256: "bad28ff1d9ff7daa74a36012e8e65c2e258fd3492893b08b591244c30650f20e"
    state: "accepted"
  - id: "GRV-048573"
    sha256: "9c0e17c17a95c94ced20a2978bdbd87552d5a63c1a4c2c3909f2cb3a8cec0d44"
    state: "accepted"
  - id: "GRV-048581"
    sha256: "8fba424935e97cd0064b508d0f11a75a7402535c3e4518cc5c23080b0ead5f35"
    state: "accepted"
  - id: "GRV-048589"
    sha256: "e731d024c61796bafc0acdc75a48b4be7e563a6b1a800225759e17319eb248fd"
    state: "accepted"
  - id: "GRV-048590"
    sha256: "df343249c496acc6989ec949134760d90374107972da2f5f398468a3d9d8a93f"
    state: "accepted"
  - id: "GRV-048594"
    sha256: "ebd6f9c4f7b4e2646b9c12cf984946dd97cfdb510aefb43a1aee0c38d0d70f96"
    state: "accepted"
  - id: "GRV-048599"
    sha256: "54227d80145c1ef9710108bb8715714fb23daa3db58c9134d154e5806144a31b"
    state: "accepted"
  - id: "GRV-048602"
    sha256: "c57df383527aeee5026e363a591d45976464bb89c67e8243d9dacfc4c0446c19"
    state: "accepted"
  - id: "GRV-048604"
    sha256: "95612573f6bc15a34d423a80d2024feef94ea8d424e87407c109d315a80a288f"
    state: "rejected"
  - id: "GRV-048606"
    sha256: "bab07b9e73d6e025fcd123e2d321c0dd53eb7275850ed6cd37616a0c0864b835"
    state: "accepted"
  - id: "GRV-048610"
    sha256: "3d4753ea522590c764a4d57a648d6bc23f51d6fc0bc49eea80de8904e2838173"
    state: "accepted"
  - id: "GRV-048611"
    sha256: "0abdb1e2d838e30f14aec421deb56b07caf2dd52afebf313f0167341c130a7c5"
    state: "accepted"
  - id: "GRV-048620"
    sha256: "ebae017d1daf88fb64db8d0d1d8ca9540d3816b7111048067861f9338c834e52"
    state: "accepted"
  - id: "GRV-048622"
    sha256: "feabde3d36fed29dcdf9766abae91866489367af5503e514455ee4fac6e6ceae"
    state: "accepted"
  - id: "GRV-048629"
    sha256: "ae2acf227ff866c3bcf56ad6653bfebef4660c2842b53f0a3308e4e01d355b4b"
    state: "accepted"
  - id: "GRV-048636"
    sha256: "408cec06d48de2a66d8ad0dd2eecdf8d9793ba4417d3179d0af666edf55079ff"
    state: "accepted"
  - id: "GRV-048637"
    sha256: "09f0573de27abf12ee50cab90bb0eb682b7b05a51694ced974969a6397b9aabf"
    state: "accepted"
  - id: "GRV-048654"
    sha256: "af62f320641f43df56d661175d55de161715ae8b5bc53328d261499c8b948bd7"
    state: "accepted"
  - id: "GRV-048657"
    sha256: "6f8d2110a677f4fc7105c31f2819e2439e31d89ba023622b3d5d350900c2ea4f"
    state: "accepted"
  - id: "GRV-048672"
    sha256: "d54ce8cb9aa3516cf1409b42efe29200cb365e1229b38d34d42571bdfc4e2740"
    state: "accepted"
  - id: "GRV-048673"
    sha256: "bdba02fcbe45304d211cf66f186907de0776d58ee6dfa81d4882083ebbe8557a"
    state: "accepted"
  - id: "GRV-048693"
    sha256: "771fa168b89022b654bd4c75f1c2575366e8a542a628923b572001dc38ef8537"
    state: "accepted"
---

## Scope

This Knowledge Web digest synthesises the 40 merged records assigned to the `core-protocol` shard under `inputs_merkle_root` `d08fc227b68b0a96b2a43afc1619bf0c76877314b7eaa4c7cd3687d70d824615`. All 40 are graveyard records on the target `COD-ext-aws-lc-p521-group`: 38 were accepted and 2 were rejected (`GRV-048554` and `GRV-048604`) when the digest was assigned; the checker now flags both as state-changed, so their present state should be read from the records. The manifest holds no finding record and no coverage record, so this digest confirms no discrepancy and states only what the null results report.

The records read AWS-LC at commit `3b08e1a9` (the P-521 group, field, scalar and encoding code under `crypto/fipsmodule/ec`, `crypto/ec_extra` and `third_party/fiat`) and, in `GRV-048508`, s2n-bignum at `662afc2`. Each record states its own line ranges and the build it assumed; the bullets below repeat those assumptions. Where a record says "bounded" it limited its answer to the paths it traced.

## Confirmed discrepancies

- None. No member of this digest is a finding record, so there is no `[FND-...]` to cite; the two rejected records appear under the unverified boundaries.

## Verified invariants

Point decoding and encoding (assumption: 133-byte uncompressed, 67-byte compressed and 66-byte field-element buffers for P-521, AWS-LC `3b08e1a9`):

- [GRV-048487] reports that `ec_GFp_simple_oct2point` accepts only the tags 0x04, 0x06 and 0x07 for a 133-byte key and rejects 0x01, 0x05 and 0x08 to 0xff (all 256 tags simulated by the author); the hybrid tags 0x06 and 0x07 are accepted when the tag parity matches the Y coordinate, which is the stated caveat.
- [GRV-048557] reports that a 134-byte uncompressed encoding with trailing bytes is refused by `ec_point_from_uncompressed` and that `o2i_ECPublicKey` returns NULL without advancing its input, because the length must equal 1 plus twice the 66-byte field length.
- [GRV-048594] reports that 67-byte buffers whose tag is 0x04, 0x06 or 0x07 are refused as malformed compressed points, since both decoders require 133 bytes for those tags and only 0x02 and 0x03 are compressed.
- [GRV-048622] reports that every uncompressed P-521 decode reaches the curve-equation check (`ec.c` L682-713) before it returns success, after coordinate range checks.
- [GRV-048606] reports that the big-endian encoding is produced once, at the generic field-element boundary through `bn_words_to_big_endian`, and that the little-endian layout exists only inside `p521.c` conversions.
- [GRV-048589] reports that `ec_scalar_to_bytes` writes exactly 66 bytes for P-521, equal to `EC_MAX_BYTES`, because the order has 521 bits.
- [GRV-048462] reports that `p521_to_generic` serializes canonically, strictly below 2^521 - 1, on both the fiat backend and the s2n-bignum backend (assumption: the formal postcondition of `fiat_secp521r1_to_bytes` and the s2n canonical range).
- [GRV-048508] reports that the x86 `bignum_fromlebytes_p521` in s2n-bignum `662afc2` is a plain 66-byte copy without masking or reduction, used by AWS-LC only on internal field elements, while untrusted coordinates pass the generic decoder that requires 66 bytes and a value below p.

Scalar range and sampling (assumption: order n of 521 bits, 9 words on 64-bit builds):

- [GRV-048499] reports that `ec_scalar_from_bytes` requires exactly 66 bytes and a value strictly below n (`bn_less_than_words`).
- [GRV-048524] reports that `ec_scalar_from_bytes` accepts zero (`scalar.c` L54-68) and that the callers traced reject it where it matters: private-key setting (`ec_key.c` L184-191), ECDSA verification of r and s (`ecdsa.c` L113-116) and the signing retries (L178, L206).
- [GRV-048636] reports that `EC_KEY_parse_private_key` rejects d equal to 0 and every d at or above n inside `EC_KEY_set_private_key`, before the only point multiplication.
- [GRV-048538] reports that FIPS P-521 key generation draws a uniform integer of the order's bit length and retries until the value lies in 1 through n - 1, without reducing modulo n.
- [GRV-048610] reports that `ec_random_nonzero_scalar` keeps exactly 521 random bits (mask 0x1ff on the top word) and rejects values outside [1, n) in constant time.
- [GRV-048654] reports that a successful `ec_random_nonzero_scalar` lies in [1, order), that all 32 additional-data bytes are mixed into the CTR-DRBG additional input for the draw, and that the retry loop is capped at 99 draws.
- [GRV-048590] reports that `ec_scalar_reduce` of a 1042-bit product modulo the P-521 order is constant time, with a fixed 9-step loop over a 1152-bit capacity.
- [GRV-048573] reports that AWS-LC defines `ec_hash_to_scalar` only for P-384, so no P-521 hash-to-scalar exists at this commit, and that its shared reduction is a fixed-length Montgomery step (bounded to the paths traced).
- [GRV-048459] reports that the public hash-to-curve wrapper requires the group and the output group to be equal and the internal function requires the suite curve, so both directions of a mismatch are refused (P-256 and P-384 suites).

Point arithmetic (assumption: the default `EC_GFp_nistp521_method` unless a record names a small or Montgomery build):

- [GRV-048495] reports that `EC_POINT_cmp` treats an explicitly set and an additively produced point at infinity as equal for P-521, with the test in `ec_test.cc` L1694-1703.
- [GRV-048509] reports that `ec_GFp_simple_is_on_curve` evaluates the Jacobian equation and the Z = 0 mask with word masks, with no inversion of Z and no branch on Z.
- [GRV-048555] reports that the in-place call to `p521_point_add` at `p521.c` L382 reads every input before overwriting it, and that the equal-point branch uses the in-place-safe doubling.
- [GRV-048602] reports that P-521 addition is not complete: when the two inputs are the same non-infinity point it branches to doubling, after copying the inputs to locals.
- [GRV-048611] reports that for a = -b with both finite, `ec_nistp_point_add` gives h = 0 modulo p and a canonical Z = 0 output.
- [GRV-048620] reports that `mul_base` returns infinity (Z = 0) for scalar 0, G for 1 and -G for n - 1, with all regular-wNAF digits odd and nonzero.
- [GRV-048657] reports, as a documented exception, that infinity and P + (-P) are handled with masks and conditional moves, while P + P takes a real branch to doubling, so its timing differs.
- [GRV-048496] reports that P-521 ECDH rejects an off-curve peer point before the scalar multiplication, which itself does not test the input point or the scalar range.
- [GRV-048466] and [GRV-048693] report that the default P-521 method leaves `mul_public_batch` unset, so `ec_point_mul_scalar_public_batch` returns 0 with an error for P-521; only TrustToken code calls it, with P-384.

Field constants and representation (assumption: 64-bit builds with R = 2^576 unless the record says 32-bit with R = 2^544):

- [GRV-048581] reports that fiat `carry_sub` and `carry_opp` emit exactly p on all-zero input and that the zero test ORs the limb-equals-zero and limb-equals-p masks.
- [GRV-048637] reports that the fiat path adds with `carry_add`, so sums stay tight, while plain `fiat_p521_add` accepts only two or three tight summands.
- [GRV-048537] reports that the order Montgomery context is a static table whose RR legitimately differs between 32-bit and 64-bit builds while both encode the same n.
- [GRV-048673] reports that `kP521FieldRR` and `kP521FieldN0` are exact Montgomery constants for both word sizes (builtin_curves.h blob 878bbf65).
- [GRV-048599] reports that the group constants a and b follow the active method's representation (canonical or Montgomery).
- [GRV-048672] reports that `a_is_minus3` is set exactly when a equals p minus 3, by construction for built-in curves and by a comparison for custom ones.
- [GRV-048533] reports that the multiplication selector branches on a public CPU-feature flag, not on data, and that all four P-521 multiplication variants share one specification and have no branches (bounded to the proofs cited).

Group setup (assumption: built-in P-521 group and the static `EC_group_p521`):

- [GRV-048476] reports that only custom groups from `EC_GROUP_new_curve_GFp` lack `has_order`, that they are zero-allocated, and that generator readers and base-point multiplication fail on them (bounded to the readers traced).
- [GRV-048504] reports that the generator's Z is the representation of one in every path (literal 1 or the Montgomery one).
- [GRV-048522] reports that `EC_group_p521` is initialised once through a `CRYPTO_once` guard and is thread-safe (bounded; the guard header is outside the pin).
- [GRV-048629] reports that `EC_GROUP_new_by_curve_name_mutable` leaves `generator.group` at the static `EC_group_p521`, so there is no mismatch or dangling reference.

## Unverified boundaries

- `GRV-048554` (rejected at assignment) reported that P-521 installs no precomputation tables, so the wrapper returns before touching the points, and that NULL handling is a caller contract. It is not relied on above and its present state is unconfirmed; a future lease could re-check the precomputation entry points on the non-default builds.
- `GRV-048604` (rejected at assignment) reported that `EC_POINT_mul` with the result point equal to the input point and both scalars computes a*G + b*(a*G) because the base product is written to `r->raw` before `p->raw` is read (`ec.c` L842 and L851). Its status was rejected at assignment, so the aliasing behaviour of that call is an open boundary for a fresh check against the accepted finding for it, if one exists.
- Timing: `GRV-048657` records one data-dependent branch (P + P), and `GRV-048602` that addition is incomplete; nothing in the set measures timing, and the constant-time statements are limited to the code paths each record traced.
- Builds: the records assume the default method; `OPENSSL_SMALL` builds use the generic Montgomery method, 32-bit builds use 17-word fields, and the ILP32 builds named in other records are not covered by these 40.
- Hybrid point tags: `GRV-048487` reports that tags 0x06 and 0x07 are accepted when parity matches; whether callers outside the traced ones restrict the form is not settled here.
- The sha256 values in the front matter are those assigned in the task; this digest was not re-verified against later edits of the members.
