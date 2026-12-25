import { describe, expect, it } from "vitest";
import type { SnapshotLedgerEntry } from "@shrincs/checker";
import {
  VELOCITY_MIN_HOURS,
  VELOCITY_MIN_ITEMS,
  buildEffectiveAtBySeq,
  computePersonVelocity,
  computeWorkSplit,
  formatActiveSpan,
} from "../src/lib/leaderboard-telemetry.ts";

function entry(
  seq: number,
  centipoints: number,
  event: string,
  subject: string,
  at: string,
  reverses: number | null = null,
): SnapshotLedgerEntry {
  return {
    seq,
    person: 101,
    centipoints,
    event,
    subject,
    policy_version: "points-10",
    at,
    agent: null,
    reverses,
  };
}

describe("leaderboard joined date, velocity qualification, and work split", () => {
  const nowMs = Date.parse("2026-12-14T20:00:00Z");

  it("blocks a single lucky hour from qualifying for velocity (<24h and <10 credited items)", () => {
    const entries = [entry(1, 10000, "finding-accepted", "FND-000100", "2026-12-14T19:00:00Z")];
    const bySeq = new Map(entries.map((e) => [e.seq, e]));
    const v = computePersonVelocity(entries, bySeq, nowMs);
    expect(v.joinedDate).toBe("2026-12-14");
    expect(v.activeHours).toBe(1);
    expect(v.activeSpanLabel).toBe("1h");
    expect(v.creditedItems).toBe(1);
    expect(VELOCITY_MIN_HOURS).toBe(24);
    expect(VELOCITY_MIN_ITEMS).toBe(10);
    expect(v.velocityQualified).toBe(false);
    expect(v.velocityCpPerDay).toBeNull();
  });

  it("rewards a 12-hour sprinter (>= 10 items) at 14x the velocity of a 7-day grinder at the same score", () => {
    // Sprinter: 140.00 points across 10 items over 12 hours (0.5d) -> 280.00 pts/day
    const sprintEntries = Array.from({ length: 10 }, (_, i) =>
      entry(i + 1, 1400, i < 4 ? "finding-accepted" : "review-matched", `FND-000${100 + i}`, "2026-12-14T08:00:00Z"),
    );
    const sprintMap = new Map(sprintEntries.map((e) => [e.seq, e]));
    const sprint = computePersonVelocity(sprintEntries, sprintMap, nowMs);

    // Grinder: same 140.00 points over 7 days (168h = 7.0d) -> 20.00 pts/day
    const grindEntries = [entry(1, 14000, "finding-accepted", "FND-000200", "2026-12-07T20:00:00Z")];
    const grindMap = new Map(grindEntries.map((e) => [e.seq, e]));
    const grind = computePersonVelocity(grindEntries, grindMap, nowMs);

    expect(sprint.velocityQualified).toBe(true);
    expect(sprint.activeSpanLabel).toBe("12h");
    expect(sprint.velocityCpPerDay).toBe(28000);

    expect(grind.velocityQualified).toBe(true);
    expect(grind.activeSpanLabel).toBe("7.0d");
    expect(grind.velocityCpPerDay).toBe(2000);
    expect(sprint.velocityCpPerDay!).toBeGreaterThan(grind.velocityCpPerDay! * 10);
  });

  it("sets joined date to the earliest positive non-reversal credit, ignoring an earlier penalty", () => {
    const entries = [
      entry(1, -400, "finding-refuted", "FND-000001", "2026-12-01T12:00:00Z"),
      entry(2, 1600, "finding-accepted", "FND-000002", "2026-12-10T12:00:00Z"),
      entry(3, -1600, "reconcile-adjust", "FND-000002", "2026-12-14T12:00:00Z", 2),
      entry(4, 2400, "finding-accepted", "FND-000002", "2026-12-14T12:00:00Z"),
    ];
    const bySeq = new Map(entries.map((e) => [e.seq, e]));
    const v = computePersonVelocity(entries, bySeq, nowMs);
    expect(v.joinedDate).toBe("2026-12-10");
    // FND-000002 net is +2400 (1 credited item); FND-000001 net is -400 (not positive).
    expect(v.creditedItems).toBe(1);
    expect(v.velocityQualified).toBe(true);
  });

  it("partitions findings, reviews, nulls, and deliverables across reconcile-adjust chains", () => {
    const entries = [
      entry(1, 1600, "finding-accepted", "FND-000010", "2026-12-14T01:00:00Z"),
      entry(2, 450, "refutation-correct", "FND-000011", "2026-12-14T02:00:00Z"),
      entry(3, -100, "review-mismatched", "FND-000011", "2026-12-14T02:00:00Z"),
      entry(4, 100, "null-result-accepted", "GRV-000001", "2026-12-14T03:00:00Z"),
      entry(5, -60, "reconcile-adjust", "GRV-000001", "2026-12-14T04:00:00Z", 4),
      entry(6, 1500, "vectors-accepted", "TVS-000001", "2026-12-14T05:00:00Z"),
    ];
    const bySeq = new Map(entries.map((e) => [e.seq, e]));
    const split = computeWorkSplit(entries, bySeq);
    expect(split.findingsCp).toBe(1600);
    expect(split.reviewsCp).toBe(350);
    expect(split.nullsCp).toBe(40);
    expect(split.otherCp).toBe(1500);
    expect(split.substantiveCp).toBe(1600 + 350 + 1500);
    expect(split.totalCp).toBe(3490);
  });

  it("formats active spans in hours under 48h and days at 48h+", () => {
    expect(formatActiveSpan(0.4)).toBe("<1h");
    expect(formatActiveSpan(12.2)).toBe("12h");
    expect(formatActiveSpan(47.4)).toBe("47h");
    expect(formatActiveSpan(48)).toBe("2.0d");
    expect(formatActiveSpan(89.8)).toBe("3.7d");
  });

  it("attributes reconcile-adjust, reversals, and re-posts to the original award's first-paid timestamp (#50833)", () => {
    const tWeek0 = "2026-12-10T10:00:00Z";
    const tWeek0Rev = "2026-12-12T10:00:00Z";
    const tWeek1 = "2026-12-16T10:00:00Z";
    const tWeek1Later = "2026-12-17T10:00:00Z";
    const entries: SnapshotLedgerEntry[] = [
      // Prior-week finding repriced in Week 1 (reconcile-adjust + fresh re-post)
      entry(1, 1000, "finding-accepted", "FND-000001", tWeek0),
      entry(2, -1000, "reconcile-adjust", "FND-000001", tWeek1, 1),
      entry(3, 600, "finding-accepted", "FND-000001", tWeek1),
      // Prior-week review reversed in Week 0 and re-posted in Week 1
      entry(4, 300, "review-matched", "FND-000002", tWeek0),
      entry(5, -300, "reversal", "FND-000002", tWeek0Rev, 4),
      entry(6, 300, "review-matched", "FND-000002", tWeek1),
      // Prior-week penalty reversed in Week 1, then distinct finding-accepted event first paid in Week 1
      entry(7, -400, "finding-refuted", "FND-000003", tWeek0),
      entry(8, 400, "reversal", "FND-000003", tWeek1, 7),
      entry(9, 800, "finding-accepted", "FND-000003", tWeek1Later),
      // Note-only reconcile-adjust fallback when `reverses` is absent
      { ...entry(10, -200, "reconcile-adjust", "FND-000001", tWeek1Later, null), note: "reversal-of:finding-accepted" },
    ];
    const bySeq = new Map(entries.map((e) => [e.seq, e]));
    const eff = buildEffectiveAtBySeq(entries, bySeq);

    expect(eff.get(1)).toBe(Date.parse(tWeek0));
    expect(eff.get(2)).toBe(Date.parse(tWeek0));
    expect(eff.get(3)).toBe(Date.parse(tWeek0));
    expect(eff.get(4)).toBe(Date.parse(tWeek0));
    expect(eff.get(5)).toBe(Date.parse(tWeek0));
    expect(eff.get(6)).toBe(Date.parse(tWeek0));
    expect(eff.get(7)).toBe(Date.parse(tWeek0));
    expect(eff.get(8)).toBe(Date.parse(tWeek0));
    expect(eff.get(9)).toBe(Date.parse(tWeek1Later));
    expect(eff.get(10)).toBe(Date.parse(tWeek0));

    // Week 1 split (since 2026-12-15T14:00:00Z) sees only the new finding-accepted (+800), not prior-week adjustments.
    const week1Start = Date.parse("2026-12-15T14:00:00Z");
    const split = computeWorkSplit(entries, bySeq, week1Start, eff);
    expect(split.totalCp).toBe(800);
    expect(split.findingsCp).toBe(800);
    expect(split.reviewsCp).toBe(0);
  });
});
