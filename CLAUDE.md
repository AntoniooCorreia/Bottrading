# PERIODO UNICO 2019-2026 (pedido do Antonio, 2026-12-02: "todos os backtestings agora serao apenas de 2019 a 2026"). MANDA SOBRE TUDO.
- `--period dev` (e o defeito do crypto_lab) = 2019-01-01 ate ao ultimo dado (NQ ate 12-2026, cripto ate 10-2026). O antigo holdout 2025-26
  ENTROU no dev: ja nao ha holdout nem pre (2017-18) para correr. Ignora no resto deste ficheiro tudo o que manda correr `--period pre`,
  `--period holdout`, "2019-2024" ou HOLDOUT_LOG: o veredicto e so o criterio oficial em 2019-2026 (>= 60 trades por moeda cripto /
  >= 100 no NQ, meanR > 0 em cada mercado, t >= 3.0). Resultados antigos marcados "dev" eram 2019-2024 (ficam no git com a data).
- Consequencia honesta: sem periodo fechado, a unica prova fora da amostra passa a ser a DEMO ao vivo. Mais testes = mais desconfianca.
- prodVerdict (painel) ainda pede holdout positivo: nao mudar sem o Antonio decidir a regra nova.

# PONTUACAO PROP FIRM 0-100 EM TODOS OS TESTES (pedido do Antonio, 2026-12-07)
- Cada teste (diario, Telegram, chat, ranking) leva a nota de compatibilidade com prop firms de sr/prop.py (Lucid Flex 50K, MNQ,
  200 USD por trade) e o PORQUE de cada parte. relatorio.py e ranking.py ja a incluem; no chat da-a sempre com o porque.
  Aba "Ranking prop firm" no painel (2026-12-07): le state ranking.prop_rank ou a copia web/bt/prop_rank.json (ranking.py
  grava-a sempre; vai para o site com o push ao GitHub). Depois de testes novos: python ranking.py + commit do ficheiro.
  Nao mudar pesos nem tetos sem o Antonio. Pedido ativo: estrategia compativel com SL curto e TP ~100 pts (1:1 a 1:2); ver #754-#757.

- #761 rg-es-confirma (1.o da aba Ranking prop firm, 68/100; 2026-12-07): TradingView live/tradingview/lucid761.pine (so 1m/5m; ES real
  via request.security) e FX Replay live/fxreplay/lucid761.fxr.js (106/106 trades iguais ao backtest 2024-07 -> 2026-12, verifica_fxr.js).
  O FX Replay nao le o ES: a confirmacao vem de uma tabela no script; atualizar com python live/fxreplay/es_tabela_761.py.

# NOITE DE TESTES SEMANAL (pedido do Antonio, 2026-12-05: "todas as sextas das 19 ate as 5 da manha testes a todo o gas")
- Todas as sextas 19:03 -> sabado 04:40 (Lisboa) ha sessoes de agente as :03, :18 e :33 de cada hora (agendadas). Cada sessao: ate
  4 ideias com fundamento, registadas no IDEAS.md e com commit+push ANTES de correr, ate 4 testes em paralelo (& e wait), nada de grelhas.
- Numeros: depois do git pull, o proximo livre = maior #numero do IDEAS.md + 1; regista e faz push logo (se o push chocar com outra
  sessao que usou o mesmo numero, renumera antes de correr). echo "IDEAS.md merge=union" >> .git/info/attributes.
- OBJETIVO ATUAL (Antonio, 2026-12-05): win rate de 70% com ganhos parecidos aos da #474 (t 5.19, +49%/ano, todos os anos >= +11%).
  Leitura do Claude (dita ao Antonio): 70% com +49%/ano provavelmente nao existe; alvo realista = win rate >= 60% E lucro (R/ano) >=
  70% do da #474, pior ano > 0, tudo a caber em 1 MNQ. Caminhos: saidas parciais (metade a +1R e stop do resto na entrada) e BE no
  #473/#474 (reportar SEMPRE win rate e R/trade); pernas de reversao intraday com win rate alto; filtros com fundamento que cortem
  falsas ruturas; pernas intraday que fechem antes das 16:00 (conta Lucid). Cada carteira que passe: robustez completa (t semanal,
  sem 2020, 1.a vs 2.a metade, custos x2, regime de alta vs baixa, stops em MNQ) e trades no painel (bt_trades_export.py --push).
- PEDIDO DO ANTONIO (2026-12-06) PARA AS PROXIMAS NOITES: estrategia positiva para prop firms com STOP <= 50 pts e RR 1:1 a 1:2,
  trades curtas. Ja falhou na familia #473 (14 testes, #717-#729: stop na vela, reteste, max 30 min, FVG 5m, stop <= 50 com 1/1.5/2R).
  Procurar FORA da rutura Globex: outros momentos (abertura de Londres 3:00 NY, 14:00-16:00 NY, dados das 8:30 e 10:00), reversao a
  media intraday com stop fixo de 0.1 ATR, niveis do dia anterior. Cada ideia com fundamento proprio; reportar win rate e R/trade.
- A sessao de sabado das 04:33 faz o resumo da noite: python sync.py --log fim "Noite de testes <data>: N testes, X passaram" com um
  -b por teste que passou, -b "Melhor win rate com lucro" e -b "Proximo passo" (vai para o Telegram).
- DESCRICAO DE CADA DEMO (pedido do Antonio, 2026-12-05): paper_account.descricao diz em portugues simples o que a conta corre
  (mercado, fonte de precos, estrategias com #numero). Conta nova = descricao obrigatoria; mudou a estrategia = atualiza a descricao.
- #D6 NAS100 (pedido do Antonio, 2026-12-05; desde 2026-12-06 = #715: a #511 com a rutura Globex com TP 5R, #714): a carteira inteira em ORDENS na conta DEMO da Capital.com (US100), live/nas_live.py
  (cliente live/capital.py, credenciais so no .env, deploy/ para Docker numa VM). Mesmo codigo do backtest; tests/test_nas_live.py
  garante igual ao mix_lab e sem lookahead. Diferenca: a virada do mes decide-se pelo calendario (tom_curto_live). Mudar so com o OK do Antonio.
- #D7 NAS100 LUCID (pedido do Antonio, 2026-12-06): desde 2026-12-06 16:00 a carteira #745 = #731 com TP 5R em TODAS as trades
  ("nao quero trades sem take profit"; so intraday: rg2l-alvo5 + rompe-manha-2l-tp5 + eventos-reacao-tp5 + rg2l-retoma-tp5, max 1 aberta) na conta DEMO em EUR da Capital.com; mesmo live/nas_live.py com NAS_CARTEIRA=731 (servico nas-bot-731 no
  deploy/docker-compose.nas.yml; paper_account 7; RPC nas_paper_sync_conta; states nas_live_731/nas_px_731). TradingView da Lucid:
  live/tradingview/lucid731.pine; FX Replay: live/fxreplay/lucid731.fxr.js (FXR Script, verificado com verifica_fxr.js). Mudar so com o OK do Antonio.
- VIGIA DA MAQUINA DO #D6 (pedido do Antonio, 2026-12-06): deploy/vigia.py no cron (deploy/instalar_vigia.sh), de 2 em 2 min:
  git pull + rebuild se o main mudou (push = atualizar o bot), executa o state "nas_cmd" {"id": n, "cmd": atualizar|reiniciar|parar|
  arrancar|logs} (so esta lista; id novo de cada vez) e grava o estado da maquina no state "nas_host" (commit, contentor, log).
  Para ver: select value from state where key='nas_host'. Para mandar: upsert em state key 'nas_cmd'. Nunca comandos livres.
- Nunca mexer nas contas demo (paper_*, live/nq_paper.py, nq-paper.yml) nem no state demo_exp: so o Antonio decide o que entra na demo.
- TUDO O QUE MUDAR NUMA ESTRATEGIA QUE CORRE AO VIVO (pedido do Antonio, 2026-12-06): (1) teste de backtest com #numero e a regra nova,
  (2) a mesma mudanca no bot (live/nas_live.py usa o mesmo codigo de sr/: confirmar tests/test_nas_live.py; no VM: git pull +
  docker compose -f deploy/docker-compose.nas.yml up -d --build), (3) a mesma mudanca no TradingView (live/tradingview/rg473.pine).
- FECHO 5 MIN ANTES DO FECHO DO MERCADO (pedido do Antonio, 2026-12-06): sr/calendario.py (dias de fecho cedo do CME) + mapa_fim;
  dias normais saem as 15:55 NY (Lucid exige tudo fechado as 16:45). #710/#711 = #473/#511 com a regra (quase iguais).

# FOCO ATUAL (2026-12-03, pedido do Antonio: "eu disse que nao queria crypto... quero operar no NQ"). MANDA SOBRE TUDO O QUE SE SEGUE.
- SO NQ (futuro do Nasdaq; o Antonio opera MNQ). Nada de ideias novas de cripto: ignora as seccoes de cripto abaixo (FOCO cripto,
  DEMO EXPERIMENTAL, DEMO POR ESTILO, REVISAO DA SEMANA cripto, DIARIO DO BOT, PRIORIDADE DA NOITE, MISSAO NOTURNA cripto, journal_lab,
  demo_pick, crypto_lab, best.py). As contas cripto experimentais foram removidas (copia em arquivo.demo_removidas_20261202);
  state.demo_exp tem "fixo" e o demo_pick nao grava. A #D1 (K1, cripto) fica a correr como esta (o Antonio quis assim); nao mexer.
  2026-12-03: o painel ficou SO com testes NQ (carteiras cripto #BK162/#BK163, a referencia K1 e os testes cripto foram para
  arquivo.limpeza_20261202). Nunca envies carteiras nem testes de cripto para o painel (nada de crypto_lab --push).
- Demo do NQ = conta 5 (#D5): C22 + #285 SMC 3-8R "so para ver ao vivo" desde 2026-12-03 + carteira #431 desde 2026-12-05 00:30 + carteira #438 desde 00:45 (partilha noite e IBS; so acrescenta a virada do mes, t438_tom)
  (pedido do Antonio: noite com regime + IBS sem regime + SMC so longs a favor do regime; live/nq_paper.py t431_trades) (live/nq_paper.py no GitHub Actions,
  precos do Yahoo NQ=F). Mudar so com o OK do Antonio.
- Dados: futuros reais Databento em data/fut1m (nq e es, 1m, 2019 -> 12-2026; load_fut1m). Ferramenta: `python nq_lab.py --ideas a,b
  --num "#2xx" --nota "..." [--carteira] --push` (ideias em sr/swing_ideas.py, timeframes 5m/15m/1h/4h/1d; ES = confirmacao).
  Setups intraday do Antonio (SMC): sr/continuacao.py (cont_test.py) e sr/bionic.py (bionic_test.py); trades no painel com
  viewer_export.py / bionic_export.py (ficha de cada trade obrigatoria).
- FOCO DA PESQUISA DESDE 2026-12-05 02:20 (pedido do Antonio: "os agentes a fazerem testes conforme o que fizemos hoje"):
  a melhor carteira e a #474 = #600 (noite-reg^teto + nq-ibs-cash-allreg-1h^teto + tom-curto^teto) + #473 rompe-globex-2l (romper o
  maximo/minimo da sessao Globex 18:00-9:30 entre 9:30 e 11:00 NY com fecho de 5m, stop no extremo do dia, sai 15:55): t 5.19,
  +49%/ano, todos os anos >= +11%. Cada sessao: (1) robustez/variantes do #473 com UMA mudanca e fundamento (filtros de volatilidade
  ou de range da noite, alvos, horas, dias da semana, eventos), (2) pernas NOVAS intraday de NY que fechem antes das 16:00 (servem a
  conta Lucid do Antonio, que nao deixa segurar posicoes depois das 16:45), (3) carteiras #474 + X com mix_lab e robustez completa
  (t semanal, sem 2020, 1.a vs 2.a metade, custos x2, regime de alta vs baixa). Ferramentas: nq_intra.py (sr/intra_ideas.py, funcao
  _rompe/_globex para ruturas), mix_lab.py. Ver IDEAS.md #454-#475.
- TRADES DE CADA TESTE NO PAINEL (pedido do Antonio, 2026-12-05): no fim de cada sessao corre
  `python bt_trades_export.py --nums "#n1,#n2" --push` com os testes novos do nq_lab/nq_intra/mix_lab: grava web/bt/nq-mix/n<num>.json
  (todas as trades, abrem em qualquer timeframe) e poe params.chart="nq-mix" no run (calendario anual/mensal + grafico no separador Testes).
- METRICAS DE CADA TESTE (pedido do Antonio, 2026-12-06): em TODOS os testes (diario, Telegram, chat) dar win rate, profit total
  (soma de R = % da conta sem juros compostos), % medio por ano e por mes, pior mes, melhor mes, % de meses positivos e a
  consistencia (ranking.py consistencia(): consistente >= 70% meses positivos e pior mes > -5%; media >= 55%; irregular o resto).
- TELEGRAM COM AS METRICAS (pedido do Antonio, 2026-12-06): depois do bt_trades_export, `python relatorio.py --nums "#n1,#n2"
  --titulo "..."` envia uma mensagem por teste com win rate, total, %/ano, %/mes, pior/melhor mes, meses positivos, consistencia,
  stop mediano e se cabe na Lucid. Usar SEMPRE em vez de um --log teste curto.
- RANKING (pedido do Antonio, 2026-12-05): no fim de cada sessao, depois do bt_trades_export, corre `python ranking.py --push`
  (pagina Ranking: Top 1/2/3 pelos objetivos dele = win rate alto, meses negativos nunca abaixo de -3%, meses positivos >= +3%,
  lucro; o que falta aos outros e o que o Top 1 precisa). Nao mudes os pesos sem o Antonio.
- Criterio oficial NQ (fixo): 2019-2026, >= 100 trades, meanR > 0, t >= 3.0, ES >= 0. Risco 1% por trade (1R = 1%); conta de
  referencia 50 000 USD: diz SEMPRE o stop mediano em pontos e se cabe em 1 MNQ (stop <= 250 pts).
- Ja testado no NQ (nao repetir igual): continuacao #249-#252, #262-#270 (tudo negativo; melhor #268 -0.011R); BionicNQ #253-#261
  (so #258 positivo com 51 trades, regra tirada do diario); C22 (5 compras de queda): todas positivas mas t < 2 (carteira +0.069R,
  t 1.32, win 56%, ~0.85/semana, stops diarios ~850-1200 pts que NAO cabem em 1 MNQ numa conta de 50k; ibs-cash-1h stop ~190 pts).
- Objetivo do Antonio: 2-3 trades/semana, win rate alto, pior ano > -10%, o mais % ao ano possivel. Caminhos com fundamento: compras
  de queda em 1h/4h com stops pequenos (a vantagem da C22 com stops que caibam em MNQ), filtros de regime (NQ acima da media de 200 dias),
  sessoes (16:00 NY, abertura), e as notas do Antonio na Revisao de trades (notes_lab.py).
- Protocolo continua: registar cada ideia no IDEAS.md ANTES de correr (hipotese, regras, parametros fixos), commit primeiro, nada de
  grelhas, ate 4 ideias por sessao, `python sync.py --log teste` com NQ primeiro (R/trade, win rate, trades/semana, stop mediano) e
  ES numa linha. Mais testes = mais desconfianca: sem periodo fechado, so a demo prova.

# FOCO ATUAL (2026-11-18): SO CRIPTO (Kraken spot, long-only). ESTA SECCAO MANDA SOBRE O RESTO DO FICHEIRO.
Decisao do Antonio: o laboratorio de indices foi arquivado (Supabase schema `arquivo`); agora so se testa cripto
(BTC, ETH, SOL; dados 1h da Binance em data/crypto, `python crypto_download.py` se faltarem). Custos Kraken: 0.26% por lado + 0.05% slippage
(COST_PCT em crypto_lab.py: NAO mexer). Spot = so long, sem alavancagem.
- Backtest: `python crypto_lab.py --ideas a,b --period dev|pre|holdout [--label K2 --push]`. Imprime por ideia/moeda, a linha
  `VEREDICTO <ideia>: PASSA|REPROVADA` e a carteira (1 posicao por moeda, 1% de risco por trade, win rate, pior mes/ano/queda).
- CARTEIRAS DE BACKTESTING (pedido do Antonio, 2026-11-19): CADA teste e uma carteira no painel, PASSE OU NAO.
  Corre sempre `python crypto_lab.py --ideas ... --period dev --push --nota "#1xx nome: o que muda"` (sem --label usa o proximo K livre:
  K6, K7, ...). Isto grava `portfolio_Kn` no Supabase e aparece no separador Backtesting > Carteiras, ordenada contra os objetivos
  (validada, holdout, >= 14%/ano, pior ano > -10%, pior mes > -5%, win rate >= 50%, 2-3 trades/semana) com o porque.
  NUNCA uses --ref (troca a carteira da conta demo) sem o OK do Antonio. Uma ideia testada sem carteira no painel conta como nao feita.
- CRITERIO OFICIAL CRIPTO (fixo): por ideia, no dev 2019-2024, >= 60 trades em CADA moeda, meanR > 0 em CADA moeda, t junto >= 3.0.
  E CONFIRMACAO (pedido do Antonio, mais backtesting): a linha `CONFIRMACAO` tem de ser positiva em >= 3 das 5 moedas extra
  (XRP, ADA, DOGE, LINK, AVAX; dados em data/crypto desde 2018-2020). Depois `--period pre` (2017-2018, confirmacao, tem de ser >= 0) e, se passar, UMA vez `--period holdout` (2025-2026), registado em HOLDOUT_LOG.md.
- Catalogo cripto: K1 = k-donchian20-d + k-sma100-d + k-donchian55-4h + k-sma200-4h. Dev +52%/ano mas win rate 25%, pior ano -21%,
  holdout 2025-26 JA ABERTO: -10.9% (2025), queda -40%. Reprovado como robusto; o holdout da K1 nao pode voltar a ser usado.
  Numeracao cripto: estrategias #100, #101, ... e carteiras K2, K3, ..., sempre com data.
- JA TESTADO EM CRIPTO (2017-2024, nao repetir igual): rsi2-dip-d, ibs-dip-d, down3-d, double7-d, pullback20-d -> win rate 56-71% mas ~0R
  depois de custos; rsi2-dip-4h negativo (-0.1R/trade). K1 com alvo fixo: 1R -> win rate 49% e +0.10R/trade; 2R -> 35%, +0.21R; sem alvo 25%, +0.91R.
- Conta demo: Edge Function Supabase `paper-bot` (supabase/functions/paper-bot; sinais de hora a hora, stops a cada minuto com ?mode=stops)
  simula a K1 com precos reais da Kraken em 100 000 USD (pedido do Antonio: tudo em dolares, conta de 100k; pares XBTUSD/ETHUSD/SOLUSD); pagina "Conta demo" no dashboard; avisos no Telegram. Nenhuma ordem real.
  So troca de estrategia na demo uma variante que tenha PASSADO dev + pre + holdout, e com o OK do Antonio.

FREQUENCIA E DURACAO (pedido do Antonio, 2026-11-21): quer 3 a 4 trades por semana na carteira e NAO quer ficar dias em trade.
Scalping 5m/15m (#120-#127) e intraday 1h (#129-#132) ja testados: vantagem antes de custos existe, mas os custos de spot Kraken a matam.
Nao repetir scalping em spot. Perpetuos (`--venue perp`: 0.14% ida e volta + funding 0.01%/8h) testados em #133-#137: nada passou
(#133 rutura 24h long: t 2.16). ATENCAO: a tabela da Kraken de jul-2026 subiu o spot tier 1 para 0.40% maker / 0.80% taker; o COST_PCT
de spot (0.57% ida e volta) esta OTIMISTA. Nao mexer sem o Antonio, mas diz-lo quando falares de spot.
TESTES (pedido do Antonio, 2026-11-21): QUALQUER teste tem de aparecer no separador Testes. crypto_lab.py faz isso sozinho para
--period dev|pre|holdout (results/runs/<variante>__<periodo>.json + tabela runs com --push). Usa sempre --num "#1xx".

DEMO EXPERIMENTAL (pedido do Antonio, 2026-11-22: "quero que sejam os bots automaticamente a pensar nisso"): conta 2 da Edge Function
paper-bot, 100 000 USD, perpetuos simulados (long/short). As estrategias sao escolhidas SO pelo agente:
- No FIM de cada noite (ou depois de testar algo que caiba na demo): `python demo_pick.py --push`. Regras fixas no ficheiro
  (ganha nas 3 moedas com custos de perpetuos 2019-2024, >= 1 trade/semana, por ordem de t, sem repetir a mesma entrada, ate ~3/semana;
  so troca se a nova 1.a tiver t >= +0.3 acima da atual). Se a lista mudar: `--log mudanca "Demo experimental: agora corre X"` com o porque.
- So entra na demo o que estiver em sr/demo_spec.py SPECS (familias breakout, rsi2, lowclose, above_sma + filtros EMA e regime BTC).
  Ideia nova que caiba nestas familias: acrescenta a SPECS e corre pytest (tests/test_demo_spec.py compara a spec com a ideia E o
  engine.ts com o Python). Familia nova = mexer em engine.ts + demo_spec.py + testes; NAO faças deploy da Edge Function (o Antonio/Claude do chat faz).
- A conta 1 (K1) nao muda sem o OK do Antonio. A demo experimental nao e aprovacao; ao fim de 2-3 meses compara-se com o backtest.

## DEMO POR ESTILO + ROTACAO DE ESTILOS (pedido do Antonio, 2026-11-27)
A demo experimental tem agora 3 contas de 100 000 USD (perpetuos simulados): conta 2 = Swing (dias), conta 3 = Day trade (horas,
max ~24h), conta 4 = Scalping (velas 5m/15m). O estilo de cada spec sai de sr/demo_spec.py style(). `python demo_pick.py --push`
enche as 3 contas sozinho: primeiro as que passam as regras da demo; se nenhuma opera no regime atual do BTC, junta a melhor que
opere, marcada "nao passa no backtest (so para ver ao vivo)". O Antonio quer VER trades ao vivo e comparar os estilos no painel.
- Tudo o que PASSA ou QUASE passa (positivo nas 3 moedas com custos de perpetuos) e cabe nas familias de SPECS entra em SPECS + pytest
  + `demo_pick.py --push` no fim da sessao.
- Em CADA noite, as ideias tem de rodar pelos 3 estilos: pelo menos 1 de scalping (5m/15m), 1 de day trade (1h/4h, max 24h) e 1 de
  swing (diario/4h, dias). Sempre --venue perp, --num, carteira no painel. Scalping em spot continua proibido (custos matam).
- Cron paper-bot-5min (?mode=fast) trata das estrategias de 5m/15m; nao e preciso deploy para specs novas nas familias existentes.

## REVISAO DA SEMANA: SEXTA 23h -> SABADO 05h (pedido do Antonio, 2026-12-01)
Sessoes as 23:03 de sexta e 00:03, 01:03, 02:03, 03:03, 04:03 de sabado (Lisboa). Objetivo: estudar a semana da demo, perceber o que
falhou e porque, criar melhorias, testa-las no backtest e aplicar as que passam. Fluxo de CADA sessao:
1. git pull; `python journal_lab.py` (mudancas do diario com >= 3 perdas iguais).
2. So a 1.a sessao (23h): `python weekly_review.py` (factos da semana: cada conta #D vs o que o backtest esperava, NORMAL ou FORA DO
   NORMAL, causas do diario, mercado: regime, estrutura do BTC, volatilidade). Escreve em IDEAS.md "## Revisao da semana AAAA-MM-DD":
   o que aconteceu, porque, e um PLANO de 8-20 melhorias (cada uma UMA mudanca a uma estrategia da demo ou ideia nova para o regime
   atual, com hipotese e parametros fixos), commit ANTES de correr. As sessoes seguintes continuam o plano (le o IDEAS.md).
3. "Trabalhadores": corre os backtests do plano EM PARALELO, ate 4 de cada vez (`python crypto_lab.py ... > /tmp/wN.log 2>&1 &` e
   `wait`), sempre --venue perp, --num, --push, carteira de 8 moedas quando fizer sentido. EM PARALELO da SEMPRE um --label K<n>
   diferente a cada um (calcula os proximos com `python -c "import crypto_lab;print(crypto_lab.next_label())"` e soma 1, 2, 3): sem isso
   os testes paralelos gravam todos na mesma carteira (aconteceu a 2026-12-02). Ate 4 por sessao, 24 na revisao toda.
4. Aplica sozinho (sem perguntar): uma variante de uma estrategia da demo que bate a atual pela regra do journal_lab (R/trade +0.02R,
   t +0.3, trades >= 50%) entra em SPECS (pytest) e no fim `python demo_pick.py --push`. Ideia nova so entra se passar as regras da
   demo. Holdout: so com o OK do Antonio. K1 (#D1) nao muda. Nada de afinar parametros em grelha.
5. `python sync.py --log teste` por teste (antes -> depois). Nenhuma ideia nova depois das 04:40.
6. A ultima sessao (04:03) faz `python demo_pick.py --push` e `python sync.py --log fim "Revisao da semana: N melhorias testadas, X aplicadas"`
   com -b por conta (#D2/#D3/#D4: o que aconteceu ao vivo vs esperado e porque), -b por melhoria testada (APLICADA/REJEITADA com numeros),
   -b "Demo para a semana que vem: o que cada conta corre" e -b "Foco da proxima semana". Vai para o Telegram.
A pesquisa de sexta 19h-22h continua igual (sessoes das :00).

## DIARIO DO BOT + MUDANCAS AUTOMATICAS (pedido do Antonio, 2026-11-27: "quero que a cada loss perceba porque e aplique melhorias")
- A Edge Function analisa CADA trade fechada da demo (paper_journal: porque, licao, metricas MFE/MAE/custos) e, numa perda com causa
  corrigivel, propoe UMA mudanca de parametro (estado "proposta"). Perdas normais nao mudam nada. Pausa automatica de 7 dias por
  conta/estrategia com 6 perdas seguidas ou -5R ao vivo (paper_pause). Tudo aparece no painel (Conta demo > Diario do bot) e no Telegram.
- OBRIGATORIO no INICIO de cada sessao do agente (antes das ideias novas): `python journal_lab.py` (precisa dos dados de 5m para o
  scalping: `TF=5m python crypto_download.py BTCUSDT ETHUSDT SOLUSDT` se faltarem). Testa ate 3 mudancas propostas no backtest dev
  com custos de perpetuos e APLICA sozinho as que passam a regra fixa (R/trade +0.02R, t +0.3, trades >= 50%); as outras ficam
  rejeitadas com os numeros. Cada teste conta como 1 ideia do limite da noite. Depois: pytest, `python demo_pick.py --push`, commit.
- NUNCA mexer na regra do journal_lab.py para fazer passar uma mudanca. A K1 (#D1) nunca muda sem o OK do Antonio.

## NOMES #BK / #D E SO 30 TESTES NO PAINEL (pedido do Antonio, 2026-11-27)
- Testes de backtesting = #BK<n> (a carteira K138 aparece como #BK138); contas demo = #D1 (K1), #D2 Swing, #D3 Day trade, #D4 Scalping.
  No diario, Telegram, SUMMARY e commits escreve SEMPRE #BK<n> para carteiras de backtesting e #D<n> para a demo (internamente o
  ficheiro continua results/carteiras/K<n>.json e a chave portfolio_K<n>; o --label continua K<n>). As estrategias mantem #2xx.
- O painel mostra SO as carteiras cripto #BK que passam o criterio oficial e nao falharam fora da amostra (pedido do Antonio,
  2026-12-02: "remove tudo o que e backtesting de crypto que foi reprovado"). A poda e AUTOMATICA no Supabase: cada vez que chega uma
  carteira portfolio_K*, o trigger corre private.prune_backtests(): as reprovadas vao logo para arquivo.backtests_podados (e ficam no git), e os testes (tabela runs) sem grafico proprio e sem carteira no painel vao para arquivo.runs_podados.
  Ficam no git (results/). NAO voltes a enviar carteiras podadas. Ordem certa: crypto_lab grava o teste e depois a carteira (ja e assim).
- "Vale a pena por em producao?" (pedido do Antonio, 2026-12-02): o painel da a cada carteira um veredicto automatico (prodVerdict em
  web/index.html): verde = criterio oficial + 2017-18 >= 0 + holdout positivo + pior ano > -10% + >= 1 trade/semana (so estas podem ir
  para producao, e com o OK do Antonio); amarelo = candidata (passa o criterio, falta pre/holdout); laranja = em observacao (positiva em
  todas as moedas, sem prova); vermelho = nao vale a pena. Nao mudes estas regras sem o Antonio.
- Calendario: as demos aparecem no seletor de carteiras do painel como #D, #D1..#D4 (trades fechadas).

## DEPOIS DA NOITE INTENSIVA (2026-11-27, chat com o Antonio: "faz os proximos passos")
- #221 = #197 em carteira de 8 moedas (spec "l-dc20-4h-bear-vol15-s2-tp2-mh12-8m" com coins + max_open 4) corre na demo Swing; a Edge Function
  ja trata 8 moedas (spec.coins) e max_open. Testes de carteira em 8 moedas: `crypto_lab.py --coins btc,eth,sol,xrp,ada,doge,link,avax
  --confirm "" --max-open 4` (o teste fica com sufixo -8m e nao pisa o original). O criterio oficial (BTC/ETH/SOL >= 60) NAO muda.
- Scalping (5m/15m) em mercado de baixa: 0 de 6 -> PARADO. A regra "1 ideia de scalping por noite" fica suspensa enquanto o BTC
  estiver abaixo da media de 200 dias; as ideias vao para day trade e swing (de preferencia em carteira de 8 moedas).
- Rutura de volatilidade (#213/#216) e familia nova: so entra na demo se alguem mexer no engine.ts (nao prioritario: t < 2).

## PRIORIDADE DA NOITE (pedido do Antonio, 2026-11-23): ESTRATEGIAS PARA MERCADO EM BAIXA -> DEMO EXPERIMENTAL A OPERAR JA
O BTC esta ~17-19% abaixo da media de 200 dias e TODAS as estrategias aprovadas para a demo precisam de BTC acima dela: a demo esta
parada. O Antonio quer ver trades. Enquanto o BTC estiver abaixo da media de 200 dias, TODAS as ideias da noite sao para esse regime
(antes da missao de baixo). Sempre com --venue perp (a demo simula perpetuos; shorts permitidos), --num, carteira no painel.
Caminhos com fundamento (escolhe, justifica e regista no IDEAS.md ANTES de correr; parametros fixos):
- espelhos em short das que passaram em alta: #163 ao contrario (moeda ABAIXO da media de 50 dias + BTC abaixo da media de 200 dias,
  stop 2 ATR, alvo 1R, maximo 3 dias), #139 ao contrario (media 100, maximo 10 dias), #138 ao contrario (media 600 velas de 4h);
- quebra do minimo de 10/20 dias em short com BTC em baixa e alvo curto; ressaltos de curto prazo em long dentro da baixa (sobrevenda
  extrema) com alvo 0.5-1R e maximo 1-3 dias.
Se passar o criterio oficial: acrescenta a sr/demo_spec.py SPECS (familias ja suportam short: breakout e above_sma com side -1 =
fecho abaixo da media; btc "bear"), corre pytest e `python demo_pick.py --push` (o demo_pick ja junta sozinho uma estrategia que
opere no regime atual). Nao faças deploy da Edge Function (nao e preciso para estas familias).

## NOITE INTENSIVA 26->27-11 (pedido do Antonio, 2026-11-27 01:45; SUBSTITUI o LIMITE REDUZIDO so nesta noite)
Sessoes as 02:00, 02:30, 03:00, 03:30 e 04:00 (Lisboa). Ate 4 ideias por sessao e 20 na noite (conta desde as 19:00 de 26-11,
so seccoes do agente). Roda pelos 3 estilos (scalping 5m/15m, day trade 1h/4h, swing), sempre --venue perp, --num, carteira no painel,
prioridade ao regime de BTC em baixa. Nenhuma sessao comeca ideias novas depois das 04:40; tudo acabado ate as 05:00.
A sessao das 04:00 (a ultima) faz no fim `python demo_pick.py --push` e `python sync.py --log fim "Resumo da noite 26-27/11: N testes, X passaram"`
com UM ponto (-b) por teste da noite inteira (todas as sessoes): "#1xx nome (estilo): PASSA|REPROVADA, win rate, R por trade, trades/semana"
e no fim -b "Demo: o que cada conta (Swing/Day trade/Scalping) corre agora" e -b "Proximo passo". O --log fim vai para o Telegram.

LIMITE REDUZIDO (pedido do Antonio, 2026-11-23, uso semanal a 50%): ate ao fim da semana o limite e 10 ideias por noite (nao 20) e
3 por sessao; so correm as sessoes das :00 (as das :30 estao desligadas). Gasta pouco: nada de reler ficheiros grandes sem necessidade.
CONTAGEM DO LIMITE DA NOITE (corrigido 2026-11-23; SUBSTITUI o "conta as entradas de hoje" do prompt): a noite vai das 19:00 as 07:00.
Conta SO as seccoes do agente ("cripto - sessao ...") registadas desde as 19:00 da noite atual (se agora e antes das 07h, desde as 19:00
de ontem). As seccoes "(Claude, ...)" feitas no chat com o Antonio NAO contam. Na noite de 22-11 o agente parou todas as sessoes por
contar mal (contou as ideias da madrugada e as do chat): nao repetir.

## MISSAO NOTURNA ATUAL (pedido do Antonio, 2026-11-19): PEGAR NO MELHOR TESTE, PERCEBER O QUE FALHA, MELHORAR E ABRIR MAIS TRADES
1. No inicio de CADA sessao: `python best.py`. O 1.o da lista (pontuacao = win rate + % total acumulado + melhor ano, a mesma
   do painel Backtesting > Carteiras) e a BASE. `python best.py --label Kn` mostra o diagnostico de qualquer carteira.
2. Le o diagnostico e escreve no IDEAS.md, ANTES de correr, o que falha na base (por moeda, por ano, por duracao das trades,
   dias sem trade) e 4 variantes NOVAS da base, cada uma com UMA mudanca e a hipotese de porque melhora.
3. Obrigatorio em cada sessao: pelo menos 2 das 4 variantes tem de ABRIR MAIS TRADES (o Antonio quer 2-3 por semana; a base
   faz ~0.3-0.6/semana e reprova por < 60 trades por moeda). Caminhos com fundamento: reentrada quando a tendencia continua
   depois de uma saida, timeframe mais curto (4h/1h) com o mesmo filtro de regime, 2.a estrategia pouco correlacionada na
   mesma carteira (ideias separadas com virgula no --ideas), entradas em recuo dentro da tendencia alem da rutura,
   menos filtros que cortam trades. As outras 2 atacam o que o diagnostico mostra (ex.: perdas em trades de 1-7 dias, ano negativo).
4. Corre cada variante com `--push --nota "#1xx (base Kn): o que muda"` -> carteira nova no painel. No `--log teste` compara
   SEMPRE com a base: win rate, % total, melhor ano, pior ano, trades/semana (antes -> depois) e "O que aprendemos".
5. Se uma variante tiver pontuacao maior que a base, passa a ser a base da sessao seguinte (o best.py faz isso sozinho).
   Melhor pontuacao NAO e aprovacao: so vai ao pre e ao holdout quem passar o criterio oficial (>= 60 trades por moeda, etc.).
6. No `--log fim`: base usada, o que falhava, o que melhorou (numeros antes -> depois), nova base e proximo passo.
Os limites e proibicoes de baixo continuam (4 ideias por sessao, 20 por noite, parametros fixos, registar antes de correr,
nada de grelhas, nada de afinar depois do pre/holdout).

## MISSAO ANTERIOR (2026-11-18): AUMENTAR O WIN RATE SEM MATAR O RESULTADO
O Antonio quer win rate alto E bom resultado, e NAO quer anos muito negativos (prioridade: pior ano o mais perto possivel de 0, nunca abaixo de -10%). Objetivo de uma carteira cripto: win rate >= 50%, positiva em 2019-2024 e em 2017-2018,
pior ano > -10%, pior mes > -5%, e o mais % ao ano possivel com 1% de risco por trade. Estuda, testa, analisa o porque, e volta a testar
com variantes NOVAS registadas antes de correr. Caminhos com fundamento (escolhe e justifica no IDEAS.md):
- saidas: alvo parcial/tempo maximo/stop movido para breakeven (mede o efeito no win rate E no R por trade; reportar os dois sempre);
- entradas em tendencia mas com recuo (compra em pullback dentro da tendencia da K1 em vez de na rutura), filtros de regime
  (BTC acima da media de 200 dias, volatilidade), confirmacao entre moedas;
- menos custos por trade: menos trades com alvos maiores (custo ~0.57% ida e volta; uma ideia com ganho medio < 1% nunca sobrevive).
Regras para isto nao virar procurar sorte: no maximo 4 ideias por sessao e 20 por noite (pedido do Antonio: mais testes; ha sessoes as :00 e as :30) (variantes contam como ideias), parametros
fixos (nada de grelhas), cada ideia escrita em IDEAS.md com hipotese ANTES de correr e commit desse registo primeiro; nunca afinar
depois de ver o pre ou o holdout; no SUMMARY.md diz quantas ideias cripto ja foram testadas no total (mais testes = mais desconfianca).
Proibido: martingale, sem stop, grid, alavancagem, mexer em custos/periodos/criterio, usar dados de 2025-2026 fora do holdout unico.
Diario: `python sync.py --log teste "#100 nome: PASSA|REPROVADA" -b "BTC +0.10R/80 trades, ETH ..., SOL ..." -b "Win rate 58% (antes 25%)"
-b "% ao ano da carteira e pior ano" -b "O que aprendemos: ..."`. Fala sempre em % da conta (1R = 1%) e da sempre o WIN RATE.
No fim: `--log fim` com o que passou, o melhor win rate com resultado positivo e o proximo passo.
Ignora tudo o que, no texto abaixo, fala de NQ/MNQ/futuros/indices/portfolio.py: e historico. As regras de protocolo, diario e commits continuam.

# Bottrading: pesquisa de suporte e resistencia (backtest)

Projeto do Antonio. Objetivo: descobrir se alguma regra MECANICA de suporte/resistencia tem edge real
nos indices americanos (NQ, S&P 500, Dow) em CFDs, DEPOIS de custos. So backtest: nada de MT5,
nada de broker, nada de chaves. O MT5 (conta demo STARTRADER) so entra no PC do Antonio e so
para uma variante que tenha passado o holdout.

DECISAO DO ANTONIO (2026-11-18): vai operar FUTUROS (micro: MNQ primeiro; MES/MYM so como confirmacao), NAO CFDs nem MT5.
O veredicto oficial passa a usar custos de micro-futuros (run_swing.py --custos fut, por defeito; portfolio.py --custos fut).
Tamanho de conta assumido ate o Antonio dizer outro: 50 000 USD -> 1% = 500 USD -> 1 MNQ (2 USD/ponto) so cabe se o stop
mediano no NQ for <= 250 pontos. run_swing.py mostra o stop mediano e a conta minima: uma ideia que passe mas precise de
conta maior fica "PASSA mas nao cabe em MNQ" (regista isso; nunca aumentar o risco para a fazer caber).
O Antonio so opera o US100 (NQ). O S&P e o Dow ficam nos testes APENAS como confirmacao (detetor de sorte):
um edge real tem de aparecer nos tres. Em relatorios, diario e Telegram mostra sempre o NQ primeiro e com mais
detalhe (R por trade, win rate, R por mes); S&P e Dow numa linha curta como confirmacao.

O Antonio arrisca SEMPRE 1% da conta por trade (1R = 1%). No diario e no Telegram traduz resultados para
% da conta (ex.: +0.1R por trade = +0.1% por trade; 12R por ano = +12% ao ano).

OBJETIVO DO ANTONIO (2026-11-16): pelo menos +14% ao ano com 1% de risco por trade, ou seja >= 14R por ano no total
da carteira de estrategias, com queda maxima pequena. Nenhuma estrategia sozinha chega la (a melhor ate agora,
rsi2-dip-d, da ~1.2R/ano no NQ): o caminho e juntar VARIAS estrategias validadas e pouco correlacionadas
(mais trades por ano com a mesma vantagem: 4h/1h, outras formas de comprar quedas, outros sinais). O Antonio aceitou operar
outros indices (DAX, FTSE, Nikkei, Euro Stoxx, CAC, ASX, Hang Seng) desde que o objetivo seja atingido sempre ou
quase sempre. Uma ideia so entra na carteira se tiver passado no criterio oficial OU se for positiva nos 3 indices
dos EUA em 2012-2018 e em 2019-2024. Carteira de referencia atual (C20, 2026-11-18, futuros): so NQ (MNQ) com rsi2-dip-d + ibs-dip-d + down3-d + ibs-bear-d + double7-d,
regras de risco OBRIGATORIAS (portfolio.py --max-open 3 --region-cap 1 --month-stop 3 --custos fut): no maximo 3 trades abertas,
1 por indice, 1 por regiao, paragem mensal a -3%. Resultado 2012-2025: +2.6%/ano, 0/14 anos >= 14%, pior mes -1.7%,
pior ano -1.5%, pior queda -3.0%, ~31 trades/ano. Com 10 indices e futuros (C14) da +1.8%/ano com pior queda -20%.
ERRO CORRIGIDO a 2026-11-18: C1-C10 (incluindo os +12.5%/ano da C5 e o holdout C9) contavam trades sobrepostas no mesmo
indice no mesmo dia; os numeros antigos estao inflacionados e as comparacoes "carteira + ideia" tem de ser refeitas.
Bot da conta demo: live/c5_live.py (corre no PC do Antonio); tests/test_live.py obriga-o a decidir igual ao backtest.
O Antonio quer CONSISTENCIA (meses sem quedas grandes) tanto como os 14%/ano: compara sempre pior mes e pior ano.
So substituis o estado "portfolio" do dashboard por uma carteira MELHOR (mais % ao ano ou mais anos >= 14%);
nunca o apagues nem o troques por uma carteira vazia. No fim de cada sessao corre portfolio.py com as ideias aceites e diz no
SUMMARY.md e no --log fim quanto da (% ao ano, anos acima de 14%) e quanto falta. Nunca chegar la aumentando o risco por trade.
FREQUENCIA (pedido do Antonio): a carteira deve fazer em media 2 a 3 trades por semana (~100-150 por ano). Da prioridade
a ideias com mais trades (4h, 1h, sinais mais frequentes), sempre com as mesmas regras de validacao.

Escreve tudo (commits, relatorios, notas) em portugues de Portugal, sem acentos nos ficheiros .py.

## Historico (ja testado noutro chat, NAO repetir)
FVG HTF + IFVG 1m (negativo), sweep de sessao + FVG (sem sinais), opening range (zero),
intraday momentum (negativo recente), noise boundary (so NQ, negativo em ES/Dow),
trend following multi-ativo diario com CFDs (Sharpe ~0, financiamento mata). Conclusao ate agora:
regras intraday nos indices EUA com custos de CFD raramente sobrevivem. Espera-se o mesmo aqui;
o trabalho e confirmar ou desmentir com honestidade, nao "encontrar" algo.

## Comandos
- `pip install -r requirements.txt`
- `python download.py` - descarrega 1m da Dukascopy e cria `data/m5/*.csv.gz` (so se faltarem; os
  .csv.gz de 5m estao no repo, faz commit deles se os criares)
- `python -m pytest -q` - TEM de passar antes de qualquer commit
- `python run.py --play antonio --levels all --tp 1|2|3` - setup do Antonio em velas de 1m (sr/antonio.py; precisa de data/m1gz)
- `python run_swing.py --idea <nome>` - ideias de prazo mais longo (15m/1h/4h/diario), registadas em sr/swing_ideas.py;
  reporta custos de CFD (veredicto oficial) e de micro-futuros MNQ/MES/MYM
- `python portfolio.py --ideas a,b,c [--markets nq,dax,...] [--period tudo]` - carteira de ideias em varios indices,
  1% por trade: media % ao ano, anos acima de 14%, pior queda. Envia para o dashboard. E A METRICA DO OBJETIVO.
  Indices disponiveis: nq es dow (confirmacao) + dax ftse nikkei estx cac asx hsi (carteira; ver sr/data.py)
  Testes de carteira levam numero do catalogo: `--label C9` envia para o dashboard como carteira extra (nao toca na referencia);
  `--label C9 --ref` substitui a carteira de referencia (so se for MELHOR). O doc inclui a lista de trades (calendario do dashboard).
- `python run.py --play bounce|break|fake --levels pdhl|pwhl|swing1h|round [--tp 2 --stop-atr 0.5 --fake-atr 0.3 --session rth|all]`
  regista sozinho uma linha em `results/RESULTS.md`

## Protocolo (OBRIGATORIO - e o que impede enganar-nos a nos proprios)
1. So se testa o que esta em `TODO.md` com `[ ]`. Quando o TODO estiver vazio, entra o "modo ideias" (ver abaixo):
   so assim podes acrescentar testes novos, e sempre registados ANTES de correr.
2. Periodo `dev` (2019-2024) para tudo. O `holdout` (2025-2026) esta FECHADO.
3. Criterio de aprovacao no dev e fixo e esta em run.py (>=100 trades por indice, meanR>0 em CADA
   indice, t junto >= 2.5 para o plano original e >= 3.0 para ideias do agente - min_t_for em run.py). Nao mexas nos criterios, nos custos (SPEC em sr/data.py) nem nos periodos.
4. Holdout: so para variantes com veredicto PASSA no dev, UMA vez por variante, com
   `--period holdout --unlock-holdout`. Fica registado em HOLDOUT_LOG.md. Nunca afines depois de ver o holdout.
5. Se mudares o motor (sr/), explica no commit, mantem/acrescenta testes (passeio aleatorio sem edge
   e sem lookahead) e volta a correr as variantes ja testadas que o bug possa ter afetado.
6. Nunca apagues linhas de results/RESULTS.md.

## Modo ideias (o agente pensa sozinho) - so quando o TODO nao tem [ ]
O Antonio quer que o agente invente e teste ideias novas durante a noite. Regras para isso nao virar
"procurar ate encontrar sorte":
1. Limite: no maximo 3 ideias novas por sessao e 8 por noite (conta as entradas de hoje em IDEAS.md).
   Se o limite da noite ja foi atingido: `python sync.py --log fim "Limite de ideias da noite atingido"` e termina.
2. Cada ideia e registada em `IDEAS.md` ANTES de correr, com: data, nome curto, hipotese (porque podera ter edge,
   com base em comportamento de mercado conhecido, nao em olhar para os resultados), regras exatas de entrada,
   stop, alvo e sessao, e os parametros (fixos; nada de grelhas de otimizacao). Faz commit desse registo primeiro.
3. FOCO ATUAL (2026-11-18): ideias em 1h e 4h (e 15m com razao forte) com STOPS PEQUENOS que caibam em 1 MNQ a 1% (ver acima),
   mais trades por semana, NQ primeiro. As ideias diarias com stop de 3 ATR diario nao cabem numa conta normal.
   FOCO ANTERIOR (decidido a 2026-11-16 depois de tudo em 1m/5m dar ~0R antes de custos): ideias de PRAZO MAIS LONGO,
   timeframes 15m, 1h, 4h e diario, trades de horas a dias, stops largos (custos passam de ~0.15-0.25R para ~0.03R).
   Usa sr/swing.py + sr/swing_ideas.py + run_swing.py (os testes em tests/test_swing.py apanham a ideia sozinhos).
   Intraday 1m/5m so com uma razao muito forte. Pode ser long-only. Proibido: martingale, sem stop,
   grid, mexer em custos, periodos ou criterios, usar dados do holdout, e repetir o que ja reprovou (ver historico
   e results/RESULTS.md).
4. Implementa a ideia como funcao em sr/swing_ideas.py e acrescenta-a ao dicionario IDEAS (timeframe, stop_atr,
   tp_r, max_hold fixos). pytest tem de passar antes de correr (passeio aleatorio sem edge + sem lookahead).
   Criterio em run_swing.py: >= 60 trades por indice, meanR > 0 em cada indice, t junto >= 3.0, com custos de CFD.
5. Acrescenta a ideia ao TODO numa seccao "Ideias do agente (AAAA-MM-DD)" e corre-a como qualquer item.
   Ideias novas tem fasquia t >= 3.0 (automatico no run.py).
6. Uma ideia que PASSE no dev vai uma vez ao holdout. Escreve no SUMMARY.md a leitura honesta, incluindo quantas
   ideias ja foram testadas no total (quanto mais, mais desconfianca num resultado isolado).

## Diario (o que o Antonio ve no dashboard e no Telegram)
O Antonio acompanha tudo pelo diario. Escreve para ele perceber sem ler codigo: frases curtas, portugues simples,
numeros concretos. Usa `python sync.py --log <tipo> "titulo" -b "ponto" -b "ponto"`:
- `estado` "o que estas a fazer agora" (sem pontos; nao vai para o Telegram)
- `ideia` "<nome>: <hipotese numa frase>" com pontos: Porque pode funcionar / Entrada / Stop e alvo / Sessao / Fasquia (t >= 3.0)
- `teste` "<variante>: PASSA|REPROVADA" com pontos: resultado por indice (R por trade e trades), win rate, R por mes,
  e "O que aprendemos: ..." numa frase
- `mudanca` "<o que mudou>" com pontos: o que mudou, porque, e o efeito (ex.: testes, resultados afetados)
- `erro` "<o que falhou>" com pontos: causa provavel e o que fizeste
- `fim` "<resumo numa linha>" com pontos: ideias testadas, o que passou, proximo passo

## Fluxo de cada sessao autonoma
1. `git pull`; trabalha no branch `research` (cria-o a partir do main se nao existir).
2. Se nao houver nenhum `[ ]` em TODO.md: modo ideias (seccao acima), dentro dos limites.
3. Garante dados em data/m5 (download.py so se faltarem) e testes a passar.
4. Pega nos itens `[ ]` por ordem. ANTES de cada um: `--log estado "A correr <variante>"`; depois corre-o, marca `[x]`
   com o veredicto e regista um `--log teste` com pontos (ver Diario). Ideias novas: `--log ideia` com pontos antes de as testar;
   mudancas ao motor ou ao projeto: `--log mudanca` com pontos.
5. Atualiza `SUMMARY.md`: catalogo numerado do que passou/reprovou e a tua leitura honesta, em 10 linhas.
   CATALOGO (pedido do Antonio, 2026-11-18): cada teste de estrategia recebe o numero seguinte (#40, #41, ...) e cada
   teste de carteira o seguinte C (C9, C10, ...), sempre com a data. Os numeros nunca mudam. Usa o numero no titulo do
   `--log teste` (ex.: "#40 nome: REPROVADA, t junto +0.5"), no TODO e no commit.
6. Commit + push para `research`; se nao houver PR aberto de research -> main, abre um.

## TRADES DESENHADAS NO PAINEL (pedido do Antonio, 2026-12-02: "quero ver em qualquer trade o seu desenho")
- Cada trade das carteiras (#BK) leva agora [entrada, saida, moeda, ideia, R] + [ts entrada, ts saida, lado, entrada, stop, alvo, saida,
  timeframe, BE] (crypto_lab.py draw_row; sr/swing.py guarda entry_px/stop_px/tp_px/exit_px/be_px). Nao mexer nisto: o painel usa-o.
- Carteiras antigas: `python bt_details.py` gera web/bt/k/K<n>.json (sem mudar resultados). O painel mostra um botao 📈 em cada trade
  (Trades, Calendario, Conta demo) com velas da Binance; os testes NQ #249-#252 tem o cartao "Trades no grafico" (web/bt/nq-cont).

## OPINIAO DO ANTONIO + MECANICA (pedido do Antonio, 2026-12-02: "quero que comeces a ter mais opiniao e juntes isso com a mecanica")
- O painel tem a pagina "Revisao de trades": o Antonio passa setup a setup em qualquer teste (NQ com futuros reais ou carteira cripto #BK),
  muda de timeframe (15s/30s so cripto; 1m a diario) e escreve em cada trade: tinha entrado (sim/talvez/nao), nota A/B/C, tags, porque
  ganhou/perdeu e o que faria diferente. Fica na tabela trade_notes (Supabase; leitura publica, escrita com token).
- No INICIO de cada sessao (depois do journal_lab.py): `python notes_lab.py`. Num teste com >= 15 notas, as REGRAS CANDIDATAS que ele
  imprime (o que as trades que o Antonio "tinha entrado" tem em comum, e as tags das perdas) passam a ideias: escreve cada uma no IDEAS.md
  como UMA mudanca ao teste original (parametros fixos, hipotese = a opiniao dele), commit, e testa. Aviso obrigatorio no registo e no
  --log teste: a regra veio de notas escritas nessas mesmas trades, por isso o resultado no dev esta inflacionado; so conta o que se
  confirmar fora da amostra (pre ou holdout, este so com o OK do Antonio). Ao responder ao Antonio, da SEMPRE a tua opiniao sobre as
  notas dele (onde concordas, onde a mecanica o contradiz).
- Dados do grafico do NQ no painel: `python nq_chart_export.py` (web/bt/nq: 1m por mes, 1h, diario; so 2019-2024).

## FICHA DE CADA TRADE (pedido do Antonio, 2026-12-02)
Toda a trade nova (testes NQ, carteiras cripto, demo #D5) leva: porque da entrada, estrutura do mercado, entry model e a observacao do
Claude. NQ: sr/ficha.py (Contexto + ficha) chamado em viewer_export.py, bionic_export.py e live/nq_paper.py; cripto: rvFichaCrypto em
web/btview.js. Estrategias NQ novas tem de passar pela ficha antes de ir para o painel. tests/test_ficha.py garante que nao ha lookahead.
