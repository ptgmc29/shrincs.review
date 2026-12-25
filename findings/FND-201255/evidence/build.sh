#!/bin/sh
# L10-cris-umulsidi3-earlyout. Library: rbitcoin-org/libsecp521r1 @5576d1da62415864b2046e0e208ad63f89d95258 at $W/lib
W=/home/claude/w; L=$W/lib/p521; S=$W/gcc-releases-gcc-13.3.0; G=$W/b-cris/gcc
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
# 1) cris-elf cc1 from GCC 13.3.0 (codeload.github.com gcc-mirror/gcc tag releases/gcc-13.3.0):
#    $S/configure --target=cris-elf --enable-languages=c --disable-nls --without-headers --with-newlib --disable-multilib; make all-gcc
# 2) library asm per -march (stub/ = declaration-only stdio.h/stdlib.h/string.h); call sites of ___muldi3/___Mul per function:
for m in "" -march=v3 -march=v8 -march=v10; do t=${m#-march=}; t=${t:-v0}
  $G/xgcc -B$G -ffreestanding -std=c89 -O2 $m $DEFS -Istub -I$L/include -I$L/src -I$L/../include -I$L/../src -S -o cris_lib_$t.s $L/src/secp521r1.c; done
python3 sites.py cris_lib_v0.s cris_lib_v8.s cris_lib_v10.s
# 3) libgcc __muldi3 as built for CRIS (libgcc2.c L_muldi3 + longlong.h): calls ___umulsidi3 and ___Mul twice, no branch
for m in "" -march=v8 -march=v10; do $G/xgcc -B$G -O2 $m -I$S/include -S -o - cris_muldi3_libgcc.c; done
# 4) the two asm helpers (libgcc/config/cris/umulsidi3.S, mulsi3.S), preprocessed as libgcc builds them for v0 and v8,
#    run instruction by instruction (cris_sim.py, self-checked against exact products), path table, C cost check:
for v in 0 8; do for f in umulsidi3 mulsi3; do gcc -E -P -x assembler-with-cpp -D__CRIS_arch_version=$v $S/libgcc/config/cris/$f.S -o ${f}_v$v.s; done; done
python3 cris_sim.py; python3 paths.py; python3 check_cost.py
# 5) model: pinned library built for rv32ia (no M: same __muldi3/__mulsi3 libcall sites as step 2), each libcall charged
#    the exact CRIS v8 helper-instruction cost of its operands (model_helpers.c + cris_cost.c):
python3 -m ziglang cc -target riscv32-linux-musl -mcpu=generic_rv32+a -O2 $DEFS -I$L/include -I$L/src -I$L/../src -w \
  harness.c libwrap.c model_helpers.c cris_cost.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o h32
qemu-riscv32 ./h32 200
