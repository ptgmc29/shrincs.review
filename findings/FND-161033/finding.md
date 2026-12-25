---
id: "FND-161033"
type: "finding"
title: "ecdsa_recover zeroes an aliased msghash64 before loading it and returns 1 with the wrong public key"
summary: "secp521r1_ecdsa_recover memsets its 132-byte pubkey before reading msghash64. With msghash64 at pubkey->data, the clear zeroes the 64-byte hash, recovery uses m = 0, and the call returns 1 with a different public key."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-934465"
lease: "LSE-181693"
finding_type: "impl-bug"
claim: >-
  This finding is about libsecp521r1, not SHRINCS. At commit
  5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_ecdsa_recover
  (p521/src/modules/recovery/main_impl.h L124-145) checks its three pointer
  arguments at L130-132, runs memset(pubkey, 0, sizeof(*pubkey)) at L133
  (132 bytes), and only then loads the recoverable signature at L135, checks
  recid at L136 and reads the 64-byte message hash at L137 through
  p521_msghash64_to_scalar (p521/src/p521_impl.h L448-455). The public
  declaration (p521/include/secp521r1_recovery.h L44-49) marks only the
  arguments non-NULL and states no non-overlap rule for pubkey and
  msghash64. secp521r1_pubkey is struct { unsigned char data[132]; }
  (p521/include/secp521r1.h L89-92), the recoverable signature is
  struct { unsigned char data[133]; } (recovery header L10-13), and
  msghash64 is a plain const unsigned char *. If the caller places a
  132-byte output workspace and its 64-byte message hash in one buffer as
  pubkey->data and msghash64 = pubkey->data, L133 zeroes the hash before L137
  reads it. p521_msghash64_to_scalar then builds its 66-byte scalar buffer
  from 0x00^64 and yields m = 0. With a signature made for secret d = 1,
  nonce k = 2 and hash 0x11^64, secp521r1_ecdsa_sig_recover (L72-104) reads
  the intact r, s and recid, lifts R with p521_ge_set_xo_var at L93, sets
  u1 = 0 and u2 = r^{-1} s at L97-100, and returns Q' = u2 R =
  (d + m/r) G, a finite curve point different from G. L138-140 then saves Q'
  into pubkey and returns 1, so the caller gets a valid public key for hash
  zero rather than the key for the hash it supplied.
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: ordinary disjoint calls are
  unaffected, and the overlap requires a caller-selected shared buffer for
  the opaque pubkey output and the message hash. The call reports success (1)
  with a valid but unintended recovered key after zeroing the caller's input
  bytes, a fail-open wrong-result edge case rather than a broken secrecy or
  forgery property. This matches the accepted low class in FND-109585
  (ec_pubkey_combine output memset destroys an aliased input), FND-121219 and
  FND-121213 (clear-before-read overlaps returning 1 with a different parsed
  value).
assumptions:
  - "pubkey and msghash64 occupy one caller-chosen 132-byte buffer with no
    declared type (for example malloc storage): pubkey at offset 0 and
    msghash64 = pubkey->data, so the 64 hash bytes occupy pubkey->data[0..63].
    The caller initially writes its 64-byte hash there."
  - "signature is a separate valid 133-byte recoverable signature for secret
    d = 1, nonce k = 2, recid = 0 and the 64-byte hash 0x11^64, so the
    non-aliased call would recover G and the aliased call recovers Q' for
    m = 0."
  - "Evidence is pinned-source inspection plus the independent Python model
    in evidence/model.py (output in evidence/results.txt). No upstream C code
    or contributor harness was compiled or run."
evidence: >-
  Read p521/src/modules/recovery/main_impl.h L72-145 (blob
  e116dd9eea4b4ca0bfdcdbc04ebc7c661d7b5991, recomputed) and
  p521/include/secp521r1_recovery.h L10-49 (blob
  c68da2ab4fe377bbb24a1f5143d9f036af2ce161), neither listed in
  PIN-EXT-ext-libsecp521r1 so both are cited by path, blob and permalink, plus
  pinned p521/include/secp521r1.h L89-92 (blob
  af846ba67a23e32a20e0dd7029c91af005a806dd), p521/src/p521_impl.h L448-455
  (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648), p521/src/scalar_impl.h
  L209-224 (blob 8278df4baf268279963cdadd4825db7f699ccb2d),
  p521/src/group_impl.h L863-873 (blob
  e4879a33d4acb762f2fd5531d3a1b34d925a21b7) and
  p521/src/curves/secp521r1.h L62 (blob
  76a696973965b6a16b1ebf3c4aab824aba6760aa). L133 is memset(pubkey, 0,
  sizeof(*pubkey)); L135 calls secp521r1_ecdsa_recoverable_signature_load;
  L136 checks recid in 0..3; L137 calls p521_msghash64_to_scalar(&m,
  msghash64); L138-140 call secp521r1_ecdsa_sig_recover and
  secp521r1_pubkey_save(pubkey, &q) then return 1; L142-143 clear pubkey and
  return 0 on recovery failure. p521_msghash64_to_scalar (p521_impl.h
  L448-455) sets buf[0..1] = 0, copies the 64 msghash bytes to buf[2..65]
  and calls p521_scalar_set_b66, so {0x00}^64 reads as scalar 0. In
  secp521r1_ecdsa_sig_recover (recovery main_impl.h L72-104), L83 serializes
  r and L84 requires it below p, L87-92 handles recid & 2, L93 lifts
  R = p521_ge_set_xo_var(fx, recid & 1), L97 sets rn = r^{-1}, L98-100 set
  u1 = -rn*message and u2 = rn*s, and L101 computes Q = u1*G + u2*R; with
  m = 0 the result is u2*R. evidence/model.py (stdlib only) checks
  P = 2^521 - 1, G on curve, k = 2, R = 2G with R.x < n and recid 0, builds
  r = R.x mod n and s = k^{-1}(m + r*d) mod n for d = 1 and hash 0x11^64,
  encodes the 133-byte signature, places the hash at pubkey->data[0..63],
  applies the 132-byte clear, confirms the hash is 0x00^64, and recovers both
  Q = G for the intended hash and Q' != G for m = 0; both Q and Q' are
  finite, nonzero-y, on-curve points, and their serialized pubkeys and
  SHA-256 digests differ. No upstream C was compiled or executed.
finder_confidence: 0.96
prior_art: >-
  Searched MCP for secp521r1_ecdsa_recover, msghash64, memset, pubkey alias and
  recovery/main_impl.h overlap; read the nearest merged records; ran
  duplicate_check on the draft title (duplicate: false; nearest GRV-058110 and
  FND-121213). GRV-073983 answered a question about the zeroed output of a
  failed recover and observed that the recovery module is outside the pin
  prose; it assumed ordinary distinct arguments and did not examine a
  msghash64 overlap. FND-109585 (accepted low) covers ec_pubkey_combine
  clearing output before loading aliased inputs; FND-121213 and FND-121219
  record accepted low clear-before-read shifted overlaps returning 1 with a
  different parsed value. FND-125513 (parent follow-up record) covers only the
  recid range test in the exhaustive recoverable-signature test. The claimed
  task asks about the recid overflow term and secp521r1_ecdsa_recover in tests
  at the same recovery path; this finding is in the same function and is
  reported in its own PR. The pin manifest lists only the consensus modules;
  recovery files are cited by path, blob and permalink only.
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "89-92"
    symbol: "secp521r1_pubkey"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L89-L92"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "448-455"
    symbol: "p521_msghash64_to_scalar"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L448-L455"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "209-224"
    symbol: "p521_scalar_set_b66"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L209-L224"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "863-873"
    symbol: "p521_ge_to_bytes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L863-L873"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "62"
    symbol: "P521_SC_N"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L62"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-125513"
    note: "Parent follow-up record on the recid range test for recoverable signatures; does not cover aliased msghash64."
  - type: "cites"
    target: "FND-109585"
    note: "Accepted low finding where an output memset before input loading destroys an aliased input."
  - type: "cites"
    target: "GRV-073983"
    note: "Prior null result on the zeroed output of a failed ecdsa_recover; assumes distinct arguments."
  - type: "cites"
    target: "FND-121213"
    note: "Accepted low finding for a clear-before-read shifted overlap returning 1 with a different value."
---

## What the text says

`secp521r1_ecdsa_recover` recovers a P-521 public key from a 133-byte recoverable signature and a 64-byte message hash into a 132-byte `secp521r1_pubkey` output. The public header marks only the four arguments non-NULL and states no non-overlap rule between `pubkey` and `msghash64`.

## The issue

This finding is about libsecp521r1, not SHRINCS. In `p521/src/modules/recovery/main_impl.h`, L133 clears the 132-byte `pubkey` with `memset` before L137 reads `msghash64` into a scalar. If `msghash64` points at `pubkey->data`, the clear zeroes the caller's 64-byte hash first. Recovery then uses `m = 0`, recovers `Q' = (d + m/r)G` instead of the key for the supplied hash, saves `Q'` into `pubkey` at L139 and returns 1.

## Does it matter

Ordinary disjoint calls are correct. The overlap requires a caller-selected shared buffer, which the header neither documents nor forbids. The call reports success with a valid but unintended recovered key after destroying the input bytes, the same fail-open class accepted at low severity for `ec_pubkey_combine` and the HD parse wrappers. No secret is disclosed.

## What would fix it

Read `msghash64` before clearing `pubkey`, or document a non-overlap requirement between the output key and the message hash.

## Words I introduce

None.

## Technical details

- **Function** (`p521/src/modules/recovery/main_impl.h` L124-145, blob `e116dd9eea4b4ca0bfdcdbc04ebc7c661d7b5991`, not in the pin manifest): L130-132 `ARG_CHECK` the three pointers; L133 `memset(pubkey, 0, sizeof(*pubkey))`; L135 `secp521r1_ecdsa_recoverable_signature_load`; L136 `ARG_CHECK(recid >= 0 && recid <= 3)`; L137 `p521_msghash64_to_scalar(&m, msghash64)`; L138-140 recover, save and `return 1`; L142-143 clear and `return 0`.
- **Header and types** (`p521/include/secp521r1_recovery.h` L10-49, blob `c68da2ab4fe377bbb24a1f5143d9f036af2ce161`, not in the pin manifest; `p521/include/secp521r1.h` L89-92, blob `af846ba67a23e32a20e0dd7029c91af005a806dd`): recoverable signature data[133], pubkey data[132], and a declaration with only non-NULL requirements.
- **Hash scalar** (`p521/src/p521_impl.h` L448-455, blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`): zero-pads two bytes, copies 64 hash bytes into a 66-byte buffer, and calls `p521_scalar_set_b66` (`p521/src/scalar_impl.h` L209-224); `0x00^64` becomes scalar 0.
- **Recovery** (`recovery/main_impl.h` L72-104): checks r and s nonzero at L79, serializes r and checks it below p at L83-86, handles `recid & 2` at L87-92, lifts R with `p521_ge_set_xo_var` at L93, computes `rn = r^{-1}` at L97, `u1 = -rn*m` and `u2 = rn*s` at L98-100, and `Q = u1*G + u2*R` at L101. With m = 0 the result is `u2*R`.
- **Evidence model** (`evidence/model.py`, output `evidence/results.txt`): uses P = 2^521 - 1, n from `P521_SC_N`, d = 1, k = 2, R = 2G with R.x < n and recid 0, hash 0x11^64, and the ECDSA equation `s = k^{-1}(m + r*d) mod n`. It places the hash at pubkey->data[0..63], applies the 132-byte clear, confirms the hash reads as `0x00^64`, and recovers `Q = G` for the intended hash and `Q' != G` for m = 0; both points are finite, nonzero-y, on curve, with different serializations and SHA-256 digests. No upstream C code was compiled or run.
- **Prior records**: `findings/FND-125513/finding.md`, `findings/FND-109585/finding.md`, `graveyard/GRV-073983.md`, `findings/FND-121213/finding.md`, `findings/FND-121219/finding.md`, `findings/FND-160409/finding.md`.
