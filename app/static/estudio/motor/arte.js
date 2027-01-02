/* ARTE COM IA: o fundo de cada cena é uma ilustração feita por IA no OpenRouter; você, o elenco, os objetos e as letras entram
   por cima como figurinhas de papel. Sem a ilustração (na prévia do painel), entra o cenário de papel.
     C.imagem     a ilustração da cena
     C.quadrosIA  { pasta, n, qps }: um vídeo curto da IA, quadro a quadro
     C.soFundo    a IA já desenhou os personagens: o elenco de papel não entra nessa cena */
(() => {
  const { LOOKS, FUNDO, nova, pr, textura, W, H, CHAO } = Papel, { max, min, sin: sen, floor, PI } = Math, { E, por, gorda, vinheta, TAU } = Papel.pele;

  // só ficam na memória as ilustrações que a cena usa (no navegador, as de algumas cenas: Papel.guardaFotos)
  const FOTO = new Map(); let vez = 0;
  const busca = async arqs => { await Promise.all([...new Set(arqs)].map(async a => { const f = FOTO.get(a); if (f) { f.vez = vez; if (f.p) await f.p; return; } const n = { vez, im: null }; FOTO.set(a, n); n.p = Papel.lerFoto(a).then(im => { n.im = im; n.p = null; }, () => { n.p = null; }); await n.p; })); };
  const pega = a => { const f = FOTO.get(a); if (f) { f.vez = vez; return f.im; } busca([a]); return null; };
  const limpa = () => { for (const [a, f] of FOTO) if (f.vez < vez - (Papel.guardaFotos || 1)) FOTO.delete(a); };
  // o vídeo da IA vai e volta para cobrir a cena; só o quadro da vez fica na memória
  const quadroIA = (C, t) => { const q = C.quadrosIA, volta = max(1, q.n * 2 - 2), k = floor(max(0, t) * (q.qps || 24)) % volta; return `${q.pasta}/${String((k < q.n ? k : volta - k) + 1).padStart(4, '0')}.jpg`; };
  const antes = async (C, t) => { if (!C.quadrosIA) return; const a = quadroIA(C, t); if (C.qAtual === a) return; await busca([a]); if (C.qAtual) FOTO.delete(C.qAtual); C.qAtual = a; };

  const ar = (() => { let c; return () => c ??= (() => { const [k, g] = nova(40, 40), q = g.createRadialGradient(20, 20, 0, 20, 20, 20); q.addColorStop(0, 'rgba(255,246,214,.95)'); q.addColorStop(.4, 'rgba(255,236,190,.4)'); q.addColorStop(1, 'rgba(255,236,190,0)'); g.fillStyle = q; g.fillRect(0, 0, 40, 40); return k; })(); })();
  function fundo(n, sem, C) {
    if (!C.imagem && !C.quadrosIA) return LOOKS.papel.fundo(n, sem, C);
    const D = FUNDO[n] || FUNDO.estudio || {}, vira = (C.trocas = (C.trocas ?? -1) + 1) % 2, lado = (sem + vira) % 2 ? 1 : -1; // duas trocas de lugar na mesma cena: a ilustração volta espelhada
    return {
      def: { ceu: D.ceu || ['#F7EBD2'], som: D.som || null },
      tras(x, t, T, cam) {
        const im = C.quadrosIA && pega(quadroIA(C, t)) || C.imagem && pega(C.imagem); x.fillStyle = '#2A2140'; x.fillRect(0, 0, W, H); if (!im) return;
        const video = !!C.quadrosIA, z = video ? 1.02 : 1.04 + min(.1, t * .012), e = max(W / im.width, H / im.height) * z, l = im.width * e, a = im.height * e, anda = video ? 0 : lado * sen(min(1, t / 9) * PI / 2) * (l - W) * .46;
        x.save(); if (!C.soFundo) cam(.3); x.translate(W / 2 + anda, H / 2); x.scale(vira ? -1 : 1, 1); x.drawImage(im, -l / 2, -a / 2, l, a); x.restore();
      },
      frente(x, t, T, cam) { x.save(); cam(1.1); x.globalCompositeOperation = 'lighter'; for (let i = 0; i < 16; i++) { const q = (T * (.012 + pr(i, 1) * .02) + pr(i, 2)) % 1, r = 4 + pr(i, 4) * 12; x.globalAlpha = sen(q * PI) * .3; x.drawImage(ar(), pr(i, 3) * 860 - 70 + sen(T * .4 + i) * 40 - r, 1160 - q * 1200 - r, r * 2, r * 2); } x.restore(); }
    };
  }

  Papel.visual('ia', {
    fonte: 'Bungee', escLetra: .84, corpo: 'Baloo 2', margem: 18, adesivo: 1, mapa: c => c,
    cores: { tinta: '#2B1E3F', folha: '#FFFDF7', verm: '#E2503F', azul: '#3558C8', verde: '#2F9466', ama: '#FFC83D', roxo: '#8448C9', raio: 18, estrela: '#FFC83D', trilho: '#E9E2F3', conversa: '#EAF0FF', titulo: [['#FFFFFF', '#3558C8'], ['#FFC83D', '#3B2350']] },
    fitas: { v: ['#E2503F', '#FFFFFF'], a: ['#3558C8', '#FFFFFF'], g: ['#2F9466', '#FFFFFF'], b: ['#FFFDF7', '#2B1E3F'], y: ['#FFC83D', '#2B1E3F'], r: ['#8448C9', '#FFFFFF'] },
    legenda: { tam: 47, cor: '#FFFFFF', forte: '#FFD452', borda: '#2B1E3F', larg: 15, sombra: ['rgba(20,8,40,.5)', 0, 5, 8] },
    // figurinha: a folha branca sobra em volta da figura inteira
    peca: ({ c, w, h, e, plano }) => { if (plano) return; const b = gorda(5, { c, w, h }, 5.4 * e, '#FFFFFF', 14), [d, g] = nova(w, h); por(g, b); return d; },
    camada(o) { const s = min(1, o.s), e = E(); textura(o.c, o.g, (o.plano === 1 ? 1.5 : .8) * e, o.ox, o.oy); o.x.save(); if (s) { o.x.shadowColor = `rgba(24,10,48,${.2 + .22 * s})`; o.x.shadowBlur = 8 * max(.35, s) * e; o.x.shadowOffsetY = 3.4 * s * e; } por(o.x, o); o.x.restore(); },
    parte(x, f) { x.lineJoin = x.lineCap = 'round'; if (Papel.estado().CONTORNO) { x.strokeStyle = '#FFFFFF'; x.lineWidth = 12; f(d => x.stroke(d)); return; } x.strokeStyle = 'rgba(24,10,48,.22)'; x.lineWidth = 3.4; f(d => x.stroke(d)); f((d, k) => { x.fillStyle = Papel.pano(k); x.fill(d); }); },
    sombraChao: (x, w, a, y) => { x.fillStyle = `rgba(20,8,40,${a * 1.7})`; x.beginPath(); x.ellipse(0, y, w * 1.05, w * .14, 0, 0, TAU); x.fill(); },
    acaba(x) { x.drawImage(vinheta('18,6,40', .5), 0, 0, W, H); }
  }, { fundo, antes, carrega: async C => { vez++; limpa(); C.trocas = undefined; const L = [C.imagem, C.quadrosIA && quadroIA(C, 0)].filter(Boolean); if (L.length) await busca(L); } });
})();
