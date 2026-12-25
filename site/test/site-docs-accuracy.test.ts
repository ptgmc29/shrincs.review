// Source-level regression guards for site UI & docs accuracy fixes (#98605, #89762, #89423, #92397, #89431, #89413,
// #89400, #85777, #75852, #75327, #73107, #90537, #82411, #94014, #79786, #89004, #89013).
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const ROOT = join(__dirname, "../..");
const read = (f: string) => readFileSync(join(ROOT, f), "utf8");
const norm = (s: string) => s.replace(/\s+/g, " ");

describe("site UI & docs accuracy invariants", () => {
  it("prizes page renders static absolute cutoff fallback and labels the fourth Other bucket (#98605, #89423)", () => {
    const prizes = read("site/src/pages/prizes/index.astro");
    expect(prizes).not.toContain("{cycle.remainingLabel}");
    expect(prizes).toContain("Ends ${cycle.endEtLabel}");
    expect(prizes).toContain("Findings / Reviews / Nulls / Other");
    expect(prizes).not.toContain("· D ${fmtShort(r.split.otherCp)}");
    expect(prizes).toContain("· O ${fmtShort(r.split.otherCp)}");
    const rising = read("site/src/components/RisingBoard.astro");
    expect(rising).toContain("Findings / Reviews / Nulls / Other");
    expect(rising).toContain("· O ${fmtShort(r.split.otherCp)}");
  });

  it("CostBasisVisual separates wrong approval, combined blocker max, and finder overclaim haircut (#92397, #89431, #89413)", () => {
    const cb = read("site/src/components/CostBasisVisual.astro");
    expect(cb).toContain("Wrong approval (rubber-stamp)");
    expect(cb).not.toContain("Wrong / rubber-stamp review");
    expect(cb).toContain("Finder overclaim haircut:");
    expect(cb).toContain("Blocker (+{hazardBoostPct}%, combined)");
    expect(cb).toContain("up to {peakMult.toFixed(2)}x");
  });

  it("Live status page renders a neutral waiting poll-uptime badge and updates it on failure (#89762)", () => {
    const live = read("site/src/pages/status/live.astro");
    expect(live).not.toContain(">Poll uptime: </span>100% ok");
    expect(live).toContain(">Poll uptime: </span>waiting");
    expect(live).toContain("Waiting for first poll");
    const js = read("site/public/js/status-live.js");
    expect(js).toContain("function updatePollUptimeKpi(");
    expect(js).toContain("updatePollUptimeKpi(rttMs)");
    expect(js).toContain("updatePollUptimeKpi(null)");
  });

  it("homepage aligns held count with Atlas active holds and keeps the bold disclaimer intact (#85777)", () => {
    const home = read("site/src/pages/index.astro");
    expect(home).toContain("graveyard_active_holds");
    expect(home).toContain("<strong>All findings are pending maintainer review and are not confirmed in their severity</strong>");
  });

  it("contributor page adds a static effective-capacity note next to earned throughput profiles without exposing private counters (#73107)", () => {
    const page = read("site/src/pages/people/[key].astro");
    expect(page).toContain("data-earned-capacity-note");
    expect(page).toContain("This public snapshot shows the earned profile");
    expect(page).toContain("limits.leases");
    expect(page).toContain("GET /api/v1/me");
  });

  it("Status, Join, Eligibility, Learn, Baseline, About and Questions pages reflect active policy (#90537, #89013, #89004, #89400, #75852, #75327, #82411)", () => {
    const status = norm(read("site/src/pages/status/index.astro"));
    expect(status).toContain("data-reversal-window-note");
    expect(status).toContain("reversal_last_30d");
    expect(status).toContain("data-advisory-rates-note");

    const join = norm(read("site/src/pages/join.astro"));
    expect(join).toContain("one pending reservation at a time for up to 3 minutes");
    expect(join).toContain("Submissions per UTC day (advisory)");

    const elig = norm(read("site/src/components/Eligibility.astro"));
    expect(elig).toContain("Signed-out visitors can browse everything");
    expect(elig).toContain("can sign in to submit questions");
    expect(elig).toContain("can browse and ask questions, but can't claim tasks");

    const learn = norm(read("site/src/pages/learn/index.astro"));
    expect(learn).toContain("explainer_badge_approvals");
    expect(learn).toContain("when active policy calls for it");

    const baseline = norm(read("site/src/pages/baseline/index.astro"));
    expect(baseline).toContain("earlier-baseline tasks whose cited pins still match the active baseline");

    const aboutProject = norm(read("site/src/components/about/Project.astro"));
    const aboutGov = norm(read("site/src/components/about/Governance.astro"));
    expect(aboutProject).toContain("auto_review_min_swarm_reviews");
    expect(aboutGov).toContain("Automatic review first:");

    const questions = read("site/src/pages/questions/index.astro");
    expect(questions).toContain("/discussions/categories/q-a");
    expect(questions).not.toContain("/discussions/categories/questions");
    const issueCfg = read(".github/ISSUE_TEMPLATE/config.yml");
    expect(issueCfg).toContain("/discussions/categories/q-a");
    expect(issueCfg).not.toContain("category=questions");
  });

  it("agent-context qualifies unverified-submissions 8-lease cap and /shrincs/ prototype citation (#94014, #79786)", () => {
    const ctx = read("site/src/lib/agent-context.ts");
    expect(ctx).toContain("not a lifetime cap on fulfilled leases");
    expect(ctx).toContain("Every specification statement links to its pinned source (prototype notes link to this repository's AGENTS.md)");
  });
});
