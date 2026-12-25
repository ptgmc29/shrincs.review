---
id: FND-196259
type: finding
title: P-521 undefined hash-type tests use only valid 132-byte signature prefixes
summary: feature_p521_tapscript.py and pq_script_assets.json test 0x04, 0x80 and 0xff with a valid 132-byte signature prefix and expect the hash-type error, but no case pairs invalid 132-byte signature bytes with an undefined hash type and expects that error.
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
task: TASK-952266
lease: LSE-229459
finding_type: vector-gap
claim: No test in feature_p521_tapscript.py or pq_script_assets.json pairs an invalid 132-byte signature with an undefined hash type 0x04, 0x80 or 0xff and expects the hash-type error; every such case uses a valid default-hash-type signature prefix, and the only invalid 132-byte signatures expect the signature error with no explicit hash type.
targets:
- COD-hashstone-pr7-tapscript-c2
- COD-hashstone-pr6-p521-subtree
claimed_severity: informational
assumptions:
- Static source and JSON reading at PIN-EXT-ext-hashstone-rest commit b469e9c9409301429f46a1fbeda005df702e7ca0; no node C++ was built or executed, and no contributor code was run.
- All 168 rows of pq_script_assets.json were scanned for P-521 errors, 133-byte first witness items ending in 0x04, 0x80 or 0xff, and constant-byte 132- or 133-byte first witness items; only rows 129-131 end in those undefined hash types.
- The BIP test vector file under PIN-EXT-ext-hashstone-bips was checked for comparison and has the same valid-prefix cases; the answer is scoped to the two files named by the lead.
evidence: 'Blobs verified with git hash-object at pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0: test/functional/feature_p521_tapscript.py 1c7121fdd89c2baf8be839a70de4957ffcd21a39; src/test/data/pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44; the interpreter.cpp source under src/script/ (blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330); and bip-tapscript-c2/test-vectors.json 0a57e3e2c891f327d31691cf13b0a9de43875a3f under pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52. feature_p521_tapscript.py line 66 defines ERR_HASHTYPE as ''Invalid P-521 signature hash type''; lines 197-202 define sign(tx, ..., hash_type=0), which returns the 132-byte p521.sign output plus bytes([hash_type]) only when hash_type is nonzero; lines 236-238 append bytes([ht]) to self.sign(case, tx, sp, ''single'', 0)[:L * 2] for ht in (0x04, SIGHASH_ANYONECANPAY, 0xff) and expect ERR_HASHTYPE; lines 251-252 dump and block_submit with ERR_HASHTYPE. pq_script_assets.json:
  row 107 (lines 3237-3250) has a 132-byte first witness item of 0x01 repeated, no hash-type byte, and error ''Invalid P-521 signature''; row 123 (lines 6564-6576) has a 133-byte non-constant item ending 0x00 and error ''Invalid P-521 signature hash type''; row 129 (lines 6685-6697) ends 0x04, row 130 (lines 6706-6718) ends 0x80, and row 131 (lines 6727-6739) ends 0xff, each with a non-constant 132-byte prefix and error ''Invalid P-521 signature hash type''; row 132 (lines 6749-6761) ends 0x03 and has the same hash-type error; row 141 (lines 6934-6946) has a 132-byte first witness item of 0x01 repeated, no hash-type byte, and error ''Invalid P-521 signature''. interpreter.cpp lines 1632-1635 allow only hash_type <= 0x03 or 0x81..0x83 in SignatureHashSchnorr; lines 1884-1902: CheckP521Signature pops a trailing hash-type byte for 133-byte signatures, rejects explicit 0x00 at line 1894, calls SignatureHashSchnorr with key_version 0x04 at line 1898, maps failure to SCRIPT_ERR_P521_SIG_HASHTYPE
  at line 1899, and calls VerifyP521Signature only at line 1901. Own script census_p521_hashtype.py (stdlib only, run with python3) over all 168 rows found 21 P-521-error rows, only rows 129-131 as 133-byte first witness items ending in 0x04/0x80/0xff, and only rows 107 and 141 as constant-byte 132- or 133-byte first witness items; it also found the same three valid-prefix rows at bip-tapscript-c2/test-vectors.json rows 104-106. No row pairs an invalid 132-byte signature with 0x04, 0x80 or 0xff. Commands: git hash-object on the four files; nl -ba ranges on feature_p521_tapscript.py and pq_script_assets.json; python3 census_p521_hashtype.py.'
finder_confidence: 0.97
prior_art: GRV-122282 established that feature_p521_tapscript.py lines 236-238 check 0x04, 0x80 and 0xff using the 132-byte signature produced by sign and that CheckP521Signature returns the hash-type error before VerifyP521Signature; this check extends it by inspecting the 132-byte prefix in all three pq_script_assets.json rows and contrasting it with the only invalid 132-byte signatures, rows 107 and 141, which expect the signature error and carry no explicit hash type. GRV-120608 addressed SIGHASH_SINGLE without an output, another valid-signature case that fails message construction; GRV-120086 examined a negated-key signature under SIGHASH_DEFAULT; GRV-122587 audited key-size charges, not hash-type precedence.
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 197-202
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L197-L202
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 236-238
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L236-L238
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 6685-6739
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L6685-L6739
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 3237-3250
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L3237-L3250
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 6934-6946
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L6934-L6946
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1632-1635
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1632-L1635
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1884-1902
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1884-L1902
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 1-202
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L1-L202
links:
- type: about
  target: COD-hashstone-pr7-tapscript-c2
- type: cites
  target: GRV-122282
- type: cites
  target: GRV-120608
- type: cites
  target: GRV-120086
- type: cites
  target: GRV-122587
---

# P-521 undefined hash-type tests use only valid 132-byte signature prefixes

## What the text says

feature_p521_tapscript.py, lines 236-238, loops over undefined hash types 0x04, SIGHASH_ANYONECANPAY (0x80) and 0xff. For each it takes the 132-byte signature produced by sign with the default hash type, appends the byte, and expects the hash-type error, "Invalid P-521 signature hash type". pq_script_assets.json, rows 129-131, has the same three cases, and row 123 has an explicit 0x00 case.

## The issue

This is a test-coverage gap in feature_p521_tapscript.py and pq_script_assets.json, not a defect in the signature rule. In every hash-type failure case the 132-byte part is a valid signature over the default-hash-type message, not arbitrary or invalid signature bytes. No case pairs invalid 132-byte signature bytes with 0x04, 0x80 or 0xff and expects the hash-type error rather than the signature error.

## Does it matter

A verifier that parses or verifies the 132-byte signature before rejecting an undefined hash type would pass every case in these files, because the tested 132-byte prefixes are valid signatures. It could reject an invalid 132-byte signature with the signature error instead of the hash-type error without any test failing. The interpreter rejects undefined hash types before verification today, so no current result is wrong.

## What would fix it

Add one failure case to feature_p521_tapscript.py and its pq_script_assets.json row for each of 0x04, 0x80 and 0xff whose 132-byte signature is invalid, such as 132 bytes of 0x01, expecting the hash-type error. Consider the same invalid-prefix case for explicit 0x00.

## Words I introduce

coverage gap: a case that no test or asset row exercises. prefix: the 132 signature bytes before the optional hash-type byte.

# Working notes: TASK-952266 (LEAD-auto-GRV-122282-1)

Question: Does feature_p521_tapscript.py also test invalid 132B signature bytes paired with 0x04/0x80/0xff? Does any test in feature_p521_tapscript.py or pq_script_assets.json pair garbage 132B bytes with 0x04/0x80/0xff to assert ERR_HASHTYPE over ERR_SIG?

## Answer

No. Both corpora test those three undefined hash types only with a valid 132-byte signature produced by `sign(..., hash_type=0)` and then append the hash-type byte. The only invalid 132-byte signature cases (constant 0x01 fill) carry no explicit hash-type byte and expect ERR_SIG ("Invalid P-521 signature"), not ERR_HASHTYPE.

## Sources and blobs (PIN-EXT-ext-hashstone-rest, b469e9c94093)

- test/functional/feature_p521_tapscript.py, blob 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  - L66: `ERR_HASHTYPE = "Invalid P-521 signature hash type"`
  - L197-202: `sign(..., hash_type=0)` returns `p521.sign(...) + (bytes([hash_type]) if hash_type else b"")`; with default 0 it is the 132-byte signature only.
  - L236-238: for `ht in (0x04, SIGHASH_ANYONECANPAY, 0xff)`, uses `self.sign(case, tx, sp, "single", 0)[:L * 2] + bytes([ht])`, expects ERR_HASHTYPE.
  - L271: `b"\x01" * (2 * L)` (132 bytes) expects ERR_SIG, no hash-type byte.
- src/test/data/pq_script_assets.json, blob bbd10b27dfb115ee1d99ebb7a78e48ca36281e44 (168 rows)
  - Row 107 (L3237-3250): P2MR/P-521, 132-byte 0x01 fill, error `Invalid P-521 signature`.
  - Row 123 (L6564-6576): explicit hash type 0x00 with valid 132-byte prefix, error `Invalid P-521 signature hash type`.
  - Rows 129 (L6685-6697), 130 (L6706-6718), 131 (L6727-6739): 0x04, 0x80, 0xff; 133-byte first witness item is non-constant (starts 0x80/0x01/0x00), error `Invalid P-521 signature hash type`.
  - Row 132 (L6749-6761): SIGHASH_SINGLE without output, valid 132-byte prefix + 0x03, hash-type error.
  - Row 141 (L6934-6946): 132-byte 0x01 fill, error `Invalid P-521 signature`.
- interpreter.cpp under src/script/, blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  - L1632-1635: SignatureHashSchnorr rejects hash_type outside 0x00..0x03 and 0x81..0x83.
  - L1884-1902: CheckP521Signature pops hashtype at L1893, rejects explicit 0x00 at L1894, calls SignatureHashSchnorr with key_version 0x04 at L1898, maps failure to SCRIPT_ERR_P521_SIG_HASHTYPE at L1899, calls VerifyP521Signature only at L1901.
- PIN-EXT-ext-hashstone-bips bip-tapscript-c2/test-vectors.json, blob 0a57e3e2c891f327d31691cf13b0a9de43875a3f: rows 98/104-106 repeat the same valid-prefix cases.

## Census script

`census_p521_hashtype.py` (stdlib only) scans all 168 rows:
- P-521 errors: rows 107, 123, 129-138, 141, 145, 147, 149, 151-152, 154, 164-165.
- 133-byte first witness ending 04/80/ff: only rows 129, 130, 131; all non-fill.
- Constant-byte 132/133-byte first witness: only rows 107 and 141; both ERR_SIG, no hash-type byte, length 132.
- BIPs file rows 104-106: same valid prefixes.

## Interpretation

This is a vector-gap (informational). A verifier that checks signature parsing/verification before the hash-type allowlist could pass existing cases because the 132-byte prefixes are valid default-hash-type signatures, while returning ERR_SIG instead of ERR_HASHTYPE for malformed 132-byte bytes. The current interpreter does not have this precedence bug (it rejects hash types before verification), so no current node behavior is wrong. A fix is adding an invalid 132-byte signature (e.g., 132 bytes of 0x01) plus each of 0x04/0x80/0xff expecting ERR_HASHTYPE, and optionally the same for explicit 0x00.

## Prior records

GRV-122282 is the parent null result; it established the existing valid-prefix tests and interpreter precedence but did not test invalid signature bodies. GRV-120608 covers SIGHASH_SINGLE without output; GRV-120086 covers negkey under SIGHASH_DEFAULT; GRV-122587 covers key-size charges. None report this vector gap.

No further follow-ups (terminal task).


## Script census_p521_hashtype.py

```python
#!/usr/bin/env python3
"""Census of P-521 hash-type failure rows in pq_script_assets.json and feature_p521_tapscript.py.
Reads pinned JSON/text only; pure stdlib. Prints every fact cited in the record.
"""
import json, os, subprocess

REST = "pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0"
bips_dir = None
for d in os.listdir("/data/pins"):
    if d.startswith("bitcoin-hashstone--bips"):
        bips_dir = os.path.join("/data/pins", d)

def blob(path):
    return subprocess.check_output(["git","hash-object",path], text=True).strip()

fpath = os.path.join(REST, "test/functional/feature_p521_tapscript.py")
jpath = os.path.join(REST, "src/test/data/pq_script_assets.json")
print("feature blob:", blob(fpath))
print("json blob:", blob(jpath))
lines = open(fpath).read().splitlines()
print("\n-- feature_p521_tapscript.py lines mentioning ERR_HASHTYPE --")
for i,l in enumerate(lines,1):
    if "ERR_HASHTYPE" in l:
        print(f"{i}: {l}")
print("\n-- feature lines 229-238 --")
for i in range(229,239):
    print(f"{i}: {lines[i-1]}")

data = json.load(open(jpath))
print(f"\npq_script_assets.json rows: {len(data)}")

def get_w0(row):
    f = row.get("failure") or {}
    w = f.get("witness") or []
    return w[0] if w else None

def desc(w):
    if w is None: return "none"
    b = bytes.fromhex(w)
    fill = len(b)>0 and all(x==b[0] for x in b)
    return f"len={len(b)} first={b[0]:#04x} last={b[-1]:#04x} fill={fill} prefix={b[:4].hex()}"

print("\n-- all rows whose error mentions P-521 --")
for i,row in enumerate(data):
    err = row.get("error","")
    if "P-521" in err:
        print(f"row {i}: err={err!r} comment={row.get('comment')!r} w0={desc(get_w0(row))}")

print("\n-- all rows with 133-byte first witness item ending 04/80/ff --")
for i,row in enumerate(data):
    w0 = get_w0(row)
    if w0 and len(w0)//2 == 133 and w0[-2:] in ("04","80","ff"):
        print(f"row {i}: last={w0[-2:]} err={row.get('error')!r} comment={row.get('comment')!r} w0={desc(w0)}")

print("\n-- all rows with a constant-byte 132- or 133-byte first witness item --")
for i,row in enumerate(data):
    w0 = get_w0(row)
    if w0:
        b = bytes.fromhex(w0)
        if len(b) in (132,133) and all(x==b[0] for x in b):
            print(f"row {i}: len={len(b)} byte={b[0]:#04x} err={row.get('error')!r} comment={row.get('comment')!r}")

# Rows whose comment mentions undefined hash type
print("\n-- all rows whose comment mentions undefined hash type --")
for i,row in enumerate(data):
    c = row.get("comment","")
    if "undefined hash type" in c:
        print(f"row {i}: err={row.get('error')!r} comment={c!r} w0={desc(get_w0(row))}")

# BIPs vectors comparison
if bips_dir:
    tv = os.path.join(bips_dir, "bip-tapscript-c2/test-vectors.json")
    if os.path.exists(tv):
        print("\nBIPs test-vectors blob:", blob(tv))
        tdata = json.load(open(tv))
        print("rows:", len(tdata))
        def tw0(row):
            f = row.get("failure") or {}
            w = f.get("witness") or row.get("witness") or []
            return w[0] if w else None
        for i,row in enumerate(tdata):
            err = row.get("error","") or ""
            c = row.get("comment","") or ""
            if "undefined hash type" in c or ("P-521" in err and "hash type" in err):
                print(f"tv row {i}: err={err!r} comment={c!r} w0={desc(tw0(row))}")
```
