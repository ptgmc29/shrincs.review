#!/usr/bin/env bash
# Reproduces FND-232069 on anthropics/crypto-notes @ a9d52cd52f439085d5bcb306a8c318cd258878e9
# Usage: ./repro.sh /path/to/anthropics-crypto-notes/notes/000002-fast-p521-p384
set -euo pipefail
SRC="${1:?pass path to notes/000002-fast-p521-p384}"
DIR="$(cd "$(dirname "$0")" && pwd)"

sparc64-linux-gnu-gcc --version | head -n 1
qemu-sparc64 --version | head -n 1

echo "=== 1. Static __multi3 call-site counts (-O2 -m64 -mcpu=ultrasparc) ==="
for f in modulus.c p521.c p384.c; do
  n=$(sparc64-linux-gnu-gcc -O2 -m64 -mcpu=ultrasparc -I"$SRC/code/small/c" -S "$SRC/code/small/c/$f" -o - | grep -c "call.*__multi3")
  echo "$f: $n"
done

echo "=== 2. libgcc.a <__multi3> disassembly (branch-free, 6 MULX) ==="
LIBGCC="$(sparc64-linux-gnu-gcc -print-libgcc-file-name)"
sparc64-linux-gnu-objdump -d "$LIBGCC" | awk '/<__multi3>:/,/^$/'

echo "=== 3. 2-TU qemu-sparc64 interposed __multi3 proof ==="
sparc64-linux-gnu-gcc -O2 -m64 -mcpu=ultrasparc -static   -I"$SRC/code/small/c" -I"$SRC/examples/schnorr"   "$DIR/harness.c" "$DIR/interpose.c" "$SRC"/code/small/c/*.c   -lm -o /tmp/fnd_220238_sparc64
qemu-sparc64 /tmp/fnd_220238_sparc64

if command -v cc >/dev/null 2>&1; then
  echo "=== 4. Native host portable (-DFASTP_NO_ASM) byte-for-byte cross-check ==="
  cc -O2 -DFASTP_NO_ASM -I"$SRC/code/small/c" -I"$SRC/examples/schnorr"     "$DIR/harness.c" "$DIR/interpose.c" "$SRC"/code/small/c/*.c     -lm -o /tmp/fnd_220238_host
  /tmp/fnd_220238_host | grep -E "KEY0_PK=|SIG0=|SCHNORR_VERIFIED=|SINK="
fi
