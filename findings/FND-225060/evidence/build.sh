#!/bin/sh
# Rebuild of the model run. Needs: git, python3, clang (used: Ubuntu clang 18.1.3, x86-64 host).
set -e
C=5576d1da62415864b2046e0e208ad63f89d95258
git clone --filter=blob:none --no-checkout https://github.com/rbitcoin-org/libsecp521r1 && git -C libsecp521r1 checkout -q $C
for d in pristine inst; do mkdir -p $d && git -C libsecp521r1 archive $C p521/src p521/include src | tar -x -C $d; done
python3 instrument.py inst
DEFS="-DUSE_FORCE_WIDEMUL_INT64 -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_HD -DENABLE_MODULE_SILENTPAYMENTS"
for v in pristine inst; do
  clang -O1 -std=gnu99 -w $DEFS -include model.h -I. -I$v/p521/include -I$v/p521/src -I$v/src harness.c model.c \
        $v/p521/src/precomputed_ecmult.c $v/p521/src/precomputed_ecmult_gen.c -o h_$v
  ./h_$v > run_$v.txt
done
# the instrumented build must compute the same results as the pristine one
diff <(grep -E '^(RESULT|ok)' run_pristine.txt) <(grep -E '^(RESULT|ok)' run_inst.txt) && echo "results identical"
grep '^COUNT' run_inst.txt
