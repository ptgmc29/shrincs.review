---
id: "FND-223793"
type: "finding"
title: "fastp_prepare_peer uses bare memset for work and seed clearing, letting LTO drop both wipes"
summary: "Unlike barrier-protected wipes elsewhere in C, Rust, and Go, fastp_prepare_peer in curve.c uses bare memset on the work field area and refused peer seed. Under LTO, GCC and Clang drop these wipes, leaving the blinding seed or its field powers on the stack."
authors: [200764]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-145501"
lease: "LSE-260295"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a concrete, reproducible compiler dead-store elimination defect that breaks documented secret-clearing guarantees in fastp.h L105-106, C.md L131, and curve.c L851/L858-859 on both GCC 12.2.0 and Clang 14.0.6 under standard -O2 -flto builds (both portable C and AArch64 assembly). Classified low rather than medium or high because (1) the exposed secret is the 32-byte peer-blinding seed (a countermeasure against Apple M2's data-dependent prefetcher) rather than a static private key d or signing nonce k, (2) elimination requires inlining fastp_prepare_peer into a caller whose fastp_work or refused fastp_peer buffer is dead on return, and (3) recovery requires read access to residual stack memory."
claim: "At anthropics/crypto-notes a9d52cd52f439085d5bcb306a8c318cd258878e9, the C, Rust, and Go implementations clear recoded signed odd-digit arrays, Bernstein-Yang divstep inversion state, and nonce/hash intermediates using compiler-barrier or assembly wipes (unlike AWS-LC's uncleared stack rwnaf and Fermat inversion temporaries). However, fastp_prepare_peer in notes/000002-fast-p521-p384/code/small/c/curve.c L851, L858, and L859 calls bare memset without the memory-clobber barrier used by wipe() in machine.c L38-40 and Rust's wipe() in system.rs L7-10 / curve.rs L951. Under -O2 -flto on aarch64-linux-gnu, GCC 12.2.0 eliminates memset(m->w + FIELD_AT, 0, 57600) on both AArch64 assembly and portable builds when fastp_work is stack-local, leaving 2,908/7,200 (assembly) or 2,683/7,200 (portable) nonzero words including F^2 and F^3 from which the exact 32-byte blinding seed is recovered modulo 2^521 - 1. On a refused peer point with a stack-local temporary fastp_peer, both GCC 12.2.0 (portable and AArch64 assembly) and Clang 14.0.6 (portable and AArch64 NEON assembly) eliminate memset(k->seed, 0, 32) at L858, leaving the exact 32-byte refused seed in stack memory; on a NULL-seed refusal of a reused local fastp_peer, GCC 12.2.0 also eliminates memset(k->seed, 0, 32) at L851."
targets:
  - "SPC-anthropic-000002-constant-time"
  - "SPC-anthropic-000002-implementations"
assumptions:
  - "The caller compiles with link-time optimization (-flto) or in a single translation unit so the compiler can inline fastp_prepare_peer and observe that fastp_work or a temporary fastp_peer is dead upon return."
  - "The caller allocates fastp_work on the stack for peer preparation or prepares into a stack-local fastp_peer before discarding it on refusal."
  - "An observer can read residual stack memory after fastp_prepare_peer returns (for example through a subsequent uninitialized read, memory disclosure, or core dump)."
  - "Rust and Go toolchains were not installed in the verification container, so Rust and Go DSE resistance was verified by source inspection rather than native compilation."
evidence: "Independently verified on Linux aarch64 with GCC 12.2.0 and Clang 14.0.6 against anthropics/crypto-notes a9d52cd52f439085d5bcb306a8c318cd258878e9 (and aws/aws-lc 3b08e1a903935429bbcaeb7d7f16f137b216406e for comparison). Pinned blobs verified with git rev-parse: curve.c 77f6e352795b4ba10a3fc11ebe064042ee95d467 L846-861, machine.c 9cb08f4190f0d378fa406083f7815e0d12d1c600 L38-40, fastp.h 19afb79137f3dcf128181d82e586d5bff2ee32da L102-115, rust/src/curve.rs 2c923f071aa01eefca9d6d325f34336d99c19efe L948-954 & L1105, C.md c674462b923daf37fba06b25256c71854461d263 L128-138 & L208-219; commit-tree test file code/small/tests/residue_test.c 2e31ca42cf5660d683985cfdda5effb97fde04c1 L270-291. PoC 1 (stack-local fastp_work, GCC 12.2.0 -O2 -flto): objdump of prepare_peer_helper.constprop.0 shows zero memset call or 0xe100 immediate; runtime stack scan finds 0/504 nonzero words in m->w[0..503] (cleared by clear(c, m)) and 2,683/7,200 nonzero words in m->w[504..7703] with -DFASTP_NO_ASM (2,908/7,200 with AArch64 assembly machine_aarch64.S). Under portable P-521 (unit = 9 words, 58-bit limbs), field element 10 (m->w[FIELD_AT + 90..98]) equals F^2 mod (2^521 - 1) and element 11 (m->w[FIELD_AT + 99..107]) equals F^3 mod (2^521 - 1), and computing F = F^3 * (F^2)^(-1) mod (2^521 - 1) and subtracting 2^256 recovers the exact 32-byte seed a1a2...c0. PoC 2 (refused off-curve point into stack-local fastp_peer): both GCC 12.2.0 (-DFASTP_NO_ASM and AArch64 ASM) and Clang 14.0.6 (-DFASTP_NO_ASM and -DFASTP_NO_SVE AArch64 NEON ASM) at -O2 -flto eliminate memset(k->seed, 0, 32) at L858 while keeping only the 0xe100 work-area memset, leaving all 32 bytes of the refused seed b0b1...cf verbatim on the stack. PoC 3 (NULL seed refusal on a reused stack-local fastp_peer): GCC 12.2.0 -O2 -flto eliminates memset(k->seed, 0, 32) at L851, leaving the prior 32-byte seed on the stack. Fix verification: replacing all three bare memset calls with a barrier-protected wipe helper (memset plus __asm__(\"\" : : \"r\"(p) : \"memory\")) restores mov x2, #0xe100 / bl memset@plt in GCC, clears m->w[504..7703], and eliminates the refused seed from stack memory in all four GCC and Clang builds."
finder_confidence: 0.95
prior_art: "Checked /shrincs-review/findings/ and /shrincs-review/graveyard/ for fastp_prepare_peer, FIELD_AT, k->seed, and DSE; no existing finding reports this defect. GRV-120797 statically surveyed C.md, machine.c, curve.c L799-806, and examples/schnorr/schnorr.h, concluding that compiled C clears via memset plus asm memory barriers and that LTO is only a stack-depth risk; it missed the bare memset calls in fastp_prepare_peer (curve.c L851, L858, L859), which this finding proves are eliminated by LTO DSE. FND-199247 audited examples/schnorr/schnorr.h schnorr_wipe_below (inverted stack-before-register order, AVX-512 xmm16-31/k0-7, and 4032-byte wipe) and cited curve.c L857 only as a register-before-memset reference, not for DSE in fastp_prepare_peer. GRV-130668 verified Go RFC 6979/HMAC/scalar clearing; GRV-130233 examined C nonce handling; FND-199560 identified a Windows x64 red-zone write in Rust drain()."
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/curve.c"
    blob: "77f6e352795b4ba10a3fc11ebe064042ee95d467"
    lines: "846-861"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/machine.c"
    blob: "9cb08f4190f0d378fa406083f7815e0d12d1c600"
    lines: "38-40"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/fastp.h"
    blob: "19afb79137f3dcf128181d82e586d5bff2ee32da"
    lines: "102-115"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/rust/src/curve.rs"
    blob: "2c923f071aa01eefca9d6d325f34336d99c19efe"
    lines: "948-954"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/C.md"
    blob: "c674462b923daf37fba06b25256c71854461d263"
    lines: "128-138"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/C.md"
    blob: "c674462b923daf37fba06b25256c71854461d263"
    lines: "208-219"
links:
  - type: "about"
    target: "SPC-anthropic-000002-constant-time"
  - type: "about"
    target: "SPC-anthropic-000002-implementations"
  - type: "cites"
    target: "GRV-120797"
    note: "Statically surveyed C clearing (machine.c wipe, curve.c L799-806 drain, schnorr.h) and concluded LTO is only a stack-depth risk; this finding inspects curve.c L846-861 and proves GCC and Clang LTO eliminate the bare memset calls in fastp_prepare_peer."
  - type: "cites"
    target: "FND-199247"
    note: "Audited examples/schnorr/schnorr.h schnorr_wipe_below (clear ordering, AVX-512 registers, 4032-byte depth) and referenced curve.c L857 only for ordering; this finding reports an independent DSE bug in code/small/c/curve.c fastp_prepare_peer."
  - type: "cites"
    target: "GRV-130668"
    note: "Verified Go's RFC 6979, HMAC, and scalar stack clearing; this finding audits C, Rust, and Go zeroization against DSE and demonstrates LTO elimination of bare memset in C fastp_prepare_peer."
  - type: "cites"
    target: "GRV-130233"
    note: "Examined C signing nonce handling; this finding checks DSE resistance across recoding, divstep, nonce, and peer-preparation clearing paths."
  - type: "cites"
    target: "FND-199560"
    note: "Identified a platform-specific red-zone defect in Rust drain(); this finding identifies a compiler DSE defect in C fastp_prepare_peer."
follow_ups:
  - title: "Does Rust other.rs black_box preserve wipe() against LLVM DSE on non-x86_64/AArch64 targets?"
    question: "On targets other than x86_64 and aarch64 (such as riscv64, mips, or wasm32), code/small/rust/src/other.rs lines 10-12 implement escape() using core::hint::black_box, which writeup/13-constant-time.md line 318 notes is only an optimization hint. When compiled with rustc --release -C lto=fat for those targets, does LLVM preserve wipe() in system.rs lines 7-10, burn() in lines 14-16, and the field-region clear in curve.rs lines 948-954?"
    why: "Determines whether the Rust port's fallback compiler barrier resists dead-store elimination outside the two inline-assembly architectures."
    targets: ["SPC-anthropic-000002-constant-time", "SPC-anthropic-000002-implementations"]
  - title: "Do Go's fallback wipeStack and signWith clear() calls survive Go 1.24-1.26 DSE and PGO?"
    question: "When notes/000002-fast-p521-p384/go is built without GOEXPERIMENT=runtimesecret on Go 1.24-1.26 (with and without PGO), do the compiler's inlining and dead-store passes preserve wipeStack(true) via retain(&b[0]) in noerase.go lines 23-28 and the clear(d[:]) / clear(half[:]) calls in ecdsa.go signWith lines 491 and 494?"
    why: "Confirms empirically in compiled Go binaries that the fallback erasure path and scalar-slice clears cannot be elided when buffers do not escape."
    targets: ["SPC-anthropic-000002-constant-time", "SPC-anthropic-000002-implementations"]
---

## What the text says

The C header fastp.h (lines 105-106) and C.md (line 131) state that a prepared peer holds a secret blinding seed and tables from which that seed follows, and that a refused call clears the seed. In curve.c (lines 851, 858, and 859), peer preparation also zeroes the work area's field region because the seed follows from powers of the blinding factor, while other C and Rust wipes use compiler barriers.

## The issue

This issue concerns the C code in Anthropic's fast P-521 and P-384 note rather than SHRINCS itself. In peer preparation, all three clears on the refused seed and the work area's field region call plain memset without a compiler barrier. Under link-time optimization with a stack-local work area or temporary peer, GCC drops the field-region wipe and leaves the blinding factor's powers on the stack, allowing exact seed recovery. On a refused point, both GCC and Clang drop the seed wipe and leave all thirty-two seed bytes on the stack.

## Does it matter

This breaks the documented peer-clearing contract under standard optimized builds, including AArch64 assembly builds. Impact is low because the exposed value is the prefetcher-blinding seed rather than a private key or signing nonce, and recovery requires inlining plus access to residual stack memory.

## What would fix it

Replace all three plain memset calls in peer preparation with the compiler-barrier wipe helper already used in machine.c, and add a link-time-optimization clearing check.

## Words I introduce

- *Dead-store elimination (DSE)*: a compiler optimization that removes writes to memory proved never to be read again before the object's lifetime ends.
- *Link-time optimization (LTO)*: whole-program optimization across translation units that allows library functions to be inlined into callers so the optimizer can see local buffer lifetimes.

## Full Comparison: 000002 (C, Rust, Go) vs. AWS-LC and BoringSSL

Evaluating the question across `notes/000002-fast-p521-p384` (commit `a9d52cd52f439085d5bcb306a8c318cd258878e9`) and `aws/aws-lc` (commit `3b08e1a903935429bbcaeb7d7f16f137b216406e`):

| Temporary class | AWS-LC (and BoringSSL context) | 000002 C (`code/small/c/`) | 000002 Rust (`code/small/rust/`) | 000002 Go (`go/`) |
|---|---|---|---|---|
| Signed odd-digit recoding array | `ec_nistp.c` L436, L571: stack `int16_t rwnaf[...]` is **not cleared** before return. | Stored in `m->w[DIGITS_AT..DIGITS_AT+54]`. Cleared at `END` by assembly or `wipe(memory, 8 * FIELD_AT)` (`machine.c` L38–40, `memset` + `__asm__("" : : "r"(p) : "memory")`). Verified surviving GCC 12.2 and Clang 14.0.6 `-O2 -flto`. | Stored in `m.0[DIGITS_AT..]` and cleared at `END` by assembly or `wipe(&mut m.0[..FIELD_AT])` (`system.rs` L7–10, `fill(0)` + `escape()`). | Cleared in `ecdh.go` L36 (`clear(f.digits[:])`) before returning `*work` to `sync.Pool`, plus `erasing()`. |
| Inversion state (Bernstein-Yang divstep / Fermat) | `p521.c` L201–278 (`p521_felem_inv`) and `p384.c` L148–245 (`p384_inv_square`): stack field intermediates are **not cleared**. | `modulus.c` L122–143 (`fastp_inverse`) leaves local `f,g,d,e,t,a,b,c` on stack, relying on `END` -> `burn()` (`machine.c` L59–67, 16 KiB downward `alloca` + `wipe()` with asm barrier) or assembly 16 KiB stack wipe. | `modulus.rs` L207–238 relies on `END` -> `burn()` (`system.rs` L14–16, 16 KiB stack wipe via `wipe` + `escape`) or assembly stack wipe. | `modulus.go` / `division.go` / `division30.go` / `invert_arm64.go` run under `erasing()` (`noerase.go` 12 KiB `wipeStack(true)` + `retain(&b[0])`, or `runtime/secret.Do` in `erase.go`). |
| Nonce & hash intermediates | BoringSSL context noted in task (uncleared `k`, `k^-1*R`, SHA-512 key). | `fastp_sign`/`fastp_sign8` take caller-supplied `k` (no RFC 6979; see `GRV-130233`), clear slots/scratch via `END`. `examples/schnorr/schnorr.h` L25–28 uses `schnorr_wipe` (`__asm__ volatile`) and `schnorr_wipe_below` (4032 B; see `FND-199247`). | Same caller-supplied `k` API; clears slots/scratch at `END`. | `nonce.go` L155–186 and `ecdsa.go` L458–502 clear `generator`, hash 128 zero bytes, `clear(d[:])`, `clear(half[:])`, and run `erasing()` (see `GRV-130668`). |
| **Peer-blinding seed & scaled field powers** | N/A | **DEFECT (`curve.c` L851, L858, L859)**: `fastp_prepare_peer` uses **bare `memset`** with no compiler barrier on `k->seed` (32 B) and `m->w + FIELD_AT` (57,600 B). Dropped by GCC and Clang under `-O2 -flto`. | `curve.rs` L948–954 (`keep`) uses barrier-protected `wipe(&mut m.0[FIELD_AT..])` (inline asm `escape()` on x86_64/AArch64), and `prepare()` (L1105) passes `&[0; 32]` to `keep()` on failure so the caller's seed is never written into `tables` on refusal. | `go/README.md` L58 and L222 explicitly document that a `Peer`'s tables, random scale, and build workspace are not cleared; one-shot ECDH peer tables are cleared in `ecdh.go` L37–39. |

## Detailed Technical Analysis

### Root Cause in `code/small/c/curve.c`

In `notes/000002-fast-p521-p384/code/small/c/curve.c` (lines 846–861):

```c
int fastp_prepare_peer(const fastp_curve *storage, fastp_work *w, fastp_peer *to, const uint8_t *point,
    const uint8_t *seed) {
  const curve *c = usable(storage);
  peer *k = (peer *)to;
  k->stamp = 0;
  if (!c || !seed) {
    memset(k->seed, 0, 32);
    return 1;
  }
  for (int i = 0; i < 32; i++) k->seed[i] = (uint8_t)opaque(seed[i]); /* memmove would leave it in registers */
  memory *m = memory_of(c, w);
  k->stamp = comb_of_bytes(c, m, &c->shapes[SECRET], k->tables, point, k->seed) ? 0 : c->stamp;
  clear(c, m); /* first, since a loader that binds memset now saves the registers on the stack */
  if (!k->stamp) memset(k->seed, 0, 32);
  memset(m->w + FIELD_AT, 0, 8 * (MEMORY - FIELD_AT)); /* the seed follows from the powers of the factor */
  return !k->stamp;
}
```

Compare this with `wipe()` in `code/small/c/machine.c` (lines 38–40):

```c
static void wipe(void *p, size_t n) {
  memset(p, 0, n);
  __asm__("" : : "r"(p) : "memory");
}
```

And with Rust's `keep()` in `code/small/rust/src/curve.rs` (lines 948–954):

```rust
    fn keep(&self, m: &mut Memory, words: &mut [u64], seed: &[u8; 32], blind: bool) {
        if blind {
            four_words(words, |i| seed_word(seed, i));
            wipe(&mut m.0[FIELD_AT..]); // the seed follows from the powers of the factor
            self.clear(m);
        }
    }
```

Because `wipe()` in `machine.c` is `static`, `curve.c` did not call it and instead invoked bare `memset` at lines 851, 858, and 859. `clear(c, m)` runs `END 1`, which clears only `m->w[0..FIELD_AT-1]` (`8 * FIELD_AT = 4,032` bytes), registers, and 16 KiB of stack below `execute`; it intentionally leaves `m->w[FIELD_AT..MEMORY-1]` (`8 * (7704 - 504) = 57,600` bytes = `0xe100`) to `fastp_prepare_peer` line 859.

Why existing tests missed it: `code/small/tests/residue_test.c` (lines 270–291) calls `fastp_prepare_peer(&storage, &now.work, &peer, point, point)` once during setup into `static` globals `now.work` and `peer`, never includes `fastp_prepare_peer` in its `f[]` table of measured calls, and builds without `-flto`.

### Independent Reproduction Results (Linux `aarch64`, GCC 12.2.0 & Clang 14.0.6)

All experiments were compiled against `anthropics/crypto-notes` at `a9d52cd52f439085d5bcb306a8c318cd258878e9` with standard flags `-O2 -flto -std=c99 -fno-jump-tables -D_DEFAULT_SOURCE` (joining `asm/machine_aarch64.S` via `code/parts/join.sh` for assembly builds; passing `-DFASTP_NO_SVE` to Clang 14 per `C.md` L141).

1. **PoC 1 — Stack-local `fastp_work` (`curve.c` L859):**
   - Caller helper `prepare_peer_helper` allocates `fastp_work local_w;` on the stack and calls `fastp_prepare_peer(c, &local_w, p, pt, seed)`.
   - **GCC 12.2.0 `-O2 -flto -DFASTP_NO_ASM`:** `objdump -d` of `prepare_peer_helper.constprop.0` shows **no** `memset` call and **no** `#0xe100` immediate. Runtime stack probe finds `m->w[0..503]` completely zeroed (`0/504` nonzero, via `clear(c, m)`), while `m->w[504..7703]` retains **2,683 / 7,200** nonzero 64-bit words.
   - **Exact seed recovery from leaked field region:** Under portable P-521 (`unit = 9` words, 58-bit radix), `factor()` sets `F = 2^256 + seed_be`. Reading field element 10 (`m->w[FIELD_AT + 90..98]`) yields `F^2 mod (2^521 - 1)` and element 11 (`m->w[FIELD_AT + 99..107]`) yields `F^3 mod (2^521 - 1)`. Computing `F = F^3 * (F^2)^(-1) mod (2^521 - 1)` and subtracting `2^256` recovers the exact 32-byte seed `a1a2a3...bfc0`.
   - **GCC 12.2.0 `-O2 -flto` (with `asm/machine_aarch64.S`):** Same complete elimination of `memset(..., 0xe100)`; runtime stack probe finds **2,908 / 7,200** nonzero words in `m->w[504..7703]`.
   - **Clang 14.0.6 `-O2 -flto` (portable and `-DFASTP_NO_SVE` NEON ASM):** Retains `mov w2, #0xe100; bl memset@plt` on `local_w` because `m` passes through an indirect backend function pointer.

2. **PoC 2 — Refused off-curve point into stack-local `fastp_peer` (`curve.c` L858):**
   - Caller helper `prepare_refused_helper` allocates `fastp_peer tmp;` on the stack, calls `fastp_prepare_peer(c, w, &tmp, bad_pt, seed)`, and returns `1` without copying `tmp` on refusal.
   - **GCC 12.2.0 `-O2 -flto` (`-DFASTP_NO_ASM` and AArch64 ASM)** and **Clang 14.0.6 `-O2 -flto` (`-DFASTP_NO_ASM` and `-DFASTP_NO_SVE` NEON ASM):** All four builds eliminate `memset(k->seed, 0, 32)` at line 858 (keeping only `memset(..., 0xe100)` on the non-local `g_work`), leaving all 32 bytes of the refused seed `b0b1...cf` verbatim on the stack.

3. **PoC 3 — Refused `NULL` seed into reused stack-local `fastp_peer` (`curve.c` L851):**
   - Caller helper initializes a local `fastp_peer tmp` with a prior seed, calls `fastp_prepare_peer(c, w, &tmp, pt, NULL)`, and discards `tmp` on refusal.
   - **GCC 12.2.0 `-O2 -flto` (`-DFASTP_NO_ASM` and AArch64 ASM):** Eliminates `memset(k->seed, 0, 32)` at line 851, leaving the prior 32-byte seed verbatim on the stack.

4. **Fix verification:**
   - Exposing `fastp_wipe` (or adding a `wipe_mem` helper using `memset(p, 0, n); __asm__("" : : "r"(p) : "memory");`) and replacing the three bare `memset` calls at `curve.c` lines 851, 858, and 859 restores `mov x2, #0xe100; bl memset@plt` in GCC, clears `m->w[504..7703]`, and removes the refused seed from residual stack memory across all four GCC and Clang `-O2 -flto` builds.

## Remediation

1. Export `fastp_wipe(void *p, size_t n)` from `machine.c` (declaring it in `machine.h` with `<stddef.h>`) or duplicate the `memset` + `__asm__("" : : "r"(p) : "memory")` barrier helper in `curve.c`, and call it at lines 851, 858, and 859 of `code/small/c/curve.c`.
2. Add an `-flto` clearing regression test covering `fastp_prepare_peer` (both valid calls with stack-local `fastp_work` and refused calls with stack-local `fastp_peer`).
