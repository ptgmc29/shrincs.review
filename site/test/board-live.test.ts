// Issue 51608: /board/ counts and rows must say when they come from the build snapshot, update from the live
// /tasks/map, and show stale/error states instead of leaving old availability labels looking live.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { runInNewContext } from "node:vm";
import { describe, expect, it } from "vitest";

const publicDir = join(__dirname, "../public/js");
const source = (name: string) => readFileSync(join(publicDir, name), "utf8");
const page = readFileSync(join(__dirname, "../src/pages/board/index.astro"), "utf8");
const css = readFileSync(join(__dirname, "../src/styles/pages-board.css"), "utf8");
const sandbox: Record<string, unknown> = {};
runInNewContext(source("board-live.js"), { globalThis: sandbox });
const live = (sandbox as {
  ShrincsBoardLive: {
    readMap: (data: unknown) => { available: number; generatedAt: number | null } | null;
    countText: (state: Record<string, unknown>) => string;
    countStatusText: (state: Record<string, unknown>) => string;
    areaCountText: (n: number, isLive: boolean) => string;
    auxSummaryText: (n: number, isLive: boolean) => string;
    searchCountText: (data: Record<string, unknown>) => string;
    searchNoticeText: (state: string) => string;
    searchCountFallbackText: (state: string) => string;
  };
}).ShrincsBoardLive;

const map = (available: number, generated_at = "2026-12-16T16:13:00Z") => ({
  generated_at,
  totals: { available },
  areas: [
    { id: "core-protocol", counts: { available } },
    { id: "core-consensus", counts: { available: 0 } },
    { id: "core-node", counts: { available: 0 } },
    { id: "auxiliary-apps", counts: { available: 0 } },
  ],
});

describe("board live map validation and labels", () => {
  it("reads totals and time from /tasks/map, falling back to the area sum", () => {
    expect(live.readMap(map(7))).toMatchObject({ available: 7, generatedAt: Date.parse("2026-12-16T16:13:00Z") });
    expect(live.readMap({ generated_at: "2026-12-16T16:13:00Z", areas: [{ counts: { available: 2 } }, { counts: { available: 3 } }] }))
      .toMatchObject({ available: 5 });
    for (const bad of [null, {}, { areas: [{ counts: { available: -1 } }] }, { areas: [{ counts: { available: "4" } }] }]) {
      expect(live.readMap(bad)).toBeNull();
    }
  });

  it("labels snapshot, live, stale and unavailable counts distinctly", () => {
    expect(live.countText({ source: "snapshot", snapshotAvailable: 487 })).toBe("Snapshot: 487 available to pick");
    expect(live.countText({ source: "live", available: 0, generatedAt: Date.parse("2026-12-16T16:13:00Z") }))
      .toBe("0 available to pick · live at 16:13 UTC");
    const stale = live.countText({ source: "stale", available: 12, generatedAt: Date.parse("2026-12-16T16:13:00Z") });
    expect(stale).toContain("stale");
    expect(stale).toContain("16:13 UTC");
    expect(live.countText({ source: "unavailable", snapshotAvailable: 487 })).toContain("Snapshot: 487");
    expect(live.countText({ source: "unavailable", snapshotAvailable: 487 })).toContain("live counts unavailable");
  });

  it("explains every non-live state in the status line", () => {
    expect(live.countStatusText({ source: "snapshot" })).toContain("build snapshot");
    expect(live.countStatusText({ source: "live", generatedAt: Date.parse("2026-12-16T16:13:00Z") })).toContain("Live counts updated at 16:13 UTC");
    expect(live.countStatusText({ source: "stale", generatedAt: Date.parse("2026-12-16T16:13:00Z") })).toContain("refresh failed");
    expect(live.countStatusText({ source: "unavailable" })).toContain("Live counts unavailable");
  });

  it("marks initial area counts as snapshot-only until the live map replaces them", () => {
    expect(live.areaCountText(42, false)).toBe("42 available in snapshot");
    expect(live.areaCountText(42, true)).toBe("42 available");
    expect(live.auxSummaryText(3, false)).toBe("Other software (3 available in snapshot)");
    expect(live.auxSummaryText(3, true)).toBe("Other software (3 available)");
  });

  it("writes search totals and explicit snapshot/stale list notices on failure", () => {
    expect(live.searchCountText({ total: 12, offset: 0, tasks: [1, 2, 3] })).toBe("Showing 1–3 of 12 open tasks");
    expect(live.searchCountText({ total: 0, tasks: [] })).toBe("0 matching tasks");
    expect(live.searchNoticeText("snapshot")).toContain("build snapshot rows");
    expect(live.searchNoticeText("stale")).toContain("last live results");
    expect(live.searchNoticeText("live")).toBe("");
    expect(live.searchCountFallbackText("snapshot")).toContain("snapshot rows shown");
  });
});

describe("board page wiring for snapshot and live counts", () => {
  it("loads board-live.js before board-explorer.js and marks SSR counts and rows as snapshot", () => {
    expect(page).toContain('"/js/board-live.js", "/js/board-freshness.js", "/js/board-explorer.js"');
    expect(page).toContain("Snapshot: {totalStaticAvailable.toLocaleString()} available to pick");
    expect(page).toContain("data-pick-snapshot-count={totalStaticAvailable}");
    expect(page).toContain("available in snapshot");
    expect(page).toContain('data-pick-status role="status"');
    expect(page).toContain('bd-chip bd-chip--snapshot');
    expect(page).not.toContain('bd-chip bd-chip--available');
  });

  it("keeps stale/error styling visible for failed map and search checks", () => {
    expect(css).toContain('.bd-live-status[data-status="stale"]');
    expect(css).toContain('.bd-pick-notice[data-state="stale"]');
    const explorer = source("board-explorer.js");
    expect(explorer).toContain('renderCountState(liveMap ? "stale" : "unavailable")');
    expect(explorer).toContain("data-pick-search-count");
    expect(explorer).toContain("readMap(data)");
  });
});

type FakeElement = {
  attributes: Map<string, string>;
  listeners: Map<string, Array<(event: unknown) => void>>;
  children: unknown[];
  hidden: boolean;
  disabled: boolean;
  value: string;
  textContent: string;
  className: string;
  replaceChildren: (...nodes: unknown[]) => void;
  append: (...nodes: unknown[]) => void;
  appendChild: (node: unknown) => unknown;
  setAttribute: (name: string, value: string) => void;
  getAttribute: (name: string) => string | null;
  removeAttribute: (name: string) => void;
  addEventListener: (name: string, fn: (event: unknown) => void) => void;
  querySelector: (selector: string) => FakeElement | null;
  querySelectorAll: () => [];
};

function fakeElement(attrs: Record<string, string> = {}): FakeElement {
  const el: FakeElement = {
    attributes: new Map(Object.entries(attrs)),
    listeners: new Map(),
    children: [],
    hidden: false,
    disabled: false,
    value: "",
    textContent: "",
    className: "",
    replaceChildren(...nodes) { el.children = nodes; },
    append(...nodes) { el.children.push(...nodes); },
    appendChild(node) { el.children.push(node); return node; },
    setAttribute(name, value) { el.attributes.set(name, value); },
    getAttribute(name) { return el.attributes.has(name) ? el.attributes.get(name)! : null; },
    removeAttribute(name) { el.attributes.delete(name); },
    addEventListener(name, fn) {
      const list = el.listeners.get(name) ?? [];
      list.push(fn);
      el.listeners.set(name, list);
    },
    querySelector() { return null; },
    querySelectorAll() { return []; },
  };
  return el;
}

describe("board search failure state", () => {
  it("keeps successful live rows marked stale through repeated search failures", async () => {
    const searchForm = fakeElement();
    const searchInput = fakeElement();
    const searchCountEl = fakeElement();
    const noticeEl = fakeElement();
    const listEl = fakeElement();
    const elements = new Map<string, FakeElement>([
      ["[data-pick-form]", searchForm],
      ["[data-pick-q]", searchInput],
      ["[data-pick-search-count]", searchCountEl],
      ["[data-pick-notice]", noticeEl],
      ["[data-pick-list]", listEl],
    ]);
    const root = fakeElement({
      "data-site-origin": "https://shrincs.test",
      "data-api-base": "/api/v1",
      "data-pick-snapshot-count": "487",
    });
    root.querySelector = (selector: string) => elements.get(selector) ?? null;
    const document = {
      hidden: false,
      cookie: "",
      querySelector: (selector: string) => (selector === "[data-issue-explorer]" ? root : null),
      createElement: () => fakeElement(),
      createTextNode: () => ({}),
    };
    const window = {
      location: { origin: "https://shrincs.test", pathname: "/board/", search: "", hash: "" },
      history: { replaceState() {} },
      ShrincsBoardLive: live,
    };

    let searchResult: { ok: boolean; status: number; json: () => Promise<unknown> } = {
      ok: true,
      status: 200,
      json: async () => ({
        total: 1,
        offset: 0,
        tasks: [{ id: "TASK-000001", title: "Live task", area: "core-protocol", kind: "finding" }],
        viewer_seed: "seed-1",
      }),
    };
    const fetch = async (url: string) => {
      if (url.includes("/tasks/map")) {
        return {
          ok: true,
          status: 200,
          json: async () => map(7),
        };
      }
      return searchResult;
    };
    const context = {
      document,
      window,
      fetch,
      URLSearchParams,
      setTimeout,
      clearTimeout,
      setInterval: () => 0,
      clearInterval: () => undefined,
    };
    runInNewContext(source("board-explorer.js"), context);
    const flush = () => new Promise((resolve) => setTimeout(resolve, 0));

    await flush();
    expect(listEl.getAttribute("data-pick-list-state")).toBe("live");
    expect(searchCountEl.getAttribute("data-state")).toBe("live");
    expect(searchCountEl.textContent).toBe("Showing 1–1 of 1 open tasks");
    expect(noticeEl.hidden).toBe(true);
    expect(listEl.children.length).toBe(1);

    const submit = () => {
      for (const fn of searchForm.listeners.get("submit") ?? []) fn({ preventDefault() {} });
    };

    searchResult = { ok: false, status: 503, json: async () => ({}) };
    submit();
    await flush();
    expect(listEl.getAttribute("data-pick-list-state")).toBe("stale");
    expect(searchCountEl.getAttribute("data-state")).toBe("stale");
    expect(searchCountEl.textContent).toBe("Live search refresh failed");
    expect(noticeEl.hidden).toBe(false);
    expect(noticeEl.getAttribute("data-state")).toBe("stale");
    expect(noticeEl.textContent).toBe(live.searchNoticeText("stale"));
    expect(listEl.children.length).toBe(1);

    submit();
    await flush();
    expect(listEl.getAttribute("data-pick-list-state")).toBe("stale");
    expect(searchCountEl.getAttribute("data-state")).toBe("stale");
    expect(searchCountEl.textContent).toBe("Live search refresh failed");
    expect(noticeEl.getAttribute("data-state")).toBe("stale");
    expect(noticeEl.textContent).toBe(live.searchNoticeText("stale"));
    expect(noticeEl.textContent).not.toContain("build snapshot rows");
    expect(listEl.children.length).toBe(1);
  });

  it("resets Task kind and Required tool selectors on Clear filters and chip removal, and preserves ?task= deep links (#102868, #102869)", async () => {
    let currentSearch = "?task=TASK-088105";
    const makeBoot = () => {
      const searchForm = fakeElement();
      const searchInput = fakeElement();
      const kindSelect = fakeElement();
      const toolSelect = fakeElement();
      const statusSelect = fakeElement();
      const chipsWrap = fakeElement();
      const chipsList = fakeElement();
      const clearBtn = fakeElement();
      const searchCountEl = fakeElement();
      const noticeEl = fakeElement();
      const listEl = fakeElement();
      const elements = new Map<string, FakeElement>([
        ["[data-pick-form]", searchForm],
        ["[data-pick-q]", searchInput],
        ["[data-pick-select='kind']", kindSelect],
        ["[data-pick-select='tool']", toolSelect],
        ["[data-pick-select='status']", statusSelect],
        ["[data-pick-chips-wrap]", chipsWrap],
        ["[data-pick-chips]", chipsList],
        ["[data-pick-clear]", clearBtn],
        ["[data-pick-search-count]", searchCountEl],
        ["[data-pick-notice]", noticeEl],
        ["[data-pick-list]", listEl],
      ]);
      const root = fakeElement({
        "data-site-origin": "https://shrincs.test",
        "data-api-base": "/api/v1",
        "data-pick-snapshot-count": "12",
      });
      root.querySelector = (selector: string) => elements.get(selector) ?? null;
      const document = {
        hidden: false,
        cookie: "",
        querySelector: (selector: string) => (selector === "[data-issue-explorer]" ? root : null),
        createElement: () => fakeElement(),
        createTextNode: () => ({}),
      };
      const window = {
        location: { origin: "https://shrincs.test", pathname: "/board/", search: currentSearch, hash: "" },
        history: {
          replaceState(_s: unknown, _t: string, nextUrl: string) {
            const idx = nextUrl.indexOf("?");
            currentSearch = idx >= 0 ? nextUrl.slice(idx) : "";
            window.location.search = currentSearch;
          },
        },
        ShrincsBoardLive: live,
      };
      const fetch = async (url: string) => {
        if (url.includes("/tasks/map")) {
          return {
            ok: true,
            status: 200,
            json: async () => ({
              ...map(5),
              facets: {
                kinds: [{ kind: "lead-research", available: 5 }],
                tools: [{ tool: "none", available: 5 }],
              },
            }),
          };
        }
        return {
          ok: true,
          status: 200,
          json: async () => ({
            total: 1,
            offset: 0,
            tasks: [{ id: "TASK-088105", title: "Deep-linked task", area: "core-protocol", kind: "lead-research" }],
            viewer_seed: "seed-1",
          }),
        };
      };
      runInNewContext(source("board-explorer.js"), {
        document,
        window,
        fetch,
        URLSearchParams,
        setTimeout,
        clearTimeout,
        setInterval: () => 0,
        clearInterval: () => undefined,
      });
      return { kindSelect, toolSelect, clearBtn, chipsList, listEl };
    };

    const flush = () => new Promise((resolve) => setTimeout(resolve, 0));

    // 1. #102869: Initial load with ?task=TASK-088105 keeps task=TASK-088105 in the rewritten URL so reload expands it.
    const first = makeBoot();
    await flush();
    expect(new URLSearchParams(currentSearch).get("task")).toBe("TASK-088105");
    const firstRow = first.listEl.children[0] as FakeElement;
    const firstSummary = firstRow.children[0] as FakeElement;
    expect(firstSummary.getAttribute("aria-expanded")).toBe("true");

    // Simulate reload with the rewritten URL `currentSearch`: row still renders expanded!
    const reloaded = makeBoot();
    await flush();
    const reloadedRow = reloaded.listEl.children[0] as FakeElement;
    const reloadedSummary = reloadedRow.children[0] as FakeElement;
    expect(reloadedSummary.getAttribute("aria-expanded")).toBe("true");

    // 2. #102868: Selecting kind + tool then clicking Clear filters resets both <select> controls to "".
    reloaded.kindSelect.value = "lead-research";
    for (const fn of reloaded.kindSelect.listeners.get("change") ?? []) fn({});
    reloaded.toolSelect.value = "none";
    for (const fn of reloaded.toolSelect.listeners.get("change") ?? []) fn({});
    await flush();
    expect(reloaded.kindSelect.value).toBe("lead-research");
    expect(reloaded.toolSelect.value).toBe("none");

    // Remove individual kind chip -> resets kindSelect.value to "".
    const kindChip = (reloaded.chipsList.children as FakeElement[]).find((c) => c.textContent.startsWith("lead-research"));
    expect(kindChip).toBeDefined();
    for (const fn of kindChip!.listeners.get("click") ?? []) fn({});
    await flush();
    expect(reloaded.kindSelect.value).toBe("");
    expect(reloaded.toolSelect.value).toBe("none");

    // Re-select kind, then click Clear filters -> both kindSelect and toolSelect reset to "", and task param clears.
    reloaded.kindSelect.value = "lead-research";
    for (const fn of reloaded.kindSelect.listeners.get("change") ?? []) fn({});
    await flush();
    for (const fn of reloaded.clearBtn.listeners.get("click") ?? []) fn({});
    await flush();
    expect(reloaded.kindSelect.value).toBe("");
    expect(reloaded.toolSelect.value).toBe("");
    expect(currentSearch).toBe("");
  });
});

describe("table free-text filter includes data-target (#102867)", () => {
  it("matches target IDs stored in data-target even when absent from visible row textContent", () => {
    const rowMatch = fakeElement({ "data-row": "1", "data-target": "IMP-ext-libsecp521r1 COD-ext-libsecp521r1-field" });
    rowMatch.textContent = "FND-000001 accepted low field normalization";
    const rowOther = fakeElement({ "data-row": "1", "data-target": "SPC-wots-c" });
    rowOther.textContent = "FND-000002 accepted low wots chain";
    const searchInput = fakeElement({ "data-filter-search": "1" });
    const out = fakeElement();
    const form = fakeElement({ "data-filter-for": "findings-table" });
    form.hidden = true;
    form.querySelector = (sel: string) => {
      if (sel === "output") return out;
      if (sel === "input[data-filter-search]") return searchInput;
      return null;
    };
    const table = {
      querySelectorAll: (sel: string) => (sel === "tbody tr[data-row]" ? [rowMatch, rowOther] : []),
    };
    const document = {
      readyState: "complete",
      querySelectorAll: (sel: string) => (sel === "form[data-filter-for]" ? [form] : []),
      getElementById: (id: string) => (id === "findings-table" ? table : null),
      createElement: () => fakeElement(),
    };
    const window = {
      location: { pathname: "/findings/", search: "", hash: "" },
      history: { replaceState() {} },
    };
    runInNewContext(source("filter.js"), { document, window, URLSearchParams, Set });

    searchInput.value = "IMP-ext-libsecp521r1";
    for (const fn of searchInput.listeners.get("input") ?? []) fn({});
    expect(rowMatch.hidden).toBe(false);
    expect(rowOther.hidden).toBe(true);
    expect(out.textContent).toBe("1 of 2 shown");
  });
});
