// SEC-06 / T-10 live PR gate wiring tests for dispatcher/main.ts and dispatcher/handler.ts.
import { describe, expect, it } from "vitest";
import { silentLogger } from "../lib/env.ts";
import { FakeCompute, FakeInvoker, MemoryObjectStore, MemoryQueue, MemoryTable, StaticSecrets, fakeFetch, jsonResponse, type FakeRequest } from "../lib/fakes.ts";
import { makeDispatcherHandler } from "../dispatcher/main.ts";
import { jobId, type JobRecord } from "../dispatcher/jobs.ts";

const REPO = "shrincsnet/shrincs.review";
const GH = "https://api.github.test";
const API = "https://staging.shrincs.test";
const HMAC = "hmac-test";
const ROLE = "AROAEXAMPLEROLEID0001";
const SHA1 = "a".repeat(40);
const SHA2 = "b".repeat(40);
const NOW = new Date("2026-12-10T12:00:00Z");

const ENV = {
  AWS_REGION: "us-east-1",
  CONTENT_REPO: REPO,
  TASK_API_BASE: API,
  INTERNAL_HMAC_SECRET_ARN: "arn:hmac",
  GITHUB_API_BASE: GH,
  BROKER_FUNCTION_NAME: "broker-dispatcher",
  COLLECTOR_FUNCTION_NAME: "result-collector",
  JOBS_TABLE: "jobs",
  JOB_QUEUE_URL: "https://sqs/jobs",
  STAGING_BUCKET: "staging",
  LAUNCH_TEMPLATES: '{"harness-untrusted":"lt-1"}',
  RUNNER_SUBNETS: "subnet-1",
  RUNNER_SECURITY_GROUP_IDS: "sg-runner",
  MAX_RUNNING_VMS: "4",
  MAX_JOB_HOURS_PER_DAY: "40",
  PUSH_DEBOUNCE_SECONDS: "120",
  TARBALL_MAX_MIB: "200",
  DISPATCH_MODE: "live",
  RUNNER_ROLE_ID: ROLE,
};

const brokerToken = () => ({
  token: "ghs_test",
  expires_at: new Date(NOW.getTime() + 3600_000).toISOString(),
  permissions: {},
});

const prEvent = (sha = SHA1) => ({
  kind: "pull_request.synchronize",
  delivery: "d-1",
  repo: REPO,
  sender: { id: 42, login: "alice" },
  pr: {
    number: 7,
    head_sha: sha,
    base_ref: "main",
    head_ref: "t/TASK-000001/3/FND-000010",
    head_repo: "alice/shrincs.review",
    title: "x",
    author_id: 42,
    author_login: "alice",
    state: "open",
    merged: false,
    merge_commit_sha: null,
  },
});

describe("dispatcher live PR verification (SEC-06 / T-10)", () => {
  it.each([
    { name: "closed PR", reply: () => jsonResponse({ number: 7, state: "closed", head: { sha: SHA1 }, base: { ref: "main" } }) },
    { name: "retargeted base_ref", reply: () => jsonResponse({ number: 7, state: "open", head: { sha: SHA1 }, base: { ref: "dev" } }) },
    { name: "superseded head_sha", reply: () => jsonResponse({ number: 7, state: "open", head: { sha: SHA2 }, base: { ref: "main" } }) },
    { name: "missing PR (404)", reply: () => new Response("Not Found", { status: 404 }) },
  ])("rejects $name via live getPr before compareCommits, consumeQuota, or EC2 launch", async ({ reply }) => {
    const table = new MemoryTable({ jobs: ["job_id"] });
    const compute = new FakeCompute();
    const store = new MemoryObjectStore();
    const queue = new MemoryQueue();
    const invoker = new FakeInvoker({ "broker-dispatcher": brokerToken });
    const seenPaths: string[] = [];
    const f = fakeFetch((req: FakeRequest) => {
      seenPaths.push(`${req.method} ${req.url.origin}${req.url.pathname}`);
      if (req.url.origin === GH && req.url.pathname === `/repos/${REPO}/pulls/7`) return reply();
      throw new Error(`unexpected downstream request after live PR gate: ${req.method} ${req.url.toString()}`);
    });
    const h = makeDispatcherHandler(ENV, {
      secrets: new StaticSecrets({ "arn:hmac": HMAC }),
      invoker,
      table,
      compute,
      store,
      queue,
      fetch: f,
      sleep: async () => {},
      now: () => NOW,
      logger: silentLogger,
    });

    // Step 1: initial webhook event debounces onto SQS.
    expect(await h({ Records: [{ messageId: "m1", body: JSON.stringify(prEvent()) }] })).toEqual({ batchItemFailures: [] });
    const [delayed] = await queue.receive("https://sqs/jobs");
    expect(delayed).toBeDefined();

    // Step 2: debounced delivery queries live PR state and rejects before compare/quota/EC2.
    expect(await h({ Records: [{ messageId: "m2", body: delayed!.body }] })).toEqual({ batchItemFailures: [] });
    expect(seenPaths).toEqual([`GET ${GH}/repos/${REPO}/pulls/7`]);
    expect(compute.instances.size).toBe(0);
    expect(await table.get("jobs", { job_id: jobId(7, "harness-untrusted", SHA1) })).toBeUndefined();
  });

  it("rejects on-demand requeue via live getPr when PR is closed or retargeted", async () => {
    const table = new MemoryTable({ jobs: ["job_id"] });
    const compute = new FakeCompute();
    const store = new MemoryObjectStore();
    const queue = new MemoryQueue();
    const invoker = new FakeInvoker({ "broker-dispatcher": brokerToken });
    const parentId = jobId(7, "harness-untrusted", SHA1);
    const parentRow: JobRecord = {
      kind: "job",
      job_id: parentId,
      pr: 7,
      head_sha: SHA1,
      job_type: "harness-untrusted",
      author_id: 42,
      market: "spot",
      attempt: 1,
      state: "FAILED",
      requeued: true,
      created_at: NOW.toISOString(),
      expires_at: 0,
      evidence_dirs: ["findings/FND-000010/evidence"],
    };
    await table.put("jobs", { ...parentRow });

    let liveResp = () => jsonResponse({ number: 7, state: "open", head: { sha: SHA1 }, base: { ref: "other-branch" } });
    const seenPaths: string[] = [];
    const f = fakeFetch((req: FakeRequest) => {
      seenPaths.push(req.url.pathname);
      if (req.url.origin === GH && req.url.pathname === `/repos/${REPO}/pulls/7`) return liveResp();
      throw new Error(`unexpected downstream request: ${req.url.toString()}`);
    });
    const h = makeDispatcherHandler(ENV, {
      secrets: new StaticSecrets({ "arn:hmac": HMAC }),
      invoker,
      table,
      compute,
      store,
      queue,
      fetch: f,
      sleep: async () => {},
      now: () => NOW,
      logger: silentLogger,
    });

    const requeueBody = JSON.stringify({ type: "requeue", job_id: parentId, market: "on-demand" });
    expect(await h({ Records: [{ messageId: "rq-1", body: requeueBody }] })).toEqual({ batchItemFailures: [] });
    expect(compute.instances.size).toBe(0);

    liveResp = () => jsonResponse({ number: 7, state: "closed", head: { sha: SHA1 }, base: { ref: "main" } });
    expect(await h({ Records: [{ messageId: "rq-2", body: requeueBody }] })).toEqual({ batchItemFailures: [] });
    expect(compute.instances.size).toBe(0);
    expect(seenPaths).toEqual([`/repos/${REPO}/pulls/7`, `/repos/${REPO}/pulls/7`]);
  });
});
