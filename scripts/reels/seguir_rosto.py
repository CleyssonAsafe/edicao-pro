"""Recorte 1080x960 que ACOMPANHA o rosto, suavizado (metade de baixo do modelo 3).
18/12/2026, reprovado de novo: "o rosto dele nao pode ficar tao longe. O centro da atencao ali tem que ser o rosto".
Um zoom fixo pequeno, pra caber todas as inclinacoes, deixa o rosto longe. Regra: zoom unico pelo rosto (rosto com
LARGURA ~45% do quadro), cabeca inteira com folga pequena acima do cabelo, e o quadro segue o rosto devagar.
Uso (python do editor-video, que tem cv2): .venv/bin/python3 seguir_rosto.py <fala.mp4> <rosto.json> <saida.mp4> [largura 0.45] [zoom_max 2.4]"""
import json, subprocess, sys
import cv2, numpy as np

v, rj, out = sys.argv[1:4]
alvo = float(sys.argv[4]) if len(sys.argv) > 4 else 0.45
zmax = float(sys.argv[5]) if len(sys.argv) > 5 else 2.4
R = json.load(open(rj)); W, H, cx = R['w'], R['h'], R['caixas']
fps = 30
n = int(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v],
                             capture_output=True, text=True).stdout) * fps)
t = np.arange(n) / fps
k = np.array(cx, float)   # t, x, y, w, h, olho
# medida no Tiago (YuNet): cabelo ~0,24h acima da caixa, queixo/barba ~1,05h abaixo do topo da caixa
cxs = np.interp(t, k[:, 0], k[:, 1] + k[:, 3] / 2)
top = np.interp(t, k[:, 0], k[:, 2] - 0.24 * k[:, 4])
chin = np.interp(t, k[:, 0], k[:, 2] + 1.05 * k[:, 4])
fw = float(np.median(k[:, 3]))

def suave(a, s=1.2):   # janela gaussiana de ~s segundos: o quadro anda devagar, sem tremer
    g = np.exp(-0.5 * (np.arange(-3 * s * fps, 3 * s * fps + 1) / (s * fps / 2)) ** 2); g /= g.sum()
    p = len(g) // 2
    return np.convolve(np.pad(a, p, mode='edge'), g, mode='valid')

z = max(1.0, min(zmax, alvo * 1080 / fw))
while True:
    cw, ch = 1080 / z, 960 / z
    x0 = np.clip(suave(cxs) - cw / 2, 0, W - cw)
    y0 = np.clip(suave(top) - 0.07 * ch, 0, H - ch)
    # cabeca inteira em todo quadro: se o cabelo ou o queixo sair, desce o recorte no quadro, e se nao couber, menos zoom
    y0 = np.where(top < y0, np.maximum(top - 0.02 * ch, 0), y0)
    fora = (chin > y0 + ch) | (top < y0) | (cxs - fw / 2 < x0) | (cxs + fw / 2 > x0 + cw)
    if fora.mean() <= 0.02 or z <= 1.0: break
    z = max(1.0, z - 0.05)
y0 = suave(y0, 0.4)
print(f'  seguir rosto: zoom {z:.2f}, rosto {fw * z / 1080 * 100:.0f}% da largura, fora em {fora.mean() * 100:.1f}% dos quadros')

rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', v, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-r', str(fps), '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x960', '-r', str(fps), '-i', '-',
                       '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
i = 0
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    j = min(i, n - 1)
    M = np.float32([[z, 0, -x0[j] * z], [0, z, -y0[j] * z]])   # recorte com subpixel: movimento liso
    wr.stdin.write(cv2.warpAffine(np.frombuffer(b, np.uint8).reshape(H, W, 3), M, (1080, 960), flags=cv2.INTER_LANCZOS4).tobytes())
    i += 1
wr.stdin.close(); wr.wait(); rd.wait()
assert i > 0 and wr.returncode == 0, 'seguir_rosto: nada escrito'
