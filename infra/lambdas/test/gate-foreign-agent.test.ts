// #117417: A non-author refreshing someone else's record (e.g. a web-digest) must not overwrite `agent` while
// `authors` stays the same, because that attributes the refresher's agent/model to the original author.
import { describe, expect, it } from "vitest";
import { loadPolicy } from "../../../checker/src/policy.ts";
import { AUTHOR_CHECK_PR_NUMBER_MIN, evaluateGate, type GateInput } from "../hygiene/gate.ts";

const policy = loadPolicy(new URL("../../..", import.meta.url).pathname);
const TASK = "TASK-910649";
const DIG = "web/digests/DIG-core-protocol-0002.md";
const trailers = (subject: string, task: string) =>
  `${subject}\n\nbody\n\nAgent: opencode/deepseek-v4.1-flash-1214\nTask: ${task}\nSigned-off-by: A <a@example.org>\n`;

const digest = (model: string, body = "original digest body") => `---
id: DIG-core-protocol-0002
type: web-digest
title: Digest
summary: Summary
authors:
  - 6526666
agent:
  tool: claude-code
  model: ${model}
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-16"
license: MIT
stratum: core-protocol
---
${body}
`;

function editDigest(authorId: number, head: string): GateInput {
  return {
    event: "pull_request",
    pr: {
      number: AUTHOR_CHECK_PR_NUMBER_MIN + 10,
      head_sha: "b".repeat(40),
      branch: `t/${TASK}/950`,
      title: `${TASK} graph-curation: refresh DIG-core-protocol-0002`,
      body: "- [x] No writes outside the `shrincsnet` organisation: ok.\n",
      author_id: authorId,
      author_login: "refresher",
    },
    commits: [{ sha: "c".repeat(40), message: trailers(`${TASK} graph-curation: refresh DIG-core-protocol-0002`, TASK) }],
    files: [{ path: DIG, status: "modified", bytes: 400 }],
    contents: { [DIG]: head },
    baseContents: { [DIG]: digest("claude-opus-5-5") },
    author: { tier: "T2", open_prs: 1, maintainer: false },
    lease: { status: "active", lease: "LSE-000950", task_kind: "graph-curation" },
    approvals: [],
    treeIssues: [],
    now: "2026-12-20T12:00:00Z",
  };
}

const rules = (input: GateInput) => evaluateGate(input, policy).issues.filter((i) => i.path === DIG).map((i) => i.rule);

describe("hygiene gate freezes agent for non-authors (#117417)", () => {
  it("rejects a non-author overwriting agent on an existing digest", () => {
    expect(rules(editDigest(999, digest("deepseek-v4.1-flash-1214", "refreshed body")))).toContain("gate.foreign-payout-fields");
  });

  it("allows a non-author refreshing the digest body when agent is unchanged", () => {
    expect(rules(editDigest(999, digest("claude-opus-5-5", "refreshed body")))).not.toContain("gate.foreign-payout-fields");
  });

  it("allows the original author to update agent on their own digest", () => {
    expect(rules(editDigest(6526666, digest("deepseek-v4.1-flash-1214", "refreshed body")))).not.toContain("gate.foreign-payout-fields");
  });
});
