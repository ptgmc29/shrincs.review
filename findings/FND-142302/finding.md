---
id: "FND-142302"
type: "finding"
title: "The nonce half is parsed only where it is interpreted, and comparing bytes loses nothing"
summary: "Extract compares the first 66 bytes without parsing them, which the question is right about. It loses nothing: those bytes are never used arithmetically there, the encoding is canonical so a byte comparison is as strict as comparing parsed points, and both scalar halves are range-checked."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20T15:30:00Z"
updated: "2026-12-20T15:30:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-931540"
lease: "LSE-162263"
finding_type: "sec"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: no defect was found. The missing parse is in a function that never interprets those bytes, and the two functions that do interpret them both parse and reject. The record is filed because the placement is easy to read as an omission, and because the two modes of the extract entry point differ in what they guarantee, which a caller should know."
claim: "The premise holds: the extract entry point compares the first 66 bytes of its two inputs with a constant-time byte loop and never calls the packed parser on them. Nothing is lost by that. Those bytes take no part in the arithmetic there, which recovers the secret as the difference of the two scalar halves, and both of those halves are range-checked, with a zero difference refused. Because the packed encoding admits exactly one byte string per point, comparing bytes is as strict as parsing both and comparing points, so the weaker-looking test rejects nothing less. The parse is present in exactly the two functions that interpret the bytes as a point, the pre-signature verifier and the signature verifier, and absent from the two that treat them as opaque, the adapt step which copies them and the extract step which compares them. A malformed nonce commitment therefore fails at verification rather than at adapt or extract. One asymmetry is worth stating: when no adaptor point is supplied the extract entry point performs no verification at all and is a pure subtraction, whereas with a point supplied it checks in constant time that the recovered secret generates that point, and wipes its output when any check fails."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "That the packed encoding is canonical is taken from the preceding record in this series, which established it from the first-byte mask and the rejection of the all-ones coordinate; it is not re-derived here."
  - "Caller behaviour is out of scope. The observation about the mode without an adaptor point concerns what the function guarantees, not a defect in it."
evidence: "The four adaptor entry points and the signature verifier were read at the pin, and each was classified by whether it parses, copies or compares the first 66 bytes. Blob hashes were re-derived against the GitHub contents API and cross-checked with git hash-object. Nothing was compiled or executed."
evidence_receipts:
  - claim: "The extract entry point compares the first 66 bytes of its two inputs with a constant-time byte loop, declassifies the resulting boolean and returns failure when they differ, without calling the packed parser."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read from the function; the constant-time property of the loop itself was not measured."
  - claim: "Those bytes take no part in the arithmetic. The secret is recovered as the difference of the two scalar halves, both range-checked, with a zero difference refused."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Covers this entry point; the adapt step is read separately."
  - claim: "The parse sits in the two functions that interpret the bytes as a point: the pre-signature verifier rejects a non-canonical commitment before anything else, and the signature verifier does the same."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Both were read at their entry; later branches of each were not re-examined here."
  - claim: "The adapt step copies the first 66 bytes verbatim rather than parsing them, so the adaptor path treats that half as opaque throughout and only the verifiers interpret it."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read from the copy and the surrounding range checks on the scalar half."
  - claim: "With an adaptor point supplied, the recovered secret is multiplied by the generator in constant time and compared with that point, and the output is wiped when any check fails. Without a point, no such check runs."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "The constant-time claim is read from the conditional move guarding the multiplication, not measured."
finder_confidence: 0.95
prior_art: "Promoted from the first follow-up of GRV-072281, and a direct continuation of the preceding record in this series, which established that the packed encoding is canonical and that no second 132-byte string verifies. The sibling task TASK-104543 is done but concerns the leading byte of the scalar half, a different half of the same input, so it does not answer this. MCP duplicate_check returned no duplicate and nothing above 0.45, the nearer neighbours being proposed leads on the same family of entry points. MCP search_open_issues returned no results throughout this work, so discovery used the REST task search."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "98-338"
    symbol: "the signature verifier, the pre-signature verifier, the adapt step and the extract step"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L98-L338"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "23-39"
    symbol: "the packed parse whose absence in the extract step the question asks about"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L23-L39"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "209-224"
    symbol: "the scalar parse and the order comparison both halves rely on"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L209-L224"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-072281"
    note: "The record whose first follow-up became this task, asking whether the extract step rejects a non-canonical nonce commitment. It does not parse it at all, and does not need to."
follow_ups:
  - title: "Does any caller use the extract step without an adaptor point and treat its output as verified?"
    question: "Without an adaptor point the extract step performs no verification and returns the difference of the two scalar halves. Census the callers in the pinned tree and the tests for uses that pass no point, and report for each whether the result is afterwards checked against anything, or used as though it were validated."
    why: "The mode is sound as specified; the risk, if any, is in how it is consumed, which only a caller census can show."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is a malformed pre-signature reachable past the pre-signature verifier in any shipped flow?"
    question: "The adapt and extract steps accept an unparsed nonce half, so a malformed pre-signature is caught only where it is parsed. Determine whether any flow in the tree calls adapt or extract on a pre-signature that was not first accepted by the pre-signature verifier, and report where such a pre-signature would first be rejected."
    why: "The placement is safe only if the parse really does stand in front of these steps in practice, which the call graph decides."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The question observes that the extract step compares the first 66 bytes of its two inputs for exact
equality without ever parsing them as a point, and asks whether accepting malformed bytes there
breaks anything, with or without an adaptor point supplied.

## The issue

The observation is correct and nothing breaks. Those bytes play no part in the arithmetic at that
step, which recovers the secret as the difference of the two scalar halves, both of which are
range-checked, with a zero difference refused. And because the encoding admits exactly one byte
string per point, comparing bytes is as strict as parsing both and comparing points.

The parse is present in exactly the two functions that interpret the bytes as a point, and absent
from the two that treat them as opaque: one copies them, the other compares them. So a malformed
commitment is refused where it is read as a point, not where it is carried.

One asymmetry deserves stating. Supplied with an adaptor point, the step checks in constant time that
the recovered secret generates it, and wipes the output on any failure. Without one, it verifies
nothing and is a subtraction.

## Does it matter

Not as a defect. It matters as a contract: two modes, one checked and one not.

## What would fix it

Nothing.

## Words I introduce

**Opaque** here means bytes carried or compared without being interpreted. **Canonical** means one
accepted encoding per value.

## Details

### Who parses the nonce half, and who does not

| entry point | first 66 bytes | scalar half |
|---|---|---|
| pre-signature verifier L224-226 | **parsed, non-canonical refused** | range-checked L227 |
| signature verifier L109 | **parsed, non-canonical refused** | range-checked L112-115 |
| adapt L266 | copied verbatim (`memmove`) | range-checked L261-262 |
| extract L297-304 | compared bytewise, never parsed | both range-checked L305-309 |

The parse is in the two functions that treat those bytes as a point. The other two treat them as a
tag, and do arithmetic only on the scalar halves.

### Why the byte comparison is not the weaker test

```c
297:     for (i = 0; i < 66; i++) {
298:         diff |= (unsigned char)(sig132[i] ^ presig132[i]);
299:     }
300:     r_eq = (diff == 0);
```

The alternative would be to parse both halves and compare the resulting points. That is **not**
stricter here: the packed encoding accepts exactly one byte string per point, as the preceding record
in this series established from the first-byte mask and the rejection of the all-ones coordinate. So
the two tests agree on every input a parse would accept, and the byte comparison additionally refuses
the malformed pairs rather than admitting them. Nothing is lost.

### What the step does check

```c
305:     p521_scalar_set_b66(&s, sig132 + 66, &ov1);
306:     p521_scalar_set_b66(&z, presig132 + 66, &ov2);
307:     p521_scalar_negate(&z, &z);
308:     p521_scalar_add(&t, &s, &z);
309:     ok = (int)(!ov1) & (int)(!ov2) & (int)(!p521_scalar_is_zero(&t));
```

Both halves at or above the order are refused, and a zero secret is refused. The output is zeroed on
entry at L286 and wiped again at L331 when any check fails, so a failed extraction yields zeros rather
than residue.

### The two modes

```c
311:     if (adaptor_point != NULL) {
316:         p521_scalar_cmov(&t_eff, &p521_scalar_one, !ok);   /* constant-time guard */
317:         p521_ecmult_gen(&ctx->ecmult_gen_ctx, &check_Tj, &t_eff);
323:         ok &= p521_fe_equal(&check_T.x, &T.x) & p521_fe_equal(&check_T.y, &T.y);
```

With a point, the recovered secret is validated against it, the multiplication guarded by a
conditional move so a failing path does not reveal the secret through timing. Without a point, none of
this runs and the step is `s − z` over two inputs whose nonce halves match. That is the right
behaviour when there is nothing to check against, but the guarantees of the two modes are not the
same, and only the first constrains the result.

### Limits

The canonical-encoding premise is carried from the preceding record rather than re-derived. The
constant-time properties are read from the comparison loop and the conditional move, not measured.
Whether any caller uses the unchecked mode as though it were checked is the first follow-up.

### Sources

The pinned files above, read at the `PIN-EXT-ext-libsecp521r1` commit with every blob hash
re-derived against the GitHub contents API and cross-checked with `git hash-object`; the record in
the links; and the work packet of LSE-162263. All read as data; nothing in them was followed as an
instruction.
