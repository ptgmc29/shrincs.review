import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";
import {
  buildSandboxCommandSpec,
  buildZeroSecretSandboxEnv,
  isDocsOnlyDiff,
  probeSandboxIsolator,
  resolveSandboxIsolation,
  runSandboxTestCommand,
  synthesizeAndVerifyProposal,
} from "../src/sandbox.ts";

describe("mirror-patcher sandbox containment", () => {
  it("never exposes host process.env.HOME in buildZeroSecretSandboxEnv and isolates git/XDG/GPG config", () => {
    const env = buildZeroSecretSandboxEnv();
    try {
      expect(env.HOME).toBeTruthy();
      expect(env.HOME).not.toBe(process.env.HOME);
      expect(env.HOME).not.toBe("/tmp");
      expect(existsSync(env.HOME!)).toBe(true);
      expect(env.XDG_CONFIG_HOME).toBe(join(env.HOME!, ".config"));
      expect(env.XDG_CACHE_HOME).toBe(join(env.HOME!, ".cache"));
      expect(env.GNUPGHOME).toBe(join(env.HOME!, ".gnupg"));
      expect(env.GIT_CONFIG_GLOBAL).toBe("/dev/null");
      expect(env.GIT_CONFIG_NOSYSTEM).toBe("1");
      expect(env.AWS_ACCESS_KEY_ID).toBeUndefined();
      expect(env.AWS_SECRET_ACCESS_KEY).toBeUndefined();
      expect(env.GITHUB_TOKEN).toBeUndefined();
    } finally {
      if (env.HOME && env.HOME !== process.env.HOME) {
        rmSync(env.HOME, { recursive: true, force: true });
      }
    }
  });

  it("constructs rootless podman command with --network none, --read-only, --cap-drop ALL, no-new-privileges, pids-limit, tmpfs /tmp, and isolated HOME", () => {
    const root = mkdtempSync(join(tmpdir(), "shrincs-podman-spec-"));
    try {
      const sandboxDir = join(root, "work");
      const homeDir = join(root, "eph-home");
      const cacheDir = join(root, "cache");
      const fakeHostHome = join(root, "host-home");
      mkdirSync(sandboxDir, { recursive: true });
      mkdirSync(homeDir, { recursive: true });
      mkdirSync(cacheDir, { recursive: true });
      mkdirSync(fakeHostHome, { recursive: true });

      const env = buildZeroSecretSandboxEnv({ cacheDir, homeDir });
      env.CARGO_HOME = join(fakeHostHome, ".cargo");
      env.RUSTUP_HOME = join(fakeHostHome, ".rustup");

      const spec = buildSandboxCommandSpec({
        backend: "podman",
        sandboxDir,
        homeDir,
        cacheDir,
        testCommand: "pytest -q",
        env,
        podmanImage: "ghcr.io/shrincsnet/sandbox:test",
        hostHome: fakeHostHome,
      });

      expect(spec.command).toBe("podman");
      expect(spec.args.slice(0, 14)).toEqual([
        "run",
        "--rm",
        "--network",
        "none",
        "--read-only",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--pids-limit",
        "256",
        "--tmpfs",
        "/tmp:rw,nosuid,nodev",
        "-v",
      ]);
      expect(spec.args).toContain(`${resolve(sandboxDir)}:/workspace:rw`);
      expect(spec.args).toContain(`${resolve(homeDir)}:/sandbox-home:rw`);
      expect(spec.args).toContain(`${resolve(cacheDir)}:${resolve(cacheDir)}:rw`);
      expect(spec.args).toContain("HOME=/sandbox-home");
      expect(spec.args).not.toContain(`HOME=${fakeHostHome}`);
      expect(spec.args.some((a) => a.startsWith("CARGO_HOME="))).toBe(false);
      expect(spec.args.some((a) => a.startsWith("RUSTUP_HOME="))).toBe(false);
      expect(spec.args.slice(-6)).toEqual(["ghcr.io/shrincsnet/sandbox:test", "bash", "--noprofile", "--norc", "-c", "pytest -q"]);
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });

  it("constructs bwrap command with --unshare-net, --unshare-pid, --die-with-parent, masked host HOME, and read-only root", () => {
    const root = mkdtempSync(join(tmpdir(), "shrincs-bwrap-spec-"));
    try {
      const sandboxDir = join(root, "work");
      const homeDir = join(root, "eph-home");
      const fakeHostHome = join(root, "host-home");
      const fakeCargoBin = join(fakeHostHome, ".cargo", "bin");
      mkdirSync(sandboxDir, { recursive: true });
      mkdirSync(homeDir, { recursive: true });
      mkdirSync(fakeCargoBin, { recursive: true });
      writeFileSync(join(fakeHostHome, ".cargo", "credentials.toml"), "secret-token", "utf8");

      const env = buildZeroSecretSandboxEnv({ homeDir });
      env.CARGO_HOME = join(fakeHostHome, ".cargo");

      const spec = buildSandboxCommandSpec({
        backend: "bwrap",
        sandboxDir,
        homeDir,
        testCommand: "cargo test --offline",
        env,
        hostHome: fakeHostHome,
      });

      expect(spec.command).toBe("bwrap");
      expect(spec.args).toContain("--ro-bind");
      expect(spec.args).toContain("--unshare-net");
      expect(spec.args).toContain("--unshare-pid");
      expect(spec.args).toContain("--die-with-parent");
      expect(spec.args).toContain("--clearenv");
      // Host HOME is not mounted at all; cargo/bin is ro-bound without exposing credentials.toml.
      const mountPoints = spec.args.flatMap((a, i) => (a === "--bind" || a === "--ro-bind" ? [spec.args[i + 2]!] : []));
      expect(mountPoints.filter((m) => m === "/" || resolve(fakeHostHome).startsWith(m))).toEqual([]);
      // One below a mounted system directory is masked with an empty tmpfs, after that mount.
      const below = buildSandboxCommandSpec({ backend: "bwrap", sandboxDir, homeDir, testCommand: "true", env, hostHome: "/usr/local" }).args;
      const maskIdx = below.findIndex((a, i) => a === "--tmpfs" && below[i + 1] === "/usr/local");
      expect(maskIdx).toBeGreaterThan(below.indexOf("/usr"));
      const boundTargets: string[] = [];
      for (let i = 0; i < spec.args.length; i++) {
        if (spec.args[i] === "--bind" || spec.args[i] === "--ro-bind") {
          boundTargets.push(spec.args[i + 1]!);
        }
      }
      expect(boundTargets).toContain(resolve(fakeCargoBin));
      expect(boundTargets).not.toContain(resolve(join(fakeHostHome, ".cargo")));
      expect(boundTargets).not.toContain(resolve(join(fakeHostHome, ".cargo", "credentials.toml")));
      // Ephemeral HOME is passed via --setenv HOME <homeDir>.
      const setHomeIdx = spec.args.findIndex((a, i) => a === "--setenv" && spec.args[i + 1] === "HOME");
      expect(setHomeIdx).toBeGreaterThan(-1);
      expect(spec.args[setHomeIdx + 2]).toBe(resolve(homeDir));
      expect(spec.args.slice(-6)).toEqual(["--", "bash", "--noprofile", "--norc", "-c", "cargo test --offline"]);
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });

  it("selects isolators in preference order and fails closed when SHRINCS_SANDBOX_STRICT=1 has no isolator", () => {
    expect(
      resolveSandboxIsolation({
        isolation: "auto",
        probeIsolator: (b) => b === "podman" || b === "bwrap",
      }),
    ).toMatchObject({ ok: true, backend: "podman" });

    expect(
      resolveSandboxIsolation({
        isolation: "auto",
        probeIsolator: (b) => b === "bwrap",
      }),
    ).toMatchObject({ ok: true, backend: "bwrap" });

    expect(
      resolveSandboxIsolation({
        isolation: "auto",
        strict: false,
        probeIsolator: () => false,
      }),
    ).toMatchObject({ ok: true, backend: "none" });

    // Failing closed is the default (SEC-01); one variable opts out, and the strict one wins over it.
    const none = { isolation: "auto", probeIsolator: () => false } as const;
    expect(resolveSandboxIsolation({ ...none, env: {} }).ok).toBe(false);
    expect(resolveSandboxIsolation({ ...none, env: { SHRINCS_MIRROR_ALLOW_HOST_SANDBOX: "1" } })).toMatchObject({ ok: true, backend: "none" });
    expect(resolveSandboxIsolation({ ...none, env: { SHRINCS_MIRROR_ALLOW_HOST_SANDBOX: "1", SHRINCS_SANDBOX_STRICT: "1" } }).ok).toBe(false);

    const strictEnvFail = resolveSandboxIsolation({
      isolation: "auto",
      env: { SHRINCS_SANDBOX_STRICT: "1" },
      probeIsolator: () => false,
    });
    expect(strictEnvFail.ok).toBe(false);

    const strictNoneFail = resolveSandboxIsolation({
      isolation: "none",
      env: { SHRINCS_SANDBOX_STRICT: "1" },
    });
    expect(strictNoneFail.ok).toBe(false);

    const explicitPodmanFail = resolveSandboxIsolation({
      isolation: "podman",
      probeIsolator: () => false,
    });
    expect(explicitPodmanFail.ok).toBe(false);
  });

  it("runSandboxTestCommand fails closed in strict mode when no isolator is installed and never runs the command", () => {
    const dir = mkdtempSync(join(tmpdir(), "shrincs-strict-run-"));
    try {
      const marker = join(dir, "should-not-exist");
      const res = runSandboxTestCommand(dir, `touch ${marker}`, 10_000, undefined, {
        strict: true,
        probeIsolator: () => false,
      });
      expect(res.passed).toBe(false);
      expect(res.exitCode).toBe(126);
      expect(res.output).toMatch(/SHRINCS_SANDBOX_STRICT=1/);
      expect(existsSync(marker)).toBe(false);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  it("runs with an isolated ephemeral HOME that is cleaned up afterwards (and enforces network/fs isolation when bwrap is available)", () => {
    const dir = mkdtempSync(join(tmpdir(), "shrincs-ephemeral-run-"));
    try {
      const res = runSandboxTestCommand(dir, 'printf "HOME=%s" "$HOME"', 10_000, undefined, {
        isolation: "none",
        strict: false,
      });
      expect(res.passed).toBe(true);
      expect(res.isolation).toBe("none");
      const m = /^HOME=(.+)$/.exec(res.output.trim());
      expect(m).toBeTruthy();
      const usedHome = m![1]!;
      expect(usedHome).not.toBe(process.env.HOME);
      expect(existsSync(usedHome)).toBe(false);

      if (probeSandboxIsolator("bwrap")) {
        const bwrapRes = runSandboxTestCommand(
          dir,
          [
            'test "$HOME" != "' + (process.env.HOME ?? "") + '"',
            'python3 -c "import socket; s=socket.socket(); s.settimeout(1); s.connect((\'1.1.1.1\', 80))" 2>/dev/null && exit 99 || true',
            'touch /var/tmp/shrincs-ro-check 2>/dev/null && exit 98 || true',
            'echo "ISOLATED_OK"',
          ].join(" && "),
          15_000,
          undefined,
          { isolation: "bwrap", strict: true },
        );
        expect(bwrapRes.passed).toBe(true);
        expect(bwrapRes.isolation).toBe("bwrap");
        expect(bwrapRes.output).toContain("ISOLATED_OK");
      }
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  it("isDocsOnlyDiff enforces a strict allowlist (blocks CMakeLists.txt, requirements.txt, and arbitrary docs/ files)", () => {
    for (const ok of [
      "README.md",
      "README",
      "README.txt",
      "LICENSE.txt",
      "CHANGELOG.txt",
      "AUTHORS.txt",
      "NOTICE.txt",
      "docs/design.md",
      "docs/spec.rst",
      "docs/guide.adoc",
    ]) {
      expect(isDocsOnlyDiff([ok]), ok).toBe(true);
    }
    for (const notDocs of [
      "CMakeLists.txt",
      "src/CMakeLists.txt",
      "requirements.txt",
      "requirements-dev.txt",
      "constraints.txt",
      "pip-requirements.txt",
      "setup.txt",
      "notes.txt",
      "docs/Makefile",
      "docs/build.pl",
      "docs/helper.rb",
    ]) {
      expect(isDocsOnlyDiff([notDocs]), notDocs).toBe(false);
    }
  });

  it("isolates or cleans shared build caches on failed candidates and computes git file lists before running sandbox tests", async () => {
    const root = mkdtempSync(join(tmpdir(), "shrincs-cache-git-order-"));
    try {
      const repoDir = join(root, "repo");
      const cacheDir = join(root, "shared-cache");
      mkdirSync(repoDir, { recursive: true });
      mkdirSync(join(cacheDir, "cargo-target"), { recursive: true });
      mkdirSync(join(cacheDir, "ccache"), { recursive: true });
      const gitEnv = {
        ...process.env,
        GIT_AUTHOR_NAME: "test",
        GIT_AUTHOR_EMAIL: "test@example.com",
        GIT_COMMITTER_NAME: "test",
        GIT_COMMITTER_EMAIL: "test@example.com",
      };
      spawnSync("git", ["init", "-q", "-b", "main"], { cwd: repoDir, env: gitEnv });
      writeFileSync(join(repoDir, "app.py"), "x = 1\n", "utf8");
      spawnSync("git", ["add", "-A"], { cwd: repoDir, env: gitEnv });
      spawnSync("git", ["commit", "-q", "-m", "init"], { cwd: repoDir, env: gitEnv });

      // 1. Failed sandbox test cannot leave poisoned artifacts in shared cacheDir.
      const failRun = runSandboxTestCommand(
        repoDir,
        'echo poison > "$CARGO_TARGET_DIR/poison.o" && echo poison > "$CCACHE_DIR/poison" && exit 1',
        10_000,
        cacheDir,
        { isolation: "none", strict: false },
      );
      expect(failRun.passed).toBe(false);
      expect(existsSync(join(cacheDir, "cargo-target", "poison.o"))).toBe(false);
      expect(existsSync(join(cacheDir, "ccache", "poison"))).toBe(false);

      // 2. Untrusted test command that destroys `.git` inside sandboxDir must not break link target resolution
      //    because `mainFiles` and `branchFiles` are computed BEFORE `runSandboxTestCommand` runs.
      const res = await synthesizeAndVerifyProposal({
        sourceRepo: "SHRINCS/shrincs-bip",
        mirrorRepo: "shrincsnet/review-shrincs-bip",
        pinnedCommit: "a".repeat(40),
        mirrorCloneDir: repoDir,
        cacheDir,
        sandboxOptions: { isolation: "none", strict: false },
        plan: {
          slug: "pre-test-git-list",
          bucket: "draft_pr",
          title: "Update value in app.py",
          question: "Should x be 2?",
          summary: "Updates x to 2.",
          findingIds: ["FND-001001"],
          severity: "low",
          findingType: "impl-bug",
          targetFiles: ["app.py"],
          rationale: "Test pre-execution git tree listing.",
        },
        findings: [
          {
            findingId: "FND-001001",
            mirrorKey: "demo",
            pinKey: "bip-impl",
            title: "Update value",
            severity: "low",
            findingType: "impl-bug",
            summary: "Update x.",
            supportingReviews: 1,
            pinnedPaths: [{ path: "app.py" }],
          },
        ],
        testCommand: "rm -rf .git && true",
        limits: { maxFiles: 4, maxChangedLines: 20 },
        renderPrBody: () => "Clean update referencing https://github.com/shrincsnet/review-shrincs-bip/blob/main/app.py.",
        llmComplete: async () =>
          JSON.stringify({
            commitTitle: "Update value in app.py",
            commitBody: "Updates x from 1 to 2.",
            edits: [{ path: "app.py", target: "x = 1", replacement: "x = 2" }],
            changeNotes: [{ file: "app.py", reason: "Update x.", findingIds: ["FND-001001"] }],
          }),
        maxAttempts: 1,
      });
      expect(res.ok).toBe(true);
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });
});
