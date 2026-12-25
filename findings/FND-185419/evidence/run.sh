#!/bin/sh
# Builds and runs norm_stack.c against the pinned source (and a mutant without L67).
set -u
cd /work
S=/work/src
B=/work/build; mkdir -p $B
# Mutant tree: identical except line 67 (secp256k1_memclear_explicit(t, sizeof(t))) removed.
rm -rf $B/mut && cp -a $S/p521/src $B/mut
sed -n '67p' $B/mut/field_21x25_impl.h
sed -i '67d' $B/mut/field_21x25_impl.h
echo "mutant diff lines: $(diff $S/p521/src/field_21x25_impl.h $B/mut/field_21x25_impl.h | grep -c '^<')"
INCR="-I$S/p521/include -I$S/src -I$S/include"
for cc in gcc clang; do
  for o in -O0 -O1 -O2 -O3 -Os; do
    for v in pin mut; do
      P=$S/p521/src; [ $v = mut ] && P=$B/mut
      out=$B/ns_${cc}_${o#-}_$v
      if $cc $o -std=gnu99 -DUSE_FORCE_WIDEMUL_INT64 -I$P $INCR harness/norm_stack.c -o $out 2>$out.err; then
        printf '%-5s %-3s %-3s ' $cc $o $v; $out 16
      else
        echo "$cc $o $v BUILD FAILED"; head -5 $out.err
      fi
    done
  done
done
