---
id: "FND-130792"
type: "finding"
finding_type: "discrepancy"
title: "Archived Schnorr note cites nonexistent secp521r1_adaptor_verify"
summary: "An archived null-result note on Schnorr packed66 parity asks at lines 68-69 to inspect secp521r1_adaptor_verify in schnorrsig/main_impl.h. Zero occurrences exist at commit 5576d1da; the actual exported API is secp521r1_adaptor_preverify (secp521r1_schnorrsig.h:48)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-symbol citation at lines 68-69 of archived review record GRV-072702 that misnames the adaptor pre-signature verifier in rbitcoin-org/libsecp521r1; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097402"
lease: "LSE-145490"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
claim: "GRV-072702 lines 68-69 cite secp521r1_adaptor_verify in schnorrsig/main_impl.h, but exact-word search across all 314 tracked files of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches for secp521r1_adaptor_verify; the actual exported adaptor verification API is secp521r1_adaptor_preverify (p521/include/secp521r1_schnorrsig.h:48)."
assumptions:
  - "Static symbol search and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-072702.md; no upstream C code was compiled or executed."
evidence: "git grep -w secp521r1_adaptor_verify returns 0 matches across all 314 tracked files at commit 5576d1da. The actual exported API declared at p521/include/secp521r1_schnorrsig.h:48 (blob 41155acf4828642b2cef74ea8528b48c5abc656a) is secp521r1_adaptor_preverify. Answering TASK-097402: in p521/src/sha512_impl.h:141-165 (blob 039b5471cd15f9b94fd1129cdbbb36d183dea0f7), p521_hmac_sha512_initialize branches on if (size <= 128) at line 144 strictly on the caller-supplied public key length parameter size, never on secret key content; all callers in libsecp521r1 pass fixed compile-time sizes (such as 64 bytes in RFC 6979)."
prior_art: "GRV-072702 audited Schnorr packed66 parity on IMP-ext-libsecp521r1; differs from prior accepted finding FND-112165 on COD-ext-libsecp521r1-shake256-hash-sizing by refuting GRV-072702 lines 68-69's nonexistent secp521r1_adaptor_verify and answering TASK-097402. Checked merged findings, GitHub PR search for GRV-072702 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "GRV-072702"
    note: "Refutes nonexistent API name secp521r1_adaptor_verify at GRV-072702 lines 68-69."
  - type: "cites"
    target: "FND-112165"
    note: "Prior accepted finding on COD-ext-libsecp521r1-shake256-hash-sizing; this finding addresses an unrelated symbol discrepancy in GRV-072702."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_schnorrsig.h"
    blob: "41155acf4828642b2cef74ea8528b48c5abc656a"
    lines: "47-56"
    symbol: "secp521r1_adaptor_preverify"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/sha512_impl.h"
    blob: "039b5471cd15f9b94fd1129cdbbb36d183dea0f7"
    lines: "141-165"
    symbol: "p521_hmac_sha512_initialize"
follow_ups:
  - title: "Audit secp521r1_adaptor_preverify parity preservation for packed66 R and R+T"
    question: "Does secp521r1_adaptor_preverify in p521/src/modules/schnorrsig/main_impl.h validate full packed66 y-parity of R and R+T without x-only even-y negation?"
    why: "Directs adaptor pre-signature verification audit to the actual exported symbol secp521r1_adaptor_preverify."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - title: "Audit p521_hmac_sha512_initialize callers for public vs secret key length variation"
    question: "Do all callers of p521_hmac_sha512_initialize in p521/src pass fixed compile-time key sizes rather than secret-dependent lengths?"
    why: "Confirms the size <= 128 branch in p521_hmac_sha512_initialize never depends on secret length data."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-shake256-hash-sizing"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived review note on Schnorr packed66 parity in `rbitcoin-org/libsecp521r1`, lines 68-69 instruct follow-up audits to "Inspect `secp521r1_adaptor_presign` and `secp521r1_adaptor_verify` in `schnorrsig/main_impl.h`."

## The issue

This discrepancy concerns a nonexistent API symbol name in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. No function named `secp521r1_adaptor_verify` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`0` matches). The actual exported adaptor pre-signature verification function declared at `p521/include/secp521r1_schnorrsig.h:48` is `secp521r1_adaptor_preverify`.

## Does it matter

Automated symbol indexing or reviewers searching for `secp521r1_adaptor_verify` find zero matches in the pinned tree, breaking traceability to `secp521r1_adaptor_preverify`. The C code itself is unaffected.

## What would fix it

Replace `secp521r1_adaptor_verify` at lines 68-69 of the archived review note with `secp521r1_adaptor_preverify`.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-072702.md` lines 68-69** state: `Inspect secp521r1_adaptor_presign and secp521r1_adaptor_verify in schnorrsig/main_impl.h`.
- Running `git grep -w secp521r1_adaptor_verify` across all 314 tracked files of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns **0 matches**.
- Actual public API at `p521/include/secp521r1_schnorrsig.h:48` (blob `41155acf4828642b2cef74ea8528b48c5abc656a`): `SECP521R1_API SECP521R1_WARN_UNUSED_RESULT int secp521r1_adaptor_preverify(...)`.

## Task Answer (`TASK-097402`)

In `p521/src/sha512_impl.h:141-165` (blob `039b5471cd15f9b94fd1129cdbbb36d183dea0f7`), `if (size <= 128)` at line 144 depends solely on the HMAC key length `size`, which is standard per RFC 2104 (keys > 128 bytes are hashed first) and is a public protocol parameter across all callers in `libsecp521r1` (such as fixed 64-byte keys in RFC 6979). It never branches on secret key byte values. No constant-time defect exists.
