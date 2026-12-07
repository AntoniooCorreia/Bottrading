// #790 (Bottrading) para o FX Replay (FXR Script). Carteira para prop firm (pedido do Antonio, 2026-12-07); a mesma que corre na
// demo #D7. Regras do backtest (sr/intra_ideas.py, mix_lab; live/nas_live.py CARTEIRAS["731"]):
// G) Rutura Globex: range da noite 18:00 -> 9:30 NY; 1.o fecho de 5m fora dele entre 9:30 e 11:00; stop no extremo do dia desde as 9:30.
// M) Rutura da manha: dias sem fecho de 5m fora do range Globex ate as 11:00; 1.o fecho de 5m 11:00-14:00 fora do range 9:30-11:00.
// E) Emprego (9:30, sentido 8:30->9:30) e FOMC (14:30, sentido 14:00->14:30); stop 0.5 ATR.
// R) Retoma: se a G do dia bateu no stop, 1.o fecho de 5m ate as 12:00 de novo fora do range Globex do mesmo lado.
//    (G, M e R saltam se o stop > 0.4 ATR.) Nas 4: METADE fecha no DOL = a 1.a liquidez por tomar a >= 1R (maximo/minimo da sessao cash
//    de ontem, dos ultimos 3 dias, da semana passada ou do mes passado); depois o stop do resto passa para a entrada; resto TP 5R.
//    Sem DOL a >= 1R nao ha trade.
// S) Range de segunda: terca a quinta, 1.o fecho de 5m (9:30-15:00) fora do range cash de segunda; stop no extremo do dia;
//    TP = nivel + altura do range de segunda. 1 por semana.
// Todas: stop <= 100 pts (200 USD = 1 MNQ na Lucid 50K), decidido no preco de entrada; sai as 15:55 NY; no maximo 1 trade aberta.
// Grafico limpo: so as posicoes (vermelho = SL, verde = TP1 no DOL, verde claro = TP2) e o resultado.

indicator({ onMainPanel: true, format: 'inherit' });

const riscoUSD = input.int('Risco por trade (USD)', 200, { min: 10, max: 5000 });
const usdPonto = input.int('USD por ponto por contrato (MNQ 2, NQ 20)', 2, { min: 1, max: 100 });
const maxPts = input.int('Stop maximo em pontos (Lucid 50K: 100)', 100, { min: 10, max: 1000 });
const atrInicial = input.int('ATR inicial em pontos enquanto aquece (0 = sem filtro de ATR ate aquecer)', 0, { min: 0, max: 5000 });
const replayIni = input.int('Timeframe do replay em minutos (1 = velas de 1m a formar)', 1, { min: 1, max: 5 });
const tick = 0.25;
const ALVO_R = 5.0, TETO_ATR = 0.4, MIN_RISCO = 4.4;   // o motor ignora stops < 4x o custo (1.1 pts)
const historico = ta.sma(close, 4200);   // obriga o FX Replay a carregar historico (ATR e niveis de dias anteriores)
const CEDO13 = '2019-01-21,2019-02-18,2019-05-27,2019-07-03,2019-07-04,2019-09-02,2019-11-28,2019-11-29,2019-12-24,2020-01-20,2020-02-17,2020-05-25,2020-07-03,2020-09-07,2020-11-26,2020-11-27,2020-12-24,2021-01-18,2021-02-15,2021-05-31,2021-07-05,2021-09-06,2021-11-25,2021-11-26,2022-01-17,2022-02-21,2022-05-30,2022-06-20,2022-07-04,2022-09-05,2022-11-24,2022-11-25,2023-01-16,2023-02-20,2023-05-29,2023-06-19,2023-07-03,2023-07-04,2023-09-04,2023-11-23,2023-11-24,2024-01-15,2024-02-19,2024-05-27,2024-06-19,2024-07-03,2024-07-04,2024-09-02,2024-11-28,2024-11-29,2024-12-24,2025-01-20,2025-02-17,2025-05-26,2025-06-19,2025-07-03,2025-07-04,2025-09-01,2025-11-27,2025-11-28,2025-12-24,2026-01-19,2026-02-16,2026-05-25,2026-06-19,2026-07-03,2026-09-07,2026-11-26,2026-11-27,2026-12-24,2027-01-18,2027-02-15,2027-05-31,2027-06-18,2027-07-05,2027-09-06,2027-11-25,2027-11-26,2028-01-17,2028-02-21,2028-05-29,2028-06-19,2028-07-03,2028-07-04,2028-09-04,2028-11-23,2028-11-24,2029-01-15,2029-02-19,2029-05-28,2029-06-19,2029-07-03,2029-07-04,2029-09-03,2029-11-22,2029-11-23,2029-12-24,2030-01-21,2030-02-18,2030-05-27,2030-06-19,2030-07-03,2030-07-04,2030-09-02,2030-11-28,2030-11-29,2030-12-24';
const CEDO0915 = '2021-04-02,2023-04-07,2026-04-03';
const NFP = '2019-02-01,2019-03-08,2019-04-05,2019-05-03,2019-06-07,2019-07-05,2019-08-02,2019-09-06,2019-10-04,2019-11-01,2019-12-06,2020-01-03,2020-02-07,2020-03-06,2020-04-03,2020-05-08,2020-06-05,2020-07-03,2020-08-07,2020-09-04,2020-10-02,2020-11-06,2020-12-04,2021-01-01,2021-02-05,2021-03-05,2021-04-02,2021-05-07,2021-06-04,2021-07-02,2021-08-06,2021-09-03,2021-10-08,2021-11-05,2021-12-03,2022-01-07,2022-02-04,2022-03-04,2022-04-01,2022-05-06,2022-06-03,2022-07-08,2022-08-05,2022-09-02,2022-10-07,2022-11-04,2022-12-02,2023-01-06,2023-02-03,2023-03-10,2023-04-07,2023-05-05,2023-06-02,2023-07-07,2023-08-04,2023-09-01,2023-10-06,2023-11-03,2023-12-08,2024-01-05,2024-02-02,2024-03-08,2024-04-05,2024-05-03,2024-06-07,2024-07-05,2024-08-02,2024-09-06,2024-10-04,2024-11-01,2024-12-06,2025-01-03,2025-02-07,2025-03-07,2025-04-04,2025-05-02,2025-06-06,2025-07-04,2025-08-01,2025-09-05,2025-10-03,2025-11-07,2025-12-05,2026-01-02,2026-02-06,2026-03-06,2026-04-03,2026-05-08,2026-06-05,2026-07-03,2026-08-07,2026-09-04,2026-10-02,2026-11-06,2026-12-04,2027-01-01,2027-02-05,2027-03-05,2027-04-02,2027-05-07,2027-06-04,2027-07-02,2027-08-06,2027-09-03,2027-10-08,2027-11-05,2027-12-03,2028-01-07';
const FOMC = '2019-01-30,2019-03-20,2019-05-01,2019-06-19,2019-07-31,2019-09-18,2019-10-30,2019-12-11,2020-01-29,2020-04-29,2020-06-10,2020-07-29,2020-09-16,2020-11-05,2020-12-16,2021-01-27,2021-03-17,2021-04-28,2021-06-16,2021-07-28,2021-09-22,2021-11-03,2021-12-15,2022-01-26,2022-03-16,2022-05-04,2022-06-15,2022-07-27,2022-09-21,2022-11-02,2022-12-14,2023-02-01,2023-03-22,2023-05-03,2023-06-14,2023-07-26,2023-09-20,2023-11-01,2023-12-13,2024-01-31,2024-03-20,2024-05-01,2024-06-12,2024-07-31,2024-09-18,2024-11-07,2024-12-18,2025-01-29,2025-03-19,2025-05-07,2025-06-18,2025-07-30,2025-09-17,2025-10-29,2025-12-10,2026-01-28,2026-03-18,2026-04-29,2026-06-17,2026-07-29,2026-09-16,2026-10-28,2026-12-09';
const NOMES = ['', 'Rutura Globex', 'Rutura da manha', 'Emprego/FOMC', 'Retoma Globex', 'Range de segunda'];
const NOMES_DOL = ['ontem', '3 dias', 'semana passada', 'mes passado'];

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

const diaNum = (msUTC) => {   // dias desde 1970 do dia de NY (para semana e dia da semana)
  const ano = civil(Math.floor(msUTC / 86400000))[0];
  const ini = domingoN(ano, 3, 2) * 86400000 + 7 * 3600000, fim = domingoN(ano, 11, 1) * 86400000 + 6 * 3600000;
  return Math.floor((msUTC + (msUTC >= ini && msUTC < fim ? -4 : -5) * 3600000) / 86400000);
};

// ---- estado (persiste entre velas)
var s_trs = [0].slice(1); var s_atr = NaN; var s_sesH = NaN; var s_sesL = NaN; var s_cAnt = NaN; var s_cUlt = NaN;
var s_gH = NaN; var s_gL = NaN; var s_o830 = NaN; var s_o1400 = NaN; var s_dH = NaN; var s_dL = NaN;
var s_mH = NaN; var s_mL = NaN; var s_feitoG = false; var s_feitoM = false; var s_feitoR = false; var s_manhaOK = true;
var s_vLado = 0; var s_vStop = NaN; var s_vT = NaN; var s_parado = false;
// dias cash fechados: [dia, maximo, minimo, semana, mes] e o dia cash a decorrer
var s_dias = [[0, 0, 0, 0, 0]].slice(1); var s_cDia = NaN; var s_cH = NaN; var s_cL = NaN; var s_cMes = NaN;
var s_dol = [NaN, NaN, NaN, NaN, NaN, NaN, NaN, NaN];   // acima: ontem, 3 dias, semana, mes | abaixo: idem
var s_segH = NaN; var s_segL = NaN; var s_segSem = NaN; var s_segFeito = NaN;
// posicao (max 1)
var s_ld = 0; var s_perna = 0; var s_eT = NaN; var s_eP = NaN; var s_sl = NaN; var s_tp = NaN; var s_niv = NaN; var s_meia = NaN;
var s_q = 0; var s_sliceT = NaN; var s_r0 = NaN; var s_mP = NaN;
var s_pend = 0; var s_pendPerna = 0; var s_pendSl = NaN; var s_pendS = NaN; var s_bak = 0; var s_bakSl = NaN; var s_bakS = NaN;
var s_prevMi = 0; var s_prevT = NaN; var s_ultT = NaN; var s_passo = 0;
var s_barMin = NaN; var s_forma = false; var s_formaAnt = false; var s_k = 0; var s_replay = 0;
var s_ultH = NaN; var s_ultL = NaN; var s_ultC = NaN; var s_erro = '';
const nada = (x) => x === null || x === undefined || (typeof x === 'number' && isNaN(x));

// DOL por tomar a >= r da entrada (lado 1: acima; -1: abaixo) -> [preco, nome] ou null
const dolPara = (lado, e, r) => {
  let best = null, nome = '';
  for (let j = 0; j < 4; j++) {
    const x = s_dol[(lado === 1 ? 0 : 4) + j];
    if (nada(x) || lado * (x - e) < r) continue;
    if (best === null || lado * (x - best) < 0) { best = x; nome = NOMES_DOL[j]; }
  }
  return best === null ? null : [best, nome];
};

const caixa = (t0, t1, a, b, cor, fundo, txt) => {
  if (!(t1 > t0)) return;
  const o = { color: cor, fillColor: fundo };
  if (txt) o.text = txt;
  rectangle.create(t0, Math.max(a, b), t1, Math.min(a, b), o);
};
const fatia = (t0, t1) => {   // posicao a crescer, em blocos de 5 min (o FX Replay nao desenha caixas a frente da ultima vela)
  caixa(t0, t1, s_eP, s_meia === 1 ? s_eP : s_sl, 'rgba(242, 54, 69, 0)', 'rgba(242, 54, 69, 0.25)', '');
  if (!nada(s_niv) && s_meia !== 1) caixa(t0, t1, s_eP, s_niv, 'rgba(8, 153, 129, 0)', 'rgba(8, 153, 129, 0.30)', '');
  caixa(t0, t1, nada(s_niv) || s_meia === 1 ? s_eP : s_niv, s_tp, 'rgba(8, 153, 129, 0)', 'rgba(8, 153, 129, 0.12)', '');
};

if (barIndex >= 2) try {
const t0 = ms(time(0)), O0 = open(0), H0 = high(0), L0 = low(0), C0 = close(0);
const dif = Math.round((t0 - ms(time(1))) / 60000);
if (dif > 0 && (nada(s_barMin) || dif < s_barMin)) s_barMin = dif;
if (s_replay === 0) s_replay = replayIni;
let novoPasso = false, tMs = NaN, O = NaN, H = NaN, L = NaN, C = NaN, passo = 0;
if (t0 !== s_ultT) {
  if (s_forma && s_k >= 1) {   // aprende o timeframe do replay com a vela que acabou de se formar
    const r = s_barMin / (s_k + 1);
    if (r === 1 || r === 5) s_replay = r;
  }
  s_formaAnt = s_forma; s_forma = false; s_k = 0;
  passo = s_formaAnt ? s_replay : s_barMin;
  tMs = t0; O = O0; H = H0; L = L0; C = C0; novoPasso = true;
} else if (H0 !== s_ultH || L0 !== s_ultL || C0 !== s_ultC) {
  if (!s_forma && !s_formaAnt) s_k = 0;
  s_forma = true; s_k += 1; passo = s_replay;
  tMs = t0 + s_k * s_replay * 60000;
  O = s_ultC; C = C0;
  H = H0 > s_ultH ? H0 : Math.max(O, C);
  L = L0 < s_ultL ? L0 : Math.min(O, C);
  novoPasso = true;
}
s_ultT = t0; s_ultH = H0; s_ultL = L0; s_ultC = C0;
s_passo = passo || s_passo;
const sinaisOK = passo === 1 || passo === 5;   // as regras de 5m so correm em passos de 1m ou 5m

if (novoPasso && !nada(tMs) && tMs !== s_prevT && passo > 0 && passo <= 1440) {
  const ny = nyInfo(tMs);
  const mi = ny.mi, miF = (mi + (passo || 1)) % 1440, hoje = ny.dia;
  const dn = diaNum(tMs), dow = ((dn + 3) % 7 + 7) % 7, sem = Math.floor((dn + 3) / 7);   // dow: 0 = segunda
  const mes = Number(hoje.slice(0, 4)) * 12 + Number(hoje.slice(5, 7));
  const noite = mi >= 1080 || mi < 570;
  const nova = mi >= 1080 && (s_prevMi < 1080 || (!nada(s_prevT) && tMs - s_prevT > 3600000));
  if (nova && !nada(s_sesH)) {
    const tr = nada(s_cAnt) ? s_sesH - s_sesL : Math.max(s_sesH - s_sesL, Math.abs(s_sesH - s_cAnt), Math.abs(s_sesL - s_cAnt));
    s_trs.push(tr); if (s_trs.length > 14) s_trs.shift();
    s_atr = s_trs.length === 14 ? s_trs.reduce((a, b) => a + b, 0) / 14 : NaN;
    s_cAnt = s_cUlt;
  }
  if (nada(s_atr) && atrInicial > 0) s_atr = atrInicial;
  if (nova || nada(s_sesH)) { s_sesH = H; s_sesL = L; } else { s_sesH = Math.max(s_sesH, H); s_sesL = Math.min(s_sesL, L); }
  s_cUlt = C;
  if (nova) { s_gH = H; s_gL = L; s_o830 = NaN; s_o1400 = NaN; }
  else if (noite && !nada(s_gH)) { s_gH = Math.max(s_gH, H); s_gL = Math.min(s_gL, L); }
  if (mi === 510) s_o830 = O;
  if (mi === 840) s_o1400 = O;
  const fecho = CEDO13.includes(hoje) ? 780 : CEDO0915.includes(hoje) ? 555 : 9999;
  const limSaida = Math.min(955, fecho - 5);
  const cash = mi >= 570 && mi < 960;

  // dia cash: no 1.o minuto das 9:30 fecha o dia cash anterior e calcula os DOL e o range de segunda
  if (cash && s_prevMi < 570) {
    if (!nada(s_cDia)) {
      const ant = s_dias.length ? s_dias[s_dias.length - 1] : null;
      s_dias.push([s_cDia, s_cH, s_cL, Math.floor((s_cDia + 3) / 7), s_cMes]);
      if (s_dias.length > 70) s_dias.shift();
      if (((s_cDia + 3) % 7 + 7) % 7 === 0) { s_segH = s_cH; s_segL = s_cL; s_segSem = Math.floor((s_cDia + 3) / 7); }
    }
    const n = s_dias.length;
    let ah = NaN, al = NaN, h3 = NaN, l3 = NaN, wh = NaN, wl = NaN, mh = NaN, ml = NaN;
    if (n >= 1) { ah = s_dias[n - 1][1]; al = s_dias[n - 1][2]; }
    if (n >= 3) { h3 = Math.max(s_dias[n - 1][1], s_dias[n - 2][1], s_dias[n - 3][1]); l3 = Math.min(s_dias[n - 1][2], s_dias[n - 2][2], s_dias[n - 3][2]); }
    // semana e mes anteriores com dias cash (como no backtest: o periodo anterior na lista)
    const semAnt = (() => { for (let j = n - 1; j >= 0; j--) if (s_dias[j][3] < sem) return s_dias[j][3]; return NaN; })();
    const mesAnt = (() => { for (let j = n - 1; j >= 0; j--) if (s_dias[j][4] < mes) return s_dias[j][4]; return NaN; })();
    let wOk = false, mOk = false, mIni = false, wIni = false;
    for (let j = 0; j < n; j++) {
      if (s_dias[j][3] === semAnt) { wh = nada(wh) ? s_dias[j][1] : Math.max(wh, s_dias[j][1]); wl = nada(wl) ? s_dias[j][2] : Math.min(wl, s_dias[j][2]); wOk = true; if (j === 0) wIni = true; }
      if (s_dias[j][4] === mesAnt) { mh = nada(mh) ? s_dias[j][1] : Math.max(mh, s_dias[j][1]); ml = nada(ml) ? s_dias[j][2] : Math.min(ml, s_dias[j][2]); mOk = true; if (j === 0) mIni = true; }
    }
    if (mIni) { mh = NaN; ml = NaN; }
    if (wIni) wOk = false;   // a semana passada nao esta inteira no historico carregado   // o mes passado nao esta inteiro no historico carregado: nao usa
    s_dol = [ah, h3, wOk ? wh : NaN, mh, al, l3, wOk ? wl : NaN, ml];
    s_cDia = dn; s_cH = H; s_cL = L; s_cMes = mes;
  } else if (cash && !nada(s_cDia)) { s_cH = Math.max(s_cH, H); s_cL = Math.min(s_cL, L); }

  // entrada pendente: abre na abertura desta vela; stop <= maxPts e DOL decididos no preco real de entrada
  const tenta = (lado, p, slP, alvoS) => {
    const st = p === 3 ? O - lado * 0.5 * s_atr : slP;
    const r0 = lado * (O - st);
    let ok = r0 >= MIN_RISCO && r0 <= maxPts, niv = NaN, tp = NaN, nomeDol = '';
    if (ok && p === 5) { tp = alvoS; ok = lado * (tp - O) > 0; }
    else if (ok) {
      const d = dolPara(lado, O, r0);
      if (d === null) ok = false; else { niv = d[0]; nomeDol = d[1]; tp = O + lado * ALVO_R * r0; }
    }
    if (!ok) return false;
    s_ld = lado; s_perna = p; s_eT = tMs; s_eP = O; s_sl = st; s_tp = tp; s_niv = niv; s_meia = 0; s_sliceT = tMs; s_r0 = r0;
    s_q = Math.floor(riscoUSD / (r0 * usdPonto));
    const txt = (lado === 1 ? 'LONG ' : 'SHORT ') + NOMES[p] + ' ' + O.toFixed(2) + ' | ' + (s_q >= 1 ? s_q + ' MNQ' : 'nao cabe') +
      ' | SL ' + f1(r0) + ' pts' + (nada(niv) ? ' | TP ' + f1(Math.abs(tp - O)) + ' pts (altura do range de segunda)'
        : ' | TP1 metade ' + niv.toFixed(2) + ' (' + f1(Math.abs(niv - O)) + ' pts, DOL ' + nomeDol + ') | TP2 ' + f1(Math.abs(tp - O)) + ' pts (5R)');
    caixa(tMs, tMs + passo * 60000, O, st, '#f23645', 'rgba(242, 54, 69, 0.25)', txt);
    return true;
  };
  if (s_pend !== 0) {
    if (!tenta(s_pend, s_pendPerna, s_pendSl, s_pendS) && s_bak !== 0) tenta(s_bak, 5, s_bakSl, s_bakS);
    s_pend = 0; s_bak = 0;
  }
  // saidas (mesma ordem do backtest: stop, metade no DOL, alvo, tempo)
  if (s_ld !== 0) {
    const ld = s_ld; let xP = NaN, motivo = '';
    if (s_meia === 1) s_sl = s_eP;
    if (tMs > s_eT) {   // abertura para la do stop/alvo
      if ((ld === 1 && O <= s_sl) || (ld === -1 && O >= s_sl)) { xP = O; motivo = 'stop'; }
      else if ((ld === 1 && O >= s_tp) || (ld === -1 && O <= s_tp)) { xP = O; motivo = 'alvo'; }
    }
    if (nada(xP) && ((ld === 1 && L <= s_sl) || (ld === -1 && H >= s_sl))) { xP = s_sl; motivo = 'stop'; }
    if (nada(xP) && s_meia === 0 && !nada(s_niv) && ((ld === 1 && H >= s_niv) || (ld === -1 && L <= s_niv)) && ld * (s_tp - s_niv) > 0) {
      s_meia = 1;
      s_mP = (tMs === s_eT || ld * (O - s_niv) < 0) ? s_niv : O;
      if ((ld === 1 && L <= s_eP) || (ld === -1 && H >= s_eP)) { xP = s_eP; motivo = 'metade no DOL + resto na entrada'; }
    }
    if (nada(xP) && ((ld === 1 && H >= s_tp) || (ld === -1 && L <= s_tp))) { xP = s_tp; motivo = 'alvo'; }
    if (nada(xP) && (miF >= limSaida || miF < 570)) { xP = C; motivo = '15:55'; }
    const tFim = tMs + passo * 60000;
    if (!nada(xP)) {
      fatia(s_sliceT, tFim);
      const R = s_meia === 1 ? 0.5 * ld * (s_mP - s_eP) / s_r0 + 0.5 * ld * (xP - s_eP) / s_r0 : ld * (xP - s_eP) / s_r0;
      caixa(s_eT, tFim, s_eP, xP, R >= 0 ? '#089981' : '#f23645', 'rgba(0, 0, 0, 0)',
        'Resultado ' + (R >= 0 ? '+' : '') + R.toFixed(2) + 'R' + (s_meia === 1 ? ' (metade no DOL)' : '') + ' | ' + motivo);
      s_ld = 0;
    } else if (miF % 5 === 0) { fatia(s_sliceT, tFim); s_sliceT = tFim; }
  }
  // dia: reinicia as 9:30
  if (cash && s_prevMi < 570) {
    s_dH = H; s_dL = L; s_mH = H; s_mL = L; s_feitoG = false; s_feitoM = false; s_feitoR = false; s_manhaOK = true;
    s_vLado = 0; s_vStop = NaN; s_vT = NaN; s_parado = false;
  } else if (cash) {
    s_dH = Math.max(s_dH, H); s_dL = Math.min(s_dL, L);
    if (mi < 660) { s_mH = Math.max(s_mH, H); s_mL = Math.min(s_mL, L); }
  }
  const fim5 = sinaisOK && miF % 5 === 0;
  const temAtr = !nada(s_atr);
  const atrOk = (risco) => !temAtr || risco <= TETO_ATR * s_atr;
  let sinal = 0, sPerna = 0, sStop = NaN, sAlvo = NaN;
  // G) rutura Globex 9:30-11:00
  if (mi >= 570 && mi < 660 && fim5 && !nada(s_gH) && (C > s_gH || C < s_gL)) s_manhaOK = false;
  if (mi >= 570 && mi < 660 && fim5 && !nada(s_gH) && !s_feitoG && (C > s_gH || C < s_gL)) {
    s_feitoG = true;
    const lado = C > s_gH ? 1 : -1, st = lado === 1 ? s_dL - tick : s_dH + tick;
    if (atrOk(Math.abs(C - st))) { s_vLado = lado; s_vStop = st; s_vT = tMs + (passo || 1) * 60000; sinal = lado; sPerna = 1; sStop = st; }
  }
  // M) rutura da manha 11:00-14:00
  if (sinal === 0 && mi >= 660 && mi < 840 && fim5 && s_manhaOK && !s_feitoM && !nada(s_mH)) {
    if (C > s_mH) { s_feitoM = true; const st = s_dL - tick; if (atrOk(C - st)) { sinal = 1; sPerna = 2; sStop = st; } }
    else if (C < s_mL) { s_feitoM = true; const st = s_dH + tick; if (atrOk(st - C)) { sinal = -1; sPerna = 2; sStop = st; } }
  }
  // E) emprego (9:30) e FOMC (14:30)
  if (sinal === 0 && temAtr && sinaisOK) {
    if (miF === 570 && NFP.includes(hoje) && !nada(s_o830) && C !== s_o830) { sinal = C > s_o830 ? 1 : -1; sPerna = 3; }
    else if (miF === 870 && FOMC.includes(hoje) && !nada(s_o1400) && C !== s_o1400) { sinal = C > s_o1400 ? 1 : -1; sPerna = 3; }
  }
  // R) retoma da G depois do stop, ate as 12:00
  if (sinaisOK && s_vLado !== 0 && !s_feitoR && mi >= 570 && mi < 720 && !nada(s_vT) && tMs >= s_vT) {
    if (!s_parado) {
      if ((s_vLado === 1 && L <= s_vStop) || (s_vLado === -1 && H >= s_vStop)) s_parado = true;
    } else if (sinal === 0 && fim5) {
      if (s_vLado === 1 && C > s_gH) { s_feitoR = true; const st = s_dL - tick; if (atrOk(C - st)) { sinal = 1; sPerna = 4; sStop = st; } }
      else if (s_vLado === -1 && C < s_gL) { s_feitoR = true; const st = s_dH + tick; if (atrOk(st - C)) { sinal = -1; sPerna = 4; sStop = st; } }
    }
  }
  // S) range de segunda: terca a quinta, 9:30-15:00, 1 por semana
  if (fim5 && mi >= 570 && mi < 900 && dow >= 1 && dow <= 3 && s_segSem === sem && s_segFeito !== sem && !nada(s_segH)) {
    const lado = C > s_segH ? 1 : C < s_segL ? -1 : 0;
    if (lado !== 0) {
      s_segFeito = sem;
      const stS = lado === 1 ? s_dL - tick : s_dH + tick, alS = lado === 1 ? s_segH + (s_segH - s_segL) : s_segL - (s_segH - s_segL);
      if (sinal === 0) { sinal = lado; sPerna = 5; sStop = stS; sAlvo = alS; }
      else if (s_ld === 0 && s_pend === 0) { s_bak = lado; s_bakSl = stS; s_bakS = alS; }   // reserva se a outra perna saltar
    }
  }
  // carteira: so entra se nao houver trade aberta; entra na abertura da vela seguinte
  if (sinal !== 0 && s_ld === 0 && s_pend === 0) {
    s_pend = sinal; s_pendPerna = sPerna; s_pendSl = sStop; s_pendS = sAlvo;
  }
  s_prevMi = mi;
  s_prevT = tMs;
}
} catch (e) {
  if (s_erro === '') {
    s_erro = String(e && e.message ? e.message : e);
    rectangle.create(time(0), high(0), time(0), low(0), { color: '#ff0000', fillColor: 'rgba(255,0,0,0.3)', text: 'ERRO #790: ' + s_erro });
  }
}
