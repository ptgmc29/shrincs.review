#!/bin/sh
set -eu
SRC="${1:?usage: repro.sh <path-to-libsecp521r1>}"
OUT="${2:-/tmp/p521_sparc_sbl}"
mkdir -p "$OUT/stubs"
printf '#include <stddef.h>\nvoid *malloc(size_t); void free(void *); void abort(void); void *realloc(void *, size_t);\n' > "$OUT/stubs/stdlib.h"
printf '#include <stddef.h>\nvoid *memcpy(void *, const void *, size_t); void *memmove(void *, const void *, size_t); void *memset(void *, int, size_t); int memcmp(const void *, const void *, size_t);\n' > "$OUT/stubs/string.h"
printf '#include <stddef.h>\ntypedef struct _FILE FILE; extern FILE *stderr; int fprintf(FILE *, const char *, ...); int printf(const char *, ...);\n' > "$OUT/stubs/stdio.h"
FLAGS="-std=c89 -ffreestanding -DENABLE_MODULE_EXTRAKEYS=1 -DENABLE_MODULE_SCHNORRSIG=1 -DENABLE_MODULE_HD=1 -DENABLE_MODULE_SILENTPAYMENTS=1 -I$OUT/stubs -I$SRC/p521/include -I$SRC/p521/src -I$SRC/src"
for spec in "v8:-O1" "v8:-O2" "v8:-O3" "v8:-Os" "leon3:-O2" "v9:-O2"; do
  cpu="${spec%%:*}"; opt="${spec##*:}"
  clang --target=sparc-linux-gnu -mcpu="$cpu" "$opt" $FLAGS -S "$SRC/p521/src/secp521r1.c" -o "$OUT/${cpu}_${opt}.s"
  c=$(awk '/^p521_fe_impl_set_bytes_limit:/{f=1} f{print} f && /\.Lfunc_end/{exit}' "$OUT/${cpu}_${opt}.s" | grep -cE '^\s+(bcs|bcc|bne|be|bg|bl)\b' || true)
  echo "$cpu $opt: cond_branches=$c"
done
