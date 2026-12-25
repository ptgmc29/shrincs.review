#!/usr/bin/env bash
# Reproduces results.txt. Needs: clang 21.x with the ARM backend, python3, git, curl.
# LIB = checkout of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258
# Only compiles to assembly (-S); nothing from the library is executed. thumbsim.py interprets
# the emitted Thumb assembly of the harness functions in Python.
set -euo pipefail
CC=${CC:-clang}; LIB=${LIB:-./libsecp521r1}
RD=$($CC -print-resource-dir); mkdir -p stub asm rt
printf '#include <stddef.h>\nvoid *memset(void*,int,size_t);void *memcpy(void*,const void*,size_t);int memcmp(const void*,const void*,size_t);size_t strlen(const char*);\n' > stub/string.h
printf '#include <stddef.h>\nvoid abort(void);void *malloc(size_t);void free(void*);\n' > stub/stdlib.h
printf 'typedef struct FILE FILE;extern FILE *stderr;int fprintf(FILE*,const char*,...);\n' > stub/stdio.h
INC="-ffreestanding -nostdinc -isystem $RD/include -Istub -I$LIB/p521/include -I$LIB/p521/src -I$LIB/src -std=c89 -Wno-long-long -w"
T=("arm7tdmi-arm|--target=arm-none-eabi -marm -mcpu=arm7tdmi" "arm7tdmi-thumb|--target=arm-none-eabi -mthumb -mcpu=arm7tdmi"
   "arm920t-arm|--target=arm-none-eabi -marm -mcpu=arm920t" "cortex-m0|--target=thumbv6m-none-eabi -mcpu=cortex-m0"
   "cortex-m3|--target=thumbv7m-none-eabi -mcpu=cortex-m3")
for be in INT64 INT128_STRUCT; do for t in "${T[@]}"; do n=${t%%|*}; f=${t#*|}
  for o in O0 O2 Os; do $CC $f -$o -DUSE_FORCE_WIDEMUL_$be $INC -S h.c -o asm/$be-$n-$o.s; done; done; done
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG"
for t in "arm7tdmi-thumb|--target=arm-none-eabi -mthumb -mcpu=arm7tdmi" "arm920t-thumb|--target=arm-none-eabi -mthumb -mcpu=arm920t" \
         "cortex-m0|--target=thumbv6m-none-eabi -mcpu=cortex-m0" "arm7tdmi-arm|--target=arm-none-eabi -marm -mcpu=arm7tdmi"; do
  n=${t%%|*}; f=${t#*|}
  for o in O2 Os; do $CC $f -$o -DUSE_FORCE_WIDEMUL_INT64 $DEFS $INC -S $LIB/p521/src/secp521r1.c -o asm/lib-INT64-$n-$o.s; done; done
for x in muldi3.c int_lib.h int_types.h int_endianness.h int_util.h; do
  curl -sfL -o rt/$x https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-21.1.8/compiler-rt/lib/builtins/$x; done
$CC --target=thumbv6m-none-eabi -mcpu=cortex-m0 -O2 -ffreestanding -nostdinc -isystem $RD/include -Irt -w -S rt/muldi3.c -o asm/rt-muldi3-cortex-m0.s
$CC --target=arm-none-eabi -mthumb -mcpu=arm7tdmi -O2 -ffreestanding -nostdinc -isystem $RD/include -Irt -w -S rt/muldi3.c -o asm/rt-muldi3-arm7tdmi-thumb.s
printf '__aeabi_lmul:\n\tb\t__muldi3\n' > asm/alias.s
# The analysis commands that produced each numbered section of results.txt:
#  1) awk -f perfn.awk asm/<file>.s     2) grep of the out-of-line function    3) python3 ana.py asm/lib-*.s
#  5) python3 thumbsim.py asm/INT64-arm7tdmi-thumb-<O>.s <mi2|mi3|mi4|mi8> <normalized|all_low|all_high> 2000
#     python3 thumbsim.py asm/INT128_STRUCT-arm7tdmi-thumb-<O>.s+asm/rt-muldi3-arm7tdmi-thumb.s+asm/alias.s <mi*> n58 2000
