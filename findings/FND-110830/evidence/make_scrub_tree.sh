#!/bin/sh
# make_scrub_tree.sh <pristine-tree> <new-tree>: copy of the pinned tree in which
# secp521r1_ec_seckey_verify does its work in a separate function that is not
# inlined and then clears 2048 bytes of stack below itself before returning.
# Inserted by line number after checking the blob. <new-tree> must not exist.
# This is an experiment to show one remedy that works, not a proposed patch.
set -e
[ -e "$2" ] && { echo "target exists"; exit 1; }
F=p521/src/p521_impl.h
[ "$(git hash-object "$1/$F")" = 96863a2cd061c76388cd4fe181b1edc6cbefa648 ] || { echo "unexpected blob"; exit 1; }
cp -r "$1" "$2"
# L591 (the local scalar) and L595-596 (parse, clear) are replaced; helpers go before L590.
sed -i '595,596c\    ret = poc_seckey_verify_work(seckey66);\n    poc_stack_scrub();' "$2/$F"
sed -i '591d' "$2/$F"
sed -i '589a\
#if defined(__GNUC__)\
#define POC_NOINLINE __attribute__((noinline))\
#else\
#define POC_NOINLINE\
#endif\
static POC_NOINLINE void poc_stack_scrub(void) {\
    unsigned char pad[2048];\
    secp256k1_memclear_explicit(pad, sizeof(pad));\
}\
static POC_NOINLINE int poc_seckey_verify_work(const unsigned char *seckey66) {\
    p521_scalar sec;\
    int ret = p521_scalar_set_b66_seckey(&sec, seckey66);\
    p521_scalar_clear(&sec);\
    return ret;\
}\
' "$2/$F"
