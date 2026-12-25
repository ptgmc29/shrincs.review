Evidence for FND-119830. Everything here was written for this record; no file of the examined
library is copied. The programs include the library's source file from a checkout at build time.

shake_residue.c  Calls public functions and reports which 64-bit lanes of the SHAKE256 states they
                 passed through, and which output bytes, are in unused stack memory afterwards.
perm_only.c      The same question for p521_keccak_f1600 alone, with the state in static storage.
run.sh           Builds both under the compiler settings listed in it and prints the reports.
                 Usage: sh run.sh <checkout of rbitcoin-org/libsecp521r1 at 5576d1da...>
nonet.c          Launcher that denies socket system calls (seccomp); run.sh runs every compiler and
                 every test program through it, because no container without network was available.
results.txt      Output of run.sh on x86-64 Linux, gcc 14.2.0, clang 19.1.7 (2026-12-19).

How to read results.txt
  Part 1: lanes of the permutation's result found on the stack after p521_keccak_f1600 returned.
  Part 2: per compiler setting, per public call: lanes found of each state the call passed through
          ("state after a full input block" = after a permutation during absorbing; "final state"
          = after the last permutation, whose first lanes are the output), and how many output
          bytes are found. The first block of each run is a control: four known words are stored
          on purpose and must be found.
  Part 3: two changes that were tried and after which nothing is found.
  Part 4: instruction, jump and stack-store counts of the compiled permutation at gcc -O2 and -O3.
Search values are kept in static storage. A lane counts as found if its 8 bytes occur anywhere in
the 192 KiB below the caller that the call could have used. Output bytes count as found if they are
covered by an 8-byte piece of the output that occurs there.
