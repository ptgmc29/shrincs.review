#!/bin/sh
# Build (Ubuntu 24.04, gcc-14-sparc64-linux-gnu 14.2, qemu-user). S = libsecp521r1 @5576d1da/p521. G = gcc 14.2 sources (libgcc/config/sparc/lb1spc.S, include/longlong.h).
# fake/gnu/stubs-32.h is an empty file (only needed because the 32-bit glibc headers are not installed; no glibc code is linked).
CC="sparc64-linux-gnu-gcc-14 -m32 -mcpu=v7 -isystem fake"
FL="-std=c89 -Wno-long-long -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ -I$S/include -I$S/src -I$S/../src"
# 1. static view: the library TU exactly as the Makefile builds it
$CC -O2 $FL -S $S/src/secp521r1.c -o v7.s
# 2. runnable harness: same TU + entry points; libgcc's own __muldi3 (libgcc2.c) and .umul (lb1spc.S, counters added)
$CC -O2 $FL -U_FORTIFY_SOURCE -fno-stack-protector -fno-pic -c harness.c
$CC -O2 -ffreestanding -fno-builtin -fno-pic -c libc_stub.c; $CC -O2 -fno-pic -ffreestanding -c main_attr.c
cp $G/include/longlong.h .; $CC -O2 -fno-pic -I. -c muldi3_attr.c
$CC -c umul_count.S; $CC -c start2.S
for f in precomputed_ecmult precomputed_ecmult_gen; do $CC -O2 $FL -fno-pic -c $S/src/$f.c; done
$CC -DL_divsi3 -c $G/libgcc/config/sparc/lb1spc.S -o divsi3.o; $CC -DL_modsi3 -c $G/libgcc/config/sparc/lb1spc.S -o modsi3.o
sparc64-linux-gnu-ld -m elf32_sparc -static -nostdlib -e _start -Ttext=0x200000 start2.o main_attr.o harness.o libc_stub.o muldi3_attr.o umul_count.o divsi3.o modsi3.o precomputed_ecmult.o precomputed_ecmult_gen.o -o m3.elf
python3 run_ecmult_gen.py
