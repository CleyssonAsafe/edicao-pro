"""Bruto vertical 1080x1920 de um pedaco de gravacao do Meet (1280x720, quem fala em tela cheia).
Segue o rosto (YuNet, 5x por segundo, mediana + zona morta + suavizacao) e corta 20 px de baixo (etiqueta com o nome).
Uso (python do editor-video, que tem cv2): ~/.claude/skills/editor-video/.venv/bin/python3 scripts/reels/meet_vertical.py <call.mp4> <inicio_s> <fim_s> <saida.mp4> [altura]
altura = parte de cima ocupada pela imagem (padrao 0.74). Pra tela dividida (modelos 3 e 5 dividida) use 0.5: a imagem
cabe nos 960 px da metade de baixo com a cabeca inteira; com 0.74 o rosto passa de 500 px e a cabeca sai cortada (18/12).
Depois: transcribe.py no bruto novo e config normal (bruto + transcricao). Rosto no terco de cima: o queixo nunca cai na faixa da legenda."""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np

src, a, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
ALTURA = float(sys.argv[5]) if len(sys.argv) > 5 else 0.74
MODEL = Path.home() / '.claude/skills/editor-video/assets/models/face_detection_yunet_2023mar.onnx'
cap = cv2.VideoCapture(src)
fps = 30                          # a gravacao do Meet e VFR: tudo sai em 30 fixos
W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
CH = H - 20                       # some a etiqueta "Nome Sobrenome" do Meet
CW = int(round(CH * 9 / 16)) // 2 * 2
det = cv2.FaceDetectorYN.create(str(MODEL), '', (W, H), 0.7, 0.3, 50)

def ler():   # ffmpeg com -ss antes do -i: pula direto (o cv2 decodificava a call desde o comeco)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', src, '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    while (buf := p.stdout.read(W * H * 3)) and len(buf) == W * H * 3:
        yield True, np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    p.wait()
quadros = ler()
frames, cx = [], []
n = int(round((b - a) * fps))
passo = max(1, int(round(fps / 5)))
for i, (ok, f) in zip(range(n), quadros):
    frames.append(None)           # passada 1 so mede o rosto (guardar 50 s de quadros 720p estoura a memoria)
    if i % passo == 0:
        _, faces = det.detect(f)
        cx.append(None if faces is None else float(max(faces, key=lambda r: r[2] * r[3])[0] + max(faces, key=lambda r: r[2] * r[3])[2] / 2))
# buracos: repete o ultimo ponto bom; mediana de 5; zona morta de 4% da largura; suaviza
ult = next((c for c in cx if c is not None), W / 2)
cx = [ult := (c if c is not None else ult) for c in cx]
med = [float(np.median(cx[max(0, i - 2):i + 3])) for i in range(len(cx))]
alvo, cur = [], med[0]
for m in med:
    if abs(m - cur) > 0.04 * W: cur = m
    alvo.append(cur)
xs = np.interp(np.arange(len(frames)), np.arange(len(alvo)) * passo, alvo)
k = int(fps * 0.6) | 1            # media movel de 0,6 s: o quadro anda devagar, sem pulo
xs = np.convolve(np.pad(xs, k // 2, mode='edge'), np.ones(k) / k, mode='valid')

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(fps), '-i', '-',
                        '-ss', str(a), '-t', str(len(frames) / fps), '-i', src, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out],
                       stdin=subprocess.PIPE)
# o Meet mostra so do peito pra cima: em tela cheia o rosto fica enorme e o queixo cai na faixa da legenda (17/12).
# A imagem ocupa os 74% de cima; embaixo, a faixa de baixo dela (a camisa) desfocada e escurecida, sob a legenda vidro.
HS = int(1920 * ALTURA); CW2 = int(round(1080 * CH / HS))
rampa = np.clip((np.arange(HS) - (HS - 140)) / 140, 0, 1)[:, None, None]   # emenda suave nos ultimos 140 px
for x, (ok, f) in zip(xs, ler()):
    x0 = int(np.clip(x - CW2 / 2, 0, W - CW2))
    reg = f[:CH, x0:x0 + CW2]
    fundo = cv2.resize(cv2.GaussianBlur(cv2.resize(reg[int(CH * 0.8):], (54, 96)), (0, 0), 3), (1080, 1920), interpolation=cv2.INTER_LINEAR)
    fundo = (fundo * 0.55).astype(np.uint8)
    c = cv2.resize(reg, (1080, HS), interpolation=cv2.INTER_CUBIC)
    c = cv2.addWeighted(c, 1.3, cv2.GaussianBlur(c, (0, 0), 2.0), -0.3, 0)   # devolve um pouco de nitidez da ampliacao
    fundo[:HS] = (c * (1 - rampa) + fundo[:HS] * rampa).astype(np.uint8)
    enc.stdin.write(fundo.tobytes())
enc.stdin.close(); enc.wait()
print(out, f'{len(frames) / fps:.2f}s', 'rosto achado em', sum(c is not None for c in cx), 'de', len(cx), 'amostras')
