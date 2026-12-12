# O que o curso EDIT IA PRO oferece (estudado em 11 e 12/12/2026)

Fonte: pacote `~/EDIT-IA-PRO` (skill `editor-video`, referencias em `$SK/references/`, exemplos em
`~/EDIT-IA-PRO/EXEMPLOS/`), aulas na Hubla e o painel de pedidos (https://editiapro.com/painel/).

## Pecas por nivel de edicao

**Limpa**: corte pela onda (`corte_por_onda.py`), melhor tomada, legenda `discreta`, cor, trilha com duck.

**Dinamica**: + `camera_viva.py` (zoom 1,0/1,12 por frase e 1,25 a 1,3 nas palavras fortes), frase de destaque
(`nova_cena.py` desta skill, ou `lettering` do curso em visual de anuncio), efeitos (`plano_sfx.py`, pico no quadro
do movimento), uma troca na tela a cada 2 a 4 s.

**Robusta**: + o catalogo (`$SK/references/animacao-catalogo.md`):
1. `rotulo` em cima da cabeca · 2. `carimbo` · 3. `lista_check` · 4. `passo_a_passo` · 5. `contador` ·
6. `notificacao` no celular · 7. `polaroide` (foto real) · 8. `objeto_na_mao` · 9. `hud` "editando ao vivo" ·
10. `atras_da_pessoa` (2,5D, precisa do recorte) · 11. `cartao_final` · 12. `lettering`.
Kit 2D pronto (`compositions/cenas/2d/`): antes e depois, arquivo que muda, busca digitada, comando pra IA, conversa,
esquema que cresce, medidor com agulha, bloco de notas. Kit 3D (`compositions/cenas/3d/`, `$SK/references/3d.md`).
Enquadramento (`$SK/references/enquadramento.md`): moldura, prova ocupando a tela, tela verde, comparar lado a lado,
gravacao contida, acompanhar a pessoa.

## 13 receitas do curso (`$SK/references/modelos.md`)

Anuncio com prova na tela · anuncio papelaria · reel "editado ao vivo" · promo horizontal com objetos na mao ·
aula com tela e camera · VSL com momentos animados · resposta a uma pergunta · produto a partir de fotos ·
aula com diagrama que cresce · corte de podcast ou conversa · composicao em planos (2,5D) · explicacao em 3D ·
fala curta com destaques tipograficos. Cada uma tem pedido pronto e perguntas de revisao.

## Estilos prontos do curso

Visuais: `laranja` (escuro de anuncio), `papelaria` (claro, lilas), `noite` (azul-marinho). Esta skill acrescenta
o estilo da ficha do cliente com `aplicar_estilo.py`.
Legendas (motor antigo, celular): Impacto, Caixa na palavra, Palavra gigante, Pulso, Fita, Papelaria, Discreta.
Ganchos: Manchete, Tarjas, Balao, Marca-texto, Vidro escuro.

## Pedidos uteis do painel (copiar e adaptar)

- Ajustar: "Entre [INICIO] e [FIM], [O QUE MUDAR]. Mantem o resto como esta." · "Esta parado: zoom nas palavras
  fortes e uma troca visual a cada 2 a 4 segundos." · "Esta poluido: uma ideia por vez na tela." · "O texto esta
  em cima do meu rosto em [TEMPO]." · "Deixa o video com no maximo [S] segundos."
- Som: "Deixa so [5 ou 6] efeitos nos momentos mais fortes." · "Trilha uns 22 dB abaixo da minha voz."
  · "Limpa o ruido e me mostra um pedaco antes."
- Repetir: "Aprovado. Faz o video inteiro nesse padrao e guarda o padrao" (`<PROJ>/padrao.json`) ·
  "Mesmo estilo que eu aprovei no video da pasta [X]" · "Continua de onde a gente parou" (le o `project.md`).
- Referencia: o curso mede um video de referencia (ritmo, legenda, cores, efeitos, trilha) e devolve 5 linhas
  e uma folha de quadros. Precisa do ARQUIVO, nao do link (baixar ou gravar a tela com som).

## Extras do curso (opcionais)

- **Higgsfield** (pago por credito, so com o sim do Cleysson): imagem realista (< 3 creditos), objeto 3D se
  mexendo com Kling 3.0 (~15), trocar roupa ou fundo num trecho com Kling 3.0 Omni Edit (~20). Sempre dizer o
  modelo no pedido; testar num trecho curto; foto de roupa sem logo.
- **Plugin do CapCut**: so no ChatGPT (Codex), sobe o video pra nuvem do CapCut. A casa nao usa.
- **Instagram Agent**: 13 ferramentas de Instagram (nao estudado a fundo; social media tem fluxo proprio).
- **MOTION PRO** e **CLONE PRO**: modulos bloqueados na conta em 12/12/2026.

## Atualizar o curso

- Curso separado na Hubla: **Chip Editor Sempre Atualizado** (modulo "Atualizacoes da semana"): uma melhoria por
  semana durante 12 meses, a mais nova no topo, cada uma com o arquivo novo e 3 linhas do que mudou. Aviso de cada
  uma no grupo de avisos do curso. Em 12/12/2026 so tinha as 2 aulas de explicacao, nenhum arquivo ainda.
- O pacote do link de instalacao tambem e republicado (o instalado e de 11/12/2026 06:22 GMT).
- `scripts/atualizar_curso.sh` confere (HEAD no link, guardado so no computador em `~/EDIT-IA-PRO/.url_pacote`),
  e com `--instalar` ou `--zip` atualiza com copia de seguranca, instalador e `--teste` ("Teste aprovado").
- Esta skill nao mexe no editor-video: o estilo do cliente entra so na copia do `build.py` de cada projeto.
