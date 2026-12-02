/* Trades do backtest desenhadas no grafico (estilo TradingView), no separador Testes.
   Velas de 1m reais (web/bt/<set>/c/AAAA-MM.json), gap do setup, wick, caixa de long/short com TP e SL, linha de BE.
   Dados gerados por viewer_export.py. Usa as funcoes globais do index.html (S, render, kpi, seg, nf, rr, cls, esc). */
S.bt = {set: null, trades: null, months: {}, sel: null, tf: 1, f: "all", ses: "all", page: 0, el: null, chart: null, key: null, loading: false};
const BTLIB = "https://cdn.jsdelivr.net/npm/lightweight-charts@4.2.0/dist/lightweight-charts.standalone.production.js";
const BTPER = 15;

function btFmt(ts) {
  return new Date(ts * 1000).toLocaleString("pt-PT", {timeZone: "Europe/Lisbon", weekday: "short", day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit"});
}
function btHora(ts) {
  return new Date(ts * 1000).toLocaleTimeString("pt-PT", {timeZone: "Europe/Lisbon", hour: "2-digit", minute: "2-digit"});
}
function btOff(ts) {
  const d = new Date(ts * 1000);
  const l = new Date(d.toLocaleString("en-US", {timeZone: "Europe/Lisbon"}));
  const u = new Date(d.toLocaleString("en-US", {timeZone: "UTC"}));
  return Math.round((l - u) / 1000);
}
const btBE = t => t.be && Math.abs(t.saida - t.entrada) < 0.01;   // saiu mesmo em break-even
function btFilter(L) {
  if (S.bt.f === "g") L = L.filter(t => t.R > 0);
  if (S.bt.f === "p") L = L.filter(t => t.R <= 0);
  if (S.bt.f === "be") L = L.filter(btBE);
  if (S.bt.ses !== "all") L = L.filter(t => t.sessao === S.bt.ses);
  return L;
}
function btNum() {
  const r = (S.data.runs || []).find(x => x.variant === S.tests.sel && x.params && x.params.chart);
  return r ? r.params.num : null;
}
function btList() { return btFilter((S.bt.trades || []).filter(t => t.num === btNum())); }

function btSection(r) {
  const set = r.params.chart, num = r.params.num;
  if (S.bt.set !== set) { S.bt.set = set; S.bt.trades = null; S.bt.months = {}; S.bt.sel = null; S.bt.page = 0; }
  if (!S.bt.trades) {
    if (!S.bt.loading) {
      S.bt.loading = true;
      fetch("bt/" + set + "/trades.json").then(x => x.json())
        .then(t => { S.bt.trades = t; S.bt.loading = false; render(); })
        .catch(() => { S.bt.loading = false; S.bt.trades = []; render(); });
    }
    return `<div class="card"><div class="empty">A carregar as trades…</div></div>`;
  }
  const L = btFilter(S.bt.trades.filter(t => t.num === num));
  if (!L.some(t => t.id === S.bt.sel)) S.bt.sel = L.length ? L[0].id : null;
  const cur = L.find(t => t.id === S.bt.sel), k = L.indexOf(cur);
  const pages = Math.max(1, Math.ceil(L.length / BTPER));
  if (k >= 0) S.bt.page = Math.floor(k / BTPER);
  const vis = L.slice(S.bt.page * BTPER, S.bt.page * BTPER + BTPER);
  const rrr = cur ? Math.abs(cur.tp - cur.entrada) / Math.abs(cur.entrada - cur.sl) : 0;
  const info = cur ? `<div class="kpis sm">
      ${kpi(cur.lado === "long" ? "Long ▲" : "Short ▼", btFmt(cur.entrada_t), cur.sessao + " · hora de Lisboa")}
      ${kpi("Entrada", nf(cur.entrada, 2), "risco " + nf(cur.risco, 2) + " pontos")}
      ${kpi("Stop / Alvo", nf(cur.sl, 2) + " / " + nf(cur.tp, 2), "RR 1:" + nf(rrr, 2) + (cur.be_nivel != null ? " · BE em " + nf(cur.be_nivel, 2) : ""))}
      ${kpi("Resultado", rr(cur.R, 2), (btBE(cur) ? "saiu em break-even · " : cur.be ? "stop passou para BE e depois " + (cur.R > 0 ? "bateu o TP · " : "saiu · ") : "") + "saída " + nf(cur.saida, 2) + " às " + btHora(cur.saida_t), cls(cur.R))}
    </div>` : "";
  return `<div class="card" id="btcard"><div class="card-head"><div><h2>Trades no gráfico</h2>
    <p class="hint">Cada trade deste teste desenhada como no TradingView: velas reais do NQ (contrato da frente, como o NQ1!), hora de Lisboa.
    Laranja = gap de 5m do setup · ↑↓ laranja = toque no gap · ● roxo = wick (stop hunt) · caixa verde = até ao TP · caixa vermelha = até ao SL · tracejado azul = BE.</p></div>
    <div style="display:flex;gap:8px;flex-wrap:wrap">
      ${seg([["1", "1m"], ["5", "5m"], ["15", "15m"]], String(S.bt.tf), "(v=>{S.bt.tf=+v;render()})")}
      ${seg([["all", "Todas"], ["g", "Ganhas"], ["p", "Perdidas"], ["be", "BE"]], S.bt.f, "(v=>{S.bt.f=v;S.bt.page=0;render()})")}
      ${seg([["all", "Sessões"], ["Asia 20:00", "Ásia"], ["NY 9:30", "NY"]], S.bt.ses, "(v=>{S.bt.ses=v;S.bt.page=0;render()})")}
    </div></div>
    ${info}
    <div style="display:flex;gap:8px;align-items:center;margin:8px 0;flex-wrap:wrap">
      <button class="btn" ${k > 0 ? "" : "disabled"} onclick="btGo(-1)">‹ Anterior</button>
      <span class="small muted">trade ${k + 1} de ${L.length}</span>
      <button class="btn" ${k < L.length - 1 ? "" : "disabled"} onclick="btGo(1)">Seguinte ›</button>
      <span class="small muted hide-sm">(setas ← → do teclado)</span></div>
    <div id="btslot" style="height:480px;border:1px solid var(--border);border-radius:10px;overflow:hidden"></div>
    <div class="scroll" style="margin-top:12px"><table class="t"><thead><tr><th>Entrada (Lisboa)</th><th>Lado</th><th>Sessão</th><th class="num">Risco</th><th class="num">Resultado</th></tr></thead><tbody>
    ${vis.map(t => `<tr class="click ${t.id === S.bt.sel ? "sel" : ""}" onclick="S.bt.sel=${t.id};render()"><td>${btFmt(t.entrada_t)}</td><td>${t.lado === "long" ? "▲ Long" : "▼ Short"}</td><td>${esc(t.sessao)}</td><td class="num">${nf(t.risco, 2)} pts</td><td class="num ${cls(t.R)}">${rr(t.R, 2)}${btBE(t) ? " (BE)" : ""}</td></tr>`).join("")}
    </tbody></table></div>
    <div class="pager"><button class="btn icon" ${S.bt.page ? "" : "disabled"} onclick="btPage(-1)">‹</button><span>página ${S.bt.page + 1} de ${pages}</span><button class="btn icon" ${S.bt.page < pages - 1 ? "" : "disabled"} onclick="btPage(1)">›</button></div></div>`;
}
function btGo(d) { const L = btList(); const k = L.findIndex(t => t.id === S.bt.sel); const n = L[k + d]; if (n) { S.bt.sel = n.id; render(); } }
function btPage(d) { const L = btList(); const t = L[Math.max(0, S.bt.page + d) * BTPER]; if (t) { S.bt.sel = t.id; render(); } }
document.addEventListener("keydown", e => {
  if (!document.getElementById("btslot") || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
  if (e.key === "ArrowRight") btGo(1);
  if (e.key === "ArrowLeft") btGo(-1);
});
function btLib() {
  return window.LightweightCharts ? Promise.resolve() : new Promise((ok, ko) => {
    const sc = document.createElement("script"); sc.src = BTLIB; sc.onload = ok; sc.onerror = ko; document.head.appendChild(sc);
  });
}

/* desenhos (caixas e linhas) por baixo das velas: plugin de primitiva da lightweight-charts */
class BtDraw {
  constructor() { this.items = []; this.p = null; }
  attached(p) { this.p = p; }
  detached() { this.p = null; }
  set(items) { this.items = items; if (this.p) this.p.requestUpdate(); }
  updateAllViews() {}
  paneViews() {
    const me = this;
    return [{zOrder: () => "bottom", renderer: () => ({draw: target => {
      if (!me.p) return;
      const ts = me.p.chart.timeScale(), se = me.p.series;
      target.useBitmapCoordinateSpace(sc => {
        const c = sc.context, hr = sc.horizontalPixelRatio, vr = sc.verticalPixelRatio;
        for (const it of me.items) {
          const x1 = ts.timeToCoordinate(it.t1), x2 = ts.timeToCoordinate(it.t2);
          if (x1 == null || x2 == null) continue;
          const ya = se.priceToCoordinate(it.p1), yb = se.priceToCoordinate(it.p2);
          if (ya == null || yb == null) continue;
          const X = Math.round(Math.min(x1, x2) * hr), W = Math.max(2, Math.round(Math.abs(x2 - x1) * hr));
          const Y = Math.round(Math.min(ya, yb) * vr), H = Math.max(1, Math.round(Math.abs(yb - ya) * vr));
          if (it.line) {
            c.save(); c.strokeStyle = it.stroke; c.lineWidth = Math.max(1, hr * 1.5); c.setLineDash([6 * hr, 4 * hr]);
            c.beginPath(); c.moveTo(X, Y); c.lineTo(X + W, Y); c.stroke(); c.restore();
          } else {
            c.fillStyle = it.fill; c.fillRect(X, Y, W, H);
            if (it.stroke) { c.strokeStyle = it.stroke; c.lineWidth = Math.max(1, hr); c.strokeRect(X + .5, Y + .5, W - 1, H - 1); }
          }
          if (it.label) {
            c.font = `${Math.round(11 * vr)}px system-ui,sans-serif`; c.fillStyle = it.lc || it.stroke || "#888";
            c.fillText(it.label, X + 4 * hr, it.top ? Y - 4 * vr : Y + H + 12 * vr);
          }
        }
      });
    }})}];
  }
}

function btMount() {
  const slot = document.getElementById("btslot");
  if (!slot || !S.bt.trades) return;
  const t = S.bt.trades.find(x => x.id === S.bt.sel);
  if (!t) return;
  if (!S.bt.el) { S.bt.el = document.createElement("div"); S.bt.el.style.cssText = "width:100%;height:100%"; }
  slot.appendChild(S.bt.el);   // o mesmo grafico volta ao sitio depois de cada render (nao perde o zoom)
  const dark = document.documentElement.dataset.theme === "dark" ||
    (document.documentElement.dataset.theme !== "light" && matchMedia("(prefers-color-scheme: dark)").matches);
  const key = t.id + "|" + S.bt.tf + "|" + dark;
  if (S.bt.key === key && S.bt.chart) return;
  const mo = S.bt.months[t.mes];
  if (!mo) {
    S.bt.el.style.opacity = ".4";
    fetch("bt/" + S.bt.set + "/c/" + t.mes + ".json").then(x => x.json()).then(d => { S.bt.months[t.mes] = d; btMount(); });
    return;
  }
  btLib().then(() => {
    S.bt.el.style.opacity = "1";
    const w = mo[String(t.janela)];
    if (!w) return;
    const off = btOff(t.entrada_t), tf = S.bt.tf * 60, sh = x => Math.floor((x + off) / tf) * tf;
    const bars = [];
    for (const b of w.b) {
      const tt = sh(w.t0 + b[0] * 60), o = b[1] / 4, h = b[2] / 4, l = b[3] / 4, c = b[4] / 4, z = bars[bars.length - 1];
      if (z && z.time === tt) { z.high = Math.max(z.high, h); z.low = Math.min(z.low, l); z.close = c; }
      else bars.push({time: tt, open: o, high: h, low: l, close: c});
    }
    if (S.bt.chart) { S.bt.chart.remove(); S.bt.chart = null; }
    const tx = dark ? "#d1d4dc" : "#131722", gr = dark ? "#2a2e39" : "#f0f3fa";
    const ch = LightweightCharts.createChart(S.bt.el, {autoSize: true,
      layout: {background: {color: dark ? "#131722" : "#ffffff"}, textColor: tx, fontSize: 11},
      grid: {vertLines: {color: gr}, horzLines: {color: gr}},
      timeScale: {timeVisible: true, secondsVisible: false, rightOffset: 8, borderColor: gr},
      rightPriceScale: {borderColor: gr}, crosshair: {mode: 0}});
    const se = ch.addCandlestickSeries({upColor: "#26a69a", downColor: "#ef5350", borderVisible: false,
      wickUpColor: "#26a69a", wickDownColor: "#ef5350", priceFormat: {type: "price", precision: 2, minMove: .25}});
    se.setData(bars);
    const up = t.lado === "long", e1 = sh(t.entrada_t), e2 = Math.max(sh(t.saida_t), e1 + 15 * tf);   // caixa com pelo menos 15 velas, como a ferramenta do TradingView
    const rrr = Math.abs(t.tp - t.entrada) / Math.abs(t.entrada - t.sl);
    const d = new BtDraw();
    se.attachPrimitive(d);
    const items = [
      {t1: sh(t.gap_t - 900), t2: e1, p1: t.gap_lo, p2: t.gap_hi, fill: "rgba(255,152,0,.16)", stroke: "rgba(255,152,0,.9)", label: "gap 5m", top: true},
      {t1: e1, t2: e2, p1: t.entrada, p2: t.tp, fill: "rgba(38,166,154,.22)", stroke: "rgba(38,166,154,.9)", label: "TP " + nf(t.tp, 2) + " · RR 1:" + nf(rrr, 2), top: up},
      {t1: e1, t2: e2, p1: t.entrada, p2: t.sl, fill: "rgba(239,83,80,.22)", stroke: "rgba(239,83,80,.9)", label: "SL " + nf(t.sl, 2), top: !up}];
    if (t.be_nivel != null) items.push({line: true, t1: e1, t2: e2, p1: t.be_nivel, p2: t.be_nivel, stroke: "#2962ff", label: "BE " + nf(t.be_nivel, 2), top: true});
    d.set(items);
    se.createPriceLine({price: t.entrada, color: "#2962ff", lineWidth: 1, lineStyle: 0, axisLabelVisible: true, title: up ? "Long" : "Short"});
    se.createPriceLine({price: t.tp, color: "#26a69a", lineWidth: 1, lineStyle: 2, axisLabelVisible: true, title: "TP"});
    se.createPriceLine({price: t.sl, color: "#ef5350", lineWidth: 1, lineStyle: 2, axisLabelVisible: true, title: "SL"});
    const mk = [
      {time: sh(t.toque_t), position: up ? "belowBar" : "aboveBar", color: "#ff9800", shape: up ? "arrowUp" : "arrowDown", text: "toque no gap"},
      {time: sh(t.wick_t), position: up ? "belowBar" : "aboveBar", color: "#9c27b0", shape: "circle", text: "wick"},
      {time: e1, position: up ? "belowBar" : "aboveBar", color: "#2962ff", shape: up ? "arrowUp" : "arrowDown", text: (up ? "LONG " : "SHORT ") + nf(t.entrada, 2)},
      {time: sh(t.saida_t), position: up ? "aboveBar" : "belowBar", color: t.R > 0 ? "#26a69a" : "#ef5350", shape: "square", text: "saída " + rr(t.R, 2)}];
    const seen = {};
    se.setMarkers(mk.sort((a, b) => a.time - b.time).filter(m => {
      const k2 = m.time + m.position;
      if (seen[k2]) { seen[k2].text += " · " + m.text; return false; }
      seen[k2] = m; return true;
    }));
    const v0 = sh(Math.min(t.gap_t - 1800, t.toque_t - 3600));
    ch.timeScale().setVisibleRange({from: Math.max(bars[0].time, v0), to: Math.min(bars[bars.length - 1].time, e2 + tf * 20)});
    S.bt.chart = ch; S.bt.key = key;
  }).catch(() => { S.bt.el.innerHTML = '<div class="empty">Não consegui carregar o gráfico.</div>'; });
}
