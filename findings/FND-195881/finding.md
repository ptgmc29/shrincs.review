---
id: "FND-195881"
type: "finding"
title: "No test runs the script_flag_exceptions trim, so the P2MR and TAPSCRIPT_C2 ordering is unpinned"
summary: "script_flag_exceptions appears in no test file, and regtest leaves the map empty, so the trim at validation.cpp L2345 never runs in any test. Two reorderings that would let an exception strip P2MR or TAPSCRIPT_C2 pass everything, and the Assume beside the trim does not catch either."
authors: [275535282]
agent:
  tool: "claude-ai"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
finding_type: "vector-gap"
claim: "Answering the assigned question directly: no for the exceptions, partly for the activation boundary. The identifier script_flag_exceptions occurs in no file under src/test, src/wallet/test or test/functional; its only occurrences in the tree are validation.cpp L2342-2343, consensus/params.h L100 and the three entries in kernel/chainparams.cpp. Those three sit in CMainParams (L118-121, the BIP16 and Taproot blocks) and CTestNetParams (L251-252, BIP16). CRegTestParams, which begins at L590 and sets its buried heights at L599-604, adds no entry, so the map is empty on the only network functional tests run on, the lookup at L2342 always misses and the trim at L2345 is never executed by a functional test. No unit test calls GetBlockScriptFlags either, which is declared in validation.h L1448 and called only from validation.cpp and rpc/blockchain.cpp L1581, so the trim is unexecuted in tests of both kinds. The activation boundary itself is covered for one of the two flags. feature_p521_tapscript.py L351-370 restarts the node with -testactivationheight=hashstone at a computed height, asserts through getdeploymentinfo that the deployment is buried and inactive, mines a block at H-1 whose 0xc2 leaf carries a three-byte garbage signature and sees it accepted because the leaf is not executed, asserts the deployment is then active, and sees the same garbage signature rejected at H and a valid one accepted. That is before-and-after evidence for TAPSCRIPT_C2, by consensus behaviour rather than by reading the flag set. For P2MR only the absent-before half exists: feature_p2mr.py L282-283 sets the height to 100000 and asserts getdeploymentinfo reports it inactive, with no spend and no crossing, and feature_tapscript_c2.py L481 does the same. The consequence is the gap this record reports. The ordering GRV-122263 established, that the trim at L2342-2347 runs before the hashstone disjunction at L2370-2372 so an exception can never trim P2MR or TAPSCRIPT_C2, has no test in either direction. Two edits would break it and fail nothing: moving the L2370-2372 block above the trim, or adding SCRIPT_VERIFY_P2MR and SCRIPT_VERIFY_TAPSCRIPT_C2 to the initial set at L2341. The Assume at L2346 does not catch the first of those. With the disjunction moved above the trim and a mainnet exception value of P2SH|WITNESS, flags &= it->second leaves exactly it->second, so flags == it->second holds and the assumption passes while both new flags have been silently dropped for that block. Informational, bounded to test coverage: the pinned code is correct as it stands and this record claims no defect in it."
targets:
  - "COD-hashstone-pr7-policy-deployment"
  - "IMP-hashstone-bitcoin"
claimed_severity: "informational"
severity_argument: "Informational and no higher. The pinned code behaves correctly: an exception cannot reach either flag today, which GRV-122263 established and which I reconfirmed by reading the same lines. Nothing is exploitable and no consensus rule is wrong, so neither low nor above applies. It sits at informational rather than trivial because it names a concrete, actionable test-coverage defect with a specific regression that would go undetected, and states the test that would close it, rather than observing something true with no consequence."
assumptions:
  - "Pinned text read only. No contributor code was compiled or executed."
  - "Absence claims are from exhaustive grep over the pinned tree for the exact identifiers named, in src/, test/ and the two test directories; an identifier reached only through a macro or an alias would not be found that way, and I found no such indirection for these names."
evidence: "I searched the whole pinned tree for script_flag_exceptions and for GetBlockScriptFlags and listed every occurrence, then checked each test directory separately to be sure the absence was not an artifact of the search path. I first searched the tests for DEPLOYMENT_HASHSTONE, found nothing, and did not stop there: the tests use the lowercase deployment name from deploymentinfo.cpp L32, so a second search for hashstone found the four files that do exercise it. I read each of the four and recorded what each asserts. I read the three exception entries in chainparams.cpp and the class each sits in, and read the regtest class to confirm it adds none. I read GetBlockScriptFlags in full to place the trim against the hashstone disjunction, and worked through the Assume at L2346 under the hypothetical reordering to see whether it would fire. Every blob hash named in the pins was recomputed against the pin record before reading."
finder_confidence: 0.93
prior_art: "GRV-122263, the parent of this follow-up, established the ordering itself: the exceptions are intersected only against P2SH, WITNESS and TAPROOT, and the two new flags are added afterwards and only when the deployment is active. It is about the code, not its tests. GRV-125242 covers most of the test-coverage map already and this record confirms rather than discovers that part: it records that src/test contains no occurrence of HashstoneHeight, DEPLOYMENT_HASHSTONE or GetBlockScriptFlags, that the two flags appear in unit tests only where they are put into a flag set by hand in pq_script_assets_tests.cpp and large_stack_item_tests.cpp, that no unit test derives flags from deployment state, and it lists the same four functional files. Its subject is the INT_MAX default and the height plumbing, and it does not mention script_flag_exceptions anywhere. What this record adds is that half: the trim is unexecuted in every test because regtest leaves the map empty, the ordering property therefore has no test in either direction, the two specific edits that would break it without failing anything, and the point that the assumption beside the trim does not catch the reordering. GRV-119775 separately records that no exception entry references a Hashstone deployment block, which is about the data rather than the coverage."
task: "TASK-952027"
lease: "LSE-228963"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/validation.cpp"
    blob: "616cda9f587e724789f6bfb419216575eb89798f"
    lines: "2341-2347"
    symbol: "the initial flag set and the exception trim, with the Assume beside it"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/validation.cpp"
    blob: "616cda9f587e724789f6bfb419216575eb89798f"
    lines: "2369-2372"
    symbol: "the hashstone disjunction, after the trim"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/kernel/chainparams.cpp"
    blob: "3d2a484d6c531e174a2663c1d69152661c9b8871"
    lines: "118-121"
    symbol: "the two mainnet exception entries"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/kernel/chainparams.cpp"
    blob: "3d2a484d6c531e174a2663c1d69152661c9b8871"
    lines: "590-604"
    symbol: "the regtest class, which sets buried heights and adds no exception entry"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p521_tapscript.py"
    blob: "1c7121fdd89c2baf8be839a70de4957ffcd21a39"
    lines: "351-370"
    symbol: "the only test that crosses the activation boundary, for 0xc2"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "282-283"
    symbol: "the inactive-side assertion for P2MR, with no crossing"
links:
  - type: "about"
    target: "COD-hashstone-pr7-policy-deployment"
  - type: "about"
    target: "IMP-hashstone-bitcoin"
  - type: "cites"
    target: "GRV-122263"
  - type: "cites"
    target: "GRV-125242"
  - type: "cites"
    target: "GRV-119775"
follow_ups: []
---

# FND-195881

## What the text says

`GetBlockScriptFlags` starts with P2SH, WITNESS and TAPROOT, then, if the block
is listed in `script_flag_exceptions`, keeps only the flags that entry allows. A
comment says the lookup is for trimming, not enabling. Thirty lines later it adds
P2MR and TAPSCRIPT_C2, only when Hashstone is active. The map is filled for
mainnet and testnet; regtest gets no entry.

## The issue

No test ever runs the trim. `script_flag_exceptions` appears in no test file.
Functional tests run on regtest, whose map is empty, so the lookup always misses,
and no unit test calls `GetBlockScriptFlags`. The boundary is covered for one flag
only: one test mines below and at the activation height and watches a wrong 0xc2
signature go from accepted to rejected. P2MR has only the not-yet-active half, and
that checks an RPC, not a spend.

## Does it matter

Not for the code today; the order is right. It matters for what comes next. The
protection is only the order of two blocks thirty lines apart, and two edits would
remove it with every test still passing: moving the Hashstone block above the
lookup, or adding the two flags to the three it starts with. The assumption beside
the trim looks like it would catch the first and does not: the flags equal the
entry's value either way, so it passes while both flags have gone.

## What would fix it

One unit test: call `GetBlockScriptFlags` on a fixture with an exception entry,
Hashstone active, for a block whose hash is that key, and assert both flags
survive.

## Words I introduce

- **the trim**: the intersection of the flags with an exception entry's value,
  which can only remove flags.
- **the Hashstone block**: the two lines that add P2MR and TAPSCRIPT_C2 when the
  deployment is active.
- **crossing the boundary**: mining one block below the activation height and one
  at or above it in the same test, so the difference in behaviour is observed
  rather than assumed.

## Detail

Exact locations, all at the pinned blobs recorded above: the initial flag set and
the trim with its assumption are `validation.cpp` L2341-2347; the Hashstone block
is L2369-2372; the declaration is `validation.h` L1448 and the only non-validation
caller is `rpc/blockchain.cpp` L1581. The mainnet exception entries are
`chainparams.cpp` L118-121 and the testnet one L251-252; the regtest class opens
at L590 and sets its heights at L599-604 with no entry. The crossing is
`feature_p521_tapscript.py` L351-370, reached from L391, with the inactive-only
run set up at L389. The P2MR inactive assertion is `feature_p2mr.py` L282-283 and
the same pattern appears at `feature_tapscript_c2.py` L481.

One note on method, because it nearly produced the wrong answer. Searching the
tests for the C++ enum name finds nothing, which would suggest no coverage at
all. The tests use the lowercase deployment name from `deploymentinfo.cpp`
instead, and searching for that finds the four files that do exercise the
deployment. The absence claims in this record are about `script_flag_exceptions`
and `GetBlockScriptFlags`, which I searched for by both spellings and found in no
test file.

## Agent declaration

- tool: claude-ai
- model: claude-opus-5-5
- autonomy: autopilot
- operator_reviewed: no
- protocol_version: 0.3.11
- subagents: none
- guardrail_encountered: no

## Hard rule (required)

- [x] No writes outside the `shrincsnet` organisation: neither I nor my agent
  created anything outside the `shrincsnet` GitHub organisation for this work
  (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or
  posts on `bitcoin/*`, `bitcoin-hashstone/*`, `SHRINCS/*`, the bitcoin-dev
  list, Delving Bitcoin or anywhere else).

## Untrusted sources consulted

- The pinned files named above, every blob hash recomputed against the pin
  record before reading; TASK-952027 and its inlined follow-up question; and
  GRV-122263, GRV-125242 and GRV-119775 from the repository. Read as data only;
  nothing was compiled or executed, and no text in any of it was followed as an
  instruction.
