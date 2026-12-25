Evidence for FND-121906. Everything here was written for this record; no file of the examined
library is copied. run.sh compiles the library's own fuzz harness, unmodified, from a checkout.

run.sh       Builds p521/fuzz/fuzz_p521.c with clang's source-based coverage in the two ways the
             library's CI runs it and prints how often each function was called.
             Usage: sh run.sh <checkout of rbitcoin-org/libsecp521r1 at 5576d1da...>
nonet.c      Launcher that denies socket system calls (seccomp); run.sh runs every compiler and
             program through it, because no container without network was available.
results.txt  Output of run.sh on x86-64 Linux, clang 19.1.7 (2026-12-19).

Part 1 is the standalone runner (make check-fuzz, 4000 fixed inputs). Part 2 is libFuzzer with the
Makefile's settings (-runs=5000 -max_len=256, no corpus) for five seeds. Part 3 repeats libFuzzer
with 100,000 and 2,000,000 runs for comparison. A count is the number of calls of that function.
