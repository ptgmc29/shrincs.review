---
id: FND-206702
type: finding
title: verify.csv lacks stateful indicator mutation at unchanged signature length
summary: verify.csv covers stateful indicators 0-254 and stateless 255, but no invalid stateful row changes the indicator while keeping length. A verifier deriving stateful leaf height from length instead of the indicator passes all 156 rows and accepts a 548-byte 0xfe signature retagged 0x00, 0x02, or 0xfd.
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
task: TASK-133984
lease: LSE-242070
finding_type: vector-gap
claim: verify.csv has no invalid row that changes a stateful signature's indicator byte to a different valid leaf height while preserving its original length, so a verifier that dispatches stateless on 0xff but derives stateful leaf height from signature length passes all 156 rows and accepts a 548-byte signature whose indicator is changed from 0xfe to 0x00, 0x02, or 0xfd.
targets:
- SPC-anthropic-000011-vectors-lean
- SPC-shrincs-md
- CON-prior-art-test-vectors-todo
claimed_severity: informational
assumptions:
- Pinned R4 files are the only source of requirements; no network or remote repository was used.
- The independent Python model is a transcription of pinned verify.c logic using hashlib SHA-256; it reproduced all 156 expected verify.csv results with zero mismatches.
- The 548-byte retag cases are derived from the valid verify.csv line 2 stateful row (indicator 0xfe) by changing only byte 0; they are not shipped in verify.csv.
- 'No shipped implementation defect is claimed: pinned verify.c, the Python reference, and Lean Proof/Shrincs/Wire.lean derive the stateful length from the indicator height.'
- The C verifier was not compiled because OpenSSL development headers are absent in this environment; all execution used the independent Python model.
evidence: 'At PIN-R4-anthropic-000011 (a9d52cd52f439085d5bcb306a8c318cd258878e9) verified blobs: verify.csv 53656185491d8e6fd4d9635c6e4ede0024e3928c (sha256 551072cd9ad749e32e3d5cb2edfec543f37c378dd08d86dcef7d12562e77a30f), verify_long.csv 0dd2df48f99826855fbaeb49bc9648d7d9fca0a4, generate.py 2bcd1c06349c355ab541c7a517e0e6a44744a14b, verify.c 2cefe2bae36404c7325a05a7b1f0e674747076f7, faults.py d332e09599412496766a80e5f83ce94cea846105, 14-testing.md 73099a76315a9617771e6d82b0a0dfa9707463bb; PIN-R4-bip bip-XXXX.md 1269d9fabe800d835f1cec0a09066c6c3a4cb763. Census of verify.csv (156 data rows, 66 TRUE/90 FALSE): valid stateful rows 1-55 (lines 2-56) have first bytes {00,7f,80,bd,be,bf,c0,c6,c7,ce,cf,d6,d7,de,df,e0,e6,e7,ee,ef,f6,f7,f8,fd,fe}; valid stateless rows are data rows 56-63 and 133-135 (lines 57-64 and 134-136), all 0xff; 0xff rows total 34 (11 TRUE, 23 FALSE); no row begins 0x02; the only 0x00 row is data row 23/line 24 (valid depth 255, length 4619). Invalid framing rows: line 87
  depth0 (0xff, 531), line 88 empty (0 bytes), line 89 indicator alone (0xfe, 1), line 97 stateless indicator 254 (0xfe, 5777), line 98 stateless indicator removed (0x28, 5776), line 90 stateful last byte removed (0xfd, 563), line 119/148 appended (0xfe, 549). generate.py lines 102-120 confirms the constructions; every untruncated invalid stateful row uses the indicator matching its builder height. verify.c lines 107-110 compute height/depth/width/length from sig.p[0]; line 131 dispatches only sig.p[0]==255. bip-XXXX.md lines 3250-3266 require the indicator to select mode/height and exact length, and lines 3306-3320 compute stateful length from leaf height. Own scripts verify_mode_rows.py and verify_model.py (independent Python transcription of verify.c): correct model matched 156/156 rows; a stateful height-from-length variant (dispatch on 0xff unchanged, then recover depth from signature length and set height=255-depth) also matched 156/156 expected results, and accepted verify.csv line
  2''s 548-byte signature with byte 0 changed to 0x00, 0x02, or 0xfd, which the correct model rejected. faults.py lines 81-88 lists ''depth taken from the length'', ''mode taken from the length'', and ''depth 0 allowed'' but no height-from-indicator-versus-length fault.'
finder_confidence: 0.96
prior_art: GRV-126382 classified verify.csv's exact-length plus/minus one, truncation, trailing-byte and empty-signature rows in both modes, but did not examine indicator-byte mutations that preserve length; this check adds the missing stateful indicator mutation and a length-derived-height verifier that passes all 156 rows. GRV-125936 classified the same 90 invalid rows for child-order isolation and likewise left indicator height uncovered, and GRV-133127 checked length arithmetic and the depth-63/64 boundary. FND-186386 only showed that ctx>255 is rejected before dispatch and fuzz.c cannot reach truncation.
follow_ups:
- title: Which verify.csv rows catch faults.py's mode-from-length and depth-0 dispatch faults?
  question: When the 'mode taken from the length' and 'depth 0 allowed' faults in faults.py are applied to verify.c, which rows of verify.csv reject each fault, and does removing the 531-byte depth-0 row leave either fault undetected?
  why: Knowing the per-row detectors shows whether the 531-byte depth-0 row is the only guard against accepting depth-0 stateful signatures and whether the mode-dispatch fault battery depends on one row.
  targets:
  - SPC-anthropic-000011-vectors-lean
  - SPC-shrincs-md
  severity_guess: informational
  suggested_kind: lead-research
- title: Do node and hashstone unit tests cover stateful indicator mutation at unchanged length?
  question: Outside shrincs_vectors.json, do the pinned node and hashstone tests (shrincs_tests.cpp malformed_input and feature_p2mr.py) exercise a stateful signature whose indicator byte is changed to another leaf height at unchanged length, or is the indicator-complemented row 31 of each shrincs_vectors.json the only such check?
  why: If row 31 is the only same-length stateful indicator mutation, removing or regenerating those vector rows would drop the check that stateful height comes from the indicator rather than signature length.
  targets:
  - COD-net-node-shrincs-verify
  - IMP-hashstone-bitcoin
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/vectors/verify.csv
  blob: 53656185491d8e6fd4d9635c6e4ede0024e3928c
  lines: 1-157
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/verify.csv#L1-L157
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/vectors/verify.csv
  blob: 53656185491d8e6fd4d9635c6e4ede0024e3928c
  lines: 86-98
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/verify.csv#L86-L98
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/vectors/generate.py
  blob: 2bcd1c06349c355ab541c7a517e0e6a44744a14b
  lines: 102-120
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/generate.py#L102-L120
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/vectors/verify.c
  blob: 2cefe2bae36404c7325a05a7b1f0e674747076f7
  lines: 105-131
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/verify.c#L105-L131
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/vectors/faults.py
  blob: d332e09599412496766a80e5f83ce94cea846105
  lines: 81-88
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/faults.py#L81-L88
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/14-testing.md
  blob: 73099a76315a9617771e6d82b0a0dfa9707463bb
  lines: 17-27
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/14-testing.md#L17-L27
- pin: PIN-R4-bip
  path: bip-XXXX.md
  blob: 1269d9fabe800d835f1cec0a09066c6c3a4cb763
  lines: 3250-3266
  permalink: https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3250-L3266
- pin: PIN-R4-bip
  path: bip-XXXX.md
  blob: 1269d9fabe800d835f1cec0a09066c6c3a4cb763
  lines: 3296-3320
  permalink: https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3296-L3320
links:
- type: about
  target: SPC-anthropic-000011-vectors-lean
- type: cites
  target: GRV-126382
- type: cites
  target: GRV-125936
- type: cites
  target: GRV-133127
- type: cites
  target: FND-186386
---

# verify.csv lacks stateful indicator mutation at unchanged signature length

## What the text says

The SHRINCS BIP, lines 3250-3266, says the first byte is an indicator byte: 255 selects stateless verification, any other byte is a stateful leaf height, and the indicator determines the exact accepted length. Lines 3306-3320 compute stateful length from that height. verify.csv has valid stateful indicators 0-254 and stateless 255, plus invalid rows for a 531-byte 0xff signature, a one-byte 0xfe signature, a 563-byte truncation, and a 5777-byte stateless signature changed to 0xfe.

## The issue

verify.csv has no invalid row that changes a stateful signature's indicator byte to another valid leaf height while keeping its stateful length. Untruncated invalid stateful rows keep the build height; the 531-byte depth-zero row has indicator 255. A verifier that dispatches on 0xff but derives stateful height from length, ignoring the indicator, passes all 156 rows and accepts a 548-byte stateful signature retagged from 0xfe to 0x00, 0x02, or 0xfd.

## Does it matter

Such a port would accept signatures whose indicator contradicts their length, contrary to lines 3250-3266 and 3306-3320, so nodes could disagree on validity. The C verifier at verify.c lines 107-110 and the Python reference derive height from the indicator; this is vector coverage, not a verifier defect.

## What would fix it

Add a verify.csv row that takes a valid 548-byte stateful signature and changes only its first byte to 0x00 or 0x02, keeping length and body. The expected result is false because the new height requires another length; a 0xfd row covers the adjacent height.

## Words I introduce

None.

# Working notes — LSE-242070 / TASK-133984

Question: How does `verify.csv` partition stateful versus stateless framing tags and test invalid mode bytes?

## Pins and hashes checked

- `PIN-R4-anthropic-000011`, anthropics/crypto-notes @ `a9d52cd52f439085d5bcb306a8c318cd258878e9`, `notes/000011-bitcoin-upgrade/`:
  - `scripts/vectors/verify.csv` git blob `53656185491d8e6fd4d9635c6e4ede0024e3928c`; sha256 `551072cd9ad749e32e3d5cb2edfec543f37c378dd08d86dcef7d12562e77a30f`
  - `scripts/vectors/verify_long.csv` blob `0dd2df48f99826855fbaeb49bc9648d7d9fca0a4`
  - `scripts/vectors/generate.py` blob `2bcd1c06349c355ab541c7a517e0e6a44744a14b`
  - `scripts/vectors/verify.c` blob `2cefe2bae36404c7325a05a7b1f0e674747076f7`
  - `scripts/vectors/faults.py` blob `d332e09599412496766a80e5f83ce94cea846105`
  - `scripts/vectors/README.md` blob `cf3e5aba29443341e0b2fac9355703e86b8a3fa1`
  - `14-testing.md` blob `73099a76315a9617771e6d82b0a0dfa9707463bb`
- `PIN-R4-bip`, SHRINCS/bips @ `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX.md` blob `1269d9fabe800d835f1cec0a09066c6c3a4cb763`.

## Answer to the question

Every byte value is a legal indicator: 0..254 is a stateful leaf height (depth `255-b`), and 255 is stateless (`bip-XXXX.md` L3250-3252, L3293-3301). There is therefore no invalid indicator value for a `uint8_t`; invalid framing can only be a length that disagrees with the indicator, or the mode dispatch accepting the wrong branch. The BIP's trailing `else` comment at L3335-3336 is itself marked unreachable for `FXMSS_HEIGHT == 255`.

### `verify.csv` census (156 data rows, 66 TRUE / 90 FALSE)

- Valid stateful: data rows 1-55 (file lines 2-56). First bytes cover `{00,7f,80,bd,be,bf,c0,c6,c7,ce,cf,d6,d7,de,df,e0,e6,e7,ee,ef,f6,f7,f8,fd,fe}`. Only line 24 (data row 23) starts with `0x00`; it is the valid depth-255, length-4619 row. No row starts with `0x02`.
- Valid stateless: data rows 56-63 and 133-135 (lines 57-64 and 134-136), all first byte `0xff`.
- Across the file, `0xff` appears in 34 rows: 11 TRUE and 23 FALSE.
- Invalid framing-related rows:
  - line 87: `stateful: depth 0` — first byte `0xff`, length 531. Dispatches stateless and fails `5777`.
  - line 88: `stateful: empty signature` — length 0 (rejected before dispatch, `verify.c` L130).
  - line 89: `stateful: indicator alone` — `0xfe`, length 1.
  - line 90: `stateful: last byte (zero) removed` — `0xfd`, length 563 (expected 564).
  - line 97: `stateless: indicator 254` — length 5777, first byte changed `0xff -> 0xfe`; this is the one same-length indicator-byte mutation in the file, and it catches stateless-to-stateful/`>=254` dispatch faults.
  - line 98: `stateless: indicator removed` — `0x28`, length 5776 (first byte of R).
  - lines 119/148: stateful +1 byte (`0xfe`, 549); lines 128/151: stateless +1 byte (`0xff`, 5778); line 141: stateless +16 bytes.
- Missing case: no invalid row changes a stateful signature's indicator byte to another valid height while preserving its length. `generate.py` L102-120 shows the invalid stateful rows are built with indicators matching their builder depth (except truncated `indicator alone` and the `depth 0`/255 case).

## Executed check and mutation result

Scripts kept in `the work folder`:
- `verify_mode_rows.py`: parses only the pinned CSV, classifies each row by first byte, checks expected stateful length `531 + ceil(min(depth,64)/8) + 16*depth`; reports monotonic lengths 548..4619 and stateless 5777.
- `verify_model.py`: independent Python transcription of `verify.c` using `hashlib.sha256` (no pinned code executed). Correct model reproduced all 156 expected results with 0 mismatches.

Mutation model: dispatch stateless only on `sig[0] == 0xff` (as in `verify.c` L131), but inside stateful ignore the indicator height and recover `depth` by finding the unique `D` with `len(sig) == 531 + width(D) + 16*D`, then set `height = 255 - D`.

Results:
```
correct rows 156 mismatches 0 []
derive  rows 156 mismatches 0 []
orig row1 indicator 0xfe len 548 correct True
retagged indicator 0x00 len 548: correct=False derive_height=True
retagged indicator 0x02 len 548: correct=False derive_height=True
retagged indicator 0xfd len 548: correct=False derive_height=True
```
Thus a plausible "field ignored" stateful-height-from-length verifier passes every shipped row and accepts a valid 548-byte signature whose indicator is retagged to `0x00`, `0x02`, or `0xfd`.

## Specification requirement and existing tests

- `bip-XXXX.md` L3250-3266 requires the indicator byte to tell the verifier which component to use and to determine the exact accepted signature length; L3306-3320 computes `leaf_height = indicator`, `leaf_depth = 255 - leaf_height`, and exact `fxmss_signature` length.
- `verify.c` L107-110 does read `height = sig.p[0]`, computes depth/width and checks `sig.n == 531 + width + 16*depth`. So the shipped verifier is correct; the gap is in `verify.csv`.
- Lean `Proof/Shrincs/Wire.lean` `verify_cons` / `verify_stateful` already ties accepted stateful byte length to `255 - p.1.1` (indicator height).
- `14-testing.md` L17-27 describes 156 vectors, 34 hand faults and 975 automatic changes; `faults.py` L81-88 contains `"depth taken from the length"` (still uses indicator-derived `width`, and row 91-ish root-reached-early catches it), `"mode taken from the length"`, and `"depth 0 allowed"`, but no fault that derives `height` from length while preserving 0xff dispatch.

## Prior records

- `GRV-126382` (in required prior list) classified exact-length +/-1, trailing bytes, empty signature and one-byte indicator rows in both modes; it did not examine length-preserving indicator retags of stateful rows.
- `GRV-125936` classified invalid rows for child-order isolation; also did not cover indicator height. `GRV-133127` checked length arithmetic/depth-63-64. `FND-186386` covered `ctx>255` guard before dispatch.
- `FND-187311` confirms stateless indicator 255 = `FXMSS_HEIGHT` and stateful depths via 255-height in the hashstone implementation/spec; not about `verify.csv` row coverage.
- Node and hashstone `shrincs_vectors.json` both have an "indicator complemented" stateful row 31 (first byte `0x41` at unchanged 1579/1575 bytes), unlike `verify.csv`; this is why the missing case is specific to the anthropics vector file.
- Duplicate check (`context/4-duplicate_check.json`) returned no duplicate task; nearest items included TASK-135223 (Test/Vectors.lean swapping stateful/stateless mode tags) and TASK-128788 (`verify.c` disambiguation up to 4619 vs 5777), neither reporting this missing row.

## Limits

- No network. C verifier was not compiled because OpenSSL headers (`openssl/sha.h`) are absent in the environment; verification used the independent Python transcription of `verify.c`.
- The wrong verifier is a model of an implementation that ignores the indicator height after dispatch; the pinned implementations all read height from `sig[0]` and are not defective.
- `context/3-lineage_tree.json` is truncated/invalid JSON at the provided 60,000-char boundary; not relied on.


## Script verify_mode_rows.py

```python
#!/usr/bin/env python3
"""Classify verify.csv / verify_long.csv SHRINCS 0.2.0 framing rows (TASK-133984).

Reads the pinned CSVs only; no contributor code imported or executed.
"""
import csv, hashlib, collections
BASE = "pins/anthropics--crypto-notes-a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/"
csv.field_size_limit(10**9)

def slen(depth):
    return 531 + ((depth + 7)//8 if depth < 64 else 8) + 16*depth

for fn in ("verify.csv", "verify_long.csv"):
    raw = open(BASE+fn,'rb').read()
    rows = list(csv.DictReader(open(BASE+fn)))
    print(f"{fn}: rows={len(rows)} sha256={hashlib.sha256(raw).hexdigest()} valid={sum(r['result']=='TRUE' for r in rows)} invalid={sum(r['result']=='FALSE' for r in rows)}")
    for i,r in enumerate(rows,1):
        sig=bytes.fromhex(r['signature']); ind = sig[0] if sig else None
        mode = r['comment'].split(':',1)[0]
        desc=[]
        if ind==255: desc.append("indicator=0xff -> stateless path")
        elif ind is not None: desc.append(f"indicator={ind:#04x} -> stateful height {ind} depth {255-ind}")
        else: desc.append("empty")
        if sig:
            if ind == 255:
                ok = len(sig)==5777
                desc.append(f"len={len(sig)} stateless_len_ok={ok}")
            else:
                d=255-ind if ind is not None else None
                if d is not None:
                    ok = len(sig)==slen(d)
                    desc.append(f"len={len(sig)} stateful_expected={slen(d)} len_ok={ok}")
        # rows where comment mode disagrees with path chosen by first byte, or indicator-only mutation
        if r['result']=='FALSE' and (("indicator" in r['comment']) or ("depth 0" in r['comment']) or (mode=='stateless' and ind!=255)):
            print(f"  row {i}: {r['comment']!r} result={r['result']} first={ind} len={len(sig)}; " + "; ".join(desc))
    # valid framing summary
    vt = [(i,r) for i,r in enumerate(rows,1) if r['result']=='TRUE']
    sf = [(i,r) for i,r in vt if r['signature'][:2] != 'ff']
    sl = [(i,r) for i,r in vt if r['signature'][:2] == 'ff']
    print(f"  valid stateful rows: {len(sf)} rows {sf[0][0]}-{sf[-1][0]}; first bytes {sorted({r['signature'][:2] for _,r in sf})}")
    print(f"  valid stateless rows: {len(sl)} rows {[i for i,_ in sl]}")
    print(f"  first-byte value 0x00 rows: {[(i,r['result'],r['comment']) for i,r in enumerate(rows,1) if r['signature'][:2]=='00']}")
    print(f"  first-byte value 0x02 rows: {[(i,r['result'],r['comment']) for i,r in enumerate(rows,1) if r['signature'][:2]=='02']}")
    print(f"  first-byte value 0xff rows: {collections.Counter(r['result'] for r in rows if r['signature'][:2]=='ff')}")

# Strict monotonicity of stateful expected length over depths 1..255
L = [slen(d) for d in range(1,256)]
assert all(L[i] < L[i+1] for i in range(len(L)-1))
assert slen(1)==548 and slen(255)==4619 and L[-1] < 5777
print(f"stateful length strictly increasing over depths 1..255: {slen(1)}..{slen(255)}, all < stateless 5777")
# No single-byte indicator change on a valid signature can preserve the expected-length gate.
print("Every indicator value 0..254 is a valid stateful height; 255 is stateless. No byte value is an invalid tag.")
```


## Script verify_model.py

```python
#!/usr/bin/env python3
"""Independent transcription of anthropics verify.c (R4) using hashlib SHA-256.
Only for testing dispatch/length mutations against verify.csv; not contributor code."""
import csv, hashlib, sys
P='pins/anthropics--crypto-notes-a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/verify.csv'
csv.field_size_limit(10**9)

ZERO=bytes(64)
def H(*parts):
    h=hashlib.sha256()
    for p in parts:
        if p: h.update(p)
    return h.digest()
def put(x,n): return x.to_bytes(n,'big')
def get(b,n): return int.from_bytes(b[:n],'big')
def adrs_pack(a):
    h,idx,typ,w1,w2,w3=a
    return bytes([h])+put(idx,8)+bytes([typ])+put(w1,4)+put(w2,4)+put(w3,4)
def thash(seed,a,inp): return H(seed, ZERO[:48], adrs_pack(a), inp)[:16]
def parent(node,seed,a,sib,right):
    pair = (sib+node) if right else (node+sib)
    return thash(seed,a,pair)
def to_digits(inp):
    d=[0]*32; s=0
    for i in range(32):
        v = (inp[i//2]&15) if i&1 else (inp[i//2]>>4)
        d[i]=v; s+=v
    return d,s
def wots(seed,a,sig,d,n):
    ends=bytearray(sig[:16*n])
    h,idx,typ,w1,w2,w3=a
    for j in range(n):
        for link in range(d[j],15):
            aa=(h,idx,typ,w1,j,link)
            ends[16*j:16*j+16]=thash(seed,aa,bytes(ends[16*j:16*j+16]))
    return thash(seed,(h,idx,typ+1,w1,0,0),bytes(ends))
def path(node,seed,a,siblings,leaf,n):
    h,idx,typ,w1,w2,w3=a
    for j in range(n):
        aa=(h,idx,typ,w1,j+1,leaf>>(j+1))
        node=parent(node,seed,aa,siblings[16*j:16*j+16],(leaf>>j)&1)
    return node
def stateless(pk,msg,ctx,sig):
    if len(sig)!=5777: return False
    head=put(len(ctx)&255,2)
    R=sig[1:17]
    digest=H(R,pk[:32],head,ctx,pk[32:48],msg)
    digest=H(R,pk[:16],digest,ZERO[:4])
    tree=get(digest[17:22],5)%(1<<36)
    key=get(digest[22:24],2)%512
    p=17
    roots=b''
    for i in range(10):
        off=17 # digest offset 0-based; careful get(digest + 13*i//8,...)
        o=(13*i)//8
        val=get(digest[o:o+3],3)>>(11-(13*i)%8)
        leaf=i*8192+val%8192
        a=(0,tree,3,key,0,leaf)
        roots+=thash(pk[:16],a,sig[p:p+16])
        node=roots[-16:]
        node=path(node,pk[:16],a,sig[p+16:p+16+13*16],leaf,13)
        roots=roots[:-16]+node
        p+=224
    node=thash(pk[:16],(0,tree,4,key,0,0),roots)
    for layer in range(5):
        d,ds=to_digits(node)
        checksum=480-ds
        d=d+[checksum>>8,(checksum>>4)&15,checksum&15]
        node=wots(pk[:16],(layer,tree,0,key,0,0),sig[p:p+560],d,35)
        node=path(node,pk[:16],(layer,tree,2,0,0,0),sig[p+560:p+560+9*16],key,9)
        key=tree%512; tree>>=9
        p+=704
    return node==pk[16:32]
def stateful(pk,msg,ctx,sig, derive_height=False):
    if derive_height:
        if len(sig)<548 or len(sig)>4619: return False
        found=None
        for dep in range(1,256):
            wid=(dep+7)//8 if dep<64 else 8
            if len(sig)==531+wid+16*dep:
                found=dep; break
        if found is None: return False
        depth=found
        height=255-depth
        width=(depth+7)//8 if depth<64 else 8
    else:
        height=sig[0]
        depth=255-height
        width=(depth+7)//8 if depth<64 else 8
        if len(sig)!=531+width+16*depth: return False
    index=get(sig[17:17+width],width)
    if depth<64 and index>=(1<<depth): return False
    p=17+width
    adrs=adrs_pack((height,index,22,0,0,0))
    head=put(len(ctx)&255,2)
    R=sig[1:17]
    digest=H(R,pk[:16],pk[32:48],adrs[:9],head,ctx,pk[16:32],msg)
    digest=H(R,pk[:16],digest,adrs[:9])
    ground=H(pk[:16],ZERO[:48],adrs[:10],digest,ZERO[:8],sig[p:p+2])
    d,ds=to_digits(ground)
    if ds!=240: return False
    node=wots(pk[:16],(height,index,16,0,0,0),sig[p+2:p+2+512],d,32)
    idx=index
    for j in range(depth):
        aa=(height+j+1, idx>>1, 18,0,0,0)
        node=parent(node,pk[:16],aa,sig[p+514+16*j:p+514+16*j+16],idx&1)
        idx>>=1
    return node==pk[32:48]
def verify(pk,msg,ctx,sig,derive_height=False):
    if len(ctx)>255: return False
    if len(pk)!=48: return False
    if len(sig)==0: return False
    if sig[0]==255:
        return stateless(pk,msg,ctx,sig)
    return stateful(pk,msg,ctx,sig,derive_height=derive_height)

if __name__=='__main__':
    rows=list(csv.DictReader(open(P)))
    mode=sys.argv[1] if len(sys.argv)>1 else 'correct'
    derive = mode=='derive'
    bad=[]
    for i,r in enumerate(rows,1):
        pk=bytes.fromhex(r['pubkey']); msg=bytes.fromhex(r['message']); ctx=bytes.fromhex(r['ctx']); sig=bytes.fromhex(r['signature'])
        got=verify(pk,msg,ctx,sig,derive_height=derive)
        want=(r['result']=='TRUE')
        if got!=want: bad.append((i,r['comment'],got,want))
    print(mode,"rows",len(rows),"mismatches",len(bad),bad[:10])
    if mode=='derive':
        # Construct a re-tagged valid stateful row: take first valid stateful row (row 1, indicator 0xfe), change indicator to 0x00 keeping length 548
        r=rows[0]
        pk=bytes.fromhex(r['pubkey']); msg=bytes.fromhex(r['message']); ctx=bytes.fromhex(r['ctx']); sig=bytearray(bytes.fromhex(r['signature']))
        print("orig row1 indicator",hex(sig[0]),"len",len(sig),"correct",verify(pk,msg,ctx,bytes(sig)))
        for tag in (0x00,0x02,0xfd):
            s2=bytearray(sig); s2[0]=tag
            print(f"retagged indicator {tag:#04x} len {len(s2)}: correct={verify(pk,msg,ctx,bytes(s2))} derive_height={verify(pk,msg,ctx,bytes(s2),derive_height=True)}")
```
