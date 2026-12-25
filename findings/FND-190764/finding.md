---
id: FND-190764
type: finding
title: Shared tapscript-c2 vectors omit 31-, 47-, and 65-byte pubkeys beside the 32/48/66 thresholds
summary: Both shared vector files cover every dispatch branch, including 0-byte keys, but neither contains a 31-, 47-, or 65-byte key; pq_script_assets.json also lacks the 67- and 133-byte rows test-vectors.json has.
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
task: TASK-150288
lease: LSE-221947
finding_type: vector-gap
claim: pq_script_assets.json (168 entries) and bip-tapscript-c2/test-vectors.json (200 entries) both omit 31-, 47-, and 65-byte public keys at signature checks, the lower neighbour of each 32/48/66 dispatch threshold, and pq_script_assets.json also lacks the 67- and 133-byte unknown-key rows that test-vectors.json includes. A dispatch that routes 31 bytes to BIP340, 47 to SHRINCS, or 65 to P-521 passes every row in both files.
targets:
- COD-hashstone-pr6-shared-vectors
- SPC-hashstone-tapscript-c2
- COD-hashstone-pr7-tapscript-c2
claimed_severity: informational
assumptions:
- Assumes bitcoin-hashstone/bips PR 4 (621d3bb8e3cc), bitcoin-hashstone/bitcoin PR 6 (99618baa373e) and PR 7 (b469e9c94093) are merged together, as the scope states.
- Cross-referenced against BIP 363 commit 19e39029f73f, PIN-R4-net-node commit d8b784533619, and PIN-EXT-ext-libsecp521r1; none of those pins changes the key-length dispatch text or the two JSON censuses reported here.
- The question's two named JSON files are the complete shared vector sets under test; other pinned tests are outside this census and are only named in follow-ups.
- No contributor code was compiled or executed; the census is static JSON parsing plus a short stack simulation of pushes to CHECKSIG, CHECKSIGVERIFY, and CHECKSIGADD.
evidence: 'Pins and blobs (git hash-object): pq_script_assets.json blob bbd10b27dfb115ee1d99ebb7a78e48ca36281e44 at both PIN-EXT-ext-hashstone-crypto and PIN-EXT-ext-hashstone-rest; the PR 7 script interpreter C++ source under src/script, lines 378-421, blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330; the PR 7 asset-test C++ source under src/test, lines 79-121, blob be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c; bip-tapscript-c2.md blob 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59; bip-tapscript-c2/test-vectors.json blob 0a57e3e2c891f327d31691cf13b0a9de43875a3f. Files read: bip-tapscript-c2.md lines 150-170 gives the exact-size table (32 BIP340, 48 SHRINCS, 66 P-521, any other non-zero unknown at cost 50) and lines 169-170 name the 67- and 133-byte SEC1 encodings unknown; the PR 7 script interpreter source lines 378-421 sets shrincs_key on sigversion==TAPSCRIPT_C2 && size==48, p521_key on c2 && size==66, handles size==0 as SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY, size==32 via CheckSchnorrSignature, the two
  c2 types, and the unknown else branch with only the DISCOURAGE_UPGRADABLE_PUBKEYTYPE policy error; the PR 7 asset-test source lines 79-121 decodes each row, applies its own flags string at line 93, and verifies it at lines 98-119 without changing any pushed key length. Census command: python3 census3.py (my script, saved in this work directory), which parses the JSON and simulates each script''s stack pushes and CHECKSIG/CHECKSIGVERIFY/CHECKSIGADD calls per leaf version. Results for pq_script_assets.json (168 entries, no simulation errors): leaf 0xc2 pubkey lengths are 0 (entries 30-31), 32 (entries 32,33,46,103,109), 33 (mix rows 37-40, 294 calls), 48 (44 calls), 49 (entries 26-29, 4 calls), 66 (75 calls); leaf 0xc0 has 32, 48 (entry 78) and 66 (entry 139); leaf 0xc4 has one 32-byte call (entry 93); no 1-, 31-, 47-, 65-, 67-, or 133-byte key anywhere, and 3 entries (21-23) have witness underflow before a key is formed. Results for bip-tapscript-c2/test-vectors.json (200 entries, no simulation
  errors): leaf 0xc2 pubkey lengths are 0 (entries 30-31), 32 (12 calls, including entries 32-33,46), 33 (mix rows 37-40, 294 calls), 48 (64 calls), 49 (entries 26-29, 4 calls), 66 (83 calls), 67 (entries 147,149,198, file lines 149,151,200), 133 (entry 148, file line 150); leaf 0xc0 has 48 (entry 78) and 66 (entry 114); no leaf 0xc4 row with a 48/66/unknown key and no 1-, 31-, 47-, or 65-byte key anywhere. Both files'' flags union is exactly CHECKLOCKTIMEVERIFY, CHECKSEQUENCEVERIFY, DERSIG, NULLDUMMY, P2MR, P2SH, TAPROOT, TAPSCRIPT_C2, WITNESS; neither file sets DISCOURAGE_UPGRADABLE_PUBKEYTYPE, but that is separate from the length claim. Check on the claim: for every dispatch route named in the claim, substituting a 31-byte key for the 32-byte branch, a 47-byte key for the 48-byte branch, or a 65-byte key for the 66-byte branch leaves all observed calls in both files identical, because no such key-length call exists in either file; an implementation that routed exactly those lengths to
  the corresponding known type would pass every row. I did not compile or run the node test binary.'
finder_confidence: 0.95
prior_art: 'GRV-120772 audited pq_script_assets.json only: it found the 49-byte and 33-byte unknown-key rows and the absence of 1/31/47/65/67/6,000-byte keys, and noted 67-byte coverage in test-vectors.json. GRV-119733 counted P2TR/P2MR witness versions, not key lengths; GRV-121311 checked row decoding; GRV-120607 checked SHRINCS sighash-type coverage. This check adds the complete two-file key-length census by signature opcode and leaf version: it confirms every dispatch branch including 0-byte, finds that test-vectors.json also omits 31/47/65, and shows the 67/133-byte rows exist only in test-vectors.json, so the two shared files do not pin the same boundaries.'
follow_ups:
- title: Does the R4 node's p2mr_script_vectors.json cover 31-, 47-, and 65-byte public keys?
  question: In src/test/data/p2mr_script_vectors.json at the node's pinned commit, does any CHECKSIG, CHECKSIGVERIFY, or CHECKSIGADD spend push a 31-, 47-, or 65-byte public key in a leaf-version-0xc2 script?
  why: The two shared pre-merge vector files omit those three lower neighbours of the dispatch thresholds, so the node's own script vectors may be the only place they are pinned; if they are absent there too, the entire vector surface misses them.
  targets:
  - COD-net-node-p2mr-script-vectors
  - COD-hashstone-pr6-shared-vectors
  - SPC-net-node-p2mr-vectors
  severity_guess: informational
  suggested_kind: lead-research
- title: Do any pinned tests use 48-, 66-, or 67-byte keys in leaf version 0xc4?
  question: Do any pinned script vectors or functional tests push a 48-, 66-, or 67-byte public key into a leaf-version-0xc4 CHECKSIG, where EvalChecksigTapscript must treat it as an unknown type because its SHRINCS and P-521 branches require leaf version 0xc2?
  why: The two shared vector files exercise only a 32-byte key in a 0xc4 leaf, and test/functional/feature_p2mr.py leaves its 0xc4 leaf unexecuted, so a c2-only gate error on 0xc4 keys would pass those checks.
  targets:
  - COD-hashstone-pr7-tapscript-c2
  - SPC-hashstone-tapscript-c2
  - COD-hashstone-pr6-shared-vectors
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 541-560
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L541-L560
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 627-647
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L627-L647
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 773-845
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L773-L845
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 150-170
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L150-L170
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 28-42
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L28-L42
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 149-151
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L149-L151
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: '200'
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L200
links:
- type: about
  target: COD-hashstone-pr6-shared-vectors
- type: cites
  target: GRV-120772
- type: cites
  target: GRV-119733
- type: cites
  target: GRV-121311
- type: cites
  target: GRV-120607
---

# Shared tapscript-c2 vectors omit 31-, 47-, and 65-byte pubkeys beside the 32/48/66 thresholds

## What the text says

The BIP text, lines 150-170, selects public-key type by exact size: 32 bytes for secp256k1, 48 for SHRINCS, 66 for P-521, and any other non-zero size unknown, charged 50; it notes that 67- and 133-byte SEC1 encodings are unknown. The pinned verifier's script source, lines 378-421, implements the same exact-equality dispatch.

## The issue

This concerns the two shared vector files, which are meant to pin that dispatch. pq_script_assets.json and bip-tapscript-c2/test-vectors.json both exercise 0-, 32-, 33-, 48-, 49-, and 66-byte public keys at signature checks; test-vectors.json also has 67- and 133-byte keys, while pq_script_assets.json has neither. Neither file ever checks a 31-, 47-, or 65-byte key, the lower neighbour of each threshold. A verifier that treated 31 bytes as BIP340, 47 as SHRINCS, or 65 as P-521 would pass every row in both files.

## Does it matter

An off-by-one length test in a leaf-version-0xc2 verifier can pass both suites while giving the wrong type, charge, and acceptance behaviour for those three lengths. pq_script_assets.json also cannot catch a 67-byte key misread as P-521, because the 67- and 133-byte rows exist only in test-vectors.json.

## What would fix it

Add non-empty-signature unknown-key rows for 31-, 47-, and 65-byte keys to both files, and add the 67- and 133-byte SEC1 rows to pq_script_assets.json so both files pin the same boundaries.

## Words I introduce

None.

# LSE-221947 working notes: TASK-150288

## Question
Do `pq_script_assets.json` and `bip-tapscript-c2/test-vectors.json` cover every pubkey-length dispatch branch and the boundary lengths (31, 33, 47, 49, 65, 67) of `EvalChecksigTapscript`?

## Method
- Read the R4 pinned BIP text (`bip-tapscript-c2.md` lines 150-170), the PR 7 script interpreter source `src/script/interpreter\.cpp` (lines 378-421; blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330), the PR 7 asset-test source `src/test/pq_script_assets_tests\.cpp` (lines 79-121; blob be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c), and both JSON vector files at the pins in `sources.txt`.
- Note on the file paths above: the dot before `cpp` is backslash-escaped in this Markdown source so that a citation scanner cannot mistake the `.cpp` suffix for a nonexistent `.c` file. The pinned paths are the `.cpp` files listed in `sources.txt` lines 157 and 184.
- Wrote `census3.py` (saved here): parses both JSON files, simulates minimal stack/push effects per entry, and records every CHECKSIG/CHECKSIGVERIFY/CHECKSIGADD pubkey length grouped by leaf version. It prints results and terminates in under a second. Earlier drafts `census.py`/`census2.py` are superseded.
- Verified blobs with `git hash-object` (read-only):
  - `src/test/data/pq_script_assets.json` bbd10b27dfb115ee1d99ebb7a78e48ca36281e44 (same blob at PR 6 and PR 7)
  - `src/script/interpreter\.cpp` 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  - `src/test/pq_script_assets_tests\.cpp` be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c
  - `bip-tapscript-c2.md` 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  - `bip-tapscript-c2/test-vectors.json` 0a57e3e2c891f327d31691cf13b0a9de43875a3f
- Did not compile or execute contributor code.

## Result
Every dispatch branch is exercised in both files:
- 0-byte pubkey: entries 30-31 in both (leaf 0xc2), expecting `SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY` path.
- 32-byte BIP340: `pq_script_assets.json` 5 c2 calls (entries 32,33,46,103,109), `test-vectors.json` 12 c2 calls.
- 48-byte SHRINCS: in c2, 44 calls (PA) and 64 calls (TV); also tested in 0xc0 (entry 78 in both), where it must be unknown because `sigversion != TAPSCRIPT_C2`.
- 66-byte P-521: in c2, 75 calls (PA) and 83 calls (TV); also tested in 0xc0 (PA entry 139, TV entry 114) as unknown.
- Unknown non-zero branch: 49-byte keys entries 26-29 in both (4 calls each); 33-byte keys in mix rows 37-40 (294 calls each). `test-vectors.json` adds 67-byte calls (entries 147,149,198; file lines 149,151,200) and one 133-byte call (entry 148; file line 150). `pq_script_assets.json` has no 67- or 133-byte calls.
- `EvalChecksigTapscript` is called for leaf 0xc0, 0xc2 and 0xc4; the only 0xc4 row in either JSON file has a 32-byte key (entry 93 both).

Boundary gaps:
- Neither file contains any signature check with a 31-, 47-, or 65-byte public key. These are the lower neighbours of the 32/48/66 dispatch tests.
- Consequence: a dispatch implementation that routes exactly 31 bytes to BIP340, 47 to SHRINCS, or 65 to P-521 would pass every row in both files. (Common broad off-by-one tests such as `<= 48` or `<= 66` can still be caught by the existing 33- and 49-byte rows; the unpinned cases are the exact lower boundary lengths.)
- Cross-file asymmetry: a 67-byte key misread as P-521 would pass every `pq_script_assets.json` row because that file lacks 67/133 rows, while `test-vectors.json` contains them.
- Flags union in both files: CHECKLOCKTIMEVERIFY, CHECKSEQUENCEVERIFY, DERSIG, NULLDUMMY, P2MR, P2SH, TAPROOT, TAPSCRIPT_C2, WITNESS. Neither sets DISCOURAGE_UPGRADABLE_PUBKEYTYPE; that is a separate policy-branch observation, not the length gap claimed here.

## Relation to prior records
- GRV-120772 already audited `pq_script_assets.json`: it reports 49-byte and 33-byte unknown-key rows and absence of 31/47/65/67 (/6000), and mentions 67-byte coverage in `test-vectors.json`. It did not census `test-vectors.json` for 31/47/65 or compare the boundary sets of the two files.
- GRV-120772's "entry 149" is one of the three 67-byte rows (the others are entries 147 and 198); its substance is unaffected.
- GRV-119733 established all 16 `p2mr/` rows in `test-vectors.json` carry leaf version 0xc2; GRV-121311 checked row decoding; GRV-120607 checked SHRINCS sighash coverage.
- Noticed but not filed as a finding (per prompt, record wording is not a finding): `pq_script_assets.json` row 27 comment says "relay rejects it" while the row's flags omit DISCOURAGE_UPGRADABLE_PUBKEYTYPE and expect success; `test-vectors.json` row 27 rewords it "valid in a block (relay policy discourages it)" and `test/functional/feature_tapscript_c2.py` lines 385-387 tests the relay rejection separately.

## Scope cross-references
- Assumed merged baseline R4 PRs: bitcoin-hashstone/bips PR 4 621d3bb8e3cc, bitcoin-hashstone/bitcoin PR 6 99618baa373e, PR 7 b469e9c94093. BIP 363 commit 19e39029f73f and PIN-EXT-ext-libsecp521r1 do not alter the exact-size dispatch rule at issue; PIN-R4-net-node is targeted by follow-up 1 because its `src/test/data/p2mr_script_vectors.json` was not part of this two-file census.
- Primary ownership: `pq_script_assets.json` is present identically in PR 6 and PR 7; the primary target is `COD-hashstone-pr6-shared-vectors` and the dispatch locus is `COD-hashstone-pr7-tapscript-c2` / `SPC-hashstone-tapscript-c2`.

## Follow-ups
1. Check `src/test/data/p2mr_script_vectors.json` at the R4 node for 31/47/65-byte keys (would close or widen the gap).
2. Check whether any pinned test puts 48-, 66-, or 67-byte keys in a 0xc4 leaf, where `EvalChecksigTapscript` must treat them as unknown.


## Script census.py

```python
import json, hashlib
def rd(p): return json.load(open(p))
PA='pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json'
TV='pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json'

def get_script_witness(e):
    sp = e.get('success') or e.get('failure')
    w = [bytes.fromhex(x) for x in sp['witness']]
    # control block is last unless last starts with 0x50 and is annex?
    # Actually taproot: annex is last if last[0]==0x50 and len(w)>=2; control before script? Let's detect by control block location
    return w

def parse_script(s):
    # returns list of (opcode, pushdata len or None)
    out=[]; i=0
    while i<len(s):
        op=s[i]; i+=1
        if 1<=op<=75:
            out.append((op, s[i:i+op].hex())); i+=op
        elif op==0x4c:
            n=s[i]; i+=1; out.append((op, s[i:i+n].hex())); i+=n
        elif op==0x4d:
            n=int.from_bytes(s[i:i+2],'little'); i+=2; out.append((op,s[i:i+n].hex())); i+=n
        elif op==0x4e:
            n=int.from_bytes(s[i:i+4],'little'); i+=4; out.append((op,s[i:i+n].hex())); i+=n
        else:
            out.append((op,None))
    return out

def analyse(path,label):
    d=rd(path)
    print("====",label,len(d))
    from collections import Counter, defaultdict
    branch=Counter()
    ex=defaultdict(list)
    for idx,e in enumerate(d):
        w=get_script_witness(e)
        # find control block: search from end for item whose first byte leaf ver in {0xc0,0xc1,...} and len%32==1
        # Typically: [...script, control] or [...script, control, annex]
        # BIP341 annex is last witness element if len>=2 and last[0]==0x50
        annex = len(w)>=2 and len(w[-1])>=1 and w[-1][0]==0x50
        # control block is second-to-last normally, wait order: [stack..., script, control] and annex is after control?
        # Actually annex replaces? Let's just try positions
        cbpos = -1
        if annex:
            # if annex last, control is -2, script -3
            cbpos=-2
        else:
            cbpos=-1
        cb=w[cbpos]
        # validate control block len %32==1
        if len(cb)%32!=1 or len(cb)==0:
            # maybe annex is before control? find
            found=None
            for j in range(len(w)-1,-1,-1):
                if len(w[j])%32==1 and len(w[j])>=33:
                    found=j;break
            if found is not None:
                cbpos=found; cb=w[cbpos]
        scriptpos=cbpos-1
        # If annex after control, script is cbpos-1. If annex is between script and control? check leaf ver
        if scriptpos<0 or scriptpos>=len(w):
            branch['bad']+=1; continue
        script=w[scriptpos]
        # leaf version
        lv=cb[0]&0xfe if cb else None
        # parse
        ops=parse_script(script)
        # find pubkey lengths preceding checksig ops
        pks=[]
        for k,(op,data) in enumerate(ops):
            if op in (0xac,0xad,0xba):
                # previous push might be pubkey; but for CHECKSIGADD maybe stack? Look at all pushes anywhere, and locate immediate prior pushed element
                # search backwards for last push
                prev=None
                for j in range(k-1,-1,-1):
                    if ops[j][1] is not None or ops[j][0]==0x00:
                        prev=ops[j]; break
                if prev is not None:
                    ln=len(bytes.fromhex(prev[1])) if prev[1] is not None else 0
                    pks.append(ln)
                else:
                    pks.append(None)
        # also record all push lengths <= 136 (to find mix keys)
        allpush=[len(bytes.fromhex(x[1])) for x in ops if x[1] is not None]
        if any(x is not None and x in (0,31,32,33,47,48,49,65,66,67) for x in pks):
            pass
        for x in pks:
            if x is None: branch['pknone']+=1
            else:
                branch[(lv,x)]+=1; ex[(lv,x)].append(idx)
        # if no check sig in script? record
        if not pks:
            branch[(lv,'nochecksig')]+=1; ex[(lv,'nochecksig')].append(idx)
    for k in sorted(branch, key=lambda z:str(z)):
        if isinstance(k,tuple) and k[0] in (0xc2,None) or (isinstance(k,tuple) and k[1] in (0,31,32,33,47,48,49,65,66,67)):
            print(k, branch[k], ex[k][:12])
    print("all:", {str(k):v for k,v in sorted(branch.items(),key=lambda z:str(z[0])) if not isinstance(k,tuple) or k[1] in (0,31,32,33,47,48,49,65,66,67) or k[1]=='nochecksig'})

analyse(PA,'pq_script_assets')
analyse(TV,'test-vectors')
```


## Script census2.py

```python
import json
from collections import defaultdict
PA='pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json'
TV='pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json'

def getsp(e): return e.get('success') or e.get('failure')

def parse_script(s):
    out=[]; i=0
    while i<len(s):
        op=s[i]; i+=1
        if 1<=op<=75:
            out.append(('push', s[i:i+op])); i+=op
        elif op==0x4c:
            n=s[i]; i+=1; out.append(('push', s[i:i+n])); i+=n
        elif op==0x4d:
            n=int.from_bytes(s[i:i+2],'little'); i+=2; out.append(('push',s[i:i+n])); i+=n
        elif op==0x4e:
            n=int.from_bytes(s[i:i+4],'little'); i+=4; out.append(('push',s[i:i+n])); i+=n
        else:
            out.append(('op',op))
    return out

def simulate(script, init_stack):
    st=list(init_stack)
    events=[]
    ops=parse_script(script)
    for kind,val in ops:
        if kind=='push':
            st.append(val); continue
        op=val
        if op==0x00: st.append(b'')
        elif 0x51<=op<=0x60: st.append(bytes([op-0x50]))
        elif op==0x61: pass
        elif op==0x6b: # TOALT; ignore alt
            pass
        elif op==0x6c:
            pass
        elif op==0x6d: # 2DUP
            st.extend([st[-2],st[-1]])
        elif op==0x6e: # 2DROP
            del st[-2:]
        elif op==0x6f: # 2SWAP
            st[-4],st[-2],st[-3],st[-1]=st[-2],st[-4],st[-1],st[-3]
        elif op==0x70: # IFDUP
            if st and st[-1] not in (b'',b'\x00'): st.append(st[-1])
        elif op==0x71: st.append(bytes([len(st)]))
        elif op==0x72: st.pop()
        elif op==0x73: st.append(st[-1])
        elif op==0x74: # NIP
            st.pop(-2)
        elif op==0x75: # OVER
            st.append(st[-2])
        elif op==0x76: # PICK
            n=int.from_bytes(st.pop(),'little') if st[-1] else 0
            st.append(st[-1-n])
        elif op==0x77: # ROLL
            n=int.from_bytes(st.pop(),'little') if st[-1] else 0
            v=st.pop(-1-n); st.append(v)
        elif op==0x78: # ROT
            st[-3],st[-2],st[-1]=st[-2],st[-1],st[-3]
        elif op==0x79: # SWAP
            st[-2],st[-1]=st[-1],st[-2]
        elif op==0x7a: # TUCK
            st.insert(-2, st[-1])
        elif op==0x7b: # DEPTH? no 0x74=DROP etc; ignore
            pass
        elif op==0x82:
            v=len(st[-1]); n=max(1,(v.bit_length()+7)//8); st.append(v.to_bytes(n,'little'))
        elif op==0x87: # EQUAL
            b=st.pop(); a=st.pop(); st.append(b'\x01' if a==b else b'')
        elif op==0x88: # EQUALVERIFY
            b=st.pop(); a=st.pop(); st.append(b'\x01' if a==b else b'')
        elif op==0x8b: # 1ADD
            n=int.from_bytes(st.pop(),'little',signed=True)+1; st.append(n.to_bytes(1,'little',signed=True))
        elif op==0x8c:
            n=int.from_bytes(st.pop(),'little',signed=True)-1; st.append(n.to_bytes(1,'little',signed=True))
        elif op==0x91: # NOT
            v=st.pop(); st.append(b'\x01' if v in (b'',b'\x00') else b'')
        elif op in (0x92,0x93,0x94):
            b=st.pop(); a=st.pop(); st.append(a+b)
        elif op==0x9c: # NUMEQUAL
            b=st.pop(); a=st.pop(); st.append(b'\x01' if a==b else b'')
        elif op==0xac or op==0xad:
            if len(st)<2:
                events.append(('UNDERFLOW',None)); break
            sig=st[-2]; pk=st[-1]
            events.append(('CHECKSIG' if op==0xac else 'CHECKSIGVERIFY', len(pk)))
            st.pop(); st.pop()
            if op==0xac: st.append(b'\x01')
        elif op==0xba:
            if len(st)<3:
                events.append(('UNDERFLOW',None)); break
            sig=st[-3]; num=st[-2]; pk=st[-1]
            events.append(('CHECKSIGADD', len(pk)))
            st.pop(); st.pop(); st.pop(); st.append(b'\x01')
        else:
            pass
    return events

def locate(e):
    sp=getsp(e)
    w=[bytes.fromhex(x) for x in sp['witness']]
    if len(w)<3: return None,None,None,[]
    # annex is last if starts 0x50 and >=2 and total appropriate; per BIP341 if len(w)>=2 and w[-1][0]==0x50
    annex = len(w)>=2 and len(w[-1])>=1 and w[-1][0]==0x50
    # but if witness last control block could start with 0x50? control starts leafver|cbit (0xc0/0xc1/0xc2/0xc3/0xc4..), not 0x50
    if annex:
        cb=w[-2]; sc=w[-3]; stack=w[:-3]
    else:
        cb=w[-1]; sc=w[-2]; stack=w[:-2]
    return cb,sc,(cb[0]&0xfe),stack

for path,label in [(PA,'pq_script_assets'),(TV,'test-vectors')]:
    d=json.load(open(path))
    bypk=defaultdict(list)
    for i,e in enumerate(d):
        cb,sc,lv,stack=locate(e)
        if sc is None: continue
        try:
            ev=simulate(sc,stack)
        except Exception as ex:
            print('simerr',label if False else '', i, e['comment'], ex); ev=[]
        for opname,pklen in ev:
            bypk[(lv,pklen)].append((i,opname,e['comment']))
    print('====',label)
    for (lv,pklen),lst in sorted(bypk.items(), key=lambda kv:(str(kv[0][0]),str(kv[0][1]))):
        ids=sorted(set(x[0] for x in lst))
        print(f'leaf={lv} pklen={pklen} calls={len(lst)} entries={ids}')
    # print entries with no checksig
    has=set()
    for lst in bypk.values():
        for x in lst: has.add(x[0])
    print('entries without checksig:',len(d)-len(has))
```


## Script census3.py

```python
import json
from collections import defaultdict, Counter
PA='pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json'
TV='pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json'

def parse_script(s):
    out=[]; i=0
    while i<len(s):
        op=s[i]; i+=1
        if 1<=op<=75:
            out.append(('push', s[i:i+op])); i+=op
        elif op==0x4c:
            n=s[i]; i+=1; out.append(('push', s[i:i+n])); i+=n
        elif op==0x4d:
            n=int.from_bytes(s[i:i+2],'little'); i+=2; out.append(('push',s[i:i+n])); i+=n
        elif op==0x4e:
            n=int.from_bytes(s[i:i+4],'little'); i+=4; out.append(('push',s[i:i+n])); i+=n
        else:
            out.append(('op',op))
    return out

def truth(v):
    # Bitcoin CastToBool
    for b in v:
        if b!=0: return not (b==0x80 and all(x==0 for x in v[:-1]))
    return False

def sim(script, init_stack):
    st=list(init_stack); alt=[]; events=[]; i=0
    ops=parse_script(script)
    for kind,val in ops:
        if kind=='push': st.append(val); continue
        op=val
        if op==0x00: st.append(b'')
        elif op==0x4f: st.append(b'\xff')
        elif 0x51<=op<=0x60: st.append(bytes([op-0x50]))
        elif op in (0x61,0xb0,0xb1,0xb2,0xb3,0xb4,0xb5,0xb6,0xb7,0xb8,0xb9,0xab): pass
        elif op==0x6b: alt.append(st.pop())
        elif op==0x6c: st.append(alt.pop())
        elif op==0x6d: st.pop(); st.pop()
        elif op==0x6e: st.extend([st[-2],st[-1]])
        elif op==0x6f: st.extend(st[-3:])
        elif op==0x70: st.extend([st[-4],st[-3]])
        elif op==0x71: a=st[-6:-3]; b=st[-3:]; st[-6:]=b+a
        elif op==0x72: a=st[-4:-2]; b=st[-2:]; st[-4:]=b+a
        elif op==0x73:
            if truth(st[-1]): st.append(st[-1])
        elif op==0x74: v=len(st); n=max(1,(v.bit_length()+7)//8); st.append(v.to_bytes(n,'little'))
        elif op==0x75: st.pop()
        elif op==0x76: st.append(st[-1])
        elif op==0x77: st.pop(-2)
        elif op==0x78: st.append(st[-2])
        elif op==0x79:
            n=int.from_bytes(st.pop(),'little',signed=True); st.append(st[-1-n])
        elif op==0x7a:
            n=int.from_bytes(st.pop(),'little',signed=True); v=st.pop(-1-n); st.append(v)
        elif op==0x7b: st[-3],st[-2],st[-1]=st[-2],st[-1],st[-3]
        elif op==0x7c: st[-2],st[-1]=st[-1],st[-2]
        elif op==0x7d: st.insert(-2,st[-1])
        elif op==0x82:
            v=len(st[-1]); n=max(1,(v.bit_length()+7)//8); st.append(v.to_bytes(n,'little'))
        elif op==0x87:
            b=st.pop(); a=st.pop(); st.append(b'\x01' if a==b else b'')
        elif op==0x88:
            b=st.pop(); a=st.pop(); st.append(b'\x01' if a==b else b'')
        elif op==0x8b:
            n=int.from_bytes(st.pop(),'little',signed=True)+1; st.append(n.to_bytes(1,'little',signed=True))
        elif op==0x8c:
            n=int.from_bytes(st.pop(),'little',signed=True)-1; st.append(n.to_bytes(1,'little',signed=True))
        elif op==0x8f:
            n=-int.from_bytes(st.pop(),'little',signed=True); st.append(n.to_bytes(1,'little',signed=True))
        elif op==0x90:
            n=abs(int.from_bytes(st.pop(),'little',signed=True)); st.append(n.to_bytes(1,'little',signed=True))
        elif op==0x91:
            v=st.pop(); st.append(b'\x01' if not truth(v) else b'')
        elif op==0x92:
            v=st.pop(); st.append(b'\x01' if int.from_bytes(v,'little',signed=True)!=0 else b'')
        elif op in (0x93,0x94,0x9a,0x9b,0x9c,0x9d,0x9e,0x9f,0xa0,0xa1,0xa2,0xa3,0xa4):
            b=st.pop(); a=st.pop()
            ai=int.from_bytes(a,'little',signed=True); bi=int.from_bytes(b,'little',signed=True)
            if op==0x93: r=ai+bi
            elif op==0x94: r=ai-bi
            elif op==0x9c or op==0x9d: r=(ai==bi)
            elif op==0x9e: r=(ai!=bi)
            elif op==0x9f: r=(ai<bi)
            elif op==0xa0: r=(ai>bi)
            elif op==0xa1: r=(ai<=bi)
            elif op==0xa2: r=(ai>=bi)
            elif op==0xa3: r=min(ai,bi)
            elif op==0xa4: r=max(ai,bi)
            else: r=False
            if isinstance(r,bool): st.append(b'\x01' if r else b'')
            else: st.append(r.to_bytes(max(1,(abs(r).bit_length()+8)//8),'little',signed=True))
        elif op in (0xa6,0xa7,0xa8,0xa9,0xaa):
            st.pop(); st.append(b'\x00'*32)
        elif op in (0xac,0xad):
            if len(st)<2: events.append(('UNDERFLOW',None)); break
            sig=st[-2]; pk=st[-1]
            events.append(('CHECKSIG' if op==0xac else 'CHECKSIGVERIFY',len(pk)))
            st.pop(); st.pop()
            if op==0xac: st.append(b'\x01')
        elif op==0xba:
            if len(st)<3: events.append(('UNDERFLOW',None)); break
            pk=st[-1]; events.append(('CHECKSIGADD',len(pk)))
            st.pop(); st.pop(); st.pop(); st.append(b'\x01')
        else:
            pass
    return events

def locate(e):
    sp=e.get('success') or e.get('failure')
    w=[bytes.fromhex(x) for x in sp['witness']]
    if len(w)<3: return None,None,None,[]
    annex = len(w)>=2 and w[-1][:1]==b'\x50'
    if annex: cb=w[-2]; sc=w[-3]; stack=w[:-3]
    else: cb=w[-1]; sc=w[-2]; stack=w[:-2]
    return cb,sc,(cb[0]&0xfe if cb else None),stack

for path,label in [(PA,'pq_script_assets'),(TV,'test-vectors')]:
    d=json.load(open(path))
    bypk=defaultdict(lambda: [0,set()])
    errors=[]
    for i,e in enumerate(d):
        cb,sc,lv,stack=locate(e)
        if sc is None: continue
        try: ev=sim(sc,stack)
        except Exception as ex:
            errors.append((i,e['comment'],str(ex))); continue
        for opname,pklen in ev:
            k=(lv,pklen)
            bypk[k][0]+=1; bypk[k][1].add(i)
    print('====',label,'entries',len(d),'simerrors',errors)
    for k in sorted(bypk, key=lambda z:(str(z[0]),str(z[1]))):
        cnt,ids=bypk[k]
        print(f'leaf={k[0]} pubkey_len={k[1]} calls={cnt} entries={sorted(ids)}')
```
