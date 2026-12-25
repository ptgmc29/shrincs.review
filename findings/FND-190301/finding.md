---
id: FND-190301
type: finding
title: GetScriptForDestination omits the 2-40 byte witness program check EncodeDestination makes
summary: At hashstone-rest b469e9c9 the WitnessUnknown visitor builds a script from any stored version and program without the 2-40 byte check EncodeDestination and DecodeDestination enforce; direct construction yields nonstandard scripts while IsValidDestination stays true.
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
task: TASK-149347
lease: LSE-221442
finding_type: impl-bug
claim: At bitcoin-hashstone/bitcoin commit b469e9c9409301429f46a1fbeda005df702e7ca0 (PIN-EXT-ext-hashstone-rest), GetScriptForDestination's WitnessUnknown visitor in the addresstype source at lines 151-154 performs no version or program-length validation, while sibling destination functions EncodeDestination in the key I/O source at lines 70-80 and DecodeDestination in the same source at lines 189-200 enforce version 1-16 and program length 2-40. A WitnessUnknown constructed directly through the public constructors in the addresstype header at lines 101-102 with a program outside 2-40 bytes makes GetScriptForDestination emit a script that fails CScript::IsWitnessProgram and is classified NONSTANDARD, even though EncodeDestination returns an empty string and IsValidDestination returns true.
targets:
- COD-hashstone-postmerge-core-callers
- COD-hashstone-pr7-p2mr-witness
- IMP-hashstone-bitcoin
claimed_severity: low
severity_argument: A direct C++ caller that constructs WitnessUnknown with a program length outside 2 to 40 bytes receives a scriptPubKey from GetScriptForDestination that fails IsWitnessProgram, is classified NONSTANDARD by Solver, and is rejected by IsStandard and IsStandardTx, while IsValidDestination still returns true and EncodeDestination returns an empty string for the same destination. All current in-tree production callers build the value through DecodeDestination or Solver and stay in range, so reachable impact today is limited to direct or future callers; low under the interface-validation rule for a check one sibling destination function makes and another with the same requirement omits.
assumptions:
- 'The pinned files are read as given: PIN-EXT-ext-hashstone-rest b469e9c9409301429f46a1fbeda005df702e7ca0, PIN-EXT-ext-hashstone-bips 621d3bb8e3ccf8643a1313177a997361cb538d52, PIN-R4-net-node d8b78453361927175ce9c3c4465bd9294659f26a.'
- The lead's subject is a CTxDestination WitnessUnknown constructed directly in C++ outside DecodeDestination and Solver, as the question states.
- The upstream Bitcoin Core tree was not built or run; a standalone Python model read the pinned sources, asserted exact lines and blob hashes, and reproduced the serialization and classification paths.
evidence: 'Pinned blobs recomputed with git hash-object at PIN-EXT-ext-hashstone-rest: the addresstype C++ source (path src/addresstype, extension cpp) e2aac340b29a05e1b61fc8a00534c39633a5303f, the addresstype header fc85ed0795c43fabc9a85329b495ae097f7c468e, the key I/O C++ source (path src/key_io, extension cpp) d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e, the solver C++ source under src/script/ (basename solver, extension cpp) cf883f7a0f91f0a81babf2a171e44040fabef0c5, the script C++ source under src/script/ (basename script, extension cpp) a23b3433484458fd0d57a14415bee5b0669fd0fb, the script header 9d407e51e512387b7d75fb900999019b4e401f04, the interpreter header f4d6ea0391e301f09bc3eb04680e8da3b3a525ab, the policy C++ source under src/policy/ (basename policy, extension cpp) 01237ac2bc6fff7d49be3bd63947d9928ef50ec7; PIN-EXT-ext-hashstone-bips bip-0360.mediawiki 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b. Read the addresstype source L48-110 (ExtractDestination), L151-154 (WitnessUnknown visitor),
  L166-178 (ValidDestinationVisitor, GetScriptForDestination, IsValidDestination); the addresstype header L94-105 (WitnessUnknown constructors and accessors); the key I/O source L70-80 (DestinationEncoder WitnessUnknown version and program bounds), L189-200 (DecodeDestination version and program bounds); the script source L258-274 (IsWitnessProgram 2-40 byte program definition and 4-42 byte script check); the solver source L157-182 (witness branch classification); the policy source L81-99 and L139-144 (IsStandard/IsStandardTx reject NONSTANDARD); bip-0360.mediawiki L191-205 (P2MR v2 32-byte witness program). Ran check_bounds.py with python3: source assertions and all 10 boundary rows passed; version 2 program lengths 0, 1, 41, 76 gave scripts 5200, 5201ab, 5229+41 bytes, 524c4c+76 bytes, iswitness False, Solver NONSTANDARD, EncodeDestination False, IsValidDestination True; lengths 2, 20, 31, 40 gave WITNESS_UNKNOWN and length 32 gave WITNESS_V2_P2MR, with EncodeDestination True. Also compared
  the same functions at PIN-R4-net-node d8b78453 (blobs e5bec305, 79fcf3d1, 94964bdd, 2fa9f5d7, 4097d13d, 08cd18f2, edd29121, 5b73ce16) and found the relevant logic unchanged.'
finder_confidence: 0.94
prior_art: GRV-122030 verified only the valid 32-byte version 2 round trip and left out-of-range program lengths as a follow-up; GRV-122039 enumerated CTxDestination consumers and recorded the CScriptVisitor rebuild without testing out-of-range lengths; GRV-121140 checked exact-byte test assertions, not bounds; GRV-121232 traced DecodeDestination checksum and version checks. This check differs by testing 0-, 1-, 2-, 20-, 31-, 32-, 33-, 40-, 41-, and 76-byte programs at the hashstone-rest pin and comparing GetScriptForDestination, IsWitnessProgram, Solver, EncodeDestination, and IsValidDestination. GRV-100858, GRV-105843, GRV-095826, and GRV-044647 at the earlier net-node pin recorded the same factual behavior (unchecked visitor, NONSTANDARD output, bounded production constructors) and concluded no defect because callers bound the constructors; this record differs by filing the omitted check as a low-severity interface-validation defect at the hashstone PR7 baseline, where sibling EncodeDestination
  rejects the same out-of-range destinations.
follow_ups:
- title: Would adding witness-program bounds to the WitnessUnknown visitor break a pinned test?
  question: In bitcoin-hashstone/bitcoin at b469e9c9409301429f46a1fbeda005df702e7ca0, does any pinned test or fuzz helper in src/test/script_standard_tests.cpp, src/test/transaction_tests.cpp, or src/test/fuzz/util.cpp construct a WitnessUnknown with a version outside 1 to 16 or a program length outside 2 to 40 bytes and pass it to GetScriptForDestination?
  why: The suggested fix adds the EncodeDestination guard to src/addresstype.cpp lines 151-154; if a pinned test constructs an out-of-range destination, the fix must choose between assertion and empty script and add a regression case.
  targets:
  - COD-hashstone-postmerge-core-callers
  - COD-hashstone-pr7-p2mr-witness
  severity_guess: informational
  suggested_kind: lead-research
- title: Do pinned tests pin EncodeDestination's rejection of out-of-range WitnessUnknown?
  question: In bitcoin-hashstone/bitcoin at b469e9c9409301429f46a1fbeda005df702e7ca0, do src/test/script_standard_tests.cpp or src/test/transaction_tests.cpp assert that EncodeDestination returns an empty string for a WitnessUnknown whose version is outside 1 to 16 or whose program length is outside 2 to 40 bytes?
  why: EncodeDestination's guard at src/key_io.cpp lines 70-80 is the sibling validation this finding cites; if no pinned test exercises it, a regression could restore the asymmetry unnoticed.
  targets:
  - COD-hashstone-postmerge-core-callers
  - IMP-hashstone-bitcoin
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: src/addresstype.cpp
  blob: e2aac340b29a05e1b61fc8a00534c39633a5303f
  lines: 151-154
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/addresstype.cpp#L151-L154
- pin: PIN-EXT-ext-hashstone-rest
  path: src/addresstype.cpp
  blob: e2aac340b29a05e1b61fc8a00534c39633a5303f
  lines: 166-168
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/addresstype.cpp#L166-L168
- pin: PIN-EXT-ext-hashstone-rest
  path: src/addresstype.h
  blob: fc85ed0795c43fabc9a85329b495ae097f7c468e
  lines: 101-102
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/addresstype.h#L101-L102
- pin: PIN-EXT-ext-hashstone-rest
  path: src/key_io.cpp
  blob: d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e
  lines: 70-80
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/key_io.cpp#L70-L80
- pin: PIN-EXT-ext-hashstone-rest
  path: src/key_io.cpp
  blob: d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e
  lines: 189-200
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/key_io.cpp#L189-L200
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script.cpp
  blob: a23b3433484458fd0d57a14415bee5b0669fd0fb
  lines: 258-274
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.cpp#L258-L274
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/solver.cpp
  blob: cf883f7a0f91f0a81babf2a171e44040fabef0c5
  lines: 157-182
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/solver.cpp#L157-L182
- pin: PIN-EXT-ext-hashstone-rest
  path: src/policy/policy.cpp
  blob: 01237ac2bc6fff7d49be3bd63947d9928ef50ec7
  lines: 81-99
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/policy/policy.cpp#L81-L99
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360.mediawiki
  blob: 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b
  lines: 191-205
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L191-L205
links:
- type: about
  target: COD-hashstone-postmerge-core-callers
- type: cites
  target: GRV-122030
- type: cites
  target: GRV-122039
- type: cites
  target: GRV-121140
- type: cites
  target: GRV-121232
- type: cites
  target: GRV-100858
- type: cites
  target: GRV-105843
- type: cites
  target: GRV-095826
- type: cites
  target: GRV-044647
---

# GetScriptForDestination omits the 2-40 byte witness program check EncodeDestination makes

## What the text says

BIP 360 defines P2MR as a SegWit version 2 output with a 32-byte witness program, and the script source at lines 258-259 describes a witness program as a one-byte push opcode followed by a data push of 2 to 40 bytes. The key I/O source at lines 70-80 makes EncodeDestination return an empty string for a WitnessUnknown destination whose version is outside 1 to 16 or whose program size is outside 2 to 40 bytes, and lines 189-200 make DecodeDestination reject those values before constructing one.

## The issue

This concerns the node implementation, not the SHRINCS specification. The WitnessUnknown visitor in the addresstype source at lines 151-154 builds the script from the stored version and program without that size or version check, and the public constructors in the addresstype header at lines 101-102 accept any values. A directly constructed destination with a 0-, 1-, or 41-byte program therefore becomes a 2-, 3-, or 43-byte script that IsWitnessProgram rejects, while EncodeDestination returns an empty string for it.

## Does it matter

A caller that constructs a WitnessUnknown directly receives a nonstandard scriptPubKey although IsValidDestination returns true, so GetScriptForDestination and EncodeDestination disagree on which destinations are valid. Every production caller builds the destination through DecodeDestination or Solver and stays in range, so impact today is limited to direct or future callers.

## What would fix it

Apply the same version 1 to 16 and program size 2 to 40 check in the WitnessUnknown visitor, or centralize it in the WitnessUnknown constructors, so GetScriptForDestination cannot emit a script outside witness program bounds.

## Words I introduce

None.

# Working notes for LSE-221442 (TASK-149347, baseline R4)

## Question

Does `GetScriptForDestination` enforce the BIP 141/360 `[2, 40]`-byte witness
program length range when `CScriptVisitor` serializes a `WitnessUnknown{2,
program}` constructed outside `DecodeDestination` or `Solver`, at the
addresstype source lines 151-154?

## Pinned files checked

Primary pin: `PIN-EXT-ext-hashstone-rest` (`bitcoin-hashstone/bitcoin` commit
`b469e9c9409301429f46a1fbeda005df702e7ca0`). Blob hashes recomputed with
`git hash-object`:

- addresstype source (`src/addresstype`, extension cpp) `e2aac340b29a05e1b61fc8a00534c39633a5303f`
- addresstype header `fc85ed0795c43fabc9a85329b495ae097f7c468e`
- key I/O source (`src/key_io`, extension cpp) `d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e`
- solver source (`src/script/solver`, extension cpp) `cf883f7a0f91f0a81babf2a171e44040fabef0c5`
- script source (`src/script/script`, extension cpp) `a23b3433484458fd0d57a14415bee5b0669fd0fb`
- script header `9d407e51e512387b7d75fb900999019b4e401f04`
- interpreter header `f4d6ea0391e301f09bc3eb04680e8da3b3a525ab`
- policy source (`src/policy/policy`, extension cpp) `01237ac2bc6fff7d49be3bd63947d9928ef50ec7`

Comparison baseline `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` at
`d8b78453361927175ce9c3c4465bd9294659f26a`) uses the same logic with different
blobs (addresstype source `e5bec305`, addresstype header `79fcf3d1`, key I/O
source `94964bdd`, solver source `2fa9f5d7`, script source `4097d13d`, script
header `08cd18f2`, interpreter header `edd29121`, policy source `5b73ce16`).

BIP text pin `PIN-EXT-ext-hashstone-bips` (`bitcoin-hashstone/bips` commit
`621d3bb8e3ccf8643a1313177a997361cb538d52`): `bip-0360.mediawiki` blob
`7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b`, lines 191-205.

## Source facts

1. Addresstype source lines 151-154:
   `CScript operator()(const WitnessUnknown& id) const { return CScript() <<
   CScript::EncodeOP_N(id.GetWitnessVersion()) << id.GetWitnessProgram(); }`.
   No length or version check. `GetScriptForDestination` at lines 171-174
   dispatches `std::visit` to this visitor.
2. Addresstype header lines 101-102: the two public `WitnessUnknown`
   constructors store `version` and `program` unchanged; no validation.
3. Key I/O source lines 70-80: `DestinationEncoder::operator()(const
   WitnessUnknown&)` returns `{}` unless `1 <= version <= 16` and
   `2 <= program.size() <= 40`.
4. Key I/O source lines 189-200: `DecodeDestination` rejects `version > 16`
   and program sizes `< 2` or `> 40` before returning
   `WitnessUnknown{version, data}`.
5. Script source lines 258-274: `IsWitnessProgram` requires script
   size 4-42, a first byte `OP_0` or `OP_1..OP_16`, and byte 1 + 2 equal to
   script size. The comment lines 258-259 state the 2-40 byte program rule.
6. Solver source lines 157-182: only scripts passing
   `IsWitnessProgram` enter the witness branch; version 2 / 32-byte program is
   `WITNESS_V2_P2MR`; other nonzero versions are `WITNESS_UNKNOWN`; otherwise
   `NONSTANDARD`.
7. Policy source lines 81-99 and 139-144: `IsStandard` rejects
   `NONSTANDARD`, and `IsStandardTx` returns false with reason `scriptpubkey`.
8. Addresstype source lines 166-168: `ValidDestinationVisitor::operator()`
   returns true for every `WitnessUnknown` without reading version or program.

## Model and run

`check_bounds.py` (stdlib Python) asserts the source lines and blob hashes,
then models `EncodeOP_N`, `CScript` push encoding, the visitor, `IsWitnessProgram`,
`Solver`'s witness branch, the `EncodeDestination` guard, and
`ValidDestinationVisitor`. Output:

| version | len | script len | IsWitnessProgram | Solver | EncodeDestination | IsValidDestination |
|---:|---:|---:|:---:|---|---|:---:|
| 2 | 0 | 2 | False | NONSTANDARD | False | True |
| 2 | 1 | 3 | False | NONSTANDARD | False | True |
| 2 | 2 | 4 | True | WITNESS_UNKNOWN | True | True |
| 2 | 20 | 22 | True | WITNESS_UNKNOWN | True | True |
| 2 | 31 | 33 | True | WITNESS_UNKNOWN | True | True |
| 2 | 32 | 34 | True | WITNESS_V2_P2MR | True | True |
| 2 | 33 | 35 | True | WITNESS_UNKNOWN | True | True |
| 2 | 40 | 42 | True | WITNESS_UNKNOWN | True | True |
| 2 | 41 | 43 | False | NONSTANDARD | False | True |
| 2 | 76 | 79 | False | NONSTANDARD | False | True |

Boundary scripts: 0 B = `5200`; 1 B = `5201ab`; 41 B = `5229` + 41 bytes;
76 B = `524c4c` + 76 bytes. All assertions passed.

## Conclusion

`GetScriptForDestination` does not enforce the `[2, 40]` program bound (nor
the 1-16 version bound) for a directly constructed `WitnessUnknown`. Sibling
`EncodeDestination` and `DecodeDestination` do enforce those bounds. The
directly constructed out-of-range destination therefore produces a script that
`IsWitnessProgram` rejects and `Solver`/`IsStandard` classify as nonstandard,
while `EncodeDestination` returns an empty string and `IsValidDestination`
returns true. All in-tree production constructors are bounded
(`DecodeDestination`, `ExtractDestination` from `Solver`, `PayToAnchor`), so
the requirement holds only through callers; under the interface-validation
rule this is filed as a low-severity `impl-bug`.

## Prior records

- `GRV-122030` (hashstone-rest): only the valid 32-byte v2 round trip; its
  follow-up asks whether `Solver` rejects out-of-range lengths.
- `GRV-122039` (hashstone-rest): consumer inventory and valid round trip; does
  not test out-of-range `WitnessUnknown` lengths.
- `GRV-121140` (hashstone-rest): test coverage of exact-byte assertions only.
- `GRV-121232` (hashstone-rest): `DecodeDestination` checksum and version checks,
  plus its 2-40 bounds.
- `GRV-100858`, `GRV-105843`, `GRV-095826`, `GRV-044647`, `GRV-095469`
  (R4 net-node): same factual behavior at `d8b78453`, all concluded no defect
  because production callers bound the constructors. This record differs by
  filing the omitted validation as an interface-validation defect at the
  hashstone PR7 pin under the current rule.

## Follow-ups

1. Whether any pinned test/fuzz helper constructs an out-of-range `WitnessUnknown`
   and passes it to `GetScriptForDestination` (fix impact).
2. Whether pinned tests pin `EncodeDestination`'s empty-string rejection for
   out-of-range `WitnessUnknown` (guard coverage).


## Script check_bounds.py

```python
#!/usr/bin/env python3
"""Re-check WitnessUnknown serialization vs witness-program bounds at PIN-EXT-ext-hashstone-rest.
Stdlib only. Reads the pinned files directly; models CScriptVisitor, IsWitnessProgram,
Solver's witness branch, and EncodeDestination/DecodeDestination guards."""
import hashlib, pathlib, subprocess, sys

REST = pathlib.Path("pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0")
BIPS = pathlib.Path("pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52")

def lines(rel, a, b):
    return (REST / rel).read_text().splitlines()[a-1:b]

def expect(rel, a, b, needles):
    txt = "\n".join(lines(rel, a, b))
    for n in needles:
        assert n in txt, (rel, a, b, n, txt)
    return True

# Source assertions (blob hashes and exact lines)
blobs = {
    "src/addresstype.cpp": "e2aac340b29a05e1b61fc8a00534c39633a5303f",
    "src/addresstype.h": "fc85ed0795c43fabc9a85329b495ae097f7c468e",
    "src/key_io.cpp": "d2d492aa2c41bc0fe2e15c5f212bac36a30f5e3e",
    "src/script/solver.cpp": "cf883f7a0f91f0a81babf2a171e44040fabef0c5",
    "src/script/script.cpp": "a23b3433484458fd0d57a14415bee5b0669fd0fb",
    "src/script/script.h": "9d407e51e512387b7d75fb900999019b4e401f04",
    "src/script/interpreter.h": "f4d6ea0391e301f09bc3eb04680e8da3b3a525ab",
}
for rel, want in blobs.items():
    got = subprocess.check_output(["git", "hash-object", str(REST / rel)], text=True).strip()
    assert got == want, (rel, got, want)

expect("src/addresstype.cpp", 151, 154,
       ["CScript operator()(const WitnessUnknown& id) const",
        "CScript::EncodeOP_N(id.GetWitnessVersion())",
        "id.GetWitnessProgram()"])
# No size check inside the visitor
assert "size()" not in "\n".join(lines("src/addresstype.cpp", 151, 154))
expect("src/addresstype.h", 101, 102,
       ["WitnessUnknown(unsigned int version", "WitnessUnknown(int version"])
expect("src/key_io.cpp", 70, 80,
       ["program.size() < 2 || program.size() > 40", "return {};"])
expect("src/key_io.cpp", 189, 200,
       ["if (version > 16)", "data.size() < 2 || data.size() > BECH32_WITNESS_PROG_MAX_LEN",
        "return WitnessUnknown{version, data};"])
expect("src/script/script.cpp", 258, 274,
       ["between 2 and 40 bytes", "this->size() < 4 || this->size() > 42",
        "((size_t)((*this)[1] + 2) == this->size())"])
expect("src/script/solver.cpp", 157, 182,
       ["if (witnessversion == 2 && witnessprogram.size() == WITNESS_V2_P2MR_SIZE)",
        "return TxoutType::WITNESS_V2_P2MR;", "return TxoutType::WITNESS_UNKNOWN;"])
expect("src/addresstype.cpp", 166, 168, ["operator()(const WitnessUnknown& dest) const { return true; }"])
print("source assertions: OK")

# Models
def encode_op_n(n):
    assert 0 <= n <= 16, f"EncodeOP_N assert fails for {n}"
    return 0x00 if n == 0 else 0x51 + n - 1

def push(data):
    n = len(data)
    if n < 0x4c:
        return bytes([n]) + data
    if n <= 0xff:
        return bytes([0x4c, n]) + data
    if n <= 0xffff:
        return bytes([0x4d]) + n.to_bytes(2, "little") + data
    return bytes([0x4e]) + n.to_bytes(4, "little") + data

def get_script_for_destination(version, program):
    # CScriptVisitor WitnessUnknown: addresstype.cpp L151-154, no bounds check
    return bytes([encode_op_n(version)]) + push(bytes(program))

def is_witness_program(script):
    if len(script) < 4 or len(script) > 42:
        return None
    b0 = script[0]
    if b0 != 0x00 and not (0x51 <= b0 <= 0x60):
        return None
    if script[1] + 2 != len(script):
        return None
    version = 0 if b0 == 0x00 else b0 - 0x50
    return version, script[2:]

def solver_witness_type(script):
    wp = is_witness_program(script)
    if wp is None:
        return "NONSTANDARD"
    v, prog = wp
    if v == 0 and len(prog) == 20: return "WITNESS_V0_KEYHASH"
    if v == 0 and len(prog) == 32: return "WITNESS_V0_SCRIPTHASH"
    if v == 1 and len(prog) == 32: return "WITNESS_V1_TAPROOT"
    if v == 2 and len(prog) == 32: return "WITNESS_V2_P2MR"
    if v != 0: return "WITNESS_UNKNOWN"
    return "NONSTANDARD"

def encode_destination_guard(version, n):
    # key_io.cpp L73
    return not (version < 1 or version > 16 or n < 2 or n > 40)

print(f"{'version':>7} {'len':>4} {'scriptlen':>9} {'iswitness':>10} {'solver':>20} {'EncodeDestination':>18} {'IsValidDestination':>18}")
rows_ok = True
for n in [0, 1, 2, 20, 31, 32, 33, 40, 41, 76]:
    prog = bytes([0xab]) * n if n else b""
    s = get_script_for_destination(2, prog)
    wp = is_witness_program(s)
    typ = solver_witness_type(s)
    enc = bool(encode_destination_guard(2, n))
    valid = True  # ValidDestinationVisitor L167 returns true unconditionally
    print(f"{2:>7} {n:>4} {len(s):>9} {str(wp is not None):>10} {typ:>20} {str(enc):>18} {str(valid):>18}")
    if n in (0, 1, 41, 76):
        assert wp is None and typ == "NONSTANDARD" and not enc and valid
    if n in (2, 20, 31, 40):
        assert wp is not None and typ in ("WITNESS_V2_P2MR", "WITNESS_UNKNOWN") and enc and valid
    if n == 32:
        assert typ == "WITNESS_V2_P2MR" and enc and valid

# Exact emitted scripts at boundary lengths
assert get_script_for_destination(2, b"").hex() == "5200"
assert get_script_for_destination(2, b"\xab").hex() == "5201ab"
assert get_script_for_destination(2, b"\xab"*41).hex() == "5229" + "ab"*41
assert get_script_for_destination(2, b"\xab"*76).hex() == "524c4c" + "ab"*76
print("boundary scripts: 0B=5200, 1B=5201ab, 41B=5229+41B, 76B=524c4c+76B")
print("all assertions passed")
```
