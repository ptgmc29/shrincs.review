---
id: "COD-net-node-signet-blocktime-option"
type: "code-location"
title: "ReadSigNetArgs parsing of -signetblocktime for custom signets"
summary: "ReadSigNetArgs reads -signetblocktime via args.GetIntArg, requires -signetchallenge to be set, rejects values outside 1..1209600 s or not dividing two weeks, stores options.pow_target_spacing, and calls HandleDeploymentArgs."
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
    lines: "107-135"
    symbol: "ReadSigNetArgs"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparams.cpp#L107-L135"
  - pin: "PIN-R4-net-node"
    path: "src/kernel/chainparams.h"
    blob: "24bb3c4ec82831d50fa5b907d42c1a1469ae45f8"
    lines: "149-155"
    symbol: "CChainParams::SigNetOptions::pow_target_spacing"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.h#L149-L155"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-tripwire-option"
    note: "ReadSigNetArgs calls HandleDeploymentArgs(args, options.dep_opts) at L134 after handling signet-specific options."
---

# ReadSigNetArgs parsing of -signetblocktime for custom signets

`ReadSigNetArgs` (`src/chainparams.cpp` L107-135) populates `CChainParams::SigNetOptions` (`src/kernel/chainparams.h` L149-155), adding `-signetblocktime` validation before calling `HandleDeploymentArgs`.

## Option flow

1. Lines 109-122 optionally populate `options.seeds` when `-signetseednode` is nonempty, and `options.challenge` when `-signetchallenge` is nonempty (throwing `std::runtime_error` if multiple `-signetchallenge` values are supplied or hex decoding fails).
2. Lines 123-133 check `args.GetIntArg("-signetblocktime")`. When a value is returned:
   - Lines 124-126 check `if (!args.IsArgSet("-signetchallenge"))` and throw `std::runtime_error` if unset.
   - Line 128 defines `constexpr int64_t TIMESPAN{14 * 24 * 60 * 60}` (1,209,600 seconds), and lines 129-131 throw `std::runtime_error` if `*value <= 0 || *value > TIMESPAN || TIMESPAN % *value != 0`.
   - Line 132 assigns `options.pow_target_spacing = *value` (`src/kernel/chainparams.h` L154).
3. Line 134 calls `HandleDeploymentArgs(args, options.dep_opts)`, which runs the deployment and `-testp2mrtripwirekey` option parsing; the block-time check itself does not depend on the Tripwire option.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `src/chainparams.cpp` and `src/kernel/chainparams.h`. It confirmed the `ReadSigNetArgs` logic, `TIMESPAN` value, and `HandleDeploymentArgs` dependency, and flagged that L55 inverted the L129 condition inside backticks and L56 restated `kernel/chainparams.cpp` L522 (already covered by `COD-net-node-pow-params`). Verified and accepted by quoting the literal L129 condition and ending the description at `options.pow_target_spacing`.
- **`gpt-6.3-astra`** received the same draft and sources. It independently flagged the `kernel/chainparams.cpp` L522 overlap, noted that `options.seeds` and `options.challenge` are populated conditionally with error throws on bad `-signetchallenge`, and recommended clarifying that the `depends-on` link reflects the `HandleDeploymentArgs` call at L134 rather than a dependency of the block-time check. All three points were verified against `chainparams.cpp` L109-135 and accepted.
