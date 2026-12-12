#!/usr/bin/env python3
"""Acrescenta o estilo do cliente (da ficha) no build.py de UM projeto do editor-video (a copia dentro da pasta
do projeto, nunca o modelo da skill, que o instalador do EDIT IA PRO sobrescreve) e grava no projeto.json.

Uso: python3 aplicar_estilo.py <PASTA_DO_PROJETO> [--ficha meu-cliente]   (sem --ficha: padrao da casa)
Visual: papel claro, tinta escura, cor de destaque so em detalhe, cartao claro com sombra suave, sem grade e sem brilho.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ficha as FI

ap = argparse.ArgumentParser()
ap.add_argument('projeto'); ap.add_argument('--ficha', default='_casa')
a = ap.parse_args()
F = FI.carregar(a.ficha)
c = F['cores']; eid = F['estilo_id']
papel, tinta, cinza, fio, dest = c['papel'], c['tinta'], c['cinza'], c['fio'], c['destaque']
r, g, b = FI.rgb(tinta)
ESTILO = f'''    # {F['nome']} (skill edicao-pro, fichas/{a.ficha}.json)
    '{eid}': dict(
        papel='#fbfbf9', linha='{fio}', base='{fio}', destaque='{dest}', tinta='{tinta}',
        verde='#2e9e5b', vermelho='#d93025', contorno_leg='{tinta}', texto_fundo='{tinta}', botao='{tinta}',
        sombra='0 1px 0 {fio}, 0 18px 44px rgba({r},{g},{b},.16)',
        borda='0 0 0 2px #fbfbf9, 0 26px 60px rgba({r},{g},{b},.22)',
        fundo='background-color:{papel}',
        sobre_destaque='#ffffff', sobre_base='{tinta}', sobre_verde='#ffffff', sobre_vermelho='#ffffff',
        carimbo_fundo='rgba(251,251,249,.96)', cel_aro='#fbfbf9', cel_corpo='{tinta}', item='#ffffff',
        polaroide='#fbfbf9', hud_fundo='rgba({r},{g},{b},.86)', hud_borda='{cinza}', hud_n='{dest}', hud_tc='#c9c8c3',
        texto_atras='{papel}', marca_texto='#ffe0b8', cena_no_fundo_do_estilo=True),
'''
P = os.path.abspath(a.projeto)
if os.path.realpath(P).endswith(os.path.join('editor-video', 'modelo-projeto')):
    sys.exit('isso e o modelo da skill: rode na pasta do projeto')
b_ = os.path.join(P, 'build.py')
txt = open(b_, encoding='utf-8').read()
if f"'{eid}': dict(" not in txt:
    m = re.search(r"^ESTILOS = \{\n", txt, re.M)
    if not m:
        sys.exit('nao achei ESTILOS no build.py (versao nova do editor-video?): conferir antes')
    txt = txt[:m.end()] + ESTILO + txt[m.end():]
    txt = re.sub(r"raise Erro\('estilo tem que ser [^']*'\)", "raise Erro('estilo nao existe no build.py')", txt)
    open(b_, 'w', encoding='utf-8').write(txt)
pj = os.path.join(P, 'projeto.json')
d = json.load(open(pj, encoding='utf-8'))
d['estilo'] = eid
json.dump(d, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f'estilo "{eid}" no build.py e no projeto.json ({F["nome"]})')
