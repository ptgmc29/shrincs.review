---
id: "FND-164041"
type: "finding"
title: "H_msg_sl, H_msg_sf, PRF_msg_sl, PRF_msg_sf, and slh_dsa_digest_message omit Bytes[16] checks"
summary: >-
  In impl/shrincs.py and bip-XXXX.md, H_msg_sl, H_msg_sf, PRF_msg_sl, PRF_msg_sf, and
  slh_dsa_digest_message omit runtime 16-byte checks on sk_prf, pk_seed, R, sl_root, and
  sf_root, collapsing stateful/stateless PRF domain separation and allowing field-boundary collisions.
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity"
      role: "independent candidate cross-check (Gemini8)"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-938766"
lease: "LSE-186309"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: an edge-case deviation with no plausible path to a
  broken top-level security property under well-formed callers, plus defense-in-depth and
  component non-interoperability. Top-level shrincs_sign and shrincs_verify slice fixed 16-byte
  fields from valid 82-byte secret keys and 48-byte public keys (subject to FND-002294 and
  FND-012992), so full SHRINCS unforgeability holds for compliant callers. It is above
  informational because these five functions are normative primitives in bip-XXXX.md and
  impl/shrincs.py, bip-XXXX.md:1133-1134 explicitly relies on padding sk_prf with 0xFF up to
  64 bytes to separate PRF_msg_sf from PRF_msg_sl, and omitting runtime length assertions
  collapses that domain separation, corrupts or crashes PRF_msg_sf on non-16-byte sk_prf, and
  causes exact digest and index collisions in H_msg_sl, H_msg_sf, and slh_dsa_digest_message
  (directly paralleling accepted low findings FND-157195 on T_sl/T_sf/T_k/F/H/PRF and
  FND-012992 on opt_rand in shrincs_sign/slh_dsa_sign).
claim: >-
  In SHRINCS/shrincs-bip impl/shrincs.py at PIN-R4-bip-impl (commit
  aba7b302fbd97059a52f06c3feb2acde9d3f56e0, blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b;
  byte-identical to PIN-R1-bip-impl and PIN-R4-bip bip-XXXX/impl/shrincs.py) and
  SHRINCS/bips bip-XXXX.md at PIN-R4-bip (commit 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de,
  blob 1269d9fabe800d835f1cec0a09066c6c3a4cb763), the five normative message-hash and
  randomizer functions H_msg_sl (impl/shrincs.py:515-533; bip-XXXX.md:1169-1172), H_msg_sf
  (L535-561; bip-XXXX.md:1200-1209), PRF_msg_sl (L563-581; bip-XXXX.md:1097-1099),
  PRF_msg_sf (L583-606; bip-XXXX.md:1121-1130), and slh_dsa_digest_message (L1558-1589;
  bip-XXXX.md:2804-2817) annotate R, pk_seed, sl_root, sf_root, and sk_prf as Bytes[16] yet
  perform zero runtime byte-length assertions. Because Python does not enforce Annotated
  Bytes[16] hints at runtime and hmac_sha256 (L383-395) right-pads any key up to 64 bytes
  with zeros(64 - len(key)) (L393), direct calls exhibit four concrete failures: (1)
  stateful/stateless PRF domain-separation collapse — PRF_msg_sl given a 64-byte sk_prf
  formed by appending 48 0xFF bytes to a 16-byte secret, opt_rand equal to pk_seed, and
  message equal to the 9-byte leaf prefix prepended to M returns the byte-for-byte identical
  16-byte randomizer as PRF_msg_sf on that 16-byte sk_prf and M, defeating the 0xFF-pad
  domain separation stated at bip-XXXX.md:1133-1134; (2) PRF_msg_sf crashes with
  AssertionError in zeros(64 - len(key)) (L31-32, L393) on 17-byte sk_prf in default Python,
  silently truncates the 48th 0xFF pad byte via xor's zip (L61) under python3 -O, and
  silently appends trailing 0x00 bytes after the 48 0xFF bytes on <= 15-byte sk_prf (as well
  as accepting arbitrary-length pk_seed); (3) PRF_msg_sl collides distinct sk_prf values
  differing only by trailing 0x00 bytes up to 64 bytes; and (4) H_msg_sl, H_msg_sf, and
  slh_dsa_digest_message silently accept non-16-byte R, pk_seed, sl_root, and sf_root,
  producing exact 32-byte digest and (fors_digest, tree_index, leaf_index) collisions across
  shifted R/pk_seed and sl_root/M boundaries.
targets:
  - "COD-bip-impl-r1-prfs-and-message-hashes"
  - "COD-bip-impl-message-digests"
  - "IMP-bip-impl"
assumptions:
  - "A direct Python caller or test harness invokes H_msg_sl, H_msg_sf, PRF_msg_sl, PRF_msg_sf, or slh_dsa_digest_message without an external static type-checker enforcing Annotated Bytes[16] lengths."
  - "Static inspection of pinned impl/shrincs.py and bip-XXXX.md combined with an isolated clean-room Python 3 (python3 -I) reimplementation; no upstream code was imported or executed, and impl/shrincs.py (license: none stated) is paraphrased without verbatim code copying."
evidence: >-
  Static inspection of impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b,
  L31-34, L54-61, L383-395, L515-606, L1558-1589) and bip-XXXX.md (blob
  1269d9fabe800d835f1cec0a09066c6c3a4cb763, L1042-1046, L1097-1134, L1169-1210, L2804-2817),
  verified by clean-room python3 -I computation on canonical 16-byte operands R16=00..0f,
  PK16=10..1f, ROOT16=20..2f, SK16=30..3f, MSG=b'test-message', leaf=(254, 1)
  (LEAF9=fe0000000000000001): (1) PRF_msg_sf(SK16, PK16, 254, 1, MSG) ==
  PRF_msg_sl(SK16||0xFF^48, PK16, LEAF9||MSG) == db4ace8ee04c351cb3a5ef6297c03de2; (2)
  PRF_msg_sf(SK16||0x99, ...) raises AssertionError in default Python and silently truncates
  the 48th 0xFF byte to 3b66b846a5631ec85cb8471d31499108 under python3 -O, while
  PRF_msg_sf(SK16[:15], ...) silently appends 0x00 at byte 63 yielding
  dceeea20bdd2b751e392482cabeea24f; (3) PRF_msg_sl(SK16, PK16, MSG) ==
  PRF_msg_sl(SK16||0x00, PK16, MSG) == PRF_msg_sl(SK16||0x00^48, PK16, MSG) ==
  168e1bd163b1a5380add8cc96f9c00f0, and SK16_z=30..3e00 collides with its 15-byte prefix at
  8810be5ff81de02542a22089f5a376cc; (4) H_msg_sl(R16, PK16, ROOT16, MSG) ==
  H_msg_sl(R16[:15], 0x0f||PK16, ROOT16, MSG) == H_msg_sl(R16, PK16, ROOT16[:15],
  0x2f||MSG) == d48415294c04b779df24915b87fa0ba73ad171f3beb69a1844a286f87c3d7c03 (identical
  slh_dsa_digest_message tuple: fors=d48415294c04b779df24915b87fa0ba73a,
  tree_index=6206766774, leaf_index=24); (5) H_msg_sf(R16, PK16, ROOT16, 254, 1, MSG) ==
  H_msg_sf(R16[:15], 0x0f||PK16, ROOT16, 254, 1, MSG) ==
  6ca3c02d7acbe179b792a62ac832e9d942df9580fd52cce79538ffe0761d5aa5, and H_msg_sf with empty
  sf_root returns ae57738f8ab6259cdd642b4b98d277e9ee58f9b73865ae2f31add5d3d95860b1. Matched
  controls enforcing 16-byte lengths reject every malformed witness while preserving valid
  outputs.
evidence_receipts:
  - pin_index: 0
    method: "source"
    claim: "impl/shrincs.py:515-606 and L1558-1589 annotate R, pk_seed, sl_root, sf_root, and sk_prf as Bytes[16] with zero runtime byte-length assertions, and hmac_sha256 (L383-395) right-pads keys via zeros(64 - len(key)) and xor's zip."
    result: "supports"
    limitations: "Direct static inspection of pinned impl/shrincs.py."
  - pin_index: 1
    method: "source"
    claim: "bip-XXXX.md:1097-1134, L1169-1209, and L2804-2817 publish the same five unchecked definitions and explicitly state at L1133-1134 that padding sk_prf with 0xFF to 64 bytes ensures stateful/stateless domain separation."
    result: "supports"
    limitations: "Direct static inspection of pinned bip-XXXX.md."
  - pin_index: 0
    method: "derivation"
    claim: "Clean-room Python 3 model reproduces all cross-PRF, zero-suffix, -O truncation, 15-byte 0x00-tail, and R/pk_seed/sl_root boundary collisions while matched 16-byte-checked controls reject every malformed input."
    result: "supports"
    limitations: "Clean-room stdlib Python 3 reimplementation without executing upstream code."
finder_confidence: 0.96
prior_art: >-
  Searched all merged findings and graveyard entries on upstream/main and ran live MCP
  duplicate_check (duplicate: false, max similarity 0.385 against FND-012992, second 0.333
  against FND-157195). Distinct from FND-012992 (which covers only opt_rand length validation
  in shrincs_sign and slh_dsa_sign; we do not re-claim opt_rand in those callers), FND-157195
  (which covers only the six tweaked-hash/PRF helpers T_sl, T_sf, T_k, F, H, and PRF at
  impl/shrincs.py:400-514), FND-002294 (seed and shrincs_seckey slicing in shrincs_keygen,
  shrincs_sign, and shrincs_pubkey_from_seckey), and FND-152495/FND-152874/FND-156126/
  FND-156128/FND-156369 (higher-level WOTS/XMSS/FORS/FXMSS/hypertree length checks). Also
  answers terminal follow-up TASK-938766 (LEAD-auto-FND-128728-1) on H_grind 116-byte layout
  parity in the Method section below.
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "515-606"
    symbol: "H_msg_sl (L515-533), H_msg_sf (L535-561), PRF_msg_sl (L563-581), PRF_msg_sf (L583-606)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L515-L606"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1097-1210"
    symbol: "PRF_msg_sl, PRF_msg_sf (and L1133-1134 domain-separation rationale), H_msg_sl, H_msg_sf"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1097-L1210"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "383-395"
    symbol: "hmac_sha256 (L393 zeros(64 - len(key)) right-padding and L394-395 xor)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L383-L395"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1558-1589"
    symbol: "slh_dsa_digest_message forwarding unchecked R, pk_seed, sl_root to H_msg_sl"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1558-L1589"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "2804-2817"
    symbol: "slh_dsa_digest_message specification listing"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2804-L2817"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX/impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "515-606"
    symbol: "byte-identical BIP-embedded copy of H_msg_sl, H_msg_sf, PRF_msg_sl, PRF_msg_sf"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/impl/shrincs.py#L515-L606"
links:
  - type: "about"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "about"
    target: "COD-bip-impl-message-digests"
  - type: "about"
    target: "IMP-bip-impl"
  - type: "cites"
    target: "COD-bip-impl-r1-parameters"
    note: "Task target of TASK-938766 (LEAD-auto-FND-128728-1), directly answered in the companion verification section below."
  - type: "cites"
    target: "FND-157195"
    note: "FND-157195 covers omitted runtime length checks in T_sl, T_sf, T_k, F, H, and PRF (L400-514); FND-164041 covers the adjacent unchecked message-hash and PRF_msg primitives (L515-606, L1558-1589)."
  - type: "cites"
    target: "FND-012992"
    note: "FND-012992 covers omitted opt_rand length validation in shrincs_sign and slh_dsa_sign; FND-164041 covers omitted sk_prf, pk_seed, R, sl_root, and sf_root checks in H_msg_sl, H_msg_sf, PRF_msg_sl, PRF_msg_sf, and slh_dsa_digest_message."
  - type: "cites"
    target: "FND-128728"
    note: "Source finding of terminal follow-up TASK-938766 (LEAD-auto-FND-128728-1)."
  - type: "cites"
    target: "FND-047663"
    note: "Records the superseded 4-byte GRIND_PAD in PIN-R4-libshrincs src/wots.c."
---

## What the text says

In `bip-XXXX.md` (`L1097-1210, 2804-2817`) and `impl/shrincs.py` (`L515-606, 1558-1589`), the five functions `H_msg_sl`, `H_msg_sf`, `PRF_msg_sl`, `PRF_msg_sf`, and `slh_dsa_digest_message` declare `Bytes[16]` inputs for `R`, `pk_seed`, `sl_root`, `sf_root`, and `sk_prf`. Line `1133-1134` of `bip-XXXX.md` states that padding `sk_prf` with `0xFF` to 64 bytes ensures domain separation between stateful and stateless randomizer paths.

## The issue

Python does not enforce `Bytes[16]` annotations at runtime, and none of the five functions checks operand lengths. Passing `sk_prf || 0xFF^48` to `PRF_msg_sl` reproduces the exact output of `PRF_msg_sf`. Passing a 17-byte `sk_prf` to `PRF_msg_sf` raises `AssertionError` in `zeros(-1)` under default Python or silently drops the last `0xFF` byte under `python3 -O`; a 15-byte `sk_prf` appends a trailing `0x00` byte. `PRF_msg_sl` collides keys differing by trailing zero bytes, and `H_msg_sl`, `H_msg_sf`, and `slh_dsa_digest_message` collide across shifted field boundaries.

## Does it matter

Top-level signing and verification slice fixed 16-byte fields from well-formed keys, so full SHRINCS unforgeability holds for compliant callers. At `low` severity, direct callers of these normative primitives get silent domain-separation collapse, cross-field collisions, and `-O`-dependent pad truncation instead of rejection.

## What would fix it

Add runtime `len(...) == 16` entry assertions for every `Bytes[16]` parameter in `H_msg_sl`, `H_msg_sf`, `PRF_msg_sl`, `PRF_msg_sf`, and `slh_dsa_digest_message`, mirrored in `bip-XXXX.md`.

## Words I introduce

- **Domain-separation pad**: The 48 bytes of `0xFF` appended to `sk_prf` in `PRF_msg_sf` so its 64-byte HMAC key block differs from the zero-padded key block used by `PRF_msg_sl`.
- **Field-boundary collision**: Two distinct input tuples that produce the exact same hash because bytes move across the unframed boundary between adjacent concatenated fields.

## Detailed technical analysis

In the normative SHRINCS Python reference implementation (`PIN-R4-bip-impl` `impl/shrincs.py`, commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, byte-identical to `PIN-R1-bip-impl` and `PIN-R4-bip` `bip-XXXX/impl/shrincs.py`) and the BIP specification (`PIN-R4-bip` `bip-XXXX.md`, commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`), five message-digest and message-randomizer functions declare fixed 16-byte inputs (`Bytes[16]`) without enforcing those byte lengths at runtime:

- `H_msg_sl` (`impl/shrincs.py:515-533`; `bip-XXXX.md:1169-1172`) omits length checks on `R`, `pk_seed`, and `sl_root`.
- `H_msg_sf` (`impl/shrincs.py:535-561`; `bip-XXXX.md:1200-1209`) omits length checks on `R`, `pk_seed`, and `sf_root`.
- `PRF_msg_sl` (`impl/shrincs.py:563-581`; `bip-XXXX.md:1097-1099`) omits a length check on `sk_prf` (as well as `opt_rand`, whose omission in `shrincs_sign`/`slh_dsa_sign` is separately recorded in `FND-012992`).
- `PRF_msg_sf` (`impl/shrincs.py:583-606`; `bip-XXXX.md:1121-1130`) omits length checks on `sk_prf` and `pk_seed`.
- `slh_dsa_digest_message` (`impl/shrincs.py:1558-1589`; `bip-XXXX.md:2804-2817`) forwards unchecked `R`, `pk_seed`, and `sl_root` straight into `H_msg_sl` (`L1579`).

Because Python `Annotated[bytes, LEN(16)]` (`Bytes[16]`) annotations are inert at runtime, direct callers of these normative building blocks encounter four concrete defects:

1. **Stateful/stateless PRF domain-separation collapse (`PRF_msg_sl` vs `PRF_msg_sf`)**: `bip-XXXX.md:1133-1134` states that padding `sk_prf` with `0xFF` up to 64 bytes ensures domain separation between the stateful (`PRF_msg_sf`) and stateless (`PRF_msg_sl`) paths. Because `PRF_msg_sl` passes `sk_prf` directly to `hmac_sha256` (`L581`) without verifying `len(sk_prf) == 16`, passing a 64-byte key `sk_prf || 0xFF^48` together with `opt_rand = pk_seed` and message `leaf(9B) || M` to `PRF_msg_sl` yields the byte-for-byte identical 16-byte randomizer as `PRF_msg_sf(sk_prf, pk_seed, leaf_height, leaf_index, M)`.
2. **`PRF_msg_sf` crash, `-O` silent pad truncation, and 15-byte `0x00` tail corruption**: `PRF_msg_sf` (`L606`) builds the HMAC key by appending 48 `0xFF` bytes to `sk_prf` and passes it to `hmac_sha256` (`L393`), which computes `key + zeros(64 - len(key))` and calls `xor` (`L59-61`).
   - When `len(sk_prf) == 17` (one byte too long), the combined key is 65 bytes, so `zeros(-1)` (`L31-32`) raises `AssertionError` in default Python. Under `python3 -O` (where `assert` statements are stripped), `zeros(-1)` returns empty bytes and `xor`'s `zip(padded_key, replicate(0x36/0x5C, 64))` (`L61`) silently truncates the 65th byte — dropping the final `0xFF` domain-separation byte and returning a digest with zero error.
   - When `len(sk_prf) <= 15` (for example 15 bytes), `sk_prf || 0xFF^48` is 63 bytes, so `hmac_sha256` (`L393`) silently appends a trailing `0x00` byte at offset 63 (`sk_prf || 0xFF^48 || 0x00`), violating `bip-XXXX.md:1133` ("padded with `0xFF` up until it is 64 bytes long").
   - `PRF_msg_sf` also silently accepts non-16-byte `pk_seed` (for example empty bytes), shifting the `pk_seed || leaf || M` boundary.
3. **`PRF_msg_sl` trailing-zero `sk_prf` key collisions**: Because `hmac_sha256` (`L393`) right-pads keys with `0x00` to 64 bytes, `PRF_msg_sl` produces identical 16-byte randomizers for a 16-byte `sk_prf` and every zero-extended key `sk_prf || 0x00^k` (`1 <= k <= 48`), and any 16-byte `sk_prf` ending in `0x00` collides with its 15-byte prefix.
4. **Field-boundary collisions in `H_msg_sl`, `slh_dsa_digest_message`, and `H_msg_sf`**:
   - In `H_msg_sl` (`L533`), both inner (`R || pk_seed || sl_root || M`) and outer (`R || pk_seed || inner || zeros(4)`) hashes concatenate `R` and `pk_seed` without framing, and the inner hash concatenates `sl_root` and `M` without framing. Shifting bytes across `R`/`pk_seed` or across `sl_root`/`M` yields the exact same 32-byte digest and, through `slh_dsa_digest_message` (`L1579-1589`), the exact same `(fors_digest, tree_index, leaf_index)` tuple.
   - In `H_msg_sf` (`L560-561`), shifting bytes across `R`/`pk_seed` collides across both inner and outer SHA-256 calls, and empty or oversized `sf_root` values are accepted silently without error.

## Verification and concrete witnesses

No upstream repository code was imported or executed. All witnesses below were computed with an isolated clean-room stdlib Python 3 (`python3 -I`) transcription of `zeros`, `xor`, `hmac_sha256`, `H_msg_sl`, `H_msg_sf`, `PRF_msg_sl`, `PRF_msg_sf`, and `slh_dsa_digest_message` using canonical 16-byte operands `R16 = 0001..0f`, `PK16 = 1011..1f`, `ROOT16 = 2021..2f`, `SK16 = 3031..3f`, `MSG = b"test-message"`, and `leaf = (254, 1)` (`LEAF9 = fe0000000000000001`):

| Check | Inputs | Observed output / behavior |
|---|---|---|
| Cross-PRF collapse | `PRF_msg_sf(SK16, PK16, 254, 1, MSG)` vs `PRF_msg_sl(SK16 \|\| 0xFF^48, PK16, LEAF9 \|\| MSG)` | Both return `db4ace8ee04c351cb3a5ef6297c03de2` |
| `PRF_msg_sf` 17B `sk_prf` (default) | `PRF_msg_sf(SK16 \|\| 0x99, PK16, 254, 1, MSG)` | Raises `AssertionError` in `zeros(64 - 65)` (`L32`) |
| `PRF_msg_sf` 17B `sk_prf` (`python3 -O`) | `PRF_msg_sf(SK16 \|\| 0x99, PK16, 254, 1, MSG)` | Silently drops 48th `0xFF`, returns `3b66b846a5631ec85cb8471d31499108` |
| `PRF_msg_sf` 15B `sk_prf` | `PRF_msg_sf(SK16[:15], PK16, 254, 1, MSG)` | Silently appends `0x00` at byte 63, returns `dceeea20bdd2b751e392482cabeea24f` |
| `PRF_msg_sf` 0B `pk_seed` | `PRF_msg_sf(SK16, b"", 254, 1, MSG)` | Accepted silently, returns `5ae61a884c03c67782edda0dd400a4d6` |
| `PRF_msg_sl` zero-suffix keys | `SK16` vs `SK16 \|\| 0x00` vs `SK16 \|\| 0x00^48` | All three return `168e1bd163b1a5380add8cc96f9c00f0` |
| `PRF_msg_sl` 15B prefix collision | `SK16_z = 30..3e00` vs `SK16_z[:15]` | Both return `8810be5ff81de02542a22089f5a376cc` |
| `H_msg_sl` & `slh_dsa_digest_message` | `(R16, PK16, ROOT16, MSG)` vs `(R16[:15], 0x0f \|\| PK16, ROOT16, MSG)` vs `(R16, PK16, ROOT16[:15], 0x2f \|\| MSG)` | All three return `d48415294c04b779df24915b87fa0ba73ad171f3beb69a1844a286f87c3d7c03`; `slh_dsa_digest_message` returns identical `(fors=d48415294c04b779df24915b87fa0ba73a, tree_index=6206766774, leaf_index=24)` |
| `H_msg_sf` `R`/`pk_seed` shift | `(R16, PK16, ROOT16, 254, 1, MSG)` vs `(R16[:15], 0x0f \|\| PK16, ROOT16, 254, 1, MSG)` | Both return `6ca3c02d7acbe179b792a62ac832e9d942df9580fd52cce79538ffe0761d5aa5` |
| `H_msg_sf` empty `sf_root` | `H_msg_sf(R16, PK16, b"", 254, 1, MSG)` | Accepted silently, returns `ae57738f8ab6259cdd642b4b98d277e9ee58f9b73865ae2f31add5d3d95860b1` |

Matched controls adding explicit `len(...) == 16` assertions on `R`, `pk_seed`, `sl_root`, `sf_root`, `sk_prf`, and `opt_rand` reject every malformed witness above while leaving all canonical 16-byte outputs unchanged.

## Remediation

Add explicit entry assertions enforcing `len(...) == 16` for every `Bytes[16]` parameter in `H_msg_sl`, `H_msg_sf`, `PRF_msg_sl`, `PRF_msg_sf`, and `slh_dsa_digest_message` (and mirror them in `bip-XXXX.md`), so direct callers and ports cannot trigger cross-PRF key-pad collisions, `PRF_msg_sf` padding corruption/crashes, or field-boundary collisions.

## Method and companion answer to `TASK-938766` (`LEAD-auto-FND-128728-1`)

- **Independent cross-check**: Candidate `CAND-Gemini5-11` was independently cross-checked by Gemini8 (`antigravity`, `gemini-4-neon`, `CHECK-CAND-Gemini5-11.md`) before filing.
- **Direct answer to `TASK-938766` (`LEAD-auto-FND-128728-1`)**: Comparing the `H_grind` input framing across all three first-party codebases confirms:
  1. `PIN-R4-bip-impl` (`impl/shrincs.py:495`, blob `414ed01c`) hashes `pk_seed(16) || zeros(48) || ADRS[:10](10) || digest(32) || zeros(8) || BE16(counter)` = **116 bytes**.
  2. `PIN-R4-net-node` (`src/crypto/shrincs.cpp:144-153`, blob `74d6838f`) initializes `m_seeded` with `pk_seed || zeros(48)` (64 bytes), writes 10 bytes of packed `ADRS`, 32 bytes of `digest`, and `tail[10]{}` with `WriteBE16(tail + 8, counter)` (8 zero bytes + 2-byte big-endian counter) = **116 bytes**, matching `impl/shrincs.py:495` byte-for-byte (`184dbd4142e87db7695a17ba4ac7b979` on `PK16`, `leaf=(254, 1)`, `sha256(MSG)`, `counter=42`).
  3. `PIN-R4-libshrincs` (`e33b4a62`, `src/wots.c:24,62-75`, blob `d0db3c28`) still uses `GRIND_PAD = 4` (**112 bytes**, yielding `bbd9d806be6daa5760835ccd8c70b08f` on the same input), diverging from `impl/shrincs.py:495` and `src/crypto/shrincs.cpp:144-153` (already recorded in `FND-047663` and `FND-037800`); the open author PR pinned at `PIN-R4-libshrincs-hgrind` (`db679c57`, `src/wots.c` blob `8d81ad3e`) updates `GRIND_PAD` to `8` (116 bytes), restoring byte-for-byte parity.
