Evidence for FND-125301
=======================

Subject: rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (read-only checkout).
Nothing in this directory is copied from that repository, except the few context lines inside mul32x32.patch
(MIT licence, Copyright the libsecp256k1 / libsecp521r1 contributors). All programs here were written for this
finding and are MIT licensed like the rest of this repository.

Files
-----
ctpath.c        Includes the library as one translation unit. "ctpath <function-number> <seed>" derives the secret
                inputs from the seed and runs one library function between trace_begin() and trace_end().
                "ctpath list" prints the function numbers. Functions used here: 0 fe_normalize, 3 fe_add, 6 fe_mul,
                7 fe_sqr, 8 fe_half, 9 fe_inv, 10 fe_cmov, 21-23 scalar parsing, 25 scalar_add, 27 scalar_mul,
                29 scalar_negate, 31 scalar_inverse, 37 scalar_cmov, 66 wide reduction of 66 random bytes,
                69 scalar_mul with a fixed public first operand, 70 secp521r1_ec_seckey_tweak_mul with a fixed public
                tweak, 71 secp521r1_ec_pubkey_create.
mini.c, mini/   A small runtime (start code, write/exit system calls, memcpy, a printf for %s and %d, a bump
                allocator) so that the program runs as a static Linux program without a C library. With
                MINI_USE_COMPILER_RUNTIME the 64-bit arithmetic routines are NOT taken from this file but from the
                compiler's own libgcc, which is what the experiments are about.
m0build.sh      Builds ctpath.c for a Cortex-M0 (or another CPU via CPU=...) with a given compiler and links it with
                arm-none-eabi-gcc's libgcc for that CPU.
m0run.py        Runs such a binary under "qemu-arm -one-insn-per-tb -d exec,nochain", which logs the address of every
                executed instruction (read through a pipe, nothing is stored), and prints per function: number of
                different instruction sequences over the inputs; the same with all addresses inside __aeabi_lmul
                removed; cycles by the Cortex-M0 manual's instruction timings; calls of __aeabi_lmul; how often the
                four instructions after its "bls" ran; and whether cycles - 2*carries is one constant.
selfcheck.c/.sh Prints results of the measured operations from a native build and from the Cortex-M0 build; they
                must be identical.
mul32x32.patch  Experiment: p521_mul64's four products formed from 16x16 products. Apply to a scratch copy and pass
                its path as SCRATCH=... to run_all.sh.
run_all.sh      Runs E0 to E8 and prints results.txt.
results.txt     Complete output of run_all.sh on x86-64 Debian 13 (arm-none-eabi-gcc 14.2.1, clang 19.1.7,
                qemu-arm 10.0.13).

How to read results.txt
-----------------------
E0   disassembly of __aeabi_lmul from the toolchain's libgcc for ARMv6-M: one conditional branch (bls) on a
     comparison of two partial sums, skipping four instructions.
E0b  number of calls of that routine in the library object, per function, at four optimisation levels.
E1   gcc -O2, 100 secret inputs per function. Field and scalar helpers without multiplication: 1 sequence.
     fe_mul / fe_sqr: 441 / 231 calls of the routine, carry path never taken, 1 sequence. scalar_mul,
     seckey_tweak_mul, fe_inv, scalar_inverse: 100 sequences for 100 inputs, 1 with the routine masked.
E2   the same at -O1, -O3, -Os with 20 inputs.
E3   secp521r1_ec_pubkey_create for 4 secret keys: 4 sequences, 1 with the routine masked.
E4   control: built for a Cortex-M3, no call of the routine, 1 sequence everywhere.
E5   scratch copy with mul32x32.patch: the scalar functions take 1 path; fe_inv (not patched) still varies.
E6   clang 19 -O2 linked with the same libgcc: the same dependence; what remains in the scalar functions after
     masking the routine is the separate matter reported in FND-122570.
E7   the scalar parsing functions call the routine 10 times and never reach its carry path.
E8   the Cortex-M0 build and a native build print the same 24 result lines.

Reproduce
---------
  apt-get install gcc-arm-none-eabi clang qemu-user python3
  git clone the library, check out the commit above, set LIB to its path
  cp -r $LIB /tmp/scratch_lib && (cd /tmp/scratch_lib && patch -p1 < mul32x32.patch)
  SCRATCH=/tmp/scratch_lib bash run_all.sh > results.txt 2>&1        (about 10 minutes on 8 cores)

Limits
------
Instruction stream from user-mode emulation of ARMv6-M code; cycles computed from the manual's timings with a
single-cycle multiplier; no hardware, no power traces, no key recovery. One toolchain package.
