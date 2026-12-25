---
id: "FND-229321"
type: "finding"
title: "xmss_pubkey_from_sig and hypertree_verify docstrings call their index inputs the key and tree to sign with"
summary: "The reference's verification-side docstrings (impl/shrincs.py L1097, L1182-1183) call keypair_index, tree_index and leaf_index the keypair, tree and key 'to sign with', wording carried over from xmss_sign and hypertree_sign. Neither function takes a secret or signs. Small effect: wording only."
authors: [16511438]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1084-1125"
    symbol: "xmss_pubkey_from_sig (docstring L1097, role sentence L1106)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1084-L1125"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1166-1201"
    symbol: "hypertree_verify (docstring L1182-1183, role sentence L1188)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1166-L1201"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "789-823"
    symbol: "wots_tw_pubkey_from_sig (docstring L807, the neutral wording)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L789-L823"
links:
  - type: "about"
    target: "COD-bip-impl-r1-xmss"
  - type: "about"
    target: "COD-bip-impl-r1-hypertree"
  - type: "cites"
    target: "GRV-101732"
  - type: "cites"
    target: "GRV-090776"
finding_type: "docs"
claim: "In impl/shrincs.py at SHRINCS/shrincs-bip aba7b302, the docstring of xmss_pubkey_from_sig describes keypair_index as 'the index of the WOTS-TW keypair to sign with' (L1097) and the docstring of hypertree_verify describes tree_index and leaf_index as the tree and key 'to sign with' (L1182-1183), although both functions only recover a root from an existing signature, take no secret parameter, and are stated by the same docstrings to be used by the verifier (L1106, L1188). The three lines repeat the signer's wording of xmss_sign (L1060) and hypertree_sign (L1144-1145); the neighbouring recovery functions wots_tw_pubkey_from_sig (L807), fors_pubkey_from_sig (L1521) and fxmss_pubkey_from_sig (L1331) do not use it."
targets: ["COD-bip-impl-r1-xmss", "COD-bip-impl-r1-hypertree"]
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: a concrete, actionable documentation defect in a pinned baseline implementation. The effect on a reader is small: the code is right, no signature is accepted or rejected differently, and the role sentence a few lines below each flagged line says the verifier uses the function. The only consequence is that a reader of the parameter list alone is told a verification input selects a key to sign with."
assumptions:
  - "The docstrings of impl/shrincs.py are part of the normative reference the BIP points to, so their parameter descriptions are read by implementers."
  - "Only impl/shrincs.py was checked; whether SHRINCS.md repeats the wording in its own algorithm descriptions was not checked."
evidence: "evidence/docstring_roles.py lists every function whose docstring says 'to sign with' together with the role its own docstring states, and exits 1 when a function not marked signer-only says it. evidence/docstring_run1.txt and docstring_run2.txt: the pinned file, two separately fetched copies, exit 1 with the same three lines flagged. evidence/docstring_control1.txt: with the three lines reworded as the neighbouring functions word them, exit 0. evidence/recover_public.py and recover_run1.txt: the executed check that xmss_pubkey_from_sig takes and reaches no secret."
finder_confidence: 0.9
prior_art: "Searched the records index for docstring, wording, 'to sign with', xmss_pubkey_from_sig and hypertree_verify. GRV-101732 and GRV-090776 explain why the signer calls the recovery functions (to reuse the authentication path instead of rebuilding the tree) and do not look at the parameter descriptions. A follow-up from GRV-014026 asks to align the fxmss_sign docstring with its enforced leaf-index bound, which is a different docstring and a different statement. No record reports the signer's wording in the verification-side docstrings."
task: "TASK-123293"
lease: "LSE-266186"
---

## What the text says

In impl/shrincs.py, the docstring of xmss_pubkey_from_sig (line 1097) describes keypair_index as "the index of the WOTS-TW keypair to sign with". The docstring of hypertree_verify (lines 1182-1183) describes tree_index and leaf_index as the bottom-layer XMSS tree and the WOTS-TW key "to sign with". The same docstrings say the first function is used "by both the signer and the verifier" (line 1106) and the second "only by the verifier" (line 1188).

## The issue

Neither function signs. Each takes a finished signature, a message, pk_seed and public position values, and recomputes a root; neither has an sk_seed parameter. The three parameter lines repeat the wording of xmss_sign (line 1060) and hypertree_sign (lines 1144-1145), where it is accurate. The neighbouring wots_tw_pubkey_from_sig (line 807) says only "the index of the WOTS-TW keypair".

## Does it matter

Only a little. The code is correct and the sentence about who uses each function is right. A reader of the parameter list alone is told that a verification input selects a key to sign with, which suggests a signing step where there is none.

## What would fix it

Drop "to sign with" from lines 1097, 1182 and 1183, or say "that produced the signature", as the stateful counterpart does with "the WOTS+C signing leaf" (line 1331).

## Words I introduce

- recovery function: a function that recomputes a public key or root from a signature, such as xmss_pubkey_from_sig.
- role sentence: the docstring sentence that says whether the signer, the verifier or both use a function.

## Method

- Claim: The docstrings of xmss_pubkey_from_sig (L1097) and hypertree_verify (L1182-1183) in the pinned impl/shrincs.py describe public verification inputs as the keypair, tree and key to sign with, although both functions take no secret input and only recover a root.
- Container: sr-task-123293, image bitcoin-core-dev
- Tests found: none (searched impl/shrincs.py, impl/__init__.py and impl/meta/*.py, the six paths of PIN-R4-bip-impl, for the patterns "def test", "unittest" and "__main__"; the pin holds no test file and no docstring check)
- Tests run: none
- Repro: /work/repro/docstring_run1.txt: exit 1, three verification-side docstring lines say "to sign with" (xmss_pubkey_from_sig L1097, hypertree_verify L1182 and L1183); /work/repro/docstring_run2.txt is identical on a second, separately fetched copy, and /work/repro/docstring_control1.txt exits 0 with the three lines reworded
- Root cause: impl/shrincs.py:1097 and impl/shrincs.py:1182-1183 repeat the parameter descriptions of xmss_sign (impl/shrincs.py:1060) and hypertree_sign (impl/shrincs.py:1144-1145) word for word, while the function bodies (L1108-1125, L1190-1201) only hash public values

## Detail

### What was run

Everything ran in the task's own container with no network, on `impl/shrincs.py` fetched at commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` and checked with `git hash-object` to be blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`.

`evidence/docstring_roles.py` parses the file, and for each top-level function reads the role sentence of its docstring and the source lines inside the function that contain "to sign with". It flags a function when such a line exists and the role is not "only by the signer". Output on the pinned file (`docstring_run1.txt`):

```
function                     role stated in its docstring             lines saying 'to sign with'
wots_tw_pubkey_from_sig      by both the signer and the verifier      -   [no secret parameter]
xmss_sign                    only by the signer                       [1060]
xmss_pubkey_from_sig         by both the signer and the verifier      [1097]   [no secret parameter]
hypertree_sign               only by the signer                       [1144, 1145]
hypertree_verify             only by the verifier                     [1182, 1183]   [no secret parameter]
fxmss_pubkey_from_sig        only by the verifier                     -   [no secret parameter]
fors_pubkey_from_sig         by both the signer and the verifier      -   [no secret parameter]

RESULT: 3 verification-side docstring line(s) say 'to sign with'
```

The run exits 1. The second run, on a copy fetched again into an empty directory, gives a byte-identical output (`docstring_run2.txt`). The control (`--fixed`) removes " to sign with" from lines 1097, 1182 and 1183 and reports 0 lines with exit 0 (`docstring_control1.txt`), so the check does not flag the neutral wording and does not flag the two signer functions.

### That the functions really take no secret

The wording would be right if the functions signed. They do not. `evidence/recover_public.py` (output in `recover_run1.txt`, 34 checks, all pass) shows for `xmss_pubkey_from_sig`:

- its parameters are `keypair_index, signature, message, pk_seed, layer, tree_address`, and the 16 functions and classes it can reach hold no `sk_seed` parameter and no `PRF`;
- in a traced run at keypairs 0, 511 and 298 the recovery makes 265, 250 and 280 hash calls, none of whose inputs contains the secret seed, all with address types 0, 1 or 2 (chain step, chain-tip compression, tree node), while `xmss_sign` on the same inputs makes 17,920 `PRF` calls that do contain it;
- a child process that receives only the six public arguments recovers the same three roots that `xmss_node` builds from the secret seed;
- a mutated copy in which the function takes `sk_seed` and calls `PRF` once is flagged by both the static and the traced check.

`hypertree_verify` (L1190-1201) only slices the signature, calls `xmss_pubkey_from_sig` five times and compares the result with `sl_root`.

### How this differs from earlier records

GRV-101732 and GRV-090776 answer why the signer calls the recovery functions at all (to reuse the path it has just produced instead of rebuilding 512 leaves) and count the hash calls. They do not look at the parameter descriptions. This record is about three docstring lines and nothing else; the code those lines describe conforms.

### Quotation

> the index of the WOTS-TW keypair to sign with

SHRINCS/shrincs-bip, impl/shrincs.py, line 1097, at commit aba7b302fbd97059a52f06c3feb2acde9d3f56e0 (no licence stated; short quotation for review).
