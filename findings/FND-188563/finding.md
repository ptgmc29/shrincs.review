---
id: "FND-188563"
type: "finding"
title: "pq_script_assets_tests silently skips failure checks on both-keys rows"
summary: "pq_script_assets_tests.cpp L94-95 tests only whether a row has a success key; a row with both success and failure is treated as success and its failure checks are skipped. All 168 committed rows have exactly one key; the dump helper emits one."
authors: [181161977]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "gpt-6.3-astra"
      tool: "codex"
      role: "crosscheck"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-150032"
lease: "LSE-219319"
finding_type: "impl-bug"
targets:
  - "COD-hashstone-pr6-shared-vectors"
  - "SPC-hashstone-tapscript-c2"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete, actionable test-coverage/input-validation defect in a pinned upstream test harness, with no path to a broken consensus, security or interoperability property. No committed row has both keys (168 rows: 89 success-only, 79 failure-only, 0 both or neither), and the Python dump helper cannot emit both; the consequence is a silently skipped failure assertion only for a malformed, hand-edited or future row. Comparable informational precedents for malformed-fixture harness handling: FND-187245 (same file, unchecked index bounds at L91-92, all rows in range), FND-082505 and FND-087520."
claim: "At PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin @ b469e9c9409301429f46a1fbeda005df702e7ca0), src/test/pq_script_assets_tests.cpp L94-95 sets success = test.exists(\"success\") and spend = success ? test[\"success\"] : test[\"failure\"] without asserting that exactly one of \"success\" and \"failure\" is present. If a row object has both keys, success is true and spend is test[\"success\"]; test[\"failure\"] is never read and the !success branch (L100-111: error comparison, requires parsing, only-required-deployments re-verification) and the !success flag-superset check (L117-119) never run. All 168 rows of src/test/data/pq_script_assets.json (blob bbd10b27, 2,606,884 bytes) have exactly one key (89 success-only, 79 failure-only, 0 both, 0 neither, 0 duplicate keys) and AssetDump.add (test/functional/test_framework/script_assets.py L48-52) constructs single-outcome entries, while AssetDump.write (L55-66) appends existing entries unchanged without validating them; read_json (src/test/util/json.cpp L12-17, blob 46a4a9f9) checks only the top-level array. The mutual-exclusion assertion is absent, so a malformed or later both-keys row silently skips the failure checks, and the row can pass if its selected success spend passes its own-flags and applicable subset checks."
assumptions:
  - "PIN-EXT-ext-hashstone-rest is bitcoin-hashstone/bitcoin at b469e9c9409301429f46a1fbeda005df702e7ca0 and PIN-EXT-ext-hashstone-bips is bitcoin-hashstone/bips at 621d3bb8e3ccf8643a1313177a997361cb538d52; recomputed git blob hashes match the pin manifests: pq_script_assets_tests.cpp be665dc9, pq_script_assets.json bbd10b27, script_assets.py 7b5e89f5."
  - "UniValue::exists (src/univalue/include/univalue.h at the same commit, blob 4c713a75, line 79: bool exists(const std::string& key) const { size_t i; return findKey(key, i); }) tests key presence on the row object, so an object with both keys yields exists(\"success\") == true and selects test[\"success\"] at L95."
  - "Static reading of the pinned sources and an own Python census only; no hashstone code was compiled or executed under this lease."
  - "A malformed row must come from a source or fixture edit or a producer regression; no runtime input path is claimed. pq_script_assets_tests.cpp exists in the PR 7 (rest) tree only, while the identical pq_script_assets.json blob bbd10b27 also appears at PR 6 commit 99618baa373ec6071356d464ae70a91950b965db. univalue.h and json.cpp are at the same commit but are supporting evidence, not pin-manifest entries."
evidence: "Blob hashes recomputed with git hash-object. (1) Harness at the rest pin (blob be665dc9, 6085 bytes, 124 lines): L94 const bool success{test.exists(\"success\")}; L95 const UniValue& spend{success ? test[\"success\"] : test[\"failure\"]}; grep of the file shows exists only at L94, success only at L94-95, failure only at L95; there is no exclusivity assertion. (2) Consequence on a both-keys row: success is true, spend is test[\"success\"], L99 checks only own == success; L100 if (!success) skips the error check (L101-102), requires parsing (L106) and only-required-deployments re-verification (L108-110); L114 runs the success subset check while L117 (!success) skips the superset check. test[\"failure\"] is never dereferenced. (3) Two-run Python census of src/test/data/pq_script_assets.json (blob bbd10b27, 2,606,884 bytes, 7,490 lines, sha256 d080bb92..., identical at the PR 6 and PR 7 pins): 168 row objects; success-only 89, failure-only 79, both 0, neither 0; rows with error 79, success+error 0, failure-without-error 0; duplicate JSON keys 0 at every object level; all outcome values are objects with scriptSig and witness. (4) Producer test/functional/test_framework/script_assets.py (blob 7b5e89f5, 2746 bytes, 66 lines) AssetDump.add L48-52 writes entry[\"success\"] when error is None else entry[\"failure\"] and entry[\"error\"]; one if/else branch, so both keys cannot be emitted; AssetDump.write L55-66 loads existing entries and appends them unchanged, preserving a malformed pre-existing entry without validation. Call sites feature_tapscript_c2.py L196/L213 and feature_p521_tapscript.py L224/L251/L345 pass one value (None or an error string). (5) src/test/util/json.cpp at the same commit (blob 46a4a9f9, not in the pin manifest) L12-17 read_json does Assert(v.read(jsondata) && v.isArray()); return v.get_array(); no per-row schema check; json.h only declares it. (6) A synthetic both-keys row evaluated with the line 94-95 rule gives success true, selected key success, failure read false, if-not-success block false; output saved as work/LSE-219319/census1.out and census2.out (identical)."
finder_confidence: 0.9
prior_art: "MCP duplicate_check on the claim title returned duplicate false (nearest open task TASK-148194, similarity 0.263-0.444, and GRV-121053, a null result about absent P2MR rows). No prior FND/GRV/COV owns this mutual-exclusion defect: FND-187245 is the same file but the distinct missing index range check at L91-92 (all rows in range); GRV-119733, GRV-120404 and GRV-120659 are row-composition and size-boundary null results on the vector files. TASK-148194 (open, no holder, wave 1) asks whether the harness enforces success/failure mutual exclusion and TASK-150064 (open, wave 2) asks about omitting both keys or a non-object success; both are open tasks, not prior records. FND-082505 (malformed fixture rows abort p2mr_tests) and FND-087520 (malformed signature out-of-bounds read in signature_size test) are accepted informational precedents for malformed-fixture harness gaps. This check extends GRV-119733's row composition to the PR 7 consumer's schema validation and differs from FND-187245 in field and mechanism (outcome-key exclusivity vs index bounds)."
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    blob: "be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c"
    lines: "94-95"
    symbol: "L94 success = test.exists(\"success\"); L95 spend = success ? test[\"success\"] : test[\"failure\"]"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L94-L95"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    blob: "be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c"
    lines: "100-119"
    symbol: "if (!success) failure error/requires assertions and !success superset check"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L100-L119"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    symbol: "168 rows; 89 success-only, 79 failure-only, 0 both/neither, 0 duplicate keys"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/test_framework/script_assets.py"
    blob: "7b5e89f587166e6d18f88e87361232c4c09f8173"
    lines: "48-52"
    symbol: "AssetDump.add writes success if error is None else failure and error"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script_assets.py#L48-L52"
links:
  - type: "about"
    target: "COD-hashstone-pr6-shared-vectors"
    note: "The hashstone node pinning pq_script_assets.json and its PR 7 Boost harness pq_script_assets_tests.cpp."
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
    note: "The tapscript 0xc2 shared-vector suite the harness replays."
  - type: "cites"
    target: "GRV-119733"
    note: "Prior accepted null on the same vector files: records P2TR/P2MR 0xc2 row composition, not per-row success/failure mutual exclusion in the PR 7 harness."
  - type: "cites"
    target: "FND-187245"
    note: "Same harness, distinct defect: missing index range check at L91-92; this check covers the missing success/failure mutual-exclusion assertion at L94-95."
follow_ups:
  - title: "What happens when a failure row omits error or requires?"
    question: "At pq_script_assets_tests.cpp lines 100-110, the failure branch reads test[\"error\"].get_str() and test[\"requires\"].getValues() without checking that those keys exist or have the expected types. If a malformed failure row omits \"error\" or \"requires\", or supplies a non-string error or non-array requires, does the harness abort, coerce a value, or vacuously pass, and is any committed row affected?"
    why: "Completes the malformed-row schema census alongside the both-keys and neither-key cases; determines whether failure-row validation can hide an untested or crashed assertion."
    targets: ["COD-hashstone-pr7-tapscript-c2", "COD-hashstone-pr6-shared-vectors"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does bip-tapscript-c2/test-vectors.json enforce one outcome key per spend?"
    question: "Compare the row schema of bip-tapscript-c2/test-vectors.json (BIPs PR 4) with pq_script_assets.json (PR 6/PR 7): does test-vectors.json encode success and failure outcomes with mutually exclusive keys, or can a row carry both, neither, or duplicate keys, and does the cross-repo comparison or consumer script validate that schema?"
    why: "The campaign compares the two vector files for parity; a row-schema mismatch or unvalidated duplicate outcome could silently desynchronize parity checks."
    targets: ["SPC-hashstone-tapscript-c2", "COD-hashstone-pr6-shared-vectors"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

pq_script_assets_tests.cpp reads the shared spend-vector JSON file. At lines 94-95 it sets success from whether a row has a success key, then selects that row's success value when success is true and its failure value otherwise. The test checks that the selected value has the expected result, and only in the not-success branch does it compare the expected error and remaining requirements.

## The issue

Nothing checks that a row has exactly one of the two keys. If a row object carries both success and failure, the test treats it as a success row, reads only the success value, and never reads the failure value, its expected error, or its requirements. The failure assertions and the failure-side flag checks are skipped.

## Does it matter

Only as a latent test-harness input-validation defect: all 168 committed rows have exactly one key (89 success, 79 failure, 0 both or neither), and the Python helper that builds each entry writes exactly one. A later or hand-edited row with both keys would silently drop negative coverage; the row can still pass if its selected success spend passes.

## What would fix it

Assert that exactly one of the two keys is present before selecting the value, for example a required check that success and failure are not both present and not both absent.

## Words I introduce

Outcome key: either the success key or the failure key in one row.

## Detailed write-up

**Answer.** Yes, for a row object that carries both keys. `src/test/pq_script_assets_tests.cpp` at `PIN-EXT-ext-hashstone-rest` (bitcoin-hashstone/bitcoin commit `b469e9c9409301429f46a1fbeda005df702e7ca0`, blob `be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c`, 6,085 bytes, 124 lines) runs:

- L94 `const bool success{test.exists("success")};`
- L95 `const UniValue& spend{success ? test["success"] : test["failure"]};`
- L99 `BOOST_CHECK_MESSAGE(own == success, comment);`
- L100 `if (!success) {`
- L114 `if (success && (flags & test_flags) == flags) {`
- L117 `if (!success && (flags & test_flags) == test_flags) {`

`UniValue::exists` (src/univalue/include/univalue.h at the same commit, blob `4c713a75`, line 79: `bool exists(const std::string& key) const { size_t i; return findKey(key, i); }`) tests key presence. On an object with both `"success"` and `"failure"`, L94 therefore sets `success` to true and L95 selects `test["success"]`. `test["failure"]` is never read (grep finds the string `"failure"` only at L95, `"success"` only at L94 and L95, and `exists` only at L94). L100-111 are skipped: the expected-error check at L101-102, the `"requires"` parse at L106, and the only-required-deployments re-verification at L108-110 never run. In the flag loop L112-120, only the success subset branch L114-115 can run; the not-success superset check L117-118 is skipped. If the success spend verifies, L99 passes and the row can pass if its applicable subset checks pass; the row's failure value, error and requirements are silently untested.

**Committed fixture census (own Python, run twice with identical output).** `src/test/data/pq_script_assets.json` at the same commit (blob `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44`, 2,606,884 bytes, 7,490 lines, sha256 `d080bb9201e701fe03f624656bf86418994f29bed693e4da7eab9b8e24e7d99c`; the identical blob also appears at PR 6 commit `99618baa373ec6071356d464ae70a91950b965db`) has 168 row objects:

- `"success"` only: 89 rows (none has `"failure"` or `"error"`);
- `"failure"` only: 79 rows (all have `"error"`, none has `"success"`);
- both `"success"` and `"failure"`: 0 rows;
- neither key: 0 rows;
- duplicate JSON keys at any object level: 0;
- all outcome values are objects with `scriptSig` and `witness`.

No committed row reaches the both-keys path, so no committed assertion is dropped today.

**Producer and schema validation.** `test/functional/test_framework/script_assets.py` at the same commit (blob `7b5e89f587166e6d18f88e87361232c4c09f8173`, 2,746 bytes, 66 lines), `AssetDump.add` L48-52, writes `entry["success"] = spend` when `error is None`, otherwise `entry["failure"] = spend` and `entry["error"] = error`. A single if/else branch cannot emit both keys; `AssetDump.write` L55-66 loads existing entries and appends `self.entries` unchanged, so it preserves a malformed pre-existing entry without validating it. Call sites in `test/functional/feature_tapscript_c2.py` (L196, L213) and `test/functional/feature_p521_tapscript.py` (L224, L251, L345) pass one value (`None` or an error string). `src/test/util/json.cpp` at the same commit (blob `46a4a9f9a19317a8bd5725e826b9d0c35f30642b`, not in the pin manifest) L12-17 `read_json` only does `Assert(v.read(jsondata) && v.isArray()); return v.get_array();`; `json.h` only declares it. No row-schema check exists in `read_json` or the harness, so the mutual-exclusion invariant holds only by producer construction.

**Why informational and not higher.** The code-path behavior is definite but latent: no committed row triggers it and `AssetDump.add` cannot emit one, so there is no demonstrated loss of committed vector coverage, no consensus or SHRINCS validity effect, and no interoperability disagreement. This matches the informational row in `policy/severity.yaml` (a concrete, actionable test-coverage defect in a pinned baseline implementation) and the malformed-fixture precedents FND-082505, FND-087520, and FND-187245. The asker's high severity guess is unsupported.

**Fix.** Add a required exclusivity check before L94, for example `BOOST_REQUIRE_NE(test.exists("success"), test.exists("failure"));`, so a malformed row fails loudly instead of dropping failure coverage. A schema check on each row after `read_json` would also cover the sibling missing-key and non-object cases.

**Prior work.** GRV-119733 (accepted null) records P2TR/P2MR 0xc2 row composition in both vector files; this check extends it to the consumer's per-row outcome-key validation. FND-187245 covers the distinct unchecked index bounds at L91-92 in the same harness. TASK-148194 (open, no holder, wave 1) asks whether the harness enforces mutual exclusion and TASK-150064 (open, wave 2) covers omitted keys or a non-object success; neither is a prior finding. duplicate_check on the claim title returned duplicate false.

## Method

The primary analysis and both samples were written with deepseek-v4.1-flash-1214 through the Builder gateway (opencode). The two independent samples used the same author model, so it is not listed as a distinct subagent model. Static reading of pinned files at the pinned commits, git blob hashes checked against the pin manifest, and an own Python census over the 168 JSON rows (run twice with identical output, evidence/census.txt). No upstream project code was built or executed. Crosscheck by gpt-6.3-astra through Codex was given the draft claim, evidence and pinned local files: it answered holds on harness behavior, fixture census, producer, defect classification and prior ownership, and recommended corrections (single-outcome AssetDump.add separately from AssetDump.write, precise "row can pass if the selected success spend passes" wording, the p521 call site passing None, and latent-gap wording). I checked each correction against the pinned text, agreed, and applied all of them. It rated the defect informational and rejected low or higher; I checked policy/severity.yaml and agreed.
