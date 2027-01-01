/* 3D: os mesmos roteiros contados com peças fotografadas em 3D (feitas no ateliê: atelie3d/).
   Três visuais usam estas peças:
     3d      Estúdio 3D: brilhante e colorido
     cinema  Cinema: pintura, luz quente de um lado e fria do outro, letras de filme
     ia      3D com IA: igual ao 3d, mas o cenário de cada cena vem de uma imagem ou vídeo feito por IA
   Quando uma peça não existe em 3D, entra a versão desenhada, com acabamento liso. */
(() => {
  const { W, H, CHAO, LOOKS, GENTE, GRUPO, COISA, FUNDO, FX, recorte, poePapel: poe, mola, lim, mix, sua, sai, pr, hash, nova, receita, fazCoisa, tom, linhas } = Papel;
  const { max, min, abs, floor, round, sin, cos, sqrt, PI } = Math, E = () => Papel.escala();
  let MAPA = { david: null, pecas: {}, elenco: {}, cenarios: {} }, lido = false;

  // ---------- fotos: só ficam na memória as que a cena usa (no navegador, as de algumas cenas: Papel.guardaFotos) ----------
  const FOTO = new Map(), PRESAS = new Set(); let vez = 0;
  const pega = arq => { const f = FOTO.get(arq); if (f) { f.vez = vez; return f.im; } busca([arq]); return null; }; // saiu da memória: busca de novo
  const busca = async arqs => { await Promise.all([...new Set(arqs)].map(async a => { const f = FOTO.get(a); if (f) { f.vez = vez; if (f.p) await f.p; return; } const n = { vez, im: null }; FOTO.set(a, n); n.p = Papel.lerFoto(a).then(im => { n.im = im; n.p = null; }, () => { n.p = null; n.ruim = true; }); await n.p; })); };
  const limpa = () => { for (const [a, f] of FOTO) if (f.vez < vez - (Papel.guardaFotos || 1) && !PRESAS.has(a)) FOTO.delete(a); };
  const pasta = C => C && C.look === 'cinema' ? '3d/pintura/' : '3d/';

  // ---------- quem é parecido com quem ----------
  // o elenco de papel é bem maior que o fotografado: para cada pessoa vale o boneco mais parecido, comparando a receita com a ficha
  const IGUAL = { adao2: 'adao', eva2: 'eva', davi: 'davizinho', caim: 'povo8', pascal: 'newton', influencer: 'moca', cozinheira: 'mamae', vovo: 'vovo_f', vovozinho: 'vovo_m', menina_hoje: 'menina', menino_hoje: 'menino', jovem_hoje: 'jovem', jesus_vivo: 'jesus', jesus_rei: 'jesus', jose_egito: 'jose', jose_preso: 'jose', moises2: 'moises', construtor: 'trabalhador', artesao: 'bezalel', anjo: 'anjo', miguel: 'anjo', serafim: 'anjo' };
  const CHAPEU = { pano: 'pano', veu: 'veu', turbante: 'turbante', mitra: 'turbante', coroa: 'coroa', tiara: 'coroa', capacete: 'capacete', nemes: 'nemes', capuz: 'capuz', bone: 'bone', obra: 'obra', capelo: 'capelo', fone: 'headset', chapeu: 'palha' };
  const VESTE = { camisa: 'camiseta', jaleco: 'terno', terno: 'terno', moletom: 'moletom', social: 'social' }, BARBA = { curta: 1, cavanhaque: 1, completo: 1, media: 2, cachos: 2, longa: 3 };
  const FIO = { preto: '#241813', castanho: '#5a3420', marrom: '#5a3420', ruivo: '#a8501f', loiro: '#d9a441', branco: '#f6f3fb', cinza: '#a9a6b4' };
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255), longe = (a, b) => { const p = rgb(a), q = rgb(b); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]); };
  const chapeuDe = r => r.extra.armadura ? 'capacete' : CHAPEU[(r.cabeca.find(c => CHAPEU[c[0]]) || [])[0]] || 0, menor = s => s === 'c' || s === 'f', calvo = c => c === 'calvo' || c === 'careca';
  function diferenca(r, [sexo, hoje, pele, corte, fio, barba, veste, pano, chapeu, unico, corpo]) {
    const h = !!VESTE[r.tipo], ch = chapeuDe(r), a = BARBA[r.barba] || 0, b = BARBA[barba] || 0; let d = unico ? 2.5 : 0;
    if (menor(sexo) !== menor(r.sexo)) d += 9; else if (sexo !== r.sexo) d += menor(sexo) ? 2.5 : 9; if (h !== !!hoje) d += 6;
    d += abs(pele - r.pele) * .45 + longe(FIO[r.cab] || Papel.cor(r.cab), fio) * (ch && ch !== 'headset' ? .5 : 1.5) + longe(Papel.cor(r.roupa), pano) * 1.5;
    if (calvo(corte) !== calvo(r.corte) && !ch) d += .8; d += (!a !== !b ? 1.4 : 0) + abs(a - b) * .3; if (chapeu !== ch) d += ch && chapeu ? .9 : .6; if (h && hoje && VESTE[r.tipo] !== (veste === 'vestido' ? 'camiseta' : veste)) d += .7; if ((corpo || '') !== (r.corpo || '')) d += .55; return d;
  }
  const PAR = new Map(), TURMA = new Map();
  function parecido(n, usados) {
    const E = MAPA.elenco, livre = q => E[q] && !(usados && usados[q] && usados[q] !== n); if (livre(n)) return n; if (/^mascote_/.test(n)) return null; if (livre(IGUAL[n])) return IGUAL[n]; if (!usados && PAR.has(n)) return PAR.get(n);
    let r = null; try { r = receita(GENTE[n] || n); } catch { r = null; } if (!r || (!GENTE[n] && !/^[hmcf][1-5] /.test(n))) return null;
    // coroa, elmo e asas não têm substituto: só serve quem também usa
    const ch = chapeuDe(r), todos = Object.keys(E).filter(q => E[q].ficha && E[q].ficha.length), so = r.extra.asa ? todos.filter(q => q === 'anjo') : ['coroa', 'capacete', 'nemes'].includes(ch) && !menor(r.sexo) ? todos.filter(q => E[q].ficha[8] === ch && (ch !== 'coroa' || E[q].ficha[0] === r.sexo)) : [], L = so.length ? so : todos.filter(q => !['coroa', 'capacete', 'nemes', 'aureola'].includes(E[q].ficha[8]));
    let melhor = L[0] || Object.keys(E)[0] || null, menos = 1e9; for (const q of L) { const d = diferenca(r, E[q].ficha) + (livre(q) ? 0 : 1.6); if (d < menos) { menos = d; melhor = q; } } if (!usados) PAR.set(n, melhor); return melhor;
  }
  // num grupo, cada um é uma pessoa diferente
  function turma(nome) { if (!TURMA.has(nome)) { const usados = {}; TURMA.set(nome, GRUPO[nome].gente.map(n => { const q = parecido(n, usados); if (q) usados[q] ??= n; return q; })); } return TURMA.get(nome); }

  // ---------- apresentador: corpo, cabeça, olhos e boca são fotos separadas ----------
  const CORPO = { parado: 'fala', explica: 'fala', fala: 'fala', anda: 'neutro', corre: 'festa', acena: 'acena', festa: 'festa', danca: 'festa', louvor: 'festa', adora: 'festa', carrega: 'festa', voa: 'festa', abencoa: 'mostra', aponta: 'aponta', apontae: 'apontae', lanca: 'aponta', empurra: 'aponta', cima: 'cima', conta: 'cima', conta1: 'cima', conta2: 'conta2', conta3: 'conta3', conta4: 'conta3', ideia: 'cima', cajadoalto: 'cima', espada: 'cima', mostra: 'mostra', duvida: 'duvida', nega: 'cruza', cansado: 'neutro', triste: 'neutro', chora: 'susto', vergonha: 'susto', tampa: 'susto', cabeca: 'susto', susto: 'susto', medo: 'susto', bravo: 'cruza', briga: 'cruza', cruza: 'cruza', trono: 'cruza', ora: 'ora', joelho: 'ora', curva: 'ora', sente: 'coracao', coracao: 'coracao', abraca: 'coracao', abracae: 'coracao', pensa: 'pensa', cochicha: 'pensa', sentatriste: 'pensa', segura: 'segura', serrote: 'segura', martela: 'segura', martelag: 'segura', escreve: 'le', digita: 'segura', microfone: 'segura', toca: 'segura', rema: 'segura', cajado: 'segura', come: 'segura', bebe: 'segura', oferece: 'oferece', le: 'le', celular: 'celular', grava: 'celular', joinha: 'joinha', dorme: 'neutro', caido: 'neutro', senta: 'neutro' };
  const FALAS = ['fala1', 'fala2', 'fala3', 'fala4'], ITEM = { le: 'biblia_aberta', escreve: 'biblia_aberta', celular: 'celular', grava: 'celular', digita: 'notebook', microfone: 'microfone', segura: 'biblia', oferece: 'biblia', martela: 'martelo', cajado: 'cajado', espada: 'espada' }, SEMITEM = new Set(['toca', 'rema', 'come', 'bebe', 'serrote', 'martelag']);
  const itemDe = (quem, pose) => pose === 'le' && quem && !/^mascote_/.test(quem) && !(MAPA.elenco[quem]?.ficha || [])[1] ? 'pergaminho' : SEMITEM.has(pose) ? null : ITEM[pose];
  const ROSTO = { feliz: ['aberto', 'sorriso'], alegre: ['alegre', 'sorriso'], rindo: ['alegre', 'a'], triste: ['triste', 'triste'], chora: ['triste', 'triste'], bravo: ['serio', 'reta'], serio: ['serio', 'reta'], susto: ['surpreso', 'o'], medo: ['surpreso', 'triste'], dorme: ['fechado', 'fechada'], ora: ['fechado', 'fechada'], louvando: ['fechado', 'sorriso'], pensa: ['cima', 'reta'], amor: ['alegre', 'sorriso'], mau: ['serio', 'sorriso'], cansado: ['meio', 'triste'], confuso: ['cima', 'reta'], esperto: ['meio', 'sorriso'] };
  let ROUPA = 'terno';
  const roupaDe = n => n === 'david_moletom' ? 'moletom' : n === 'david_camiseta' ? 'camiseta' : ROUPA;
  const corpoDe = (roupa, pose, i) => { const c = MAPA.david.corpo; for (const r of [roupa, 'terno']) for (const k of [i, 2, 1, 0]) if (c[`${r}_${pose}_${k}`]) return `${r}_${pose}_${k}`; return null; };

  function apresentador(nome, id, C) {
    const D = MAPA.david, roupa = roupaDe(nome), ALT = 238, k = ALT / (D.pe[1] - D.topo[1]), kc = k * D.pxu / D.cab.pxu, sem = hash(id + nome), base = pasta(C), f0 = sem % 97, px = D.pe[0], py = D.pe[1], py2 = (D.pescoco[1] - py) * k;
    const foto = (x, arq, l, ox, oy, e) => { const im = pega(arq); if (im) x.drawImage(im, (l[0] - ox) * e, (l[1] - oy) * e, l[2] * e, l[3] * e); return !!im; };
    // gestos: pose, quadro (0 começo, 1 meio, 2 fim) e se está trocando
    const gesto = s => {
      const de = CORPO[s.pa] || 'neutro', pa = CORPO[s.pose] || 'neutro', u = s.up; const quadroFala = () => { const T = s.T + f0 * .37, dur = 1.9, j = floor(T / dur), q = T - j * dur; if (!s.falando) return ['neutro', 0]; return [FALAS[(j * 7 + sem) % 4], q < .05 || q > dur - .05 ? 0 : q < .1 || q > dur - .1 ? 1 : abs(q - 1.02) < .07 ? 1 : 2]; };
      const de2 = de === 'fala' ? ['neutro', 0] : [de, 1]; if (u < .035) return de2; if (u < .07) return [de2[0], 0]; if (pa === 'fala') return quadroFala(); if (u < .105) return [pa, 0]; if (u < .15) return [pa, 1]; const b = (s.T * .62 + f0) % 1; return [pa, s.falando && b < .05 ? 1 : 2];
    };
    // a cabeça vira de vez em quando e fica: sempre uma foto só, que desliza um pouco até a próxima (misturar duas deixa o rosto dobrado)
    const alvo = j => { const r = pr(j + f0, 3), r2 = pr(j + f0, 5); return r < .34 ? 0 : (r2 < .5 ? -1 : 1) * (r < .8 ? 8.5 : 17); };
    const giro = s => { const T = s.T + f0, d = 1.55, j = floor(T / d), q = lim((T - j * d) / .17), de = alvo(j - 1), pa = alvo(j), livre = mix(de, pa, sua(q)); let olha = s.olha || 0; const p = CORPO[s.pose]; if (p === 'aponta' || p === 'oferece') olha = .85; else if (p === 'apontae') olha = -.85; if (s.anda > .3) olha = s.vx > 0 ? 1 : -1; if (s.vira) olha *= s.vira; return lim(livre * (1 - min(1, abs(olha) * 1.1)) + olha * 19, -26, 26); };
    const cabeca = (x, gi, s, T, ex) => {
      if (!foto(x, `${base}david/cabeca_${gi}.webp`, D.cabeca[gi], D.cab.pescoco[0], D.cab.pescoco[1], kc)) return; const [ol, bo] = ROSTO[ex] || ROSTO.feliz, c = (s.T * .27 + f0 * .13) % 1; let o = ol; if (o !== 'fechado') { if (c < .009 || (c > .024 && c < .033)) o = 'meio'; else if (c < .024) o = 'fechado'; } if (o === 'aberto' && !s.falando && abs(s.olha || 0) > .55) o = s.olha > 0 ? 'direita' : 'esquerda';
      if (o !== 'aberto' && D.olhos[`${gi}_${o}`]) foto(x, `${base}david/olhos_${gi}_${o}.webp`, D.olhos[`${gi}_${o}`], D.cab.pescoco[0], D.cab.pescoco[1], kc);
      let b = bo; if (s.fala) b = s.visema && s.boca > .1 ? (s.boca < .24 && s.visema !== 'fechada' ? 'i' : s.visema) : s.falando ? 'fechada' : bo; if (b !== 'fechada' && D.boca[`${gi}_${b}`]) foto(x, `${base}david/boca_${gi}_${b}.webp`, D.boca[`${gi}_${b}`], D.cab.pescoco[0], D.cab.pescoco[1], kc);
    };
    return {
      tipo: 'gente', fotos: true, alt: ALT, larg: 104, topo: () => ALT,
      meia: pose => { const p = CORPO[pose] || 'neutro', L = (p === 'fala' ? FALAS : [p]).map(q => D.corpo[corpoDe(roupa, q, 2)]).filter(Boolean); return L.length ? [max(...L.map(l => px - l[0])) * k, max(...L.map(l => l[0] + l[2] - px)) * k] : [70, 70]; },
      desenha(x, s) {
        const T = s.T + f0, deita = s.pose === 'dorme' || s.pose === 'caido' ? lim(s.up * 4) : 0, [pose, q] = gesto(s), arq = corpoDe(roupa, pose, q), l = arq && D.corpo[arq], ph = s.fase, anda = s.anda, resp = sin(T * 2.1) * .006, ex = s.ex || (Papel.POSE[s.pose] ? Papel.POSE[s.pose](T, 9).ex : '') || 'feliz';
        x.save(); if (deita) { x.translate(0, -30 * deita); x.rotate(-PI / 2 * deita * (s.dir || 1)); x.translate(0, 138 * deita); }
        x.translate(0, (anda ? -abs(sin(ph)) * 10 * anda : 0) + (pose === 'festa' && s.up > .2 ? -abs(sin(T * 6.2)) * 9 : 0)); x.rotate((anda ? sin(ph) * .06 * anda + (s.vx > 0 ? .035 : -.035) * anda : 0) + sin(T * 1.15) * .008 + (s.falando ? sin(T * 2.7) * .008 : 0)); const est = s.up < .3 && s.up > .03 ? sin(lim((s.up - .03) / .27) * PI) * .035 : 0; x.scale(1 - resp - est * .6, 1 + resp + est);
        if (l) foto(x, `${base}david/${arq}.webp`, l, px, py, k);
        const mao = l && l.length > 4 && q === 2 ? [(l[4] - px) * k, (l[5] - py) * k] : null, it = s.item || (SEMITEM.has(s.pose) ? null : ITEM[s.pose]), poeItem = () => { const I = it && s.itens[it]; if (!I || !mao && s.up < .12) return; const m = mao || [0, -104], e = lim(s.up * 6, .01, 1), lado = I.gira && Math.abs(m[0]) < 30; x.save(); x.translate(m[0] + (lado ? 46 : 0), m[1] + sin(T * 2.3) * 1.2); x.scale(e, e); x.rotate(sin(T * 1.7) * .02 + (lado ? .32 : 0)); I(x, s); x.restore(); };
        const tras = it && !mao && (pose === 'festa' || pose === 'cima'); if (tras) poeItem();
        // cabeça
        const g = giro(s), G = D.cab.giros; let i = 0; while (i < 5 && G[i + 1] <= g) i++; const w = lim((g - G[i]) / (G[i + 1] - G[i])), n = s.falando ? sin(T * 5.3) * 1.1 + sin(T * 3.1 + 1) * 1.2 : 0;
        x.save(); x.translate(0, py2 + 1 + (s.falando ? sin(T * 7.1) * .5 : 0) + (ex === 'triste' || ex === 'cansado' || ex === 'ora' ? 2 : 0)); x.rotate((sin(T * 1.3 + 2) * 1.5 + n + (ex === 'triste' || ex === 'cansado' ? 6 : ex === 'pensa' || ex === 'confuso' ? -5 : 0)) * PI / 180);
        const j = w < .5 ? i : i + 1; x.translate((g - G[j]) * .2, 0); cabeca(x, j, s, T, ex); x.restore();
        if (!tras) poeItem(); x.restore();
      }
    };
  }

  // ---------- elenco: uma foto por pose, com remendos de rosto ----------
  const GESTO = { ora: 'ora', joelho: 'ora', curva: 'ora', dorme: 'ora', sente: 'ora', coracao: 'ora', festa: 'festa', louvor: 'festa', adora: 'festa', danca: 'festa', carrega: 'festa', susto: 'festa', cima: 'festa', acena: 'festa', voa: 'festa', cajadoalto: 'festa', parado: 'parado', triste: 'parado', cansado: 'parado', caido: 'parado', senta: 'parado', trono: 'parado', anda: 'parado', le: 'ora', segura: 'ora', cruza: 'parado', medo: 'ora', chora: 'ora', sentatriste: 'parado', celular: 'gesto', digita: 'ora' };
  const JATEM = new Set(['parado', 'gesto']), ACIMA = new Set(['carrega', 'cima']); // nessas poses a foto já traz o objeto de cada um; e nestas ele vai por cima da cabeça
  function doElenco(nome, id, C, quem) {
    const n = quem || parecido(nome), D = n && MAPA.elenco[n]; if (!D) return null; const k = 200 / (2.2 * D.pxu) * (D.esc || 1), base = pasta(C), f0 = hash(id + nome) % 89, alt = 200 / 2.2 * (D.topo || 2.2) * (D.esc || 1), u = 200 / 2.2 * (D.esc || 1);
    const foto = (x, q) => { const l = D.poses[q] || D.caras[q], im = l && pega(`${base}elenco/${n}.${q}.webp`); if (im) x.drawImage(im, (l[0] - D.pe[0]) * k, (l[1] - D.pe[1]) * k, l[2] * k, l[3] * k); return !!im; };
    return {
      tipo: 'gente', fotos: true, alt, larg: 96 * (D.esc || 1), r: { menino: (D.esc || 1) < .9 }, topo: () => alt,
      meia: pose => { const q = GESTO[pose] || 'gesto', l = D.poses[q] || Object.values(D.poses)[0]; return [(D.pe[0] - l[0]) * k, (l[0] + l[2] - D.pe[0]) * k]; }, // quanto a foto ocupa para cada lado
      desenha(x, s) {
        const T = s.T + f0, quer = GESTO[s.pose] || 'gesto', p = D.poses[quer] ? quer : Object.keys(D.poses)[0], deita = s.pose === 'dorme' || s.pose === 'caido' ? lim(s.up * 4) : 0, ph = s.fase, anda = s.anda, ex = s.ex || (Papel.POSE[s.pose] ? Papel.POSE[s.pose](T, 9).ex : '') || 'feliz', resp = sin(T * 2.1) * .007, est = s.up < .32 && s.up > 0 ? sin(lim(s.up / .32) * PI) * .05 : 0, ritmo = s.fala ? sin(T * 5.4) * .022 : sin(T * 1.2) * .012;
        x.save(); if (deita) { x.translate(0, -30 * deita); x.rotate(-PI / 2 * deita * (s.dir || 1)); x.translate(0, 112 * deita); }
        x.translate(0, (anda ? -abs(sin(ph)) * 11 * anda : 0) + (s.pose === 'festa' || s.pose === 'danca' ? -abs(sin(T * 6.2)) * 11 : 0) + (s.pose === 'martela' || s.pose === 'martelag' ? -abs(sin(T * 6)) * 5 : 0)); x.rotate((anda ? sin(ph) * .07 * anda + (s.vx > 0 ? .04 : -.04) * anda : 0) + ritmo + (ex === 'triste' || ex === 'cansado' ? .05 : 0) + (s.pose === 'medo' ? sin(T * 34) * .012 : 0)); x.scale(1 - resp - est * .6, 1 + resp + est);
        if (s.vira === -1) x.scale(-1, 1); foto(x, p); const c = (s.T * .29 + f0 * .17) % 1, fecha = c < .035 || ['ora', 'dorme', 'louvando'].includes(ex); if (['triste', 'chora', 'medo', 'cansado'].includes(ex) && D.caras[p + '.triste']) foto(x, p + '.triste'); else if (fecha && D.caras[p + '.pisca']) foto(x, p + '.pisca'); if (s.fala && s.boca > .22 && D.caras[p + '.fala']) foto(x, p + '.fala');
        const it = s.item || (JATEM.has(p) && (D.tem || []).includes(itemDe(n, s.pose)) ? null : itemDe(n, s.pose)), I = it && s.itens[it]; if (I) { const m = D.mao && D.mao[p], [mx, my] = ACIMA.has(s.pose) || !m ? [0, -alt - 4] : [m[0] * u, -m[1] * u]; x.save(); x.translate(mx, my); x.scale(.92, .92); if (I.gira && Math.abs(mx) < 26) { x.translate(I.lado || 0, 0); x.rotate(I.gira); } I(x, s); x.restore(); } x.restore();
      }
    };
  }
  function grupo(nome, id, C) {
    const D = GRUPO[nome], Q = turma(nome), L = D.gente.map((n, i) => ({ b: Q[i] && doElenco(n, id + i, C, Q[i]), x: (D.pos ? D.pos[i][0] : (i - (D.gente.length - 1) / 2) * (D.passo || 58)) * 1.08, y: D.pos ? D.pos[i][1] : (i % 2 ? -26 : 0), f: pr(i, 9) * 5 })).filter(q => q.b); if (!L.length) return null; L.sort((a, b) => a.y - b.y); const larg = max(...L.map(q => abs(q.x))) * 2 + 90, e = D.esc || .82;
    return { tipo: 'grupo', fotos: true, alt: 190, larg, topo: () => 200, meia: () => [-1, 1].map(l => max(...L.map(q => q.x * l)) + 46), desenha(x, s) { for (const q of L) { x.save(); x.translate(q.x, q.y); x.scale(e, e); q.b.desenha(x, { ...s, T: s.T + q.f, fase: s.fase + q.f, item: null, maoCheia: false }); x.restore(); } } };
  }

  // ---------- objetos ----------
  const VIDA = { nuvem: 'flutua', nuvem_dados: 'flutua', pomba: 'flutua', coracao: 'pulsa', curtir: 'pulsa', sino: 'balanca', drone: 'flutua', satelite: 'flutua', anjo: 'flutua', wifi: 'pulsa', raio: 'pulsa', estrela: 'flutua', chat: 'flutua', robo: 'flutua', lampada: 'balanca', escudo: 'flutua', foguete: 'flutua', cadeado: 'balanca', chave: 'balanca', sol: 'gira0', bug: 'treme0' };
  // nomes que usam a foto de outra peça parecida: 'peça: nomes'
  const TROCA = {}; `lampada: ideia lampada_ideia; candeia: lampada; celular: celular_redes smartphone; celular_chat: celular_alerta; notebook: laptop notebook_costas; monitor: computador; globo: planeta globo_terra mapa terra;
    casa: casa3; casab: casab2 casab3; arvore: arvore_fruto arvore_vida; arvore2: carvalho oliveira figueira amendoeira sicomoro; pergaminho: rolo rolinho livro_selado; jarro: jarro_agua vaso_barro; biblia: livro; biblia_aberta: livro_vida; ovelha: ovelha2 cordeiro;
    peixe: peixe2 peixe3; pomba: pomba_ramo; sol: solzinho; estrela: estrela_belem; nuvem: nuvem_ouro nuvem_chao; barco: barquinho; tenda: tenda2 tabernaculo; montanha: monte sinai; uvas: cacho; muro: tijolos muro_torto; babel: torre_babel zigurate; certo: ok; errado: x; cajado: vara;
    cruz: cruz_madeira; despertador: relogio; servidor: rack data_center; fone: headset; impressora: impressao; mesa: carteira; broto: raiz; chat: balao1 balao2 balao3; holofote: holofotes; cipreste: pinheiro pinheiro_neve; leoa: leaozinho; banca: banca2; casa_rocha: casarocha; camera: filmadora; celular_biblia: biblia_app app; tv: telao; bug: joaninha; fogo: brasa chama; pedra: rocha; jumento: jumentinho; predio: predio2 predio_noite predio_noite2; templo: predio_grego;
    coluna: pilar pilar_ouro pilar_azul pilar_verm coluna_egito; tocha: tocha_parede; email: carta; senha: login; espinheiro: espinhos figueira_seca; flor: margarida; pao: paozinho pao_chato; terminal: site; carrinho: loja; passaro: passaro2 pardal`.split(';').forEach(l => { const [q, n] = l.split(':'); n.trim().split(' ').forEach(k => TROCA[k] = q.trim()); });
  const nomePeca = n => MAPA.pecas[TROCA[n]] ? TROCA[n] : MAPA.pecas[n] ? n : null;
  function peca(n, C) {
    const q = nomePeca(n); if (!q) return null; const [w, h, ox, oy, pxu] = MAPA.pecas[q], P = COISA[n], k0 = 200 / 5.017 / pxu, larP = P ? P.cx[2] - P.cx[0] : 0, altP = P ? P.alt ?? -P.cx[1] : 0, k = P && larP > 8 && altP > 8 ? lim(sqrt(larP * altP / (w * h)), k0 * .6, k0 * 1.7) : k0, arq = `${pasta(C)}pecas/${q}.webp`, ceu = P && P.c, dy = ceu ? h / 2 : oy, dx = ceu ? w / 2 : ox;
    return { q, w: w * k, h: h * k, metro: pxu * k, ex: larP ? w * k / larP : 1, ey: altP ? h * k / altP : 1, desenha(x, cx = dx, cy = dy, e = 1) { const im = pega(arq); if (im) x.drawImage(im, -cx * k * e, -cy * k * e, w * k * e, h * k * e); return !!im; }, dx, dy, k };
  }
  // onde a pessoa fica em cima da peça: [x, altura] em metros do modelo e o tamanho dela; sem isso, vale o lugar do papel na proporção da foto
  const MONTA = [[-.1, 1.2, .72], [-.45, 1.2, .62]], ASSENTO = { jumento: MONTA, cavalo: MONTA, cavalo_branco: MONTA, cavalo_fogo: MONTA, vaca: [[-.1, 1.15, .7]], boi: [[-.1, 1.2, .7]], camelo: [[-.06, 1.6, .6]], elefante: [[-.15, 1.4, .6]], ovelha: [[0, 1.3, .7]], trono: [[0, .8, .95]], cama: [[-.2, .66, .8]], sofa: [[0, .6, .9], [-.5, .6, .8], [.5, .6, .8]], cadeira: [[0, .92, .85]], cadeira_gamer: [[0, .95, .85]], carruagem: [[-.3, .8, .72]], carro_fogo: [[-.3, .8, .72]], arvore2: [[.34, 1, .6]], berco: [[0, .9, .8]], altar: [[0, .95, .7]], altar_pedra: [[0, .95, .7]], pedra: [[-.1, 1, .9]] };
  function coisa(n, C) {
    const p = peca(n, C), P = COISA[n] || {}; if (!p) return null; const vida = P.vida || VIDA[p.q], def = { ...P, partes: null, sombra: P.c ? 0 : p.w * .4 };
    def.sobre = p.q === 'arvore2'; if (ASSENTO[p.q]) def.lugares = ASSENTO[p.q].map(([x, z, e]) => [x * p.metro, -z * p.metro, e]); else if (P.lugares) def.lugares = P.lugares.map(([x, y, e]) => [x * p.ex, y * p.ey, e]);
    return { tipo: P.bicho ? 'bicho' : 'coisa', fotos: true, alt: p.h, larg: p.w, def, topo: () => p.h, meia: () => [p.dx * p.k, p.w - p.dx * p.k], desenha(x, s) {
      const T = s.T + (s.sem || 0); x.save(); if (vida === 'flutua') x.translate(0, sin(T * 1.9) * 6 - (P.c ? 0 : 7)); else if (vida === 'balanca') { x.translate(0, -p.h); x.rotate(sin(T * 1.9) * .05); x.translate(0, p.h); } else if (vida === 'pulsa') { const e = 1 + .045 * sin(T * 4.4); x.scale(e, e); }
      if (s.pose === 'balanca') { x.translate(0, sin(T * 1.6) * 7); x.rotate(sin(T * 1.25) * .055); } else if (s.pose === 'treme') x.translate(sin(T * 40) * 3, 0); else if (s.pose === 'pulsa') { const e = 1 + .07 * sin(T * 5); x.scale(e, e); }
      if (P.bicho) { if (s.anda) { x.translate(0, -abs(sin(s.fase)) * 8 * s.anda); x.rotate(sin(s.fase * 2) * .03 * s.anda); } else x.scale(1, 1 + sin(T * 2.2) * .014); if (s.pose === 'pula' || s.pose === 'festa') x.translate(0, -abs(sin(T * 6)) * 24); }
      p.desenha(x); x.restore();
    } };
  }
  const NAMAO = { biblia_aberta: 74, biblia: 58, celular: 66, celular_chat: 66, celular_biblia: 66, notebook: 92, microfone: 66, cajado: 170, espada: 128, martelo: 80, pergaminho: 74, coracao: 60, presente: 66, chave: 60, cadeado: 58, escudo: 84, vela: 62, candeia: 56, caneca: 46, tablet: 72, lanca: 195, remo: 180, bandeira: 190, cetro: 128, tocha: 104, machado: 88, serrote: 92, arco: 124, violao: 124, flauta: 84, caneta: 46, jornal: 84 }, CABO = new Set(['cajado', 'espada', 'lanca', 'remo', 'bandeira', 'cetro', 'tocha', 'machado']);
  function naMao(n, C) { const p = peca(n, C); if (!p) return null; const P = COISA[n], papel = P ? max(P.cx[2] - P.cx[0], P.alt ?? -P.cx[1]) : 100, e = (NAMAO[p.q] || lim(papel * .6, 46, 120)) / max(p.w, p.h), baixo = CABO.has(p.q), f = x => p.desenha(x, p.dx, p.dy * (baixo ? .6 : .5), e); f.gira = baixo ? .55 : 0; f.lado = p.q === 'bandeira' ? 44 : 0; return f; } // o que tem cabo fica inclinado quando as mãos estão no meio do corpo, para não passar na frente do rosto

  // ---------- cenários ----------
  const LUGAR = { dia: 'campo', jardim: 'campo', primavera: 'campo', tarde: 'campo', deserto_noite: 'noite', montes: 'monte', campo_seco: 'deserto', estrada: 'campo', trigal: 'campo', vinha: 'campo', neve: 'monte', belem: 'aldeia', jerusalem: 'aldeia', nova_jerusalem: 'nuvens', ruinas: 'aldeia', mar: 'praia', fundo_mar: 'tempestade', aguas: 'tempestade', rio: 'praia', jordao: 'praia', egito: 'deserto', nilo: 'praia', sinai: 'monte', acampamento: 'deserto', acampamento_noite: 'noite', tabernaculo: 'deserto', jerico: 'aldeia', babilonia: 'palacio', atenas: 'aldeia', roma: 'palacio', mercado: 'aldeia', calvario: 'monte', manha: 'campo', luz: 'nuvens', floresta: 'campo', batalha: 'deserto', obras: 'obra', estadio: 'campo', telhado: 'aldeia', cemiterio: 'noite', ceu: 'nuvens', trono: 'nuvens', cosmos: 'espaco', trevas: 'espaco', papel: 'estudio', festa: 'palacio', casa: 'aldeia', casa_noite: 'noite', sala: 'cafeteria', palacio_egito: 'palacio', palacio_babilonia: 'palacio', templo: 'palacio', templo_gloria: 'nuvens', prisao: 'caverna', cisterna: 'caverna', oficina: 'obra', navio: 'tempestade', estabulo: 'aldeia', igreja_hoje: 'igreja', celula: 'cafeteria', biblioteca: 'sala_aula', laboratorio: 'datacenter', hospital: 'escritorio', cozinha: 'cafeteria', gutenberg_oficina: 'obra', parque: 'campo', codigo_chuva: 'circuito', rede: 'circuito', lua_chao: 'espaco', palco_show: 'estudio', casa_hoje: 'cafeteria', sala_hoje: 'cafeteria', servidores: 'datacenter', matrix: 'circuito', palco: 'estudio', cafe: 'cafeteria', escola: 'sala_aula', rua: 'cidade', computador: 'circuito', culto: 'igreja', internet: 'circuito', lua: 'espaco' };
  const lugarDe = n => MAPA.cenarios[n] ? n : MAPA.cenarios[LUGAR[n]] ? LUGAR[n] : MAPA.cenarios.estudio ? 'estudio' : null;
  // clima de luz de cada cenário: [cor quente, cor fria, força, partículas]
  const CLIMA = { noite: ['#6FA0FF', '#1B2A6B', .5, 'estrela'], espaco: ['#8FA8FF', '#3A1E7A', .5, 'estrela'], cidade_noite: ['#FF9B5E', '#243B9A', .5, 'luz'], tempestade: ['#A9C3E8', '#13233F', .55, ''], caverna: ['#FFB066', '#241A3A', .6, 'poeira'], fornalha: ['#FF7A2E', '#4A1420', .6, 'brasa'], circuito: ['#5DE0FF', '#2A1C7E', .5, 'luz'], datacenter: ['#5DB7FF', '#1D1E63', .5, 'luz'], deserto: ['#FFD08A', '#B9643C', .4, 'poeira'], nuvens: ['#FFF1C9', '#7FA8E8', .4, 'poeira'], igreja: ['#FFD9A0', '#5A3E8E', .45, 'poeira'], praia: ['#FFF0C0', '#4F9FD8', .3, 'poeira'] };
  let AR = null;
  const bolha = (r, k) => { const [c, g] = nova(r * 2, r * 2), q = g.createRadialGradient(r, r, 0, r, r, r); q.addColorStop(0, k); q.addColorStop(.35, k.replace(/[\d.]+\)$/, m => +(parseFloat(m) * .55).toFixed(3) + ')')); q.addColorStop(1, k.replace(/[\d.]+\)$/, '0)')); g.fillStyle = q; g.fillRect(0, 0, r * 2, r * 2); return c; };
  const ar = () => AR ??= { poeira: bolha(16, 'rgba(255,240,205,.9)'), luz: bolha(22, 'rgba(140,210,255,.9)'), estrela: bolha(8, 'rgba(255,255,255,1)'), brasa: bolha(12, 'rgba(255,150,60,1)'), sombra: bolha(64, 'rgba(20,10,50,1)') };
  function fundo(n, sem, C) {
    const k = lugarDe(n), P = FUNDO[n] || FUNDO.estudio || {}, som = typeof P === 'object' ? P.som : null, base = pasta(C), clima = CLIMA[k] || ['#FFE3B0', '#6A4BC0', .32, 'poeira'], cine = C.look === 'cinema', part = clima[3];
    const doVideo = C.look === 'ia' && C.quadrosIA, arqIA = C.look === 'ia' && C.imagem, cheio = C.look === 'ia' && C.soFundo;
    return {
      def: { som: som || null, clima }, nome: k,
      tras(x, t, T, cam) {
        const im = doVideo ? pega(quadroIA(C, t)) || pega(arqIA) : arqIA ? pega(arqIA) : k && pega(`${base}cenarios/${k}.webp`); x.fillStyle = clima[1]; x.fillRect(0, 0, W, H); if (!im) return;
        if (cheio) { const lado = sem % 2 ? 1 : -1, z = doVideo ? 1.02 : 1.03 + min(.09, t * .011), e = max(W / im.width, H / im.height) * z, l = im.width * e, a = im.height * e, vai = doVideo ? 0 : lado * sin(min(1, t / 9) * PI / 2) * (l - W) * .45; x.drawImage(im, (W - l) / 2 + vai, (H - a) / 2, l, a); return; }
        x.save(); cam(.35); const pe = arqIA || doVideo ? .72 : .7, alt = 1690, larg = alt * im.width / im.height, L = larg < 960 ? 960 / larg : 1; x.drawImage(im, W / 2 - larg * L / 2, CHAO + 6 - alt * L * pe, larg * L, alt * L); x.restore();
      },
      frente(x, t, T, cam) {
        if (!part) return; const s = ar()[part], n = part === 'estrela' ? 26 : cine ? 26 : 18; x.save(); cam(1.1); x.globalCompositeOperation = 'lighter'; for (let i = 0; i < n; i++) { const v = .012 + pr(i, 1) * .02, q = (T * v * (part === 'brasa' ? 6 : 1) + pr(i, 2)) % 1, r = (part === 'estrela' ? 3 : 5) + pr(i, 4) * (part === 'estrela' ? 5 : 15); x.globalAlpha = (part === 'estrela' ? .5 + .5 * sin(T * 2 + i * 2) : sin(q * PI)) * (cine ? .34 : .26); if (x.globalAlpha <= 0) continue; const px = pr(i, 3) * 900 - 90 + sin(T * .4 + i) * 40, py = part === 'estrela' ? pr(i, 5) * 520 - 60 : 1160 - q * 1200; x.drawImage(s, px - r, py - r, r * 2, r * 2); } x.restore();
      }
    };
  }

  // vídeo da IA: vai e volta para cobrir a cena; só o quadro da vez fica na memória
  const quadroIA = (C, t) => { const q = C.quadrosIA, volta = max(1, q.n * 2 - 2), k = floor(max(0, t) * (q.qps || 24)) % volta; return `${q.pasta}/${String((k < q.n ? k : volta - k) + 1).padStart(4, '0')}.jpg`; };
  const antes = async (C, t) => { if (!C.quadrosIA) return; const a = quadroIA(C, t); if (C.qAtual === a) return; await busca([a]); if (C.qAtual) FOTO.delete(C.qAtual); C.qAtual = a; };

  // ---------- acabamento ----------
  let VINHETA = null, GRAO = null;
  const vinheta = cine => { VINHETA ??= {}; return VINHETA[cine] ??= (() => { const [c, g] = nova(180, 320), q = g.createRadialGradient(90, 148, 60, 90, 160, cine ? 205 : 226); q.addColorStop(0, 'rgba(8,4,30,0)'); q.addColorStop(1, cine ? 'rgba(6,3,20,.74)' : 'rgba(20,8,60,.42)'); g.fillStyle = q; g.fillRect(0, 0, 180, 320); const b = g.createLinearGradient(0, 210, 0, 320); b.addColorStop(0, 'rgba(8,4,30,0)'); b.addColorStop(1, cine ? 'rgba(6,3,20,.6)' : 'rgba(20,8,60,.4)'); g.fillStyle = b; g.fillRect(0, 210, 180, 110); return c; })(); };
  const grao = () => GRAO ??= (() => { const [c, g] = nova(256, 256), d = g.createImageData(256, 256); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (pr(i, 11) - .5) * 150; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); return c; })();
  const luz = (x, cx, cy, r, k, a) => { const q = x.createRadialGradient(cx, cy, 0, cx, cy, r); q.addColorStop(0, k); q.addColorStop(1, k + '00'); x.globalAlpha = a; x.fillStyle = q; x.fillRect(0, 0, W, H); };
  function acaba(x, t, T, F, C) {
    const [quente, frio, forca] = F.def.clima || ['#FFE3B0', '#6A4BC0', .32], cine = C.look === 'cinema'; x.save();
    if (cine) {
      x.globalCompositeOperation = 'soft-light'; luz(x, 80, 260, 760, quente, .75); luz(x, 700, 900, 760, frio, .8);
      x.globalCompositeOperation = 'screen'; for (let i = 0; i < 3; i++) { const a = .055 + .03 * sin(T * .5 + i * 2.1), cx = 40 + i * 190 + sin(T * .13 + i) * 40; const q = x.createLinearGradient(cx, -40, cx + 260, 980); q.addColorStop(0, quente); q.addColorStop(1, quente + '00'); x.globalAlpha = max(0, a * forca * 2.2); x.fillStyle = q; x.beginPath(); x.moveTo(cx - 26, -20); x.lineTo(cx + 60, -20); x.lineTo(cx + 420, 1000); x.lineTo(cx + 190, 1000); x.closePath(); x.fill(); }
    } else { x.globalCompositeOperation = 'soft-light'; luz(x, 180, 200, 820, quente, .42); }
    x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.drawImage(vinheta(cine), 0, 0, W, H);
    if (cine) { const f = floor(T * 12); x.globalCompositeOperation = 'overlay'; x.globalAlpha = .1; const ox = pr(f, 1) * 256, oy = pr(f, 2) * 256; for (let i = -1; i < 3; i++) for (let j = -1; j < 5; j++) x.drawImage(grao(), i * 256 + ox, j * 256 + oy, 256, 256); }
    x.restore();
  }
  const sombra = (x, w, a, y) => { x.save(); x.globalAlpha *= min(1, a * 1.25); x.translate(0, y); x.drawImage(ar().sombra, -w * 1.25, -w * .24, w * 2.5, w * .48); x.restore(); };
  // legenda do cinema: letra de filme, sem pulo
  function palavraCine(txt, forte) { const tam = 40, e = E(), m = 12, [, mx] = nova(8, 8); mx.font = `800 ${tam}px "Montserrat"`; const w = mx.measureText(txt).width; const faz = viva => { const [c, g] = nova((w + m * 2) * e, 70 * e); g.scale(e, e); g.font = `800 ${tam}px "Montserrat"`; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.save(); g.shadowColor = 'rgba(0,0,0,.85)'; g.shadowBlur = 9 * e; g.shadowOffsetY = 3 * e; g.strokeStyle = 'rgba(8,4,24,.8)'; g.lineWidth = viva ? 6 : 4; g.strokeText(txt, m, 37); g.restore(); g.globalAlpha = viva ? 1 : .5; g.fillStyle = forte ? '#FFCF6B' : '#FFFFFF'; g.fillText(txt, m, 37); return c; }; return { w, m, h: 70, viva: faz(true), apagada: faz(false) }; }
  function palavra3d(txt, forte) { const tam = 48, e = E(), m = 14, [, mx] = nova(8, 8); mx.font = `800 ${tam}px "Baloo 2"`; const w = mx.measureText(txt).width; const faz = viva => { const [c, g] = nova((w + m * 2) * e, 82 * e); g.scale(e, e); g.font = `800 ${tam}px "Baloo 2"`; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.save(); g.shadowColor = 'rgba(25,8,70,.55)'; g.shadowOffsetY = 5 * e; g.shadowBlur = 4 * e; g.strokeStyle = viva ? '#2B1B52' : 'rgba(43,27,82,.6)'; g.lineWidth = viva ? 12 : 8; g.strokeText(txt, m, 44); g.restore(); g.globalAlpha = viva ? 1 : .66; g.fillStyle = forte ? '#FFC933' : '#FFFFFF'; g.fillText(txt, m, 44); return c; }; return { w, m, h: 82, viva: faz(true), apagada: faz(false) }; }

  // ---------- o que cada cena precisa carregar ----------
  const leMapa3d = async () => { if (!lido) { MAPA = { ...MAPA, ...await Papel.lerJson('3d/mapa.json') }; lido = true; } };
  async function carrega(C, deixas) {
    await leMapa3d(); vez++; const base = pasta(C), arqs = [], D = MAPA.david, fundos = [C.fundo], gente = [], poses = new Set(['parado', 'fala']);
    const objeto = n => { const q = nomePeca(n); if (q) arqs.push(`${base}pecas/${q}.webp`); };
    const pessoa = (n, ps, q = null) => { if (/^david/.test(n)) { gente.push(n); return; } q ||= parecido(n); if (!q) return; const e = MAPA.elenco[q]; for (const p of new Set(ps.map(p => GESTO[p] || 'gesto'))) { const r = e.poses[p] ? p : Object.keys(e.poses)[0]; arqs.push(`${base}elenco/${q}.${r}.webp`); for (const k of ['pisca', 'fala', 'triste']) if (e.caras[`${r}.${k}`]) arqs.push(`${base}elenco/${q}.${r}.${k}.webp`); } };
    const quem = {}; for (const d of deixas) { let m; if ((m = d.match(/^cena ([a-z_0-9]+)/))) { fundos.push(m[1]); continue; } if (/^fx (fogo|incendio)/.test(d)) { objeto('fogo'); continue; } if (/^[a-z]+[xn]?:/.test(d) || /^(fx|som|limpa|!:)/.test(d)) continue; const o = Papel.lerDeixa(d.replace(/^fala |^zoom /, '')); if (!o) continue; (quem[o.nome] ??= new Set(['parado'])).add(o.pose || 'parado'); if (o.item) objeto(o.item); if (o.pose && ITEM[o.pose]) { objeto(ITEM[o.pose]); if (o.pose === 'le') objeto('pergaminho'); } }
    for (const [n, ps] of Object.entries(quem)) { for (const p of ps) poses.add(p); if (GRUPO[n]) GRUPO[n].gente.forEach((g, i) => pessoa(g, [...ps], turma(n)[i])); else if (GENTE[n]) pessoa(n, [...ps]); else objeto(n); }
    if (gente.length && D) { const fixas = [...Object.keys(D.cabeca).map(k => `cabeca_${k}`), ...Object.keys(D.boca).map(k => `boca_${k}`), ...Object.keys(D.olhos).map(k => `olhos_${k}`)].map(k => `${base}david/${k}.webp`); for (const f of fixas) PRESAS.add(f); arqs.push(...fixas); const corpos = new Set(['neutro', ...FALAS]); for (const p of poses) if (CORPO[p] && CORPO[p] !== 'fala') corpos.add(CORPO[p]); for (const n of new Set(gente)) for (const p of corpos) for (const i of p === 'neutro' ? [0] : [0, 1, 2]) { const a = corpoDe(roupaDe(n), p, i); if (a) arqs.push(`${base}david/${a}.webp`); } }
    if (C.look === 'ia' && C.imagem) arqs.push(C.imagem); else for (const f of fundos) { const k = lugarDe(f); if (k) arqs.push(`${base}cenarios/${k}.webp`); }
    await busca(arqs); limpa();
  }

  const PX = 1.78, visual = op => ({
    GENTE, GRUPO, COISA, FUNDO, liso: true, carrega, sombra, acaba, palavra: palavra3d, solo: 940,
    nome: n => n, temGente: n => GENTE[n] || GRUPO[n], temFoto: n => !!nomePeca(n), def: n => COISA[n] && (nomePeca(n) ? { ...COISA[n], partes: null } : COISA[n]),
    px: n => PX * (COISA[n] && COISA[n].esc || 1),
    gente: (n, id, e, C) => /^david/.test(n) && MAPA.david ? apresentador(n, id, C) : GRUPO[n] ? grupo(n, id, C) || Papel.fazGrupo(n, id, PX * e) : doElenco(n, id, C) || Papel.fazGente(id, receita(GENTE[n]), PX * e),
    coisa: (n, e, C) => coisa(n, C || {}) || fazCoisa(n, PX * e * (COISA[n] && COISA[n].esc || 1)),
    itensDa: (nome, pose) => { const i = itemDe(/^david/.test(nome) ? '' : parecido(nome), pose); return i ? [i] : []; },
    chama: C => { const arq = `${pasta(C)}pecas/fogo.webp`, M = MAPA.pecas.fogo; return (x, px, py, tam, T, sem) => { const im = M && pega(arq); if (!im) return Papel.chama(x, px, py, tam, T, sem); const e = tam * 1.75 / M[1]; x.save(); x.translate(px, py); x.transform(1 + .05 * sin(T * 6 + sem), 0, sin(T * 4.3 + sem * 1.7) * .1, .92 + .13 * sin(T * 7.6 + sem * 2.3), 0, 0); x.drawImage(im, -M[2] * e, -M[3] * e, M[0] * e, M[1] * e); x.restore(); }; },
    item: (n, e, C) => naMao(n, C || {}) || LOOKS.papel.item(n, e * PX / 1.4),
    fundo, veste: p => { if (p.roupa3d) ROUPA = p.roupa3d; }, ...op
  });
  LOOKS['3d'] = visual({}); LOOKS.ia = visual({ antes }); LOOKS.cinema = visual({ cine: true, palavra: palavraCine });
  Object.assign(Papel, { mapa3d: () => MAPA, leMapa3d, parecido });
})();
