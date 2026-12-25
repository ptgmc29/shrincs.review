---
id: "FND-125442"
type: "finding"
title: "Record says the asked-about scan test lines exist in no pinned file; they are in the pinned fuzz harness"
summary: "A merged null-result record says the task's statements (tx_out = pk at L249, tx_outs[0] = &tx_out at L250, tx_outs[1] and fos[1] at L241 and L243, nf = 0 at L245) occur in no pinned file. At 5576d1da all of them are at exactly those lines of p521/fuzz/fuzz_p521.c, a file the pin lists."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-088937"
lease: "LSE-138905"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly mislead a reader. The record's headline answer says the task's premise points at code that does not exist; the code exists at the cited lines of a pinned file, and the record analysed different code instead. Its general conclusion (a by-value pubkey copy into a one-element array is safe) still holds for the fuzz harness."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-082477 says in its title that 'the task's line numbers (241-250) and its tx_out = pk statement match no pinned file', in what_was_tried that the statements 'occur in no pinned file', in reusable_parts that 'tx_out = pk at L241-250 exists in no pinned file', and in its body 'Answer: safe; and the cited lines exist in no pinned file.' At 5576d1da p521/fuzz/fuzz_p521.c (blob 6c75db8d, listed in the pin) has const secp521r1_pubkey *tx_outs[1] at L241, secp521r1_silentpayments_found_output *fos[1] at L243, uint32_t nf = 0 at L245, tx_out = pk at L249, tx_outs[0] = &tx_out at L250 and the scan call at L253."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
evidence: "fuzz_p521.c (blob 6c75db8d; the pin's path list includes p521/fuzz/fuzz_p521.c with this blob) L238-256: if (len >= 203) { secp521r1_silentpayments_prevouts_summary ps; secp521r1_pubkey pk, tx_out; const secp521r1_pubkey *tx_outs[1] (L241); secp521r1_silentpayments_found_output fo; ... *fos[1] (L243); unsigned char sk[66]; uint32_t nf = 0 (L245); ... FUZZ_CHECK(secp521r1_ec_pubkey_create(...) == 1) (L248); tx_out = pk (L249); tx_outs[0] = &tx_out (L250); fos[0] = &fo (L251); memcpy(ps.data, buf, 203) (L252); ok = secp521r1_silentpayments_recipient_scan_outputs(fuzz_ctx, fos, &nf, tx_outs, 1, sk, &ps, &pk, NULL, NULL) (L253); FUZZ_CHECK(nf <= 1) (L254)."
prior_art: "Checked git grep over findings and graveyard for GRV-082477 (no other record mentions it), gh pr list --state all for the record ID, and MCP duplicate_check (no duplicate). GRV-073114 and GRV-072741 cover how the public-key loader treats an all-zero key object, which is the subject of the task this lease answers; neither concerns the fuzz harness lines. This finding corrects GRV-082477's statement that the lines do not exist."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "238-256"
    symbol: "silent-payments scan case: tx_outs[1], fos[1], nf = 0, tx_out = pk, scan call"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L238-L256"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "71-92"
    symbol: "case 0: pubkey parse and re-serialize round trip"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L71-L92"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "329-350"
    symbol: "secp521r1_ec_pubkey_cmp (zeroes a failed serialization at L338-341)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L329-L350"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "753-767"
    symbol: "zeroed pubkey passed to secp521r1_ec_pubkey_serialize"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L753-L767"
evidence_receipts:
  - claim: "The statements the record says exist in no pinned file are at L241-253 of p521/fuzz/fuzz_p521.c, a pinned file."
    pin_index: 0
    method: "source"
    result: "contradicts"
    limitations: "Static reading of the pinned blob; blob matches the pin's path list."
  - claim: "Fuzz case 0 only passes public keys that parsed successfully to serialize and compare."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading; the harness was not run."
  - claim: "test_verify.c passes an all-zero public key object to serialize and expects 0 and one callback."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static reading; the test was not run."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-082477"
    note: "The record whose 'no pinned file' statement this finding corrects."
  - type: "cites"
    target: "GRV-073114"
    note: "Prior null result on how the public-key loader separates an all-zero key object from a valid x = 0 point."
  - type: "cites"
    target: "GRV-072741"
    note: "Prior null result: the public-key loader rejects an all-zero 132-byte key object."
follow_ups:
  - title: "Does any test pass an all-zero public key object to the public key compare call and check the callback and the ordering?"
    question: "secp521r1_ec_pubkey_cmp (p521/src/p521_impl.h L329-350) serializes both keys and, if a serialization fails, zeroes that 66-byte buffer (L338-341) so the order stays a strict weak order even when the illegal-argument callback returns. test_verify.c L753-767 passes an all-zero secp521r1_pubkey only to serialize, and fuzz case 0 (fuzz_p521.c L71-92) compares only keys that parsed. Does any pinned test call the compare function with an all-zero key on one or both sides and check that the callback fires once per bad key and that the result is consistent (zero for two bad keys, and the same sign as for a valid key whose packed encoding is all zero)?"
    why: "The zeroing branch exists only for a caller whose callback returns, and it decides how invalid keys sort against valid ones, including the valid x = 0 key whose packed form is all zero bytes. Without a test, a change to that branch would go unnoticed."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Can the fuzz harness's silent-payments scan case ever find an output, or does it only check that at most one is found?"
    question: "fuzz_p521.c L238-256 builds a prevouts summary from 203 fuzz bytes, sets the scan key to 1 and the only transaction output to the recipient's own spend key, then calls secp521r1_silentpayments_recipient_scan_outputs and checks only nf <= 1 (L254). For a random summary the derived output will essentially never equal that key. Is there any input for which this case finds an output, and if not, does any other pinned test or fuzz case reach the found-output path of the scan with fuzzed input?"
    why: "A fuzz case that can only reach the not-found path checks parsing and rejection, not the matching and tweak output the scan exists to produce. Knowing which path the fuzzer reaches tells reviewers how much of the scan it covers."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record answers a question about a test that copies a public key into one-element arrays before a silent-payments scan. Its headline answer is "safe; and the cited lines exist in no pinned file". It says it searched the test and module sources and found no such statements.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The statements are in the pinned fuzz harness, p521/fuzz/fuzz_p521.c, at exactly the lines the question gave. The one-element arrays are at lines 241 and 243, the counter is at line 245, and the key copy and array fill are at lines 249-250. The scan call is at line 253. The record searched other files, did not open this one, and analysed two blocks of the constant-time test instead.

## Does it matter

The record's safety conclusion holds for the fuzz harness too: the copy is a flat 132-byte value and the arrays are filled before the call. But its headline tells readers the question pointed at code that does not exist, which is false.

## What would fix it

Name fuzz_p521.c lines 238-256 as the code asked about and apply the record's argument to it.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082477, `title`: "... the task's line numbers (241-250) and its 'tx_out = pk' statement match no pinned file".
`what_was_tried`: "The task's statements (tx_out = pk at L249, tx_outs[0] = &tx_out at L250, tx_outs[1] and fos[1] at
L241 and L243, nf = 0 at L245) occur in no pinned file: I searched tests.c, tests_exhaustive.c, ctime_tests.c and the
silentpayments, extrakeys and ecmult sources". `reusable_parts`: "'tx_out = pk' at L241-250 exists in no pinned
file." Body: "**Answer: safe; and the cited lines exist in no pinned file.**"

### What the source has

`p521/fuzz/fuzz_p521.c` (blob `6c75db8d`; the pin's path list has `"p521/fuzz/fuzz_p521.c": "6c75db8d..."`):

    if (len >= 203) {                                             /* L238 */
        secp521r1_silentpayments_prevouts_summary ps;
        secp521r1_pubkey pk, tx_out;
        const secp521r1_pubkey *tx_outs[1];                       /* L241 */
        secp521r1_silentpayments_found_output fo;
        secp521r1_silentpayments_found_output *fos[1];            /* L243 */
        unsigned char sk[66];
        uint32_t nf = 0;                                          /* L245 */
        int ok;
        memset(sk, 0, 66); sk[65] = 1;
        FUZZ_CHECK(secp521r1_ec_pubkey_create(fuzz_ctx, &pk, sk) == 1);
        tx_out = pk;                                              /* L249 */
        tx_outs[0] = &tx_out;                                     /* L250 */
        fos[0] = &fo;
        memcpy(ps.data, buf, 203);
        ok = secp521r1_silentpayments_recipient_scan_outputs(fuzz_ctx, fos, &nf, tx_outs, 1, sk, &ps, &pk, NULL, NULL);
        FUZZ_CHECK(nf <= 1);                                      /* L254 */
        (void)ok;
    }

Every statement the record calls absent is here, at the cited line.

### The task question

The task asks whether fuzz case 0 (`fuzz_p521.c` L71-92) leaves a gap by never passing an all-zero `secp521r1_pubkey`
to serialize or compare. It does never pass one:

- **Fuzz case 0.** It calls `secp521r1_ec_pubkey_parse` first (L74). Serialize and compare run only inside
  `if (parse succeeded)`, on `pk` and on `pk2` from a successful re-parse. An all-zero key object never reaches them.
- **Serialize is covered elsewhere.** test_verify.c L753-767 memsets a `secp521r1_pubkey` to zero, calls
  `secp521r1_ec_pubkey_serialize(..., SECP521R1_EC_PACKED)`, and checks it returns 0 with one illegal-argument
  callback. The loader rejects it because y is zero (GRV-072741, GRV-073114).
- **Compare is not covered anywhere.** No pinned test or fuzz case passes an all-zero key object to
  `secp521r1_ec_pubkey_cmp` (`git grep` over `p521/src` and `p521/fuzz`). That function's failure branch
  (`p521_impl.h` L338-341) zeroes the failed serialization so the ordering stays consistent if the callback returns.
  That branch is unexercised; the first follow-up asks for it.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the statement while auditing merged
records. I read the fuzz harness, the compare function and the cited tests in the pinned blobs myself. No upstream or
contributor code was compiled or run.
