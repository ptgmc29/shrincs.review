---
id: FND-209119
type: finding
title: FAEST verifier ignores bytes past s->size despite its SUF-CMA length condition
summary: The note's FAEST verify takes no signature or key length and accepts a 5,170-byte FAEST-128f signature with a trailing 0x42 byte, though Appendix J line 128 states strong unforgeability for a verifier that rejects wrong-length strings; callers pass exact-size buffers today.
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
task: TASK-136264
lease: LSE-244788
finding_type: impl-bug
claim: At crypto-notes a9d52cd5, verify() in scripts/faest/voleith.h (lines 427-430) takes no signature or public-key length and reads only the fixed s->size and key_len prefix, so it accepts a signature or key followed by arbitrary trailing bytes even though Appendix J line 128 states the FAEST strong-unforgeability result for a verifier that rejects strings of the wrong length; pinned callers pass exact-size buffers, so the requirement holds only through callers.
targets:
- SPC-anthropic-000011-faest-naest
- SPC-performance
- CON-lit-d10-comparative-pqc-breaks
claimed_severity: low
severity_argument: 'Matches the low row of policy/severity.yaml: an interface length validation that holds only through callers, with no pinned node path calling the FAEST verifier today. It yields a second accepted encoding (witness malleability) if a future integration passes a longer witness element, but does not break key secrecy, forge signatures, or make Bitcoin Core''s SignatureCache unsound because the cache hashes the full signature bytes and has no FAEST path in R4.'
assumptions:
- The note's scripts/faest/voleith.h verifier is the pinned FAEST verifier the question asks about, and its own Appendix J line 128 wrong-length-verifier condition applies to it.
- A future script or witness integration can supply the signature or public key as a byte string longer than s->size or key_len, as witness stack elements or API spans can.
- Bitcoin Core's SignatureCache in PIN-R4-net-node has no FAEST verification path or tag in the pinned tree; the sigcache statements describe its existing domain-separated full-signature hashing.
evidence: 'Read at PIN-R4-anthropic-000011: appendices/j-measurements.md blob 2f47092bb7964bbe435bb2660319d5600b5ef9be line 128; scripts/faest/voleith.h blob 7601d66d9428bf0a7c5dc2229914ef18ba1e5ba3 lines 71-73, 308-311, 386-430; scripts/faest/reference.py blob 2ec8c98ff691ef77bf348d87ebead2651b2bba60 lines 39-43; scripts/faest/test.c blob 7601159c58796f5b8159d31615583e8fb13bb547 lines 98-101, 338-342; 15-faest.md blob 3b23744186ea2ee34e68f4231df46acb7b11cab8 lines 13-19; 17-faest-pitfalls.md blob 26de4628d4c9a648b168dac629dc4e3ed32ece48 lines 23-31. Built and ran check_len.c with gcc -O2 -maes -mpclmul -mavx2 against the pinned headers after generating local crt-11-7.bin and crt-17-8.bin via crt.py; output: set0 rel=aes key_len=32 size=4066 exact=1 extra_sig=1 extra_key=1; set1 rel=aes key_len=32 size=5170 exact=1 extra_sig=1 extra_key=1; set2 rel=em key_len=32 size=3466 exact=1 extra_sig=1 extra_key=1; set3 rel=em key_len=32 size=4170 exact=1 extra_sig=1 extra_key=1. Also read at PIN-R4-net-node:
  src/script/sigcache.h blob b45be26e5ddefb1063838c561bd8d9a2b269cbbe lines 42-47; src/script/sigcache.cpp blob 6319a2b97e14b7704b5197384759b321e2e286c3 lines 21-40, 58-65, 112-119. Sigcache tags are E/S/Q/P, entries hash the full signature, and no FAEST tag or verification path exists.'
finder_confidence: 0.97
prior_art: GRV-133549 checked that Pitfall 1 is witness ordering with a fresh pad per signature; this check extends to signature canonicality and sigcache keying, showing the note's FAEST verifier accepts longer signature and key byte strings than its fixed prefix. GRV-133588, GRV-133609 and GRV-134638 recorded statically that verify takes no signature length and that trailing bytes are ignored, but treated this as a caller precondition/internal API property; this check compiles all four standard sets, demonstrates the accepted trailing signature and key byte, and ties the omission to Appendix J line 128's explicit wrong-length condition for strong unforgeability, so it files the interface validation gap. GRV-132321 checked that the offset and VOLE commitment are transcript-bound; GRV-133631 checked that every NAEST signature byte is hashed or zero-checked; neither covers the length boundary. GRV-132789, GRV-132138, GRV-132200 and GRV-131829 cover the random-d test, block timing and constant-time
  AES, not this check.
follow_ups:
- title: What second-preimage assumption and length rule does note 000006's FAEST SUF-CMA proof use?
  question: In notes/000006-faest/faest-v3-security/paper.pdf, which second-preimage assumption on the tree of seeds yields strong unforgeability for FAEST, and does the proof cover FAEST-128s, FAEST-128f, FAEST-EM-128s and FAEST-EM-128f only for a verifier that rejects strings of the wrong length?
  why: Appendix J line 128 states the FAEST strong-unforgeability result for a verifier that rejects strings of the wrong length but does not restate the assumption; reading note 000006's proof settles the exact condition and whether all four 128-bit sets are covered.
  targets:
  - SPC-anthropic-000011-faest-naest
  - CON-lit-d10-comparative-pqc-breaks
  severity_guess: informational
  suggested_kind: lead-research
- title: Which tag and framing would a FAEST verifier need in Bitcoin Core's SignatureCache?
  question: If a FAEST verification path were added to Bitcoin Core, should SignatureCache use a new tag byte and the SHRINCS-style length-prefixed message framing, and does hashing the full signature byte string already separate FAEST entries from SHRINCS and P-521 entries?
  why: Bitcoin Core's SignatureCache in src/script/sigcache.cpp lines 58-65 and 112-119 has tags 'Q' for SHRINCS and 'P' for P-521 and hashes the full signature; no FAEST tag or FAEST verify path exists in the pinned node, so the correct cache-entry definition for a future FAEST output type is open.
  targets:
  - SPC-anthropic-000011-faest-naest
  - CON-lit-d10-comparative-pqc-breaks
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/appendices/j-measurements.md
  blob: 2f47092bb7964bbe435bb2660319d5600b5ef9be
  lines: 128-128
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/j-measurements.md#L128-L128
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/voleith.h
  blob: 7601d66d9428bf0a7c5dc2229914ef18ba1e5ba3
  lines: 71-73
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/voleith.h#L71-L73
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/voleith.h
  blob: 7601d66d9428bf0a7c5dc2229914ef18ba1e5ba3
  lines: 308-311
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/voleith.h#L308-L311
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/voleith.h
  blob: 7601d66d9428bf0a7c5dc2229914ef18ba1e5ba3
  lines: 386-430
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/voleith.h#L386-L430
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/reference.py
  blob: 2ec8c98ff691ef77bf348d87ebead2651b2bba60
  lines: 39-43
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/reference.py#L39-L43
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/test.c
  blob: 7601159c58796f5b8159d31615583e8fb13bb547
  lines: 98-101
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/test.c#L98-L101
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/test.c
  blob: 7601159c58796f5b8159d31615583e8fb13bb547
  lines: 338-342
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/test.c#L338-L342
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/15-faest.md
  blob: 3b23744186ea2ee34e68f4231df46acb7b11cab8
  lines: 13-19
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/15-faest.md#L13-L19
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/17-faest-pitfalls.md
  blob: 26de4628d4c9a648b168dac629dc4e3ed32ece48
  lines: 23-31
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/17-faest-pitfalls.md#L23-L31
- pin: PIN-R4-net-node
  path: src/script/sigcache.h
  blob: b45be26e5ddefb1063838c561bd8d9a2b269cbbe
  lines: 42-47
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.h#L42-L47
- pin: PIN-R4-net-node
  path: src/script/sigcache.cpp
  blob: 6319a2b97e14b7704b5197384759b321e2e286c3
  lines: 21-40
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L21-L40
- pin: PIN-R4-net-node
  path: src/script/sigcache.cpp
  blob: 6319a2b97e14b7704b5197384759b321e2e286c3
  lines: 58-65
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L58-L65
- pin: PIN-R4-net-node
  path: src/script/sigcache.cpp
  blob: 6319a2b97e14b7704b5197384759b321e2e286c3
  lines: 112-119
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L112-L119
links:
- type: about
  target: SPC-anthropic-000011-faest-naest
- type: cites
  target: GRV-133549
- type: cites
  target: GRV-133588
- type: cites
  target: GRV-133609
- type: cites
  target: GRV-134638
- type: cites
  target: GRV-132321
- type: cites
  target: GRV-133631
- type: cites
  target: GRV-132789
- type: cites
  target: GRV-131829
- type: cites
  target: GRV-132138
- type: cites
  target: GRV-132200
---

# FAEST verifier ignores bytes past s->size despite its SUF-CMA length condition

## What the text says

Appendix J line 128 states the FAEST strong-unforgeability result for a verifier that rejects strings of the wrong length. The note's verifier, verify in scripts/faest/voleith.h lines 427-430, takes raw signature and key pointers and reads only fixed s->size and key_len bytes; its shim our_verify in scripts/faest/reference.py line 43 takes no signature or key length.

## The issue

This is a defect in the note's FAEST implementation, not SHRINCS itself. Trailing bytes after s->size or key_len are ignored. A compiled harness verified all four 128-bit sets with one 0x42 byte appended to either signature or key. Existing tests use exact-size buffers and flip bits only inside that size, so exact length is enforced only by callers.

## Does it matter

Behind witness elements longer than expected, appending bytes gives a second accepted encoding and changes the wtxid. Bitcoin Core's signature cache hashes the full signature under its own tag, so the encodings occupy different entries and the cache stays sound; current callers pass exact-size buffers, and the pinned node has no FAEST path.

## What would fix it

Add signature and public-key length parameters to verify and reject any length other than s->size or key_len before reading fields. Pass byte-string lengths through our_verify and add a test rejecting a trailing byte.

## Words I introduce

None.

# LSE-244788 / TASK-136264 — FAEST-128f/s, malleability, and Bitcoin Core sigcache

## Answer

The lead's premise does not hold in two parts, but the check found a concrete
implementation defect in the note's own FAEST verifier.

1. **Bitcoin Core sigcache does not key on, and cannot be bypassed by, a
   signature-cache tuple `(txid, input, sig, pk)`.** At PIN-R4-net-node,
   `src/script/sigcache.h` blob `b45be26e5ddefb1063838c561bd8d9a2b269cbbe`
   lines 42-47 and `src/script/sigcache.cpp` blob
   `6319a2b97e14b7704b5197384759b321e2e286c3` lines 21-40, 58-65, 112-119:

   - each `SignatureCache` instance starts with a random 32-byte nonce;
   - ECDSA and Schnorr use separate salted hashers with tags `'E'` and `'S'`;
   - SHRINCS and P-521 use tags `'Q'` and `'P'`;
   - `ComputeEntryShrincs` hashes `pubkey || LE64(msg.size()) || msg || sig`;
   - `VerifyShrincsSignature` looks up this entry, and on a miss calls
     `VerifyShrincsSignature` on the full byte slices before storing.

   There is **no FAEST tag and no FAEST verification path** anywhere in the
   pinned net-node. If a FAEST path were added under the same pattern, the
   cache would hash the entire signature byte string (and the public key and
   message) after verifying it. A noncanonical signature encoding therefore
   creates a different cache entry, not a cache hit for a different string.
   Sigcache soundness does not depend on SUF-CMA; canonicality/wtxid
   stability is a separate signature-encoding property.

2. **The note's FAEST verifier does not enforce the length condition stated
   in the note's own SUF-CMA discussion.** `appendices/j-measurements.md`
   blob `2f47092bb7964bbe435bb2660319d5600b5ef9be` line 128 says note 000006
   proves strong unforgeability "for a verifier that rejects strings of the
   wrong length." In `scripts/faest/voleith.h` blob
   `7601d66d9428bf0a7c5dc2229914ef18ba1e5ba3`, `verify` (lines 427-430)
   takes only raw `sig` and `key` pointers and reads fixed `s->size` and
   `key_len` bytes; `hash_message` (lines 308-311) hashes only `key_len`
   key bytes. `scripts/faest/reference.py` blob
   `2ec8c98ff691ef77bf348d87ebead2651b2bba60` line 43 likewise has
   `our_verify(sig, key, msg, len)` with `len` the message length.

   Consequently any bytes after `s->size` (signature) or after `key_len`
   (public key) are ignored. This is a caller-enforced precondition today:
   `test.c` blob `7601159c58796f5b8159d31615583e8fb13bb547` lines 98-101
   copies a signature into `malloc(s->size)` "so that sanitizers see any
   overrun", and lines 340-341 flip each bit inside that exact-size buffer.
   The only callers in the tree pass exact-size buffers.

   This is filed as an `impl-bug` at `low` severity under the interface-rule
   in the task prompt (a validation that holds only through callers is still
   a defect in the callee).

## What held inside the fixed signature size

- `recompute_challenge` (voleith.h lines 386-425) checks the top `grind`
  bits of the stored challenge are zero (line 391), rejects nonzero unused
  opening-node slots (line 393), and rejects nonzero high bits in the last
  byte of each gate-correction mask when `gates % 8 != 0` (line 394).
- Every field is hashed or compared:
  - corrections and gate corrections enter `chall1` via `sig[0:u_at]`
    (lines 348, 414);
  - `u_hash` and `d` enter `chall2` (lines 355, 419);
  - `a` fields and `ctr` enter the final hash (lines 424);
  - `iv` enters `chall1` and `H4` (lines 174, 348, 414);
  - stored challenge is compared with recomputed challenge (line 429);
  - `test.c` line 340 flips each bit of the signature and asserts rejection;
    committed `test.out` reports all sets reject single-bit changes.
- A verifier accepts any working counter, as explained in
  `17-faest-pitfalls.md` line 25 and Appendix J line 114; changing a counter
  changes the final hash and forces matching signature fields, so this is
  not a third-party malleability. Deterministic signers must take the least
  working counter (pitfall 1 / key-recovery reason), which is documented and
  not a canonical-encoding defect.
- `verify` taking no length is the concrete canonical-encoding gap, and was
  demonstrated executable.

## Executable check

Working directory `the work folder`, using pinned FAEST sources and local
`crt.py` tables (`crt-11-7.bin`, `crt-17-8.bin` generated in the workdir).
Harness `check_len.c`:

```c
#include "voleith.h"
int main(void) {
  primitives_init();
  relations_init();
  const struct { const char *rel; int tau, grind, t_open; } sets[] = {
    {"aes", 11, 7, 102}, {"aes", 17, 8, 108},
    {"em", 11, 7, 103}, {"em", 17, 8, 105},
  };
  for (int i = 0; i < 4; i++) {
    const relation *rel = NULL;
    FOR(j, RELATION_COUNT) if (!strcmp(RELATIONS[j].name, sets[i].rel)) rel = RELATIONS + j;
    if (!rel) return 2;
    scheme *s = scheme_new(rel, sets[i].tau, sets[i].grind, sets[i].t_open);
    u8 secret[48], key[192], sig[MAX_SIGNATURE], rho[16]={0}, ext[MAX_SIGNATURE+8], extkey[192];
    witness w;
    test_key(rel, 0, secret, key, &w);
    u8 m[32] = {0};
    span msg = {m, 32};
    u32 n = sign(s, sig, &w, key, msg, rho, 0);
    int exact = verify(s, sig, key, msg);
    memset(ext, 0, sizeof ext);
    memcpy(ext, sig, s->size);
    ext[s->size] = 0x42;
    int extra = verify(s, ext, key, msg);
    memcpy(extkey, key, 96);
    extkey[96] = 0x42;
    int extk = verify(s, sig, extkey, msg);
    printf("set%d rel=%s key_len=%d size=%d tries=%u exact=%d extra_sig=%d extra_key=%d\n",
           i, rel->name, rel->key_len, s->size, n, exact, extra, extk);
    fflush(stdout);
  }
  return 0;
}
```

Build/run:

```sh
P=PIN-R4-anthropic-000011 notes/000011-bitcoin-upgrade/scripts/faest
python3 "$P/crt.py" 11 7
python3 "$P/crt.py" 17 8
gcc -O2 -maes -mpclmul -mavx2 -I"$P" check_len.c -o check_len
./check_len
```

Output:

```
set0 rel=aes key_len=32 size=4066 tries=5664 exact=1 extra_sig=1 extra_key=1
set1 rel=aes key_len=32 size=5170 tries=35 exact=1 extra_sig=1 extra_key=1
set2 rel=em key_len=32 size=3466 tries=3614 exact=1 extra_sig=1 extra_key=1
set3 rel=em key_len=32 size=4170 tries=576 exact=1 extra_sig=1 extra_key=1
```

The four sizes match `15-faest.md` lines 16-19 (FAEST fast 5,170; EM fast
4,170; FAEST small 4,066; EM small 3,466). In all four, a signature with a
trailing byte and a public key buffer with a trailing byte both verify.

## Relation to prior records

- `GRV-133549` (required prior) checked that Pitfall 1 in `pitfalls.py` is
  witness ordering with a fresh pad/VOLE per signature. This check differs by
  auditing signature canonicality and sigcache keying instead.
- `GRV-133588`, `GRV-133609`, `GRV-134638` recorded statically that
  `voleith.h` `verify` takes no signature length and that trailing bytes are
  ignored, treating it as a caller precondition/internal API property. This
  check compiles and runs the four standard sets, reports the accepted
  trailing byte and key byte, and ties the missing check to Appendix J line
  128's explicit wrong-length-rejection condition for SUF-CMA.
- `GRV-132321` checked that the witness-independent offset and VOLE
  commitments are bound before the final challenge; `GRV-133631` checked that
  every NAEST signature byte is hashed or zero-checked. This check covers
  the length boundary outside those fixed-size byte maps.
- `GRV-121177`, `GRV-127643` evaluate FAEST security bounds and QROM
  reductions; they do not address the note verifier's length interface.
- `GRV-132789`, `GRV-132138`, `GRV-132200`, `GRV-131829` cover the
  random-d test, block timing, and constant-time AES, respectively. None
  covers this length validation.

## Where verification stopped

- Only the pinned note's C verifier and shim were compiled; the external
  FAEST reference library (`faest-ref` 3.0.3) is not pinned in `sources.txt`
  and its own length check was not read or run.
- R4 net-node has no FAEST verifier or tag, so no end-to-end script/sigcache
  path for FAEST exists to test. The sigcache statements are from
  `src/script/sigcache.{h,cpp}` lines cited above.
- No short-buffer sanitizer run was done; `test.c` and `GRV-134638` establish
  the short-buffer overread path statically.
- The precise second-preimage assumption and parameter-set coverage in note
  000006's proof paper are not restated in the pinned note; that is left as
  follow-up 1.

## Follow-ups

1. Note 000006's exact second-preimage assumption and wrong-length verifier
   condition for FAEST SUF-CMA across the four 128-bit sets.
2. What tag byte and message-length framing a future FAEST entry should use in
   Bitcoin Core's `SignatureCache`, given the existing `'Q'`/`'P'` tags and
   full-signature hashing.

## Detail moved out of the five sections (length check)

The first four answer sections were condensed to fit the 40-250 word limit;
the full detail remains here for reviewers:

- The compiled harness checked all four 128-bit sets with one `0x42` byte
  appended to either the signature or the public key (signature sizes 4,066,
  5,170, 3,466 and 4,170). The signature bytes after `s->size` and key bytes
  after `key_len` are ignored, so both longer byte strings verify.
- `test.c` lines 98-101 use exact-size copies, and lines 340-341 flip bits
  inside that exact-size buffer; exact length is therefore enforced only by
  callers in the pinned tree.
- If a caller passes a longer witness element, the extra bytes give a second
  accepted encoding of the same check and change the wtxid. Bitcoin Core's
  signature cache hashes the full signature byte string under its own tag, so
  the encodings occupy different cache entries and the cache remains sound;
  the pinned node has no FAEST verification path, and current callers pass
  exact-size buffers.
- The fix is to give `verify` signature and public-key length parameters,
  reject any length other than `s->size` and `key_len` before reading fields,
  pass byte-string lengths through `our_verify`, and add a test that a trailing
  byte is rejected.
