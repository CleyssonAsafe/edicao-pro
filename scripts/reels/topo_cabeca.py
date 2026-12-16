"""Mede no corte (edit/cut.mp4, zoom 1, 1080x1920) o topo da cabeca e o centro do rosto a cada 0,2 s e grava
edit/topo_cabeca.json = [[t, topo, centro_y], ...] (None sem rosto). O reels.py converte pro quadro com zoom.
Pega o rosto mais ALTO (quem esta atras ou de perfil fica embaixo). Topo = topo do rosto - 55% da altura (cabelo).
Uso: uv run --directory <editor-video> python topo_cabeca.py <EDIT>"""
import json, os, subprocess, sys
import cv2, numpy as np

SK = os.environ.get('EDITOR_VIDEO', os.path.expanduser('~/.claude/skills/editor-video'))
M = f'{SK}/assets/models/face_detection_yunet_2023mar.onnx'
E = sys.argv[1]; F = f'{E}/cut.mp4'
W, H, PASSO = 540, 960, 0.2
det = cv2.FaceDetectorYN.create(M, '', (W, H), 0.6, 0.3, 5000)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', F, '-vf', f'fps={1 / PASSO},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                     stdout=subprocess.PIPE)
out = []; i = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    _, f = det.detect(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    topo = centro = None
    if f is not None:
        f = [x for x in f if x[3] > H * 0.05]
        if f:
            x = min(f, key=lambda r: r[1]); k = 1920 / H
            topo, centro = round(float(x[1] - 0.55 * x[3]) * k), round(float(x[1] + x[3] / 2) * k)
    out.append([round(i * PASSO, 2), topo, centro]); i += 1
json.dump(out, open(f'{E}/topo_cabeca.json', 'w'))
v = [t for _, t, _ in out if t is not None]
print('topo da cabeca:', len(out), 'amostras,', len(v), 'com rosto', (min(v), int(np.median(v)), max(v)) if v else '')
