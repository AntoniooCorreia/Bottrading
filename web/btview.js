/* Desenho de QUALQUER trade no grafico (estilo TradingView): caixa de long/short com TP (verde) e SL (vermelho),
   linha de BE, entrada e saida marcadas, e o setup (gap, toque, wick) quando o teste o guarda.
   - Testes NQ #249-#252 (separador Testes): cartao "Trades no grafico" com velas reais do NQ (web/bt/<set>/).
   - Qualquer trade de cripto (Trades, Calendario, Conta demo): botao 📈 abre o grafico com velas da Binance.
   Dados das carteiras antigas: web/bt/k/K<n>.json (bt_details.py); carteiras novas trazem o desenho do crypto_lab.py.
   Usa as funcoes globais do index.html (S, render, kpi, seg, nf, rr, pc, cls, esc, curPf, tag, CN). */
S.bt = {set: null, trades: null, months: {}, sel: null, tf: 1, f: "all", ses: "all", page: 0, el: null, chart: null, key: null, loading: false};
S.btk = {};
const BTLIB = "https://cdn.jsdelivr.net/npm/lightweight-charts@4.2.0/dist/lightweight-charts.standalone.production.js";
const BTPER = 15;
const BTSYM = {btc: "BTCUSDT", eth: "ETHUSDT", sol: "SOLUSDT", xrp: "XRPUSDT", ada: "ADAUSDT", doge: "DOGEUSDT", link: "LINKUSDT", avax: "AVAXUSDT"};
const BTTF = {"5m": 300, "15m": 900, "30m": 1800, "1h": 3600, "4h": 14400, "1d": 86400};

function btFmt(ts) {
  return new Date(ts * 1000).toLocaleString("pt-PT", {timeZone: "Europe/Lisbon", weekday: "short", day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit"});
}
function btHora(ts) { return new Date(ts * 1000).toLocaleTimeString("pt-PT", {timeZone: "Europe/Lisbon", hour: "2-digit", minute: "2-digit"}); }
function btOff(ts) {
  const d = new Date(ts * 1000);
  const l = new Date(d.toLocaleString("en-US", {timeZone: "Europe/Lisbon"})), u = new Date(d.toLocaleString("en-US", {timeZone: "UTC"}));
  return Math.round((l - u) / 1000);
}
function btPx(x) { const a = Math.abs(x); return nf(x, a >= 10 ? 2 : a >= 1 ? 4 : 6); }
function btDark() {
  const r = document.documentElement.dataset.theme;
  return r === "dark" || (r !== "light" && matchMedia("(prefers-color-scheme: dark)").matches);
}
function btLib() {
  return window.LightweightCharts ? Promise.resolve() : new Promise((ok, ko) => {
    const sc = document.createElement("script"); sc.src = BTLIB; sc.onload = ok; sc.onerror = ko; document.head.appendChild(sc);
  });
}

/* caixas e linhas por baixo das velas (primitiva da lightweight-charts) */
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
            c.beginPath(); c.moveTo(Math.round(x1 * hr), Math.round(ya * vr)); c.lineTo(Math.round(x2 * hr), Math.round(yb * vr)); c.stroke(); c.restore();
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

/* desenha uma trade. bars ja em hora local; sp: {up, tf, e1, e2, x, entry, sl, tp, be, exit, R, Rtxt, zones, marks, from, minMove} */
function btChart(el, bars, sp, old) {
  if (old) old.remove();
  const dark = btDark(), tx = dark ? "#d1d4dc" : "#131722", gr = dark ? "#2a2e39" : "#f0f3fa";
  const ch = LightweightCharts.createChart(el, {autoSize: true,
    layout: {background: {color: dark ? "#131722" : "#ffffff"}, textColor: tx, fontSize: 11},
    grid: {vertLines: {color: gr}, horzLines: {color: gr}},
    timeScale: {timeVisible: sp.tf < 86400, secondsVisible: false, rightOffset: 8, borderColor: gr},
    rightPriceScale: {borderColor: gr}, crosshair: {mode: 0}});
  const ref = Math.abs(sp.entry), prec = ref >= 10 ? 2 : ref >= 1 ? 4 : 6;
  const se = ch.addCandlestickSeries({upColor: "#26a69a", downColor: "#ef5350", borderVisible: false, wickUpColor: "#26a69a",
    wickDownColor: "#ef5350", priceFormat: {type: "price", precision: prec, minMove: sp.minMove || Math.pow(10, -prec)}});
  se.setData(bars);
  const d = new BtDraw();
  se.attachPrimitive(d);
  const up = sp.up, items = [];
  for (const z of sp.zones || []) { const k = z.c || "rgba(255,152,0,"; items.push({t1: z.t1, t2: z.t2, p1: z.lo, p2: z.hi, fill: k + ".16)", stroke: k + ".9)", label: z.label, top: true}); }
  for (const q of sp.lines || []) items.push({line: true, t1: q.t1, t2: q.t2, p1: q.p, p2: q.p, stroke: "#787b86", label: q.label, top: true, lc: "#787b86"});
  const rrr = sp.tp != null ? Math.abs(sp.tp - sp.entry) / Math.abs(sp.entry - sp.sl) : null;
  if (sp.tp != null) items.push({t1: sp.e1, t2: sp.e2, p1: sp.entry, p2: sp.tp, fill: "rgba(38,166,154,.22)", stroke: "rgba(38,166,154,.9)", label: "TP " + btPx(sp.tp) + " · RR 1:" + nf(rrr, 2), top: up});
  else if ((sp.exit - sp.entry) * (up ? 1 : -1) > 0) items.push({t1: sp.e1, t2: sp.e2, p1: sp.entry, p2: sp.exit, fill: "rgba(38,166,154,.14)", stroke: "rgba(38,166,154,.6)", label: "sem alvo fixo (sai pelo sinal ou pelo tempo)", top: up});
  items.push({t1: sp.e1, t2: sp.e2, p1: sp.entry, p2: sp.sl, fill: "rgba(239,83,80,.22)", stroke: "rgba(239,83,80,.9)", label: "SL " + btPx(sp.sl), top: !up});
  // BE = o stop passa para a ENTRADA (a zeros), nunca para lucro. A linha marca o GATILHO: quando o preco la chega, o SL vai para a entrada.
  if (sp.be != null && Math.abs(sp.be - sp.entry) > 1e-9) items.push({line: true, t1: sp.e1, t2: sp.e2, p1: sp.be, p2: sp.be, stroke: "#2962ff", label: "gatilho BE " + btPx(sp.be) + " (SL → entrada)", top: true});
  if (sp.x > sp.e1) items.push({line: true, t1: sp.e1, t2: sp.x, p1: sp.entry, p2: sp.exit, stroke: sp.R > 0 ? "rgba(38,166,154,.9)" : "rgba(239,83,80,.9)"});
  d.set(items);
  se.createPriceLine({price: sp.entry, color: "#2962ff", lineWidth: 1, lineStyle: 0, axisLabelVisible: true, title: up ? "Long" : "Short"});
  if (sp.tp != null) se.createPriceLine({price: sp.tp, color: "#26a69a", lineWidth: 1, lineStyle: 2, axisLabelVisible: true, title: "TP"});
  se.createPriceLine({price: sp.sl, color: "#ef5350", lineWidth: 1, lineStyle: 2, axisLabelVisible: true, title: "SL"});
  const mk = (sp.marks || []).concat([
    {time: sp.e1, position: up ? "belowBar" : "aboveBar", color: "#2962ff", shape: up ? "arrowUp" : "arrowDown", text: (up ? "LONG " : "SHORT ") + btPx(sp.entry)},
    {time: sp.x, position: up ? "aboveBar" : "belowBar", color: sp.R > 0 ? "#26a69a" : "#ef5350", shape: "square", text: "saída " + sp.Rtxt}]);
  const seen = {};
  se.setMarkers(mk.sort((a, b) => a.time - b.time).filter(m => {
    const k = m.time + m.position;
    if (seen[k]) { seen[k].text += " · " + m.text; return false; }
    seen[k] = m; return true;
  }));
  if (bars.length && sp.center) {   // centra no setup: do inicio do setup a saida, com margem e pelo menos ~60 velas visiveis
    const off = btOff(sp.center[0]), tf = sp.tf;
    const a = Math.floor((sp.center[0] + (tf < 86400 ? off : 0)) / tf) * tf, b = Math.floor((sp.center[1] + (tf < 86400 ? off : 0)) / tf) * tf;
    const span = Math.max(b - a, 0), pad = Math.max(span * 0.35, 25 * tf), extra = Math.max(0, (60 * tf - (span + 2 * pad)) / 2);
    ch.timeScale().setVisibleRange({from: Math.max(bars[0].time, a - pad - extra), to: Math.min(bars[bars.length - 1].time, b + pad + extra)});
  } else if (bars.length) ch.timeScale().setVisibleRange({from: Math.max(bars[0].time, sp.from), to: Math.min(bars[bars.length - 1].time, sp.e2 + sp.tf * 20)});
  return ch;
}

/* ---------- 1) testes do NQ (#249-#252): cartao "Trades no grafico" no separador Testes ---------- */
const btBE = t => t.be && Math.abs(t.saida - t.entrada) < 0.01;   // saiu mesmo em break-even
function btFilter(L) {
  if (S.bt.f === "g") L = L.filter(t => t.R > 0);
  if (S.bt.f === "p") L = L.filter(t => t.R <= 0);
  if (S.bt.f === "be") L = L.filter(btBE);
  if (S.bt.ses !== "all") L = L.filter(t => t.sessao === S.bt.ses);
  if (S.bt.nota && S.bt.nota !== "all") L = L.filter(t => t.journal && t.journal.nota === S.bt.nota);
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
  const J = cur && cur.journal;
  const jcard = J ? `<div style="border:1px solid var(--border);border-left:4px solid ${cur.R > 0 ? "var(--pos)" : "var(--neg)"};border-radius:10px;padding:10px 14px;margin:8px 0;background:var(--surface-2)">
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><b>📓 Journal da trade</b><span class="badge ${J.nota === "A" ? "ok" : J.nota === "B" ? "mid" : "bad"}">Nota ${esc(J.nota)}</span><span class="small muted">${esc(J.pilares)}</span><span class="badge">${esc(J.causa)}</span></div>
      <p style="margin:6px 0 2px"><b>Porque entrou:</b> ${esc(J.porque)}</p>
      <p style="margin:2px 0"><b>O que aconteceu:</b> ${esc(J.aconteceu)}</p>
      <p style="margin:2px 0"><b>Lição:</b> ${esc(J.licao)}</p></div>` : "";
  const all = S.bt.trades.filter(t => t.num === num && t.journal);
  const grp = k => { const g = {}; for (const t of all) { const x = g[t.journal[k]] || (g[t.journal[k]] = {n: 0, r: 0, w: 0}); x.n++; x.r += t.R; if (t.R > 0) x.w++; } return Object.entries(g).sort((a, b) => b[1].n - a[1].n); };
  const tbl = (rows, lab) => `<table class="t"><thead><tr><th>${lab}</th><th class="num">Trades</th><th class="num">Ganhas</th><th class="num">R por trade</th></tr></thead><tbody>${rows.map(([k, x]) => `<tr><td>${esc(k)}</td><td class="num">${x.n}</td><td class="num">${nf(x.w / x.n * 100, 0)}%</td><td class="num ${cls(x.r)}">${rr(x.r / x.n, 2)}</td></tr>`).join("")}</tbody></table>`;
  const licoes = all.length ? `<details style="margin-top:12px"><summary><b>Lições deste teste</b> (todas as ${all.length} trades por causa e por nota)</summary>
      <div class="grid2" style="margin-top:8px"><div class="scroll">${tbl(grp("causa"), "Causa")}</div><div class="scroll">${tbl(grp("nota").sort((a, b) => a[0] < b[0] ? -1 : 1), "Nota")}</div></div>
      <p class="hint">Nota A = 3 pilares (condição de 15m+, bias de 1h a favor, alvo sem iguais), B = 2, C = 1 ou 0. Comparar notas depois de ver os resultados não é prova: é pista para o próximo teste.</p></details>` : "";
  return `<div class="card" id="btcard"><div class="card-head"><div><h2>Trades no gráfico</h2>
    <p class="hint">Cada trade deste teste desenhada como no TradingView: velas reais do NQ (contrato da frente, como o NQ1!), hora de Lisboa.
    ${cur && cur.zones ? "Cinzento tracejado = liquidez varrida · laranja = FVG de 15m+ (condição) · roxo = iFVG de 1m (confirmação) · ↑↓ = sweep · ● = wick · caixa verde = até ao TP · caixa vermelha = até ao SL."
      : "Laranja = gap de 5m do setup · ↑↓ laranja = toque no gap · ● roxo = wick (stop hunt) · caixa verde = até ao TP · caixa vermelha = até ao SL · tracejado azul = BE."}</p>
    ${cur && cur.nota ? `<p class="small" style="margin:4px 0 0"><b>Setup:</b> ${esc(cur.nota)}</p>` : ""}</div>
    <div style="display:flex;gap:8px;flex-wrap:wrap">
      ${seg([["1", "1m"], ["5", "5m"], ["15", "15m"]], String(S.bt.tf), "(v=>{S.bt.tf=+v;render()})")}
      ${seg([["all", "Todas"], ["g", "Ganhas"], ["p", "Perdidas"], ["be", "BE"]], S.bt.f, "(v=>{S.bt.f=v;S.bt.page=0;render()})")}
      ${seg([["all", "Sessões"], ["Asia 20:00", "Ásia"], ["NY 9:30", "NY"]], S.bt.ses, "(v=>{S.bt.ses=v;S.bt.page=0;render()})")}
      ${S.bt.trades.some(t => t.num === num && t.journal) ? seg([["all", "Notas"], ["A", "A"], ["B", "B"], ["C", "C"]], S.bt.nota || "all", "(v=>{S.bt.nota=v;S.bt.page=0;render()})") : ""}
    </div></div>
    ${info}${jcard}
    <div style="display:flex;gap:8px;align-items:center;margin:8px 0;flex-wrap:wrap">
      <button class="btn" ${k > 0 ? "" : "disabled"} onclick="btGo(-1)">‹ Anterior</button>
      <span class="small muted">trade ${k + 1} de ${L.length}</span>
      <button class="btn" ${k < L.length - 1 ? "" : "disabled"} onclick="btGo(1)">Seguinte ›</button>
      <span class="small muted hide-sm">(setas ← → do teclado)</span></div>
    <div id="btslot" style="height:480px;border:1px solid var(--border);border-radius:10px;overflow:hidden"></div>
    <div class="scroll" style="margin-top:12px"><table class="t"><thead><tr><th>Entrada (Lisboa)</th><th>Lado</th><th>Sessão</th><th class="num">Risco</th><th class="num">Resultado</th></tr></thead><tbody>
    ${vis.map(t => `<tr class="click ${t.id === S.bt.sel ? "sel" : ""}" onclick="S.bt.sel=${t.id};render()"><td>${btFmt(t.entrada_t)}</td><td>${t.lado === "long" ? "▲ Long" : "▼ Short"}</td><td>${esc(t.sessao)}</td><td class="num">${nf(t.risco, 2)} pts</td><td class="num ${cls(t.R)}">${rr(t.R, 2)}${btBE(t) ? " (BE)" : ""}</td></tr>`).join("")}
    </tbody></table></div>
    <div class="pager"><button class="btn icon" ${S.bt.page ? "" : "disabled"} onclick="btPage(-1)">‹</button><span>página ${S.bt.page + 1} de ${pages}</span><button class="btn icon" ${S.bt.page < pages - 1 ? "" : "disabled"} onclick="btPage(1)">›</button></div>${licoes}</div>`;
}
function btGo(d) { const L = btList(); const k = L.findIndex(t => t.id === S.bt.sel); const n = L[k + d]; if (n) { S.bt.sel = n.id; render(); } }
function btPage(d) { const L = btList(); const t = L[Math.max(0, S.bt.page + d) * BTPER]; if (t) { S.bt.sel = t.id; render(); } }

function btMount() {
  const slot = document.getElementById("btslot");
  if (!slot || !S.bt.trades) return;
  const t = S.bt.trades.find(x => x.id === S.bt.sel);
  if (!t) return;
  if (!S.bt.el) { S.bt.el = document.createElement("div"); S.bt.el.style.cssText = "width:100%;height:100%"; }
  slot.appendChild(S.bt.el);   // o mesmo grafico volta ao sitio depois de cada render (nao perde o zoom)
  const key = t.id + "|" + S.bt.tf + "|" + btDark();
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
    const up = t.lado === "long", e1 = sh(t.entrada_t);
    if (t.zones) {   // desenho generico guardado pelo teste (BionicNQ e seguintes)
      const b0 = bars.length ? bars[0].time : 0, cl = x => Math.max(b0, sh(x)), COL = {o: "rgba(255,152,0,", p: "rgba(156,39,176,", b: "rgba(41,98,255,"};
      S.bt.chart = btChart(S.bt.el, bars, {up, tf, e1, e2: Math.max(sh(t.saida_t), e1 + 15 * tf), x: sh(t.saida_t), entry: t.entrada, sl: t.sl, tp: t.tp,
        be: t.be_nivel, exit: t.saida, R: t.R, Rtxt: rr(t.R, 2), minMove: .25, from: sh(t.from_t || t.entrada_t - 7200),
        zones: t.zones.map(z => ({t1: cl(z[0]), t2: sh(z[1]), lo: z[2], hi: z[3], label: z[4], c: COL[z[5]] || COL.o})),
        lines: (t.lines || []).map(q => ({t1: cl(q[0]), t2: sh(q[1]), p: q[2], label: q[3]})),
        marks: (t.marks || []).map(m => ({time: sh(m[0]), text: m[1], color: m[2], shape: m[3], position: m[4]}))}, S.bt.chart);
      S.bt.key = key;
      return;
    }
    S.bt.chart = btChart(S.bt.el, bars, {up, tf, e1, e2: Math.max(sh(t.saida_t), e1 + 15 * tf), x: sh(t.saida_t), entry: t.entrada, sl: t.sl, tp: t.tp,
      be: t.be_nivel, exit: t.saida, R: t.R, Rtxt: rr(t.R, 2), minMove: .25, from: sh(Math.min(t.gap_t - 1800, t.toque_t - 3600)),
      zones: [{t1: sh(t.gap_t - 180 * (t.gap_tf || 5)), t2: e1, lo: t.gap_lo, hi: t.gap_hi, label: "gap " + (t.gap_tf || 5) + "m"}],
      marks: [{time: sh(t.toque_t), position: up ? "belowBar" : "aboveBar", color: "#ff9800", shape: up ? "arrowUp" : "arrowDown", text: "toque no gap"},
              {time: sh(t.wick_t), position: up ? "belowBar" : "aboveBar", color: "#9c27b0", shape: "circle", text: "wick"}]}, S.bt.chart);
    S.bt.key = key;
  }).catch(() => { S.bt.el.innerHTML = '<div class="empty">Não consegui carregar o gráfico.</div>'; });
}

/* ---------- 2) qualquer trade de cripto: botao 📈 -> janela com o grafico ---------- */
const BTREG = [];
function btReset() { BTREG.length = 0; }
function btBtn(t) {   // botao numa linha de trade (t = [entrada, saida, moeda, estrategia, R, ...desenho])
  if (!BTSYM[t[2]]) return "";
  BTREG.push(t);
  return `<button class="btn icon" title="Ver a trade no gráfico" onclick="event.stopPropagation();btOpenT(${BTREG.length - 1})">📈</button>`;
}
function btDetail(P, t) {   // [ts0, ts1, lado, entrada, stop, alvo, saida, tf, BE] ou null
  if (t.length >= 14) return Promise.resolve(t.slice(5));
  const lab = P && P.label;
  if (!lab) return Promise.resolve(null);
  const get = S.btk[lab] || (S.btk[lab] = fetch("bt/k/" + lab + ".json").then(x => x.ok ? x.json() : null).catch(() => null));
  return get.then(L => { const i = (P.trades || []).indexOf(t); return L && i >= 0 ? L[i] : null; });
}
function btOpenT(n) {
  const t = BTREG[n], P = typeof curPf === "function" ? curPf() : null;
  btModal(`<div class="empty">A carregar…</div>`);
  btDetail(P, t).then(d => {
    if (!d) { btModal(`<div class="card-head"><h2>Sem desenho</h2><button class="btn" onclick="btClose()">Fechar ✕</button></div><div class="empty">Esta trade não tem o desenho guardado (carteira de um teste antigo cuja estratégia já não existe).</div>`); return; }
    const [ts0, ts1, side, entry, sl, tp, exit, tf, be, beT] = d;
    btShow({coin: t[2], title: (P && P.label ? (typeof tag === "function" ? tag(P) : P.label) + " · " : "") + t[3], tf, ts0, ts1, up: side !== -1,
      entry, sl, tp, be, beT, exit, R: t[4], Rtxt: P && P.demo ? pc(t[4], 2) + " da conta" : rr(t[4], 2)});
  });
}
function btOpenDemo(id) {
  const p = ((S.demo || {}).pos || []).find(x => x.id === id);
  if (!p) return;
  const ts0 = Math.floor(Date.parse(p.entry_time) / 1000), open = p.status === "open";
  const ts1 = open ? Math.floor(Date.now() / 1000) : Math.floor(Date.parse(p.exit_time) / 1000);
  const sd = +(p.side || 1), e = +p.entry_price, st = +p.stop, risk = Math.abs(e - st), ex = open ? null : +p.exit_price;
  const sp = p.spec || {};
  btShow({coin: p.coin, title: "#D" + (p.account || 1) + " · " + p.strategy + (open ? " · ABERTA" : ""), tf: sp.tf || "1h", ts0, ts1, up: sd === 1,
    velas: sp.velas, journal: sp.journal, fonte: sp.fonte, zonas: sp.zonas,
    entry: e, sl: st, tp: p.tp ? +p.tp : null, be: null, exit: ex, open, R: p.r != null ? +p.r : (ex != null && risk ? sd * (ex - e) / risk : 0),
    Rtxt: p.r != null ? rr(+p.r, 2) : open ? "em aberto" : "—"});
}
function btModal(html) {
  let m = document.getElementById("btmodal");
  if (!m) {
    m = document.createElement("div"); m.id = "btmodal";
    m.style.cssText = "position:fixed;inset:0;z-index:1000;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;padding:16px";
    m.addEventListener("click", e => { if (e.target === m) btClose(); });
    document.body.appendChild(m);
  }
  if (S.btm) { S.btm.remove(); S.btm = null; }
  m.innerHTML = `<div style="background:var(--surface);color:var(--text);border-radius:14px;width:min(1100px,100%);max-height:96vh;overflow:auto;padding:16px 18px;box-shadow:0 10px 40px rgba(0,0,0,.35)">${html}</div>`;
  return m;
}
function btClose() { if (S.btm) { S.btm.remove(); S.btm = null; } const m = document.getElementById("btmodal"); if (m) m.remove(); }
document.addEventListener("keydown", e => {
  if (e.key === "Escape") btClose();
  if (document.getElementById("btmodal") || !document.getElementById("btslot") || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
  if (e.key === "ArrowRight") btGo(1);
  if (e.key === "ArrowLeft") btGo(-1);
});
function btShow(s) {
  const tfs = BTTF[s.tf] || 3600, sym = BTSYM[s.coin] || "NQ";
  const risk = Math.abs(s.entry - s.sl), rrr = s.tp != null && risk ? Math.abs(s.tp - s.entry) / risk : null;
  const nome = (typeof CN !== "undefined" && CN[s.coin]) || s.coin.toUpperCase();
  btModal(`<div class="card-head" style="margin-bottom:6px"><div><h2 style="margin:0">${esc(nome)} · ${s.up ? "Long ▲" : "Short ▼"}</h2>
      <p class="hint" style="margin:2px 0 0"><code>${esc(s.title)}</code> · velas de ${esc(s.tf)} (${esc(s.fonte || "Binance " + sym)}) · hora de Lisboa</p></div>
      <button class="btn" onclick="btClose()">Fechar ✕</button></div>
    <div class="kpis sm">
      ${kpi("Entrada", btPx(s.entry), btFmt(s.ts0))}
      ${kpi("Stop", btPx(s.sl), "risco " + nf(risk / s.entry * 100, 2) + "% do preço")}
      ${kpi("Alvo", s.tp != null ? btPx(s.tp) : "sem alvo fixo", rrr ? "RR 1:" + nf(rrr, 2) : "sai pelo sinal ou pelo tempo máximo")}
      ${kpi("Resultado", s.Rtxt, s.open ? "trade ainda aberta" : "saída " + btPx(s.exit) + " · " + btFmt(s.ts1), cls(s.R))}
      ${(tt => kpi("Tempo aberta", rvDur(tt), s.open ? "desde a entrada" : "da entrada à saída") + (b => kpi("Break-even", b.v, b.sub))(rvBE(tt)))(
        {t0: s.ts0, t1: s.ts1, be: s.be, beT: s.beT, entry: s.entry, sl: s.sl, tp: s.tp, exit: s.exit, R: s.R, mercado: s.coin, key: "modal"})}
    </div>
    ${s.journal ? `<div style="border:1px solid var(--border);border-left:4px solid ${s.R > 0 ? "var(--pos)" : "var(--neg)"};border-radius:10px;padding:8px 12px;margin:8px 0;background:var(--surface-2)">
      <b>📓 Journal</b>${s.journal.nota ? ` <span class="badge">Nota ${esc(s.journal.nota)}</span>` : ""}${s.journal.causa ? ` <span class="badge">${esc(s.journal.causa)}</span>` : ""}
      <p style="margin:4px 0 2px"><b>Porque entrou:</b> ${esc(s.journal.porque || "")}</p>${s.journal.aconteceu ? `<p style="margin:2px 0"><b>O que aconteceu:</b> ${esc(s.journal.aconteceu)}</p>` : ""}${s.journal.licao ? `<p style="margin:2px 0"><b>Lição:</b> ${esc(s.journal.licao)}</p>` : ""}${s.journal.estrutura ? `<p style="margin:2px 0"><b>🧭 Estrutura do mercado:</b> ${esc(s.journal.estrutura)}</p>` : ""}${s.journal.modelo ? `<p style="margin:2px 0"><b>⚙️ Entry model:</b> ${esc(s.journal.modelo)}</p>` : ""}${s.journal.obs ? `<p style="margin:2px 0"><b>🧠 Observação do Claude:</b> ${esc(s.journal.obs)}</p>` : ""}</div>` : ""}
    <div id="btmchart" style="height:min(520px,60vh);border:1px solid var(--border);border-radius:10px;overflow:hidden;margin-top:8px"><div class="empty">A carregar as velas…</div></div>
    <p class="hint" style="margin-top:8px">Caixa verde = até ao alvo · caixa vermelha = até ao stop · tracejado azul = BE · tracejado da entrada à saída = o caminho da trade. Velas da Binance (podem diferir uns cêntimos da Kraken). Esc fecha.</p>`);
  const pre = 80, post = 25, n = Math.min(1000, Math.ceil((s.ts1 - s.ts0) / tfs) + pre + post);
  const start = (Math.floor(s.ts0 / tfs) - pre) * tfs;
  const iv = BTTF[s.tf] ? s.tf : "1h";
  const kl = s.velas ? Promise.resolve(s.velas.map(v => [v[0] * 1000, v[1], v[2], v[3], v[4]])) :
    fetch(`https://api.binance.com/api/v3/klines?symbol=${sym}&interval=${iv}&startTime=${start * 1000}&limit=${n}`).then(x => x.json());
  Promise.all([btLib(), kl])
  /* velas guardadas com a trade (NQ, demo #D5) ou Binance (cripto) */
  .then(x => x)
    .then(([, k]) => {
      const el = document.getElementById("btmchart");
      if (!el) return;
      if (!Array.isArray(k) || !k.length) { el.innerHTML = '<div class="empty">A Binance não devolveu velas para este período.</div>'; return; }
      el.innerHTML = "";
      const off = tfs < 86400 ? btOff(s.ts0) : 0, sh = x => Math.floor((x + off) / tfs) * tfs;
      const bars = k.map(r => ({time: Math.floor(r[0] / 1000) + off, open: +r[1], high: +r[2], low: +r[3], close: +r[4]}));
      const e1 = sh(s.ts0), x = sh(s.ts1);
      S.btm = btChart(el, bars, {up: s.up, tf: tfs, e1, e2: Math.max(x, e1 + 12 * tfs), x, entry: s.entry, sl: s.sl, tp: s.tp, be: s.be,
        exit: s.exit != null ? s.exit : bars[bars.length - 1].close, R: s.R, Rtxt: s.Rtxt, from: e1 - pre * tfs,
        lines: s.zonas && s.zonas.liq ? [{t1: bars[0].time, t2: e1, p: s.zonas.liq[1], label: s.zonas.liq[0] + " (liquidez)"}] : [],
        zones: s.zonas ? [s.zonas.cond && {t1: bars[0].time, t2: e1, lo: s.zonas.cond[1], hi: s.zonas.cond[2], label: "FVG " + s.zonas.cond[0] + " (condição)"},
          s.zonas.ifvg && {t1: Math.max(bars[0].time, e1 - 20 * tfs), t2: e1, lo: s.zonas.ifvg[0], hi: s.zonas.ifvg[1], label: "iFVG 1m", c: "rgba(156,39,176,"}].filter(Boolean) : []}, S.btm);
    })
    .catch(() => { const el = document.getElementById("btmchart"); if (el) el.innerHTML = '<div class="empty">Não consegui carregar as velas da Binance.</div>'; });
}

/* ===================== REVISAO DE TRADES (pedido do Antonio, 2026-12-02) =====================
   Escolhe um teste (NQ com futuros reais ou carteira cripto #BK), passa setup a setup, muda de timeframe (15s ate diario)
   e escreve a tua opiniao em cada trade (tinhas entrado?, nota, tags, porque perdeu). As notas vao para trade_notes e o
   agente junta-as a mecanica (notes_lab.py). */
S.rv = {src: null, tf: "5m", sel: 0, f: "all", el: null, chart: null, key: null, cache: {}, list: null, listKey: null};
S.notes = null;
const RV_TF = [["15s", 15], ["30s", 30], ["1m", 60], ["2m", 120], ["3m", 180], ["4m", 240], ["5m", 300], ["15m", 900], ["30m", 1800],
               ["1h", 3600], ["2h", 7200], ["4h", 14400], ["1d", 86400]];
const RV_TAGS = ["setup A+", "perda normal", "contra o bias", "sem liquidez clara", "sem displacement", "entrada cedo", "entrada tarde",
                 "stop curto", "stop largo", "alvo longe", "devia ter ido a BE", "sessao errada", "noticia", "nao tinha entrado"];
const rvTok = () => { try { return localStorage.getItem("bt_note_token") || ""; } catch (_) { return ""; } };
function rvLoadNotes() {
  if (S.notes) return;
  S.notes = {};
  q("trade_notes?select=*&limit=10000").then(r => { S.notes = Object.fromEntries(r.map(n => [n.trade_key, n])); render(); }).catch(() => {});
}
function rvSources() {
  const out = [];
  for (const r of (S.data && S.data.runs || [])) if (r.params && r.params.chart && r.period === "dev")
    out.push({id: "nq:" + r.params.num, lab: r.params.num + " · NQ · " + r.variant, kind: "nq", set: r.params.chart, num: r.params.num});
  out.sort((a, b) => b.lab.localeCompare(a.lab));
  for (const P of portfolios().filter(p => !p.demo && p.mercado === "crypto"))
    out.push({id: "bk:" + P.id, lab: tag(P) + " · " + (P.nota || (P.ideas || []).join(" + ")).slice(0, 70), kind: "bk", P});
  return out;
}
/* lista normalizada de trades do teste escolhido */
function rvTrades(src) {
  const k = src.id;
  if (S.rv.listKey === k && S.rv.list) return S.rv.list;
  S.rv.list = null; S.rv.listKey = k;
  if (src.kind === "nq") {
    fetch("bt/" + src.set + "/trades.json").then(x => x.json()).then(all => {
      S.rv.list = all.filter(t => t.num === src.num).map(t => {
        const z = t.zones ? t.zones.map(z => ({t1: z[0], t2: z[1], lo: z[2], hi: z[3], label: z[4], c: z[5]})) :
          [{t1: t.gap_t - 180 * (t.gap_tf || 5), t2: t.entrada_t, lo: t.gap_lo, hi: t.gap_hi, label: "gap " + (t.gap_tf || 5) + "m", c: "o"}];
        const mk = t.marks ? t.marks.map(m => ({t: m[0], text: m[1], color: m[2], shape: m[3], position: m[4]})) : t.toque_t ? [
          {t: t.toque_t, text: "toque no gap", color: "#ff9800", shape: t.lado === "long" ? "arrowUp" : "arrowDown", position: t.lado === "long" ? "belowBar" : "aboveBar"},
          {t: t.wick_t, text: "wick", color: "#9c27b0", shape: "circle", position: t.lado === "long" ? "belowBar" : "aboveBar"}] : [];
        return {key: src.num + "|" + t.entrada_t, teste: src.num, mercado: "nq", up: t.lado === "long", t0: t.entrada_t, t1: t.saida_t,
          entry: t.entrada, sl: t.sl, tp: t.tp, exit: t.saida, be: t.be_nivel, beT: t.be_t, R: t.R, sessao: t.sessao, setup: t.nota || "", journal: t.journal, ficha: t.ficha,
          zones: z, lines: (t.lines || []).map(q => ({t1: q[0], t2: q[1], p: q[2], label: q[3]})), marks: mk, tf0: "1m"};
      });
      render();
    }).catch(() => { S.rv.list = []; render(); });
    return null;
  }
  const P = src.P;
  if (!P.trades) { ensureFull(P); return null; }
  const done = det => {
    S.rv.list = P.trades.map((t, i) => { const d = det(t, i); if (!d) return null;
      const [ts0, ts1, side, entry, sl, tp, exit, tf, be, beT] = d;
      return {key: P.label + "|" + t[2] + "|" + ts0, teste: tag(P), mercado: t[2], up: side !== -1, t0: ts0, t1: ts1, entry, sl, tp, exit, be, beT,
        R: t[4], sessao: t[3], setup: t[3], zones: [], lines: [], marks: [], tf0: tf};
    }).filter(Boolean);
    render();
  };
  if (P.trades.length && P.trades[0].length >= 14) done(t => t.slice(5));
  else fetch("bt/k/" + P.label + ".json").then(x => x.ok ? x.json() : []).then(L => done((t, i) => L[i])).catch(() => done(() => null));
  return null;
}
function rvFilter(L) {
  const f = S.rv.f;
  if (f === "g") return L.filter(t => t.R > 0);
  if (f === "p") return L.filter(t => t.R <= 0);
  if (f === "be") return L.filter(t => rvOutcome(t).k === "BE");
  if (f === "sem") return L.filter(t => !(S.notes || {})[t.key]);
  if (f === "com") return L.filter(t => (S.notes || {})[t.key]);
  return L;
}
/* quanto tempo a trade esteve aberta e o que aconteceu ao BE (quando armou e quando bateu) */
function rvDur(t) {
  if (t.t1 == null) return "ainda aberta";
  const s = Math.max(0, t.t1 - t.t0), d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.round(s % 3600 / 60);
  return d ? `${d} d ${h} h` : h ? `${h} h ${String(m).padStart(2, "0")} min` : `${m} min`;
}
function rvHora(ts) { return ts == null ? "" : new Date(ts * 1000).toLocaleString("pt-PT", {weekday: "short", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit"}); }
function rvBE(t) {
  const o = rvOutcome(t), beT = t.beT != null ? t.beT : (S.rv.fc && S.rv.fc[t.key] && S.rv.fc[t.key].beT);
  if (beT == null && t.be == null) return {v: "sem BE", sub: "esta estratégia não usa BE"};
  if (beT == null) return {v: "não armou", sub: `o preço não chegou ao gatilho${t.be != null && Math.abs(t.be - t.entry) > 1e-9 ? " (" + btPx(t.be) + ")" : ""}; o SL ficou no sítio inicial`};
  const arm = `SL passou para a entrada (${btPx(t.entry)}) ${rvHora(beT)}, ${Math.max(0, Math.round((beT - t.t0) / 60))} min depois da entrada`;
  return o.k === "BE" ? {v: "bateu no BE", sub: `${arm} · bateu ${rvHora(t.t1)}`} : {v: "armou, não bateu", sub: `${arm} · a trade acabou em ${o.k}`};
}
/* WIN / LOSS / BE e porque fechou (TP, SL, BE, tempo/sinal), a partir dos precos da trade */
function rvOutcome(t) {
  const risk = Math.abs(t.entry - t.sl) || 1e-9, near = (a, b) => a != null && b != null && Math.abs(a - b) <= risk * 0.03;
  const ex = t.exit, nq = t.mercado === "nq";
  if (t.t1 == null || ex == null) return {k: "ABERTA", c: "neu", txt: "Trade ainda aberta."};
  const hNY = new Date(t.t1 * 1000).toLocaleTimeString("pt-PT", {timeZone: "America/New_York", hour: "2-digit", minute: "2-digit"});
  const fim = nq ? `fim da janela da estratégia: às ${hNY} de Nova Iorque fecha tudo o que estiver aberto (${hNY < "06:00" ? "sessão da Ásia acaba às 03:00 NY" : "sessão de NY acaba às 12:00 NY"}), sem ter tocado no TP nem no SL` : "sinal de saída ou tempo máximo da estratégia";
  if (near(ex, t.entry))
    return {k: "BE", c: "mid", txt: `Break-even: ${t.be != null ? `o preço chegou a ${btPx(t.be)} (o 1.º gap de 5m contrário no caminho), o stop passou para a entrada e ` : "o stop estava na entrada e "}o preço voltou à entrada antes do TP. Resultado ${rr(t.R, 2)} (só custos).`};
  if (near(ex, t.tp)) return {k: "WIN", c: "ok", txt: `Bateu o TP em ${btPx(t.tp)}${t.journal && /alvo: ([^.]+)/i.exec(t.journal.porque || "") ? " (" + /alvo: ([^.]+)/i.exec(t.journal.porque)[1] + ")" : ""}: o preço foi entregar à liquidez/alvo. ${rr(t.R, 2)}.`};
  if (near(ex, t.sl)) return {k: "LOSS", c: "bad", txt: `Bateu o SL em ${btPx(t.sl)} (stop inicial${nq ? ", fim da wick do sweep / manipulação" : ""}): o preço invalidou o setup antes de chegar ao alvo. ${rr(t.R, 2)}.`};
  return t.R > 0 ? {k: "WIN", c: "ok", txt: `Fechou com lucro sem chegar ao TP: saiu por ${fim} em ${btPx(ex)}. ${rr(t.R, 2)}.`}
                 : {k: "LOSS", c: "bad", txt: `Fechou a perder sem tocar no SL: saiu por ${fim} em ${btPx(ex)}. ${rr(t.R, 2)}.`};
}
function vRevisao() {
  rvLoadNotes();
  if (!S.data) return `<div class="card"><div class="empty">A carregar…</div></div>`;
  const SRC = rvSources();
  if (!S.rv.src || !SRC.find(s => s.id === S.rv.src)) S.rv.src = SRC.find(s => s.id === "nq:#250") ? "nq:#250" : SRC.length ? SRC[0].id : null;   // comeca pela continuacao do Antonio
  const src = SRC.find(s => s.id === S.rv.src);
  const sel = `<select id="rvSrc" onchange="S.rv.src=this.value;S.rv.sel=0;S.rv.key=null;render()" style="max-width:100%">${SRC.map(s => `<option value="${esc(s.id)}" ${s.id === S.rv.src ? "selected" : ""}>${esc(s.lab)}</option>`).join("")}</select>`;
  const L0 = src ? rvTrades(src) : [];
  if (!L0) return `<div class="card"><h2>Revisão de trades</h2>${sel}<div class="empty">A carregar as trades…</div></div>`;
  const L = rvFilter(L0), nNotas = L0.filter(t => (S.notes || {})[t.key]).length;
  S.rv.sel = Math.min(Math.max(0, S.rv.sel), Math.max(0, L.length - 1));
  const t = L[S.rv.sel], N = t ? (S.notes || {})[t.key] || {} : {};
  if (S.rv.s15 === undefined) { S.rv.s15 = null; rvJson("bt/nq/s15/index.json").then(x => { S.rv.s15 = !!x; if (x) render(); }); }
  const tfOk = s => !(src && src.kind === "nq" && s < 60 && !S.rv.s15);
  const tfs = `<div class="seg">${RV_TF.filter(([k, s]) => tfOk(s)).map(([k, s]) => `<button class="${k === S.rv.tf ? "on" : ""}" onclick="S.rv.tf='${k}';render()">${k}</button>`).join("")}</div>${src && src.kind === "nq" && !S.rv.s15 ? `<span class="muted" style="font-size:12px;margin-left:8px">15s/30s do NQ: falta correr o workflow nq-seconds (Databento)</span>` : ""}`;
  const rrr = t && t.tp != null ? Math.abs(t.tp - t.entry) / Math.abs(t.entry - t.sl) : null;
  const info = t ? `<div class="kpis sm">${kpi((t.up ? "Long ▲ " : "Short ▼ ") + (CN[t.mercado] || t.mercado.toUpperCase()), btFmt(t.t0), esc(t.sessao || ""))}
      ${kpi("Entrada", btPx(t.entry), "stop " + btPx(t.sl))}${kpi("Alvo", t.tp != null ? btPx(t.tp) : "sem alvo fixo", rrr ? "RR 1:" + nf(rrr, 2) : "")}
      ${kpi("Resultado", rr(t.R, 2), t.t1 ? "saída " + (t.exit != null ? btPx(t.exit) : "") + " · " + btFmt(t.t1) : "", cls(t.R))}
      ${kpi("Tempo aberta", rvDur(t), t.t1 ? "da entrada à saída" : "")}${(b => kpi("Break-even", b.v, b.sub))(rvBE(t))}</div>` : "";
  const J = t && t.journal;
  const F = t ? (t.ficha || rvFichaCrypto(t)) : null;
  const jtxt = t ? `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:10px;margin:10px 0">
      ${[["🎯 Porque da entrada", F && F.porque], ["🧭 Estrutura do mercado", F && F.estrutura], ["⚙️ Entry model", F && F.modelo], ["🧠 Observação do Claude", F && F.obs]]
        .map(([h, v]) => `<div style="padding:10px 12px;border:1px solid var(--border);border-radius:10px;background:var(--surface-2)"><div style="font-weight:600;margin-bottom:4px">${h}</div><div class="small">${v ? esc(v) : '<span class="muted">a calcular…</span>'}</div></div>`).join("")}
    </div>` : "";
  const chip = (v, cur, fn) => `<button class="${v === cur ? "on" : ""}" onclick="${fn}('${v}')">${v === "nao" ? "não" : v}</button>`;
  const tags = new Set(N.tags || S.rv.draft && S.rv.draft.key === (t && t.key) && S.rv.draft.tags || []);
  const D = S.rv.draft && t && S.rv.draft.key === t.key ? S.rv.draft : {key: t && t.key, tinha_entrado: N.tinha_entrado || "", nota: N.nota || "", tags: [...(N.tags || [])], porque: N.porque || "", opiniao: N.opiniao || ""};
  S.rv.draft = D;
  const form = t ? `<div class="card" style="border-left:4px solid var(--accent)"><h2>📝 A tua opinião sobre esta trade</h2>
      <p class="hint">O agente lê isto e junta à mecânica: procura o que as trades em que "tinhas entrado" têm em comum, transforma em regras e testa-as no backtest.</p>
      <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin:6px 0">
        <span>Tinhas entrado? <span class="seg">${["sim", "talvez", "nao"].map(v => chip(v, D.tinha_entrado, "rvSet.bind(null,'tinha_entrado')")).join("")}</span></span>
        <span>Nota do setup <span class="seg">${["A", "B", "C"].map(v => chip(v, D.nota, "rvSet.bind(null,'nota')")).join("")}</span></span></div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;margin:6px 0">${RV_TAGS.map(g => `<button class="btn ${D.tags.includes(g) ? "on" : ""}" style="${D.tags.includes(g) ? "background:var(--accent-soft);color:var(--accent);border-color:var(--accent)" : ""}" onclick="rvTag('${g}')">${esc(g)}</button>`).join("")}</div>
      <label class="small">Porque ganhou / perdeu (na tua opinião)<textarea id="rvPorque" rows="2" style="width:100%;font:inherit;margin-top:4px" oninput="S.rv.draft.porque=this.value">${esc(D.porque)}</textarea></label>
      <label class="small">O que farias diferente / o que viste que o bot não vê<textarea id="rvOp" rows="2" style="width:100%;font:inherit;margin-top:4px" oninput="S.rv.draft.opiniao=this.value">${esc(D.opiniao)}</textarea></label>
      <div style="display:flex;gap:8px;align-items:center;margin-top:8px;flex-wrap:wrap">
        ${rvTok() ? "" : `<input id="rvTok" placeholder="código para gravar (só a 1.ª vez)" style="padding:8px;border:1px solid var(--border);border-radius:8px;min-width:240px">`}
        <button class="btn" style="background:var(--accent);color:#fff;border-color:var(--accent)" onclick="rvSave()">Guardar e seguinte ›</button>
        <span class="small muted" id="rvMsg">${N.atualizado_em ? "guardada a " + new Date(N.atualizado_em).toLocaleString("pt-PT", {dateStyle: "short", timeStyle: "short"}) : "ainda sem opinião"}</span></div></div>` : "";
  const per = 20, pg = Math.floor(S.rv.sel / per), vis = L.slice(pg * per, pg * per + per);
  return `<div class="card"><div class="card-head"><div style="min-width:0;flex:1"><h2>Revisão de trades</h2><p class="hint">Escolhe o teste, passa setup a setup (← →), muda de timeframe e diz o que achas de cada trade. ${L0.length} trades · ${nNotas} com a tua opinião.</p>${sel}</div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">${seg([["all", "Todas"], ["g", "Win"], ["p", "Loss"], ["be", "BE"], ["sem", "Sem opinião"], ["com", "Com opinião"]], S.rv.f, "(v=>{S.rv.f=v;S.rv.sel=0;render()})")}</div></div>
    ${t ? (() => { const o = rvOutcome(t); return `<div style="display:flex;gap:10px;align-items:center;margin:8px 0;padding:10px 14px;border-radius:10px;background:var(--surface-2);border-left:5px solid ${o.c === "ok" ? "var(--pos)" : o.c === "bad" ? "var(--neg)" : "var(--warn)"}"><span class="badge ${o.c}" style="font-size:15px;padding:4px 12px">${o.k}</span><span><b>Porque fechou:</b> ${esc(o.txt)}</span></div>`; })() : ""}
    ${info}${jtxt}
    <div style="display:flex;gap:8px;align-items:center;margin:10px 0;flex-wrap:wrap"><button class="btn" ${S.rv.sel > 0 ? "" : "disabled"} onclick="rvGo(-1)">‹ Anterior</button>
      <span class="small muted">trade ${L.length ? S.rv.sel + 1 : 0} de ${L.length}</span><button class="btn" ${S.rv.sel < L.length - 1 ? "" : "disabled"} onclick="rvGo(1)">Seguinte ›</button>${tfs}</div>
    <div id="rvslot" style="height:520px;border:1px solid var(--border);border-radius:10px;overflow:hidden"></div></div>
    ${form}
    <div class="card"><div class="scroll"><table class="t"><thead><tr><th>Entrada (Lisboa)</th><th>Mercado</th><th>Lado</th><th>Fecho</th><th class="num">Resultado</th><th>A tua opinião</th></tr></thead><tbody>
      ${vis.map((x, i) => { const n = (S.notes || {})[x.key]; return `<tr class="click ${pg * per + i === S.rv.sel ? "sel" : ""}" onclick="S.rv.sel=${pg * per + i};render()"><td>${btFmt(x.t0)}</td><td>${esc(CN[x.mercado] || x.mercado)}</td><td>${x.up ? "▲ Long" : "▼ Short"}</td><td>${(o => `<span class="badge ${o.c}">${o.k}</span>`)(rvOutcome(x))}</td><td class="num ${cls(x.R)}">${rr(x.R, 2)}</td><td class="small">${n ? `${n.tinha_entrado ? "tinha entrado: " + (n.tinha_entrado === "nao" ? "não" : n.tinha_entrado) : ""} ${n.nota ? "· " + n.nota : ""} ${(n.tags || []).slice(0, 2).map(esc).join(", ")}` : `<span class="muted">—</span>`}</td></tr>`; }).join("")}
    </tbody></table></div><div class="pager"><button class="btn icon" ${pg ? "" : "disabled"} onclick="S.rv.sel=${(pg - 1) * per};render()">‹</button><span>página ${pg + 1} de ${Math.max(1, Math.ceil(L.length / per))}</span><button class="btn icon" ${(pg + 1) * per < L.length ? "" : "disabled"} onclick="S.rv.sel=${(pg + 1) * per};render()">›</button></div></div>`;
}
function rvList() { const s = rvSources().find(x => x.id === S.rv.src); return s && S.rv.listKey === s.id && S.rv.list ? rvFilter(S.rv.list) : []; }
function rvGo(d) { const L = rvList(); const n = S.rv.sel + d; if (n >= 0 && n < L.length) { S.rv.sel = n; S.rv.draft = null; render(); } }
function rvSet(campo, v) { S.rv.draft[campo] = S.rv.draft[campo] === v ? "" : v; render(); }
function rvTag(g) { const a = S.rv.draft.tags; const i = a.indexOf(g); if (i >= 0) a.splice(i, 1); else a.push(g); render(); }
async function rvSave() {
  const L = rvList(), t = L[S.rv.sel]; if (!t) return;
  const el = document.getElementById("rvTok");
  if (el && el.value.trim()) { try { localStorage.setItem("bt_note_token", el.value.trim()); } catch (_) {} }
  const tok = rvTok() || (el && el.value.trim());
  const msg = document.getElementById("rvMsg");
  if (!tok) { if (msg) msg.textContent = "falta o código para gravar"; return; }
  const D = S.rv.draft, note = {trade_key: t.key, teste: t.teste, mercado: t.mercado, lado: t.up ? 1 : -1, r: t.R, entrada_t: new Date(t.t0 * 1000).toISOString(),
    tinha_entrado: D.tinha_entrado, nota: D.nota, tags: D.tags, porque: D.porque, opiniao: D.opiniao};
  try {
    const r = await fetch(SB + "rpc/save_trade_note", {method: "POST", headers: {apikey: KEY, Authorization: "Bearer " + KEY, "Content-Type": "application/json"},
      body: JSON.stringify({p_token: tok, p_note: note})});
    if (!r.ok) throw new Error((await r.text()).slice(0, 120));
    S.notes[t.key] = {...note, atualizado_em: new Date().toISOString()};
    S.rv.draft = null;
    if (S.rv.sel < L.length - 1) S.rv.sel++;
    render();
  } catch (e) { if (msg) msg.textContent = "não gravou: " + e.message + (String(e.message).includes("token") ? " (código errado?)" : ""); if (String(e.message).includes("token")) try { localStorage.removeItem("bt_note_token"); } catch (_) {} }
}
document.addEventListener("keydown", e => {
  if (!document.getElementById("rvslot") || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
  if (e.key === "ArrowRight") rvGo(1);
  if (e.key === "ArrowLeft") rvGo(-1);
});
/* velas: NQ a partir dos ficheiros do painel (1m por mes, 1h, diario); cripto da Binance (1s/1m/... nativos, 2m/4m/15s/30s agregados) */
function rvJson(path) { return S.rv.cache[path] || (S.rv.cache[path] = fetch(path).then(x => x.ok ? x.json() : null).catch(() => null)); }
function rvUnpack(p) { return p ? p.b.map(b => [p.t0 + b[0] * p.step, b[1] / 4, b[2] / 4, b[3] / 4, b[4] / 4]) : []; }
async function rvNQ(tf, a, b) {
  if (tf < 60) {   // 15s/30s: velas de 15s da Databento so a volta das trades (nq_seconds.py)
    const ms = [], d = new Date(a * 1000); d.setUTCDate(1);
    while (d.getTime() / 1000 <= b) { ms.push(d.getUTCFullYear() + "-" + String(d.getUTCMonth() + 1).padStart(2, "0")); d.setUTCMonth(d.getUTCMonth() + 1); }
    const parts = await Promise.all(ms.map(m => rvJson("bt/nq/s15/" + m + ".json")));
    return parts.flatMap(rvUnpack).filter(x => x[0] >= a && x[0] <= b);
  }
  if (tf >= 86400) return rvUnpack(await rvJson("bt/nq/d1.json")).filter(x => x[0] >= a - 86400 && x[0] <= b);
  if (tf >= 3600) return rvUnpack(await rvJson("bt/nq/h1.json")).filter(x => x[0] >= a && x[0] <= b);
  const ms = [], d = new Date(a * 1000); d.setUTCDate(1);
  while (d.getTime() / 1000 <= b) { ms.push(d.getUTCFullYear() + "-" + String(d.getUTCMonth() + 1).padStart(2, "0")); d.setUTCMonth(d.getUTCMonth() + 1); }
  const parts = await Promise.all(ms.map(m => rvJson("bt/nq/m1/" + m + ".json")));
  return parts.flatMap(rvUnpack).filter(x => x[0] >= a && x[0] <= b);
}
async function rvCrypto(coin, tf, a, b) {
  const sym = BTSYM[coin]; if (!sym) return [];
  const native = {60: "1m", 180: "3m", 300: "5m", 900: "15m", 1800: "30m", 3600: "1h", 7200: "2h", 14400: "4h", 86400: "1d"}[tf];
  const iv = native || (tf < 60 ? "1s" : "1m"), ivs = {"1s": 1, "1m": 60}[iv] || tf;
  const out = []; let s = a;
  for (let k = 0; k < 8 && s < b; k++) {
    const r = await fetch(`https://api.binance.com/api/v3/klines?symbol=${sym}&interval=${iv}&startTime=${s * 1000}&limit=1000`).then(x => x.json()).catch(() => []);
    if (!Array.isArray(r) || !r.length) break;
    for (const x of r) out.push([Math.floor(x[0] / 1000), +x[1], +x[2], +x[3], +x[4]]);
    s = Math.floor(r[r.length - 1][0] / 1000) + ivs;
    if (r.length < 1000) break;
  }
  return out.filter(x => x[0] <= b);
}
/* ficha das trades cripto: modelo a partir do nome da ideia; estrutura e observacao a partir das velas de 1h/1d da Binance (so o que se sabia antes da entrada) */
function rvIdea(name, up) {
  const n = String(name || ""), f = [], m = [];
  const g = re => { const x = re.exec(n); return x ? x : null; };
  let x;
  const tf = (g(/-(\d+[hd]|d)(?:-|$)/) || [0, "d"])[1].replace(/^d$/, "diario");
  if ((x = g(/(?:dc|donchian)(\d+)/))) { f.push(`rutura do ${up ? "maximo" : "minimo"} das ultimas ${x[1]} velas de ${tf}`); m.push(`Rutura Donchian ${x[1]} (${tf})`); }
  if ((x = g(/sma(\d+)(up)?/))) { f.push(`fecho ${up ? "acima" : "abaixo"} da media de ${x[1]} velas de ${tf}${x[2] ? " com a media a subir" : ""}`); m.push(`Tendencia: preco vs media ${x[1]} (${tf})`); }
  if (/rsi2/.test(n)) { f.push("RSI(2) em sobrevenda (compra da queda)"); m.push("Reversao curta RSI(2)"); }
  if (/ibs/.test(n)) { f.push("fecho perto do minimo do dia (IBS baixo)"); m.push("Reversao IBS"); }
  if (/persist/.test(n)) f.push("6 fechos seguidos do mesmo lado da media (sem serras)");
  if (/struct-btc/.test(n)) f.push("lado decidido pela estrutura diaria do BTC");
  if (/struct-own/.test(n)) f.push("lado decidido pela estrutura diaria da propria moeda");
  if (/bull50/.test(n)) f.push("BTC acima da media de 50 dias"); else if (/bull|bw/.test(n)) f.push("regime do BTC em alta (acima da media de 200 dias)");
  if (/b100/.test(n)) f.push("BTC acima da media de 100 dias");
  if (/bear/.test(n)) f.push("regime do BTC em baixa (abaixo da media de 200 dias)");
  if ((x = g(/vol(\d+)/))) f.push(`volume >= ${(+x[1] / 10).toFixed(1)}x a media`);
  if ((x = g(/mom(\d+)/))) f.push(`moeda a subir nos ultimos ${x[1]} dias`);
  const st = g(/-s(\d+)(?:-|$)/), tp = g(/tp(\d+)/), mh = g(/mh(\d+)/);
  const tpv = tp ? (tp[1].startsWith("0") ? +("0." + tp[1].slice(1)) : +tp[1]) : null;
  const gest = [st ? `stop ${st[1]} ATR` : "stop em ATR", tpv ? `alvo ${tpv}R` : "sem alvo fixo (sai pelo sinal)", mh ? `tempo maximo ${mh[1]} velas` : "",
                /lose7/.test(n) ? "sai ao 7.o dia se estiver a perder" : "", /rx/.test(n) ? "sai quando o regime do BTC desliga" : ""].filter(Boolean).join(", ");
  return {porque: `${up ? "Long" : "Short"} porque: ${f.join("; ") || n}.`, modelo: `${m.join(" + ") || n} (${n}). Entrada no fecho da vela de ${tf}; ${gest}.`};
}
async function rvKl(sym, iv, q) { return fetch(`https://api.binance.com/api/v3/klines?symbol=${sym}&interval=${iv}&${q}`).then(x => x.json()).then(r => Array.isArray(r) ? r.map(x => [Math.floor(x[0] / 1000), +x[1], +x[2], +x[3], +x[4]]) : []).catch(() => []); }
function rvFichaCrypto(t) {
  S.rv.fc = S.rv.fc || {};
  const c = S.rv.fc[t.key];
  if (c) return c === 1 ? null : c;
  S.rv.fc[t.key] = 1;
  const sym = BTSYM[t.mercado], I = rvIdea(t.setup, t.up);
  if (!sym) return (S.rv.fc[t.key] = {...I, estrutura: "sem dados", obs: ""});
  Promise.all([rvKl(sym, "1h", `endTime=${t.t0 * 1000}&limit=300`), rvKl(sym, "1d", `endTime=${t.t0 * 1000}&limit=25`), rvKl(sym, "1h", `startTime=${t.t0 * 1000}&limit=1000`)]).then(([h1, d1, af]) => {
    h1 = h1.filter(b => b[0] + 3600 <= t.t0); d1 = d1.filter(b => b[0] + 86400 <= t.t0);
    if (h1.length < 30 || !af.length) {   // Binance sem velas (rede ou moeda ainda nao listada nessa data)
      delete S.rv.fc[t.key];
      S.rv.fc[t.key] = {...I, estrutura: "Sem velas de 1h da Binance para esta data (a moeda ainda nao tinha historico ou a rede falhou).", obs: rvOutcome(t).txt};
      const cur = rvList()[S.rv.sel]; if (cur && cur.key === t.key) render();
      return;
    }
    const side = t.up ? 1 : -1, px = t.entry, sh = [], sl = [];
    for (let j = 2; j < h1.length - 2; j++) {
      const w = h1.slice(j - 2, j + 3);
      if (h1[j][2] === Math.max(...w.map(b => b[2]))) sh.push(h1[j][2]);
      if (h1[j][3] === Math.min(...w.map(b => b[3]))) sl.push(h1[j][3]);
    }
    let e1 = "sem swings suficientes", t1h = 0;
    if (sh.length >= 2 && sl.length >= 2) {
      const [a2, a1] = sh.slice(-2), [b2, b1] = sl.slice(-2);
      if (a1 > a2 && b1 > b2) { t1h = 1; e1 = `ALTA (topo ${btPx(a1)} > ${btPx(a2)}, fundo ${btPx(b1)} > ${btPx(b2)})`; }
      else if (a1 < a2 && b1 < b2) { t1h = -1; e1 = `BAIXA (topo ${btPx(a1)} < ${btPx(a2)}, fundo ${btPx(b1)} < ${btPx(b2)})`; }
      else e1 = "LATERAL / em transicao";
      if (px > a1) e1 += `; preco acima do ultimo topo de 1h (${btPx(a1)}) = quebra para cima`;
      else if (px < b1) e1 += `; preco abaixo do ultimo fundo de 1h (${btPx(b1)}) = quebra para baixo`;
    }
    let e2 = "sem dados", td = 0;
    if (d1.length >= 20) {
      const ma = d1.slice(-20).reduce((s, b) => s + b[4], 0) / 20, y = d1[d1.length - 1];
      td = y[4] > ma ? 1 : -1;
      e2 = `${td === 1 ? "ALTA" : "BAIXA"} (fecho de ontem ${td === 1 ? "acima" : "abaixo"} da media de 20 dias); preco ` +
        (px > y[2] ? `acima do maximo de ontem (${btPx(y[2])})` : px < y[3] ? `abaixo do minimo de ontem (${btPx(y[3])})` : `dentro do range de ontem, a ${Math.round((px - y[3]) / (y[2] - y[3] || 1) * 100)}%`);
    }
    const l24 = h1.slice(-24), hi = Math.max(...l24.map(b => b[2])), lo = Math.min(...l24.map(b => b[3])), p24 = (px - lo) / (hi - lo || 1);
    const fav = [["1h", t1h], ["diario", td]].filter(z => z[1] === side).map(z => z[0]), con = [["1h", t1h], ["diario", td]].filter(z => z[1] === -side).map(z => z[0]);
    const est = `1h: ${e1}. Diario: ${e2}. Range das ultimas 24h: ${Math.round(p24 * 100)}% (${p24 > .5 ? "premium" : "discount"}). ` +
      (fav.length ? `A FAVOR do ${fav.join(" e do ")}` : "") + (fav.length && con.length ? "; " : "") + (con.length ? `CONTRA o ${con.join(" e o ")}` : "") + (fav.length || con.length ? "." : "Sem tendencia clara.");
    // MFE/MAE com velas de 1h e se foi ao alvo nas 24h depois da saida
    const risk = Math.abs(t.entry - t.sl) || 1e-9, inT = af.filter(b => b[0] >= t.t0 - 3600 && b[0] < (t.t1 || t.t0)), dep = af.filter(b => b[0] >= (t.t1 || 0) && b[0] < (t.t1 || 0) + 86400);
    const mfe = inT.length ? Math.max(0, side === 1 ? (Math.max(...inT.map(b => b[2])) - t.entry) / risk : (t.entry - Math.min(...inT.map(b => b[3]))) / risk) : 0;
    const mae = inT.length ? Math.max(0, side === 1 ? (t.entry - Math.min(...inT.map(b => b[3]))) / risk : (Math.max(...inT.map(b => b[2])) - t.entry) / risk) : 0;
    const tpD = t.tp != null && dep.some(b => side === 1 ? b[2] >= t.tp : b[3] <= t.tp), o = [], k = rvOutcome(t).k;
    if (k === "BE") o.push(tpD ? "Foi a BE e a seguir foi ao alvo: BE cedo demais." : `BE bem posto: chegou a +${nf(mfe, 2)}R e voltou.`);
    else if (t.R < -0.05 && mfe >= 0.8) o.push(`Chegou a +${nf(mfe, 2)}R e devolveu tudo: parcial ou BE a 1R salvava.`);
    else if (t.R < -0.05 && mfe < 0.2) o.push("Nunca andou a favor: falsa partida.");
    else if (t.R < -0.05 && tpD) o.push("Tirou o stop e depois foi ao alvo: stop apertado.");
    else if (t.R < -0.05) o.push(`Perda normal: andou +${nf(mfe, 2)}R e nao teve forca para o alvo.`);
    else if (t.R > 0.05 && mae < 0.3) o.push("Trade limpa: quase nao andou contra.");
    else if (t.R > 0.05) o.push(`Ganhou mas sofreu ate -${nf(mae, 2)}R antes: entrada cedo.`);
    if (con.length === 2) o.push("Contra o 1h e o diario: eu nao pegava nesta.");
    else if (fav.length === 2) o.push("Tudo alinhado (1h e diario a favor).");
    else if (con.length && !fav.length) o.push("Contra uma tendencia e nenhuma a favor: setup fraco.");
    let beT = null;   // carteiras antigas sem a hora do BE: 1.a vela de 1h em que o preco tocou o alvo (e ai que o motor passa o stop para BE)
    if (t.be != null && t.beT == null && t.tp != null) { const b = inT.find(b => b[0] >= t.t0 - 3600 && (side === 1 ? b[2] >= t.tp : b[3] <= t.tp)); if (b) beT = Math.max(b[0], t.t0); }
    S.rv.fc[t.key] = {...I, beT, estrutura: est, obs: (o.join(" ") || "Trade normal do setup.") + ` (MFE +${nf(mfe, 2)}R, MAE -${nf(mae, 2)}R, velas de 1h.)`};
    const cur = rvList()[S.rv.sel];
    if (cur && cur.key === t.key) render();
  });
  return null;
}
/* inicio do setup (liquidez/zonas/marcas, ou a entrada) e fim (saida): o grafico centra-se aqui em qualquer timeframe */
function rvSpan(t) {
  const ts = [t.t0, ...t.marks.map(m => m.t), ...t.zones.map(z => z.t2)].filter(v => v != null);
  const ini = Math.min(...ts, t.t0 - 600), fim = Math.max(t.t1 || t.t0, t.t0);
  return [ini, fim];
}
function rvMount() {
  const slot = document.getElementById("rvslot");
  if (!slot) return;
  const t = rvList()[S.rv.sel];
  if (!S.rv.el) { S.rv.el = document.createElement("div"); S.rv.el.style.cssText = "width:100%;height:100%"; }
  slot.appendChild(S.rv.el);
  if (!t) return;
  const tf = (RV_TF.find(x => x[0] === S.rv.tf) || [0, 300])[1], key = t.key + "|" + tf + "|" + btDark();
  if (S.rv.key === key && S.rv.chart) return;
  S.rv.key = key; S.rv.el.style.opacity = ".4";
  const crypto = t.mercado !== "nq";
  const back = tf < 60 ? Math.max(1500, t.t0 - rvSpan(t)[0] + 900) : tf >= 86400 ? 200 * 86400 : 250 * tf, fwd = tf < 60 ? 900 : 80 * tf;
  const a = t.t0 - back, b = (t.t1 || t.t0) + fwd;
  (crypto ? rvCrypto(t.mercado, tf, a, b) : rvNQ(tf, a, b)).then(raw => Promise.all([btLib(), raw])).then(([, raw]) => {
    if (S.rv.key !== key) return;
    S.rv.el.style.opacity = "1";
    if (!raw.length) { if (S.rv.chart) { S.rv.chart.remove(); S.rv.chart = null; } S.rv.el.innerHTML = '<div class="empty">Sem velas para este período/timeframe.</div>'; return; }
    S.rv.el.innerHTML = "";
    const off = tf < 86400 ? btOff(t.t0) : 0, sh = x => Math.floor((x + off) / tf) * tf, bars = [];
    for (const [ts, o, h, l, c] of raw) { const tt = sh(ts), z = bars[bars.length - 1];
      if (z && z.time === tt) { z.high = Math.max(z.high, h); z.low = Math.min(z.low, l); z.close = c; } else bars.push({time: tt, open: o, high: h, low: l, close: c}); }
    const e1 = sh(t.t0), x = sh(t.t1 || t.t0), b0 = bars[0].time, cl = v => Math.max(b0, sh(v));
    const COL = {o: "rgba(255,152,0,", p: "rgba(156,39,176,", b: "rgba(41,98,255,"};
    S.rv.chart = btChart(S.rv.el, bars, {up: t.up, tf, e1, e2: Math.max(x, e1 + 15 * tf), x, center: rvSpan(t), entry: t.entry, sl: t.sl, tp: t.tp, be: t.be,
      exit: t.exit != null ? t.exit : bars[bars.length - 1].close, R: t.R, Rtxt: rr(t.R, 2), minMove: crypto ? undefined : .25, from: e1 - 120 * tf,
      zones: t.zones.map(z => ({t1: cl(z.t1), t2: sh(z.t2), lo: z.lo, hi: z.hi, label: z.label, c: COL[z.c] || COL.o})),
      lines: t.lines.map(q => ({t1: cl(q.t1), t2: sh(q.t2), p: q.p, label: q.label})),
      marks: t.marks.map(m => ({time: sh(m.t), text: m.text, color: m.color, shape: m.shape, position: m.position}))}, S.rv.chart);
  }).catch(() => { S.rv.el.innerHTML = '<div class="empty">Não consegui carregar as velas.</div>'; });
}
