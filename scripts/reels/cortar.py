"""Corte do reels a partir do config (molde v7): trechos do bruto na ordem final, o 1o e o gancho (frase mais forte,
repetida depois no lugar dela). Escreve <pasta>/edit/edl_manual.json, corta pela onda, renderiza em 1080x1920 e confere
a fala contra o quote de cada trecho.
Trecho: [inicio, fim] ou [inicio, fim, ganho_db] (fala baixa: o portao acusa "respiro" onde so tem voz fraca; meca o
RMS e suba o trecho, ex.: 16 dB). [a, b, 0, "inteiro"] mantem o trecho sem passar pela onda (palavra baixa que ela come). "tirar": [[a, b]] tira uma pausa curta de dentro de um trecho (segundos do bruto). Uso: python3 cortar.py <config.json>"""
import json, os, subprocess, sys

SK = os.environ.get('EDITOR_VIDEO', os.path.expanduser('~/.claude/skills/editor-video'))
UV = os.environ.get('UV', 'uv')
cfg_path = os.path.abspath(sys.argv[1]); D = os.path.dirname(cfg_path); C = json.load(open(cfg_path))
bruto = os.path.join(D, os.path.expanduser(C['bruto']))
stem = os.path.splitext(os.path.basename(bruto))[0]
tr = os.path.join(D, os.path.expanduser(C.get('transcricao', f'{os.path.dirname(bruto)}/edit/transcripts/{stem}.json')))
W = json.load(open(tr))['words']
E = f'{D}/edit'; os.makedirs(E, exist_ok=True)
ranges = []
for i, (a, b, *g) in enumerate(C['trechos']):
    q = ' '.join(x['text'] for x in W if a - 0.05 <= x['start'] < b - 0.02)
    ranges.append({'id': f'm{i + 1:02d}', 'source': 'T', 'start': a, 'end': b, 'beat': 'FALA', 'quote': q,
                   'reason': 'gancho' if i == 0 and C.get('gancho', True) else 'frase inteira', 'gain_db': (g or [0])[0],
                   'dry': not (len(g) > 1 and g[1] == 'inteiro')})   # [a, b, 0, "inteiro"]: palavra baixa que a onda come fica inteira (18/12/2026, "Prospeccao" do Bruno)
# 1080x1920 sempre (ordem do Cleysson 15/12/2026): o 4K so entra como fonte
json.dump({'version': 1, 'sources': {'T': bruto}, 'output': {'format': 'vertical', 'width': 1080, 'height': 1920}, 'grade': '',
           'jcut': {'lead_frames': 4, 'tail_trim_frames': 2}, 'ranges': ranges}, open(f'{E}/edl_manual.json', 'w'), ensure_ascii=False, indent=1)
run = lambda *c: subprocess.run([UV, 'run', '--directory', SK, 'python', *c], capture_output=True, text=True)
r = run(f'{SK}/helpers/corte_por_onda.py', f'{E}/edl_manual.json', '-o', f'{E}/edl.json')
if r.returncode:
    if 'No data left in file' in r.stderr:   # cache da onda corrompido: refaz
        for f in os.listdir(f'{E}/regions'):
            if f.startswith('onda_'): os.remove(f'{E}/regions/{f}')
        r = run(f'{SK}/helpers/corte_por_onda.py', f'{E}/edl_manual.json', '-o', f'{E}/edl.json')
    if r.returncode: sys.exit(r.stderr[-600:])
for l in (r.stdout + r.stderr).splitlines():
    if 'aviso' in l: print('  ', l.strip()[:160])
# folga na voz (Cleysson 16/12/2026: "ta cortando muito em cima da voz, nao pode perder contexto"): o curso deixa 0,06 s
# e apara a cauda. Abre ate FOLGA_ANTES/FOLGA_DEPOIS, sem nunca encostar na palavra de fora do trecho; trechos colados viram um.
FA, FD = C.get('folga', [0.12, 0.18])   # silencio total antes e depois da voz (o curso ja deixa 0,06)
TETO = 0.20   # silencio somado numa emenda (+0,02 de encosto = 0,22, abaixo dos 0,25 do portao)
ini = sorted(x['start'] for x in W); fim = sorted(x['end'] for x in W)
edl = json.load(open(f'{E}/edl.json')); novo = []
# o curso apara a ponta que acha silencio, e as vezes e palavra do trecho (17/12/2026: "Presidente" no 0,0 s do arquivo
# sumiu): palavra que esta dentro do trecho escolhido volta pro corte
for a_, b_, *_ in C['trechos']:
    dentro = [p for p in edl['ranges'] if a_ - 0.2 <= float(p['start']) and float(p['end']) <= b_ + 0.2]
    if not dentro: continue
    p0, p1 = min(dentro, key=lambda p: float(p['start'])), max(dentro, key=lambda p: float(p['end']))
    fora = [x for x in W if a_ - 0.05 <= x['start'] <= float(p0['start']) - 0.05 and x['end'] <= b_ and len(x['text'].strip(',.?!')) > 1]
    if fora: p0['start'] = round(max(a_, fora[0]['start'] - 0.06), 3); print(f"   palavra de volta no comeco: {' '.join(x['text'] for x in fora)}")
    fora = [x for x in W if float(p1['end']) + 0.05 <= x['end'] <= b_ + 0.05 and x['start'] >= a_ and len(x['text'].strip(',.?!')) > 1]
    if fora: p1['end'] = round(min(b_, fora[-1]['end'] + 0.06), 3); print(f"   palavra de volta no fim: {' '.join(x['text'] for x in fora)}")
for p in edl['ranges']:
    a, b = float(p['start']), float(p['end'])
    antes = max([e for e in fim if e <= a + 0.01] or [0])           # fim da palavra anterior
    depois = min([s for s in ini if s >= b - 0.01] or [b + FD + 1])  # comeco da proxima palavra
    p['start'] = round(min(a, max(a - (FA - 0.06), antes + 0.04, 0)), 3)
    p['end'] = round(max(b, min(b + (FD - 0.06), depois - 0.04)), 3)
    q = novo[-1] if novo else None
    if q:   # a emenda soma o silencio dos dois lados: no maximo TETO, senao a pausa natural volta e o portao barra (0,25 s)
        meio = lambda t: any(x['start'] < t - 0.02 and x['end'] > t + 0.02 for x in W)   # palavra atravessando a borda: ali nao e silencio (17/12: comia "chamadas")
        cauda = 0 if meio(q['end']) else q['end'] - max([e for e in fim if e <= q['end'] + 0.01] or [q['end']])
        cabeca = 0 if meio(p['start']) else min([s for s in ini if s >= p['start'] - 0.01] or [p['start']]) - p['start']
        if cauda + cabeca > TETO:
            k = TETO / (cauda + cabeca)
            q['end'] = round(q['end'] - cauda * (1 - k), 3); p['start'] = round(p['start'] + cabeca * (1 - k), 3)
    if q and q['source'] == p['source'] and q.get('dry', True) and p.get('dry', True) and q['start'] < p['start'] and p['start'] - q['end'] <= 0.02:   # so o trecho seguinte do bruto (o gancho vem de outro ponto)
        q['end'] = p['end']; q['quote'] = q['quote'] if q['quote'] == p['quote'] else q['quote'] + ' ' + p['quote']
    else:
        novo.append(p)
# voz pelo SOM, nao pela transcricao (16/12/2026: o Whisper do bruto errou o tempo de "supervisor" e "fechar" em 0,3 a 0,4 s
# e o corte comeu a silaba): a borda que cai em voz anda ate o silencio, no maximo 0,45 s. Piso = ruido da sala + 15 dB.
import array, math
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', bruto, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
A = array.array('f', pcm); J = 160   # janela de 10 ms
nivel = [20 * math.log10(math.sqrt(sum(x * x for x in A[i:i + J]) / J) + 1e-9) for i in range(0, len(A) - J, J)]
piso = sorted(nivel)[len(nivel) // 10] + 15   # +15 dB: respiracao fica de fora (com +9 voltavam respiros de 0,25 s)
voz = lambda t: 0 <= int(t * 100) < len(nivel) and max(nivel[max(0, int(t * 100) - 1):int(t * 100) + 2]) > piso
fala = lambda t: 0 <= int(t * 100) < len(nivel) and max(nivel[max(0, int(t * 100) - 8):int(t * 100) + 9]) > piso - 8   # pra apertar: fim de palavra baixo ('proprio') ainda e fala (17/12)
for x in novo:
    a0, b0 = x['start'], x['end']
    # a borda anda ate o silencio, mas nunca entra em palavra que ficou de fora (17/12: puxou o "Dei" de "Deixa eu te falar" cortado de proposito)
    lim_a = max([w['end'] + 0.03 for w in W if a0 - 0.45 < w['end'] <= a0 + 0.02 and w['start'] < a0 - 0.05] + [a0 - 0.45, 0])
    lim_b = min([max(b0, w['start'] - 0.08) for w in W if b0 - 0.02 <= w['start'] < b0 + 0.45] + [b0 + 0.45])
    while voz(x['start']) and x['start'] - 0.01 >= lim_a: x['start'] = round(x['start'] - 0.01, 3)
    while voz(x['end']) and x['end'] + 0.01 <= lim_b: x['end'] = round(x['end'] + 0.01, 3)
    pal_a = min([w['start'] for w in W if w['start'] >= a0 - 0.02] or [1e9]) - 0.03   # aperto nunca entra na palavra (17/12: comia o '-sao' de 'supervisao')
    pal_b = max([w['end'] for w in W if w['end'] <= b0 + 0.02] or [-1]) + 0.03
    while not fala(x['start'] + 0.06) and x['start'] + 0.01 <= pal_a and x['start'] - a0 < 0.15 and x['end'] - x['start'] > 0.8: x['start'] = round(x['start'] + 0.01, 3)   # silencio na borda vira respiro de 0,25 s na emenda (17/12): aperta ate a voz
    while not fala(x['end'] - 0.06) and x['end'] - 0.01 >= pal_b and b0 - x['end'] < 0.15 and x['end'] - x['start'] > 0.8: x['end'] = round(x['end'] - 0.01, 3)
    if (a0, b0) != (x['start'], x['end']): print(f"   voz na borda: {x['id']} {a0:.2f}-{b0:.2f} -> {x['start']:.2f}-{x['end']:.2f}")
for p_, q_ in zip(novo, novo[1:]):   # pedacos seguidos do bruto nao se sobrepoem
    if p_['source'] == q_['source'] and p_['start'] < q_['start'] < p_['end']: p_['end'] = q_['start']
# "tirar": [[a, b], ...] segundos do bruto: pausa curta demais pro corte pela onda (fica inteira) mas que o portao barra
for a, b in C.get('tirar', []):
    i = next((i for i, x in enumerate(novo) if x['start'] < a < b < x['end']), None)
    if i is None: sys.exit(f'tirar [{a}, {b}]: nao cai dentro de nenhum trecho')
    novo[i:i + 1] = [dict(novo[i], end=a), dict(novo[i], start=b, id=novo[i]['id'] + 'b')]
# ultima passada pela ONDA (17/12/2026, calls do Meet): o Whisper errou a borda em 0,25 s ("conforme" comecando em 48,02
# com a voz so em 48,27) e a borda abriu ate dentro da palavra de fora; e o trecho dividido a mao numa pausa voltava a
# colar (a folga abre os dois lados e eles se encostam), deixando respiro de 0,27 a 0,41 s. Silencio = fala - 20 dB, o
# teto do limiar do portao (corte_por_onda.threshold): o portao mede o video ja normalizado, com piso mais alto que o
# do bruto, e com o limiar do bruto (fala - 28) sobravam pausas de 0,27 a 0,38 s.
_o = sorted(nivel); LIM = _o[len(_o) * 9 // 10] - 20
def silencios(i0, i1, ref, minimo):
    q, k, r = LIM, i0, []
    while k < i1:
        if nivel[k] < q:
            j = k
            while j < i1 and nivel[j] < q: j += 1
            if j - k >= minimo: r.append((k / 100, j / 100))
            k = j
        else: k += 1
    return r
pronto = []
for x in novo:
    i0, i1 = int(x['start'] * 100), min(int(x['end'] * 100), len(nivel))
    if i1 - i0 < 30 or not x.get('dry', True): pronto.append(x); continue   # "inteiro": sem divisao por pausa
    v = sorted(nivel[i0:i1]); ref = v[int(len(v) * 0.75)]
    a_, b_ = max(((t[0], t[1]) for t in C['trechos']), key=lambda t: min(t[1], x['end']) - max(t[0], x['start']))
    s = silencios(i0, i1, ref, 6)
    # fala de fora: voz depois de um silencio que comeca no fim escolhido (ou antes de um que termina no comeco)
    fora_b = [r for r in s if r[0] >= b_ - 0.1 and r[1] < x['end'] - 0.03]
    if fora_b: x['end'] = round(fora_b[0][0] + 0.08, 3); print(f"   onda: fim de {x['id']} parou no silencio em {fora_b[0][0]:.2f} (voz de fora depois)")
    fora_a = [r for r in s if r[1] <= a_ + 0.1 and r[0] > x['start'] + 0.03]
    if fora_a: x['start'] = round(fora_a[-1][1] - 0.08, 3); print(f"   onda: comeco de {x['id']} foi pro silencio em {fora_a[-1][1]:.2f} (voz de fora antes)")
    # pausa de 0,22 s ou mais dentro do pedaco vira emenda (0,09 s + o J-cut)
    cur = x
    for p0, p1 in silencios(int(x['start'] * 100) + 5, int(x['end'] * 100) - 5, ref, 22):
        pronto.append(dict(cur, end=round(p0 + 0.05, 3)))
        cur = dict(cur, start=round(p1 - 0.04, 3), id=cur['id'] + 'p')
        print(f"   onda: pausa de {p1 - p0:.2f} s em {p0:.2f} virou emenda")
    pronto.append(cur)
# silencio na borda de cada pedaco: no maximo 0,04 s antes e 0,07 s depois da voz. O J-cut puxa mais 4 quadros (0,13 s) de
# audio de antes do pedaco seguinte, entao a emenda soma borda + borda + 0,13 e tem que ficar abaixo dos 0,25 do portao
for x in pronto:
    i0, i1 = int(x['start'] * 100), min(int(x['end'] * 100), len(nivel))
    if i1 - i0 < 30 or not x.get('dry', True): continue
    q = LIM
    voz_i = [i for i in range(i0, i1) if nivel[i] >= q]
    if voz_i and voz_i[0] / 100 - x['start'] > 0.05: x['start'] = round(voz_i[0] / 100 - 0.04, 3)
    if voz_i and x['end'] - voz_i[-1] / 100 > 0.08: x['end'] = round(voz_i[-1] / 100 + 0.07, 3)
# pedaco que sobrou sem voz (o silencio da pausa ou da fala de fora encostou na borda) sai do corte
for x in pronto:
    if x['end'] - x['start'] < 0.12: print(f"   onda: {x['id']} ficou sem voz ({x['start']:.2f}-{x['end']:.2f}) e saiu")
novo = [x for x in pronto if x['end'] - x['start'] >= 0.12]
assert novo and all(x['end'] > x['start'] for x in novo)
edl['ranges'] = novo; edl['jcut'] = {'lead_frames': 4, 'tail_trim_frames': 0}
json.dump(edl, open(f'{E}/edl.json', 'w'), ensure_ascii=False, indent=1)
for _ in range(3):   # a Area de Trabalho (iCloud) as vezes da 'Operation timed out' ao abrir o trecho recem-extraido: tenta de novo
    r = run(f'{SK}/helpers/render_cut.py', f'{E}/edl.json')
    if 'timed out' not in (r.stdout + r.stderr): break
if r.returncode or 'erro' in r.stdout.lower(): sys.exit('render do corte falhou (o cut.mp4 ficou o velho): ' + (r.stdout + r.stderr)[-400:])
print(next((l for l in r.stdout.splitlines() if l.startswith('Pronto')), r.stderr[-400:]))
r = run(f'{SK}/helpers/conferir_corte.py', E)
print('\n'.join((r.stdout.strip().splitlines() or ['?'])[-4:]))
