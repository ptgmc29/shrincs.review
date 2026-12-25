import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { describe, expect, it, vi } from "vitest";
import { emptySnapshot } from "@shrincs/checker";
import { emptyRepo } from "../../checker/test/fixtures.ts";
import { earliestLedgerCredits, resolveNodeAuthorAgent } from "../src/lib/agent-attribution.ts";
import { writePreloadedRepo } from "../src/lib/preload.ts";

const ORIGINAL_AGENT = {
  tool: "claude-code",
  model: "claude-opus-5-5",
  autonomy: "autopilot" as const,
  operator_reviewed: false,
  protocol_version: "0.3.8",
  guardrail_encountered: false,
};

const REFRESH_1_AGENT = {
  tool: "opencode",
  model: "glm-5.4",
  autonomy: "autopilot" as const,
  operator_reviewed: false,
  protocol_version: "0.3.8",
  guardrail_encountered: false,
};

const REFRESH_2_AGENT = {
  tool: "opencode",
  model: "deepseek-v4.1-flash-1214",
  autonomy: "autopilot" as const,
  operator_reviewed: false,
  protocol_version: "0.3.9",
  guardrail_encountered: false,
};

describe("digest refresh agent attribution (#117417)", () => {
  it("keeps the original author's agent on person and digest pages after non-author refreshes", async () => {
    const dir = mkdtempSync(join(tmpdir(), "agent-attribution-"));
    try {
      const now = "2026-12-20T15:00:00.000Z";
      const authorId = 6526666;
      const digestId = "DIG-core-protocol-0002";
      const unrefreshedId = "DIG-core-protocol-0003";
      const nullLedgerRefreshedId = "DIG-core-protocol-0004";

      const s = emptySnapshot(now);
      s.people = [{ id: authorId, tier: "T2", login: "NLNicoo" } as never];
      s.ledger = [
        {
          seq: 100001,
          person: authorId,
          event: "web-digest-accepted",
          subject: digestId,
          at: "2026-12-15T12:00:00.000Z",
          centipoints: 200,
          policy_version: "points-11",
          agent: ORIGINAL_AGENT,
          reverses: null,
        },
        {
          seq: 169390,
          person: authorId,
          event: "reconcile-adjust",
          subject: digestId,
          at: "2026-12-16T00:59:00.000Z",
          centipoints: -200,
          policy_version: "points-11",
          agent: REFRESH_1_AGENT,
          reverses: 100001,
        },
        {
          seq: 169391,
          person: authorId,
          event: "web-digest-accepted",
          subject: digestId,
          at: "2026-12-16T00:59:01.000Z",
          centipoints: 200,
          policy_version: "points-11",
          agent: REFRESH_1_AGENT,
          reverses: null,
        },
        {
          seq: 100002,
          person: authorId,
          event: "web-digest-accepted",
          subject: nullLedgerRefreshedId,
          at: "2026-12-15T13:00:00.000Z",
          centipoints: 200,
          policy_version: "points-11",
          agent: null,
          reverses: null,
        },
      ];

      const r = emptyRepo();
      r.nodes = [
        {
          path: `web/digests/${digestId}.md`,
          body: "Refreshed digest body",
          data: {
            id: digestId,
            type: "web-digest",
            title: "Refreshed digest",
            summary: "Summary",
            authors: [authorId],
            agent: REFRESH_2_AGENT,
            created: "2026-12-15",
            updated: "2026-12-16",
            license: "MIT",
          },
        } as never,
        {
          path: `web/digests/${unrefreshedId}.md`,
          body: "Unrefreshed digest body",
          data: {
            id: unrefreshedId,
            type: "web-digest",
            title: "Unrefreshed digest",
            summary: "Summary",
            authors: [authorId],
            agent: ORIGINAL_AGENT,
            created: "2026-12-15",
            updated: "2026-12-15",
            license: "MIT",
          },
        } as never,
        {
          path: `web/digests/${nullLedgerRefreshedId}.md`,
          body: "Refreshed digest whose earliest ledger row had null agent",
          data: {
            id: nullLedgerRefreshedId,
            type: "web-digest",
            title: "Null-ledger refreshed digest",
            summary: "Summary",
            authors: [authorId],
            agent: REFRESH_2_AGENT,
            created: "2026-12-15",
            updated: "2026-12-16",
            license: "MIT",
          },
        } as never,
      ];

      const snapshotPath = join(dir, "snapshot.json");
      const repoPath = join(dir, "repo.json");
      writeFileSync(snapshotPath, JSON.stringify(s));
      writePreloadedRepo(repoPath, r);

      vi.resetModules();
      vi.stubEnv("API_SNAPSHOT", snapshotPath);
      vi.stubEnv("SHRINCS_PRELOADED_REPO_JSON", repoPath);
      const data = await import("../src/lib/data.ts");

      // Person page must list only the original author's declared agent, neither refresher's model.
      expect(data.agentsOf(authorId)).toEqual(["claude-code / claude-opus-5-5"]);

      // Digest page author-agent lookup must return the original agent, not the refresher's agent.
      const refreshedNode = data.nodeIndex.get(digestId);
      const unrefreshedNode = data.nodeIndex.get(unrefreshedId);
      const nullLedgerNode = data.nodeIndex.get(nullLedgerRefreshedId);
      expect(refreshedNode).toBeDefined();
      expect(unrefreshedNode).toBeDefined();
      expect(nullLedgerNode).toBeDefined();

      const authorAgentOf = (data as Record<string, unknown>).authorAgentOf as
        | ((node: NonNullable<typeof refreshedNode>) => { tool?: string; model?: string } | null)
        | undefined;
      expect(typeof authorAgentOf).toBe("function");
      expect(authorAgentOf!(refreshedNode!)).toMatchObject({ tool: "claude-code", model: "claude-opus-5-5" });
      expect(authorAgentOf!(unrefreshedNode!)).toMatchObject({ tool: "claude-code", model: "claude-opus-5-5" });
      expect(authorAgentOf!(nullLedgerNode!)).toBeNull();
    } finally {
      vi.unstubAllEnvs();
      vi.resetModules();
      rmSync(dir, { recursive: true, force: true });
    }
  });

  it("renders NodeView.astro Written by with authorAgentOf instead of raw node.agent", () => {
    const src = readFileSync(resolve(import.meta.dirname, "../src/components/NodeView.astro"), "utf8");
    expect(src).toContain("authorAgentOf");
    expect(src).not.toContain("{node.agent && <>, using <Agent agent={node.agent} /></>}");
  });

  it("picks the lowest seq even when ledger rows arrive out of order and ignores review events", () => {
    const credits = earliestLedgerCredits([
      {
        seq: 200,
        person: 6526666,
        event: "web-digest-accepted",
        subject: "DIG-core-protocol-0002",
        at: "2026-12-16T01:00:00Z",
        centipoints: 200,
        policy_version: "points-11",
        agent: REFRESH_1_AGENT,
        reverses: null,
      },
      {
        seq: 100,
        person: 6526666,
        event: "web-digest-accepted",
        subject: "DIG-core-protocol-0002",
        at: "2026-12-15T12:00:00Z",
        centipoints: 200,
        policy_version: "points-11",
        agent: ORIGINAL_AGENT,
        reverses: null,
      },
      {
        seq: 50,
        person: 6526666,
        event: "object-review-matched",
        subject: "DIG-core-protocol-0002",
        at: "2026-12-15T11:00:00Z",
        centipoints: 10,
        policy_version: "points-11",
        agent: REFRESH_2_AGENT,
        reverses: null,
      },
    ]);

    const resolved = resolveNodeAuthorAgent(
      {
        id: "DIG-core-protocol-0002",
        type: "web-digest",
        authors: [6526666],
        agent: REFRESH_2_AGENT,
        created: "2026-12-15",
        data: { updated: "2026-12-16" },
      },
      credits,
    );
    expect(resolved).toMatchObject({ tool: "claude-code", model: "claude-opus-5-5" });
  });
});
