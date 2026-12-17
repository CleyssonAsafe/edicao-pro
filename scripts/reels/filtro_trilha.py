"""Tira da edit/rosto_trilha.json (rastreio do curso, usado no "acompanhar" da moldura) o ponto que salta longe do
rosto da tomada: era mao, quadro ou outra pessoa e a janela mostrava a mesa ou o Tiago cortado (17/12/2026, c3 e c7).
Roda DEPOIS do build do curso, que refaz a trilha quando o corte muda. Uso: python3 filtro_trilha.py <EDIT>"""
import json, os, sys
from statistics import median as med

E = sys.argv[1]

rt = f'{E}/rosto_trilha.json'
if os.path.exists(rt):
    d = json.load(open(rt)); trocados = 0
    for tm in d.get('tomadas', []):
        ps = tm.get('pontos', [])
        bons = [p for p in ps if p[5]]
        if len(bons) < 5: continue
        mx, my = med([p[1] for p in bons]), med([p[2] for p in bons])
        ultimo = next((p[1:5] for p in ps if p[5] and abs(p[1] - mx) < 0.08 and abs(p[2] - my) < 0.06), None)
        for p in ps:
            if p[5] and abs(p[1] - mx) < 0.08 and abs(p[2] - my) < 0.06: ultimo = p[1:5]
            elif ultimo: p[1:5] = ultimo; trocados += 1
    if trocados:
        json.dump(d, open(rt, 'w')); print(f'rosto_trilha: {trocados} ponto(s) fora do rosto trocados pelo vizinho')
