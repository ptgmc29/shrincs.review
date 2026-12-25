#!/bin/sh
# $1: root of a pinned extraction (notes/000002-fast-p521-p384/code/small inside); $2: output file
set -u
cd "$1/notes/000002-fast-p521-p384/code/small" && make -s OUT=/tmp/b build/../../tmp/b/libfastp.a >/dev/null 2>&1; make -s OUT=/tmp/bld$$ /tmp/bld$$/libfastp.a 2>&1 | tail -3
cc -O1 -std=c99 -D_DEFAULT_SOURCE -Ic -o /tmp/dp$$ /work/repro/digest_pad.c /tmp/bld$$/libfastp.a && /tmp/dp$$ > "$2"
grep -v "^  s" "$2" | grep -E "init|sign |lead65|==|verify sig\((h64|lead66|lead65|trail66)\) with digest (h64|lead66|lead65|trail66)"
