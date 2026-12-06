// Verificacao do lucid731.fxr.js em qualquer timeframe, fora do FX Replay:
//   node verifica_fxr_tf.js lucid731.fxr.js velas1m.csv saida.json <minutos do grafico> <fecha|forma> [repete]
// fecha = cada vela do grafico chega inteira (replay no timeframe do grafico); forma = replay em 1m: a vela do grafico forma-se
// minuto a minuto e o script corre a cada minuto; repete = cada chamada e feita 2 vezes com os mesmos valores (redesenho do FXR).
const fs = require('fs');
const raw = fs.readFileSync(process.argv[2], 'utf8');
const src = raw.replace(/var (s_\w+) = ([^;]+);/g, 'if (typeof globalThis.$1 === "undefined") globalThis.$1 = $2;');
const rows = fs.readFileSync(process.argv[3], 'utf8').trim().split('\n').map((l) => l.split(',').map(Number));
const N = Number(process.argv[5]), modo = process.argv[6], repete = process.argv[7] === 'repete';
const bars = []; const boxes = [];
const ser = (k) => (n) => { const j = bars.length - 1 - n; return j < 0 ? NaN : bars[j][k]; };
const ctx = { barIndex: 0, indicator() {}, color: {}, ta: { sma: () => NaN }, input: { int: (t, d) => d, bool: (t, d) => d }, plot() {},
  rectangle: { create: (a, b, c, d, o) => boxes.push({ t0: a, t1: c, o }) },
  time: ser(0), open: ser(1), high: ser(2), low: ser(3), close: ser(4) };
const fn = new Function(...Object.keys(ctx), src);
const corre = () => { ctx.barIndex = bars.length - 1; fn(...Object.values(ctx)); if (repete) fn(...Object.values(ctx)); };
const B = N * 60000;
if (modo === 'forma') {
  for (const [t, o, h, l, c] of rows) {
    const b = Math.floor(t / B) * B, u = bars[bars.length - 1];
    if (u && u[0] === b) { u[2] = Math.max(u[2], h); u[3] = Math.min(u[3], l); u[4] = c; } else bars.push([b, o, h, l, c]);
    corre();
  }
} else {
  const ag = [];
  for (const [t, o, h, l, c] of rows) {
    const b = Math.floor(t / B) * B, u = ag[ag.length - 1];
    if (u && u[0] === b) { u[2] = Math.max(u[2], h); u[3] = Math.min(u[3], l); u[4] = c; } else ag.push([b, o, h, l, c]);
  }
  for (const x of ag) { bars.push(x); corre(); }
}
const err = boxes.filter((b) => b.o.text && b.o.text.startsWith('ERRO'));
if (err.length) console.log(err[0].o.text);
const tr = boxes.filter((b) => b.o.text && /^(LONG|SHORT) /.test(b.o.text)).map((b) => ({ t: b.t0 / 1000, txt: b.o.text }));
fs.writeFileSync(process.argv[4], JSON.stringify(tr));
console.log('sinais', tr.length);
