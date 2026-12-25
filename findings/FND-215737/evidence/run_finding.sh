#!/bin/sh
# Rule-3 runs: the port of tests.rs `bypass` against the pinned cpu.c (must fail on a kernel without per-thread
# control that accepts the request) and against the fixed control (must pass), natively and under x86-64 emulation.
# Usage: run_finding.sh <dir holding the pinned code/small/c>
P=$1; cd /work/repro
echo "pinned cpu.c blob: $(git hash-object $P/code/small/c/cpu.c 2>/dev/null || sha1sum $P/code/small/c/cpu.c)"
uname -m; uname -r; cat /sys/devices/system/cpu/vulnerabilities/spec_store_bypass
gcc -O2 -I$P/code/small/c bypass_test.c $P/code/small/c/cpu.c -o t_pin && ./t_pin; echo "pinned, native: exit $?"
gcc -O2 -I$P/code/small/c bypass_test.c cpu_fixed.c -o t_fix && ./t_fix; echo "fixed control, native: exit $?"
x86_64-linux-gnu-gcc -O2 -static -I$P/code/small/c bypass_test.c $P/code/small/c/cpu.c -o t_pin_x86 && qemu-x86_64-static ./t_pin_x86; echo "pinned, x86-64 under qemu (prctl 52 unsupported): exit $?"
