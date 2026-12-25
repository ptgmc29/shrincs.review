---
id: FND-217853
type: finding
title: C batch verifier fastp_group subtracts a 17,936-byte frame without a stack probe
summary: 'At a9d52cd5 the assembly handlers probe routine stacks page by page, so the 16 routines over 4 KiB do not skip a guard page. The C batch verifier does: GCC 14.2 gives fastp_group a 17,936-byte frame and one sub rsp, writing below a PROT_NONE guard page in a small-stack test.'
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-24'
updated: '2026-12-24'
license: MIT
baseline: R4
task: TASK-142743
lease: LSE-254273
finding_type: impl-bug
claim: 'At commit a9d52cd52f439085d5bcb306a8c318cd258878e9, fastp_check_claims (code/small/c/public.h L1107-1116) calls fastp_group (L1028-1095), whose local sign_bytes[168][72] and other locals give a 17,936-byte frame under GCC 14.2.0 -O2 on x86-64 (17,984 bytes under AArch64 GCC 14.2; Clang 19.1.7 x86-64 gives 17,864) without any page probe: the prologue subtracts the frame in one instruction and stores below a 4 KiB guard page, contrary to writeup/13-constant-time.md L388''s rule that a frame larger than a page touches each page in order as it grows.'
targets:
- SPC-anthropic-000002-implementations
claimed_severity: low
severity_argument: 'Low: a concrete guard-page skip can store frame data below the guard on a caller whose stack is close to it, but the affected batch path processes public claims and per-batch random bytes, not keys, and requires a short or nearly exhausted stack; no key recovery follows.'
assumptions:
- The source is the R4 pin at commit a9d52cd52f439085d5bcb306a8c318cd258878e9 (PIN-R4-anthropic-000002); blob hashes were recomputed on that checkout.
- 'The C build uses the note''s default Makefile flags on x86-64 Linux: -O2 -std=c99 -fno-jump-tables -D_DEFAULT_SOURCE, without -fstack-clash-protection (GCC 14.2.0-19). Clang 19.1.7-3 and aarch64-linux-gnu-gcc 14.2 reproduce the same single-subtraction prologue.'
- The guard-page harness gives the child two usable stack pages above a PROT_NONE guard page and eight writable painted pages below it, and calls fastp_check_claims on one P-384 claim after fastp_init and fastp_extend.
- The generated assembly and AArch64 split text are present in the checkout but outside the 211-file pin manifest; they were used only to confirm the assembly mechanism, and all pins name manifest-listed files.
evidence: 'Blob hashes: c/public.h 6c5a72c1df2044d8b25063da42bf518154b1e3cd; c/fastp.h 19afb79137f3dcf128181d82e586d5bff2ee32da; c/routines.h 83047ed6164a036e432839d6775c068814e1f5d6; writeup/13-constant-time.md 5aa4666f15f4cad29d7c73f3b3886c5642b535e1; MACHINE.md cd10c3a4d92e9044de4a76784dbd68032e583f17; C.md c674462b923daf37fba06b25256c71854461d263; c/machine.c 9cb08f4190f0d378fa406083f7815e0d12d1c600. Assembly side: all 16 c/routines.h rows exceed 4096 bytes (min 7744, max 29104); x86-64 machine_x86_64.S has 11 call Lprobe sites and 11 routine subq sites over 4096 (largest Lfastp521_windows 28960), with Lprobe at line 39286 doing subq $4096,%rsp; movq $0,(%rsp) per page; AArch64 parts have 23 sub sp,sp,#4080 steps before routine calls; backend handler frames are 120 bytes (x86-64) and 624 bytes (AArch64). C side: gcc 14.2.0-19 -O2 -std=c99 -fno-jump-tables -D_DEFAULT_SOURCE -Ic -fstack-usage c/curve.c reports c/public.h:1028:5:fastp_group 17936 dynamic,bounded; objdump shows sub $0x45c8,%rsp
  at fastp_group with first store mov %rdi,0x78(%rsp), no page probe; clang 19 gives sub $0x4598,%rsp; aarch64 gcc 14.2 gives mov x12,#0x4640; sub sp,sp,x12. With gcc -fstack-clash-protection the prologue instead loops sub $0x1000,%rsp; orq $0x0,(%rsp); cmp; jne and then sub $0x5c8,%rsp. Harness repro_fastp_group_guard.sh output: default build case=0 status=139 sig=11 lower_changed=88 first_offset=26968, public-key control case=1 status=139 sig=11 lower_changed=0, and with -fstack-clash-protection case=0 status=139 sig=11 lower_changed=0 first_offset=0.'
finder_confidence: 0.93
prior_art: FND-200275 and FND-199560 report that Rust x86_64::drain writes below rsp on Windows/no-red-zone targets; this check extends the stack-ABI audit to the compiled C batch verifier and shows that the default GCC/Clang Linux build of fastp_group skips a PROT_NONE guard page from a 17,936-byte frame, while also verifying the assembly backends/routines' pre-call page probes that those records do not cover.
follow_ups:
- title: Does the Rust check_claims path exceed 4 KB and get rustc stack probes?
  question: In note 000002 at commit a9d52cd5, does the Rust implementation's check_claims function (code/small/rust/src/public.rs and its call graph) allocate a stack frame larger than 4 KB, and does rustc emit stack probes for that frame on every target the crate supports, including Windows and any no_std targets, given that writeup/13-constant-time.md line 388 says some targets lack rustc stack probes?
  why: If the Rust port has the same >4 KB batch frame but rustc omits probes on a supported target, the same guard-page skip would affect the Rust API; if rustc probes everywhere, that path is safe and only the C build needs fixing.
  targets:
  - SPC-anthropic-000002-implementations
  severity_guess: low
  suggested_kind: lead-research
- title: Which other C functions exceed 4 KB at supported optimization levels?
  question: Across the pinned C implementation in code/small at commit a9d52cd5, which functions other than fastp_group (such as tables at -O0) have stack frames larger than 4 KB under GCC 14.2 and Clang 19 at the optimization levels and flags C.md lines 142-154 allow, and does any secret-handling entry point reach them?
  why: The finding fixes fastp_group on the default -O2 build; if other functions such as tables exceed 4 KB at -O0 or other supported flags, the same guard-page skip may remain in debug or alternate builds, including paths that handle keys.
  targets:
  - SPC-anthropic-000002-implementations
  severity_guess: low
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/public.h
  blob: 6c5a72c1df2044d8b25063da42bf518154b1e3cd
  lines: 1028-1034
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/public.h#L1028-L1034
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/public.h
  blob: 6c5a72c1df2044d8b25063da42bf518154b1e3cd
  lines: 1098-1116
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/public.h#L1098-L1116
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/fastp.h
  blob: 19afb79137f3dcf128181d82e586d5bff2ee32da
  lines: 146-148
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/fastp.h#L146-L148
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/13-constant-time.md
  blob: 5aa4666f15f4cad29d7c73f3b3886c5642b535e1
  lines: '388'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/13-constant-time.md#L388
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/MACHINE.md
  blob: cd10c3a4d92e9044de4a76784dbd68032e583f17
  lines: '117'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/MACHINE.md#L117
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/MACHINE.md
  blob: cd10c3a4d92e9044de4a76784dbd68032e583f17
  lines: '253'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/MACHINE.md#L253
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/C.md
  blob: c674462b923daf37fba06b25256c71854461d263
  lines: 64-68
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/C.md#L64-L68
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/C.md
  blob: c674462b923daf37fba06b25256c71854461d263
  lines: 142-154
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/C.md#L142-L154
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/machine.c
  blob: 9cb08f4190f0d378fa406083f7815e0d12d1c600
  lines: 61-69
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/machine.c#L61-L69
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/routines.h
  blob: 83047ed6164a036e432839d6775c068814e1f5d6
  lines: 10-32
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/routines.h#L10-L32
links:
- type: about
  target: SPC-anthropic-000002-implementations
- type: cites
  target: FND-200275
- type: cites
  target: FND-199560
---

# C batch verifier fastp_group subtracts a 17,936-byte frame without a stack probe

## What the text says

The note says any frame larger than a page touches each of its pages in order as it grows (writeup/13-constant-time.md, line 388), and that a routine's stack is touched page by page by the handler that calls it (code/small/MACHINE.md, line 117). It also says the portable C cannot assume -fstack-clash-protection (writeup/13-constant-time.md, line 388).

## The issue

This is about the C implementation, not the scheme. The assembly backends and routines are guarded: the handler probes before a routine's frame is allocated. The C batch verifier is not. fastp_group (code/small/c/public.h, lines 1028-1034), called by fastp_check_claims (lines 1107-1116), holds sign_bytes[168][72] and gets a 17,936-byte frame under GCC 14.2.0 -O2 on x86-64 and 17,984 bytes under AArch64 GCC 14.2. Each prologue subtracts it in one instruction with no page probe; Clang 19.1.7 does the same. A two-page stack test writes below a PROT_NONE guard page.

## Does it matter

A caller of fastp_check_claims whose thread stack is near its guard page can have the prologue store into the mapping below the guard instead of faulting, unlike the assembly paths. The path handles public claims and per-batch random bytes, not keys, so no key recovery follows; the effect is memory corruption or a crash.

## What would fix it

Move sign_bytes into the caller-supplied room or process it in smaller pieces, or touch the stack page by page before using the frame; compiling the C with -fstack-clash-protection also adds probes. Test fastp_check_claims with a guard page.

## Words I introduce

None.

# LSE-254273 working notes

Task: TASK-142743, lead question on stack frames > 4 KB and guard-page probes in
`anthropics/crypto-notes` note 000002 (`a9d52cd52f439085d5bcb306a8c318cd258878e9`),
baseline R4. All cited paths below are in `PIN-R4-anthropic-000002`; blob hashes were
recomputed with `git hash-object` on the pinned checkout.

## Answer in brief

1. **The 13 assembly backends and 16 routines do not skip a guard page.** The eight
   x86-64 backend handlers have 120-byte frames and the five AArch64 handlers share a
   624-byte frame (`subq $120,%rsp`; `stp x29,x30,[sp,#-16]!` + `sub sp,sp,#624`).
   All 16 routines exceed 4 KiB: their `c/routines.h` stack figures are 7,744 to
   29,104 bytes. The generated routine prologues do make one large subtraction (for
   example `Lfastp384_times` subtracts 25,024 and `Lfastp521_windows` 28,960 on
   x86-64), with no inline page probe. That is safe because the calling handler
   touches each page first: `MACHINE.md` line 117 and `writeup/13-constant-time.md`
   line 388 say so. On x86-64 the generator emits a shared `Lprobe` loop
   (`subq $4096,%rsp; movq $0,(%rsp)`), called with the routine's stack figure divided
   by 4096 plus one; on AArch64 the handler emits `sub sp,sp,#4080; str xzr,[sp]`
   steps, and `x.stack/4080+1` iterations cover the advertised stack. There is no
   `__chkstk` and no compiler `-fstack-clash-protection` instrumentation in the
   generated assembly; it is ELF/Mach-O only, and Windows uses portable C (`C.md`
   lines 142-143).
2. **A real defect remains in the compiled C batch verifier.** `fastp_check_claims`
   calls `fastp_group`, whose local `sign_bytes[168][72]` alone is 12,096 bytes and
   makes a 17,936-byte GCC 14.2.0 -O2 x86-64 frame. GCC/Clang do not emit probes by
   default on Linux and the Makefile does not enable `-fstack-clash-protection`.
   The prologue subtracts the whole frame in one instruction and the first store is
   below the guard page when the stack is short. A guard-page harness reproduces
   writes below a `PROT_NONE` guard page; enabling `-fstack-clash-protection` removes
   those writes.

This is filed as a finding because the compiled C path is an implementation defect
of the same guard-page class, even though the lead's direct assembly question is
answered negatively (the assembly paths are guarded).

## Lead question: assembly check

`c/routines.h` rows (`pin` blob `83047ed6164a036e432839d6775c068814e1f5d6`):

| backend set | routines | stack figures (bytes) |
|---|---:|---|
| `ROUTINES_ARM` | 5 | 8944, 13920, 17552, 16320, 21632 |
| `ROUTINES_X86` | 9 | 12912, 25200, 17200, 23936, 29104, 7744, 13456, 21952, 24736 |
| `ROUTINES_OPEN` | 2 | 23872, 23872 |

All 16 are > 4096; min 7744, max 29104. Backend handlers are below 4 KiB:
x86-64 `fastp_run_{avx2,ifma,ifma128,mulx}{384,521}` and `fastp_run_open384` all
start with `subq $120,%rsp`; the five AArch64 handlers share `Lenter` with
`sub sp,sp,#624`.

x86-64 generated assembly check (`asm/machine_x86_64.S`, readable in the pin
checkout but not in the 211-file manifest):
- 11 `call Lprobe` sites: lines 16494, 16501, 27569, 27574, 27581, 39404, 39412,
  39592, 39600, 111043, 111051.
- 11 `subq $N,%rsp` sites with N > 4096, each a routine prologue:
  21792 (`Lfastp521avx2_times`), 12768 (`Lfastp384_comb`), 25024
  (`Lfastp384_times`), 23808 (`Lfastp521_comb_zen5`), 16896
  (`Lfastp521_comb`), 28960 (`Lfastp521_windows`), 7704
  (`Lfastp384_base_adx`), 13416 (`Lfastp384_times_adx`), 24640
  (`Lfastp521_times_adx`), 23808 (`Lfastp384_open_base`), 23808
  (`Lfastp384_open_times`).
- `Lprobe` at line 39286: `movq %rsp,%r9`, then per page
  `subq $4096,%rsp; movq $0,(%rsp); decl %eax; jne`, then restore `%rsp`.
  The generator calls it with `r.stack/4096+1` (`gen/routines.go` lines 142-150,
  248-263), and the generator asserts the `routines.h` figure covers frame, spill
  room, alignment, saved registers and return addresses (`gen/lanes.go` line 747).
  So the routine's single large subtraction cannot reach an untouched page.

AArch64 split text (`parts/machine_aarch64.1`/`.2`, not in the manifest): 23
`sub sp, sp, #4080` step instructions with `str xzr,[sp]` stores before routine calls
(e.g. lines 1647-1735), plus the handler frame 624. The generated code is fully
covered by the `routines.h` figures and `MACHINE.md` line 117.

## Defect in compiled C: fastp_group

`c/fastp.h` lines 146-148 declare `fastp_check_claims`; lines 59-62 document a batch
call as taking under 26 KiB of stack. `c/public.h` lines 1107-1116 implement
`fastp_check_claims`, which calls `some` (lines 1098-1105), which calls
`fastp_group` (lines 1028-1095). Line 1033 declares:

    uint8_t sign_bytes[MOST][APART] = {{0}}, claim[6 * APART] = {0};

with `GROUP = 83`, `MOST = 2 * (GROUP + 1) = 168`, `APART = 72` (lines 262, 979),
so `sign_bytes` is 12,096 bytes. Other locals (`point[168]`, `key_of[83]`, `claim`,
spills) bring the frame to 17,936 bytes under GCC 14.2.0 -O2 on x86-64.

Pinned blob hashes:
- `code/small/c/public.h` `6c5a72c1df2044d8b25063da42bf518154b1e3cd`
- `code/small/c/fastp.h` `19afb79137f3dcf128181d82e586d5bff2ee32da`
- `code/small/c/curve.c` `77f6e352795b4ba10a3fc11ebe064042ee95d467`
- `code/small/c/machine.c` `9cb08f4190f0d378fa406083f7815e0d12d1c600`
- `code/small/c/routines.h` `83047ed6164a036e432839d6775c068814e1f5d6`
- `code/small/C.md` `c674462b923daf37fba06b25256c71854461d263`
- `code/small/MACHINE.md` `cd10c3a4d92e9044de4a76784dbd68032e583f17`
- `writeup/13-constant-time.md` `5aa4666f15f4cad29d7c73f3b3886c5642b535e1`

`writeup/13-constant-time.md` line 388 states the rule the code breaks: "any frame
larger than a page touches each of its pages in order as it grows" and "The portable
C cannot assume `-fstack-clash-protection`, so its clearing descends in steps of 2
KiB". `c/machine.c` lines 61-69 implement that 2 KiB descent for clearing (`burn`),
but `fastp_group`'s own compiled prologue allocates its >4 KiB frame in one step.
`C.md` lines 145-154 list the build flags and do not include
`-fstack-clash-protection`.

Local compilation (source copy not needed; output in `repro_tmp`):
- GCC Debian 14.2.0-19: `gcc -O2 -std=c99 -fno-jump-tables -D_DEFAULT_SOURCE -Ic -c c/curve.c`
  reports `fastp_group` 17936 bytes in `-fstack-usage`; `objdump -d` shows
  `sub $0x45c8,%rsp` followed immediately by `mov %rdi,0x78(%rsp)` with no page
  probe. With `-fstack-clash-protection`, GCC emits the expected 0x1000 loop
  (`sub $0x1000,%rsp; orq $0x0,(%rsp); cmp; jne`) before `sub $0x5c8,%rsp`.
- Clang Debian 19.1.7-3 -O2: `sub $0x4598,%rsp`, no probe (stack usage 17,864).
- `aarch64-linux-gnu-gcc` 14.2 -O2: `mov x12,#0x4640; sub sp,sp,x12` (17,984),
  then `stp x29,x30,[sp]`, no probe.
- GCC -O0: `fastp_group` 13,776 and `tables` 4,160 (its `teeth[4*7*2*72]` array is
  4,032 bytes), so another >4 KiB frame appears at -O0.

### Guard-page reproduction

`repro_fastp_group_guard.sh` compiles the pinned C (portable build, `-DFASTP_NO_ASM`)
with default flags and runs a `ucontext` stack of two usable pages, one `PROT_NONE`
guard page, and eight writable painted pages below the guard. It calls
`fastp_check_claims` on one zero claim after `fastp_init` and `fastp_extend` on
P-384. Observed output:

    default build (-fstack-clash-protection disabled by default):
    case=0 status=139 exited=0 sig=11 lower_changed=88 first_offset=26968
    case=1 status=139 exited=0 sig=11 lower_changed=0 first_offset=0
    with -fstack-clash-protection:
    case=0 status=139 exited=0 sig=11 lower_changed=0 first_offset=0

Case 0 is `fastp_check_claims`; case 1 is a `fastp_public_key` control. In the
default build the batch call wrote 88 bytes into the lower mapping across the guard
page before faulting below it; with stack-clash protection the guard page is touched
first and none of the lower pages changes. This is a concrete guard-page skip in the
compiled C path. The affected path handles public claims and per-batch random bytes,
not keys, so the consequence is memory corruption or a crash, not key recovery;
severity is low.

## Method, limits, and reusable scripts

- `scan_stack_probes.py` re-checks the 16 `routines.h` figures, the x86 `Lprobe`
  calls and >4096 `subq` sites, the AArch64 `#4080` steps, and the compiled
  `fastp_group` prologue with and without `-fstack-clash-protection`. Run:
  `cd the work folder && python3 scan_stack_probes.py`.
- `repro_fastp_group_guard.sh` re-runs the guard-page harness described above.
- I did not run the full contributor test suite; the findings rest on the pinned
  source, local compilation/disassembly and the standalone guard-page harness. The
  generated assembly and AArch64 parts are outside the 211-file pin manifest, so they
  were used only to confirm the documented assembly behavior; all `pins` in
  `answer.json` are manifest-listed files.
- Prior records read: `FND-194933`, `FND-195184`, `FND-199560`, `FND-200275`,
  `FND-205325`, `FND-210859`, `FND-211721`, `GRV-136948`, `GRV-137203`.
  `FND-200275` and `FND-199560` are the nearest prior stack/ABI records (Rust
  `drain` writing below `rsp` on no-red-zone targets); neither covers the compiled C
  batch frame or the assembly routine probe mechanism.
- No safety rule stopped any part of this work (`refused: null`).


## Script repro_fastp_group_guard.sh

```sh
#!/bin/sh
# Reproduce guard-page skip by fastp_group's compiled prologue.
# Compiles the pinned C implementation read-only into repro_tmp.
set -eu
PIN=${PIN:-/data/pins/anthropics--crypto-notes-a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384}
WORK=repro_tmp
rm -rf "$WORK"; mkdir -p "$WORK"
cat > "$WORK/test_group_guard.c" <<'EOF'
#define _GNU_SOURCE
#include "fastp.h"
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <ucontext.h>
#include <unistd.h>

static fastp_curve curve;
static fastp_work work;
static fastp_extra extra;
static fastp_room room;
static uint8_t claims[6 * 66];
static uint8_t rnd[16];
static int which_call;

static void call_group(void) {
  if (which_call == 0)
    (void)fastp_check_claims(&curve, &extra, &work, &room, claims, rnd, 1);
  else
    (void)fastp_public_key(&curve, &work, claims, rnd);
}

int main(int argc, char **argv) {
  which_call = argc > 1 ? atoi(argv[1]) : 0;
  if (fastp_init(&curve, &work, 384, 0)) { puts("init failed"); return 2; }
  if (fastp_extend(&curve, &extra)) { puts("extend failed"); return 2; }
  size_t page = (size_t)sysconf(_SC_PAGESIZE);
  enum { LOWER = 8, USABLE = 2 }; /* lower writable pages, one guard page, USABLE pages of stack */
  size_t len = (LOWER + 1 + USABLE) * page;
  uint8_t *base = mmap(0, len, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
  if (base == MAP_FAILED) { perror("mmap"); return 2; }
  memset(base, 0xa5, len);
  uint8_t *guard = base + LOWER * page;
  uint8_t *usable = guard + page;
  if (mprotect(guard, page, PROT_NONE)) { perror("mprotect"); return 2; }
  static ucontext_t here, there;
  getcontext(&there);
  there.uc_stack = (stack_t){.ss_sp = usable, .ss_size = USABLE * page};
  there.uc_link = &here;
  makecontext(&there, call_group, 0);
  pid_t pid = fork();
  if (pid == 0) {
    signal(SIGSEGV, SIG_DFL);
    swapcontext(&here, &there);
    _exit(0);
  }
  int status = 0;
  waitpid(pid, &status, 0);
  int changed = 0;
  size_t first = 0;
  for (size_t i = 0; i < LOWER * page; i++) {
    if (base[i] != 0xa5) { changed++; if (!first) first = i; }
  }
  printf("case=%d status=%d exited=%d sig=%d lower_changed=%d first_offset=%zu\n",
         which_call, status, WIFEXITED(status), WIFSIGNALED(status) ? WTERMSIG(status) : 0,
         changed, first);
  return changed ? 0 : 1;
}
EOF
CFLAGS="-O2 -std=c99 -fno-jump-tables -D_DEFAULT_SOURCE -DFASTP_NO_ASM -I$PIN/code/small/c"
SRC="$PIN/code/small/c/curve.c $PIN/code/small/c/comb.c $PIN/code/small/c/cpu.c $PIN/code/small/c/formulas.c $PIN/code/small/c/ifma.c $PIN/code/small/c/layouts.c $PIN/code/small/c/machine.c $PIN/code/small/c/modulus.c $PIN/code/small/c/neon.c $PIN/code/small/c/p384.c $PIN/code/small/c/p521.c $PIN/code/small/c/windows.c $PIN/code/small/c/avx2.c"
gcc $CFLAGS "$WORK/test_group_guard.c" $SRC -o "$WORK/default"
echo "default build (-fstack-clash-protection disabled by default):"
"$WORK/default" 0
"$WORK/default" 1 || true
gcc $CFLAGS -fstack-clash-protection "$WORK/test_group_guard.c" $SRC -o "$WORK/probed"
echo "with -fstack-clash-protection:"
"$WORK/probed" 0 || true
```


## Script scan_stack_probes.py

```python
#!/usr/bin/env python3
"""Re-check stack frames and guard-page probes for note 000002 at pin a9d52cd5.

Reads only the pinned source tree (default pins/anthropics--crypto-notes-a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small)
and builds object files in a scratch directory under the work folder.
"""
import os, re, subprocess, tempfile, pathlib

PIN = pathlib.Path(os.environ.get(
    "PIN", "pins/anthropics--crypto-notes-a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384"
))
SMALL = PIN / "code" / "small"
WORK = pathlib.Path("scan_tmp")

# 1. c/routines.h: the 16 routines' advertised stack figures.
text = (SMALL / "c" / "routines.h").read_text()
rows = re.findall(r"R\(([^,]+),\s*(\d+),\s*(\w+),\s*(\w+),\s*(\d+)\)", text)
print("routines.h rows:", len(rows))
print("stack bytes min/max:", min(int(r[4]) for r in rows), max(int(r[4]) for r in rows))
print("all > 4096:", all(int(r[4]) > 4096 for r in rows))

# 2. x86-64 generated assembly, if the checkout has it (not in the 211-file pin manifest).
asm = SMALL / "asm" / "machine_x86_64.S"
if asm.exists():
    lines = asm.read_text(errors="replace").splitlines()
    calls = [i + 1 for i, l in enumerate(lines) if re.search(r"^\s*call\s+Lprobe\b", l)]
    big = [(i + 1, int(m.group(1))) for i, l in enumerate(lines)
           if (m := re.match(r"\s*subq\s+\$(\d+),\s*%rsp", l)) and int(m.group(1)) > 4096]
    print("x86 Lprobe call sites:", len(calls), calls)
    print("x86 subq >4096 sites:", len(big), [n for _, n in big])

# 3. AArch64 split text, if present.
for part in ["machine_aarch64.1", "machine_aarch64.2"]:
    p = SMALL.parent / "parts" / part
    if p.exists():
        ls = p.read_text(errors="replace").splitlines()
        steps = sum(1 for l in ls if "sub sp, sp, #4080" in l)
        stores = sum(1 for l in ls if "str xzr, [sp]" in l)
        if steps:
            print(part, "sub sp #4080:", steps, "str xzr [sp]:", stores)
        break

# 4. Compiled C: fastp_group frame and prologue under default Linux flags.
WORK.mkdir(parents=True, exist_ok=True)
cc = os.environ.get("CC", "gcc")
cmd = [cc, "-O2", "-std=c99", "-fno-jump-tables", "-D_DEFAULT_SOURCE", "-I"+str(SMALL/"c"),
       "-c", str(SMALL/"c"/"curve.c"), "-o", str(WORK/"curve.o")]
subprocess.run(cmd, check=True)
dis = subprocess.run(["objdump", "-d", str(WORK/"curve.o")], capture_output=True, text=True, check=True).stdout
m = re.search(r"<fastp_group>:\n(.*?)(?:\n\n|\Z)", dis, re.S)
body = m.group(1)
print("compiler:", subprocess.run([cc, "--version"], capture_output=True, text=True).stdout.splitlines()[0])
print("fastp_group sub rsp:", re.findall(r"sub\s+\$0x[0-9a-f]+,%rsp", body))
print("fastp_group first 20 instructions:", "\n".join(body.splitlines()[:20]))

# With stack-clash protection enabled, the same compiler emits a page loop.
cmd2 = cmd[:-2] + ["-fstack-clash-protection", "-o", str(WORK/"curve_probe.o")]
subprocess.run(cmd2, check=True)
dis2 = subprocess.run(["objdump", "-d", str(WORK/"curve_probe.o")], capture_output=True, text=True, check=True).stdout
m2 = re.search(r"<fastp_group>:\n(.*?)(?:\n\n|\Z)", dis2, re.S)
body2 = m2.group(1)
print("with -fstack-clash-protection, page loop lines:",
      [l.strip() for l in body2.splitlines()[:18] if "sub" in l or "orq" in l or "cmp" in l])
```
