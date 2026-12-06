// Verificacao do lucid731.fxr.js fora do FX Replay: node verifica_fxr.js lucid731.fxr.js velas.csv (ms,open,high,low,close) saida.json [json]
// Simula o FXR: cada vela corre o script todo; as `var` persistem (com o argumento json, passam por JSON entre velas: NaN -> null).
const fs = require('fs');
const raw = fs.readFileSync(process.argv[2], 'utf8');
const nomes = [...raw.matchAll(/var (s_\w+) = /g)].map((m) => m[1]);
const src = raw.replace(/var (s_\w+) = ([^;]+);/g, 'if (typeof globalThis.$1 === "undefined") globalThis.$1 = $2;');
const rows = fs.readFileSync(process.argv[3], 'utf8').trim().split('\n').map((l) => l.split(',').map(Number));
const json = process.argv[5] === 'json';
const boxes = []; let i = 0;
const ser = (k) => (n) => { const j = i - n; return j >= 0 ? rows[j][k] : NaN; };
const ctx = { barIndex: 0, indicator() {}, color: {}, ta: { sma: () => NaN }, input: { int: (t, d) => d, bool: (t, d) => d }, plot() {},
  rectangle: { create: (a, b, c, d, o) => boxes.push({ t0: a, t1: c, o }) },
  time: ser(0), open: ser(1), high: ser(2), low: ser(3), close: ser(4) };
const fn = new Function(...Object.keys(ctx), src);
for (i = 0; i < rows.length; i++) {
  ctx.barIndex = i; fn(...Object.values(ctx));
  if (json) for (const k of nomes) globalThis[k] = JSON.parse(JSON.stringify(globalThis[k]));
}
const err = boxes.filter((b) => b.o.text && b.o.text.startsWith('ERRO'));
if (err.length) console.log(err[0].o.text);
const tr = boxes.filter((b) => b.o.text && !b.o.text.startsWith('ERRO')).map((b) => ({ t: b.t0 / 1000, txt: b.o.text }));
fs.writeFileSync(process.argv[4], JSON.stringify(tr));
console.log('trades', tr.length);
