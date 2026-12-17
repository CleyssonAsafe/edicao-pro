"""Blindagem do reels (16/12/2026): confere no ARQUIVO FINAL o que o portao do curso nao confere e REPROVA.
Cada trava nasceu de um erro que passou ("criar regras que blindem desses erros e nao se repitam", Cleysson):
1. arquivo velho: render ou corte que falhou (Area de Trabalho deu "Operation timed out") e o portao conferiu o antigo.
2. palavra comida: transcreve o final e compara palavra por palavra com a fala do bruto nos trechos ("supervisor" saiu "su").
3. rosto na moldura: na tela dividida a cabeca inteira cabe na janela e o queixo fica acima da legenda.
4. legenda no rosto: fora do banco, o queixo nunca desce ate a faixa da legenda.
Uso: uv run --directory <editor-video> python blindagem.py <config.json> <final.mp4> <inicio_epoch> [--so-montar]
Sai 1 com "BLINDAGEM REPROVOU"; 0 com "BLINDAGEM OK". "fala_aceita": ["palavra"] no config aceita diferenca ja ouvida."""
import difflib, json, os, re, subprocess, sys, tempfile, unicodedata

SK = os.environ.get('EDITOR_VIDEO', os.path.expanduser('~/.claude/skills/editor-video'))
sys.path.insert(0, f'{SK}/helpers')
CAP_MOLD = 1125   # fim da legenda no topo da janela da tela dividida
CAP_TOP = 1400   # topo da faixa da legenda (vidro e discreta) em 1080x1920

cfg_path, F, inicio = os.path.abspath(sys.argv[1]), sys.argv[2], float(sys.argv[3])
so_montar = '--so-montar' in sys.argv
D = os.path.dirname(cfg_path); C = json.load(open(cfg_path)); E = f'{D}/edit'; P = f'{D}/proj'
erros = []

# 1. arquivo velho
for arq in [F] + ([] if so_montar else [f'{E}/cut.mp4']):
    if not os.path.exists(arq) or os.path.getmtime(arq) < inicio - 1:
        erros.append(f'arquivo velho (nao foi refeito nesta rodada): {arq}')


def norm(w):
    w = unicodedata.normalize('NFD', w.lower()); w = ''.join(c for c in w if unicodedata.category(c) != 'Mn')
    w = re.sub(r'[^a-z0-9]', '', w)
    return {'estou': 'to', 'esta': 'ta', 'para': 'pra', 'voce': 'ce'}.get(w, w)


# corte minimo 30 s (17/12/2026, Cleysson: "Corte minimo de 30 segundos, menos que isso pode tirar"). "duracao_minima" no config troca
if os.path.exists(F):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', F], capture_output=True, text=True).stdout.strip() or 0)
    if dur < C.get('duracao_minima', 30):
        erros.append(f'curto demais: {dur:.1f} s (minimo {C.get("duracao_minima", 30)} s)')

# 2. palavra comida
if not erros:
    bruto = os.path.expanduser(C['bruto']); stem = os.path.splitext(os.path.basename(bruto))[0]
    tr = os.path.join(D, os.path.expanduser(C.get('transcricao', f'{os.path.dirname(bruto)}/edit/transcripts/{stem}.json')))
    W = json.load(open(tr))['words']
    # o corte real (edl.json, ja com o corte pela onda): palavra so e comida perto de uma emenda (0,35 s da borda)
    esperado, borda = [], []
    for g in json.load(open(f'{E}/edl.json'))['ranges']:
        a, b = float(g['start']), float(g['end'])
        for x in W:
            if x['start'] < b - 0.02 and x['end'] > a + 0.02:
                esperado.append(norm(x['text'])); borda.append(x['start'] < a + 0.35 or x['end'] > b - 0.35)
    tmp = tempfile.mkdtemp(prefix='blind_')
    r = subprocess.run([sys.executable, f'{SK}/helpers/transcribe.py', F, '--edit-dir', tmp, '--no-prompt', '--force'],
                       capture_output=True, text=True)
    js = [f for f in os.listdir(f'{tmp}/transcripts')] if os.path.isdir(f'{tmp}/transcripts') else []
    if not js:
        erros.append('nao consegui transcrever o final: ' + r.stderr[-200:])
    else:
        Wf = json.load(open(f'{tmp}/transcripts/{js[0]}'))['words']
        saiu = [norm(x['text']) for x in Wf]
        aceita = {norm(x) for x in C.get('fala_aceita', [])}
        sm = difflib.SequenceMatcher(a=esperado, b=saiu, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal':
                continue
            perdidas = [w for w, bo in zip(esperado[i1:i2], borda[i1:i2]) if bo and len(w) >= 4 and w not in aceita
                        and not any(difflib.SequenceMatcher(a=w, b=s).ratio() >= 0.6 for s in saiu[j1:j2])]
            if perdidas:
                t = Wf[min(j1, len(Wf) - 1)]['start'] if Wf else 0
                # o Whisper no video inteiro pula palavra: ouve de novo so 4 s em volta antes de acusar
                tmp2 = tempfile.mkdtemp(prefix='blind2_'); cl = f'{tmp2}/c.mp4'
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t - 2):.2f}', '-t', '4.5', '-i', F, '-vf', 'scale=360:-2',
                                '-c:v', 'libx264', '-preset', 'ultrafast', '-c:a', 'aac', cl])
                subprocess.run([sys.executable, f'{SK}/helpers/transcribe.py', cl, '--edit-dir', tmp2, '--no-prompt', '--force'], capture_output=True)
                try: perto = [norm(x['text']) for x in json.load(open(f'{tmp2}/transcripts/c.json'))['words']]
                except Exception: perto = []
                perdidas = [w for w in perdidas if not any(difflib.SequenceMatcher(a=w, b=s).ratio() >= 0.6 for s in perto)]
            if perdidas:
                erros.append(f'fala {t:5.1f}s: bruto "{" ".join(esperado[i1:i2])}" saiu "{" ".join(saiu[j1:j2])}"')

# 3 e 4. rosto (a cada 0,25 s)
if not erros or not any(e.startswith('arquivo velho') for e in erros):
    import cv2
    from face_layout import detect_array
    pj = json.load(open(f'{P}/projeto.json'))
    bx, by, bw, bh = pj.get('moldura', {}).get('caixa', [140, 1000, 800, 880])
    blocos = pj.get('blocos', [])
    leg_no_topo = 'top:1030px' in open(f'{P}/compositions/cenas/m_leg.html').read() if os.path.exists(f'{P}/compositions/cenas/m_leg.html') else False
    cena_em = lambda t: next((b['cena'] for b in blocos if b['de'] <= t < b.get('ate', 1e9)), 'tela_cheia')
    abrindo = lambda t: any(b['cena'] == 'moldura' and any(e - 0.6 <= t <= e + 1.0 for e in (b['de'], b.get('ate', 1e9))) for b in blocos)   # janela abrindo ou fechando: a legenda some ai (reels.py)
    cap = cv2.VideoCapture(F); fps = cap.get(cv2.CAP_PROP_FPS) or 30; n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    ruins = {}
    for k in range(0, n, max(1, round(fps / 4))):
        t = k / fps; cena = cena_em(t)
        if cena == 'prova' or abrindo(t):
            continue   # banco: o rosto e de outra pessoa
        cap.set(cv2.CAP_PROP_POS_FRAMES, k); ok, fr = cap.read()
        if not ok:
            continue
        if cena == 'moldura':
            sub = fr[by:by + bh, bx:bx + bw]; f = detect_array(sub)
            if not f:
                ruins.setdefault('moldura sem rosto', []).append(t); continue
            y0, y1 = by + f['y0'] * bh, by + f['y1'] * bh
            if y0 - 0.35 * (y1 - y0) < by - 2 or f['x0'] < 0.01 or f['x1'] > 0.99 or y1 > by + bh - 10:
                ruins.setdefault('cabeca cortada na moldura', []).append(t)
            if leg_no_topo and y0 - 0.35 * (y1 - y0) < CAP_MOLD - 5:   # vidro: legenda no topo da janela (y 1030 a ~1125)
                if not any(abs(t - x) < 0.15 for x in C.get('rosto_aceito', [])): ruins.setdefault('legenda em cima da cabeca (moldura)', []).append(t)   # rosto_aceito: [s] instantes ja vistos no quadro e certos
        else:
            f = detect_array(fr)
            if f and f['y1'] * 1920 > CAP_TOP - 10 and (f['x1'] - f['x0']) > 0.15:
                if not any(abs(t - x) < 0.15 for x in C.get('rosto_aceito', [])): ruins.setdefault('queixo na faixa da legenda', []).append(t)
    for k, ts in ruins.items():
        trechos = []
        for t in ts:
            if trechos and t - trechos[-1][1] <= 0.3: trechos[-1][1] = t
            else: trechos.append([t, t])
        erros.append(f'{k}: ' + ', '.join(f'{a:.1f}-{b:.1f}s' for a, b in trechos[:8]))

if erros:
    print('BLINDAGEM REPROVOU'); [print('  ' + e) for e in erros]; sys.exit(1)
print('BLINDAGEM OK: arquivo novo, fala inteira, rosto inteiro na moldura, legenda fora do rosto')
