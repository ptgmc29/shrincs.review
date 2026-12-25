#!/bin/sh
set -eu
SRC="${1:?usage: repro.sh <path-to-libsecp521r1>}"
OUT="${2:-/tmp/p521_sparc_subb}"
mkdir -p "$OUT/stubs"
printf '#include <stddef.h>\nvoid *malloc(size_t); void free(void *); void abort(void); void *realloc(void *, size_t);\n' > "$OUT/stubs/stdlib.h"
printf '#include <stddef.h>\nvoid *memcpy(void *, const void *, size_t); void *memmove(void *, const void *, size_t); void *memset(void *, int, size_t); int memcmp(const void *, const void *, size_t);\n' > "$OUT/stubs/string.h"
printf '#include <stddef.h>\ntypedef struct _FILE FILE; extern FILE *stderr; int fprintf(FILE *, const char *, ...); int printf(const char *, ...);\n' > "$OUT/stubs/stdio.h"
FLAGS="-std=c89 -ffreestanding -DENABLE_MODULE_EXTRAKEYS=1 -DENABLE_MODULE_SCHNORRSIG=1 -DENABLE_MODULE_HD=1 -DENABLE_MODULE_SILENTPAYMENTS=1 -I$OUT/stubs -I$SRC/p521/include -I$SRC/p521/src -I$SRC/src"
for opt in -O1 -O2 -O3 -Os; do
  clang --target=sparc-linux-gnu $opt $FLAGS -S "$SRC/p521/src/secp521r1.c" -o "$OUT/v8_${opt}.s"
  printf "v8 %s: " "$opt"
  for fn in p521_scalar_set_b66 p521_scalar_set_b66_wide p521_scalar_add p521_scalar_mul; do
    c=$(awk "/^${fn}:/{f=1} f{print} f && /\\.Lfunc_end/{exit}" "$OUT/v8_${opt}.s" | grep -cE '^\s+(bcs|bcc|bne|be)\b' || true)
    printf "%s=%s " "$fn" "$c"
  done
  echo ""
done
clang --target=sparc-linux-gnu -mcpu=leon3 -O2 $FLAGS -S "$SRC/p521/src/secp521r1.c" -o "$OUT/leon3_O2.s"
clang --target=sparc-linux-gnu -mcpu=v9 -O2 $FLAGS -S "$SRC/p521/src/secp521r1.c" -o "$OUT/v9_O2.s"
for tag in leon3_O2 v9_O2; do
  printf "%s: " "$tag"
  for fn in p521_scalar_set_b66 p521_scalar_set_b66_wide p521_scalar_add p521_scalar_mul; do
    c=$(awk "/^${fn}:/{f=1} f{print} f && /\\.Lfunc_end/{exit}" "$OUT/${tag}.s" | grep -cE '^\s+(bcs|bcc|bne|be)\b' || true)
    printf "%s=%s " "$fn" "$c"
  done
  echo ""
done
