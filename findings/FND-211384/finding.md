---
id: FND-211384
type: finding
title: Sequential hybrid breaks the two-device comparison unless both devices sign the same EC signature
summary: A deterministic comparison needs one SHRINCS message. In a sequential hybrid that includes the EC signature, honest devices with fresh EC nonces can disagree unless both get the same EC signature. Neither the note nor coin_flip.py says so; separate seeds conflict with the shared SHRINCS key.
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
task: TASK-961100
lease: LSE-247401
finding_type: docs
claim: In the sequential hybrid, where SHRINCS signs the EC signature along with the sighash, two honest devices with the same SHRINCS key but independently randomized EC nonces can produce different SHRINCS messages and signatures, so Chapter 13's deterministic two-device comparison can disagree unless both devices are given the same finished EC signature. The note and coin_flip.py do not state that precondition, and the note does not reconcile the comparison's shared SHRINCS key with the separate-seed devices of Chapter 5.
targets:
- SPC-anthropic-000011-shrincs-security
- CON-sequential-combiner
claimed_severity: informational
assumptions:
- The two comparing devices hold the same SHRINCS secret key, so deterministic signing over the same message and randomizer yields the same SHRINCS signature, as 13-signing-devices.md line 47 and appendices/i-signing-devices.md lines 143-147 require.
- In the sequential hybrid SHRINCS signs the EC signature together with the sighash, as appendices/d-hybrids.md line 67 states; byte order is immaterial to whether the two messages differ.
- BIP 340's signer may draw a fresh random nonce when it has randomness, as appendices/d-hybrids.md line 78 states, so independent devices can produce different EC signatures on the same sighash.
- Static reading of the pinned text only; no upstream code was executed.
evidence: 'Read at PIN-R4-anthropic-000011 (anthropics/crypto-notes a9d52cd52f439085d5bcb306a8c318cd258878e9); blob hashes recomputed with Python hashlib sha1 over ''blob <len>\0''+bytes: 13-signing-devices.md 72e3bce2945b2bbbd810d6b5a95f308d0e57f59b (67 lines) L39-59, esp. L41-47; 05-hybrids.md fd16d0803f94d50cdb8d893ce0ec917e97059d28 L5-16 (esp. L16); appendices/d-hybrids.md 9db0b04f6aa39c13104f1c10f5b6ba608e0532c4 L7, L55-80 (L67 sequential EC first, L74 strong unforgeability, L78 fresh EC nonce changes what SHRINCS signs, L80 SHRINCS waits for final EC signature); appendices/c-backup.md c0f04c4f04e70b950f9856ed7fa8e0997c78dabb L5, L27 (plain SHRINCS backup leaf), L40-50 (L50 compared with a second device''s); appendices/i-signing-devices.md ec90eb17c43ca425af43f428952ae9d6f158b3d3 L143-147 (compare a deterministic signature with one made independently); scripts/shrincs/coin_flip.py ce392653e2dda5ec4dfa70bff6b3d36ee1abafa1 L44-84 (L44-47 sign forces PRF output R; L57-84 leaks(): expected
  = sign(load(), sk, m, R), check asserts sig[1:17]==R, verify, recovered==seed, sig != expected); scripts/shrincs/coin_flip.out efc155bfa4606722dd9c78e4d06fcf673f9e51be L1-2 (''160 of 5777 bytes used ... second signer disagrees''); 11-shrincs.md e3f29202abdcc80224053d9094e4fcb7c83cd8f5 L25 (two devices holding one key and counting separately reuse state). Commands: grep -n -i -w -E ''hybrid|sequential|sighash|ecdsa|schnorr|p-521|p521'' scripts/shrincs/coin_flip.py returned no lines; grep -rn -i -E ''same EC signature|finished EC signature|handed|compare the results|two independent devices|second device'' --include=''*.md'' over the note found only 13-signing-devices.md L47 and L58, appendices/c-backup.md L50, and appendices/i-signing-devices.md L58 and L107 (the latter two are public-key confirmation, not signature comparison); no note line names a finished EC signature, a same-message precondition, or a hybrid comparison. No upstream code was executed.'
finder_confidence: 0.82
prior_art: GRV-132767 establishes that the compared object is the whole deterministic signature byte string produced for the same key, message and randomizer, and that coin_flip.py checks sig != expected over all 5,777 bytes; it treats the message as fixed and does not examine a hybrid, the sequential hybrid's message including the EC signature, or the device/seed count. FND-186213 finds no rule keeping two signers on one seed from reserving the same stateful counter; it addresses stateful counter sharing, not the stateless comparison's need for a shared SHRINCS key. GRV-133312 records that the note's sequential hybrid is EC first and SHRINCS signs the EC signature. GRV-133475 records that Chapter 13 has no device self-verification step. FND-210975 concerns the note's omitted SHRINCS-first hybrid order, not this comparison. This check extends GRV-132767 by applying the comparison to the sequential hybrid's message and by joining it with Chapter 5's separate-seed requirement.
pins:
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/13-signing-devices.md
  blob: 72e3bce2945b2bbbd810d6b5a95f308d0e57f59b
  lines: 39-59
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/13-signing-devices.md#L39-L59
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/05-hybrids.md
  blob: fd16d0803f94d50cdb8d893ce0ec917e97059d28
  lines: 5-16
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/05-hybrids.md#L5-L16
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/appendices/d-hybrids.md
  blob: 9db0b04f6aa39c13104f1c10f5b6ba608e0532c4
  lines: 55-80
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/d-hybrids.md#L55-L80
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/appendices/c-backup.md
  blob: c0f04c4f04e70b950f9856ed7fa8e0997c78dabb
  lines: 38-50
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/c-backup.md#L38-L50
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/appendices/i-signing-devices.md
  blob: ec90eb17c43ca425af43f428952ae9d6f158b3d3
  lines: 141-147
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/i-signing-devices.md#L141-L147
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/shrincs/coin_flip.py
  blob: ce392653e2dda5ec4dfa70bff6b3d36ee1abafa1
  lines: 44-84
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/shrincs/coin_flip.py#L44-L84
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/scripts/shrincs/coin_flip.out
  blob: efc155bfa4606722dd9c78e4d06fcf673f9e51be
  lines: 1-2
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/shrincs/coin_flip.out#L1-L2
- pin: PIN-R4-anthropic-000011
  path: notes/000011-bitcoin-upgrade/11-shrincs.md
  blob: e3f29202abdcc80224053d9094e4fcb7c83cd8f5
  lines: 21-25
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/11-shrincs.md#L21-L25
links:
- type: about
  target: SPC-anthropic-000011-shrincs-security
- type: cites
  target: GRV-132767
- type: cites
  target: FND-186213
- type: cites
  target: GRV-133312
- type: cites
  target: GRV-133475
- type: cites
  target: FND-210975
---

# Sequential hybrid breaks the two-device comparison unless both devices sign the same EC signature

## What the text says

Chapter 13, lines 45-47, gives the only practical check against a device that hides a seed in a stateless signature: sign deterministically on two independent devices and compare the results. Appendix C, line 50, repeats it. Appendix D, line 67, has the sequential hybrid's EC key sign first, then SHRINCS sign the EC signature with the sighash; line 78 says BIP 340 draws a fresh EC nonce when it has randomness. Chapter 5, line 16, asks for two devices with separate seeds.

## The issue

This is a guidance-text gap, not an implementation. The compared messages must match, but the note never says so. Two honest devices with the same SHRINCS key and independent randomized EC nonces can sign different EC signatures, so SHRINCS signs different messages and the comparison disagrees. Neither the note nor coin_flip.py says to give both devices one finished EC signature or compare only SHRINCS parts on one message. Nor does the note reconcile separate seeds, which give different SHRINCS keys, with the comparison's shared SHRINCS key.

## Does it matter

An owner applying the only stated check to a sequential hybrid sees honest devices disagree, and may treat a healthy device as leaking or abandon the check. Implementers cannot tell how many devices and seeds are needed.

## What would fix it

State in Chapter 13 and Appendix C that comparison needs the same SHRINCS key and message; for a sequential hybrid, give both devices the same finished EC signature, and relate the second holder of the SHRINCS key to Chapter 5's separate-seed devices.

## Words I introduce

- SHRINCS message: the bytes SHRINCS signs, which in a sequential hybrid include the EC signature.
- finished EC signature: the completed EC signature byte string supplied to both devices.
- separate-seed devices: devices whose seeds differ, so their SHRINCS keys differ.

# Working notes: LEAD-auto-GRV-136297-1 (LSE-247401, baseline R4)

## Question answered
How does Chapter 13's deterministic two-device comparison work for a sequential hybrid, does
the note or coin_flip.py require both devices to receive one finished EC signature, and how does
that fit 05-hybrids.md L16's two devices with separate seeds?

## Direct answer
- The comparison only works when both devices sign the same SHRINCS message with the same
  SHRINCS key. 13-signing-devices.md L47 does not state this precondition.
- In the sequential hybrid the SHRINCS message includes the EC signature
  (appendices/d-hybrids.md L67). BIP 340's signer draws a fresh EC nonce when it has randomness
  (L78), so two honest devices with the same SHRINCS key but independent randomized EC signing
  can produce different EC signatures, hence different SHRINCS messages and signatures.
- Therefore both comparing devices must be given the same finished EC signature bytes (or must
  compare only the SHRINCS parts over one identical message). Neither the note nor
  scripts/shrincs/coin_flip.py says so.
- 05-hybrids.md L16's two devices with separate seeds have different SHRINCS keys, while the
  comparison needs two devices holding the same SHRINCS key. The note never reconciles the two
  roles or counts the devices/seeds.
- Filed as an informational docs finding (guidance gap / ambiguity), not a code defect.

## Pinned evidence (PIN-R4-anthropic-000011, anthropics/crypto-notes a9d52cd5)
Blob hashes recomputed with Python hashlib sha1 over `b"blob <len>\0" + bytes`:

| path | lines read | blob |
|---|---|---|
| notes/000011-bitcoin-upgrade/13-signing-devices.md | 39-59 (esp. 41-47) | 72e3bce2945b2bbbd810d6b5a95f308d0e57f59b |
| notes/000011-bitcoin-upgrade/05-hybrids.md | 5-16 | fd16d0803f94d50cdb8d893ce0ec917e97059d28 |
| notes/000011-bitcoin-upgrade/appendices/d-hybrids.md | 7, 55-80 | 9db0b04f6aa39c13104f1c10f5b6ba608e0532c4 |
| notes/000011-bitcoin-upgrade/appendices/c-backup.md | 5, 27, 38-50 | c0f04c4f04e70b950f9856ed7fa8e0997c78dabb |
| notes/000011-bitcoin-upgrade/appendices/i-signing-devices.md | 141-147 | ec90eb17c43ca425af43f428952ae9d6f158b3d3 |
| notes/000011-bitcoin-upgrade/scripts/shrincs/coin_flip.py | 44-84 | ce392653e2dda5ec4dfa70bff6b3d36ee1abafa1 |
| notes/000011-bitcoin-upgrade/scripts/shrincs/coin_flip.out | 1-2 | efc155bfa4606722dd9c78e4d06fcf673f9e51be |
| notes/000011-bitcoin-upgrade/11-shrincs.md | 21-25 | e3f29202abdcc80224053d9094e4fcb7c83cd8f5 |

Key lines:
- 13-signing-devices.md L47: "The only practical check we know is to sign deterministically on two
  independent devices and compare the results. Each signature needs this comparison before it is
  published..."
- appendices/c-backup.md L50: "The device therefore signs deterministically, so that each
  signature can be compared with a second device's before it is published."
- appendices/d-hybrids.md L67: sequential hybrid: EC key signs first, SHRINCS then signs the EC
  signature along with the sighash.
- appendices/d-hybrids.md L78: a fresh EC nonce, which BIP 340's signer draws when it has
  randomness, changes what SHRINCS signs on a retry.
- 05-hybrids.md L16: "Covering them takes two devices with separate seeds, each checking what it
  signs."
- coin_flip.py L44-47 forces PRF_msg_sl and PRF_msg_sf to return R, so `sign()` signs one message
  and randomizer; L57-84 builds `expected = sign(load(), sk, m, R)` and asserts
  `sig[1:17] == R`, verification, recovered seed, and `sig != expected`. It models SHRINCS alone;
  no EC part, hybrid or sighash appears in the file.
- appendices/i-signing-devices.md L143-147: compare a deterministic signature with one made
  independently; this still says nothing about hybrid message composition or which device holds
  the same SHRINCS key.

## Scans run
- `grep -n -i -w -E 'hybrid|sequential|sighash|ecdsa|schnorr|p-521|p521' scripts/shrincs/coin_flip.py`
  -> no lines.
- `grep -rn -i -E 'same EC signature|finished EC signature|handed|compare the results|two independent devices|second device' --include='*.md'`
  over the note -> only 13-signing-devices.md L47 and L58, appendices/c-backup.md L50,
  appendices/i-signing-devices.md L58 and L107 (the last two are public-key confirmation, not
  signature comparison). No line states a finished EC signature or same-message precondition.
- blob hash verification script described above was run in python3 from the pinned tree.

## Prior work
- GRV-132767: establishes that the compared object is the whole deterministic signature byte
  string for the same key, message and randomizer (coin_flip.py checks `sig != expected` over all
  5,777 bytes). It treats the message as fixed and does not address a hybrid, the sequential
  hybrid's message including the EC signature, or the device/seed count.
- FND-186213: docs finding that no rule keeps two signers on one seed from reserving the same
  stateful counter. Different gap (stateful counters), not the stateless comparison.
- GRV-133312: records that the note's sequential hybrid is EC first, then SHRINCS signs the EC
  signature.
- GRV-133475: records that Chapter 13 has no device self-verification step.
- FND-210975: notes the omitted SHRINCS-first hybrid order; unrelated to this follow-up.
- GRV-136297: source of the follow-up; its own answer concerns which seed leaks and the
  replacement table, and it explicitly leaves this comparison question open.

## Limits
- Static text audit only; no upstream code was executed. The claim is a guidance-text gap, not a
  cryptographic break. If the note's "sign deterministically" were read as requiring both the EC
  key and EC nonce to be deterministic and identical across devices, the comparison would still
  require the note to state that, and 05-hybrids L16's separate seeds would still not provide the
  shared SHRINCS key.
