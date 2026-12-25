// Two-VM BuildVM -> ChkVM proof verification orchestration tests (T-12, T-18).
// Verifies that `lean-build` and `rocq-build` NEVER emit passing proof attestations or `conclusion: "success"`,
// that `result-collector` enqueues `checker-dispatch` (or fails closed), that `dispatcher` launches `lean-check` /
// `rocq-check` on `role = "checker"` launch templates with `shrincs:role = "checker"` without charging quota twice,
// and that `result-collector` accepts passing checker results ONLY from `role: "checker"` DynamoDB records.
import { createHash } from "node:crypto";
import { ReadableStream } from "node:stream/web";
import { zstdCompressSync } from "node:zlib";
import { describe, expect, it } from "vitest";
import { Dispatcher, parseMessage } from "../dispatcher/handler.ts";
import { instanceKey, jobId, type CheckerDispatchMessage, type JobRecord } from "../dispatcher/jobs.ts";
import type { DispatcherDeps, QuotaConsumeRequest, RunInstancesRequest } from "../dispatcher/ports.ts";
import { silentLogger } from "../lib/env.ts";
import { FakeInvoker, MemoryObjectStore, MemoryQueue, MemoryTable, StaticSecrets, fakeFetch, jsonResponse } from "../lib/fakes.ts";
import { Collector } from "../result-collector/handler.ts";
import { makeCollectorHandler } from "../result-collector/main.ts";
import type { CollectorDeps, CreateCheckRunParams, ExecutionAttestedPayload, UpdateCheckRunParams } from "../result-collector/ports.ts";
import { writeTar } from "../result-collector/result.ts";
import { Clock, FakeJobsTable } from "./dispatcher-fakes.ts";

const ROLE = "AROAEXAMPLEROLEID0001";
const SHA = "a".repeat(40);
const CONTENT_HASH = "b".repeat(64);
const TARBALL_BYTES = Buffer.from("synthetic-proof-tarball-payload");
const TARBALL_SHA256 = createHash("sha256").update(TARBALL_BYTES).digest("hex");
const BUILD_IID = "i-00000000000000001";
const CHECKER_IID = "i-00000000000000002";

function makeArchive(instanceId: string, jobType: string, status: "passed" | "failed" | "error" = "passed", exitCode = status === "passed" ? 0 : 1): Uint8Array {
  const manifest = Buffer.from(JSON.stringify({
    schema: "shrincs-result-1",
    instance_id: instanceId,
    job_type: jobType,
    status,
    exit_code: exitCode,
    duration_s: 19,
    toolchain_digest: "sha256:proof-toolchain",
  }));
  return new Uint8Array(zstdCompressSync(writeTar([["manifest.json", manifest], ["log.txt", Buffer.from("kernel ok\n")]])));
}

function s3ResultEvent(instanceId: string, bucket = "results-b") {
  return { Records: [{ s3: { bucket: { name: bucket }, object: { key: `results/${ROLE}:${instanceId}/result.tar.zst`, size: 256 } } }] };
}

function buildRecord(jobType: "lean-build" | "rocq-build", extra: Partial<JobRecord> = {}): JobRecord {
  const id = jobId(14, jobType, SHA);
  return {
    kind: "job",
    job_id: id,
    pr: 14,
    head_sha: SHA,
    job_type: jobType,
    role: "job",
    author_id: 77,
    market: "spot",
    attempt: 1,
    state: "RUNNING",
    created_at: "2026-12-19T12:00:00Z",
    started_at: "2026-12-19T12:01:00Z",
    instance_id: BUILD_IID,
    check_run_id: 301,
    input_key: `jobs/${ROLE}:${BUILD_IID}/input.tar.gz`,
    input_sha256: TARBALL_SHA256,
    object_id: "PRF-000042",
    content_hash: CONTENT_HASH,
    day: "2026-12-19",
    expires_at: 0,
    ...extra,
  };
}

function checkerRecord(jobType: "lean-check" | "rocq-check", extra: Partial<JobRecord> = {}): JobRecord {
  const id = jobId(14, jobType, SHA);
  return {
    kind: "job",
    job_id: id,
    pr: 14,
    head_sha: SHA,
    job_type: jobType,
    role: "checker",
    parent_job_id: jobId(14, jobType === "lean-check" ? "lean-build" : "rocq-build", SHA),
    author_id: 77,
    market: "spot",
    attempt: 1,
    state: "RUNNING",
    created_at: "2026-12-19T12:05:00Z",
    started_at: "2026-12-19T12:06:00Z",
    instance_id: CHECKER_IID,
    check_run_id: 301,
    input_key: `jobs/${ROLE}:${CHECKER_IID}/input.tar.gz`,
    input_sha256: TARBALL_SHA256,
    object_id: "PRF-000042",
    content_hash: CONTENT_HASH,
    day: "2026-12-19",
    expires_at: 0,
    ...extra,
  };
}

async function setupCollector(
  records: JobRecord[],
  archives: Record<string, Uint8Array>,
  opts: { wireEnqueue?: boolean; enqueueError?: Error } = {},
) {
  const jobs = new FakeJobsTable();
  for (const r of records) {
    await jobs.putItem(r);
    if (r.instance_id) {
      await jobs.putItem({ kind: "instance", job_id: instanceKey(r.instance_id), target: r.job_id, expires_at: 0 });
    }
  }
  const clock = new Clock(Date.parse("2026-12-19T12:10:00Z"));
  const created: CreateCheckRunParams[] = [];
  const updated: [number, UpdateCheckRunParams][] = [];
  const attested: Array<{ event: ExecutionAttestedPayload; deliveryKey: string }> = [];
  const enqueued: CheckerDispatchMessage[] = [];
  let nextCheck = 600;
  const deps: CollectorDeps = {
    config: {
      runnerRoleId: ROLE,
      resultsBucket: "results-b",
      artifactsBucket: "artifacts-b",
      artifactsBaseUrl: "https://artifacts.shrincs.review",
      repo: "shrincsnet/shrincs.review",
      resultMaxBytes: 1024 * 1024,
      unpackedMaxBytes: 4 * 1024 * 1024,
      logMaxBytes: 64 * 1024,
    },
    jobs,
    s3: {
      getObject: async (r) => {
        const bytes = archives[r.Key];
        if (!bytes) throw new Error(`missing archive ${r.Key}`);
        return bytes;
      },
      putObject: async () => {},
    },
    checks: {
      createCheckRun: async (p) => {
        created.push(p);
        return { id: ++nextCheck };
      },
      updateCheckRun: async (id, p) => {
        updated.push([id, p]);
      },
    },
    api: {
      postEvent: async (event, deliveryKey) => {
        attested.push({ event, deliveryKey });
      },
    },
    ...(opts.wireEnqueue !== false
      ? {
        enqueueChecker: async (msg) => {
          if (opts.enqueueError) throw opts.enqueueError;
          enqueued.push(msg);
        },
      }
      : {}),
    now: clock.now,
    log: () => {},
  };
  return { collector: new Collector(deps), jobs, created, updated, attested, enqueued, clock };
}

function setupDispatcher(opts: {
  jobs?: FakeJobsTable;
  s3Objects?: Record<string, Buffer>;
  tarball?: Buffer;
  prState?: string;
  mode?: "live" | "quarantine";
  s3GetDenied?: boolean;
} = {}) {
  const jobs = opts.jobs ?? new FakeJobsTable();
  const clock = new Clock(Date.parse("2026-12-19T12:10:00Z"));
  const runCalls: RunInstancesRequest[] = [];
  const terminated: string[] = [];
  const quotaCalls: QuotaConsumeRequest[] = [];
  const stagedBinary: Array<{ Key: string; sha256: string; bytes: number }> = [];
  const stagedText: Array<{ Key: string; Body: string }> = [];
  const collectorCalls: Record<string, unknown>[] = [];
  const sentSqs: Array<{ body: unknown; delay: number }> = [];
  const s3Objects: Record<string, Buffer> = { ...(opts.s3Objects ?? {}) };
  let iid = 0;

  const deps: DispatcherDeps = {
    config: {
      mode: opts.mode ?? "live",
      stagingBucket: "staging-b",
      runnerRoleId: ROLE,
      launchTemplates: {
        "lean-build": "lt-lean-build",
        "rocq-build": "lt-rocq-build",
        "lean-check": "lt-lean-check",
        "rocq-check": "lt-rocq-check",
      },
      subnets: ["subnet-a"],
      securityGroupIds: ["sg-runner"],
      maxRunningVms: 4,
      maxJobHoursPerDay: 40,
      debounceSeconds: 120,
      tarballMaxBytes: 10 * 1024 * 1024,
      enabledJobTypes: ["lean-build", "rocq-build"],
      baseRef: "main",
      contentRepo: "shrincsnet/shrincs.review",
      capRetrySeconds: 300,
      maxDeferrals: 24,
      testPersonIds: [],
    },
    github: {
      getPr: async () => ({ state: opts.prState ?? "open", head_sha: SHA, base_ref: "main" }),
      compareCommits: async () => ({
        files: [
          { filename: "proofs/lean/review/Thm.lean", status: "added" },
          { filename: "proofs/registry/PRF-000042.md", status: "added" },
        ],
      }),
      downloadTarballArchive: async () => {
        const bytes = opts.tarball ?? TARBALL_BYTES;
        return {
          body: new ReadableStream<Uint8Array>({
            start(c) {
              c.enqueue(bytes);
              c.close();
            },
          }),
          contentLength: bytes.byteLength,
        };
      },
      getFileText: async () => "---\nid: PRF-000042\n---\nproof\n",
    },
    api: {
      consumeQuota: async (req) => {
        quotaCalls.push(req);
        return { job_id: req.job_id, allowed: true, reason: "ok", remaining: 4 };
      },
    },
    jobs,
    ec2: {
      runInstances: async (req) => {
        runCalls.push(req);
        return { InstanceId: `i-${String(++iid).padStart(17, "0")}` };
      },
      terminateInstances: async (ids) => {
        terminated.push(...ids);
      },
    },
    s3: {
      putObject: async (r) => {
        const chunks: Buffer[] = [];
        for await (const c of r.Body) chunks.push(Buffer.from(c));
        const buf = Buffer.concat(chunks);
        s3Objects[r.Key] = buf;
        stagedBinary.push({ Key: r.Key, sha256: createHash("sha256").update(buf).digest("hex"), bytes: buf.byteLength });
      },
      putObjectText: async (r) => {
        stagedText.push({ Key: r.Key, Body: r.Body });
      },
      getObjectStream: async (r) => {
        if (opts.s3GetDenied) {
          const e = new Error("AccessDenied");
          e.name = "AccessDenied";
          throw e;
        }
        const buf = s3Objects[r.Key];
        if (!buf) return undefined;
        return {
          Body: new ReadableStream<Uint8Array>({
            start(c) {
              c.enqueue(buf);
              c.close();
            },
          }),
          ContentLength: buf.byteLength,
        };
      },
    },
    sqs: {
      sendMessage: async (m) => {
        sentSqs.push({ body: JSON.parse(m.MessageBody), delay: m.DelaySeconds });
      },
    },
    lambda: {
      invokeCollector: async (p) => {
        collectorCalls.push(p);
      },
    },
    now: clock.now,
    log: () => {},
  };

  return { dispatcher: new Dispatcher(deps), deps, jobs, runCalls, terminated, quotaCalls, stagedBinary, stagedText, collectorCalls, sentSqs, s3Objects };
}

describe("Two-VM BuildVM -> ChkVM proof verification (T-12, T-18)", () => {
  it("lean-build passing NEVER emits a passing proof attestation or success verdict and enqueues lean-check", async () => {
    const rec = buildRecord("lean-build");
    const key = `results/${ROLE}:${BUILD_IID}/result.tar.zst`;
    const { collector, jobs, updated, attested, enqueued } = await setupCollector([rec], { [key]: makeArchive(BUILD_IID, "lean-build", "passed") });

    expect(await collector.handle(s3ResultEvent(BUILD_IID))).toEqual([`checker-queued:${rec.job_id}`]);

    // Never emit passing attestation from BuildVM.
    expect(attested).toEqual([]);

    // Enqueued checker-dispatch for lean-check with verified input & authoritative metadata.
    expect(enqueued).toEqual([
      {
        kind: "checker-dispatch",
        build_job_id: rec.job_id,
        checker_type: "lean-check",
        pr: 14,
        head_sha: SHA,
        author_id: 77,
        check_run_id: 301,
        input_key: `jobs/${ROLE}:${BUILD_IID}/input.tar.gz`,
        input_sha256: TARBALL_SHA256,
        object_id: "PRF-000042",
        content_hash: CONTENT_HASH,
      },
    ]);

    // PR check run stays in_progress (never conclusion: "success").
    expect(updated).toHaveLength(1);
    expect(updated[0]![0]).toBe(301);
    expect(updated[0]![1].status).toBe("in_progress");
    expect(updated[0]![1].conclusion).toBeUndefined();
    expect(updated[0]![1].output.summary).toContain("ChkVM");
    expect(updated[0]![1].output.summary).toContain("lean-check");

    const row = jobs.job(rec.job_id);
    expect(row.state).toBe("DONE");
    expect(row.conclusion).toBeUndefined();
    expect(row.reason).toBe("checker-queued");
    expect(row.checker_job_id).toBe(jobId(14, "lean-check", SHA));
    expect(row.checker_dispatched_at).toBeDefined();
  });

  it("rocq-build passing NEVER emits a passing proof attestation or success verdict and enqueues rocq-check", async () => {
    const rec = buildRecord("rocq-build");
    const key = `results/${ROLE}:${BUILD_IID}/result.tar.zst`;
    const { collector, jobs, updated, attested, enqueued } = await setupCollector([rec], { [key]: makeArchive(BUILD_IID, "rocq-build", "passed") });

    expect(await collector.handle(s3ResultEvent(BUILD_IID))).toEqual([`checker-queued:${rec.job_id}`]);
    expect(attested).toEqual([]);
    expect(enqueued).toHaveLength(1);
    expect(enqueued[0]).toMatchObject({
      kind: "checker-dispatch",
      build_job_id: rec.job_id,
      checker_type: "rocq-check",
      pr: 14,
      head_sha: SHA,
      object_id: "PRF-000042",
      content_hash: CONTENT_HASH,
    });
    expect(updated[0]![1].status).toBe("in_progress");
    expect(updated[0]![1].conclusion).toBeUndefined();
    expect(jobs.job(rec.job_id).conclusion).toBeUndefined();
  });

  it("fails closed when enqueueChecker is unwired or throws (never posts conclusion: success or passing attestation)", async () => {
    const recUnwired = buildRecord("lean-build");
    const key = `results/${ROLE}:${BUILD_IID}/result.tar.zst`;
    const unwired = await setupCollector([recUnwired], { [key]: makeArchive(BUILD_IID, "lean-build", "passed") }, { wireEnqueue: false });
    await unwired.collector.handle(s3ResultEvent(BUILD_IID));
    expect(unwired.attested).toEqual([]);
    expect(unwired.updated[0]![1]).toMatchObject({ status: "completed", conclusion: "failure" });
    expect(unwired.jobs.job(recUnwired.job_id)).toMatchObject({
      state: "FAILED",
      conclusion: "failure",
      reason: "checker-dispatch-unconfigured",
    });

    const recErr = buildRecord("rocq-build");
    const failed = await setupCollector([recErr], { [key]: makeArchive(BUILD_IID, "rocq-build", "passed") }, { enqueueError: new Error("sqs down") });
    expect(await failed.collector.handle(s3ResultEvent(BUILD_IID))).toEqual([`checker-dispatch-failed:${recErr.job_id}`]);
    expect(failed.attested).toEqual([]);
    expect(failed.updated[0]![1]).toMatchObject({ status: "completed", conclusion: "failure" });
    expect(failed.jobs.job(recErr.job_id)).toMatchObject({
      state: "FAILED",
      conclusion: "failure",
      reason: "checker-dispatch-failed",
    });
  });

  it("lean-build failing does not enqueue ChkVM and completes check run with failure", async () => {
    const rec = buildRecord("lean-build");
    const key = `results/${ROLE}:${BUILD_IID}/result.tar.zst`;
    const { collector, updated, attested, enqueued } = await setupCollector([rec], { [key]: makeArchive(BUILD_IID, "lean-build", "failed", 1) });
    expect(await collector.handle(s3ResultEvent(BUILD_IID))).toEqual([`collected:${rec.job_id}`]);
    expect(enqueued).toEqual([]);
    expect(updated[0]![1]).toMatchObject({ status: "completed", conclusion: "failure" });
    // Failing attestation may be recorded, never a passing one.
    expect(attested).toHaveLength(1);
    expect(attested[0]!.event.status).toBe("failed");
  });

  it("dispatcher launches lean-check and rocq-check on checker launch templates with shrincs:role=checker and zero second quota charge", async () => {
    for (const [buildType, checkerType, expectedTemplate] of [
      ["lean-build", "lean-check", "lt-lean-check"],
      ["rocq-build", "rocq-check", "lt-rocq-check"],
    ] as const) {
      const parent = buildRecord(buildType);
      const jobs = new FakeJobsTable();
      await jobs.putItem(parent);
      const { dispatcher, runCalls, quotaCalls, stagedBinary, stagedText, collectorCalls } = setupDispatcher({
        jobs,
        s3Objects: { [`jobs/${ROLE}:${BUILD_IID}/input.tar.gz`]: TARBALL_BYTES },
      });

      const rawBody = JSON.stringify({
        kind: "checker-dispatch",
        build_job_id: parent.job_id,
        checker_type: checkerType,
        pr: 14,
        head_sha: SHA,
        input_key: parent.input_key,
        input_sha256: TARBALL_SHA256,
        object_id: "PRF-000042",
        content_hash: CONTENT_HASH,
      });
      const parsed = parseMessage(rawBody);
      expect(parsed).toMatchObject({ kind: "checker-dispatch", checker_type: checkerType, build_job_id: parent.job_id });

      const expectedCheckerId = jobId(14, checkerType, SHA);
      expect(await dispatcher.handle(parsed!)).toEqual([`launched:${expectedCheckerId}`]);

      // Zero contributor quota calls for ChkVM.
      expect(quotaCalls).toEqual([]);

      // Launched with the checker launch template and shrincs:role = checker on both instance and volume tags.
      expect(runCalls).toHaveLength(1);
      expect(runCalls[0]!.LaunchTemplate.LaunchTemplateId).toBe(expectedTemplate);
      for (const spec of runCalls[0]!.TagSpecifications) {
        expect(spec.Tags).toContainEqual({ Key: "shrincs:role", Value: "checker" });
        expect(spec.Tags).toContainEqual({ Key: "shrincs:job-type", Value: checkerType });
      }

      // Verified input archive staged & job.json written with checker job_type.
      expect(stagedBinary).toHaveLength(1);
      expect(stagedBinary[0]!.sha256).toBe(TARBALL_SHA256);
      expect(stagedText).toHaveLength(1);
      const jobJson = JSON.parse(stagedText[0]!.Body);
      expect(jobJson).toMatchObject({
        schema: "shrincs-job-1",
        job_id: expectedCheckerId,
        job_type: checkerType,
        timeout_minutes: 90,
        object_id: "PRF-000042",
        content_hash: CONTENT_HASH,
        evidence_dirs: [],
        test: null,
      });

      // DynamoDB checker row records role: "checker" and parent_job_id.
      const checkerRow = jobs.job(expectedCheckerId);
      expect(checkerRow).toMatchObject({
        job_id: expectedCheckerId,
        job_type: checkerType,
        role: "checker",
        parent_job_id: parent.job_id,
        check_run_id: 301,
        object_id: "PRF-000042",
        content_hash: CONTENT_HASH,
        state: "RUNNING",
      });
      expect(collectorCalls).toEqual([{ type: "job-started", instance_id: checkerRow.instance_id }]);
    }
  });

  it("dispatcher falls back to GitHub tarball when live IAM denies staging s3:GetObject, still enforcing input_sha256", async () => {
    const parent = buildRecord("lean-build");
    const jobs = new FakeJobsTable();
    await jobs.putItem(parent);

    // Matching SHA-256 succeeds via GitHub fallback.
    const ok = setupDispatcher({ jobs, s3GetDenied: true, tarball: TARBALL_BYTES });
    const msg: CheckerDispatchMessage = {
      kind: "checker-dispatch",
      build_job_id: parent.job_id,
      checker_type: "lean-check",
      pr: 14,
      head_sha: SHA,
      input_key: parent.input_key,
      input_sha256: TARBALL_SHA256,
      object_id: "PRF-000042",
      content_hash: CONTENT_HASH,
    };
    expect(await ok.dispatcher.handle(msg)).toEqual([`launched:${jobId(14, "lean-check", SHA)}`]);

    // Mismatched bytes abort with fixture-mismatch and terminate the checker VM.
    const jobs2 = new FakeJobsTable();
    await jobs2.putItem(parent);
    const tampered = setupDispatcher({ jobs: jobs2, s3GetDenied: true, tarball: Buffer.from("tampered-bytes") });
    expect(await tampered.dispatcher.handle(msg)).toEqual(["failed:fixture-mismatch"]);
    expect(tampered.terminated).toHaveLength(1);
    expect(tampered.stagedText).toEqual([]);
  });

  it("result-collector accepts passing lean-check/rocq-check ONLY from role: checker records and rejects forged role: job records", async () => {
    for (const checkerType of ["lean-check", "rocq-check"] as const) {
      // Legitimate role: "checker" record -> emits passing attestation and marks check run success.
      const valid = checkerRecord(checkerType);
      const key = `results/${ROLE}:${CHECKER_IID}/result.tar.zst`;
      const ok = await setupCollector([valid], { [key]: makeArchive(CHECKER_IID, checkerType, "passed") });
      expect(await ok.collector.handle(s3ResultEvent(CHECKER_IID))).toEqual([`collected:${valid.job_id}`]);
      expect(ok.updated[0]![1]).toMatchObject({ status: "completed", conclusion: "success" });
      expect(ok.attested).toHaveLength(1);
      expect(ok.attested[0]!.event).toMatchObject({
        type: "execution.attested",
        object: "PRF-000042",
        content_hash: CONTENT_HASH,
        job_type: checkerType,
        status: "passed",
        exit_code: 0,
        check_url: "https://github.com/shrincsnet/shrincs.review/runs/301",
      });

      // Forged record with role: "job" -> rejected fail-closed, ZERO attestations emitted.
      const forgedJob = checkerRecord(checkerType, { role: "job" });
      const badJob = await setupCollector([forgedJob], { [key]: makeArchive(CHECKER_IID, checkerType, "passed") });
      expect(await badJob.collector.handle(s3ResultEvent(CHECKER_IID))).toEqual([`invalid-checker-role:${forgedJob.job_id}`]);
      expect(badJob.attested).toEqual([]);
      expect(badJob.updated[0]![1]).toMatchObject({ status: "completed", conclusion: "failure" });
      expect(badJob.jobs.job(forgedJob.job_id)).toMatchObject({
        state: "FAILED",
        conclusion: "failure",
        reason: "invalid-checker-role",
      });

      // Forged record with missing role -> also rejected fail-closed.
      const forgedMissing = checkerRecord(checkerType, { role: undefined });
      const badMissing = await setupCollector([forgedMissing], { [key]: makeArchive(CHECKER_IID, checkerType, "passed") });
      expect(await badMissing.collector.handle(s3ResultEvent(CHECKER_IID))).toEqual([`invalid-checker-role:${forgedMissing.job_id}`]);
      expect(badMissing.attested).toEqual([]);
      expect(badMissing.updated[0]![1]).toMatchObject({ status: "completed", conclusion: "failure" });
    }
  });

  it("wires JOBS_QUEUE_URL in makeCollectorHandler to enqueue checker-dispatch onto SQS", async () => {
    const table = new MemoryTable({ jobs: ["job_id"] });
    const rec = buildRecord("lean-build");
    await table.put("jobs", { ...(rec as unknown as Record<string, unknown>) });
    await table.put("jobs", { kind: "instance", job_id: instanceKey(BUILD_IID), target: rec.job_id, expires_at: 0 });
    const store = new MemoryObjectStore();
    const key = `results/${ROLE}:${BUILD_IID}/result.tar.zst`;
    await store.put("results-b", key, Buffer.from(makeArchive(BUILD_IID, "lean-build", "passed")));
    const queue = new MemoryQueue();
    const invoker = new FakeInvoker({
      "broker-collector": () => ({ token: "ghs_tok", expires_at: "2026-12-19T14:00:00Z" }),
    });
    const apiEvents: unknown[] = [];
    const patchBodies: Record<string, unknown>[] = [];
    const fetch = fakeFetch((req) => {
      if (req.url.pathname.includes("/check-runs/301") && req.method === "PATCH") {
        patchBodies.push(JSON.parse(req.body));
        return jsonResponse({ id: 301 });
      }
      if (req.url.pathname === "/internal/events") {
        apiEvents.push(JSON.parse(req.body));
        return jsonResponse({ ok: true });
      }
      return undefined;
    });

    const handle = makeCollectorHandler(
      {
        AWS_REGION: "us-east-1",
        CONTENT_REPO: "shrincsnet/shrincs.review",
        BROKER_FUNCTION_NAME: "broker-collector",
        JOBS_TABLE: "jobs",
        RESULTS_BUCKET: "results-b",
        ARTIFACTS_BUCKET: "artifacts-b",
        ARTIFACTS_BASE_URL: "https://artifacts.shrincs.review",
        RESULT_MAX_MIB: "100",
        RUNNER_ROLE_ID: ROLE,
        JOBS_QUEUE_URL: "https://sqs/jobs",
        TASK_API_BASE: "https://api.test",
        INTERNAL_HMAC_SECRET_ARN: "arn:hmac",
        GITHUB_API_BASE: "https://github.test",
      },
      {
        invoker,
        table,
        store,
        secrets: new StaticSecrets({ "arn:hmac": "test-secret" }),
        queue,
        fetch,
        sleep: async () => {},
        logger: silentLogger,
      },
    );

    expect(await handle(s3ResultEvent(BUILD_IID))).toEqual({ out: [`checker-queued:${rec.job_id}`] });
    expect(apiEvents).toEqual([]);
    expect(patchBodies).toHaveLength(1);
    expect(patchBodies[0]).toMatchObject({ status: "in_progress" });
    expect(patchBodies[0]!.conclusion).toBeUndefined();

    const msgs = await queue.receive("https://sqs/jobs");
    expect(msgs).toHaveLength(1);
    expect(JSON.parse(msgs[0]!.body)).toMatchObject({
      kind: "checker-dispatch",
      build_job_id: rec.job_id,
      checker_type: "lean-check",
      pr: 14,
      head_sha: SHA,
      object_id: "PRF-000042",
      content_hash: CONTENT_HASH,
    });
  });
});
