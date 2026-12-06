// #745 Lucid (Bottrading) para o FX Replay (FXR Script) = #731 com TP 5R em TODAS as trades (pedido do Antonio 2026-12-06).
// Regras do backtest (sr/intra_ideas.py + mix_lab; o lucid731.pine ainda e a #731 sem TP nas pernas M/E/R):
// G) Rutura Globex: range da noite 18:00->9:30 NY; 1.o fecho de 5m fora dele entre 9:30 e 11:00; stop no extremo do dia desde as
//    9:30 +-1 tick (salta se > 0.4 ATR); TP 5R.
// M) Rutura da manha: so nos dias sem fecho de 5m fora do range Globex ate as 11:00; 1.o fecho de 5m 11:00-14:00 fora do range
//    9:30-11:00; stop no extremo do dia (salta se > 0.4 ATR); TP 5R.
// E) Eventos: dia do emprego -> 9:30 no sentido 8:30->9:30; FOMC -> 14:30 no sentido 14:00->14:30; stop 0.5 ATR; TP 5R.
// R) Retoma: se a G do dia bateu no stop, 1.o fecho de 5m ate as 12:00 de novo fora do range Globex do mesmo lado; TP 5R.
// Tudo sai as 15:55 NY (5 min antes do fecho nos dias curtos do CME). Max 1 trade aberta. ATR = media do true range de 14 sessoes.
// Usar em grafico de 1m ou 5m do NQ/US100 (noutros timeframes nao desenha). Desenha cada trade quando ABRE: caixa vermelha = SL,
// verde = TP, texto com perna, contratos, pontos e resultado em R.

indicator({ onMainPanel: true, format: 'inherit' });

const riscoUSD = input.int('Risco por trade (USD)', 200, { min: 10, max: 5000 });
const usdPonto = input.int('USD por ponto por contrato (MNQ 2, NQ 20)', 2, { min: 1, max: 100 });
const tick = 0.25;   // tick do NQ/MNQ
const mostrarNaoCabe = input.bool('Mostrar trades que nao cabem no risco', true);
const atrInicial = input.int('ATR inicial em pontos enquanto aquece (0 = esperar 14 dias)', 0, { min: 0, max: 5000 });
const avisos = input.bool('Aviso laranja antes do sinal (grafico de 1m)', true);
const mostrarEstado = input.bool('Mostrar estado (linhas da noite e caixa das 9:30)', true);

const ALVO_R = 5.0, TETO_ATR = 0.4;
// O FX Replay so carrega o historico que os calculos do ta. pedem. O ATR precisa de 14 sessoes: em 5m sao ~3 900 velas.
// Esta media longa (nao desenhada) serve so para obrigar o motor a carregar esse historico.
const historico = ta.sma(close, 4200);
const CEDO13 = '2019-01-21,2019-02-18,2019-05-27,2019-07-03,2019-07-04,2019-09-02,2019-11-28,2019-11-29,2019-12-24,2020-01-20,2020-02-17,2020-05-25,2020-07-03,2020-09-07,2020-11-26,2020-11-27,2020-12-24,2021-01-18,2021-02-15,2021-05-31,2021-07-05,2021-09-06,2021-11-25,2021-11-26,2022-01-17,2022-02-21,2022-05-30,2022-06-20,2022-07-04,2022-09-05,2022-11-24,2022-11-25,2023-01-16,2023-02-20,2023-05-29,2023-06-19,2023-07-03,2023-07-04,2023-09-04,2023-11-23,2023-11-24,2024-01-15,2024-02-19,2024-05-27,2024-06-19,2024-07-03,2024-07-04,2024-09-02,2024-11-28,2024-11-29,2024-12-24,2025-01-20,2025-02-17,2025-05-26,2025-06-19,2025-07-03,2025-07-04,2025-09-01,2025-11-27,2025-11-28,2025-12-24,2026-01-19,2026-02-16,2026-05-25,2026-06-19,2026-07-03,2026-09-07,2026-11-26,2026-11-27,2026-12-24,2027-01-18,2027-02-15,2027-05-31,2027-06-18,2027-07-05,2027-09-06,2027-11-25,2027-11-26,2028-01-17,2028-02-21,2028-05-29,2028-06-19,2028-07-03,2028-07-04,2028-09-04,2028-11-23,2028-11-24,2029-01-15,2029-02-19,2029-05-28,2029-06-19,2029-07-03,2029-07-04,2029-09-03,2029-11-22,2029-11-23,2029-12-24,2030-01-21,2030-02-18,2030-05-27,2030-06-19,2030-07-03,2030-07-04,2030-09-02,2030-11-28,2030-11-29,2030-12-24';
const CEDO0915 = '2021-04-02,2023-04-07,2026-04-03';
const NFP = '2019-02-01,2019-03-08,2019-04-05,2019-05-03,2019-06-07,2019-07-05,2019-08-02,2019-09-06,2019-10-04,2019-11-01,2019-12-06,2020-01-03,2020-02-07,2020-03-06,2020-04-03,2020-05-08,2020-06-05,2020-07-03,2020-08-07,2020-09-04,2020-10-02,2020-11-06,2020-12-04,2021-01-01,2021-02-05,2021-03-05,2021-04-02,2021-05-07,2021-06-04,2021-07-02,2021-08-06,2021-09-03,2021-10-08,2021-11-05,2021-12-03,2022-01-07,2022-02-04,2022-03-04,2022-04-01,2022-05-06,2022-06-03,2022-07-08,2022-08-05,2022-09-02,2022-10-07,2022-11-04,2022-12-02,2023-01-06,2023-02-03,2023-03-10,2023-04-07,2023-05-05,2023-06-02,2023-07-07,2023-08-04,2023-09-01,2023-10-06,2023-11-03,2023-12-08,2024-01-05,2024-02-02,2024-03-08,2024-04-05,2024-05-03,2024-06-07,2024-07-05,2024-08-02,2024-09-06,2024-10-04,2024-11-01,2024-12-06,2025-01-03,2025-02-07,2025-03-07,2025-04-04,2025-05-02,2025-06-06,2025-07-04,2025-08-01,2025-09-05,2025-10-03,2025-11-07,2025-12-05,2026-01-02,2026-02-06,2026-03-06,2026-04-03,2026-05-08,2026-06-05,2026-07-03,2026-08-07,2026-09-04,2026-10-02,2026-11-06,2026-12-04,2027-01-01,2027-02-05,2027-03-05,2027-04-02,2027-05-07,2027-06-04,2027-07-02,2027-08-06,2027-09-03,2027-10-08,2027-11-05,2027-12-03,2028-01-07';
const FOMC = '2019-01-30,2019-03-20,2019-05-01,2019-06-19,2019-07-31,2019-09-18,2019-10-30,2019-12-11,2020-01-29,2020-04-29,2020-06-10,2020-07-29,2020-09-16,2020-11-05,2020-12-16,2021-01-27,2021-03-17,2021-04-28,2021-06-16,2021-07-28,2021-09-22,2021-11-03,2021-12-15,2022-01-26,2022-03-16,2022-05-04,2022-06-15,2022-07-27,2022-09-21,2022-11-02,2022-12-14,2023-02-01,2023-03-22,2023-05-03,2023-06-14,2023-07-26,2023-09-20,2023-11-01,2023-12-13,2024-01-31,2024-03-20,2024-05-01,2024-06-12,2024-07-31,2024-09-18,2024-11-07,2024-12-18,2025-01-29,2025-03-19,2025-05-07,2025-06-18,2025-07-30,2025-09-17,2025-10-29,2025-12-10,2026-01-28,2026-03-18,2026-04-29,2026-06-17,2026-07-29,2026-09-16,2026-10-28,2026-12-09';
const NOMES = ['', 'Rutura Globex', 'Rutura da manha', 'Emprego/FOMC', 'Retoma Globex'];

// ---- hora de Nova Iorque (regras de horario de verao dos EUA desde 2007) ----
const civil = (dias) => {           // dias desde 1970-01-01 -> [ano, mes 1-12, dia] (algoritmo de H. Hinnant, sem Date)
  const z = dias + 719468, era = Math.floor(z / 146097), doe = z - era * 146097;
  const yoe = Math.floor((doe - Math.floor(doe / 1460) + Math.floor(doe / 36524) - Math.floor(doe / 146096)) / 365);
  const doy = doe - (365 * yoe + Math.floor(yoe / 4) - Math.floor(yoe / 100)), mp = Math.floor((5 * doy + 2) / 153);
  const d = doy - Math.floor((153 * mp + 2) / 5) + 1, m = mp < 10 ? mp + 3 : mp - 9;
  return [yoe + era * 400 + (m <= 2 ? 1 : 0), m, d];
};
const diasDe = (ano, mes, dia) => {   // inverso do civil
  const y = mes <= 2 ? ano - 1 : ano, era = Math.floor(y / 400), yoe = y - era * 400;
  const doy = Math.floor((153 * (mes > 2 ? mes - 3 : mes + 9) + 2) / 5) + dia - 1;
  return era * 146097 + yoe * 365 + Math.floor(yoe / 4) - Math.floor(yoe / 100) + doy - 719468;
};
const domingoN = (ano, mes, n) => {   // n-esimo domingo do mes (1-12), em dias desde 1970
  const d1 = diasDe(ano, mes, 1), dow = (d1 + 4) % 7;   // 1970-01-01 foi quinta (4)
  return d1 + ((7 - dow) % 7) + 7 * (n - 1);
};
const nyInfo = (msUTC) => {
  const ano = civil(Math.floor(msUTC / 86400000))[0];
  const ini = domingoN(ano, 3, 2) * 86400000 + 7 * 3600000;    // 2.o domingo de marco, 2:00 NY
  const fim = domingoN(ano, 11, 1) * 86400000 + 6 * 3600000;   // 1.o domingo de novembro, 2:00 NY
  const loc = msUTC + (msUTC >= ini && msUTC < fim ? -4 : -5) * 3600000;
  const dias = Math.floor(loc / 86400000), mi = Math.floor((loc - dias * 86400000) / 60000);
  const c = civil(dias);
  return { mi: mi, dia: c[0] + '-' + (c[1] < 10 ? '0' : '') + c[1] + '-' + (c[2] < 10 ? '0' : '') + c[2] };
};
const ms = (t) => (t < 1e12 ? t * 1000 : t);
const f1 = (x) => (Math.round(x * 10) / 10).toString();

// ---- estado (persiste entre velas): uma variavel `var` simples por campo (o FXR guarda numeros, texto e listas) ----
var s_trs = [0].slice(1); var s_atr = NaN; var s_sesH = NaN; var s_sesL = NaN; var s_cAnt = NaN; var s_cUlt = NaN;
var s_gH = NaN; var s_gL = NaN; var s_o830 = NaN; var s_o1400 = NaN; var s_dH = NaN; var s_dL = NaN;
var s_mH = NaN; var s_mL = NaN; var s_feitoG = false; var s_feitoM = false; var s_feitoR = false; var s_manhaOK = true;
var s_vLado = 0; var s_vStop = NaN; var s_vT = NaN; var s_parado = false; var s_ld = 0; var s_perna = 0;
var s_eT = NaN; var s_eP = NaN; var s_sl = NaN; var s_tp = NaN; var s_q = 0; var s_pend = 0;
var s_pendPerna = 0; var s_pendSl = NaN; var s_pendQ = 0; var s_pendTP = false; var s_prevMi = 0; var s_prevT = NaN;
var s_ultT = NaN; var s_tick = false; var s_passo = 0;
var s_erro = ''; var s_sliceT = NaN; var s_lE = NaN; var s_lSL = NaN; var s_lTP = NaN;
const nada = (x) => x === null || x === undefined || (typeof x === 'number' && isNaN(x));   // NaN guardado pode voltar como null

// Desenho: no sinal, caixa vermelha (SL) e verde (TP) na vela de entrada com o texto da trade + linhas de entrada/SL/TP que seguem
// vela a vela; quando fecha, as caixas inteiras (entrada ate a saida) e uma caixa com contorno com o resultado.
const desenhaEntrada = (t0, tFim, ent, stp, alvo, ld, q, p) => {
  if (q < 1 && !mostrarNaoCabe) return;
  const slPts = Math.abs(ent - stp);
  const txt = (ld === 1 ? 'LONG ' : 'SHORT ') + NOMES[p] + ' ' + ent.toFixed(2) + ' | ' +
    (q >= 1 ? q + ' contr. risco ' + Math.round(q * slPts * usdPonto) + ' USD' : 'nao cabe em ' + riscoUSD + ' USD') +
    ' | SL ' + f1(slPts) + ' pts' + (nada(alvo) ? ' | sem TP (sai 15:55)' : ' | TP ' + f1(Math.abs(alvo - ent)) + ' pts RR 1:' + f1(Math.abs(alvo - ent) / slPts));
  rectangle.create(t0, Math.max(ent, stp), tFim, Math.min(ent, stp), {
    color: '#f23645', fillColor: 'rgba(242, 54, 69, 0.25)', text: txt,
  });
  if (!nada(alvo)) {
    rectangle.create(t0, Math.max(ent, alvo), tFim, Math.min(ent, alvo), {
      color: '#089981', fillColor: 'rgba(8, 153, 129, 0.25)',
    });
  }
};
// Caixa da posicao a crescer: o FX Replay nao desenha caixas a frente da ultima vela, por isso a posicao e pintada em fatias de 5 min
// (da entrada ate a vela atual), vermelha entre a entrada e o SL e verde entre a entrada e o TP.
const fatia = (t0, t1, ent, stp, alvo, q) => {
  if (q < 1 && !mostrarNaoCabe) return;
  if (!(t1 > t0)) return;
  rectangle.create(t0, Math.max(ent, stp), t1, Math.min(ent, stp), { color: 'rgba(242, 54, 69, 0)', fillColor: 'rgba(242, 54, 69, 0.25)' });
  if (!nada(alvo)) rectangle.create(t0, Math.max(ent, alvo), t1, Math.min(ent, alvo), { color: 'rgba(8, 153, 129, 0)', fillColor: 'rgba(8, 153, 129, 0.25)' });
};
const desenhaSaida = (t0, t1, ent, stp, alvo, ld, q, xP) => {
  if (q < 1 && !mostrarNaoCabe) return;
  const rr = ld * (xP - ent) / Math.abs(ent - stp);
  rectangle.create(t0, Math.max(ent, xP), t1, Math.min(ent, xP), {
    color: rr >= 0 ? '#089981' : '#f23645', fillColor: 'rgba(0, 0, 0, 0)',
    text: 'Resultado ' + (rr >= 0 ? '+' : '') + rr.toFixed(2) + 'R (' + (rr >= 0 ? '+' : '') + f1(ld * (xP - ent)) + ' pts)',
  });
};

if (barIndex >= 2) try {
// Que vela processar: se o FX Replay chama o script varias vezes na mesma vela (a vela 0 ainda se esta a formar), as regras correm
// na vela anterior (indice 1) quando aparece uma nova; se chama uma vez por vela (vela 0 ja fechada, como no replay vela a vela e no
// historico), correm logo na vela 0. Assim o sinal aparece no fecho da vela de 5m que dispara, a tempo de entrar na abertura seguinte.
const t0 = ms(time(0));
if (t0 === s_ultT) s_tick = true;
let novaVela = t0 !== s_ultT;
s_ultT = t0;
const kv = s_tick ? 1 : 0;
const T = time(kv), O = open(kv), H = high(kv), L = low(kv), C = close(kv);
const tMs = ms(T);
const barMin = Math.round((tMs - ms(time(kv + 1))) / 60000);
if (barMin === 1 || barMin === 5) s_passo = barMin;
const passo = s_passo || 0;

if (novaVela && !nada(tMs) && tMs !== s_prevT && (passo === 1 || passo === 5)) {
  const ny = nyInfo(tMs);
  const mi = ny.mi, miF = (mi + (passo || 1)) % 1440, hoje = ny.dia;
  const noite = mi >= 1080 || mi < 570;
  const nova = mi >= 1080 && (s_prevMi < 1080 || (!nada(s_prevT) && tMs - s_prevT > 3600000));
  if (nova && !nada(s_sesH)) {
    const tr = nada(s_cAnt) ? s_sesH - s_sesL : Math.max(s_sesH - s_sesL, Math.abs(s_sesH - s_cAnt), Math.abs(s_sesL - s_cAnt));
    s_trs.push(tr); if (s_trs.length > 14) s_trs.shift();
    s_atr = s_trs.length === 14 ? s_trs.reduce((a, b) => a + b, 0) / 14 : NaN;
    s_cAnt = s_cUlt;
  }
  if (nada(s_atr) && atrInicial > 0) s_atr = atrInicial;   // so enquanto o ATR real ainda nao tem 14 dias
  if (nova || nada(s_sesH)) { s_sesH = H; s_sesL = L; } else { s_sesH = Math.max(s_sesH, H); s_sesL = Math.min(s_sesL, L); }
  s_cUlt = C;
  if (nova) { s_gH = H; s_gL = L; s_o830 = NaN; s_o1400 = NaN; }
  else if (noite && !nada(s_gH)) { s_gH = Math.max(s_gH, H); s_gL = Math.min(s_gL, L); }
  if (mi === 510) s_o830 = O;
  if (mi === 840) s_o1400 = O;
  const fecho = CEDO13.includes(hoje) ? 780 : CEDO0915.includes(hoje) ? 555 : 9999;
  const limSaida = Math.min(955, fecho - 5);

  // entrada pendente: abre na abertura desta vela
  if (s_pend !== 0) {
    if (s_pendPerna === 3) s_pendSl = O - s_pend * 0.5 * s_atr;
    const r0 = s_pend * (O - s_pendSl);
    if (r0 > 0) {
      s_ld = s_pend; s_perna = s_pendPerna; s_eT = tMs; s_eP = O; s_sl = s_pendSl;
      s_tp = s_pendTP ? O + s_pend * ALVO_R * r0 : NaN; s_q = s_pendQ;
      s_lE = s_eP; s_lSL = s_sl; s_lTP = s_tp;   // linhas da trade aberta (precos reais)
      s_sliceT = tMs;
    }
    else { s_lE = NaN; s_lSL = NaN; s_lTP = NaN; }
    s_pend = 0;
  }
  // saidas (stop primeiro)
  if (s_ld !== 0) {
    let xP = NaN;
    if ((s_ld === 1 && L <= s_sl) || (s_ld === -1 && H >= s_sl)) xP = (s_ld === 1 && O < s_sl) || (s_ld === -1 && O > s_sl) ? O : s_sl;
    else if (!nada(s_tp) && ((s_ld === 1 && H >= s_tp) || (s_ld === -1 && L <= s_tp))) xP = (s_ld === 1 && O > s_tp) || (s_ld === -1 && O < s_tp) ? O : s_tp;
    else if (miF >= limSaida || miF < 570) xP = C;
    const tFimVela = tMs + passo * 60000;
    if (!nada(xP)) {
      fatia(s_sliceT, tFimVela, s_eP, s_sl, s_tp, s_q);
      desenhaSaida(s_eT, tFimVela, s_eP, s_sl, s_tp, s_ld, s_q, xP); s_ld = 0; s_lE = NaN; s_lSL = NaN; s_lTP = NaN;
    } else if (miF % 5 === 0) {   // fecho de cada bloco de 5 min: pinta a posicao ate aqui
      fatia(s_sliceT, tFimVela, s_eP, s_sl, s_tp, s_q); s_sliceT = tFimVela;
    }
  }
  // dia: reinicia as 9:30
  if (mi >= 570 && mi < 960 && s_prevMi < 570) {
    s_dH = H; s_dL = L; s_mH = H; s_mL = L; s_feitoG = false; s_feitoM = false; s_feitoR = false; s_manhaOK = true;
    s_vLado = 0; s_vStop = NaN; s_vT = NaN; s_parado = false;
  } else if (mi >= 570 && mi < 960) {
    s_dH = Math.max(s_dH, H); s_dL = Math.min(s_dL, L);
    if (mi < 660) { s_mH = Math.max(s_mH, H); s_mL = Math.min(s_mL, L); }
  }
  if (mostrarEstado && mi === 570) {
    rectangle.create(tMs, H, tMs + 30 * 60000, L, {
      color: '#2196f3', fillColor: 'rgba(33,150,243,0.10)',
      text: '#731 ' + hoje + ' | vela ' + passo + 'm | velas carregadas ' + barIndex + ' | ATR ' + (s_trs.length < 14 ? (atrInicial > 0 ? atrInicial + ' (inicial, ' : 'a aquecer (') + s_trs.length + '/14 dias)' : Math.round(s_atr)) +
        ' | noite ' + (nada(s_gH) ? '-' : s_gL + '-' + s_gH) + (s_ld !== 0 ? ' | trade aberta' : ''),
    });
  }
  const fim5 = miF % 5 === 0;
  let sinal = 0, sPerna = 0, sStop = NaN, sTP = false;
  const temAtr = !nada(s_atr);
  // G) rutura Globex 9:30-11:00
  if (mi >= 570 && mi < 660 && fim5 && !nada(s_gH) && (C > s_gH || C < s_gL)) s_manhaOK = false;
  if (mi >= 570 && mi < 660 && fim5 && !nada(s_gH) && temAtr && !s_feitoG) {
    if (C > s_gH) {
      s_feitoG = true; const st = s_dL - tick;
      if (C - st <= TETO_ATR * s_atr) { s_vLado = 1; s_vStop = st; s_vT = tMs + (passo || 1) * 60000; sinal = 1; sPerna = 1; sStop = st; sTP = true; }
    } else if (C < s_gL) {
      s_feitoG = true; const st = s_dH + tick;
      if (st - C <= TETO_ATR * s_atr) { s_vLado = -1; s_vStop = st; s_vT = tMs + (passo || 1) * 60000; sinal = -1; sPerna = 1; sStop = st; sTP = true; }
    }
  }
  // M) rutura da manha 11:00-14:00
  if (sinal === 0 && mi >= 660 && mi < 840 && fim5 && s_manhaOK && !s_feitoM && temAtr && !nada(s_mH)) {
    if (C > s_mH) { s_feitoM = true; const st = s_dL - tick; if (C - st <= TETO_ATR * s_atr) { sinal = 1; sPerna = 2; sStop = st; } }
    else if (C < s_mL) { s_feitoM = true; const st = s_dH + tick; if (st - C <= TETO_ATR * s_atr) { sinal = -1; sPerna = 2; sStop = st; } }
  }
  // E) emprego (9:30) e FOMC (14:30)
  if (sinal === 0 && temAtr) {
    if (miF === 570 && NFP.includes(hoje) && !nada(s_o830) && C !== s_o830) {
      sinal = C > s_o830 ? 1 : -1; sPerna = 3; sStop = C - sinal * 0.5 * s_atr;
    } else if (miF === 870 && FOMC.includes(hoje) && !nada(s_o1400) && C !== s_o1400) {
      sinal = C > s_o1400 ? 1 : -1; sPerna = 3; sStop = C - sinal * 0.5 * s_atr;
    }
  }
  // R) retoma da G depois do stop, ate as 12:00
  if (s_vLado !== 0 && !s_feitoR && mi >= 570 && mi < 720 && !nada(s_vT) && tMs >= s_vT) {
    if (!s_parado) {
      if ((s_vLado === 1 && L <= s_vStop) || (s_vLado === -1 && H >= s_vStop)) s_parado = true;
    } else if (sinal === 0 && fim5 && temAtr) {
      if (s_vLado === 1 && C > s_gH) { s_feitoR = true; const st = s_dL - tick; if (C - st <= TETO_ATR * s_atr) { sinal = 1; sPerna = 4; sStop = st; } }
      else if (s_vLado === -1 && C < s_gL) { s_feitoR = true; const st = s_dH + tick; if (st - C <= TETO_ATR * s_atr) { sinal = -1; sPerna = 4; sStop = st; } }
    }
  }
  // #745 (pedido do Antonio): todas as trades tem TP 5R (a rutura da manha, os eventos e a retoma tambem); continua a sair as 15:55
  if (sinal !== 0) sTP = true;
  // AVISO antes do sinal (grafico de 1m): a vela de 5m ainda nao fechou mas o preco ja esta fora do nivel -> mostra a trade que abre
  // se a vela de 5m fechar assim (entrada ~ preco atual, SL no extremo do dia, TP 5R).
  if (avisos && sinal === 0 && !fim5 && s_ld === 0 && s_pend === 0 && temAtr && mi >= 570 && mi < 840) {
    let aL = 0, aNome = '';
    if (mi < 660 && !s_feitoG && !nada(s_gH) && (C > s_gH || C < s_gL)) { aL = C > s_gH ? 1 : -1; aNome = 'Rutura Globex'; }
    else if (mi >= 660 && s_manhaOK && !s_feitoM && !nada(s_mH) && (C > s_mH || C < s_mL)) { aL = C > s_mH ? 1 : -1; aNome = 'Rutura da manha'; }
    else if (mi < 720 && s_parado && !s_feitoR && s_vLado !== 0 && ((s_vLado === 1 && C > s_gH) || (s_vLado === -1 && C < s_gL))) { aL = s_vLado; aNome = 'Retoma Globex'; }
    if (aL !== 0) {
      const st = aL === 1 ? s_dL - tick : s_dH + tick, risco = Math.abs(C - st);
      if (risco <= TETO_ATR * s_atr) {
        const fimBloco = tMs + passo * 60000;
        rectangle.create(tMs, aL === 1 ? C + 0.15 * risco : C - 0.15 * risco, fimBloco, C, {
          color: '#ff9800', fillColor: 'rgba(255, 152, 0, 0.35)',
          text: 'ATENCAO: ' + (aL === 1 ? 'LONG ' : 'SHORT ') + aNome + ' se a vela de 5m fechar assim | entrada ~' + C.toFixed(2) +
            ' | SL ' + st.toFixed(2) + ' (' + f1(risco) + ' pts) | TP ' + (C + aL * ALVO_R * risco).toFixed(2),
        });
      }
    }
  }
  if (avisos && sinal === 0 && temAtr && ((mi === 565 && NFP.includes(hoje)) || (mi === 865 && FOMC.includes(hoje)))) {
    rectangle.create(tMs, H, tMs + 5 * 60000, L, {
      color: '#ff9800', fillColor: 'rgba(255, 152, 0, 0.35)',
      text: 'ATENCAO: ' + (mi === 565 ? 'dia do emprego: as 9:30' : 'dia de FOMC: as 14:30') + ' entra no sentido do movimento desde ' +
        (mi === 565 ? 'as 8:30' : 'as 14:00') + ' | SL 0.5 ATR = ' + f1(0.5 * s_atr) + ' pts | TP 5R',
    });
  }
  // carteira: so entra se nao houver trade aberta (entra na abertura da vela seguinte)
  if (sinal !== 0 && s_ld === 0 && s_pend === 0) {
    s_pend = sinal; s_pendPerna = sPerna; s_pendSl = sStop; s_pendTP = sTP;
    s_pendQ = Math.floor(riscoUSD / (Math.abs(C - sStop) * usdPonto));
    // desenha ja a posicao: a entrada e a abertura da vela seguinte (se ja comecou, open(0); se nao, o fecho desta, ~ o mesmo preco)
    const ent = s_tick ? open(0) : C, tE = tMs + passo * 60000;
    const stp = sPerna === 3 ? ent - sinal * 0.5 * s_atr : sStop;
    if (sinal * (ent - stp) > 0) {
      const miE = (mi + passo) % 1440;
      const alvo = sTP ? ent + sinal * ALVO_R * Math.abs(ent - stp) : NaN;
      desenhaEntrada(tMs, tE, ent, stp, alvo, sinal, s_pendQ, sPerna);
      s_lE = ent; s_lSL = stp; s_lTP = alvo;
    }
  }
  s_prevMi = mi;
  s_prevT = tMs;
}
} catch (e) {
  if (s_erro === '') {
    s_erro = String(e && e.message ? e.message : e);
    rectangle.create(time(0), high(0), time(0), low(0), { color: '#ff0000', fillColor: 'rgba(255,0,0,0.3)', text: 'ERRO #731: ' + s_erro });
  }
}

// Linhas do range da noite (Globex) - mostram que o script esta a correr.
if (mostrarEstado) {
  plot(nada(s_gH) ? NaN : s_gH, { title: 'Maximo da noite', color: color.blue });
  plot(nada(s_gL) ? NaN : s_gL, { title: 'Minimo da noite', color: color.orange });
}

// Linhas da trade aberta (desde o sinal ate a saida): entrada a cinzento, stop a vermelho, take profit a verde. Sao series (plot), por
// isso aparecem vela a vela no replay, ao contrario das caixas que o FX Replay nao desenha a frente da ultima vela.
plot(nada(s_lE) ? NaN : s_lE, { title: 'Entrada', color: '#787b86' });
plot(nada(s_lSL) ? NaN : s_lSL, { title: 'Stop loss', color: '#f23645' });
plot(nada(s_lTP) ? NaN : s_lTP, { title: 'Take profit', color: '#089981' });
