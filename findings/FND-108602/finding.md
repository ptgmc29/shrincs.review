---
id: "FND-108602"
type: "finding"
title: "sender_create_outputs skips the promised zeroing of generated_outputs on three early illegal-argument returns"
summary: "In rbitcoin-org/libsecp521r1, the Silent Payments sender header says generated_outputs are zeroed on error, illegal arguments included. Three early checks (unbuilt context, NULL recipients, NULL output pointer) return 0 before the zeroing loop. Confirmed by execution."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18T23:45:00Z"
updated: "2026-12-18T23:45:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-087457"
lease: "LSE-119138"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete, actionable documentation-versus-implementation defect that can plausibly confuse an implementer who relies on the documented zeroing. Every affected path needs an illegal argument plus a non-aborting illegal callback, and outputs are public keys, so there is no security-property consequence; the defect is the broken documented guarantee."
claim: "At rbitcoin-org/libsecp521r1 5576d1da62415864b2046e0e208ad63f89d95258, p521/include/secp521r1_silentpayments.h L55-77 documents secp521r1_silentpayments_sender_create_outputs as returning 0 on failure including 'illegal argument', and documents generated_outputs as 'zeroed on error'. The implementation (p521/src/modules/silentpayments/main_impl.h L157-292) zeroes generated_outputs only in the loop at L181-184 and in p521_sp_clear_generated_outputs on later failures. Three ARG_CHECKs return 0 before or during that loop with outputs unwritten when the illegal callback returns: ARG_CHECK(is_built) at L177 (all outputs), ARG_CHECK(recipients != NULL) at L179 (all outputs), and ARG_CHECK(generated_outputs[i] != NULL) at L182 (outputs after index i). Every other failure path tested, ARG_CHECK and non-ARG_CHECK, returns with all outputs zeroed."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "The caller installs a non-aborting illegal callback with secp521r1_context_set_illegal_callback (as p521/src/test_verify.c L753-778 does); with the default aborting callback these paths end the process instead."
  - "The caller passes an illegal argument: an unbuilt context (a destroyed preallocated context, or the static context under USE_EXTERNAL_DEFAULT_CALLBACKS), NULL recipients (declared SECP521R1_ARG_NONNULL(3)), or a NULL entry in generated_outputs."
evidence: "Built p521/src/secp521r1.c and the two precomputed-table units from source at the pin (gcc 14.2, -std=c89 -O1, no VERIFY, extrakeys/hd/schnorrsig/silentpayments modules), and linked evidence/poc.c, a harness written for this task. It installs a returning illegal callback, builds two valid recipients and one valid 66-byte secret key, prefills two secp521r1_pubkey outputs with 0xAA, and calls sender_create_outputs under eight conditions. Output in evidence/output.txt. Valid call: returns 1, both outputs written. recipients = NULL: returns 0, both outputs still 0xAA. generated_outputs[0] = NULL: returns 0, output 1 still 0xAA. generated_outputs[1] = NULL: returns 0, output 0 zeroed, output 1 still 0xAA. Unbuilt context (preallocated context after secp521r1_context_preallocated_destroy, returning callback kept): returns 0, both outputs still 0xAA. Controls after the loop: outpoint = NULL (L185), n_seckeys = n_keypairs = 0 (L186) and an out-of-range secret key (L211-217) each return 0 with both outputs zeroed."
evidence_receipts:
  - claim: "Three early ARG_CHECK returns (L177, L179, L182) leave generated_outputs unwritten while every later failure path zeroes them."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Single platform (x86-64, gcc 14.2, no VERIFY), executed locally from source; L180 with n_recipients == 0 has no outputs to zero and was not counted."
    evidence_path: "findings/FND-108602/evidence/output.txt"
  - claim: "The header documents generated_outputs as zeroed on error and lists illegal argument among the failure causes."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Documentation reading only."
finder_confidence: 0.95
prior_art: "Checked MCP search and duplicate_check for sender_create_outputs, generated_outputs and 'zeroed on error', the graveyard and findings on main (eleven graveyard records mention sender_create_outputs; none concerns the header's zeroing promise), and gh pr list on shrincsnet/shrincs.review for sender_create_outputs, generated_outputs and 'silentpayments zeroed'. FND-106430 concerns 66-byte serializers pre-zeroing to a valid point, a different surface. Open questions TASK-087502 (partial loop), TASK-087140 and TASK-087141 (zeroing order) ask about neighbouring lines and have no answer on main. For the general no-zeroing-contract pattern elsewhere in the library, GRV-071119 and GRV-071470 found no defect because those headers make no zeroing promise; this function's header does."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "55-88"
    symbol: "secp521r1_silentpayments_sender_create_outputs documentation and declaration"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L55-L88"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "157-292"
    symbol: "secp521r1_silentpayments_sender_create_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L157-L292"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "40-45"
    symbol: "ARG_CHECK returns 0 after the illegal callback"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L40-L45"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-071119"
    note: "GRV-071119 found no defect in an unzeroed output on an early ARG_CHECK because that header makes no zeroing promise. This finding differs: the sender header promises zeroing on error and names illegal arguments as errors."
  - type: "cites"
    target: "GRV-071407"
    note: "GRV-071407 covered zero scan_pubkey handling in the same Silent Payments module; this finding concerns the documented output-zeroing contract of the sender."
follow_ups:
  - title: "Does recipient_scan_outputs keep its 'Zeroed on failure' promise for found_outputs on every failure path?"
    question: "p521/include/secp521r1_silentpayments.h L199-232 documents secp521r1_silentpayments_recipient_scan_outputs as returning 0 on invalid arguments, an invalid or corrupted prevouts_summary, an invalid scan_key66, or an invalid derived tweak, with found_outputs 'Zeroed on failure'. Does main_impl.h (from L519) zero every found_outputs entry, and set *n_found_outputs to 0, on all of these paths? That includes early ARG_CHECKs before any zeroing and failures that occur after some matches have already been written in the scan loop."
    why: "The scanner processes untrusted transaction data, so its failure paths, unlike the sender's, are reachable with valid arguments. A wallet that trusts the documented zeroing could record a partial match list from a failed scan as found payments."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Do libsecp521r1 tests assert the Silent Payments 'zeroed on error' guarantees with a returning illegal callback?"
    question: "Is there any test in p521/src/test_verify.c, tests.c or fuzz/fuzz_p521.c that installs a counting, returning illegal callback, prefills the outputs of secp521r1_silentpayments_sender_create_outputs and recipient_scan_outputs with a non-zero pattern, and asserts they are zeroed after each failure? The failures to cover are illegal arguments (including NULL recipients and an unbuilt context), invalid keys, and group-limit overflow. If not, which documented zeroing guarantees are unverified?"
    why: "The sender's guarantee already fails on three early checks without any test noticing. A test fixes the documented behaviour so that reordering ARG_CHECKs cannot silently break it again."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The libsecp521r1 Silent Payments header (secp521r1_silentpayments.h, lines 55-77) says the sender function returns 0 on failure, and lists "illegal argument" among the failure causes. It describes the generated outputs as "zeroed on error".

## The issue

This is about the libsecp521r1 library, not SHRINCS itself. Three early argument checks in the sender function return 0 before it clears the outputs (modules/silentpayments/main_impl.h, lines 177, 179 and 182). These are an unbuilt context, a missing recipients array, and a missing output pointer partway through the array. When the caller's illegal-argument handler returns instead of aborting, the function reports failure but leaves some or all outputs exactly as the caller left them. Every later failure does clear them.

## Does it matter

There is no security impact: the outputs are public keys, the default handler aborts, and the affected paths need an illegal argument. A caller who follows the documented guarantee, and treats cleared outputs as a failure signal or reuses output buffers between calls, could read stale keys from an earlier call as new outputs.

## What would fix it

Clear every non-missing output before any other argument check, including the context check, as the key-pair constructor does. Alternatively, state in the header that outputs are cleared only once the output array and recipients have been accepted.

## Words I introduce

- Illegal-argument handler: the callback a caller installs to be told about invalid arguments; by default it aborts the process.
- Unbuilt context: a context whose precomputed signing tables are not present, such as one already destroyed.

## Details

Source trace at commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/modules/silentpayments/main_impl.h`:

- L176 `VERIFY_CHECK(ctx != NULL)`; L177 `ARG_CHECK(p521_ecmult_gen_context_is_built(&ctx->ecmult_gen_ctx))`; L178 `ARG_CHECK(generated_outputs != NULL)`; L179 `ARG_CHECK(recipients != NULL)`; L180 `ARG_CHECK(n_recipients > 0)`.
- L181-184: for each `i`, `ARG_CHECK(generated_outputs[i] != NULL)` then `memset(generated_outputs[i], 0, ...)`.
- Every failure after L184, whether an ARG_CHECK at L185-201, a `pubkey_load` failure at L202-207, an invalid secret key at L211-217, a keypair failure at L222-229, a zero sum at L232-238, an input-hash failure at L248-251 or a failure in the output loop at L257-287, either returns after the L181-184 loop has zeroed every entry or calls `p521_sp_clear_generated_outputs`. Outputs are only written in the output loop.

Unwritten-output cases (`ARG_CHECK` returns 0 per `p521_impl.h` L40-45 when the callback returns):

| Check | Outputs left unwritten | How the run reached it |
|---|---|---|
| L177 `is_built` | all | preallocated context after `secp521r1_context_preallocated_destroy` |
| L179 `recipients != NULL` | all | `recipients = NULL`, `n_recipients = 2` |
| L182 `generated_outputs[i] != NULL` | entries after `i` | `generated_outputs[0] = NULL`, or `[1] = NULL` |

L178 (`generated_outputs == NULL`) and L180 (`n_recipients == 0`) leave nothing that could be zeroed and are not counted.

Execution results (`evidence/output.txt`, from `evidence/poc.c` linked against the pinned sources built from source):

```
valid call (control)                       -> 1, out[0] written, out[1] written
recipients = NULL (L179)                   -> 0, out[0] UNCHANGED(0xAA), out[1] UNCHANGED(0xAA)
generated_outputs[0] = NULL (L182)         -> 0, out[0] UNCHANGED(0xAA), out[1] UNCHANGED(0xAA)
generated_outputs[1] = NULL (L182)         -> 0, out[0] zeroed, out[1] UNCHANGED(0xAA)
outpoint = NULL (L185, after zeroing loop) -> 0, out[0] zeroed, out[1] zeroed
n_seckeys = n_keypairs = 0 (L186)          -> 0, out[0] zeroed, out[1] zeroed
seckey >= n (non-ARG_CHECK error)          -> 0, out[0] zeroed, out[1] zeroed
unbuilt context (L177)                     -> 0, out[0] UNCHANGED(0xAA), out[1] UNCHANGED(0xAA)
```

In the `generated_outputs[0] = NULL` row, `out[0]` is the caller's own buffer; the library sees only the NULL pointer, so the cell shows the untouched buffer.

Possible fix (one shape): after `ARG_CHECK(generated_outputs != NULL)`, zero every non-NULL `generated_outputs[i]` for `i < n_recipients` in a first pass, then run the `is_built`, `recipients`, and per-entry NULL checks. This mirrors `secp521r1_keypair_create` (extrakeys L47-49), which zeroes its output before checking `is_built`.
