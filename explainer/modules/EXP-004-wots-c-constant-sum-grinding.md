---
id: "EXP-004-wots-c-constant-sum-grinding"
type: "explainer"
title: "WOTS+C constant-sum grinding: why the checksum chains go and verification is fixed at 240 chain steps"
summary: "How WOTS+C swaps WOTS-TW's 3 checksum chains for a 2-byte counter (560 to 514 bytes), why digit sum 240 blocks forgery and fixes verifier chain work at 240 steps (WOTS-TW: 45 to 510), and what grinding costs the signer: about 65.68 tries, failure below 2^-1450."
authors: [289396684]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
baseline: "R4"
license: "MIT"
pins:
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "108-118"
    symbol: "Performance, Verification: stateful 255 - 509 compressions; stateful variance from path length (L117), WOTS-TW verification cost set by a signer-controlled hash (L118)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L108-L118"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "276-285"
    symbol: "Rationale, Why use WOTS+C in the stateful path?"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L276-L285"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "399-449"
    symbol: "Parameters and Derived Constants: WOTS_C_CHAIN_BITS 4 (L403), WOTS_C_CHAIN_COUNT 32 (L404), WOTS_C_CHAINS_SIZE 512 (L432), WOTS_C_CONSTANT_SUM 240 (L433), WOTS_TW_CHECKSUM_MAX 480 (L446), len2 3 (L447), WOTS_TW_CHAINS_SIZE 560 (L449)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L399-L449"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "724-830"
    symbol: "ADRS: Address.pack (22 bytes), WotsCHash, WotsCPrf, WotsCPk, WotsCGrind"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L724-L830"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "922-1016"
    symbol: "T_sf (L922-923), F (L966-967), H_grind (L1011-1012) and its 8-byte padding note (L1016)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L922-L1016"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1240-1277"
    symbol: "WOTS Schemes and Informal Description: why plain WOTS is forgeable and the two fixes (L1276-1277)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1240-L1277"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1373-1477"
    symbol: "WOTS-TW checksum: description, wots_tw_message_to_indexes, worked checksum 260"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1373-L1477"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1579-1597"
    symbol: "wots_tw_pubkey_from_sig: every chain finished from indexes[i] to 15"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1579-L1597"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1600-1703"
    symbol: "WOTS+C: constant-sum argument (L1605-1607), WOTS_C_CONSTANT_SUM formula (L1609-1618), 2^122 (L1620), smallest counter (L1625-1630), wots_c_map_digest, wots_c_grind_to_constant_sum, 2^16 cap and 2^-1450 (L1701-1702)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1600-L1703"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1770-1841"
    symbol: "wots_c_sign (counter in the first 2 bytes, L1794) and wots_c_pubkey_from_sig (reject at L1831-1832, chains from indexes[i] to 15, L1837)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1770-L1841"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "3343-3356"
    symbol: "On Signing Fallibility: WotsCGrindExhausted"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3343-L3356"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "125-131"
    symbol: "WOTS_C_CHAIN_COUNT and WOTS_C_CONSTANT_SUM as code"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L125-L131"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "480-495"
    symbol: "H_grind"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L480-L495"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "825-997"
    symbol: "wots_c_map_digest (sum test L850), wots_c_grind_to_constant_sum (loop L875, exhaustion L880), wots_c_pubkey_gen, wots_c_sign (L959), wots_c_pubkey_from_sig (reject L987-988)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L825-L997"
links:
  - type: "explains"
    target: "CON-wots-c"
  - type: "explains"
    target: "CON-wots-tw"
  - type: "explains"
    target: "CON-wots"
  - type: "explains"
    target: "SPC-wots-c"
  - type: "explains"
    target: "SPC-why-wots-c"
  - type: "explains"
    target: "SPC-h-grind"
  - type: "cites"
    target: "SPC-wots-tw"
    note: "the checksum chains WOTS+C removes"
  - type: "cites"
    target: "SPC-performance"
    note: "the stateful 255 - 509 compression range and the signer-controlled WOTS-TW cost (L118)"
  - type: "cites"
    target: "COD-bip-impl-wots-c"
    note: "the reference WOTS+C functions; this module cites their R4 lines (impl/shrincs.py L825-997)"
  - type: "cites"
    target: "COD-bip-impl-h-grind"
    note: "the reference H_grind; R4 lines L480-495"
  - type: "cites"
    target: "EXP-01-tripwire-and-shrincs-signing-modes"
    note: "different topic: Tripwire activation and stateful vs stateless mode choice"
  - type: "cites"
    target: "EXP-02-comparing-verification-work-per-byte"
    note: "different topic: ranks the spec's whole-signature compression counts per byte; this module derives the WOTS+C leaf's share"
  - type: "cites"
    target: "EXP-02-trace-a-shrincs-signature-size"
    note: "different topic: byte counts across revisions; this module explains why WOTS+C is 514 bytes where WOTS-TW is 560"
---

# WOTS+C constant-sum grinding: no checksum chains, and 240 verifier steps every time

**Before you read on, predict.** Two valid stateful SHRINCS signatures are made at the same leaf depth. For the first the signer found a good counter on its first try. For the second the signer needed 60,000 tries. Which one costs the verifier more hashing? Write down your answer. Section 6 checks it.

**Short answer.** A Winternitz one-time signature reveals one point on each of several hash chains. Without a guard, anyone who sees a signature can walk a chain further and forge a signature for a different message. WOTS-TW (the stateless side) guards with 3 extra *checksum* chains. WOTS+C (the stateful side) instead lets the signer try counters until the 32 chain positions add up to exactly **240**, and the verifier rejects any other total. Raising one position then forces another one down, and going down a chain means inverting a hash. Because the positions always add to 240, the verifier always walks 32 × 15 − 240 = **240** chain steps. WOTS-TW verifiers walk anywhere from **45 to 510** steps, and the signer picks which. The search costs the signer about **65.68** hash calls on average. The verifier pays for **one**.

**Learning goals.** After this module you can:

1. say why a plain Winternitz signature is forgeable and how a checksum and a constant sum each stop it;
2. derive 240 (the target sum) and 240 (the verifier's chain steps) from two parameters;
3. compute what grinding costs and how likely it is to fail, from an exact count;
4. count SHA-256 compressions for a WOTS+C leaf both ways (raw and with a cached prefix) and keep the two apart;
5. trace one counter search by hand-checkable values and see a tampered counter rejected before any chain work.

## Sources

| Pin | Repository and commit | File and blob | Length |
|---|---|---|---|
| `PIN-R4-bip` | `SHRINCS/bips` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de` | `bip-XXXX.md`, blob `1269d9fa` | 3,447 lines |
| `PIN-R4-bip-impl` | `SHRINCS/shrincs-bip` at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` | `impl/shrincs.py`, blob `414ed01c` | 1,975 lines |

`L` numbers without a file name are lines of `bip-XXXX.md`. `impl L` numbers are lines of `impl/shrincs.py`. All are my own counts of the two blobs above, whose ids I checked with `git hash-object`. The BIP calls the Python file "the normative source for the algorithms" (L3369); the same functions are printed in the BIP, so most citations give both.

Reading tip: on GitHub add `?plain=1` before a line anchor of a `.md` file to see line numbers.

## Terms

| Term | Meaning here | Concept record |
|---|---|---|
| Hash chain | Start from a secret 16-byte value and apply the hash `F` again and again. Position 0 is the secret, position 15 is the *tip*. Going up is easy; going down means inverting `F` | [`CON-wots`](../../graph/concepts/CON-wots.md) |
| Winternitz one-time signature (WOTS) | Public key = the chain tips. To sign, map the message to one position per chain and reveal the value at each position (L1262-1270) | [`CON-wots`](../../graph/concepts/CON-wots.md) |
| Index, digit, nibble | A chain position, 0 to 15. Here each is 4 bits (`WOTS_C_CHAIN_BITS` = 4, L403) | [`CON-wots`](../../graph/concepts/CON-wots.md) |
| WOTS-TW | SLH-DSA's WOTS (called WOTS+ there), used on the stateless path; 32 message chains plus 3 checksum chains | [`CON-wots-tw`](../../graph/concepts/CON-wots-tw.md) |
| WOTS+C | The constant-sum variant used on the stateful path; 32 chains and a 2-byte counter | [`CON-wots-c`](../../graph/concepts/CON-wots-c.md) |
| Tweakable hash, `ADRS` | Every hash call is prefixed with the public seed and a 22-byte address that says where in the scheme it sits (L724-750) | [`CON-tweakable-hash`](../../graph/concepts/CON-tweakable-hash.md) |
| `H_grind` | The hash that maps (message digest, counter) to 32 candidate indexes (L1011-1012) | [`CON-wots-c`](../../graph/concepts/CON-wots-c.md), `SPC-h-grind` |
| Grinding | Trying counters 0, 1, 2, ... until a candidate passes the test | [`CON-wots-c`](../../graph/concepts/CON-wots-c.md) |
| Chain step | One call of `F` while walking a chain | [`CON-wots`](../../graph/concepts/CON-wots.md) |
| Compression | One run of SHA-256's 64-byte block function. A hash of `L` bytes costs `ceil((L + 9) / 64)` of them | [`CON-hash-function`](../../graph/concepts/CON-hash-function.md) |
| Stateful leaf | One WOTS+C key inside the FXMSS tree | [`CON-fxmss`](../../graph/concepts/CON-fxmss.md) |

## 1. Why plain Winternitz needs a guard

The signer reveals, on chain `i`, the value at position `d_i`. A verifier hashes it `15 − d_i` more times and checks that it lands on the tip.

Anyone who sees that signature can hash the revealed value once more. That gives the value at position `d_i + 1`, which is a valid signature piece for any message whose index on chain `i` is `d_i + 1`. The BIP says it in one line: "Adversaries could forge signatures by finding a message which maps to a higher set of indexes" (L1276). Moving an index **up** is free for an attacker. Moving one **down** would need an inverse of `F`, which is what the hash's one-wayness rules out.

So a guard must make sure that no other valid message has every index at least as high as the signed one. L1277 names the two guards: WOTS-TW adds checksum chains, WOTS+C adds a 2-byte counter that forces a fixed sum.

> Quoted from `SHRINCS/bips` at commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX.md` lines `1276–1277`, https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

## 2. The WOTS-TW guard: three checksum chains

WOTS-TW reads the 16-byte message as 32 indexes `m_0 .. m_31` (L1376). Let `S` be their sum, between 0 and 32 × 15 = **480** (`WOTS_TW_CHECKSUM_MAX`, L446). The checksum is `480 − S` (L1391, L1414). It needs 9 bits, so it is written as 3 more 4-bit indexes (`len2` = 3, L447), shifted so the low bits sit at the end (L1430-1436, L1442). That gives 35 chains of 16 bytes: **560 bytes** (`WOTS_TW_CHAINS_SIZE`, L449).

Why this stops forgery: raising any message index lowers `480 − S`, and a smaller number has at least one smaller digit somewhere, so some checksum index must go down. That needs an inverse of `F`.

**Why the verifier's work moves.** The verifier walks every chain from its index to 15 (L1579-1597). Its total is

```
message chains:   sum(15 - m_i)          = 480 - S
checksum chains:  sum(15 - c_j), j=0..2  = 45 - digitsum(480 - S)
total             = 525 - S - digitsum(480 - S)
```

The checksum's *value* goes down one for one as `S` goes up, but its three *digits* do not (480 is written as the digits 1, 14, 0, whose sum is 15). So the total is not fixed:

| Message (32 indexes) | `S` | Checksum, digits | Verifier chain steps | Signer chain steps |
|---|---|---|---|---|
| all `0xff` bytes (every index 15) | 480 | 0 → (0, 0, 0) | 0 + 45 = **45** | 480 + 0 = 480 |
| BIP example (L1448-1474) | 220 | 260 → (1, 0, 4) | 260 + 40 = **300** | 220 + 5 = 225 |
| all `0x00` bytes (every index 0) | 0 | 480 → (1, 14, 0) | 480 + 30 = **510** | 0 + 15 = 15 |

Over all 2^128 messages, weighted by how many give each `S`, the verifier's average is **267.1229** steps (my exact count, method in section 3). Signer plus verifier is always 35 × 15 = 525.

The BIP flags exactly this: stateless verification cost "can be controlled by the signer with no change to signature size", because WOTS-TW has "a non-constant verification cost which depends on a signer-controlled hash" (L118). A signer who wants to slow verifiers can grind its own message toward small `S`.

## 3. The WOTS+C guard: a fixed sum

WOTS+C drops the checksum. It "replaces the checksum in WOTS-TW with a protocol requirement that any message must be mapped to a set of indexes that sum to a fixed constant" (L1605).

**Why that stops forgery (L1606).** Suppose the signed indexes `d_0 .. d_31` add to 240 and an attacker wants another valid vector `d'`. It must also add to 240. If `d'` is different and raises some index, the sum can only stay 240 if some other index goes down: `d'_j < d_j` for some `j`. Walking chain `j` down from the revealed value means inverting `F`. And `d'` cannot be equal-or-higher everywhere and still different, because then its sum would exceed 240. So the "only move up" attack from section 1 has nowhere to go.

**Why verification work is fixed (L1607).** The verifier walks each chain from `d_i` to 15 (L1837, impl L993):

```
verifier chain steps = sum(15 - d_i) = 32 x 15 - sum(d_i) = 480 - 240 = 240
signer chain steps   = sum(d_i)                          = 240
```

Both are the same for every valid signature. Section 2's table has no WOTS+C analogue: there is only one row.

> Quoted from `SHRINCS/bips` at commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX.md` lines `1605–1607`, https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

### Where 240 comes from

The BIP picks the sum that the most index vectors have (L1609). Its formula (L1613-1617, `WOTS_C_CONSTANT_SUM` row L433, impl L127-131), with `WOTS_C_CHAIN_BITS` = 4 (L403) and `WOTS_C_CHAIN_COUNT` = 32 (L404):

```
ceildiv( (32 - 1) x (16 - 1) + 16 - 2^(4 x 32 - 128), 2 )
= ceildiv( 465 + 16 - 2^0, 2 )
= ceildiv( 480, 2 )
= 240
```

Because 4 divides 128 here, the footnote's simpler form applies too: `ceildiv(32 × 15, 2)` = 240 (L3445). The sum of 32 indexes runs from 0 to 480, and 240 is its exact middle.

**Exact count.** Let `M(s)` be how many of the 2^128 vectors of 32 indexes (each 0 to 15) add to `s`. I computed it exactly by adding one index at a time (a 481-entry table, integers only):

| `s` | `M(s)` |
|---|---|
| 239 | 5,177,504,333,824,863,576,291,242,682,035,769,088 |
| **240** | **5,181,241,160,064,611,531,897,369,560,287,267,312** |
| 241 | 5,177,504,333,824,863,576,291,242,682,035,769,088 |

240 is the only maximum, and 239 and 241 tie, as symmetry around the middle predicts. `log2 M(240)` = 121.96, which matches the BIP's statement that about 2^122 of the 2^128 index vectors have the constant sum (L1620).

## 4. What grinding costs, and who pays

The signer cannot choose the indexes; a hash does. `H_grind` hashes the public seed, 48 zero bytes, the first 10 bytes of a `WotsCGrind` address, the 32-byte message digest, 8 zero bytes and the 2-byte counter, and keeps 16 bytes (L1011-1012, impl L495). Those 16 bytes are read as 32 indexes (L1660). If they add to 240 the counter is good; if not, try the next one (L1659-1664, L1689-1697; impl L848-853, L875-878).

**Expected work.** One try succeeds with probability

```
p = M(240) / 2^128 = 0.0152262992...   (about 1.52 %)
```

Tries are independent, so the expected number is `1 / p` = **65.6758** `H_grind` calls. The signer then walks 240 chain steps to build the signature (L1786-1793).

**Failure.** The counter is 2 bytes, so there are 2^16 = 65,536 tries at most (L1701). All fail with probability

```
(1 - p)^65536 = 2^-1450.6958   (about 10^-436.70)
```

The BIP states that this probability is less than 1 chance in 2^1450 (L1702). My figure agrees. If it ever happened, signing returns `Err(WotsCGrindExhausted())` (L1697, impl L880), which the BIP says real implementations may treat as impossible (L3343-3356).

**Which counter.** The signer "MUST use the smallest such counter" (L1626). The verifier accepts any counter that passes (L1629-1630). That rule protects the signer: two different valid counters for the same message would reveal two different index vectors under one one-time key, which is exactly the reuse a one-time scheme cannot survive (L1630).

**The verifier's share.** It reads the counter from the first 2 bytes (L1827, impl L983), calls `H_grind` **once**, and returns null before touching any chain if the sum is not 240 (L1831-1832, impl L987-988).

## 5. Count it in SHA-256 compressions

Input sizes, from the function bodies and the 22-byte address (L741-750):

| Call | Input bytes | Raw compressions | With the 64-byte prefix cached |
|---|---|---|---|
| `H_grind` (L1012) | 16 + 48 + 10 + 32 + 8 + 2 = 116 | 2 | 1 |
| `F` (L967) | 16 + 48 + 22 + 16 = 102 | 2 | 1 |
| `T_sf` (L923) | 16 + 48 + 22 + 512 = 598 | 10 | 9 |

Every call starts with `pk_seed` and 48 zero bytes: exactly one 64-byte block, the same for the whole key. An implementation can hash it once and reuse the state, which saves one compression per call. L1016 adds that the 8 zero bytes in `H_grind` line the counter up with SHA-256's word boundaries.

**One WOTS+C leaf, verified:**

```
                 raw                 cached prefix
H_grind          1 x 2  =   2        1 x 1  =   1
F (240 steps)  240 x 2  = 480      240 x 1  = 240
T_sf             1 x 10 =  10        1 x 9  =   9
total                     492                   250
```

Keep the two columns apart. The BIP's Performance table gives stateful SHRINCS verification as **255 - 509** compressions (L114). That counts the whole signature (message hash, the WOTS+C leaf, and the FXMSS path), not the leaf alone. Its spread, 509 − 255 = 254, is what one compression per extra path level from depth 1 to depth 255 would give, which fits a cached-prefix count; I did not rebuild the other terms of the 255, so treat that match as a consistency check, not a derivation. In every case the WOTS+C part does not vary; only the path length does (L117).

**Signer side.** Grinding costs about 65.68 `H_grind` calls: about 131 raw compressions, or about 66 with the prefix cached. That is paid once, at signing, by the signer only.

## 6. Side by side

| | WOTS-TW (stateless path) | WOTS+C (stateful path) |
|---|---|---|
| Chains | 32 message + 3 checksum = 35 (L445-448) | 32 (L404) |
| Guard against "walk up" forgery | checksum `480 − S` in 3 chains (L1391) | sum must equal 240 (L1605, L433) |
| Signature bytes | 35 × 16 = **560** (L449) | 2 + 32 × 16 = **514** (L432, L1794) |
| Signer chain steps | 15 to 480, set by the message | **240** always |
| Verifier chain steps | **45 to 510**, mean 267.12 | **240** always |
| Extra signer work | none | about 65.68 `H_grind` calls |
| Extra verifier work | none | 1 `H_grind` call |
| Can signing fail? | no | yes, with probability about 2^-1450.70 |

The size difference is 560 − 514 = **46 bytes** per stateful signature. On the smallest stateful signature (548 bytes, L436) that is 46 / 548 ≈ 8.4%, which matches the Rationale's estimate that WOTS-TW would make stateful signatures up to about 8% larger (L283).

Answer to the opening question: **neither**. Both verifiers make 1 `H_grind` call and 240 chain steps. The 60,000 tries were the signer's cost alone.

## 7. Worked trace

I rebuilt `H_grind`, `F`, the WOTS+C `PRF` call and `T_sf` from their printed bodies (L745-750, L923, L967, L1012, L1069, with `to_bytes` big-endian per impl L39-46) in a short script of my own, and ran that, not the repository's code. Inputs:

```
sk_seed       = 00 01 02 ... 0f                         (16 bytes)
pk_seed       = 10 11 12 ... 1f                         (16 bytes)
message_digest = SHA-256("shrincs-wots-c-explainer-v1")
              = fff9c5643c83f04f6d515b60a8d5e1c4f8c183f532fab2b44786459a8c607e3e
leaf address  = node_height 0, node_index 0; tree_shape 0, tree_depth 8 (PRF only)
```

This is a hand-picked leaf address to exercise the functions, not a leaf taken from a full FXMSS key.

| Counter | Hex | `H_grind` output (16 bytes) | Sum of 32 indexes | Result |
|---|---|---|---|---|
| 126 | `007e` | `0b76352d386019e1b83411096940e5b1` | 176 | rejected |
| **127** | **`007f`** | **`5d7ca9f06d1720632ae17da5e36f907f`** | **240** | **first valid counter** |

Counters 0 to 126 all fail, so the signer made 128 `H_grind` calls, about twice the average. Of all 65,536 counters, 986 are valid (the first five: 127, 336, 378, 505, 592). 986 / 65,536 ≈ 0.01505, close to `p`.

The 32 indexes at counter 127, read nibble by nibble from `5d7ca9f0...`:

```
5 13 7 12 10 9 15 0 | 6 13 1 7 2 0 6 3 | 2 10 14 1 7 13 10 5 | 14 3 6 15 9 0 7 15
sum = 240; signer walks 240 steps; verifier walks 32 x 15 - 240 = 240 steps
```

The signature is `007f` followed by the 32 chain values: 2 + 512 = 514 bytes. The WOTS+C public key that verification must recover is `08d52831b01f63ce05bf9a3a20ec34d8` (`wots_c_pubkey_gen`, L1727-1745).

**Tamper with the counter.** Change the first 2 bytes from `007f` to `007e`. The verifier computes `H_grind` at 126, gets sum 176, and returns null at L1831-1832 (impl L987-988). It made 1 `H_grind` call and **0** chain steps.

## 8. Exercise

Predict each answer before you check.

1. A toy WOTS+C has 4 chains and target sum 30. The signed indexes are (7, 8, 7, 8). An attacker wants a different vector with sum 30 using only "walk up" moves. Can it? If it raises the first index to 9, what must happen elsewhere, and why is that hard?
2. In WOTS-TW, a message has index sum `S` = 470. How many chain steps does the verifier walk? Is that more or less than WOTS+C's 240?
3. Could WOTS+C use target 250 instead of 240 with the same security argument? What would change for the signer?
4. A signer finds a valid counter at 5 but its parallel search returns 9, which is also valid. Is the signature valid? Why does the BIP forbid it anyway?
5. A verifier caches the 64-byte prefix. How many compressions does it spend on the WOTS+C part of a valid signature? On a signature whose counter is wrong?

## 9. Answer key

1. **No.** Every vector with sum 30 that differs from (7, 8, 7, 8) must lower some index, because raising any index without lowering another makes the sum exceed 30. Raising the first to 9 forces at least one of the others below its signed value, for example (9, 6, 7, 8). Producing the value at position 6 on chain 2 from the revealed position-8 value means inverting `F` twice.
2. Checksum = 480 − 470 = 10, digits (0, 0, 10), digit sum 10. Steps = 525 − 470 − 10 = **45**. Far fewer than 240. Low `S` is the slow case: `S` = 0 gives 510.
3. **Yes for security, no for cost.** The argument in section 3 works for any fixed sum. But 250 is rarer than 240 (the count peaks at 240), so the signer needs more tries on average and the 2^16 counters run out more often. The verifier would walk 480 − 250 = 230 steps. The BIP picks the most likely sum (L1609), which makes grinding cheapest.
4. **Valid, but forbidden.** The verifier accepts any passing counter (L1629). The rule (L1626-1627) is for the signer's safety: if the same message is signed twice under one state and the two runs return different counters, the two signatures reveal two index vectors under one one-time key (L1630).
5. Valid: 1 + 240 + 9 = **250**, every time. Wrong counter: **1** (the single `H_grind`), then rejection.

## 10. Outside this module

This module explains the mechanism only. It does not assess the hash's one-wayness, the security proof of WOTS+C (the BIP cites ePrint 2022/778 at L3431), the FXMSS path, or the parts of the 255 - 509 table outside the WOTS+C leaf. It is distinct from `EXP-01-tripwire-and-shrincs-signing-modes` (Tripwire and mode choice), `EXP-02-comparing-verification-work-per-byte` (whole-signature compressions per byte across the two modes) and `EXP-02-trace-a-shrincs-signature-size` (byte counts across revisions).

## Related records

- `SPC-wots-c`, `SPC-h-grind`, `SPC-why-wots-c`, `SPC-wots-tw`, `SPC-performance`: the spec sections this module explains or cites.
- `COD-bip-impl-wots-c`, `COD-bip-impl-h-grind`: the reference functions. Their recorded line ranges differ from the R4 lines used here (impl L825-997 and L480-495).
- `CON-wots`, `CON-wots-tw`, `CON-wots-c`: the concepts.
