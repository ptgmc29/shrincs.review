/^[A-Za-z_][A-Za-z0-9_]*:/ { fn=$1; sub(":","",fn); next }
/^\.Lfunc_end/ { fn="" }
fn!="" && $1 ~ /^(mul|muls|umull|mla|smull)$/ { m[fn]++ }
fn!="" && $1=="bl" { c[fn]=c[fn] $2 " " }
fn!="" && $1 ~ /^(lsl|lsls|add|adds|adc|adcs|orr|lsr|lsrs)/ { s[fn]++ }
END { for (f in m) printf "  %s mul=%d\n", f, m[f]; for (f in c) printf "  %s calls=%s\n", f, c[f]; for (f in s) if(!(f in m)) printf "  %s shift/add-only=%d\n", f, s[f] }
