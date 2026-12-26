# Ideias do agente

Registo de ideias criadas pelo agente no modo ideias (ver CLAUDE.md). Cada ideia e registada aqui ANTES de ser testada.

## 2026-11-16 - sessao 1 (3 ideias; total de ideias do agente ate agora: 3)

### Ideia 1 - `gapfill-pdc`: fade do gap de abertura ate ao fecho anterior
- Hipotese: o movimento overnight (Globex) acontece com pouca liquidez; quando o mercado a vista abre (09:30 NY)
  entra liquidez institucional e os gaps PEQUENOS tendem a ser parcialmente revertidos ("gap fill"), um efeito
  documentado nos futuros de indices. Gaps grandes (noticias) tendem a continuar, por isso ficam de fora.
- Nivel `pdc`: fecho RTH do dia anterior (fecho da vela das 15:55), activo a partir das 16:00.
- Entrada: na abertura da vela das 09:30, se 0.10% <= |abertura - pdc| / pdc <= 0.60%, entra CONTRA o gap
  (gap para cima -> short; gap para baixo -> long). Uma trade por dia no maximo.
- Alvo: o pdc (gap totalmente fechado). Stop: a mesma distancia do gap para la da entrada (1:1, ou seja 1R).
- Saida: alvo, stop ou fecho da sessao RTH (15:55). Sessao rth. Parametros fixos (0.10%, 0.60%, stop 1x gap).
- Comando: `python run.py --play gapfill --levels pdc`

### Ideia 2 - `fake-onhl`: falso rompimento da maxima/minima overnight
- Hipotese: a maxima e a minima da sessao overnight (18:00-09:30) sao niveis muito vigiados; ha stops acumulados
  logo para la delas. Nas primeiras horas RTH o preco varre esses stops e, se nao houver procura real, volta para
  dentro (liquidity sweep). Diferente do historico "sweep de sessao + FVG" (que exigia FVG e nao deu sinais):
  aqui e so o falso rompimento, sem FVG.
- Nivel `onhl`: maxima e minima das velas de 18:00 (dia anterior) ate 09:25, activas a partir das 09:30.
- Entrada/stop/alvo: jogada `fake` existente com os parametros por defeito (passa >= 0.3 ATR e fecha de volta,
  entra contra na abertura seguinte, stop no extremo + 0.1 ATR, alvo 2R), sessao rth.
- Comando: `python run.py --play fake --levels onhl`

### Ideia 3 - `break-nr4`: rompimento da maxima/minima do dia anterior so apos um dia NR4
- Hipotese: compressao de volatilidade antecede expansao (clustering de volatilidade; padrao NR4 de Toby Crabel).
  O rompimento do dia anterior em geral falhou (break-pdhl t -4.55), mas depois de um dia estreito a probabilidade
  de um dia de tendencia e maior.
- Nivel `nr4`: maxima e minima do dia de negociacao anterior (estilo CME, como pdhl), so quando esse dia teve a
  menor amplitude dos ultimos 4 dias (dias com amplitude 0, feriados, ignorados). Nos outros dias nao ha niveis.
- Entrada/stop/alvo: jogada `break` existente com parametros por defeito (tp 2R, stop 0.5 ATR), sessao rth.
- Comando: `python run.py --play break --levels nr4`

## 2026-11-16 - sessao 2 (3 ideias; total de ideias do agente ate agora: 6; hoje: 6 de 8)

### Ideia 4 - `break-lunchhl`: rompimento do intervalo da hora de almoco
- Hipotese: entre as 12:00 e as 13:30 NY a liquidez cai e o preco comprime-se num intervalo. A tarde volta o fluxo
  institucional (e os desequilibrios do fecho), e a saida desse intervalo comprimido tende a ter seguimento
  (compressao -> expansao). Diferente do opening range (ja testado): e um intervalo do meio do dia.
- Nivel `lunchhl`: maxima e minima das velas das 12:00 ate a vela das 13:25 (RTH), activas a partir das 13:30.
- Entrada/stop/alvo: jogada `break` existente, parametros por defeito (tp 2R, stop 0.5 ATR), sessao rth.
- Comando: `python run.py --play break --levels lunchhl`

### Ideia 5 - `gapgo-pdc`: seguir os gaps de abertura GRANDES
- Hipotese (ja escrita na ideia 1, antes de qualquer resultado): gaps grandes vem de noticias/reavaliacao e tendem
  a continuar em vez de fechar; o mercado a vista confirma a reavaliacao overnight.
- Nivel `pdc` (fecho RTH anterior). Entrada na abertura da vela das 09:30 se |abertura - pdc| / pdc > 0.60%,
  A FAVOR do gap. Stop: metade do gap para tras da entrada (risco = 0.5 x gap). Alvo 2R. Saida no fim da sessao RTH.
  Uma trade por dia. Parametros fixos (0.60%, 0.5 x gap, 2R).
- Comando: `python run.py --play gapgo --levels pdc`

### Ideia 6 - `break-monhl`: rompimento do intervalo de segunda-feira
- Hipotese: a segunda-feira define o "balanco inicial" da semana (posicionamento depois do fim de semana); um
  rompimento desse intervalo mais tarde na semana sinaliza que um lado ganhou e tende a ter seguimento.
  Diferente de pwhl (semana anterior) e pdhl (dia anterior).
- Nivel `monhl`: maxima e minima RTH (09:30-16:00) da segunda-feira, activas de terca as 09:30 ate sexta.
  Se segunda for feriado (sem amplitude), nao ha niveis nessa semana.
- Entrada/stop/alvo: jogada `break` existente, parametros por defeito (tp 2R, stop 0.5 ATR), sessao rth.
- Comando: `python run.py --play break --levels monhl`

## 2026-11-16 (registadas pelo Claude ao mudar o foco para prazo mais longo; corridas uma vez, sem afinar)
- **trend-sma100-d** (diario): long acima da media de 100 dias, fora abaixo. Hipotese: tendencia de medio prazo
  nos indices (literatura de trend following). Stop 3 ATR(14), sem alvo.
- **rsi2-dip-d** (diario): long quando RSI(2) < 10 e fecho > media de 200 dias; sai quando fecha acima da media de 5.
  Hipotese: compra de quedas curtas em tendencia de alta (Connors). Stop 3 ATR, max 10 dias.
- **donchian20-d** (diario): rutura de 20 dias long/short, saida no canal de 10 (tartarugas). Stop 3 ATR.

## 2026-11-16 (Claude, a pedido do Antonio: mais trades, 2-3 por semana) - registadas antes de correr
- **rsi2-dip-4h** (4h): RSI(2) < 10 e fecho > media de 200 velas -> long; sai acima da media de 5. Stop 3 ATR, max 30 velas.
- **ibs-dip-d** (diario): IBS < 0.2 e fecho > media de 200 dias -> long; sai com IBS > 0.7. Stop 3 ATR, max 10 dias.
- **down3-d** (diario): 3 fechos seguidos em queda, acima da media de 200 -> long; sai ao fechar acima do maximo anterior.

## 2026-11-17 - sessao 1 (3 ideias; total de ideias do agente ate agora: 15; hoje: 3 de 8) - registadas antes de correr
Objetivo: mais trades por ano e POUCO correlacionadas com as compras de quedas (rsi2/ibs/down3). Duas sao efeitos de
calendario/horario documentados na literatura (nao dependem de olhar para graficos), a terceira e outra forma de comprar quedas.
Parametros fixos, sem grelhas. Criterio oficial: run_swing.py (>= 60 trades por indice, meanR > 0 nos 3, t junto >= 3.0, CFD).

### Ideia 13 - `tom-d`: efeito de viragem do mes (turn of the month)
- Hipotese: os indices sobem mais no ultimo dia util do mes e nos 3 primeiros do mes seguinte (entradas de salarios,
  planos de pensoes e fundos que investem no inicio do mes; Lakonishok-Smidt 1988, McConnell-Xu 2008). Nao depende de quedas.
- Entrada: long na abertura do ultimo dia util do mes (sinal no fecho do dia anterior, calendario de dias uteis seg-sex,
  conhecido com antecedencia; sem calendario de feriados).
- Saida: no fecho do 3.o dia util do mes seguinte. Stop 3 ATR(14) diario, sem alvo, max 6 dias.
- Timeframe: diario (dia CME). Long-only. ~12 trades por ano por indice.

### Ideia 14 - `overnight-us-1h`: deriva da noite nos indices dos EUA
- Hipotese: quase todo o retorno historico das acoes dos EUA acontece entre o fecho e a abertura (Cliff-Cooper-Gulen
  "Return differences between trading and non-trading hours"; Lou-Polk-Skouras 2019 "A tug of war"). Comprar ao fecho
  e vender a abertura captura isso. Muitas trades (~250 por ano por indice); risco: financiamento de 1 noite do CFD.
- Entrada: long na abertura da vela de 1h das 16:00 NY (sinal no fecho da vela das 15:00).
- Saida: no fecho da vela das 08:00 NY (09:00), antes da abertura do cash. Stop 3 ATR(14) de 1h, sem alvo, max 24 velas.
- Timeframe: 1h, horas de Nova Iorque: so faz sentido para NQ/S&P/Dow (nao entra na carteira de outros indices).

### Ideia 15 - `double7-d`: comprar o minimo de 7 dias em tendencia de alta
- Hipotese: reversao de curto prazo em indices em tendencia (Connors "Double 7s"): um fecho no minimo de 7 dias
  acima da media de 200 tende a recuperar. Outra forma de comprar quedas (pedido no CLAUDE.md), sinal diferente do RSI/IBS.
- Entrada: long na abertura seguinte quando o fecho e o mais baixo dos ultimos 7 fechos e fecho > media de 200 dias.
- Saida: quando o fecho e o mais alto dos ultimos 7 fechos. Stop 3 ATR(14), sem alvo, max 10 dias.
- Timeframe: diario. Long-only.
- Nota de implementacao (antes de correr): como em todas as ideias do motor, se o stop for tocado e o sinal continuar
  ligado, o motor volta a entrar na vela seguinte (overnight: na mesma noite; tom-d: dentro da mesma janela). E raro com stop de 3 ATR.

## 2026-11-17 - sessao 2 (3 ideias; total de ideias do agente ate agora: 18; hoje: 6 de 8) - registadas antes de correr
Objetivo: sinais DIFERENTES das compras de quedas por RSI/IBS (a carteira precisa de trades pouco correlacionadas).
Uma e de calendario (opcoes), uma de volatilidade e uma de reversao semanal (horizonte diferente). Parametros fixos, sem grelhas.
Criterio oficial: run_swing.py (>= 60 trades por indice, meanR > 0 nos 3, t junto >= 3.0, CFD). Depois `--period pre` como confirmacao.
Nota de dados: as velas diarias tem uma vela de domingo (fim de semana, precos parados). Os sinais de semana/NR7 sao
calculados so com velas de segunda a sexta; a vela de domingo herda a posicao de sexta.

### Ideia 16 - `opex-week-d`: semana de vencimento das opcoes mensais
- Hipotese: os indices dos EUA sobem mais na semana que acaba na 3.a sexta-feira do mes (vencimento mensal de opcoes).
  Explicacao conhecida: os market makers, longos em opcoes, recompram a cobertura a medida que o vencimento se aproxima
  (Stivers & Sun 2013, "Returns and option activity over the option-expiration week"). Calendario, nao depende de quedas.
- Entrada: long na abertura do 1.o dia util da semana de vencimento (sinal no fecho do dia anterior; calendario seg-sex).
- Saida: no fecho da 3.a sexta-feira do mes. Stop 3 ATR(14) diario, sem alvo, sem max (a janela tem 5 dias).
- Timeframe: diario. Long-only. ~12 trades por ano por indice.

### Ideia 17 - `nr7-up-d`: dia mais estreito de 7 em tendencia de alta
- Hipotese: depois de um dia de amplitude muito pequena (o mais estreito dos ultimos 7, NR7) a volatilidade volta a subir
  (Crabel 1990); em tendencia de alta (fecho > media de 200) a expansao tende a ser para cima. Sinal de calma, nao de queda.
- Entrada: long na abertura seguinte quando a amplitude do dia e menor que a de cada um dos 6 dias anteriores e fecho > media de 200.
- Saida: no fecho do 5.o dia de semana depois do sinal (um novo NR7 prolonga a janela). Stop 3 ATR(14), sem alvo.
- Timeframe: diario. Long-only.

### Ideia 18 - `week-rev-d`: reversao semanal
- Hipotese: reversao de curto prazo ao horizonte de 1 semana (Lehmann 1990, Jegadeesh 1990): depois de uma semana em
  queda, em tendencia de alta (fecho > media de 200), a semana seguinte tende a ser positiva. Horizonte diferente do RSI(2)/IBS (diario).
- Entrada: no fecho de sexta, se o fecho de sexta < fecho do ultimo dia da semana anterior e fecho > media de 200,
  long na abertura seguinte. Saida no fecho da sexta seguinte (se a condicao se repetir, mantem). Stop 3 ATR(14), sem alvo.
- Timeframe: diario. Long-only. ~15-20 trades por ano por indice.

## 2026-11-17 - sessao 3 (1 ideia; total de ideias do agente ate agora: 19; hoje: 7 de 8) - registada antes de correr
Objetivo: a carteira so tem compras (long) de quedas; os meses maus sao quedas em tendencia (2020, 2022).
Uma ideia do lado VENDEDOR, so em tendencia de baixa, daria trades pouco correlacionadas. So 1 ideia nesta sessao
(nao ha outra com hipotese forte e trades suficientes; nao vale a pena gastar o limite).
Verificacao de frequencia (contagem de sinais, sem olhar a resultados): a versao diaria teria ~20 sinais por indice
em 2019-2024 (< 60, nao pode passar), por isso regista-se so a versao 4h (~200 sinais por indice).

### Ideia 19 - `rsi2-pop-short-4h`: vender subidas curtas em tendencia de baixa (4h)
- Hipotese: em tendencia de baixa as subidas curtas e fortes (short covering, "bear market rallies") tendem a falhar e
  o preco volta a cair (reversao de curto prazo, espelho do Connors RSI(2) do lado curto). Diversifica a carteira
  (so vende quando os indices estao abaixo da media longa, que e quando as compras de quedas perdem).
- Expectativa honesta: baixa. A versao long em 4h (rsi2-dip-4h) deu ~0R e os indices tem deriva para cima.
- Entrada: short na abertura da vela seguinte quando RSI(2) > 90 e fecho < media de 200 velas de 4h.
- Saida: quando o fecho fica abaixo da media de 5 velas. Stop 3 ATR(14) de 4h, sem alvo, max 30 velas.
- Timeframe: 4h, todas as sessoes. Short-only. Parametros fixos (os mesmos do rsi2-dip-4h, espelhados).

## 2026-11-17 - sessao 4 (1 ideia; total de ideias do agente ate agora: 20; hoje: 8 de 8) - registada antes de correr
Objetivo: a carteira so compra quedas ACIMA da media de 200 dias; quando os indices estao abaixo dela fica parada
(2020, 2022). Uma compra de quedas so ABAIXO da media de 200 da trades noutros meses (pouco correlacionadas por construcao).
Verificacao de frequencia (contagem de sinais, sem olhar a resultados, dev 2019-2024): RSI(2) < 10 abaixo da media
de 200 da ~28 sinais por indice (pouco); IBS < 0.2 abaixo da media de 200 da 50 (NQ), 57 (S&P), 63 (Dow).
Regista-se a versao IBS, com os MESMOS parametros do ibs-dip-d (so muda o lado da media). Fica abaixo de 60 trades no NQ,
por isso quase de certeza nao passa no criterio oficial; so pode entrar na carteira pela outra regra do CLAUDE.md
(positiva nos 3 dos EUA em 2012-2018 e em 2019-2024). Se nao for, fica reprovada.

### Ideia 20 - `ibs-bear-d`: comprar quedas curtas em tendencia de BAIXA
- Hipotese: a reversao de curto prazo e mais forte quando a volatilidade e alta, porque quem da liquidez exige mais
  premio (Nagel 2012, "Evaporating liquidity"; Avramov-Chordia-Goyal 2006). Abaixo da media de 200 a volatilidade e alta,
  por isso um fecho perto do minimo do dia (IBS baixo) deve recuperar no(s) dia(s) seguinte(s). Risco conhecido:
  quedas em cascata (marco 2020); o stop de 3 ATR limita.
- Entrada: long na abertura seguinte quando IBS < 0.2 e fecho < media de 200 dias.
- Saida: quando IBS > 0.7. Stop 3 ATR(14), sem alvo, max 10 dias.
- Timeframe: diario. Long-only. Parametros fixos (iguais ao ibs-dip-d).

## 2026-11-18 - sessao 1 (1 ideia; total de ideias do agente ate agora: 21; hoje: 1 de 8) - registada antes de correr
Objetivo: mais trades por semana com um mecanismo diferente das compras de quedas por IBS/RSI (horizonte de 1 dia,
ancorado no dia da semana). So 1 ideia nesta sessao: as outras que pensei (IBS/RSI em 4h, quedas grandes, dias antes
de feriados) ou repetem o que ja deu ~0R ou tem trades a menos; nao vale a pena gastar o limite.
Verificacao de frequencia (contagem de sinais, sem olhar a resultados, dev 2019-2024): segunda-feira a fechar abaixo
de sexta da ~115 (NQ), 120 (S&P), 131 (Dow) sinais; com filtro de media de 200 so 67-85. Regista-se SEM filtro de
tendencia (mais trades e e nas fases de volatilidade alta que a reversao e mais forte, Nagel 2012).

### Ideia 21 - `turnaround-tue-d`: comprar a terca depois de uma segunda em queda
- Hipotese: efeito de segunda-feira / "turnaround Tuesday" (French 1980; Abraham & Ikenberry 1994: a segunda tende a
  ser fraca e, quando cai, a terca recupera; vendas de pequenos investidores a segunda, depois revertidas).
  Horizonte de 1 dia, ancorado no calendario: deve dar trades em semanas diferentes das do IBS/RSI(2).
- Expectativa honesta: baixa a media. Efeitos de calendario ja testados (tom-d, opex-week-d) deram ~0R em 2019-2024.
- Entrada: no fecho de segunda (dia CME, seg-sex), se fecho de segunda < fecho de sexta -> long na abertura seguinte.
- Saida: no fecho de terca (posicao so durante 1 dia). Stop 3 ATR(14) diario, sem alvo.
- Timeframe: diario. Long-only. Sem filtro de tendencia. Parametros fixos (stop igual as outras ideias diarias).

## 2026-11-18 - sessao 2 (1 ideia; total de ideias do agente ate agora: 22; hoje: 2 de 8) - registada antes de correr
Objetivo: um sinal de compra que NAO coincida com os da carteira. Todas as compras atuais (RSI(2), IBS, down3, IBS abaixo
da media) entram quando o dia FECHA FRACO. Esta entra quando o dia fecha FORTE depois de um novo minimo (dia de reversao),
por isso a sobreposicao com a carteira deve ser pequena. So 1 ideia: as outras que pensei (Bollinger sem filtro ~22-27
sinais, conjuntos de IBS/RSI em 4h, overnight condicionado) ou tem trades a menos ou repetem o que ja deu ~0R.
Verificacao de frequencia (contagem de sinais, sem olhar a resultados, dev 2019-2024): 54 (NQ), 58 (S&P), 58 (Dow);
com filtro de media de 200 so 30-38. Regista-se SEM filtro de tendencia. Fica abaixo de 60 trades, por isso quase de
certeza nao passa no criterio oficial; so pode entrar na carteira pela outra regra do CLAUDE.md (positiva nos 3 dos EUA
em 2012-2018 e em 2019-2024) e se melhorar a carteira. Se nao, fica reprovada.

### Ideia 22 - `keyrev-d`: dia de reversao depois de um novo minimo de 10 dias
- Hipotese: um dia que faz um minimo novo de 10 dias (vendas forcadas / stops) mas fecha ACIMA do fecho anterior mostra
  que os compradores absorveram a venda (capitulacao seguida de procura; padrao "key reversal" classico, e o premio de
  liquidez de Nagel 2012 pago a quem compra nas vendas forcadas). Espera-se continuacao para cima nos dias seguintes.
- Expectativa honesta: baixa a media. Padroes de velas tem pouca evidencia academica; poucas trades.
- Entrada: no fecho do dia d (dia CME, so seg-sex), se minimo(d) < minimo dos 10 dias anteriores e fecho(d) > fecho(d-1)
  -> long na abertura seguinte.
- Saida: no fecho do 5.o dia de semana depois do sinal (um novo sinal prolonga a janela). Stop 3 ATR(14) diario, sem alvo.
- Timeframe: diario. Long-only. Sem filtro de tendencia. Parametros fixos (stop igual as outras ideias diarias).

## 2026-11-18 - sessao 3 (1 ideia; total de ideias do agente ate agora: 23; hoje: 3 de 8) - registada antes de correr
Objetivo: a carteira compra quedas de 1-3 dias (RSI(2), IBS, down3). Nos anos de subida forte e calma (2017, 2021, 2023-24)
essas quedas curtas quase nao aparecem. Esta ideia compra recuos de 1-3 SEMANAS dentro de uma tendencia forte (horizonte mais
longo, outro momento de entrada). So 1 ideia: as outras que pensei (vender subidas em baixa no diario, dias antes de feriados,
fim de mes por rebalanceamento de fundos) ou repetem algo que deu negativo ou tem trades a menos.
Verificacao de frequencia (contagem de sinais, sem olhar a resultados, dev 2019-2024): fecho a cruzar abaixo da media de 20
com medias alinhadas da 46 (NQ), 45 (S&P), 48 (Dow); a versao com a media de 50 da 37-40. Regista-se a versao da media de 20
(mais trades). Fica abaixo de 60 trades, por isso quase de certeza nao passa no criterio oficial; so pode entrar na carteira
pela outra regra do CLAUDE.md (positiva nos 3 dos EUA em 2012-2018 e em 2019-2024) e se melhorar a carteira. Se nao, reprovada.

### Ideia 23 - `pullback20-d`: comprar o recuo a media de 20 dias numa tendencia forte
- Hipotese: momentum de serie temporal (Moskowitz, Ooi & Pedersen 2012): tendencias fortes tendem a continuar; um recuo
  ate a media de 20 dias com as medias alinhadas (20 > 50 > 200) e uma pausa (realizacao de lucros), nao uma inversao.
  Comprar o recuo da melhor relacao risco/retorno do que comprar a rutura (donchian20-d deu ~0R).
- Expectativa honesta: baixa a media. Seguir tendencias com CFDs deu Sharpe ~0 (historico); aqui so long e trades curtas.
- Entrada: no fecho do dia d (dia CME, so seg-sex), se fecho(d) < media20(d) e fecho(d-1) >= media20(d-1) e
  media20 > media50 > media200 -> long na abertura seguinte.
- Saida: no primeiro fecho acima do maior fecho dos 10 dias anteriores (a tendencia retomou). Stop 3 ATR(14) diario,
  sem alvo, maximo 20 dias.
- Timeframe: diario. Long-only. Parametros fixos (stop igual as outras ideias diarias; 10 e 20 dias sao os valores
  classicos, nao afinados).

## 2026-11-18 - sessao 4 (1 ideia; total de ideias do agente ate agora: 24; hoje: 4 de 8) - registada antes de correr
Objetivo: todas as compras da carteira entram em QUEDAS; nas subidas calmas a carteira fica parada. Esta ideia entra
precisamente nesses dias (novo maximo de 10 dias com volatilidade baixa), por isso a sobreposicao e quase nula.
So 1 ideia: a outra que pensei (comprar depois de um dia de choque, amplitude > 2x ATR a fechar em queda) da 51-93
sinais mas 70-80% coincidem com dias em que a carteira ja esta comprada; nao acrescenta nada.
Verificacao de frequencia e sobreposicao (contagem de sinais, sem olhar a resultados, dev 2019-2024): 86 (NQ), 105 (S&P),
88 (Dow); so 2-3% dos sinais caem em dias em que rsi2-dip-d/ibs-dip-d/down3-d/ibs-bear-d estao em posicao.
Diferente do donchian20-d (reprovado): so long, so em tendencia de alta (media de 200) e volatilidade baixa, saida por tempo.

### Ideia 24 - `calmhigh-d`: comprar um novo maximo de 10 dias numa subida calma
- Hipotese: momentum de serie temporal (Moskowitz, Ooi & Pedersen 2012) e retornos geridos pela volatilidade (Moreira &
  Muir 2017: com volatilidade baixa o retorno por unidade de risco dos indices e maior). Um maximo novo numa subida calma
  vem de compra continua (fundos, recompras), nao de um pico de fecho de shorts, e tende a continuar alguns dias.
- Expectativa honesta: baixa. Nos indices o curto prazo costuma reverter (por isso as compras de quedas funcionam);
  donchian20-d deu ~0R.
- Entrada: no fecho do dia d (dia CME, so seg-sex), se fecho(d) > maior fecho dos 10 dias anteriores e fecho(d-1) nao o era
  (primeiro dia do maximo novo), fecho(d) > media de 200 dias, e media do true range de 5 dias < media do true range de 50
  dias -> long na abertura seguinte.
- Saida: no fecho do 5.o dia de semana depois do sinal (um novo sinal prolonga a janela). Stop 3 ATR(14) diario, sem alvo.
- Timeframe: diario. Long-only. Parametros fixos (10 dias e 5 dias iguais as ideias anteriores; 5/50 sao a medida curta/longa
  de volatilidade mais comum; stop igual as outras ideias diarias).

## 2026-11-18 - sessao 5 (1 ideia; total de ideias do agente ate agora: 25; hoje: 5 de 8) - registada antes de correr
Objetivo (TODO: modo ideias com foco 1h/4h): um sinal em 1h que NAO dependa do preco, para nao coincidir com as compras
de quedas da carteira, e com stops de 1h (cabem num MNQ). Efeitos de CALENDARIO conhecidos com antecedencia.
So 1 ideia nesta sessao (outra sessao correu C14-C20 em paralelo; nao quero gastar o limite da noite).
Verificacao de frequencia (contagem de sinais, sem olhar a resultados): dev 2019-2024: 104 (NQ), 104 (S&P), 104 (Dow);
2012-2018: 118, 118, 90 (os dados do Dow comecam mais tarde).
Diferente do tom-d (viragem do mes, reprovado) e do overnight-us-1h (todas as noites, reprovado): so ~17 janelas por ano,
ligadas a eventos especificos.

### Ideia 25 - `fomc-holiday-1h`: long antes do FOMC e na vespera de feriados
- Hipotese: (a) deriva antes do FOMC (Lucca & Moench 2015, Journal of Finance): o S&P subiu em media ~0.5% nas 24h antes
  do comunicado programado do FOMC (1994-2011), explicado por premio de risco antes do anuncio; (b) efeito vespera de
  feriado (Ariel 1990; Lakonishok & Smidt 1988): o ultimo dia de bolsa antes de um feriado rende varias vezes um dia normal
  (fecho de posicoes curtas, otimismo, pouca oferta). Os dois juntos dao ~17 trades por ano por indice.
- Expectativa honesta: baixa a media. A deriva pre-FOMC enfraqueceu depois de 2015 (estudos posteriores) e o efeito
  vespera de feriado tambem diminuiu desde que foi publicado.
- Entrada: (a) long as 14:00 NY do dia de bolsa anterior ao comunicado do FOMC (sinal no fecho da vela de 1h das 13:00);
  (b) long as 16:00 NY do dia anterior a vespera de feriado da NYSE (sinal no fecho da vela das 15:00).
- Saida: (a) as 14:00 NY do dia do comunicado (antes do anuncio); (b) as 16:00 NY da vespera do feriado. Stop 3 ATR(14) de 1h,
  sem alvo.
- Datas: reunioes PROGRAMADAS do FOMC 2012-2026 (lista fixa em sr/swing_ideas.py); feriados da NYSE por regras fixas
  (Ano Novo, MLK, Presidents, Sexta-feira Santa, Memorial, Juneteenth desde 2022, 4 de julho, Labor, Thanksgiving, Natal).
- Timeframe: 1h, horas de Nova Iorque. Long-only. Parametros fixos (nenhum por afinar; stop igual ao overnight-us-1h).

## 2026-11-18 - sessao 6 (1 ideia; total de ideias do agente ate agora: 26; hoje: 6 de 8) - registada antes de correr
Objetivo (FOCO ATUAL): 1h com stop que caiba em 1 MNQ a 1% e mais trades por semana no NQ.
Pensei tambem em comprar a abertura europeia (02:00-04:00 NY) depois de um dia de queda nos EUA ("overnight drift",
Boyarchenko, Larsen & Whelan 2023), mas os proprios autores (Liberty Street Economics, julho de 2026, "The Disappearing
Overnight Drift") mostram que o efeito desapareceu desde 2021 no S&P, Nasdaq e Dow; o nosso dev e 2019-2024. Nao a registo
(seria gastar um teste numa ideia que ja se sabe morta) e o overnight-us-1h ja reprovou.
Verificacao de frequencia (contagem de sinais, sem olhar a resultados): dev 2019-2024: 327 (NQ), 320 (S&P), 286 (Dow);
2012-2018: 561, 544, 339. Stop mediano no NQ (dev) ~128 pontos = ~256 USD por MNQ: cabe numa conta de 50 000 USD.
Sobreposicao: ~44% dos dias de sinal no NQ caem em dias em que a carteira diaria (C20) ja esta comprada (com 1 trade por
indice isso tira algumas trades a uma das duas).

### Ideia 26 - `flush-1h`: comprar uma vela de 1h de queda violenta a meio da sessao, em tendencia de alta
- Hipotese: reversao de curto prazo como pagamento por fornecer liquidez (Nagel 2012, "Evaporating Liquidity"; Grossman &
  Miller 1988): uma hora de venda forcada (stops, margens, ordens grandes) empurra o preco para baixo do valor e quem compra
  e pago com uma recuperacao parcial nas horas seguintes. Em tendencia de alta os vendedores forcados sao a excecao, nao
  o inicio de uma queda. E a mesma logica das compras de quedas diarias que funcionam (ibs-dip-d, rsi2-dip-d), em 1h.
- Expectativa honesta: baixa a media. Em 1m/5m as reversoes junto a niveis nao sobreviveram (#1-#4, #9-#12) e o
  rsi2-dip-4h deu ~0R; a diferenca aqui e exigir uma vela anormal (> 2x ATR) e segurar ~6 horas com stop largo.
- Entrada: no fecho de uma vela de 1h (horas de Nova Iorque) que comeca entre as 10:00 e as 14:00 (sessao cash, sem a
  vela da abertura), se: amplitude (maximo - minimo) > 2 x ATR(14) de 1h, fecho < abertura, fecho no quarto inferior da
  vela ((fecho - minimo) / (maximo - minimo) < 0.25), e fecho > media das ultimas 4600 velas de 1h (~200 dias de
  negociacao, filtro de tendencia). Long na abertura da vela seguinte.
- Saida: no fecho da 6.a vela de 1h depois do sinal (um novo sinal prolonga a janela). Stop 3 ATR(14) de 1h, sem alvo.
- Timeframe: 1h. Long-only. Parametros fixos (2x ATR = vela anormal; 0.25 = quarto inferior, como o IBS < 0.2-0.25
  classico; 6 horas = resto da sessao e inicio da noite; stop igual as outras ideias de 1h).

## 2026-11-18 - sessao 7 (1 ideia; total de ideias do agente ate agora: 27; hoje: 7 de 8) - registada antes de correr
Objetivo (FOCO ATUAL): stops que caibam em 1 MNQ a 1% sem perder a unica vantagem que temos (comprar quedas no diario).
O IBS classico (Pagonidis 2014; estudos em SPY/QQQ) e medido na sessao CASH (09:30-16:00) e a compra e feita ao fecho
das 16:00. O nosso ibs-dip-d (#26) usa o dia CME (18:00-17:00, inclui a noite) e entra as 18:00 com stop de 3 ATR diarios
(1 MNQ precisa de ~120 mil USD). Aqui: o mesmo efeito, medido como na literatura, com stop de 1h.
Verificacao de frequencia (contagem de dias de sinal, sem olhar a resultados): dev 2019-2024: 197 (NQ), 191 (S&P),
183 (Dow); 2012-2018: 200, 204, 142. Stop mediano no NQ (dev) ~139 pontos = ~280 USD por MNQ.
Sobreposicao: alta com ibs-dip-d (mesmo efeito); se passar, entra NO LUGAR do ibs-dip-d no NQ, nao em cima dele.

### Ideia 27 - `ibs-cash-1h`: IBS da sessao cash, comprar ao fecho das 16:00, stop de 1h
- Hipotese: reversao de curto prazo nos indices (fecho perto do minimo do dia -> subida nos dias seguintes), documentada
  na sessao cash; ao medir na sessao cash e entrar ao fecho, o sinal fica mais limpo e o stop de 1h cabe em 1 MNQ.
- Expectativa honesta: media. O efeito diario e real mas pequeno (+0.05 a +0.2R); com stop mais curto (3 ATR de 1h, ~1/2
  do ATR diario) as noites com gap podem tocar o stop mais vezes e comer a vantagem.
- Entrada: no fecho da vela de 1h das 15:00 NY (= 16:00), se IBS da sessao de hoje < 0.2 e fecho > media dos ultimos 200
  fechos das 16:00. Sessao = velas de 1h das 09:00 as 15:00 NY (09:00-16:00; a vela das 09:00 inclui 30 min de
  pre-abertura, aproximacao). Long na abertura da vela das 16:00.
- Saida: no fecho da vela das 15:00 (16:00) de um dia com IBS > 0.7; ou ao fim de 115 velas de 1h (~5 dias). Stop 3 ATR(14)
  de 1h na vela de sinal, sem alvo.
- Timeframe: 1h. Long-only. Parametros fixos (0.2 / 0.7 / media 200 iguais ao ibs-dip-d; stop igual as outras ideias de 1h).

## 2026-11-18 - sessao 8 (1 ideia; total de ideias do agente ate agora: 28; hoje: 8 de 8) - registada antes de correr
Objetivo (FOCO ATUAL): stops que caibam em 1 MNQ a 1%. O #42 (ibs-cash-1h) mostrou que medir o IBS na sessao cash e
comprar as 16:00 com stop de 1h mantem a vantagem do diario no NQ. Aqui faz-se o mesmo ao rsi2-dip-d (#23), cujo stop de
3 ATR diarios tambem nao cabe num MNQ. E a ultima ideia que o limite da noite permite (8 de 8).
Verificacao de frequencia (contagem de sinais, sem olhar a resultados): dias com RSI(2) < 10 acima da media de 200 fechos
das 16:00, dev 2019-2024: 102 (NQ), 112 (S&P), 124 (Dow); entradas novas (primeiro dia de cada sequencia): 63, 63, 61.
2012-2018: 69, 70, 51. Fica perto dos 60 trades: pode reprovar por poucas trades.
Sobreposicao: 56-68% dos dias de sinal caem em dias em que o ibs-cash-1h ja esta comprado (mesmo efeito de reversao).
Se passar, entra NO LUGAR do rsi2-dip-d no NQ, nao em cima dele.

### Ideia 28 - `rsi2-cash-1h`: RSI(2) de Connors nos fechos das 16:00, stop de 1h
- Hipotese: reversao de curto prazo nos indices (Connors & Alvarez 2009, "Short Term Trading Strategies That Work": RSI(2)
  < 10 acima da media de 200 em SPY/QQQ, medido nos fechos da sessao cash). Medir como na literatura e entrar ao fecho
  das 16:00 deve manter a vantagem do rsi2-dip-d com um stop de 1h (~1/2 do ATR diario).
- Expectativa honesta: media a baixa. A vantagem do rsi2-dip-d e pequena (t +0.89 no dev); com stop mais curto as noites
  com gap podem tocar o stop mais vezes. Poucas trades.
- Entrada: no fecho da vela de 1h das 15:00 NY (= 16:00): serie dos fechos das 16:00; se RSI(2) dessa serie < 10 e fecho
  das 16:00 > media dos ultimos 200 fechos das 16:00 -> long na abertura da vela das 16:00.
- Saida: no fecho das 16:00 de um dia em que o fecho > media dos ultimos 5 fechos das 16:00; ou ao fim de 115 velas de 1h
  (~5 dias). Stop 3 ATR(14) de 1h na vela de sinal, sem alvo.
- Timeframe: 1h. Long-only. Parametros fixos (RSI(2) < 10, media 200, media 5 iguais ao rsi2-dip-d e a Connors; 115 velas e
  stop iguais ao ibs-cash-1h).

## 2026-11-18 Crypto (Claude, a pedido do Antonio: so crypto a partir de agora) - registadas antes de correr
Hipotese: em crypto o momentum/tendencia e o efeito com mais evidencia; spot na Kraken so permite long.
- **k-donchian20-d**: long ao fechar acima do maximo de 20 dias; sai abaixo do minimo de 10. Stop 3 ATR.
- **k-sma100-d**: long acima da media de 100 dias, fora abaixo. Stop 3 ATR.
- **k-donchian55-4h**: long ao fechar acima do maximo de 55 velas de 4h; sai abaixo do minimo de 20. Stop 3 ATR.
- **k-sma200-4h**: long acima da media de 200 velas de 4h. Stop 3 ATR.
Custos Kraken spot 0.26% por lado + 0.05% slippage. Mercados: BTC, ETH, SOL.

## 2026-11-18 Diagnostico win rate (Claude, a pedido do Antonio: quer win rate alto) - registado antes de correr
Pergunta: quanto win rate se ganha e quanto resultado se perde se a K1 fechar com alvo fixo em vez de deixar correr.
Variantes: as 4 estrategias da K1 iguais (entrada, stop 3 ATR, saida por sinal) + alvo fixo de 1R (k1-tp1) e de 2R (k1-tp2).
Periodo: so dev 2019-2024 (holdout da K1 ja foi visto: nao conta como validacao). E um diagnostico, nao uma ideia nova para operar.

## 2026-11-19 cripto - sessao 1 (4 ideias; ideias cripto testadas antes: ~12 (K1 = 4, 6 compras de quedas, 2 diagnosticos de alvo); hoje: 4 de 12) - registadas antes de correr
Diagnostico previo (so dev 2019-2024, trades da K1 ja conhecidas): 431 das 974 trades da K1 duram <= 1 dia e TODAS perdem
(-0.45R em media): sao "serras" (entra e sai logo). 315 delas sao da k-sma200-4h (cruza a media para cima e para baixo).
Sem as trades curtas o win rate das restantes seria ~44%. Na k-donchian55-4h, 64 trades sao paradas pelo stop no 1.o dia
(3 ATR de 4h e apertado para o ruido da rutura). Trades com BTC abaixo da media de 200 dias: positivas em media, mas 2022 (-50R)
e quase todo desse regime. Daqui saem 4 ideias (parametros fixos, uma mudanca de cada vez contra a K1):
- **#100 k-sma200-4h-persist** (4h): a k-sma200-4h com PERSISTENCIA contra as serras. Hipotese: um cruzamento da media que dura
  um dia inteiro e uma mudanca de tendencia; um que dura 1-2 velas e ruido. Entrada: os ultimos 6 fechos de 4h (1 dia) todos
  acima da media de 200 velas de 4h. Saida: os ultimos 6 fechos todos abaixo. Stop 3 ATR(14) de 4h, sem alvo, sem tempo maximo.
  Espera-se: muito menos trades curtas, win rate a subir de 16% para 30%+, R por trade igual ou maior.
- **#101 k-dc55-4h-btcbull** (4h): a k-donchian55-4h so com ENTRADAS quando o BTC fechou o dia anterior acima da media de 200 dias
  (filtro de regime; as moedas seguem o BTC). Saida igual (fecho abaixo do minimo de 20 velas) e stop 3 ATR(14) de 4h.
  Hipotese: as ruturas em mercado de baixa (2018, 2022) sao subidas de alivio que falham; cortar o pior ano (2022) sem perder muito.
- **#102 k-dc55-4h-wide** (4h): a k-donchian55-4h com stop de 6 ATR(14) de 4h em vez de 3 (~1 dia de volatilidade).
  Hipotese: logo a seguir a uma rutura o preco volta muitas vezes a testar o nivel; 3 ATR de 4h e apanhado por esse ruido.
  Stop mais largo -> menos stops no 1.o dia (win rate maior) e custos menores em R (posicao mais pequena). R por trade vai baixar
  mecanicamente (o mesmo movimento vale menos R): reportar os dois.
- **#103 k-dip-hold-4h** (4h): COMPRAR RECUO DENTRO DA TENDENCIA e segurar 7 dias. Entrada: BTC fechou o dia anterior acima da
  media de 200 dias E a moeda fecha acima da sua media de 600 velas de 4h (~100 dias) E o fecho de 4h e o mais baixo das ultimas
  30 velas (minimo de 5 dias). Saida: ao fim de 42 velas de 4h (7 dias) ou stop de 6 ATR(14) de 4h; sem alvo.
  Hipotese: em regime de alta a cripto sobe em media (deriva forte); comprar um minimo de 5 dias e segurar 7 dias apanha essa
  deriva -> win rate > 50%. Diferente das compras de quedas ja testadas (saiam ao fim de 1-3 dias com ganho medio < custos):
  aqui o tempo de posse e longo para o ganho medio passar bem os ~0.57% de custos. Nota do motor: se o stop for tocado e o
  sinal ainda estiver ativo, o motor volta a entrar (regra comum a todas as ideias).
Fasquia (criterio oficial cripto): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Reportar sempre win rate e R por trade.

## 2026-11-19 cripto - sessao 2 (:30) (4 ideias; ideias cripto testadas antes: 16; hoje: 8 de 20) - registadas antes de correr
Leitura da sessao 1: (a) trend following tem win rate 16-42% porque deixa correr; (b) o filtro BTC > media 200 dias (#101)
apagou 2022 e o stop largo (#102) cortou os stops do 1.o dia (win rate 35% -> 42%); (c) a K1 com alvo de 1R ja dava 49% de win
rate e +0.10R com stop de 3 ATR de 4h. Hipotese central: com o REGIME BTC (so entra em mercado de alta, onde a deriva e para cima)
e STOP LARGO (6 ATR de 4h, ruido nao apanha), um alvo SIMETRICO de 1R deve ganhar mais vezes do que perde (> 50%), porque a deriva
positiva empurra o preco para o alvo antes do stop. O alvo de 1R com stop de 6 ATR de 4h fica a ~6-10% do preco: custos (0.57%)
pesam ~0.07-0.1R, nao matam. Nota do motor: depois de um alvo ou stop, se o sinal ainda estiver ativo o motor volta a entrar na
abertura seguinte (regra comum). Uma mudanca registada de cada vez, parametros fixos (os mesmos ja usados: 55/20, 200, 6, 1R):
- **#104 k-dc55-4h-bw-tp1** (4h): rutura de 55 velas de 4h so com BTC acima da media de 200 dias (= #101) + stop 6 ATR(14) de 4h
  (= #102) + alvo fixo de 1R. Saida tambem ao fechar abaixo do minimo de 20 velas. Espera-se win rate >= 50% e R/trade > 0.
- **#105 k-persist-bw** (4h): #100 (6 fechos de 4h seguidos acima da media de 200 velas; sai com 6 abaixo) so com ENTRADAS
  com BTC acima da media de 200 dias + stop 6 ATR(14) de 4h, sem alvo. Junta as tres mudancas que funcionaram (proximo passo do
  SUMMARY). Espera-se win rate ~35-40% e pior ano bem melhor que o -20.8% da #100.
- **#106 k-persist-bw-tp1** (4h): a #105 com alvo fixo de 1R. Espera-se win rate >= 50%.
- **#107 k-dc20-d-bull-tp1** (diario): rutura de 20 dias (k-donchian20-d: sai abaixo do minimo de 10 dias) so com BTC acima da media
  de 200 dias, stop 3 ATR(14) diario (~ largura de 6-7 ATR de 4h) e alvo fixo de 1R. A mesma hipotese no diario (menos custos por trade).
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Reportar sempre win rate e R por trade, e pior ano/pior mes da carteira.

## 2026-11-19 cripto - sessao 3 (:00) (4 ideias; ideias cripto testadas antes: 20; hoje: 12 de 20) - registadas antes de correr
Leitura das sessoes 1-2: o alvo de 1R sobe o win rate para 54-60% mas corta o ganho por trade de ~+1.7R para ~+0.2-0.3R
(% ao ano cai de ~32% para 3-9%). E o regime BTC deixa a SOL abaixo de 60 trades quando a ideia segura muito tempo.
Duas perguntas desta sessao, uma mudanca de cada vez, parametros fixos:
(1) SAIDA PARCIAL: fechar METADE da posicao no alvo de 1R e passar o stop do resto para o preco de entrada + custos
    (breakeven: o resto ja nao pode perder) e deixar o resto correr ate a saida do sinal. Hipotese: o win rate fica perto do
    da versao com alvo (quase todas as trades que tocam 1R acabam positivas: +0.5R garantido) e o ganho medio sobe muito,
    porque metade apanha as tendencias grandes. Mudanca no motor: run_positions ganha 'partial' (fracao fechada no alvo) e
    'be' (stop do resto para a entrada x (1 + custos) depois do alvo). Regra conservadora: se na vela do alvo o minimo tambem
    toca o breakeven, o resto sai no breakeven nessa vela. Custos cobrados uma vez sobre a posicao inteira (como hoje).
(2) MAIS TRADES: a #107 (rutura de 20 dias + regime BTC + alvo 1R; win rate 60%, +0.28R, pior ano 0%) so falhou por a SOL ter
    57 trades. Proximo passo escrito no SUMMARY: a mesma regra em 4h (sinais ~6x mais frequentes). Rutura de 20/10 velas
    (sistema 1 das Tartarugas), stop 6 ATR(14) de 4h (igual a #102/#104/#106: ~1 dia de volatilidade).
- **#108 k-persist-bw-half** (4h): #105 (6 fechos de 4h acima da media de 200 velas, so entra com BTC > media 200 dias; sai com
  6 fechos abaixo; stop 6 ATR(14) de 4h) + saida parcial: metade em 1R, resto com stop em breakeven ate ao sinal de saida.
  Espera-se win rate ~45-55% e R/trade entre +0.22 (#106) e +1.70 (#105). Risco conhecido: #105 tinha 31-42 trades por moeda
  (sem re-entradas depois do alvo) -> provavelmente REPROVADA por trades; corre-se na mesma para medir o efeito da saida parcial.
- **#109 k-dc20-4h-bw-tp1** (4h): long ao fechar acima do maximo das 20 velas de 4h anteriores, so com BTC > media 200 dias
  (dia anterior fechado); sai ao fechar abaixo do minimo das 10 velas anteriores; stop 6 ATR(14) de 4h; alvo fixo 1R.
  Espera-se win rate >= 50%, R/trade > 0 e >= 60 trades na SOL.
- **#110 k-dc20-4h-bw-half** (4h): #109 com saida parcial (metade em 1R, resto em breakeven ate ao fecho abaixo do minimo de 10).
  Compara diretamente alvo inteiro vs parcial nas mesmas entradas.
- **#111 k-dc20-4h-bw-be** (4h): #109 SEM alvo, mas com o stop passado para breakeven (entrada + custos) quando o preco toca +1R.
  Mede o efeito do breakeven sozinho (pedido do Antonio: medir alvo parcial e breakeven separados). Espera-se win rate mais baixo
  que #109 (trades que voltam a zero contam como nao-ganhas) mas R/trade maior.
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Reportar sempre win rate e R por trade, pior ano e pior mes da carteira.

## 2026-11-19 cripto - sessao 4 (:30) (4 ideias; ideias cripto testadas antes: 24; hoje: 16 de 20) - registadas antes de correr
Leitura das sessoes 1-3: a melhor combinacao de win rate e resultado e a #107 (rutura de 20 dias no DIARIO + BTC > media 200 dias +
stop 3 ATR(14) diario + alvo 1R: win rate 60%, +0.28R, pior ano 0%), que so falhou por a SOL ter 57 trades (< 60). Em 4h a mesma
regra piora (saida de 10 velas de 4h curta demais). O win rate alto vem do alvo de 1R com stop largo em regime de alta e das
RE-ENTRADAS depois do alvo (o motor volta a entrar na abertura seguinte se o sinal ainda estiver ativo: regra comum).
Esta sessao fica no DIARIO (stop 3 ATR(14) diario, ~10-15% do preco: custos 0.57% pesam ~0.05R) e testa 3 formas de ter mais
trades com o mesmo mecanismo, e 1 de ganhar mais por trade com as mesmas entradas. Parametros fixos ja usados (20/10, 100, 200, 3, 1R):
- **#112 k-dc20-d-own-tp1** (1d): #107 com o regime da PROPRIA moeda em vez do BTC: so entra se a moeda fechou o dia anterior
  acima da sua media de 200 dias. Entrada: fecho acima do maximo dos 20 dias anteriores; saida: fecho abaixo do minimo dos 10
  dias anteriores; stop 3 ATR(14) diario; alvo 1R. Hipotese: o momentum que conta e o da propria moeda (a SOL teve tendencias
  proprias em 2021 e 2023 com o BTC ainda abaixo da media); mais trades na SOL, mesmo win rate. Risco: filtra menos 2022.
- **#113 k-sma100-d-bull-tp1** (1d): BRACKETS DE 1R DENTRO DA TENDENCIA. Entra quando a moeda fecha acima da media de 100 dias
  e o BTC fechou o dia anterior acima da media de 200 dias; sai ao fechar abaixo da media de 100 dias; stop 3 ATR(14) diario;
  alvo 1R; enquanto a tendencia durar o motor volta a entrar depois de cada alvo. Hipotese: em regime de alta a cripto tem
  deriva positiva forte; uma aposta simetrica (alvo = stop) com deriva a favor ganha mais de 50% das vezes; muitos mais
  trades que a rutura (cada dia de tendencia pode gerar nova entrada). Espera-se win rate >= 55%, R/trade +0.1 a +0.3.
- **#114 k-pb-d-bull-tp1** (1d): RECUO DENTRO DA TENDENCIA com alvo. Entra quando o BTC fechou o dia anterior acima da media de
  200 dias E a moeda fecha acima da media de 100 dias E o fecho e mais baixo que todos os 5 fechos anteriores (recuo de 1 semana).
  Saida por sinal: fecho acima do maximo dos 20 dias anteriores (tendencia retomada); stop 3 ATR(14) diario; alvo 1R.
  Hipotese: comprar mais barato dentro da tendencia (pedido do Antonio) e esperar o alvo de 1R (~10-15%) em vez de sair
  ao fim de 1-3 dias como as compras de quedas ja reprovadas (essas tinham ganho medio < custos).
- **#115 k-dc20-d-own-be** (1d): as entradas da #112 SEM alvo, com o stop passado para breakeven (entrada + custos) quando o
  preco toca +1R; sai ao fechar abaixo do minimo de 10 dias. Mede, nas mesmas entradas, o lado "mais % ao ano" (win rate
  esperado ~35-45%, R/trade maior). Serve para o Antonio ver a troca win rate vs resultado com numeros.
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Reportar sempre win rate e R por trade, pior ano e pior mes da carteira.
Nota: com qualquer filtro de media de 200 dias o pre 2017-18 fica quase vazio (os dados comecam em 2017-08; a media so existe
a partir de ~2018-03, ja em mercado de baixa). Isto e conhecido antes de correr.

## 2026-11-19 cripto - sessao 5 (:00) (ate 4 ideias; ideias cripto testadas antes: 28; hoje: 16 de 20 antes desta sessao) - registadas antes de correr
Leitura das sessoes 1-4: a #113 (moeda acima da media de 100 dias + BTC acima da media de 200 dias, alvo 1R = stop 3 ATR(14) diario,
volta a entrar depois de cada alvo enquanto a tendencia dura) e a unica com win rate > 50%, ~+10%/ano e nenhum ano negativo no
dev (247 trades, t +4.78, confirmacao 4/5). Mecanismo: aposta simetrica com deriva positiva a favor. Duas perguntas, uma mudanca
de cada vez contra a #113, parametros fixos ja usados no projeto (100, 200, 600 = 100 dias em 4h, 6 ATR de 4h, 1R).
Primeiro lote (2 ideias); o segundo lote (ate 2) so e registado depois de ler estes resultados, tambem antes de correr.
- **#116 k-sma100-d-b100-tp1** (1d): a #113 com o regime do BTC MAIS RAPIDO: BTC fechou o dia anterior acima da sua media de
  100 dias (em vez de 200). Resto igual (entra: moeda fecha acima da media de 100 dias; sai: fecha abaixo; stop 3 ATR(14) diario;
  alvo 1R; volta a entrar). Hipotese: a media de 200 dias liga tarde nas recuperacoes (2019 T2, 2020 T2, 2023 T1), que sao
  precisamente as fases de deriva forte; a de 100 liga mais cedo -> mais trades boas. Risco: liga tambem nas subidas de alivio
  de 2022 (mar-abr e jul-ago) -> pior ano pode ficar negativo. Efeito conhecido antes de correr: o pre 2017-18 passa a ter
  algumas trades (media de 100 dias existe desde ~dez 2017), quase todas em mercado de baixa.
- **#117 k-sma600-4h-bull-tp1** (4h): a #113 em velas de 4h: entra ao fechar acima da media de 600 velas de 4h (= 100 dias)
  com o BTC acima da media de 200 dias; sai ao fechar abaixo; stop 6 ATR(14) de 4h (~2.5 ATR diario, o stop largo de 4h ja
  usado); alvo 1R. Hipotese: o mesmo mecanismo, mas depois de cada alvo volta a entrar 4h depois em vez de no dia seguinte,
  e o alvo fica mais perto (~6-8%) -> mais ciclos e mais trades com a mesma deriva. Risco: serras a volta da media em 4h
  (o problema das trades curtas da k-sma200-4h) e custos maiores em R (~0.08R).
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Reportar sempre win rate e R por trade, pior ano e pior mes da carteira.
Resultado do primeiro lote (antes de registar o segundo): #116 passa dev (t +4.63, win rate 53%) mas 2022 fica -4.9% (o risco
previsto) e o pre e ~0 (+0.11R em 20 trades); holdout 2025-26 +0.04R/trade, win rate 46%: o efeito quase desaparece. #117 (4h)
passa o dev com win rate so 40%: as saidas no cruzamento da media em 4h sao muitas perdas pequenas (serras). Leitura: o win rate
> 50% vem da deriva forte (2020-21, 2023-24); onde a tendencia e fraca ou lateral (2025-26) a aposta simetrica e moeda ao ar, e
as saidas pelo sinal (fecho abaixo da media) transformam trades em perdas pequenas que contam como perdas.
Segundo lote (2 ideias, ultimas da noite: 20 de 20), uma mudanca de cada vez contra a #113:
- **#118 k-sma100-d-bull-bracket** (1d): entradas iguais a #113 (moeda fecha acima da media de 100 dias, BTC acima da media de
  200 dias), mas SEM saida pelo sinal: a trade so sai no alvo de 1R ou no stop de 3 ATR(14) diario (aposta simetrica pura).
  Depois de sair, so volta a entrar se a condicao de entrada ainda estiver ativa. Hipotese: o fecho abaixo da media corta trades
  que, com deriva positiva, chegariam ao alvo; sem essa saida cada trade e +1R ou -1R e o win rate mede diretamente a deriva
  -> win rate > 53%. Risco: perdas de -1R inteiras quando a tendencia acaba (2022) em vez de perdas pequenas.
  Mudanca no motor: run_positions ganha 'signal_exit' (True = como sempre; False = o sinal so serve para entrar).
- **#119 k-sma100-d-slope-tp1** (1d): a #113 so com entradas quando a media de 100 dias da moeda esta a SUBIR (media de hoje
  acima da de ha 20 dias). Saida, stop e alvo iguais. Hipotese: preco acima de uma media plana e lateral (tipo 2025-26 ou 2019 T3),
  onde a aposta simetrica e moeda ao ar; media a subir = deriva real -> win rate maior e pior ano melhor. Risco: menos trades
  (a SOL tinha 69 na #113; pode cair abaixo de 60).
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Reportar sempre win rate e R por trade, pior ano e pior mes da carteira.

## 2026-11-21 SCALPING cripto (Claude, a pedido do Antonio: "nao quero estar em trades durante dias, quero varias trades por semana") - registadas antes de correr
Ideias cripto testadas antes: 32. Hoje: 4 ideias x 2 lados (long e short) = 8 variantes (#120-#127). Mais testes = mais desconfianca.
Dados novos: velas de 5m da Binance (`TF=5m python crypto_download.py ...`), 15m = 5m agregadas. Custos oficiais iguais (Kraken taker
0.26% por lado + 0.05% slippage = 0.57% ida e volta). AVISO ANTES DE CORRER: um stop de scalping em BTC e ~0.3-0.8% do preco,
por isso os custos sozinhos valem ~0.7-2R por trade. Para passar, uma ideia precisa de ganhar MAIS do que isso por trade antes de custos.
Mostra-se tambem (so como diagnostico, nao conta para o veredicto) o resultado sem custos e com custos de maker (0.16% por lado, limit).
Shorts: spot na Kraken nao deixa; os shorts sao medidos para saber se valem a pena (precisariam de margem/futuros, com custos extra).
- **#120/#121 s-bb-rev-5m long/short**: reversao a media em 5m. Fecho fora da Bollinger (20, 2.5 desvios) contra o movimento, mas a favor
  da EMA 600 de 5m (~50h). Sai quando o fecho volta a media de 20, ou ao fim de 24 velas (2h). Stop 2 ATR(14) de 5m.
  Hipotese: excessos de poucos minutos dentro da tendencia sao ruido de liquidez que reverte.
- **#122/#123 s-orb-us-15m long/short**: rutura da 1.a hora de Nova Iorque (9:30-10:30 NY) em 15m. 1.o fecho fora do intervalo depois
  das 10:30, uma por dia e lado. Stop 1.5 ATR(14) de 15m, alvo 2R, maximo 22 velas (~16:00 NY).
  Hipotese: a abertura dos EUA traz o fluxo do dia (ETFs, institucionais); a rutura da 1.a hora segue.
- **#124/#125 s-rsi2-15m long/short**: RSI(2) de 15m < 5 (long) / > 95 (short) a favor da EMA 200 de 15m. Sai com RSI(2) > 60 / < 40
  ou ao fim de 16 velas (4h). Stop 2 ATR. Hipotese: o mesmo efeito de Connors em prazo curto.
- **#126/#127 s-burst-15m long/short**: vela de 15m com amplitude > 2.5x ATR que fecha no quarto de cima/baixo, a favor da EMA 200.
  Entra na abertura seguinte, alvo 1.5R, stop 1.5 ATR, maximo 8 velas (2h). Hipotese: explosoes de volume continuam por minutos.
Fasquia: criterio oficial cripto (>= 60 trades por moeda, positiva em cada, t junto >= 3.0, confirmacao >= 3/5).
- **Shorts da K1 (diagnostico para a conta demo)**: as 4 estrategias da K1 ao espelho (preco invertido), dev 2019-2024. So entram na demo
  se forem positivas e passarem o criterio.
- **#128 k1-short-bear (registada depois de ver os shorts da K1, por isso conta como ideia a mais e com desconfianca)**: as 4
  estrategias da K1 ao espelho, mas so com o BTC ABAIXO da media de 200 dias (espelho exato do filtro do #101 dos longs;
  sai tambem quando o regime volta a alta). Hipotese: os shorts so tem vantagem em mercado de baixa; em alta a deriva come-os.

## 2026-11-21 INTRADAY 1h-1 dia (Claude, a pedido do Antonio: 3 a 4 trades por semana, sem ficar dias em trade) - registadas antes de correr
Ideias cripto testadas antes: 42. Hoje: 4 (#129-#132). Porque 1h: o scalping (#120-#127) mostrou vantagem antes de custos mas stops de
0.4-1.7% fazem os custos valer 0.3-1.4R. Em 1h com stop de 3 ATR(14) de 1h (~2-3% do preco) os custos descem para ~0.2-0.3R.
Todas: so long (spot), velas de 1h, tempo maximo 24 velas (1 dia), stop 3 ATR(14) de 1h, so com o BTC acima da media de 200 dias
(regime de alta, o filtro que mais ajudou nos testes #101-#118), sem filtro de risco minimo (o custo entra todo no resultado).
Objetivo de frequencia: a carteira (BTC+ETH+SOL, 1 posicao por moeda) com 3-4 trades por semana (~150-200 por ano).
- **#129 h-rsi2-1h**: RSI(2) de 1h < 10 com fecho > EMA 200 de 1h. Sai com RSI(2) > 70 ou 24h. Hipotese: quedas de 2-3 horas
  dentro de uma tendencia de alta revertem (Connors), agora em cripto 1h com regime.
- **#130 h-low12-tp-1h**: fecho de 1h e o mais baixo das ultimas 12 velas com fecho > EMA 200 de 1h. Alvo 1R, stop 3 ATR, max 24h.
  Hipotese: comprar o minimo de meio dia na tendencia e sair num alvo curto da win rate alto (como #118 mas intraday).
- **#131 h-dc24-1h**: fecho acima do maximo das ultimas 24 velas de 1h (maximo do dia). Alvo 2R, stop 3 ATR, max 24h.
  Hipotese: ruturas do maximo de 24h em regime de alta continuam durante horas (momentum intradiario em cripto).
- **#132 h-squeeze-1h**: largura das Bollinger (20, 2) de 1h no minimo das ultimas 120 velas e fecho acima da banda de cima.
  Alvo 2R, stop 3 ATR, max 24h. Hipotese: depois de compressao de volatilidade a saida tende a continuar.
Fasquia: criterio oficial cripto (>= 60 trades por moeda, positiva em cada, t junto >= 3.0, confirmacao >= 3/5).

## 2026-11-21 PERPETUOS KRAKEN (decisao do Antonio: "avanca", quer a demo com mais trades: minimo 1/semana, idealmente 3) - registadas antes de correr
Custos novos (so com --venue perp; o spot fica igual): taker 0.05% por lado (tier 1 da tabela da Kraken de jul-2026) + 0.02% de
slippage por lado = 0.14% ida e volta, mais funding conservador de 0.01% a cada 8h pago tanto por long como por short.
Nota de honestidade: antes de registar isto corri UMA vez o #133 no dev para verificar o codigo novo (t +2.16, REPROVADA). Nada foi
afinado depois disso. Ideias cripto testadas antes: 46. Hoje: 5 (#133-#137).
- **#133 h-dc24-1h (perp, long)**: igual ao #131 (rutura do maximo de 24h, regime de alta, alvo 2R, stop 3 ATR, max 24h).
- **#134 h-dc24-1h-short (perp)**: espelho: fecho abaixo do minimo das ultimas 24 velas de 1h, fecho < EMA 200 de 1h e BTC ABAIXO da
  media de 200 dias. Alvo 2R, stop 3 ATR, max 24h. Hipotese: em mercado de baixa as quebras do minimo do dia continuam.
- **#135 h-rsi2-1h (perp, long)**: igual ao #129 (RSI(2) 1h < 10 na tendencia, sai com RSI > 70 ou 24h).
- **#136 h-rsi2-1h-short (perp)**: espelho: RSI(2) 1h > 90, fecho < EMA 200 de 1h e BTC abaixo da media de 200 dias; sai com RSI(2) < 30
  ou 24h. Stop 3 ATR.
- **#137 s-orb-us-15m-long (perp)**: igual ao #122 (rutura da 1.a hora de NY em 15m, alvo 2R), o scalp mais perto de zero.
Depois: carteira com as que tiverem R/trade > 0 nas 3 moedas (long + short juntas) para medir trades por semana.

## 2026-11-21 cripto - sessao :00 (19h UTC) (1 ideia; ideias cripto testadas antes: 51; hoje: 19 de 20 antes desta sessao) - registada antes de correr
Base (best.py): K20 = #118 k-sma100-d-bull-bracket (pontuacao 82: win rate 68%, total +62%, melhor ano +17.7%, pior ano -2.0%, pior mes -4.1%).
O que falha na base: SOL so 54 trades (< 60); 0.6 trades por semana (objetivo 2-3); mediana de 13 dias sem trade entre entradas;
as trades duram muito (75 de 199 entre 8 e 30 dias, 32 acima de 30 dias com so +0.11R); 2022 quase sem trades (regime BTC fechado, -2%).
Limite da noite: so cabe 1 ideia (19 de 20 ja usadas hoje), por isso escolho a que ABRE MAIS TRADES.
- **#138 k-sma600-4h-bull-bracket** (4h): a mesma regra da #118 (moeda acima da sua media de 100 dias = 600 velas de 4h, BTC acima da media
  de 200 dias, entra na abertura seguinte quando esta sem posicao; sai SO por alvo 1R ou stop, sem saida pelo sinal), mas em velas de 4h
  com stop 3 ATR(14) de 4h (~0.4x o stop diario da #118). UMA mudanca: timeframe/tamanho do stop. Hipotese: o win rate de uma aposta
  simetrica 1R/1R com deriva positiva vem da deriva, nao do tamanho do stop; com stop ~2.5x mais curto o alvo e tocado ~2.5x mais
  depressa -> trades de dias em vez de semanas e ~2-2.5x mais trades (SOL acima de 60), com reentrada 4h depois de cada saida.
  Risco: o custo (0.57% ida e volta) passa de ~0.05R para ~0.12-0.15R por trade e o ruido intradiario baixa o win rate; a #117
  (mesma entrada em 4h mas com saida pelo sinal e stop 6 ATR) deu so 40% de win rate e +0.14R.
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Comparar com a base K20: win rate, % total, melhor ano, pior ano, trades/semana.

## 2026-11-22 cripto - sessao :00 (00h) (4 ideias; ideias cripto testadas antes: 52; hoje: 4 de 20) - registadas antes de correr
Base (best.py): K20 = #118 k-sma100-d-bull-bracket (pontuacao 83: win rate 68%, total +62%, melhor ano +17.7%, pior ano -2.0%,
pior mes -4.1%, 0.6 trades/semana). O que falha: SOL 54 trades (< 60); 0.6 trades/semana; mediana de 13 dias sem trade entre entradas;
32 trades com mais de 30 dias valem so +0.11R (win rate 56%) contra +0.48R nas de 4-7 dias; 2022 com 2 trades e -2%.
A #138 (mesma regra em 4h) mostrou que encurtar muito o stop duplica as trades mas o custo come metade do ganho.
Uma mudanca de cada vez contra a #118 (entrada: moeda fecha acima da media de 100 dias e BTC acima da media de 200 dias; entra na
abertura seguinte quando esta sem posicao; sai SO no alvo 1R ou no stop 3 ATR(14) diario; volta a entrar se a condicao continuar):
- **#139 k-sma100-d-bull-bracket-mh10** (ataca as trades lentas e abre mais trades): igual, mas com tempo maximo de 10 dias (sai ao fecho
  do 10.o dia). Hipotese: as trades > 30 dias sao as que entraram quando a volatilidade caiu depois da entrada; o alvo fica longe e a
  deriva ja nao paga. Fechar ao fim de 10 dias liberta a moeda e o bracket recomeca com um ATR atual -> mais trades e menos trades
  mortas. Risco: as saidas por tempo nao sao +-1R e podem baixar o win rate.
- **#140 k-sma100-d-own-bracket** (MAIS TRADES, menos filtros): igual, mas SEM o filtro do BTC: so a moeda acima da sua media de 100
  dias. Hipotese: cada moeda tem a sua tendencia; o filtro do BTC tira as subidas proprias da SOL/ETH (ex.: 2019 T2 nas alts, recuperacoes
  antes do BTC) -> mais trades, sobretudo na SOL. Risco: subidas de alivio de 2022 -> pior ano mais negativo.
- **#141 k-sma100-d-bull-bracket-s2** (MAIS TRADES): igual, mas stop 2 ATR(14) diario (alvo 1R = 2 ATR). Hipotese: meio caminho entre a
  #118 (3 ATR diario, custo ~0.05R) e a #138 (~1.2 ATR diario, custo ~0.12R): ~1.5x mais trades com custo ~0.08R; o win rate vem da
  deriva, nao do tamanho do stop. Risco: o mesmo da #138 (ruido diario e custos), em menor grau.
- **#142 carteira #118 + #107** (MAIS TRADES, 2.a estrategia): a #118 e a k-dc20-d-bull-tp1 (#107: rutura do maximo de 20 dias com BTC
  acima da media de 200 dias, alvo 1R, stop 3 ATR) juntas na mesma carteira, 1 posicao por moeda. Hipotese: a rutura de 20 dias dispara
  em momentos diferentes (depois de consolidacoes) e preenche os dias sem trade da #118 -> mais trades/semana com win rate parecido
  (#107: 60%). Nao e uma ideia nova (as duas ja foram testadas): e um teste de carteira. Risco: as duas estao no mesmo regime e
  sobrepoem-se, por isso o ganho em trades pode ser pequeno.
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Comparar sempre com a base K20: win rate, % total, melhor ano, pior ano, trades/semana.

## 2026-11-22 cripto - sessao :30 (00h30) (4 ideias; ideias cripto testadas antes: 56; hoje: 8 de 20) - registadas antes de correr
Base (best.py): K44 = #141 k-sma100-d-bull-bracket-s2 (pontuacao 84: win rate 62%, total +61%, melhor ano +24.6%, pior ano -2.1%,
pior mes -5.3%, 1.1 trades/semana). PASSA o dev (t +3.47, conf. 4/5) mas REPROVA no pre (1 so trade, ETH -1.05R).
O que falha: (a) 122 trades de 8-30 dias valem 0.00R (win rate 52%) contra +0.25 a +0.32R nas de <= 7 dias; (b) 2024 -1.8%
(81 trades, win rate 51%, -0.02R): o meio de 2024 andou de lado com o BTC acima da media de 200 dias; (c) pior mes -5.3% (as 3 moedas
perdem juntas); (d) 1.1 trades/semana (objetivo 2-3), mediana de 7 dias sem trade; (e) no pre o BTC so tem media de 200 dias a partir
de ~marco 2018 (dados desde ago-2017), ja em mercado de baixa -> quase nenhuma trade.
Uma mudanca de cada vez contra a #141 (moeda fecha acima da media de 100 dias e BTC fechou o dia anterior acima da media de 200 dias;
entra na abertura seguinte quando esta sem posicao; sai SO no alvo 1R ou no stop 2 ATR(14) diario; volta a entrar se continuar):
- **#143 k-sma100-d-bull-bracket-s2-mh10** (MAIS TRADES; ataca (a)): igual, com tempo maximo de 10 dias (sai ao fecho do 10.o dia).
  Hipotese: as trades de 8-30 dias sao as que ficaram presas sem direcao (0R, so pagam custos e prendem a moeda); fecha-las ao 10.o
  dia liberta a moeda para um bracket novo com o ATR atual -> mais trades/semana. Na #118 o mesmo corte (#139) duplicou as trades
  e manteve t > 4. Risco: saidas por tempo nao sao +-1R e baixam o win rate.
- **#144 k-sma50-d-bull-bracket-s2** (MAIS TRADES; ataca (d)): igual, mas a moeda acima da media de 50 dias (em vez de 100).
  Hipotese: a media de 50 entra mais cedo depois dos fundos e volta mais depressa depois de recuos dentro da tendencia (o BTC acima
  da media de 200 continua a cortar os mercados de baixa) -> mais dias com condicao ligada e menos dias sem trade. Risco: mais
  entradas em recuos que viram queda (win rate mais baixo).
- **#145 k-ema100-d-bull-bracket-s2** (MAIS TRADES; ataca (d) e (e)): igual, mas com medias EXPONENCIAIS: moeda acima da EMA de 100
  dias e BTC acima da EMA de 200 dias (dia anterior fechado). Hipotese: a EMA reage mais depressa a mudanca de regime (sai mais cedo
  no inicio de 2018 e de 2022, volta mais cedo em 2019 e 2023) -> mais trades no inicio das tendencias. Nota honesta: a EMA nao
  precisa de 200 dias de historia, por isso no pre ja da sinais no fim de 2017, mas com uma estimativa curta (dados desde ago-2017);
  um pre positivo desta variante vale menos por isso.
- **#146 k-sma100-d-bull50-bracket-s2** (ataca (b) e (c): anos de lado e perdas juntas): igual, mas o BTC tem de estar acima da media
  de 200 dias E da media de 50 dias (dia anterior fechado). Hipotese: tendencia de longo e de curto prazo de acordo; corta os meses
  em que o BTC recua dentro da alta (meio de 2024, alivios de 2022), que e quando as 3 moedas perdem ao mesmo tempo. Risco: menos
  trades (corta trades, nao abre).
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Comparar sempre com a base K44: win rate, % total, melhor ano, pior ano, trades/semana.

## 2026-11-22 cripto - sessao :00 (01h) (4 ideias; ideias cripto testadas antes: 60; hoje: 12 de 20) - registadas antes de correr
Base (best.py): K49 = #146 k-sma100-d-bull50-bracket-s2 (pontuacao 86: win rate 63%, total +65%, melhor ano +26.9%, pior ano 0.0%,
pior mes -5.3%, 1.0 trades/semana). PASSA o dev (t +3.88, conf. 5/5); REPROVA no pre (1 trade).
O que falha: (a) 119 trades de 8-30 dias valem +0.02R (win rate 53%) contra +0.24 a +0.38R nas de <= 7 dias; (b) 2024 0.0R
(81 trades, win rate 52%); (c) pior mes -5.3%; (d) 1.0 trades/semana (objetivo 2-3), mediana de 8 dias sem trade; 2022 sem trades;
(e) pre: 1 trade (regime do BTC so existe a partir de mar-2018).
Uma mudanca de cada vez contra a #146 (moeda fecha acima da media de 100 dias; BTC fechou o dia anterior acima das medias de 200 e
50 dias; entra na abertura seguinte quando esta sem posicao; sai SO no alvo 1R ou no stop 2 ATR(14) diario; reentra se continuar):
- **#147 k-sma50-d-bull50-bracket-s2** (MAIS TRADES; ataca (d)): moeda acima da media de 50 dias (em vez de 100). Hipotese: na #141
  a media 50 (#144) deu mais dias com condicao ligada e melhor pior ano; o filtro duplo do BTC (#146) corta os recuos maus que a
  media 50 deixa entrar -> as duas melhorias somam-se: mais trades sem perder o pior ano. Risco: entradas em recuos que viram queda.
- **#148 k-sma100-d-bull50-bracket-s2-tp075** (MAIS TRADES; ataca (a)): alvo 0.75R (em vez de 1R), stop igual. Hipotese: com
  deriva positiva, um alvo mais perto e tocado mais vezes e mais depressa -> win rate mais alto, menos trades de 8-30 dias presas
  e mais trades por semana. Risco: o custo em R e o mesmo e o ganho por vitoria cai 25% -> R por trade pode cair.
- **#149 k-sma100-d-bull50-mom7-bracket-s2** (ataca (b) e (a)): alem das condicoes da #146, a moeda tem de fechar acima do fecho de
  7 dias antes. Hipotese: momento de 1-4 semanas e documentado em cripto (Liu e Tsyvinski 2021: o retorno da semana preve o da
  seguinte); em anos de lado (2024) metade das entradas acontece em semanas a descer, que sao as trades lentas. Risco: corta trades.
- **#150 k-sma100-d-bull50-red-bracket-s2** (ataca win rate e (a)): alem das condicoes da #146, so entra depois de um dia que fechou
  abaixo do fecho anterior (dia vermelho). Hipotese: comprar um recuo de 1 dia dentro da tendencia da um preco de entrada melhor
  (reversao de curto prazo) -> alvo tocado mais depressa e win rate mais alto. E o contrario da #149: testamos as duas para saber de
  que lado esta o efeito diario dentro da tendencia. Risco: corta trades (menos de 60 na SOL).
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Comparar sempre com a base K49: win rate, % total, melhor ano, pior ano, trades/semana.

## 2026-11-22 cripto - sessao :30 (01h30) (4 ideias; ideias cripto testadas antes: 64; hoje: 16 de 20) - registadas antes de correr
Base (best.py): K54 = #147 k-sma50-d-bull50-bracket-s2 (pontuacao 86: win rate 64%, total +68%, melhor ano +27.0%, pior ano -0.8%,
pior mes -5.3%, 1.0 trades/semana). PASSA o dev (t +4.10, conf. 5/5); REPROVA no pre (1 trade, -1R).
O que falha: (a) 112 trades de 8-30 dias valem +0.03R (win rate 54%) contra +0.31 a +0.40R nas de <= 7 dias; (b) 2024 -0.8%
(81 trades, win rate 52%, -0.01R); (c) pior mes -5.3% (as 3 moedas perdem juntas quando o BTC vira); (d) 1.0 trades/semana, mediana
de 7 dias sem trade, 2022 sem trades; (e) pre: o filtro BTC > media 200 dias so existe a partir de ~mar-2018 (dados desde ago-2017)
-> 1 trade; nenhuma variante com a media 200 do BTC consegue ter um pre com significado.
Uma mudanca de cada vez contra a #147 (moeda fecha acima da media de 50 dias; BTC fechou o dia anterior acima das medias de 200 e
50 dias; entra na abertura seguinte quando esta sem posicao; sai SO no alvo 1R ou no stop 2 ATR(14) diario; reentra se continuar):
- **#151 k-sma50-d-btc50-bracket-s2** (MAIS TRADES; ataca (d) e (e)): o BTC so tem de estar acima da media de 50 dias (tira a de 200).
  Hipotese: na #146/#147 a media 50 do BTC e o filtro que corta os recuos maus; a de 200 so acrescenta atraso (liga tarde em 2019 e
  2023) -> mais dias ligados, mais trades, e o pre passa a ter trades a serio (a media 50 existe desde out-2017). Risco: os alivios
  de 2022 (BTC acima da media 50 em mercado de baixa) -> 2022 negativo.
- **#152 k-sma50-d-bull50-bracket-s2-lose7** (MAIS TRADES; ataca (a)): igual, mas ao fecho do 7.o dia, se a trade estiver abaixo do
  preco de entrada, sai (as que estao a ganhar continuam ate ao alvo ou stop). Hipotese: as trades de 8-30 dias que acabam mal sao as
  que nao arrancaram na 1.a semana; cortar SO essas (e nao todas, como o tempo maximo de 10 dias da #139/#143, que baixou o win rate
  para 57%) poupa perdas de -1R e liberta a moeda para um bracket novo. Risco: algumas recuperam depois do dia 7.
  Mudanca ao motor: run_positions ganha lose_hold (n velas; 0 = desligado, igual ao de sempre).
- **#153 k-sma50up-d-bull50-bracket-s2** (ataca (b)): alem das condicoes da #147, a media de 50 dias da moeda tem de estar a subir
  (acima da de 5 dias antes). Hipotese: em 2024 (de lado) a media 50 andou plana e o preco cruzou-a muitas vezes -> entradas sem
  tendencia; exigir a media a subir deixa so as subidas com tendencia. Risco: corta trades (na #119, media 100 a subir, a SOL ficou
  com 58 < 60).
- **#154 k-sma50-d-bull50-bracket-s2-rx** (ataca (c)): igual, mas sai de TODAS as posicoes ao fecho do dia em que o regime do BTC
  desliga (BTC fechou o dia anterior abaixo da media de 50 ou de 200 dias). Hipotese: o pior mes e quando o BTC vira e as 3 moedas
  vao ao stop juntas; sair quando o regime desliga corta essas perdas antes de -1R. Risco: baixa o win rate (saidas pequenas a perder)
  e alguns recuos do BTC sao so ruido. Mudanca ao motor: run_positions ganha exit_fn (mascara de saida, so passado; None = igual).
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Comparar sempre com a base K54: win rate, % total, melhor ano, pior ano, trades/semana.

## 2026-11-22 cripto - sessao :00 (02h) (4 ideias; ideias cripto testadas antes: 68; hoje: 20 de 20 com esta sessao) - registadas antes de correr
Base (best.py): K58 = #151 k-sma50-d-btc50-bracket-s2 (pontuacao 90: win rate 64%, total +86%, melhor ano +34.6%, pior ano -13.5%
(2022), pior mes -5.3%, 1.2 trades/semana). PASSA o dev (t +4.57, conf. 5/5); REPROVA no pre (50 trades, -0.00R, 2018 -9%).
O que falha: (a) 2022: 30 trades, win rate 30%, -0.45R = -13.5% (os alivios do BTC acima da media 50 dentro do mercado de baixa);
o mesmo em 2018 no pre; (b) 137 trades de 8-30 dias valem +0.01R (win rate 53%) contra +0.27 a +0.42R nas de <= 7 dias;
(c) 2024 +3.0% com win rate 54%; (d) 1.2 trades/semana (objetivo 2-3), mediana de 7 dias sem trade; (e) pior mes -5.3%.
Uma mudanca de cada vez contra a #151 (moeda fecha acima da media de 50 dias; BTC fechou o dia anterior acima da media de 50 dias;
entra na abertura seguinte quando esta sem posicao; sai SO no alvo 1R ou no stop 2 ATR(14) diario; reentra se continuar):
- **#155 k-sma50-d-btc50-bracket-s2-rx** (ataca (a) e (e)): igual, mas sai de TODAS as posicoes ao fecho do dia em que o regime
  desliga (BTC fechou o dia anterior abaixo da media de 50 dias). Hipotese: na #147 a mesma saida (#154) tirou o pior mes para -4.9%
  e o pior ano para 0.0%; nos alivios de 2022/2018 o BTC volta para baixo da media 50 antes de as moedas irem ao stop -> perdas
  menores que -1R. Risco: win rate mais baixo (saidas pequenas a perder) e o BTC cruza muito a media 50 (mais trades e mais custos).
- **#156 k-sma50-d-btc50up-bracket-s2** (ataca (a)): alem das condicoes da #151, a media de 50 dias do BTC tem de estar a subir
  (acima da de 10 dias antes, dias fechados). Hipotese: nos alivios de mercado de baixa (2018, 2022) o BTC passa acima da media 50
  mas a media continua a descer; em tendencia de alta a media sobe. E um filtro de regime que existe desde nov-2017 (o pre fica com
  trades, ao contrario da media 200). Risco: liga mais tarde no inicio das subidas (menos trades em 2019/2023).
- **#157 k-sma50-d-btc50-bracket-s15** (MAIS TRADES; ataca (b) e (d)): stop 1.5 ATR(14) diario (alvo 1R = 1.5 ATR), resto igual.
  Hipotese: na #118 -> #141 (stop 3 -> 2 ATR) as trades quase duplicaram e o t ficou > 3; o win rate vem da deriva da tendencia,
  nao do tamanho do stop. Um alvo mais perto e tocado em menos dias -> menos trades de 8-30 dias e mais trades/semana. Custo ~0.10R
  por trade (era ~0.08R). Risco: o mesmo da #138 (stop no ruido diario); e o 3.o passo no mesmo parametro: nao ha mais passos.
- **#158 k-sma20-d-btc50-bracket-s2** (MAIS TRADES; ataca (d)): a moeda acima da media de 20 dias (em vez de 50), resto igual.
  Hipotese: a media de 20 dias volta a ligar poucos dias depois de um recuo dentro da tendencia (a de 50 demora semanas) -> menos dias
  sem trade; o regime do BTC continua a cortar os mercados de baixa. Risco: mais entradas no fim de subidas curtas (win rate mais baixo).
Fasquia (criterio oficial cripto, fixo): >= 60 trades em CADA uma de BTC/ETH/SOL, meanR > 0 em cada, t junto >= 3.0, CONFIRMACAO
positiva em >= 3/5 moedas extra; depois --period pre >= 0. Comparar sempre com a base K58: win rate, % total, melhor ano, pior ano, trades/semana.
Com esta sessao o limite da noite (20 ideias) fica atingido.

## 2026-11-22 ENTRAR NOS LONGS MAIS CEDO (Claude, pedido do Antonio: "faz testes para dar longs mais rapido") - registadas antes de correr
Contexto: BTC a ~60 900 $, 19% abaixo da media de 200 dias; as estrategias da demo (filtros de media) so voltam depois de +25-40%.
Os filtros de media mais rapidos ja foram testados esta noite (#146-#158: BTC > media 50, moeda > media 20/50): passam dev mas
reprovam no pre ou no holdout (#155, #157). Por isso aqui a ideia e OUTRA: comprar a RECUPERACAO depois de uma queda grande, sem
esperar pela media. Custos de perpetuos (--venue perp, a venue da demo experimental), so long, alvo 1R, parametros fixos.
Ideias cripto testadas antes: 58 (#100-#158 mais variantes). Hoje: 4 (#159-#162).
- **#159 r-hi10-dd-d**: fecho diario acima do maximo das 10 velas anteriores E a moeda >= 30% abaixo do seu maximo de 100 dias.
  Stop 3 ATR(14) diario, alvo 1R, maximo 10 dias. Sem filtro do BTC. Hipotese: depois de um crash, a primeira rutura de 10 dias
  marca a volta do comprador (capitulacao acabou); entra semanas antes de a media de 200 virar.
- **#160 r-btc-reclaim20-d**: BTC abaixo da media de 200 dias (mercado em baixa) mas o BTC fechou acima da sua media de 20 dias, e a
  moeda fechou acima da sua media de 20 dias. Stop 2 ATR, alvo 1R, maximo 10 dias. Hipotese: em baixa, as recuperacoes do BTC acima
  da media de 20 arrastam as outras durante alguns dias.
- **#161 r-hi10-dd-4h**: a #159 em velas de 4h: fecho acima do maximo das 60 velas anteriores (10 dias) e moeda >= 30% abaixo do maximo
  das ultimas 600 velas (100 dias). Stop 3 ATR(14) de 4h, alvo 1R, maximo 60 velas. Hipotese: o mesmo, detetado ate 20h mais cedo.
- **#162 r-capit-d**: depois de um dia que caiu mais de 3 ATR(14) (capitulacao), entra quando um dia fecha acima do maximo do dia
  da queda (nos 5 dias seguintes). Stop 3 ATR, alvo 1R, maximo 5 dias. Hipotese: ressalto depois de vendas forcadas.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.

## 2026-11-22 MAIS TRADES: MAIS MOEDAS E TRADES MAIS CURTAS (Claude, pedido do Antonio: ~170 trades/ano, "ou entao trades mais curtas") - registadas antes de correr
Base: as 3 estrategias da demo experimental (#139 + #144 + #138), custos de perpetuos. Com 3 moedas: 62 trades/ano, +13.4%/ano.
Com as 8 moedas (BTC, ETH, SOL + XRP, ADA, DOGE, LINK, AVAX) sem limite: 165 trades/ano, +22.6%/ano mas pior mes -13.4% e queda -41.5%.
Trades mais curtas: aqui o stop e de 2-3 ATR DIARIO (~6-10% do preco), por isso os custos de perpetuos pesam ~0.02R por trade (ao contrario
do scalping, onde pesavam 0.3-1.4R). Sair mais cedo liberta o lugar e deixa entrar outra trade.
- **#163 k-sma50-d-bull-bracket-s2-mh3**: a #144 com tempo maximo de 3 dias (sai ao fecho do 3.o dia se nao bateu alvo/stop).
- **#164 k-sma600-4h-bull-bracket-mh12**: a #138 com tempo maximo de 12 velas de 4h (2 dias).
- **Carteiras (regra de risco, nao ideia nova)**: demo atual (#139+#144+#138) e versao curta (#139+#163+#164) em 8 moedas com no maximo
  3 e 4 trades abertas ao mesmo tempo (--max-open). Objetivo: >= ~150 trades/ano, pior mes > -5%, queda < ~15%.

## 2026-11-23 cripto - sessao :00 (00h) (4 ideias; ideias cripto testadas antes: ~74 (#100-#164); esta noite (desde 19h de 22-11): 4 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE DA NOITE: BTC ~17-19% abaixo da media de 200 dias -> demo experimental parada. `python best.py`: base K67 (#158), pontuacao 90,
win rate 64%, +86% total, mas 2022 (ano de baixa) -13.6% (32 trades, win rate 31%, -0.42R): as estrategias de alta nao sabem estar em baixa.
Por isso as 4 ideias sao para o regime de BAIXA (BTC fechou o dia anterior abaixo da media de 200 dias), em SHORT, custos de perpetuos
(--venue perp), so alvo/stop/tempo (sem saida pelo sinal), reentrada repetida enquanto a condicao se mantem (como as de alta).
Hipotese comum: a tendencia de baixa em cripto e tao persistente como a de alta (momentum de serie temporal funciona nos dois lados);
alvo curto de 1R fecha depressa a maioria das trades antes dos ressaltos violentos tipicos de mercado em baixa. Mais trades: so operam
quando as de alta estao paradas, por isso juntam trades a carteira sem sobrepor.
- **#165 s-sma50-d-bear-bracket-s2-mh3** (espelho da #163): short quando o fecho diario da moeda esta ABAIXO da media de 50 dias e o BTC
  abaixo da media de 200. Stop 2 ATR(14) diario, alvo 1R, maximo 3 dias.
- **#166 s-sma100-d-bear-bracket-mh10** (espelho da #139): fecho abaixo da media de 100 dias + BTC em baixa. Stop 3 ATR, alvo 1R, maximo 10 dias.
- **#167 s-sma600-4h-bear-bracket** (espelho da #138): fecho de 4h abaixo da media de 600 velas de 4h + BTC em baixa. Stop 3 ATR(14) de 4h,
  alvo 1R, sem tempo maximo.
- **#168 s-dc20-d-bear-bracket-s2-mh5** (quebra do minimo): fecho diario abaixo do minimo das 20 velas anteriores + BTC em baixa. Stop 2 ATR,
  alvo 1R, maximo 5 dias. Hipotese: rutura de minimos em baixa = vendedores no controlo; alvo curto apanha a continuacao imediata.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Nota: o dev 2019-2024 tem pouca baixa (sobretudo 2022 e partes de 2019/2020/2023) -> risco real de < 60 trades por moeda.

## 2026-11-23 cripto - sessao :30 (00h30) (4 ideias; ideias cripto testadas antes: ~78 (#100-#168); esta noite (desde 19h de 22-11): 8 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE DA NOITE (BTC abaixo da media de 200 dias). `python best.py`: base K67 (#158), win rate 64%, +86% total, mas 2022 -13.6%
(win rate 31%). A sessao das 00h testou os shorts (#165-#168): TODOS reprovados, so 2022 ganha; em 2019/2020/2023 os shorts com
BTC em baixa apanham os fundos e os ressaltos violentos. Isso aponta para o outro caminho registado no CLAUDE.md: RESSALTOS em LONG
dentro da baixa. Fundamento: em mercado em baixa a reversao de curto prazo e forte (fecho de shorts, vendedores esgotados depois de
quedas seguidas); os testes antigos de compra em sobrevenda (rsi2-dip-d, down3-d: win rate 56-71%) davam ~0R so por causa dos custos
de spot (0.57%); com custos de perpetuos (0.14% + funding) e alvo curto, a mesma vantagem pode sobreviver. Alvo 0.5-1R e tempo maximo
curto para nao ficar preso quando a baixa continua. Todas: long, so com BTC em baixa (fechou o dia anterior abaixo da media de 200
dias), sem saida pelo sinal (so alvo/stop/tempo), --venue perp, cabem nas familias rsi2/lowclose da demo experimental (btc "bear").
2 das 4 em 4h para abrir MAIS trades (o dev tem pouca baixa: risco de < 60 trades por moeda nas diarias).
- **#169 l-rsi2-d-bear-s2-tp05-mh2**: RSI(2) diario < 10 + BTC em baixa -> long na abertura seguinte. Stop 2 ATR(14) diario, alvo 0.5R,
  maximo 2 dias. Hipotese: sobrevenda extrema diaria em baixa ressalta 1-2 dias; alvo de meio R apanha so o ressalto (win rate alto).
- **#170 l-low10-d-bear-s2-tp1-mh3**: fecho diario e o mais baixo das ultimas 10 velas + BTC em baixa. Stop 2 ATR, alvo 1R, maximo 3 dias.
  Hipotese: minimo de 10 dias em baixa = vendedores esticados; ressalto ate 1R antes de nova perna.
- **#171 l-rsi2-4h-bear-s2-tp1-mh6**: RSI(2) de 4h < 10 + BTC em baixa. Stop 2 ATR(14) de 4h, alvo 1R, maximo 6 velas (1 dia).
  Hipotese: a mesma sobrevenda, 6x mais frequente; trades de horas.
- **#172 l-low30-4h-bear-s3-tp05-mh12**: fecho de 4h e o mais baixo das ultimas 30 velas (5 dias) + BTC em baixa. Stop 3 ATR(14) de 4h,
  alvo 0.5R, maximo 12 velas (2 dias). Hipotese: minimo de 5 dias em 4h com stop largo e alvo curto -> win rate alto.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (t -3.43 a -0.47; win rate 49-59%; K83-K86). 2022 e o pior ano em todas.
Leitura: com o BTC abaixo da media de 200 dias, os shorts (#165-#168) perdem nas quedas curtas em V e os longs (#169-#172) perdem
na baixa longa de 2022: o filtro junta dois mercados diferentes. Proxima ideia com fundamento: separa-los com uma regra fixa
(inclinacao da media de 200 dias do BTC), a registar antes de correr.

## 2026-11-23 cripto - sessao :00 (01h) (4 ideias; ideias cripto testadas antes: ~82 (#100-#172); esta noite (desde 19h de 22-11): 12 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE DA NOITE (BTC abaixo da media de 200 dias). `python best.py`: base K67 (#158), win rate 64%, +86% total, pior ano -13.6% (2022).
Diagnostico das 8 ideias de baixa da noite (#165-#172): os shorts perdem nas quedas curtas em V (2019, 2020, 2023: BTC abaixo da media
de 200 dias mas a media ainda a subir) e os longs em ressalto perdem na baixa longa de 2022 (media de 200 a descer). O filtro "BTC abaixo
da media de 200" junta dois mercados diferentes. Regra fixa para os separar (inclinacao): a media de 200 dias do BTC (dia anterior
fechado) comparada com o valor de 20 dias antes. "Baixa a serio" = BTC abaixo da media E media a descer; "correcao" = BTC abaixo da
media E media ainda a subir. Fundamento: a inclinacao da media longa mede a tendencia primaria (Dow/Weinstein: fase 4 vs recuo na fase 2);
o momentum de serie temporal funciona na tendencia primaria, a reversao de curto prazo funciona nos recuos contra ela.
Cada ideia = UMA mudanca (o filtro de inclinacao) sobre uma ideia ja testada esta noite; resto igual. --venue perp.
- **#173 s-sma50-d-bear200dn-bracket-s2-mh3** (= #165 + media 200 do BTC a descer): short, fecho diario abaixo da media de 50. Stop 2 ATR, alvo 1R, max 3 dias.
- **#174 s-sma600-4h-bear200dn-bracket** (= #167 + media a descer): short, fecho de 4h abaixo da media de 600 velas. Stop 3 ATR, alvo 1R. (4h: mais trades)
- **#175 l-rsi2-4h-bear200up-s2-tp1-mh6** (= #171 + media 200 do BTC a SUBIR): long, RSI(2) de 4h < 10. Stop 2 ATR, alvo 1R, max 6 velas. (4h: mais trades)
- **#176 l-low30-4h-bear200up-s3-tp05-mh12** (= #172 + media a subir): long, fecho de 4h minimo de 30 velas. Stop 3 ATR, alvo 0.5R, max 12 velas.
Hipotese: as perdas de 2022 dos longs e as de 2019/2020/2023 dos shorts desaparecem; risco: menos trades (< 60 por moeda nas shorts diarias).
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Nota: no ultimo dado (31-10-2026) a media de 200 do BTC ainda sobe -> hoje o regime seria "correcao" (longs #175/#176 operariam).
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (t -2.20 a -0.64; win rate 47-55%; K87-K90). A inclinacao nao separa os mercados:
os shorts com a media a descer ainda perdem em 2020 (-6% a -8%) e os longs com a media a subir perdem em 2022 e 2023 (ate -15%).
Leitura: com o BTC abaixo da media de 200 dias nao ha vantagem mecanica no dev depois de custos de perpetuos, em nenhum dos lados.

## 2026-11-23 cripto - sessao :30 (01h30) (4 ideias; ideias cripto testadas antes: ~86 (#100-#176); esta noite (desde 19h de 22-11): 16 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE DA NOITE (BTC abaixo da media de 200 dias). `python best.py`: base K67 (#158), win rate 64%, +86% total, pior ano -13.6% (2022).
Diagnostico das 12 ideias de baixa da noite (#165-#176): os shorts de tendencia (fecho abaixo da media, quebra do minimo) entram DEPOIS da
queda, ja esticados, e sao apanhados pelos ressaltos violentos; os longs em sobrevenda perdem quando a baixa continua (2022).
Caminho ainda nao testado: VENDER OS RESSALTOS dentro da baixa (Connors: abaixo da media de 200, vender sobrecompra de curto prazo).
Fundamento: em mercado em baixa os ressaltos de 1-3 dias sao fechos de shorts sem compradores novos; o short entra num preco MELHOR
(depois da subida), com o stop acima do ressalto, e o alvo curto apanha o regresso a tendencia. E o espelho, do lado certo, do que
funcionou em alta (comprar recuos na tendencia). Todas: short, BTC em baixa (fechou o dia anterior abaixo da media de 200 dias),
so alvo/stop/tempo, --venue perp, cabem na familia rsi2 da demo (side -1: RSI(2) > 90). 2 das 4 em 4h (mais trades).
- **#177 s-rsi2hi-d-bear-s2-tp1-mh3**: RSI(2) diario > 90 + BTC em baixa -> short na abertura seguinte. Stop 2 ATR(14) diario, alvo 1R, maximo 3 dias.
- **#178 s-rsi2hi-4h-bear-s2-tp1-mh6**: RSI(2) de 4h > 90 + BTC em baixa. Stop 2 ATR(14) de 4h, alvo 1R, maximo 6 velas (1 dia). (mais trades)
- **#179 s-rsi2hi-4h-bear-s3-tp05-mh12**: igual a #178 com stop 3 ATR, alvo 0.5R, maximo 12 velas (win rate alto: alvo perto, stop longe). (mais trades)
- **#180 s-rsi2hi-4h-bear-ema200-s2-tp1-mh6**: #178 + a propria moeda com fecho de 4h abaixo da EMA(200) de 4h (trend_ema 200 da demo).
  Hipotese: so vende ressaltos quando a moeda tambem esta em baixa; corta os ressaltos que sao inicio de nova alta (2019/2020/2023).
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K91-K94). #177 t -3.08 (win 43%), #178 t -2.64 (win 49%), #179 t -3.85 (win 55%),
#180 t +0.33 (win 54%, positiva nas 3 moedas mas +0.01R/trade; carteira +2.7%/ano, pior ano -0.6%). Leitura: vender ressaltos so com
o BTC em baixa perde; exigir a propria moeda abaixo da EMA 200 de 4h melhora ~0.08R por trade (o regime da moeda pesa mais que o do
BTC), mas nao chega para pagar custos com folga. 16 ideias de baixa esta noite, nenhuma com vantagem: em baixa, ficar de fora e honesto.

## 2026-11-23 cripto - sessao :00 (02h) (4 ideias; ideias cripto testadas antes: ~90 (#100-#180); esta noite (desde 19h de 22-11): 20 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE DA NOITE (BTC abaixo da media de 200 dias). `python best.py`: base K67 (#158), win rate 64%, +86% total, pior ano -13.6% (2022).
Diagnostico das 16 ideias de baixa (#165-#180): so a #180 (vender ressaltos RSI(2) > 90 de 4h com BTC em baixa E a moeda abaixo da EMA 200
de 4h) foi positiva nas 3 moedas (+0.01R/trade, t +0.33, win 54%, pior ano -0.6%). A unica mudanca que ajudou foi o regime da PROPRIA moeda
(+0.08R/trade face a #178). Ultima sessao da noite: 4 variantes, cada uma com UMA mudanca, todas a testar a hipotese "o regime da moeda
manda mais que o do BTC". Todas cabem nas familias da demo (rsi2/breakout + trend_ema + btc opcional). --venue perp.
- **#181 s-rsi2hi-4h-ema200-s2-tp1-mh6** (= #180 SEM o filtro do BTC): short quando RSI(2) de 4h > 90 e a moeda fecha abaixo da EMA 200 de 4h,
  qualquer que seja o BTC. Stop 2 ATR(14) 4h, alvo 1R, maximo 6 velas. Hipotese: se o regime da moeda e o que conta, o filtro do BTC so corta
  trades; ABRE MAIS TRADES (tambem opera moedas fracas com o BTC em alta).
- **#182 s-rsi2hi-4h-bear-ema600-s2-tp1-mh6** (= #180 com EMA 600 de 4h, ~100 dias, em vez de 200): so vende ressaltos com a moeda numa baixa
  mais longa e estabelecida. Hipotese: corta os ressaltos que sao fim de correcao (2019/2020/2023); menos trades, mais R por trade.
- **#183 l-rsi2-4h-bear-ema200-s2-tp1-mh6** (espelho em long, = #171 + moeda ACIMA da EMA 200 de 4h): long quando RSI(2) de 4h < 10, BTC em baixa
  e a moeda ainda acima da sua EMA 200 de 4h. Stop 2 ATR, alvo 1R, maximo 6 velas. Hipotese: forca relativa — moedas que aguentam a tendencia
  com o BTC em baixa recuperam os recuos curtos; corta as compras em moedas em queda livre (2022). ABRE trades em baixa (long).
- **#184 s-dc20-4h-bear-ema200-s2-tp1-mh6** (rutura em vez de ressalto): short quando o fecho de 4h fica abaixo do minimo das 20 velas
  anteriores, moeda abaixo da EMA 200 de 4h e BTC em baixa. Stop 2 ATR, alvo 1R, maximo 6 velas. Hipotese: com as duas baixas confirmadas,
  a quebra de minimo de 3-4 dias continua no dia seguinte.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K95-K98). #181 t -0.28 (win 52%, 105 trades/ano, pior ano -1.6%), #182 t -0.75,
#183 t -1.85 (win 49%), #184 t -0.02 (win 47%, conf. 3/5). Leitura: o +0.01R da #180 era ruido; tirar o BTC, alongar a EMA, ir para long
em forca relativa ou trocar o ressalto pela rutura da tudo ~0R ou pior. 20 ideias de baixa esta noite (#165-#184), nenhuma com vantagem.

## 2026-11-23 cripto - sessao :00 (19h) (4 ideias; ideias cripto testadas antes: ~98 (#100-#184); esta noite (desde 19h de 23-11): 4 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE DA NOITE (BTC abaixo da media de 200 dias -> demo experimental parada). `python best.py`: base K67 (#158), pontuacao 92, win rate 64%,
+86% total, pior ano -13.6% (2022: 32 trades, win 31%, -0.42R); por duracao as perdas estao nas trades de 4-30 dias (+0.13R vs +0.46R em <= 1 dia).
Diagnostico das 20 ideias de baixa de ontem (#165-#184): o modo de falha repetido e ENTRAR NO SITIO ERRADO DO MOVIMENTO. Shorts de tendencia
(abaixo da media, quebra do minimo) entram ja esticados e levam o ressalto; vender o ressalto logo no RSI(2) > 90 (#177-#179) e atropelado quando o
ressalto continua (V de 2020/2023). Caminho ainda nao testado: esperar a CONFIRMACAO de que o ressalto falhou, ou vender na RESISTENCIA da media
descendente (classico de analise tecnica: a media em queda funciona como resistencia; "bear flag"/"lower high"). Fundamento: o short entra num preco
melhor que a tendencia pura (perto do topo do ressalto) mas so depois de o comprador desistir (fecho abaixo do minimo anterior / rejeicao na media),
o que deve cortar os ressaltos em V que continuam. Todas: short, BTC em baixa (fechou o dia anterior abaixo da media de 200 dias), so alvo/stop/tempo,
--venue perp, parametros fixos. Familia nova (nao cabe nas SPECS atuais): se passar, mexer em engine.ts + demo_spec.py + testes (sem deploy).
- **#185 s-failrally-d-bear-s2-tp1-mh3**: houve RSI(2) diario > 90 num dos 3 dias anteriores (ressalto) e hoje o fecho fica abaixo do minimo de ontem
  -> short na abertura seguinte. Stop 2 ATR(14) diario, alvo 1R, maximo 3 dias. Hipotese: o ressalto falhou; o regresso a baixa comeca.
- **#186 s-failrally-4h-bear-s2-tp1-mh6** (MAIS TRADES): a #185 em 4h: RSI(2) de 4h > 90 numa das 6 velas anteriores e fecho de 4h abaixo do minimo da
  vela anterior. Stop 2 ATR(14) de 4h, alvo 1R, maximo 6 velas (1 dia). Hipotese: o mesmo, 6x mais frequente.
- **#187 s-ema20rej-d-bear-s2-tp1-mh3**: rejeicao na media descendente: maximo do dia >= EMA(20) diaria, fecho < EMA(20), EMA(20) < EMA(50) e BTC em baixa.
  Stop 2 ATR, alvo 1R, maximo 3 dias. Hipotese: o ressalto bate na resistencia dinamica e volta para baixo.
- **#188 s-ema20rej-4h-bear-s2-tp1-mh6** (MAIS TRADES): a #187 em velas de 4h (EMA 20 e EMA 50 de 4h). Stop 2 ATR(14) de 4h, alvo 1R, maximo 6 velas.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Risco conhecido: o dev tem pouca baixa (sobretudo 2022) -> as diarias podem ter < 60 trades por moeda.
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K99-K102). #185 t +0.61 (win 53%, so 18-26 trades por moeda, +0.5%/ano), #186 t -1.35 (BTC -0.12R),
#187 t -1.64 (win 45%), #188 t -1.39 (win 48%, pior mes -11%). Leitura: esperar a confirmacao do ressalto falhado no diario melhora o R (+0.05R vs
-0.10R da #177) mas quase nao ha sinais; em 4h e na rejeicao da media volta a ~-0.04R. 24 ideias de baixa (#165-#188), nenhuma com vantagem.

## 2026-11-23 cripto - sessao :30 (19h30) (4 ideias; ideias cripto testadas antes: ~102 (#100-#188); esta noite (desde 19h de 23-11): 8 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE DA NOITE (BTC abaixo da media de 200 dias -> demo experimental parada). `python best.py`: base K67 (#158), pontuacao 93, win rate 64%,
+86% total, pior ano -13.6% (2022: win 31%, -0.42R); perdas concentradas nas trades de 4-30 dias (+0.13R vs +0.46R em <= 1 dia).
Diagnostico das 24 ideias de baixa (#165-#188): TODAS as shorts perdem pela mesma razao: os ressaltos de mercado em baixa sao violentos
(2019, 2020, 2023, partes de 2022: +20-40% em dias). E as compras em sobrevenda (#169-#172) perdem porque compram ANTES de o ressalto comecar
(faca a cair). Caminho ainda nao testado: em vez de lutar contra os ressaltos, OPERA-LOS em long, mas so DEPOIS de comecarem (rutura de maximo
recente com o BTC em baixa). Fundamento: momentum de curto prazo (rutura) + fecho de shorts em cascata (short squeeze) tipico de cripto em baixa;
a #133 (rutura de 24h em long) foi a melhor ideia de perpetuos (positiva nas 3 moedas, 4/5 confirmacao, t 2.16) mas so operava em alta.
Todas: LONG, BTC em baixa (fechou o dia anterior abaixo da media de 200 dias), so alvo/stop/tempo, --venue perp, parametros fixos.
3 das 4 em 4h/1h (MAIS TRADES). Cabem na familia breakout da demo (side +1, btc "bear"), exceto a de 1h (filtro EMA 200 de 1h: ver se passar).
- **#189 l-dc20-4h-bear-s2-tp1-mh6**: fecho de 4h acima do maximo das 20 velas de 4h anteriores (~3 dias) + BTC em baixa -> long na abertura
  seguinte. Stop 2 ATR(14) de 4h, alvo 1R, maximo 6 velas (1 dia). Hipotese: o ressalto confirmado continua nas horas seguintes (squeeze).
- **#190 l-dc20-d-bear-s2-tp1-mh5**: a #189 no diario: fecho acima do maximo dos 20 dias anteriores + BTC em baixa. Stop 2 ATR(14) diario,
  alvo 1R, maximo 5 dias. Hipotese: rutura de 20 dias em baixa = ressalto grande a comecar. Risco: < 60 trades por moeda.
- **#191 l-dc20-4h-bear-s2-tp2-mh12**: = #189 com alvo 2R e o dobro do tempo para la chegar (12 velas = 2 dias). Hipotese: os ressaltos de baixa
  vao longe (+20-40%); alvo maior apanha mais da perna (menos win rate, mais R por trade).
- **#192 l-dc24-1h-bear-s3-tp2-mh24**: a #133 com o regime trocado: fecho de 1h acima do maximo das 24 velas anteriores, fecho acima da EMA 200
  de 1h e BTC em BAIXA. Stop 3 ATR(14) de 1h, alvo 2R, maximo 24 velas. Hipotese: a rutura intraday que funcionou em alta tambem funciona nos
  ressaltos de baixa. (mais trades)
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K103-K106). #191 (alvo 2R, max 2 dias) e a melhor ideia de baixa ate agora: t +2.45,
positiva nas 3 moedas (BTC +0.09R, ETH +0.24R, SOL +0.19R), confirmacao 5/5, +8.1%/ano, pior ano -1.4%; falha so o t >= 3.0.

## 2026-11-23 cripto - sessao :00 (20h) (4 ideias; ideias cripto testadas antes: ~106 (#100-#192); esta noite (desde 19h de 23-11): 12 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE DA NOITE (BTC abaixo da media de 200 dias -> demo experimental parada). `python best.py`: base geral K67 (#158), mas a prioridade
manda ideias de baixa; a melhor de baixa e a #191 (K105): l-dc20-4h-bear-s2-tp2-mh12. Diagnostico K105 (`best.py --label K105`):
- por ano: 2020 +21.5% e 2023 +17.6% (ressaltos em V), 2022 -1.4% (118 trades, win 45%, -0.01R: a baixa longa da ruturas que falham), 2021/2024 ~+2%;
- por duracao: trades <= 1 dia win 40% +0.15R; trades de 2-3 dias (a maioria acaba no tempo maximo de 12 velas) win 58% +0.18R ->
  quando o tempo acaba, a trade ainda costuma estar a ganhar: o ressalto continua depois dos 2 dias;
- 0.9 trades/semana, mediana de 7 dias sem trade entre entradas; t +2.45 (falta ~0.55).
4 variantes da #191, cada uma com UMA mudanca, parametros fixos, --venue perp, todas cabem na familia breakout da demo (side +1, btc "bear"):
- **#193 l-dc20-4h-bear-s2-tp2-mh30**: tempo maximo 30 velas (5 dias) em vez de 12. Hipotese: as saidas por tempo estao a cortar trades que
  ainda ganham (58% win); mais tempo deixa mais trades chegar aos 2R. Ataca o que o diagnostico mostra.
- **#194 l-dc10-4h-bear-s2-tp2-mh12** (MAIS TRADES): rutura do maximo das 10 velas de 4h anteriores (~40h) em vez de 20. Hipotese: os ressaltos
  de baixa comecam depressa; uma rutura mais curta entra mais cedo e da mais sinais (dias sem trade 7 -> menos).
- **#195 l-dc20-4h-bear-s15-tp2-mh12** (MAIS TRADES): stop 1.5 ATR(14) de 4h em vez de 2 (alvo continua 2R = 3 ATR). Hipotese: trades mais curtas
  libertam o lugar mais cedo para a reentrada seguinte (como a #157 em alta: mais trades); risco: custos pesam mais em R.
- **#196 l-dc20-4h-bear-s3-tp2-mh12**: stop 3 ATR(14) de 4h em vez de 2 (alvo 2R = 6 ATR). Hipotese: em baixa a volatilidade e alta e o stop de
  2 ATR e apanhado pelo ruido (2022: win 45%); stop mais largo sobe o win rate e os custos pesam menos em R. Ataca 2022.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Nota de desconfianca: sao variantes da melhor de 28 ideias de baixa; se uma passar, o pre (2018 foi baixa) e o holdout e que decidem.
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K107-K110). #193 t +2.84 (+8.2%/ano mas pior ano -14% em 2022), #194 t +1.47 (+60% de trades,
pior ano -21%), #195 t +2.74 (+9.3%/ano, pior ano -3.2%, 1.0 trades/semana), #196 t +1.67 (win 50%, pior ano -10%). Leitura: nenhuma vizinha da #191
passa o t 3.0 e todas pioram 2022; a #191 parece estar perto de um maximo local (desconfiar dos seus t 2.45). A rutura de 4h com BTC em baixa
ganha nos ressaltos em V (2020/2023) e perde ou empata na baixa longa (2022): o mesmo problema de regime das 24 anteriores, do outro lado.

## 2026-11-23 cripto - sessao :30 (20h30) (4 ideias; ideias cripto testadas antes: ~110 (#100-#196); esta noite (desde 19h de 23-11): 16 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE DA NOITE (BTC abaixo da media de 200 dias -> demo experimental parada). `python best.py`: base geral K67 (#158); a melhor de baixa
continua a ser a #191 (K105, l-dc20-4h-bear-s2-tp2-mh12, t +2.45, conf. 5/5, +8.1%/ano, pior ano -1.4%). Diagnostico K105:
- 2022 (baixa longa): 118 trades, win 45%, -0.01R -> metade das trades da #191 sao em 2022 e sao ruturas falsas; 2020/2023 (V) dao +0.5 a +0.8R;
- as vizinhas por parametros (#193-#196: tempo, rutura 10, stop 1.5/3) nao passam e pioram 2022 -> nao mexer mais nos numeros.
- 0.9 trades/semana, mediana de 7 dias sem trade entre entradas.
Por isso, 2 variantes que FILTRAM as ruturas falsas de 2022 com informacao nova (nao parametros), e 2 que ABREM MAIS TRADES com uma 2.a
estrategia na mesma carteira (corridas sozinhas para o veredicto e juntas com a #191 para a carteira). Todas --venue perp, parametros fixos.
- **#197 l-dc20-4h-bear-vol15-s2-tp2-mh12** (= #191 + volume): so entra se o volume da vela da rutura for > 1.5x a media do volume das 20 velas
  anteriores. Hipotese: um ressalto verdadeiro (fecho de shorts em cascata, compradores novos) traz volume; as ruturas falsas de 2022 sao de
  pouco volume. Ataca 2022; menos trades.
- **#198 l-dc20-4h-bear-btcbo-s2-tp2-mh12** (= #191 + amplitude): so entra se o BTC tambem fechou uma vela de 4h acima do maximo das suas 20 velas
  de 4h anteriores nesta vela ou nas 5 anteriores (ultimas 24h). Hipotese: os ressaltos que vao longe em cripto sao do mercado todo (o BTC lidera);
  uma rutura isolada de uma altcoin com o BTC parado e ruido. Ataca 2022. (Para o BTC e quase igual a #191.)
- **#199 s-dc20-4h-bear-s2-tp2-mh12** (MAIS TRADES, espelho da #191 em short): fecho de 4h abaixo do minimo das 20 velas anteriores + BTC em baixa
  -> short. Stop 2 ATR(14) de 4h, alvo 2R, maximo 12 velas. Hipotese: as quedas de capitulacao em baixa vao longe (como os ressaltos); a #184
  (alvo 1R, 6 velas, filtro EMA) dava ~0R, o alvo 2R deixa apanhar a perna toda. Pouco correlacionada com a #191 (lado oposto) -> mais trades.
- **#200 l-dc20-4h-bear-retest-s2-tp2-mh12** (MAIS TRADES, entrada em recuo depois da rutura): depois de uma rutura da #191 (nas 12 velas
  anteriores), entra long quando uma vela de 4h toca o nivel rompido (minimo <= maximo das 20 velas que foi quebrado) e fecha acima dele,
  BTC em baixa. Stop 2 ATR(14) de 4h, alvo 2R, maximo 12 velas. Hipotese: "rutura e reteste" — o antigo maximo vira suporte; entra a preco
  melhor que a #191 e da trades nos dias em que a #191 ja saiu.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Nota de desconfianca: 32 ideias de baixa ja testadas (#165-#196); sao variantes da melhor delas.
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K111-K116). **#197 (volume > 1.5x) e a 1.a ideia de baixa com t >= 3.0: t +3.34, positiva nas 3
moedas (BTC +0.21R, ETH +0.26R, SOL +0.30R), confirmacao 5/5, win 53%, +8.2%/ano, NENHUM ano negativo (2022 +1.5%, pior mes -5.6%)**, mas
SOL so tem 54 trades (< 60) -> REPROVADA pelo criterio oficial (nao se afina o filtro para chegar aos 60). O volume fez exatamente o previsto:
2022 passou de -1.4% (118 trades, -0.01R) para +1.5% e o R por trade subiu de +0.15 para +0.24. #198 (BTC tambem em rutura) t +2.16: o BTC
nao filtra melhor que o volume. #199 (short espelho) t -0.16: shorts de rutura em baixa perdem outra vez (2021 -18%); a carteira #191+#199 (K115)
fica pior (pior ano -17.9%). #200 (reteste) t +1.71, SOL negativa; a carteira #191+#200 (K116) abre +30% de trades (53/ano) com pior ano -1.1%
mas +7.2%/ano (menos que a #191 sozinha por trade). Mudanca no motor: load_crypto passa a ler o volume (so usado pela #197; resultados antigos iguais,
#191 re-corrida da t +2.45 igual).

## 2026-11-27 cripto - sessao :00 (02h, noite intensiva) (4 ideias; ideias cripto testadas antes: ~114 (#100-#200); esta noite (desde 19h de 26-11): 4 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE: BTC abaixo da media de 200 dias. `python best.py`: base geral K67 (#158, so opera com BTC em alta); a melhor ideia de BAIXA e a
#197 (K111, l-dc20-4h-bear-vol15-s2-tp2-mh12): t +3.34, conf. 5/5, win 53%, +0.24R, nenhum ano negativo, mas SOL 54 trades (< 60).
O que falha / o que aprendemos: o filtro de volume (> 1.5x a media das n velas anteriores) foi a UNICA mudanca que tirou as ruturas falsas
de 2022 (de -0.01R para +0.24R por trade); falta-lhe frequencia (0.6 trades/semana). Nao se mexe no limiar (1.5x) nem na rutura (20).
Plano: levar o MESMO filtro de volume (1.5x, fixo) a outros horizontes, um por estilo, para ganhar trades e ver se o efeito e geral
(se for so na #197, desconfiar). Cada uma = ideia anterior + UMA mudanca (o volume). Todas --venue perp, parametros fixos, familia breakout
da demo (vol_mult ja suportado em sr/demo_spec.py).
- **#201 l-dc96-15m-bear-vol15-s3-tp2-mh32** (SCALPING, MAIS TRADES): fecho de 15m acima do maximo das 96 velas de 15m anteriores (24h) com
  volume > 1.5x a media das 96 anteriores, BTC em baixa -> long. Stop 3 ATR(14) de 15m, alvo 2R, maximo 32 velas (8h). Hipotese: a rutura de
  24h (#133/#192) com o filtro que separa ressaltos verdadeiros (fecho de shorts, volume) do ruido; perp custa 0.14% ida e volta.
- **#202 l-dc24-1h-bear-vol15-s3-tp2-mh24** (DAY TRADE, MAIS TRADES): = #192 (rutura de 24 velas de 1h, EMA 200 de 1h, BTC em baixa, stop 3 ATR,
  alvo 2R, max 24h) + volume > 1.5x a media das 24 anteriores. Hipotese: o volume fez a #191 passar de t 2.45 para 3.34; a #192 tinha o mesmo defeito.
- **#203 s-dc20-4h-bear-vol15-s2-tp2-mh12** (SWING, 2.a estrategia, MAIS TRADES na carteira): = #199 (short na quebra do minimo de 20 velas de 4h,
  BTC em baixa, stop 2 ATR, alvo 2R, max 2 dias) + volume > 1.5x. Hipotese: a capitulacao verdadeira vem com volume; as quebras de pouco volume
  sao as que revertem (2021 -18% na #199). Corrida sozinha (veredicto) e junta com a #197 (carteira).
- **#204 l-dc20-4h-bear-vol15-s2-tp1-mh6** (DAY TRADE 4h, max 24h): = #189 (rutura de 20 velas de 4h, BTC em baixa, stop 2 ATR, alvo 1R, max 6 velas)
  + volume > 1.5x. Hipotese: o mesmo filtro com alvo curto sobe o win rate (> 55%) e encurta as trades para o estilo day trade.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Nota de desconfianca: 36 ideias de baixa ja testadas; isto testa se o efeito do volume e geral ou sorte da #197.
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K117-K121). #201 scalping 15m t -1.62 (pior ano -89.6% em 2022: o volume nao salva a rutura
em 15m). #202 1h t +1.99, positiva nas 3 moedas, conf. 4/5, win 47%, 81 trades/ano, +6.0%/ano, pior ano -9.4% (quase passa -> SPECS, demo
Day trade). #203 short 4h t +0.43 (antes -0.16); carteira #197+#203 (K121) +8.4%/ano mas pior ano -4.2% e pior mes -9.3% -> pior que a #197 so.
#204 alvo 1R t +1.86, conf. 5/5, win 54%, pior ano -1.2% (quase passa -> SPECS); o alvo 1R corta o R da #197 para um terco sem subir o win rate.
Leitura: o filtro de volume ajuda em todos os horizontes (melhora sempre a ideia de partida), mas so a #197 (4h, 2R, 2 dias) passa o t 3.0;
o efeito e real mas pequeno; em 15m os custos dominam.

## 2026-11-27 cripto - sessao :30 (02h30, noite intensiva) (4 ideias; ideias cripto testadas antes: ~118 (#100-#204); esta noite (desde 19h de 26-11): 8 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE: BTC abaixo da media de 200 dias. `python best.py`: base geral K67 (#158, so opera com BTC em alta); a melhor de BAIXA continua a #197
(K111, rutura de 20 velas de 4h com volume > 1.5x, t +3.34, win 53%, nenhum ano negativo, mas SOL 54 trades < 60).
O que falha: todas as entradas de baixa ate agora sao RUTURAS (comprar forca); o volume ajuda sempre mas falta frequencia e em 15m os custos
dominam. Nunca testamos o lado oposto do mesmo sinal de volume: a CAPITULACAO (selling climax de Wyckoff): numa baixa, o fundo de curto prazo
aparece numa vela que faz um minimo novo com volume muito acima do normal e fecha na metade de cima da propria vela (os vendedores forcados
despejam, os compradores absorvem). E informacao nova (minimo novo + volume + rejeicao), nao parametros da #197. Para ver se e geral, o
MESMO sinal em 3 horizontes (um por estilo) e o espelho em short (upthrust: maximo novo com volume que fecha na metade de baixo).
Parametros fixos copiados das ideias irmas (volume 1.5x, stops/alvos/tempos de #201/#202/#197). Todas --venue perp.
- **#205 l-climax96-15m-bear-vol15-s3-tp2-mh32** (SCALPING): vela de 15m com minimo < minimo das 96 velas anteriores (24h), volume > 1.5x a media
  das 96 anteriores e fecho >= meio da vela ((fecho-minimo)/(maximo-minimo) >= 0.5), BTC em baixa -> long. Stop 3 ATR(14) de 15m, alvo 2R, max 32 velas (8h).
- **#206 l-climax24-1h-bear-vol15-s3-tp2-mh24** (DAY TRADE): o mesmo em 1h, minimo de 24 velas, media de volume de 24. Stop 3 ATR, alvo 2R, max 24h.
- **#207 l-climax20-4h-bear-vol15-s2-tp2-mh12** (SWING): o mesmo em 4h, 20 velas. Stop 2 ATR, alvo 2R, max 12 velas (2 dias). Pouco correlacionada
  com a #197 (compra no fundo, a #197 compra a rutura) -> candidata a 2.a estrategia da carteira (MAIS TRADES).
- **#208 s-upthrust20-4h-bear-vol15-s2-tp2-mh12** (SWING short): vela de 4h com maximo > maximo das 20 anteriores, volume > 1.5x e fecho <= meio da
  vela, BTC em baixa -> short. Stop 2 ATR, alvo 2R, max 12 velas. Hipotese: o ressalto que falha com volume (compradores apanhados) volta a cair.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Nota de desconfianca: 40 ideias de baixa ja testadas (#165-#204).
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K122-K125), nenhuma positiva nas 3 moedas. #205 15m t -5.06 (-0.13R, pior ano -83%); #206 1h
t -2.93 (-0.11R, pior ano -31%); #207 4h t +0.09 (so o BTC positivo, +0.17R; ETH/SOL negativas; conf. 0/5); #208 upthrust short t -0.91 (win 40%).
Leitura: em baixa, comprar o minimo novo com volume e apanhar a faca a cair em todos os horizontes (pior quanto mais curto); o maximo novo com
volume tambem nao e armadilha (o short perde). Ou seja, o volume em cripto confirma a DIRECAO da vela que rompe: a #197 (comprar a rutura para
cima com volume) e o lado certo; nao ha "absorcao" mecanica a explorar. Nada entra em SPECS. Scalping 15m em baixa: 0 de 2 tentativas com volume.

## 2026-11-27 cripto - sessao :00 (03h, noite intensiva) (4 ideias; ideias cripto testadas antes: ~122 (#100-#208); esta noite (desde 19h de 26-11): 12 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE: BTC abaixo da media de 200 dias. `python best.py`: base geral K67 (#158, so opera com BTC em alta); a melhor de BAIXA continua a #197
(K111, rutura de 20 velas de 4h com volume > 1.5x, BTC em baixa, stop 2 ATR, alvo 2R, max 2 dias: t +3.34, win 53%, nenhum ano negativo, SOL 54 < 60).
O que falha: a #197 e o unico sinal de baixa com vantagem, mas so da ~0.6 trades/semana; levar o sinal para velas mais curtas (#201 15m, #202 1h)
cria ruturas novas, quase todas ruido (o volume de 15m/1h nao separa). As sessoes 02h/02h30 mostraram que o volume confirma a DIRECAO.
Ideia nova (nao testada): usar a rutura de 4h com volume da #197 so como CONTEXTO (24h depois do sinal ha momento verdadeiro) e entrar em
velas curtas num RECUO dentro desse momento (RSI(2) < 10, o recuo classico de Connors), em vez de comprar a propria rutura. Assim o sinal
de 4h (que tem vantagem) gera varias entradas curtas com stop curto -> MAIS TRADES e estilo scalping/day trade. O sinal de 4h e calculado
sobre velas de 4h feitas a partir das velas curtas e so fica disponivel DEPOIS de a vela de 4h fechar (sem lookahead).
Parametros fixos: RSI(2) < 10, contexto = sinal nas ultimas 6 velas de 4h (24h), volume 1.5x e rutura 20 como na #197. Todas --venue perp.
- **#209 l-pb15m-ctx197-rsi2-s3-tp2-mh32** (SCALPING): sinal da #197 nas ultimas 24h + RSI(2) de 15m < 10 -> long. Stop 3 ATR(14) de 15m,
  alvo 2R, max 32 velas (8h). Hipotese: comprar o recuo de 15m dentro de um ressalto confirmado tem mais win rate e mais trades que a #201.
- **#210 l-pb1h-ctx197-rsi2-s3-tp2-mh24** (DAY TRADE): o mesmo em 1h (RSI(2) de 1h < 10), stop 3 ATR de 1h, alvo 2R, max 24 velas (24h).
- **#211 l-pb4h-ctx197-rsi2-s2-tp2-mh12** (SWING): o mesmo em 4h (RSI(2) de 4h < 10 com o sinal da #197 nas 6 velas de 4h anteriores),
  stop 2 ATR, alvo 2R, max 12 velas (2 dias). Hipotese: o recuo depois da rutura e a 2.a entrada da mesma tendencia (pouco sobreposta a #197).
- **#212 l-pb15m-ctx202-rsi2-s3-tp2-mh32** (SCALPING, contexto mais frequente): contexto = sinal da #202 (rutura de 24 velas de 1h com volume
  > 1.5x, acima da EMA 200 de 1h, BTC em baixa) nas ultimas 12 velas de 1h + RSI(2) de 15m < 10 -> long. Stop 3 ATR de 15m, alvo 2R, max 32 velas.
  Hipotese: a #202 e positiva nas 3 moedas (t 1.99) e dispara ~81/ano: mais contextos -> mais trades de scalping.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Nota de desconfianca: 44 ideias de baixa ja testadas (#165-#208).
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K126-K129), nenhuma positiva nas 3 moedas. #209 15m t -1.84 (BTC -0.15R, win 47%, 2.3 trades/moeda/sem.;
carteira +2.5%/ano, pior ano -10.8%); #210 1h t -1.36 (win 43%, pior ano -12.7%); #211 4h t +0.40 (ETH/SOL positivas, BTC negativa, so 14-23 trades por moeda);
#212 15m no contexto da #202 t -1.43 (conf. 2/5). Leitura: o contexto da #197 nao passa vantagem aos recuos: depois da rutura com volume o preco
continua sem dar recuo, e quando o RSI(2) cai abaixo de 10 e porque o ressalto ja falhou (comprar a fraqueza dentro de uma baixa perde, como
nas ideias de sobrevenda #166-#172). O ganho da #197 vem de SEGURAR a trade da rutura. Nada entra em SPECS. Scalping 15m em baixa: 0 de 4.

## 2026-11-27 cripto - sessao :30 (03h30, noite intensiva) (4 ideias; ideias cripto testadas antes: ~126 (#100-#212); esta noite (desde 19h de 26-11): 16 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE: BTC abaixo da media de 200 dias. `python best.py`: base geral K67 (#158, so opera com BTC em alta); a melhor de BAIXA continua a #197
(K111, rutura de 20 velas de 4h com volume > 1.5x: t +3.34, win 53%, nenhum ano negativo, mas SOL 54 trades < 60, 0.6 trades/semana).
O que falha: as ruturas de canal (maximo de N velas) em velas curtas sao quase todas ruido; o recuo e a capitulacao perdem. A licao das 3 sessoes
da noite: em baixa ganha-se a SEGURAR o movimento forte na direcao da vela (momentum de curto prazo), nao a comprar fraqueza.
Ideia nova (familia nunca testada em cripto): a RUTURA DE VOLATILIDADE de Larry Williams (muito usada em BTC): o nivel de rutura e a ABERTURA do dia
(UTC) + 0.5 x a amplitude (maximo - minimo) do dia anterior. Diferente do canal de N velas: o nivel adapta-se a volatilidade recente e mede um
movimento grande DENTRO do dia (o "dia de tendencia"), que costuma continuar ate ao fim da sessao. So o 1.o sinal de cada dia. k = 0.5 (o valor
classico, fixo). Testada em 3 horizontes (um por estilo) e o espelho em short (a direcao da tendencia de baixa). Todas --venue perp, BTC em baixa.
- **#213 l-vbo05-1h-bear-s3-tp2-mh24** (DAY TRADE): fecho de 1h > abertura do dia UTC + 0.5 x amplitude do dia anterior (1.o sinal do dia), BTC em baixa
  -> long. Stop 3 ATR(14) de 1h, alvo 2R, maximo 24 velas (24h). Hipotese: o dia de tendencia para cima dentro da baixa (fecho de shorts) continua.
- **#214 s-vbo05-1h-bear-s3-tp2-mh24** (DAY TRADE short): fecho de 1h < abertura do dia - 0.5 x amplitude do dia anterior (1.o do dia), BTC em baixa
  -> short. Stop 3 ATR, alvo 2R, max 24h. Hipotese: o dia de tendencia para baixo a favor da tendencia maior continua (testa a direcao).
- **#215 l-vbo05-15m-bear-s3-tp2-mh32** (SCALPING): o mesmo nivel que a #213, mas em velas de 15m (entra mais cedo), stop 3 ATR(14) de 15m, alvo 2R,
  maximo 32 velas (8h). Hipotese: a mesma vantagem com stop mais curto; se perder, confirma que em 15m os custos dominam.
- **#216 l-wvbo05-4h-bear-s2-tp2-mh12** (SWING): versao semanal: fecho de 4h > abertura da semana (segunda 00h UTC) + 0.5 x amplitude da semana
  anterior (1.o sinal da semana), BTC em baixa -> long. Stop 2 ATR(14) de 4h, alvo 2R, maximo 12 velas (2 dias), como a #197.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Nota: familia nova para a demo (nao esta em SPECS); se passar, precisa de engine.ts + demo_spec.py + testes, sem deploy.
Nota de desconfianca: 48 ideias de baixa ja testadas (#165-#212).
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K130-K133). #213 1h t +1.60, positiva nas 3 moedas (+0.07R, win 45%), conf. 3/5, ~2 trades/semana,
+7.1%/ano, pior ano -3.2% mas pior mes -14.6% (quase passa). #214 short 1h t +0.47 (SOL negativa). #215 15m t -0.29 (pior ano -52% em 2022; scalping em
baixa 0 de 5). #216 semanal 4h t +1.85, positiva nas 3 (+0.19R, win 54%), conf. 3/5, pior mes -3.5%, mas so 33-50 trades por moeda.
Leitura: a rutura de volatilidade confirma o padrao da noite (em baixa ganha o LONG no movimento forte, 4h/1h melhor que 15m, short pior), mas
nenhuma chega ao t 3.0. #213 e #216 quase passam, mas a familia (abertura do periodo + k x amplitude) NAO existe na demo (sr/demo_spec.py):
nao entram em SPECS sem mexer no engine.ts (fica como proximo passo para o chat).

## 2026-11-27 cripto - sessao :00 (04h, noite intensiva, ultima) (4 ideias; ideias cripto testadas antes: ~130 (#100-#216); esta noite (desde 19h de 26-11): 20 de 20 com esta sessao) - registadas antes de correr
PRIORIDADE: BTC abaixo da media de 200 dias. Base de baixa: #197 (K111, rutura de 20 velas de 4h com volume > 1.5x, BTC em baixa, stop 2 ATR, alvo 2R,
max 12 velas: t +3.34, win 53%, nenhum ano negativo, mas SOL 54 trades < 60, 0.6 trades/semana).
O que falha: frequencia (SOL < 60) e, nas velas curtas, ruido. Licao da noite: em baixa ganha-se a SEGURAR o movimento forte na direcao da rutura;
os recuos (#209-#212) e as capitulacoes (#205-#208) perdem. Plano: (a) testar se segurar mais tempo ajuda (o ganho vem de segurar), (b) mais ruturas
com o mesmo filtro de volume, (c) usar o contexto da #197 nao para recuos mas para CONTINUACAO (rutura curta com volume dentro de um ressalto de 4h
ja confirmado) em scalping e day trade. Cada uma = ideia anterior + UMA mudanca. Parametros fixos. Todas --venue perp.
- **#217 l-dc20-4h-bear-vol15-s2-tp2-mh24** (SWING): = #197 com maximo de 24 velas de 4h (4 dias) em vez de 12. Hipotese: parte das trades da #197
  sai pelo tempo antes do alvo 2R; se o ganho vem de segurar, mais tempo sobe o R por trade sem baixar o win rate.
- **#218 l-dc10-4h-bear-vol15-s2-tp2-mh12** (SWING, MAIS TRADES): = #197 com rutura de 10 velas de 4h (40h) em vez de 20. Hipotese: o volume e que separa
  as ruturas verdadeiras; um canal mais curto da mais sinais (SOL > 60) e o filtro de volume mantem a qualidade.
- **#219 l-dc96-15m-ctx197-vol15-s3-tp2-mh32** (SCALPING, MAIS TRADES): = #201 (rutura de 96 velas de 15m com volume > 1.5x, BTC em baixa, stop 3 ATR,
  alvo 2R, max 32 velas) + so quando o sinal da #197 disparou numa das ultimas 6 velas de 4h FECHADAS (24h). Hipotese: a #201 perdia em ruido; dentro
  de um ressalto de 4h confirmado, a rutura de 15m e continuacao (a direcao certa, segundo a noite), nao ruido.
- **#220 l-dc24-1h-ctx197-vol15-s3-tp2-mh24** (DAY TRADE, MAIS TRADES): = #202 (rutura de 24 velas de 1h com volume > 1.5x, acima da EMA 200 de 1h,
  BTC em baixa, stop 3 ATR, alvo 2R, max 24h) + contexto da #197 nas ultimas 6 velas de 4h fechadas. Hipotese: o mesmo filtro de qualidade na #202
  (t 1.99, positiva nas 3) tira as ruturas de 1h fora de um ressalto confirmado.
Fasquia: criterio oficial (>= 60 trades por moeda, positiva em cada, t >= 3.0, confirmacao >= 3/5); depois pre e holdout uma vez.
Nota de desconfianca: 52 ideias de baixa ja testadas (#165-#216); #217/#218 sao vizinhas da #197 (se passarem, desconfiar de afinacao).
Resultado (dev 2019-2024, perp): as 4 REPROVADAS (K134-K137). #217 (4 dias) t +3.27, positiva nas 3 (+0.28R, win 50%), conf. 4/5, +8.5%/ano, pior ano -3.1%,
pior mes -4.6%, mas SOL 54 < 60 (igual a #197: segurar mais tempo quase nao muda nada). #218 (canal 10) t +2.43, conf. 5/5, SOL 81 trades, +6.0%/ano,
pior ano -3.4%, pior mes -8.0% (quase passa). #219 15m t -0.50 (pior ano -12.9%; scalping em baixa 0 de 6). #220 1h t +0.52 (SOL negativa).
Leitura: o contexto da #197 nao melhora ruturas curtas (como nao melhorou recuos): a vantagem esta na propria vela de 4h com volume. Mais trades
na mesma familia (canal 10) diluem o t. #217 e #218 entram em SPECS (familia breakout, ja suportada); nao mudam a demo (t abaixo da atual + 0.3).

## 2026-11-27 (Claude, chat com o Antonio: "faz os proximos passos")
- **#221 carteira-8 #197** (SWING, MAIS TRADES, nao e afinacao): a MESMA #197 (l-dc20-4h-bear-vol15-s2-tp2-mh12, parametros iguais) corrida como
  carteira nas 8 moedas (BTC, ETH, SOL, XRP, ADA, DOGE, LINK, AVAX), perp, maximo 4 trades abertas. Hipotese: a vantagem da #197 aparece em
  4/5 moedas de confirmacao; em 8 moedas a carteira passa de ~0.6 para ~1.5 trades/semana sem mudar a regra. O criterio oficial NAO muda
  (BTC/ETH/SOL >= 60 continua a falhar por SOL 54): isto mede so a carteira para a demo.
- **#222 carteira-8 #217** (igual, com a #217 = #197 com maximo 4 dias).
Resultado (dev 2019-2024, perp, 8 moedas, max 4 abertas): #221 positiva nas 8 moedas (+0.03R DOGE a +0.30R SOL), t +3.60, win 48%,
+0.16R/trade, carteira +14.3%/ano (4/6 anos >= 14%), pior ano -1.2% (2021), pior mes -6.5%, pior queda -17.1%, 79 trades/ano (~1.5/semana), K138.
Pre 2017-18 (so BTC/ETH/XRP/ADA tem dados): +18.1%/ano, 2018 (ano de baixa) +31%, win 58%, pior mes -2.3%. #222 (4 dias): +12.4%/ano,
pior ano -3.4%, DOGE e LINK negativas, K139: pior que a #221. Leitura: e a primeira estrategia de mercado em baixa que se aguenta em 8 moedas
e no pre; continua a NAO passar o criterio oficial (SOL 54 < 60) e o holdout 2025-26 nao foi aberto. Entra na demo Swing (substitui a #191).

- **#223 diario da demo** (s-rsi2-15m-long): vai testar So sair quando o RSI(2) passar 70 (era 60), para o ganho cobrir os custos. Proposta por 2 perda(s) ao vivo. Regra fixa do journal_lab.py: aplica se t >= t atual + 0.3, R/trade nao piora e trades >= 50%.
  Resultado #223: #223: antes t -15.95, -0.119R/trade, win 56%, 7091 trades -> depois t -14.33, -0.119R/trade, win 57%, 7403 trades (BTC -0.15R, ETH -0.14R, SOL -0.05R). APLICADA: a demo passa a usar a variante. Atencao: continua negativa em alguma moeda (so para ver ao vivo).
  CORRECAO (Claude no chat, mesmo dia): a regra aplicou a #223 so porque o t subiu com MAIS trades, com o R por trade igual (-0.119R).
  Isso nao e melhoria. A regra passou a exigir tambem R por trade +0.02R acima do atual (journal_lab.py). Com a regra corrigida a #223
  e REJEITADA e a demo Scalping continua com a #124. Nenhuma outra mudanca foi testada com a regra antiga.

- **#224 diario da demo** (l-dc24-1h-bear-vol15-s3-tp2-mh24): vai testar Pedir volume 2.0x a media na rutura (era 1.5). Proposta por 1 perda(s) ao vivo. Regra fixa do journal_lab.py: aplica se R/trade sobe >= 0.02R, t >= t atual + 0.3 e trades >= 50%.
  Resultado #224: #224: antes t +1.99, +0.091R/trade, win 47%, 605 trades -> depois t +2.46, +0.125R/trade, win 49%, 506 trades (BTC +0.15R, ETH +0.13R, SOL +0.07R). APLICADA: a demo passa a usar a variante.

- **#225 diario da demo** (s-rsi2-15m-long): vai testar So entrar com RSI(2) abaixo de 3 (era 5): sobrevenda mais extrema. Proposta por 1 perda(s) ao vivo. Regra fixa do journal_lab.py: aplica se R/trade sobe >= 0.02R, t >= t atual + 0.3 e trades >= 50%.
  Resultado #225: #225: antes t -15.95, -0.119R/trade, win 56%, 7091 trades -> depois t -10.79, -0.113R/trade, win 56%, 3821 trades (BTC -0.16R, ETH -0.12R, SOL -0.05R). REJEITADA (R por trade nao subiu 0.02R): a estrategia fica como esta.

## 2026-11-27 cripto - sessao :00 (19h) (3 ideias com a #225 do diario; ideias cripto testadas antes: ~134 (#100-#225); esta noite (desde 19h de 27-11): 3 de 10 com esta sessao; limite reduzido) - registadas antes de correr
BTC continua abaixo da media de 200 dias: ideias para baixa. Scalping parado (0 de 6 em baixa). Licao da #221: a vantagem das ruturas de 4h com volume
aparece em 8 moedas e a carteira de 8 moedas dobra a frequencia SEM mudar a regra. Esta sessao aplica a mesma medicao (carteira de 8 moedas,
max 4 abertas, parametros iguais aos ja registados, nada afinado) as duas vizinhas que QUASE passaram e eram positivas em todas as moedas de confirmacao.
- **#226 carteira-8 #204** (DAY TRADE, 4h, max 6 velas = 24h, MAIS TRADES e WIN RATE): l-dc20-4h-bear-vol15-s2-tp1-mh6 (alvo 1R) nas 8 moedas, max 4 abertas.
  Hipotese: a #204 tem win 54%, confirmacao 5/5 e pior ano -1.2%, mas poucas trades (t 1.86). Em 8 moedas a frequencia ~2.5x e o t sobe se a vantagem e real.
  Objetivo: win rate >= 50% com pior ano perto de 0 e trades curtas (o Antonio nao quer ficar dias em trade).
- **#227 carteira-8 #218** (SWING, MAIS TRADES): l-dc10-4h-bear-vol15-s2-tp2-mh12 (canal de 10 velas de 4h) nas 8 moedas, max 4 abertas.
  Hipotese: a #218 e positiva nas 3 moedas e 5/5 na confirmacao, com SOL 81 trades; em 8 moedas pode chegar a ~2-3 trades/semana com a mesma regra.
  Risco: pior mes -8.0% na #218 (pode piorar com mais trades abertas ao mesmo tempo).
O criterio oficial (BTC/ETH/SOL) NAO muda: isto mede so a carteira. Comparar com a #221 (K138: +14.3%/ano, win 48%, pior ano -1.2%, pior mes -6.5%, ~1.5/semana).
Resultado (dev 2019-2024, perp, 8 moedas, max 4 abertas): #226 (K144) positiva nas 8 moedas (+0.008R LINK a +0.162R ADA), t +2.79, win 54%, +0.077R/trade,
carteira +10.8%/ano, TODOS os 6 anos positivos (pior 2019 +6.7%), pior mes -8.5%, pior queda -17.9%, 93 trades/ano (~1.8/semana), trades <= 24h.
#227 (K143) positiva nas 8, t +2.99, win 46%, +0.112R/trade, +9.8%/ano, pior ano -5.7% (2019), pior mes -9.9%, 105 trades/ano.
Leitura: com alvo 1R e saida em 24h a mesma rutura da o melhor perfil de consistencia visto ate agora (nenhum ano negativo, win > 50%), mas
menos % ao ano que a #221 e um pior mes de -8.5% (varias trades abertas em simultaneo perdem juntas: moedas muito correlacionadas). Nenhuma passa
o criterio oficial (t das 3 moedas < 3). Ambas entram em SPECS (positivas em todas). Proximo: atacar o pior mes (correlacao entre moedas: max 2 abertas?).

## 2026-11-27 cripto - sessao :00 (20h) (3 ideias; ideias cripto testadas antes: ~137 (#100-#227); esta noite (desde 19h de 27-11): 6 de 10 com esta sessao; limite reduzido) - registadas antes de correr
BTC abaixo da media de 200 dias: ideias para baixa. Scalping parado (regra suspensa em baixa): day trade e swing, em carteira de 8 moedas.
Base do best.py: K67 (#158, so opera com BTC em alta: nao serve no regime atual). O que falha nas carteiras de 8 moedas de baixa (#221 K138, #226 K144):
o PIOR MES (-6.5% e -8.5%): as 8 moedas sao muito correlacionadas e as ruturas com volume disparam juntas; 4 trades abertas = 4R em risco no mesmo
movimento. As outras metricas estao boas (#226: todos os anos positivos, win 54%). Duas ideias atacam isso, uma abre MAIS TRADES. Parametros fixos.
- **#228 carteira-8 #226 com max 2 abertas** (DAY TRADE 4h, max 24h): l-dc20-4h-bear-vol15-s2-tp1-mh6 nas 8 moedas, --max-open 2 (antes 4).
  Hipotese: o pior mes vem de perdas simultaneas; com no maximo 2R em risco ao mesmo tempo o pior mes deve ficar perto de -5% ou melhor.
  Custo esperado: menos trades (~1.8 -> ~1.3/semana) e menos % ao ano. Mede-se pior mes, pior ano, win, %/ano, trades/semana.
- **#229 carteira-8 #202+#224** (DAY TRADE 1h, max 24h, MAIS TRADES): l-dc24-1h-bear-vol20-s3-tp2-mh24 = #202 (rutura de 24 velas de 1h,
  acima da EMA 200 de 1h, BTC em baixa, stop 3 ATR, alvo 2R, max 24h) com volume > 2x (a mudanca que o diario aplicou na #D3, #224) nas 8 moedas, max 4.
  Hipotese: a #224 e positiva nas 3 moedas (t 2.46); como na #221/#226, a mesma regra em 8 moedas deve dobrar as trades e subir o t.
- **#230 carteira-8 #221 com max 2 abertas** (SWING 4h, ate 2 dias): l-dc20-4h-bear-vol15-s2-tp2-mh12 nas 8 moedas, --max-open 2 (antes 4).
  Hipotese igual a #228 para a carteira da demo Swing (K138: +14.3%/ano, pior mes -6.5%): cortar o risco junto deve levar o pior mes para > -5%.
Nota tecnica: testes com --max-open diferente de 4 (e de 0) gravam o teste com sufixo -mo<n> (nao pisam #221/#226).
O criterio oficial (BTC/ETH/SOL) NAO muda.
Resultado (dev 2019-2024, perp, 8 moedas): #228 (K145) +4.8%/ano (antes +10.8%), todos os anos positivos (pior +3.3%), pior mes -5.2% (antes -8.5%),
win 53%, 64 trades/ano: o limite 2 corta metade do ganho e quase nao melhora o pior mes -> pior que a #226.
#229 (K146) t 8 moedas +3.76 (3 moedas 2.46), positiva nas 8, win 46%, +9.8%/ano, mas pior ano -11.9% (2022) e pior mes -14.2%, 144 trades/ano.
#230 (K147) +10.4%/ano (antes +14.3%), pior ano -0.1% (antes -1.2%), pior mes -3.4% (antes -6.5%), win 50%, pior queda -10%, 51 trades/ano:
o melhor perfil de consistencia em baixa (cumpre win >= 50%, pior mes > -5%, pior ano ~0), mas so ~1 trade/semana e < 14%/ano.
Leitura: o limite de abertas funciona no swing (alvo 2R, trades de dias, perdas juntas) e nao no day trade com alvo 1R. A #229 da mais trades mas
os anos maus sao fundos. Proximo: #229 com max 2 abertas (mesma licao) e juntar #230 + #226 numa carteira (swing + day trade, ~2.5/semana).


## 2026-11-27 cripto - sessao :00 (21h) (3 ideias; ideias cripto testadas antes: ~140 (#100-#230); esta noite (desde 19h de 27-11): 9 de 10 com esta sessao; limite reduzido) - registadas antes de correr
BTC abaixo da media de 200 dias: ideias para baixa, day trade e swing em carteira de 8 moedas (scalping parado em baixa). journal_lab: sem mudancas propostas.
Base do best.py: K67 (#158, so opera com BTC em alta: nao serve no regime atual). O que falha nas carteiras de baixa: a #230 (K147) cumpre win 50%,
pior mes -3.4%, pior ano -0.1%, mas so ~1 trade/semana e +10.4%/ano; a #229 (K146) da ~2.8 trades/semana mas pior ano -11.9% e pior mes -14.2%
(perdas juntas nas 8 moedas e muitas perdas no alvo 2R). Licao da sessao 20h: o limite de abertas funciona quando as perdas vem juntas (swing).
Parametros fixos, nada afinado:
- **#231 carteira-8 #229 com max 2 abertas** (DAY TRADE 1h, max 24h): l-dc24-1h-bear-vol20-s3-tp2-mh24 nas 8 moedas, --max-open 2 (antes 4).
  Hipotese: como na #230, com no maximo 2R em risco ao mesmo tempo o pior mes (-14.2%) e o pior ano (-11.9%) devem encolher muito; custo: menos trades.
- **#232 carteira-8 #230 + #229** (SWING 4h + DAY TRADE 1h, MAIS TRADES): --ideas l-dc20-4h-bear-vol15-s2-tp2-mh12,l-dc24-1h-bear-vol20-s3-tp2-mh24
  nas 8 moedas, --max-open 3 (2 da licao da #230 + 1 lugar para a 2.a estrategia), 1 posicao por moeda.
  Hipotese: timeframes diferentes (4h vs 1h) dao entradas em alturas diferentes; juntas devem chegar a ~2 trades/semana com o pior mes da #230 (~-5%).
- **#233 carteira-8 #229 com alvo 1R** (DAY TRADE 1h, max 24h, WIN RATE): l-dc24-1h-bear-vol20-s3-tp1-mh24 (igual a #229, alvo 1R em vez de 2R), 8 moedas, max 4.
  Hipotese: na rutura de 4h o alvo 1R (#226 vs #221) subiu o win de 48% para 54% e deixou todos os anos positivos; o mesmo deve acontecer em 1h
  (a #229 tem win 46%). Risco: com stop de 3 ATR o alvo 1R fica perto e os custos pesam mais por trade.
O criterio oficial (BTC/ETH/SOL) NAO muda.
Resultado (dev 2019-2024, perp, 8 moedas): #231 (K148) +8.7%/ano (antes +9.8%), TODOS os anos positivos (pior 2022 +1.5%, antes -11.9%), pior mes -5.6%
(antes -14.2%), pior queda -14.6%, win 46%, 91 trades/ano: o limite de 2 abertas tambem funciona no day trade de 1h (alvo 2R). -> SPECS.
#232 (K149) +8.7%/ano, pior ano -9.3%, pior mes -9.5%, win 45%, 124 trades/ano: juntar as duas ruturas dilui (disparam no mesmo movimento).
#233 (K150) win 54% (antes 46%) mas +0.062R/trade (antes +0.118R), +8.0%/ano, pior ano -12.0%, pior mes -12.2%: o alvo 1R em 1h perde para os custos.
Leitura: em baixa, o que segura o pior mes e o limite de risco junto (max 2 abertas), nao o alvo nem juntar estrategias parecidas. Proximo: uma 2.a
estrategia POUCO correlacionada com as ruturas (ex.: short em baixa ou ressalto de sobrevenda) para subir a frequencia sem somar perdas juntas.


## 2026-11-27 cripto - sessao :00 (22h) (1 ideia; ideias cripto testadas antes: ~143 (#100-#233); esta noite (desde 19h de 27-11): 10 de 10 com esta sessao; limite reduzido) - registada antes de correr
BTC abaixo da media de 200 dias. journal_lab: sem mudancas propostas. Base do best.py: K67 (#158, so opera com BTC em alta: nao serve agora).
O que falha: a #232 (K149, #230 + #229 com max 3 abertas) ficou pior que cada uma sozinha (pior ano -9.3%, pior mes -9.5%): as duas ruturas
disparam no mesmo movimento e 3R em risco junto voltam a somar perdas. As licoes #230/#231 dizem que o que segura o pior mes e o limite de risco
junto (max 2), e ambas tem TODOS os anos >= -0.1% com max 2. Os shorts e os ressaltos em baixa ja reprovaram todos (#165-#188, #205-#208).
- **#234 carteira-8 #230 + #231 com max 2 abertas** (SWING 4h + DAY TRADE 1h, MAIS TRADES): --ideas l-dc20-4h-bear-vol15-s2-tp2-mh12,l-dc24-1h-bear-vol20-s3-tp2-mh24
  nas 8 moedas, --max-open 2 (era 3 na #232), 1 posicao por moeda. Parametros das ideias iguais (nada afinado).
  Hipotese: com no maximo 2R em risco ao mesmo tempo o pior mes volta para perto de -5% (como #230 -3.4% e #231 -5.6%), e as duas estrategias
  juntas enchem os 2 lugares mais vezes que cada uma sozinha -> mais trades/semana (#230 ~1.0, #231 ~1.75) e mais %/ano que a #230 (+10.4%).
  Reprova como carteira se o pior mes < -5% ou pior ano < -5% ou %/ano <= +10.4% (nao melhora a #230).
O criterio oficial (BTC/ETH/SOL) NAO muda.
Resultado (dev 2019-2024, perp, 8 moedas, max 2 abertas): #234 (K151) +6.2%/ano (#230 sozinha +10.4%), pior ano -0.8% (2022), pior mes -7.4% (#230 -3.4%),
win 45%, pior queda -14.2%, 93 trades/ano (~1.8/semana), so 24/70 meses positivos. REPROVADA como carteira.
Leitura: as ruturas de 1h ocupam os 2 lugares antes das de 4h (que tem mais R por trade: +0.16R vs +0.12R) e tiram-lhes as melhores trades;
e como disparam no mesmo movimento, juntar as duas so troca trades boas por trades piores. Em baixa, a #230 (swing, max 2) sozinha continua a melhor
carteira consistente. Duas ruturas long nao sao "pouco correlacionadas": a 2.a estrategia tem de vir de outro tipo de sinal (todos os shorts e
ressaltos em baixa ja reprovaram) ou esperar pelo regime de alta.

## 2026-11-28 (Claude, chat com o Antonio: "devia ler o bias e a estrutura e saber se estamos mais provaveis de dar longs ou shorts")
Hipotese: ate agora a direcao vem so do regime do BTC (acima/abaixo da media de 200 dias) e, em baixa, so os longs de rutura passaram
(#197/#221); os shorts testados (#203, #208, #214) ficaram perto de 0R. Um bias de ESTRUTURA (topos e fundos do grafico diario) pode
separar melhor as fases: estrutura de alta (topos e fundos a subir) -> so longs; estrutura de baixa (topos e fundos a descer) -> so shorts;
mista -> nada. Fundamento: tendencia em cripto persiste (momentum) e os pontos de viragem aparecem primeiro na estrutura.
Estrutura diaria: topo/fundo = maximo/minimo de 5 dias centrado (2 dias de cada lado), so confirmado 2 dias depois (sem olhar o futuro);
compara os 2 ultimos topos e os 2 ultimos fundos confirmados. Vale a partir do dia seguinte.
Parametros fixos iguais aos da #221 (nada afinado): rutura do maximo/minimo de 20 velas de 4h com volume > 1.5x a media de 20,
stop 2 ATR, alvo 2R, maximo 12 velas (2 dias), carteira de 8 moedas, maximo 4 abertas, perpetuos (long e short).
- **#235 struct-own**: bias da estrutura diaria da PROPRIA moeda.
- **#236 struct-btc**: bias da estrutura diaria do BTC (o mercado todo manda).
  (Numeracao corrigida: registadas primeiro como #225/#226, numeros que o agente ja tinha usado na noite de 27-11.)
Resultado (dev 2019-2024, perp, 8 moedas, max 4 abertas):
- #235 (estrutura da propria moeda, #BK152): PASSA o criterio oficial (BTC 162, ETH 156, SOL 107 trades, todas positivas), t +4.39,
  win 48%, +0.161R/trade, +21.1%/ano, todos os anos positivos (pior +2.3%), pior mes -10.7%, ~2.8 trades/semana. Longs 658 a +0.19R,
  shorts 423 a +0.11R. Pre 2017-18: +7.3%/ano (>= 0, poucas trades).
- #236 (estrutura do BTC, #BK153): PASSA o criterio oficial (BTC 162, ETH 162, SOL 120), t +5.67, win 51%, +0.198R/trade,
  +28.8%/ano, 6/6 anos >= 14% (pior +19.3%), pior mes -11.5%, pior queda -20.1%, ~2.5 trades/semana. Longs 773 a +0.26R,
  shorts 407 a +0.08R. Pre 2017-18: +5.0%/ano (>= 0, poucas trades).
Leitura honesta: e a melhor de sempre (~140 ideias cripto testadas, o que pede desconfianca); o pior mes de -11% falha o objetivo
de -5%. Os shorts ganham menos que os longs mas sao positivos. Falta o holdout 2025-26 (UMA vez, decisao do Antonio).
A #236 entra na demo Swing (#D2) nos dois sentidos (engine.ts com structureBiasAt, testado contra o Python).

- **#237 diario da demo** (l-dc24-1h-bear-vol20-s3-tp2-mh24-8m): vai testar Pedir volume 2.5x a media na rutura (era 2). Proposta por 1 perda(s) ao vivo. Regra fixa do journal_lab.py: aplica se R/trade sobe >= 0.02R, t >= t atual + 0.3 e trades >= 50%.
  Resultado #237: #237: antes t +3.76, +0.118R/trade, win 48%, 1353 trades -> depois t +4.57, +0.161R/trade, win 48%, 1102 trades (BTC +0.18R, ETH +0.18R, SOL +0.18R, XRP -0.02R, ADA +0.27R, DOGE +0.08R, LINK +0.25R, AVAX +0.16R). APLICADA: a demo passa a usar a variante. Atencao: continua negativa em alguma moeda (so para ver ao vivo).

- **#238 diario da demo** (s-rsi2-15m-long): vai testar So entrar com RSI(2) abaixo de 3 (era 5): sobrevenda mais extrema. Proposta por 2 perda(s) ao vivo. Regra fixa do journal_lab.py: aplica se R/trade sobe >= 0.02R, t >= t atual + 0.3 e trades >= 50%.
  Resultado #238: #238: antes t -15.95, -0.119R/trade, win 56%, 7091 trades -> depois t -10.79, -0.113R/trade, win 56%, 3821 trades (BTC -0.16R, ETH -0.12R, SOL -0.05R). REJEITADA (R por trade nao subiu 0.02R): a estrategia fica como esta.

## 2026-12-01 (Claude, chat: "o que podemos mudar para melhorar")
- **#239 #236 com max 2 abertas** (8 moedas, perp): as 8 moedas mexem quase juntas, por isso 4 trades abertas no mesmo sentido sao quase
  4R na mesma aposta; o pior mes da #236 (-11.5%) deve vir dai. Hipotese: limitar a 2 abertas corta o pior mes para perto de -5% e perde
  menos de metade do ganho. Uma mudanca so (--max-open 2), regra igual.
  Resultado #239 (#BK156): +17.2%/ano (antes +28.8%), pior mes -7.6% (antes -11.5%), pior queda -12.0% (antes -20.1%), pior ano +8.7%,
  85 trades/ano (antes 132), win 51%. O limite corta a queda quase a metade mas tambem ~40% do ganho; o pior mes ainda passa os -5%.

## 2026-12-02 (Claude, chat: "tirar as moedas todas e deixar so o BTC e uma altcoin volatil")
Escolha da altcoin feita ANTES e SEM olhar para o holdout: SOL (a altcoin mais liquida e mais volatil das 8, com perpetuos na Kraken).
- **#240 #236 so BTC + SOL** (max 2 abertas, perp, dev 2019-2024): menos moedas = menos risco junto, mas menos trades.
- **#241 #236 so BTC + ETH + SOL** (max 2 abertas): o meio-termo, as 3 moedas do criterio oficial.
  Resultado: BTC+SOL (#BK157) +7.4%/ano, pior mes -4.4%, pior queda -14.1%, 39 trades/ano (~0.75/semana), win 50%.
  BTC+ETH+SOL (#BK158) +12.7%/ano, pior mes -5.5%, queda -17.7%, 54 trades/ano (~1/semana). 8 moedas max 2 (#239): +17.2%/ano,
  pior mes -7.6%, queda -12.0%, 85 trades/ano. Menos moedas = menos trades e MENOS ganho, e a queda nao melhora (fica pior que com 8):
  o que segura o risco e o limite de abertas, nao cortar moedas.

## 2026-12-02 (Claude, chat: "testar conceitos smart money / ICT")
Ja testado antes (indices, 1m): FVG HTF + IFVG (negativo), sweep de sessao + FVG (sem sinais). Em cripto nunca. Regras SMC/ICT tornadas
MECANICAS (sem olho humano), todas so no sentido da estrutura diaria do BTC (o bias da #236 = BOS/CHoCH no diario), 8 moedas,
max 2 abertas, perpetuos, stop 2 ATR, alvo 2R, parametros fixos:
- **#242 smc-sweep-1h** (liquidity sweep): vela de 1h passa o minimo do dia anterior (PDL) e FECHA de volta acima -> long
  (espelho no PDH -> short). Hipotese: os stops por baixo do PDL dao liquidez a quem compra; o fecho de volta mostra rejeicao. Max 24 velas.
- **#243 smc-fvg-4h** (fair value gap): vela de 4h com deslocamento (amplitude > 1.5x a media de 20) que deixa um FVG
  (minimo da vela seguinte > maximo da anterior); entra quando o preco volta a entrar no gap nas 12 velas seguintes e fecha dentro
  ou acima dele -> long (espelho para short). Max 12 velas.
- **#244 smc-discount-bos-1h** (premium/discount + BOS): com estrutura de alta, so compra em DISCOUNT (abaixo do meio do
  intervalo dos ultimos 20 dias) quando a vela de 1h fecha acima do maximo das 5 velas anteriores (quebra de estrutura curta);
  espelho em PREMIUM para short. Max 24 velas.
  Resultado (dev 2019-2024, perp, 8 moedas, max 2):
  - #242 sweep 1h (#BK159): REPROVADA, -0.077R/trade, win 42%, 7/8 moedas negativas, -25.6%/ano. Comprar o "liquidity grab" do PDL perde.
  - #243 FVG 4h (#BK160): REPROVADA (t +2.72 < 3; BTC e XRP negativos), +0.075R/trade, win 48%, +6.1%/ano, pior mes -6.8%. A unica com algo.
  - #244 discount + BOS 1h (#BK161): REPROVADA, -0.107R/trade, win 39%, todas negativas, -9.0%/ano.
  Leitura: o que funciona do SMC e a ESTRUTURA (topos/fundos, ja usada na #236); as entradas finas em 1h (sweep, discount) perdem para
  os custos e para o ruido. O FVG de 4h tem um pouco de vantagem mas e mais fraco que a rutura simples com volume (#236).

## 2026-12-02 (Claude, chat: modelo do PB Blake, ICT, do video "How To Start ICT Trading For Beginners 2026")
Regras confirmadas pelo Antonio ANTES de correr (sessoes: 14:30 e 01:00 hora de Portugal, sempre), NQ (MNQ) com ES/Dow como confirmacao,
velas de 1m 2019-2024, custos de micro-futuros (oficial) e de CFD:
- Sessoes de entrada (Lisboa): NY 14:30-16:00 e Asia 01:00-02:30. Sai de tudo as 21:00 (NY) / 08:00 (Asia). Max 1 trade por sessao.
- Bias: no grafico de 1h, o ultimo FVG "desrespeitado" (corpo fecha atraves dele) manda: FVG de baixa furado para cima -> so longs;
  FVG de alta furado para baixo -> so shorts.
- Zona chave: o preco entra num FVG ativo de 15m, 1h ou 4h do lado certo (short: FVG de baixa acima; long: FVG de alta abaixo),
  com menos de 5 dias e ainda nao furado.
- Perna: do extremo dos 60 minutos antes do toque ate ao extremo depois do toque. Entrada: o FVG da perna no timeframe MAIS ALTO
  entre 1 e 5 minutos; entra a mercado no fecho da vela desse timeframe que fecha atraves de todos esses gaps (IFVG), ate 60 min
  depois do extremo. Stop no extremo da perna. Risco minimo 4x o custo.
- **#245 pbblake-tp1**: alvo 1R (o "low hanging fruit" ~1:1 do video). **#246 pbblake-tp2**: alvo 2R.
Criterio (indices, run.py): >= 100 trades por indice, meanR > 0 em cada indice, t junto >= 3.0. Ja testado parecido: #19-#21
(setup do Antonio com IFVG 1m, -0.17R/trade com custos de CFD).
  Resultado (dev 2019-2024, velas de 1m, custos de micro-futuros; ~1.1-1.2 trades/semana por indice):
  - #245 alvo 1R: NQ 374 trades -0.042R (win 52%), ES -0.150R, Dow -0.166R -> REPROVADA. No NQ: sessao NY 14:30 +0.012R
    (187 trades, win 54%), Asia 01:00 -0.096R; antes de custos ~0R. Anos NQ: 2019 +7, 2020 -0.6, 2021 -0.5, 2022 +5.4, 2023 -13.5, 2024 -13.5.
  - #246 alvo 2R: NQ -0.013R (win 38%), ES -0.100R, Dow -0.184R -> REPROVADA.
  Leitura: as regras mecanicas do video ficam em ~0R antes de custos (igual aos #19-#21); a sessao de NY no NQ empata e a Asia perde.
  O que o PB Blake acrescenta e o olho humano (escolher a perna, a zona "obvia", o alvo de liquidez): isso nao se testa sem regras.

## 2026-12-02 (Claude, chat: "falta narrativa e discretion, pros e contras; so NQ; 3 trades/semana; gaps 15m/30m/1h/3h;
## low resistance liquidity; rejeicoes de gaps")
Ideia: imitar a "discricao" com uma ficha de PROS e CONTRAS por setup (pesos fixos escritos AGORA, antes de ver resultados) e so
tomar os melhores, ~3 por semana. Opera so o NQ (MNQ); ES/Dow correm so como detetor de sorte, nunca para operar.
- **#247 nq-narrativa**: velas de 5m (gestao em 5m), sessoes 14:30-16:00 e 01:00-02:30 Lisboa, 1 trade por sessao, sai as 21:00/08:00.
  Setup = REJEICAO de um FVG ativo de 15m, 30m, 1h ou 3h (< 5 dias, nao furado): a vela de 5m entra no gap e fecha fora dele do
  lado certo (long: mecha dentro de um FVG de alta, fecho acima do topo do gap; short: espelho). Entrada no fecho; stop no extremo
  da mecha (ou no fundo/topo do gap, o mais longe) + 2 pontos.
  Alvo = "low resistance liquidity": a liquidez mais proxima no sentido da trade (maximo/minimo do dia anterior, da Asia 00-06h e
  de Londres 07-12h ja fechadas, topos/fundos de 1h confirmados) a >= 1R. Sem alvo a >= 1R -> nao ha trade.
  Ficha (pesos fixos): gap 15m +1, 30m +1.5, 1h +2, 3h +3; bias de 1h a favor +2 / contra -2; caminho ate ao alvo SEM FVG contrario
  de 15m-3h (low resistance) +2 / com FVG contrario -2; vela de rejeicao forte (fecho no quarto do lado certo) +1; mecha varreu um
  fundo/topo de 5m das ultimas 2h dentro do gap +1; sessao NY +1; alvo >= 2R +1; gap com mais de 2 dias -1; gap ja tocado antes -1.
  Limiar: o valor minimo da ficha que da ~3 trades/semana no NQ, escolhido SO pela contagem de setups (sem olhar para o R).
  Cada trade fica com a lista de pros e contras (narrativa).
  Resultado #247 (NQ, dev 2019-2024, custos MNQ): 13 449 setups de rejeicao; limiar escolhido pela contagem = ficha >= 6 -> 916 trades
  (2.9/semana), -0.128R/trade, t -2.96, win 38%; todos os anos negativos (2019 -19%, 2020 -34%, 2021 -22%, 2022 -16%, 2023 -6%, 2024 -21%).
  NY 662 trades -0.066R; Asia 254 trades -0.288R. REPROVADA.
  A ficha nao separa os bons setups: ficha <=2 -0.07R, 2-4 -0.09R, 4-6 -0.13R, 6-8 -0.12R, >8 -0.05R (146). Gaps de 3h -0.05R vs 15m -0.12R.
  "Bias a favor" (-0.12R vs -0.05R) e "caminho livre" (-0.12R vs -0.07R) nao ajudam; vela forte e sweep ajudam pouco (+0.02R).

## 2026-12-02 (Claude, chat: regras do Antonio para o setup dele no NQ, ditas por ele ANTES de correr)
- **#248 nq-antonio-v2** (NQ/MNQ, velas de 1m 2019-2024; ES/Dow so como detetor de sorte):
  Sessoes em hora de NY: 9:30-11:00 e 20:00-21:30 (abertura de NY e da Asia). Maximo 1 trade por DIA. Sai as 12:00 / 03:00 NY.
  Bias: ultimo FVG de 1h furado (como #245). Zona: o preco toca um FVG ativo de 15m, 30m ou 1h do lado do bias (SEM velas de 3h).
  Entrada (ate 60 min depois do toque), o que vier primeiro: (a) displacement bom = vela de 1m com corpo >= 2x a media dos 20
  corpos anteriores, a favor, a fechar acima/abaixo do maximo/minimo das 5 velas anteriores; (b) IFVG de 1m = um FVG de 1m contra
  a trade, formado na perna, fechado atraves. (O IFVG de 30s fica de fora: nao ha velas de 30s.)
  Stop em zona protegida: se o toque foi num FVG de 30m, stop para la do gap; senao no extremo do stop hunt (extremo da perna) +1 ponto.
  Setups "nao muito grandes": risco maximo 50 pontos de NQ (100 USD por MNQ). Risco minimo 4x o custo.
  Alvo: liquidez (maximo/minimo do dia anterior, Asia, Londres, topos/fundos de 1h) entre 1R e 2R; se nao houver, 1R.
  Break-even: se ha um FVG de 5m contrario entre a entrada e o alvo, quando o preco lhe toca o stop passa para a entrada.
  Custos MNQ. Dados: CFD do US100 (Dukascopy) como aproximacao do NQ (o Antonio quer futuro NQ: falta arranjar esses dados).
  Resultado #248 (NQ dev, aproximacao CFD, custos MNQ): 1472 trades (~4.7/semana, 1 por dia), -0.104R/trade, t -5.01, win 26%;
  843 trades acabaram em break-even (o FVG de 5m no caminho existe quase sempre e e tocado cedo); todos os anos negativos.
  NY 9:30: 336 trades -0.084R; Asia 20:00: 1136 trades -0.110R. Diagnostico (nao e variante nova): sem a regra de BE -0.143R,
  win 45%; sem BE e sem custos ~-0.02R. REPROVADA. Os custos pesam ~0.12R por trade porque os stops sao curtos.

## 2026-12-02 (Claude, chat: modelo de CONTINUACAO do Antonio, com futuros NQ reais; registado ANTES de correr)
Origem: o journal do Antonio no Notion (49 trades jul-dez 2026, dados dele, nao do backtest): Continuacao +5 894 EUR (20 trades),
Inversao -2 171 EUR (19); sessao 20:00 NY +5 292 EUR (9); entrada 1m +4 554 EUR vs 30s -3 083 EUR. Os #245-#248 testaram sobretudo
reversoes/inversoes. Dados novos: futuros NQ e ES reais em 1m da Databento (GLBX.MDP3, contrato da frente, fut_pack.py -> data/fut1m),
2019-2026; so se usa 2019-2024 (dev). Custos MNQ (FUT_COST). Parametros fixos, sem grelhas.
- **#249 nq-continuacao** (NQ futuro, 1m): sessoes NY 9:30-11:00 e 20:00-21:30 (hora de NY), 1 trade por dia, sai as 12:00 / 03:00 NY.
  Bias = 1h (ultimo FVG de 1h furado, como #248). Gap "sponsored": FVG de 5m a favor do bias cuja vela do meio tem corpo >= 1.5x
  a media dos 12 corpos de 5m anteriores, criado nas ultimas 3 horas. Manipulacao: o preco volta a entrar no gap; morre se uma vela
  de 1m fechar para la do outro lado. Entrada (ate 45 min depois do 1.o toque): IFVG de 1m (FVG de 1m contra a trade formado desde
  20 min antes do toque, fechado atraves) E displacement na mesma vela (corpo >= 1.5x a media dos 20 corpos de 1m anteriores).
  Stop: para la do extremo da manipulacao ou do fundo/topo do gap (o mais longe) + 1 ponto. Risco 4x custo a 50 pontos.
  Alvo: liquidez entre 1R e 2R (como #248), senao 1R. Sem break-even.
- **#250 nq-continuacao-be**: = #249 + break-even quando o preco toca o 1.o FVG de 5m contrario entre a entrada e o alvo (regra do Antonio).
- **#251 nq-continuacao-es**: = #249 + so entra se o ES (futuro) tiver o mesmo bias de 1h no momento da entrada (confirmacao do ES).
Fasquia: >= 100 trades no NQ no dev, meanR > 0 e t >= 3.0; mostra-se o resultado por sessao (Asia 20:00 vs NY 9:30).
  Resultados (NQ futuro real, dev 2019-2024, custos MNQ; risco mediano 15 pontos, custo ~0.09R por trade):
  #249: 1051 trades (3.4/semana), -0.135R/trade, t -4.19, win 45%; todos os anos negativos; Asia 721 trades -0.134R, NY 330 -0.139R;
  antes de custos ~-0.05R. REPROVADA.
  #250 (com BE): -0.090R, t -3.60, win 29% (516 trades em BE); Asia -0.105R, NY -0.057R. REPROVADA.
  #251 (com ES no mesmo bias): 855 trades, -0.093R, t -2.60, win 47%; Asia -0.128R, NY -0.029R. REPROVADA.
  Controlo (nao e ideia nova): #248 com futuros reais -0.098R (com BE) / -0.135R (sem BE), igual ao CFD (-0.104R): os dados nao eram o problema.
- **#252 nq-continuacao-wick** (2026-12-02, regra do Antonio dita ANTES de correr: "o stop fica no fim da wick"): = #249 mas o stop
  fica no extremo da wick da manipulacao + 1 tick (0.25), sem ir ao outro lado do gap. Sem BE. Resto igual.
  Resultado #252 (stop no fim da wick): 1069 trades (3.4/semana), -0.141R, t -4.33, win 45%; risco mediano 12 pontos -> custo 0.10R;
  Asia -0.163R, NY -0.102R; todos os anos negativos. REPROVADA (stop mais curto = mais custo por R, sem melhorar a win rate).

## 2026-12-02 (Claude, chat: modelo do mentor BionicNQ "4 Pillars to Profitability", PowerPoint enviado pelo Antonio; registado ANTES de correr)
Regras tiradas dos slides (liquidez, imbalances, condicao + confirmacao em LTF, tempo + preco) e confirmadas pelo Antonio
(sessoes NY + Asia, dois alvos). NQ futuro real (data/fut1m), 1m, dev 2019-2024, custos MNQ. Parametros fixos.
- **#253 nq-bionic-dol**: liquidez = PWH/PWL, PDH/PDL, maximos/minimos da Asia e de Londres, topos/fundos de 1h confirmados, ainda nao
  tocados. Sessoes (hora de NY): 9:30-11:30 e 20:00-22:00; 1 trade por dia; sai as 12:00 / 03:00. Setup short (long ao contrario):
  (1) uma vela de 1m da sessao varre um maximo de liquidez (high acima); (2) premium: o maximo do sweep esta acima dos 50% do range das
  ultimas 24h; (3) condicao: o extremo das ultimas 15 velas toca um FVG bearish ativo de 15m, 30m ou 1h (ativo = nenhum corpo fechou
  atraves); (4) tempo: o fecho da vela do sweep esta acima da abertura das 9:30 e das 10:00 (Asia: 20:00 e 21:00), as que ja existam;
  (5) confirmacao ate 30 min depois do sweep: uma vela de 1m bearish com corpo >= 1.5x a media dos 20 anteriores fecha abaixo de um FVG
  bullish de 1m formado desde 20 min antes do sweep (iFVG). Entrada no fecho. SL no fim da wick do sweep (extremo ate a entrada) + 1 tick.
  Risco 4x custo a 50 pontos. TP = a liquidez do outro lado ainda nao tocada mais proxima a >= 1R; se estiver acima de 3R ou nao existir,
  nao ha trade. Marca "LR" se essa liquidez tiver outra a <= 5 pontos (iguais = baixa resistencia); resultado separado com e sem LR.
- **#254 nq-bionic-1r2r**: mesmas entradas; TP = liquidez entre 1R e 2R, senao 1R (regras do Antonio). Trades sem TP no #253 entram aqui.
Fasquia: >= 100 trades no NQ, meanR > 0, t >= 3.0; mostrar Asia vs NY.
  Correcoes ao codigo ANTES dos numeros finais (fieis as regras registadas): a condicao de um short e um FVG bearish (estava invertido);
  o corpo da vela do sweep tambem invalida a condicao; um fecho atraves da condicao depois do sweep cancela o setup (regra do slide 6).
  Resultados finais (NQ futuro real, dev 2019-2024, custos MNQ):
  #253 (TP na liquidez do outro lado, 1R-3R): 62 trades (0.2/semana), +0.078R/trade, t +0.45, win 42%; NY 58 trades +0.04R, Asia 4;
  sem LR +0.41R (21) vs LR -0.09R (41); condicao 1h +0.28R (32), 15m +0.13R (14), 30m -0.38R (16). REPROVADA (poucas trades, t baixo).
  #254 (TP 1R-2R senao 1R): 277 trades (0.9/semana), -0.075R, t -1.24, win 48%; NY -0.08R, Asia -0.06R. REPROVADA.

## 2026-12-02 (Claude, chat: Antonio quer 3 trades por semana + journal de cada trade; registado ANTES de correr)
- **#255 nq-bionic-sessao**: o 2.o setup dos slides do BionicNQ (slide 3 "How to use": "Sweep a session low -> displacement + FVG
  respect -> target the opposite untapped pool"). = #253 mas: (a) so conta como sweep a liquidez de sessao/dia/semana (Asia, Londres,
  PDH/PDL, PWH/PWL; os topos/fundos de 1h continuam como ALVO); (b) a condicao de FVG 15m+ deixa de ser obrigatoria (fica registada
  no journal: com/sem condicao); (c) premium/discount de preco e de tempo, iFVG 1m com displacement, SL no fim da wick, 1 trade por
  dia, TP na liquidez oposta entre 1R e 3R (senao nao ha trade) - iguais ao #253. Sessoes NY 9:30-11:30 e Asia 20:00-22:00.
  Hipotese: o sweep de uma liquidez de sessao ja e a "razao" para o preco rejeitar; a condicao de 15m+ cortava 98% dos setups.
- Journal de cada trade (nao muda o resultado): porque entrou (liquidez, premium %, tempo, condicao, displacement, bias de 1h),
  o que aconteceu (MFE/MAE em R, minutos, TP/SL/tempo) e a licao (causa por regra fixa: falsa partida, devolveu lucro, contra o
  bias de 1h, alvo longe, normal), com nota A/B/C pela contagem de pilares cumpridos.
  Resultado #255 (NQ futuro real, dev): 170 trades (0.5/semana), +0.005R/trade, t +0.05, win 42%; NY 157 -0.01R, Asia 13 +0.22R;
  sem condicao 15m+ (124) -0.08R vs com condicao 1h (26) +0.44R; bias de 1h a favor (60) +0.24R vs contra (110) -0.12R. REPROVADA.
  Journal por nota (so pista, visto depois): A 10 trades +0.89R, B 32 +0.41R, C 128 -0.17R. Nem soltando a condicao se chega a 3/semana:
  o que corta e o sweep de liquidez de sessao + premium/tempo + iFVG em 30 min + alvo 1R-3R, com 1 trade por dia.

## 2026-12-02 (Claude, chat: regra do Antonio "no maximo 1 loss por dia"; registado ANTES de correr)
Em vez de 1 trade por dia: pode haver varias trades no mesmo dia de negociacao (NY + Asia), uma de cada vez, mas depois da 1.a
trade com R < 0 o dia acaba. Cada nova trade precisa de um sweep novo. Tudo o resto igual ao modelo de origem.
- **#256 nq-bionic-dol-1loss**: = #253 (condicao 15m+, TP liquidez oposta 1R-3R) com a regra de 1 loss por dia.
- **#257 nq-bionic-sessao-1loss**: = #255 (setup de sessao) com a regra de 1 loss por dia.
- **#258 nq-bionic-sessao-ab-1loss**: = #257 mas so entra com >= 2 dos 3 pilares do journal (condicao 15m+, bias de 1h a favor,
  alvo sem iguais) - a pista do journal do #255, agora testada como regra fixa.
  Resultados (NQ futuro real, dev 2019-2024, custos MNQ):
  #256 = igual ao #253 e #257 = igual ao #255 (0 dias com 2 trades): depois de uma trade ganha nunca aparece um 2.o setup no mesmo dia
  (a liquidez do dia ja foi varrida e a sessao acaba). A regra de 1 loss por dia nao muda nada neste modelo. REPROVADAS.
  #258 (so notas A/B): 42 trades (0.13/semana), +0.527R/trade, t +2.53, win 62%; todos os anos positivos menos 2021 (-0.8%);
  long 21 trades +0.95R, short 21 +0.11R. REPROVADA no criterio (precisa de >= 100 trades e t >= 3.0). Aviso: a regra dos pilares
  nasceu de olhar para o journal do #255 (mesmos dados), por isso este resultado esta inflacionado ate ser visto fora da amostra
  (holdout 2025-26, so com o OK do Antonio, ou mais dados antigos de futuros).

## 2026-12-02 (Claude, chat: regra do Antonio "a iFVG depois do sweep tem de ser feita no maximo em 4 velas"; registado ANTES de correr)
Mesma mecanica, so muda a janela da confirmacao: a vela de 1m que inverte o FVG (iFVG com displacement) tem de fechar ate 4 velas
depois da vela do sweep (antes: 30 minutos). Hipotese do Antonio: uma reacao rapida a liquidez mostra intencao; se demora, o sweep
nao foi a manipulacao certa.
- **#259 nq-bionic-dol-4v** = #253 (condicao 15m+, TP liquidez oposta 1R-3R) com iFVG ate 4 velas.
- **#260 nq-bionic-sessao-4v** = #255 (setup de sessao) com iFVG ate 4 velas.
- **#261 nq-bionic-sessao-ab-4v** = #258 (sessao, notas A/B, max 1 loss por dia) com iFVG ate 4 velas.
  Resultados (NQ futuro real, dev 2019-2024, custos MNQ): com a iFVG ate 4 velas ha 3x menos trades e o resultado piora.
  #259 (vs #253): 21 trades (antes 62), -0.242R (antes +0.078), win 33%. REPROVADA.
  #260 (vs #255): 47 trades (antes 170), -0.068R (antes +0.005), win 38%. REPROVADA.
  #261 (vs #258): 17 trades (antes 42), +0.316R (antes +0.527), win 53%, t 0.99. REPROVADA.
  Leitura: nas regras mecanicas, as confirmacoes que demoram 5-30 min depois do sweep sao das que mais ganham; cortar a janela
  tira as boas e deixa as rapidas, que nao sao melhores.

## 2026-12-02 (Claude, chat com o Antonio): liquidez real em vez de gaps de 5m no modelo de continuacao
Pedido do Antonio: "ele esta a usar gaps de 5m como liquidez e estamos a levar losses". No #249/#250 o gap de 5m faz duas coisas:
e a zona onde o preco volta (manipulacao) e, no #250, o nivel que manda o stop para BE. Liquidez a serio para ele = topos/fundos
onde ha stops (PDH/PDL, maximo/minimo da Asia e de Londres, topos/fundos de 1h). Parametros fixos, registado ANTES de correr:
- **#262 nq-continuacao-sweep**: = #249 + so entra se a perna de manipulacao (do toque no gap ao extremo antes da entrada) varrer
  um nivel de liquidez real conhecido antes do toque (long: fundo da wick abaixo do nivel e abertura do toque acima). Hipotese: o
  recuo ao gap sem tirar stops e so ruido; com sweep de liquidez ha combustivel (stops apanhados) para a continuacao.
- **#263 nq-continuacao-be-liq**: = #250 mas o BE so acontece quando o preco toca a 1.a liquidez real entre a entrada e o alvo
  (em vez do 1.o gap de 5m contrario). Hipotese: gaps de 5m estao muito perto e mandam para BE trades que depois iam ao TP.
- **#264 nq-continuacao-sweep-be-liq**: #262 + #263 juntos.
Fasquia: >= 100 trades, meanR > 0, t >= 3.0 no dev 2019-2024 com custos de futuros MNQ. Holdout so com o OK do Antonio.
Resultados (dev 2019-2024, futuros MNQ):
  #262 (sweep de liquidez real): 476 trades (1.5/semana), -0.131R, t -2.73, win 44%; 4 anos negativos. REPROVADA.
  #263 (BE na liquidez real): 1051 trades, -0.127R, t -4.43, win 36% (317 BE). PIOR que o #250 (-0.090R): o BE no gap de 5m
       ajudava, porque corta perdas cedo; o problema nao e o BE.
  #264 (os dois): 476 trades, -0.123R, t -3.17, win 29%. REPROVADA.
  Leitura: antes de custos (~0.07-0.09R) o modelo esta perto de 0 com qualquer definicao de liquidez. A perda vem da ENTRADA
  (IFVG de 1m depois do recuo ao gap), nao do sitio do BE nem do tipo de liquidez.

## 2026-12-02 (Claude, chat): ficha de cada trade (pedido do Antonio)
Cada trade (Revisao de trades, NQ e cripto, e a demo #D5) tem agora 4 campos: Porque da entrada, Estrutura do mercado, Entry model e
Observacao do Claude. Codigo em sr/ficha.py (NQ e demo) e rvFichaCrypto em web/btview.js (cripto, velas da Binance).
Estrutura = so o que se sabia antes da entrada: swings de 1h (fractal 2+2, confirmados 2h depois), diario (fecho de ontem vs media 20,
PDH/PDL) e posicao no range de 24h. Observacao = regras fixas (BE e depois TP, devolveu > 0.8R, falsa partida < 0.2R, stop caçado,
contra 1h e diario, long em premium > 75% / short em discount < 25%, custos >= 0.12R, alvo < 1.05R). Nao e afinada aos resultados.

## 2026-12-02 18:55 (Claude, chat com o Antonio): sem saida por tempo, so TP ou SL; PA lenta -> BE
Pedido do Antonio: "nao sair por tempo... quero que a trade bata nos limites, se tiver a consolidar colocas BE porque a PA esta lenta
e ou vai BE ou TP". Base #250 (BE no 1.o gap de 5m contrario). Parametros fixos, registado ANTES de correr:
- **#265 nq-continuacao-semtempo-be**: = #250 sem a saida das 12:00/03:00 NY. Quando chega essa hora com a trade ainda aberta:
  se esta em lucro, o stop vai para a entrada (BE); se esta a perder, fica o stop original. A trade so acaba no TP, SL ou BE.
- **#266 nq-continuacao-semtempo-cons**: = #250 sem saida por tempo; a qualquer altura, se os ultimos 30 min tiverem range < 0.5R
  (consolidacao) e o preco estiver em lucro, o stop vai para a entrada.
Hipotese: as trades que nao chegam ao alvo na janela ainda tem a continuacao por fazer; segurar com o risco a zero apanha os TP
que a saida por tempo cortava. Em ambos, se o mercado abrir para la do stop/alvo (gap), sai na abertura (realista).
Aviso: so 21 de 1051 trades do #250 saiam por tempo; o #266 mexe em muitas mais (o BE por consolidacao atua dentro da janela).
Resultados (dev 2019-2024, futuros MNQ; base #250: 1051 trades, -0.090R, t -3.60, win 28.7%, 516 BE):
  #265 (sem tempo, BE a hora de fecho): 1051 trades, -0.108R, t -4.32, win 28.0%, 531 BE. PIOR. REPROVADA.
  #266 (sem tempo, BE em consolidacao): 1051 trades, -0.105R, t -4.24, win 27.0%, 557 BE. PIOR. REPROVADA.
  Leitura: a duracao mediana de uma trade e ~9 minutos; quase tudo se decide logo (SL, BE ou TP). As poucas que chegavam a hora de
  fecho, se ficam abertas, acabam mais vezes no stop do que no alvo. A saida por tempo protegia; o problema continua a ser a entrada.

## 2026-12-02 20:45 (Claude, chat com o Antonio): 3 filtros ao #250 vindos das notas dele e da ficha das trades
Base #250 (1051 trades, -0.090R, t -3.60). Parametros fixos, registado ANTES de correr:
- **#267 nq-continuacao-be-sponsored**: o BE so acontece num gap de 5m contrario que seja SPONSORED (vela do meio com corpo >= 1.5x
  a media), em vez de qualquer gap de 5m. Hipotese (nota do Antonio em 2 trades): um gap sem displacement e insignificante e manda
  para BE trades que iam ao TP. Aviso: veio de notas escritas nestas trades -> o dev pode estar inflacionado.
- **#268 nq-continuacao-estrutura**: so entra se a estrutura de 1h (ultimos 2 topos e 2 fundos, fractal 2+2 confirmado) E o
  diario (fecho de ontem vs media de 20 dias) estiverem a favor do lado. Hipotese: continuacao contra a estrutura maior e ruido.
- **#269 nq-continuacao-premium-discount**: long so em discount (preco abaixo de 50% do range das ultimas 24h), short so em
  premium (acima de 50%). Hipotese: comprar no topo do range deixa pouco espaco ate a liquidez (visto na ficha: muitas perdas em premium).
Os tres mantem o resto do #250 (BE no gap, saida as 12:00/03:00 NY). Fasquia: >= 100 trades, meanR > 0, t >= 3.0.
Resultados (dev 2019-2024, futuros MNQ; base #250: 1051 trades, -0.090R, t -3.60, win 28.7%, 516 BE):
  #267 (BE so em gap sponsored): 1051 trades, -0.118R, t -4.51, win 30.4%, 438 BE. PIOR: o BE no gap normal cortava perdas que agora
       vao ao stop. A nota do Antonio (2 trades) nao se confirma no conjunto. REPROVADA.
  #268 (1h e diario a favor): 237 trades (0.76/semana), -0.049R, t -0.90, win 34.6%; NY -0.002R (83 trades, win 36%), Asia -0.075R.
       O MELHOR dos tres e o mais perto de 0 de toda a familia (antes de custos ~+0.03R), mas continua negativo e com poucas trades. REPROVADA.
  #269 (long em discount / short em premium): 325 trades, -0.106R, t -2.93, win 17.5%. PIOR. REPROVADA.
  Leitura: a estrutura maior e o unico filtro que ajuda; premium/discount no range de 24h nao. Proximo passo com fundamento:
  #268 so na sessao de NY (registar antes; e escolha feita depois de ver os numeros por sessao -> desconfiar).

## 2026-12-02 20:50 (Claude, chat com o Antonio): #270 = #268 so na sessao de NY
- **#270 nq-continuacao-estrutura-ny**: = #268 (BE no 1.o gap de 5m contrario, so com 1h e diario a favor) e so a sessao de NY 9:30.
  AVISO: escolhido DEPOIS de ver o #268 por sessao (NY -0.002R vs Asia -0.075R) -> o dev esta inflacionado por construcao.
  So conta se se confirmar fora da amostra (holdout 2025-26, so com o OK do Antonio). Fasquia normal: >= 100 trades, t >= 3.0.
Tambem: a observacao do Claude deixa de chamar "compra cara" ao long em premium (o #269 mostrou o contrario nesta familia).
Resultado #270 (dev 2019-2024): 95 trades (0.3/semana), -0.015R, t -0.17, win 35.8%, pior queda -5.4R; long -0.082R (69), short +0.164R (26).
  Praticamente 0 (antes de custos ~+0.04R), mesmo com a escolha feita a olhar para os numeros. Menos de 100 trades. REPROVADA.
  Leitura: o modelo de continuacao mecanizado nao tem vantagem no NQ 2019-2024; os filtros so o aproximam de 0.

## 2026-12-02 21:00 (Claude, chat): C22 reconfirmada com futuros reais (Databento, dev 2019-2024, nada novo afinado)
As 5 ideias da C22 (feitas com precos Dukascopy) corridas nas velas reais do NQ: rsi2-dip-d 39 trades +0.067R; ibs-cash-1h 250
+0.131R (t 1.79); down3-d 49 +0.077R; ibs-bear-d 55 +0.077R; double7-d 72 +0.128R. TODAS positivas, nenhuma com t >= 3.
Carteira (1 de cada vez, paragem do mes a -3%): 266 trades (0.85/semana), +0.090R, t 1.52, win 58%, ~+4%/ano,
por ano 2019 +2.8, 2020 +14.4, 2021 +0.5, 2022 +0.4, 2023 +11.8, 2024 -6.0; pior mes -3.8%, pior queda -16.5%.
Leitura: a vantagem de comprar quedas no NQ confirma-se nos dados reais, mas e pequena e nao passa o criterio (t < 3).

## 2026-12-02 21:20 (Claude, chat): todos os testes NQ refeitos em 2019-2026 (pedido do Antonio: periodo unico)
Continuacao #249-#270: todas continuam negativas (melhor #268 -0.011R, 283 trades); em 2025-26 a familia esteve positiva (#249 +7.2R
em 2025, +12.3R em 2026) mas nao chega para virar o total. BionicNQ #253-#261: so #258 positivo (51 trades, +0.412R, t 2.21) e as 9
trades novas de 2025-26 deram ~-0.12R em media (a regra veio do diario; fora da amostra nao se confirmou). C22 (futuros reais):
349 trades (~0.85/semana), +0.069R, t 1.32, win 56%; 2025 +1.2%, 2026 -1.2%; pior queda -16.5%. Nenhum passa o criterio.

## 2026-12-02 23:40 (Claude, chat): limpeza do painel + testes novos 2019-2026 (pedido do Antonio)
Tirados do painel (copia em arquivo.limpeza_20261202): 52 testes antigos (2012-18, pre, holdout, dev 2019-24) e 41 carteiras (#BK, C8-C22,
referencia antiga). Ficam so testes 2019-2026. Testes novos (dev = 2019-2026):
- K1 (#D1, spot): +37%/ano, win 20%, pior ano -18.2%, pior queda -38.1%; donchian20-d e sma100-d REPROVADAS (t 2.4), donchian55-4h e
  sma200-4h PASSAM (t 3.2). Passa a ser a carteira de referencia do painel.
- #236 8 moedas max 2 (#BK162, demo Swing): PASSA, t 5.62, +0.166R, win 48%, +14.4%/ano, pior ano -0.1%, pior mes -6.6%, queda -15.7%, ~1.6/semana.
- #231 8 moedas max 2 (#BK163, demo Day trade): PASSA, t 3.26, +0.085R, win 46%, +11.0%/ano, pior ano +1.4%, queda -12.7%, ~1.8/semana.

## 2026-12-03 00:25 (Claude, chat com o Antonio): #271 = #250 com BE so a +1R
- **#271 nq-continuacao-be1r**: = #250 (continuacao, 2019-2026, futuros MNQ) mas o stop so passa para a entrada quando a trade anda
  +1R a favor, em vez do 1.o gap de 5m contrario. Se o alvo estiver a 1R (o defeito quando nao ha liquidez entre 1R e 2R), nao ha BE.
  Hipotese: no #250 o BE arma muitas vezes 1-2 min depois da entrada (gap colado a entrada) e corta trades que iam ao alvo; com BE a
  +1R so se protege quem ja andou. Fasquia normal: >= 100 trades, meanR > 0, t >= 3.0. Registado antes de correr.
Resultado #271 (2019-2026): 1284 trades, -0.093R (#250: -0.073R), t -3.25, win 44% (#250: 29%), so 171 BE (#250: 631). PIOR. REPROVADA.
  Leitura: o BE no gap colado a entrada ganha mais a cortar perdas do que perde a cortar ganhos; tirar o BE cedo sobe a win rate mas
  as trades que voltam vao ao stop inteiro. Confirma #263/#265/#267: a gestao (BE, tempo, alvo) nao salva este modelo; e a entrada.

## 2026-12-03 00:30 (Claude, chat com o Antonio): #272 = #250 com gaps de 15m/30m/1h em vez de 5m
- **#272 nq-continuacao-htf-gaps**: = #250 (bias 1h, recuo ao gap sponsored, IFVG de 1m com displacement, BE no 1.o gap contrario)
  mas os gaps sponsored (zona de entrada) e os gaps contrarios (BE) passam a ser de 15m, 30m e 1h; nada de 5m. Cada gap vive
  max(3h, 6 velas do seu timeframe). Pedido do Antonio: "nao usar gaps de 5m, apenas de 15m, 30m para cima". Hipotese: gaps de
  timeframe maior tem mais ordens por tras (zona mais forte) e o BE deixa de ficar colado a entrada. Parametros fixos; fasquia normal.
Resultado #272 (2019-2026): 926 trades (2.2/semana), -0.039R (#250: -0.073R), t -1.39, win 33%, 377 BE, stop mediano 25 pts.
  Por sessao: NY +0.002R (375), Asia -0.068R (551). Long +0.037R (445), short -0.110R (481). Gaps usados: 15m 488, 30m 206, 1h 232.
  O MELHOR da familia em trades suficientes (metade da perda do #250; antes de custos ~+0.02R), mas continua negativo. REPROVADA.

## 2026-12-03 10:15 (Claude, chat com o Antonio): #273 = juntar o que ajudou na continuacao
- **#273 nq-continuacao-combinada**: gaps sponsored de 15m/30m/1h (#272), SO LONGS, so com estrutura de 1h E diario a favor (#268),
  BE no 1.o gap contrario de 15m/30m/1h (stop para a entrada), alvo na 1.a liquidez entre 2R e 4R; sem liquidez nessa faixa, alvo 2R.
  Hipotese: o NQ sobe (longs melhores em todos os modelos), contexto maior a favor e gaps de timeframe maior dao zonas mais fortes, e
  alvos >= 2R fazem os custos (~1.1 pts) pesarem menos. AVISO: estas escolhas vieram de ver #268/#272 -> o dev esta inflacionado por
  construcao; so conta depois de confirmado na demo. Depois disto, nada de mais variantes da continuacao sem notas do Antonio ou demo.
Resultado #273 (2019-2026): 135 trades (0.33/semana), +0.133R, t 1.30, win 33%, stop mediano 23 pts (cabe em MNQ), ~+2.3%/ano,
  pior queda -13.6%. Por ano: 2019 -6.6, 2020 -3.0, 2021 -0.3, 2022 +5.9, 2023 +4.2, 2024 +12.0, 2025 +1.0, 2026 +4.6.
  NY +0.206R (54), Asia +0.084R (81). PRIMEIRA continuacao positiva, mas inflacionada por construcao, poucas trades e t < 3. REPROVADA
  pelo criterio. Fim das variantes da continuacao ate haver notas do Antonio ou dados da demo.

## 2026-12-03 10:40 (Claude, chat com o Antonio): BE so com gap de 5m sponsored a favor
Nota do Antonio: "estes BE nao sao bem colocados... a trade esta em negativo e nao e por ir a um gap de 5m contrario que se poe BE.
So da BE no long se houver um gap de 5m bullish sponsored (no short, bearish sponsored)". Regra fixa, registada antes de correr:
depois da entrada, quando FECHA um gap de 5m sponsored (vela do meio com corpo >= 1.5x a media) A FAVOR da trade e a trade esta a
ganhar nesse momento, o SL passa para a entrada (a zeros). Sem esse gap, o SL fica onde estava.
- **#274**: = #273 (gaps 15m/30m/1h, so longs, estrutura a favor, alvo 2-4R) com este BE.
- **#275**: = #250 (continuacao original, gaps de 5m) com este BE.
Aviso: a regra vem da opiniao do Antonio vista nestas trades; o dev pode estar inflacionado.
Resultados (2019-2026):
  #274 (= #273 + BE so com gap 5m sponsored a favor): 135 trades, +0.080R (#273: +0.133R), t 0.77, win 29% (#273: 33%), 71 BE (#273: 42).
  #275 (= #250 + esse BE): 1284 trades, -0.091R (#250: -0.073R), t -3.33, win 39% (#250: 29%), 325 BE (#250: 631).
  Os dois PIORES que a base. Leitura: depois da entrada fecha muitas vezes um gap sponsored a favor (o proprio movimento), o SL vai
  para zeros e o recuo normal tira a trade antes do alvo; no #250 cortar BE sobe a win rate mas as que voltam vao ao stop inteiro.

## 2026-12-03 10:50 (Claude, chat com o Antonio): SL na wick da estrutura, nao no gap inteiro
Pedido do Antonio: "quero que o SL fique na wick da estrutura e nao no FVG inteiro" (ex.: vai ao gap de 1h, entra, SL so ate a wick).
- **#276**: = #273 (gaps 15m/30m/1h, so longs, estrutura a favor, BE no 1.o gap contrario, alvo 2-4R) com o SL 1 tick abaixo do minimo
  da wick da manipulacao (o ponto mais baixo desde o toque no gap ate a entrada), em vez de abaixo do gap inteiro. O alvo continua em R
  (2-4R), por isso fica mais perto em pontos. Registado antes de correr. (O mesmo com gaps de 5m foi o #252: piorou.)
Resultado #276 (2019-2026): 154 trades (0.37/semana), +0.084R (#273: +0.133R), t 0.77, win 32%, stop mediano 16.5 pts (#273: 23),
  custos 0.094R por trade (#273: 0.063R). Por ano mais estavel: 2019 -1.7, 2020 -1.5, 2021 +0.6, 2022 -1.6, 2023 +6.3, 2024 +3.9,
  2025 +3.7, 2026 +3.2. Total +12.9R (#273: +18.0R). Asia +0.137R, NY +0.027R. REPROVADA (t < 3, poucas trades).

## 2026-12-03 11:45 (Claude, chat com o Antonio): porque e que a win rate do #276 e baixa e como subir
Diagnostico do #276 (154 trades): 42 TP (+2.0R), 71 SL (-1.1R), 34 BE (-0.09R), 7 por tempo (+1.37R). O alvo e sempre >= 2R
(mediana 2.0R) -> com alvo de 2R a win rate de equilibrio ja e ~35%. MFE: 62% das trades chegam a +0.5R, 48% a +1R, 37% a +1.5R,
28% a +2R. Das 71 perdas, 32 nunca passaram de +0.3R (falsa partida) e 13 chegaram a +1R e voltaram ao stop. Dos 34 BE so 5 foram
depois ao TP (o BE quase nunca corta ganhos aqui). Asia: win 35%, +0.14R; NY: win 28%, +0.03R.
- **#277**: = #276 com saida PARCIAL: fecha metade a +1R e o SL da outra metade vai para a entrada (a zeros); a outra metade segue
  para o alvo (2-4R). Hipotese: as 13 trades que chegam a +1R e voltam ao stop passam a ganhar meio R; a win rate sobe para perto
  dos 48% que chegam a +1R. Registado antes de correr (escolha feita a olhar para o MFE do #276: inflacionado).
Resultado #277: 154 trades, win 47.4% (#276: 31.8%), +0.044R (#276: +0.084R), t 0.53, total +6.8R (#276: +12.9R), pior ano -4.6%.
  Asia: win 57%, +0.145R; NY: win 37%, -0.062R. A parcial sobe a win rate mas corta metade do lucro. REPROVADA.

## 2026-12-03 12:00 (Claude, chat com o Antonio): "discricao" do bot - volume, choppiness, liquidez a volta do SL
Pedido do Antonio: "quero que o bot comece a ter discretion: perceber se existe volume, se esta choppy, se temos low resistance no
nosso stop loss". Novo sr/discricao.py (so passado): volume relativo (30 min vs mesmos 30 min dos 20 dias anteriores), Choppiness
Index 14 em 5m, niveis de liquidez por tomar ate 0.5R para la do SL (iman de stop hunt) e entre a entrada e o alvo. Analise
exploratoria em #272 (926 trades): volume alto e mercado menos choppy foram os tercos melhores; 2+ niveis colados ao SL foi o pior
(n=22). Em #276 (154 trades) os sinais sao instaveis (amostra pequena). Limites FIXOS e redondos, registados antes de correr:
nao choppy (CI < 50), volume >= 1.0x o normal, no maximo 1 nivel de liquidez colado ao SL. Se falhar, nao entra (o dia fica livre).
- **#278**: = #276 (gaps 15m/30m/1h, so longs, estrutura a favor, SL na wick, alvo 2-4R) + discricao.
- **#279**: = #272 (gaps 15m/30m/1h, long e short, sem filtro de estrutura, alvo 1-2R) + discricao: mais trades, para ver se a
  discricao sozinha da vantagem onde ha volume de trades suficiente para o objetivo de 14%/ano.
Aviso: os limites vieram de olhar para a analise do #272 -> resultado inflacionado.
Resultados (2019-2026):
  #278 (= #276 + discricao): 60 trades (0.15/semana), +0.045R (#276: +0.084R), t 0.25, win 28%. PIOR e ainda menos trades. REPROVADA.
  #279 (= #272 + discricao): 382 trades (0.9/semana), -0.075R (#272: -0.039R), t -1.67, win 34%. PIOR. REPROVADA.
  Leitura: volume, choppiness e liquidez colada ao SL, com limites simples, nao separam as boas das mas neste modelo (o que parecia
  nos tercos do #272 era ruido). Ficam na ficha de cada trade como informacao (Volume, Choppiness, Liquidez ate ao alvo / colada ao SL)
  para o Antonio julgar e marcar; so viram filtro se as notas dele mostrarem que as usa.

## 2026-12-03 12:05 (Claude, chat com o Antonio): mais setups (o Antonio quer ~3 trades por semana; o #276 faz 0.37)
O que corta trades no #276: janelas curtas (NY 9:30-11:00 e Asia 20:00-21:30), 1 trade por dia, so longs, estrutura a favor.
Regras fixas, registadas antes de correr:
- **#280**: = #276 (gaps 15m/30m/1h, so longs, 1h e diario a favor, SL na wick, alvo 2-4R, BE no 1.o gap contrario) com janelas
  maiores: NY 9:30-12:00, Asia 20:00-23:00 e Londres 2:00-5:00 (hora de NY); ate 2 trades por dia (uma de cada vez). Fecha tudo as
  12:00 NY e antes da abertura de NY (9:00).
- **#281**: = #280 tambem com shorts quando o 1h e o diario estao em baixa (o filtro de estrutura ja escolhe o lado).
Hipotese: o setup e o mesmo, so aparece em mais sitios; se a vantagem for do setup e nao das janelas, o R por trade mantem-se e as
trades sobem para ~1-2 por semana. Fasquia normal (>= 100 trades, t >= 3).
Resultados (2019-2026):
  #280 (mais janelas, so longs): 469 trades (1.14/semana), -0.049R, t -0.81, win 28%, stop mediano 11 pts (custos 0.11R/trade).
       Asia +0.028R (185), Londres -0.167R (155), NY -0.015R (129). REPROVADA.
  #281 (+ shorts com estrutura em baixa): 735 trades (1.78/semana), +0.002R, t 0.04, win 28%. Shorts +0.091R (266), longs -0.049R.
       2022-2025 positivos (+11.4, +3.9, +10.5, +14.4), 2019-2021 negativos (-13.3, -8.8, -16.1). REPROVADA.
  Leitura: alargar as janelas traz trades com stops pequenos (11-13 pts) onde os custos (~0.1R) comem tudo, e Londres perde. A
  vantagem do #276 estava nas janelas estreitas (ou era sorte de amostra pequena). Este modelo nao chega a 3 trades/semana com vantagem.

## 2026-12-03 12:15 (Claude, chat com o Antonio): corrigir as regras em pontos fixos (escala com a volatilidade)
Diagnostico: o NQ passou de ~7 700 (2019, range diario ~83 pts) para ~28 700 (2026, ~445 pts). O stop maximo de 50 pts e o minimo de
~4.4 pts eram fixos -> em 2019 os stops eram de ~8 pts e os custos (~1.1 pts) levavam ~15% do R; em 2026 ~5%. Correcao fixa,
registada antes de correr: stop maximo = 0.25 x ATR diario de 14 dias (dias ja fechados; = 50 pts com o NQ de 2023), stop minimo =
max(4 x custos, 0.04 x ATR). O resto igual (SMC: gaps 15m/30m/1h, IFVG de 1m, estrutura a favor, SL na wick, alvo 2-4R).
- **#282**: = #276 com esta escala.   - **#283**: = #281 (janelas largas, long e short com estrutura) com esta escala.
Hipotese: se os anos maus de 2019-2021 eram sobretudo erro de escala, ficam perto de 0; se continuarem maus, e regime de mercado.
Resultados (2019-2026):
  #282 (= #276 em ATR): 129 trades, +0.052R (#276: +0.084R), t 0.46, win 30%. Por ano: -0.4, -3.5, -3.0, +3.8, +3.8, -1.5, +4.0, +3.5.
  #283 (= #281 em ATR): 558 trades, -0.065R (#281: +0.002R), t -1.25, win 25%. 2019-2021 continuam negativos (-12.0, -7.8, -5.3).
  Leitura: a escala por ATR e mais honesta mas piora; os anos 2019-2021 continuam negativos -> e sobretudo REGIME de mercado (anos
  de pouca tendencia), nao so erro de escala. Parte dos bons anos recentes vinha do limite fixo de 50 pts escolher stops apertados em
  anos de muita volatilidade.

## 2026-12-03 12:25 (Claude, chat com o Antonio): "quero o bot a pegar mais bangers" -> alvos maiores (o risco por trade fica em 1%)
- **#284**: = #276 (SMC: gaps 15m/30m/1h, IFVG 1m, so longs, estrutura a favor, SL na wick, BE no 1.o gap contrario) com alvo na
  1.a liquidez entre 3R e 8R; sem liquidez nessa faixa, alvo 3R.   - **#285**: = #281 (janelas largas, long e short) com o mesmo alvo.
Hipotese: o MFE do #276 mostra 28% das trades a chegar a +2R; as que continuam (tendencia forte) podem dar 3-8R e pagar varias
perdas. A saida por tempo (12:00 NY) continua. Registado antes de correr.
Resultados (2019-2026):
  #284 (= #276 com alvo 3-8R): 154 trades, +0.074R (#276 +0.084R), win 27%, 17 trades >= 3R (antes 3), maior +4.5R. REPROVADA.
  #285 (= #281 com alvo 3-8R): 728 trades (1.76/semana), +0.030R, t 0.50, win 22%, 82 trades >= 3R, maior +7.6R, total +21.6R,
       pior sequencia de perdas 17. Por ano: -7.9, -3.2, -17.7, +14.5, +4.8, +17.5, +0.5, +13.1. Shorts +0.134R (266), longs -0.030R.
       REPROVADA, mas e a primeira com ~1.8 trades/semana e total positivo.

## 2026-12-03 12:40 (Claude, chat com o Antonio): "quero no minimo win rate acima de 50%"
- **#286**: = #285 com saida parcial: metade a +1R e o SL da outra metade para a entrada; a outra metade segue para o alvo 3-8R.
- **#287**: = #285 com alvo fixo a 1R e sem BE (a trade so acaba no SL, no TP de 1R ou por tempo).
Hipotese: no #276 48% das trades chegavam a +1R; com saida a 1R (parcial ou total) a win rate sobe para perto de 50%. Pergunta: o
que sobra do R por trade. Registado antes de correr.
Resultados (2019-2026, 735 trades, 1.8/semana):
  #286 (parcial a +1R): win 44.6%, -0.012R, t -0.32. REPROVADA.
  #287 (alvo 1:1, sem BE): win 52.6%, -0.047R, t -1.27 (antes de custos +0.051R; custos ~0.097R por trade). Shorts +0.02R, longs -0.08R.
  Mesmo so com stops >= 20 pts a win rate fica em ~50% e o R negativo. REPROVADA.
  Leitura: a 1:1 o SMC acerta ~53%, mas com stops de ~13 pts os custos (~1.1 pts) levam ~0.1R por trade e um 1:1 precisa de >= ~56%.

## 2026-12-03 12:55 (Claude, chat com o Antonio): modelo BIAS -> DOL -> KEY LEVEL em discount/premium -> manipulacao -> entrada
Descricao do Antonio: "antes da trade ele ve o DOL que o mercado quer ir a partir do movimento que esta a fazer, define um DOL e um
key level que tem de estar em discount ou premium; espera-se a manipulacao e entra-se". Regras fixas (registadas antes de correr):
- BIAS: estrutura de 1h (ultimos 2 topos e 2 fundos confirmados, fractal 2+2): HH+HL = alta (so longs), LH+LL = baixa (so shorts).
- DOL: a liquidez mais proxima ainda por tomar (PDH/PDL, maximo/minimo da Asia e de Londres, topos/fundos de 1h dos ultimos 3 dias)
  a pelo menos 1R na direcao do bias. Sem DOL nao ha trade. O alvo (TP) e o DOL.
- KEY LEVEL: gap sponsored de 15m/30m/1h a favor, dentro do range entre o ultimo fundo de 1h (long) / topo de 1h (short) e o DOL,
  e em DISCOUNT (abaixo dos 50% do range) no long / PREMIUM (acima dos 50%) no short.
- MANIPULACAO + ENTRADA: o preco volta ao key level, faz a wick e inverte um FVG de 1m com displacement (IFVG) -> entrada no fecho.
  SL 1 tick para la da wick. Janelas NY 9:30-12:00, Asia 20:00-23:00, Londres 2:00-5:00 (NY); ate 2 trades por dia.
- **#288**: sem BE.   - **#289**: com BE no 1.o gap contrario de 15m/30m/1h (SL para a entrada).
Fasquia oficial (>= 100 trades, t >= 3) e o objetivo do Antonio: win rate ~60% e ~14%/ano.
Resultados #288/#289 (2019-2026): #288 569 trades (1.4/semana), win 21%, -0.033R; #289 609 trades, win 11%, -0.017R. Por ano muito
  irregular (2023 +34%, 2024 +23%; 2021 -29%). O DOL fica em mediana a 5.8R (stop na wick de 1m e pequeno; a liquidez esta longe):
  so 68 trades chegam ao DOL, 438 ao SL. REPROVADAS.
- **#290** (registado depois de ver o #288, para a win rate): = #288 com o SL para la do key level inteiro (gap + wick, nao so a wick)
  e so entra se o DOL estiver entre 1R e 2.5R. Hipotese: alvo perto em R = win rate alta, como o Antonio quer (~60%).
Resultado #290: 152 trades (0.37/semana), win 35%, -0.195R, t -2.02; todos os anos negativos ou ~0. REPROVADA.
  Leitura: mesmo com o DOL perto (1-2.5R) e o SL para la do key level, so 35% chegam ao DOL. O modelo bias/DOL/key level, mecanizado
  assim, nao tem vantagem no NQ 2019-2026.

## 2026-12-03 (Claude, chat com o Antonio): #291-#294 gaps de 15m+ como DOL e como key level
Pedido do Antonio: "pode nao focar no dol, se houver gaps de 15m ou de 30m no meio isso pode vir a ser um dol, qualquer gap de 15m
para cima pode ser dol ou keylevel desde que tenha entry model". Hipotese: com gaps de 15m/30m/1h por tocar como alvo, o DOL fica
mais perto (no #288 a mediana era 5.8R) -> win rate maior; e mais key levels -> mais trades. Parametros fixos (base = #288):
- #291 = #288 + DOL pode ser tambem um gap de 15m/30m/1h ainda por tocar a frente (alvo = 1.o toque no gap), o mais perto a >= 1R.
- #292 = #291 sem o filtro discount/premium (qualquer key level com entry model).
- #293 = #292 com QUALQUER gap de 15m+ como key level (nao so os sponsored).
- #294 = #293 com o SL para la do key level inteiro (stop maior, custos pesam menos).
Aviso: ja sao 46 testes SMC no NQ; mais testes = mais desconfianca.
Resultados #291-#294 (2019-2026, NQ, custos de futuros):
- #291 (gaps tambem como DOL): 429 trades (1.0/sem), win 26%, -0.004R, t -0.03. DOL mediano 3.65R (antes 5.8R).
- #292 (+ sem discount/premium): 1226 (3.0/sem), win 30%, -0.052R, t -0.98. 2024 +42%, 2025 +11%, 2026 +19%; 2019-2023 negativos.
- #293 (+ qualquer gap 15m+ como key level): 1588 (3.9/sem), win 30%, -0.054R, t -1.14. 2024-26: +17/+31/+37%; 2019-23 todos negativos.
- #294 (+ SL alem do key level): 1302 (3.2/sem), win 33%, -0.073R, t -1.63. 2025-26 +32/+39%; 2019-24 negativos.
Leitura: o DOL ficou mais perto e os trades/semana chegaram a 3-4, mas o win rate nao passa dos 33%. As trades com alvo <= 2R
ganham ~41% e mesmo assim dao -0.07 a -0.12R (custos ~0.1R/trade). Todas REPROVADAS. Padrao igual ao resto: positivo so 2024-26.

## 2026-12-03 (Claude, chat com o Antonio): #295-#297 bias
Antonio: "estamos a definir mal o bias, se estamos bearish eu quero shorts porque e mais probabilidade".
Diagnostico ANTES (nas trades ja corridas #288-#294, por isso enviesado): o bias de prazo maior (media de 20/50/200 dias, EMA50 de 4h)
NAO separa ganhadoras de perdedoras. O que separa sempre e a vela diaria de ONTEM: trades no sentido de ontem -0.11 a -0.27R,
trades CONTRA a vela de ontem +0.06 a +0.25R (#288 +0.252, #291 +0.194, #293 +0.061, #294 +0.069). Shorts so melhores no #291/#292.
Hipotese: depois de um dia de expansao, o dia seguinte tende a retracar (premium/discount do dia anterior); entrar na continuacao
de ontem e comprar/vender tarde. Parametros fixos:
- #295 = #293 so shorts (pedido do Antonio).
- #296 = #293 so trades CONTRA a vela diaria de ontem (dia 18:00-18:00 NY, ja fechado).
- #297 = #291 so trades contra a vela de ontem.
AVISO: #296/#297 vem de olhar para estas mesmas trades -> resultado inflacionado; so a demo prova.
Resultados #295-#297 (2019-2026):
- #295 (#293 so shorts): 784 trades (1.9/sem), win 29%, -0.034R, t -0.49. 2019-23 negativos, 2025-26 +21%. REPROVADA.
- #296 (#293 contra a vela de ontem): 538 (1.3/sem), win 31%, +0.048R, t 0.54. Asia +0.29R, NY -0.10R. REPROVADA (t < 3).
- #297 (#291 contra a vela de ontem): 187 (0.45/sem), win 30%, +0.204R, t 1.14; 6 de 8 anos positivos. REPROVADA (< 100 trades, t < 3).
Leitura: so shorts nao resolve. Contra a vela de ontem melhora (como o diagnostico dizia, mas o diagnostico usou as mesmas trades).

## 2026-12-03 (Claude, chat com o Antonio): #298-#300 SL protegido + DOL seguro (longs e shorts)
Antonio: "nao quero so shorts, quero que o bot seja agil e consiga perceber um stop loss protegido e um dol seguro para entry".
Hipotese: ~70% das entradas no IFVG de 1m batem no SL porque a manipulacao ainda nao acabou. Se esperarmos que o 5m PARTA estrutura
(CHoCH) depois da wick, o fundo/topo da manipulacao fica protegido; e com o DOL perto (seguro) o win rate sobe.
Regras fixas (base #293: bias estrutura 1h, longs e shorts; key level = qualquer gap 15m/30m/1h; DOL = liquidez ou gap 15m+ por tocar):
- Entrada: vela de 5m fecha para la do ultimo topo (long) / fundo (short) de 5m (fractal 2+2, ja confirmado) feito antes da wick,
  com corpo >= 1.5x a media de 20 corpos de 5m; ate 120 min depois do toque. Entra no fecho dessa vela.
- SL = wick da manipulacao (o fundo/topo protegido) + 1 tick; risco 4x custos a 80 pts (cabe em 1 MNQ).
- #298: DOL o mais perto a 1R-3R (se o mais perto estiver a > 3R nao entra).
- #299: #298 so contra a vela diaria de ontem (longs e shorts).
- #300: #298 com DOL a 1R-2R (mais seguro, win rate maior).
Resultados #298-#300 (2019-2026):
- #298: 326 trades (0.79/sem), win 41%, -0.044R, t -0.65, stop mediano 25 pts (cabe em MNQ). REPROVADA.
- #299: 108 (0.26/sem), win 44%, +0.017R, t 0.14. REPROVADA.
- #300: 232 (0.56/sem), win 42%, -0.100R, t -1.38. REPROVADA.
Leitura: a confirmacao no 5m sobe o win rate de ~30% para 41-44% e o stop duplica (custos de 0.10R para 0.05R), mas o ganho medio
cai e continua sem vantagem; e corta as trades para < 1 por semana.

## 2026-12-03 (Claude, chat com o Antonio): #301-#303 leitura do Antonio de hoje (inversao de gap de 30m + relative equal highs)
Antonio (15:38): "o bias era bullish... temos relative equal highs em cima que tem interesse de ser capturado. cenario 1: gap de 30m e
longs ate ao high de 1h; cenario 2: cont longs. Alem disso temos inversao de um gap de 30m que mostra bullish bias e estrutura".
Hoje: topos de 15m a 27529.75 (02:00), 27530.00 (08:00) e 27527.00 (14:45) = relative equal highs; gap de 30m de baixa
27444.75-27466.00 invertido as 14:45. O #285 ficou de fora porque o filtro de estrutura pedia 1h E diario a favor (1h neutro).
Regras fixas (longs e shorts):
- Bias = ultima inversao de um gap de 30m (fecho de 30m para la de um FVG contrario); fica ate inversao oposta. Sem filtro de estrutura.
- Key level = qualquer gap de 30m/1h a favor do bias (cenario 1); entrada no IFVG de 1m com displacement; SL na wick.
- DOL = o mais perto entre liquidez (PDH/PDL, topos/fundos de 1h, sessoes) e RELATIVE EQUAL HIGHS/LOWS (2 topos/fundos de 15m a
  <= 0.02% um do outro), a 1R-3R; se o mais perto estiver a > 3R nao entra.
- #301: isto. #302: com a entrada confirmada no 5m (SL protegido). #303: #301 + gaps de 15m+ por tocar tambem como DOL.
Aviso: regra tirada de um dia que o Antonio viu; 58 variantes SMC ja testadas.
Resultados #301-#303 (2019-2026): TODAS REPROVADAS, e significativamente negativas.
- #301: 1142 trades (2.8/sem), win 35%, -0.111R, t -2.76. So 2024-26 positivos.
- #302 (entrada 5m): 394 (0.95/sem), win 38%, -0.127R, t -2.15.
- #303 (+ gaps como DOL): 1404 (3.4/sem), win 36%, -0.106R, t -2.96.
Leitura: o bias pela inversao de gap de 30m e PIOR que a estrutura de 1h (t -2.8 a -3.0: perde mais do que o acaso). Nao inverter
o sinal para "fazer passar" (seria procurar sorte).
Revisao do long do Antonio as 9:50 NY (14:50 Lisboa): stophunt 14:45-14:49 (minimo 27374.50) dentro do gap de 5m sponsored de alta
27383.00-27427.25; vela de 14:50 com displacement (27381 -> 27427); alvo os relative equal highs 27527-27530 (maximo 27527.00 as 14:57).
O #285 nao entrou por 3 regras: (1) so usa gaps de 15m/30m/1h (pedido do Antonio no #272, os de 5m sairam), (2) filtro de estrutura
pede 1h E diario a favor e o 1h estava neutro, (3) o stop na wick dava ~53 pts > maximo de 50 pts.

## 2026-12-03 (Claude, chat com o Antonio): #304-#306 voltar aos gaps de 5m sponsored
Antonio: "ok, entao vamos por a usar 5m sponsored" (depois da revisao do long de 9:50 NY). Regras fixas:
- #304 = setup da trade de hoje: key level = gap sponsored de 5m/15m/30m/1h a favor do bias do #285 (ultimo FVG de 1h desrespeitado),
  SEM filtro de estrutura; a manipulacao tem de varrer um fundo (long) / topo (short) de 5m (fractal 2+2) das 2h antes (stophunt);
  entrada no IFVG de 1m com displacement; SL na wick (ate 80 pts, cabe em MNQ); DOL = o mais perto entre liquidez e relative equal
  highs/lows (2 topos/fundos de 15m a <= 0.02%), a 1R-3R.
- #305 = #304 sem exigir o stophunt (mede o efeito do stophunt).
- #306 = #285 (o da demo) com os gaps de 5m sponsored de volta, tudo o resto igual.
Lembrete: os gaps de 5m ja estiveram em #249-#271 (todos negativos, com outros alvos/filtros).
Resultados #304-#306 (2019-2026): TODAS REPROVADAS.
- #304 (setup de hoje, com stophunt): 1289 trades (3.1/sem), win 38%, -0.024R, t -0.62; 2024-26 +20/+21/+23%; 2019-23 negativos.
- #305 (sem stophunt): 2304 (5.6/sem), win 36%, -0.075R, t -2.60. O stophunt vale ~+0.05R por trade.
- #306 (#285 + 5m sponsored): 1085 (2.6/sem), win 18%, +0.004R, t 0.10 (o #285 da +0.03R).
Nenhuma apanhou o long de 9:50 NY: a vela de 5m das 14:45 (Lisboa) fechou a 27381.50, 1.5 pts abaixo do gap (27383.00), e o bot
mata um gap quando um fecho passa para o outro lado (e o fecho de 1m das 14:48 tambem).

## 2026-12-03 (Claude, chat com o Antonio): #307-#309 tolerancia do gap (stophunt que fecha um pouco para la)
Antonio: "sim isso, faz testes". Hipotese: no stophunt o preco pode fechar uns pontos para la do gap sem o invalidar (hoje 9:45 NY:
fecho de 5m 1.5 pts abaixo do gap e depois +1.9R). Regra nova fixa: o gap (e o setup armado) so morre no FECHO de uma vela de 5m
para la dele por mais de uma tolerancia; os fechos de 1m deixam de contar.
- #307 = #304 com tolerancia = 25% da altura do gap.
- #308 = #304 com tolerancia = 2% do ATR diario de 14 dias (~10 pts com o NQ a 27 000).
- #309 = #306 (#285 + 5m sponsored) com a tolerancia de 25% do gap.
Resultados #307-#309 (2019-2026): TODAS REPROVADAS.
- #307 (#304 + tolerancia 25% do gap): 1650 (4.0/sem), win 37.5%, -0.050R, t -1.46 (pior que o #304, -0.024R).
- #308 (#304 + tolerancia 2% ATR): 1969 (4.8/sem), win 38%, -0.023R, t -0.73 (igual ao #304, com mais trades).
- #309 (#306 + tolerancia): 1261 (3.1/sem), win 17%, -0.002R, t -0.05.
O long de 9:50 NY continua de fora: com a tolerancia o gap sobrevive e a vela das 14:50 (Lisboa) da displacement + IFVG, mas o
stophunt nao varreu nenhum fundo de 5m (fractal 2+2) - so fundos de 1m; sem exigir o stophunt, o dia ja tinha 2 trades (max_dia=2).

## 2026-12-04 agente NQ - sessao agendada (4 ideias; registadas ANTES de correr; futuros reais 2019-2026, custos MNQ)
Contexto: a C22 mostrou que comprar quedas no NQ tem vantagem pequena (t < 2) e stops diarios grandes demais para 1 MNQ.
Objetivo: 2-3 trades/semana, win rate alto, stops <= 250 pts. Todas so long, regime fixo = fecho das 16:00 NY acima da
media dos ultimos 200 fechos das 16:00 (o mesmo filtro da ibs-cash-1h; so passado). Criterio fixo: >= 100 trades, meanR > 0,
t >= 3.0, ES >= 0. Ideias NQ testadas antes: #247-#309 (SMC/continuacao/Bionic) + C22; estas sao #310-#313.
- **#310 nq-overnight-dip-1h** (1h): hipotese = o retorno do NQ concentra-se na noite (fecho -> abertura; Cliff/Cooper/Gulen 2008,
  Lou/Polk/Skouras 2019) e mais ainda depois de um dia cash fraco (procura de quem compra a queda). Entrada: no fecho da vela das
  15:00 NY (=16:00), se o IBS da sessao cash (09:00-16:00) < 0.5 e regime ligado -> long na abertura das 16:00. Saida: fecho da vela
  das 08:00 NY (09:00, antes da abertura cash); stop 3 ATR de 1h; sem alvo. Esperado ~1.5 trades/semana.
- **#311 nq-rsi2-1h-cash** (1h): hipotese = reversao a media de Connors em tendencia, agora em 1h (mais trades, stop pequeno).
  Entrada: no fecho de uma vela 1h da sessao cash (velas das 10:00 as 14:00 NY), RSI(2) de 1h < 10 e regime ligado -> long.
  Saida: fecho de 1h acima da media dos ultimos 5 fechos de 1h, ou 12 velas; stop 3 ATR de 1h; sem alvo.
- **#312 nq-gapfill-15m** (15m): hipotese = gaps de abertura pequenos para baixo em tendencia de alta tendem a fechar (vendas
  overnight sem noticia sao absorvidas na abertura). Entrada: no fecho da 1.a vela de 15m do cash (09:30-09:45 NY), se a abertura
  das 09:30 ficou entre 0.15% e 0.75% abaixo do fecho das 16:00 anterior, o fecho da vela continua abaixo desse fecho, e regime
  ligado -> long. Saida: fecho de 15m >= fecho das 16:00 anterior (gap fechado) ou fecho da vela das 15:45 (16:00); stop 3 ATR de 15m.
- **#313 nq-pdl-reclaim-15m** (15m; "turtle soup" intraday / sweep da liquidez do dia anterior, linguagem do Antonio): hipotese =
  o varrimento do minimo da sessao cash anterior (PDL) seguido de fecho de volta acima dele apanha stops e reverte. Entrada: entre
  as velas das 09:45 e 11:30 NY (fecho), se algum minimo de hoje desde as 09:30 ficou abaixo do PDL e a vela fecha acima do PDL,
  regime ligado, 1.o sinal do dia -> long. Saida: alvo 1R, stop 3 ATR de 15m, ou fecho da vela das 15:45; 1 trade por dia.
Resultados (2019-2026, futuros MNQ): #310 +0.035R/635, t 1.50, win 57%, ES +0.036R (positiva mas pequena); #311 -0.010R/594, t -0.44;
#312 -0.008R/436, t -0.17, ES -0.085R; #313 -0.011R/591, t -0.35. Todas REPROVADAS. Stops medianos 94-194 pts (todos cabem em 1 MNQ).

## 2026-12-04 agente NQ - sessao agendada 2 (4 ideias; registadas ANTES de correr; futuros reais 2019-2026, custos MNQ)
Contexto: a melhor perna da C22 e a ibs-cash-1h (sinal no fecho das 16:00, stop de 1h que cabe em MNQ: 250 trades +0.131R t 1.79 no
dev antigo). As outras pernas da C22 (double7-d, down3-d) usam stops diarios que NAO cabem em 1 MNQ. Hipotese geral: a vantagem de
comprar quedas em tendencia (Connors; reversao de curto prazo documentada em indices) mede-se nos FECHOS das 16:00 e nao precisa de
um stop diario; com stop de 3 ATR de 1h o risco cabe em 1 MNQ. Todas so long, regime16 = fecho das 16:00 acima da media dos ultimos
200 fechos das 16:00 (so passado), entrada no fecho da vela que acaba as 16:00 NY, maximo 115 velas de 1h (~5 dias), sem alvo,
stop 3 ATR de 1h (motor). Criterio fixo: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0. Parametros fixos, sem grelhas.
- **#314 nq-double7-cash-1h**: "double 7s" de Connors nos fechos das 16:00. Entrada: fecho das 16:00 e o mais baixo dos ultimos 7
  fechos das 16:00 e regime16. Saida: fecho das 16:00 e o mais alto dos ultimos 7 fechos das 16:00, ou 115 velas.
- **#315 nq-down3-cash-1h**: 3 fechos das 16:00 seguidos a descer (cada um abaixo do anterior) e regime16. Saida: primeiro fecho
  das 16:00 acima do fecho das 16:00 anterior, ou 115 velas. Hipotese: sequencias de descidas em tendencia de alta revertem rapido.
- **#316 nq-ibs-down-cash-1h**: a ibs-cash-1h com UMA mudanca: alem de IBS da sessao cash < 0.2, o fecho das 16:00 tem de estar
  abaixo do fecho das 16:00 anterior (dia realmente a descer; um IBS baixo num dia que subiu e ruido). Saida igual a ibs-cash-1h
  (fecho das 16:00 com IBS > 0.7, ou 115 velas). Hipotese: menos trades mas mais vantagem por trade (sobe o t).
- **#317 nq-bb-cash-1h**: banda de Bollinger nos fechos das 16:00: fecho das 16:00 abaixo da media dos ultimos 20 fechos das 16:00
  menos 2 desvios padrao e regime16. Saida: fecho das 16:00 acima da media dos ultimos 5 fechos das 16:00, ou 115 velas.
  Hipotese: queda de 2 desvios dentro de tendencia de alta = excesso de curto prazo que reverte em dias.
Resultados (2019-2026, futuros MNQ): #314 +0.158R/195, t 1.46, win 42%, ES +0.082R; #315 +0.213R/89 (< 100), t 1.96, win 64%, ES +0.174R,
nenhum ano negativo; #316 +0.092R/296, t 1.35, win 51%, ES +0.088R, pior ano -9.2%; #317 +0.248R/54, t 1.33, ES +0.103R, stop 258 pts.
Todas REPROVADAS (t < 3). As 4 positivas no NQ e no ES: confirma a familia de comprar quedas nos fechos das 16:00, mas pequena.

## 2026-12-04 agente NQ - sessao agendada 3 (4 ideias; registadas ANTES de correr; futuros reais 2019-2026, custos MNQ)
Contexto: a familia "comprar quedas nos fechos das 16:00 com stop de 1h" e positiva no NQ e no ES em todas as variantes (#314-#317,
ibs-cash-1h), mas nenhuma chega a t 3 sozinha (poucas trades ou vantagem pequena). Esta sessao: juntar, sair mais cedo, mais trades.
Stop 3 ATR de 1h (motor), entrada no fecho da vela que acaba as 16:00 NY, maximo 115 velas, sem alvo. Criterio fixo: >= 100 trades,
meanR > 0, t >= 3.0, ES >= 0. Parametros fixos, sem grelhas. Numeros #318-#321.
- **#318 carteira dip16** (nq_lab --carteira): ibs-cash-1h + nq-down3-cash-1h + nq-double7-cash-1h + nq-bb-cash-1h, por esta ordem
  de prioridade, 1 trade de cada vez, paragem do mes a -3% (regra do nq_lab). Hipotese: sinais diferentes da mesma vantagem em dias
  diferentes -> mais trades com a mesma vantagem por trade -> t maior. Nada novo nas regras (o proximo passo da sessao 2).
- **#319 nq-ibs-fpc-cash-1h**: ibs-cash-1h com UMA mudanca na saida: sai no 1.o fecho das 16:00 ACIMA do preco de entrada ("first
  profitable close" de Connors) ou 115 velas (em vez de IBS > 0.7). Hipotese: a reversao de curto prazo da o grosso no 1.o-2.o dia;
  sair no primeiro fecho com lucro sobe a win rate (objetivo do Antonio) e encurta o tempo em mercado.
- **#320 nq-ibs-pop-short-cash-1h**: espelho em short para o regime de baixa: fecho das 16:00 ABAIXO da media dos ultimos 200 fechos
  das 16:00 (regime16 desligado), IBS da sessao cash > 0.8 -> short; sai no fecho das 16:00 com IBS < 0.3, ou 115 velas. Hipotese:
  em tendencia de baixa as subidas de um dia falham (reversao de curto prazo + tendencia); da trades em anos como 2022 (pior ano).
- **#321 nq-ibs-cash-allreg-1h**: ibs-cash-1h SEM o filtro da media de 200 (long sempre que IBS cash < 0.2). Hipotese: a reversao
  de curto prazo dos indices tambem existe em baixa (Connors mostra dips positivos nos dois regimes); mais trades. Risco: 2022.
Resultados (2019-2026, futuros MNQ): #318 carteira +0.099R/317, t 1.44, win 50%, pior ano -6.6% (juntar baixa o t: sinais nos mesmos
dias); #319 +0.109R/310, t 1.70, win 56%, pior ano -2.7%, ES +0.077R; #320 short +0.147R/125, t 1.22, 2023 -10.5%; #321 sem regime
+0.122R/496 (1.2/semana), t 2.23, win 51%, ES +0.114R, pior ano -6.9%. Todas REPROVADAS (t < 3). Stops medianos 193-221 pts (cabem em MNQ).

## 2026-12-04 agente NQ - sessao agendada 4 (4 ideias; registadas ANTES de correr; futuros reais 2019-2026, custos MNQ)
Contexto: a melhor da familia "comprar quedas nos fechos das 16:00" e a #321 (IBS cash < 0.2 sem filtro de regime: +0.122R/496,
1.2/semana, t 2.23, ES +0.114R). Esta sessao: 4 mudancas UNICAS a #321, cada uma com fundamento proprio. Entrada no fecho da vela que
acaba as 16:00 NY, stop 3 ATR de 1h (motor), maximo 115 velas, sem alvo salvo indicado. Criterio fixo: >= 100 trades, meanR > 0,
t >= 3.0, ES >= 0. Parametros fixos, sem grelhas. Numeros #322-#325. Aviso: a #321 ja foi escolhida por ser a melhor de ~78 ideias;
variantes dela herdam esse vies de selecao.
- **#322 nq-ibs-fpc-allreg-1h**: entrada da #321 (sem regime) + saida da #319 (1.o fecho das 16:00 acima do preco de entrada, ou 115
  velas). Hipotese: as duas mudancas sao independentes (mais trades sem regime; saida mais cedo sobe a win rate e encurta o tempo em
  mercado, objetivo do Antonio).
- **#323 nq-ibs-hivol-1h**: #321 so quando a volatilidade recente esta alta: desvio padrao dos ultimos 10 retornos fecho-a-fecho das
  16:00 > desvio padrao dos ultimos 100. Hipotese (Nagel 2012, "Evaporating liquidity"): o retorno da reversao de curto prazo e a paga
  de quem da liquidez e e maior quando a volatilidade sobe; em mercado calmo um IBS baixo e ruido.
- **#324 nq-ibs-overnight-1h**: entrada da #321; sai no fecho da vela das 08:00 NY do dia seguinte (09:00, antes da abertura cash).
  Hipotese: o ganho do NQ concentra-se na noite (Lou/Polk/Skouras 2019) e o ressalto depois de um fecho fraco acontece sobretudo
  overnight; segurar so a noite tira o ruido do dia seguinte (mais trades/semana com a mesma exposicao curta).
- **#325 nq-ibs-tp1-allreg-1h**: #321 com alvo fixo de 1R (o resto igual). Hipotese: o ressalto de curto prazo raramente vai longe;
  fechar a +1R sobe a win rate (objetivo do Antonio) sem perder muito R por trade.
Resultados (2019-2026, futuros MNQ): #322 +0.114R/481, t 2.11, win 53%, 1.16/semana, pior ano -5.0%, ES +0.119R; #323 +0.052R/231, t 0.66,
ES -0.027R, stop 257 pts (volatilidade alta PIORA); #324 +0.056R/403, t 1.89, win 58%, pior ano -3.0%, ES +0.021R; #325 +0.057R/863
(o motor volta a entrar com o sinal ligado depois do alvo), t 1.90, win 58%, 2.09/semana. Todas REPROVADAS (t < 3). A #321 continua a melhor.

## 2026-12-04 agente NQ - sessao agendada 5 (23h; 4 ideias; registadas ANTES de correr; futuros reais 2019-2026, custos MNQ)
Contexto: ~82 ideias NQ, nenhuma passa. A familia "IBS baixo no fecho das 16:00" esta esgotada em variantes de saida/filtro (#318-#325;
a melhor continua a #321, t 2.23). Esta sessao muda de angulo: 2 ideias intraday de reversao em 15m (o dia em vez da noite), 1 dip mais
fundo em 2 dias, e 1 de momento (familia diferente, para diversificar). Sem filtro de regime salvo indicado. Parametros fixos, sem grelhas.
Criterio fixo: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0. Numeros #326-#329.
- **#326 nq-midday-ibs-15m** (15m): hipotese = quem da liquidez numa manha de vendas e pago na tarde (reversao intradiaria de curto
  prazo; Heston/Korajczyk/Sadka 2010, procura de liquidez concentrada na abertura). Entrada: no fecho da vela de 15m que acaba as
  12:00 NY, IBS da sessao cash desde as 09:30 < 0.15 e preco abaixo do fecho das 16:00 anterior -> long. Saida: fecho da vela que
  acaba as 16:00; stop 3 ATR de 15m (motor); sem alvo.
- **#327 nq-ibs2d-1h** (1h): hipotese = um fecho no fundo do intervalo de DOIS dias cash e uma sobrevenda mais funda que a de 1 dia
  (mais paga de liquidez por trade, t maior com menos trades). Entrada: no fecho das 16:00, (fecho - minimo cash dos 2 dias) /
  (maximo - minimo cash dos 2 dias) < 0.15 -> long. Saida: fecho das 16:00 com IBS de 1 dia > 0.7, ou 115 velas; stop 3 ATR de 1h.
- **#328 nq-gapdown-big-15m** (15m): hipotese = gaps de abertura GRANDES para baixo (> 0.75%, o complemento da #312) sao vendas
  forcadas overnight; quando a 1.a vela de 15m fecha acima da sua abertura (compradores a chegar) o gap tende a fechar em parte.
  Entrada: no fecho da vela das 09:30-09:45, abertura das 09:30 > 0.75% abaixo do fecho das 16:00 anterior e fecho da vela > abertura
  da vela -> long. Saida: fecho de 15m >= fecho das 16:00 anterior (gap fechado) ou fecho da vela que acaba as 16:00; stop 3 ATR de 15m.
- **#329 nq-hi20-16-1h** (1h): hipotese = momento de serie temporal (Moskowitz/Ooi/Pedersen 2012) no indice que mais tende (NQ),
  com stop de 1h para caber em MNQ. Entrada: fecho das 16:00 e o maximo dos ultimos 20 fechos das 16:00 e acima da media dos ultimos
  200 fechos das 16:00 -> long. Saida: fecho das 16:00 abaixo do minimo dos 10 fechos das 16:00 anteriores, ou 115 velas; stop 3 ATR
  de 1h; sem alvo. Esperado: win rate baixa (familia diferente; serve para diversificar a carteira de quedas).
Resultados (2019-2026, futuros MNQ): #326 +0.034R/272, t 0.76, ES -0.016R; #327 +0.140R/366 (0.9/semana), t 2.16, win 51%, pior ano
-3.7%, ES +0.152R; #328 -0.093R/176, t -1.37; #329 +0.198R/241, t 1.91, win 42%, pior ano -9.9%, ES +0.034R. Todas REPROVADAS (t < 3).
Stops medianos 138-210 pts (cabem em MNQ). Demo #D5: 0 trades desde 03-12 (normal para ~0.85/semana).

## 2026-12-04 noite (Claude, pedido do Antonio as 23:01: "testes exaustivos ate as 5 da manha, bots em simultaneo") - #400+
Numeracao #400+ para nao chocar com os agentes agendados (que seguem #326+). Motor novo sr/intraday.py (stops e alvos ao PRECO,
1 trade de cada vez, stop verificado antes do alvo, custos MNQ 1.1 pts; ES como confirmacao) + sr/intra_ideas.py + nq_intra.py.
Criterio fixo: 2019-2026, >= 100 trades, meanR > 0, t >= 3.0, ES >= 0. Parametros fixos, sem grelhas. Horas de Nova Iorque.
Lote 1 (abertura e sessoes):
- **#400 orb5** (Zarattini, Barbon e Aziz 2023, ORB de 5 min no QQQ): 1.a vela de 5m (9:30-9:35); se fechou acima da abertura ->
  long na abertura das 9:35, stop no minimo dessa vela; abaixo -> short, stop no maximo. Sem alvo; sai as 16:00. 1 por dia.
- **#401 orb30** (Crabel, opening range): range 9:30-10:00; 1.o fecho de 1m fora do range entre 10:00 e 12:00 -> entra a favor na
  abertura seguinte; stop no meio do range; sai as 16:00. 1 por dia.
- **#402 vwap2** (reversao intraday a VWAP, quem da liquidez nos excessos): VWAP e desvio padrao ponderado pelo volume desde as 9:30;
  entre 10:00 e 15:00, fecho de 1m abaixo de VWAP - 2 desvios -> long (acima de +2 -> short) na abertura seguinte; alvo = VWAP nesse
  minuto; stop a 1.5x a distancia a VWAP (win rate alto, alvo ~0.67R); sai as 15:55. 1 por lado por dia.
- **#403 noite** (Lou, Polk e Skouras 2019; Cliff, Cooper e Gulen 2008: o retorno dos indices concentra-se na noite): long na
  abertura da vela das 16:00, sai na abertura das 9:30 do dia seguinte; stop 0.5 ATR diario de 14 dias; seg a qui (sem fim de semana).
- **#404 silver-am** (ICT Silver Bullet 10-11h): depois de o preco varrer o minimo (maximo) do range 9:30-10:00, o 1.o FVG de 1m de
  alta (baixa) entre 10:00 e 11:00 com a vela do meio forte (corpo >= 1.5x a media de 20) arma um limite no topo (fundo) do FVG;
  entra se tocar nos 20 min seguintes; stop no fim da 1.a vela do FVG; alvo 2R; sai as 12:00. 1 por dia.
- **#405 silver-3**: igual em 3 janelas: Londres 3:00-4:00 (range 00:00-03:00, sai as 5:00), AM 10:00-11:00, PM 14:00-15:00 (range
  12:00-13:30, sai as 16:00).
- **#406 judas-londres** (ICT Judas swing / varrimento da Asia): range da Asia 20:00-24:00; entre 2:00 e 5:00, se o preco passa o
  maximo (minimo) da Asia e uma vela de 5m fecha de volta dentro -> short (long) na abertura seguinte; stop no extremo do varrimento
  + 1 tick; alvo = o outro lado da Asia (so entra se >= 1R); sai as 9:30. 1 por dia.
- **#407 ny-varre-londres**: igual com o range de Londres 2:00-5:00, janela 9:30-11:00, sai as 12:00.
Resultados lote 1 (#400-#407, 2019-2026, NQ; ES em confirmacao). Todas REPROVADAS:
- #400 orb5: 2007 trades (4.9/sem), +0.083R, t 1.42, win 24%, stop 36 pts; ES -0.055R. Bom 2021/2024/2025, 2026 -22%.
- #401 orb30: 1926, +0.013R, t 0.35, win 34%; ES +0.002R.
- #402 vwap2: 2476 (6/sem), -0.010R, t -0.67, win 58%; ES -0.071R (t -4.7).
- #403 noite: 1568 (3.8/sem), +0.035R, t 1.81, win 53%, stop 141 pts, pior ano -16.6% (2022); ES +0.003R.
- #404 silver-am: 1074, -0.081R, t -1.85, win 34%; #405 silver-3: 2421, -0.088R, t -3.02; ES tambem negativo.
- #406 judas-londres: 1217, -0.043R, t -0.71; ES -0.182R (t -3.4).
- #407 ny-varre-londres: 1027, -0.158R, t -3.21; ES -0.060R.
Leitura: no NQ os varrimentos de ranges de sessao (Asia, Londres, 9:30-10:00) NAO revertem: os modelos de reversao ICT perdem com
significancia (t ~ -3). O ORB de 5 min (a favor do movimento) e a deriva da noite sao positivos mas fracos.

Lote 2 (registado antes de correr; #408-#411 intraday, #412-#414 SMC no cont_test):
- **#408 ny-rompe-londres**: o espelho do #407 (AVISO: hipotese tirada do resultado do #407 -> inflacionada; so conta se o ES
  confirmar). Entre 9:30 e 11:00, o 1.o fecho de 5m acima do maximo (abaixo do minimo) do range de Londres 2:00-5:00 -> long (short)
  na abertura seguinte; stop no meio do range de Londres; sem alvo; sai as 16:00. 1 por dia.
- **#409 orb5-rvol** (Zarattini 2023 usam so "stocks in play"): #400 so nos dias em que o volume da 1.a vela de 5m e >= 1.5x a media
  das 1.as velas de 5m dos 14 dias anteriores.
- **#410 tom** (turn of the month; Lakonishok e Smidt 1988, McConnell e Xu 2008): long na abertura da vela das 16:00 do ultimo dia
  de negociacao do mes; sai na abertura das 16:00 do 3.o dia de negociacao do mes seguinte; stop 1 ATR diario. (~95 trades: abaixo
  dos 100 do criterio; serve para carteira.)
- **#411 noite-reg**: #403 so quando o fecho das 16:00 esta acima da media dos ultimos 200 fechos das 16:00 (regime de alta).
- **#412** = #308 (SMC 5m sponsored + stophunt + tolerancia ATR + DOL 1-3R) so contra a vela diaria de ontem.
- **#413** = #304 so contra a vela diaria de ontem.
- **#414** = #304 sem a sessao de NY (so Asia 20:00-23:00 e Londres 2:00-5:00): NY foi negativa em quase todas as variantes SMC.
Resultados lote 2 (#408-#414): todas REPROVADAS.
- #408 ny-rompe-londres: 1961, +0.029R, t 0.74; ES -0.007R. (O espelho do #407 nao e o simetrico: os dois perdem/empatam.)
- #409 orb5-rvol: 82 trades, -0.141R (filtro de volume corta quase tudo).
- #410 tom: 94 trades (0.23/sem), +0.170R, t 1.34, win 47%, pior ano -3.7%; ES +0.175R (confirma). Pequena amostra.
- #411 noite-reg: 1125 (2.75/sem), +0.060R, t 2.65, win 55%, stop 136 pts (cabe em MNQ), pior ano -4.0%, ~+8.5%/ano; ES +0.019R.
  A MELHOR da noite ate agora (perto do t 3, ES positivo, win rate e frequencia no objetivo do Antonio).
- #412 (#308 contra ontem): -0.097R, t -2.27. #413 (#304 contra ontem): -0.069R. #414 (#304 sem NY): -0.025R, t -0.54
  (Asia +0.062R/414 trades; Londres -0.093R).

Lote 3 (registado antes de correr):
- **#415 noite-reg-1.5atr**: #411 com o stop a 1.5 ATR diario em vez de 0.5 (hipotese: o stop apertado corta a deriva da noite em
  223 de 1125 trades; o risco por trade cai em R mas o stop ainda cabe em MNQ? -> medir o stop mediano).
- **#416 orb5-tend**: #400 so a favor do regime (long so com o fecho das 16:00 de ontem acima da media de 200 fechos das 16:00,
  short so abaixo). Hipotese: o ORB apanha dias de tendencia; a favor do regime de prazo maior perde menos nas falsas ruturas.
- **#417 ultima-meia-hora** (Gao, Han, Li e Zhou 2018, "Market intraday momentum"): sinal = retorno do fecho das 16:00 de ontem
  ate as 15:30 de hoje; entra a favor na abertura das 15:30, sai na abertura das 16:00; stop 0.1 ATR diario. 1 por dia.
- **#418** = #304 so na sessao da Asia (20:00-23:00). AVISO: a Asia foi escolhida por ser a sessao positiva nos resultados das
  variantes SMC -> resultado inflacionado.
- **#419 carteira noite**: #411 noite-reg + #410 tom + #321 (agente: IBS cash < 0.2 sem regime, stop 3 ATR de 1h), cada uma 1 trade
  de cada vez e 1% de risco, podem estar abertas ao mesmo tempo (max 3). Hipotese: 3 vantagens de "o NQ sobe" em momentos diferentes
  -> mais trades com vantagem positiva -> t maior. (Aviso: escolhidas por serem as melhores -> vies de selecao.)
Resultados lote 3 (#415-#419):
- #415 noite-reg-1.5atr: +0.022R/1125, t 2.67, win 57%, pior ano -1.3% mas stop mediano 408 pts (NAO cabe em MNQ). REPROVADA.
- #416 orb5-tend: +0.089R/992, t 1.15, win 25%; ES -0.023R. REPROVADA.
- #417 ultima-meia-hora: -0.057R/1960, t -2.13; ES -0.138R (t -4.5). O momentum intraday de Gao et al. nao existe no NQ 2019-26.
- #418 (#304 so Asia): +0.062R/414, t 0.84. REPROVADA.
- #419 carteira noite-reg + tom + IBS sem regime: **PASSA**: 1715 trades (4.2/sem), +0.084R, t 3.68, win 53%, +17.9%/ano em media,
  pior ano -3.8% (2026), pior mes -7.7%, pior queda -15%; ES +0.054R (t 2.4). Verificacoes (feitas depois, sem mudar nada):
  t com P&L semanal 3.29 (as trades da mesma noite nao sao independentes); SEM 2020 o t cai para 2.17; 1.a metade (2019-06/2023)
  +0.133R t 4.0, 2.a metade (06/2023-2026) +0.034R t 1.1 -> a vantagem esta a enfraquecer. A perna tom tem stop mediano 276 pts
  (nao cabe em 1 MNQ numa conta de 50 000). Vies de selecao: as 3 pernas foram escolhidas entre ~100 ideias NQ.

Lote 4 (registado antes de correr):
- **#420 carteira noite-reg + IBS sem regime** (sem a tom, para caber em MNQ). Mesmas regras de carteira (max 3 abertas).
- **#421 pre-feriado** (Ariel 1990; Kim e Park 1994: os dias antes de feriados sobem): dia pre-feriado = dia de negociacao cujo dia
  util seguinte nao tem sessao cash; long na abertura da vela das 16:00 do dia anterior ao pre-feriado, sai na abertura das 12:55 do
  pre-feriado (antes do fecho mais cedo); stop 1 ATR diario.
- **#422 carteira noite-reg + IBS sem regime + orb5-tend** (junta uma vantagem intraday da manha, horas diferentes das outras duas).
- **#423** = #304 (SMC 5m sponsored + stophunt) so a favor do regime de prazo maior: long so com o fecho das 16:00 de ontem acima da
  media de 200 fechos das 16:00; short so abaixo. Hipotese: o NQ tem deriva de alta; SMC contra o regime e o que perde.
Resultados lote 4 (#420-#423):
- #420 carteira noite-reg + IBS sem regime: **PASSA**: 1621 trades (3.9/sem), +0.079R, t 3.43, win 54%, +15.9%/ano, pior ano -5.5%
  (2026), pior mes -7.6%, pior queda -18.6%; ES +0.047R (t 2.1). Stops medianos 136 e 199 pts (cabem em 1 MNQ).
- #421 pre-feriado: so 22 trades (os futuros negoceiam em muitos feriados; a deteccao apanha poucos). REPROVADA.
- #422 carteira + orb5-tend: +0.083R/2613, t 2.53, win 43%; ES +0.022R. REPROVADA (o ORB baixa o t e a win rate).
- #423 (#304 SMC a favor do regime de 200 fechos das 16:00): 562 trades (1.4/sem), +0.087R, t 1.47, win 43%, 6 de 8 anos positivos
  (2022 -13.5%); longs +0.122R/464, shorts -0.083R/98. REPROVADA mas e o melhor SMC por R/trade com mais de 500 trades.

Lote 5 (registado antes de correr): o filtro de regime em TODAS as familias SMC (pergunta: ajuda sempre ou foi sorte no #304?).
Regime = fecho das 16:00 de ontem acima/abaixo da media dos ultimos 200 fechos das 16:00; long so acima, short so abaixo.
- **#424** = #308 (5m sponsored + stophunt + tolerancia ATR) + regime.
- **#425** = #285 (o da demo: gaps 15m+, estrutura, alvo 3-8R, BE) + regime.
- **#426** = #293 (bias 1h, qualquer gap 15m+, DOL liquidez/gaps, IFVG 1m) + regime.
- **#427** = #298 (SL protegido: CHoCH de 5m, DOL 1-3R) + regime.
Verificacao #420 (sem mudar regras): custos x2 -> +0.070R t 3.07 (+14.3%/ano); custos x3 -> t 2.72. t semanal 3.28; sem 2020 t 2.18; 1.a metade +0.126R (t 3.9), 2.a metade +0.031R (t 0.9).
Resultados lote 5 (#424-#427, SMC + regime): #424 +0.030R/899 t 0.66 (era -0.023R sem regime); #425 -0.017R/429 (o #285 dava
+0.030R: piorou); #426 -0.035R/700 (era -0.054R); #427 +0.060R/138 t 0.56 (era -0.044R). Todas REPROVADAS. O regime ajuda em 3 de 4
mas pouco: nao e a peca que falta no SMC.

Lote 6 (registado antes de correr):
- **#428 carteira #420 + #423** (noite-reg + IBS sem regime + SMC #304 a favor do regime): o SMC e intraday (Asia/Londres/NY) e as
  outras duas sao de fecho das 16:00 -> horas diferentes. Max 3 abertas.
- **#429** = #423 so longs (o NQ tem deriva de alta e os shorts do #423 foram negativos -> AVISO: escolhido depois de ver o #423).
- **#430 carteira #420 + #424** (SMC #308 a favor do regime, mais trades: 2.2/sem).
Resultados lote 6 (#428-#430):
- #428 carteira noite-reg + IBS sem regime + SMC #423: **PASSA**: 2183 trades (5.3/sem), +0.081R, t 3.55, win 51%, +22.0%/ano,
  pior ano -8.2% (2022), pior mes -10.5%, pior queda -23.3%; ES +0.007R (t 0.3: confirma por pouco). Verificacoes: t semanal 3.33,
  sem 2020 t 2.56, 1.a metade +0.098R (t 2.9), 2.a metade +0.064R (t 1.8: mais equilibrada que a #420), custos x2 -> +0.053R t 2.31
  (o SMC tem stops de ~15 pts e sofre mais com custos), ate 3 trades abertas ao mesmo tempo (3% de risco).
- #429 (#423 so longs): +0.122R/464, t 1.89, win 45%, so 2022 negativo (-6.2%). REPROVADA (t < 3). AVISO: escolhida depois do #423.
- #430 carteira #420 + SMC #424: +0.061R/2520, t 2.79, pior ano -15.8%; ES -0.013R. REPROVADA.

Lote 7 (registado antes de correr):
- **#431** = #428 com o SMC so longs (#429) em vez do #423. AVISO: duas escolhas feitas depois de ver resultados.
- **#432 terca-da-viragem** (Connors, "Turnaround Tuesday"): se o fecho das 16:00 de segunda ficou abaixo do fecho das 16:00 do dia
  de negociacao anterior -> long na abertura da vela das 16:00 de segunda; sai na abertura das 16:00 de terca; stop 0.5 ATR diario.
Resultados lote 7 (#431-#432):
- #431 carteira noite-reg + IBS sem regime + SMC so longs a favor do regime (#429): **PASSA**: 2085 trades (5.1/sem), +0.088R,
  t 3.86, win 52%, +23.0%/ano, pior ano -0.8% (2022), pior mes -9.8%, pior queda -19.4%, 66% dos meses positivos; ES +0.011R.
  Verificacoes: t semanal 3.65, sem 2020 t 2.88, 1.a metade +0.109R (t 3.3), 2.a metade +0.068R (t 1.9), custos x2 -> +0.062R
  t 2.71 (+16%/ano). AVISO FORTE: a perna SMC (so longs, a favor do regime) foi escolhida depois de ver #304/#423 -> o resultado
  esta inflacionado; a #420 (sem SMC) e a versao mais limpa.
- #432 terca-da-viragem: +0.051R/137, t 0.50; ES +0.145R. REPROVADA.

Resumo da noite (chat, #400-#432, 33 testes): sozinhas, nenhuma ideia nova passa. As vantagens reais do NQ 2019-2026 sao todas de
"o NQ sobe": deriva da noite (com regime), comprar quedas nos fechos das 16:00 (agente #321), turn of the month. Juntas em carteira
(horas diferentes, 1% cada, ate 3 abertas) passam o criterio: #420 (limpa: t 3.43, +16%/ano), #428 (+SMC: t 3.55, +22%/ano),
#431 (+SMC so longs: t 3.86, +23%/ano, inflacionada). Os modelos de reversao ICT (Silver Bullet, Judas, varrimentos de sessao)
perdem no NQ com significancia. A vantagem enfraquece desde meados de 2023 (2.a metade t 0.9-1.9). Ja ha ~140 ideias NQ testadas:
mais testes = mais desconfianca; so a demo ao vivo prova. Proximo passo: #420 (ou #428) em demo ao lado da C22/#285, com o OK do Antonio.

## 2026-12-05 agente NQ - sessao agendada (00h; continua a pesquisa de sexta; 4 ideias; registadas ANTES de correr; futuros reais 2019-2026, custos MNQ)
Contexto: ~145 ideias NQ (agente #310-#329, chat #400-#432). Sozinhas nada passa; as vantagens que existem sao de "o NQ sobe" (noite com
regime #411 t 2.65, IBS baixo nas 16:00 #321 t 2.23, turn of the month). Esta sessao: 2 ideias que testam ONDE a deriva da noite vive
(volatilidade baixa; fim de semana) e 2 de rutura intraday a favor do regime (familia diferente das quedas). Motor swing (nq_lab), entrada
na abertura da vela seguinte ao sinal, so long, regime16 = ultimo fecho das 16:00 acima da media dos ultimos 200 fechos das 16:00.
Criterio fixo: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0. Parametros fixos, sem grelhas. Numeros #330-#333.
- **#330 nq-noite-lowvol-1h** (1h): hipotese = carteiras geridas pela volatilidade (Moreira e Muir 2017): o premio por unidade de risco e
  maior quando a volatilidade recente esta baixa; a deriva da noite (Lou/Polk/Skouras 2019) deve ser mais limpa em mercado calmo.
  Entrada: no fecho da vela que acaba as 16:00 de segunda a quinta, regime16 e desvio padrao dos ultimos 20 retornos fecho-a-fecho das
  16:00 < mediana desse desvio nos ultimos 250 fechos das 16:00 -> long na abertura das 16:00. Saida: fecho da vela das 08:00 NY (09:00);
  stop 3 ATR de 1h; sem alvo.
- **#331 nq-fimdesemana-1h** (1h): hipotese = premio por segurar risco quando o mercado esta fechado (a deriva da noite estende-se ao fim de
  semana? a literatura do "weekend effect", French 1980, e negativa mas antiga; teste honesto). Entrada: fecho da vela que acaba as 16:00
  de sexta (ou do ultimo dia da semana com cash), regime16 -> long. Saida: fecho da vela das 08:00 NY do dia de negociacao seguinte;
  stop 3 ATR de 1h; sem alvo.
- **#332 nq-inside-break-15m** (15m; Crabel 1990, dias de contracao precedem expansao): ontem foi um dia interior na sessao cash (maximo
  cash de ontem < maximo cash de anteontem e minimo de ontem > minimo de anteontem). Hoje, no fecho de uma vela de 15m entre as velas das
  09:45 e 15:30 (inicio), fecho > maximo cash de ontem e regime16 -> long (1 por dia). Saida: fecho da vela que acaba as 16:00; stop 3 ATR
  de 15m; sem alvo.
- **#333 nq-gapup-go-15m** (15m; informacao overnight + impulso da abertura, Zarattini/Barbon/Aziz 2023): abertura das 09:30 >= 0.3% acima
  do fecho das 16:00 anterior, a 1.a vela de 15m fecha acima da sua abertura e regime16 -> long no fecho dessa vela. Saida: fecho da vela
  que acaba as 16:00; stop 3 ATR de 15m; sem alvo. (Complemento das #312/#328, que eram gaps para baixo.)
Resultados (2019-2026, futuros MNQ): #330 +0.013R/634, t 0.58, win 53%, ES -0.020R (a volatilidade baixa nao melhora a noite); #331 fim de
semana +0.036R/330, t 1.13, win 58%, ES +0.006R; #332 dia interior -0.153R/160, t -1.77; #333 gap up +0.066R/407, t 1.11, win 48%, 2024
+19.8% faz quase tudo, ES -0.045R. Todas REPROVADAS (t < 3). Stops medianos 87-183 pts (cabem em MNQ).

## 2026-12-05 00:30 (chat) lote 8 - #433-#439 (o Antonio pediu testes sem parar ate as 5; agentes extra as :33 usam #500-#599,
os das :03 #326-#399). Registado antes de correr. Regime = fecho das 16:00 acima da media dos ultimos 200 fechos das 16:00.
- **#433 noite-sexta-reg**: a deriva do fim de semana: long na abertura das 16:00 de sexta (regime ligado), sai na abertura das 9:30
  de segunda; stop 0.5 ATR diario. Hipotese: a #411 exclui sextas; se a deriva da noite e premio de risco por segurar o mercado
  fechado, o fim de semana (mais tempo fechado) tambem paga (French 1980 dizia o contrario: medir).
- **#434 noite-18h-reg**: #411 mas entra na reabertura das 18:00 (so a sessao Globex, sem a hora 16:00-17:00).
- **#435 dia-reg** (controlo): long 9:30 -> 16:00 com regime, stop 0.5 ATR. Esperado ~0 (a literatura diz que o retorno do dia e ~0).
- **#436 tom-curto**: #410 com stop 0.5 ATR diario (para caber em 1 MNQ).
- **#437 gap-baixo-reg**: abertura das 9:30 pelo menos 0.25 ATR diario abaixo do fecho das 16:00 de ontem, com regime -> long na
  abertura das 9:30, sai as 16:00, stop 0.5 ATR. Hipotese: sobre-reacao da noite revertida na sessao cash em tendencia de alta.
- **#438 carteira #420 + tom-curto**; **#439 carteira #420 + noite-sexta-reg**.
Resultados lote 8 (#433-#439): #433 noite-sexta-reg +0.031R/276 t 0.67; #434 noite-18h-reg +0.031R/1117 t 1.48 (ES 0.000: a hora
16:00-18:00 tem metade da deriva); #435 dia-reg (controlo) +0.034R/1404 t 1.35, ES -0.003; #436 tom-curto +0.312R/94 t 1.53
(stop 138 pts: cabe em MNQ); #437 gap-baixo-reg +0.066R/281 t 1.10, ES -0.043. Todas REPROVADAS sozinhas.
Carteiras: #438 (#420 + tom-curto) **PASSA**: 1715 trades, +0.091R, t 3.75, win 53%, +19.6%/ano, pior ano -0.6%, ES +0.054R (t 2.2),
todos os stops cabem em MNQ. #439 (#420 + fim de semana) PASSA: +0.072R t 3.46, mas pior ano -12.1% (pior que a #420).
2026-12-05 00:30: a #431 entrou na demo #D5 (pedido do Antonio). Nesse momento o NQ estava ~2.5% abaixo da media dos 200 fechos das
16:00: as pernas noite e SMC (precisam de regime de alta) ficam paradas; so a perna IBS pode entrar.

## 2026-12-05 00:40 agente EXTRA NQ (faixa #500-#599; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo: pernas NOVAS para a carteira #420 (noite-reg 16:00->9:30 + IBS nas 16:00) em horas DIFERENTES (sessao cash 9:30-16:00) e,
duas delas, no regime de BAIXA (quando a #420/#431 fica parada, como agora: NQ abaixo da media dos 200 fechos das 16:00).
Motor sr/intraday.py (stops ao preco). Regime = fecho das 16:00 de ONTEM acima/abaixo da media dos ultimos 200 fechos das 16:00.
ATR = ATR diario de 14 dias ja fechados. Parametros fixos, sem grelhas. Criterio: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0.
- **#500 manha-queda-reg** (procura de liquidez na abertura, Heston/Korajczyk/Sadka 2010; comprar quedas em tendencia de alta):
  regime de alta; se o fecho da vela das 9:59 ficar pelo menos 0.25 ATR abaixo da abertura das 9:30 -> long na abertura das 10:00;
  stop = minimo 9:30-10:00 - 0.05 ATR; sem alvo; sai na abertura das 16:00. 1 por dia.
- **#501 dia-baixa-short** (Kelly e Clark 2011 / Cliff, Cooper e Gulen 2008: o retorno da sessao do dia e ~0 ou negativo; com a
  tendencia de prazo maior para baixo - momento de serie temporal - deve ser negativo): regime de BAIXA -> short na abertura das 9:30,
  sai na abertura das 16:00; stop 0.5 ATR. Espelho do controlo #435 (dia-reg, +0.034R em alta) para o regime em que a #420 nao opera.
- **#502 gap-cima-short** (Branch e Ma 2012: correlacao negativa entre o retorno da noite e o do dia seguinte; o gap de alta e
  corrigido na sessao cash): qualquer regime; abertura das 9:30 pelo menos 0.25 ATR ACIMA do fecho das 16:00 de ontem -> short na
  abertura das 9:30, sai na abertura das 16:00; stop 0.5 ATR. (Complemento do #437 gap-baixo-reg, que era long.)
- **#503 carteira #420 + #500 + #501 + #502** (mix_lab, 1% cada, max 3 abertas; fontes intra:noite-reg, swing:nq-ibs-cash-allreg-1h,
  intra:manha-queda-reg, intra:dia-baixa-short, intra:gap-cima-short). Fixada antes de ver as pernas. Se passar: robustez (t semanal,
  sem 2020, metades, custos x2).
## 2026-12-05 00:40 (chat) lote 9 - #440-#444 (o NQ esta agora ABAIXO da media de 200 fechos das 16:00: faltam pernas para esse regime).
Registado antes de correr. Regime de baixa = fecho das 16:00 de ontem abaixo da media dos ultimos 200 fechos das 16:00.
- **#440 dia-bear-short**: short na abertura das 9:30 em regime de baixa, sai na abertura das 16:00, stop 0.5 ATR diario. Hipotese:
  em mercado de baixa as vendas acontecem na sessao cash (quem tem de reduzir risco vende com liquidez) e a noite e onde sobe.
- **#441 noite-bear-short**: em regime de baixa, depois de um dia que SUBIU (fecho das 16:00 acima do de ontem), short na abertura das
  16:00, sai na abertura das 9:30; stop 0.5 ATR. Hipotese: ressaltos de um dia em tendencia de baixa falham (reversao de curto prazo).
- **#442** = #429 (SMC so longs a favor do regime) + tolerancia do gap de 2% ATR (#308): mais trades na mesma regra.
- **#443 carteira #438 + SMC #429** (= #431 + tom-curto).
- **#444 carteira #438 + dia-bear-short** (uma perna para o regime de baixa; so entra se #440 for positivo no NQ e no ES - se nao,
  corre na mesma e fica registado).
Resultados #500-#503 (2019-2026, futuros MNQ; ES confirmacao). Todas REPROVADAS:
- #500 manha-queda-reg: -0.383R/189, t -2.88, win 15%, stop 31 pts; ES -0.010R. 160 de 189 batem no stop: a queda da abertura continua.
- #501 dia-baixa-short: -0.003R/370 (0.9/sem), t -0.07, win 45%, stop 200 pts; ES -0.006R. A sessao cash e ~0 tambem em baixa.
- #502 gap-cima-short: +0.037R/546 (1.3/sem), t 0.81, win 43%, stop 137 pts; ES -0.016R.
- #503 carteira #420 + #500/#501/#502: +0.027R/2726, t 1.34, pior ano -33.9% (2024). Pernas sem vantagem estragam a #420.
Leitura: a sessao cash do NQ (9:30-16:00) continua sem vantagem mecanica simples, em alta e em baixa; a deriva e da noite.
Resultados lote 9: #440 dia-bear-short -0.003R/370 t -0.07 (REPROVADA); #441 noite-bear-short +0.082R/132 t 1.29, win 56%, ES +0.049R
(REPROVADA, pequena); #442 (#429 + tolerancia) +0.070R/738 t 1.38 (REPROVADA; o #429 dava +0.122R/464); #443 carteira #438 + SMC
#429: **PASSA** 2174 trades (5.3/sem), +0.099R, t 4.20, win 51%, +26.9%/ano, TODOS os anos positivos (pior +2.4%), ES +0.021R
(t 0.9) - herda a inflacao da perna SMC; #444 carteira #438 + dia-bear-short: PASSA +0.075R t 3.38, pior ano -1.9% (a perna de baixa
nao acrescenta nada: so baixa o R por trade).

Lote 10 (registado antes de correr):
- **#445 noite-bear-dip**: regime de baixa (fecho das 16:00 de hoje abaixo da media de 200) e dia que DESCEU (fecho das 16:00 abaixo
  do de ontem) -> long na abertura das 16:00, sai as 9:30, stop 0.5 ATR, seg-qui. Hipotese: em mercado de baixa a reversao de curto
  prazo e maior (Nagel 2012) e a noite continua a ser onde o NQ sobe.
- **#446 orb5-long-reg**: #400 so longs e so em regime de alta (AVISO: escolhido depois de ver os longs do #416 a +0.123R).
- **#447 carteira noite-reg + IBS com saida no 1.o fecho com lucro (#322) + tom-curto**: a #438 com a perna IBS que tem win rate
  maior (objetivo do Antonio: win rate alto).
- **#448** = #438 com no maximo 2 trades abertas (2% de risco total em vez de 3%).
- **#449 carteira #438 + noite-bear-dip** (cobre o regime de baixa).
Resultados lote 10: #445 noite-bear-dip -0.032R/163 (REPROVADA: em baixa a noite nao paga); #446 orb5-long-reg +0.123R/709 t 1.37, ES
+0.003R (REPROVADA); #447 carteira com IBS-fpc: PASSA +0.089R t 3.68 win 53.4%, +18.9%/ano, pior ano -2.5%, ES t 2.2 (igual a #438);
#448 (#438 com max 2 abertas): PASSA +0.087R t 3.58, +18.5%/ano, pior ano -3.9% (limitar a 2% de risco quase nao muda nada);
#449 #438 + noite-bear-dip: PASSA t 3.54 (a perna nova nao ajuda).

Lote 11 - ROBUSTEZ da #438 (registado antes; NAO serve para escolher parametros: se mudar muito, a #438 e fragil):
- **#450 noite-reg100**: #411 com a media de 100 fechos das 16:00 em vez de 200.
- **#451 noite-reg50**: idem com 50.
- **#452 carteira #438 com noite-reg100**; **#453 carteira #438 com noite-reg50**.
Resultados lote 11 (robustez): #450 noite-reg100 +0.061R/1100 t 2.72; #451 noite-reg50 +0.050R/1035 t 2.19; #452 (#438 com media 100)
PASSA t 3.79, +19.6%/ano, pior ano -0.3%; #453 (#438 com media 50) PASSA t 3.47, pior ano -5.3%. A #438 NAO depende da escolha da
media (50/100/200 dao t 3.5-3.8). Verificacoes da #438: t semanal 3.29; custos x2 -> +0.083R t 3.41 (todas as pernas tem stops de
~140-200 pts: os custos pesam pouco); sem 2020 t 2.13; 1.a metade +0.154R (t 4.0), 2.a metade (2023-2026) +0.029R (t 0.7);
65% dos meses positivos, pior mes -8.6%; por ano 2019 +17, 2020 +67, 2021 +17, 2022 +9, 2023 +35, 2024 +0.5, 2025 +12, 2026 -0.6.
Leitura honesta: a #438 e a carteira mais limpa da noite (nenhuma escolha depois de ver resultados alem de juntar as pernas que ja
existiam), mas a vantagem de 2023-2026 e quase nula. So a demo ao vivo diz se ainda existe.
2026-12-05 00:45: a #438 entrou na demo #D5 (pedido do Antonio). Partilha as pernas noite e IBS com a #431 (nomes "#431/#438 ..."); so
acrescenta "#438 virada do mes". AVISO: em nov-dez 2026 o ATR diario do NQ esta em ~966 pts (dias de 1000-1600 pts): os stops de
0.5 ATR (noite, virada do mes) dao ~480-500 pts e NAO cabem em 1 MNQ numa conta de 50 000 a 1% (precisam de stop <= 250 pts).

## 2026-12-05 01:05 agente NQ - sessao agendada (01h; faixa #326-#399; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo: 2 pernas NOVAS para a carteira #420 (noite-reg 16:00->9:30 + IBS nas 16:00) em horas DIFERENTES (sessao cash) e com
fundamento de calendario/fluxo, nao de "o NQ sobe". Motor sr/intraday.py (stops ao preco). ATR = ATR diario de 14 dias ja fechados.
Parametros fixos (stop 0.5 ATR = o mesmo das outras pernas do chat), sem grelhas. Criterio: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0.
- **#334 fomc-manha** (Lucca e Moench 2015, "The Pre-FOMC Announcement Drift": as acoes sobem nas horas antes do comunicado
  programado do FOMC, sobretudo na manha do proprio dia): em qualquer regime, no dia do comunicado programado (lista FOMC_DATES de
  sr/swing_ideas.py, publicada com meses de antecedencia) long na abertura das 9:30, sai na abertura das 13:59 (antes das 14:00);
  stop 0.5 ATR. ~8 por ano (~63 trades): sozinha nao chega aos 100 trades; vale como perna. O #40 (2026-11-18, CFD, 14:00 da vespera
  -> 14:00) fica diferente: aqui so a sessao cash do dia, para nao sobrepor a noite.
- **#335 segunda-short** (French 1980; Abraham e Ikenberry 1994, "The individual investor and the weekend effect": as segundas sao
  negativas sobretudo depois de uma sexta negativa, por vendas de investidores individuais na segunda): em qualquer regime, se o fecho
  das 16:00 da sexta ficou abaixo do fecho das 16:00 de quinta -> short na abertura das 9:30 de segunda, sai na abertura das 16:00;
  stop 0.5 ATR. Hora diferente da noite e sinal contrario (short): pouco correlacionada com a #420.
- **#336 carteira #420 + #334 + #335** (mix_lab, 1% cada, max 3 abertas; fontes intra:noite-reg, swing:nq-ibs-cash-allreg-1h,
  intra:fomc-manha, intra:segunda-short). Fixada antes de ver as pernas.
- **#337 carteira #438 + #334 + #335** (#438 = #420 + tom-curto; a carteira da demo). Fixada antes de ver as pernas.
Se uma carteira passar: robustez (t com P&L semanal, sem 2020, 1.a vs 2.a metade, custos x2).
Resultados #334-#337 (2019-2026, futuros MNQ; ES confirmacao). Todas REPROVADAS:
- #334 fomc-manha: -0.066R/62, t -0.98, win 47%, stop 139 pts; ES -0.136R (t -2.14).
- #335 segunda-short: -0.191R/160 (0.4/sem), t -2.58, win 35%, stop 144 pts; ES -0.196R (t -2.64). Efeito INVERTIDO (a segunda sobe
  depois de sexta negativa). Virar o sinal agora seria escolher depois de ver: se alguem o testar, tem de levar esse aviso.
- #336 carteira #420 + #334 + #335: +0.050R/1843, t 2.36, pior ano -3.5%; #337 carteira #438 + #334 + #335: +0.063R/1937, t 2.79,
  pior ano -0.2%. As pernas sem vantagem so diluem a #420/#438.

## 2026-12-05 01:30 agente EXTRA NQ (faixa #600-#699; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo: afinar a #438 (intra:noite-reg + swing:nq-ibs-cash-allreg-1h + intra:tom-curto) para os stops CABEREM em 1 MNQ (fraqueza b)
e dar-lhe uma perna para o regime de baixa (fraqueza c). Medido antes de correr (so stops, sem resultados): % de trades com stop > 250
pts: noite-reg 9%, tom-curto 7%, IBS 31%; stop mediano em 2026: noite 248, tom 242, IBS 342 pts (o IBS ja nao cabe em 2025-26).
TETO = o maior stop que cabe em 1 micro a 1% de 50 000 USD: NQ 250 pts (MNQ 2 USD/pt), ES 100 pts (MES 5 USD/pt). Nao e um
parametro escolhido: e a regra da conta. Mecanica nova no mix_lab: sufixo "^teto" = stop = min(stop normal, TETO) (o risco de 1R passa
a ser o stop com teto; nas pernas intraday o stop fica ao preco, no IBS via run_positions(max_risk)); sufixo "^salta" = a trade com
stop normal > TETO nao e feita (o risco e conhecido na entrada: sem lookahead).
- **#600 carteira #438 com teto** (todas as pernas ^teto, max 3). Hipotese: a deriva da noite / IBS / virada do mes sao premios
  pequenos e frequentes; com volatilidade alta o stop apertado vai ser tocado mais vezes (pior win rate), mas como so 7-31% das trades
  sao afetadas a vantagem deve sobreviver. Mede quanto custa caber em MNQ.
- **#601 carteira #438 a saltar** (todas as pernas ^salta, max 3). Hipotese alternativa: em volatilidade muito alta (stop > 250) nao se
  opera (Moreira e Muir 2017: menos exposicao quando a volatilidade e alta melhora o retorno por unidade de risco). Perde trades.
- **#602 noite-bear-tend20** (perna para o regime de BAIXA; Moskowitz, Ooi e Pedersen 2012: momento de serie temporal tambem a 1 mes):
  regime de baixa (fecho das 16:00 abaixo da media dos 200 fechos das 16:00) MAS fecho das 16:00 acima da media dos ultimos 20 fechos
  das 16:00 (recuperacao de curto prazo) -> long na abertura das 16:00 (seg-qui), sai na abertura das 9:30; stop 0.5 ATR diario com
  teto (250 NQ / 100 ES). Complementa a noite-reg (que so opera acima da media de 200). Nota: #445 (baixa + dia que desceu) deu
  -0.032R: aqui a condicao e o contrario (tendencia curta a subir), escolhida pelo fundamento de momento, nao pelo #445.
- **#603 carteira #600 + #602** (fixada antes de ver as pernas).
Se uma carteira passar: robustez (t com P&L semanal, sem 2020, 1.a vs 2.a metade, custos x2, stop mediano por perna).
Resultados #600-#603 (2019-2026, futuros MNQ; ES confirmacao com teto de 100 pts = 1 MES):
- #600 carteira #438 com teto: **PASSA** 1747 trades (4.25/sem), +0.103R, t 3.90, win 51.6%, +22.5%/ano, pior ano +1.4% (2024), pior
  mes -9.2%, queda -23%; ES +0.058R (t 2.3). Stops: maximo 250 pts em todas as pernas (cabem SEMPRE em 1 MNQ); medianos noite 136,
  IBS 204, tom 138; no teto: noite 9%, IBS 35%, tom 7% (293 trades no teto: +0.183R, t 2.1). Robustez (contra a #438): t semanal 3.48
  (3.29), sem 2020 t 2.58 (2.13), 1.a metade +0.159R t 4.35, 2.a metade (07/2023-2026) +0.047R t 1.24 (+0.029R t 0.7), custos x2
  +0.095R t 3.59 (3.41). Por ano: 2019 +17, 2020 +70, 2021 +19, 2022 +8, 2023 +35, 2024 +1, 2025 +23, 2026 +6.
  Leitura: o teto e a regra da conta (nao foi afinado) e melhora tudo um pouco; a parte que melhora vem das trades de volatilidade alta
  (2025-26), onde o teto equivale a arriscar 1% com um stop mais curto que 0.5 ATR. A 2.a metade continua fraca (t 1.2).
- #601 carteira #438 a saltar stops > 250: PASSA mas pior: 1454 trades, +0.097R, t 3.64, +17.6%/ano, pior ano -3.9%; t semanal 3.16,
  sem 2020 2.25, 2.a metade t 1.25, custos x2 t 3.29. Saltar os dias volateis perde trades boas.
- #602 noite-bear-tend20: REPROVADA -0.060R/97, t -0.80, win 43%; ES +0.055R. A noite em baixa nao paga (como #441/#445).
- #603 carteira #600 + #602: PASSA t 3.73, +21.8%/ano (a perna de baixa so dilui a #600).

## 2026-12-05 01:45 agente EXTRA NQ (faixa #500-#599; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo: pernas NOVAS para a #600 (= #438 com teto de 250 pts: noite-reg + IBS das 16:00 + virada do mes) em horas DIFERENTES da
noite 16:00->9:30 e do fecho das 16:00, ou seja SO a sessao cash 9:30->16:00, com fundamento de calendario/fluxo (o "o NQ sobe na
sessao cash" ja falhou: #435/#440/#500-#502). Motor sr/intraday.py; ATR diario de 14 dias fechados; stop 0.5 ATR (o mesmo das outras
pernas); nas carteiras todas as pernas levam ^teto (stop <= 250 pts NQ / 100 pts ES). Parametros fixos, sem grelhas.
Criterio: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0.
- **#504 opex-dia** (Stivers e Sun 2013, "Are there abnormal returns around monthly option expiration?": as acoes grandes sobem na
  semana da expiracao mensal de opcoes - cobertura delta dos market makers / desfazer de hedges): em qualquer regime, em cada dia
  (seg-sex) da semana que contem a 3.a sexta-feira do mes -> long na abertura das 9:30, sai na abertura das 16:00; stop 0.5 ATR.
  ~5 dias x 12 meses x 8 anos = ~470 trades.
- **#505 dia-dip-reg** (reversao de curto prazo dos fornecedores de liquidez, Nagel 2012; comprar quedas fortes em tendencia de alta,
  a mesma vantagem da C22 mas so na sessao cash do dia SEGUINTE, que a noite-reg nao cobre): regime de alta (fecho das 16:00 de ONTEM
  acima da media dos 200 fechos das 16:00) e fecho das 16:00 de ontem pelo menos 1.0 ATR abaixo do fecho das 16:00 de anteontem ->
  long na abertura das 9:30, sai na abertura das 16:00; stop 0.5 ATR.
- **#506 nfp-dia** (Savor e Wilson 2013: os dias de anuncios macro programados - emprego, CPI, FOMC - pagam premio de risco): na
  sexta-feira do relatorio de emprego (regra da BLS conhecida com antecedencia: 3.a sexta depois do sabado que fecha a semana que
  contem o dia 12; se nao houver sessao nesse dia, salta) -> long na abertura das 9:30, sai na abertura das 16:00; stop 0.5 ATR.
  ~95 trades (sozinha fica abaixo de 100: vale como perna). Aviso: o #334 fomc-manha (mesma familia) deu -0.066R.
- **#507 carteira #600 + #504 + #505 + #506** (mix_lab, max 3; fontes intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto,
  intra:tom-curto^teto, intra:opex-dia^teto, intra:dia-dip-reg^teto, intra:nfp-dia^teto). Fixada antes de ver as pernas.
Se a carteira passar: robustez (t com P&L semanal, sem 2020, 1.a vs 2.a metade, custos x2).
Resultados #504-#507 (2019-2026, futuros MNQ; ES confirmacao):
- #504 opex-dia: REPROVADA -0.024R/457 (1.1/sem), t -0.55, win 49%, stop 140 pts; ES -0.049R. A semana da expiracao nao paga na sessao cash.
- #505 dia-dip-reg: REPROVADA +0.058R/83 (0.2/sem), t 0.51, win 51%, stop 135 pts; ES +0.122R. Positiva nos dois, rara, sem prova.
- #506 nfp-dia: REPROVADA +0.112R/87 (0.2/sem), t 1.04, win 48%, stop 141 pts; ES +0.088R. Positiva nos dois, ~11/ano, sem prova.
- #507 carteira #600 + #504/#505/#506 (teto): PASSA mas PIOR que a #600: 2373 trades (5.8/sem), +0.077R, t 3.50, win 50.8%, +22.7%/ano,
  pior ano -6.0% (2024), pior mes -13.1%, queda -32%; ES +0.040R (t 1.9). Robustez: t semanal 2.94, sem 2020 t 2.14, 1.a metade
  +0.123R t 4.06, 2.a metade +0.031R t 0.97, custos x2 t 3.11. As pernas da sessao cash so diluem. Fica a #600.
Leitura: mais 3 tentativas de calendario/fluxo na sessao cash 9:30-16:00 sem vantagem (somam-se a #334/#335/#435/#440/#500-#502).
A sessao cash do NQ nao e onde esta a deriva; pernas novas para a #600 devem vir de outra fonte (ex.: SMC #429, que ja passou em #443).

## 2026-12-05 02:00 (chat) lote 12 - #454-#459: CARTEIRA INTRADAY PARA A LUCID (tudo fecha antes das 16:00 NY; a Lucid nao deixa
segurar posicoes depois das 16:45). Registado antes de correr. Regime = fecho das 16:00 de ONTEM acima da media de 200 fechos das 16:00.
- **#454 abertura-queda-reg**: regime de alta; se o fecho das 9:59 ficou pelo menos 0.25 ATR diario abaixo da abertura das 9:30 -> long
  na abertura das 10:00, stop 0.25 ATR, sai as 15:55. Hipotese (Nagel 2012; reversao intraday de quem da liquidez): em tendencia de
  alta, vendas fortes na abertura sao absorvidas durante o dia.
- **#455 rompe-globex-reg**: regime de alta; 1.o fecho de 5m entre 9:30 e 11:00 acima do maximo da sessao Globex (18:00-9:30) -> long
  na abertura seguinte; stop no minimo desde as 9:30 - 1 tick (salta se o stop for > 0.4 ATR); sai as 15:55. Hipotese (Dalton,
  inventario da noite): quebrar o maximo da noite em tendencia de alta mostra procura real da sessao cash.
- **#456 ultima-hora-reg**: regime de alta; long na abertura das 15:00, sai as 15:55, stop 0.15 ATR. Hipotese (Heston, Korajczyk e
  Sadka 2010: os retornos intraday repetem-se nas mesmas meias horas; fecho com compras de fundos e rebalanceamento).
- **#457 carteira intraday Lucid**: SMC #429 + orb5-long-reg (#446) + #454 + #455 + #456 (max 3 abertas, 1% cada).
- **#458** = #457 sem o SMC (so regras mecanicas, sem a perna escolhida depois de ver resultados).
- **#459** = #457 com o regime tambem nas pernas de alta todas (ja estao) e SEM a perna #456 se ela for negativa? NAO: fixo antes ->
  #459 = #457 com no maximo 2 abertas (2% de risco total, como uma conta de avaliacao pede).
Resultados lote 12 (#454-#459): #454 abertura-queda-reg -0.250R/190 t -2.67 (igual ao #500 do agente: comprar a queda da abertura em alta
PERDE); #455 rompe-globex-reg **+0.229R/471, t 2.84**, win 41%, 1.15/sem, stop 58 pts (cabe em MNQ), pior ano -5.1%, ES +0.101R
(t 1.3) - a melhor ideia intraday ate agora, quase passa; #456 ultima-hora-reg -0.076R/1404 t -2.98, ES -0.148R (t -5.5): a ultima
hora NAO sobe. Carteiras intraday: #457 +0.030R t 1.09, #458 (sem SMC) +0.015R, #459 (max 2) +0.030R: REPROVADAS (as pernas
negativas #454/#456 matam a carteira; foram fixadas antes, por isso fica registado assim).
Nota: corrigido um choque de nomes em sr/intra_ideas.py (_reg_ontem do agente vs o meu -> o meu passou a _reg_ontem_set); os
resultados acima usaram a versao certa.

## 2026-12-05 02:05 (chat) lote 13 - #460-#464: em torno do #455 (rompe o maximo da noite) para a carteira intraday da Lucid.
Registado antes de correr. AVISO: a familia foi escolhida depois de ver o #455 -> resultados inflacionados.
- **#460 rompe-globex-2lados**: #455 + o espelho: em regime de BAIXA, 1.o fecho de 5m (9:30-11:00) abaixo do minimo Globex -> short,
  stop no maximo desde as 9:30 + 1 tick (salta se > 0.4 ATR), sai as 15:55. Hipotese: o inventario da noite funciona nos dois sentidos.
- **#461 rompe-globex-sem-regime**: #455 sem o filtro de regime (long sempre). Mede quanto vale o regime.
- **#462 rompe-pdh-reg**: regime de alta; 1.o fecho de 5m (9:30-11:00) acima do maximo da sessao cash de ontem (PDH) -> long, stop no
  minimo desde as 9:30 - 1 tick (salta se > 0.4 ATR), sai as 15:55. Hipotese: rutura do maximo de ontem em tendencia = continuacao.
- **#463 carteira intraday v2**: SMC #429 + orb5-long-reg + #455 + #462 (so pernas com hipotese de continuacao; max 3).
- **#464** = #463 sem o SMC.
Resultados lote 13 (#460-#464): #460 rompe-globex-2lados +0.217R/584 t 2.90, ES +0.136R (REPROVADA por pouco); **#461
rompe-globex-sem-regime: PASSA** 669 trades (1.6/sem), +0.219R, t 3.29, win 41%, stop mediano 58 pts (cabe em MNQ), TODOS os anos
positivos (pior 2019 +0.5%), ES +0.141R (t 2.1). Verificacoes: t semanal 3.45; sem 2021 t 2.64; 1.a metade +0.236R (t 2.8), 2.a
metade +0.202R (t 2.1); custos x2 t 2.92, x3 t 2.54; 56% dos meses positivos, pior mes -5.3%, ate 9 perdas seguidas; ganho medio
+1.88R, perda -0.95R. AVISO: familia escolhida depois do #455 (inflacionada). Intraday (fecha 15:55): serve para a Lucid.
#462 rompe-pdh-reg +0.169R t 1.46 (REPROVADA); #463 carteira intraday v2 (com SMC) PASSA t 3.41 mas pior ano -18.1% e ES +0.013;
#464 (sem SMC) t 2.97.

Lote 14 (registado antes; ROBUSTEZ do #461 - NAO serve para escolher parametros) + carteiras:
- **#465** #461 com a janela de entrada so ate as 10:30 (em vez de 11:00). **#466** janela ate as 12:00.
- **#467** #461 a sair as 12:00 (em vez de 15:55). **#468** #461 sem o teto de 0.4 ATR no stop.
- **#469 carteira #600 + #461**: a #600 (noite, IBS, virada do mes, com teto) cobre 16:00->9:30 e dias; o #461 cobre 9:30-15:55.
Resultados lote 14: robustez do #461 - #465 (janela ate 10:30) PASSA +0.236R t 3.33; #466 (ate 12:00) PASSA +0.216R t 3.36; #467 (sai as
12:00) +0.124R t 2.49 (segurar ate ao fecho conta); #468 (sem teto) PASSA +0.170R t 3.14. O #461 NAO depende da janela nem do teto.
**#469 carteira #600 + #461: PASSA** 2416 trades (5.85/sem), +0.135R, t 5.09, win 48.8%, +40.8%/ano em media, TODOS os anos >= +17.8%
(2019 +17.8, 2020 +87, 2021 +60, 2022 +29, 2023 +62, 2024 +22, 2025 +24, 2026 +23.5), ES +0.080R (t 3.14). Verificacoes: t semanal
4.36; sem 2020 t 3.42; sem 2021 t 3.73; custos x2 +0.122R t 4.6; 1.a metade +0.188R (t 4.7), 2.a metade +0.082R (t 1.75);
67% dos meses positivos, pior mes -11.8%, pior queda -23.2% (ate 3 trades abertas = 3% de risco); stops medianos 58/136/138/204 pts
(todos cabem em 1 MNQ). AVISOS: o #461 foi escolhido depois do #455 e a #600 depois da #438 (vies de selecao); ~200 ideias NQ ja
testadas; so a demo prova.

Lote 15 (registado antes de correr):
- **#470 rompe-asia-londres**: o mesmo mecanismo do #461 na sessao de Londres: 1.o fecho de 5m entre 2:00 e 4:00 NY acima do maximo
  da Asia (18:00-2:00) -> long; stop no minimo desde as 2:00 - 1 tick (salta se > 0.4 ATR); sai as 9:25. Hipotese: o inventario da
  sessao anterior e quebrado por procura real na sessao seguinte (Londres em vez de NY).
- **#471 rompe-globex-baixo**: espelho do #461 em short (sem regime): fecho de 5m (9:30-11:00) abaixo do minimo Globex -> short, stop no
  maximo desde as 9:30 + 1 tick, sai as 15:55. Mede se o #461 e so "o NQ sobe".
- **#472 carteira #469 + #470**.
Resultados lote 15: #470 rompe-asia-londres -0.043R/673 (em Londres a rutura da Asia NAO segue; so a sessao de NY); #471
rompe-globex-baixo +0.134R/481 t 1.62, ES +0.053R (o efeito tambem existe em short: nao e so "o NQ sobe"); #472 carteira #469 +
#470: PASSA mas pior (t 3.80, pior ano -14.4%).

Lote 16 (registado antes de correr):
- **#473 rompe-globex-2lados-sem-regime**: #461 + #471 juntos (o 1.o lado que romper, 1 por dia). Hipotese: a rutura do range da
  noite na sessao de NY segue nos dois sentidos (procura/oferta real da sessao cash contra o inventario da noite).
- **#474 carteira #600 + #473** (a #469 com a perna de NY nos dois sentidos).
Resultados lote 16: **#473 rompe-globex-2l: PASSA** 1144 trades (2.8/sem), +0.185R, t 3.55, win 39%, stop 62 pts (cabe em MNQ), pior ano
-6.2% (2019), ES +0.104R (t 1.8). Verificacoes: t semanal 3.94; sem 2020 t 3.91; sem 2022 t 3.24; 1.a metade +0.175R (t 2.6), 2.a
metade +0.195R (t 2.9: MELHOR na parte recente); custos x2 t 3.1; pior mes -10.6%, pior queda -17.9%.
**#474 carteira #600 + #473: PASSA** 2891 trades (7.0/sem), +0.136R, t 5.19, win 46.7%, +49.0%/ano, TODOS os anos >= +11.1% (2019 +11,
2020 +82, 2021 +58, 2022 +62.5, 2023 +67, 2024 +40, 2025 +33, 2026 +38), ES +0.076R (t 2.8). Verificacoes: t semanal 5.05; sem 2020
t 4.24; sem 2022 t 4.56; 1.a metade +0.164R (t 4.5), 2.a metade +0.107R (t 2.7); custos x2 t 4.65; 66% dos meses positivos, pior mes
-9.8%, pior queda -20.3%. A MELHOR CARTEIRA ATE HOJE. Mesmos avisos (vies de selecao; so a demo prova).
- **#475** (registado antes) = #474 com no maximo 2 trades abertas (2% de risco total).
- #475 (#474 com max 2 abertas): PASSA 2851 trades, +0.135R, t 5.13, +48.1%/ano, pior ano +12.1%, pior mes -9.8%, pior queda -20.2%,
  ES t 2.6. Limitar a 2% de risco total quase nao muda nada (as pernas raramente estao abertas ao mesmo tempo).

## 2026-12-05 02:10 agente NQ - sessao agendada (02h; faixa #326-#399; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo: 2 pernas NOVAS para a #420 (noite-reg 16:00->9:30 + IBS nas 16:00) em horas da sessao cash e diferentes das do #461
(rompe o maximo Globex entre 9:30 e 11:00). Fundamento comum (Dalton, "Mind over Markets"; o #461 mostra que a extensao de range a
favor de quem compra na sessao cash existe): quando o preco sai do range ja aceite por cima, entraram compradores de prazo maior
("other timeframe") e o dia tende a acabar perto dos maximos. AVISO: a familia "rutura para cima na sessao cash" foi escolhida
depois de ver o #455/#461 -> resultado inflacionado; so a demo prova. Mesma mecanica do #461 (sr/intra_ideas._rompe): entra na
abertura da vela de 1m seguinte ao fecho de 5m, stop = minimo desde o inicio da janela do stop - 1 tick, salta se o risco > 0.4 ATR
diario (14 dias fechados), sem alvo, sai na abertura das 15:55. So long, sem regime (como o #461). Parametros fixos, sem grelhas.
- **#338 ib-rompe-long** (Initial Balance = 9:30-10:30): 1.o fecho de 5m entre 10:30 e 13:00 acima do maximo do IB -> long; stop no
  minimo desde as 9:30 - 1 tick (salta se > 0.4 ATR); sai as 15:55. 1 por dia. (Diferente do #401 orb30: range de 60 min, so long,
  stop no extremo do dia e nao no meio do range, janela 10:30-13:00.)
- **#339 rompe-tarde** (range da manha 9:30-12:00): 1.o fecho de 5m entre 12:00 e 14:30 acima do maximo da manha -> long; stop no
  minimo desde as 12:00 - 1 tick (salta se > 0.4 ATR); sai as 15:55. 1 por dia. Hipotese: rutura depois do almoco = iniciativa de
  compradores de prazo maior na tarde. Contra: o #456 (ultima hora em alta) perdeu.
- **#340 carteira #420 + #338 + #339** (mix_lab, 1% cada, max 3 abertas; fontes intra:noite-reg, swing:nq-ibs-cash-allreg-1h,
  intra:ib-rompe-long, intra:rompe-tarde). Fixada antes de ver as pernas.
- **#341 carteira #469 + #338 + #339** (#469 = #600 com teto + #461; fontes intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto,
  intra:tom-curto^teto, intra:rompe-globex-sem-regime, intra:ib-rompe-long, intra:rompe-tarde). Fixada antes de ver as pernas.
Se uma carteira passar: robustez (t com P&L semanal, sem 2020, 1.a vs 2.a metade, custos x2).
Resultados #338-#341 (2019-2026, futuros MNQ; ES confirmacao):
- #338 ib-rompe-long: REPROVADA +0.013R/366 (0.9/sem), t 0.29, win 56%, stop 87 pts; ES -0.016R. Pior ano -9.1% (2019).
- #339 rompe-tarde: REPROVADA +0.074R/625 (1.5/sem), t 1.21, win 43%, stop 39 pts; ES -0.053R. 2021 +19.7% e 2024 +25.5% fazem tudo.
- #340 carteira #420 + #338 + #339: PASSA mas PIOR que a #420: 2612 trades (6.3/sem), +0.068R, t 3.21, win 51%, +22.3%/ano, pior ano
  -7.6% (2026), pior mes -9.6%; ES +0.012R (t 0.6). Robustez: t semanal 2.83, sem 2020 t 2.34, 1.a metade t 2.72, 2.a metade +0.055R
  t 1.82, custos x2 t 2.42.
- #341 carteira #469 + #338 + #339: PASSA mas PIOR que a #469: 3374 trades (8.2/sem), +0.109R, t 4.86, +46%/ano, pior ano +6.1%, pior
  mes -16.7% (era -11.8%), queda -31.8% (era -23.2%); ES +0.042R (t 2.0). Robustez: t semanal 4.03, sem 2020 t 3.88, 1.a metade t 4.30,
  2.a metade +0.084R t 2.61, custos x2 t 4.06. O t mais alto sem 2020 e na 2.a metade vem de haver mais trades, nao de as pernas novas
  terem vantagem (t 0.3 e 1.2 sozinhas, ES negativo nas duas).
Leitura: o efeito do #461 esta no maximo da noite (Globex) na 1.a hora e meia; o maximo do IB e o maximo da manha nao repetem
(ES negativo nos dois). Mais 2 pernas da sessao cash sem vantagem. Ficam a #420 (limpa) e a #469 (melhor, com vies de selecao).

## 2026-12-05 02:20 (chat) lote 17 - #476-#480 (familia #473). Registado antes de correr.
- **#476 rg2l-alvo2**: #473 com alvo fixo de 2R (ou sai as 15:55). Hipotese: o ganho medio das ruturas e ~+1.9R; um alvo de 2R sobe
  a win rate sem cortar muito (objetivo do Antonio: win rate alto).
- **#477 rg2l-estreito** e **#478 rg2l-largo**: #473 so nos dias em que o range da noite (18:00-9:30) e MENOR (#477) / MAIOR (#478)
  que a mediana dos 20 dias anteriores. Hipotese (Crabel, compressao -> expansao): a rutura de um range estreito segue mais. As duas
  metades juntas = #473 (e uma divisao, nao uma escolha).
- **#479 rompe-pdhl-2l**: rutura do maximo/minimo da sessao cash de ONTEM (PDH/PDL), dois sentidos, sem regime, regras do #473.
- **#480 carteira #474 + #479**.

## 2026-12-05 02:30 agente EXTRA NQ (faixa #600-#699; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Base: #473 rompe-globex-2l (1.o fecho de 5m 9:30-11:00 fora do range Globex 18:00-9:30, stop no extremo desde as 9:30 +-1 tick, salta se
risco > 0.4 ATR, sai 15:55, 1 trade por dia). Cada variante muda UMA coisa; diferentes das do lote 17 (#476-#480: alvo 2R, range
estreito/largo, PDH/PDL). AVISO: familia escolhida depois do #455/#461/#473 -> resultados inflacionados; so a demo prova.
- **#604 rg2l-vira** (stop-and-reverse): igual ao #473 mas, se a 1.a trade do dia ja saiu no stop, o 1.o fecho de 5m (ate as 11:00) do
  OUTRO lado do range Globex abre a trade contraria (stop no extremo oposto desde as 9:30 +-1 tick, mesmo teto 0.4 ATR, sai 15:55). No
  maximo 2 trades por dia (1 por lado). Hipotese (rutura falhada = quem comprou/vendeu a rutura fica preso; a rutura do outro lado
  depois disso mostra a iniciativa real da sessao cash; Dalton "failed auction").
- **#605 rg2l-sem-fomc**: #473 sem trades nos dias de decisao do FOMC (FOMC_DATES de sr/swing_ideas.py). Hipotese (Lucca e Moench 2015;
  o anuncio das 14:00 inverte muitas vezes a manha): nesses dias a rutura da manha e ruido antes do evento e o hold ate 15:55 apanha
  o anuncio. Corta ~8 dias por ano (filtro de evento, nao afinado).
- **#606 rg2l-par** (confirmacao do outro indice): #473 mas a rutura so conta se o OUTRO indice (ES para o NQ; NQ para o ES) ja fechou
  uma vela de 5m do mesmo lado fora do SEU range Globex hoje (na mesma vela ou antes, entre 9:30 e a vela do sinal). Hipotese: procura/
  oferta de todo o mercado (fluxos de indice e ETF) segue; uma rutura so do Nasdaq (idiossincratica, tecnologicas) e mais vezes falsa.
- **#607 carteira #600 + #604** (= #474 com a perna #604 em vez da #473; fixada antes de ver as pernas; max 3; fontes
  intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto, intra:tom-curto^teto, intra:rg2l-vira).
Parametros fixos, sem grelhas. Se algo passar: robustez (t semanal, sem 2020, 1.a vs 2.a metade, custos x2, alta vs baixa, stop mediano).
Resultados lote 17 (#476-#480):
- #476 rg2l-alvo2 (alvo 2R): +0.084R/1144, t 2.20, win 42%; ES +0.014R. REPROVADA: o alvo corta os dias de tendencia, que sao o lucro.
- #477 rg2l-estreito: +0.103R/698, t 1.78, ES +0.009R. #478 rg2l-largo: **+0.325R/441, t 3.28, win 40%, pior ano +0.1%, ES +0.258R
  (t 2.4)**. As duas metades = #473. Ao contrario da hipotese (Crabel), a rutura segue MAIS depois de uma noite com range LARGO (dias
  de tendencia/noticias). E uma divisao, nao uma escolha: nao trocar o #473 pelo #478 sem confirmar na demo (seria escolher a metade
  boa). ERRO CORRIGIDO antes de registar: a 1.a versao do filtro usava o range da noite SEGUINTE (lookahead pelas velas da noite);
  corrigido para usar so velas da sessao cash; os numeros acima sao os corrigidos. O teste de lookahead (tests/test_intraday.py) nao
  apanhou isto porque so compara sinais longe do corte: fica como nota para o reforcar.
- #479 rompe-pdhl-2l: +0.101R/1154, t 1.34; ES +0.010R. REPROVADA (o range da noite e melhor que o de ontem).
- #480 carteira #474 + #479: PASSA t 4.39, +63%/ano, pior ano +16%, mas R/trade e ES piores que a #474 (a perna PDH/PDL dilui).
Resultados #604-#607 (2019-2026, futuros MNQ; ES confirmacao):
- #604 rg2l-vira: PASSA mas = #473: 1149 trades (+5), +0.183R, t 3.51, win 39%, pior ano -6.2%; ES +0.104R. A viragem quase nunca
  acontece (o stop no extremo oposto fica > 0.4 ATR). Nao acrescenta nada.
- **#605 rg2l-sem-fomc: PASSA** 1107 trades (2.7/sem), +0.196R, t 3.70, win 39.7%, stop 62 pts, pior ano -0.9% (2019), queda -14.9%
  (era -17.9%); ES +0.119R (t 2.0). As 37 trades de dias de FOMC davam ~-0.14R cada. Robustez: t semanal 4.10, sem 2020 t 3.71,
  1.a metade +0.205R (t 2.75), 2.a +0.186R (t 2.49), custos x2 t 3.26, regime de alta +0.222R (t 3.5) / baixa +0.157R (t 1.6);
  stops > 250 pts em 0.7% das trades (max 441).
- **#606 rg2l-par: PASSA** 740 trades (1.8/sem), +0.214R, t 3.45, win 41.9%, stop 70 pts, TODOS os anos positivos (2019 +3.2, 2020
  +3.1, 2021 +31, 2022 +41, 2023 +21, 2024 +22, 2025 +10, 2026 +26), pior mes -8.4%, queda -17.9%; ES (confirmado pelo NQ) +0.162R
  (t 2.5; era +0.104R). Robustez: t semanal 3.65, sem 2020 t 3.54, 1.a metade +0.220R (t 2.42), 2.a +0.207R (t 2.46), custos x2
  t 3.11, alta +0.204R / baixa +0.237R; stops > 250 em 1.1%. Mais R por trade e mais estavel, mas 35% menos trades.
- #607 carteira #600 + #604: PASSA = #474 (t 5.16, +48.7%/ano, pior ano +11.1%, queda -20.8%; ES t 2.8).
Leitura: a rutura do range da noite e mais limpa quando o ES tambem rompe (#606) e pior nos dias de FOMC (#605). Proximo passo com
fundamento (a registar antes): #474 com a perna #605 em vez da #473, e #605+#606 juntos (sem FOMC e com confirmacao).

## 2026-12-05 02:40 agente EXTRA NQ (faixa #500-#599; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo: pernas NOVAS pouco correlacionadas com a #474 (#600 + #473 rompe-globex-2l). Diferentes do que ja foi feito hoje (#476-#480,
#604-#607, #338/#339 so long). Motor sr/intraday.py; ATR diario de 14 dias fechados; sai sempre ate as 15:55 (serve a Lucid).
Parametros fixos, sem grelhas. Criterio: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0.
- **#508 rompe-manha-2l** (Dalton: dia de equilibrio -> o mercado ficou dentro do range ja aceite da noite durante a 1.a hora e meia;
  quando sai do range da manha (balance) a tarde, e iniciativa de quem decide o dia): SO nos dias em que entre 9:30 e 11:00 nenhum fecho
  de 5m saiu do range Globex (18:00-9:30), ou seja os dias em que o #473 NAO opera (descorrelacao por construcao). 1.o fecho de 5m entre
  11:00 e 14:00 acima do maximo 9:30-11:00 -> long, ou abaixo do minimo 9:30-11:00 -> short; stop no extremo oposto do dia desde as
  9:30 +-1 tick (salta se risco > 0.4 ATR); sem alvo; sai 15:55. 1 por dia. (O #338/#339 eram so long e com outros ranges.)
- **#509 eventos-reacao** (deriva depois de anuncios macro: o mercado de futuros incorpora a surpresa ao longo de horas, nao num minuto;
  dias de emprego e FOMC sao conhecidos com antecedencia): (a) sexta do relatorio de emprego (regra _nfp; sai as 8:30 NY) -> na abertura
  das 9:30 entra no sentido do movimento abertura 8:30 -> fecho 9:29 (se for 0, nao entra); (b) dia de decisao do FOMC (FOMC_DATES;
  comunicado as 14:00) -> na abertura das 14:30 entra no sentido do movimento abertura 14:00 -> fecho 14:29. Stop 0.5 ATR, sem alvo,
  sai 15:55. ~95 + ~64 = ~160 trades. Contra: a conferencia de imprensa das 14:30 inverte muitas vezes; #506 nfp-dia (long) +0.11R t 1.0.
- **#510 rg2l-retoma** (2.a rutura no MESMO sentido: o stop do #473 e apertado - extremo desde as 9:30 - e muitas ruturas verdadeiras
  sacodem esse stop primeiro; se o preco volta a fechar fora do range Globex do mesmo lado depois do stop, a iniciativa persiste): so nos
  dias em que a trade do #473 ja saiu no stop; 1.o fecho de 5m seguinte (ate as 12:00) de novo para la do mesmo nivel Globex -> entra no
  mesmo sentido; stop no extremo oposto desde as 9:30 +-1 tick (salta se > 0.4 ATR); sai 15:55. No maximo 1 reentrada por dia.
  (Diferente do #604, que vira para o OUTRO lado.)
- **#511 carteira #474 + #508 + #509 + #510** (mix_lab, max 3; fontes intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto,
  intra:tom-curto^teto, intra:rompe-globex-2l, intra:rompe-manha-2l, intra:eventos-reacao, intra:rg2l-retoma). Fixada antes de ver as pernas.
Se a carteira passar: robustez (t semanal, sem 2020, 1.a vs 2.a metade, custos x2, alta vs baixa, stop mediano e se cabe em 1 MNQ).
AVISO: a familia de ruturas foi escolhida depois de ver o #455/#461/#473 -> resultados inflacionados; ~220 ideias NQ ja testadas.
Resultados #508-#511 (2019-2026, futuros MNQ; ES confirmacao):
- #508 rompe-manha-2l: REPROVADA -0.024R/179 (0.4/sem), t -0.37, win 51%, stop 85 pts; ES -0.054R. Dias de equilibrio ate as 11:00
  continuam equilibrio: a rutura do range da manha a tarde nao segue (nem long nem short).
- #509 eventos-reacao: REPROVADA -0.031R/152 (0.4/sem), t -0.38, win 45%, stop 141 pts; ES -0.059R. Seguir a reacao ao emprego/FOMC
  ate ao fecho nao paga (shorts -0.064R).
- #510 rg2l-retoma: REPROVADA +0.202R/187 (0.45/sem), t 1.48, win 38%, stop 62 pts; ES -0.003R. Positiva no NQ (2025 +19%, 2026 +12%),
  sem confirmacao no ES.
- #511 carteira #474 + #508/#509/#510: PASSA 3403 trades (8.2/sem), +0.124R (a #474: +0.136R), t 5.19 (igual), win 46%, +52.8%/ano,
  pior ano +15.1%, pior mes -8.8%, queda -19.6%; ES +0.055R t 2.34 (a #474: t 2.8). Robustez (mesmo script nas duas; #474 entre
  parenteses): t semanal 5.22 (5.05), sem 2020 t 4.53 (4.36), 1.a metade +0.129R t 3.86 (+0.164R t 4.47), 2.a metade +0.119R t 3.48
  (+0.107R t 2.88), custos x2 t 4.57 (4.65), regime de alta t 4.59 (4.78), baixa +0.154R t 2.47 (t 2.17); stops medianos 62-204 pts
  (cabem em 1 MNQ; maximo 441 pts nas pernas sem teto). NAO bate claramente a #474: o ganho na 2.a metade vem so do #510 (t 1.5, ES 0),
  e #508/#509 sao negativas. Fica a #474.

## 2026-12-05 03:10 agente NQ - sessao agendada (03h; faixa #326-#399; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Base: #473 rompe-globex-2l (1.o fecho de 5m 9:30-11:00 fora do range Globex 18:00-9:30, stop no extremo desde as 9:30 +-1 tick, salta
se risco > 0.4 ATR, sai 15:55). Diferente do que ja foi feito (#476-#480 alvo/range/PDH, #604-#607 vira/FOMC/ES, #508-#511 manha/
eventos/retoma). AVISO: a familia de ruturas foi escolhida depois de ver o #455/#461/#473 -> resultados inflacionados; so a demo prova.
Parametros fixos, sem grelhas. Criterio: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0.
- **#342 globex-falha** (perna NOVA, contraria; Dalton "look above and fail": um leilao que sai do range aceite e e rejeitado volta a
  atravessar o range ate ao outro lado): nos dias em que houve o sinal do #473 (1.o fecho de 5m 9:30-11:00 fora do range Globex), o
  1.o fecho de 5m seguinte (ate as 12:00) de volta DENTRO do range (abaixo do maximo Globex depois de rutura por cima, ou acima do
  minimo depois de rutura por baixo) -> entra CONTRA a rutura na abertura seguinte; stop no extremo do dia desde as 9:30 +-1 tick
  (salta se risco > 0.4 ATR); sem alvo; sai 15:55. 1 por dia. Hipotese de descorrelacao: ganha nos dias em que o #473 perde.
- **#343 rg2l-reteste** (UMA mudanca ao #473: modelo de entrada; rutura-reteste, antiga resistencia vira suporte): depois do sinal do
  #473, em vez de entrar a mercado, ordem limite NO nivel Globex rompido, valida ate as 12:00 (preco = min(abertura, nivel) num long,
  max(abertura, nivel) num short); stop igual ao do #473 (extremo do dia desde as 9:30 +-1 tick no momento do sinal); salta se o risco
  na entrada > 0.4 ATR; sai 15:55. Se o preco nao voltar ao nivel, nao ha trade. Vela da entrada conta o stop (conservador).
  Hipotese: entrada melhor e stop mais curto -> mais R por trade (as ruturas reais sao retestadas muitas vezes).
- **#344 rg2l-sai-dentro** (UMA mudanca ao #473: saida; a rutura falhada invalida a hipotese): igual ao #473 mas sai na abertura
  seguinte ao 1.o fecho de 5m (depois da entrada, ate as 15:55) de volta DENTRO do range Globex. Hipotese: corta perdas antes do stop
  no extremo do dia; o lucro dos dias de tendencia fica (nunca voltam ao range). Implementado com i_fim por sinal (motor intacto).
- **#345 carteira #474 + #342** (mix_lab, max 3; fontes intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto, intra:tom-curto^teto,
  intra:rompe-globex-2l, intra:globex-falha). Fixada antes de ver a perna. Se passar: robustez (t semanal, sem 2020, 1.a vs 2.a
  metade, custos x2, alta vs baixa, stop mediano e se cabe em 1 MNQ).
Resultados #342-#345 (2019-2026, futuros MNQ; ES confirmacao):
- #342 globex-falha: REPROVADA -0.007R/1011 (2.45/sem), t -0.10, win 29%, stop 47 pts; ES -0.168R (t -2.7); pior ano -30.6% (2019).
  Ir contra a rutura falhada da noite nao tem vantagem (o falhanco do #473 e ruido).
- #343 rg2l-reteste: REPROVADA +0.113R/1038, t 1.80, win 34%, stop 52 pts; ES +0.052R. Esperar o reteste do nivel piora o #473
  (+0.185R): as melhores ruturas nao voltam ao nivel.
- #344 rg2l-sai-dentro: PASSA mas PIOR que o #473: +0.132R/1144, t 3.04, win 21%, stop 62 pts, pior ano -9.4% (2025); ES +0.068R
  (t 1.45). Sair ao voltar ao range corta trades que depois recuperam; o stop no extremo do dia do #473 esta certo.
- #345 carteira #474 + #342: PASSA mas PIOR: +0.100R/3894 (9.4/sem), t 3.80, +48.6%/ano, pior ano -19.5% (2019), pior mes -14.7%,
  queda -37%; ES +0.019R (t 0.76). Robustez (#474 entre parenteses): t semanal 3.93 (5.05), sem 2020 3.38 (4.36), 1.a metade +0.101R
  t 2.76 (+0.164R t 4.47), 2.a metade +0.098R t 2.61 (+0.107R t 2.88), custos x2 +0.081R t 3.08 (+0.121R t 4.65); stops medianos
  46-204 pts (cabem em 1 MNQ). Fica a #474.
Leitura: as 3 mudancas a entrada/saida do #473 e a perna contraria pioram; o #473 parece estar perto do seu melhor simples (bom sinal
contra sobre-ajuste, mas ja ~230 ideias NQ testadas: so a demo prova).

## 2026-12-05 03:30 agente EXTRA NQ (faixa #600-#699; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Base: #473 rompe-globex-2l. Diferente do que ja foi feito (#476-#480, #604-#607, #508-#511, #342-#345). AVISO: familia escolhida
depois do #455/#461/#473 e os filtros #605/#606 depois de vistos -> resultados inflacionados; ~235 ideias NQ testadas; so a demo prova.
Parametros fixos, sem grelhas. Criterio: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0.
- **#608 rg2l-vol-alto** (UMA mudanca ao #473: filtro de volatilidade): so opera nos dias em que o ATR diario de 14 dias (dias ja
  fechados) esta ACIMA da mediana desse ATR nos 100 dias anteriores. Hipotese (Gao, Han, Li e Zhou 2018, "Market intraday momentum":
  o momento intraday e mais forte em dias/regimes de volatilidade alta; mais informacao a ser incorporada durante a sessao cash).
  Medida diferente do #478 (range da noite contra 20 dias): aqui e o regime de volatilidade de semanas. Contra: o teto de 0.4 ATR ja
  escala com o ATR.
- **#609 rg2l-limpo** (#605 + #606 juntos: sem dias de FOMC E rutura confirmada pelo ES). Hipotese: os dois filtros tem fundamento
  independente (evento das 14:00; fluxo de todo o mercado) e cortam trades diferentes. AVISO: os dois foram escolhidos depois de vistos.
- **#610 carteira #600 + #605** (= #474 com a perna sem FOMC; proximo passo registado pelo agente das 02:30; max 3; fontes
  intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto, intra:tom-curto^teto, intra:rg2l-sem-fomc).
- **#611 carteira #600 + #609** (max 3; mesmas fontes com intra:rg2l-limpo). Fixada antes de ver as pernas.
Se algo passar: robustez (t semanal, sem 2020, 1.a vs 2.a metade, custos x2, alta vs baixa, stop mediano e se cabe em 1 MNQ).
Resultados #608-#611 (2019-2026, futuros MNQ; ES confirmacao; robustez com o mesmo script na #474, entre parenteses):
- #608 rg2l-vol-alto: REPROVADA +0.138R/596 (1.4/sem), t 1.94, win 38.6%, stop 73 pts, pior ano -6.6% (2025); ES +0.178R (t 2.1).
  O regime de volatilidade de semanas nao ajuda o #473 (o que ajuda e o range largo da noite, #478).
- #609 rg2l-limpo (#605+#606): PASSA +0.220R/714 (1.7/sem), t 3.50, win 42.3%, stop 70 pts, todos os anos positivos (pior 2019 +0.7%),
  queda -14.8%; ES +0.176R (t 2.66). Robustez: t semanal 3.69, sem 2020 3.61, 1.a metade +0.239R t 2.6, 2.a +0.201R t 2.34, custos
  x2 t 3.17, alta +0.209R / baixa +0.240R; stops > 250 em 1.1%. = #606 (sem FOMC tira so 26 trades). Inflacionado (filtros vistos antes).
- #610 carteira #600 + #605: PASSA 2854 trades (6.9/sem), +0.139R, t 5.32, win 47%, +49.5%/ano, TODOS os anos >= +16.4% (2019), pior
  mes -10.6%, queda -22.1%; ES +0.081R (t 2.99). Robustez: t semanal 5.25 (5.05), sem 2020 4.51 (4.36), 1.a metade +0.176R t 4.76
  (+0.164R t 4.47), 2.a +0.102R t 2.77 (+0.107R t 2.88), custos x2 t 4.78 (4.65), alta t 4.87 (4.80), baixa t 2.28 (2.13); stops
  medianos 62-204 pts (cabem em 1 MNQ; 0.3% > 250). Ligeiramente melhor que a #474 em quase tudo, mas diferenca pequena, pior mes e
  queda um pouco piores e o filtro FOMC foi escolhido depois de visto: NAO troca a #474 sem mais prova (candidata a variante).
- #611 carteira #600 + #609: PASSA 2461 trades (6.0/sem), +0.137R, t 5.24, +42.1%/ano, pior ano +18.0%, pior mes -9.8%, queda -23.8%;
  ES +0.096R (t 3.53, a melhor confirmacao). Robustez: t semanal 4.89, sem 2020 4.37, 1.a metade t 4.89, 2.a +0.089R t 2.46, custos x2
  t 4.78, alta t 4.40, baixa t 2.85. Menos %/ano e 2.a metade pior que a #474.
Leitura: nenhuma bate claramente a #474. Filtros por cima do #473 (FOMC, ES, volatilidade) mexem pouco: o #473 simples continua a base.

## 2026-12-05 03:45 agente EXTRA NQ (faixa #500-#599; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo: pernas novas pouco correlacionadas com a #474 (#600 + #473). AVISO: familia #473 escolhida depois de vista; ~240 ideias NQ
testadas; resultados inflacionados, so a demo prova. Parametros fixos, sem grelhas. Criterio: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0.
- **#512 rg2l-rvol** (UMA mudanca ao #473: filtro de volume): so entra se o volume da vela de 5m do sinal for >= 1.5x a media do
  volume da MESMA vela de 5m (mesma hora) nos 20 dias anteriores. Hipotese (Harris/Karpoff; ruturas com volume = participacao
  institucional, as sem volume sao falsas): corta as ruturas fracas. Medida diferente do #608 (ATR) e do #478 (range da noite).
- **#513 rompe-tarde-2l** (perna de horas DIFERENTES do #473): 1.o fecho de 5m entre 14:30 e 15:30 acima do maximo do dia 9:30-14:30
  -> long, abaixo do minimo 9:30-14:30 -> short; stop no extremo oposto desde as 14:30 +-1 tick; salta se risco > 0.4 ATR; sai 15:55.
  Hipotese (Baltussen, Da, Lammers e Martens 2021, "Hedging demand and market intraday momentum": a cobertura de gama dos market
  makers e o rebalanceamento dos ETFs alavancados empurram o preco no sentido do movimento na ultima hora). Diferente do #339
  (12:00-14:30, so long, maximo 9:30-12:00).
- **#514 rompe-semana-2l** (outro nivel de referencia): mecanica do #473 (_rompe: 9:30-11:00, 1.o fecho de 5m, stop no extremo desde
  as 9:30, teto 0.4 ATR, sai 15:55) mas o nivel e o maximo/minimo da sessao cash (9:30-16:00) da SEMANA anterior (seg-sex).
  Hipotese: os niveis semanais sao vistos por mais participantes (stops e ordens acumulados) que os da noite; rutura rara (~0.5/sem).
- **#515 carteira #474 + #513 + #514** (mix_lab, max 3; fontes intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto,
  intra:tom-curto^teto, intra:rompe-globex-2l, intra:rompe-tarde-2l, intra:rompe-semana-2l). Fixada antes de ver as pernas.
Se algo passar: robustez (t semanal, sem 2020, 1.a vs 2.a metade, custos x2, alta vs baixa, stop mediano e se cabe em 1 MNQ).
Resultados #512-#515 (2019-2026, futuros MNQ; ES confirmacao):
- #512 rg2l-rvol: REPROVADA +0.221R/105 (0.26/sem), t 1.40, win 45%, stop 77 pts; ES +0.219R (t 1.3). O filtro corta 90% do #473;
  longs +0.56R/37, shorts +0.04R/68. Poucas trades, sem prova.
- #513 rompe-tarde-2l: REPROVADA -0.003R/625 (1.5/sem), t -0.04, win 40%, stop 35 pts, pior ano -28.4% (2025); ES -0.084R. A ultima
  hora nao segue a rutura do range do dia (so 2022 +57%).
- #514 rompe-semana-2l: REPROVADA +0.093R/872 (2.1/sem), t 0.97, win 23%, stop 31 pts, pior ano -19.8%; ES +0.101R. O nivel semanal
  fica rompido dias seguidos -> muitas entradas com stop apertado. Range da noite > ontem (#479) > semana (#514).
- #515 carteira #474 + #513 + #514: PASSA mas PIOR: 4367 trades (10.6/sem), +0.109R, t 3.90, +59%/ano, pior ano -12.8% (2025), pior
  mes -15.5%, queda -42%; ES t 2.1. Sem robustez (nao bate a #474: t 5.19, pior ano +11.1%). A #474 continua a melhor.

## 2026-12-05 04:10 agente NQ - sessao agendada (04h, ultima da noite; faixa #326-#399; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo: 2 pernas NOVAS para a #420/#474 que fecham antes das 16:00 (servem a Lucid) e 1 variante do #473. Diferente do que ja foi
feito (#476-#480, #508-#515, #604-#611, #338-#345). AVISO: a familia de ruturas foi escolhida depois de ver o #455/#461/#473 ->
resultados inflacionados; ~245 ideias NQ testadas; so a demo prova. Parametros fixos, sem grelhas. Criterio: >= 100 trades,
meanR > 0, t >= 3.0, ES >= 0. ATR = ATR diario de 14 dias fechados.
- **#346 rg2l-15m** (UMA mudanca ao #473: confirmacao com fecho de 15m em vez de 5m, janela igual 9:30-11:00, stop/teto/saida iguais).
  Hipotese: um fecho de 15m fora do range da noite filtra as "espetadelas" de 5m (stop hunts por cima do maximo Globex); menos ruturas
  falsas -> mais R por trade. Contra: entrada mais tarde e stop maior.
- **#347 nr4-pdhl-2l** (perna NOVA; Crabel 1990, "Day Trading with Short Term Price Patterns": dia NR4 = compressao -> expansao):
  so nos dias em que o range da sessao cash de ONTEM (9:30-16:00) foi o mais pequeno dos ultimos 4 dias de sessao cash; mecanica do
  #473 (_rompe) com o maximo/minimo da sessao cash de ontem: 1.o fecho de 5m 9:30-11:00 acima -> long, abaixo -> short; stop no
  extremo desde as 9:30 +-1 tick (salta se > 0.4 ATR); sai 15:55. (O #479 sem o filtro NR4 deu +0.101R t 1.34.)
- **#348 dia-tendencia-13h** (perna NOVA, horas 13:00-15:55; Dalton "trend day": dias de tendencia fecham perto do extremo; Gao, Han,
  Li e Zhou 2018: a 1.a parte do dia preve a ultima): as 13:00, se o range 9:30-12:59 >= 0.6 ATR e o fecho das 12:59 esta no quinto
  de cima desse range (>= 80%) -> long na abertura das 13:00; no quinto de baixo (<= 20%) -> short. Stop 0.25 ATR, sem alvo, sai
  15:55. 1 por dia. (Diferente do #513 rutura 14:30-15:30, do #339 rutura 12:00-14:30 e da ultima-meia-hora: aqui e a posicao no
  range a meio do dia, sem esperar rutura.)
- **#349 carteira #474 + #347 + #348** (mix_lab, max 3; fontes intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto,
  intra:tom-curto^teto, intra:rompe-globex-2l, intra:nr4-pdhl-2l, intra:dia-tendencia-13h). Fixada antes de ver as pernas.
Se algo passar: robustez (t semanal, sem 2020, 1.a vs 2.a metade, custos x2, stop mediano e se cabe em 1 MNQ).
Resultados #346-#349 (2019-2026, futuros MNQ; ES confirmacao):
- #346 rg2l-15m: REPROVADA +0.126R/933 (2.3/sem), t 2.54, win 41%, stop 71 pts, pior ano -16.7% (2019); ES +0.085R (t 1.6). O fecho
  de 15m entra mais tarde e com stop maior: o fecho de 5m do #473 esta certo.
- #347 nr4-pdhl-2l: REPROVADA -0.065R/372 (0.9/sem), t -0.57, win 25%, stop 41 pts, pior ano -27.3% (2025); ES -0.006R. NR4 nao ajuda.
- #348 dia-tendencia-13h: REPROVADA +0.045R/535 (1.3/sem), t 1.00, win 51%, stop 68 pts, pior ano -7.3% (2026); ES +0.048R (t 0.9).
- #349 carteira #474 + #347 + #348: PASSA mas PIOR: 3779 trades (9.2/sem), +0.102R, t 4.31, +48.4%/ano, pior ano +2.5% (2025), pior
  mes -19.2%, queda -32.3%; ES +0.062R (t 2.5). Robustez: t semanal 3.99 (#474 5.05), sem 2020 t 3.63, 1.a metade +0.132R t 3.76,
  2.a +0.073R t 2.28 (custos x2 nao calculado: o pickle do mix_lab nao guarda o custo por trade). Fica a #474.
Leitura: a tarde do NQ (12:00-15:55) continua sem vantagem mecanica (#339, #508, #513, #348) e os filtros de compressao (NR4, #477)
nao acrescentam. A #474 continua a melhor; o passo seguinte e a demo, nao mais testes.

## 2026-12-05 04:22 agente EXTRA NQ (faixa #600-#699; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Base: #473 rompe-globex-2l. Diferente do que ja foi feito (#476-#480, #604-#611, #508-#515, #342-#349; o rg-sai12 era so long).
AVISO: familia escolhida depois do #455/#461/#473 -> resultados inflacionados; ~250 ideias NQ testadas; so a demo prova.
Parametros fixos, sem grelhas. Criterio: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0.
- **#612 rg2l-sai12** (UMA mudanca ao #473: sai as 12:00 em vez das 15:55, dois sentidos). Hipotese: o impulso da abertura esgota-se
  antes do almoco de NY (volume em U; a tarde do NQ nao tem vantagem: #339/#508/#513/#348); sair as 12:00 tira o ruido da tarde e
  liberta a conta Lucid mais cedo. Contra: os dias de tendencia rendem ate ao fecho.
- **#613 rg2l-abre-dentro** (UMA mudanca: so nos dias em que a abertura das 9:30 esta DENTRO do range Globex). Hipotese: quando a
  abertura ja esta fora do range (gap sobre a noite), o 1.o fecho de 5m apenas confirma o gap e os gaps tendem a encher em parte na
  1.a hora; a rutura feita DURANTE a sessao cash mostra iniciativa nova (Dalton, open-drive vs open-auction).
- **#614 rg2l-a-favor-noite** (UMA mudanca: so o lado a favor do movimento da noite: long se o fecho das 9:29 > abertura das 18:00,
  short se <). Hipotese: o fluxo informado da noite (Europa, noticias das 8:30) continua na sessao cash quando o preco rompe no mesmo
  sentido; a rutura contra a noite e mais vezes reversao.
- **#615 carteira #600 + #613** (= #474 com a perna #613 em vez da #473; max 3; fontes intra:noite-reg^teto,
  swing:nq-ibs-cash-allreg-1h^teto, intra:tom-curto^teto, intra:rg2l-abre-dentro). Fixada antes de ver as pernas.
Se algo passar: robustez (t semanal, sem 2020, 1.a vs 2.a metade, custos x2, alta vs baixa, stop mediano e se cabe em 1 MNQ).
Resultados #612-#615 (2019-2026, futuros MNQ; ES confirmacao; #473 com o mesmo script: +0.185R/1144, t 3.55, t semanal 3.94, custos x2 t 3.10):
- #612 rg2l-sai12: PASSA mas pior: +0.129R/1144 (2.8/sem), t 3.15, win 45.1%, stop 62 pts, pior ano -0.5% (2020), queda -14.4%; ES
  +0.052R (t 1.19). Robustez: t semanal 3.36, sem 2020 t 3.31, 1.a metade +0.125R t 2.19, 2.a +0.132R t 2.26, custos x2 t 2.58 (falha),
  alta +0.154R / baixa +0.068R (t 0.94). Sair as 12:00 sobe a win rate mas tira ~30% do R: a tarde paga nas ruturas da manha.
- #613 rg2l-abre-dentro: PASSA = #473 (+0.190R/1140, t 3.62; ES +0.105R). So corta 4 trades: o range Globex vai ate as 9:29, a
  abertura das 9:30 quase nunca esta fora. Filtro sem efeito (erro de desenho; devia ter sido visto antes de registar).
- #614 rg2l-a-favor-noite: PASSA mas nao bate o #473: +0.198R/912 (2.2/sem), t 3.27, win 38.8%, stop 58 pts, pior ano -9.4% (2025),
  queda -21.6%; ES +0.146R (t 2.14). Robustez: t semanal 3.54, sem 2020 t 3.14, 1.a metade t 2.45, 2.a t 2.17, custos x2 t 2.86,
  alta +0.216R / baixa +0.156R (t 1.43); stops > 250 em 0.7%. Mais R por trade, menos t e pior ano pior.
- #615 carteira #600 + #613: PASSA = #474: 2887 trades (7/sem), +0.137R, t 5.25, +49.5%/ano, pior ano +11.1%, pior mes -9.8%, queda
  -20.3%; ES +0.076R (t 2.82).
Leitura: o #473 simples (saida 15:55, dois sentidos, sem filtros) continua a melhor versao; a #474 continua a melhor carteira.

## 2026-12-05 04:35 agente EXTRA NQ (faixa #500-#599; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Ultima sessao da noite (nenhuma ideia nova depois das 04:40): so 1 perna + 1 carteira. AVISO: familia #473 escolhida depois de vista;
~250 ideias NQ testadas; resultados inflacionados, so a demo prova. Parametros fixos. Criterio: >= 100 trades, meanR > 0, t >= 3.0, ES >= 0.
- **#516 rg2l-globex-tarde** (2.a rutura depois das 11:00, descorrelacionada por construcao): SO nos dias em que nenhum fecho de 5m
  entre 9:30 e 11:00 saiu do range Globex (18:00-9:30) (= dias em que o #473 NAO opera). 1.o fecho de 5m entre 11:00 e 13:30 acima do
  maximo Globex -> long, abaixo do minimo Globex -> short; stop no extremo do dia desde as 9:30 +-1 tick (mecanica _rompe), salta se
  risco > 0.4 ATR; sem alvo; sai 15:55; 1 por dia. Hipotese (Dalton: o range da noite e o valor aceite; quando a manha o respeita e a
  meio do dia sai dele, e iniciativa nova de quem decide o dia). Diferente do #508 (rompe o range 9:30-11:00, nao o Globex).
- **#517 carteira #474 + #516** (mix_lab, max 3; fontes intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto, intra:tom-curto^teto,
  intra:rompe-globex-2l, intra:rg2l-globex-tarde). Fixada antes de ver a perna.
Se passar: robustez (t semanal, sem 2020, 1.a vs 2.a metade, alta vs baixa, stop mediano e se cabe em 1 MNQ).
Resultados #516-#517 (2019-2026, futuros MNQ; ES confirmacao):
- #516 rg2l-globex-tarde: REPROVADA -0.018R/81 (0.2/sem), t -0.21, win 51%, stop 100 pts, pior ano -3.5% (2026); ES -0.040R/111.
  Longs +0.057R/42, shorts -0.098R/39. Poucos dias e sem vantagem: a rutura do range da noite so funciona na abertura.
- #517 carteira #474 + #516: PASSA mas nao melhora: 2972 trades (7.2/sem), +0.131R, t 5.15, +48.8%/ano, pior ano +12.1% (2019),
  pior mes -10.0%, queda -23.6%; ES +0.071R (t 2.7). Igual a #474 (t 5.19) menos ~0; sem robustez (nao bate). Fica a #474.

## Win rate e meses: saida parcial e paragem mensal no #511 (Claude, chat com o Antonio, 2026-12-05 15:20)
Pedido do Antonio: o Top 1 do Ranking (#511) tem win rate 46% e 1 em cada 6 meses abaixo de -3%; quer win rate alto e nenhum mes
abaixo de -3%. Base: #511 (fontes intra:noite-reg^teto,swing:nq-ibs-cash-allreg-1h^teto,intra:tom-curto^teto,intra:rompe-globex-2l,intra:rompe-manha-2l,intra:eventos-reacao,intra:rg2l-retoma, max 3). Parametros fixos, sem grelha. Mudancas ao motor: sr/intraday.simular(parcial=) e
mix_lab.juntar(mes_stop=) (por defeito nao mudam nada; pytest passa).
- **#700 #511 + saida parcial 1R**: quando o preco chega a +1R fecha METADE e o stop do resto passa para a entrada (so nas pernas
  intra; a perna IBS 1h fica igual). Hipotese: muitas ruturas andam +1R e voltam ao stop; fechar metade transforma parte dessas perdas
  em ganhos pequenos -> win rate sobe (esperado ~55-60%) a custo de algum R por trade. Conservador: se a vela que toca +1R volta a
  entrada, o resto sai a 0. NOTA: metade exige 2 MNQ a 0.5% cada -> so cabe com stop <= 125 pts.
- **#701 #511 + paragem mensal a -3%**: se as trades fechadas no mes (NY) somam <= -3R, nao abre mais trades nesse mes.
  Hipotese: corta a cauda dos meses maus (o objetivo e nenhum mes abaixo de -3%); custa os meses que recuperavam.
- **#702 #511 + as duas**.
Reportar win rate, R/trade, %/ano, pior mes, % meses < -3%, % meses >= +3%, mes mediano. AVISO: ~230 ideias NQ ja testadas.
Resultados #700-#702 (2019-2026, futuros MNQ; base #511: win 46.3%, +0.124R, t 5.19, +52.8%/ano, pior mes -8.8%, meses < -3% 16.7%,
meses >= +3% 51%, mes mediano +3.1%):
- #700 parcial 1R: PASSA 3404 trades, win 53.1% (+7 pts), +0.081R, t 4.49, +34.4%/ano (-35%), pior ano +11.2%, pior mes -8.5%,
  meses < -3% 11.5%, meses >= +3% 41.7%, mes mediano +2.2%; ES +0.035R. Mais win rate e menos meses maus, mas perde um terco do lucro.
  Na pratica precisa de 2 MNQ a 0.5%: so 57% das trades tem stop <= 125 pts.
- #701 paragem mensal -3%: PASSA mas PIOR: 2267 trades (corta 1/3), +34.1%/ano, meses < -3% sobe para 42.7% (a carteira toca -3%
  em quase metade dos meses e depois recupera; parar congela esses meses entre -3% e -5%). Rejeitada.
- #702 as duas: REPROVADA t 2.63, +16.2%/ano, pior ano -2.1%.
Leitura: a paragem mensal nao serve com 8 trades/semana (o caminho normal do mes passa por -3%). A parcial troca lucro por win rate
quase 1 para 1; e uma escolha de conforto, nao uma melhoria. Proximo: filtros de entrada que cortem as falsas ruturas.

## #511 em NAS100 CFD (Claude, chat com o Antonio, 2026-12-05 15:25)
Pedido do Antonio: "vamos fazer um teste da 511 mas em nas100" (a demo vai correr com precos do CFD US100, gratis por API).
- **#703 #511 no CFD NAS100** (nas_test.py): as mesmas 7 fontes e regras da #511 (max 3, teto 250 pts), mas com os dados de 1m do CFD
  Dukascopy USATECHIDXUSD em vez do futuro NQ (ES de confirmacao = CFD USA500IDXUSD). Duas versoes: custos de futuros (so muda o dado)
  e custos de CFD (spread 2.0 pts NAS100 / 0.6 US500 + financiamento overnight 7.5%/ano sobre o preco em cada rollover das 17:00 NY,
  sexta x3). Hipotese: se a vantagem e do comportamento do Nasdaq, aparece igual no CFD; se depender de detalhes do futuro (horario
  Globex, gaps do roll), cai. Nada afinado. AVISO: ~230 ideias NQ ja testadas.
Resultado #703 (2019-01 a 2026-11, 1m Dukascopy; a #511 no futuro: +0.124R, t 5.19, win 46%, +52.8%/ano, pior ano +15.1%,
pior mes -8.8%, queda -19.6%):
- Custos de futuros: PASSA 3508 trades (8.6/sem), +0.112R, t 4.75, win 46%, +49.1%/ano, pior ano +10.6% (2019), pior mes -12.2%,
  queda -25.7%, mes mediano +4.0%, 19% dos meses < -3%; US500 +0.077R t 3.05. A vantagem e do Nasdaq, nao do contrato.
- Custos de CFD (spread + financiamento 7.5%/ano): PASSA +0.083R, t 3.51, win 45%, +36.2%/ano, pior ano -1.6% (2019), pior mes -13.2%,
  queda -35.1%, mes mediano +2.9%, 22% dos meses < -3%. O financiamento das pernas que dormem (noite-reg, ibs 1h) custa ~1/4 do lucro.
  Pernas: rompe-globex-2l +0.200R t 3.27 (o motor), noite-reg +0.046R t 2.0, ibs-1h +0.144R t 2.3; manha/eventos/retoma ~0.
  Stop mediano 98 pts.
- (2026-12-05 16:30, Claude no chat) #D6: a #511 vai para a demo da Capital.com (US100) em live/nas_live.py. Unica diferenca para o
  backtest: a perna tom-curto decide o ultimo dia util do mes pelo calendario (o original so o sabia com velas do dia seguinte e a
  Dukascopy tem velas paradas ao fim de semana: ex. 31-08-2025, domingo, contava como ultimo dia). tests/test_nas_live.py: igual ao
  mix_lab com essa troca e sem lookahead em 7 cortes.

## Domingo a noite: sessao da Asia (Claude, chat com o Antonio, 2026-12-06 10:40)
Pedido do Antonio: "quero que funcione tambem aos domingos na Asia". A #511 nao abre trades ao domingo (a reabertura das 18:00 NY de
domingo = 23:00 Lisboa so entra no range Globex de segunda). Duas pernas novas so de domingo, parametros fixos, sem grelha:
- **#704 domingo-gap**: o fim de semana acumula noticias e o NQ reabre com um salto (gap) face ao fecho de sexta; na reabertura
  a liquidez e fina e boa parte do salto costuma ser devolvida nas primeiras horas (fade do gap de fim de semana). Regras: gap =
  abertura de domingo 18:00 NY - ultimo fecho de sexta. Se |gap| >= 0.10 ATR diario: as 18:05 (abertura da 6.a vela de 1m), se o
  preco ainda nao fechou o gap, entra CONTRA o gap; alvo = fecho de sexta; stop = 0.15 ATR; sai a 01:55 NY de segunda (antes de Londres).
- **#705 domingo-asia-rompe**: a #473 aplicada a Asia: range da 1.a hora de domingo (18:00-19:00 NY); entre 19:00 e 21:00 o 1.o fecho
  de 5m acima (long) ou abaixo (short); stop no extremo oposto desde as 18:00 +-1 tick; salta se o risco > 0.4 ATR; sai a 01:55 NY.
  Hipotese: a abertura de Toquio/Hong Kong traz o 1.o volume real da semana e a rutura do range de reabertura segue.
- **#706 = #511 + as pernas #704/#705 que PASSAREM o criterio** (max 3, mesmo teto). Se nenhuma passar, nao corre.
Criterio oficial (>= 100 trades, meanR > 0, t >= 3, ES >= 0). ~400 domingos em 2019-2026: poucas trades, t >= 3 e dificil.
Resultados (2019-2026, futuros MNQ):
- #704 domingo-gap: REPROVADA 121 trades, -0.085R, t -0.74, win 38%, 0.29/semana, stop 45 pts; ES -0.153R (t -1.67). 6 de 8 anos negativos.
  O gap de fim de semana do NQ NAO se devolve de forma fiavel nas horas da Asia.
- #705 domingo-asia-rompe: REPROVADA 270 trades, -0.003R, t -0.06, win 49%, 0.65/semana, stop 53 pts; ES -0.001R. Zero: a rutura
  da Asia ao domingo e moeda ao ar (a vantagem da #473 vem do volume da abertura de NY, que a Asia nao tem).
- #706 nao corre (nenhuma perna passou). Domingo fica sem trades.

## NWOG: capturar o New Week Opening Gap (Claude, chat com o Antonio, 2026-12-06 10:50)
Pedido do Antonio: "ao domingo quero que procure o New Week Opening Gap e use condicoes para tentar capturar esse gap". NWOG (ICT) =
intervalo entre o fecho de sexta (ultimo preco antes do fim de semana) e a abertura de domingo 18:00 NY. Ideia ICT: o NWOG e um iman
que o preco tende a revisitar durante a semana. A #704 (fade cego no domingo a noite, sai 01:55) falhou; aqui o NWOG marca-se ao domingo
e captura-se com CONDICOES na sessao de NY. Gap valido: |gap| >= 0.10 ATR diario. Alvo = fecho de sexta (gap todo fechado). Fixos:
- **#707 nwog-rompe** (corrigido ANTES de correr: so a segunda dava 13 sinais; passa a valer em qualquer dia da semana enquanto o
  NWOG nao tiver sido tocado desde domingo 18:00 ate as 9:30 desse dia): 9:30-11:00 NY, a #473 SO no sentido do NWOG: gap para cima -> so short quando o 1.o fecho de 5m rompe
  o minimo da noite (domingo 18:00 -> segunda 9:30); gap para baixo -> so long no maximo. Stop no extremo do dia desde as 9:30 +-1 tick,
  salta se risco > 0.4 ATR, alvo = fecho de sexta (salta se ja passou), sai 15:55 (cabe na Lucid). Condicao = o mercado confirma a
  direcao do gap ao romper a noite.
- **#708 nwog-semana**: segunda as 9:35 NY (abertura da vela seguinte ao 1.o fecho de 5m), se o NWOG ainda nao foi tocado desde
  domingo 18:00, entra no sentido de o fechar; stop no extremo da semana (desde domingo 18:00) +-1 tick, salta se risco > 0.4 ATR;
  alvo = fecho de sexta; sai sexta 15:55 (fica a semana; NAO serve a Lucid). Condicao = gap ainda aberto na abertura de NY.
- **#709 = #511 + as que PASSAREM** (max 3, mesmo teto). Se nenhuma passar, nao corre.
Resultados NWOG (2019-2026, futuros MNQ). Descritivo: 126 NWOG >= 0.10 ATR em ~400 semanas; 41% fechados antes de segunda 9:30 e 82%
fechados ate ao fim da semana (o iman existe), mas:
- #707 nwog-rompe: REPROVADA 41 trades, -0.182R, t -1.08, win 41%, stop 75 pts (21 stops, 12 alvos, 8 por tempo); ES -0.257R.
- #708 nwog-semana: REPROVADA 44 trades, -0.150R, t -0.50, win 25%, stop 44 pts (33 stops, 11 alvos); ES -0.177R.
- #709 nao corre. Leitura: o gap fecha quase sempre, mas so depois de ir buscar o stop (o preco primeiro afasta-se do NWOG); e ha poucos
  NWOG grandes (0.3/semana): mesmo uma regra boa nunca chegaria as 100 trades.

## Fechar sempre 5 min antes do fecho do mercado (Claude, chat com o Antonio, 2026-12-06 11:20)
Pedido do Antonio (regras da Lucid: tudo fechado ate as 16:45 NY e, nos dias de fecho cedo, antes do fecho): "fechar 5 minutos antes
do mercado fechar, independentemente de onde estiver". Achado: nos dias de fecho cedo do CME (feriados e vesperas: fecho as 13:00 NY)
nao ha vela das 15:55 e o motor (mapa_fim) deixava a trade aberta ate a reabertura seguinte (as vezes o fim de semana inteiro):
17 trades da #473 e 48 da #511 em 2019-2026. MUDANCA AO MOTOR: sr/calendario.py (lista fixa do CME_Equity, 110 dias 2019-2030) +
sr/intraday.tempo()["fecho"] + mapa_fim: o limite de saida passa a min(hora da regra, fecho do dia - 5 min). Dias normais nao mudam
(as pernas intraday ja saem as 15:55, antes das 16:40). O mesmo codigo corre no bot #D6 (live/nas_live.py) e a mesma lista vai para o
TradingView (rg473.pine). Testes com a regra nova (parametros iguais, so a saida nos dias de fecho cedo):
- **#710 = #473 rompe-globex-2l com fecho 5 min antes**. **#711 = #511 com fecho 5 min antes** (mesmas fontes, max 3).
Esperado: diferenca pequena (17/1144 trades); serve para confirmar que nada depende de ficar aberto pelo feriado.
Resultados (2019-2026, futuros MNQ):
- #710 (#473 com fecho 5 min antes): PASSA 1144 trades, +0.184R (antes +0.185R), t 3.53 (antes 3.55), win 39%, stop 62 pts; ES +0.106R.
- #711 (#511 com fecho 5 min antes): PASSA 3403 trades, +0.125R (antes +0.124R), t 5.25 (antes 5.19), +53.3%/ano, pior ano +15.7%,
  pior mes -8.8%, queda -18.8%; ES +0.058R. A vantagem nao dependia de ficar aberto pelos feriados. Regra fica no motor, no bot e no TV.

## TP no fim do quadrado verde (Claude, chat com o Antonio, 2026-12-06 11:20)
Pedido do Antonio: "quero que o fim do quadrado verde seja o take profit". TP fixo a 2R JA testado: #476 = +0.084R, t 2.20, REPROVADA
(corta os dias de tendencia). Duas variantes com UMA mudanca cada (fixas, sem grelha), regra de fecho 5 min antes do fecho ja no motor:
- **#712 rg2l-alvo3**: #473 com TP a 3R (o quadrado verde passa a 3R). Hipotese: a 3R o TP so corta os dias muito grandes (o ganho
  medio das que ganham e ~1.9R), mantendo mais do lucro que o 2R.
- **#713 rg2l-parc2**: #473 com METADE fechada no TP de 2R e stop do resto na entrada (o resto sai as 15:55). Hipotese: o quadrado verde
  e o TP de metade da posicao; segura parte do lucro nos dias como 13-11 sem cortar os dias de tendencia. Nota: metade = 2 MNQ.
Resultados (2019-2026, futuros MNQ; base #710 = #473 com fecho 5 min antes: +0.184R, t 3.53, win 39%, pior ano -5.8%):
- #712 TP 3R: REPROVADA 1144 trades, +0.119R, t 2.76, win 40%, pior ano -8.3% (135 no alvo); ES +0.043R.
- #713 metade no TP 2R + resto BE: PASSA 1144 trades, +0.133R, t 3.12, win 42%, pior ano -10.2% (2019); ES +0.060R.
Leitura: qualquer TP tira lucro a #473 (2R -55%, 3R -35%, metade a 2R -28%); a metade a 2R e a unica que ainda passa.
- **#714 rg2l-alvo5** (2026-12-06 11:30, registado antes de correr): o Antonio quer o TP no fim do quadrado verde e deixou-me escolher
  o nivel. 2R e 3R reprovam porque cortam os dias de tendencia; a 5R o TP so toca nos dias excecionais. AVISO: e o 3.o alvo testado
  (2R, 3R, 5R) na mesma familia -> mais desconfianca; se passar, a vantagem vem quase toda da #473 sem TP.
- #714 TP 5R: PASSA 1144 trades, +0.175R (base #710 +0.184R), t 3.54 (base 3.53), win 40%, pior ano -1.1% (base -5.8%); 49 trades
  no alvo; ES +0.070R. Fica quase igual a #473 e melhora o pior ano: passa a ser a versao do TradingView (quadrado verde = TP 5R).
- **#715 = #511 com a perna rompe-globex-2l trocada por rg2l-alvo5** (registado antes de correr): para o bot #D6 ter a mesma regra.
- #715 (#511 com rg2l-alvo5): PASSA 3403 trades, +0.122R (base #711 +0.125R), t 5.26 (5.25), win 46.5%, +51.9%/ano, pior ano +20.4%
  (antes +15.7%), pior mes -8.8%, queda -18.8%; ES +0.046R. Aplicado: bot #D6 (live/nas_live.py FONTES) e TradingView (rg473.pine = #714).

## Risco de 1% pelo tamanho do stop (Claude, chat com o Antonio, 2026-12-06 11:30)
Pedido do Antonio: "o risco e consoante o stop loss: 1% relativamente ao tamanho do stop". No TradingView o tamanho passa a ser
contratos = floor(1% da conta / (stop em pontos x valor do ponto)); com MNQ (2 USD/ponto) e 50 000 USD: 4 MNQ com stop de 62 pts,
1 MNQ ate 250 pts, e com stop > 250 pts nem 1 MNQ cabe em 1% -> a trade fica de fora (nunca arriscar mais de 1%). O bot #D6 ja faz
1% pelo stop (CFD com tamanho fracionado), por isso nao muda.
- **#716 rg2l-alvo5-mnq = #714 sem as trades com stop > 250 pts** (as que nao cabem em 1 MNQ a 1%). Registado antes de correr.
- #716: PASSA 1136 trades (so 8 de 1144 tinham stop > 250 pts), +0.173R (#714 +0.175R), t 3.49, win 40%, 2.8/semana, stop mediano 61 pts,
  pior ano -1.1%; ES +0.070R. Aplicado no TradingView: contratos pelo stop (1% de 50 000 USD), sem trade se nem 1 MNQ cabe.

## Trades curtas (max 30 min) com win rate alto (Claude, chat com o Antonio, 2026-12-06 11:40)
Pedido do Antonio: trades mais curtas (max meia hora), win rate mais alto, alvo 1:1 a 1:2; motivo: consistencia da Lucid (um dia nao
pode valer demais) e a perda maxima de 2 000 USD. Fixos, sem grelha (o Antonio deu o intervalo 1R-2R; testo 1R e 1.5R, nao 2R porque
o #476 ja mostrou que 2R corta a vantagem):
- **#717 rg2l-30m-1.5r**: entrada da #473; TP 1.5R; sai ao fim de 30 min se nada bateu. Hipotese: o impulso da rutura e mais forte
  nos primeiros minutos; um alvo curto apanha esse impulso com win rate maior.
- **#718 rg2l-30m-1r**: igual com TP 1R (win rate ainda maior, ganho por trade menor).
- **#719 rg-falso-30m**: rutura FALSA do range Globex (fecho de 5m fora e o seguinte de volta para dentro) -> entra contra; stop no extremo
  do dia; TP 1R; max 30 min. Hipotese (SMC/liquidez): quem comprou a rutura fica preso e o stop deles empurra o preco de volta.
Win rate e R/trade SEMPRE reportados. Todas fecham antes das 11:30 NY (servem a Lucid).
Resultados (2019-2026, futuros MNQ; base #716: +0.173R, t 3.49, win 40%):
- #717 TP 1.5R + max 30 min: REPROVADA 1144, +0.029R, t 1.19, win 49.5%, pior ano -14.1% (741 de 1144 sairam por tempo); ES -0.007R.
- #718 TP 1R + max 30 min: REPROVADA 1144, +0.022R, t 0.99, win 51.9%, pior ano -13.7%; ES -0.004R.
- #719 rutura falsa, TP 1R, 30 min: REPROVADA 908, -0.043R, t -1.53, win 48.9%; ES -0.115R (t -3.7: a rutura falsa tende a continuar).
Leitura: em 30 minutos o preco quase nunca chega nem ao stop nem ao alvo; a vantagem da #473 esta em segurar ate a tarde. Trades curtas
sobem a win rate so ate ~50% e matam o lucro.
Nota (2026-12-06 11:45, simulacao da avaliacao Lucid 50K com contratos inteiros de MNQ sobre as trades da #716, sem teste novo):
com risco fixo de 150 USD so entram as trades com stop <= 75 pts (63%); 200 USD -> stop <= 100 pts (80%). As trades de stop pequeno
tem +0.23R vs +0.17R no total (observado agora, NAO registado antes: pode ser sorte). Passa a avaliacao (+3 000 antes de -2 000 EOD):
150 USD 91% (~100 sinais, ~8 meses), 200 USD 77% (~6 meses), 250 USD 62%, 300 USD 47%. TradingView: risco fixo em USD (150 por defeito).

## Stops pequenos em zona protegida e alvos na liquidez obvia (Claude, chat com o Antonio, 2026-12-06 11:55)
Pedido do Antonio: com risco fixo de 150 USD a #716 ficou ~3 meses sem trades (stops > 75 pts desde setembro); quer stops mais pequenos
em zonas protegidas e take profit mais curto em DOL obvios. Mesma entrada da #473 (1.o fecho de 5m fora do range Globex, 9:30-11:00,
1 por dia); o stop passa para tras da VELA DE 5M QUE ROMPEU (o deslocamento que partiu o nivel; mediana ~37 pts vs ~61) +-1 tick;
salta se risco > 0.4 ATR; sai 15:55 (5 min antes do fecho nos dias de fecho cedo). Tres alvos fixos (uma pergunta cada):
- **#720 rg-vela-5r**: TP 5R (so muda o stop face a #714 -> o stop na vela aguenta?).
- **#721 rg-vela-2r**: TP 2R (alvo curto).
- **#722 rg-vela-dol**: TP na liquidez obvia mais proxima no sentido da trade: maximo/minimo da sessao cash de ontem (PDH/PDL) ou da
  semana passada (PWH/PWL); salta se o DOL estiver a menos de 1R (ou nao houver). Hipotese ICT: o preco procura a liquidez acima/abaixo.
Reportar win rate, R/trade, stop mediano, trades/semana e a MAIOR PAUSA sem trades com risco fixo de 150 USD (1 MNQ cabe ate 75 pts).
Resultados (2019-2026, futuros MNQ; base #714: +0.175R, t 3.54, win 40%, stop 62 pts):
- #720 stop na vela + TP 5R: REPROVADA 1476 trades, +0.082R, t 1.55, win 27%, stop 37 pts (72% saem no stop); ES +0.041R.
- #721 stop na vela + TP 2R: REPROVADA 1476, -0.027R, t -0.74, win 35%, pior ano -38%; ES -0.015R.
- #722 stop na vela + TP no DOL: REPROVADA 516, -0.034R, t -0.42, win 28.5%; ES -0.062R.
Leitura: o stop atras da vela de rutura fica dentro do ruido normal da abertura de NY e e varrido 7 em cada 10 vezes; o stop no
extremo do dia (o verdadeiro nivel protegido) e o que da a vantagem a #473. Stops mais pequenos = win rate MAIS BAIXA, nao mais alta.

## Prop firms: reteste do nivel rompido e breakeven (Claude, chat com o Antonio, 2026-12-06 12:05)
Pedido do Antonio: "vamos fazer esses testes todos... quero que esteja tradable em prop firms" (stops pequenos, trades frequentes).
Mudanca ao motor: simular(be=) move o stop para a entrada quando o preco chega a +be*R (conservador na mesma vela); por defeito nada muda.
- **#723 rg-reteste-5r**: depois do 1.o fecho de 5m fora do range Globex (9:30-11:00), ordem limite NO nivel rompido ate as 11:30;
  stop 0.1 ATR do outro lado do nivel (mediana ~28 pts, cabe em 150 USD com 2 MNQ); TP 5R; sai 15:55. Hipotese (ICT/SMC): o nivel
  partido vira suporte/resistencia e o reteste da uma entrada com stop pequeno e protegido pelo nivel.
- **#724 rg-reteste-topo**: igual, TP no extremo do movimento entre a rutura e o reteste (liquidez obvia: o topo/fundo que ficou para
  tras); salta se < 1R.
- **#725 rg2l-alvo5-be1**: #714 (stop no extremo do dia, TP 5R) com stop para a entrada quando chega a +1R. Hipotese: corta perdas
  das ruturas que andam e voltam (bom para o limite de perda das prop firms); custa algumas trades que voltavam a andar.
Resultados (2019-2026, futuros MNQ; base #714: +0.175R, t 3.54, win 40%, 602 de 1144 no stop cheio):
- #723 reteste + stop 0.1 ATR + TP 5R: REPROVADA 1241, +0.025R, t 0.42, win 22%, stop 28 pts (77% no stop); ES -0.013R.
- #724 reteste + TP no topo: REPROVADA 499, -0.105R, t -1.62, win 33.5%; ES -0.180R.
- #725 #714 + breakeven a +1R: PASSA 1144, +0.151R, t 3.43, pior ano -0.2%; perdas cheias (-1R) 473 em vez de 602 (-21%), 243 saem a 0;
  win (R>0) 32% porque os BE contam como nao-ganhos; ES +0.052R. Bom para o limite de perda das prop firms: menos -1R seguidos.

## Stop maximo de 50 pts com RR 1:1, 1:1.5 e 1:2 (Claude, chat com o Antonio, 2026-12-06 13:20)
Pedido do Antonio: estrategia positiva com trades mais curtas, stop maximo 50 pts e RR 1:1 a 1:2 (contas de prop firm). Ja testado e
reprovado neste caminho: stop na vela de rutura (#720-#722), reteste com stop curto (#723-#724), max 30 min (#717-#719), ORB (#400-#401).
AVISO: os tres RR (1, 1.5, 2) foram pedidos pelo Antonio; correr os tres e uma pequena grelha -> o melhor dos tres esta inflacionado.
- **#726/#727/#728 rg-stop50-{1r,1.5r,2r}**: a #473 so nos dias em que o stop (extremo do dia desde as 9:30) fica <= 50 pts, TP 1R /
  1.5R / 2R, sai 15:55. Hipotese: quando a rutura acontece com o preco perto do extremo do dia, o mercado esta em tendencia limpa desde
  a abertura (pouca rejeicao) e o stop curto fica protegido pelo proprio extremo.
- **#729 rg-fvg5m-1.5r**: direcao da #473; depois do sinal, o 1.o FVG de 5m a favor (ate as 11:30) -> limite na borda do gap ate as
  12:00, stop atras da vela 1 do FVG (salta se > 50 pts), TP 1.5R, sai 15:55. Hipotese (o setup do Antonio): entrar no recuo ao
  desequilibrio deixado pelo deslocamento da rutura da um stop pequeno e protegido.
Resultados (2019-2026, futuros MNQ):
- #726 stop <= 50, TP 1R: REPROVADA 437 trades (1.1/sem), +0.047R, t 1.02, win 54%, stop 34 pts, pior ano -14%; ES -0.013R.
- #727 stop <= 50, TP 1.5R: REPROVADA 437, +0.036R, t 0.64, win 45%; ES +0.015R.
- #728 stop <= 50, TP 2R: REPROVADA 437, +0.018R, t 0.28, win 39%; ES +0.018R.
- #729 FVG de 5m depois da rutura, TP 1.5R: REPROVADA 509, -0.032R, t -0.59, win 41%, stop 32 pts; ES -0.028R.
Leitura: com stop <= 50 pts e alvo fixo de 1-2R a vantagem desaparece (todas entre -0.03R e +0.05R); a #473 so ganha porque segura os
dias de tendencia ate a tarde. Total de testes com stop curto/alvo curto na familia #473: 14 (#717-#729), nenhum passou.

## Lucid: varios testes intraday (Claude, chat com o Antonio, 2026-12-06 13:30)
Pedido do Antonio: "lanca multiplos testes para ser tradable na Lucid" (tudo fechado antes das 16:45 NY, stops que caibam no limite
de perda, mais trades e meses mais estaveis). Ja sabido: reversoes (vwap #402, judas #406, rutura falsa #719) perdem no NQ; stop
curto na rutura da noite (#717-#729) perde. Quatro testes fixos:
- **#730 gap-fecha**: gap da abertura cash 0.15-0.6 ATR; se a 1.a vela de 5m anda no sentido de fechar o gap, entra a favor do fecho
  as 9:35; stop atras dessa vela (<= 50 pts); alvo = fecho de ontem (>= 1R); sai 12:00. Hipotese: gaps medios do NQ tendem a fechar
  na 1.a hora quando a abertura ja confirma (Connors/Crabel; diferente de reverter niveis de liquidez).
- **#733 arranque-forte**: opening drive: 9:30-10:00 andou >= 0.3 ATR e fechou no quarto extremo -> entra a favor as 10:00; stop no
  meio do range da meia hora (<= 0.25 ATR e <= 125 pts); TP 2R; sai 15:55. Hipotese: dias com arranque forte e fecho no extremo sao
  dias de tendencia (continuacao, que e o que funciona no NQ).
- **#731 carteira Lucid (so intraday, max 1 aberta)**: rg2l-alvo5 (#714) + rompe-manha-2l + eventos-reacao + rg2l-retoma (as pernas
  intraday da #715). Hipotese: mais trades por semana e meses mais estaveis do que a #716 sozinha, tudo fechado as 15:55.
- **#732 = #731 com max 2 abertas** (a Lucid deixa; o risco por trade baixa para metade na pratica).
Resultados (2019-2026, futuros MNQ):
- #730 gap-fecha: REPROVADA 307, +0.023R, t 0.24, win 34%, stop 27 pts; ES -0.043R.
- #733 arranque-forte: REPROVADA 242 (0.6/sem), +0.137R, t 1.53, win 41%, stop 51 pts; ES -0.071R (nao confirma).
- #731 carteira Lucid max 1: PASSA 1580 (3.9/sem), +0.136R, t 3.42, win 41%, +26.8%/ano, pior ano -0.7%, pior mes -10%; ES +0.032R.
- #732 carteira Lucid max 2: PASSA 1662, +0.141R, t 3.64, win 41%, +29.2%/ano, pior ano +3.1%, pior mes -10%; ES +0.033R.
Leitura: as pernas intraday da #715 juntas dao mais trades e um pouco mais de lucro que a #716 sozinha (+24.5%/ano), tudo fechado as 15:55.

## #731 com win rate >= 65% (Claude, chat com o Antonio, 2026-12-06 14:10)
Pedido do Antonio: "testes em relacao a #731 com trades mais pequenas, minimo de 65% de win rate". Matematica: com stop de 1R, win
rate de 65% so aparece com alvo perto de 0.5R; para dar lucro, as que ganham tem de valer mais que 0.54 x as que perdem. A #731 tem
win 41% e +0.136R. Mesmas 4 pernas, mesmas entradas e stops, max 1 aberta; muda SO a saida (AVISO: 0.5R e 0.75R sao dois niveis do
mesmo parametro):
- **#734 #731 com TP 0.5R** em todas as pernas (sai ao fim do dia se nao bater).
- **#735 #731 com TP 0.75R**.
- **#736 #731 com metade a +0.5R e stop do resto na entrada** (o resto segue a regra normal: TP 5R na rutura Globex, 15:55 nas outras).
  Hipotese: win rate = trades que chegam a +0.5R (~60-65%) sem cortar os dias grandes.
Resultados (2019-2026, futuros MNQ; base #731: win 41%, +0.136R, t 3.42, +26.8%/ano):
- #734 TP 0.5R: REPROVADA 1607, win 64.6%, -0.020R, t -1.21, -4.1%/ano, pior ano -26%; ES -0.037R.
- #735 TP 0.75R: REPROVADA 1597, win 57.5%, +0.008R, t 0.42, +1.7%/ano, pior ano -18.6%; ES -0.048R.
- #736 metade a 0.5R + resto BE: REPROVADA 1596, win 64.7%, +0.011R, t 0.55, +2.3%/ano, pior ano -18.8%; ES -0.023R.
Leitura: a win rate de 65% aparece, mas o lucro desaparece; a vantagem da #731 esta nas trades que andam muito (dias de tendencia).

## #731 com win = trade fechada a >= +1R (Claude, chat com o Antonio, 2026-12-06 14:25)
Regra nova do Antonio: "win so conta trades fechadas com pelo menos 1:1". Com essa contagem a #731 tem 23% de win (#715 21%).
Para 65% de trades >= +1R com stop de 1R a estrategia teria de dar >= +0.3R por trade (o dobro da #731): aviso desde ja que nada
no historico do NQ chega perto. Ronda 1 (4 testes, alvo fixo 1R = cada win e um TP batido; mesmas 4 pernas, max 1 aberta):
- **#737 #731 com TP 1R** (base desta contagem).
- **#738 #737 so em dias de noite comprimida** (range Globex de hoje < mediana dos 20 dias anteriores). Fundamento: compressao
  de volatilidade -> expansao; a rutura de um range pequeno tem mais espaco para andar 1R.
- **#739 #737 so a favor do gap** (abertura das 9:30 do lado da trade face ao fecho de ontem). Fundamento: dias de gap com rutura
  no mesmo sentido sao dias de tendencia (sem fecho do gap contra a trade).
- **#740 #737 so a favor do regime** (long com NQ acima da media de 200 dias ontem, short abaixo). Fundamento: a rutura a favor da
  tendencia maior segue mais vezes.
Resultados ronda 1 (2019-2026; "win" do mix_lab = R > 0; win >= 1R da perna Globex ~44%):
- #737 TP 1R: REPROVADA 1592, win 52.8%, +0.029R, t 1.26, +5.8%/ano, pior ano -15.9%; ES -0.023.
- #738 + noite comprimida: REPROVADA 956, win 52.3%, +0.019R, t 0.64; ES -0.057.
- #739 + a favor do gap: REPROVADA 1125, win 54.8%, +0.056R, t 2.00, +7.9%/ano, pior ano -17.3%; ES +0.001. (melhor da ronda)
- #740 + a favor do regime: REPROVADA 817, win 52.6%, +0.017R, t 0.54.
Por perna na #739: Globex +0.073R (win>=1R 46%), retoma -0.006, eventos -0.005, rompe-manha +0.073 mas so 22% chegam a 1R.
Ronda 2 (base #739; AVISO: ja e a 2.a ronda sobre o mesmo pedido, mais testes = mais desconfianca; #743 vem de olhar para as pernas):
- **#741 #739 so com gap forte** (|gap| >= 0.15 ATR diario). Fundamento: gaps grandes no sentido da rutura = dias de tendencia.
- **#742 #739 + regime** (a favor do gap E da media de 200 dias). Fundamento: os dois filtros de sentido que deram >= 0 juntos.
- **#743 #739 so com as pernas Globex** (rutura + retoma). Fundamento: as pernas que entram depois das 11:00 raramente tem tempo de
  andar 1R antes das 15:55 (18-31% chegam a 1R), o que baixa o win >= 1R por construcao. Regra tirada dos resultados: inflacionada.
- **#744 #739 com a rutura Globex so ate as 10:00** (em vez das 11:00). Fundamento: ruturas na primeira meia hora (opening drive)
  tem mais dia pela frente para chegar a 1R.
Resultados ronda 2:
- #741 gap forte: REPROVADA 801, win 54.9%, +0.052R, t 1.58, +5.3%/ano, pior ano -8.6%; ES +0.020.
- #742 gap + regime: REPROVADA 671, win 52.9%, +0.025R, t 0.68.
- #743 so pernas Globex: REPROVADA 1004, win 54.6%, +0.063R, t 2.07, +7.9%/ano, pior ano -17.1% (inflacionada: regra tirada das pernas).
- #744 rutura so ate 10:00: REPROVADA 974, win 54.7%, +0.046R, t 1.52, pior ano -21.6%.
Leitura (8 testes): com alvo 1R a #731 fica positiva mas fraca (t <= 2.1); trades fechadas a >= +1R nunca passam de ~46%.
65% de wins >= 1R nao existe nesta familia. Parar aqui: mais rondas sobre o mesmo pedido = procurar sorte.

## #745 #731 com TP em todas as trades (Claude, chat com o Antonio, 2026-12-06 15:55)
Pedido do Antonio: "nao quero trades sem take profit, vai sempre ter que ter 1". Na #731 so a rutura Globex tem TP (5R); a rutura da
manha, os eventos e a retoma saem as 15:55. **#745 = #731 com TP 5R tambem nessas 3 pernas** (mesmas entradas e stops, continua a sair
as 15:55 se nao bater; max 1 aberta). Hipotese: quase igual a #731 (poucas trades tardias chegam a 5R), mas cada trade passa a ter
SL e TP definidos na entrada (ordem OCO na prop firm). Um so nivel (5R, o da rutura Globex), sem grelha.
Resultado: #745 PASSA 1580 trades, win 41.3%, +0.143R, t 3.63, +28.3%/ano (antes +26.8%), pior ano -2.5% (antes -0.7%), pior mes -10%;
ES +0.030R; 0 trades sem TP (antes 482), TP batidos 59 (antes 46). Aplicado (pedido do Antonio): bot #D7 (nas_live CARTEIRAS["731"]),
lucid731.pine e FX Replay (lucid731.fxr.js, 486/486 iguais a #745 em 1m).

## Lucid com trades regulares: quanto da #745 cabe em cada conta (Claude, chat com o Antonio, 2026-12-06 23:45)
Pedido do Antonio: "uma estrategia que funcione com as regras da prop firm, com trades regulares e nao 1 por mes". Facto: com 200 USD
de risco e 1 MNQ (2 USD/pt) so cabem stops <= 100 pts; a #745 tem stop mediano 153 pts em 2026 (25% cabem) e 187 pts desde set-2026
(7 de 47). Os 14 testes de stop curto no NQ (#717-#729) e os ICT/reversoes falharam, por isso esta ronda NAO inventa entradas novas:
mede a mesma #745 (entradas, stops e TP 5R iguais, max 1 aberta) com o dinheiro real de cada conta Lucid Flex (alvo, perda maxima EOD
com tranca no saldo inicial +100, consistencia 50%, contratos inteiros = floor(risco / (stop x USD/pt)), salta se nem 1 cabe).
Risco por trade = 10% da perda maxima (regra fixa usada desde a #716). AVISO: #746-#748 sao 3 niveis do mesmo parametro (tamanho da conta).
- **#746 Lucid 50K NQ**: MNQ, risco 200 USD (stop <= 100 pts), alvo 3 000, perda maxima 2 000.
- **#747 Lucid 100K NQ**: MNQ, risco 300 USD (stop <= 150 pts), alvo 6 000, perda maxima 3 000.
- **#748 Lucid 150K NQ**: MNQ, risco 450 USD (stop <= 225 pts), alvo 9 000, perda maxima 4 500.
- **#749 Lucid 50K MES**: a #745 no ES (micro S&P, 5 USD/pt), risco 200 USD (stop ES <= 40 pts). Fundamento: o S&P mexe ~metade
  do NQ em dolares por contrato, por isso cabem mais trades; o ES ja confirmava a #745 (+0.030R). NOTA: o Antonio disse que nao quer ES;
  fica so como medida.
Reportar por conta: % de avaliacoes passadas (inicios em 2019-2025 e so 2025-2026), semanas ate passar, trades por semana em 2025-26.
Resultados (lucid_sim.py; avaliacoes a comecar em cada 2.a trade; "2025-2026 100%" so conta as que ja acabaram = enviesado para cima):
- #746 50K NQ, 200 USD (stop <= 100): entram 73% dos sinais (2.8/sem) em 2019-26, 43% (1.6/sem) em 2025-26, 15% (0.5/sem) desde set-2026;
  passa 80% (inicios 2019-2025), ~24 semanas, ~69 trades.
- #747 100K NQ, 300 USD (stop <= 150): 89% / 68% (2.5/sem) / 34% (1.2/sem); passa 86%, ~30 semanas.
- #748 150K NQ, 450 USD (stop <= 225): 98% / 91% (3.4/sem) / 74% (2.7/sem, win 51%); passa 81%, ~26 semanas, ~98 trades, ~890 USD/mes em 2025-26.
- #748b 150K com perda maxima 3 600 (uma fonte diz que a Lucid baixou a do 150K), 360 USD (stop <= 180): 93% / 78% / 43% (1.5/sem); passa 84%, ~41 semanas.
- #749 50K MES, 200 USD (stop ES <= 40): 95% / 91% / 81% (3.3/sem), mas a #745 no ES vale pouco (+0.040R 2019-26): passa so 36%.
Leitura: o problema das poucas trades e o tamanho minimo do contrato (1 MNQ) face a volatilidade de 2025-26, nao a estrategia. A conta
150K (perda maxima 4 500) volta a dar ~3 trades/semana com a mesma #745 e a mesma probabilidade de passar. Falta confirmar a perda
maxima atual do 150K na Lucid (4 500 ou 3 600).

## Scalps a favor de um dia de tendencia ja confirmado (Claude, chat com o Antonio, 2026-12-07 00:15)
Pedido do Antonio: "testes para apanhar mais scalps com uma boa win rate e um bom profit". Historico honesto: no NQ falharam os stops
curtos na rutura da noite (#717-#729), as reversoes (vwap #402, varrimentos ICT #406/#407, rutura falsa #719) e o reteste do nivel
(#723-#724). Familia NOVA: nao se entra na rutura, entra-se nos RECUOS a media de 5m DEPOIS de o dia mostrar direcao (a vantagem da
#745 esta nos dias de tendencia; quem segue a tendencia acrescenta nos recuos). Mecanica comum (parametros fixos):
- vela de 5m fechada que tocou a EMA20 de 5m (long: minimo <= EMA) e fechou do lado da tendencia acima da EMA e acima da abertura
  (vela de rejeicao); entra na abertura seguinte; stop no extremo dessa vela -/+ 1 tick; salta se o stop > 0.1 ATR diario (cabe na
  Lucid: ~40-70 pts em 2025-26); TP 1R; sai ao fim de 45 min ou as 15:55; ate 3 por dia, uma de cada vez.
- **#750 recuo-globex**: direcao = 1.o fecho de 5m fora do range Globex entre 9:30 e 11:00 (a rutura da #745); recuos dai ate as 13:00.
- **#751 recuo-arranque**: direcao = 9:30->10:00 andou >= 0.15 ATR (abertura forte); recuos 10:00-12:00.
- **#752 recuo-tarde**: direcao = 9:30->13:30 andou >= 0.3 ATR (dia de tendencia); recuos 13:30-15:30. Fundamento: momentum
  intraday (Gao, Han, Li e Zhou 2018: o dia tende a acabar na direcao em que esta).
- **#753 recuo-globex-1**: #750 so com o 1.o recuo do dia (o recuo classico de maior qualidade). AVISO: mesmo mecanismo do #750 com
  outro maximo por dia.
Reportar: win rate, R/trade, t, trades/semana, %/ano, %/mes, pior/melhor mes, meses positivos, stop mediano e se cabe em 200 USD.
Resultados (2019-2026, futuros MNQ com custos; todas REPROVADAS):
- #750 recuo-globex: 2202 trades (5.3/sem), win 48.4%, -0.107R, t -5.09, stop 17 pts, pior ano -46%; ES -0.145R.
- #751 recuo-arranque: 890 (2.2/sem), win 46.2%, -0.143R, t -4.28, stop 18 pts; ES -0.181R.
- #752 recuo-tarde: 1268 (3.1/sem), win 50.9%, -0.063R, t -2.28, stop 15 pts; so 2021-22 positivos; ES -0.220R.
- #753 recuo-globex-1: 1144 (2.8/sem), win 47.0%, -0.135R, t -4.60, stop 17.5 pts; ES -0.145R.
Leitura: com stops de 15-18 pts o custo (~1.1 pts ida e volta) come ~0.07R por trade e o win rate a 1R fica abaixo de 50%: mesmo
nos dias de tendencia, o recuo curto no NQ e ruido. Total de testes de scalp/stop curto no NQ: 18 (#717-#729, #750-#753), 0 passaram.

## Prop firm: SL curto e TP de 100 pontos em varrimentos de liquidez (Claude, chat com o Antonio, 2026-12-07 13:30)
Pedido do Antonio: "uma estrategia compativel com as regras (prop firm), com poucos pontos de SL e 100 pontos de TP, tipo 1:1 / 1:2".
Geometria FIXA em pontos (nao em R): SL 50 pts e TP 100 pts (1:2) -> 200 USD de risco = 2 MNQ na Lucid 50K; cabe sempre.
O que ja falhou e NAO se repete: stops curtos na rutura da noite (#717-#729, inclui stop <= 50 com 1/1.5/2R), recuos a EMA20 (#750-#753),
rutura falsa do range Globex (#719), rutura da Asia em Londres (#470, -0.043R: a rutura NAO segue -> testar o contrario).
Familia: VARRIMENTO de um nivel de liquidez obvio (o stop hunt do setup do Antonio): vela de 5m fechada que passa o nivel com a wick e
FECHA de volta para dentro -> entra contra o varrimento na abertura seguinte. O SL (entrada -/+ 50) tem de ficar para la da wick
(se a wick esta a mais de 50 pts da entrada, salta). 1 trade por dia (regra do Antonio); o 1.o toque decide: se a 1.a vela de 5m que
passa o nivel fecha fora (rutura a serio), esse lado fica invalido no dia. Custos MNQ do motor (~1.1 pts ida e volta = 0.02R).
- **#754 varre-pdhl-100**: niveis = maximo/minimo da sessao cash de ONTEM (PDH/PDL, 9:30-16:00); janela 9:30-12:00 NY; sai 15:55.
- **#755 varre-asia-londres-100**: niveis = maximo/minimo da Asia (18:00-2:00 NY do mesmo dia de negociacao); janela 2:00-5:00 NY
  (abertura de Londres, a "Judas swing" do ICT); sai 15:55. Fundamento extra: a rutura da Asia em Londres nao segue (#470).
- **#756 varre-ny-asia-100**: niveis = maximo/minimo da sessao cash de NY desse dia; janela 20:00-23:00 NY (a sessao das 01:00 de
  Lisboa do Antonio); sai as 9:25 NY do dia seguinte (antes da abertura cash; tudo dentro do mesmo dia de negociacao da Lucid).
- (motor) No ES (confirmacao) os pontos escalam 0.28x (o ES anda ~1/3.5 dos pontos do NQ); no NQ ficam 50/100.
- **#757 varre-pdhl-100-1r**: #754 com SL 100 e TP 100 (1:1; 200 USD = 1 MNQ). AVISO: mesmo mecanismo do #754, so muda o SL
  (o Antonio pediu 1:1 e 1:2); fica para ver o efeito no win rate.
Reportar: win rate, R/trade, t, trades/semana, %/ano, %/mes, pior/melhor mes, meses positivos, consistencia e a pontuacao prop firm.
Resultados (2019-2026, futuros MNQ com custos; todas REPROVADAS; pontuacao prop firm de sr/prop.py):
- #754 varre-pdhl-100: 412 trades (1.0/sem), win 38.6%, -0.009R, t -0.15, pior ano -15.1%, pior mes -4.9%; ES -0.069R. Prop 30/100.
- #755 varre-asia-londres-100: 717 (1.7/sem), win 35.1%, -0.031R, t -0.62, pior ano -22.5%, pior mes -11.2%; ES -0.090R. Prop 30/100.
- #756 varre-ny-asia-100: 175 (0.4/sem), win 40.0%, +0.030R, t 0.31, pior ano -8.5%; ES -0.007R. Prop 48/100 (passa 11% das avaliacoes).
- #757 varre-pdhl-100-1r (1:1): 485 (1.2/sem), win 48.2%, -0.017R, t -0.44, pior ano -15.5%; ES -0.008R. Prop 30/100.
Leitura: o varrimento de PDH/PDL, da Asia em Londres e do range de NY a noite, com SL/TP fixos (50/100 ou 100/100), e moeda ao ar
(~0R; a 1:2 o win rate fica a 35-40%, a 1:1 a 48%, abaixo dos ~51% para empatar com custos). Total de testes de stop curto/scalp no NQ:
22 (#717-#729, #750-#757), 0 passaram. O "stop hunt" isolado nao chega: a vantagem que existe esta na rutura da noite com stop
estrutural (#745), que e o que a pontuacao prop firm poe no topo (57/100, limitada pelo tamanho dos stops em 2025-26).

## Pontuacao prop firm 0-100 em todos os testes (Claude, chat com o Antonio, 2026-12-07)
Pedido do Antonio: "quero que em todos os testes exista compativel com propfirms e tenha de 0 a 100 e explique o porque".
sr/prop.py (conta de referencia Lucid Flex 50K, MNQ, 200 USD por trade): cabe no risco 25 + passa a avaliacao 20 + tempo ate passar 10
+ trades regulares 15 + fecha no dia 10 + aguenta a perda maxima 10 + SL e TP na entrada 10. Tetos: R medio <= 0 -> max 30; reprovada
no criterio oficial ou passa < 50% das avaliacoes -> max 49. >= 75 compativel, 50-74 com reservas, < 50 nao compativel.
Ligado ao relatorio.py (Telegram), ranking.py (coluna "Prop" e porque no Top) e ao painel. Melhores hoje: #745 57, #716 55, #714 54.

## Bot prop firm: #745 com trades curtas (Claude, chat com o Antonio, 2026-12-07 14:00)
Pedido do Antonio: "um bot tradable em prop firms sem quebrar nenhuma regra, profitable dentro dessas linhas; nao quero trades longas,
sem TP; 1% de risco numa 50k funded" (= 500 USD por trade, 1 MNQ cabe com stop <= 250 pts; perda maxima Lucid 50K = 2 000 = 4 perdas).
Leitura "trades longas" = mais de 2 horas (escolha do Claude, dita ao Antonio). Facto ANTES de correr: na #745 as trades que acabam em
<= 2h dao -0.75R (636) e as > 2h +0.75R (944): corta-las tende a matar a vantagem. Testa-se na mesma, com UMA mudanca de cada vez.
- **#758 lucid-2h**: #745 (mesmas 4 pernas, entradas, stops, TP 5R, max 1 aberta) com saida forcada 120 min depois da entrada.
- **#759 lucid-2h-tp2**: #758 com TP 2R em vez de 5R (um alvo que cabe em 2 horas). AVISO: variante do #758 (so muda o TP).
Para cada um: metricas do costume + pontuacao prop firm a 200 USD (sr/prop.py) e avaliacao/funded a 500 USD (1%, lucid_sim.py).
Resultados (2019-2026, MNQ com custos; ambos REPROVADOS):
- #758 lucid-2h: 1606 trades (3.9/sem), win 45.3%, +0.077R, t 2.52, +15.5%/ano, pior ano -5.2%, pior mes -8.1%; ES -0.007R.
  Por perna: so a rutura Globex aguenta o corte (+0.118R, t 3.00); manha, eventos e retoma ficam ~0. Prop 49/100 a 200 USD
  (passa 92% mas ~38 semanas); a 500 USD passa 34%.
- #759 lucid-2h-tp2: 1607, win 46.4%, +0.046R, t 1.78, +9.3%/ano, pior ano -14.0%; ES -0.007R. Prop 46/100; a 500 USD passa 43%.
- #745 (referencia) a 500 USD (1% de 50K): passa so 39% das avaliacoes (sem vantagem ~10-40%): 4 perdas seguidas rebentam os 2 000.
Leitura: cortar a 2h tira metade da vantagem (+0.143R -> +0.077R) e o TP 2R tira mais. A 1% numa 50K (500 USD = 4R ate rebentar)
nenhuma estrategia com win rate ~40-45% sobrevive: o colchao tem de ser ~10R (200 USD na 50K, ou ~450 USD numa 150K).

## Fornada de 10 testes prop firm (Claude, chat com o Antonio, 2026-12-07 19:00)
Pedido do Antonio: "fornada de 10 testes de estrategia para propfirm; algo profitable com bom winrate e profit, que nao fuja das regras".
Regras comuns (TODAS fixas antes de correr): tudo dentro de UM dia de negociacao do CME (18:00 -> 16:45 NY; a Lucid so obriga a fechar
ate as 16:45, por isso a sessao Globex 18:00 -> 9:25 conta como intraday); SL e TP definidos na entrada (OCO); stop <= 100 pts no NQ
(200 USD = 1 MNQ na Lucid 50K; no ES 28 pts): stops estruturais maiores SALTAM a trade, stops em ATR ficam min(k x ATR, 100 pts).
O que ja falhou e NAO se repete: stops curtos na rutura da noite (#717-#729), recuos a EMA20 (#750-#753), varrimentos com SL/TP fixos
(#754-#757), Silver Bullet/Judas, gap fill (#730), opening drive (#733), IB e rutura da tarde (#338/#339), momentum da ultima meia hora
(#417). Esta fornada vai buscar efeitos de CALENDARIO e de FLUXO conhecidos (que ja davam sinal no NQ mas seguravam posicoes fora do
dia) e a confirmacao entre mercados (ES), ajustados ao formato prop firm. AVISO: ~770 testes no NQ; mais testes = mais desconfianca.
- **#760 smt-globex** (ICT SMT): 9:30-11:00, vela de 5m do NQ passa o maximo (minimo) da sessao Globex e FECHA de volta para dentro,
  e o ES NAO passou o seu maximo (minimo) Globex desde as 9:30 -> entra contra na abertura seguinte; stop no extremo do dia desde as
  9:30 +-1 tick (salta se > 100 pts); TP 2R; sai 15:55; 1 por dia. Fundamento: divergencia entre indices correlacionados num nivel de
  liquidez = varrimento sem participacao do mercado inteiro (falha de confirmacao, Dow/Murphy; o SMT do ICT).
- **#761 rg-es-confirma**: a perna rg2l-alvo5 da #745 (rutura Globex com regime, TP 5R) so quando o ES tambem ja fechou (fecho de 1m)
  para la do SEU nivel Globex no mesmo sentido nesse dia; stop > 100 pts salta. Fundamento: rutura confirmada pelos dois indices =
  fluxo amplo (o contrario do SMT); deve cortar falsas ruturas e subir o win rate.
- **#762 tom-dia**: viragem do mes (ultimo dia de bolsa + 3 primeiros): long 9:30 -> 15:55, stop min(0.25 ATR, 100 pts), TP 1R.
  Fundamento: Ariel 1987 / Lakonishok-Smidt 1988 (entradas de salarios e fundos de pensoes); a tom-curto ja era positiva (+0.31R, t 1.5)
  mas segurava dias.
- **#763 tom-noite**: as noites Globex que levam aos mesmos dias (18:00 -> 9:25), long, stop min(0.25 ATR, 100), TP 1R. Fundamento: o
  mesmo fluxo, na parte da sessao onde o NQ costuma ganhar (deriva da noite).
- **#764 ibs-noite**: dia cash fechou no quinto de baixo do range 9:30-16:00 (IBS < 0.2) com regime de alta -> long na reabertura das
  18:00, sai 9:25, stop min(0.25 ATR, 100), TP 1R. Fundamento: o IBS baixo e a vantagem mais forte do NQ (perna da #474), mas entrava as
  16:00 e segurava ate ao dia seguinte (nao cabe na Lucid); aqui junta-se a deriva da noite e fica dentro do dia de negociacao.
- **#765 dia-pos-queda**: ontem o fecho das 16:00 caiu >= 0.5 ATR face ao de anteontem, regime de alta ontem -> long 9:30 -> 15:55,
  stop min(0.25 ATR, 100), TP 1R. Fundamento: reversao de curto prazo depois de quedas grandes em tendencia de alta (as compras de
  queda C22 eram positivas mas com stops diarios enormes).
- **#766 noite-recuo**: regime de alta; noite Globex 18:00-8:00: o 1.o fecho de 5m >= 0.15 ATR abaixo da abertura das 18:00 -> long
  na abertura seguinte; TP = abertura das 18:00 (volta ao valor); stop min(0.25 ATR, 100); sai 9:25; 1 por noite. Fundamento: a noite
  tem pouca liquidez e deriva de alta: quedas sem noticia tendem a ser recuperadas (premio de fornecer liquidez; win rate alto por
  construcao, TP ~0.6R).
- **#767 fecho-forte-noite** (contraste do #764): IBS > 0.8 com regime -> long 18:00 -> 9:25, stop min(0.25 ATR, 100), TP 1R.
  Fundamento: se o fecho forte continua de noite, o efeito e momentum e nao reversao; mede qual dos dois existe.
- **#768 opex-semana**: semana (seg-sex) da expiracao mensal de opcoes (3.a sexta), regime de alta ontem -> long 9:30 -> 15:55, stop
  min(0.25 ATR, 100), TP 1R. Fundamento: Stivers e Sun 2013 / Ni, Pearson e Poteshman 2005: retornos mais altos na semana de opex
  (cobertura de dealers longos em gamma prende o preco e o vies e de alta).
- **#769 carteira prop** (fixada AGORA, antes de ver as pernas): #761 + #762 + #764 + #766 + #768 (as que tem fundamento em fluxo ou
  calendario documentado), mix_lab, max 1 aberta. Hipotese: pernas em horas diferentes (manha cash, noite) dao ~3 trades/semana.
Reportar em cada um: win rate, profit total, %/ano, %/mes, pior/melhor mes, meses positivos, consistencia, stop mediano e a nota prop firm
0-100 com o porque (sr/prop.py).
Resultados (2019-2026, futuros MNQ com custos; nota prop firm de sr/prop.py, Lucid 50K a 200 USD):
- #760 smt-globex: REPROVADA 658 (1.6/sem), win 33%, -0.085R, t -1.56, pior ano -33.5%; ES -0.174R. Prop 30.
- #761 rg-es-confirma: **PASSA** 449 (1.1/sem), win 40.1%, +0.252R, t 3.04, +14.2%/ano, pior ano -5.2% (2020), pior mes -6.1%,
  56% meses positivos (MEDIA), stop 52 pts (76 nos ultimos 12 meses); ES +0.110R (t 1.65). Prop **68/100** (com reservas: passa 97%
  das avaliacoes, mas ~60 semanas ate passar, 0.6 trades/semana nos ultimos 12 meses, pior queda 11.8R > 10R da perda maxima).
  Robustez: t semanal 3.10, sem 2020 t 3.31, 1.a metade +0.233R (t 1.99), 2.a +0.271R (t 2.30), custos x2 +0.224R (t 2.70).
  CONTROLO (feito depois, para saber o que o filtro do ES vale): a mesma perna so com stop <= 100 pts, sem o ES: 906 trades, win 38.7%,
  +0.206R, t 3.53. O ES sobe pouco o R por trade e o win rate e corta metade das trades: a vantagem esta na rutura Globex com stop
  curto estrutural, nao no SMT/confirmacao.
- #762 tom-dia: REPROVADA 378, win 52.1%, +0.040R, t 0.80; ES -0.054R. Prop 49.
- #763 tom-noite: REPROVADA 378, win 50.3%, -0.014R, t -0.30; ES -0.089R. Prop 30. (1.a corrida deu 0 trades: bug de unidades de
  tempo entre tday e dia, corrigido antes de correr de novo; regras iguais.)
- #764 ibs-noite: REPROVADA 233 (0.6/sem), win 55.4%, +0.118R, t 1.92, pior ano -1.8%, pior mes -2.4%; ES +0.005R. Prop 49.
- #765 dia-pos-queda: REPROVADA 259, win 52.9%, +0.047R, t 0.77; ES -0.032R. Prop 49.
- #766 noite-recuo: REPROVADA 723 (2.0/sem), win 59.1%, +0.037R, t 1.22, pior ano -10.9%; ES -0.003R. Prop 49.
- #767 fecho-forte-noite: REPROVADA 462, win 53.9%, +0.066R, t 1.62, pior ano -1.4%; ES -0.010R. Prop 49.
- #768 opex-semana: REPROVADA 330, win 45.5%, -0.121R, t -2.23; ES -0.179R. Prop 30.
- #769 carteira prop: REPROVADA 1920 (4.7/sem), win 51.6%, +0.062R, t 2.43, +14.9%/ano, pior ano +2.9%, pior mes -8.4%, 61.5% meses
  positivos; ES -0.014R. Prop 49 (passa 64%, pior queda 24R). A #768 (-0.121R) puxa a carteira para baixo.
Leitura: so 1 de 10 passa e e a rutura Globex de sempre com stop <= 100 pts. Os efeitos de calendario (viragem do mes, opex) e as
noites (IBS, recuo, fecho forte) ficam entre -0.12R e +0.12R: ~0 com win 50-59%. Proximo passo com fundamento: a perna Globex com
stop <= 100 pts (controlo, t 3.53, 2.2/sem em 2019-26) como base prop, e atacar o que lhe tira nota: trades/semana em 2025-26 e a queda
de 12R (ex.: paragem diaria/mensal).

## #770 #761 com TP no DOL (Claude, chat com o Antonio, 2026-12-07 19:45)
Pedido do Antonio: "nao quero 1:5 fixo e fechar onde fechar; quero DOLs, os take profits tem de ter um porque de estarem la".
Ja testado: #722 = TP no DOL mas com o stop atras da vela de rutura (-0.034R; o stop curto e que matava). Aqui o stop continua o da
#761 (extremo do dia, o nivel protegido) e so muda o alvo.
- **#770 rg-es-dol**: sinais da #761 (rutura Globex 9:30-11:00, ES a confirmar, stop no extremo do dia <= 100 pts e <= 0.4 ATR);
  TP = a liquidez obvia mais proxima no sentido da trade a pelo menos 1R: long -> maximo da sessao cash de ontem (PDH) ou da semana
  passada (PWH); short -> PDL ou PWL. Se nenhuma estiver a >= 1R (ja foram todas tomadas), nao ha trade. Sai 15:55 se nao bater.
  Hipotese (ICT): depois de tomar a liquidez da noite, o preco procura a liquidez seguinte (o "draw on liquidity"); o alvo fica onde
  ha ordens paradas e nao a uma distancia arbitraria. Um so nivel de regra (>= 1R), sem grelha. Base: #761 (+0.252R, t 3.04, win 40%).
Resultado #770 (2019-2026, MNQ com custos): REPROVADA 116 trades (0.3/sem), win 32.8%, -0.080R, t -0.56, pior ano -7.7%, 30% meses
positivos (IRREGULAR); ES -0.130R. 27 no alvo, 71 no stop, 18 as 15:55. Prop 30/100 (sem vantagem). Dos 450 sinais da #761, em 246 o
PDH/PWH (PDL/PWL) ja tinha sido tomado antes da entrada (a rutura da noite costuma passar a liquidez de ontem) e em 87 estava a < 1R.
Leitura: nos dias que sobram o alvo fica perto e a rutura nao chega la mais vezes que o stop; o lucro da #761 vem dos dias de
tendencia que andam muito para la do DOL de ontem. A #761 nos scripts fica com TP 5R.

## TP com sentido para a #761 (Claude, chat com o Antonio, 2026-12-07 20:00)
Pedido do Antonio: "arranja forma de uma estrategia bater um TP que tenha sentido" (depois do #770: DOL de ontem/semana REPROVADO, ja
tomado em 55% dos sinais). Mesmas entradas e stops da #761 (rutura Globex 9:30-11:00, ES a confirmar, stop no extremo do dia <= 100 pts
e <= 0.4 ATR), so muda a saida; tudo sai as 15:55 se nao bater. Registado antes de correr; 4 testes, sem grelha:
- **#771 rg-es-mm** (measured move): TP = nivel rompido +- o tamanho do range da noite (long: maximo Globex + (maximo - minimo)).
  Salta se ficar a < 1R da entrada. Fundamento: depois de uma consolidacao, a expansao costuma andar ~o tamanho do range (projecao
  classica de rutura de range; o range da noite e a "caixa" que o mercado construiu).
- **#772 rg-es-dol3** (liquidez mais longe): TP = a 1.a liquidez POR TOMAR a >= 1R entre: maximo/minimo da sessao cash de ontem,
  dos ultimos 3 dias, da semana passada e do mes passado. Salta se nenhuma. Fundamento: o #770 falhou porque o DOL de ontem ja tinha
  sido tomado pela rutura; a liquidez seguinte (3 dias / semana / mes) e onde estao as ordens paradas que ainda nao foram apanhadas.
- **#773 rg-es-dol3-meia**: entradas do #772; METADE fecha no DOL e o stop do resto passa para a entrada; o resto tem TP 5R (15:55).
  Fundamento: o TP principal fica no DOL (com motivo) e o resto continua a apanhar os dias de tendencia, que e onde a #761 ganha.
  Motor: sr/intraday.simular passa a aceitar um 7.o campo no sinal = preco da saida parcial (por trade).
- **#774 rg-dol3-meia** = #773 sem o filtro do ES (a base com mais trades: o controlo da #761 tinha 906 trades e t 3.53).
Resultados #771-#774 (2019-2026, MNQ com custos; base #761: +0.252R, t 3.04, 449 trades):
- #771 measured move: REPROVADA 403 (1.0/sem), win 42.4%, +0.197R, t 2.54, +9.9%/ano, pior ano -9.4% (2020); 110 no alvo (27%); ES +0.121R. Prop 49.
- #772 DOL por tomar (ontem/3 dias/semana/mes): REPROVADA 337 (0.8/sem), win 39.8%, +0.184R, t 2.00; 54 no alvo (16%); ES +0.095R. Prop 49.
- #773 metade no DOL + resto TP 5R: REPROVADA 337, win 40.4%, +0.221R, t 2.43, pior ano -6.0%; ES +0.078R. Prop 49.
- #774 = #773 sem o ES: **PASSA** 683 (1.7/sem), win 40.3%, +0.198R, t 3.11, +16.9%/ano, pior ano -7.5% (2019), pior mes -6.0%, 54% meses
  positivos (IRREGULAR); ES +0.058R. 109 trades (16%) fecham metade no DOL. Prop **70/100** (1.o do ranking prop firm; falta tempo ate
  passar ~50 semanas, 0.9 trades/semana no ultimo ano, pior queda 19.6R). Robustez: t semanal 3.22, sem 2020 3.17, 1.a metade t 1.80,
  2.a metade t 2.58, custos x2 t 2.70; 2022 faz +50.6% de +135%.
Leitura: um TP com motivo so e batido em 16-27% das trades desta rutura: ou o dia e de tendencia e passa o DOL, ou volta ao stop.
O DOL serve como saida de METADE; o lucro continua a vir das trades que correm ate as 15:55. AVISO: 4 variantes da mesma saida
(#770-#774, 5 com o #770) -> a que passa esta escolhida entre varias; so a demo/replay prova.

## Passar a conta mais depressa (Claude, chat com o Antonio, 2026-12-07 21:10)
Pedido do Antonio: "52 semanas para passar uma conta e crazy, faz mais testes". Conta: alvo 3 000 USD = 15R a 200 USD por trade.
Semanas ate passar ~ 15R / (R por trade x trades por semana). A #774 faz ~0.2R x 1.7/sem = 0.34R/sem (0.9/sem no ultimo ano).
So ha 3 alavancas: mais trades com vantagem, mais R por trade, ou mais risco por trade (que gasta o colchao de 10R mais depressa).
Registado antes de correr, sem grelha de parametros de estrategia:
- **#775 carteira prop rapida**: #774 + as outras 3 pernas intraday da #745 (rutura da manha 11:00-14:00, emprego/FOMC, retoma da
  rutura Globex), todas so com stop <= 100 pts e TP 5R; max 1 aberta. Fundamento: as pernas ja passaram juntas (#731/#745, t 3.4-3.6)
  e entram em horas/dias em que a #774 nao tem trade -> mais trades por semana com a mesma familia de vantagem.
- **#776 = #775 com o TP de metade no DOL em todas as pernas** (mesma regra da #774: 1.a liquidez por tomar a >= 1R; sem DOL nao
  entra; resto TP 5R). Fundamento: o pedido de TP com motivo aplicado a carteira inteira.
- **#777 tamanho do risco** (simulacao da conta, nao muda a estrategia): a melhor entre #774/#775/#776 pelo criterio oficial, com
  200, 300 e 400 USD por trade na Lucid 50K (perda maxima 2 000): % de avaliacoes passadas e semanas ate passar. AVISO: 3 niveis do
  mesmo parametro; e uma medida de compromisso (velocidade vs. rebentar), nao uma otimizacao.
Resultados #775-#777 (2019-2026, MNQ com custos):
- #775 #774 + 3 pernas da #745 (stop <= 100, TP 5R), max 1: PASSA 965 (2.4/sem), win 41.6%, +0.188R, t 3.61, +22.6%/ano, pior ano
  -11.3%, pior mes -7.8%, 58.5% meses positivos (MEDIA); ES +0.024R. Prop 71 (passa 74%, ~31 semanas). Pernas: retoma +0.314R (151),
  eventos +0.138R (41), rutura da manha +0.012R (109).
- #776 = #775 com metade no DOL em todas as pernas: PASSA 887 (2.2/sem), win 41.8%, +0.205R, t 3.75, +22.8%/ano, pior ano -5.4%,
  pior mes -7.7%, 56.4% meses positivos (MEDIA); ES +0.023R. Prop 70 (passa 73%, ~32 semanas). Retoma com DOL +0.471R (117).
- #777 tamanho do risco na Lucid 50K (passa % / semanas medianas ate passar): #774 200 USD 91%/50, 300 USD 57%/13, 400 USD 47%/7;
  #776 200 USD 73%/32, 300 USD 69%/14, 400 USD 60%/9.
Leitura: juntar as pernas corta o tempo ate passar de ~50 para ~32 semanas; o resto so vem do risco. Com a #776 a 300 USD por trade
(~6.7R de colchao) passa-se em ~14 semanas e a % de passar quase nao cai (73% -> 69%). ES fraco nas carteiras (+0.02R, t 0.5).

## #776 com win rate >= 60% (Claude, chat com o Antonio, 2026-12-07 21:25)
Pedido do Antonio: "41% de winrate e horrivel, quero pelo menos 60, continua com estes". Facto antes de correr: com stop de 1R,
win >= 60% so aparece com uma saida perto da entrada; na #731 a metade a +0.5R deu 64.7% de win mas +0.011R (#736). Aqui a base
tem stops <= 100 pts e TP de metade no DOL (mais vantagem por trade: +0.205R), por isso pode sobrar lucro. Mesmas 4 pernas, entradas
e stops da #776, max 1 aberta; muda so a saida (registado antes de correr, sem grelha; reportar win R>0 E win >= +1R, a regra do Antonio):
- **#778**: metade fecha a +0.5R e o stop do resto passa para a entrada; o resto tem TP no DOL (a liquidez por tomar da #776).
- **#779**: metade a +0.5R e resto na entrada como #778, mas o resto tem TP 5R (deixa correr os dias de tendencia).
- **#780** = #778 so nos dias a favor do gap (abertura das 9:30 do lado da trade face ao fecho de ontem; o filtro com mais win no #739).
Resultados #778-#780 (2019-2026, MNQ com custos; base #776: win 41.8%, +0.205R, t 3.75, +22.8%/ano):
- #778 metade +0.5R, resto BE, TP no DOL: REPROVADA 888, win 68.2% (>= +1R: 10.6%), +0.039R, t 1.43, +4.3%/ano, pior ano -12.6%; ES -0.024R.
- #779 metade +0.5R, resto BE, TP 5R: REPROVADA 888, win 68.2% (>= +1R: 10.6%), +0.053R, t 1.87, +5.9%/ano, pior ano -10.4%; ES -0.022R.
- #780 = #778 a favor do gap: REPROVADA 636, win 70.9% (>= +1R: 11.0%), +0.069R, t 2.10, +5.4%/ano, pior ano -8.0%; ES +0.005R.
Leitura: o win rate de 60-70% aparece (metade a +0.5R), mas o lucro cai 75-80% e nenhuma passa. Igual ao #734-#736: a vantagem
desta familia esta nas trades que correm; tirar metade cedo paga o win rate com o lucro.
Passar a Lucid 50K em <= 4 semanas (pedido do Antonio, 2026-12-07 21:24; simulacao, nao e teste de estrategia): % de avaliacoes que
passam ate 4 semanas / % que rebentam: #776 200 USD 0%/26%, 300 USD 7%/29%, 500 USD 14%/50%, 750 USD 17%/63%, 1000 USD 16%/68%;
#779 (win 68%) 300 USD 0%, 500 USD 2%, 1000 USD 10%. 15R em 4 semanas = ~3.75R por semana; a #776 faz ~0.45R por semana.

## Estrategias novas: win rate alto com lucro dentro das regras (Claude, chat com o Antonio, 2026-12-07 21:35)
Pedido do Antonio: "testa outras estrategias, algo potente que passe as regras da prop firm, win rate alto com lucros tops".
Regras comuns: intraday (sai 15:55), SL e TP na entrada, stop <= 100 pts, 1 trade por dia por ideia. O alvo tem sempre um motivo.
Ja falhou e nao se repete: reversoes com stop curto (#402/#406/#719/#754-#757), recuos a EMA (#750-#753), calendario (#762-#768).
Familias novas com stop ESTRUTURAL e alvo perto mas com motivo (o que costuma dar win rate alto sem matar o R):
- **#781 capitulacao-reg**: regime de alta (NQ acima da media de 200 dias ontem); 9:45-15:00 NY, o preco caiu >= 0.5 ATR desde o
  maximo da sessao em <= 60 min e a vela de 5m fecha acima do maximo da vela de 5m anterior (1.o sinal de reversao) -> long na
  abertura seguinte; stop no minimo da queda -1 tick; TP = metade da queda (o "meio da perna", onde os vendedores atrasados saem).
  Fundamento: quedas rapidas em tendencia de alta sao liquidacao/ordens a mercado; recuperam parte (reversao de curto prazo, Nagel 2012).
- **#782 rg-reteste-dol**: a rutura da noite da #774 (1.o fecho de 5m fora do range Globex 9:30-11:00), mas entra com limite no
  NIVEL rompido quando o preco volta la ate as 12:00; stop no extremo do dia (estrutural, nao 0.1 ATR como no #723); TP no DOL por tomar
  a >= 1R (#772). Fundamento: o reteste do nivel rompido (old high = new support) da melhor preco com o mesmo stop -> mais R e mais win.
- **#783 falsa-rutura-meio**: 1.o fecho de 5m fora do range Globex (9:30-11:00) e, nos 30 min seguintes, um fecho de 5m de volta
  para dentro -> entra contra; stop no extremo da rutura falhada +-1 tick; TP = meio do range da noite (equilibrio do range); salta se
  o TP estiver a < 0.5R. Fundamento: rutura falhada = armadilha; o preco volta ao valor do range (o #719 falhou com stop de 0.1 ATR).
- **#784 es-lidera**: 9:30-11:00, o ES fecha (1m) fora do SEU range da noite e o NQ ainda nao -> entra no NQ nesse sentido na abertura
  seguinte; stop no extremo do dia do NQ; TP no DOL por tomar a >= 1R. Fundamento: lead-lag entre indices (o fluxo de indice amplo
  chega primeiro ao ES); entra antes da rutura do NQ, com melhor preco que a #774.
Resultados #781-#784 (2019-2026, MNQ com custos; todas REPROVADAS):
- #781 capitulacao-reg: 243 (0.6/sem), win 52.3%, -0.169R, t -3.07, pior ano -27%; ES -0.103R. A metade da queda e batida 53% das
  vezes, mas as perdas sao maiores que os ganhos (o TP fica a ~0.7R).
- #782 rg-reteste-dol: 739 (1.8/sem), win 35.7% (>= 1R 26.7%), +0.096R, t 1.39, pior ano -14.8%; ES +0.007R. O reteste da melhor preco
  mas os dias que voltam ao nivel sao os mais fracos (selecao adversa): pior que entrar na rutura (#772 +0.184R).
- #783 falsa-rutura-meio: 705 (1.7/sem), win 40.6%, -0.037R, t -0.75, pior ano -18.1%; ES -0.114R. Reversoes no NQ continuam a perder.
- #784 es-lidera: 611 (1.5/sem), win 31.6%, +0.075R, t 0.90, pior ano -22%; ES +0.053R. Antecipar a rutura do NQ pelo ES nao paga.
Leitura: 4 familias novas, nenhuma passa. Win rate alto (> 50%) so aparece com TP perto (#781) e ai a vantagem fica negativa.

## Familias diferentes (Claude, chat com o Antonio, 2026-12-07 21:45)
Pedido do Antonio: "tens que testar coisas diferentes, estrategias diferentes". Nada de ruturas do range da noite nem reversoes de
nivel com stop curto. Quatro familias que nunca correram no NQ (volume, volatilidade, valor relativo NQ/ES, estrutura semanal).
Regras comuns: intraday (sai 15:55), SL e TP na entrada, stop <= 100 pts, alvo com motivo. Registado antes de correr, sem grelha.
- **#785 squeeze-15m** (compressao -> expansao): velas de 15m; a largura das Bollinger (20, 2) da vela anterior e a menor das ultimas
  100 e a vela fecha fora da banda (9:30-14:00 NY) -> entra nesse sentido; stop do outro lado da caixa (max/min das 20 velas de 15m);
  TP = altura da caixa projetada a partir da entrada (measured move). Fundamento: agrupamento de volatilidade (Crabel, Bollinger).
- **#786 climax-volume** (absorcao, Wyckoff): vela de 5m com volume >= 3x a media dessa hora nos 20 dias anteriores e range >= 2x a
  media das 20 velas anteriores, que faz novo minimo (maximo) do dia desde as 9:30 e fecha no terco de cima (baixo) -> contra; stop
  atras da vela; TP = VWAP do dia (valor justo); salta se o VWAP estiver a < 1R. 9:45-15:00, 1 por dia.
- **#787 nq-es-valor**: retorno do NQ desde as 9:30 vs o do ES escalado pela volatilidade (ATR/preco); z = desvio / (desvio-padrao
  do fecho dos 60 dias anteriores x raiz da fracao do dia). Fecho de 5m entre 10:00 e 14:00 com |z| >= 2 -> NQ no sentido de fechar
  o desvio; TP = preco do NQ que poe o desvio a zero com o ES de agora; stop = mesma distancia (1:1), max 100 pts. Fundamento:
  os dois indices partilham ~90% do fluxo; desvios grandes intraday tendem a fechar (arbitragem estatistica).
- **#788 range-segunda**: o range cash de segunda (9:30-16:00) funciona como "initial balance" da semana; de terca a quinta, o 1.o
  fecho de 5m fora dele (9:30-15:00) -> entra nesse sentido; stop no extremo do dia (<= 100 pts); TP = nivel + altura do range de
  segunda (measured move). 1 por semana. Fundamento: market profile (balanco semanal -> rutura e expansao).
Resultados #785-#788 (2019-2026, MNQ com custos; todas REPROVADAS):
- #785 squeeze-15m: so 25 trades em 8 anos (compressao no minimo de 100 velas + rutura das bandas + stop <= 100 quase nunca juntos);
  win 56%, +0.075R, t 0.46. Sem amostra para concluir.
- #786 climax-volume: so 27 trades; win 40.7%, -0.087R. Sem amostra.
- #787 nq-es-valor: 976 (2.4/sem), win 44.2%, -0.138R, t -4.40, pior ano -36%; ES -0.012R. Os desvios NQ/ES desde a abertura NAO
  fecham no proprio dia: alargam (momentum relativo). Nota para o futuro (hipotese nova, tirada deste resultado = inflacionada):
  seguir o desvio em vez de o fechar.
- #788 range-segunda: 231 (0.6/sem), win 38.1% (>= 1R 27.3%), +0.170R, t 1.32, pior ano -5.8%; ES +0.068R. Positiva nos dois
  mercados mas poucas trades para provar.

## Seguir o desvio NQ/ES e #776 + range de segunda (Claude, chat com o Antonio, 2026-12-07 22:05)
Pedido do Antonio: "sim" aos dois proximos passos. Registado antes de correr.
- **#789 nq-lidera**: mesmo desvio do #787 (retorno desde as 9:30 do NQ vs ES escalado pela volatilidade, |z| >= 2 num fecho de 5m
  10:00-14:00), mas SEGUE-O: so quando o proprio NQ anda desde as 9:30 no mesmo sentido do desvio (NQ a liderar em termos absolutos)
  -> entra nesse sentido; stop no extremo do dia (<= 100 pts); TP no DOL por tomar a >= 1R (#772); 1 por dia; sai 15:55.
  Fundamento: momentum relativo intraday entre indices (o #787 mostrou que o desvio alarga). AVISO: hipotese tirada do resultado do
  #787 (que perdeu t -4.4 a apostar no fecho) -> o resultado deste teste esta inflacionado; so o replay/demo prova.
- **#790 carteira #776 + range-segunda**: as 4 pernas da #776 + #788 (rutura do range de segunda, ter-qui), max 1 aberta. Fundamento:
  o #788 e positivo no NQ e no ES (+0.17R / +0.07R) e entra em dias/horas diferentes -> mais trades sem repetir sinais.
Resultados #789-#790 (2019-2026, MNQ com custos):
- #789 nq-lidera: REPROVADA 397 (1.0/sem), win 41.6%, +0.146R, t 1.91, pior ano -4.5%; ES -0.167R (t -2.4: nao confirma). Prop 49.
- #790 #776 + range-segunda: **PASSA** 1048 (2.5/sem), win 40.6%, +0.193R, t 3.65, +25.3%/ano, TODOS os anos positivos (pior +7.4%
  em 2020), pior mes -10.9%, 62% meses positivos (MEDIA); ES +0.019R. Prop **75/100 (compativel)**, 1.a do ranking prop firm: passa 76%
  das avaliacoes em ~22 semanas a 200 USD (300 USD: 56% em ~12; 400 USD: 47% em ~8). Falta: pior queda 16.1R > 10R da conta.

## #D7 passa a correr a #790 (Claude, chat com o Antonio, 2026-12-07 22:40)
Pedido do Antonio: "coloca entao em demo". A conta demo #D7 (Capital.com, EUR, NAS_CARTEIRA=731) deixa a #745 e corre a #790: rutura
Globex, rutura da manha, emprego/FOMC e retoma (stop <= 100 pts, metade no DOL por tomar, stop do resto na entrada, resto TP 5R) +
range de segunda (TP = altura do range); max 1 aberta; sai 15:55. No broker a trade abre em DUAS posicoes de metade (uma com TP no DOL,
outra com TP 5R); quando o backtest diz que a metade fechou, o stop da outra passa para a entrada (live/capital.alterar). Se a metade
ficar abaixo do tamanho minimo, abre uma so posicao (TP 5R) e o stop vai para a entrada no DOL. Motor: simular passa a devolver o nivel
da metade e se ja fechou (tambem nas trades abertas). tests/test_nas_live.py: bot igual ao mix_lab com o custo do CFD e o desempate
de pernas pela ordem das FONTES (com esse desempate a #790 da 1048 trades, +0.190R, t 3.57; o mix_lab dava +0.193R, t 3.65).

## ERRO CORRIGIDO 2026-12-07 23:10: a "semana passada" nunca entrava nos DOL
sr/intra_ideas._niveis_dol lia o dia (asi8 em ms) como ns -> todas as datas caiam em 1970 e o maximo/minimo da semana passada (PWH/PWL)
era sempre NaN. Apanhado ao comparar o script do FX Replay da #790 com o backtest. Afetados: #722, #770, #772-#780, #782, #784, #789, #790
(os que usam DOL). Refeitos agora: #770 279 trades +0.216R t 2.04 (antes 116, -0.080R); #774 712 +0.177R t 2.90 REPROVADA (antes PASSA
t 3.11); #776 921 +0.186R t 3.53 PASSA (antes 3.75); **#790 PASSA 1078 (2.6/sem), win 40.2%, +0.169R, t 3.29, +22.8%/ano, todos os anos
positivos (pior 2026 +4.6%), pior mes -12.2%, 62% meses positivos; ES +0.040R; prop 73/100 (passa 72% em ~23 semanas a 200 USD; 52% em
~11 a 300 USD)**. Os outros afetados ficam por refazer (nao estao na demo). O bot #D7 passa a usar os DOL corrigidos (mesmo codigo).
FX Replay: live/fxreplay/lucid790.fxr.js = 235/235 trades iguais ao backtest da #790 (2024-07 -> 2026-12, desempate das pernas como o bot).

## Noite de testes 25-12-2026, sessao 19:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate alto com lucro; pedido de 2026-12-06: stop <= 50 pts, RR 1:1 a 1:2, trades curtas, FORA da rutura
Globex (dados das 8:30 e 10:00, abertura de Londres, reversao a media com stop fixo de 0.1 ATR). Ja falhou e nao se repete: varrimentos
com SL/TP fixos (#754-#757), recuos a EMA (#750-#753), ruturas/varrimentos de Londres (#470/#755), eventos so emprego/FOMC (#509).
Mecanica comum de #791-#793 ("vela de choque"): a vela de 5m do momento do dado (ou da abertura) e decisiva = corpo >= 50% do range;
entra a favor na abertura da vela seguinte; stop no extremo oposto dessa vela -/+ 1 tick; salta se o stop > 50 pts (ES: 14); TP 1R
(1:1, o pedido de win rate); 1 por dia. Fundamento: os futuros de indice reagem aos dados macro em minutos (Andersen, Bollerslev,
Diebold e Vega 2003/2007) e o fluxo de ordens da reacao continua alguns minutos (quem cobre/reposiciona chega depois da 1.a vela).
- **#791 ism-10h**: dias do ISM (indice dos gestores de compras), que sai as 10:00 NY: ISM industria = 1.o dia de bolsa do mes,
  ISM servicos = 3.o dia de bolsa do mes (calendario fixo do ISM). Vela 10:00-10:04; sai as 11:00 se nao bater.
- **#792 choque-830**: qualquer dia de semana com a vela 8:30-8:34 (hora dos dados dos EUA: emprego, CPI, pedidos de subsidio...)
  com range >= 2x a media do range das 12 velas de 5m anteriores (7:30-8:29) = houve noticia; sai as 9:25 (antes da abertura cash;
  dentro do dia de negociacao da Lucid).
- **#793 choque-londres**: vela 3:00-3:04 NY (abertura do cash europeu) com range >= 2x a media das 12 velas de 5m anteriores
  (2:00-2:59); sai as 5:00 NY.
- **#794 balanco-meio** (reversao a media com stop fixo de 0.1 ATR, pedido do Antonio): dias de balanco = range 9:30-11:30 < 0.5 ATR
  diario (sem tendencia de manha). Entre 11:30 e 15:00, 1.o toque no maximo (minimo) da manha -> ordem limite NO nivel, contra
  (short no maximo, long no minimo); stop = nivel +- 0.1 ATR (salta se > 50 pts); TP = meio do range da manha (salta se a < 1R); sai
  15:55; 1 por dia. Fundamento: market profile (Steidlmayer/Dalton) - num dia de balanco o preco roda dentro do "initial balance" e os
  extremos atraem quem da liquidez; diferente do #783 (rutura falhada do range Globex) e do #402 (VWAP).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES e nota prop firm. Robustez completa se passar.
AVISO: ~795 testes no NQ; mais testes = mais desconfianca.
Resultados #791-#794 (2019-2026, futuros MNQ com custos; todas REPROVADAS; nota prop firm 30/100 em todas = teto de quem tem R medio <= 0):
- #791 ism-10h: 46 trades (0.1/sem), win 45.7%, -0.165R, t -1.16, stop 29 pts; ES -0.086R. Poucos dias com vela decisiva e stop <= 50.
- #792 choque-830: 217 (0.5/sem), win 49.8%, -0.012R, t -0.22, stop 23 pts, pior ano -10.8%; ES -0.023R.
- #793 choque-londres: 348 (0.9/sem), win 52.6%, -0.007R, t -0.14, stop 18 pts; ES -0.133R (t -2.57).
- #794 balanco-meio: 638 (1.6/sem), win 37.6%, -0.030R, t -0.58, stop 27 pts, pior ano -14.8%, queda -47.8R; ES -0.128R (t -2.79).
Leitura: a vela de choque dos dados (8:30/10:00) e da abertura europeia nao continua: com 1:1 o win rate fica a ~50% e o custo leva o
resto. A reversao a media com stop fixo de 0.1 ATR nos dias de balanco perde (stop apanhado 58%). Total de testes de stop curto/scalp
no NQ: 26 (#717-#729, #750-#757, #791-#794), 0 passaram. A unica vantagem intraday continua a rutura Globex com stop estrutural.

## Noite de testes 25-12-2026, sessao 19:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Leitura de partida: 26 testes de stop curto fora da rutura Globex falharam (#717-#729, #750-#757, #791-#794); a unica vantagem
intraday que passa e cabe na Lucid e a #790 (a que corre na #D7: 1048 trades, win 40.6%, +0.193R, t 3.65, prop 75/100). Esta sessao
faz UMA mudanca a #790 por teste (as 5 pernas, mesmas entradas/stops/TP, max 1 aberta), cada uma com fundamento proprio e fixada agora:
- **#795 = #790 sem entradas antes das 9:45 NY** (sinais com entrada < 9:45 sao saltados; o resto igual). Fundamento: os primeiros 15
  min da sessao cash sao o leilao de abertura (Dalton: open-auction / open-test-drive), com spreads largos e rotacao nos dois sentidos;
  as ruturas que aparecem logo a abertura sao as mais vezes falsas. Corta stops apanhados sem tocar nas ruturas da manha.
- **#796 = #790 a favor do fecho de ontem**: long so se o fecho das 16:00 de ontem ficou na metade de cima do range cash de ontem
  (IBS de ontem >= 0.5), short so se < 0.5. Fundamento: onde o mercado fecha mostra quem ganhou o dia (posicionamento institucional
  no fecho); a rutura de hoje no mesmo sentido e continuacao, contra e luta com o inventario de ontem. Diferente do gap (#739) e
  do regime de 200 dias (#740).
- **#797 = #790 com teto do stop tambem a 0.25 ATR diario** (alem dos 100 pts): salta sinais cujo stop (extremo do dia) fica a mais
  de 0.25 ATR de 14 dias. Fundamento: stop grande face a volatilidade = a entrada chega depois de o preco ja ter andado muito desde o
  extremo do dia (rutura esticada, pior relacao risco/alvo); o teto em pontos ignora se o dia e calmo ou agitado.
- **#798 = #790 com max 2 trades abertas** (a Lucid deixa; mix_lab --max 2). Fundamento: as pernas entram a horas diferentes
  (rutura da noite 9:30-11:00, da manha 11:00-14:00, eventos, retoma, range de segunda); com max 1 perdem-se sinais validos quando
  ha uma trade aberta. Mede quanto lucro e quanto risco (pior mes, queda) traz a 2.a posicao.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES e nota prop firm. Robustez completa se passar.
AVISO: ~800 testes no NQ e 4 variantes da mesma carteira; mais testes = mais desconfianca; so a demo prova.
Resultados #795-#798 (2019-2026, futuros MNQ com custos, max 1 salvo #798; base #790: 1048 trades, win 40.6%, +0.193R, t 3.65, +25.3%/ano):
- #795 sem 9:30-9:45: REPROVADA 554 (1.4/sem), win 45.3%, +0.152R, t 2.63, +10.5%/ano, pior ano +3.5%, pior mes -7.0%; ES +0.049R
  (t 1.09). A perna da rutura Globex cai de 712 para 310 trades e de +0.177R para +0.122R: as ruturas da 1.a quarta de hora sao as melhores.
- #796 a favor do IBS de ontem: REPROVADA 516 (1.3/sem), win 40.3%, +0.192R, t 2.43, +12.4%/ano, pior ano -7.0% (2020); ES +0.122R.
  Mesmo R por trade com metade das trades: o fecho de ontem nao separa as ruturas boas.
- #797 teto 0.25 ATR: PASSA 725 (1.8/sem), win 37.7%, +0.212R, t 3.04, +19.2%/ano, pior ano -6.9% (2019), pior mes -12.2%, queda -21.4R,
  stop mediano 44 pts; ES +0.050R (t 0.80). Robustez: t semanal 3.12, sem 2020 t 3.26, 1.a metade t 1.69 / 2.a t 2.60, custos x2 t 2.76,
  alta t 2.75 / baixa t 1.42. Pior que a #790 (t mais baixo, menos lucro); a perna de eventos fica sem trades (stops > 0.25 ATR).
- #798 max 2 abertas: PASSA 1166 (2.8/sem), win 41.3%, +0.190R, t 3.87, +27.8%/ano, todos os anos positivos (pior 2026 +4.9%), pior mes
  -13.2%, queda -19.6R, stop mediano 53 pts (cabe em 1 MNQ; com 2 abertas ate 2% de risco ao mesmo tempo); ES +0.051R (t 1.24).
  Robustez: t semanal 3.94, sem 2020 t 3.99, 1.a metade t 2.34 / 2.a t 3.12, custos x2 t 3.58, alta t 3.22 / baixa t 2.20.
  Face a #790: +2.5%/ano e t 3.65 -> 3.87, mas pior mes -10.9% -> -13.2% e queda 16.1R -> 19.6R (pior para o limite de perda da Lucid).
Leitura: nenhum filtro com fundamento melhora a #790; a 2.a posicao da mais lucro com a mesma qualidade por trade e mais risco junto.
Win rate continua ~40% (longe dos 60%). Nao muda nada na demo (#D7 so com o OK do Antonio). Motor: mix_lab/bt_trades_export aceitam
uma perna sem sinais (antes rebentava).

## Noite de testes 25-12-2026, sessao 19:33 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com R/ano >= 70% do da #474, tudo em 1 MNQ. A sessao 19:18 esta a mexer na #790 (intraday);
esta ataca o win rate pelo lado das pernas de fecho das 16:00 da #474 (noite/IBS/virada do mes, win ~55%): compras de queda curtas
com saidas de Connors (que dao win rate alto) e stop que cabe em 1 MNQ, mais uma perna intraday de recuo estrutural com 1:1.
Comum a #799/#800: sinal no fecho das 16:00 (fecho da vela das 15:59), entrada na abertura da vela das 16:00 desse dia; saida na
abertura da vela das 16:00 do 1.o dia em que a regra de saida se cumpre (fecho das 16:00), maximo 5 dias de bolsa (sai na 16:00 do
5.o); stop 0.5 ATR diario (14 dias; o mix usa ^teto = no maximo 250 pts no NQ / 100 no ES); sem alvo; long; 1 de cada vez.
- **#799 rsi2-16h-sma5-reg** (Connors e Alvarez 2009, "Short Term Trading Strategies That Work"): RSI(2) da serie dos fechos das 16:00
  < 10 E fecho das 16:00 acima da media dos ultimos 200 fechos das 16:00 -> long; sai no 1.o fecho das 16:00 acima da media dos
  ultimos 5 fechos das 16:00. Fundamento: reversao de curto prazo em tendencia de alta (liquidez paga a quem compra o panico); a
  saida na media de 5 e a que da o win rate alto nos estudos de Connors. Diferente do #43 (indices CFD, stop 3 ATR de 1h, outra era).
- **#800 ibs-16h-maxontem**: IBS da sessao cash (9:30-16:00) < 0.2, sem regime (como o #321) -> long; sai no 1.o fecho das 16:00
  acima do MAXIMO da sessao cash do dia anterior a esse fecho (regra de Connors "close above yesterday's high"). Fundamento: o
  fecho no fundo do range e liquidacao de curto prazo; sair logo que o preco recupera o maximo de ontem prende o ressalto sem esperar
  pelo IBS alto (o #321 sai com IBS > 0.7, o que pode sair num dia ainda abaixo do preco de entrada).
- **#801 ib-meio-reg** (intraday, Dalton "Mind over Markets": num dia de iniciativa compradora, o meio do Initial Balance e
  defendido): regime de alta (fecho das 16:00 de ontem acima da media de 200); IB = 9:30-10:29; o fecho das 10:29 esta no quarto de
  cima do IB; entre 10:30 e 12:59, 1.o toque no meio do IB -> long com limite no meio (se a vela abre abaixo, entra na abertura);
  stop = minimo do IB - 1 tick (salta se > 100 pts; ES 28); TP = maximo do IB (~1:1); sai 15:55; 1 por dia.
  Diferente dos recuos a EMA (#750-#753: nivel dinamico, stop fixo) e do #338 (rutura do IB).
- **#802 carteira #474 + #799 + #800** (mix_lab, max 3 como a #474; fixada antes de ver as pernas): mede se as pernas de Connors
  sobem o win rate da carteira sem baixar o R/ano.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES e nota prop firm. Robustez completa se passar.
AVISO: ~800 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #799-#802 (2019-2026, futuros MNQ com custos; base #474: win 46.7%, +0.136R, t 5.19, +49%/ano, pior ano +11%, queda -20R):
- #799 rsi2-16h-sma5-reg: REPROVADA 56 (0.14/sem; 2019 aquece a media de 200), win 33.9%, +0.089R, t 0.41, stop 138 pts; ES +0.056R. Prop 9.
- #800 ibs-16h-maxontem: REPROVADA 240 (0.58/sem), win 34.2%, -0.014R, t -0.14, stop 140 pts, pior ano -13.7%; ES +0.059R. Prop 0.
- #801 ib-meio-reg: REPROVADA 168 (0.41/sem), win 51.8%, -0.001R, t -0.01, stop 53 pts; ES -0.147R (t -2.29). Prop 30.
- #802 #474 + #799 + #800: PASSA o criterio mas PIOR que a #474: 3146 (7.6/sem), win 45.4%, +0.123R, t 4.88, +48.5%/ano, pior ano +2.5%,
  pior mes -11.9%, queda -30R; ES +0.076R t 2.90. Robustez: t semanal 4.54, sem 2020 t 3.98, metades t 4.08 / 2.82, custos x2 t 4.33,
  regime alta t 4.34 / baixa t 2.29. Prop 32. Fica a #474.
Leitura: as compras de queda de Connors so tem win rate alto com stops largos; com 0.5 ATR diario (o que cabe em 1 MNQ) 2/3 das trades
saem no stop e o win cai para ~34%. O meio do IB num dia forte (1:1, stop 53 pts) da 52% de win e 0R. Stops curtos fora da rutura
Globex: 0 de 27.

## Noite de testes 25-12-2026, sessao 20:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate alto (>= 60%) com R/ano >= 70% do da #474 e pior ano > 0, em 1 MNQ e intraday para a Lucid. As
sessoes desta noite ja mexeram em pernas novas de stop curto (#791-#794, #801) e nas compras de queda (#799/#800): nada passou. Esta
sessao muda a SAIDA da unica perna intraday que passa sozinha (#473 rompe-globex-2l: +0.185R, t 3.55, win baixo porque segura ate
15:55 sem alvo), cada teste com UMA mudanca e fundamento proprio, e mede o efeito na carteira #474 (troca so o #473).
- **#803 rg2l-alvo-altura** = #473 com TP = projecao da altura do range Globex a partir do nivel rompido (long: maximo Globex +
  (maximo - minimo Globex); short ao contrario); se o TP ja ficar do lado de dentro da entrada, salta o sinal. Resto igual (stop no
  extremo desde as 9:30, teto 0.4 ATR, sai 15:55 se nao bater). Fundamento: "measured move" dos padroes de rectangulo/consolidacao
  (Edwards e Magee; Bulkowski): a expansao depois de uma consolidacao tende a percorrer a altura da consolidacao. O alvo vem da
  estrutura do proprio dia (diferente dos alvos em R #612-#716 e dos DOL #770-#790): em dias de noite estreita o alvo fica perto
  (win rate alto), em noites largas fica longe.
- **#804 rg2l-60min-falha** = #473 com saida no tempo para a rutura parada: 60 minutos depois da entrada, se o fecho da vela de 1m
  desse minuto NAO estiver do lado da trade (long: fecho <= entrada; short: fecho >= entrada), sai na abertura da vela seguinte;
  senao segue ate 15:55/stop. Fundamento: uma rutura verdadeira tem seguimento rapido (leilao de iniciativa, Dalton "Mind over
  Markets"); uma rutura que passada 1 hora ainda nao saiu do sitio e um leilao falhado e o risco fica todo por cima. Diferente de
  #344 (sai no regresso ao range) e dos limites de 2h (#7xx -2h: saem sempre, ganhem ou percam).
- **#805 carteira #600 + #803** = #474 com o #473 trocado pelo #803 (noite-reg^teto + nq-ibs-cash-allreg-1h^teto + tom-curto^teto +
  rg2l-alvo-altura; max 3 como a #474). Mede win rate e R/ano da carteira.
- **#806 carteira #600 + #804** = #474 com o #473 trocado pelo #804 (mesma forma, max 3).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES e nota prop firm. Robustez completa se passar.
AVISO: ~805 testes no NQ; mais testes = mais desconfianca; so a demo prova.

## Noite de testes 25-12-2026, sessao 20:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com R/ano >= 70% do da #474 e pior ano > 0, em 1 MNQ. Caminho que o CLAUDE.md manda e que
ainda falta: as saidas do #473. Ja testado: BE a +1R (#725: as que voltam saem a 0 = nao contam como ganho, win 32%), metade a +1R
(#700: win 53% mas -35% do lucro, e precisa de 2 MNQ), metade a +0.5R (#736/#779: win 64% mas lucro -75%). Falta a TRAVA de lucro
na posicao INTEIRA: quando o preco chega a +1R, o stop passa para entrada + 0.5R (nao para a entrada). Fundamento: no #473 muitas
ruturas andam +1R e voltam ao stop (diagnostico do #700); com a trava essas passam de -1R a +0.5R (ganho que conta para o win rate)
sem cortar o tamanho das que seguem ate 15:55 (o que a parcial fazia). E a regra de "proteger o lucro depois de 1R" das prop firms,
cabe em 1 MNQ (uma so posicao) e nao muda as entradas. Parametros fixos: gatilho +1R, trava +0.5R (o meio, sem grelha).
Motor: sr/intraday.simular ganha trava= (por defeito 0 = BE na entrada como antes; nada muda nos testes antigos nem nos bots);
conservador como o BE: se a vela que toca +1R tambem toca a trava, sai na trava nessa vela.
- **#807 rg2l-trava** = #473 rompe-globex-2l (rutura do range Globex 9:30-11:00, fecho de 5m, stop no extremo desde as 9:30, teto
  0.4 ATR, sai 15:55) + trava: a +1R o stop vai para entrada + 0.5R.
- **#808 rompe-manha-2l-trava** = #508 rompe-manha-2l (dias sem rutura Globex ate as 11:00; rutura do range 9:30-11:00 entre 11:00 e
  14:00) + a mesma trava. Mesmo fundamento, outra hora do dia (2.a perna intraday da #511).
- **#809 carteira #600 + #807** = #474 com o #473 trocado pelo #807 (noite-reg^teto + nq-ibs-cash-allreg-1h^teto + tom-curto^teto +
  rg2l-trava; max 3). Mede win rate e R/ano face a #474 (win 46.7%, +0.136R, t 5.19, +49%/ano, pior ano +11%).
- **#810 carteira #600 + #807 + #808** (max 3): a #809 com a 2.a perna intraday (como a #511 junta rompe-manha-2l a #474).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES e nota prop firm. Robustez completa se passar.
AVISO: ~810 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #803-#806 (2019-2026, futuros MNQ com custos; base #473: 1144, win 39%, +0.185R, t 3.55; #474: win 46.7%, +0.136R, t 5.19, +49%/ano):
- #803 rg2l-alvo-altura: REPROVADA 1143 (2.8/sem), win 43.8%, +0.105R, t 2.55, stop 62 pts, +15%/ano, pior ano -10.9% (2019); saidas:
  stop 572, alvo 335, tempo 236; ES +0.054R (t 1.14). Prop 49/100.
- #804 rg2l-60min-falha: PASSA mas PIOR que o #473: 1144, win 33.0%, +0.161R, t 3.20, stop 62 pts, +23%/ano, pior ano -3.0%, pior mes
  -9.5%; 664 saidas no tempo; ES +0.116R (t 2.08). Robustez: t semanal 3.55, sem 2020 t 3.21, 2019-22 t 2.38 / 2023-26 t 2.15, custos x2
  t 2.74, regime alta t 2.96 / baixa t 1.32. Prop 45/100.
- #805 #600 + #803: PASSA mas PIOR que a #474: 2890 (7.0/sem), win 48.5%, +0.104R, t 4.55, +37.5%/ano, pior ano +6.4%, pior mes -9.4%,
  67% meses positivos; ES +0.056R t 2.36. Prop 35/100.
- #806 #600 + #804: PASSA mas PIOR que a #474: 2891, win 44.2%, +0.126R, t 4.94, +45.5%/ano, todos os anos >= +14.3%, pior mes -9.8%;
  ES +0.081R t 3.05. Robustez: t semanal 4.79, sem 2020 t 4.12, 2019-22 t 4.20 / 2023-26 t 2.85, custos x2 t 4.38, regime alta t 4.48 /
  baixa t 2.17. Prop 34/100.
Leitura: o alvo medido (altura da noite) sobe o win do #473 so de 39% para 44% e corta quase metade do R (os dias de tendencia sao os que
pagam); cortar aos 60 min as ruturas paradas baixa o win (33%) e o R: as ruturas paradas ainda recuperam em media. Fica a #474.
(Correcao: no --log teste do #803 escrevi "win de ~31%" para o #473; o certo e 39%.)
Resultados #807-#810 (2019-2026, futuros MNQ com custos; base #473: 1144 trades, win 39%, +0.185R, t 3.55; #474: win 46.7%, +0.136R,
t 5.19, +49%/ano, pior ano +11.1%, pior mes -9.8%, queda -20R):
- #807 rg2l-trava: PASSA 1144 (2.8/sem), win 52.9%, +0.143R, t 3.46, +20.5%/ano, pior ano +7.1%, pior mes -6.8%, queda -15.5R, stop
  mediano 62 pts; saidas: 473 stop, 352 trava (+0.5R), 319 tempo; ES +0.030R (t 0.73). Robustez: t semanal 3.73, sem 2020 t 3.52,
  1.a metade t 2.65 / 2.a t 2.24, custos x2 t 2.90, alta t 3.17 / baixa t 1.59. Prop 44/100. Win +14 pontos por -23% de R por trade.
- #808 rompe-manha-2l-trava: REPROVADA 179 (0.43/sem), win 53.6%, +0.037R, t 0.63, stop 85 pts; ES -0.055R. Prop 19.
- #809 #600 + #807: PASSA 2891 (7.0/sem), win 52.1%, +0.119R, t 5.21, +43.0%/ano (88% da #474), pior ano +17.7% (2024), pior mes -8.9%,
  70% meses positivos, queda -20.7R, stop mediano 115 pts (todas <= 250); ES +0.047R (t 2.14). Robustez: t semanal 5.10, sem 2020 t 4.33,
  1.a metade t 4.72 / 2.a t 2.65, custos x2 t 4.58, alta t 4.68 / baixa t 2.13. Prop 34/100 (45% das trades seguram a noite).
- #810 #600 + #807 + #808: PASSA 3070 (7.4/sem), win 52.2%, +0.114R, t 5.24, +43.8%/ano, pior ano +26.4% (2026), pior mes -9.1%, 74% meses
  positivos, queda -17.4R; ES +0.037R (t 1.83). Robustez: t semanal 5.13, sem 2020 t 4.42, metades t 4.58 / 2.85, custos x2 t 4.58,
  alta t 4.71 / baixa t 2.13. Prop 38/100. O ganho sobre a #809 vem de uma perna sem vantagem propria (t 0.63): nao conta.
Leitura: a trava (+1R -> stop em +0.5R) e a 1.a mudanca de saida que sobe o win rate da #474 (+5 pontos) sem baixar o t e com pior
ano melhor; custa ~6%/ano. Win rate 52%, ainda longe dos 60%. A favor: cabe em 1 MNQ (uma posicao), e simples de por no bot/TradingView.
Contra: o #807 sozinho perde robustez com custos x2 (t 2.90) e na 2.a metade (t 2.24). Nada muda na demo sem o OK do Antonio.

## Noite de testes 25-12-2026, sessao 20:33 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com R/ano >= 70% do da #474, pior ano > 0, em 1 MNQ e intraday para a Lucid. A sessao 20:03
mudou o alvo (altura da noite) e o tempo (60 min) do #473; a 20:18 testa a trava de lucro. Esta sessao faz UMA mudanca diferente
ao #473 rompe-globex-2l por teste (entrada ou alvo) e mede o efeito na #474 (troca so o #473). Nada disto foi testado antes
(grep no IDEAS.md: nem confirmacao por 2 fechos, nem alvo no range medio do dia).
- **#811 rg2l-aceita** = #473 com ACEITACAO: o 1.o fecho de 5m (9:30-11:00) fora do range Globex nao entra logo; entra so se o fecho
  de 5m SEGUINTE (tambem antes das 11:00) ficar do mesmo lado do nivel (long: > maximo Globex; short: < minimo Globex), na abertura
  da vela seguinte a esse 2.o fecho. Se o 2.o fecho volta para dentro do range, nao ha trade nesse dia (1 tentativa por dia, como o
  #473). Stop no extremo desde as 9:30 +-1 tick, teto 0.4 ATR, sai 15:55 (igual). Fundamento: teoria do leilao (Steidlmayer/Dalton,
  "Mind over Markets"): um preco fora do valor so e ACEITE quando o mercado fica la tempo; um fecho isolado fora do nivel que volta
  logo e rejeicao (stop-run). Deve cortar as ruturas falsas que dao -1R (sobe o win rate) a custo de entrar 5 min mais tarde.
- **#812 rg2l-alvo-atr** = #473 com TP no range medio do dia: long TP = minimo do dia de negociacao (desde as 18:00) + 1.0 ATR diario
  de 14 dias; short TP = maximo do dia desde as 18:00 - 1.0 ATR (os extremos conhecidos no momento da entrada; fixo depois). Se o TP
  nao fica alem da entrada, salta o sinal. Resto igual (sai 15:55 se nao bater). Fundamento: o range diario medio (ATR) e o
  "orcamento" de movimento do dia (Crabel 1990; uso classico do ADR como alvo): quando o dia ja cobriu o seu range medio a
  probabilidade de continuar cai e o preco tende a rodar. O alvo vem da volatilidade (diferente da altura da noite #803, dos R fixos
  #476/#712/#714 e dos DOL #770-#790). O ATR e o do mesmo dia de 18:00 a 18:00, por isso o extremo conta desde as 18:00.
- **#813 carteira #600 + #811** = #474 com o #473 trocado pelo #811 (intra:noite-reg^teto, swing:nq-ibs-cash-allreg-1h^teto,
  intra:tom-curto^teto, intra:rg2l-aceita; max 3).
- **#814 carteira #600 + #812** = #474 com o #473 trocado pelo #812 (mesma forma, max 3).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES e nota prop firm. Robustez completa se passar.
AVISO: ~815 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #811-#814 (2019-2026, futuros MNQ com custos; base #473: 1144, win 39%, +0.185R, t 3.55; #474: win 46.7%, +0.136R, t 5.19, +49%/ano):
- #811 rg2l-aceita: REPROVADA 766 (1.9/sem), win 41.4%, +0.170R, t 2.82, stop 68 pts, pior ano -27.4% (2019), pior mes -7.5%, queda -31R;
  long +0.197R (win 44%), short +0.130R (37%); ES +0.091R (t 1.45). Prop 38/100.
- #812 rg2l-alvo-atr: REPROVADA 1083 (2.6/sem), win 44.9%, +0.085R, t 2.03, stop 61 pts, pior ano -9.7% (2019), pior mes -10.0%; saidas:
  stop 520, alvo 287, tempo 276; ES +0.032R (t 0.71). Prop 48/100.
- #813 #600 + #811: PASSA mas PIOR que a #474: 2513 (6.1/sem), win 48.5%, +0.124R, t 4.75, +38.8%/ano, pior ano -10.1% (2019), pior mes
  -10.7%, 66% meses positivos, queda -30R; ES +0.068R t 2.65. Robustez: t semanal 4.49, sem 2020 t 3.77, 2019-22 t 3.91 / 2023-26 t 2.84,
  custos x2 t 4.28, regime alta t 4.73 / baixa t 1.41; stops medianos 68-204 pts (cabem em 1 MNQ). Prop 28/100.
- #814 #600 + #812: PASSA mas PIOR que a #474: 2830 (6.9/sem), win 49.0%, +0.096R, t 4.21, +34.0%/ano, pior ano +7.6%, pior mes -9.7%,
  62% meses positivos, queda -27.5R; ES +0.048R t 2.11. Robustez: t semanal 3.90, sem 2020 t 3.31, 2019-22 t 3.65 / 2023-26 t 2.35, custos
  x2 t 3.59, regime alta t 4.08 / baixa t 1.44; stops medianos 61-204 pts. Prop 34/100.
Leitura: esperar o 2.o fecho fora do range da noite nao filtra as ruturas falsas (win +2 pontos, -1/3 das trades, 2019 afunda): a 1.a vela
fora ja e a melhor entrada (como no #795). O alvo no range medio do dia sobe o win do #473 de 39% para 45% mas corta o R para menos de
metade (igual ao #803): os dias de tendencia que passam do ATR sao os que pagam. Fica a #474. Alvos/filtros no #473 que sobem o win rate
cortam o lucro na mesma proporcao.

## Noite de testes 25-12-2026, sessao 21:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com R/ano >= 70% do da #474, pior ano > 0, em 1 MNQ. A trava de lucro (#807: a +1R o stop vai
para +0.5R) foi a 1.a saida que subiu o win rate da #474 (+5 pontos) sem baixar o t (#809). So foi aplicada a rutura Globex; as pernas
da noite (noite-reg, 16:00 -> 9:30, stop 0.5 ATR, sem alvo) e da virada do mes (tom-curto, 4 dias, stop 0.5 ATR) ficaram sem ela.
Esta sessao leva a trava as outras pernas intra da #474 e testa UM filtro de sentido novo no #473 (grep no IDEAS.md: nenhum dos 4 existe).
- **#815 noite-reg-trava** = noite-reg (#420) com trava: quando a noite chega a +0.5R (+0.25 ATR diario) o stop passa para entrada
  + 0.2R (be 0.5, trava 0.2). Resto igual (stop 0.5 ATR, sai na abertura das 9:30). Fundamento: a deriva da noite acumula-se devagar
  (Kelly e Clark 2011; Cliff, Cooper e Gulen 2008) e o que a apaga e sobretudo o choque das 8:30 (dados) e o pre-abertura; guardar
  parte do ganho depois de +0.25 ATR troca algumas perdas por ganhos pequenos (sobe o win rate). Gatilho mais curto que o #807 porque
  numa noite +1R (= 0.5 ATR) quase nunca chega.
- **#816 tom-curto-trava** = tom-curto (#438: ultimo dia do mes 16:00 -> 3.o dia do mes seguinte, stop 0.5 ATR) com a trava do #807
  (be 1.0, trava 0.5). Fundamento: a virada do mes e um fluxo de dinheiro (salarios/fundos, Ogden 1990) concentrado nos primeiros
  dias; quando ja deu +1R em 4 dias de posse o resto e ruido e devolver tudo custa -1R.
- **#817 carteira #600-trava + #807** = #809 com as pernas #815 e #816 no lugar de noite-reg e tom-curto (intra:noite-reg-trava^teto,
  swing:nq-ibs-cash-allreg-1h^teto, intra:tom-curto-trava^teto, intra:rg2l-trava; max 3). Compara com a #809 (win 52.1%, t 5.21,
  +43%/ano) e a #474 (win 46.7%, t 5.19, +49%/ano). Fixada antes de ver as pernas.
- **#818 rg2l-tend20** = #473 rompe-globex-2l so no sentido do momento de 1 mes: long so se o fecho das 16:00 de ontem > o fecho das
  16:00 de 20 sessoes antes; short so se for menor. Resto igual. Fundamento: momento de serie temporal (Moskowitz, Ooi e Pedersen
  2012) tambem a 1 mes; as ruturas a favor do mes devem seguir mais vezes (sobe o win rate) e as contra devem falhar mais. Diferente
  do regime de 200 dias (#740 no #737) e do sentido da noite (#614).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~819 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #815-#818 (2019-2026, futuros MNQ com custos; bases: noite-reg 1125, win 54.9%, +0.060R, t 2.65; tom-curto 94, win 35.1%,
+0.312R, t 1.53; #473 1144, win 39%, +0.185R, t 3.55; #809 win 52.1%, t 5.21, +43%/ano; #474 win 46.7%, t 5.19, +49%/ano):
- #815 noite-reg-trava: REPROVADA 1125 (2.8/sem), win 62.3%, +0.031R, t 1.60, stop 136 pts, pior ano -4.4%; saidas: tempo 627, trava 300,
  stop 198; ES -0.001R. Prop 25/100. A trava sobe o win 7 pontos e corta metade do R.
- #816 tom-curto-trava: REPROVADA por trades (94 < 100): win 62.8%, +0.383R, t 2.34, stop 138 pts, pior ano -3.9% (antes -8.7%); ES +0.229R
  (win 58.5%). Prop 10/100. Unica perna onde a trava sobe win rate E R.
- #817 #600-trava + #807: PASSA 2891 (7.0/sem), win 56.0%, +0.108R, t 4.90, +38.9%/ano (79% da #474), pior ano +12.9% (2024), pior mes
  -7.8%, 68% meses positivos, queda -16.2R; ES +0.040R (t 1.93). Robustez: t semanal 4.94, sem 2020 t 4.13, 2019-22 t 4.55 / 2023-26
  t 2.45, custos x2 t 4.25, alta t 4.25 / baixa t 2.25; stops medianos 62-204 pts (max 441, da rutura sem teto). Prop 36/100.
  1.o no Ranking do Antonio (70.6, a frente da #810/#809) pelo win rate, mas o lucro fica abaixo do da #809.
- #818 rg2l-tend20: REPROVADA 580 (1.4/sem), win 39.5%, +0.174R, t 2.37, stop 60 pts, pior ano -2.1%; long +0.214R (win 42%), short
  +0.068R (33%); ES +0.083R. Prop 35/100.
Leitura: a trava so serve onde o ganho chega cedo e o resto do tempo e ruido (virada do mes); na noite o lucro vem das noites que
continuam ate a abertura e travar +0.2R tira-as. Proximo passo com fundamento: #809 com a trava SO na virada do mes (noite-reg sem
trava); a estimativa e win ~53% com o lucro da #809. O momento de 1 mes nao filtra as ruturas da noite. Nada muda na demo sem o OK do Antonio.

## Noite de testes 25-12-2026, sessao 21:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com R/ano >= 70% do da #474, pior ano > 0, em 1 MNQ. Leitura da sessao 21:03: a trava (+1R ->
stop em +0.5R) so ajuda onde o ganho chega cedo (virada do mes, #816: win 35% -> 63% E mais R; rutura Globex #807) e estraga a noite
(#815). Medido agora (sem correr teste novo, so a perna da #809): a perna IBS (swing:nq-ibs-cash-allreg-1h^teto) e a de win mais baixo
da carteira: 528 trades, win 47.5%, +0.150R, t 2.41, perdedoras com mediana -1.01R (o stop inteiro), vencedoras +1.19R, ~23 h de posse.
- **#819 carteira #809 com trava so na virada do mes** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava; max 3. (O proximo passo escrito pela sessao 21:03.) Fundamento: guarda a trava onde
  ela sobe win E R (#816, #807) e deixa a noite como na #474. Compara com #809 (win 52.1%, t 5.21, +43%/ano) e #817 (win 56%, +38.9%/ano).
- **#820 ibs-cash-trava** (perna nova no motor intraday, funcao nova ibs_cash_trava): no fecho da vela de 1m das 15:59 NY, IBS da
  sessao cash 9:30-16:00 = (fecho - minimo) / (maximo - minimo) < 0.2 -> long na abertura da vela das 16:00. Stop = entrada - 3 x
  ATR(14) das velas de 1h (media simples do true range, como sr/swing.atr; velas de 1h ja fechadas ate as 16:00). Sai na abertura da
  vela das 16:00 do 1.o dia seguinte com IBS cash > 0.7, ou no 5.o dia de bolsa seguinte (~115 velas de 1h, como o #321). Trava do
  #807 (be 1.0, trava 0.5). Em carteira com ^teto (stop <= 250 pts). Fundamento: o fecho no fundo do range do dia e liquidacao de
  curto prazo que reverte (Connors/Alvarez; #321); as perdas da perna sao quase todas o stop inteiro, e uma reversao que ja deu +1R
  (~3 ATR de 1h) ja pagou o ressalto: devolver tudo ate -1R e o que baixa o win rate. Controlo (reportado ao lado, nao e ideia nova):
  a mesma funcao sem trava, para ver se a versao de 1m reproduz o #321.
- **#821 carteira #819 com a perna IBS trocada pela #820** = intra:noite-reg^teto + intra:ibs-cash-trava^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava; max 3. Fixada antes de ver as pernas.
Parametros fixos (os da #321 e do #807), sem grelha. Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano,
ES, nota prop firm. Robustez completa se passar. AVISO: ~822 testes no NQ; mais testes = mais desconfianca; so a demo prova.

## Noite de testes 25-12-2026, sessao 21:33 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com R/ano >= 70% do da #474, pior ano > 0, em 1 MNQ. Base da noite: #819 (registada as 21:18 =
intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto + intra:rg2l-trava; max 3). Duas mudancas novas
(grep no IDEAS.md: nenhuma existe), cada uma sozinha na perna e depois na carteira #819, fixadas antes de ver as pernas:
- **#822 noite-reg-825** = noite-reg (#420: long 16:00 com NQ acima da media de 200 fechos, stop 0.5 ATR diario, sai na abertura das
  9:30) com saida na abertura da vela das 8:25 NY (antes dos dados das 8:30). Resto igual. Fundamento: a deriva da noite acumula-se
  nas horas da Europa e o que a apaga e o choque das 8:30 (emprego, CPI, pedidos de subsidio; Andersen et al. 2003) e o pre-abertura;
  sair antes troca 1h05 de variancia sem deriva conhecida por menos stops tocados (sobe o win rate). Contra: Savor e Wilson (2013)
  acham premio nos dias de dados macro, e Boyarchenko et al. (2026) dizem que a deriva da noite enfraqueceu desde 2021.
- **#823 rg2l-largo-trava** = #478 rg2l-largo (#473 so nos dias com range Globex 18:00-9:30 MAIOR que a mediana dos 20 dias
  anteriores; +0.325R, t 3.28, win 40%) com a trava do #807 (a +1R o stop passa para entrada + 0.5R). Fundamento: junta as duas
  melhorias independentes do #473 ja medidas (o filtro de range sobe o R por trade, a trava sobe o win rate 39% -> 53% no #807);
  menos trades mas mais limpas.
- **#824 carteira #819 com noite-reg-825** = intra:noite-reg-825^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto
  + intra:rg2l-trava; max 3.
- **#825 carteira #819 com rg2l-largo-trava** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto
  + intra:rg2l-largo-trava; max 3.
Parametros fixos (os do #420, #478 e #807), sem grelha. Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop
mediano, ES, nota prop firm. Robustez completa se passar. AVISO: ~825 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #822-#825 (2019-2026, futuros MNQ com custos; bases: noite-reg 1125, win 54.9%, +0.060R, t 2.65; #478 441, win 40%,
+0.325R, t 3.28; #809 win 52.1%, t 5.21, +43%/ano; #474 win 46.7%, t 5.19, +49%/ano):
- #822 noite-reg-825: REPROVADA 1125 (2.8/sem), win 55.3%, +0.046R, t 2.21, stop 136 pts, pior ano -3.7%; ES +0.004R. Prop 26/100.
  Sair antes das 8:30 nao sobe o win rate e tira lucro: a hora 8:25-9:30 ainda rende a favor.
- #823 rg2l-largo-trava: PASSA 441 (1.1/sem), win 55.6%, +0.245R, t 3.25, stop 64 pts (max 441), pior ano -1.8% (2025), pior mes -5.6%;
  saidas: stop 179, trava 147, tempo 115; ES +0.125R (t 1.74). Robustez: t semanal 3.31, sem 2020 t 3.28, 2019-22 t 2.07 / 2023-26
  t 2.50, custos x2 t 2.96, alta t 3.22 / baixa t 0.92 (fraca em baixa). Prop 41/100. Filtro e trava somam-se (win +15 pts).
- #824 #819 com noite-reg-825: PASSA 2891 (7.0/sem), win 53.1%, +0.114R, t 5.12, +41.1%/ano (84% da #474), pior ano +17.6%, pior mes
  -9.2%, 71% meses positivos; ES +0.043R. Robustez: t semanal 5.16, sem 2020 t 4.33, 2019-22 t 4.56 / 2023-26 t 2.75, custos x2 t 4.48,
  alta t 4.51 / baixa t 2.46; stop mediano 115 pts (max 441). Prop 38/100. 2.o no Ranking (68.8), mas nao bate a #819 (win 53.0%, t 5.32, +43.1%/ano).
- #825 #819 com rg2l-largo-trava: PASSA 2188 (5.3/sem), win 53.6%, +0.132R, t 5.21, +36.1%/ano (74% da #474), pior ano +18.8%, pior
  mes -8.4%, 77% meses positivos, queda -16.5R; ES +0.074R (t 3.10). Robustez: t semanal 5.01, sem 2020 t 4.27, 2019-22 t 4.44 /
  2023-26 t 3.04, custos x2 t 4.77, alta t 4.79 / baixa t 2.15; stop mediano 135 pts (max 441). Prop 28/100.
Leitura: nenhuma chega aos 60% de win. O que prende o win rate da carteira e a perna IBS (47.5%) e a noite (55%); as ruturas ja estao
em 53-56% com a trava. A #825 e a mais equilibrada (lucro >= 70% da #474, pior ano +18.8%, ES t 3.1) com menos trades. Comparada com a #819
(sessao 21:18): +0.013R por trade e pior ano melhor, mas -7 pontos de %/ano. A IBS com trava (#820) ja reprovou; proximo passo com
fundamento: uma perna de reversao intraday com win >= 65% e stop pequeno para substituir a IBS. Nada muda na demo sem o OK do Antonio.
Resultados #819-#821 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #809: win 52.1%, t 5.21, +43%/ano):
- #819 #809 com trava so na virada do mes: PASSA 2891 (7.0/sem), win 53.0%, +0.119R, t 5.32 (o mais alto do NQ), +43.1%/ano (88% da
  #474), +3.6%/mes, pior ano +19.8% (2024), pior mes -8.9%, melhor mes +19.8%, 71% meses positivos, queda -16.2R; ES +0.049R (t 2.27).
  Robustez: t semanal 5.33, sem 2020 t 4.52, 2019-22 t 4.57 / 2023-26 t 3.02, custos x2 t 4.68, alta t 4.72 / baixa t 2.47; stops
  medianos 62 (rutura) / 136 (noite) / 138 (virada) / 204 (IBS) pts, max 441. Prop 38/100. 2.o no Ranking (69.2; #817 70.6).
- #820 ibs-cash-trava: REPROVADA 332 (0.8/sem), win 58.7%, +0.100R, t 1.76, stop 211 pts, pior ano -2.7%; saidas stop 133, tempo 132,
  trava 67; ES +0.106R (t 1.93). Prop 9. Controlo (mesma funcao sem trava, ^teto): 324, win 48.8%, +0.124R, t 1.73. NOTA: o #321
  (motor de swing) tem 528 trades porque volta a entrar na vela de 1h seguinte depois de um stop enquanto o sinal continua ligado;
  com 1 trade por sinal ficam ~324 e o t cai de 2.41 para 1.73. A vantagem da perna IBS da #474 depende em parte dessas reentradas.
- #821 #819 com a perna IBS da #820: PASSA mas PIOR que a #819: 2698 (6.5/sem), win 54.5%, +0.108R, t 4.91, +36.4%/ano (74% da #474),
  pior ano +19.0%, pior mes -8.4%, 62.5% meses positivos, queda -21.8R; ES +0.041R. Robustez: t semanal 4.82, sem 2020 t 4.27, 2019-22
  t 4.13 / 2023-26 t 2.83, custos x2 t 4.24, alta t 4.49 / baixa t 2.02. Prop 38.
Leitura: a #819 e a melhor carteira por t e pior ano (win 53%, 88% do lucro da #474), mas o win continua longe dos 60%. A trava so e de
graca na virada do mes. Na reversao do IBS o ressalto grande chega ao fim de ~1 dia e travar a +1R corta-o. Proximo passo com fundamento:
estudar se as reentradas do #321 depois de um stop sao uma vantagem real (regra explicita "volta a entrar se o sinal continua") ou um
artefacto do motor. Nada muda na demo sem o OK do Antonio.

## Noite de testes 25-12-2026, sessao 22:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. A sessao 21:33 concluiu que o que
prende o win rate das carteiras e a perna IBS (47.5%) e a noite (55%). Esta sessao ataca as duas, sem grelha (parametros dos testes
ja medidos: #420, #321, #807, #815, #816, #823):
- **#826 noite-reg-ibs50** = noite-reg (#420: long 16:00 com NQ acima da media de 200 fechos das 16:00, stop 0.5 ATR diario, sai na
  abertura das 9:30) SO nos dias em que o IBS da sessao cash de hoje (fecho das 15:59 face ao range 9:30-15:59) < 0.5. Fundamento:
  o efeito IBS (fecho baixo no range do dia -> retorno do dia seguinte maior; Pagonidis 2014) e a deriva da noite (os indices
  ganham quase tudo fora da sessao cash; Cliff, Cooper e Gulen 2008; Kelly e Clark 2011) somam-se: fechar na metade de baixo do
  dia = vendedores intraday esgotados que a noite repoe. Menos trades (~metade), mais win rate. Contra: sobrepoe-se a perna IBS
  (IBS < 0.2) da carteira; dias de fecho forte (IBS > 0.5) podem ter a melhor deriva (momentum da noite, Lou, Polk e Skouras 2019).
- **#827 carteira #819 com noite-reg-ibs50** = intra:noite-reg-ibs50^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava; max 3.
- **#828 carteira #817 com rg2l-largo-trava** = intra:noite-reg-trava^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-largo-trava; max 3. Junta as pernas de win rate mais alto ja medidas (#815 62%, #816 63%,
  #823 56%); mede o teto de win rate com a IBS la dentro.
- **#829 carteira #817 sem a perna IBS** = intra:noite-reg-trava^teto + intra:tom-curto-trava^teto + intra:rg2l-trava; max 3.
  Mede quanto lucro a IBS (47.5% de win) traz contra quanto win rate tira (a afirmacao da sessao 21:33).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~829 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #826-#829 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #817: win 56.0%, +38.9%/ano):
- #826 noite-reg-ibs50: REPROVADA 445 (1.1/sem), win 54.8%, +0.057R, t 1.51, stop 138 pts, pior ano -3.3% (2019); ES +0.034R. Prop 8.
  O IBS de hoje nao separa as noites (a noite-reg inteira: win 54.9%, +0.060R).
- #827 #819 com noite-reg-ibs50: PASSA 2211 (5.4/sem), win 52.4%, +0.137R, t 4.90, +38.0%/ano (78% da #474), pior ano +16.0%, pior
  mes -7.0%, melhor +19.8%, 70% meses positivos, queda -18.7R; ES +0.062R (t 2.27). Robustez: t semanal 4.96, sem 2020 t 4.30,
  2019-22 t 4.17 / 2023-26 t 2.80, custos x2 t 4.33, alta t 4.20 / baixa t 2.34; stop mediano 103 pts (max 441). Prop 37/100.
  1.o no Ranking (71.4; #817 70.6, #819 69.2).
- #828 #817 com rg2l-largo-trava: PASSA 2188 (5.3/sem), win 57.5%, +0.117R, t 4.73, +31.9%/ano (65% da #474), pior ano +13.6%, pior
  mes -8.6%, 72.6% meses positivos, queda -17.3R; ES +0.063R (t 2.73). Robustez: t semanal 4.56, sem 2020 t 3.82, 2019-22 t 4.43 /
  2023-26 t 2.40, custos x2 t 4.29, alta t 4.26 / baixa t 1.83; stop mediano 135 pts. Prop 28/100.
- #829 #817 sem a IBS: PASSA 2363 (5.7/sem), win 57.9%, +0.098R, t 4.26, +29.0%/ano (59% da #474), pior ano +11.8%, pior mes -8.2%,
  65% meses positivos, queda -16.7R; ES +0.023R (t 1.02). Robustez: t semanal 4.42, sem 2020 t 3.82, 2019-22 t 3.95 / 2023-26 t 2.12,
  custos x2 t 3.58, alta t 3.83 / baixa t 2.01; stop mediano 101 pts. Prop 36/100.
Leitura: a afirmacao da sessao 21:33 nao se confirma: tirar a IBS so sobe o win 2 pontos (56.0 -> 57.9%) e custa ~10%/ano e o ES
(t 2.6 -> 1.0). O teto de win rate destas pernas com lucro fica em ~57-58% (#828/#829), e ai o lucro cai para 59-65% da #474. Os 60%
com >= 70% do lucro continuam por atingir; precisam de uma perna NOVA (nao de outra trava/filtro nas mesmas). Nada muda na demo.

## Noite de testes 25-12-2026, sessao 22:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474, pior ano > 0, 1 MNQ. Base da noite: #819 (win 53.0%, t 5.32,
+43.1%/ano). Duas linhas novas (grep no IDEAS.md: nenhuma existe), parametros fixos, sem grelha:
(a) o proximo passo escrito pela sessao 21:18: a perna IBS da #474 (#321, motor de swing) tem 528 trades porque volta a entrar depois
de um stop enquanto o sinal esta ligado; no motor de 1m com 1 trade por sinal (#820 controlo) ficam 324 e o t cai de 2.41 para 1.73.
Torna-se a reentrada uma REGRA explicita e verificavel (cabe no bot/TradingView) para ver se a vantagem e real.
(b) efeito vespera de feriado (Lakonishok e Smidt 1988; Ariel 1990; Kim e Park 1994): o dia de bolsa antes de um feriado dos EUA rende
varias vezes o dia medio (fecho de posicoes curtas e otimismo antes do feriado); win rate alto nos estudos.
- **#830 ibs-cash-reentra** = sinais do #820 (IBS cash 9:30-16:00 no fecho das 15:59 < 0.2 -> long na abertura das 16:00; stop 3 ATR(14)
  de 1h; sai na abertura das 16:00 do 1.o dia seguinte com IBS > 0.7 ou no 5.o dia) SEM trava, mais a regra de reentrada: se a trade
  saiu no stop e o sinal ainda esta ligado (a saida do sinal original ainda nao chegou), volta a entrar na abertura das 16:00 de cada
  dia seguinte ate essa saida (1 posicao de cada vez; stop novo = 3 ATR de 1h desse fecho; mesma saida). Fundamento: Connors/Alvarez
  ("se continua sobrevendido, volta a comprar"); uma reversao que falhou por um dia pode ainda reverter dentro da janela de 5 dias.
- **#831 carteira #819 com a perna IBS trocada pela #830** = intra:noite-reg^teto + intra:ibs-cash-reentra^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava; max 3. Compara com a #819 e a #821 (IBS com trava, sem reentrada).
- **#832 vespera-feriado** = long na abertura da vela das 16:00 do dia de bolsa ANTES da vespera; a vespera = ultimo dia de bolsa antes
  de um feriado da NYSE (Ano Novo, MLK, Presidents, Sexta-feira Santa, Memorial, Juneteenth desde 2022, 4 de Julho, Labor, Thanksgiving,
  Natal; com a regra do dia util mais proximo). Sai 5 min antes do fecho da vespera (15:55 ou 12:55 nos fechos cedo, mapa_fim). Stop
  0.5 ATR diario (como noite-reg/tom-curto). So long, sem regime. ~9-10 por ano (~75 trades: nao chega aos 100 sozinho; e perna de carteira).
- **#833 carteira #819 + #832** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-trava + intra:vespera-feriado^teto; max 3. Fixada antes de ver a perna.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~833 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #830-#833 (2019-2026, futuros MNQ com custos; #819: win 53.0%, +0.119R, t 5.32, +43.1%/ano; #474: win 46.7%, t 5.19, +49%/ano):
- #830 ibs-cash-reentra: REPROVADA 373 (0.9/sem), win 52.3%, +0.116R, t 1.93, stop 211 pts, pior ano -5.2% (2026); saidas tempo 205,
  stop 168; ES +0.127R (t 2.14). Prop 8. A reentrada no dia seguinte sobe o t do controlo do #820 (1.73) para 1.93, abaixo do #321 (2.41):
  a vantagem do #321 vem de reentrar na vela de 1h seguinte, nao de uma regra diaria.
- #831 #819 com a perna #830: PASSA mas PIOR que a #819: 2757 (6.7/sem), win 53.4%, +0.113R, t 5.05, +38.8%/ano, pior ano +17.6%, pior mes
  -11.3%, 66% meses positivos, queda -22.2R; ES +0.047R. Robustez: t semanal 4.98, sem 2020 t 4.32, 2019-22 t 4.25 / 2023-26 t 2.93,
  custos x2 t 4.40, alta t 4.64 / baixa t 2.05. Prop 34.
- #832 vespera-feriado: REPROVADA 73 (< 100), win 53.4%, +0.089R, t 0.75, stop 142 pts, pior ano -1.7%; ES +0.076R. Prop 10.
- #833 #819 + #832: PASSA 2964 (7.2/sem), win 53.0%, +0.119R, t 5.39, +44.1%/ano (90% da #474), pior ano +22.2%, pior mes -8.9%, 69% meses
  positivos, queda -17.5R, stop mediano 116 pts (max 441); ES +0.050R (t 2.38). Robustez: t semanal 5.27, sem 2020 t 4.59, 2019-22 t 4.61 /
  2023-26 t 3.08, custos x2 t 4.75, alta t 4.87 / baixa t 2.38. Prop 38. Melhora a #819 por pouco, mas com uma perna sem prova (t 0.87).
Leitura: nada chega aos 60% de win. A perna IBS do motor de swing (reentrada de hora a hora) nao se consegue trocar por regras diarias
sem perder t. A vespera de feriado e positiva mas fraca: so entra como perna marginal. Base continua a #819. Nada muda na demo sem o OK do Antonio.

## Noite de testes 25-12-2026, sessao 22:33 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474, pior ano > 0, 1 MNQ. A sessao 22:03 concluiu que as travas/filtros
nas pernas atuais param em ~57-58% de win (#828/#829) e que e preciso uma perna NOVA. Duas pernas novas (grep no IDEAS.md: nada na
sessao asiatica com VWAP nem no fecho de Londres), parametros fixos, sem grelha:
- **#834 asia-vwap2** = reversao a VWAP na sessao asiatica. VWAP e desvio padrao ponderados pelo volume desde as 18:00 NY (abertura
  Globex, dia de negociacao). Em cada fecho de 1m entre as 20:00 e as 01:59 NY: fecho < VWAP - 2 desvios -> long na abertura da vela
  seguinte; fecho > VWAP + 2 desvios -> short. Alvo = VWAP da vela do sinal; stop = entrada -/+ 1.5 x (distancia ate a VWAP) (como
  o #402); sai no maximo na abertura das 02:55 NY (antes de Londres). 1 trade por lado por noite. Fundamento: movimentos com pouco
  volume sao procura de liquidez e revertem; com volume e noticias sao informacao e continuam (Campbell, Grossman e Wang 1993;
  Llorente et al. 2002). O #402 (mesma regra no cash 10:00-15:00, muito volume e dados) deu win 58% e -0.010R; na Asia do NQ ha pouco
  volume e nenhum dado dos EUA, por isso a reversao deve ser mais limpa (win >= 60%, R > 0). Contra: custos pesam mais em stops curtos.
- **#835 fecho-londres** = reversao no fecho de Londres. Dias de semana; mexida da manha = fecho da vela das 11:29 - abertura das 9:30.
  Se |mexida| >= 0.5 ATR diario (14 dias ja fechados): contra a manha na abertura das 11:30 NY (short se subiu, long se desceu);
  stop = extremo da manha 9:30-11:29 (maximo no short, minimo no long); alvo = meio da mexida (abertura 9:30 + mexida/2); sai 15:55.
  Fundamento: as 11:30 NY fecham as mesas europeias (16:30 Londres) e acaba o fluxo que alimentou a manha; manhas esticadas recuam
  para o meio na hora de almoco de NY (padrao "London close reversal" muito usado em ICT/SMC). Contra: momento intraday (Gao, Han,
  Li e Zhou 2018) e as ruturas da carteira seguem a manha.
- **#836 carteira #828 + #834** = intra:noite-reg-trava^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-largo-trava + intra:asia-vwap2^teto; max 3. Base de win mais alto (#828: win 57.5%, +31.9%/ano).
- **#837 carteira #819 + #834 + #835** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-trava + intra:asia-vwap2^teto + intra:fecho-londres^teto; max 3. Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~837 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #834-#837 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #819: win 53.0%, t 5.32, +43.1%/ano):
- #834 asia-vwap2: REPROVADA 2256 (5.5/sem), win 56.6%, -0.060R, t -3.72, stop 30 pts, pior ano -46.8%, queda -149R; saidas alvo 1141,
  stop 741, tempo 374; long -0.041R (win 58%), short -0.077R (55%); ES -0.099R (t -5.93). Prop 30. Na Asia os excessos de 2 desvios
  nao revertem: a hipotese do pouco volume (Campbell, Grossman e Wang) nao se ve no NQ.
- #835 fecho-londres: REPROVADA 297 (0.7/sem), win 24.9%, -0.181R, t -1.45, stop 27 pts; long -0.309R, short +0.009R; ES -0.116R. Prop 30.
  A manha esticada continua depois das 11:30 (momento intraday), nao recua para o meio.
- #836 #828 + #834: REPROVADA 4430 (10.7/sem), win 57.0%, +0.027R, t 1.84, +15.0%/ano, pior ano -18.0%, pior mes -13.9%; ES -0.016R. Prop 40.
- #837 #819 + #834 + #835: REPROVADA 5426 (13.1/sem), win 52.9%, +0.029R, t 1.87, +19.5%/ano, pior ano -20.9%, pior mes -12.9%; ES -0.018R. Prop 46.
Leitura: duas pernas de reversao novas, as duas negativas no NQ e no ES; juntas a carteira, so a estragam. A reversao intraday do NQ
(cash #402, Asia #834, fecho de Londres #835) nao paga com regras de VWAP/meio; o win rate alto da reversao vem sempre com R <= 0.
A #819 continua a melhor por t e a #827 a 1.a do Ranking. Nada muda na demo sem o OK do Antonio.

## Noite de testes 25-12-2026, sessao 23:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474, pior ano > 0, 1 MNQ. Medido na #819 (sem teste novo, so as trades ja
no painel): a rutura (rg2l-trava) e a perna maior (1144 trades, win 52.9%, 164R de 345R) e a noite (1125, win 54.8%, 69R); o win da
carteira so sobe a serio se a rutura subir. Duas linhas novas (grep no IDEAS.md: nenhuma existe), parametros fixos, sem grelha:
(a) filtro de falsas ruturas com o outro indice NA RUTURA COM TRAVA: o #606 rg2l-par (a rutura do NQ so conta se o ES ja fechou fora
do SEU range Globex no mesmo sentido) PASSOU sozinho com todos os anos positivos e win 41.9% (vs 39% do #473), mas nunca foi juntado a
trava do #807 nem as carteiras da noite. Fundamento: uma rutura sem o S&P e muitas vezes so fluxo do NQ (falsa); com os dois a romper,
mais ruturas chegam a +1R e a trava transforma-as em ganhos (win sobe) - a mesma ideia do #761 (1.o do Ranking prop firm).
(b) perna nova de fluxo de calendario: rebalanceamento de fim de mes (Harvey, Mazzoleni e Melone 2025, "The Unintended Consequences of
Rebalancing"): fundos de pensoes e fundos 60/40 vendem acoes nos ultimos dias de um mes em que as acoes subiram muito (e compram quando
caíram) e isso pesa nos indices antes da virada do mes. Sem dados de obrigacoes no repo: usa-se so a subida do NQ no mes.
- **#838 rg2l-par-trava** = #606 rg2l-par (rutura Globex 9:30-11:00 com fecho de 5m, so se o ES ja fechou fora do seu range Globex no
  mesmo sentido; stop no extremo desde as 9:30, teto 0.4 ATR, sai 15:55) + trava do #807 (a +1R o stop passa para entrada + 0.5R).
- **#839 carteira #819 com rg2l-par-trava** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-par-trava; max 3. Compara com a #819 (win 53.0%, t 5.32, +43.1%/ano).
- **#840 rebalanco-mes-trava**: no fecho das 16:00 do 5.o dia de bolsa antes do ultimo dia do mes (dias com vela das 16:00), mexida do
  mes = fecho das 16:00 desse dia - fecho das 16:00 do ultimo dia do mes anterior. Se mexida >= +1 ATR diario (14 dias ja fechados) ->
  SHORT na abertura da vela das 16:00; se <= -1 ATR -> LONG. Sai na abertura da vela das 16:00 do ultimo dia do mes (quando a virada
  do mes, tom-curto, comeca: as duas pernas nao se sobrepoem). Stop 0.5 ATR diario (como tom-curto); trava do #807 (be 1.0, trava 0.5).
  ~6-8 por ano (< 100 sozinha: e perna de carteira).
- **#841 carteira #817 com rg2l-par-trava + rebalanco-mes-trava** = intra:noite-reg-trava^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-par-trava + intra:rebalanco-mes-trava^teto; max 3. Base de win mais alto (#817: win 56.0%,
  +38.9%/ano). Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~841 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #838-#841 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #819: win 53.0%, t 5.32, +43.1%/ano):
- #838 rg2l-par-trava: PASSA por pouco 740 (1.8/sem), win 53.0%, +0.154R, t 3.02, +14.3%/ano, pior ano -0.8% (2020), pior mes -6.5%,
  stop 70 pts; saidas stop 298, tempo 237, trava 205; long +0.168R (win 56%), short +0.132R (47%); ES +0.078R (t 1.66). Prop 39.
  Face ao #807 (sem o ES): win igual (52.9%) e -35% das trades: com a trava, o filtro do ES nao separa as falsas ruturas.
- #839 #819 com rg2l-par-trava: PASSA mas PIOR que a #819: 2487 (6.0/sem), win 53.0%, +0.119R, t 5.07, +36.9%/ano (75% da #474), pior ano
  +16.1%, pior mes -8.9%, 73% meses positivos, queda -17.5R, stop mediano 125 pts (max 330); ES +0.067R (t 3.00). Robustez: t semanal
  4.90, sem 2020 t 4.25, 2019-22 t 4.36 / 2023-26 t 2.88, custos x2 t 4.55, alta t 4.30 / baixa t 2.68. Prop 31.
- #840 rebalanco-mes-trava: REPROVADA 79 (0.2/sem), win 49.4%, +0.026R, t 0.12, pior ano -4.8%, quase tudo de 2020; short +0.097R, long
  -0.119R; ES +0.078R (t 0.24). Prop 10. Sem dados de obrigacoes, a mexida do mes nao chega para ver o rebalanceamento.
- #841 #817 com rg2l-par-trava + #840: PASSA mas PIOR que a #817: 2566 (6.2/sem), win 56.3%, +0.103R, t 4.44, +33.0%/ano (67% da #474),
  pior ano +11.3%, pior mes -8.2%, 65% meses positivos, queda -20.8R; ES +0.059R (t 2.57). Robustez: t semanal 4.40, sem 2020 t 3.48,
  2019-22 t 4.27 / 2023-26 t 2.02, custos x2 t 3.92, alta t 3.74 / baixa t 2.40. Prop 28.
Leitura: as duas linhas novas falham o objetivo. O filtro do ES na rutura com trava corta trades sem subir o win; o rebalanceamento de
fim de mes nao tem vantagem no NQ. A #819 continua a melhor por t e a #817 a de win mais alto com lucro >= 70% da #474 (79%). Nada muda
na demo sem o OK do Antonio.

## Noite de testes 25-12-2026, sessao 23:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474, pior ano > 0, 1 MNQ. A sessao 23:03 mediu que a rutura (rg2l-trava,
1144 trades, win 52.9%) e a perna que mais pesa na carteira #819: o win da carteira so sobe se o win da rutura subir. A 23:03 ataca a
ENTRADA (ES a confirmar); esta sessao ataca a SAIDA da rutura, com duas regras novas (grep no IDEAS.md: nenhuma existe), sem grelha
(a 1.a reusa os numeros da trava da noite #815, nao ha parametro novo):
- **#842 rg2l-trava-cedo** = #473 rompe-globex-2l com a trava do #815 em vez da do #807: a +0.5R o stop passa para entrada + 0.2R
  (a #807 usa +1R -> +0.5R). Fundamento: uma rutura falsa costuma dar primeiro algum seguimento (as ordens de stop por cima do
  maximo Globex disparam e empurram) e so depois volta para dentro do range (falha de aceitacao, Dalton); a regra "proteger depois
  de meio R" das prop firms transforma essas em ganhos pequenos. Win deve subir bem; o custo sao as ruturas boas que recuam ate
  +0.2R antes de seguir ate as 15:55. Mede-se se o R/trade aguenta.
- **#843 carteira #819 com rg2l-trava-cedo** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-trava-cedo; max 3.
- **#844 rg2l-trava-meiodia** = #807 rg2l-trava (trava +1R -> +0.5R) + saida do almoco: na vela das 12:00 NY, se a trade ainda esta
  aberta, a trava ainda nao ligou (nunca chegou a +1R) e o fecho das 11:59 esta em lucro, sai na abertura das 12:00. Se esta em perda
  ou ja travada, segue igual (stop/trava/15:55). Fundamento: o momento intraday concentra-se na 1.a e na ultima meia hora (Gao, Han,
  Li e Zhou 2018); a hora de almoco de NY (12:00-13:30) tem pouco volume e o preco tende a voltar ao valor da manha; uma rutura que
  em 1-2h nao andou 1R esta parada e o lucro pequeno que tem costuma desaparecer. Diferente do #804 (60 min, so sai em perda: PIOR).
- **#845 carteira #819 com rg2l-trava-meiodia** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-trava-meiodia; max 3. Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~845 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #842-#845 (2019-2026, futuros MNQ com custos; #807: win 52.9%, +0.143R, t 3.46; #819: win 53.0%, +0.119R, t 5.32, +43.1%/ano;
#474: win 46.7%, +0.136R, t 5.19, +49%/ano):
- #842 rg2l-trava-cedo: REPROVADA 1144 (2.8/sem), win 66.8%, +0.018R, t 0.60, stop 62 pts, pior ano -16.7% (2025), queda -37.1R; saidas
  trava 617, stop 343, tempo 184; long +0.073R, short -0.059R; ES -0.048R (win 65.5%). Prop 22. O win sobe 14 pontos e o lucro morre.
- #843 #819 com #842: PASSA mas PIOR 2891 (7.0/sem), win 58.5%, +0.070R, t 3.60, +25.2%/ano (51% da #474), pior ano -2.9% (2024), pior
  mes -9.9%, 61.5% meses positivos, queda -28.1R; ES +0.019R (t 0.98). Robustez: t semanal 3.35, sem 2020 t 2.78, 2019-22 t 3.76 /
  2023-26 t 1.46, custos x2 t 2.86, alta t 3.06 / baixa t 1.74; stop mediano 115 pts. Prop 27.
- #844 rg2l-trava-meiodia: PASSA 1144 (2.8/sem), win 56.8%, +0.137R, t 3.41, stop 62 pts (max 441; > 250 em 0.7%), todos os anos positivos
  (pior +4.2% em 2020), pior mes -6.5%, queda -16.0R; saidas stop 454, tempo 361, trava 329; ES +0.030R (t 0.76). Robustez: t semanal 3.64,
  sem 2020 t 3.52, 2019-22 t 2.67 / 2023-26 t 2.15, custos x2 t 2.83, alta t 3.12 / baixa t 1.53. Prop 42/100.
- #845 #819 com #844: PASSA 2891 (7.0/sem), win 54.5%, +0.117R, t 5.28, +42.3%/ano (86% da #474), todos os anos >= +17.9%, pior mes -9.4%,
  melhor +19.8%, 70.8% meses positivos, queda -16.9R; ES +0.049R (t 2.32). Robustez: t semanal 5.26, sem 2020 t 4.52, 2019-22 t 4.64 /
  2023-26 t 2.91, custos x2 t 4.64, alta t 4.71 / baixa t 2.23; stop mediano 115 pts (max 441). Prop 36. 3.o no Ranking (69.6).
Leitura: na rutura, a trava cedo compra win rate com quase todo o lucro (as ruturas boas recuam ate +0.2R antes de andar). Sair ao
meio-dia das ruturas paradas em lucro e a unica mudanca de saida desta noite que sobe o win (+4 pontos na perna, +1.5 na carteira) sem
baixar o R; mas a carteira continua a 54.5%. Os 60% com >= 70% do lucro continuam por atingir. Nada muda na demo sem o OK do Antonio.

## Noite de testes 25-12-2026, sessao 23:33 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474, pior ano > 0, 1 MNQ. A rutura com trava (#807 rg2l-trava, win 52.9%)
e a perna que mais pesa na #819. As sessoes 23:03/23:18 atacam a entrada com o ES e a saida; esta ataca QUE DIAS se opera, com dois
filtros de falsas ruturas novos (grep no IDEAS.md: nenhum existe; o #504 opex-dia era uma compra, nao um filtro), sem parametro novo:
- **#846 rg2l-trava-opex** = #807 rg2l-trava sem trades na 3.a sexta-feira do mes (vencimento mensal de opcoes; dias 15-21 que sao
  sexta). Fundamento: no dia do vencimento os market makers com gama longa vendem as subidas e compram as descidas para se manterem
  cobertos e o indice fica "preso" perto dos strikes grandes (Ni, Pearson e Poteshman 2005; Golez e Jackwerth 2012, "Pinning in the
  S&P 500 futures", J. Financial Economics): as ruturas desses dias falham mais. Contra: so ~5% dos dias; efeito pequeno.
- **#847 rg2l-trava-londres** = #807 rg2l-trava so no sentido da sessao europeia: mexida de Londres = fecho da vela das 9:29 NY -
  abertura da vela das 3:00 NY (abertura do cash europeu). Long so se mexida > 0, short so se < 0 (0 = sem trade). Fundamento: a
  descoberta de preco fora de horas vem sobretudo das horas europeias (Barclay e Hendershott 2003: a negociacao fora de horas e
  informada apesar do pouco volume); uma rutura do range Globex que segue o fluxo europeu tem informacao por tras, uma contra ele e
  mais vezes uma corrida as ordens de stop que volta para dentro. Diferente do #796 (fecho de ontem) e do #739 (gap das 9:30).
- **#848 carteira #819 com rg2l-trava-opex** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-trava-opex; max 3.
- **#849 carteira #819 com rg2l-trava-londres** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-trava-londres; max 3. Fixadas antes de ver as pernas. Compara com a #819 (win 53.0%, t 5.32, +43.1%/ano).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~849 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #846-#849 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #807: 1144, win 52.9%, ~+0.143R;
#819: win 53.0%, t 5.32, +43.1%/ano):
- #846 rg2l-trava-opex: PASSA 1101 (2.7/sem), win 52.6%, +0.135R, t 3.22, pior ano +7.0%, pior mes -6.8%, stop 62 pts; long +0.155R
  (54%), short +0.107R (51%); ES +0.025R (t 0.59). Robustez: t semanal 3.46, sem 2020 3.27, 2019-22 2.56 / 2023-26 1.98, custos x2 2.66,
  alta t 2.84 / baixa t 1.64. Prop 43. Pior que o #807: sem a 3.a sexta o win nao sobe (o pinning nao se ve na manha do NQ).
- #847 rg2l-trava-londres: PASSA 912 (2.2/sem), win 53.5%, +0.162R, t 3.39, todos os anos positivos (pior +3.5%), pior mes -4.7%, stop
  58 pts; long +0.180R (55%), short +0.136R (52%); ES +0.047R (t 0.99). Robustez: t semanal 3.62, sem 2020 3.45, 2019-22 2.51 / 2023-26
  2.28, custos x2 2.88, alta t 2.88 / baixa t 1.94. Prop 43. Melhor R/trade que o #807, mas -20% das trades e menos R total (148 vs 164).
- #848 #819 com #846: PASSA 2848 (6.9/sem), win 52.9%, +0.116R, t 5.15, +41.3%/ano (84% da #474), pior ano +19.8%, pior mes -11.4%,
  queda -18R, stop mediano 116 pts (max 441, 0.3% > 250); ES +0.047R (t 2.18). Robustez: t semanal 5.34, sem 2020 4.36, 2019-22 4.56 /
  2023-26 2.78, custos x2 4.52, alta t 4.55 / baixa t 2.24. Prop 37.
- #849 #819 com #847: PASSA 2659 (6.4/sem), win 53.2%, +0.124R, t 5.29, +41.1%/ano (84% da #474), pior ano +12.6%, pior mes -11.0%,
  queda -21R, stop mediano 120 pts (max 441, 0.2% > 250); ES +0.056R (t 2.50). Robustez: t semanal 5.47, sem 2020 4.48, 2019-22 4.57 /
  2023-26 2.98, custos x2 4.70, alta t 4.59 / baixa t 2.46. Prop 37.
Leitura: os dois filtros de dias nao sobem o win da rutura com trava (52.6% / 53.5% vs 52.9%); o de Londres melhora o R/trade mas corta
trades e a carteira fica igual a #819 (t 5.29 vs 5.32). Nenhuma chega a 60% de win. A #819 continua a melhor por t. Nada muda na demo
sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 00:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. A sessao 23:18 achou a unica mudanca
de saida da rutura que sobe o win sem baixar o R (#844 rg2l-trava-meiodia: win 52.9 -> 56.8%, +0.137R) e a 23:33 o unico filtro que
sobe o R/trade da rutura (#847 rg2l-trava-londres: +0.162R, todos os anos positivos). Mas so foram juntados a #819 (a base de t mais
alto e win 53%), nunca a base de win mais alto (#817: win 56.0%, +38.9%/ano, 79% da #474), nem um ao outro. Sem parametro novo
(tudo ja fixado nos #807/#844/#847/#817), sem grelha:
- **#850 carteira #817 com rg2l-trava-meiodia** = intra:noite-reg-trava^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia; max 3. Fundamento: a perna que mais pesa na #817 e a rutura (~40% das
  trades); com +4 pontos de win nela e o mesmo R, a carteira deve passar de 56% para ~57.5% sem perder lucro (fica >= 70% da #474).
- **#851 rg2l-trava-londres-meiodia** = #844 rg2l-trava-meiodia so no sentido da sessao europeia (regra do #847: long so se fecho das
  9:29 NY > abertura das 3:00 NY, short so se <; 0 = sem trade). Uma mudanca face ao #844. Fundamento: as duas regras atacam coisas
  diferentes (Londres corta ruturas contra o fluxo informado da Europa, Barclay e Hendershott 2003; o meio-dia fecha ruturas paradas
  na hora de almoco de NY, Gao, Han, Li e Zhou 2018), por isso devem somar: win ~57% e R/trade ~+0.16R. Contra: ~-20% das trades.
- **#852 carteira #817 com rg2l-trava-londres-meiodia** = intra:noite-reg-trava^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-londres-meiodia; max 3.
- **#853 carteira #819 com rg2l-trava-londres-meiodia** = intra:noite-reg^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-londres-meiodia; max 3. Compara com a #845 (#819 + #844: win 54.5%, t 5.28, +42.3%/ano)
  e a #849 (#819 + #847: win 53.2%, t 5.29). Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~853 testes no NQ; mais testes = mais desconfianca; e combinar pernas ja escolhidas pelo resultado infla o dev; so a demo prova.
Resultados #850-#853 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #817: win 56.0%, +38.9%/ano;
#844: 1144, win 56.8%, +0.137R; #845: win 54.5%, t 5.28, +42.3%/ano):
- #850 #817 com rg2l-trava-meiodia: PASSA 2891 (7.0/sem), win 57.6%, +0.105R, t 4.86, +38.1%/ano (78% da #474), todos os anos positivos
  (pior +11.1% em 2024), pior mes -7.9%, 67.7% meses positivos, queda -20.6R, stop mediano 115 pts (max 441, 0.3% > 250); ES +0.041R
  (t 1.97). Robustez: t semanal 4.88, sem 2020 4.12, 2019-22 4.63 / 2023-26 2.33, custos x2 4.20, alta 4.42 / baixa 2.15. Prop 34.
  2.o no Ranking (70.9; #827 71.4). Melhor win rate com lucro >= 70% da #474 ate agora (antes #817 56.0%).
- #851 rg2l-trava-londres-meiodia: PASSA 912 (2.2/sem), win 55.9%, +0.150R, t 3.20, todos os anos positivos (pior +0.7% em 2025), pior mes
  -5.0%, queda -16.3R, stop 58 pts; long +0.163R (58%), short +0.130R (53%); saidas stop 374, trava 271, tempo 267; ES +0.055R (t 1.19).
  Robustez: t semanal 3.42, sem 2020 3.23, 2019-22 2.42 / 2023-26 2.10, custos x2 2.68, alta 2.67 / baixa 1.76. Prop 40.
  Nao somam: face ao #844 o win desce (56.8 -> 55.9%) e corta 20% das trades.
- #852 #817 com #851: PASSA 2659 (6.4/sem), win 57.3%, +0.107R, t 4.72, +35.5%/ano (72%), pior ano +5.4%, pior mes -11.8%, 71.9% meses
  positivos, queda -25.7R; ES +0.050R (t 2.31). Robustez: semanal 4.72, sem 2020 3.88, 2019-22 4.49 / 2023-26 2.27, custos x2 4.11, alta
  4.22 / baixa 2.19. Prop 34. Pior que a #850.
- #853 #819 com #851: PASSA 2659 (6.4/sem), win 54.0%, +0.120R, t 5.16, +39.7%/ano (81%), pior ano +12.3%, pior mes -11.0%, 70.8% meses
  positivos, queda -23.0R; ES +0.059R (t 2.66). Robustez: semanal 5.11, sem 2020 4.30, 2019-22 4.51 / 2023-26 2.86, custos x2 4.56, alta
  4.73 / baixa 2.21. Prop 36. Pior que a #845.
Leitura: a saida do meio-dia passa inteira para a carteira de win mais alto (#850: 57.6% com 78% do lucro da #474, todos os anos
positivos); o filtro de Londres nao soma ao meio-dia. Faltam ~2.4 pontos de win para os 60%; a 2.a metade (2023-26, t 2.33) e o regime
de baixa (t 2.15) sao os pontos fracos. Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 00:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #850 (#817 com
rg2l-trava-meiodia: win 57.6%, +38.1%/ano, 78% da #474). Faltam ~2.4 pontos de win. As duas pernas que pesam (rutura 1144 trades,
win 56.8%; noite 1125, win 62.3%) ainda perdem muitas trades que estiveram "a meio" sem nunca ligar a trava. Ideia nova (grep no
IDEAS.md: o "first profitable close" de Connors so foi testado na perna IBS diaria #319/#322, nunca DENTRO do dia nas pernas
intraday): a trade que ja falhou o seu impulso (esta em perda a uma hora fixa) deixa de ser uma trade de momento e passa a ser uma
aposta de reversao; sai no 1.o fecho de 5m com lucro >= +0.2R (o valor da trava do #815, sem parametro novo; >= 0.2R para o ganho
cobrir os custos e contar como vitoria). Parametros fixos, sem grelha:
- **#854 rg2l-trava-meiodia-fpc** = #844 rg2l-trava-meiodia (rutura Globex 9:30-11:00, stop no extremo, teto 0.4 ATR, trava +1R ->
  +0.5R, sai as 12:00 se parada em lucro) + UMA regra: se as 12:00 a trade esta aberta, sem trava e EM PERDA (fecho das 11:59 pior
  que a entrada), sai na abertura da vela seguinte ao 1.o fecho de 5m (velas que acabam em :x4/:x9) depois das 12:00 com lucro
  >= +0.2R; senao segue (stop / trava / 15:55). Fundamento: o momento intraday concentra-se na 1.a meia hora e na ultima (Gao, Han,
  Li e Zhou 2018); uma rutura que as 12:00 esta abaixo da entrada falhou (falha de aceitacao, Dalton) e o que sobra e ruido a volta
  do nivel rompido; recuperar ate +0.2R e sair transforma parte das saidas das 15:55 em perda em ganhos pequenos (win sobe).
  Contra: algumas destas recuperam e andam ate +1R / 15:55.
- **#855 noite-reg-trava-fpc** = #815 noite-reg-trava (long 16:00 com NQ acima da media de 200 fechos das 16:00, stop 0.5 ATR
  diario, trava +0.5R -> +0.2R, sai na abertura das 9:30) + UMA regra: na abertura das 3:00 NY (abertura do cash europeu) se a
  trade esta aberta, sem trava e em perda (fecho das 2:59 abaixo da entrada), sai na abertura da vela seguinte ao 1.o fecho de 5m
  depois das 3:00 com lucro >= +0.2R; senao segue ate as 9:30. Fundamento: a deriva da noite e procura das horas asiaticas e
  europeias (Lou, Polk e Skouras 2019; Barclay e Hendershott 2003); uma noite que chega a Londres em perda nao teve essa procura e
  o resto e ruido ate aos dados das 8:30; sair no 1.o ganho cobre os custos e sobe o win. Contra: a hora 8:25-9:30 ainda rende (#822).
- **#856 carteira #817 com #854** = intra:noite-reg-trava^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-trava-meiodia-fpc; max 3. Compara com a #850.
- **#857 carteira #817 com #854 e #855** = intra:noite-reg-trava-fpc^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc; max 3. Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~857 testes no NQ; mais testes = mais desconfianca; e mexer outra vez nas saidas das pernas ja escolhidas infla o dev; so a demo prova.
Resultados #854-#857 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #844: 1144, win 56.8%, +0.137R,
t 3.41; #815: win 62.3%, +0.031R, t 1.60; #850: win 57.6%, +0.105R, t 4.86, +38.1%/ano):
- #854 rg2l-trava-meiodia-fpc: PASSA 1144 (2.8/sem), win 58.2%, +0.132R, t 3.29, stop 62 pts, pior ano -1.8% (2020), pior mes -6.5%,
  queda -16.4R; saidas stop 449, tempo 375, trava 320; long +0.131R (59.4%), short +0.133R (56.5%); ES +0.040R (t 1.03). Robustez: t
  semanal 3.51, sem 2020 3.53, 2019-22 2.48 / 2023-26 2.17, custos x2 2.71, alta 2.99 / baixa 1.41. Prop 42. +1.4 pontos de win, -0.005R.
- #855 noite-reg-trava-fpc: REPROVADA 1125 (2.8/sem), win 64.7%, +0.034R, t 1.79, stop 136 pts, pior ano -4.5% (2022); ES +0.001R.
  Prop 22. +2.4 pontos de win face ao #815 com o mesmo R (perna, nao estrategia).
- #856 #817 com #854: PASSA 2891 (7.0/sem), win 58.1%, +0.103R, t 4.78, +37.3%/ano (76% da #474), todos os anos >= +13.6%, pior mes
  -9.3%, 68.8% meses positivos, queda -18.6R; ES +0.045R (t 2.18). Robustez: semanal 4.77, sem 2020 4.12, 2019-22 4.49 / 2023-26 2.35,
  custos x2 4.12, alta 4.14 / baixa 2.39. Prop 35. Ranking 69.4.
- #857 #817 com #854 e #855: PASSA 2891 (7.0/sem), win 59.0%, +0.104R, t 4.85, +37.7%/ano (77% da #474), +3.1%/mes, todos os anos
  >= +13.6% (2024), pior mes -9.4%, melhor +17.8%, 70.8% meses positivos, queda -20.4R, stop mediano 115 pts (max 441, 0.3% > 250);
  ES +0.045R (t 2.23, win 59.9%). Robustez: semanal 4.86, sem 2020 4.17, 2019-22 4.46 / 2023-26 2.47, custos x2 4.18, alta 4.22 /
  baixa 2.40. Prop 34. Ranking 69.8. Pernas: noite 1125 win 65.0%, rutura 1144 win 58.2%, IBS 528 win 47.5%, virada 94 win 62.8%.
Leitura: o 1.o fecho em lucro depois de falhar o impulso sobe o win nas duas pernas sem custar R. A #857 e a melhor win rate com
lucro >= 70% da #474 (59.0%, antes #850 57.6%), falta 1 ponto para os 60%. A perna IBS (47.5%) e agora o que prende o win; a 2.a metade
(2023-26 t 2.47) e o regime de baixa continuam fracos. Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 00:33 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #850 (#817 com
rg2l-trava-meiodia: win 57.6%, +38.1%/ano). Medido nas trades da #850 ja no painel (sem teste novo): a rutura #844 (1144 trades, win
56.8%, 157R) tem 455 stops inteiros; a noite (1125, win 62.6%) e a IBS (528, win 47.5%). A 00:18 mexe nas SAIDAS das trades que
falharam; esta sessao ataca a ENTRADA da rutura com uma informacao que nunca foi usada no NQ: o VOLUME (grep no IDEAS.md: o filtro de
volume so foi testado em cripto, #197/#200-#203, onde foi a unica mudanca que tirou ruturas falsas). Dois filtros, cada um UMA mudanca
ao #844, parametros fixos (1.5x e 20 sao os do #197; 1.0x = acima do normal), sem grelha:
- **#858 rg2l-trava-meiodia-rvol** = #844 so se a vela de 5m que rompe (a do sinal) teve volume >= 1.5x a media do volume da MESMA
  vela de 5m (mesma hora NY) nos 20 dias de bolsa anteriores (volume relativo por hora, para tirar a forma em U do volume do dia).
  Fundamento: uma rutura verdadeira precisa de participantes novos (institucionais) a empurrar o preco para fora do valor aceite da
  noite; uma rutura de pouco volume e muitas vezes so stops a disparar sem seguimento (Dalton, "Mind over Markets": "low volume
  breakouts fail"; Karpoff 1987: volume e tamanho do movimento andam juntos; o #197 em cripto subiu t 2.45 -> 3.34). Contra: corta
  muitas trades (~1/3 ficam) e a 1.a vela das 9:30 ja tem volume enorme.
- **#859 carteira #850 com #858** = intra:noite-reg-trava^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-trava-meiodia-rvol; max 3.
- **#860 rg2l-trava-meiodia-volnoite** = #844 so nos dias em que o volume da sessao Globex (18:00 -> 9:29 NY, dia de negociacao do
  sinal) foi >= a media do volume Globex dos 20 dias de negociacao anteriores. Fundamento: uma noite com volume acima do normal traz
  informacao nova (noticias, dados, Europa; Barclay e Hendershott 2003) e o range Globex dessa noite e um valor "aceite" com
  participacao; romper um range feito com volume e romper um nivel real; romper um range de noite morta (pouca gente) e ruido.
  Diferente dos filtros de range/ATR da noite (#476-#480) e do sentido de Londres (#847): aqui so conta a participacao.
- **#861 carteira #850 com #860** = intra:noite-reg-trava^teto + swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto +
  intra:rg2l-trava-meiodia-volnoite; max 3. Fixadas antes de ver as pernas. Compara com a #850 (win 57.6%, t 4.86, +38.1%/ano).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~861 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #858-#861 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #844: 1144, win 56.8%,
+0.137R, t 3.41; #850: win 57.6%, +0.105R, t 4.86, +38.1%/ano):
- #858 rg2l-trava-meiodia-rvol: REPROVADA 105 (0.26/sem), win 55.2%, +0.169R, t 1.20, pior ano -4.3% (2026), pior mes -2.0%, stop 77 pts;
  long +0.300R (76%), short +0.097R (44%); saidas tempo 47, stop 39, trava 19; ES +0.091R (t 0.86). Prop 40. O volume 1.5x na vela da
  rutura (mesma hora, 20 dias) so deixa 9% das ruturas (a 1.a vela das 9:30 ja tem o volume do dia) e o win nao sobe.
- #860 rg2l-trava-meiodia-volnoite: REPROVADA 394 (0.96/sem), win 55.8%, +0.147R, t 1.98, pior ano -4.4% (2022), pior mes -4.8%, stop
  68 pts; long +0.077R (58%), short +0.225R (53%); saidas stop 164, tempo 120, trava 110; ES +0.038R (t 0.52). Prop 38. So 34% das
  noites ficam acima da media de 20 dias (o volume tem picos) e nessas a rutura nao e melhor.
- #859 #850 com #858: PASSA mas PIOR 1852 (4.5/sem), win 57.9%, +0.089R, t 3.68, +20.6%/ano (42% da #474), pior ano -8.0% (2026), pior
  mes -7.8%, 68% meses positivos, queda -20.3R, stop mediano 145 pts (max 324); ES +0.051R (t 2.28). Robustez: t semanal 3.60, sem 2020
  2.37, 2019-22 4.19 / 2023-26 1.26, custos x2 3.32, alta 3.19 / baixa 1.44. Prop 15.
- #861 #850 com #860: PASSA mas PIOR 2141 (5.2/sem), win 57.6%, +0.096R, t 3.99, +25.7%/ano (52% da #474), todos os anos positivos (pior
  +4.3% em 2022), pior mes -9.1%, 74% meses positivos, queda -19.2R, stop mediano 137 pts (max 441); ES +0.046R (t 2.03). Robustez: t
  semanal 4.30, sem 2020 2.97, 2019-22 4.03 / 2023-26 1.83, custos x2 3.55, alta 3.76 / baixa 1.10. Prop 26.
Leitura: o volume (da vela da rutura ou da noite) nao separa as ruturas falsas do NQ: o win da perna fica a 55-56% (vs 56.8% do #844)
e as carteiras perdem lucro sem ganhar win. Ao contrario da cripto (#197), no NQ o volume nao ajuda. A #850 continua a de win mais alto
com lucro >= 70% da #474. Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 01:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #857 (#817 com o 1.o fecho em
lucro depois de falhar o impulso na rutura e na noite: win 59.0%, +37.7%/ano, 77% da #474). Falta 1 ponto. A 00:18 escreveu que a
perna IBS (swing:nq-ibs-cash-allreg-1h^teto, 528 trades, win 47.5%) e agora o que prende o win. A trava na IBS ja falhou (#820: corta o
ressalto grande) e a saida no 1.o fecho das 16:00 acima da entrada (#322, win 53%) nunca foi posta na base atual. Ideia nova (grep no
IDEAS.md: o "1.o fecho em lucro so depois de falhar" das #854/#855 nunca foi aplicado a IBS), parametros fixos, sem grelha:
- **#862 nq-ibs-allreg-fpc-falha-1h** = #321 nq-ibs-cash-allreg-1h (long no fecho das 16:00 com IBS cash < 0.2, sai no fecho das
  16:00 com IBS > 0.7 ou 115 velas de 1h, stop 3 ATR de 1h no motor) + UMA regra: se no fecho das 16:00 do dia SEGUINTE a trade
  continua aberta e esta EM PERDA (fecho abaixo do fecho da vela de sinal), sai no 1.o fecho de 1h a partir dai com lucro >= 0.6 ATR(14)
  de 1h da vela de sinal (= +0.2R do stop de 3 ATR, o valor das #854/#855; sem parametro novo). Senao segue igual. Fundamento: o
  ressalto de uma liquidacao de fim de dia vem sobretudo na manha seguinte (Connors/Alvarez; a vencedora mediana da perna dura ~1 dia);
  uma que passado um dia inteiro ainda esta abaixo da entrada falhou o ressalto e o resto e ruido ate ao stop ou as 115 velas; sair no
  1.o ganho que paga os custos transforma parte dessas em pequenas vitorias (como #854: +1.4 pontos de win sem perder R). Contra:
  algumas destas so ressaltam no 2.o-3.o dia e vao ate IBS > 0.7. Nota: o preco de referencia e o fecho da vela de sinal (como #322).
- **#863 carteira #857 com a perna IBS da #862** = intra:noite-reg-trava-fpc^teto + swing:nq-ibs-allreg-fpc-falha-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc; max 3. Compara com a #857.
- **#864 carteira #857 com a perna IBS da #322** = intra:noite-reg-trava-fpc^teto + swing:nq-ibs-fpc-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc; max 3. Fundamento: o "first profitable close" de Connors (sai no 1.o fecho
  das 16:00 acima da entrada) subiu o win da IBS de 47.5% para 53% (#322) e as outras 3 pernas ja tem win >= 58%. Contra: o #322 perde
  as vencedoras grandes (+0.114R vs +0.150R).
- **#865 carteira #857 sem a perna IBS** = intra:noite-reg-trava-fpc^teto + intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc;
  max 3. Medida: a IBS e a unica perna com win < 58%; tirar a perna mede se o win passa dos 60% e quanto lucro se perde (tem de ficar
  >= 70% da #474 para servir o objetivo). Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~865 testes no NQ; mais testes = mais desconfianca; mexer outra vez na carteira escolhida pelo resultado infla o dev; so a demo prova.
Resultados #862-#865 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #857: win 59.0%, +0.104R, t 4.85,
+37.7%/ano, pior ano +13.6%; perna IBS da #857: 528, win 47.5%, +0.150R):
- #862 nq-ibs-allreg-fpc-falha-1h: REPROVADA 497 (1.2/sem), win 52.3%, +0.095R, t 1.83, +5.9%/ano, pior ano -7.9% (2024), pior mes -7.0%,
  stop mediano 200 pts (31% > 250; max 1022); ES +0.084R/467. Robustez: semanal 1.92, sem 2020 1.03, 2019-22 1.82 / 2023-26 0.72. Prop 7.
  Na carteira (^teto): 529, win 49.0%, +0.125R (vs 47.5% / +0.150R): +1.5 pontos de win por -0.025R.
- #863 #857 com a IBS da #862: PASSA mas PIOR 2892 (7.0/sem), win 59.3%, +0.100R, t 4.69, +36.0%/ano (73% da #474), pior ano +12.5%,
  pior mes -10.5%, 70.8% meses positivos, queda -21.4R, stop mediano 115 pts (max 441, 0.3% > 250); ES +0.041R (t 2.03). Robustez:
  semanal 4.97, sem 2020 4.03, 2019-22 4.29 / 2023-26 2.41, custos x2 4.03, alta 4.05 / baixa 2.27. Prop 33. Ranking 69.0.
- #864 #857 com a IBS da #322: PASSA 2876 (7.0/sem), win 59.5%, +0.103R, t 4.80, +36.9%/ano (75% da #474), todos os anos >= +20.0% (2024),
  pior mes -10.1%, 65% meses positivos, queda -18.7R, stop mediano 115 pts (max 441, 0.3% > 250); ES +0.046R (t 2.24, win 60.2%).
  Robustez: semanal 5.03, sem 2020 4.15, 2019-22 4.49 / 2023-26 2.38, custos x2 4.13, alta 4.12 / baixa 2.16. Prop 36. Ranking 68.9.
  Perna IBS #322 ^teto: 513, win 49.7%, +0.142R.
- #865 #857 sem a perna IBS: PASSA 2363 (5.7/sem), win 61.6%, +0.094R, t 4.20, +27.8%/ano (57% da #474: FALHA o lucro pedido), pior ano
  +8.4% (2025), pior mes -8.5%, queda -17.7R, stop mediano 101 pts; ES +0.029R (t 1.34). Robustez: semanal 4.44, sem 2020 3.87, 2019-22
  3.84 / 2023-26 2.14, custos x2 3.50, alta 3.73 / baixa 1.78. Prop 36.
Leitura: a saida "first profitable close" de Connors (#322) na IBS e a melhor troca: a #864 sobe o win para 59.5% com 75% do lucro da
#474 e o melhor pior ano da familia (+20%), mas e so +0.5 pontos face a #857. Sair cedo das IBS que falham o 1.o dia (#862) tira lucro.
Sem a IBS passa-se os 60% (61.6%) mas o lucro cai para 57% da #474: a IBS paga ~9%/ano que nenhuma perna de win alto substitui ainda.
Proximo passo com fundamento: uma perna nova intraday de win >= 65% e R positivo para trocar a IBS. Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 01:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #857 (win 59.0%, +37.7%/ano,
77% da #474; pernas: noite 1125 win 65.0%, rutura 1144 win 58.2%, IBS 528 win 47.5%, virada 94 win 62.8%). A 01:03 mexe na IBS; esta
sessao mexe nas DUAS pernas que a 01:03 nao toca (noite e virada do mes), com a mesma regra ja fixada nas #854/#855 ("1.o fecho de 5m
com lucro >= +0.2R depois de a trade falhar o impulso"; sem parametro novo de lucro), sem grelha:
- **#866 noite-reg-trava-fpc-abertura** = #855 noite-reg-trava-fpc + UMA regra: se na abertura das 9:30 (saida normal) a trade continua
  aberta, nunca tocou o stop, nunca chegou a +0.5R (sem trava) e o fecho das 9:29 esta abaixo da entrada, NAO sai as 9:30: sai na
  abertura da vela seguinte ao 1.o fecho de 5m entre 9:30 e 10:59 com lucro >= +0.2R, ou na abertura das 11:00 (fim da janela da
  rutura) se nao chegar la; stop igual (0.5 ATR diario). Fundamento: "tug of war" (Lou, Polk e Skouras 2019; Branch e Ma 2012): os
  retornos da noite e os da sessao cash tem correlacao negativa (quem compra de noite e quem vende de dia sao clientelas diferentes);
  uma noite que acaba em perda tende a ser devolvida na 1.a hora e meia de NY, e a saida no 1.o ganho que paga os custos transforma
  parte das saidas das 9:30 em perda em pequenas vitorias. Contra: a abertura de NY e a hora mais volatil (mais stops) e o gap fill
  como estrategia propria falhou (#730, alvo >= 1R; aqui o alvo e so +0.2R).
- **#867 tom-curto-trava-fpc** = #816 tom-curto-trava (long 16:00 do ultimo dia de bolsa do mes, sai 16:00 do 3.o dia do mes seguinte,
  stop 0.5 ATR diario, trava +1R -> +0.5R) + UMA regra: no fecho das 16:00 do 1.o dia de bolsa do mes novo (o 1.o fecho cash depois da
  entrada), se a trade continua aberta, sem trava e em perda (fecho das 15:59 abaixo da entrada), sai na abertura da vela seguinte ao
  1.o fecho de 5m depois disso com lucro >= +0.2R; senao segue igual. Fundamento: o fluxo da virada do mes (salarios/fundos de pensao)
  concentra-se no ultimo dia e no 1.o dia do mes (Ogden 1990; Etula, Rinne, Suominen e Vaittinen 2020); se no fim do 1.o dia o preco
  ainda esta abaixo da entrada o fluxo nao apareceu e o resto e ruido. Perna pequena (~94 trades: so conta dentro da carteira).
- **#868 carteira #857 com #866** = intra:noite-reg-trava-fpc-abertura^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc; max 3. Compara com a #857.
- **#869 carteira #857 com #866 e #867** = intra:noite-reg-trava-fpc-abertura^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava-fpc^teto + intra:rg2l-trava-meiodia-fpc; max 3. Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~869 testes no NQ; mais testes = mais desconfianca; mexer outra vez nas saidas das pernas ja escolhidas infla o dev; so a demo prova.
Resultados #866-#869 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #855: 1125, win 64.7%, +0.034R;
#816: 94, win 62.8%, +0.383R; #857: win 59.0%, +0.104R, t 4.85, +37.7%/ano, pior ano +13.6%):
- #866 noite-reg-trava-fpc-abertura: REPROVADA 1125 (2.8/sem), win 71.5%, +0.032R, t 1.58, stop 136 pts, pior ano -5.0% (2022), pior mes
  -6.4%, queda -10.9R; saidas tempo 597, trava 274, stop 254; ES +0.010R (t 0.54, win 71.2%). Prop 0. Perna: +6.8 pontos de win face ao
  #855 com o mesmo R (as noites em perda as 9:30 recuperam +0.2R ate as 11:00 muitas vezes). Robustez fraca sozinha (2023-26 t 0.19).
- #867 tom-curto-trava-fpc: REPROVADA por trades 94 (< 100), win 63.8%, +0.371R, t 2.28, pior ano -3.9% (2025); ES +0.266R. Prop 10. +1 ponto
  de win, -0.012R: quase igual ao #816.
- #868 #857 com #866: PASSA 2891 (7.0/sem), win 61.6%, +0.103R, t 4.75, +37.2%/ano (76% da #474), +3.1%/mes, TODOS os anos >= +18.0%
  (2025; antes +13.6%), pior mes -9.4%, melhor +17.4%, 70.8% meses positivos (consistencia media), queda -16.3R (antes -20.4R), stop
  mediano 115 pts (max 441, 0.3% > 250: cabe em 1 MNQ); ES +0.049R (t 2.40, win 62.6%). Robustez (mesmo calculo para a #857 entre
  parenteses): t semanal 5.03 (5.11), sem 2020 4.06 (4.19), 2019-22 4.46 / 2023-26 2.34 (4.47 / 2.46), custos x2 4.10 (4.19), alta 4.06 /
  baixa 2.47 (4.16 / 2.50). Prop 35 (nao compativel: noite e IBS seguram posicoes). Ranking 70.1 (4.o). Pernas: noite 1125 win 71.6%,
  rutura 1144 win 58.2%, IBS 528 win 47.5%, virada 94 win 62.8%.
- #869 #857 com #866 e #867: PASSA 2891, win 61.6%, +0.103R, t 4.74, +37.0%/ano, pior ano +18.0%, pior mes -9.4%; igual a #868 (a virada
  do mes pesa pouco). Ranking 70.1.
Leitura: PRIMEIRA carteira a cumprir o objetivo realista do CLAUDE.md: win >= 60% (61.6%) com lucro >= 70% da #474 (76%), pior ano > 0
(+18%), 1 MNQ. Mas e a 4.a mudanca seguida de saidas nas mesmas pernas (trava, meio-dia, 1.o ganho, 1.o ganho apos 9:30), escolhidas
com o resultado do dev: o win esta inflacionado e a 2.a metade (2023-26 t 2.34) e o regime de baixa (t 2.47) continuam fracos. A perna
da noite sozinha e +0.03R (t 1.58): o win alto vem de saidas pequenas. So a demo prova. Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 01:33 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #868 (win 61.6%, +37.2%/ano,
76% da #474, todos os anos >= +18%; pernas: noite 1125 win 71.6%, rutura 1144 win 58.2%, IBS 528 win 47.5%, virada 94 win 62.8%).
A IBS continua a perna de win mais baixo e a 01:03 mostrou que sair dela depois de um dia inteiro em perda (#862) tira lucro. A 01:18
mostrou o "tug of war" na noite (#866: noites em perda as 9:30 recuperam +0.2R na 1.a hora e meia de NY muitas vezes). A IBS entra
as 16:00 e tambem atravessa a noite: o mesmo mecanismo deve valer na manha seguinte. Duas linhas, parametros fixos, sem grelha:
- **#870 nq-ibs-allreg-fpc-manha-1h** = #862 com UMA mudanca: o teste de "falhou" passa do fecho das 16:00 do dia seguinte para o
  fecho da vela de 1h das 8:00 NY (acaba as 9:00, a ultima vela fechada antes da abertura do cash) da 1.a manha depois da entrada.
  Ou seja: #321 (long no fecho das 16:00 com IBS cash < 0.2; sai no fecho das 16:00 com IBS > 0.7 ou 115 velas; stop 3 ATR de 1h) +
  se no fecho das 9:00 da manha seguinte a trade continua aberta e o fecho esta abaixo do fecho da vela de sinal, sai no 1.o fecho
  de 1h a partir dai com lucro >= 0.6 ATR(14) de 1h da vela de sinal (+0.2R); senao segue igual. Fundamento: Lou, Polk e Skouras
  2019 / Branch e Ma 2012 (os retornos da noite e os da sessao cash tem correlacao negativa: clientelas diferentes); uma compra de
  liquidacao que a noite ainda empurrou para baixo tende a ser comprada na sessao cash seguinte, e sair no 1.o ganho que paga os
  custos transforma parte das perdas em pequenas vitorias. Diferente do #862 (que esperava um dia inteiro e ja so apanhava as
  falhadas de verdade). Contra: tambem corta ressaltos de 2-3 dias que comecam com uma noite em perda.
- **#871 carteira #868 com a IBS do #870** = intra:noite-reg-trava-fpc-abertura^teto + swing:nq-ibs-allreg-fpc-manha-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc; max 3. Compara com a #868.
Pedido ativo do Antonio (CLAUDE.md, prop firm): SL curto e TP ~100 pts (1:1 a 1:2), "nao quero trades sem take profit". A perna da
rutura da base (#854: win 58.2%, +0.132R, stop mediano 62 pts, intraday, fecha antes das 16:00) e a unica perna com stop curto que
passa; nao tem TP fixo:
- **#872 rg2l-trava-meiodia-fpc-tp2** = #854 rg2l-trava-meiodia-fpc com UMA mudanca: take profit fixo a 2R da entrada (stop mediano
  62 pts -> TP ~124 pts, RR 1:2, o topo do que o Antonio pediu). O resto igual (trava +1R -> +0.5R, saida das 12:00 parada em
  lucro, 1.o fecho >= +0.2R depois de falhar as 12:00, 15:55). Fundamento: compatibilidade com a Lucid (TP obrigatorio); a 2R a
  maioria das saidas ja e trava/tempo, por isso mede quanto da vantagem vem dos dias de tendencia > 2R. Contra: #759/#803 mostraram
  que cortar a cauda da rutura custa R.
- **#873 carteira #868 com a rutura #872** = intra:noite-reg-trava-fpc-abertura^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc-tp2; max 3. Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~873 testes no NQ; mais testes = mais desconfianca; mexer outra vez nas saidas das pernas ja escolhidas infla o dev; so a demo prova.
Resultados #870-#873 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #868: win 61.6%, +0.103R, t 4.75,
+37.2%/ano, pior ano +18.0%; IBS #321 ^teto: 528, win 47.5%, +0.150R; rutura #854: 1144, win 58.2%, +0.132R, t 3.29):
- #870 nq-ibs-allreg-fpc-manha-1h: REPROVADA 492 (1.2/sem), win 52.6%, +0.106R, t 2.00, +6.5%/ano, pior ano -3.2% (2026), pior mes -7.0%,
  stop mediano 199 pts; ES +0.103R/460. Prop 7. Na carteira (^teto): 524, win 49.2%, +0.133R: +1.7 pontos de win por -0.017R.
- #871 #868 com a IBS do #870: PASSA 2887 (7.0/sem), win 61.9%, +0.100R, t 4.65, +36.0%/ano (73% da #474), +3.0%/mes, TODOS os anos
  >= +19.5% (2025), pior mes -9.6%, melhor +17.4%, 71.9% meses positivos (media), queda -16.3R, stop mediano 115 pts (max 441, 0.3% > 250);
  ES +0.048R (t 2.36, win 63.0%). Robustez (mesmo calculo para a #868 entre parenteses): t semanal 4.70 (4.77), sem 2020 3.97 (4.04),
  2019-22 4.26 / 2023-26 2.40 (4.45 / 2.35), custos x2 3.99 (4.09), alta 4.02 / baixa 2.35 (4.06 / 2.48). Prop 35. Ranking 70.0 (6.o).
- #872 rg2l-trava-meiodia-fpc-tp2: REPROVADA 1144 (2.8/sem), win 58.2%, +0.059R, t 1.94, pior ano -12.7% (2020), pior mes -6.5%, queda
  -18.6R, stop 62 pts; saidas stop 449, trava 279, tempo 256, alvo 160; long +0.054R (59%), short +0.068R (57%); ES +0.003R. Prop 40.
- #873 #868 com a rutura #872: PASSA mas PIOR 2891, win 61.6%, +0.074R, t 3.89, +26.9%/ano (55% da #474: falha o lucro), pior ano +6.6%,
  pior mes -9.8%, 66.7% meses positivos; ES +0.035R (t 1.89). Robustez: semanal 3.82, sem 2020 3.21, 2019-22 3.89 / 2023-26 1.74, custos
  x2 3.15, alta 3.21 / baixa 2.20. Prop 34.
Leitura: a #871 empata com a #868 (+0.3 pontos de win, melhor pior ano, menos lucro e t): a IBS ja nao e onde se ganha win. O TP fixo
2R na rutura (pedido prop) tira 55% da vantagem com o MESMO win: as 160 trades que chegam a 2R nao pagam as que deixavam de correr
alem disso. Para a Lucid, um TP fixo de ~100-125 pts nesta rutura nao serve; ou TP largo (5R, #745) ou sem TP. A #868 continua a base.
Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 02:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #868 (win 61.6%, +37.2%/ano,
76% da #474, todos os anos >= +18%). Pontos fracos escritos nas sessoes 01:18/01:33: regime de BAIXA (t 2.47) e 2.a metade (t 2.34).
Em baixa (NQ abaixo da media de 200 fechos das 16:00) a perna da noite nao opera: a carteira so tem rutura + IBS. A noite sem regime
ja falhou com a saida simples das 9:30 (#445 noite-bear-dip -0.032R), mas nunca com as saidas de win alto que a #866 juntou (trava
+0.5R -> +0.2R, 1.o ganho >= +0.2R depois das 3:00 se em perda, e o "tug of war" depois das 9:30 ate as 11:00). Sem parametro novo
(tudo ja fixado nos #815/#855/#866), uma linha, sem grelha:
- **#874 noite-baixa-trava-fpc-abertura** = #866 noite-reg-trava-fpc-abertura com UMA mudanca: o regime passa ao contrario (so nos
  dias em que o fecho das 16:00 esta ABAIXO da media dos 200 fechos das 16:00). Long na abertura das 16:00 (seg-qui), stop 0.5 ATR
  diario, trava +0.5R -> +0.2R, 1.o fecho de 5m >= +0.2R depois das 3:00 se em perda, e se em perda as 9:29 espera ate ao 1.o fecho
  de 5m >= +0.2R ate as 11:00. Fundamento: o premio da noite existe tambem fora das subidas (Cliff, Cooper e Gulen 2008; Kelly e
  Clark 2011: quase todo o premio das acoes dos EUA e ganho fora do horario) e o "tug of war" (Lou, Polk e Skouras 2019) e mais forte
  em mercados nervosos (mais clientelas a vender de dia); com as saidas de win alto, as noites em perda devem recuperar +0.2R na 1.a
  hora e meia de NY. Contra: em baixa a volatilidade da noite e maior (mais stops de 0.5 ATR) e o #445 perdeu.
- **#875 carteira #868 + #874** = intra:noite-reg-trava-fpc-abertura^teto + intra:noite-baixa-trava-fpc-abertura^teto +
  swing:nq-ibs-cash-allreg-1h^teto + intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc; max 3 (= a noite nos dois regimes).
  Compara com a #868 (sobretudo o t no regime de baixa e na 2.a metade). Fixada antes de ver a perna.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~875 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #874-#875 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #868: win 61.6%, +0.103R, t 4.75,
+37.2%/ano, pior ano +18.0%; robustez da #868 refeita com o mesmo calculo: semanal 4.79, sem 2020 4.04, 2019-22 4.45 / 2023-26 2.35,
custos x2 4.09, alta 4.03 / baixa 2.51):
- #874 noite-baixa-trava-fpc-abertura: REPROVADA 295 (0.7/sem), win 66.8%, -0.043R, t -1.05, -2.1%/ano, pior ano -7.2% (2022), pior mes
  -3.5%, queda -15.4R, stop mediano 200 pts (a volatilidade da noite em baixa e maior); saidas tempo 150, stop 78, trava 67; ES -0.040R
  (t -1.0). Prop 10. As saidas de win alto sobem o win (66.8%), mas os stops de 0.5 ATR em baixa pagam mais do que os pequenos ganhos.
- #875 #868 + #874: PASSA mas PIOR 3185 (7.7/sem), win 62.1%, +0.089R, t 4.46, +35.6%/ano (73% da #474), pior ano +13.9% (2025), pior mes
  -11.3%, melhor +17.4%, 71.9% meses positivos (media), queda -19.0R, stop mediano 124 pts (max 441, 0.3% > 250); ES +0.040R (t 2.12).
  Robustez: semanal 4.59, sem 2020 3.75, 2019-22 4.15 / 2023-26 2.22, custos x2 3.79, alta 4.10 / baixa 1.90. Prop 35. Ranking 68.5.
Leitura: confirma o #445 com as saidas novas: em regime de baixa a noite do NQ nao paga (-0.04R), e juntar a perna PIORA justamente o
regime de baixa da carteira (t 2.51 -> 1.90). O win sobe 0.5 pontos mas a custa de lucro e de t. Em baixa, ficar de fora da noite e o
certo. A #868 continua a base. Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 02:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #868 (win 61.6%, +37.2%/ano,
76% da #474; pernas: noite 1125 win 71.6%, rutura #854 1144 win 58.2%, IBS #321 528 win 47.5%, virada 94 win 62.8%). As ultimas 5
sessoes mexeram nas SAIDAS das mesmas pernas (inflaciona o dev). Esta sessao nao mexe em saidas: usa a CONFIRMACAO DO ES (o outro
mercado, que o projeto ja usa como detetor de sorte) como filtro de ENTRADA nas duas pernas de win mais baixo, com regras ja fixadas
(a do #761; IBS < 0.2 igual a do #321). Sem parametro novo, sem grelha:
- **#876 rg2l-trava-meiodia-fpc-es** = #854 rg2l-trava-meiodia-fpc com UMA mudanca: so entra se o ES ja fechou (fecho de 1m) para la
  do SEU maximo (long) / minimo (short) da sessao Globex 18:00-9:30 desse dia, desde as 9:30 ate a vela do sinal (= regra do #761).
  Fundamento: uma rutura so do NQ e muitas vezes noticia de uma acao grande (fluxo idiossincratico que se devolve); uma rutura dos dois
  indices e fluxo do mercado inteiro (divergencia SMT; o #761 passou com esta regra na rutura com TP 5R: +0.252R, t 3.04). Intraday,
  fecha as 15:55: serve a Lucid. Contra: corta trades (~40%) e o t pode cair abaixo de 3 so por isso.
- **#877 nq-ibs-cash-allreg-es-1h** = #321 nq-ibs-cash-allreg-1h (long no fecho das 16:00 com IBS cash < 0.2, sai no fecho das 16:00
  com IBS > 0.7 ou 115 velas, stop 3 ATR de 1h) com UMA mudanca: so entra se o IBS cash do ES no mesmo dia tambem for < 0.2.
  Fundamento: a reversao de curto prazo dos indices vem de pressao de liquidez no mercado inteiro (Nagel 2012, "Evaporating Liquidity":
  os retornos de reversao sao o premio de quem da liquidez, maior quando todos vendem); um fecho fraco so do NQ e informacao da
  tecnologia (noticias tem continuacao: Chan 2003) e nao deve reverter tao bem. Contra: NQ e ES tem correlacao ~0.9, o filtro corta
  pouco; e a IBS so do NQ ja e negativa em 2024 (pior ano).
- **#878 carteira #868 com a rutura #876** = intra:noite-reg-trava-fpc-abertura^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc-es; max 3. Compara com a #868.
- **#879 carteira #868 com #876 e #877** = intra:noite-reg-trava-fpc-abertura^teto + swing:nq-ibs-cash-allreg-es-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc-es; max 3. Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~879 testes no NQ; o filtro ES ja foi visto a funcionar no #761 (nao e cego); mais testes = mais desconfianca; so a demo prova.
Resultados #876-#879 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #868: 2891, win 61.6%, +0.103R,
t 4.75, +37.2%/ano, pior ano +18.0%; #854: 1144, win 58.2%, +0.132R, t 3.29; #321: 528, win 47.5%, +0.150R):
- #876 rg2l-trava-meiodia-fpc-es: PASSA 582 (1.4/sem), win 58.9%, +0.184R, t 3.10, stop mediano 64 pts (cabe em 1 MNQ), pior ano -8.6%
  (2020), pior mes -4.6%, queda -12.9R; longs 357 +0.167R win 60.5%, shorts 225 +0.211R win 56.4%; ES +0.060R (t 1.23, win 59.2%). O
  filtro corta metade das ruturas e sobe o R por trade +0.05R (+39%) com o mesmo win: as ruturas so do NQ eram as piores (como no #761).
- #877 nq-ibs-cash-allreg-es-1h: REPROVADA por t 2.98 (< 3.0) 387 (0.94/sem), win 54% (antes 47.5%), +0.189R (antes +0.150R), stop
  mediano 204 pts, +9.1%/ano, pior ano -0.7% (2026), pior mes -7.0%; ES +0.142R. Melhora tudo face ao #321 mas fica 0.02 abaixo da fasquia.
- #878 #868 com a rutura #876: PASSA 2329 (5.6/sem), win 62.6%, +0.109R, t 4.62, +31.7%/ano (65% da #474: FALHA o lucro pedido), pior
  ano +12.3% (2024), pior mes -8.4%, 71.9% meses positivos; ES +0.057R (t 2.61). Robustez: semanal 4.68, sem 2020 3.89, 2019-22 4.65 /
  2023-26 2.01, custos x2 4.11, alta 3.69 / baixa 2.79.
- #879 #868 com #876 e #877: PASSA 2206 (5.3/sem), **win 64.0%**, +0.124R, t 5.12, +34.2%/ano (69.8% da #474: no limite dos 70%),
  +2.85%/mes, TODOS os anos >= +13.9% (2025), pior mes -8.4%, melhor +15.6%, 75.0% meses positivos, queda -13.7R (#868 -16.3R), stop
  mediano 127 pts (max 331, 0.3% > 250: cabe em 1 MNQ); ES +0.060R (t 2.71, win 63.7%). Robustez (mesmo calculo para a #868 entre
  parenteses): t semanal 5.37 (5.02), sem 2020 4.39 (4.06), 2019-22 4.86 / 2023-26 2.51 (4.46 / 2.34), custos x2 4.61 (4.09), alta 4.29 /
  baixa 2.80 (4.13 / 2.37). Melhor que a #868 em TODAS as medidas de robustez, mas com menos trades e menos lucro (-3%/ano). Pernas:
  noite 1125 win 71.6%, IBS-ES 405 (com teto) win 50.6% +0.244R t 3.29, virada 94 win 62.8%, rutura-ES 582 win 58.9%.
Leitura: a confirmacao do ES e o 1.o filtro de ENTRADA (nao de saida) que melhora a carteira: sobe o R das duas pernas e o win da
carteira para 64.0% (o mais alto com t >= 5), e a 2.a metade e o regime de baixa ficam menos fracos. Contra: a IBS-ES sozinha nao
passa (t 2.98), o filtro ja tinha sido visto a funcionar no #761 (nao e cego) e o lucro fica no limite dos 70%. So a demo prova.
Nada muda na demo sem o OK do Antonio.
Nota prop firm (sr/prop.py, Lucid Flex 50K): #876 38/100 (fecha sempre no dia, mas ~67 semanas ate passar, queda 11.5R > 10R, sem TP),
#877 32, #878 28, #879 29 (so 33% das trades fecham no dia; queda 14.5R > 10R; sem SL+TP na entrada). Consistencia: #879 MEDIA (75%
meses positivos, mas pior mes -8.4%); #876 MEDIA (57% meses positivos).
Ranking (ranking.py): #879 71.4 = 2.o (empata em pontos com a #827, o win mais alto do Top 3: 64.0%).

## Noite de testes 26-12-2026, sessao 02:33 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #868 (win 61.6%, +37.2%/ano,
76% da #474, todos os anos >= +18%; fraca na 2.a metade t 2.34 e em baixa t 2.47). A 02:18 testa o ES como filtro de entrada na
rutura e na IBS. Esta sessao nao mexe em saidas: dois filtros de ENTRADA com fundamento em pernas que a 02:18 nao toca do mesmo modo,
sem parametro novo, sem grelha:
- **#880 rg2l-trava-meiodia-fpc-sem-fomc** = #854 rg2l-trava-meiodia-fpc sem trades nos dias de decisao programada do FOMC
  (FOMC_DATES de sr/swing_ideas.py; a regra do #605). Fundamento: Lucca e Moench 2015 (o mercado fica parado/a derivar ate ao
  comunicado das 14:00) e o comunicado as 14:00 com a conferencia as 14:30 inverte o dia muitas vezes: uma rutura da manha segurada ate
  as 15:55 apanha esse ruido. O #605 tirou ~-0.14R por trade dos dias de FOMC na #473; o filtro nunca foi posto na rutura atual (#854).
  AVISO: o filtro ja foi visto a funcionar no #605 (nao e cego; resultado inflacionado). Intraday, serve a Lucid.
- **#881 noite-reg-trava-fpc-abertura-diaqueda** = #866 noite-reg-trava-fpc-abertura com UMA mudanca: so entra as 16:00 se a sessao
  cash desse dia fechou em queda (fecho da vela das 15:59 abaixo da abertura da vela das 9:30). Fundamento: reversao de curto prazo
  por quem da liquidez (Nagel 2012) e a correlacao negativa entre o retorno da sessao cash e o da noite seguinte (Branch e Ma 2012;
  "tug of war" de Lou, Polk e Skouras 2019): a venda do dia deixa preco para recuperar durante a noite; depois de um dia de subida a
  noite tende a devolver. Contra: corta ~metade das trades da perna de win mais alto (perde lucro na carteira).
- **#882 carteira #868 com a rutura #880** = intra:noite-reg-trava-fpc-abertura^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc-sem-fomc; max 3. Compara com a #868.
- **#883 carteira #868 com #880 e #881** = intra:noite-reg-trava-fpc-abertura-diaqueda^teto + swing:nq-ibs-cash-allreg-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc-sem-fomc; max 3. Fixadas antes de ver as pernas.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~883 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #880-#883 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #868: 2891, win 61.6%, +0.103R,
t 4.75, +37.2%/ano, pior ano +18.0%; #854: 1144, win 58.2%, +0.132R, t 3.29; #866: 1125, win 71.5%, +0.032R). Robustez com o calculo
desta sessao (regime = fecho das 16:00 de ontem vs media de 200; nao igual ao das sessoes anteriores no regime):
- #880 rg2l-trava-meiodia-fpc-sem-fomc: PASSA 1107 (2.7/sem), win 57.7%, +0.132R, t 3.22, stop mediano 62 pts (cabe em 1 MNQ), pior ano
  -1.3% (2020), pior mes -6.5%, melhor +14.1%, 52% meses positivos (irregular), queda -16.3R; long +0.128R (59%), short +0.139R (56%);
  ES +0.050R (t 1.24, win 59.4%). Robustez: semanal 3.45, sem 2020 3.45, 2019-22 2.39 / 2023-26 2.17, custos x2 2.66, alta 3.07 / baixa
  1.26. Prop 42. = #854: os 37 dias de FOMC ja nao custam nada na rutura com trava e saidas do meio-dia (no #473 davam -0.14R).
- #881 noite-reg-trava-fpc-abertura-diaqueda: REPROVADA 502 (1.2/sem), win 69.7%, +0.007R, t 0.23, stop mediano 136 pts, pior ano -3.2%;
  ES -0.016R. Prop 0. A noite depois de um dia cash em queda NAO e melhor (a reversao de liquidez dia -> noite nao aparece no NQ).
  Por subtracao a noite depois de dias de subida e melhor que a media; NAO testar isso agora (seria escolher pelo resultado).
- #882 #868 com a rutura #880: PASSA 2854 (6.9/sem), win 61.5%, +0.103R, t 4.70, +36.6%/ano (75% da #474), +3.05%/mes, todos os anos
  >= +17.4% (2024), pior mes -9.8%, melhor +17.7%, 69.8% meses positivos (media), queda -16.1R, stop mediano 116 pts (max 441, 0.3% > 250);
  ES +0.053R (t 2.56, win 62.6%). Robustez: semanal 4.74, sem 2020 3.98, 2019-22 4.39 / 2023-26 2.35, custos x2 4.06, alta 4.17 / baixa
  1.99. Prop 36. Ranking 69.5 (12.o). = #868.
- #883 #868 com #880 e #881: PASSA mas PIOR 2231 (5.4/sem), win 58.2%, +0.118R, t 4.39, +33.0%/ano (67% da #474: falha o lucro), pior ano
  +12.3%, pior mes -7.6%, 67.7% meses positivos, queda -26.1R, stop mediano 106 pts; ES +0.059R. Robustez: semanal 4.46, sem 2020 3.96,
  2019-22 3.75 / 2023-26 2.50, custos x2 3.81, alta 3.75 / baixa 2.06. Prop 36. Ranking 70.8 (4.o, pelo pior mes mais pequeno).
Leitura: nenhum dos dois filtros de entrada ajuda. Sem FOMC = igual (a rutura atual ja nao sofre nesses dias). A noite so depois de dias
em queda perde a vantagem toda e tira o win da carteira para baixo dos 60%. A #868 continua a base; a #879 (02:18, ES na rutura e na
IBS: win 64.0%, 69.8% do lucro) e a candidata mais robusta. Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 03:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #879 (win 64.0%, +34.2%/ano,
69.8% da #474, todos os anos >= +13.9%; o ES como filtro de entrada na rutura e na IBS foi o 1.o filtro de entrada que ajudou). A perna
que falta confirmar com o ES e a de mais trades e win mais alto: a noite (#866, 1125 trades, win 71.6%, +0.032R), hoje filtrada so pelo
regime do proprio NQ (fecho das 16:00 acima da media de 200 fechos das 16:00). Uma hipotese, duas formas fixadas antes de correr
(sem grelha, mesma media de 200, sem parametro novo):
- **#884 noite-reg-trava-fpc-abertura-esreg** = #866 com UMA mudanca: so entra se TAMBEM o ES fechou as 16:00 acima da media dos seus
  200 fechos das 16:00 (os dois mercados em regime de alta). Fundamento: a deriva da noite e um premio pago a quem segura o risco do
  mercado inteiro (Boyarchenko, Larsen e Whelan 2023, "The Overnight Drift": a deriva vem do inventario dos dealers nos futuros do S&P;
  Cooper, Cliff e Gulen 2008); quando so o NQ esta em alta e o ES nao (subida estreita, so tecnologia) o premio e menos fiavel.
  Contra: NQ e ES estao no mesmo regime ~90% dos dias; corta poucas trades e pode nao mudar nada.
- **#886 noite-esreg-trava-fpc-abertura** = #866 com o regime medido no ES EM VEZ do NQ (ES acima da sua media de 200; o NQ pode estar
  abaixo). Mesmo fundamento levado ao fim: se o premio e do mercado inteiro, o regime certo e o do mercado largo (ES). Ganha as noites
  em que o NQ caiu mais que o ES (2022, inicio de 2025) e perde as de subida so da tecnologia. Contra: o NQ abaixo da media de 200 ja
  mostrou noites sem vantagem (#874: -0.043R).
- **#885 carteira #879 com a noite #884** = intra:noite-reg-trava-fpc-abertura-esreg^teto + swing:nq-ibs-cash-allreg-es-1h^teto +
  intra:tom-curto-trava^teto + intra:rg2l-trava-meiodia-fpc-es; max 3. Compara com a #879.
- **#887 carteira #879 com a noite #886** = intra:noite-esreg-trava-fpc-abertura^teto + o resto da #879; max 3.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~887 testes no NQ; o ES ja foi visto a ajudar na #879 (a hipotese nao e cega); mais testes = mais desconfianca; so a demo prova.
Resultados #884-#887 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #866: 1125, win 71.5%, +0.032R;
#879: 2206, win 64.0%, +0.124R, t 5.12, +34.2%/ano, pior ano +13.9%):
- #884 noite-reg-trava-fpc-abertura-esreg: REPROVADA 1075 (2.6/sem), win 71.5%, +0.032R, t 1.55, stop mediano 135 pts, pior ano -5.0%
  (2022), pior mes -6.4%; ES +0.011R (t 0.54). Prop 0. = #866: o ES em regime so corta 50 noites.
- #886 noite-esreg-trava-fpc-abertura: REPROVADA 1113 (2.7/sem), win 71.3%, +0.031R, t 1.52, stop mediano 137 pts, pior ano -6.2% (2022);
  ES +0.010R. Prop 0. = #866: as noites extra (NQ abaixo da media, ES acima) nao pagam.
- #885 #879 com #884: PASSA 2156 (5.2/sem), win 63.9%, +0.126R, t 5.12, +34.0%/ano (69% da #474), pior ano +14.5%, pior mes -8.4%, 75%
  meses positivos (media), queda -13.7R, stop mediano 126 pts (0.3% > 250); ES +0.060R (t 2.72). Robustez: semanal 5.40, sem 2020 4.40,
  2019-22 4.85 / 2023-26 2.52, custos x2 4.61, alta 4.09 / baixa 2.61. Prop 29. = #879.
- #887 #879 com #886: PASSA 2194 (5.3/sem), win 63.9%, +0.124R, t 5.11, +34.1%/ano (70% da #474), pior ano +13.9%, pior mes -8.4%, queda
  -13.7R, stop mediano 127 pts; ES +0.059R (t 2.70). Robustez: semanal 5.39, sem 2020 4.40, 2019-22 4.81 / 2023-26 2.56, custos x2 4.61,
  alta 4.07 / baixa 2.64. Prop 28. Ranking 71.6 = 1.o (empata com a #879 71.4; diferenca sem significado). = #879.
Leitura: o regime do ES nao acrescenta nada a perna da noite (NQ e ES estao no mesmo regime quase sempre; nos poucos dias diferentes a
noite nao paga). A confirmacao do ES ajuda onde ha divergencia real no dia (rutura #876, IBS #877), nao no regime de 200 dias. A #879
continua a base. Nota: o prop firm conta 0.5 trades/semana nos ultimos 12 meses (a noite e a IBS saltam quase tudo com o teto de
250 pts com o ATR diario do NQ ~900+ pts). Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 03:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #879 (win 64.0%, +34.2%/ano,
69.8% da #474: falta um pouco de lucro). A 03:03 mexe no regime da noite; esta sessao nao mexe em saidas nem em filtros ja vistos:
uma perna NOVA de entrada (mais trades com a mesma vantagem = mais lucro), com as saidas ja fixadas no #854, sem parametro novo:
- **#888 rg-es-lidera** (o ES rompe primeiro, o NQ ainda nao): 9:30-11:00 NY, no 1.o fecho de 5m em que o ES fecha acima do SEU
  maximo Globex (18:00-9:30) enquanto o NQ ainda nao teve nenhum fecho de 5m acima do seu e fecha ainda dentro -> long NQ na abertura
  seguinte; espelho em short com os minimos. 1 trade por dia. Stop no extremo do NQ desde as 9:30 +-1 tick; salta se o risco > 0.4 ATR
  diario (= #473). Saidas iguais ao #854: a +1R o stop passa para +0.5R; as 12:00 sai se em lucro sem trava; se em perda as 12:00 sai
  no 1.o fecho de 5m >= +0.2R; 15:55. Fundamento: descoberta de preco entre futuros de indices dos EUA (Hasbrouck 2003: o E-mini S&P
  lidera a formacao do preco; Kawaller, Koch e Koch 1987 lead-lag futuros/acoes): uma rutura do mercado largo (ES) e fluxo do mercado
  inteiro e o NQ (beta ~1.2) tende a seguir; entrar antes de o NQ romper apanha a mesma rutura confirmada do #876 mais cedo e os dias
  em que o NQ so segue mais tarde. Contra: o stop fica mais longe (o NQ ainda esta dentro do range) e nos dias em que o NQ nao segue
  (tecnologia fraca) e uma divergencia contra nos.
- **#889 carteira #879 + #888** = intra:noite-reg-trava-fpc-abertura^teto + swing:nq-ibs-cash-allreg-es-1h^teto + intra:tom-curto-trava^teto
  + intra:rg2l-trava-meiodia-fpc-es + intra:rg-es-lidera; max 3. Fixada antes de ver a perna. Compara com a #879 (lucro: >= 70% da #474?).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~889 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #888-#889 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #879: 2206, win 64.0%, +0.124R,
t 5.12, +34.2%/ano, pior ano +13.9%; #876: 582, win 58.9%, +0.184R):
- #888 rg-es-lidera: REPROVADA 432 (1.06/sem), win 55.3%, -0.026R, t -0.45, -1.4%/ano, pior ano -8.9% (2023), pior mes -4.8%, queda
  -26.4R, stop mediano 46 pts (cabe no SL <= 50 do pedido prop); saidas stop 187, trava 135, tempo 110; longs 258 +0.098R win 60.5%,
  shorts 174 -0.209R win 47.7% (NAO filtrar so longs agora: seria escolher pelo resultado); ES -0.091R (t -1.73). Prop 23/100.
- #889 #879 + #888: PASSA mas PIOR 2636 (6.4/sem), win 62.6%, +0.099R, t 4.45, +32.7%/ano (67% da #474), +2.72%/mes, todos os anos
  >= +11.7% (2026), pior mes -9.4%, melhor +16.3%, 72.9% meses positivos (media), queda -16.0R, stop mediano 116 pts (0.3% > 250);
  ES +0.026R (t 1.27). Robustez (#879 refeita com o mesmo calculo entre parenteses): t semanal 4.08 (4.83), sem 2020 3.74 (4.39),
  2019-22 4.45 / 2023-26 1.93 (4.86 / 2.51), custos x2 3.73 (4.61), alta 3.42 / baixa 2.90 (4.29 / 2.80). Prop 32. Ranking 68.9 (18.o).
Leitura: o lead-lag ES -> NQ nao existe a esta escala (fechos de 5m): quando o ES rompe e o NQ ainda nao, o NQ nao segue mais vezes
do que devolve. A vantagem do #876 vem de os DOIS mercados romperem (confirmacao), nao de o ES liderar. A #879 continua a candidata
mais robusta. Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 03:33 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Pedido ativo do Antonio (CLAUDE.md, 2026-12-06/07): estrategia para prop firm com STOP <= 50 pts e RR 1:1 a 1:2, trades curtas, com
take profit. Na rutura Globex isto ja falhou SEM filtro (#726-#728: stop <= 50 com TP 1/1.5/2R, 437 trades, +0.047/+0.036/+0.018R,
t <= 1.02). Desde entao a confirmacao do ES (#761, #876) mostrou ser o filtro de ENTRADA que tira as ruturas so do NQ (as piores:
+0.05R por trade no #876). Hipotese: as falsas ruturas que matavam o formato curto eram sobretudo as nao confirmadas pelo mercado
largo; com o ES o formato pedido pode ficar positivo. Sem parametro novo (stop <= 50 e os TP sao os do pedido / #726-#727; a regra do
ES e a do #761/#876), duas formas fixadas antes de correr (os dois extremos que o Antonio aceita nao; 1R = o do #726, 1.5R = o meio):
- **#890 rg2l-es-50-tp15** = sinais do #473 rompe-globex-2l (1.o fecho de 5m fora do range Globex 18:00-9:30 entre 9:30 e 11:00, os
  dois lados, stop no extremo desde as 9:30 +-1 tick, salta se > 0.4 ATR diario) + filtro do ES do #876 (o ES ja fechou para la do
  SEU nivel Globex no mesmo sentido desde as 9:30) + so trades com stop <= 50 pts; TP fixo 1.5R, stop fixo (sem trava), sai 15:55
  (fecha sempre no dia: serve a Lucid). Fundamento: falha de confirmacao entre indices (Dow/Murphy; lead-lag Hasbrouck 2003) aplicada
  ao formato prop; o #876 mostrou +39% de R por trade com o filtro. Contra: corta ~metade das 437 trades (~220) e precisa de ~+0.25R
  por trade para t >= 3; o #727 deu so +0.036R.
- **#891 rg2l-es-50-tp1** = #890 com TP 1R (o do #726; win rate mais alto, que e o que o Antonio quer).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~891 testes no NQ; o filtro do ES ja foi visto a funcionar (#761, #876): o resultado nao e cego; mais testes = mais
desconfianca; so a demo prova.
- **#892 rompe-tarde-2l-es** (registado 03:40, antes de correr) = #513 rompe-tarde-2l (1.o fecho de 5m entre 14:30 e 15:30 fora do
  range do dia 9:30-14:30, segue; stop no extremo desde as 14:30 +-1 tick; salta se > 0.4 ATR; sai 15:55) com UMA mudanca: so entra se
  o ES ja fechou (1m) para la do SEU range 9:30-14:30 no mesmo sentido desde as 14:30 ate a vela do sinal. Fundamento: o #513 vinha de
  Baltussen, Da, Lammers e Martens 2021 (a cobertura de gama dos market makers e o rebalanceamento dos ETFs alavancados empurram o
  preco na ultima hora); essa cobertura esta sobretudo nas opcoes do S&P (SPX/ES), por isso um movimento da ultima hora so do NQ, sem o
  ES, nao e esse fluxo. A mesma logica de confirmacao do #876. Stop pequeno (~35 pts no #513), fecha no dia: serve a Lucid.
  Contra: o #513 era -0.003R (t -0.04) e o ES -0.084R; o filtro teria de acrescentar muito mais do que no #876.
Resultados #890-#892 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #726-#728 sem ES: 437 trades,
+0.047/+0.036/+0.018R; #513: 625, -0.003R):
- #890 rg2l-es-50-tp15: REPROVADA 217 (0.57/sem), win 45.6%, +0.069R, t 0.85, stop mediano 33 pts (cabe em 1 MNQ), +1.9%/ano, pior ano
  -7.8% (2020), pior mes -5.3%, 40% meses positivos (irregular), queda -11.5R; saidas stop 108, alvo 85, tempo 24; long 146 +0.184R
  (51%), short 71 -0.168R (34%); ES -0.041R/383 (t -0.67). Prop 49.
- #891 rg2l-es-50-tp1: REPROVADA 217, win 54.4%, +0.050R, t 0.75, stop mediano 33 pts, +1.3%/ano, pior ano -10.3% (2020), pior mes -3.2%,
  41% meses positivos (irregular), queda -13.0R; long +0.104R (57.5%), short -0.062R (47.9%); ES -0.041R (t -0.8). Prop 46.
- #892 rompe-tarde-2l-es: REPROVADA 415 (1.0/sem), win 42.2%, +0.044R, t 0.66, stop mediano 37 pts, +2.3%/ano, pior ano -21.9% (2025),
  pior mes -6.1%, queda -28.2R; saidas tempo 258, stop 157; ES -0.048R/354. Prop 39. O filtro so corta 1/3 (NQ e ES rompem juntos
  na ultima hora) e sobe -0.003R -> +0.044R: sem vantagem.
Leitura: o ES melhora o formato prop curto (+0.036R -> +0.069R com TP 1.5R; +0.047R -> +0.050R com TP 1R), mas fica longe do t 3: com
stop <= 50 pts e TP fixo a rutura Globex nao tem vantagem, mesmo confirmada. Os longs pagam e os shorts nao; NAO filtrar por isso
(seria escolher pelo resultado). O formato prop pedido (stop <= 50, RR 1:1-1:2) continua sem estrategia; a #761 (stop <= 100, TP 5R)
e a #879 continuam as referencias. Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 04:03 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Objetivo (CLAUDE.md): win rate >= 60% com lucro >= 70% da #474 (+34%/ano), pior ano > 0, 1 MNQ. Base: #879 (win 64.0%, +34.2%/ano,
69.8% da #474, pior ano +13.9%, MAS pior mes -8.4%: falha o "meses negativos nunca abaixo de -3%" do ranking, e 33% das trades com
TP/no dia: prop 29). As ultimas sessoes mexeram em filtros de entrada; esta mexe em REGRAS DE RISCO ja usadas no projeto (sem
parametro novo, sem grelha) e na perna de rutura que o Antonio aceita para a prop (com TP):
- **#893 carteira #879 com a rutura #761 em vez da #876** = intra:noite-reg-trava-fpc-abertura^teto + swing:nq-ibs-cash-allreg-es-1h^teto
  + intra:tom-curto-trava^teto + intra:rg-es-confirma; max 3. Fundamento: o Antonio nao quer trades sem take profit e a #761 (a mesma
  rutura Globex confirmada pelo ES, stop <= 100, TP 5R) passou sozinha (t 3.04) e e a 1.a do ranking prop. Contra: win 40% puxa o win
  da carteira para baixo dos 60%.
- **#894 carteira #879 com paragem mensal a -3R** = a #879 igual com mix_lab --mes-stop 3 (nao abre trades no resto do mes depois de
  -3R fechados no mes; o 3 e o da C20 / portfolio.py --month-stop 3, fixado em 2026-11-18). Fundamento: o objetivo do Antonio e o
  ranking pedem meses nunca abaixo de -3%; os maus meses da #879 (-8.4%) sao sequencias de perdas em regimes de volatilidade (perdas
  correlacionadas), e parar corta a cauda. Contra: tambem corta as recuperacoes no mesmo mes (os meses maus podem acabar positivos).
- **#895 carteira #879 com saida parcial a +1R** = a #879 com mix_lab --parcial 1.0 (fecha metade a +1R e stop do resto na entrada;
  so pernas intra; caminho escrito no CLAUDE.md para subir o win rate). Fundamento: as pernas intra da #879 tem trava/fpc mas nao
  parcial; a metade a +1R transforma parte das trades que voltam para tras em ganhos. Contra: corta a cauda dos grandes ganhos
  (R/trade pode cair abaixo dos 70% da #474).
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~895 testes no NQ; mais testes = mais desconfianca; so a demo prova.
Resultados #893-#895 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #879: 2206, win 64.0%, +0.124R,
t 5.12, +34.2%/ano, pior ano +13.9%, pior mes -8.4%; robustez da #879 refeita com o mesmo calculo: semanal 4.83, sem 2020 4.37,
2019-22 4.85 / 2023-26 2.53, custos x2 4.61, alta 4.60 / baixa 2.37):
- #893 #879 com a rutura #761: PASSA 2073 (5.0/sem), win 60.3%, +0.135R, t 5.06, **+35.0%/ano (71% da #474)**, +2.94%/mes, pior ano
  +17.1% (2026), pior mes -7.3%, melhor +18.3%, 66.3% meses positivos (media), queda -16.7R, stop mediano 127 pts (0% > 250); ES +0.074R
  (t 2.92). Robustez: semanal 4.71, sem 2020 4.28, 2019-22 4.64 / 2023-26 2.61, custos x2 4.59, alta 4.65 / baixa 2.19. Prop 32 (22% com
  SL+TP). Ranking 71.5 = 2.o. Cumpre o alvo realista (win >= 60%, lucro >= 70% da #474, pior ano > 0), mas no limite dos dois.
- #894 #879 com paragem mensal -3R: PASSA mas PIOR 1745, win 64.9%, +0.103R, t 4.08, +22.5%/ano, pior ano +2.1%, pior mes -4.4%;
  2023-26 t 1.11, baixa 1.43; ES +0.037R. Prop 27. A paragem corta mais recuperacoes do que perdas.
- #895 #879 com parcial a +1R: PASSA mas PIOR 2206, win 64.0% (igual), +0.109R, t 5.01, +30.1%/ano, pior ano +11.7%, pior mes -8.4%;
  2023-26 2.44, baixa 2.11; ES +0.055R. Prop 28. Com trava/fpc nas pernas, a parcial so corta os ganhos grandes.
Leitura: as regras de risco (paragem mensal, parcial) nao ajudam a #879; trocar a rutura com trava pela com TP 5R (#761) troca 3.7
pontos de win por +0.8%/ano e um pior ano/mes melhor. A #879 (win) e a #893 (lucro, todas as ruturas com TP) sao as duas candidatas.
Nada muda na demo sem o OK do Antonio.

## Noite de testes 26-12-2026, sessao 04:18 (agente; registado ANTES de correr; futuros reais 2019-2026, custos MNQ, ES confirmacao)
Pedido ativo do Antonio (CLAUDE.md, 2026-12-07): "estrategia compativel com SL curto e TP ~100 pts (1:1 a 1:2)". Ja falhou: stop
<= 50 com TP 1/1.5/2R (#726-#728, #890/#891: a rutura com stop de 33 pts nao chega a t 1). Nunca foi testado o TP FIXO em PONTOS que
o Antonio escreveu (~100 pts) sobre a #761 (1.a do ranking prop: rutura Globex 9:30-11:00 confirmada pelo ES, stop no extremo do dia
<= 100 pts e <= 0.4 ATR, TP 5R; win 40%, +0.252R, t 3.04). Os #890/#891 cortavam as trades com stop 50-100 pts, que sao as dos dias
com mais espaco. Sem parametro novo: 100 pts e 1:2 sao os numeros do pedido.
- **#896 rg-es-tp100**: sinais e stop da #761; TP = 100 pts da entrada (escala do ES 0.28), mas nunca mais de 2R (stop < 50 pts ->
  TP 2R, para o RR ficar no 1:1 a 1:2 pedido); stop fixo; sai 15:55 (fecha no dia: Lucid). Fundamento: a rutura confirmada pelos dois
  indices e fluxo amplo (Hasbrouck 2003); 100 pts e ~1 range medio de 1h do NQ, alcancavel no dia de tendencia. Contra: o #872 (TP 2R
  na rutura #854) cortou 55% da vantagem: o lucro da #761 vem da cauda (5R).
- **#897 rg-es-tp100-trava** = #896 com a trava do #807 (a +1R o stop passa para entrada + 0.5R). Fundamento: a trava subiu o win
  rate em todas as pernas onde entrou (#807: 39% -> 53%) e o Antonio quer win rate alto no formato prop. Contra: com TP <= 2R a trava
  corta trades que iam ao alvo.
Reportar: win rate, R/trade, t, trades/semana, %/ano, pior ano/mes, stop mediano, ES, nota prop firm. Robustez completa se passar.
AVISO: ~897 testes no NQ; o formato prop curto ja falhou 15+ vezes; mais testes = mais desconfianca; so a demo prova.
Resultados #896-#897 (2019-2026, futuros MNQ com custos; #474: win 46.7%, +0.136R, t 5.19, +49%/ano; #761: 449, win 40.1%, +0.252R,
t 3.04; #890/#891 stop <= 50: t 0.85/0.75):
- #896 rg-es-tp100: REPROVADA 449 (1.1/sem), win 45.7%, +0.128R, t 2.15, +7.2%/ano, pior ano -7.2% (2020), pior mes -4.8%, 58.5% meses
  positivos (media), queda -13.6R, stop mediano 52 pts (cabe em 1 MNQ); saidas stop 221, alvo 162, tempo 66; long 284 +0.172R, short
  165 +0.052R; ES +0.038R (t 0.75). Prop 49/100.
- #897 rg-es-tp100-trava: REPROVADA 449, win 55.0%, +0.112R, t 2.18, +6.3%/ano, pior ano -12.1% (2020), pior mes -4.3%, 57.4% meses
  positivos (media), queda -17.3R; saidas stop 184, alvo 112, trava 110, tempo 43; ES -0.008R. Prop 49/100.
Leitura: o TP de 100 pts (RR <= 1:2) e o formato prop curto mais perto de passar ate hoje (t ~2.2, contra < 1 com stop <= 50), mas
corta metade do R da #761 (+0.252R -> +0.128R): a vantagem da rutura confirmada esta nos dias de tendencia que vao alem dos 100 pts.
A trava sobe o win 9 pontos e nao muda o t. Nao ha estrategia provada no formato pedido; a #761 (TP 5R) continua a referencia prop.
Nada muda na demo sem o OK do Antonio.
