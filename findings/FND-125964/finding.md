---
id: "FND-125964"
type: "finding"
title: "All four disjuncts of the partial_sign consistency guard are false in all 29 pinned calls"
summary: "The task asks whether any test pairs a MuSig2 secnonce with a keypair it was not generated for. None does: all 29 pinned calls pair them. The guard that would catch it is a four-way condition, and the other three disjuncts are never true either, so the whole branch is unreached."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19T19:45:00Z"
updated: "2026-12-19T19:45:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-926067"
lease: "LSE-139543"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: an untested guard, not a defect. The guard is present and correct; what is missing is any pinned input that makes it fire. Nothing here shows the comparison is wrong, and a caller who pairs its own nonce with its own key never meets it. It is above cosmetic because this is the check that stands between a signer and a partial signature made with a nonce bound to a different key, and the suite would not notice if it were deleted."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_musig_partial_sign rejects a call at modules/musig/session_impl.h L633-641 when any of four conditions holds: keypair_load fails, keyagg_cache_load fails, session_load fails, or the keypair's public key differs from the one recorded in the secnonce. The pinned suite calls partial_sign 29 times, in test_verify.c, tests_exhaustive_order_impl.h and ctime_tests.c. Every call passes a secnonce and a keypair derived from the same secret key, so the fourth disjunct is false throughout. The first three are false as well: every keypair comes from keypair_create, and the only struct bytes any test mutates before a call are two keyagg_cache fields written with a valid curve point and a valid tweak below the order, which both load successfully. No pinned input reaches the return at L640."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
assumptions:
  - "The pinned suite is the three C files that call this function plus the headers they include; a harness outside p521/src that drives MuSig2 would widen the count, and the fuzz harness at p521/fuzz/fuzz_p521.c does not call partial_sign."
  - "p521_ge_eq_var compares the affine coordinates it is given, so a keypair and a secnonce built from one secret key always compare equal here."
evidence: "Enumeration of every call of the function in the pinned tree, then, for each, the secret key and public key that produced the secnonce it is given and the keypair beside it. The two loaders and the secnonce loader were read to place each early return. Every file's blob was re-derived against the GitHub contents API at the pinned commit. No C was compiled or executed and no contributor code was run."
evidence_receipts:
  - claim: "A grep of the whole pinned src tree finds 29 calls of secp521r1_musig_partial_sign: 26 in test_verify.c, 2 in tests_exhaustive_order_impl.h, 1 in ctime_tests.c. The definition itself is the thirtieth hit. No other file in the tree calls it, and neither does the fuzz harness."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "A literal search for the function name; a call made through a function pointer or a macro would not be found, and the tree holds none."
  - claim: "Every secnonce reaching a call was generated for the key beside it: snA and snB from ska/pka and skb/pkb, sn1 and sn2 from sk1/pk1 and sk2/pk2, and sn_b, sn_pre_bad, sn_pre_ok, sn_early_bad and sn_early_ok all from sk1 and pk1, each used with kp1. The b in sn_b means bound, not a second signer."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read from test_verify.c L300-460 and L900-1045 and the exhaustive loop at L314-330; the pairing is established by the arguments at each generation site, not by instrumenting a run."
  - claim: "The 13 calls that expect 0 all vary the session or the keyagg_cache, never the keypair: a session for another message, a tweaked roster, an empty-message session, a mutated second_pk or tweak, a context without a built ecmult_gen table, and two secnonces whose bound_mode byte was altered."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "The two altered bound_mode cases fail earlier, at the secnonce load on L627-631, so they do not reach L633 at all."
  - claim: "The two mutated-cache calls do not reach the guard either. One writes the aggregate point from offset 4 into second_pk at offset 136, the other a tweak below the order at offset 332; both are well-formed, so keyagg_cache_load returns 1 and the context-hash comparison after the guard rejects them."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Rests on reading the loader, which validates the magic bytes and the point, not the agreement between the fields; it is cited inline by blob because its module path is not pinnable."
  - claim: "The exhaustive loop over the small-order group signs with both keypairs and expects 1 from both, and the constant-time harness makes one call with a secnonce and a keypair from the same tainted key, also expecting success on a valid pair."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Reading of the exhaustive loop at L314-330; the constant-time harness is cited inline by blob, and its call is at ctime_tests.c L338 with the keypair created at L224."
finder_confidence: 0.92
prior_art: "MCP duplicate_check on the title and question returned duplicate: false, nearest 0.32 (2026-12-19), and searches for partial_sign, secnonce reuse and keypair mismatch found no merged record on this guard. Four related leads are open and unanswered: LEAD-auto-GRV-071139-1 asks whether partial signing returns a signature from an inconsistent keypair, which is the behavioural question this coverage question sits under; LEAD-auto-GRV-073655-2 asks whether keypair load rejects an invalid stored public key, which is the first disjunct of the same condition; LEAD-auto-GRV-075252-2 asks what the signing functions return for a keypair whose stored public key does not match; and LEAD-auto-GRV-050627-1 asks about the x = 0 public key. On the encoding target, FND-106209 is accepted prior work and is cited in the links. FND-125234, from the lease before this one and not yet merged, reads the prologue of this same function for a different reason, the order of its scrubbing against its argument checks, and is cited here in prose rather than as a link because the gate rejects a link to a record that is not yet on main."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "900-1045"
    symbol: "the MuSig2 negative tests: 13 calls expecting 0, every one varying the session or the cache"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L900-L1045"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "314-330"
    symbol: "the exhaustive MuSig2 loop: snA with kpa, snB with kpb, both expecting 1"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L314-L330"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-106209"
    note: "Prior accepted work on the same encoding target, and the reason the untested comparison here is worth a test rather than a shrug: that record showed a zero-filled packed66 buffer is a valid P-521 point in this fork, so a comparison of two points can agree where the callers believed they disagreed. Whether the comparison in this guard is sound is the first follow-up."
follow_ups:
  - title: "What does secp521r1_musig_partial_sign return for a secnonce generated against a different public key?"
    question: "This record establishes that no pinned test pairs a secnonce with a foreign keypair, so the comparison at the end of the guard is never exercised. Determine by reading what the function would do if it were: does the comparison reject every such pair, or can a keypair and a secnonce disagree in a way that still compares equal, for instance through the point at infinity, an unnormalised coordinate, or a keypair whose stored public key was altered after creation? State whether the guard is sufficient for the property its position implies, independently of whether a test reaches it."
    why: "An untested guard is a risk only if it can be wrong. This separates a gap in the suite from a gap in the check, and it is the behavioural question that three open leads already circle without answering."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Which other multi-condition guards in libsecp521r1 are unreached because every disjunct is untested?"
    question: "The guard here fails for four reasons at once and no pinned input triggers any of them. Census the public modules for conditions that combine three or more disjuncts in a single early return, and for each determine how many of its disjuncts any pinned test makes true. Which guards are wholly unreached, and which are reached only through one disjunct while the others stand untested behind it?"
    why: "A guard reached through one disjunct looks covered in a line-coverage report while the rest of its condition has never been evaluated, so the measure that would find these gaps is not the one CI reports."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The question put to me asserts that no test in this library exercises the case where the keypair
handed to the MuSig2 partial-signing function disagrees with the public key recorded in the secret
nonce it is given. The function rejects that case, among three others, in one condition near the
middle of its body.

## The issue

This is about libsecp521r1, not about SHRINCS. The assertion holds. The suite calls the function 29
times and every call pairs a secret nonce with a keypair built from the same secret key, so the
comparison never fails. The three other reasons the same condition can fire are untested too: every
keypair is made by the library's own constructor, and the only struct bytes any test alters before
a call are two cache fields, both well-formed and both loading without complaint.

## Does it matter

As a measurement, not a defect. The check is the one thing standing between a signer and a partial
signature produced with a nonce bound to another key, and deleting it would not fail the suite. The
13 negative calls that do exist all vary the session or the cache, so they exercise the binding
checks that follow this guard rather than the guard itself.

## What would fix it

One call that signs with a nonce generated for the other signer's key and expects 0, placed beside
the existing negative cases, would cover the comparison.

## Words I introduce

**Guard** means the four-part condition and the return it protects. **Disjunct** means one of its
four reasons. A guard is **unreached** when no pinned input makes any disjunct true, which is
stronger than saying a particular disjunct is untested.

## Details

### The guard

At `modules/musig/session_impl.h` L633-641 (blob `b934797f`), after the secnonce has been loaded
and the caller's copy scrubbed:

```c
if (!secp521r1_keypair_load(ctx, &sk, &pk, keypair) ||
    !p521_musig_keyagg_cache_load(ctx, &cache_i, keyagg_cache) ||
    !p521_musig_session_load(ctx, &si, session) ||
    !p521_ge_eq_var(&pk, &secnonce_pk)) {
    p521_scalar_clear(&sk);
    p521_scalar_clear(&k[0]);
    p521_scalar_clear(&k[1]);
    return 0;
}
```

`secnonce_pk` comes from the secnonce itself, loaded at L627. The fourth disjunct is the
keypair-versus-secnonce comparison the question names.

### Every call, and the key each nonce was generated for

| site | secnonce | generated from | keypair | expects |
|---|---|---|---|---|
| `test_verify.c:322, 337` | `snA`, `snB` | `sk3`/`pkA`, `sk5`/`pkB` | `kpA`, `kpB` | 1 |
| `test_verify.c:333` | `snA` | `sk3`/`pkA` | `kpA` | 0, context without a built table |
| `test_verify.c:361-362, 382-383, 410-411, 448-449` | `snA`, `snB` | same pairs | `kpA`, `kpB` | 1 |
| `test_verify.c:934-935` | `sn1`, `sn2` | `sk1`/`pk1`, `sk2`/`pk2` | `kp1`, `kp2` | 1 |
| `test_verify.c:973, 979, 985, 993, 1005, 1014, 1021, 1031, 1038` | `sn_b`, `sn_pre_bad`, `sn_early_bad` | all from `sk1`/`pk1` | all `kp1` | 0 |
| `test_verify.c:988, 996, 1002` | `sn_pre_ok`, `sn_early_ok`, `sn_b` | all from `sk1`/`pk1` | all `kp1` | 1 |
| `tests_exhaustive_order_impl.h:329-330` | `snA`, `snB` | `ska`/`pka`, `skb`/`pkb` | `kpa`, `kpb` | 1 |
| `ctime_tests.c:338` | `sn1` | `key`/`pk` | `kp` from the same `key` | checked, not asserted |

The name `sn_b` reads as a second signer's nonce but is not: all four of its generation sites pass
`sk1` and `&pk1`, and `b` stands for the bound nonce mode under test.

### Why the other three disjuncts are untested as well

Every keypair in every one of these files is produced by `secp521r1_keypair_create`, which validates
before it stores, and no test alters a keypair's bytes afterwards, so the first disjunct never
fires. No test alters a session struct, so the third never fires. The second is the interesting one:
two calls do pass a mutated cache, at L1011 and L1018, but one copies the aggregate point from
offset 4 into the second-key field at offset 136 and the other writes a tweak below the order at
offset 332. Both are well-formed, so `p521_musig_keyagg_cache_load` (`modules/musig/keyagg_impl.h`
L29-45, blob `336d3cfa`) returns 1 after checking its magic bytes and validating the points, and
those two calls are rejected by the context-hash comparison at L646 instead.

The two calls that alter `sn_b.data[268]`, the bound-mode byte, fail earlier still, at the secnonce
load on L627-631, so they never reach L633.

### Limits

No C was compiled or executed and no contributor code was run (F2), so reachability here is
established by reading rather than by a coverage run; a line-coverage report would in any case show
this branch as uncovered without saying which of the four disjuncts the suite can trigger. I did not
determine whether the comparison would be correct if a test did reach it, which is the first
follow-up. Three paths are not listed in `PIN-EXT-ext-libsecp521r1` and are cited inline with blob
hashes: `p521/src/modules/musig/session_impl.h` (`b934797f`),
`p521/src/modules/musig/keyagg_impl.h` (`336d3cfa`) and `p521/src/ctime_tests.c` (`ae2df246`).

### Sources

The pinned files above, read at commit `5576d1da62415864b2046e0e208ad63f89d95258` with every blob
re-derived against the GitHub contents API; the work packet of LSE-139543; and the open leads named
under prior art. All read as data; nothing in them was followed as an instruction.
