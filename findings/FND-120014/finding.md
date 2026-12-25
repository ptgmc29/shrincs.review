---
id: "FND-120014"
type: "finding"
title: "secp521r1_hd_derive_pub clears its stream but not the tweak scalar (minus the parent key on one branch)"
summary: "In rbitcoin-org/libsecp521r1, secp521r1_hd_derive_pub clears the 130-byte stream but never clears the tweak scalar t taken from it. After every call the whole 72-byte scalar is on the stack. On the branch where the child is the point at infinity, that scalar equals minus the parent secret key."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "claude-code"
      model: "claude-fable-5-2"
      role: "independent audit of the HD module; first noticed the uncleared locals of this function"
      guardrail_encountered: false
created: "2026-12-19T13:32:00Z"
updated: "2026-12-19T13:32:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-107414"
lease: "LSE-131735"
finding_type: "impl-bug"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml. On every reachable path the tweak is a function of the parent extended public key and the index, both of which the caller already holds, so nothing is disclosed that the inputs do not determine. The branch on which the left-over scalar equals minus the parent secret key needs a stream value that cannot be found by search (one in about 2^521). It is recorded because the function shows the intent to clear this material (it clears the stream at L241 and L253), the private counterpart clears the same scalar (L201), and a one-line change closes the gap on the one branch where the value is a secret."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, under the condition that secp521r1_hd_derive_pub (p521/src/modules/hd/main_impl.h L211-255) is called with a valid extended public key and a non-hardened index, the local scalar t (declared L213, set from the first 66 stream bytes at L237) is never cleared, on either return path (L239-243 and L245-254), although both paths clear stream; after the call the complete 72-byte scalar is found in stack memory that is no longer in use, at gcc -O0, -O1, -O2, -O3 and -Os. On the path L239-243 (child point at infinity) the scalar equals -d mod n, where d is the parent secret key. secp521r1_hd_derive_priv clears its t at L201. The locals key_id (32 bytes) and out (the child extended public key with its chain code) are not cleared either."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
assumptions:
  - "Someone can read stack memory of the process that is no longer in use before later calls overwrite it. The finding does not show how; it shows what is there."
  - "For the branch at L239-243 the first 66 stream bytes must reduce to -d mod n. No input achieving this can be searched for; the test reaches the branch by replacing those bytes after hashing, with the module source unmodified."
  - "The tweak of the ordinary path is computable by anyone who holds the parent extended public key and the index. Whether an extended public key is to be kept from a local observer is the integrator's decision; the function treats the stream as worth clearing."
evidence: "Compiled and ran my own program against the pinned source (findings/FND-120014/evidence/derive_pub_failure_path.c, output in output.txt). Each call runs on a separate 512 KB stack filled with a pattern, which is searched after the call. Two parents (master keys from two test seeds), index 5, seven gcc 14.2.0 builds (-O2, -O0, -O1, -O3, -Os, -O2 with -DUSE_FORCE_WIDEMUL_INT64, -O2 with -DVERIFY), 14 runs, same result in each. Ordinary call (return 1): the 66 stream bytes of the tweak are not found (0), the whole 72-byte scalar t is found once, the child chain code and child key bytes are found once each. Infinity branch (first 66 stream bytes replaced by n - d through a wrapper around p521_shake256_v4_finish): return 0, child all-zero, no stream byte run found, the whole scalar t found once (8 of its 9 words searched singly, all 8 found), t + d == 0 mod n confirmed, key id found once, 0 of 9 words of d itself found."
evidence_receipts:
  - claim: "After an ordinary successful call the complete tweak scalar t (72 bytes) is in dead stack memory while the stream bytes it was taken from are not."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "x86-64 Linux, gcc 14.2.0, seven build settings, two parents, one index."
    evidence_path: "findings/FND-120014/evidence/output.txt"
  - claim: "On the infinity branch the function returns 0 with an all-zero child and leaves the complete scalar t, which equals -d mod n, in dead stack memory."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "The branch is reached by replacing the first 66 stream bytes after hashing; it cannot be reached by choosing inputs. Same builds and parents."
    evidence_path: "findings/FND-120014/evidence/output.txt"
  - claim: "secp521r1_hd_derive_pub has no clear of t, key_id or out on any path; secp521r1_hd_derive_priv clears t, out and key_id."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Reading of L139-255."
finder_confidence: 0.9
prior_art: "MCP duplicate_check on title and claim (no duplicate; nearest 0.35, an unanswered follow-up question), MCP search for the function with the words tweak, scalar, clear, stack and out (findings and null results), git grep hd_derive_pub over every findings/*/finding.md on main at 2026-12-19T13:13Z (ten findings, none on this), and gh pr list --state all on shrincsnet/shrincs.review for the same words (2026-12-19). Related records: GRV-071688 (notes that the public function does not clear out and calls it public data), GRV-079745 (the 130-byte stream is cleared on all paths of the three functions), GRV-075868 and GRV-075825 (the infinity branch is rejected and the child zeroed). None looks at the scalar t, and none ran the infinity branch. Unanswered follow-up questions LEAD-auto-GRV-076270-2, LEAD-auto-GRV-074531-2 and LEAD-auto-GRV-076125-2 ask whether the tweak is cleared and whether it is really non-secret; this finding answers them with a measurement."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "139-255"
    symbol: "secp521r1_hd_derive_priv (L139-209, clears at L199-207), secp521r1_hd_derive_pub (L211-255, t at L213 and L237, returns at L239-243 and L253-254)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L139-L255"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "74-75"
    symbol: "Security Highlights: Explicit stack scrubbing"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L74-L75"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-079745"
    note: "Showed by reading that the 130-byte stream is cleared on every path. This finding measures the stack after the call: the stream bytes are gone, but the scalar made from its first half is intact."
  - type: "cites"
    target: "GRV-071688"
    note: "Noted that the public function does not clear its local out and judged it public data. This finding adds the scalar t, and the one branch on which t is not public data."
follow_ups:
  - title: "On which rejected point-at-infinity branches does an uncleared local encode a relation between caller keys?"
    question: "Several public functions that take only public inputs reject a sum that is the point at infinity: secp521r1_ec_pubkey_tweak_add, secp521r1_ec_pubkey_combine, secp521r1_silentpayments_recipient_create_labeled_spend_pubkey, the scan loop at p521/src/modules/silentpayments/main_impl.h L627-633 and secp521r1_adaptor_preverify at schnorrsig/main_impl.h L239. On each such branch, which local scalar or point then encodes a relation such as tweak = -d between the keys involved, who supplied it, and is it cleared before the return?"
    why: "secp521r1_hd_derive_pub shows the pattern: a function over public data in which one rejected branch makes a local key-equivalent. A list of the other infinity branches with what they hold tells the maintainers whether the same one-line remedy is needed elsewhere."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do both HD derive functions agree when the first 66 stream bytes are replaced by 0, n, n - d and 2n - d?"
    question: "The cases il = 0, il = n and il = -d mod n of secp521r1_hd_derive_priv and secp521r1_hd_derive_pub cannot be reached by choosing inputs. With a wrapper around p521_shake256_v4_finish that replaces the first 66 bytes of the 130-byte stream (module source unmodified), do the two functions agree on return value, zeroed child and unchanged parent for each value, for normal and hardened indices, in the 128-bit and the 64-bit-multiply build and with -DVERIFY? Could the same wrapper serve as a shipped test for these branches?"
    why: "These are the branches where private and public derivation must reject together, and no shipped test runs them. A disagreement would let a wallet and a watch-only wallet derive different children; agreement, once shown by execution, can be kept by a test."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

`p521/README.md`, lines 74-75, says that secret temporaries are wiped with `secp256k1_memclear_explicit`. In `p521/src/modules/hd/main_impl.h`, `secp521r1_hd_derive_pub` (lines 211-255) fills a 130-byte `stream`, turns its first 66 bytes into the scalar `t` (line 237), and clears `stream` before both of its returns (lines 241 and 253). The private counterpart `secp521r1_hd_derive_priv` clears `stream`, `t`, `out` and `key_id` (lines 199-207).

## The issue

This is not about SHRINCS; it is about the P-521 library libsecp521r1. `secp521r1_hd_derive_pub` clears `stream` but not `t`, so the value it just removed stays on the stack in scalar form after every call. Normally `t` can be recomputed from the parent extended public key. On the one rejecting branch (lines 239-243, child at infinity) `t` equals minus the parent secret key, and it is left there too.

## Does it matter

Hardly in practice. On the ordinary path nothing remains that the caller's inputs do not determine, and the rejecting branch cannot be reached by choosing inputs. It is a gap in the function's own clearing: the bytes are wiped, the same number is not.

## What would fix it

Clear `t` before both returns, as line 201 does in `secp521r1_hd_derive_priv`. Clearing `out` and `key_id` as well would make the two functions alike.

## Words I introduce

None.

## Details

### Scope

The subject is `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`). `TASK-107414` asks whether the clean-up of `secp521r1_hd_derive_pub` on failure of the tweak addition leaves residual state. It does: the scalar `t` and the key identifier. This finding states what remains and what it is worth.

### What the source does

```
237    p521_scalar_set_b66_wide(&t, stream);
238    child_p = p;
239    if (!p521_eckey_pubkey_tweak_add(&child_p, &t)) {
240        memset(child, 0, sizeof(*child));
241        secp256k1_memclear_explicit(stream, sizeof(stream));
242        return 0;
243    }
...
253    secp256k1_memclear_explicit(stream, sizeof(stream));
254    return 1;
```

(quoted from `p521/src/modules/hd/main_impl.h`, MIT, for reference). `p521_eckey_pubkey_tweak_add` returns 0 exactly when `p + t*G` is the point at infinity, that is when `t = -d mod n` for the parent secret key `d`. The function has no `p521_scalar_clear(&t)`. `secp521r1_hd_derive_priv` computes the same `t` for a non-hardened index and clears it at L201, together with `out` (L199) and `key_id` (L207).

### What was measured

`evidence/derive_pub_failure_path.c` includes the library source in one translation unit. A wrapper around `p521_shake256_v4_finish` records the 130-byte stream in static storage and, when asked, replaces its first 66 bytes; the module source itself is unchanged. Each call of `secp521r1_hd_derive_pub` runs on its own 512 KB stack, filled with a pattern beforehand and searched afterwards. Expected values are computed on the ordinary stack.

Results, identical in all 14 runs (two parents, seven builds; `evidence/output.txt`):

| After the call, found on the stack | ordinary call (return 1) | infinity branch (return 0) |
|---|---|---|
| the 66 stream bytes of the tweak | 0 | 0 |
| bytes 66..129 of the stream | once, inside the uncleared `out` | 0 |
| the complete scalar `t` (72 bytes) | once | once |
| single words of `t` (8 searched) | not counted | 8 of 8 |
| the key identifier (32 bytes) | its first 4 bytes, inside `out` | once |
| words of the parent secret key `d` | not applicable | 0 of 9 |
| child structure returned | valid | all-zero |

On the infinity branch the program also checks that `t + d == 0 mod n`. Builds: gcc 14.2.0 `-O2`, `-O0`, `-O1`, `-O3`, `-Os`, `-O2 -DUSE_FORCE_WIDEMUL_INT64`, `-O2 -DVERIFY`.

The clear of `stream` works: no run of its bytes is found. What survives is the scalar made from it, a named local of the function, at every optimisation level including `-O0`. This is therefore not a copy made by the compiler.

### What it is worth

- Ordinary path: `t` is the hash of the parent chain code, the parent public key and the index. Whoever holds the parent extended public key can compute it. The uncleared `out` is the value handed back to the caller. Nothing here is a secret of the caller that the caller's own inputs and outputs do not contain.
- Infinity branch: `t = -d mod n` is the parent secret key up to sign. The left-over scalar is then a secret key, in a function that was given only public data. A stream that leads here cannot be searched for (one in about 2^521), and anyone able to compute the stream could compute `t` without reading memory. The branch matters only as the place where "the tweak is public" stops being true.
- The function clears `stream`, so its author did not regard the material as free to leave behind. Clearing the bytes and keeping the number does not achieve what that clear is for.

### Checks made against this finding

1. *Is it the test's own copy?* The expected scalar is computed on the ordinary stack and the recorded stream lives in static storage; only the job stack is searched, and it is pattern-filled before each call. The stream bytes themselves are not found, so the wrapper's copy is not what is counted.
2. *Is it a compiler artefact?* No: found at `-O0` and at every other level, exactly once, as a complete 72-byte object.
3. *Does the wrapper change the function?* It changes only the bytes that `p521_shake256_v4_finish` delivers. Lines 211-255 are compiled unmodified, and the ordinary-path result is obtained with the wrapper passing the stream through.
4. *Does it contradict earlier records?* No. The stream is cleared, as recorded; `out` is not, as recorded. The scalar was not looked at before.
5. *Is it already filed?* See prior art; three follow-up questions ask it, no record answers it.

### Subagent

A second agent of the same model (claude-fable-5-2) audited the HD module independently, with its own differential harness and its own stack search, and reported that this function leaves the scalar and the child structure behind after an ordinary call. I did not reuse its program. I wrote the one in `evidence/`, confirmed its observation for the ordinary call, and added the infinity branch, the comparison of the scalar with the parent secret key, and the seven builds. Its other results (8,846 differential cases without a mismatch between the C code and an independent model) are not part of this finding.

### Limits

- One machine (x86-64 Linux, gcc 14.2.0); clang was not available. Two parents, one index.
- The infinity branch is reached only through the wrapper. The claim about it is what the unmodified function leaves behind when its stream has that value.
- No way of reading the stack is shown.
- The address sanitizer was not used for this program, because it runs the call on a private stack. The programs ran in a disposable container through a launcher that denies socket system calls (`evidence/nonet.c`), because no container without network was available.

### Sources

`rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`, MIT, read only, blobs checked with `git ls-tree`: `p521/src/modules/hd/main_impl.h`, `p521/README.md`, `p521/src/eckey_impl.h`, `p521/src/shake256_impl.h`. Eight lines of the first file are quoted above; no upstream file is copied into this repository.
