#!/bin/sh
# usage: build_mb.sh SET [SQR]  -> mb_<mul|sqr>_<SET>.elf ; microblaze-elf gcc 14.2 / binutils 2.42 built from Ubuntu gcc-14-source, binutils-source
set -e
L=${L:-/home/claude/lib/p521/src}; S=$1; K=mul; X=""; [ -n "$2" ] && { K=sqr; X=-DSQR; }
CC="microblaze-elf-gcc -O2 -ffreestanding"   # default target flags = -mxl-soft-mul (MicroBlaze C_USE_HW_MUL=0)
$CC -I$L -DSET=$S $X -c harness.c -o h_$K$S.o
$CC -I$L -c femul_tu.c -o f.o
$CC -c muldi3.c -o md.o
microblaze-elf-gcc -c mulsi3.S -o ms.o
microblaze-elf-gcc -c start_mb.S -o st.o
$CC -c libc_stub.c -o lc.o
microblaze-elf-ld -Ttext=0x10000000 -e _start st.o h_$K$S.o f.o md.o ms.o lc.o -o mb_${K}_$S.elf
