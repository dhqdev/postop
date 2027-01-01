/* Acervo: tudo o que o estúdio sabe desenhar. A mesma grade serve de escolhedor dentro do editor. */
"use strict";

const TIPOS = {
  gente: ["Pessoas", "user", "gente"], mascote: ["Mascotes", "chip", "mascotes"], grupo: ["Grupos", "user", "grupos"], fundo: ["Cenários", "mountain", "fundos"], coisa: ["Objetos", "shapes", "coisas"],
  bicho: ["Animais", "sprout", "bichos"], ceu: ["Céu e ar", "sun", "ceu"], cartao: ["Cartões", "card", "blocos"], pose: ["Poses", "rocket", "poses"], cara: ["Expressões", "user", "caras"], fx: ["Efeitos", "sparkle", "fx"],
  formato: ["Formatos", "shapes", "formatos"], passagem: ["Passagens", "layers", "passagens"],
};
/* cartões de texto: [exemplo, para que serve, como escrever] */
const CARTOES = {
  titulo: ["titulo:HAJA *LUZ*", "Título de abertura", "Até 6 palavras. Coloque *asteriscos* na mais forte."],
  verso: ["verso:@Fp 4:6|oração", "Versículo", "Escreva só a referência. O texto da Bíblia entra sozinho. Depois da barra, a palavra em destaque."],
  frase: ["frase:Deus não perde o sinal.|", "Frase de impacto", "Uma frase curta."],
  lista: ["lista:ORAR/LER/SERVIR", "Lista", "Separe com / e coloque [item+] na fala, na hora de cada item."],
  codigo: ["codigo:genesis.py|haja = \"luz\" / executar(haja)", "Tela de código", "Nome do arquivo | linha um / linha dois"],
  terminal: ["terminal:$ orar --sem-parar / conexão estável", "Terminal", "$ comando / resposta"],
  chat: ["chat:Você: Deus me ouve? / Davi: Sempre.", "Conversa", "Você: pergunta / Nome: resposta"],
  busca: ["busca:como ter paz|João 14:27 / Filipenses 4:7", "Busca", "pergunta | resultado / resultado"],
  versus: ["versus:PRESSA / ansiedade|FÉ / descanso", "Comparação", "LADO A / item | LADO B / item"],
  igual: ["igual:ORAÇÃO|CONEXÃO", "Um é o outro", "UMA COISA | OUTRA"],
  erro: ["erro:ERRO 404|paz não encontrada", "Aviso de erro", "TÍTULO | detalhe"],
  ok: ["ok:ATUALIZADO|coração novo instalado", "Aviso de sucesso", "TÍTULO | detalhe"],
  notif: ["notif:Bíblia|Você tem uma promessa", "Notificação", "Aplicativo | mensagem"],
  barra: ["barra:Bateria da fé|80", "Barra de progresso", "Nome | número de 0 a 100"],
  conta: ["conta:365|dias com Deus", "Contador", "número | rótulo"],
  fluxo: ["fluxo:OUVIR / CRER / AGIR", "Passo a passo", "UM / DOIS / TRÊS"],
  grafico: ["grafico:Bateria da fé|Segunda 20, Quarta 45, Domingo 95", "Gráfico de barras", "Título | nome e número, separados por vírgula"],
  produto: ["produto:@", "Seu produto", "Mostra o produto escolhido na aba Postagem."],
  siga: ["siga:@", "Convite para seguir", "Entra na última cena, com o @ do canal."],
};
ICONS.mountain = '<path d="M2.5 20 9 9l3.5 6 2.5-3.75L21.5 20z"/><path d="M9 9V3.75l3.25 1.25L9 6.25"/>';

async function nomesDe(tipo, look) {
  await Motor.abre();
  const c = Papel.catalogo("papel");
  if (tipo === "formato") return c.formatos; if (tipo === "passagem") return Papel.catalogo(look).passagens;
  if (tipo === "cartao") return Object.keys(CARTOES).filter((k) => c.blocos.includes(k) || k === "lista");
  const vivo = (n) => n.startsWith("mascote_"); let l = tipo === "mascote" ? c.gente.filter(vivo) : tipo === "gente" ? c.gente.filter((n) => !vivo(n)) : c[TIPOS[tipo][2]];
  if (look !== "papel") { // no 3D: primeiro o que tem foto própria, depois os outros nomes da mesma foto; o que só existe em papel e cenário repetido não aparecem
    const m = await Mini.pecas3d(); if (tipo === "fundo") return l.filter((n) => n in (m.cenarios || {}));
    if (["coisa", "bicho", "ceu"].includes(tipo)) { await Papel.leMapa3d(); l = Papel.catalogo(look)[TIPOS[tipo][2]]; }
    const tem = ["gente", "mascote"].includes(tipo) ? m.elenco : ["coisa", "bicho", "ceu"].includes(tipo) ? m.pecas : null;
    if (tem) l = [...l].sort((a, b) => (b in tem) - (a in tem));
  }
  return tipo === "gente" ? ["david", ...l.filter((n) => !n.startsWith("david"))] : l;
}
const semAcento = (t) => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
const PROPORCAO = { fundo: [180, 260], gente: [170, 200], grupo: [220, 170], pose: [170, 200], cara: [170, 170], fx: [180, 220], cartao: [220, 240], mascote: [170, 190], formato: [200, 200], passagem: [180, 250] };
const MOTOR_DO = { bicho: "coisa", ceu: "coisa", mascote: "gente" }; // como o motor chama cada tipo
const nomePeca = (tipo, n) => tipo === "cartao" ? CARTOES[n][1] : tipo === "formato" ? state.canal.animacao.formato.find((f) => f.key === n)?.nome || n : bonito(n);
function celula(tipo, nome) {
  const [w, h] = PROPORCAO[tipo] || [170, 170], motor = MOTOR_DO[tipo] || tipo, alvo = tipo === "cartao" ? CARTOES[nome][0].replace(/^lista:.*/, "lista:ORAR/LER/SERVIR; item+") : nome;
  return `<button type="button" class="peca" data-nome="${esc(nome)}" title="${esc(nomePeca(tipo, nome))}"><canvas width="${w * 1.5}" height="${h * 1.5}" style="aspect-ratio:${w}/${h}" data-mini="${esc(motor)}:${esc(alvo)}"></canvas><span>${esc(nomePeca(tipo, nome))}</span></button>`;
}
/* desenha a grade em `raiz`; `ao(nome)` recebe a escolha */
async function gradeAcervo(raiz, tipo, look, busca, ao) {
  const vez = (raiz._vez = (raiz._vez || 0) + 1), nomes = await nomesDe(tipo, look); if (vez !== raiz._vez) return 0;
  const q = semAcento(busca || ""), l = nomes.filter((n) => !q || semAcento(`${nomePeca(tipo, n)} ${n}`).includes(q));
  // os cartões têm dois-pontos dentro do nome: o Mini separa só no primeiro
  raiz.innerHTML = l.length ? `<div class="pecas t-${tipo}">${l.map((n) => celula(tipo, n)).join("")}</div>` : empty("search", "Nada com esse nome", "Tente uma palavra mais curta.");
  raiz.onclick = (e) => { const b = e.target.closest("[data-nome]"); if (b) ao(b.dataset.nome); };
  Mini.observa(raiz, look);
  return l.length;
}
/* janela para escolher uma peça */
function escolhePeca(tipos, look, titulo, ao) {
  let tipo = tipos[0];
  modal(titulo, `<div class="toolbar"><div class="input-icon grow">${ic("search")}<input type="search" id="pq" placeholder="Procurar" autocomplete="off" aria-label="Procurar"></div>
    ${tipos.length > 1 ? radioChips("pt", tipos.map((t) => [t, TIPOS[t][0]]), tipo, "Tipo") : ""}</div><div id="pg" class="rolavel"></div>`, "", "larga");
  const desenha = () => gradeAcervo($("#pg"), tipo, look, $("#pq").value, (n) => { closeModal(); ao(n, tipo); }).catch((e) => toast(e.message, true));
  $("#pq").addEventListener("input", calma(desenha, 250));
  $$('[name="pt"]').forEach((r) => r.addEventListener("change", () => { tipo = r.value; desenha(); }));
  desenha();
}

/* ------------------------------------------------------------ a aba */
const USO = { gente: "=NOME@50x1.4", mascote: "=NOME@50x1.4", passagem: "passa NOME", grupo: "=NOME@50x1.1", coisa: "=NOME@75", bicho: "=NOME@70", ceu: "~NOME@75,20", pose: "david.NOME", cara: "david+NOME", fx: "fx NOME" };
routes["/acervo"] = async (query, vale) => {
  let tipo = TIPOS[query.get("tipo")] || ["sons", "musicas"].includes(query.get("tipo")) ? query.get("tipo") : pref("acervo", "gente"), look = pref("acervoLook", "papel");
  $("#view").innerHTML = pageHead("shapes", "Acervo", "Tudo o que os seus vídeos podem usar. Desenhado por código, sem custo e sem direito autoral de terceiros.") +
    `<div class="abas-rol" role="tablist" id="ac-abas">${[...Object.entries(TIPOS).map(([k, v]) => [k, v[0]]), ["musicas", "Músicas"], ["sons", "Sons"]].map(([k, n]) => `<button type="button" role="tab" data-t="${k}">${n}<small></small></button>`).join("")}</div>
    <div class="toolbar"><div class="input-icon grow">${ic("search")}<input type="search" id="ac-q" placeholder="Procurar" autocomplete="off" aria-label="Procurar no acervo"></div>
      <div id="ac-look">${radioChips("aclook", [["papel", "Papel"], ["cinema", "Cinema"], ["3d", "3D"]], look, "Visual")}</div></div><div id="ac"></div>`;
  const conta = async () => {
    const q = look; try { const n = Object.fromEntries(await Promise.all(Object.keys(TIPOS).map(async (k) => [k, (await nomesDe(k, k === "formato" ? "papel" : q)).length]))); n.musicas = state.canal.musicas.length; n.sons = SONS.length; if (q === look) $$("#ac-abas button").forEach((x) => { $("small", x).textContent = n[x.dataset.t]; }); } catch (e) { toast(e.message, true); }
  };
  const desenha = async () => {
    $$("#ac-abas button").forEach((b) => { const on = b.dataset.t === tipo; b.classList.toggle("active", on); b.setAttribute("aria-selected", String(on)); if (on) b.scrollIntoView({ block: "nearest", inline: "center" }); });
    savePref("acervo", tipo); savePref("acervoLook", look); const som = ["sons", "musicas"].includes(tipo); $("#ac-look").hidden = som || tipo === "formato";
    if (som) return listaSons($("#ac"), tipo, $("#ac-q").value);
    $("#ac").innerHTML = `<div class="carregando"><span class="roda"></span> Abrindo o estúdio…</div>`;
    const qual = tipo === "formato" ? "papel" : look; await gradeAcervo($("#ac"), tipo, qual, $("#ac-q").value, (n) => mostraPeca(tipo, n, qual));
  };
  $("#ac-abas").addEventListener("click", (e) => { const b = e.target.closest("[data-t]"); if (b) { tipo = b.dataset.t; $("#ac-q").value = ""; desenha().catch((x) => toast(x.message, true)); } });
  $("#ac-q").addEventListener("input", calma(() => desenha().catch((x) => toast(x.message, true)), 250));
  $$('[name="aclook"]').forEach((r) => r.addEventListener("change", () => { look = r.value; conta(); desenha().catch((x) => toast(x.message, true)); }));
  state.sai = () => { Mini.vigia?.disconnect(); Mini.fila = []; tocador.para(); };
  await dadosCanal(); if (!vale()) return; conta(); await desenha();
};
/* a peça se mexendo, com a deixa pronta para copiar */
function mostraPeca(tipo, nome, look) {
  const deixa = tipo === "cartao" ? CARTOES[nome][0] : tipo === "fundo" ? nome : (USO[tipo] || "=NOME@50").replace("NOME", nome), codigo = tipo === "fundo" ? deixa : `[${deixa}]`;
  const uso = tipo === "fundo" ? "Nome do cenário para usar em uma cena:" : tipo === "cartao" ? esc(CARTOES[nome][2]) : tipo === "passagem" ? "As passagens variam sozinhas. Para escolher esta, coloque no começo da cena que entra:" : "No roteiro, entre colchetes:";
  modal(esc(maiuscula(nomePeca(tipo, nome))), `<div class="peca-grande"><div id="pp"></div><div>${tipo === "formato" ? `<p>${esc(state.canal.animacao.formato.find((f) => f.key === nome).descricao)}</p><p class="muted">Vale para o vídeo inteiro, só no visual Papel. Escolha na aba <b>Visual</b> do vídeo, no <a href="#/piloto">piloto automático</a> ou como padrão nas <a href="#/configuracoes?aba=gravacao">Configurações</a>.</p>`
    : `<p class="muted">${uso}</p><div class="copy"><code>${esc(codigo)}</code><button type="button" class="btn small" data-act="copy" data-copy="${esc(codigo)}">${ic("copy", "sm")} Copiar</button></div>
    ${tipo === "passagem" ? "" : `<p class="small muted">No editor você não precisa copiar: use os botões de inserir abaixo de cada cena.</p>`}`}</div></div>`, "", "larga");
  const palco = caixaPalco($("#pp")), c = cenaDe(MOTOR_DO[tipo] || tipo, tipo === "cartao" ? deixa.replace(/^lista:.*/, "lista:ORAR/LER/SERVIR; item+") : nome);
  const cenas = tipo === "passagem" ? [0, 1, 0].map((i) => CENAS_PASSA[i]) : [c];
  palco.poe(cenas.map((x) => ({ fundo: x.fundo, etiqueta: "", roteiro: x.roteiro })), { look, legendas: false, ...(tipo === "passagem" ? { passagens: nome, repete: true } : c.op) }).then(() => palco.toca()).catch((e) => toast(e.message, true));
  const fecha = new MutationObserver(() => { if (!$("#pp")) { palco.acabaTudo(); fecha.disconnect(); } }); fecha.observe($("#modal-box"), { childList: true });
}

/* ------------------------------------------------------------ sons e músicas */
const SONS = ["amassa", "baque", "boing", "bolha", "brilho", "camelo", "certo", "chuva", "cidade", "clique", "coro", "digital", "erro", "festa", "fogo", "folha", "folha1", "harpa", "impacto", "magia", "mar", "neve", "noite", "notif", "ondas", "palmas", "passaros", "passos", "pop", "povo", "rasgo", "riacho", "servidor", "sino", "sopro", "subida", "tecla", "tic", "trombeta", "trovao", "vento", "vupt"];
/* um tocador só para amostras: apertar outra para a anterior */
const tocador = {
  a: new Audio(), url: "", b: null,
  toca(url, botao) { if (this.url === url && !this.a.paused) return this.para(); this.para(); this.url = url; this.b = botao; this.a.src = url; this.a.play().catch(() => toast("Não consegui tocar este som.", true)); if (botao) botao.innerHTML = ic("pause"); },
  para() { this.a.pause(); if (this.b) this.b.innerHTML = ic("play"); this.b = null; this.url = ""; },
};
tocador.a.addEventListener("ended", () => tocador.para());
ACTIONS.ouve = (d, el) => tocador.toca(d.url, el);
function listaSons(raiz, tipo, busca) {
  const q = semAcento(busca), m = tipo === "musicas";
  const l = (m ? state.canal.musicas.map((x) => ({ nome: x.nome, url: x.url, key: x.key, sua: x.sua })) : SONS.map((s) => ({ nome: s, url: `${ESTUDIO}sons/${s}.mp3`, key: s }))).filter((x) => !q || semAcento(x.nome).includes(q));
  raiz.onclick = null;
  raiz.innerHTML = (m ? `<label class="btn small sobe">${ic("plus", "sm")} Enviar minha música<input type="file" accept="audio/*" id="sobe-musica" hidden></label><p class="small muted">Use só músicas que você tem direito de usar. As que já vêm aqui são livres.</p>` : "") +
    `<div class="sons">${l.map((x) => `<div class="som"><button type="button" class="icon-btn" data-act="ouve" data-url="${esc(x.url)}" aria-label="Ouvir ${esc(x.nome)}">${ic("play")}</button><span class="t">${esc(bonito(x.nome))}</span>
      ${x.sua ? `<button type="button" class="icon-btn danger" data-act="apaga-musica" data-nome="${esc(x.key.slice(4))}" aria-label="Apagar ${esc(x.nome)}">${ic("trash")}</button>` : m ? "" : `<button type="button" class="icon-btn" data-act="copy" data-copy="[som ${esc(x.key)}]" title="Copiar deixa" aria-label="Copiar deixa">${ic("copy")}</button>`}</div>`).join("")}</div>`;
  $("#sobe-musica")?.addEventListener("change", (e) => mandaMusica(e.target.files[0]).then((ok) => ok && listaSons(raiz, tipo, "")));
}
async function mandaMusica(arq) {
  if (!arq) return false;
  const f = new FormData(); f.append("file", arq);
  try { state.canal.musicas = await api("/api/musicas", { method: "POST", body: f }); toast("Música enviada"); return true; } catch (e) { toast(e.message, true); return false; }
}
ACTIONS["apaga-musica"] = (d) => confirmBox("Apagar esta música?", "Os vídeos já gravados com ela não mudam.", "Apagar", async () => {
  state.canal.musicas = await api(`/api/musicas/${encodeURIComponent(d.nome)}`, { method: "DELETE" }); toast("Apagada"); refreshView();
});
