---
id: FND-187634
type: finding
title: feature_p2mr.py never tests undefined hash_type bytes on P2MR 0xc0 or 0xc2 signatures
summary: TaprootSignatureMsg accepts all 256 hash_type bytes while the node allows seven. feature_p2mr.py calls it only with hash_type 0 and has no P2MR 0xc0 or 0xc2 case expecting a hash-type rejection; feature_tapscript_c2.py tests 0x00 and 0x04 only on Taproot c2 leaves.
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
task: TASK-148845
lease: LSE-218218
finding_type: vector-gap
claim: 'At PIN-EXT-ext-hashstone-rest, test/functional/feature_p2mr.py never tests undefined hash_type bytes on P2MR 0xc0 or 0xc2 signatures: its only TaprootSignatureHash call passes hash_type 0 (lines 155-158), all valid-signature P2MR attempts use it, and the file has no explicit hash_type byte or hash-type error case; its dumped pq_script_assets.json P2MR rows 86-121 likewise omit such cases. TaprootSignatureMsg accepts all 256 hash_type bytes (lines 821-824 and 858) while the node''s SignatureHashSchnorr rejects all but seven (node interpreter source, pins[3] lines 1632-1635), so this consensus rejection is not exercised for P2MR 0xc0 or 0xc2 in the functional or asset tests at PR 7; only a P2MR 0xc0 0x80 reference vector exists in BIP 360 p2mr_spending.json.'
targets:
- COD-hashstone-pr7-p2mr-witness
- SPC-hashstone-bip360-p2mr
claimed_severity: informational
assumptions:
- Read-only inspection of the pinned text and execution of the pinned Python test helper only; no node was built and no regtest run was made.
- P2MR 0xc0 is LEAF_VERSION_TAPSCRIPT and P2MR 0xc2 is LEAF_VERSION_TAPSCRIPT_C2, with key_version 0x03 for SHRINCS and 0x04 for P-521.
- The Python helper's acceptance of 256 byte values means it raised no assertion in TaprootSignatureMsg and returned a digest; the node's explicit allowlist is the comparison.
evidence: 'At PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0): test/functional/test_framework/script.py blob f70975bce45589a63422557f87c22b94226e0bda lines 818-859 (TaprootSignatureMsg; lines 821-824 derive out_type/in_type and place the raw hash_type byte in ss, line 858 is the length assertion); test/functional/feature_p2mr.py blob c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0 lines 154-158 always calls TaprootSignatureHash(tx, spent, 0, 0, ...), with callers at lines 183, 218, 301, 314, 333, 354-355 and 367, and no occurrence of hash_type, hashtype or SIGHASH in the file; the node interpreter source (pins[3], blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330) lines 1632-1635 allow only hash_type <= 0x03 or 0x81 <= hash_type <= 0x83; test/functional/feature_tapscript_c2.py blob 7663202485a39eaaca42a053ce382aa869c32def lines 346-347 test explicit 0x00 and 0x04 on Taproot c2 leaves; src/test/data/pq_script_assets.json blob bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  has 168 rows, of which rows 86-121 are P2MR and contain no hash-type error and no explicit P2MR hash_type row. At PIN-EXT-ext-hashstone-bips (bitcoin-hashstone/bips 621d3bb8e3ccf8643a1313177a997361cb538d52): bip-tapscript-c2/test-vectors.json blob 0a57e3e2c891f327d31691cf13b0a9de43875a3f has no p2mr/ invalid-hash-type row; bip-0360/ref-impl/common/tests/data/p2mr_spending.json blob 77330a1c33e163eb81d6321660c29fd069db3720 lines 1584-1595 has one invalidSpending case, p2mr_spend_undefined_hash_type, a P2MR 0xc0 leaf with a 65-byte signature ending in 0x80, and no P2MR 0xc2 case. Ran `python3 repro_hashstone_hashtype.py` in the work folder: TaprootSignatureMsg/TaprootSignatureHash accepted 256/256 hash_type bytes for P2MR 0xc0 key_version 0, P2MR 0xc2 SHRINCS key_version 0x03 and P2MR 0xc2 P-521 key_version 0x04, with message lengths 0x04=180, 0x80=131 and 0x84=131, while the node allowlist accepts 7/256; feature_p2mr.py has one TaprootSignatureHash call at line 157 with hash_type 0 and
  zero hash_type/SIGHASH keywords; the BIP 360 0x80 vector signature verifies against TaprootSignatureHash 0x80 and fails for 0x04, 0x84, 0x01 and 0x00.'
finder_confidence: 0.97
prior_art: FND-187427 (same PR 7 files) records a vector gap for annex cases on 0xc2 SHRINCS and P2MR 0xc2 spends; this check extends the same file and vector family to hash_type bytes on P2MR 0xc0 and 0xc2 signatures. FND-187369 records a P2MR control-bit vector gap in pq_script_assets.json; this record covers the missing P2MR hash-type failure rows in that file and in feature_p2mr.py. FND-021865 already reported on PIN-R1-net-node that TaprootSignatureMsg accepts undefined hash_type bytes and hashes zero bytes for out-of-range SIGHASH_SINGLE; that is a helper report on an earlier baseline and does not answer whether hashstone PR 7's feature_p2mr.py tests the rejection. The net-node feature_p2mr.py is 680 lines with explicit and undefined hash-type cases (lines 323-324), while the PR 7 file is 373 lines with one TaprootSignatureHash call passing literal 0 (line 157). GRV-120396 audited P2TR 0xc2 hash-type coverage in feature_tapscript_c2.py and pq_script_assets.json and noted hash type
  0x80 is untested for SHRINCS there; it does not record the P2MR 0xc0/0xc2 functional gap. No record names the PR 7 feature_p2mr.py hash-type gap.
follow_ups:
- title: Do P2MR 0xc2 leaves accept all six explicit valid hash types with matching messages?
  question: For a P2MR 0xc2 SHRINCS or P-521 leaf, does a signature carrying each of the six valid explicit hash types (0x01, 0x02, 0x03, 0x81, 0x82, 0x83) verify under the node's SignatureHashSchnorr with key_version 0x03 or 0x04, and does each message match the bytes built by test/functional/test_framework/script.py lines 818-859?
  why: test/functional/feature_p2mr.py lines 154-158 and 294-369 sign every 0xc2 spend with the implicit default hash type, so valid explicit hash types and their key_version interaction are untested on P2MR.
  targets:
  - COD-hashstone-pr7-p2mr-witness
  - SPC-hashstone-bip360-p2mr
  severity_guess: informational
  suggested_kind: lead-research
- title: Does an undefined hash_type on a P2MR spend fail alike in block validation and testmempoolaccept?
  question: When a P2MR 0xc0 or 0xc2 spend carries a signature with an undefined hash_type byte such as 0x04 or 0x80, does the node report the same hash-type error in block submission and in testmempoolaccept, and which check rejects it first?
  why: test/functional/feature_p2mr.py's relay checks at lines 256-292 and 319-347 cover standardness, activation and annex cases but no hash-type failure, so the mempool and block error surfaces for this consensus rule are untested on P2MR.
  targets:
  - COD-hashstone-pr7-p2mr-witness
  - COD-hashstone-pr7-policy-deployment
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/test_framework/script.py
  blob: f70975bce45589a63422557f87c22b94226e0bda
  lines: 818-859
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script.py#L818-L859
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 154-158
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L154-L158
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 294-369
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L294-L369
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1631-1635
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1631-L1635
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 329-347
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L329-L347
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 2794-6544
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L2794-L6544
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/common/tests/data/p2mr_spending.json
  blob: 77330a1c33e163eb81d6321660c29fd069db3720
  lines: 1584-1595
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_spending.json#L1584-L1595
links:
- type: about
  target: COD-hashstone-pr7-p2mr-witness
- type: cites
  target: FND-187427
- type: cites
  target: FND-187369
- type: cites
  target: FND-021865
- type: cites
  target: GRV-120396
---

# feature_p2mr.py never tests undefined hash_type bytes on P2MR 0xc0 or 0xc2 signatures

## What the text says

test/functional/test_framework/script.py, lines 818-859, builds the signature message from hash_type: lines 821-824 derive the output and input types and place the raw byte in the message, and line 858 checks only the message length. test/functional/feature_p2mr.py, lines 154-158, always passes 0. The node interpreter source, lines 1632-1635, allows only 0x00-0x03 and 0x81-0x83; test/functional/feature_tapscript_c2.py, lines 346-347, tests 0x00 and 0x04 on Taproot 0xc2 leaves.

## The issue

This is about the test suite, not the node signature hash rule. feature_p2mr.py never passes a non-default hash_type or appends an explicit or undefined byte to a P2MR 0xc0 or 0xc2 signature, so it has no attempt expecting a hash-type error on either leaf.

## Does it matter

P2MR 0xc0 runs Tapscript and P2MR 0xc2 runs the SHRINCS and P-521 rules; both use the shared hash-type check. A P2MR-path regression in that check or in explicit hash-type parsing would pass this file and its asset rows. The node rejects undefined bytes today, so this is missing coverage only.

## What would fix it

Add P2MR 0xc0 and 0xc2 attempts that append 0x00, 0x04, 0x80 and 0x84 to the signature and expect the respective hash-type error, as feature_tapscript_c2.py lines 346-347 do for Taproot 0xc2. Give the file sighash helper a hash_type argument and add matching P2MR rows to pq_script_assets.json.

## Words I introduce

None.

# TASK-148845 working notes — hash_type validation in TaprootSignatureMsg and feature_p2mr.py

**Lease:** LSE-218218  
**Baseline:** R4, integrated evaluation of bitcoin-hashstone/bitcoin PR 7 (`b469e9c9409301429f46a1fbeda005df702e7ca0`) with bitcoin-hashstone/bips PR 4 (`621d3bb8e3ccf8643a1313177a997361cb538d52`).

## Corrections after checker review

The five-section answer was shortened to 212 words under the checker's plain-word counter (200 whitespace-separated words), with the detailed counts and citations kept here. Prose references to the pinned interpreter source in `answer.json` and this report now use the exact `pins[3]` entry instead of repeating the C++ source path, whose extension the checker truncated to `.c`; the `pins[3].path` field retains the exact path from `sources.txt`. The outcome remains `finding` (`vector-gap`, informational).

## Short answer

1. **Does `TaprootSignatureMsg` at `test/functional/test_framework/script.py` lines 821-824 and 858 accept undefined `hash_type` bytes without validation?**
   Yes. At the PR 7 pin, `test/functional/test_framework/script.py` (blob `f70975bce45589a63422557f87c22b94226e0bda`) lines 821-824 derive `out_type = SIGHASH_ALL if hash_type == 0 else hash_type & 3`, `in_type = hash_type & SIGHASH_ANYONECANPAY`, and set `ss = bytes([0, hash_type])`; line 858 only checks the resulting length. Calling the pinned helper for P2MR 0xc0, 0xc2 SHRINCS and 0xc2 P-521 script-path messages returns a digest with no assertion for all 256 `hash_type` bytes. This part is the same helper-only issue already filed at R1 as FND-021865.

2. **Does `feature_p2mr.py` test invalid `hash_type` bytes in P2MR 0xc0 and 0xc2 signatures to verify consensus rejection?**
   No. At the PR 7 pin, `test/functional/feature_p2mr.py` (blob `c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0`) has one `TaprootSignatureHash` call, at line 157 inside `sighash()` lines 155-158, and it passes literal hash type `0`; the file contains no `hash_type`, `hashtype` or `SIGHASH` token. All valid-signature P2MR 0xc0 and 0xc2 attempts go through that helper. Its 36 dumped P2MR rows in `pq_script_assets.json` (rows 86-121; blob `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44`) likewise contain no explicit hash-type attempt and no hash-type error.

The node does reject undefined bytes (node interpreter source, `pins[3]` in answer.json, blob `49112ff94aa1f95e4c4afdda35a0b3d1d7162330`, lines 1632-1635: only `hash_type <= 0x03 || (0x81 <= hash_type <= 0x83)` is allowed), so this is a **vector-gap finding**, informational, not a consensus defect. It is not a duplicate of FND-021865 (helper-only, earlier baseline) because the PR 7 `feature_p2mr.py` is a different, much smaller file than the net-node version and has lost the explicit/undefined hash-type cases (net-node `feature_p2mr.py` lines 311-324, 416-425).

## Pinned evidence

| Pin | Path | Blob | Lines / rows |
| --- | --- | --- | --- |
| PIN-EXT-ext-hashstone-rest | `test/functional/test_framework/script.py` | `f70975bce45589a63422557f87c22b94226e0bda` | 818-859 |
| PIN-EXT-ext-hashstone-rest | `test/functional/feature_p2mr.py` | `c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0` | 154-158; 186-220; 294-369 |
| PIN-EXT-ext-hashstone-rest | node interpreter source (`pins[3]`) | `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` | 1631-1635; 1870-1877; 1891-1900; 1917-1924 |
| PIN-EXT-ext-hashstone-rest | `test/functional/feature_tapscript_c2.py` | `7663202485a39eaaca42a053ce382aa869c32def` | 329-347 |
| PIN-EXT-ext-hashstone-rest | `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` | P2MR rows 86-121 |
| PIN-EXT-ext-hashstone-bips | `bip-0360/ref-impl/common/tests/data/p2mr_spending.json` | `77330a1c33e163eb81d6321660c29fd069db3720` | 1584-1595 |
| PIN-EXT-ext-hashstone-bips | `bip-tapscript-c2/test-vectors.json` | `0a57e3e2c891f327d31691cf13b0a9de43875a3f` | 200 rows, no `p2mr/` hash-type error row |

`feature_p2mr.py` callers that pass through `sighash()` (always hash type 0): lines 183, 218, 301, 314, 333, 354-355 and 367. The file's error constants at lines 64-75 have no `Invalid Schnorr/SHRINCS/P-521 signature hash type` entry.

`feature_tapscript_c2.py` lines 346-347 do test explicit hash type `0x00` and `0x04` on Taproot leaf version `0xc2` (P2TR witness v1), and the corresponding `c2/single` rows are in `pq_script_assets.json` rows 4-5. Those are not P2MR rows.

BIP 360 `p2mr_spending.json` has one `invalidSpending` case for an undefined hash type: `p2mr_spend_undefined_hash_type` (lines 1584-1595), expected error `invalid hash type`, a P2MR 0xc0 leaf with a 65-byte BIP 340 signature whose last byte is `0x80`. Decoding its witness shows control byte `0xc1` (leaf version 0xc0), leaf script `20<32-byte pubkey>ac`, and a 65-byte signature; its signature verifies over the pinned Python `TaprootSignatureHash` with hash type `0x80`, and does not verify for `0x04`, `0x84`, `0x01` or `0x00`. No pinned P2MR 0xc2 invalid-hash-type vector exists.

## Reproducible check

Script: `repro_hashstone_hashtype.py` (read-only against `/data/pins`; run from `the work folder`):

```
$ python3 repro_hashstone_hashtype.py
P2MR 0xc0 tapscript (key_version 0): Python accepts 256/256 bytes, node allows 7/256; message lengths 0x04=180 0x80=131 0x84=131
P2MR 0xc2 SHRINCS (key_version 0x03): Python accepts 256/256 bytes, node allows 7/256; message lengths 0x04=180 0x80=131 0x84=131
P2MR 0xc2 P-521 (key_version 0x04): Python accepts 256/256 bytes, node allows 7/256; message lengths 0x04=180 0x80=131 0x84=131

feature_p2mr.py TaprootSignatureHash calls:
  L157: TaprootSignatureHash(tx, spent, 0, 0, scriptpath=True, leaf_script=script, leaf_ver=version,
hash_type/SIGHASH keyword occurrences in feature_p2mr.py: []

BIP 360 p2mr_spend_undefined_hash_type: leaf_version=0xc0, hash_type=0x80, sig_len=65
  hash_type 0x80: signature verifies = True
  hash_type 0x04: signature verifies = False
  hash_type 0x84: signature verifies = False
  hash_type 0x01: signature verifies = False
  hash_type 0x00: signature verifies = False
```

The script uses the pinned `test_framework` modules. It asserts the Python helper accepts all 256 bytes, the node allowlist accepts 7, `feature_p2mr.py` has exactly one `TaprootSignatureHash` call at line 157, and the BIP 360 0x80 vector verifies only over the `0x80` message.

## Prior records and why this is not already-reported

- **FND-021865** (R1, PIN-R1-net-node, `test_framework/script.py` L817-858) already reports that `TaprootSignatureMsg` accepts undefined `hash_type` bytes and hashes zeros for out-of-range `SIGHASH_SINGLE`. It is about the helper at an earlier pin; it does not answer whether the PR 7 `feature_p2mr.py` tests the rejection. The PR 7 file is 373 lines with one literal-0 hash-type call; the R1 net-node file is 680 lines and has explicit and undefined hash-type cases (lines 323-324). This finding is on the test suite, not a re-file of the helper issue.
- **FND-187427** (R4, same PR 7 files) reports a vector gap for annex cases on 0xc2 SHRINCS/P2MR 0xc2 spends. It is about annexes; this check extends the same file/vector family to undefined `hash_type` bytes on P2MR 0xc0 and 0xc2.
- **FND-187369** (R4) reports a P2MR control-bit vector gap in `pq_script_assets.json` (control byte 0xc2 absent). It does not cover hash-type rows; this finding adds the missing P2MR hash-type failure rows.
- **GRV-120396** (R4) audited P2TR 0xc2 SHRINCS hash-type coverage in `feature_tapscript_c2.py` and `pq_script_assets.json`, noting hash type 0x80 is untested for SHRINCS there. It does not record the P2MR 0xc0/0xc2 functional gap.

## Severity and follow-ups

Claimed severity is **informational**: the node's shared `SignatureHashSchnorr` rejects the undefined bytes at line 1634, and no consensus/runtime defect is claimed. The concrete effect is that a P2MR-only regression in hash-type parsing or rejection would not be caught by `feature_p2mr.py` or its dumped P2MR asset rows.

Two follow-ups were filed in `answer.json`:
1. Whether P2MR 0xc2 SHRINCS/P-521 leaves accept all six valid explicit hash types (0x01, 0x02, 0x03, 0x81, 0x82, 0x83) with matching messages; `feature_p2mr.py` signs every 0xc2 spend with the implicit default only.
2. Whether an undefined `hash_type` on a P2MR spend gives the same hash-type rejection in block validation and `testmempoolaccept`; `feature_p2mr.py`'s relay checks do not cover hash-type failures.


## Script repro_hashstone_hashtype.py

```python
#!/usr/bin/env python3
"""Read-only checks for the hashstone PR 7 P2MR hash_type question.

Uses pinned files under /data/pins; writes nothing. Run from the work folder:
    python3 repro_hashstone_hashtype.py
"""
import json
import re
import sys
from io import BytesIO

PIN = "pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0"
BIPS = "pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52"
sys.path.insert(0, PIN + "/test/functional")

from test_framework.key import verify_schnorr
from test_framework.messages import CTransaction, CTxIn, CTxOut, COutPoint
from test_framework.script import (
    TaprootSignatureMsg, TaprootSignatureHash, CScript,
    LEAF_VERSION_TAPSCRIPT, LEAF_VERSION_TAPSCRIPT_C2, OP_2, OP_CHECKSIG,
)

# 1. Show that TaprootSignatureMsg accepts every hash_type byte for P2MR
#    0xc0 and 0xc2 script-path messages, while node interpreter.cpp L1634
#    allows only 0x00..0x03 and 0x81..0x83.
tx = CTransaction()
tx.vin = [CTxIn(COutPoint(1, 0))]
tx.vout = [CTxOut(90_000, CScript([b"\x51"]))]
# A real 34-byte P2MR scriptPubKey: OP_2 <32-byte root>.
spent = [CTxOut(100_000, CScript([OP_2, b"\x00" * 32]))]
script = CScript([b"\x00" * 32, OP_CHECKSIG])

def python_accepts(ht, leaf_ver, key_version):
    try:
        msg = TaprootSignatureMsg(
            tx, spent, ht, 0, scriptpath=True, leaf_script=script,
            leaf_ver=leaf_ver, codeseparator_pos=0xffffffff,
            key_version=key_version,
        )
        digest = TaprootSignatureHash(
            tx, spent, ht, 0, scriptpath=True, leaf_script=script,
            leaf_ver=leaf_ver, codeseparator_pos=0xffffffff,
            key_version=key_version,
        )
        return len(msg), len(digest)
    except AssertionError:
        return None

def node_allows(ht):
    # src/script/interpreter.cpp L1634
    return ht <= 0x03 or 0x81 <= ht <= 0x83

for label, leaf_ver, key_ver in [
    ("P2MR 0xc0 tapscript (key_version 0)", LEAF_VERSION_TAPSCRIPT, 0),
    ("P2MR 0xc2 SHRINCS (key_version 0x03)", LEAF_VERSION_TAPSCRIPT_C2, 0x03),
    ("P2MR 0xc2 P-521 (key_version 0x04)", LEAF_VERSION_TAPSCRIPT_C2, 0x04),
]:
    ok = {ht: python_accepts(ht, leaf_ver, key_ver) for ht in range(256)}
    accepted = [ht for ht, r in ok.items() if r is not None]
    assert len(accepted) == 256, (label, len(accepted))
    assert sum(node_allows(ht) for ht in range(256)) == 7
    print(f"{label}: Python accepts {len(accepted)}/256 bytes, node allows 7/256; "
          f"message lengths 0x04={ok[0x04][0]} 0x80={ok[0x80][0]} 0x84={ok[0x84][0]}")

# 2. feature_p2mr.py has one TaprootSignatureHash call site, always hash_type 0.
src = open(PIN + "/test/functional/feature_p2mr.py").read()
calls = [(src[:m.start()].count("\n") + 1, m.group(0))
         for m in re.finditer(r"TaprootSignatureHash\([^\n]*", src)]
print("\nfeature_p2mr.py TaprootSignatureHash calls:")
for ln, call in calls:
    print(f"  L{ln}: {call}")
print("hash_type/SIGHASH keyword occurrences in feature_p2mr.py:",
      [(src[:m.start()].count("\n") + 1, m.group(0))
       for m in re.finditer(r"hash_type|hashtype|SIGHASH", src)])
assert len(calls) == 1 and calls[0][0] == 157

# 3. The sole pinned P2MR invalid-hash-type spending vector is a P2MR 0xc0
#    leaf with hash type 0x80; its signature verifies over TaprootSignatureHash
#    for 0x80 (and not over 0x04, 0x84, 0x01, or 0x00).
d = json.load(open(BIPS + "/bip-0360/ref-impl/common/tests/data/p2mr_spending.json"))
row = next(x for x in d["invalidSpending"] if x["id"] == "p2mr_spend_undefined_hash_type")
vec_tx = CTransaction()
vec_tx.deserialize(BytesIO(bytes.fromhex(row["given"]["rawTx"])))
vec_spent = [CTxOut(row["given"]["utxoSpent"]["amountSats"],
                    bytes.fromhex(row["given"]["utxoSpent"]["scriptPubKey"]))]
sig, leaf_script, control = vec_tx.wit.vtxinwit[0].scriptWitness.stack
key = leaf_script[1:33]
print("\nBIP 360 p2mr_spend_undefined_hash_type:",
      f"leaf_version=0x{control[0] & 0xfe:02x}, hash_type=0x{sig[-1]:02x}, "
      f"sig_len={len(sig)}")
for ht in (0x80, 0x04, 0x84, 0x01, 0x00):
    msg = TaprootSignatureHash(
        vec_tx, vec_spent, ht, 0, scriptpath=True, leaf_script=leaf_script,
        leaf_ver=0xc0, codeseparator_pos=0xffffffff, key_version=0,
    )
    print(f"  hash_type 0x{ht:02x}: signature verifies = {verify_schnorr(key, sig[:-1], msg)}")
```
