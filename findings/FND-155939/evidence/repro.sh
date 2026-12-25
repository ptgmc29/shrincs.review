#!/usr/bin/env bash
# Reproduces all four test/wots/wots.c KAT parser and harness defects on
# SHRINCS/libshrincs commit 0c572e747430af5a4fa7ddd7d3089fdffeb59d7d (tutorial).
# Usage: bash repro.sh /path/to/libshrincs-git-repo
set -euo pipefail

REPO="${1:?pass path to SHRINCS/libshrincs checkout containing commit 0c572e74}"
COMMIT="0c572e747430af5a4fa7ddd7d3089fdffeb59d7d"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/src" "$TMP/include" "$TMP/test/wots/vectors"
for f in \
  include/sha256.h include/thash.h include/util.h include/wots.h \
  src/sha256.c src/thash.c src/util.c src/wots.c \
  test/common.h test/common.c test/wots/wots.c test/wots/vectors/wotsc.kat
do
  git -C "$REPO" show "${COMMIT}:${f}" > "$TMP/$f"
done

echo "=== Blob verification ==="
git -C "$REPO" rev-parse "${COMMIT}:test/wots/wots.c"

cat > "$TMP/harness.c" <<'CEOF'
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "test/wots/wots.c"

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    if (strcmp(argv[1], "missing") == 0) {
        int kat_n = -1;
        int rc = run_wots_kat("/nonexistent/wotsc.kat", &kat_n);
        printf("missing_file: rc=%d kat_n=%d (run_wots_tests L545-546 treats rc==0 as SKIP, failures+=0)\n", rc, kat_n);
        return 0;
    }
    if (strcmp(argv[1], "overread") == 0) {
        char *buf = malloc(1);
        if (!buf) return 3;
        buf[0] = '\0';
        uint8_t out[16];
        int rc = kat_hex_decode(buf, out, 16);
        printf("overread: rc=%d\n", rc);
        free(buf);
        return 0;
    }
    int kat_n = -1;
    int rc = run_wots_kat(argv[1], &kat_n);
    printf("run_wots_kat(%s): rc=%d kat_n=%d\n", argv[1], rc, kat_n);
    return 0;
}
CEOF

gcc -std=c99 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -D_DEFAULT_SOURCE=1 \
  -I"$TMP/include" -I"$TMP/test" -I"$TMP" \
  "$TMP/harness.c" "$TMP/src/sha256.c" "$TMP/src/thash.c" "$TMP/src/util.c" "$TMP/src/wots.c" "$TMP/test/common.c" \
  -o "$TMP/repro_asan"

gcc -std=c99 -O1 -g -D_DEFAULT_SOURCE=1 \
  -I"$TMP/include" -I"$TMP/test" -I"$TMP" \
  "$TMP/harness.c" "$TMP/src/sha256.c" "$TMP/src/thash.c" "$TMP/src/util.c" "$TMP/src/wots.c" "$TMP/test/common.c" \
  -o "$TMP/repro_vg"

echo "=== 1. ASan: 1-byte past-NUL heap over-read in kat_hex_decode (L305) ==="
set +e
"$TMP/repro_asan" overread 2>&1
echo "ASAN_EXIT=$?"
set -e

echo "=== 2. Valgrind: uninitialized stack read on pk-only stanza (L422-429 -> L514/L367) ==="
printf "pk = 00000000000000000000000000000000\n" > "$TMP/uninit.kat"
set +e
valgrind --track-origins=yes --error-exitcode=42 "$TMP/repro_vg" "$TMP/uninit.kat" 2>&1
echo "VG_EXIT=$?"
set -e

echo "=== 3. Silent truncation + trailing garbage on counter & hex + ignored unknown field ==="
head -n 18 "$TMP/test/wots/vectors/wotsc.kat" > "$TMP/malformed.kat"
sed -i 's/^counter = \([0-9]*\)/counter = \1GARBAGE_IGNORED/' "$TMP/malformed.kat"
sed -i 's/^sk_seed = \(.*\)/sk_seed = \1TRAILING_GARBAGE/' "$TMP/malformed.kat"
printf "\nsk_seed = 00000000000000000000000000000000\nunknown_field = deadbeef\n" >> "$TMP/malformed.kat"
"$TMP/repro_asan" "$TMP/malformed.kat"

echo "=== 4. Fail-open missing vector file (rc=0 -> SKIP with 0 failures) ==="
"$TMP/repro_asan" missing
