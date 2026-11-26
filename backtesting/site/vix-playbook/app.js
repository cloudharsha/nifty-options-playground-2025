/* VIX Playbook — static site. Reads window.PLAYBOOK from data.js (built by
   backtesting/python/vix-playbook/build_vix_playbook.py). No dependencies. */
(function () {
  "use strict";
  const D = window.PLAYBOOK;
  const app = document.getElementById("app");
  const tip = document.getElementById("tip");
  if (!D) { app.innerHTML = "<h1>data.js missing</h1><p>Run <code>python backtesting/python/vix-playbook/build_vix_playbook.py</code> first.</p>"; return; }

  const S = Object.fromEntries(D.strategies.map(s => [s.id, s]));
  const CAND = D.strategies.filter(s => s.role === "candidate");
  const BN = D.bands;
  const NB = BN.length;
  const BAND_EDGES = [0, 12, 14, 16, 18, 20, 24, 999];
  const PRIORITY = { adj_daily: 0.002, straddle50: 0.001, exp_straddle: 0 };
  const VARIANT = {
    always_wf: { name: "Always on", desc: "Every sleeve trades every eligible day; intraday slot = daily adjusted straddle", color: "--s2" },
    walkforward_veto: { name: "VIX-switched (veto rule)", desc: "Walk-forward: a band is switched off only after past data showed it losing", color: "--s1" },
    walkforward: { name: "VIX-switched (evidence rule)", desc: "Walk-forward: a band is switched on only after past data showed it winning", color: "--s3" },
    insample_veto_wf: { name: "Veto rule, in-sample", desc: "Rules fitted on all data (hindsight)", color: null },
    insample_wf: { name: "Evidence rule, in-sample", desc: "Rules fitted on all data (hindsight)", color: null },
  };

  /* ---------------- helpers ---------------- */
  const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const rs = x => (x < 0 ? "−₹" : "₹") + Math.abs(Math.round(x)).toLocaleString("en-IN");
  const lakh = x => (x < 0 ? "−₹" : "₹") + (Math.abs(x) / 1e5).toFixed(2) + "L";
  const sgn = (x, d = 1) => (x > 0 ? "+" : x < 0 ? "−" : "") + Math.abs(x).toFixed(d);
  const cls = x => (x > 0 ? "pos" : x < 0 ? "neg" : "");
  const pct = (a, b) => (b ? (100 * a / b) : 0);
  const ms = d => Date.parse(d + "T00:00:00Z");
  const bandOf = v => BAND_EDGES.findIndex((e, i) => v >= e && v < BAND_EDGES[i + 1]);
  const bandLabel = i => (i === 0 ? "below 12" : i === NB - 1 ? "24 and above" : `${BAND_EDGES[i]} to ${BAND_EDGES[i + 1]}`);
  const fmtDate = d => new Date(ms(d)).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
  const roleBadge = r => r === "candidate" ? '<span class="badge b-in">✓ In the playbook</span>'
    : r === "reference" ? '<span class="badge b-ref">◆ Reference</span>' : '<span class="badge b-avoid">✕ Avoid</span>';

  function showTip(html, ev) {
    tip.innerHTML = html; tip.hidden = false;
    const r = tip.getBoundingClientRect();
    let x = ev.clientX + 14, y = ev.clientY + 14;
    if (x + r.width > innerWidth - 8) x = ev.clientX - r.width - 14;
    if (y + r.height > innerHeight - 8) y = ev.clientY - r.height - 14;
    tip.style.left = Math.max(8, x) + "px"; tip.style.top = Math.max(8, y) + "px";
  }
  const hideTip = () => { tip.hidden = true; };

  /* ---------------- the production playbook (veto rule, all data) ---------------- */
  function plan(b) {
    const intr = CAND.filter(s => s.slot === "intraday");
    const allowed = intr.filter(s => s.bands[b].ok);
    const score = s => (s.bands[b].n >= D.min_n ? s.bands[b].mean : 0) + (PRIORITY[s.id] || 0);
    allowed.sort((a, c) => score(c) - score(a));
    const nonExpiry = allowed.filter(s => s.id !== "exp_straddle");
    return {
      pick: nonExpiry[0] || null,              // normal sessions
      expiryPick: allowed[0] || null,          // expiry sessions (expiry-day straddle eligible)
      intradayAllowed: allowed,
      weekly: CAND.filter(s => s.slot === "weekly" && s.bands[b].ok),
      directional: CAND.filter(s => s.slot === "directional" && s.bands[b].ok),
      off: CAND.filter(s => !s.bands[b].ok),
    };
  }
  const proven = (s, b) => s.bands[b].on;
  const unproven = (s, b) => (s && !s.bands[b].on) ? ` <span class="badge b-ref" title="Allowed because nothing shows it losing here, but there is no proven edge either">unproven</span>` : "";
  const nameChip = (s, b) => `<a class="chip ${proven(s, b) ? "on" : "ok"}" href="#/strategy/${s.id}" title="${proven(s, b) ? "Proven edge in this band" : "Allowed: no losing evidence"}">${esc(s.short)}</a>`;

  /* ---------------- charts ---------------- */
  function niceTicks(lo, hi, n) {
    const span = hi - lo || 1, step0 = span / n, mag = Math.pow(10, Math.floor(Math.log10(step0)));
    const step = [1, 2, 2.5, 5, 10].map(k => k * mag).find(s => span / s <= n) || 10 * mag;
    const out = []; for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(10));
    return out;
  }
  function lineChart(el, series, o = {}) {
    const W = Math.max(320, el.clientWidth), H = o.height || 300;
    const lab = W > 560 && series.length > 1;
    const m = { l: 62, r: lab ? 150 : 14, t: 14, b: 28 };
    let xs = [], ys = o.zero ? [0] : [];
    series.forEach(s => s.points.forEach(p => { xs.push(ms(p[0])); ys.push(p[1]); }));
    const x0 = Math.min(...xs), x1 = Math.max(...xs);
    let y0 = Math.min(...ys), y1 = Math.max(...ys);
    if (o.yMin != null) y0 = Math.min(y0, o.yMin);
    const pad = (y1 - y0) * 0.06; y1 += pad; if (!o.zero && !o.yMin) y0 -= pad;
    const X = t => m.l + (t - x0) / (x1 - x0) * (W - m.l - m.r);
    const Y = v => m.t + (1 - (v - y0) / (y1 - y0)) * (H - m.t - m.b);
    const yt = niceTicks(y0, y1, 5);
    let g = "";
    yt.forEach(v => { g += `<line class="gridline" x1="${m.l}" x2="${W - m.r}" y1="${Y(v)}" y2="${Y(v)}"/><text class="tick" x="${m.l - 8}" y="${Y(v) + 4}" text-anchor="end">${o.yfmt ? o.yfmt(v) : v}</text>`; });
    if (o.zero) g += `<line class="baseline" x1="${m.l}" x2="${W - m.r}" y1="${Y(0)}" y2="${Y(0)}"/>`;
    (o.hlines || []).forEach(h => { if (h.v > y0 && h.v < y1) g += `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(h.v)}" y2="${Y(h.v)}" stroke="${css("--axis")}" stroke-dasharray="3 4"/><text class="tick" x="${W - m.r + 4}" y="${Y(h.v) + 4}">${h.label}</text>`; });
    const yA = new Date(x0).getUTCFullYear(), yB = new Date(x1).getUTCFullYear();
    for (let y = yA; y <= yB + 1; y++) { const t = Date.UTC(y, 0, 1); if (t >= x0 && t <= x1) g += `<line class="gridline" x1="${X(t)}" x2="${X(t)}" y1="${m.t}" y2="${H - m.b}" opacity=".6"/><text class="tick" x="${X(t)}" y="${H - 8}" text-anchor="middle">${y}</text>`; }
    series.forEach(s => {
      const col = s.color.startsWith("--") ? css(s.color) : s.color;
      const d = s.points.map((p, i) => (i ? "L" : "M") + X(ms(p[0])).toFixed(1) + "," + Y(p[1]).toFixed(1)).join("");
      g += `<path d="${d}" fill="none" stroke="${col}" stroke-width="${s.width || 2}" stroke-linejoin="round" stroke-linecap="round"/>`;
    });
    if (lab) { // direct labels, de-collided
      const ends = series.map(s => ({ s, y: Y(s.points[s.points.length - 1][1]) })).sort((a, b) => a.y - b.y);
      for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 16) ends[i].y = ends[i - 1].y + 16;
      ends.forEach(e => { const col = css(e.s.color); g += `<circle cx="${W - m.r + 8}" cy="${e.y - 4}" r="4" fill="${col}"/><text class="dlabel" x="${W - m.r + 16}" y="${e.y}">${esc(e.s.label || e.s.name)}</text>`; });
    }
    el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.aria || "line chart")}">${g}<line class="xhair" x1="0" x2="0" y1="${m.t}" y2="${H - m.b}" visibility="hidden"/><g class="dots"></g><rect x="${m.l}" y="${m.t}" width="${W - m.l - m.r}" height="${H - m.t - m.b}" fill="transparent"/></svg>`;
    const svg = el.querySelector("svg"), xh = svg.querySelector(".xhair"), dots = svg.querySelector(".dots");
    const idx = series.map(s => s.points.map(p => ms(p[0])));
    svg.querySelector("rect").addEventListener("mousemove", ev => {
      const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * W / r.width;
      const t = x0 + (px - m.l) / (W - m.l - m.r) * (x1 - x0);
      xh.setAttribute("x1", px); xh.setAttribute("x2", px); xh.setAttribute("visibility", "visible");
      let rows = "", dd = "", when = null;
      series.forEach((s, k) => {
        const a = idx[k]; let lo = 0, hi = a.length - 1, j = -1;
        while (lo <= hi) { const mid = (lo + hi) >> 1; if (a[mid] <= t) { j = mid; lo = mid + 1; } else hi = mid - 1; }
        if (j < 0) return;
        const p = s.points[j]; when = when || p[0];
        const col = css(s.color);
        dd += `<circle cx="${X(a[j])}" cy="${Y(p[1])}" r="4.5" fill="${col}" stroke="${css("--card")}" stroke-width="2"/>`;
        rows += `<div class="r"><span><i style="background:${col}"></i>${esc(s.name)}</span><b>${o.tfmt ? o.tfmt(p[1]) : p[1]}</b></div>`;
      });
      dots.innerHTML = dd;
      showTip(`<div class="t">${when ? fmtDate(new Date(t).toISOString().slice(0, 10)) : ""}</div>${rows}`, ev);
    });
    svg.querySelector("rect").addEventListener("mouseleave", () => { xh.setAttribute("visibility", "hidden"); dots.innerHTML = ""; hideTip(); });
  }
  function barChart(el, items, o = {}) {
    const W = Math.max(320, el.clientWidth), H = o.height || 240, m = { l: 52, r: 10, t: 18, b: 44 };
    const vals = items.map(i => i.value ?? 0);
    let y0 = Math.min(0, ...vals), y1 = Math.max(0, ...vals);
    const pad = (y1 - y0) * 0.12 || 1; y1 += pad; if (y0 < 0) y0 -= pad;
    const Y = v => m.t + (1 - (v - y0) / (y1 - y0)) * (H - m.t - m.b);
    const bw = (W - m.l - m.r) / items.length, w = Math.min(46, bw * 0.62);
    let g = "";
    niceTicks(y0, y1, 4).forEach(v => { g += `<line class="gridline" x1="${m.l}" x2="${W - m.r}" y1="${Y(v)}" y2="${Y(v)}"/><text class="tick" x="${m.l - 8}" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
    items.forEach((it, i) => {
      const cx = m.l + bw * i + bw / 2;
      g += `<text class="tick" x="${cx}" y="${H - 24}" text-anchor="middle" style="fill:var(--ink-2);font-weight:600">${esc(it.label)}</text><text class="tick" x="${cx}" y="${H - 9}" text-anchor="middle">n=${it.n}</text>`;
      if (it.value == null) return;
      const v = it.value, top = Y(Math.max(v, 0)), bot = Y(Math.min(v, 0)), h = Math.max(1, bot - top);
      const col = v >= 0 ? css("--pos-pole") : css("--neg-pole");
      const r = Math.min(4, h);
      const path = v >= 0
        ? `M${cx - w / 2},${bot}V${top + r}Q${cx - w / 2},${top} ${cx - w / 2 + r},${top}H${cx + w / 2 - r}Q${cx + w / 2},${top} ${cx + w / 2},${top + r}V${bot}Z`
        : `M${cx - w / 2},${top}V${bot - r}Q${cx - w / 2},${bot} ${cx - w / 2 + r},${bot}H${cx + w / 2 - r}Q${cx + w / 2},${bot} ${cx + w / 2},${bot - r}V${top}Z`;
      g += `<path d="${path}" fill="${col}" opacity="${it.faded ? 0.35 : 1}"/>`;
      g += `<text class="dlabel" x="${cx}" y="${v >= 0 ? top - 5 : bot + 13}" text-anchor="middle">${sgn(v)}</text>`;
      g += `<rect class="hit" data-i="${i}" x="${cx - bw / 2}" y="${m.t}" width="${bw}" height="${H - m.t - m.b}" fill="transparent"/>`;
    });
    g += `<line class="baseline" x1="${m.l}" x2="${W - m.r}" y1="${Y(0)}" y2="${Y(0)}"/>`;
    el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.aria || "bar chart")}">${g}</svg>`;
    el.querySelectorAll(".hit").forEach(h => {
      h.addEventListener("mousemove", ev => showTip(o.tip(items[+h.dataset.i]), ev));
      h.addEventListener("mouseleave", hideTip);
    });
  }
  function divColor(v, max) {
    const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
    const a = hex(css("--neutral-cell")), b = hex(v >= 0 ? css("--pos-pole") : css("--neg-pole"));
    const t = Math.pow(Math.min(1, Math.abs(v) / max), 0.75);
    const c = a.map((x, i) => Math.round(x + (b[i] - x) * t));
    const lum = (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255;
    return { bg: `rgb(${c})`, fg: lum < 0.55 ? "#fff" : "#0b0b0b" };
  }

  /* ---------------- flowcharts ---------------- */
  function flow(nodes, edges, W, H, aria) {
    const box = n => {
      const lines = n.t.split("\n");
      const ty = n.y + n.h / 2 - (lines.length - 1) * 8 + 4;
      const txt = lines.map((l, i) => `<text x="${n.x + n.w / 2}" y="${ty + i * 16}" text-anchor="middle" class="${n.c === "start" ? "w" : i === 0 && n.bold ? "b" : ""}">${esc(l)}</text>`).join("");
      if (n.c === "dec") {
        const cx = n.x + n.w / 2, cy = n.y + n.h / 2;
        return `<polygon class="box dec" points="${cx},${n.y} ${n.x + n.w},${cy} ${cx},${n.y + n.h} ${n.x},${cy}"/>${txt}`;
      }
      return `<rect class="box ${n.c || ""}" x="${n.x}" y="${n.y}" width="${n.w}" height="${n.h}" rx="10"/>${txt}`;
    };
    const N = Object.fromEntries(nodes.map(n => [n.id, n]));
    const pt = (n, side) => ({ b: [n.x + n.w / 2, n.y + n.h], t: [n.x + n.w / 2, n.y], l: [n.x, n.y + n.h / 2], r: [n.x + n.w, n.y + n.h / 2] }[side]);
    const e = edges.map(([a, sa, b, sb, label, via]) => {
      const p = pt(N[a], sa), q = pt(N[b], sb);
      let d;
      if (via === "h") d = `M${p[0]},${p[1]} H${q[0]} V${q[1]}`;
      else if (via === "v") d = `M${p[0]},${p[1]} V${q[1]} H${q[0]}`;
      else d = `M${p[0]},${p[1]} L${q[0]},${q[1]}`;
      const lx = via === "h" ? (p[0] + q[0]) / 2 : p[0] + 6, ly = via === "h" ? p[1] - 6 : (p[1] + q[1]) / 2 + 4;
      return `<path class="edge" d="${d}"/>` + (label ? `<text class="lab" x="${lx}" y="${ly}" text-anchor="${via === "h" ? "middle" : "start"}">${esc(label)}</text>` : "");
    }).join("");
    return `<div class="flow card"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(aria)}"><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z"/></marker></defs>${e}${nodes.map(box).join("")}</svg></div>`;
  }
  function dailyFlow() {
    const W = 760, c = 230, w = 300, r = 520, rw = 220;
    const nodes = [
      { id: "a", x: c - w / 2, y: 10, w, h: 48, c: "start", t: "After the close: read the India VIX close" },
      { id: "b", x: c - w / 2, y: 86, w, h: 52, t: "Find tomorrow's band\n<12 · 12–14 · 14–16 · 16–18 · 18–20 · 20–24 · 24+", bold: true },
      { id: "c", x: c - 120, y: 166, w: 240, h: 84, c: "dec", t: "Positions\nalready open?" },
      { id: "c2", x: r - rw / 2, y: 180, w: rw, h: 56, t: "Keep them — each exits by\nits own rules. No forced exit.", c: "act" },
      { id: "d", x: c - w / 2, y: 278, w, h: 64, t: "09:20 — intraday slot\nRun the ONE straddle allowed in this\nband with the best edge", bold: true, c: "act" },
      { id: "e", x: c - 120, y: 370, w: 240, h: 84, c: "dec", t: "First session\nafter expiry?" },
      { id: "e2", x: r - rw / 2, y: 384, w: rw, h: 56, t: "Open the weekly adjusted\nstraddle if the band allows", c: "act" },
      { id: "f", x: c - w / 2, y: 482, w, h: 56, t: "Directional sleeves: on a new\nsignal, enter only if the band allows", c: "act" },
      { id: "g", x: c - 120, y: 566, w: 240, h: 84, c: "dec", t: "Nothing allowed\nin this band?" },
      { id: "g2", x: r - rw / 2, y: 580, w: rw, h: 56, t: "Stay flat in that slot.\nCash is a position.", c: "stop" },
      { id: "h", x: c - w / 2, y: 678, w, h: 44, t: "Repeat tomorrow with the new close" },
    ];
    const edges = [
      ["a", "b", "b", "t"], ["b", "b", "c", "t"], ["c", "r", "c2", "l", "yes", "h"], ["c", "b", "d", "t", "no / also"],
      ["d", "b", "e", "t"], ["e", "r", "e2", "l", "yes", "h"], ["e", "b", "f", "t", "no / also"],
      ["f", "b", "g", "t"], ["g", "r", "g2", "l", "yes", "h"], ["g", "b", "h", "t", "no"],
    ];
    return flow(nodes, edges, W, 732, "Daily decision flowchart for the VIX playbook");
  }
  function structureFlow() {
    const W = 760;
    const nodes = [
      { id: "v", x: 280, y: 8, w: 200, h: 44, c: "start", t: "Prior-session VIX band" },
      { id: "a", x: 10, y: 96, w: 230, h: 76, t: "Intraday premium slot\nDaily adj. straddle · Straddle 50% SL\n· Expiry-day straddle (pick one)", bold: true },
      { id: "b", x: 265, y: 96, w: 230, h: 76, t: "Weekly sleeve\nWeekly adjusted straddle\n(1 lot, held to expiry−1)", bold: true },
      { id: "c", x: 520, y: 96, w: 230, h: 76, t: "Directional sleeves\nSupertrend synthetic future\n· 25-SMA overnight ITM 200", bold: true },
      { id: "p", x: 255, y: 214, w: 250, h: 48, c: "act", t: "Combined VIX-switched book" },
    ];
    const edges = [["v", "b", "a", "t", "", "v"], ["v", "b", "b", "t"], ["v", "b", "c", "t", "", "v"], ["a", "b", "p", "l", "", "v"], ["b", "b", "p", "t"], ["c", "b", "p", "r", "", "v"]];
    return flow(nodes, edges, W, 272, "How the combined strategy is assembled");
  }

  /* ---------------- pages ---------------- */
  const latest = D.latest_vix;
  function nowCard() {
    const b = latest.band, p = plan(b);
    const li = [];
    li.push(`<li><b>Intraday:</b> ${p.pick ? `<a href="#/strategy/${p.pick.id}">${esc(p.pick.name)}</a>${unproven(p.pick, b)}` : "flat — nothing allowed"}${p.expiryPick && p.expiryPick !== p.pick ? ` (expiry day: <a href="#/strategy/${p.expiryPick.id}">${esc(p.expiryPick.short)}</a>)` : ""}</li>`);
    li.push(`<li><b>Weekly:</b> ${p.weekly.length ? p.weekly.map(s => `<a href="#/strategy/${s.id}">${esc(s.short)}</a>`).join(", ") : "off"}</li>`);
    li.push(`<li><b>Directional:</b> ${p.directional.length ? p.directional.map(s => `<a href="#/strategy/${s.id}">${esc(s.short)}</a>`).join(", ") : "off"}</li>`);
    return `<div class="now"><div class="muted small">Last VIX close in the data · ${fmtDate(latest.date)}</div>
      <div style="display:flex;align-items:baseline;gap:12px;margin:6px 0 4px"><span class="vixnum">${latest.close.toFixed(2)}</span><span class="badge b-ref">Band ${BN[b]}</span></div>
      <div class="small muted">The playbook for the next session:</div><ul>${li.join("")}</ul>
      ${p.pick && !p.pick.bands[b].on ? `<p class="small muted">In this band the intraday straddles are only allowed: nothing shows them losing here, but there's no proven edge either. Consider a smaller size.</p>` : ""}
      <a class="small" href="#/playbook">See every band →</a></div>`;
  }
  function stratCard(s) {
    const on = s.bands.map((b, i) => `<span class="chip ${b.on ? "on" : b.ok ? "ok" : "off"}" title="VIX ${bandLabel(i)}">${BN[i]}</span>`).join("");
    return `<a class="card scard" href="#/strategy/${s.id}">
      <div style="display:flex;justify-content:space-between;gap:8px;align-items:start"><h3>${esc(s.name)}</h3>${roleBadge(s.role)}</div>
      <p>${esc(s.what.split(". ")[0])}.</p>
      <div class="chips" aria-label="VIX bands">${on}</div>
      <div class="row"><span>${s.period[0].slice(0, 4)}–${s.period[1].slice(0, 4)} · ${s.trades} trades</span><b class="${cls(s.total)}">${lakh(s.total)}</b></div></a>`;
  }
  function pageHome() {
    const P = D.portfolio, v = P.walkforward_veto, a = P.always_wf;
    return `
    <section class="hero">
      <div>
        <div class="crumb">NIFTY options · 2020–2026 backtests</div>
        <h1>Which strategy to run at which VIX level</h1>
        <p class="lede">A playbook built from this repo's six-year NIFTY option backtests. Each evening the India VIX close puts tomorrow into one of seven bands. Each band switches strategies on or off, and the combined book trades only what that band allows.</p>
        <p class="sub">India VIX ran from ${Math.min(...D.vix.map(x => x[1])).toFixed(1)} to ${Math.max(...D.vix.map(x => x[1])).toFixed(1)} between ${D.vix[0][0].slice(0, 4)} and ${D.vix[D.vix.length - 1][0].slice(0, 4)}. Below 14, almost no premium-selling strategy earns its costs. From 14 to 20 most of them do. Above 20, results depend on the era.</p>
      </div>
      ${nowCard()}
    </section>

    <h2>The combined strategy</h2>
    <p class="sub">Three slots, one gate. The VIX band decides what each slot may open; open positions are never force-closed.</p>
    ${structureFlow()}
    <div class="grid g4" style="margin-top:14px">
      <div class="tile hl"><div class="k">VIX-switched, walk-forward</div><div class="v">${lakh(v.total)}</div><div class="d">${v.start.slice(0, 4)}–${v.end.slice(0, 4)} · CAGR ${v.cagr.toFixed(1)}% on ${lakh(D.portfolio_capital)}</div></div>
      <div class="tile hl"><div class="k">Max drawdown, switched</div><div class="v">${lakh(v.maxdd)}</div><div class="d">vs ${lakh(a.maxdd)} always-on (${sgn(pct(v.maxdd - a.maxdd, a.maxdd), 0)}%)</div></div>
      <div class="tile"><div class="k">Always on, same window</div><div class="v">${lakh(a.total)}</div><div class="d">CAGR ${a.cagr.toFixed(1)}%</div></div>
      <div class="tile"><div class="k">Profit ÷ drawdown</div><div class="v">${(v.total / v.maxdd).toFixed(1)} <span class="muted" style="font-size:15px">vs ${(a.total / a.maxdd).toFixed(1)}</span></div><div class="d">switched vs always-on</div></div>
    </div>
    <div class="callout warn"><b>Can't watch the screen?</b> Only the expiry-day straddle and strangle run with zero monitoring: every exit is a stop or a timed order placed at entry. <a href="#/no-monitoring">See the no-monitoring setup →</a></div>
    <div class="callout"><b>Bottom line.</b> Out of sample, switching by VIX gave up about ${Math.round(pct(a.total - v.total, a.total))}% of the profit for a ${Math.round(pct(a.maxdd - v.maxdd, a.maxdd))}% smaller worst drawdown. It is a risk filter, not a profit engine. <a href="#/combined">Full results →</a></div>

    <h2>Strategies in the playbook</h2>
    <p class="sub">Green chips are VIX bands with a proven edge, grey chips are allowed (no losing evidence), and struck-through chips are switched off.</p>
    <div class="grid g3">${CAND.map(stratCard).join("")}</div>
    <h2>Tested and rejected</h2>
    <p class="sub">No VIX band rescues these. They are kept as evidence, not as options.</p>
    <div class="grid g3">${D.strategies.filter(s => s.role !== "candidate").map(stratCard).join("")}</div>`;
  }

  function pagePlaybook() {
    const total = D.vix.length, counts = Array(NB).fill(0);
    D.vix.forEach(([, v]) => counts[bandOf(v)]++);
    const maxc = Math.max(...counts);
    const rungs = [];
    for (let b = NB - 1; b >= 0; b--) {
      const p = plan(b);
      rungs.push(`<div class="rung ${b === latest.band ? "current" : ""}">
        <div class="lbl"><b>${BN[b]}</b><span>${counts[b]} days · ${pct(counts[b], total).toFixed(0)}%${b === latest.band ? " · now" : ""}</span><div class="bar" style="width:${(100 * counts[b] / maxc).toFixed(0)}%"></div></div>
        <div class="body">
          <div class="slot"><h4>Intraday slot</h4>${p.pick ? `<div class="pick"><a href="#/strategy/${p.pick.id}">${esc(p.pick.name)}</a>${unproven(p.pick, b)}</div>` : '<div class="pick neg">Flat</div>'}
            ${p.expiryPick && p.expiryPick !== p.pick ? `<div class="small">Expiry day: <a href="#/strategy/${p.expiryPick.id}">${esc(p.expiryPick.short)}</a></div>` : ""}
            <div class="small muted">${p.intradayAllowed.length > 1 ? "Also allowed: " + p.intradayAllowed.filter(s => s !== p.pick && s !== p.expiryPick).map(s => esc(s.short)).join(", ") : ""}</div></div>
          <div class="slot"><h4>Weekly sleeve</h4><div class="chips">${p.weekly.length ? p.weekly.map(s => nameChip(s, b)).join("") : '<span class="chip off">Weekly adj. straddle</span>'}</div></div>
          <div class="slot"><h4>Directional</h4><div class="chips">${CAND.filter(s => s.slot === "directional").map(s => s.bands[b].ok ? nameChip(s, b) : `<span class="chip off">${esc(s.short)}</span>`).join("")}</div></div>
        </div></div>`);
    }
    // heatmap
    const vals = D.strategies.flatMap(s => s.bands.filter(b => b.n >= D.min_n).map(b => Math.abs(b.mean)));
    const max = Math.min(40, Math.max(...vals));
    const rows = D.strategies.map(s => `<tr><td class="l"><a href="#/strategy/${s.id}">${esc(s.name)}</a><br><span class="small muted">${s.role === "candidate" ? "playbook" : s.role}</span></td>${s.bands.map((b, i) => {
      if (b.n < D.min_n) return `<td class="cell thin" data-s="${s.id}" data-b="${i}">–<small>n=${b.n}</small></td>`;
      const c = divColor(b.mean, max);
      return `<td class="cell" data-s="${s.id}" data-b="${i}" style="background:${c.bg};color:${c.fg}">${sgn(b.mean)}${b.on ? " ✓" : !b.ok ? " ✕" : ""}<small>n=${b.n}</small></td>`;
    }).join("")}</tr>`).join("");
    const ramp = [-1, -.6, -.3, 0, .3, .6, 1].map(t => `<span style="background:${divColor(t * max, max).bg}"></span>`).join("");
    const years = Object.keys(D.band_days);
    const yrows = years.map(y => `<tr><td>${y}</td>${D.band_days[y].map(n => { const c = divColor(n / 2.2, 100); return `<td style="background:${n ? c.bg : "transparent"};color:${n ? c.fg : "var(--muted)"}">${n || "·"}</td>`; }).join("")}<td>${D.band_days[y].reduce((a, b) => a + b, 0)}</td></tr>`).join("");
    return `<div class="crumb"><a href="#/">Home</a> / VIX map</div>
    <h1>The VIX map</h1>
    <p class="lede">What to run in each band, from the highest VIX to the lowest. The band is set by the previous session's India VIX close, so it is known before the 09:20 entries.</p>
    <div class="legend"><span><span class="chip on">name</span> proven edge (mean &gt; 0, t ≥ ${D.min_t})</span><span><span class="chip ok">name</span> allowed (no losing evidence)</span><span><span class="chip off">name</span> switched off</span></div>
    <div class="ladder">${rungs.join("")}</div>
    <div class="callout warn"><b>Why "allowed" and not only "proven"?</b> The strict rule ("trade only bands with a proven edge") sat out ${D.portfolio.walkforward.picks.counts.flat || 0} of ${D.portfolio.walkforward.picks.days} sessions in walk-forward testing and earned ${lakh(D.portfolio.walkforward.total)} against ${lakh(D.portfolio.walkforward_veto.total)}. Bands like VIX &lt; 12 had no history before 2023, so a strict rule could never switch them on. The veto rule trades by default and steps aside only where the record shows losses. <a href="#/combined">Compare both →</a></div>

    <h2>Strategy × VIX band heatmap</h2>
    <p class="sub">Net P/L per share in basis points of NIFTY (10 bps at NIFTY 25,000 ≈ ₹25/share ≈ ₹1,600 per 65-lot). ✓ = proven edge, ✕ = vetoed. Hover a cell for detail.</p>
    <div class="legend"><span>loss</span><span class="ramp">${ramp}</span><span>profit</span><span class="muted">· – = fewer than ${D.min_n} trades</span></div>
    <div class="tbl-wrap"><table class="heat" id="heat"><thead><tr><th>Strategy</th>${BN.map(b => `<th style="text-align:center">${b}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div>

    <h2>How many days each band gets, by year</h2>
    <p class="sub">This is the main thing to keep in mind when reading the map. High VIX is almost all 2020–22, and VIX below 12 is almost all 2023–26. So the extreme bands are tested in one market era each.</p>
    <div class="tbl-wrap"><table><thead><tr><th>Year</th>${BN.map(b => `<th>${b}</th>`).join("")}<th>Total</th></tr></thead><tbody>${yrows}</tbody></table></div>`;
  }
  function wirePlaybook() {
    document.querySelectorAll("#heat td.cell").forEach(td => {
      td.addEventListener("mousemove", ev => {
        const s = S[td.dataset.s], i = +td.dataset.b, b = s.bands[i], e1 = s.eras["2020-22"][i], e2 = s.eras["2023-26"][i];
        showTip(`<div class="t">${esc(s.name)} · VIX ${bandLabel(i)}</div>
          <div class="r"><span>Mean bps/share</span><b>${b.n ? sgn(b.mean) : "–"}</b></div>
          <div class="r"><span>t-stat</span><b>${b.n ? b.t.toFixed(2) : "–"}</b></div>
          <div class="r"><span>Win rate</span><b>${b.n ? b.win + "%" : "–"}</b></div>
          <div class="r"><span>Trades</span><b>${b.n}</b></div>
          <div class="r"><span>Net rupees</span><b>${rs(s.rupees[i])}</b></div>
          <div class="r"><span>2020–22 / 2023–26</span><b>${e1.n >= 15 ? sgn(e1.mean) : "–"} / ${e2.n >= 15 ? sgn(e2.mean) : "–"}</b></div>`, ev);
      });
      td.addEventListener("mouseleave", hideTip);
    });
  }

  function pageSwitching() {
    const trans = [];
    for (let b = 0; b < NB - 1; b++) {
      const lo = plan(b), hi = plan(b + 1), ch = [];
      if ((lo.pick && lo.pick.id) !== (hi.pick && hi.pick.id)) ch.push(`Intraday: <b>${lo.pick ? esc(lo.pick.short) : "flat"}</b> → <b>${hi.pick ? esc(hi.pick.short) : "flat"}</b>`);
      if ((lo.expiryPick && lo.expiryPick.id) !== (hi.expiryPick && hi.expiryPick.id)) ch.push(`Expiry day: <b>${lo.expiryPick ? esc(lo.expiryPick.short) : "flat"}</b> → <b>${hi.expiryPick ? esc(hi.expiryPick.short) : "flat"}</b>`);
      const ids = p => new Set([...p.weekly, ...p.directional].map(s => s.id));
      const a = ids(lo), c = ids(hi);
      CAND.forEach(s => { if (a.has(s.id) && !c.has(s.id)) ch.push(`Stop opening <b>${esc(s.short)}</b>`); if (!a.has(s.id) && c.has(s.id)) ch.push(`Start opening <b>${esc(s.short)}</b>`); });
      trans.push(`<tr><td>${BN[b]} ⇄ ${BN[b + 1]}</td><td class="l">${ch.length ? ch.join("<br>") : '<span class="muted">No change</span>'}</td><td class="l small muted">${ch.length ? "Rising: apply as written. Falling: apply in reverse." : ""}</td></tr>`);
    }
    const pk = D.portfolio.walkforward_veto.picks;
    return `<div class="crumb"><a href="#/">Home</a> / Switching</div>
    <h1>How to switch when VIX moves</h1>
    <p class="lede">The whole procedure takes one number, read once a day after the close. The flowchart below is the full daily routine.</p>
    <div class="grid" style="grid-template-columns:1fr;max-width:820px">
      ${dailyFlow()}
      <div>
        <h3 style="margin-top:0">The switching rules</h3>
        <ol class="steps">
          <li><b>Read the band after the close.</b> Use the published India VIX <i>close</i> of today for tomorrow. Do not use the intraday VIX at 09:20; the backtest never saw it.</li>
          <li><b>Gate new entries only.</b> A band change never closes an open position. The weekly straddle runs to its exit, and a Supertrend holding runs to its flip.</li>
          <li><b>One intraday straddle per day.</b> All three intraday candidates sell an ATM straddle at 09:20. Running two would double the same risk, so the band picks one.</li>
          <li><b>Expiry day is different.</b> On expiry sessions the expiry-day straddle is also eligible. It takes the slot where its band edge is the strongest.</li>
          <li><b>Flat is allowed.</b> When nothing is allowed in a slot, that slot sits out. The money stays as margin buffer.</li>
          <li><b>Re-fit once a year.</b> The walk-forward test re-derived the band rules each January from earlier years only. Do the same, rather than reacting to one bad week.</li>
        </ol>
        <div class="callout warn"><b>Spikes are the danger zone.</b> The 2024–26 jumps above 20 (election result, tariff shock) lost money for the daily adjusted straddle and the 25-SMA overnight, even though 2020–22 high VIX was profitable. If VIX gaps up by 25% or more in a day, consider halving size until the band settles. That rule is a judgement call and was not backtested.</div>
      </div>
    </div>

    <h2>What changes at each boundary</h2>
    <p class="sub">Read each row upward when VIX rises and downward when it falls. Rows that say "no change" are the quiet boundaries.</p>
    <div class="tbl-wrap"><table><thead><tr><th>Boundary</th><th style="text-align:left">Change</th><th style="text-align:left">Note</th></tr></thead><tbody>${trans.join("")}</tbody></table></div>

    <h2>How often it switches</h2>
    <p class="sub">In the walk-forward test (${D.portfolio.walkforward_veto.start.slice(0, 4)}–${D.portfolio.walkforward_veto.end.slice(0, 4)}) the intraday slot changed strategy on ${pk.switches} of ${pk.days} sessions (${pct(pk.switches, pk.days).toFixed(0)}%). That is mostly the hand-off between normal days and expiry days, and between the 12–14 and 14–16 bands.</p>
    <div class="grid g4">${Object.entries(pk.counts).sort((a, b) => b[1] - a[1]).map(([k, n]) => `<div class="tile"><div class="k">${k === "flat" ? "Flat" : esc(S[k].short)}</div><div class="v">${n}</div><div class="d">${pct(n, pk.days).toFixed(0)}% of sessions</div></div>`).join("")}</div>

    <h2>India VIX, 2020–2026</h2>
    <p class="sub">Dashed lines are the band boundaries. The 2020 crash and the 2024–26 spikes are the episodes that decide the high bands.</p>
    <div class="card"><div class="chart" id="vixChart"></div></div>`;
  }
  function wireSwitching() {
    const el = document.getElementById("vixChart");
    lineChart(el, [{ name: "India VIX", color: "--s1", points: D.vix, width: 1.4 }], {
      height: 280, aria: "India VIX daily close", hlines: [12, 14, 16, 18, 20, 24].map(v => ({ v, label: String(v) })),
      yfmt: v => v, tfmt: v => v.toFixed(2),
    });
  }

  function ddSeries(curve) { let pk = 0; return curve.map(([d, e]) => { pk = Math.max(pk, e); return [d, e - pk]; }); }
  function pageCombined() {
    const P = D.portfolio, keys = ["walkforward_veto", "always_wf", "walkforward"];
    const tiles = keys.map(k => { const p = P[k]; return `<div class="tile ${k === "walkforward_veto" ? "hl" : ""}"><div class="k"><span class="legend" style="margin:0"><span><span class="sw" style="background:var(${VARIANT[k].color})"></span>${VARIANT[k].name}</span></span></div><div class="v">${lakh(p.total)}</div><div class="d">CAGR ${p.cagr.toFixed(1)}% · max DD ${lakh(p.maxdd)} · P/DD ${(p.total / p.maxdd).toFixed(1)}</div></div>`; }).join("");
    const allK = ["always_wf", "walkforward_veto", "walkforward", "insample_veto_wf", "insample_wf"];
    const years = Object.keys(P.always_wf.yearly);
    const yrows = years.map(y => `<tr><td>${y}</td>${allK.map(k => { const v = P[k].yearly[y] || 0; return `<td class="${cls(v)}">${lakh(v)}</td>`; }).join("")}</tr>`).join("");
    const tot = `<tr><td><b>Total</b></td>${allK.map(k => `<td class="${cls(P[k].total)}"><b>${lakh(P[k].total)}</b></td>`).join("")}</tr>
      <tr><td>Max drawdown</td>${allK.map(k => `<td>${lakh(P[k].maxdd)}</td>`).join("")}</tr>
      <tr><td>CAGR on ${lakh(D.portfolio_capital)}</td>${allK.map(k => `<td>${P[k].cagr.toFixed(2)}%</td>`).join("")}</tr>
      <tr><td>Winning days</td>${allK.map(k => `<td>${P[k].win_days}%</td>`).join("")}</tr>`;
    const sl = ["adj_daily", "straddle50", "exp_straddle", "adj_weekly", "sma_itm200", "supertrend"];
    const srows = sl.map(id => `<tr><td><a href="#/strategy/${id}">${esc(S[id].name)}</a></td>${["always_wf", "walkforward_veto", "walkforward"].map(k => { const v = P[k].sleeves[id] || 0; return `<td class="${cls(v)}">${v ? lakh(v) : "–"}</td>`; }).join("")}</tr>`).join("");
    return `<div class="crumb"><a href="#/">Home</a> / Combined results</div>
    <h1>The combined VIX-switched strategy</h1>
    <p class="lede">All the playbook strategies run together, each one gated by the VIX band. The test window is ${fmtDate(P.walkforward_veto.start)} to ${fmtDate(P.walkforward_veto.end)}. The rules for each year were fitted on earlier years only, and 2020 was used for training alone.</p>
    <div class="grid g3">${tiles}</div>
    <div class="callout"><b>Verdict.</b> The veto-rule book made ${lakh(P.walkforward_veto.total)} against ${lakh(P.always_wf.total)} for running everything all the time. That is ${Math.round(pct(P.always_wf.total - P.walkforward_veto.total, P.always_wf.total))}% less profit for a ${Math.round(pct(P.always_wf.maxdd - P.walkforward_veto.maxdd, P.always_wf.maxdd))}% smaller worst drawdown, so profit ÷ drawdown improves from ${(P.always_wf.total / P.always_wf.maxdd).toFixed(1)} to ${(P.walkforward_veto.total / P.walkforward_veto.maxdd).toFixed(1)}. The strict evidence rule was too cautious. It sat out most of 2023's record low-VIX market, which it had never seen, and earned ${lakh(P.walkforward.total)}.</div>

    <h2>Equity curve</h2>
    <p class="sub">Cumulative net P/L, booked on each position's exit date.</p>
    <div class="card"><div class="chart" id="eqChart"></div></div>
    <h2>Drawdown from peak</h2>
    <p class="sub">This is where the gate earns its keep. The deepest drawdown for every variant was the slide from September to November 2024, and the switched books gave back less.</p>
    <div class="card"><div class="chart" id="ddChart"></div></div>

    <h2>Year by year</h2>
    <p class="sub">The last two columns use rules fitted on all data. They are shown only to measure how much hindsight is worth; you could not have traded them.</p>
    <div class="tbl-wrap"><table><thead><tr><th>Year</th>${allK.map(k => `<th>${VARIANT[k].name}</th>`).join("")}</tr></thead><tbody>${yrows}${tot}</tbody></table></div>

    <h2>Where the money came from</h2>
    <div class="tbl-wrap"><table><thead><tr><th>Sleeve</th>${["always_wf", "walkforward_veto", "walkforward"].map(k => `<th>${VARIANT[k].name}</th>`).join("")}</tr></thead><tbody>${srows}</tbody></table></div>

    <h2>How the book is built</h2>
    <ul class="tight">
      <li><b>Intraday slot:</b> at most one ATM straddle per session, chosen from the daily adjusted straddle (300 qty), the 50%-stop straddle (~300 qty) and, on expiry days, the expiry-day straddle (~300 qty). The pick is whichever one is allowed and had the highest band edge in the training data.</li>
      <li><b>Weekly sleeve:</b> the weekly adjusted straddle (1 lot), gated at each weekly entry.</li>
      <li><b>Directional sleeves:</b> Supertrend synthetic future (65 qty) and 25-SMA overnight ITM 200, gated at each entry.</li>
      <li><b>Capital:</b> CAGR uses ${rs(D.portfolio_capital)}. That is the expiry-day straddle's peak margin for the intraday slot plus the weekly, 25-SMA and Supertrend bases. It is a reference figure, not SPAN margin.</li>
      <li><b>Costs:</b> each sleeve keeps its own cost model (flat ₹25/order for some, full statutory for others). See each strategy page.</li>
    </ul>`;
  }
  function wireCombined() {
    const P = D.portfolio, keys = ["walkforward_veto", "always_wf", "walkforward"];
    const ser = f => keys.map(k => ({ name: VARIANT[k].name, label: VARIANT[k].name.replace("VIX-switched ", "Switched "), color: VARIANT[k].color, points: f(P[k].curve) }));
    lineChart(document.getElementById("eqChart"), ser(c => c), { height: 320, zero: true, yfmt: v => (v / 1e5) + "L", tfmt: v => lakh(v), aria: "Equity curves" });
    lineChart(document.getElementById("ddChart"), ser(ddSeries), { height: 220, zero: true, yfmt: v => (v / 1e5) + "L", tfmt: v => lakh(v), aria: "Drawdown curves" });
  }

  function pageStrategies() {
    return `<div class="crumb"><a href="#/">Home</a> / Strategies</div><h1>All strategies</h1>
    <p class="lede">Every strategy the playbook draws on, plus the ones that were tested and rejected. Click one for its rules and its VIX profile.</p>
    <h2>In the playbook</h2><div class="grid g3">${CAND.map(stratCard).join("")}</div>
    <h2>Reference and rejected</h2><div class="grid g3">${D.strategies.filter(s => s.role !== "candidate").map(stratCard).join("")}</div>`;
  }

  function pageStrategy(id) {
    const s = S[id]; if (!s) return `<h1>Not found</h1><p><a href="#/strategies">All strategies</a></p>`;
    const best = s.bands.map((b, i) => [b, i]).filter(([b]) => b.n >= D.min_n).sort((a, c) => c[0].mean - a[0].mean)[0];
    const years = Object.keys(s.yearly);
    const wfYears = Object.keys(s.wf);
    const eraRows = ["2020-22", "2023-26"].map(e => `<tr><td>${e}</td>${s.eras[e].map(b => `<td class="${b.n >= 15 ? cls(b.mean) : "muted"}">${b.n >= 15 ? sgn(b.mean) : "–"}<span class="muted small"> (${b.n})</span></td>`).join("")}</tr>`).join("");
    const wfRows = wfYears.map(y => `<tr><td>${y}</td>${s.wf[y].map(on => `<td style="text-align:center">${on ? '<span class="chip on">on</span>' : '<span class="muted">·</span>'}</td>`).join("")}</tr>`).join("");
    return `<div class="crumb"><a href="#/">Home</a> / <a href="#/strategies">Strategies</a> / ${esc(s.short)}</div>
    <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"><h1 style="margin-right:4px">${esc(s.name)}</h1>${roleBadge(s.role)}</div>
    <p class="lede">${esc(s.what)}</p>
    <div class="grid g4">
      <div class="tile"><div class="k">Net P/L</div><div class="v ${cls(s.total)}">${lakh(s.total)}</div><div class="d">${fmtDate(s.period[0])} – ${fmtDate(s.period[1])}</div></div>
      <div class="tile"><div class="k">CAGR</div><div class="v">${s.cagr.toFixed(1)}%</div><div class="d">on ${lakh(s.capital)} base</div></div>
      <div class="tile"><div class="k">Max drawdown</div><div class="v">${lakh(s.maxdd)}</div><div class="d">${s.trades} trades · ${s.win}% winners</div></div>
      <div class="tile"><div class="k">Best VIX band</div><div class="v">${best ? BN[best[1]] : "–"}</div><div class="d">${best ? sgn(best[0].mean) + " bps/share, n=" + best[0].n : ""}</div></div>
    </div>
    <h2>Rules</h2><ul class="tight">${s.rules.map(r => `<li>${esc(r)}</li>`).join("")}</ul>
    <p class="small">${s.summary ? `<a href="${s.summary}">Backtest summary file</a> · ` : ""}<a href="${s.doc}">Family results doc</a></p>

    <h2>By VIX band</h2>
    <p class="sub">Mean net P/L per share in bps of NIFTY. Faded bars have fewer than ${D.min_n} trades. Hover for detail.</p>
    <div class="card"><div class="chart" id="bandChart"></div></div>
    <h3>Same, split by era</h3>
    <p class="sub">A band edge that shows up in both eras is the one to trust.</p>
    <div class="tbl-wrap"><table><thead><tr><th>Era</th>${BN.map(b => `<th>${b}</th>`).join("")}</tr></thead><tbody>${eraRows}</tbody></table></div>
    <h3>Walk-forward: bands with a proven edge each year (evidence rule)</h3>
    <p class="sub">Each row uses only the trades before that year.</p>
    <div class="tbl-wrap"><table><thead><tr><th>Year</th>${BN.map(b => `<th style="text-align:center">${b}</th>`).join("")}</tr></thead><tbody>${wfRows}</tbody></table></div>
    <h2>Net P/L by year</h2>
    <div class="tbl-wrap"><table><thead><tr>${years.map(y => `<th>${y}</th>`).join("")}</tr></thead><tbody><tr>${years.map(y => `<td class="${cls(s.yearly[y])}">${lakh(s.yearly[y])}</td>`).join("")}</tr></tbody></table></div>`;
  }
  function wireStrategy(id) {
    const s = S[id]; if (!s) return;
    barChart(document.getElementById("bandChart"), s.bands.map((b, i) => ({ label: BN[i], value: b.n ? b.mean : null, n: b.n, faded: b.n < D.min_n, b, i })), {
      height: 260, aria: "Mean bps per share by VIX band",
      tip: it => `<div class="t">VIX ${bandLabel(it.i)}</div><div class="r"><span>Mean bps/share</span><b>${it.b.n ? sgn(it.b.mean) : "–"}</b></div><div class="r"><span>t-stat</span><b>${it.b.n ? it.b.t : "–"}</b></div><div class="r"><span>Win rate</span><b>${it.b.n ? it.b.win + "%" : "–"}</b></div><div class="r"><span>Net rupees</span><b>${rs(s.rupees[it.i])}</b></div><div class="r"><span>Status</span><b>${it.b.on ? "proven" : it.b.ok ? "allowed" : "vetoed"}</b></div>`,
    });
  }

  function pageMethod() {
    return `<div class="crumb"><a href="#/">Home</a> / Method</div><h1>Method and caveats</h1>
    <p class="lede">How every number on this site was produced, and where it can mislead.</p>
    <h2>Data</h2><ul class="tight">
      <li>Trades come from each strategy's existing backtest output in <code>backtesting/results/</code>. Nothing is re-simulated, and each file's traded rows are reconciled to the total in its summary before use.</li>
      <li>India VIX daily closes come from <code>backtesting/data/india_vix_daily.csv</code> (${D.vix[0][0]} to ${D.vix[D.vix.length - 1][0]}). NIFTY closes come from the 5-minute spot file.</li></ul>
    <h2>No lookahead</h2><ul class="tight">
      <li>A trade's band is the VIX close of the session <i>before</i> its entry. The entry day's own close is not known at 09:20.</li>
      <li>Walk-forward rules for year Y use only trades that entered before 1 January Y. 2020 is training only.</li></ul>
    <h2>Comparing across years</h2><ul class="tight">
      <li>Rupee P/L is not comparable across 2020–26. Lot sizes moved (75 → 50 → 25 → 75 → 65), and NIFTY went from about 10k to about 25k. The band analysis uses <b>net rupees per share in basis points of the prior-session NIFTY close</b>.</li></ul>
    <h2>The two switching rules</h2><ul class="tight">
      <li><b>Evidence rule:</b> a band is ON when it has ≥ ${D.min_n} trades, mean &gt; 0 and t-stat ≥ ${D.min_t}.</li>
      <li><b>Veto rule</b> (the playbook): a band is ON unless it has ≥ ${D.min_n} trades, mean &lt; 0 and t-stat ≤ −${D.min_t}.</li>
      <li>Both rules were fixed before the walk-forward run. The thresholds were not tuned to its result.</li></ul>
    <h2>Caveats</h2><ul class="tight">
      <li><b>Hindsight:</b> the bands (12/14/16/18/20/24) were chosen after looking at the data. Only the walk-forward columns are free of that.</li>
      <li><b>Era confound:</b> 351 of the 392 days with VIX ≥ 20 fall in 2020–22. The few recent spikes behaved worse for short premium than the 2020–22 record suggests.</li>
      <li><b>Small samples:</b> expiry-only strategies have about 30–60 trades per band.</li>
      <li><b>Fills:</b> every strategy is filled at the recorded 1-minute price. That is optimistic on gap days, and gap days cluster in high VIX.</li>
      <li><b>Costs differ:</b> some sleeves charge flat ₹25/order with 0.5-point slippage, others the full statutory schedule.</li>
      <li><b>Capital:</b> the bases are reference figures, not SPAN margin. The daily adjusted straddle's ₹3L base understates what a 300-qty naked straddle really needs.</li>
      <li><b>Not traded live.</b> This is research, not advice.</li></ul>
    <h2>Rebuild</h2>
    <p>From the repo root, run <code>python backtesting/python/vix-playbook/build_vix_playbook.py</code>, then <code>python -m http.server 8000 -d backtesting</code>, and open <code>http://localhost:8000/site/vix-playbook/</code>.</p>`;
  }

  /* ---------------- no-monitoring ---------------- */
  const TOUCH = ["None", "One check a day", "Continuous"];
  function pageNoMon() {
    const SB = Object.fromEntries((D.nomon_simple || []).map(r => [r.key, r]));
    if (!SB.exp_straddle) return `<h1>Rebuild needed</h1><p>Run the generator again to add the no-monitoring data.</p>`;
    const core = SB.exp_straddle, safe = SB.exp_str100, daily = SB.daily, f14 = SB.exp_straddle_14;
    const lvlRows = [...D.strategies].sort((a, b) => a.monitor - b.monitor || b.total - a.total).map(s => `<tr>
      <td><a href="#/strategy/${s.id}">${esc(s.name)}</a></td>
      <td class="l"><span class="badge ${s.monitor === 0 ? "b-in" : s.monitor === 1 ? "b-ref" : "b-avoid"}">${TOUCH[s.monitor]}</span></td>
      <td class="l small">${esc(s.monitor_text)}</td>
      <td class="${cls(s.total)}">${lakh(s.total)}</td>
      <td>${s.monitor === 0 && s.total > 0 ? "✓" : s.monitor === 1 && s.total > 0 ? "~" : "✕"}</td></tr>`).join("");
    const order = ["exp_straddle", "exp_straddle_14", "exp_str100", "exp_str100_14", "daily", "daily_14", "daily_14_sma"];
    const years = Object.keys(daily.yearly);
    const brows = order.map(k => { const r = SB[k]; return `<tr${k === "exp_straddle" ? ' style="font-weight:600"' : ""}>
      <td class="l">${esc(r.label)}${r.floor ? ' <span class="badge b-ref" title="The 14 floor was picked after looking at the band table">hindsight</span>' : ""}${r.touch ? ' <span class="badge b-ref">1 check/day</span>' : ""}</td>
      <td class="${cls(r.total)}">${lakh(r.total)}</td><td>${lakh(r.maxdd)}</td><td>${(r.total / r.maxdd).toFixed(1)}</td><td>${r.cagr.toFixed(1)}%</td><td>${lakh(r.capital)}</td><td>${r.days}</td>
      ${years.map(y => { const v = r.yearly[y] || 0; return `<td class="${cls(v)}">${(v / 1e5).toFixed(1)}</td>`; }).join("")}</tr>`; }).join("");
    const lot = 65, lots = 5;
    return `<div class="crumb"><a href="#/">Home</a> / No-monitoring</div>
    <h1>Strategies you don't have to watch</h1>
    <p class="lede">A strategy needs no monitoring when every exit is already in the system as an order the moment you enter: a stop-loss order on each leg and a timed square-off. After that you never look at the screen.</p>

    <div class="grid g3" style="margin-top:16px">
      <div class="tile hl"><div class="k">Recommended core · expiry-day straddle</div><div class="v">${lakh(core.total)}</div><div class="d">max DD ${lakh(core.maxdd)} · profit ÷ DD ${(core.total / core.maxdd).toFixed(1)} · ${core.days} trades, once a week</div></div>
      <div class="tile"><div class="k">Lower risk · expiry-day strangle ±100</div><div class="v">${lakh(safe.total)}</div><div class="d">max DD ${lakh(safe.maxdd)} · profit ÷ DD ${(safe.total / safe.maxdd).toFixed(1)}</div></div>
      <div class="tile"><div class="k">Every-day 50%-SL straddle (not recommended)</div><div class="v">${lakh(daily.total)}</div><div class="d">max DD ${lakh(daily.maxdd)} · profit ÷ DD ${(daily.total / daily.maxdd).toFixed(1)} · losing years ${years.filter(y => daily.yearly[y] < 0).join(", ")}</div></div>
    </div>
    <div class="callout"><b>Recommendation.</b> Sell the ATM straddle on weekly expiry day only, with a 50% stop on each leg, and close at 15:20. Every order goes in at 09:20. From ${core.start.slice(0, 4)} to mid-${core.end.slice(0, 4)} it made ${lakh(core.total)} with a worst drawdown of ${lakh(core.maxdd)}. Trading the same straddle every day added ${lakh(daily.total - core.total)} of profit but ${lakh(daily.maxdd - core.maxdd)} more drawdown, and lost money in ${years.filter(y => daily.yearly[y] < 0).join(" and ")}. If you want a smaller swing, use the ±100 strangle.</div>

    <h2>The no-monitoring books, ${core.start.slice(0, 4)}–${core.end.slice(0, 4)}</h2>
    <p class="sub">Same window as the walk-forward tests. Year columns are ₹ lakh. "Hindsight" rows skip days when the previous VIX close was below 14. That floor came from the band analysis on all the data, so treat its improvement as optimistic. It mainly cuts drawdown: for the expiry straddle, ${lakh(core.maxdd)} becomes ${lakh(f14.maxdd)}, for ${lakh(core.total - f14.total)} less profit.</p>
    <div class="tbl-wrap"><table><thead><tr><th>Book</th><th>Net</th><th>Max DD</th><th>P ÷ DD</th><th>CAGR</th><th>Capital</th><th>Trades</th>${years.map(y => `<th>${y}</th>`).join("")}</tr></thead><tbody>${brows}</tbody></table></div>
    <div class="card" style="margin-top:14px"><div class="chart" id="nmChart"></div></div>

    <h2>Your expiry-day routine</h2>
    <p class="sub">This is the exact order set the backtest assumed. NIFTY weekly expiry is Tuesday from September 2025. If that's a holiday, expiry moves to the previous trading day.</p>
    <ol class="steps">
      <li><b>The evening before (optional VIX filter).</b> If the India VIX close is below 14, skip this week. Expiry days below 14 averaged about +0.8 bps, close to nothing after costs.</li>
      <li><b>09:20: sell the ATM straddle</b> of the contract expiring today. ATM is the strike nearest to spot. If the CE and PE premiums differ by more than 20%, move both strikes together by 50 points until they balance. The backtest used about 300 qty (now ${lots} lots × ${lot} = ${lot * lots}).</li>
      <li><b>Immediately: one stop-loss BUY order per leg</b>, with the trigger at 1.5 × that leg's sell price. The legs are independent: when one stops, the other keeps running.</li>
      <li><b>Immediately: schedule the exit at 15:20</b> for anything still open. Use your broker's scheduled or basket exit, or intraday auto square-off if it fires at about the same time.</li>
      <li><b>Walk away.</b> No re-entry, no adjustment, no target. That's the strategy that was tested.</li>
    </ol>

    <div class="callout bad"><b>The one risk an unwatched order can't handle.</b> In the backtest, a stop that gaps through fills at the next price that traded. In real index-option trading, stops are usually stop-<i>limit</i> orders, and in a fast spike the limit can be skipped entirely, leaving a naked short leg open. Mitigations, none of them backtested here:
      <ul class="tight"><li>Set the limit well beyond the trigger, for example a trigger at 1.5× and a limit at 1.8×.</li>
      <li>Buy cheap far-OTM wings at entry so the worst case is capped.</li>
      <li>Set a price alert on your phone as a last-resort check.</li></ul>
      Also budget margin: about ₹11L modelled peak margin for 300 qty naked, less with wings.</div>

    <h2>Which strategies need watching</h2>
    <p class="sub">✓ = profitable and fully hands-off · ~ = one check a day · ✕ = needs a screen or loses money.</p>
    <div class="tbl-wrap"><table><thead><tr><th>Strategy</th><th style="text-align:left">Monitoring</th><th style="text-align:left">What you'd have to do</th><th>Net P/L</th><th>Fits</th></tr></thead><tbody>${lvlRows}</tbody></table></div>
    <div class="callout warn"><b>If you can spare one look a day:</b> about 15:15, read the 25-SMA signal and place the 25-SMA overnight ITM 200 trade; it exits next session on a timed order. Added to the straddle book (VIX ≥ 14), it gives ${lakh(SB.daily_14_sma.total)} with a ${lakh(SB.daily_14_sma.maxdd)} max drawdown on ${lakh(SB.daily_14_sma.capital)}. It is a directional bet, though, and it lost money in the 2024–26 VIX spikes.</div>`;
  }
  function wireNoMon() {
    const SB = Object.fromEntries((D.nomon_simple || []).map(r => [r.key, r]));
    if (!SB.exp_straddle) return;
    lineChart(document.getElementById("nmChart"), [
      { name: "Expiry-day straddle", label: "Expiry straddle", color: "--s1", points: SB.exp_straddle.curve },
      { name: "Expiry-day strangle ±100", label: "Expiry strangle ±100", color: "--s3", points: SB.exp_str100.curve },
      { name: "50%-SL straddle every day", label: "Every-day straddle", color: "--s2", points: SB.daily.curve },
    ], { height: 300, zero: true, yfmt: v => (v / 1e5) + "L", tfmt: v => lakh(v), aria: "Equity curves of the no-monitoring books" });
  }

  /* ---------------- router ---------------- */
  const routes = [
    [/^#?\/?$/, () => [pageHome(), null, "/"]],
    [/^#\/playbook$/, () => [pagePlaybook(), wirePlaybook, "/playbook"]],
    [/^#\/switching$/, () => [pageSwitching(), wireSwitching, "/switching"]],
    [/^#\/combined$/, () => [pageCombined(), wireCombined, "/combined"]],
    [/^#\/strategies$/, () => [pageStrategies(), null, "/strategies"]],
    [/^#\/no-monitoring$/, () => [pageNoMon(), wireNoMon, "/no-monitoring"]],
    [/^#\/strategy\/(\w+)$/, m => [pageStrategy(m[1]), () => wireStrategy(m[1]), "/strategies"]],
    [/^#\/method$/, () => [pageMethod(), null, "/method"]],
  ];
  let rewire = null, lastHash = null;
  function render() {
    hideTip();
    const h = location.hash || "#/";
    for (const [re, fn] of routes) {
      const m = h.match(re);
      if (!m) continue;
      const [html, wire, nav] = fn(m);
      app.innerHTML = html;
      rewire = wire;
      if (wire) wire();
      document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("active", a.getAttribute("href") === "#" + nav));
      if (h !== lastHash) { window.scrollTo(0, 0); lastHash = h; }
      return;
    }
    app.innerHTML = `<h1>Page not found</h1><p><a href="#/">Home</a></p>`;
  }
  addEventListener("hashchange", render);
  let rt; addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(() => { if (rewire) rewire(); }, 150); });

  /* theme toggle: per-viewer convenience only */
  const btn = document.getElementById("themeBtn");
  try { const t = localStorage.getItem("vixpb-theme"); if (t) document.documentElement.dataset.theme = t; } catch (e) { /* storage unavailable */ }
  btn.addEventListener("click", () => {
    const cur = document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const next = cur === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("vixpb-theme", next); } catch (e) { /* ignore */ }
    render();
  });
  render();
})();
