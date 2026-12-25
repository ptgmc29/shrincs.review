// Live data for /dashboard/ (pages/dashboard/index.astro). Polls the public task API on the same origin
// (GET /api/v1/status/live and GET /api/v1/leases) and rewrites the figures, the work table, the agents table,
// the pipeline rows and the recent events. Strict CSP: external script only, no inline styles, text goes in with
// textContent, every href passes isSafeHref. Values from the API are data: titles and logins are shown verbatim and
// never interpreted. Without the API (a build served elsewhere, a stall) the snapshot figures stay as built.
(() => {
  const root = document.querySelector("[data-dashboard]");
  if (!root || typeof fetch !== "function") return;

  const SVG_NS = "http://www.w3.org/2000/svg";
  const API = root.getAttribute("data-api-base") || "/api/v1";
  const REPO_URL = root.getAttribute("data-repo-url") || "https://github.com/shrincsnet/shrincs.review";
  const INTERVAL = Math.max(10000, Number(root.getAttribute("data-poll-interval") || 30000) || 30000);
  const STALE_MS = 15 * 60000;
  const EXPIRING_MS = 20 * 60000;
  const PAGE = 50;
  const AGENTS_SHOWN = 12;

  const $ = (sel, scope = root) => scope.querySelector(sel);
  const $$ = (sel, scope = root) => [...scope.querySelectorAll(sel)];

  let paused = false;
  let inFlight = false;
  let timer = null;
  let countdown = null;
  let nextAt = 0;
  let failures = 0;
  let leases = null; // the latest live rows, or null before the first successful fetch
  let live = null;
  let shown = PAGE;
  let allAgents = false;

  // ---- Small helpers ----------------------------------------------------------------------------------------

  const num = (n) => (Number.isFinite(n) ? Number(n).toLocaleString("en-US") : "—");
  const plural = (n, one, many) => `${num(n)} ${n === 1 ? one : many || `${one}s`}`;

  function span(ms) {
    if (!Number.isFinite(ms) || ms < 0) return "0m";
    const m = Math.floor(ms / 60000);
    const d = Math.floor(m / 1440);
    const h = Math.floor((m % 1440) / 60);
    const rem = m % 60;
    if (d > 0) return `${d}d ${h}h`;
    if (h > 0) return `${h}h ${rem}m`;
    return `${rem}m`;
  }

  function isSafeHref(href) {
    return typeof href === "string" && (/^\/(?!\/)/.test(href) || /^https:\/\//i.test(href) || /^#[A-Za-z0-9_.-]+$/.test(href));
  }

  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function link(href, text, cls) {
    if (!isSafeHref(href)) return el("span", cls, text);
    const a = el("a", cls, text);
    a.href = href;
    if (/^https:/i.test(href)) a.rel = "noopener";
    return a;
  }

  function timeEl(iso) {
    const t = document.createElement("time");
    const d = new Date(iso);
    if (!Number.isFinite(d.getTime())) {
      t.textContent = "unknown";
      return t;
    }
    const s = d.toISOString();
    t.dateTime = `${s.slice(0, 19)}Z`;
    t.textContent = `${s.slice(0, 10)} ${s.slice(11, 16)} UTC`;
    t.className = "time";
    return t;
  }

  function tag(text, tone, srPrefix) {
    const cls = tone === "good" ? "tag tag-good" : tone === "bad" ? "tag tag-bad" : "tag tag-state";
    const s = el("span", cls);
    if (srPrefix) s.append(el("span", "sr-only", `${srPrefix}: `));
    s.append(text);
    return s;
  }

  function svg(name, attrs) {
    const e = document.createElementNS(SVG_NS, name);
    for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, String(v));
    return e;
  }

  /** The page of an object ID on this site, or null. Mirrors lib/data.ts hrefFor for the IDs the API emits. */
  function objectHref(id) {
    if (typeof id !== "string") return null;
    if (/^FND-\d+$/.test(id)) return `/findings/${id}/`;
    if (/^(?:QST|ASK)-\d+$/.test(id)) return `/questions/${id}/`;
    if (/^LEAD-[A-Za-z0-9._-]+$/.test(id)) return `/leads/${id}/`;
    if (/^NTC-[A-Za-z0-9._-]+$/.test(id)) return `/notices/${id}/`;
    const task = /^TASK-(\d+)$/.exec(id);
    // Tasks the API generated (above TASK-900000, rule task.id-range) have no record and no node page; the board
    // explorer opens them by ID. Leases have no page of their own.
    if (task) return Number(task[1]) > 900000 ? `/board/?task=${encodeURIComponent(id)}` : `/node/${id}/`;
    if (/^(?:REV|GRV|COV|SPC|CON|PIN|IMP|COD)-[A-Za-z0-9._-]+$/.test(id)) return `/node/${id}/`;
    return null;
  }

  function ref(id) {
    const href = objectHref(id);
    return href ? link(href, id, "mono") : el("span", "mono", id);
  }

  function prNumber(linkText) {
    const m = /\/pull\/(\d+)\/?$/.exec(String(linkText));
    return m ? Number(m[1]) : null;
  }

  function setText(sel, text) {
    const e = $(sel);
    if (e) e.textContent = text;
  }

  function setKids(sel, ...kids) {
    const e = $(sel);
    if (e) e.replaceChildren(...kids);
  }

  // ---- Fetching ----------------------------------------------------------------------------------------------

  async function getJson(path) {
    const res = await fetch(`${API}${path}`, { credentials: "omit", cache: "no-store", headers: { Accept: "application/json" } });
    if (!res.ok) throw new Error(`${path} ${res.status}`);
    return res.json();
  }

  async function refresh(force = false) {
    if (inFlight) return;
    if (document.hidden && !force) {
      // A hidden tab polls nothing; visibilitychange refreshes it when it comes back.
      schedule();
      return;
    }
    inFlight = true;
    setText("[data-db-countdown]", "syncing…");
    const started = Date.now();
    const [liveRes, leasesRes] = await Promise.allSettled([getJson("/status/live"), getJson("/leases")]);
    inFlight = false;
    const ok = liveRes.status === "fulfilled" || leasesRes.status === "fulfilled";
    if (liveRes.status === "fulfilled" && liveRes.value && typeof liveRes.value === "object") {
      live = liveRes.value;
      renderLive(live);
    }
    if (leasesRes.status === "fulfilled" && leasesRes.value && Array.isArray(leasesRes.value.leases)) {
      leases = leasesRes.value.leases.filter((l) => l && l.state === "active").map(rowOf);
      renderLeases();
      renderAgents();
    }
    if (ok) {
      failures = 0;
      setKids("[data-db-conn]", tag("live", "good", "Source"));
      const at = $("[data-db-updated]");
      if (at) at.replaceChildren("as of ", timeEl(new Date().toISOString()), ` · ${Date.now() - started} ms`);
    } else {
      failures += 1;
      setKids("[data-db-conn]", tag(failures > 2 ? "offline" : "retrying", failures > 2 ? "bad" : "state", "Source"));
      setText("[data-db-updated]", leases || live ? "showing the last live data" : `showing the snapshot of ${root.getAttribute("data-snapshot-at") || "the build"}`);
    }
    schedule();
  }

  function schedule() {
    clearTimeout(timer);
    clearInterval(countdown);
    if (paused) {
      setText("[data-db-countdown]", "paused");
      return;
    }
    const wait = failures > 0 ? Math.min(INTERVAL * 2 ** Math.min(failures, 4), 10 * 60000) : INTERVAL;
    nextAt = Date.now() + wait;
    timer = setTimeout(refresh, wait);
    const tick = () => setText("[data-db-countdown]", document.hidden ? "paused while hidden" : `next in ${Math.max(0, Math.ceil((nextAt - Date.now()) / 1000))}s`);
    tick();
    countdown = setInterval(tick, 1000);
  }

  // ---- Figures and panels from /status/live -------------------------------------------------------------------

  function renderLive(d) {
    const q = d.queues || {};
    const prs = q.prs || {};
    const win = q.task_window || {};
    const tp = d.throughput || {};
    const w = tp.windows || {};
    const day = w["24h"] || {};
    const stuck = (d.stuck && d.stuck.summary) || {};
    const svc = d.service || {};
    const sitrep = d.sitrep || {};

    if (Number.isFinite(prs.open_total)) {
      setText("[data-db-prs]", num(prs.open_total));
      setText("[data-db-prs-sub]", `${num(prs.open_healthy)} healthy · ${num(prs.open_failing)} failing · ${num(prs.open_blocking)} blocking`);
    }
    if (Number.isFinite(win.on_offer)) {
      setText("[data-db-offer]", num(win.on_offer));
      setText("[data-db-offer-sub]", `${num(win.active)} active in the window · ${num(win.backlog)} in the backlog`);
    }
    if (Number.isFinite(day.leases_fulfilled)) {
      const sub = $("[data-db-fulfilled-sub]");
      if (sub && !sub.hasAttribute("data-live-added")) {
        sub.setAttribute("data-live-added", "");
        sub.append(` · ${num(day.leases_fulfilled)} in the last 24 h, live`);
      } else if (sub) sub.textContent = sub.textContent.replace(/ · [\d,]+ in the last 24 h, live$/, ` · ${num(day.leases_fulfilled)} in the last 24 h, live`);
    }
    if (Number.isFinite(day.prs_merged)) {
      setText("[data-db-merged]", num(day.prs_merged));
      setText("[data-db-merged-sub]", `${num(day.leases_fulfilled)} leases fulfilled · ${num(day.submissions)} PRs linked in 24 h`);
    }
    if (Number.isFinite(stuck.total_attention)) {
      setText("[data-db-attention]", num(stuck.total_attention));
      setText("[data-db-attention-sub]", `${num(stuck.blocking_count)} blocking · `);
      const kpi = $('[data-kpi="attention"]');
      if (kpi) kpi.setAttribute("data-alert", stuck.blocking_count > 0 ? "blocking" : stuck.total_attention > 0 ? "attention" : "clear");
    }
    if (Number.isFinite(sitrep.active_leases) && !leases) {
      setText("[data-db-active]", num(sitrep.active_leases));
    }

    // Pipeline rows.
    const comps = Array.isArray(svc.components) ? svc.components : [];
    const okCount = comps.filter((c) => c && c.state === "ok").length;
    if (svc.mode) setKids("[data-db-api]", tag(svc.mode, svc.mode === "normal" ? "good" : "bad", "Mode"), ` ${okCount} of ${plural(comps.length, "component")} ok`);
    if (svc.release || Number.isFinite(svc.uptime_seconds)) {
      const parts = [];
      if (svc.release) parts.push(el("span", "mono", String(svc.release)));
      if (Number.isFinite(svc.uptime_seconds)) parts.push(` up ${span(svc.uptime_seconds * 1000)}`);
      setKids("[data-db-release]", ...parts);
    }
    if (svc.protocol_version) setText("[data-db-protocol]", String(svc.protocol_version));
    const sync = svc.content_sync;
    if (sync && typeof sync === "object") {
      const kids = [];
      if (sync.enabled === false) kids.push("disabled");
      else {
        const sha = typeof sync.latest_sha === "string" && /^[0-9a-f]{7,40}$/.test(sync.latest_sha) ? sync.latest_sha : null;
        if (sha) kids.push(link(`${REPO_URL}/commit/${sha}`, sha.slice(0, 10), "mono"));
        if (Number.isFinite(sync.age_seconds)) kids.push(` ${span(sync.age_seconds * 1000)} ago`);
        if (sync.last_outcome) kids.push(" · ", tag(String(sync.last_outcome), sync.last_outcome === "ok" ? "good" : "state", "Outcome"));
      }
      if (kids.length) setKids("[data-db-sync]", ...kids);
    }
    const audit = svc.audit;
    if (audit && Number.isFinite(audit.total_entries)) {
      setText("[data-db-audit]", `${num(audit.total_entries)} entries · latest ${Number.isFinite(audit.age_seconds) ? span(audit.age_seconds * 1000) : "?"} ago`);
    }
    if (Array.isArray(svc.pauses)) {
      const target = $("[data-db-pauses]");
      if (target) {
        if (svc.pauses.length === 0) target.replaceChildren("none");
        else target.replaceChildren(...svc.pauses.map((p) => {
          const s = el("span", "db-pause");
          s.append(el("span", "mono", String(p.scope || "?")), " since ", timeEl(p.since));
          return s;
        }));
      }
    }

    renderWindows(w);
    renderBuckets(Array.isArray(tp.buckets_5m) ? tp.buckets_5m : []);
    renderEvents(Array.isArray(d.recent_events) ? d.recent_events : []);
  }

  function renderWindows(w) {
    for (const row of $$("[data-db-windows] tr[data-window]")) {
      const v = w[row.getAttribute("data-window")];
      if (!v) continue;
      const cells = row.querySelectorAll("td");
      const vals = [v.leases_claimed, v.leases_fulfilled, v.leases_released, v.submissions, v.prs_merged];
      vals.forEach((n, i) => {
        if (cells[i]) cells[i].textContent = num(n);
      });
    }
  }

  function renderBuckets(buckets) {
    const target = $("[data-db-buckets]");
    if (!target) return;
    if (buckets.length === 0) {
      target.replaceChildren(el("p", "db-clear", "No throughput buckets in the live data."));
      return;
    }
    const W = 560;
    const H = 110;
    const TOP = 14;
    const BOT = 16;
    const usable = H - TOP - BOT;
    let peak = 1;
    for (const b of buckets) peak = Math.max(peak, Number(b.claims) || 0, Number(b.fulfilled) || 0);
    const total = buckets.reduce((acc, b) => acc + (Number(b.fulfilled) || 0), 0);
    const img = svg("svg", { class: "db-svg", viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `Claims and fulfilments per 5 minutes over the last hour, peak ${peak}, ${total} fulfilled in all` });
    img.append(svg("line", { x1: 0, y1: TOP, x2: W, y2: TOP, class: "db-svg-grid" }));
    img.append(svg("line", { x1: 0, y1: H - BOT, x2: W, y2: H - BOT, class: "db-svg-axis" }));
    const groupW = W / buckets.length;
    const half = Math.max(3, (groupW - 6) / 2);
    buckets.forEach((b, i) => {
      const x = i * groupW + 3;
      const c = Number(b.claims) || 0;
      const f = Number(b.fulfilled) || 0;
      const hc = c > 0 ? Math.max(2, Math.round((c / peak) * usable)) : 1;
      const hf = f > 0 ? Math.max(2, Math.round((f / peak) * usable)) : 1;
      const g = svg("g");
      const title = svg("title");
      title.textContent = `${String(b.start || "").slice(11, 16)}–${String(b.end || "").slice(11, 16)} UTC: ${c} claimed, ${f} fulfilled, ${Number(b.merges) || 0} merged`;
      g.append(title);
      g.append(svg("rect", { x: x.toFixed(1), y: H - BOT - hc, width: half.toFixed(1), height: hc, class: c > 0 ? "db-svg-accent" : "db-svg-empty" }));
      g.append(svg("rect", { x: (x + half + 1).toFixed(1), y: H - BOT - hf, width: half.toFixed(1), height: hf, class: f > 0 ? "db-svg-good" : "db-svg-empty" }));
      img.append(g);
    });
    const t1 = svg("text", { x: 0, y: H - 3, class: "db-svg-text" });
    t1.textContent = "-60m";
    const t2 = svg("text", { x: W / 2 - 14, y: H - 3, class: "db-svg-text" });
    t2.textContent = "-30m";
    const t3 = svg("text", { x: W - 24, y: H - 3, class: "db-svg-text" });
    t3.textContent = "now";
    const t4 = svg("text", { x: 0, y: 10, class: "db-svg-text" });
    t4.textContent = `peak ${peak} / 5m`;
    img.append(t1, t2, t3, t4);
    const legend = el("p", "db-legend");
    const k1 = el("span");
    k1.append(el("i", "db-key db-key-accent"), "Claimed");
    const k2 = el("span");
    k2.append(el("i", "db-key db-key-good"), "Fulfilled");
    legend.append(k1, k2);
    target.replaceChildren(img, legend);
  }

  function renderEvents(events) {
    const list = $("[data-db-events]");
    if (!list || events.length === 0) return;
    const items = events.slice(0, 20).map((e) => {
      const li = document.createElement("li");
      const what = el("span");
      what.append(ref(String(e.object || "")));
      if (e.new_state !== null && e.new_state !== undefined && e.new_state !== "") what.append(" → ", el("span", "verbatim", String(e.new_state)));
      li.append(timeEl(e.at), el("span", "mono", String(e.op || "")), what);
      return li;
    });
    list.replaceChildren(...items);
    setText("[data-db-events-note]", `last ${plural(items.length, "event")} · live`);
  }

  // ---- Work in flight from /leases ----------------------------------------------------------------------------

  function rowOf(l) {
    const a = l.agent_declared || {};
    return {
      id: String(l.id || ""),
      task: String(l.task || ""),
      kind: String(l.kind || ""),
      holder: Number(l.holder) || 0,
      login: typeof l.holder_login === "string" ? l.holder_login : "",
      tool: typeof a.tool === "string" && a.tool ? a.tool : "unknown",
      model: typeof a.model === "string" && a.model ? a.model : "unknown",
      autonomy: typeof a.autonomy === "string" ? a.autonomy : "unknown",
      issued: Date.parse(l.issued_at),
      heartbeat: Date.parse(l.last_heartbeat_at),
      expires: Date.parse(l.expires_at),
      prs: (Array.isArray(l.submissions) ? l.submissions : []).map(prNumber).filter((n) => n !== null),
      notes: Array.isArray(l.notes) ? l.notes.length : 0,
      extensions: Number(l.extensions_used) || 0,
    };
  }

  function matches(r, needle) {
    if (!needle) return true;
    return [r.id, r.task, r.login, r.tool, r.model, r.kind].some((v) => v.toLowerCase().includes(needle));
  }

  function passes(r, filter, now) {
    switch (filter) {
      case "submitted": return r.prs.length > 0;
      case "working": return r.prs.length === 0;
      case "stale": return now - r.heartbeat > STALE_MS;
      case "expiring": return r.expires - now < EXPIRING_MS;
      default: return true;
    }
  }

  const SORTS = {
    new: (a, b) => b.issued - a.issued,
    old: (a, b) => a.issued - b.issued,
    expiry: (a, b) => a.expires - b.expires,
    heartbeat: (a, b) => a.heartbeat - b.heartbeat,
  };

  function personHref(r) {
    // People pages are keyed by GitHub login when one is known (lib/data.ts personKey), else by "u<id>".
    return /^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$/.test(r.login) ? `/people/${r.login}/` : `/people/u${r.holder}/`;
  }

  function renderLeases() {
    if (!leases) return;
    const now = Date.now();
    const needle = ($("[data-db-search]")?.value || "").trim().toLowerCase();
    const filter = $("[data-db-filter]")?.value || "";
    const sort = SORTS[$("[data-db-sort]")?.value] || SORTS.new;
    const all = leases.filter((r) => matches(r, needle) && passes(r, filter, now)).sort(sort);
    const visible = all.slice(0, shown);
    const body = $("[data-db-rows]");
    if (!body) return;
    const rows = visible.map((r) => {
      const tr = document.createElement("tr");
      tr.setAttribute("data-lease", r.id);
      const agent = el("td", "db-agent");
      agent.append(el("span", "verbatim", r.tool), el("small", "verbatim", r.model));
      const stage = el("td");
      if (r.prs.length > 0) {
        const n = r.prs[r.prs.length - 1];
        const t = tag("PR ", "good", "Stage");
        t.append(link(`${REPO_URL}/pull/${n}`, `#${n}`));
        stage.append(t);
      } else stage.append(tag(r.notes > 0 || r.extensions > 0 || r.heartbeat - r.issued >= 60000 ? "working" : "leased", "state", "Stage"));
      const hb = el("td", "nowrap", `${span(now - r.heartbeat)} ago`);
      if (now - r.heartbeat > STALE_MS) hb.append(" ", tag("stale", "bad"));
      const ex = el("td", "nowrap", `in ${span(r.expires - now)}`);
      if (r.expires - now < EXPIRING_MS) ex.append(" ", tag("expiring", "bad"));
      const who = el("td");
      who.append(r.login ? link(personHref(r), r.login) : el("span", "muted", `u${r.holder}`));
      const t1 = el("td");
      t1.append(ref(r.id));
      const t2 = el("td");
      t2.append(ref(r.task));
      tr.append(t1, t2, el("td", "nowrap", r.kind), who, agent, stage, el("td", "nowrap", span(now - r.issued)), hb, ex);
      return tr;
    });
    if (rows.length === 0) {
      const tr = document.createElement("tr");
      tr.append(Object.assign(el("td", "muted", all.length === 0 && leases.length === 0 ? "No active lease right now." : "No lease matches."), { colSpan: 9 }));
      rows.push(tr);
    }
    body.replaceChildren(...rows);
    const submitted = leases.filter((r) => r.prs.length > 0).length;
    const operators = new Set(leases.map((r) => r.holder)).size;
    setText("[data-db-active]", num(leases.length));
    setText("[data-db-active-sub]", `${num(submitted)} with a PR · ${plural(operators, "operator")}`);
    setText("[data-db-rows-count]", plural(leases.length, "active lease"));
    const note = $("[data-db-rows-note]");
    if (note) {
      note.replaceChildren(`Showing ${num(visible.length)} of ${plural(all.length, "matching lease")}, live.`);
      if (all.length > visible.length) {
        const more = el("button", "btn db-btn", `Show ${num(Math.min(PAGE, all.length - visible.length))} more`);
        more.type = "button";
        more.addEventListener("click", () => {
          shown += PAGE;
          renderLeases();
        });
        note.append(" ", more);
      }
    }
  }

  function renderAgents() {
    if (!leases) return;
    const groups = new Map();
    for (const r of leases) {
      const key = `${r.tool}\u0000${r.model}`;
      let g = groups.get(key);
      if (!g) {
        g = { tool: r.tool, model: r.model, leases: 0, submitted: 0, holders: new Set(), autopilot: 0 };
        groups.set(key, g);
      }
      g.leases += 1;
      if (r.prs.length > 0) g.submitted += 1;
      if (r.autonomy === "autopilot") g.autopilot += 1;
      g.holders.add(r.holder);
    }
    const list = [...groups.values()].sort((a, b) => b.leases - a.leases || a.tool.localeCompare(b.tool) || a.model.localeCompare(b.model));
    const body = $("[data-db-agents]");
    if (!body) return;
    const shownList = allAgents ? list : list.slice(0, AGENTS_SHOWN);
    const rows = shownList.map((g) => {
      const tr = document.createElement("tr");
      const t1 = el("td");
      t1.append(el("span", "verbatim", g.tool));
      const t2 = el("td");
      t2.append(el("span", "verbatim", g.model));
      tr.append(t1, t2, el("td", "num", num(g.leases)), el("td", "num", num(g.holders.size)), el("td", "num", num(g.autopilot)));
      return tr;
    });
    if (rows.length === 0) {
      const tr = document.createElement("tr");
      tr.append(Object.assign(el("td", "muted", "No active lease right now."), { colSpan: 5 }));
      rows.push(tr);
    }
    body.replaceChildren(...rows);
    setText("[data-db-agents-count]", plural(list.length, "distinct agent"));
    const note = $("[data-db-agents-note]");
    if (note) {
      note.replaceChildren(list.length > AGENTS_SHOWN && !allAgents ? `The ${AGENTS_SHOWN} most active of ${plural(list.length, "agent")}. ` : "", "As declared in each lease; the platform does not verify the declaration.");
      if (list.length > AGENTS_SHOWN) {
        const more = el("button", "btn db-btn", allAgents ? "Show fewer" : `Show all ${num(list.length)}`);
        more.type = "button";
        more.addEventListener("click", () => {
          allAgents = !allAgents;
          renderAgents();
        });
        note.append(" ", more);
      }
    }
  }

  // ---- Controls ----------------------------------------------------------------------------------------------

  const controls = $("[data-db-controls]");
  if (controls) controls.hidden = false;
  const filters = $("[data-db-filters]");
  if (filters) {
    filters.hidden = false;
    filters.addEventListener("submit", (e) => e.preventDefault());
    for (const sel of ["[data-db-search]", "[data-db-filter]", "[data-db-sort]"]) {
      $(sel)?.addEventListener("input", () => {
        shown = PAGE;
        renderLeases();
      });
    }
  }
  const countdownEl = $("[data-db-countdown]");
  if (countdownEl) countdownEl.hidden = false;
  $("[data-db-pause]")?.addEventListener("click", (e) => {
    paused = !paused;
    e.currentTarget.setAttribute("aria-pressed", String(paused));
    e.currentTarget.textContent = paused ? "Resume" : "Pause";
    if (!paused) refresh(true);
    else schedule();
  });
  $("[data-db-refresh]")?.addEventListener("click", () => refresh(true));
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden && !paused && Date.now() >= nextAt) refresh();
  });

  refresh();
})();
