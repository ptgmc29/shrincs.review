#!/bin/sh
# TASK-964955 side check: which mutations of the two hex parsers do the crate's own tests catch?
# Each mutant starts from a fresh copy of the pinned tree and runs every test target that builds
# offline here: the lib unit tests and the integration tests in tests/. Argument: a label.
L=$1; O=/work/repro
run() {  # name, file, sed expression
  B=/build/cov_$L; rm -rf $B; cp -a /work/ms $B; cd $B || exit 9
  sed -i "s/^members = .*/members = []/; /^serde_test/d" Cargo.toml
  if [ -n "$2" ]; then sed -i "$3" $2; fi
  d=$(git diff --numstat -- src | tr '\t' ' ')
  CARGO_TARGET_DIR=/build/target_cov cargo test --offline --lib --tests > /tmp/cov.txt 2>&1; e=$?
  r=$(grep "^test result" /tmp/cov.txt | sed 's/; 0 ignored.*//' | tr '\n' ' ')
  f=$(grep -E "^test .* FAILED" /tmp/cov.txt | awk '{print $2}' | tr '\n' ' ')
  echo "$1 | diff: ${d:-none} | exit $e | $r| failed: ${f:-none}"
}
run "M0 pinned tree" "" ""
run "M1 P521Pk parser: a non-hex digit reads as 0 (mr.rs parse_hex)" src/descriptor/mr.rs "/^fn parse_hex/,/^}/ s/        _ => None,/        _ => Some(0),/"
run "M2 ShrincsPk parser: a non-hex digit reads as 0 (mux.rs from_str)" src/descriptor/mux.rs "/^impl FromStr for ShrincsPk/,/^}/ s/            _ => None,/            _ => Some(0),/"
run "M3 P521Pk parser: no uppercase digits" src/descriptor/mr.rs "/^fn parse_hex/,/^}/ {/b'A'..=b'F'/d}"
run "M4 ShrincsPk parser: no uppercase digits" src/descriptor/mux.rs "/^impl FromStr for ShrincsPk/,/^}/ {/b'A'..=b'F'/d}"
run "M5 P521Pk parser: length not checked upward (accepts longer text)" src/descriptor/mr.rs "/^fn parse_hex/,/^}/ s/    if b.len() != N \* 2 {/    if b.len() < N * 2 {/"
run "M6 ShrincsPk parser: length not checked upward" src/descriptor/mux.rs "/^impl FromStr for ShrincsPk/,/^}/ s/        if b.len() != SHRINCS_PUBLIC_KEY_SIZE \* 2 {/        if b.len() < SHRINCS_PUBLIC_KEY_SIZE * 2 {/"
