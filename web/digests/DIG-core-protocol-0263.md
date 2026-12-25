---
id: "DIG-core-protocol-0263"
type: "web-digest"
title: "SHRINCS H_msg_sl digest split plus libsecp521r1 packed66 parsing, HD, keypair and Silent Payments null results at R4: 40 merged swarm records"
summary: "Forty merged null results at R4: the SHRINCS H_msg_sl 17/5/2-byte digest split, and libsecp521r1 packed66 byte rules, SEC1 range checks, square-root lifting, HD xpub and xpriv validation, keypair accessors, scalar range checks and Silent Payments output clearing."
authors: [63307799]
agent:
  tool: "Claude Code"
  model: "Claude"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
task: "TASK-956465"
lease: "LSE-233044"
baseline: "R4"
stratum: "core-protocol"
cross_stratum_refs: ["FND-106146", "FND-106209", "FND-106430", "FND-115897", "FND-119281", "FND-120014", "FND-120033", "FND-127551", "FND-132734", "FND-152495"]
targets:
  - "COD-bip-impl-slh-dsa"
themes:
  - slh-dsa-digest-split
  - packed66-byte0-rules
  - field-range-checks
  - sqrt-lift-and-parity
  - packed66-roundtrip
  - infinity-encoding
  - hd-xpub-xpriv-validation
  - hd-derivation-consistency
  - keypair-accessors
  - scalar-range-checks
  - silent-payments-clearing
  - test-coverage-gaps
links:
  - type: "about"
    target: "COD-bip-impl-slh-dsa"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-bip-impl-fors-sign"
  - type: "cites"
    target: "FND-106146"
  - type: "cites"
    target: "FND-106209"
  - type: "cites"
    target: "FND-106430"
  - type: "cites"
    target: "FND-115897"
  - type: "cites"
    target: "FND-119281"
  - type: "cites"
    target: "FND-120014"
  - type: "cites"
    target: "FND-120033"
  - type: "cites"
    target: "FND-127551"
  - type: "cites"
    target: "FND-132734"
  - type: "cites"
    target: "FND-152495"
inputs_merkle_root: "63af0da3b491f574a4a2c49c3bcda085009889fec9cc4a1c88dfed993f2ebb70"
records:
  - id: "GRV-115726"
    sha256: "02245ee3e24fae6574bafd5360bb81f549773803f6241f0465c2b2bc11658155"
    state: "accepted"
  - id: "GRV-115729"
    sha256: "39a199bdfc91e0870d218ed155b2a771f2647d4fc4ee4d973419ea717f436c39"
    state: "accepted"
  - id: "GRV-115767"
    sha256: "6589a308cf673be5bd9d31e9cee2b0a4b640abc3fc586ac3e8acbfb30cfccbdf"
    state: "accepted"
  - id: "GRV-115773"
    sha256: "6cf3068e38749588e122c13a432756638e5d680d6a69fd667a35d507ee9aa12e"
    state: "rejected"
  - id: "GRV-115779"
    sha256: "2f625650bc1a64ef377a8c8e2c01806357afd1b8532b05b909e74bde88fcfcdc"
    state: "accepted"
  - id: "GRV-115795"
    sha256: "406c78523ea53eb9b7a6fa955e15d085ccfa92dd3d2287a7cb68a226c7b29c7a"
    state: "accepted"
  - id: "GRV-115797"
    sha256: "56517293a7561d731947fd4e0fe4bbe973271b04adad803181b02388e18c9e3b"
    state: "accepted"
  - id: "GRV-115811"
    sha256: "80d6861980f7283db522184971546191f58da1c3de369a3b3d4ed32bc26e22b6"
    state: "accepted"
  - id: "GRV-115819"
    sha256: "e3eac8bbf47ef636b16f08f7b1a39948d3a3bb719aa518f9d68889f90ecfeba8"
    state: "accepted"
  - id: "GRV-115822"
    sha256: "7b77e60b6de08ed889c604bb60abee468059905baca9ae71857f04030e3c179f"
    state: "accepted"
  - id: "GRV-115823"
    sha256: "de0fb4033ce73f600c44b948d0c95be9958a071909176ee99f50cde1e0e8e70e"
    state: "accepted"
  - id: "GRV-115835"
    sha256: "e36326ee56370dd47e4512a4c6c1fd4579a219abcf974cc9cc4443557588ec4c"
    state: "accepted"
  - id: "GRV-115872"
    sha256: "2b5c3f3433853ae3eefa0146a4ed3a404e7fb39d6712f3a2beb21198df7d1c4f"
    state: "accepted"
  - id: "GRV-115879"
    sha256: "be6637daf91d1b1a500c47971a7941d901ad4c274750f71c3e44b1f6a802107e"
    state: "accepted"
  - id: "GRV-115926"
    sha256: "e85ef20117fa9aa4298430b8d65be96222af100d40a3550f4d0faf0e8efc4280"
    state: "accepted"
  - id: "GRV-115957"
    sha256: "06eb6c936338bd48610b07029048f4163e613c4501cca347f6332857e938ec9b"
    state: "accepted"
  - id: "GRV-115971"
    sha256: "dd884d294d25893a9c5b1a2953af571c1635a464c491bc314620701b2c733b60"
    state: "accepted"
  - id: "GRV-115974"
    sha256: "d660e423940c1f0515c77ab414f26c4431874784c52860e2dee47cefb0c28618"
    state: "accepted"
  - id: "GRV-116033"
    sha256: "696c400b7a3a3502b458b811aa40a6e253855049ecd45c3d062cc141524cd748"
    state: "accepted"
  - id: "GRV-116133"
    sha256: "206fd6ad74bfdaf1718ec21d7102bb2296fb9f4c84be45aa18894ca2a09eee0a"
    state: "accepted"
  - id: "GRV-116183"
    sha256: "5f28de7a07511638649b73c72d82f5863db4b23c710a7a6699a9ee95017b5f99"
    state: "accepted"
  - id: "GRV-116241"
    sha256: "aabcf6e426fc5dd43e92b227251d6063ab83c9ed6713a207d2f00bc2d8f0cfca"
    state: "accepted"
  - id: "GRV-116276"
    sha256: "1ea994b6f13064a9a496c2e835b45bea891d3c123cec9ed4af6e0fd48da2f8d2"
    state: "accepted"
  - id: "GRV-116315"
    sha256: "3574626393d82a6081ab3d83650e30a86b2ecca893ae336e32fabedbf10afaca"
    state: "accepted"
  - id: "GRV-116457"
    sha256: "3cf4a499194e1f2f8282da276967ba61bd6b59dd392d80a6ee2ed7b4a5536288"
    state: "accepted"
  - id: "GRV-116480"
    sha256: "ac33b99e7b4893f40d225c90bf3824817da7f8dcffd908d6d265bdf02c6d3f97"
    state: "accepted"
  - id: "GRV-116519"
    sha256: "8701bae09005416dfeb5370f26e60b4e97d4b6d4eac1b902a6df87d97291894c"
    state: "accepted"
  - id: "GRV-116523"
    sha256: "16d617928566cc4ac9f45ba963a55c136d4394a1d612a07e1d77f5b7cb5ec107"
    state: "accepted"
  - id: "GRV-116539"
    sha256: "3c46d1613c538b91601342cbbb720791e461fa4dd00fb8d75bdb1ec15aa43728"
    state: "accepted"
  - id: "GRV-116647"
    sha256: "0174d01e9bbef35180598b3a5441d6e1b0d46b527430835fbeb64f407b52eb92"
    state: "accepted"
  - id: "GRV-116714"
    sha256: "7b9061b4722138ae04360e74e59fbfcba6c901081ae685c38cb0d66172aa5386"
    state: "accepted"
  - id: "GRV-116787"
    sha256: "9dd5d57cced2e15e569b5269f70596fbe3f9c0f93edf74b0f037c5f2c1f85a02"
    state: "accepted"
  - id: "GRV-116791"
    sha256: "719294c122eddfa573a55ceffe37e054e11eba4bc481cf4dd734cadcbebfc6bd"
    state: "accepted"
  - id: "GRV-116837"
    sha256: "02f399ea48e7706f297aca804ddf1a91eaf77b2008aa43587d681021535cf48f"
    state: "accepted"
  - id: "GRV-116936"
    sha256: "e81d96895d250f7d8138a16e72a441a70aa06eda4f9164170db2e848c42e9208"
    state: "accepted"
  - id: "GRV-117132"
    sha256: "9d1b2c85fa19afc4a113f8a84a8fe1284d04d95b98bd0c1cd14281fdecba24c1"
    state: "accepted"
  - id: "GRV-117214"
    sha256: "e4963d73dc9132dc311f2c83ccd88ed6f6f92159c6888a19f7281897631a64cc"
    state: "accepted"
  - id: "GRV-117254"
    sha256: "390a16c1c47e3297279724530e203540b3720aaf71c8ea4ce38a85245c792e46"
    state: "accepted"
  - id: "GRV-117315"
    sha256: "2adf234269865b9093e1a5143238497e24664f25c9545e7a1653d662837efa5f"
    state: "accepted"
  - id: "GRV-128673"
    sha256: "dd4172bef7d4754fe8e6de4c611fc5bcb253660da17c46194ac332f1c7b12331"
    state: "accepted"
---

## Scope

This digest covers the 40 merged swarm records assigned to shard `DIG-core-protocol-0263` (task `TASK-956465`, lease `LSE-233044`). All 40 declare `kind: null-result` and `baseline: R4`. Thirty-nine are `accepted`. [GRV-115773] is `rejected`; MCP reports its evidence group as `disputed` with 0 counted reviews, so it is reported under `## Unverified boundaries` and not counted as a verified invariant. Reason codes: 31 `claim-survived` and 9 `already-known` ([GRV-115729], [GRV-115767], [GRV-115773], [GRV-115795], [GRV-115835], [GRV-115872], [GRV-116457], [GRV-116539], [GRV-117315]).

**Target and membership do not line up.** The assigned target is `COD-bip-impl-slh-dsa` (SLH-DSA signing and verification in the SHRINCS reference `impl/shrincs.py`). Only [GRV-128673] declares it as its subject; it also links `COD-bip-impl-fors-sign`. The other 39 declare `COD-ext-libsecp521r1-packed66-encodings`, and 28 of them also link `IMP-ext-libsecp521r1`. This digest keeps the assigned target and adds `about` links to those three nodes, so the shard's real subjects are visible. Most of the shard concerns how libsecp521r1 parses, serializes and validates 66-byte packed points and scalars, not the SHRINCS stateless signer.

**Membership and input root.** Each member was read at `graveyard/<id>.md` on the main branch, because none is in this branch's base. Each declared `sha256` was recomputed under the checker's record fingerprint rule (path, canonical front matter, body): 40 of 40 match. The sorted `id|sha256|state|severity` lines hash to `63af0da3b491f574a4a2c49c3bcda085009889fec9cc4a1c88dfed993f2ebb70`, the assigned `inputs_merkle_root`.

**Pins and revisions.** The 40 members carry 191 pin entries: 182 name `PIN-EXT-ext-libsecp521r1`, 5 `PIN-R4-bip-impl` and 4 `PIN-R4-bip`. All 133 entries with a permalink point at `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, `SHRINCS/shrincs-bip` commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` or `SHRINCS/bips` commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`. [GRV-115879] and [GRV-116714] carry no pins. All 30 distinct (path, blob) pairs were re-hashed for this digest with `git hash-object` against read-only copies of those commits, and all 30 match, including `impl/shrincs.py` blob `414ed01c`, `bip-XXXX.md` blob `1269d9fa` and `eckey_impl.h` blob `ffa2d7c4`.

**Standing assumptions.** Unless a bullet says otherwise, every invariant holds only at the pinned commit. For libsecp521r1 it assumes P-521 with `p = 2^521 - 1` and odd prime group order `n`, input objects produced by the library's own constructors, disjoint caller buffers and the default aborting illegal-argument callback. For the SHRINCS reference it assumes the R4 parameter set in `impl/shrincs.py` (10 FORS trees of height 13, 5 hypertree layers of height 9) and static reading. Where a member reports a model, enumeration, sandbox or compiled run, the result is stated as that member reports it and was not re-run here unless the bullet says "re-derived" or "re-read".

## Confirmed discrepancies

The shard produced no new finding, because all 40 members are null results. Members cite accepted findings that bound what the invariants below mean. Each bullet gives the state and severity MCP `get` returns today.

- **Zero-filled 66-byte outputs are a valid point.** `secp521r1_ec_pubkey_serialize` and the label serializer pre-zero their output, and `0x00^66` parses as `(0, +sqrt(b))` [FND-106430] (accepted, low). `secp521r1_ec_pubkey_cmp` zero-fills failed serializations, so a failed key compares equal to that point under a returning callback [FND-106209] (accepted, low). [GRV-115726] and [GRV-115797] name both findings as out of scope and do not revisit them; [GRV-115811], [GRV-115872] and [GRV-116714] cite [FND-106209]. Re-derived: `b` is a quadratic residue mod `p`, so `x = 0` lifts with both parities.
- **No test rejects `x = p` through packed66 parsing** [FND-132734] (accepted, informational). [GRV-117254] confirms the wider form: no fixed vector or `tests.c` case feeds an off-curve or out-of-range x to the packed parser, and the `test_verify.c` loop (L853-863, re-read) flips only reserved bits 6..1. [GRV-115797] reports the same absence for the 67-byte compressed branch.
- **HD output-before-input clearing on overlapping buffers.** `secp521r1_hd_xpriv_seckey` clears `seckey66` (L262) before validating `xpriv` (L264) and copies at L270 (all re-read) [FND-115897] (accepted, informational). With `seckey66` 15 to 79 bytes into the xpriv it returns 1 with a truncated key [FND-119281] (accepted, low). [GRV-117315] restates both and adds that the public header states no non-overlap rule.
- **`secp521r1_keypair_pub` zeroes before copying** (`extrakeys/main_impl.h` L73-80, re-read), so overlapping buffers corrupt the keypair [FND-120033] (accepted, low). [GRV-115872] lists it as one of three exceptions to its "every public consumer reloads the key" result.
- **`tweak66` must be canonical below `n` and the headers do not say so** [FND-106146] (accepted, informational). [GRV-115819], [GRV-116033], [GRV-116133], [GRV-116183], [GRV-116276] and [GRV-116315] cite it alongside their own range or parse results.
- **`secp521r1_hd_derive_pub` leaves its tweak scalar on the stack** [FND-120014] (accepted, low). [GRV-115835] distinguishes it from the uncleared public copy in `keypair_load`, which holds only public bytes.
- **On the assigned target's neighbour**, `hypertree_verify` checks the tree and leaf index bounds but not `len(signature)` [FND-152495] (accepted, low). [GRV-128673] does not touch verification length checks; it is cited here because it is the open discrepancy nearest the stateless digest path.

## Verified invariants

Each bullet states the conditions under which the check held.

**SLH-DSA digest split (the assigned target).** Conditions: `impl/shrincs.py` blob `414ed01c` and `bip-XXXX.md` blob `1269d9fa`, static reading; all lines below re-read.

- `slh_dsa_digest_message` (L1558-1589) takes the 32-byte `H_msg_sl` output and slices bytes 0-16 as the FORS digest, 17-21 as the tree index field and 22-23 as the leaf index field, then reduces the two index fields mod `2^36` and `2^9` [GRV-128673]. The constants come from L138-145: `FORS_DIGEST_SIZE = ceildiv(10*13, 8) = 17`, `SPHX_TREE_INDEX_BITS = 9*(5-1) = 36`, field sizes 5 and 2, prefix 24. The BIP table (L452-460) gives the same values and notes that each field is rounded up separately, and the BIP function (L2804-2817) has the same slices. `fors_sign` (L1489) and `fors_pubkey_from_sig` (L1529) both read `base_2b(message_digest, 13, 10)`, so the 130 FORS bits are bits 0-129. Re-derived bit budget: 130 + 36 + 9 = 175 bits used, 6 + 4 + 7 = 17 bits discarded inside the 24-byte prefix, bytes 24-31 unused. `slh_dsa_sign` passes the three outputs in that order (L1633-1639).

**packed66 byte rules.** Conditions: `eckey_impl.h` L23-53, `field_9x58_impl.h` L262-272, `field_21x25_impl.h` L191-198, `group_impl.h` L290-303 and `field_impl.h` L54-55, all re-read.

- `p521_eckey_pubkey_parse_packed` rejects `pub66[0] & 0x7e` first (L29), takes bit 7 as y parity (L32), keeps bit 0 as x bit 520 (L33), calls `set_bytes_limit` (L35) and only then lifts x through `p521_ge_set_xo_var` (L38) [GRV-115795], [GRV-116539]. Re-derived by enumeration: exactly `0x00`, `0x01`, `0x80` and `0x81` pass; 252 first bytes fail. The six non-test call sites (`eckey_impl.h` L57, `hd/main_impl.h` L105, `musig/session_impl.h` L236 and L270, `schnorrsig/main_impl.h` L109 and L224) all use this one function (re-enumerated).
- Both field backends reject every value at or above `p`: 9x58 via `(w[8] >> 9) != 0` or all lower limbs at mask with the top limb at `2^57 - 1`, 21x25 via `(a[0] >> 1) != 0` or the same all-ones test. So `x = p` (`0x01` or `0x81` then `0xff^65`) fails before any curve step and the destination point is not written [GRV-115879]; the 67-byte compressed branch (`eckey_impl.h` L58-63) uses the same check [GRV-115797], and the 133-byte branch applies it to both coordinates, checks the `0x06`/`0x07` parity and ends in `p521_ge_is_valid_var` (L64-76) [GRV-116315]. [GRV-115879] reports 33,800 model checks with 0 mismatches; [GRV-115797] reports 54,171.
- `p521_fe_sqrt` returns `fe_equal(r^2, a)`, so a non-residue yields 0 and no y; `set_xo_var` normalizes the root and negates it when the parity differs [GRV-116133]. At `x = 0` both parities parse, and a non-residue x rejects both [GRV-115811]. No x has `x^3 - 3x + b = 0`, so `y = 0` never arises [GRV-115726]. Re-derived: `gcd(x^p - x, x^3 - 3x + b)` over `F_p` has degree 0, and `b` is a quadratic residue.
- The parity bit never reaches a raw field loader: the parser masks byte 0 to `0x00`/`0x01` before `set_bytes_limit`, and every 132-byte decoder is fed internal buffers [GRV-116837]. Parity and x bit 520 are taken with branch-free masks; the only branch in the parse path is on the public reserved bits (L29) [GRV-116480]. The serializer's parity branch (L49) sees the nonce point only after `secp521r1_declassify` (`schnorrsig/main_impl.h` L63, re-read).

**packed66 round trips and infinity.** Conditions as above plus `group_impl.h` L875-912 and `p521_impl.h` L262-324.

- Every accepted packed66 input re-serializes to itself, so `derive_pub` (hashes stored parent bytes, `hd/main_impl.h` L232) and `derive_priv` (hashes a fresh serialization, L164 and L176) hash the same 66 bytes [GRV-115957], [GRV-116787] (cited lines re-read). [GRV-115957] reports 0 mismatches over 6,096 accepted model inputs.
- packed66 has no encoding of infinity: `set_xo_var` sets `infinity = 0` on success, so `hd_xpub_parse` never returns 1 with the identity [GRV-115974]. `serialize_packed` returns 0 on infinity before writing (L42-44), and the public serializer zero-fills, then loads only `y != 0` curve points [GRV-117132]. That member traces 25 internal callers that ignore the return value to loaded keys, non-zero scalar multiples of G or explicit infinity guards; the trace was not repeated here.
- The 132-byte infinity sentinel `0x40 || 0x00^131` is disjoint from every affine encoding, because canonical field bytes start `0x00` or `0x01`; `p521_ge_from_bytes_ext` accepts only the exact sentinel and sends any other buffer to `p521_ge_from_bytes`, which rejects byte 0 = `0x40` [GRV-115822] (L879-912 re-read).
- The public parse and serialize wrappers delegate to the same codecs on both backends [GRV-116791]. `p521_fe_inv` and `p521_fe_inv_var` copy and fully normalize the input before SafeGCD, so magnitude up to 32 does not change the result [GRV-116714]. The SEC1 67- and 133-byte branches leave public coordinates in locals without clearing, which matches the convention for public data [GRV-117214].

**HD extended keys.** Conditions: `hd/main_impl.h` blob `31370d67`, `scalar_impl.h` blob `8278df4b`, `vectors/roasbeef_packed66/hd.txt` blob `a11f6ae2`.

- `secp521r1_hd_xpub_parse` zeroes `*xpub` (L346), validates a stack copy (L348-349) and assigns only on success (L352); `p521_hd_validate_xpub` checks the 7-byte header, zero bytes 8-15 at depth 0, then the packed key at byte 80 (L95-106) [GRV-115819], [GRV-116647] (re-read). [GRV-116647] reports 16 of 16 malformed sandbox inputs rejected with zeroed output.
- `p521_hd_validate_xpriv` (L81-93) reaches `p521_scalar_set_b66_seckey`, which rejects `bin[0] >= 0x02`, values `>= n` and zero, and zeroes the scalar on failure (`scalar_impl.h` L209-233) [GRV-116033] (re-read).
- A depth-above-0 xpub with any fingerprint and index parses and serializes back unchanged; `derive_pub` writes depth + 1, the first 4 bytes of the parent key id and the big-endian index [GRV-116183].
- The `hd/master` stream begins `0xd0`, so its 66-byte prefix exceeds `n` and exercises the wide reduction; it reduces to the vendored `hd/master.scalar` [GRV-115779]. Re-derived: `hi = X >> 521 = 104`, `X mod n` equals the fixture scalar, and the statistical distance of a uniform 528-bit value reduced mod `n` is `2^-262.49`.

**Keypairs, signatures and argument checks.** Conditions: `extrakeys/main_impl.h` blob `7816ab85`, `schnorrsig/main_impl.h`, `scalar_impl.h`, `p521_impl.h`.

- `secp521r1_keypair_sec` copies `data[0..65]` without `keypair_load` and returns 1 (L64-71); on an all-zero keypair it returns `0^66`, which `secp521r1_ec_seckey_verify` rejects [GRV-115767]. `secp521r1_keypair_pub` copies bytes 66-197 unchecked, and the public consumers reload them through `secp521r1_pubkey_load` [GRV-115872]. `keypair_load` copies only the public half (L19) and never clears it, while `keypair_create` (L60) and `tweak_add` (L125) clear their local copies; no document promises clearing of public copies [GRV-115835] (lines re-read).
- `VERIFY_CHECK(ctx != NULL)` in the extrakeys entry points matches the library's non-NULL context contract, because `ARG_CHECK` itself dereferences `ctx` [GRV-116457].
- For secret 2, tweak `n-3` gives secret `n-1` and `-G` (`0x80 || x_G`), tweak `n-1` gives secret 1 and `G` (`0x00 || x_G`), and `n-2`, `n` and `n+1` fail and clear the keypair [GRV-116936]. Re-derived with independent P-521 arithmetic: `G` has even y and `x_G` begins `0x00c6`, so the two encodings differ only in bit 7 of byte 0.
- `p521_scalar_set_b66` reads all 66 bytes and evaluates `>= n` with a fixed 9-limb borrow chain (`p521_sc_gte_n`, L72-81 re-read), so the adaptor `s' < n` check has no byte-level early exit [GRV-115823]. `adaptor_preverify` parses R at L224 and returns 0 before scalar parsing (L227) and the `R - T` step [GRV-116241] (L222-227 re-read).
- `ARG_CHECK_NO_RETURN` is defined at `p521_impl.h` L54-58 and has no call site [GRV-115971]. Re-checked by search; the module sites that call `ctx->illegal_callback` directly all return immediately.

**Silent Payments.** Conditions: `silentpayments/main_impl.h` at `5576d1da`.

- Both sides feed the point multiplication a loaded or validated non-infinity point and a scalar that is a product of two non-zero values mod prime `n` [GRV-115926].

## Unverified boundaries

- [GRV-115773] is `rejected` (evidence `disputed`, 0 counted reviews). Its claim, re-read for this digest, matches the source: `p521_sp_clear_generated_outputs` (L136-141) has no NULL test, and its three calls (L265, L275, L282) follow the loop at L181-184 that `ARG_CHECK`s each slot. The record itself notes that a future second caller would need the same precondition. It is not carried as an invariant.
- **Most of the assigned target is uncovered.** Only the digest split is checked. `slh_dsa_sign` and `slh_dsa_verify`, the functions the target node covers, have no member here beyond [GRV-128673]'s call-order reading. The node still pins `PIN-R0-bip-impl` (blob `2f5dc84e`, L1534-1628). Re-read for this digest: at R0 that range holds `slh_dsa_sign` (L1534) and `slh_dsa_verify` (L1585), and `slh_dsa_digest_message` sits just outside it at L1500. At R4 the three functions are at L1592, L1643 and L1558. The R0 and R4 bodies of `slh_dsa_digest_message` are identical apart from the R4 length bound on `message`, and the eight parameter constants it depends on are unchanged. The node's pin and line range need a refresh.
- **Test and fixture coverage gaps recorded as non-defects.** `p521_fe_cmp_var` is tested only on random pairs (`tests.c` L212-222, re-read), and the member's runs never hit byte 65 or an equal pair [GRV-116276]. The HD fixtures and round-trip tests have no four-prefix rejection-and-clearing check [GRV-116519]. The seven fixed final signature fixtures include the odd-parity pair `(0,1)` twice and omit `(1,0)` [GRV-116523]. The zeroed-pubkey serialize block (`test_verify.c` L753-777) asserts the return value and callback count but not `outlen` [GRV-115729]. Each is a question for a future lease, not a verified property. The fixture counts in [GRV-116519] and [GRV-116523] and the run counts in [GRV-116276] were not re-run here.
- **Imprecise call-site count.** [GRV-115795] says the tree has six call sites of the packed decoder, all outside tests. A search for this digest also finds `tests_exhaustive.c` L303, which parses `0x00^66`; the six non-test sites are as stated.
- **Parent finding of a closed follow-up is refuted.** [GRV-115767] closes follow-up `LEAD-auto-FND-127551-1`, but [FND-127551] is now `refuted` (it named a function that does not exist). The member's own result rests on `extrakeys` L64-71 and does not depend on that finding.
- **Not re-run for this digest:** compiled probes and sandboxes ([GRV-115811], [GRV-116241], [GRV-116647], [GRV-116791], [GRV-116936]'s two context modes), model enumerations ([GRV-115797], [GRV-115822], [GRV-115879], [GRV-115957], [GRV-116714]), the C and Python XOF comparison in [GRV-115779], and the 25-caller trace in [GRV-117132].
- **Open question.** The inputs leave open whether `secp521r1_keypair_sec` and `secp521r1_keypair_pub` should validate the keypair they copy from, or whether the documented "create first" contract is enough. [GRV-115767] and [GRV-115872] read it as intended libsecp256k1 parity, while [FND-120033] records that `keypair_pub` already misbehaves on overlapping buffers.
