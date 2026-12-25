---
id: "FND-197551"
type: "finding"
title: "bitcoin-tx sign empties the witness of an already signed P2MR input and prints the transaction with no error"
summary: "At b469e9c9, the sign command of bitcoin-tx replaces the complete witness of a signed P2MR input with an empty one when its leaf checks a non-empty signature, and reports nothing: its missing-amount guard tests the witness after it was emptied. Nodes reject the result."
authors: [83616987]
agent:
  tool: "claude-code"
  model: "claude"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  subagents:
    - tool: "claude-code"
      model: "claude"
      role: "analysis and draft (Claude Code subagent)"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-953015"
lease: "LSE-231165"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/sign.cpp"
    blob: "2eadb594a55c05ed5bae20d6632366d81e0d7e55"
    lines: "860-874"
    symbol: "DataFromTransaction: copies the witness (865), verifies with the four-argument checker that has no transaction data (869-874)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sign.cpp#L860-L874"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/sign.cpp"
    blob: "2eadb594a55c05ed5bae20d6632366d81e0d7e55"
    lines: "805-823"
    symbol: "ProduceSignature: only Taproot keeps an unsolved witness (805-810); 815 empties scriptWitness when no branch set witness"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sign.cpp#L805-L823"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/sign.cpp"
    blob: "2eadb594a55c05ed5bae20d6632366d81e0d7e55"
    lines: "663-665"
    symbol: "SignStep: WITNESS_V2_P2MR returns false (signing for P2MR not implemented)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sign.cpp#L663-L665"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/sign.cpp"
    blob: "2eadb594a55c05ed5bae20d6632366d81e0d7e55"
    lines: "925-929"
    symbol: "UpdateInput: writes scriptSig and scriptWitness back to the input"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sign.cpp#L925-L929"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/sign.cpp"
    blob: "2eadb594a55c05ed5bae20d6632366d81e0d7e55"
    lines: "752-754"
    symbol: "ProduceSignature: returns at once when the data is already complete"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sign.cpp#L752-L754"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "1874-1876"
    symbol: "CheckSchnorrSignature: HandleMissingData when txdata is null (same at 1897 for P-521 and 1922 for SHRINCS)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1874-L1876"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "1596-1597"
    symbol: "HandleMissingData: MissingDataBehavior::FAIL returns false"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1596-L1597"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2222-2251"
    symbol: "VerifyWitnessProgram P2MR branch: empty witness error (2225), leaf executed (2251)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2222-L2251"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/sign.cpp"
    blob: "2eadb594a55c05ed5bae20d6632366d81e0d7e55"
    lines: "1065-1086"
    symbol: "SignTransaction, for contrast: verifies after UpdateInput and records an input error"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sign.cpp#L1065-L1086"
links:
  - type: "about"
    target: "COD-hashstone-postmerge-core-callers"
  - type: "about"
    target: "COD-hashstone-pr7-p2mr-witness"
  - type: "about"
    target: "IMP-hashstone-bitcoin"
  - type: "cites"
    target: "GRV-121696"
    note: "Parent record: SignStep refuses P2MR by design; it asked whether callers keep existing witnesses when signing fails."
  - type: "cites"
    target: "FND-193579"
    note: "Related, not a duplicate: the same loss through combinerawtransaction, a different entry point. It does not name bitcoin-tx."
  - type: "cites"
    target: "FND-186001"
    note: "Related, not a duplicate: the same sign.cpp mechanism through SignTransaction (signrawtransactionwithkey and signrawtransactionwithwallet), which reports an input error. It does not name bitcoin-tx."
  - type: "cites"
    target: "FND-189834"
    note: "Related, not a duplicate: signrawtransactionwithkey and signrawtransactionwithwallet, with the empty-witness error."
  - type: "cites"
    target: "FND-190070"
    note: "Related, not a duplicate: SignTransaction, which records an error for the input."
  - type: "cites"
    target: "FND-021969"
    note: "Accepted precedent at low: its decision ruled a different entry point (combinerawtransaction) not a duplicate of the SignTransaction finding."
  - type: "cites"
    target: "GRV-123140"
    note: "Null result: SignPSBTInput keeps a finalized P2MR witness; the PSBT paths do not lose it."
  - type: "cites"
    target: "GRV-126369"
    note: "Null result: signrawtransactionwithkey reports the empty-witness error and walletprocesspsbt returns the PSBT unchanged."
finding_type: "impl-bug"
claim: "In bitcoin-hashstone/bitcoin PR 7 at b469e9c94093, `bitcoin-tx sign=` (MutateTxSign, src/bitcoin-tx.cpp blob 1e15b5028d5c, L674-696) replaces the complete witness of a native P2MR input, whose prevout is given in prevtxs and whose leaf checks at least one non-empty Schnorr, P-521 or SHRINCS signature, with an empty witness, and prints the transaction with no error. DataFromTransaction (sign.cpp L860-874) copies the witness but verifies it with a checker that has no transaction data (L869), so each non-empty signature check fails (interpreter.cpp L1875, L1897, L1922; L1596-1597) and the data is not complete. ProduceSignature then runs (bitcoin-tx.cpp L686-687): SignStep returns false for WITNESS_V2_P2MR (sign.cpp L663-665), no branch at L773-813 sets sigdata.witness for it, and L815 empties scriptWitness. The missing-amount check at bitcoin-tx.cpp L689 tests that emptied witness, so it never fires for such an input, and UpdateInput (L693; sign.cpp L925-929) writes the empty witness. The loop has no verification and no error list. It does not happen when the P2MR prevout is not in prevtxs (L677-680), when SIGHASH_SINGLE has no output at the input's index (L686: ProduceSignature is skipped and the copied witness is written back), or when the witness passes the standard flags without spent-output data, as a leaf that checks no non-empty signature and uses no discouraged leaf version, key type or opcode does (DataFromTransaction returns complete and ProduceSignature returns at sign.cpp L754)."
targets: ["COD-hashstone-postmerge-core-callers", "COD-hashstone-pr7-p2mr-witness", "IMP-hashstone-bitcoin"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a deviation with no plausible path to a broken property. The tool returns a transaction that nodes reject (empty witness for a witness program, interpreter.cpp L2225), silently; the user's own signed copy is not changed (inferred: the tool prints a new transaction), so no funds or keys are at risk. The same consequence through combinerawtransaction was ruled valid low in another repository (FND-021969) and is claimed low here (FND-193579)."
assumptions:
  - "The user passes the P2MR prevout in prevtxs, as the sign command needs for any input it handles (bitcoin-tx.cpp L608-609, L677-680)."
  - "The witness is complete and valid and its leaf checks at least one non-empty signature, as every signed spend of a P2MR leaf with a key does (inferred)."
evidence: "Read at b469e9c94093: src/bitcoin-tx.cpp L578-697 (blob 1e15b5028d5c, not a listed path of the pin); src/script/sign.cpp L643-670, L752-824, L860-946 and L1032-1093; src/script/interpreter.cpp L370-412, L1590-1600, L1856-1925 and L2218-2255; src/script/interpreter.h L360-368; src/policy/policy.h L100-125. The script below checks the four blob ids and reports from the source text which branch each step takes. Searched with git grep at the pin for bitcoin-tx, MutateTxSign, ProduceSignature, DataFromTransaction and UpdateInput across src, src/test (with data and fuzz), src/wallet/test, src/bench, test/functional and test/util. Nothing from the pinned tree was built or run."
evidence_receipts:
  - claim: "DataFromTransaction verifies the existing witness with a checker that has no transaction data, so a non-empty Schnorr, P-521 or SHRINCS check fails and the data is not complete."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read from the pinned C++ and checked by the script below; not run."
  - claim: "ProduceSignature sets witness for no P2MR branch and empties scriptWitness at L815."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "The script lists every line that sets sigdata.witness in ProduceSignature with the types named in its branch condition; none names WITNESS_V2_P2MR. Not run."
  - claim: "Without transaction data the Schnorr, P-521 and SHRINCS checks return HandleMissingData, which is false for FAIL."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Read at L1875, L1897, L1922 and L1596-1597; the script finds each line. Not run."
  - claim: "Taproot, in contrast, keeps an existing witness it cannot replace."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Read at sign.cpp L805-810 only; the Taproot case in bitcoin-tx was not run."
finder_confidence: 0.85
prior_art: "FND-186001, FND-189834 and FND-190070 report the loss through SignTransaction (signrawtransactionwithkey, signrawtransactionwithwallet), which verifies afterwards and reports an input error. FND-193579 (and FND-188673, in an open pull request) report it through combinerawtransaction. None names bitcoin-tx. FND-021969 is the accepted low precedent; its decision treated another entry point as not a duplicate. GRV-122368 traced DataFromTransaction and left this tool as an open question. GRV-123140 and GRV-126369 found that the PSBT paths keep the witness. Searches for bitcoin-tx sign P2MR witness, MutateTxSign, third signing loop bitcoin-tx and bitcoin-tx erases witness found no finding on this tool. GRV-125306 traced bitcoin-tx sign for 0xc2 leaves and did not consider an existing witness."
follow_ups: []
---

# bitcoin-tx sign empties the witness of an already signed P2MR input and prints the transaction with no error

## What the text says

The node ships an offline tool, bitcoin-tx, whose sign command adds signatures to a raw transaction. For each input it reads the witness already there, tries to sign, and writes the result back. Where the shared signing code cannot sign a Taproot input, it keeps the witness that input already had.

## The issue

P2MR inputs get no such care. Before signing, the tool checks the existing witness without the spent-output data that P2MR signatures need, so a signed P2MR input never counts as complete. The signer then refuses P2MR and empties the witness, and the tool writes the empty witness back. It prints the transaction and reports nothing. Its check for a missing amount looks at the witness after it was emptied, so that check never fires for such an input.

## Does it matter

A little. Someone who signs their P2MR input first and then uses the tool to sign another input gets back a transaction that nodes reject, with no warning. Their own signed copy is unchanged, so nothing is lost for good, but the cause is hard to find.

## What would fix it

Let the shared signing code keep an existing P2MR witness it cannot replace, as it does for Taproot, or check the existing witness with the spent outputs. One such change in the shared code would also cover the other signing commands that lose the witness the same way.

## Words I introduce

- **Signed P2MR input:** an input that spends a native 32-byte version 2 witness program (P2MR), whose witness is complete and valid, and whose leaf checks at least one non-empty signature.

## Technical details

Line numbers are for `bitcoin-hashstone/bitcoin` PR 7 at `b469e9c94093`. `src/bitcoin-tx.cpp` (blob `1e15b5028d5c`) is not a listed path of the pin, so it is named here and not pinned; every pinned line is in `src/script/sign.cpp` or `src/script/interpreter.cpp`.

### Where the witness is lost

The sign loop of `MutateTxSign` is `bitcoin-tx.cpp` L674-696. For a signed P2MR input:

1. L612-653 turn each `prevtxs` entry into a coin; its amount is `MAX_MONEY` unless `amount` is given (L648-651). L677-680 skip an input only when its coin is missing.
2. L684 calls `DataFromTransaction`. It copies the input's witness (`sign.cpp` L865) and verifies it with `MutableTransactionSignatureChecker` built from four arguments (L869). That constructor sets `txdata` to null (`interpreter.h` L365). The P2MR branch runs the leaf (`interpreter.cpp` L2222-2251, under `STANDARD_SCRIPT_VERIFY_FLAGS`, which include `SCRIPT_VERIFY_P2MR`, `policy.h` L109 and L118). Each non-empty Schnorr, P-521 or SHRINCS check returns `HandleMissingData` without transaction data (L1875, L1897, L1922), which is false for `FAIL` (L1596-1597). So `VerifyScript` fails and the data is not complete (`sign.cpp` L871-874).
3. L686-687 call `ProduceSignature`. `SignStep` returns false for `WITNESS_V2_P2MR` (`sign.cpp` L663-665). The branches that set `sigdata.witness` name `WITNESS_V0_KEYHASH` (L773), `WITNESS_V0_SCRIPTHASH` (L783), `WITNESS_V1_TAPROOT` (L805) and solved `WITNESS_UNKNOWN` (L811), so none applies, and L815 empties `scriptWitness`.
4. L689-691 throw "Missing amount" only when the amount is `MAX_MONEY` and `sigdata.scriptWitness` is not empty. The witness is already empty, so the check does not fire for this input, whether or not an amount was given.
5. L693 `UpdateInput` writes the empty witness and scriptSig into the input (`sign.cpp` L925-929). L696 returns the transaction. The loop has no `VerifyScript` call and no error list (script below).

The printed transaction fails with `SCRIPT_ERR_WITNESS_PROGRAM_WITNESS_EMPTY` (`interpreter.cpp` L2225) when a node checks it.

### When it does not happen

- The P2MR prevout is not given in `prevtxs`: L677-680 skip the input and leave it as it is.
- `SIGHASH_SINGLE` with no output at the input's index: L686 skips `ProduceSignature`, and L693 writes back the witness copied at `sign.cpp` L865.
- The witness passes the standard flags without spent-output data, as a leaf that checks no non-empty signature and uses no discouraged leaf version, key type or opcode does (an empty signature skips the check, `interpreter.cpp` L381-382 and L401-411): `DataFromTransaction` returns complete (`sign.cpp` L871-873) and `ProduceSignature` returns at L754.
- A Taproot input in the same loop keeps its witness: L805-810 set `sigdata.witness` whether or not signing succeeded. If its amount is not given, L689 then stops the command with the missing-amount error.

### How it differs from the signing RPCs

`SignTransaction` (`sign.cpp` L1032-1093), behind `signrawtransactionwithkey` and `signrawtransactionwithwallet`, loses the witness by the same steps (L1065-1068), but then verifies the input (L1077) and records an error for it (L1080-1085), so the caller is told. `combinerawtransaction` loses it through `MergeSignatureData` and returns no error. `bitcoin-tx` has the same silent result as the combiner, through a different entry point, and in addition its missing-amount guard is passed. The PSBT paths keep the witness: `SignPSBTInput` returns early for a finalized input or, when that check fails, treats the final witness as complete (`psbt.cpp` L652-653, L296-301), as GRV-123140 found.

### Scope

`bitcoin-tx` is not an RPC path, so checker Rule B1 (`src/rpc` only) does not apply. It reaches the loss through `src/script/sign.cpp`, a listed path of the pin, The same lines also empty witnesses before PR 7: at its base 99618baa (PIN-EXT-ext-hashstone-crypto, same `bitcoin-tx.cpp` blob `1e15b5028d5c`, so PR 7 did not change it), `solver.cpp` L175 classifies every version 2 program as `WITNESS_UNKNOWN`, and `sign.cpp` L809-813 there empty its witness. PR 7 makes P2MR spends standard and valid (`policy.h` L109), so signed P2MR inputs now exist in normal use, and it gives `SignStep` a P2MR case but no keep-the-witness branch like Taproot's (L805). This is inherited code whose effect P2MR changes; such defects are usually low.

### The strongest case against this finding

P2MR signing is openly not implemented (`sign.cpp` L664), so a reader could call the tool unsupported for P2MR. But the input in question is not being signed: its witness is already complete, and the tool's job for it is to leave it alone, as it does for Taproot. It removes the witness without a message, and its own missing-amount guard, which would have stopped a witness input without an amount, is passed because the witness is gone. A second objection is that this is the same defect as the `SignTransaction` findings, since one change at `sign.cpp` L805 could fix both (inferred). The decision on FND-021969 treated a different entry point with a different consequence as a separate finding, and none of those records names this tool or its silent result.

### Tests

`git grep` at the pin finds no test that runs `bitcoin-tx` or `MutateTxSign` on a P2MR input: no file under `test/functional`, `test/util`, `src/test` (with data and fuzz), `src/wallet/test` or `src/bench` that names `bitcoin-tx` also names P2MR, `WITNESS_V2` or 0xc2.

### Limits

Nothing was built or run. The chain is from reading the pinned source, and the script below checks it against the source text. The behaviour of a running `bitcoin-tx` (exact output, exit code) is inferred from that reading.

### Relation to earlier records

GRV-121696, the parent, found that `SignStep` refuses P2MR by design and asked whether callers keep existing witnesses. FND-186001, FND-189834 and FND-190070 report the loss through `SignTransaction`, which reports an input error. FND-193579 reports it through `combinerawtransaction` for a complete witness; FND-188673, still in an open pull request, reports it there for partial 0xc2 witnesses. FND-021969, accepted at low, is the same combiner loss in another repository; its decision says it is not a duplicate of the `SignTransaction` finding because it covers a different RPC. GRV-122368 traced `DataFromTransaction` and its open follow-up asks whether this tool erases a supplied witness; this record answers it. GRV-123140 and GRV-126369 found that the PSBT paths keep the witness or leave the PSBT unchanged.

## Subagent verification

A Claude Code subagent read the pinned files listed under `evidence`, traced every caller of `ProduceSignature`, `SignTransaction`, `SignPSBTInput`, `FinalizePSBT` and `UpdateInput` at the pin, searched the tests, read the earlier records through the platform's search and get tools, wrote and ran the script below, and drafted this record. A second claude subagent, working as an independent check, traced the loss itself before opening the draft, compared `bitcoin-tx.cpp` and the version 2 handling at the PR 7 base, re-ran the script and checked every statement and cited record; its corrections are applied. The operator checked the deciding lines against the pins: `bitcoin-tx.cpp` L684-694 and its blob at both commits, `solver.cpp` L175 and `sign.cpp` L809-813 at 99618baa, and `sign.cpp` L805-806 and `policy.h` L109 at b469e9c9.

## Reproduction script

Standard library only; it reads the pinned checkout's source text, checks the blob ids and prints line numbers and answers, not code. Run as `python3 -I check_bitcoin_tx_sign.py <checkout at b469e9c9>`.

```python
#!/usr/bin/env python3
"""Read-only check, from the pinned source text, of how `bitcoin-tx sign=` treats a signed P2MR input.

Usage: python3 -I check_bitcoin_tx_sign.py <checkout of bitcoin-hashstone/bitcoin at b469e9c9>
Standard library only. Builds and runs nothing from the tree. Prints line numbers and yes/no answers, not code.
"""
import hashlib
import re
import sys
from pathlib import Path

BLOBS = {
    "src/script/sign.cpp": "2eadb594a55c05ed5bae20d6632366d81e0d7e55",
    "src/script/interpreter.cpp": "49112ff94aa1f95e4c4afdda35a0b3d1d7162330",
    "src/script/interpreter.h": "f4d6ea0391e301f09bc3eb04680e8da3b3a525ab",
    "src/bitcoin-tx.cpp": "1e15b5028d5c46302db981f43135a7043f07ad7c",
}


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def lines_of(root: Path, rel: str):
    data = (root / rel).read_bytes()
    got = blob_id(data)
    print(f"{rel}: blob {got[:12]} {'matches the pin' if got == BLOBS[rel] else 'DOES NOT MATCH ' + BLOBS[rel][:12]}")
    return data.decode().split("\n")


def find(lines, pattern, start=1, stop=None):
    stop = stop or len(lines)
    return [n for n in range(start, stop + 1) if re.search(pattern, lines[n - 1])]


def main():
    root = Path(sys.argv[1])
    sign = lines_of(root, "src/script/sign.cpp")
    interp = lines_of(root, "src/script/interpreter.cpp")
    interp_h = lines_of(root, "src/script/interpreter.h")
    btx = lines_of(root, "src/bitcoin-tx.cpp")
    print()

    # 1. SignStep refuses P2MR.
    p2mr_case = find(sign, r"case TxoutType::WITNESS_V2_P2MR:", 649, 670)
    ret_false = find(sign, r"return false;", p2mr_case[0], p2mr_case[0] + 2) if p2mr_case else []
    print(f"SignStep: WITNESS_V2_P2MR case at {p2mr_case}, returns false at {ret_false}")

    # 2. ProduceSignature: which branches set sigdata.witness, and the reset.
    ps = find(sign, r"^bool ProduceSignature\(")[0]
    ps_end = find(sign, r"^}", ps)[0]
    print(f"ProduceSignature spans L{ps}-{ps_end}; complete shortcut at {find(sign, r'if \(sigdata.complete\) return true;', ps, ps + 3)}")
    for n in find(sign, r"sigdata\.witness = true;", ps, ps_end):
        cond = next(m for m in range(n, ps - 1, -1) if re.search(r"if \(.*whichType ==", sign[m - 1]))
        types = re.findall(r"TxoutType::(\w+)", sign[cond - 1])
        print(f"  sets witness at L{n}, under the condition at L{cond}: {types}")
    named = {t for n in find(sign, r"if \(", ps, ps_end) for t in re.findall(r"TxoutType::(\w+)", sign[n - 1])}
    print(f"  WITNESS_V2_P2MR named in any ProduceSignature condition: {'yes' if 'WITNESS_V2_P2MR' in named else 'no'}")
    print(f"  scriptWitness emptied when witness is false: {find(sign, r'if \(!sigdata.witness\) sigdata.scriptWitness = \{\};', ps, ps_end)}")

    # 3. DataFromTransaction verifies with a checker that has no transaction data.
    dft = find(sign, r"^SignatureData DataFromTransaction\(")[0]
    chk = find(sign, r"MutableTransactionSignatureChecker tx_checker\(", dft, dft + 12)
    args = sign[chk[0] - 1].split("(", 1)[1].count(",") + 1 if chk else 0
    four_arg_ctor = find(interp_h, r"GenericTransactionSignatureChecker\(const T\* txToIn, unsigned int nInIn, const CAmount& amountIn, MissingDataBehavior mdb\).*txdata\(nullptr\)")
    print(f"DataFromTransaction L{dft}: copies the witness at {find(sign, r'data.scriptWitness = tx.vin\[nIn\].scriptWitness;', dft, dft + 6)}; "
          f"checker at {chk} takes {args} arguments; the {args}-argument constructor sets txdata to null at interpreter.h {four_arg_ctor}; "
          f"complete only if VerifyScript passes at {find(sign, r'if \(VerifyScript\(', dft, dft + 12)}")

    # 4. Without transaction data, each non-empty signature check fails.
    for name in ("CheckSchnorrSignature", "CheckP521Signature", "CheckShrincsSignature"):
        start = find(interp, rf"::{name}\(")[0]
        hit = find(interp, r"if \(!this->txdata\) return HandleMissingData\(m_mdb\);", start, start + 25)
        print(f"interpreter.cpp {name} (L{start}): missing transaction data handled at {hit}")
    fail = find(interp, r"case MissingDataBehavior::FAIL:")
    print(f"  MissingDataBehavior::FAIL at {fail}, then 'return false' at {find(interp, r'return false;', fail[0], fail[0] + 1)}")
    print(f"  empty signatures skip the check (success = !sig.empty()) at {find(interp, r'success = !sig.empty\(\);', 370, 390)}")
    print(f"  P2MR branch at {find(interp, r'witversion == 2 && program.size\(\) == WITNESS_V2_P2MR_SIZE')}, "
          f"empty witness error at {find(interp, r'SCRIPT_ERR_WITNESS_PROGRAM_WITNESS_EMPTY', 2222, 2226)}")

    # 5. bitcoin-tx sign loop: order of calls, and what it reports.
    loop = find(btx, r"// Sign what we can:")[0]
    end = find(btx, r"^\s*tx = mergedTx;", loop)[0]
    order = [(label, find(btx, pat, loop, end)) for label, pat in (
        ("skip if the coin is missing", r"if \(coin.IsSpent\(\)\)"),
        ("DataFromTransaction", r"DataFromTransaction\("),
        ("SIGHASH_SINGLE guard", r"if \(!fHashSingle \|\| \(i < mergedTx.vout.size\(\)\)\)"),
        ("ProduceSignature", r"ProduceSignature\("),
        ("missing-amount check on sigdata.scriptWitness", r"amount == MAX_MONEY && !sigdata.scriptWitness.empty\(\)"),
        ("UpdateInput", r"UpdateInput\(txin, sigdata\)"),
        ("VerifyScript", r"VerifyScript\("),
        ("any error list", r"input_errors|errors\["),
    )]
    print(f"bitcoin-tx.cpp sign loop L{loop}-{end}:")
    for label, hits in order:
        print(f"  {label}: {hits if hits else 'none'}")
    print(f"  amount defaults to MAX_MONEY unless given: {find(btx, r'newcoin.out.nValue = MAX_MONEY;')}")

    # 6. SignTransaction in sign.cpp, for contrast: it verifies after UpdateInput and records an error.
    st = find(sign, r"^bool SignTransaction\(")[0]
    st_end = find(sign, r"^}", st)[0]
    print(f"sign.cpp SignTransaction L{st}-{st_end}: UpdateInput {find(sign, r'UpdateInput\(txin, sigdata\)', st, st_end)}, "
          f"VerifyScript {find(sign, r'VerifyScript\(', st, st_end)}, input_errors set at {find(sign, r'input_errors\[i\] =', st, st_end)}")

    # 7. Outcome per case, from the facts above.
    print("\nOutcome for one input, by reading:")
    cases = [
        ("P2MR, leaf checks a non-empty signature", False, True, False),
        ("P2MR, leaf checks no non-empty signature", True, True, False),
        ("P2MR, SIGHASH_SINGLE, no output at the index", False, False, False),
        ("P2TR, script path with a signature (contrast)", False, True, True),
    ]
    for label, complete_in_dft, produce_runs, branch_sets_witness in cases:
        if complete_in_dft:
            result = "kept (complete shortcut)"
        elif not produce_runs:
            result = "kept (ProduceSignature not called)"
        elif branch_sets_witness:
            result = "kept (branch sets witness)"
        else:
            result = "EMPTIED; missing-amount check sees an empty witness; no error"
        print(f"  {label:48s} -> {result}")


if __name__ == "__main__":
    main()
```

Output at the pin:

```text
src/script/sign.cpp: blob 2eadb594a55c matches the pin
src/script/interpreter.cpp: blob 49112ff94aa1 matches the pin
src/script/interpreter.h: blob f4d6ea0391e3 matches the pin
src/bitcoin-tx.cpp: blob 1e15b5028d5c matches the pin

SignStep: WITNESS_V2_P2MR case at [663], returns false at [665]
ProduceSignature spans L752-824; complete shortcut at [754]
  sets witness at L780, under the condition at L773: ['WITNESS_V0_KEYHASH']
  sets witness at L803, under the condition at L783: ['WITNESS_V0_SCRIPTHASH']
  sets witness at L806, under the condition at L805: ['WITNESS_V1_TAPROOT']
  sets witness at L812, under the condition at L811: ['WITNESS_UNKNOWN']
  WITNESS_V2_P2MR named in any ProduceSignature condition: no
  scriptWitness emptied when witness is false: [815]
DataFromTransaction L860: copies the witness at [865]; checker at [869] takes 4 arguments; the 4-argument constructor sets txdata to null at interpreter.h [365]; complete only if VerifyScript passes at [871]
interpreter.cpp CheckSchnorrSignature (L1856): missing transaction data handled at [1875]
interpreter.cpp CheckP521Signature (L1884): missing transaction data handled at [1897]
interpreter.cpp CheckShrincsSignature (L1906): missing transaction data handled at [1922]
  MissingDataBehavior::FAIL at [1596], then 'return false' at [1597]
  empty signatures skip the check (success = !sig.empty()) at [381]
  P2MR branch at [2222], empty witness error at [2225]
bitcoin-tx.cpp sign loop L674-696:
  skip if the coin is missing: [678]
  DataFromTransaction: [684]
  SIGHASH_SINGLE guard: [686]
  ProduceSignature: [687]
  missing-amount check on sigdata.scriptWitness: [689]
  UpdateInput: [693]
  VerifyScript: none
  any error list: none
  amount defaults to MAX_MONEY unless given: [648]
sign.cpp SignTransaction L1032-1093: UpdateInput [1068], VerifyScript [1077], input_errors set at [1059, 1072, 1080, 1083, 1085]

Outcome for one input, by reading:
  P2MR, leaf checks a non-empty signature          -> EMPTIED; missing-amount check sees an empty witness; no error
  P2MR, leaf checks no non-empty signature         -> kept (complete shortcut)
  P2MR, SIGHASH_SINGLE, no output at the index     -> kept (ProduceSignature not called)
  P2TR, script path with a signature (contrast)    -> kept (branch sets witness)
```
