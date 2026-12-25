#!/bin/sh
# copy build.sh, prep.py, emu.py, harness.c into the repository root first
# libsecp521r1 5576d1da62415864b2046e0e208ad63f89d95258, run from its root; zig 0.17.1 (clang 22.1.8): pip install ziglang; pip install unicorn pyelftools
set -e; L=p521; O=${1:-O2}
D="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
T="-target arm-linux-musleabi -mcpu=xscale -marm"; I="-I$L/include -I$L/src -Isrc"
python3 -m ziglang cc $T -$O -g -std=c89 $I $D -S $L/src/secp521r1.c -o fs.s
python3 prep.py fs.s fsh.s      # adds a label at each UMULL/UMLAL whose .loc is secp521r1_field_mul.h; instructions unchanged
python3 -m ziglang cc $T -c fsh.s -o lib.o
python3 -m ziglang cc $T -$O -std=c89 $I $D -c $L/src/precomputed_ecmult.c -o pe.o
python3 -m ziglang cc $T -$O -std=c89 $I $D -c $L/src/precomputed_ecmult_gen.c -o peg.o
python3 -m ziglang cc $T -$O -fno-builtin -DNKEYS=8 $I -c harness.c -o h.o
python3 -m ziglang cc -target arm-freestanding-eabi -mcpu=xscale -nostdlib -static -Wl,-e,main lib.o pe.o peg.o h.o -o xs.elf
python3 emu.py xs.elf
