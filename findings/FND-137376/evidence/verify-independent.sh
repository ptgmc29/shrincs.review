#!/bin/sh
# Independent clean-state re-verification of FND-137376, second pass (2026-12-20).
# Run by a different agent session with its own PDF text extractor
# (pdf_text_extract.py, same directory). Nothing from the first pass
# (rerun.sh / rerun-output.txt) is used or needed. Own throwaway analysis
# script over public pinned data.
#
# Layout: this script cds four levels up from its own path, landing in the
# task working directory that holds the pinned blobs (SHRINCS.md.R4,
# shrincs.py.R4, SHRINCS-Security-Analysis.pdf), mirroring rerun.sh.
#
# Rendering note: pdf_text_extract.py emits compact word runs without spaces
# and loses superscripts ("2^40" prints as "240"); the math glyph for "<="
# prints as U+0014. Patterns below are written for that rendering.
set -e
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR/../../../.."

echo "== [1] blob and file hashes (baseline identity)"
echo "SHRINCS.md.R4 git blob: $(git hash-object SHRINCS.md.R4)"
echo "  expect 63d6e69c432cb5bc8dff6589069e332be7ff48c8 (PIN-R4-bip-src)"
echo "shrincs.py.R4 git blob: $(git hash-object shrincs.py.R4)"
echo "  expect 414ed01cf03ab909cc4c3e1e248b890a33d9b04b (PIN-R4-bip-impl)"
echo "SHRINCS-Security-Analysis.pdf sha256: $(sha256sum SHRINCS-Security-Analysis.pdf | cut -d' ' -f1)"
echo "  expect 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138 (PIN-R4-sa)"
echo
echo "== [2] SHRINCS.md: the XOF note (lines 1228-1229) and the pruning budget lines (386, 390)"
sed -n '1228,1229p;386p;390p' SHRINCS.md.R4
echo
echo "== [3] impl/shrincs.py: PRF_msg_sl scope (575, 581), signer (1632), verifier (1674), digest indexes (1587-1588)"
sed -n '575p;581p;1632p;1674p;1587,1588p' shrincs.py.R4
echo
echo "== [4] extract the pinned PDF with the independent extractor"
python3 "$SCRIPT_DIR/pdf_text_extract.py" SHRINCS-Security-Analysis.pdf
echo

python3 - <<'PYEOF'
import re
txt = open('sec_analysis_full.txt').read()

def count(pat, label, expect=None, flags=0):
    ms = list(re.finditer(pat, txt, flags))
    verdict = '' if expect is None else (' [as expected]' if len(ms) == expect else f' [UNEXPECTED, expected {expect}]')
    print(f"  {label}: {len(ms)} match(es){verdict}")
    return ms

print("== [5] PRF summands: Theorem 4.1 has PRF + PRF_msg; Theorem 4.3 has PRF + PRF_sl_msg; qs = qsls + qsfs")
count(r'InSecprf\(', 'total InSec_prf( terms in the analysis')
count(r'InSecprf\(PRF;', 'of the form InSec_prf(PRF; ...) (the key PRF)')
count(r'InSecprf\(PRFmsg;', 'of the form InSec_prf(PRF_msg; ...) (Theorem 4.1 randomizer term)')
count(r'InSecprf\(PRFslmsg;', 'of the form InSec_prf(PRF_sl_msg; ...) (Theorem 4.3 stateless randomizer term)', expect=2)
count(r'InSecprf\(PRF;.{0,8}q1\)\+InSecprf\(PRFmsg;.{0,8}qs\)', "Theorem 4.1's pair InSec_prf(PRF; .., q1) + InSec_prf(PRF_msg; .., qs)", expect=5)
count(r'InSecprf\(PRF;.{0,8}q1.{0,6}InSecprf\(PRFslmsg;', "Theorem 4.3's pair InSec_prf(PRF; .., q1) + InSec_prf(PRF_sl_msg; .., qs)", expect=2)
count(r'qs=qsls\+qsfs', 'qs = qsls + qsfs', expect=2)
print()
print("== [6] Section 4.7 proof structure and the split of the paths")
count(r'twoPRFhops,afterwhicheverysecretelementisuniformandtherandomizerRisdrawnbyarandomfunctionof', 'the two-PRF-hops sentence', expect=1)
count(r'allowusto.{0,3}splitthepaths', "Remark 4.3 'allow us to split the paths'", expect=1)
count(r'tensummandsotherthanthetwoPRFterms,attheresourcesoftheaugmentedreductionsofClaim4\.16', "Theorem 4.1 'uses its ten summands other than the two PRF terms, at the resources of the augmented reductions of Claim 4.16'", expect=1)
print()
print("== [7] the itsr reduction: digest source, cost and query budget")
count(r'InSecitsr\(Hslmsg;.{0,16}qsls', 'InSec_itsr(H_sl_msg; ..., qsls, ...) at the signing-query count', expect=4)
count(r'or,fortheitsrreduction,byitschallengeoracle', "digests computed 'by its challenge oracle'", expect=1)
count(r'answersupto240signingqueriesitself,about261hashevaluations,whileitqueriesHslmsgonly', 'footnote 42 sentence', expect=1)
count(r'tslsim.{0,3}218\.2\+qs.{0,4}220\.7', 'Table 4 cost of the itsr reduction (t_sl_sim <= 2^18.2 + qs*2^20.7)', expect=1)
print
print("== [8] the signer's budget as an explicit parameter (corrected quotations)")
count(r'calibratedforabudgetof240signatures', "'are calibrated for a budget of 2^40 signatures' (Section 2)", expect=1)
ms = count(r'withtheparametersofTable1andqs.{0,2}240', "Theorem 4.3 restated 'with the parameters of Table 1 and qs <= 2^40'")
for m in ms[:1]:
    shown = re.sub(r'[\x00-\x1f]', lambda c: f'<U+{ord(c.group(0)):04X}>', txt[max(0, m.start()-90):m.end()+10])
    print(f"    ...{shown}...")
count(r'withqsls=240andqsfs=L', "Table 5 'with qsls = 2^40 and qsfs = L'", expect=2)
count(r'240challengequeriesand.{0,14}2128', "Appendix F 'with p = 2^40 challenge queries' over the 2^128 key space", expect=1)
count(r'qs\u0014240', 'the glyph form qs U+0014 240 (qs <= 2^40)', expect=1)
print()
print("== [9] correction check: the sentence originally quoted as the theorems' budget statement")
count(r"forthesigner[\u2019']?sbudgetofatmost240signatures", "'for the signer's budget of at most 2^40 signatures'", expect=0)
print("  (expected 0: that wording is a paraphrase, not a sentence of the analysis;")
print("   rerun-output.txt's section [13] had captured no matches for the same reason;")
print("   the record was corrected to quote the analysis as written, see [8])")
print
print("== [10] exhaustive checks: XOF, grinding, MGF1")
count(r'XOF', 'case-sensitive occurrences of XOF', expect=0)
gms = count(r'grind', "occurrences of the grind stem (case-insensitive)", flags=re.I)
kw = re.compile(r'Hgrind|WOTS|stateful|counte|tweak|GRIND|qg|budget', re.I)
tagged = [m for m in gms if kw.search(txt[max(0, m.start()-90):m.end()+90])]
print(f"  of those, {len(tagged)} carry a WOTS+C / H_grind / grinding-budget marker in context")
for m in gms:
    if m not in tagged:
        s = max(0, m.start()-70)
        print(f"    UNMARKED: ...{txt[s:m.end()+70]}...".replace(chr(10), ' '))
mms = count(r'MGF1', 'occurrences of MGF1')
dig = re.compile(r'digest|Hslmsg|Hsfmsg|Hmsg|Appendix|appendices|HMAC|SHA|block|counter|FIPS|compatibility|Hash|mask|octet|seed|opad|ipad|K0')
for m in mms:
    ctx = re.sub(r'[\x00-\x1f]', lambda c: f'<U+{ord(c.group(0)):04X}>', txt[max(0, m.start()-70):m.end()+70])
    tag = 'digest/appendix' if dig.search(ctx) else 'RANDOMIZER-RELATED?'
    print(f"    [{tag}] ...{ctx}...")
PYEOF
