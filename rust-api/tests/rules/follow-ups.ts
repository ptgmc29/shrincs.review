// Follow-up leads of the content, then the words and the similarity of random pairs of titles.
import * as C from "../../../checker/src/index.ts";
import { CONTENT, COUNT, finish, pick, rnd, ROOT, write } from "./source.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const T = CONTENT, repo = C.loadRepo(T), leads = C.deriveFollowUps(repo), pol = C.followUpPolicy(C.loadPolicy(ROOT));
const texts = [...leads.flatMap((l: any) => [l.title, l.question]), ...repo.findings.map((b: any) => b.finding.data.title), ...repo.tasks.map((t: any) => t.data.title)] as string[];
const ODD = ["", "a b", "ab cd", "ab cd ef", "ﬁeld naïve ﬀ", "Ⅳ½ ①②③", "ΑΣ ΣΑΣ", "İstanbul x yz", "ﬃ 𝔘nicode 😀😀😀", "日本語 テスト", "áb́c", "ǅ ß ẞ", "x­yz", "१२३ abc"];
const pairs = Array.from({ length: COUNT }, () => { let a = rnd() < .1 ? pick(ODD) : pick(texts), b = rnd() < .1 ? pick(ODD) : pick(texts); if (rnd() < .5) { const w = a.split(" "); if (rnd() < .7) w.splice(Math.floor(rnd() * w.length), 1); if (rnd() < .4) w.push(pick(ODD)); b = w.join(pick([" ", ", ", " "])); if (rnd() < .2) b = b.toUpperCase(); } return [a, b]; });
const boundsMap = C.followUpTaskBounds([{ path: "tasks/TASK-046016.md", body: "", data: { id: "TASK-046016", follow_up_min: 2, follow_up_max: 2 } as any }]);
const REASONS = [...C.GRAVEYARD_REASONS, "blocked-cost", "by-design", "duplicate", "out-of-scope", "null-result", undefined];
const boundsCases = REASONS.flatMap((reason) =>
  [0, 2, 3].map((n) => {
    const data: Record<string, unknown> = { task: "TASK-046016", follow_ups: Array.from({ length: n }, () => ({})) };
    if (reason !== undefined) data.reason_code = reason;
    return [reason ?? null, n, C.checkFollowUpTaskBounds("p.md", "graveyard", data, boundsMap).map((i) => [i.rule, i.message])];
  }),
);
write({ root: T, leads, boundsCases });
for (const [a, b] of pairs) write([a, b, C.normaliseText(a!), [...C.tokens(a!)], C.jaccard(C.tokens(a!), C.tokens(b!)), C.similar(a!, b!, pol)]);
await finish();
