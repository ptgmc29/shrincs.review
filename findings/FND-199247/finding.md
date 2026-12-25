---
id: "FND-199247"
type: "finding"
title: "schnorr_wipe_below clears stack before registers, omits AVX-512 xmm16-31/k0-7, and wipes only 4032 bytes"
summary: "In examples/schnorr/schnorr.h, schnorr_wipe_below collapses stack and register clearing into one function so memset runs before zero_call_used_regs, omits machine.c's AVX-512 xmm16-31/k0-7 clear and MIPS/PowerPC guard, and wipes 4032 bytes instead of 16 KiB, falling short of Linux signal frames."
authors: [132421579]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-145291"
lease: "LSE-233257"
finding_type: "sec"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml (defence-in-depth suggestions and deviations with no direct path to breaking unforgeability without local post-call stack or register observability). T1 severity cap with operator_reviewed: false respected. Although examples/schnorr/README.md qualifies compiled-C clearing as best effort, schnorr_wipe_below deviates concretely from the compiled-C clearing protocol in code/small/c/machine.c and code/small/C.md#secrets that README.md cites."
claim: >-
  Under optimized C builds of anthropics/crypto-notes examples/schnorr (commit
  a9d52cd52f439085d5bcb306a8c318cd258878e9), schnorr_expand, schnorr_respond,
  order.h, and shake256.h perform no per-variable scrubbing of secret buffers
  (d, k, wide, order limbs, or SHAKE256 sponge state) and rely exclusively on
  schnorr_wipe_below() (schnorr.h L29-35); however, schnorr_wipe_below() wipes
  only 4032 stack bytes before its epilogue clears registers, omits AVX-512
  xmm16-31 and k0-7 clearing, and omits the MIPS/PowerPC all-gpr fallback,
  contrary to the compiled-C clearing rules in code/small/C.md L208-219,
  code/small/c/machine.c L43-70 and L98-105, code/small/c/curve.c L857, and
  writeup/13-constant-time.md L386-403.
targets:
  - "SPC-anthropic-000002-implementations"
  - "SPC-net-node-p521-schnorr"
  - "SPC-anthropic-000011-proposal"
assumptions:
  - "Read statically at commit a9d52cd52f439085d5bcb306a8c318cd258878e9 of anthropics/crypto-notes (blob SHAs verified via Python hashlib); no upstream C code was compiled or executed (protocol F2)."
  - "The threat model includes post-call local memory inspection, signal delivery on the thread's own stack, or first-call PLT lazy binding under dynamic linking, matching the clearing threat model in writeup/13-constant-time.md L380-403 and code/small/C.md L150 and L208-219."
  - "Caller-saved registers remain live with secret words from order_multiply_add (r, key->a, c*a) or shake256_squeeze (h.a, key->prefix) across the return from noinline schnorr_respond/schnorr_expand into schnorr_wipe_below until schnorr_wipe_below executes its epilogue."
evidence: >-
  Static inspection of examples/schnorr/schnorr.h (blob 4d09af06), order.h
  (6910fd92), shake256.h (ce5f941d), README.md (059e7d2b), and secrets.c
  (fed9c3fc) against code/small/c/machine.c (9cb08f41), curve.c (77f6e352),
  C.md (c674462b), and writeup/13-constant-time.md (5aa4666f), backed by a
  clean-room python3 -I layout calculation. (1) Zero per-variable wipes in
  signing/keygen: schnorr_expand (L89-97), schnorr_respond (L105-120),
  schnorr_secret (L64-74), order.h (L17-86), and scalar/BMI2 shake256.h
  (L166-171, L217-261) contain zero calls to schnorr_wipe (only
  schnorr_verify_batch L205 calls schnorr_wipe(&h, sizeof h) for its top-frame
  h, and AVX-512 shake256_blocks L118/L153 runs KCLEAR for vector regs only).
  Clean-room LP64 byte census: sizeof(shake256)=384 B (a[30]=240, block[136]=136,
  at=8); sizeof(order uint64[18])=144 B; non-overlapping secret locals total
  >= 1298 B in schnorr_expand and >= 1652 B in schnorr_respond (plus 1317 B
  public locals). For ctx_len=106 and msg_len=0, head(136) wraps block 1 and
  key->prefix(66)+pk(67)=133 < 136 leaves raw key->prefix verbatim in
  h.block[0..65] after shake256_finish and 98-byte squeeze. (2) Inverted
  stack-before-register order: schnorr_wipe_below (L29-35) puts
  __attribute__((zero_call_used_regs("all"))) on the same function that calls
  schnorr_wipe(below, 4032) (memset + asm volatile memory barrier, L25-28).
  Because zero_call_used_regs runs in the epilogue after memset returns, live
  secret caller-saved registers from order_multiply_add or shake256_squeeze are
  present during memset; a signal or lazy PLT bind of memset pushes them below
  below[4032], directly violating machine.c L43-44/L99-102 (clear_registers
  before burn), curve.c L857, and writeup/13-constant-time.md L388. secrets.c
  L86 masks lazy binding by pre-running calls() and tests no signals. (3)
  Missing AVX-512 register/mask clearing and MIPS/PowerPC guard: machine.c
  L53-58 documents that zero_call_used_regs("all") skips xmm16-31 and clears
  xmm16-31 and k0-7 under #ifdef __AVX512F__, and L46-47 falls back to all-gpr
  on MIPS and pre-gcc-12/non-VSX PowerPC (documented in C.md L214-216, cited by
  examples/schnorr/README.md L30); schnorr_wipe_below omits both, and README.md
  L104 notes registers are not examined. (4) 4032-byte wipe vs Linux signal
  frames: below[4032] is 4.06x smaller than machine.c burn() (8*2048=16384 B);
  against writeup/13-constant-time.md L390 signal frames (3336 B x86-64 AVX-512,
  4704 B AArch64, 11012 B AMX), 4032 B falls short by 672 B on AArch64 alone
  and by 751 B / 2119 B / 8427 B once conservative 1447 B of
  schnorr_respond+order_multiply_add locals are included (whereas 16384 B leaves
  +11601 B / +10233 B / +3925 B headroom).
evidence_receipts:
  - claim: "schnorr_wipe_below (schnorr.h L29-35) executes memset(below, 0, 4032) before its zero_call_used_regs epilogue, omits AVX-512 xmm16-31/k0-7 and MIPS/PowerPC guards, and wipes only 4032 bytes."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source reading at pinned commit a9d52cd5; no C compiler or binary execution performed (protocol F2)."
  - claim: "order.h (L17-86) and scalar/BMI2 shake256.h (L166-171, L217-261) perform zero per-variable wipes of secret limbs (x, y, z, less, high, product) or sponge state (h.a, h.block)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of order.h and shake256.h; AVX-512 shake256_blocks (L118, L153) does emit KCLEAR for vector registers only."
  - claim: "code/small/c/machine.c (L43-70, L98-105) clears registers first with explicit AVX-512 xmm16-31/k0-7 and MIPS/PowerPC guards, then clears 16 KiB of stack in 2 KiB steps, matching C.md L208-219."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Compares examples/schnorr compiled-C clearing directly against the note's own compiled-C clearing protocol in machine.c."
  - claim: "Clean-room python3 -I layout arithmetic shows below[4032] falls short of writeup/13-constant-time.md L390 Linux signal frames by 672 B on AArch64 alone and 751-8427 B with 1447 B schnorr_respond locals."
    pin_index: 8
    method: "derivation"
    result: "supports"
    limitations: "Uses LP64 struct sizes without compiler alignment padding or spill slots, so actual frame depth plus signal frame is strictly larger."
finder_confidence: 0.92
prior_art: >-
  Checked MCP duplicate_check (duplicate: false; nearest TASK-142992 at 0.222,
  GRV-084926 at 0.190, TASK-141798 at 0.185) and grepped findings/ and
  graveyard/. GRV-120797 (TASK-143741) verified that C.md and machine.c use
  memset plus asm memory barriers rather than volatile/explicit_bzero loops and
  noted LTO as a stack-depth risk, mentioning schnorr_wipe_below in passing
  without auditing its clear order, AVX-512 register omissions, or 4032-byte
  signal-frame shortfall. GRV-127421 and GRV-122892 audited pk recomputation
  and order_reduce input length in examples/schnorr/schnorr.h and order.h.
  FND-106428 audited libsecp521r1 constant-time fallback behavior rather than
  000002 examples/schnorr clearing.
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/examples/schnorr/schnorr.h"
    blob: "4d09af06b46878c87bf1e7f88b5c508ec8864fb0"
    lines: "23-128"
    symbol: "schnorr_wipe, schnorr_wipe_below, schnorr_expand, schnorr_keygen, schnorr_respond, schnorr_sign"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/examples/schnorr/schnorr.h#L23-L128"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/examples/schnorr/order.h"
    blob: "6910fd92bd9ef6f9428935b7ec5da97860c98d84"
    lines: "25-86"
    symbol: "order_add_product, order_fold, order_finish, order_reduce, order_multiply_add"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/examples/schnorr/order.h#L25-L86"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/examples/schnorr/shake256.h"
    blob: "ce5f941dea007e3cdbef92159b29095625f18147"
    lines: "78-261"
    symbol: "KCLEAR, shake256_blocks, shake256_copy, shake256_finish, shake256_squeeze"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/examples/schnorr/shake256.h#L78-L261"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/examples/schnorr/README.md"
    blob: "059e7d2b679cbbc0a9bc2b180fffe1b6d6a8b27a"
    lines: "24-32"
    symbol: "Notes for callers: shared limits with C.md#secrets and best-effort clearing"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/examples/schnorr/README.md#L24-L32"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/examples/schnorr/secrets.c"
    blob: "fed9c3fce88fc7b13f6ad8857c071f2ce3662bc6"
    lines: "53-94"
    symbol: "stack hash test pre-binding libc calls before measuring stack residue"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/examples/schnorr/secrets.c#L53-L94"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/machine.c"
    blob: "9cb08f4190f0d378fa406083f7815e0d12d1c600"
    lines: "38-105"
    symbol: "wipe, clear_registers, burn, fastp_leave"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/machine.c#L38-L105"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/curve.c"
    blob: "77f6e352795b4ba10a3fc11ebe064042ee95d467"
    lines: "845-861"
    symbol: "fastp_prepare_peer clearing registers before memset lazy binding"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/curve.c#L845-L861"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/C.md"
    blob: "c674462b923daf37fba06b25256c71854461d263"
    lines: "208-219"
    symbol: "Clearing: 16 KiB stack, AVX-512 xmm16-31 and masks, MIPS/PowerPC all-gpr"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/C.md#L208-L219"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/13-constant-time.md"
    blob: "5aa4666f15f4cad29d7c73f3b3886c5642b535e1"
    lines: "380-403"
    symbol: "Clearing secrets, signal frame sizes, and register-before-stack ordering"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/13-constant-time.md#L380-L403"
links:
  - type: "about"
    target: "SPC-anthropic-000002-implementations"
  - type: "about"
    target: "SPC-net-node-p521-schnorr"
  - type: "about"
    target: "SPC-anthropic-000011-proposal"
  - type: "cites"
    target: "GRV-120797"
    note: "Verified that C.md and machine.c use memset plus asm memory barriers rather than volatile/explicit_bzero loops; this finding extends that work to schnorr_wipe_below's inverted clear order, missing AVX-512/MIPS/PowerPC guards, and 4032-byte signal-frame deficit."
  - type: "cites"
    target: "GRV-127421"
    note: "Prior audit of examples/schnorr/schnorr.h keygen and signing data flow; this finding audits post-call stack and register clearing."
follow_ups:
  - title: "Does order_finish memcpy(less, x, 144) in examples/schnorr/order.h spill secret scalars into wide vector registers?"
    question: "examples/schnorr/shake256.h lines 223-228 replace memcpy with 8-byte shake256_copy loops because a library memcpy leaves longer strings in registers that compiled code does not clear, yet examples/schnorr/order.h line 54 calls memcpy(less, x, sizeof less) (144 bytes) on the secret scalar or nonce array x inside order_finish. Under gcc and clang at -O1, -O2, -O3, and -Os (with and without -fno-builtin-memcpy or -mavx2/-mavx512f), does order_finish emit a library memcpy call or wide vector moves whose upper register halves survive schnorr_wipe_below?"
    why: "If order_finish lowers memcpy(less, x, 144) into glibc AVX2/AVX-512 memcpy or wide vector registers in a build without -mavx/-mavx512f, secret key or nonce words remain in upper YMM/ZMM lanes after schnorr_keygen and schnorr_sign return."
    targets: ["SPC-anthropic-000002-implementations", "SPC-net-node-p521-schnorr"]
    severity_guess: low
    suggested_kind: lead-research
  - title: "Does examples/schnorr/schnorr.h schnorr_verify_batch leak rnd via stack or registers when m >= 3 fails fastp_decompress?"
    question: "In examples/schnorr/schnorr.h lines 170-208, schnorr_verify_batch absorbs the 32-byte random value rnd into a local shake256 state h, explicitly wipes h at line 205 because the state gives rnd away, and calls schnorr_wipe_below() at line 206 before returning. Because schnorr_wipe_below() runs memset before zero_call_used_regs and clears only 4032 bytes while schnorr_verify_batch holds large local arrays (pairs[1072], points[2112], context[255]) in its own frame, does any failure path or signal leave rnd or its sponge state on the stack or in AVX-512 registers?"
    why: "Batch soundness in examples/schnorr/SPEC.md lines 57-59 requires rnd to remain unknown to signers until the batch is fixed; verifying whether schnorr_verify_batch leaks rnd on error or signal paths clarifies whether the explicit wipe at line 205 is sufficient."
    targets: ["SPC-anthropic-000002-implementations", "SPC-anthropic-000011-proposal"]
    severity_guess: informational
    suggested_kind: lead-research
---

## What the text says

`examples/schnorr/README.md` (lines 30-31) states that hashing and arithmetic modulo `n` run on secrets in compiled C, share the limits of the portable code in `code/small/C.md`, and treat clearing as best effort for optimized builds. `examples/schnorr/schnorr.h` (lines 23-35) runs secret work in non-inlined callees and calls `schnorr_wipe_below` to clear that stack and scratch registers. By contrast, `code/small/C.md` (lines 208-219), `code/small/c/machine.c` (lines 43-70, 98-105), and `writeup/13-constant-time.md` (lines 386-403) clear registers first (including AVX-512 registers 16-31, masks, and a MIPS/PowerPC guard) and then wipe 16 KiB of stack in 2 KiB steps.

## The issue

This finding concerns `anthropics/crypto-notes` (`examples/schnorr/schnorr.h`), not SHRINCS itself. `schnorr_expand`, `schnorr_respond`, `order.h`, and scalar `shake256.h` perform no per-variable wipes and rely solely on `schnorr_wipe_below`. Yet `schnorr_wipe_below` runs `memset(below, 0, 4032)` before its `zero_call_used_regs` epilogue, omits AVX-512 `xmm16-31`/`k0-7` clearing and the MIPS/PowerPC guard, and wipes only 4032 bytes.

## Does it matter

A signal or first-call lazy `memset` bind during `schnorr_wipe_below` can push live secret registers below the 4032-byte buffer, leaving them uncleared. Even without lazy binding, 4032 bytes cannot cover Linux signal frames on AArch64 (4704 bytes), x86-64 AVX-512 (3336 bytes plus active locals), or AMX (11012 bytes), and AVX-512 builds leave `xmm16-31`/`k0-7` uncleared.

## What would fix it

Split `schnorr_wipe_below` into two non-inlined helpers matching `machine.c`: clear scratch registers first (with AVX-512 `xmm16-31`/`k0-7` and MIPS/PowerPC guards), then wipe 16 KiB of stack in 2 KiB steps, or document these omissions explicitly.

## Words I introduce

None.

---

## Detailed Audit and Clean-Room Verification

### 1. Direct Answer to TASK-145291

Does `examples/schnorr` scrub `d` (`key->a`), `k` (`r`), `order.h` temporaries, and SHAKE256 sponge state from stack and registers?

**Partially, via a single post-callee stack/register wipe (`schnorr_wipe_below`), with zero per-variable wipes inside signing/keygen and four concrete clearing omissions relative to the note's own `machine.c` protocol:**

1. **No per-variable scrubbing in keygen, signing, `order.h`, or scalar `shake256.h`:**
   - `schnorr_expand` (`schnorr.h:89-97`), `schnorr_respond` (`schnorr.h:105-120`), `schnorr_secret` (`schnorr.h:64-74`), all functions in `order.h` (`L17-86`), and the scalar/BMI2 SHAKE256 path (`shake256.h:166-171, 217-261`) contain zero calls to `schnorr_wipe`.
   - The only explicit `schnorr_wipe(&h, sizeof h)` call in `schnorr.h` is in `schnorr_verify_batch` (`L205`), where `h` (absorbing `rnd`) lives in the top function's own frame.
   - Error paths (`status == 1` from `fastp_public_key`) do NOT skip `schnorr_wipe_below()`: both `schnorr_expand` (`L95`) and `schnorr_respond` (`L118`) clear outputs via branchless `schnorr_keep` (`L38-40`) and return to `schnorr_keygen` / `schnorr_sign`, which unconditionally call `schnorr_wipe_below()` (`L101, L126`).
   - `fastp_public_key` (`code/small/c/curve.c:808-815`) clears its own work area, scratch registers, and 16 KiB of stack (`fastp.h:59-62`, `C.md:210`), but both `schnorr_expand` (which calls `shake256_squeeze(&h, key->prefix, 66)` at `L94` after `fastp_public_key`) and `schnorr_respond` (which calls `order_multiply_add(sig + L + 1, r, c, key->a)` at `L116` after `fastp_public_key`) execute secret-bearing compiled C **after** `fastp_public_key` returns.
   - In AVX-512VL builds (`SHAKE256_WIDTH == 256` or `128`), `shake256_blocks` (`shake256.h:118, 153`) executes `KCLEAR` (`vpxord` on `xmm16..31` plus `_mm256_zeroall()`), which clears vector registers for the Keccak permutation itself, but not `k0..k7`, not general-purpose registers, and not `order.h` or `schnorr.h` code.
   - Contrast with `rbitcoin-org/libsecp521r1` (`5576d1da`, `p521/src/modules/schnorrsig/main_impl.h` blob `1388b9f9` L25-26, L84-94; `p521/src/shake256_impl.h` blob `c8355206` L118-120, L143-147): `libsecp521r1` explicitly wipes every named secret variable (`p521_shake256_clear`, `p521_scalar_clear`, `p521_gej_clear`, `secp256k1_memclear_explicit`) without a below-frame stack wipe or `zero_call_used_regs`. `examples/schnorr` takes the opposite approach (relying on `schnorr_wipe_below`), so any omission in `schnorr_wipe_below` directly leaves secret residue unmitigated.

2. **Defect 1: Inverted clear order (stack wiped before registers) in `schnorr_wipe_below` (`schnorr.h:29-35`):**
   ```c
   #if __has_attribute(zero_call_used_regs)
   __attribute__((zero_call_used_regs("all")))
   #endif
   __attribute__((noinline)) static void schnorr_wipe_below(void) {
     uint8_t below[4032];
     schnorr_wipe(below, sizeof below);
   }
   ```
   - `zero_call_used_regs("all")` inserts register-zeroing instructions in the function **epilogue**, strictly **after** `schnorr_wipe(below, sizeof below)` (`memset(below, 0, 4032)` + empty `asm volatile` memory barrier) executes.
   - Compare with `code/small/c/machine.c:43-44, 98-105`:
     `/* the registers first, then 16 KiB, which hold the frames of run and of a signal below them. */`
     `fastp_leave` calls `clear_registers()` **first** (a dedicated `noinline` function whose epilogue zeroes registers before any stack wipe), then `wipe(memory, ...)`, and `burn()` **last**.
   - Compare with `writeup/13-constant-time.md:388`: *"At any instruction a signal may come in, write over everything beneath the 128-byte red zone, and save every register in that space. That is why the stack is the last thing cleared"*.
   - Compare with `code/small/c/curve.c:857`: `clear(c, m); /* first, since a loader that binds memset now saves the registers on the stack */`.
   - When `schnorr_respond` returns to `schnorr_sign`, caller-saved registers hold secret words from `order_multiply_add` (`r`, `key->a`, `c*a`, `less`, `high`, `product`) and `schnorr_keep`; when `schnorr_expand` returns to `schnorr_keygen`, they hold words from `shake256_squeeze(&h, key->prefix, 66)`. Those live secret registers remain populated throughout `schnorr_wipe_below`'s prologue and `memset(below, 0, 4032)`. Any signal delivered during `memset` or lazy PLT resolution of `memset` saves those live secret registers onto the stack **below `below[4032]`**, outside the wiped region.
   - `examples/schnorr/secrets.c:86` hides the PLT lazy-binding case (`calls(), stack(); /* these bind the calls of the C library */`) and never delivers signals during `secrets stack`.

3. **Defect 2: Omitted `#ifdef __AVX512F__` clearing of `xmm16..xmm31` and `k0..k7`, and omitted MIPS/PowerPC `all-gpr` guard:**
   - `code/small/c/machine.c:53-58` explicitly works around the compiler attribute limitation:
     `#ifdef __AVX512F__ /* the attribute skips xmm16 to 31 */`
     emitting explicit `vmovd %0, %%xmm16..31` and `kxorw %%k0, %%k0, %%k0..7`.
   - `code/small/C.md:214` (cited by `examples/schnorr/README.md:30`) states that in AVX-512 builds on x86-64, registers 16 to 31 and the mask registers are cleared, and `C.md:216` / `machine.c:46-47` fall back to `zero_call_used_regs("all-gpr")` on MIPS and on PowerPC before gcc 12 or without VSX (which reject `"all"`).
   - `schnorr_wipe_below()` (`schnorr.h:29-35`) omits both: even when built with `-mavx512f` / `-march=native` (e.g., on the Ice Lake, Granite Rapids, and Zen 4/5 servers benchmarked in `examples/schnorr/README.md`), `schnorr_wipe_below` never clears `xmm16..xmm31` or `k0..k7` after `order_reduce`, `order_multiply_add`, or scalar/BMI2 `shake256_blocks`. `examples/schnorr/README.md:104` explicitly notes *"Registers are not examined"*, so `make check` does not detect this gap.

4. **Defect 3: 4032-byte single-shot buffer cannot cover Linux signal frames (unlike `machine.c`'s 16 KiB `burn()`):**
   - Clean-room `python3 -I` LP64 struct and frame layout verification:
     - `sizeof(schnorr_key) = 199 B` (`a[66]`, `prefix[66]`, `pk[67]`).
     - `sizeof(shake256) = 384 B` (`uint64_t a[30]` = 240 B, `uint8_t block[136]` = 136 B, `size_t at` = 8 B).
     - `sizeof(uint64_t[ORDER_WORDS]) = 18 * 8 = 144 B`.
     - Minimum non-overlapping secret objects in `schnorr_expand` = **1,298 B** (`h`: 384, `wide`: 98, `order_reduce` `x/less/high/product`: 576, scalar `shake256_blocks` `e[25]+d[5]`: 240).
     - Minimum non-overlapping secret objects in `schnorr_respond` = **1,652 B** (`h`: 384, `r`: 66, `wide`: 98, `order_multiply_add` `x/y/z/product/less/high`: 864, scalar `shake256_blocks` `e[25]+d[5]`: 240), plus up to **1,317 B** of public locals (`c`, `R`, `xy`, `head`, `schnorr_challenge`).
     - Exact verbatim secret persistence in `h.block`: in `schnorr_respond` with `ctx_len = 106` and `msg_len = 0`, `schnorr_head` is `30 + 106 = 136` bytes (completing block 1), so `key->prefix` (66 B) and `key->pk` (67 B) land in `h.block[0..132]` (`at = 133 < 136`). `shake256_finish` (`shake256.h:242`) only zeroes `h.block[133..135]`, and the 98-byte `shake256_squeeze` (`< 136`) never triggers the `memset(s->block, 0, 136)` at `shake256.h:250`, leaving all 66 raw bytes of `key->prefix` verbatim in `h.block[0..65]` (alongside the invertible 240-byte Keccak state `h.a[0..29]`).
     - Against the Linux signal frame sizes measured in `writeup/13-constant-time.md:390`:
       - **x86-64 AVX-512 signal frame (3,336 B):** with conservative 1,447 B of `schnorr_respond` + `order_multiply_add` locals (`h` + `r/c/R` + 6x144 B limbs), total depth >= **4,783 B** -> **+751 B past `below[4032]`** (`machine.c` 16,384 B `burn()` has +11,601 B headroom).
       - **AArch64 signal frame (4,704 B):** exceeds `below[4032]` by **+672 B alone**, and by **+2,119 B** with 1,447 B of locals (`burn()` has +10,233 B headroom).
       - **x86-64 AMX signal frame (11,012 B):** exceeds `below[4032]` by **+6,980 B alone**, and by **+8,427 B** with 1,447 B of locals (`burn()` has +3,925 B headroom).
   - Note also `examples/schnorr/order.h:54` calls `memcpy(less, x, sizeof less)` (144 bytes) on secret scalar/nonce limbs, whereas `examples/schnorr/shake256.h:223-228` explicitly replaced `memcpy` with 8-byte `shake256_copy` loops because a library `memcpy` can leave secret bytes in wide registers not cleared by compiled code (tracked in follow-up 1).

### 2. Difference from Prior Records

- `GRV-120797` (`TASK-143741`) checked whether `C.md` contains volatile or `explicit_bzero` clear loops subject to LTO dead-store elimination, concluding that `C.md` and `machine.c` use `memset` + empty asm memory barriers and `zero_call_used_regs` and noting `schnorr_wipe_below` only in passing. This finding audits `examples/schnorr` directly and demonstrates three concrete deviations of `schnorr_wipe_below` from `machine.c` and `C.md#secrets` (inverted stack-before-register order, missing AVX-512 `xmm16-31`/`k0-7` and MIPS/PowerPC guards, and 4,032-byte vs 16 KiB signal-frame coverage).
- `GRV-127421` audited `pk` handling in `schnorr_keygen`/`schnorr_sign`; `GRV-122892` audited the 98-byte input width to `order_reduce`. Neither examined stack/register clearing.

### 3. Scope Note

Per task scope, paused third-party legacy crypto repositories (AWS-LC, BoringSSL, Go fips140, OpenSSL) were not cloned or audited; all observations are strictly grounded in `PIN-R4-anthropic-000002` (`a9d52cd52f439085d5bcb306a8c318cd258878e9`) and `rbitcoin-org/libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`).
