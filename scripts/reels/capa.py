"""Capa do reel pra grade do perfil (Cleysson 16/12/2026: "todos os videos tem que ter uma capa coerente pro perfil
nao ficar feio"). Todas as capas do cliente saem no mesmo layout: foto limpa do cliente tirada do proprio corte
(edit/cut.mp4, sem legenda), painel na cor "papel" da ficha embaixo e a headline do config nas fontes do reel.
O texto fica entre y 1000 e 1640: a grade do perfil mostra so o miolo 1080x1440 (corta 240 em cima e embaixo).
Uso: uv run --directory <editor-video> python capa.py <config.json>  ->  proj/renders/<nome>_capa.jpg"""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SK = os.environ.get('EDITOR_VIDEO', os.path.expanduser('~/.claude/skills/editor-video'))
EP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FICHAS = os.path.expanduser('~/.claude/fichas-clientes/edicao')
cfg = os.path.abspath(sys.argv[1]); D = os.path.dirname(cfg); C = json.load(open(cfg))
fi = json.load(open(f"{FICHAS}/{C['cliente']}.json"))
cor = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
PAPEL, TINTA, CINZA, DEST = (cor(fi['cores'][k]) for k in ('papel', 'tinta', 'cinza', 'destaque'))
fonte = lambda n: next(p for p in (f'{FICHAS}/fontes/{n}', f'{EP}/fontes/{n}') if os.path.exists(p))
FT = {'p': fonte('Poppins-Bold.ttf'), 'B': fonte('Poppins-Black.ttf'), 's': fonte(fi['fontes']['titulo'])}
TAM = {'p': 58, 'B': 132, 's': 96}

# 1. o melhor quadro: rosto mais alto (o cliente; quem esta de costas fica embaixo), grande, nitido e longe da borda
F = f'{D}/edit/cut.mp4'; W, H = 540, 960
det = cv2.FaceDetectorYN.create(f'{SK}/assets/models/face_detection_yunet_2023mar.onnx', '', (W, H), 0.7, 0.3, 50)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', F, '-vf', f'fps=1,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
melhor, i = None, 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3); _, f = det.detect(img)
    if f is not None and len(f):
        x = max(f, key=lambda r: r[3] * r[14]); cx = x[0] + x[2] / 2
        nit = cv2.Laplacian(cv2.cvtColor(img[int(max(x[1], 0)):int(x[1] + x[3]), int(max(x[0], 0)):int(x[0] + x[2])], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
        ol = abs(x[4] - x[6]) or 1; frente = max(0, 1 - abs(x[8] - (x[4] + x[6]) / 2) / (ol * 0.5))   # nariz no meio dos olhos = olhando pra camera
        nota = x[3] * x[14] * min(nit, 300) * (1 - abs(cx / W - 0.5)) * frente ** 2
        if i > 1 and C.get('capa_t', i) == i and (melhor is None or nota > melhor[0]): melhor = (nota, i, x)   # capa_t: o segundo escolhido a mao
    i += 1
assert melhor, 'nenhum rosto no corte'
_, t, x = melhor
q = f'{D}/edit/capa_quadro.png'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', F, '-frames:v', '1', q], check=True)
foto = Image.open(q).convert('RGB'); k = foto.width / W
fx, fy, fh = (x[0] + x[2] / 2) * k, (x[1] + x[3] / 2) * k, x[3] * k

# 2. enquadra: rosto com ~300 px de altura, centrado, olhos perto de y 560
z = min(max(300 / fh, 1.0), 2.2)
z = min(max(z, 1320 / max(foto.height - fy, 1)), 2.6)   # rosto baixo no quadro: zoom ate os olhos subirem pra y 600
foto = foto.resize((round(foto.width * z), round(foto.height * z)), Image.LANCZOS)
x0 = min(max(round(fx * z - 540), 0), foto.width - 1080); y0 = min(max(round(fy * z - 600), 0), foto.height - 1920)
cv_ = foto.crop((x0, y0, x0 + 1080, y0 + 1920))

# 3. layout da capa: cada reel um diferente (16/12/2026: "as capas tem que ser diferentes uma da outra, uma arte feita de um frame do video")
#    painel = foto + papel embaixo | escuro = foto inteira + degrade preto | tarja = faixa na cor de destaque
#    vidro = cartao vitrificado sobre a foto | pb = foto preto e branco + degrade
LAY = C.get('capa_layout', ['painel', 'escuro', 'tarja', 'vidro', 'pb'][sum(map(ord, C['nome'])) % 5])
TOPO = 1040; claro = LAY == 'painel'
if LAY == 'pb': cv_ = cv_.convert('L').convert('RGB')
if LAY == 'painel':
    mask = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(mask).rectangle((0, TOPO, 1080, 1920), fill=255)
    cv_ = Image.composite(Image.new('RGB', (1080, 1920), PAPEL), cv_, mask.filter(ImageFilter.GaussianBlur(28)))
elif LAY in ('escuro', 'pb', 'tarja'):
    g = np.clip((np.arange(1920) - 820) / 520, 0, 1) ** 1.2 * (0.82 if LAY != 'tarja' else 0.55)
    arr = np.asarray(cv_).astype(np.float32) * (1 - g[:, None, None]); cv_ = Image.fromarray(arr.astype(np.uint8))

# 4. headline do reel (mesmas linhas e pesos), cada linha encolhe ate caber
def medir(larg):
    out = []
    for peso, txt in C['headline']:
        tam = TAM[peso]
        while True:
            ft = ImageFont.truetype(FT[peso], tam)
            if ImageDraw.Draw(cv_).textlength(txt, font=ft) <= larg or tam < 30: break
            tam -= 2
        out.append((peso, txt, ft, round(tam * (1.12 if peso != 's' else 1.3))))
    return out
L = medir(860 if LAY in ('vidro', 'tarja') else 920); alt = sum(x[3] for x in L)
y = TOPO + 120 if LAY != 'painel' else TOPO + 120
if LAY == 'vidro':
    cx0, cy0, cx1, cy1 = 60, y - 50, 1020, y + alt + 40
    cart = cv_.crop((cx0, cy0, cx1, cy1)).filter(ImageFilter.GaussianBlur(26))
    cart = Image.blend(cart, Image.new('RGB', cart.size, (12, 12, 16)), 0.45)
    m = Image.new('L', cart.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *cart.size), 36, fill=255)
    cv_.paste(cart, (cx0, cy0), m); ImageDraw.Draw(cv_).rounded_rectangle((cx0, cy0, cx1, cy1), 36, outline=(255, 255, 255, 60), width=2)
d = ImageDraw.Draw(cv_)
x_txt = 110 if LAY == 'vidro' else 80
if LAY in ('painel', 'escuro', 'pb'): d.rectangle((80, y - 50, 180, y - 43), fill=DEST)
for peso, txt, ft, h in L:
    if LAY == 'tarja' and peso == 'B':
        y += 18; w = d.textlength(txt, font=ft); d.rectangle((x_txt - 24, y - 4, x_txt + w + 24, y + h - 8), fill=DEST)
        d.text((x_txt, y), txt, font=ft, fill=(255, 255, 255))
    else:
        cor_ = DEST if peso == 's' else (TINTA if claro else (255, 255, 255))
        d.text((x_txt, y), txt, font=ft, fill=cor_)
    y += h
assert y <= 1640, f'headline passa da area da grade (y {y})'
if fi.get('rodape'): d.text((80, max(1580, (cy1 + 30) if LAY == 'vidro' else 0)), fi['rodape'], font=ImageFont.truetype(FT['p'], 34), fill=CINZA if claro else (230, 230, 230))
s = f"{D}/proj/renders/{C['nome']}_capa.jpg"
cv_.save(s, quality=92); print('capa:', s, f'(quadro {t} s, {LAY})')
