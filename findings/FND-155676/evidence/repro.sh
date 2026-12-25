#!/bin/sh
# Reproduces the non-constant-time lowering on rbitcoin-org/libsecp521r1
# commit 5576d1da62415864b2046e0e208ad63f89d95258 using Debian Clang 14.0.6.
# Pass path to libsecp521r1 checkout as $1 (defaults to .).
set -eu
SRC="${1:-.}"
OUT="${2:-out.s}"
STUBS="$(mktemp -d)"
trap 'rm -rf "$STUBS"' EXIT
# Minimal freestanding headers when cross-target sysroot is absent.
cat >"$STUBS/stdlib.h" <<'H'
#pragma once
#include <stddef.h>
void *malloc(size_t); void free(void *); void abort(void);
H
cat >"$STUBS/stdio.h" <<'H'
#pragma once
#include <stddef.h>
typedef struct _FILE FILE; extern FILE *stderr; int fprintf(FILE *, const char *, ...);
H
cat >"$STUBS/string.h" <<'H'
#pragma once
#include <stddef.h>
void *memcpy(void *, const void *, size_t); void *memset(void *, int, size_t);
int memcmp(const void *, const void *, size_t); void *memmove(void *, const void *, size_t);
size_t strlen(const char *);
H
cat >"$STUBS/stdint.h" <<'H'
#pragma once
typedef signed char int8_t; typedef unsigned char uint8_t;
typedef short int16_t; typedef unsigned short uint16_t;
typedef int int32_t; typedef unsigned int uint32_t;
typedef long long int64_t; typedef unsigned long long uint64_t;
typedef __PTRDIFF_TYPE__ intptr_t; typedef __SIZE_TYPE__ uintptr_t;
#define UINT8_MAX 0xffU
#define UINT16_MAX 0xffffU
#define UINT32_MAX 0xffffffffU
#define UINT64_MAX 0xffffffffffffffffULL
#define INT32_MAX 0x7fffffff
#define INT32_MIN (-2147483647-1)
#define INT64_MAX 0x7fffffffffffffffLL
#define INT64_MIN (-9223372036854775807LL-1)
#define SIZE_MAX ((size_t)-1)
H
cat >"$STUBS/limits.h" <<'H'
#pragma once
#define CHAR_BIT 8
#define INT_MAX 2147483647
#define INT_MIN (-2147483647-1)
#define UINT_MAX 0xffffffffU
#define LONG_MAX __LONG_MAX__
#define ULONG_MAX (2UL * __LONG_MAX__ + 1UL)
H
cat >"$STUBS/assert.h" <<'H'
#pragma once
#define assert(x) ((void)0)
H

clang --target=sparc-linux-gnu -O2 -S -std=c89 -fno-asynchronous-unwind-tables \
  -isystem "$STUBS" \
  -I"$SRC/src" -I"$SRC/p521/include" -I"$SRC/p521/src" \
  -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS \
  -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG \
  -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ \
  "$SRC/p521/src/secp521r1.c" -o "$OUT"

# Compare -O1, -O2, -O3, -Os, -Oz.
echo "Wrote $OUT; inspect functions: secp521r1_ec_pubkey_create, secp521r1_keypair_create"
