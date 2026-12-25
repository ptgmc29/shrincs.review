#!/bin/sh
# L10-arc-nompy-fe-mul. Library rbitcoin-org/libsecp521r1 @5576d1da62415864b2046e0e208ad63f89d95258 at $LIB;
# GCC 13.3.0 libgcc/config/arc/lib1funcs.S (blob 6433d33a) + ieee-754/arc-ieee-754.h at $S (raw.githubusercontent.com gcc-mirror/gcc releases/gcc-13.3.0).
# Toolchain: Ubuntu 24.04 gcc-13-arc-linux-gnu 13.3.0-6ubuntu2~24.04 + binutils-arc-linux-gnu; qemu-user; pip ziglang (clang) for the rv32 model.
L=$LIB/p521
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
# stub/ = the three declaration-only headers in stubs.txt (stdio.h, stdlib.h, string.h)
# 1) library per no-MPY CPU: __muldi3 call sites in the field kernels (em4_dmips has MPY: control)
for cpu in em em4 arc600 arc601 em4_dmips; do
  arc-linux-gnu-gcc-13 -mcpu=$cpu -ffreestanding -std=c89 -O2 $DEFS -Istub -I$L/include -I$L/src -I$L/../include -I$L/../src -w -S -o lib_$cpu.s $L/src/secp521r1.c
  awk '/^[A-Za-z_][A-Za-z0-9_.]*:/{fn=$1} /bl(\.d)?[ \t]+@?__muldi3/{c[fn]++} END{for(k in c) if(k ~ /fe_(mul|sqr)_inner/) printf "%s %d  ", k, c[k]}' lib_$cpu.s; echo " <- $cpu"
done
# operand order: fe_mul_inner_em4_head.s ('ld.a r0,[r23,4]' walks a[], 'ld.a r2,[r17,-4]' walks b[], r1=r3=0)
# 2) helpers per -mcpu, as t-arc LIB1ASMFUNCS (_mulsi3 _umulsidi3 _muldi3) builds them
for cpu in em em4 arc600 arc601; do for f in mulsi3 umulsidi3 muldi3; do
  arc-linux-gnu-gcc-13 -mcpu=$cpu -O2 -c -x assembler-with-cpp -DL_$f -I$S -o h_${cpu}_$f.o $S/lib1funcs.S
  arc-linux-gnu-objdump -d --no-show-raw-insn h_${cpu}_$f.o | sed 1,6d > h_${cpu}_$f.dis; done; done
for f in mulsi3 umulsidi3 muldi3; do for cpu in em arc601 arc600; do cmp -s h_em4_$f.dis h_${cpu}_$f.dis && echo "$f $cpu == em4" || echo "$f $cpu differs"; done; done
# 3) interpreter of the assembled em4 helpers (checks every product), then the C counter against it
python3 arcinterp.py h_em4_muldi3.dis h_em4_umulsidi3.dis h_em4_mulsi3.dis 20000 7 > interp_em4.txt
gcc -O2 -o chk_model chk_model.c && ./chk_model < interp_em4.txt
# 4) model: pinned library for rv32 without M (each int64 product a __muldi3 libcall, as on ARC no-MPY), linked with the em4 counter
python3 -m ziglang cc -target riscv32-linux-musl -mcpu=generic_rv32+a -O2 $DEFS -I$L/include -I$L/src -I$L/../src -w \
  harness_fe.c arc_helper_model.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o hfe
qemu-riscv32 ./hfe 40
# 5) correctness control: same harness natively with real multiplies, PUBKEY_HASH must match
gcc -O2 -DNO_OVERRIDE $DEFS -I$L/include -I$L/src -I$L/../src -w harness_fe.c arc_helper_model.c $L/src/precomputed_ecmult_gen.c $L/src/precomputed_ecmult.c -o hnat && ./hnat 40 | grep -E 'HASH|CHECK'
