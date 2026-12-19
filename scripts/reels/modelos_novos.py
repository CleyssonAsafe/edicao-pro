#!/usr/bin/env python3
"""Reels nos modelos novos (17/12/2026): 3 = tela dividida (vidro em cima, pessoa embaixo), 5 = explicativa
(pessoa, depois vidro em tela cheia sobre o fundo desfocado, depois dividida), 6 = so narracao com ANIMACAO DE
PERSONAGEM (cena tipo "html" desenhada em SVG; video de banco foi reprovado em 17/12/2026).
Os modelos 1 e 2 continuam no reels.sh. Guia: referencias/modelos-novos.md.

Uso:
  python3 modelos_novos.py <config.json> preparar   # junta os trechos, corte seco, -14 LUFS, transcreve e escreve
                                                    # edit/palavras.txt (tempos do video final, pra escrever as cenas)
  python3 modelos_novos.py <config.json> montar     # escreve o projeto HyperFrames em proj/ e roda o check
  python3 modelos_novos.py <config.json> render     # renderiza, limita o pico e entrega <pasta>/<nome>.mp4 + capa

Antes de montar, o roteiro_criativo.md da pasta tem que existir (SKILL.md, secao 1b).

config.json (pasta do corte):
{
 "nome": "cliente_tema", "modelo": 3,
 "cor": "#FD6301",                       # cor de destaque do cliente (ficha)
 "fala": [["~/bruto.MOV", 0.0, 69.2]],   # trechos em ordem [arquivo, de, ate]; no modelo 6 so a voz e usada
  "rosto_largura": 0.45,                  # modelo 3: largura do rosto no quadro de baixo; o recorte ACOMPANHA o rosto (seguir_rosto.py)
 "zoom_max": 2.4,                        # teto desse zoom; a cabeca inteira manda: se nao couber, o zoom desce sozinho
 "fundo": "#F4EFE8",                     # modelo 6: cor do cenario da animacao
 "banco": [],                            # descontinuado no 6 (reprovado 17/12/2026); so se o cliente pedir
 "layout": [[2.2, 7.0, "info"], [7.0, 9.9, "dividida"]],   # so modelo 5; fora dos intervalos = pessoa em tela cheia
 "legenda_y": 920,                       # opcional (padrao: 3 -> 920, 5 -> 1150, 6 -> 1250)
 "legenda_fundo": "rgba(63,45,127,.85)",  # opcional: cor atras da legenda quando o fundo do video e claro
 "fim": 0.6,                             # segundos que seguram depois da ultima palavra
 "trocas": [["a pesar", "apesar"]],      # conserta a transcricao na legenda (confira o palavras.txt)
 "cenas": [ {"tipo": "titulo", "de": 0.3, "ate": 4.4, "texto": "Impostos em 2027", "y": 300}, ... ]
}
Tipos de cena (todos com de, ate e y opcional; tempos no video final, "t" = momento do efeito):
  titulo  {texto, tam=64}                  vidro com texto, entra subindo com desfoque
  frase   {texto, tam=84}                  impacto: entra com escala 0,92 -> 1
  rotulos {itens: [[t, texto]], cor: cinza|destaque, riscar: t, esmaecer: t}
  chat    {nome, bolhas: [[t, texto, eu|ele]], fundo}   fundo opcional (cor escura em parede clara)
  barras  {t, itens: [[rotulo, 0..1, cinza|destaque]]}    barras crescem (sem numero inventado)
  numero  {t, antes, depois, rotulo}       numero rola de antes pra depois na palavra
  medidor {t, rotulo, de_pct=0.18}         barra que enche
  check   {t, x=470, tam=140}              check desenhado
  html    {arquivo, js}                    cena livre: fragmento HTML/SVG (personagem, cenario) da pasta do corte e um
                                           arquivo .js com linhas GSAP que usam `tl` e tempos do video final
"""
import json, os, subprocess, sys, shutil

AQUI = os.path.dirname(os.path.abspath(__file__))
SK = os.environ.get('EDITOR_VIDEO', os.path.expanduser('~/.claude/skills/editor-video'))
UV = os.environ.get('UV', shutil.which('uv') or os.path.expanduser('~/.local/bin/uv'))
HF = 'hyperframes@0.10.46'
def ex(p): return os.path.expanduser(p)
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:#151414; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; font-family:'Poppins', sans-serif; }
video.full { position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
.abs { position:absolute; }
.vidro { background:rgba(255,255,255,.16); backdrop-filter:blur(26px) saturate(150%); -webkit-backdrop-filter:blur(26px) saturate(150%);
  border:1.5px solid rgba(255,255,255,.40); box-shadow:0 24px 70px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.45); border-radius:38px; }
.leg { position:absolute; left:0; width:1080px; text-align:center; }
.leg .in { display:inline-block; padding:16px 34px; font-family:'Playfair Display', serif; font-weight:500; font-size:52px; line-height:1.18;
  color:#fff; text-shadow:0 2px 14px rgba(0,0,0,.35); border-radius:30px; }
.bolha { display:inline-block; padding:18px 30px; border-radius:30px; font-size:40px; font-weight:600; margin-bottom:18px; }
.eu { background:var(--cor); color:#fff; } .ele { background:rgba(255,255,255,.88); color:#262422; }
.rot { font-family:'Inter', sans-serif; font-size:30px; color:rgba(255,255,255,.85); letter-spacing:.02em; }
.av { width:78px; height:78px; border-radius:50%; display:inline-block; vertical-align:middle; margin-right:20px; }
.nome { font-size:38px; font-weight:700; color:#fff; vertical-align:middle; }
.chip { display:inline-block; position:relative; padding:16px 34px; border-radius:26px; font-size:44px; font-weight:700; margin:10px 0; }
.chip.cinza { background:rgba(255,255,255,.85); color:#262422; } .chip.destaque { background:var(--cor); color:#fff; }
.risco { position:absolute; left:18px; right:18px; top:50%; height:7px; border-radius:4px; background:var(--cor); transform-origin:0 50%; }
"""

class Peca:
    def __init__(s, dur): s.dur, s.html, s.js, s.n = dur, [], [], 0
    def clip(s, id, t0, t1, inner, style='', cls='abs', lane=2):
        s.html.append(f'<div id="{id}" class="clip {cls}" data-start="{t0:.2f}" data-duration="{t1 - t0:.2f}" data-track-index="{lane}" style="{style}"><div class="in">{inner}</div></div>')
    def video(s, id, src, t0, t1, mstart=0, style='', som=False, lane=0, z=0):
        a = 'data-has-audio="true"' if som else 'muted'
        s.html.append(f'<video id="{id}" class="clip full" src="assets/{src}" data-start="{t0:.2f}" data-duration="{t1 - t0:.2f}" data-media-start="{mstart:.2f}" data-track-index="{lane}" {a} playsinline style="z-index:{z};{style}"></video>')
    def audio(s, id, src, t0, t1, lane=5):
        s.html.append(f'<audio id="{id}" class="clip" src="assets/{src}" data-start="{t0:.2f}" data-duration="{t1 - t0:.2f}" data-volume="1" data-track-index="{lane}"></audio>')
    def entra(s, sel, t, dur=0.8, y=40, blur=10):
        s.js.append(f"tl.fromTo('{sel}',{{opacity:0,y:{y},filter:'blur({blur}px)'}},{{opacity:1,y:0,filter:'blur(0px)',duration:{dur},ease:'power3.out'}},{t:.2f});")
    def sai(s, sel, t, dur=0.3):
        s.js.append(f"tl.to('{sel}',{{opacity:0,duration:{dur},ease:'power2.in'}},{t - dur:.2f});")
    def zoom(s, sel, t0, t1, de=1.0, ate=1.06):
        s.js.append(f"tl.fromTo('{sel}',{{scale:{de}}},{{scale:{ate},duration:{t1 - t0:.2f},ease:'none'}},{t0:.2f});")
    def check(s, id, t0, t1, x, y, tam=140, t=None, lane=3):
        svg = (f'<svg width="{tam}" height="{tam}" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="rgba(255,255,255,.18)" stroke="rgba(255,255,255,.5)" stroke-width="2"/>'
               f'<path class="ck" d="M28 52 L44 67 L73 36" fill="none" stroke="var(--cor)" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="70" stroke-dashoffset="70"/></svg>')
        s.clip(id, t0, t1, svg, f'left:{x}px;top:{y}px;z-index:40', 'abs', lane)
        s.entra(f'#{id} .in', t0, 0.5, 10, 6)
        s.js.append(f"tl.to('#{id} .ck',{{strokeDashoffset:0,duration:0.7,ease:'power2.inOut'}},{(t or t0 + 0.2):.2f});")
    def legendas(s, frases, y, lane=7):
        for a, b, txt in frases:
            i = s.n; s.n += 1
            s.clip(f'lg{i}', a, b, txt, f'top:{y}px;z-index:50', 'leg', lane)
            s.html[-1] = s.html[-1].replace('<div class="in">', '<div class="in vidro">')
            s.entra(f'#lg{i} .in', a, 0.35, 12, 0)  # sem desfoque: muito blur junto da tela preta no render
            s.sai(f'#lg{i} .in', b, 0.18)

def frases(words, maxc=24):
    """Legenda frase por frase: quebra no ponto, na virgula com folego ou em maxc letras."""
    out, cur = [], []
    for w in words:
        # pilula acima de ~30 letras passa de x 940 (zona segura), entao a palavra que estoura abre a proxima frase (18/12/2026)
        if cur and len(' '.join(x['text'].strip() for x in cur + [w])) > 30:
            out.append([cur[0]['start'], cur[-1]['end'], ' '.join(x['text'].strip() for x in cur)]); cur = []
        cur.append(w); txt = ' '.join(x['text'].strip() for x in cur)
        if len(txt) >= maxc or txt[-1] in '.?!' or (txt[-1] == ',' and cur[-1]['end'] - cur[0]['start'] > 0.75):
            out.append([cur[0]['start'], cur[-1]['end'], txt]); cur = []
    if cur: out.append([cur[0]['start'], cur[-1]['end'], ' '.join(x['text'].strip() for x in cur)])
    for i in range(len(out) - 1):
        if out[i + 1][0] - out[i][1] < 0.6: out[i][1] = out[i + 1][0]
    return [(a, b, t.rstrip(',')) for a, b, t in out]

# ---------- cenas ----------
def cena(p, i, c):
    tipo, a, b = c['tipo'], c['de'], c['ate']; y = c.get('y', 300); id = f'c{i}'
    centro = f'left:0;width:1080px;top:{y}px;text-align:center;z-index:30'
    if tipo in ('titulo', 'frase'):
        tam = c.get('tam', 64 if tipo == 'titulo' else 84)
        p.clip(id, a, b, f'<div class="vidro" style="display:inline-block;padding:26px 50px;font-size:{tam}px;font-weight:700;color:#fff">{c["texto"]}</div>', centro)
        if tipo == 'titulo': p.entra(f'#{id} .in', a, 0.8, 26, 12)
        else: p.js.append(f"tl.fromTo('#{id} .in',{{opacity:0,scale:0.92,filter:'blur(10px)'}},{{opacity:1,scale:1,filter:'blur(0px)',duration:0.5,ease:'power3.out'}},{a:.2f});")
    elif tipo == 'rotulos':
        cor = c.get('cor', 'cinza')
        inner = ''.join(f'<div><span id="{id}_{k}" class="chip {cor}">{t}<span id="{id}_r{k}" class="risco" style="transform:scaleX(0)"></span></span></div>'
                        if c.get('riscar') else f'<div><span id="{id}_{k}" class="chip {cor}">{t}</span></div>' for k, (_, t) in enumerate(c['itens']))
        p.clip(id, a, b, inner, centro)
        p.js.append(f"tl.set('#{id} .in',{{opacity:1}},{a:.2f});")
        for k, (t, _) in enumerate(c['itens']): p.entra(f'#{id}_{k}', t, 0.6, 24, 6)
        if c.get('riscar'):
            for k in range(len(c['itens'])):
                p.js.append(f"tl.fromTo('#{id}_r{k}',{{scaleX:0}},{{scaleX:1,duration:0.45,ease:'power2.inOut'}},{c['riscar'] + k * 0.3:.2f});")
        if c.get('esmaecer'): p.js.append(f"tl.to('#{id} .chip',{{opacity:0.32,duration:0.8,ease:'power2.inOut'}},{c['esmaecer']:.2f});")
    elif tipo == 'chat':
        bol = ''.join(f'<div style="text-align:{"right" if q == "eu" else "left"}"><span id="{id}_{k}" class="bolha {q}">{t}</span></div>' for k, (_, t, q) in enumerate(c['bolhas']))
        p.clip(id, a, b, f'<div class="vidro" style="width:820px;padding:34px 36px;text-align:left;{"background:" + c["fundo"] if c.get("fundo") else ""}"><div style="margin-bottom:26px"><span class="av" style="background:#9a958f"></span>'
               f'<span class="nome">{c.get("nome", "Cliente")}</span></div>{bol}</div>', f'left:130px;top:{y}px;z-index:30')
        p.entra(f'#{id} .in', a, 0.9, 40, 12)
        for k, (t, _, _) in enumerate(c['bolhas']): p.entra(f'#{id}_{k}', t, 0.6, 24, 6)
    elif tipo == 'barras':
        n = len(c['itens']); w = 760 // n
        cols = ''.join(f'<div style="display:inline-block;width:{w}px;vertical-align:bottom;text-align:center"><div style="height:360px;position:relative">'
                       f'<div id="{id}_{k}" style="position:absolute;left:{w // 2 - 70}px;bottom:0;width:140px;height:{int(360 * h)}px;border-radius:22px;'
                       f'background:{"var(--cor)" if cor == "destaque" else "rgba(255,255,255,.7)"};transform-origin:50% 100%"></div></div>'
                       f'<div style="font-size:34px;font-weight:700;color:#fff;margin-top:18px;line-height:1.15">{r}</div></div>' for k, (r, h, cor) in enumerate(c['itens']))
        p.clip(id, a, b, f'<div class="vidro" style="display:inline-block;padding:40px 40px">{cols}</div>', centro)
        p.entra(f'#{id} .in', a, 0.9, 40, 12)
        for k in range(n): p.js.append(f"tl.fromTo('#{id}_{k}',{{scaleY:0}},{{scaleY:1,duration:1.2,ease:'power2.out'}},{c['t'] + k * 0.5:.2f});")
    elif tipo == 'numero':
        p.clip(id, a, b, f'<div class="vidro" style="display:inline-block;padding:30px 70px;color:#fff"><div class="rot">{c.get("rotulo", "")}</div>'
               f'<div style="height:150px;overflow:hidden;margin-top:6px"><div id="{id}_n" style="font-size:140px;font-weight:700;line-height:150px">'
               f'<div>{c["antes"]}</div><div style="color:var(--cor)">{c["depois"]}</div></div></div></div>', centro)
        p.entra(f'#{id} .in', a, 0.9, 30, 12)
        p.js.append(f"tl.fromTo('#{id}_n',{{y:0}},{{y:-150,duration:0.8,ease:'power3.inOut'}},{c['t'] - 0.4:.2f});")
    elif tipo == 'medidor':
        p.clip(id, a, b, f'<div class="vidro" style="width:760px;padding:34px 44px;color:#fff"><div style="font-size:52px;font-weight:700">{c["rotulo"]}</div>'
               f'<div style="margin-top:22px;height:34px;border-radius:17px;background:rgba(255,255,255,.22);overflow:hidden"><div id="{id}_b" style="height:34px;border-radius:17px;background:var(--cor);transform-origin:0 50%"></div></div></div>',
               f'left:160px;top:{y}px;z-index:30')
        p.entra(f'#{id} .in', a, 0.9, 30, 12)
        p.js.append(f"tl.fromTo('#{id}_b',{{scaleX:{c.get('de_pct', 0.18)}}},{{scaleX:1,duration:1.4,ease:'power2.out'}},{c['t'] - 1.2:.2f});")
    elif tipo == 'html':
        d = c['_pasta']
        p.clip(id, a, b, open(f'{d}/{c["arquivo"]}').read(), f'left:0;top:0;width:1080px;height:1920px;z-index:{c.get("z", 25)}')
        p.js.append(f"tl.set('#{id} .in',{{opacity:1}},{a:.2f});")
        if c.get('js'): p.js.append(open(f'{d}/{c["js"]}').read())
    elif tipo == 'check':
        p.check(id, a, b, c.get('x', 470), y, c.get('tam', 140), c.get('t')); return
    else:
        sys.exit(f'cena {i}: tipo "{tipo}" nao existe')
    if b < p.dur - 0.1: p.sai(f'#{id} .in', b)

# ---------- etapas ----------
def ler(cfg_path):
    c = json.load(open(cfg_path)); d = os.path.dirname(os.path.abspath(cfg_path))
    if c.get('modelo') not in (3, 5, 6): sys.exit('modelo tem que ser 3, 5 ou 6 (1 e 2 vao pelo reels.sh)')
    return c, d, f'{d}/edit'

def preparar(c, d, e):
    os.makedirs(e, exist_ok=True); ins, fl = [], []
    for i, (f, a, b) in enumerate(c['fala']):
        ins += ['-i', ex(f)]
        fl.append(f"[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p[v{i}];"
                  f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000[a{i}]")
    n = len(c['fala'])
    fl.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]')
    ff(*ins, '-filter_complex', ';'.join(fl), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast',
       '-c:a', 'aac', '-b:a', '192k', f'{e}/juntado.mp4')
    # limiar do portao (fala - 20 dB): o automatico do corte_seco (~-52 dB) deixava 10 a 20 respiros no Bruno (19/12/2026)
    th = subprocess.run([UV, 'run', '--directory', SK, 'python', '-c', "import sys; sys.path.insert(0,'helpers'); import corte_por_onda as o; "
                         f"print(round(o.threshold(o.envelope('{e}/juntado.mp4', None)), 1))"], capture_output=True, text=True, check=True).stdout.split()[-1]
    subprocess.run([UV, 'run', '--directory', SK, 'python', 'helpers/corte_seco.py', f'{e}/juntado.mp4', '--pausa-max', '0.15',
                    '--limiar', th, '--saida', f'{e}/fala.mp4'], check=True)  # corte seco ja entrega -14 LUFS
    fundo_vidro(e)
    ff('-i', f'{e}/fala.mp4', '-vn', '-c:a', 'pcm_s16le', f'{e}/voz.wav')
    subprocess.run([UV, 'run', '--directory', SK, 'python', 'helpers/transcribe.py', f'{e}/fala.mp4', '--edit-dir', e, '--force'], check=True)
    w = json.load(open(f'{e}/transcripts/fala.json'))['words']
    open(f'{e}/palavras.txt', 'w').write('\n'.join(f"{x['start']:.2f} {x['text'].strip()}" for x in w))
    print(f'pronto: {e}/palavras.txt ({w[-1]["end"]:.1f} s). Escreva as cenas no config com esses tempos.')

def fundo_vidro(e):
    """Fundo atras dos cartoes: vidro escuro so com as cores do video, sem a silhueta da pessoa
    (18/12/2026: "o Tiago desfocado no fundo duplica a pessoa e polui a tela")."""
    ff('-i', f'{e}/fala.mp4', '-vf', 'scale=27:48,gblur=sigma=1.5,scale=1080:1920:flags=bicubic,eq=brightness=-0.28:saturation=0.75',
       '-an', '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', f'{e}/fala_blur.mp4')

def caixas(e):
    """Rosto do fala.mp4 a cada 0,5 s (rosto_medio.py no python do editor-video), guardado em edit/rosto.json."""
    f = f'{e}/rosto.json'
    if not os.path.exists(f):
        r = subprocess.run([f'{SK}/.venv/bin/python3', f'{AQUI}/rosto_medio.py', f'{e}/fala.mp4'], capture_output=True, text=True, check=True)
        open(f, 'w').write(r.stdout)
    cx = json.load(open(f))['caixas']
    if len(cx) < 3: sys.exit('rosto nao achado no fala.mp4: confira o bruto')
    return cx

def mediana(v): v = sorted(v); return v[len(v) // 2]

def repete_legenda(c, w):
    """Cartao nunca escreve o que a legenda ja mostra (uma camada de fala so; 18/12/2026, "A responsabilidade e sua")."""
    import re, unicodedata
    n = lambda s: [t for t in re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()).split() if t]
    ruins = []
    for cn in c.get('cenas', []):
        textos = [cn.get('texto', '')] + [i[1] for i in cn.get('itens', []) if isinstance(i, list) and isinstance(i[1], str)]
        fala = n(' '.join(x['text'] for x in w if cn['de'] - 1.5 <= x['start'] <= cn['ate'] + 1.5))
        for t in filter(None, textos):
            k = n(t.replace('*', ''))
            if k and any(fala[j:j + len(k)] == k for j in range(len(fala))): ruins.append(f'"{t}" ({cn["de"]}-{cn["ate"]} s)')
    if ruins: sys.exit('cartao repete a legenda, troque por algo que a fala NAO diz: ' + '; '.join(ruins))

def montar(c, d, e):
    if not os.path.exists(f'{d}/roteiro_criativo.md'): sys.exit('falta o roteiro_criativo.md (roteiro antes de editar)')
    w = json.load(open(f'{e}/transcripts/fala.json'))['words']
    repete_legenda(c, w)
    T = round(w[-1]['end'] + c.get('fim', 0.6), 2); m = c['modelo']; p = Peca(T)
    midias = ['voz.wav']
    if m == 6:
        p.html.append(f'<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;background:{c.get("fundo", "#F4EFE8")}"></div>')
        for i, (f, a, b, ss) in enumerate(c.get('banco', [])):
            nome = f'b{i}.mp4'; midias.append(nome); a0 = max(0, a - 0.45)
            ff('-ss', str(ss), '-i', ex(f), '-t', f'{b - a0 + 0.3:.2f}', '-vf', 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30',
               '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', f'{e}/{nome}')
            p.video(f'b{i}', nome, a0, b, lane=i % 2, z=i)
            if i: p.js.append(f"tl.fromTo('#b{i}',{{opacity:0}},{{opacity:1,duration:0.45,ease:'sine.inOut'}},{a0:.2f});")
            p.zoom(f'#b{i}', a0, b)
        if c.get('banco'): p.html.append('<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;background:linear-gradient(180deg,rgba(0,0,0,.18),rgba(0,0,0,.25) 55%,rgba(0,0,0,.5));z-index:8"></div>')
        p.audio('voz', 'voz.wav', 0, w[-1]['end'] + 0.3)
    else:
        midias += ['fala.mp4', 'fala_blur.mp4']
        if m == 3:   # metade de baixo: recorte que acompanha o rosto (seguir_rosto.py, regra de 18/12/2026)
            caixas(e); midias.append('fala_rosto.mp4')
            subprocess.run([f'{SK}/.venv/bin/python3', f'{AQUI}/seguir_rosto.py', f'{e}/fala.mp4', f'{e}/rosto.json', f'{e}/fala_rosto.mp4',
                            str(c.get('rosto_largura', 0.45)), str(c.get('zoom_max', 2.4))], check=True)
            p.video('fundo', 'fala_blur.mp4', 0, T, style='height:960px;object-position:50% 20%')
            p.video('pessoa', 'fala_rosto.mp4', 0, T, style='top:960px;height:960px', lane=1, z=1)
            p.audio('voz', 'voz.wav', 0, T)
        else:
            p.video('pessoa', 'fala.mp4', 0, T, som=True)
            for i, (a, b, modo) in enumerate(c.get('layout', [])):
                p.video(f'fd{i}', 'fala_blur.mp4', a, b, mstart=a, lane=1, z=1)
                p.js.append(f"tl.fromTo('#fd{i}',{{opacity:0}},{{opacity:1,duration:0.5,ease:'sine.inOut'}},{a:.2f});")
                if modo == 'dividida':
                    p.video(f'bx{i}', 'fala.mp4', a, b, mstart=a, style='top:960px;height:960px', lane=3, z=20)
                    p.js.append(f"tl.fromTo('#bx{i}',{{opacity:0,y:120}},{{opacity:1,y:0,duration:0.8,ease:'power3.inOut'}},{a:.2f});")
                    p.js.append(f"tl.fromTo('#info',{{scale:1,y:0}},{{scale:0.6,y:-60,duration:0.8,ease:'power3.inOut'}},{a:.2f});")
                    p.js.append(f"tl.to('#info',{{scale:1,y:0,duration:0.6,ease:'power3.inOut'}},{b:.2f});")
    if m == 5: p.html.append('<div id="info" style="position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:10;transform-origin:50% 0">')
    for i, cn in enumerate(c.get('cenas', [])): cena(p, i, dict(cn, _pasta=d))
    if m == 5: p.html.append('</div>')
    if m != 6:   # trecho mudo de imersao/depoimento em tela cheia, acima das cenas e abaixo da legenda (19/12/2026, Bruno: "em todos os videos coloca um pedacinho")
        for i, (f, a, b, ss) in enumerate(c.get('banco', [])):
            nome = f'b{i}.mp4'; midias.append(nome)
            ff('-ss', str(ss), '-i', ex(f), '-t', f'{b - a + 0.1:.2f}', '-vf', 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30',
               '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', f'{e}/{nome}')
            p.video(f'b{i}', nome, a, b, lane=9 + i, z=45)
            p.js.append(f"tl.fromTo('#b{i}',{{opacity:0}},{{opacity:1,duration:0.25,ease:'sine.inOut'}},{a:.2f});")
            p.js.append(f"tl.to('#b{i}',{{opacity:0,duration:0.25,ease:'sine.inOut'}},{b - 0.25:.2f});")
            p.zoom(f'#b{i}', a, b)
    fr = frases(w)
    for velho, novo in c.get('trocas', []): fr = [(a, b, t.replace(velho, novo)) for a, b, t in fr]
    fr[-1] = (fr[-1][0], T - 0.05, fr[-1][2])
    ly = c.get('legenda_y')
    if ly is None and m == 5:   # legenda fora do rosto: abaixo do queixo mais baixo do video (18/12/2026, "legenda quase na boca")
        q = sorted(x[2] + x[4] for x in caixas(e)); ly = min(1420, max(1150, q[int(len(q) * 0.95)] + 150))  # 1420: a pilula termina antes de y 1530, fim da zona segura do portao (18/12)
    p.legendas(fr, ly or {3: 920, 5: 1150, 6: 1250}[m])
    if c.get('legenda_fundo'):  # parede clara some com o vidro branco: fundo escuro da marca (18/12/2026, Brix)
        p.html = [h.replace('<div class="in vidro">', f'<div class="in vidro" style="background:{c["legenda_fundo"]}">') for h in p.html]
    pj = f'{d}/proj'; os.makedirs(f'{pj}/assets', exist_ok=True)
    for f in midias: shutil.copy(f'{e}/{f}', f'{pj}/assets/{f}')
    json.dump({'name': c['nome'], 'private': True, 'type': 'module'}, open(f'{pj}/package.json', 'w'))
    json.dump({'paths': {'assets': 'assets'}, 'media': {'autoProxy': True}}, open(f'{pj}/hyperframes.json', 'w'))
    open(f'{pj}/index.html', 'w').write(f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>:root{{--cor:{c.get('cor', '#FD6301')}}}{CSS}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{T:.2f}" data-width="1080" data-height="1920">
{chr(10).join(p.html)}
</div><script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(p.js)}
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>""")
    r = subprocess.run(['npx', '--yes', HF, 'check'], cwd=pj, capture_output=True, text=True)
    erros = [l for l in (r.stdout + r.stderr).splitlines() if '✗' in l or 'error(s)' in l]
    print('\n'.join(erros) or 'check sem saida'); print(f'projeto: {pj} ({T:.1f} s)')

def render(c, d, e):
    pj = f'{d}/proj'; bruto = f'{e}/render.mp4'; fim = f'{d}/{c["nome"]}.mp4'
    # --sdr: video de celular em HDR derruba o vidro (backdrop-filter) no render HDR (18/12/2026)
    subprocess.run(['npx', '--yes', HF, 'render', '-o', bruto, '--quiet', '--sdr'], cwd=pj, check=True)
    ff('-i', bruto, '-c:v', 'copy', '-af', 'aresample=192000,alimiter=limit=0.75:attack=1:release=60:level=disabled,aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=9',
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', fim)
    ff('-ss', str(c.get('capa_t', 1.5)), '-i', fim, '-frames:v', '1', '-q:v', '2', f'{d}/{c["nome"]}-capa.jpg')
    ff('-i', fim, '-vf', 'fps=1,scale=135:-2,tile=8x8', '-frames:v', '1', f'{d}/folha.jpg')
    print(f'final: {fim}\nconferir: folha.jpg (nada sobre olhos e boca) e o volume')

if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[2] not in ('preparar', 'montar', 'render'): sys.exit(__doc__)
    globals()[sys.argv[2]](*ler(sys.argv[1]))
