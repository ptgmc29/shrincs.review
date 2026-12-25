// Shared build-time derivation for /graveyard/ and /graveyard/page/[page]/ so the full graveyard is sorted and
// tallied once per Astro build rather than once per paginated HTML page (issue #89747).
import { GRAVEYARD_KINDS, GRAVEYARD_REASONS } from "@shrincs/checker";
import { findings, graveyard, repo, snapshot, taskById } from "./data.ts";
import { facetCounts, newest } from "./work.ts";

// Same order as the graveyard section of /findings/: newest first, and within a day the highest number first.
export const graveyardEntries = newest(graveyard, (g) => g.at, (g) => g.id, graveyard.length);
export const graveyardByKind = facetCounts(GRAVEYARD_KINDS, graveyardEntries, (e, k) => e.kind === k);
export const graveyardByReason = facetCounts(GRAVEYARD_REASONS, graveyardEntries, (e, r) => e.reason_code === r);
export const graveyardSubmittedCount = graveyardEntries.filter((e) => !e.derived).length;
export const graveyardDerivedCount = graveyardEntries.length - graveyardSubmittedCount;

const grvFileIds = new Set<string>(repo.graveyard.map((g) => g.data.id));
export const hasGrvPage = (id: string): boolean => grvFileIds.has(id);

// Per-target counts: releases without a submission (from leases) and refuted findings (from derived state).
const targetsOfTask = (task: string) => taskById.get(task)?.targets ?? (task.startsWith("FND-") ? [task] : []);
const perTargetMap = new Map<string, { releases: number; refutations: number }>();
const bump = (t: string, k: "releases" | "refutations") => {
  const v = perTargetMap.get(t) ?? { releases: 0, refutations: 0 };
  v[k] += 1;
  perTargetMap.set(t, v);
};
for (const l of snapshot.leases) {
  if ((l.state === "released" && l.release_reason !== "submitted") || l.state === "expired") {
    for (const t of targetsOfTask(l.task)) bump(t, "releases");
  }
}
for (const f of findings) {
  if (f.state === "refuted") for (const t of f.targets) bump(t, "refutations");
}

export const graveyardPerTarget = [...perTargetMap.entries()].sort((a, b) => a[0].localeCompare(b[0]));
