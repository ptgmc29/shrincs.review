---
id: FND-212282
type: finding
title: No mr() test asserts both vacuous-visit extreme predicates
summary: No mr() test calls for_each_key with an always-false predicate or for_any_key with an always-true predicate. The only related assertion is !desc.has_wildcard() at mr.rs:1261, using key.has_wildcard(); it catches constant mutations but does not pin the two extremes.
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
task: TASK-961449
lease: LSE-248417
finding_type: vector-gap
claim: No test on an mr() descriptor asserts both that for_each_key returns true for a predicate that would reject every key and that for_any_key returns false for a predicate that would accept every key; the only related assertion is !desc.has_wildcard() at mr.rs line 1261, which uses the non-constant key.has_wildcard() predicate.
targets:
- COD-net-miniscript-descriptor-mr-parse
claimed_severity: informational
assumptions:
- The tested path is the typed Rust-miniscript descriptor API at PIN-R4-net-miniscript, where Descriptor::Mr wraps Mr<DescriptorPublicKey> and the predicate takes &DescriptorPublicKey.
- A predicate that would reject every key means a constant-false closure, and one that would accept every key means a constant-true closure, as the question words them.
- The tests considered are all test modules in the thirteen files listed for PIN-R4-net-miniscript in sources.txt; no external crate or unpinned test file is claimed.
evidence: 'Read pinned files at shrincsnet/rust-miniscript-dev commit 5365f5e14b8cd98ed564e226441faf93ed03565c, checking blob ids with git hash-object: src/descriptor/mr.rs (0c4f5d64599007ab1430218d594e7534c4b8be5a) lines 904-912, 1142-1145, 1175-1781; src/descriptor/mod.rs (258589b54074038be4c67f9edf8e6d81bf2ef988) lines 641-663, 871-902, 2040-2065; src/descriptor/mux.rs (30c328b506f74a5de3cf6f6a0468747a2bf729ad) lines 680-705 and 797-805; src/descriptor/tr.rs (d7c9c4556a94a61ffcddbe29c937e94e03e65a89) lines 863-869, 995-1004; bitcoind-tests/tests/test_desc.rs (26b7cddebacd5f7949214baeada0baeba174959f) line 243 (no Mr descriptors in that test); and the supporting trait definition src/lib.rs (6f6218606b9c54b115c3d964f371de85ca2756bd, not in the pin manifest) lines 404-420. Ran check_mr_visitor_tests.py over all thirteen pinned miniscript files: the only test assertions touching the visitor chain are src/descriptor/mr.rs:1261 (!desc.has_wildcard() on an mr() descriptor), src/descriptor/mux.rs:701
  and 803 (tr/pk_mux descriptor, not mr()), src/descriptor/tr.rs:1003 (tr descriptor), and src/descriptor/mod.rs:2047-2065 (wsh multipath descriptors); the regex scan for for_each_key(|_| false) and for_any_key(|_| true) returned NONE. No Rust build or test execution was needed because the question is about which assertions exist in the pinned test source.'
finder_confidence: 0.93
prior_art: GRV-131096 and GRV-130961 establish that Mr::for_each_key ignores its predicate and returns true, and GRV-136569 records the literal-true body with zero predicate calls; none asks what the tests assert. GRV-135943 traced the Descriptor wrapper and observed that mr() has no direct test for is_multipath() or into_single_descriptors() and no for_each_key test outside mr.rs:1261, but its question was whether the wrapper alters the boolean; it did not check for a constant-false for_each_key assertion or a constant-true for_any_key assertion, and it did not assess whether the existing has_wildcard assertion catches the plausible mutations. FND-165453 and FND-183440 are parser findings on this target and do not touch key-visitor test coverage. This check enumerates all thirteen pinned files, confirms both extreme-predicate assertions are absent, and records that the existing has_wildcard test already catches every constant-value mutation constructible against the current Mr type.
pins:
- pin: PIN-R4-net-miniscript
  path: src/descriptor/mr.rs
  blob: 0c4f5d64599007ab1430218d594e7534c4b8be5a
  lines: 1142-1145
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1142-L1145
- pin: PIN-R4-net-miniscript
  path: src/descriptor/mr.rs
  blob: 0c4f5d64599007ab1430218d594e7534c4b8be5a
  lines: 904-912
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L904-L912
- pin: PIN-R4-net-miniscript
  path: src/descriptor/mr.rs
  blob: 0c4f5d64599007ab1430218d594e7534c4b8be5a
  lines: 1257-1263
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1257-L1263
- pin: PIN-R4-net-miniscript
  path: src/descriptor/mod.rs
  blob: 258589b54074038be4c67f9edf8e6d81bf2ef988
  lines: 641-653
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L641-L653
links:
- type: about
  target: COD-net-miniscript-descriptor-mr-parse
- type: cites
  target: FND-165453
- type: cites
  target: GRV-135943
- type: cites
  target: GRV-131096
- type: cites
  target: GRV-136569
- type: cites
  target: GRV-130961
- type: cites
  target: FND-183440
---

# No mr() test asserts both vacuous-visit extreme predicates

## What the text says

The descriptor source states that an mr() descriptor has no key of type Pk (mr.rs, lines 904-905). Its ForEachKey implementation ignores the predicate and returns true (mr.rs, lines 1142-1145). The trait default defines for_any_key as the negated for_each_key over the negated predicate (src/lib.rs, lines 406-419). One test asserts has_wildcard() is false (mr.rs, lines 1257-1263).

## The issue

No mr() test calls for_each_key with a predicate false for every key, or for_any_key with a predicate true for every key. The only related assertion, mr.rs line 1261, uses key.has_wildcard(), which is false for any key without a wildcard. It does not separate an empty visit from a visit that inspected non-wildcard keys.

## Does it matter

Every constant-value mutation writable against the current types is already caught by the has_wildcard assertion at mr.rs line 1261: for_each_key returning false, or for_any_key returning true, makes has_wildcard true and fails it. Because Mr holds no Pk value, no constructible wrong implementation escapes the existing test. The gap is test clarity only.

## What would fix it

Add two assertions to the mr() descriptor test in mr.rs: for_each_key with an always-false predicate must return true, and for_any_key with an always-true predicate must return false.

## Words I introduce

None.

# LSE-248417 working notes

Lead: ASK-016733 / TASK-961449, baseline R4, target COD-net-miniscript-descriptor-mr-parse.

## Question checked

Does any test for an `mr()` descriptor assert both:
1. `for_each_key` returns true for a predicate that rejects every key, and
2. `for_any_key` returns false for a predicate that accepts every key?

## Pinned sources checked

At `shrincsnet/rust-miniscript-dev` commit `5365f5e14b8cd98ed564e226441faf93ed03565c`
(`PIN-R4-net-miniscript`), blob ids verified with `git hash-object`:

- `src/descriptor/mr.rs` blob `0c4f5d64599007ab1430218d594e7534c4b8be5a`
  - lines 904-912: `Mr<Pk>` stores `MrTree` and `PhantomData<Pk>`; doc says no key of type `Pk`.
  - lines 1142-1145: `ForEachKey for Mr` ignores `_pred` and returns `true`.
  - tests at lines 1175-1781: `leaf_scripts`, `invalid`, `descriptor`,
    `psbt_update_and_finalize`, `secp256k1_hybrid_keys`, `secp256k1_hybrid_invalid`,
    `secp256k1_hybrid_descriptor_and_weights`, `secp256k1_hybrid_psbt_finalize`.
  - line 1261: only visitor-chain assertion on `mr()`, `assert!(!desc.has_wildcard())`.
- `src/descriptor/mod.rs` blob `258589b54074038be4c67f9edf8e6d81bf2ef988`
  - lines 641-653: `Descriptor::for_each_key` forwards the `Mr` arm unchanged.
  - line 661: `has_wildcard` is `for_any_key(|key| key.has_wildcard())`.
  - line 871: `is_multipath`; lines 878-902: `into_single_descriptors`.
  - tests at 2040-2065 use `wsh` multipath descriptors, not `mr()`.
- `src/descriptor/mux.rs` blob `30c328b506f74a5de3cf6f6a0468747a2bf729ad`
  - line 701 calls `desc.for_each_key` on a `tr(...pk_mux...)` descriptor;
  - line 803 asserts `has_wildcard()` on a `tr(...)` descriptor.
- `src/descriptor/tr.rs` blob `d7c9c4556a94a61ffcddbe29c937e94e03e65a89`
  - line 1003 tests `for_each_key` on a `tr` descriptor.
- `bitcoind-tests/tests/test_desc.rs` blob `26b7cddebacd5f7949214baeada0baeba174959f`
  - line 243: `unreachable!("the tests have no Mr descriptors")`.
- `src/lib.rs` blob `6f6218606b9c54b115c3d964f371de85ca2756bd` (supporting file, not in pin manifest)
  - lines 406-419: trait docs and default `for_any_key = !self.for_each_key(|key| !pred(key))`.

The remaining eight pinned miniscript files contain no visitor or test assertions touching `mr()`.

## Static scan

`check_mr_visitor_tests.py` scans all thirteen pinned files for
`for_each_key|for_any_key|has_wildcard|is_multipath|into_single_descriptors`
and for the two extreme predicate assertion patterns. Output:

- `for_each_key reject-all NONE`
- `for_any_key accept-all NONE`
- only `mr()` assertion: `src/descriptor/mr.rs:1261: assert!(!desc.has_wildcard());`

## Assessment

The two asked-for assertions are absent. The existing `has_wildcard()` assertion
does call `for_any_key` on an `mr()` descriptor with predicate
`key.has_wildcard()`, and via the default `for_any_key` it calls `for_each_key`
with the negated predicate. That catches every constant-value rewrite of the
current literal implementation:

- `Mr::for_each_key` returning `false` would make `for_any_key` return `true`,
  failing `assert!(!desc.has_wildcard())`.
- `for_any_key` returning `true` (or dropping the outer negation) would make
  `has_wildcard()` true, also failing that assertion.

A hypothetical visitor that actually inspected non-wildcard keys would pass
`has_wildcard()` (predicate false for such keys) and be caught by the two
extreme assertions. However, at this pin `Mr` stores only concrete `MrKey`
values and `PhantomData<Pk>`, so no `&Pk` value exists to pass to the
predicate and such an implementation cannot be written in safe code for this
type. The finding is therefore filed at informational severity as a direct
test-assertion gap, not a security consequence.

## Outcome

Finding, `vector-gap`, `informational`.

Prior records: GRV-131096, GRV-130961, GRV-136569, GRV-135943 record the
vacuous `Mr::for_each_key` behavior; GRV-135943 also observed no direct
`for_each_key` test on `mr()` beyond line 1261, but did not frame the
all-rejecting/all-accepting pair or analyze what the existing `has_wildcard`
assertion catches. FND-165453 (required prior citation) is an adjacent
checksum/parser finding. The scan script `check_mr_visitor_tests.py` is kept
in this work folder.


## Script check_mr_visitor_tests.py

```python
#!/usr/bin/env python3
"""Static check of pinned rust-miniscript tests for mr() visitor assertions."""
import pathlib, re
PIN = pathlib.Path("pins/shrincsnet--rust-miniscript-dev-5365f5e14b8cd98ed564e226441faf93ed03565c")
FILES = [
 "bitcoind-tests/tests/test_desc.rs",
 "src/descriptor/key.rs",
 "src/descriptor/mod.rs",
 "src/descriptor/mr.rs",
 "src/descriptor/mux.rs",
 "src/descriptor/tr.rs",
 "src/miniscript/astelem.rs",
 "src/miniscript/lex.rs",
 "src/miniscript/mod.rs",
 "src/miniscript/satisfy.rs",
 "src/plan.rs",
 "src/psbt/finalizer.rs",
 "src/psbt/mod.rs",
]
pat = re.compile(r"for_each_key|for_any_key|has_wildcard|is_multipath|into_single_descriptors")
for rel in FILES:
    p = PIN / rel
    lines = p.read_text().splitlines()
    # find #[cfg(test)] boundary where present, else whole file
    hits = [(i+1, l.strip()) for i, l in enumerate(lines) if pat.search(l)]
    print(f"=== {rel} ({len(hits)} matches) ===")
    for n, l in hits:
        print(f"{n}: {l}")
# Explicit extreme-predicate assertion patterns across pinned 13 files
extreme = {
 "for_each_key reject-all": re.compile(r"for_each_key\s*\(\s*\|[^|]*\|\s*false"),
 "for_any_key accept-all": re.compile(r"for_any_key\s*\(\s*\|[^|]*\|\s*true"),
}
print("=== extreme predicate assertion scan ===")
for name, rx in extreme.items():
    found = []
    for rel in FILES:
        for i, l in enumerate((PIN/rel).read_text().splitlines(), 1):
            if rx.search(l):
                found.append(f"{rel}:{i}:{l.strip()}")
    print(name, found if found else "NONE")
```
