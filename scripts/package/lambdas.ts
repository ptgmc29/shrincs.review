// Lambda packaging: every infra/lambdas/<name>/ with a main.ts becomes dist/lambda/<name>.zip holding an
// ESM bundle `index.mjs` (handler `index.handler`, Node 22). A directory with a worker.ts also gets `worker.mjs`
// in the same zip. Zips are deterministic (scripts/package/zip.ts).
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { availableParallelism, tmpdir } from "node:os";
import { join, relative } from "node:path";
import { bunBuildAsync, sha256B64, sha256Hex } from "./util.ts";
import { createZipAsync } from "./zip.ts";

/** Lets bundled CommonJS dependencies `require()` Node builtins inside an ESM bundle. */
export const ESM_REQUIRE_BANNER = 'import { createRequire as __shrincsCreateRequire } from "node:module"; const require = __shrincsCreateRequire(import.meta.url);';

/** Bound on lambdas built at once; each one runs a couple of Bun child processes. */
const LAMBDA_BUILD_CONCURRENCY = Math.min(8, Math.max(4, availableParallelism() - 2));

export interface LambdaArtifact {
  name: string;
  zip: string;
  handler: "index.handler";
  runtime: "nodejs22.x";
  bytes: number;
  sha256: string;
  /** base64(sha256(zip)): the value OpenTofu's `source_code_hash` expects. */
  base64_sha256: string;
  /** `REQUIRED_ENV` exported by main.ts (the build fails when it cannot be read). */
  required_env: string[];
}

export interface LambdaManifest {
  schema: "shrincs-lambda-manifest/1";
  version: string;
  functions: LambdaArtifact[];
}

export function findLambdas(lambdasDir: string): string[] {
  if (!existsSync(lambdasDir)) return [];
  return readdirSync(lambdasDir)
    .filter((n) => /^[a-z0-9][a-z0-9-]*$/.test(n) && statSync(join(lambdasDir, n)).isDirectory() && existsSync(join(lambdasDir, n, "main.ts")))
    .sort();
}

/**
 * Import the bundle with Bun (always present: it runs this packager) under an empty environment and read
 * REQUIRED_ENV. Fails loudly: a lambda that cannot be imported or lacks REQUIRED_ENV stops the build.
 */
export function readRequiredEnv(bundle: string, name = bundle): Promise<string[]> {
  const code = `const m = await import(${JSON.stringify(bundle)}); const r = m.REQUIRED_ENV;
if (!Array.isArray(r) || !r.every((x) => typeof x === "string")) { console.error("REQUIRED_ENV missing or not a string array"); process.exit(3); }
process.stdout.write(JSON.stringify(r));`;
  const bun = process.execPath.endsWith("bun") ? process.execPath : "bun";
  return new Promise((resolve, reject) => {
    const child = spawn(bun, ["-e", code], {
      stdio: ["ignore", "pipe", "pipe"],
      env: { PATH: process.env.PATH ?? "", HOME: process.env.HOME ?? "/tmp" },
    });
    const out: Buffer[] = [];
    const err: Buffer[] = [];
    let timedOut = false;
    const timer = setTimeout(() => {
      timedOut = true;
      child.kill("SIGTERM");
    }, 30_000);
    child.stdout.on("data", (d: Buffer) => out.push(d));
    child.stderr.on("data", (d: Buffer) => err.push(d));
    child.on("error", (e) => {
      clearTimeout(timer);
      reject(new Error(`lambda ${name}: cannot run ${bun} to read REQUIRED_ENV: ${e.message}`));
    });
    child.on("close", (status, signal) => {
      clearTimeout(timer);
      const stdout = Buffer.concat(out).toString("utf8");
      const stderr = Buffer.concat(err).toString("utf8");
      if (timedOut) {
        reject(new Error(`lambda ${name}: cannot run ${bun} to read REQUIRED_ENV: timed out after 30000 ms${signal ? ` (${signal})` : ""}`));
        return;
      }
      if (status !== 0) {
        reject(new Error(`lambda ${name}: reading REQUIRED_ENV failed (exit ${status}${signal ? `, signal ${signal}` : ""}): ${(stderr || stdout).trim().slice(0, 500)}`));
        return;
      }
      // Parse inside try so bad stdout (e.g. a bundle that logs on import) rejects instead of throwing from the listener.
      try {
        resolve(JSON.parse(stdout) as string[]);
      } catch (e) {
        reject(e instanceof Error ? e : new Error(String(e)));
      }
    });
  });
}

export async function packageLambdas(opts: { repoRoot: string; lambdasDir: string; outDir: string; version: string; external?: string[]; log?: (s: string) => void }): Promise<LambdaManifest> {
  const log = opts.log ?? ((s: string) => console.log(s));
  mkdirSync(opts.outDir, { recursive: true });
  const names = findLambdas(opts.lambdasDir);
  const artifacts: (LambdaArtifact | undefined)[] = names.map(() => undefined);
  const lines: (string | undefined)[] = names.map(() => undefined);
  const errors: (Error | undefined)[] = names.map(() => undefined);
  const work = mkdtempSync(join(tmpdir(), "shrincs-lambda-"));
  try {
    let next = 0;
    const buildOne = async (name: string): Promise<{ artifact: LambdaArtifact; line: string }> => {
      const dir = join(opts.lambdasDir, name);
      mkdirSync(join(work, name), { recursive: true });
      const entry = join(dir, "main.ts");
      const bundle = join(work, name, "index.mjs");
      const workerEntry = join(dir, "worker.ts");
      const workerBundle = join(work, name, "worker.mjs");
      const hasWorker = existsSync(workerEntry);
      // Build from the repo root so paths embedded in the bundle are relative and the output is reproducible.
      await Promise.all([
        bunBuildAsync(relative(opts.repoRoot, entry) || entry, bundle, opts.repoRoot, { target: "node", banner: ESM_REQUIRE_BANNER, external: opts.external }),
        ...(hasWorker ? [bunBuildAsync(relative(opts.repoRoot, workerEntry) || workerEntry, workerBundle, opts.repoRoot, { target: "node", banner: ESM_REQUIRE_BANNER, external: opts.external })] : []),
      ]);
      const entries = [{ name: "index.mjs", data: readFileSync(bundle) }];
      if (hasWorker) entries.push({ name: "worker.mjs", data: readFileSync(workerBundle) });
      const [zip, requiredEnv] = await Promise.all([createZipAsync(entries), readRequiredEnv(bundle, name)]);
      const zipPath = join(opts.outDir, `${name}.zip`);
      writeFileSync(zipPath, zip);
      const artifact: LambdaArtifact = {
        name,
        zip: `${name}.zip`,
        handler: "index.handler",
        runtime: "nodejs22.x",
        bytes: zip.length,
        sha256: sha256Hex(zip),
        base64_sha256: sha256B64(zip),
        required_env: requiredEnv,
      };
      return { artifact, line: `lambda ${name}.zip  sha256=${artifact.sha256}  base64sha256=${artifact.base64_sha256}  bytes=${artifact.bytes}` };
    };
    const worker = async (): Promise<void> => {
      for (;;) {
        const i = next++;
        if (i >= names.length) return;
        const name = names[i]!;
        try {
          const { artifact, line } = await buildOne(name);
          artifacts[i] = artifact;
          lines[i] = line;
        } catch (e) {
          errors[i] = e instanceof Error ? e : new Error(String(e));
          next = names.length; // stop starting new lambdas; let running ones finish
          return;
        }
      }
    };
    const workerCount = Math.min(LAMBDA_BUILD_CONCURRENCY, Math.max(1, names.length));
    await Promise.all(Array.from({ length: workerCount }, () => worker()));
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
  // The first error by sorted lambda name is thrown, the same failure the old serial loop hit first. Unlike that loop,
  // no per-lambda log lines are printed on failure, and zips for lambdas already started may be in opts.outDir.
  const failureIndex = errors.findIndex((e) => e !== undefined);
  if (failureIndex >= 0) throw errors[failureIndex]!;
  const functions: LambdaArtifact[] = [];
  for (let i = 0; i < names.length; i++) {
    functions.push(artifacts[i]!);
    log(lines[i]!);
  }
  const manifest: LambdaManifest = { schema: "shrincs-lambda-manifest/1", version: opts.version, functions };
  writeFileSync(join(opts.outDir, "manifest.json"), `${JSON.stringify(manifest, null, 2)}\n`);
  if (functions.length === 0) log(`no lambdas with main.ts under ${opts.lambdasDir}`);
  return manifest;
}
