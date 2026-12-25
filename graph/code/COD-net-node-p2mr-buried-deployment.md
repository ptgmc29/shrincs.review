---
id: "COD-net-node-p2mr-buried-deployment"
type: "code-location"
title: "P2MR buried deployment enum, consensus parameters and name lookup"
summary: "Adds DEPLOYMENT_P2MR to Consensus::BuriedDeployment, P2MRHeight (default INT_MAX) and p2mr_tripwire_script to Consensus::Params, wires DeploymentHeight, and maps DEPLOYMENT_P2MR to the string \"p2mr\" in deploymentinfo.cpp."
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
    path: "src/consensus/params.h"
    blob: "2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a"
    lines: "26-38"
    symbol: "Consensus::BuriedDeployment::DEPLOYMENT_P2MR, ValidDeployment"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/consensus/params.h#L26-L38"
  - pin: "PIN-R4-net-node"
    path: "src/consensus/params.h"
    blob: "2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a"
    lines: "113-120"
    symbol: "Consensus::Params::P2MRHeight, Consensus::Params::p2mr_tripwire_script"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/consensus/params.h#L113-L120"
  - pin: "PIN-R4-net-node"
    path: "src/consensus/params.h"
    blob: "2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a"
    lines: "153-170"
    symbol: "Consensus::Params::DeploymentHeight"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/consensus/params.h#L153-L170"
  - pin: "PIN-R4-net-node"
    path: "src/deploymentinfo.cpp"
    blob: "d2680c06cd3265fb99ee9a7aebaaacbebc4b6c15"
    lines: "18-54"
    symbol: "DeploymentName, GetBuriedDeployment"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/deploymentinfo.cpp#L18-L54"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "implements"
    target: "SPC-net-node-p2mr-signet"
    note: "Defines P2MR as a buried deployment inactive on all networks by default and named \"p2mr\"."
---

# P2MR buried deployment enum, consensus parameters and name lookup

P2MR is registered in `Consensus::BuriedDeployment` (rather than in `Consensus::DeploymentPos` version bits) across `src/consensus/params.h` and `src/deploymentinfo.cpp`, with an activation height that defaults to inactive rather than a historical block height.

## Consensus definitions (`src/consensus/params.h`)

- **`BuriedDeployment` and `ValidDeployment` (L26-38):** Appends `DEPLOYMENT_P2MR` (L36) after `DEPLOYMENT_SEGWIT` (L34) and updates `ValidDeployment(BuriedDeployment dep)` to `return dep <= DEPLOYMENT_P2MR;` (L38).
- **Consensus parameter fields (L113-120):** Adds `int P2MRHeight{std::numeric_limits<int>::max()};` (L116), keeping P2MR inactive by default across networks (the comment notes overriding it via `-testactivationheight=p2mr@<height>`, such as on a custom signet; mainnet startup separately rejects `-testactivationheight`), and adds `std::vector<uint8_t> p2mr_tripwire_script;` (L120) for the Tripwire output scriptPubKey.
- **`DeploymentHeight` (L153-170):** Maps `DEPLOYMENT_P2MR` to `P2MRHeight` (L166-167).

## Name conversion (`src/deploymentinfo.cpp`)

- **`DeploymentName` (L18-36):** Returns `"p2mr"` for `Consensus::DEPLOYMENT_P2MR` (L32-33).
- **`GetBuriedDeployment` (L38-54):** Parses `"p2mr"` into `Consensus::BuriedDeployment::DEPLOYMENT_P2MR` (L50-51), returning `std::nullopt` for unrecognized names. `VersionBitsDeploymentInfo` (L11-16) lists only `"testdummy"`, so P2MR does not appear in version-bits deployment tables.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `src/consensus/params.h` and `src/deploymentinfo.cpp`. It verified all line references and `implements SPC-net-node-p2mr-signet`, and flagged "BIP 90-style" as misleading since `P2MRHeight` defaults to inactive rather than a historical activation height. Verified against `params.h` L21-24 and L113-116 and accepted.
- **`gpt-6.3-astra`** received the same draft and sources. It flagged three precision issues—adding the mainnet `-testactivationheight` qualification, dropping the comparative word "unchanged" on `VersionBitsDeploymentInfo`, and citing both L34 and L36 explicitly—all of which were verified and accepted. Its suggestion to drop `implements SPC-net-node-p2mr-signet` under a stricter link whitelist was overruled because `TASK-045415` explicitly permits `implements` links to `SPC-net-node-*` and both reviewers confirmed the spec match.
