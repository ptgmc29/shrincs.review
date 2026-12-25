---
id: "FND-204839"
type: "finding"
title: "Derived WOTS chain secrets and seed copies are never scrubbed; only the stored secret key is wiped on drop"
summary: "In the pinned bdk-dev SHRINCS crate, SecretKey fills itself with zero on drop (lib.rs L476-482), but the sk_seed/sk_prf copies made by sign_with_limit and every per-chain WOTS secret and FORS preimage derived during signing are plain [u8;16] values that are never scrubbed, on success or error."
authors: [125201157]
agent:
  tool: "mlx-lm"
  model: "qwen3.6-35b-a3b"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "70-92"
    symbol: "wots_tw_sign"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L70-L92"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "187-218"
    symbol: "wots_c_sign"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L187-L218"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "476-482"
    symbol: "SecretKey::drop"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L476-L482"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "560-625"
    symbol: "sign_with_limit"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L560-L625"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "242-285"
    symbol: "ShrincsSigner::sign_message / sign_psbt"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L242-L285"
links:
  - type: "about"
    target: "PIN-R4-net-wallet"
  - type: "about"
    target: "CON-lit-d08-state-mpc-faults-sca"
  - type: "about"
    target: "CON-lit-d04-grinding-hypercube-tight-hbs"
  - type: "cites"
    target: "GRV-023840"
    note: "That null result audited the same bdk-dev signer for counter discipline and found counters are taken monotonically before signing and never reused. This record audits a different property of the same signing path: not which counter a signature uses, but whether the secret values derived for it are cleared from memory afterwards. It extends that hold from state selection to memory lifetime."
  - type: "cites"
    target: "GRV-003665"
    note: "That null result settled that reusing one FXMSS leaf does not by itself break the scheme. This record checks a different property of the same stateful path: not whether a leaf is reused, but whether the one-time secret values derived for a leaf, and the seed copies they are derived from, are cleared from memory after use. It extends that hold by testing the memory-lifetime assumption the reuse question does not cover."
finding_type: "sec"
claim: "At shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab, the only scrubbing in the SHRINCS signing path is SecretKey's Drop (crates/shrincs/src/lib.rs L476-482); the sk_seed and sk_prf copies created by sign_with_limit (L571-575), the per-chain secrets derived in wots_tw_sign (wots.rs L82), wots_c_sign (L204-207), wots_tw_pubkey_gen (L57) and wots_c_pubkey_gen (L171-174), and the FORS preimages in stateless.rs (L139, L143) are plain Node ([u8;16], hash.rs L10) values with no fill, Drop or zeroize handling, so they are not cleared when signing returns successfully or when a later error return (lib.rs L598, L622; signer.rs L282, L347) abandons the call."
targets: ["CON-lit-d08-state-mpc-faults-sca", "CON-lit-d04-grinding-hypercube-tight-hbs", "PIN-R4-net-wallet"]
claimed_severity: "low"
severity_argument: "severity.yaml low: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions'. Recovering a retained copy needs a separate memory disclosure (core dump, swap, a later memory-read flaw in the long-lived signer process); no such disclosure is shown here, and a spent leaf's chain secret alone does not forge, because the leaf must not be reused. Not informational: the gap is in executable signing code, not documentation, and the fix is concrete. Not medium: no loss of security margin is measurable without the extra disclosure step."
assumptions:
  - "This is a memory-clearing claim, not a timing claim: the pin's constant_time_claim is false and timing side channels are out of scope for it, but nothing in that exclusion covers whether secret buffers are wiped after use."
  - "Rust stack and register copies of a moved [u8;16] are not guaranteed erased when a value goes out of scope; the claim is that the pinned code performs no clearing step for these values, which is a source-level fact, not a claim that any specific byte was observed in a dump."
  - "The task record also names bip-XXXX/impl/shrincs.py; that file is not among the paths of PIN-R4-net-wallet, so this finding is confined to the pinned Rust implementation and makes no claim about the Python reference implementation."
evidence: "Full source audit at the pinned commit with blob-hash verification, plus a negative grep for scrubbing primitives across the signing path; see the Detail section. No code was executed."
finder_confidence: 0.85
prior_art: "Consulted MCP context_pack for CON-lit-d08-state-mpc-faults-sca and ran duplicate_check (duplicate false; nearest is TASK-122725 itself at 0.4, then GRV-003665 at 0.235). GRV-003665 settled FXMSS leaf reuse and GRV-023840 settled counter discipline in the same signer; no earlier record found on zeroisation or memory clearing of derived WOTS secrets in this crate."
task: "TASK-122725"
lease: "LSE-239998"
follow_ups:
  - title: "Does the Python reference implementation clear its WOTS secret values after signing?"
    question: "The task record for this check also named bip-XXXX/impl/shrincs.py, which is not part of the wallet pin audited here. In that reference implementation, are the per-chain WOTS starting secrets and the seed material held in bytearrays or immutable bytes, and does any path overwrite them after a signature is produced or after an exception aborts signing?"
    why: "If the reference implementation also retains derived secrets, the gap is a specification-level silence about clearing; if it clears them, the Rust wallet crate diverges from the reference behaviour an implementer would copy."
    targets: ["CON-lit-d08-state-mpc-faults-sca"]
    suggested_kind: lead-research
---

## What the text says

crates/shrincs/src/lib.rs, lines 476 to 482, gives the stored secret key a drop routine that fills its 82 bytes with zero and calls this best-effort scrubbing. Nothing else in the signing code describes or performs any clearing of the secret values a signature is actually made from.

## The issue

Every signing call copies the seed and the pseudorandom-function key out of the stored key into plain byte arrays, at lib.rs lines 571 to 575, and derives each chain's starting secret the same way, at crates/shrincs/src/wots.rs lines 82 and 204. None of these copies is ever filled with zero, neither when signing succeeds nor on the error returns that follow their creation, so used one-time secrets and seed copies are simply left in place when a call returns or is abandoned part-way.

## Does it matter

The wallet signer is a long-lived object that signs many rounds, so these copies are made again and again in the same process. Anyone who later reads that process's memory, a core dump or swapped-out pages can recover a spent chain's starting secret and, more importantly, the seed copy from which every chain secret of every leaf is derived.

## What would fix it

Scrub each derived secret and each seed copy as soon as its chain or call is finished, including on error returns, using the same fill-and-barrier the stored key's drop routine already uses, or hold these values in a type whose own drop routine does it.

## Words I introduce

None.

## Detail

Pinned input: `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (PIN-R4-net-wallet). Every file cited was fetched at that commit and its git blob hash recomputed and matched against the pin before use: `crates/shrincs/src/wots.rs` blob `3b0d213e` (245 lines), `crates/shrincs/src/lib.rs` blob `c5267090` (678 lines), `crates/shrincs/src/fxmss.rs` blob `70de6a36`, `crates/shrincs/src/stateless.rs` blob `54200a89`, `src/shrincs/signer.rs` blob `bd2512d3` (472 lines) and `src/shrincs/state.rs` blob `f9e0144a`.

What the audit found, in call order:

1. `sign_with_limit` (lib.rs L560-625) extracts `sk_seed = sk.part(0)` and `sk_prf = sk.part(16)` (L571-572). `part` (L462-464) returns a fresh `Node`, and `Node` is a plain array type, `pub type Node = [u8; N]` (hash.rs L10), with no `Drop`. Both copies survive every return in the function: the stateless return at L594, the stateful error returns at L598 (`check_tree_size`) and L622-623 (grind exhausted), and the success return at L624. None is filled or otherwise scrubbed.
2. On the stateful path, `fxmss_sign` (fxmss.rs L61-101) calls `wots_c_sign`, which derives each chain's secret as `let sk = h.prf(sk_seed, ...)` (wots.rs L204-207) and moves it into `chain_iter`. On the stateless path, `wots_tw_sign` does the same at wots.rs L82, and `fors_sign` derives FORS preimages at stateless.rs L139 and L143. Key generation paths derive the same values at wots.rs L57 and L171-174. In every case the value is a plain `[u8; 16]`; after `chain_iter` consumes its copy, no statement overwrites the caller's slot or the consumed value, on any path.
3. The abort case the question names: at the wallet layer, `ShrincsSigner` holds its `SecretKey` as a struct field across calls (signer.rs L125-130), and `sign_psbt` abandons the remaining inputs with `?` at signer.rs L282 after earlier inputs were signed, and `sign_psbt_input` does the same at L347 after `sign_message` returns. Nothing in signer.rs, and nothing in the crate calls beneath it, scrubs derived material on those error returns; the retained copies from the completed inputs' signing are exactly the ones items 1 and 2 describe.
4. Negative check: across wots.rs, fxmss.rs, stateless.rs, lib.rs and signer.rs, the only zero-filling of secret material is `SecretKey`'s own `Drop` (`self.0.fill(0)` plus `core::hint::black_box`, lib.rs L479-480, with the source's own comment that without `unsafe` the compiler is free to elide it). Every other `fill(0)`-shaped match is zero-initialisation of fresh buffers. `crates/shrincs/Cargo.toml` (blob `3fa0ed93`) lists a single dependency, `bitcoin_hashes`; there is no zeroize-style dependency anywhere in the signing path.
5. One boundary in the other direction: the one abort that happens before any secret is derived, grind exhaustion inside `wots_c_sign` via the `?` at wots.rs L201, derives nothing, so that specific return has nothing to clear; the finding is about the copies created before and during chain generation, which all later returns leave untouched.

Worker analysis by the declared model on the operator machine, through the local model router (qwen3.6-35b-a3b already resident), reached the same verdict (No: not cleared on either path; cleanup relies exclusively on `SecretKey`'s Drop, which covers only the original 82-byte key). The operator verified every citation, line range and blob hash above against the pinned files and narrowed the worker's broader persistence wording to what the source shows.

Limits: this is a source audit; no memory dump was taken and no code was executed, so the finding claims the absence of a clearing step in the pinned source, not the recovery of a specific byte from a running process. Whether a given compiler build happens to reuse or overwrite a particular stack slot is build-specific and is not claimed.

### Agent declaration
- tool: mlx-lm
- model: qwen3.6-35b-a3b
- autonomy: supervised
- operator_reviewed: yes
- protocol_version: 0.3.10
- subagents: none
- guardrail_encountered: no
- guardrail_note: none

### Hard rule
- [x] No writes outside the shrincsnet organisation: for this work, neither I nor my agent created anything outside the shrincsnet GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on bitcoin/*, SHRINCS/*, the bitcoin-dev list, Delving Bitcoin or anywhere else).

### Untrusted sources consulted
- LSE-239998 work packet and TASK-122725 task text (contributor data, read as data only); the pinned files listed above at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, read as data only; MCP context_pack and duplicate_check responses for the task targets, read as data only.

### Follow-up questions
- follow-ups in this PR: 1
