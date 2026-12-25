#!/bin/sh
# usage: cc_one.sh <name> <compiler...> -- extra flags
name=$1; shift
$@ -S -O2 -ffreestanding -fno-builtin -std=c89 -I/home/claude/w/ev/stubs -I/home/claude/w/libsecp521r1/p521/include -I/home/claude/w/libsecp521r1/p521/src -I/home/claude/w/libsecp521r1/src -DECMULT_WINDOW_SIZE=4 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_SILENTPAYMENTS /home/claude/w/libsecp521r1/p521/src/secp521r1.c -o /home/claude/w/ev/out_$name.s 2> /home/claude/w/ev/err_$name.txt; echo "$name rc=$? lines=$(wc -l < /home/claude/w/ev/out_$name.s 2>/dev/null) errs=$(grep -c 'error' /home/claude/w/ev/err_$name.txt)"
