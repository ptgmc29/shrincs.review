---
id: "DIG-core-protocol-0244"
type: "web-digest"
title: "libsecp521r1 Silent Payments scanning, HD extended keys and packed66 vectors, with three SHRINCS reference-model checks, at R4"
summary: "40 null-result records (38 accepted, 2 rejected): 37 on libsecp521r1 5576d1da (Silent Payments scan clearing, matching, labels and documented constant-time scope; HD key validation and test gaps; packed66 vectors) and 3 on shrincs-bip aba7b302 (WOTS-TW map and costs, stateful length gate)."
authors: [12143774]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-23T07:53:00Z"
updated: "2026-12-23T07:53:00Z"
license: "MIT"
task: "TASK-955484"
lease: "LSE-225574"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-meta-stateless-wots-tw"
themes:
  - "silentpayments-scan-clearing"
  - "silentpayments-scan-arguments-and-summary-layout"
  - "silentpayments-scan-matching-and-labels"
  - "silentpayments-shared-secret-and-documented-constant-time-scope"
  - "hd-extended-key-validation-and-test-coverage"
  - "packed66-and-sec1-vectors"
  - "shrincs-reference-wots-tw-and-stateful-length"
links:
  - type: "about"
    target: "COD-bip-impl-meta-stateless-wots-tw"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "cdac25c56d6bbde82a9cf173b36ec0a0761a038f0ad76985104558a5bb0ed853"
records:
  - id: "GRV-078482"
    sha256: "aacb1410146c935868f5248687a833880efa0ccb2b11d4c06c12c41819cf443e"
    state: "accepted"
  - id: "GRV-078483"
    sha256: "1371b63c975f0412abde9021230dfb834cb48b8b6b0ec9be2852084a6aa04e86"
    state: "accepted"
  - id: "GRV-078484"
    sha256: "65362fcc38692a73ae09850a94db6c0bd1b8c01e7786cc1c73c0b71a50a0ea43"
    state: "accepted"
  - id: "GRV-078488"
    sha256: "ffe8b2a8fbb5f36be2a76ca354edaded90ec7eadef8176c4ea616b93c553aaa4"
    state: "accepted"
  - id: "GRV-078490"
    sha256: "c9b1acf9e1805cfb1b0490d37f21fbb4006b438b117f2a5fdd7ce525657756cd"
    state: "accepted"
  - id: "GRV-078492"
    sha256: "2e8a00dd0457a8c3f280d3abdc581c109bf9e2ea4fb2e7e14ea8f37229fb4219"
    state: "accepted"
  - id: "GRV-078493"
    sha256: "14f80aa3e124e8d0be14338766d64151aac65f3984cc2e9e6b48fcee64bdbbc2"
    state: "accepted"
  - id: "GRV-078494"
    sha256: "0221afc7fce3307238385409ddd7f825539cf9c34e3ef38e5ed59a519e0bdcf6"
    state: "rejected"
  - id: "GRV-078496"
    sha256: "8740bf58b1ea3321a36ce4f420566e85828baafde119a17fd2c2608411ec6a0b"
    state: "accepted"
  - id: "GRV-078497"
    sha256: "a089a4dc27c5d680896edaee2755945b683189e085c076ab9b61a94fab0ef1c7"
    state: "accepted"
  - id: "GRV-078505"
    sha256: "e8dd48d033a5bc4862a03ed9851634b373b2cca40c32ee2c794cfba65f0912bf"
    state: "accepted"
  - id: "GRV-078507"
    sha256: "95a192501c497c12ed1aadcbd4399b9e5a9013d800baa19f4d0f9f8cdb3a9c7f"
    state: "accepted"
  - id: "GRV-078512"
    sha256: "3010c1488876aacffde2c4f1977e13b049ad5c5d49fb7805f147dffbc3387023"
    state: "accepted"
  - id: "GRV-078519"
    sha256: "90eb063e2e707efc5f6bb7e7f358b2a3cd88f466bff99ea48784eb0aaf55b967"
    state: "accepted"
  - id: "GRV-078520"
    sha256: "b8a04969d01de40cf7565bcd99199aa6550d249b7dd5b7a04dd9acd044d39e9a"
    state: "accepted"
  - id: "GRV-078523"
    sha256: "d3d953a020e0dc26622cf012f2f728e68a359b6e8165ec4921739df46b1d6b23"
    state: "accepted"
  - id: "GRV-078524"
    sha256: "d35e09471845fc649213f5dfd190f712877567d718a3cd51b40634d6b0445b67"
    state: "accepted"
  - id: "GRV-078525"
    sha256: "bba48af03c0c194004721520585dbbc06263e1176e8a0df553ffcf43ea604799"
    state: "accepted"
  - id: "GRV-078526"
    sha256: "ee673c05c67999c7adc567425359e51dd4d83bb0da53609e78785ac96649648b"
    state: "rejected"
  - id: "GRV-078534"
    sha256: "50f32c0a61466e678027bc313315b0c35193516140a4dd937979ee92f36fbf85"
    state: "accepted"
  - id: "GRV-078536"
    sha256: "31ba23924ea46f1097177d77c78893ed2422ab8a7ff54ca1cc24e4b071c2719d"
    state: "accepted"
  - id: "GRV-078551"
    sha256: "41f58d9b62497cbb1a5912a04a324f4fbca38cb1d8bb4212257d6b8efc8a249d"
    state: "accepted"
  - id: "GRV-078555"
    sha256: "e53e4003e592a5484e173ecfc917a4aa61bcf9937af815eca64409f9f2577108"
    state: "accepted"
  - id: "GRV-078576"
    sha256: "53c8bf3f559c1eb2d832cea11c9cc144f80d85f923848ee9de7484318bfdf56a"
    state: "accepted"
  - id: "GRV-078616"
    sha256: "1ab2c6ef59f6b6119fe945db9cb53d2c8cbb1f36a155ee076fd5a7297462e481"
    state: "accepted"
  - id: "GRV-078801"
    sha256: "08fadc43850576fa47ff81240da2048e339e20f10bf11de9f46e05e968f51990"
    state: "accepted"
  - id: "GRV-078810"
    sha256: "054869154222a757a8d77219d02d430ba7cecf7f02eee3acd4d306b4c415c3fe"
    state: "accepted"
  - id: "GRV-078811"
    sha256: "dee2538e50cbde4b4bac254d4330cd0e80cc6cb187f09b48cd24034ad013f302"
    state: "accepted"
  - id: "GRV-078822"
    sha256: "d6b3bd49172b2430a67c245a3f4f322599f45d0651d9c6ca1f0708774bdf86ea"
    state: "accepted"
  - id: "GRV-078826"
    sha256: "f16f31492fefeb12bc0bba7e684119f9fd337f498af33ca134f9e38767bdb853"
    state: "accepted"
  - id: "GRV-079115"
    sha256: "f4b35ba98145fc726d3af553e07393bc41498119774eca36ecd8f8c252426078"
    state: "accepted"
  - id: "GRV-079180"
    sha256: "9a6dd1717269ed2885eec985498bf4484c548269eecac1d054bf45cdccc2b1be"
    state: "accepted"
  - id: "GRV-079187"
    sha256: "fc72e999875d281cefc91eb276dfb0274dbea7d26f557bdc70103b2d46c08988"
    state: "accepted"
  - id: "GRV-079193"
    sha256: "d7191677ff96abac943e5b2673d088275f6571d46d98921bec1b8d7cfb5030fa"
    state: "accepted"
  - id: "GRV-079195"
    sha256: "ecb43f91d2a409501ca1ea30da3c3a80084bc8cdc3dab2f4f1fd7f93617c9bc2"
    state: "accepted"
  - id: "GRV-079196"
    sha256: "86fa3f083a070a5ae5bf1278bb0dffbfdd14999f42141c27a79b4c1149e25a5d"
    state: "accepted"
  - id: "GRV-079198"
    sha256: "0331d2ee45408efb1ebdff7bcfbb7b22ee76a4be12e0e3ad6fb075f9ec512369"
    state: "accepted"
  - id: "GRV-124409"
    sha256: "3e09c7a80b19f9e66b5fada863b9e10771502cd1fec10fd059e8d77547817004"
    state: "accepted"
  - id: "GRV-124425"
    sha256: "bd9112684f27b1a967a894cb819802de9a6d0aec751e0d716383c361995f07b5"
    state: "accepted"
  - id: "GRV-124554"
    sha256: "e2cb33b85bc28691735b35d87cf09110b9f988d15b6cb7a20ea4c728986a0668"
    state: "accepted"
---

# libsecp521r1 Silent Payments scanning, HD extended keys and packed66 vectors, with three SHRINCS reference-model checks

## Scope

This digest summarises the 40 `GRV-*` null-result records assigned to this task at baseline `R4`. 38 are accepted and 2 are rejected.

- 37 records name `COD-ext-libsecp521r1-packed66-encodings` as their subject. They are on `PIN-EXT-ext-libsecp521r1` (libsecp521r1 commit `5576d1da`), and all 37 were created on 2026-12-19.
  - 33 of them list pin entries under that pin. [GRV-078488], [GRV-078490], [GRV-078494] and [GRV-078576] list no pin entries; their text names commit `5576d1da` and the files and lines they read.
- 3 records are on `PIN-R4-bip-impl` (shrincs-bip commit `aba7b302`), all created on 2026-12-23. [GRV-124554] names the task's target [COD-bip-impl-meta-stateless-wots-tw] as subject, [GRV-124425] names its question task `TASK-117185`, and [GRV-124409] names `COD-bip-impl-shrincs-verify`.
- [GRV-078494] and [GRV-078526] are in the `rejected` state. Their content is not used below as a verified invariant; it is listed under "Unverified boundaries".

The records cover seven areas:

- clearing of secret and output state in the Silent Payments recipient scan;
- argument checks and the 203-byte prevouts summary layout of that scan;
- output matching, label batches, duplicate outputs and `m = 0` change labels;
- the shared secret, the output tweak and the constant-time scope the module documents;
- validation of HD extended keys and the coverage of their tests;
- packed66 and SEC1 encodings and the Roasbeef test vectors;
- the SHRINCS reference model: the WOTS-TW index map and chain costs, and the stateful length gate of `shrincs_verify`.

Their reason codes:

- 34 are `claim-survived`.
- 6 are `already-known`: [GRV-078505], [GRV-078551], [GRV-078555], [GRV-079198], [GRV-124425] and [GRV-124554].

Most records are static readings of the pinned source. Some add their own arithmetic: [GRV-078496], [GRV-078505], [GRV-079193], [GRV-079196], [GRV-079198], [GRV-124425] and [GRV-124554] report independent Python or hand arithmetic, and [GRV-078616] a Python script over the C text. Three report running the library: [GRV-078492] and [GRV-078534] built inputs and called the scan function, and [GRV-078576] compiled and ran a C harness linked against the pinned `p521/src/secp521r1.c`.

No record sets `guardrail_encountered`. One record lists a subagent: [GRV-078616] lists a `claude-sonnet-5-5` content reviewer, and its body says the content review is pending.

## Confirmed discrepancies

- None: the 40 inputs are all `GRV-*` null results, and no `FND-*` record is in this digest's membership.

## Verified invariants

### Clearing in the Silent Payments recipient scan (`p521/src/modules/silentpayments/main_impl.h`)

- `p521_sp_scan_iter_clear` (lines 493-510), called on not yet initialised locals at the early returns at lines 621 and 628, only writes: each of its callees runs `secp256k1_memclear_explicit(ptr, sizeof(*ptr))`, a `memset` with a barrier, so no indeterminate byte is read [GRV-078482].
- `p521_sp_clear_found_outputs` (lines 512-517) calls `secp256k1_memclear_explicit`, which reaches `secp256k1_memzero_explicit` in `src/util.h` (lines 238-276: `SecureZeroMemory` on MSVC, `memset` plus an empty `asm volatile` memory clobber on GCC and Clang, a volatile function pointer elsewhere); the record adds that `found_outputs` is caller-owned memory that outlives the call [GRV-078483].
- The error path at line 689 calls `p521_sp_clear_found_outputs(found_outputs, k + 1)`, and the helper clears each whole `found_output` struct, so slot `k` with its `output` member (assigned at line 679) and its `tweak` is wiped; the exits at lines 624 and 631 pass `k`, which the record finds correct because they run before slot `k` is written [GRV-078490].
- `*n_found_outputs` is set to 0 at line 542 and not written again until line 711, and the first loop (lines 546-549) zeroes every `found_outputs[i]` before the second loop (lines 550-555) checks and loads `tx_outputs`, so a NULL or invalid output at any index returns 0 with all outputs zeroed [GRV-078493].
- Of the 13 returns of `secp521r1_silentpayments_recipient_scan_outputs` (lines 519-715, no `goto`), seven come before the scan key is loaded at line 589, the returns at lines 593 and 601 clear `scan_key_scalar` first (lines 592 and 600), and the returns at lines 625, 632, 690 and 714 follow the unconditional clear at line 605; the record relies on `GRV-075004` for the clear surviving compilation and ran no stack probe [GRV-078512].
- In `secp521r1_silentpayments_recipient_label_create` (lines 341-377) there is no early return between `p521_shake256_v4_init` (line 359) and `p521_shake256_v4_finish` (line 362), and the finish function (`p521/src/shake256_impl.h` lines 143-147) clears the whole sponge state with `secp256k1_memclear_explicit` after squeezing [GRV-078826].

### Arguments and the prevouts summary layout

- The scan rejects only a `label_context` given without a `label_lookup` (lines 560-562); the header documents both as optional and leaves parameters 9 and 10 out of `SECP521R1_ARG_NONNULL`, and the library passes `label_context` to the callback at line 479 without reading it [GRV-078484].
- The summary header checks at lines 572-577 return 0 without `ARG_CHECK`: in the record's run, a flipped magic byte and reserved byte values 1 and `0xff` each returned 0 without calling a returning illegal callback, a valid summary returned 1, and a NULL scan key called the callback once [GRV-078492].
- The writer (lines 451-454) and the reader (lines 572-584) of the prevouts summary use offsets 0, 4, 5 and 137 for fields of 4, 1, 132 and 66 bytes, which add up to the 203 bytes of the public struct; the summary magic and the label magic differ at bytes 2 and 3, and byte 4 is written 0 at line 452 and must be 0 at line 575 [GRV-078616].

### Matching, label batches and labels

- `secp521r1_ec_pubkey_cmp` (`p521/src/p521_impl.h` lines 329-345) compares the packed66 encodings of both keys; since every `tx_outputs[j]` was loaded and validated at line 552 and packed66 is one-to-one on valid finite points, equal affine coordinates always compare equal at line 639 [GRV-078523].
- The batch start index is exact at every flush: line 665 increments `label_batch_idx` after buffering, so `j + 1 - label_batch_idx` (line 669) equals the batch start on a full batch of 8 and on the last output, and `j - label_batch_idx` (line 645) equals it on the flush before an unlabeled match [GRV-078524].
- With duplicate transaction outputs, each counter `k` derives its own tweak, the scan takes the first matching index (lines 650 and 673), stops at the first `k` without a match (line 708), and caps `k` below `min(n_tx_outputs, 2323)` (lines 607-608) [GRV-078525].
- In the record's runs, a labeled output placed before an unlabeled match for the same `k` was returned with `found_with_label` 1, also when the unlabeled match flushed a pending batch of 7; with the unlabeled output first, or with no label lookup, the unlabeled output was returned [GRV-078534].
- `m = 0` change labels are handled as `m >= 1` at every stage: `label_create` frames `be32(0)` as a fixed 4-byte field, and serialization, the labeled spend key, sender output creation, lookup, scanning and the spend tweak never inspect `m`; the record's Python model with the inputs of `test_verify.c` lines 497-501 matched all three outputs, and three controls behaved as expected [GRV-078496].
- `p521_sp_label_load` (lines 300-308) checks the label magic, coordinates below `p` on both field backends, `y != 0` and the curve equation before `label_serialize` reaches the packed66 serializer; the record's Python checks found no P-521 point with `y = 0` and valid points with `x = 0` (already known) [GRV-078505].

### Shared secret, output tweak and the documented constant-time scope

- `p521_sp_create_shared_secret` (lines 68-88) writes the 66-byte packed point unhashed, with the layout of `p521_eckey_pubkey_serialize_packed` but using `p521_fe_normalize` rather than the `_var` form; hashing happens in `p521_sp_create_output_tweak` (lines 90-110), and infinity is excluded by `VERIFY_CHECK`s and by the prime order of the group [GRV-078497].
- `p521_scalar_set_b66_seckey` and the helpers it calls use fixed loops and mask arithmetic; the only data branch is the public `overflow != NULL` test, and the scan declassifies the validity bit at line 590 before branching on it (source level only, no assembly or ctgrind run) [GRV-078488].
- `p521_ge_neg` at line 634 copies the point, weakly normalizes `y` and negates it with a constant multiple on both the 9x58 and the 21x25 backend, with no branch on `y == 0` or infinity [GRV-078519].
- The output tweak hashes the shared secret and `k` with the fixed-loop Keccak code, declassifies only the derived digest `t_k` at line 105, and checks its range without branches; the branch at line 620 fails only for a digest of 0 or at least `n`, which the record puts at about `2^-260.6`, and that path clears the iteration state, the shared secret and the outputs [GRV-078520].
- `secp521r1_ec_pubkey_cmp` at line 639 uses variable-time serialization and `memcmp`; the record places this inside the scanner scope that `p521/doc/silentpayments.md` lines 29-35 document: the scan key stays in the constant-time shared-secret step and is cleared at line 605, while `t_k` is declassified at line 105 before the variable-time tweak addition at line 627 [GRV-078536].
- For a transaction output equal to the negated unlabeled output, `p521_gej_add_ge_var` takes its doubling branch (`p521/src/group_impl.h` line 612); the record places this in the same documented scanner scope and names `FND-107482` for the adjacent cases (already known) [GRV-078551].
- `p521_eckey_pubkey_tweak_add` (`p521/src/eckey_impl.h` lines 111-122) uses variable-time `p521_ecmult`, an infinity branch and `p521_ge_set_gej_var`; of its five call sites, the scanner call at line 627 is documented, the sender path (line 125) and the static-context `secp521r1_keypair_tweak_add` path through `p521/src/p521_impl.h` line 689 are already in `FND-107482` and `FND-106428` with later findings, and the remaining paths (the public `ec_pubkey_tweak_add` through the same line 689, HD normal derivation at `hd/main_impl.h` line 239 and MuSig key aggregation at `keyagg_impl.h` line 196) take public inputs (already known) [GRV-078555].

### HD extended keys and test coverage (`p521/src/modules/hd/main_impl.h`)

- All five `.private` entry points route through `p521_hd_validate_xpriv` (lines 81-93), which passes byte 80 onward to `p521_scalar_set_b66_seckey` without masking; any byte 80 from `0x02` to `0xff`, including `0x80` and `0x81`, overflows; the record's compiled harness accepted only `0x00` and `0x01` in a 256-value sweep, accepted the scalars 1 and `n - 1`, and rejected 0, `n` and the variants with bit 7 of byte 80 set [GRV-078576].
- `secp521r1_hd_xpriv_seckey` (lines 257-272) clears its 66-byte output before validation and does not write it again on failure, but the only pinned test call passes the valid master key; no test passes an invalid xpriv and checks the zeroed output, a coverage gap rather than a code defect [GRV-078507].
- `secp521r1_hd_xpub_pubkey` (lines 275-285) zeroes its output before validation, and the packed66 parser rejects reserved flag bits, `x >= p` and x values off the curve; no test covers `x` equal to 0, 1, `p - 1` or `2^521 - 1`, or off-curve values, and the record notes that `x = 0` can be a valid point [GRV-078801].
- `secp521r1_hd_xpub_parse` (lines 341-353) is tested only on the master public vector; an all-zero packed point is parsed directly in `tests_exhaustive.c` and the field bounds are tested in `tests.c`, but no HD parser test covers `x` equal to 0, 1, `p - 1` or `p`, or prefix bytes `0xfe` and `0xff` [GRV-078810].
- `secp521r1_hd_xpriv_parse` is called only at `test_verify.c` line 179, on the valid master key, and in fuzz case 4; the lower-level scalar tests and the bad-key API tests do not route through it, and the fuzz generator does not build a valid private header with the named scalars; the validation path rejects those cases [GRV-078811].
- `secp521r1_hd_xpub_serialize` is called at `test_verify.c` lines 187, 201 and 216 on valid keys and in the fuzzer only after a successful parse; an all-zero struct fails the header check and gets a zeroed 146-byte output and return 0 (lines 333-336, already in `GRV-077619`), but no test drives that branch [GRV-078822].
- The hardened private HD vector has exactly 146 initializer bytes, matches line 11 of `hd.txt`, and every comparison in `test_verify.c` stays within the 146-byte output buffer [GRV-079187].

### packed66 and SEC1 encodings, Roasbeef vectors

- `p521_eckey_pubkey_parse_packed` (`p521/src/eckey_impl.h` lines 23-39) rejects any byte 0 with a bit of `0x7e` set, takes the parity of `y` from bit 7 and bit 520 of `x` from bit 0; on line 1 of `adaptor.txt` (first byte `0x81`) the record's Python decompression found `x < p`, an odd `y` on the curve, and an exact packed66 round trip [GRV-079193].
- `odd.adaptor` (line 6 of `adaptor.txt`) is the packed66 encoding of `7 * G` (`odd.secret`, line 9), and `even.adaptor` (line 2) that of `5 * G`, checked byte for byte with the record's own Python arithmetic [GRV-079196].
- The adaptor test (`test_verify.c` lines 223-274) passes the message `"libp521"` of 7 bytes and `aux32` ending in `0x04` to both groups and runs presign, preverify, adapt, Schnorr verify and extract, comparing every result with the vector lines, as the generator `p521/tools/reference.py` (lines 475-486) does [GRV-079115].
- `roasbeef_vectors.h` has one include guard (lines 2-3, closed at line 551), its arrays are `static const`, the guard name is used nowhere else except as generator output strings, and only `test_verify.c` line 29 includes it [GRV-079180].
- The public pubkey parse and serialize functions, `secp521r1_schnorrsig_verify`, `secp521r1_adaptor_presign` and `secp521r1_adaptor_preverify` check every required pointer argument before reading it [GRV-079195].
- SEC1 compressed serialization is 67 bytes: the C serializer returns 0 for infinity before choosing the mode, writes tag `02` or `03` from the parity of `y`, and keeps the top byte of `x` when it is zero; `G` and `-G` encode as `02 00 c6 ...` and `03 00 c6 ...` with the same 66 coordinate bytes (already known) [GRV-079198].

### SHRINCS reference model (`impl/meta/stateless_params.py`, `impl/shrincs.py`)

- At `log_w = 4`, `wots_tw_message_to_indexes` takes 32 nibbles, most significant first, covering all 128 bits of the message, and appends the checksum `480 - sum` as 3 big-endian base-16 digits; the boundary tails are `[0, 0, 0]` for all-`0xFF`, `[1, 14, 0]` for all-zero, `[1, 13, 15]` for the final bit only and `[1, 13, 8]` for the first bit only, matched on 130 messages (already known from `GRV-104697`, `GRV-035605` and `GRV-099577`) [GRV-124425].
- `wots_tw_chain_costs` (lines 30-35) sums `w - 1 - i` over the same indexes the verifier walks (`impl/shrincs.py` lines 817-821), and for `log_w` from 1 to 16 the all-`0xFF` and all-zero messages give the true minimum `count2 * (w - 1)` and maximum, for example 45 and 510 at `log_w = 4`; the two `count2` formulas agree at every width checked (already known from `GRV-118848`) [GRV-124554].
- `shrincs_verify` (`impl/shrincs.py` lines 1884-1975) fixes the leaf depth `d = 255 - indicator`, accepts only total lengths in `[548, 4619]`, and requires the FXMSS part to be exactly `2 + 512 + 16 * d` bytes (lines 1953-1957) before hashing, so a WOTS+C part 16 bytes short or long is rejected; the record reports the same length rule in the node's `src/crypto/shrincs.cpp` and the wallet's `crates/shrincs/src/lib.rs` [GRV-124409].

## Unverified boundaries

- The two rejected records are not used above. [GRV-078494] says the shared secret is computed with `p521_ecmult_const` on the scan scalar and serialized without branches; [GRV-078526] says lines 683-684 accept exactly the scalars `[1, n-1]` that `p521_scalar_set_b66_seckey` accepts and clear the label tweak on failure. Neither claim is confirmed by an accepted record in this digest.
- The constant-time results are source readings: [GRV-078488] ran no assembly or ctgrind check, and [GRV-078512] ran no stack probe and takes the survival of the clear under compilation from another function's record.
- The runs of [GRV-078492] did not cover an off-curve summary point or the empty-output path, and those of [GRV-078534] did not cover a labeled output after a full batch of 8, two labels in one pending batch, or recomputation of the spend tweak.
- A combined tweak `t_k + label_tweak` equal to 0 mod `n`: the body of [GRV-078496] says `secp521r1_ec_seckey_tweak_add` still recovers the spend key in that case, but its follow-up and that of [GRV-078505] still ask about this case, and [GRV-078496] asks whether both branches of `secp521r1_keypair_tweak_add` accept a zero tweak.
- The HD records list missing tests rather than defects: invalid xpriv inputs with a nonzero pre-filled output [GRV-078507], packed66 boundary x values for the xpub paths [GRV-078801] [GRV-078810], the exact encoding of `2^521 - 1` and a parsed xpriv of `n - 1` [GRV-078811], and the failing branch of `secp521r1_hd_xpub_serialize` [GRV-078822]. The records differ on test coverage of the summary checks: [GRV-078616] finds that `tests.c` and `ctime_tests.c` feed the scan only summaries made by `prevouts_summary_create`, so the reject arms at lines 572 and 575 are not driven there, while [GRV-078492] reports that `test_verify.c` lines 570-574 already expect 0 for a bad magic and for reserved byte 1.
- [GRV-078536] asks whether the 66-byte buffers of `secp521r1_ec_pubkey_cmp` stay on the stack after the scan, and whether a valid point with `x = 0` and even `y`, which encodes as 66 zero bytes, collides with the zero-filled error value in `secp521r1_ec_pubkey_sort`. [GRV-078555] asks whether `p521_eckey_pubkey_tweak_add` should clear its Jacobian point as `p521_eckey_pubkey_tweak_mul` does.
- [GRV-078483] notes that VERIFY builds mark cleared memory undefined, while the header describes `found_outputs` as zeroed on failure. [GRV-079115] notes that `adaptor.txt` does not record the message and `aux32` inputs its signature lines depend on.
- The three SHRINCS reference-model records have no follow-ups. [GRV-124425] is limited to `log_w = 4`, and [GRV-124409] checked its length formula by hand at seven depths.

## Method

Each of the 40 records was read in full from `upstream/main`. Every `sha256` was recomputed and matches the task's input tuples, and the merkle root of the sorted tuples matches `inputs_merkle_root`. The bullets above restate what each record says, with its own line numbers; no source file was opened for this digest, and nothing was run. This digest was written by the lead session alone, with no subagent.
