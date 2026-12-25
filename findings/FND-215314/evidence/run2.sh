#!/bin/sh
# Second run from a fresh extraction of the pinned tree (/work/pin2, git archive of 5365f5e1).
set -u
rm -rf /build/rmd2 /build/r2 && cp -a /work/pin2 /build/rmd2 && mkdir -p /build/r2
for v in std nostd; do
  mkdir -p /build/r2/h-$v
  sed 's#/build/rmd"#/build/rmd2"#; s#\.\./harness/src/main.rs#/work/repro/harness/src/main.rs#; s/name = "h-/name = "r2-/g' /work/repro/h-$v/Cargo.toml > /build/r2/h-$v/Cargo.toml
  (cd /build/r2/h-$v && cargo build --offline 2>&1 | grep -E "^error"; /build/target/debug/r2-$v > /work/repro/out2-$v.txt 2>&1; echo "$v exit $?")
done
cmp /work/repro/out2-std.txt /work/repro/out2-nostd.txt && echo "run2: std and no-std IDENTICAL"
cmp /work/repro/out2-std.txt /work/repro/out-std.txt && echo "run2 equals run1"
/work/repro/mutex-gap.sh /build/rmd2
