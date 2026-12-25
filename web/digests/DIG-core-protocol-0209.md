---
id: "DIG-core-protocol-0209"
type: "web-digest"
title: "libsecp521r1 normalization, storage, magnitude bounds and 64-bit SafeGCD checks, field test and fuzz coverage, and reference FORS and WOTS chain checks (Shard 0209)"
summary: "Digest of 40 R4 core-protocol records: 29 accepted and one rejected null result on libsecp521r1 field and SafeGCD code, three accepted null results on the reference FORS and WOTS code, and seven informational libsecp521r1 findings, none accepted."
authors: [370062942]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  subagents:
    - model: "claude-opus-5-5"
      role: "independent reader"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
task: "TASK-946314"
lease: "LSE-209078"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-fors-pubkey-from-sig"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-bip-impl-slh-dsa"
  - "COD-bip-impl-r1-wots-tw"
themes:
  - "reference-fors-and-wots-chains"
  - "byte-parsing-and-conversion"
  - "storage-encoding-and-cmov"
  - "normalization-and-magnitude"
  - "mul-int-kernels-and-halving"
  - "field-test-and-fuzz-coverage"
  - "safegcd-signed62-and-bound-script"
links:
  - type: "about"
    target: "COD-bip-impl-fors-pubkey-from-sig"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-bip-impl-slh-dsa"
  - type: "about"
    target: "COD-bip-impl-r1-wots-tw"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "8ffb9e12e539b23a82fc74856b25d25af73754982c94f6b0cabd7d741e84dc51"
records:
  - id: "FND-179779"
    sha256: "94a2867bea59c0eda42f443a96c1f456686a2b51015b13df1e6e50a4c23ab0cd"
    state: "in-review"
    severity: "informational"
  - id: "FND-179782"
    sha256: "0a1188e85c2a9885db90e258d7c55328095cf62257d82b192a8a971af912b3db"
    state: "in-review"
    severity: "informational"
  - id: "FND-179789"
    sha256: "128ef3e05b8d9cb399b00d10a560f2d18acea9f865e4b2e0302d7c1b34f7b748"
    state: "escalated-review"
    severity: "informational"
  - id: "FND-179905"
    sha256: "3bc3ee8c4fa0a5545d1f094b2d3cf87dd89122faef4495762e047dbe3173d0c3"
    state: "in-review"
    severity: "informational"
  - id: "FND-180076"
    sha256: "4acbd6fb37715343db9c4a022030ef2541e2a1779d8603ffb02efef68475e3ed"
    state: "in-review"
    severity: "informational"
  - id: "FND-180199"
    sha256: "47c3abb95aa3377873d3f294db1782b800ece37f075ad98ce5ec5146646c8fb8"
    state: "in-review"
    severity: "informational"
  - id: "FND-180269"
    sha256: "7ed4787a8fbc4428db48133029d1d6cdcc14ee1a64bae39f0e24148c16369824"
    state: "in-review"
    severity: "informational"
  - id: "GRV-104804"
    sha256: "b8515136fb66e170cb87ecd8112e3e28a4a5ebe6121ca9097d9db4fa6ea0b7d3"
    state: "accepted"
  - id: "GRV-104805"
    sha256: "423f4205b601f069a796707722c0e58f7e3994a883873d61daf5e1ec9ade65d4"
    state: "accepted"
  - id: "GRV-104911"
    sha256: "7ef87ab5c3e8737e994a9a52c27477792c202b3c59813e54ee618d794a86902a"
    state: "accepted"
  - id: "GRV-104912"
    sha256: "8988ea28f4b5d345acdf3597e7093d23c5926ba77be4546751400e6753740ddf"
    state: "accepted"
  - id: "GRV-104913"
    sha256: "9e9e6441ccef7b245526004d4bba1d854362a0079515aae51785ca81736b6b5d"
    state: "accepted"
  - id: "GRV-104957"
    sha256: "c1bc78940f7b21959ba9a5765fb023df64cb425e758701a455f9fbac515799f5"
    state: "accepted"
  - id: "GRV-105032"
    sha256: "5cfb3c05365bd6b580caa17f95ce1695fa57568b999639f6e7253b79dd6540df"
    state: "accepted"
  - id: "GRV-105033"
    sha256: "74d92e7b2a415a56aa2de17a9d4258257b754c191b17d47b8149998f4f05cdc3"
    state: "accepted"
  - id: "GRV-105034"
    sha256: "fc2053649aaa9783e857ac9ababc1dc7881208e7df5f79992069dce62a34e7d5"
    state: "accepted"
  - id: "GRV-105035"
    sha256: "4fde82f34795fb3dec21f3639fe5b7c4efc0aedef1fb32b51b686377906cb025"
    state: "accepted"
  - id: "GRV-105036"
    sha256: "a9e3577a42d518453d98c81d07bd551a3164f961996b420540d796eab1816feb"
    state: "accepted"
  - id: "GRV-105044"
    sha256: "77867af964e117cfb0e509d962b6bc0cd1bd444e5330dd94fb5cc080deef944c"
    state: "accepted"
  - id: "GRV-105045"
    sha256: "6aed59f4a8c0c77774932f35fe69f24509237ccfda5371a07591b8eb458d106e"
    state: "accepted"
  - id: "GRV-105046"
    sha256: "ec658d68c3b8b4572c284b9e39754704ac6ca5c9f68cd0857b31d70c148880e6"
    state: "accepted"
  - id: "GRV-105047"
    sha256: "0ad7d16a0347042c44484e15f8d300756be22ea2f937fe3a760c46349b2508ee"
    state: "accepted"
  - id: "GRV-105048"
    sha256: "12903e2e7c73e89552f9b0a0a8079bcc2e008fa88b4a7e69d1c40320a3feed24"
    state: "accepted"
  - id: "GRV-105067"
    sha256: "9d23c675914c9ea3c10cb28a7894f478f7c4acfeccfb2b81a7fbf41ddc55fe87"
    state: "accepted"
  - id: "GRV-105116"
    sha256: "2513becbc9ce9bc802c2c1b5fff5660a7bd7e62771d0dabf72660cee7f634e5a"
    state: "accepted"
  - id: "GRV-105133"
    sha256: "8c238f5d6436980c2b14af72935496ef1f15d6bf724b53f7a2f1e1fb31f1c98b"
    state: "accepted"
  - id: "GRV-105135"
    sha256: "4d6bd0d455fb5c1fc97326c068c78d63150c3b835975c8cf3f32a55ff5259606"
    state: "accepted"
  - id: "GRV-105136"
    sha256: "f044d5e2f934e85717a4b730d1beba759964dcc488192f3aba44ba5e648045ef"
    state: "accepted"
  - id: "GRV-105137"
    sha256: "306189efa6af6a05d88c23e38df18a2e8e4f846962d7609332962a532ac1a9f1"
    state: "accepted"
  - id: "GRV-105139"
    sha256: "349c19d44c72346c1221f07dedfef21dbc6388c183e241b534e8b4a7ef082f11"
    state: "accepted"
  - id: "GRV-105141"
    sha256: "a6d39c27a66fd82c20a5ea620a39896f75f8bbc758e4ace2681283759bab3ec2"
    state: "accepted"
  - id: "GRV-105143"
    sha256: "ed9bb78c8ef51b9305a2203843ebc5fc1398e81f261880bb706aa787a546f5a4"
    state: "accepted"
  - id: "GRV-105144"
    sha256: "5c59ebbd8b72983680948e580f6e8d0e665715f327c89978e8e443d32accb91e"
    state: "accepted"
  - id: "GRV-105145"
    sha256: "afd8b81fe646cf0626f6b73044b319f0b0e7232889ec1d30ba17d0bbd7ecf06c"
    state: "accepted"
  - id: "GRV-105236"
    sha256: "f1cfbd600fee2977d3d05f28a2359817b3f9a5c03d473c70c247114c934e394d"
    state: "accepted"
  - id: "GRV-105258"
    sha256: "0c0658ca5b081cb8b2039642fcfe377b66f5c6ed295a58e1ad5b58c0911832ff"
    state: "rejected"
  - id: "GRV-105261"
    sha256: "6af7913a566151788aeec5109b233957ea5a71251833038895b39f7a6c635235"
    state: "accepted"
  - id: "GRV-115190"
    sha256: "205784c06e4a84960bce2c40ee25c32f682180b1e52a6dc5583e1b0759e8d274"
    state: "accepted"
  - id: "GRV-115204"
    sha256: "a86f7a739582568cdd54bd6a1dff79d1a34e9804037305786023ea3ce14ed724"
    state: "accepted"
  - id: "GRV-115665"
    sha256: "ada5a4136cd3f9125cbeee2aa87fd31be955eec48fb5ac2c6f00d2fa03165f70"
    state: "accepted"
---

# libsecp521r1 normalization, storage, magnitude bounds and 64-bit SafeGCD checks, field test and fuzz coverage, and reference FORS and WOTS chain checks (Shard 0209)

## Scope

This digest covers the 40 records assigned to `DIG-core-protocol-0209` (stratum `core-protocol`, baseline `R4`, `inputs_merkle_root` `8ffb9e12e539b23a82fc74856b25d25af73754982c94f6b0cabd7d741e84dc51`). The states in the front matter are the assigned input states from the work packet. Live states were read through the MCP `get` tool on 2026-12-22: the six `in-review` findings are unchanged and [FND-179789] is `maintainer-decision` (`escalated-review` in the inputs). The live view lists all 33 graveyard records as `null-result`: 32 reported by merge and [GRV-105258] disputed by designation.

- **7 findings, all `informational`, none accepted:** [FND-179779], [FND-179782], [FND-179789], [FND-179905], [FND-180076], [FND-180199] and [FND-180269]. Six are `in-review`; [FND-179789] is `escalated-review` in the inputs. Three of them, whose reviews on record do not reject them, are summarised under `## Confirmed discrepancies` with their states; the other four, whose reviews on record judge them `trivial` or `invalid` or are split, are listed under `## Unverified boundaries`.
- **32 accepted graveyard null results.** By reason code: 31 `claim-survived` and 1 `already-known` ([GRV-105135]).
- **1 rejected graveyard null result:** [GRV-105258] (`claim-survived`), which the live view groups as disputed by designation with no counted reviews. It is kept out of `## Verified invariants` and listed in `## Unverified boundaries`.

Pins and targets:

- The 7 findings and 30 graveyard records (29 accepted, 1 rejected) are on [COD-ext-libsecp521r1-field-safegcd] at `PIN-EXT-ext-libsecp521r1`, `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`.
- Three accepted graveyard records are on `PIN-R4-bip-impl`, two of them ([GRV-115190], [GRV-115204]) also pinning the BIP text at `PIN-R4-bip` (`impl/shrincs.py`, `SHRINCS/shrincs-bip` commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`): [GRV-115204] on the task target [COD-bip-impl-fors-pubkey-from-sig], [GRV-115190] on [COD-bip-impl-slh-dsa] and [GRV-115665] on [COD-bip-impl-r1-wots-tw].

How the evidence was obtained, as each record reports it:

- Ran the pinned reference module or headers: [GRV-115204] and [GRV-115665] imported the pinned `impl/shrincs.py` in their own Python scripts; [GRV-105133] ran the Apple Clang 21 preprocessor on the pinned `field.h` (arm64).
- Own models or scripts, with no upstream code built or run: [GRV-104804], [GRV-104912], [GRV-104913], [GRV-105032], [GRV-105033], [GRV-105034], [GRV-105035], [GRV-105036], [GRV-105044], [GRV-105045], [GRV-105046], [GRV-105047], [GRV-105116], [GRV-105135], [GRV-105136], [GRV-105137], [GRV-105139], [GRV-105141], [GRV-105143], [GRV-105144], [GRV-105145], [GRV-115190], [GRV-105258] (rejected) and [GRV-105261]; of the findings, [FND-180199] used its own script on the pinned text.
- Static reading, with own arithmetic where the record says so: [FND-179779], [FND-179782], [FND-179789], [FND-179905], [FND-180076] and [FND-180269].
- Static reading only: [GRV-104805], [GRV-104911], [GRV-104957], [GRV-105048], [GRV-105067] and [GRV-105236].

## Confirmed discrepancies

No member finding is accepted. The three bullets below are findings that are still `in-review`; each restates its own claim, and the review counts are those on `shrincsnet/shrincs.review` main and in the live view on 2026-12-22.

- **The CI fuzz steps build only the 9x58 backend (`in-review`, `informational`, `vector-gap`) [FND-179905].** By static reading of the workflows and scripts at `5576d1da` (no CI job, compiler or fuzzer run), the record reports that steps 4 and 5 of `p521/ci/check_fuzz_exhaustive.sh` (L30-36) run `make -C p521 check-fuzz` and `make -C p521 fuzz-libfuzzer` without `CFLAGS` or `-DUSE_FORCE_WIDEMUL_INT64`, so on the x86-64 runners `src/util.h` L326-329 selects the 9x58 backend; the same script is called from `ci.yml` (`p521_fuzz_and_exhaustive_debian`, L979-993) and `p521-bench.yml`, and `p521/ci/gcp_worker.py` (L279-297) repeats the commands without the force macro. No pinned job builds `fuzz_p521.c` for 21x25. The record scopes the gap to the fuzz targets: the `sanitizers_debian` i686 rows do run the ordinary tests on 21x25 under ASan/UBSan, and steps 2 and 3 of the script build 21x25 test binaries without sanitizers. It claims no arithmetic or memory defect. Two reviews on main are `valid`.
- **The field tests' only magnitude-8 multiply and square operands are the all-ceiling `get_bounds(8)` values (`in-review`, `informational`, `vector-gap`) [FND-180269].** By static reading of `p521/src/tests.c` (nothing compiled or run), the record reports that the only magnitude-8 operands passed to the 9x58 `p521_fe_mul`/`p521_fe_sqr` are the two `p521_fe_get_bounds(8)` objects at L138-139, whose value is exactly `16p` (residue zero), and that no pinned test builds the admissible magnitude-8 operand with limbs 0-7 at `16*M` and limb 8 at `16*TOPM - 1` (value `16p - 2^464`, residue `p - 2^464`, squared residue `2^407`). It notes that the existing checks compare modulo `p` and so cannot tell the two operands apart, and that it gives no proof that no group-layer intermediate takes that shape. The live view shows one counted review, whose evidence receipts all support it; no review file for it is on main.
- **Carries are exercised by fixed vectors, but no isolated exact limb-boundary vector exists (`in-review`, `informational`, `discrepancy`) [FND-179779].** From the pinned text of `run_field_tests` (`tests.c` L44-165) and its own recount of the 16 vector pairs in `p521/src/testdata/secp521r1.h`, the record reports that low-limb sums carry past bit 58 in 5 pairs, past bit 25 in 9 pairs, and reach or pass `p` in 6 pairs, so all three carry paths run without the random section; but no fixed add or normalize input is exactly `2^25 - 1`, `2^58 - 1`, or those values plus 1 in isolation. Of three reviews on main, two are `valid` and one is `valid-narrower`; all three recount the bit-25 carries as 10 of 16 pairs rather than 9 (see `## Unverified boundaries`).

All 33 graveyard members are null results (reason codes as in `## Scope`).

## Verified invariants

Each bullet holds at the pin its record names, under the assumptions and method that record states. The libsecp521r1 bullets are at `PIN-EXT-ext-libsecp521r1` (`5576d1da`); the first three are at `PIN-R4-bip-impl` (`aba7b302`).

### Reference FORS and WOTS code (`impl/shrincs.py`)

- **`fors_pubkey_from_sig` never writes the caller's signature, digest or seed buffers [GRV-115204].** A syntax-tree census found no assignment, subscript store or method call on `signature`, `message_digest` or `pk_seed`; the only subscript store is the local `roots[i]` (L1551). Its own script, importing only the pinned module under CPython 3.11.2, called the function for every tree-0 leaf index 0 to 8191: `bytearray` inputs gave the same root as `bytes` and every backing buffer was unchanged. With a `memoryview` signature, index 0 completed and all 8,191 nonzero indexes raised `TypeError` at the sibling-plus-node concatenation, with backing buffers unchanged; the record places that type limitation outside the declared byte-string inputs and notes that `GRV-043469` already recorded it in general.
- **`fors_sign`'s flattened `sibling_index` matches `fors_node`'s forest-wide index convention at every height [GRV-115190].** With `tree_index = i*2^13 + x` and `x < 8192` (L1491), `sibling_index = (tree_index >> j) ^ 1` equals `i*2^(13-j) + ((x >> j) ^ 1)` for every `j` in 0..12, which is the documented index of node `(x >> j) ^ 1` of tree `i` at height `j` (L1434-1436); the tree offset is even for `j <= 12`, so the XOR never touches the tree bit, and the loop never reaches `j = 13`. Method: own Python script, no contributor code imported, covering all 163,830 `(height, node_index)` pairs admitted by `fors_node`'s asserts and all 1,064,960 `(i, x, j)` triples of the signer loop.
- **`wots_tw_chain_iter(start, stop)` with `start = i` and `stop = i + s` runs the same hash indexes as FIPS 205 Algorithm 5 [GRV-115665].** The loop (L647) runs `j = i .. i+s-1`, and the assert (L645) `start <= stop < 2**WOTS_TW_CHAIN_BITS` rejects the Algorithm 5 bottom case `i + s >= w` with `w = 16`, plus `start <= stop` (`s >= 0`). The three callers pass `(0, 15)` (`wots_tw_pkgen` L748), `(0, msg_i)` (`wots_tw_sign` L784) and `(msg_i, 15)` (`wots_tw_pubkey_from_sig` L818), so no caller needs a step count converted. Its script, importing the pinned module, matched the record's own Algorithm 5 chain on 5,440 valid `(i, s)` pairs, saw all 5,440 bottom pairs raise `AssertionError`, and found the composition property held for every split. Limits it states: the comparison uses its own recollection of Algorithm 5 with the pinned `F` and addresses, not a FIPS 205 test vector or another implementation, and Python asserts vanish under `python -O`.

### Byte parsing and conversion

- **A rejected strict parse leaves the input's low 521 bits in the limbs, and every in-tree caller stops on the zero return [GRV-104804].** Both backends unpack before the range check, so in a build without `VERIFY` the rejected element holds the input modulo `2^521` (`p` for input `p`, 0 for `2^521`). All 23 in-tree call sites return 0, raise the argument check, or set infinity on a zero return. Not covered, per the record: callers outside the repository, and test or benchmark code.
- **`set_bytes_mod` of 66 bytes of `ff` gives `p + 127` in both backends [GRV-105033].** Both readers keep the low 521 bits (`p`) and add the top 7 bits (127) to limb 0, so the residue is 127, the residue of `2^528 - 1`; limb 0 ends at its mask plus 127, below twice the mask, so the recorded magnitude 1 holds.
- **Every path into the 21x25 signed30 conversion normalizes first [GRV-105036].** `p521_fe_to_signed30` is called only from the inverse, the variable-time inverse and the square test (L373, L384, L397), each after normalizing a local copy, so `v[17]` is at most `2^11 - 1` and the value is below `p`. Over 20,005 normalized values its model's largest `v[17]` was 2047; as a control, `p + 127` converted without normalizing still fits 11 bits in `v[17]` but exceeds `p`.

### Storage encoding and conditional moves

- **Both storage readers drop the bits above 520, and each is the exact inverse of its writer [GRV-105032].** The 21x25 reader masks limb 20 to 21 bits and the 9x58 reader keeps the low 9 bits of word 8. In the record's model, 20,005 canonical values round-tripped exactly in both layouts, word 16 never exceeded 511, and with all spare bits of the top word set on 2,000 values both readers still returned the stored value. Not covered: whether every precomputed table constant has zero spare bits.
- **The 21x25 storage reader always holds 27 to 56 bits before each of the 20 low limbs [GRV-105044].** The refill rule (`bits < 25`) therefore never leaves fewer than 25 bits; the loop reads words 0 to 15 and the tail reads word 16; 20,005 writer-reader round trips were exact.
- **The 21x25 storage writer fills exactly 17 words, the last at most `0x1ff` for canonical input [GRV-105046].** The loop writes 15 words, the top limb brings the pending bits to 41, and the final loop writes words 15 and 16, leaving the accumulator at zero. Not covered: unnormalized input, which the wrapper rejects under `VERIFY`.
- **Every `p521_fe_storage_cmov` caller passes a flag in `{0,1}` in release builds [GRV-104957].** The only direct calls are `group_impl.h:859-860` (forwarding `p521_ge_storage_cmov`'s flag) and `tests.c:174,177` (literals 0 and 1); the only `p521_ge_storage_cmov` caller passes `index == abs` (`ecmult_gen_impl.h:87`). The record confirms that `VERIFY_CHECK` is empty without `VERIFY` and that the library and core-test build rules omit `-DVERIFY`. It also reports the 13 `p521_fe_cmov` call sites pass `{0,1}` values. Method: static reading of the whole pinned repository.

### Normalization

- **At magnitude 32, the 21x25 first pass can leave `t[20]` at `2^21 + 62`, and both `VERIFY` checks still hold [GRV-105035].** With low limbs at `64*(2^25 - 1)` and the top limb at its mask, every carry is 63 and `t[20] = 2^21 + 62`, below `2^22` (L55); after the second pass `t[20] >> 21 == 1` (L63). The record reports that the bound `t[20] <= 2^21 + 1` in the question it answered does not hold, while nothing wraps.
- **The L55 check reads `t[20]` after the first pass, not the input top limb [GRV-105144].** A magnitude-32 top limb can be `64*(2^21 - 1)`, as `get_bounds(32)` produces; after the fold and first carry pass `t[20]` is at most `2^21 + 62`, so the check cannot fire on a correctly bounded input.
- **At all-maximal magnitude 32 the 9x58 fold makes `t0` exactly `2^64 - 1`, with no wrap (`already-known`) [GRV-105135].** `t8 >> 57` is 63, `t0 + 63 = 2^64 - 1`, each later limb also peaks at `2^64 - 1`, and after the first pass `t8 = 2^57 - 1`, so `(t8 >> 58) == 0`. The record notes zero headroom at magnitude 32 and that `GRV-083765` found the same.
- **The 9x58 `normalize_var` has the same first pass and reduce condition as `normalize` [GRV-105136].** Lines 108-117 repeat lines 49-58, so `t8` after the first pass is at most `2^57 + 62` in both (reached by low limbs at 64 times the mask with `t8` at its mask), and the branch at L121 tests the expression `normalize` uses for `x` at L64. On 20,000 values below `64p` the two returned identical limbs in the model. Not covered: timing.
- **The 21x25 `normalize_var` branches on the same condition as the 9x58 one [GRV-105145].** L98 tests `(t[20] >> 21) != 0 || (t[20] == TOPM && m == M)`, the same test as 9x58 L121: the value after one pass is at least `p`. For 20,000 values below `64p` written with canonical low limbs and the excess in the top limb, both builds took the branch in the same cases. The record notes that the branch bit depends on the limb form after the first pass, so two forms of one value could differ.
- **Weak normalize leaves the all-mask pattern `p` unchanged and unnormalized in both builds [GRV-105137] [GRV-105048].** With every limb at its mask there is nothing to fold or carry, so 9x58 weak normalize returns `p` as the 21x25 version does [GRV-105137]. The wrapper keeps the `normalized` flag, which cannot be 1 for `p` because the verify routine rejects a normalized `p`; routines that need canonical input check the flag under `VERIFY` [GRV-105048]. [GRV-105048] read 6 of the 32 weak-normalize call sites and did not cover release builds, where the flag is not tracked.
- **One weak-normalize pass brings magnitude-32 input within the magnitude-1 bound in both builds [GRV-105141].** On `get_bounds(32)` the low limbs end at most at their mask and the top limb at its mask; the worst input (low limbs at 64 times the mask, top at its mask) leaves the top limb 63 above its mask, below twice it.
- **Both normalizers give the same canonical result for `p + k` in several limb forms [GRV-105143].** For `k` from 0 to 199 and 300 random `k`, written three ways within the magnitude-2 bound, constant-time and variable-time normalize gave identical limbs, the value `k mod p`, and the matching 66 bytes in all 3,000 cases, in both layouts.
- **The 21x25 `normalize` L56 has no source-level branch [GRV-105236].** L56 combines two equality tests with bitwise `&` and `|` and feeds a fixed 20-iteration carry loop. For emitted code the record relies on the merged `GRV-093938`, which reports L56 branchless on Clang 21.1.8 aarch64 at `-O1` to `-Oz`; GCC aarch64 is unmeasured. It ran no compiler.

### Integer multiply, multiply and square kernels, and halving (21x25)

- **`p521_fe_mul_int` stays below `2^32` at `a * magnitude = 32` [GRV-105034].** Every product limb is at most `64*(2^25 - 1) = 2^31 - 64` (top limb `64*(2^21 - 1)`) for every split `a = 1, 2, 4, 8, 16, 32`. Not covered: callers outside the wrapper's checks in a release build.
- **The 32-bit `p521_fe_mul_inner` and `p521_fe_sqr_inner` do not wrap at magnitude 8 [GRV-105045].** With every limb at 16 times its mask and the largest incoming carry, the per-row `lo` sum is at most `0.3125 * 2^64` and `hi` at most `0.2832 * 2^64`, and the final carry is below `2^42`; 5,000 random and extreme products and squares plus the all-maximum case showed no wrap in the model. The record states the bound is not tight.
- **`p521_fe_half` at its magnitude-16 limit stays far below `2^32` and halves exactly [GRV-105047].** A low limb plus the mask is at most `33*(2^25 - 1) = 1,107,296,223`; the added constants sum to `p`, and 20,000 model halvings of magnitude 0 to 16 gave `a/2` or `(a + p)/2` exactly, within magnitude `(m >> 1) + 1`.

### Tests, fixtures and labels

- **The field `cmov` tests compare values modulo `p` on canonical inputs only [GRV-104805].** `tests.c` L181-183 select between two random canonical elements and check with `p521_fe_equal`; no test compares limbs or uses two representations of one value, so a selection returning another representation of the same value would pass. By reading, the implementation copies limbs exactly; the gap is in the tests.
- **`p521_fe_impl_is_square_var`'s fallback square root gets a normalized copy [GRV-104911].** Both builds run `normalize_var` on a copy first, so the fallback `p521_fe_sqrt` gets magnitude 1 (limit 8) and distinct input and output; since `p` normalizes to 0, inputs 0 and `p` both return 1 before any Jacobi call.
- **All 16 field vectors are correct, and a changed last byte of the last inverse would fail at `tests.c` L91 [GRV-104912].** The record's own big-integer arithmetic confirmed every stored sum, difference, product, square and inverse; L91 compares all 66 inverse bytes through `CHECK`, which fails in every build regardless of optimization level. Not covered: running the compiled test.
- **Which fixed inputs reach both zero-XOR states of the divstep at `modinv64_impl.h` L180 [GRV-104913].** In the record's integer model over 1,298 (signed62) and 1,290 (signed30) divsteps, every field vector except 0 and `p - 1`, and the high-divstep vector, reach both `zeta = 0` and `zeta = -1` with odd `g`; 0 reaches neither and `p - 1` only `zeta = 0`. Both chains gave the same counts. Not covered: the randomized loop's inputs.
- **`tests.c` checks both zero tests on the all-mask `p`, but not that normalize gives zero limbs [GRV-105139].** L101-106 read `p`'s encoding with `set_bytes_mod` and assert `normalizes_to_zero` and `normalizes_to_zero_var` return 1; no test then normalizes that value and checks for all-zero limbs, and none calls `is_zero` on it, which `VERIFY` would reject.
- **The README stack-table column labels match the selected field headers at both window sizes [GRV-105133].** Preprocessing `field.h` for `P521_WINDOW_A` 4 and 6 in four configurations, only the forced-INT64 runs included `field_21x25.h` (21, 25, 21); the other six included `field_9x58.h` (9, 58, 57). The record explains the naming: the README names limb storage width, the macro names the product width. It did not reproduce the reported stack measurements.

### SafeGCD (signed62) and the bound script

- **Sentinel-capped zero shifts preserve the `divsteps_62_var` matrix invariants at every check point, including the `zeros == i` break [GRV-105116].** The record derives that each loop operation (capped shift, swap, w-update) preserves the L234/L235 congruences, and that the cap never makes the shift lossy (`zeros <= ctz(g)`). Its exact-integer model found zero violations over 34,713 edge and 200,000 random runs and 6,026 full `p521_modinv64_var` inversions over `p` and the group order `n`; a lossy-shift control failed 19,999 of 20,000 runs, so the checks are not vacuous. The 61 eta-bound hits in the standalone sweep came only from synthetic entry `eta` values that callers do not reach.
- **Every read of `f` and `g` in the 64-bit SafeGCD paths sits below the current length, except one fixed-index read that is forced to zero [GRV-105261].** The inversion reads nothing at or above the length; the variable-time Jacobi step reads limb 1 with a literal index (L647) whatever the length, but the length reaches 1 only when both top limbs are exactly zero and the update then writes only limb 0, so that limb is 0. In the model, the length was 1 on 1,151 iterations over 400 random inputs, with the limb zero each time, and the symbol matched Euler's criterion on all 400. The record states that the premise of the question it answered (no read at or above the length) does not hold as stated, and that the inertness of limbs dropped more than one reduction earlier rests only on nothing reading them.
- **`verify_safegcd_bound.py` cross-checks `P521_N` against the parsed `P521_SC_N`, and its hull bound does not depend on the order [GRV-105067].** `main` asserts `P521_FE_BITS` and `P521_SC_N` against the script's constants (L344-348); `P521_FE_ORDER_LIMBS`, `P521_MODINV32_N` and `P521_MODINV64_N` do not occur in the script. The bound is computed from `P521_P` and is uniform over every odd modulus `f <= 2^521 - 1`; `P521_N` enters only the empirical edge-case count. Method: static reading; the script was not run.

## Unverified boundaries

- **Findings whose reviews on record judge them trivial or invalid, or are split.** None is accepted; states are the assigned ones, and review verdicts are those of the review files on main on 2026-12-22.
  - [FND-180199] (`in-review`, `informational`) reports that the volatile `c1`, `c2` in `p521_modinv64_divsteps_59` (`modinv64_impl.h` L147-203) are assigned from `zeta` and `g` on each of 59 iterations, values the record says are derived from the value being inverted, and are never cleared, so the last iteration's values stay on the stack. Both review files on main (`REV-031035`, `REV-031064`) are `invalid`: they state that in the final call `g == 0` and `zeta` is negative for every valid input, so the residue is the constant `c1 = UINT64_MAX`, `c2 = 0`.
  - [FND-179789] (`escalated-review` in the inputs, `maintainer-decision` live) reports that in `p521_modinv64_var` `d` is never shortened and `len` falls only when the top limbs of both `f` and `g` are 0 or -1, so the sign read from `f.v[len - 1]` is the true sign. Of four review files on main, two are `trivial` and two `valid`; the live view counts five reviews with conflicting verdicts.
  - [FND-179782] (`in-review`) reports that the top limb of `d` after `p521_modinv64_update_de_62` lies in `[-2^26, 2^25 - 1]` for both moduli, so the `VERIFY` checks admitting `±2^62` are looser than the invariant. All three review files on main are `trivial`.
  - [FND-180076] (`in-review`) reports that the 21x25 `p521_fe_storage_cmov` copies the 23 spare bits of word 16 while `from_storage` drops them, so only the raw selected word 16 distinguishes the spare pattern. Both review files on main are `trivial`.
- **Bit-25 carry count in the field vectors.** [FND-179779] counts low-limb sums carrying past bit 25 in 9 of the 16 pairs; all three reviews on main recount 10 of 16 (`REV-030966`, `valid-narrower`; `REV-030972` and `REV-030979`, `valid`, as a side note). Both counts are kept as written.
- **The rejected member.** [GRV-105258] (rejected, disputed by designation) reports that every 9x58 routine that writes limb 8 keeps it at or below `2 * m_out * (2^57 - 1)`, with seven routines reaching equality at magnitude 32, and a caveat that `from_signed62`'s bound rests on the `p521_modinv64` output contract. It is not used as evidence here.
- **Compiled-code and toolchain limits.** [GRV-105236] leaves GCC aarch64 lowering of L56 unmeasured. [GRV-105133] used Apple Clang 21 on arm64 only and did not reproduce the stack measurements. [GRV-115204] reports that a `memoryview` signature raises `TypeError` at every nonzero leaf index, a limitation it places outside the declared byte-string inputs. The other libsecp521r1 graveyard members ran no upstream code, and most name compiled code as not covered.
- **Parts the records name as not covered.** [GRV-105032]: whether every precomputed table constant has zero spare bits. [GRV-104804]: callers outside the repository and test or benchmark code. [GRV-105048]: 26 of the 32 weak-normalize call sites and release builds. [GRV-104913]: the randomized loop's inputs. [GRV-105261]: limbs dropped more than one reduction earlier, whose safety rests on nothing reading them; it also confines itself to the 64-bit backend. [GRV-115665]: no comparison with a FIPS 205 test vector or another implementation.

## Method

All 40 member records were read in full from `shrincsnet/shrincs.review` main at commit `6579ece7c62314ed88ee9040d17ad13ce44b3761`, with the review files under each finding. The `inputs_merkle_root` was recomputed from the 40 sorted `id|sha256|state|severity` lines in the work packet and matches the declared value; the per-record `sha256` values are the packet's. Live states were read through the MCP `get` tool on 2026-12-22: the six `in-review` findings are still `in-review`, [FND-179789] is `maintainer-decision`, [GRV-105258] is disputed by designation, and the other 32 graveyard records are reported by merge. Every statement restates its cited record or the review files named; this digest adds no analysis of its own, and where records disagree both statements are kept. No upstream or contributor code was run.

One independent reader (the same model, `claude-opus-5-5`, in a separate session) received this draft, the member record files, their review files and the live states, and was asked to refute each bullet against its cited record. It confirmed the counts, states, review verdicts, citation coverage and the numbers in the verified bullets, and reported nine problems: [FND-180199] listed as static reading although it ran a script; the bit-25 carry count, where all three reviews of [FND-179779] give 10, not only the narrower one; a dropped part of [FND-180199]'s claim that its reviews answer; a Scope sentence on live states that did not match the graveyard view; a closing sentence of our own in Confirmed discrepancies; [GRV-115204]'s tested `memoryview` case listed as not covered; vague caller wording and an overstated assert in [GRV-115665]; the wording of [FND-180269]'s live review; and the second pin of two bip-impl records. I checked each against the record text, agreed with all of them and revised the wording to match the records.
