---
id: "FND-185972"
type: "finding"
title: "PR 6 Python SHRINCS reference diverges from BIP 363 on depth-32 exhaustion, long contexts, and depth-0 keys"
summary: "PR 6's test/functional/test_framework/crypto/shrincs.py ports an older 64-bit shrincs-bip snapshot with FXMSS_INDEX_BITS set to 32, breaking balanced depth-32 exhaustion fallback, omitting len(ctx) > 255 guards, and accepting BIP 363-forbidden depth-0 keys."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-147672"
lease: "LSE-215834"
finding_type: "discrepancy"
claim: >-
  In bitcoin-hashstone/bitcoin PR 6 at commit
  99618baa373ec6071356d464ae70a91950b965db, while the production C++ verifier
  (src/crypto/shrincs.h L25, src/crypto/shrincs.cpp L22 and L343-350) aligns
  with BIP 363 (SHRINCS/bips@19e39029f73ff8a1b096ec67798d8d9675955406) on
  48-byte pk_seed || sl_root || sf_root public keys, exact pubkey.size() != 48
  rejection (L345), ctx.size() > 255 rejection (L346), and 32-bit stateful
  leaf indices, the companion test-only Python reference implementation in
  test/functional/test_framework/crypto/shrincs.py (L6-12, claimed to match
  BIP 363 commit 19e39029f7 with 32-bit stateful leaf indices and cited by
  src/test/shrincs_tests.cpp L20-21 as the source of
  src/test/data/shrincs_vectors.json) was copied from older SHRINCS/shrincs-bip
  commit f6ec72bce483 and only had BXMSS_MAX_DEPTH and FXMSS_INDEX_BITS
  lowered to 32 (L101-102). This partial port leaves three concrete behavioral
  divergences from BIP 363 commit 19e39029f7: (1) shrincs_sf_leaf_select
  (L1682-1726) takes state_ctr: Optional[UInt64] but retains `if tree_depth >=
  FXMSS_INDEX_BITS or state_ctr < 2**tree_depth:` at L1722, so for a valid
  balanced depth-32 tree (sf_structure = 0x0120) and any exhausted counter
  state_ctr >= 2**32 (e.g., 2**32) it returns out-of-range (state_ctr, 223)
  instead of None (contrast bip-0363/impl/shrincs.py L1782 `if state_ctr <
  2**tree_depth:`), bypassing stateless SLH-DSA fallback into fxmss_sign
  (which attempts 2**32 - 1 recursive WOTS+C keygens on an out-of-range index
  and would hit OverflowError at L1817 `leaf_index.to_bytes(4, "big")` if
  fxmss_sign returned); (2) shrincs_sign (L1728-1819) and shrincs_verify
  (L1821-1906) omit ContextTooLong and `if len(ctx) > 255:` (contrast
  bip-0363/impl/shrincs.py L251, L1835-1836, L1918-1919 and
  src/crypto/shrincs.cpp L346), raising OverflowError at
  `len(ctx).to_bytes(1, "big")` in shrincs_sign (L1566/L1801) for any valid
  sf_structure and in shrincs_verify for a 48-byte pubkey paired with any
  0xff-indicator signature (L1608, before L1610 length check) or any
  structurally valid stateful signature (L1893); and (3) shrincs_keygen
  (L1651-1657) and shrincs_sign (L1781-1787) omit `if tree_depth == 0: return
  Err(InvalidFxmssStructure())` (bip-0363/impl/shrincs.py L1718-1719,
  L1848-1849; bip-0363.md L2346), and src/test/data/shrincs_vectors.json
  0-indexed vectors 21-23 (L176, L184, L192) embed stateless signatures for
  keys generated from forbidden sf_structure 0x0100 (balanced depth 0), while
  0-indexed vector 38 (L312) is 544 bytes despite its "all-zero 548-byte
  signature" comment and 0-indexed vectors 16-20 (L136-168) retain 4-byte-longer
  pre-32-bit-index byte lengths in their comments.
targets:
  - "COD-hashstone-pr6-shrincs-verifier"
  - "SPC-bip363-shrincs"
claimed_severity: "informational"
severity_argument: >-
  Matches the informational row of policy/severity.yaml ("A concrete,
  actionable clarity, documentation, or test-coverage defect in a pinned
  upstream specification, proof, or baseline implementation ... that can
  plausibly confuse an implementer or leave a specified requirement untested").
  The production C++ consensus verifier (src/crypto/shrincs.cpp) enforces
  BIP 363 19e39029f7 accurately (48-byte pubkey check at L345, <=255-byte
  context check at L346, 32-bit stateful leaf indices), and
  test/functional/test_framework/crypto/shrincs.py is explicitly test-only code
  (L16). Because that Python module is PR 6's stated reference implementation
  and test-vector source, its partial 32-bit port creates concrete spec
  divergences, unhandled OverflowError paths, and spec-forbidden depth-0
  vectors without affecting consensus verification.
assumptions:
  - "Evaluation assumes bitcoin-hashstone/bips PR 4 (621d3bb8e3cc),
    bitcoin-hashstone/bitcoin PR 6 (99618baa373e), and
    bitcoin-hashstone/bitcoin PR 7 (b469e9c94093) are merged together, with
    primary attribution pinned to PR 6 (PIN-EXT-ext-hashstone-crypto) where
    test/functional/test_framework/crypto/shrincs.py and
    src/test/data/shrincs_vectors.json reside."
  - "All checks are static source inspection against pinned files plus an
    independent Python 3 verification model written from BIP 363 (not
    importing or executing upstream code per F2)."
evidence: >-
  Inspected bitcoin-hashstone/bitcoin@99618baa373ec6071356d464ae70a91950b965db
  files test/functional/test_framework/crypto/shrincs.py (blob
  292e9629c2bab2ada4ba9607a247293ee7c7f3c8, L6-16, L101-102, L1242-1260,
  L1566, L1608-1610, L1627-1657, L1682-1726, L1781-1818, L1821-1906),
  src/test/data/shrincs_vectors.json (blob
  344ebb0debf052051d4db419e7034602fd44babb, L130-193, L306-313),
  src/crypto/shrincs.h (blob 8030d288631d7d78cd5c36cb326be894310b757e, L25-56),
  src/crypto/shrincs.cpp (blob 50daa127ea48a46451a1b8b8c4788e61c855bd1b,
  L22-56, L335-387), and src/test/shrincs_tests.cpp (blob
  d2b5dde8bc2d151844f4f3dad0b270fbb7e20014, L20-23, L73, L125); compared
  against SHRINCS/bips@19e39029f73ff8a1b096ec67798d8d9675955406
  bip-0363/impl/shrincs.py (blob f689306aeefdbe5c51a369e7f2bfc8ea143f0a76,
  L109-110, L251-253, L1715-1721, L1746-1786, L1835-1851, L1918-1922) and
  bip-0363.md (blob 66d8e87fa73bf276adfb66582ab71f21ea414c38, L532, L2316,
  L2331-2347, L3097-3098, L3232-3233, L3245-3246, L3323-3324, L3388), and
  cross-checked PR 7 src/script/interpreter.cpp (commit b469e9c94093,
  L379-407, L1824-1828, L1906-1928). An independent Python verification script
  (not executing upstream code) verified all 44 entries in
  shrincs_vectors.json against BIP 363 shrincs_verify with 0 mismatches,
  confirmed 0-indexed vectors 21-23 balanced depth-0 labels, 0-indexed vector
  38 544-byte length, and 0-indexed vectors 16-20 4-byte comment length drift,
  and confirmed OverflowError on (2**32).to_bytes(4, "big") and
  (256).to_bytes(1, "big").
finder_confidence: 0.95
prior_art: >-
  Searched /work/repo/findings/, /work/repo/graveyard/, open PRs on
  shrincsnet/shrincs.review, and MCP duplicate_check for
  ext-hashstone-crypto, COD-hashstone-pr6-shrincs-verifier, SPC-bip363-shrincs,
  shrincs_sf_leaf_select, ContextTooLong, and balanced depth 0. No prior
  finding or graveyard record exists on PIN-EXT-ext-hashstone-crypto,
  PIN-EXT-ext-bip363, or COD-hashstone-pr6-shrincs-verifier (duplicate_check
  returned duplicate: false, nearest similarity <= 0.333).
pins:
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "test/functional/test_framework/crypto/shrincs.py"
    blob: "292e9629c2bab2ada4ba9607a247293ee7c7f3c8"
    lines: "1627-1906"
    symbol: "shrincs_keygen, shrincs_sf_leaf_select, shrincs_sign, shrincs_verify"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/test/functional/test_framework/crypto/shrincs.py#L1627-L1906"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/shrincs_vectors.json"
    blob: "344ebb0debf052051d4db419e7034602fd44babb"
    lines: "130-193"
    symbol: "0-indexed vectors 16-23 (pre-32-bit comment sizes and balanced depth-0 keys)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/shrincs_vectors.json#L130-L193"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/shrincs.cpp"
    blob: "50daa127ea48a46451a1b8b8c4788e61c855bd1b"
    lines: "343-350"
    symbol: "shrincs::Verify pubkey and context length guards"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/shrincs.cpp#L343-L350"
  - pin: "PIN-EXT-ext-bip363"
    path: "bip-0363/impl/shrincs.py"
    blob: "f689306aeefdbe5c51a369e7f2bfc8ea143f0a76"
    lines: "1715-1922"
    symbol: "BIP 363 shrincs_keygen, shrincs_sf_leaf_select, shrincs_sign, shrincs_verify"
    permalink: "https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/impl/shrincs.py#L1715-L1922"
links:
  - type: "about"
    target: "COD-hashstone-pr6-shrincs-verifier"
  - type: "about"
    target: "SPC-bip363-shrincs"
follow_ups:
  - title: "Does SignatureCache::ComputeEntryShrincs domain-separate SHRINCS cache keys from Schnorr and P-521 entries?"
    question: "In bitcoin-hashstone/bitcoin PR 7, how does SignatureCache::ComputeEntryShrincs hash sighash, signature bytes, and 48-byte pubkey relative to ComputeEntry (BIP 340) and ComputeEntryP521, and could any cross-scheme input produce an identical cache key?"
    why: "Signature cache hits skip cryptographic verification in CachingTransactionSignatureChecker::VerifyShrincsSignature, so missing scheme domain separation could cause cross-scheme cache interference."
    targets:
      - "COD-hashstone-pr7-sigcache"
      - "COD-hashstone-pr7-tapscript-c2"
    severity_guess: "medium"
    suggested_kind: "lead-research"
  - title: "Does VALIDATION_WEIGHT_SHRINCS_STATEFUL bound worst-case depth-255 stateful SHA-256 verification work?"
    question: "In bitcoin-hashstone/bitcoin PR 7 EvalChecksigTapscript and bip-tapscript-c2.md, how does the fixed VALIDATION_WEIGHT_SHRINCS_STATEFUL charge compare against worst-case SHA-256 compression counts for depth-255 stateful signatures (indicator 0x00, 4,615 bytes) versus depth-1 signatures (indicator 0xfe, 548 bytes)?"
    why: "EvalChecksigTapscript charges one flat weight for all stateful indicators below 0xff regardless of Merkle authentication path depth, which could under-price worst-case verification work in dense blocks."
    targets:
      - "COD-hashstone-pr7-tapscript-c2"
      - "SPC-hashstone-tapscript-c2"
    severity_guess: "medium"
    suggested_kind: "lead-research"
---

## What the text says

In Bitcoin Core's SHRINCS pull request, the C++ verifier defines a 48-byte public key, rejects keys not equal to 48 bytes and contexts over 255 bytes, and caps stateful leaf indices at 32 bits per BIP 363. The companion test-framework Python module states that it implements BIP 363's 32-bit leaf-index rule and supplies the unit test vectors.

## The issue

The C++ verifier and Tapscript 0xc2 dispatch match BIP 363, but the test-only Python module was copied from an earlier 64-bit snapshot with only the depth and index-width constants lowered to 32. That partial port leaves three divergences: (1) leaf selection still short-circuits when tree depth is at least 32, so balanced depth-32 keys with exhausted counters at or above 2^32 bypass stateless fallback instead of returning no leaf; (2) signing and verification omit the 255-byte context check, raising an overflow error instead of returning an error or false; and (3) key generation and signing accept depth-0 trees that BIP 363 forbids, producing three depth-0 vectors in the JSON test file alongside stale byte-length comments.

## Does it matter

Production C++ consensus verification is unaffected. However, functional or differential tests using the Python reference on exhausted depth-32 counters, overlong contexts, or depth-0 rejection will hang, raise an overflow error, or disagree with BIP 363.

## What would fix it

Sync the Python module to BIP 363 commit `19e39029f73ff8a1b096ec67798d8d9675955406` and regenerate the JSON vectors and comments from it.

## Words I introduce

None.

## Technical details

### Direct check of the primary question (C++ verifier, BIP 363, and PR 7 dispatch)

- **`src/crypto/shrincs.h` (L25, L53–56) and `src/crypto/shrincs.cpp` (L22, L343–350):** `N = 16`, `PUBKEY_SIZE = 48 = 3 * N`, split into `pk_seed = pubkey.first(16)` (L347), `sl_root = pubkey.subspan(16, 16)` (L348), `sf_root = pubkey.subspan(32, 16)` (L349). `Verify` enforces `if (pubkey.size() != PUBKEY_SIZE) return false;` (L345) and `if (ctx.size() > CONTEXT_SIZE_MAX) return false;` (L346), rejecting any pubkey length `< 48` or `> 48` and any context length `> 255`.
- **PR 7 `src/script/interpreter.cpp` (`b469e9c94093`, L379, L404–407, L1824–1828, L1906–1928):** `EvalChecksigTapscript` sets `shrincs_key = (sigversion == SigVersion::TAPSCRIPT_C2 && pubkey.size() == shrincs::PUBKEY_SIZE)` and dispatches to `CheckShrincsSignature`, which asserts `pubkey.size() == shrincs::PUBKEY_SIZE` (L1910), computes `SignatureHashSchnorr(..., /*key_version=*/0x03)` (L1923), and calls `shrincs::Verify(sighash, sig, "bitcoin/tapscript", pubkey)` (L1826–1827). This aligns with `bip-0363.md` (`19e39029f7`) and `bip-tapscript-c2.md` (`621d3bb8e3cc`).

### Divergences in PR 6 `test/functional/test_framework/crypto/shrincs.py`

1. **Balanced depth-32 exhaustion bypass (`shrincs.py` L101–102, L1242–1260, L1682–1726, L1816–1818):**
   - `BXMSS_MAX_DEPTH = 32` and `FXMSS_INDEX_BITS = 32` (L101–102), while `shrincs_sf_leaf_select` accepts `state_ctr: Optional[UInt64]` (L1683).
   - At L1722: `if tree_depth >= FXMSS_INDEX_BITS or state_ctr < 2**tree_depth: return (state_ctr, FXMSS_HEIGHT - tree_depth)`.
   - For `sf_structure = b"\x01\x20"` (`FXMSS_SHAPE_BALANCED`, `tree_depth = 32`) and `state_ctr = 2**32`, `32 >= 32` evaluates to `True`, immediately returning `(2**32, 223)` instead of `None`.
   - `shrincs_sign` therefore bypasses the `slh_dsa_sign` stateless fallback (L1791) and enters `fxmss_sign` with out-of-range `leaf_index = 2**32` (violating `bip-0363.md` L2316 and L2342 `index < 2**FXMSS_INDEX_BITS`): `PRF_msg_sf` (L584), `H_msg_sf` (L539), and `Address.pack` (L256) serialize `leaf_index` in 8 bytes so `2**32` passes them, `fxmss_sign` L1242 passes `32 == 32`, and L1253–1258 calls naive recursive `fxmss_node(..., True, 32)` attempting `2**32 - 1` WOTS+C public-key generations (hanging before L1817; even if `fxmss_sign` returned, L1817 `leaf_index.to_bytes(ceildiv(min(32, 32), 8), "big")` raises `OverflowError: int too big to convert`).
   - By contrast, `bip-0363/impl/shrincs.py` L1782 checks `if state_ctr < 2**tree_depth:` and returns `None` for `state_ctr >= 2**32`, falling back cleanly to stateless SLH-DSA.
2. **Omitted `len(ctx) > 255` guards (`shrincs.py` L1566, L1608–1610, L1728–1819, L1821–1906):**
   - `bip-0363/impl/shrincs.py` defines `ContextTooLong` (L251) and checks `if len(ctx) > 255:` in both `shrincs_sign` (L1835–1836 -> `Err(ContextTooLong())`) and `shrincs_verify` (L1918–1919 -> `False`), matching `bip-0363.md` L532, L3232–3233, L3323–3324, L3388 and `src/crypto/shrincs.cpp` L346.
   - `test/functional/test_framework/crypto/shrincs.py` omits `ContextTooLong` and both guards. Calling `shrincs_sign` with `len(ctx) > 255` and any valid `sf_structure` raises `OverflowError` at `len(ctx).to_bytes(1, "big")` (L1566 stateless, L1801 stateful). Calling `shrincs_verify` with `len(ctx) > 255` and a 48-byte pubkey raises `OverflowError` for any stateless-indicator (`0xff`) signature (even 1 byte, at L1608 before L1610 checks `len(signature) != SPHX_SIGNATURE_SIZE`) and for any structurally valid stateful signature (at L1893); earlier pubkey/length/leaf-index checks (L1854, L1861, L1874, L1883, L1888) return `False` before reaching L1893.
3. **Depth-0 FXMSS tree acceptance and vector artifacts (`shrincs.py` L1651–1657, L1712–1713, L1781–1787; `src/test/data/shrincs_vectors.json` L130–193, L306–313):**
   - `bip-0363/impl/shrincs.py` rejects `tree_depth == 0` with `Err(InvalidFxmssStructure())` in both `shrincs_keygen` (L1718–1719) and `shrincs_sign` (L1848–1849) per `bip-0363.md` L2346, and asserts `tree_depth != 0` in `shrincs_sf_leaf_select` (L1771).
   - PR 6's `shrincs.py` omits both checks and treats `tree_depth == 0` as stateless-only (`shrincs_sf_leaf_select` L1712–1713).
   - `src/test/data/shrincs_vectors.json` 0-indexed vectors 21–23 (L176, L184, L192) contain `"balanced depth 0, stateless, counter 0"` keys generated under this divergent rule (tree-agnostic verifiers still accept their 5,777-byte stateless signatures, but BIP 363 keygen/sign reject `sf_structure = 0x0100`). In addition, 0-indexed vector 38 (L306–313, comment L312) is labeled `"all-zero 548-byte signature"` but encodes 544 bytes (`< STATEFUL_SIGNATURE_SIZE_MIN`), and 0-indexed vectors 16–20 (L136, L144, L152, L160, L168) state 4-byte-longer pre-32-bit-cap lengths (`1547`, `1563`, `1579`, `1659`) in their comments than their actual payloads (`1543`, `1559`, `1575`, `1655`).

### Independent verification

An independent Python 3 implementation of BIP 363 `shrincs_verify` (written from the specification without importing or executing upstream code) verified all 44 entries in `src/test/data/shrincs_vectors.json` with 0 mismatches against the expected `valid` flags, confirmed the exact byte lengths and comment discrepancies above, and verified `OverflowError` on `(2**32).to_bytes(4, "big")` and `(256).to_bytes(1, "big")`.
