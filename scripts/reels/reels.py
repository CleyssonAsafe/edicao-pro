"""Monta o reels no molde v7 (aprovado em 16/12/2026) a partir do config do video e renderiza.
Molde: gancho (frase mais forte) + headline de contexto em 3 pesos, legenda curta com a palavra falada na cor de
destaque (acima da cabeca quando cabe), frases grandes, corte seco com zoom alternando 1,0/1,45 em cada emenda,
3D de estudio em tela dividida (3D em cima, pessoa embaixo), video de banco em tela cheia com a voz continuando,
sons do curso (plano_sfx), cor da ficha, trilha 23 dB abaixo.

Todo tempo e uma ANCORA: numero (segundos do corte) ou palavra da fala ("apagador", {"palavra": "operacional",
"n": 2, "desloca": -0.2}). Palavra procura depois do gancho. Refez o corte? Nada a remapear.

Uso: python3 reels.py <config.json> [--so-build]      (exemplo comentado: referencias/reels-v7.md)"""
import html, json, os, re, shutil, subprocess, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(AQUI); SKILL = os.path.dirname(EP)
SK = os.environ.get('EDITOR_VIDEO', os.path.expanduser('~/.claude/skills/editor-video'))
FICHAS = os.environ.get('FICHAS', os.path.expanduser('~/.claude/fichas-clientes/edicao'))
UV = os.environ.get('UV', 'uv')
sys.path.insert(0, EP)
import cenas3d_estudio as C3  # noqa: E402
import quadro_branco as QB  # noqa: E402

cfg_path = os.path.abspath(sys.argv[1]); D = os.path.dirname(cfg_path); C = json.load(open(cfg_path))
SO_BUILD = '--so-build' in sys.argv or os.environ.get('SO_BUILD')
P, E = f'{D}/proj', f'{D}/edit'
F = json.load(open(f'{FICHAS}/{C["cliente"]}.json'))
DEST = F.get('cores', {}).get('destaque', '#FD6301')
# legenda 'vidro' (Cleysson 16/12/2026: "legendas muito zoadas... sem textos, so as animacoes e a legenda padrao embaixo, sem karaoke, fundo vitrificado com blur")
VIDRO = C.get('legenda', F.get('legenda')) == 'vidro'

def sh(*c, cwd=None):
    r = subprocess.run(list(c), capture_output=True, text=True, cwd=cwd); return r.stdout + r.stderr

def achar(nome, *pastas):
    for p in pastas:
        f = os.path.join(p, nome)
        if os.path.exists(f): return f
    sys.exit(f'nao achei {nome} em {pastas}')

# ---------------------------------------------------------------- palavras e ancoras
W = json.load(open(f'{E}/palavras_onda.json'))
segs = json.load(open(f'{E}/cut_timeline.json'))['segments']
L = segs[0]['out_end'] if C.get('gancho', True) else 0.0     # fim do gancho
sa = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower())

def ancora(a, depois=None):
    if isinstance(a, (int, float)): return float(a)
    if isinstance(a, str): a = {'palavra': a}
    d0 = L if depois is None else depois
    if 'depois' in a: d0 = ancora(a['depois'])
    alvo, n = sa(a['palavra']), a.get('n', 1)
    for w in W['palavras']:
        if w['start'] >= d0 - 1e-3 and sa(w['text']).startswith(alvo):
            n -= 1
            if n == 0: return round(w['start'] + a.get('desloca', 0), 3)
    sys.exit(f'ancora: palavra "{a["palavra"]}" nao achada depois de {d0:.2f} s')

# fala corrigida a mao (Whisper errou): troca as palavras da janela, tempos repartidos; grava de volta (idempotente)
for tf in C.get('trocar_fala', []):
    a, b = ancora(tf['de'], 0), ancora(tf['ate'], 0)
    ws = W['palavras']; dentro = [w for w in ws if a <= w['start'] < b]
    if dentro:
        novas = tf['texto'].split(); t0, t1 = dentro[0]['start'], dentro[-1]['end']; passo = (t1 - t0) / len(novas)
        rep = [{**dentro[0], 'text': x, 'start': round(t0 + k * passo, 3), 'end': round(t0 + (k + 1) * passo - 0.02, 3)} for k, x in enumerate(novas)]
        ws = [w for w in ws if w['start'] < a] + rep + [w for w in ws if w['start'] >= b]
        for i, w in enumerate(ws): w['i'] = i
        W['palavras'] = ws
json.dump(W, open(f'{E}/palavras_onda.json', 'w'), ensure_ascii=False, indent=1)
WS = W['palavras']
d = json.load(open(f'{P}/projeto.json'))
for w in WS:
    for a, b in d.get('correcoes', {}).items(): w['text'] = w['text'].replace(a, b)

for b_ in d.get('blocos', []): b_.pop('zooms', None)   # zoom do corte velho caia fora do bloco novo e o build recusava (17/12); o reels.py poe de novo
json.dump(d, open(f'{P}/projeto.json', 'w'), ensure_ascii=False, indent=1)
dur = float(re.search(r'· ([0-9.]+) s ·', sh('python3', 'build.py', 'completo', cwd=P)).group(1))
os.makedirs(f'{P}/assets/fontes', exist_ok=True); os.makedirs(f'{P}/compositions/cenas', exist_ok=True)
FONTES_CFG = {'p': 'Poppins-Bold.ttf', 'B': 'Poppins-Black.ttf', 's': 'SnellRoundhand-Bold.ttf', **C.get('fontes', {})}
for f in set(FONTES_CFG.values()) | {'Poppins-Black.ttf', 'Poppins-Bold.ttf'}:
    shutil.copy(achar(f, f'{FICHAS}/fontes', f'{SKILL}/fontes'), f'{P}/assets/fontes/{f}')

# zoom alternando a cada emenda (corte seco; o pulo some porque o quadro muda de tamanho)
cortes = [s['out_end'] for s in segs[:-1]]
Z0, Z1 = C.get('zooms', [1.0, 1.45])   # bruto mal enquadrado (rosto pequeno no canto): [1.45, 1.8]
ZOOMS = [(0, Z0)] + [(t, (Z1, Z0)[k % 2]) for k, t in enumerate(cortes)] if C.get('zoom_emendas', True) else [(0, Z0)]
if VIDRO and 'zoom_trechos' not in C: ZOOMS = [(0, Z0)] + [(t, Z0) for t in cortes]   # vidro: sem pulo de zoom na emenda, a camera so anda devagar (16/12)
if C.get('zoom_trechos'): ZOOMS = [(0 if i == 0 else cortes[i - 1], z) for i, z in enumerate(C['zoom_trechos'])]   # um zoom por trecho (tela legivel, rosto na borda)
zoom_em = lambda t: [z for x, z in ZOOMS if x <= t + 1e-6][-1]

# topo da cabeca no quadro com zoom: o curso poe o centro do rosto em 42% da altura (build.py place) e corta a borda
TOPO = json.load(open(f'{E}/topo_cabeca.json')) if os.path.exists(f'{E}/topo_cabeca.json') else []
def topo(a, b):
    v = []
    for x, tp, cy in TOPO:
        if a - 0.1 <= x <= b + 0.1:
            if tp is None: return None
            z = zoom_em(x); y0 = min(0, max(1920 - 1920 * z, 0.42 * 1920 - z * cy))
            v.append(y0 + z * tp)
    return min(v) if v else None

FONTES = ''.join(f'@font-face{{font-family:F{k};src:url("assets/fontes/{f}") format("truetype");font-display:block}}\n' for k, f in FONTES_CFG.items())
TIPO = '''.l{opacity:0;color:#fff;text-shadow:0 2px 16px rgba(0,0,0,.5);white-space:nowrap}
.p{font-family:Fp;font-size:40px;line-height:1.15;margin:4px 0}
.B{font-family:FB;font-size:104px;line-height:.98;letter-spacing:-.01em}
.s{font-family:Fs;font-size:92px;line-height:1.05;margin:2px 0 0}'''
ANIM = '''function entra(el,t){if(el.classList.contains("s")){tl.fromTo(el,{opacity:1,clipPath:"inset(0% 100% 0% 0%)"},{opacity:1,clipPath:"inset(0% 0% 0% 0%)",duration:0.45,ease:"power1.out"},t);}
else if(el.classList.contains("B")){tl.fromTo(el,{opacity:0,scale:1.12},{opacity:1,scale:1,duration:0.4,ease:"power3.out"},t);}
else{tl.fromTo(el,{opacity:0,y:14},{opacity:1,y:0,duration:0.35,ease:"power2.out"},t);}}'''

def cena(cid, dur_, corpo, css, js):
    return f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"/><title>{cid}</title></head><body>
<template id="{cid}-template"><style>{FONTES}
#root{{position:absolute;inset:0}}
{css}</style>
<div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-duration="{dur_:.2f}">{corpo}</div>
<script>(function(){{const tl=gsap.timeline({{paused:true}});const dur={dur_:.2f};
{js}
window.__timelines["{cid}"]=tl;}})();</script></template></body></html>'''

from PIL import ImageFont  # noqa: E402
TAM, LARG = {'p': 40, 'B': 104, 's': 92}, 720   # LARG: zona segura do Reels (x 160 a 920) com folga
def caber(k, t):   # linha longa encolhe a letra ate caber numa linha so, dentro da zona segura
    w = ImageFont.truetype(f'{P}/assets/fontes/{FONTES_CFG[k]}', TAM[k]).getlength(t)
    lg = LARG - 60 if k == 's' else LARG   # a Snell tem floreio fora da caixa que o PIL mede
    return '' if w <= lg else f' style="font-size:{TAM[k] * lg / w:.0f}px"'
linhas = lambda ls: ''.join(f'<div class="l {k}"{caber(k, t)}>{html.escape(t)}</div>' for k, t, *_ in ls)
assert caber('B', 'X') == '' and 'font-size' in caber('s', 'a responsabilidade é sua e de mais ninguém')
SEG = 270; cenas = []; EV = []

# 1. headline de contexto na abertura (por cima do gancho)
hd = ancora(C['head_ate']) if 'head_ate' in C else min(L + 1.6, segs[1]['out_end'] if len(segs) > 1 else 4.0)   # headline: gancho + 1,6 s
hd = min([hd] + [ancora(q['de']) - 0.15 for q in C.get('cenas3d', []) + C.get('broll', []) + C.get('quadros_brancos', [])])   # headline sai antes do 1o 3D, banco ou quadro
open(f'{P}/compositions/cenas/m_head.html', 'w').write(cena('m_head', hd,
    f'<div id="veu"></div><div id="box">{linhas(C["headline"])}</div>',
    f'#veu{{position:absolute;left:0;right:0;top:{C.get("head_top", 1000) - 260}px;height:720px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.42) 35%,rgba(0,0,0,.18) 70%,rgba(0,0,0,0));opacity:0}}\n'
    f'#box{{position:absolute;left:60px;right:60px;top:{C.get("head_top", 1000)}px;text-align:center}}\n' + TIPO,
    ANIM + '\ntl.to("#veu",{opacity:1,duration:0.4},0);let t=0.1;document.querySelectorAll("#box .l").forEach(el=>{entra(el,t);t+=el.classList.contains("s")?0.8:0.4;});\ntl.to(["#box","#veu"],{opacity:0,duration:0.35},dur-0.35);'))
if not VIDRO: cenas.append({'arquivo': 'compositions/cenas/m_head.html', 'de': 0, 'ate': round(hd, 2), 'nome': 'Headline de contexto'})
# gancho = trecho adiantado: em preto e branco com faixa "MAIS PRA FRENTE", e no fim um flash com som de volta
# pro comeco (17/12/2026, Cleysson: "precisa ter algum inicio meio diferente para poder entender que e um trecho adiantado")
if C.get('gancho', True) and L > 0.5:
    open(f'{P}/compositions/cenas/m_gancho.html', 'w').write(cena('m_gancho', L + 0.4,
        '<div id="pb"></div><div id="tag">▶▶ MAIS PRA FRENTE</div><div id="fl"></div>',
        '#pb{position:absolute;inset:0;backdrop-filter:grayscale(1) contrast(1.08);-webkit-backdrop-filter:grayscale(1) contrast(1.08)}\n'
        '#tag{position:absolute;left:0;right:0;top:250px;margin:auto;width:max-content;padding:10px 22px;border-radius:10px;'
        'background:rgba(0,0,0,.55);color:#fff;font-family:Fp;font-size:34px;font-weight:700;line-height:1;letter-spacing:3px;opacity:0}\n'
        '#fl{position:absolute;inset:0;background:#fff;opacity:0}',
        f'tl.to("#tag",{{opacity:1,duration:0.25}},0.05);tl.set(["#pb","#tag"],{{opacity:0}},{L:.2f});'
        f'tl.to("#fl",{{opacity:0.85,duration:0.08}},{L - 0.08:.2f});tl.to("#fl",{{opacity:0,duration:0.3}},{L:.2f});'))
    cenas.append({'arquivo': 'compositions/cenas/m_gancho.html', 'de': 0, 'ate': round(L + 0.4, 2), 'nome': 'Gancho adiantado'})
    EV.append({'t': round(max(0, L - 0.15), 2), 'tipo': 'whoosh', 'nota': 'volta pro comeco'})

t_ = 0.1
for k_, *_ in ([] if VIDRO else C['headline']):
    EV.append({'t': round(t_ + (0.38 if k_ == 'B' else 0.3), 2), 'tipo': {'B': 'impacto', 's': 'whoosh'}.get(k_, 'pop'), 'nota': 'headline'})
    t_ += 0.8 if k_ == 's' else 0.4

# 2. frases grandes: cada linha entra na sua palavra; acima da cabeca quando cabe, senao no peito
janelas = []; pbfim = []
INICIOS = [ancora(q['de']) for q in C.get('cenas3d', []) + C.get('broll', [])]
for k, g in enumerate([] if VIDRO else C.get('grandes', [])):
    ts_abs = []; ant = None
    for _, _, pal in g['linhas']:
        ant = ancora(pal, ant); ts_abs.append(ant)
    iu = next(i for i, w in enumerate(WS) if abs(w['start'] - ts_abs[-1]) < 1e-3)
    prox = WS[iu + 1]['start'] if iu + 1 < len(WS) else dur
    de = ts_abs[0] - 0.05; ate = min([dur, prox + 0.7] + [x - 0.1 for x in INICIOS if x > de + 1])   # sai antes do 3D ou banco seguinte
    janelas.append((de, ate)); pbfim.append((de, prox - 0.02) if g.get('pb') else None)
    ts = [max(0, min(t - de - 0.05, ate - de - 0.75)) for t in ts_abs]
    for (k2, *_), t0 in zip(g['linhas'], ts):
        EV.append({'t': round(de + t0 + (0.38 if k2 == 'B' else 0.3), 2), 'tipo': {'B': 'impacto', 's': 'whoosh'}.get(k2, 'pop'), 'nota': f'frase {k + 1}'})
    Halt = sum({'p': 66, 'B': 102, 's': 111}[k2] for k2, *_ in g['linhas']); tp = topo(de, ate)
    if tp and de >= hd and (tp - 30 - SEG) / Halt >= 0.8:
        esc = min(1.0, (tp - 30 - SEG) / Halt); pos = f'top:auto;bottom:{1920 - (tp - 30)}px;transform:scale({esc:.2f});transform-origin:50% 100%'
    else: pos = 'top:1100px'
    cid = f'm_g{k}'
    open(f'{P}/compositions/cenas/{cid}.html', 'w').write(cena(cid, ate - de, f'<div id="box">{linhas(g["linhas"])}</div>',
        '#box{position:absolute;left:50px;right:50px;' + pos + ';text-align:center}\n' + TIPO + '\n.p{font-size:50px}\n.s{font-size:104px}',
        ANIM + f'\nconst ts={json.dumps(ts)};document.querySelectorAll("#box .l").forEach((el,i)=>entra(el,ts[i]));' + ('' if ate >= dur - 0.05 else '\ntl.to("#box",{opacity:0,duration:0.2},dur-0.2);')))
    cenas.append({'arquivo': f'compositions/cenas/{cid}.html', 'de': round(de, 2), 'ate': round(ate, 2), 'nome': f'Frase grande {k + 1}'})

# 3. 3D de estudio em tela dividida (o 3D em cima, a pessoa na moldura de baixo); legenda some no trecho
moldura = []
lista3d = []
for k, q in enumerate(C.get('cenas3d', [])):
    a, b = ancora(q['de']), ancora(q['ate'])
    if b - a < 3: sys.exit(f'cena 3D {k + 1}: so {b - a:.1f} s (minimo 3)')
    for chave in ('barras', 'degraus'):   # cena nunca abre vazia esperando a palavra: o 1o item entra ja
        if q.get(chave): q[chave][0]['em'] = 0.3
    if q.get('a'): q['a']['em'] = 0.3
    for it in (q.get('barras') or []) + (q.get('degraus') or []) + [q[x] for x in ('b',) if q.get(x)]:
        if isinstance(it.get('em'), str) and ancora({'palavra': it['em'], 'depois': a}) > b - 1.5:
            sys.exit(f'cena 3D {k + 1}: "{it.get("rotulo")}" entra em "{it["em"]}", no fim da cena: estique o "ate" ou mude a palavra')
    cid = q.get('id', f's3d_{k}_{q["tipo"]}')
    C3.escrever(P, cid, q['tipo'], b - a, {x: v for x, v in q.items() if x not in ('id', 'tipo', 'de', 'ate')}, DEST)
    moldura.append((a, b)); lista3d.append((cid, a, b))
    cenas.append({'arquivo': f'compositions/cenas/{cid}.html', 'de': round(a, 2), 'ate': round(b, 2), 'nome': f'3D {q["tipo"]}', 'esconde_legenda': True})
    EV.append({'t': round(a + 0.8, 2), 'tipo': 'whoosh', 'nota': '3D entra'})
# 3b. quadro branco escrito a mao em tela dividida (17/12/2026), mesmo encaixe do 3D: quadro em cima, pessoa embaixo
for k, q in enumerate(C.get('quadros_brancos', [])):
    a, b = ancora(q['de']), ancora(q['ate'])
    if b - a < 3: sys.exit(f'quadro branco {k + 1}: so {b - a:.1f} s (minimo 3)')
    if any(x < b and a < y for x, y in moldura): sys.exit(f'quadro branco {k + 1} cai dentro de um 3D')
    pgs = json.loads(json.dumps(q['paginas'])); ult = a
    for pg in pgs:   # palavra vira segundo da cena; palavra que nao esta na fala para tudo
        for it in [pg] + pg.get('itens', []):
            if isinstance(it.get('em'), str):
                t = ult = ancora({'palavra': it['em'], 'depois': ult})   # cada palavra depois da anterior
                if not a <= t < b - 0.8: sys.exit(f'quadro branco {k + 1}: "{it.get("texto", it.get("titulo"))}" em "{it["em"]}" fora da cena ({t:.1f} s)')
                it['em'] = round(t - a, 2)
    cid = q.get('id', f'qb_{k}')
    QB.escrever(P, cid, b - a, {'paginas': pgs}, DEST)
    moldura.append((a, b)); lista3d.append((cid, a, b))
    cenas.append({'arquivo': f'compositions/cenas/{cid}.html', 'de': round(a, 2), 'ate': round(b, 2), 'nome': 'Quadro branco', 'esconde_legenda': True})
    EV.append({'t': round(a + 0.8, 2), 'tipo': 'whoosh', 'nota': 'quadro entra'})
json.dump([dict(id=c, de=a, ate=b) for c, a, b in lista3d], open(f'{E}/cenas3d_tempos.json', 'w'))

# 4. legenda curta (ate 3 palavras), palavra falada na cor de destaque, fora das frases grandes, do 3D e da headline
janelas += [w for a_, b_ in moldura for w in ((a_ - 0.6, a_ + 1.0), (b_ - 0.6, b_ + 1.0))] if VIDRO else moldura   # vidro: a janela abrindo ou fechando passa por cima da legenda, ela some nesses 0,6 s
BR = [(ancora(q['de']), ancora(q['ate']) if 'ate' in q else ancora(q['de']) + q.get('dur', 2.5)) for q in C.get('broll', [])]   # no banco a cabeca do cliente some: legenda fica embaixo
if C.get('gancho', True) and not VIDRO: janelas.append((L, hd))   # depois do gancho a headline ja escreve a fala
livre = lambda t: not any(a - 0.01 <= t < b for a, b in janelas)
grupos = []; g = []
for j, w in enumerate(WS):
    if not livre(w['start']):
        if g: grupos.append(g); g = []
        continue
    if g and (g[-1]['start'] < L - 0.2 <= w['start'] or sum(len(x['text']) + 1 for x in g) + len(w['text']) > (22 if VIDRO else 20)): grupos.append(g); g = []   # frase nunca atravessa o fim do gancho   # linha longa encosta nos botoes do Instagram (portao 16/12)
    g.append(w); prox = WS[j + 1]['start'] if j + 1 < len(WS) else None
    if len(g) >= (5 if VIDRO else 3) or re.search(r'[.,?!]$', w['text']) or (prox and prox - w['end'] > 0.35): grupos.append(g); g = []
if g: grupos.append(g)
corpo = ''; js = ''; acima = 0; ini = [g[0]['start'] - 0.03 for g in grupos]
for n, g in enumerate(grupos):
    fim = min(ini[n + 1] if n + 1 < len(grupos) else dur, g[-1]['end'] + 0.5)
    for a, b in janelas:
        if ini[n] < a < fim: fim = a
    tp = None if VIDRO or any(x < fim and ini[n] < y for x, y in BR) else topo(ini[n], fim); st = ''
    if tp and ini[n] >= hd and tp - 30 - 140 >= SEG: st = f' style="top:auto;bottom:{1920 - (tp - 30)}px"'; acima += 1
    if VIDRO and any(a_ <= ini[n] < b_ for a_, b_ in moldura): st = ' style="top:1030px;bottom:auto"'   # tela dividida: legenda no topo da janela, a cabeca inteira embaixo dela (16/12/2026)
    corpo += f'<div class="g" id="g{n}"{st}>' + ('<b>' if VIDRO else '') + ' '.join(f'<span id="w{w["i"]}">{html.escape(w["text"].rstrip(".,"))}</span>' for w in g) + ('</b>' if VIDRO else '') + '</div>'
    js += f'tl.set("#g{n}",{{opacity:1}},{g[0]["start"] - 0.03:.2f});tl.set("#g{n}",{{opacity:0}},{fim:.2f});\n'
    for a, w in enumerate([] if VIDRO else g):
        fimw = g[a + 1]['start'] if a + 1 < len(g) else fim
        js += f'tl.set("#w{w["i"]}",{{color:"{DEST}"}},{w["start"] - 0.02:.2f});tl.set("#w{w["i"]}",{{color:"#fff"}},{fimw:.2f});\n'
open(f'{P}/compositions/cenas/m_leg.html', 'w').write(cena('m_leg', dur, corpo,
    ('.g{position:absolute;left:90px;right:90px;bottom:430px;text-align:center;opacity:0;font-family:Fp;font-size:50px;line-height:1.2;color:#fff}\n'
     '.g b{display:inline-block;font-weight:inherit;padding:14px 30px 16px;border-radius:24px;background:rgba(12,12,16,.42);border:1px solid rgba(255,255,255,.14);'
     'backdrop-filter:blur(18px) saturate(1.2);-webkit-backdrop-filter:blur(18px) saturate(1.2);text-shadow:0 1px 3px rgba(0,0,0,.35)}' if VIDRO else
     '.g{position:absolute;left:140px;right:140px;top:1400px;text-align:center;opacity:0;font-family:Fp;font-size:58px;line-height:1.1;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.55),0 0 2px rgba(0,0,0,.4)}' + (f'\n.g{{left:0;right:0;margin:auto;width:max-content;max-width:840px;padding:10px 28px 12px;border-radius:20px;background:{C["legenda_fundo"]}}}' if C.get('legenda_fundo') else '')), js))   # legenda_fundo: pilula na cor da marca quando o fundo do video come o destaque (cabelo loiro x laranja, Brix 17/12/2026)
cenas.append({'arquivo': 'compositions/cenas/m_leg.html', 'de': 0, 'ate': round(dur, 2), 'nome': 'Legenda'})
print(f'legenda: {len(grupos)} grupos, {acima} acima da cabeca')

# 5. blocos: zoom por emenda, moldura nos trechos 3D, banco em tela cheia
bl = [{'cena': 'tela_cheia', 'de': a, 'zoom': z} for a, z in ZOOMS]
if VIDRO:   # 16/12: "tudo feito de forma bem suave e profissional": aproximacao lenta em cada trecho, sem som
    fins = [x for x, _ in ZOOMS[1:]] + [dur]
    for x, f in zip(bl, fins):
        if f - x['de'] > 1.5: x['zooms'] = [{'em': round(x['de'] + 0.05, 2), 'escala': 1.07, 'duracao': round(min(f - x['de'] - 0.1, 5.0), 2), 'ease': 'sine.inOut', 'som': False}]
for a, b in moldura:
    bl = [x for x in bl if not a <= x['de'] < b] + [dict({'cena': 'moldura', 'de': a, 'ate': b, 'fundo': 'desfocado'}, **({'acompanhar': True} if VIDRO else {})), {'cena': 'tela_cheia', 'de': b, 'zoom': zoom_em(b)}]
for q in C.get('broll', []):
    a = ancora(q['de']); b = ancora(q['ate']) if 'ate' in q else a + q.get('dur', 2.5)
    if any(x < b and a < y for x, y in moldura): sys.exit(f'banco {q["arquivo"]} cai dentro de um 3D')
    src = os.path.join(D, os.path.expanduser(q['arquivo']))   # arquivo do banco: relativo ao config (pasta banco/) ou absoluto
    if not os.path.exists(src): sys.exit(f'banco nao achado: {src}')
    dst = f'{P}/assets/{os.path.basename(src)}'
    tr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().strip(',')
    if tr in ('arib-std-b67', 'smpte2084'):   # banco HDR deixa o reel inteiro HDR e o celular pisca o brilho (16/12/2026): converte pra SDR
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p',
                        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:v', 'libx264', '-crf', '16', '-an', dst], check=True)
    else:
        shutil.copy(src, dst)
    bl = [x for x in bl if not a <= x['de'] < b] + [{'cena': 'prova', 'de': round(a, 2), 'ate': round(b, 2), 'arquivo': 'assets/' + os.path.basename(src), 'encaixe': 'cobrir'},
                                                     {'cena': 'tela_cheia', 'de': round(b, 2), 'zoom': zoom_em(b)}]
    EV.append({'t': round(a + 0.05, 2), 'tipo': 'whoosh', 'nota': 'banco entra'})
bl = sorted(bl, key=lambda x: x['de'])
for x, y in zip(bl, bl[1:]):   # bloco curto (emenda de 0,06 s) nao tem zoom: o build recusa (17/12)
    if y['de'] - x['de'] < 0.5: x.pop('zooms', None)
for x, y in zip(bl, bl[1:]):   # zoom lento nunca atravessa o bloco seguinte (16/12/2026: zoom de 5 s entrou na tela dividida e a janela mostrou o peito, sem o rosto)
    for z in x.get('zooms', []):
        z['duracao'] = round(max(0.3, min(z['duracao'], y['de'] - z['em'] - 0.05)), 2)
for a_, b_ in zip(bl, bl[1:]): a_['ate'] = a_.get('ate', b_['de'])   # o build do curso exige "ate"
d['moldura'] = {'caixa': C.get('moldura_caixa', [140, 1000, 800, 880])}
if VIDRO: d['moldura'].update(rosto=C.get('moldura_rosto', 0.30), rosto_y=C.get('moldura_rosto_y', 0.60))   # cabeca inteira e queixo acima da legenda vidro (Cleysson 16/12/2026: 'na parte de baixo nao esta a cara')
d['cenas_proprias'] = cenas; d['titulo'] = C['titulo']; d['legenda']['ligada'] = False; d['blocos'] = bl; d['animacoes'] = []
json.dump(d, open(f'{P}/projeto.json', 'w'), ensure_ascii=False, indent=2)
EV = [e for e in EV if e['t'] < dur - 0.3]; json.dump(sorted(EV, key=lambda e: e['t']), open(f'{P}/eventos.json', 'w'), ensure_ascii=False, indent=1)
b_ = sh('python3', 'build.py', 'completo', cwd=P).strip(); print(b_.splitlines()[0][:90]); b_.startswith('erro') and sys.exit('build falhou, nao renderiza a montagem velha: ' + b_[:200])
print(sh('python3', f'{os.path.dirname(os.path.abspath(__file__))}/filtro_trilha.py', E).strip())   # o build refaz a trilha do rosto: filtra antes do build final
print('\n'.join(l for l in sh(UV, 'run', '--directory', SK, 'python', f'{SK}/helpers/plano_sfx.py', '--projeto', P).splitlines() if 'sons' in l.lower())[:300])
b_ = sh('python3', 'build.py', 'completo', cwd=P).strip(); print(b_.splitlines()[0][:90]); b_.startswith('erro') and sys.exit('build falhou, nao renderiza a montagem velha: ' + b_[:200])
if SO_BUILD: sys.exit(0)

# 6. render, preto e branco nas frases marcadas, cor e trilha da ficha
r = sh('python3', 'build.py', 'hf', 'render', '--quality', 'draft' if os.environ.get('RASCUNHO') else 'delivery', '--output', 'renders/final.mp4', cwd=P)   # RASCUNHO=1: conferir e ajustar rapido; a final so depois de tudo certo
if not os.path.exists(f'{P}/renders/final.mp4'): sys.exit(r[-800:])
pb = [x for x in pbfim if x]
if pb:
    en = '+'.join(f'between(t,{a:.2f},{b:.2f})' for a, b in pb)
    sh('ffmpeg', '-v', 'error', '-y', '-i', 'renders/final.mp4', '-vf', f"hue=s=0:enable='{en}'", '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-c:a', 'copy', 'renders/final_pb.mp4', cwd=P)
    os.replace(f'{P}/renders/final_pb.mp4', f'{P}/renders/final.mp4')
trilha = C['trilha'] if os.path.isabs(os.path.expanduser(C['trilha'])) else f'{SKILL}/trilhas/{C["trilha"]}'
arg = ['--sem-fecho'] if not C.get('fecho') else []
print(sh('python3', f'{EP}/montar_final.py', 'renders/final.mp4', f'renders/{C["nome"]}.mp4', '--ficha', C['cliente'], '--titulo', C['titulo'],
         '--trilha', os.path.expanduser(trilha), '--trilha-db', str(C.get('trilha_db', 23)), *arg, cwd=P)[-200:])
