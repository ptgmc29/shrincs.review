#!/bin/sh
# run.sh SRC OUT - SRC is the p521/ directory of an unmodified libsecp521r1 checkout at commit 5576d1da...,
# OUT an empty work directory. Needs x86_64-w64-mingw32-gcc; the programs are run with wine if RUNNER is set
# (for example RUNNER=wine). Builds the library for 64-bit Windows the way the Makefile builds it (a static
# archive), links client.c against it without and with -DSECP521R1_STATIC, then builds a DLL and links against that.
set -u
SRC=$1; OUT=$2; HERE=$(cd "$(dirname "$0")" && pwd); CC=x86_64-w64-mingw32-gcc; AR=x86_64-w64-mingw32-ar
WARN="-std=c89 -pedantic -Wall -Wextra -Wno-long-long -Wno-unused-function"
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
INC="-I$SRC/include -I$SRC/src -I$SRC/../src"
$CC --version | head -1
echo "##### 1. static archive, as the Makefile builds it (objects compiled with the Makefile's flags, ar rcs)"
for f in secp521r1 precomputed_ecmult precomputed_ecmult_gen; do $CC -O2 $WARN $DEFS $INC -c "$SRC/src/$f.c" -o "$OUT/$f.o" || exit 1; done
rm -f "$OUT/libsecp521r1.a"; $AR rcs "$OUT/libsecp521r1.a" "$OUT/secp521r1.o" "$OUT/precomputed_ecmult.o" "$OUT/precomputed_ecmult_gen.o"
echo "--- client compiled with only -I include, linked against libsecp521r1.a:"
$CC -O2 $WARN -I"$SRC/include" "$HERE/client.c" "$OUT/libsecp521r1.a" -o "$OUT/client_plain.exe" 2>"$OUT/link.err"; echo "link exit status $?"
grep -o "undefined reference to \`[^']*'" "$OUT/link.err" | sort -u
echo "distinct undefined symbols: $(grep -o "undefined reference to \`[^']*'" "$OUT/link.err" | sort -u | wc -l), all starting with __imp_: $(grep -o "undefined reference to \`[^']*'" "$OUT/link.err" | sort -u | grep -vc '`__imp_secp521r1_' | sed 's/^0$/yes/')"
echo "--- same client and archive, with -DSECP521R1_STATIC:"
$CC -O2 $WARN -DSECP521R1_STATIC -I"$SRC/include" "$HERE/client.c" "$OUT/libsecp521r1.a" -o "$OUT/client_static.exe"; echo "link exit status $?"
[ -n "${RUNNER:-}" ] && (cd "$OUT" && $RUNNER ./client_static.exe 2>/dev/null; echo "run exit status $?")
echo "##### 2. the same sources as a DLL (-shared -DSECP521R1_DLL_EXPORT), client compiled with only -I include"
$CC -shared -O2 $WARN -DSECP521R1_DLL_EXPORT $DEFS $INC "$SRC/src/secp521r1.c" "$SRC/src/precomputed_ecmult.c" "$SRC/src/precomputed_ecmult_gen.c" -o "$OUT/libsecp521r1.dll" -Wl,--out-implib,"$OUT/libsecp521r1.dll.a"; echo "DLL build exit status $?"
x86_64-w64-mingw32-objdump -p "$OUT/libsecp521r1.dll" | awk '/\[Ordinal\/Name Pointer\] Table/,/^$/' | awk '{print $NF}' | grep '^secp521r1_' | sort > "$OUT/exports.txt"
grep -ho "secp521r1_[a-z0-9_]*(" "$SRC"/include/*.h | tr -d '(' | sort -u > "$OUT/declared.txt"
grep -h "SECP521R1_API extern" "$SRC"/include/*.h | grep -o "secp521r1_[a-z0-9_]*;" | tr -d ';' | sort -u >> "$OUT/declared.txt"; sort -u -o "$OUT/declared.txt" "$OUT/declared.txt"
echo "names exported by the DLL: $(wc -l < "$OUT/exports.txt"); functions and data objects declared in the public headers: $(wc -l < "$OUT/declared.txt"); declared but not exported: $(comm -23 "$OUT/declared.txt" "$OUT/exports.txt" | wc -l); exported but not declared: $(comm -13 "$OUT/declared.txt" "$OUT/exports.txt" | wc -l)"
$CC -O2 $WARN -I"$SRC/include" "$HERE/client.c" "$OUT/libsecp521r1.dll.a" -o "$OUT/client_dll.exe"; echo "link exit status $?"
[ -n "${RUNNER:-}" ] && (cd "$OUT" && $RUNNER ./client_dll.exe 2>/dev/null; echo "run exit status $?")
echo "##### 3. where the macro is mentioned in the checkout"
(cd "$SRC/.." && echo "files that contain the name, with the number of lines: $(grep -rc "SECP521R1_STATIC" . | grep -v ':0$' | sed 's|^\./||' | tr '\n' ' ')"; echo "of these, documents (.md, .txt) and comment lines in headers: $(grep -rn "SECP521R1_STATIC" --include=*.md --include=*.txt . | wc -l) and $(grep -rn "SECP521R1_STATIC" --include=*.h . | grep -c '/\*\|^ *\*')")
