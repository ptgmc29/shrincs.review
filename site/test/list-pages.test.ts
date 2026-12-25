// Pure unit tests for static list pagination (/graveyard/ #89747, /questions/ #89764) and route sampling.
import { describe, expect, it } from "vitest";
import {
  FOLLOW_UPS_PAGE_SIZE,
  GRAVEYARD_PAGE_SIZE,
  QUESTIONS_PAGE_SIZE,
  firstListPage,
  listPageWindow,
  olderListPages,
} from "../src/lib/list-pages.ts";
import { samplePages } from "../src/lib/route-partition.ts";

describe("static pagination for /graveyard/ and /questions/", () => {
  it("uses bounded page sizes so HTML responses stay small", () => {
    expect(GRAVEYARD_PAGE_SIZE).toBeGreaterThanOrEqual(50);
    expect(GRAVEYARD_PAGE_SIZE).toBeLessThanOrEqual(200);
    expect(QUESTIONS_PAGE_SIZE).toBeGreaterThanOrEqual(25);
    expect(QUESTIONS_PAGE_SIZE).toBeLessThanOrEqual(100);
    expect(FOLLOW_UPS_PAGE_SIZE).toBeGreaterThanOrEqual(50);
    expect(FOLLOW_UPS_PAGE_SIZE).toBeLessThanOrEqual(200);
  });

  it("slices page 1 and older pages cleanly without gaps or overlap", () => {
    const items = Array.from({ length: 245 }, (_, i) => `ITEM-${i + 1}`);
    const page1 = firstListPage(items, 100);
    const older = olderListPages(items, 100);

    expect(page1).toHaveLength(100);
    expect(page1[0]).toBe("ITEM-1");
    expect(page1[99]).toBe("ITEM-100");

    expect(older).toHaveLength(2);
    expect(older[0]).toEqual({ page: 2, items: items.slice(100, 200), total: 245 });
    expect(older[1]).toEqual({ page: 3, items: items.slice(200, 245), total: 245 });
    expect([...page1, ...older.flatMap((p) => p.items)]).toEqual(items);
  });

  it("returns no older pages when all items fit on page 1", () => {
    expect(olderListPages(["a", "b", "c"], 100)).toEqual([]);
    const w = listPageWindow(3, 1, 100, "/graveyard/");
    expect(w.pages).toBe(1);
    expect(w.first).toBe(1);
    expect(w.last).toBe(3);
    expect(w.prev).toBeNull();
    expect(w.next).toBeNull();
    expect(w.firstHref).toBeNull();
    expect(w.lastHref).toBeNull();
  });

  it("computes prev/next/nearby links with canonical page 1 URL", () => {
    const w1 = listPageWindow(650, 1, 100, "/graveyard/");
    expect(w1.pages).toBe(7);
    expect(w1.first).toBe(1);
    expect(w1.last).toBe(100);
    expect(w1.prev).toBeNull();
    expect(w1.next).toBe("/graveyard/page/2/");
    expect(w1.firstHref).toBeNull();
    expect(w1.lastHref).toBe("/graveyard/page/7/");
    expect(w1.nearby.map((n) => [n.page, n.href, n.current])).toEqual([
      [1, "/graveyard/", true],
      [2, "/graveyard/page/2/", false],
      [3, "/graveyard/page/3/", false],
    ]);

    const w2 = listPageWindow(650, 2, 100, "/graveyard/");
    expect(w2.prev).toBe("/graveyard/");
    expect(w2.next).toBe("/graveyard/page/3/");

    const w4 = listPageWindow(650, 4, 100, "/questions/");
    expect(w4.firstHref).toBe("/questions/");
    expect(w4.lastHref).toBe("/questions/page/7/");
    expect(w4.prev).toBe("/questions/page/3/");
    expect(w4.next).toBe("/questions/page/5/");
  });

  it("keeps sampled builds bounded via samplePages while always including page 2 and the final page", () => {
    const older = olderListPages(Array.from({ length: 10_000 }, (_, i) => i), GRAVEYARD_PAGE_SIZE);
    expect(older).toHaveLength(99);
    const sampled = samplePages(older);
    expect(sampled).toHaveLength(6);
    expect(sampled.map((p) => p.page)).toEqual([2, 3, 4, 5, 99, 100]);
  });
});
