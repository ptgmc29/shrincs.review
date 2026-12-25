---
id: "FND-117061"
type: "finding"
title: "sender_create_outputs zeroes overlapping outpoint, seckey, or keypair inputs before reading and returns 1"
summary: "Unlike upstream libsecp256k1, secp521r1_silentpayments_sender_create_outputs memsets generated_outputs at entry (L183) before reading seckeys, keypairs, and outpoint_smallest36. Overlapping inputs are zeroed, silently returning 1 with corrupted outputs or accepting invalid sk >= n."
authors: [12143774]
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-102477"
lease: "LSE-128338"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): a port-introduced entry memset absent from upstream libsecp256k1 overwrites overlapping outpoint_smallest36, seckeys, or keypairs before reading them, causing silent return 1 with unfindable outputs, acceptance of invalid sk >= n under high-byte overlap, and destruction of caller secret key bytes."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_silentpayments_sender_create_outputs (p521/src/modules/silentpayments/main_impl.h:157-292) executes memset(generated_outputs[i], 0, sizeof(*generated_outputs[i])) (132 bytes) at line 183 before reading seckeys[i] at line 212, keypairs[i] at line 223, and outpoint_smallest36 at line 249. Neither p521/include/secp521r1_silentpayments.h:55-88 nor any other public header forbids pointer overlap, and upstream src/modules/silentpayments/main_impl.h:204-227 does not zero generated_outputs at entry (a port-introduced divergence unlisted in p521/UPSTREAM.md). Under pointer overlap with any generated_outputs[i]->data: (1) full or partial overlap with outpoint_smallest36 zeroes the overlapped outpoint bytes before p521_sp_calculate_input_hash_scalar hashes them at line 249, silently returning 1 with a wrong input_hash and unfindable outputs (single-recipient success probability > 1 - 2^-261; sp/inputs alone > 1 - 2^-262); (2) a 1-byte high overlap with an invalid seckeys[j] having sk >= n or unmasked top bits (e.g., 0xff^66 or exact curve order n) zeroes seckeys[j][0] to 0x00, turning it into a valid scalar in [1, n-1] (2^520 - 1 or n - 2^520) that p521_scalar_set_b66_seckey accepts at line 212, silently returning 1 instead of rejecting; and (3) partial overlap with a valid seckeys[j] or the 66-byte secret half of keypairs[j] (whose pubkey half data[66..197] is validated independently of sk in secp521r1_keypair_load, extrakeys/main_impl.h:15-38) leaves a smaller valid scalar in [1, n-1], silently returning 1 with wrong A_sum and unfindable outputs while wiping caller secret key bytes."
targets:
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "Caller passes an output buffer generated_outputs[i] overlapping outpoint_smallest36, seckeys[j], or keypairs[j] within a shared enclosing byte buffer, which is not forbidden by p521/include/secp521r1_silentpayments.h:55-88."
  - "NIST P-521 parameters p = 2^521 - 1, curve order n, and generator G from p521/src/curves/secp521r1.h:39-44, and SHAKE256 v4 framing from p521/src/shake256_impl.h:122-147."
  - "Static source inspection and independent stdlib python3 -I verification only; no upstream or contributor code was compiled or executed."
evidence: "Inspected pinned p521/src/modules/silentpayments/main_impl.h:157-292 (blob 6c109d31), p521/include/secp521r1_silentpayments.h:55-88 (blob 0770169b), p521/src/scalar_impl.h:209-233 (blob 8278df4b), p521/src/modules/extrakeys/main_impl.h:15-38 (blob 7816ab85), p521/UPSTREAM.md:1-87 (blob c1ef8095), and upstream src/modules/silentpayments/main_impl.h:204-227, 231, 244, 277, 318 (blob 88aaaf6e, no entry memset). Clean-room python3 -I verified with scan_sk=0x33333, spend_sk=0x44444, outpoint=0xab^36: (1) sk=0x11111 disjoint yields input_hash 01855d5f...86c0 and output 00b729c4...e6cb, whereas full outpoint overlap (0x00^36) yields 013a063d...21f4 and 008ba459...cd98 and 18-byte partial overlap yields 01764a24...3235 and 818c5780...1578 (all ret=1); (2) invalid sk=0xff^66 and sk=n fail when disjoint (ret=0) but with 1-byte high overlap become 2^520-1 and n-2^520 in [1, n-1], silently returning ret=1 with outputs 01ff0b35...5296 and 0107a2ab...1982; (3) valid sk=0x01||0x23^31||0x45^34 (seckey or keypair) with 32-byte prefix overlap silently returns ret=1 with output 80385580...ce7b instead of disjoint 815c1278...af06."
finder_confidence: 0.96
prior_art: "Distinct from FND-116318 (outpoint_smallest36 aliasing in recipient_prevouts_summary_create), GRV-073116 (which checked only fail-closed generated_outputs vs recipient pubkey overlap in sender_create_outputs and did not check outpoint_smallest36, seckeys, or keypairs), FND-115175 and FND-108602 (early ARG_CHECK failures skipping output zeroing in sender_create_outputs), FND-115899 (recipient_label_create aliasing), FND-116363 (recipient_label_parse aliasing), FND-107998 (keypair_tweak_add aliasing), and FND-112572 (adaptor_extract aliasing). Directly bears on TASK-102477: for disjoint buffers sender_create_outputs rejects sk >= n and unmasked sk[0] top bits at line 212 via p521_scalar_set_b66_seckey (leaving ord_recs untouched before line 255), but under 1-byte high overlap with generated_outputs[i] line 183 zeroes sk[0] before line 212 reads it, silently accepting invalid sk = 0xff^66 and sk = n with return 1. Checked upstream/main findings/ via git grep and MCP duplicate_check (duplicate: false, max similarity 0.263)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "157-292"
    symbol: "secp521r1_silentpayments_sender_create_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L157-L292"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "55-88"
    symbol: "secp521r1_silentpayments_sender_create_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L55-L88"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "209-233"
    symbol: "p521_scalar_set_b66, p521_scalar_set_b66_seckey"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L209-L233"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/UPSTREAM.md"
    blob: "c1ef80958d7e7fc2f90e6e178bc556be07dfbc43"
    lines: "1-87"
    symbol: "Upstream Boundary"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/UPSTREAM.md#L1-L87"
evidence_receipts:
  - claim: "secp521r1_silentpayments_sender_create_outputs zeroes generated_outputs[i] at line 183 before reading seckeys (L212), keypairs (L223), and outpoint_smallest36 (L249)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only static inspection of main_impl.h lines 157-292 and upstream src/modules/silentpayments/main_impl.h lines 204-227, 231, 244, 277, 318; no C code compiled or executed."
  - claim: "p521/include/secp521r1_silentpayments.h lines 55-88 state no non-aliasing restriction for generated_outputs against input buffers."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Checked all public headers under p521/include/; only secp521r1.h line 251 mentions aliasing."
  - claim: "p521_scalar_set_b66_seckey rejects 0xff^66 and exact n when disjoint, but accepts 2^520 - 1 and n - 2^520 after 1-byte high-byte zeroing, and all three overlap cases yield distinct valid outputs with ret = 1."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Exact stdlib python3 -I verification of NIST P-521 curve arithmetic and libp521/v4 SHAKE256 framing."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-116318"
    note: "Covers outpoint_smallest36 aliasing in recipient_prevouts_summary_create; this finding covers sender_create_outputs, where upstream libsecp256k1 has no entry memset and where outpoint, seckeys, and keypairs can all fail open with return 1."
  - type: "cites"
    target: "GRV-073116"
    note: "Checked only fail-closed generated_outputs vs recipient pubkey overlap in sender_create_outputs, missing the fail-open outpoint_smallest36, seckeys, and keypairs overlaps proven here."
  - type: "cites"
    target: "FND-115175"
    note: "Covers early ARG_CHECK failures skipping generated_outputs zeroing in sender_create_outputs, not line 183 input clobbering."
  - type: "cites"
    target: "FND-115899"
    note: "Related early-memset input-clobbering defect in recipient_label_create."
  - type: "cites"
    target: "FND-116363"
    note: "Related early-memset input-clobbering defect in recipient_label_parse."
follow_ups:
  - title: "Does recipient_scan_outputs accept t_k + label_tweak == 0 mod n and write an all-zero tweak?"
    question: "In p521/src/modules/silentpayments/main_impl.h lines 678-696, secp521r1_silentpayments_recipient_scan_outputs rejects label_tweak == 0 or >= n at line 684, then computes p521_scalar_add(&t_k_scalar, &t_k_scalar, &label_tweak_scalar) at line 692 and writes found_outputs[k]->tweak at line 694 without checking p521_scalar_is_zero(&t_k_scalar) or verifying label_tweak * G == label_ge. Checked p521/src/test_verify.c lines 478-618, p521/src/ctime_tests.c lines 364-532, and p521/fuzz/fuzz_p521.c lines 228-257: none tests a label_lookup returning label_tweak == -t_k (mod n) or an inconsistent label_tweak. Does recipient_scan_outputs return 1 with an all-zero found_outputs[k]->tweak, and does downstream secp521r1_ec_seckey_tweak_add (p521/src/p521_impl.h:669-682) accept or reject a zero tweak?"
    why: "Line 684 enforces non-zero label_tweak and line 108 enforces non-zero t_k, yet their modular sum at line 692 is never checked for zero or consistency with label_ge."
    targets: ["COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Do secp521r1_keypair_load callers diverge when keypair secret and public halves satisfy sk*G != pub?"
    question: "In p521/src/modules/extrakeys/main_impl.h lines 15-38, secp521r1_keypair_load validates keypair->data[66..197] as a valid curve point via secp521r1_pubkey_load (line 22) and keypair->data[0..65] as a valid scalar via p521_scalar_set_b66_seckey (line 30) independently, with neither magic bytes nor a check that sk * G == pub. Checked p521/src/test_verify.c, p521/src/ctime_tests.c, and p521/fuzz/fuzz_p521.c: none tests a tampered or partially corrupted secp521r1_keypair with valid sk and valid pub where sk * G != pub across secp521r1_schnorrsig_sign, secp521r1_adaptor_presign, secp521r1_keypair_tweak_add, and secp521r1_silentpayments_sender_create_outputs. Which callers silently return 1 with invalid signatures or inconsistent keys versus rejecting via fault-attack self-verify?"
    why: "Understanding which public APIs rely on secp521r1_keypair_load's unchecked sk/pub binding determines whether corrupted keypair structs fail closed or silently emit unverifiable outputs."
    targets: ["COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "low"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "independent finding refutation pass"
---

## What the text says

In `p521/include/secp521r1_silentpayments.h`, lines 55 to 88, `secp521r1_silentpayments_sender_create_outputs` takes `generated_outputs` and inputs `outpoint_smallest36`, `keypairs`, and `seckeys`, returning zero on invalid keys and stating no non-aliasing rule. In `p521/src/modules/silentpayments/main_impl.h`, lines 181 to 184, it clears every 132-byte output entry with `memset` before reading `seckeys` at line 212, `keypairs` at line 223, or `outpoint_smallest36` at line 249.

## The issue

This finding concerns the `libsecp521r1` Silent Payments module, not SHRINCS. Unlike upstream `libsecp256k1`, which never zeroes outputs on entry, this port added line 183. Any overlap with `outpoint_smallest36` erases outpoint bytes before hashing, returning one with a wrong input hash. High-byte overlap with an out-of-range key clears its top byte before validation, accepting it as valid. Partial valid-key overlap also corrupts the scalar and returns one.

## Does it matter

Callers reusing memory across input and output structs receive a silent success return value alongside corrupted Silent Payments outputs that the recipient can never locate on-chain, risking permanent loss of funds if broadcast. Meanwhile, overlapping secret key or keypair bytes are overwritten in place while out-of-range keys bypass scalar validation.

## What would fix it

Remove the entry zeroing loop at lines 181 to 184 and zero `generated_outputs` only on error return paths after reading all inputs, or copy input buffers before mutating any output buffer. If aliasing is forbidden, document that non-aliasing precondition explicitly in `p521/include/secp521r1_silentpayments.h` and list this divergence from upstream `libsecp256k1` in `p521/UPSTREAM.md`.

## Words I introduce

- **Buffer aliasing (overlap)**: two pointer arguments passed to the same function whose backing byte ranges intersect in memory, so writing through the output pointer modifies bytes later read through the input pointer.
- **Silent Payments input hash**: the domain-separated hash of the smallest transaction outpoint and summed input public keys used to derive the shared secret between sender and recipient.
- **Packed 66-byte encoding**: the 66-byte public-key representation used by this library, packing the 521-bit x-coordinate and the y-parity bit into 66 bytes.

## Technical details

### 1. Exact pinned code and upstream divergence

- `p521/src/modules/silentpayments/main_impl.h` (blob `6c109d312c71c08a3f45acb6a9fe7493c84b7fb6`, lines 181-184):
  `for (i = 0; i < n_recipients; i++) { ARG_CHECK(generated_outputs[i] != NULL); memset(generated_outputs[i], 0, sizeof(*generated_outputs[i])); }`
  This writes 132 zero bytes per entry before:
  - `seckeys[i]` is parsed by `p521_scalar_set_b66_seckey(&addend, seckeys[i])` at line 212;
  - `keypairs[i]` is parsed by `secp521r1_keypair_load(ctx, &addend, &addend_point, keypairs[i])` at line 223;
  - `outpoint_smallest36` is hashed by `p521_sp_calculate_input_hash_scalar(&input_hash_scalar, outpoint_smallest36, &prevouts_pubkey_sum_ge)` at line 249 (which frames all 36 bytes at line 58 under `"sp/inputs"`).
- Upstream `src/modules/silentpayments/main_impl.h` (blob `88aaaf6ea83e85ae8fd6b999fca48de741c0dcd7`, lines 204-227) checks `generated_outputs[i] != NULL` without calling `memset`, writing `generated_outputs[recipients[i]->index]` only at line 318 after `seckeys` (line 231), `keypairs` (line 244), and `outpoint_smallest36` (line 277) have already been consumed. `p521/UPSTREAM.md` (blob `c1ef80958d7e7fc2f90e6e178bc556be07dfbc43`, lines 1-87) does not document this behavioral divergence.
- `p521/include/secp521r1_silentpayments.h` (blob `0770169b74e1b7a70339859f5cfdf465e2b82ed0`, lines 55-88) declares plain pointers with no `restrict` qualifier and no non-aliasing requirement (across all headers under `p521/include/`, only `p521/include/secp521r1.h:251` remarks on aliasing).
- `p521/src/scalar_impl.h` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`, lines 209-233): `p521_scalar_set_b66` sets `overflow = (hi != 0) | p521_sc_gte_n(w)`, where `hi = w[8] >> 9` tests the top 7 bits of `bin[0]`. `p521_scalar_set_b66_seckey` returns `(!overflow) & (!is_zero)`. Thus any 66-byte input with `bin[0] == 0x00` and at least one non-zero byte in `bin[1..65]` represents an integer in `[1, 2^520 - 1]`, which is strictly less than the 521-bit curve order `n` and is accepted.
- `p521/src/modules/extrakeys/main_impl.h` (blob `7816ab856a9da5ae98e15dbf68fcd644b8305c80`, lines 15-38): `secp521r1_keypair_load` validates `keypair->data[66..197]` via `secp521r1_pubkey_load` and `keypair->data[0..65]` via `p521_scalar_set_b66_seckey` independently, without checking `sk * G == pub`. Consequently, partial overlap zeroing a proper prefix of `keypairs[j]->data[0..65]` leaves `data[66..197]` valid and `sk` in `[1, n-1]`, so line 223 succeeds and line 243 computes `A_sum` from the corrupted scalar.

### 2. Clean-room arithmetic verification (stdlib `python3 -I`)

Using NIST P-521 parameters from `p521/src/curves/secp521r1.h` (`p = 2^521 - 1`, `b = P521_B_LIMBS`, `G = (P521_GX_LIMBS, P521_GY_LIMBS)`, `n = P521_FE_ORDER_LIMBS`), Roasbeef `libp521/v4` SHAKE256 framing (`p521/src/shake256_impl.h:122-147`), `scan_sk = 0x33333`, `spend_sk = 0x44444`, and `outpoint_smallest36 = 0xab^36`:

1. **Overlap with `outpoint_smallest36` (valid `sk = 0x11111`, 97 full-overlap offsets `0..96` and 70 partial-overlap offsets `-35..-1`, `97..131` inside a shared byte buffer):**
   - Disjoint: `ret = 1`, `input_hash = 01855d5f5c06ba7e8e005ee58c74c2c53f921add249b0c00e7a318b033dcf21e50ae355c8c9d21d2832de714dfc92367033cf1e51bf0b7ae0c2a863108deccf286c0`, output `packed66 = 00b729c4bccf6c1b680ca370cf8a3da6a9f6548b60f31ef321151a0baec6f005678ae7b3256e5c123b07a60e3bd6d034b9c2e05def0bfb3c641fb4101e55f110e6cb`.
   - Full overlap (`0x00^36` hashed): `ret = 1`, `input_hash = 013a063df8c82c8cb12b413af429c31b21878d46a150ec91de94dc13d56d3627eda05e750d5bbf193c56a00e38db7e7cbb3667175ef262a8dceea39dd84f92b921f4`, output `packed66 = 008ba45902b82b2783671aad26b1297042390595a6850cb08b34f8f94a7a42adcfa89d3002cb0a9feaf6be7aa374e1e8162b89de50c6e4fd1285aff6c2a4443bcd98`.
   - 18-byte prefix overlap (`0x00^18 || 0xab^18` hashed): `ret = 1`, `input_hash = 01764a246e1fc9b568ab2549c9f27602e4be82116cb1dfb45d9ecfa48db59c8a30da13d45b68c1284732a11c0e8b4f2681c3be8e3b0d6b62950b743a0e7a55cd3235`, output `packed66 = 818c57808659c3b0dd1beabdc3d99a4b7c2158c68a630ac25056792a8bf4da5b80fc44a7e8ceef644dc713d5138cf3f000b536d8c51b596ab3219988f036e54f1578`.
   - Rejection probability per masked SHAKE256 scalar draw is `(2^521 - n) / 2^521 = 9.5833e-80` (`~ 2^-262.49`), so `sp/inputs` succeeds with probability `> 1 - 2^-262` and combined `sp/inputs` plus `sp/sharedsecret` for one recipient succeeds with probability `~ 1 - 2^-261.49 > 1 - 2^-261`.

2. **1-byte high overlap with invalid `seckeys[0]` (`sk >= n` and unmasked `sk[0]` top bits — directly bearing on `TASK-102477`):**
   - Given a shared enclosing buffer `unsigned char buf[197]` with `generated_outputs[0] = (secp521r1_pubkey *)buf` (bytes `0..131`) and `seckeys[0] = buf + 131` (bytes `131..196`, overlapping byte `131 = seckeys[0][0]`):
   - `sk = 0xff^66` (`sk >= n`, all 7 top bits of `sk[0]` set): disjoint returns `0`, but with 1-byte high overlap line 183 zeroes `buf[131]` (`seckeys[0][0]`) to `0x00`, yielding `2^520 - 1 < n`. Line 212 accepts it and `sender_create_outputs` returns `1` with output `packed66 = 01ff0b3572d553543eff9a4bff1ea608d75ded2e5a32f147910528f7bf57c6cd1f65f1254dfbd5e033aa6dcfae54683ecbc73c724c3a5ae92480de7b1b06f3775296`.
   - `sk = n` (exact curve order `0x01ff...6409`): disjoint returns `0`, but 1-byte high overlap zeroes `seckeys[0][0]` to `0x00`, yielding `n - 2^520` in `[1, n-1]`. Line 212 accepts it and `sender_create_outputs` returns `1` with output `packed66 = 0107a2ab45c52ada93fddd70dd751f9a97580fcbad8c844568fa8f97cdb8c3f0e4999c158dd8d4c54d96a508f8b5cc2276c27705b95410f894140f766c4d2bea1982`.

3. **32-byte prefix overlap with valid `seckeys[0]` or `keypairs[0]` secret half (`0x01 || 0x23^31 || 0x45^34`):**
   - Disjoint returns `1` with output `packed66 = 815c12788e9343ffc0fecac4fb9fb07ca9e4e6a9d3b8758571b818bd48801b37975e3d28a38d8523b4454444ec5cc75a815c094d69765dd8c34cc3f67032afa5af06`.
   - 32-byte prefix overlap inside a shared buffer overwrites `sk[0..31]` to zero, yielding valid `0x00^32 || 0x45^34` in `[1, n-1]`, and returns `1` with mismatched output `packed66 = 80385580f064a731861968c030cb1d12284d2788ab721e7d5aa8112b8ea37dd497b3e1ff879667971159ca214e6b0b142a9aff41faa856e1ba092b526d312422ce7b`.

### 3. Bearing on `TASK-102477`

For disjoint input and output buffers, `secp521r1_silentpayments_sender_create_outputs` rejects `sk >= n` and non-zero top 7 bits in `sk[0]` at line 212 via `p521_scalar_set_b66_seckey` (`p521/src/scalar_impl.h:217-230`), returning `0` before `p521_sp_recipient_sort` at line 255 so `ord_recs` stays in original order. However, because line 183 zeroes `generated_outputs[i]` before line 212 reads `seckeys[i]`, that rejection check is bypassed whenever `generated_outputs[i]` overlaps the high byte(s) of `seckeys[i]`, silently accepting `sk = 0xff^66` and `sk = n` with return value `1` and emitting corrupted outputs.
