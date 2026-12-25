Evidence for FND-120707. Everything here was written for this record; no file of the examined
library is copied. The program includes the library's source file from a checkout at build time.

stack_depth.c  Runs each public call in its own thread on a stack the program allocated and filled
               with a byte pattern, then reports the distance from the top of that stack to the
               lowest byte the call changed, minus the same figure for an empty job.
run.sh         Part 1 prints the frames gcc reports with -fstack-usage (the method the README names).
               Part 2 builds and runs stack_depth.c for three targets and three values of
               P521_WINDOW_A. Usage: sh run.sh <checkout of rbitcoin-org/libsecp521r1 at 5576d1da...>
nonet.c        Launcher that denies socket system calls (seccomp, x86-64 and i386); run.sh runs every
               compiler and test program through it, because no container without network was available.
results.txt    Output of run.sh on x86-64 Linux, gcc 14.2.0 (2026-12-19).

The three targets: x86-64 with the 9x58 field, x86-64 with the 21x25 field
(-DUSE_FORCE_WIDEMUL_INT64, as in the README table), and 32-bit x86 (-m32, which selects 21x25).
