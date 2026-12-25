#!/bin/sh
L=../lib/p521   # libsecp521r1 checkout at 5576d1da
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
# 1) lm32-elf cc1 from GCC 13.3.0 (releases/gcc-13.3.0): configure --target=lm32-elf --enable-languages=c --without-headers; make all-gcc
# 2) lm32 asm of the pinned library (multiplier multilib flags), stub libc headers only for declarations:
#    xgcc -B$G -ffreestanding -std=c89 -O2 -G 0 -mmultiply-enabled -mbarrel-shift-enabled -msign-extend-enabled -mdivide-enabled \
#         $DEFS -Iinclude -Isrc -I../include -I../src -S src/secp521r1.c        (also with -fno-inline)
# 3) libgcc __muldi3 for the same multilib: xgcc -B$G -O2 -G 0 -msign-extend-enabled -mmultiply-enabled -S lm32_muldi3_libgcc.c
#    (libgcc2.c L_muldi3 + include/longlong.h generic umul_ppmm; lm32 has no umul_ppmm and t-lm32 adds no __muldi3)
# 4) model run: pinned code built for rv32ia (no M: the same DImode products become __muldi3 libcalls, same sites), linked
#    with lm32_muldi3_model.c (the same C, counting carry fall-throughs), run under qemu-riscv32:
python3 -m ziglang cc -target riscv32-linux-musl -mcpu=generic_rv32+a -O2 $DEFS -I$L/include -I$L/src -I$L/../src -w \
  harness.c lm32_muldi3_model.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o h32
qemu-riscv32 ./h32 200
