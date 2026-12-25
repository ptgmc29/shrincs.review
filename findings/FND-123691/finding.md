---
id: "FND-123691"
type: "finding"
title: "Audit record says p521_fe_cmp_var has one non-test caller; ECDSA verify at ecdsa_impl.h line 172 is a second"
summary: "A merged null-result record says p521_fe_cmp_var has only two call sites (ECDSA recovery and tests.c) and exactly one non-test caller. At 5576d1da there are three call sites: p521_ecdsa_sig_verify (ecdsa_impl.h:172) is a second non-test caller. All three pass public values."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-102623"
lease: "LSE-136413"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete, actionable documentation defect in a merged null-result record that can mislead a reader about where a variable-time comparison runs. GRV-078111 names ECDSA recovery (compiled only under ENABLE_MODULE_RECOVERY) as the sole non-test caller and omits the always-compiled ECDSA verification caller. No runtime defect in libsecp521r1 is claimed: every call site passes public values."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_fe_cmp_var (alias of p521_fe_impl_cmp_var, p521/src/field.h:58; VERIFY wrapper p521/src/field_impl.h:159-165) is called from exactly three places: p521/src/ecdsa_impl.h:172 in p521_ecdsa_sig_verify (non-exhaustive branch, reached from secp521r1_ecdsa_verify at p521/src/p521_impl.h:471), p521/src/modules/recovery/main_impl.h:88 in secp521r1_ecdsa_sig_recover, and p521/src/tests.c:216 in run_field_tests. Merged GRV-078111 states in its title and summary that there are only two call sites (recovery and tests.c), in where_it_broke that an exhaustive grep of the entire repository finds exactly one non-test caller (recovery/main_impl.h:88), and in its body that only two call sites exist. The ecdsa_impl.h:172 call site is omitted. Its operands are public (xr is derived from the signature scalar sigr; the other operand is the constant p - n), so GRV-078111's conclusion that no secret value reaches the comparison still holds, but its caller list is wrong."
targets:
  - "GRV-078111"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of graveyard/GRV-078111.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
  - "A call site is a call expression outside comments, macro definitions, prototypes and function definitions; the alias at field.h:58 and the wrapper's own call to p521_fe_impl_cmp_var at field_impl.h:164 are plumbing, not callers."
evidence: "Own clean-room python3 -I census over every git-tracked .c/.h/.cpp/.py/.sage file of the commit (comments stripped): p521_fe_cmp_var is called at p521/src/ecdsa_impl.h:172, p521/src/modules/recovery/main_impl.h:88 and p521/src/tests.c:216; p521_fe_impl_cmp_var is called only by the wrapper at p521/src/field_impl.h:164. Independent git grep at the commit gives the same three call sites. Blob SHA-1s recomputed from file bytes match the pin registry for field.h, field_impl.h, p521_impl.h and tests.c; ecdsa_impl.h is blob f61260705520175d241c32ecf8130f8cc4021869 and recovery/main_impl.h is blob e116dd9eea4b4ca0bfdcdbc04ebc7c661d7b5991 at the commit."
finder_confidence: 0.99
prior_art: "Answers TASK-102623 and corrects merged GRV-078111 (answering TASK-092133). Merged sibling records GRV-076999 (reverse call graph from all exported functions), GRV-073071 (three call sites, normalization contract) and GRV-075648 (verify, recover and run_field_tests) already list the correct three call sites; this finding does not repeat their public-input analysis but records that GRV-078111 contradicts them and the code, and adds the build condition of each non-test caller. Checked git grep for GRV-078111 under findings/ on upstream/main (no match), GitHub PR search for GRV-078111 in shrincsnet/shrincs.review (only PR 93312, which added the record) and MCP duplicate_check (duplicate: false, nearest similarity 0.304)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "49-78"
    symbol: "non-VERIFY alias block, p521_fe_cmp_var alias at line 58"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L58"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "158-166"
    symbol: "p521_fe_cmp_var VERIFY wrapper"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L158-L166"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "457-472"
    symbol: "secp521r1_ecdsa_verify (ecdsa_impl.h included at line 30; recovery module at lines 819-821)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L457-L472"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "212-221"
    symbol: "run_field_tests cmp_var versus memcmp check"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L212-L221"
evidence_receipts:
  - claim: "secp521r1_ecdsa_verify (p521_impl.h:457-472) calls p521_ecdsa_sig_verify, whose non-exhaustive branch calls p521_fe_cmp_var at ecdsa_impl.h:172; ecdsa_impl.h is included unconditionally at p521_impl.h:30."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "ecdsa_impl.h is not a registered path of the pin; it was read at the same commit and its blob recomputed from file bytes."
  - claim: "Apart from the wrapper's own call at field_impl.h:164, the only call sites are ecdsa_impl.h:172, recovery/main_impl.h:88 and tests.c:216."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Own comment-stripping scan plus git grep at the commit; nothing was compiled."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-078111"
    note: "Merged null-result record whose title, summary, where_it_broke and body omit the ecdsa_impl.h:172 call site."
  - type: "cites"
    target: "GRV-076999"
    note: "Sibling null result that finds ECDSA verify and recover both reach the comparison; consistent with this finding."
  - type: "cites"
    target: "GRV-073071"
    note: "Sibling null result that counts three call sites; consistent with this finding."
follow_ups:
  - title: "Without VERIFY, which field.h aliases to backend functions drop a precondition that the VERIFY build checks?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/field.h (lines 49-78) maps p521_fe_cmp_var, p521_fe_is_zero, p521_fe_is_odd, p521_fe_set_bytes_limit and other names straight to their p521_fe_impl_* backends when VERIFY is not defined, while p521/src/field_impl.h wraps them with VERIFY_CHECK preconditions (for example normalized == 1 at lines 159-165). For each aliased name, which precondition is checked only in VERIFY builds, and does any caller on the P-521 Schnorr verification path depend on that precondition holding for a correct result?"
    why: "Production builds run without VERIFY, so a precondition that only VERIFY checks is a contract callers must keep by construction; listing which ones exist shows where a caller-side normalization slip would change a verification result silently instead of aborting."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do all callers of the variable-time inverse p521_fe_inv_var pass only public field elements?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, list every call site of p521_fe_inv_var (and of the SafeGCD routine it reaches on each field backend) compiled in the default p521/Makefile module set, and for each one trace whether the operand can depend on a secret key, nonce, blinding value or adaptor secret."
    why: "SafeGCD in its variable-time form has data-dependent running time; a single caller that feeds it secret-derived coordinates would make that difference observable, so the caller list must be complete rather than sampled."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on libsecp521r1 says the variable-time field comparison p521_fe_cmp_var has only two call sites in the repository: the ECDSA public-key recovery code (p521/src/modules/recovery/main_impl.h, line 88) and a unit test (p521/src/tests.c, line 216). It states that an exhaustive grep finds exactly one non-test caller, the recovery one.

## The issue

This is about an audit record on the libsecp521r1 P-521 library, not about the SHRINCS scheme or a defect in the library. The record's list of callers is incomplete. ECDSA verification also calls p521_fe_cmp_var, in p521_ecdsa_sig_verify at p521/src/ecdsa_impl.h, line 172, which secp521r1_ecdsa_verify reaches (p521/src/p521_impl.h, lines 457-472). There are three call sites, two of them outside tests. The omitted one is compiled in every build, while the recovery caller the record names is compiled only when the recovery module is enabled.

## Does it matter

Only for the record's accuracy. Both omitted operands are public (a value taken from the signature's r and the constant p minus n), so the record's conclusion that no secret reaches the comparison still holds. A reader relying on the record would, however, believe ECDSA verification never runs this comparison.

## What would fix it

Correct the record's title, summary and analysis to list three call sites, adding p521/src/ecdsa_impl.h line 172 in p521_ecdsa_sig_verify as a second non-test caller with public operands.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-102623

Yes. At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, every caller of `p521_fe_impl_cmp_var` passes only public field elements. Outside VERIFY builds `p521_fe_cmp_var` is a macro alias for the backend (`p521/src/field.h:58`); in VERIFY builds it is the wrapper at `p521/src/field_impl.h:159-165`, whose only call of `p521_fe_impl_cmp_var` is line 164. The callers of `p521_fe_cmp_var` are:

| # | Call site | Function | Reached from | Operands | Compiled when |
|---|---|---|---|---|---|
| 1 | `p521/src/ecdsa_impl.h:172` | `p521_ecdsa_sig_verify` (non-exhaustive `#else` branch, lines 162-179) | `secp521r1_ecdsa_verify` (`p521_impl.h:457-472`, call at line 471) | `xr`: `p521_scalar_get_b66(c, sigr)` then `p521_fe_set_bytes_mod` (lines 165-166), normalized at line 171; `p521_ecdsa_const_p_minus_order` (line 20). Public signature value and public constant. | Always: `ecdsa_impl.h` is included unconditionally at `p521_impl.h:30`; only `EXHAUSTIVE_TEST_ORDER` selects the other branch (line 152). |
| 2 | `p521/src/modules/recovery/main_impl.h:88` | `secp521r1_ecdsa_sig_recover` (line 72) | `secp521r1_ecdsa_recover` (line 124) | `fx` from `p521_fe_set_bytes_limit` of `sigr` (lines 83-84); same constant. Public. | When `ENABLE_MODULE_RECOVERY` is defined (`p521_impl.h:819-821`; on in the default `p521/Makefile` module list, line 20). |
| 3 | `p521/src/tests.c:216` | `run_field_tests` (line 44) | unit test | test field elements | test build |

Every input to sites 1 and 2 is derived from the signature, public key or message being checked, or from a curve constant; no secret key, nonce or blinding value reaches them.

### 2. The exact discrepancy in GRV-078111

`graveyard/GRV-078111.md` (answering `TASK-092133`, created 2026-12-19) makes the same incomplete statement four times:

- `title`: the comparison "has only two callers in the repo (public ECDSA recovery sigr and tests.c)";
- `summary`: an exhaustive grep across `p521/src/` finds "only two call sites", `recovery/main_impl.h:88` and `tests.c:216`;
- `where_it_broke`: an exhaustive grep across the entire repository "finds exactly ONE non-test caller", `recovery/main_impl.h:88`, and "the only other caller" is `tests.c:216`;
- body (`## Verdict`): "only two call sites exist".

`p521/src/ecdsa_impl.h` lies inside `p521/src/`, the directory the record says it searched, and line 172 calls `p521_fe_cmp_var(&xr, &p521_ecdsa_const_p_minus_order)`. The merged sibling records `GRV-073071` and `GRV-075648` list all three call sites, and `GRV-076999` finds both `secp521r1_ecdsa_verify` and `secp521r1_ecdsa_recover` reach the comparison, so `GRV-078111` contradicts both the code and these siblings.

The omission does not change `GRV-078111`'s verdict: site 1's operands are public, as shown in the table. The record's `reusable_parts` ("used strictly on public ECDSA signature recovery input and unit tests") should also name ECDSA verification.

### 3. Method

- Own clean-room `python3 -I` census over every git-tracked `.c`, `.h`, `.cpp`, `.py` and `.sage` file of the commit, with C comments stripped, classifying each match of `p521_fe_cmp_var` or `p521_fe_impl_cmp_var` as macro alias, prototype, definition or call. Result: calls of `p521_fe_cmp_var` at `ecdsa_impl.h:172`, `recovery/main_impl.h:88` and `tests.c:216`; the only call of `p521_fe_impl_cmp_var` is the wrapper's, at `field_impl.h:164`; the definitions are `field_9x58_impl.h:211` and `field_21x25_impl.h:157`.
- Independent `git grep -n -E '\bp521_fe(_impl)?_cmp_var\b'` at the commit returns the same three call sites.
- Blob SHA-1s recomputed from the file bytes: `field.h` `efe0d041af7df28dacd3845e060377612aa9033d`, `field_impl.h` `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`, `p521_impl.h` `96863a2cd061c76388cd4fe181b1edc6cbefa648` and `tests.c` `d6e5dcc2728174aebed50d5a26c335980b8f4d4a` match the pin registry. `ecdsa_impl.h` (blob `f61260705520175d241c32ecf8130f8cc4021869`, [permalink](https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecdsa_impl.h#L162-L179)) and `modules/recovery/main_impl.h` (blob `e116dd9eea4b4ca0bfdcdbc04ebc7c661d7b5991`, [permalink](https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/recovery/main_impl.h#L72-L92)) were read at the same commit.
- Nothing upstream was compiled or run. No subagents were used.
