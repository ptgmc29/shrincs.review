#!/bin/bash
# m0build.sh <label> <src.c> <compiler-and-flags...> : build a path harness as Cortex-M0 (ARMv6-M, Thumb-1) code,
# linked against the toolchain's own libgcc for that processor, with mini as the only other runtime.
label=$1; SRC=$2; shift 2
P=${P521:-$HOME/work/src/libsecp521r1/p521}; T=/tmp/m0b_$label; mkdir -p $T
CPU=${CPU:-cortex-m0}
CF="-mcpu=$CPU -mthumb -ffreestanding -Imini -std=gnu99 -w -DECMULT_WINDOW_SIZE=13 -I$P/include -I$P/src -I$P/../src"
for f in $SRC $P/src/precomputed_ecmult.c $P/src/precomputed_ecmult_gen.c; do "$@" $CF -c $f -o $T/$(basename $f .c).o || exit 1; done
arm-none-eabi-gcc -mcpu=$CPU -mthumb -ffreestanding -Imini -std=gnu99 -w -O1 -fno-builtin -DMINI_USE_COMPILER_RUNTIME -c mini.c -o $T/mini.o || exit 1
arm-none-eabi-gcc -mcpu=$CPU -mthumb -nostdlib -static -Wl,-e,_start -Wl,-Ttext-segment=0x400000 $T/$(basename $SRC .c).o $T/precomputed_ecmult.o $T/precomputed_ecmult_gen.o $T/mini.o -lgcc -o m0_$label || exit 1
echo built m0_$label
