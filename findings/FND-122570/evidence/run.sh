#!/bin/bash
# run.sh - reproduction script for this finding. Own work; builds the pinned library sources unmodified
# (except in part 4, which edits a scratch copy) and runs everything through a launcher that denies
# socket system calls. Usage:  LIB=/path/to/libsecp521r1 ./run.sh [part...]   parts: 1 2 3 4 5 6 7 (default 1-5)
#
# Needs: clang 19, gcc cross compilers (Debian packages gcc-arm-linux-gnueabi, gcc-powerpc-linux-gnu,
# gcc-riscv64-linux-gnu, ...), qemu-user, python3, binutils for each target; for part 5 also
# gcc-arm-none-eabi, libnewlib-arm-none-eabi and qemu-system-arm; for part 7 valgrind and the 32-bit
# x86 C library (static).
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:?set LIB to a checkout of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258}
W=${W:-$HERE/work}; mkdir -p "$W/bin" "$W/obj" "$W/out"
cc -O2 -o "$W/nonet" "$HERE/nonet.c" || exit 1
export NONET="$W/nonet"
L=$LIB/p521
DEF="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG -DSECP521R1_STATIC"
NS=${NS:-4}

# build <name> <tool-prefix> <source.c> <library-root> <compiler and flags...>
# Compiles with the compiler under test, links with the cross gcc of the same target.
build() { name=$1; tp=$2; src=$3; root=$4; shift 4
  mkdir -p "$W/obj/$name"
  for f in "$HERE/$src" "$root/src/precomputed_ecmult.c" "$root/src/precomputed_ecmult_gen.c"; do
    "$NONET" "$@" -g -w $DEF -I"$root/include" -I"$root/src" -I"$root/../src" -c "$f" -o "$W/obj/$name/$(basename "$f" .c).o" || return 1
  done
  lf=""; case " $* " in *" -m32 "*) lf=-m32;; esac      # 32-bit x86 objects need the same switch at link time
  "$NONET" ${tp}gcc $lf -static "$W/obj/$name/"*.o -o "$W/bin/$name"
}
# row <name> <qemu> <tool-prefix> <library-root> <compiler and flags...>: one line of the trace comparison
row() { name=$1; qemu=$2; tp=$3; root=$4; shift 4
  build "$name" "$tp" ctflow.c "$root" "$@" 2> "$W/out/$name.build" || { echo "$name | BUILD FAILED"; return; }
  python3 "$HERE/flow.py" "$qemu" "$W/bin/$name" ${tp}addr2line ${tp}nm $NS > "$W/out/$name.txt" 2>&1 || { echo "$name | RUN FAILED"; return; }
  echo "$name | $(head -1 "$W/out/$name.txt" | sed 's/.*stages, //') | secrets: $(grep 'secret-value' "$W/out/$name.txt" | sed -E 's/^ *secret-value comparison: //; s/positive control differed in/control differed in/') | flags: $(grep 'class [12]:' "$W/out/$name.txt" | sed -E 's/ differing stage\(s\) among the flag stages//' | tr -s ' ' | tr '\n' ';')"
}
four() { base=$1; qemu=$2; tp=$3; shift 3; for O in O1 O2 O3 Os; do row "${base}_$O" "$qemu" "$tp" "$L" "$@" -$O & done; wait; }

part1() {
  echo "== part 1: block-trace comparison of ctflow.c, unmodified library, $NS seeds"
  echo "-- Thumb-1 (ARMv5T, soft float)"
  four thumb1_gcc   qemu-arm arm-linux-gnueabi- arm-linux-gnueabi-gcc -march=armv5t -mthumb -mfloat-abi=soft
  four thumb1_clang qemu-arm arm-linux-gnueabi- clang --target=armv5t-linux-gnueabi -mthumb -mfloat-abi=soft
  echo "-- ARM mode, same architecture (control)"
  four armv5_gcc    qemu-arm arm-linux-gnueabi- arm-linux-gnueabi-gcc -march=armv5t -marm -mfloat-abi=soft
  four armv5_clang  qemu-arm arm-linux-gnueabi- clang --target=armv5t-linux-gnueabi -marm -mfloat-abi=soft
  echo "-- PowerPC 32-bit"
  four ppc_gcc      qemu-ppc powerpc-linux-gnu- powerpc-linux-gnu-gcc
  four ppc_clang    qemu-ppc powerpc-linux-gnu- clang --target=powerpc-linux-gnu
  for c in 603e 750; do row ppc_clang_O2_$c qemu-ppc powerpc-linux-gnu- "$L" clang --target=powerpc-linux-gnu -mcpu=$c -O2 & row ppc_gcc_O2_$c qemu-ppc powerpc-linux-gnu- "$L" powerpc-linux-gnu-gcc -mcpu=$c -O2 & done; wait
  row ppc_clang_O2_e500mc "qemu-ppc -cpu e500mc" powerpc-linux-gnu- "$L" clang --target=powerpc-linux-gnu -mcpu=e500mc -O2 &
  row ppc_gcc_O2_e500mc   "qemu-ppc -cpu e500mc" powerpc-linux-gnu- "$L" powerpc-linux-gnu-gcc -mcpu=e500mc -O2 & wait
  echo "-- other targets"
  four i486_gcc     qemu-i386 "" gcc -m32 -march=i486
  four i486_clang   qemu-i386 "" clang -m32 -march=i486
  four i686_gcc     qemu-i386 "" gcc -m32 -march=i686
  four i686_clang   qemu-i386 "" clang -m32 -march=i686
  four mips_gcc     qemu-mips mips-linux-gnu- mips-linux-gnu-gcc
  four mips_clang   qemu-mips mips-linux-gnu- clang --target=mips-linux-gnu
  four mipsel_gcc   qemu-mipsel mipsel-linux-gnu- mipsel-linux-gnu-gcc
  four mipsel_clang qemu-mipsel mipsel-linux-gnu- clang --target=mipsel-linux-gnu
  four armhf_gcc    qemu-arm arm-linux-gnueabihf- arm-linux-gnueabihf-gcc
  four armhf_clang  qemu-arm arm-linux-gnueabihf- clang --target=arm-linux-gnueabihf
  four m68k_gcc     qemu-m68k m68k-linux-gnu- m68k-linux-gnu-gcc
  four sh4_gcc      qemu-sh4 sh4-linux-gnu- sh4-linux-gnu-gcc
  four hppa_gcc     qemu-hppa hppa-linux-gnu- hppa-linux-gnu-gcc
  four x64_gcc      qemu-x86_64 "" gcc
  four x64_clang    qemu-x86_64 "" clang
  four a64_gcc      qemu-aarch64 aarch64-linux-gnu- aarch64-linux-gnu-gcc
  four a64_clang    qemu-aarch64 aarch64-linux-gnu- clang --target=aarch64-linux-gnu
  four rv64_gcc     qemu-riscv64 riscv64-linux-gnu- riscv64-linux-gnu-gcc
  four rv64_clang   qemu-riscv64 riscv64-linux-gnu- clang --target=riscv64-linux-gnu
  four s390x_gcc    qemu-s390x s390x-linux-gnu- s390x-linux-gnu-gcc
  four s390x_clang  qemu-s390x s390x-linux-gnu- clang --target=s390x-linux-gnu
  four sparc64_gcc  qemu-sparc64 sparc64-linux-gnu- sparc64-linux-gnu-gcc
  four sparc64_clang qemu-sparc64 sparc64-linux-gnu- clang --target=sparc64-linux-gnu
  four ppc64_gcc    qemu-ppc64 powerpc64-linux-gnu- powerpc64-linux-gnu-gcc
  four ppc64_clang  qemu-ppc64 powerpc64-linux-gnu- clang --target=powerpc64-linux-gnu
  four ppc64le_gcc  qemu-ppc64le powerpc64le-linux-gnu- powerpc64le-linux-gnu-gcc
  four ppc64le_clang qemu-ppc64le powerpc64le-linux-gnu- clang --target=powerpc64le-linux-gnu
  echo "-- 64-bit targets forced onto the 32-bit code path (-DUSE_FORCE_WIDEMUL_INT64), clang"
  four x64_clang_int64   qemu-x86_64 "" clang -DUSE_FORCE_WIDEMUL_INT64
  four a64_clang_int64   qemu-aarch64 aarch64-linux-gnu- clang --target=aarch64-linux-gnu -DUSE_FORCE_WIDEMUL_INT64
  four rv64_clang_int64  qemu-riscv64 riscv64-linux-gnu- clang --target=riscv64-linux-gnu -DUSE_FORCE_WIDEMUL_INT64
  four s390x_clang_int64 qemu-s390x s390x-linux-gnu- clang --target=s390x-linux-gnu -DUSE_FORCE_WIDEMUL_INT64
  echo "-- where the first affected rows diverge (seed 1 against seed 2)"
  for n in thumb1_clang_O2 ppc_clang_O2; do echo "[$n]"; grep -A3 'DIFF seed 1 vs seed 2' "$W/out/$n.txt" | sed "s#$LIB/##g; s#$HERE/##g"; done
}

part2() {
  echo "== part 2: p521_scalar_add(d, offset, k) for 400 values of k, offset of a context that was not randomised"
  build sp_thumb1_clang_O2 arm-linux-gnueabi- subb_paths.c "$L" clang --target=armv5t-linux-gnueabi -mthumb -mfloat-abi=soft -O2 || return
  build sp_thumb1_gcc_O2   arm-linux-gnueabi- subb_paths.c "$L" arm-linux-gnueabi-gcc -march=armv5t -mthumb -mfloat-abi=soft -O2 || return
  build sp_ppc_clang_O2    powerpc-linux-gnu- subb_paths.c "$L" clang --target=powerpc-linux-gnu -O2 || return
  build sp_ppc_gcc_O2      powerpc-linux-gnu- subb_paths.c "$L" powerpc-linux-gnu-gcc -O2 || return
  python3 "$HERE/subb_paths.py" qemu-arm "$W/bin/sp_thumb1_clang_O2" arm-linux-gnueabi-nm 400
  python3 "$HERE/subb_paths.py" qemu-arm "$W/bin/sp_thumb1_gcc_O2" arm-linux-gnueabi-nm 400
  python3 "$HERE/subb_paths.py" qemu-ppc "$W/bin/sp_ppc_clang_O2" powerpc-linux-gnu-nm 400
  python3 "$HERE/subb_paths.py" qemu-ppc "$W/bin/sp_ppc_gcc_O2" powerpc-linux-gnu-nm 400
  echo "-- which predicate each data-dependent block follows"
  python3 "$HERE/subb_sites.py" qemu-arm "$W/bin/sp_thumb1_clang_O2" arm-linux-gnueabi-nm arm-linux-gnueabi-addr2line 400
  python3 "$HERE/subb_sites.py" qemu-ppc "$W/bin/sp_ppc_clang_O2" powerpc-linux-gnu-nm powerpc-linux-gnu-addr2line 400
  echo "-- the branches in the compiled code (PowerPC, clang -O2): instructions around the first two"
  echo "   conditional branches of p521_scalar_add, with the source lines objdump attributes to them"
  powerpc-linux-gnu-objdump -d -l --no-show-raw-insn "$W/bin/sp_ppc_clang_O2" | sed "s#$LIB/##g" | python3 -c "
import sys, re
lines = []; on = False
for l in sys.stdin:
    l = l.rstrip()
    if re.match(r'^[0-9a-f]+ <p521_scalar_add>:', l): on = True; continue
    if on and re.match(r'^[0-9a-f]+ <', l): break
    if on and l: lines.append(l)
hits = [i for i, l in enumerate(lines) if re.search(r'\\sb(lt|ge|gt|le|eq|ne)[+-]?\\s', l)][:2]
if hits:
    for l in lines[max(0, hits[0] - 9):hits[-1] + 4]: print('   ' + l)
"
}

part3() {
  echo "== part 3: Cortex-M0 objects (clang --target=thumbv6m-none-eabi -mcpu=cortex-m0), not run:"
  echo "   conditional branches that the debug information attributes to scalar_impl.h lines 59-80"
  for O in O1 O2 O3 Os Oz; do
    "$NONET" clang --target=thumbv6m-none-eabi -mcpu=cortex-m0 -mfloat-abi=soft -$O -g -w $DEF -I"$L/include" -I"$L/src" -I"$L/../src" -isystem /usr/arm-linux-gnueabi/include -c "$HERE/subb_paths.c" -o "$W/obj/m0_clang_$O.o" || continue
    arm-linux-gnueabi-objdump -d -l --no-show-raw-insn "$W/obj/m0_clang_$O.o" | python3 -c "
import sys, re
fn = None; line = None; hits = {}
for l in sys.stdin:
    l = l.rstrip()
    m = re.match(r'^[0-9a-f]+ <(.+)>:\$', l)
    if m: fn = m.group(1); continue
    m = re.match(r'^(\S+\.[ch]):(\d+)', l)
    if m: line = (m.group(1).split('/')[-1], int(m.group(2))); continue
    m = re.match(r'^\s*[0-9a-f]+:\s+(b(?:cc|cs|lo|hs|eq|ne|lt|ge|gt|le|hi|ls|mi|pl))(\.n)?\s', l)
    if m and line and line[0] == 'scalar_impl.h' and 59 <= line[1] <= 80: hits.setdefault(fn, []).append('%s@L%d' % (m.group(1), line[1]))
want = ('p521_scalar_set_b66', 'p521_scalar_set_b66_wide', 'p521_scalar_add', 'p521_scalar_mul', 'p521_sc_gte_n')
print('  -$O: ' + ('; '.join('%s: %d (%s)' % (f, len(v), ', '.join(sorted(set(v)))) for f, v in hits.items() if f in want) or 'none in the five scalar functions'))
"
  done
}

part4() {
  echo "== part 4: two rewrites of the 32-bit branch of p521_u64_subb, each in a scratch copy of the library"
  for fx in A B; do
    T="$W/fix$fx"; rm -rf "$T"; mkdir -p "$T"; cp -r "$LIB/p521" "$LIB/src" "$LIB/include" "$T/"
    python3 - "$T/p521/src/scalar_impl.h" $fx <<'PY'
import sys
p, which = sys.argv[1], sys.argv[2]
old = '''    uint64_t lo = (a & 0xffffffffULL) - (b & 0xffffffffULL) - bin;
    uint64_t hi = (a >> 32) - (b >> 32) - (lo >> 63);
    *diff = (lo & 0xffffffffULL) | (hi << 32);
    *bout = hi >> 63;
'''
# A: read the two intermediate values back through volatile objects before taking their top bit
A = '''    volatile uint64_t vlo = (a & 0xffffffffULL) - (b & 0xffffffffULL) - bin;
    uint64_t lo = vlo;
    volatile uint64_t vhi = (a >> 32) - (b >> 32) - (lo >> 63);
    uint64_t hi = vhi;
    *diff = (lo & 0xffffffffULL) | (hi << 32);
    *bout = hi >> 63;
'''
# B: 32-bit words; each borrow from the bitwise formula ((~x & y) | (~(x ^ y) & (x - y))) >> 31
B = '''    uint32_t al = (uint32_t)a, ah = (uint32_t)(a >> 32), bl = (uint32_t)b, bh = (uint32_t)(b >> 32);
    uint32_t d0 = al - bl;
    uint32_t c0 = ((~al & bl) | (~(al ^ bl) & d0)) >> 31;
    uint32_t d1 = d0 - (uint32_t)bin;
    uint32_t c1 = (~d0 & d1) >> 31;
    uint32_t bw = c0 | c1;
    uint32_t e0 = ah - bh;
    uint32_t f0 = ((~ah & bh) | (~(ah ^ bh) & e0)) >> 31;
    uint32_t e1 = e0 - bw;
    uint32_t f1 = (~e0 & e1) >> 31;
    *diff = (uint64_t)d1 | ((uint64_t)e1 << 32);
    *bout = (uint64_t)(f0 | f1);
'''
s = open(p).read(); assert s.count(old) == 1
open(p, 'w').write(s.replace(old, A if which == 'A' else B))
PY
    row fix${fx}_thumb1_clang_O2 qemu-arm arm-linux-gnueabi- "$T/p521" clang --target=armv5t-linux-gnueabi -mthumb -mfloat-abi=soft -O2 &
    row fix${fx}_ppc_clang_O2 qemu-ppc powerpc-linux-gnu- "$T/p521" clang --target=powerpc-linux-gnu -O2 &
    wait
    ( cd "$T/p521" && "$NONET" make -s -j4 B="$W/fix${fx}_tests" CC=gcc CFLAGS="-m32 -O2" "$W/fix${fx}_tests/test_core" "$W/fix${fx}_tests/test_verify" > "$W/out/fix${fx}_tests.build" 2>&1 \
      && echo "fix$fx, library tests, gcc -m32 -O2: $("$NONET" "$W/fix${fx}_tests/test_core" 8 | tail -1) / $("$NONET" "$W/fix${fx}_tests/test_verify" | tail -1)" ) || echo "fix$fx tests: BUILD FAILED"
  done
}

part5() {
  echo "== part 5: Cortex-M0 system emulation (qemu-system-arm -M microbit), 200 calls of p521_scalar_add,"
  echo "   one logged block per instruction; cycles from the instruction timings of the Cortex-M0 manual"
  M="$W/m0"; mkdir -p "$M"; cp "$HERE/m0_add.c" "$HERE/m0.ld" "$M/"
  m0() { n=$1; shift
    ( cd "$M" && "$NONET" "$@" -g -w -ffunction-sections -fdata-sections $DEF -I"$L/include" -I"$L/src" -I"$L/../src" -c m0_add.c -o $n.o 2> $n.build \
      && "$NONET" arm-none-eabi-gcc -mcpu=cortex-m0 -mthumb -nostartfiles -T m0.ld -Wl,--gc-sections --specs=nosys.specs $n.o -o $n.elf 2>> $n.build ) || { echo "$n BUILD FAILED"; return; }
    ( cd "$M" && timeout 600 "$NONET" qemu-system-arm -M microbit -nographic -monitor none -serial none -semihosting-config enable=on,target=native \
        -kernel $n.elf -accel tcg,one-insn-per-tb=on -d exec,nochain -D $n.trace; python3 "$HERE/m0_cycles.py" $n.elf $n.trace; rm -f $n.trace )
  }
  for O in O1 O2 O3 Os Oz; do m0 m0_clang_$O clang --target=thumbv6m-none-eabi -mcpu=cortex-m0 -mfloat-abi=soft -$O -isystem /usr/lib/arm-none-eabi/include; done
  for O in O1 O2 O3 Os; do m0 m0_gcc_$O arm-none-eabi-gcc -mcpu=cortex-m0 -mthumb -$O; done
}

part6() {
  echo "== part 6: the library's own test_verify.c on the two affected builds (clang -O2), under qemu-user"
  ALL="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ -DSECP521R1_STATIC"
  tv() { n=$1; tp=$2; qemu=$3; shift 3; mkdir -p "$W/obj/tv_$n"
    for f in test_verify.c secp521r1.c precomputed_ecmult.c precomputed_ecmult_gen.c; do
      "$NONET" "$@" -O2 -w $ALL -I"$L/include" -I"$L/src" -I"$L/../src" -c "$L/src/$f" -o "$W/obj/tv_$n/${f%.c}.o" || { echo "$n: BUILD FAILED"; return; }
    done
    "$NONET" ${tp}gcc -static "$W/obj/tv_$n/"*.o -o "$W/bin/tv_$n" || { echo "$n: LINK FAILED"; return; }
    echo "$n: $("$NONET" $qemu "$W/bin/tv_$n" 2>&1 | tail -1) (exit $?)"
  }
  tv thumb1_clang_O2 arm-linux-gnueabi- qemu-arm clang --target=armv5t-linux-gnueabi -mthumb -mfloat-abi=soft &
  tv ppc_clang_O2 powerpc-linux-gnu- qemu-ppc clang --target=powerpc-linux-gnu &
  wait
}

part7() {
  echo "== part 7: cross-check of the method against Valgrind on a target Valgrind can run:"
  echo "   the library's ctime_tests.c, clang -m32 -march=i486 -Os, static; reports located in library code"
  ALL="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ -DVALGRIND"
  ( cd "$L" && "$NONET" clang -m32 -static -Os -g -march=i486 -w $ALL -Iinclude -Isrc -I../src src/ctime_tests.c src/precomputed_ecmult.c src/precomputed_ecmult_gen.c -o "$W/bin/ct_i486_clang_Os" ) || { echo "BUILD FAILED"; return; }
  "$NONET" valgrind --error-limit=no "$W/bin/ct_i486_clang_Os" > "$W/out/ct_i486_clang_Os.log" 2>&1
  grep -A1 'Conditional jump\|Use of uninitialised' "$W/out/ct_i486_clang_Os.log" | grep ' at ' | grep -v 'strchr\|strlen' | sed -E 's/.* at 0x[0-9A-F]+: //' | sort | uniq -c
  echo "   trace comparison, same compiler and flags (flags column of part 1): $(grep 'class [12]:' "$W/out/i486_clang_Os.txt" 2>/dev/null | tr -s ' ' | tr '\n' ';')"
  grep -A3 'DIFF class 0 vs class 1' "$W/out/i486_clang_Os.txt" 2>/dev/null | sed "s#$LIB/##g"
}

echo "tools: $(clang --version | head -1); $(gcc --version | head -1); $(qemu-arm --version | head -1)"
for p in ${@:-1 2 3 4 5}; do part$p; done
