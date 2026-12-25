---
id: "FND-176819"
type: "finding"
finding_type: "discrepancy"
title: "Four Wycheproof ECDH vectors exercise the 133-byte x decode error return before y is initialized"
summary: "Yes. Four invalid Wycheproof ECDH vectors carry 133-byte points whose x bytes equal the curve's field size, so the parser returns at the x decode check while y is never touched. CI runs that suite under VERIFY, Valgrind and MemorySanitizer."
authors: [131710661]
agent:
  tool: "hermes-agent"
  model: "GLM 5.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-939543"
lease: "LSE-203655"
claim: "Yes. At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, four Wycheproof ECDH vectors (upstream tcIds 646 to 649, all invalid) carry 133-byte 0x04-prefixed points whose x coordinate bytes equal the field prime (0x01 followed by sixty-five 0xff bytes), so p521_fe_set_bytes_limit rejects x and p521_eckey_pubkey_parse returns 0 at lines 66-67 with the local y neither written nor read. The harness that feeds them, test_wycheproof_ecdh in p521/src/test_verify.c, parses every vector including invalid ones, and the continuous-integration configuration runs that binary under all three requested instruments: as the -DVERIFY build test_verify_v on plain jobs, under 'valgrind --error-exitcode=42' in the three Valgrind jobs, and compiled with -fsanitize=memory in the MSan job. These four are the only inputs in the checked-in suite that reach that return. Informational exact."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claimed_severity: "informational"
severity_argument: "informational exact as bounded in the claim, no higher severity claimed; the answer documents an existing coverage boundary, not a defect."
assumptions:
  - "Pinned upstream source read as text only; no upstream or contributor code was compiled or executed here."
  - "CI execution is established from the workflow file and scripts at the pinned commit, since local builds are out of scope for this environment; nothing observed suggests CI deviates from its configuration."
evidence: "Static audit plus a byte-level derivation script over the generated Wycheproof headers. Rule read from both field backends (p521/src/field_21x25_impl.h lines 191-197, p521/src/field_9x58_impl.h lines 262-270): a 66-byte coordinate is accepted only when its top 7 bits are zero and the value is not the all-ones field prime. Classified all 662 ECDH vectors: 650 are 133-byte 0x04-prefixed, 632 valid and 18 invalid, and exactly 4 of the invalid ones fail the x acceptance rule (tcIds 646, 647, 648, 649; p521_wp_ecdh_vecs rows at p521/src/testdata/wycheproof_ecdh.h lines 11587-11590, read at the pinned commit), every one with x equal to the field prime and y regions deliberately varied (all zero, small, just below the prime, and all ones). Byte-for-byte cross-checked against p521/vectors/wycheproof/ecdh_secp521r1_test.json via the extraction in p521/tools/gen_wycheproof.py. Enumerated every secp521r1_ec_pubkey_parse call site in the tree: the ECDSA section parses only group keys it requires to succeed, the malformed-encoding block mutates only the prefix byte, the size, or parity of a valid pair, ctime_tests.c never parses, the exhaustive and link tests use 66-byte or valid inputs, and the fuzz harness parses arbitrary lengths but runs under address and undefined behaviour sanitizers only. Execution mapped from p521/ci/ci.sh line 187 (test_verify under the wrapper) and lines 191-215 (-DVERIFY test_verify_v on plain jobs) and .github/workflows/ci.yml lines 583-660 (three Valgrind jobs, wrapper set at lines 600, 623, 646) and 712-758 (MSan job, sanitizer flags at lines 724, 729, 733). Scan receipt: findings/FND-176819/evidence/wycheproof-x-decode-scan.txt."
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "The 133-byte branch of p521_eckey_pubkey_parse returns at lines 66-67 when p521_fe_set_bytes_limit rejects x, before y is written or read."
    result: "supports"
    limitations: "Control-flow and write coverage from the pinned lines; no execution performed here."
  - pin_index: 1
    method: "source"
    claim: "Both field backends accept a 66-byte big-endian coordinate only when the top 7 bits of the first byte are zero and the value is not the all-ones field prime."
    result: "supports"
    limitations: "Rule read from the two backend implementations at the pinned commit (lines 191-197 and 262-270)."
  - pin_index: 3
    method: "derivation"
    claim: "Exactly four suite inputs reach the lines 66-67 return: the ECDH harness vectors with tcIds 646 to 649, 133-byte 0x04-prefixed with x equal to the field prime; no other harness supplies a rejectable 133-byte x."
    result: "supports"
    limitations: "Byte classification of checked-in generated test data plus a call-site census; full scan in the evidence file."
    evidence_path: "findings/FND-176819/evidence/wycheproof-x-decode-scan.txt"
  - pin_index: 3
    method: "source"
    claim: "test_wycheproof_ecdh parses every ECDH vector, invalid ones included, and requires invalid vectors to fail parsing or the shared-secret computation."
    result: "supports"
    limitations: "Harness semantics read from the pinned source; no local run."
  - pin_index: 4
    method: "source"
    claim: "p521/src/ctime_tests.c never calls secp521r1_ec_pubkey_parse; its keys are created by secp521r1_ec_pubkey_create instead, so the -DVALGRIND constant-time fixture adds no parser inputs."
    result: "supports"
    limitations: "Whole-file read at the pinned commit; creation calls at lines 177, 214, 487."
  - pin_index: 7
    method: "source"
    claim: "The fuzz harness parses arbitrary-length inputs, which can reach the return, but its standalone corpus run uses address and undefined behaviour sanitizers that do not track definedness."
    result: "supports"
    limitations: "Harness and check-fuzz target read at the pinned commit; no fuzzing executed here."
finder_confidence: 0.94
prior_art: "Queried context_pack, topic_synthesis and lineage_tree on the targeted code node and ran duplicate_check on this title. An earlier no-defect record on this exact function (cited below) traced all four return sites, showed the x-decode return leaves y indeterminate and unread, recorded static analysis only and explicitly deferred the test-coverage question; this record answers that open follow-up from pinned inputs and CI configuration. An accepted informational record on the same file covers the hybrid-parity normalized-flag boundary and does not touch the 133-byte error paths. A further accepted record covers schnorr adapt vectors in the same harness, not public-key parsing. No prior record was found that maps any parser test input to the 133-byte x-decode return or to the memory-initialization instruments."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-086720"
  - type: "cites"
    target: "FND-176688"
  - type: "cites"
    target: "GRV-083908"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "55-80"
    symbol: "p521_eckey_pubkey_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L55-L80"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "191-197"
    symbol: "p521_fe_impl_set_bytes_limit"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L191-L197"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "262-270"
    symbol: "p521_fe_impl_set_bytes_limit"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L262-L270"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "118-159"
    symbol: "test_wycheproof_ecdh"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L118-L159"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "1-550"
    symbol: "no secp521r1_ec_pubkey_parse call"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive.c"
    blob: "a4103913247912650e4b8c754f15e8a5b29041a9"
    lines: "295-310"
    symbol: "packed66-only pubkey parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive.c#L295-L310"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "1-662"
    symbol: "no secp521r1_ec_pubkey_parse call"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "70-90"
    symbol: "case 0 arbitrary-length pubkey parse fuzzing"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L70-L90"
follow_ups: []
---

## What the text says

p521/src/eckey_impl.h, lines 55-76 hold the public-key parser. The 133-byte branch declares two field-element locals at line 65; when the first 66 coordinate bytes fail the strict decode at lines 66-67 it returns 0 immediately, and only lines 69 and later write or read the second local. The strict decode in both field backends (p521/src/field_21x25_impl.h, lines 191-197) accepts a 66-byte coordinate only when its top seven bits are zero and its value is not the all-ones field prime.

## The issue

This is about libsecp521r1's test suite, not SHRINCS itself. Four Wycheproof ECDH vectors (ecdh_secp521r1_test.json tcIds 646 to 649, rows at p521/src/testdata/wycheproof_ecdh.h, lines 11587-11590) carry 133-byte 04-prefixed points whose first coordinate equals the all-ones field prime, so the parser returns at lines 66-67 with the second local never written or read. The harness (p521/src/test_verify.c, lines 118-159) parses every vector, valid or not, and continuous integration runs this binary three ways: -DVERIFY on plain jobs, memcheck on the three Valgrind jobs, and -fsanitize=memory in the MSan job.

## Does it matter

Memcheck and MemorySanitizer see these exact inputs with definedness tracking live, so a future edit that decided anything from the indeterminate second coordinate during error handling would be reported, not just caught as a wrong return code. The current source reads nothing on that path, matching an earlier no-defect record on this parser.

## What would fix it

Nothing to fix. The four checked-in vectors already run this boundary under all three instruments, so later work need not re-derive it.

## Words I introduce

- "x decode error return": the return taken at p521/src/eckey_impl.h, lines 66-67, when p521_fe_set_bytes_limit rejects the first 66 coordinate bytes of a 133-byte input.
- "field prime": the curve's prime 2^521-1, whose 66-byte encoding is all ones (0x01 followed by sixty-five 0xff bytes is that same value in the strict decoder's terms).
- "memory-initialization instrument": the follow-up question's term for the -DVERIFY build, Valgrind memcheck, and MemorySanitizer.
- "decision-affecting use": a use of a byte that memcheck or MemorySanitizer reports, i.e. a branch condition, memory address, or observable output; distinct from a plain copy, which those tools track without reporting.

## Detailed write-up

### Answer

The follow-up question asked whether tests exercise, under a memory-initialization instrument, the 133-byte input whose x fails the decode check before the local y is initialized, rather than merely checking the return code or output zeroing. The answer is yes, in three layers.

### Inputs that reach the return

A byte-level scan of the generated Wycheproof data (evidence/wycheproof-x-decode-scan.txt inside this record's evidence directory) classifies every public key fed to the parser. Of the 662 ECDH vectors, 650 are 133-byte 04-prefixed points; 632 are valid and 18 invalid. Exactly four of the invalid vectors fail the x acceptance rule, and in each the x bytes are the all-ones field prime encoding:

- tcId 646: y is 66 zero bytes.
- tcId 647: y is a small leading-zero value.
- tcId 648: y is canonical, just below the prime.
- tcId 649: y is also the all-ones encoding (never decoded, because x fails first).

Their second-coordinate regions are deliberately varied, so nothing about these vectors can satisfy a decode implicitly. The rows sit at p521/src/testdata/wycheproof_ecdh.h, lines 11587-11590 (https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/testdata/wycheproof_ecdh.h#L11587-L11590), and match the vendored ecdh_secp521r1_test.json points byte for byte under the extraction in p521/tools/gen_wycheproof.py. Upstream labels them InvalidCurveAttack with comment "point is not on curve"; the rejection reason in this parser is the strict x decode, which fires before any curve-membership consideration.

### Call-site census

Every secp521r1_ec_pubkey_parse call site in the pinned tree was enumerated (details in the evidence file). The ECDSA section (p521/src/test_verify.c, line 82) parses 108 group keys it requires to succeed; 542 vectors share them. The malformed-encoding block (lines 861-875) mutates only the 66-byte encoding, the prefix byte (0x05), the size (65, 68), or the hybrid parity of an already-decodable pair. The exhaustive tests parse 66-byte packed inputs (p521/src/tests_exhaustive.c, line 303), the link test parses valid 66-, 67-, and 133-byte encodings plus 66-byte invalid ones, p521/src/tests.c never parses, and p521/src/ctime_tests.c never parses (its keys are created, lines 177, 214, 487). The fuzz harness (p521/fuzz/fuzz_p521.c, case 0, line 74) does parse arbitrary lengths and can reach the return, but make check-fuzz runs it standalone under address and undefined-behavior sanitizers, which do not track definedness. So within the memory-initialization-relevant suite, the four ECDH vectors are the only inputs that reach the return.

### Execution under each instrument

Read statically from the pinned commit:

- Plain jobs build and run the suite, then p521/ci/ci.sh, lines 191-215, rebuilds it with -DVERIFY (test_verify_v) and runs it again, unless the caller already set -DVERIFY or the wrapper is valgrind or MSan. So the four vectors run with the VERIFY limb and magnitude invariants active. On this failure path x's limbs are written by the strict decode before rejection, but its magnitude and normalized flags are set only on success, so any error-handling code that consumed the rejected x would trip a VERIFY check as well; VERIFY itself does not track the never-written y.
- The three Valgrind jobs (.github/workflows/ci.yml, lines 583-660; wrapper set at lines 600, 623, 646) run the same unmodified test_verify binary under 'valgrind --error-exitcode=42'. The parser executes the return with y's stack slot genuinely undefined; memcheck would report any decision-affecting use of it as "Conditional jump or move depends on uninitialised value" and the job would fail. The -DVALGRIND constant-time fixture (p521/ci/ci.sh, lines 218-239) covers ctime_tests.c only and never parses public keys, so it adds nothing here and nothing is claimed from it.
- The MSan job (.github/workflows/ci.yml, lines 712-758; flags at lines 724, 729, 733) compiles the whole suite with -fsanitize=memory in six configurations. The same four inputs run with shadow tracking; a read of y that influenced a decision would print a use-of-uninitialized-value report. The -fsanitize-recover flag makes such a fault a printed report rather than a crash, so absence of reports in the job log is the observable.

### What this establishes, and the caveats

Taken together: the exact input class from the question (133-byte, x rejected at the decode check, y never initialized) is supplied by four checked-in vectors, and the binary containing them executes under all three requested instruments in continuous integration, on multiple architectures. What is established is bounded by the instruments' semantics: they report decision-affecting uses of indeterminate bytes, so they prove that no such use of y occurs on this path in the current source, and they would catch a future error-handling edit that branches on, addresses with, or outputs y's content in an observable way. A hypothetical edit that only copies y's bytes verbatim to a destination without any intervening branch would not be reported by memcheck or MSan at the copy itself (though any later decision on the copy would be), and VERIFY does not watch y at all. The parent record on this function already showed no such copy exists today. So the answer to the question as phrased, "establish that y is never read", is yes at decision granularity under Valgrind and MSan, with the copy-only caveat recorded here.

### Method and limits

Static audit at the pinned commit; a throwaway script decoded the generated byte arrays and applied the acceptance rule read from both field backends. No upstream or contributor code was compiled or executed here, consistent with the earlier record's method; execution is established from the workflow and script text at the same commit. The scan receipt, including the full classification table and the census, is evidence/wycheproof-x-decode-scan.txt in this record's evidence directory. No further follow-up questions are proposed.
