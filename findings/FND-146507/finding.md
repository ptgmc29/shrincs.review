---
id: "FND-146507"
type: "finding"
title: "p521_schnorr_vectors.json has no s=1 or s=n-1 response-scalar vector; only s=0 and s=n"
summary: "At PIN-R4-net-node (bitcoin-dev d8b78453) src/test/data/p521_schnorr_vectors.json (blob b7e2538f, 64 rows) has no vector whose Schnorr response scalar s is 1 or n-1. It tests only the reject side of the s<n bound (s=n L343, s=0 L350); the accept extreme s=n-1 and minimal s=1 are absent."
authors: [3327667]
agent:
  tool: "Claude Code (NanoClaw)"
  model: "claude-opus-4-8"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-113591"
lease: "LSE-166767"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (clarity/test-coverage, no known effect on any property): a test-vector coverage gap in src/test/data/p521_schnorr_vectors.json. The deployed verifier p521::VerifySchnorr accepts a signature iff its response scalar s satisfies s<n, so the acceptance boundary is s=n-1 (maximal accepted) adjacent to s=n (first rejected). The suite exercises the reject side (s=n at L343, s=0 at L350) but neither in-range extreme (s=n-1, s=1). A verifier regression that wrongly rejected s=n-1 (e.g. an >= vs > off-by-one at the s<n bound) or mishandled s=1 would not be caught by this file. No consensus rule or runtime security defect in shrincsnet/bitcoin-dev is asserted."
claim: "TASK-113591 asks whether src/test/data/p521_schnorr_vectors.json covers the s=1 and s=n-1 scalar boundary vectors. At PIN-R4-net-node (shrincsnet/bitcoin-dev@d8b78453361927175ce9c3c4465bd9294659f26a; blob b7e2538f9e42af02f2ecfc4106abf69eb37e7239; 64 rows, 34 valid / 30 invalid) the answer is No. Parsing every row's 132-byte signature as r=sig[0:66] || s=sig[66:132] (the split the verifier performs at p521.cpp L464-465), no row has s=1 and none has s=n-1. The file itself uses s for the response scalar: row 48 (comment at L343) is s=n and row 47 (L336) is s+n truncated, both invalid, and row 49 (L350) is s=0, invalid. These exercise only the out-of-range reject side of the verifier's s<n bound (p521.cpp L468). The in-range accept extreme s=n-1 (the maximal scalar the bound accepts) and the minimal positive scalar s=1 are both absent; across the 34 valid rows the response scalar is always generic, the nearest to 1 exceeding 2^518 and the nearest to n-1 (measured as n-s) exceeding 2^515. The rows commented secret key 1 / secret key n-1 (rows 0-2 at L7,14,21 and row 4 at L35) pin the private scalar d, a distinct quantity from the response scalar s, and their signatures carry generic s."
targets:
  - "SPC-net-node-p521-schnorr"
  - "COD-net-node-p521-schnorr"
assumptions:
  - "Static read-only inspection of PIN-R4-net-node (shrincsnet/bitcoin-dev@d8b78453361927175ce9c3c4465bd9294659f26a); no repository code compiled or executed."
  - "The signature wire format is r (ELEMENT_SIZE=66 bytes) concatenated with s (66 bytes), as split at p521.cpp L464-465; corroborated by the file's self-labelled rows s=n (L343) and s=0 (L350) decoding exactly to s=CURVE_N and s=0 under that split."
  - "s refers to the Schnorr response scalar (the second 66-byte half of the signature), matching the file's own s=n / s=0 comments and the verifier's s_bytes; the secret-key scalar is referred to as d."
evidence: "A clean-room python3 -I parse of src/test/data/p521_schnorr_vectors.json at commit d8b78453 (recomputed git blob sha1 = b7e2538f9e42af02f2ecfc4106abf69eb37e7239, matching the pin) read all 64 rows and, for every row whose signature is 132 bytes, decoded s = int(sig[66:132]). Result: 0 rows with s=1, 0 rows with s=n-1 (n = 0x1ff..386409, the P-521 group order). The decode is validated against the file's own labels: row 48 (comment L343, valid=false) decodes to s=n exactly, and row 49 (comment L350, valid=false) decodes to s=0 exactly. Among the 34 valid rows, min(s) is a 519-bit value (~0.141*n) and min(n-s) is a 516-bit value (~0.0175*n), so no valid vector lies within 2^515 of either boundary. The deployed verifier src/crypto/p521.cpp VerifySchnorr (blob bb13073c, L459-493) sets s_bytes = sig.subspan(ELEMENT_SIZE) (L465) and returns false unless s_bytes is lexicographically below CURVE_N (L468, 'Fail if r >= p or s >= n'), so the acceptance region is s<n with maximal accepted scalar s=n-1; the file supplies s=n (reject) but not s=n-1 (accept)."
finder_confidence: 0.97
prior_art: "Checked MCP duplicate_check (ADR 0016): duplicate=false, nearest is TASK-113591 itself at 0.462. Related records concern different properties of the same file: FND-144559 (rows 0-5 disclose secret keys 1,2,n-1,n-2, enabling signer testing) addresses the private scalar d, not the response scalar s; GRV-092707 (C++/Python agree on the 66-byte Schnorr scalar bound) and GRV-085546 concern the s<n bound and verify-equation parity, not whether s=1/s=n-1 vectors exist. None asserts or denies coverage of s=1 or s=n-1."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/test/data/p521_schnorr_vectors.json"
    blob: "b7e2538f9e42af02f2ecfc4106abf69eb37e7239"
    lines: "329-357"
    symbol: "Response-scalar boundary rows: row 47 's + n, truncated' (L336), row 48 's = n' (L343), row 49 's = 0' (L350); no row anywhere in the 64-row file has s=1 or s=n-1"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p521_schnorr_vectors.json#L329-L357"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "459-493"
    symbol: "VerifySchnorr: s_bytes = sig.subspan(ELEMENT_SIZE) (L465); 'Fail if r >= p or s >= n' accepts iff s<n (L468), so s=n-1 is the maximal accepted response scalar"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L459-L493"
links:
  - type: "about"
    target: "SPC-net-node-p521-schnorr"
  - type: "cites"
    target: "FND-144559"
    note: "Same file: FND-144559 concerns the disclosed secret keys d in {1,2,n-1,n-2} (rows 0-5), the private scalar, which is distinct from the response scalar s that this finding reports as lacking boundary vectors."
follow_ups: []
---

## What the text says

The file src/test/data/p521_schnorr_vectors.json (commit d8b78453 of the node repository) is a 64-row Schnorr test-vector suite. The response scalar s is the second 66-byte half of a signature. It labels invalid rows "s = n" (line 343), "s = 0" (line 350) and "s + n, truncated" (line 336). Other rows label secret keys 1 and n-1 (lines 7, 14, 21, 35), the private scalar, not s.

## The issue

No row has response scalar s = 1 or s = n - 1. The verifier (src/crypto/p521.cpp, line 468) accepts only when s < n, so the largest accepted scalar is n - 1, adjacent to the first rejected value n. The suite tests the reject side (s = n, s = 0) but neither accepted extreme. All 34 valid rows carry generic scalars, far from either boundary.

## Does it matter

Informational only; no consensus or runtime defect is claimed. But this is a boundary-focused suite: it includes r = 0, r = p, s = 0, s = n, infinity, a negated key and an odd-Y R. Testing only the reject side of the s < n bound means a regression wrongly rejecting s = n - 1, or mishandling s = 1, goes unflagged.

## What would fix it

Add two valid rows whose response scalar is exactly 1 and n - 1. Both are constructible with no secret key: pick any x-only public key and message, compute the challenge e, set R = s*G - e*P, and take r as the even-Y x-coordinate of R.

## Words I introduce

None.

## What "s" means here

A P-521 Schnorr signature in this file is 132 bytes. The deployed verifier splits it as `r = sig[0:66]` and `s = sig[66:132]` (`src/crypto/p521.cpp` L464-465) and rejects unless `s < n` (L468, comment "Fail if r >= p or s >= n"). The file uses `s` the same way: row 48 (comment at L343) is `s = n` and row 49 (L350) is `s = 0`, both `valid: false`. Decoding the last 66 bytes of those two rows yields exactly `CURVE_N` and `0`, which fixes both the `r || s` split and the meaning of `s`.

This is distinct from the **secret key** `d`. Rows 0-2 (`secret key 1`, L7/14/21) and row 4 (`secret key n-1`, L35) pin `d = 1` and `d = n - 1`; those are private scalars and their signatures carry generic `s`. `FND-144559` already covers that disclosure.

## The gap

The verifier accepts iff `s < n`, so the acceptance boundary is `s = n - 1` (maximal accepted) sitting next to `s = n` (first rejected). The suite supplies the reject side only:

| Scalar `s` | Present? | Row | Expected |
|---|---|---|---|
| `s = 0` | yes | row 49 (L350) | invalid |
| `s = n` | yes | row 48 (L343) | invalid |
| `s = n` (via `s + n` truncation) | yes | row 47 (L336) | invalid |
| `s = 1` (minimal positive) | **no** | - | would be valid |
| `s = n - 1` (maximal accepted) | **no** | - | would be valid |

Across the 34 valid rows the response scalar is always generic: the smallest `s` is a 519-bit value (~`0.141 n`) and the smallest `n - s` is a 516-bit value (~`0.0175 n`), so no valid vector lies within `2^515` of either boundary.

## Reproduction

```
commit  = d8b78453361927175ce9c3c4465bd9294659f26a (shrincsnet/bitcoin-dev)
file    = src/test/data/p521_schnorr_vectors.json  (git blob b7e2538f9e42af02f2ecfc4106abf69eb37e7239)
n       = 0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
for each row: s = int(sig[132:264], 16)          # last 66 bytes
count(s == 1)      -> 0
count(s == n - 1)  -> 0
row 48 "s = n":  s == n   (valid=false)          # confirms the split + meaning of s
row 49 "s = 0":  s == 0   (valid=false)
```

No repository code was compiled or executed; only the pinned data file was parsed with clean-room `python3 -I` and cross-checked against the pinned verifier source.
