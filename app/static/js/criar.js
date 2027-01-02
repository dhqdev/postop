/* Criar vídeo: escolher o ponto de partida, editar as cenas com prévia ao vivo, visual, som e postagem. */
"use strict";

const ROUPAS = { terno: "Terno", moletom: "Moletom", camiseta: "Camiseta" };
const ROUPA_PAPEL = {
  terno: "roupa:#8E9AAC:terno:ceu gravata:#7FA9D6 sapato:#5A4032", moletom: "roupa:#2F3550:moletom:ama calca:#5C6B8C sapato:branco",
  camiseta: "roupa:#2B2A33:camisa:#4F6DA0 estampa:marca sapato:branco",
};
function traje(roupa) { // o personagem salvo, com a roupa deste vídeo
  const p = state.canal?.personagem || {}, base = p.receita || RECEITA_PADRAO, atual = p.roupa || "terno";
  if (!roupa || roupa === atual) return { receita: base, roupa: atual };
  const rosto = base.split(/\s+/).filter((q) => !["roupa", "gravata", "calca", "estampa", "sapato"].includes(q.split(":")[0]));
  return { receita: [...rosto, ROUPA_PAPEL[roupa]].join(" "), roupa };
}
const nomeTema = (k) => state.canal?.temas.find((t) => t.key === k)?.nome || "Sem tema";
const iconeTema = (k) => state.canal?.temas.find((t) => t.key === k)?.icone || "sparkle";
const seletorTemas = (name, valor, todos = "") => `<div class="chips rol" role="radiogroup" aria-label="Tema">${todos ? `<label class="chip"><input type="radio" name="${name}" value="" ${valor ? "" : "checked"}>${todos}</label>` : ""}${state.canal.temas.map((t) =>
  `<label class="chip ${t.quente ? "quente" : ""}"><input type="radio" name="${name}" value="${t.key}" ${t.key === valor ? "checked" : ""}>${ic(t.icone, "sm")}${esc(t.nome)}</label>`).join("")}</div>`;

routes["/criar"] = async (q, vale) => { await dadosCanal(); return q.get("id") ? editor(Number(q.get("id")), vale) : comeco(q, vale); };

/* ------------------------------------------------------------ começo: quatro caminhos */
async function comeco(q, vale) {
  const [roteiros, eps, radar] = await Promise.all([api("/api/roteiros"), api("/api/episodios?status=roteiro,aprovar_roteiro,erro,fila,gravando&limit=60"), api("/api/radar")]);
  if (!vale()) return;
  const livres = roteiros.filter((r) => !r.usado).length, quente = (r) => state.canal.temas.find((t) => t.key === r.tema)?.quente ? 1 : 0; let modo = q.get("modo") || (radar.ideias.length ? "alta" : "prontos");
  $("#view").innerHTML = pageHead("wand", "Criar vídeo", "Escolha por onde começar. Dá para mudar tudo depois, com a prévia do lado.") +
    `<div class="comecos" role="tablist">${[
      ["alta", "flame", "Em alta agora", radar.ideias.length ? `${plural(radar.ideias.length, "assunto do momento", "assuntos do momento")}, com a fonte` : "O radar procura na web o que está dando o que falar", "≈ R$ 0,01"],
      ["prontos", "book", "Roteiros prontos", `${livres} ainda não usados, com versículos conferidos`, "R$ 0,00"],
      ["ia", "sparkle", "Escrever com IA", "Você diz o assunto, ela escreve no formato do canal", "≈ R$ 0,01"],
      ["branco", "edit", "Começar do zero", "Uma cena vazia e o acervo inteiro à mão", "R$ 0,00"],
    ].map(([k, i, t, d, p]) => `<button type="button" role="tab" class="comeco" data-m="${k}">${ic(i, "lg")}<b>${t}</b><span>${d}</span><span class="tag ${p === "R$ 0,00" ? "free" : ""}">${p}</span></button>`).join("")}</div>
    <div id="cm"></div>${eps.length ? `<div class="section"><div class="section-head"><h2>Em andamento</h2></div><div class="card lista-ep">${eps.map(linhaEp).join("")}</div></div>` : ""}`;
  const desenha = () => {
    $$(".comeco").forEach((b) => { const on = b.dataset.m === modo; b.classList.toggle("active", on); b.setAttribute("aria-selected", String(on)); });
    if (modo === "alta") { $("#cm").innerHTML = `<section class="card" id="radar"></section>`; return montaRadar($("#radar"), radar); }
    if (modo === "ia") return formIa(q, () => vale() && modo === "ia"); if (modo === "branco") return formBranco();
    let tema = q.get("tema") || "";
    $("#cm").innerHTML = seletorTemas("rt", tema, "Todos") + `<div class="roteiros" id="rl"></div>`;
    const lista = () => { $("#rl").innerHTML = roteiros.filter((r) => !tema || r.tema === tema).sort((a, b) => a.usado - b.usado || quente(b) - quente(a)).map((r) => `<button type="button" class="roteiro ${r.usado ? "usado" : ""}" data-act="ver-roteiro" data-slug="${esc(r.slug)}">
      <span class="small muted ${quente(r) ? "quente" : ""}">${ic(iconeTema(r.tema), "sm")} ${esc(nomeTema(r.tema))}</span><b>${esc(r.titulo)}</b><span class="small muted">${r.cenas} cenas · ${Math.round(r.segundos)} s${r.usado ? " · já usado" : ""}</span></button>`).join("") || empty("book", "Nenhum roteiro pronto neste tema", "A IA escreve um em segundos, ou escolha outro tema."); };
    $$('[name="rt"]').forEach((r) => r.addEventListener("change", () => { tema = r.value; lista(); })); lista();
  };
  $(".comecos").addEventListener("click", (e) => { const b = e.target.closest("[data-m]"); if (b) { modo = b.dataset.m; desenha(); if (celular()) $("#cm").scrollIntoView({ behavior: "smooth", block: "start" }); } });
  desenha();
}
const linhaEp = (e) => `<a class="ep" href="#/criar?id=${e.id}"><span class="kind">${ic(LOOK[e.visual]?.[1] || "film")}</span><span class="body"><b class="t">${esc(e.titulo)}</b>
  <span class="meta">${LOOK[e.visual] ? `${LOOK[e.visual][0]} · ` : ""}${esc(nomeTema(e.tema))}${e.origem === "piloto" ? " · piloto" : ""}${e.quando ? ` · ${esc(fmtQuando(e.quando))}` : ""} · ${esc(fmtAgo(e.criado))}</span>${e.erro ? `<span class="err">${esc(e.erro.slice(0, 160))}</span>` : ""}</span>${badge(e.status)}</a>`;

/* espia um roteiro pronto se mexendo antes de escolher */
ACTIONS["ver-roteiro"] = async (d) => {
  const r = await api(`/api/roteiros/${d.slug}`); let look = lookPref();
  modal(esc(r.titulo), `<div class="espia"><div id="espia"></div><div class="espia-lado"><div class="field-label">Em que visual?</div>${fitaLooks("esl", look)}
    <ol class="falas">${r.cenas.map((c) => `<li>${esc(falada(c.texto))}</li>`).join("")}</ol></div></div>`,
    `<button type="button" class="btn" data-act="close">Voltar</button><button type="button" class="btn primary" id="usar">${ic("wand", "sm")} Usar este roteiro</button>`, "larga");
  mostraFita($("#modal-box"));
  const palco = caixaPalco($("#espia")), p = await post("/api/roteiros/conferir", { cenas: r.cenas });
  if (!$("#espia")) return;
  Motor.veste(state.canal.personagem);
  palco.poe(p.prontas, { look, musica: urlMusica(r.musica), legendas: true, ref: `espia${d.slug}`, ...jeito(), ...daAbertura(r, r.tema) }).then(() => palco.toca()).catch((e) => toast(e.message, true));
  const fecha = new MutationObserver(() => { if (!$("#espia")) { palco.acabaTudo(); fecha.disconnect(); } }); fecha.observe($("#modal-box"), { childList: true });
  $$('[name="esl"]').forEach((x) => x.addEventListener("change", () => { look = x.value; savePref("look", look); palco.poe(p.prontas, { look }); }));
  $("#usar").onclick = (ev) => ocupa(ev.currentTarget, "Abrindo…", async () => {
    const e = await post("/api/episodios", { visual: look, tema: r.tema, titulo: r.titulo, roteiro: r, slug: r.slug, opcoes: { musica: r.musica } });
    closeModal(); vai(`/criar?id=${e.id}`);
  }).catch((e) => toast(e.message, true));
};
/* o que a abertura usa do roteiro: a frase, o carimbo e o tipo que ele pede */
const daAbertura = (r, tema) => ({ tema: tema || "", gancho: r.gancho || "", selo: r.selo || "", tipo: r.abertura || "" });
const falada = (t) => t.replace(/\[[^\]]*\]/g, " ").replace(/\{([^}]+)\}/g, "“$1”").replace(/\*/g, "").replace(/\s+/g, " ").trim();
const urlMusica = (k) => k && k !== "nenhuma" ? state.canal.musicas.find((m) => m.key === k)?.url || "" : "";

/* a IA escreve */
async function formIa(q, vale) {
  const [produtos, est, ideias] = await Promise.all([api("/api/produtos"), post("/api/estimativa", { visual: "papel", roteiro_ia: true }), q.get("ideia") ? api("/api/ideias") : []]), semChave = !temChave();
  if (!vale()) return;
  const i = ideias.find((x) => x.id === Number(q.get("ideia"))), v = i ? { tema: i.tema, assunto: i.titulo, angulo: i.angulo, ref: i.referencia } : { tema: q.get("tema"), assunto: q.get("assunto"), angulo: q.get("angulo"), ref: q.get("ref") }, fato = i?.origem === "radar" && i.extra?.fato;
  $("#cm").innerHTML = `<form id="fi" class="card">
    ${semChave ? `<div class="callout">${ic("key")}<div>Falta a chave do OpenRouter para a IA escrever. <a href="#/configuracoes?aba=openrouter">Colocar a chave</a></div></div>` : ""}
    ${fato ? `<div class="callout ok">${ic("radar")}<div><b>O texto sai em cima deste fato:</b> ${esc(i.extra.fato)} ${fonteDe(i)}</div></div>` : ""}
    <div class="field-label">Tema</div>${seletorTemas("tema", v.tema || state.canal.temas[0].key)}
    <label style="margin-top:16px">Sobre o que é o vídeo?<textarea name="assunto" maxlength="2000" placeholder="Ex.: por que descansar no domingo é como reiniciar o sistema">${esc(v.assunto || "")}</textarea><span class="help">Pode deixar vazio: ela escolhe um assunto forte do tema.</span></label>
    <div class="row"><label>Versículo (opcional)<input name="referencia" maxlength="80" placeholder="Ex.: Êxodo 20:8" value="${esc(v.ref || "")}"></label>
      <label>Produto para citar no fim<select name="produto_id"><option value="">Nenhum</option>${produtos.filter((p) => p.ativo).map((p) => `<option value="${p.id}">${esc(p.nome)}</option>`).join("")}</select></label></div>
    <div class="field-label">Tamanho</div>${radioChips("tamanho", [["curto", "Curto (cerca de 40 s)"], ["medio", "Médio (passa de 1 minuto)"]], "curto", "Tamanho")}
    <div class="field-label" style="margin-top:16px">Visual</div>${fitaLooks("visual", lookPref())}
    <input type="hidden" name="angulo" value="${esc(v.angulo || "")}">
    <div class="form-fim"><span class="muted small">Custo desta escrita: cerca de <b>${preco(est)}</b>. Você revisa tudo antes de gravar.</span><button class="btn primary" ${semChave ? "disabled" : ""}>${ic("sparkle", "sm")} Escrever roteiro</button></div></form>`;
  mostraFita($("#fi"));
  $("#fi").addEventListener("submit", (ev) => {
    ev.preventDefault(); const f = Object.fromEntries(new FormData(ev.target)), prod = f.produto_id ? Number(f.produto_id) : null, ideia = i?.id || null; savePref("look", f.visual);
    ocupa($("button.primary", ev.target), "Escrevendo… leva uns 20 s", async () => {
      const r = await post("/api/roteiros/escrever", { tema: f.tema, assunto: f.assunto, angulo: f.angulo, referencia: f.referencia, tamanho: f.tamanho, produto_id: prod, ideia_id: ideia });
      const e = await post("/api/episodios", { visual: f.visual, tema: f.tema, titulo: r.roteiro.titulo, roteiro: r.roteiro, produto_id: prod, ideia_id: ideia, gastos: r.gastos });
      toast(`Roteiro escrito por ${fmtBrl(r.brl)}`); vai(`/criar?id=${e.id}`);
    }).catch((e) => toast(e.message, true));
  });
}
function formBranco() {
  $("#cm").innerHTML = `<form id="fb" class="card"><label>Título do vídeo<input name="titulo" required maxlength="120" placeholder="Ex.: O backup de Deus"></label><div class="field-label">Tema</div>${seletorTemas("tema", state.canal.temas[0].key)}
    <div class="form-fim"><span class="muted small">Você começa com uma cena de abertura e outra de despedida.</span><button class="btn primary">${ic("arrow", "sm")} Abrir editor</button></div></form>`;
  $("#fb").addEventListener("submit", async (ev) => {
    ev.preventDefault(); const f = Object.fromEntries(new FormData(ev.target));
    try {
      const e = await post("/api/episodios", { visual: lookPref(), tema: f.tema, titulo: f.titulo, roteiro: { titulo: f.titulo, tema: f.tema, legenda: "", hashtags: "#codigodafe #fe #tecnologia", musica: "codigo", cenas: [
        { fundo: "estudio", etiqueta: "", texto: `[=david@50x1.5.explica; titulo:${f.titulo.toUpperCase().slice(0, 40)}] Escreva aqui a primeira frase do seu vídeo.` },
        { fundo: "estudio", etiqueta: "", texto: "[=david@50x1.4.joinha; siga:@] Segue o canal, que amanhã tem mais." }] } });
      vai(`/criar?id=${e.id}`);
    } catch (e) { toast(e.message, true); }
  });
}

/* ------------------------------------------------------------ editor */
const VOZ_NOME = { pm_alex: "Alex", pm_santa: "Santa", pf_dora: "Dora" };
let E = null;
async function editor(id, vale) {
  const [ep, produtos] = await Promise.all([api(`/api/episodios/${id}`), api("/api/produtos")]);
  if (!vale()) return;
  const r = ep.roteiro || {}, o = ep.opcoes || {}, look = state.canal.visuais.some((v) => v.key === ep.visual) ? ep.visual : { "3d": "gibi", cinema: "neon" }[ep.visual] || "papel"; // os visuais aposentados viram o mais parecido
  E = { ep, produtos, r: { titulo: ep.titulo, gancho: r.gancho || "", selo: r.selo || "", abertura: r.abertura || "", legenda: r.legenda || "", hashtags: r.hashtags || "", musica: o.musica || r.musica || "codigo", tema: ep.tema, cenas: r.cenas || [] }, o: { ...o }, look, prontas: [], avisos: [], falas: [], resumo: { segundos: 40 }, vozes: ep.vozes || {}, est: null };
  const preso = ["fila", "gravando", "postando"].includes(ep.status);
  if (!E.r.cenas.length && !preso) { $("#view").innerHTML = pageHead("edit", esc(ep.titulo), "Este vídeo ainda não tem roteiro.") + `<div class="card">${ep.erro ? `<div class="callout">${ic("alert")}<div>${esc(ep.erro)}</div></div>` : ""}${empty("sparkle", "O roteiro nasce na gravação", "O piloto escolhe o roteiro quando começa a gravar.", `<button type="button" class="btn primary" data-act="ep-tenta" data-id="${ep.id}">${ic("retry", "sm")} Tentar agora</button><button type="button" class="btn danger" data-act="ep-apaga" data-id="${ep.id}">Apagar</button>`)}</div>`; return; }
  $("#view").innerHTML = `<div class="ed-topo"><a class="icon-btn" href="#/criar" title="Voltar" aria-label="Voltar">${ic("chevron", "gira-e")}</a><input id="ed-titulo" value="${esc(E.r.titulo)}" maxlength="120" aria-label="Título do vídeo"><span id="ed-salvo" class="small muted" role="status"></span>
      <details class="menu"><summary class="icon-btn" title="Mais" aria-label="Mais opções">${ic("dots")}</summary><div><button type="button" data-act="ep-copia" data-id="${ep.id}">${ic("copy", "sm")} Fazer uma cópia</button><button type="button" data-act="ep-apaga" data-id="${ep.id}">${ic("trash", "sm")} Apagar</button></div></details></div>
    <div id="ed-aviso"></div>
    <div class="editor"><section class="ed-previa" aria-label="Prévia"><div id="ed-palco"></div></section>
      <section class="ed-corpo"><div class="tabs cheias" role="tablist" id="ed-abas">${[["roteiro", "text", "Roteiro"], ["visual", "palette", "Visual"], ["som", "music", "Som e voz"], ["post", "send", "Postagem"]].map(([k, i, t]) => `<button type="button" role="tab" data-aba="${k}">${ic(i)}<span>${t}</span></button>`).join("")}</div><div id="ed-aba"></div></section></div>
    <div class="actionbar" id="ed-pe"></div>`;
  E.palco = caixaPalco($("#ed-palco"), `<div id="ed-extra"></div>`);
  E.palco.aoAvisar = (i, erros) => { E.errosMotor = { ...(E.errosMotor || {}), [i]: erros }; pintaAvisos(); };
  E.palco.aoMudarFora = () => { $$(".cena").forEach((c, i) => c.classList.toggle("tocando", i === E?.palco.i)); };
  state.sai = async () => { const e = E; E = null; e.palco.acabaTudo(); gravador.larga(); tocador.para(); if (e.sujo) await grava(e); Motor.veste(state.canal?.personagem); };
  $("#ed-titulo").addEventListener("input", (e) => { E.r.titulo = e.target.value; mudou(); });
  $("#ed-abas").addEventListener("click", (e) => { const b = e.target.closest("[data-aba]"); if (b) abre(b.dataset.aba); });
  avisoTopo(); abre(sessionStorage.getItem("edAba") || "roteiro"); rodape(); confere(true); precos();
  if (o.voz === "minha" || Object.keys(E.vozes).length) carregaFalas();
  if (preso) acompanha();
}
/* guarda sozinho, um pouco depois da última mudança */
const agendaGravar = calma(() => E && grava(E).catch((e) => { const s = $("#ed-salvo"); if (s) s.textContent = "não salvo"; toast(e.message, true); }), 1100);
function mudou(cenas = false) { if (!E) return; E.sujo = true; const s = $("#ed-salvo"); if (s) s.textContent = "salvando…"; agendaGravar(); if (cenas) confereJa(); }
async function grava(e) {
  e.sujo = false;
  const d = await api(`/api/episodios/${e.ep.id}`, { method: "PATCH", body: { titulo: e.r.titulo || "Sem título", visual: e.look, roteiro: e.r, opcoes: e.o, produto_id: e.ep.produto_id || null, quando: e.ep.quando || null } });
  if (e !== E) return; e.est = d.estimativa; e.vozes = d.vozes || {}; if (!e.sujo) $("#ed-salvo").textContent = "salvo"; rodape(); if (e.comVoz) carregaFalas();
}
const confereJa = calma(() => confere(), 650);
async function confere(primeira = false) {
  const e = E; if (!e) return;
  try {
    const d = await post("/api/roteiros/conferir", { cenas: e.r.cenas, produto_id: e.ep.produto_id || null }); if (e !== E) return;
    e.prontas = d.prontas; e.avisos = d.avisos; e.resumo = d.resumo; e.errosMotor = {}; pintaAvisos(); await poePalco(); if (primeira && !e.palco.on) e.palco.retrata(0); rodape();
  } catch (x) { if (e === E) { e.avisos = [x.message]; pintaAvisos(); } }
}
function poePalco() {
  const roupa = traje(E.o.roupa); Motor.veste(roupa);
  const prod = E.produtos.find((p) => p.id === E.ep.produto_id);
  return E.palco.poe(E.prontas.map((c, i) => ({ ...c, voz: E.falas[i] || null })), { look: E.look, ref: `ep${E.ep.id}`, ...jeito(E.o), ...daAbertura(E.r, E.r.tema), traje: roupa.receita, legendas: E.o.legendas !== false, musica: urlMusica(E.o.musica || E.r.musica), volMusica: E.o.vol_musica ?? .45, volSons: E.o.vol_sons ?? 1, foto: prod?.imagem || "" }).catch((e) => toast(e.message, true));
}
function pintaAvisos() {
  const doMotor = E.errosMotor || {};
  $$(".cena").forEach((c, i) => { const l = [...E.avisos.filter((a) => new RegExp(`cena ${i + 1}\\b`, "i").test(a)), ...(doMotor[i] || [])]; $(".aviso", c).innerHTML = l.length ? `${ic("alert", "sm")} ${esc([...new Set(l)].join(" · "))}` : ""; });
  const gerais = E.avisos.filter((a) => !/cena \d+/i.test(a)); const g = $("#cenas-aviso"); if (g) g.innerHTML = gerais.length ? `<div class="callout">${ic("alert")}<div>${gerais.map(esc).join("<br>")}</div></div>` : "";
}
function avisoTopo() {
  const s = E.ep.status, el = $("#ed-aviso");
  el.innerHTML = s === "aprovar_roteiro" ? `<div class="callout ok">${ic("eye")}<div>O piloto deixou este roteiro para você ler${E.ep.quando ? `. Post marcado para <b>${esc(fmtQuando(E.ep.quando))}</b>` : ""}.</div><button type="button" class="btn small primary" id="aprova">${ic("check", "sm")} Aprovar e gravar</button></div>`
    : s === "erro" ? `<div class="callout">${ic("alert")}<div>${esc(E.ep.erro || "A última gravação falhou.")}</div></div>`
    : E.ep.video_id ? `<div class="callout ok">${ic("film")}<div>Este roteiro já foi gravado${E.ep.gasto?.brl > 0 ? ` e custou <b>${fmtBrl(E.ep.gasto.brl)}</b> de IA` : ""}. Se você gravar de novo, sai um vídeo novo.</div><a class="btn small" href="#/videos?novo=${E.ep.video_id}">Ver o vídeo</a></div>` : "";
  $("#aprova")?.addEventListener("click", (e) => ocupa(e.currentTarget, "Enviando…", async () => { if (E.sujo) await agendaGravar.ja(); await post(`/api/episodios/${E.ep.id}/aprovar`); toast("Aprovado. Já está na fila de gravação."); vai("/fila"); }).catch((x) => toast(x.message, true)));
}
function abre(aba) {
  sessionStorage.setItem("edAba", aba); $$("#ed-abas button").forEach((b) => { const on = b.dataset.aba === aba; b.classList.toggle("active", on); b.setAttribute("aria-selected", String(on)); });
  gravador.larga(); tocador.para(); ({ roteiro: abaRoteiro, visual: abaVisual, som: abaSom, post: abaPost }[aba] || abaRoteiro)($("#ed-aba"));
}
function rodape() {
  const pe = $("#ed-pe"); if (!pe || !E) return; if (E.andando) return;
  const est = E.est || E.ep.estimativa, seg = Math.round(E.resumo.segundos || 0);
  pe.innerHTML = `<div class="sum"><b>${LOOK[E.look][0]}</b> · ${seg} s de vídeo${E.sujo ? "" : est ? `<br>${est.gratis ? `<span class="tag free">R$ 0,00</span>` : `<span class="tag paid">≈ ${preco(est)}</span>`} <span class="nobr">≈ ${fmtMin(est.minutos_vm)} na VM</span>` : ""}</div><button type="button" class="btn primary lg" id="gravar">${ic("film", "sm")} Gravar vídeo</button>`;
  $("#gravar").onclick = () => confirmaGravar();
}

/* ------------------------------------------------------------ aba Roteiro */
const realca = (t) => esc(t).replace(/\[[^\]]*\]?/g, (m) => `<span class="dx">${m}</span>`).replace(/\{[^}]*\}?/g, (m) => `<i class="vs">${m}</i>`).replace(/\*([^*[\]]+)\*/g, "<b>*$1*</b>") + "\n";
function abaRoteiro(raiz) {
  raiz.innerHTML = `${caixaAbertura()}<p class="small muted dica">Escreva o que a voz vai falar. O que está <span class="dx">[entre colchetes]</span> aparece na tela na hora da palavra seguinte: use os botões embaixo de cada cena para colocar.</p><div id="cenas-aviso"></div><div class="cenas">${E.r.cenas.map(caixaCena).join("")}</div>
    <div class="row" style="margin-top:14px"><button type="button" class="btn" data-c="nova">${ic("plus", "sm")} Nova cena</button><a class="btn ghost" href="#/criar?modo=ia&tema=${esc(E.ep.tema)}">${ic("sparkle", "sm")} Outro roteiro com IA</a></div>`;
  Mini.observa(raiz, E.look); pintaAvisos(); mostraFita(raiz);
  const reve = calma(() => E && poePalco().then(() => { if (E && !E.palco.on) E.palco.retrata(0); }), 500);
  raiz.onchange = (e) => { if (e.target.name === "abertura") escolheAbertura(e.target.value); };
  raiz.oninput = (e) => {
    if (e.target.name === "gancho" || e.target.name === "selo") { E.r[e.target.name] = e.target.value; mudou(); return reve(); }
    const c = e.target.closest(".cena"); if (!c) return; const i = +c.dataset.i;
    if (e.target.tagName === "TEXTAREA") { E.r.cenas[i].texto = e.target.value; $("pre", c).innerHTML = realca(e.target.value); } else if (e.target.classList.contains("etq")) E.r.cenas[i].etiqueta = e.target.value;
    mudou(true);
  };
  raiz.onfocusin = (e) => { const c = e.target.closest(".cena"); if (c) { $$(".cena", raiz).forEach((x) => x.classList.toggle("sel", x === c)); if (e.target.tagName === "TEXTAREA" && !E.palco.on && E.palco.i !== +c.dataset.i) E.palco.retrata(+c.dataset.i); } };
  raiz.onclick = (e) => { const b = e.target.closest("[data-c]"); if (b) mexeCena(b.dataset.c, +(b.closest(".cena")?.dataset.i ?? -1), b); };
}
/* a abertura do vídeo: a frase, o carimbo e o tipo, com a figura de cada um no visual escolhido */
function caixaAbertura() {
  const j = jeito(E.o).abertura, A = state.canal.animacao.abertura, sem = j === "nenhuma";
  return `<section class="card abre-cx"><div class="section-head"><h2>${ic("bolt", "sm")} Abertura</h2><button type="button" class="btn small" data-c="abre" ${sem ? "disabled" : ""}>${ic("play", "sm")} Ver</button></div>
    <div class="row abre-t"><label>Frase de impacto<input name="gancho" maxlength="90" value="${esc(E.r.gancho)}" placeholder="Vazio: usa o título da primeira cena"></label><label>Carimbo<input name="selo" maxlength="18" value="${esc(E.r.selo)}" placeholder="Ex.: POLÊMICA"></label></div>
    <div class="fita" role="radiogroup" aria-label="Tipo de abertura">${A.map((a) => `<label class="fita-look" title="${esc(a.descricao)}"><input type="radio" name="abertura" value="${a.key}" ${a.key === j ? "checked" : ""}>${a.key === "variadas" ? `<span class="fita-ic">${ic("shuffle", "lg")}</span>` : `<canvas width="132" height="176" data-mini="abertura:${a.key}"></canvas>`}<span>${esc(a.nome)}</span></label>`).join("")}</div>
    <p class="help" data-diz="abertura">${esc(A.find((a) => a.key === j).descricao)}</p></section>`;
}
function escolheAbertura(v) {
  E.o.abertura = v; $$('[data-diz="abertura"]').forEach((p) => { p.textContent = state.canal.animacao.abertura.find((x) => x.key === v).descricao; }); const b = $('[data-c="abre"]'); if (b) b.disabled = v === "nenhuma"; mudou();
  poePalco().then(() => E && tocaPrevia(0));
}
function caixaCena(c, i) {
  return `<article class="cena" data-i="${i}"><header><span class="num">${i + 1}</span><button type="button" class="fundo-btn" data-c="fundo" title="Trocar cenário"><canvas width="120" height="120" data-mini="fundo:${esc(c.fundo)}" data-look="papel"></canvas><span>${esc(bonito(c.fundo))}</span></button>
      <input class="etq" value="${esc(c.etiqueta || "")}" maxlength="24" placeholder="Etiqueta" aria-label="Etiqueta da cena ${i + 1}" title="Selo pequeno no canto (opcional)">
      <button type="button" class="icon-btn" data-c="ver" title="Ver esta cena" aria-label="Ver a cena ${i + 1}">${ic("play")}</button>
      <details class="menu"><summary class="icon-btn" aria-label="Opções da cena ${i + 1}">${ic("dots")}</summary><div><button type="button" data-c="sobe">${ic("up", "sm")} Subir</button><button type="button" data-c="desce">${ic("down", "sm")} Descer</button><button type="button" data-c="copia">${ic("copy", "sm")} Duplicar</button><button type="button" data-c="tira">${ic("trash", "sm")} Apagar cena</button></div></details></header>
    <div class="ta"><pre aria-hidden="true">${realca(c.texto)}</pre><textarea spellcheck="true" lang="pt-BR" aria-label="Texto da cena ${i + 1}">${esc(c.texto)}</textarea></div>
    <div class="poe">${[["pessoa", "user", "Pessoa"], ["objeto", "shapes", "Objeto"], ["cartao", "card", "Cartão"], ["pose", "rocket", "Pose"], ["efeito", "sparkle", "Efeito"], ["verso", "book", "Versículo"], ["som", "volume", "Som"], ["forte", "star", "Destaque"]].map(([k, n, t]) => `<button type="button" class="chip" data-c="${k}">${ic(n, "sm")}${t}</button>`).join("")}</div><p class="aviso warn-text small"></p></article>`;
}
function mexeCena(q, i, b) {
  const L = E.r.cenas, c = L[i], ta = i >= 0 ? $(`.cena[data-i="${i}"] textarea`) : null, look = E.look;
  const redesenha = (foco) => { abaRoteiro($("#ed-aba")); mudou(true); if (foco != null) { const x = $(`.cena[data-i="${foco}"]`); x?.scrollIntoView({ block: "center", behavior: "smooth" }); } };
  if (q === "nova") { if (L.length >= 20) return toast("São no máximo 20 cenas.", true); L.splice(Math.max(1, L.length - 1), 0, { fundo: "campo", etiqueta: "", texto: "[=david@50x1.4.explica] Escreva a fala desta cena." }); return redesenha(Math.max(1, L.length - 2)); }
  if (q === "ver") return tocaPrevia(i);
  if (q === "abre") return tocaPrevia(0);
  if (q === "sobe" || q === "desce") { const j = i + (q === "sobe" ? -1 : 1); if (j < 0 || j >= L.length) return; [L[i], L[j]] = [L[j], L[i]]; return redesenha(j); }
  if (q === "copia") { L.splice(i + 1, 0, { ...c }); return redesenha(i + 1); }
  if (q === "tira") { if (L.length < 2) return toast("O vídeo precisa de pelo menos uma cena.", true); L.splice(i, 1); return redesenha(Math.min(i, L.length - 1)); }
  E.palco.pausa();
  const poe = (d) => insere(ta, d);
  if (q === "fundo") return escolhePeca(["fundo"], look, "Escolher cenário", (n) => { c.fundo = n; redesenha(i); });
  if (q === "pessoa") return escolhePeca(["gente", "mascote", "grupo"], look, "Quem entra na cena?", (n, t) => poe(t === "grupo" ? `=${n}@50x1.1` : `=${n}@72x1.2`));
  if (q === "objeto") return escolhePeca(["coisa", "bicho", "ceu"], look, "O que aparece?", (n, t) => poe(t === "ceu" ? `~${n}@76,24` : `=${n}@76`));
  if (q === "pose") { const quem = [...new Set([...c.texto.matchAll(/[=<>^_*~|%]([a-z_][a-z0-9_]*)/g)].map((m) => m[1]))].filter((n) => Papel?.catalogo().gente.includes(n)); return escolhePeca(["pose", "cara"], look, `Como ${quem.includes("david") || !quem.length ? "você" : bonito(quem[0])} fica?`, (n, t) => poe(`${quem.includes("david") || !quem.length ? "david" : quem[0]}${t === "cara" ? "+" : "."}${n}`)); }
  if (q === "efeito") return escolhePeca(["fx"], look, "Efeito na cena", (n) => poe(`fx ${n}`));
  if (q === "som") { modal("Som na hora da palavra", `<div class="sons">${SONS.map((s) => `<div class="som"><button type="button" class="icon-btn" data-act="ouve" data-url="${ESTUDIO}sons/${s}.mp3" aria-label="Ouvir ${s}">${ic("play")}</button><button type="button" class="t" data-som="${s}">${bonito(s)}</button></div>`).join("")}</div>`, "", "larga"); $("#modal-box").onclick = (e) => { const s = e.target.closest("[data-som]"); if (s) { $("#modal-box").onclick = null; tocador.para(); closeModal(); poe(`som ${s.dataset.som} .5`); } }; return; }
  if (q === "forte") { let [a, z] = [ta.selectionStart, ta.selectionEnd]; const t = ta.value; if (a === z) { while (a > 0 && /[\p{L}\p{N}]/u.test(t[a - 1])) a--; while (z < t.length && /[\p{L}\p{N}]/u.test(t[z])) z++; } if (a === z) return toast("Toque em uma palavra da fala antes.", true); return escreve(ta, t.slice(0, a) + "*" + t.slice(a, z) + "*" + t.slice(z), z + 2); }
  if (q === "verso") { modal("Versículo", `<form id="fv"><label>Referência<input name="ref" required autofocus placeholder="Ex.: João 3:16 ou Salmos 23:1-3" maxlength="60"></label>${optionCards("jeito", [["mostra", "card", "Mostrar na tela", "O texto aparece num cartão"], ["fala", "mic", "Ler em voz alta", "A narração lê o texto exato"], ["ambos", "book", "As duas coisas", "Aparece e é lido"]], "ambos", "Como usar")}<p class="help" style="margin-top:12px">O texto vem da Bíblia Portuguesa Mundial, palavra por palavra.</p><div class="modal-foot"><button class="btn primary">Colocar</button></div></form>`);
    $("#fv").onsubmit = (e) => { e.preventDefault(); const f = new FormData(e.target), r = f.get("ref").trim(), j = f.get("jeito"); closeModal(); if (j !== "fala") insere(ta, `verso:@${r}`); if (j !== "mostra") escreve(ta, ta.value.trimEnd() + ` {${r}}`); }; return; }
  if (q === "cartao") { modal("Que cartão?", `<div class="lista-cartoes">${Object.entries(CARTOES).filter(([k]) => k !== "verso").map(([k, [ex, n, d]]) => `<button type="button" class="option" data-k="${k}">${ic("card")}<span><b>${n}</b><span class="d">${esc(d)}</span></span></button>`).join("")}</div>`, "", "larga");
    $("#modal-box").onclick = (e) => { const k = e.target.closest("[data-k]")?.dataset.k; if (!k) return; $("#modal-box").onclick = null; const [ex, n, d] = CARTOES[k], cru = ex.slice(ex.indexOf(":") + 1); if (cru === "@") { closeModal(); return poe(ex); }
      modal(n, `<form id="fc"><label>Texto<textarea name="t" autofocus rows="3">${esc(cru)}</textarea><span class="help">${esc(d)}</span></label><div id="fc-ve"></div><div class="modal-foot"><button class="btn primary">Colocar na cena</button></div></form>`);
      $("#fc").onsubmit = (ev) => { ev.preventDefault(); const t = $("textarea", ev.target).value.replace(/[[\]]/g, "").replace(/\s*\n\s*/g, " / ").trim(); closeModal(); if (t) poe(`${k}:${t}`); }; }; }
}
/* põe a deixa no lugar do cursor: dentro dos colchetes, se já estiver neles, ou antes da palavra */
function insere(ta, deixa) {
  const s = ta.value; let p = ta.selectionStart ?? 0; const a = s.lastIndexOf("[", p - 1), f = a >= 0 ? s.indexOf("]", a) : -1;
  if (a >= 0 && f >= p) return escreve(ta, `${s.slice(0, f)}; ${deixa}${s.slice(f)}`, f + deixa.length + 2);
  while (p > 0 && /\S/.test(s[p - 1])) p--;
  const cola = s.slice(0, p).match(/\]\s*$/); // logo depois de outra deixa: junta na mesma
  if (cola) { const k = s.slice(0, p).lastIndexOf("]"); return escreve(ta, `${s.slice(0, k)}; ${deixa}${s.slice(k)}`, k + deixa.length + 2); }
  escreve(ta, `${s.slice(0, p)}[${deixa}] ${s.slice(p)}`, p + deixa.length + 3);
}
function escreve(ta, texto, cursor) { ta.value = texto; ta.dispatchEvent(new Event("input", { bubbles: true })); ta.focus(); if (cursor != null) ta.setSelectionRange(cursor, cursor); }

/* ------------------------------------------------------------ aba Visual */
/* o jeito da animação deste vídeo: o que foi escolhido nele ou o padrão das Configurações */
const jeito = (o = {}) => Object.fromEntries(Object.entries(state.canal.animacao).map(([k, l]) => [k, [o[k], valor(k)].find((v) => l.some((x) => x.key === v)) || l[0].key]));
const visualDe = (k) => state.canal.visuais.find((v) => v.key === k) || state.canal.visuais[0];
/* os formatos de personagem com a figura de cada um (só os que combinam com o visual); `tipo` radio (um) ou checkbox (vários) */
const gradeFormatos = (name, marcados, tipo = "radio", look = "papel") => `<div class="formatos" role="${tipo === "radio" ? "radiogroup" : "group"}" aria-label="Formato dos personagens">${state.canal.animacao.formato.filter((f) => visualDe(look).formatos.includes(f.key)).map((f) =>
  `<label class="formato" title="${esc(f.descricao)}"><input type="${tipo}" name="${name}" value="${f.key}" ${marcados.includes(f.key) ? "checked" : ""}><canvas width="220" height="220" data-mini="formato:${f.key}"></canvas><span>${esc(f.nome)}</span></label>`).join("")}</div>`;
function cartaoJeito() {
  const j = jeito(E.o), A = state.canal.animacao, diz = (k) => esc(A[k].find((x) => x.key === j[k]).descricao), op = (k) => A[k].map((x) => [x.key, esc(x.nome)]), F = visualDe(E.look).formatos; if (!F.includes(j.formato)) j.formato = "variado";
  return `<h2>Animação</h2><div class="field-label">Formato dos personagens</div>${gradeFormatos("formato", [j.formato], "radio", E.look)}<p class="help" data-diz="formato">${diz("formato")}</p>
    <div class="field-label">Objetos que pulam na tela</div>${radioChips("aderecos", op("aderecos"), j.aderecos, "Objetos que pulam na tela")}<p class="help" data-diz="aderecos">${diz("aderecos")}</p>
    <div class="field-label">Passagem de uma cena para outra</div>${radioChips("passagens", op("passagens"), j.passagens, "Passagens")}<p class="help" data-diz="passagens">${diz("passagens")}</p>
    <div class="field-label">Câmera</div>${radioChips("camera", op("camera"), j.camera, "Câmera")}<p class="help" data-diz="camera">${diz("camera")}</p>`;
}
const precos = calma(async () => {
  const e = E; if (!e) return;
  e.comp = await post("/api/estimativas", { cenas: Math.max(1, e.r.cenas.length), segundos: Math.max(5, e.resumo.segundos || 40), tamanho: e.o.tamanho || valor("video_size"), ia_modo: e.o.ia_modo || "cenario", modelo_imagem: e.o.modelo_imagem || "", modelo_video: e.o.modelo_video || "", resolucao: e.o.resolucao || "720p" });
  if (e === E && $("#ed-looks")) { pintaPrecos(); contaLook(); }
}, 250);
function pintaPrecos() {
  for (const [k, v] of Object.entries(E.comp.visuais)) { const t = $(`[data-preco="${k}"]`); if (t) { t.textContent = v.gratis ? "R$ 0,00" : `≈ ${preco(v)}`; t.className = `tag ${v.gratis ? "free" : "paid"}`; } }
  for (const [k, v] of Object.entries(E.comp.modos)) { const t = $(`[data-modo="${k}"]`); if (t) t.textContent = `≈ ${preco(v)}`; }
  const d = $("#conta-ia"); if (d) { const v = E.comp.visuais.ia; d.innerHTML = tabelaItens(v) + (E.comp.teto_brl > 0 && E.comp.mes_brl + v.brl > E.comp.teto_brl ? `<p class="warn-text small">${ic("alert", "sm")} Passa do seu teto do mês (${fmtBrl(E.comp.teto_brl)}; já foram ${fmtBrl(E.comp.mes_brl)}).</p>` : ""); }
}
const tabelaItens = (v) => `<table class="conta"><tbody>${v.itens.map((i) => `<tr><td>${esc(i.nome)}${i.qtd > 1 ? ` <span class="muted">× ${i.qtd}</span>` : ""}<br><span class="small muted">${esc(i.fonte)}</span></td><td>${fmtBrl(i.brl)}</td></tr>`).join("")}<tr class="soma"><td>Total previsto</td><td>${preco(v)}</td></tr></tbody></table><p class="small muted">US$ 1 = ${fmtBrl(v.dolar)} já com IOF e a taxa do OpenRouter.</p>`;
/* o que o visual escolhido é, quanto custa e quanto demora */
function contaLook() { const el = $("#look-diz"); if (!el) return; const v = visualDe(E.look), c = E.comp?.visuais[E.look]; el.innerHTML = `<b>${esc(v.nome)}.</b> ${esc(v.descricao)}${c ? ` <span class="nobr">≈ ${fmtMin(c.minutos_vm)} na VM.</span>` : ""}`; }
function abaVisual(raiz) {
  raiz.innerHTML = `<div class="galeria" id="ed-looks" role="radiogroup" aria-label="Visual do vídeo">${state.canal.visuais.map((v) => `<label class="gal" title="${esc(v.descricao)}"><input type="radio" name="look" value="${v.key}" ${v.key === E.look ? "checked" : ""}><img src="${capaLook(v.key)}" alt="" width="270" height="360" loading="lazy"><b>${esc(v.nome)}</b><span class="tag" data-preco="${v.key}">…</span></label>`).join("")}</div>
    <p class="help" id="look-diz"></p><div id="ed-ia"></div><div class="card" id="ed-jeito"></div>
    <div class="card"><div class="field-label">Sua roupa neste vídeo</div>${radioChips("roupa", Object.entries(ROUPAS), E.o.roupa || state.canal.personagem.roupa || "terno", "Roupa")}
      <div class="field-label" style="margin-top:18px">Qualidade</div>${radioChips("tamanho", [["cheio", "1080p, máxima"], ["leve", "720p, grava 2× mais rápido"]], E.o.tamanho || (valor("video_size").startsWith("leve") ? "leve" : "cheio"), "Qualidade")}
      <div style="margin-top:8px">${toggle("legendas", "Legenda palavra por palavra", "Muita gente assiste sem som.", E.o.legendas !== false)}</div></div>`;
  const ia = () => {
    const el = $("#ed-ia"); if (E.look !== "ia") { el.innerHTML = ""; return; }
    const M = state.modelos, modo = E.o.ia_modo || "cenario", arte = E.o.arte || valor("arte") || state.canal.artes[0].key;
    el.innerHTML = `<div class="card">${temChave() ? "" : `<div class="callout">${ic("key")}<div>Este visual precisa da chave do OpenRouter. <a href="#/configuracoes?aba=openrouter">Colocar a chave</a></div></div>`}<div class="field-label">O que a IA faz</div>
      ${optionCards("ia_modo", [["cenario", "image", "Só os cenários", "Você, os objetos e os textos entram por cima, como figurinhas. É o que sai mais parecido de um vídeo para o outro."], ["cena", "sparkle", "Cenas inteiras", "A IA desenha você e os outros nas cenas do meio."], ["video", "film", "Cenas em vídeo", "As cenas do meio ganham movimento feito por IA."]].map((x) => [...x, `<span class="tag paid" data-modo="${x[0]}">…</span>`]), modo, "O que a IA faz")}
      <div class="field-label" style="margin-top:18px">Estilo da ilustração</div>${radioChips("arte", state.canal.artes.map((a) => [a.key, esc(a.nome)]), arte, "Estilo da ilustração")}<p class="help" id="arte-diz">${esc(state.canal.artes.find((a) => a.key === arte)?.descricao || "")}</p>
      ${M ? `<div class="row" style="margin-top:16px"><label>IA de imagem<select name="modelo_imagem">${M.imagens.map((m) => `<option value="${esc(m.id)}" ${m.id === (E.o.modelo_imagem || valor("image_model")) ? "selected" : ""}>${esc(m.nome)} · ${fmtBrl(m.brl)} por imagem</option>`).join("")}</select></label>
        ${modo === "video" ? `<label>IA de vídeo<select name="modelo_video">${M.videos.map((m) => `<option value="${esc(m.id)}" ${m.id === (E.o.modelo_video || valor("video_model")) ? "selected" : ""}>${esc(m.nome)} · ${fmtBrl(m.brl)} por segundo</option>`).join("")}</select></label>` : ""}</div>` : ""}
      <h3>Conta deste vídeo</h3><div id="conta-ia"></div><p class="small muted">A prévia usa o cenário de papel no lugar da ilustração, que só é criada (e cobrada) na gravação. Gravar de novo o mesmo roteiro reaproveita o que já foi pago.</p></div>`;
    if (E.comp) pintaPrecos();
  };
  const busca = async () => { if (E.look === "ia" && !state.modelos) { state.modelos = (await api("/api/custos")).modelos; ia(); } };
  const anima = () => { $("#ed-jeito").innerHTML = cartaoJeito(); Mini.observa($("#ed-jeito"), E.look); };
  ia(); anima(); contaLook(); busca().catch(() => {}); precos();
  raiz.oninput = null; raiz.onclick = null; raiz.onfocusin = null;
  raiz.onchange = (e) => {
    const n = e.target.name, v = e.target.type === "checkbox" ? e.target.checked : e.target.value; if (!n) return;
    if (n === "look") { E.look = v; if (v !== "ia") savePref("look", v); ia(); anima(); contaLook(); busca().catch(() => {}); poePalco().then(() => { if (E && !E.palco.on) E.palco.retrata(E.palco.i); }); }
    else { E.o[n] = v; if (n in state.canal.animacao) { $(`[data-diz="${n}"]`).textContent = state.canal.animacao[n].find((x) => x.key === v).descricao; mostraJeito(n); } if (n === "arte") $("#arte-diz").textContent = state.canal.artes.find((a) => a.key === v)?.descricao || ""; if (n === "roupa" || n === "legendas") poePalco(); if (n === "ia_modo") ia(); }
    precos(); mudou(); rodape();
  };
}
/* trocou a passagem ou a câmera: toca o pedaço em que dá para ver a diferença */
function mostraJeito(n) {
  const p = E.palco, e = E; poePalco().then(() => { if (e !== E || p.on || n === "formato" || n === "aderecos") return; p.toca(Math.min(p.i, Math.max(0, p.cenas.length - 2))).then(() => { if (n === "passagens" && p.q) p.pula(p.q.DUR - 1.1); }); });
}
/* ------------------------------------------------------------ aba Som e voz */
function abaSom(raiz) {
  const voz = E.o.voz || valor("voice") || "pm_alex", mus = E.o.musica || E.r.musica;
  raiz.innerHTML = `<div class="card"><h2>Quem narra</h2><div class="vozes" role="radiogroup" aria-label="Voz">${[...state.canal.vozes.map((v) => [v.key, v.name.replace(/\s*\(.*/, ""), /\((.*)\)/.exec(v.name)?.[1] || "", true]), ["minha", "Minha voz", "você grava cena por cena", false], ["nenhuma", "Sem narração", "só música e legenda", false]].map(([k, n, d, a]) =>
      `<label class="option"><input type="radio" name="voz" value="${k}" ${k === voz ? "checked" : ""}>${ic(k === "minha" ? "mic" : k === "nenhuma" ? "mute" : "user")}<span><b>${esc(n)}</b><span class="d">${esc(d)}</span></span>${a ? `<button type="button" class="icon-btn" data-act="ouve" data-url="${ESTUDIO}vozes/${k}.mp3" aria-label="Ouvir ${esc(n)}">${ic("play")}</button>` : ""}</label>`).join("")}</div>
      <div id="ed-voz"></div></div>
    <div class="card"><h2>Música de fundo</h2><div class="sons musicas" role="radiogroup" aria-label="Música">${[{ key: "nenhuma", nome: "Sem música" }, ...state.canal.musicas].map((m) => `<div class="som"><${m.url ? `button type="button" class="icon-btn" data-act="ouve" data-url="${esc(m.url)}" aria-label="Ouvir ${esc(m.nome)}">${ic("play")}</button` : `span class="icon-btn">${ic("mute")}</span`}><label class="t"><input type="radio" name="musica" value="${esc(m.key)}" ${m.key === mus ? "checked" : ""}><span>${esc(m.nome)}</span></label></div>`).join("")}</div>
      <label class="btn small sobe" style="margin-top:12px">${ic("plus", "sm")} Enviar minha música<input type="file" accept="audio/*" id="ed-musica" hidden></label>
      <div class="range-row" style="margin-top:18px">${faixa("vol_musica", "Volume da música", 0, 1, .05, E.o.vol_musica ?? .45)}${faixa("vol_sons", "Volume dos efeitos", 0, 1.5, .1, E.o.vol_sons ?? 1)}</div></div>`;
  raiz.onclick = null; raiz.onfocusin = null; raiz.oninput = null;
  raiz.onchange = (e) => {
    const n = e.target.name; if (!n || n === "arquivo") return; const v = e.target.type === "range" ? Number(e.target.value) : e.target.value;
    E.o[n] = v; if (n === "musica") E.r.musica = v; if (n === "voz") { E.falas = []; E.comVoz = v === "minha"; painelVoz(); } if (n === "velocidade") E.falas = [];
    poePalco(); mudou(); rodape();
  };
  $("#ed-musica").addEventListener("change", async (e) => { if (await mandaMusica(e.target.files[0])) abaSom(raiz); });
  painelVoz();
}
function painelVoz() {
  const el = $("#ed-voz"); if (!el) return; const v = E.o.voz || valor("voice") || "pm_alex";
  if (v === "nenhuma") { el.innerHTML = ""; return; }
  if (v !== "minha") {
    el.innerHTML = `<div style="margin-top:16px">${faixa("velocidade", "Velocidade da fala", .85, 1.25, .05, E.o.velocidade || Number(valor("voice_speed")) || 1.05, "×")}</div><div class="form-fim"><span class="small muted">A voz é feita na sua VM, sem custo. Ouvir antes não é trabalho dobrado: a gravação reaproveita.</span><button type="button" class="btn small" id="narrar">${ic("volume", "sm")} Ouvir na prévia</button></div>`;
    $("#narrar").onclick = (e) => ocupa(e.currentTarget, "Narrando…", narra).catch((x) => toast(x.message, true)); return;
  }
  const falta = E.r.cenas.filter((_, i) => !E.vozes[i]).length;
  el.innerHTML = `<div class="callout ok" style="margin-top:16px">${ic("mic")}<div>Leia cada cena com calma, num lugar silencioso. ${falta ? `${falta === 1 ? "Falta" : "Faltam"} ${plural(falta, "cena", "cenas")}. O que você não gravar sai com a voz ${VOZ_NOME[valor("voice")] || "do sistema"}.` : "Todas as cenas já têm a sua voz."}</div></div>
    <ol class="tele">${E.r.cenas.map((c, i) => { const g = E.vozes[i]; return `<li data-i="${i}"><p>${esc((E.prontas[i]?.fala || falada(c.texto)))}</p><div class="row"><button type="button" class="btn small ${g ? "" : "primary"}" data-v="grava">${ic("mic", "sm")} ${g ? "Regravar" : "Gravar"}</button>
      ${g ? `<button type="button" class="btn small" data-v="ouve">${ic("play", "sm")} Ouvir (${fmtDur(g.dur)})</button><button type="button" class="icon-btn danger" data-v="apaga" aria-label="Apagar gravação da cena ${i + 1}">${ic("trash")}</button>` : ""}<label class="btn small ghost sobe">Enviar arquivo<input type="file" name="arquivo" accept="audio/*,video/mp4" hidden></label>${g?.mudou ? `<span class="warn-text small">${ic("alert", "sm")} o texto mudou depois</span>` : ""}</div></li>`; }).join("")}</ol>`;
  $(".tele").onclick = (e) => { const b = e.target.closest("[data-v]"); if (!b) return; const i = +b.closest("li").dataset.i, q = b.dataset.v;
    if (q === "grava") gravador.alterna(i, b).catch((x) => toast(x.message, true)); if (q === "ouve") tocador.toca(`/api/episodios/${E.ep.id}/voz/${i}?t=${Date.now()}`, null);
    if (q === "apaga") api(`/api/episodios/${E.ep.id}/voz/${i}`, { method: "DELETE" }).then(() => { delete E.vozes[i]; E.falas[i] = null; painelVoz(); poePalco(); }).catch((x) => toast(x.message, true)); };
  $(".tele").addEventListener("change", (e) => { if (e.target.type === "file" && e.target.files[0]) mandaVoz(+e.target.closest("li").dataset.i, e.target.files[0]).catch((x) => toast(x.message, true)); });
}
async function mandaVoz(i, blob) {
  const e = E; if (e.sujo) await grava(e); const f = new FormData(); f.append("file", blob, blob.name || "fala.webm");
  const d = await api(`/api/episodios/${e.ep.id}/voz/${i}`, { method: "POST", body: f }); if (e !== E) return;
  e.vozes[i] = { dur: d.dur, mudou: false }; e.o.voz = "minha"; toast(`Cena ${i + 1} gravada`); painelVoz(); carregaFalas();
}
/* microfone do celular ou do computador */
const gravador = {
  m: null, i: -1, faixa: null,
  async alterna(i, b) {
    if (this.m) { this.m.stop(); return; }
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) throw new Error("Este navegador não grava áudio. Use “Enviar arquivo”.");
    tocador.para(); E.palco.pausa();
    try { this.faixa = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: true, autoGainControl: true } }); } catch { throw new Error("O navegador não liberou o microfone. Permita o acesso e tente de novo."); }
    const tipo = ["audio/webm;codecs=opus", "audio/mp4", "audio/ogg"].find((t) => MediaRecorder.isTypeSupported(t)) || "", partes = [], t0 = Date.now();
    const m = (this.m = new MediaRecorder(this.faixa, tipo ? { mimeType: tipo, audioBitsPerSecond: 128000 } : {})); this.i = i; b.classList.add("gravando");
    const relogio = setInterval(() => { b.innerHTML = `${ic("stop", "sm")} Parar ${fmtDur((Date.now() - t0) / 1000)}`; if (Date.now() - t0 > 115e3) m.stop(); }, 250); b.innerHTML = `${ic("stop", "sm")} Parar 0:00`;
    m.ondataavailable = (e) => e.data.size && partes.push(e.data);
    m.onstop = async () => { clearInterval(relogio); const guarda = this.m === m; this.larga(); if (!guarda || !E) return; b.disabled = true; b.innerHTML = `<span class="roda"></span>Salvando…`; try { await mandaVoz(i, new Blob(partes, { type: m.mimeType })); } catch (e) { toast(e.message, true); painelVoz(); } };
    m.start();
  },
  larga() { const m = this.m; this.m = null; if (m && m.state !== "inactive") m.stop(); this.faixa?.getTracks().forEach((t) => t.stop()); this.faixa = null; },
};
/* traz a narração que já existe para a prévia */
async function carregaFalas() {
  const e = E, d = await api(`/api/episodios/${e.ep.id}/falas`).catch(() => null); if (!d || e !== E) return d; e.falas = d.cenas; e.comVoz = true; await poePalco(); return d;
}
/* toca e, no celular, sobe a tela até a prévia */
function tocaPrevia(i) { E.palco.toca(i); if (celular()) $("#ed-palco").scrollIntoView({ block: "start", behavior: "smooth" }); }
async function narra() {
  const e = E; if (e.sujo) await grava(e); let d = await carregaFalas();
  if (d?.falta) { const { job_id } = await post(`/api/episodios/${e.ep.id}/narrar`); for (;;) { await espera(1500); if (e !== E) return; const j = await api(`/api/jobs/${job_id}`); const b = $("#narrar"); if (b) b.innerHTML = `<span class="roda"></span>${j.status === "queued" ? "Na fila…" : esc(j.stage || "Narrando…")}`; if (j.status === "error") throw new Error(j.error); if (["done", "canceled"].includes(j.status)) break; } d = await carregaFalas(); }
  if (e === E) tocaPrevia(0);
}

/* ------------------------------------------------------------ aba Postagem */
const paraCampo = (iso) => { const d = new Date(iso), z = (n) => String(n).padStart(2, "0"); return `${d.getFullYear()}-${z(d.getMonth() + 1)}-${z(d.getDate())}T${z(d.getHours())}:${z(d.getMinutes())}`; };
/* este vídeo vai sozinho para o TikTok? o que foi escolhido nele ou o padrão das Configurações */
const postaSo = (e) => e.o.postar ?? state.canal.auto_post;
function abaPost(raiz) {
  const quando = E.ep.quando && new Date(E.ep.quando) > new Date() ? "marca" : postaSo(E) ? "ja" : "guarda";
  raiz.innerHTML = `<div class="card"><label>Legenda do post<textarea name="legenda" maxlength="1800" rows="3">${esc(E.r.legenda)}</textarea></label><label>Hashtags<input name="hashtags" value="${esc(E.r.hashtags)}"></label>
      <label style="margin-bottom:0">Produto para divulgar<select name="produto"><option value="">Nenhum</option>${E.produtos.map((p) => `<option value="${p.id}" ${p.id === E.ep.produto_id ? "selected" : ""}>${esc(p.nome)}</option>`).join("")}</select><span class="help">${E.produtos.length ? "O TikTok pede para avisar quando o vídeo divulga algo seu. O aviso “conteúdo promocional” vai junto, sozinho." : `Você ainda não tem produtos. <a href="#/produtos">Cadastrar o primeiro</a>`}</span></label>
      <div id="prod-cena"></div></div>
    <div class="card"><h2>Quando ficar pronto</h2>${optionCards("quando", [["ja", "send", "Postar sozinho", "Vai para o TikTok assim que a gravação terminar"], ["marca", "calendar", "Agendar", "Escolha o dia e a hora"], ["guarda", "film", "Só gravar", "Fica em Vídeos até você decidir"]], quando, "Quando postar")}
      <div id="quando-hora" ${quando === "marca" ? "" : "hidden"}><label style="margin-top:16px">Dia e hora<input type="datetime-local" name="hora" value="${E.ep.quando ? paraCampo(E.ep.quando) : ""}"></label></div>
      <p class="small muted" style="margin:14px 0 0">Como vai: <b>${esc(DESTINO[state.canal.publisher] || "")}</b>. <a href="#/tiktok">Mudar</a></p>
      ${state.canal.falta_para_postar ? `<div class="callout" style="margin-bottom:0">${ic("alert")}<div>${esc(state.canal.falta_para_postar)} Enquanto isso, o vídeo fica guardado em Vídeos.</div></div>` : ""}</div>`;
  const cenaProduto = () => { const el = $("#prod-cena"), tem = E.r.cenas.some((c) => /produto:/.test(c.texto)), p = E.produtos.find((x) => x.id === E.ep.produto_id); el.innerHTML = p && !tem ? `<div class="callout" style="margin-bottom:0">${ic("bag")}<div>O produto ainda não aparece no vídeo.</div><button type="button" class="btn small" id="poe-prod">Criar cena do produto</button></div>` : ""; $("#poe-prod")?.addEventListener("click", () => { E.r.cenas.splice(Math.max(1, E.r.cenas.length - 1), 0, { fundo: "estudio", etiqueta: "", texto: `[=david@27x1.15.mostra; produto:@] ${p.fala || `E se você quer ir mais fundo, eu preparei o ${p.nome}. O link está na bio.`}` }); mudou(true); cenaProduto(); toast("Cena criada antes da despedida"); }); };
  cenaProduto(); raiz.onclick = null; raiz.onfocusin = null;
  raiz.oninput = (e) => { if (["legenda", "hashtags"].includes(e.target.name)) { E.r[e.target.name] = e.target.value; mudou(); } };
  raiz.onchange = (e) => {
    const n = e.target.name; if (n === "produto") { E.ep.produto_id = e.target.value ? Number(e.target.value) : null; cenaProduto(); mudou(true); }
    if (n === "quando") { const v = e.target.value; E.o.postar = v !== "guarda"; $("#quando-hora").hidden = v !== "marca"; if (v !== "marca") E.ep.quando = null; else { const d = E.ep.quando ? new Date(E.ep.quando) : new Date(Date.now() + 36e5 * 3); E.ep.quando = d.toISOString(); $('[name="hora"]').value = paraCampo(d); } mudou(); }
    if (n === "hora" && e.target.value) { const d = new Date(e.target.value); if (d < new Date()) return toast("Esse horário já passou.", true); E.ep.quando = d.toISOString(); mudou(); }
  };
}

/* ------------------------------------------------------------ gravar */
async function confirmaGravar() {
  const e = E; e.palco.pausa(); if (e.sujo) await agendaGravar.ja();
  const est = await post("/api/estimativa", { visual: e.look, cenas: e.r.cenas.length, segundos: Math.max(5, e.resumo.segundos), tamanho: e.o.tamanho || (valor("video_size").startsWith("leve") ? "leve" : "cheio"), ia_modo: e.o.ia_modo || "cenario", modelo_imagem: e.o.modelo_imagem || "", modelo_video: e.o.modelo_video || "", resolucao: e.o.resolucao || "720p" });
  const destino = e.ep.quando ? `Vai para o TikTok <b>${esc(fmtQuando(e.ep.quando))}</b> (${esc(DESTINO[state.canal.publisher])}).` : postaSo(e) && state.canal.falta_para_postar ? `Fica guardado em Vídeos: ${esc(state.canal.falta_para_postar.charAt(0).toLowerCase() + state.canal.falta_para_postar.slice(1))}` : postaSo(e) && state.canal.publisher !== "nao" ? `Vai para o TikTok assim que terminar (${esc(DESTINO[state.canal.publisher])}).` : "Fica guardado em Vídeos para você assistir e postar.";
  modal("Gravar este vídeo?", `<div class="grid cols-2 resumo"><div class="card stat"><div class="l">${ic("coin")}Custo de IA</div><div class="n">${preco(est)}</div></div><div class="card stat"><div class="l">${ic("clock")}Tempo na VM</div><div class="n">≈ ${fmtMin(est.minutos_vm)}</div></div></div>
    ${est.itens.length ? tabelaItens(est) : `<p class="muted small">Este visual é desenhado por código. Não usa IA paga.</p>`}<p class="vai">${ic("send", "sm")}<span>${destino}</span></p>${est.cabe ? "" : `<div class="callout">${ic("alert")}<div>Passa do seu teto de ${fmtBrl(est.teto_brl)} por mês (já foram ${fmtBrl(est.mes_brl)}). <a href="#/custos">Mudar o teto</a></div></div>`}`,
    `<button type="button" class="btn" data-act="close">Voltar</button><button type="button" class="btn primary" id="vai-gravar" ${est.cabe ? "" : "disabled"}>${ic("film", "sm")} Gravar por ${preco(est)}</button>`);
  $("#vai-gravar").onclick = (ev) => ocupa(ev.currentTarget, "Enviando…", async () => { const d = await post(`/api/episodios/${e.ep.id}/gravar`, { postar: e.o.postar ?? null, quando: e.ep.quando || null }); closeModal(); Object.assign(e.ep, d); acompanha(); pollQueue(); }).catch((x) => toast(x.message, true));
}
/* andamento no rodapé, sem sair do editor */
async function acompanha() {
  const e = E; e.andando = true; const pe = $("#ed-pe");
  while (e === E) {
    const j = await api(`/api/jobs/${e.ep.job_id}`).catch(() => null); if (e !== E) return;
    if (!j || ["done", "error", "canceled"].includes(j.status)) { e.andando = false; if (j?.status === "done" && j.result?.videos?.length) { toast("Vídeo pronto"); return vai(`/videos?novo=${j.result.videos[0]}`); } if (j?.status === "error") toast(j.error, true); return editor(e.ep.id); }
    pe.innerHTML = `<div class="sum"><b>${j.status === "queued" ? "Na fila" : esc(j.stage || "Gravando")}</b><div class="progress"><div style="width:${Number(j.progress) || 2}%"></div></div></div><button type="button" class="btn small" data-act="job-cancel" data-id="${j.id}">Cancelar</button>`;
    await espera(2500);
  }
}
ACTIONS["ep-tenta"] = async (d) => { await post(`/api/episodios/${d.id}/gravar`, {}); toast("Na fila de gravação"); vai("/fila"); };
ACTIONS["ep-copia"] = async (d) => { const e = await post(`/api/episodios/${d.id}/copiar`); toast("Cópia criada"); vai(`/criar?id=${e.id}`); };
ACTIONS["ep-apaga"] = (d) => confirmBox("Apagar este roteiro?", "Vídeos que já foram gravados continuam na biblioteca.", "Apagar", async () => { if (E) E.sujo = false; await api(`/api/episodios/${d.id}`, { method: "DELETE" }); toast("Apagado"); vai("/criar"); });
document.addEventListener("click", (e) => { $$("details.menu[open]").forEach((d) => { if (!d.contains(e.target) || e.target.closest(".menu > div")) d.open = false; }); });
