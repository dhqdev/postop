/* Temas e ideias: sobre o que o canal fala. */
"use strict";

routes["/temas"] = async (q, vale) => {
  const [c, ideias] = await Promise.all([dadosCanal(true), api("/api/ideias")]); if (!vale()) return;
  let tema = q.get("tema") || "";
  $("#view").innerHTML = pageHead("bulb", "Temas e ideias", "Fé cristã e tecnologia, em doze frentes. Desligue o que não quiser: o piloto só usa os ligados.") +
    `<div class="temas">${c.temas.map((t) => `<article class="tema ${t.ligado ? "" : "off"}" data-k="${t.key}"><header><span class="kind">${ic(t.icone)}</span><h2>${esc(t.nome)}</h2><label class="switch"><input type="checkbox" ${t.ligado ? "checked" : ""} aria-label="Usar o tema ${esc(t.nome)}"><span></span></label></header>
      <p>${esc(t.descricao)}</p><p class="small muted">${t.livres} de ${plural(t.prontos, "roteiro pronto", "roteiros prontos")} sem usar · <span data-ideias>${plural(t.ideias, "ideia", "ideias")}</span></p>
      <div class="row"><a class="btn small" href="#/criar?tema=${t.key}">${ic("wand", "sm")} Criar</a><button type="button" class="btn small ghost" data-act="mais-ideias" data-tema="${t.key}">${ic("sparkle", "sm")} Ideias com IA</button></div></article>`).join("")}</div>
    <section class="card" id="ideias"><div class="section-head"><h2>Banco de ideias</h2><button type="button" class="btn small" id="nova-ideia">${ic("plus", "sm")} Anotar ideia</button></div><div id="id-filtro"></div><div id="id-lista"></div></section>`;
  let lista = ideias;
  const pinta = () => {
    const vivas = lista.filter((i) => i.status === "nova"), com = c.temas.filter((t) => vivas.some((i) => i.tema === t.key)); if (tema && !com.some((t) => t.key === tema)) tema = "";
    $("#id-filtro").innerHTML = com.length > 1 ? `<div class="chips rol">${[["", "Todas"], ...com.map((t) => [t.key, t.nome])].map(([k, n]) => `<button type="button" class="chip" data-t="${k}" aria-pressed="${k === tema}">${esc(n)}</button>`).join("")}</div>` : "";
    const l = vivas.filter((i) => !tema || i.tema === tema);
    $("#id-lista").innerHTML = l.length ? `<div class="ideias">${l.map((i) => `<div class="ideia"><span class="body"><span class="small muted">${ic(iconeTema(i.tema), "sm")} ${esc(nomeTema(i.tema))}${i.referencia ? ` · ${esc(i.referencia)}` : ""}</span><b>${esc(i.titulo)}</b>${i.angulo ? `<span class="small">${esc(i.angulo)}</span>` : ""}</span>
      <a class="btn small primary" href="#/criar?${new URLSearchParams({ modo: "ia", tema: i.tema, assunto: i.titulo, angulo: i.angulo || "", ref: i.referencia || "", ideia: i.id })}">${ic("edit", "sm")} Escrever</a><button type="button" class="icon-btn danger" data-act="ideia-apaga" data-id="${i.id}" aria-label="Apagar ideia">${ic("trash")}</button></div>`).join("")}</div>` : empty("bulb", "Nenhuma ideia guardada", "Toque em “Ideias com IA” em um tema, ou anote a sua. O piloto usa as suas ideias antes de inventar outras.");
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
ACTIONS["ideia-apaga"] = async (d) => { await api(`/api/ideias/${d.id}`, { method: "DELETE" }); state.poeIdeias?.(await api("/api/ideias")); };
