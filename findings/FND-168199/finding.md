---
id: "FND-168199"
type: "finding"
title: "InferScript omits IsNotSatisfiable on Miniscript and emits unparseable descriptors"
summary: "In shrincsnet/bitcoin-dev, InferScript checks node->IsSane() without !node->IsNotSatisfiable(), so InferDescriptor and decodescript emit wsh(0), sh(wsh(0)), tr(K,0), and and_v(v:pk(K),0) descriptors that Parse() rejects and whose P2WSH IsSolvable() is true while MaxSatisfactionWeight() is nullopt."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-121068"
lease: "LSE-191458"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: an RPC and descriptor-inference round-trip defect plus solvable-vs-weight inconsistency in shrincsnet/bitcoin-dev (src/script/descriptor.cpp and src/rpc/rawtransaction.cpp). On provably unsatisfiable scripts such as OP_0 or <K> OP_CHECKSIGVERIFY OP_0, decodescript and InferDescriptor emit checksummed Miniscript descriptors rejected by Parse(), and WSHDescriptor/SHDescriptor report IsSolvable()==true while MaxSatisfactionWeight() and MaxSatisfactionElems() return nullopt. No consensus break, signature forgery, or fund theft occurs."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, InferScript (src/script/descriptor.cpp L2925-2937) infers a MiniscriptDescriptor whenever node && node->IsSane(), omitting the && !node->IsNotSatisfiable() check enforced by ParseScript (L2728-2750). Because JUST_0 (OP_0) and and_v(v:pk(K),0) carry Miniscript type flags B, m, s, k (src/script/miniscript.cpp L104), IsSane() returns true while IsNotSatisfiable() returns true (GetStackSize() and GetWitnessSize() are std::nullopt). Consequently, InferDescriptor and decodescript (src/rpc/rawtransaction.cpp L595-604 via ScriptToUniv) emit checksummed descriptors such as wsh(0)#a0qjqdfq, sh(wsh(0))#f45zwpau, tr(<K>,0)#0q5q6q6f, and wsh(and_v(v:pk(<K>),0))#mt9lg2nv that Parse() immediately rejects as 'not satisfiable', and WSHDescriptor/SHDescriptor report IsSolvable()==true while MaxSatisfactionWeight() and MaxSatisfactionElems() return std::nullopt."
targets:
  - "COD-net-node-p2mr-type-and-decodescript"
  - "IMP-net-node"
assumptions:
  - "A caller inspects a P2WSH, P2SH-P2WSH, or P2TR output/script containing a sane-but-unsatisfiable Miniscript such as OP_0 or <K> OP_CHECKSIGVERIFY OP_0 via decodescript or InferDescriptor, then passes the emitted descriptor string to Parse() (getdescriptorinfo, importdescriptors, deriveaddresses, scantxoutset) or queries MaxSatisfactionWeight() on the inferred descriptor."
  - "Inherited from upstream Bitcoin Core v32.1 in the pinned shrincsnet/bitcoin-dev node at commit d8b78453361927175ce9c3c4465bd9294659f26a."
evidence: "Compiled and executed C++ reproducer (evidence/repro_infer_unsat.cpp, output in evidence/repro_infer_unsat_output.txt) linked directly against unmodified src/script/descriptor.cpp, src/script/miniscript.cpp, and src/core_io.cpp from shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (supplementary unpinned blobs: src/script/miniscript.h ddd56e9465142865ba1cf7811f624962ff5d2071, src/script/miniscript.cpp 81160883db279f23a4e1922bf318117c3d569f85)."
evidence_receipts:
  - pin_index: 0
    method: "runner"
    claim: "Unmodified InferDescriptor and ScriptToUniv emit wsh(0)#a0qjqdfq, sh(wsh(0))#f45zwpau, tr(G,0)#0q5q6q6f, and and_v(v:pk(G),0) variants with IsSolvable()==true, nullopt P2WSH weight/elems, and Parse() rejecting all 5 as 'is not satisfiable' while control P2WSH(pk(G)) passes."
    result: "supports"
    limitations: "Standalone C++ harness links unmodified descriptor.cpp, miniscript.cpp, and core_io.cpp at d8b78453 rather than launching bitcoind; exercises the exact ScriptToUniv and InferDescriptor/Parse code paths."
  - pin_index: 1
    method: "source"
    claim: "decodescript (src/rpc/rawtransaction.cpp L595-604) wraps nonstandard scripts like 0x00 (OP_0) into P2WSH, populates provider.scripts, and invokes ScriptToUniv(..., &provider) -> InferDescriptor(segwitScr, provider)."
    result: "supports"
    limitations: "Static inspection of decodescript RPC handler coupled with direct execution of its ScriptToUniv and InferDescriptor callees."
finder_confidence: 0.99
prior_art: "Searched all merged findings and open PRs on shrincsnet/shrincs.review and ran MCP duplicate_check (duplicate: false, max similarity 0.235). Prior target record GRV-106697 verified that decodescript sets can_wrap=false for TxoutType::WITNESS_V2_P2MR; this finding extends that check to decodescript's can_wrap_P2WSH -> ScriptToUniv -> InferDescriptor path (rawtransaction.cpp L595-604, descriptor.cpp L2925-2937), where non-P2MR scripts such as OP_0 produce unparseable Miniscript descriptors. FND-027261 covers InferPubkey/InferXOnlyPubkey IsFullyValid() and MULTISIG bare/P2SH caps (L2235-2262, L2855-2868) and does not cover Miniscript inference or IsNotSatisfiable()."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/descriptor.cpp"
    blob: "211ccc956cbdcd119b8f505ec252b3ea9e0a23db"
    lines: "2925-2937"
    symbol: "InferScript (Miniscript branch checks node->IsSane() without !node->IsNotSatisfiable(), diverging from ParseScript L2728)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/descriptor.cpp#L2925-L2937"
  - pin: "PIN-R4-net-node"
    path: "src/rpc/rawtransaction.cpp"
    blob: "ef643ba153c1d7722846b81e52fcc898bb943d78"
    lines: "595-604"
    symbol: "decodescript (P2WSH wrapping path passing WitnessV0ScriptHash and provider to ScriptToUniv -> InferDescriptor)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/rawtransaction.cpp#L595-L604"
links:
  - type: "about"
    target: "COD-net-node-p2mr-type-and-decodescript"
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R4-net-node"
  - type: "cites"
    target: "GRV-106697"
---

## What the text says

In the SHRINCSNET node (`src/script/descriptor.cpp`, lines 2728–2750), `ParseScript` rejects any Miniscript expression where `!node->IsSane() || node->IsNotSatisfiable()`. In `src/rpc/rawtransaction.cpp` (lines 595–604), `decodescript` wraps non-standard scripts into a P2WSH output and calls `ScriptToUniv` to emit an inferred descriptor string under `"segwit.desc"`.

## The issue

This finding is about the SHRINCSNET node (`shrincsnet/bitcoin-dev`), not the SHRINCS signature scheme. In `src/script/descriptor.cpp` (lines 2925–2937), `InferScript` wraps a decoded Miniscript node whenever `node && node->IsSane()`, omitting `&& !node->IsNotSatisfiable()`. Because `0` (`OP_0`) and `and_v(v:pk(K),0)` vacuously satisfy `IsSane()` while being provably unsatisfiable, `InferDescriptor` and `decodescript` emit checksummed descriptors such as `wsh(0)` and `tr(K,0)` that `Parse()` rejects.

## Does it matter

Yes. RPC callers that feed `"segwit.desc"` from `decodescript "00"` or an inferred descriptor from `InferDescriptor` into `getdescriptorinfo`, `importdescriptors`, `deriveaddresses`, or `scantxoutset` fail with `"is not satisfiable"` instead of receiving a valid `addr(...)` or `rawtr(...)` fallback. In addition, the inferred `wsh(...)` and `sh(wsh(...))` descriptors report `IsSolvable() == true` while returning no value from `MaxSatisfactionWeight()` and `MaxSatisfactionElems()`.

## What would fix it

Change the Miniscript guard in `InferScript` (`src/script/descriptor.cpp`, line 2933) from `if (node && node->IsSane())` to `if (node && node->IsSane() && !node->IsNotSatisfiable())`, matching `ParseScript` at line 2728 so unsatisfiable scripts fall back to `addr(...)`, `rawtr(...)`, or `raw(...)`.

## Words I introduce

None.

---

## Detailed technical analysis

### Attribution

> `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023): excerpts copied with this attribution; files it copied from SHRINCS upstream keep their own notice.

### Context on TASK-121068

While checking `decodescript` (`src/rpc/rawtransaction.cpp` L524–606), `Solver` / `GetTxnOutputType` (`src/script/solver.cpp` L31, L170–173), and `ScriptToUniv` (`src/core_io.cpp` L411–440) for P2MR decoding behavior (`witness_v2_p2mr` is reported consistently and P2MR outputs are excluded from `can_wrap`), auditing `decodescript`'s P2WSH wrapping branch (`L595–604`) and its `ScriptToUniv` -> `InferDescriptor` callee (`src/script/descriptor.cpp` L2925–2937) uncovered a concrete descriptor-inference vs. parser round-trip bug.

### Root cause in `src/script/descriptor.cpp` and `src/script/miniscript.{h,cpp}`

1. **`ParseScript` (`src/script/descriptor.cpp` L2728–2755) rejects unsatisfiable Miniscripts:**
   ```cpp
   if (!node->IsSane() || node->IsNotSatisfiable()) {
       ...
       error += " is not satisfiable";
       return {};
   }
   // A signature check is required for a miniscript to be sane. Therefore no sane miniscript
   // may have an empty list of public keys.
   CHECK_NONFATAL(!parser.m_keys.empty());
   ```
2. **Why `IsSane()` alone does NOT imply satisfiability:**
   - In `src/script/miniscript.cpp` (blob `81160883db279f23a4e1922bf318117c3d569f85`, L104), `Fragment::JUST_0` (`OP_0`) has type `"Bzudemsxk"_mst` — it carries `B` (top-level), `m` (non-malleable), `s` (`NeedsSignature()` vacuously true because zero satisfactions exist), and `k` (no timelock mix).
   - In `src/script/miniscript.h` (blob `ddd56e9465142865ba1cf7811f624962ff5d2071`, L1595–1607, L1699–1702):
     - `CheckStackSize()` returns `true` when `GetStackSize()` is `std::nullopt`.
     - `IsSane()` returns `IsValidTopLevel() && IsSaneSubexpression() && NeedsSignature()`, which evaluates to `true` for `0` and `and_v(v:pk(K),0)`.
     - `IsNotSatisfiable()` returns `!GetStackSize()`, which evaluates to `true`.
   - Note that `0` also has `parser.m_keys.empty() == true`, directly contradicting the comment above `CHECK_NONFATAL(!parser.m_keys.empty())` at `L2753–2755` (which is only protected in `ParseScript` by the `|| node->IsNotSatisfiable()` guard at `L2728`).
3. **`InferScript` (`src/script/descriptor.cpp` L2925–2937) omits `!node->IsNotSatisfiable()`:**
   ```cpp
   if (ctx == ParseScriptContext::P2WSH || ctx == ParseScriptContext::P2TR) {
       const auto script_ctx{ctx == ParseScriptContext::P2WSH ? miniscript::MiniscriptContext::P2WSH : miniscript::MiniscriptContext::TAPSCRIPT};
       uint32_t key_exp_index = 0;
       KeyParser parser(/* out = */nullptr, /* in = */&provider, /* ctx = */script_ctx, key_exp_index);
       auto node = miniscript::FromScript(script, parser);
       if (node && node->IsSane()) {
           std::vector<std::unique_ptr<PubkeyProvider>> keys;
           keys.reserve(parser.m_keys.size());
           for (auto& key : parser.m_keys) {
               keys.emplace_back(std::move(key.at(0)));
           }
           return std::make_unique<MiniscriptDescriptor>(std::move(keys), std::move(*node));
       }
   }
   ```
4. **Solvable-vs-weight inconsistency (`src/script/descriptor.cpp` L1763–1777):**
   `MiniscriptDescriptor::IsSolvable()` unconditionally returns `true` (`L1763`), while `MaxSatSize()` returns `m_node.GetWitnessSize()` (`std::nullopt`) and `MaxSatisfactionElems()` returns `m_node.GetStackSize()` (`std::nullopt`). Thus `WSHDescriptor` and `SHDescriptor` wrapping an inferred unsatisfiable Miniscript report `IsSolvable() == true` with `std::nullopt` weight and element counts.
5. **Direct RPC trigger via `decodescript` (`src/rpc/rawtransaction.cpp` L595–604):**
   For `decodescript "00"` (`OP_0`, `TxoutType::NONSTANDARD`, `HasValidOps() == true`, `IsUnspendable() == false`) or `decodescript "21<pubkey>ad00"` (`<K> OP_CHECKSIGVERIFY OP_0`), `can_wrap` and `can_wrap_P2WSH` are both `true`; `decodescript` inserts the script into `provider.scripts`, computes `segwitScr = GetScriptForDestination(WitnessV0ScriptHash(script))`, and calls `ScriptToUniv(segwitScr, sr, true, true, &provider)`, which calls `InferDescriptor(segwitScr, provider)->ToString()` and emits `"segwit": { "desc": "wsh(0)#a0qjqdfq", ... }`.

### Executed C++ reproduction (unmodified `shrincsnet/bitcoin-dev` `d8b78453`)

Compiled and linked `evidence/repro_infer_unsat.cpp` directly against unmodified `src/script/descriptor.cpp`, `src/script/miniscript.cpp`, and `src/core_io.cpp` from `d8b78453361927175ce9c3c4465bd9294659f26a` (`evidence/repro_infer_unsat_output.txt`):

| Case (Pinned Input) | Expected | Observed (`ScriptToUniv["desc"]` & `InferDescriptor`) | `IsSolvable` / `MaxSatWeight` / `MaxSatElems` | `Parse()` Result |
|---|---|---|---|---|
| `P2WSH(0)` (`decodescript "00"`) | Fallback `addr(...)` that round-trips | `wsh(0)#a0qjqdfq` | `true` / `nullopt` / `nullopt` | **Rejected:** `0 is not satisfiable` |
| `P2SH-P2WSH(0)` | Fallback `addr(...)` that round-trips | `sh(wsh(0))#f45zwpau` | `true` / `nullopt` / `nullopt` | **Rejected:** `0 is not satisfiable` |
| `P2TR(G, 0)` | Fallback `rawtr(...)` that round-trips | `tr(79be...1798,0)#0q5q6q6f` | `true` / `66` / `1` | **Rejected:** `0 is not satisfiable` |
| `P2WSH(and_v(v:pk(G),0))` | Fallback `addr(...)` that round-trips | `wsh(and_v(v:pk(0279be...1798),0))#mt9lg2nv` | `true` / `nullopt` / `nullopt` | **Rejected:** `and_v(v:pk(...),0) is not satisfiable` |
| `P2TR(G, and_v(v:pk(G),0))` | Fallback `rawtr(...)` that round-trips | `tr(79be...1798,and_v(v:pk(79be...1798),0))#xf2uecdq` | `true` / `66` / `1` | **Rejected:** `and_v(v:pk(...),0) is not satisfiable` |
| **Control:** `P2WSH(pk(G))` | `wsh(pk(G))#...` round-trips | `wsh(pk(0279be...1798))#fdpqq2al` | `true` / `109` / `2` | **Accepted** (count = 1, no error) |

All assertions passed (`ALL_ASSERTIONS_PASSED`). Omitted check: no live `bitcoind` RPC daemon was started; the test invokes `ScriptToUniv`, `InferDescriptor`, and `Parse` directly in-process against the exact pinned sources.
