#!/bin/sh
set -eu
SRC="${1:?usage: repro.sh <path-to-libsecp521r1>}"
OUT="${TMPDIR:-/tmp}/sparc_repro_$$"
STUB="$OUT/stub"
mkdir -p "$STUB"
trap 'rm -rf "$OUT"' EXIT

cat > "$STUB/stddef.h" <<'E'
#ifndef _STUB_STDDEF_H
#define _STUB_STDDEF_H
typedef __SIZE_TYPE__ size_t;
typedef __PTRDIFF_TYPE__ ptrdiff_t;
#define NULL ((void*)0)
#define offsetof(t,m) __builtin_offsetof(t,m)
#endif
E
cat > "$STUB/stdint.h" <<'E'
#ifndef _STUB_STDINT_H
#define _STUB_STDINT_H
typedef signed char int8_t;
typedef short int16_t;
typedef int int32_t;
typedef long long int64_t;
typedef unsigned char uint8_t;
typedef unsigned short uint16_t;
typedef unsigned int uint32_t;
typedef unsigned long long uint64_t;
typedef __SIZE_TYPE__ uintptr_t;
#define UINT64_MAX 0xffffffffffffffffULL
#define UINT32_MAX 0xffffffffU
#define INT32_MAX 0x7fffffff
#define INT32_MIN (-2147483647-1)
#define INT64_MAX 0x7fffffffffffffffLL
#define INT64_MIN (-9223372036854775807LL-1)
#define SIZE_MAX ((size_t)-1)
#define UINT8_C(x) x
#define UINT32_C(x) x##U
#define UINT64_C(x) x##ULL
#define INT64_C(x) x##LL
#endif
E
cat > "$STUB/limits.h" <<'E'
#ifndef _STUB_LIMITS_H
#define _STUB_LIMITS_H
#define CHAR_BIT 8
#define INT_MAX 2147483647
#define INT_MIN (-2147483647-1)
#define UINT_MAX 0xffffffffU
#define ULONG_MAX 0xffffffffUL
#endif
E
cat > "$STUB/stdlib.h" <<'E'
#ifndef _STUB_STDLIB_H
#define _STUB_STDLIB_H
#include <stddef.h>
void *malloc(size_t);
void free(void*);
void abort(void);
#endif
E
cat > "$STUB/stdio.h" <<'E'
#ifndef _STUB_STDIO_H
#define _STUB_STDIO_H
typedef struct FILE FILE;
extern FILE *stderr;
int fprintf(FILE*, const char*, ...);
#endif
E
cat > "$STUB/string.h" <<'E'
#ifndef _STUB_STRING_H
#define _STUB_STRING_H
#include <stddef.h>
void *memcpy(void*, const void*, size_t);
void *memmove(void*, const void*, size_t);
void *memset(void*, int, size_t);
int memcmp(const void*, const void*, size_t);
#endif
E
cat > "$STUB/assert.h" <<'E'
#ifndef _STUB_ASSERT_H
#define _STUB_ASSERT_H
#define assert(x) ((void)0)
#endif
E

CLANG_INC="$(clang -print-resource-dir)/include"
COMMON="-S -nostdinc -isystem $CLANG_INC -isystem $STUB -I$SRC/include -I$SRC/src -I$SRC/p521/include -I$SRC/p521/src -DSECP521R1_BUILD -DUSE_FORCE_WIDEMUL_INT64 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_HD -DENABLE_MODULE_SILENTPAYMENTS"

for spec in v8:-O1 v8:-O2 v8:-O3 v8:-Os v8:-Oz leon3:-O2 v9:-O2 v9:-Os v9:-Oz; do
  cpu="${spec%%:*}"
  opt="${spec##*:}"
  clang --target=sparc-linux-gnu -mcpu="$cpu" "$opt" $COMMON "$SRC/p521/src/secp521r1.c" -o "$OUT/${cpu}_${opt#-}.s" 2>/dev/null
done

python3 - "$OUT" <<'PY'
import re, sys, os
out = sys.argv[1]
funcs = ["secp521r1_adaptor_adapt", "secp521r1_adaptor_extract"]
br_re = re.compile(r'\s+(b(?:e|ne|cs|cc|g|ge|l|le|gu|leu|pos|neg)(?:,a)?)\s+(\S+)')
for tag in ["v8_O1","v8_O2","v8_O3","v8_Os","v8_Oz","leon3_O2","v9_O2","v9_Os","v9_Oz"]:
    path = os.path.join(out, tag + ".s")
    cur, counts, in_asm = None, {fn: 0 for fn in funcs}, False
    with open(path) as f:
        for line in f:
            s = line.strip()
            if s.endswith(":") and s[:-1] in funcs:
                cur = s[:-1]; continue
            if cur and s.startswith(".Lfunc_end"):
                cur = None; continue
            if cur:
                if "#APP" in line or "//APP" in line: in_asm = True
                if "#NO_APP" in line or "//NO_APP" in line: in_asm = False
                if not in_asm and br_re.match(line):
                    counts[cur] += 1
    print(tag, counts)
PY
