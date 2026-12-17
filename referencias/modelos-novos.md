# Modelos novos de reel (3, 5 e 6), aprovados em 17/12/2026

Gerador: `scripts/reels/modelos_novos.py` (o formato do config.json está no topo do arquivo). Os modelos 1 e 2
continuam no `reels.sh`. A agenda reveza 1, 2, 3, 5 e 6, sem repetir o mesmo modelo em dias seguidos.

| Modelo | Tela | Serve pra |
|---|---|---|
| 3 · dividida | vidro com as cenas em cima (fundo = a própria fala desfocada), pessoa embaixo em corte reto, legenda em vidro na divisão (y 920) | qualquer fala; cena didática o tempo todo |
| 5 · explicativa | pessoa em tela cheia; nos intervalos `info` o fundo desfoca e o vidro ocupa a tela; nos `dividida` o vidro encolhe pra cima e a pessoa sobe embaixo | fala com número, comparação ou conta |
| 6 · só narração | só a voz, sobre vídeo de banco (Pexels grátis) com crossfade de 0,45 s e zoom lento; ninguém aparece | bastidor com terceiro na cena, fala sem rosto bom, reunião |

## Ordem (sempre)
1. Assistir e transcrever o bruto; escrever `roteiro_criativo.md` na pasta (ideia numa frase + tabela fala | tela | movimento | som).
2. `config.json` com `fala` (trechos em ordem, sem tomada repetida) e `modelo`; `preparar`.
3. Ler `edit/palavras.txt` e escrever as `cenas` com os tempos do vídeo final, cada objeto NA palavra que explica.
   Transcrição errada vira `trocas` (ex.: "a pesar" -> "apesar"; "eu falei" no lugar de "fala aí").
4. `montar` (check sem erro), `render` só com `pgrep -f '^sh .*reels/reels\.sh'` vazio (um render pesado por vez no Mac).
5. Conferir `folha.jpg`: nada sobre olhos e boca, texto legível, nada fora da tela.

## Regras aprendidas
- Mínimo de 30 s de fala útil. Dois brutos curtos da mesma conversa podem virar um só (fala de um, resposta de outro).
- Terceiro na gravação (convidado, cliente): modelo 6, só a voz dele; o rosto nunca aparece.
- Legenda sem desfoque na entrada: muito `filter: blur` junto deixa o começo do render preto (aviso do check em ~40 elementos).
- Número inventado não entra (barras comparam sem número). Texto em inglês ou palavra ruim no banco ("SCAM", "PAST DUE"): trocar o clipe.
- `transform` em CSS num elemento que o GSAP anima dá erro no check: usar `fromTo` com o valor inicial.
