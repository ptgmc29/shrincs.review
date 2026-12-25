// Wave 5B tests: streamed gzipped NDJSON deploy manifest (`state.ndjson.gz`), legacy `state.json`
// migration & CAS safety, and `/tmp` tarball spill with multi-pass stream-factory unpack and cleanup.
import { createHash, generateKeyPairSync, sign, type KeyObject } from "node:crypto";
import { createReadStream, existsSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Readable } from "node:stream";
import { gunzipSync, gzipSync } from "node:zlib";
import * as Cause from "effect/Cause";
import * as Effect from "effect/Effect";
import * as Exit from "effect/Exit";
import * as Fiber from "effect/Fiber";
import * as Latch from "effect/Latch";
import { describe, expect, it, vi } from "vitest";
import { makeLogger } from "../lib/env.ts";
import { FakeCdn, FakeInvoker, MemoryObjectStore, fakeFetch, jsonResponse } from "../lib/fakes.ts";
import { RateLimitedError } from "../lib/github.ts";
import { FULCIO, GITHUB_ACTIONS_ISSUER, IN_TOTO_PAYLOAD_TYPE, IN_TOTO_STATEMENT_V1, SLSA_PROVENANCE_V1, loadTrustedRoots, pae, type TrustedRoot } from "../site-deployer/attestation.ts";
import * as d from "../site-deployer/der.ts";
import { BUNDLE_ASSET, POINTER_ASSET, SITE_ASSET, deploy, type DeployConfig, type DeployDeps, type GithubPort, type ReleaseAsset, type StorePort } from "../site-deployer/handler.ts";
import { downloadCappedToFile, downloadCappedToFileEffect, loadConfig, makeSiteDeployer, uploadPhase } from "../site-deployer/main.ts";
import {
  LEGACY_STATE_KEY_NAME,
  STATE_CONTENT_ENCODING,
  STATE_CONTENT_TYPE,
  STATE_KEY_NAME,
  STATE_SCHEMA_VERSION,
  StateFormatError,
  decodeDeployStateNdjsonGz,
  encodeDeployStateNdjsonGz,
  type DeployState,
} from "../site-deployer/state.ts";
import { DEFAULT_LIMITS, makeTar, readTarGzEntry, scanTarGz, scanTarGzMap, streamSelectedTarGz } from "../site-deployer/untar.ts";

const REPO = "shrincsnet/shrincs.review";
const WORKFLOW = ".github/workflows/site.yml";
const SHA1 = "1111111111111111111111111111111111111111";
const SHA2 = "2222222222222222222222222222222222222222";
const SHA3 = "3333333333333333333333333333333333333333";
const DIGEST1 = "aa".repeat(32);
const T0 = new Date("2026-12-10T12:00:00Z");
const MIN = 60_000;
const YEAR = 365 * 24 * 3600_000;

const ec = () => generateKeyPairSync("ec", { namedCurve: "prime256v1" });
const ECDSA_SHA256 = d.seq(d.oid("1.2.840.10045.4.3.2"));
const dn = (cn?: string) => (cn ? d.seq(d.set(d.seq(d.oid("2.5.4.3"), d.utf8(cn)))) : d.seq());
const ext = (id: string, value: Uint8Array, critical = false) => d.seq(d.oid(id), ...(critical ? [d.bool(true)] : []), d.octets(value));
let serial = 1;

function makeCert(s: {
  subject?: string;
  issuer: string;
  issuerKey: KeyObject;
  publicKey: KeyObject;
  notBefore: Date;
  notAfter: Date;
  ca?: boolean;
  extensions?: Uint8Array[];
}): Uint8Array {
  const exts = [...(s.extensions ?? [])];
  if (s.ca) exts.push(ext("2.5.29.19", d.seq(d.bool(true)), true), ext("2.5.29.15", d.bitString(Uint8Array.of(0x06), 1), true));
  const spki = new Uint8Array(s.publicKey.export({ type: "spki", format: "der" }));
  const tbs = d.seq(d.ctx(0, d.int(2)), d.int(serial++), ECDSA_SHA256, dn(s.issuer), d.seq(d.utcTime(s.notBefore), d.utcTime(s.notAfter)), dn(s.subject), spki, d.ctx(3, d.seq(...exts)));
  return d.seq(tbs, ECDSA_SHA256, d.bitString(new Uint8Array(sign("sha256", tbs, s.issuerKey))));
}

const b64 = (b: Uint8Array | string) => Buffer.from(b).toString("base64");
const sha256hex = (b: Uint8Array | string) => createHash("sha256").update(b).digest("hex");

function makeCa(cn: string) {
  const root = ec();
  const inter = ec();
  const rootDer = makeCert({ subject: `${cn} root`, issuer: `${cn} root`, issuerKey: root.privateKey, publicKey: root.publicKey, notBefore: new Date(T0.getTime() - YEAR), notAfter: new Date(T0.getTime() + YEAR), ca: true });
  const interDer = makeCert({ subject: `${cn} intermediate`, issuer: `${cn} root`, issuerKey: root.privateKey, publicKey: inter.publicKey, notBefore: new Date(T0.getTime() - YEAR), notAfter: new Date(T0.getTime() + YEAR), ca: true });
  return { cn, root, inter, rootDer, interDer };
}

const FULCIO_CA = makeCa("stream-fulcio");
const TSA = makeCa("stream-tsa");
const TSA_LEAF = ec();
const TSA_LEAF_DER = makeCert({ subject: "stream-tsa signer", issuer: "stream-tsa intermediate", issuerKey: TSA.inter.privateKey, publicKey: TSA_LEAF.publicKey, notBefore: new Date(T0.getTime() - YEAR), notAfter: new Date(T0.getTime() + YEAR) });

const TRUSTED: TrustedRoot = {
  mediaType: "application/vnd.dev.sigstore.trustedroot+json;version=0.1",
  certificateAuthorities: [{ certChain: { certificates: [{ rawBytes: b64(FULCIO_CA.interDer) }, { rawBytes: b64(FULCIO_CA.rootDer) }] }, validFor: { start: "2025-01-01T00:00:00Z" } }],
  timestampAuthorities: [{ certChain: { certificates: [{ rawBytes: b64(TSA_LEAF_DER) }, { rawBytes: b64(TSA.interDer) }, { rawBytes: b64(TSA.rootDer) }] }, validFor: { start: "2025-01-01T00:00:00Z" } }],
  tlogs: [],
};
const ROOTS = loadTrustedRoots([TRUSTED]);

function rfc3161(signature: Uint8Array, at: Date): Uint8Array {
  const sha256 = d.seq(d.oid("2.16.840.1.101.3.4.2.1"));
  const tstInfo = d.seq(d.int(1), d.oid("1.3.6.1.4.1.99999.1"), d.seq(sha256, d.octets(createHash("sha256").update(signature).digest())), d.int(serial++), d.generalizedTime(at));
  const attrs = [d.seq(d.oid("1.2.840.113549.1.9.3"), d.set(d.oid("1.2.840.113549.1.9.16.1.4"))), d.seq(d.oid("1.2.840.113549.1.9.4"), d.set(d.octets(createHash("sha256").update(tstInfo).digest())))];
  const sig = new Uint8Array(sign("sha256", d.tlv(0x31, ...attrs), TSA_LEAF.privateKey));
  const signerInfo = d.seq(d.int(1), d.seq(dn("stream-tsa intermediate"), d.int(1)), sha256, d.tlv(0xa0, ...attrs), ECDSA_SHA256, d.octets(sig));
  const signedData = d.seq(d.int(3), d.set(sha256), d.seq(d.oid("1.2.840.113549.1.9.16.1.4"), d.ctx(0, d.octets(tstInfo))), d.set(signerInfo));
  return d.seq(d.oid("1.2.840.113549.1.7.2"), d.ctx(0, signedData));
}

function makeBundle(digest: string, sha: string, runId: number, signedAt = T0): string {
  const key = ec();
  const signer = `https://github.com/${REPO}/${WORKFLOW}@refs/heads/main`;
  const leafDer = makeCert({
    issuer: `${FULCIO_CA.cn} intermediate`,
    issuerKey: FULCIO_CA.inter.privateKey,
    publicKey: key.publicKey,
    notBefore: new Date(signedAt.getTime() - MIN),
    notAfter: new Date(signedAt.getTime() + 10 * MIN),
    extensions: [
      ext("2.5.29.15", d.bitString(Uint8Array.of(0x80), 7), true),
      ext("2.5.29.37", d.seq(d.oid("1.3.6.1.5.5.7.3.3"))),
      ext("2.5.29.17", d.seq(d.tlv(0x86, new TextEncoder().encode(signer))), true),
      ext(FULCIO.issuer, d.utf8(GITHUB_ACTIONS_ISSUER)),
      ext(FULCIO.buildSignerUri, d.utf8(signer)),
      ext(FULCIO.runnerEnvironment, d.utf8("github-hosted")),
      ext(FULCIO.sourceRepositoryUri, d.utf8(`https://github.com/${REPO}`)),
      ext(FULCIO.sourceRepositoryDigest, d.utf8(sha)),
      ext(FULCIO.sourceRepositoryRef, d.utf8("refs/heads/main")),
      ext(FULCIO.buildConfigUri, d.utf8(signer)),
      ext(FULCIO.buildTrigger, d.utf8("push")),
      ext(FULCIO.runInvocationUri, d.utf8(`https://github.com/${REPO}/actions/runs/${runId}/attempts/1`)),
    ],
  });
  const statement = {
    _type: IN_TOTO_STATEMENT_V1,
    subject: [{ name: SITE_ASSET, digest: { sha256: digest } }],
    predicateType: SLSA_PROVENANCE_V1,
    predicate: {
      buildDefinition: {
        buildType: "https://actions.github.io/buildtypes/workflow/v1",
        externalParameters: { workflow: { ref: "refs/heads/main", repository: `https://github.com/${REPO}`, path: WORKFLOW } },
        resolvedDependencies: [{ uri: `git+https://github.com/${REPO}@refs/heads/main`, digest: { gitCommit: sha } }],
      },
    },
  };
  const payload = Buffer.from(JSON.stringify(statement));
  const sig = new Uint8Array(sign("sha256", pae(IN_TOTO_PAYLOAD_TYPE, payload), key.privateKey));
  const vm = { certificate: { rawBytes: b64(leafDer) }, tlogEntries: [], timestampVerificationData: { rfc3161Timestamps: [{ signedTimestamp: b64(rfc3161(sig, signedAt)) }] } };
  return JSON.stringify({ mediaType: "application/vnd.dev.sigstore.bundle.v0.3+json", verificationMaterial: vm, dsseEnvelope: { payload: b64(payload), payloadType: IN_TOTO_PAYLOAD_TYPE, signatures: [{ sig: b64(sig), keyid: "" }] } });
}

function withTempDir<T>(prefix: string, fn: (dir: string) => Promise<T>): Promise<T> {
  const dir = mkdtempSync(join(tmpdir(), prefix));
  return fn(dir).finally(() => rmSync(dir, { recursive: true, force: true }));
}

// ---------------------------------------------------------------- 1. Streamed NDJSON+gzip state codec

describe("state.ndjson.gz streamed NDJSON+gzip codec", () => {
  it("round-trips 120,000 entries without allocating a monolithic JSON string and achieves high gzip compression", async () => {
    const count = 120_000;
    const files = new Map<string, string>();
    for (let i = 0; i < count; i++) {
      const hex = i.toString(16).padStart(64, "0");
      files.set(`findings/F-${String(i).padStart(6, "0")}/index.html`, hex);
    }
    const input: DeployState = {
      sha: SHA1,
      run_id: 9001,
      digest: DIGEST1,
      deployed_at: T0.toISOString(),
      signed_at: T0.toISOString(),
      files,
    };

    const gz = await encodeDeployStateNdjsonGz(input);
    // Uncompressed is ~12.7 MiB (120k * ~106 bytes); gzipped should be well under 3 MiB.
    expect(gz.byteLength).toBeLessThan(3 * 1024 * 1024);

    const decoded = await decodeDeployStateNdjsonGz(gz);
    expect(decoded.sha).toBe(SHA1);
    expect(decoded.run_id).toBe(9001);
    expect(decoded.digest).toBe(DIGEST1);
    expect(decoded.deployed_at).toBe(T0.toISOString());
    expect(decoded.signed_at).toBe(T0.toISOString());
    expect(decoded.files).toBeInstanceOf(Map);
    expect(decoded.files.size).toBe(count);
    expect(decoded.files.get("findings/F-000000/index.html")).toBe("0".repeat(64));
    expect(decoded.files.get("findings/F-060000/index.html")).toBe((60_000).toString(16).padStart(64, "0"));
    expect(decoded.files.get("findings/F-119999/index.html")).toBe((119_999).toString(16).padStart(64, "0"));

    // Verify wire format header (line 1) and entry shape (line 2).
    const firstChunk = gunzipSync(gz).subarray(0, 512).toString("utf8");
    const [line1, line2] = firstChunk.split("\n");
    expect(JSON.parse(line1!)).toEqual({
      schema: STATE_SCHEMA_VERSION,
      sha: SHA1,
      digest: DIGEST1,
      run_id: 9001,
      updated_at: T0.toISOString(),
      deployed_at: T0.toISOString(),
      signed_at: T0.toISOString(),
      file_count: count,
    });
    expect(JSON.parse(line2!)).toEqual(["findings/F-000000/index.html", "0".repeat(64)]);
  });

  it("decodes from a chunked Readable stream with tiny chunks splitting multi-byte UTF-8 paths and lines", async () => {
    const files = new Map<string, string>([
      ["index.html", sha256hex("home")],
      ["café/日本語/index.html", sha256hex("utf8")],
      ["_astro/chunk.js", sha256hex("js")],
    ]);
    const gz = await encodeDeployStateNdjsonGz({
      sha: SHA1,
      run_id: 42,
      digest: DIGEST1,
      deployed_at: T0.toISOString(),
      files,
    });

    function* tinyChunks() {
      for (let i = 0; i < gz.byteLength; i += 7) {
        yield gz.subarray(i, Math.min(i + 7, gz.byteLength));
      }
    }
    const decoded = await decodeDeployStateNdjsonGz(Readable.from(tinyChunks()));
    expect(decoded.signed_at).toBeUndefined();
    expect([...decoded.files.entries()]).toEqual([...files.entries()]);
  });

  it("round-trips an empty file map (file_count: 0) and accepts updated_at without deployed_at", async () => {
    const headerOnly = gzipSync(Buffer.from(`${JSON.stringify({
      schema: 2,
      sha: SHA1,
      digest: DIGEST1,
      run_id: 1,
      updated_at: T0.toISOString(),
      file_count: 0,
    })}\n`));
    const decoded = await decodeDeployStateNdjsonGz(headerOnly);
    expect(decoded.deployed_at).toBe(T0.toISOString());
    expect(decoded.files.size).toBe(0);
  });

  it("rejects corrupt, truncated, or structurally invalid state.ndjson.gz payloads with StateFormatError", async () => {
    const valid = await encodeDeployStateNdjsonGz({
      sha: SHA1,
      run_id: 10,
      digest: DIGEST1,
      deployed_at: T0.toISOString(),
      files: new Map([
        ["a.html", sha256hex("a")],
        ["b.html", sha256hex("b")],
      ]),
    });

    // Empty and non-gzip payloads
    await expect(decodeDeployStateNdjsonGz(new Uint8Array(0))).rejects.toBeInstanceOf(StateFormatError);
    await expect(decodeDeployStateNdjsonGz(Buffer.from("not gzip bytes"))).rejects.toThrow(StateFormatError);
    // Truncated gzip stream
    await expect(decodeDeployStateNdjsonGz(valid.subarray(0, valid.byteLength - 10))).rejects.toThrow(StateFormatError);

    const header = { schema: 2, sha: SHA1, digest: DIGEST1, run_id: 10, updated_at: T0.toISOString(), file_count: 2 };
    const e1 = JSON.stringify(["a.html", sha256hex("a")]);
    const e2 = JSON.stringify(["b.html", sha256hex("b")]);
    const cases: [string, Buffer][] = [
      ["missing trailing newline", gzipSync(Buffer.from(`${JSON.stringify(header)}\n${e1}\n${e2}`))],
      ["fewer entries than file_count", gzipSync(Buffer.from(`${JSON.stringify(header)}\n${e1}\n`))],
      ["more entries than file_count", gzipSync(Buffer.from(`${JSON.stringify({ ...header, file_count: 1 })}\n${e1}\n${e2}\n`))],
      ["duplicate path", gzipSync(Buffer.from(`${JSON.stringify(header)}\n${e1}\n${e1}\n`))],
      ["wrong schema version", gzipSync(Buffer.from(`${JSON.stringify({ ...header, schema: 1, file_count: 0 })}\n`))],
      ["bad sha in header", gzipSync(Buffer.from(`${JSON.stringify({ ...header, sha: "not-a-sha", file_count: 0 })}\n`))],
      ["bad entry tuple length", gzipSync(Buffer.from(`${JSON.stringify({ ...header, file_count: 1 })}\n["a.html"]\n`))],
      ["bad entry sha256", gzipSync(Buffer.from(`${JSON.stringify({ ...header, file_count: 1 })}\n["a.html","xyz"]\n`))],
      ["corrupt entry JSON", gzipSync(Buffer.from(`${JSON.stringify({ ...header, file_count: 1 })}\n{not json\n`))],
      ["empty entry line", gzipSync(Buffer.from(`${JSON.stringify({ ...header, file_count: 1 })}\n\n`))],
      ["oversized line", gzipSync(Buffer.from(`${JSON.stringify({ ...header, file_count: 1 })}\n["${"a".repeat(20_000)}","${sha256hex("a")}"]\n`))],
      ["invalid UTF-8", gzipSync(Buffer.from([0xff, 0xfe, 0x0a]))],
    ];
    for (const [label, payload] of cases) {
      await expect(decodeDeployStateNdjsonGz(payload), label).rejects.toBeInstanceOf(StateFormatError);
    }
  });
});

// ---------------------------------------------------------------- 2. Legacy state.json migration & CAS

describe("legacy state.json -> state.ndjson.gz migration and CAS safety", () => {
  const CFG: DeployConfig = { repo: REPO, sitePrefix: "site/", releaseTag: "site-current", workflowPath: WORKFLOW };
  const now = () => T0;

  class FakeGithub implements GithubPort {
    assets = new Map<string, Uint8Array>();
    status: Record<string, "ahead" | "behind" | "identical" | "diverged"> = {};
    async getRelease() {
      return { assets: [...this.assets.entries()].map(([name, b], i): ReleaseAsset => ({ id: i + 1, name, size: b.length, uploader: "github-actions[bot]" })) };
    }
    async downloadAsset(a: ReleaseAsset) {
      return this.assets.get(a.name)!;
    }
    async compare(base: string, head: string) {
      return this.status[`${base}...${head}`] ?? "diverged";
    }
    publish(sha: string, runId: number, files: Record<string, string>) {
      const tgz = gzipSync(makeTar(Object.entries(files).map(([name, body]) => ({ name: `./${name}`, body }))));
      const digest = sha256hex(tgz);
      this.assets.set(SITE_ASSET, tgz);
      this.assets.set(BUNDLE_ASSET, Buffer.from(makeBundle(digest, sha, runId)));
      this.assets.set(POINTER_ASSET, Buffer.from(JSON.stringify({ sha, run_id: runId, digest: `sha256:${digest}` })));
      return digest;
    }
  }

  class TrackingStore implements StorePort {
    objects = new Map<string, { body: Uint8Array; contentType?: string; contentEncoding?: string; etag: string }>();
    getCalls: string[] = [];
    putStateCalls: { key: string; ifMatch: string | undefined; opts?: { contentType?: string; contentEncoding?: string } }[] = [];
    listCalls = 0;
    private n = 0;
    async get(key: string) {
      this.getCalls.push(key);
      const o = this.objects.get(key);
      return o ? { body: o.body, etag: o.etag } : undefined;
    }
    async putState(
      key: string,
      body: string | Uint8Array,
      ifMatch: string | undefined,
      opts?: { contentType?: string; contentEncoding?: string },
    ) {
      this.putStateCalls.push({ key, ifMatch, opts });
      const cur = this.objects.get(key);
      if (ifMatch === undefined ? cur !== undefined : cur?.etag !== ifMatch) {
        throw new Error("PreconditionFailed");
      }
      this.objects.set(key, {
        body: Buffer.from(body),
        contentType: opts?.contentType,
        contentEncoding: opts?.contentEncoding,
        etag: `e${++this.n}`,
      });
    }
    async list(prefix: string) {
      this.listCalls++;
      return [...this.objects.keys()].filter((k) => k.startsWith(prefix));
    }
    async put(o: { key: string; body: Uint8Array; contentType: string; cacheControl: string }) {
      this.objects.set(o.key, { body: o.body, contentType: o.contentType, etag: `e${++this.n}` });
    }
    async delete(keys: string[]) {
      for (const k of keys) this.objects.delete(k);
    }
  }

  function setup() {
    const github = new FakeGithub();
    const store = new TrackingStore();
    const cdn = { invalidate: async () => {} };
    const deps: DeployDeps = { github, store, uploadPhase, cdn, roots: ROOTS };
    return { github, store, deps };
  }

  it("seamlessly migrates from legacy state.json -> state.ndjson.gz with If-None-Match:* and uses If-Match thereafter", async () => {
    const s = setup();
    const v1Files = { "index.html": "<h1>v1</h1>", "keep.css": "a{}", "drop.html": "old" };
    const digest1 = s.github.publish(SHA1, 100, v1Files);

    // Seed S3 with pre-upgrade legacy `site/_deploy/state.json` ONLY.
    const legacyState = {
      sha: SHA1,
      run_id: 100,
      digest: digest1,
      deployed_at: T0.toISOString(),
      signed_at: T0.toISOString(),
      files: Object.fromEntries(Object.entries(v1Files).map(([k, v]) => [k, sha256hex(v)])),
    };
    s.store.objects.set(`site/_deploy/${LEGACY_STATE_KEY_NAME}`, {
      body: Buffer.from(`${JSON.stringify(legacyState)}\n`),
      etag: "legacy-etag-1",
    });
    for (const [k, v] of Object.entries(v1Files)) {
      s.store.objects.set(`site/${k}`, { body: Buffer.from(v), etag: "f" });
    }

    // 1. Up-to-date check against legacy state.json returns up-to-date with zero writes.
    expect(await deploy(CFG, s.deps, now)).toEqual({ outcome: "up-to-date", sha: SHA1 });
    expect(s.store.putStateCalls).toEqual([]);

    // 2. Stale run against legacy state.json is still rejected.
    s.github.status[`${SHA1}...${SHA2}`] = "ahead";
    s.github.publish(SHA2, 99, { "index.html": "<h1>v2</h1>", "keep.css": "a{}" });
    expect(await deploy(CFG, s.deps, now)).toMatchObject({ outcome: "rejected", code: "stale-run" });

    // 3. Valid upgrade deploy migrates to state.ndjson.gz without listing S3, using If-None-Match:* (ifMatch=undefined).
    s.github.publish(SHA2, 101, { "index.html": "<h1>v2</h1>", "keep.css": "a{}" });
    const r2 = await deploy(CFG, s.deps, now);
    expect(r2).toMatchObject({ outcome: "deployed", sha: SHA2, uploaded: 1, deleted: 1 });
    expect(s.store.listCalls).toBe(0);
    expect(s.store.objects.has("site/drop.html")).toBe(false);
    expect(s.store.putStateCalls).toEqual([{
      key: `site/_deploy/${STATE_KEY_NAME}`,
      ifMatch: undefined,
      opts: { contentType: STATE_CONTENT_TYPE, contentEncoding: STATE_CONTENT_ENCODING },
    }]);
    const migrated = await decodeDeployStateNdjsonGz(s.store.objects.get(`site/_deploy/${STATE_KEY_NAME}`)!.body);
    expect(migrated.sha).toBe(SHA2);
    expect(migrated.run_id).toBe(101);
    expect([...migrated.files.keys()].sort()).toEqual(["index.html", "keep.css"]);

    // 4. Subsequent deploy reads ONLY state.ndjson.gz (never falls back to state.json) and writes with If-Match.
    const etagAfterMigration = s.store.objects.get(`site/_deploy/${STATE_KEY_NAME}`)!.etag;
    s.store.getCalls = [];
    s.store.putStateCalls = [];
    s.github.status[`${SHA2}...${SHA3}`] = "ahead";
    s.github.publish(SHA3, 102, { "index.html": "<h1>v3</h1>", "keep.css": "a{}" });
    expect(await deploy(CFG, s.deps, now)).toMatchObject({ outcome: "deployed", sha: SHA3, uploaded: 1, deleted: 0 });
    expect(s.store.getCalls).toEqual([`site/_deploy/${STATE_KEY_NAME}`]);
    expect(s.store.putStateCalls).toEqual([{
      key: `site/_deploy/${STATE_KEY_NAME}`,
      ifMatch: etagAfterMigration,
      opts: { contentType: STATE_CONTENT_TYPE, contentEncoding: STATE_CONTENT_ENCODING },
    }]);
  });

  it("enforces If-None-Match:* CAS protection during initial migration when a concurrent run creates state.ndjson.gz", async () => {
    const s = setup();
    const v1Files = { "index.html": "<h1>v1</h1>" };
    const digest1 = s.github.publish(SHA1, 100, v1Files);
    s.store.objects.set(`site/_deploy/${LEGACY_STATE_KEY_NAME}`, {
      body: Buffer.from(JSON.stringify({ sha: SHA1, run_id: 100, digest: digest1, deployed_at: T0.toISOString(), files: { "index.html": sha256hex("<h1>v1</h1>") } })),
      etag: "legacy-1",
    });
    s.github.status[`${SHA1}...${SHA2}`] = "ahead";
    s.github.publish(SHA2, 101, { "index.html": "<h1>v2</h1>" });

    // Simulate a racing deploy creating state.ndjson.gz right before putState runs.
    const origPutState = s.store.putState.bind(s.store);
    s.store.putState = async (key, body, ifMatch, opts) => {
      s.store.objects.set(key, { body: Buffer.from("winner"), etag: "winner-etag" });
      return origPutState(key, body, ifMatch, opts);
    };
    await expect(deploy(CFG, s.deps, now)).rejects.toThrow(/PreconditionFailed/);
  });

  it("fails loudly on corrupt/truncated state.ndjson.gz without falling back to legacy state.json", async () => {
    const s = setup();
    const v1Files = { "index.html": "<h1>v1</h1>" };
    const digest1 = s.github.publish(SHA1, 100, v1Files);
    // Both exist: legacy state.json is valid, but primary state.ndjson.gz is corrupt!
    s.store.objects.set(`site/_deploy/${LEGACY_STATE_KEY_NAME}`, {
      body: Buffer.from(JSON.stringify({ sha: SHA1, run_id: 100, digest: digest1, deployed_at: T0.toISOString(), files: { "index.html": sha256hex("<h1>v1</h1>") } })),
      etag: "legacy-1",
    });
    s.store.objects.set(`site/_deploy/${STATE_KEY_NAME}`, {
      body: Buffer.from("corrupt-gzip-payload"),
      etag: "bad-etag",
    });

    await expect(deploy(CFG, s.deps, now)).rejects.toBeInstanceOf(StateFormatError);
    expect(s.store.getCalls).toEqual([`site/_deploy/${STATE_KEY_NAME}`]);
    expect(s.store.putStateCalls).toEqual([]);
  });
});

// ---------------------------------------------------------------- 3. /tmp tarball spill & stream-factory unpack

describe("/tmp tarball spill and stream-factory unpack", () => {
  it("downloadCappedToFile streams to temp file, hashes SHA-256 on the fly, supports multi-pass reads, and cleans up idempotently", async () => {
    await withTempDir("site-spill-", async (dir) => {
      const archiveBytes = gzipSync(makeTar([
        { name: "./index.html", body: "<h1>spilled</h1>" },
        { name: "./_astro/app.js", body: "console.log('ok');" },
      ]));
      const expectedDigest = sha256hex(archiveBytes);
      const cancel = vi.fn();
      const body = new ReadableStream<Uint8Array>({
        start(controller) {
          // Split across multiple chunks to verify incremental hashing + file writes.
          const mid = Math.floor(archiveBytes.byteLength / 2);
          controller.enqueue(archiveBytes.subarray(0, mid));
          controller.enqueue(archiveBytes.subarray(mid));
          controller.close();
        },
        cancel,
      });

      const spilled = await downloadCappedToFile(body, archiveBytes.byteLength, archiveBytes.byteLength, dir);
      expect(body.locked).toBe(false);
      expect(cancel).not.toHaveBeenCalled();
      expect(spilled.digest).toBe(expectedDigest);
      expect(spilled.bytes).toBe(archiveBytes.byteLength);
      expect(existsSync(spilled.path)).toBe(true);
      expect(readdirSync(dir)).toHaveLength(1);

      // Multi-pass streaming directly from the spilled temp file.
      const scanned = await scanTarGzMap(spilled.source);
      expect(scanned.get("index.html")).toBe(sha256hex("<h1>spilled</h1>"));
      expect(scanned.get("_astro/app.js")).toBe(sha256hex("console.log('ok');"));

      const recordScan = await scanTarGz(spilled.source);
      expect(recordScan["index.html"]).toBe(sha256hex("<h1>spilled</h1>"));

      const extracted: string[] = [];
      for await (const f of streamSelectedTarGz(spilled.source, new Set(["_astro/app.js"]))) {
        extracted.push(`${f.path}:${Buffer.from(f.body).toString("utf8")}`);
      }
      expect(extracted).toEqual(["_astro/app.js:console.log('ok');"]);

      const single = await readTarGzEntry(spilled.source, "index.html");
      expect(Buffer.from(single!).toString("utf8")).toBe("<h1>spilled</h1>");

      await spilled.cleanup();
      expect(existsSync(spilled.path)).toBe(false);
      expect(readdirSync(dir)).toEqual([]);
      // Idempotent second cleanup call.
      await expect(spilled.cleanup()).resolves.toBeUndefined();
    });
  });

  it("downloadCappedToFile enforces declared and streaming caps, cleans up /tmp on error, and handles fiber interruption", async () => {
    await withTempDir("site-spill-err-", async (dir) => {
      // 1. Declared oversize: cancels stream, creates zero files in spillDir.
      const declaredCancel = vi.fn();
      const declaredBody = new ReadableStream<Uint8Array>({ cancel: declaredCancel });
      await expect(downloadCappedToFile(declaredBody, 11, 10, dir)).rejects.toThrow("download: 11 bytes exceeds the 10-byte cap");
      expect(declaredCancel).toHaveBeenCalledTimes(1);
      expect(readdirSync(dir)).toEqual([]);

      // 2. Streaming oversize: aborts before writing overflowing chunk and unlinks temp file.
      let pulls = 0;
      const overflowCancel = vi.fn();
      const overflowBody = new ReadableStream<Uint8Array>({
        pull(controller) {
          pulls++;
          controller.enqueue(new Uint8Array(6).fill(0x41));
        },
        cancel: overflowCancel,
      }, { highWaterMark: 0 });
      await expect(downloadCappedToFile(overflowBody, undefined, 10, dir)).rejects.toThrow("download: more than the 10-byte cap");
      expect(pulls).toBe(2);
      expect(overflowCancel).toHaveBeenCalledTimes(1);
      expect(overflowBody.locked).toBe(false);
      expect(readdirSync(dir)).toEqual([]);

      // 3. Mid-stream error preserves original error identity, unlocks reader, and unlinks temp file.
      const rateErr = new RateLimitedError(5000);
      for (const failure of [rateErr, null, false] as const) {
        const errCancel = vi.fn();
        let sent = false;
        const errBody = new ReadableStream<Uint8Array>({
          pull(controller) {
            if (!sent) {
              sent = true;
              controller.enqueue(Uint8Array.of(1, 2, 3));
              return;
            }
            controller.error(failure);
          },
          cancel: errCancel,
        }, { highWaterMark: 0 });
        await expect(downloadCappedToFile(errBody, undefined, 100, dir)).rejects.toBe(failure);
        expect(errBody.locked).toBe(false);
        expect(errCancel).not.toHaveBeenCalled();
        expect(readdirSync(dir)).toEqual([]);
      }

      // 4. Fiber interruption cancels reader, unlocks stream, and unlinks temp file.
      const reading = Latch.makeUnsafe(false);
      const intCancel = vi.fn();
      let chunkSent = false;
      const stalledBody = new ReadableStream<Uint8Array>({
        pull(controller) {
          if (!chunkSent) {
            chunkSent = true;
            controller.enqueue(Uint8Array.of(1, 2, 3));
            return;
          }
          reading.openUnsafe();
          return new Promise<void>(() => {});
        },
        cancel: intCancel,
      }, { highWaterMark: 0 });

      await Effect.runPromise(Effect.gen(function* () {
        const fiber = yield* Effect.forkChild(downloadCappedToFileEffect(stalledBody, undefined, 100, dir));
        yield* reading.await;
        expect(stalledBody.locked).toBe(true);
        expect(readdirSync(dir)).toHaveLength(1);

        yield* Fiber.interrupt(fiber);
        const exit = yield* Fiber.await(fiber);
        expect(Exit.isFailure(exit)).toBe(true);
        if (Exit.isFailure(exit)) expect(Cause.hasInterruptsOnly(exit.cause)).toBe(true);
      }));
      expect(intCancel).toHaveBeenCalledTimes(1);
      expect(stalledBody.locked).toBe(false);
      expect(readdirSync(dir)).toEqual([]);
    });
  });

  it("stream-factory gunzip enforces maxCompressedBytes on file streams without buffering the archive", async () => {
    await withTempDir("site-cap-", async (dir) => {
      const tgzPath = join(dir, "archive.tgz");
      const bytes = gzipSync(makeTar([{ name: "./index.html", body: "<h1>hello world</h1>".repeat(50) }]));
      writeFileSync(tgzPath, bytes);
      const factory = () => createReadStream(tgzPath, { highWaterMark: 16 });
      await expect(scanTarGzMap(factory, { ...DEFAULT_LIMITS, maxCompressedBytes: bytes.byteLength - 1 })).rejects.toThrow(/archive too large/);
      const ok = await scanTarGzMap(factory, { ...DEFAULT_LIMITS, maxCompressedBytes: bytes.byteLength });
      expect(ok.has("index.html")).toBe(true);
    });
  });

  it("makeSiteDeployer spills site.tgz to spillDir during deploy and cleans it up on success, rejection, and S3 error", async () => {
    await withTempDir("site-e2e-spill-", async (spillDir) => {
      const ENV = {
        SITE_BUCKET: "public-site",
        DISTRIBUTION_ID: "E123",
        PLATFORM_REPO: REPO,
        ATTESTATION_SIGNER_WORKFLOW: `${REPO}/${WORKFLOW}`,
        BROKER_FUNCTION_NAME: "broker-deployer",
        AWS_REGION: "us-east-1",
      };

      const assets = new Map<number, { name: string; body: Uint8Array }>();
      const compare: Record<string, string> = {};
      const fetch = fakeFetch((req) => {
        const p = req.url.pathname;
        if (p === `/repos/${REPO}/releases/tags/site-current`) {
          return jsonResponse({
            id: 1,
            tag_name: "site-current",
            draft: false,
            prerelease: true,
            assets: [...assets.entries()].map(([id, a]) => ({
              id,
              name: a.name,
              size: a.body.length,
              content_type: "application/octet-stream",
              uploader: { login: "github-actions[bot]" },
            })),
          });
        }
        const a = /^\/repos\/[^/]+\/[^/]+\/releases\/assets\/(\d+)$/.exec(p);
        if (a) return new Response(null, { status: 302, headers: { location: `https://objects.example.test/asset/${a[1]}` } });
        const o = /^\/asset\/(\d+)$/.exec(p);
        if (o && req.url.origin === "https://objects.example.test") {
          return new Response(Buffer.from(assets.get(Number(o[1]))!.body), { status: 200 });
        }
        const c = /^\/repos\/[^/]+\/[^/]+\/compare\/(.+)$/.exec(p);
        if (c) return jsonResponse({ status: compare[decodeURIComponent(c[1]!)] ?? "diverged", ahead_by: 1, behind_by: 0, commits: [] });
        return undefined;
      });

      const publish = (o: { sha: string; runId: number; files: Record<string, string>; pointerDigest?: string; bundleDigest?: string }) => {
        const tgz = gzipSync(makeTar(Object.entries(o.files).map(([name, body]) => ({ name: `./${name}`, body }))));
        const digest = sha256hex(tgz);
        assets.clear();
        assets.set(11, { name: SITE_ASSET, body: tgz });
        assets.set(12, { name: BUNDLE_ASSET, body: Buffer.from(makeBundle(o.bundleDigest ?? digest, o.sha, o.runId)) });
        assets.set(13, { name: POINTER_ASSET, body: Buffer.from(JSON.stringify({ sha: o.sha, run_id: o.runId, digest: `sha256:${o.pointerDigest ?? digest}` })) });
      };

      const store = new MemoryObjectStore();
      let spilledFilesSeenDuringPut = 0;
      const origPut = store.put.bind(store);
      store.put = async (bucket, key, body, opts) => {
        if (key.startsWith("site/") && !key.startsWith("site/_deploy/")) {
          spilledFilesSeenDuringPut = Math.max(spilledFilesSeenDuringPut, readdirSync(spillDir).length);
        }
        return origPut(bucket, key, body, opts);
      };

      const cdn = new FakeCdn();
      const invoker = new FakeInvoker({ "broker-deployer": () => ({ token: "ghs_deployer", expires_at: new Date(Date.now() + 3600_000).toISOString(), permissions: { contents: "read" } }) });
      const run = makeSiteDeployer(loadConfig(ENV), {
        invoker,
        store,
        cdn,
        fetch,
        sleep: async () => {},
        roots: ROOTS,
        logger: makeLogger({ fn: "site-deployer" }, () => {}),
        now: () => T0,
        spillDir,
      });

      // 1. Success path: temp file exists during upload passes, then is removed before return.
      publish({ sha: SHA1, runId: 4242, files: { "index.html": "<h1>ok</h1>", "_astro/a.js": "1" } });
      expect(await run({ delivery: "d-1" })).toMatchObject({ outcome: "deployed", sha: SHA1, uploaded: 2 });
      expect(spilledFilesSeenDuringPut).toBe(1);
      expect(readdirSync(spillDir)).toEqual([]);

      // 2. Digest mismatch rejection cleans up temp file.
      publish({ sha: SHA2, runId: 4243, files: { "index.html": "<h1>bad</h1>" }, pointerDigest: "00".repeat(32) });
      expect(await run({ delivery: "d-2" })).toMatchObject({ outcome: "rejected", code: "digest" });
      expect(readdirSync(spillDir)).toEqual([]);

      // 3. Attestation rejection cleans up temp file.
      publish({ sha: SHA2, runId: 4243, files: { "index.html": "<h1>bad</h1>" }, bundleDigest: "ff".repeat(32) });
      expect(await run({ delivery: "d-3" })).toMatchObject({ outcome: "rejected", code: "digest" });
      expect(readdirSync(spillDir)).toEqual([]);

      // 4. Stale-run rejection cleans up temp file.
      compare[`${SHA1}...${SHA2}`] = "ahead";
      publish({ sha: SHA2, runId: 4000, files: { "index.html": "<h1>stale</h1>" } });
      expect(await run({ delivery: "d-4" })).toMatchObject({ outcome: "rejected", code: "stale-run" });
      expect(readdirSync(spillDir)).toEqual([]);

      // 5. Unpack rejection (path traversal) cleans up temp file.
      publish({ sha: SHA2, runId: 4244, files: { "index.html": "<h1>ok</h1>", "../escape.txt": "nope" } });
      expect(await run({ delivery: "d-5" })).toMatchObject({ outcome: "rejected", code: "unpack" });
      expect(readdirSync(spillDir)).toEqual([]);

      // 6. S3 put failure cleans up temp file.
      const boom = new Error("transient S3 put 503");
      store.put = async () => { throw boom; };
      publish({ sha: SHA2, runId: 4245, files: { "index.html": "<h1>v2</h1>" } });
      await expect(run({ delivery: "d-6" })).rejects.toBe(boom);
      expect(readdirSync(spillDir)).toEqual([]);
    });
  });
});
