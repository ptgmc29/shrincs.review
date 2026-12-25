---
id: FND-193189
type: finding
title: bip-p521-schnorr vectors never set high bits of s, so a masking verifier passes
summary: All 23 rows of bip-p521-schnorr/test-vectors\.csv have s first byte only 0x00, 0x01 (s = n) or 0x02 (s + n); no row sets 0x80 or 0x04..0x40. reference.py rejects high-bit s through s >= N, but a verifier masking s to 521 bits passes all 23 rows and accepts 0x80 followed by a valid s.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-950207
lease: LSE-225385
finding_type: vector-gap
claim: At bitcoin-hashstone/bips 621d3bb8, none of the 23 rows of bip-p521-schnorr/test-vectors\.csv sets bits 0x04 through 0x80 of the scalar s (the first byte of the s field is 0x00 in 21 rows, 0x01 in the s = n row and 0x02 in the s + n row), so a verifier that masks s to 521 bits instead of performing the s >= n check required at bip-p521-schnorr.md lines 100-105 accepts all 23 rows and also accepts an otherwise valid signature whose s has bit 0x80 of its first byte set, which reference.py lines 144-146 rejects through s >= N and libsecp521r1 rejects through the overflow flag at scalar_impl.h lines 209-218.
targets:
- SPC-hashstone-p521-schnorr
- COD-hashstone-pr6-p521-subtree
- COD-hashstone-pr6-shrincs-verifier
claimed_severity: informational
assumptions:
- All cited files and line numbers were read at PIN-EXT-ext-hashstone-bips (621d3bb8e3ccf8643a1313177a997361cb538d52) and PIN-EXT-ext-hashstone-crypto (99618baa373ec6071356d464ae70a91950b965db); the same main_impl.h, scalar_impl.h and script/p521\.cpp blobs were confirmed at b469e9c9. Blob hashes were recomputed with git hash-object and match the pin manifests.
- No contributor code was executed. The clean-room verifier in check_s_highbit.py was written from bip-p521-schnorr.md's text and the constants in reference.py; it reproduces the published result for all 23 CSV rows before testing the masked rule.
- A masking verifier is modelled as replacing s with the full 66-byte integer masked to 521 bits, s & (2^521 - 1), and applying the verification equation without comparing the raw value with n; both variants with and without a post-mask s >= n check give the same results on all 23 rows.
evidence: 'Parsed all 23 rows of bip-p521-schnorr/test-vectors\.csv (blob 64bc03b23d6c27bae8cc57055c4f861fc31799e0): byte 0 of the 66-byte s field is 0x00 on rows 0-13, 16-19, 21, 22; 0x01 on row 15 (s = n); 0x02 on row 14 (s + n); row 20 has a 133-byte signature and is rejected on length. Row 14 is the only row with byte 0 & 0xfe nonzero; no row has byte 0 & 0x80 set. reference.py (blob f8549c2b698a3d6dee4823cface43ef8db81880c) lines 144-146 compute s = int_from_bytes(sig[66:]) over all 66 bytes and return False when s >= N. libsecp521r1 main_impl.h (blob 46a54c4ed8c7a70d2532139a04828c2695c5ccf2) lines 118-121 reject the scalar when p521_scalar_set_b66 sets overflow; scalar_impl.h (blob 2b1db5ee2d62b02d8b3678046214755c3e34c448) lines 216-218 set overflow from hi = w[8] >> 9, which includes bit 0x80 of byte 0 (bit 527). src/script/p521\.cpp (blob b67947398fbf1a52fb771aba90e1132b339bd25b) lines 23-32 pass the 132 signature bytes unchanged. gen_vectors.py (blob 07fb4b03a27914994a00e261f90d821800f2b960)
  lines 68-84 generate only s + n (byte 0 0x02), s = n (0x01), s = 0 and length variants; it never adds a high-bit s. Commands and outputs: python3 check_s_highbit.py. Its census printed distinct s byte-0 values [''0x00'',''0x01'',''0x02''] and rows with byte0 & 0x80 set []. Its range-rule table, over all 23 rows, printed: spec mismatches=[] valid_accepted=5; norange mismatches=[(''14'', False, True)] valid_accepted=6; masked521_nocheck mismatches=[] valid_accepted=5; masked521_check mismatches=[] valid_accepted=5. For a constructed signature from row 0 with s_bad = s_good + 2^527 (first byte 0x00 -> 0x80), it printed verify[spec]=False, verify[norange]=False, verify[masked521_nocheck]=True, verify[masked521_check]=True, verify[masked520_nocheck]=True; s_bad >= N is True and s_bad & ((1<<521)-1) == s_good is True. Thus no published row distinguishes the specification''s s >= n rule from a 521-bit mask, while the constructed row does.'
finder_confidence: 0.97
prior_art: GRV-120625 (parent) counted high-bit coverage in the node's p521_tests\.cpp and its JSON vectors (sig[66] bits 0x01, 0x02, 0x04 exercised; 0x08-0x80 not) and left this exact question open for bip-p521-schnorr's own CSV and reference. GRV-124502 checked range rules over the same 23 CSV rows but only for no range check, s = 0 rejection, s > n and s >= n - 1; it did not model a 521-bit mask or a high-bit s, and its 'no range check' rule wrongly accepted row 14 via scalar reduction whereas a mask does not. GRV-120017 verified libsecp521r1's raw-byte overflow check for s >= n including s >= 2^521, but not the BIP CSV vector coverage or reference.py's full-integer comparison. FND-191216 and GRV-124614 report other missing rows in the same generator and CSV (sk = 1 and R = P); FND-191669 and FND-191435 cover reserved bits in pk/R and key lengths, not the scalar s. No prior record states that the CSV never sets bit 0x80 or bits 0x04..0x40 of s, or that a masking verifier passes all 23
  rows and accepts 0x80 followed by a valid s.
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-p521-schnorr/test-vectors.csv
  blob: 64bc03b23d6c27bae8cc57055c4f861fc31799e0
  lines: 1-24
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-p521-schnorr/test-vectors.csv#L1-L24
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-p521-schnorr/reference.py
  blob: f8549c2b698a3d6dee4823cface43ef8db81880c
  lines: 139-149
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-p521-schnorr/reference.py#L139-L149
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-p521-schnorr/gen_vectors.py
  blob: 07fb4b03a27914994a00e261f90d821800f2b960
  lines: 56-84
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-p521-schnorr/gen_vectors.py#L56-L84
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-p521-schnorr.md
  blob: 1794608e4e9f3abf84b0781f9994516f9cf51e3d
  lines: 100-105
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-p521-schnorr.md#L100-L105
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-p521-schnorr.md
  blob: 1794608e4e9f3abf84b0781f9994516f9cf51e3d
  lines: 159-176
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-p521-schnorr.md#L159-L176
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/secp521r1/p521/src/modules/schnorrsig/main_impl.h
  blob: 46a54c4ed8c7a70d2532139a04828c2695c5ccf2
  lines: 104-131
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/modules/schnorrsig/main_impl.h#L104-L131
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/secp521r1/p521/src/scalar_impl.h
  blob: 2b1db5ee2d62b02d8b3678046214755c3e34c448
  lines: 209-224
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/scalar_impl.h#L209-L224
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/script/p521.cpp
  blob: b67947398fbf1a52fb771aba90e1132b339bd25b
  lines: 23-32
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/script/p521.cpp#L23-L32
links:
- type: about
  target: SPC-hashstone-p521-schnorr
- type: cites
  target: GRV-120625
- type: cites
  target: GRV-124502
- type: cites
  target: GRV-120017
- type: cites
  target: FND-191216
- type: cites
  target: GRV-124614
- type: cites
  target: FND-191669
- type: cites
  target: FND-191435
---

# bip-p521-schnorr vectors never set high bits of s, so a masking verifier passes

## What the text says

bip-p521-schnorr.md, lines 100-105, requires verification to fail when s is at least n, where s is the 66-byte integer formed from the last 66 signature bytes. Its invalid-case list at lines 159-176 names s + n, s = n and s = 0. bip-p521-schnorr/reference.py, lines 139-149, converts all 66 bytes of s to an integer and rejects s at least n.

## The issue

Across the 23 rows of bip-p521-schnorr/test-vectors\.csv at the cited commit, byte 0 of s is 0x00 in 21 rows, 0x01 in the s = n row and 0x02 in the s + n row; no row sets 0x80 or any of 0x04 through 0x40 there. A verifier that masks the top seven bits of s to 521 bits and skips the comparison with n passes all 23 rows, because masking leaves the valid s of every row unchanged. It also accepts an otherwise valid signature whose s has bit 0x80 of its first byte set, which reference.py rejects through s at least n.

## Does it matter

An independent verifier that masks instead of range-checking passes the published vectors yet accepts a second encoding of every valid signature, which reference.py and libsecp521r1 reject. That is a concrete interoperability and consensus divergence on signature validity.

## What would fix it

Add an invalid row to bip-p521-schnorr/test-vectors\.csv, emitted by gen_vectors.py, whose s is a valid s with bit 0x80 of its first byte set (for example 0x80 followed by the remaining 65 bytes of row 0's s), and name the high-bit case in the invalid-case list at lines 159-176.

## Words I introduce

None.

# Working notes — LSE-225385 / TASK-950207 (follow-up LEAD-auto-GRV-120625-2)

## Question

Should the bip-p521-schnorr vectors add s with a high bit set in byte 0, such as
0x80 followed by a valid s? Is there such a vector, and does reference verify
reject it through its s >= N test?

## Pinned inputs checked

At PIN-EXT-ext-hashstone-bips (bitcoin-hashstone/bips 621d3bb8e3ccf8643a1313177a997361cb538d52):
- bip-p521-schnorr/test-vectors\.csv, blob 64bc03b23d6c27bae8cc57055c4f861fc31799e0, lines 1-24 (23 data rows).
- bip-p521-schnorr/reference.py, blob f8549c2b698a3d6dee4823cface43ef8db81880c, lines 139-149 (verify).
- bip-p521-schnorr/gen_vectors.py, blob 07fb4b03a27914994a00e261f90d821800f2b960, lines 56-84.
- bip-p521-schnorr.md, blob 1794608e4e9f3abf84b0781f9994516f9cf51e3d, lines 100-105 and 159-176.

At PIN-EXT-ext-hashstone-crypto (bitcoin-hashstone/bitcoin 99618baa373ec6071356d464ae70a91950b965db; same blobs at b469e9c9):
- src/secp521r1/p521/src/modules/schnorrsig/main_impl.h, blob 46a54c4ed8c7a70d2532139a04828c2695c5ccf2, lines 104-131.
- src/secp521r1/p521/src/scalar_impl.h, blob 2b1db5ee2d62b02d8b3678046214755c3e34c448, lines 209-224.
- src/script/p521\.cpp, blob b67947398fbf1a52fb771aba90e1132b339bd25b, lines 23-32.

All blob hashes were recomputed with `git hash-object` and match the pin manifests.

## Answer

1. **No such vector exists.** In all 23 rows of bip-p521-schnorr/test-vectors\.csv, byte 0 of the 66-byte scalar s (signature bytes 66..131) is:
   - 0x00 in 21 rows (including all five valid rows);
   - 0x01 in row 15 ("s = n");
   - 0x02 in row 14 ("s + n (same s mod n)");
   - row 20 ("signature one byte long") has a 133-byte signature and is rejected on length before s is parsed.
   No row sets bits 0x04, 0x08, 0x10, 0x20, 0x40 or 0x80 of byte 0 of s. Row 14 is the only row with `byte0 & 0xfe` nonzero (0x02). gen_vectors.py lines 68-84 only construct s+n, s=n, s=0 and length variants; it never sets a high bit of s.

2. **reference.py rejects the constructed high-bit s through its s >= N test.** reference.py lines 144-146:
   `s = int_from_bytes(sig[SIZE:])` over all 66 bytes, then
   `if pk is None or r is None or s >= N: return False`.
   For s_bad = (row 0's valid s) + 2^527 (setting byte 0 to 0x80), s_bad >= N is True, so verify returns False before the equation.
   libsecp521r1 does the same: main_impl.h lines 118-121 return 0 when p521_scalar_set_b66 sets overflow; scalar_impl.h lines 216-218 compute `hi = w[8] >> 9` and `ov = (hi != 0) | p521_sc_gte_n(w)`. Bit 0x80 of byte 0 is bit 527, included in hi.
   src/script/p521\.cpp lines 23-32 pass the 132 bytes through unchanged after length checks.

3. **A masking verifier passes all 23 rows.** Modelling a verifier that replaces the 66-byte s with `s & (2^521 - 1)` (clears byte 0 bits 7..1, i.e. keeps bit 0), then performs the verification equation (with or without a post-mask `s >= N` check):
   - all 23 published results match (5 valid accepted, 18 invalid rejected);
   - row 14 (s+n) still fails because masking gives `s+n mod 2^521 = s - (2^521 - n)`, not s, so the equation fails;
   - row 15 (s=n) still fails because n is already 521-bit and masking leaves n unchanged, so n*G = infinity does not equal R+eP;
   - a constructed signature with s_bad = s + 2^527 for valid row 0 is ACCEPTED by the masking verifier (masking maps s_bad back to valid s, and the challenge does not hash s), while reference.py and libsecp521r1 reject it.
   So the missing vector is exactly a row that would catch this implementation shortcut.

Script: `check_s_highbit.py` (clean-room Python verifier from the BIP text; reproduces all 23 published results before running the masked-rule comparison).

## Script output summary

```
Distinct s byte 0 values: ['0x00', '0x01', '0x02']
Rows with byte0 & 0x80 set: []
Rows with byte0 & 0xfe nonzero: ['14']
spec                mismatches=[] valid_accepted=5
norange             mismatches=[('14', False, True)] valid_accepted=6
masked521_nocheck   mismatches=[] valid_accepted=5
masked521_check     mismatches=[] valid_accepted=5
masked520_nocheck   mismatches=[] valid_accepted=5
Constructed row from CSV index 0 (s byte0 0x00 -> 0x80):
  s_bad = s_good + 2^527; s_bad >= N: True
  verify[spec]=False  verify[norange]=False
  verify[masked521_nocheck]=True  verify[masked521_check]=True
```

## Prior records and difference

- GRV-120625 (parent, source of this lead) counted high bits in node p521_tests\.cpp/JSON (sig[66] bits 0x01, 0x02, 0x04 exercised; 0x08-0x80 not), and explicitly asked this follow-up for the bips CSV and reference.py. It did not check the bips CSV or reference.py.
- GRV-124502 analysed the same bips CSV row 14/15/22 under range rules (drop check, reject s=0, s>n, s>=n-1), but did not test masking to 521 bits or a high-bit s; its "no range check" rule accepted row 14 via scalar reduction, unlike a 521-bit mask.
- GRV-120017 verified libsecp521r1 raw-byte overflow rejection of s >= n (including s >= 2^521) and left the reference.py/CSV half as a follow-up.
- FND-191669, FND-191435 and FND-192146 cover other vector gaps (reserved bits 2..5 of pk/R, key lengths/reserved bits, valid first-byte patterns) but not high bits of the scalar s.
- FND-191216 and GRV-124614 cover other missing rows in the same CSV/generator (sk=1, R=P).

No prior record states that the CSV never sets bit 0x80 (or 0x04..0x40) of s, or that a masking verifier passes all 23 rows and accepts 0x80 followed by a valid s.

## Limits / where verification stopped

- Static reading of the pinned C verifier, plus a clean-room Python model of the BIP; no C code was compiled or executed. libsecp521r1 overflow behavior is confirmed from scalars lines and matches GRV-120017's independent model.
- Valid signatures with s having byte 0 = 0x01 exist in principle (the range s in [2^520, n) is allowed), but no published row exercises one; the missing high-bit vector only needs any of the five valid signatures' s with byte 0 set to 0x80 or 0x81, so it is easily constructible.


## Script check_s_highbit.py

```python
#!/usr/bin/env python3
import csv, hashlib, sys

BIPS = "pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52"
CSV = f"{BIPS}/bip-p521-schnorr/test-vectors.csv"

P = 2**521 - 1
B = 0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
N = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
GX = 0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66
GY = 0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650
SIZE = 66
G = (GX, GY)

def point_add(p1, p2):
    if p1 is None: return p2
    if p2 is None: return p1
    (x1,y1),(x2,y2) = p1,p2
    if x1 == x2:
        if (y1+y2) % P == 0: return None
        lam = (3*x1*x1 - 3)*pow(2*y1, P-2, P) % P
    else:
        lam = (y2-y1)*pow(x2-x1, P-2, P) % P
    x3 = (lam*lam - x1 - x2) % P
    return (x3, (lam*(x1-x3) - y1) % P)

def point_mul(p, k):
    r = None
    for i in reversed(range(k.bit_length())):
        r = point_add(r, r)
        if (k >> i) & 1:
            r = point_add(r, p)
    return r

def bytes_from_int(x): return x.to_bytes(SIZE, "big")
def int_from_bytes(b): return int.from_bytes(b, "big")

def decode_point(b):
    if len(b) != SIZE or b[0] & 0x7E: return None
    parity = b[0] >> 7
    x = int_from_bytes(bytes([b[0] & 1]) + b[1:])
    if x >= P: return None
    c = (x*x*x - 3*x + B) % P
    y = pow(c, 2**519, P)
    if y*y % P != c: return None
    if y & 1 != parity: y = P - y
    if y & 1 != parity: return None
    return (x, y)

def frame(data): return len(data).to_bytes(8, "big") + data

def expand(tag, size, *parts):
    t = frame(b"libp521/v4") + frame(b"SHAKE256") + frame(tag.encode()) + size.to_bytes(8, "big")
    for part in parts: t += frame(part)
    return hashlib.shake_256(t).digest(size)

def hash_to_scalar(tag, *parts):
    return int_from_bytes(expand(tag, SIZE, *parts)) % N

def challenge(r, pk, msg):
    return hash_to_scalar("schnorr/challenge", r, pk, msg)

def verify_rule(msg, pubkey, sig, rule):
    if len(pubkey) != SIZE or len(sig) != 2*SIZE: return False
    pk = decode_point(pubkey)
    r = decode_point(sig[:SIZE])
    s = int_from_bytes(sig[SIZE:])
    if pk is None or r is None: return False
    if rule == "spec":
        if s >= N: return False
    elif rule == "masked521_nocheck":
        s = s & ((1 << 521) - 1)
    elif rule == "masked521_check":
        s = s & ((1 << 521) - 1)
        if s >= N: return False
    elif rule == "masked520_nocheck":
        s = s & ((1 << 520) - 1)
    elif rule == "norange":
        pass
    elif rule == "masked521_plus_range":
        # what a verifier that masks to 521 bits then compares to n does (same as check)
        s = s & ((1 << 521) - 1)
        if s >= N: return False
    else:
        raise ValueError(rule)
    e = challenge(sig[:SIZE], pubkey, msg)
    return point_mul(G, s) == point_add(r, point_mul(pk, e))

rows = list(csv.DictReader(open(CSV)))
print("rows:", len(rows), "CSV:", CSV)
print("row  result  s_first  s&0xfe  s>=2^521  s>=N  comment")
s_first_set = set()
s_high_rows = []
for row in rows:
    sig = bytes.fromhex(row["signature"])
    s = int_from_bytes(sig[SIZE:])
    s0 = sig[SIZE]  # byte 0 of s
    s_first_set.add(s0)
    if s0 & 0x80: s_high_rows.append(row["index"])
    print(f"{row['index']:>3}  {row['verification result']:<5}  0x{s0:02x}    0x{s0 & 0xfe:02x}    {str(s >= 2**521):<5}     {str(s >= N):<5} {row['comment']}")

print("\nDistinct s byte 0 values:", sorted(f"0x{x:02x}" for x in s_first_set))
print("Rows with byte0 & 0x80 set:", s_high_rows)
print("Rows with byte0 & 0xfe nonzero:", [r["index"] for r in rows if bytes.fromhex(r["signature"])[SIZE] & 0xfe])

print("\nRange-rule results on all 23 CSV rows:")
rules = ["spec", "norange", "masked521_nocheck", "masked521_check", "masked520_nocheck"]
for rule in rules:
    mismatches = []
    valid = 0
    for row in rows:
        pk = bytes.fromhex(row["public key"])
        msg = bytes.fromhex(row["message"])
        sig = bytes.fromhex(row["signature"])
        got = verify_rule(msg, pk, sig, rule)
        want = row["verification result"].upper() == "TRUE"
        if got: valid += 1
        if got != want: mismatches.append((row["index"], want, got))
    print(f"  {rule:20s} mismatches={mismatches} valid_accepted={valid}")

# Construct an otherwise valid signature with byte 0 of s high bit 0x80 set.
base = rows[0]
pk = bytes.fromhex(base["public key"])
msg = bytes.fromhex(base["message"])
sig = bytes.fromhex(base["signature"])
s_good = int_from_bytes(sig[SIZE:])
bad_sig = sig[:SIZE] + bytes([sig[SIZE] | 0x80]) + sig[SIZE+1:]
s_bad = int_from_bytes(bad_sig[SIZE:])
print("\nConstructed row from CSV index 0 (s byte0 0x%02x -> 0x%02x):" % (sig[SIZE], bad_sig[SIZE]))
print("  s_good =", hex(s_good))
print("  s_bad  = 0x%x  (s_bad - s_good = 2^%d)" % (s_bad, (s_bad-s_good).bit_length()-1))
print("  s_bad >= N:", s_bad >= N, " s_bad & ((1<<521)-1) == s_good:", (s_bad & ((1<<521)-1)) == s_good)
for rule in rules:
    print(f"  verify[{rule:20s}] = {verify_rule(msg, pk, bad_sig, rule)}")

# Also check a row with s byte0 0x01 (if any valid row has high word bit): construct 0x81.
for idx in ["0", "1", "2", "3", "4"]:
    row = rows[int(idx)]
    sig = bytes.fromhex(row["signature"])
    if sig[SIZE] & 1:
        pk = bytes.fromhex(row["public key"]); msg = bytes.fromhex(row["message"])
        bad = sig[:SIZE] + bytes([sig[SIZE] | 0x80]) + sig[SIZE+1:]
        print(f"  valid row {idx} s[0]=0x{sig[SIZE]:02x}: set 0x80 -> 0x{bad[SIZE]:02x}; spec={verify_rule(msg,pk,bad,'spec')} masked={verify_rule(msg,pk,bad,'masked521_nocheck')}")
```
