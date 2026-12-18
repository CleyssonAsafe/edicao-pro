# Receitas por tipo de video

`SK=~/.claude/skills/editor-video`, `EP=~/.claude/skills/edicao-pro/scripts`, `U=~/.local/bin/uv`.
Helper do curso: `$U run --directory $SK python helpers/<nome>.py`. Pasta do video: `<VIDEOS>` com o bruto,
`<EDIT>` = `<VIDEOS>/edit`, `<PROJ>` = `<VIDEOS>/<nome-curto>`. Nunca mover o original; copiar pra pasta nova.

## Base comum (todo tipo)

1. `transcribe_batch.py <VIDEOS> [--prompt 'Nomes, Marcas']`, `pack_transcripts.py --edit-dir <EDIT>`, ler `takes_packed.md`.
   Folha de quadros do bruto: `contact_sheet.py <bruto> --times ... -o <EDIT>/fonte.png`.
2. `<EDIT>/edl_manual.json`, um trecho por frase, na ordem final (formato em `$SK/references/corte.md`).
   `corte_por_onda.py <EDIT>/edl_manual.json -o <EDIT>/edl.json`, `render_cut.py <EDIT>/edl.json`,
   `conferir_corte.py <EDIT>`: a fala tem que bater com o quote de todos os trechos.
3. `face_layout.py --edit-dir <EDIT>`; `python3 $SK/modelo-projeto/build.py novo <PROJ> --edit <EDIT> --estilo laranja`;
   na hora `python3 $EP/aplicar_estilo.py <PROJ> --ficha <cliente>`.
4. `projeto.json`: legenda, `correcoes` dos nomes errados, `animacoes`, `cenas_proprias` (por receita, abaixo).
5. `palavras_na_onda.py <EDIT>`, `camera_viva.py <PROJ>` (edicao dinamica ou robusta), `build.py completo`,
   `plano_sfx.py --projeto <PROJ>`, `build.py completo`, `hf lint` e `hf check` com 0 erro,
   `hf render --quality delivery --output renders/final.mp4` (tudo rodado de dentro do `<PROJ>`).
6. `python3 $EP/montar_final.py renders/final.mp4 renders/<nome>.mp4 --ficha <cliente> ...` e o portao do SKILL.md.

## Reels de fala

**Molde v7: FORA DE CIRCULACAO desde 18/12/2026 ("é antigo e nao gosto dele"). Video novo vai nos modelos 1, 2, 3, 5 ou 6.** Referencia antiga: `referencias/reels-v7.md`,
um config por video e `sh scripts/reels/reels.sh <config.json>`. O resto desta secao e o caminho manual.

- Corte seco: tomada repetida fica a ultima inteira, nenhum respiro de 0,25 s.
- Legenda `discreta` (ou serifada se premium). `animacoes` vazio quando o visual e elegante:
  **nunca o lettering `bloco` do curso** (Montserrat 900 com contorno) em cliente premium.
- 2 ou 3 frases fortes: `nova_cena.py <PROJ> --ficha X --id t01 --frase '...' --apoio '...' --de S --ate S`.
- Dinamica: `camera_viva.py` + efeitos do `plano_sfx.py`.
- Fim: `montar_final.py ... --titulo '<frase>' --trilha <balanco ou corporativa>` (fecho 4 s com o @, trilha
  23 dB abaixo com duck seguindo no fecho; sem trilha o fecho fica mudo e o portao reprova).
- Testado em 11/12/2026 no video de teste do curso.

## Bastidores e eventos (robusto)

Testado num video de aniversario de empresa, 12/12/2026.
1. `edl_manual.json` com `"dry": false` e `jcut` 0: trecho 1 = a fala ate a frase-chave, trecho 2 = a festa com
   `gain_db` -16 (o som original baixa pra musica mandar). Cortar antes de a camera ficar tremida ou sem rosto.
   ("Depois que ele fala aquela frase... ja ir reduzindo o som e ja entrar na musica.")
2. Fotos reais com a grade da ficha, em `assets/` no tamanho em que aparecem (polaroide: 298x330).
3. Pecas: `atras_da_pessoa` (2,5D) na palavra-chave, com recorte antes
   (`$U run --directory $SK python <PROJ>/ferramentas/pessoa_recortada.py --edit <EDIT> --de X --ate Y`);
   `polaroide` com 2 fotos reais caindo na festa; legenda so na fala (`legenda.esconder` no resto);
   `camera_viva.py`; `plano_sfx.py`.
4. `montar_final.py ... --foto <foto do grupo com grade, 9:16> --fecho-dur 6 --trilha <alegre> --trilha-db 9
   --trilha-entra <segundo da frase-chave>`.
5. Fotos HEIC: converter, girar se precisar, recortar 9:16 em 2160x3840. Video de celular que sai girado:
   o `finalizar.py` zera a rotacao.

## Anuncio

- Pedido do curso "Anuncio com animacao", 20 a 40 s. Copy pela skill `copy-anuncio` antes (sem promessa de
  ganho, sem prazo, palavras proibidas da ficha fora).
- Prova na tela so com print real. Cartao final do curso (`cartao_final`) no visual da ficha, ou `fecho.py`.
- Antes de entregar: pedido "Conferir antes de postar" do curso (frase que a Meta reprova).
- Ganchos pra testar: pedido "Varias aberturas pra testar" (mesmo corpo, um video por gancho).

## VSL e high ticket

- Edicao limpa: legenda serifada por frase, corte imperceptivel (olhos travados no mesmo ponto, mesmo enquadramento
  dos dois lados), cor de cinema, trilha livre cinematografica 22 a 24 dB abaixo, CTA so narrado no fim.
- Cartao, quando precisar: no visual da ficha (casa: azul-marinho com serifa), sem pop e sem zoom de impacto.
- Headline de tela com trecho forte da fala (regra no SKILL.md). Pexels: 2 trechos de ~2 s, alto padrao.
- Tela dividida no antes e depois. Feito em 5 anuncios em 04/12/2026.
- Pedido do curso "VSL curta": blocos gancho, problema, demonstracao, oferta.

## Corte de palestra, aula ou podcast

- Pedido do curso "Aula com abertura de impacto": so o primeiro trecho com zoom e destaque, o resto so corte.
- 30 a 60 s, uma ideia so, comeca direto na frase forte. Rosto de plateia nunca em close sem ok.
- Conversa com 2 cameras: `sincronizar_cameras.py` e `"imagem_de"` (`$SK/references/corte.md`, fim).
- Legenda `discreta`. Fecho tipografico curto sem foto.
