#!/bin/bash
# run_all.sh - builds and runs every experiment of this finding; prints the results file.
# Needs: arm-none-eabi-gcc with its libgcc (Debian gcc-arm-none-eabi 14.2.1), clang 19, qemu-user (qemu-arm) 10,
# python3, and a checkout of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 in $LIB.
LIB=${LIB:-$HOME/work/src/libsecp521r1}; export P521=$LIB/p521; J=${JOBS:-6}
S100=$(seq -s, 1 100); S20=$(seq -s, 1 20)
echo "== toolchain"; arm-none-eabi-gcc --version | head -1; clang --version | head -1; qemu-arm --version | head -1
echo; echo "== E0 the helper in the toolchain's libgcc for ARMv6-M"
L=$(arm-none-eabi-gcc -mcpu=cortex-m0 -mthumb -print-libgcc-file-name); echo "$L"
arm-none-eabi-objdump -d --no-show-raw-insn "$L" | awk '/<__aeabi_lmul>:/,/^$/'
echo "== E0b calls of __aeabi_lmul per function in the library object (gcc, Cortex-M0)"
for O in -O1 -O2 -O3 -Os; do
  arm-none-eabi-gcc -mcpu=cortex-m0 -mthumb $O -std=gnu99 -w -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG -I$P521/include -I$P521/src -I$P521/../src -c $P521/src/secp521r1.c -o /tmp/m0lib$O.o
  echo "gcc $O: $(arm-none-eabi-objdump -dr /tmp/m0lib$O.o | grep -c 'R_ARM_THM_CALL.*__aeabi_lmul') call sites: $(arm-none-eabi-objdump -dr --no-show-raw-insn /tmp/m0lib$O.o | awk '/^[0-9a-f]+ <.*>:/{f=$2} /R_ARM_THM_CALL.*__aeabi_lmul/{c[f]++} END{for(k in c) printf "%s %d; ", k, c[k]}')"
done
echo; echo "== E1 gcc -O2, Cortex-M0, 100 secret inputs per function"
bash m0build.sh gcc-O2 ctpath.c arm-none-eabi-gcc -O2
JOBS=$J python3 -I m0run.py ./m0_gcc-O2 0,3,6,7,8,10,25,29,37,27,69,70,9,31 $S100
echo; echo "== E2 gcc -O1, -O3, -Os, Cortex-M0, 20 secret inputs per function"
for O in O1 O3 Os; do bash m0build.sh gcc-$O ctpath.c arm-none-eabi-gcc -$O; echo "-$O:"; JOBS=$J python3 -I m0run.py ./m0_gcc-$O 6,27,70,9 $S20; done
echo; echo "== E3 gcc -O2, Cortex-M0: secp521r1_ec_pubkey_create for 4 secret keys"
JOBS=2 DETAIL=1 python3 -I m0run.py ./m0_gcc-O2 71 1,2,3,4
echo; echo "== E4 control: gcc -O2 for Cortex-M3 (has a 32x32->64 multiply instruction), 20 secret inputs"
CPU=cortex-m3 bash m0build.sh m3-gcc-O2 ctpath.c arm-none-eabi-gcc -O2
echo "(the cycle column uses Cortex-M0 timings and is not meaningful for a Cortex-M3; only the sequences count)"
echo "calls of __aeabi_lmul in the binary: $(arm-none-eabi-objdump -d m0_m3-gcc-O2 | grep -c 'bl.*<__aeabi_lmul>')"
JOBS=$J python3 -I m0run.py ./m0_m3-gcc-O2 6,27,70,9 $S20
echo; echo "== E5 experiment: scratch copy with p521_mul64 built from 16x16 products (see mul32x32.patch), gcc -O2, Cortex-M0, 20 inputs"
if [ -d "$SCRATCH" ]; then P521=$SCRATCH/p521 bash m0build.sh gcc-O2-patched ctpath.c arm-none-eabi-gcc -O2; JOBS=$J python3 -I m0run.py ./m0_gcc-O2-patched 27,69,70,9 $S20; else echo "skipped: set SCRATCH to a patched copy"; fi
echo; echo "== E6 clang 19 -O2 for Cortex-M0, linked with the same libgcc, 20 secret inputs"
bash m0build.sh clang-O2 ctpath.c clang --target=arm-none-eabi -O2 2>/dev/null && { echo "calls of __aeabi_lmul in the binary: $(arm-none-eabi-objdump -d m0_clang-O2 | grep -c 'bl.*<__aeabi_lmul>')"; JOBS=$J python3 -I m0run.py ./m0_clang-O2 6,27,70,9 $S20; }
echo; echo "== E7 gcc -O2, Cortex-M0: the three scalar parsing functions, 40 secret inputs"
JOBS=$J python3 -I m0run.py ./m0_gcc-O2 21,22,23,66 $(seq -s, 1 40)
echo; echo "== E8 the Cortex-M0 build computes the same values as a native build (selfcheck.c)"
bash selfcheck.sh
