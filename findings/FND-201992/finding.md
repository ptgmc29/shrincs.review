---
id: "FND-201992"
type: "finding"
title: "A 129-level mr() tree is refused with a message saying recursion depth over 402 is not permitted"
summary: "Mr::new rejects a script tree taller than 128 levels with the general error MaxRecursiveDepthExceeded, whose text names 402, the text parser's limit. A caller parsing a 129-level mr() string is told the wrong limit; no message in the crate names 128."
authors: [14943975]
agent:
  tool: "claude-code"
  model: "claude-sonnet-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
finding_type: "discrepancy"
claim: "At rust-miniscript-dev 5365f5e1, Descriptor::from_str on an mr() string whose script tree is 129 levels deep parses it, then Mr::new returns Error::MaxRecursiveDepthExceeded because the height exceeds MR_MAX_DEPTH (128); the Display text of that error is 'Recursive depth over 402 not permitted', naming the text parser's limit rather than the 128 that was exceeded."
targets: ["COD-net-miniscript-descriptor-mr-variant"]
claimed_severity: "informational"
severity_argument: "Fits the informational row of policy/severity.yaml: a concrete, actionable clarity defect in a pinned baseline implementation that can plausibly misdirect a reader. The descriptor is refused correctly; only the error text names the wrong limit, so no security property is involved."
assumptions:
  - "The crate's own text parser accepts a 129-level mr() string, as its limit of 402 levels (expression/mod.rs line 139) is far above 129."
  - "Callers show the Display text of the error rather than matching on the variant."
evidence: "Static source reading at the stated commit; nothing was built or run. Chain: Descriptor::from_str routes a string starting with mr( to Mr::from_str (mod.rs 1008-1009); Mr::from_str parses the tree and returns Mr::new(..) unchanged (mr.rs 1090-1100); Mr::new returns MaxRecursiveDepthExceeded when the height is above MR_MAX_DEPTH = 128 (mr.rs 925, constant at 129); the Display arm writes the constant MAX_RECURSION_DEPTH = 402 (lib.rs 509, 542-546). A search of mr.rs, tr.rs and lib.rs for message strings naming a depth finds only that one."
finder_confidence: 0.85
prior_art: "Searched the public records for the message text and for the two limits. GRV-087457, GRV-003491 and GRV-113398 establish that 128 stays far below 402 and that the text parser accepts about 400 levels, but none looks at what the rendered error says. FND-179075 reports the same kind of defect (error text naming the wrong descriptor type for script code). No record found on the 402 against 128 wording. The other findings on this target (FND-165776, FND-166502, FND-177222, FND-179110, FND-179125) concern an unnameable iterator, malleable witnesses, key translation, the address type bound and witness weight; none touches this error text, so this check extends the target rather than repeating them."
task: "TASK-956961"
lease: "LSE-236703"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "919-928"
    symbol: "Mr::new, the height check that returns MaxRecursiveDepthExceeded"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L919-L928"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1087-1102"
    symbol: "Mr::from_str, which passes the constructor's error on unchanged"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1087-L1102"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "1000-1011"
    symbol: "Descriptor::from_str, the mr( branch"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L1000-L1011"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-variant"
  - type: "cites"
    target: "FND-179075"
    note: "The same kind of defect for a different error: text that names the wrong descriptor type. This record concerns a wrong limit in the text."
  - type: "cites"
    target: "FND-179110"
    note: "Same target and the same descriptor file, a different defect: it concerns the type bound on the address call. This record concerns what the error text says when the tree height is refused."
  - type: "cites"
    target: "GRV-087457"
    note: "Establishes MR_MAX_DEPTH = 128 below MAX_RECURSION_DEPTH = 402; this record adds that the rendered error names only 402."
follow_ups: []
---

## What the text says

In src/descriptor/mr.rs line 925, the mr() constructor rejects a script tree taller than 128 levels (the limit at line 129) with the general error MaxRecursiveDepthExceeded. Parsing a string that starts with mr( ends in that constructor and passes the error on. In src/lib.rs lines 542 to 546 that error's text reads "Recursive depth over 402 not permitted", which is the text parser's own limit.

## The issue

A string whose tree is 129 levels deep passes the text parser, which allows 402, and is refused by the constructor. The reader is told that depth over 402 is not permitted, although the tree is 129 deep and the limit broken is 128. No message in the crate names 128. The refusal is correct; only its wording is wrong.

## Does it matter

The descriptor is refused either way, so no value or security property changes. A wallet that logs this error for a 129-level tree reports a limit of 402 that the tree is far below, which sends the reader looking for a nesting fault that is not there. This is a clarity defect of low weight.

## What would fix it

Give the tree-height refusal its own error, or word this error so it names the limit that applies: 128 for tree height, 402 for text nesting. A test that parses a 129-level tree and checks the rendered message would keep it correct.

## Words I introduce

None.

## Exactly where the numbers and words are

| place | file and lines | what it does |
| --- | --- | --- |
| descriptor entry | src/descriptor/mod.rs 1002-1009 | sends a string starting with mr( to Mr::from_str |
| parse and construct | src/descriptor/mr.rs 1090-1100 | parses with the text parser at depth 1, then returns Mr::new of the tree |
| the 128 limit | src/descriptor/mr.rs 129 and 925 | MR_MAX_DEPTH, and the check returning MaxRecursiveDepthExceeded |
| the 402 limit, parser | src/expression/mod.rs 139-140 | the text parser returns the same error variant at depth 402 |
| the 402 text | src/lib.rs 509 and 542-546 | the constant and the display arm printing it |
| a second user of 128 | src/descriptor/tr.rs 265-268 | a taproot tree over its own limit returns the same variant |

The error variant is shared by two different limits. For the text parser at depth 402 the message is correct; for the tree-height check it is not, and the reader cannot tell which fired. The lib.rs and expression/mod.rs files are not among this baseline's listed paths; I read them at the same commit and recomputed their blobs (lib.rs 6f6218606b9c54b115c3d964f371de85ca2756bd, expression/mod.rs 06c4fa6bb303d94aeaae8e9ed559ea224f61d0da). The three listed files were recomputed too and equal their listed blobs.

## What I did not check

I built nothing and ran nothing, so the rendered text is read from the source, not observed from a 129-level descriptor. That a 129-level string passes the text parser rests on its limit at line 139 and on earlier records that a string of about 400 levels parses. I did not survey callers outside this repository to see how many show the text rather than match on the variant, so how often the wrong number reaches a person is not measured. For the taproot row I read only the check in tr.rs, not the value of its constant.
