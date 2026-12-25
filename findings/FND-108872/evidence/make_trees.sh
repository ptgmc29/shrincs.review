#!/bin/sh
# make_trees.sh -- prepare the two modified copies of the source tree.
# Usage: make_trees.sh <pristine-tree> <fix-tree> <log-tree>
# <pristine-tree> is a checkout of rbitcoin-org/libsecp521r1 at commit
# 5576d1da62415864b2046e0e208ad63f89d95258; <fix-tree> and <log-tree> must not
# exist yet. Nothing upstream is copied into this evidence directory: the
# changes are inserted by line number, after checking that each file is the
# exact blob the line numbers refer to.
set -e
P=$1; FIX=$2; LOG=$3
[ -e "$FIX" ] || [ -e "$LOG" ] && { echo "target tree already exists"; exit 1; }
chk() { # path blob
    h=$(git hash-object "$P/$1")
    [ "$h" = "$2" ] || { echo "unexpected blob for $1: $h"; exit 1; }
}
chk p521/src/curves/secp521r1_field_mul.h 4a66ff6175dba981248e69ecb83a2524588b5e70
chk p521/src/ecmult_gen_impl.h 4aff7f1cfacda0895129a00726ce293943824a68
chk p521/src/group_impl.h e4879a33d4acb762f2fd5531d3a1b34d925a21b7
chk p521/src/modules/silentpayments/main_impl.h 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6
cp -r "$P" "$FIX"
cp -r "$P" "$LOG"

# fix tree: clear the local array at the end of both 21x25 inner functions
# (after the copy loops that end at L35 and L82). Higher line first.
F="$FIX/p521/src/curves/secp521r1_field_mul.h"
sed -i '82a\    secp256k1_memclear_explicit(t, sizeof(t));' "$F"
sed -i '35a\    secp256k1_memclear_explicit(t, sizeof(t));' "$F"

# log tree: a recorder call before each copy loop (L33, L80), two tag variables,
# and tags around p521_ecmult_gen, p521_ge_impl_set_gej and
# p521_sp_create_shared_secret. Used only to learn which values a call computes.
F="$LOG/p521/src/curves/secp521r1_field_mul.h"
sed -i '79a\    poc_log_fn(t);' "$F"
sed -i '32a\    poc_log_fn(t);' "$F"
sed -i '5a\static void poc_log_fn(const uint32_t *t);\nstatic int poc_phase;\nstatic int poc_in_ss;' "$F"
F="$LOG/p521/src/ecmult_gen_impl.h"
sed -i '111a\    poc_phase = 0;' "$F"
sed -i '57a\    poc_phase = 1;' "$F"
F="$LOG/p521/src/group_impl.h"
sed -i '123a\    poc_phase = 0;' "$F"
sed -i '115a\    poc_phase = 2;' "$F"
F="$LOG/p521/src/modules/silentpayments/main_impl.h"
sed -i '87a\    poc_in_ss = 0;' "$F"
sed -i '75a\    poc_in_ss = 1;' "$F"
