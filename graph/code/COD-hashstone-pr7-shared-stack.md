---
id: "COD-hashstone-pr7-shared-stack"
type: "code-location"
title: "Hashstone PR 7: SharedStackItem 6,000-byte stack sharing, hash/truth memoization & DoS bounds"
summary: "SharedStackItem reference-counted >520B storage, lazy RIPEMD160/SHA1/SHA256 & CastToBool memoization, OP_HASH160/OP_HASH256 chained hashing, EvalScriptImpl template, and worst-case 4M-WU block validation algebra."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-22"
updated: "2026-12-22"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "445-580"
    symbol: "HashItem, SharedStackItem, EvalScriptImpl & ExecuteWitnessScript"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L445-L580"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/script.h"
    blob: "9d407e51e512387b7d75fb900999019b4e401f04"
    symbol: "MAX_TAPSCRIPT_C2_ELEMENT_SIZE (6,000) & MaxScriptElementSize"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.h"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/large_stack_item_tests.cpp"
    blob: "4f3797fbca5c7a3d8903924486b6bd93447bdbe3"
    lines: "1-208"
    symbol: "Unit tests for SharedStackItem sharing, truth value, and hash memoization"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L1-L208"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/bench/verify_script.cpp"
    blob: "8afa79841bbbee59b591ac992f548c1df090f091"
    symbol: "Benchmark harness for 6,000-byte tapleaf 0xc2 scripts"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/bench/verify_script.cpp"
links:
  - type: "part-of"
    target: "IMP-hashstone-bitcoin"
  - type: "implements"
    target: "SPC-hashstone-tapscript-c2"
license: "MIT"
---

# Hashstone PR 7: `SharedStackItem` & 6,000-Byte Stack DoS Defense

Covers `SharedStackItem` in `src/script/interpreter.cpp`, `EvalScriptImpl<Item>`, `large_stack_item_tests.cpp`, behavioral equivalence with `std::vector<unsigned char>` across every opcode, and worst-case CPU/memory validation bounds on unmemoized paths (`OP_EQUAL`, 1,000 distinct 6,000B elements, altstack, sighash).
