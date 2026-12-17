"""Mede no corte (edit/cut.mp4, zoom 1, 1080x1920) o topo da cabeca e o centro do rosto a cada 0,2 s e grava
edit/topo_cabeca.json = [[t, topo, centro_y], ...] (None sem rosto). O reels.py converte pro quadro com zoom.
Pega o rosto mais ALTO (quem esta atras ou de perfil fica embaixo). Topo = topo do rosto - 55% da altura (cabelo).
Tambem corrige o edit/face_layout.json do curso: ele pega o MAIOR rosto, e numa mesa o maior e quem esta de costas
na frente da camera (zoom e moldura iam pra pessoa errada). Tomada em que o rosto mais alto esta longe do escolhido
troca pro mais alto.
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
out = []; caras = []; i = 0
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
            caras.append((i * PASSO, x[0] / W, x[1] / H, (x[0] + x[2]) / W, (x[1] + x[3]) / H, (x[5] + x[7]) / 2 / H, (x[11] + x[13]) / 2 / H))
    out.append([round(i * PASSO, 2), topo, centro]); i += 1
json.dump(out, open(f'{E}/topo_cabeca.json', 'w'))
v = [t for _, t, _ in out if t is not None]
print('topo da cabeca:', len(out), 'amostras,', len(v), 'com rosto', (min(v), int(np.median(v)), max(v)) if v else '')

FL = f'{E}/face_layout.json'
if os.path.exists(FL):
    fl = json.load(open(FL)); n = 0
    for sg in fl['segments']:
        cs = [c for c in caras if sg['start'] <= c[0] < sg['end']]
        if not cs: continue
        x0, y0, x1, y1, ey, my = [float(np.median([c[j] for c in cs])) for j in range(1, 7)]
        f = sg.get('face')
        if f and abs((f['x0'] + f['x1']) / 2 - (x0 + x1) / 2) < 0.08: continue
        sg['face'] = {**(f or {}), 'x0': round(x0, 4), 'y0': round(y0, 4), 'x1': round(x1, 4), 'y1': round(y1, 4), 'eyes_y': round(ey, 4), 'mouth_y': round(my, 4)}
        w = x1 - x0; sg['zone'] = {'x0': round(max(0, x0 - w), 4), 'y0': round(y0, 4), 'x1': round(min(1, x1 + w), 4), 'y1': round(y1, 4)}
        sg['core'] = {**sg['zone'], 'y0': round(ey, 4), 'y1': round(my, 4)}; sg['focus_y'] = round(ey, 4); n += 1
    json.dump(fl, open(FL, 'w'), indent=1)
    print(f'face_layout: {n} tomada(s) trocada(s) pro rosto mais alto')

# rosto_trilha.json (rastreio do curso, usado no "acompanhar" da moldura): ponto que salta longe dos vizinhos e
# rosto errado (mao, quadro, outra pessoa) e a janela mostrava a mesa (17/12/2026, c3 aos 9 s). Troca pelo vizinho.
rt = f'{E}/rosto_trilha.json'
if os.path.exists(rt):
    d = json.load(open(rt)); trocados = 0
    for tm in d.get('tomadas', []):
        ps = tm.get('pontos', [])
        bons = [p for p in ps if p[5]]
        if len(bons) < 5: continue
        mx, my = np.median([p[1] for p in bons]), np.median([p[2] for p in bons])
        ultimo = next((p[1:5] for p in ps if p[5] and abs(p[1] - mx) < 0.08 and abs(p[2] - my) < 0.06), None)
        for p in ps:
            if p[5] and abs(p[1] - mx) < 0.08 and abs(p[2] - my) < 0.06: ultimo = p[1:5]
            elif ultimo: p[1:5] = ultimo; trocados += 1
    if trocados:
        json.dump(d, open(rt, 'w')); print(f'rosto_trilha: {trocados} ponto(s) fora do rosto trocados pelo vizinho')
