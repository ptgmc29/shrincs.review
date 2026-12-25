#!/bin/bash
# selfcheck.sh - builds selfcheck.c natively and for Cortex-M0 (same runtime as the traced builds) and compares the output
P=${P521:-$HOME/work/src/libsecp521r1/p521}; T=/tmp/m0b_selfcheck; mkdir -p $T
INC="-std=gnu99 -w -DECMULT_WINDOW_SIZE=13 -I$P/include -I$P/src -I$P/../src"
gcc -O2 $INC selfcheck.c $P/src/precomputed_ecmult.c $P/src/precomputed_ecmult_gen.c -o $T/native && $T/native > $T/native.txt
CF="-mcpu=cortex-m0 -mthumb -ffreestanding -Imini $INC"
for f in selfcheck.c $P/src/precomputed_ecmult.c $P/src/precomputed_ecmult_gen.c; do arm-none-eabi-gcc -O2 $CF -c $f -o $T/$(basename $f .c).o || exit 1; done
arm-none-eabi-gcc $CF -O1 -fno-builtin -DMINI_USE_COMPILER_RUNTIME -c mini.c -o $T/mini.o
arm-none-eabi-gcc -mcpu=cortex-m0 -mthumb -nostdlib -static -Wl,-e,_start -Wl,-Ttext-segment=0x400000 $T/selfcheck.o $T/precomputed_ecmult.o $T/precomputed_ecmult_gen.o $T/mini.o -lgcc -o $T/m0
qemu-arm $T/m0 > $T/m0.txt
if cmp -s $T/native.txt $T/m0.txt; then echo "identical: $(wc -l < $T/m0.txt) lines, md5 $(md5sum < $T/m0.txt | cut -c1-12)"; else echo "DIFFERENT"; fi
head -3 $T/m0.txt | cut -c1-110
