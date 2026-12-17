"""Folha de flipchart que flutua ao lado da mao que a pessoa levanta e se escreve a mao no tempo da fala.

Cleysson 16/12/2026: no lugar do 3D, "desenho estilo quadro... quando ele aponta ou levanta a mao, a folha nasce
daquele lado". Irmao do quadro.py (que escreve num flipchart de verdade): aqui a folha e desenhada, parada no
canto da tela, com sombra, balanco leve e a pessoa por cima (a mao passa na frente da folha).
Roda DEPOIS do corte (reels.sh --so-build) e ANTES da montagem (reels.sh --so-montar):
    uv run --directory ~/.claude/skills/editor-video python folha.py <config.json> [--teste T1,T2,...]
O config ganha a chave "folha":
    "folha": {"folhas": [{"lado": "esq", "caixa": [x, y, largura], "em": "interno", "ate": "externo",
                          "titulo": "Consultor interno", "desde": "consultor",
                          "itens": [{"texto": "Salario fixo", "em": "salario", "marca": "check"}, ...]}]}
"em"/"ate": palavra da fala (ou {"palavra", "n", "desloca"} ou segundos do corte), procurada depois do gancho.
"ate" ausente = fica ate o fim. "desde": onde procurar os itens (falados antes do gesto). Duas folhas podem ficar juntas (uma de cada lado) pra comparar.
marca: check, x, ponto (traco), destaque (texto na cor de destaque e sublinhado).
Cores: papel e destaque da ficha do cliente. --teste so grava quadros (edit/folha_teste_<t>.jpg), sem video.
Sai edit/cut.mp4 novo (o anterior fica em edit/cut_sem_folha.mp4), proj/assets/cut.mp4 e edit/folha_folha.jpg."""
import json, math, os, re, subprocess, sys, unicodedata
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.expanduser('~/.claude/skills/editor-video/helpers'))
CFG = os.path.abspath(sys.argv[1]); C = json.load(open(CFG)); Q = C['folha']
TESTE = [float(x) for x in sys.argv[sys.argv.index('--teste') + 1].split(',')] if '--teste' in sys.argv else None
D = os.path.dirname(CFG); E = f'{D}/edit'; P = f'{D}/proj'
FICHA = json.load(open(os.path.expanduser(f'~/.claude/fichas-clientes/edicao/{C["cliente"]}.json'))).get('cores', {})
hexrgb = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
PAPEL, DEST = hexrgb(Q.get('papel', FICHA.get('papel', '#F4F1EB'))), hexrgb(Q.get('destaque', FICHA.get('destaque', '#FD6301')))
TINTA = hexrgb(Q.get('tinta', '#1E2A4A'))   # caneta azul-escura de flipchart
FONTE, FIDX = Q.get('fonte', '/System/Library/Fonts/MarkerFelt.ttc'), Q.get('fonte_index', 1)

SRC = f'{E}/cut_sem_folha.mp4'
if not os.path.exists(SRC) and not TESTE:
    os.rename(f'{E}/cut.mp4', SRC)
if not os.path.exists(SRC):
    SRC = f'{E}/cut.mp4'
TL = json.load(open(f'{E}/cut_timeline.json')); FPS = TL['fps']; W, H = TL['width'], TL['height']
SEGS = TL['segments']
inicios = sorted({0} | {round(s['out_start'] * FPS) for s in SEGS if 'out_start' in s})
# gancho = pecas do comeco ate o corte voltar no bruto (o corte pela onda parte o gancho em varias pecas)
GANCHO = next((a['out_end'] for a, b in zip(SEGS, SEGS[1:]) if b['src_start'] < a['src_end'] - 0.5), SEGS[0]['out_end']) if C.get('gancho', True) else 0.0
PAL = json.load(open(f'{E}/palavras_onda.json'))['palavras']
sa = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower())

def ancora(a, depois):
    if isinstance(a, (int, float)): return float(a)
    if isinstance(a, str): a = {'palavra': a}
    alvo, n = sa(a['palavra']), a.get('n', 1)
    for w in PAL:
        if w['start'] >= depois - 1e-3 and sa(w['text']).startswith(alvo):
            n -= 1
            if n == 0: return w['start'] + a.get('desloca', 0)
    sys.exit(f'folha: palavra "{a["palavra"]}" nao achada depois de {depois:.2f} s')

FOLHAS = []
for fo in Q['folhas']:
    t0 = ancora(fo['em'], GANCHO); its = []
    ult = ancora(fo['desde'], GANCHO) if 'desde' in fo else t0   # itens ditos antes do gesto: procura desde "desde"
    for k, it in enumerate(fo['itens']):
        ult = ancora(it['em'], ult); its.append(dict(it, t=max(ult, t0 + 0.6 + 0.4 * k)))   # dito antes da folha nascer: escreve em cascata
    fim = ancora(fo['ate'], t0) if 'ate' in fo else 1e9
    FOLHAS.append(dict(fo, t=t0, fim=fim, itens=its))

def ease(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3

def fonte(px):
    return ImageFont.truetype(FONTE, int(px), index=FIDX)

def quebrar(txt, px, larg):
    """Quebra em ate 2 linhas; encolhe se ainda nao couber."""
    px = int(px)
    for p1 in range(px, int(px * 0.8) - 1, -2):   # uma linha so, encolhendo ate 80%: sem palavra orfa na 2a linha
        if fonte(p1).getlength(txt) <= larg: return [txt], p1
    while True:
        f = fonte(px); ws = txt.split(); ls = ['']
        for w in ws:
            t = (ls[-1] + ' ' + w).strip()
            if f.getlength(t) <= larg or not ls[-1]: ls[-1] = t
            else: ls.append(w)
        if (len(ls) <= 2 and all(f.getlength(l) <= larg for l in ls)) or px < 18: return ls, px
        px -= 2

S = 2   # folha desenhada em 2x e reduzida: traco liso
def montar(fo):
    """Papel (com sombra) e a lista de camadas de tinta [(t_inicio, dur, RGBA, x0, larg)] da folha."""
    x, y, lw = fo['caixa']; BW = int(lw * S); BH = int(BW * fo.get('proporcao', 1.18)); M = int(BW * 0.09)
    pad = int(BW * 0.08)   # borda pra sombra e rotacao
    papel = Image.new('RGBA', (BW + 2 * pad, BH + 2 * pad), (0, 0, 0, 0))
    sombra = Image.new('L', papel.size, 0); ImageDraw.Draw(sombra).rounded_rectangle([pad + 6 * S, pad + 14 * S, pad + BW + 6 * S, pad + BH + 14 * S], 10 * S, fill=120)
    papel.putalpha(sombra.filter(ImageFilter.GaussianBlur(14 * S)))
    papel = Image.composite(Image.new('RGBA', papel.size, (0, 0, 0, 255)), Image.new('RGBA', papel.size, (0, 0, 0, 0)), papel.getchannel('A'))
    folha = Image.new('RGBA', (BW, BH), PAPEL + (255,)); fd = ImageDraw.Draw(folha)
    rng = np.random.default_rng(len(fo['titulo']))   # textura leve de papel, sempre a mesma
    ruido = (rng.normal(0, 3.5, (BH // 4, BW // 4)) ).astype(np.float32)
    ruido = cv2.resize(ruido, (BW, BH), interpolation=cv2.INTER_CUBIC)
    a = np.array(folha).astype(np.float32); a[..., :3] = np.clip(a[..., :3] + ruido[..., None], 0, 255); folha = Image.fromarray(a.astype(np.uint8))
    fd = ImageDraw.Draw(folha)
    for k in range(5):   # furos do bloco de flipchart no topo
        cx = BW * (0.18 + 0.16 * k); fd.ellipse([cx - 7 * S, 14 * S, cx + 7 * S, 28 * S], fill=(205, 200, 192, 255))
    fd.line([(0, 40 * S), (BW, 40 * S)], fill=(225, 220, 212, 255), width=S)
    msk = Image.new('L', (BW, BH), 0); ImageDraw.Draw(msk).rounded_rectangle([0, 0, BW - 1, BH - 1], 8 * S, fill=255)
    papel.paste(folha, (pad, pad), msk)
    camadas = []
    def camada(t, dur, desenho, x0, larg):
        lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); desenho(ImageDraw.Draw(lay)); camadas.append((t, dur, lay, x0, larg))
    # titulo
    tls, px = quebrar(fo['titulo'], BW * 0.115, BW - 2 * M); f = fonte(px); yy = 58 * S
    for l in tls:
        tw = f.getlength(l); xx = (BW - tw) / 2
        camada(fo['t'] + 0.25, 0.35 + 0.045 * len(l), lambda d, l=l, xx=xx, yy=yy: d.text((xx, yy), l, font=f, fill=TINTA + (255,)), xx, tw)
        yy += px * 1.12
    tw = max(f.getlength(l) for l in tls); xx = (BW - tw) / 2; yl = yy + px * 0.12
    camada(fo['t'] + 0.55, 0.45, lambda d: d.line([(xx, yl), (xx + tw, yl + 3 * S)], fill=DEST + (255,), width=max(5, px // 11)), xx, tw)
    yy = yl + BH * 0.06; passo = (BH * 0.95 - yy) / max(len(fo['itens']), 3)
    pxi = min(quebrar(it['texto'], min(passo * 0.5, BW * 0.098), BW - 2 * M - passo * 0.55)[1] for it in fo['itens'])
    for it in fo['itens']:
        ls, _ = quebrar(it['texto'], pxi, BW - 2 * M - passo * 0.55); f = fonte(pxi); marca = it.get('marca', 'check')
        s = pxi * 0.7; cx, cy = M + s / 2, yy + pxi * 0.62; lw_ = max(5, int(pxi / 8))
        def marcar(d, cx=cx, cy=cy, s=s, lw_=lw_, marca=marca):
            if marca == 'check': d.line([(cx - s / 2, cy), (cx - s / 8, cy + s / 2.4), (cx + s / 2, cy - s / 2)], fill=DEST + (255,), width=lw_, joint='curve')
            elif marca == 'x':
                d.line([(cx - s / 2.4, cy - s / 2.4), (cx + s / 2.4, cy + s / 2.4)], fill=DEST + (255,), width=lw_)
                d.line([(cx + s / 2.4, cy - s / 2.4), (cx - s / 2.4, cy + s / 2.4)], fill=DEST + (255,), width=lw_)
            elif marca == 'ponto': d.line([(cx - s / 3, cy), (cx + s / 3, cy)], fill=DEST + (255,), width=lw_)
        x0 = M + passo * 0.55 if marca != 'destaque' else M
        if marca != 'destaque': camada(it['t'] - 0.05, 0.25, marcar, M, s * 1.1)
        cor = DEST if marca == 'destaque' else TINTA
        for k, l in enumerate(ls):
            ly = yy + k * pxi * 1.05; lt = f.getlength(l)
            camada(it['t'] + 0.15 + 0.35 * k, 0.3 + 0.04 * len(l), lambda d, l=l, ly=ly, x0=x0, cor=cor: d.text((x0, ly), l, font=f, fill=cor + (255,)), x0, lt)
            if marca == 'destaque':
                camada(it['t'] + 0.5 + 0.35 * k, 0.35, lambda d, ly=ly, x0=x0, lt=lt: d.line([(x0, ly + pxi * 1.12), (x0 + lt, ly + pxi * 1.12)], fill=DEST + (255,), width=max(4, int(pxi) // 12)), x0, lt)
        yy += max(passo, len(ls) * pxi * 1.05 + pxi * 0.35)
    if yy > BH * 1.02: print(f'aviso: itens de "{fo["titulo"]}" passam do pe da folha: suba "proporcao" ou corte texto')
    return dict(papel=papel, camadas=camadas, BW=BW, BH=BH, pad=pad)

def revelar(lay, x0, larg, r):
    """Escrita da esquerda pra direita com borda macia (a caneta andando)."""
    if r >= 1: return lay
    a = np.array(lay); lim = x0 + r * (larg + 30 * S) - 15 * S; xs = np.arange(a.shape[1])[None, :]
    a[..., 3] = (a[..., 3] * np.clip((lim - xs) / (15 * S), 0, 1)).astype(np.uint8); return Image.fromarray(a)

for fo in FOLHAS: fo.update(montar(fo))
ENTRA, SAI = 0.7, 0.45

def quadro_folha(fo, t):
    """(RGBA premultiplicavel em 1x, matriz afim pra tela) ou None."""
    if not fo['t'] - 0.01 <= t < fo['fim'] + SAI: return None
    img = fo['papel'].copy(); pad = fo['pad']
    for t0, dur, lay, x0, larg in fo['camadas']:
        if t >= t0: img.alpha_composite(revelar(lay, x0, larg, ease((t - t0) / dur)), (pad, pad))
    e = ease((t - fo['t']) / ENTRA); s = 1 - ease((t - fo['fim']) / SAI) if t >= fo['fim'] else 1.0
    lado = -1 if fo['lado'] == 'esq' else 1
    x, y, lw = fo['caixa']
    ang = lado * fo.get('giro', 2.5) * (1 - 0.15 * math.sin(t * 1.3))          # leve, balancando
    dx = lado * 60 * (1 - e)                                                   # vem do lado da mao, sem pulo
    dy = 6 * math.sin(t * 2 * math.pi * 0.22) + 30 * (1 - e)
    k = 0.9 + 0.1 * e
    img = img.resize((img.width // S, img.height // S), Image.LANCZOS)   # desenhada em 2x: traco liso
    cx, cy = x + lw / 2 + dx, y + lw * fo.get('proporcao', 1.18) / 2 + dy
    iw, ih = img.size
    Mt = cv2.getRotationMatrix2D((iw / 2, ih / 2), ang, k); Mt[0, 2] += cx - iw / 2; Mt[1, 2] += cy - ih / 2
    return np.array(img), Mt, min(e * 1.4, 1) * s

def compor(fr, t, alfa_p):
    for fo in FOLHAS:
        r = quadro_folha(fo, t)
        if r is None: continue
        img, Mt, op = r
        L = cv2.warpAffine(img, Mt, (W, H), flags=cv2.INTER_LINEAR)
        a = L[..., 3:4].astype(np.float32) / 255 * op
        if alfa_p is not None: a *= (1 - alfa_p[..., None])
        fr = (fr.astype(np.float32) * (1 - a) + L[..., 2::-1].astype(np.float32) * a).astype(np.uint8)
    return fr

def alfa(eng, rgb):
    _, pa = eng.process(rgb); pa = pa.astype(np.float32); return pa / 255 if pa.max() > 1.5 else pa

import matte as MT  # noqa: E402
eng = MT.make_engine((W, H))
if TESTE:
    cap = cv2.VideoCapture(SRC)
    for t in TESTE:
        i = round(t * FPS); eng.reset(); cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, i - 12))
        for _ in range(min(i, 12)): ok, fr = cap.read(); eng.process(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))   # matte estabiliza
        ok, fr = cap.read(); assert ok, t
        out = compor(fr, t, alfa(eng, cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
        cv2.imwrite(f'{E}/folha_teste_{t:.2f}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(f'{E}/folha_teste_{t:.2f}.jpg')
    eng.close(); sys.exit(0)

cap = cv2.VideoCapture(SRC); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); seg_ini = set(inicios)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', f'{E}/cut.mp4'], stdin=subprocess.PIPE)
folha = []; ant = -9
for i in range(N):
    ok, fr = cap.read()
    if not ok: break
    t = i / FPS
    if any(fo['t'] - 0.6 <= t < fo['fim'] + SAI for fo in FOLHAS):   # matte comeca 0,6 s antes: ja estavel quando a folha nasce
        if i in seg_ini or i - 1 != ant: eng.reset()
        fr = compor(fr, t, alfa(eng, cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))); ant = i
    enc.stdin.write(fr.tobytes())
    if i % int(FPS) == 0: folha.append(cv2.resize(fr, (216, 384)))
enc.stdin.close(); enc.wait(); eng.close()
assert enc.returncode == 0
lin = [np.hstack(folha[k:k + 10] + [np.zeros_like(folha[0])] * (10 - len(folha[k:k + 10]))) for k in range(0, len(folha), 10)]
cv2.imwrite(f'{E}/folha_folha.jpg', np.vstack(lin), [cv2.IMWRITE_JPEG_QUALITY, 85])
if os.path.isdir(f'{P}/assets'):
    if not (os.path.exists(f'{P}/assets/cut.mp4') and os.path.samefile(f'{E}/cut.mp4', f'{P}/assets/cut.mp4')): subprocess.run(['cp', f'{E}/cut.mp4', f'{P}/assets/cut.mp4'], check=True)
print(f'folha: pronto ({len(FOLHAS)} folhas), quadros a cada 1 s em {E}/folha_folha.jpg')
