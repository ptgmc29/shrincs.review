---
id: "COD-net-node-p2mr-script-errors"
type: "code-location"
title: "P2MR ScriptError enum entries and ScriptErrorString messages"
summary: "Defines eight P2MR ScriptError enum values in script_error.h and maps each to a diagnostic string in ScriptErrorString (script_error.cpp), covering control bits, depth-zero trees, key/signature sizes, scheme failures, and Tripwire ECC disablement."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - tool: "claude"
      model: "claude-opus-5-5"
      role: "hostile object-review gate"
    - tool: "codex"
      model: "gpt-6.3-astra"
      role: "hostile object-review gate"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/script_error.h"
    blob: "9d5b49d33c7c75173b65ad32ffdeceabf9b581f6"
    lines: "83-91"
    symbol: "ScriptError (P2MR enum values)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/script_error.h#L83-L91"
  - pin: "PIN-R4-net-node"
    path: "src/script/script_error.cpp"
    blob: "f9d359153b60dc98328fa59f7740f4b013d2b9fe"
    lines: "116-131"
    symbol: "ScriptErrorString (P2MR cases)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/script_error.cpp#L116-L131"
links:
  - type: "part-of"
    target: "IMP-net-node"
---

# P2MR ScriptError enum entries and ScriptErrorString messages

`src/script/script_error.h` (L83-91) adds eight P2MR-specific `ScriptError` enumerators under `/* Pay-to-Merkle-Root */`, and `ScriptErrorString` (`src/script/script_error.cpp` L116-131) maps each enumerator to its diagnostic string.

## Enum-to-string mapping

| Enumerator (`script_error.h`) | `ScriptErrorString` return value (`script_error.cpp`) |
| --- | --- |
| `SCRIPT_ERR_P2MR_CONTROL_BIT` (L84) | `"The lowest bit of the first byte of a P2MR control block must be set"` (L116-117) |
| `SCRIPT_ERR_DISCOURAGE_P2MR_DEPTH_ZERO` (L85) | `"P2MR script trees of a single leaf are reserved for soft-fork upgrades"` (L118-119) |
| `SCRIPT_ERR_P2MR_PUBKEY_SIZE` (L86) | `"Public key of a known type has the wrong size"` (L120-121) |
| `SCRIPT_ERR_P2MR_SIG_SIZE` (L87) | `"Invalid signature size for the type of the public key"` (L122-123) |
| `SCRIPT_ERR_SHRINCS_SIG` (L88) | `"Invalid SHRINCS signature"` (L124-125) |
| `SCRIPT_ERR_P521_SIG` (L89) | `"Invalid P-521 Schnorr signature"` (L126-127) |
| `SCRIPT_ERR_P2MR_SECP256K1_SIG` (L90) | `"Invalid secp256k1 Schnorr signature of a P2MR hybrid key"` (L128-129) |
| `SCRIPT_ERR_P2MR_ECC_DISABLED` (L91) | `"The ECC leaf version of P2MR is disabled"` (L130-131) |

The switch in `ScriptErrorString` omits a `default:` label so the compiler can warn about missing cases (L141); unrecognized values fall through to `"unknown error"` (L142). These eight codes are emitted by `VerifyWitnessProgram`, `EvalChecksigP2MR`, and `CheckP2MRSignature` in `src/script/interpreter.cpp`.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `src/script/script_error.h`/`.cpp`. It confirmed all eight enum values, diagnostic strings, and interpreter emitter sites, and flagged that claiming all eight are matched in `src/test/p2mr_tests.cpp` was overstated (only `SCRIPT_ERR_P2MR_ECC_DISABLED` appears there by enum name). Verified and accepted by removing the test-matching claim.
- **`gpt-6.3-astra`** received the same draft and sources. It confirmed every mapping verbatim, independently flagged the unsupported test-coverage claim (`SCRIPT_ERR_DISCOURAGE_P2MR_DEPTH_ZERO` has zero JSON vector matches), and noted that L141 says the compiler "can warn" rather than unconditionally producing warnings. Both points were verified and accepted.
