#!/bin/sh
# Clean-state re-verification of every source fact relied on by FND-137376.
# Inputs are the pinned blobs themselves; nothing else is consulted.
# Note: the PDF text extraction renders "(" as 050, ")" as 051, "<=" as 024,
# "." as 001 and loses superscripts ("2^40" appears as "240"); the paper
# patterns below are written against that rendering.
set -e
cd "$(dirname "$0")/../../../.."   # /work/w4/task
echo "== [1] blob and file hashes vs baseline pins"
echo "SHRINCS.md.R4  git blob : $(git hash-object SHRINCS.md.R4)   (expect 63d6e69c432cb5bc8dff6589069e332be7ff48c8, PIN-R4-bip-src)"
echo "shrincs.py.R4  git blob : $(git hash-object shrincs.py.R4)   (expect 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, PIN-R4-bip-impl)"
echo "SA pdf sha256           : $(sha256sum SHRINCS-Security-Analysis.pdf | cut -d' ' -f1)   (expect 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138, PIN-R4-sa)"
echo
echo "== [2] SHRINCS.md, lines 1228-1229: the XOF-replacement note (entire security text)"
sed -n '1228,1229p' SHRINCS.md.R4
echo
echo "== [3] SHRINCS.md, lines 386 and 390: hypertree pruning budget and regeneration rule"
sed -n '386p;390p' SHRINCS.md.R4
echo
echo "== [4] impl/shrincs.py L102-103, L140: tree-index size constants"
sed -n '102,103p;140p' shrincs.py.R4
echo
echo "== [5] impl/shrincs.py L575 and L581: PRF_msg_sl is signer-only"
sed -n '575p;581p' shrincs.py.R4
echo
echo "== [6] impl/shrincs.py L1632 and L1674: signer derives R, verifier reads R from the signature"
sed -n '1632p' shrincs.py.R4
sed -n '1674p' shrincs.py.R4
echo
echo "== [7] impl/shrincs.py L1579, L1587-1588: digest determines FORS digest, tree_index, leaf_index"
sed -n '1579p;1587,1588p' shrincs.py.R4
echo
echo "== [8] Security analysis, Theorem 4.1: the two PRF summands and the stateless itsr summand"
grep -ao "InSecprf050PRF;030;q1051+InSecprf050PRFmsg;030;q.\{0,30\}" sec_analysis.txt | sort | uniq -c
grep -ao "InSecitsr050Hslmsg;~03000sl;qsls;~qslh051.\{0,20\}" sec_analysis.txt | sort | uniq -c
echo
echo "== [9] Security analysis, Section 4.7: two PRF hops; ten summands other than the two PRF terms"
grep -ao "twoPRFhops,afterwhicheverysecretelementisuniformandtherandomizerRisdrawnbyarandomfunctiono.\{0,20\}" sec_analysis.txt | head -1
grep -ao "tensummandsotherthanthetwoPRFterms,attheresourcesoftheaugmentedreductio.\{0,10\}" sec_analysis.txt | head -1
echo
echo "== [10] Security analysis: the itsr reduction digests by its challenge oracle"
grep -ao "or,fortheitsrreduction,byitschallengeoracle;thestatefulpathneverevaluatesHslmsg" sec_analysis.txt | head -1
echo
echo "== [11] Security analysis: every 'grind' occurrence belongs to the stateful WOTS+C counter (H_grind)"
grep -ao "grinding[^.]\{0,60\}" sec_analysis.txt | sort | uniq -c | sort -rn | head -8
echo "XOF mentions in the security analysis: $(grep -ac "XOF" sec_analysis.txt || true)"
echo "MGF1 mentions (all concern the message-digest construction, none the randomizer): $(grep -ac "MGF1" sec_analysis.txt || true)"
grep -ao "MGF1asusedinthescheme\|MGF1:sinceonlyoneoutputblockisneeded,HslmsgcoincideswithMGF1-SHA.\{0,20\}" sec_analysis.txt | head -2
echo
echo "== [12] Security analysis, Table 4 / footnote 42: itsr reduction cost and message-hash query bound"
grep -ao "218:2+qs001220:7;~qslh024qh+1" sec_analysis.txt | head -1
grep -ao "answersupto240signingqueriesitself,about261hashevaluations,whileitqueriesHslmsgonly~qslh024qh+1times.Bythelemmaonlythelattercountentersthebound" sec_analysis.txt | head -1
echo
echo "== [13] Security analysis: signer budget 2^40 as the theorems' parameter; Appendix F itsr challenges"
# [13] corrected 2026-12-20 after an independent verification (see
# verify-independent-output.txt): the phrase originally grepped here,
# "forthesigner'sbudgetofatmost240signatures", is a paraphrase, not a sentence
# of the analysis, and the '=' guess "002" matched nothing either. The budget
# is now grepped by glyph-safe substrings: the Section 2 calibration sentence
# and the Appendix F challenge-query phrase (digits and letters only).
grep -ao "calibratedforabudgetof240signatures\|240signingqueries\|240challengequeries" sec_analysis.txt | sort | uniq -c | head -6
