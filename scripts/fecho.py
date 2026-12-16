#!/usr/bin/env python3
"""Fecho editorial (padrao aprovado em 11/12/2026), nas cores e fontes da ficha do cliente.

A foto (ou o ultimo quadro do video) sai da tela cheia e pousa num retrato emoldurado sobre papel claro;
depois entram, em sequencia: frase em serifa italica, fio na cor de destaque desenhando do centro, versalete
espacado e uma linha discreta (data ou @). Sem brilho, sem contorno, sem sombra no texto.

Uso:
  python3 fecho.py --ficha meu-cliente --foto grupo_grade.png --titulo "Obrigado, time." \
      --linha "PELO CARINHO E PELA LEMBRANCA" --rodape "11 · 12" --saida fecho.mp4
  --foto e opcional: sem ela, so o papel com a tipografia (fecho de reels de fala).
  A foto ja deve vir com a cor aplicada (grade da ficha) e em 9:16 (qualquer resolucao).
"""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ficha as FI
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(os.path.dirname(AQUI), 'fontes')
W, H, FPS = 1080, 1920, 30

ap = argparse.ArgumentParser()
ap.add_argument('--ficha', default='_casa')
ap.add_argument('--foto')
ap.add_argument('--titulo', required=True)
ap.add_argument('--linha', default='')
ap.add_argument('--rodape')
ap.add_argument('--dur', type=float, default=6.0)
ap.add_argument('--crop-y', type=int, default=280, help='onde comeca o recorte 4:5 dentro do 9:16 (em 1080x1920)')
ap.add_argument('--saida', required=True)
a = ap.parse_args()
F = FI.carregar(a.ficha)
if a.rodape is None:
    a.rodape = F.get('rodape', '')
PAPEL, TINTA, LARANJA = FI.rgb(F['cores']['papel']), FI.rgb(F['cores']['tinta']), FI.rgb(F['cores']['destaque'])

RX0, RY0, RX1, RY1 = 160, 230, 920, 1180
S_END = (RX1 - RX0) / W
OFF_END = (RX0, RY0 - a.crop_y * S_END)
foto = None
if a.foto:
    foto = Image.open(a.foto).convert('RGB')
    if abs(foto.width / foto.height - 9 / 16) > 0.01:
        raise SystemExit('a foto tem que estar em 9:16')
k = (foto.width / W) if foto else 1


def ease_io(t): return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def ease_out(t): return 1 - (1 - t) ** 4
def prog(t, s, d): return min(1, max(0, (t - s) / d))
def lerp(x, y, p): return x + (y - x) * p


# titulo: serifa italica, encolhe ate caber em 900 px
tam = 124
while True:
    fs = ImageFont.truetype(FI.fonte(F['fontes']['titulo']), tam)
    if F['fontes'].get('titulo_eixos'):
        try:
            fs.set_variation_by_axes(F['fontes']['titulo_eixos'])
        except OSError:
            pass  # fonte comum (nao variavel): usa como esta
    if fs.getlength(a.titulo) <= 760 or tam <= 70:
        break
    tam -= 4
# titulo longo: em vez de espremer numa linha, quebra em duas linhas equilibradas
TIT, TIT_DY = a.titulo, 0
if fs.getlength(a.titulo) > 760:
    pal = a.titulo.split()
    corte = min(range(1, len(pal)), key=lambda i: abs(fs.getlength(' '.join(pal[:i])) - fs.getlength(' '.join(pal[i:]))))
    tam = 124
    while True:
        fs = ImageFont.truetype(FI.fonte(F['fontes']['titulo']), tam)
        if F['fontes'].get('titulo_eixos'):
            try:
                fs.set_variation_by_axes(F['fontes']['titulo_eixos'])
            except OSError:
                pass
        if max(fs.getlength(' '.join(pal[:corte])), fs.getlength(' '.join(pal[corte:]))) <= 860 or tam <= 60:
            break
        tam -= 4
    TIT, TIT_DY = ' '.join(pal[:corte]) + '\n' + ' '.join(pal[corte:]), -int(tam * 0.55)
fc = ImageFont.truetype(FI.fonte(F['fontes']['apoio']), 32); fc.set_variation_by_axes(F['fontes'].get('apoio_eixos', [500]))
fd = ImageFont.truetype(FI.fonte(F['fontes']['apoio']), 26); fd.set_variation_by_axes([400])

# sem foto o bloco de texto sobe para o meio da tela
Y0 = 1190 if foto else 760

sombra = Image.new('L', (W, H), 0)
ImageDraw.Draw(sombra).rounded_rectangle((RX0 + 6, RY0 + 22, RX1 - 6, RY1 + 26), 10, fill=70)
sombra = sombra.filter(ImageFilter.GaussianBlur(28))


def espacado(d, txt, font, cy, track, fill):
    larg = [d.textlength(c, font=font) for c in txt]
    x = W / 2 - (sum(larg) + track * (len(txt) - 1)) / 2
    for c, l in zip(txt, larg):
        d.text((x, cy), c, font=font, fill=fill, anchor='lm')
        x += l + track


ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                       '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow',
                       '-crf', '16', '-pix_fmt', 'yuv420p', a.saida], stdin=subprocess.PIPE)
off = 0 if foto else -0.9  # sem foto, o texto comeca antes
for i in range(int(a.dur * FPS)):
    t = i / FPS
    fr = Image.new('RGB', (W, H), PAPEL)
    if foto:
        p = ease_io(prog(t, 0.55, 1.5))
        base = lerp(1.0, S_END, p)
        s = base * (1 + 0.012 * prog(t, 2.0, 4.0))
        ox = lerp(0, OFF_END[0], p) - (s - base) * W / 2
        oy = lerp(0, OFF_END[1], p) - (s - base) * (a.crop_y + 675)
        clip = (lerp(0, RX0, p), lerp(0, RY0, p), lerp(W, RX1, p), lerp(H, RY1, p))
        if p > 0.6:
            al = int(255 * (p - 0.6) / 0.4)
            fr.paste(Image.new('RGB', (W, H), (60, 50, 40)), (0, 0), sombra.point(lambda v: v * al // 255))
        img = foto.resize((int(foto.width / k * s), int(foto.height / k * s)),
                          Image.BILINEAR if p < 1 else Image.LANCZOS)
        cam = Image.new('RGB', (W, H), PAPEL)
        cam.paste(img, (int(round(ox)), int(round(oy))))
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle([int(c) for c in clip], int(lerp(0, 10, p)), fill=255)
        fr.paste(cam, (0, 0), m)
    d = ImageDraw.Draw(fr)
    q = ease_out(prog(t, 1.75 + off, 1.0))
    if q > 0:
        lay = Image.new('RGBA', (W, 420), (0, 0, 0, 0))
        ImageDraw.Draw(lay).multiline_text((W / 2, 210 + TIT_DY + (1 - q) * 90), TIT, font=fs, align='center',
                                           spacing=int(tam * 0.12), fill=TINTA + (int(255 * min(1, q * 1.6)),), anchor='mm')
        fr.paste(lay, (0, Y0 - 100), lay)
    q = ease_out(prog(t, 2.35 + off, 0.7))
    if q > 0:
        d.rectangle((W / 2 - 64 * q, Y0 + 214, W / 2 + 64 * q, Y0 + 217), fill=LARANJA)
    if a.linha:
        q = ease_out(prog(t, 2.6 + off, 1.3))
        if q > 0:
            espacado(d, a.linha.upper(), fc, Y0 + 262, lerp(8, 5, q), tuple(int(lerp(PAPEL[j], 70, q)) for j in range(3)))
    if a.rodape:
        q = ease_out(prog(t, 3.3 + off, 1.0))
        if q > 0:
            espacado(d, a.rodape, fd, Y0 + 315, 5, tuple(int(lerp(PAPEL[j], 130, q)) for j in range(3)))
    ff.stdin.write(fr.tobytes())
ff.stdin.close()
ff.wait()
print('fecho pronto:', a.saida)
