---
id: FND-191168
type: finding
title: C++ SHRINCS verifier omits BIP 363 keypair and leaf index entry assertions
summary: PR 6 src/crypto/shrincs\.cpp L174-222 omits the keypair_index < 512 assertion that BIP 363's xmss_pubkey_from_sig makes (L2074) and the two index assertions in hypertree_verify (L2188-2189). Current callers mask to 9 bits at L289 and L219, but direct calls can write out-of-range ADRS word1 values.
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
task: TASK-148089
lease: LSE-222575
finding_type: impl-bug
claim: At bitcoin-hashstone/bitcoin PR 6 commit 99618baa373ec6071356d464ae70a91950b965db, src/crypto/shrincs\.cpp's wots_tw_pubkey_from_sig (L174-199) and xmss_pubkey_from_sig (L202-211) omit the keypair_index < 2**SPHX_XMSS_HEIGHT entry assertion that BIP 363's xmss_pubkey_from_sig makes at bip-0363.md L2074 and impl/shrincs.py L1113, and hypertree_verify (L214-222) omits the two index assertions at L2188-2189 and impl L1195-1196. All in-tree callers currently mask the index at L289 and L219, but a direct or future caller passing keypair_index >= 512 writes ADRS word1 values outside the 512-leaf namespace with no check.
targets:
- COD-hashstone-pr6-shrincs-verifier
- SPC-bip363-shrincs
- CON-slh-dsa
claimed_severity: low
severity_argument: 'Low under the interface-precondition rule: all in-tree callers mask leaf_index to nine bits at src/crypto/shrincs.cpp L289 and L219, so the consensus Verify path never passes keypair_index >= 512 and no acceptance, forgery, or consensus divergence follows today. A direct or future caller of the file-local xmss_pubkey_from_sig, wots_tw_pubkey_from_sig, or hypertree_verify helpers can still supply an out-of-range 32-bit index and write values outside the 512-leaf namespace into ADRS word1 and parent fields with no entry assertion, unlike the BIP 363 reference.'
assumptions:
- PR 6 (99618baa373e) and PR 7 (b469e9c94093) carry byte-identical src/crypto/shrincs\.cpp (blob 50daa127ea48a46451a1b8b8c4788e61c855bd1b), so the owning locus for this code is PR 6.
- SPHX_XMSS_HEIGHT is 9 at src/crypto/shrincs\.cpp L29, so the keypair bound is keypair_index < 512.
- BIP 363 L539-545 says entry assertions are normative caller preconditions and an implementation need not check them at run time; this low finding records the missing interface assertion retained by the reference, not a consensus-path acceptance difference.
- The three helpers are in an anonymous namespace at src/crypto/shrincs\.cpp L17; their only in-tree caller chain is slh_dsa_verify L292 -> hypertree_verify L218 -> xmss_pubkey_from_sig L206 -> wots_tw_pubkey_from_sig.
evidence: 'Pins and recomputed blob hashes: PIN-EXT-ext-hashstone-crypto src/crypto/shrincs\.cpp 50daa127ea48a46451a1b8b8c4788e61c855bd1b; PIN-EXT-ext-bip363 bip-0363.md 66d8e87fa73bf276adfb66582ab71f21ea414c38, bip-0363/impl/shrincs.py f689306aeefdbe5c51a369e7f2bfc8ea143f0a76; PIN-R4-net-node src/crypto/shrincs\.cpp 74d6838f409dd5d9856c448f94de7663683cc78b. Static reading: PR 6 wots_tw_pubkey_from_sig L174-199 asserts only signature length at L176 and writes keypair_index into word1 at L195 and L199; xmss_pubkey_from_sig L202-211 asserts only signature length at L204; hypertree_verify L214-222 asserts only signature length at L216. BIP 363 impl/shrincs.py asserts keypair_index < 512 at L1113 (xmss_pubkey_from_sig), and tree_index/leaf_index at L1195-1196 (hypertree_verify); BIP 363 text has the same assertions at L2074 and L2188-2189. Current callers mask: slh_dsa_verify L289 leaf_index mask and hypertree_verify L219 per-layer mask. Ran python3 check_keypair_bound.py (output in report.md):
  call sites are wots L206, xmss L218, hypertree L292; target region L174-222 and L289 is identical between net-node and PR 6; masks yield 0..511, while direct keypair_index=512 packs word1 as 00000200 and shifts parent word3 to 256 at k=0 down to 1 at k=8.'
finder_confidence: 0.84
prior_art: FND-186747 matched all six SL_WOTS_TW_HASH ADRS fields to BIP 363 but did not compare entry assertions or out-of-range keypair_index behavior; GRV-121887 compared FORS ADRS fields and uint32 bounds, not these helper preconditions; GRV-120118 and GRV-120734 matched XMSS/FORS addresses, not index guards. GRV-086822 answered the same question at PIN-R4-net-node by concluding no runtime check is needed because callers mask; this check finds the missing BIP 363 entry assertions at PR 6, whose target lines L174-222 and L289 are identical to net-node, and records the interface-precondition defect at low under current review policy. FND-185972 documents other divergences in PR 6's Python test reference but not the missing stateless entry assertions checked in follow-up 1.
follow_ups:
- title: Do the Python test helpers omit BIP 363 stateless entry assertions?
  question: In bitcoin-hashstone/bitcoin commit 99618baa373e, test/functional/test_framework/crypto/shrincs.py lines 975, 1014, 1051, 1095, and 1128 omit the entry assertions present in BIP 363 bip-0363/impl/shrincs.py lines 1031-1032, 1074, 1113, 1156-1157, and 1195-1196; can direct calls with leaf_index >= 512 or tree_index >= 2**36 make this test reference produce signatures or verification results that the C++ verifier rejects?
  why: This file is the source of shared SHRINCS test vectors and an independent oracle, so an unchecked out-of-range index can either create a test-only acceptance or hide a boundary divergence at the same leaf and tree indices the C++ verifier masks.
  targets:
  - COD-hashstone-pr6-shrincs-verifier
  - SPC-bip363-shrincs
  severity_guess: low
  suggested_kind: lead-research
- title: Does fors_pubkey_from_sig omit a 9-bit keypair_index check its caller makes?
  question: In bitcoin-hashstone/bitcoin commit 99618baa373e, src/crypto/shrincs.cpp lines 225-253 write uint32_t keypair_index into SL_FORS_TREE and SL_FORS_ROOTS hash-address word1 without asserting it is below 512, while BIP 363 asserts leaf_index < 2**SPHX_XMSS_HEIGHT in hypertree_verify at bip-0363.md lines 2188-2189 before calling it; can keypair_index >= 512 in a direct fors_pubkey_from_sig call alias a legitimate FORS keypair or produce a root accepted for another leaf, and should the helper carry the same entry assertion?
  why: The FORS helper has the same caller-supplied 9-bit word1 precondition as the WOTS-TW helper; if out-of-range values can alias another leaf or tree, the assertion must cover FORS, and if not, the missing assertion is interface-only for both paths.
  targets:
  - COD-hashstone-pr6-shrincs-verifier
  - SPC-bip363-shrincs
  severity_guess: low
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/crypto/shrincs.cpp
  blob: 50daa127ea48a46451a1b8b8c4788e61c855bd1b
  lines: 174-211
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/shrincs.cpp#L174-L211
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/crypto/shrincs.cpp
  blob: 50daa127ea48a46451a1b8b8c4788e61c855bd1b
  lines: 214-222
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/shrincs.cpp#L214-L222
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/crypto/shrincs.cpp
  blob: 50daa127ea48a46451a1b8b8c4788e61c855bd1b
  lines: 279-292
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/shrincs.cpp#L279-L292
- pin: PIN-EXT-ext-bip363
  path: bip-0363.md
  blob: 66d8e87fa73bf276adfb66582ab71f21ea414c38
  lines: 539-545
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363.md#L539-L545
- pin: PIN-EXT-ext-bip363
  path: bip-0363.md
  blob: 66d8e87fa73bf276adfb66582ab71f21ea414c38
  lines: 2065-2089
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363.md#L2065-L2089
- pin: PIN-EXT-ext-bip363
  path: bip-0363.md
  blob: 66d8e87fa73bf276adfb66582ab71f21ea414c38
  lines: 2179-2205
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363.md#L2179-L2205
- pin: PIN-EXT-ext-bip363
  path: bip-0363/impl/shrincs.py
  blob: f689306aeefdbe5c51a369e7f2bfc8ea143f0a76
  lines: 1086-1128
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/impl/shrincs.py#L1086-L1128
- pin: PIN-EXT-ext-bip363
  path: bip-0363/impl/shrincs.py
  blob: f689306aeefdbe5c51a369e7f2bfc8ea143f0a76
  lines: 1169-1204
  permalink: https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/impl/shrincs.py#L1169-L1204
links:
- type: about
  target: COD-hashstone-pr6-shrincs-verifier
- type: cites
  target: GRV-086822
- type: cites
  target: FND-186747
- type: cites
  target: GRV-121887
- type: cites
  target: FND-185972
- type: cites
  target: GRV-120118
- type: cites
  target: GRV-120734
---

# C++ SHRINCS verifier omits BIP 363 keypair and leaf index entry assertions

## What the text says

The BIP text, lines 2074 and 2188-2189, requires keypair_index below 2**9 in xmss_pubkey_from_sig and tree_index below 2**36 and leaf_index below 2**9 in hypertree_verify; lines 539-545 call entry assertions normative preconditions. In src/crypto/shrincs\.cpp, lines 174-199 write keypair_index directly into word1 of the hash address, and lines 202-222 walk the XMSS and hypertree paths.

## The issue

This concerns one C++ verifier implementation. The BIP reference asserts the nine-bit keypair bound before WOTS-TW recovery, but the C++ xmss_pubkey_from_sig and wots_tw_pubkey_from_sig omit it, and hypertree_verify lacks the two index assertions. Current callers mask leaf_index to nine bits at lines 289 and 219, so no in-tree caller passes 512 or more; a direct or future caller can write out-of-range values with no check.

## Does it matter

Only a direct call to the file-local helpers, or a future refactor exposing them, is affected; the consensus verifier masks every index today. The missing assertions drop the interface guard the BIP reference keeps.

## What would fix it

Add the BIP entry assertions to xmss_pubkey_from_sig and hypertree_verify, and assert keypair_index below 512 in wots_tw_pubkey_from_sig before writing word1.

## Words I introduce

None.

# Working notes — LSE-222575 / TASK-148089 (baseline R4)

Lead (data): "Does `wots_tw_pubkey_from_sig` depend on callers to keep
`keypair_index < 512` without masking in ADRS word1?"

Scope: bitcoin-hashstone/bips PR 4 (`621d3bb8e3cc`), bitcoin-hashstone/bitcoin
PR 6 (`99618baa373e`), PR 7 (`b469e9c94093`), cross-checked against BIP 363
(`19e39029f73f`), PIN-R4-net-node (`d8b7845336192717`), and
PIN-EXT-ext-libsecp521r1. Primary locus: PR 6 src/crypto/shrincs\.cpp,
target `COD-hashstone-pr6-shrincs-verifier`.

## Direct answer

Yes: `wots_tw_pubkey_from_sig` has no local bound check or mask; in the pinned
C++ verifier it relies entirely on its callers to supply `keypair_index < 512`.
All current in-tree callers do guarantee this by masking:

- `slh_dsa_verify` derives `leaf_index` from `H_msg_sl` and masks it with
  `(1U << SPHX_XMSS_HEIGHT) - 1` at src/crypto/shrincs\.cpp L289 before the
  FORS call (L291) and the `hypertree_verify` call (L292).
- `hypertree_verify` re-masks `leaf_index` from `tree_index` at L219 after each
  layer; the first layer receives the value masked at L289.

Every in-tree call therefore passes 0..511 ("far inside" the 32-bit ADRS word1).
A direct call or future refactor that passes an unmasked 32-bit index would write
a value >= 512 into the 4-byte `word1` field at L195 and L199 and into the
parent `word3` shift at L208 (for 512 the parent index at k=8 is 1). No overflow
of the 32-bit field occurs, but the value is outside the 512-leaf XMSS namespace.

However, under the review's interface-precondition rule, the answer is recorded
as a `low` finding rather than a null result or `already-reported`:

- BIP 363's reference `xmss_pubkey_from_sig` asserts
  `keypair_index < 2**SPHX_XMSS_HEIGHT` at `bip-0363.md` L2074 and
  `bip-0363/impl/shrincs.py` L1113 before calling `wots_tw_pubkey_from_sig`.
- BIP 363's reference `hypertree_verify` asserts
  `tree_index < 2**SPHX_TREE_INDEX_BITS` and
  `leaf_index < 2**SPHX_XMSS_HEIGHT` at `bip-0363.md` L2188-2189 and
  `impl/shrincs.py` L1195-1196.
- The PR 6 C++ `xmss_pubkey_from_sig` (L202-211) and `hypertree_verify`
  (L214-222) assert only signature lengths (L204, L216); neither checks the
  index bounds. The helper `wots_tw_pubkey_from_sig` (L174-199) asserts only
  `signature.size() == WOTS_TW_CHAINS_SIZE` at L176.

BIP 363 L539-545 states that entry assertions are normative input preconditions
and that "An implementation therefore does not need to check them at run time."
That explains why the consensus `Verify` path is not incorrect today. The low
finding is the missing interface assertion that the reference retains: direct or
future calls to the file-local helpers can pass out-of-range indices with no
check, while every in-tree caller enforces the bound only by masking. This is
the same caller-discipline pattern the review instructs to file at `low`.

## Pinned facts and blob hashes

Recomputed read-only with `git hash-object`:

| Pin | Path | Blob SHA-1 |
|:--|:--|:--|
| `PIN-EXT-ext-hashstone-crypto` (PR 6, `99618baa373e`) | src/crypto/shrincs\.cpp | `50daa127ea48a46451a1b8b8c4788e61c855bd1b` |
| `PIN-EXT-ext-bip363` (BIP 363, `19e39029f73f`) | `bip-0363.md` | `66d8e87fa73bf276adfb66582ab71f21ea414c38` |
| `PIN-EXT-ext-bip363` | `bip-0363/impl/shrincs.py` | `f689306aeefdbe5c51a369e7f2bfc8ea143f0a76` |
| `PIN-R4-net-node` (`d8b7845336192717`) | src/crypto/shrincs\.cpp | `74d6838f409dd5d9856c448f94de7663683cc78b` |

PR 6 and PR 7 src/crypto/shrincs\.cpp are byte-identical (both file SHA-1
`bb98062235ceb4055344daff7604c20d3f698fb5`), so PR 6 is the owning locus.
`diff -u` between net-node and PR 6 src/crypto/shrincs\.cpp has only three
hunks (`@@ -45,14 +45,14 @@`, `@@ -332,6 +332,14 @@`,
`@@ -348,15 +356,13 @@`): `FXMSS_INDEX_BITS` 64 -> 32 and the stateful
`SignatureSize` refactor. The target region L174-222 and the L289 mask are
identical between net-node and PR 6.

### PR 6 C++ (`PIN-EXT-ext-hashstone-crypto`)

- L29: `SPHX_XMSS_HEIGHT{9}` (bound 512).
- L174: `Node wots_tw_pubkey_from_sig(..., uint32_t keypair_index)`.
- L176: only `assert(signature.size() == WOTS_TW_CHAINS_SIZE);`.
- L195: `hasher.Chain({..., .word1 = keypair_index, ...}, node)`.
- L199: `hasher.Tweaked({..., .word1 = keypair_index}, wots_pk)`.
- L202: `Node xmss_pubkey_from_sig(..., uint32_t keypair_index, ...)`.
- L204: only `assert(signature.size() == SPHX_XMSS_SIGNATURE_SIZE);`.
- L206: sole call to `wots_tw_pubkey_from_sig`.
- L208-209: parent `Adrs` with `.word3 = keypair_index >> (k + 1)` and
  direction bit `(keypair_index >> k) & 1`.
- L214: `bool hypertree_verify(..., uint64_t tree_index, uint32_t leaf_index, ...)`.
- L216: only `assert(signature.size() == HYPERTREE_SIGNATURE_SIZE);`.
- L218: calls `xmss_pubkey_from_sig` with `leaf_index`; L219 masks
  `leaf_index = tree_index & ((1U << SPHX_XMSS_HEIGHT) - 1);`; L220 shifts
  `tree_index >>= SPHX_XMSS_HEIGHT`.
- L289: digest-derived `leaf_index &= (1U << SPHX_XMSS_HEIGHT) - 1;`.
- L291-292: passes that masked `leaf_index` to `fors_pubkey_from_sig` and
  `hypertree_verify`.
- L17: anonymous namespace; only `SignatureSize` and `Verify` are exported
  outside the file.

### BIP 363 reference (`PIN-EXT-ext-bip363`)

- `bip-0363.md` L539-545: entry assertions are normative preconditions;
  callers must ensure them; implementation need not check them at run time.
- `bip-0363.md` L2074: `assert keypair_index < 2**SPHX_XMSS_HEIGHT` inside
  `xmss_pubkey_from_sig`.
- `bip-0363.md` L2188-2189: `assert tree_index < 2**SPHX_TREE_INDEX_BITS` and
  `assert leaf_index < 2**SPHX_XMSS_HEIGHT` inside `hypertree_verify`.
- `bip-0363/impl/shrincs.py` L1113 (xmss assert) and L1195-1196 (hypertree
  asserts); L1198-1200 call `xmss_pubkey_from_sig` with the checked leaf index.
- The reference `wots_tw_pubkey_from_sig` itself has no assert (impl L792; BIP
  doc L1607-1624): the bound is asserted by its XMSS caller, exactly as in
  BIP 363.

### PR 6 Python test reference

`test/functional/test_framework/crypto/shrincs.py`:
- `xmss_node` L975, `xmss_sign` L1014, `xmss_pubkey_from_sig` L1051,
  `hypertree_sign` L1095, `hypertree_verify` L1128 all omit the BIP entry
  assertions.
- It masks leaf index at L1122 (`tree_index % 2**9`), L1157
  (`tree_index % 2**9`), and L1527 (digest `% 2**9`).
This is not the C++ defect but motivated follow-up 1.

## Caller graph check

`python3 check_keypair_bound.py` (read-only; no upstream code executed) showed:

```
wots_tw_pubkey_from_sig call sites: [206]
xmss_pubkey_from_sig call sites: [218]
hypertree_verify call sites: [292]
```

All three helpers are file-local, so no other translation unit can call them
without editing/refactoring src/crypto/shrincs\.cpp.

Arithmetic model:

```
keypair_index=0          masked9=0    word1=00000000
keypair_index=511        masked9=511  word1=000001ff
keypair_index=512        masked9=0    word1=00000200
keypair_index=0xffffffff masked9=511  word1=ffffffff
parent word3 for keypair_index=512: {1:256,2:128,3:64,4:32,5:16,6:8,7:4,8:2,9:1}
```

So the current code never passes >=512; a direct call with 512 does not
overflow the 4-byte pack but is outside the 9-bit tree-index namespace.

## Outcome choice: why finding, not already-reported

The duplicate check pointed to `TASK-110429` (similarity 0.476,
`duplicate: false`) and `GRV-086822` (R4, `code=claim-survived`) answers the
same question at net-node: "No runtime check is needed: keypair_index reaches
`wots_tw_pubkey_from_sig` only as a leaf index masked to `SPHX_XMSS_HEIGHT = 9`
bits ...". The target lines at PR 6 are identical, so a pure null-result answer
would repeat `GRV-086822`.

I did not use `already-reported` because the review protocol's current rule
states that a precondition or assertion that one function makes and a sibling
with the same documented requirement does not is a defect in the second one at
`low` severity, even when every caller enforces it today. BIP 363's
`xmss_pubkey_from_sig` and `hypertree_verify` make exactly those entry
assertions, and the PR 6 C++ functions of the same names omit them while writing
the unchecked `keypair_index` into `word1`. `GRV-086822`'s conclusion that no
runtime check is needed is therefore superseded as an answer to the question
under the current low-severity interface-precondition rule; the code fact it
established (all callers mask) still holds and is stated in this record.

`GRV-086822` also says hypothetically an out-of-range word1 "would only change
the hash address and fail root comparison". That statement is not relied on
here; FND-065046 (R1) shows that a lax signer and verifier can reach a genuine
`sl_root` with an out-of-range layer-0 leaf_index because the upper layers sign
the phantom root with their genuine WOTS keys. It does not change the C++
finding because current callers mask, but it is a caution against using the old
record's fail-closed remark.

## Prior records and relation

Required-list records checked:
- `FND-186747`: all six `SL_WOTS_TW_HASH` ADRS fields match BIP 363;
  does not compare entry assertions or out-of-range behavior.
- `GRV-121887`: FORS ADRS fields and uint32 bounds match BIP 363 and net-node;
  no entry-assertion comparison.
- `GRV-120118`: XMSS parent ADRS field-by-field match; no index guard.
- `GRV-120734`: FORS root compression ADRS; no index guard.
- `FND-185972`: PR 6 Python test reference divergences (depth-32 selection,
  context length, depth-0 keys); does not cover missing stateless entry
  assertions.
- `FND-186486`, `FND-186716`, `FND-186717`, `FND-186728`, `GRV-120826`,
  `GRV-121970`: checked as prior art; none reports the missing keypair/leaf
  entry assertions at PR 6.
- `GRV-086822`: direct prior answer at net-node, discussed above.
- `GRV-000285`: R1 answer that helpers are file-local and Verify masks or
  range-checks every index; same conclusion at R1.

Other records opened: `FND-186932` (analogous accepted low missing
`key_version == 0` assert in PR 7), `FND-188193` (PR 6 Python depth-32
selection), `FND-028639`, `FND-065046`, `FND-013062`, `FND-152495`,
`FND-156126`, `GRV-000327`, `GRV-003253`, `GRV-010731`, `GRV-042867`,
`GRV-121650`, and the six files in `context/records/`.

## Reproducible check

Script: `check_keypair_bound.py` (in this work directory; reads only `/data/pins`).
Run: `python3 check_keypair_bound.py`.

It prints and checks:

1. blob hashes for PR 6 src/crypto/shrincs\.cpp, BIP 363 `bip-0363.md` and
   `impl/shrincs.py`, and net-node src/crypto/shrincs\.cpp;
2. assertions in PR 6 `wots_tw_pubkey_from_sig`, `xmss_pubkey_from_sig`,
   `hypertree_verify` (only signature-length asserts; no keypair/tree bound);
3. sole in-file call sites at L206, L218, L292 and mask lines L289, L291-292,
   L219-220;
4. BIP 363 reference asserts at impl L1113 and L1195-1196 plus prose L539-545
   and text L2074/L2188-2189;
5. net-node vs PR 6 diff hunks and exact equality of target region L174-222 and
   L289;
6. packed word1 bytes and parent word3 values for 0, 511, 512, and `2**32-1`;
7. PR 6 Python test framework mask lines L1122, L1157, L1527.

## Follow-ups chosen (exactly 2)

1. **Python test helpers omit BIP 363 stateless entry assertions** — targets
   `COD-hashstone-pr6-shrincs-verifier`, `SPC-bip363-shrincs`. This checks the
   PR 6 test oracle's own missing assertions (xmss_node, xmss_sign,
   xmss_pubkey_from_sig, hypertree_sign, hypertree_verify) and whether direct
   out-of-range calls make it disagree with the C++ verifier.
2. **`fors_pubkey_from_sig` lacks the caller's 9-bit keypair bound** — targets
   `COD-hashstone-pr6-shrincs-verifier`, `SPC-bip363-shrincs`. The FORS helper
   has the same unchecked word1 write; asks whether keypair_index >= 512 can
   alias another FORS leaf/tree or is interface-only, deciding whether the
   entry assertion should also live in that helper.


## Script check_keypair_bound.py

```python
#!/usr/bin/env python3
"""Re-check the 9-bit keypair_index precondition and its callers at the pinned
hashstone PR 6 verifier, BIP 363 reference, and net-node baseline.

Reads only pinned files; prints each result as it is computed.
"""
import hashlib
import re
import subprocess
from pathlib import Path

PR6 = Path("pins/bitcoin-hashstone--bitcoin-99618baa373ec6071356d464ae70a91950b965db")
BIP = Path("pins/SHRINCS--bips-19e39029f73ff8a1b096ec67798d8d9675955406")
NET = Path("pins/shrincsnet--bitcoin-dev-d8b78453361927175ce9c3c4465bd9294659f26a")


def blob(path):
    return subprocess.check_output(["git", "hash-object", str(path)], text=True).strip()


def lines(path):
    return path.read_text().splitlines()


def show(tag, path, nums):
    print(f"[{tag}] {path}:")
    for n in nums:
        print(f"  {n}: {lines(path)[n - 1].strip()}")


pr6_cpp = PR6 / "src/crypto/shrincs.cpp"
bip_py = BIP / "bip-0363/impl/shrincs.py"
bip_md = BIP / "bip-0363.md"
net_cpp = NET / "src/crypto/shrincs.cpp"

print("blob hashes:")
for p in (pr6_cpp, bip_py, bip_md, net_cpp):
    print(f"  {blob(p)}  {p}")

pr6 = lines(pr6_cpp)
print("\n[1] PR6 C++ target functions and their only entry asserts:")
wots_start = next(i for i, l in enumerate(pr6, 1) if "Node wots_tw_pubkey_from_sig(" in l)
xmss_start = next(i for i, l in enumerate(pr6, 1) if "Node xmss_pubkey_from_sig(" in l)
hypertree_start = next(i for i, l in enumerate(pr6, 1) if "bool hypertree_verify(" in l)
show("1a", pr6_cpp, [wots_start, wots_start + 2, 195, 199])
show("1b", pr6_cpp, [xmss_start, xmss_start + 2, 206, 208, 209])
show("1c", pr6_cpp, [hypertree_start, hypertree_start + 2, 218, 219, 220])
for name, start, end in (
    ("wots_tw_pubkey_from_sig", wots_start, 200),
    ("xmss_pubkey_from_sig", xmss_start, 212),
    ("hypertree_verify", hypertree_start, 223),
):
    body = "\n".join(pr6[start - 1 : end])
    asserts = [l.strip() for l in pr6[start - 1 : end] if "assert(" in l]
    has_kp_check = "keypair_index <" in body or "keypair_index >=" in body
    print(f"  {name}: asserts={asserts}; explicit keypair_index bound check={has_kp_check}")

print("\n[2] only in-tree callers and their masks:")
for name in ("wots_tw_pubkey_from_sig", "xmss_pubkey_from_sig", "hypertree_verify"):
    hits = []
    pat = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"\(")
    defn = re.compile(r"\b(?:Node|bool)\s+" + re.escape(name) + r"\(")
    for i, l in enumerate(pr6, 1):
        if pat.search(l) and not defn.search(l):
            hits.append(i)
    print(f"  {name} call sites in src/crypto/shrincs.cpp: {hits}")
show("2a", pr6_cpp, [289, 291, 292])
show("2b", pr6_cpp, [219, 220])

print("\n[3] BIP 363 reference entry assertions and prose:")
py = lines(bip_py)
for fn in ("def xmss_pubkey_from_sig(", "def hypertree_verify(", "def wots_tw_pubkey_from_sig("):
    start = next(i for i, l in enumerate(py, 1) if l.startswith(fn))
    block = py[start - 1 : start + 60]
    assert_lines = [(start + j, l.strip()) for j, l in enumerate(block) if "assert " in l]
    print(f"  {fn} at L{start}: asserts={assert_lines[:4]}")
show("3a", bip_md, [539, 540, 541, 542, 543, 544, 545])
show("3b", bip_md, [2074, 2188, 2189])

print("\n[4] net-node vs PR6 target region diff:")
diff = subprocess.run(
    ["diff", "-u", str(net_cpp), str(pr6_cpp)],
    text=True, capture_output=True,
).stdout.splitlines()
hunks = [l for l in diff if l.startswith("@@")]
print("  diff hunks:", hunks)
print("  target region L174-222 identical between net-node and PR6:",
      "\n".join(lines(net_cpp)[173:222]) == "\n".join(lines(pr6_cpp)[173:222]))
print("  target lines L289 mask identical:", lines(net_cpp)[288] == lines(pr6_cpp)[288])

print("\n[5] arithmetic model of masks and 32-bit word1:")
for val in (0, 511, 512, 0xFFFFFFFF):
    masked = val & ((1 << 9) - 1)
    packed_word1 = val.to_bytes(4, "big").hex()
    print(f"  input keypair_index={val} (0x{val:08x}): masked9={masked}; word1 bytes={packed_word1}")
print("  parent word3 for keypair_index=512:",
      {k + 1: 512 >> (k + 1) for k in range(9)})
print("  tree_index mask in hypertree_verify:", (1 << 9) - 1)
print("  digest leaf_index mask in slh_dsa_verify:", (1 << 9) - 1)

print("\n[6] PR6 test-framework Python masks:")
tf = PR6 / "test/functional/test_framework/crypto/shrincs.py"
tfl = lines(tf)
for i, l in enumerate(tfl, 1):
    if "leaf_index = tree_index %" in l or "leaf_index = int.from_bytes" in l:
        print(f"  {i}: {l.strip()}")
```
