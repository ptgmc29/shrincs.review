#!/usr/bin/bash
# Clean-state reproduction run: every script re-run from a fresh shell,
# outputs captured verbatim into the evidence bundle.
set -e
cd /work/w8/task/work
E=/work/w8/task/evidence
mkdir -p "$E"
{
echo "=== fresh-state reproduction run, $(date -u) ==="
echo
echo "### s1_derive.py (stream, expansion, calibration, Euler gate, lifts)"
python3 s1_derive.py
echo
echo "### s2_ec_controls.py (arithmetic controls vs brute force)"
python3 s2_ec_controls.py
echo
echo "### s3_point_screens.py (point-level screens, deployed-order test)"
python3 s3_point_screens.py
echo
echo "### s4_bsgs.py selftest (BSGS vs brute-force ground truth)"
python3 s4_bsgs.py selftest
echo
echo "### s5b_controls.py (division-poly machinery vs brute force)"
python3 s5b_controls.py
echo
echo "### s6_cm.py (CM screens + Cornacchia census, with toy controls)"
python3 s6_cm.py
echo
echo "### s7_summary.py (cross-run consistency + trace constraints)"
python3 s7_summary.py
echo
echo "### s8_roots.py (torsion witness roots, cross-check vs earlier record)"
python3 s8_roots.py
echo
echo "=== end of fresh-state run, $(date -u) ==="
} > "$E/reproduction-run.txt" 2>&1
echo done
