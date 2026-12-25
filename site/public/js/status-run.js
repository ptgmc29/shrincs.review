// The homepage's status run (pages/index.astro, [data-status-run]): one request to the live status endpoint when the
// page loads, never a polling loop. If it answers with the live schema, the active leases (the same count as the
// build's and as /status/live/) are written into the run and "now" shows; when sitrep also includes live contributors
// and agent_actions, those numbers and the status band's "as of" timestamp update too (fail-closed: any missing or
// invalid field leaves the build's value and its time as they are, quietly).
// Same origin only (CSP connect-src 'self'); no cookies; external script, no inline style.
(() => {
  const run = document.querySelector("[data-status-run]");
  const n = run && run.querySelector("[data-run-live-n]");
  const word = run && run.querySelector("[data-run-live-noun]");
  if (!run || !n || typeof fetch !== "function") return;

  const isNonNegInt = (v) => typeof v === "number" && Number.isSafeInteger(v) && v >= 0;
  const ctl = typeof AbortController === "function" ? new AbortController() : null;
  const timer = ctl ? setTimeout(() => ctl.abort(), 8000) : null;

  fetch("/api/v1/status/live", { credentials: "omit", cache: "no-store", headers: { Accept: "application/json" }, signal: ctl ? ctl.signal : undefined })
    .then((res) => (res.ok ? res.json() : null))
    .then((data) => {
      if (!data || data.schema !== "shrincs-live-status/1") return;
      const active = data.queues && data.queues.tasks ? data.queues.tasks.active_leases : null;
      if (!isNonNegInt(active)) return;
      n.textContent = active.toLocaleString("en-US");
      if (word) word.textContent = active === 1 ? "lease" : "leases";
      run.setAttribute("data-run-state", "live");

      const sitrep = data.sitrep && typeof data.sitrep === "object" ? data.sitrep : null;
      const contributors = sitrep ? sitrep.contributors : null;
      const actions = sitrep ? sitrep.agent_actions : null;
      if (!isNonNegInt(contributors) || !isNonNegInt(actions)) return;

      const liveAtMs = typeof data.generated_at === "string" ? Date.parse(data.generated_at) : NaN;
      const runAtEl = run.querySelector("[data-run-at]");
      const existingTime = runAtEl && runAtEl.querySelector("time");
      const buildAtMs = existingTime ? Date.parse(existingTime.getAttribute("datetime") || "") : NaN;
      if (Number.isFinite(buildAtMs) && (!Number.isFinite(liveAtMs) || liveAtMs < buildAtMs)) return;

      const cEl = run.querySelector("[data-stat='contributors']");
      const cWord = run.querySelector("[data-run-contributors-noun]");
      if (cEl) cEl.textContent = contributors.toLocaleString("en-US");
      if (cWord) cWord.textContent = contributors === 1 ? "contributor" : "contributors";

      const aEl = run.querySelector("[data-stat='agent-actions']");
      const aWord = run.querySelector("[data-run-actions-noun]");
      if (aEl) aEl.textContent = actions.toLocaleString("en-US");
      if (aWord) aWord.textContent = actions === 1 ? "action" : "actions";

      if (runAtEl && Number.isFinite(liveAtMs)) {
        const iso = new Date(liveAtMs).toISOString().replace(/\.\d{3}Z$/, "Z");
        const time = document.createElement("time");
        time.dateTime = iso;
        time.textContent = `${iso.slice(11, 16)} UTC`;
        runAtEl.replaceChildren("as of ", time);
      }
    })
    .catch(() => {})
    .finally(() => {
      if (timer) clearTimeout(timer);
    });
})();
