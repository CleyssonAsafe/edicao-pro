# Reels no molde v7 (aprovado pelo Cleysson em 16/12/2026)

**FORA DE CIRCULACAO (18/12/2026, Cleysson: "esse modelo ... é antigo e nao gosto dele, pode até tirar ele de circulação").** Nao usar em video novo. Usar os modelos 1, 2, 3, 5 e 6.

O que sai: gancho (a frase mais forte do video, repetida depois no lugar dela) com a headline de contexto por cima
em 3 pesos, legenda de ate 3 palavras com a palavra falada na cor de destaque (acima da cabeca quando cabe), 1 a 2
frases grandes, corte seco com zoom alternando 1,0 e 1,45 a cada emenda, 3D de estudio em tela dividida (3D em
cima, pessoa embaixo), video de banco em tela cheia de 2 a 3 s com a voz seguindo, sons do curso, cor da ficha,
trilha livre 23 dB abaixo, -14 LUFS, 1080x1920, sem fecho.

## Antes do primeiro video no computador

`sh ~/.claude/skills/edicao-pro/scripts/reels/verificar.sh` tem que dizer "Tudo certo". O `reels.sh` roda ele
sozinho e para se faltar algo.

## Passo a passo de um video

1. **Assistir e transcrever o bruto** (`editor-video`, transcricao por palavra). Ler a fala por frase com o tempo.
2. **Escolher**: o gancho (frase mais forte, 3 a 5 s), os trechos da fala (sem tropeco nem frase recomecada),
   onde entram o 3D (2 a 3 cenas de 6 a 15 s, cada uma ilustra UMA ideia que tem estrutura: lista, etapas,
   comparacao, meta, funil), o banco (2 a 3 trechos de 2 a 3 s numa palavra concreta) e 1 a 2 frases grandes.
   Nada disso se sobrepoe: 3D, banco e frase grande em janelas separadas.
3. **Banco**: Pexels gratis, sem chave. Busca `https://www.pexels.com/search/videos/<termo em ingles>/?orientation=portrait`,
   miniatura `https://images.pexels.com/videos/<id>/pictures/preview-0.jpeg` (montar uma folha e olhar antes),
   baixar `https://www.pexels.com/download/video/<id>/` e passar pra 1080x1920 ate 8 s (ffmpeg, crf 16).
   Alto padrao, ninguem parecido com o cliente, rosto de terceiro sem close.
4. **Config** `<pasta do video>/config.json` (modelo abaixo). Rodar `sh scripts/reels/reels.sh <config.json>`
   em segundo plano (corte, estabilizacao, projeto, render: 10 a 20 min em 1080p). Um de cada vez.
5. **Conferir**: o portao tem que PASSAR (aviso aceito so de texto que esta na cena, placa por exemplo). Abrir cada
   `edit/folha3d_<id>.jpg` (um quadro a cada 0,5 s): nada atravessando nada, rotulo sem cruzar, texto inteiro.
   Folha do video a cada 1 a 2 s: legenda fora do rosto, frase grande inteira.
6. **Ajuste**: mudou 3D, frase, banco ou tempo: editar o config e `reels.sh <config> --so-montar` (pula o corte).
   Mudou trecho: rodar inteiro.
7. **Previa** 720p (`renders/<nome>_720.mp4`) no link de previa e mandar o link. Nada vai pro cliente sem o ok.

## Config comentado

Todo tempo e uma ANCORA: numero (segundos do video ja cortado) ou palavra da fala. Palavra procura a partir do fim
do gancho: `"apagador"`, `{"palavra": "seu", "n": 2}` (a 2a vez), `{"palavra": "Quando", "depois": 21, "desloca": -0.36}`.
Cuidado: a palavra casa pelo COMECO (`"Se"` acha "semanas"); na duvida use `n` ou outra palavra.

```jsonc
{
 "nome": "cliente_presidente",                 // renders/<nome>.mp4
 "cliente": "nome-do-cliente",               // ficha em ~/.claude/fichas-clientes/edicao/
 "bruto": "~/Videos/IMG_0001.MOV",
 "transcricao": "~/Videos/edit/transcripts/IMG_0001.json",   // padrao: <pasta do bruto>/edit/transcripts/<nome>.json
 "trechos": [[24.95, 28.45], [4.15, 7.95, 16], [12.3, 14.2]],  // segundos do BRUTO; o 1o e o gancho; 3o numero = ganho em dB (fala baixa)
 "trocar_fala": [{"de": 3.25, "ate": 6.12, "texto": "..."}],  // so onde o Whisper errou
 "headline": [["p", "por que tem presidente que"], ["B", "NAO CRESCE"], ["s", "trabalhando o dia inteiro?"]],  // p=Bold, B=Black, s=fonte de titulo da ficha
 "head_ate": {"palavra": "É", "depois": 5.9},  // opcional: ate onde a headline fica (padrao: fim do 1o trecho depois do gancho)
 "titulo": "O presidente que e o limitador do negocio",
 "trilha": "batida-calma/holizna-autumn.mp3",  // relativa a trilhas/ da skill; variar entre os videos
 "grandes": [{"linhas": [["p", "o famoso", "famoso"], ["B", "APAGADOR", "apagador"], ["s", "de incendio", "incendio"]]}],  // [peso, texto, palavra em que a linha entra]
 "cenas3d": [{"tipo": "funil", "de": "...", "ate": "...", "titulo": "Tudo passa pela *aprovacao* dele", ...}],  // *x* = cor de destaque
 "broll": [{"de": {"palavra": "apagador", "desloca": -0.13}, "dur": 2.4, "arquivo": "banco/banco_apagador.mp4"}]  // relativo ao config ou absoluto
}
```

Opcionais: `"gancho": false` (sem gancho), `"zoom_emendas": false`, `"fecho": true`, `"trilha_db": 23`,
`"head_top": 1000`, `"zooms": [1.45, 1.8]` (bruto com o rosto pequeno no canto; padrao [1.0, 1.45]), `"zoom_trechos": [1.45, 1.2, 1.0]` (um zoom por trecho: zoom que deixa tela de notebook legivel ou corta o rosto na borda fica em 1,0), `"moldura_caixa": [140, 1000, 800, 880]`, `"fontes": {"s": "OutraFonte.ttf"}`.

## Os 5 tipos de 3D (scripts/cenas3d_estudio.py)

Ver todos: `python3 scripts/cenas3d_estudio.py <PROJ> --exemplos`. Dentro da cena, `em` e ancora relativa a cena
(numero = segundos depois do comeco da cena, palavra = a 1a vez dentro dela).

| Tipo | Serve pra | Campos |
|---|---|---|
| `funil` | tudo passa por um ponto, gargalo, triagem | `entra`, `passa`, `gargalo` (palavras), `rotulos` (3) |
| `piramide` | hierarquia, cada um no seu nivel | `niveis` (2 ou 3): `rotulo`, `placa`, `gente`, `gente_em` |
| `pilhas` | comparar dois volumes (faturamento x lucro, novo x maduro) | `a`, `b`: `rotulo`, `n` (ate 16), `em`; `zoom` |
| `barras` | meta, numero contra numero, antes e depois | `barras` (2 a 4): `rotulo`, `valor` 0 a 1, `em` |
| `escada` | etapas, evolucao, checklist em ordem | `degraus` (2 a 4): `rotulo`, `em` |

O primeiro item (barra, degrau, pilha `a`) entra sempre em 0,3 s (o reels.py força): cena 3D nunca abre vazia esperando a palavra.
Variar o tipo entre videos do mesmo cliente. Rotulo curto (ate ~18 letras), titulo ate ~32 letras. As regras de
colisao (por que nada atravessa nada) estao em `referencias/motion-3d-e-banco.md`, secao "3D sem colisao": cena nova
fora destes 5 tipos so seguindo aquelas 8 regras e conferindo a folha a cada 0,5 s.

## Velocidade e qualidade

Sempre 1080x1920, nunca 4K (o curso e o render ficam 4x mais lentos sem ganho no celular). Entrega crf 16, corte
crf 14, previa 720p. O bruto em 4K entra direto: o `cortar.py` ja corta em 1080.

## Travas automaticas (o reels.py para e diz o que mudar)

- Banco que cai dentro de um 3D, cena 3D com menos de 3 s, palavra que nao existe na fala.
- Item de 3D (barra, degrau, pilha `b`) que entraria no ultimo 1,5 s da cena: estique o `ate` ou troque a palavra.
- Sozinho, sem parar: o 1o item do 3D entra em 0,3 s; a headline sai 1,6 s depois do gancho e antes do 1o 3D ou
  banco; a frase grande sai antes do 3D ou banco seguinte; linha de headline ou frase grande que nao cabe encolhe a
  letra (uma linha so, dentro da zona segura).
- Rosto certo: o `face_layout` do curso pega o MAIOR rosto; numa mesa com alguem de costas na frente da camera ele
  enquadrava a pessoa errada. O `topo_cabeca.py` troca essas tomadas pro rosto mais alto (quem fala, ao fundo) e diz
  quantas trocou. Mesmo assim, olhar a folha: zoom no rosto de terceiro nunca.

## Erros que ja aconteceram (16/12/2026)

- Palavra-ancora que casa pelo comeco: `"Se"` achou "semanas"; `"meses"` achou a 1a vez, nao a do fim (`"depois": 40`). `"3"` achou "30": ancorar em palavra longa.
- Bruto com o rosto pequeno no canto e o notebook na frente: `"zooms": [1.45, 1.8]`.
- O mesmo video de banco em dois reels do mesmo cliente: nao repetir.
- Reel que termina num video de banco: fraco. O fim e sempre o cliente falando.
- Camera virando no bruto (cliente fora do quadro por 2 a 3 s): cobrir esse trecho com banco.
- 3D ate o fim do video: o reel acaba na transicao. O ultimo 3D termina 1,5 s antes do fim.
- Corte em cima da voz (16/12/2026, "ta cortando muito em cima da voz, nao pode perder contexto"): o cortar.py abre a folga do curso (0,06 s) pra 0,12 s antes e 0,18 s depois da fala, sem encostar na palavra que ficou de fora, e tira a apara de cauda. Ajuste por reel: `"folga": [antes, depois]`. Mais folga deixa o mix mais alto: o reels.sh passa um limitador de pico real antes do portao.
