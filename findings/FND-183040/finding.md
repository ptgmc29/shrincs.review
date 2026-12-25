---
id: "FND-183040"
type: "finding"
title: "mr() key parsing copies a rejected key string, such as a WIF or xprv, verbatim into the returned error"
summary: "No intermediate mr() descriptor holding a secret exists, but parse_descriptor's error for a WIF, tprv or raw secret hex in any mr() key slot carries that text verbatim in Display and Debug; non-mr descriptors move the same secrets into the KeyMap."
authors: [16511438]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22T20:38:00Z"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-947055"
lease: "LSE-212007"
finding_type: "impl-bug"
claimed_severity: "low"
claim: >-
  At PIN-R4-net-miniscript (shrincsnet/rust-miniscript-dev 5365f5e14b8cd98ed564e226441faf93ed03565c),
  Descriptor::parse_descriptor never formats an intermediate Descriptor::Mr<String> holding secret
  text: for mr(...) the key strings are parsed inside Descriptor::<String>::from_str (mod.rs L797,
  routed to Mr::from_str at L1008-1009), so a secret form fails there and no descriptor value exists;
  Mr<Pk> holds only an MrTree of hex keys and a PhantomData (mr.rs L909-912). But the three mr() key
  parsers put the whole rejected string into the error: parse_secp256k1 (mr.rs L486-490, message at
  L489), P521Pk::from_str (mr.rs L200-207, message at L206) and ShrincsPk::from_str (mux.rs L131-152,
  message at L135). When a WIF, an xprv/tprv or a raw 32-byte secret in hex is placed in any slot of
  shrincs(), hybrid(S,P), hybrid(S,P,X), p521(P) or p521(P,X), parse_descriptor returns
  Err(Error::Unexpected) whose Display and Debug both contain that secret text verbatim (executed, 11
  of 11 cases). The same secret forms in wsh(pk()), tr() and wpkh() parse successfully and go into the
  KeyMap, and neither the descriptor's Display nor its Debug contains them; a malformed WIF in wsh(pk())
  gets the fixed message "Key too short" without the input.
targets:
  - "COD-net-miniscript-descriptor-mr-variant"
  - "COD-net-miniscript-mr-text"
severity_argument: >-
  Low per policy/severity.yaml ("defence-in-depth suggestions"; a deviation with no plausible path to
  a broken property on its own). The crate itself never logs the error, and the secret reaches it only
  when a user puts a secret key where mr() expects a public key. Key secrecy then depends on what the
  calling wallet does with the error text (logs, crash reports, user-visible dialogs, RPC error
  replies). The rest of the crate's descriptor parsing treats the same inputs as secrets (moves them to
  the KeyMap, prints only public forms), so the mr() path is the one place where a parse of a
  descriptor string with secret material returns that material in an error. It is not medium: no
  property fails without a caller that records error text and a user who supplies a secret in a
  public-key slot.
assumptions:
  - "A wallet that accepts descriptors with secrets for other descriptor kinds (wsh, tr, wpkh, where parse_descriptor puts them into the KeyMap) may be handed an mr() descriptor written the same way, for example by a user or tool that writes the secp256k1 part of hybrid(S,P,X) as a WIF or xprv."
  - "Whether the error text reaches a log or a screen depends on the caller; I did not test any wallet."
  - "The mutant is a deliberate edit made only to show that the probe would catch an error text without the input; it is not claimed to exist upstream."
evidence: >-
  Fetched shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c and checked with
  git hash-object: src/descriptor/mod.rs 258589b54074038be4c67f9edf8e6d81bf2ef988, src/descriptor/mr.rs
  0c4f5d64599007ab1430218d594e7534c4b8be5a, src/descriptor/mux.rs
  30c328b506f74a5de3cf6f6a0468747a2bf729ad, src/descriptor/key.rs
  a343a82c57763069d32664134a1aad17271e18da (all equal to the pin), plus src/expression/mod.rs
  06c4fa6bb303d94aeaae8e9ed559ea224f61d0da (not a pinned path; same commit). Everything ran in a fresh
  --network none container (Rust 1.100.1, crates vendored offline; the crate ships no Cargo.lock, so
  rust-bitcoin was the 0.32.x that resolved offline). evidence/run.sh copies the pinned tree twice,
  applies a 3-line mutant to one copy (the three key-parser messages stop including the input), and runs
  the probe evidence/secret_echo_probe.rs against both. The probe builds test secrets from fixed seeds
  (a testnet WIF from the scalar 0x11 repeated, a tprv from seed 0x22 repeated) and never prints them;
  evidence/results.txt shows redacted output. Pinned: FAILS=0; all 5 secret-in-mr() cases fail in
  Descriptor::<String>::from_str and return an error containing the secret in Display and in Debug, and
  the raw-hex scalar case does the same (11 echo checks pass); controls: a valid mr() parses with an
  empty KeyMap and Debug equal to its text; wsh(pk(WIF)), tr(WIF) and wpkh(tprv/0/*) parse with one
  KeyMap entry and print no secret; a malformed WIF in wsh(pk()) gives "Key too short (<66 char),
  doesn't match any format" with no input text. Mutant: all 11 echo checks fail (FAILS=11), the
  controls are unchanged, so the probe fails if the error text did not carry the input.
finder_confidence: 0.93
prior_art: >-
  GRV-009355, GRV-093673 and GRV-115440 trace the same parse path and record that WIF, xprv and xpub in mr() keys
  fail in MrKey::from_tree before translate_pk, and that accepted mr() descriptors give an empty KeyMap;
  GRV-009355 quotes the start of the error message but neither record notes that the message carries the
  rejected input, nor what that means when the input is a secret; both were static readings. GRV-114901
  shows that Descriptor::Mr Debug equals Display without the checksum for valid descriptors, which this
  record re-confirms by execution and which answers the question's Debug premise. GRV-086845 shows
  to_string_with_secret prints mr() as its public string. Searched shrincs.review (search on "Debug
  secret key parse_descriptor Mr" and "parse_secp256k1 error message contains WIF secret key text";
  duplicate_check on the draft title: not a duplicate, nearest TASK-025018 at 0.313); found no record on
  the error text.
evidence_receipts:
  - claim: "parse_descriptor errors for a WIF, tprv or raw secret hex in any mr() key slot contain that text verbatim in Display and Debug."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Run against the pinned crate in a no-network container with offline-resolved dependencies; 6 inputs over 4 slot kinds; no wallet or logger tested."
    evidence_path: "findings/FND-183040/evidence/results.txt"
  - claim: "No intermediate Descriptor<String> with secret text exists for mr(): Descriptor::<String>::from_str fails first."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Checked for the 5 secret-in-mr() inputs of the probe."
    evidence_path: "findings/FND-183040/evidence/results.txt"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "732-803"
    symbol: "Descriptor::parse_descriptor: from_str at L797, translate_pk at L798-800"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L732-L803"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "486-490"
    symbol: "parse_secp256k1: error message includes the input"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L486-L490"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "200-207"
    symbol: "P521Pk::from_str: error message includes the input"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L200-L207"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "131-152"
    symbol: "ShrincsPk::from_str: error message includes the input (L135)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L131-L152"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "455-482"
    symbol: "MrKey::from_tree: key slots of shrincs, hybrid and p521"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L455-L482"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1104-1106"
    symbol: "Debug for Mr: prints the tree of hex keys"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1104-L1106"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/key.rs"
    blob: "a343a82c57763069d32664134a1aad17271e18da"
    lines: "415-422"
    symbol: "DescriptorPublicKey::from_str: fixed error text without the input"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs#L415-L422"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-variant"
  - type: "about"
    target: "COD-net-miniscript-mr-text"
  - type: "cites"
    target: "GRV-009355"
  - type: "cites"
    target: "GRV-093673"
  - type: "cites"
    target: "GRV-114901"
  - type: "cites"
    target: "GRV-086845"
  - type: "cites"
    target: "GRV-115440"
follow_ups: []
---

## What the text says

The rust-miniscript fork used by SHRINCSNET wallets parses mr() descriptors whose keys are hex public keys only (src/descriptor/mr.rs, lines 455-490). Descriptor::parse_descriptor, for other descriptors, accepts secret keys and moves them into a separate key map (src/descriptor/mod.rs, lines 732-803).

## The issue

This is about the wallet descriptor library, not SHRINCS itself. If a WIF, an xprv or a raw secret in hex is written in any mr() key slot, parsing fails, and the error message contains that secret text in full, in both its Display and Debug forms. The key parsers build the message with the rejected input (mr.rs lines 206 and 489, mux.rs line 135). No partly parsed descriptor is ever printed: the failure happens before one exists.

## Does it matter

A little. The library logs nothing itself, but wallets often log or show parse errors. The same secrets in wsh(), tr() or wpkh() are kept out of printed text, so a caller has no reason to expect secrets in an error.

## What would fix it

Leave the input out of these three messages, or print only its length, as the library's other key parser does.

## Words I introduce

- WIF and xprv: the usual text forms of a Bitcoin secret key and of an extended secret key (tprv is the test-network form of xprv).
- Probe: a small test program, run against the library, that checks each claim and prints pass or fail.
- Mutant: a deliberate small edit of the code, used to show the probe would notice a change.

## Detailed write-up

**Question.** ASK-015197 (TASK-947055) asks whether Debug on an intermediate Descriptor::Mr<String>, built during parse_descriptor before translate_pk, could print raw xprv or WIF secrets placed in hybrid leaves, for example when an error occurs.

**Answer to the premise: no.** For a string starting with mr(, Descriptor::<String>::from_str (mod.rs L1000-1018) calls Mr::from_str (mr.rs L1087-1102), which parses every key through MrKey::from_tree (L455-482). The key parsers accept only exact-length hex (parse_hex, L145-161). A WIF, an xprv/tprv or an xpub fails there, so from_str returns Err and parse_descriptor returns at L797 with no descriptor value. A successfully parsed Mr<Pk> holds no Pk at all: its fields are an MrTree of concrete MrKey values and a PhantomData (L909-912), and Mr::translate_pk never calls the translator. Its Debug (L1104-1106) prints the hex tree; the probe confirms Debug equals the input text for a valid mr() and that the KeyMap is empty. So Debug of an mr() descriptor can never print a secret, because no secret form is ever stored.

**Where secret text does appear: the error.** The three key parsers format the rejected string into Error::Unexpected: parse_secp256k1 (L489, the X slot of hybrid(S,P,X) and p521(P,X)), P521Pk::from_str (L206, every P-521 slot) and ShrincsPk::from_str (mux.rs L135, every SHRINCS slot). expression::terminal (src/expression/mod.rs L252-262, same commit) wraps that text again with e.to_string(), giving the nested message seen below. Executed against the pinned crate (results.txt, variant pinned, output redacted):

| Input in mr() | Error Display (secret replaced) | Secret in Display | Secret in Debug |
|---|---|---|---|
| WIF as X in hybrid(S,P,X) | unexpected «unexpected «invalid x-only secp256k1 public key `<WIF>`»» | yes | yes |
| tprv as X in hybrid(S,P,X) | same, `<TPRV>` | yes | yes |
| WIF as X in p521(P,X) | same, `<WIF>` | yes | yes |
| WIF as shrincs(...) | ... invalid SHRINCS public key `<WIF>` ... | yes | yes |
| tprv as p521(...) | ... invalid P-521 public key `<TPRV>` ... | yes | yes |
| raw 32-byte secret hex as X | ... invalid x-only secp256k1 public key `<SECRET_HEX>` ... | yes | n/a |

**Controls.** The same WIF in wsh(pk(...)) and tr(...), and the same tprv in wpkh(.../0/*), parse successfully with one KeyMap entry, and neither the descriptor's Display nor its Debug contains the secret: parse_key (mod.rs L736-759) moves it into the KeyMap. A WIF with its last character changed, in wsh(pk(...)), fails with the fixed text "Key too short (<66 char), doesn't match any format" (DescriptorPublicKey::from_str, key.rs L415-422) and does not contain the input.

**Mutant.** In a copy of the pinned tree, the three messages are changed to leave out the input (3 lines). Every one of the 11 echo checks then fails, while all controls still pass (results.txt, variant mutant). The probe therefore distinguishes an error that carries the input from one that does not.

**Note on the raw-hex case.** A raw 32-byte secret in hex that happens to be a valid x coordinate would not be rejected at all: it is taken as an x-only public key. That is outside this finding (it cannot be told apart from a public key by its text); the tested scalar is not a valid x coordinate and is rejected with its text in the error.

**Not claimed.** No SHRINCS defect and no wallet tested. Other uses of ShrincsPk::from_str, such as the pk_mux leaf in tr() (mux.rs), probably carry the same message, but I tested only mr() inputs. The crate ships no Cargo.lock, so dependencies are the versions that resolved offline.

**Prior art and how this differs.** GRV-009355, GRV-093673 and GRV-115440 trace the same rejection path; they note that secret forms are rejected but not that the rejection message carries the secret. GRV-114901 covers Debug of valid mr() descriptors, GRV-086845 to_string_with_secret. This finding executes the parse path with secret inputs, with controls and a mutant, and records the error-text behaviour.
