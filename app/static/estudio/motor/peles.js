/* PELES: o mesmo desenho com outro acabamento. Uma pele diz como cada cor vira outra (mapa), como cada camada de uma peça
   é terminada (camada), como ficam braços e pernas (parte), o céu, as letras e o que vai por cima de tudo (acaba).
   Quase todo o trabalho acontece uma vez só, quando a peça é montada; na hora de filmar o quadro continua leve para a VM.
   Aqui ficam as ferramentas; os visuais estão em visuais.js. */
Papel.pele = (() => {
  const { nova, mix, lim, pr, sorteio, W, H, CHAO } = Papel, { sin: sen, cos, abs, max, min, PI, round, floor, ceil, hypot } = Math, TAU = PI * 2, E = () => Papel.escala();

  // ---------- cores ----------
  const NOMES = { white: [255, 255, 255, 1], black: [0, 0, 0, 1], transparent: [0, 0, 0, 0] };
  function ler(c) { // "#rgb", "#rrggbb(aa)", "rgb()", "rgba()" -> [r, g, b, a]
    if (NOMES[c]) return NOMES[c]; if (c[0] === '#') { if (c.length < 7) c = '#' + [...c.slice(1)].map(v => v + v).join(''); const n = parseInt(c.slice(1, 7), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255, c.length > 7 ? parseInt(c.slice(7, 9), 16) / 255 : 1]; }
    const m = c.match(/[\d.]+/g); return m ? [+m[0], +m[1], +m[2], m[3] == null ? 1 : +m[3]] : [0, 0, 0, 1];
  }
  const texto = ([r, g, b, a = 1]) => `rgba(${round(lim(r, 0, 255))},${round(lim(g, 0, 255))},${round(lim(b, 0, 255))},${+lim(a).toFixed(3)})`;
  const hsl = ([r, g, b]) => { r /= 255; g /= 255; b /= 255; const M = max(r, g, b), m = min(r, g, b), l = (M + m) / 2, d = M - m; if (d < .004) return [0, 0, l]; const s = d / (1 - abs(2 * l - 1)), h = M === r ? ((g - b) / d + 6) % 6 : M === g ? (b - r) / d + 2 : (r - g) / d + 4; return [h * 60, min(1, s), l]; };
  const deHsl = (h, s, l) => { const f = n => { const k = (n + h / 30) % 12; return (l - s * min(l, 1 - l) * max(-1, min(k - 3, 9 - k, 1))) * 255; }; return [f(0), f(8), f(4)]; };
  const lum = ([r, g, b]) => (r * .3 + g * .59 + b * .11) / 255, junta = (a, b, k) => [0, 1, 2].map(i => mix(a[i], b[i], k));
  const degrade = (P, v) => { const n = P.length - 1, i = min(n - 1, floor(lim(v) * n)); return junta(P[i], P[i + 1], lim(v) * n - i); }; // passeia por uma lista de cores
  // fn([r,g,b], tipo, plano, texto original) -> [r,g,b] ou [r,g,b,a]; troca: cores com destino certo (a tinta do rosto, por exemplo).
  // nas letras e nos quadros (plano 2) as cores já são as do visual e ficam como estão, a não ser com `letras`
  const mapa = (fn, troca = {}, letras = 0) => { const M = new Map(); return (c, tipo = 'f') => { const pl = Papel.estado().PLANO; if (pl === 2 && !letras) return c; const k = c + tipo + pl; let r = M.get(k); if (r) return r; if (troca[c]) r = troca[c]; else { const v = ler(c), q = fn(v, tipo, pl, c); r = texto([q[0], q[1], q[2], q[3] ?? v[3]]); } if (M.size > 4000) M.clear(); M.set(k, r); return r; }; };
  const perto = (L, v) => { let b = L[0], m = 1e9; for (const q of L) { const d = (q[0] - v[0]) ** 2 * .3 + (q[1] - v[1]) ** 2 * .59 + (q[2] - v[2]) ** 2 * .11; if (d < m) { m = d; b = q; } } return b; };

  // ---------- folhas de rascunho: sempre as mesmas, para não encher a memória ----------
  const T = [], exata = globalThis.SERVIDOR, rasc = (i, w, h) => { let t = T[i]; if (!t || (exata ? t.c.width !== w || t.c.height !== h : t.c.width < w || t.c.height < h)) { const [c, g] = exata ? nova(w, h) : nova(max(w, t ? t.c.width : 64), max(h, t ? t.c.height : 64)); t = T[i] = { c, g }; } const g = t.g; g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, w, h); t.w = w; t.h = h; return t; };
  const por = (g, t, dx = 0, dy = 0) => g.drawImage(t.c, 0, 0, t.w, t.h, dx, dy, t.w, t.h);
  const pinta = (t, cor, modo = 'source-in', a = 1) => { t.g.globalCompositeOperation = modo; t.g.globalAlpha = a; t.g.fillStyle = cor; t.g.fillRect(0, 0, t.w, t.h); t.g.globalCompositeOperation = 'source-over'; t.g.globalAlpha = 1; return t; };
  const gorda = (i, o, r, cor, n = 12) => { const t = rasc(i, o.w, o.h); for (let k = 0; k < n; k++) por(t.g, o, cos(k / n * TAU) * r, sen(k / n * TAU) * r); por(t.g, o); return cor ? pinta(t, cor) : t; }; // a silhueta engordada
  const magra = (i, o, r, n = 8) => { const t = rasc(i, o.w, o.h); por(t.g, o); t.g.globalCompositeOperation = 'destination-in'; for (let k = 0; k < n; k++) por(t.g, o, cos(k / n * TAU) * r, sen(k / n * TAU) * r); t.g.globalCompositeOperation = 'source-over'; return t; }; // a silhueta sem a beirada
  const beira = (i, o, dx, dy) => { const t = rasc(i, o.w, o.h); por(t.g, o); t.g.globalCompositeOperation = 'destination-out'; por(t.g, o, -dx, -dy); t.g.globalCompositeOperation = 'source-over'; return t; }; // só a faixa do lado (dx, dy)
  const borrao = (x, t, r, a = 1, modo = 'source-over') => { const k = 1 / max(2, r / 2.2), b = rasc(9, max(1, ceil(t.w * k)), max(1, ceil(t.h * k))); b.g.imageSmoothingEnabled = true; b.g.imageSmoothingQuality = 'high'; b.g.drawImage(t.c, 0, 0, t.w, t.h, 0, 0, b.w, b.h); x.save(); x.globalAlpha = a; x.globalCompositeOperation = modo; x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; for (const [u, v] of [[0, 0], [r * .5, 0], [-r * .5, 0], [0, r * .5], [0, -r * .5]]) { x.globalAlpha = a * .36; x.drawImage(b.c, 0, 0, b.w, b.h, u, v, t.w, t.h); } x.restore(); }; // borra encolhendo e esticando: funciona em qualquer navegador

  // ---------- estampas que se repetem ----------
  const ESTAMPA = {}, estampa = (nome, tam, fn) => { const k = nome + E(), e = E(); return ESTAMPA[k] ??= (() => { const l = max(2, round(tam * e)), [c, g] = nova(l, l); g.scale(l / tam, l / tam); fn(g, tam); return g.createPattern(c, 'repeat'); })(); };
  const pontos = (cor, p = 6, r = 1.9) => estampa(`pt${cor}${p}/${r}`, p, g => { g.fillStyle = cor; for (const [a, b] of [[0, 0], [p, 0], [0, p], [p, p], [p / 2, p / 2]]) { g.beginPath(); g.arc(a, b, r, 0, TAU); g.fill(); } });
  const riscos = (cor, p = 6, l = 1.5, lado = 1) => estampa(`rs${cor}${p}/${l}/${lado}`, p, g => { g.strokeStyle = cor; g.lineWidth = l; g.beginPath(); for (const d of [-p, 0, p]) { if (lado > 0) { g.moveTo(d - 1, p + 1); g.lineTo(d + p + 1, -1); } else { g.moveTo(d - 1, -1); g.lineTo(d + p + 1, p + 1); } } g.stroke(); });
  const linhas = (cor, p = 4, l = 1) => estampa(`ln${cor}${p}/${l}`, p, g => { g.fillStyle = cor; g.fillRect(0, 0, p, l); });
  const grao = (nome, claro, escuro, a = .2, tam = 128, lado = 1.4) => estampa('gr' + nome, tam, g => { const r = sorteio(31); for (let i = 0; i < tam * tam / (lado * lado) * .5; i++) { g.globalAlpha = r() * a; g.fillStyle = r() < .5 ? claro : escuro; g.fillRect(r() * tam, r() * tam, lado, lado); } });

  // ---------- vidraça: o plano partido em cacos (Voronoi de uma grade tremida) ----------
  function cacos(x0, y0, x1, y1, passo, sem, fn) {
    const A = ceil((x1 - x0) / passo) + 3, B = ceil((y1 - y0) / passo) + 3, P = []; for (let j = 0; j < B; j++) for (let i = 0; i < A; i++) P.push([x0 + (i - 1 + .5 + (pr(i + j * 57 + sem, 1) - .5) * .86) * passo, y0 + (j - 1 + .5 + (pr(i + j * 57 + sem, 2) - .5) * .86) * passo]);
    for (let j = 1; j < B - 1; j++) for (let i = 1; i < A - 1; i++) { const [cx, cy] = P[j * A + i]; let Q = [[cx - passo * 2, cy - passo * 2], [cx + passo * 2, cy - passo * 2], [cx + passo * 2, cy + passo * 2], [cx - passo * 2, cy + passo * 2]];
      for (let v = max(0, j - 2); v <= min(B - 1, j + 2); v++) for (let u = max(0, i - 2); u <= min(A - 1, i + 2); u++) { if (u === i && v === j || !Q.length) continue; const [a, b] = P[v * A + u], nx = a - cx, ny = b - cy, m = (a * a + b * b - cx * cx - cy * cy) / 2, N = []; for (let k = 0; k < Q.length; k++) { const p = Q[k], q = Q[(k + 1) % Q.length], dp = p[0] * nx + p[1] * ny - m, dq = q[0] * nx + q[1] * ny - m; if (dp <= 0) N.push(p); if (dp < 0 !== dq < 0) { const t = dp / (dp - dq); N.push([mix(p[0], q[0], t), mix(p[1], q[1], t)]); } } Q = N; }
      if (Q.length > 2) fn(Q, cx, cy, i + j * 57); }
  }
  const forma = Q => { const p = new Path2D(); Q.forEach(([a, b], i) => i ? p.lineTo(a, b) : p.moveTo(a, b)); p.closePath(); return p; };
  // raios saindo de um ponto
  const raios = (cx, cy, R, n, giro = 0, larg = .5) => { const p = new Path2D(); for (let i = 0; i < n; i++) { const a = giro + i / n * TAU, b = a + TAU / n * larg; p.moveTo(cx, cy); p.lineTo(cx + cos(a) * R, cy + sen(a) * R); p.lineTo(cx + cos(b) * R, cy + sen(b) * R); p.closePath(); } return p; };

  // ---------- braços, pernas e pés: contorno e cor lisa, desenhados a cada quadro ----------
  const comTraco = (cor, larg, extra) => (x, forma) => { x.lineJoin = x.lineCap = 'round'; x.strokeStyle = cor; x.lineWidth = larg * 2; forma(d => x.stroke(d)); forma((d, k) => { x.fillStyle = Papel.pano(k); x.fill(d); if (extra) extra(x, d, k); }); };
  // morros e chão: uma estampa por dentro e o traço na beirada de cima
  const morroDe = (o, larg, cor, fn) => { const g = o.g, e = E(); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-atop'; if (fn) fn(g); g.globalAlpha = 1; if (larg) { const b = beira(1, o, 0, -larg * e); por(g, cor ? pinta(b, cor) : b); } g.restore(); };
  const guarda = {}, unica = (nome, fn) => { const k = nome + '@' + E(); return guarda[k] ??= fn(); }; // peças grandes feitas uma vez só
  // vinheta: o escurecido das bordas, guardado pequeno e esticado
  const vinheta = (cor, forca, raio = 226) => unica(`vin${cor}${forca}${raio}`, () => { const [c, g] = nova(180, 320), q = g.createRadialGradient(90, 148, 60, 90, 160, raio); q.addColorStop(0, `rgba(${cor},0)`); q.addColorStop(1, `rgba(${cor},${forca})`); g.fillStyle = q; g.fillRect(0, 0, 180, 320); return c; });
  return { E, ler, texto, hsl, deHsl, lum, junta, degrade, mapa, perto, rasc, por, pinta, gorda, magra, beira, borrao, estampa, pontos, riscos, linhas, grao, cacos, forma, raios, comTraco, morroDe, unica, vinheta, TAU, W, H, CHAO };
})();
