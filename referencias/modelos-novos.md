# Modelos novos de reel (3, 5 e 6), aprovados em 17/12/2026

Gerador: `scripts/reels/modelos_novos.py` (o formato do config.json está no topo do arquivo). Os modelos 1 e 2
continuam no `reels.sh`. A agenda reveza 1, 2, 3, 5 e 6, sem repetir o mesmo modelo em dias seguidos.

| Modelo | Tela | Serve pra |
|---|---|---|
| 3 · dividida | vidro com as cenas em cima (fundo = a própria fala desfocada), pessoa embaixo em corte reto, legenda em vidro na divisão (y 920) | qualquer fala; cena didática o tempo todo |
| 5 · explicativa | pessoa em tela cheia; nos intervalos `info` o fundo desfoca e o vidro ocupa a tela; nos `dividida` o vidro encolhe pra cima e a pessoa sobe embaixo | fala com número, comparação ou conta |
| 6 · animação com personagem | só a voz; na tela um personagem desenhado (SVG/HyperFrames, grátis) vive a história da fala, sincronizado palavra a palavra (cena `html`). Nunca parece o cliente nem pessoa real. **Nunca mais b-roll de banco** (reprovado 17/12/2026) | bastidor com terceiro na cena, fala sem rosto bom, história |

## Ordem (sempre)
1. Assistir e transcrever o bruto; escrever `roteiro_criativo.md` na pasta (ideia numa frase + tabela fala | tela | movimento | som).
2. `config.json` com `fala` (trechos em ordem, sem tomada repetida) e `modelo`; `preparar`.
3. Ler `edit/palavras.txt` e escrever as `cenas` com os tempos do vídeo final, cada objeto NA palavra que explica.
   Transcrição errada vira `trocas` (ex.: "a pesar" -> "apesar"; "eu falei" no lugar de "fala aí").
4. `montar` (check sem erro), `render` só com `pgrep -f '^sh .*reels/reels\.sh'` vazio (um render pesado por vez no Mac).
5. Conferir `folha.jpg`: nada sobre olhos e boca, texto legível, nada fora da tela.

## Regras aprendidas
- **18/12/2026, reprovado de novo (print do d_cultura aos 0:13): rosto pequeno e baixo, persiana em volta.** Zoom fixo
  pequeno pra caber toda inclinação deixa o rosto longe. Agora a metade de baixo do 3 é um recorte que ACOMPANHA o rosto,
  suavizado (`seguir_rosto.py`): rosto com ~45% da largura, cabeça inteira com folga pequena acima do cabelo, o quadro
  anda devagar quando ele se inclina. Com o rosto grande assim os olhos ficam perto do meio da área (cabeça inteira manda).
  Fundo atrás dos cartões: vidro escuro só com as cores do vídeo (`fundo_vidro`), nunca a pessoa desfocada (duplica e polui).
  Desenho em SVG (metrônomo, balança): padrão vidro (branco translúcido com borda clara), peças presas onde giram
  (pivô do pêndulo no corpo), movimento suave. Nada solto, nada chapado.
- **18/12/2026, reprovado: "vc é burro? olha esse corte".** Pessoa na metade de baixo com a cabeça inteira, folga pequena
  acima do cabelo e olhos o mais alto possível; rosto grande mas NUNCA cortado. O zoom sai do rosto detectado em cada vídeo
  (`seguir_rosto.py` com `rosto_medio.py`), nunca valor fixo: zoom 1,6 num recorte de call, que já vem fechado, mostrou só
  do nariz ao peito. Recorte de call pra tela dividida: `meet_vertical.py ... 0.5`. O montar avisa quando o rosto sai do quadro.
- Cartão nunca escreve o que a legenda já mostra (uma camada de fala só): o montar para se o texto de um cartão aparecer na
  fala daquele trecho ("A responsabilidade é sua" com a legenda "a responsabilidade é sua"). O cartão diz o que a fala NÃO diz.
- Legenda fora do rosto: no modelo 5 ela vai abaixo do queixo mais baixo do vídeo (calculado); no 3 fica na divisão, acima da cabeça.
- Conferir a `folha.jpg` (1 quadro por segundo) inteira antes de mandar: rosto cortado, texto repetido ou legenda no rosto não sai.
- **17/12/2026: "o rosto dele não pode ficar tão longe. O centro da atenção ali tem que ser o rosto."** Na metade de
  baixo (modelo 3) o recorte é FECHADO no rosto e acompanha ele (regra de 18/12 acima), cabeça e ombros, quase nada de fundo. Nunca a pessoa
  pequena com a parede em volta. Também: a parte de cima nunca fica sem cena (cada cena começa onde a outra termina).
- **17/12/2026, reprovado: "preciso de mais criatividade, e o video narrado com videos de banco nao gostei, melhor fazer animacao com personagem".**
  Tela dividida com cartões de vidro em sequência é o padrão SEM ideia: não basta. Todo reel começa pela ideia criativa no
  roteiro (gancho visual nos 2 primeiros segundos, uma metáfora que carrega o vídeo, a virada e, quando couber, um personagem),
  mandada em até 5 linhas pro ok ANTES de renderizar. Imagem de IA só pelo ChatGPT do Cleysson: se o personagem precisar, parar e pedir.
- Mínimo de 30 s de fala útil. Dois brutos curtos da mesma conversa podem virar um só (fala de um, resposta de outro).
- Terceiro na gravação (convidado, cliente): modelo 6, só a voz dele; o rosto nunca aparece.
- Legenda sem desfoque na entrada: muito `filter: blur` junto deixa o começo do render preto (aviso do check em ~40 elementos).
- Número inventado não entra (barras comparam sem número). Texto em inglês ou palavra ruim no banco ("SCAM", "PAST DUE"): trocar o clipe.
- `transform` em CSS num elemento que o GSAP anima dá erro no check: usar `fromTo` com o valor inicial.


## Reprovado (17/12/2026)

"nao gostei do video narrado nem novelinha": reel só narrado, sem o rosto de quem fala, não se usa, nem com animação de personagem. A animação vai por cima da pessoa no modelo 3 ou 5. O modelo 6 fica só pra quando o cliente pedir.

## Animação com personagem, não com palavra (17/12/2026)

"Nessas animações que a gente está fazendo, é melhor ter bonequinhos, representações, emojis, do que você só escrever a palavra" e "Tá fraco de criatividade, de sonoplastia na hora certa".
- Cada ideia da fala vira imagem: bonequinho, objeto ou emoji animado. Cartão só com palavra é o último recurso.
- A animação nasce do gesto da pessoa: se ela abre a mão ou aponta, o elemento sai dali, preso à mão no quadro.
- Toda entrada, impacto e virada tem som no quadro exato: pop, whoosh, impacto ou sino, do banco do curso. Conferir a sincronia ouvindo.
- O roteiro criativo descreve, cena a cena, o boneco ou objeto e o som de cada momento.

- Modelo 5 (18/12/2026): duas cenas seguidas no layout "info" com vao menor que 0,5 s viram um intervalo so, senao o rosto pisca entre elas.

- 18/12/2026 (Bruno, modelos 3 e 5): o `preparar` deixou 27 pausas de 0,25 a 0,5 s que o portão reprova, e o `render` não roda portão. Sempre rodar `helpers/portao.py` no final do 3 e do 5. Pausa sobrando: `corte_seco.py edit/fala.mp4 --pausa-max 0.12 --pausa-min 0.2 --limiar <th do portão>` ANTES de escrever as cenas (depois disso, remapear os tempos das cenas pelas palavras). Título de vidro fora do layout "info" passa da borda com mais de ~20 letras: `tam` 50 ou texto curto.

- 19/12/2026 (Bruno): `"banco": [[arquivo, de, ate, ss]]` agora vale também nos modelos 3 e 5: trecho mudo em tela cheia, acima das cenas e abaixo da legenda, com fusão de 0,25 s. Não deixar cena começar dentro do trecho (no 08 o número foi pra depois). Trecho de terceiro com legenda gravada: recortar a parte de cima antes.
- 19/12/2026 (Bruno, correção): 1 trecho de banco só e pouco: anúncio leva 4 a 9 trechos de 2 a 3 s, e o clipe pode repetir entre vídeos do mesmo cliente. Bruto aberto (teto vazio em cima da cabeça) não fica em tela cheia: modelo 3 com cartão em cima o tempo todo, sem buraco entre cenas (conferir a folha a cada 3 s). HTML desenhado pra tela cheia (modelo 5) tem que caber na metade de cima ao virar modelo 3 (envolver num `<g transform="translate(..) scale(0.55)">`).
- 19/12/2026: o preparar passa ao corte_seco o limiar do portao (fala - 20 dB). Com o automatico (~-52 dB) o 01 e o 06 do Bruno sairam com 10 a 20 respiros. Final com respiro: `corte_seco.py <final> --limiar <th do portao>` e conferir a transcricao contra o palavras.txt.
