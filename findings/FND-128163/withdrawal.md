---
id: "FND-128163"
reason_code: "out-of-scope"
authors: [81634424]
created: "2026-12-20"
note: "The finding describes real behaviour of exportwatchonlywallet on the pinned node, and nothing in it is known to be wrong. It is withdrawn because the code it concerns (src/wallet/export.cpp, src/wallet/wallet.cpp and src/wallet/rpc/backup.cpp) is unmodified Bitcoin Core wallet code with no part in the SHRINCS or P2MR changes: each of those files at the pinned commit is byte-identical to the Bitcoin Core v32.1 tag. The scope rule for findings (checker/src/finding-scope.ts, finding.out-of-scope-generic-node) excludes such code, and the record passed the gate only because it pins doc/p2mr-pqc.md instead of the wallet files. I learned of the rule after filing. Withdrawn by the finder on the owner's decision."
---

Withdrawn by the finder as out of scope: unmodified Bitcoin Core wallet code.
