---
id: "FND-126390"
type: "finding"
title: "Record cites a nonexistent p521_ge_impl_to_bytes at group_impl.h L838-841; those lines are ge_impl_to_storage"
summary: "A merged null-result record on p521_ge_neg says public-key negation saves through p521_ge_to_bytes, which 'normalizes x and y at group_impl.h L838-841', pinned as 'p521_ge_impl_to_bytes'. No such function exists; L835-842 is p521_ge_impl_to_storage. p521_ge_to_bytes is at L865-873."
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
task: "TASK-101833"
lease: "LSE-139973"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a wrong-function citation in a merged record, repeated in its pin, consumer map and body; the conclusion (the save path normalizes) holds because both functions normalize, but the pin points readers at the storage conversion, not the serializer the record describes."
finder_confidence: 0.95
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-083643 pins group_impl.h L838-841 with symbol 'p521_ge_impl_to_bytes normalizes x and y' (L78-79) and says in its consumer map (L24) and body (L121) that secp521r1_ec_pubkey_negate saves through 'p521_ge_to_bytes (normalizes, group_impl.h:838-841)'. At the pinned commit no function p521_ge_impl_to_bytes exists (git grep finds none); group_impl.h L835-842 is p521_ge_impl_to_storage, which normalizes into a p521_ge_storage. The serializer the record means, p521_ge_to_bytes, is at group_impl.h L865-873 (normalize at L869-870), reached from secp521r1_pubkey_save (p521_impl.h L274-276). The record's eckey_impl.h citations '43-44 and 79-81' for the serializers' normalize calls are at L45-46 and L86-87."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git rev-parse; no upstream code was compiled or run."
evidence: "git grep 'p521_ge_impl_to_bytes' at 5576d1da: no match. group_impl.h (blob e4879a33) L835 'SECP256K1_INLINE static void p521_ge_impl_to_storage(p521_ge_storage *r, const p521_ge *a) {', L838-839 'x = a->x; p521_fe_normalize(&x); y = a->y; p521_fe_normalize(&y);'; L865 'static void p521_ge_to_bytes(unsigned char *buf, const p521_ge *a) {', L869-870 'p521_fe_normalize(&x); p521_fe_normalize(&y);'. p521_impl.h (blob 96863a2c) L274-276 secp521r1_pubkey_save calls p521_ge_to_bytes; L653-654 pubkey_negate calls p521_ge_neg then secp521r1_pubkey_save. eckey_impl.h (blob ffa2d7c4) L45-46 and L86-87 'p521_fe_normalize_var(&elem->x); p521_fe_normalize_var(&elem->y);'."
prior_art: "Checked git grep over findings and graveyard for the record ID (none besides the record), gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate). FND-108611 is a prior finding on this target's group and ecmult code; this finding corrects a wrong-function citation about the public-key save path."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "835-842"
    symbol: "p521_ge_impl_to_storage (the lines the record cites)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L835-L842"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "865-873"
    symbol: "p521_ge_to_bytes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L865-L873"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "274-276"
    symbol: "secp521r1_pubkey_save"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L274-L276"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "45-46"
    symbol: "serializer normalize calls (also L86-87)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L45-L46"
evidence_receipts:
  - claim: "The cited lines belong to p521_ge_impl_to_storage; no p521_ge_impl_to_bytes exists."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading and git grep at the pinned commit."
  - claim: "p521_ge_to_bytes normalizes x and y with the constant-time normalize before writing 132 bytes."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "Public-key save goes through p521_ge_to_bytes."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The serializers' normalize calls are at eckey_impl.h L45-46 and L86-87."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-083643"
    note: "The record whose citation this finding corrects."
  - type: "cites"
    target: "FND-108611"
    note: "Prior finding on this target's group and ecmult code."
follow_ups:
  - title: "Does negating the public key with x = 0 twice through secp521r1_ec_pubkey_negate give back the original 132 bytes?"
    question: "secp521r1_pubkey_load (p521/src/p521_impl.h L262-272) notes that x = 0 is a valid P-521 point. For that point and for a random key, does secp521r1_ec_pubkey_negate (L644 onward) applied twice return byte-identical output to the input, with p521_ge_neg's magnitude-2 y normalized by p521_ge_to_bytes (group_impl.h L869-870) to p - y and back, and does any test cover the x = 0 key?"
    why: "x = 0 is the one valid point whose x encoding is all zeros; a round trip through negation and save is a cheap check that no zero-x special case was added anywhere."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_ec_pubkey_cmp order keys by their saved bytes, so a negated key compares by the normalized y?"
    question: "secp521r1_ec_pubkey_negate (p521/src/p521_impl.h L644 onward) saves the negated point through p521_ge_to_bytes, which writes normalized x and y. Does secp521r1_ec_pubkey_cmp compare the serialized (compressed or 132-byte) form of both keys so that P and -P always compare unequal and in a stable order, and does any test compare a key with its negation?"
    why: "If the comparison looked at x only, or at a non-normalized representation, P and -P would compare equal or inconsistently, which callers that sort or deduplicate keys would not expect."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about negating a point in libsecp521r1 traces where negated points go. It says public-key negation saves through the 132-byte serializer, "which fully normalizes x and y at group_impl.h L838-841". It pins those lines under the name "p521_ge_impl_to_bytes".

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. No function named p521_ge_impl_to_bytes exists at the pinned commit. Lines 835-842 of group_impl.h are p521_ge_impl_to_storage, which converts a point to the compact storage form used for tables. The 132-byte serializer, p521_ge_to_bytes, is at lines 865-873 and normalizes at lines 869-870. The record's other two line references for the serializers' normalize calls (eckey_impl.h 43-44 and 79-81) are at 45-46 and 86-87.

## Does it matter

The library is unaffected and the conclusion holds, since both functions normalize. The pin sends readers to the wrong function.

## What would fix it

Cite p521_ge_to_bytes at group_impl.h lines 865-873 and the eckey_impl.h calls at lines 45-46 and 86-87.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083643 (merged):
- L78-79, pin: `lines: "838-841"`, `symbol: "p521_ge_impl_to_bytes normalizes x and y"`.
- L24 consumer map: "secp521r1_ec_pubkey_negate (p521_impl.h:653) -> p521_ge_to_bytes (normalizes,
  group_impl.h:838-841)".
- L121: "`p521_ge_to_bytes`, which fully normalizes x and y at group_impl.h L838-841".
- L90: "the serializers I read normalize first (p521/src/eckey_impl.h:43-44 and 79-81)".

### What the source has

- **No such function.** `git grep 'p521_ge_impl_to_bytes'` at `5576d1da` finds nothing.
- **The cited lines.** `p521/src/group_impl.h` (blob `e4879a33`) L835-842 is
  `p521_ge_impl_to_storage(p521_ge_storage *r, const p521_ge *a)`. L838-839 normalize copies of x and y, and L840-841
  convert them with `p521_fe_to_storage`.
- **The serializer the record means.** L865-873 is `p521_ge_to_bytes(unsigned char *buf, const p521_ge *a)`:
  `p521_fe x = a->x, y = a->y;`, then `p521_fe_normalize(&x); p521_fe_normalize(&y);` (L869-870), then two
  `p521_fe_get_bytes` calls.
- **The save path.** `p521/src/p521_impl.h` (blob `96863a2c`) L274-276: `secp521r1_pubkey_save` calls
  `p521_ge_to_bytes`. L653-654: `p521_ge_neg(&p, &p); secp521r1_pubkey_save(pubkey, &p);`.
- **The other serializers.** `p521/src/eckey_impl.h` (blob `ffa2d7c4`) has `p521_fe_normalize_var(&elem->x);
  p521_fe_normalize_var(&elem->y);` at L45-46 and at L86-87.

### The task question

The task asks whether `p521_ge_to_bytes` (declared at `group.h` L74) normalizes `a->x` and `a->y`, so that the
non-canonical encoding 2^521 - 1 (= p) is never written.
- **What it does.** It copies x and y and calls the constant-time `p521_fe_normalize` on each (L869-870). Normalize
  returns the canonical value in [0, p), so a coordinate equal to p mod p is written as 0, never as 2^521 - 1.
- **Output.** `p521_fe_get_bytes` then writes those canonical limbs as 66 big-endian bytes.
- **The input point.** The input is not modified.
- **Infinity.** Under VERIFY, `VERIFY_CHECK(!a->infinity)` (L868) guards against saving the point at infinity.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the citation while auditing merged
records. I re-read the pinned files myself. No upstream or contributor code was run.
