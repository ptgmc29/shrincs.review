#!/bin/sh
# run_all.sh -- build and run every variant for one compiler setting.
# Usage: CC=<compiler> OPT=<level> sh run_all.sh <pristine-tree> <fix-tree> <log-tree> <workdir>
# Prints: the two recorder self-checks, the field-level result for the pinned
# source and for the source with the two clears added, and every recorded value
# of an API call whose number of places on the dead stack differs between the
# two builds. The full per-build listings stay in <workdir>/api_*.txt.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
W=$4
mkdir -p "$W"
cp "$HERE/poc_t21.c" "$HERE/poc_api.c" "$W/"
[ -x "$HERE/nonet" ] || cc -O2 -o "$HERE/nonet" "$HERE/nonet.c"
cd "$W"
sh "$HERE/build.sh" "$1" "$2" "$3"
N="$HERE/nonet"
"$N" ./poc_recorder . > recorder.txt
"$N" ./poc_field_pristine . > field_pristine.txt
"$N" ./poc_field_fix . > field_fix.txt
"$N" ./poc_api_pristine . > api_pristine.txt
"$N" ./poc_api_fix . > api_fix.txt
echo "===== ${CC:-cc} ${OPT:--O2} ($(${CC:-cc} --version | head -1))"
grep -A1 "last product" recorder.txt
echo "-- field level, pinned source"
tail -n 3 field_pristine.txt
echo "-- field level, with the two clears added"
tail -n 3 field_fix.txt
echo "-- API level: values whose number of places on the dead stack differs between the two builds"
awk -F': ' '
    /\| call #/ { key = $1; sub(/^ +/, "", key); split($2, w, " "); if (FILENAME == ARGV[1]) p[key] = w[1]; else f[key] = w[1]; keys[key] = 1 }
    END { for (k in keys) if (p[k] + 0 != f[k] + 0) printf "%s: %d place(s) with the pinned source, %d with the two clears added\n", k, p[k] + 0, f[k] + 0 }
' api_pristine.txt api_fix.txt | sort -t'#' -k1,1 -k2,2n
echo "-- outputs (public key, signature, silent payments output) equal in both builds: $(grep 'pubkey\|signature\|silent payments output' api_pristine.txt | cksum | cut -d' ' -f1) $(grep 'pubkey\|signature\|silent payments output' api_fix.txt | cksum | cut -d' ' -f1)"
