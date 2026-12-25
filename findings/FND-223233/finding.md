---
id: FND-223233
type: finding
title: Notes' Python SLH-DSA helpers accept 256-byte contexts and encode 0x0100
summary: The specification caps ctx at 255 bytes and verify.c rejects ctx.n > 255 before its masked put. The notes' Python slh_dsa_sign and slh_dsa_verify omit the checks their shrincs_sign and shrincs_verify siblings make, so a direct 256-byte call signs and verifies with header 0x0100.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-24'
updated: '2026-12-24'
license: MIT
baseline: R4
task: TASK-135347
lease: LSE-259734
finding_type: impl-bug
claim: In anthropics/crypto-notes at commit a9d52cd52f439085d5bcb306a8c318cd258878e9, notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py defines slh_dsa_sign (lines 362-369) and slh_dsa_verify (lines 372-378) without the len(ctx) > 255 rejection that their siblings shrincs_sign (lines 501-502) and shrincs_verify (lines 523-524) perform; because encode_message (lines 85-87) writes a two-byte big-endian length, a direct call with a 256-byte context succeeds, signs, and verifies under header 0x0100, contrary to the 255-byte context limit in bip-XXXX.md (lines 2837, 2890) and the one-byte encoding in the reference implementation (impl/shrincs.py lines 1627, 1669), which raises in to_bytes for 256 bytes.
targets:
- SPC-implementation-notes
- SPC-contexts
- SPC-anthropic-000011-vectors-lean
claimed_severity: low
severity_argument: 'Matches the low row of policy/severity.yaml: the two public SHRINCS entry points and every checked-in script reject or avoid contexts over 255 bytes, so no published vector, key, signature, or cryptographic property is affected; a direct caller of the module-level slh_dsa_sign or slh_dsa_verify can sign and verify with a 256-byte context and obtain a non-interoperable 0x0100 header, the same interface-precondition class accepted as low in FND-153713 for the reference implementation.'
assumptions:
- A caller invokes the module-level slh_dsa_sign or slh_dsa_verify directly with a context longer than 255 bytes, without going through shrincs_sign or shrincs_verify.
- The notes' script functions correspond to the specification's SLH-DSA Algorithms 22 and 24 (bip-XXXX.md lines 2825-2848 and 2882-2898), whose ctx inputs are a context of at most 255 bytes.
evidence: 'Read PIN-R4-anthropic-000011 at a9d52cd5: notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py (blob 979a5807f761dd9f2a8a77135ea5654f4228214f, lines 85-87, 362-378, 498-524), scripts/vectors/verify.c (blob 2cefe2bae36404c7325a05a7b1f0e674747076f7, lines 25-27, 79-132), scripts/vectors/verify.csv (blob 53656185491d8e6fd4d9635c6e4ede0024e3928c, 156 data rows), scripts/vectors/faults.py (blob d332e09599412496766a80e5f83ce94cea846105, lines 90-91), and verify_long.csv. Read PIN-R4-bip bip-XXXX.md (blob 1269d9fabe800d835f1cec0a09066c6c3a4cb763, lines 549-556, 2835-2860, 2886-2908, 3147-3150, 3265-3268, 3345); PIN-R4-bip-impl impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, lines 39-46, 1592-1669, 1834-1835, 1917-1918); and PIN-R4-bip-src SHRINCS.md (blob 63d6e69c432cb5bc8dff6589069e332be7ff48c8, lines 3148-3150). Blobs recomputed with git hash-object and match. Python csv with csv.field_size_limit: verify.csv has 156 rows; ctx 255 TRUE at lines 51 and 64, and ctx
  256 FALSE at lines 92, 93, 121, 130, 149 and 152; verify_long.csv has 10 rows, with 65536-byte ctx rows FALSE at lines 5, 6, 10 and 11. Clean-room python3 -I probe importing the pinned notes shrincs.py: encode_message(b''a''*256, b''m'')[:4].hex() is 01006161 vs 00ff6161 for 255 bytes; shrincs_sign(b''m'', b''a''*256, b''\0''*82, None, None) raised ValueError(''the context is longer than 255 bytes''); shrincs_verify(b''m'', b''\xff''*5777, b''a''*256, b''\0''*48) returned False; slh_dsa_sign(b''m'', b''a''*256, b''\0''*16, b''\1''*16, b''\2''*16, b''\3''*16, None) returned a 5776-byte signature; in a second probe with sk_seed b''\0''*16, pk_seed b''\2''*16 and sl_root = xmss_node(sk_seed, 0, 9, pk_seed, 4, 0) = a593c7b06d09111ca8ea5bbc79f156f1, the returned 5776-byte signature verified with slh_dsa_verify(b''m'', sig, b''a''*256, pk_seed, sl_root) as True and the same signature with a 255-byte context returned False.'
finder_confidence: 0.99
prior_art: GRV-134310 records that the specification and reference implementation refuse contexts over 255 bytes and never wrap the length byte (bip-XXXX.md lines 549-556), and GRV-126527 records that the notes' shrincs_sign and shrincs_verify reject over 255 while slh_dsa_sign and slh_dsa_verify omit that check and encode a 256-byte context as 0x0100; GRV-126527 left direct calls as an open follow-up rather than a finding, so this record answers that open point by executing the direct calls and recording the sibling-check omission as a low-severity defect. FND-186386 and GRV-133629 settle that verify.c line 128 returns 0 for ctx.n > 255 before lines 82 and 115 can apply ctx.n & 255, and GRV-119707 and FND-166184 settle the byte-level headers for accepted lengths. FND-153713 reports the same missing guard in the R4 reference implementation, where slh_dsa_sign and slh_dsa_verify use one-byte to_bytes and crash for 256 bytes; the notes' two-byte encoder instead accepts 256 and signs and verifies
  under 0x0100, so the implementation and observed behavior differ.
follow_ups:
- title: Do checked-in tests cover direct slh_dsa_sign and slh_dsa_verify at 255 and 256 bytes?
  question: In notes/000011-bitcoin-upgrade, do any checked-in test or vector-generation script call slh_dsa_sign or slh_dsa_verify (notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py, lines 362-378) directly with a 255-byte or 256-byte context and compare that result with shrincs_sign or shrincs_verify?
  why: The public wrappers reject 256 bytes before these lines, so direct boundary tests would be the only checked-in coverage showing whether an inner context-length guard regression is visible.
  targets:
  - SPC-implementation-notes
  - SPC-anthropic-000011-vectors-lean
  severity_guess: informational
  suggested_kind: lead-research
- title: Do the automatic mutations in faults.py cover both len(ctx) > 255 guards?
  question: Does the automatic mutation of notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py in notes/000011-bitcoin-upgrade/scripts/vectors/faults.py include changing or removing the len(ctx) > 255 checks at lines 501 and 523, and does verify.csv kill both mutants?
  why: The direct SLH-DSA helpers omit the 255-byte guard and rely on the two outer guards, so an uncovered outer guard would leave the only remaining context bound unpinned by the notes' own fault harness.
  targets:
  - SPC-anthropic-000011-vectors-lean
  - SPC-implementation-notes
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py
  blob: 979a5807f761dd9f2a8a77135ea5654f4228214f
  lines: 85-87
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py#L85-L87
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py
  blob: 979a5807f761dd9f2a8a77135ea5654f4228214f
  lines: 362-378
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py#L362-L378
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py
  blob: 979a5807f761dd9f2a8a77135ea5654f4228214f
  lines: 498-524
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py#L498-L524
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/vectors/verify.c
  blob: 2cefe2bae36404c7325a05a7b1f0e674747076f7
  lines: 25-27
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/verify.c#L25-L27
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/vectors/verify.c
  blob: 2cefe2bae36404c7325a05a7b1f0e674747076f7
  lines: 79-132
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/verify.c#L79-L132
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/vectors/verify.csv
  blob: 53656185491d8e6fd4d9635c6e4ede0024e3928c
  lines: 1-157
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/verify.csv#L1-L157
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/vectors/faults.py
  blob: d332e09599412496766a80e5f83ce94cea846105
  lines: 90-91
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/vectors/faults.py#L90-L91
- pin: PIN-R4-bip
  path: bip-XXXX.md
  blob: 1269d9fabe800d835f1cec0a09066c6c3a4cb763
  lines: 549-556
  permalink: https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L549-L556
- pin: PIN-R4-bip
  path: bip-XXXX.md
  blob: 1269d9fabe800d835f1cec0a09066c6c3a4cb763
  lines: 2835-2860
  permalink: https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2835-L2860
- pin: PIN-R4-bip
  path: bip-XXXX.md
  blob: 1269d9fabe800d835f1cec0a09066c6c3a4cb763
  lines: 2886-2908
  permalink: https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2886-L2908
- pin: PIN-R4-bip
  path: bip-XXXX.md
  blob: 1269d9fabe800d835f1cec0a09066c6c3a4cb763
  lines: 3147-3150
  permalink: https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3147-L3150
- pin: PIN-R4-bip
  path: bip-XXXX.md
  blob: 1269d9fabe800d835f1cec0a09066c6c3a4cb763
  lines: 3265-3268
  permalink: https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3265-L3268
- pin: PIN-R4-bip
  path: bip-XXXX.md
  blob: 1269d9fabe800d835f1cec0a09066c6c3a4cb763
  lines: '3345'
  permalink: https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3345
- pin: PIN-R4-bip-impl
  path: impl/shrincs.py
  blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
  lines: 39-46
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L39-L46
- pin: PIN-R4-bip-impl
  path: impl/shrincs.py
  blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
  lines: 1592-1669
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1592-L1669
- pin: PIN-R4-bip-impl
  path: impl/shrincs.py
  blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
  lines: 1834-1835
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1834-L1835
- pin: PIN-R4-bip-impl
  path: impl/shrincs.py
  blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
  lines: 1917-1918
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1917-L1918
- pin: PIN-R4-bip-src
  path: SHRINCS.md
  blob: 63d6e69c432cb5bc8dff6589069e332be7ff48c8
  lines: 3148-3150
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/SHRINCS.md#L3148-L3150
links:
- type: about
  target: SPC-implementation-notes
- type: cites
  target: GRV-134310
- type: cites
  target: FND-153713
- type: cites
  target: GRV-126527
- type: cites
  target: FND-186386
- type: cites
  target: GRV-133629
- type: cites
  target: GRV-119707
- type: cites
  target: FND-166184
---

# Notes' Python SLH-DSA helpers accept 256-byte contexts and encode 0x0100

## What the text says

The 0.2.0 specification caps ctx at 255 bytes and says arithmetic never wraps or truncates (bip-XXXX.md, lines 549-556, 2837, 2890). It encodes the context in slh_dsa_sign and slh_dsa_verify with a fixed zero byte, a one-byte length, the context, and the message (lines 2860, 2908). The notes' verify() rejects ctx.n > 255 at verify.c line 128 before either header write (lines 82, 115), and its shrincs_sign and shrincs_verify reject len(ctx) > 255 at shrincs.py lines 501 and 523.

## The issue

This is about the notes' Python implementation, not the scheme. In shrincs.py, slh_dsa_sign (lines 362-369) and slh_dsa_verify (lines 372-378) omit the len(ctx) > 255 check made by their siblings. Because encode_message (lines 85-87) writes a two-byte length, a direct call with a 256-byte context succeeds and encodes 0x0100; the signature verifies, whereas the reference implementation writes one length byte and fails.

## Does it matter

The wrappers guard the bound before calling these helpers, and no checked-in script or vector passes a 256-byte context directly. A caller treating the helpers as standalone algorithms can still sign and verify under a header conforming verifiers reject.

## What would fix it

Add the same len(ctx) > 255 rejection at entry to slh_dsa_sign and slh_dsa_verify, before encode_message.

## Words I introduce

None.

# LSE-259734 / TASK-135347 working notes

Lead: **Question: Does the contexts specification allow 256-byte contexts or forbid silent modulo-256 truncation?**

Baseline: R4. Pinned review corpus: `anthropics/crypto-notes` at `a9d52cd52f439085d5bcb306a8c318cd258878e9`, `notes/000011-bitcoin-upgrade`, cross-checked against R4 `SHRINCS/bips`, `SHRINCS/shrincs-bip`, `SHRINCS/libshrincs`, and the node implementation.

## Bottom line

- The R4 contexts specification is strictly at most 255 bytes. It also forbids wrap-around and implicit truncation in general: `bip-XXXX.md` L549-556 says arithmetic never wraps, saturates, or implicitly truncates, and an out-of-range result violates the specification. `slh_dsa_sign` and `slh_dsa_verify` both take `ctx: Bytes[:255]` (`bip-XXXX.md` L2853 and L2904), describe "a context of at most 255 bytes" (L2837 and L2890), and encode `to_bytes(0, 1) + to_bytes(len(ctx), 1) + ctx + message` (L2860 and L2908). `shrincs_sign` rejects length > 255 (`bip-XXXX.md` L3149, L3345; `SHRINCS.md` L3149-3150) and `shrincs_verify` rejects it (`bip-XXXX.md` L3267).
- `verify.c` does not perform silent modulo-256 truncation. `put` writes bytes little-endian by shifting down (`verify.c` L25-27); `stateless` and `stateful` call `put(head, ctx.n & 255, 2)` at L82 and L115, but `verify()` is their only caller and returns 0 for `ctx.n > 255` at L128 before dispatch at L131. Both helpers are `static`, so no other translation unit can call them directly. `faults.py` L90 removes the L128 guard as the "context length wraps" fault; `faults.out` lists it as caught only by `verify.csv`. `verify.csv` contains 255-byte positive rows at lines 51 and 64 and six 256-byte negative rows at lines 92, 93, 121, 130, 149 and 152; `verify_long.csv` has 65536-byte context rows at lines 5, 6, 10 and 11, all FALSE.
- The concrete defect found is in the notes' own Python implementation, not in the specification or `verify.c`: `scripts/shrincs/shrincs.py` `slh_dsa_sign` (L362-369) and `slh_dsa_verify` (L372-378) omit the `len(ctx) > 255` check made by their siblings `shrincs_sign` (L501-502) and `shrincs_verify` (L523-524). Because its `encode_message` (L85-87) writes a two-byte big-endian length, a direct 256-byte call succeeds, encodes `0x0100`, and verifies. This is a low-severity interface-precondition defect; all checked-in callers currently guard or use valid contexts. Outcome: **finding**.

## Pinned files, blobs, and checks

Blob hashes recomputed with `git hash-object` and matched against the pins/records:

| Pin | Path | Blob | Read/checked |
|---|---|---|---|
| PIN-R4-anthropic-000011 | `notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py` | `979a5807f761dd9f2a8a77135ea5654f4228214f` | L1-120, L360-379, L495-541; full structure |
| PIN-R4-anthropic-000011 | `notes/000011-bitcoin-upgrade/scripts/vectors/verify.c` | `2cefe2bae36404c7325a05a7b1f0e674747076f7` | full L1-161 |
| PIN-R4-anthropic-000011 | `notes/000011-bitcoin-upgrade/scripts/vectors/verify.csv` | `53656185491d8e6fd4d9635c6e4ede0024e3928c` | parsed 156 data rows |
| PIN-R4-anthropic-000011 | `notes/000011-bitcoin-upgrade/scripts/vectors/faults.py` | `d332e09599412496766a80e5f83ce94cea846105` | L1-120, L260-335 |
| PIN-R4-anthropic-000011 | `notes/000011-bitcoin-upgrade/scripts/vectors/verify_long.csv` | (checked at pin) | parsed 10 data rows |
| PIN-R4-bip | `bip-XXXX.md` | `1269d9fabe800d835f1cec0a09066c6c3a4cb763` | L545-556, L2825-2915, L3000-3012, L3140-3155, L3260-3272, L3340-3348 |
| PIN-R4-bip-impl | `impl/shrincs.py` | `414ed01cf03ab909cc4c3e1e248b890a33d9b04b` | L39-46, L1592-1669, L1830-1840, L1912-1922 |
| PIN-R4-bip-src | `SHRINCS.md` | `63d6e69c432cb5bc8dff6589069e332be7ff48c8` | L3148-3150, L3189-3190, L3219 |
| PIN-R4-anthropic-000011 | `lean/Spec/Shrincs/Scheme.lean` | `25d8444eeb59e58eb403a011d2c38daf11d68927` | L100-137 via GRV-119707/131696 |

Other pinned file looked at but not central to the finding: `PIN-R4-net-node/src/crypto/shrincs.cpp` (read-only; `WriteContext` L255-260 masks `ctx.size()` to one byte; `Verify` L338 rejects `ctx.size() > CONTEXT_SIZE_MAX` first; `slh_dsa_verify` is in an anonymous namespace and only called from `Verify`).

## Checks run

1. **CSV parse.** Python `csv` with `csv.field_size_limit(sys.maxsize)`:
   - `verify.csv`: 156 rows. 255-byte contexts: line 51 (stateful, TRUE), line 64 (stateless, TRUE). 256-byte contexts all FALSE at lines 92, 93, 121, 130, 149, 152, with comments "context of 256 bytes signed as its first 255 / as empty / with length 0 / with a two-byte length".
   - `verify_long.csv`: 10 rows; 65536-byte contexts FALSE at lines 5, 6, 10, 11.
2. **`verify.c` control flow.** `verify()` L127-132 rejects `ctx.n > 255` at L128; only then calls `stateless()` or `stateful()` at L131. The two masked `put` calls at L82 and L115 are unreachable for `ctx.n >= 256`. `fuzz.c` calls only the top-level verifier (as recorded in FND-186386).
3. **Reference implementation.** `impl/shrincs.py` `to_bytes` L39-46 asserts `0 <= x < 2**(8*n)` (and Python `int.to_bytes` raises even under `-O`); `slh_dsa_sign` L1627 and `slh_dsa_verify` L1669 call `to_bytes(len(ctx), 1)`, so 256 fails instead of wrapping. Public wrappers guard at L1834-1835 and L1917-1918.
4. **Notes Python probe** (inline `python3 -I`, no files written in the work directory; imported the pinned `shrincs.py`):
   - `encode_message(b'a'*256, b'm')[:4].hex()` -> `01006161`; for 255 bytes -> `00ff6161`.
   - `shrincs_sign(b'm', b'a'*256, b'\0'*82, None, None)` -> `ValueError: the context is longer than 255 bytes`.
   - `shrincs_verify(b'm', b'\xff'*5777, b'a'*256, b'\0'*48)` -> `False`.
   - `slh_dsa_sign(b'm', b'a'*256, b'\0'*16, b'\1'*16, b'\2'*16, b'\3'*16, None)` -> 5776-byte signature, elapsed 1.63 s.
   - Second probe with `sk_seed=b'\0'*16`, `pk_seed=b'\2'*16`, `sl_root = xmss_node(sk_seed, 0, 9, pk_seed, 4, 0) = a593c7b06d09111ca8ea5bbc79f156f1`: `slh_dsa_sign` gives a 5776-byte signature; `slh_dsa_verify(msg, sig, b'a'*256, pk_seed, sl_root)` -> `True`; same signature with `b'a'*255` -> `False`.
   - No C compiler / Lean toolchain was used; all pinned reasoning above is static except these Python probes.

## Why this is a finding rather than already-reported or null

- `verify.c`'s `ctx.n & 255` is guarded and already answered by GRV-117922, GRV-133448, FND-186386 and GRV-133629. The specification/Lean side is answered by GRV-134310, GRV-119707, GRV-131696 and FND-186392. The notes' public wrappers and two-byte header are covered by GRV-126527.
- What no record files as a defect is the missing check in the notes' module-level `slh_dsa_sign`/`slh_dsa_verify` helpers. GRV-126527 explicitly recorded the omission and 0x0100 behavior in its analysis and left it as an open follow-up ("Does any script ... call these inner functions directly with a context over 255 bytes ...?"). Its null result did not record the direct call as accepted behavior with an executed signature/verification, and it did not classify the sibling-check omission as a low-severity defect.
- FND-153713 is prior art, not a duplicate: it reports the same missing guard in `SHRINCS/shrincs-bip` `impl/shrincs.py`, where the helpers crash (`AssertionError`/`OverflowError`) because the encoder is one byte. The notes' implementation differs: its two-byte `encode_message` accepts 256 and produces a non-interoperable `0x0100` header that its own `slh_dsa_verify` accepts.
- Following the project rule that a sibling function making a validation another with the same documented requirement omits is a low-severity defect even when all callers enforce it today, the omission is filed as `impl-bug`, `low`.

## Prior records read and relationship

- **GRV-134310** (mandated; `SPC-contexts`): spec and reference refuse >255 and never wrap; no vector/test uses 255; default fuzz draws 280-971. Used for the spec baseline and cited in `prior`.
- **GRV-126527**: notes public wrappers reject >255; `encode_message` uses two bytes, so 256 gives `0x0100`, not alias; direct helpers lack check; left direct-call behavior as follow-up. This finding answers that open point and records the defect.
- **FND-186386** and **GRV-133629**: `verify.c` L128 guard makes the L82/L115 masks unreachable; 256-byte vectors/faults exist; 12 surviving mutants do not touch the mask.
- **FND-153713**: same missing guard in R4 reference `impl/shrincs.py`, crashes rather than rejecting. Different implementation/behavior.
- **GRV-119707**, **GRV-131696**, **FND-186392**: Lean `Msg` bounds `ctx` at 255; two-byte header equals C/Python for admitted contexts; no wire defect in Lean.
- **FND-166184** (mandated): empty ctx vs one zero byte distinguished by explicit length byte in reference.
- **GRV-117922**, **GRV-133448**, **GRV-131127**, **GRV-132935**, **GRV-134999**, **GRV-032100**, **GRV-123221**: related context/vector/handler checks; none reports the notes Python direct-helper acceptance.
- **FND-010170**: bdk release-mode `as u8` truncation in `slh_dsa_sign`; different implementation and silent truncation.
- Other records opened for duplicate/prior screening: FND-206876, FND-029681, FND-185560, FND-200414, FND-200858, FND-203902, FND-212016, GRV-128072, GRV-136489, GRV-119409, GRV-119587.

## Follow-ups chosen

1. Direct boundary test coverage of `slh_dsa_sign`/`slh_dsa_verify` at 255 and 256 bytes in the notes (distinct from GRV-126527's open question by asking for checked-in tests and comparison to the wrappers).
2. Whether `faults.py` automatic mutants cover both `len(ctx) > 255` guards in the notes Python verifier, since the direct helpers rely on those outer guards.

## Notes on other records' wording (not filed as findings)

- GRV-126527's body already states the notes' two-byte header and missing inner check; its follow-up framed the issue as a script-call question rather than a defect. Recorded here for context, not as a separate finding.
- FND-206876 / GRV-134310 notes the absence of 255-byte positive tests at R4 reference; the notes' own `verify.csv` does have 255-byte positive rows (lines 51 and 64), so that coverage statement is reference-repo-specific.
