// Teste minimo da API do FX Replay (para descobrir o que faz falhar o #731).
indicator({ onMainPanel: true, format: 'inherit' });

const passo = input.int('Teste (1 a 4)', 1, { min: 1, max: 4 });

var contador = 0;
contador = contador + 1;

if (passo >= 1 && barIndex % 200 === 0) {
  rectangle.create(time(10), high(0), time(0), low(0), { color: '#2196f3', fillColor: 'rgba(33,150,243,0.2)', text: 'T1 ok n=' + contador });
}
if (passo >= 2 && barIndex % 200 === 100 && barIndex > 5) {
  const t1 = time(1), o1 = open(1);
  rectangle.create(time(5), high(1), time(0), low(1), { color: '#ff9800', fillColor: 'rgba(255,152,0,0.2)', text: 'T2 time(1)=' + t1 + ' open(1)=' + o1 });
}
var lista = [0].slice(1);
var x = NaN;
if (passo >= 3) {
  lista.push(close(0));
  if (lista.length > 14) lista.shift();
  x = lista.reduce((a, b) => a + b, 0) / lista.length;
  if (barIndex % 200 === 50) {
    rectangle.create(time(5), high(0), time(0), low(0), { color: '#4caf50', fillColor: 'rgba(76,175,80,0.2)', text: 'T3 media=' + Math.round(x) + ' n=' + lista.length });
  }
}
const f = (a) => a * 2;
if (passo >= 4 && barIndex > 5) {
  try {
    const s = '2026-12-04,2026-12-09';
    if (barIndex % 200 === 150) {
      rectangle.create(time(5), high(0), time(0), low(0), { text: 'T4 ' + f(2) + ' ' + s.includes('2026-12-04') });
    }
  } catch (e) {
    rectangle.create(time(5), high(0), time(0), low(0), { text: 'ERRO ' + e });
  }
}
