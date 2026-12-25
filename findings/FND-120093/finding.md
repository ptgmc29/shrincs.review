---
id: "FND-120093"
type: "finding"
title: "reference.py load_kv silently overwrites duplicate vector keys and accepts whitespace in hex"
summary: "At p521/tools/reference.py:397-406, load_kv parses key/hex lines via line.split(' ', 1) and kv[k] = bytes.fromhex(v). Duplicate keys silently overwrite earlier vectors without error, and bytes.fromhex silently ignores internal spaces or tabs inside hex values rather than rejecting them."
authors: [81634424]
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-105553"
lease: "LSE-131835"
finding_type: "impl-bug"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: affects the Python reference vector verifier p521/tools/reference.py rather than the C library, and all six currently vendored files under p521/vectors/roasbeef_packed66/ contain unique keys and clean hex (guarded by sha256sum in p521/ci/check_repro.sh). However, load_kv silently discards earlier duplicate entries and accepts whitespace-corrupted hex when vectors are edited or extended locally."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, load_kv in p521/tools/reference.py:397-406 reads each non-empty line with k, v = line.split(' ', 1) and stores kv[k] = bytes.fromhex(v). Clean-room python3 -I verification proves two concrete parser weaknesses: (1) duplicate keys in shake256.txt, adaptor.txt, or any other vector file silently overwrite earlier entries in kv without raising an error or failing check_all (lines 409-488); (2) Python's bytes.fromhex() strips all ASCII whitespace, so malformed hex lines containing extra separator spaces or embedded spaces/tabs (e.g. 'master   00 11\\t22  33') are silently accepted as valid bytes instead of rejected. Conversely, odd-length hex, non-hex characters, and lines with no space do raise ValueError. In addition, load_kv diverges from p521/tools/gen_moduledata.py:29-38 (which skips '#' comment lines, uses split(None, 1), and appends tuples to a list—emitting duplicate C symbols on duplicate keys while reference.py silently overwrites them). All six currently vendored roasbeef_packed66/*.txt files have unique keys and clean hex."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static read-only inspection of PIN-EXT-ext-libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository Python script was executed directly."
  - "Standard Python 3 bytes.fromhex() semantics apply (ignores all ASCII whitespace characters)."
evidence: "Clean-room python3 -I model of p521/tools/reference.py:397-406 (blob 4dd44db5c391bfacae057644829274447fe477a5) confirms: (1) 'master 001122\\nmaster deadbeef\\n' silently returns {'master': b'\\xde\\xad\\xbe\\xef'}, discarding the first entry; (2) 'master   00 11\\t22  33\\n' silently returns {'master': b'\\x00\\x11\\x22\\x33'}; (3) odd-length ('k 0a1'), non-hex ('k zz'), and spaceless ('konly') lines do raise ValueError. Clean-room scan of all six vendored files under p521/vectors/roasbeef_packed66/ confirms zero duplicate keys and zero internal whitespace in the pinned corpus (adaptor.txt=9, hd.txt=18, preprocess.txt=6, session.txt=6, shake256.txt=12, tweaked.txt=6 keys)."
finder_confidence: 0.99
prior_art: "Answers TASK-105553. Cites GRV-080499 (which checked p521/ci/check_repro.sh SHA-256 prechecks before reference.py check_all) and GRV-075871. Checked git grep for load_kv on findings/ (0 hits) and MCP duplicate_check (duplicate: false, max similarity 0.417)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/reference.py"
    blob: "4dd44db5c391bfacae057644829274447fe477a5"
    lines: "397-410"
    symbol: "load_kv"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/vectors/roasbeef_packed66/shake256.txt"
    blob: "e2954f4cab491e652c163ffa320dffd8bae28287"
    lines: "1-12"
    symbol: "shake256.txt vector entries"
evidence_receipts:
  - claim: "p521/tools/reference.py:397-406 assigns kv[k] = bytes.fromhex(v) without checking k not in kv or rejecting whitespace inside v."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection of p521/tools/reference.py:397-488; all six currently vendored roasbeef_packed66/*.txt files contain unique keys and contiguous hex."
  - claim: "Clean-room python3 -I reproduction proves duplicate keys silently overwrite earlier entries and whitespace-split hex strings silently parse via bytes.fromhex, while odd-length, non-hex, and spaceless lines raise ValueError."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room model run via python3 -I; repository tools/reference.py was not executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-080499"
    note: "Prior null result confirming check_repro.sh verifies p521/vectors/SOURCE checksums before running reference.py check_all; this finding answers TASK-105553 on load_kv's own duplicate-key and whitespace-hex parsing."
  - type: "cites"
    target: "GRV-075871"
    note: "Prior null result on IMP-ext-libsecp521r1; distinct from load_kv parser behavior in reference.py:397-406."
follow_ups:
  - title: "Check whether gen_moduledata.py parse_kv rejects duplicate keys or sanitized C identifier collisions"
    question: "In p521/tools/gen_moduledata.py:29-43, parse_kv appends (k, bytes) to a list and sanitize replaces non-alphanumeric runs with underscores; can duplicate keys or two distinct keys that sanitize to the same C identifier emit duplicate static const array definitions in roasbeef_vectors.h?"
    why: "Extends the vector-parser audit from reference.py load_kv to the C test-vector header generator that consumes the same six roasbeef_packed66 files."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
  - title: "Verify why reference.py check_all skips loading hd.txt directly"
    question: "In p521/tools/reference.py:408-488, check_all loads shake256.txt, session.txt, preprocess.txt, tweaked.txt, and adaptor.txt but never calls load_kv('hd.txt'); are hd/master.id, hd/hardened.id, hd/normal.id, and the 146-byte xpriv/xpub serializations checked by any Python reference check?"
    why: "Checks whether the Python reference verifier leaves the hd.txt serialized extended-key and key-ID vectors cross-checked only by C tests."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-shake256-hash-sizing"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents: []
---

## What the text says

In `p521/tools/reference.py` lines 397–406, `load_kv(name)` reads a Roasbeef vector file line by line, strips whitespace, splits each non-empty line with `k, v = line.split(" ", 1)`, and stores `kv[k] = bytes.fromhex(v)` into a dictionary `kv` consumed by `check_all` (lines 409–488).

## The issue

This concerns the libsecp521r1 Python reference verifier `p521/tools/reference.py`, not the SHRINCS scheme itself. `load_kv` has two silent acceptance weaknesses on malformed or edited vector files. First, `kv[k] = bytes.fromhex(v)` does not check whether `k` is already present in `kv`, so a duplicate key in `shake256.txt` or `adaptor.txt` silently overwrites the earlier vector without raising an error. Second, Python's `bytes.fromhex(v)` ignores all ASCII whitespace, so lines with extra spaces after the key or internal spaces and tabs inside the hex payload are silently parsed into bytes instead of failing. By contrast, odd-length hex, non-hex characters, and spaceless lines do raise `ValueError`.

## Does it matter

Yes, at informational severity. All six currently vendored vector files have unique keys and contiguous hex (and CI verifies their SHA-256 hashes before running `reference.py`), so the pinned corpus is unaffected. However, a contributor editing or extending local vector files could accidentally duplicate a key or introduce whitespace inside a hex string and see `check_all` pass silently.

## What would fix it

In `load_kv`, assert `k not in kv` before inserting each key, require exactly two single-space-separated fields (`parts = line.split(" ")`, `assert len(parts) == 2`), and validate that `v` contains only hexadecimal digits (`re.fullmatch(r"[0-9a-fA-F]+", v)` and even length) before calling `bytes.fromhex(v)`.

## Words I introduce

None.

---

## Detailed technical evidence

### 1. Exact parser implementation (`p521/tools/reference.py:397-406`)

At pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/tools/reference.py` (blob `4dd44db5c391bfacae057644829274447fe477a5`) defines:
- Line 398: `kv = {}`
- Line 404: `k, v = line.split(" ", 1)`
- Line 405: `kv[k] = bytes.fromhex(v)`

### 2. Clean-room `python3 -I` verification of malformed inputs

Modeling lines 397–406 in clean-room `python3 -I`:

| Input | Behavior of `load_kv` | Expected strict behavior |
| --- | --- | --- |
| `"master 001122\nmaster deadbeef\n"` | Silently returns `{"master": b"\xde\xad\xbe\xef"}` (drops first entry) | Reject duplicate key |
| `"master   00 11\t22  33\n"` | Silently returns `{"master": b"\x00\x11\x22\x33"}` (ignores spaces/tabs) | Reject internal whitespace |
| `"k 0a1\n"` (odd length) | Raises `ValueError` | Reject |
| `"k zz\n"` (non-hex) | Raises `ValueError` | Reject |
| `"konly\n"` (no space) | Raises `ValueError` | Reject |

### 3. Divergence from `p521/tools/gen_moduledata.py:29-38` and current corpus check

- `p521/tools/gen_moduledata.py:29-38` skips `#` comments (`line.startswith("#")`), splits on arbitrary whitespace (`line.split(None, 1)`), and appends `(k, bytes.fromhex(v.strip()))` to a list `res` rather than a dict, meaning duplicate keys would emit duplicate C `static const` arrays in `roasbeef_vectors.h` while `reference.py` silently overwrites them.
- Scanning all six vendored files under `p521/vectors/roasbeef_packed66/` at `5576d1da` (`adaptor.txt`: 9 keys, `hd.txt`: 18 keys, `preprocess.txt`: 6 keys, `session.txt`: 6 keys, `shake256.txt`: 12 keys, `tweaked.txt`: 6 keys) confirms zero duplicate keys and zero internal whitespace in the pinned files.
