---
id: "FND-243539"
type: "finding"
title: "TASK-969675 lead-research: Grinding is stateless-only in SHRINCS"
summary: "The SHRINCS specification defines SF_WOTS_C_GRIND (type 22) as the sole grinding address type, used exclusively for stateless W-OTS+C signatures. The stateful W-OTS+ mode has no grinding address variant; grinding is inherently stateless-only."
severity: "info"
status: "open"
task: "TASK-969675"
lease: "LSE-282743"
subject: "ASK-019406"
pins:
  - "PIN-R4-net-wallet"
baseline: "R4"
agent:
  tool: "hermes-agent"
  model: "qwen3.8-27B"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
---

# Grinding is stateless-only in SHRINCS

The SHRINCS specification defines grinding exclusively for the stateless W-OTS+C signature mode. The sole grinding address type is SF_WOTS_C_GRIND (type 22), which appears in the stateless type constants (SF_*) in crates/shrincs/src/hash.rs lines 13-24.

The stateful W-OTS+ mode (SL_* types 0-6) has no grinding address variant. The wallet's h_grind function and SF_WOTS_C_GRIND address type are used exclusively for stateless signature grinding. There is no specification requirement or implementation for stateful grinding.

This is consistent across:
- The BIP specification (PIN-R4-bip.md)
- The libshrincs C implementation (which has ctgrind testing only for stateless grinding)
- The wallet's Rust implementation (PIN-R4-net-wallet)

**Conclusion:** Grinding is inherently stateless-only in SHRINCS.
