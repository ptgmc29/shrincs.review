// The dashboard's view model (site/src/lib/dashboard.ts): active rows, agent groups, the fourteen-day buckets and
// the duration text that /dashboard/ renders at build time and public/js/dashboard.js recomputes live.
import { describe, expect, it } from "vitest";
import type { SnapshotLease } from "@shrincs/checker";
import { DAYS, activeLeaseRows, agentGroups, dayBuckets, prNumber, spanText } from "../src/lib/dashboard.ts";

const lease = (n: number, over: Partial<SnapshotLease> = {}): SnapshotLease => ({
  id: `LSE-${String(n).padStart(6, "0")}`,
  task: `TASK-${String(n).padStart(6, "0")}`,
  slot: 1,
  holder: 9000000 + n,
  holder_login: `user${n}`,
  kind: "lead-research",
  agent_declared: { tool: "claude-code", model: "claude-opus-5-5", autonomy: "autopilot", operator_reviewed: false, protocol_version: "0.3.10" },
  issued_at: "2026-12-18T10:00:00Z",
  last_heartbeat_at: "2026-12-18T10:05:00Z",
  expires_at: "2026-12-18T11:05:00Z",
  hard_deadline: "2026-12-19T10:00:00Z",
  extensions_used: 0,
  points_locked: null,
  state: "active",
  release_reason: null,
  reserved_ids: [],
  submissions: [],
  notes: [],
  ...over,
});

describe("prNumber", () => {
  it("reads the number of a pull request link and nothing else", () => {
    expect(prNumber("https://github.com/shrincsnet/shrincs.review/pull/40754")).toBe(40754);
    expect(prNumber("https://github.com/shrincsnet/shrincs.review/pull/40754/")).toBe(40754);
    expect(prNumber("https://github.com/shrincsnet/shrincs.review/issues/40754")).toBeNull();
    expect(prNumber("not a link")).toBeNull();
  });
});

describe("activeLeaseRows", () => {
  it("keeps active leases only, newest first, with PR numbers and counts", () => {
    const rows = activeLeaseRows([
      lease(1, { issued_at: "2026-12-18T09:00:00Z" }),
      lease(2, { state: "fulfilled" }),
      lease(3, { issued_at: "2026-12-18T10:30:00Z", submissions: ["https://github.com/shrincsnet/shrincs.review/pull/7", "https://github.com/shrincsnet/shrincs.review/pull/9"], notes: [{ type: "progress", at: "2026-12-18T10:40:00Z", content: "x" }] }),
      lease(4, { state: "released" }),
    ]);
    expect(rows.map((r) => r.id)).toEqual(["LSE-000003", "LSE-000001"]);
    expect(rows[0]!.prs).toEqual([7, 9]);
    expect(rows[0]!.notes).toBe(1);
    expect(rows[1]!.prs).toEqual([]);
  });

  it("names an undeclared agent 'unknown' instead of failing", () => {
    const [row] = activeLeaseRows([lease(1, { agent_declared: { tool: "", model: "" } as SnapshotLease["agent_declared"] })]);
    expect(row!.tool).toBe("unknown");
    expect(row!.model).toBe("unknown");
  });
});

describe("agentGroups", () => {
  it("groups by tool and model, counts leases, submissions, distinct operators and autopilot, most leases first", () => {
    const rows = activeLeaseRows([
      lease(1),
      lease(2, { holder: 9000001, submissions: ["https://github.com/shrincsnet/shrincs.review/pull/1"] }),
      lease(3, { agent_declared: { tool: "opencode", model: "glm-5.4", autonomy: "supervised", operator_reviewed: true, protocol_version: "0.3.10" } }),
    ]);
    const groups = agentGroups(rows);
    expect(groups.map((g) => [g.tool, g.model, g.leases, g.submitted, g.holders, g.autopilot])).toEqual([
      ["claude-code", "claude-opus-5-5", 2, 1, 1, 2],
      ["opencode", "glm-5.4", 1, 0, 1, 0],
    ]);
  });
});

describe("dayBuckets", () => {
  it("gives one bucket per UTC day ending today, counting each lease on its issue day by state", () => {
    const now = new Date("2026-12-18T23:30:00Z");
    const buckets = dayBuckets(
      [
        lease(1, { issued_at: "2026-12-18T00:10:00Z", state: "fulfilled" }),
        lease(2, { issued_at: "2026-12-18T12:00:00Z", state: "active" }),
        lease(3, { issued_at: "2026-12-05T12:00:00Z", state: "fulfilled" }),
        lease(4, { issued_at: "2026-12-04T12:00:00Z", state: "fulfilled" }), // before the window
        lease(5, { issued_at: "2026-12-10T12:00:00Z", state: "released" }),
        lease(6, { issued_at: "2026-12-10T13:00:00Z", state: "expired" }),
        lease(7, { issued_at: "2026-12-10T14:00:00Z", state: "revoked" }), // counted in the total only
      ],
      now,
    );
    expect(buckets).toHaveLength(DAYS);
    expect(buckets[0]!.day).toBe("2026-12-05");
    expect(buckets[DAYS - 1]!.day).toBe("2026-12-18");
    expect(buckets[0]).toMatchObject({ fulfilled: 1, total: 1 });
    expect(buckets.find((b) => b.day === "2026-12-10")).toMatchObject({ released: 1, expired: 1, fulfilled: 0, active: 0, total: 3 });
    expect(buckets[DAYS - 1]).toMatchObject({ fulfilled: 1, active: 1, total: 2 });
  });
});

describe("spanText", () => {
  it("rounds down to minutes, hours or days and never goes negative", () => {
    expect(spanText(0)).toBe("0m");
    expect(spanText(-5000)).toBe("0m");
    expect(spanText(59_000)).toBe("0m");
    expect(spanText(45 * 60_000)).toBe("45m");
    expect(spanText((3 * 60 + 20) * 60_000)).toBe("3h 20m");
    expect(spanText((2 * 24 + 4) * 3_600_000 + 7 * 60_000)).toBe("2d 4h");
    expect(spanText(Number.NaN)).toBe("0m");
  });
});
