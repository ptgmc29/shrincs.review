---
id: "SPC-famb-spec-overview"
type: "spec-section"
title: "Family-B SHRINCS specification: overview, keys and signature sizes"
summary: "Overview of the Blockstream SHRINCS specification: a stateful UXMSS path with WOTS+C, a stateless SPHINCS+ path with PORS+FP, 96-byte secret and 32-byte public keys, and size and cost formulas. Stateful sizes grow per signature up to q = hsf and end at 2,564, 4,100 and 3,668 bytes for B, L and B32."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-12"
updated: "2026-12-20"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/3-overview.tex"
    lines: "1-116"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/3-overview.tex#L1-L116"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/4-params.tex"
    lines: "9-34"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L9-L34"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "6-22"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L6-L22"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "68-95"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L68-L95"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "4-31"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L4-L31"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "63-85"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L63-L85"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "153-190"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L153-L190"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "246-261"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L246-L261"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/11-data-structures.tex"
    lines: "25-53"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/11-data-structures.tex#L25-L53"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/11-data-structures.tex"
    lines: "102-112"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/11-data-structures.tex#L102-L112"
  - pin: "PIN-R1-famB-rs"
    path: "src/constants.rs"
    lines: "64-67"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/constants.rs#L64-L67"
  - pin: "PIN-R1-famB-rs"
    path: "src/constants.rs"
    lines: "102-126"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/constants.rs#L102-L126"
  - pin: "PIN-R1-famB-rs"
    path: "src/constants.rs"
    lines: "204-244"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/constants.rs#L204-L244"
  - pin: "PIN-R1-famB-rs"
    path: "tests/kat.rs"
    lines: "30-38"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/tests/kat.rs#L30-L38"
  - pin: "PIN-R1-famB-rs"
    path: "tests/kat.rs"
    lines: "61-72"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/tests/kat.rs#L61-L72"
links:
  - type: "part-of"
    target: "PIN-R1-famB-spec"
  - type: "cites"
    target: "FND-001022"
    note: "Records that the overview's worked size and hash-count rows omit the min(q, hsf) cap at the final position; the size table here applies that correction and adds B32."
  - type: "cites"
    target: "GRV-005071"
    note: "Enumerated every set and position pair and found the same depth sequence and maxima; this node adds the stateless comparison and the shrincs-rs cross-check."
  - type: "cites"
    target: "PIN-R1-famB-rs"
    note: "Rust length constants and the stateful test positions used as a cross-check."
license: "MIT"
---

# Family-B SHRINCS specification: overview, keys and signature sizes

`shrincs_spec/content/3-overview.tex` (all 116 lines) describes the family-B scheme. The size section below also uses
the parameter table (`4-params.tex`), the UXMSS chapter (`8-uxmss.tex`), the signing and verification algorithms
(`10-shrincs.tex`) and the wire layout (`11-data-structures.tex`) at the same commit.

- **Two modes.** The stateful path is an unbalanced, right-skewed XMSS (UXMSS) whose leaves are WOTS+C keys. The
  stateless path is an optimised SPHINCS+ variant with WOTS+C in the XMSS layers and PORS+FP as the few-time scheme
  (`CON-pors-fp`). It is used when state is lost or the stateful budget runs out.
- **Keys.** A 3n-byte seed is split into `SK.seed`, `SK.prf` and `PK.seed`. `PK.sf` and `PK.sl` are the two roots, and
  `PK.root` is a hash of both. The secret key is 6n bytes. The public key is `PK.seed ‖ PK.root`, 2n = 32 bytes.
- **Stateful signatures** carry `PK.sl`, `R`, a 4-byte grinding counter, the WOTS+C chains and the UXMSS path, so the
  verifier can rebuild `PK.root`. Their length depends on the signing position (next section).
- **Stateless signatures** carry `PK.sf`, a PORS+FP signature and `d` XMSS layers: a fixed 2,568, 4,104 and 3,680
  bytes for B, L and B32.
- **Verification cost** is given as hash counts for each mode and set.

## Stateful size by signing position

**Position.** `q` numbers stateful signatures from 1. Key generation stores `q = 0` (`10-shrincs.tex` lines 4-31);
`SignStateful` increments it before signing and refuses a value above `hsf + 1` (lines 63-85). Each set therefore has
`hsf + 1` stateful signatures: 142 for B, 190 for L and 211 for B32 (`hsf` = 141, 189 and 210).

**Depth limit.** The path for position `q` has `m = min(q, hsf)` nodes of 16 bytes. The internal node at level `i`,
for `0 ≤ i ≤ hsf − 2`, has the leaf for `q = i + 1` on its left and the rest of the tree on its right. The bottom
internal node, at level `hsf − 1`, has two leaves instead: `q = hsf` and `q = hsf + 1` (`8-uxmss.tex` lines 6-22).
Those siblings sit at the same depth, so both paths have `hsf` nodes (lines 68-95), while each earlier position is one
node shorter than the next.

**Length.** The overview's general formula and the wire layout (`11-data-structures.tex` lines 25-53) both give
`n + R_SIZE + c + l·n + m·n`: 308 + 16m bytes for B and B32 (l = 16) and 1076 + 16m for L (l = 64). The overview's worked
rows, `308 + 16q` for B and `1076 + 16q` for L, drop the cap. They are right through `q = hsf` and 16 bytes too high
at the final position (2,580 and 4,116 instead of 2,564 and 4,100). The overview has no worked row for B32.
`FND-001022` (accepted on the site at informational severity) records the B and L discrepancy, including the matching
hash-count rows `2042 + q` and `54 + q`, which also need `m` in place of `q`.

| Set | `hsf` | Positions | q = 1 | q = 2 | q = `hsf` | q = `hsf` + 1 | Stateless | Gap |
|:--|--:|:--|--:|--:|--:|--:|--:|--:|
| SHRINCS-B | 141 | 1-142 | 324 | 340 | 2,564 | 2,564 | 2,568 | 4 |
| SHRINCS-L | 189 | 1-190 | 1,092 | 1,108 | 4,100 | 4,100 | 4,104 | 4 |
| SHRINCS-B32 | 210 | 1-211 | 324 | 340 | 3,668 | 3,668 | 3,680 | 12 |

Sizes are in bytes; the gap is the stateless size minus the capped endpoint. The endpoints equal `max_stateful_size`
in `11-data-structures.tex` lines 102-112. `4-params.tex` line 34 states that `hsf` was chosen to keep the largest
stateful signature below the stateless one, and `SHRINCS.Verify` relies on that to tell the two apart by length
(`10-shrincs.tex` lines 246-261). At the final position the uncapped rows would give 2,580 bytes for B and 4,116 for
L, and the B expression applied to B32 would give 3,684, each above the stateless size. A verifier that receives an
`hsf`-node path tries both `q = hsf` and `q = hsf + 1` (lines 153-190).

**Reproduce.** This Python prints each set's sizes at positions 1, 2, `hsf` and `hsf + 1`, then the stateless size:

```python
n, R, c = 16, 32, 4
for name, l, hsf, k, m_max, d, hp in (("B", 16, 141, 6, 91, 2, 12), ("L", 64, 189, 6, 91, 2, 12),
                                      ("B32", 16, 210, 11, 111, 4, 8)):
    sf = lambda q: n + R + c + l * n + min(q, hsf) * n
    sl = n + R + (k + m_max) * n + d * (R + c + l * n + hp * n)
    print(name, [sf(q) for q in (1, 2, hsf, hsf + 1)], sl)
```

It prints `B [324, 340, 2564, 2564] 2568`, `L [1092, 1108, 4100, 4100] 4104` and `B32 [324, 340, 3668, 3668] 3680`.
The parameters are the rows of `4-params.tex` lines 16-29.

**Rust cross-check.** shrincs-rs at `PIN-R1-famB-rs` uses the same heights and documents that `HSF` gives `HSF + 1`
stateful leaves (`src/constants.rs` lines 64-67). Its `MAX_SF_SIZE` (`N + WOTS_SIGN_LEN + HSF·N`) and `SL_SIZE` are
built from the same terms (lines 102-126) and, with the per-set constants at lines 204-244, evaluate to the endpoints
and stateless sizes in the table. Its test source caps the expected stateful length at `HSF` (`tests/kat.rs` lines
30-38) and lists positions 1, 2, 3, 10, `HSF − 1`, `HSF` and `HSF + 1` (lines 61-72). That source shows the intended
lengths. It is not evidence that the suite has been run, and it was not run for this edit.

**Prior work.** `GRV-005071` enumerated all 543 set and position pairs and reached the same depth sequence and maxima.
This section puts the position definition, the B32 row and the stateless comparison on the overview node itself, so
a reader of the overview does not need that record.
