#!/bin/sh
# Confere se este computador tem tudo pra fazer reels no molde v7 com a mesma qualidade. Uso: sh verificar.sh
# Cada FALTA diz como resolver. --quieto: so fala se faltar algo (e para).
SK=${EDITOR_VIDEO:-$HOME/.claude/skills/editor-video}; FICHAS=${FICHAS:-$HOME/.claude/fichas-clientes/edicao}
EP=$(cd "$(dirname "$0")/.." && pwd); falta=0
ok() { [ "$Q" ] || echo "ok    $1"; }
nao() { echo "FALTA $1"; echo "      -> $2"; falta=1; }
[ "$1" = "--quieto" ] && Q=1
command -v python3 >/dev/null && ok python3 || nao python3 "instale o Python 3 (python.org ou brew install python)"
python3 -c "import PIL" 2>/dev/null && ok Pillow || nao "Pillow (Python)" "pip3 install pillow"
command -v ffmpeg >/dev/null && ok ffmpeg || nao ffmpeg "o instalador do curso EDIT IA PRO deixa; ou brew install ffmpeg"
ffmpeg -hide_banner -filters 2>/dev/null | grep -q vidstabdetect && ok "ffmpeg com vidstab" || nao "ffmpeg sem vidstab (estabilizacao)" "brew install ffmpeg (o do brew vem com libvidstab)"
command -v node >/dev/null && ok node || nao node "o curso instala; ou brew install node (usado pra conferir o JS das cenas 3D)"
command -v ${UV:-uv} >/dev/null && ok uv || nao uv "curl -LsSf https://astral.sh/uv/install.sh | sh (ou defina UV=/caminho/do/uv)"
[ -f "$SK/helpers/portao.py" ] && [ -f "$SK/modelo-projeto/build.py" ] && ok "editor-video (curso EDIT IA PRO)" || nao "editor-video do curso em $SK" "README.md, passo 1 (curso pago, nao vem no repositorio); ou EDITOR_VIDEO=/caminho"
[ -f "$SK/modelo-projeto/compositions/cenas/3d/motor-three.js" ] && ok "motor 3D do curso" || nao "motor 3D (compositions/cenas/3d/motor-three.js)" "atualize o curso: scripts/atualizar_curso.sh"
[ -f "$SK/assets/models/face_detection_yunet_2023mar.onnx" ] && ok "detector de rosto" || nao "detector de rosto do curso" "atualize o curso"
[ -d "$FICHAS" ] && ok "fichas dos clientes ($FICHAS)" || nao "fichas dos clientes" "gh repo clone CleyssonAsafe/fichas-clientes ~/.claude/fichas-clientes"
for f in Poppins-Bold.ttf Poppins-Black.ttf; do [ -f "$EP/../fontes/$f" ] || [ -f "$FICHAS/fontes/$f" ] && ok "fonte $f" || nao "fonte $f" "esta no repositorio fichas-clientes (edicao/fontes)"; done
ls "$EP/../trilhas/batida-calma/"*.mp3 >/dev/null 2>&1 && ok "trilhas livres (CC0)" || nao "trilhas" "git pull na skill (pasta trilhas/)"
[ $falta = 0 ] && { [ "$Q" ] || echo "Tudo certo."; exit 0; } || exit 1
