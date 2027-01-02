/* Temas e ideias: o que está em alta agora, os temas do canal e o banco de ideias. */
"use strict";

/* ------------------------------------------------------------ radar: os assuntos do momento, cada um com a fonte */
const CALOR = ["", "morno", "em alta", "quente", "muito quente", "todo mundo falando"];
const MODO_RADAR = { diario: "Procura sozinho todo dia", semanal: "Procura sozinho toda semana", nao: "Só procura quando você pede" };
const diaMes = (d) => { const m = /^\d{4}-(\d\d)-(\d\d)/.exec(d || ""); return m ? `${m[2]}/${m[1]}` : ""; };
const fonteDe = (i) => { const x = i.extra || {}, t = `${esc(x.fonte || "fonte")}${x.data ? `, ${diaMes(x.data)}` : ""}`; return /^https?:\/\//.test(x.url || "") ? `<a class="fonte" href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">${ic("external", "sm")}${t}</a>` : x.fonte ? `<span class="fonte">${t}</span>` : ""; };
const seloCalor = (i) => { const n = Number(i.extra?.calor) || 0; return n ? `<span class="calor c${n}" title="Calor ${n} de 5">${ic("flame", "sm")}${CALOR[n]}</span>` : ""; };
const linhaQuente = (i) => `<div class="ideia"><span class="body"><span class="small muted linha">${ic(iconeTema(i.tema), "sm")} ${esc(nomeTema(i.tema))} ${seloCalor(i)}</span><b>${esc(i.titulo)}</b><span class="small">${esc(i.extra?.fato || i.angulo || "")}</span><span class="small muted linha">${fonteDe(i)}${i.referencia ? `<span>${esc(i.referencia)}</span>` : ""}</span></span>
  <span class="acts"><button type="button" class="btn small primary" data-act="faz-video" data-ideia="${i.id}" data-titulo="${esc(i.titulo)}">${ic("rocket", "sm")} Fazer vídeo</button><a class="btn small" href="#/criar?modo=ia&ideia=${i.id}">${ic("edit", "sm")} Escrever</a><button type="button" class="icon-btn danger" data-act="ideia-apaga" data-id="${i.id}" aria-label="Tirar este assunto">${ic("trash")}</button></span></div>`;
/* desenha o radar em `el` a partir do que /api/radar devolveu e acompanha a busca, se houver uma andando */
function montaRadar(el, d) {
  const andando = Boolean(d.job_id);
  el.innerHTML = `<div class="section-head"><h2>${ic("flame", "sm")} Em alta agora</h2>${d.openrouter ? `<button type="button" class="btn small" id="rd-busca" ${andando ? "disabled" : ""}>${ic("radar", "sm")} Procurar agora</button>` : ""}</div>
    <p class="small muted">O radar lê as notícias da web e traz o que está dividindo opiniões, sempre com a fonte. ${d.openrouter ? `${MODO_RADAR[d.modo] || ""} (≈ ${fmtBrl(d.previsto_brl)} por busca). <a href="#/piloto">Mudar</a>` : ""}${d.quando ? ` Última busca: ${esc(fmtQuando(d.quando))}.` : ""}</p>
    <div id="rd-anda"></div>${d.erro && !andando ? `<div class="callout">${ic("alert")}<div>A última busca não deu certo: ${esc(d.erro)}</div></div>` : ""}
    ${d.openrouter ? "" : `<div class="callout">${ic("key")}<div>O radar usa a busca do OpenRouter, cerca de ${fmtBrl(d.previsto_brl)} por vez. Enquanto a chave não entra, use os roteiros prontos de polêmica e atualidade.</div><a class="btn small" href="#/configuracoes?aba=openrouter">Colocar a chave</a></div>`}
    ${d.ideias.length ? `<div class="ideias">${d.ideias.map(linhaQuente).join("")}</div>` : d.openrouter && !andando ? empty("radar", "Nada novo no radar", "Toque em “Procurar agora”. Leva menos de um minuto.") : ""}
    ${d.openrouter ? "" : `<a class="btn" href="#/criar?modo=prontos&tema=polemica">${ic("flame", "sm")} Ver roteiros polêmicos prontos</a>`}`;
  $("#rd-busca", el)?.addEventListener("click", (e) => ocupa(e.currentTarget, "Procurando…", async () => { const n = await post("/api/radar"); if (el.isConnected) montaRadar(el, n); }).catch((x) => toast(x.message, true)));
  if (andando) segueRadar(el, d.job_id).catch((x) => toast(x.message, true));
}
async function segueRadar(el, id) {
  for (;;) {
    const j = await api(`/api/jobs/${id}`).catch(() => null); if (!el.isConnected) return;
    if (!j || ["done", "error", "canceled"].includes(j.status)) break;
    $("#rd-anda", el).innerHTML = `<div class="anda"><span class="roda"></span><div class="grow"><b class="small">${j.status === "queued" ? "Na fila: a busca começa quando a gravação atual terminar" : esc(j.stage || "Procurando na web")}</b><div class="progress"><div style="width:${Number(j.progress) || 4}%"></div></div></div></div>`;
    await espera(2500); if (!el.isConnected) return;
  }
  const d = await api("/api/radar"); if (el.isConnected) { montaRadar(el, { ...d, job_id: null }); if (!d.erro) toast(d.ideias.length ? `${plural(d.ideias.length, "assunto no radar", "assuntos no radar")}` : "Nada novo desta vez"); pedeSaldo().catch(() => {}); }
}
/* um toque: o piloto escreve, grava e posta. Com `ideia`, o vídeo é sobre ela */
ACTIONS["faz-video"] = async (d) => {
  const falta = state.canal.falta_para_postar, semChave = d.ideia && !temChave(), aprovar = (await api("/api/piloto")).opcoes.aprovar;
  modal(d.ideia ? "Fazer este vídeo agora?" : "Gravar um vídeo agora?", `${d.ideia ? `<p><b>${esc(d.titulo)}</b></p>` : ""}<p class="muted">${d.ideia ? "A IA escreve o roteiro em cima do fato e da fonte, com os dois lados e a Bíblia." : "O piloto escolhe o tema e o roteiro, revezando os visuais."} A gravação entra na fila e leva alguns minutos na sua VM.</p>
    ${falta ? `<div class="callout">${ic("alert")}<div>${esc(falta)} Até lá, o vídeo fica guardado em Vídeos.</div></div>` : ""}${semChave ? `<div class="callout">${ic("key")}<div>Falta a chave do OpenRouter para a IA escrever.</div></div>` : ""}
    ${toggle("ver_antes", "Me mostra antes de postar", "O vídeo espera o seu ok no Início.", aprovar === "video" || (aprovar === "radar" && Boolean(d.ideia)))}`,
    `<button type="button" class="btn" data-act="close">Voltar</button><button type="button" class="btn primary" id="fv" ${semChave ? "disabled" : ""}>${ic("rocket", "sm")} Fazer agora</button>`);
  $("#fv").onclick = (ev) => ocupa(ev.currentTarget, "Preparando…", async () => {
    const ver = $('[name="ver_antes"]').checked, e = await post("/api/piloto/agora", { ver_antes: ver, ideia_id: d.ideia ? Number(d.ideia) : null }); closeModal();
    toast(`“${e.titulo}” está na fila. ${ver ? "Ele espera o seu ok antes de postar." : falta ? "Fica guardado em Vídeos." : "Quando ficar pronto, vai para o TikTok."}`); pollQueue(); refreshView();
  }).catch((x) => toast(x.message, true));
};

routes["/temas"] = async (q, vale) => {
  const [c, ideias, radar] = await Promise.all([dadosCanal(true), api("/api/ideias"), api("/api/radar")]); if (!vale()) return;
  let tema = q.get("tema") || "";
  $("#view").innerHTML = pageHead("bulb", "Temas e ideias", "O que está em alta, os temas do canal e as suas ideias. O piloto só usa os temas ligados.") +
    `<section class="card destaque" id="radar"></section><div class="temas">${c.temas.map((t) => `<article class="tema ${t.ligado ? "" : "off"} ${t.quente ? "quente" : ""}" data-k="${t.key}"><header><span class="kind">${ic(t.icone)}</span><h2>${esc(t.nome)}</h2><label class="switch"><input type="checkbox" ${t.ligado ? "checked" : ""} aria-label="Usar o tema ${esc(t.nome)}"><span></span></label></header>
      <p>${esc(t.descricao)}</p><p class="small muted">${t.livres} de ${plural(t.prontos, "roteiro pronto", "roteiros prontos")} sem usar · <span data-ideias>${plural(t.ideias, "ideia", "ideias")}</span></p>
      <div class="row"><a class="btn small" href="#/criar?modo=prontos&tema=${t.key}">${ic("wand", "sm")} Criar</a><button type="button" class="btn small ghost" data-act="mais-ideias" data-tema="${t.key}">${ic("sparkle", "sm")} Ideias com IA</button></div></article>`).join("")}</div>
    <section class="card" id="ideias"><div class="section-head"><h2>Banco de ideias</h2><button type="button" class="btn small" id="nova-ideia">${ic("plus", "sm")} Anotar ideia</button></div><div id="id-filtro"></div><div id="id-lista"></div></section>`;
  montaRadar($("#radar"), radar);
  let lista = ideias;
  const pinta = () => {
    const vivas = lista.filter((i) => i.status === "nova" && i.origem !== "radar"), com = c.temas.filter((t) => vivas.some((i) => i.tema === t.key)); if (tema && !com.some((t) => t.key === tema)) tema = "";
    $("#id-filtro").innerHTML = com.length > 1 ? `<div class="chips rol">${[["", "Todas"], ...com.map((t) => [t.key, t.nome])].map(([k, n]) => `<button type="button" class="chip" data-t="${k}" aria-pressed="${k === tema}">${esc(n)}</button>`).join("")}</div>` : "";
    const l = vivas.filter((i) => !tema || i.tema === tema);
    $("#id-lista").innerHTML = l.length ? `<div class="ideias">${l.map((i) => `<div class="ideia"><span class="body"><span class="small muted">${ic(iconeTema(i.tema), "sm")} ${esc(nomeTema(i.tema))}${i.referencia ? ` · ${esc(i.referencia)}` : ""}</span><b>${esc(i.titulo)}</b>${i.angulo ? `<span class="small">${esc(i.angulo)}</span>` : ""}</span>
      <a class="btn small primary" href="#/criar?modo=ia&ideia=${i.id}">${ic("edit", "sm")} Escrever</a><button type="button" class="icon-btn danger" data-act="ideia-apaga" data-id="${i.id}" aria-label="Apagar ideia">${ic("trash")}</button></div>`).join("")}</div>` : empty("bulb", "Nenhuma ideia guardada", "Toque em “Ideias com IA” em um tema, ou anote a sua. O piloto usa as suas ideias antes de inventar outras.");
  };
  pinta(); state.poeIdeias = (n) => { lista = n; pinta(); };
  $("#id-filtro").addEventListener("click", (e) => { const b = e.target.closest("[data-t]"); if (b) { tema = b.dataset.t; pinta(); } });
  $(".temas").addEventListener("change", async (e) => {
    const cx = e.target.closest(".tema"), fora = $$(".tema").filter((x) => !$("input", x).checked).map((x) => x.dataset.k);
    try { await api("/api/temas", { method: "PUT", body: { desligados: fora } }); cx.classList.toggle("off", !e.target.checked); dadosCanal(true); } catch (x) { e.target.checked = !e.target.checked; toast(x.message, true); }
  });
  $("#nova-ideia").onclick = () => {
    modal("Anotar ideia", `<form id="ni"><label>Título<input name="titulo" required autofocus maxlength="200" placeholder="Ex.: Deus não te deixa no vácuo"></label><div class="field-label">Tema</div>${seletorTemas("tema", tema || c.temas[0].key)}
      <label style="margin-top:16px">O que o vídeo mostra (opcional)<textarea name="angulo" rows="3" maxlength="600"></textarea></label><label>Versículo (opcional)<input name="referencia" maxlength="80" placeholder="Ex.: Jeremias 33:3"></label><div class="modal-foot"><button class="btn primary">Guardar</button></div></form>`);
    $("#ni").onsubmit = async (e) => { e.preventDefault(); try { await post("/api/ideias", Object.fromEntries(new FormData(e.target))); lista = await api("/api/ideias"); closeModal(); pinta(); toast("Ideia guardada"); } catch (x) { toast(x.message, true); } };
  };
};
ACTIONS["mais-ideias"] = (d, el) => {
  if (!temChave()) return modal("Falta a chave da IA", `<p class="muted">Para a IA sugerir ideias, coloque a sua chave do OpenRouter. Cada lote de ideias custa menos de R$ 0,01.</p>`, `<a class="btn primary" href="#/configuracoes?aba=openrouter">${ic("key", "sm")} Colocar a chave</a>`);
  return ocupa(el, "Pensando…", async () => { const r = await post("/api/ideias/gerar", { tema: d.tema, quantas: 6 }); state.poeIdeias?.(await api("/api/ideias")); toast(`${plural(r.ideias.length, "ideia nova", "ideias novas")} por ${fmtBrl(r.brl)}`); $("#ideias")?.scrollIntoView({ behavior: "smooth" }); });
};
ACTIONS["ideia-apaga"] = async (d, el) => { await api(`/api/ideias/${d.id}`, { method: "DELETE" }); if (el.closest("#radar, #in-alta")) return el.closest(".ideia").remove(); state.poeIdeias?.(await api("/api/ideias")); };
