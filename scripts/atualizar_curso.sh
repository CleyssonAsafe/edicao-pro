#!/bin/zsh
# Confere se o EDIT IA PRO (Chip Editor) tem pacote novo e, com --instalar, atualiza.
# O link do pacote e do aluno: fica so neste computador, em ~/EDIT-IA-PRO/.url_pacote (nunca no repositorio).
# Atualizacoes semanais: curso "Chip Editor Sempre Atualizado" na Hubla (anexo da aula da semana); o aviso
# chega no grupo de avisos do curso. Arquivo anexo baixado a mao: rode com --zip <arquivo.zip>.
#
# Uso: atualizar_curso.sh              -> so diz se tem versao nova
#      atualizar_curso.sh --instalar   -> baixa, mostra o que mudou, roda o instalador e o --teste
#      atualizar_curso.sh --zip X.zip  -> instala um zip que voce ja baixou
set -e
DIR=~/EDIT-IA-PRO
URLF=$DIR/.url_pacote
MARCA=$DIR/.instalado_em
UV=~/.local/bin/uv

instalar() {   # $1 = zip
  local tmp=$(mktemp -d)
  unzip -q -o "$1" -d "$tmp"
  local novo=$(find "$tmp" -maxdepth 2 -name instalar.py -print -quit)
  [ -z "$novo" ] && { echo "o zip nao tem instalar.py: conferir antes"; exit 1; }
  local raiz=$(dirname "$novo")
  echo "== o que mudou (LEIA.md / notas do pacote novo) =="
  ls "$raiz"; [ -f "$raiz/NOVIDADES.md" ] && cat "$raiz/NOVIDADES.md"
  diff -rq "$DIR/editor-video" "$raiz/editor-video" 2>/dev/null | head -40 || true
  local bkp=~/.claude/skills-arquivadas/editor-video-$(date +%Y%m%d-%H%M)
  mkdir -p ~/.claude/skills-arquivadas && cp -R ~/.claude/skills/editor-video "$bkp" && echo "copia do atual: $bkp"
  rsync -a "$raiz"/ "$DIR"/
  (cd "$DIR" && $UV run --no-project python instalar.py | tail -12 && $UV run --no-project python instalar.py --teste | tail -6)
}

case "$1" in
  --zip) instalar "$2"; date -u +"%a, %d %b %Y %H:%M:%S GMT" > $MARCA; exit 0 ;;
esac
[ -f $URLF ] || { echo "sem $URLF: cole ali o link do pacote (aula 'Instalar o EDIT IA PRO no Claude')"; exit 2; }
URL=$(cat $URLF)
REMOTO=$(curl -sI "$URL" | awk -F': ' 'tolower($1)=="last-modified"{print $2}' | tr -d '\r')
LOCAL=$(cat $MARCA 2>/dev/null || echo "nunca")
echo "pacote no site: $REMOTO · instalado: $LOCAL"
if [ "$REMOTO" = "$LOCAL" ]; then echo "EDIT IA PRO em dia"; exit 0; fi
echo "TEM VERSAO NOVA"
if [ "$1" = "--instalar" ]; then
  Z=$(mktemp -d)/EDIT-IA-PRO.zip
  curl -fsSL -o "$Z" "$URL"
  instalar "$Z"
  echo "$REMOTO" > $MARCA
fi
