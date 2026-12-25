---
id: "PIN-EXT-ext-hashstone-bips"
type: "baseline-pin"
title: "External campaign (bitcoin-hashstone): bitcoin-hashstone/bips (hashstone)"
summary: "External target bitcoin-hashstone/bips branch hashstone at commit 621d3bb8e3cc for campaign bitcoin-hashstone (diff from c1adae92e056)."
key: "ext-hashstone-bips"
baseline: "EXT"
role: "External campaign (bitcoin-hashstone): bitcoin-hashstone/bips (hashstone)"
lane: "as-deployed"
repo: "bitcoin-hashstone/bips"
branch: "hashstone"
upstream_pr: "bitcoin-hashstone/bips PR 4"
upstream_state: "open (branch hashstone -> master, 4 commits, 10 files)"
commit: "621d3bb8e3ccf8643a1313177a997361cb538d52"
object_format: "sha1"
paths:
  "bip-0360.mediawiki": "7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b"
  "bip-0360/ref-impl/common/tests/data/p2mr_construction.json": "f6da2c5480d89a756e1a36249998e7344ba110bd"
  "bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json": "06f626f6c15fe071830d74df609248efe8288850"
  "bip-0360/ref-impl/common/tests/data/p2mr_spending.json": "77330a1c33e163eb81d6321660c29fd069db3720"
  "bip-0360/ref-impl/python/p2mr.py": "c07132c9a9608a9a26a795ec78769b5224089b9d"
  "bip-p521-schnorr.md": "1794608e4e9f3abf84b0781f9994516f9cf51e3d"
  "bip-p521-schnorr/differential.py": "c73774f20cfce11a5a4f2312de0640ac6d6a8a27"
  "bip-p521-schnorr/gen_vectors.py": "07fb4b03a27914994a00e261f90d821800f2b960"
  "bip-p521-schnorr/libsecp521r1_verify.c": "44dcd51bbd6f95254891a09361ec2da3857be3de"
  "bip-p521-schnorr/reference.py": "f8549c2b698a3d6dee4823cface43ef8db81880c"
  "bip-p521-schnorr/test-vectors.csv": "64bc03b23d6c27bae8cc57055c4f861fc31799e0"
  "bip-tapscript-c2.md": "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
  "bip-tapscript-c2/LICENSE": "bf5322d968c3421a4204f6273fe22237291b534a"
  "bip-tapscript-c2/test-vectors.json": "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
license: "BSD-2-Clause AND MIT"
family: "A"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: false
date_pinned: "2026-12-22"
changed_since_previous: "Initial external pin for campaign bitcoin-hashstone."
---

# PIN-EXT-ext-hashstone-bips: External campaign (bitcoin-hashstone): bitcoin-hashstone/bips (hashstone)

Pinned external repository target for campaign `bitcoin-hashstone` (`campaigns/bitcoin-hashstone/campaign.yaml`). Read-only per protocol F4: zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `bitcoin-hashstone/bips` (branch `hashstone`)
- Commit: `621d3bb8e3ccf8643a1313177a997361cb538d52` (SHA-1)
- Evaluation diff base: `c1adae92e056679a24d0849d46a9909e5f3cbf93`
- Verified file blobs: 14
- Constant-time claim: no (timing side-channel claims are out of scope while false)

## Permalinks

- Repository at the pinned commit: https://github.com/bitcoin-hashstone/bips/tree/621d3bb8e3ccf8643a1313177a997361cb538d52
