---
id: "COD-net-node-p2mr-tripwire-option"
type: "code-location"
title: "CLI parsing for -testp2mrtripwirekey into DeploymentOptions"
summary: "HandleDeploymentArgs reads -testp2mrtripwirekey, hex-decodes it with TryParseHex, rejects values that fail decoding or are not 66 bytes long, and stores the bytes in CChainParams::DeploymentOptions::p2mr_tripwire_key."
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
    path: "src/chainparams.cpp"
    blob: "bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7"
    lines: "48-54"
    symbol: "HandleDeploymentArgs (-testp2mrtripwirekey parsing)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparams.cpp#L48-L54"
  - pin: "PIN-R4-net-node"
    path: "src/kernel/chainparams.h"
    blob: "24bb3c4ec82831d50fa5b907d42c1a1469ae45f8"
    lines: "139-144"
    symbol: "CChainParams::DeploymentOptions::p2mr_tripwire_key"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.h#L139-L144"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "implements"
    target: "SPC-net-node-p2mr-signet"
    note: "Parses -testp2mrtripwirekey into CChainParams::DeploymentOptions::p2mr_tripwire_key."
---

# CLI parsing for -testp2mrtripwirekey into DeploymentOptions

Inside `HandleDeploymentArgs` (`src/chainparams.cpp` L48-54), the node parses `-testp2mrtripwirekey` into the `p2mr_tripwire_key` field added to `CChainParams::DeploymentOptions` (`src/kernel/chainparams.h` L139-144).

## Option validation and storage

1. Line 48 reads the optional string argument via `args.GetArg("-testp2mrtripwirekey")`.
2. Line 49 hex-decodes it with `TryParseHex<uint8_t>(*tripwire_key)`.
3. Lines 50-52 check `if (!key || key->size() != 66)` and throw `std::runtime_error` on invalid hex or any decoded length other than 66 bytes. Only hex decoding and exact 66-byte length are checked here; curve-point validation is not performed in this block.
4. Line 53 stores the decoded vector in `options.p2mr_tripwire_key` (`src/kernel/chainparams.h` L143, documented at L142 as the P-521 public key of the P2MR Tripwire replacing the default NUMS key).

`HandleDeploymentArgs` is called by `ReadMainNetArgs`, `ReadTestNetArgs` (used for both `TESTNET` and `TESTNET4`), `ReadSigNetArgs`, and `ReadRegTestArgs`, populating `dep_opts` before each network's `CChainParams` factory constructs its parameters.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `src/chainparams.cpp` and `src/kernel/chainparams.h`. It flagged that pinning `-testactivationheight` (L26-46) and `ReadMainNetArgs`/`ReadTestNetArgs`/`ReadRegTestArgs` (L97-105, L137-143) covered unchanged upstream Bitcoin Core code, that `TESTNET4` was omitted, that `CreateChainParams` passes options to factory constructors rather than calling `ApplyDeploymentOptions` directly, and that the code only checks 66 decoded bytes. All points were verified and accepted: the `chainparams.cpp` pin was narrowed to L48-54, the title and prose were focused strictly on `-testp2mrtripwirekey`, `TESTNET4` and the factory path were corrected, and the `depends-on COD-net-node-p2mr-buried-deployment` link (which belonged only to L41) was removed.
- **`gpt-6.3-astra`** received the same draft and sources. It independently flagged `TESTNET4`, hex-and-length-only validation, the mainnet `-testactivationheight` conflation, and unpinned `-vbparams`/`CreateChainParams` references (all accepted). Its suggestion to drop `implements SPC-net-node-p2mr-signet` under a stricter link whitelist was overruled because `TASK-045415` permits `implements` links to `SPC-net-node-*` and both reviewers confirmed the spec match.
