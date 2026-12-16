"""Cenas 3D de estudio (realista, fundo claro, cor de destaque so no detalhe) em cima do motor 3D do curso
(compositions/cenas/3d/motor-three.js). Escreve compositions/cenas/<id>.html, em tela dividida: 3D em cima
(AREA, dentro da zona segura) e a pessoa na moldura de baixo ("moldura": {"caixa": [140,1000,800,880]}).
Uso: python3 cenas3d_estudio.py <PROJ> [--destaque '#FD6301'] s3d_funil=<dur> s3d_piramide=<dur> s3d_lucro=<dur>
Cada cena acha as palavras da fala sozinha (K.palavra); troque palavras e titulos no dicionario CENAS.
Ligue no projeto.json em cenas_proprias com "esconde_legenda": true e um bloco moldura no mesmo trecho.
Guia: referencias/motion-3d-e-banco.md."""
import subprocess, sys
AREA = [140, 320, 940, 960]      # 3D; o titulo fica na faixa de cima (y 220 a 310)
TITULO_Y = 230      # metade de cima; a pessoa fica na moldura de baixo
FUNDO = '#f1ede7'
LAR = '#FD6301'

CASCA = r'''<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"/><title>@ID@</title></head><body>
<template id="@ID@-template">
<style>
@font-face{font-family:PopK;src:url("assets/fontes/Poppins-Black.ttf") format("truetype");font-display:block}
@font-face{font-family:PopB;src:url("assets/fontes/Poppins-Bold.ttf") format("truetype");font-display:block}
@font-face{font-family:Montserrat;src:url("assets/fontes/Montserrat.ttf") format("truetype");font-weight:100 900;font-display:block}
#root{position:absolute;inset:0;overflow:hidden;font-family:Montserrat}
#@ID@-palco{position:absolute;inset:0;opacity:0}
#@ID@-tela{position:absolute;left:0;top:0;width:100%;height:100%;display:block}
#@ID@-rot{position:absolute;inset:0}
#@ID@-tit{position:absolute;left:0;right:0;top:@TT@px;text-align:center;font-family:PopK;font-size:44px;color:#1c1a18;opacity:0;background:#f1ede7;margin:0 140px;padding:14px 0 10px;border-radius:36px 36px 0 0}
#@ID@-tit em{font-style:normal;color:@LAR@}
</style>
<div id="root" data-composition-id="@ID@" data-width="1080" data-height="1920" data-duration="@DUR@">
  <div id="@ID@-palco"><canvas id="@ID@-tela" width="1080" height="1920"></canvas><div id="@ID@-rot"></div><div id="@ID@-tit">@TIT@</div></div>
</div>
<script>
(function () {
  const ID = "@ID@";
  const LAR = "@LAR@";
  const C = Object.assign({ palavras: [], duracao: @DUR@, largura: 1080, altura: 1920, seguro: [140, 230, 940, 1530], rosto: null, moldura: null,
    cores: { papel: "#ffffff", linha: "#e4ded6", base: "#d9d3ca", destaque: LAR, tinta: "#1c1a18", verde: "#2e9e5b", vermelho: "#e5484d" } },
    (window.__cenas || {})[ID] || {});
  const DUR = C.duracao;
  const ENTRA = Math.max(0.05, (C.moldura && C.moldura.fechada_em) || 0.7);
  const ROT = (texto, lado, forte) => ({ texto, lado, tamanho: 36, cor: forte ? "#ffffff" : "#1c1a18", fundo: forte ? LAR : "#ffffff", corLinha: LAR });
  async function construir(K, P) {
    const THREE = K.THREE;
    P.luzes({ chave: [2.5, 9, 5], alvo: [0, 0.8, 0], area: 5, forca: 2.4, ceu: 0.8 });
    P.chao({ tamanho: 30, grade: false, sombra: 0.28 });
@CORPO@
  }
  const palco = document.getElementById(ID + "-palco");
  const tl = gsap.timeline({ paused: true });
  const relogio = { t: 0 };
  let desenhar = null;
  tl.fromTo(relogio, { t: 0 }, { t: DUR, duration: DUR, ease: "none", onUpdate: () => desenhar && desenhar(relogio.t) }, 0);
  tl.fromTo(palco, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power1.out" }, ENTRA - 0.1);
  tl.fromTo("#" + ID + "-tit", { opacity: 0, y: -16 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, ENTRA + 0.1);
  tl.fromTo(palco, { opacity: 1 }, { opacity: 0, duration: 0.25, ease: "power1.in", immediateRender: false }, Math.max(0, DUR - 0.25));
  window.__timelines["@ID@"] = tl;
  window.addEventListener("hf-seek", () => { if (desenhar) desenhar(relogio.t); });
  const src = typeof __hfCompositionSrc === "string" ? __hfCompositionSrc : "";
  const RAIZ = src.includes("/compositions/") ? src.slice(0, src.lastIndexOf("/compositions/") + 1) : document.baseURI;
  (window.__hf = window.__hf || {}).buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady[ID] = import(new URL("compositions/cenas/3d/motor-three.js", RAIZ).href)
    .then((K) => K.iniciar({ id: ID, C, raiz: RAIZ, canvas: document.getElementById(ID + "-tela"), camada: document.getElementById(ID + "-rot"),
      fundo: "@FUNDO@", area: @AREA@, recorte: @AREA@, fov: 26, sombras: true, construir: (P) => construir(K, P) }))
    .then((d) => { desenhar = d; desenhar(relogio.t); })
    .catch((e) => console.error(`[cena 3D ${ID}] ${e && e.message ? e.message : e}`));
})();
</script>
</template>
</body></html>
'''

# 1. funil: as tarefas da empresa caem e travam no gargalo, so uma passa por vez ate o dono
FUNIL = r'''
    const tTudo = K.palavra(C, "tudo", 0, 0.9), tAprov = K.palavra(C, "aprova", 0, 2.9), tLim = K.palavra(C, "limitador", 0, 8.2);
    // funil de metal escovado (torno: boca larga em cima, gargalo fino embaixo)
    const perfil = [[0.18, 0.95], [0.2, 1.35], [0.32, 1.7], [0.9, 2.35], [1.55, 2.85], [1.62, 2.92]].map(([r, y]) => new THREE.Vector2(r, y));
    const funil = new THREE.Mesh(new THREE.LatheGeometry(perfil, 96), new THREE.MeshPhysicalMaterial({ color: "#d7d4cf", metalness: 0.85, roughness: 0.28,
      side: THREE.DoubleSide, clearcoat: 0.4 }));
    funil.castShadow = true; funil.receiveShadow = true; P.cena.add(funil); P.solido(funil, "funil");
    const aro = new THREE.Mesh(new THREE.TorusGeometry(0.205, 0.035, 16, 64), K.material(LAR, { rugosidade: 0.35, metal: 0.2 }));
    aro.rotation.x = Math.PI / 2; aro.position.y = 1.0; P.cena.add(aro);
    // pedestal do dono embaixo do gargalo
    const base = K.cilindro({ raio: 0.55, altura: 0.14, cor: "#2a2826", rugosidade: 0.4, verniz: 0.6 }); P.cena.add(base);
    const dono = new THREE.Group();
    const corpo = K.cilindro({ raio: 0.16, altura: 0.42, cor: LAR, rugosidade: 0.35, verniz: 0.6 }); corpo.position.y = 0.14; dono.add(corpo);
    const cab = new THREE.Mesh(new THREE.SphereGeometry(0.12, 32, 24), K.material(LAR, { rugosidade: 0.35, verniz: 0.6 })); cab.position.y = 0.68; cab.castShadow = true; dono.add(cab);
    dono.position.x = 0.62; P.cena.add(dono);
    const sb = P.sombraDeContato({ largura: 1.3, profundidade: 1.3, forca: 0.45 });
    // tarefas: cubinhos que caem no funil e se amontoam (posicoes fixas de pilha, nada aleatorio)
    const cores = ["#ffffff", "#3a3734", "#ffffff", "#bdb6ac", "#ffffff", LAR, "#3a3734", "#ffffff", "#bdb6ac", "#ffffff", "#3a3734", "#ffffff", LAR, "#bdb6ac"];
    const pilha = [];
    // raio interno do funil na altura y (interpolando o perfil): nenhum cubo encosta na parede
    const raioDentro = (y) => { for (let i = 1; i < perfil.length; i++) { const a = perfil[i - 1], b = perfil[i]; if (y <= b.y) return a.x + (b.x - a.x) * Math.max(0, (y - a.y) / (b.y - a.y)); } return perfil[perfil.length - 1].x; };
    for (let k = 0; k < cores.length; k++) {
      const anel = k < 4 ? 0 : k < 9 ? 1 : 2;
      const n = [4, 5, 5][anel], j = anel === 0 ? k : anel === 1 ? k - 4 : k - 9;
      const ang = (j / n) * Math.PI * 2 + anel * 0.6;
      // aneis empilhados sem se cruzar: cada um comeca 0,02 acima do topo do anterior (cubo de 0,26)
      const y = [2.2, 2.48, 2.76][anel], r = raioDentro(y - 0.28) - 0.2;
      console.assert(2 * r * Math.sin(Math.PI / n) >= 0.38, `[${ID}] cubos do anel ${anel} se encostam`);
      const c = K.caixa({ largura: 0.26, altura: 0.26, profundidade: 0.26, raio: 0.05, chanfro: 0.02, cor: cores[k], rugosidade: 0.45 });
      c.geometry.translate(0, -0.13, 0);
      P.cena.add(c);
      pilha.push({ c, x: Math.cos(ang) * r, z: Math.sin(ang) * r, y, rot: ang * 0.7, t: tTudo + 0.12 * k });
    }
    // a unica que passa: desce pelo gargalo bem devagar ate o dono
    const passa = K.caixa({ largura: 0.2, altura: 0.2, profundidade: 0.2, raio: 0.05, chanfro: 0.02, cor: LAR }); passa.geometry.translate(0, -0.1, 0); P.cena.add(passa);
    const rot = P.rotulos([ROT("Tarefas da empresa", "dir"), ROT("Aprovação do dono", "esq"), ROT("Gargalo", "dir", true)]);
    const alvo = [0, 1.7, 0];
    const dist = P.distanciaQueCabe(new THREE.Box3(new THREE.Vector3(-1.7, 0, -1.7), new THREE.Vector3(1.7, 3.2, 1.7)), { alvo, azim: 0, elev: 20 }, 1.0);
    return (t) => {
      for (const p of pilha) {
        const k = K.trecho(t, p.t, 0.55, K.freia);
        p.c.position.set(p.x, K.mistura(p.y + 3.2, p.y, k), p.z);
        p.c.rotation.set(0, p.rot + 0.6 * (1 - k), 0);  // so gira no proprio eixo: inclinado, o canto entra no vizinho
        p.c.visible = t >= p.t;
      }
      const kp = K.trecho(t, tAprov, Math.max(1.5, tLim - tAprov - 0.4), K.suave);
      // desce pelo gargalo ate a saida (y 0,95) e pousa no pedestal ao lado do dono (x 0,28, topo do pedestal 0,14)
      passa.position.set(kp < 0.7 ? 0 : K.mistura(0, 0.28, (kp - 0.7) / 0.3), kp < 0.7 ? K.mistura(1.75, 0.95, kp / 0.7) : K.mistura(0.95, 0.34, (kp - 0.7) / 0.3), 0);
      passa.visible = t >= tAprov;
      const g = K.trecho(t, tLim, 0.35);
      aro.material.emissive = new THREE.Color(LAR); aro.material.emissiveIntensity = 1.6 * g;
      sb.colocar(0, 0, 0, 1, 0);
      P.orbita({ alvo, dist, azim: K.mistura(-24, 18, K.trecho(t, 0, DUR)), elev: K.mistura(24, 16, K.trecho(t, 0, DUR)) });
      rot.atualizar([
        { ponto: [1.1, 2.75, 0.4], opacidade: K.trecho(t, tTudo + 0.6, 0.3) },
        { ponto: [-0.2, 1.1, 0.1], opacidade: K.trecho(t, tAprov, 0.3) },
        { ponto: [0.2, 1.0, 0.1], opacidade: K.trecho(t, tLim, 0.3) },
      ]);
    };
'''

# 2. piramide: operacional (consultores), tatico (supervisor), estrategico (dono no topo)
PIRAMIDE = r'''
    const tOp = K.palavra(C, "operacional", 0, 0.8), tCons = K.palavra(C, "consultor", 0, 5.0);
    const tTat = K.palavra(C, "operacional", tOp + 1, 7.3), tSup = K.palavra(C, "supervisor", 0, 10.7);
    const tEst = K.palavra(C, "estrat", 0, 13.8), tDono = K.palavra(C, "dono", 0, 15.0);
    const nivel = [
      { l: 3.4, h: 0.5, cor: "#ece8e2", lado: "#cfc8bd", t: tOp, gente: 7, tg: tCons },
      { l: 2.3, h: 0.5, cor: "#3a3734", lado: "#24221f", t: tTat, gente: 2, tg: tSup },
      { l: 1.2, h: 0.5, cor: LAR, lado: "#b84700", t: tEst, gente: 1, tg: tDono },
    ];
    let y0 = 0;
    // k-esimo de n pontos no contorno do quadrado de meio-lado s, comecando pela frente (o lado que a camera ve)
    const naFaixa = (k, n, s) => { const u = ((k + 0.5) / n) * 8 * s - s, lado = Math.floor((u + s) / (2 * s)) % 4, d = ((u + s) % (2 * s)) - s;
      return [[d, s], [s, -d], [-d, -s], [-s, d]][lado]; };
    nivel.forEach((n, i) => { const cima = nivel[i + 1]; if (cima) console.assert((n.l - cima.l) / 2 >= 0.5, `[${ID}] faixa estreita demais pros bonecos no nivel ${i}`); });
    const blocos = nivel.map((n) => {
      const b = K.placa({ largura: n.l, altura: n.h, profundidade: n.l, raio: 0.1, chanfro: 0.04, cor: n.cor, lados: n.lado, rugosidade: 0.4, verniz: 0.5 });
      P.cena.add(b);
      const pes = [];
      for (let k = 0; k < n.gente; k++) {
        const g = new THREE.Group();
        const corP = n.cor === LAR ? "#ffffff" : n.cor === "#3a3734" ? LAR : "#3a3734";
        const c = K.cilindro({ raio: 0.1, altura: 0.26, cor: corP, rugosidade: 0.4, verniz: 0.5 }); g.add(c);
        const s = new THREE.Mesh(new THREE.SphereGeometry(0.088, 24, 18), K.material(corP, { rugosidade: 0.4, verniz: 0.5 })); s.position.y = 0.36; s.castShadow = true; g.add(s);
        // faixa livre: entre a borda do andar de cima e a borda deste, com 0,15 de folga dos dois lados
        const cima = nivel[nivel.indexOf(n) + 1], meio = cima ? (n.l / 2 + cima.l / 2) / 2 : 0;
        const [px, pz] = n.gente === 1 ? [0, 0] : naFaixa(k, n.gente, meio);
        g.userData = { x: px, z: pz, t: n.tg + 0.09 * k };
        P.cena.add(g); pes.push(g);
      }
      const bl = { b, y: y0, n, pes }; y0 += n.h; return bl;
    });
    const sb = P.sombraDeContato({ largura: 3.6, profundidade: 3.6, forca: 0.5 });
    // rotulos todos do mesmo lado, um por andar: com a camera girando, rotulo de lados opostos se cruza no meio
    const rot = P.rotulos([ROT("Operacional · consultores", "dir"), ROT("Tático · supervisor", "dir"), ROT("Estratégico · dono", "dir", true)]);
    const alvo = [0, 0.75, 0];
    const dist = P.distanciaQueCabe(new THREE.Box3(new THREE.Vector3(-1.9, 0, -1.9), new THREE.Vector3(1.9, 1.9, 1.9)), { alvo, azim: 0, elev: 26 }, 1.08);
    return (t) => {
      for (const { b, y, n, pes } of blocos) {
        const k = K.trecho(t, n.t, 0.7, K.freia);
        b.position.set(0, K.mistura(y + 2.6, y, k), 0);
        b.rotation.y = 0;  // girando, o canto da placa varre a faixa dos bonecos de baixo
        b.visible = t >= n.t;
        for (const g of pes) {
          const kg = K.trecho(t, g.userData.t, 0.4, K.freia);
          g.position.set(g.userData.x, y + n.h + K.mistura(0.6, 0, kg), g.userData.z);
          g.visible = t >= g.userData.t && t >= n.t + 0.5;
        }
      }
      sb.colocar(0, 0, 0, 1, 0);
      P.orbita({ alvo, dist, azim: K.mistura(32, -22, K.trecho(t, 0, DUR)), elev: 26 });
      rot.atualizar(blocos.map(({ y, n }) => ({ ponto: [n.l / 2, y + n.h / 2, n.l / 2], opacidade: K.trecho(t, n.t + 0.5, 0.3) })));
    };
'''

# 3. lucro x faturamento: pilha alta de moedas prata (faturamento) e a de ouro que fica (lucro)
LUCRO = r'''
    const tLuc = K.palavra(C, "lucro", 0, 3.7), tFat = K.palavra(C, "fatura", 0, 4.6);
    const fat = [], luc = [];
    const moeda = (cor, metal) => { const m = K.cilindro({ raio: 0.5, altura: 0.1, cor, rugosidade: 0.25, metal, verniz: 0.8, segmentos: 64 });
      const borda = new THREE.Mesh(new THREE.TorusGeometry(0.47, 0.018, 12, 64), K.material(cor, { rugosidade: 0.2, metal })); borda.rotation.x = Math.PI / 2; borda.position.y = 0.08; m.add(borda); P.cena.add(m); return m; };
    for (let k = 0; k < 16; k++) fat.push({ m: moeda("#cfd2d6", 0.9), y: k * 0.105, t: ENTRA + 0.1 + 0.08 * k });
    for (let k = 0; k < 5; k++) luc.push({ m: moeda("#e9a23b", 0.95), y: k * 0.105, t: tLuc + 0.1 * k });
    const sa = P.sombraDeContato({ largura: 1.1, profundidade: 1.1, forca: 0.5 }), sl = P.sombraDeContato({ largura: 1.1, profundidade: 1.1, forca: 0.5 });
    const rot = P.rotulos([ROT("Faturamento", "esq"), ROT("Lucro", "dir", true)]);
    const alvo = [0, 0.85, 0];
    const dist = P.distanciaQueCabe(new THREE.Box3(new THREE.Vector3(-1.6, 0, -0.7), new THREE.Vector3(1.6, 1.8, 0.7)), { alvo, azim: 0, elev: 16 }, 1.12);
    return (t) => {
      const empurra = K.trecho(t, tFat, 0.9);
      for (const p of fat) { const k = K.trecho(t, p.t, 0.4, K.freia); p.m.position.set(-0.75, K.mistura(p.y + 2.2, p.y, k), 0); p.m.rotation.y = 2 * (1 - k); p.m.visible = t >= p.t; }
      for (const p of luc) { const k = K.trecho(t, p.t, 0.45, K.freia); p.m.position.set(0.75, K.mistura(p.y + 2.2, p.y, k), 0); p.m.rotation.y = -2 * (1 - k); p.m.visible = t >= p.t; }
      sa.colocar(-0.75, 0, 0, 1, 0); sl.colocar(0.75, 0, 0, 1, 0);
      P.orbita({ alvo: [K.mistura(0, 0.25, empurra), 0.85, 0], dist: dist * K.mistura(1, 0.92, empurra), azim: K.mistura(-14, 12, K.trecho(t, 0, DUR)), elev: 16 });
      rot.atualizar([
        { ponto: [-1.25, 1.2, 0], opacidade: K.trecho(t, ENTRA + 0.6, 0.3) },
        { ponto: [1.25, 0.35, 0], opacidade: K.trecho(t, tLuc + 0.3, 0.3) },
      ]);
    };
'''

CENAS = {
    's3d_funil': (FUNIL, 'Tudo passa pela <em>aprovação</em> dele'),
    's3d_piramide': (PIRAMIDE, 'Cada um no <em>seu lugar</em>'),
    's3d_lucro': (LUCRO, 'Lucro, não <em>faturamento</em>'),
}

if __name__ == '__main__':
    a = sys.argv[1:]
    P = a.pop(0)
    if '--destaque' in a:
        i = a.index('--destaque'); LAR = a[i + 1]; del a[i:i + 2]
    dur = {k: float(v) for k, v in (x.split('=') for x in a)}
    for cid, (corpo, tit) in CENAS.items():
        h = CASCA
        for a, b in (('@CORPO@', corpo), ('@ID@', cid), ('@DUR@', f'{dur.get(cid, 5):.2f}'), ('@TIT@', tit), ('@LAR@', LAR),
                     ('@FUNDO@', FUNDO), ('@AREA@', str(AREA)), ('@TT@', str(TITULO_Y))):
            h = h.replace(a, b)
        open(f'{P}/compositions/cenas/{cid}.html', 'w').write(h)
        # erro de sintaxe no JS some calado no render (a cena nao aparece): conferir com o node antes
        js = h[h.index('<script>') + 8:h.index('</script>')]
        r = subprocess.run(['node', '--check', '--input-type=module'], input=js, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'ERRO de JS em {cid}: ' + next((l for l in r.stderr.splitlines() if 'Error' in l), r.stderr[-200:]))
        print('escrita', cid)
