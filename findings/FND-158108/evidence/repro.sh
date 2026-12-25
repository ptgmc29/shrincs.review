#!/bin/sh
set -eu
SRC="${1:?usage: repro.sh <path-to-libsecp521r1>}"
OUT="${2:-/tmp/p521_rv64_subb}"
mkdir -p "$OUT/stubs"
printf '#include <stddef.h>\nvoid *malloc(size_t); void free(void *); void abort(void); void *realloc(void *, size_t);\n' > "$OUT/stubs/stdlib.h"
printf '#include <stddef.h>\nvoid *memcpy(void *, const void *, size_t); void *memmove(void *, const void *, size_t); void *memset(void *, int, size_t); int memcmp(const void *, const void *, size_t);\n' > "$OUT/stubs/string.h"
printf '#include <stddef.h>\ntypedef struct _FILE FILE; extern FILE *stderr; int fprintf(FILE *, const char *, ...); int printf(const char *, ...);\n' > "$OUT/stubs/stdio.h"
FLAGS="-std=c89 -ffreestanding -DENABLE_MODULE_EXTRAKEYS=1 -DENABLE_MODULE_SCHNORRSIG=1 -DENABLE_MODULE_HD=1 -DENABLE_MODULE_SILENTPAYMENTS=1 -I$OUT/stubs -I$SRC/p521/include -I$SRC/p521/src -I$SRC/src"
for opt in -O1 -O2 -O3 -Os -Oz; do
  clang --target=riscv64-linux-gnu "$opt" $FLAGS -S "$SRC/p521/src/secp521r1.c" -o "$OUT/rv64_${opt#-}.s"
  printf "clang rv64 %s: " "$opt"
  for fn in p521_sc_gte_n p521_scalar_is_high p521_scalar_add p521_scalar_set_b66 p521_scalar_set_b66_wide p521_scalar_mul; do
    c=$(awk "/^${fn}:/{f=1} f{print} f && /\\.Lfunc_end/{exit}" "$OUT/rv64_${opt#-}.s" | grep -cE '^[[:space:]]+(bgeu|bltu|bgtu|bleu)\b' || true)
    printf "%s=%s " "$fn" "$c"
  done
  echo ""
done
for arch in rv64gc rv64imac rv64i; do
  clang --target=riscv64-linux-gnu -march="$arch" -O2 $FLAGS -S "$SRC/p521/src/secp521r1.c" -o "$OUT/${arch}_O2.s"
  c=$(awk '/^p521_scalar_add:/{f=1} f{print} f && /\.Lfunc_end/{exit}' "$OUT/${arch}_O2.s" | grep -cE '^[[:space:]]+(bgeu|bltu|bgtu|bleu)\b' || true)
  echo "clang -march=$arch -O2 p521_scalar_add unsigned_br=$c"
done
clang --target=riscv64-linux-gnu -march=rv64imac -DUSE_FORCE_WIDEMUL_INT64 -O2 $FLAGS -S "$SRC/p521/src/secp521r1.c" -o "$OUT/rv64imac_int64_O2.s"
c=$(awk '/^p521_scalar_add:/{f=1} f{print} f && /\.Lfunc_end/{exit}' "$OUT/rv64imac_int64_O2.s" | grep -cE '^[[:space:]]+(bgeu|bltu|bgtu|bleu)\b' || true)
echo "control clang -DUSE_FORCE_WIDEMUL_INT64 -O2 p521_scalar_add unsigned_br=$c"
if command -v riscv64-unknown-elf-gcc >/dev/null 2>&1; then
  riscv64-unknown-elf-gcc -march=rv64gc -O2 $FLAGS -S "$SRC/p521/src/secp521r1.c" -o "$OUT/gcc_rv64gc_O2.s"
  c=$(awk '/^p521_scalar_set_b66:/{f=1} f{print} f && /\.size[[:space:]]+p521_scalar_set_b66/{exit}' "$OUT/gcc_rv64gc_O2.s" | grep -cE '^[[:space:]]+(bgeu|bltu|bgtu|bleu)\b' || true)
  echo "control gcc -march=rv64gc -O2 p521_scalar_set_b66 unsigned_br=$c"
fi
