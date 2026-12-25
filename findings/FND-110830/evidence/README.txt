Evidence: words of the secret key on the stack after secp521r1_ec_seckey_verify / _negate
==========================================================================================

Everything here was written for this finding (MIT). Nothing from the reviewed
library is copied: the scripts work on a checkout you supply.

Subject: rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258.

Files
  scan_seckey_api.c   uses only the public header secp521r1.h and links the library
                      object built with the library's own flags. Runs
                      secp521r1_ec_seckey_verify, secp521r1_ec_seckey_negate and
                      secp521r1_ec_seckey_tweak_add, each on its own zero-filled
                      256 KiB stack (makecontext / swapcontext). The key lives in
                      static storage, outside that stack. After each call has
                      returned the stack is searched for the eight full 64-bit
                      words of the key in the library's word order, and for any
                      piece of 8 or more bytes of the 66-byte input.
  run.sh              builds the library object and the scanner for one compiler
                      setting (CC, OPT, WIDE) and runs it
  make_scrub_tree.sh  makes a modified copy of the checkout in which
                      secp521r1_ec_seckey_verify parses the key in a function that
                      is not inlined and clears 2048 bytes of stack below itself
                      before returning (an experiment, inserted by line number)
  nonet.c             launcher that denies socket syscalls (seccomp); the programs
                      were started through it
  results.txt         all output

How to run
  git clone https://github.com/rbitcoin-org/libsecp521r1 lib && git -C lib checkout 5576d1da62415864b2046e0e208ad63f89d95258
  CC=gcc   OPT=-O3 WIDE="" sh run.sh "$PWD/lib" "$PWD/work_gcc_O3"
  CC=clang OPT=-O2 WIDE="" sh run.sh "$PWD/lib" "$PWD/work_clang_O2"
  CC=gcc   OPT=-O2 WIDE="" sh run.sh "$PWD/lib" "$PWD/work_gcc_O2"          (nothing found)
  WIDE="-DUSE_FORCE_WIDEMUL_INT64" selects the build without 128-bit integers.
  sh make_scrub_tree.sh lib lib_scrub && CC=gcc OPT=-O3 WIDE="" sh run.sh "$PWD/lib_scrub" "$PWD/work_scrub"
  Reviewers: this is code written by a contributor; run it only in an isolated
  container without network.

Reading the output
  "key words found: N of 8" counts how many of the eight words occur anywhere on
  the dead stack; "longest run" is the largest number of consecutive key words
  found next to each other. "longest piece of the 66 key bytes: 0" means that
  no copy of the input byte string is there: what is found is the key after the
  library has converted it to words.
  The counts of non-zero bytes can differ by a byte or two between runs (the
  stack also holds addresses, which change with address-space randomisation);
  the word counts do not.

Key
  The secret key is a fixed byte pattern made up in scan_seckey_api.c. It is
  used nowhere else.
