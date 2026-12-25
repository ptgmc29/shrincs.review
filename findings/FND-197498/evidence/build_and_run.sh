#!/bin/sh
# Reproduce: libsecp521r1 @5576d1da (lib/), GCC 13 source (gcc/, releases/gcc-13 0bba35a), Musashi 313ebf1 (musashi/).
set -e
CC="m68k-linux-gnu-gcc -mcpu=68000 -O2 -ffreestanding -fno-pic -fno-stack-protector"   # Ubuntu gcc-m68k-linux-gnu 13.3.0
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"   # pin Makefile DEFS
L=../lib/p521; INC="-I$L/include -I$L/src -I../lib/src -I../lib/include"
cp ../gcc/include/longlong.h ../gcc/libgcc/config/m68k/lb1sf68.S .
$CC -c muldi3_68000.c -o muldi3.o
for f in mulsi3 modsi3 divsi3 udivsi3; do m68k-linux-gnu-gcc -mcpu=68000 -c -DL_$f lb1sf68.S -o $f.o; done
$CC -c stubs68k.c -o stubs.o; m68k-linux-gnu-gcc -mcpu=68000 -c vec.S -o vec.o
$CC $DEFS $INC -w -c harness68k.c -o h.o
$CC $DEFS $INC -w -c $L/src/precomputed_ecmult_gen.c -o pg.o; $CC $DEFS $INC -w -c $L/src/precomputed_ecmult.c -o pe.o
m68k-linux-gnu-ld -T link.ld vec.o h.o pg.o pe.o muldi3.o mulsi3.o stubs.o modsi3.o divsi3.o udivsi3.o -o h.elf
m68k-linux-gnu-objcopy -O binary h.elf h.bin
(cd ../musashi && patch -p0 m68k_in.c < ../ev/musashi_patch.diff && gcc -O2 -o m68kmake m68kmake.c && ./m68kmake . m68k_in.c && gcc -O2 -I. -o run68k ../ev/run68k.c m68kcpu.c m68kops.c m68kdasm.c softfloat/softfloat.c -w -lm)
../musashi/run68k h.bin   < t2.txt > o2.txt;  python3 verify.py o2.txt t2.txt    # 40 fe_mul + 20 fe_sqr, random
../musashi/run68k h.bin   < t3.txt > o3.txt;  python3 verify.py o3.txt t3.txt    # pubkey_create, scalar_mul, scalar_inverse
../musashi/run68k h.bin   < t4.txt > o4.txt;  python3 verify.py o4.txt t4.txt    # single-bit flips
../musashi/run68k h.bin 1 < t2.txt > o2_flat.txt   # control: multiplier forced constant-time
../musashi/run68k h.bin 1 < t3.txt > o3_flat.txt
