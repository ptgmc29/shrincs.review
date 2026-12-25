#!/bin/sh
# L10-m32r-muldi3-carry. Library: rbitcoin-org/libsecp521r1 @5576d1da62415864b2046e0e208ad63f89d95258 checked out at ../lib
L=$PWD/../lib/p521; S=$PWD/gcc-releases-gcc-13.3.0; G=$PWD/build-m32r/gcc   # absolute paths: zig dep files reject relative ../lib
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
# 1) m32r-elf cc1 from GCC 13.3.0: $S/configure --target=m32r-elf --enable-languages=c --without-headers --with-newlib --disable-multilib ...; make all-gcc
# 2) library asm (stub/ = declaration-only stdio.h/stdlib.h/string.h):
$G/xgcc -B$G -ffreestanding -std=c89 -O2 -G 0 $DEFS -Istub -I$L/include -I$L/src -I$L/../include -I$L/../src -S -o m32r_lib.s $L/src/secp521r1.c
$G/xgcc -B$G -ffreestanding -std=c89 -O2 -G 0 -fno-inline $DEFS -Istub -I$L/include -I$L/src -I$L/../include -I$L/../src -S -o m32r_lib-fno-inline.s $L/src/secp521r1.c
awk '/^[A-Za-z_][A-Za-z0-9_.]*:/{fn=$1; sub(":","",fn)} /\tbl __muldi3/{c[fn]++} END{for(k in c) print k, c[k]}' m32r_lib.s
# 3) libgcc __muldi3 as libgcc builds it for m32r (libgcc2.c L_muldi3 + generic longlong.h umul_ppmm), every multilib CPU:
for f in "" -m32rx -m32r2; do $G/xgcc -B$G -O2 -G 0 $f -I$S/include -S -o - m32r_muldi3_libgcc.c | grep -E 'cmpu|bnc'; done
# 4) model: same DImode products as __muldi3 libcalls on rv32ia (no M), linked with muldi3_model.c (same C, counting carry fall-throughs):
python3 -m ziglang cc -target riscv32-linux-musl -mcpu=generic_rv32+a -O2 $DEFS -I$L/include -I$L/src -I$L/../src -w \
  harness.c muldi3_model.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o h32
qemu-riscv32 ./h32 200
