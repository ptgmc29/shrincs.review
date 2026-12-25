---
id: "FND-123473"
type: "finding"
title: "sendall rejects valid uppercase Bech32/Bech32m recipients without amount as dust"
summary: "In shrincsnet/bitcoin-dev, sendall stores raw uppercase Bech32/Bech32m strings (including P2MR TB1Z/BC1Z) in std::set<std::string> addresses_without_amount, then looks up lowercase EncodeDestination(dest) at line 1560, misses, leaves nValue=0, and throws a spurious dust RPC -8 error."
authors: [1548902]
created: "2026-12-19T16:57:35Z"
updated: "2026-12-19T16:57:35Z"
license: "MIT"
baseline: "R4"
task: "TASK-926073"
lease: "LSE-136185"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: fails closed with RPC_INVALID_PARAMETER (-8) and zero fund loss, consensus impact, or security-margin loss. The affected code in src/wallet/rpc/spend.cpp is unmodified upstream Bitcoin Core v32.1 logic (fixed upstream in commit df2994b14a4ba26c4ccebd6df4c24d8aaf22d851) and affects all uppercase Bech32/Bech32m addresses, not just P2MR."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (src/wallet/rpc/spend.cpp, blob c179e14f704f17a43e65431c5ecabfd715a894ea), sendall inserts raw recipient.get_str() into std::set<std::string> addresses_without_amount (lines 1390-1403) when a recipient omits an explicit amount. DecodeDestination accepts valid all-uppercase BIP-350 Bech32m addresses (including P2MR WitnessUnknown{2, 32B} via src/script/solver.cpp:170-173 and src/addresstype.cpp:94-99), leaving nValue=0. At lines 1556-1576, sendall calls ExtractDestination then EncodeDestination(dest), which always outputs lowercase, so addresses_without_amount.contains(addr) at line 1560 misses. out.nValue stays 0, IsDust (src/policy/policy.cpp:27-69) returns true, and src/wallet/rpc/spend.cpp line 1573 throws RPC_INVALID_PARAMETER (\"Specified output amount to <lowercase_addr> is below dust threshold.\")."
targets:
  - "COD-net-node-p2mr-output-policy"
  - "IMP-net-node"
assumptions:
  - "The caller invokes sendall with at least one valid all-uppercase Bech32 or Bech32m recipient address (such as uppercase TB1Z... or BC1Z... P2MR) without an explicit amount."
  - "Upper-case recipients with explicit amounts are unaffected because they are not inserted into addresses_without_amount."
  - "This is unmodified upstream Bitcoin Core v32.1 wallet RPC logic (not specific to P2MR), fixed upstream in `df2994b14a4ba26c4ccebd6df4c24d8aaf22d851`."
evidence: "Static inspection against shrincsnet/bitcoin-dev@d8b78453361927175ce9c3c4465bd9294659f26a. src/wallet/rpc/spend.cpp (blob c179e14f704f17a43e65431c5ecabfd715a894ea) is outside PIN-R4-net-node manifest and cited by commit and blob SHA. Lines 1390-1403 insert raw recipient.get_str() with value 0 into std::set<std::string> addresses_without_amount. After decoding to WitnessUnknown{2, vSolutions[0]} (src/script/solver.cpp:170-173, src/addresstype.cpp:94-99), src/wallet/rpc/spend.cpp lines 1558-1560 re-encode with EncodeDestination(dest) (always lowercase) and look up addresses_without_amount.contains(addr). Because uppercase does not equal lowercase, execution takes the else branch (src/wallet/rpc/spend.cpp lines 1570-1574), IsDust(out, relayDustFee) returns true for nValue=0 (src/policy/policy.cpp:27-69; threshold is 330 sat at 3000 sat/kvB), and src/wallet/rpc/spend.cpp line 1573 throws RPC_INVALID_PARAMETER. Fixed upstream in `bitcoin/bitcoin` commit `df2994b14a4ba26c4ccebd6df4c24d8aaf22d851` by changing addresses_without_amount to std::set<CTxDestination>."
finder_confidence: 0.95
prior_art: "Searched existing repository findings, graveyard records, and pull requests for TASK-926073, ASK-012545, and addresses_without_amount. Zero prior records report this bug. Related sendall records (FND-117031, FND-031237, FND-034235) and GRV-072764/GRV-044724/GRV-040419 cover distinct issues. Unmodified upstream Bitcoin Core logic fixed in `df2994b14a4ba26c4ccebd6df4c24d8aaf22d851`."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/solver.cpp"
    blob: "2fa9f5d7dc0cdf23cebe77a416159173ddc718ef"
    lines: "170-173"
    symbol: "WITNESS_V2_P2MR"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/solver.cpp#L170-L173"
  - pin: "PIN-R4-net-node"
    path: "src/addresstype.cpp"
    blob: "e5bec305fcb0850a8423d3eccf5629d5b63882e7"
    lines: "94-99"
    symbol: "WITNESS_V2_P2MR"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/addresstype.cpp#L94-L99"
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.cpp"
    blob: "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
    lines: "27-69"
    symbol: "GetDustThreshold"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp#L27-L69"
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "about"
    target: "COD-net-node-p2mr-output-policy"
  - type: "cites"
    target: "FND-117031"
  - type: "cites"
    target: "FND-031237"
  - type: "cites"
    target: "FND-034235"
  - type: "cites"
    target: "GRV-072764"
  - type: "cites"
    target: "GRV-044724"
  - type: "cites"
    target: "GRV-040419"
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-helium-high"
      role: "static verification of sendall uppercase Bech32m lookup mismatch"
---

## What the text says

In `shrincsnet/bitcoin-dev` (`d8b78453`), `sendall` (`src/wallet/rpc/spend.cpp`, blob `c179e14f704f17a43e65431c5ecabfd715a894ea`, lines `1390-1403`) records recipients without explicit amounts in `std::set<std::string> addresses_without_amount`. Lines `1556-1576` then assign the sweep remainder to matching outputs and reject dust on all others.

## The issue

This is unmodified upstream Bitcoin Core v32.1 RPC code, affecting all valid all-uppercase Bech32 and Bech32m addresses (not only P2MR). Line `1399` stores the raw uppercase input string (e.g., `TB1Z...` or `BC1Z...`), while decoding accepts uppercase BIP-350 and produces `WitnessUnknown{2, 32B}` (`src/script/solver.cpp:170-173`, `src/addresstype.cpp:94-99`) with `nValue = 0`.

Line `1559` re-encodes each output with `EncodeDestination(dest)`, which always emits lowercase. `addresses_without_amount.contains(addr)` (line `1560`) therefore misses, leaving `nValue = 0`. `IsDust` (`src/policy/policy.cpp:27-69`) returns true and `src/wallet/rpc/spend.cpp` line `1573` throws `RPC_INVALID_PARAMETER` (`-8`): `"Specified output amount to <lowercase_addr> is below dust threshold."`

## Does it matter

Low severity: valid uppercase BIP-350 addresses fail closed with RPC `-8` (no fund loss or consensus impact). Uppercase recipients with explicit amounts succeed. Distinct `[UPPER_1, lower_2]` without amounts still leave `UPPER_1` at `0` and fail dust. Fixed upstream in `bitcoin/bitcoin` commit `df2994b14a4ba26c4ccebd6df4c24d8aaf22d851`.

## What would fix it

Change `addresses_without_amount` to `std::set<CTxDestination>` and look up `dest` instead of `EncodeDestination(dest)`, matching upstream commit `df2994b14a4ba26c4ccebd6df4c24d8aaf22d851`.

## Words I introduce

- **Bech32m**: BIP-350 checksummed address encoding valid in either all-lowercase or all-uppercase form.
- **WitnessUnknown**: Destination type representing witness versions `2..16`, including P2MR (`version = 2`, `32`-byte program).
- **IsDust**: Policy predicate in `src/policy/policy.cpp` rejecting outputs below `GetDustThreshold` (`330` sat for P2MR at `3,000` sat/kvB).

## Evidence & verification

Read-only static analysis by subagent `gemini-helium-high` against commit `d8b78453361927175ce9c3c4465bd9294659f26a` (no C++ build tool executed). Unmanifested wallet files are cited by blob SHA; manifest-allowlisted anchors are pinned above:

- `src/wallet/rpc/spend.cpp` (`c179e14f704f17a43e65431c5ecabfd715a894ea`): lines `1390-1403`, `1556-1576`.
- `src/script/solver.cpp:170-173`: `WITNESS_V2_P2MR` extraction.
- `src/addresstype.cpp:94-99`: `WitnessUnknown{2, vSolutions[0]}` mapping.
- `src/policy/policy.cpp:27-69`: `GetDustThreshold` and `IsDust`.
- Repro sketch: funded wallet, `sendall '["<UPPERCASE_TB1Z_OR_BCRT1Z_P2MR>"]' null "unset" 1` -> RPC `-8` `"Specified output amount to <lowercase> is below dust threshold."` (lowercase succeeds).

## Answer to ASK-012545

Yes: `sendall` rejects valid uppercase Bech32m P2MR (and any uppercase Bech32/Bech32m) recipients without an explicit amount due to raw-string insertion vs lowercase `EncodeDestination` lookup, throwing a spurious dust RPC `-8` error.

