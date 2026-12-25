---
id: FND-191064
type: finding
title: BIP 360 Python tapleaf_hash silently truncates out-of-range leaf versions
summary: In the BIP 360 Python reference implementation p2mr.py L83-88, tapleaf_hash computes bytes([tapleaf_ver & 0xfe]) without a 0..255 check, so 448 hashes as 192 and -1 as 254; compute_control_block L132/L153 raises ValueError for the same out-of-range value.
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
task: TASK-147863
lease: LSE-222434
finding_type: impl-bug
claim: In bip-0360/ref-impl/python/p2mr.py at commit 621d3bb8e3ccf8643a1313177a997361cb538d52, tapleaf_hash (L83-88) computes bytes([tapleaf_ver & 0xfe]) without checking 0 <= tapleaf_ver <= 255, so out-of-range integers quietly collapse modulo 256 with bit 0 cleared (448 and 192 give the same hash; 256 and 0 give the same hash; -1 and 254 give the same hash). compute_control_block (L132, L153) uses bytes([tree["leafVersion"] | 1]), which raises ValueError for values outside 0..255, and BIP 360.mediawiki L134/L230 define the leaf version as a single byte (c[0] & 0xfe).
targets:
- SPC-hashstone-bip360-p2mr
claimed_severity: low
severity_argument: 'Low under policy/severity.yaml: a deviation with no plausible path to a broken property or a security effect. The consensus verifier and the PR 7 builder mask or assert on the leaf version, and every pinned vector uses 192 or 250, but the Python reference accepts an out-of-range leaf version and silently hashes a different byte than the one supplied, while its sibling control-block function rejects the same value.'
assumptions:
- BIP 360 mediawiki line 134 bytes([leaf_version]) and line 230 v = c[0] & 0xfe define the leaf version as a single byte.
- The defect is in the Python reference implementation and its tooling; no consensus acceptance of an invalid spend is claimed.
- The pinned contributor code was not executed; the script in the work folder independently reproduces the expressions from the pinned lines.
evidence: 'Pins read at PIN-EXT-ext-hashstone-bips (bitcoin-hashstone/bips 621d3bb8e3ccf8643a1313177a997361cb538d52): bip-0360/ref-impl/python/p2mr.py blob c07132c9a9608a9a26a795ec78769b5224089b9d, lines 59-64 (get_compact_size explicit ValueError range check), 83-88 (tapleaf_hash: bytes([tapleaf_ver & 0xfe]) at L87), 96-119 (compute_merkle_root), 122-153 (compute_control_block: bytes([tree["leafVersion"] | 1]) at L132 and L153), 284-313, 371-428 (run_single_test catches only AssertionError), 435-465 (negative_structure_tests covers only ternary branch and depth 128/129); bip-0360.mediawiki blob 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b, lines 133-138 (TapLeaf formula bytes([leaf_version])), 229-231 (control block size 1+32m; v = c[0] & 0xfe; last bit must be 1). Vector scans on blobs f6da2c5480d89a756e1a36249998e7344ba110bd (p2mr_construction.json: 16 leafVersion values, 15x192 and 1x250), 06f626f6c15fe071830d74df609248efe8288850 (p2mr_pqc_construction.json: 13 values, 12x192 and 1x250)
  and 77330a1c33e163eb81d6321660c29fd069db3720 (p2mr_spending.json: 154 values, 152x192 and 2x250) found no out-of-range value. Ran python3 -I check_tapleaf_ver.py in the work folder (output saved in check_tapleaf_ver.out and final_verify.out): it asserts the pinned source lines and models the exact expressions, showing tapleaf_hash succeeds for -513, -257, -256, -255, -3, -2, -1, 256, 257, 448, 449, 511, 512, 0xffff and 1<<64 while bytes([v | 1]) succeeds only for 0..255; over [-1000,1000] there are only 128 distinct byte outputs; v=448 equals v=192, v=-1 equals v=254, v=256 and v=-256 equal v=0. Comparison context: PR 7 interpreter C++ source at src/script/interpreter (extension cpp) blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330 L2070-2073 takes uint8_t and callers mask control[0] & TAPROOT_LEAF_MASK at L2215/L2245; signingprovider C++ source at src/script/signingprovider (extension cpp) blob e9be5b6850b301350fabd14a0ef285791ca9dc0c L429-436 gates with assert((leaf_version & ~TAPROOT_LEAF_MASK)
  == 0) before narrowing; script_standard_tests C++ source at src/test/script_standard_tests (extension cpp) blob 21bd925c6a2c4195981992a9e37a97952735cff4 L489-491 feeds getInt<int>() into Add.'
finder_confidence: 0.98
prior_art: GRV-121934 is the nearest record on the same file and lines, but it verifies only in-range odd values 0..255 and the identity ((v | 1) & 0xfe) == (v & 0xfe); it does not test values below 0 or above 255 or note that tapleaf_hash masks instead of raising. GRV-122697 covers the empty-script guard at L85; GRV-119830 compares CompactSize prefixes; GRV-122427 covers the depth-0 control block; GRV-120649 covers sighash tails. FND-065362 concerns P2SH-wrapped P2MR test coverage; FND-166735 duplicate leaves; FND-187402 BIP 360 documentation omissions; FND-187427 annex vectors; FND-188980 sigops budgets; FND-189846 OP_SUCCESSx vectors. This check extends that prior art by exercising the out-of-range domain, measuring the 128-byte collision families, comparing tapleaf_hash with compute_control_block on the same field, and confirming all 183 pinned leafVersion entries are in range.
follow_ups:
- title: Does TaprootBuilder::Add reject an out-of-range leaf version in release builds?
  question: In the PR 7 signingprovider C++ source at src/script/signingprovider (extension cpp), lines 429-436, TaprootBuilder::Add checks (leaf_version & ~TAPROOT_LEAF_MASK) == 0 only with assert before passing the int to ComputeTapleafHash(uint8_t, script), while the script_standard_tests C++ source at src/test/script_standard_tests (extension cpp), lines 489-491 passes int leaf_version read by getInt<int>() from JSON straight to Add. Does a build with assertions disabled silently narrow an out-of-range leaf version, and does any pinned test or fuzz target exercise that path?
  why: The Python reference silently masks out-of-range leaf versions; if the C++ builder's only range guard is an assertion compiled out in release builds, malformed test vectors could narrow the same way instead of failing and hide the defect on the PR 7 tooling side.
  targets:
  - COD-hashstone-pr7-p2mr-witness
  severity_guess: low
  suggested_kind: lead-research
- title: Does p2mr.py reject out-of-range leafVersion in test vectors before hashing?
  question: In bip-0360/ref-impl/python/p2mr.py, run_single_test (lines 371-428) passes each vector tree's leafVersion to collect_leaf_hashes (lines 284-298) and tapleaf_hash (lines 83-88) without type or range validation and catches only AssertionError. Does a construction vector with leafVersion 448 pass every check when its expected hashes match the truncated 0xc0 value, and how does the runner report a leafVersion that is a JSON string or boolean?
  why: If the reference vector runner treats a truncated out-of-range value as a valid vector, the published construction and spending vectors cannot detect the truncation and malformed vector types may surface as uncaught exceptions rather than clean failures.
  targets:
  - SPC-hashstone-bip360-p2mr
  - SPC-net-node-p2mr-vectors
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/python/p2mr.py
  blob: c07132c9a9608a9a26a795ec78769b5224089b9d
  lines: 83-88
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py#L83-L88
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/python/p2mr.py
  blob: c07132c9a9608a9a26a795ec78769b5224089b9d
  lines: 122-153
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py#L122-L153
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360.mediawiki
  blob: 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b
  lines: 133-138
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L133-L138
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360.mediawiki
  blob: 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b
  lines: 229-231
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L229-L231
links:
- type: about
  target: SPC-hashstone-bip360-p2mr
- type: cites
  target: FND-065362
- type: cites
  target: FND-166735
- type: cites
  target: FND-187402
- type: cites
  target: FND-187427
- type: cites
  target: FND-188980
- type: cites
  target: FND-189846
- type: cites
  target: GRV-119830
- type: cites
  target: GRV-120649
- type: cites
  target: GRV-121934
- type: cites
  target: GRV-122427
- type: cites
  target: GRV-122697
---

# BIP 360 Python tapleaf_hash silently truncates out-of-range leaf versions

## What the text says

The BIP 360 Python reference implementation forms a TapLeaf preimage from a leaf-version byte and the compact-size-prefixed script. In bip-0360/ref-impl/python/p2mr.py, tapleaf_hash (lines 83-88) computes bytes([tapleaf_ver & 0xfe]). For the same leaf record, compute_control_block (lines 131-132 and 153) uses bytes([tree["leafVersion"] | 1]), which accepts only 0 through 255. The BIP 360 formula (bip-0360.mediawiki line 134) writes bytes([leaf_version]), and line 230 defines the leaf version as c[0] & 0xfe for a control byte c[0].

## The issue

This is a defect in the Python reference implementation, not in consensus validation. tapleaf_hash does not enforce the single-byte range that compute_control_block enforces for the same leafVersion field. It silently truncates any Python integer modulo 256 and clears bit 0: 448 and 192 hash the same, as do 256 and 0, and -1 and 254. Out-of-range values return a valid-looking hash instead of raising ValueError.

## Does it matter

Reference tooling and vector generation can silently obtain a root for a leaf version that cannot be encoded in a control byte. All 183 leafVersion entries in the pinned vectors are 192 or 250, and the negative structure tests cover only branch arity and depth, so no pinned test exposes this. Consensus code masks the control byte, so the effect is limited to reference tooling.

## What would fix it

Check that the leaf version is an integer in 0 through 255 before hashing, raise ValueError otherwise, and use the same check in both functions. Add negative tests for -1, 256 and 448.

## Words I introduce

None.

# LSE-222434 / TASK-147863 working notes

## Question

Does `tapleaf_hash` in `bip-0360/ref-impl/python/p2mr.py` silently truncate `tapleaf_ver` values above 255 or below 0 instead of rejecting invalid leaf versions?

**Answer: yes, it silently truncates and clears bit 0.** `compute_control_block` does not: it raises `ValueError` for the same out-of-range `leafVersion`.

## Pinned sources checked

| Pin | Path | Commit / blob | Lines read |
|---|---|---|---|
| `PIN-EXT-ext-hashstone-bips` | `bip-0360/ref-impl/python/p2mr.py` | `621d3bb8e3cc` / `c07132c9a9608a9a26a795ec78769b5224089b9d` | 59-64, 83-88, 96-119, 122-153, 284-313, 351-487 |
| `PIN-EXT-ext-hashstone-bips` | `bip-0360.mediawiki` | `621d3bb8e3cc` / `7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b` | 120-165, 218-245 |
| `PIN-EXT-ext-hashstone-bips` | `bip-0360/ref-impl/common/tests/data/p2mr_construction.json` | `621d3bb8` / `f6da2c5480d89a756e1a36249998e7344ba110bd` | full leafVersion scan |
| `PIN-EXT-ext-hashstone-bips` | `bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json` | `621d3bb8` / `06f626f6c15fe071830d74df609248efe8288850` | full leafVersion scan |
| `PIN-EXT-ext-hashstone-bips` | `bip-0360/ref-impl/common/tests/data/p2mr_spending.json` | `621d3bb8` / `77330a1c33e163eb81d6321660c29fd069db3720` | full leafVersion scan |
| `PIN-EXT-ext-hashstone-rest` | `src/script/interpreter` (C++ source, extension `cpp`) | `b469e9c9` / `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` | 2070-2073, 2215, 2244-2246 |
| `PIN-EXT-ext-hashstone-rest` | `src/script/interpreter.h` | `b469e9c9` / `f4d6ea0391e301f09bc3eb04680e8da3b3a525ab` | 259-260, 417 |
| `PIN-EXT-ext-hashstone-rest` | `src/script/signingprovider` (C++ source, extension `cpp`) | `b469e9c9` / `e9be5b6850b301350fabd14a0ef285791ca9dc0c` | 429-436 |
| `PIN-EXT-ext-hashstone-rest` | `src/test/script_standard_tests` (C++ source, extension `cpp`) | `b469e9c9` / `21bd925c6a2c4195981992a9e37a97952735cff4` | 484-495 |
| `PIN-EXT-ext-hashstone-rest` | `test/functional/test_framework/script.py` | `b469e9c9` / `f70975bce45589a63422557f87c22b94226e0bda` | 864-899 |

## Source lines

`p2mr.py`:
- L61: `get_compact_size` explicitly raises `ValueError` for non-int or outside `0 <= n <= MAX_COMPACT_SIZE`.
- L83-88: `tapleaf_hash(script: bytes, tapleaf_ver: int = 0xc0)` checks only `if not script`, then
  `leaf = bytes([tapleaf_ver & 0xfe]) + serialize_varbytes(script)`.
- L96-119: `compute_merkle_root` reaches `tapleaf_hash` for each leaf dict, passing `tree["leafVersion"]` unchanged.
- L132 and L153: `compute_control_block` returns `bytes([tree["leafVersion"] | 1])` (with suffix at L153). Python `bytes([x])` accepts only `0 <= x <= 255`, so out-of-range `leafVersion` raises `ValueError` here.
- L435-465: `negative_structure_tests` tests only ternary branch shape and depth 128/129; it has no leaf-version range test.

`bip-0360.mediawiki`:
- L134: `D = tagged_hash("TapLeaf", bytes([leaf_version]) + ser_script(script))`.
- L153: control byte is the same as P2TR, including 7 bits for leaf version; parity bit always 1.
- L229-231: control block length `1 + 32*m`, `m` in 0..128; `v = c[0] & 0xfe`; last bit must be 1; `k_0 = hash_TapLeaf(v || compact_size(size of s) || s)`.

## Reproducible check

Script: `check_tapleaf_ver.py` (asserts the pinned lines above and models the exact expressions; no pinned contributor code is executed).

Command:
```
cd the work folder && python3 -I check_tapleaf_ver.py | tee check_tapleaf_ver.out
```

Observed (full table in `check_tapleaf_ver.out`):
- `tapleaf_hash` succeeds for `-513, -257, -256, -255, -3, -2, -1, 0, 1, 192, 193, 254, 255, 256, 257, 448, 449, 511, 512, 65535, 1<<64`.
- `bytes([v | 1])` succeeds only for `0..255`; every out-of-range value raises `ValueError`.
- Over `v in [-1000, 1000]`, only 128 distinct byte outputs exist (`0, 2, ..., 254`).
- `v=448` hashes as `0xc0` and equals canonical `v=192`; `v=-1` hashes as `0xfe` and equals `v=254`; `v=256` and `v=-256` hash as `0x00` and equal `v=0`; `v=65535` equals `254`; `v=1<<64` equals `0`.
- Python `bool` values also pass (`False` and `True` both mask to `0x00` for `tapleaf_hash`, while `bytes([v | 1])` gives `0x01`).

Vector scan (`final_verify.out`):
```
p2mr_construction.json 16 {192: 15, 250: 1}
p2mr_pqc_construction.json 13 {192: 12, 250: 1}
p2mr_spending.json 154 {192: 152, 250: 2}
```
Total 183 pinned `leafVersion` entries, all in range (`0xc0` = 192, `0xfa` = 250). No out-of-range vector exists.

Blob verification command:
```
BP=pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52
RP=pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0
git hash-object "$BP/bip-0360/ref-impl/python/p2mr.py" "$BP/bip-0360.mediawiki" \
  "$BP/bip-0360/ref-impl/common/tests/data/p2mr_construction.json" \
  "$BP/bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json" \
  "$BP/bip-0360/ref-impl/common/tests/data/p2mr_spending.json" \
  "$RP"/src/script/interpreter.* "$RP/src/script/interpreter.h" \
  "$RP"/src/script/signingprovider.* "$RP"/src/test/script_standard_tests.* \
  "$RP/test/functional/test_framework/script.py"
```
All blobs matched those listed above (`final_verify.out`).

## PR 7 comparison (context, not the primary locus)

- the interpreter C++ source (`src/script/interpreter`) L2070-2073: `ComputeTapleafHash(uint8_t leaf_version, ...)` writes the raw byte; call sites L2215 (Taproot) and L2245 (P2MR) pass `control[0] & TAPROOT_LEAF_MASK` (`0xfe`). There is no direct range check inside the helper.
- the signingprovider C++ source (`src/script/signingprovider`) L429-436: `TaprootBuilder::Add(int depth, span script, int leaf_version, bool track)` asserts `(leaf_version & ~TAPROOT_LEAF_MASK) == 0` at L431, then calls `ComputeTapleafHash(leaf_version, script)` at L435. In an assertion-disabled build the `int` narrows to `uint8_t`.
- the script_standard_tests C++ source (`src/test/script_standard_tests`) L489-491: test vector parsing takes `int leaf_version = node["leafVersion"].getInt<int>()` and passes it straight to `spktest.Add(depth, script, leaf_version)`.
- `test_framework/script.py` L874-881: leaf version comes from `LEAF_VERSION_TAPSCRIPT` or a 3-tuple element; L879 asserts evenness (`version & 1 == 0`), and L881 `bytes([version])` raises `ValueError` outside 0..255. This rejects out-of-range values where `p2mr.py` masks them.
- Net-node `test/functional/test_framework/p2mr.py` L67, `bytes([leaf.version | 1])`, also raises outside 0..255.

## Prior records and duplicate check

- Closest prior art: `GRV-121934` (same file, L87/L132/L153) answers odd in-range normalization `0..255` only. It does not test `<0` or `>255` and does not identify the truncation-versus-`ValueError` asymmetry.
- `GRV-122697` covers the empty-script guard at L85; `GRV-119830` CompactSize prefixes; `GRV-122427` depth-0 control blocks; `GRV-120649` sighash tails.
- Required records all cited in `answer.json` `prior`: `FND-065362`, `FND-166735`, `FND-187402`, `FND-187427`, `FND-188980`, `FND-189846`, `GRV-119830`, `GRV-120649`, `GRV-121934`, `GRV-122427`, `GRV-122697`.
- Searches for `TASK-149487`, `TASK-149519`, and `TASK-147863` under `graveyard/`, `findings/`, and `tasks/` matched only the task files themselves. `TASK-149519` is a parallel unanswered wave-2 question whose premise assumed both L87 and L132/L153 raise `ValueError`; this finding reports the actual asymmetry rather than a duplicate answer.
- `GRV-123158` answers `TASK-952363`/`LSE-222160` (no descriptor for `0xc2`), not this question.

## Outcome and follow-up rationale

Finding, `impl-bug`, `low`, primary pin/target `PIN-EXT-ext-hashstone-bips` / `SPC-hashstone-bip360-p2mr` (bips PR 4 locus). The property required is a one-byte leaf version (BIP 360 L134/L230); the sibling control-block function enforces byte range via `bytes([...])`, while `tapleaf_hash` masks and silently truncates. This matches the protocol rule that a validation one function makes and another with the same documented requirement does not is a defect in the second.

Follow-ups (exactly 2):
1. PR 7 `TaprootBuilder::Add` debug-only assertion versus release narrowing, reached from the `src/test/script_standard_tests` JSON loader (target `COD-hashstone-pr7-p2mr-witness`).
2. `p2mr.py` `run_single_test` / `collect_leaf_hashes` accepting an out-of-range or non-integer JSON `leafVersion` without validation (targets `SPC-hashstone-bip360-p2mr`, `SPC-net-node-p2mr-vectors`).

No pinned contributor code was executed, no network was used, no writes were made outside `the work folder`, and no safety rule stopped any check (`refused: null`).


## Script check_tapleaf_ver.py

```python
#!/usr/bin/env python3
"""Re-check p2mr.py tapleaf_hash byte-bound behavior from pinned source text."""
import hashlib, re, subprocess, os

PIN = "pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py"
src = open(PIN).read()
lines = src.splitlines()
# Assert pinned lines
assert lines[82].strip().startswith("def tapleaf_hash("), lines[82]
assert lines[86].strip() == 'leaf = bytes([tapleaf_ver & 0xfe]) + serialize_varbytes(script)', lines[86]
assert lines[131].strip() == 'return bytes([tree["leafVersion"] | 1])', lines[131]
assert lines[152].strip() == 'return bytes([tree["leafVersion"] | 1]) + control_block', lines[152]

def tagged_hash(tag, data):
    th = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(th + th + data).digest()

def serialize_varbytes(b):
    n = len(b)
    if n < 0xfd: return bytes([n]) + b
    elif n <= 0xffff: return b"\xfd" + n.to_bytes(2,"little") + b
    elif n <= 0xffffffff: return b"\xfe" + n.to_bytes(4,"little") + b
    else: return b"\xff" + n.to_bytes(8,"little") + b

def tapleaf_hash_model(script, ver):
    # exact expression of p2mr.py:87
    if not script: raise ValueError("script is required")
    leaf = bytes([ver & 0xfe]) + serialize_varbytes(script)
    return tagged_hash("TapLeaf", leaf)

def ctrl_byte_model(ver):
    # exact expression of p2mr.py:132/153
    return bytes([ver | 1])

script = b"\x51"
print("v       v&0xfe  tapleaf_hash ok  control_byte ok   sha256[:8]")
for v in [-513,-257,-256,-255,-3,-2,-1,0,1,192,193,254,255,256,257,448,449,511,512,0x1c0,0xffff,1<<64]:
    try:
        h = tapleaf_hash_model(script, v)
        th = h.hex()[:8]
        tok = True
    except Exception as e:
        th = f"{type(e).__name__}:{e}"
        tok = False
    try:
        cb = ctrl_byte_model(v)
        cok = True
    except Exception as e:
        cb = f"{type(e).__name__}:{e}"
        cok = False
    print(f"{v:8} {v & 0xfe:6}  {str(tok):16} {str(cok):17} {th}")

# Show collisions induced by mask: list distinct integers in [-1000,1000] mapping to each byte
groups = {}
for v in range(-1000,1001):
    groups.setdefault(v & 0xfe, []).append(v)
print("distinct byte outputs for v in [-1000,1000]:", len(groups), sorted(groups)[:3], sorted(groups)[-3:])
print("examples mapping to 0xc0:", [v for v in groups[0xc0] if abs(v) > 255][:6])
print("examples mapping to 0xfe:", [v for v in groups[0xfe] if v < 0][:6])

# Compare with BIP 360 requirement: v = c[0] & 0xfe where c[0] is a byte 0..255
# In p2mr.py, control block construction bytes([v|1]) accepts only 0<=v<=255 (v=255 -> 0xff);
# compute_merkle_root (tapleaf only) accepts all ints.
for v in [0x1c0, -1, 256, -256]:
    # root computation uses only tapleaf_hash
    root = tapleaf_hash_model(script, v)
    # same root as canonical in-range version?
    canon = v & 0xfe
    same = root == tapleaf_hash_model(script, canon)
    print(f"v={v}: root computed with truncated byte {canon:#04x}, equals canonical v={canon}: {same};", end=" ")
    try:
        ctrl_byte_model(v)
        print(False)
    except Exception as e:
        print(True, type(e).__name__)

# C++ TaprootBuilder::Add precondition: assert((leaf_version & ~TAPROOT_LEAF_MASK) == 0)
# with TAPROOT_LEAF_MASK 0xfe and 32-bit int, ~0xfe == 0xffffff01.
MASK = 0xfe
INV = (~MASK) & 0xffffffff
def cpp_assert_passes(v):
    # int32 representation has no effect for the range tested here
    return (v & INV) == 0
passing = [v for v in range(-1000, 1001) if cpp_assert_passes(v)]
print("C++ assert accepts", len(passing), "of 2001 ints in [-1000,1000]:", passing[:3], "...", passing[-3:])
print("C++ assert accepts 256/448/-1/254/255:",
      [cpp_assert_passes(v) for v in (256, 448, -1, 254, 255)])
# Release narrowing to uint8_t: ComputeTapleafHash takes uint8_t and writes the raw byte.
for v in [192, 250, 256, 448, -1, -256, 65535]:
    print(f"int {v:6} -> uint8_t {v & 0xff:#04x}; assert_passes={cpp_assert_passes(v)}")

# JSON boolean leafVersion: Python bool is int, while UniValue::getInt<int>() requires VNUM.
for v in [False, True]:
    print(f"bool {v}: tapleaf_hash ok={tapleaf_hash_model(script, v).hex()[:8]}, control ok={ctrl_byte_model(v).hex()}")

# Test vectors: scan all leafVersion values and scripts for out-of-range or odd values
import json
from collections import Counter
for rel in ['bip-0360/ref-impl/common/tests/data/p2mr_construction.json',
            'bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json',
            'bip-0360/ref-impl/common/tests/data/p2mr_spending.json']:
    p='pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/'+rel
    txt=open(p).read()
    vals=[int(x) for x in re.findall(r'"leafVersion"\s*:\s*(-?\d+)', txt)]
    print(rel, 'leafVersion count', len(vals), 'unique', sorted(set(vals)),
          'out_of_range', [v for v in vals if not 0<=v<=255])

print("ALL CHECKS DONE")
```
