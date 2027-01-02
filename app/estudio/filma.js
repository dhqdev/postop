/* Filma um vídeo do canal, quadro a quadro, sem navegador.

   node filma.js plano <video.json>              tempos, sons e avisos de cada cena (não desenha o vídeo)
   node filma.js filma <video.json>              pinta tudo e entrega para o ffmpeg; imprime o andamento, uma linha por passo
   node filma.js foto <video.json> <saida.jpg> [cena] [segundo]    um quadro só (capa, prévia)
   node filma.js retratos <video.json> <pasta>   o personagem e quem mais aparece, cada um numa foto (referência para a IA de imagem)
   node filma.js catalogo                        tudo o que o estúdio sabe desenhar

   video.json: { look, largura, personagem, fotos, audio, saida, crf, tema, gancho, selo, abertura, opcoes,
                 cenas: [{ ref, roteiro, fundo, etiqueta, voz: { ini, fim, env } }] } */
const fs = require('fs'), { spawn } = require('child_process');
const { abre, createCanvas, loadImage, clearAllCache } = require('./palco.js');

const [modo, arq, ...resto] = process.argv.slice(2), diz = o => process.stdout.write(JSON.stringify(o) + '\n');

async function abreVideo() {
  const V = JSON.parse(fs.readFileSync(arq, 'utf8')), P = abre(); V.largura ??= 1080; P.escala(V.largura / P.W);
  if (V.personagem) P.vestePersonagem(V.personagem);
  for (const [k, f] of Object.entries(V.fotos || {})) { try { P.FOTOS[k] = await loadImage(f); } catch (e) { diz({ aviso: `foto ${k}: ${e.message}` }); } }
  return { V, P };
}
const daCena = (V, P, i, antes) => ({ ...V.cenas[i], passo: P.passo(V.cenas, i), total: V.cenas.length, look: V.look, op: V.opcoes, primeira: i === 0, ultima: i === V.cenas.length - 1, depois: V.cenas[i].depois ?? .3, antes,
  ...(i ? {} : { tema: V.tema, gancho: V.gancho, selo: V.selo, abertura: V.abertura, assunto: P.ADERECO.assunto(V.cenas) }) }); // a abertura mostra os objetos do vídeo inteiro

async function plano() {
  const { V, P } = await abreVideo(), cenas = []; let abertura = null; P.escala(1);
  for (let i = 0; i < V.cenas.length; i++) { const c = daCena(V, P, i), q = await P.prepara(c); abertura ??= q.cena.abertura; if (i) q.cena.toques.unshift(...P.sonsDa(q.cena.entrada)); cenas.push({ ref: c.ref, passagem: i ? q.cena.entrada.nome : '', dur: q.DUR, quadros: q.n, T0: q.cena.T0, toques: q.cena.toques, lugar: q.cena.lugar, erros: q.cena.erros, elenco: q.cena.elenco, falados: q.cena.falados, palavras: q.cena.pal.map(p => [p.p, +p.t.toFixed(2), +p.f.toFixed(2)]) }); }
  diz({ cenas, dur: cenas.reduce((s, c) => s + c.dur, 0), abertura });
}

async function filma() {
  const { V, P } = await abreVideo(), L = P.W * P.escala(), A = P.H * P.escala(), total = V.quadros || 0, limpa = (tudo = 0) => { global.gc?.(); if (tudo) clearAllCache(); };
  const ff = spawn(V.ffmpeg || 'ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${L}x${A}`, '-r', String(P.FPS), '-i', 'pipe:0', ...(V.audio ? ['-i', V.audio] : []), '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', V.preset || 'veryfast', '-crf', String(V.crf || 20), '-maxrate', '8M', '-bufsize', '16M', '-threads', String(V.nucleos || 2), '-profile:v', 'high', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', ...(V.audio ? ['-c:a', 'aac', '-b:a', '160k', '-ar', '48000'] : []), '-movflags', '+faststart', V.saida], { stdio: ['pipe', 'ignore', 'pipe'] });
  let erro = '', caiu = null; ff.stderr.on('data', d => { erro += d; }); ff.stdin.on('error', e => { caiu = e; }); const fim = new Promise(r => ff.on('close', r));
  const manda = b => new Promise((ok, ruim) => { if (caiu) return ruim(caiu); if (ff.stdin.write(b, e => e ? ruim(e) : ok())) return; });
  const t0 = Date.now(); let feitos = 0, antes = null;
  try {
    for (let i = 0; i < V.cenas.length; i++) {
      const c = daCena(V, P, i, antes), q = await P.prepara(c); limpa(1); if (q.cena.erros.length) diz({ aviso: `cena ${i + 1}: ${q.cena.erros.join('; ')}` });
      for (let k = 0; k < q.n; k++) { if (q.antes) await q.antes(k / P.FPS); q.quadro(k / P.FPS); await manda(q.canvas.data()); feitos++; if (feitos % 6 === 0) limpa(); if (feitos % 15 === 0) diz({ feitos, total, cena: i + 1, fps: +(feitos / (Date.now() - t0) * 1000).toFixed(1) }); }
      const [u, x] = [createCanvas(L, A)]; u.getContext('2d').drawImage(q.canvas, 0, 0); antes = u; void x; limpa(1);
    }
  } catch (e) { if (!caiu) throw e; }
  ff.stdin.end(); const cod = await fim; if (cod) throw new Error('ffmpeg: ' + erro.trim().slice(-600));
  diz({ pronto: V.saida, quadros: feitos, segundos: +((Date.now() - t0) / 1000).toFixed(1), memoria: Math.round(process.memoryUsage().rss / 1e6) });
}

async function foto() {
  const { V, P } = await abreVideo(), [saida, cena = '0', seg = '1'] = resto, i = +cena, q = await P.prepara(daCena(V, P, i)), t = +seg < 0 ? q.DUR + +seg : +seg; if (q.antes) await q.antes(t); q.quadro(Math.max(0, t - .03)); q.quadro(t);
  fs.writeFileSync(saida, saida.endsWith('.png') ? q.canvas.toBuffer('image/png') : q.canvas.toBuffer('image/jpeg', 90)); diz({ pronto: saida, dur: q.DUR, erros: q.cena.erros });
}

/* cada um de corpo inteiro num fundo claro e liso, como figurinha: é o que a IA recebe para desenhar as mesmas pessoas */
async function retratos() {
  const { V, P } = await abreVideo(), pasta = resto[0], feitos = {}; P.escala(1);
  for (const nome of V.nomes || ['david']) {
    if (!P.GENTE[nome]) continue; const L = 768, c = createCanvas(L, L), x = c.getContext('2d'), e = 1.8, b = P.fazGente(nome, P.receita(P.GENTE[nome]), 1.4 * e); x.fillStyle = '#F3EFE6'; x.fillRect(0, 0, L, L);
    x.translate(L / 2, L - 60); x.scale(1.4 * e, 1.4 * e); b.desenha(x, { T: 1.23, sem: 0, anda: 0, fase: 0, pose: 'parado', pa: 'parado', up: 9, itens: {}, ex: 'feliz', olha: 0, esc: 1, boca: 0 });
    feitos[nome] = `${pasta}/ref_${nome}.jpg`; fs.writeFileSync(feitos[nome], c.toBuffer('image/jpeg', 90));
  }
  diz({ feitos });
}

async function catalogo() { diz(abre().catalogo()); }

({ plano, filma, foto, retratos, catalogo })[modo]?.().then(() => process.exit(0), e => { diz({ erro: String(e && e.stack || e).slice(0, 1500) }); process.exit(1); }) ?? (diz({ erro: 'modo desconhecido: ' + modo }), process.exit(2));
