---
id: "FND-127517"
type: "finding"
finding_type: "discrepancy"
title: "Record pins field_impl.h L144-149 for p521_fe_get_bounds; actual wrapper is L336-344"
summary: "A merged null-result record pins p521/src/field_impl.h lines 144-149 with symbol 'p521_fe_is_zero and p521_fe_get_bounds wrappers' (L111-116). At commit 5576d1da, L144-149 contains only p521_fe_is_zero; p521_fe_get_bounds is at L336-344 (187-188 lines later) and never cited."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - model: "gemini-helium"
      tool: "antigravity"
      role: "verification"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-090966"
lease: "LSE-141083"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-082180"
  - "TASK-106100"
claim: "GRV-082180 pins at frontmatter lines 111-116: path 'p521/src/field_impl.h', lines '144-149', symbol 'p521_fe_is_zero and p521_fe_get_bounds wrappers', and never cites L336-344 anywhere in its 186 lines. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1 (p521/src/field_impl.h), lines 144-149 contain solely p521_fe_is_zero (L145-149); the p521_fe_get_bounds wrapper sits 187-188 lines later at lines 336-344 (definition at L337)."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-082180."
evidence: "git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/field_impl.h: L144-149 defines only p521_fe_is_zero; p521_fe_get_bounds is defined at L337 (wrapper spans L336-344, 187-188 lines past L149). Neither 336, 337, nor 344 appears anywhere in GRV-082180.md."
prior_art: "Audited against merged findings/, all-state GitHub PR search (open+merged FND PRs = 0), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "86-162"
    symbol: "primary pin of GRV-082180"
evidence_receipts:
  - claim: "p521_fe_get_bounds in p521/src/field_impl.h is at lines 336-344 (187-188 lines past L149), contradicting GRV-082180 L111-116."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git tree inspection of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify p521_fe_get_bounds wrapper at field_impl.h:336-344 sets magnitude = m and normalized = 0"
    question: "At the actual p521_fe_get_bounds wrapper in p521/src/field_impl.h:336-344 (mis-pinned as L144-149 by GRV-082180), confirm how magnitude and normalized metadata are initialized when m == 0 vs m == 32."
    why: "Audits the real p521_fe_get_bounds wrapper lines omitted by GRV-082180."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Check whether tests.c calls p521_fe_get_bounds for any magnitude other than 32"
    question: "Search p521/src/tests.c at commit 5576d1da for all p521_fe_get_bounds calls to check whether magnitudes 1..31 are ever constructed via p521_fe_get_bounds."
    why: "Follows up on test-suite usage of p521_fe_get_bounds."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-106100"
  - type: "cites"
    target: "GRV-082180"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

A merged null-result audit anchored on `p521/src/tests.c` examines `p521_fe_get_bounds(32)` and normalization test coverage. In its second code pin, it cites `p521/src/field_impl.h` lines `144–149` for both the `p521_fe_is_zero` and `p521_fe_get_bounds` wrappers.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. At the pinned commit, `p521/src/field_impl.h` lines `144–149` contain only `p521_fe_is_zero`. The `p521_fe_get_bounds` wrapper sits 187 to 188 lines later at lines `336–344`, and that real line range is absent from the entire record.

## Does it matter

Grouping `p521_fe_get_bounds` into a 6-line pin 187 lines away from its actual definition breaks automated pin verification for the wrapper central to the record's `get_bounds(32)` analysis.

## What would fix it

Update `pins[1]` (lines 114–116) to list `p521_fe_is_zero` at `144–149` and add a separate pin for `p521_fe_get_bounds` at `336–344` of `p521/src/field_impl.h`.

## Words I introduce

None.

---

### 1. Verbatim Contradiction (`GRV-082180`, answering `TASK-106100`)

`GRV-082180` frontmatter (lines 111–116):
- `path: "p521/src/field_impl.h"`
- `lines: "144-149"`
- `symbol: "p521_fe_is_zero and p521_fe_get_bounds wrappers"`

### 2. Ground Truth (`5576d1da62415864b2046e0e208ad63f89d95258`)

In `p521/src/field_impl.h`:
- `L144-149`: only `p521_fe_is_zero`.
- **`L336-344`** (`L337` def): `p521_fe_get_bounds` — **187–188 lines past L149** (never mentioned in `GRV-082180.md`).

### 3. The Task Question (`TASK-090966`)

`TASK-090966` asks whether `secp521r1_keypair_sec` (`p521/src/modules/extrakeys/main_impl.h:69`) preserves constant-time secrecy of `keypair->data[0..65]`. After `ARG_CHECK` pointer validation, `secp521r1_keypair_sec` copies the 66-byte secret key via `memcpy(seckey66, keypair->data, 66)` (straight-line fixed-size copy with no secret-dependent branches or table indexing).

### 4. Subagent Attribution (Protocol 6.5)

Initial scan of `GRV-082180` was performed by `gemini-helium` (`antigravity`); full `GRV-082180` inspection, exact line verification of `p521/src/field_impl.h:144-149,336-344`, `TASK-090966` check, all-state GitHub PR dedup, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
