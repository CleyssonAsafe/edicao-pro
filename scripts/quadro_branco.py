"""Quadro branco escrito a mao em tela dividida: quadro em cima, a pessoa na moldura de baixo (mesmo encaixe da cena 3D).

Cleysson 17/12/2026: "uma tela dividida, onde ele ta falando embaixo e em cima tipo um quadro branco escrevendo e
explicando o que ele ta falando". A caneta escreve cada item na palavra da fala ("em"), com check, x, sublinhado,
circulo e seta desenhados a traco. Pagina nova: o apagador limpa o quadro antes.

No config do video (reels.py), "quadros_brancos": [{"de": ancora, "ate": ancora, "paginas": [
    {"titulo": "Consultor *novo*", "em": "novo",                  # titulo: *palavra* sai na cor de destaque
     "itens": [{"texto": "Treinamento", "em": "treina", "marca": "check"},     # marca: check, x, ponto (padrao),
               {"texto": "50 a 80 vendas", "em": "vendas", "marca": "grande"},   #   grande (numero no centro),
               {"texto": "Resultado", "em": "resultado", "marca": "circulo", "seta": true}]}]}]   # circulo, sublinhado, destaque; seta: do item de cima ate este
A 1a pagina abre ja escrevendo o titulo (cena nunca abre vazia). Texto do quadro e ROTULO curto, nunca a frase falada.
Uso solto: python3 quadro_branco.py <PROJ> --exemplo   (escreve compositions/cenas/qb_exemplo.html, 12 s)"""
import html, json, os, re, subprocess, sys

QUADRO = [100, 240, 980, 975]          # x0, y0, x1, y1 do quadro (a moldura da pessoa comeca em y 1000)
MIOLO = [160, 290, 920, 925]           # area de escrita
TIT_PX, ITEM_PX, GRANDE_PX, PASSO = 84, 76, 150, 118
CPS = 15                                # letras por segundo da caneta
FONTE = 'assets/fontes/Caveat.ttf'


def medir(texto, px, P):
    try:
        from PIL import ImageFont
        return ImageFont.truetype(f'{P}/{FONTE}', px).getlength(texto) * 1.04   # peso 600 e um pouco mais largo que o arquivo
    except (ImportError, OSError):
        return len(texto) * px * 0.45


def caber(texto, px, largura, P):
    """Diminui a letra ate o texto caber numa linha (mede na propria Caveat do projeto)."""
    while px > 30 and medir(texto, px, P) > largura:
        px -= 2
    return px


def montar(P, paginas):
    """Lista plana de pecas com posicao, pra o JS so animar."""
    pgs = []
    for k, pg in enumerate(paginas):
        tit = pg.get('titulo', '')
        limpo = tit.replace('*', '')
        pecas = [{'tipo': 'titulo', 'html': re.sub(r'\*(.+?)\*', r'<em>\1</em>', html.escape(tit)), 'n': len(limpo),
                  'px': (pt := caber(limpo, TIT_PX, MIOLO[2] - MIOLO[0], P)), 'w': medir(limpo, pt, P), 'x': (MIOLO[0] + MIOLO[2]) // 2, 'y': MIOLO[1], 'centro': True,
                  'em': pg.get('em', 0.15 if k == 0 else None)}] if tit else []
        y = MIOLO[1] + (130 if tit else 10)
        for it in pg.get('itens', []):
            m = it.get('marca', 'ponto')
            if m == 'grande':
                px = caber(it['texto'], GRANDE_PX, MIOLO[2] - MIOLO[0] - 80, P)
                pecas.append({'tipo': 'item', 'html': html.escape(it['texto']), 'n': len(it['texto']), 'px': px, 'w': medir(it['texto'], px, P), 'x': (MIOLO[0] + MIOLO[2]) // 2,
                              'y': y, 'centro': True, 'marca': 'grande', 'em': it.get('em'), 'seta': it.get('seta', False)})
                y += int(px * 1.15)
                continue
            px = caber(it['texto'], ITEM_PX, MIOLO[2] - MIOLO[0] - 90, P)
            pecas.append({'tipo': 'item', 'html': html.escape(it['texto']), 'n': len(it['texto']), 'px': px, 'w': medir(it['texto'], px, P), 'x': MIOLO[0] + 80, 'y': y,
                          'marca': m, 'em': it.get('em'), 'seta': it.get('seta', False)})
            y += PASSO
        if y > MIOLO[3] + 20:
            sys.exit(f'quadro branco: pagina {k + 1} nao cabe ({len(pg.get("itens", []))} itens): divida em 2 paginas')
        pgs.append({'em': pg.get('em'), 'pecas': pecas})
    return pgs


CASCA = r'''<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"/><title>@ID@</title></head><body>
<template id="@ID@-template">
<style>
@font-face{font-family:Mao;src:url("assets/fontes/Caveat.ttf") format("truetype");font-weight:400 700;font-display:block}
#@ID@-r{position:absolute;inset:0;overflow:hidden;opacity:0;background:radial-gradient(120% 80% at 50% 20%,#f3efe8 0%,#e6e0d6 70%,#ddd6cb 100%)}
#@ID@-q{position:absolute;left:@QX0@px;top:@QY0@px;width:@QW@px;height:@QH@px;border-radius:14px;
  background:linear-gradient(160deg,#ffffff 0%,#f7f7f5 55%,#efefec 100%);
  box-shadow:0 0 0 12px #c9ccd0,0 0 0 14px #9da2a8,0 0 0 15px rgba(255,255,255,.6),0 26px 50px rgba(40,30,20,.28)}
#@ID@-q:after{content:"";position:absolute;inset:0;border-radius:14px;background:linear-gradient(115deg,rgba(255,255,255,0) 30%,rgba(255,255,255,.55) 42%,rgba(255,255,255,0) 55%);pointer-events:none}
#@ID@-bandeja{position:absolute;left:@BX@px;top:@BY@px;width:300px;height:16px;border-radius:0 0 8px 8px;background:linear-gradient(#b9bdc2,#8f949a);box-shadow:0 6px 10px rgba(0,0,0,.18)}
.@ID@-t{position:absolute;white-space:nowrap;font-family:Mao;font-weight:600;color:#1d2a44;line-height:1;transform:rotate(-0.6deg)}
.@ID@-t em{font-style:normal;color:@LAR@}
.@ID@-t.c{transform:translateX(-50%) rotate(-0.6deg)}
.@ID@-t.d{color:@LAR@}
#@ID@-svg{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:visible}
#@ID@-svg path{fill:none;stroke-linecap:round;stroke-linejoin:round}
#@ID@-pen{position:absolute;left:0;top:0;width:26px;height:120px;opacity:0;transform-origin:50% 100%;
  background:linear-gradient(90deg,#20232a,#3b4049 45%,#1a1c22);border-radius:6px 6px 3px 3px;box-shadow:6px 10px 14px rgba(0,0,0,.25)}
#@ID@-pen:after{content:"";position:absolute;left:7px;bottom:-14px;width:12px;height:16px;background:#1d2a44;border-radius:0 0 6px 6px}
#@ID@-apag{position:absolute;width:220px;height:90px;opacity:0;border-radius:12px;background:linear-gradient(#2b2f36 0 34%,#d8d2c4 34% 100%);box-shadow:0 12px 20px rgba(0,0,0,.25)}
</style>
<div id="root" data-composition-id="@ID@" data-width="1080" data-height="1920" data-duration="@DUR@">
  <div id="@ID@-r"><div id="@ID@-q"></div><div id="@ID@-bandeja"></div><div id="@ID@-cont"></div><svg id="@ID@-svg" viewBox="0 0 1080 1920"></svg><div id="@ID@-apag"></div><div id="@ID@-pen"></div></div>
</div>
<script>
(function () {
  const ID = "@ID@", LAR = "@LAR@", TINTA = "#1d2a44", CPS = @CPS@, MIOLO = @MIOLO@;
  const C = Object.assign({ palavras: [], duracao: @DUR@, largura: 1080, altura: 1920, moldura: null }, (window.__cenas || {})[ID] || {});
  const DUR = C.duracao, ENTRA = Math.max(0.05, (C.moldura && C.moldura.fechada_em) || 0.7);
  const PG = @PG@;
  const sa = (s) => String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]/g, "");
  const quando = (em, depois, padrao) => {
    if (typeof em === "number") return em;
    if (em == null) return padrao;
    const p = (C.palavras || []).find((w) => w.t >= depois - 1e-3 && sa(w.texto).startsWith(sa(em)));
    return p ? p.t : padrao;
  };
  const cont = document.getElementById(ID + "-cont"), svg = document.getElementById(ID + "-svg");
  const pen = document.getElementById(ID + "-pen"), apag = document.getElementById(ID + "-apag");
  const tl = gsap.timeline({ paused: true });
  tl.fromTo("#" + ID + "-r", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power1.out" }, ENTRA - 0.1);
  const traco = (d, cor, larg, t, dur) => {
    const p = document.createElementNS("http://www.w3.org/2000/svg", "path");
    p.setAttribute("d", d); p.setAttribute("stroke", cor); p.setAttribute("stroke-width", larg); svg.appendChild(p);
    const L = Math.ceil(p.getTotalLength ? p.getTotalLength() : 600) + 2;
    p.style.strokeDasharray = L; p.style.strokeDashoffset = L;
    tl.to(p, { strokeDashoffset: 0, duration: dur, ease: "power1.inOut" }, t);
    return p;
  };
  const caneta = (x0, x1, y, t, dur) => {   // a ponta anda junto com a escrita
    tl.set(pen, { opacity: 1, x: x0 - 13, y: y - 120, rotation: 28 }, t);
    tl.to(pen, { x: x1 - 13, duration: dur, ease: "none" }, t);
    tl.to(pen, { y: y - 128, duration: 0.12, yoyo: true, repeat: Math.max(1, Math.round(dur / 0.24) * 2 - 1), ease: "sine.inOut" }, t);
    tl.set(pen, { opacity: 0 }, t + dur + 0.05);
  };
  let t0 = ENTRA + 0.15, grupos = [];
  PG.forEach((pg, k) => {
    const g = document.createElement("div"); cont.appendChild(g);
    const gs = document.createElementNS("http://www.w3.org/2000/svg", "g"); svg.appendChild(gs);
    if (k > 0) {   // apagador limpa a pagina anterior
      const tp = Math.max(t0, quando(pg.em, t0, t0) - 0.7), ant = grupos[k - 1];
      tl.set(apag, { opacity: 1, x: MIOLO[0] - 40, y: MIOLO[1] + 40, rotation: -8 }, tp);
      tl.to(apag, { keyframes: [{ x: MIOLO[2] - 180, y: MIOLO[1] + 200, duration: 0.15 }, { x: MIOLO[0] - 20, y: MIOLO[1] + 360, duration: 0.15 },
        { x: MIOLO[2] - 180, y: MIOLO[1] + 520, duration: 0.15 }], ease: "sine.inOut" }, tp);
      tl.to([ant.g, ant.gs], { opacity: 0, duration: 0.4, ease: "power1.in" }, tp + 0.05);
      tl.set(apag, { opacity: 0 }, tp + 0.5);
      t0 = tp + 0.55;
    }
    let antes = null;
    pg.pecas.forEach((pc, i) => {
      const ini = Math.max(t0, quando(pc.em, t0, t0 + 0.4));
      const el = document.createElement("div");
      el.className = ID + "-t" + (pc.centro ? " c" : "") + (pc.marca === "destaque" ? " d" : "");
      el.innerHTML = pc.html; el.style.left = pc.x + "px"; el.style.top = pc.y + "px"; el.style.fontSize = pc.px + "px";
      if (pc.tipo === "titulo") el.style.fontWeight = 700;
      g.appendChild(el);
      const larg = pc.w, x0 = pc.centro ? pc.x - larg / 2 : pc.x, x1 = x0 + larg, yb = pc.y + pc.px * 0.8;
      let ti = ini;
      if (pc.seta && antes) { traco(`M ${MIOLO[0] + 30} ${antes.yb - 8} C ${MIOLO[0] - 10} ${antes.yb + 30}, ${MIOLO[0] - 5} ${yb - 50}, ${pc.x - 18} ${yb - pc.px * 0.35}`
        + ` M ${pc.x - 40} ${yb - pc.px * 0.35 - 16} L ${pc.x - 16} ${yb - pc.px * 0.35} L ${pc.x - 42} ${yb - pc.px * 0.35 + 12}`, LAR, 6, ti, 0.45); ti += 0.4; }
      if (pc.tipo === "item" && !pc.centro) {   // marcador na margem antes do texto
        const mx = MIOLO[0] + 30, my = pc.y + pc.px * 0.5;
        if (pc.marca === "check") traco(`M ${mx - 18} ${my} L ${mx - 4} ${my + 16} L ${mx + 22} ${my - 20}`, LAR, 8, ti, 0.3);
        else if (pc.marca === "x") traco(`M ${mx - 16} ${my - 16} L ${mx + 16} ${my + 16} M ${mx + 16} ${my - 16} L ${mx - 16} ${my + 16}`, LAR, 8, ti, 0.3);
        else if (!pc.seta) traco(`M ${mx - 10} ${my + 2} q 10 -6 20 0`, TINTA, 9, ti, 0.15);
        ti += 0.25;
      }
      const dur = Math.max(0.45, Math.min(2.2, pc.n / CPS));
      tl.fromTo(el, { clipPath: "inset(-30% 100% -40% -5%)" }, { clipPath: "inset(-30% -5% -40% -5%)", duration: dur, ease: "none" }, ti);
      caneta(x0, x1, yb, ti, dur);
      const fim = ti + dur;
      if (pc.tipo === "titulo" || pc.marca === "sublinhado" || pc.marca === "destaque")
        traco(`M ${x0} ${yb + 26} C ${x0 + larg * 0.3} ${yb + 32}, ${x0 + larg * 0.7} ${yb + 20}, ${x1} ${yb + 28}`, LAR, pc.tipo === "titulo" ? 7 : 6, fim, 0.35);
      if (pc.marca === "circulo" || pc.marca === "grande") {
        const cx = (x0 + x1) / 2, cy = pc.y + pc.px * 0.5, rx = Math.min(larg / 2 + 34, (MIOLO[2] - MIOLO[0]) / 2 + 30), ry = pc.px * 0.62;
        traco(`M ${cx + rx} ${cy - 6} C ${cx + rx} ${cy - ry * 1.4}, ${cx - rx} ${cy - ry * 1.4}, ${cx - rx} ${cy} C ${cx - rx} ${cy + ry * 1.35}, ${cx + rx * 1.12} ${cy + ry * 1.2}, ${cx + rx * 1.06} ${cy - ry * 0.95}`, LAR, 6, fim, 0.5);
      }
      antes = { yb }; t0 = fim + 0.05;
    });
    // tracos desta pagina vao pro grupo dela (o apagador some com eles)
    [...svg.querySelectorAll(":scope > path")].forEach((p) => gs.appendChild(p));
    grupos.push({ g, gs });
  });
  tl.fromTo("#" + ID + "-r", { opacity: 1 }, { opacity: 0, duration: 0.25, ease: "power1.in", immediateRender: false }, Math.max(0, DUR - 0.25));
  window.__timelines["@ID@"] = tl;
})();
</script>
</template>
</body></html>
'''


def escrever(P, cid, dur, q, destaque=None):
    """Escreve compositions/cenas/<cid>.html e confere o JS no node."""
    pgs = montar(P, q['paginas'])
    h = CASCA
    for a, b in (('@ID@', cid), ('@DUR@', f'{dur:.2f}'), ('@LAR@', destaque or '#FD6301'), ('@CPS@', str(CPS)), ('@MIOLO@', json.dumps(MIOLO)),
                 ('@PG@', json.dumps(pgs, ensure_ascii=False)), ('@QX0@', str(QUADRO[0])), ('@QY0@', str(QUADRO[1])),
                 ('@QW@', str(QUADRO[2] - QUADRO[0])), ('@QH@', str(QUADRO[3] - QUADRO[1])), ('@BX@', str((QUADRO[0] + QUADRO[2]) // 2 - 150)), ('@BY@', str(QUADRO[3] + 14))):
        h = h.replace(a, b)
    open(f'{P}/compositions/cenas/{cid}.html', 'w').write(h)
    js = h[h.index('<script>') + 8:h.index('</script>')]
    r = subprocess.run(['node', '--check', '--input-type=module'], input=js, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'ERRO de JS em {cid}: ' + next((l for l in r.stderr.splitlines() if 'Error' in l), r.stderr[-200:]))


EXEMPLO = {'paginas': [
    {'titulo': 'Consultor *novo*', 'itens': [{'texto': 'Treinamento', 'em': 1.8, 'marca': 'check'}, {'texto': 'Acompanhamento', 'em': 3.0, 'marca': 'check'},
                                              {'texto': 'Sem meta no 1o mês', 'em': 4.4, 'marca': 'x'}, {'texto': 'Resultado', 'em': 5.6, 'marca': 'circulo', 'seta': True}]},
    {'titulo': 'Base de *800* clientes', 'em': 8.0, 'itens': [{'texto': '50 a 80 vendas', 'em': 9.4, 'marca': 'grande'}]}]}

if __name__ == '__main__':
    assert montar('/nao', EXEMPLO['paginas'])[0]['pecas'][1]['marca'] == 'check'
    if len(sys.argv) > 2 and sys.argv[2] == '--exemplo':
        escrever(sys.argv[1], 'qb_exemplo', 12.0, EXEMPLO)
        print('escrita qb_exemplo')
    else:
        print(__doc__)
