/* Fila de trabalhos e Configurações. */
"use strict";

/* ------------------------------------------------------------ fila */
routes["/fila"] = async (q) => {
  let destaque = q.get("novo") || "";
  $("#view").innerHTML = pageHead("pulse", "Fila", "A VM grava um vídeo por vez, em prioridade baixa. Esta lista se atualiza sozinha.") + `<section class="card"><div id="list"></div></section>`;
  every(3000, async () => {
    const l = await api("/api/jobs?limit=100"), el = $("#list"); if (!el) return; const sig = l.map((j) => [j.id, j.status, j.progress, j.stage, j.cost_brl].join(":")).join("|") + fmtAgo(l[0]?.created_at); if (el._sig === sig) return; el._sig = sig;
    el.innerHTML = l.length ? `<div class="lista-ep">${l.map((j) => linhaFila(j, destaque)).join("")}</div>` : empty("pulse", "Fila vazia", "Quando você mandar gravar um vídeo, o andamento aparece aqui.", `<a class="btn primary" href="#/criar">${ic("wand", "sm")} Criar vídeo</a>`); destaque = "";
  });
};
function linhaFila(j, d) {
  const vivo = ["queued", "running"].includes(j.status), b = (act, icone, t, cls = "") => `<button type="button" class="icon-btn ${cls}" data-act="${act}" data-id="${j.id}" title="${t}" aria-label="${t}">${ic(icone)}</button>`;
  return `<div class="ep ${String(j.id) === String(d) ? "flash" : ""}"><span class="kind">${ic(KIND_ICON[j.kind] || "pulse")}</span><span class="body"><b class="t">${esc(j.title)}</b>
      <span class="meta">${esc(KIND[j.kind] || j.kind)}${j.stage && vivo ? ` · ${esc(j.stage)}` : ""} · ${esc(fmtAgo(j.created_at))}${j.cost_brl > 0 ? ` · ${fmtBrl(Math.max(.01, j.cost_brl))}` : ""}</span>${j.status === "running" ? `<div class="progress"><div style="width:${Number(j.progress) || 2}%"></div></div>` : ""}${j.error ? `<span class="err">${esc(j.error.slice(0, 260))}</span>` : ""}</span>
    ${badge(j.status)}<span class="acts">${j.result?.videos?.length ? `<a class="icon-btn" href="#/videos?novo=${j.result.videos[0]}" title="Ver vídeo" aria-label="Ver vídeo">${ic("film")}</a>` : ""}${b("job-details", "eye", "Detalhes")}${vivo ? b("job-cancel", "x", "Cancelar", "danger") : ""}${["error", "canceled"].includes(j.status) ? b("job-retry", "retry", "Tentar de novo") : ""}${vivo ? "" : b("job-delete", "trash", "Tirar do histórico", "danger")}</span></div>`;
}
ACTIONS["job-cancel"] = async (d) => { await post(`/api/jobs/${d.id}/cancel`); toast("Cancelando"); refreshView(); pollQueue(); };
ACTIONS["job-retry"] = async (d) => { await post(`/api/jobs/${d.id}/retry`); toast("De volta na fila"); refreshView(); pollQueue(); };
ACTIONS["job-delete"] = async (d) => { await api(`/api/jobs/${d.id}`, { method: "DELETE" }); refreshView(); };
ACTIONS["job-details"] = async (d) => {
  const j = await api(`/api/jobs/${d.id}`);
  modal(esc(j.title), `<div class="row" style="margin-bottom:12px">${badge(j.status)}<span class="muted small">${esc(fmtDate(j.created_at))}${j.finished_at ? ` · terminou ${esc(fmtAgo(j.finished_at))}` : ""}</span></div>${j.error ? `<div class="callout">${ic("alert")}<div>${esc(j.error)}</div></div>` : ""}<h3>O que aconteceu</h3><pre class="log">${esc(j.log || "Ainda não começou.")}</pre>`, `<button type="button" class="btn small" data-act="copy" data-copy="${esc((j.log || "").slice(-6000))}">${ic("copy", "sm")} Copiar</button><button type="button" class="btn" data-act="close">Fechar</button>`, "larga");
};

/* ------------------------------------------------------------ configurações */
const ABAS_CFG = { canal: ["home", "Canal"], openrouter: ["chip", "IA (OpenRouter)"], gravacao: ["film", "Gravação"] };
const NOME_OPCAO = { cheio: "1080p (cheio)", leve: "720p (leve, 2× mais rápido)", pm_alex: "Alex, masculina", pm_santa: "Santa, masculina grave", pf_dora: "Dora, feminina", nao: "Desligada", sim: "Ligada", 1: "1 (deixa a VM livre)", 2: "2 (grava mais rápido)" };
routes["/configuracoes"] = async (q, vale) => {
  const [s] = await Promise.all([loadSettings(), dadosCanal()]); if (!vale()) return; let aba = ABAS_CFG[q.get("aba")] ? q.get("aba") : "canal";
  $("#view").innerHTML = pageHead("sliders", "Configurações", "Dados do canal, chave da IA e como a VM grava.") + `<div class="tabs" role="tablist">${Object.entries(ABAS_CFG).map(([k, [i, n]]) => `<button type="button" role="tab" data-g="${k}">${ic(i)}<span>${n}</span></button>`).join("")}</div><div id="tab"></div>
    <p class="small muted">Teto de gasto e modelos de imagem e vídeo ficam em <a href="#/custos">Custos</a>. A conexão da conta fica em <a href="#/tiktok">TikTok</a>.</p>`;
  const pinta = () => {
    $$("[data-g]").forEach((b) => { const on = b.dataset.g === aba; b.classList.toggle("active", on); b.setAttribute("aria-selected", String(on)); });
    const campos = state.settings.fields.filter((f) => f.group === aba && !["image_model", "video_model"].includes(f.key));
    $("#tab").innerHTML = `<form id="sf" class="card">${campos.map(campoCfg).join("")}<div class="row"><button class="btn primary">${ic("check", "sm")} Salvar</button>${aba === "openrouter" ? `<button type="button" class="btn" id="testa">${ic("key", "sm")} Testar chave</button><button type="button" class="btn ghost" id="modelos">${ic("layers", "sm")} Outros modelos de texto</button>` : ""}</div><div id="cfg-extra"></div></form>
      ${aba === "openrouter" ? `<section class="card"><h2>Para que serve</h2><ul class="limites"><li>Escrever roteiros e ideias: cerca de R$ 0,01 por roteiro.</li><li>Radar: procurar na web as polêmicas e notícias do momento, cerca de R$ 0,16 por busca.</li><li>Visual Arte com IA: ilustrações (e vídeo, se você quiser). O preço aparece antes de gravar.</li><li>Os outros visuais, a narração, a legenda e a música <b>não usam</b> a chave.</li></ul><p class="small muted">Os créditos são pré-pagos: você coloca o valor que quiser em <a href="https://openrouter.ai/credits" target="_blank" rel="noopener">openrouter.ai/credits</a> e cria a chave em <a href="https://openrouter.ai/keys" target="_blank" rel="noopener">openrouter.ai/keys</a>. Dá para colocar um limite na própria chave. O saldo e o gasto de cada vídeo ficam em <a href="#/custos">Custos</a>.</p></section>` : ""}`;
    $("#sf").onsubmit = (e) => { e.preventDefault(); ocupa($("button.primary", e.target), "Salvando…", async () => { state.settings = await api("/api/settings", { method: "PUT", body: { values: Object.fromEntries(new FormData(e.target)) } }); renderHealth(); await dadosCanal(true); toast("Salvo"); pinta(); }).catch((x) => toast(x.message, true)); };
    $$("[data-clear]").forEach((a) => { a.onclick = () => confirmBox("Apagar esta chave?", "O que depende dela para de funcionar até você colocar outra.", "Apagar", async () => { state.settings = await api("/api/settings", { method: "PUT", body: { values: {}, clear: [a.dataset.clear] } }); renderHealth(); toast("Apagada"); pinta(); }); });
    $$(".silencio select").forEach((x) => { x.onchange = () => { const [a, b] = $$(".silencio select").map((y) => y.value); $('[name="quiet_hours"]').value = a && b && a !== b ? `${a}-${b}` : ""; }; });
    $("#testa")?.addEventListener("click", (e) => ocupa(e.currentTarget, "Testando…", async () => { const i = (state.saldo = await post("/api/openrouter/test")), k = i.chave || {}; renderHealth(); $("#cfg-extra").innerHTML = i.erro ? `<div class="callout">${ic("alert")}<div>${esc(i.erro)}</div></div>` : `<div class="callout ok">${ic("check")}<div>Chave funcionando. ${i.fonte ? `Saldo: <b>${fmtBrl(i.brl)}</b> (${FONTE_SALDO[i.fonte]}). ` : ""}Ela já gastou ${fmtBrl(k.uso_brl || 0)}${k.limite_brl != null ? ` de ${fmtBrl(k.limite_brl)} de limite` : ""}.${i.fonte ? "" : ` Para ver o saldo, cole uma chave de gestão acima ou diga quanto você colocou em <a href="#/custos">Custos</a>.`}</div></div>${i.erro_gestao ? `<div class="callout">${ic("alert")}<div>Chave de gestão: ${esc(i.erro_gestao)}</div></div>` : ""}`; }).catch((x) => { $("#cfg-extra").innerHTML = `<div class="callout">${ic("alert")}<div>${esc(x.message)}</div></div>`; }));
    $("#modelos")?.addEventListener("click", (e) => ocupa(e.currentTarget, "Buscando…", async () => { const g = await api("/api/openrouter/models"); $("#cfg-extra").innerHTML = `<h3>Mais baratos primeiro</h3><div class="tabela alta"><table><tbody>${g.text.slice(0, 60).map((m) => `<tr><td><code>${esc(m.id)}</code></td><td class="small muted n">${m.free ? "grátis" : `US$ ${m.prompt_per_m} / ${m.completion_per_m} por milhão`}</td><td class="n"><button type="button" class="btn small" data-usa="${esc(m.id)}">usar</button></td></tr>`).join("")}</tbody></table></div>`; $$("[data-usa]").forEach((b) => { b.onclick = () => { const i = $('[name="text_model"]'); i.value = b.dataset.usa; i.scrollIntoView({ block: "center", behavior: "smooth" }); toast("Colocado no campo. Falta salvar."); }; }); }).catch((x) => toast(x.message, true)));
  };
  $(".tabs").onclick = (e) => { const b = e.target.closest("[data-g]"); if (b) { aba = b.dataset.g; history.replaceState(null, "", `#/configuracoes?aba=${aba}`); pinta(); } };
  pinta();
};
function campoCfg(f) {
  const vazio = f.secret ? (f.is_set ? `${f.hint} (vazio mantém)` : "cole aqui") : f.default; let i;
  if (f.key === "quiet_hours") { const [a = "", b = ""] = (f.value || "").split("-"), horas = (v) => `<option value="">--</option>${Array.from({ length: 24 }, (_, h) => String(h).padStart(2, "0")).map((h) => `<option value="${h}" ${h === v ? "selected" : ""}>${h}:00</option>`).join("")}`; return `<div class="campo"><span class="field-label">${esc(f.label)}</span><div class="silencio">das <select aria-label="Começo do silêncio">${horas(a)}</select> às <select aria-label="Fim do silêncio">${horas(b)}</select><input type="hidden" name="quiet_hours" value="${esc(f.value)}"></div><span class="help">Nessas horas a VM não grava, para não disputar com os seus outros sistemas.</span></div>`; }
  if (f.kind === "select") i = `<select name="${f.key}">${f.options.map((o) => `<option value="${esc(o)}" ${o === f.value ? "selected" : ""}>${esc((f.key === "arte" ? state.canal?.artes : state.canal?.animacao[f.key])?.find((x) => x.key === o)?.nome || NOME_OPCAO[o] || o)}</option>`).join("")}</select>`;
  else i = `<input name="${f.key}" type="${f.kind === "password" ? "password" : "text"}" ${f.kind === "number" ? 'inputmode="decimal"' : ""} value="${esc(f.value)}" placeholder="${esc(vazio)}" autocomplete="off">`;
  return `<label><span>${esc(f.label)}${f.secret ? (f.is_set ? ` <span class="tag free">salva</span>` : ` <span class="tag">vazia</span>`) : ""}</span>${i}${f.help ? `<span class="help">${esc(f.help)}</span>` : ""}${f.secret && f.is_set ? `<button type="button" class="btn ghost small" data-clear="${f.key}">Apagar chave</button>` : ""}</label>`;
}
