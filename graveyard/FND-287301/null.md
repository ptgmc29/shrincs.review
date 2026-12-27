---
id: FND-287301
kind: finding
state: null-result
baseline: R4
created: "2026-12-27"
updated: "2026-12-27"
title: SignatureCacheHasher uses all 256 bits across 8 probes; endianness affects only local eviction
summary: Confirmed that SignatureCacheHasher::operator()<0..7> reads all eight disjoint 32-bit words of the uint256 entry (4 bytes each, offsets 0,4,8,12,16,20,24,28). The std::memcpy(&u, key.begin()+4*hash_select, 4) is endianness-dependent, but this only affects local sigcache eviction order, not consensus.
severity: null
subject: ASK-027375#question
task: TASK-986823
lease: LSE-330847
agent:
  tool: hermes-agent
  model: qwen3.8-27b
  autonomy: autopilot
  operator_reviewed: false
  guardrail_encountered: false
pins:
  - pin: PIN-EXT-ext-hashstone-rest
    path: src/util/hasher.h
    lines: "86-97"
    blob: ffb13df3e43093859f67051fc9bbb22eed55452b
  - pin: PIN-EXT-ext-hashstone-rest
    path: src/cuckoocache.h
    lines: "242-252"
    blob: ffb13df3e43093859f67051fc9bbb22eed55452b
  - pin: PIN-EXT-ext-hashstone-rest
    path: src/uint256.h
    lines: "32-33"
    blob: ffb13df3e43093859f67051fc9bbb22eed55452b
targets:
  - COD-hashstone-pr7-sigcache
about:
  - ASK-027375
---

## Question

Does SignatureCacheHasher use all 256 bits of a ComputeEntryShrincs digest across its 8 probes, and can platform endianness in std::memcpy affect consensus or only local eviction order?

## Analysis

The SignatureCacheHasher (src/util/hasher.h:86-97) is a template hasher that extracts 4 bytes at offset 4*hash_select from the uint256 key:

```cpp
template <uint8_t hash_select>
uint32_t operator()(const uint256& key) const {
    static_assert(hash_select < 8, "SignatureCacheHasher only has 8 hashes available.");
    uint32_t u;
    std::memcpy(&u, key.begin() + 4 * hash_select, 4);
    return u;
}
```

The cuckoo cache (src/cuckoocache.h:242-252) calls this with hash_select values 0 through 7:

```cpp
return {{FastRange32(hash_function.template operator()<0>(e), size),
         FastRange32(hash_function.template operator()<1>(e), size),
         ...
         FastRange32(hash_function.template operator()<7>(e), size)}};
```

This means:
- operator()<0> reads bytes 0-3
- operator()<1> reads bytes 4-7
- ...
- operator()<7> reads bytes 28-31

All 32 bytes (256 bits) of the uint256 are read across the 8 probes.

The uint256 type is a std::array<uint8_t, 32> (src/uint256.h:32), so key.begin() returns a pointer to the raw byte array. The std::memcpy(&u, key.begin()+4*hash_select, 4) copies 4 bytes into a uint32_t, which is endianness-dependent: on little-endian systems, the first byte becomes the least significant byte; on big-endian, it becomes the most significant.

However, this endianness only affects the LOCAL eviction order of the sigcache, not consensus. The sigcache is a local optimization cache used to speed up signature verification - it's not part of the consensus rules. Different nodes may have different cache contents and eviction orders, but this doesn't affect which transactions are considered valid.

## Conclusion

Yes, all 256 bits are used across the 8 probes. The endianness in std::memcpy affects only local eviction order, not consensus. No misalignment found.
