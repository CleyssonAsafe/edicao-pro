"""Escreve no quadro branco (flipchart) que aparece no video, preso nele e atras da pessoa.

Cleysson 16/12/2026: "um deles ele ta usando um quadro, as coisas vao ficar no quadro que ele estiver falando".
Roda DEPOIS do corte (reels.sh --so-build) e ANTES da montagem (reels.sh --so-montar):
    uv run --directory ~/.claude/skills/editor-video python quadro.py <config.json>
O config ganha a chave "quadro":
    "quadro": {"ref_t": 30.0, "cantos": [[x,y] sup-esq, sup-dir, inf-dir, inf-esq],   # a folha num quadro do cut.mp4
               "paginas": [{"titulo": "INTERNO", "em": "Aqui",
                            "itens": [{"texto": "Treinamento", "em": "treinamento", "marca": "check"}, ...]}]}
"em" e a palavra da fala (corte), procurada em ordem: cada ancora so vale depois da anterior.
marca: check (laranja), x (laranja), destaque (texto laranja e sublinhado), grande (letra 2x, centro).
Como funciona: SIFT do quadro de referencia pra cada quadro (homografia, RANSAC), cantos suavizados dentro de cada
trecho, texto desenhado numa folha plana e entortado pro quadro, tinta em "multiplicar" (pega a luz do quadro) e
o recorte da pessoa (matte do curso) por cima: quando ele passa na frente, o texto fica atras dele.
Sai edit/cut.mp4 novo (o anterior fica em edit/cut_sem_quadro.mp4), proj/assets/cut.mp4 e edit/folha_quadro.jpg."""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.expanduser('~/.claude/skills/editor-video/helpers'))
import matte as MT  # noqa: E402

CFG = os.path.abspath(sys.argv[1]); C = json.load(open(CFG)); Q = C['quadro']
D = os.path.dirname(CFG); E = f'{D}/edit'; P = f'{D}/proj'
SRC = f'{E}/cut_sem_quadro.mp4'
if not os.path.exists(SRC):
    os.rename(f'{E}/cut.mp4', SRC)
TL = json.load(open(f'{E}/cut_timeline.json')); FPS = TL['fps']; W, H = TL['width'], TL['height']
inicios = sorted({0} | {round(s['out_start'] * FPS) for s in TL['segments'] if 'out_start' in s}) if any('out_start' in s for s in TL['segments']) else None
if inicios is None:   # sem out_start: soma as duracoes do edl
    edl = json.load(open(f'{E}/edl.json'))['ranges']; inicios, t = [], 0.0
    for r in edl:
        inicios.append(round(t * FPS)); t += float(r['end']) - float(r['start'])
PAL = json.load(open(f'{E}/palavras_onda.json'))['palavras']

def norm(s):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum() and unicodedata.category(c) != 'Mn')

ult = [-1.0]
def ancora(w):
    alvo = norm(w)
    for p in PAL:
        if p['start'] > ult[0] and norm(p['text']).startswith(alvo):
            ult[0] = p['start']; return p['start']
    sys.exit(f'quadro: palavra "{w}" nao achada depois de {ult[0]:.2f}s')

# linha do tempo do quadro
pags = []
for pg in Q['paginas']:
    t0 = ancora(pg['em']); its = [dict(it, t=ancora(it['em'])) for it in pg['itens']]
    pags.append(dict(pg, t=t0, itens=its))
for a, b in zip(pags, pags[1:]):
    a['fim'] = b['t']
pags[-1]['fim'] = 1e9

# folha plana (2x o tamanho que o quadro tem na tela)
cantos = np.float32(Q['cantos'])
BW = int(2 * max(np.linalg.norm(cantos[1] - cantos[0]), np.linalg.norm(cantos[2] - cantos[3])))
BH = int(2 * max(np.linalg.norm(cantos[3] - cantos[0]), np.linalg.norm(cantos[2] - cantos[1])))
FOLHA = np.float32([[0, 0], [BW, 0], [BW, BH], [0, BH]])
FONTE = Q.get('fonte', '/System/Library/Fonts/Supplemental/Chalkboard.ttc')
TINTA, LARANJA = (30, 42, 74), (253, 99, 1)
M = int(BW * 0.08)

def fonte(px):
    return ImageFont.truetype(FONTE, px, index=Q.get('fonte_index', 1))

def caber(txt, px, larg):
    while fonte(px).getlength(txt) > larg and px > 20:
        px -= 2
    return px

def ease(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3

def desenhar(t):
    """RGBA da folha no tempo t (segundos do corte), ou None."""
    pg = next((p for p in pags if p['t'] - 0.05 <= t < p['fim'] + 0.35), None)
    if pg is None:
        return None
    img = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    sai = 1.0 if t < pg['fim'] else 1 - (t - pg['fim']) / 0.35
    # titulo
    px = caber(pg['titulo'], int(BH * 0.105), BW - 2 * M); f = fonte(px)
    tw = f.getlength(pg['titulo']); y = int(BH * 0.06)
    lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ImageDraw.Draw(lay).text(((BW - tw) / 2, y), pg['titulo'], font=f, fill=TINTA + (255,))
    rev = ease((t - pg['t']) / 0.55)
    img.alpha_composite(revelar(lay, (BW - tw) / 2, tw, rev))
    yl = y + px * 1.25
    if rev > 0:
        d.line([((BW - tw) / 2, yl), ((BW - tw) / 2 + tw * ease((t - pg['t'] - 0.3) / 0.5), yl)], fill=LARANJA + (255,), width=max(4, px // 12))
    y = int(yl + BH * 0.07)
    passo = (BH * 0.93 - y) / max(len(pg['itens']), 4)
    for it in pg['itens']:
        if t < it['t']:
            break
        r = ease((t - it['t']) / 0.6); marca = it.get('marca', 'check')
        lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        if marca == 'grande':
            px = caber(it['texto'], int(passo * 1.5), BW - 2 * M); f = fonte(px); tw = f.getlength(it['texto'])
            x0 = (BW - tw) / 2; ld.text((x0, y), it['texto'], font=f, fill=LARANJA + (255,)); y += px * 1.25
        else:
            if 'px' not in pg:   # mesma letra em todos os itens da pagina: a do item mais longo
                pg['px'] = min(caber(x['texto'], int(passo * 0.62), BW - 2 * M - int(passo * 0.7)) for x in pg['itens'] if x.get('marca') != 'grande')
            px = pg['px']; f = fonte(px)
            x0 = M
            if marca in ('check', 'x'):
                s = px * 0.75; cx, cy = M + s / 2, y + px * 0.62
                if marca == 'check':
                    ld.line([(cx - s / 2, cy), (cx - s / 8, cy + s / 2.6), (cx + s / 2, cy - s / 2)], fill=LARANJA + (255,), width=max(5, px // 9), joint='curve')
                else:
                    ld.line([(cx - s / 2.4, cy - s / 2.4), (cx + s / 2.4, cy + s / 2.4)], fill=LARANJA + (255,), width=max(5, px // 9))
                    ld.line([(cx + s / 2.4, cy - s / 2.4), (cx - s / 2.4, cy + s / 2.4)], fill=LARANJA + (255,), width=max(5, px // 9))
                x0 = M + int(passo * 0.7)
            cor = LARANJA if marca == 'destaque' else TINTA
            ld.text((x0, y), it['texto'], font=f, fill=cor + (255,)); tw = f.getlength(it['texto'])
            if marca == 'destaque':
                ld.line([(x0, y + px * 1.2), (x0 + tw, y + px * 1.2)], fill=LARANJA + (255,), width=max(4, px // 12))
            y += passo
        img.alpha_composite(revelar(lay, M, BW - M, r))
    if sai < 1:
        a = np.array(img); a[..., 3] = (a[..., 3] * max(sai, 0)).astype(np.uint8); img = Image.fromarray(a)
    return img

def revelar(lay, x0, larg, r):
    """Escrita da esquerda pra direita: so mostra ate x0 + r*larg (com borda macia)."""
    if r >= 1:
        return lay
    a = np.array(lay); xs = np.arange(BW)[None, :]; lim = x0 + r * (larg + 40) - 20
    a[..., 3] = (a[..., 3] * np.clip((lim - xs) / 20, 0, 1)).astype(np.uint8)
    return Image.fromarray(a)

# rastreio: SIFT do quadro de referencia pra cada quadro
cap = cv2.VideoCapture(SRC); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
sift = cv2.SIFT_create(3000); S2 = 0.5
def mascara(ref):
    m = np.full((int(H * S2), int(W * S2)), 255, np.uint8)
    m[int(H * 0.76 * S2):] = 0                                   # mesa perto da camera: outro plano
    cv2.fillConvexPoly(m, (cantos * S2).astype(np.int32), 0)     # folha sem textura
    if ref:
        for b in Q.get('fora_ref', []):                          # pessoa no quadro de referencia
            m[int(b[1] * S2):int(b[3] * S2), int(b[0] * S2):int(b[2] * S2)] = 0
    return m
ri = int(round(Q['ref_t'] * FPS)); cap.set(cv2.CAP_PROP_POS_FRAMES, ri); ok, fr = cap.read(); assert ok
g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), None, fx=S2, fy=S2)
kr, dr = sift.detectAndCompute(g, mascara(True))
bf = cv2.BFMatcher(); cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
C4 = np.zeros((N, 4, 2), np.float32); bons = np.zeros(N, bool); ruins = 0
for i in range(N):
    ok, fr = cap.read()
    if not ok:
        N = i; C4 = C4[:N]; bons = bons[:N]; break
    g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), None, fx=S2, fy=S2)
    k, d = sift.detectAndCompute(g, mascara(False))
    Hm = None
    if d is not None and len(k) > 30:
        mm = [a for a, b in bf.knnMatch(dr, d, k=2) if a.distance < 0.72 * b.distance]
        if len(mm) >= 25:
            Hm, inl = cv2.findHomography(np.float32([kr[m.queryIdx].pt for m in mm]), np.float32([k[m.trainIdx].pt for m in mm]), cv2.RANSAC, 2.0)
            if Hm is None or inl.sum() < 25:
                Hm = None
    if Hm is not None:
        C4[i] = cv2.perspectiveTransform((cantos * S2)[None], Hm)[0] / S2; bons[i] = True
    else:
        ruins += 1
cap.release()
# buraco: copia o vizinho bom; depois media movel dentro de cada trecho (a camera pula nas emendas)
for i in range(N):
    if not bons[i]:
        j = next((j for j in list(range(i - 1, -1, -1)) + list(range(i + 1, N)) if bons[j]), None)
        C4[i] = C4[j] if j is not None else cantos
bordas = [b for b in inicios if 0 < b < N] + [N]; a = 0; R = 5
for b in bordas:
    seg = C4[a:b].copy()
    for i in range(b - a):
        C4[a + i] = seg[max(0, i - R):i + R + 1].mean(0)
    a = b
print(f'quadro: {N} quadros, {ruins} sem rastreio (copiados do vizinho), {len(pags)} paginas')
assert ruins < N * 0.1, 'rastreio do quadro falhou em mais de 10% dos quadros: conferir cantos e ref_t'

# render: tinta em multiplicar, pessoa por cima
eng = MT.make_engine((W, H)); seg_ini = set(inicios)
cap = cv2.VideoCapture(SRC)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', f'{E}/cut.mp4'], stdin=subprocess.PIPE)
# aproximar do quadro: em cada pagina nova a camera chega perto do flipchart e volta (pedido de 16/12/2026)
# suave (16/12: "o zoom ficou ruim, precisa ser suave"): rampa de 1,2 s em cosseno e centro FIXO por aproximacao
ZQ = Q.get('aproximar', 1.4); DQ = Q.get('aproximar_dur', 4.2); RQ = 1.2
alvos = []
for p in pags:
    a0, a1 = int(p['t'] * FPS), min(int((p['t'] + DQ) * FPS), N - 1)
    alvos.append((p['t'], np.median(C4[a0:a1 + 1].mean(1), axis=0)))
def zoom_q(t):
    for t0, c in alvos:
        x = t - t0
        if 0 <= x <= DQ:
            k = min(x / RQ, (DQ - x) / RQ, 1); k = 0.5 - 0.5 * np.cos(np.pi * k)
            return 1 + (ZQ - 1) * k, k, c
    return 1.0, 0.0, None
folha = []
for i in range(N):
    ok, fr = cap.read()
    if not ok:
        break
    if i in seg_ini:
        eng.reset()
    t = i / FPS; lay = desenhar(t)
    rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB); _, alfa_p = eng.process(rgb)
    if lay is not None:
        Hm = cv2.getPerspectiveTransform(FOLHA, C4[i])
        L = cv2.warpPerspective(np.array(lay), Hm, (W, H), flags=cv2.INTER_LINEAR)
        L = cv2.GaussianBlur(L, (0, 0), 0.6)
        a = (L[..., 3:4].astype(np.float32) / 255) * 0.94
        pa = alfa_p.astype(np.float32); pa = pa / 255 if pa.max() > 1.5 else pa
        a *= (1 - pa[..., None])
        cor = L[..., 2::-1].astype(np.float32)            # RGBA -> BGR
        f = fr.astype(np.float32)
        fr = np.clip(f * (1 - a) + (f * cor / 255) * a, 0, 255).astype(np.uint8)
    z, k, c = zoom_q(t)
    if z > 1.001:
        cx, cy = W / 2 + (c[0] - W / 2) * k, H / 2 + (c[1] - H / 2) * k   # o centro anda junto com o zoom: sem pulo pro lado
        w, h = W / z, H / z
        x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
        AF = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])   # subpixel: sem tremida
        fr = cv2.warpAffine(fr, AF, (W, H), flags=cv2.INTER_LANCZOS4)
    enc.stdin.write(fr.tobytes())
    if i % int(FPS * 2) == 0:
        folha.append(cv2.resize(fr, (216, 384)))
enc.stdin.close(); enc.wait(); eng.close()
assert enc.returncode == 0
lin = [np.hstack(folha[k:k + 10] + [np.zeros_like(folha[0])] * (10 - len(folha[k:k + 10]))) for k in range(0, len(folha), 10)]
cv2.imwrite(f'{E}/folha_quadro.jpg', np.vstack(lin), [cv2.IMWRITE_JPEG_QUALITY, 85])
if os.path.isdir(f'{P}/assets'):
    if not (os.path.exists(f'{P}/assets/cut.mp4') and os.path.samefile(f'{E}/cut.mp4', f'{P}/assets/cut.mp4')): subprocess.run(['cp', f'{E}/cut.mp4', f'{P}/assets/cut.mp4'], check=True)   # hardlink do reels.sh: ja e o mesmo arquivo
print(f'quadro: pronto, folha em {E}/folha_quadro.jpg')
