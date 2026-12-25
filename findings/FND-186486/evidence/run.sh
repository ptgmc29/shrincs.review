#!/bin/sh
# Build the pinned verifier and four mutants, then run each over the shared vectors and the
# BIP-signed high-counter signatures.
set -e
cd /work
python3 t/tovec.py hs/vectors.json t/shared.txt
[ -s t/bip_high.txt ] || python3 t/gen.py t/bip_high.txt
git hash-object hs/src/crypto/shrincs.cpp bip/shrincs.py hs/vectors.json
mkdir -p build
build() { # name, sed expression ('' for the pinned file)
  mkdir -p build/$1/crypto
  cp hs/src/crypto/shrincs.cpp build/$1/crypto/shrincs.cpp
  if [ -n "$2" ]; then
    sed -i "$2" build/$1/crypto/shrincs.cpp
    if cmp -s hs/src/crypto/shrincs.cpp build/$1/crypto/shrincs.cpp; then echo "mutation $1 did not apply"; exit 2; fi
    diff hs/src/crypto/shrincs.cpp build/$1/crypto/shrincs.cpp || true
  fi
  g++ -std=c++20 -O1 -DDISABLE_OPTIMIZED_SHA256 -Ihs/src -o build/$1/h t/harness.cpp build/$1/crypto/shrincs.cpp hs/src/crypto/sha256.cpp
}
build pinned ''
build drop_high 's/const uint16_t counter{ReadBE16(signature.data())};/const uint16_t counter{signature[1]};/'
build le_counter 's/WriteBE16(tail + 8, counter);/WriteLE16(tail + 8, counter);/'
build cap_255 's/    if (sum != WOTS_C_CONSTANT_SUM) return std::nullopt;/    if (sum != WOTS_C_CONSTANT_SUM || counter > 255) return std::nullopt;/'
build full_adrs 's/hasher.Write(packed.data(), 10)/hasher.Write(packed.data(), packed.size())/'
for m in pinned drop_high cap_255 le_counter full_adrs; do
  for v in shared bip_high; do
    echo "== $m on $v"; build/$m/h t/$v.txt | grep -E "DIFF|SUMMARY|FLIP" || true
  done
done
