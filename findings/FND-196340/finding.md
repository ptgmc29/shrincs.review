---
id: FND-196340
type: finding
title: P-521 Schnorr BIP omits the non-post-quantum and NIST IR 8547 warning its companion carries
summary: bip-p521-schnorr.md gives P-521's 2^260 discrete-log security rationale but never mentions Shor's algorithm, post-quantum status or NIST IR 8547, while bip-tapscript-c2.md lines 39-41 and bip-0360.mediawiki line 41 state those limits.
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
task: TASK-952312
lease: LSE-229587
finding_type: docs
claim: bip-p521-schnorr.md at 621d3bb8 never warns that 66-byte P-521 Schnorr keys are not post-quantum, that Shor's algorithm solves the P-521 discrete logarithm in polynomial time, or that standalone P-521 falls outside the NIST IR 8547 hybrid exception, although bip-tapscript-c2.md lines 39-41 and bip-0360.mediawiki line 41 state those facts. An implementer reading only bip-p521-schnorr.md is not told the scheme's post-quantum status or its NIST IR 8547 standing.
targets:
- SPC-hashstone-p521-schnorr
- SPC-hashstone-bip360-p2mr
claimed_severity: informational
assumptions:
- Static reading of the pinned files only; no contributor code was built or executed.
- The Shor and NIST IR 8547 statements are taken as written in the pinned companion documents (bip-tapscript-c2.md line 41 and bip-0360.mediawiki line 41).
- The question asks whether bip-p521-schnorr.md carries an explicit warning, not whether P-521 is in fact non-post-quantum.
evidence: 'Read bip-p521-schnorr.md (PIN-EXT-ext-hashstone-bips, blob 1794608e4e9f3abf84b0781f9994516f9cf51e3d) in full, especially lines 11-40, 120-152 and 180-186; bip-tapscript-c2.md (blob 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59) lines 36-44; bip-0360.mediawiki (blob 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b) lines 20-60. Ran check_pq.py, which recomputes all three blobs with git hash-object-equivalent SHA-1 and searches for post-quantum, Shor, NIST IR 8547 and 8547: bip-p521-schnorr.md has 0 matches, bip-tapscript-c2.md has 1 match at line 41 (''It is not post-quantum: Shor''s algorithm breaks it in polynomial time.''), and bip-0360.mediawiki has 19 matches including line 41 (NIST IR 8547 ECC disallowed after 2035 with an exception for hybrid cryptography). Commands: git hash-object on the three pinned files; python3 check_pq.py.'
finder_confidence: 0.96
prior_art: GRV-122419 answered that a solo 66-byte P-521 key in a P2MR 0xc2 leaf fails NIST IR 8547 and short-exposure goals, relying on bip-0360.mediawiki lines 27-57 and bip-tapscript-c2.md lines 39-41; it did not examine bip-p521-schnorr.md, which is the follow-up this record answers. FND-189703 and FND-188316 are informational documentation findings on the same P-521 Schnorr draft (zero challenge and mask rationale), not on post-quantum standing; GRV-123129, GRV-124227, GRV-125948, GRV-126011, FND-195165 and FND-187378 cover other draft clauses. This check extends GRV-122419 to the standalone signature BIP and establishes that its warning is absent.
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-p521-schnorr.md
  blob: 1794608e4e9f3abf84b0781f9994516f9cf51e3d
  lines: 11-40
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-p521-schnorr.md#L11-L40
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-p521-schnorr.md
  blob: 1794608e4e9f3abf84b0781f9994516f9cf51e3d
  lines: 120-152
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-p521-schnorr.md#L120-L152
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 39-41
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L39-L41
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360.mediawiki
  blob: 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b
  lines: 39-41
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L39-L41
links:
- type: about
  target: SPC-hashstone-p521-schnorr
- type: cites
  target: GRV-122419
- type: cites
  target: FND-189703
- type: cites
  target: FND-188316
- type: cites
  target: GRV-123129
- type: cites
  target: GRV-124227
- type: cites
  target: GRV-125948
- type: cites
  target: GRV-126011
- type: cites
  target: FND-195165
- type: cites
  target: FND-187378
---

# P-521 Schnorr BIP omits the non-post-quantum and NIST IR 8547 warning its companion carries

## What the text says

The P-521 Schnorr BIP gives P-521's discrete-log cost as about 2^260 and says it protects against improvements to Pollard's rho and precomputation attacks that would weaken secp256k1 (bip-p521-schnorr.md, lines 27-40); it defines 66-byte keys (lines 19-23) and refers transaction use to bip-tapscript-c2.md (line 151). bip-tapscript-c2.md, lines 39-41, says P-521 is not post-quantum and Shor's algorithm breaks it in polynomial time. bip-0360.mediawiki, line 41, says NIST IR 8547 plans to disallow ECC after 2035 except in hybrid use with post-quantum algorithms.

## The issue

This is a documentation omission in one BIP, not a defect in the signature scheme. bip-p521-schnorr.md has no sentence on Shor's algorithm, post-quantum security or NIST IR 8547; its 2^260 security rationale appears without that warning, so a reader of this document alone is not told its 66-byte keys fail the post-quantum property stated in its companion.

## Does it matter

A reader, implementer or wallet author who consults only bip-p521-schnorr.md can mistake a 521-bit curve for post-quantum protection or treat a key using only P-521 as falling within the NIST IR 8547 hybrid exception. No signature or validation rule changes; the gap is in reader guidance.

## What would fix it

Add a short note in Motivation and Backward compatibility stating that the scheme is not post-quantum, that Shor's algorithm solves the P-521 discrete logarithm in polynomial time, and that use of P-521 alone is outside the NIST IR 8547 hybrid exception.

## Words I introduce

- standalone: a key or script that uses P-521 with no post-quantum scheme alongside it.

# Working notes — LSE-229587 / TASK-952312

## Question

Follow-up LEAD-auto-GRV-122419-1: "Does bip-p521-schnorr.md explicitly warn that 66-byte P-521 Schnorr keys are broken by Shor's algorithm and fail NIST IR 8547 standalone?"

## Answer

**No.** `bip-p521-schnorr.md` at `bitcoin-hashstone/bips` commit `621d3bb8e3ccf8643a1313177a997361cb538d52` (PIN-EXT-ext-hashstone-bips) contains no occurrence of "quantum", "Shor", "NIST IR 8547" or "8547". Its Motivation (L27-40) gives only the classical discrete-log cost (2^260) and classical cryptanalysis rationale (Pollard's rho, precomputation), and its Backward compatibility section (L149-152) only points to `bip-tapscript-c2.md` for transaction use. An implementer reading only this BIP is not told the scheme is not post-quantum or that standalone P-521 is outside the NIST IR 8547 hybrid exception.

The companion documents do state it:
- `bip-tapscript-c2.md` L39-41 (blob `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59`): "It is not post-quantum: Shor's algorithm breaks it in polynomial time."
- `bip-0360.mediawiki` L39-41 (blob `7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b`): Shor's algorithm solves the DLP exponentially faster; NIST IR 8547 plans to disallow ECC in the US federal government after 2035 with an exception for hybrid cryptography (ECC and post-quantum algorithms together).

This is therefore a `docs` finding at `informational` severity: missing warning in one pinned specification, no code/consensus defect.

## Files and blobs checked

All under `PIN-EXT-ext-hashstone-bips `:

| file | blob (git hash-object) | relevant lines |
|---|---|---|
| bip-p521-schnorr.md | 1794608e4e9f3abf84b0781f9994516f9cf51e3d | 11-40 (abstract/motivation), 120-152 (rationale/backward compatibility), 180-186 |
| bip-tapscript-c2.md | 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59 | 36-44 (motivation: P-521 not post-quantum, Shor; SHRINCS) |
| bip-0360.mediawiki | 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b | 20-60 (Shor, NIST IR 8547, long/short exposure) |

`bip-p521-schnorr.md` mentions "NIST" only as the curve standard name (line 13, 31, 46), "FIPS 186-5", "SP 800-186", "SEC 2", and "FIPS 202" for SHAKE256. None is a post-quantum warning. It never uses "quantum" or "Shor".

## Script

`check_pq.py` (in this folder) recomputes the SHA-1 git blob hashes and searches the pinned files with regex `post[- ]quantum|\bShor(?:'s)?\b|NIST IR 8547|\b8547\b` (case-insensitive). Output:

```
bip-p521-schnorr.md: blob=1794608e4e9f3abf84b0781f9994516f9cf51e3d match=True PQ/Shor/8547 matches=0
bip-tapscript-c2.md: blob=5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59 match=True PQ/Shor/8547 matches=1
  L41: 521-bit ones. It is not post-quantum: Shor's algorithm breaks it in polynomial time.
bip-0360.mediawiki: blob=7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b match=True PQ/Shor/8547 matches=19
  L29, L39, L41, L55, L125, L163, ... (Shor, NIST IR 8547, quantum, post-quantum)
```

No code was built or run; the script reads the pinned files only.

## Prior records checked

- **GRV-122419** (parent): concluded a solo 66-byte P-521 key in a P2MR 0xc2 leaf fails NIST IR 8547 and short-exposure goals; its evidence cites only `bip-0360.mediawiki` L27-57 and `bip-tapscript-c2.md` L39-41. It did **not** read or answer whether `bip-p521-schnorr.md` warns. That is exactly this follow-up.
- **FND-190732 / GRV-121271 / GRV-124824**: cover P-521 non-PQ status in `bip-tapscript-c2.md`, the 2-of-3 example and wallet-visible policy wording; none checks `bip-p521-schnorr.md`.
- **FND-189703** (informational docs) and **FND-188316** (informational math docs): documentation/rationale omission on the same `bip-p521-schnorr.md` target (zero challenge; mask width), not post-quantum standing.
- **GRV-123129, GRV-124227, GRV-125948, GRV-126011, FND-195165, FND-187378**: cover HD, SEC1 encodings, s >= n, message-length coverage, vector message lengths, and nonce-derivation wording on this draft; unrelated to PQ warnings.
- Also opened: FND-192622, FND-195510, GRV-122928, FND-195355, FND-195359, FND-195775, FND-195776, FND-196080. None answers this question.

A proximity search over `{graveyard,findings}` for `bip-p521-schnorr` within 500 characters of post-quantum/Shor/NIST IR 8547 returned only GRV-122419 (the follow-up itself) and the FND-190732 review (which only says no other finding made the claim). No earlier record reports this omission in `bip-p521-schnorr.md`.

## Boundary / limits

- Only pinned text at baseline R4 was read; no implementation code was needed. The warning's presence/absence is a direct text fact.
- The finding does not claim P-521 is currently broken in deployed Bitcoin, only that the BIP omits the statement (the companion BIPs themselves phrase the risk as CRQC/Shor and NIST IR 8547 planning).
- Severity is informational: no signature/validation rule, implementation, or consensus path changes.


## Script check_pq.py

```python
#!/usr/bin/env python3
"""Re-check the pinned text absence/presence of the non-PQ warning."""
import hashlib, re, pathlib
BIPS = pathlib.Path("pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52")
files = {
    "bip-p521-schnorr.md": "1794608e4e9f3abf84b0781f9994516f9cf51e3d",
    "bip-tapscript-c2.md": "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59",
    "bip-0360.mediawiki": "7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b",
}
pat = re.compile(r"post[- ]quantum|\bShor(?:'s)?\b|NIST IR 8547|\b8547\b", re.I)
for name, want in files.items():
    data = (BIPS / name).read_bytes()
    blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    lines = data.decode().splitlines()
    hits = [(i+1, l.strip()) for i, l in enumerate(lines) if pat.search(l)]
    print(f"{name}: blob={blob} match={blob==want} PQ/Shor/8547 matches={len(hits)}")
    for n, l in hits[:6]:
        print(f"  L{n}: {l[:180]}")
```
