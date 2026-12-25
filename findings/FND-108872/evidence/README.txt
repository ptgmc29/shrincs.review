Evidence for the finding on the 21x25 p521_fe_mul_inner / p521_fe_sqr_inner local array
=======================================================================================

Everything here was written for this finding (MIT). Nothing from the reviewed
library is copied: the scripts work on a checkout you supply.

Subject: rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258,
file p521/src/curves/secp521r1_field_mul.h (blob 4a66ff6175dba981248e69ecb83a2524588b5e70),
lines 5-83: the functions used when the field has 21 limbs of 25 bits.

Files
  poc_t21.c      field-level test and recorder; includes the library as one
                 translation unit, the way the library's own tests do
  poc_api.c      public-API test; uses only the installed headers and links the
                 library object built with the library's own flags
  make_trees.sh  makes two modified copies of the checkout by line number:
                 "fix" (one clear added at the end of each of the two functions)
                 and "log" (a recorder, used only to learn which values a call computes)
  build.sh       builds the library objects and the five programs
  run_all.sh     builds and runs everything for one compiler setting
  nonet.c        small launcher that denies socket syscalls (seccomp); the test
                 programs were started through it
  results.txt    output of run_all.sh for ten compiler settings

Method
  Each test job runs on its own zero-filled 512 KiB stack (makecontext /
  swapcontext). When the job has returned, nothing on that stack is in use, so
  every non-zero byte is a leftover. The stack is searched for the limbs of
  field values: the key is limbs 2..19 (72 bytes); a hit is extended to limbs
  1, 0 and 20, because a compiler may keep some limbs in registers.

  Field level (poc_t21.c): a job multiplies (or squares) fixed inputs through
  the library's own out-of-line p521_fe_impl_mul / p521_fe_impl_sqr, then clears
  the result and the inputs with p521_fe_clear and returns. The expected result
  is computed beforehand on the ordinary stack. Control: the same with
  p521_fe_normalize, whose local array is cleared at field_21x25_impl.h L67.

  API level (poc_api.c): secp521r1_keypair_create, secp521r1_schnorrsig_sign,
  secp521r1_silentpayments_sender_create_outputs and secp521r1_context_randomize
  each run once on a fresh stack with fixed test inputs. The recorder build runs
  the identical calls and writes every product and square they compute, with a
  tag saying whether it was made inside p521_ecmult_gen, inside p521_ge_set_gej
  or inside p521_sp_create_shared_secret. The dead stack is then searched for
  each recorded value. The run is done twice, with the library object from the
  unmodified checkout and with the one from the "fix" tree; a value found with
  the first and not with the second is on the stack only because of the array.
  The recorder also checks two identities itself: the last product inside
  p521_sp_create_shared_secret is the y coordinate of the shared-secret point,
  and the last product of secp521r1_context_randomize is the y coordinate
  stored in the context as ge_offset.

How to run
  git clone https://github.com/rbitcoin-org/libsecp521r1 lib && git -C lib checkout 5576d1da62415864b2046e0e208ad63f89d95258
  sh make_trees.sh lib lib_fix lib_log
  CC=gcc OPT=-O2 sh run_all.sh "$PWD/lib" "$PWD/lib_fix" "$PWD/lib_log" "$PWD/work_gcc_O2"
  CC=clang OPT=-O2 sh run_all.sh "$PWD/lib" "$PWD/lib_fix" "$PWD/lib_log" "$PWD/work_clang_O2"
  (CC="gcc -m32" gives a native 32-bit build; it needs the 32-bit C library.)
  Reviewers: this is code written by a contributor; run it only in an isolated
  container without network.

Repeatability
  The lines about limb images (found or not, how many limbs, how many places)
  are the same on every run. The counts of "non-zero bytes" can differ by a
  byte or two between runs of the same binary: the dead stack also holds
  return addresses and pointers, and how many of their bytes are zero changes
  with address-space randomisation. The distances from the stack top do not
  depend on it.

Keys
  All secret keys, seeds and messages are fixed byte patterns made up in these
  files. They are used nowhere else.
