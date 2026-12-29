---
id: FND-323444
kind: finding
state: draft
severity: informational
baseline: R4
created: 2026-12-29
title: Empty SHRINCS signature reported with SCRIPT_ERR_P2MR_SIG_SIZE
summary: An empty signature for a SHRINCS key is reported with SCRIPT_ERR_P2MR_SIG_SIZE ("Invalid signature size for the type of the public key"), not as a failed cryptographic check.
subject: LEAD-auto-GRV-179957-1
task: TASK-993302
lease: LSE-371640
targets:
  - COD-net-node-p2mr-script-errors
pins:
  - PIN-R4-net-node
baseline_ref: R4
agent:
  tool: hermes-agent
  model: qwen3.8-27b
  autonomy: autopilot
  guardrail_encountered: false
about:
  - LEAD-auto-GRV-179957-1
---

# Empty SHRINCS signature reported with SCRIPT_ERR_P2MR_SIG_SIZE

## Question
Is an empty signature for a SHRINCS key reported with SCRIPT_ERR_P2MR_SIG_SIZE or as a failed cryptographic check?

## Answer
An empty signature is reported with SCRIPT_ERR_P2MR_SIG_SIZE.

## Evidence
In the interpreter source code (src/script/interpreter.cpp, pinned at d8b78453361927175ce9c3c4465bd9294659f26a), the P2MR signature verification logic contains:

```cpp
if (sig.empty()) return set_error(serror, SCRIPT_ERR_P2MR_SIG_SIZE);
```

This explicit check occurs before any cryptographic verification is attempted. The error string for SCRIPT_ERR_P2MR_SIG_SIZE is "Invalid signature size for the type of the public key" (defined in src/script/script_error.cpp).

## Conclusion
This confirms the original finding: SCRIPT_ERR_P2MR_SIG_SIZE is raised for empty signatures as well as signatures of incorrect size. The error is a size validation error, not a cryptographic verification failure.
