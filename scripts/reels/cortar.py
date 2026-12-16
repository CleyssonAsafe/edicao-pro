"""Corte do reels a partir do config (molde v7): trechos do bruto na ordem final, o 1o e o gancho (frase mais forte,
repetida depois no lugar dela). Escreve <pasta>/edit/edl_manual.json, corta pela onda, renderiza em 1080x1920 e confere
a fala contra o quote de cada trecho.
Trecho: [inicio, fim] ou [inicio, fim, ganho_db] (fala baixa: o portao acusa "respiro" onde so tem voz fraca; meca o
RMS e suba o trecho, ex.: 16 dB). Uso: python3 cortar.py <config.json>"""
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
                   'reason': 'gancho' if i == 0 and C.get('gancho', True) else 'frase inteira', 'gain_db': (g or [0])[0]})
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
r = run(f'{SK}/helpers/render_cut.py', f'{E}/edl.json')
print(next((l for l in r.stdout.splitlines() if l.startswith('Pronto')), r.stderr[-400:]))
r = run(f'{SK}/helpers/conferir_corte.py', E)
print('\n'.join((r.stdout.strip().splitlines() or ['?'])[-4:]))
