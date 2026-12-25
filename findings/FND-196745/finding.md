---
id: "FND-196745"
type: "finding"
title: "No bip-tapscript-c2 vector has a leaf script over 10,000 bytes"
summary: "bip-tapscript-c2/test-vectors.json has no valid leaf script above 10,000 bytes (max 6,010, row 68). One valid row (39, c2/mix_stateless) runs 237 non-push opcodes, so that limit is exercised; an implementation copying only MAX_SCRIPT_SIZE still passes all 200 while rejecting BIP-allowed spends."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
finding_type: "vector-gap"
claimed_severity: "informational"
claim: "At bitcoin-hashstone/bips 621d3bb8e3ccf8643a1313177a997361cb538d52, bip-tapscript-c2/test-vectors.json (blob 0a57e3e2c891f327d31691cf13b0a9de43875a3f) has 200 entries, 118 success and 82 failure. Parsing the revealed leaf script of every success row finds maximum script length 6,010 bytes (row 68, c2/push_max) and zero rows above 10,000. Row 39 (c2/mix_stateless) is a valid spend whose 286-byte script contains 237 non-push opcodes (118 OP_CHECKSIGVERIFY, 117 OP_2DUP, one OP_2DROP, one OP_CHECKSIG, one 48-byte push), so the non-push opcode exemption is exercised; no success row has a leaf script above 10,000 bytes. An implementation that reapplies only the legacy MAX_SCRIPT_SIZE check to 0xc2 passes all 200 vectors while rejecting a BIP-allowed spend."
targets:
  - "SPC-hashstone-tapscript-c2"
  - "CON-bitcoin-hashstone"
severity_argument: "Informational under policy/severity.yaml: a concrete test-vector coverage gap; the pinned interpreter has no script-size limit for 0xc2 and the BIP says script size is not limited, so no current consensus or security defect exists."
assumptions:
  - "Static reading and own Python census of the pinned 200-row JSON and pinned interpreter source; no contributor code compiled or executed."
  - "A proposed long-script valid vector can avoid signatures and large stack items, e.g. repeated OP_1 OP_DROP followed by OP_1, staying within standard block weight and the 6,000-byte element limit."
evidence: "At b469e9c9, src/script/interpreter.cpp L555 checks script.size() > MAX_SCRIPT_SIZE only when sigversion is BASE or WITNESS_V0; L577-582 increments nOpCount and checks >MAX_OPS_PER_SCRIPT only for BASE/WITNESS_V0; tapscript and TAPSCRIPT_C2 skip both. bip-tapscript-c2.md L247-253 table says Script size, non-push opcode count is not limited for leaf 0xc2. My own Python parse of bip-tapscript-c2/test-vectors.json blob 0a57e3e2: 200 entries, 118 success; each success witness leaf script is witness[-2] after optional annex strip. Maximum script length 6,010 B at row 68 c2/push_max; max non-push opcode count 237 at row39 c2/mix_stateless (286 B, all executed; expected success, budget6650). Row39 would fail a verifier enforcing MAX_OPS_PER_SCRIPT=201, so opcode count is tested; no success script exceeds10,000, so a verifier with only the legacy MAX_SCRIPT_SIZE check passes all 200 while rejecting valid >10,000-byte 0xc2 scripts. FND-054469 records the analogous no >10,000/no >201 gap in p2mr_script_vectors.json (a different file/pin); GRV-120283 established the interpreter exemption but not this vector census."
evidence_receipts:
  - claim: "The pinned interpreter applies MAX_SCRIPT_SIZE and MAX_OPS_PER_SCRIPT only to BASE/WITNESS_V0, not TAPSCRIPT_C2."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static source reading."
  - claim: "Of 118 success rows in bip-tapscript-c2/test-vectors.json, max leaf script is 6,010 bytes and none exceeds 10,000; exactly one valid row (39) has >201 non-push opcodes (237)."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Own Python census of pinned JSON; no execution."
finder_confidence: 0.93
prior_art: "Parent GRV-120283 establishes that EvalScriptImpl L555 and L577-582 exempt tapscript/c2 from script-size and opcode-count limits; it does not audit the BIP vector file. FND-054469 finds the analogous gap in p2mr_script_vectors.json (R4 net-node): no script >10,000 or >201 non-push, but not this BIP file. Searching findings/graveyard for bip-tapscript-c2/test-vectors.json, 10,000/MAX_SCRIPT_SIZE and non-push counts found no prior record for this file; FND-188980 and FND-189972 analyze row39 budget/stateless cases, not the 10,000-byte script-size gap. I did not find an earlier finding covering it."
task: "TASK-949470"
lease: "LSE-230123"
links:
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "about"
    target: "CON-bitcoin-hashstone"
  - type: "cites"
    target: "GRV-120283"
  - type: "cites"
    target: "FND-054469"
  - type: "cites"
    target: "GRV-119811"
follow_ups: []
pins:
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "247-255"
    symbol: "Resource limits table: script size and non-push opcode count not limited for leaf 0xc2"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L247-L255"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2/test-vectors.json"
    blob: "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
    lines: "41-42"
    symbol: "row 39 c2/mix_stateless valid 237 non-push opcodes and row 40 failure budget pair"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L41-L42"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2/test-vectors.json"
    blob: "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
    lines: "70-70"
    symbol: "row 68 c2/push_max 6010-byte leaf script, largest in file"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L70-L70"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "551-557"
    symbol: "MAX_SCRIPT_SIZE check restricted to BASE and WITNESS_V0"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L551-L557"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "577-583"
    symbol: "MAX_OPS_PER_SCRIPT count restricted to BASE and WITNESS_V0"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L577-L583"
---
## What the text says

The BIP resource-limits table says leaf version 0xc2 has no limit on script size or non-push opcode count. The pinned interpreter applies MAX_SCRIPT_SIZE (10,000) and MAX_OPS_PER_SCRIPT (201) only to BASE and WITNESS_V0. The test-vectors file has 200 spends, 118 valid and 82 invalid.

## The issue

No valid spend has a leaf script over 10,000 bytes; the longest is 6,010 (row 68). Row 39 (c2/mix_stateless) is valid with a 286-byte script and 237 non-push opcodes, so the opcode exemption is exercised. No row exercises the script-size exemption: a verifier that keeps only MAX_SCRIPT_SIZE passes all 200 rows and rejects a valid c2 script over 10,000 bytes.

## Does it matter

A c2 leaf script is a witness item paid in block weight. A verifier copying the legacy 10,000-byte check would pass every published vector yet reject a valid spend the BIP allows, silently disagreeing with the reference.

## What would fix it

Add a valid c2 spend with a leaf script over 10,000 bytes, such as repeated OP_1 OP_DROP ending in OP_1, within standard weight and stack limits; keep a distinct >201-opcode row so both limits stay pinned.

## Words I introduce

None.

# Detailed write-up and counter-check

## Census of the 200 entries

I parsed `bip-tapscript-c2/test-vectors.json` (blob `0a57e3e2`, 200 objects, 118 with `success` and 82 with `failure`) with an independent Python script. For each success object I took the witness list, stripped the optional annex if the last element started with 0x50, and identified `witness[-2]` as the leaf script and `witness[-1]` as the control block (including the one-byte control in the depth-zero p2mr rows). Decoding every script with push opcodes handles the exact lengths:

- Maximum leaf-script length: **6,010 bytes**, row 68 (`c2/push_max: a 6000-byte push`), confirmed by the BIP comment and byte length `4d 70 17` (OP_PUSHDATA2 of 6,000 bytes) plus `OP_SIZE`, `6000`, `OP_EQUALVERIFY`, `OP_DROP`, `OP_1`.
- Second/third longest: 6,007 bytes, row 151 (`c2/unexec_max`) and row 70 (`c2/push4`).
- No success script exceeds 10,000 bytes (or even 6,010).
- Maximum non-push opcode count: **237**, row 39 (`c2/mix_stateless: checks of an unknown key then one of a SHRINCS key: budget of exactly 6650 suffices`), a 286-byte script with 117 OP_2DUP, 118 OP_CHECKSIGVERIFY, one OP_2DROP, one 48-byte push and one OP_CHECKSIG. All 237 non-push opcodes are in the straight-line executed path; the 48-byte push is the only push opcode. Row 39 is a `success` entry, so a verifier enforcing MAX_OPS_PER_SCRIPT=201 would fail the published vector set.

## Why the script-size gap matters

`bip-tapscript-c2.md` L247-253 lists script size and non-push opcode count as "not limited" for leaf 0xc2; L331-332 also explains that the 6,000-byte element cap leaves room for similarly sized parameter sets but does not limit script length. The pinned node matches: `src/script/interpreter.cpp` L555 has `if ((sigversion == SigVersion::BASE || sigversion == SigVersion::WITNESS_V0) && script.size() > MAX_SCRIPT_SIZE)`, and L577-582 increments/checks `nOpCount > MAX_OPS_PER_SCRIPT` only in the same `if (sigversion == SigVersion::BASE || SigVersion::WITNESS_V0)` block. For `TAPSCRIPT_C2`, `ExecuteWitnessScript` L2058-2060 checks only each remaining stack item against 6,000 and `ComputeTapleafHash` L2070-2073 hashes the full script with its CompactSize length. Therefore a >10,000-byte script is valid at consensus (and within the 40,000-byte/400,000-WU standard transaction range) as long as it ends with a clean true stack and fits weight/element rules, and it can also relay under standardness because `IsWitnessStandard` ignores the leaf script and control block (`policy.cpp` L341-354).

## Counter-check

The strongest objection is that row 68's 6,010-byte script push and row 39's 237 opcodes might already catch a 10,000-byte script cap or opcode cap through shared code. They do not catch a script-size cap: 6,010 < 10,000, and an implementation that applies `script.size() > 10_000` only to TAPSCRIPT_C2 would accept row 68 and every other entry while rejecting a valid 10,001-byte script. Row 39 does catch the opcode cap, which is why the finding is narrowed to the script-size boundary and does not claim a non-push-opcode gap. No prior finding covers this file: FND-054469 reports an analogous no->10,000/no->201 gap in `p2mr_script_vectors.json` at PIN-R4-net-node, a different file and pin; GRV-120283 states the interpreter exemption but does not count this vector file; FND-188980 and FND-189972 examine row 39's budget and signature variants, not script length. Static reading and own Python census only; no upstream code was built or run.
