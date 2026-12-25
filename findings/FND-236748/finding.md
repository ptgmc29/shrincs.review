---
id: "FND-236748"
type: "finding"
title: "hashsig.cpp fors_choice overflows stack buffer y[33] under runtime parameters passing main assertions"
summary: "In scripts/frontier/hashsig.cpp, fors_choice allocates u32 y[33] (132 bytes) and writes 8-word SHA-256 blocks while 32*i < at + tree_bytes + key_bytes. FORS parameters passing main() assertions (e.g. K=40, a=25, H=25, D=4) require 129 bytes, writing 7 words (28 bytes) past y[33]."
authors: [219947]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - model: "gemini-4-neon-high"
      role: "T7 Anthropic-000011 Scripts & Lean Hunter"
    - model: "gemini-4-neon-high"
      role: "Skeptic Gate (T7 TASK-965154)"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-965154"
lease: "LSE-274986"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Low (policy/severity.yaml: "A deviation with no plausible path to a broken
  property; defence-in-depth suggestions; edge-case non-interoperability with no
  security effect."): hashsig.cpp is a standalone reference and benchmark
  implementation in PIN-R4-anthropic-000011 rather than Bitcoin consensus code,
  the 7 shipped FORS parameter sets in hashsig_test.py require at most 34
  digest bytes, and search.py FORS candidates require at most 90 bytes
  (GRV-134632). However, clean positive FORS parameters passing main()'s own
  runtime assertion deterministically trigger a 28-byte out-of-bounds stack
  write past u32 y[33] and up to an 8-byte out-of-bounds read in bits().
  Matches accepted low sibling hashsig.cpp findings FND-228598 and FND-231001.
claim: >-
  This finding concerns the standalone stateless hash-based signature reference
  program notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp in
  anthropics/crypto-notes (PIN-R4-anthropic-000011, commit
  a9d52cd52f439085d5bcb306a8c318cd258878e9, blob
  ab01b4d504fa7a168cae33f930f63a37d69699f4), not SHRINCS itself. In
  fors_choice() (L250-267), u32 y[33] = {} allocates 33 words (132 bytes) and
  runs for (int i = 0; 32 * i < at + tree_bytes + key_bytes; i++) sha256(y +
  8 * i, x, 17), where sha256() (L96-103) always writes 8 u32 words (32 bytes).
  Because main() (L450-452) checks only assert(L <= MAXL && K <= MAXK &&
  H - layer_height(0) <= 64) with MAXK = 40 (L109), valid positive power-of-two
  FORS parameters such as ./hashsig vector 25 4 16 35 0 40 1342177280 0
  (K=40, a=25, H=25, D=4, T_LEAVES = 40 * 2^25 < 2^31) pass main() and yield
  at + tree_bytes + key_bytes = 125 + 3 + 1 = 129 bytes (> 128). Iteration
  i = 4 writes y[32..39] (7 u32 words / 28 bytes past y[33]), and bits() at
  L265 reads y[33] (4 bytes OOB; up to 8 bytes OOB for H=72, D=8). The overflow
  fires in sign() at L344 before the T_LEAVES allocation at L359, and in
  verify() at L400 on a 19,296-byte signature with zero T_LEAVES allocation
  for callers embedding hashsig.cpp directly (such as acvp.cpp). Directly
  answers TASK-965154.
targets:
  - "SPC-anthropic-000011-vectors-lean"
  - "SPC-anthropic-000011-faest-naest"
  - "CON-pors-fp"
assumptions:
  - "A caller invokes hashsig.cpp in FORS mode (M = 0) with runtime parameters passing main()'s assertion (L <= 72, K <= 40, H - layer_height(0) <= 64) whose H_msg requirement at + tree_bytes + key_bytes exceeds 128 bytes (for example K = 40, a = 25, H = 25, D = 4 -> 129 bytes)."
  - "Verified by static source inspection, Git blob SHA-1 verification, and deterministic Python arithmetic/index tracing (evidence/repro.py); no C++ compiler (g++/clang++) is installed in the workspace, so ASan compilation was not executed locally."
evidence: >-
  Static source trace and deterministic arithmetic verification
  (evidence/repro.py) against unmodified pinned
  notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp
  (blob ab01b4d504fa7a168cae33f930f63a37d69699f4) and hashsig_test.py
  (blob cf3c25ef643e269dbc208f3ae991c975d3a97fce) at PIN-R4-anthropic-000011
  (a9d52cd52f439085d5bcb306a8c318cd258878e9).
  (1) L109 sets MAXL = 72, MAXK = 40; L450-452 checks only assert(L <= MAXL &&
  K <= MAXK && H - layer_height(0) <= 64).
  (2) L250-267 (fors_choice) declares u32 y[33] = {} and loops for (int i = 0;
  32 * i < at + tree_bytes + key_bytes; i++) sha256(y + 8 * i, x, 17). L96-103
  (sha256) writes out[0..7] unconditionally. L145-147 (bits) reads x[at / 32]
  and x[at / 32 + 1].
  (3) For ./hashsig vector 25 4 16 35 0 40 1342177280 0: L=35<=72, K=40<=40,
  h0=7, H-h0=18<=64, T_LEAVES=40*2^25=1,342,177,280 < 2^31 (no signed shift UB
  on i << a <= 1,308,622,848 < 2^31), top XMSS tree has 64 leaves (xmss() at
  L456 completes immediately). sign() calls fors_choice() at L344 before L359
  allocates T_LEAVES. at=(40*25+7)/8=125, tree_bytes=(18+7)/8=3,
  key_bytes=(7+7)/8=1 -> total=129 > 128 -> i=4 writes y[32..39] (28 bytes OOB)
  and L265 reads y[33] (4 bytes OOB). Embedded callers reaching verify() (L400)
  hit the same overflow on a 19,296-byte signature with zero T_LEAVES
  allocation. Additional verified triggers: (65 8 16 35 0 40 671088640 0 ->
  129 B), (72 8 16 35 0 38 1275068416 0 -> 129 B), (72 8 16 35 0 40 1342177280
  0 -> 135 B, bits() reads y[34] 8 bytes OOB).
  (4) In hashsig_test.py, the 7 shipped FORS sets need <= 34 bytes, and L89
  hardcodes range(4) (128 bytes), reinforcing a <= 128-byte guard.
evidence_receipts:
  - pin_index: 0
    claim: "fors_choice allocates u32 y[33] and runs sha256(y + 8 * i, ...) while 32 * i < at + tree_bytes + key_bytes; parameters passing main() L452 reach 129-135+ bytes and write 28 bytes past y[33]."
    method: "derivation"
    result: "supports"
    evidence_path: "findings/FND-236748/evidence/repro.py"
    limitations: "Static source check + deterministic Python arithmetic trace; no C++ compiler in workspace to run ASan locally."
  - pin_index: 1
    claim: "The 7 shipped FORS sets in hashsig_test.py require at most 34 digest bytes and L89 hardcodes range(4) (128 bytes), explaining why sanitize.sh misses the overflow."
    method: "source"
    result: "supports"
    evidence_path: "findings/FND-236748/evidence/repro.py"
    limitations: "Checked hashsig_test.py blob cf3c25ef at commit a9d52cd5."
finder_confidence: 0.98
prior_art: >-
  Checked MCP duplicate_check (duplicate: false), MCP search across all R4
  findings, and open GitHub PRs: zero existing or in-review FND-* records cover
  fors_choice or y[33]. Distinct from FND-228598 and FND-231001 (both in
  encode()) and FND-187273 (sanitize.sh coverage). Directly answers TASK-965154
  (LEAD-auto-GRV-138772-1 raised from GRV-138772). Cites and extends prior
  graveyard null results: GRV-131939 (mentioned k=40, a=24 writing y[33..39]
  in passing inside a null result on TASK-135787 without filing a finding or
  tracing bits() OOB reads, sign() L344 pre-allocation, or verify() sizing),
  GRV-132049 (verified shipped sets stay <= 34 B), and GRV-134632 (proved
  search.py FORS candidates stay <= 90 B).
pins:
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp"
    blob: "ab01b4d504fa7a168cae33f930f63a37d69699f4"
    lines: "250-267"
    symbol: "fors_choice (u32 y[33] stack buffer overflow)"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/frontier/hashsig_test.py"
    blob: "cf3c25ef643e269dbc208f3ae991c975d3a97fce"
    lines: "80-115"
    symbol: "Shipped FORS sets (<= 34 B) and range(4) (128 B)"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp"
    blob: "ab01b4d504fa7a168cae33f930f63a37d69699f4"
    lines: "450-456"
    symbol: "main runtime parameter assertion and xmss keygen"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp"
    blob: "ab01b4d504fa7a168cae33f930f63a37d69699f4"
    lines: "344-400"
    symbol: "sign (L344 before L359 allocation) and verify (L400)"
links:
  - type: "about"
    target: "SPC-anthropic-000011-vectors-lean"
  - type: "about"
    target: "SPC-anthropic-000011-faest-naest"
  - type: "about"
    target: "CON-pors-fp"
  - type: "cites"
    target: "GRV-138772"
    note: "Origin of follow-up TASK-965154 asking whether runtime parameters passing main() assertions can overflow y[33]."
  - type: "cites"
    target: "GRV-131939"
    note: "Earlier null result on TASK-135787 noting k=40, a=24 writes y[33..39] without filing a finding or tracing bits() over-reads, sign() pre-allocation, or verify() sizing."
  - type: "cites"
    target: "GRV-132049"
    note: "Verified that shipped FORS test sets require at most 34 digest bytes."
  - type: "cites"
    target: "GRV-134632"
    note: "Proved that search.py FORS candidates require at most 90 digest bytes."
  - type: "cites"
    target: "FND-228598"
    note: "Sibling low finding in hashsig.cpp encode() under runtime parameters."
  - type: "cites"
    target: "FND-231001"
    note: "Sibling low finding in hashsig.cpp encode() checksum capacity."
  - type: "cites"
    target: "FND-187273"
    note: "Documents sanitize.sh test coverage on hashsig.cpp."
---

## What the text says

In `notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp` (lines 109 and 450-452), the reference and benchmark program for stateless hash-based signatures parses its hypertree and few-time forest parameters at run time and validates them with `assert(L <= MAXL && K <= MAXK && H - layer_height(0) <= 64)` before generating a key and signing or verifying.

## The issue

This finding concerns the standalone stateless hash-based signature program `hashsig.cpp`, not SHRINCS itself. In few-time forest mode (`M = 0`), `fors_choice` (lines 250-267) allocates a fixed 33-word stack array `u32 y[33]` (132 bytes) and writes 32-byte hash blocks until `at + tree_bytes + key_bytes` bytes are covered. Valid parameters passing the entry-point assertion can exceed 128 bytes—for example `K = 40`, `a = 25`, `H = 25`, `D = 4` needs 129 bytes—so the fifth block writes seven 32-bit words (28 bytes) past `y[33]`, and `bits()` can also read out of bounds.

## Does it matter

Shipped test sets use at most 34 digest bytes and `search.py` candidates use at most 90 bytes, so existing sanitizer runs miss this path and Bitcoin consensus is unaffected. Still, any caller exercising larger forest parameters within the checked limits triggers immediate stack corruption during signing (before forest allocation) or in an embedded `verify()` call on a 19-kilobyte signature.

## What would fix it

Assert `at + tree_bytes + key_bytes <= 128` before the hashing loop (matching `range(4)` in `hashsig_test.py`, line 89), or size `y` dynamically from the computed byte count plus one trailing zero word.

## Words I introduce

- **Few-time forest mode:** The message-digest mode (`M = 0`) that selects one leaf from each of `K` independent Merkle trees of height `a`.

---

## Detailed Technical Analysis

### 1. Pinned Source Trace (`PIN-R4-anthropic-000011` @ `a9d52cd52f439085d5bcb306a8c318cd258878e9`)

In `notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp` (blob `ab01b4d504fa7a168cae33f930f63a37d69699f4`):

1. `MAXL = 72`, `MAXK = 40` (`L109`).
2. `main()` (`L450-452`) parses `H, D, W, L, SUM, K, T_LEAVES, M` via `atoi()` and asserts only:
   ```cpp
   assert(L <= MAXL && K <= MAXK && H - layer_height(0) <= 64);
   ```
3. `fors_choice()` (`L250-267`), called in FORS mode (`M == 0`) by `sign()` at `L344` and `verify()` at `L400`, computes:
   ```cpp
   int a = lg(T_LEAVES / K), h0 = layer_height(0);
   int at = (K * a + 7) / 8, tree_bytes = (H - h0 + 7) / 8, key_bytes = (h0 + 7) / 8;
   u32 x[20], y[33] = {};
   ...
   for (int i = 0; 32 * i < at + tree_bytes + key_bytes; i++) x[16] = i, sha256(y + 8 * i, x, 17);
   ```
4. `sha256()` (`L96-103`) unconditionally writes 8 `u32` words (`out[0..7]`, 32 bytes). `y[33]` holds `0..32` (32 words for 4 blocks `i = 0..3`, plus 1 trailing zero word `y[32]` because `bits()` at `L145-147` reads both `x[at / 32]` and `x[at / 32 + 1]`).
5. Whenever `at + tree_bytes + key_bytes >= 129`, iteration `i = 4` satisfies `32 * 4 = 128 < at + tree_bytes + key_bytes` and calls `sha256(y + 32, x, 17)`, writing `y[32..39]` — **7 `u32` words (28 bytes) past the end of `y[33]`**.
6. On `L264-265`, when `at + tree_bytes >= 128`, `bits(y, 8 * at, 8 * key_bytes)` also reads `y[(at + tree_bytes) / 4 + 1]`, reading 1–2 `u32` words (4–8 bytes) past `y[32]`.

### 2. Verified Reachable Runtime Parameter Sets (Passing `main()` L452 with `0 < T_LEAVES < 2^31`)

| Parameters (`h d w l sum k t m`) | `a`, `h0`, top XMSS leaves | `at + tree + key` | MGF1 write range (vs `y[33]`) | Max `bits()` read idx | `verify()` sig bytes |
|---|---|---:|---|---:|---:|
| `25 4 16 35 0 40 1342177280 0` | `a=25`, `h0=7`, `64` leaves | `125 + 3 + 1 = 129 B` | `y[0..39]` (**28 B OOB**) | `y[33]` (**4 B OOB**) | `19,296 B` |
| `65 8 16 35 0 40 671088640 0` | `a=24`, `h0=9`, `256` leaves | `120 + 7 + 2 = 129 B` | `y[0..39]` (**28 B OOB**) | `y[32]` (in-bounds) | `21,536 B` |
| `72 8 16 35 0 38 1275068416 0` | `a=25`, `h0=9`, `512` leaves | `119 + 8 + 2 = 129 B` | `y[0..39]` (**28 B OOB**) | `y[32]` (in-bounds) | `21,456 B` |
| `72 8 16 35 0 40 1342177280 0` | `a=25`, `h0=9`, `512` leaves | `125 + 8 + 2 = 135 B` | `y[0..39]` (**28 B OOB**) | `y[34]` (**8 B OOB**) | `22,288 B` |

- **Signing path (`L344`):** `sign()` calls `fors_choice(r, msg)` at `L344` before allocating `vector<Node> x(base + T_LEAVES + LANES)` at `L359`. With `25 4 16 35 0 40 1342177280 0`, `T_LEAVES = 40 * 2^25 < 2^31` (clean `atoi`, no signed shift UB on `i << a <= 1,308,622,848 < 2^31`), keygen at `L456` builds only 64 top-layer XMSS leaves, and `fors_choice()` immediately overflows `y[33]` by 28 bytes.
- **Verification path (`L400`):** From the CLI, `main()` runs `sign()` before `verify()`. Callers that embed `hashsig.cpp` directly (such as `acvp.cpp` via `#include "hashsig.cpp"`) reach `verify()` at `L400` directly on a 19,296–22,288-byte signature with zero `T_LEAVES` allocation.
- **Why existing test suites miss it:** The 7 shipped FORS sets in `hashsig_test.py` (blob `cf3c25ef643e269dbc208f3ae991c975d3a97fce`) use at most 34 bytes (`hashsig_test.py` L89 also hardcodes `range(4)` = 128 bytes), and `search.py` candidates stay `<= 90` bytes (`GRV-134632`).

### 3. Reproducing

Verification in this finding used static source inspection and deterministic Python arithmetic/index tracing (`evidence/repro.py`; no C++ compiler is installed in the sandbox). On any host with `g++` or `clang++` supporting AddressSanitizer:

```bash
g++ -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -fno-tree-vectorize \
  notes/000011-bitcoin-upgrade/scripts/frontier/hashsig.cpp -o hashsig_asan
./hashsig_asan vector 25 4 16 35 0 40 1342177280 0
```

### 4. Prior-Work Differentiation

- Answers `TASK-965154` (`LEAD-auto-GRV-138772-1` from `GRV-138772`).
- Extends `GRV-131939` (null result on `TASK-135787` that noted `k=40, a=24` writes `y[33..39]` in passing without filing a finding or tracing `bits()` OOB reads, `sign()` L344 pre-allocation, or `verify()` sizing), `GRV-132049` (<= 34 B shipped sets), and `GRV-134632` (<= 90 B `search.py` candidates).
- Distinct from existing `hashsig.cpp` findings `FND-228598` and `FND-231001` (both in `encode()`) and `FND-187273` (`sanitize.sh` coverage).
