---
id: FND-203655
type: finding
title: Appendix K leaves the form-name bytes in NAEST's message digest unspecified
summary: Appendix K line 42 says the signer's message digest covers the name of the form but gives neither the name bytes nor a zero terminator; voleith.h hashes the relation name plus NUL, and no NAEST or variant signature vector pins the choice.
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
task: TASK-135682
lease: LSE-238669
finding_type: ambiguity
claim: At PIN-R4-anthropic-000011, Appendix K line 42 says the signer's message digest covers the name of the form but does not give the name bytes or whether it includes a terminating zero byte. The C code in scripts/faest/voleith.h lines 307-311 hashes strlen(name)+1 bytes, including the NUL, of the relation names variant-aes and variant-em (relations.h lines 306-307), while test.c lines 376-380 only compare the two hashes inside one process and no stored known-answer signature covers NAEST or the variant.
targets:
- SPC-anthropic-000011-faest-naest
- CON-p2mr
- IMP-net-wallet
claimed_severity: medium
severity_argument: 'Medium under policy/severity.yaml severity-4: "a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity". An implementation that follows Appendix K''s prose and picks short form names or omits the terminating zero byte computes a different message digest and rejects signatures from the pinned C implementation; SOUNDNESS.md line 166 says interoperation is untested for NAEST and no pinned external vector resolves the encoding. No unforgeability, key-secrecy, consensus or P2MR validation property fails, so the level is not high or critical.'
assumptions:
- 'Interoperability is judged at byte level: an independent implementation works from Appendix K''s prose rather than copying the C relation table and hash_message code.'
- The relevant relations are the NAEST variant and base NAEST relations in the pinned C harness; FAEST's 12 reference vectors are unaffected because FAEST takes the zero-length name branch.
- The address-key vectors in variant.out cover H, which does not bind the form, and therefore do not settle the signer's message-digest encoding.
- Nothing from the pinned repository was compiled or executed; the check used a local Node reimplementation and read-only pinned files.
evidence: 'Read at PIN-R4-anthropic-000011 (a9d52cd5), blobs recomputed with git hash-object: notes/000011-bitcoin-upgrade/appendices/k-naest.md (blob 332259f0b063f0c693ada5eacaa6a8ca6e6ff220) L42-46; notes/000011-bitcoin-upgrade/SOUNDNESS.md (blob 60871da30204dc67b833796c51d3edaa14077cb8) L102, L137, L146, L166; notes/000011-bitcoin-upgrade/scripts/faest/voleith.h (blob 7601d66d9428bf0a7c5dc2229914ef18ba1e5ba3) L17 and L307-311; notes/000011-bitcoin-upgrade/scripts/faest/relations.h (blob 0d822a69e7c9020917d54cc9aea1d7c51fd8a6b2) L180-181 and L302-311; notes/000011-bitcoin-upgrade/scripts/faest/primitives.h (blob 5fb313f2e9142ff26a90a57210de43436227460f) L242-249; notes/000011-bitcoin-upgrade/scripts/faest/test.c (blob 7601159c58796f5b8159d31615583e8fb13bb547) L110-145, L346-380; notes/000011-bitcoin-upgrade/scripts/faest/test.out (blob ce66c12177ffb8a78f5eea57e2e664e9b89e581a) L2-24 and L74-85; notes/000011-bitcoin-upgrade/scripts/naest/variant.py (blob 31faf9c71f1718c5dfe162a97ba1d8e54e0aa947)
  L65-69; notes/000011-bitcoin-upgrade/scripts/naest/variant.out (blob 00642135522f0bfeee8b594e2bca2ba5ab00cbdd) L1-4. Wrote and ran check_naest_encoding.js under node v24.24.0 with no network, reimplementing AES-128, GF(2^128) multiplication, SHAKE-128, salt, restrict and f(J,r). It reproduces seed 00..1f and z 20..3f with tries=1287671 and X=2ebd8e77e7e3c9252ae24825b9853e7e, and both 96-byte address keys in variant.out L3-4 byte for byte. For a 96-byte zero key and the 32-byte zero message used by test.c L96-97, with H2 domain 8 absorbed last, it gives mu(variant-aes+NUL)=ba444460cefd534de8fecc9edca5babcdcbae69ee9ad21e799a21174187bb669 vs mu(variant-aes only)=555d337b32887598410c56167455ff33b76e2b44adc00a0ce90cccc5469ef03b, and mu(variant-em+NUL)=af628624673dbe3ed6cbb79d1bb8a8ae9d0a72020210eaa07e5a82e3290637fe vs mu(variant-em only)=d994553a91afd82d0eed7d7f3d46ed036576ea04d46e384cd34876a539e14ece. test.c L376-380 asserts only that the two in-process hashes differ and that every key byte
  changes the hash; test.out L2 has 12 FAEST reference known answers, while L7-10 and L17-24 record self-generated variant and NAEST sign/verify digests.'
finder_confidence: 0.9
prior_art: GRV-118125 recorded the same pinned NAEST/SOUNDNESS question as untestable because the a9d52cd5 worktree held only LICENSE-CC0; those files are now present and were read and recomputed here. GRV-123471 established that test.c's 12 known answers cover only FAEST/FAEST-EM and that no vector fixes NAEST's witness layout; GRV-131388 covers NAEST witness sizing against 520/6,000-byte limits, and GRV-120902/GRV-121121 cover NAEST security bounds and z-linkage. None examines the relation-name bytes and NUL terminator in the signer's message digest. This check differs from GRV-118125 by reading the files it lacked, and from GRV-123471 by locating the non-FAEST name binding in voleith.h and recomputing the two message-digest transcripts; searches for variant-aes, strlen(name), name of the form, terminating zero and NUL across findings/ and graveyard/ found no prior record on this issue.
follow_ups:
- title: Does base NAEST prose require binding the relation name in the signer's message digest?
  question: At anthropics/crypto-notes a9d52cd5, notes/000011-bitcoin-upgrade/16-naest.md lines 9-21 describes the base NAEST construction without naming the signer's message digest, while notes/000011-bitcoin-upgrade/scripts/faest/voleith.h lines 307-311 hashes the relation name plus a terminating zero byte for every non-FAEST relation; does any pinned prose require that relation-name binding for naest2-aes, naest2-em, naest3-aes and naest3-em, and would omitting it pass the tests in notes/000011-bitcoin-upgrade/scripts/faest/test.c lines 154-165?
  why: The variant note says the form name is covered, but the original two-call and three-call NAEST chapters never state that the relation name enters the message digest; if no prose requirement exists, independent implementations of base NAEST can differ on the same bytes and the ambiguity is not limited to the variant.
  targets:
  - SPC-anthropic-000011-faest-naest
  - CON-anthropic-000011-bitcoin-upgrade
  severity_guess: medium
  suggested_kind: lead-research
- title: What P2MR key type and descriptor form should carry a 96-byte NAEST address key?
  question: The P2MR PQC leaf defines key types 0x01, 0x03 and 0x07 in doc/p2mr-pqc.md lines 79-92 and recognizes only SHRINCS and P-521 keys in src/p2mr/mod.rs lines 27-36, while notes/000011-bitcoin-upgrade/16-naest.md line 67 gives a 96-byte NAEST address key; what key type byte, exact key size and descriptor name should carry it, and does the existing mr() key grammar in src/p2mr/mod.rs accept a 96-byte key without a new parser rule?
  why: NAEST address keys are larger than all three existing P2MR PQC key types, so a node or wallet needs a type byte and descriptor rule before it can commit to or spend a NAEST output; no pinned file defines one.
  targets:
  - CON-p2mr
  - IMP-net-wallet
  - SPC-anthropic-000011-faest-naest
  severity_guess: low
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/16-naest.md
  blob: 136ce07c53d5450e7c73689673d1dd853763f3e6
  lines: 9-67
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/16-naest.md#L9-L67
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/appendices/k-naest.md
  blob: 332259f0b063f0c693ada5eacaa6a8ca6e6ff220
  lines: 42-46
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/k-naest.md#L42-L46
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/SOUNDNESS.md
  blob: 60871da30204dc67b833796c51d3edaa14077cb8
  lines: 102-166
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/SOUNDNESS.md#L102-L166
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/voleith.h
  blob: 7601d66d9428bf0a7c5dc2229914ef18ba1e5ba3
  lines: 307-311
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/voleith.h#L307-L311
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/relations.h
  blob: 0d822a69e7c9020917d54cc9aea1d7c51fd8a6b2
  lines: 302-311
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/relations.h#L302-L311
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/primitives.h
  blob: 5fb313f2e9142ff26a90a57210de43436227460f
  lines: 242-249
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/primitives.h#L242-L249
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/test.c
  blob: 7601159c58796f5b8159d31615583e8fb13bb547
  lines: 110-145
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/test.c#L110-L145
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/test.c
  blob: 7601159c58796f5b8159d31615583e8fb13bb547
  lines: 346-380
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/test.c#L346-L380
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/faest/test.out
  blob: ce66c12177ffb8a78f5eea57e2e664e9b89e581a
  lines: 2-85
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/test.out#L2-L85
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/naest/variant.py
  blob: 31faf9c71f1718c5dfe162a97ba1d8e54e0aa947
  lines: 65-69
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/naest/variant.py#L65-L69
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/naest/variant.out
  blob: 00642135522f0bfeee8b594e2bca2ba5ab00cbdd
  lines: 1-4
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/naest/variant.out#L1-L4
links:
- type: about
  target: SPC-anthropic-000011-faest-naest
- type: cites
  target: GRV-118125
- type: cites
  target: GRV-123471
- type: cites
  target: GRV-131388
- type: cites
  target: GRV-120902
- type: cites
  target: GRV-121121
---

# Appendix K leaves the form-name bytes in NAEST's message digest unspecified

## What the text says

Appendix K says the signer's message digest also covers the name of the form, and that the zero byte of H keeps it apart from FAEST's H0. It gives neither the form names nor whether the name ends in a zero byte. SOUNDNESS.md says interoperation is not tested for NAEST because no reference implementation is present.

## The issue

The description does not determine the bytes hashed into the message digest. The C harness hashes the full relation name, including its terminating zero byte, before the address key and message; the names are variant-aes and variant-em. A reader of Appendix K could hash AES, or variant-aes without the zero byte, and get a different digest. The only form check compares two names within one program, and no stored signature vector covers NAEST or the variant.

## Does it matter

Independent implementations that follow the prose can each accept their own signatures while rejecting every signature from the other. Because verification recomputes the message digest, the same signature can be valid under one implementation and invalid under the other, with no external vector to resolve the intended encoding. Node and wallet code that adopts NAEST must agree on these bytes before spends interoperate.

## What would fix it

State the exact bytes and order hashed for the message digest, including whether a zero terminator is included, and give a fixed known-answer signature for each form with key, message and randomness so implementations can compare bytes. Extend the statement to the base NAEST relations.

## Words I introduce

Terminating zero byte: the NUL byte appended to the C string relation name in the signer's message-digest hash.

# LSE-238669 — TASK-135682

Question: "Does SOUNDNESS.md zero-interop status for 16-naest.md leave NAEST encoding ambiguous?"

Answer recorded in `answer.json`: a `finding` of type `ambiguity`, claimed severity `medium`.
The concrete defect is the encoding of the form name inside the signer's message digest
(`mu`) for the NAEST variant: `appendices/k-naest.md:42` says the digest covers the name
of the form but gives neither the name string nor whether a terminating zero byte is
included, while the pinned C code hashes the relation name plus its terminating zero byte
(`scripts/faest/voleith.h:307-311`, `scripts/faest/relations.h:306-307`). Because
`SOUNDNESS.md:166` says interoperation is not tested for NAEST, no external vector fixes
the choice; an implementation following the prose can choose different bytes and reject
signatures from an implementation following the code.

## Pinned files and hashes (PIN-R4-anthropic-000011, a9d52cd5)

All hashes were recomputed with `git hash-object` against the pinned worktree:
- `notes/000011-bitcoin-upgrade/16-naest.md` — `136ce07c53d5450e7c73689673d1dd853763f3e6` (L9-21, L32-33, L67)
- `notes/000011-bitcoin-upgrade/SOUNDNESS.md` — `60871da30204dc67b833796c51d3edaa14077cb8` (L102, L137, L146, L166)
- `notes/000011-bitcoin-upgrade/appendices/k-naest.md` — `332259f0b063f0c693ada5eacaa6a8ca6e6ff220` (L42-46)
- `notes/000011-bitcoin-upgrade/17-faest-pitfalls.md` — `26de4628d4c9a648b168dac629dc4e3ed32ece48` (L47)
- `notes/000011-bitcoin-upgrade/scripts/faest/voleith.h` — `7601d66d9428bf0a7c5dc2229914ef18ba1e5ba3` (L17, L307-311)
- `notes/000011-bitcoin-upgrade/scripts/faest/relations.h` — `0d822a69e7c9020917d54cc9aea1d7c51fd8a6b2` (L180-181, L203-216, L302-311)
- `notes/000011-bitcoin-upgrade/scripts/faest/primitives.h` — `5fb313f2e9142ff26a90a57210de43436227460f` (L242-249)
- `notes/000011-bitcoin-upgrade/scripts/faest/test.c` — `7601159c58796f5b8159d31615583e8fb13bb547` (L110-145, L346-380)
- `notes/000011-bitcoin-upgrade/scripts/faest/test.out` — `ce66c12177ffb8a78f5eea57e2e664e9b89e581a` (L2-24, L74-85)
- `notes/000011-bitcoin-upgrade/scripts/naest/variant.py` — `31faf9c71f1718c5dfe162a97ba1d8e54e0aa947` (L65-69)
- `notes/000011-bitcoin-upgrade/scripts/naest/variant.out` — `00642135522f0bfeee8b594e2bca2ba5ab00cbdd` (L1-4)

## What the text says

`k-naest.md:42`:
- H is 80 bytes of SHAKE128 of `xpub/address || X || z || 0x00`; first two bits of J cleared.
- "The signer's message digest also covers the name of the form. H does not, so a wallet uses one form only."

`SOUNDNESS.md:137` (A10): "The proposal leaves encodings open, and weights.py lists the ones that we take."
`SOUNDNESS.md:146` (T6): the reference code "fixes what the specifications of SHRINCS 0.2.0 and FAEST 3.0 mean where we compare bytes and results."
`SOUNDNESS.md:166`: "Interoperation is not tested for other parameters and for NAEST, since they have no reference here."

## What the code computes

`voleith.h:307-311`:
```
// Relations other than FAEST's also bind their names.
static void hash_message(const scheme *s, u8 mu[32], const u8 *key, span msg) {
  const char *name = s->rel->name;
  HASH(mu, 32, H2, {name, s->rel->run == run_faest ? 0 : strlen(name) + 1}, {key, s->rel->key_len}, msg);
}
```
For FAEST (`run_faest`) the name span has length 0; for all six NAEST/variant relations
it is the C string length plus one, so the NUL byte is hashed. Relation names are
`variant-aes`, `variant-em`, `naest2-aes`, `naest2-em`, `naest3-aes`, `naest3-em`
(`relations.h:306-311`). `HASH` absorbs `domain` last (`primitives.h:242-249`), with
`H2 = 8` (`voleith.h:17`). Thus mu = SHAKE128(relation_name || 0x00 || key || msg || 0x08)
for the variant.

`test.c:376-380` only checks, inside one process, that the two sibling variants hash
differently and that flipping each of the 96 key bytes changes the hash. It does not compare
either digest or any signature against an independent implementation. `known_answers`
(`test.c:110-145`) has 12 vectors from FAEST reference 3.0.3, all for relation indices 0/1
(`aes`/`em`), where the name span is empty. `test.out:7-10` and `:17-24` record only
in-process sign/verify digests for the variant and NAEST relations. `variant.out:1-4`
fixes the 96-byte address keys (which depend on H, not on the signer's message digest); the
AES and EM address keys share their first 64 bytes, as expected because H does not bind the
form.

## Reproduction in `check_naest_encoding.js`

Node v24.24.0 script, no external modules, ~9.5 s:
- reimplements AES-128, GF(2^128) multiplication (little-endian), SHAKE-128, `salt`,
  `restrict`, `f(J,r)` in both forms;
- reproduces `variant.py` keygen for seed `00..1f` and z `20..3f`: `tries = 1287671`,
  `X = 2ebd8e77e7e3c9252ae24825b9853e7e`;
- reproduces both 96-byte address keys in `variant.out:3-4` byte for byte;
- with a 96-byte zero key and the 32-byte zero message used by `test.c` (`text[32]` static
  zero, `msg` at `test.c:96-97`), computes mu with domain byte 8:
  - `variant-aes` + NUL: `ba444460cefd534de8fecc9edca5babcdcbae69ee9ad21e799a21174187bb669`
  - `variant-aes` only: `555d337b32887598410c56167455ff33b76e2b44adc00a0ce90cccc5469ef03b`
  - `variant-em` + NUL: `af628624673dbe3ed6cbb79d1bb8a8ae9d0a72020210eaa07e5a82e3290637fe`
  - `variant-em` only: `d994553a91afd82d0eed7d7f3d46ed036576ea04d46e384cd34876a539e14ece`

The two encodings differ in the first byte and throughout the digest; a verifier that
recomputes mu with the other encoding will reject the proof.

## Prior records and duplicate check

- `GRV-118125` (same target, LSE-213451) failed because the a9d52cd5 worktree then held
  only `LICENSE-CC0`; it could not read `16-naest.md`, `SOUNDNESS.md`, etc. Those files are
  present now and were read here. Its `reason_code` was `other`; it did not answer anything.
- `GRV-123471` records that the 12 known answers cover only FAEST/FAEST-EM and that
  Pitfall 2's NAEST witness layout has no vector. It does not examine the message-digest
  name/NUL encoding; this check differs by locating the non-FAEST name binding and
  recomputing the two transcripts.
- `GRV-131388` covers NAEST witness sizing against 520/6,000 B caps, not encoding.
- `GRV-120902`, `GRV-121121` concern security bounds/unlinkability; neither addresses form
  names or zero terminators.
- Searches for `variant-aes`, `strlen(name)`, "name of the form", "terminating zero" and
  "NUL" across `findings/` and `graveyard/` found no prior record on this issue.

## Severity decision

`policy/severity.yaml` (severity-4), medium: "a spec ambiguity or discrepancy that can
plausibly make independent implementations disagree on validity". That is the consequence
here: independent implementations can use `variant-aes` without the NUL, or the short form
`AES`, producing different mu and mutually rejecting signatures. No unforgeability, key
secrecy, consensus or P2MR rule is broken; hence not high/critical. Not informational:
the ambiguity directly affects signature validity across implementations, and no external
vector resolves it.

## Follow-ups chosen (exactly 2)

1. Base NAEST relations: whether any pinned prose requires relation-name binding for
   `naest2-*`/`naest3-*`, since `16-naest.md:9-21` never mentions the signer's message
   digest while `voleith.h:307-311` binds the name.
2. P2MR integration: the key type byte, exact size and descriptor rule for a 96-byte NAEST
   address key, since `doc/p2mr-pqc.md:79-92` and `src/p2mr/mod.rs:27-36` define only the
   SHRINCS/P-521 forms and `16-naest.md:67` sets the address key at 96 bytes.

## Limits

- Nothing in the pinned repository was built or run; the check used a local Node
  reimplementation and read-only pinned files.
- I did not test full NAEST signature generation because it needs the C library build; the
  divergence is already fixed at mu and the C code's `hash_message`.
- `context/3-lineage_tree.json` is truncated at 60,000 bytes and does not parse; I used
  the context records, duplicate check, graveyard and targeted repository searches instead.
