# edicao-pro

Skill de edicao de video do Claude Code da casa do Cleysson. Faz uma entrevista curta (tipo de video, nivel de
edicao, corte, legenda, musica, visual, fecho), le a ficha do cliente e roda o `editor-video` do curso EDIT IA PRO
com as pecas certas, depois aplica cor, fecho e acabamento (-14 LUFS).

## Instalar num computador novo

1. **Curso EDIT IA PRO** (pago, NAO vem neste repositorio): na area de membros, aula "Instalar o EDIT IA PRO no
   Claude", baixar o zip, descompactar em `~/EDIT-IA-PRO` e rodar
   `uv run --no-project python instalar.py` e depois `uv run --no-project python instalar.py --teste`
   (tem que terminar em "Teste aprovado").
2. **Esta skill:**
   ```bash
   gh repo clone CleyssonAsafe/edicao-pro ~/.claude/skills/edicao-pro
   ```
3. Python 3 com Pillow (`pip install pillow`) e ffmpeg no PATH (o instalador do curso ja deixa o ffmpeg).
4. Abrir uma conversa nova no Claude Code e pedir: "edita o video da pasta X".

## Atualizar

O curso: `scripts/atualizar_curso.sh` (precisa de `~/EDIT-IA-PRO/.url_pacote` com o link do pacote do aluno).

A skill:

```bash
git -C ~/.claude/skills/edicao-pro pull
```

Mudou alguma regra ou ficha? `git add -A && git commit -m "..." && git push` dentro da pasta.

## O que tem aqui

- `SKILL.md`: o fluxo (entrevista, receitas, portao, regras fixas, padrao da casa).
- `referencias/`: `entrevista.md`, `receitas.md` (comandos por tipo), `pecas-do-curso.md` (o que o curso oferece).
- `fichas/`: o padrao da casa (`_casa.json`) e o modelo de ficha. As fichas dos SEUS clientes ficam fora do repositorio,
  em `~/.claude/fichas-clientes/edicao/<cliente>.md` e `.json` (guarde num repositorio privado seu).
- `scripts/`: `aplicar_estilo.py`, `nova_cena.py` + `cena_frase.html`, `fecho.py`, `montar_final.py`, `finalizar.py`, `ficha.py`.
- `grades/`: cor (`cinema.txt`, `claro-cinema.txt`) em filtro do ffmpeg.
- `fontes/`: Playfair, Newsreader, Montserrat e Inter, todas SIL Open Font License 1.1 (`fontes/OFL.txt`).
