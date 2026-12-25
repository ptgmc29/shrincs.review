Evidence for FND-122570 (own work, MIT). Nothing here is copied from the library under review.

Subject: rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (read only).

Files
  ctflow.c        Harness. Includes the library as one translation unit and runs the secret-handling steps
                  of signing, pre-signing, key tweaking and re-blinding on inputs derived from a seed. Stages
                  are bracketed by mark() / mark_end(). Stage 20 is the positive control (the library's
                  variable-time multiplication on the secret nonce).
  flow.py         Runs a build of ctflow.c under qemu-user with "-d exec,nochain", cuts the block log at the
                  markers and compares the stages of seed 1 with those of the other seeds ("secrets" column),
                  and of valid input with zero input and with input equal to the group order ("flags"
                  column, stages 10-17 only).
  subb_paths.c    Calls p521_scalar_add(d, offset, k) for many k and prints offset and k.
  subb_paths.py   Relates the block sequence of each call to the 18 borrow bits of (k + offset) - n, which it
                  computes itself from the printed values.
  subb_sites.py   Lists the blocks executed in only some calls and the predicate each one follows.
  m0_add.c, m0.ld Bare-metal program for a Cortex-M0 (qemu-system-arm -M microbit): 200 calls of
                  p521_scalar_add, own start-up code and linker script.
  m0_cycles.py    Cuts the one-instruction-per-line log of that run per call and adds up cycles with the
                  instruction timings of the Cortex-M0 Technical Reference Manual.
  nonet.c         Launcher that denies socket system calls (seccomp). Everything is run through it.
  run.sh          The commands. LIB=<checkout of the library> bash run.sh [1 2 3 4]
                    part 1  trace comparison across targets, compilers and optimisation levels
                    part 2  p521_scalar_add: paths against borrow bits; the branch in the disassembly
                    part 3  Cortex-M0 objects: conditional branches attributed to the borrow helper (not run)
                    part 4  two rewrites of the helper in scratch copies; trace comparison and library tests
                    part 5  Cortex-M0 system emulation: instruction sequences and cycle counts per call
                    part 6  the library's own test_verify.c on the two affected builds
                    part 7  the method against Valgrind on 32-bit x86 (one validity-flag site, same line)
  results.txt     Output of "bash run.sh" and "bash run.sh 6 7" on the machine described there.

How to read a row of part 1
  <target>_<compiler>_<level> | N blocks | secrets: A differing stage(s) over 3 seed pairs; control differed
  in 3 of 3 pairs | flags: class 1: B; class 2: C
  A is the number of (stage, seed pair) combinations whose block logs differ although only the secret values
  differ: 19 stages times 3 pairs, so at most 57. A = 0 means one path for all secrets. The control must
  differ in every pair. Stages 4, 5 and 9 are field arithmetic only; stage 17 has no seed-dependent
  input. B and C count stages (of 8) whose log differs between a valid secret input and a
  zero input (class 1) or an input equal to the group order (class 2).

Notes
  - qemu-user logs which blocks run; it is not cycle-accurate. No timing was measured.
  - Thumb-1 rows are ARMv5T Thumb code on a Linux ABI. The Cortex-M0 objects of part 3 are not executed.
  - Compiling with the compiler under test and linking with the cross gcc is deliberate: clang's own link
    step picked up host start files on the machine used.
  - The scratch copies of part 4 are made under the work directory, outside any repository.
