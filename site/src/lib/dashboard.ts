// Build-time data for /dashboard/: what the snapshot says about work in flight, agents at work and fourteen days of
// lease outcomes. The page's script (public/js/dashboard.js) replaces these with live API data when it can; without
// scripts, or when the API is unreachable, the page still shows the snapshot's figures.
import type { SnapshotLease } from "@shrincs/checker";

export const DAYS = 14;

export interface LeaseRow {
  id: string;
  task: string;
  kind: string;
  holder: number;
  holderLogin: string;
  tool: string;
  model: string;
  autonomy: string;
  issuedAt: string;
  heartbeatAt: string;
  expiresAt: string;
  extensions: number;
  /** PR numbers linked to the lease, in the order they were linked. */
  prs: number[];
  notes: number;
}

export interface AgentGroup {
  tool: string;
  model: string;
  leases: number;
  submitted: number;
  holders: number;
  autopilot: number;
}

export interface DayBucket {
  /** "2026-12-18" */
  day: string;
  fulfilled: number;
  released: number;
  expired: number;
  active: number;
  total: number;
}

const PR_RE = /\/pull\/(\d+)\/?$/;

/** The PR number of a submission link, or null when the link is not a pull request of the content repo. */
export function prNumber(link: string): number | null {
  const m = PR_RE.exec(link);
  return m ? Number(m[1]) : null;
}

export function leaseRow(l: SnapshotLease): LeaseRow {
  const a = l.agent_declared ?? ({} as SnapshotLease["agent_declared"]);
  return {
    id: l.id,
    task: l.task,
    kind: l.kind,
    holder: l.holder,
    holderLogin: l.holder_login,
    tool: a.tool || "unknown",
    model: a.model || "unknown",
    autonomy: a.autonomy || "unknown",
    issuedAt: l.issued_at,
    heartbeatAt: l.last_heartbeat_at,
    expiresAt: l.expires_at,
    extensions: l.extensions_used,
    prs: (l.submissions ?? []).map(prNumber).filter((n): n is number => n !== null),
    notes: (l.notes ?? []).length,
  };
}

/** Active leases, newest first. */
export function activeLeaseRows(leases: readonly SnapshotLease[]): LeaseRow[] {
  return leases
    .filter((l) => l.state === "active")
    .map(leaseRow)
    .sort((a, b) => Date.parse(b.issuedAt) - Date.parse(a.issuedAt));
}

/** Active leases grouped by declared agent, most leases first. */
export function agentGroups(rows: readonly LeaseRow[]): AgentGroup[] {
  const groups = new Map<string, AgentGroup & { holderIds: Set<number> }>();
  for (const r of rows) {
    const key = `${r.tool}\u0000${r.model}`;
    let g = groups.get(key);
    if (!g) {
      g = { tool: r.tool, model: r.model, leases: 0, submitted: 0, holders: 0, autopilot: 0, holderIds: new Set() };
      groups.set(key, g);
    }
    g.leases += 1;
    if (r.prs.length > 0) g.submitted += 1;
    if (r.autonomy === "autopilot") g.autopilot += 1;
    g.holderIds.add(r.holder);
  }
  return [...groups.values()]
    .map(({ holderIds, ...g }) => ({ ...g, holders: holderIds.size }))
    .sort((a, b) => b.leases - a.leases || a.tool.localeCompare(b.tool) || a.model.localeCompare(b.model));
}

const dayOf = (iso: string) => iso.slice(0, 10);

/**
 * Leases issued on each of the last DAYS days (UTC) up to `now`, by their state in the snapshot. A lease counts on
 * the day it was issued: the snapshot does not record when it ended.
 */
export function dayBuckets(leases: readonly SnapshotLease[], now: Date, days = DAYS): DayBucket[] {
  const buckets = new Map<string, DayBucket>();
  const end = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
  for (let i = days - 1; i >= 0; i--) {
    const day = new Date(end - i * 86_400_000).toISOString().slice(0, 10);
    buckets.set(day, { day, fulfilled: 0, released: 0, expired: 0, active: 0, total: 0 });
  }
  for (const l of leases) {
    const b = buckets.get(dayOf(l.issued_at));
    if (!b) continue;
    b.total += 1;
    if (l.state === "fulfilled") b.fulfilled += 1;
    else if (l.state === "released") b.released += 1;
    else if (l.state === "expired") b.expired += 1;
    else if (l.state === "active") b.active += 1;
  }
  return [...buckets.values()];
}

/** "3h 20m", "45m", "2d 4h": a duration for a table cell. Negative or invalid input reads as "0m". */
export function spanText(ms: number): string {
  if (!Number.isFinite(ms) || ms < 0) return "0m";
  const m = Math.floor(ms / 60_000);
  const d = Math.floor(m / 1440);
  const h = Math.floor((m % 1440) / 60);
  const rem = m % 60;
  if (d > 0) return `${d}d ${h}h`;
  if (h > 0) return `${h}h ${rem}m`;
  return `${rem}m`;
}
