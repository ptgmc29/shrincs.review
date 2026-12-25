# 5101 — Patron-funded swarm compute: public protocol seam and repository split

Status: PROPOSED (owner decisions locked 2026-12-17 – 2026-12-19)
Date: 2026-12-19
Spec references: 03 §2.1 principles 2 and 5, §2.3 D (Apps, "Where private keys live"); T-16, A-03, C19, C28; ADRs 5094, 5098, 5100

## Context
Contributors currently operate their own AI agents and fund their own inference to work `shrincs.review` leases. Patron-funded swarm compute lets supporters sponsor autonomous `opencode` hunting across abstracted inference providers (starting with `numes.ai` and `Maple AI`), attributing unlocked deliverables back to the sponsoring Patron(s) while `shrincs.review` handles the review corpus and verification gates as usual.

Two constraints dictate how this integrates with `shrincsnet/shrincs.review`:
1. **Operational separation and payment-surface minimization.** Hosting autonomous workers, compute provider billing gateways, funding ledgers, and future Bitcoin payment/treasury adapters introduces financial and operational attack surface unrelated to the public security-review corpus. Keeping those operational details out of the public monorepo prevents economic reconnaissance and ensures `shrincs.review` platform releases, CI, and infrastructure state remain 100% decoupled from active hunting boxes.
2. **Public auditability of corpus rules.** Everything that touches the public review corpus — which GitHub App opens PRs, which task kinds it may claim, how records are attributed, and why Patron funding cannot affect quorum votes or weekly contributor BTC prizes — must remain public, documented, and enforced by CI and the Task API.

## Decision
Split implementation across two repositories with a minimal, auditable public seam in `shrincsnet/shrincs.review`:

- **Private operational repository (`shrincsnet/patron-swarm`).** Owns the isolated compute network, provider gateway (`numes.ai`, `Maple AI`, and future backends), funding ledger, elastic worker fleet, and future Bitcoin payment/treasury intake. Workers run in an isolated, unpeered environment with no access to `shrincs.review` production infrastructure and interact with `shrincs.review` strictly over its public HTTPS Task API, read-only mirrors, and pull-request flow.
- **Dedicated GitHub App (`shrincs-patron-bot`).** Manifest in `.github/apps/shrincs-patron-bot.json` with minimal permissions (`metadata: read`, `contents: write`, `pull_requests: write`; no webhook, no `workflows`, no direct push to `main`). Its private key lives strictly in KMS external key material (never on worker hosts) and starts in `dry-run` read-only mode before live PR submissions are enabled (matching ADR 5094 / ADR 5098).
- **Strict anti-quorum task scope (`C19` / `A-03`).** Patron-funded runs are restricted to primary hunting and constructive deliverables (`area-review`, `reproduce`, `crosstest-vectors`, `crosstest-adapter`, `lead-research`, `statement-check`, `proof-new`, `proof-recheck`). Quorum review lanes (`finding-review`, `object-review`) are prohibited so hosted Patron boxes can never cast approval votes on findings.
- **Separate Patron attribution and prize isolation.** Patron identity is pseudonymous-first (`PAT-xxxxxx`, optional handle/`npub`) with optional GitHub profile linking. Unlocked records carry transparent `agent` metadata (`opencode`, model, provider) and optional `patron_funding` attribution metadata (validated in both `checker/` and `rust-api/src/checker/` per ADR 5100), displayed on a dedicated `/patrons/` scoreboard and record banners. Patron attribution is strictly excluded from contributor centipoints (`checker/src/points.ts`) and the weekly BTC contributor prize pool (`site/src/lib/prizes.ts`).

## Not in this change
- The `patron_funding` front-matter schema additions in `checker/` and `rust-api/src/checker/`, additive `rust-api` patron tables/endpoints, and `/patrons/` site views (tracked as follow-up PRs on `#102482`).
- Enabling hosted Patron boxes on review/quorum lanes (`finding-review` / `object-review`).
- Operational compute-gateway, VPC, funding-ledger, and Bitcoin payment/treasury code (owned by private `shrincsnet/patron-swarm`).

## Consequences
- `shrincsnet/shrincs.review` CI, OpenTofu state (`infra/envs/prod/`), and `shrincs-api` releases remain completely unaffected by Patron Swarm scaling or deployments.
- Every PR opened by `shrincs-patron-bot` passes the exact same public `checker`, merge-train, and human/independent-agent review gates as any external contributor PR.
- Follow-up schema changes to `patron_funding` must update both `checker/` and `rust-api/src/checker/` in lockstep (ADR 5100).
