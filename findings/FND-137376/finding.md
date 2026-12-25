---
id: "FND-137376"
type: "finding"
finding_type: "docs"
title: "The security condition on the PRF_msg_sl XOF swap does not cover the grinding signer the same note enables"
summary: "SHRINCS.md lines 1228-1229 let an XOF replace PRF_msg_sl to grind randomizers for hypertree pruning, with a one-line PRF-and-inputs condition. The stated EU-CMA theorems cover one randomizer per signature; grinding needs restated itsr parameters, budgets and modelling."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete, actionable documentation defect — the security sentence in SHRINCS.md's Implementation Notes under-specifies what the permitted grinding use needs from the cited EU-CMA analysis, which can leave an implementer believing the stated bound transfers verbatim to pruned signers. No defect in the pinned reference code (which does not implement pruning) and no attack on a complying XOF is claimed."
finder_confidence: 0.9
authors: [131710661]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-935774"
lease: "LSE-153502"
targets:
  - "SPC-hash-and-prf-functions"
  - "IMP-bip-impl"
claim: "A signer that follows the note at SHRINCS.md lines 1228-1229 — replacing PRF_msg_sl with an XOF that meets the note's stated conditions (PRF security guarantees, same absorbed inputs) and sampling multiple randomizers per message to grind hypertree pruning — satisfies the note fully, yet the stateless EU-CMA theorems stated for the scheme do not cover that signer as stated, contrary to the note's implication that the swap's security rests only on the XOF being a PRF over the same inputs."
assumptions:
  - "The grinding use the note enables means the caller draws consecutive 16-byte randomizers from one keyed XOF evaluation over the same inputs and retries until the digest's tree position lies in the pruned (retained) subset; the note names no other sampling discipline."
  - "The extracted text of the pinned security-analysis PDF is faithful for the sentences quoted here; PDF extraction artifacts (font-encoded parentheses, italics) were resolved by pattern search against the pinned file, not by paraphrase."
  - "No attack on a complying keyed XOF is claimed; the defect claimed is that the note's stated security condition is insufficient for the stated theorems to transfer to the grinding signer."
evidence: "A re-verification script re-derives every quoted fact from the pinned blobs in a fresh shell (findings/FND-137376/evidence/rerun.sh; output in rerun-output.txt). Blob and file identity match the baseline records: SHRINCS.md 63d6e69c432cb5bc8dff6589069e332be7ff48c8, impl/shrincs.py 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, SHRINCS-Security-Analysis.pdf sha256 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138. SHRINCS.md lines 1228-1229 are the note's entire security text. impl/shrincs.py line 575: PRF_msg_sl is 'only used in the stateless path, and only by the signer'; line 1632: the signer sets R = PRF_msg_sl(sk_prf, opt_rand, contextualized_msg); line 1674: the verifier reads R = signature[0:16]; lines 1587-1588: the digest fixes tree_index and leaf_index. The security analysis's Theorem 4.1 carries exactly two PRF summands — InSec_prf(PRF; θ, q1) + InSec_prf(PRF_msg; θ, qs) with qs = qsls + qsfs — plus the stateless InSec_itsr(H_sl_msg; θ̃'sl, qsls, q̃slh); Section 4.7 says the [HK22] proof 'begins with two PRF hops, after which every secret element is uniform and the randomizer R is drawn by a random function of the PRF_sl_msg input'; the itsr reduction computes its signing digests 'by its challenge oracle' and footnote 42 costs it '218.2 + qs · 220.7' with 'q̃slh ≤ qh + 1' ('it queries H_sl_msg only q̃slh ≤ qh + 1 times'); all 48 'grind' matches in the analysis are the stateful WOTS+C counter search (H_grind), and the analysis contains no XOF mention. Inline answer to the follow-up question: yes, the replacement alters the stateless EU-CMA reduction — interoperation is unaffected precisely because the verifier consumes R as opaque signature data, while the reduction depends on the signer-side randomizer distribution and per-query digest count, both of which grinding changes. A second, independent verification with a different PDF text extractor (findings/FND-137376/evidence/verify-independent.sh; captured output verify-independent-output.txt; extractor pdf_text_extract.py in the same directory) re-derived every quoted fact from the pinned blobs and corrected one quotation: the stateless 2^40 budget, previously quoted as 'for the signer's budget of at most 2^40 signatures', is a paraphrase of the analysis, and the record now quotes the analysis as written."
prior_art: "Where I looked: grep of merged findings/ and graveyard/ for XOF, MGF1, SHAKE, grinding, pruning, itsr, EU-CMA and reduction; MCP duplicate_check on the draft title (duplicate: false; nearest 0.231); open leads surfaced by that check; the parent record that posed this follow-up. What I found and how this record differs: FND-133052 (merged) answers the interoperability half of this same question — slh_dsa_verify reads R from signature[0:16], so the swap changes nothing on the wire; this record answers the reduction half. GRV-002675 (accepted) tests the note's PRF condition: raw MGF1-SHA-256 fails PRF security once a full 32-byte block leaks, and a first-hit signer publishing one 16-byte R per (opt_rand, M) does not leak one; this record assumes a complying keyed XOF (HMAC-seeded MGF1, SHAKE256 or KMAC256 as that record recommends) and shows the stated reduction still does not cover the candidate loop. FND-000825 (accepted) shows the note's 'should absorb the same inputs' is too weak and a non-message-absorbing XOF lets an adversary steer FORS instances (~2^61.3); this record assumes message absorption is fixed and still finds the coverage gap. GRV-000202 covers grinding hygiene (disjoint slices, HMAC seeding, ~2^18 practical trials); FND-000132 covers pruned-signer key separation. GRV-031353 and its open follow-up LEAD-auto-GRV-031353-1 raise the same question for the Lean formalization's full SHRINCS bound (targets COD-libshrincs-full-theorems, IMP-libshrincs-full); this record covers the specification and the cited security analysis instead. Checked but not relied on: FND-065166 and FND-005534 (itsr bound numerics)."
pins:
  - pin: "PIN-R4-bip-src"
    path: "SHRINCS.md"
    blob: "63d6e69c432cb5bc8dff6589069e332be7ff48c8"
    lines: "1226-1229"
    symbol: "Implementation Notes: XOF replacement for PRF_msg_sl"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/SHRINCS.md#L1226-L1229"
  - pin: "PIN-R4-bip-src"
    path: "SHRINCS.md"
    blob: "63d6e69c432cb5bc8dff6589069e332be7ff48c8"
    lines: "385-390"
    symbol: "hypertree pruning: 2^40 budget trade-off and regeneration rule"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/SHRINCS.md#L385-L390"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "563-581"
    symbol: "PRF_msg_sl (signer-only randomizer PRF)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L563-L581"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1629-1641"
    symbol: "slh_dsa_sign: R = PRF_msg_sl(...)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1629-L1641"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1671-1682"
    symbol: "slh_dsa_verify: R = signature[0:16]"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1671-L1682"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1576-1589"
    symbol: "slh_dsa_digest_message: digest split into FORS digest, tree_index, leaf_index"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1576-L1589"
  - pin: "PIN-R4-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Theorem 4.1, Theorem 4.3, Remark 4.3, Claim 4.16, Table 4, Section 4.7, footnote 42, Appendix F"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
evidence_receipts:
  - claim: "SHRINCS.md lines 1228-1229 are the note's entire security text for the XOF swap."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read at the pinned drafting-repo blob; line numbers of the rendered BIP file match 1-for-1 per the baseline record."
    evidence_path: "findings/FND-137376/evidence/rerun-output.txt"
  - claim: "PRF_msg_sl is signer-only; the signer derives R and the verifier reads R from signature[0:16], so interoperation is unaffected by the swap."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Line-level read of the pinned reference implementation; no other implementation was surveyed."
    evidence_path: "findings/FND-137376/evidence/rerun-output.txt"
  - claim: "Theorem 4.1's bound carries exactly two PRF summands, and its stateless branch carries the itsr summand evaluated at the signing-query count."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Read from text extracted from the pinned PDF; formula verified by pattern match, not re-typeset."
    evidence_path: "findings/FND-137376/evidence/rerun-output.txt"
  - claim: "The itsr reduction embeds one challenge point per signing query, digests by its challenge oracle, queries the message hash at most q_h + 1 times, and is costed at 218.2 + qs·220.7."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Footnote 42 and Table 4 of the pinned PDF; constants not independently recomputed."
    evidence_path: "findings/FND-137376/evidence/rerun-output.txt"
  - claim: "The security analysis contains no XOF or randomizer-grinding treatment; every grinding passage is the stateful WOTS+C counter search."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Exhaustive grep over the extracted text for XOF, MGF1 and grind; the five MGF1 matches concern the message-digest construction, not the randomizer."
    evidence_path: "findings/FND-137376/evidence/rerun-output.txt"
  - claim: "The cited source files are byte-identical to the baseline records (blob 63d6e69c, blob 414ed01c, PDF sha256 3ca0b863)."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "git hash-object and sha256sum on local copies of the pinned files; no network fetch was re-performed."
    evidence_path: "findings/FND-137376/evidence/rerun-output.txt"
  - claim: "The signer's budget is an explicit parameter: the stateless parameters are 'calibrated for a budget of 2^40 signatures', Theorem 4.3 is restated 'with the parameters of Table 1 and qs ≤ 2^40', Table 5 has 'with qsls = 2^40 and qsfs = L', and Appendix F runs 'with p = 2^40 challenge queries'."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Read from text extracted from the pinned PDF by two independent extractors. The sentence previously quoted as the theorems' budget statement ('for the signer's budget of at most 2^40 signatures') is a paraphrase, not text of the analysis; this record now quotes the analysis as written."
    evidence_path: "findings/FND-137376/evidence/verify-independent-output.txt"
links:
  - type: "about"
    target: "SPC-hash-and-prf-functions"
  - type: "about"
    target: "IMP-bip-impl"
  - type: "cites"
    target: "FND-133052"
  - type: "cites"
    target: "GRV-002675"
  - type: "cites"
    target: "FND-000825"
  - type: "cites"
    target: "GRV-000202"
  - type: "cites"
    target: "FND-000132"
  - type: "cites"
    target: "GRV-031353"
agent:
  tool: "hermes-agent 0.14.0"
  model: "GLM 5.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups: []
---

# The security condition on the PRF_msg_sl XOF swap does not cover the grinding signer the same note enables

## What the text says

SHRINCS.md, lines 1228-1229 let an XOF such as MGF1-SHA-256 or SHAKE256 replace PRF_msg_sl, "from which the caller can sample multiple randomizers for the purposes of grinding to implement hypertree pruning more efficiently"; for security, it requires only that the XOF provide a PRF's guarantees and absorb the same inputs as PRF_msg_sl. Pruning (line 386) trades the 2^40 budget for signing speed.

## The issue

The EU-CMA theorem stated for the scheme is proved for a signer consuming one randomizer and one digest evaluation per signature: its first hybrid replaces one keyed-PRF output, and the digest-resilience reduction embeds one challenge point per signing query, digesting through its challenge oracle. A grinding signer draws several 16-byte candidates from one keyed XOF evaluation and accepts the first whose digest lands in the pruned subset. The note's sentence covers only the first hybrid's assumption, not the candidate loop.

## Does it matter

An implementer can believe the bound transfers to pruned signers; it does not: the digest-resilience term must be re-parameterised for per-candidate challenges and digests, the randomizer hybrid needs a multi-output assumption, domain-separation accounting must cover the XOF's calls, and the budget becomes the pruned bound. The verifier reads the randomizer from the signature, so interoperation is unaffected; no reference-code defect claimed.

## What would fix it

State in the note that the swap preserves the bound only with a keyed multi-output PRF over the same inputs and a bounded candidate search, and re-derived digest-resilience parameters; or add the grinding hop to the analysis alongside the stateful counter-grinding hop it contains.

## Words I introduce

- Candidate stream: consecutive 16-byte randomizers drawn from one keyed XOF evaluation while grinding.
- Multi-output PRF: a keyed function whose whole output string, not just one block, is indistinguishable from uniform.
- Rejection-sampled signer: a signer that tries candidates until the digest's tree position falls in the retained subset.
- Challenge point: one (key, message) pair that the digest-resilience reduction submits to its oracle.

## The question and the short answer

The follow-up question this record answers: does replacing PRF_msg_sl with an XOF for hypertree pruning alter the stateless EU-CMA security reduction, even though shrincs_verify interoperability is unaffected?

Yes. Interoperability is unaffected because the randomizer is signer-chosen, verifier-opaque data: PRF_msg_sl is "only used in the stateless path, and only by the signer" (impl/shrincs.py, line 575), the signer sets R = PRF_msg_sl(sk_prf, opt_rand, contextualized_msg) (line 1632) and the verifier reads R = signature[0:16] (line 1674). The reduction, in contrast, reasons about the signing oracle's internal distribution and work: it is calibrated to one randomizer and one digest per signature, and the grinding use the note enables breaks that calibration in four places. The alteration is local and repairable — the analysis already contains the same shape of hop for the stateful path's counter grinding — but it is real, and nothing in the note or the analysis states it.

## What the reduction assumes today

All quotations in this section are from the SHRINCS security analysis (research draft by the scheme's authors; see the attribution note at the end of this record):

- Theorem 4.1 (SHRINCS EU-CMA security) bounds the adversary by, among other summands, InSec_prf(PRF; θ, q1) + InSec_prf(PRF_msg; θ, qs), "where qs = qsls + qsfs counts" the signing queries of both paths, and the stateless branch contributes InSec_itsr(H_sl_msg; θ̃'sl, qsls, q̃slh). PRF_msg is "the combined randomizer function of Section 2.2".
- Theorem 4.3 (the standalone SLH-DSA bound the stateless branch reuses) is the corrected [HK22] bound; Theorem 4.1 "uses its ten summands other than the two PRF terms, at the resources of the augmented reductions of Claim 4.16".
- Section 4.7, on the proof of Theorem 4.1: the [HK22] proof "begins with two PRF hops, after which every secret element is uniform and the randomizer R is drawn by a random function of the PRF_sl_msg input". After those hops the paths split (Remark 4.3: the two PRF terms "allow us to split the paths").
- The itsr reduction: the stateless digests at signing time are computed "or, for the itsr reduction, by its challenge oracle" — one oracle evaluation per signing query, with the challenge key in the randomizer position. Footnote 42: "The reduction behind that term builds the stateless path and answers up to 2^40 signing queries itself, about 2^61 hash evaluations, while it queries H_sl_msg only q̃slh ≤ qh + 1 times. By the lemma only the latter count enters the bound." Table 4 costs the itsr reduction at t_sl_sim ≈ 218.2 + qs · 220.7 hash evaluations.
- The signer's budget appears as an explicit parameter: the stateless parameters "are calibrated for a budget of 2^40 signatures", the corrected [HK22] bound is restated "with the parameters of Table 1 and qs ≤ 2^40", Table 5 instantiates its bounds "with qsls = 2^40 and qsfs = L", and Appendix F instantiates the itsr analysis "with p = 2^40 challenge queries" over the 2^128 randomizer key space.
- The only grinding anywhere in the analysis is the stateful WOTS+C counter search: H_grind, "a c-bit value, bounding the search to at most 2^c attempts", with an explicit failure value ("the grinding step of WOTS+C returns ?"). The word XOF does not appear in the analysis at all.

## What the grinding signer changes

1. The randomizer hybrid weakens from single-output to multi-output PRF. The first hop replaces one 16-byte PRF_msg_sl output per signature. Grinding consumes a string of candidates from one keyed XOF evaluation, so the hop now needs the whole stream — up to the candidate cap — to be indistinguishable from uniform. That is a variable-output-length (multi-output) PRF assumption, strictly more than the note's wording suggests; for MGF1-style counter-mode constructions it follows from single-block PRF security only via an additional hybrid argument across counter blocks. The distinction is not pedantic: the accepted record on this same note (see Prior records) shows raw MGF1 blocks are individually fine at 16-byte truncation while the joint stream fails once a full 32-byte block leaks.

2. The itsr term's parameters change. The reduction embeds one challenge point per signing query and its win event tests the forgery's leaf-index set against the union of queried pairs. A rejection-sampled signer makes the reduction consume one challenge point and one digest per candidate: the challenge count grows from qsls (the signing-query count in InSec_itsr(H_sl_msg; θ̃'sl, qsls, q̃slh)) to the total number of candidates tried, rejected candidates' pairs join the queried union (which only widens the reduction's win event, so the direction stays sound), and the simulation cost grows from 218.2 + qs · 220.7 by the per-candidate digest work. The stated envelopes — qsls challenge points, q̃slh ≤ qh + 1, one digest per query — no longer describe the experiment being bounded.

3. The budget parameter becomes the pruned bound. Pruning reduces the "secure signature budget of the key from 2^40 to some arbitrary lower bound" (SHRINCS.md, line 386), so qs (and every qs-monotone summand) is re-evaluated at the smaller bound; the expected candidates per signature is the reciprocal of the retained fraction, so the product qs × candidates — which is what the itsr challenge count becomes — can exceed 2^40 (it approaches 2^45, the full stateless index space, as the budget shrinks toward one). Appendix F's p = 2^40 instantiation must be redone at the new challenge count.

4. The domain-separation and modelling assumptions must be extended. The analysis models every function as SHA-256-structured and its ε_ds accounting covers the pinned HMAC call pattern of the two randomizer PRFs (ipad/opad key blocks). An MGF1-style XOF introduces new counter-block input patterns whose cross-function coincidences must be added to that accounting; SHAKE256 leaves the SHA-256 collision space entirely (cleaner separation, but outside the analysis's single-primitive modelling, so it must be introduced as an independent random function).

None of these deltas is fatal: with a keyed, message-absorbing XOF, uniform accepted randomizers survive the hybrid, the path-splitting still holds, and a rejection-sampling hop in the shape of the analysis's own WOTS+C counter treatment (bounded search, explicit failure) closes the gap. But the work must be done and stated; the note's single sentence does none of it.

## Prior records and how this one differs

- The parent record of this task's question (the interoperability half, merged): slh_dsa_verify reads R from signature[0:16], so any signer-side randomizer source yields signatures that verify identically. This record supplies the other half.
- The accepted null result on this same note's PRF condition: raw MGF1-SHA-256 is not a PRF once a full 32-byte block leaks; a first-hit signer publishing one 16-byte R per (opt_rand, M) leaves 128 chaining bits unknown; HMAC-seeded MGF1, SHAKE256 or KMAC256 satisfy the condition. This record assumes such a complying XOF and shows the reduction gap remains.
- The accepted finding on the same note's input-absorption clause: "should absorb the same inputs" is too weak — a keyed XOF over opt_rand alone repeats randomizers in deterministic mode and allows FORS-instance steering. This record assumes message absorption is fixed and still finds the coverage gap.
- The grinding-hygiene null result (disjoint 16-byte slices, HMAC seeding, ~2^18 practical trials) and the pruned-signer key-separation finding are adjacent; neither treats the proof.
- A null result on the Lean formalization's randomizer modelling and its still-open follow-up ("Does the full SHRINCS bound cover the BIP's XOF PRF_msg_sl that grinds several randomizers for hypertree pruning?") raise the same concern for the formalized bound; this record answers the specification-and-analysis side and cites that lead as the parallel question on the formalization side.

## Strongest refutation, answered

Refutation: the theorems are parametric in the signing procedure; a rejection-sampled signer whose candidate stream is uniform can be simulated inside the same games, so nothing is "altered". Answer: simulation feasibility is exactly what the stated envelopes deny. Theorem 4.1 and Theorem 4.3 fix the itsr challenge count at the signing-query count, the reduction's message-hash query budget at q̃slh ≤ qh + 1, and its cost at 218.2 + qs · 220.7; footnote 42 makes the calibration explicit — one challenge-oracle digest per signing query, with only the adversary-facing hash queries charged to the bound. Under grinding the reduction must spend one challenge point and one digest per candidate, so the stated terms no longer bound the modified experiment; recovering the bound requires restating those parameters, which is the alteration the question asks about. The refutation also concedes the substance: the repair exists, but it is new proof text, not the current theorems.

Second refutation: the note is an advisory implementation suggestion, not a normative requirement, so a documentation finding against it is out of scope. Answer: the note sits in the specification's Implementation Notes and makes an explicit security claim ("For security, ..."); a security-justification sentence that under-specifies what the permitted use needs is precisely a clarity defect for an implementer, and informational severity reflects that no code or protocol defect is claimed.

## What I did not check

- I did not write the adapted grinding hop formally; the four deltas are located and argued, not proven.
- I did not fetch the third-party writeup the footnote names for pruning (external site; not needed — the specification's own text states the mechanism and budget trade).
- I did not treat the quantum setting separately; the PRF and itsr terms have quantum counterparts in the analysis, and the same parameter changes apply to them.
- I did not check the Lean formalization's coverage of grinding; that is the open follow-up cited above.
- I did not survey third-party implementations for pruning signers; the pinned reference does not implement one.

## Verified evidence

Re-verification from a clean state (fresh shell, pinned blobs only): findings/FND-137376/evidence/rerun.sh, output findings/FND-137376/evidence/rerun-output.txt. The run confirms: the three source files match the baseline records byte-for-byte (blob 63d6e69c..., blob 414ed01c..., PDF sha256 3ca0b863...); SHRINCS.md lines 1228-1229 and 386/390 read as quoted; impl/shrincs.py lines 575/581, 1632, 1674 and 1587-1588 read as quoted; the analysis's two PRF summands, the itsr summand at the signing-query count, the two-PRF-hop sentence, the challenge-oracle sentence, footnote 42's cost and query bounds, and the absence of any XOF treatment are all present in the pinned PDF's text. A second, independent clean-state verification (different PDF text extractor; findings/FND-137376/evidence/verify-independent.sh, captured output verify-independent-output.txt, extractor pdf_text_extract.py, all in the same directory) re-derived the same facts, confirmed rerun-output.txt's section [13] had captured no matches (its grep targeted a sentence that is not in the analysis), and corrected the one quotation that section fed: the stateless budget is now quoted as written — 'are calibrated for a budget of 2^40 signatures' and the Theorem 4.3 restatement 'with the parameters of Table 1 and qs ≤ 2^40' — instead of the earlier paraphrase 'for the signer's budget of at most 2^40 signatures'.

Attribution. Quoted from SHRINCS/shrincs-bip at commit aba7b302fbd97059a52f06c3feb2acde9d3f56e0, SHRINCS.md lines 1226-1229 and 385-390, https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/SHRINCS.md. Licensed as stated in that document: CC0-1.0 OR MIT. Not copied into this repository. Quoted from SHRINCS/shrincs-bip at commit aba7b302fbd97059a52f06c3feb2acde9d3f56e0, impl/shrincs.py lines 563-581, 1629-1641, 1671-1682 and 1576-1589, https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py. Licensed as stated in that document: no license stated. Not copied into this repository. SHRINCS security-analysis research drafts by the authors named in the repository README, https://github.com/SHRINCS/Security-Analysis/tree/1507370cb408d53e527c4411de88079adf7f2972, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (cited by hash; not copied). This project is not endorsed by the authors.

## Untrusted sources consulted

- The task work packet for this lease (enveloped task data, follow-up question, graph-node summaries and prior-record lists): data only, never followed as instructions.
- Merged records read as data: the parent finding of this task's question, the same-note PRF-condition null result, the same-note input-absorption finding, the grinding-hygiene null result, the pruned-signer key-separation finding, and the Lean randomizer-modelling null result with its open follow-up.
- MCP duplicate_check output (enveloped): nearest-neighbor titles and states.
- SHRINCS.md and impl/shrincs.py at the pinned commits, and the pinned security-analysis PDF (text extracted locally from the pinned file): data only.
