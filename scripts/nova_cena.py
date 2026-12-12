#!/usr/bin/env python3
"""Cria uma frase de destaque no visual da ficha do cliente dentro de um projeto do editor-video e registra no projeto.json.
Substitui o lettering "bloco" do Chip Editor (Montserrat 900 com contorno) quando o visual pede elegancia.

Uso: python3 nova_cena.py <PROJETO> --ficha meu-cliente --id t01 --frase 'Foi uma IA' --apoio 'no meu computador' --de 7.0 --ate 11.0 [--topo 300] [--tam 112] [--escura]
--escura: texto na tinta da ficha, pra parede ou fundo claro atras do texto (branco some no claro).
--de e --ate em segundos do corte (ou a palavra). A legenda some no trecho (a frase ja escreve a fala).
"""
import argparse, html, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ficha as FI

AQUI = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('projeto'); ap.add_argument('--ficha', default='_casa'); ap.add_argument('--id', required=True); ap.add_argument('--frase', required=True)
ap.add_argument('--apoio', default=''); ap.add_argument('--de', required=True); ap.add_argument('--ate', required=True)
ap.add_argument('--escura', action='store_true', help='texto na tinta da ficha, pra fundo claro');
ap.add_argument('--topo', type=int, default=300); ap.add_argument('--tam', type=int, default=112)
a = ap.parse_args()
F = FI.carregar(a.ficha)
fonte = F['fontes']['titulo']
eixos = F['fontes'].get('titulo_eixos') or []
var = ''.join(f'"{k}" {v},' for k, v in zip(('wght', 'opsz'), eixos)).rstrip(',')

P = os.path.abspath(a.projeto)
fontes = os.path.join(P, 'assets', 'fontes')
shutil.copy(FI.fonte(fonte), fontes)
num = lambda v: float(v) if v.replace('.', '', 1).isdigit() else v
de, ate = num(a.de), num(a.ate)
dur = round((ate - de), 2) if isinstance(de, float) and isinstance(ate, float) else 4.0
spans = ''.join(f'<span>{html.escape(w)}</span>' for w in a.frase.split())
apoio1 = (a.apoio.split() or [''])[0]
txt = open(os.path.join(AQUI, 'cena_frase.html'), encoding='utf-8').read()
for k, v in {'__SPANS__': spans, '__APOIO1__': apoio1, '__APOIO__': html.escape(a.apoio), '__TOPO__': str(a.topo),
             '__TAM__': str(a.tam), '__FONTE__': fonte, '__EIXOS__': f'font-variation-settings:{var};' if var else '', '__DESTAQUE__': F['cores']['destaque'],
             '__COR__': F['cores']['tinta'] if a.escura else '#ffffff',
             '__SOMBRA__': '0 1px 14px rgba(255,255,255,.55)' if a.escura else '0 2px 18px rgba(0,0,0,.38),0 1px 3px rgba(0,0,0,.25)',
             '__SOMBRA2__': '0 1px 8px rgba(255,255,255,.6)' if a.escura else '0 1px 10px rgba(0,0,0,.45)', '__DUR__': str(dur), '__ID__': a.id}.items():
    txt = txt.replace(k, v)
arq = f'compositions/cenas/{a.id}.html'
open(os.path.join(P, arq), 'w', encoding='utf-8').write(txt)

pj = os.path.join(P, 'projeto.json')
d = json.load(open(pj, encoding='utf-8'))
cenas = [c for c in d.get('cenas_proprias', []) if c.get('arquivo') != arq]
cenas.append({'arquivo': arq, 'de': de, 'ate': ate, 'nome': f'Frase · {a.frase}', 'esconde_legenda': True})
d['cenas_proprias'] = cenas
json.dump(d, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('cena gravada:', arq)
