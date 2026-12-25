#!/bin/sh
# Same probe as run.sh, but with general registers reserved (-ffixed-*) so that aarch64
# has about as few allocatable registers as x86-64 (FIX=mid) or i386 / Cortex-M0 (FIX=low).
cd /work
S=/work/src; B=/work/build
INCR="-I$S/p521/include -I$S/src -I$S/include"
MID="-ffixed-x9 -ffixed-x10 -ffixed-x11 -ffixed-x12 -ffixed-x13 -ffixed-x14 -ffixed-x15 -ffixed-x18 -ffixed-x20 -ffixed-x21 -ffixed-x22 -ffixed-x23 -ffixed-x24 -ffixed-x25 -ffixed-x26 -ffixed-x27 -ffixed-x28"
LOW="$MID -ffixed-x3 -ffixed-x4 -ffixed-x5 -ffixed-x6 -ffixed-x7"
for fix in ${FIXES:-mid low}; do
 F=$MID; [ $fix = low ] && F=$LOW
 for cc in ${CCS:-gcc clang}; do
  for o in -O1 -O2 -O3 -Os; do
   for v in ${VARIANTS:-pin mut ctl}; do
    P=$S/p521/src; [ $v = mut ] && P=$B/mut; X=""; [ $v = ctl ] && X="-DNO_NORM"
    out=$B/nsf_${fix}_${cc}_${o#-}_$v
    # only the field translation unit needs the restriction; compile the probe as one TU
    if $cc $o $F $X -std=gnu99 -DUSE_FORCE_WIDEMUL_INT64 -I$P $INCR harness/norm_stack.c -o $out 2>$out.err; then
      printf '%-3s %-5s %-3s %-3s ' $fix $cc $o $v; $out 16
    else echo "$fix $cc $o $v BUILD FAILED: $(grep -m1 error $out.err)"; fi
   done
  done
 done
done
