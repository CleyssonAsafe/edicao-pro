#!/bin/sh
# Reels no molde v7, do bruto ao link: corte -> palavras -> estabilizacao -> projeto -> cabeca -> montagem/render ->
# portao -> folha do 3D a cada 0,5 s -> previa 720p. Uso: sh reels.sh <config.json> [--so-build]
# Guia: referencias/reels-v7.md. Um reels.sh por vez: o render usa o processador todo.
# RASCUNHO=1 sh reels.sh ...: render draft, bem mais rapido, pra conferir e juntar ajustes; nunca sobe.
# --so-montar: pula o corte (ja feito) e so monta e renderiza de novo (mudou 3D, frase, banco).
set -e
AQUI=$(cd "$(dirname "$0")" && pwd); EP=$(dirname "$AQUI")
SK=${EDITOR_VIDEO:-$HOME/.claude/skills/editor-video}; UV=${UV:-uv}
CFG=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); D=$(dirname "$CFG"); E=$D/edit; P=$D/proj
NOME=$(python3 -c "import json;print(json.load(open('$CFG'))['nome'])"); CLI=$(python3 -c "import json;print(json.load(open('$CFG'))['cliente'])")
echo "== $NOME"
INICIO=$(date +%s)   # blindagem: o final tem que ser mais novo que isto
sh "$AQUI/verificar.sh" --quieto
if [ "$2" != "--so-montar" ]; then
  python3 "$AQUI/cortar.py" "$CFG"
  $UV run --directory "$SK" python "$SK/helpers/palavras_na_onda.py" "$E" >/dev/null 2>&1
  cp "$E/cut.mp4" "$E/cut_seco.mp4"
  ffmpeg -v error -y -i "$E/cut_seco.mp4" -vf vidstabdetect=shakiness=5:accuracy=15:result="$E/t.trf" -f null -
  ffmpeg -v error -y -i "$E/cut_seco.mp4" -vf "vidstabtransform=input=$E/t.trf:smoothing=30:zoom=4" -c:v libx264 -crf 14 \
    -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart "$E/cut_estab.mp4"
  cp "$E/cut_estab.mp4" "$E/cut.mp4"
  $UV run --directory "$SK" python "$SK/helpers/face_layout.py" --edit-dir "$E" >/dev/null 2>&1 || true
  if [ ! -d "$P" ]; then
    python3 "$SK/modelo-projeto/build.py" novo "$P" --edit "$E" --estilo laranja >/dev/null
    python3 "$EP/aplicar_estilo.py" "$P" --ficha "$CLI" | tail -1
  fi
  cp "$E/cut.mp4" "$P/assets/cut.mp4"   # o render reescreve o arquivo e quebra o link: copia sempre
fi
$UV run --directory "$SK" python "$AQUI/topo_cabeca.py" "$E" 2>&1 | grep -v WARN   # topo da cabeca + rosto certo no face_layout
A=$2; [ "$A" = "--so-montar" ] && A=""
python3 "$AQUI/reels.py" "$CFG" $A
[ "$2" = "--so-build" ] && exit 0
F=$P/renders/$NOME.mp4
# limitador de pico real (16/12/2026: com mais folga na voz o mix passou de -1 dBTP); o volume fica em -14 LUFS
ffmpeg -v error -y -i "$F" -c:v copy -af "aresample=192000,alimiter=limit=0.75:attack=1:release=60:level=disabled,aresample=48000" \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$F.lim.mp4" && mv "$F.lim.mp4" "$F"
$UV run --directory "$SK" python "$SK/helpers/portao.py" "$F" --projeto "$P" --ajustar-volume 2>&1 | grep -v '^\s*$' > "$P/renders/portao.txt" || true
tail -14 "$P/renders/portao.txt"
# portao reprovado trava o APROVADO (17/12/2026: saiu APROVADO com o portao reprovado). "portao_aceito": ["trecho do aviso"]
# no config libera so o que ja foi visto no quadro (ex.: texto que esta NA CENA, como logo num caderno)
PORTAO_OK=$(python3 - "$CFG" "$P/renders/portao.txt" <<'PY'
import json, sys
C = json.load(open(sys.argv[1])); t = open(sys.argv[2]).read().splitlines()
if any(l.startswith('PASSOU') for l in t): print('ok'); sys.exit()
r = [l for l in t if l.strip().startswith('- ') and not any(a in l for a in C.get('portao_aceito', []))]
print('nao' if r or not t else 'ok')
PY
)
[ "$PORTAO_OK" = ok ] || echo "PORTAO REPROVOU: nada sobe (aceitar so o que foi visto: portao_aceito no config)"
# folha do 3D: um quadro a cada 0,5 s de cada cena, so a janela do 3D (conferir colisao e rotulo antes de mostrar)
python3 - "$E" "$F" <<'PY'
import json, subprocess, sys
E, F = sys.argv[1], sys.argv[2]
for c in json.load(open(f'{E}/cenas3d_tempos.json')):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{c['de'] + 0.4:.2f}", '-to', f"{c['ate'] - 0.1:.2f}", '-i', F, '-vf',
                    'fps=2,crop=800:760:140:220,scale=320:-2,tile=6x6', '-frames:v', '1', f"{E}/folha3d_{c['id']}.jpg"])
    print('folha 3D:', f"{E}/folha3d_{c['id']}.jpg")
PY
ffmpeg -v error -y -i "$F" -vf scale=720:-2 -c:v libx264 -crf 22 -preset fast -c:a aac -b:a 160k -movflags +faststart "$P/renders/${NOME}_720.mp4"
echo "previa: $P/renders/${NOME}_720.mp4"
# blindagem (16/12/2026): arquivo novo, fala inteira, rosto inteiro na moldura, legenda fora do rosto. So sobe com APROVADO
$UV run --directory "$SK" python "$AQUI/blindagem.py" "$CFG" "$F" "$INICIO" $2 && [ "$PORTAO_OK" = ok ] && { [ "$RASCUNHO" ] && echo "RASCUNHO OK: rode de novo sem RASCUNHO pra final" || echo "APROVADO PARA SUBIR"; }
