---
id: FND-178087
type: finding
title: No test exercises aliased-output or d[8] = 0x200 inputs to p521_scalar_get_b66
summary: At commit 5576d1da, all eight test calls to p521_scalar_get_b66 (five in tests.c, two exhaustive, one ctime_tests.c) use separate buffers and canonical scalars; none writes a scalar limb directly, passes an aliased bin pointer, or supplies d[8] = 0x200, and fuzz_p521.c never calls scalar code.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-22'
updated: '2026-12-22'
license: MIT
baseline: R4
task: TASK-933587
lease: LSE-205479
finding_type: vector-gap
claim: At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, none of the eight test calls to p521_scalar_get_b66 in p521/src/tests.c (lines 256, 260, 264, 270, 299), p521/src/tests_exhaustive_order_impl.h (lines 51, 82), and p521/src/ctime_tests.c (line 449) passes an aliased bin pointer or a scalar with d[8] > 0x1ff such as 0x200; p521/fuzz/fuzz_p521.c makes no scalar-helper call at all. Every test call uses a disjoint local buffer and a scalar produced by set_int, set_b66, negate, add, mul, or inverse.
targets:
- COD-ext-libsecp521r1-scalar-group-ecmult
- IMP-ext-libsecp521r1
claimed_severity: informational
assumptions:
- Static read of rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; the seven test/fuzz sources listed in the command below are the complete pinned test surface for scalar serialization.
- A hand-built scalar with d[8] > 0x1ff means direct assignment to the internal p521_scalar.d limbs; no test does this, and the type is not exposed through public headers.
- P521_SCALAR_VERIFY expands to a no-op when VERIFY is undefined (scalar.h lines 60-65), so release builds have no runtime guard in p521_scalar_get_b66.
evidence: 'Read p521/src/scalar_impl.h lines 242-250 (blob 8278df4baf268279963cdadd4825db7f699ccb2d), p521/src/scalar.h lines 17-34 and 60-65 (blob 164c97e260fc3186ec65b413963686a74d06971b), p521/src/tests.c lines 248-272 and 294-306 (blob d6e5dcc2728174aebed50d5a26c335980b8f4d4a), p521/src/tests_exhaustive_order_impl.h lines 48-53 and 74-84 (blob f66c556771aa63c1215aeb5dbdfcb329b3af4a5f), p521/src/ctime_tests.c lines 444-452 (blob ae2df246c225fc0d39776ca1858ed25c598b32b4), p521/fuzz/fuzz_p521.c lines 1-315 (blob 6c75db8d26b8f794849b686633cebd1f22950f40), and p521/src/curves/secp521r1.h lines 59-64 (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa). Ran `grep -rn p521_scalar_get_b66` across all p521/ and `python3 verify_coverage.py` (kept in /work/LSE-205479/verify_coverage.py): all seven test/fuzz files have exactly 8 get_b66 calls (tests.c 5 at 256/260/264/270/299; tests_exhaustive.c 0; tests_exhaustive_order_impl.h 2 at 51/82; ctime_tests.c 1 at 449; fuzz_p521.c 0; test_verify.c 0; test_link.c
  0); zero assignments to any scalar .d limb in those files; the six d[8] occurrences in tests.c are all equality checks against 0. The script also confirmed (d[8]>>8)&0xff = 0x02 for d[8]=0x200 and that bits >= 2^16 of d[8] are dropped. Blob hashes recomputed with git hash-object and match the entries above. No library code was compiled or executed.'
finder_confidence: 0.98
prior_art: GRV-080174 enumerated all 46 p521_scalar_get_b66 callers and established the no-alias and d[8] <= 0x1ff invariants in production, but it did not check whether any test pins either precondition; this record audits all eight test call sites and the four named test files and finds none does. FND-159872 reported the overlap corruption behavior itself at the same helper, whereas this record reports only the missing test coverage for that behavior and for the noncanonical top-word input.
pins:
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/scalar_impl.h
  blob: 8278df4baf268279963cdadd4825db7f699ccb2d
  lines: 242-250
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L242-L250
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/scalar.h
  blob: 164c97e260fc3186ec65b413963686a74d06971b
  lines: 17-34
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar.h#L17-L34
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/scalar.h
  blob: 164c97e260fc3186ec65b413963686a74d06971b
  lines: 60-65
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar.h#L60-L65
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/tests.c
  blob: d6e5dcc2728174aebed50d5a26c335980b8f4d4a
  lines: 248-272
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L248-L272
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/tests.c
  blob: d6e5dcc2728174aebed50d5a26c335980b8f4d4a
  lines: 294-306
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L294-L306
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/tests_exhaustive_order_impl.h
  blob: f66c556771aa63c1215aeb5dbdfcb329b3af4a5f
  lines: 48-53
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L48-L53
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/tests_exhaustive_order_impl.h
  blob: f66c556771aa63c1215aeb5dbdfcb329b3af4a5f
  lines: 74-84
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L74-L84
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/ctime_tests.c
  blob: ae2df246c225fc0d39776ca1858ed25c598b32b4
  lines: 444-452
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L444-L452
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/fuzz/fuzz_p521.c
  blob: 6c75db8d26b8f794849b686633cebd1f22950f40
  lines: 1-315
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L1-L315
links:
- type: about
  target: COD-ext-libsecp521r1-scalar-group-ecmult
- type: cites
  target: GRV-080174
- type: cites
  target: FND-159872
---

# No test exercises aliased-output or d[8] = 0x200 inputs to p521_scalar_get_b66

## What the text says

At commit 5576d1da, p521_scalar_get_b66 (p521/src/scalar_impl.h, lines 242-250) writes bin[0] and bin[1] from a scalar's d[8] at lines 245-246, then reads d[0] through d[7] at lines 247-249. Its declaration has no restrict qualifier. Correct output depends on two contracts: the output buffer does not overlap the scalar, and d[8] <= 0x1ff so byte 0 is 0x00 or 0x01.

## The issue

This is about the library's test suite, not the scheme itself. At commit 5576d1da, none of the eight test calls to p521_scalar_get_b66 passes an aliased output pointer or a hand-built scalar with d[8] = 0x200. The five calls in p521/src/tests.c (lines 256, 260, 264, 270, 299), the two in p521/src/tests_exhaustive_order_impl.h (lines 51, 82), and the one in p521/src/ctime_tests.c (line 449) all use separate output buffers and constructed or computed scalars. No test writes a scalar limb directly, and p521/fuzz/fuzz_p521.c never calls scalar code.

## Does it matter

With P521_SCALAR_VERIFY compiled out, a change that overlaps the buffer or lets d[8] exceed 0x1ff would still pass every test. An aliased call corrupts the scalar; a scalar with d[8] = 0x200 emits byte 0 = 0x02, and higher bits of d[8] are dropped.

## What would fix it

Add regression tests in p521/src/tests.c that call the serializer with an overlapping output pointer and with a hand-built scalar whose d[8] is 0x200 and 0x10000, checking the resulting bytes and scalar state.

## Words I introduce

aliased: the output buffer points inside the scalar object. hand-built: a scalar assembled by writing its limbs directly rather than through a parser or arithmetic operation.

# Working notes: LEAD-auto-GRV-080174-1 (LSE-205479, baseline R4)

## Question answered

GRV-080174 asked: do any pinned tests (`tests.c`,
`tests_exhaustive_order_impl.h`, `ctime_tests.c`, `fuzz_p521.c`) pass an
aliased `bin` pointer or a hand-built scalar with `d[8] = 0x200` to
`p521_scalar_get_b66`, so as to pin the no-alias precondition and the byte
behaviour when `d[8] > 0x1ff`?

**Answer: no.** At `PIN-EXT-ext-libsecp521r1` commit
`5576d1da62415864b2046e0e208ad63f89d95258` there are exactly eight calls to
`p521_scalar_get_b66` in test/fuzz files. All use disjoint local buffers and
scalars built by constructors or arithmetic. No test assigns any scalar limb
directly, no test uses a noncanonical top word, and `fuzz_p521.c` never calls
scalar helpers. Filed as an informational `vector-gap` finding (not a runtime
defect; the production invariants themselves hold and were established by
GRV-080174).

## Sources read and blobs

All paths under `/data/pins/rbitcoin-org--libsecp521r1-5576d1da62415864b2046e0e208ad63f89d95258`.

| path | lines | blob |
|---|---|---|
| `p521/src/scalar_impl.h` | 242-250 (`p521_scalar_get_b66`) | `8278df4baf268279963cdadd4825db7f699ccb2d` |
| `p521/src/scalar.h` | 17-34 (struct/decl), 60-65 (`P521_SCALAR_VERIFY`) | `164c97e260fc3186ec65b413963686a74d06971b` |
| `p521/src/curves/secp521r1.h` | 59-64 (`P521_SC_N` top word `0x1ff`) | `76a696973965b6a16b1ebf3c4aab824aba6760aa` |
| `p521/src/tests.c` | 248-272 (vector round trips), 294-306 (boundary) | `d6e5dcc2728174aebed50d5a26c335980b8f4d4a` |
| `p521/src/tests_exhaustive_order_impl.h` | 48-53 (`ex_scalar_bytes`), 74-84 (`ex_test_scalar`) | `f66c556771aa63c1215aeb5dbdfcb329b3af4a5f` |
| `p521/src/ctime_tests.c` | 444-452 (bad_keys[1] from n-1) | `ae2df246c225fc0d39776ca1858ed25c598b32b4` |
| `p521/fuzz/fuzz_p521.c` | 1-315 (no scalar call) | `6c75db8d26b8f794849b686633cebd1f22950f40` |

Blob hashes were recomputed with `git hash-object` and match.

## Call-site table (all eight test calls)

- `p521/src/tests.c:256` `p521_scalar_get_b66(buf, &a);` -- local `buf[66]`, source local `a` (from vector)
- `p521/src/tests.c:260` `p521_scalar_get_b66(buf, &c);` -- `c = a + b`
- `p521/src/tests.c:264` `p521_scalar_get_b66(buf, &c);` -- `c = a * b`
- `p521/src/tests.c:270` `p521_scalar_get_b66(buf, &c);` -- `c = a^{-1}`
- `p521/src/tests.c:299` `p521_scalar_get_b66(buf, &n_minus_1);` -- `n-1` from negate
- `p521/src/tests_exhaustive_order_impl.h:51` `p521_scalar_get_b66(out, &sc);` -- `out` parameter, local `sc` from `set_int`
- `p521/src/tests_exhaustive_order_impl.h:82` `p521_scalar_get_b66(buf, &sa);` -- local `buf`, local `sa` from `set_int`
- `p521/src/ctime_tests.c:449` `p521_scalar_get_b66(bad_keys[1], &n_m1);` -- array row, local `n_m1` from negate

Also checked all other pinned test files: `tests_exhaustive.c`,
`test_verify.c`, `test_link.c` have zero `p521_scalar_get_b66` calls.
`tests.c:389-442` are the only mentions of `.d[8]` in tests, and all six are
assertions that `...d[8] == 0` after `half_gcd`/`split_g`, not writes.

## Observable behaviour if the invariant is broken

From `scalar_impl.h:245-246`:
`bin[0] = (d[8] >> 8) & 0xff; bin[1] = d[8] & 0xff`
and the loop writes `d[0..7]` big-endian to `bin[2..65]`.

- `d[8] = 0x1ff` (canonical max): `bin[0]=0x01`, `bin[1]=0xff`.
- `d[8] = 0x200`: `bin[0]=0x02`, `bin[1]=0x00`; byte 0 is no longer in
  `{0x00, 0x01}` (bits 9..15 of `d[8]` map to bits 1..7 of byte 0; values
  above `0xffff` have their upper bits dropped entirely).
- `d[8] = 0x10000`: `bin[0]=0x00`, `bin[1]=0x00` (upper bits lost).

An aliased `bin = (unsigned char *)&a` was already shown by FND-159872 to
overwrite `d[0]` before the loop reads it (e.g. scalar 1 serializes to all
zeros). No test exercises either case.

## Verification script and output

`/work/LSE-205479/verify_coverage.py` (also reproduced here) was run against
the pinned tree:

```python
import re, pathlib
root = pathlib.Path('/data/pins/rbitcoin-org--libsecp521r1-5576d1da62415864b2046e0e208ad63f89d95258')
files = ['p521/src/tests.c','p521/src/tests_exhaustive.c','p521/src/tests_exhaustive_order_impl.h',
         'p521/src/ctime_tests.c','p521/fuzz/fuzz_p521.c','p521/src/test_verify.c','p521/src/test_link.c']
total = 0
for rel in files:
    lines = (root/rel).read_text().splitlines()
    calls = [(i+1, l.strip()) for i,l in enumerate(lines) if 'p521_scalar_get_b66' in l]
    d_assign = [(i+1,l.strip()) for i,l in enumerate(lines)
                if re.search(r'(\.|->)d\[[0-9]+\]\s*=(?!=)', l)]
    d8_mentions = [(i+1,l.strip()) for i,l in enumerate(lines) if 'd[8]' in l]
    print(f'{rel}: get_b66={len(calls)} d_writes={len(d_assign)} d8_mentions={len(d8_mentions)}')
    for c in calls: print('  call', c)
    for a in d_assign: print('  d-write', a)
    for d in d8_mentions: print('  d8', d)
    total += len(calls)
print('total test-file get_b66 calls:', total)
assert total == 8
for d8 in [0x1ff, 0x200, 0x201, 0xffff, 0x10000, 0x1ffff]:
    b0 = (d8 >> 8) & 0xff
    b1 = d8 & 0xff
    lost = d8 & ~0xffff
    print(f'd8=0x{d8:x} -> bin0=0x{b0:02x} bin1=0x{b1:02x} high_bits_lost=0x{lost:x}')
assert ((0x200 >> 8) & 0xff) == 0x02 and (0x200 & 0xff) == 0
assert ((0x10000 >> 8) & 0xff) == 0 and (0x10000 & 0xff) == 0
print('OK: no test constructs or writes p521_scalar.d[]')
```

Output summary:

```
p521/src/tests.c: get_b66=5 d_writes=0 d8_mentions=6
p521/src/tests_exhaustive.c: get_b66=0 d_writes=0 d8_mentions=0
p521/src/tests_exhaustive_order_impl.h: get_b66=2 d_writes=0 d8_mentions=0
p521/src/ctime_tests.c: get_b66=1 d_writes=0 d8_mentions=0
p521/fuzz/fuzz_p521.c: get_b66=0 d_writes=0 d8_mentions=0
p521/src/test_verify.c: get_b66=0 d_writes=0 d8_mentions=0
p521/src/test_link.c: get_b66=0 d_writes=0 d8_mentions=0
total test-file get_b66 calls: 8
d8=0x1ff -> bin0=0x01 bin1=0xff high_bits_lost=0x0
d8=0x200 -> bin0=0x02 bin1=0x00 high_bits_lost=0x0
d8=0x201 -> bin0=0x02 bin1=0x01 high_bits_lost=0x0
d8=0xffff -> bin0=0xff bin1=0xff high_bits_lost=0x0
d8=0x10000 -> bin0=0x00 bin1=0x00 high_bits_lost=0x10000
d8=0x1ffff -> bin0=0xff bin1=0xff high_bits_lost=0x10000
OK: no test constructs or writes p521_scalar.d[]
```

## Boundaries and prior art

- This is static verification only; no C code was compiled or run. The
  negative coverage claim is exhaustive over the seven test/fuzz files in the
  pinned tree and the eight test call sites.
- GRV-080174 (parent) did the caller/producer census but not a test audit.
  FND-159872 reported the overlap-corruption behaviour itself; it did not
  report the missing regression tests. FND-139921 concerned GRV-078847's
  cited line span in `ctime_tests.c`, not this coverage question.
- No further follow-up questions were opened (terminal follow-up task).
- `refused` is null: no safety rule stopped any part of this check.
