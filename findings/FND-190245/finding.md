---
id: FND-190245
type: finding
title: prepare_rust drops non-Script rejection reasons, so observations raises ValueError
summary: prepare_rust in contrib/hashstone-vectors/native.py emits an empty reason for every Err other than Script; observations raises ValueError on a reject with an empty reason. A non-Script rejection thus aborts the comparison and loses its message; all 46 and 72 pinned rejects carry Script reasons.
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
task: TASK-149489
lease: LSE-221377
finding_type: impl-bug
claim: In contrib/hashstone-vectors/native.py at PIN-EXT-ext-hashstone-interop (229c3c2b), prepare_rust emits an empty reason for every Err except Err(ConsensusError::Script(s)) (lines 116-119), while observations raises ValueError for any rejected row whose reason is empty (line 166). Therefore, if verify_entry_input rejects an expected-reject fixture with a non-Script ConsensusError (or a Script error whose text is empty or begins with ' txid='), the comparison stops instead of reporting the rejection reason; the current pinned result rows all carry non-empty reasons, and rbitcoin's error type and test assertions are not pinned in sources.txt.
targets:
- COD-hashstone-pr6-shared-vectors
- IMP-hashstone-bitcoin
claimed_severity: low
severity_argument: 'Low: an internal inconsistency in the pinned interop test runner that aborts comparison and discards the rejection message for a non-Script ConsensusError. No consensus code or signature validation is affected, and all current pinned rejected rows carry non-empty Script reasons; the consequence is limited to the harness failing to report a class of expected rejections for future fixtures.'
assumptions:
- The pinned blobs were read as given at PIN-EXT-ext-hashstone-interop, bitcoin-hashstone/bitcoin 229c3c2b3ffd91eaf25f9c2339451b49d7272f9a; contrib/hashstone-vectors is absent from the PR 6 (99618baa) and PR 7 (b469e9c9) pin trees and lives only at the interop commit.
- 'The Rust match inserted by prepare_rust has its standard semantics: Err(ConsensusError::Script(s)) produces s up to the first '' txid='' and every other Err produces an empty string.'
- rbitcoin's ConsensusError enum, verify_entry_input, and pq_script_assets_match_core assertions at the commit referenced by compare.py RUST (rbitcoin-org/rbitcoin e3b2f3ed59581627aeadb33c5d6021864a67823a) are not pinned in sources.txt, so existence and reachability of non-Script variants remain unverified; the finding is the pinned reporting-layer inconsistency on the conditional path named by the lead.
evidence: 'Pinned files at PIN-EXT-ext-hashstone-interop, contrib/hashstone-vectors: native.py blob 201596c9aba8c372d1cd9beef2894b0d37b8170f (L107-120 prepare_rust inserts the Rust match; L116-119 script-only reason and _ => ""; L157-174 observations; L166 raises ValueError when bool(reason) != (status == "reject")); README.md blob 9636e68330cb4c40b197bd6c9b549fc04a9226ff (L81-86 rejection passing when expected error confirmed and report keeps both messages); test_native.py blob dcfb1ccea4666af297fe0f5ffb7f20ed4d8e213d (L78-82 asserts reject with empty reason raises ''unexpected''); results/2026-12-21.json blob 87f37357f9226ca8cf838674f28d405e0e8f36fd (104 rows, 46 rejects, 0 empty rbitcoin_error); results/p521-2026-12-21.json blob e4b89ddf9531854477d0afc4c470d71879f971d9 (153 rows, 72 rejects, 0 empty rbitcoin_error); compare.py blob 7588305ea9859a7aa272fe041ecaa347f32a5998 (L18-20 RUST source rbitcoin-org/rbitcoin e3b2f3ed..., not present in sources.txt). Blob ids recomputed with git hash-object.
  Ran check_prepare_rust.py (python3): modeled the inserted Rust match for Ok and for Script messages (normal, no txid suffix, empty, leading '' txid='', txid in middle) and a non-Script Err, fed each resulting VECTOR_RESULT line to the pinned native.observations() for a fixture expecting reject. Non-empty reasons returned {''b'': (''reject'', reason)}; empty reason (Script empty, leading '' txid='', non-Script Err) raised ValueError: rbitcoin: unexpected outcome for ''b''. The native test asserts the same empty-reason failure at L78-82 for implementation ''core''. Boundary: rust_test calls run() at native.py L149-154, which raises RuntimeError before observations if cargo test exits nonzero; whether rbitcoin''s own assertions pass on a non-Script error is not pinned.'
finder_confidence: 0.88
prior_art: 'GRV-121228 (TASK-149777) read native.py L157-174 and test_native.py and concluded differing non-empty rejection reasons (''reason'' vs ''mapped'') still count as rejected by both; it did not exercise a reject with an empty reason or prepare_rust''s non-Script arm. GRV-121311 and GRV-122045 are prior records on COD-hashstone-pr6-shared-vectors: GRV-121311 checks pq_script_assets.json decoding and harness failure paths, and GRV-122045 checks PrecomputedTransactionData witness handling; neither covers the rbitcoin VECTOR_RESULT reason seam. This check extends them by feeding the output of prepare_rust''s match arms into the pinned observations() and showing that a non-Script rejection emits an empty reason and triggers observations'' bool(reason) != (status == ''reject'') ValueError.'
follow_ups:
- title: Which ConsensusError variants can rbitcoin's verify_entry_input return for pinned fixtures?
  question: In the rbitcoin revision named by contrib/hashstone-vectors/compare.py (RUST e3b2f3ed59581627aeadb33c5d6021864a67823a) and edited at the path string in contrib/hashstone-vectors/native.py line 109, what variants does ConsensusError have, which can verify_entry_input return on the 104 and 153 published fixture rows and on the 168-row fixture at src/test/data/pq_script_assets.json, and do the test's own assertions fail before contrib/hashstone-vectors/native.py observations() is reached when the result is Err outside the Script variant?
  why: Settles whether the empty-reason path emitted by prepare_rust is reachable and whether observations() or the native test is the first to stop the run.
  targets:
  - IMP-hashstone-bitcoin
  - COD-hashstone-pr6-shared-vectors
  severity_guess: low
  suggested_kind: lead-research
- title: Does rbitcoin's Script error text always use one trailing ' txid=' suffix?
  question: In contrib/hashstone-vectors/native.py lines 116-119, prepare_rust cuts the rbitcoin rejection message at the first occurrence of ' txid='; for the rbitcoin revision pinned in contrib/hashstone-vectors/compare.py, can a ConsensusError::Script message be empty, contain ' txid=' before its trailing transaction-ID field, or omit that suffix, and what reason string results for every rejected fixture row?
  why: Determines whether the split produces an empty or truncated reason that observations() rejects or reports differently.
  targets:
  - COD-hashstone-pr6-shared-vectors
  - IMP-hashstone-bitcoin
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-interop
  path: contrib/hashstone-vectors/native.py
  blob: 201596c9aba8c372d1cd9beef2894b0d37b8170f
  lines: 107-120
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/229c3c2b3ffd91eaf25f9c2339451b49d7272f9a/contrib/hashstone-vectors/native.py#L107-L120
- pin: PIN-EXT-ext-hashstone-interop
  path: contrib/hashstone-vectors/native.py
  blob: 201596c9aba8c372d1cd9beef2894b0d37b8170f
  lines: 157-174
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/229c3c2b3ffd91eaf25f9c2339451b49d7272f9a/contrib/hashstone-vectors/native.py#L157-L174
- pin: PIN-EXT-ext-hashstone-interop
  path: contrib/hashstone-vectors/README.md
  blob: 9636e68330cb4c40b197bd6c9b549fc04a9226ff
  lines: 81-86
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/229c3c2b3ffd91eaf25f9c2339451b49d7272f9a/contrib/hashstone-vectors/README.md#L81-L86
- pin: PIN-EXT-ext-hashstone-interop
  path: contrib/hashstone-vectors/test_native.py
  blob: dcfb1ccea4666af297fe0f5ffb7f20ed4d8e213d
  lines: 78-82
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/229c3c2b3ffd91eaf25f9c2339451b49d7272f9a/contrib/hashstone-vectors/test_native.py#L78-L82
- pin: PIN-EXT-ext-hashstone-interop
  path: contrib/hashstone-vectors/results/2026-12-21.json
  blob: 87f37357f9226ca8cf838674f28d405e0e8f36fd
  lines: 1-728
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/229c3c2b3ffd91eaf25f9c2339451b49d7272f9a/contrib/hashstone-vectors/results/2026-12-21.json#L1-L728
- pin: PIN-EXT-ext-hashstone-interop
  path: contrib/hashstone-vectors/results/p521-2026-12-21.json
  blob: e4b89ddf9531854477d0afc4c470d71879f971d9
  lines: 1-1691
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/229c3c2b3ffd91eaf25f9c2339451b49d7272f9a/contrib/hashstone-vectors/results/p521-2026-12-21.json#L1-L1691
links:
- type: about
  target: COD-hashstone-pr6-shared-vectors
- type: cites
  target: GRV-121228
- type: cites
  target: GRV-121311
- type: cites
  target: GRV-122045
---

# prepare_rust drops non-Script rejection reasons, so observations raises ValueError

## What the text says

The comparison runner records each fixture's verdict and message from both implementations. The README says a rejection is a passing case when the native tests confirm the expected error, and that the report keeps both messages, omitting the transaction ID suffix from rbitcoin's message. The reporting function requires every rejected row to carry a non-empty reason.

## The issue

This is about the interop test runner, not SHRINCS itself. In contrib/hashstone-vectors/native.py, prepare_rust keeps the error text only for the Script error variant and emits an empty reason for every other error variant (lines 116-119). The reporting function observations raises ValueError when a rejected row has an empty reason (line 166). Any expected rejection that arrives as a non-Script error therefore stops the comparison as an unexpected outcome and its message is lost.

## Does it matter

The runner cannot record comparison results or rejection messages for future Hashstone or P2MR fixtures rejected by a transaction- or witness-level error outside the Script variant. The pinned result rows are unaffected today: all 46 hashcover and 72 P-521 rejected rows carry non-empty reasons.

## What would fix it

Format every rejection error variant into a non-empty reason in the Rust logging that prepare_rust inserts, or let observations accept a rejected row with an empty reason, so both sides agree on whether a reason is required.

## Words I introduce

- error variant: one alternative of the ConsensusError type selected by the Rust match in the inserted logging.

# Working notes for LSE-221377 (TASK-149489), baseline R4

## Question

`prepare_rust` records a non-empty reason only for `Err(ConsensusError::Script(s))` and emits
an empty string for all other `Err` variants. If `verify_entry_input` rejects a future Hashstone
or P2MR fixture via a non-Script error variant, does `observations` raise `ValueError` on
`bool(reason) != (status == "reject")`?

## Pinned material read

All paths under `PIN-EXT-ext-hashstone-interop`
(`bitcoin-hashstone/bitcoin` commit `229c3c2b3ffd91eaf25f9c2339451b49d7272f9a`):

| File | Lines | Blob SHA-1 (git hash-object) |
| --- | --- | --- |
| `contrib/hashstone-vectors/native.py` | 107-120, 157-174, 149-154 | `201596c9aba8c372d1cd9beef2894b0d37b8170f` |
| `contrib/hashstone-vectors/README.md` | 81-86 | `9636e68330cb4c40b197bd6c9b549fc04a9226ff` |
| `contrib/hashstone-vectors/test_native.py` | 78-82 | `dcfb1ccea4666af297fe0f5ffb7f20ed4d8e213d` |
| `contrib/hashstone-vectors/results/2026-12-21.json` | 1-728 | `87f37357f9226ca8cf838674f28d405e0e8f36fd` |
| `contrib/hashstone-vectors/results/p521-2026-12-21.json` | 1-1691 | `e4b89ddf9531854477d0afc4c470d71879f971d9` |
| `contrib/hashstone-vectors/compare.py` | 15-25 | `7588305ea9859a7aa272fe041ecaa347f32a5998` |
| `contrib/hashstone-vectors/test_reports.py` | 24-43 | `45fc7d3489b03ae0d44867066ed149f9776527af` |

`contrib/hashstone-vectors` does not appear in the `PIN-EXT-ext-hashstone-crypto` (PR 6,
`99618baa`) or `PIN-EXT-ext-hashstone-rest` (PR 7, `b469e9c9`) pin trees; it lives at the
interop commit `229c3c2b`, consistent with GRV-120850.

The rbitcoin tree named by `compare.py` `RUST` (`rbitcoin-org/rbitcoin` commit
`e3b2f3ed59581627aeadb33c5d6021864a67823a`) is not in `sources.txt`. Its `ConsensusError`
enum, `verify_entry_input`, and `pq_script_assets_match_core` assertions cannot be read here.

## Source facts (line by line)

`native.py` L107-120 (`prepare_rust`): L109 assigns `path` to `root /` plus a Rust
test file path string held in the pinned Python file itself (the target tree is not
in `sources.txt`). L110-120 inserts after
`let got = verify_entry_input(&job, index);`:

- L112-115: `label` is `"accept"` for `Ok(())`, `"reject"` for any `Err(_)`.
- L116-119: `reason` is `s.split(" txid=").next().unwrap_or_default()` only for
  `Err(ConsensusError::Script(s))`, and `""` for every other arm, including all other `Err`
  variants and `Ok(())`.
- L120: prints `VECTOR_RESULT\t{comment}\t{label}\t{reason}`.

`native.py` L157-174 (`observations`):

- L162: splits each `VECTOR_RESULT` line into `name, status, reason`.
- L165: `expected = "accept" if "success" in cases[name] else "reject"`.
- L166: `if status != expected or bool(reason) != (status == "reject"): raise ValueError(...)`.
  Therefore a line with `status == "reject"` and `reason == ""` fails because
  `bool("") == False != True`. Non-empty reasons for rejections pass L166.
- L168-169: Core additionally requires exact equality with the fixture `error`; rbitcoin
  does not.

`README.md` L81-86: "A rejection is a passing case when the native tests confirm the expected
error. Each implementation uses its own wording, so the report keeps both messages and omits
the transaction ID suffix from rbitcoin's message. A missing case, duplicate result or failed
assertion stops the run."

`test_native.py` L78-82 (`test_misreported_outcome_or_reason`): explicitly asserts that a
`("reject", "")` line raises `ValueError` matching `"unexpected"` for implementation `"core"`.
The same L166 test applies to implementation `"rbitcoin"`.

## Reproduction

Script: `check_prepare_rust.py` (kept in this folder). It:

1. Recomputes the git blob ids above.
2. Prints the pinned lines 107-120 and 157-174.
3. Models the exact Rust match arms and feeds each resulting `VECTOR_RESULT` line to the
   pinned `native.observations()` (imported read-only from the pin directory; no network).
4. Censuses the two pinned result files.

Output for a fixture `b` whose JSON has `failure`/`error` (so expected verdict is `reject`):

```
script nonempty              status='reject' reason='Invalid SHRINCS signature'  -> ok -> {'b': ('reject', 'Invalid SHRINCS signature')}
script nonempty no txid      status='reject' reason='Invalid SHRINCS signature'  -> ok -> {'b': ('reject', 'Invalid SHRINCS signature')}
script empty                 status='reject' reason=''                           -> ValueError: rbitcoin: unexpected outcome for 'b'
script leading txid          status='reject' reason=''                           -> ValueError: rbitcoin: unexpected outcome for 'b'
script with txid then suffix status='reject' reason='WITNESS_PROGRAM_MISMATCH'  -> ok -> {'b': ('reject', 'WITNESS_PROGRAM_MISMATCH')}
non-Script variant           status='reject' reason=''                           -> ValueError: rbitcoin: unexpected outcome for 'b'
```

Census of pinned rejected rows:

- `results/2026-12-21.json`: 104 rows, 46 rejects, 0 empty `rbitcoin_error`, 0 empty `core_error`.
- `results/p521-2026-12-21.json`: 153 rows, 72 rejects, 0 empty `rbitcoin_error`, 0 empty
  `core_error`.

So at the pinned results all current expected rejections arrive as `Script` messages with a
non-empty pre-`" txid="` text, and the fault does not fire today.

## Boundary / where verification stopped

- `rust_test` (L149-154) calls `run()` (L123-130), which raises `RuntimeError` when cargo test
  exits nonzero. `prepare_rust` logs before the normal assertions; if rbitcoin's own test
  assertions fail on a non-Script error, `run()` stops the process before `observations()` is
  called. Whether those assertions pass on a non-Script `ConsensusError` depends on the
  unpinned rbitcoin test.
- The `_ => ""` arm is also the arm that handles `Ok(())`, which legitimately needs an empty
  reason. From the pinned file alone we cannot prove whether `ConsensusError` has any variant
  other than `Script`; the enum is in the unpinned rbitcoin repository.
- What is settled from pinned text: on any `reject` line with an empty reason produced by the
  hook, `observations` L166 raises `ValueError`; and `prepare_rust` L116-119 produces exactly
  that line for every `Err` variant outside `ConsensusError::Script(s)`, as well as for a
  `Script` message that is empty or begins with `" txid="`.
- No upstream code was built or run; only the pinned Python reporting function and a model of
  the inserted Rust match were executed locally.

## Outcome rationale

The lead is a question only. The analysis shows a concrete inconsistency inside the pinned
reporting layer: `prepare_rust` drops the rejection reason for non-Script errors while
`observations` requires a non-empty reason on every rejection, and the README promises the
report keeps both implementations' messages and counts an expected rejection as passing. On
the named conditional path the runner stops with `ValueError: ... unexpected outcome` and the
message is lost. Filed as `finding` / `impl-bug`, severity `low`, because only the test
harness is affected, no consensus code changes, and current pinned fixtures do not trigger it.

## Prior records

- `GRV-121228` (TASK-149777) read `native.py` L157-174 and `test_native.py`; it verified that
  differing *non-empty* rejection reasons (`"reason"` vs `"mapped"`) still count as rejected
  by both. It did not test `prepare_rust`, an empty reason, or non-Script errors.
- `GRV-121311` and `GRV-122045` are prior records on `COD-hashstone-pr6-shared-vectors`;
  they cover `pq_script_assets.json` decoding and sighash/witness handling, not the
  `VECTOR_RESULT` reason seam.
- `GRV-120850` documented the archive pin map and that the interop harness lives only at
  `229c3c2b`.
- `GRV-121817`, `GRV-121401`, `GRV-120697`, `GRV-120244`, `GRV-120318`, `GRV-120658`, the
  required prior FND records, and the records in `context/records/` were read for overlap;
  none addresses this reason-handling path.

## Follow-ups

1. Determine the variants of rbitcoin's `ConsensusError` and whether
   `verify_entry_input` can return a non-Script variant on the published/PR 7 fixtures, and
   whether the native test assertions or `observations` fail first.
2. Determine whether rbitcoin's `ConsensusError::Script` message format always has a single
   trailing `" txid="` suffix and never an empty or earlier occurrence that the split in
   `prepare_rust` L117 would truncate or empty.


## Script check_prepare_rust.py

```python
#!/usr/bin/env python3
"""Reproduce the prepare_rust -> observations seam at PIN-EXT-ext-hashstone-interop.

Reads the pinned contrib/hashstone-vectors files and models the exact Rust match
arms inserted by prepare_rust (native.py L111-120), then passes each resulting
VECTOR_RESULT line to the pinned Python observations() function (L157-174).
No network, no contributor build.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

PIN = Path("pins/bitcoin-hashstone--bitcoin-229c3c2b3ffd91eaf25f9c2339451b49d7272f9a/contrib/hashstone-vectors")
FILES = ["native.py", "test_native.py", "test_reports.py", "compare.py", "README.md"]


def blob(path):
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()


print("== blob ids (git hash-object equivalent) ==")
for name in FILES:
    p = PIN / name
    subprocess.run(["git", "hash-object", str(p)], check=True)
    print(f"  {name}: sha1={blob(p)}")

native_text = (PIN / "native.py").read_text().splitlines()
print("\n== pinned prepare_rust hook (native.py L107-120) ==")
for i in range(106, 120):
    print(f"{i+1:4}: {native_text[i]}")

print("\n== pinned observations check (native.py L157-174) ==")
for i in range(156, 174):
    print(f"{i+1:4}: {native_text[i]}")

# Model the Rust snippet installed by prepare_rust:
#   let label = match &got { Ok(()) => "accept", Err(_) => "reject" };
#   let reason = match &got {
#       Err(ConsensusError::Script(s)) => s.split(" txid=").next().unwrap_or_default(),
#       _ => "",
#   };
def hook(got):
    if got == ("ok", None):
        return "accept", ""
    kind, msg = got
    if kind == "script":
        # Rust str::split(" txid=").next().unwrap_or_default()
        return "reject", msg.split(" txid=")[0]
    return "reject", ""


cases = {
    "b": {"failure": {"error": "Invalid SHRINCS signature"}},
}
variants = [
    ("script nonempty", ("script", "Invalid SHRINCS signature txid=deadbeef")),
    ("script nonempty no txid", ("script", "Invalid SHRINCS signature")),
    ("script empty", ("script", "")),
    ("script leading txid", ("script", " txid=deadbeef")),
    ("script with txid then suffix", ("script", "WITNESS_PROGRAM_MISMATCH txid=aa bb")),
    ("non-Script variant", ("other", "some transaction error")),
]

sys.path.insert(0, str(PIN))
import native  # noqa: E402  (pinned reporting layer, no network at import)

print("\n== hook output and observations() result for case 'b' (fixture expects reject) ==")
for name, got in variants:
    status, reason = hook(got)
    log = f"{native.PREFIX}b\t{status}\t{reason}\n"
    try:
        res = native.observations(log, cases, "rbitcoin")
        outcome = f"ok -> {res}"
    except ValueError as exc:
        outcome = f"ValueError: {exc}"
    print(f"  {name:28} status={status!r:8} reason={reason!r:45} bool(reason)={bool(reason)!s:5} -> {outcome}")

print("\n== pinned results: rejected rows and rbitcoin_error emptiness ==")
for fn in ["results/2026-12-21.json", "results/p521-2026-12-21.json"]:
    doc = json.loads((PIN / fn).read_text())
    rows = doc["results"]
    rejects = [r for r in rows if r["expected"] == "reject"]
    empty_rs = [r["case"] for r in rejects if not r.get("rbitcoin_error")]
    empty_core = [r["case"] for r in rejects if not r.get("core_error")]
    print(f"  {fn}: rows={len(rows)} rejects={len(rejects)} "
          f"empty_rbitcoin_error={len(empty_rs)} empty_core_error={len(empty_core)}")

print("\n== test_native.py L78-82 explicitly asserts reject + empty reason raises ==")
tn = (PIN / "test_native.py").read_text().splitlines()
for i in range(77, 82):
    print(f"{i+1:4}: {tn[i]}")
```
