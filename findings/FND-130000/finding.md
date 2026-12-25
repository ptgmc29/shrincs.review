---
id: "FND-130000"
type: "finding"
title: "Prior audit note cites nonexistent p521_ecmult_multi instead of p521_ecmult_multi_var"
summary: "A merged audit note cites p521_ecmult_multi twice for p521/src/ecmult_impl.h, but no symbol named p521_ecmult_multi exists in rbitcoin-org/libsecp521r1; the actual functions are p521_ecmult_multi_var and p521_ecmult_multi_simple_var."
authors: [81634424]
created: "2026-12-20T01:49:30Z"
updated: "2026-12-20T01:49:30Z"
license: "MIT"
baseline: "R4"
task: "TASK-110115"
lease: "LSE-144633"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified nonexistent symbol citation repeated twice in merged record GRV-080348 against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258), GRV-080348 cites 'p521_ecmult_multi' twice (follow_ups[0].title at line 31 and body line 102) in reference to p521/src/ecmult_impl.h. Exact whole-word search returns 0 matches for p521_ecmult_multi; the actual functions in p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) are p521_ecmult_multi_var (line 661) and p521_ecmult_multi_simple_var (line 494). Separately, TASK-110115 is answered: dgen at p521/src/ecmult_compute_table_impl.h:30-34 stays constant and unaliased."
targets:
  - "GRV-080348"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-080348."
evidence: "git grep -nw p521_ecmult_multi at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns 0 matches. p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) defines p521_ecmult_multi_simple_var at line 494 and p521_ecmult_multi_var at line 661. For TASK-110115, p521/src/ecmult_compute_table_impl.h:18,28,30-34 confirms dgen is a distinct local p521_ge initialized once before the loop and passed only as const p521_ge *b."
finder_confidence: 0.99
prior_art: "Checked merged findings, live GitHub PRs for GRV-080348 and p521_ecmult_multi, and MCP duplicate_check (duplicate: false). Extends prior COD-ext-libsecp521r1-scalar-group-ecmult coverage (FND-106430) by auditing dgen immutability for TASK-110115 and reporting an unacknowledged nonexistent-symbol discrepancy in GRV-080348."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "491-500"
    symbol: "p521_ecmult_multi_simple_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L491-L500"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "658-672"
    symbol: "p521_ecmult_multi_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L658-L672"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_compute_table_impl.h"
    blob: "6640e86d8f7bdee746e77399f99fdd5e7e4e4776"
    lines: "16-35"
    symbol: "p521_ecmult_compute_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_compute_table_impl.h#L16-L35"
evidence_receipts:
  - claim: "p521_ecmult_multi has 0 exact-word matches in libsecp521r1; actual functions are p521_ecmult_multi_simple_var (L494) and p521_ecmult_multi_var (L661)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static repository-wide whole-word search at commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "dgen in p521_ecmult_compute_table (ecmult_compute_table_impl.h:30-34) is read-only and unaliased."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static inspection of p521_ecmult_compute_table and const parameter of p521_gej_add_ge_var."
links:
  - type: "about"
    target: "TASK-110115"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-080348"
  - type: "cites"
    target: "FND-106430"
follow_ups:
  - title: "Does p521_ecmult_multi_var return 0 cleanly when callback fails mid-batch after partial accumulation?"
    question: "In p521/src/ecmult_impl.h lines 661-695, when the callback returns 0 on a later Strauss chunk after prior chunks have accumulated into acc, does p521_ecmult_multi_var restore scratch checkpoints and return 0 without leaving stale output or leaked scratch?"
    why: "Ensures error handling across multi-chunk Strauss batches leaves scratch state clean and propagates callback failure."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does p521_ecmult_multi_simple_var handle inp_g_sc==NULL with n==0 and return canonical infinity?"
    question: "In p521/src/ecmult_impl.h lines 494-525, when p521_ecmult_multi_simple_var is called with inp_g_sc == NULL (or zero) and n == 0, does it write canonical infinity to r and return 1 without invoking cb?"
    why: "Confirms edge-case empty multi-scalar multiplication returns the group identity cleanly without null-dereferencing cb."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

A previously merged audit note directs readers to verify `p521_ecmult_multi` scratch sizing and alignment inside `p521/src/ecmult_impl.h`, repeating the symbol name `p521_ecmult_multi` in both its follow-up metadata and body text.

## The issue

This discrepancy concerns the prior audit note for `libsecp521r1`, not a defect in SHRINCS itself. No function or macro named `p521_ecmult_multi` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. The multi-scalar multiplication functions in `p521/src/ecmult_impl.h` are `p521_ecmult_multi_var` (line 661) and its zero-scratch fallback `p521_ecmult_multi_simple_var` (line 494).

## Does it matter

Citing a truncated, nonexistent function name breaks exact symbol searches in `p521/src/ecmult_impl.h` and makes downstream follow-up questions ambiguous between the batched scratch path (`p521_ecmult_multi_var`) and the zero-scratch fallback (`p521_ecmult_multi_simple_var`).

## What would fix it

Replace `p521_ecmult_multi` with `p521_ecmult_multi_var` (and, where relevant, `p521_ecmult_multi_simple_var`) in both locations of the merged audit note.

## Words I introduce

None.

## Detailed Evidence & Verification

### 1. Verbatim Quotes from `GRV-080348` (lines 31 and 102)

```yaml
  - title: "Verify p521_ecmult_multi scratch sizing and alignment without hsort"
```

```markdown
1. **Verify p521_ecmult_multi scratch sizing and alignment without hsort:** In p521/src/ecmult_impl.h, how does multi-scalar multiplication allocate and index scratch or precomputation tables for 521-bit group elements, and are all sizeof calculations overflow-free?
```

### 2. Actual Pinned Source in `p521/src/ecmult_impl.h` (`013586ad1456fa80b01f699955f872480ee61c04`)

```c
/* line 494 */
static int p521_ecmult_multi_simple_var(p521_gej *r, const p521_scalar *inp_g_sc, p521_ecmult_multi_callback cb, void *cbdata, size_t n) {
...
/* line 661 */
static int p521_ecmult_multi_var(const secp256k1_callback *error_callback, secp256k1_scratch *scratch, p521_gej *r, const p521_scalar *inp_g_sc, p521_ecmult_multi_callback cb, void *cbdata, size_t n) {
```

### 3. Clean-Room Verification Script & Result

```python
import pathlib, re

root = pathlib.Path("~/work/p521").expanduser()
exact = [str(p.relative_to(root)) for p in root.rglob("*")
         if p.is_file() and ".git" not in p.parts
         and re.search(r"\bp521_ecmult_multi\b", p.read_text(errors="ignore"))]
assert exact == [], f"Unexpected exact matches: {exact}"
print("p521_ecmult_multi exact matches:", len(exact))
```

Observed output at commit `5576d1da62415864b2046e0e208ad63f89d95258`:
- `git grep -nw p521_ecmult_multi`: **0 matches**.
- `p521/src/ecmult_impl.h:494` defines `p521_ecmult_multi_simple_var`; `p521/src/ecmult_impl.h:661` defines `p521_ecmult_multi_var`.

### 4. Answer to Assigned Task (`TASK-110115`)

`TASK-110115` asks whether `dgen` stays constant and unaliased throughout `p521/src/ecmult_compute_table_impl.h:30-34`.

- **Verified: Yes (no defect).**
  - `dgen` is a stack-local `p521_ge` variable declared at line 18, separate from `gj` (line 17), `ge` (line 18), `dgenj` (line 19), and the caller's `table` array (line 16).
  - `dgen` is written exactly once at line 28 via `p521_ge_set_gej_var(&dgen, &dgenj)` before the `for (j = 1; j < table_size; j++)` loop (lines 30-34).
  - Inside the loop, `&dgen` is passed only as the `const p521_ge *b` argument to `p521_gej_add_ge_var(&gj, &gj, &dgen, NULL)` (line 31), which never modifies `*b` and never takes or aliases its address against `&gj`, `&ge`, or `&table[j]`.
