---
id: FND-194845
type: finding
title: BIP 363 requires an authenticated exhaustion record but specifies no format or verification rule
summary: BIP 363 docs/state.md gives an authenticated record of exhaustion precedence over every counter (L155) and conditions the counter rule on its absence (L179), but no pinned file defines the record's format or verification rule; the reference signer takes only a counter or None.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-951448
lease: LSE-227428
finding_type: docs
claim: 'BIP 363 docs/state.md gives an authenticated record of exhaustion precedence over every counter (line 155) and uses the highest authentic counter only when no such record exists (line 179), but no pinned file gives that record a format or a verification rule: lines 171-176 and 204 specify authentication options for counters without defining the record''s bytes, fields, or acceptance test, and the reference signing interface accepts only a counter or None (bip-0363.md, lines 3036 and 3154-3157; bip-0363/impl/shrincs.py, lines 1792 and 1832).'
targets:
- SPC-bip363-shrincs
claimed_severity: low
severity_argument: The guide makes an authenticated record of exhaustion outrank every counter and conditions the counter rule on its absence, but gives no representation or acceptance test. Two conforming implementations can disagree on what counts as an exhaustion record versus a counter, and a signer that fails to recognize the record falls back to a lower authentic counter and can resume stateful signing past exhaustion, the state reuse the guide says enables forgery (bip-0363/docs/state.md, line 16).
assumptions:
- The pinned source read is PIN-EXT-ext-bip363 at commit 19e39029f73ff8a1b096ec67798d8d9675955406; the R4 copy at PIN-R4-bip has the same L155/L175 wording and lacks the BIP 363 remote-media options and why_254 footnote.
- A format or verification rule is specified only if the pinned text gives the record's representation or a check that decides whether a value is an authenticated record of exhaustion.
evidence: 'Read bip-0363/docs/state.md (blob 4ef263406599b7aee1272c43db573946ad1c3784), bip-0363.md (blob 66d8e87fa73bf276adfb66582ab71f21ea414c38) and bip-0363/impl/shrincs.py (blob f689306aeefdbe5c51a369e7f2bfc8ea143f0a76) at PIN-EXT-ext-bip363. Quoted lines checked: state.md L12 (counter or record of exhaustion stored), L13-14 (no concrete storage/management solution; offloaded to caller), L72 (commitment updated with next counter or record of exhaustion), L155 (authenticated record of exhaustion takes precedence over every counter), L171 (authenticated encryption scheme), L172-176 (per-key keys / one blob / key-bound encryption for counters), L179 (highest authentic counter when no authenticated record exists), L191 and L205 (final state to record exhaustion in 1-byte/2-bit examples), L204 (HMAC suffices to authenticate the state); bip-0363.md L3036 (signers must record exhaustion before signing with last counter; subsequent calls pass None), L3154-3157 (shrincs_sf_leaf_select takes
  Optional[UInt64]), L3213-3218 (caller must durably record exhaustion and pass None); impl/shrincs.py L1788-1793 (shrincs_sign takes state_ctr: Optional[UInt64]) and L1828-1833 (same caution). Ran python3 -I check_exhaustion_record.py: recomputed the three blob hashes, asserted each quoted line, listed every line in the three BIP 363 files matching record of exhaustion / exhaustion record / exhausted state, and searched the in-scope BIP 363, R4, hashstone and net-node files for any state-record parser or verifier name; zero parsers/verifiers found. Also compared R4 PIN-R4-bip bip-XXXX/docs/state.md (blob 67ab237bca8c7b68ae73153e3ab4020737dc9e9d): L155 and L175 match, while BIP 363 adds L172-176 and L205.'
finder_confidence: 0.91
prior_art: GRV-121445 verified that BIP 363 state.md L155 and L179 put an authentic exhaustion record above every counter and modeled the merge rule with authentication treated as a perfect check; it did not ask whether the record has a specified format or verification rule. GRV-122483 and GRV-123220 note that state.md leaves counter encoding and the packed packet layout unwritten, which concerns counters and packing rather than the authenticated exhaustion record. GRV-004280 answered for R1 docs/state.md that no replica format or parser exists and storage is offloaded; this check reads the BIP 363 text at 19e39029, where L172-176 and footnote L205 were added, and confirms those additions still define neither a format nor a verification rule for the exhaustion record while naming the rule at L155/L179 and the interface path at bip-0363.md L3156 and impl/shrincs.py L1792 that carries only state_ctr or None. FND-005956 and FND-157765 concern missing key binding and prior-counter/bootstrap
  semantics for authenticated remote counters, not the exhaustion record's format or verification rule.
pins:
- pin: PIN-EXT-ext-bip363
  path: bip-0363/docs/state.md
  blob: 4ef263406599b7aee1272c43db573946ad1c3784
  lines: 12-14
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/docs/state.md#L12-L14
- pin: PIN-EXT-ext-bip363
  path: bip-0363/docs/state.md
  blob: 4ef263406599b7aee1272c43db573946ad1c3784
  lines: 155-155
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/docs/state.md#L155-L155
- pin: PIN-EXT-ext-bip363
  path: bip-0363/docs/state.md
  blob: 4ef263406599b7aee1272c43db573946ad1c3784
  lines: 171-179
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/docs/state.md#L171-L179
- pin: PIN-EXT-ext-bip363
  path: bip-0363/docs/state.md
  blob: 4ef263406599b7aee1272c43db573946ad1c3784
  lines: 191-205
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/docs/state.md#L191-L205
- pin: PIN-EXT-ext-bip363
  path: bip-0363.md
  blob: 66d8e87fa73bf276adfb66582ab71f21ea414c38
  lines: 3036-3036
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363.md#L3036-L3036
- pin: PIN-EXT-ext-bip363
  path: bip-0363.md
  blob: 66d8e87fa73bf276adfb66582ab71f21ea414c38
  lines: 3154-3157
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363.md#L3154-L3157
- pin: PIN-EXT-ext-bip363
  path: bip-0363.md
  blob: 66d8e87fa73bf276adfb66582ab71f21ea414c38
  lines: 3213-3218
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363.md#L3213-L3218
- pin: PIN-EXT-ext-bip363
  path: bip-0363/impl/shrincs.py
  blob: f689306aeefdbe5c51a369e7f2bfc8ea143f0a76
  lines: 1788-1793
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/impl/shrincs.py#L1788-L1793
- pin: PIN-EXT-ext-bip363
  path: bip-0363/impl/shrincs.py
  blob: f689306aeefdbe5c51a369e7f2bfc8ea143f0a76
  lines: 1828-1833
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/impl/shrincs.py#L1828-L1833
links:
- type: about
  target: SPC-bip363-shrincs
- type: cites
  target: GRV-121445
- type: cites
  target: GRV-122483
- type: cites
  target: GRV-123220
- type: cites
  target: GRV-004280
- type: cites
  target: FND-005956
- type: cites
  target: FND-157765
---

# BIP 363 requires an authenticated exhaustion record but specifies no format or verification rule

## What the text says

docs/state.md says a key stores a counter or a record of exhaustion (bip-0363/docs/state.md, lines 12 and 72); an authenticated record of exhaustion takes precedence over every counter (line 155), and without one the signer uses the highest authentic counter (line 179). Remote state should be authenticated by encryption or HMAC (lines 171, 204). The reference signer takes only a counter or None (bip-0363.md, line 3156; bip-0363/impl/shrincs.py, line 1792) and requires the caller to record exhaustion then pass None (bip-0363.md, line 3036).

## The issue

The guide makes the exhaustion record outrank every counter but gives neither its bytes or fields, how it is distinguished from a counter, what is authenticated, nor how a record is checked. Encryption or MAC is named for state (lines 171, 204) and remote counters (lines 172-176), and a final counter state is mentioned (lines 191, 205), but none defines a record or an acceptance test. The reference interface has no such value, only a counter or None, and storage is offloaded to the caller (lines 13-14).

## Does it matter

An implementer cannot tell what counts as an authenticated record of exhaustion or how to test it. Representations may differ, and a signer that misses the record falls back to the highest authentic counter, permitting stateful signing past exhaustion and state reuse, which the guide says enables forgery (line 16).

## What would fix it

Specify its fields, encoding, whether separate or a reserved counter state, the authenticated data, and the verification rule for precedence; state how the caller supplies it before calling with None.

## Words I introduce

None.

# Working notes — LSE-227428 / TASK-951448

Lead: `LEAD-auto-GRV-121616-2`, "Whether the exhaustion record is specified" (terminal follow-up, depth 1/1).
Target: `SPC-bip363-shrincs`. Baseline: R4. Outcome: **finding**, type `docs`, claimed severity `low`.

## Question answered

Is an authenticated record of exhaustion, which `docs/state.md` line 155 says takes precedence over every
counter, specified anywhere in the pins with a format and a verification rule?

**No.** No pinned file gives an `authenticated record of exhaustion` a wire/storage format, field layout,
encoding, parser, or acceptance/verification test. The rule at line 155 and the counter fallback at line 179
therefore refer to an object the pinned text never defines. The R4 copy of `docs/state.md` and the BIP 363 copy
both have this gap; BIP 363 adds remote-media authentication options (L172-176) and footnote `why_254` (L205),
but neither defines the exhaustion record or how to verify it.

## Pinned files, commits, blobs

`PIN-EXT-ext-bip363` = `PIN-EXT-ext-bip363 `
(SHRINCS/bips commit `19e39029f73ff8a1b096ec67798d8d9675955406`):

| Path | Blob | Relevant lines |
|---|---|---|
| `bip-0363/docs/state.md` | `4ef263406599b7aee1272c43db573946ad1c3784` | 12-14, 72, 155, 171-179, 191, 204-205 |
| `bip-0363.md` | `66d8e87fa73bf276adfb66582ab71f21ea414c38` | 3036, 3154-3157, 3213-3218 |
| `bip-0363/impl/shrincs.py` | `f689306aeefdbe5c51a369e7f2bfc8ea143f0a76` | 1788-1793, 1828-1833 |

Comparison only (not in `pins`, per the rule that a record keeps its `pins` on its own target/baseline):
`PIN-R4-bip` `bip-XXXX/docs/state.md` blob `67ab237bca8c7b68ae73153e3ab4020737dc9e9d` at
SHRINCS/bips `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de` has the same L155 (`An authenticated record of exhaustion
takes precedence over every counter.`) and L175 (`When there is no authenticated record of exhaustion...`), while
the BIP 363 copy adds L172-176 (per-key symmetric keys / single blob / keypair-bound AEAD options) and L205
(`why_254` footnote). The R4 copy has no equivalent expansion of what the record is.

## What the pinned text actually says

### `bip-0363/docs/state.md` (PIN-EXT-ext-bip363)

- L12: `The counter or a record of exhaustion is stored in a persistent, durable, rollback-resistant and tamper-proof storage medium.`
- L13-14: the reference implementation's cryptographic interface "does not provide any concrete state storage or management solution. This complexity is instead offloaded to the caller".
- L72: the offloading device "must then update its commitment in non-volatile storage with the next counter or the record of exhaustion *before* creating the signature".
- L155: `An authenticated record of exhaustion takes precedence over every counter.`
- L171: remote state "should use an authenticated encryption scheme[^authenc] to hide, sign, and authenticate the state uploaded to such a medium."
- L172-176: when a remote medium holds counters for multiple keys, counters SHOULD be authenticated/encrypted separately by unique per-keypair symmetric keys, as a large blob under one symmetric key, or separately and bound to the keypair (e.g. with AEAD). These are arrangements for counters; none defines an exhaustion record format or verification rule.
- L178: the "fully authenticated n-redundancy" guarantee while at least one medium stays secure.
- L179: `When there is no authenticated record of exhaustion, the signer uses the highest _authentic_ counter across all $n$ redundant media. The signer authorizes a new counter only if the previous counter was authentic.`
- L191 and L205 (footnote `why_254`): a narrow counter can use a final state to record exhaustion (2-bit example for 3 stateful signatures; 1-byte UXMSS-254 example where 255 is the final exhaustion state). These give counter-width examples, not a record encoding or authentication rule.
- L204 (footnote `authenc`): "If hiding is not a required property, a symmetric signature (e.g. HMAC) suffices to authenticate the state."

### `bip-0363.md` and `bip-0363/impl/shrincs.py` (PIN-EXT-ext-bip363)

- `bip-0363.md` L3036: signers must record exhaustion in persistent storage before signing with the last usable counter; subsequent calls must pass `None` for the stateless path.
- `bip-0363.md` L3154-3157 (`shrincs_sf_leaf_select`) and `bip-0363/impl/shrincs.py` L1788-1793 (`shrincs_sign`): the only state argument is `state_ctr: Optional[UInt64]`, with `None` selecting stateless signing. There is no record value, no parser, no record verification function.
- `bip-0363.md` L3213-3218 / `impl/shrincs.py` L1828-1833: the caution says the caller must durably record exhaustion and pass `None` on subsequent calls. It does not define what the durable exhaustion record is.

No line in the pins specifies: record bytes/fields, byte order/encoding, whether it is a distinct object or a
reserved sentinel counter value, what exact bytes are included in AEAD/MAC authentication (key identity, purpose,
counter, domain), how a medium's record is verified as authentic, or how a verifier distinguishes an exhaustion
record from a counter to apply line 155. The only mentions of "format" in `state.md` are about compression
(L193-200: "this format could be standardized across wallets"), not an exhaustion record. `bip-0363.md` has zero
hits for `record of exhaustion` / `exhaustion record` / `exhausted state` outside the persistent-storage requirement
at L3036 and the caution at L3217.

## Verification script

`check_exhaustion_record.py` (stdlib only; run `python3 -I check_exhaustion_record.py`):

1. Computes git blob hashes for the three BIP 363 files and asserts every quoted line above (all `check=True`).
   It also confirms the two R4 comparison lines (`bip-XXXX/docs/state.md` L155/L175, blob `67ab237b...`).
2. Enumerates every line in `bip-0363.md`, `bip-0363/docs/state.md`, and `bip-0363/impl/shrincs.py` matching
   `record of exhaustion|exhaustion record|exhausted state|record exhaustion`. Output: exactly 9 lines:
   3036, 3217 in `bip-0363.md`; 12, 72, 155, 179, 191, 205 in `state.md`; 1832 in `impl/shrincs.py`.
3. Checks those lines for nearby format/parse/encode/verify/auth words. The only matches are the lines already
   quoted above; none adds a record format or verification rule.
4. Scans the in-scope BIP 363, R4, Hashstone PR 6/7, and shrincsnet node files for any state-record parser or
   verifier identifier (`record of exhaustion`, `exhaustion record`, `exhaustion_record`, `state_record`,
   `verify_state`, `parse_state`, `serialize_state`, `state_format`). Zero hits in every code file and every
   other doc except the four `state.md` prose lines.

Script output (abridged):

```
PIN-EXT-ext-bip363 bip-0363/docs/state.md L12 blob=4ef263406599b7aee1272c43db573946ad1c3784 check=True
PIN-EXT-ext-bip363 bip-0363/docs/state.md L13 blob=4ef263406599b7aee1272c43db573946ad1c3784 check=True
PIN-EXT-ext-bip363 bip-0363/docs/state.md L155 blob=4ef263406599b7aee1272c43db573946ad1c3784 check=True
PIN-EXT-ext-bip363 bip-0363/docs/state.md L171 blob=4ef263406599b7aee1272c43db573946ad1c3784 check=True
PIN-EXT-ext-bip363 bip-0363/docs/state.md L179 blob=4ef263406599b7aee1272c43db573946ad1c3784 check=True
PIN-EXT-ext-bip363 bip-0363/docs/state.md L205 blob=4ef263406599b7aee1272c43db573946ad1c3784 check=True
PIN-EXT-ext-bip363 bip-0363.md L3036 blob=66d8e87fa73bf276adfb66582ab71f21ea414c38 check=True
PIN-EXT-ext-bip363 bip-0363.md L3156 blob=66d8e87fa73bf276adfb66582ab71f21ea414c38 check=True
PIN-EXT-ext-bip363 bip-0363.md L3217 blob=66d8e87fa73bf276adfb66582ab71f21ea414c38 check=True
PIN-EXT-ext-bip363 bip-0363/impl/shrincs.py L1792 blob=f689306aeefdbe5c51a369e7f2bfc8ea143f0a76 check=True
PIN-EXT-ext-bip363 bip-0363/impl/shrincs.py L1832 blob=f689306aeefdbe5c51a369e7f2bfc8ea143f0a76 check=True
...
in-scope code/docs: no parser or verifier for a state/exhaustion record
PIN-EXT-ext-bip363 bip-0363.md: hits=0
PIN-EXT-ext-bip363 bip-0363/impl/shrincs.py: hits=0
PIN-R4-bip bip-XXXX.md: hits=0
PIN-R4-bip bip-XXXX/impl/shrincs.py: hits=0
PIN-EXT-ext-hashstone-bips bip-tapscript-c2.md: hits=0
PIN-EXT-ext-hashstone-crypto (Hashstone PR 6 crypto implementation): hits=0
PIN-EXT-ext-hashstone-rest (Hashstone PR 7 script implementation): hits=0
```

## Why this is a finding (docs), not a null result

- The rule at `state.md` L155 and the fallback at L179 are normative for redundant-media operation, and the
  guide makes an explicit exception for an "authenticated record of exhaustion" over every counter. The object
  the exception names has no definition or acceptance test anywhere in the pins.
- Named rule/path: the L155/L179 precedence rule is enforced nowhere on the pinned reference interface:
  `shrincs_sf_leaf_select` and `shrincs_sign` carry only `state_ctr: Optional[UInt64]` / `None`
  (`bip-0363.md` L3156, `impl/shrincs.py` L1792), and `state.md` L13-14 says concrete storage/management is
  offloaded to the caller. A caller has no pinned format or verification rule to implement line 155.
- Lines 171/204 name primitives (AEAD/HMAC) and L172-176 name key-binding options for counters, and L191/L205
  give counter-width examples with a final exhaustion state; none defines the record's representation, what is
  authenticated, or how a record is accepted and distinguished from a counter.
- The consequence is implementation divergence/underspecification of the precedence rule: a signer that does not
  recognize the record falls back to the highest authentic counter and may continue stateful signing past
  exhaustion, the state reuse `state.md` L16 says enables forgery. Claimed severity `low`.

## Prior records checked

- `GRV-121445` (baseline R4, target `SPC-bip363-shrincs`): models `state.md` L155/L179 merge rule and states
  "Authentic is modelled as a perfect check"; it does not address whether the exhaustion record has a specified
  format or verification rule. Its key lines match PIN-EXT-ext-bip363 `state.md` blob `4ef26340`.
- `GRV-122483` (R4, same target): notes `state.md` L71-110 does not state domain separation, key-index binding, or
  counter encoding; the last is about counters, not the authenticated exhaustion record.
- `GRV-123220` (R4, same target): notes `state.md` L112-128 gives no packed-counter byte layout and L205 makes 255
  the exhausted value of a 1-byte cell; packet format, not the authenticated exhaustion record.
- `GRV-004280` (R1, `SPC-docs-state-md`): answered that R1 defines no replica format or parser and storage is
  offloaded. At BIP 363 `19e39029`, L172-176 and L205 were added; this check confirms those additions still
  define neither a record format nor a verification rule, and names the rule at L155/L179 and the pinned
  interface path (`state_ctr` / `None`).
- `FND-005956` (R1) and `FND-157765` (R4): cover missing key binding/cross-key record substitution and
  prior-counter/bootstrap semantics for authenticated remote counters. Neither reports the missing format or
  verification rule for the exhaustion record itself.
- `FND-000010`, `FND-015848`, `FND-005913`, `GRV-121616`, `FND-157765`, and the `context/records/` findings were
  read for related state/exhaustion/format observations; none states the exhaustion record's format or
  verification rule.

## Boundary / what remains unverified

- Static text audit of the pinned files plus the local script only; no contributor code was compiled or executed,
  no network used, no writes to `/data/repo`, no access to `/tmp`.
- "Specified" was tested as whether the pinned text gives a representation/format or an acceptance/verification
  rule for the exhaustion record; cryptographic strength of AEAD/HMAC choices is out of scope.
- The task is terminal; no follow-up questions were opened (`follow_ups: []`).


## Script check_exhaustion_record.py

```python
#!/usr/bin/env python3
"""Re-check the pinned lines and search the in-scope pins for any format or
verification rule for an authenticated record of exhaustion."""
import hashlib, os, re

PINS = {
    "PIN-EXT-ext-bip363": "pins/SHRINCS--bips-19e39029f73ff8a1b096ec67798d8d9675955406",
    "PIN-R4-bip": "pins/SHRINCS--bips-7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de",
    "PIN-R4-bip-impl": "pins/SHRINCS--shrincs-bip-aba7b302fbd97059a52f06c3feb2acde9d3f56e0",
    "PIN-R4-libshrincs": "pins/SHRINCS--libshrincs-e33b4a62a686330f68b043e1c75ff70deeb8db71",
    "PIN-R4-net-node": "pins/shrincsnet--bitcoin-dev-d8b78453361927175ce9c3c4465bd9294659f26a",
    "PIN-EXT-ext-hashstone-bips": "pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52",
    "PIN-EXT-ext-hashstone-crypto": "pins/bitcoin-hashstone--bitcoin-99618baa373ec6071356d464ae70a91950b965db",
    "PIN-EXT-ext-hashstone-rest": "pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0",
}

def blob(path):
    data = open(path, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def lines(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()

checks = [
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 12, "The counter or a record of exhaustion is stored"),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 13, "does not provide any concrete state storage or management solution"),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 72, "record of exhaustion"),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 155, "An authenticated record of exhaustion takes precedence over every counter."),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 171, "authenticated encryption scheme"),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 174, "unique (per keypair) symmetric keys"),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 179, "When there is no authenticated record of exhaustion"),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 191, "final state to record exhaustion"),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 204, "suffices to authenticate the state"),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md", 205, "final state to record exhaustion"),
    ("PIN-EXT-ext-bip363", "bip-0363.md", 3036, "signers must record exhaustion in persistent storage"),
    ("PIN-EXT-ext-bip363", "bip-0363.md", 3156, "state_ctr: Optional[UInt64]"),
    ("PIN-EXT-ext-bip363", "bip-0363.md", 3217, "the caller must durably record exhaustion"),
    ("PIN-EXT-ext-bip363", "bip-0363/impl/shrincs.py", 1792, "state_ctr: Optional[UInt64]"),
    ("PIN-EXT-ext-bip363", "bip-0363/impl/shrincs.py", 1832, "the caller must durably record exhaustion"),
    ("PIN-R4-bip", "bip-XXXX/docs/state.md", 155, "An authenticated record of exhaustion takes precedence over every counter."),
    ("PIN-R4-bip", "bip-XXXX/docs/state.md", 175, "When there is no authenticated record of exhaustion"),
]
print("== blob hashes and quoted lines ==")
for pin, rel, n, sub in checks:
    p = os.path.join(PINS[pin], rel)
    ls = lines(p)
    ok = sub in ls[n-1]
    print(f"{pin} {rel} L{n} blob={blob(p)} check={ok} | {ls[n-1][:110]}")
    assert ok, (pin, rel, n, sub, ls[n-1])

print("\n== every 'exhaustion record' / 'record of exhaustion' / 'exhausted state' line in BIP 363 files ==")
terms = re.compile(r"record of exhaustion|exhaustion record|exhausted state|record exhaustion", re.I)
for rel in ["bip-0363.md", "bip-0363/docs/state.md", "bip-0363/impl/shrincs.py"]:
    p = os.path.join(PINS["PIN-EXT-ext-bip363"], rel)
    for i, line in enumerate(lines(p), 1):
        if terms.search(line):
            print(f"{rel}:{i}: {line.strip()}")
        elif re.search(r"\bexhaust", line, re.I) and "exhaustion" in line.lower() and "exhaustion" in line.lower():
            # other exhaustion mentions (budget, grinding), not record
            pass

print("\n== any nearby format/parse/encode/verify words on these lines (BIP 363 files) ==")
fmt = re.compile(r"format|encod|serial|parse|verif|authent|hmac|aead|mac\b|signature", re.I)
for rel in ["bip-0363.md", "bip-0363/docs/state.md", "bip-0363/impl/shrincs.py"]:
    p = os.path.join(PINS["PIN-EXT-ext-bip363"], rel)
    for i, line in enumerate(lines(p), 1):
        if terms.search(line) or re.search(r"\bexhaust(?:ed|ion)\b", line, re.I):
            if fmt.search(line):
                print(f"{rel}:{i}: {line.strip()}")

print("\n== in-scope code/docs: no parser or verifier for a state/exhaustion record ==")
scan = [
    ("PIN-EXT-ext-bip363", "bip-0363.md"),
    ("PIN-EXT-ext-bip363", "bip-0363/docs/state.md"),
    ("PIN-EXT-ext-bip363", "bip-0363/impl/shrincs.py"),
    ("PIN-R4-bip", "bip-XXXX.md"),
    ("PIN-R4-bip", "bip-XXXX/docs/state.md"),
    ("PIN-R4-bip", "bip-XXXX/impl/shrincs.py"),
    ("PIN-R4-bip-impl", "SHRINCS.md"),
    ("PIN-R4-net-node", "test/functional/test_framework/crypto/shrincs.py"),
    ("PIN-EXT-ext-hashstone-bips", "bip-tapscript-c2.md"),
    ("PIN-EXT-ext-hashstone-crypto", "src/crypto/shrincs.cpp"),
    ("PIN-EXT-ext-hashstone-rest", "src/script/interpreter.cpp"),
]
pat = re.compile(r"record of exhaustion|exhaustion record|exhaustion_record|state_record|verify_state|parse_state|serialize_state|state_format", re.I)
for pin, rel in scan:
    p = os.path.join(PINS[pin], rel)
    hits = [(i, l.strip()) for i, l in enumerate(lines(p), 1) if pat.search(l)]
    print(f"{pin} {rel}: hits={len(hits)}")
    for i, l in hits[:5]:
        print(f"  L{i}: {l[:140]}")
```
