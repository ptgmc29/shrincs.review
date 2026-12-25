#!/bin/sh
# Count jump tables and indirect jumps inside the two words::steps functions of a native .s file.
f=$1
for curve in 4p521 4p384; do
  awk -v c="$curve" '$0 ~ "^_RINvNt.*5words5steps.*" c ".*:$" {p=1} p && /^\s*\.cfi_endproc|^\.Lfunc_end/ {print; p=0} p' "$f" > /tmp/steps.$$.s
  echo "$f $curve: lines $(wc -l < /tmp/steps.$$.s), jump-table refs $(grep -cE '\.LJTI' /tmp/steps.$$.s), indirect jmp/br $(grep -cE 'jmpq?\s+\*|^\s+br\s+x[0-9]+' /tmp/steps.$$.s)"
done
rm -f /tmp/steps.$$.s
