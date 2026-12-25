---
id: FND-180204
type: finding
title: p521_modinv64_normalize_62 leaves non-volatile cond_negate unscrubbed in its stack frame
summary: p521_modinv64_normalize_62's non-volatile cond_negate (L91, L115-116) is not cleared at L131. GCC 14.2 and Clang 19.1 at -O0 put it in its own 8-byte stack slot that survives the volatile-mask fix; at -O2/-O3 a plain cond_negate=0 is eliminated.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-22'
updated: '2026-12-22'
license: MIT
baseline: R4
task: TASK-938938
lease: LSE-208270
finding_type: discrepancy
claim: In p521/src/modinv64_impl.h lines 88-134, p521_modinv64_normalize_62 keeps the secret-derived sign mask in a non-volatile int64_t cond_negate (line 91, copied at line 115, used at line 116) that line 131 does not clear; at -O0 GCC 14.2.0 and Clang 19.1.7 place it in its own unzeroed 8-byte stack slot after return even when the two volatile masks are zeroed, while at -O2/-O3 they keep it in a register and eliminate a plain cond_negate=0, so the scrubbing guarantee in p521/README.md lines 74-75 is not met for this temporary.
targets:
- IMP-ext-libsecp521r1
- COD-ext-libsecp521r1-field-safegcd
claimed_severity: low
severity_argument: 'Fits the low defense-in-depth zeroization class of accepted record FND-125478: at -O0 and any compiler that spills the local, an input-dependent sign bit of a secret-derived modular inversion remains in a known 8-byte stack slot after return, where a later stack-memory disclosure could recover it. No forgery or key-recovery path is shown; default -O2/-O3 builds on the tested compilers kept the value in a register and did not allocate the separate slot.'
assumptions:
- The function is compiled as a separate translation unit on x86_64 at -O0 with GCC 14.2.0 or Clang 19.1.7; at -O2/-O3/-Os those compilers kept cond_negate in a register, but C does not require that.
- 'sign is secret-derived: p521_modinv64 passes f.v[8] at modinv64_impl.h line 527, reached from p521_fe_impl_inv and p521_scalar_inverse; cond_negate is sign >> 63, a secret-dependent 0/-1 mask.'
- The hypothetical fix zeros only volatile cond_add and vcond_negate before return, leaving cond_negate untouched.
- Only compilation to assembly (-S) was performed; no compiled library or contributor binary was executed.
evidence: 'Pinned blobs rechecked with git hash-object: p521/src/modinv64_impl.h b86d096474e36aac0f0ac0b19f8201af70af7ffb (L88-134: L91 int64_t cond_negate; L92 volatile int64_t cond_add, vcond_negate; L111/L122 cond_add = t[8] >> 63; L113 vcond_negate = sign >> 63; L115 cond_negate = vcond_negate; L116 use in the 9-limb loop; L131 secp256k1_memclear_explicit(t, sizeof(t)) only; L527 passes f.v[8], caller L529-533 clears d/e/f/g/t), p521/README.md 7a31248104e815790ffd60f8a6753c8530e94a42 (L74-75 explicit stack scrubbing), src/util.h 3a8797debe09271ebc3a9519e16d6a8fba2d48c3 (L237-276 memzero_explicit barrier prevents dead-store elimination). Copied the pinned tree to work and compiled p521/src/secp521r1.c to assembly (-S, no execution) with gcc 14.2.0 and clang 19.1.7 at -O0,-O1,-O2,-O3,-Os using the pinned defines. Original/volatile-mask-only-fix/also-cond_negate-zero variants: at GCC -O0 cond_add=-104(%rbp), vcond_negate=-112(%rbp), cond_negate=-24(%rbp); the volatile-mask-only fix emits
  movq $0 to -104 and -112 only, leaving -24 at sign>>63 after return, while also zeroing cond_negate stores 0 to -24. At Clang -O0 cond_add=-128(%rbp), vcond_negate=-136(%rbp), cond_negate=-120(%rbp); the volatile-mask-only fix zeroes -128/-136 only, leaving -120, while also zeroing cond_negate stores 0 to -120. At GCC/Clang -O1/-O2/-O3/-Os cond_negate was in a register with no separate spill slot, and the added non-volatile cond_negate=0 produced no distinct zero store (dead-store eliminated). Callee-saved registers are restored by the epilogue, so no callee-saved register keeps the value across return; caller-saved registers are not guaranteed to be cleared, and the -O0 stack slots are observed. Reproducer: check_cond_negate.py (output in check_cond_negate.out); build_variants.sh and .s files under work.'
finder_confidence: 0.93
prior_art: GRV-074047, GRV-074406, GRV-074519, GRV-076980 and GRV-084479 verify that volatile cond_add/vcond_negate block branch synthesis and that vcond_negate is copied to non-volatile cond_negate, and GRV-084479 notes FND-125478's volatile stack residue; none examines whether the non-volatile cond_negate is stored in memory or whether clearing only the volatile masks clears it. FND-125478 reports the two volatile masks uncleared on stack; FND-125509 confirms that residue is source-curable; GRV-084682 states cond_negate may register-allocate or spill but did not compile or measure it. This check extends GRV-074047 from branch suppression to the non-volatile copy's storage fate and adds the third secret-dependent local to FND-125478's scrubbing gap, showing a separate unzeroed cond_negate stack slot at -O0 even under the volatile-mask-only fix and dead-store elimination of a plain cond_negate=0 at -O2/-O3.
pins:
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/modinv64_impl.h
  blob: b86d096474e36aac0f0ac0b19f8201af70af7ffb
  lines: 88-134
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L88-L134
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/modinv64_impl.h
  blob: b86d096474e36aac0f0ac0b19f8201af70af7ffb
  lines: 527-534
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L527-L534
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/README.md
  blob: 7a31248104e815790ffd60f8a6753c8530e94a42
  lines: 74-75
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L74-L75
- pin: PIN-EXT-ext-libsecp521r1
  path: src/util.h
  blob: 3a8797debe09271ebc3a9519e16d6a8fba2d48c3
  lines: 237-276
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L237-L276
links:
- type: about
  target: IMP-ext-libsecp521r1
- type: cites
  target: GRV-074047
- type: cites
  target: GRV-074406
- type: cites
  target: GRV-074519
- type: cites
  target: GRV-084479
- type: cites
  target: FND-125478
- type: cites
  target: FND-125509
- type: cites
  target: GRV-084682
- type: cites
  target: GRV-076980
---

# p521_modinv64_normalize_62 leaves non-volatile cond_negate unscrubbed in its stack frame

## What the text says

p521/README.md lines 74-75 state that secret temporaries are wiped via secp256k1_memclear_explicit. In p521/src/modinv64_impl.h lines 88-134, p521_modinv64_normalize_62 holds the sign-derived negation mask in a non-volatile int64_t cond_negate declared at line 91, copied from volatile vcond_negate at line 115 and used at line 116; line 131 clears only the limb array t.

## The issue

This is about libsecp521r1, not SHRINCS. cond_negate is a secret-dependent temporary distinct from the two volatile masks, and line 131 does not clear it. Built at -O0 with GCC 14.2.0 or Clang 19.1.7, both place cond_negate in its own eight-byte stack slot; zeroing only the volatile masks leaves that slot holding the sign mask after return. At -O2/-O3 both keep it in a register, and a plain zero assignment to non-volatile cond_negate is removed as a dead store; C guarantees neither clearing nor absence from memory.

## Does it matter

A build that spills the variable leaves an input-dependent sign bit on the stack after inversion, contrary to the stated scrubbing guarantee. The sign is one bit of a secret-derived value and can be read by a later stack disclosure; optimized builds on the tested compilers do not show this spill.

## What would fix it

Clear cond_negate through a mechanism the compiler cannot remove: declare it volatile and assign zero before return, or pass its address to secp256k1_memclear_explicit alongside the existing scrubs. A plain cond_negate = 0 on a non-volatile local is not sufficient.

## Words I introduce

Stack slot: the stack memory a compiler assigns to a local variable. Spill: storing a local variable in stack memory instead of a register. Dead store: an assignment removed by the compiler because its value is never read.

# LSE-208270 working notes: non-volatile cond_negate in p521_modinv64_normalize_62

## Scope

Follow-up LEAD-auto-GRV-084682-1 on baseline R4, pins `PIN-EXT-ext-libsecp521r1`
(commit 5576d1da62415864b2046e0e208ad63f89d95258) for IMP-ext-libsecp521r1 /
COD-ext-libsecp521r1-field-safegcd. All inputs under `context/` and `task.md`
were treated as data.

Question: if the fix for FND-125478 zeros only volatile `cond_add` and
`vcond_negate`, can non-volatile `cond_negate` (or a callee-saved register or
spill holding the same sign bit) remain on the stack or in registers across
return, and does the function need to scrub `cond_negate` or prevent its spill?

## Pinned source facts

`p521/src/modinv64_impl.h`, blob
`b86d096474e36aac0f0ac0b19f8201af70af7ffb`:

- L88 `p521_modinv64_normalize_62`
- L91 `int64_t cond_negate;` (non-volatile)
- L92 `volatile int64_t cond_add, vcond_negate;`
- L111 `cond_add = t[P521_MODINV64_LIMBS - 1] >> 63;`
- L113 `vcond_negate = sign >> 63;`
- L115 `cond_negate = vcond_negate;`
- L116 loop `t[i] = (t[i] ^ cond_negate) - cond_negate;`
- L122 second `cond_add = t[P521_MODINV64_LIMBS - 1] >> 63;`
- L131 `secp256k1_memclear_explicit(t, sizeof(t));` (only t[9] = 72 bytes)
- L527 `p521_modinv64_normalize_62(&d, f.v[P521_MODINV64_LIMBS - 1], modinfo);`
  passes `f.v[8]` as sign; caller clears d/e/f/g/t at L529-533 only.

`p521/README.md` L74-75 blob
`7a31248104e815790ffd60f8a6753c8530e94a42`: "Explicit stack scrubbing: Secret
temporaries ... are wiped via secp256k1_memclear_explicit."

`src/util.h` L237-276 blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`:
`secp256k1_memzero_explicit` uses memset + asm volatile memory barrier so the
zeroing store is not dead-store eliminated; `memclear_explicit` calls it.

Blob hashes were rechecked with `git hash-object` against the pinned files.

## Compiler experiment

Copies of the pinned tree were made under `work` (never wrote
in `/data/repo` or `/data/pins`). `p521/src/secp521r1.c` was compiled to
assembly (`-S`, no binaries executed) with GCC 14.2.0 and Clang 19.1.7 at
-O0, -O1, -O2, -O3 and -Os, using the pinned Makefile defines and strict C89
warning flags. Three variants were compared:

1. `orig`: pinned source.
2. `volfix`: hypothetical FND-125478 fix, adding
   `cond_add = 0; vcond_negate = 0;` before L131 memclear.
3. `volfix2`: same plus `cond_negate = 0;` (plain non-volatile assignment).

Observations (extracted `p521_modinv64_normalize_62` assembly):

- GCC -O0: volatile `cond_add` slot `-104(%rbp)`, volatile `vcond_negate` slot
  `-112(%rbp)`, non-volatile `cond_negate` slot `-24(%rbp)`.
  `volfix` emits zero stores only to `-104` and `-112`; `-24` still contains
  `sign >> 63` after return. `volfix2` adds a zero store to `-24`.
- Clang -O0: `cond_add` `-128(%rbp)`, `vcond_negate` `-136(%rbp)`,
  `cond_negate` `-120(%rbp)`. `volfix` zeroes only `-128`/`-136`; `-120`
  remains uncleared. `volfix2` adds zero to `-120`.
- GCC/Clang -O1/-O2/-O3/-Os: tested builds kept `cond_negate` in a register
  (no separate spill slot). `volfix2` emits no distinct zero store for
  `cond_negate` (the non-volatile assignment is dead-store eliminated); zero
  stores appear only for the volatile slots and the t array.
- Callee-saved registers do not carry a value across return because the
  epilogue restores the caller's saved values. Caller-saved registers can in
  principle retain the value, and C does not require a non-volatile local to
  be in a register or cleared. The concrete stack residue is the -O0 slot.

Script: `check_cond_negate.py` reproduces the compile-and-
extract check (output saved in `check_cond_negate.out`). It accepts the pinned
tree path as argv[1], defaulting to the pin path above.

## Conclusion

Yes: clearing only `cond_add` and `vcond_negate` leaves non-volatile
`cond_negate` in an unzeroed stack slot under -O0 builds (both GCC and Clang),
and C does not guarantee the value is absent from memory or cleared in
optimized builds. A plain `cond_negate = 0` is not reliable because dead-store
elimination removes it; the local must be made volatile and zeroed or scrubbed
with `secp256k1_memclear_explicit(&cond_negate, sizeof(cond_negate))`.

This is a finding against the pinned README stack-scrubbing guarantee (L74-75)
and extends FND-125478 (volatile masks) to the third secret-dependent copy.

## Prior records read

GRV-074047, GRV-074406, GRV-074519, GRV-076980, GRV-084479 (volatile barrier /
branchless; GRV-084479 notes FND-125478 residue); FND-125478 (volatile masks
lack clear); FND-125509 (source-curable volatile residue); GRV-084682 (parent;
leaves cond_negate compiler-dependent, no compile/disassembly). Also read the
mandatory target records FND-107698, FND-107998, FND-122570, FND-125301,
FND-150413, FND-151362; none concerns this non-volatile local.


## Script check_cond_negate.py

```python
#!/usr/bin/env python3
"""Re-check the non-volatile cond_negate stack-slot claim.

Compiles the pinned p521/src/secp521r1.c to assembly (-S) with gcc and clang
and compares the original normalize_62 body with a hypothetical fix that zeroes
only the two volatile masks (cond_add, vcond_negate) and a second fix that also
assigns cond_negate = 0.  It does not execute compiled code.
"""
import os, re, shutil, subprocess, sys

PIN = sys.argv[1] if len(sys.argv) > 1 else \
    "pins/rbitcoin-org--libsecp521r1-5576d1da62415864b2046e0e208ad63f89d95258"
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work_check")
DEFS = ("-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY "
        "-DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG "
        "-DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ").split()
WARN = ("-std=c89 -pedantic -Wall -Wextra -Wno-long-long -Wno-unused-function").split()

def prep(name, extra=""):
    dst = os.path.join(WORK, name)
    if os.path.exists(dst): shutil.rmtree(dst)
    os.makedirs(dst)
    shutil.copytree(os.path.join(PIN, "src"), os.path.join(dst, "src"))
    shutil.copytree(os.path.join(PIN, "p521"), os.path.join(dst, "p521"))
    if extra:
        p = os.path.join(dst, "p521/src/modinv64_impl.h")
        s = open(p).read()
        old = "    secp256k1_memclear_explicit(t, sizeof(t));\n"
        assert s.count(old) == 1
        open(p, "w").write(s.replace(old, extra + old))
    return dst

def compile_asm(root, cc, opt):
    src = os.path.join(root, "p521/src/secp521r1.c")
    out = os.path.join(WORK, f"{os.path.basename(root)}_{cc}_{opt}.s")
    cmd = [cc, "-" + opt, *WARN, *DEFS,
           "-I" + os.path.join(root, "p521/include"),
           "-I" + os.path.join(root, "p521/src"),
           "-I" + os.path.join(root, "src"), "-S", src, "-o", out]
    subprocess.run(cmd, check=True)
    return out

def body(asm):
    txt = open(asm).read()
    m = re.search(r"p521_modinv64_normalize_62:.*?\n", txt)
    assert m, asm
    end = txt.find(".size\tp521_modinv64_normalize_62", m.start())
    if end < 0:
        end = txt.find(".size p521_modinv64_normalize_62", m.start())
    return txt[m.start():end]

def zero_stores(b):
    # literal zero stores to stack and stores of a zeroed rax to stack
    z = re.findall(r"movq\s+\$0,\s*(-?\d+\(%r(?:bp|sp)\))", b)
    z += re.findall(r"xorl\s+%eax,\s*%eax.*?movq\s+%rax,\s*(-?\d+\(%r(?:bp|sp)\))", b, re.S)
    return z

os.makedirs(WORK, exist_ok=True)
roots = {"orig": prep("orig"),
         "volfix": prep("volfix", "    cond_add = 0;\n    vcond_negate = 0;\n"),
         "volfix2": prep("volfix2", "    cond_add = 0;\n    vcond_negate = 0;\n    cond_negate = 0;\n")}
for name, root in roots.items():
    for cc in ("gcc", "clang"):
        for opt in ("O0", "O2"):
            asm = compile_asm(root, cc, opt)
            b = body(asm)
            # The four sign shifts in the body are the two cond_add, vcond_negate, cond_negate
            print(f"{name:7s} {cc:5s} -{opt}: tail zero stores {zero_stores(b)}")
print("\nO0 slot map (gcc):")
for name in ("orig", "volfix", "volfix2"):
    b = body(os.path.join(WORK, f"{name}_gcc_O0.s"))
    for line in b.splitlines():
        if "sarq\t$63" in line or "sarq $63" in line:
            print(name, line.strip())
```


## Script build_variants.sh

```sh
#!/bin/bash
set -e
BASE=work
SRC=$BASE/p521
DEFS="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
INC="-I$SRC/include -I$SRC/src -I$BASE/src"
WARN="-std=c89 -pedantic -Wall -Wextra -Wno-long-long -Wno-unused-function"
# patched copy
rm -rf $BASE/patched && cp -a $SRC $BASE/patched
python3 - <<'PY'
p='work/patched/src/modinv64_impl.h'
s=open(p).read()
old='    secp256k1_memclear_explicit(t, sizeof(t));\n'
new='    cond_add = 0;\n    vcond_negate = 0;\n    secp256k1_memclear_explicit(t, sizeof(t));\n'
assert s.count(old)==1, s.count(old)
open(p,'w').write(s.replace(old,new))
PY
for cc in gcc clang; do
  for opt in O0 O1 O2 O3 Os; do
    for variant in orig patched; do
      if [ $variant = orig ]; then dir=$SRC; else dir=$BASE/patched; fi
      out=$BASE/${cc}_${opt}_${variant}.s
      $cc -$opt -std=c89 -pedantic -Wall -Wextra -Wno-long-long -Wno-unused-function $DEFS -I$dir/include -I$dir/src -I$BASE/src -S $dir/src/secp521r1.c -o $out 2>/dev/null
    done
  done
done
```
