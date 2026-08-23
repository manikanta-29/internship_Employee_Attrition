"""
05 - Interactive Dashboard Builder
=====================================
Employee Attrition Analysis Project — covers brief Step 9.

This produces a self-contained, filterable HTML dashboard as a practical
stand-in for Tableau/Power BI, which can't be produced as a native
.twbx/.pbix file from a script. `data/cleaned_attrition_data.csv` is the
file to import into Tableau or Power BI directly for the native version —
see reports/tableau_powerbi_guide.md.

Charts are hand-drawn SVG (vanilla JS), not a CDN-loaded charting library:
this sandbox's egress proxy blocks third-party CDNs (confirmed via
`curl -I https://cdnjs.cloudflare.com/...` -> 403 host_not_allowed), and a
dashboard that only renders with a working internet connection to one
specific CDN is a fragile deliverable regardless. Zero external JS
dependencies means it also works fully offline.

Run from project root:  python src/build_dashboard.py
Output: dashboard.html (project root)
"""

import os
import json
import pandas as pd

from utils import load_clean_data, BASE_DIR, REPORTS_DIR

DASHBOARD_COLS = [
    "Department", "JobRole", "OverTime", "WorkLifeBalance",
    "JobSatisfaction", "Attrition", "MonthlyIncome", "Age", "MaritalStatus",
]


def build_row_payload(df: pd.DataFrame):
    slim = df[DASHBOARD_COLS].copy()
    slim.columns = ["d", "r", "o", "w", "j", "a", "i", "age", "m"]
    return slim.to_dict(orient="records")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Employee Attrition — Departures Board</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root{
    --bg:#12151c; --panel:#1b212b; --panel-alt:#212836; --border:#2b3242;
    --text:#edeff3; --muted:#8993a8;
    --stayed:#5faf9c; --left:#e0a438; --accent:#4fa3d1;
  }
  *{box-sizing:border-box;}
  body{
    margin:0; background:var(--bg); color:var(--text);
    font-family:'Inter',system-ui,sans-serif; -webkit-font-smoothing:antialiased;
    padding-bottom:48px;
  }
  .wrap{max-width:920px; margin:0 auto; padding:0 16px;}
  .eyebrow{
    font-family:'JetBrains Mono',monospace; text-transform:uppercase;
    letter-spacing:.09em; font-size:.68rem; color:var(--muted);
  }
  header{border-bottom:1px solid var(--border); padding:28px 0 20px;}
  h1{
    font-size:1.55rem; line-height:1.25; margin:.35em 0 .1em; font-weight:700;
    letter-spacing:-.01em;
  }
  header p.sub{color:var(--muted); margin:.2em 0 18px; font-size:.85rem;}
  .ticker{
    font-family:'JetBrains Mono',monospace; font-size:.82rem;
    background:var(--panel); border:1px solid var(--border); border-radius:6px;
    padding:10px 14px; color:var(--text); display:flex; flex-wrap:wrap; gap:6px 0;
  }
  .ticker b{color:var(--left);}
  .ticker .sep{color:var(--muted); margin:0 10px;}
  @media (prefers-reduced-motion: no-preference){
    .ticker .sep{animation:blink 1.6s steps(1) infinite;}
  }
  @keyframes blink{50%{opacity:.25;}}

  .controls{
    display:flex; align-items:center; gap:10px; margin:22px 0 6px; flex-wrap:wrap;
  }
  .controls label{font-size:.78rem; color:var(--muted); font-family:'JetBrains Mono',monospace;}
  select{
    background:var(--panel); color:var(--text); border:1px solid var(--border);
    border-radius:6px; padding:8px 10px; font-family:'Inter',sans-serif; font-size:.85rem;
  }
  select:focus{outline:2px solid var(--accent); outline-offset:1px;}

  .kpi-grid{
    display:grid; grid-template-columns:repeat(2,1fr); gap:10px; margin:16px 0 28px;
  }
  @media (min-width:640px){ .kpi-grid{grid-template-columns:repeat(4,1fr);} }
  .kpi{
    background:var(--panel); border:1px solid var(--border); border-radius:8px;
    padding:14px 12px;
  }
  .kpi .label{font-size:.66rem; color:var(--muted); font-family:'JetBrains Mono',monospace;
    text-transform:uppercase; letter-spacing:.06em;}
  .kpi .value{
    font-family:'JetBrains Mono',monospace; font-weight:700; font-size:1.5rem;
    margin-top:4px; font-variant-numeric:tabular-nums;
  }
  .kpi .value.left{color:var(--left);}
  .kpi .value.stayed{color:var(--stayed);}

  section.card{
    background:var(--panel); border:1px solid var(--border); border-radius:8px;
    padding:16px 14px 6px; margin-bottom:16px;
  }
  section.card h2{
    font-size:.92rem; margin:0 0 2px; font-weight:600;
  }
  section.card p.note{color:var(--muted); font-size:.78rem; margin:0 0 8px;}
  .plot{width:100%; height:280px;}
  .plot.tall{height:340px;}

  footer{color:var(--muted); font-size:.72rem; margin-top:28px; line-height:1.6;}
  footer a{color:var(--accent);}
  .legend-row{display:flex; gap:16px; font-size:.72rem; color:var(--muted); margin:2px 0 10px; font-family:'JetBrains Mono',monospace;}
  .dot{display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:5px;}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="eyebrow">Workforce status &middot; IBM HR sample data</div>
    <h1>Employee Attrition — Departures Board</h1>
    <p class="sub">Who's leaving, from where, and why — filterable by department.</p>
    <div class="ticker" id="ticker">loading…</div>
  </header>

  <div class="controls">
    <label for="deptFilter">DEPARTMENT</label>
    <select id="deptFilter"></select>
  </div>

  <div class="kpi-grid" id="kpiGrid"></div>

  <section class="card">
    <h2>Attrition rate by job role</h2>
    <p class="note">Dashed line marks the filtered group's overall rate.</p>
    <div class="plot tall" id="chartRole"></div>
  </section>

  <section class="card">
    <h2>Overtime — the strongest single lever</h2>
    <div class="plot" id="chartOT"></div>
  </section>

  <section class="card">
    <h2>Work-life balance (1=Bad … 4=Best)</h2>
    <div class="plot" id="chartWLB"></div>
  </section>

  <section class="card">
    <h2>Job satisfaction (1=Low … 4=Very High)</h2>
    <div class="plot" id="chartJS"></div>
  </section>

  <section class="card">
    <h2>Monthly income — stayed vs left</h2>
    <div class="legend-row">
      <span><span class="dot" style="background:var(--stayed)"></span>Stayed</span>
      <span><span class="dot" style="background:var(--left)"></span>Left</span>
    </div>
    <div class="plot" id="chartIncome"></div>
  </section>

  <section class="card">
    <h2>Age distribution — stayed vs left</h2>
    <div class="plot" id="chartAge"></div>
  </section>

  <section class="card">
    <h2>Top factors associated with attrition</h2>
    <p class="note">Company-wide Random Forest importance (hold-out ROC-AUC __AUC__) — not filtered, since it's a single company-wide model.</p>
    <div class="plot tall" id="chartFactors"></div>
  </section>

  <footer>
    Source: <code>data/cleaned_attrition_data.csv</code> (1,470 employees, IBM Watson
    Analytics sample data). Built for the Employee Attrition Analysis project —
    see <code>reports/</code> for the full written reports and
    <code>reports/tableau_powerbi_guide.md</code> to rebuild this natively in
    Tableau or Power BI. Charts are hand-drawn SVG — no external JS libraries,
    works fully offline.
  </footer>
</div>

<script>
const ROWS = __ROWS_JSON__;
const FACTORS = __FACTORS_JSON__;

function esc(s){
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function cssVar(name){
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}
function pctFmt(v){ return v.toFixed(1) + '%'; }

function rateBy(rows, keyFn, order){
  const groups = {};
  rows.forEach(r => {
    const k = keyFn(r);
    if(!groups[k]) groups[k] = {yes:0, total:0};
    groups[k].total++;
    if(r.a === 'Yes') groups[k].yes++;
  });
  let keys = order || Object.keys(groups);
  keys = keys.filter(k => groups[k]);
  return {
    labels: keys,
    values: keys.map(k => groups[k].total ? (groups[k].yes/groups[k].total*100) : 0),
  };
}

/* ---------- Self-contained SVG chart primitives (no external chart library) ---------- */

function barChart(divId, data, colorVar, horizontal, refValue, valueFmt){
  const el = document.getElementById(divId);
  if(!el) return;
  valueFmt = valueFmt || pctFmt;
  const W = el.clientWidth || 600;
  const H = el.clientHeight || (el.classList.contains('tall') ? 340 : 280);
  const color = cssVar(colorVar), muted = cssVar('--muted'), border = cssVar('--border'),
        text = cssVar('--text'), accent = cssVar('--accent');
  const n = data.labels.length;
  if(n === 0 || W === 0 || H === 0){ el.innerHTML = ''; return; }

  const maxVal = Math.max(...data.values, refValue || 0, 1e-9) * 1.15;
  let svg;

  if(horizontal){
    const padL = Math.min(150, W * 0.34), padR = 44, padT = 6, padB = 6;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const bandH = plotH / n;
    let bars = '';
    data.labels.forEach((lab, i) => {
      const v = data.values[i];
      const y = padT + i * bandH;
      const bh = bandH * 0.58;
      const bw = Math.max(2, plotW * (v / maxVal));
      const by = y + bandH * 0.21;
      bars += `<rect x="${padL}" y="${by.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="3" fill="${color}"/>`;
      bars += `<text x="${padL - 8}" y="${(by + bh / 2 + 3.5).toFixed(1)}" text-anchor="end" font-size="10.5" font-family="Inter,sans-serif" fill="${text}">${esc(lab)}</text>`;
      bars += `<text x="${(padL + bw + 6).toFixed(1)}" y="${(by + bh / 2 + 3.5).toFixed(1)}" font-size="10" font-family="JetBrains Mono,monospace" fill="${muted}">${esc(valueFmt(v))}</text>`;
    });
    let refLine = '';
    if(refValue != null){
      const rx = padL + plotW * (refValue / maxVal);
      refLine = `<line x1="${rx.toFixed(1)}" y1="${padT}" x2="${rx.toFixed(1)}" y2="${H - padB}" stroke="${accent}" stroke-width="1.3" stroke-dasharray="4 3"/>`;
    }
    svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:100%;display:block;">
      <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${H - padB}" stroke="${border}"/>
      ${bars}${refLine}
    </svg>`;
  } else {
    const padL = 34, padR = 10, padT = 16, padB = 32;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const bandW = plotW / n;
    let bars = '';
    data.labels.forEach((lab, i) => {
      const v = data.values[i];
      const bh = Math.max(2, plotH * (v / maxVal));
      const x = padL + i * bandW + bandW * 0.18;
      const bw = bandW * 0.64;
      const y = H - padB - bh;
      bars += `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="3" fill="${color}"/>`;
      bars += `<text x="${(x + bw / 2).toFixed(1)}" y="${(y - 6).toFixed(1)}" text-anchor="middle" font-size="10.5" font-family="JetBrains Mono,monospace" fill="${muted}">${esc(valueFmt(v))}</text>`;
      bars += `<text x="${(x + bw / 2).toFixed(1)}" y="${(H - padB + 15).toFixed(1)}" text-anchor="middle" font-size="10.5" font-family="Inter,sans-serif" fill="${text}">${esc(lab)}</text>`;
    });
    let refLine = '';
    if(refValue != null){
      const ry = H - padB - plotH * (refValue / maxVal);
      refLine = `<line x1="${padL}" y1="${ry.toFixed(1)}" x2="${W - padR}" y2="${ry.toFixed(1)}" stroke="${accent}" stroke-width="1.3" stroke-dasharray="4 3"/>`;
    }
    svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:100%;display:block;">
      <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="${border}"/>
      ${bars}${refLine}
    </svg>`;
  }
  el.innerHTML = svg;
}

function quartiles(arr){
  const s = arr.slice().sort((a, b) => a - b);
  const q = p => {
    const idx = (s.length - 1) * p, lo = Math.floor(idx), hi = Math.ceil(idx);
    return s[lo] + (s[hi] - s[lo]) * (idx - lo);
  };
  return { min: s[0], q1: q(0.25), med: q(0.5), q3: q(0.75), max: s[s.length - 1] };
}

function boxChart(divId, rows, field){
  const el = document.getElementById(divId);
  if(!el) return;
  const W = el.clientWidth || 600, H = el.clientHeight || 280;
  const stayed = rows.filter(r => r.a === 'No').map(r => r[field]);
  const left = rows.filter(r => r.a === 'Yes').map(r => r[field]);
  const stayedColor = cssVar('--stayed'), leftColor = cssVar('--left'),
        muted = cssVar('--muted'), border = cssVar('--border'), text = cssVar('--text');
  const groups = [
    { label: 'Stayed', data: stayed, color: stayedColor },
    { label: 'Left', data: left, color: leftColor },
  ].filter(g => g.data.length > 0);
  if(groups.length === 0 || W === 0 || H === 0){ el.innerHTML = ''; return; }

  const padL = 50, padR = 14, padT = 12, padB = 28;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const allVals = stayed.concat(left);
  const gMin = Math.min(...allVals), gMax = Math.max(...allVals);
  const range = (gMax - gMin) || 1;
  const y = v => padT + plotH - ((v - gMin) / range) * plotH;
  const bandW = plotW / groups.length;

  let content = '';
  for(let t = 0; t <= 4; t++){
    const val = gMin + range * t / 4, yy = y(val);
    content += `<line x1="${padL}" y1="${yy.toFixed(1)}" x2="${W - padR}" y2="${yy.toFixed(1)}" stroke="${border}" stroke-dasharray="2 3"/>`;
    content += `<text x="${padL - 6}" y="${(yy + 3).toFixed(1)}" text-anchor="end" font-size="9.5" font-family="JetBrains Mono,monospace" fill="${muted}">${Math.round(val)}</text>`;
  }
  groups.forEach((g, i) => {
    const q = quartiles(g.data);
    const cx = padL + bandW * i + bandW / 2, boxW = bandW * 0.34;
    content += `<line x1="${cx.toFixed(1)}" y1="${y(q.min).toFixed(1)}" x2="${cx.toFixed(1)}" y2="${y(q.q1).toFixed(1)}" stroke="${g.color}" stroke-width="1.4"/>`;
    content += `<line x1="${cx.toFixed(1)}" y1="${y(q.q3).toFixed(1)}" x2="${cx.toFixed(1)}" y2="${y(q.max).toFixed(1)}" stroke="${g.color}" stroke-width="1.4"/>`;
    content += `<rect x="${(cx - boxW / 2).toFixed(1)}" y="${y(q.q3).toFixed(1)}" width="${boxW.toFixed(1)}" height="${Math.max(1, y(q.q1) - y(q.q3)).toFixed(1)}" fill="${g.color}" fill-opacity="0.32" stroke="${g.color}" stroke-width="1.4"/>`;
    content += `<line x1="${(cx - boxW / 2).toFixed(1)}" y1="${y(q.med).toFixed(1)}" x2="${(cx + boxW / 2).toFixed(1)}" y2="${y(q.med).toFixed(1)}" stroke="${g.color}" stroke-width="2.4"/>`;
    content += `<text x="${cx.toFixed(1)}" y="${(H - padB + 16).toFixed(1)}" text-anchor="middle" font-size="10.5" font-family="Inter,sans-serif" fill="${text}">${g.label}</text>`;
  });
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:100%;display:block;">${content}</svg>`;
}

function histChart(divId, rows){
  const el = document.getElementById(divId);
  if(!el) return;
  const W = el.clientWidth || 600, H = el.clientHeight || 280;
  const stayedColor = cssVar('--stayed'), leftColor = cssVar('--left'),
        muted = cssVar('--muted'), border = cssVar('--border');
  const stayed = rows.filter(r => r.a === 'No').map(r => r.age);
  const left = rows.filter(r => r.a === 'Yes').map(r => r.age);
  const all = stayed.concat(left);
  if(all.length === 0 || W === 0 || H === 0){ el.innerHTML = ''; return; }

  const min = Math.min(...all), max = Math.max(...all);
  const nbins = 12;
  const binW = (max - min) / nbins || 1;
  function bin(arr){
    const counts = new Array(nbins).fill(0);
    arr.forEach(v => {
      let idx = Math.floor((v - min) / binW);
      if(idx >= nbins) idx = nbins - 1;
      if(idx < 0) idx = 0;
      counts[idx]++;
    });
    return counts.map(c => arr.length ? c / arr.length * 100 : 0);
  }
  const stayedPct = bin(stayed), leftPct = bin(left);
  const maxPct = Math.max(...stayedPct, ...leftPct, 1) * 1.18;

  const padL = 34, padR = 10, padT = 26, padB = 30;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const bandW = plotW / nbins;

  let bars = '';
  for(let i = 0; i < nbins; i++){
    const x = padL + i * bandW;
    const hS = plotH * (stayedPct[i] / maxPct), hL = plotH * (leftPct[i] / maxPct);
    bars += `<rect x="${(x + bandW * 0.06).toFixed(1)}" y="${(H - padB - hS).toFixed(1)}" width="${(bandW * 0.88).toFixed(1)}" height="${hS.toFixed(1)}" fill="${stayedColor}" fill-opacity="0.55"/>`;
    bars += `<rect x="${(x + bandW * 0.06).toFixed(1)}" y="${(H - padB - hL).toFixed(1)}" width="${(bandW * 0.88).toFixed(1)}" height="${hL.toFixed(1)}" fill="${leftColor}" fill-opacity="0.55"/>`;
  }
  let xlabels = '';
  [0, Math.round(nbins / 2), nbins].forEach(i => {
    const age = Math.round(min + binW * i);
    const x = padL + plotW * (i / nbins);
    const anchor = i === 0 ? 'start' : (i === nbins ? 'end' : 'middle');
    xlabels += `<text x="${x.toFixed(1)}" y="${(H - padB + 16).toFixed(1)}" text-anchor="${anchor}" font-size="10" font-family="JetBrains Mono,monospace" fill="${muted}">${age}</text>`;
  });
  const legend = `<g font-family="Inter,sans-serif" font-size="10" fill="${muted}">
    <rect x="${padL}" y="4" width="9" height="9" fill="${stayedColor}" fill-opacity="0.7"/>
    <text x="${padL + 13}" y="12.5">Stayed</text>
    <rect x="${padL + 66}" y="4" width="9" height="9" fill="${leftColor}" fill-opacity="0.7"/>
    <text x="${padL + 79}" y="12.5">Left</text>
  </g>`;

  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:100%;display:block;">
    <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="${border}"/>
    ${bars}${xlabels}${legend}
  </svg>`;
}

function animateNumber(el, target, decimals, suffix){
  const dur = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 700;
  if(dur === 0){ el.textContent = target.toFixed(decimals) + (suffix || ''); return; }
  const start = performance.now();
  function tick(now){
    const p = Math.min(1, (now - start) / dur);
    const val = target * (1 - Math.pow(1 - p, 3));
    el.textContent = val.toFixed(decimals) + (suffix || '');
    if(p < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}

let currentDept = 'All';

function render(dept){
  currentDept = dept;
  const rows = dept === 'All' ? ROWS : ROWS.filter(r => r.d === dept);
  const total = rows.length;
  const leftCount = rows.filter(r => r.a === 'Yes').length;
  const rate = total ? leftCount / total * 100 : 0;
  const avgIncome = total ? rows.reduce((s, r) => s + r.i, 0) / total : 0;
  const otRows = rows.filter(r => r.o === 'Yes');
  const nonOtRows = rows.filter(r => r.o === 'No');
  const otRate = otRows.length ? otRows.filter(r => r.a === 'Yes').length / otRows.length * 100 : 0;
  const nonOtRate = nonOtRows.length ? nonOtRows.filter(r => r.a === 'Yes').length / nonOtRows.length * 100 : 0;

  document.getElementById('ticker').innerHTML =
    `<b>${leftCount}</b> DEPARTED<span class="sep">&middot;</span>${total - leftCount} REMAINING` +
    `<span class="sep">&middot;</span>${rate.toFixed(1)}% RATE` +
    `<span class="sep">&middot;</span>${dept === 'All' ? 'ALL DEPARTMENTS' : esc(dept.toUpperCase())}`;

  const kpiGrid = document.getElementById('kpiGrid');
  kpiGrid.innerHTML = `
    <div class="kpi"><div class="label">Headcount</div><div class="value" id="k1">0</div></div>
    <div class="kpi"><div class="label">Attrition rate</div><div class="value left" id="k2">0%</div></div>
    <div class="kpi"><div class="label">Avg monthly income</div><div class="value" id="k3">0</div></div>
    <div class="kpi"><div class="label">Overtime vs not</div><div class="value" id="k4">0%</div></div>
  `;
  animateNumber(document.getElementById('k1'), total, 0);
  animateNumber(document.getElementById('k2'), rate, 1, '%');
  animateNumber(document.getElementById('k3'), avgIncome, 0);
  document.getElementById('k4').innerHTML =
    `<span style="color:var(--left)">${otRate.toFixed(0)}%</span><span style="color:var(--muted); font-size:.85rem"> / </span><span style="color:var(--stayed)">${nonOtRate.toFixed(0)}%</span>`;

  const roleData = rateBy(rows, r => r.r);
  const idx = roleData.labels.map((_, i) => i).sort((a, b) => roleData.values[b] - roleData.values[a]);
  const roleSorted = { labels: idx.map(i => roleData.labels[i]), values: idx.map(i => roleData.values[i]) };
  barChart('chartRole', roleSorted, '--left', true, rate);

  barChart('chartOT', rateBy(rows, r => r.o, ['No', 'Yes']), '--left', false);
  barChart('chartWLB', rateBy(rows, r => r.w, [1, 2, 3, 4]), '--left', false);
  barChart('chartJS', rateBy(rows, r => r.j, [1, 2, 3, 4]), '--left', false);
  boxChart('chartIncome', rows, 'i');
  histChart('chartAge', rows);
}

function renderFactors(){
  const entries = Object.entries(FACTORS).sort((a, b) => b[1] - a[1]).slice(0, 12).reverse();
  barChart('chartFactors', { labels: entries.map(e => e[0]), values: entries.map(e => e[1]) },
           '--accent', true, null, v => v.toFixed(3));
}

let resizeTimer = null;
function init(){
  const depts = ['All', ...Array.from(new Set(ROWS.map(r => r.d))).sort()];
  const sel = document.getElementById('deptFilter');
  sel.innerHTML = depts.map(d => `<option value="${esc(d)}">${d === 'All' ? 'All departments' : esc(d)}</option>`).join('');
  sel.addEventListener('change', e => render(e.target.value));
  render('All');
  renderFactors();
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => { render(currentDept); renderFactors(); }, 120);
  });
}
init();
</script>
</body>
</html>
"""


def main():
    df = load_clean_data()

    with open(os.path.join(REPORTS_DIR, "kpi_summary.json")) as f:
        kpis = json.load(f)
    with open(os.path.join(REPORTS_DIR, "factor_importance.json")) as f:
        factors = json.load(f)

    rows_payload = build_row_payload(df)

    html = HTML_TEMPLATE
    html = html.replace("__ROWS_JSON__", json.dumps(rows_payload, separators=(",", ":")))
    html = html.replace("__FACTORS_JSON__", json.dumps(factors["top_factors"]))
    html = html.replace("__AUC__", str(factors["roc_auc"]))

    out_path = os.path.join(BASE_DIR, "dashboard.html")
    with open(out_path, "w") as f:
        f.write(html)
    print(f"Dashboard written -> {out_path}  ({os.path.getsize(out_path)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
