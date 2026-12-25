#!/bin/sh
# Emits assembly of wrap_normalize for several targets; reports frame size, spill/reload comments,
# and whether the 84-byte clear of t is present. Pinned source and mutant (L67 removed).
cd /work
S=/work/src; B=/work/build
INCR="-I$S/p521/include -I$S/src -I$S/include"
for tgt in ${TARGETS:-x86_64-linux-gnu i386-linux-gnu armv7a-linux-gnueabihf thumbv6m-none-eabi aarch64-linux-gnu}; do
 for o in -O1 -O2 -O3 -Os; do
  for v in pin mut; do
   P=$S/p521/src; [ $v = mut ] && P=$B/mut
   f=$B/asm_${tgt}_${o#-}_$v.s
   if clang --target=$tgt $o -std=gnu99 -DUSE_FORCE_WIDEMUL_INT64 -nostdlibinc -isystem /work/harness/shim -I$P $INCR -S -fno-asynchronous-unwind-tables harness/wrap.c -o $f 2>$f.err; then
     body=$(awk '/^wrap_normalize:/{p=1} p{print} p&&/\.size\twrap_normalize|^\.Lfunc_end/{exit}' $f)
     sp=$(echo "$body" | grep -c "Spill")
     rl=$(echo "$body" | grep -c "Reload")
     ms=$(echo "$body" | grep -c -E "memset|__aeabi_memclr|__aeabi_memset")
     zs=$(echo "$body" | grep -c -E "(movl|movq|movaps|movups)\s+(\\\$0|%xmm[0-9]+), .*\(%[er]sp\)|xorps|vxorps|str\s+r[0-9]+, \[sp|stp\s+xzr|stp\s+q[0-9]+|stur\s+xzr|str\s+xzr|stm" )
     printf '%-24s %-3s %-3s spills=%-3s reloads=%-3s memset_calls=%-2s zero_or_stack_stores=%s\n' $tgt $o $v $sp $rl $ms $zs
   else echo "$tgt $o $v FAILED: $(head -1 $f.err)"; fi
  done
 done
done
