---
id: "FND-129999"
type: "finding"
title: "Prior audit note cites nonexistent secp521r1_hd_xpriv_derive instead of secp521r1_hd_derive_priv"
summary: "A merged audit note names secp521r1_hd_xpriv_derive for p521/src/modules/hd/main_impl.h lines 150-185, but that symbol does not exist anywhere in rbitcoin-org/libsecp521r1; the actual function defined at line 139 is secp521r1_hd_derive_priv."
authors: [81634424]
created: "2026-12-20T01:49:30Z"
updated: "2026-12-20T01:49:30Z"
license: "MIT"
baseline: "R4"
task: "TASK-110116"
lease: "LSE-144632"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified nonexistent symbol citation in merged record GRV-073059 against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258, misleading readers and breaking symbol lookups across the HD derivation audit surface."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258), GRV-073059 follow_ups[1] (lines 87-89) names 'secp521r1_hd_xpriv_derive' for p521/src/modules/hd/main_impl.h lines 150-185. Exact repository-wide search confirms 0 matches for secp521r1_hd_xpriv_derive; the actual function covering lines 139-205 is secp521r1_hd_derive_priv (declared in p521/include/secp521r1_hd.h:42 and defined in p521/src/modules/hd/main_impl.h:139). Separately, TASK-110116 is answered: p521_gej_double_var at p521/src/ecmult_compute_table_impl.h:27,46 maintains canonical infinity via p521_gej_impl_double_var (p521/src/group_impl.h:506-521)."
targets:
  - "GRV-073059"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-073059."
evidence: "Repository-wide git grep -nw secp521r1_hd_xpriv_derive at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns 0 matches. In p521/src/modules/hd/main_impl.h (blob 31370d670de098ffc26d7814324f28f8257b9b87), line 139 defines 'int secp521r1_hd_derive_priv(...)', whose body spans lines 139-205 including lines 150-185 cited by GRV-073059. For TASK-110116, p521/src/group_impl.h:506-526 confirms p521_gej_impl_double_var checks if (a->infinity) and calls p521_gej_set_infinity(r), and prime odd order n ensures 2*Q == O iff Q == O."
finder_confidence: 0.99
prior_art: "Checked merged findings, live GitHub PRs for GRV-073059 and secp521r1_hd_xpriv_derive, and MCP duplicate_check (duplicate: false). Extends prior COD-ext-libsecp521r1-scalar-group-ecmult coverage (FND-106430) by auditing p521_gej_double_var canonical infinity preservation for TASK-110116 and reporting an unacknowledged nonexistent-symbol discrepancy in GRV-073059."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "139-190"
    symbol: "secp521r1_hd_derive_priv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L139-L190"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_compute_table_impl.h"
    blob: "6640e86d8f7bdee746e77399f99fdd5e7e4e4776"
    lines: "16-49"
    symbol: "p521_ecmult_compute_table / p521_ecmult_compute_two_tables"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_compute_table_impl.h#L16-L49"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "506-526"
    symbol: "p521_gej_impl_double_var / p521_gej_double_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L506-L526"
evidence_receipts:
  - claim: "secp521r1_hd_xpriv_derive has 0 matches at commit 5576d1da62415864b2046e0e208ad63f89d95258 while secp521r1_hd_derive_priv is defined at p521/src/modules/hd/main_impl.h:139."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide symbol search and direct inspection of p521/src/modules/hd/main_impl.h."
  - claim: "p521_gej_double_var at ecmult_compute_table_impl.h:27,46 preserves canonical infinity via p521_gej_set_infinity."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static inspection of p521_gej_impl_double_var and P-521 odd prime group order property."
links:
  - type: "about"
    target: "TASK-110116"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-073059"
  - type: "cites"
    target: "FND-106430"
follow_ups:
  - title: "Does secp521r1_hd_derive_priv zero child and d on depth==255 rejection at main_impl.h:153-159?"
    question: "In p521/src/modules/hd/main_impl.h lines 153-159, when parent->data[7] == 255 triggers failure in secp521r1_hd_derive_priv, does the failure path unconditionally clear both child and the local scalar d before returning 0, including when child aliases parent?"
    why: "Confirms secret key hygiene and safe aliasing behavior on depth overflow in HD private child derivation."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does p521_hd_validate_xpriv reject non-canonical 7-byte header and top-7-bit nonzero scalar bytes?"
    question: "In p521/src/modules/hd/main_impl.h, does p521_hd_validate_xpriv verify the exact 7-byte private key header magic and reject 66-byte private scalar encodings with non-zero upper 7 bits or value >= n before returning 1?"
    why: "Ensures malformed 146-byte extended private keys cannot enter HD SHAKE256 derivation or bypass canonical scalar range checks."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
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

A previously merged audit note asks whether `secp521r1_hd_xpriv_derive` at `p521/src/modules/hd/main_impl.h` lines 150-185 validates all 146 bytes of an extended private key before invoking `p521_shake256_v4_init`.

## The issue

This discrepancy concerns the prior audit note for `libsecp521r1`, not a defect in SHRINCS itself. The symbol `secp521r1_hd_xpriv_derive` does not exist anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. The actual private child derivation function defined at `p521/src/modules/hd/main_impl.h` line 139 (covering lines 150-185) is `secp521r1_hd_derive_priv`.

## Does it matter

Citing a nonexistent public API name breaks symbol searches, misleads reviewers inspecting HD key derivation, and causes downstream follow-up work to reference a function name that cannot be found in headers or source files.

## What would fix it

Replace `secp521r1_hd_xpriv_derive` with `secp521r1_hd_derive_priv` in the merged audit note and cite `p521/src/modules/hd/main_impl.h` line 139.

## Words I introduce

None.

## Detailed Evidence & Verification

### 1. Verbatim Quote from `GRV-073059` (lines 87-89)

```yaml
  - title: "Does secp521r1_hd_xpriv_derive validate xpriv header, key range, and non-infinity before calling v4_init?"
    question: "In p521/src/modules/hd/main_impl.h lines 150-185, does xpriv child derivation validate all 146 bytes (magic header, 1 <= d < n) before invoking p521_shake256_v4_init for hd/hardened or hd/normal?"
    why: "Ensures corrupted or zero-initialized 146-byte xpriv structs cannot enter HD child SHAKE256 derivation."
```

### 2. Actual Pinned Source in `rbitcoin-org/libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)

In `p521/src/modules/hd/main_impl.h` (blob `31370d670de098ffc26d7814324f28f8257b9b87`), lines 139-159 define `secp521r1_hd_derive_priv`:

```c
int secp521r1_hd_derive_priv(const secp521r1_context *ctx, secp521r1_hd_xpriv *child, const secp521r1_hd_xpriv *parent, unsigned int index) {
...
    ok = p521_hd_validate_xpriv(parent, &d) & (parent->data[7] != 255);
```

### 3. Clean-Room Verification Script & Result

```python
import pathlib, re

root = pathlib.Path("~/work/p521").expanduser()
hits_wrong = []
hits_real = []
for p in root.rglob("*"):
    if p.is_file() and ".git" not in p.parts:
        txt = p.read_text(errors="ignore")
        if re.search(r"\bsecp521r1_hd_xpriv_derive\b", txt):
            hits_wrong.append(str(p.relative_to(root)))
        if re.search(r"\bsecp521r1_hd_derive_priv\b", txt):
            hits_real.append(str(p.relative_to(root)))

assert len(hits_wrong) == 0, f"Unexpected matches: {hits_wrong}"
assert "p521/src/modules/hd/main_impl.h" in hits_real
print("secp521r1_hd_xpriv_derive matches:", len(hits_wrong))
print("secp521r1_hd_derive_priv files:", sorted(hits_real))
```

Observed output at commit `5576d1da62415864b2046e0e208ad63f89d95258`:
- `git grep -nw secp521r1_hd_xpriv_derive`: **0 matches**.
- `git grep -nw secp521r1_hd_derive_priv`: **5 matches** (`p521/include/secp521r1_hd.h:42`, `p521/src/modules/hd/main_impl.h:139`, `p521/src/ctime_tests.c:304`, and unit test callers).

### 4. Answer to Assigned Task (`TASK-110116`)

`TASK-110116` asks whether `p521_gej_double_var` at `p521/src/ecmult_compute_table_impl.h:27` and `:46` maintains canonical infinity.

- **Verified: Yes (no defect).** In `p521/src/group_impl.h:506-526`:
  - `p521_gej_impl_double_var` explicitly checks `if (a->infinity)` (line 509) and invokes `p521_gej_set_infinity(r)` (line 510), producing canonical infinity (`r->infinity = 1`, `x = y = z = 0`), then returns immediately (line 514).
  - For any finite curve point `a` (`a->infinity == 0`), NIST P-521 has prime odd order `n`, so no affine point has `y == 0` and `2*Q == O` holds if and only if `Q == O` (documented at lines 507-508). Thus `p521_gej_double(r, a)` at line 520 can never produce an infinity result from a valid finite point, avoiding non-canonical `(0, 0, 0)` coordinates with `infinity == 0`.
  - `p521_gej_double_var` (lines 522-526) runs `P521_GEJ_VERIFY(a)` on entry and `P521_GEJ_VERIFY(r)` on exit, guaranteeing canonical infinity propagation into `p521_ge_set_gej_var(&dgen, &dgenj)` (line 28) and `p521_ecmult_compute_table(table_261, window_g, &g261)` (line 48).
