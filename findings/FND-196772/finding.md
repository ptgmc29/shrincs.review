---
id: FND-196772
type: finding
title: Policy section omits that a P2MR annex is non-standard in the reference implementation
summary: bip-tapscript-c2.md lines 456-468 list three relay rules and say the reference implementation does all three, but the node also rejects every P2MR spend with an annex as non-standard; a second implementation following only the texts could relay such 0xc2 spends.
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
task: TASK-952597
lease: LSE-230154
finding_type: docs
claim: bip-tapscript-c2.md lines 456-468 list three relay rules and say the reference implementation does all three, but at b469e9c9 the reference implementation also makes every P2MR spend with an annex non-standard (policy[.]cpp lines 329-340). The Policy section omits that fourth rule, so a second implementation following only the texts can relay annex-bearing 0xc2 P2MR spends that the reference implementation rejects.
targets:
- SPC-hashstone-tapscript-c2
- SPC-hashstone-bip360-p2mr
- COD-hashstone-pr7-policy-deployment
claimed_severity: informational
assumptions:
- Static reading of pinned files at baseline R4; nothing was compiled or executed, and no network was used.
- The annex test at policy[.]cpp lines 329-331 and 337-340 applies to witness v1 and v2 alike and returns before leaf version is read at line 347.
- A second implementation following only the texts enforces BIP 360 consensus and the three Policy bullets but does not inherit the reference node's Taproot annex rejection for witness v2.
- The lead's phrase 'existing annex rule covers witness v1 only' describes the inherited Taproot policy block; at the pinned commit the shared branch covers both witness v1 and v2.
evidence: 'Pinned files and blobs, all verified with git hash-object: PIN-EXT-ext-hashstone-bips bip-tapscript-c2.md blob 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59 lines 456-468 (Policy: specifies no relay policy; three bullets; reference implementation does all three; no annex mention anywhere in the section, annex only at L103 and L516) and lines 98-103 (initial stack excludes annex); bip-0360.mediawiki blob 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b lines 224-239 (annex removal and initial stack; no relay statement, and a full-file search finds no annex relay rule). PIN-EXT-ext-hashstone-rest src/policy/policy[.]cpp blob 01237ac2bc6fff7d49be3bd63947d9928ef50ec7 lines 329-362: L329-331 define taproot (witness v1 32-byte non-P2SH) and p2mr (witness v2 32-byte non-P2SH) and enter one branch if (taproot || p2mr); L336-340 read the last element and return false when stack.size() >= 2 and last[0] == ANNEX_TAG (0x50); only then L343-353 read the control block, leaf version and apply the 80/5,778-byte
  item loop. src/policy/policy.h blob 6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d lines 163-170 comment: no annexes for tapscript spends. src/validation[.]cpp blob 616cda9f587e724789f6bfb419216575eb89798f lines 892-895: IsWitnessStandard false yields bad-witness-nonstandard under require_standard. test/functional/feature_p2mr.py blob c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0 lines 276-279: P2MR annex spend expected bad-witness-nonstandard. Commands: git hash-object on each file; nl -ba line slices; python3 check_annex_policy.py (kept in lease work folder) reported ALL 16 CHECKS PASS, asserting line order, absence of annex in the Policy section, all three bullets, and the validation mapping.'
finder_confidence: 0.9
prior_art: GRV-120392 established that the node treats a P2MR annex as non-standard exactly as a Taproot one and that neither bip-0360.mediawiki nor bip-tapscript-c2.md states that relay rule, but it filed a null-result documentation observation and explicitly claimed no defect. This record extends that by checking the Policy section's own enumeration (three bullets plus 'The reference implementation does all three') against policy[.]cpp lines 329-340 and reporting the omission as a docs divergence with the second-implementation relay-set consequence. GRV-124014 established that the annex return precedes the leaf-version and take(size-2) code; it did not examine the Policy text. GRV-124657 found no pinned P2MR 0xc2 annex test; not the same text question. FND-195124 is an analogous Policy-section documentation finding for empty-signature unknown keys, a different rule. GRV-122249 raised this follow-up.
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 456-468
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L456-L468
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360.mediawiki
  blob: 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b
  lines: 224-239
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L224-L239
- pin: PIN-EXT-ext-hashstone-rest
  path: src/policy/policy.cpp
  blob: 01237ac2bc6fff7d49be3bd63947d9928ef50ec7
  lines: 329-362
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/policy/policy.cpp#L329-L362
- pin: PIN-EXT-ext-hashstone-rest
  path: src/policy/policy.h
  blob: 6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d
  lines: 163-170
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/policy/policy.h#L163-L170
- pin: PIN-EXT-ext-hashstone-rest
  path: src/validation.cpp
  blob: 616cda9f587e724789f6bfb419216575eb89798f
  lines: 892-895
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/validation.cpp#L892-L895
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 276-279
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L276-L279
links:
- type: about
  target: SPC-hashstone-tapscript-c2
- type: cites
  target: GRV-120392
- type: cites
  target: GRV-124014
- type: cites
  target: GRV-124657
- type: cites
  target: FND-195124
- type: cites
  target: GRV-122249
---

# Policy section omits that a P2MR annex is non-standard in the reference implementation

## What the text says

bip-tapscript-c2.md, lines 456-468, says the document specifies no relay policy, lists three rules that would prevent these spends from relaying, and says the reference implementation does all three. BIP 360, lines 224-239, defines the P2MR annex for consensus, removes it from the initial stack, and states no relay rule.

## The issue

The reference implementation at src/policy/policy[.]cpp, lines 329-353, applies one branch to Taproot and P2MR spends and returns non-standard for any witness of two or more elements whose last element starts with 0x50, before the leaf version is read. A P2MR 0xc2 spend with an annex is therefore non-standard, a fourth rule absent from the Policy list, and the document never states it. A second implementation following only the texts can relay annex-bearing P2MR 0xc2 spends that the reference implementation rejects.

## Does it matter

Implementers of a second node and relay operators can obtain different relay sets for valid annex-bearing P2MR spends. Consensus validity is unchanged.

## What would fix it

Add a Policy bullet stating that a P2MR annex is non-standard, as in Taproot, and revise the sentence that says the reference implementation does all three.

## Words I introduce

None.

# Working notes — LSE-230154 / TASK-952597 (follow-up to GRV-122249)

## Question (treated as data)

Should `bip-tapscript-c2.md`'s Policy section say that an annex keeps a 0xc2 spend in a
P2MR output non-standard, so that a second implementation following only the texts keeps
the same relay set?

## Answer

Yes — as a documentation defect. The Policy section at `bip-tapscript-c2.md` lines
456-468 lists three relay rules and says the reference implementation does all three,
but the pinned reference implementation also makes every P2MR spend with an annex
non-standard, regardless of leaf version. That fourth rule is stated in no pinned BIP
text. A second implementation built from the texts alone can therefore relay an
annex-bearing P2MR 0xc2 spend that the reference node rejects. This is a relay-policy
(documentation) divergence, not a consensus divergence.

## Pinned files and blobs (verified with `git hash-object`)

All paths below are as `sources.txt` spells them.

| pin | path | blob | lines used |
|---|---|---|---|
| PIN-EXT-ext-hashstone-bips | bip-tapscript-c2.md | 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59 | 456-468 (Policy), 98-103 (initial stack) |
| PIN-EXT-ext-hashstone-bips | bip-0360.mediawiki | 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b | 224-239 (annex, initial stack) |
| PIN-EXT-ext-hashstone-rest | src/policy/policy[.]cpp | 01237ac2bc6fff7d49be3bd63947d9928ef50ec7 | 329-362 (Taproot/P2MR branch) |
| PIN-EXT-ext-hashstone-rest | src/policy/policy.h | 6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d | 163-170 (comment: no annexes for tapscript spends) |
| PIN-EXT-ext-hashstone-rest | src/validation[.]cpp | 616cda9f587e724789f6bfb419216575eb89798f | 892-895 (bad-witness-nonstandard) |
| PIN-EXT-ext-hashstone-rest | test/functional/feature_p2mr.py | c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0 | 276-279 (P2MR annex relay test) |

## Text findings

### bip-tapscript-c2.md, lines 456-468

- L458-459: "This document specifies no relay policy, but existing rules would prevent
  these spends from relaying:"
- L461: bullet 1, 0xc2 spends need to be made standard after activation.
- L462-463: bullet 2, Bitcoin Core's 80-byte tapscript witness-stack item limit should
  be 5,778 bytes for 0xc2 leaves.
- L464-465: bullet 3, unknown key types and undefined `OP_SUCCESSx` opcodes should be
  discouraged in 0xc2 leaves as in 0xc0 leaves.
- L467-468: "The reference implementation does all three, and keeps the 80-byte limit in
  leaf version 0xc0."
- The word "annex" occurs in this file only at L103 (initial-stack definition) and L516
  (test-vector groups); it does not occur in the Policy section. Checked by script.

The lead's premise "the existing annex rule in Bitcoin Core covers witness v1 only" is
true of the inherited Taproot policy block, but at the pinned commit b469e9c9 the code
has one shared branch for witness v1 and witness v2 (see below). The v2 annex rejection
is therefore not a separate rule; it is the Taproot annex rule applied to P2MR in the
same condition. The Policy section does not mention that application.

### bip-0360.mediawiki, lines 224-239

- L224: fail if the witness stack has fewer than two elements.
- L225: fail if it has exactly two elements and the last starts with 0x50.
- L226: with at least three elements, a last element starting with 0x50 is the annex
  `a`, removed from the stack; it is covered by the signature and weight, otherwise
  ignored during P2MR validation.
- L239: execute the script with the initial stack excluding the script, control block,
  and annex.
- A grep of the whole BIP 360 for "annex" finds only L153, L169, L181, L226, L253, L294
  and L402. None states a relay rule for annexes. L169 and L253 are general relay
  statements (depth-zero trees; nodes that do not recognise witness v2).

### src/policy/policy[.]cpp, lines 329-362

- L329-331: `taproot` is witness v1 with 32-byte program and `!p2sh`; `p2mr` is witness
  v2 with 32-byte program and `!p2sh`; one `if (taproot || p2mr)` covers both.
- L334-340: reads the last stack element; if `stack.size() >= 2` and the last element is
  non-empty with first byte `ANNEX_TAG` (0x50), returns `false`.
- L341-354: only after the annex return does it take the control block (L343), read the
  leaf version (L347), and apply the item-size loop (L351-353): 80 bytes for 0xc0, 5,778
  for 0xc2, to `take(stack.size() - 2)`.
- L352 returns false if an item exceeds the limit.
- So a P2MR witness with an annex is rejected as non-standard before leaf version is
  checked; this applies equally to 0xc2 leaves.
- `src/validation[.]cpp` L893-894 maps an `IsWitnessStandard` false return to
  `bad-witness-nonstandard` when `require_standard` is set.
- `src/policy/policy.h` L168 documents "no annexes for tapscript spends".
- `test/functional/feature_p2mr.py` L276-279 builds a P2MR spend with a one-byte annex
  and expects `bad-witness-nonstandard`. The leaf used there is the secp 0xc0 leaf, but
  the code path returns before reading leaf version, so the rule covers 0xc2 too.

### Consequences

1. The Policy section's list of three is incomplete for the reference implementation:
   annex rejection is a fourth existing relay rule that affects these spends (both P2TR
   and P2MR, any leaf version including 0xc2).
2. A second implementation that enforces BIP 360 consensus plus the three listed bullets
   but does not import the reference node's Taproot annex policy to witness v2 will
   relay annex-bearing P2MR 0xc2 spends that the reference node rejects.
3. Consensus validity is unaffected; an annex is consensus-valid in BIP 360. Severity is
   informational, matching the analogous Policy-section documentation finding FND-195124.

The lead's "why" also says an implementation built from the texts alone "could ... measure
the leaf script against 5,778 bytes, or skip the limit." The initial-stack definition at
bip-tapscript-c2.md L100-103 and BIP 360 L226/L239 excludes the script, control block and
annex, so a careful text-only implementation would not necessarily measure the script;
the clear divergence is the missing annex relay rule, not the script measurement. This
does not change the answer to the main question.

## Verification run

Script `check_annex_policy.py` in the lease work folder re-checked all line and blob
claims locally with `git hash-object` and line slicing. It printed ALL 16 CHECKS PASS.
Commands used: `git hash-object` on the six files; `nl -ba ... | sed -n ...`; grep of
`annex`, `relay`, `policy`, `standard` in the two BIP texts; `python3 check_annex_policy.py`.
No upstream code was built or executed; nothing was sent to a network.

## Relation to prior records

- **GRV-122249** (parent): raised this as a follow-up after modelling the policy branch;
  it did not treat the Policy-section omission as a finding.
- **GRV-120392**: already established that the node treats a P2MR annex as non-standard
  exactly as Taproot and that neither BIP 360 nor the 0xc2 draft states that relay rule.
  Its disposition was a null-result "documentation observation" and it explicitly did not
  claim a defect. This record extends that observation into the specific Policy-section
  divergence: the section lists three rules and says the reference implementation does
  all three, yet the implementation enforces a fourth rule on P2MR; it also states the
  second-implementation relay-set consequence. No prior finding reports this omission.
- **GRV-124014**: verified the annex return precedes the leaf-version and item-limit code
  in the same function; it did not examine the Policy-section text.
- **GRV-124657**: census finding no pinned P2MR 0xc2 annex test; not a text-omission
  record.
- **FND-195124**: analogous docs finding that the Policy section does not state the
  empty-signature unknown-key relay rejection; different rule, same section, precedent
  for informational severity.
- Other records read from the required prior list (FND-186723, FND-186819, FND-186986,
  FND-187018, FND-187282, FND-195747, GRV-121557, GRV-126085) concern different
  behaviours (vectors, sighash, PSBT, quantum exposure, P2TR key path) and do not answer
  this question.


## Script check_annex_policy.py

```python
#!/usr/bin/env python3
# Verify the pinned text/code claims for the Policy-section annex omission.
import re, subprocess, sys
REST = "pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0"
BIPS = "pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52"

def lines(path):
    return open(path, encoding="utf-8", errors="replace").read().splitlines()

def blob(path):
    out = subprocess.run(["git", "hash-object", path], capture_output=True, text=True, check=True)
    return out.stdout.strip()

pc = lines(f"{REST}/src/policy/policy.cpp")
c2 = lines(f"{BIPS}/bip-tapscript-c2.md")
b360 = lines(f"{BIPS}/bip-0360.mediawiki")
val = lines(f"{REST}/src/validation.cpp")

checks = []
# Blob hashes
checks.append(("policy.cpp blob", blob(f"{REST}/src/policy/policy.cpp") == "01237ac2bc6fff7d49be3bd63947d9928ef50ec7"))
checks.append(("validation.cpp blob", blob(f"{REST}/src/validation.cpp") == "616cda9f587e724789f6bfb419216575eb89798f"))
checks.append(("bip-tapscript-c2.md blob", blob(f"{BIPS}/bip-tapscript-c2.md") == "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"))
checks.append(("bip-0360.mediawiki blob", blob(f"{BIPS}/bip-0360.mediawiki") == "7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b"))

# policy.cpp L329-353 (1-indexed)
checks.append(("policy L329-331 taproot||p2mr",
               "const bool p2mr{" in pc[329] and "if (taproot || p2mr)" in pc[330]))
checks.append(("policy L337-340 annex rejection before leaf version",
               "ANNEX_TAG" in pc[336] and "return false" in pc[338]
               and "leaf_version" in pc[346] and "take(stack.size() - 2)" in pc[350]))
checks.append(("policy annex test does not restrict witness version",
               "taproot || p2mr" in pc[330]))

# bip-tapscript-c2 Policy section L456-468
policy_txt = "\n".join(c2[455:468])
checks.append(("c2 L458 says specifies no relay policy",
               "This document specifies no relay policy" in c2[457]))
checks.append(("c2 Policy has three bullets", policy_txt.count("\n- ") == 3))
checks.append(("c2 Policy names no annex",
               "annex" not in policy_txt.lower()))
checks.append(("c2 L467 says reference implementation does all three",
               "does all three" in c2[466]))
checks.append(("c2 annex occurs only L103 and L516 and both non-policy",
               [i+1 for i, l in enumerate(c2) if "annex" in l.lower()] == [103, 516]))

# bip-0360 annex consensus only, no relay policy in the block
b360_block = "\n".join(b360[223:239])
checks.append(("b360 L226 defines annex", "annex" in b360[225]))
checks.append(("b360 annex block has no relay/policy/standard words",
               not re.search(r"relay|policy|standard", b360_block, re.I)))
checks.append(("b360 no relay rule for annex anywhere",
               not any(("annex" in l.lower() and re.search(r"relay|policy|standard", l, re.I))
                       for l in b360)))

# validation maps IsWitnessStandard false to bad-witness-nonstandard
checks.append(("validation L893-894 bad-witness-nonstandard",
               "IsWitnessStandard" in val[892] and "bad-witness-nonstandard" in val[893]))

for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
if not all(ok for _, ok in checks):
    sys.exit(1)
print("ALL", len(checks), "CHECKS PASS")
```
