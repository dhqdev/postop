/* Prévia ao vivo: o mesmo motor que grava o vídeo na VM, rodando aqui no navegador (não gasta nada do servidor). */
"use strict";

const ESTUDIO = "/static/estudio/";
const celular = () => matchMedia("(max-width: 820px)").matches;

/* ------------------------------------------------------------ o motor, carregado só quando uma tela precisa dele */
const Motor = {
  p: null, outras: null,
  abre() {
    this.p ??= (async () => {
      const le = async (arq) => (await fetch(`${ESTUDIO}${arq}?v=${VERSAO}`)).json(), [lista, letras] = await Promise.all([le("motor/lista.json"), le("letras/lista.json")]);
      const poe = async ([arq, nome, weight, style = "normal"]) => { try { document.fonts.add(await new FontFace(nome, `url(${ESTUDIO}letras/${arq}.woff2)`, { weight, style }).load()); } catch { /* sem esta letra o texto sai na letra do sistema */ } };
      const basica = ([arq]) => /^(baloo|jetbrains|lora)/.test(arq), primeiras = letras.filter(basica).map(poe);
      const partes = lista.map((f) => new Promise((ok, ruim) => {
        const s = document.createElement("script"); s.src = `${ESTUDIO}motor/${f}.js?v=${VERSAO}`; s.async = false;
        s.onload = ok; s.onerror = () => ruim(new Error("Não consegui abrir o estúdio. Confira a internet e recarregue a página."));
        document.head.append(s);
      }));
      await Promise.all([...primeiras, ...partes]);
      this.outras = Promise.all(letras.filter((l) => !basica(l)).map(poe)); // as letras dos outros visuais: quem usa espera por elas
      Papel.escala(celular() ? 0.75 : 1);
      Papel.guardaFotos = 8; Papel.lerFoto = async (a) => { const im = new Image(); im.src = /^(\/|blob:|data:)/.test(a) ? a : `${ESTUDIO}${a}?v=${VERSAO}`; await im.decode(); return im; };
      this.veste(state.canal?.personagem);
      return Papel;
    })().catch((e) => { this.p = null; throw e; });
    return this.p;
  },
  async prepara(C) { const P = await this.abre(); if (C.look && C.look !== "papel") await this.outras; return P.prepara(C); },
  /* o personagem salvo */
  veste(p) { if (typeof Papel !== "undefined") Papel.vestePersonagem({ receita: p?.receita || RECEITA_PADRAO }); },
  /* uma folha do tamanho da cena, para fotografar */
  folha() { const t = document.createElement("canvas"); t.width = Math.round(Papel.W * Papel.escala()); t.height = Math.round(Papel.H * Papel.escala()); return t; },
};
const FORMA_DELE = ["corpo:david", "rosto:david", "nariz:gota"]; // o corpo e o rosto desenhados a partir da foto
const RECEITA_PADRAO = `h2 #4A2E1E/topete barba:completo sob:grossa roupa:#8E9AAC:terno:ceu gravata:#7FA9D6 sapato:#5A4032 ${FORMA_DELE.join(" ")}`;

/* ------------------------------------------------------------ sons da prévia */
const Som = {
  ctx: null, cache: new Map(), tocando: new Set(),
  mudo: pref("mudo", "0") === "1",
  liga() { this.ctx ??= new (window.AudioContext || window.webkitAudioContext)(); if (this.ctx.state === "suspended") this.ctx.resume(); return this.ctx; },
  pega(url) {
    if (!this.cache.has(url)) {
      if (this.cache.size > 60) this.cache.delete(this.cache.keys().next().value);
      this.cache.set(url, fetch(url, { credentials: "same-origin" }).then((r) => { if (!r.ok) throw new Error("sem som"); return r.arrayBuffer(); }).then((b) => this.liga().decodeAudioData(b)).catch(() => { this.cache.delete(url); return null; }));
    }
    return this.cache.get(url);
  },
  /* toca `url` daqui a `em` segundos (negativo: já começou) */
  async toca(url, em, vol, vale) {
    const pedido = this.liga().currentTime, som = await this.pega(url);
    if (!som || !vale() || this.mudo) return;
    const quando = pedido + em, agora = this.ctx.currentTime, atraso = Math.max(0, agora - quando);
    if (atraso >= som.duration) return;
    const f = this.ctx.createBufferSource(), g = this.ctx.createGain(); f.buffer = som; g.gain.value = Math.min(1.2, vol);
    f.connect(g).connect(this.ctx.destination); f.start(Math.max(agora, quando), atraso); this.tocando.add(f); f.onended = () => this.tocando.delete(f);
  },
  para() { for (const f of this.tocando) { try { f.stop(); } catch { /* já parou */ } } this.tocando.clear(); },
};

/* ------------------------------------------------------------ o tocador */
class Palco {
  /* op: { look, legendas, formato, passagens, camera, abertura, aderecos, tema, gancho, selo, tipo, ref, musica: url, volMusica, volSons } ; cenas: [{fundo, etiqueta, roteiro, voz}] já trocadas pelo servidor.
     `abertura` é a escolha deste vídeo; `tipo` é a que o roteiro pede quando a escolha é "variadas".
     `ref` é o mesmo da gravação (ep12): por isso a câmera e as passagens daqui saem iguais às do vídeo.
     `velha` guarda o último quadro da cena que sai; `retrato` = parado num ponto em que tudo já entrou, e o play começa a cena do zero. */
  constructor(tela) {
    this.tela = tela; this.cenas = []; this.op = { look: "papel" }; this.i = 0; this.t = 0; this.on = false; this.vivas = new Map(); this.fila = Promise.resolve();
    this.aoAndar = () => {}; this.aoMudar = () => {}; this.aoAvisar = () => {}; this.geracao = 0; this.musica = new Audio(); this.musica.loop = true; this.fim = false;
    this.velha = document.createElement("canvas"); this.velha.vazia = true; this.retrato = true;
  }
  assina(i) { const c = this.cenas[i], o = this.op; return JSON.stringify([o.look, o.legendas, o.formato, o.passagens, o.camera, o.aderecos, o.ref, i ? 0 : [o.abertura, o.tema, o.gancho, o.selo, o.tipo, this.cenas.length, this.assunto()], this.cenas.slice(0, i).map((x) => (x.roteiro.match(/cena [a-z0-9_]+\*?/g) || []).join()), o.traje, i === 0, i === this.cenas.length - 1, c.fundo, c.etiqueta, c.roteiro, c.voz?.url, this.op.foto]); }
  poe(cenas, op = {}) {
    const antes = this.op.musica; this.cenas = cenas; this.op = { ...this.op, ...op }; this.i = Math.min(this.i, Math.max(0, cenas.length - 1));
    if (antes !== this.op.musica) { this.musica.pause(); if (this.op.musica) this.musica.src = this.op.musica; else this.musica.removeAttribute("src"); if (this.on) this.tocaMusica(); }
    this.musica.volume = Math.min(1, (this.op.volMusica ?? .45) * .55);
    for (const [k, v] of this.vivas) if (!cenas[k] || v.sig !== this.assina(k)) this.vivas.delete(k);
    return this.mostra();
  }
  /* os objetos do vídeo inteiro, que voam na abertura (só depois que o motor abriu) */
  assunto() { return typeof Papel === "undefined" || !Papel.ADERECO || this.op.abertura === "nenhuma" ? [] : Papel.ADERECO.assunto(this.cenas); }
  /* prepara uma cena por vez; quem já está pronta sai na hora */
  async prepara(i) {
    await Motor.abre(); // a abertura depende do motor: sem ele a assinatura da primeira cena mudaria depois
    if (!this.cenas[i]) return null;
    const sig = this.assina(i), tem = this.vivas.get(i); if (tem?.sig === sig) return tem.p;
    const p = (this.fila = this.fila.catch(() => {}).then(async () => {
      const P = await Motor.abre(), c = this.cenas[i]; if (!c || this.assina(i) !== sig) return null;
      const w = Math.round(P.W * P.escala()), h = Math.round(P.H * P.escala()); if (this.tela.width !== w) { this.tela.width = w; this.tela.height = h; }
      if (this.op.foto && P.FOTOS.produto?.src !== new URL(this.op.foto, location.href).href) { try { P.FOTOS.produto = await P.lerFoto(this.op.foto); } catch { delete P.FOTOS.produto; } } else if (!this.op.foto) delete P.FOTOS.produto;
      const o = this.op, intro = i ? {} : { tema: o.tema, gancho: o.gancho, selo: o.selo, abertura: o.tipo, assunto: this.assunto() };
      return Motor.prepara({ ref: `${o.ref || "previa"}-${i}`, passo: P.passo(this.cenas, i), total: this.cenas.length, look: o.look, ...intro, tela: this.tela, fundo: c.fundo, etiqueta: c.etiqueta, roteiro: c.roteiro, voz: c.voz ? { ini: c.voz.ini, fim: c.voz.fim, env: c.voz.env } : undefined,
        op: { legendas: o.legendas !== false, formato: o.formato, passagens: o.passagens, camera: o.camera, abertura: o.abertura, aderecos: o.aderecos }, primeira: i === 0, ultima: i === this.cenas.length - 1, depois: .3, antes: i ? this.velha : null });
    }));
    this.vivas.set(i, { sig, p }); if (this.vivas.size > 3) for (const k of this.vivas.keys()) if (Math.abs(k - i) > 1) this.vivas.delete(k);
    p.then((q) => { if (q?.cena.erros.length) this.aoAvisar(i, q.cena.erros); }).catch(() => this.vivas.delete(i));
    return p;
  }
  /* `passa`: começa pela passagem, saindo do quadro guardado em `velha` */
  async mostra(i = this.i, t = this.t, passa = i === this.i && !this.velha.vazia) {
    const g = ++this.geracao; Som.para(); this.velha.vazia = !passa; this.i = i; this.aoMudar();
    const q = await this.prepara(i); if (g !== this.geracao || !q) return;
    this.q = q; this.t = this.retrato ? Math.max(.6, q.DUR - .9) : Math.min(t, q.DUR - .03); this.marco = performance.now() - this.t * 1000; q.quadro(Math.max(0, this.t - .03)); q.quadro(this.t); this.aoAndar();
    if (this.on) { this.sons(g); this.laco(g); this.prepara(i + 1); }
  }
  sons(g) {
    if (this.op.quieto) return;
    const vale = () => this.on && g === this.geracao, vs = this.op.volSons ?? 1, c = this.cenas[this.i], T0 = this.q.cena.T0;
    if (c?.voz?.url) Som.toca(c.voz.url, T0 - this.t, 1, vale);
    for (const s of this.q.cena.toques) if (s.t >= this.t - .05) Som.toca(`${ESTUDIO}sons/${s.k}.mp3`, s.t - this.t, s.v * vs, vale);
  }
  laco(g) {
    if (!this.on || g !== this.geracao) return;
    this.t = (performance.now() - this.marco) / 1000;
    if (this.t >= this.q.DUR) {
      if (this.i + 1 < this.cenas.length) { this.guarda(); this.mostra(this.i + 1, 0, true); return; }
      if (this.op.repete) { this.mostra(0, 0, false); return; }
      this.fim = true; this.pausa(); return;
    }
    this.q.quadro(this.t); this.aoAndar(); requestAnimationFrame(() => this.laco(g));
  }
  guarda() { const v = this.velha; if (v.width !== this.tela.width || v.height !== this.tela.height) { v.width = this.tela.width; v.height = this.tela.height; } v.getContext("2d").drawImage(this.tela, 0, 0); }
  tocaMusica() { if (this.op.musica && !Som.mudo) this.musica.play().catch(() => {}); }
  /* toca de onde parou, ou a cena `i` desde o começo */
  async toca(i) {
    if (!this.cenas.length) return;
    if (!this.op.quieto) Som.liga(); const zera = this.fim || this.retrato || i != null; if (this.fim) this.musica.currentTime = 0;
    const qual = i ?? (this.fim ? 0 : this.i); this.on = true; this.fim = this.retrato = false; this.tocaMusica(); this.aoMudar();
    await (zera ? this.mostra(qual, 0, false) : this.mostra());
  }
  /* tocando: salta para o segundo `t` desta cena */
  pula(t) { if (this.on && this.q) return this.mostra(this.i, Math.max(0, t)); }
  pausa() { this.on = false; this.geracao++; Som.para(); this.musica.pause(); this.aoMudar(); }
  alterna() { return this.on ? this.pausa() : this.toca(); }
  vaiPara(i) { i = Math.max(0, Math.min(this.cenas.length - 1, i)); this.fim = false; if (!this.on) return this.retrata(i); this.guarda(); return this.mostra(i, 0, i > 0 && i !== this.i); }
  /* parado, mostra a cena num ponto em que tudo já entrou */
  retrata(i) { this.pausa(); this.fim = false; this.retrato = true; return this.mostra(i, 0, false); }
  mudo(v) { Som.mudo = v; savePref("mudo", v ? "1" : "0"); if (v) { Som.para(); this.musica.pause(); } else if (this.on) { this.tocaMusica(); this.sons(this.geracao); } this.aoMudar(); }
  acaba() { this.pausa(); this.musica.removeAttribute("src"); this.vivas.clear(); this.cenas = []; this.velha.width = this.velha.height = 1; }
}

/* a caixa do tocador: tela, barrinhas por cena e botões */
function caixaPalco(raiz, extra = "") {
  raiz.innerHTML = `<div class="palco"><div class="palco-tela"><canvas width="720" height="1280" aria-label="Prévia do vídeo"></canvas>
      <div class="palco-barras" role="group" aria-label="Cenas"></div>
      <button type="button" class="palco-play" aria-label="Tocar">${ic("play", "lg")}</button><div class="palco-carrega"><span class="roda"></span></div></div>
    <div class="palco-botoes"><button type="button" class="icon-btn" data-p="antes" title="Cena anterior" aria-label="Cena anterior">${ic("chevron", "gira-e")}</button>
      <button type="button" class="icon-btn" data-p="toca" title="Tocar ou pausar" aria-label="Tocar ou pausar">${ic("play")}</button>
      <button type="button" class="icon-btn" data-p="depois" title="Próxima cena" aria-label="Próxima cena">${ic("chevron", "gira-d")}</button>
      <span class="spacer"></span><button type="button" class="icon-btn" data-p="mudo" title="Som" aria-label="Som"></button>
      <button type="button" class="icon-btn" data-p="cheia" title="Tela cheia" aria-label="Tela cheia">${ic("expand")}</button></div>${extra}</div>`;
  const palco = new Palco($("canvas", raiz)), barras = $(".palco-barras", raiz), caixa = $(".palco", raiz);
  const botoes = () => {
    if (barras.children.length !== palco.cenas.length) barras.innerHTML = palco.cenas.map((_, i) => `<button type="button" data-cena="${i}" aria-label="Cena ${i + 1}"><span></span></button>`).join("");
    [...barras.children].forEach((b, i) => { b.firstChild.style.width = i < palco.i ? "100%" : i > palco.i ? "0" : ""; b.classList.toggle("on", i === palco.i); });
    caixa.classList.toggle("tocando", palco.on); $('[data-p="toca"]', raiz).innerHTML = ic(palco.on ? "pause" : "play"); $('[data-p="mudo"]', raiz).innerHTML = ic(Som.mudo ? "mute" : "volume"); $('[data-p="mudo"]', raiz).setAttribute("aria-pressed", String(Som.mudo));
    palco.aoMudarFora?.();
  };
  palco.aoMudar = botoes;
  palco.aoAndar = () => { caixa.classList.add("viva"); const b = barras.children[palco.i]; if (b && palco.q) b.firstChild.style.width = palco.retrato ? "0" : `${Math.min(100, 100 * palco.t / palco.q.DUR)}%`; };
  raiz.addEventListener("click", (e) => {
    const cena = e.target.closest("[data-cena]"), b = e.target.closest("[data-p]");
    if (cena && barras.contains(cena)) return void palco.vaiPara(+cena.dataset.cena);
    if (e.target.closest(".palco-play") || e.target.tagName === "CANVAS") return void palco.alterna();
    if (!b) return;
    const q = b.dataset.p;
    if (q === "toca") palco.alterna(); else if (q === "antes") palco.vaiPara(palco.i - 1); else if (q === "depois") palco.vaiPara(palco.i + 1); else if (q === "mudo") palco.mudo(!Som.mudo);
    else if (q === "cheia") { const on = caixa.classList.toggle("cheia"); document.body.classList.toggle("sem-rolar", on); b.innerHTML = ic(on ? "x" : "expand"); }
  });
  palco.acabaTudo = () => { document.body.classList.remove("sem-rolar"); palco.acaba(); };
  botoes();
  return palco;
}

/* ------------------------------------------------------------ miniaturas do acervo (uma por vez, só o que aparece na tela) */
const Mini = {
  fila: [], andando: false, vigia: null,
  /* cada <canvas data-mini="tipo:nome"> se desenha quando entra na tela */
  observa(raiz, look = "papel") {
    this.vigia?.disconnect(); this.fila = []; this.look = look;
    this.vigia = new IntersectionObserver((es) => { for (const e of es) if (e.isIntersecting) { this.vigia.unobserve(e.target); this.fila.push(e.target); } this.anda(); }, { rootMargin: "160px" });
    $$("canvas[data-mini]", raiz).forEach((c) => this.vigia.observe(c));
  },
  async anda() {
    if (this.andando) return; this.andando = true;
    try { await Motor.abre(); while (this.fila.length) { const c = this.fila.shift(); if (!c.isConnected) continue; try { const m = c.dataset.mini, k = m.indexOf(":"); await this.desenha(c, m.slice(0, k), m.slice(k + 1), c.dataset.look || this.look); } catch { c.classList.add("falhou"); } await espera(0); } } catch (e) { toast(e.message, true); } finally { this.andando = false; }
  },
  /* altura e meia largura de verdade do desenho: cabelo, chapéu e asas passam da medida do corpo */
  mede(pinta) {
    const c = this.regua ??= Object.assign(document.createElement("canvas"), { width: 110, height: 110 }), x = c.getContext("2d", { willReadFrequently: true });
    x.clearRect(0, 0, 110, 110); x.save(); x.translate(55, 100); x.scale(.25, .25); pinta(x); x.restore();
    const d = x.getImageData(0, 0, 110, 110).data; let topo = 100, lado = 1;
    for (let y = 0; y < 110; y++) for (let i = 0; i < 110; i++) if (d[(y * 110 + i) * 4 + 3] > 40) { topo = Math.min(topo, y); lado = Math.max(lado, Math.abs(i - 55) + 1); }
    return [(101 - topo) * 4, lado * 4];
  },
  async desenha(c, tipo, nome, look) {
    const P = Papel, x = c.getContext("2d"), L = c.width, A = c.height; x.clearRect(0, 0, L, A);
    if (tipo === "coisa" && look === "papel") { // a peça sozinha, enquadrada
      const D = P.COISA[nome]; if (!D) return; let b = [1e9, 1e9, -1e9, -1e9]; for (const p of D.partes) { const q = p.cx || D.cx; if (q[2] - q[0] < 3) continue; b = [Math.min(b[0], q[0]), Math.min(b[1], q[1]), Math.max(b[2], q[2]), Math.max(b[3], q[3])]; } if (b[0] > 1e8) b = D.cx;
      const e = Math.min(L * .84 / (b[2] - b[0]), A * .84 / (b[3] - b[1])), o = P.fazCoisa(nome, e); x.save(); x.translate(L / 2 - (b[0] + b[2]) / 2 * e, A / 2 - (b[1] + b[3]) / 2 * e); x.scale(e, e); o.desenha(x, { T: 1.23, sem: 0, anda: 0, fase: 0, pose: "", up: 9, itens: {} }); x.restore(); return;
    }
    if (tipo === "gente" && look === "papel") { // baixinho aparece baixinho; quem passa do quadro é reduzido até caber inteiro
      const faz = (q) => { const o = P.fazGente(nome, P.receita(P.GENTE[nome]), q); return (y) => o.desenha(y, { T: 1.23, sem: 0, anda: 0, fase: 0, pose: "parado", pa: "parado", up: 9, itens: {}, ex: "", olha: 0, esc: 1, boca: 0 }); };
      const [alto, lado] = this.mede(faz(.25)), e = Math.min(A / 222, (A - 14) / alto, (L / 2 - 4) / lado); x.save(); x.translate(L / 2, A - 7); x.scale(e, e); faz(e)(x); x.restore(); return;
    }
    if (tipo === "passagem") { // a troca no meio do caminho
      const [um, dois] = CENAS_PASSA, v = (this.saindo ??= {})[look] ??= await Motor.prepara({ ref: "mini", look, tela: Motor.folha(), etiqueta: "", primeira: true, ultima: true, op: { legendas: false, abertura: "nenhuma", aderecos: "nenhum" }, ...um }).then((q) => { q.quadro(1.2); return q.canvas; });
      const q = await Motor.prepara({ ref: "mini-1", look, tela: Motor.folha(), etiqueta: "", ultima: true, op: { legendas: false, passagens: nome, aderecos: "nenhum" }, antes: v, ...dois }), l = q.canvas.width; q.quadro(q.cena.entrada.dur * ({ sobe: .2, cai: .22, feed: .2, lado: .22, aviao: .3, amassa: .34, corte: 2 }[nome] || .44)); x.drawImage(q.canvas, 0, q.canvas.height * .1, l, l * A / L, 0, 0, L, A); if (nome === "corte") x.drawImage(v, 0, v.height * .1, l / 2 - 3, l * A / L, 0, 0, L / 2 - 2, A); return;
    }
    // cenários, grupos, cartões, efeitos, poses, aberturas e tudo nos outros visuais: uma cena de verdade, fotografada
    const cena = cenaDe(tipo, nome), t = Motor.folha();
    const q = await Motor.prepara({ ref: "mini", look: tipo === "look" ? nome : look, tela: t, etiqueta: "", primeira: true, ultima: true, ...cena, op: { legendas: false, abertura: "nenhuma", aderecos: "nenhum", ...cena.op } }), k = Math.max(.7, Math.min(q.DUR - .3, cena.t || 1.7)); q.quadro(k - .1); q.quadro(k);
    const [px, py, pw] = cena.corte || [0, 0, 1], l = t.width * pw, a = l * A / L; x.drawImage(t, t.width * px, t.height * py, l, a, 0, 0, L, A);
  },
};
/* uma cena curta que mostra bem cada tipo de coisa */
const FALA_MUDA = "Um dois *Deus* quatro cinco seis sete oito.";
const CENAS_PASSA = [{ fundo: "estudio", roteiro: "[=david@50x1.5.acena] Um dois três quatro cinco." }, { fundo: "campo", roteiro: "[=moises@30x1.3; =samaritana@72x1.25] Um dois três quatro cinco." }];
function cenaDe(tipo, nome) {
  if (tipo === "fundo") return { fundo: nome, roteiro: "Ali.", corte: [0, .12, 1] }; // palavra curta: o Cartaz estampa as compridas em cima do cenário
  if (tipo === "gente") return { fundo: "estudio", roteiro: `[=${nome}@50x1.7] ${FALA_MUDA}`, corte: [.14, .28, .72] };
  if (tipo === "formato") return { fundo: "campo", roteiro: `[=david@29x1.48.acena; =noe@71x1.4] ${FALA_MUDA}`, corte: [.06, .262, .88], op: { formato: nome, camera: "parada" } };
  if (tipo === "grupo") return { fundo: "campo", roteiro: `[=${nome}@50x1.25] ${FALA_MUDA}`, corte: [.02, .36, .96] };
  if (tipo === "coisa") return { fundo: "estudio", roteiro: `[=${nome}@50x1.5] ${FALA_MUDA}`, corte: [.1, .3, .8] };
  if (tipo === "pose") return { fundo: "estudio", roteiro: `[=david@50x1.7.${nome}] ${FALA_MUDA}`, corte: [.1, .26, .8] };
  if (tipo === "heroi") return { fundo: "estudio", roteiro: `[=david@50x1.5.acena] ${FALA_MUDA}`, corte: [.04, .2, .92] };
  if (tipo === "cara") return { fundo: "estudio", roteiro: `[=david@50x2.3+${nome}] ${FALA_MUDA}`, corte: [.2, .19, .6], mudo: true };
  if (tipo === "fx") return { fundo: "campo", roteiro: `[=david@50x1.4; fx ${nome}] ${FALA_MUDA}`, corte: [0, .16, 1], t: 2 };
  if (tipo === "cartao") return { fundo: "estudio", roteiro: `[${nome}] ${FALA_MUDA}`, corte: [0, .08, 1], t: 2.4 };
  if (tipo === "abertura") return { fundo: "estudio", roteiro: `[=david@50x1.5.explica${nome === "nenhuma" ? "; titulo:A *IA* PODE PREGAR?" : ""}] A *IA* pode pregar? Dois três quatro cinco seis sete oito nove dez.`, gancho: "A *IA* PODE PREGAR?", tema: "polemica", assunto: ["robo", "biblia", "pulpito", "celular", "igreja", "chip", "coracao", "lampada_ideia"], corte: [0, .1, 1], t: nome === "nenhuma" ? 1.7 : 1.35, op: { abertura: nome } };
  if (tipo === "look") return { fundo: "estudio", roteiro: `[=david@36x1.42.explica; =biblia@76x1.5; =notebook@76,-96x1.1; ~pomba@20,22; ~coracao@80,24] ${FALA_MUDA}`, corte: [0, .16, 1], t: 1.9 };
  return { fundo: "estudio", roteiro: "Uma cena." };
}
/* uma fileira de visuais com a figura de cada um, para escolher rolando para o lado */
const fitaLooks = (name, atual, rotulo = "Visual", so = null) => `<div class="fita" role="radiogroup" aria-label="${rotulo}">${state.canal.visuais.filter((v) => !so || so(v)).map((v) =>
  `<label class="fita-look" title="${esc(v.descricao)}"><input type="radio" name="${name}" value="${v.key}" ${v.key === atual ? "checked" : ""}><img src="${capaLook(v.key)}" alt="" width="66" height="88" loading="lazy"><span>${esc(v.nome)}</span></label>`).join("")}</div>`;
const capaLook = (k) => `${ESTUDIO}capas/${k}.webp?v=${VERSAO}`;
/* leva o visual escolhido para o meio da fileira */
const mostraFita = (raiz) => { const f = $(".fita", raiz), a = f && $("label:has(input:checked)", f); if (a) f.scrollLeft = a.offsetLeft - (f.clientWidth - a.offsetWidth) / 2; };
