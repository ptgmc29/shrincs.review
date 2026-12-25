#!/bin/sh
# Build pinned code/small/c with -DFASTP_NO_ASM (portable) plus examples/sign.c, run under qemu user mode with -strace,
# and report whether the program asks for PR_SET_SPECULATION_CTRL (prctl option 53), PR_SPEC_STORE_BYPASS (0),
# PR_SPEC_DISABLE (4), i.e. SSBD on.  Usage: build_trace.sh <src-dir> <out-dir> [sign.c path]
set -u
SRC=$1; OUT=$2; SIGN=${3:-$SRC/examples/sign.c}
mkdir -p "$OUT"
fail=0
build() { # name cc emu extra-flags
  name=$1 cc=$2 emu=$3; shift 3
  b="$OUT/$name"; mkdir -p "$b"
  for f in "$SRC"/c/*.c; do $cc -O2 -DFASTP_NO_ASM "$@" -I"$SRC/c" -c "$f" -o "$b/$(basename "$f" .c).o" 2>>"$b/build.log" || { echo "$name: compile failed on $f"; return 1; }; done
  $cc -O2 -DFASTP_NO_ASM "$@" -I"$SRC/c" "$SIGN" "$b"/*.o -static -o "$b/sign" 2>>"$b/build.log" || { echo "$name: link failed"; return 1; }
  $emu -strace "$b/sign" > "$b/stdout.txt" 2> "$b/strace.txt"; echo "$name: exit $?, stdout: $(cat "$b/stdout.txt")"
  n=$(grep -c 'prctl(53,0,4' "$b/strace.txt"); echo "$name: prctl(53,0,4,...) calls: $n"
  grep -m1 'prctl(53' "$b/strace.txt" | sed "s/^[0-9]* /$name: strace: /"
  # where the call sits: sign.c main reaches fastp_store_bypass before fastp_init
  echo "$name: main calls fastp_store_bypass: $(${cc%gcc}objdump -d "$b/sign" | awk '/<main>:/,/^$/' | grep -c 'fastp_store_bypass')"
  eval "$name=$n"
}
build x86_64_portable x86_64-linux-gnu-gcc qemu-x86_64-static
build aarch64_portable aarch64-linux-gnu-gcc qemu-aarch64-static
# the same x86-64 binary under emulated AMD Zen 3 (EPYC-Milan) and Zen 4 (EPYC-Genoa) CPUID: the request does not depend on it
for m in EPYC-Milan-v1 EPYC-Genoa-v1; do
  qemu-x86_64-static -cpu $m -strace "$OUT/x86_64_portable/sign" > "$OUT/x86_64_portable/stdout-$m.txt" 2> "$OUT/x86_64_portable/strace-$m.txt"; st=$?
  k=$(grep -c 'prctl(53,0,4' "$OUT/x86_64_portable/strace-$m.txt"); echo "x86_64_portable -cpu $m: exit $st, stdout: $(cat "$OUT/x86_64_portable/stdout-$m.txt"), prctl(53,0,4,...) calls: $k"
  [ "$k" -ge 1 ] || fail=1
done
echo
[ "${x86_64_portable:-0}" -ge 1 ] && [ $fail -eq 0 ] && echo "PASS x86-64 FASTP_NO_ASM build of sign.c requests SSBD (prctl 53, 0, 4), also under Zen 3 and Zen 4 CPU models" || { echo "FAIL x86-64 portable build makes no SSBD request on some CPU model"; fail=1; }
[ "${aarch64_portable:-1}" -eq 0 ] && echo "PASS aarch64 control build makes no SSBD request" || { echo "FAIL aarch64 control"; fail=1; }
echo "fastp_cpu() source for the request: none (sign.c L26-L29 tests only __x86_64__; cpu.c L71 calls prctl with no processor test)"
exit $fail
