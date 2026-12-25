---
id: "FND-197920"
type: "finding"
title: "No library test aliases the tweak into the public key to pin tweak_add ordering"
summary: "Vendored P-521 tweak_add applies tweak66 before clearing the key so overlap does not zero the tweak. Tests pass separate zero, n and -sk arrays; none uses tweak66=pubkey->data, compares a disjoint call, or checks failure clearing. Reverting read-before-clear passes the suite."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
finding_type: "vector-gap"
claimed_severity: "informational"
claim: "At bitcoin-hashstone/bitcoin 99618baa (PIN-EXT-ext-hashstone-crypto), src/secp521r1/p521/src/p521_impl.h L729-733 loads and applies tweak66 before memset(pubkey,0,sizeof(*pubkey)) and comments that this prevents accidental overlap from turning the tweak into zero and returning success. The header exposes secp521r1_pubkey as unsigned char data[132] and imposes no non-overlap rule. No test in src/secp521r1/p521/src calls secp521r1_ec_pubkey_tweak_add with tweak66 pointing into the pubkey object or compares that call with a disjoint tweak, and failures at test_verify.c L1229/L1234 are checked only for return 0, not output clearing. If the memset were moved before the helper call, all existing tests would still pass, so the ordering guard is not regression-tested."
targets:
  - "COD-hashstone-pr6-p521-subtree"
  - "IMP-ext-libsecp521r1"
severity_argument: "Informational under policy/severity.yaml: concrete test coverage gap in the vendored library test suite; current production ordering is correct and no consensus or runtime defect is claimed."
assumptions:
  - "Static reading of the pinned hashstone vendored P-521 sources; no contributor code was compiled or executed."
  - "The proposed overlap test uses the existing public unsigned-char data[132] member and a valid nonzero public key whose first 66 bytes encode a scalar below n; the same bytes copied to a separate 66-byte buffer form the disjoint comparison."
evidence: "At PIN-EXT-ext-hashstone-crypto 99618baa, src/secp521r1/p521/src/p521_impl.h (blob 29479f18) L729-733 orders secp521r1_pubkey_load and secp521r1_ec_pubkey_tweak_add_helper before memset(pubkey,0,sizeof(*pubkey)); the helper L712-720 parses tweak66 via p521_scalar_set_b66 at L716 and applies p521_eckey_pubkey_tweak_add at L717. Header src/secp521r1/p521/include/secp521r1.h (blob 27a684b3) L89-92 defines secp521r1_pubkey as struct { unsigned char data[132]; } and L323-333 declares tweak_add with only ARG_NONNULL checks and no non-overlap precondition. Exhaustive grep of src/secp521r1/p521 for ec_pubkey_tweak_add finds test calls only at test_verify.c L1095 (tweak array separate from pk_t), L1222 (zero66 separate), L1229 (bad_keys[1] separate), L1234 (neg_sk separate), test_link.c L161 (tweak separate), and tests_exhaustive_order_impl.h L272/L276 (skb scalar separate); no call passes pubkey->data or any pointer into a pubkey object as tweak66. The boundary block L1214-1235 checks zero tweak success, n return0, and neg_sk return0 but never compares ptmp with zero and never uses an overlapping tweak. Own reasoning: with the prior upstream ordering (memset before reading tweak, as recorded in FND-122362) all four disjoint-buffer assertions still pass, because separate zero/out-of-range/cancel arrays are unaffected by clearing pubkey; only an aliased tweak distinguishes the orders, and no test supplies one. A proposed regression case uses a valid pubkey whose first 66 bytes are a nonzero scalar < n as tweak in-place, compares with a copy of those 66 bytes in disjoint storage, and tests a cancellation case plus all-zero output after failure."
evidence_receipts:
  - claim: "The vendored tweak_add applies tweak66 before clearing pubkey and documents the overlap ordering."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source reading only."
  - claim: "No pinned test passes tweak66 aliasing pubkey->data or checks output clearing after failure."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Exhaustive symbol/argument inspection of the pinned p521 tests; no build run."
  - claim: "The public key structure exposes its bytes and the declaration states no non-overlap precondition."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Header reading only."
finder_confidence: 0.94
prior_art: "Parent GRV-122693 records the upstream zero-scalar/tweak behavior but not the missing overlap regression test; GRV-075628 documented the old memset-before-read bug and FND-122362/FND-113549 record that upstream discrepancy. FND-125602 and FND-119909 record analogous missing boundary/scrubbing tests for tweak_mul and keypair_tweak_add, not this tweak_add overlap ordering. Searching findings/graveyard for tweak_add overlap, aliasing, pubkey->data, and PR 6 tests found no prior record of this test gap."
task: "TASK-953219"
lease: "LSE-231613"
links:
  - type: "about"
    target: "COD-hashstone-pr6-p521-subtree"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-122693"
  - type: "cites"
    target: "GRV-075628"
  - type: "cites"
    target: "FND-122362"
  - type: "cites"
    target: "FND-125602"
follow_ups: []
pins:
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/p521/src/p521_impl.h"
    blob: "29479f18c197f1da6e1aa32b99e9f9f96c8ca56f"
    lines: "722-738"
    symbol: "secp521r1_ec_pubkey_tweak_add applies tweak before memset and comments overlap guard"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/p521_impl.h#L722-L738"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/p521/src/test_verify.c"
    blob: "bf33547e063b5abdedb3700828dc5db60ba3b97b"
    lines: "1214-1235"
    symbol: "boundary tweak tests use separate zero66, bad_keys[1], neg_sk arrays"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/test_verify.c#L1214-L1235"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/secp521r1/p521/include/secp521r1.h"
    blob: "27a684b3e145fb9591e338825a908729c7ea1614"
    lines: "89-92"
    symbol: "secp521r1_pubkey exposes unsigned char data[132]"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/include/secp521r1.h#L89-L92"
---
## What the text says

The public-key additive tweak helper in the vendored P-521 library loads the key, applies the 66-byte tweak, and then clears the 132-byte output buffer before saving the result. Its comment says the tweak is applied before clearing so accidental overlap does not turn the tweak into zero and return success. The library header exposes the key as an array of unsigned chars and states no non-overlap rule.

## The issue

This finding is a test-coverage gap in the vendored library tests. The boundary block checks zero, out-of-range and cancelling tweaks, but passes separate arrays for tweak and key; the other call sites likewise use disjoint variables. No test passes a pointer into the public-key object as the tweak, compares that call with the same tweak in separate storage, or checks that a failed call leaves the public-key bytes zeroed.

## Does it matter

Yes as a regression gap. If the clearing statement were moved back before the tweak read, every existing test would still pass, while an overlapping valid tweak would be read as zero and the call would report success with the untweaked key. No current consensus or runtime defect is claimed; the current ordering is correct.

## What would fix it

Add a test using a valid key whose nonzero bytes encode a scalar below the group order, call the tweak helper with the tweak pointer aliasing the key bytes, and compare the result with the same tweak in a separate buffer. Include a cancellation case and assert the output bytes are all zero after a failed tweak.

## Words I introduce

None.

# Detailed write-up and counter-check

## Production code at the pinned hashstone vendored source

At `PIN-EXT-ext-hashstone-crypto` commit 99618baa373ec6071356d464ae70a91950b965db, `src/secp521r1/p521/src/p521_impl.h` (blob `29479f18c197f1da6e1aa32b99e9f9f96c8ca56f`) L722-738:

```cpp
int secp521r1_ec_pubkey_tweak_add(const secp521r1_context *ctx, secp521r1_pubkey *pubkey, const unsigned char *tweak66) {
    p521_ge p;
    int ret = 0;
    VERIFY_CHECK(ctx != NULL);
    ARG_CHECK(pubkey != NULL);
    ARG_CHECK(tweak66 != NULL);

    /* Apply tweak66 before clearing pubkey so accidental overlap does not turn
     * the tweak into zero and return success. */
    ret = secp521r1_pubkey_load(ctx, &p, pubkey);
    ret = ret && secp521r1_ec_pubkey_tweak_add_helper(&p, tweak66);
    memset(pubkey, 0, sizeof(*pubkey));
    if (ret) {
        secp521r1_pubkey_save(pubkey, &p);
    }
    return ret;
}
```

The helper L712-720 parses `tweak66` at L716 and applies the tweak at L717. `src/secp521r1/p521/include/secp521r1.h` (blob `27a684b3e145fb9591e338825a908729c7ea1614`) L89-92 defines `secp521r1_pubkey` as `struct { unsigned char data[132]; }`, and L323-333 declares `secp521r1_ec_pubkey_tweak_add` with only `SECP521R1_ARG_NONNULL` argument checks. Neither the header nor the implementation states that `tweak66` must be disjoint from `pubkey->data`. The old upstream commit at PIN-EXT-ext-libsecp521r1 5576d1da had the opposite order; FND-122362 and FND-113549 record that old bug, and GRV-075628 records the same memset-before-read behavior. The hashstone vendored copy fixes it at L729-733 with the comment quoted above.

## Exhaustive test survey

Searching all of `src/secp521r1/p521` at the same commit finds the following calls to `secp521r1_ec_pubkey_tweak_add`:

- `src/secp521r1/p521/src/test_verify.c` L1095: `tweak` is a separate `unsigned char tweak[66]` initialized with `set_small_be66(tweak, 0x9999U)`; `pk_t` is copied from `pk`.
- `test_verify.c` L1222: `tweak66=zero66`, a separate all-zero array; checks return 1 and `secp521r1_ec_pubkey_cmp(ctx, &ptmp, &pk) == 0`.
- `test_verify.c` L1229: `bad_keys[1]` is a separate array holding exactly `n`; checks return 0 only.
- `test_verify.c` L1234: `neg_sk` is a separate array holding `-sk`; checks return 0 only.
- `src/secp521r1/p521/src/test_link.c` L160-161: `tweak` is a separate array; checks return 1.
- `src/secp521r1/p521/src/tests_exhaustive_order_impl.h` L272/L276: `skb` is a separate scalar key buffer; checks return 0/1 under toy orders.
- `test_verify.c` line 1076-1096 (`test_recovery_and_callbacks`) uses a separate `tweak[66]`; no key overlap.

No test passes `pubkey->data` (or any pointer within `pubkey`) as `tweak66`. No test copies a tweak into the key object first. No test compares an overlapping-tweak call against a disjoint-storage call. No test asserts that `ptmp`/output bytes are all zero after a failed tweak at L1229 or L1234 (the calls check only the integer return). The test suite therefore does not distinguish the fixed L729-733 ordering from the old memset-before-helper ordering recorded in FND-122362: with the old order, the disjoint zero, `n` and `-sk` tests all still pass because `tweak66` does not point into the key being cleared.

## What the proposed regression test should check

A valid P-521 public key stores normalized `x || y` in `pubkey.data[132]`. For a key whose first 66 bytes encode a nonzero integer below the group order `n` (for example a key whose x coordinate has a high byte below 0x01ff or any chosen point with small x), passing `tweak66 = pubkey->data` gives a valid scalar equal to the x coordinate. The correct call must compute `P + x(P)*G`, while a broken memset-before-read implementation computes `P + 0*G = P` and returns 1. Copying the same 66 bytes to a separate array and comparing the two results catches the ordering; adding a key/tweak choice where the tweak cancels `P` (tweak = `-d` for `P=dG`) and checking the failure output is all zero exercises both cancellation and output clearing. The existing test code has neither an aliasing call nor an output-clearing assertion.

## Counter-check and duplicates

The strongest objection is that the public APIs opaque type contract might make passing `pubkey->data` as `tweak66` unsupported, so no regression test is required. The header exposes `unsigned char data[132]`, takes `const unsigned char *tweak66` with only non-NULL checks, and the implementation itself now carries the explicit comment about accidental overlap and the ordering guard. Even if callers are expected to use disjoint buffers, the guard exists to keep the function deterministic under alias and a one-line test pins it; without the test, reverting that guard fails no test. This matches FND-125602 (missing test for tweak_mul failure zeroing) and FND-119909 (missing keypair boundary/zeroing tests), which are informational vector gaps rather than current production defects.

FND-122362 and FND-113549 concern the older upstream hashstone-vendor input at 5576d1da; FND-122362s title/claim is about the old memset-before-range-check behavior, not the PR 6 test suite. FND-125602 concerns `secp521r1_ec_pubkey_tweak_mul` output clearing; FND-119909 concerns `secp521r1_keypair_tweak_add` boundaries. None covers a test for `secp521r1_ec_pubkey_tweak_add` with an aliased tweak or its failure output clearing. Parent GRV-122693 records the zero-scalar/tweak behavior and raised this follow-up; its source record did not inspect this test gap. Searching findings/ and graveyard/ for tweak_add aliasing, overlap, pubkey->data, and PR 6 tests found no earlier matching finding, so this is a new informational vector-gap.

## Limits

Static reading of the pinned vendored P-521 source and tests only; no contributor code was compiled or executed, and no test binary was run.

## Status note

Gate retrigger after lookup hold; record content unchanged. recheck 1
