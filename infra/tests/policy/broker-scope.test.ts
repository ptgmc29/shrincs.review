// Broker & GitHub App least-privilege scope policy checks (Wave 3 hardening).
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { parseScope, BrokerConfigError } from "../../lambdas/broker/core.ts";
import { INFRA, read, stripComments } from "./hcl.ts";

const REPO = join(INFRA, "..");

describe("broker scope and GitHub App least-privilege invariants", () => {
  const gab = stripComments(read(join(INFRA, "modules/github-app-broker/main.tf")));

  it("broker-reporter uses action-scoped reporter mode and never installation-token", () => {
    const line = gab.split("\n").find((l) => /^\s*reporter\s*=\s*\{/.test(l)) ?? "";
    expect(line).toMatch(/mode\s*=\s*"reporter"/);
    expect(line).not.toMatch(/mode\s*=\s*"installation-token"/);
    expect(line).toMatch(/permissions\s*=\s*\{\s*\}/);
    // BROKER_SCOPE is omitted for both reconciler and reporter modes.
    expect(gab).toMatch(/contains\(\["reconciler",\s*"reporter"\],\s*each\.value\.mode\)/);
  });

  it("broker-dispatcher grants contents: read and pull_requests: read (no write permissions)", () => {
    const line = gab.split("\n").find((l) => /^\s*dispatcher\s*=\s*\{/.test(l)) ?? "";
    expect(line).toMatch(/contents\s*=\s*"read"/);
    expect(line).toMatch(/pull_requests\s*=\s*"read"/);
    expect(line).not.toMatch(/"write"/);
  });

  it("shrincs-review-bot.json does not grant contents: write or members: read", () => {
    const manifest = JSON.parse(readFileSync(join(REPO, ".github/apps/shrincs-review-bot.json"), "utf8")) as {
      default_permissions: Record<string, string>;
    };
    expect(manifest.default_permissions.contents).toBe("read");
    expect(manifest.default_permissions.members).toBeUndefined();
  });

  it("broker/core.ts allows actions: read while forbidding actions: write and sensitive permissions", () => {
    expect(parseScope('{"actions":"read"}', "installation-token")).toEqual({ actions: "read" });
    expect(() => parseScope('{"actions":"write"}', "installation-token")).toThrow(BrokerConfigError);
    for (const forbidden of ["administration", "workflows", "secrets", "members", "environments"]) {
      expect(() => parseScope(JSON.stringify({ [forbidden]: "read" }), "installation-token")).toThrow(BrokerConfigError);
      expect(() => parseScope(JSON.stringify({ [forbidden]: "write" }), "installation-token")).toThrow(BrokerConfigError);
    }
  });
});
