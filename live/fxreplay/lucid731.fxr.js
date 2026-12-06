// #731 Lucid (Bottrading) para o FX Replay (FXR Script). Mesmas regras do lucid731.pine / backtest (sr/intra_ideas.py + mix_lab):
// G) Rutura Globex: range da noite 18:00->9:30 NY; 1.o fecho de 5m fora dele entre 9:30 e 11:00; stop no extremo do dia desde as
//    9:30 +-1 tick (salta se > 0.4 ATR); TP 5R.
// M) Rutura da manha: so nos dias sem fecho de 5m fora do range Globex ate as 11:00; 1.o fecho de 5m 11:00-14:00 fora do range
//    9:30-11:00; stop no extremo do dia (salta se > 0.4 ATR); sem TP.
// E) Eventos: dia do emprego -> 9:30 no sentido 8:30->9:30; FOMC -> 14:30 no sentido 14:00->14:30; stop 0.5 ATR; sem TP.
// R) Retoma: se a G do dia bateu no stop, 1.o fecho de 5m ate as 12:00 de novo fora do range Globex do mesmo lado; sem TP.
// Tudo sai as 15:55 NY (5 min antes do fecho nos dias curtos do CME). Max 1 trade aberta. ATR = media do true range de 14 sessoes.
// Usar em grafico de 1m ou 5m do NQ/US100 (noutros timeframes nao desenha). Desenha cada trade quando fecha: caixa cinzenta = SL,
// verde = TP, texto com perna, contratos, pontos e resultado em R.

indicator({ onMainPanel: true, format: 'inherit' });

const riscoUSD = input.float('Risco por trade (USD)', 200, { min: 10, max: 5000 });
const usdPonto = input.float('USD por ponto por contrato (MNQ 2, NQ 20)', 2, { min: 0.01, max: 100 });
const tick = input.float('Tick (NQ 0.25)', 0.25, { min: 0.0001, max: 10 });
const mostrarNaoCabe = input.bool('Mostrar trades que nao cabem no risco', true);

const ALVO_R = 5.0, TETO_ATR = 0.4;
const CEDO13 = '2019-01-21,2019-02-18,2019-05-27,2019-07-03,2019-07-04,2019-09-02,2019-11-28,2019-11-29,2019-12-24,2020-01-20,2020-02-17,2020-05-25,2020-07-03,2020-09-07,2020-11-26,2020-11-27,2020-12-24,2021-01-18,2021-02-15,2021-05-31,2021-07-05,2021-09-06,2021-11-25,2021-11-26,2022-01-17,2022-02-21,2022-05-30,2022-06-20,2022-07-04,2022-09-05,2022-11-24,2022-11-25,2023-01-16,2023-02-20,2023-05-29,2023-06-19,2023-07-03,2023-07-04,2023-09-04,2023-11-23,2023-11-24,2024-01-15,2024-02-19,2024-05-27,2024-06-19,2024-07-03,2024-07-04,2024-09-02,2024-11-28,2024-11-29,2024-12-24,2025-01-20,2025-02-17,2025-05-26,2025-06-19,2025-07-03,2025-07-04,2025-09-01,2025-11-27,2025-11-28,2025-12-24,2026-01-19,2026-02-16,2026-05-25,2026-06-19,2026-07-03,2026-09-07,2026-11-26,2026-11-27,2026-12-24,2027-01-18,2027-02-15,2027-05-31,2027-06-18,2027-07-05,2027-09-06,2027-11-25,2027-11-26,2028-01-17,2028-02-21,2028-05-29,2028-06-19,2028-07-03,2028-07-04,2028-09-04,2028-11-23,2028-11-24,2029-01-15,2029-02-19,2029-05-28,2029-06-19,2029-07-03,2029-07-04,2029-09-03,2029-11-22,2029-11-23,2029-12-24,2030-01-21,2030-02-18,2030-05-27,2030-06-19,2030-07-03,2030-07-04,2030-09-02,2030-11-28,2030-11-29,2030-12-24';
const CEDO0915 = '2021-04-02,2023-04-07,2026-04-03';
const NFP = '2019-02-01,2019-03-08,2019-04-05,2019-05-03,2019-06-07,2019-07-05,2019-08-02,2019-09-06,2019-10-04,2019-11-01,2019-12-06,2020-01-03,2020-02-07,2020-03-06,2020-04-03,2020-05-08,2020-06-05,2020-07-03,2020-08-07,2020-09-04,2020-10-02,2020-11-06,2020-12-04,2021-01-01,2021-02-05,2021-03-05,2021-04-02,2021-05-07,2021-06-04,2021-07-02,2021-08-06,2021-09-03,2021-10-08,2021-11-05,2021-12-03,2022-01-07,2022-02-04,2022-03-04,2022-04-01,2022-05-06,2022-06-03,2022-07-08,2022-08-05,2022-09-02,2022-10-07,2022-11-04,2022-12-02,2023-01-06,2023-02-03,2023-03-10,2023-04-07,2023-05-05,2023-06-02,2023-07-07,2023-08-04,2023-09-01,2023-10-06,2023-11-03,2023-12-08,2024-01-05,2024-02-02,2024-03-08,2024-04-05,2024-05-03,2024-06-07,2024-07-05,2024-08-02,2024-09-06,2024-10-04,2024-11-01,2024-12-06,2025-01-03,2025-02-07,2025-03-07,2025-04-04,2025-05-02,2025-06-06,2025-07-04,2025-08-01,2025-09-05,2025-10-03,2025-11-07,2025-12-05,2026-01-02,2026-02-06,2026-03-06,2026-04-03,2026-05-08,2026-06-05,2026-07-03,2026-08-07,2026-09-04,2026-10-02,2026-11-06,2026-12-04,2027-01-01,2027-02-05,2027-03-05,2027-04-02,2027-05-07,2027-06-04,2027-07-02,2027-08-06,2027-09-03,2027-10-08,2027-11-05,2027-12-03,2028-01-07';
const FOMC = '2019-01-30,2019-03-20,2019-05-01,2019-06-19,2019-07-31,2019-09-18,2019-10-30,2019-12-11,2020-01-29,2020-04-29,2020-06-10,2020-07-29,2020-09-16,2020-11-05,2020-12-16,2021-01-27,2021-03-17,2021-04-28,2021-06-16,2021-07-28,2021-09-22,2021-11-03,2021-12-15,2022-01-26,2022-03-16,2022-05-04,2022-06-15,2022-07-27,2022-09-21,2022-11-02,2022-12-14,2023-02-01,2023-03-22,2023-05-03,2023-06-14,2023-07-26,2023-09-20,2023-11-01,2023-12-13,2024-01-31,2024-03-20,2024-05-01,2024-06-12,2024-07-31,2024-09-18,2024-11-07,2024-12-18,2025-01-29,2025-03-19,2025-05-07,2025-06-18,2025-07-30,2025-09-17,2025-10-29,2025-12-10,2026-01-28,2026-03-18,2026-04-29,2026-06-17,2026-07-29,2026-09-16,2026-10-28,2026-12-09';
const NOMES = ['', 'Rutura Globex', 'Rutura da manha', 'Emprego/FOMC', 'Retoma Globex'];

// ---- hora de Nova Iorque (regras de horario de verao dos EUA desde 2007) ----
function domingoN(ano, mes, n) {            // n-esimo domingo do mes (mes 0-11), em ms UTC a meia-noite
  const d1 = Date.UTC(ano, mes, 1);
  const dow = new Date(d1).getUTCDay();
  return d1 + (((7 - dow) % 7) + 7 * (n - 1)) * 86400000;
}
function nyInfo(ms) {
  const ano = new Date(ms).getUTCFullYear();
  const ini = domingoN(ano, 2, 2) + 7 * 3600000;   // 2.o domingo de marco, 2:00 NY = 7:00 UTC
  const fim = domingoN(ano, 10, 1) + 6 * 3600000;  // 1.o domingo de novembro, 2:00 NY = 6:00 UTC
  const d = new Date(ms + (ms >= ini && ms < fim ? -4 : -5) * 3600000);
  const mm = d.getUTCMonth() + 1, dd = d.getUTCDate();
  return {
    mi: d.getUTCHours() * 60 + d.getUTCMinutes(),
    dia: d.getUTCFullYear() + '-' + (mm < 10 ? '0' : '') + mm + '-' + (dd < 10 ? '0' : '') + dd,
  };
}
function ms(t) { return t < 1e12 ? t * 1000 : t; }
const f1 = (x) => (Math.round(x * 10) / 10).toString();

// ---- estado (persiste entre velas) ----
var S = null;
if (S === null) {
  S = {
    trs: [], atr: NaN, sesH: NaN, sesL: NaN, cAnt: NaN, cUlt: NaN, gH: NaN, gL: NaN, o830: NaN, o1400: NaN,
    dH: NaN, dL: NaN, mH: NaN, mL: NaN, feitoG: false, feitoM: false, feitoR: false, manhaOK: true,
    vLado: 0, vStop: NaN, vT: NaN, parado: false,
    ld: 0, perna: 0, eT: NaN, eP: NaN, sl: NaN, tp: NaN, q: 0,
    pend: 0, pendPerna: 0, pendSl: NaN, pendQ: 0, pendTP: false,
    prevMi: 0, prevT: NaN, ultT: NaN,
  };
}

function desenha(t0, t1, ent, stp, alvo, ld, q, xP, p) {
  if (q < 1 && !mostrarNaoCabe) return;
  const slPts = Math.abs(ent - stp);
  const rr = ld * (xP - ent) / slPts;
  const txt = (ld === 1 ? 'LONG ' : 'SHORT ') + NOMES[p] + ' ' + ent.toFixed(2) + ' | ' +
    (q >= 1 ? q + ' contr. risco ' + Math.round(q * slPts * usdPonto) + ' USD' : 'nao cabe em ' + riscoUSD + ' USD') +
    ' | SL ' + f1(slPts) + ' pts' + (isNaN(alvo) ? ' sem TP (15:55)' : ' TP ' + f1(Math.abs(alvo - ent)) + ' pts RR 1:' + f1(Math.abs(alvo - ent) / slPts)) +
    ' | ' + (rr >= 0 ? '+' : '') + rr.toFixed(2) + 'R (' + (rr >= 0 ? '+' : '') + f1(ld * (xP - ent)) + ' pts)';
  rectangle.create(t0, Math.max(ent, stp), t1, Math.min(ent, stp), {
    color: 'rgba(120, 123, 134, 0.0)', fillColor: 'rgba(120, 123, 134, 0.45)', text: txt,
  });
  if (!isNaN(alvo)) {
    rectangle.create(t0, Math.max(ent, alvo), t1, Math.min(ent, alvo), {
      color: 'rgba(76, 175, 80, 0.0)', fillColor: 'rgba(76, 175, 80, 0.25)',
    });
  }
}

// Processa so velas FECHADAS: quando aparece uma vela nova, corre as regras na anterior (indice 1). Assim o replay/tempo real,
// em que a vela 0 ainda se esta a formar, decide igual ao backtest.
const t0 = ms(time(0));
let novaVela = t0 !== S.ultT;
S.ultT = t0;
const T = time(1), O = open(1), H = high(1), L = low(1), C = close(1);
const tMs = ms(T);
const barMin = Math.round((t0 - tMs) / 60000);
if (barMin === 1 || barMin === 5) S.passo = barMin;
const passo = S.passo || 0;

if (novaVela && !isNaN(tMs) && tMs !== S.prevT && (passo === 1 || passo === 5)) {
  const ny = nyInfo(tMs);
  const mi = ny.mi, miF = (mi + (passo || 1)) % 1440, hoje = ny.dia;
  const noite = mi >= 1080 || mi < 570;
  const nova = mi >= 1080 && (S.prevMi < 1080 || (!isNaN(S.prevT) && tMs - S.prevT > 3600000));
  if (nova && !isNaN(S.sesH)) {
    const tr = isNaN(S.cAnt) ? S.sesH - S.sesL : Math.max(S.sesH - S.sesL, Math.abs(S.sesH - S.cAnt), Math.abs(S.sesL - S.cAnt));
    S.trs.push(tr); if (S.trs.length > 14) S.trs.shift();
    S.atr = S.trs.length === 14 ? S.trs.reduce((a, b) => a + b, 0) / 14 : NaN;
    S.cAnt = S.cUlt;
  }
  if (nova || isNaN(S.sesH)) { S.sesH = H; S.sesL = L; } else { S.sesH = Math.max(S.sesH, H); S.sesL = Math.min(S.sesL, L); }
  S.cUlt = C;
  if (nova) { S.gH = H; S.gL = L; S.o830 = NaN; S.o1400 = NaN; }
  else if (noite && !isNaN(S.gH)) { S.gH = Math.max(S.gH, H); S.gL = Math.min(S.gL, L); }
  if (mi === 510) S.o830 = O;
  if (mi === 840) S.o1400 = O;
  const fecho = CEDO13.includes(hoje) ? 780 : CEDO0915.includes(hoje) ? 555 : 9999;
  const limSaida = Math.min(955, fecho - 5);

  // entrada pendente: abre na abertura desta vela
  if (S.pend !== 0) {
    if (S.pendPerna === 3) S.pendSl = O - S.pend * 0.5 * S.atr;
    const r0 = S.pend * (O - S.pendSl);
    if (r0 > 0) {
      S.ld = S.pend; S.perna = S.pendPerna; S.eT = tMs; S.eP = O; S.sl = S.pendSl;
      S.tp = S.pendTP ? O + S.pend * ALVO_R * r0 : NaN; S.q = S.pendQ;
    }
    S.pend = 0;
  }
  // saidas (stop primeiro)
  if (S.ld !== 0) {
    let xP = NaN;
    if ((S.ld === 1 && L <= S.sl) || (S.ld === -1 && H >= S.sl)) xP = (S.ld === 1 && O < S.sl) || (S.ld === -1 && O > S.sl) ? O : S.sl;
    else if (!isNaN(S.tp) && ((S.ld === 1 && H >= S.tp) || (S.ld === -1 && L <= S.tp))) xP = (S.ld === 1 && O > S.tp) || (S.ld === -1 && O < S.tp) ? O : S.tp;
    else if (miF >= limSaida || miF < 570) xP = C;
    if (!isNaN(xP)) { desenha(S.eT, tMs, S.eP, S.sl, S.tp, S.ld, S.q, xP, S.perna); S.ld = 0; }
  }
  // dia: reinicia as 9:30
  if (mi >= 570 && mi < 960 && S.prevMi < 570) {
    S.dH = H; S.dL = L; S.mH = H; S.mL = L; S.feitoG = false; S.feitoM = false; S.feitoR = false; S.manhaOK = true;
    S.vLado = 0; S.vStop = NaN; S.vT = NaN; S.parado = false;
  } else if (mi >= 570 && mi < 960) {
    S.dH = Math.max(S.dH, H); S.dL = Math.min(S.dL, L);
    if (mi < 660) { S.mH = Math.max(S.mH, H); S.mL = Math.min(S.mL, L); }
  }
  const fim5 = miF % 5 === 0;
  let sinal = 0, sPerna = 0, sStop = NaN, sTP = false;
  const temAtr = !isNaN(S.atr);
  // G) rutura Globex 9:30-11:00
  if (mi >= 570 && mi < 660 && fim5 && !isNaN(S.gH) && (C > S.gH || C < S.gL)) S.manhaOK = false;
  if (mi >= 570 && mi < 660 && fim5 && !isNaN(S.gH) && temAtr && !S.feitoG) {
    if (C > S.gH) {
      S.feitoG = true; const st = S.dL - tick;
      if (C - st <= TETO_ATR * S.atr) { S.vLado = 1; S.vStop = st; S.vT = tMs + (passo || 1) * 60000; sinal = 1; sPerna = 1; sStop = st; sTP = true; }
    } else if (C < S.gL) {
      S.feitoG = true; const st = S.dH + tick;
      if (st - C <= TETO_ATR * S.atr) { S.vLado = -1; S.vStop = st; S.vT = tMs + (passo || 1) * 60000; sinal = -1; sPerna = 1; sStop = st; sTP = true; }
    }
  }
  // M) rutura da manha 11:00-14:00
  if (sinal === 0 && mi >= 660 && mi < 840 && fim5 && S.manhaOK && !S.feitoM && temAtr && !isNaN(S.mH)) {
    if (C > S.mH) { S.feitoM = true; const st = S.dL - tick; if (C - st <= TETO_ATR * S.atr) { sinal = 1; sPerna = 2; sStop = st; } }
    else if (C < S.mL) { S.feitoM = true; const st = S.dH + tick; if (st - C <= TETO_ATR * S.atr) { sinal = -1; sPerna = 2; sStop = st; } }
  }
  // E) emprego (9:30) e FOMC (14:30)
  if (sinal === 0 && temAtr) {
    if (miF === 570 && NFP.includes(hoje) && !isNaN(S.o830) && C !== S.o830) {
      sinal = C > S.o830 ? 1 : -1; sPerna = 3; sStop = C - sinal * 0.5 * S.atr;
    } else if (miF === 870 && FOMC.includes(hoje) && !isNaN(S.o1400) && C !== S.o1400) {
      sinal = C > S.o1400 ? 1 : -1; sPerna = 3; sStop = C - sinal * 0.5 * S.atr;
    }
  }
  // R) retoma da G depois do stop, ate as 12:00
  if (S.vLado !== 0 && !S.feitoR && mi >= 570 && mi < 720 && !isNaN(S.vT) && tMs >= S.vT) {
    if (!S.parado) {
      if ((S.vLado === 1 && L <= S.vStop) || (S.vLado === -1 && H >= S.vStop)) S.parado = true;
    } else if (sinal === 0 && fim5 && temAtr) {
      if (S.vLado === 1 && C > S.gH) { S.feitoR = true; const st = S.dL - tick; if (C - st <= TETO_ATR * S.atr) { sinal = 1; sPerna = 4; sStop = st; } }
      else if (S.vLado === -1 && C < S.gL) { S.feitoR = true; const st = S.dH + tick; if (st - C <= TETO_ATR * S.atr) { sinal = -1; sPerna = 4; sStop = st; } }
    }
  }
  // carteira: so entra se nao houver trade aberta (entra na abertura da vela seguinte)
  if (sinal !== 0 && S.ld === 0 && S.pend === 0) {
    S.pend = sinal; S.pendPerna = sPerna; S.pendSl = sStop; S.pendTP = sTP;
    S.pendQ = Math.floor(riscoUSD / (Math.abs(C - sStop) * usdPonto));
  }
  S.prevMi = mi;
  S.prevT = tMs;
}
