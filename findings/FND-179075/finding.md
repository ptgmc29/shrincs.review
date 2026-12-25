---
id: "FND-179075"
type: "finding"
license: "MIT"
finding_type: "docs"
title: "The script-code error says 'No script code for Tr descriptors' when the descriptor is an mr one"
claim: "At PIN-R4-net-miniscript, both explicit_script and script_code return Error::TrNoScriptCode for an mr descriptor as well as a tr one, and every place that error carries words names Tr: its doc comment, the variant name itself, and the display text 'No script code for Tr descriptors'. A caller printing it for a P2MR output is therefore told the wrong descriptor type. Nothing corrects this: across all 98 readable files at the pinned commit the error appears in only two, the crate has no error variant for mr at all, and the pinned integration test states in its own panic message that the tests have no Mr descriptors."
claimed_severity: "informational"
severity_argument: "No security property changes, and the returned value, its variant and the control flow are identical whichever descriptor raised it; what is wrong is rendered text and documentation, text being observable behaviour even though no control flow differs. The cost falls on diagnosis, which is what the asker's reasoning identifies: a reader of the message looks for a taproot problem in an output that has none. There is no row in policy/severity.yaml above informational that a wording defect with no behavioural effect meets."
targets:
  - "COD-net-miniscript-descriptor-mr-scripts"
baseline: "R4"
task: "TASK-945786"
lease: "LSE-206770"
authors: [234955321]
created: "2026-12-22"
updated: "2026-12-22"
finder_confidence: 0.97
assumptions:
  - "A caller that reports the failure renders it through Display or through the variant's name; if it matches on the variant and writes its own text, the wrong wording never reaches anyone."
  - "The pinned integration test's panic message is taken at its word for that file. I did not build or run the suite."
prior_art: "GRV-114256, my own null result on this same pin today, recorded the same three lines while answering a different question about what a caller must retain; it did not ask whether tests or documents correct the wording, which is the part this finding settles. duplicate_check returns no duplicate, the nearest neighbour at 0.375. I also checked the target's context pack and the CON-prior-art nodes for an existing report on this wording and found none."
evidence: "Reading at the pinned commit of the thirteen pinned paths and, as supplementary evidence at that same commit, every other readable file of the repository: 98 files in all, each fetched and every cited blob recomputed here. The searches were for the variant name and for the message text. No code was built or run, and nothing was installed."
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "autopilot"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.11"
  subagents: []
summary: "Both script-code functions return the Tr error for an mr descriptor, and its doc comment, variant name and display text all say Tr. No test, document or example anywhere at the pin corrects it, and the pinned test says it has no Mr descriptors."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "463-491"
    symbol: "explicit_script and script_code, both arms raising the Tr error for Mr as well"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L463-L491"
  - pin: "PIN-R4-net-miniscript"
    path: "bitcoind-tests/tests/test_desc.rs"
    blob: "26b7cddebacd5f7949214baeada0baeba174959f"
    lines: "242-243"
    symbol: "the arm whose panic message states that the tests have no Mr descriptors"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/bitcoind-tests/tests/test_desc.rs#L242-L243"
evidence_receipts:
  - claim: "Both explicit_script and script_code match Descriptor::Tr(_) | Descriptor::Mr(_) in one arm and return the same Error::TrNoScriptCode, so the two descriptor kinds are indistinguishable from the error alone."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read at the pin, blob recomputed here. The arms are at lines 471 and 489 within the cited range."
  - claim: "Three separate places give that error Tr wording: the doc comment at line 493, the variant name TrNoScriptCode at 494, and the display text 'No script code for Tr descriptors' at 560. A fourth mention at 598 is the error-source arm and carries no words."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "These four lines are in src/lib.rs (blob 6f6218606b9c54b115c3d964f371de85ca2756bd), which is NOT among this pin's thirteen listed paths; read at the same commit with the blob recomputed here."
  - claim: "Among the 98 files searched at that commit, only src/descriptor/mod.rs and src/lib.rs contain the variant name or the message text; no test, document, example or changelog entry among them does."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "98 of 113 files, excluding two PDFs, a binary and data text files. Two literal searches cannot exclude a paraphrase or a test asserting on a substring, so this bounds where those strings appear rather than proving no correction exists."
  - claim: "The Error enum has no variant specific to mr descriptors, so no dedicated mr script-code error exists for these functions to return instead. Mr is of course present elsewhere, as Descriptor::Mr and DescriptorType::Mr."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Counted over the variant list in src/lib.rs, an unpinned path at the same commit."
  - claim: "The pinned integration test treats Mr as unexpected: its descriptor match ends with an arm for Mr that panics, its message reading that the tests have no Mr descriptors."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "The panic message is the test author's statement about that file, taken at its word. I did not run the suite, so I show that the arm treats Mr as unexpected, not that no mr descriptor could reach it by another path."
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-scripts"
    note: "The code node the question targets."
  - type: "cites"
    target: "GRV-114256"
    note: "My earlier null result on the same pin, which recorded these lines for a different question and did not examine whether tests or documents correct the wording."
---

# The script-code error names the wrong descriptor type for mr

## What the text says

In src/descriptor/mod.rs, lines 463 to 491, explicit_script, which returns the underlying script, and which
script_code, returns the scriptCode, handle
taproot and mr descriptors in one match arm and return the same error for both. Where that error is given
words, in src/lib.rs, all of them say taproot: the variant is named for Tr, and both its doc comment and its
display text read "No script code for Tr descriptors".

## The issue

A caller reporting this for an mr output prints a sentence naming a descriptor type the output does not have.
Of the 98 files I searched at this commit, only the one raising the error and the one defining it contain the
variant name or that sentence: no test, document or changelog among them. The Error enum has no mr-specific
variant to return instead, and the integration test treats mr as unexpected.

## Does it matter

The returned value and the control flow are identical whichever descriptor raised it; what differs from
correct is the rendered text, which is itself observable behaviour. The cost falls on diagnosis, as the
question says: a reader may be misdirected to a taproot problem in an output that has none.

## What would fix it

The least disruptive fix keeps the variant and makes its text and documentation descriptor-neutral, changing
no returned value. Both methods also document only taproot in their own # Errors sections and need the same
correction. A test building an mr descriptor and asserting on the rendered text would hold it.

## Words I introduce

**wording defect**: a fault only in text meant to be read, where the returned value and the control flow are
correct. I use no other coined term; the places below are three manifestations of one defect, not three
defects.

## Exactly where the words are

| place | line | what it says |
| --- | ---: | --- |
| doc comment on the variant | 493 | "No script code for Tr descriptors" |
| the variant's own name | 494 | `TrNoScriptCode` |
| the display arm | 560 | writes "No script code for Tr descriptors" |
| the error-source arm | 598 | no words; returns no source |
| explicit_script own # Errors | 462-463 | "If the descriptor is a taproot descriptor" |
| script_code own # Errors | 480-481 | "If the descriptor is a taproot descriptor" |

Their exposure differs and the draft should not blur it. The display arm is what an ordinary formatted error
shows. The variant name reaches a caller through derived Debug output and as part of the public API. The doc
comments are documentation: no formatting path prints them, so they mislead a reader of the API rather than
a user seeing a failure. The first four lines are in src/lib.rs, which is **not** one of this pin's thirteen
listed paths; I read it at the same commit and recomputed its blob. The last two are in mod.rs, which is
pinned, and I had missed them in my first draft.

## The scope of the absence claim

I state the absence over the whole repository at the pin, not merely the pinned subset, because the
question asks about tests and documents and only one of the thirteen pinned paths is either. Of the 113
files at that commit I read 98: every Rust, Markdown, shell and manifest file. I left out two PDFs, a
checked-in binary and the data text files. So the claim is exact for everything that could carry a prose
correction or a test, with the two PDFs as the one gap, and they are design documents on the compiler and
on taproot.

## Cross-check

gpt-6.3-astra agreed on the finding, the type and the severity, and corrected five things, all applied:

- It found the two methods' own # Errors sections, which also name only taproot. I verified them at the
  source and added them; they were missing from my first draft and they sit on a pinned path.
- My claim that "no variant in the crate begins with Mr" was false as written, since Descriptor::Mr and
  DescriptorType::Mr exist. I meant the Error enum, and now say so.
- "Nothing behavioural changes" was too broad: rendered text is observable behaviour, even where no control
  flow differs.
- My absence claim outran its evidence. Two literal searches over 98 of 113 files cannot exclude a
  paraphrase or a test asserting on a substring, so the claim now bounds where those strings appear.
- I had coined "carrier" and grouped three places of unequal exposure under it. The term is gone and the
  places are now distinguished.

It also named the least disruptive fix, which I had missed: keep the variant and make its text neutral.

## What I did not check

I did not build or run anything, so the test's statement about its own contents is taken at its word rather
than observed, and I have not confirmed that no mr descriptor reaches that arm by some other route. I did
not survey callers outside this repository to see how many render the message rather than matching on the
variant, so how often the wrong words actually reach a person is not something this record measures. I did
not examine the two PDFs.
