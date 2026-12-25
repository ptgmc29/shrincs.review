---
id: "FND-119912"
type: "finding"
title: "fuzz_p521.c has no seed corpus and standalone case 0 never reaches 67-byte or 133-byte SEC1 parsing"
summary: "In rbitcoin-org/libsecp521r1, fuzz_p521.c ships no seed corpus for libFuzzer, its 4000-input standalone runner reaches 67B/133B SEC1 header parsing 0 times in case 0, and no deterministic test passes non-zero spare bits (b[1] & 0xfe) or (b[67] & 0xfe) to secp521r1_ec_pubkey_parse."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-089518"
lease: "LSE-131605"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: concrete, actionable fuzzing and test-vector coverage gap. While p521_fe_set_bytes_limit currently rejects non-zero top spare bits correctly (and tests.c checks p521_fe_set_bytes_limit directly on 2^521 and 2^528-1), neither fuzz_p521.c (which has no seed corpus and hits 0 valid SEC1 headers in its deterministic 4000-input standalone run) nor any deterministic secp521r1_ec_pubkey_parse test exercises (b[1] & 0xfe) != 0 or (b[67] & 0xfe) != 0 on 67-byte compressed or 133-byte uncompressed/hybrid SEC1 inputs."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, fuzz_p521.c case 0 (p521/fuzz/fuzz_p521.c:71-93) does not cover 67-byte or 133-byte SEC1 inputs with non-zero spare coordinate MSB bits (b[1] & 0xfe) != 0 or (b[67] & 0xfe) != 0: (1) the repository contains no fuzzer seed corpus directory at all (p521/Makefile:148 invokes fuzz_p521_libfuzzer -runs=5000 -max_len=256 with no corpus); (2) exact clean-room replay of the deterministic xorshift64* PRNG in FUZZ_STANDALONE main() (p521/fuzz/fuzz_p521.c:286-307) shows that across all 4000 iterations (500 entering case 0), 0 inputs have len == 66, 0 of the 3 len == 67 inputs have SEC1 compressed header 0x02/0x03 (headers are 0x00, 0xde, 0x00 at iters 1632, 2936, 2976), and 0 of the 1 len == 133 input has SEC1 header 0x04/0x06/0x07 (iter 2528 has header 0x00 because (2528 & 31) == 0 zeroes buf+1), so p521_fe_set_bytes_limit is never reached for 67B or 133B SEC1 inputs in check-fuzz; and (3) across the entire deterministic pubkey-parse test suite (p521/src/test_verify.c:856-876, p521/src/test_link.c:114-140, and all 662 Wycheproof ECDH vectors in p521/src/testdata/wycheproof_ecdh.h), spare-bit rejection is tested only on 66-byte packed66 inputs (bits 6..1 of byte 0), with 0 tests passing (b[1] & 0xfe) != 0 on 67B/133B SEC1 or (b[67] & 0xfe) != 0 on 133B SEC1 (Wycheproof covers coord == p = 2^521 - 1 on 7 uncompressed vectors, where MSB byte is 0x01, not spare bits 0xfe)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-119039"
  - type: "cites"
    target: "FND-106146"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and clean-room python3 -I simulation of the FUZZ_STANDALONE xorshift64* generator; no repository code was compiled or executed."
  - "Low-level field unit tests in p521/src/tests.c:102-124 do test p521_fe_set_bytes_limit directly on p = 2^521-1, 2^521, and 2^528-1, so the gap is specifically at the secp521r1_ec_pubkey_parse / fuzz_p521.c boundary for 67-byte and 133-byte SEC1 encodings."
evidence: "Clean-room python3 -I replay of FUZZ_STANDALONE main() (p521/fuzz/fuzz_p521.c:286-307, seed 0x9e3779b97f4a7c15, multiplier 2685821657736338717, 4000 iterations) produces case0_total=500, len66=0, len67=3 (0 with header 0x02/0x03), len133=1 (0 with header 0x04/0x06/0x07). Clean-room scan of all 662 Wycheproof ECDH vectors in p521/src/testdata/wycheproof_ecdh.h finds 12 compressed 67B vectors (0 with (b[1]&0xfe)!=0) and 650 uncompressed/hybrid 133B vectors (0 with (b[1]&0xfe)!=0, 0 with (b[67]&0xfe)!=0, 7 with coord==p=0x01ff..ff). Exhaustive git ls-files *fuzz* confirms no seed corpus exists in the repository."
finder_confidence: 0.98
prior_art: "Answers TASK-089518 directly. Checked upstream/main findings/ via git grep and MCP duplicate_check (duplicate: false, max similarity 0.273): prior fuzz findings (FND-116107 on fuzz case 2 adaptor preverify, FND-119039 on packed66 round-trip) do not address missing SEC1 67B/133B spare-bit corpus seeds or the standalone PRNG reachability gap in case 0."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "71-93"
    symbol: "LLVMFuzzerTestOneInput (case 0 pubkey parse)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L71-L93"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "284-315"
    symbol: "main (FUZZ_STANDALONE 4000-iteration runner)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L284-L315"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "55-80"
    symbol: "p521_eckey_pubkey_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L55-L80"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "853-876"
    symbol: "test_negative_and_boundary_apis (packed66/SEC1 checks)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L853-L876"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "101-125"
    symbol: "p521_fe_set_bytes_limit boundary unit checks"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L101-L125"
follow_ups:
  - title: "Does fuzz_p521.c case 0 assert byte-for-byte canonicality on 67-byte and 133-byte SEC1 round-trips?"
    question: "In p521/fuzz/fuzz_p521.c:87-90, case 0 checks memcmp(buf, ser66, 66) == 0 only for len == 66 (packed66), and skips byte-equality checks for len == 67 (compressed) and len == 133 (uncompressed/hybrid). Could non-canonical SEC1 encodings pass parse and re-serialize differently without failing case 0?"
    why: "While p521_fe_set_bytes_limit enforces x, y < p today, asserting canonical re-serialization on 0x02/0x03/0x04 SEC1 inputs in case 0 would catch future parser regressions."
    targets: ["COD-ext-libsecp521r1-packed66-encodings", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does FUZZ_STANDALONE in fuzz_p521.c reach any valid parsed pubkey in cases 1, 2, or 6?"
    question: "In p521/fuzz/fuzz_p521.c:286-307, the 4000-iteration standalone runner chooses random lengths 2..255 and mostly uniform random bytes. How many of its 500 iterations per case actually pass secp521r1_ec_pubkey_parse(fuzz_ctx, &pk, buf, 66) in cases 1 and 2 (requiring (buf[0] & 0x7e) == 0 and x^3-3x+b square), and does check-fuzz ever execute schnorrsig_verify or adaptor_preverify?"
    why: "With (buf[0] & 0x7e) == 0 occurring with probability 4/256 and quadratic residue probability ~1/2, random inputs in standalone check-fuzz may rarely reach deeper verification code."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521/fuzz/fuzz_p521.c` lines 71-93 fuzz `secp521r1_ec_pubkey_parse` across arbitrary lengths and re-serialize parsed keys into 66-byte packed, 67-byte compressed SEC1, and 133-byte uncompressed SEC1 formats. Lines 286-307 provide a 4,000-input standalone runner used by `make check-fuzz`, and `p521/Makefile` runs libFuzzer for 5,000 iterations.

## The issue

This finding is about a fuzzing and test-vector coverage gap in `rbitcoin-org/libsecp521r1`. The repository ships no fuzzer seed corpus for `fuzz_p521.c`, and exact replay of the 4,000-input standalone runner shows that zero of its 500 `case 0` inputs reach 67-byte (`0x02`/`0x03`) or 133-byte (`0x04`/`0x06`/`0x07`) SEC1 parsing, so spare-bit rejection (`(b[1] & 0xfe) != 0` or `(b[67] & 0xfe) != 0`) is never exercised there. Across the deterministic `secp521r1_ec_pubkey_parse` tests, spare-bit rejection is tested only on 66-byte packed inputs, never on 67-byte or 133-byte SEC1 inputs.

## Does it matter

Yes for parser regression coverage. Although `p521_fe_set_bytes_limit` currently rejects top spare bits (and `p521/src/tests.c` tests it directly), a regression in `p521_eckey_pubkey_parse` that masks or truncates the leading byte of 67-byte or 133-byte SEC1 coordinates would not be caught by `check-fuzz`, `test_verify`, or `test_link`.

## What would fix it

Add deterministic negative tests in `p521/src/test_verify.c` flipping each bit `1..7` of `ser67[1]`, `ser133[1]`, and `ser133[67]` (asserting `secp521r1_ec_pubkey_parse == 0`), and seed `fuzz_p521.c` (both standalone and libFuzzer) with valid and near-boundary 66-byte, 67-byte, and 133-byte inputs.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Absence of seed corpus and exact `FUZZ_STANDALONE` PRNG replay

- **No seed corpus:** `git ls-files *fuzz*` at commit `5576d1da62415864b2046e0e208ad63f89d95258` contains only `p521/fuzz/fuzz_p521.c` and `p521/ci/check_fuzz_exhaustive.sh`. `p521/Makefile` line 148 executes `fuzz_p521_libfuzzer -runs=5000 -max_len=256` with no seed directory argument.
- **Standalone PRNG replay:** `p521/fuzz/fuzz_p521.c:286-307` seeds a 64-bit xorshift64* generator with `s = 0x9e3779b97f4a7c15ULL` and multiplier `2685821657736338717ULL` for `iter = 0..3999`, setting `n = 2 + (next % 254)`, `buf[0] = iter & 7`, and zeroing `buf[1..n-1]` whenever `(iter & 31) == 0`. Clean-room `python3 -I` replay across all 4,000 iterations yields:
  - Total `case 0` (`sel == 0`) inputs: `500`.
  - Inputs with `len == 66`: `0`.
  - Inputs with `len == 67`: `3` (`iter = 1632` with `buf[1] = 0x00`, `iter = 2936` with `buf[1] = 0xde`, `iter = 2976` with `buf[1] = 0x00`) -> **`0` match `0x02` or `0x03`**.
  - Inputs with `len == 133`: `1` (`iter = 2528`, where `(2528 & 31) == 0` zeroes `buf[1..133]`, so `buf[1] = 0x00`) -> **`0` match `0x04`, `0x06`, or `0x07`**.
- Consequently, `check-fuzz` executes `p521_eckey_pubkey_parse` lines 59-76 (`p521/src/eckey_impl.h`) **zero times**, and never reaches `p521_fe_set_bytes_limit` on any 67-byte or 133-byte SEC1 input.

### 2. Deterministic `secp521r1_ec_pubkey_parse` test audit

- `p521/src/test_verify.c:856-862` flips bits `1..6` of `bad66[0]` for 66-byte packed keys only; lines 863-876 test hybrid prefix parity (`0x06`/`0x07`), invalid prefix `0x05`, and bad lengths `65`/`68`, without modifying `ser133[1]` or `ser133[67]`, and without testing 67-byte compressed spare bits (`ser67[1]`).
- `p521/src/test_link.c:114-140` similarly checks reserved bits only on 66-byte packed keys (lines 120-126) and only valid 67-byte and 133-byte round-trips (lines 130, 135).
- Scanning all 662 vectors in `p521/src/testdata/wycheproof_ecdh.h` (consumed by `test_verify.c:127`) shows 12 compressed 67-byte vectors (`0` with `(b[1] & 0xfe) != 0`) and 650 uncompressed/hybrid 133-byte vectors (`0` with `(b[1] & 0xfe) != 0` and `0` with `(b[67] & 0xfe) != 0`; 7 vectors test `coord == p = 2^521 - 1`, whose MSB byte is `0x01`, not spare bits `0xfe`).
- Direct low-level coverage exists in `p521/src/tests.c:102-124` (`p521_fe_set_bytes_limit` on `p`, `2^521`, and `2^528 - 1`), confirming the production parser currently rejects non-zero spare bits; the defect is strictly the fuzz corpus and public-API test-vector gap.
