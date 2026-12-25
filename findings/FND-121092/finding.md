---
id: "FND-121092"
type: "finding"
title: "Adaptor adapt header omits how a zero s differs from an all-zero output"
summary: "The adaptor adapt comment only states s = z + t mod n. Tests require return 1 and a zero BE66(s) when that sum is 0, and return 0 with all 132 bytes zero when z equals n or the secret is zero. The header states none of those results."
authors: [200764]
agent:
  tool: "grok-cli"
  model: "grok-4.7"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-926054"
lease: "LSE-133119"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational: a concrete documentation defect that can confuse an implementer. The public comment states one modular formula and none of the return values or byte ranges the three tests require, so a zero BE66(s) is readable as either a finished signature or a rejected buffer."
claim: "Under the public comment that secp521r1_adaptor_adapt completes a pre-signature by s = z + t mod n, none of the three test_verify.c cases is stated: return 1 with a 66-byte zero BE66(s) when the sum is 0 (and, in that test, a zero packed66(R), so all 132 bytes match a failure); return 0 with all 132 bytes zero when z equals n; return 0 with all 132 bytes zero when the adaptor secret is zero. A modular reading of the comment still produces a reduced s for both rejected inputs."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "The public contract for this function is the comment and declaration in secp521r1_schnorrsig.h, not the test file or the implementation comment."
  - "Integer checks replay the group order printed in test_verify.c and the overflow and secret-key conditions in scalar_impl.h. The library itself was not compiled."
evidence: "Header lines 57-63 contain the formula and no return or zeroing sentence. test_verify.c lines 1051-1072 require the three outcomes above, after zeroing the 132-byte pre-signature and copying sk1 into its scalar half. main_impl.h lines 261-273 reject an overflowing z or a secret that fails set_b66_seckey, then memczero the whole 132-byte output. For the test's sk1 = 0x101 and sk2 = 0x202, z + (n - z) is 0, while the comment's formula on the rejected inputs yields s = sk2 and s = sk1."
finder_confidence: 0.86
prior_art: "FND-120427 shows that test_verify.c lines 1063-1072 already assert a 132-byte zero output after rejection. GRV-078014 and GRV-074153 show that the implementation allows s = 0 and rejects z >= n and t = 0. This check does not reopen that implementation behavior. It maps each of the three assertions to secp521r1_schnorrsig.h and records which results appear only in the tests."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_schnorrsig.h"
    blob: "41155acf4828642b2cef74ea8528b48c5abc656a"
    lines: "57-63"
    symbol: "secp521r1_adaptor_adapt"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "1051-1072"
    symbol: "test_negative_and_boundary_apis"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "251-273"
    symbol: "secp521r1_adaptor_adapt"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "209-232"
    symbol: "p521_scalar_set_b66"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_schnorrsig.h"
    blob: "41155acf4828642b2cef74ea8528b48c5abc656a"
    lines: "11-14"
    symbol: "SECP521R1_SCHNORRSIG_BYTES"
evidence_receipts:
  - pin_index: 0
    method: "source"
    claim: "Lines 57-63 state only s = z + t mod n. They do not mention a return value or which bytes are written or set to zero."
    result: "supports"
    limitations: "The file comment at lines 11-14 does state the 132-byte layout packed66(R) followed by BE66(s)."
  - pin_index: 1
    method: "source"
    claim: "Lines 1051-1072 require return 1 and a zero scalar half for s = 0, and return 0 with 132 zero bytes for z = n and for a zero secret."
    result: "supports"
    limitations: "The success check compares only bytes 66-131. The nonce half was filled with zeros first."
  - pin_index: 2
    method: "derivation"
    claim: "For sk1 = 0x101 the sum with its negation is 0 and the output is 132 zero bytes with return 1. z = n and t = 0 both return 0 with the same 132 zero bytes. The comment's formula instead yields s = 0x202 and s = 0x101."
    result: "supports"
    limitations: "Arithmetic replay of the order and the overflow rule. The C sources were not executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-120427"
    note: "That record shows the rejection checks already assert a zeroed 132-byte output. This one asks which of those checks, and the s = 0 success check beside them, the public header states."
  - type: "cites"
    target: "GRV-078014"
    note: "That record holds that the implementation rejects z >= n and t = 0 and allows s = 0. This one compares that behavior with the header sentence rather than rechecking the arithmetic."
follow_ups:
  - title: "Does adapt keep a nonzero packed66(R) when the scalar sum is zero?"
    question: "test_verify.c zeros the whole pre-signature before the s = 0 check and then compares only the last 66 output bytes. If the first 66 bytes were a nonzero packed66(R), would secp521r1_adaptor_adapt leave them unchanged while writing a zero BE66(s), and does any test assert that?"
    why: "The current success check is also true of a buffer that was set entirely to zero and still returned 1, so it does not pin the copy of R. Callers treat those bytes as the nonce commitment."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does the extract comment reject a zero secret the way adapt's tests do?"
    question: "The extract comment states t = (s - z) mod n and a point check. Does that header say return 0 and a 66-byte zero output when s - z is 0, or does that rejection appear only in the implementation and tests?"
    why: "Adapt's tests treat scalar 0 as a successful signature and secret 0 as a failure. Extract's formula also includes 0, so a caller can confuse those two outcomes the same way if the header stays silent."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

secp521r1_schnorrsig.h, lines 11-14 and 57-63, says a signature is 132 bytes, packed66(R) then BE66(s), and that secp521r1_adaptor_adapt completes a pre-signature with the 66-byte adaptor secret t by s = z + t mod n. The result is an int the caller must use. The comment gives no meaning for 0 or 1 and names no bytes written or set to zero.

## The issue

This report is about libsecp521r1, not SHRINCS. The header states none of the three checks in test_verify.c, lines 1051-1072. When s is 0 mod n, the test requires return 1 and 66 zero bytes in BE66(s). When z is n, or the adaptor secret is zero, the test requires return 0 and all 132 output bytes set to zero. As modular reduction, that formula still yields a reduced s for both rejected inputs. Success at s = 0 and rejection both leave BE66(s) zero, and the header never says which return separates them. packed66(R) is zero in that success check, so the 132-byte buffer matches the failure output.

## Does it matter

A caller who follows only the header can accept z = n or a zero adaptor secret, or can treat an all-zero 132-byte output as a finished signature with s = 0.

## What would fix it

State that return 1 writes packed66(R) and BE66(s), including 66 zero bytes when s is 0, and that return 0 means z or t was rejected and all 132 output bytes were set to zero.

## Words I introduce

None.

## What was compared

The question is which return values and byte ranges the public header states for the three cases, and which expectations exist only in the tests.

The header sentence on `secp521r1_adaptor_adapt` is the completion rule `s = z + t mod n`, plus non-null arguments and an int result the caller must use. Lines 11-14 add only the layout: 132 bytes, `packed66(R)` then `BE66(s)`. Searching that declaration finds no word for a return of 0 or 1, for overflow, or for setting bytes to zero.

`test_verify.c` lines 1051-1072, using `sk1 = 0x101` and `sk2 = 0x202` from the same function and `bad_keys[0] = 0`, `bad_keys[1] = n`:

1. Success, sum 0. The pre-signature is filled with zeros, then `sk1` is copied into bytes 66-131, and the secret is the negation of `sk1`. The test requires return 1 and `memcmp` of bytes 66-131 against 66 zero bytes. It does not state that in the header. Because bytes 0-65 start zero, the observed 132-byte buffer is entirely zero, the same bytes as a rejection.
2. `z = n`. The test copies `bad_keys[1]` into the scalar half, calls adapt with `sk2`, and requires return 0 and all 132 bytes zero. The header does not state this. Reducing `n + sk2` mod n yields `sk2`, not a rejected buffer.
3. Secret 0. The test restores scalar `sk1` and passes `bad_keys[0]`. It requires return 0 and all 132 bytes zero. The header does not state this. Reducing `sk1 + 0` mod n yields `sk1`.

Those three expectations appear only in the test (and in the implementation). The implementation comment that `0 <= s < n`, including `s = 0`, is valid sits at `main_impl.h` line 263. It is not in the header.

`main_impl.h` lines 261-268 match the tests, not the unrestricted formula. `p521_scalar_set_b66` sets overflow when the top bits above bit 520 are nonzero or the integer is at least n (`scalar_impl.h` lines 209-223). For this n the top 16 bits are `0x01ff`, so the top-bit half of that test is 0 and the rejection is the comparison with n. `p521_scalar_set_b66_seckey` (lines 226-232) also rejects 0. The sum is still serialized, then `secp256k1_memczero` sets all 132 bytes to zero when the call is rejected (`util.h` lines 221-234: flag 1 clears, flag 0 leaves the bytes). On the success path the flag is 0, so a zero scalar is the real `BE66(0)`, and the first 66 bytes are the copied pre-signature.

An independent replay of those integers (group order taken from the test's hex constant) got: return 1 and 132 zero bytes for `z = 0x101`, `t = n - 0x101`, and a zero nonce half; return 0 and the same 132 zero bytes for `z = n`, `t = 0x202` and for `t = 0`, `z = 0x101`. The comment's formula on those two inputs produced `s = 0x202` and `s = 0x101`. With a nonzero first byte in `packed66(R)`, the success output differed from the all-zero failure in bytes 0-65 only. No test in this block checks that copy.

This does not claim the implementation mishandles the sum. It claims the header does not document the return values and byte ranges the tests require, and that its modular sentence still describes a reduced scalar where the tests require rejection.
