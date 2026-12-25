#!/bin/sh
# L10-cris-umulsidi3-fe-mul. Library rbitcoin-org/libsecp521r1 @5576d1da62415864b2046e0e208ad63f89d95258 at $W/lib.
# GCC 13.3.0 source (codeload.github.com gcc-mirror/gcc tag releases/gcc-13.3.0) at $S; cris-elf cc1 built from it:
#   $S/configure --target=cris-elf --enable-languages=c --disable-nls --without-headers --with-newlib --disable-multilib --disable-bootstrap; make all-gcc
# Model: qemu-user (Ubuntu 24.04) + pip ziglang 0.17.1 (clang) for rv32ia without M.
W=/home/claude/w; L=$W/lib/p521; S=$W/gcc-releases-gcc-13.3.0; G=$W/b-cris/gcc
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
# stub/ = the three declaration-only headers in stubs.txt
# 1) library asm per -march and -O level; ___muldi3 call sites in the two field kernels (v10 has a multiplier: control)
for m in "" -march=v3 -march=v8 -march=v10; do t=${m#-march=}; t=${t:-v0}; for O in -O2 -Os; do
  $G/xgcc -B$G -ffreestanding -std=c89 $O $m $DEFS -Istub -I$L/include -I$L/src -I$L/../include -I$L/../src -w -S -o cris_lib_${t}$O.s $L/src/secp521r1.c; done; done
python3 sites.py cris_lib_v0-O2.s cris_lib_v0-Os.s cris_lib_v3-O2.s cris_lib_v8-O2.s cris_lib_v8-Os.s cris_lib_v10-O2.s cris_lib_v10-Os.s
# operand order: fe_mul_inner_v8_head.s (r12 = [r7+] walks a[], r10 = [r8] walks b[] backwards, r11 = r13 = 0, Jsr $r4 = ___muldi3)
# 2) libgcc __muldi3 as built for CRIS (libgcc2.c L_muldi3 + longlong.h): ___umulsidi3 + 2x ___Mul, no branch
for m in "" -march=v8; do $G/xgcc -B$G -O2 $m -I$S/include -S -o - cris_muldi3_libgcc.c; done
# 3) the asm helpers libgcc/config/cris/umulsidi3.S and mulsi3.S, preprocessed as libgcc builds them, run by cris_sim.py
for v in 0 8; do for f in umulsidi3 mulsi3; do gcc -E -P -x assembler-with-cpp -D__CRIS_arch_version=$v $S/libgcc/config/cris/$f.S -o ${f}_v$v.s; done; done
python3 cris_sim.py; python3 paths.py; python3 check_cost.py
# 4) model: pinned library for rv32 without M (every int64 product a __muldi3 libcall, as on CRIS < v10), each call charged
#    the exact CRIS v8 helper-instruction cost of its operands (cris_fe_model.c + cris_cost.c), both operand orders
python3 -m ziglang cc -target riscv32-linux-musl -mcpu=generic_rv32+a -O2 $DEFS -I$L/include -I$L/src -I$L/../src -w \
  harness_fe.c cris_fe_model.c cris_cost.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o hfe
qemu-riscv32 ./hfe 40
# 5) which libcalls ecmult_gen makes: all __muldi3 are 32x32 limb products (field kernels)
python3 -m ziglang cc -target riscv32-linux-musl -mcpu=generic_rv32+a -O2 $DEFS -I$L/include -I$L/src -I$L/../src -w site_chk.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o site_chk && qemu-riscv32 ./site_chk
# 6) correctness control: same harness natively with real multiplies; PUBKEY_HASH must match step 4
gcc -O2 -DNO_OVERRIDE $DEFS -I$L/include -I$L/src -I$L/../src -w harness_fe.c cris_fe_model.c cris_cost.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o hnat && ./hnat 40 | grep -E 'HASH|CHECK'
