// Small helpers shared by the packaging commands.
import { spawn, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, realpathSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

export const sha256Hex = (b: Uint8Array): string => createHash("sha256").update(b).digest("hex");
export const sha256B64 = (b: Uint8Array): string => createHash("sha256").update(b).digest("base64");
export const sha512B64 = (b: Uint8Array): string => createHash("sha512").update(b).digest("base64");

export function run(cmd: string, args: string[], cwd: string, env?: NodeJS.ProcessEnv): string {
  const r = spawnSync(cmd, args, { cwd, encoding: "utf8", env: env ?? process.env, maxBuffer: 64 * 1024 * 1024 });
  if (r.error) throw r.error;
  if (r.status !== 0) throw new Error(`${cmd} ${args.join(" ")} failed (${r.status}):\n${r.stderr}${r.stdout}`);
  return r.stdout;
}

/** Same as `run`, but does not block the event loop so callers can run several commands at once. */
export function runAsync(cmd: string, args: string[], cwd: string, env?: NodeJS.ProcessEnv): Promise<string> {
  return new Promise((resolve, reject) => {
    const child = spawn(cmd, args, { cwd, env: env ?? process.env, stdio: ["ignore", "pipe", "pipe"] });
    const out: Buffer[] = [];
    const err: Buffer[] = [];
    child.stdout.on("data", (d: Buffer) => out.push(d));
    child.stderr.on("data", (d: Buffer) => err.push(d));
    child.on("error", reject);
    child.on("close", (status) => {
      const stdout = Buffer.concat(out).toString("utf8");
      const stderr = Buffer.concat(err).toString("utf8");
      if (status !== 0) reject(new Error(`${cmd} ${args.join(" ")} failed (${status}):\n${stderr}${stdout}`));
      else resolve(stdout);
    });
  });
}

/** `<short sha>` of HEAD, with `-dirty` when tracked files differ from HEAD. */
export function gitVersion(repoRoot: string): string {
  const sha = run("git", ["rev-parse", "--short", "HEAD"], repoRoot).trim();
  const dirty = run("git", ["status", "--porcelain", "--untracked-files=no"], repoRoot).trim() !== "";
  return dirty ? `${sha}-dirty` : sha;
}

export const VERSION_RE = /^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$/;

/** Strip the checkout directory from Bun's synthesized CJS `__filename`/`__dirname` bindings for reproducible builds across worktrees. */
export function stripBuildRootFromBundle(source: string, cwd: string): string {
  const roots = new Set<string>();
  const resolved = resolve(cwd).replace(/\/+$/, "");
  if (resolved.length > 0) roots.add(resolved);
  try {
    const real = realpathSync(cwd).replace(/\/+$/, "");
    if (real.length > 0) roots.add(real);
  } catch {
    // Keep the resolved path when called with a non-existent synthetic directory.
  }
  const ordered = [...roots].sort((a, b) => b.length - a.length);
  const rewriteLiteral = (literal: string): string => {
    const value = JSON.parse(literal) as unknown;
    if (typeof value !== "string") return literal;
    for (const root of ordered) {
      if (value === root) return JSON.stringify(".");
      if (value.startsWith(`${root}/`)) return JSON.stringify(value.slice(root.length + 1));
    }
    return literal;
  };
  return source.replace(
    /^([ \t]*var )(__(?:filename|dirname)\d* = "(?:[^"\\]|\\.)*"(?:, __(?:filename|dirname)\d* = "(?:[^"\\]|\\.)*")*);$/gm,
    (_line, prefix: string, bindings: string) =>
      `${prefix}${bindings.replace(/\b(__(?:filename|dirname)\d* = )("(?:[^"\\]|\\.)*")/g, (_m, lhs: string, lit: string) => `${lhs}${rewriteLiteral(lit)}`)};`,
  );
}

function bunBuildArgs(entry: string, outfile: string, opts: { target: "node" | "bun"; banner?: string; external?: string[] }): string[] {
  const args = ["build", entry, "--target", opts.target, "--format", "esm", "--outfile", outfile];
  if (opts.banner) args.push("--banner", opts.banner);
  for (const e of opts.external ?? []) args.push("--external", e);
  return args;
}

const bunExecutable = (): string => (process.execPath.endsWith("bun") ? process.execPath : "bun");

function normalizeBundle(outfile: string, cwd: string): void {
  const raw = readFileSync(outfile, "utf8");
  const normalized = stripBuildRootFromBundle(raw, cwd);
  if (normalized !== raw) writeFileSync(outfile, normalized);
}

/** Bundle one entrypoint with `bun build`; rewrites synthesized CJS `__filename`/`__dirname` paths to be relative to `cwd`. */
export function bunBuild(entry: string, outfile: string, cwd: string, opts: { target: "node" | "bun"; banner?: string; external?: string[] }): void {
  run(bunExecutable(), bunBuildArgs(entry, outfile, opts), cwd);
  normalizeBundle(outfile, cwd);
}

/** Same as `bunBuild`, without blocking the event loop. */
export async function bunBuildAsync(entry: string, outfile: string, cwd: string, opts: { target: "node" | "bun"; banner?: string; external?: string[] }): Promise<void> {
  await runAsync(bunExecutable(), bunBuildArgs(entry, outfile, opts), cwd);
  normalizeBundle(outfile, cwd);
}
