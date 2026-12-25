---
id: "FND-122923"
type: "finding"
title: "Null-result record counts two masked Silent Payments tweaks; label creation is a third at line 363"
summary: "A merged null-result record says the only bin[0] &= 0x01 sites in the pinned tree are two Silent Payments output tweaks (input_hash and t_k). At 5576d1da secp521r1_silentpayments_recipient_label_create masks label_tweak66 the same way at line 363, then rejects it through set_b66_seckey."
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
task: "TASK-102459"
lease: "LSE-135553"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The library handles all three sites correctly; the record presents an incomplete list as the complete inventory, so a reader relying on it would not check the label path."
finder_confidence: 0.97
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claim: "GRV-081809 states 'The only bin[0] &= 0x01 sites in the pinned tree are two silent-payments output tweaks (input_hash and t_k)' and calls its table a complete inventory. At 5576d1da, p521/src/modules/silentpayments/main_impl.h has three such sites in library code: input_hash[0] &= 0x01 (L61), hash_ser[0] &= 0x01 for t_k (L101), and label_tweak66[0] &= 0x01 (L363) in secp521r1_silentpayments_recipient_label_create, which then passes label_tweak66 to secp521r1_ec_pubkey_create_helper (p521_impl.h L600-609), where p521_scalar_set_b66_seckey (L603) rejects zero and values >= n."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "The count covers library code under p521/src excluding test files; test files contain further [0] &= 0x01 lines that the record does not claim to count."
evidence: "grep of p521/src library files for '[0] &= 0x01' finds exactly silentpayments/main_impl.h (blob 6c109d31) L61, L101 and L363. L359-363 derive label_tweak66 from SHAKE256 over 'sp/label', scan_key66 and m and mask byte 0; L365 calls secp521r1_ec_pubkey_create_helper; L367-368 zero label and label_tweak66 when ret is 0. p521_impl.h (blob 96863a2c) L603 calls p521_scalar_set_b66_seckey, which returns 0 for zero and for values >= n."
prior_art: "Checked git grep over findings and graveyard for the record ID, open and closed PRs, and MCP duplicate_check (no duplicate; nearest are an open lead and a task about the input_hash mask, neither a correction of this record). No finding cites the record. FND-112729 records that label_create hashes an unvalidated scan_key66, a different property of the same function, and FND-107482 concerns the t_k tweak; this finding instead corrects the mask-site count."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "341-377"
    symbol: "secp521r1_silentpayments_recipient_label_create"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L341-L377"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "55-110"
    symbol: "input_hash and t_k mask sites"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L55-L110"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "600-609"
    symbol: "secp521r1_ec_pubkey_create_helper"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L600-L609"
evidence_receipts:
  - claim: "label_create masks label_tweak66[0] &= 0x01 at L363 after the sp/label SHAKE256 output (L359-362) and zeroes label and label_tweak66 on failure (L367-368)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The other two library mask sites are input_hash[0] &= 0x01 (L61) and hash_ser[0] &= 0x01 (L101); no other library file under p521/src contains [0] &= 0x01."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "grep over library files of the pinned tree; test files excluded."
  - claim: "create_helper rejects the masked value through p521_scalar_set_b66_seckey (L603), so a returned label tweak is nonzero and below n."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-081809"
    note: "The record whose two-site count and inventory this finding corrects."
  - type: "cites"
    target: "FND-107482"
    note: "Concerns the Silent Payments t_k tweak (one of the two sites the record lists) and its variable-time use; this finding concerns the third masked site, the label tweak."
  - type: "cites"
    target: "FND-112729"
    note: "Records a different property of label_create (hashing an unvalidated scan_key66)."
follow_ups:
  - title: "Does label_create state the rejection rate and failure contract that silentpayments L63 states for input_hash?"
    question: "p521/src/modules/silentpayments/main_impl.h L63 states that rejecting a masked input_hash (0 or >= n) happens with probability below 2^-260. The label tweak at L363 is masked the same way and rejected through p521_scalar_set_b66_seckey in secp521r1_ec_pubkey_create_helper (p521/src/p521_impl.h L603). Is the same bound stated or implied anywhere for label_create, and does its header document that a rejected label returns 0 with zeroed outputs rather than retrying with another m?"
    why: "A caller creating labels for m = 0, 1, 2, ... needs to know whether label_create can fail for a valid scan key and what to do then; the input_hash path documents its bound but the label path does not."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do the three Silent Payments masked tweaks reject the same set of 521-bit values in the same constant-time way?"
    question: "input_hash (p521/src/modules/silentpayments/main_impl.h L61-65) and t_k (L101-108) are masked to 521 bits and checked with p521_scalar_set_b66 plus explicit zero and overflow tests, while the label tweak (L363-365) is checked by p521_scalar_set_b66_seckey inside secp521r1_ec_pubkey_create_helper. Do all three accept exactly [1, n - 1], and are the three checks free of secret-dependent branches before their results are declassified?"
    why: "The three derivations use two different rejection routines for the same masked format. A difference in what they accept, or in where they branch, would be easy to miss when the sites are reviewed one at a time."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record on how the library turns 66-byte hash outputs into scalars says that the only places in the pinned tree that mask the first byte with 0x01 are two Silent Payments output tweaks, the input hash and the per-output tweak, and calls its table a complete inventory.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. There is a third such place in the same file. Silent Payments label creation derives a label tweak with SHAKE256, masks its first byte with 0x01 at line 363, and then checks it with the secret-key validity check, which rejects zero and values at or above the group order.

## Does it matter

The library is correct: the label tweak is masked and then rejected like the other two, so a returned label tweak is a valid scalar. The record's list is incomplete, so a reader relying on it as the full inventory would skip the label path.

## What would fix it

Add the label tweak at silentpayments/main_impl.h line 363 as a third mask site, checked through the secret-key validity check at p521_impl.h line 603.

## Words I introduce

None.

## Detailed write-up

### The task question

The task asks whether `secp521r1_silentpayments_recipient_label_create` produces a canonical 66-byte `label_tweak` below n.
At 5576d1da (`p521/src/modules/silentpayments/main_impl.h`, blob `6c109d31`, L341-377):

1. L359-362: SHAKE256 with tag "sp/label" over `scan_key66` and the 4-byte `m`, 66 bytes into `label_tweak66`.
2. L363: `label_tweak66[0] &= 0x01`, so the value is below 2^521.
3. L365: `ret &= secp521r1_ec_pubkey_create_helper(..., label_tweak66)`. The helper (`p521/src/p521_impl.h`, blob
   `96863a2c`, L600-609) calls `p521_scalar_set_b66_seckey` (L603), which returns 0 for zero and for values >= n, and
   substitutes one before the generator multiply (L604).
4. L367-368: on `ret == 0`, `label` and `label_tweak66` are zeroed.

So whenever the function returns 1, `label_tweak66` is the canonical big-endian encoding of a scalar in [1, n - 1]. On
failure it is 66 zero bytes. The answer to the task is yes.

### What the record states

GRV-081809, body: "The only `bin[0] &= 0x01` sites in the pinned tree are two silent-payments output tweaks
(`input_hash` and `t_k`)." Its summary repeats "the only bin[0] &= 0x01 sites are silent-payments tweaks", and its
reusable parts describe the table as a complete inventory. A grep of the library files under `p521/src` finds three
sites: L61 (`input_hash`), L101 (`hash_ser`, the t_k tweak) and L363 (`label_tweak66`). The record's conclusion, that
masked values are rejected rather than accepted, also holds for the third site.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) found the missing site while auditing merged
records. I re-ran the grep over library files and re-read L359-368 and the helper myself. No upstream or contributor
code was run.
