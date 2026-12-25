---
id: "PIN-EXT-ext-hashstone-interop"
type: "baseline-pin"
title: "External campaign (bitcoin-hashstone): bitcoin-hashstone/bitcoin (hashstone/script-interop)"
summary: "External target bitcoin-hashstone/bitcoin branch hashstone/script-interop at commit 229c3c2b3ffd for campaign bitcoin-hashstone."
key: "ext-hashstone-interop"
baseline: "EXT"
role: "External campaign (bitcoin-hashstone): bitcoin-hashstone/bitcoin (hashstone/script-interop)"
lane: "as-deployed"
repo: "bitcoin-hashstone/bitcoin"
branch: "hashstone/script-interop"
upstream_pr: "bitcoin-hashstone/bitcoin PR 3"
upstream_state: "open (hashstone/script-interop -> p521-tapscript, 153 Core vs rbitcoin script interop cases)"
commit: "229c3c2b3ffd91eaf25f9c2339451b49d7272f9a"
object_format: "sha1"
paths:
  "contrib/hashstone-vectors/compare.py": "7588305ea9859a7aa272fe041ecaa347f32a5998"
  "contrib/hashstone-vectors/native.py": "201596c9aba8c372d1cd9beef2894b0d37b8170f"
  "contrib/hashstone-vectors/README.md": "9636e68330cb4c40b197bd6c9b549fc04a9226ff"
  "contrib/hashstone-vectors/results/2026-12-21.json": "87f37357f9226ca8cf838674f28d405e0e8f36fd"
  "contrib/hashstone-vectors/results/p521-2026-12-21.json": "e4b89ddf9531854477d0afc4c470d71879f971d9"
  "contrib/hashstone-vectors/test_compare.py": "3662ecc217aedcc7f1ac68082a9d20c1aa7d85b9"
  "contrib/hashstone-vectors/test_native.py": "dcfb1ccea4666af297fe0f5ffb7f20ed4d8e213d"
  "contrib/hashstone-vectors/test_reports.py": "45fc7d3489b03ae0d44867066ed149f9776527af"
  "COPYING": "89960cbf2f221a29852ed162b25bda2afc0b2dd6"
license: "MIT"
family: "A"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: false
date_pinned: "2026-12-22"
changed_since_previous: "Initial external pin for campaign bitcoin-hashstone."
---

# PIN-EXT-ext-hashstone-interop: External campaign (bitcoin-hashstone): bitcoin-hashstone/bitcoin (hashstone/script-interop)

Pinned external repository target for campaign `bitcoin-hashstone` (`campaigns/bitcoin-hashstone/campaign.yaml`). Read-only per protocol F4: zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `bitcoin-hashstone/bitcoin` (branch `hashstone/script-interop`)
- Commit: `229c3c2b3ffd91eaf25f9c2339451b49d7272f9a` (SHA-1)
- Verified file blobs: 9
- Constant-time claim: no (timing side-channel claims are out of scope while false)

## Permalinks

- Repository at the pinned commit: https://github.com/bitcoin-hashstone/bitcoin/tree/229c3c2b3ffd91eaf25f9c2339451b49d7272f9a
