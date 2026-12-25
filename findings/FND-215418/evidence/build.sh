#!/bin/sh
# L10-lm32-nomul-fe-mul. Library rbitcoin-org/libsecp521r1 @5576d1da62415864b2046e0e208ad63f89d95258 at $LIB (L=$LIB/p521).
# GCC 13.3.0 (git releases/gcc-13.3.0) at $GCC; cc1 for lm32-elf built from it:
#   ../gcc/configure --target=lm32-elf --enable-languages=c --disable-nls --without-headers --disable-multilib && make all-gcc
X="$B/gcc/xgcc -B$B/gcc/"
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
# 1) library, default lm32 multilib (no -mmultiply-enabled = Lattice 'Basic' LatticeMico32, no multiplier); lstub/ = decl-only stdio/stdlib/string
for O in -O2 -Os -O3; do $X $O -G 0 -std=c89 -ffreestanding $DEFS -Ilstub -I$L/include -I$L/src -I$L/../include -I$L/../src -w -S -o lib$O.s $L/src/secp521r1.c; done
# 2) helpers as libgcc builds them (-O2): libgcc2.c -DL_muldi3 (generic umul_ppmm) and config/lm32/_mulsi3.c (t-lm32 LIB2ADD)
$X -O2 -S -DIN_GCC -DCROSS_DIRECTORY_STRUCTURE -DIN_LIBGCC2 -DL_muldi3 -Dinhibit_libc -fbuilding-libgcc -fno-stack-protector -Istub -I$B/gcc -I$GCC/libgcc -I$GCC/gcc -I$GCC/include -o muldi3.s $GCC/libgcc/libgcc2.c
$X -O2 -S -I$GCC/libgcc -I$GCC/libgcc/config/lm32 -o mulsi3.s $GCC/libgcc/config/lm32/_mulsi3.c
#    control: same __muldi3 with -mmultiply-enabled
$X -O2 -mmultiply-enabled -S ...same flags... -o muldi3_mulenabled.s $GCC/libgcc/libgcc2.c
# 3) interpreter of the assembled helpers (checks every product), then the C cost model against it
python3 lm32interp.py muldi3.s mulsi3.s 20000 7 > interp.txt
gcc -O2 -o chk_model chk_model.c && ./chk_model < interp.txt
# 4) model: pinned library for rv32 without M (each int64 product a __muldi3 libcall, as on lm32 default multilib), linked with the counter
python3 -m ziglang cc -target riscv32-linux-musl -mcpu=generic_rv32+a -O2 $DEFS -I$L/include -I$L/src -I$L/../src -w \
  harness_fe.c lm32_helper_model.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o hfe && qemu-riscv32 ./hfe 40
# 5) control: same harness natively with real multiplies; PUBKEY_HASH must match step 4
gcc -O2 -DNO_OVERRIDE $DEFS -I$L/include -I$L/src -I$L/../src -w harness_fe.c lm32_helper_model.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o hnat && ./hnat 40 | grep -E 'HASH|CHECK'
