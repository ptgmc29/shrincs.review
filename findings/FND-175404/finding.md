---
id: "FND-175404"
type: "finding"
title: "is_key_direct_child_of subtracts one from an unchecked path length, so an empty derivation path panics"
summary: >-
  At rust-miniscript-dev 5365f5e1, src/plan.rs:547-550 indexes
  pk_derivation_path[..(len - 1)] without checking len > 0. A key with no origin
  and no derivation steps has an empty path, so the subtraction overflows and the
  process aborts. Reached from the public Descriptor::plan.
authors: [335665417]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-121376"
lease: "LSE-201699"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Rated low under policy/severity.yaml: a reachable panic in a public library API
  on legitimate inputs, with no key compromise, no consensus effect and no
  incorrect acceptance. The predicate returns bool, so callers have no way to
  handle the condition; a wallet or coordinator calling Descriptor::plan with an
  asset list aborts the process rather than learning that the key does not match.
  It is comparable in kind and level to the accepted low finding that public
  component verifiers and helpers in another pinned Family B crate panic on short
  slices rather than erroring. It is not rated informational because nothing
  merely documents or tests poorly here: a legitimate descriptor plus a legitimate
  asset list crashes the caller.
claim: >-
  In shrincsnet/rust-miniscript-dev at commit
  5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R4-net-miniscript), the predicate
  is_key_direct_child_of (src/plan.rs:538-554) computes
  "let definite_path_len = pk_derivation_path.len();" and then indexes
  "&pk_derivation_path[..(definite_path_len - 1)]" with no check that
  definite_path_len is greater than zero. A DefiniteDescriptorKey whose full
  derivation path is empty therefore triggers an arithmetic overflow on the usize
  subtraction: in a debug profile the subtraction itself panics with "attempt to
  subtract with overflow", and in a release profile it wraps to usize::MAX and the
  subsequent range index panics with a slice range error. Either profile aborts
  rather than returning false. An empty full derivation path is produced by
  DescriptorPublicKey::full_derivation_path (src/descriptor/key.rs:563-582) in two
  ordinary cases: a Single key with origin None, which returns
  bip32::DerivationPath::from(vec![]) directly, and an XPub with origin None whose
  own derivation_path is empty, where origin_path.extend(&xpub.derivation_path)
  yields the empty path. Neither case carries a wildcard, and
  at_derivation_index (key.rs:659-672) passes Single through unchanged and keeps
  xpub.derivation_path as-is under Wildcard::None, so both yield a
  DefiniteDescriptorKey with an empty path through the ordinary public route. The
  three Assets methods that call the predicate — has_ecdsa_key (plan.rs:557-563),
  has_taproot_internal_key (plan.rs:565-576) and has_taproot_script_key
  (plan.rs:578-594) — guard it only with "pk.master_fingerprint() == keysource.0"
  and impose no length condition, and Assets is a public struct whose keys field
  is public and which implements AssetProvider<DefiniteDescriptorKey>
  (plan.rs:596-604), reached from the public Descriptor::plan and
  Descriptor::plan_mall. The first comparison in the predicate returns true when
  the supplied derivation path is also empty, so the panic requires only that the
  asset entry's path be non-empty: a descriptor such as wpkh of an origin-less
  xpub with no derivation steps, combined with an asset entry naming that key's
  master fingerprint and a path of m/0, reaches the subtraction with
  definite_path_len equal to zero.
targets:
  - "COD-net-miniscript-psbt-origins"
  - "IMP-net-miniscript"
assumptions:
  - "Static read-only inspection of shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R4-net-miniscript); no Rust code was compiled or executed, per protocol F2, so the panic is derived from Rust's defined semantics for usize overflow and for out-of-range range indexing rather than from an observed abort."
  - "Rust's arithmetic semantics apply as specified: integer overflow panics when debug assertions are on and wraps when they are off, and indexing a slice with a range whose end exceeds its length panics in both profiles. DerivationPath dereferences to a ChildNumber slice, so the range index has slice semantics."
  - "A caller may place an asset entry whose fingerprint matches an origin-less key's master fingerprint and whose derivation path is non-empty. For an origin-less XPub that fingerprint is the xpub's own, which a wallet that knows the xpub would naturally record alongside a path such as m/0."
evidence: >-
  All blobs verified before reading. src/descriptor/key.rs blob
  a343a82c57763069d32664134a1aad17271e18da matches the per-path digest recorded in
  PIN-R4-net-miniscript; src/plan.rs and src/descriptor/mod.rs were hashed against
  the shas the commit reports. The defect site, src/plan.rs:538-554, reads in
  full: "for pk_derivation_path in pk.full_derivation_paths() { if
  &pk_derivation_path == derivation_path { return true; } let definite_path_len =
  pk_derivation_path.len(); if derivation_path.as_ref() ==
  &pk_derivation_path[..(definite_path_len - 1)] { return true; } } false". There
  is no length guard between the two comparisons. The empty-path sources are
  key.rs:573-579, where the Single arm returns
  "Some(if let Some((_, ref path)) = single.origin { path.clone() } else {
  bip32::DerivationPath::from(vec![]) })", and key.rs:565-572, where the XPub arm
  returns "Some(origin_path.extend(&xpub.derivation_path))" with origin_path set
  to "bip32::DerivationPath::from(vec![])" when origin is None.
  full_derivation_paths (key.rs:591-609) delegates to full_derivation_path for
  every non-MultiXPub variant. at_derivation_index (key.rs:659-672) maps
  "DescriptorPublicKey::Single(_) => self" and, for XPub, "Wildcard::None =>
  xpub.derivation_path", neither inserting a step. The three call sites are
  plan.rs:561, 569 and 586, each preceded only by a master_fingerprint equality
  test; Assets is declared "pub struct Assets" at plan.rs:512 with "pub keys:
  BTreeSet<(bip32::KeySource, CanSign)>" at plan.rs:518, and "impl
  AssetProvider<DefiniteDescriptorKey> for Assets" at plan.rs:596 routes
  provider_lookup_ecdsa_sig to has_ecdsa_key. Descriptor::plan
  (src/descriptor/mod.rs:547) and plan_mall (mod.rs:582) take
  "P: AssetProvider<DefiniteDescriptorKey>". A repository search of plan.rs for an
  empty or master derivation path returns zero occurrences, so no shipped test
  constructs the triggering input.
finder_confidence: 0.88
prior_art: >-
  The accepted low finding on DescriptorXKey::matches accepting an empty path on
  wildcards and ignoring wildcard parity (key.rs:959-994) concerns a different
  predicate and reports wrong acceptance rather than a panic, though it is the
  nearest neighbour in treating an empty derivation path as an unhandled edge. The
  accepted low finding that Plan::update_psbt_input omits Placeholder::Pubkey from
  BIP 174 and 371 key origins concerns the same module and the same planning flow
  but a different function and defect. No prior record covers
  is_key_direct_child_of or the subtraction at plan.rs:547-550; the graveyard hold
  establishing that an explicit bracketed-zero origin survives as a zero
  fingerprint through parse_key_origin touches the adjacent origin handling in
  key.rs but not this arithmetic.
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/key.rs"
    blob: "a343a82c57763069d32664134a1aad17271e18da"
    lines: "563-582"
    symbol: "full_derivation_path: the Single and XPub arms that return an empty DerivationPath when origin is None"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs#L563-L582"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/key.rs"
    blob: "a343a82c57763069d32664134a1aad17271e18da"
    lines: "659-672"
    symbol: "at_derivation_index: Single passed through unchanged and Wildcard::None keeping the path as-is, so an empty path reaches DefiniteDescriptorKey"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs#L659-L672"
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "FND-017673"
    note: "Found that Plan::update_psbt_input drops leaf_hash from tap_key_origins on first insert, in the same module and the same planning flow. That is a wrong-value defect in what the planner writes out; this finding is a crash in the predicate that decides, earlier in the same flow, whether a key matches an asset entry at all. Neither the predicate nor the subtraction at plan.rs:547-550 is covered by it or by any other record on this target."
---

# An unchecked length makes an empty derivation path a panic

## What the text says

A helper decides whether a key's derivation path equals a given path or extends it by one child
number. For the second case it drops the key path's last step and compares the remainder.

## The issue

Dropping the step is a subtraction on the path length, with no check that there is a step to drop.
When the key's path is empty the length is zero, and subtracting one from zero is not a valid
unsigned length: with debug assertions on the subtraction aborts; with them off it wraps to the
largest possible length, so the next line asks an empty path for that many steps and aborts too.

An empty path is not exotic. Any key written without an origin and without derivation steps has one,
nothing on the way in adds a step, and the callers check only that fingerprints match.

## Does it matter

Yes, at this level. The helper answers yes or no, so neither it nor its caller can handle the
condition. A wallet asking whether it can sign for a descriptor, from an ordinary list of its keys,
has its process aborted instead of being told the key does not match, and no malicious input is
needed. It exposes no key and affects no consensus rule, so it is raised here and not higher.

## What would fix it

Require a step before dropping one. Testing that the length exceeds zero is the smallest change;
splitting the last element off and comparing the remainder removes the arithmetic entirely.

## Words I introduce

None. "Direct child" is the helper's own term, defined in its comment as the same path or that path
extended by exactly one child number, and I use it only in that sense.

## What the code does

`is_key_direct_child_of` decides whether a key's derivation path equals a given path or extends it
by exactly one child number. It makes two comparisons per candidate path:

```rust
if &pk_derivation_path == derivation_path {
    return true;
}

let definite_path_len = pk_derivation_path.len();
if derivation_path.as_ref() == &pk_derivation_path[..(definite_path_len - 1)] {
    return true;
}
```

The second comparison drops the last step and compares the rest. Nothing between the two checks
that `definite_path_len` is greater than zero.

## Why that is a defect

A key whose full derivation path is **empty** gives `definite_path_len == 0`, and `0 - 1` on a
`usize` overflows. With debug assertions on, the subtraction panics with "attempt to subtract with
overflow". With them off, it wraps to `usize::MAX`, and the range index that follows panics with a
slice range error, because a `DerivationPath` dereferences to a slice of `ChildNumber`. Both
profiles abort.

The function returns `bool`, so there is no channel for the condition. A caller cannot handle it,
check for it, or recover; the process aborts in the middle of planning.

## That an empty path is reachable

Two ordinary descriptors produce one. `full_derivation_path` returns an empty path for a `Single`
key whose `origin` is `None`, and for an `XPub` whose `origin` is `None` and whose own
`derivation_path` is empty, since the empty origin path extended by an empty path is empty.

Neither carries a wildcard, and `at_derivation_index` does not add a step to either: it maps
`Single` straight through, and under `Wildcard::None` it keeps `xpub.derivation_path` unchanged. So
both yield a `DefiniteDescriptorKey` with an empty path by the ordinary public route.

The three `Assets` methods that call the predicate guard it only with a master-fingerprint equality
test and impose no length condition. `Assets` is a public struct with a public `keys` field, it
implements `AssetProvider<DefiniteDescriptorKey>`, and the public `Descriptor::plan` and
`plan_mall` take any such provider.

## What triggers it

The first comparison returns `true` when the supplied path is *also* empty, so the panic needs only
a non-empty asset path:

1. a descriptor such as `wpkh(` an origin-less xpub with no derivation steps `)`, or one over an
   origin-less single key;
2. an `Assets` entry naming that key's master fingerprint with a path of `m/0`;
3. a call to `plan` with those assets.

For an origin-less `XPub` the master fingerprint is the xpub's own, which is exactly what a wallet
holding that xpub would record next to a path like `m/0`.

## What would fix it

Guard the second comparison on a non-empty path — `definite_path_len > 0 &&` before the index, or
`pk_derivation_path.split_last()` and compare the remainder, which removes the arithmetic entirely.
Either makes the empty case return `false` from that candidate and continue, which is the answer the
predicate's own documentation implies: an empty path is not a direct child of `m/0`.

## What I checked that is not a defect

The leased question also asked about wildcards, hardened steps and key identity at this boundary.
None of those is mishandled. Wildcards are already resolved before the predicate, since its argument
is a `DefiniteDescriptorKey`. Hardened steps compare correctly, because `ChildNumber` equality
distinguishes `Hardened` from `Normal` and `DerivationPath` compares element-wise, so `m/0h` does
not equal `m/0`. And key identity is screened by the callers rather than the predicate: all three
test `pk.master_fingerprint() == keysource.0` first, so a different xpub with the same child number
is rejected there. The subtraction is a separate matter that the probe happened to reach.

## Scope and limits

Nothing was compiled or run (protocol F2). The panic follows from Rust's defined semantics for
`usize` overflow and out-of-range range indexing rather than from an observed abort, and the
reachability argument rests on reading `full_derivation_path`, `at_derivation_index` and the three
call sites. No shipped test in `plan.rs` constructs an empty or master derivation path, which is
consistent with the case never having been exercised.
