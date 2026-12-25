import { isReversalEvent, type AgentDeclaration, type SnapshotLedgerEntry } from "@shrincs/checker";

export type AgentLike = Partial<AgentDeclaration>;

export interface AttributableNode {
  id: string;
  type: string;
  authors: readonly number[];
  agent?: AgentLike | null;
  created?: string;
  data?: Record<string, unknown>;
}

/** Authorship acceptance events per record type (excludes review and follow-up events on the same subject). */
const AUTHORSHIP_EVENTS_BY_TYPE: Record<string, readonly string[]> = {
  "web-digest": ["web-digest-accepted"],
  "web-topic": ["web-topic-accepted"],
  finding: ["finding-accepted", "finding-refuted", "finding-duplicate-spam"],
  explainer: ["explainer-approved"],
  proof: ["proof-accepted", "proof-recheck-accepted"],
  "test-vector-set": ["vectors-accepted"],
  adapter: ["adapter-accepted"],
  graveyard: ["null-result-accepted", "failed-refutation-accepted"],
  concept: ["graph-accepted"],
  "spec-section": ["graph-accepted"],
  "code-location": ["graph-accepted"],
  implementation: ["graph-accepted"],
};

const REFRESHABLE_TYPES = new Set(["web-digest", "web-topic"]);

function creditKey(person: number, event: string, subject: string): string {
  return `${person}|${event}|${subject}`;
}

/**
 * Earliest non-reversal ledger row per (person, event, subject), ordered by seq.
 * Matches settlement (#55112): the first row is authoritative even if its agent is null,
 * so re-posted pre-fix rows after a non-author refresh cannot relabel the author's work.
 */
export function earliestLedgerCredits(entries: readonly SnapshotLedgerEntry[]): Map<string, SnapshotLedgerEntry> {
  const first = new Map<string, SnapshotLedgerEntry>();
  for (const e of entries) {
    if (isReversalEvent(e.event) || (e.reverses !== null && e.reverses !== undefined)) continue;
    const key = creditKey(e.person, e.event, e.subject);
    const prev = first.get(key);
    if (!prev || e.seq < prev.seq) first.set(key, e);
  }
  return first;
}

/**
 * Resolves the agent attributable to a record's authors.
 * Prefers the earliest settled authorship ledger entry so a non-author refresh that overwrote
 * front-matter `agent` on main does not credit the refresher's model to the original author (#117417).
 */
export function resolveNodeAuthorAgent(
  node: AttributableNode,
  earliestCredits: ReadonlyMap<string, SnapshotLedgerEntry>,
): AgentLike | null {
  const events = AUTHORSHIP_EVENTS_BY_TYPE[node.type];
  if (events && node.authors.length > 0) {
    let earliest: SnapshotLedgerEntry | undefined;
    for (const author of node.authors) {
      for (const event of events) {
        const hit = earliestCredits.get(creditKey(author, event, node.id));
        if (hit && (!earliest || hit.seq < earliest.seq)) earliest = hit;
      }
    }
    if (earliest) {
      if (earliest.agent) return earliest.agent;
      const updated = typeof node.data?.updated === "string" ? node.data.updated : "";
      if (REFRESHABLE_TYPES.has(node.type) && updated && node.created && updated !== node.created) {
        return null;
      }
    }
  }
  return node.agent ?? null;
}
