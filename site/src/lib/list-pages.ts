// Pure pagination helpers for large static list pages (/graveyard/, /questions/).
// Kept free of data.ts imports so unit tests can verify window math and bounds without loading records.

/** Number of graveyard entries rendered per HTML page (issue #89747). */
export const GRAVEYARD_PAGE_SIZE = 100;

/** Number of API-asked questions rendered per HTML page (issue #89764). */
export const QUESTIONS_PAGE_SIZE = 50;

/** Number of open follow-up questions rendered per HTML page on /questions/ (issue #89764). */
export const FOLLOW_UPS_PAGE_SIZE = 100;

export type ListPageSlice<T> = {
  page: number;
  items: T[];
  total: number;
};

export interface ListPageLink {
  page: number;
  href: string;
  current: boolean;
}

export interface ListPageWindow {
  page: number;
  pages: number;
  first: number;
  last: number;
  prev: string | null;
  next: string | null;
  firstHref: string | null;
  lastHref: string | null;
  nearby: ListPageLink[];
}

export function firstListPage<T>(items: readonly T[], pageSize: number): T[] {
  return items.slice(0, Math.max(1, pageSize));
}

export function olderListPages<T>(items: readonly T[], pageSize: number): ListPageSlice<T>[] {
  const size = Math.max(1, pageSize);
  const pages: ListPageSlice<T>[] = [];
  for (let offset = size; offset < items.length; offset += size) {
    pages.push({
      page: pages.length + 2,
      items: items.slice(offset, offset + size),
      total: items.length,
    });
  }
  return pages;
}

export function listPageWindow(total: number, page: number, pageSize: number, base: string): ListPageWindow {
  const size = Math.max(1, pageSize);
  const normBase = base.endsWith("/") ? base : `${base}/`;
  const href = (p: number) => (p === 1 ? normBase : `${normBase}page/${p}/`);
  const pages = Math.max(1, Math.ceil(total / size));
  const clamped = Math.min(Math.max(1, page), pages);
  const lo = Math.max(1, clamped - 2);
  const hi = Math.min(pages, clamped + 2);
  const nearby: ListPageLink[] = [];
  for (let p = lo; p <= hi; p++) {
    nearby.push({ page: p, href: href(p), current: p === clamped });
  }
  return {
    page: clamped,
    pages,
    first: total ? (clamped - 1) * size + 1 : 0,
    last: Math.min(clamped * size, total),
    prev: clamped > 1 ? href(clamped - 1) : null,
    next: clamped < pages ? href(clamped + 1) : null,
    firstHref: lo > 1 ? href(1) : null,
    lastHref: hi < pages ? href(pages) : null,
    nearby,
  };
}
