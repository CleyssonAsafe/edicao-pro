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
  const Q = @Q@;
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
    const tTudo = K.momento(C, Q.entra, 0.9), tAprov = K.momento(C, Q.passa, 2.9), tLim = K.momento(C, Q.gargalo, 8.2);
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
    const rot = P.rotulos([ROT(Q.rotulos[0], "dir"), ROT(Q.rotulos[1], "esq"), ROT(Q.rotulos[2], "dir", true)]);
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
    // andares de baixo pra cima (2 ou 3): placa cai na palavra "placa", a gente sobe na palavra "gente_em"
    const CORES = [["#ece8e2", "#cfc8bd"], ["#3a3734", "#24221f"], [LAR, "#b84700"]], LARG = [3.4, 2.3, 1.2];
    console.assert(Q.niveis.length >= 2 && Q.niveis.length <= 3, `[${ID}] piramide tem 2 ou 3 andares`);
    let ant = 0;
    const nivel = Q.niveis.map((q, i) => {
      const t = K.momento(C, typeof q.placa === "string" ? { palavra: q.placa, depois: ant } : q.placa, ant + 0.8);
      const tg = K.momento(C, typeof q.gente_em === "string" ? { palavra: q.gente_em, depois: t } : q.gente_em, t + 1.5);
      ant = t + 0.5;
      const k = i + 3 - Q.niveis.length;  // 2 andares: grafite e laranja
      return { l: LARG[k], h: 0.5, cor: CORES[k][0], lado: CORES[k][1], t, gente: q.gente, tg };
    });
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
        const cima = nivel[nivel.indexOf(n) + 1], meio = cima ? (n.l / 2 + cima.l / 2) / 2 : n.l / 2 - 0.25;  // topo: na borda dele mesmo
        const [px, pz] = n.gente === 1 ? [0, 0] : naFaixa(k, n.gente, meio);
        g.userData = { x: px, z: pz, t: n.tg + 0.09 * k };
        P.cena.add(g); pes.push(g);
      }
      const bl = { b, y: y0, n, pes }; y0 += n.h; return bl;
    });
    const sb = P.sombraDeContato({ largura: 3.6, profundidade: 3.6, forca: 0.5 });
    // rotulos todos do mesmo lado, um por andar: com a camera girando, rotulo de lados opostos se cruza no meio
    const rot = P.rotulos(Q.niveis.map((q, i) => ROT(q.rotulo, "dir", i === Q.niveis.length - 1)));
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

# 3. pilhas: duas quantidades lado a lado (prata = a, ouro = b), ex.: faturamento x lucro: pilha alta de moedas prata (faturamento) e a de ouro que fica (lucro)
PILHAS = r'''
    const tA = K.momento(C, Q.a.em, ENTRA + 0.1), tB = K.momento(C, Q.b.em, 3.7), tZ = Q.zoom ? K.momento(C, Q.zoom, DUR + 1) : DUR + 1;
    console.assert(Q.a.n <= 16 && Q.b.n <= 16, `[${ID}] pilha passa da caixa da camera (max 16)`);
    const fat = [], luc = [];
    const moeda = (cor, metal) => { const m = K.cilindro({ raio: 0.5, altura: 0.1, cor, rugosidade: 0.25, metal, verniz: 0.8, segmentos: 64 });
      const borda = new THREE.Mesh(new THREE.TorusGeometry(0.47, 0.018, 12, 64), K.material(cor, { rugosidade: 0.2, metal })); borda.rotation.x = Math.PI / 2; borda.position.y = 0.08; m.add(borda); P.cena.add(m); return m; };
    for (let k = 0; k < Q.a.n; k++) fat.push({ m: moeda("#cfd2d6", 0.9), y: k * 0.105, t: tA + 0.08 * k });
    for (let k = 0; k < Q.b.n; k++) luc.push({ m: moeda("#e9a23b", 0.95), y: k * 0.105, t: tB + 0.1 * k });
    const sa = P.sombraDeContato({ largura: 1.1, profundidade: 1.1, forca: 0.5 }), sl = P.sombraDeContato({ largura: 1.1, profundidade: 1.1, forca: 0.5 });
    const rot = P.rotulos([ROT(Q.a.rotulo, "esq"), ROT(Q.b.rotulo, "dir", true)]);
    const alvo = [0, 0.85, 0];
    const dist = P.distanciaQueCabe(new THREE.Box3(new THREE.Vector3(-1.6, 0, -0.7), new THREE.Vector3(1.6, 1.8, 0.7)), { alvo, azim: 0, elev: 16 }, 1.12);
    return (t) => {
      const empurra = K.trecho(t, tZ, 0.9);
      for (const p of fat) { const k = K.trecho(t, p.t, 0.4, K.freia); p.m.position.set(-0.75, K.mistura(p.y + 2.2, p.y, k), 0); p.m.rotation.y = 2 * (1 - k); p.m.visible = t >= p.t; }
      for (const p of luc) { const k = K.trecho(t, p.t, 0.45, K.freia); p.m.position.set(0.75, K.mistura(p.y + 2.2, p.y, k), 0); p.m.rotation.y = -2 * (1 - k); p.m.visible = t >= p.t; }
      sa.colocar(-0.75, 0, 0, 1, 0); sl.colocar(0.75, 0, 0, 1, 0);
      P.orbita({ alvo: [K.mistura(0, 0.25, empurra), 0.85, 0], dist: dist * K.mistura(1, 0.92, empurra), azim: K.mistura(-14, 12, K.trecho(t, 0, DUR)), elev: 16 });
      rot.atualizar([
        { ponto: [-1.25, Math.max(0.3, Q.a.n * 0.07), 0], opacidade: K.trecho(t, tA + 0.6, 0.3) },
        { ponto: [1.25, Math.max(0.3, Q.b.n * 0.07), 0], opacidade: K.trecho(t, tB + 0.3, 0.3) },
      ]);
    };
'''

# 4. barras: 2 a 4 colunas que crescem na palavra (meta, vendas, mes 1 x mes 2). Valor de 0 a 1.
BARRAS = r"""
    const N = Q.barras.length;
    console.assert(N >= 2 && N <= 4, `[${ID}] barras: 2 a 4`);
    const LADO = 0.62, PASSO = N <= 3 ? 1.4 : 1.1, ALT = 2.0;
    console.assert(PASSO - LADO * 1.42 >= 0.03, `[${ID}] barras se encostam`);  // folga mesmo se girar
    const cor = (i) => i === N - 1 ? [LAR, "#b84700"] : i % 2 ? ["#3a3734", "#24221f"] : ["#ece8e2", "#cfc8bd"];
    let ant = 0;
    const bs = Q.barras.map((q, i) => {
      const t = K.momento(C, typeof q.em === "string" ? { palavra: q.em, depois: ant } : q.em, ENTRA + 0.3 + 0.9 * i); ant = t;
      const h = ALT * Math.max(0.15, Math.min(1, q.valor));
      const b = K.placa({ largura: LADO, altura: h, profundidade: LADO, raio: 0.06, chanfro: 0.03, cor: cor(i)[0], lados: cor(i)[1], rugosidade: 0.4, verniz: 0.5 });
      // placa do motor ja tem a base em y 0: escala em y cresce do chao pra cima
      P.cena.add(b);
      return { b, t, h, x: (i - (N - 1) / 2) * PASSO };
    });
    const sb = P.sombraDeContato({ largura: N * PASSO + 0.6, profundidade: 1.4, forca: 0.45 });
    const rot = P.rotulos(Q.barras.map((q, i) => ROT(q.rotulo, "cima", i === N - 1)));
    const alvo = [0, ALT * 0.45, 0];
    const dist = P.distanciaQueCabe(new THREE.Box3(new THREE.Vector3(-N * PASSO / 2, 0, -0.6), new THREE.Vector3(N * PASSO / 2, ALT + 0.4, 0.6)), { alvo, azim: 0, elev: 14 }, 1.1);
    return (t) => {
      for (const { b, t: tb, x } of bs) { const k = K.trecho(t, tb, 0.8, K.freia); b.position.set(x, 0, 0); b.scale.set(1, Math.max(0.001, k), 1); b.visible = t >= tb; }
      sb.colocar(0, 0, 0, 1, 0);
      P.orbita({ alvo, dist, azim: K.mistura(-16, 14, K.trecho(t, 0, DUR)), elev: 14 });
      rot.atualizar(bs.map(({ t: tb, h, x }) => ({ ponto: [x, h * K.trecho(t, tb, 0.8, K.freia), 0], opacidade: K.trecho(t, tb + 0.6, 0.3) })));
    };
"""

# 5. escada: 2 a 4 degraus (etapas no tempo: mes 1, mes 2...); o boneco sobe um degrau por palavra, pulando em arco
ESCADA = r"""
    const N = Q.degraus.length;
    console.assert(N >= 2 && N <= 4, `[${ID}] escada: 2 a 4 degraus`);
    const LARG = 1.0, PROF = 1.2, DEG = 0.35;
    const cor = (i) => i === N - 1 ? [LAR, "#b84700"] : i % 2 ? ["#3a3734", "#24221f"] : ["#ece8e2", "#cfc8bd"];
    let ant = 0;
    const ds = Q.degraus.map((q, i) => {
      const t = K.momento(C, typeof q.em === "string" ? { palavra: q.em, depois: ant } : q.em, ENTRA + 0.2 + 1.2 * i); ant = t;
      const h = DEG * (i + 1);
      const d = K.placa({ largura: LARG, altura: h, profundidade: PROF, raio: 0.05, chanfro: 0.02, cor: cor(i)[0], lados: cor(i)[1], rugosidade: 0.4, verniz: 0.5 });
      d.position.set((i - (N - 1) / 2) * LARG, 0, 0); P.cena.add(d);
      return { t, h, x: (i - (N - 1) / 2) * LARG };
    });
    // boneco: corpo r 0,14 (cabe no degrau de 1,0 com folga) e cabeca em cima
    const bon = new THREE.Group();
    const corpo = K.cilindro({ raio: 0.14, altura: 0.36, cor: "#3a3734", rugosidade: 0.4, verniz: 0.5 }); bon.add(corpo);
    const cab = new THREE.Mesh(new THREE.SphereGeometry(0.12, 32, 24), K.material("#3a3734", { rugosidade: 0.4, verniz: 0.5 })); cab.position.y = 0.5; cab.castShadow = true; bon.add(cab);
    P.cena.add(bon);
    const sb = P.sombraDeContato({ largura: N * LARG + 0.6, profundidade: PROF + 0.4, forca: 0.45 });
    const rot = P.rotulos(Q.degraus.map((q, i) => ROT(q.rotulo, "cima", i === N - 1)));
    const alvo = [0, DEG * N * 0.55, 0];
    const dist = P.distanciaQueCabe(new THREE.Box3(new THREE.Vector3(-N * LARG / 2, 0, -PROF / 2), new THREE.Vector3(N * LARG / 2, DEG * N + 0.9, PROF / 2)), { alvo, azim: 0, elev: 18 }, 1.08);
    const PULO = 0.55;
    return (t) => {
      // degrau em que ele esta e o pulo pro proximo (arco de 0,45 acima: o pe nunca entra no degrau de cima)
      let i = 0; while (i + 1 < N && t >= ds[i + 1].t) i++;
      const prox = ds[i + 1], k = prox ? K.trecho(t, prox.t - PULO, PULO, K.suave) : 0;
      const a = ds[i], b = prox && k > 0 ? prox : a;
      bon.position.set(K.mistura(a.x, b.x, k), K.mistura(a.h, b.h, k) + 0.45 * Math.sin(Math.PI * k), 0);
      bon.visible = t >= ds[0].t;
      sb.colocar(0, 0, 0, 1, 0);
      P.orbita({ alvo, dist, azim: K.mistura(-28, 10, K.trecho(t, 0, DUR)), elev: 18 });
      rot.atualizar(ds.map((d, j) => ({ ponto: [d.x, d.h + 0.75, 0], opacidade: K.trecho(t, d.t, 0.3) * (j === i || j === N - 1 ? 1 : 0.0) })));
    };
"""

TIPOS = {'funil': FUNIL, 'piramide': PIRAMIDE, 'pilhas': PILHAS, 'barras': BARRAS, 'escada': ESCADA}

# exemplo de cada tipo (o que o config de um video passa em "cenas3d"; "em" = palavra da fala, numero = segundos da cena)
EXEMPLOS = {
    'funil': dict(titulo='Tudo passa pela *aprovação* dele', entra='tudo', passa='aprova', gargalo='limitador',
                  rotulos=['Tarefas da empresa', 'Aprovação do dono', 'Gargalo']),
    'piramide': dict(titulo='Cada um no *seu lugar*', niveis=[
        dict(rotulo='Operacional · consultores', placa='operacional', gente=7, gente_em='consultor'),
        dict(rotulo='Tático · supervisor', placa='operacional', gente=2, gente_em='supervisor'),
        dict(rotulo='Estratégico · dono', placa='estrat', gente=1, gente_em='dono')]),
    'pilhas': dict(titulo='Lucro, não *faturamento*', a=dict(rotulo='Faturamento', n=16, em=0.1), b=dict(rotulo='Lucro', n=5, em='lucro'), zoom='fatura'),
    'barras': dict(titulo='Meta de *vendas*', barras=[dict(rotulo='Mês 1 · 15', valor=0.6, em='primeiro'), dict(rotulo='Mês 2 · 25', valor=1.0, em='segundo')]),
    'escada': dict(titulo='O consultor *sobe* assim', degraus=[dict(rotulo='Mês 1', em='primeiro'), dict(rotulo='Mês 2', em='segundo'), dict(rotulo='Solto', em='solt')]),
}

def escrever(P, cid, tipo, dur, q, destaque=None):
    """Escreve compositions/cenas/<cid>.html e confere o JS no node (erro de JS some calado no render)."""
    import html as _h, json as _j, re as _re
    tit = _re.sub(r'\*(.+?)\*', r'<em>\1</em>', _h.escape(q.get('titulo', '')))
    h = CASCA
    for a, b in (('@CORPO@', TIPOS[tipo]), ('@ID@', cid), ('@DUR@', f'{dur:.2f}'), ('@TIT@', tit), ('@LAR@', destaque or LAR),
                 ('@FUNDO@', FUNDO), ('@AREA@', str(AREA)), ('@TT@', str(TITULO_Y)), ('@Q@', _j.dumps(q, ensure_ascii=False))):
        h = h.replace(a, b)
    d = destaque or LAR   # lateral do bloco de destaque: a propria cor escurecida (18/12/2026, Bruno em azul saia com lado laranja)
    h = h.replace('#b84700', '#' + ''.join(f'{int(int(d[i:i + 2], 16) * 0.72):02x}' for i in (1, 3, 5)))
    open(f'{P}/compositions/cenas/{cid}.html', 'w').write(h)
    js = h[h.index('<script>') + 8:h.index('</script>')]
    r = subprocess.run(['node', '--check', '--input-type=module'], input=js, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'ERRO de JS em {cid}: ' + next((l for l in r.stderr.splitlines() if 'Error' in l), r.stderr[-200:]))

if __name__ == '__main__':
    # uso: cenas3d_estudio.py <PROJ> <cenas.json> [--destaque '#cor']   cenas.json = [{"id","tipo","dur", ...parametros}]
    #      cenas3d_estudio.py <PROJ> --exemplos                         escreve uma cena de cada tipo (5 s) pra testar
    import json
    a = sys.argv[1:]; P = a.pop(0); dest = None
    if '--destaque' in a:
        i = a.index('--destaque'); dest = a[i + 1]; del a[i:i + 2]
    lista = [dict(id=f's3d_{k}', tipo=k, dur=6.0, **v) for k, v in EXEMPLOS.items()] if a[0] == '--exemplos' else json.load(open(a[0]))
    for c in lista:
        q = {k: v for k, v in c.items() if k not in ('id', 'tipo', 'dur')}
        escrever(P, c['id'], c['tipo'], float(c['dur']), q, dest)
        print('escrita', c['id'], c['tipo'])
