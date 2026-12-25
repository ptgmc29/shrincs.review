// graphqlHeadFiles: head contents and modes in one GraphQL query, accepted only when provably byte-exact.
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import * as Effect from "effect/Effect";
import { afterEach, describe, expect, it } from "@effect/vitest";
import { GRAPHQL_HEAD_FILES_MAX, graphqlHeadFiles, HeadTrees } from "../hygiene/adapters.ts";
import { GitHubError, RateLimitedError, type GitHubClient } from "../lib/github.ts";

const SHA = "a".repeat(40);
type Entry = { mode: number; object: { byteSize: number; isBinary: boolean | null; isTruncated: boolean; text: string | null } | null } | null;
const blob = (text: string, mode = 0o100644): Entry => ({
  mode,
  object: { byteSize: Buffer.byteLength(text, "utf8"), isBinary: false, isTruncated: false, text },
});

function fakeGh(entries: Entry[] | Error) {
  const calls: { query: string; variables: Record<string, unknown> }[] = [];
  const gh = {
    repo: "shrincsnet/shrincs.review",
    graphqlEffect: (query: string, variables: Record<string, unknown> = {}) => {
      calls.push({ query, variables });
      if (entries instanceof Error) return Effect.fail(entries);
      const object: Record<string, Entry> = {};
      entries.forEach((e, i) => { object[`f${i}`] = e; });
      return Effect.succeed({ repository: { object } });
    },
  };
  return { gh: gh as unknown as Pick<GitHubClient, "graphqlEffect" | "repo">, calls };
}

describe("graphqlHeadFiles", () => {
  it.effect("returns exact bytes and modes for every path in one query", () =>
    Effect.gen(function* () {
      const { gh, calls } = fakeGh([blob("# GRV-1\n\nnaïve ✓\n"), blob("#!/bin/sh\n", 0o100755), blob("")]);
      const got = yield* graphqlHeadFiles(gh, SHA, ["graveyard/GRV-1.md", "tools/run.sh", "empty.md"]);
      expect(calls).toHaveLength(1);
      expect(calls[0]!.variables).toMatchObject({ owner: "shrincsnet", name: "shrincs.review", oid: SHA, p0: "graveyard/GRV-1.md", p2: "empty.md" });
      expect(got?.get("graveyard/GRV-1.md")).toEqual({ bytes: Buffer.from("# GRV-1\n\nnaïve ✓\n", "utf8"), executable: false });
      expect(got?.get("tools/run.sh")?.executable).toBe(true);
      expect(got?.get("empty.md")?.bytes.length).toBe(0);
    }));

  const rejects: [string, Entry][] = [
    ["a missing path", null],
    ["a symlink", blob("target", 0o120000)],
    ["a directory", { mode: 0o040000, object: null }],
    ["a binary blob", { mode: 0o100644, object: { byteSize: 3, isBinary: true, isTruncated: false, text: null } }],
    ["a truncated blob", { mode: 0o100644, object: { byteSize: 3, isBinary: false, isTruncated: true, text: "abc" } }],
    ["text whose length differs from the blob", { mode: 0o100644, object: { byteSize: 4, isBinary: false, isTruncated: false, text: "abc" } }],
    ["text with a replacement character", blob("bad \uFFFD byte")],
  ];
  for (const [what, entry] of rejects) {
    it.effect(`falls back (undefined) for ${what}`, () =>
      Effect.gen(function* () {
        const { gh } = fakeGh([blob("ok\n"), entry]);
        expect(yield* graphqlHeadFiles(gh, SHA, ["a.md", "b.md"])).toBeUndefined();
      }));
  }

  it.effect("falls back on an ordinary GraphQL error and on too many paths", () =>
    Effect.gen(function* () {
      const failing = fakeGh(new GitHubError(502, "POST", "/graphql", "bad gateway"));
      expect(yield* graphqlHeadFiles(failing.gh, SHA, ["a.md"])).toBeUndefined();
      const many = fakeGh([]);
      const paths = Array.from({ length: GRAPHQL_HEAD_FILES_MAX + 1 }, (_, i) => `r/${i}.md`);
      expect(yield* graphqlHeadFiles(many.gh, SHA, paths)).toBeUndefined();
      expect(many.calls).toHaveLength(0);
    }));

  it.effect("lets a rate limit propagate, as the REST path does", () =>
    Effect.gen(function* () {
      const { gh } = fakeGh(new RateLimitedError(600_000));
      const err = yield* Effect.flip(graphqlHeadFiles(gh, SHA, ["a.md"]));
      expect(err).toBeInstanceOf(RateLimitedError);
    }));
});

describe("HeadTrees.prepareHead via GraphQL", () => {
  const dirs: string[] = [];
  afterEach(() => { for (const d of dirs.splice(0)) rmSync(d, { recursive: true, force: true }); });

  it("serves a multi-file head from one GraphQL query, with no tarball download", async () => {
    const scratch = mkdtempSync(join(tmpdir(), "head-gql-"));
    dirs.push(scratch);
    const { gh, calls } = fakeGh([blob("one\n"), blob("two\n", 0o100755)]);
    const archive = () => { throw new Error("tarball must not be downloaded"); };
    const client = Object.assign(Object.create(null), gh, { downloadArchive: archive, downloadArchiveEffect: archive }) as unknown as GitHubClient;
    const trees = new HeadTrees(client, scratch);
    await trees.prepareHead(SHA, new Set(["records/a.md", "records/b.sh"]));
    expect(calls).toHaveLength(1);
    const a = await trees.file(SHA, "records/a.md");
    expect(a && readFileSync(a.abs, "utf8")).toBe("one\n");
    expect(await trees.isExecutable(SHA, "records/b.sh")).toBe(true);
    expect(await trees.isSpecial(SHA, "records/a.md")).toBe(false);
    trees.cleanup();
  });
});
