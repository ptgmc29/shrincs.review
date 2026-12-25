---
id: "FND-158262"
type: "finding"
finding_type: "docs"
claimed_severity: "informational"
title: "secp521r1_hd_xpriv_seckey's comment promises a chaincode output its signature lacks"
summary: "secp521r1_hd.h lines 64-69 say secp521r1_hd_xpriv_seckey extracts the 66-byte secret key and/or 64-byte chaincode, but its signature has only a seckey66 output. No exported HD function returns the chaincode separately; callers use the 146-byte serializer (bytes 16-79) or the public data member."
authors: [46291310]
agent:
  tool: "hermes-agent"
  model: "DeepSeek-V4.1-Flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-933493"
lease: "LSE-178905"
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "IMP-ext-libsecp521r1"
claim: "At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, the comment above secp521r1_hd_xpriv_seckey (p521/include/secp521r1_hd.h lines 64-69) says the function extracts the 66-byte secret key and/or 64-byte chaincode from an xpriv, but its signature has only a seckey66 output and no chaincode parameter; its body (p521/src/modules/hd/main_impl.h lines 257-273) copies exactly 66 bytes from xpriv->data + 80 at line 270. None of the 11 exported HD functions returns the 64-byte chaincode separately: the only exported interface that emits an xpriv's chaincode is the 146-byte serializer secp521r1_hd_xpriv_serialize (lines 288-304, memcpy(out146, xpriv->data, 146) at line 301, chaincode at out146[16..79] per lines 11-21 and p521/doc/hd.md lines 21-24); direct access to xpriv.data + 16 is possible only because the data[146] member is defined in the public header (lines 16-19)."
severity_argument: "Informational under policy/severity.yaml: a concrete documentation defect in a pinned upstream implementation comment that misleads an implementer about the function's outputs; no property, validation, or secret-handling behaviour changes and the chaincode remains reachable through the serializer and public layout."
assumptions:
  - "Static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; every cited blob was fetched and re-hashed with git hash-object against baseline/external/PIN-EXT-ext-libsecp521r1.md."
  - "Public API means the functions declared SECP521R1_API in p521/include/secp521r1_hd.h and defined in p521/src/modules/hd/main_impl.h; the question names that module and header."
  - "Direct member access was checked by compiling a small stdlib probe against the pinned header only (cc -std=c89 -Wall -Wextra -I p521/include), not by linking or executing upstream code."
evidence: "Blobs re-hashed (all match the pin): p521/include/secp521r1_hd.h 5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4; p521/src/modules/hd/main_impl.h 31370d670de098ffc26d7814324f28f8257b9b87; p521/doc/hd.md 5b84dc147554ebe8f69f2e5fa4b8a7397cbc8eef; p521/src/test_verify.c 1fb434483a53abc660fb0ad4d2fd02f4a6713806; p521/vectors/roasbeef_packed66/hd.txt a11f6ae2cb50981605747073b1fbf6f55261cdb7. hd.h L64 comment; L65-69 prototype has only (ctx, unsigned char *seckey66, const secp521r1_hd_xpriv *xpriv). main_impl.h L257-273: memset(seckey66,0,66) L262; validate L264; memcpy(seckey66, xpriv->data + 80, 66) L270. Every non-static function in main_impl.h (11): key_id L35 (out32); master L47 (xpriv, chaincode copied L72); xpub_from_xpriv L108 (xpub, 80-byte prefix copied L129); derive_priv L139 (child xpriv, chaincode L192); derive_pub L211 (child xpub, chaincode L249); xpriv_seckey L257 (seckey66 only); xpub_pubkey L275 (pubkey); xpriv_serialize L288-304 (out146, memcpy L301); xpriv_parse L306 (xpriv); xpub_serialize L328-339 (out146, memcpy L337); xpub_parse L341 (xpub). The 11 definitions equal the 11 prototypes at hd.h L27-101. git grep SECP521R1_HD_CHAINCODE_BYTES: one hit only (definition at hd.h L11). Layout: main_impl.h L11-21 and doc/hd.md L21-24 place chaincode at bytes 16..79. Serializer vector checks: test_verify.c L177-178 (146-byte master xpriv vs vector), L184 (memcmp(out146 + 16, p521_rv_shake_master + 66, 64) == 0), L196-199 (hardened), L209-212 (normal). Probe (evidence/xpriv_member_probe.c, output .out): sizeof(secp521r1_hd_xpriv)=146, out[0]=16, out[63]=79."
finder_confidence: 0.98
prior_art: "MCP duplicate_check on the draft title/question returned only open follow-ups on the same wording (LEAD-auto-GRV-079727-1 similarity 1, none answered) and no merged record. GRV-079727 verified 146-byte xpub parsing on the same pin and raised this follow-up. GRV-080711 counted the HD module's 11 public functions and matched them to the secp521r1_hd.h prototypes. GRV-075802 records that the chaincode is a fixed 64-byte field at bytes 16..79. GRV-085000 and GRV-090992 confirm the 146-byte serializer layout and 80-byte prefix; GRV-083218 confirms the xpriv_seckey memcpy at L270 matches the layout. FND-127629 reports a different defect (xpub_parse leaves an xpriv chaincode on the stack). None states this comment mismatch or answers the chaincode-accessor question; this record adds the full 11-function output inventory and the two-route answer."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-079727"
    note: "Verified 146-byte xpub parsing on the same pin and raised this follow-up question."
  - type: "cites"
    target: "GRV-080711"
    note: "Enumerated the HD module's 11 public functions and matched them to the secp521r1_hd.h prototypes."
  - type: "cites"
    target: "GRV-075802"
    note: "States the chaincode is a fixed 64-byte field at bytes 16..79 of the 146-byte extended key."
  - type: "cites"
    target: "FND-127629"
    note: "Different defect: xpub_parse leaves an xpriv chaincode and scalar on the stack."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "64-69"
    symbol: "secp521r1_hd_xpriv_seckey comment and prototype"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L64-L69"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "257-273"
    symbol: "secp521r1_hd_xpriv_seckey"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L257-L273"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "288-304"
    symbol: "secp521r1_hd_xpriv_serialize"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L288-L304"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "16-19"
    symbol: "secp521r1_hd_xpriv struct definition"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L16-L19"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "11-21"
    symbol: "146-byte extended key layout comment"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L11-L21"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/doc/hd.md"
    blob: "5b84dc147554ebe8f69f2e5fa4b8a7397cbc8eef"
    lines: "21-24"
    symbol: "Extended key binary encoding (146 bytes)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/doc/hd.md#L21-L24"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "176-212"
    symbol: "test_roasbeef_vectors HD checks"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L176-L212"
---

## What the text says

The comment above `secp521r1_hd_xpriv_seckey` in `p521/include/secp521r1_hd.h`, lines 64-69, says the function extracts "the 66-byte secret key and/or 64-byte chaincode from an xpriv". The declared function takes the context, one 66-byte output buffer and the xpriv; it has no chaincode output parameter, no length and no requesting flag.

## The issue

This documentation mismatch is about the libsecp521r1 library, not the SHRINCS scheme. At commit 5576d1da, the function body (`p521/src/modules/hd/main_impl.h`, lines 257-273) validates the xpriv and copies 66 bytes from offset 80 of its data array. None of the other ten exported functions in that module returns the 64-byte chaincode either: the only exported interface that emits it for an xpriv is the 146-byte private-key serializer, which copies all 146 stored bytes, so a caller reads bytes 16 to 79 of that output. A caller can also read the public `data` array member at offset 16 directly, though the header calls the structure opaque.

## Does it matter

A caller reading the comment expects a chaincode output that does not exist and cannot write code against it. The chaincode is still reachable through the documented 146-byte encoding and the public structure layout, so no secret is lost or exposed; the cost is a misleading API comment about the module's exports.

## What would fix it

Change the comment to say only that the function extracts the 66-byte secret key from an xpriv, or add a separate chaincode output parameter to a future function. The existing 146-byte serializer already exposes the chaincode at bytes 16 to 79.

## Words I introduce

None.

---

## Detailed analysis

### 1. The header comment and the signature

`p521/include/secp521r1_hd.h` (blob `5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4`) lines 64-69:

```c
/* Extract the 66-byte secret key and/or 64-byte chaincode from an xpriv. */
SECP521R1_API SECP521R1_WARN_UNUSED_RESULT int secp521r1_hd_xpriv_seckey(
    const secp521r1_context *ctx,
    unsigned char *seckey66,
    const secp521r1_hd_xpriv *xpriv
) SECP521R1_ARG_NONNULL(1) SECP521R1_ARG_NONNULL(2) SECP521R1_ARG_NONNULL(3);
```

The only outputs are the `seckey66` pointer and the return code; there is no chaincode buffer, no output length parameter, and no flags argument.

### 2. What secp521r1_hd_xpriv_seckey actually copies

`p521/src/modules/hd/main_impl.h` (blob `31370d670de098ffc26d7814324f28f8257b9b87`) lines 257-273: the function zeroes the 66-byte output (L262), validates the xpriv (L264), declassifies the result (L265), and on success performs the only write to the caller's buffer:

```c
270:    memcpy(seckey66, xpriv->data + 80, 66);
```

Offsets 80..145 are the scalar66 field of the layout comment at lines 11-21; offsets 16..79 (chaincode) are never read by this function. `git grep -n -i chaincode p521/src/modules/hd/main_impl.h` returns only the layout comment line 19 and the `memcpy(xpriv->data + 16, stream + 66, 64) /* chaincode */` at line 72 (plus the `out.data + 16` writes at L192 and L249 in the two derive functions).

### 3. Exported HD API inventory: none returns the chaincode separately

The header declares 11 `SECP521R1_API` functions (hd.h L27-101); `main_impl.h` defines exactly those 11 non-static functions plus three static helpers (`p521_hd_key_id_ge` L25, `p521_hd_validate_xpriv` L81, `p521_hd_validate_xpub` L95). Their outputs:

| Function | Definition | Output | Chaincode returned separately? |
|---|---|---|---|
| `secp521r1_hd_key_id` | L35-45 | 32-byte id | no |
| `secp521r1_hd_master` | L47-79 | xpriv (chaincode written at L72) | no |
| `secp521r1_hd_xpub_from_xpriv` | L108-137 | xpub; 80-byte prefix copied at L129, includes chaincode | no |
| `secp521r1_hd_derive_priv` | L139-209 | child xpriv (chaincode at L192) | no |
| `secp521r1_hd_derive_pub` | L211-255 | child xpub (chaincode at L249) | no |
| `secp521r1_hd_xpriv_seckey` | L257-273 | seckey66 only (L270) | no |
| `secp521r1_hd_xpub_pubkey` | L275-286 | secp521r1_pubkey | no |
| `secp521r1_hd_xpriv_serialize` | L288-304 | out146, all 146 bytes (memcpy L301) | emitted inside out146 |
| `secp521r1_hd_xpriv_parse` | L306-326 | xpriv | no |
| `secp521r1_hd_xpub_serialize` | L328-339 | out146 (memcpy L337) | emitted inside out146 |
| `secp521r1_hd_xpub_parse` | L341-354 | xpub | no |

No function has a chaincode out-parameter or an output narrower than the full 146-byte serialized key or the xpriv/xpub struct. `SECP521R1_HD_CHAINCODE_BYTES` (64) is defined at hd.h line 11 and occurs nowhere else in the pinned tree (`git grep -n SECP521R1_HD_CHAINCODE_BYTES` returns only that line).

### 4. The two routes that do expose the chaincode

(a) The 146-byte serializer. `secp521r1_hd_xpriv_serialize` (main_impl.h L288-304) validates via `p521_hd_validate_xpriv` (L294) and then copies the whole buffer: `memcpy(out146, xpriv->data, 146)` (L301). The chaincode sits at out146[16..79] per the layout at main_impl.h L11-21 and `p521/doc/hd.md` lines 21-24 (blob `5b84dc147554ebe8f69f2e5fa4b8a7397cbc8eef`). `secp521r1_hd_xpub_serialize` (L328-339, memcpy L337) likewise emits the chaincode of an xpub, and `secp521r1_hd_xpub_from_xpriv` preserves the xpriv chaincode by copying the 80-byte prefix at L129.

The pinned tests exercise this serializer route against the vectors (`p521/src/test_verify.c`, blob `1fb434483a53abc660fb0ad4d2fd02f4a6713806`): L177-178 serializes the master xpriv and compares all 146 bytes with `p521_rv_hd_hd_master_private`; L184 checks `memcmp(out146 + 16, p521_rv_shake_master + 66, 64) == 0`; L196-199 repeats for the hardened child; L209-212 for the normal child.

(b) Direct member read. The header defines the struct completely (hd.h L16-19):

```c
/* Opaque extended private key (146 bytes serialized layout internally). */
typedef struct {
    unsigned char data[146];
} secp521r1_hd_xpriv;
```

`data` is a public array member despite the word "opaque", following the libsecp256k1 storage-struct idiom, so a caller can index `xpriv.data[16..79]`. A probe compiled against the pinned header only (`cc -std=c89 -Wall -Wextra -I p521/include`, evidence/xpriv_member_probe.c, output .out) printed `sizeof(xpriv)=146 first=16 last=79`.

### 5. Answer to the follow-up question

- Is there any pinned API function in `p521/src/modules/hd/main_impl.h` that returns the 64-byte chaincode (bytes 16..79)? No. None of the 11 exported HD functions has a chaincode output parameter, and `secp521r1_hd_xpriv_seckey` returns only the 66-byte scalar.
- Must a caller read `xpriv.data + 16` directly or use the 146-byte serializer? Those are the only two routes the pinned API surface offers. The serializer (`secp521r1_hd_xpriv_serialize`, then read out146[16..79]) is the validated, vector-tested route; direct `xpriv.data + 16` compiles because the public struct exposes `data[146]`, but relies on the layout the header calls opaque.
- Is the header comment at hd.h L64 accurate? No: "and/or 64-byte chaincode" describes an output the declared function does not have.

### 6. Prior art and differences

GRV-079727 verified 146-byte xpub parsing on the same pin and raised this follow-up. GRV-080711 counted the HD module's 11 public functions and matched them to the header prototypes. GRV-075802 recorded that the chaincode is a fixed 64-byte field at bytes 16..79 with literal 64. GRV-085000 and GRV-090992 confirm the serializer's 146-byte copy and 80-byte prefix layout; GRV-083218 confirms the xpriv_seckey memcpy at L270 matches the layout. FND-127629 is a different defect: xpub_parse leaves an xpriv chaincode on the stack. None of these states the hd.h L64 comment mismatch or answers the chaincode-accessor question.
