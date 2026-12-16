# Motion 3D, video de banco, cor e emendas (reels robusto)

Aprendido num reel de fala robusto em 15/12/2026. O que e do cliente (cor, fonte, quais trechos) fica na ficha
dele; aqui fica so o jeito de fazer.

## Entrevista do motion (antes de montar, uma pergunta por cartao)

Ler a fala do corte (`edit/fala_do_corte.md`) e propor trechos CONCRETOS, com o segundo e a frase:

1. **Em quais trechos entra 3D?** (multipla) Cada opcao ja diz a cena: "aos 11 s, 'tudo passa por ele': funil 3D
   em que as tarefas travam num gargalo", "piramide 3D dos 3 niveis", "pilha de moedas lucro x faturamento".
   Conceito de negocio vira objeto que se entende sem ler: gargalo = funil, hierarquia = piramide de andares,
   dinheiro = moedas, processo = esteira/caminho.
2. **Onde o 3D fica?** Tela dividida (recomendado: 3D em cima, pessoa embaixo), tela cheia, ou moldura com
   fundo desfocado.
3. **Visual do 3D?** Realista de estudio (recomendado: fundo claro, material de verdade, cor de destaque so no
   detalhe, sombra no chao), escuro premium, ou bonecos estilizados.
4. **Em quais trechos entra video de banco?** (multipla) Proposta pela fala: "apagador de incendio" = executivo
   atolado no telefone; "fracionar responsabilidades" = equipe dividindo tarefa; "ferias" = praia.
5. **Como o banco entra?** Tela cheia 2 a 3 s com a voz continuando e a legenda por cima (recomendado),
   tela dividida, ou quadrinho.

"Quanto mais didatico, melhor": cada objeto aparece NA palavra que ele explica, com rotulo curto preso nele.

## 3D de estudio (`scripts/cenas3d_estudio.py`)

- Base: o motor 3D do curso (`compositions/cenas/3d/motor-three.js`, guia `$SK/references/3d.md`). Infografico
  chapado (card, lista, painel de vidro) foi reprovado como "motion ruim": quando pedirem motion de qualidade,
  e 3D de verdade.
- Tela dividida: bloco `moldura` no trecho com `"moldura": {"caixa": [140, 1000, 800, 880]}` no topo do
  projeto, e a cena com `area` `[140, 320, 940, 960]` e `recorte`. Titulo numa faixa propria em cima
  (y 230 a 320), fonte do cliente que EXISTE em `assets/fontes` (Montserrat do kit veio com 0 KB: confira o
  tamanho do arquivo; fonte vazia cai em serifa).
- **Tudo dentro da zona segura** x 140 a 940: titulo, rotulos e a janela 3D. Com x 70 a 1010 o portao reprova
  ("texto fora da zona segura").
- A cena comeca no `de` da moldura, mas so aparece em `moldura.fechada_em` (o aviso do build sobre isso e
  esperado quando a cena ja usa `fechada_em`).
- Camera: `distanciaQueCabe(..., folga 1.0 a 1.12)`. Folga 1.2 ou mais deixa o objeto pequeno no celular.
  Rotulo `tamanho` 36 a 42. Giro lento de 30 a 50 graus no trecho todo; empurrao de camera pequeno (o grande
  joga objeto pra fora do quadro e por cima do titulo).
- Teste de 5 s de CADA cena antes do video todo (`build.py amostra <de> <ate>`, `hf render --quality draft`),
  folha de quadros com 3 a 4 momentos por cena. Para isso o montador do projeto precisa de um modo "so monta,
  sem render".

## 3D sem colisao (treinamento obrigatorio antes de montar cena)

Reprovado em 15/12/2026: "blocos um ultrapassando o outro, uma placa ficando em cima do boneco". O motor nao tem
fisica: nada impede dois objetos de ocuparem o mesmo lugar. Quem garante e a conta, feita ANTES de escrever.

1. **Planta baixa no papel.** Para cada objeto: posicao final, meia-largura (cubo girado no proprio eixo ocupa
   o meio-lado x 1,42, o canto) e altura de baixo e de cima. Escrever a conta num comentario na cena.
2. **Folga minima 0,03 m** entre quaisquer dois objetos parados, e entre objeto e parede (funil, caixa, mesa).
   Objeto dentro de algo inclinado: calcular o raio da parede NA ALTURA DO FUNDO do objeto, nao no centro.
3. **Ordem de chegada.** Quem chega depois nunca pousa onde ja tem alguem. Andar de cima de piramide ou pilha:
   os bonecos do andar de baixo ficam so na faixa que sobra de fora (entre a borda do andar de cima e a borda
   do seu), nunca debaixo do andar que ainda vai cair. Faixa menor que 0,5: aumentar o andar de baixo.
4. **Caminho livre.** Objeto que cai ou anda: conferir a trajetoria inteira, nao so o ponto final. Cair na
   vertical, sem girar inclinado (inclinado, o canto entra no vizinho); girar so no proprio eixo vertical.
   Coluna de queda nao pode cruzar a altura de outro objeto ja parado naquela coluna.
5. **Pilha:** cada peca comeca exatamente no topo da de baixo (altura + 0,005). Detalhe colado (aro, borda,
   etiqueta) fica DENTRO da espessura da peca, nunca saindo pra cima.
6. **Pouso com destino:** o que desce ate um personagem pousa AO LADO dele, no chao ou no pedestal, nunca na
   cabeca. Conferir altura da cabeca (corpo + raio da esfera).
7. **Sintaxe conferida:** o `cenas3d_estudio.py` passa o JS de cada cena no `node --check` e para com erro; cena
   com erro de JS nao aparece no render e nao da erro nenhum (reprovado em 15/12: a piramide sumiu inteira).
   **Assercao na cena:** `console.assert(<folga> >= 0.03, "[cena] X encosta em Y")` em toda conta de vizinho e de
   faixa (o `cenas3d_estudio.py` ja tem no funil e na piramide). Mudou tamanho ou quantidade: a assercao avisa.
7b. **Rotulo nao cruza rotulo.** Com a camera girando, rotulos de lados opostos se encontram no meio da tela.
   Todos do mesmo lado, cada um preso num canto diferente em altura (andar 1, 2, 3), e nenhum cobrindo peca
   que esta chegando. Conferir no fim do giro, que e onde eles mais se aproximam.
8. **Conferir olhando:** folha de quadros a cada 0,5 s DE CADA cena 3D (nao 1 quadro por cena), com zoom nos
   pontos de contato (pilha, pouso, borda da placa). Qualquer peca atravessando outra = refaz a conta, nunca
   "ninguem vai notar".

## Video de banco (Pexels, gratis)

- Achar: busca no navegador `https://www.pexels.com/search/videos/<termo em ingles>/?orientation=portrait`
  (o curl leva 403 na busca). Pegar os ids dos links `/video/<nome>-<id>/`.
- Baixar: `curl -sL -A "Mozilla/5.0" -o <id>.mp4 https://www.pexels.com/download/video/<id>/` funciona direto.
  Baixar 4 a 5 candidatos por trecho e montar uma folha de quadros pra escolher olhando.
- Escolha: alto padrao (escritorio bonito, gente bem vestida), ninguem parecido com o cliente, nada de cena
  popular ou caida.
- Preparar: `ffmpeg -ss 1 -i <id>.mp4 -t 3.4 -an -vf "scale=1080:1920:force_original_aspect_ratio=increase,
  crop=1080:1920,fps=30,format=yuv420p" -c:v libx264 -crf 16 assets/banco_<nome>.mp4`.
- Entrar: bloco `{"cena": "prova", "de": a, "ate": b, "arquivo": "assets/banco_<nome>.mp4", "encaixe": "cobrir"}`
  sem rotulo, 2 a 3 s, a voz continua e a legenda fica por cima. A cor final da ficha passa por cima de tudo e
  casa o banco com o resto.

## Cor: escolher olhando, sem renderizar o video

"Precisa de mais vida" / "ta apagado": tirar UM quadro do bruto e montar 4 versoes lado a lado (atual + 3
opcoes, da mais leve a mais forte) com o filtro de cada uma e mostrar. O escolhido vira um arquivo em
`grades/` da ficha do cliente (`"grade"` no json). Base que funcionou para "mais vida" sem estourar:
`eq=gamma=1.03:brightness=0.01:saturation=1.12,curves=all='0/0.02 0.25/0.23 0.5/0.52 0.75/0.79 1/0.99',`
`colorbalance=rs=-0.02:bs=0.02:rm=0.01:bm=-0.01,vignette=angle=PI/8,unsharp=5:5:0.4`.
Cor de destaque: conferir no perfil do cliente. Laranja #FF8A00 foi lido como "amarelo"; o certo era o da marca.

## Emendas

- Fusao de quadros nas emendas foi reprovada ("bem ruim"); luz e flash tambem. Quando a referencia do cliente
  e corte seco, a emenda e **corte seco com o zoom alternando aberto e fechado** a cada corte (1,0 e 1,45): o
  pulo some porque o quadro muda de tamanho. Sem whoosh em emenda comum.

## Respiros do portao: conferir antes de cortar

- O portao acha "respiro" por volume. Fala baixa tambem cai nisso. Antes de cortar: `silencedetect` no trecho
  (-35 e -25 dB) e as palavras do Whisper do bruto. So corta onde nao ha palavra.
- Depois do recorte: comparar a lista de palavras antiga com a nova (difflib). Nenhuma palavra pode sumir (um
  corte em 78,72 s comeu o "Mais" de "Mais organizado"; o certo era cortar so o silencio de verdade).
- Correcao manual de transcricao (`palavras_onda.json`) se perde ao refazer o corte: reaplicar e reindexar.
- Tempos fixos no projeto (moldura, cenas, banco) mudam: mapear velho -> fonte -> novo pelo `cut_timeline.json`
  (guardar uma copia do antigo antes), e tambem o `topo_cabeca.json`.

## Velocidade (sem perder qualidade)

- **Sempre 1080x1920, nunca 4K** (ordem do Cleysson, 15/12/2026: "nao fazer em 4K, sempre 1080p ja ta bom, mas sem
  perder qualidade nessa compressao"). O bruto 4K entra so como fonte: o corte de trabalho (`output` do
  `edl_manual.json`), a estabilizacao e o render saem em 1080. Compressao sem perda visivel: corte do curso sai em crf 18 (ok), estabilizacao
  em `-crf 14 -preset medium -pix_fmt yuv420p`, final de entrega em `-crf 16` ou menos (nunca o padrao 23), audio
  AAC 192k. A versao leve so pra previa no celular (720p, crf 22) nunca vai pro cliente.
- Zoom alternado nas emendas em 1080: cada 0,1 de zoom amplia a imagem; acima de 1,25 a imagem amolece um pouco.
  Ficha pedindo zoom maior: avisar o cliente uma vez e conferir a nitidez no quadro com zoom.
- Ajuste pequeno (cor, texto, uma cena): testar so o trecho de 5 s que mudou.
- Uma estabilizacao por vez: duas rodando nos mesmos arquivos (`t.trf`, `cut_estab.mp4`) misturam o resultado.
- Depois de refazer o corte, conferir se `proj/assets/cut.mp4` e o corte novo (o link entre os dois quebra
  quando o render reescreve o arquivo): `cp edit/cut.mp4 proj/assets/cut.mp4` e comparar a duracao.
- `EOFError: No data left in file` no `corte_por_onda.py` = cache da onda corrompido em `edit/regions/onda_*.npy`:
  mover o arquivo pra fora e rodar de novo (ele refaz).

## Portao

Ler a saida INTEIRA do `portao.py`, nao so as linhas de volume e quadro preto: "REPROVOU" com respiro ou texto
fora da zona segura passa batido num grep. Texto que ja existe na cena (placa na parede) e aviso aceito: dizer
qual.
