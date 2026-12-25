#!/bin/sh
# L10-mcore-muldi3-carry. Library: rbitcoin-org/libsecp521r1 @5576d1da62415864b2046e0e208ad63f89d95258 at $W/lib
W=/home/claude/w; L=$W/lib/p521; S=$W/gcc-releases-gcc-13.3.0; G=$W/b-mcore/gcc
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
# 1) mcore-elf cc1 from GCC 13.3.0 (codeload.github.com gcc-mirror/gcc tag releases/gcc-13.3.0):
#    $S/configure --target=mcore-elf --enable-languages=c --disable-nls --without-headers --with-newlib --disable-multilib --disable-bootstrap; make all-gcc
# 2) library asm (stub/ = declaration-only stdio.h/stdlib.h/string.h), __muldi3 call sites per function (output.txt A):
for v in "" -fno-inline; do $G/xgcc -B$G -ffreestanding -std=c89 -O2 $v $DEFS -Istub -I$L/include -I$L/src -I$L/../include -I$L/../src -S -o mcore_lib$v.s $L/src/secp521r1.c
  awk '/^[A-Za-z_][A-Za-z0-9_.]*:/{fn=$1; sub(":","",fn)} /jbsr\t__muldi3/{c[fn]++} END{for(k in c) print k, c[k]}' mcore_lib$v.s; done
# 3) libgcc __muldi3 as libgcc builds it for mcore (libgcc2.c L_muldi3 + generic longlong.h umul_ppmm; t-mcore adds -O3), every CPU/endian flag and -O level (output.txt B):
for o in -O3 -O2 -O1 -Os; do for f in "" -m210 -m340 -mlittle-endian; do $G/xgcc -B$G $o $f -I$S/include -S -o - mcore_muldi3_libgcc.c | grep -E 'cmphs|jbt|jbf'; done; done
# 4) model (output.txt C): same int64 products as __muldi3 libcalls on rv32ia (no M), linked with muldi3_model.c (same helper C, counting the carry branch):
python3 -m ziglang cc -target riscv32-linux-musl -mcpu=generic_rv32+a -O2 $DEFS -I$L/include -I$L/src -I$L/../src -w \
  harness.c muldi3_model.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o h32
qemu-riscv32 ./h32 200
