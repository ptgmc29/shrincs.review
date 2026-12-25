import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it, vi } from "vitest";
import { emptySnapshot, type SnapshotLedgerEntry } from "@shrincs/checker";
import { emptyRepo } from "../../checker/test/fixtures.ts";
import { writePreloadedRepo } from "../src/lib/preload.ts";
import {
  INAUGURAL_CYCLE_START_MS,
  LEADERBOARD_POOL_SATS,
  PROPOSAL_POOL_SATS,
  SATS_PER_BTC,
  TOP_FIVE_PRIZES_SATS,
  WEEKLY_PRIZE_POOL_SATS,
  formatBtc,
  formatSats,
  prizeCycleFor,
  rolloverProposalPool,
} from "../src/lib/prizes.ts";

describe("weekly 0.10 BTC (10M sats) prize schedule & rolling Tuesday 9:00 AM ET reset", () => {
  it("sums the fixed Top 5 (5M sats / 0.05 BTC) and 5M sats (0.05 BTC) proposal pool to 10M sats (0.10 BTC), rolling unused sats to next week", () => {
    expect(TOP_FIVE_PRIZES_SATS).toEqual([2_500_000, 1_250_000, 750_000, 300_000, 200_000]);
    expect(TOP_FIVE_PRIZES_SATS.reduce((s, v) => s + v, 0)).toBe(LEADERBOARD_POOL_SATS);
    expect(LEADERBOARD_POOL_SATS).toBe(5_000_000);
    expect(PROPOSAL_POOL_SATS).toBe(5_000_000);
    expect(LEADERBOARD_POOL_SATS + PROPOSAL_POOL_SATS).toBe(WEEKLY_PRIZE_POOL_SATS);
    expect(WEEKLY_PRIZE_POOL_SATS / SATS_PER_BTC).toBe(0.1);

    expect(TOP_FIVE_PRIZES_SATS.map(formatSats)).toEqual(["2.5M sats", "1.25M sats", "750k sats", "300k sats", "200k sats"]);
    expect(formatBtc(WEEKLY_PRIZE_POOL_SATS)).toBe("0.10 BTC");
    expect(formatBtc(LEADERBOARD_POOL_SATS)).toBe("0.05 BTC");
    expect(formatBtc(2_500_000)).toBe("0.025 BTC");
    expect(formatBtc(1_250_000)).toBe("0.0125 BTC");

    // Full 5M sats discretionary proposal pool awarded -> 0 carried over, next week resets to 5M sats
    expect(rolloverProposalPool(5_000_000)).toEqual({
      availablePoolSats: 5_000_000,
      awardedSats: 5_000_000,
      carriedOutSats: 0,
      nextWeekPoolSats: 5_000_000,
    });

    // 1.8M sats awarded -> 3.2M sats carries forward so next week has 8.2M sats (0.082 BTC)
    expect(rolloverProposalPool(1_800_000)).toEqual({
      availablePoolSats: 5_000_000,
      awardedSats: 1_800_000,
      carriedOutSats: 3_200_000,
      nextWeekPoolSats: 8_200_000,
    });

    // Multi-week accumulation: 3.2M carried in (8.2M available), 4.2M awarded -> 4M carried out -> next week has 9M sats
    expect(rolloverProposalPool(4_200_000, 3_200_000)).toEqual({
      availablePoolSats: 8_200_000,
      awardedSats: 4_200_000,
      carriedOutSats: 4_000_000,
      nextWeekPoolSats: 9_000_000,
    });
  });

  it("opens Week 1 on Tue Dec 15, 2026 at 9:00 AM ET -> Tue Dec 22, 2026 at 9:00 AM ET and rolls every Tuesday at 9:00 AM ET across EST and EDT", () => {
    expect(new Date(INAUGURAL_CYCLE_START_MS).toISOString()).toBe("2026-12-15T14:00:00.000Z");

    // Before Tue Dec 15, 2026 9:00 AM EST (e.g. Mon Dec 14, 2026 10:00 PM EST = 2026-12-15T03:00:00Z): upcoming Week 1
    const preLaunch = prizeCycleFor(Date.parse("2026-12-15T03:00:00.000Z"));
    expect(preLaunch.upcoming).toBe(true);
    expect(preLaunch.startIso).toBe("2026-12-15T14:00:00.000Z");
    expect(preLaunch.endIso).toBe("2026-12-22T14:00:00.000Z");
    expect(preLaunch.remainingLabel).toBe("Starts in 11h 0m");

    // Exact Tue Dec 15, 2026 9:00 AM EST (2026-12-15T14:00:00Z): Week 1 is live for 7 days until Tue Dec 22 9:00 AM EST
    const week1Start = prizeCycleFor(Date.parse("2026-12-15T14:00:00.000Z"));
    expect(week1Start.upcoming).toBe(false);
    expect(week1Start.startIso).toBe("2026-12-15T14:00:00.000Z");
    expect(week1Start.endIso).toBe("2026-12-22T14:00:00.000Z");
    expect(week1Start.remainingLabel).toBe("7d 0h remaining");

    // 1 minute before Tue Dec 22, 2026 9:00 AM EST (2026-12-22T13:59:00Z)
    const beforeWeek2 = prizeCycleFor(Date.parse("2026-12-22T13:59:00.000Z"));
    expect(beforeWeek2.startIso).toBe("2026-12-15T14:00:00.000Z");
    expect(beforeWeek2.endIso).toBe("2026-12-22T14:00:00.000Z");
    expect(beforeWeek2.remainingLabel).toBe("1m remaining");

    // Exact Tue Dec 22, 2026 9:00 AM EST (2026-12-22T14:00:00Z): rolls cleanly to Dec 22 -> Dec 29
    const week2Start = prizeCycleFor(Date.parse("2026-12-22T14:00:00.000Z"));
    expect(week2Start.startIso).toBe("2026-12-22T14:00:00.000Z");
    expect(week2Start.endIso).toBe("2026-12-29T14:00:00.000Z");
    expect(week2Start.prevStartIso).toBe("2026-12-15T14:00:00.000Z");
    expect(week2Start.prevEndIso).toBe("2026-12-22T14:00:00.000Z");

    // Summer EDT (UTC-4): Tuesday Jul 13, 2027 9:00 AM EDT = 2027-07-13T13:00:00Z
    const summerBefore = prizeCycleFor(Date.parse("2027-07-13T12:45:00.000Z"));
    expect(summerBefore.startIso).toBe("2027-07-06T13:00:00.000Z");
    expect(summerBefore.endIso).toBe("2027-07-13T13:00:00.000Z");

    const summerAfter = prizeCycleFor(Date.parse("2027-07-13T13:00:00.000Z"));
    expect(summerAfter.startIso).toBe("2027-07-13T13:00:00.000Z");
    expect(summerAfter.endIso).toBe("2027-07-20T13:00:00.000Z");
  });
});

describe("prizeStandings() first-paid attribution across reconcile-adjust, reversals, and re-posts (#50833)", () => {
  it("keeps prior-week clawbacks and re-posts out of the current week while reflecting same-week net adjustments", async () => {
    const dir = mkdtempSync(join(tmpdir(), "prize-attribution-"));
    try {
      const week1 = prizeCycleFor(Date.parse("2026-12-18T12:00:00.000Z")); // Tue Dec 15 14:00Z -> Tue Dec 22 14:00Z
      const week2 = prizeCycleFor(Date.parse("2026-12-25T12:00:00.000Z")); // Tue Dec 22 14:00Z -> Tue Dec 29 14:00Z
      const nowIso = "2026-12-26T12:00:00.000Z";
      const s = emptySnapshot(nowIso);

      const alice = 20101;
      const bob = 20102;
      const carol = 20103;
      const dave = 20104;

      const row = (
        seq: number,
        person: number,
        centipoints: number,
        event: string,
        subject: string,
        at: string,
        reverses: number | null = null,
      ): SnapshotLedgerEntry => ({
        seq,
        person,
        centipoints,
        event,
        subject,
        policy_version: "points-12",
        at,
        agent: null,
        reverses,
      });

      s.people = [
        { id: alice, tier: "T2", login: "alice-prize" } as never,
        { id: bob, tier: "T2", login: "bob-prize" } as never,
        { id: carol, tier: "T2", login: "carol-prize" } as never,
        { id: dave, tier: "T2", login: "dave-prize" } as never,
      ];

      s.ledger = [
        // (a) Alice: earned 2000 cp in Week 1, fully clawed back by reconcile-adjust in Week 2 (like #116830),
        //     plus legitimate +350 cp first-time award in Week 2. Week 2 MUST show +350 cp (not -1650 / excluded).
        row(1, alice, 2000, "null-result-accepted", "GRV-100001", "2026-12-16T15:00:00Z"),
        row(2, alice, -2000, "reconcile-adjust", "GRV-100001", "2026-12-23T16:00:00Z", 1),
        row(3, alice, 350, "finding-accepted", "FND-200001", "2026-12-24T10:00:00Z"),

        // (b) Bob: earned 1000 cp in Week 2, then repriced in Week 2 via reconcile-adjust (-1000) + fresh entry (+600).
        //     Week 2 MUST reflect net +600 cp.
        row(4, bob, 1000, "finding-accepted", "FND-200002", "2026-12-23T10:00:00Z"),
        row(5, bob, -1000, "reconcile-adjust", "FND-200002", "2026-12-24T12:00:00Z", 4),
        row(6, bob, 600, "finding-accepted", "FND-200002", "2026-12-24T12:00:00Z"),

        // (c) Carol: earned 500 cp in Week 1, reversed in Week 1, and re-posted in Week 2 (+500 cp).
        //     Must attribute to Week 1 (+500 cp), NOT grant phantom points in Week 2.
        row(7, carol, 500, "review-matched", "FND-100003", "2026-12-16T18:00:00Z"),
        row(8, carol, -500, "reversal", "FND-100003", "2026-12-17T18:00:00Z", 7),
        row(9, carol, 500, "review-matched", "FND-100003", "2026-12-23T18:00:00Z"),

        // (d) Dave: earned 400 cp in Week 2, fully clawed back in Week 2 -> totalCp === 0 -> excluded from Week 2.
        row(10, dave, 400, "finding-accepted", "FND-200004", "2026-12-23T09:00:00Z"),
        row(11, dave, -400, "reconcile-adjust", "FND-200004", "2026-12-24T09:00:00Z", 10),
      ];

      const snapshotPath = join(dir, "snapshot.json");
      const repoPath = join(dir, "repo.json");
      writeFileSync(snapshotPath, JSON.stringify(s));
      writePreloadedRepo(repoPath, emptyRepo());

      vi.resetModules();
      vi.stubEnv("API_SNAPSHOT", snapshotPath);
      vi.stubEnv("SHRINCS_PRELOADED_REPO_JSON", repoPath);
      const data = await import("../src/lib/data.ts");

      // Week 2 standings: Bob (+600) first, Alice (+350) second; Carol (0 in Week 2) and Dave (0 net) excluded.
      const w2 = data.prizeStandings(week2.startMs, week2.endMs);
      expect(w2.map((r) => ({ id: r.id, cp: r.centipoints }))).toEqual([
        { id: bob, cp: 600 },
        { id: alice, cp: 350 },
      ]);

      // Week 1 standings: Carol (+500 from re-posted Week 1 review) only; Alice's Week 1 work netted to 0.
      const w1 = data.prizeStandings(week1.startMs, week1.endMs);
      expect(w1.map((r) => ({ id: r.id, cp: r.centipoints }))).toEqual([
        { id: carol, cp: 500 },
      ]);

      // Rolling 7d /leaderboards/ windows retain posting-time (`e.at`) semantics (separate from weekly BTC prizes).
      const rolling7d = data.leaderboard("overall", "7d");
      expect(rolling7d.map((r) => ({ id: r.id, cp: r.centipoints }))).toEqual([
        { id: bob, cp: 600 },
        { id: carol, cp: 500 },
        { id: dave, cp: 0 },
        { id: alice, cp: -1650 },
      ]);
    } finally {
      vi.unstubAllEnvs();
      vi.resetModules();
      rmSync(dir, { recursive: true, force: true });
    }
  });
});
