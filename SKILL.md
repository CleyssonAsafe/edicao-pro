---
name: edicao-pro
description: Edicao de video da casa do Cleysson para qualquer cliente e situacao (reels de fala, bastidores e eventos, anuncio, VSL, corte de palestra ou aula, high ticket). Comeca com uma ENTREVISTA curta (tipo de video, tipo de edicao, corte, legenda, musica, visual, fecho), le a ficha do cliente (cores, fontes, cor, licoes) e roda o editor-video do curso EDIT IA PRO com as pecas certas, depois aplica cor, fecho e acabamento da casa (-14 LUFS, portao). Use sempre que pedirem para editar video, reels, anuncio, VSL, corte de palestra, video de evento ou aniversario, edicao "high ticket", "premium", "robusta", "no padrao do cliente", ou quando um cliente mandar video para editar.
---

# Edicao pro

Uma skill so para editar video. Quem corta, legenda e renderiza e o `editor-video` (Chip Editor, do curso
EDIT IA PRO, instalado a parte: ver `README.md`). Esta skill decide COMO o video fica: faz a entrevista, le a
ficha do cliente, escolhe as pecas do curso e fecha com a cor, o fecho e o acabamento da casa.

Caminhos padrao: `SK=~/.claude/skills/editor-video`, `EP=~/.claude/skills/edicao-pro`, `U=uv` (o que o
`which uv` achar). Helper do curso: `$U run --directory $SK python helpers/<nome>.py ...` (caminhos sempre absolutos).

## Primeira vez neste computador (antes de tudo)

Nada aqui supoe o computador de quem escreveu a skill. Antes da primeira edicao, CONFERIR sozinho, sem perguntar:
sistema (`uname` ou `ver`), se tem `ffmpeg`, `python3`, `uv`, `node`, se o `editor-video` existe em `$SK`, e se
existe a pasta de fichas privadas `~/.claude/fichas-clientes/edicao/`. O que faltar e se instala sozinho
(ffmpeg, uv, Whisper), instalar. Depois, uma ENTREVISTA curta, uma pergunta por vez, so do que nao da pra descobrir:
1. Pra quem e o video (voce mesmo ou um cliente) e o @ do Instagram.
2. Onde ficam os videos brutos e onde salvar o final.
3. Cores e fonte da marca (ou "tira do Instagram dele").
4. Legenda: vidro embaixo (recomendado), serifada premium ou sem legenda.
5. Tem onde publicar uma previa com link? Se nao, entrega o arquivo.
Com as respostas, criar a ficha da pessoa em `~/.claude/fichas-clientes/edicao/` a partir de `fichas/_modelo.*`
e seguir. Nas proximas vezes, ler a ficha e nao perguntar de novo. Pasta, servidor, voz ou nome que aparecerem
neste texto e nao existirem na maquina sao EXEMPLO de quem escreveu: ignorar e usar o da ficha.

## Quem manda (ordem)

1. **Regras fixas** (abaixo). Nunca mudam, nem a pedido do cliente.
2. **Ficha do cliente** (`~/.claude/fichas-clientes/edicao/<cliente>.md` e `.json`, fora do repositorio publico). Instrucao nova do cliente entra la na hora, com data e frase.
3. **Respostas da entrevista** deste video.
4. **Padrao da casa** (`fichas/_casa.json` e "Padrao da casa" abaixo).

## 0. Curso em dia (primeira edicao do dia, 1 segundo)

`$EP/atualizar_curso.sh`. Disse "TEM VERSAO NOVA": avisar o Cleysson numa linha e, com o ok, rodar
`$EP/atualizar_curso.sh --instalar` (guarda copia do editor-video atual, roda instalador e teste). Atualizacao
semanal vem no curso "Chip Editor Sempre Atualizado" da Hubla (anexo da aula da semana): zip baixado a mao entra com
`--zip <arquivo>`. Depois de atualizar, reler `$SK/SKILL.md` e anotar novidade util em `referencias/pecas-do-curso.md`.

## 1. Entrevista (sempre, antes de editar)

Le `referencias/entrevista.md`. Em resumo:
- Descobrir de quem e o video e abrir a ficha. Nao existe: criar em `~/.claude/fichas-clientes/edicao/` a partir de `fichas/_modelo.md` e `_modelo.json`
  com o que ja se sabe (memoria, kit do cliente, Trello) e perguntar so o que faltar.
- Assistir o bruto antes (folha de quadros + transcricao): muita resposta sai do proprio video.
- Perguntar em cartao de multipla escolha, UMA pergunta por cartao, sempre com a opcao recomendada primeiro,
  "Sugerir outra coisa" e "Nao precisa responder" (= vale a recomendada).
- Pular a pergunta que a ficha, o pedido ou o video ja respondem. Ficha com o padrao do cliente + pedido claro =
  no maximo 2 perguntas.
- No fim, uma linha com o resumo das escolhas, e segue sem esperar.

## 1b. Roteiro criativo (sempre, ANTES de editar)

17/12/2026, Cleysson: "primeiro assistir o vídeo, transcrever, entender a ideia do vídeo e depois roteirizar ele antes de editar".
1. Assistir o bruto inteiro (folha de quadros) e transcrever.
2. Escrever a ideia do vídeo numa frase: o problema, a virada e a lição.
3. Fazer o roteiro criativo, frase por frase da fala escolhida, numa tabela com estas colunas:
   - tempo;
   - fala;
   - o que aparece na tela: modelo, tela cheia ou dividida, animação, imagem de apoio, lettering, quadro;
   - o movimento: suave e com vidro, no padrão premium;
   - o som.
4. Salvar como `roteiro_criativo.md` na pasta do corte. Só então montar o config ou o projeto, seguindo esse roteiro.

## 2. Montar (receitas)

`referencias/receitas.md` tem o passo a passo de cada tipo, com os comandos:
- **Modelos novos 3, 5 e 6** (tela dividida com vidro, explicativa, só narração sobre banco): `referencias/modelos-novos.md`,
  gerador `scripts/reels/modelos_novos.py <config.json> preparar|montar|render`.
- **Reels no molde v7, FORA DE CIRCULACAO desde 18/12/2026** (nao usar em video novo; o reels.sh continua so pelos modelos 1 e 2) (gancho + headline, legenda curta colorida, 3D de estudio, banco, zoom nas emendas): `referencias/reels-v7.md`,
  config por video e `sh $EP/scripts/reels/reels.sh <config.json>`. Computador novo: `scripts/reels/verificar.sh` antes.
- **Reels de fala** · **Bastidores e eventos (robusto)** · **Anuncio** · **VSL / high ticket** · **Corte de palestra ou aula**.
- Pecas do curso por nivel de edicao em `referencias/pecas-do-curso.md` (limpa, dinamica, robusta 2,5D).
- **Motion 3D, video de banco, cor e emendas** (edicao robusta, "quanto mais didatico melhor"): `referencias/motion-3d-e-banco.md`
  (entrevista do motion, **3D sem colisao: as 8 regras antes de montar qualquer cena**, 3D de estudio em tela dividida com `scripts/cenas3d_estudio.py`, Pexels, cor escolhida
  num quadro, emenda com zoom alternado, tirar respiro sem comer palavra, sempre 1080p, nunca 4K, compressao sem perda).

Ferramentas desta skill (em `scripts/`, todas leem a ficha com `--ficha <cliente>`; sem ela, a casa):
- `aplicar_estilo.py <PROJ> --ficha X`: poe as cores do cliente no projeto do editor-video (logo depois do `build.py novo`).
- `nova_cena.py <PROJ> --ficha X --id t01 --frase '...' --apoio '...' --de S --ate S`: frase de destaque elegante
  (fonte de titulo da ficha, branca, sombra suave, fio na cor de destaque). Substitui o lettering `bloco` do curso
  quando o visual e premium.
- `fecho.py --ficha X --titulo '...' [--foto F] [--linha] [--rodape]`: fecho editorial em papel claro.
- `montar_final.py <render> <saida> --ficha X ...`: cor da ficha + fecho + trilha com duck + acabamento.
- `cenas3d_estudio.py <PROJ> [--destaque '#cor'] s3d_funil=<dur> ...`: cenas 3D de estudio (funil, piramide, moedas) presas nas palavras da fala.
- `finalizar.py <entrada> <saida> --envio`: -14 LUFS, rotacao 0, vao de audio, versao leve pra WhatsApp.

## Modelos de reels de fala (17/12/2026: "define esse como modelo 1, e um modelo 2 pra gente sempre estar diversificando")

Sempre alternar os modelos na agenda do cliente, nunca dois iguais seguidos. O config do video diz `"modelo": 1` ou `2`.
- **Modelo 1, moldura e 3D:** gancho marcado (preto e branco, "MAIS PRA FRENTE"), legenda vidro embaixo, zoom lento,
  tela dividida so nos trechos de 3D de estudio (`cenas3d`), banco em tela cheia. O aprovado de 16 e 17/12.
- **Modelo 2, quadro branco:** o mesmo gancho e a mesma cor, mas a tela dividida e a base do video: quadro branco
  em cima escrito a mao na palavra da fala (`quadros_brancos`, `scripts/quadro_branco.py`: titulo, check, x,
  circulo, sublinhado, seta, numero grande, apagador entre paginas) e a pessoa falando embaixo. No quadro vai
  ROTULO curto, nunca a frase falada. Teste solto: `python3 scripts/quadro_branco.py <PROJ> --exemplo`.
- Video gravado em frente a um flipchart de verdade escreve NO flipchart (`scripts/reels/quadro.py`), passo
  separado entre `--so-build` e `--so-montar`. Remontar esse video sem rodar o quadro.py apaga os textos (17/12).
- Gravacao de call (Google Meet, 1280x720, quem fala em tela cheia) vira bruto vertical com
  `scripts/reels/meet_vertical.py` (segue o rosto, tira a etiqueta com o nome, rosto no terco de cima e a camisa
  desfocada sob a legenda: em tela cheia o queixo caia na faixa da legenda e a blindagem reprovava, 17/12). So
  trecho em que a pessoa do cliente fala sozinha: confira na folha de quadros que o Meet nao trocou pra outra
  pessoa no meio. Transcricao do Drive (sem tempo) serve pra garimpar; o tempo sai do transcribe.py do bruto novo.
- Pausa e borda do corte seguem a ONDA, nao o Whisper (17/12, `cortar.py`, passada final): o fim para no silencio
  quando ha voz de fora depois ("conforme" do c_uva), pausa de 0,22 s ou mais dentro do trecho vira emenda sozinha
  (dividir o trecho a mao nao adianta: a folga cola os dois lados de volta) e a borda fica colada na voz porque o
  J-cut soma mais 0,13 s na emenda. Limiar = fala - 20 dB, o mesmo teto do portao.
- Video aprovado nao se refaz sem ordem do Cleysson.

## 3. Conferir (portao) antes de mostrar

**Blindagem (16/12/2026, "nao errar, criar regras que blindem desses erros"):** nada sobe sem a linha
`APROVADO PARA SUBIR` do `reels.sh` (portao PASSOU + `scripts/reels/blindagem.py` OK). A blindagem reprova:
arquivo que nao foi refeito na rodada, palavra perdida perto de emenda (transcreve o final contra o edl.json),
cabeca cortada ou queixo na faixa da legenda na tela dividida e no resto do video. Erro que passar vira trava nova
no blindagem.py, nunca so uma frase aqui. Reel de fala tem no minimo 30 s (17/12/2026); menos que isso a blindagem reprova e o reel sai da agenda. Gemini e olho humano conferem o resto; enquadramento e fala quem garante e a trava.

1. `$U run --directory $SK python helpers/portao.py <final> --projeto <PROJ>` com PASSOU. Ler a saida INTEIRA (respiro e texto fora
   da zona segura reprovam e somem num grep de volume). Avisos aceitos, e so estes:
   texto que ja esta NA CENA (placa, topo de bolo, camiseta), fade da musica no ultimo meio segundo e o fecho
   tipografico (silencio so se nao tiver trilha). Dizer quais foram aceitos.
2. `finalizar.py` com `OK`. Folha de quadros a cada 1 a 2 s: nada sobre olhos e boca, nada fora da zona segura,
   nenhum rosto ou dado de terceiro, palavras proibidas da ficha fora.
3. Previa 720p com som (se existir `~/.claude/fichas-clientes/previa.md`, seguir o jeito de publicar que esta la) e mandar o link (o celular toca mudo o arquivo do chat).
4. Revisao final pelo Gemini com o prompt de `referencias/revisao-gemini.md`; conferir cada item no arquivo antes de mexer.
5. Nada vai pro cliente sem o "pode mandar" do Cleysson, com a mensagem inteira no cartao.

## Regras fixas (nao mudam por cliente)

- **Corte relevante, com contexto e sem comer palavra.** Todo corte se entende sozinho: os 3 primeiros segundos dizem do que se trata e pra quem, nunca comeca no meio ("Entao...", "isso que a gente ta conversando"), e nenhuma palavra sai cortada no comeco, no fim ou no gancho (conferir a transcricao do final contra a do bruto). Sem contexto, trazer a frase de antes ou descartar o corte. Nota abaixo de 7 nao vai pra agenda sem refazer (16/12/2026).
- **Uma camada de fala so:** a legenda. Nada de texto repetindo a fala na tela; rotulo curto que nao e trecho da
  frase pode. Quando a frase de destaque escreve a fala, a legenda some naquele trecho.
- **Material so do cliente.** Video de terceiro so se ele mandar. Foto de banco so de alto padrao e pouca.
- **Rosto de terceiro** (aluno, plateia, cliente) nunca em close sem autorizacao. **Dado pessoal** nunca aparece.
- **Voz sem acelerar.** Voz sai do arquivo original, nunca da copia comprimida.
- **Voz da ElevenLabs do Cleysson (Cleysson v3):** o texto abre com `[sotaque carioca carregado, do Rio de Janeiro]
  [narrador confiante, ritmo constante, tom de quem explica um fato]`.
- **Trilha sempre livre** (nunca musica de filme, serie ou artista, nem "parecida"). Fala: 22 a 24 dB abaixo da voz
  com duck. Evento: a musica manda depois da frase-chave (8 a 12 dB abaixo do que sobrou de voz).
- **Audio final -14 LUFS**, AAC 192k 48 kHz, nenhum buraco acima de 0,03 s, fala final = fala da edicao.
- **Nada de CapCut** (o plugin do curso so roda no ChatGPT e sobe o video pra nuvem deles).
- **Custo so com o sim do Cleysson:** Higgsfield, voz, imagem ou video de IA, banco pago.

## Padrao da casa (a ficha troca)

- **Mapa da tela** (`referencias/mapa-da-tela.md`, 18/12/2026): olhos em y ~650, legenda no peito (y ~1000 a 1110), imagem acima da cabeca ou no peito, nada fora de x 154 a 927 e y 214 a 1597.

- Legenda por FRASE, nunca karaoke nem palavra colorida. Premium: serifada (Playfair 500, 74 px, branca, sombra
  suave). Dinamica: `discreta` do curso.
- Sem gancho INVENTADO no comeco. Anuncio e VSL premium levam **headline de tela** o video inteiro: um TRECHO FORTE
  DA PROPRIA FALA (nunca promessa de valor ou prazo), Playfair Display 82 px, branca, ate 2 linhas, parte forte em
  italico, topo da zona segura com degrade preto suave atras ("da headline com fonte high ticket, que tem algum
  trecho bem impactante do video", 04/12/2026). Reels de fala e evento: sem headline.
- **Banco de imagem Pexels** (gratis, sem chave): 2 trechos de ~2 s por video, na palavra que ilustram, fusao de
  0,2 s, mesma cor de cinema. Busca `https://www.pexels.com/search/videos/<termo em ingles>/?orientation=portrait`,
  download `https://www.pexels.com/download/video/<id>/`. Sempre alto padrao; nunca alguem que pareca o cliente.
- Fala parada: corte imperceptivel, nenhum respiro de 0,25 s. Andando, selfie, festa: corte fluido, `"dry": false`.
- Cor de cinema clara (`grades/cinema.txt`; cliente que reclamou de escuro usa `grades/claro-cinema.txt`).
- Texto sem brilho, sem neon, sem contorno grosso ("texto com brilho... muito amador", 11/12/2026).
- Transicao so na entrada ou saida de cartao, prova ou moldura. Nunca whoosh em emenda comum.
- Fecho: CTA so narrado; tipografia editorial no papel (`fecho.py`).
- Imovel: nunca escuro. Dentro do carro: zoom no maximo 1,25x.

## Sem o editor-video instalado

A skill funciona igual, fazendo voce mesmo, com ferramenta livre, o que o curso faria. Nunca travar nem pedir o
curso. Peca por peca:

| Peca do curso | Fazer sem ele |
|---|---|
| transcricao por palavra | Whisper (`scripts/sem-editor-video/trans_words.py`) |
| corte pela onda (`corte_por_onda`, `palavras_na_onda`) | volume do audio pelo ffmpeg (`astats`/`silencedetect`) casado com as palavras; corte na pausa, nunca no meio da palavra (`monta_ht.py` ja faz) |
| recorte da pessoa (`matte`) e rosto (`face_layout`) | MediaPipe (selfie segmentation e face detection), `pip install mediapipe` |
| animacoes e legenda (HyperFrames) | `npx hyperframes` (aberto) ou legenda e cartao desenhados direto no ffmpeg (`drawtext`/overlay de PNG) |
| trilha com duck (`mixar_trilha`) | ffmpeg `sidechaincompress` com a voz como chave |
| sons (`plano_sfx`) | efeitos livres no momento da animacao, abaixo da voz |
| portao | conferir voce mesmo: `loudnorm` -14 LUFS, `silencedetect` sem buraco, folha de quadros a cada 1 a 2 s |

`scripts/sem-editor-video/monta_ht.py` ja monta o basico (corte, cor, Pexels, headline, legenda, -14 LUFS).

## Modelo e esforco (aula "Gastar menos do plano" do curso)

| Trabalho | Claude | ChatGPT (Codex) |
|---|---|---|
| Ajuste e repeticao (legenda de lugar, cor, tirar palavra, proximo video igual a um aprovado) | Sonnet, esforco baixo | GPT-6.1 Sol, Leve |
| Video do pacote (corte, legenda, gancho, tela dividida, tela verde, trilha, animacoes prontas) | Sonnet, esforco medio | GPT-6.1 Sol, Medio |
| Criacao sob medida (animacao fora do pacote, estilo de referencia, VSL longa animada) | Opus, esforco medio | GPT-6.1 Sol, Alto |
| NAO usar pra editar video | Fable, esforco extra-alto ou maximo, modo rapido | Astra, Extra alto, Max, Ultra, modo Rapido |

Regras de ouro:
- Escolher o modelo ANTES do pedido: trocar no meio faz a IA reler a conversa inteira. O esforco pode subir no meio.
- Errou a mesma coisa duas vezes: sobe um nivel de esforco so pra resolver aquilo.
- Uma conversa nova pra cada video.
- No ajuste, uma mudanca por mensagem, dizendo o segundo ("Entre 00:12 e 00:15, sobe a legenda").
- Esta skill pede ao Cleysson o modelo certo no comeco quando a sessao estiver num modelo da linha "nao usar".

## Quando reprovar

A frase do Cleysson ou do cliente vai pra ficha do cliente (`## Licoes`) ou pro "Padrao da casa" aqui, com data.
Depois `git commit` e `git push` neste repositorio, pra valer em todos os computadores.
