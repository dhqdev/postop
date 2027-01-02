/* Vídeos: a biblioteca, o agendamento e a tela de postagem do TikTok. */
"use strict";

const FILTROS = [["all", "Todos"], ["aprovar", "Para aprovar"], ["guardado", "Prontos"], ["marcado", "Agendados"], ["posted", "Postados"], ["antigo", "Antigos"]];
const jaPostado = (v) => ["published", "inbox"].includes(v.tiktok_status);
routes["/videos"] = async (query) => {
  const novo = Number(query.get("novo") || 0), job = query.get("job"); let filtro = novo || job ? "all" : sessionStorage.getItem("vFiltro") || "all", eps = new Map(), primeira = true;
  $("#view").innerHTML = pageHead("film", "Vídeos", job ? `Do trabalho nº ${esc(job)} da fila · <a href="#/videos">ver todos</a>` : "Assista, agende e poste.", `<a class="btn primary" href="#/criar">${ic("wand", "sm")} Criar vídeo</a>`) +
    `<div id="v-parados"></div><div class="toolbar"><div class="chips rol" id="filtros"></div></div><div id="list" class="videos"></div>`;
  const grupo = (v) => { const e = eps.get(v.id); return v.kind !== "canal" ? "antigo" : jaPostado(v) ? "posted" : e?.status === "aprovar_video" ? "aprovar" : e?.status === "pronto" && e.quando && new Date(e.quando) > new Date() ? "marcado" : "guardado"; };
  const desenha = () => {
    const l = $("#list"); if (!l) return; const n = {}; state.videos.forEach((v) => { n[grupo(v)] = (n[grupo(v)] || 0) + 1; n.all = (n.all || 0) + 1; }); if (filtro !== "all" && !n[filtro]) filtro = "all";
    const chips = FILTROS.filter(([k]) => k === "all" || n[k]).map(([k, t]) => `<button type="button" class="chip" data-f="${k}" aria-pressed="${k === filtro}">${t} <small>${n[k] || 0}</small></button>`).join(""); if ($("#filtros")._h !== chips) { $("#filtros")._h = chips; $("#filtros").innerHTML = chips; }
    const vids = state.videos.filter((v) => filtro === "all" || grupo(v) === filtro), sig = filtro + vids.map((v) => { const e = eps.get(v.id); return [v.id, v.tiktok_status, v.title, v.caption, v.hashtags, v.tiktok_error, e?.status, e?.quando, v.meta?.apagado].join(); }).join("|");
    if (l._sig === sig) return; l._sig = sig; // não recria os players: não corta quem está assistindo
    l.innerHTML = vids.length ? vids.map((v) => cartaoVideo(v, eps.get(v.id))).join("") : `<div class="card tudo">${empty("film", "Nenhum vídeo ainda", "Escolha um roteiro pronto e grave o primeiro. Não custa nada.", `<a class="btn primary" href="#/criar">${ic("wand", "sm")} Criar vídeo</a>`)}</div>`;
    if (primeira && novo) { const c = $(`.vcard[data-id="${novo}"]`); c?.classList.add("flash"); c?.scrollIntoView({ block: "center" }); } primeira = false;
  };
  $("#filtros").addEventListener("click", (e) => { const b = e.target.closest("[data-f]"); if (b) { filtro = b.dataset.f; sessionStorage.setItem("vFiltro", filtro); desenha(); } });
  every(8000, async () => {
    const [v, e] = await Promise.all([api("/api/videos" + (job ? `?job_id=${encodeURIComponent(job)}` : "?limit=300")), api("/api/episodios?limit=300")]);
    state.videos = v; eps = new Map(e.filter((x) => x.video_id).map((x) => [x.video_id, x])); state.eps = eps; desenha();
    const el = $("#v-parados"), h = job ? "" : avisoParados(v.filter((x) => grupo(x) === "guardado" && eps.get(x.id)?.status === "pronto" && !eps.get(x.id).so_guardar && !x.meta?.apagado).length); if (el && el._h !== h) { el._h = h; el.innerHTML = h; }
  });
};
function cartaoVideo(v, e) {
  const sumiu = v.meta?.apagado, marcado = e?.status === "pronto" && e.quando && new Date(e.quando) > new Date();
  return `<article class="vcard" data-id="${v.id}"><button type="button" class="media" data-act="${e?.status === "aprovar_video" ? "ep-ve" : "video-ve"}" data-id="${e?.status === "aprovar_video" ? e.id : v.id}" aria-label="Assistir ${esc(v.title)}" ${sumiu ? "disabled" : ""}>${capaDe(v)}${sumiu ? "" : `<span class="toca">${ic("play")}</span>`}
      <span class="pill">${v.kind === "canal" ? ic(LOOK[v.meta?.look]?.[1] || "film") + (LOOK[v.meta?.look]?.[0] || "Vídeo") : ic("film") + "Antigo"}</span><span class="pill right">${fmtDur(v.duration)}</span></button>
    <div class="body"><h3 class="title">${esc(v.title)}</h3>
      <div class="estado">${e?.status === "aprovar_video" ? badge("aprovar_video") : v.tiktok_status ? badge(v.tiktok_status) : marcado ? `<span class="badge espera">${ic("calendar", "sm")}${esc(fmtQuando(e.quando))}</span>` : `<span class="badge">não postado</span>`}
        ${v.meta?.tiktok_url ? `<a class="small" href="${esc(v.meta.tiktok_url)}" target="_blank" rel="noopener">ver no TikTok ${ic("external", "sm")}</a>` : ""}${v.kind === "canal" ? `<span class="small muted gasto" title="O que a IA cobrou neste vídeo">${ic("coin", "sm")}${miudo(v.gasto?.brl)}</span>` : ""}${e?.erro && !v.tiktok_error ? `<span class="err small">${esc(e.erro.slice(0, 140))}</span>` : ""}</div>
      ${v.tiktok_error ? `<div class="err small">${esc(v.tiktok_error.slice(0, 200))}</div>` : ""}${sumiu ? `<div class="small muted">Arquivo apagado pela limpeza automática.</div>` : ""}
      <div class="actions">${sumiu ? "" : e?.status === "aprovar_video" ? `<button type="button" class="btn small primary" data-act="ep-ve" data-id="${e.id}">${ic("eye", "sm")} Aprovar</button>` : `<button type="button" class="btn small primary" data-act="video-post" data-id="${v.id}">${ic("send", "sm")} ${jaPostado(v) ? "Repostar" : "Postar"}</button>`}
        ${e?.status === "pronto" && !sumiu ? `<button type="button" class="icon-btn" data-act="video-marca" data-id="${v.id}" title="Agendar" aria-label="Agendar">${ic("calendar")}</button>` : ""}
        <details class="menu"><summary class="icon-btn" aria-label="Mais opções">${ic("dots")}</summary><div>${e ? `<button type="button" data-act="abre-ep" data-id="${e.id}">${ic("edit", "sm")} Abrir roteiro</button><button type="button" data-act="ep-copia" data-id="${e.id}">${ic("copy", "sm")} Fazer versão nova</button>` : ""}
          <button type="button" data-act="video-edit" data-id="${v.id}">${ic("text", "sm")} Editar legenda do post</button>${sumiu ? "" : `<a href="${esc(v.url)}" download="${esc(v.title.replace(/[\\/:*?"<>|]/g, "").slice(0, 60) || "video")}.mp4">${ic("download", "sm")} Baixar</a>`}<button type="button" data-act="video-delete" data-id="${v.id}">${ic("trash", "sm")} Apagar</button></div></details></div></div></article>`;
}
ACTIONS["video-ve"] = (d) => {
  const v = state.videos.find((x) => x.id === Number(d.id)), e = state.eps.get(v.id);
  modal(esc(v.title), `<div class="ve"><video src="${esc(v.url)}" poster="${esc(v.thumb)}" controls playsinline autoplay></video><div><p>${esc(v.caption || "")}</p><p class="small muted">${esc(v.hashtags || "")}</p>
      <p class="small muted">${etiquetaLook(v.meta?.look)} ${fmtDur(v.duration)} · gravado ${esc(fmtAgo(v.created_at))}</p>${v.kind === "canal" ? contaDoVideo(v.gasto) : ""}
      <div class="pilha"><button type="button" class="btn primary block" data-act="video-post" data-id="${v.id}">${ic("send", "sm")} ${jaPostado(v) ? "Repostar" : "Postar no TikTok"}</button>${e ? `<a class="btn block" href="#/criar?id=${e.id}">${ic("edit", "sm")} Abrir roteiro</a>` : ""}<a class="btn ghost block" href="${esc(v.url)}" download>${ic("download", "sm")} Baixar</a></div></div></div>`, "", "larga");
};
/* quanto este vídeo gastou, item por item */
const contaDoVideo = (g) => !g?.itens?.length ? `<div class="callout ok">${ic("coin")}<div>Este vídeo não usou IA paga: <b>R$ 0,00</b>.</div></div>` : `<table class="conta"><tbody>${g.itens.map((i) => `<tr><td>${esc(nomeGasto(i.tipo))}${i.tipo === "imagem" && i.qtd > 1 ? ` <span class="muted">× ${Math.round(i.qtd)}</span>` : i.tipo === "video" ? ` <span class="muted">${Math.round(i.qtd)} s</span>` : ""}<br><span class="small muted quebra">${esc(i.modelo)}</span></td><td>${miudo(i.brl)}</td></tr>`).join("")}<tr class="soma"><td>Gasto deste vídeo</td><td>${miudo(g.brl)}</td></tr></tbody></table>`;
ACTIONS["abre-ep"] = (d) => vai(`/criar?id=${d.id}`);
ACTIONS["video-delete"] = (d) => confirmBox("Apagar este vídeo?", "O arquivo sai do servidor. O que já foi postado no TikTok continua lá.", "Apagar", async () => { await api(`/api/videos/${d.id}`, { method: "DELETE" }); toast("Apagado"); refreshView(); });
ACTIONS["video-marca"] = (d) => {
  const e = state.eps.get(Number(d.id)), falta = state.canal.falta_para_postar;
  modal("Agendar este vídeo", `<form id="fm"><label>Dia e hora<input type="datetime-local" name="hora" required value="${paraCampo(e.quando && new Date(e.quando) > new Date() ? e.quando : Date.now() + 36e5)}"></label><p class="small muted">Vai por: <b>${esc(DESTINO[state.canal.publisher])}</b>. <a href="#/tiktok">Mudar</a></p>${falta ? `<div class="callout">${ic("alert")}<div>${esc(falta)}</div></div>` : ""}
    <div class="modal-foot">${e.quando ? `<button type="button" class="btn ghost" id="desmarca">Tirar da agenda</button>` : ""}<button class="btn primary">${ic("calendar", "sm")} Agendar</button></div></form>`);
  const guarda = async (quando) => { await api(`/api/episodios/${e.id}`, { method: "PATCH", body: { quando } }); closeModal(); toast(quando ? "Agendado para " + fmtQuando(quando) : "Saiu da agenda"); refreshView(); };
  $("#fm").onsubmit = (ev) => { ev.preventDefault(); const q = new Date(new FormData(ev.target).get("hora")); if (q < new Date()) return toast("Esse horário já passou.", true); guarda(q.toISOString()).catch((x) => toast(x.message, true)); };
  $("#desmarca")?.addEventListener("click", () => guarda(null).catch((x) => toast(x.message, true)));
};
ACTIONS["video-edit"] = (d) => {
  const id = Number(d.id), v = state.videos.find((x) => x.id === id);
  modal("Texto do post", `<form id="ef"><label>Título<input name="title" value="${esc(v.title)}"></label><label>Legenda<textarea name="caption">${esc(v.caption)}</textarea></label><label>Hashtags<input name="hashtags" value="${esc(v.hashtags)}"></label>
    <div class="modal-foot"><button type="button" class="btn" data-act="close">Cancelar</button><button class="btn primary">Salvar</button></div></form>`);
  $("#ef").onsubmit = async (e) => { e.preventDefault(); try { await api(`/api/videos/${id}`, { method: "PATCH", body: Object.fromEntries(new FormData(e.target)) }); closeModal(); toast("Salvo"); refreshView(); } catch (err) { toast(err.message, true); } };
};

/* ------------------------------------------------------------ postar */
const TT_LINKS = { music: "https://www.tiktok.com/legal/page/global/music-usage-confirmation/en", branded: "https://www.tiktok.com/legal/page/global/bc-policy/en" };
const fmtTime = (s) => s >= 60 ? `${Math.floor(s / 60)} min${s % 60 ? ` ${Math.round(s % 60)} s` : ""}` : `${Math.round(s)} s`;
async function mandaPost(id, body) {
  await post(`/api/videos/${id}/tiktok`, body); closeModal(); pollQueue(); refreshView();
  toast(body.mode === "inbox" ? "Indo para o app do TikTok. Quando a notificação chegar no celular, toque nela para publicar." : "Enviando. O TikTok leva alguns minutos para mostrar no perfil.");
}
/* Segue as regras de tela da Content Posting API: conta visível, privacidade sem valor padrão, interações
   desmarcadas, aviso de conteúdo comercial e consentimento de música antes do botão. */
ACTIONS["video-post"] = async (d) => {
  const id = Number(d.id), v = state.videos.find((x) => x.id === id), s = await loadSettings(), caminho = state.canal.publisher === "nao" ? "rascunho" : state.canal.publisher, temUP = Boolean(setting("upload_post_key")?.is_set && valor("upload_post_user"));
  const up = caminho === "upload_post"; if (!s.tiktok.connected && !temUP) return modal(up ? "Falta completar o Upload-Post" : "Falta conectar o TikTok", `<p class="muted">${up ? "Coloque a chave e o nome do perfil do Upload-Post na aba TikTok para o painel postar." : "Conecte a sua conta para o painel postar."} Enquanto isso, você pode baixar o vídeo e subir pelo celular.</p>`, `<a class="btn" href="${esc(v.url)}" download>${ic("download", "sm")} Baixar vídeo</a><a class="btn primary" href="#/tiktok">${ic("link", "sm")} ${up ? "Completar" : "Conectar"}</a>`);
  const texto = [v.caption || v.title, v.hashtags].filter(Boolean).join("\n\n"); let conta = null, erroConta = "";
  if (s.tiktok.connected) { try { conta = await api("/api/tiktok/creator"); } catch (e) { erroConta = e.message; } }
  const max = Number(conta?.max_video_post_duration_sec || 0), longo = max > 0 && v.duration > max + .5, modos = [...(s.tiktok.connected ? [["inbox", "Rascunhos do app"]] : []), ...(conta ? [["direct", "Publicar direto"]] : []), ...(temUP ? [["upload_post", "Upload-Post"]] : [])];
  const pref0 = { rascunho: "inbox", direto: "direct", upload_post: "upload_post" }[caminho], padrao = modos.some(([m]) => m === pref0) && !(longo && pref0 === "direct") ? pref0 : modos[0][0];
  const quem = conta?.creator_nickname || s.tiktok.display_name || valor("upload_post_user") || "sua conta", user = conta?.creator_username || s.tiktok.username, proprio = Boolean(v.meta?.produto_id);
  const deixa = (n, t, off) => `<label class="check ${off ? "off" : ""}"><input type="checkbox" name="${n}" ${off ? "disabled" : ""}> ${t}${off ? ` <span class="muted small">(desligado na sua conta)</span>` : ""}</label>`;
  modal("Postar no TikTok", `<form id="pf" class="post-form"><div class="post-top"><video src="${esc(v.url)}" poster="${esc(v.thumb)}" muted playsinline controls preload="metadata"></video><div class="who">${conta?.creator_avatar_url ? `<img src="${esc(conta.creator_avatar_url)}" alt="" referrerpolicy="no-referrer">` : `<span class="av">${ic("user")}</span>`}
      <div><b>${esc(quem)}</b>${user ? `<div class="muted small">@${esc(user)}</div>` : ""}<div class="muted small">${fmtDur(v.duration)} de vídeo${max ? ` · sua conta posta até ${fmtTime(max)}` : ""}</div></div></div></div>
    ${erroConta ? `<div class="callout">${ic("alert")}<div>${esc(erroConta)}</div></div>` : ""}<div class="field-label">Por onde</div>${radioChips("mode", modos, padrao, "Por onde postar")}
    <p class="help" data-so="inbox">O vídeo chega como notificação no app do TikTok, no seu celular. Você toca, confere e publica em público. Copie o texto abaixo para colar lá.</p>
    <label style="margin-top:14px"><span>Texto do post <span class="muted small" id="tt-n"></span></span><textarea name="title" maxlength="2200" rows="4">${esc(texto)}</textarea></label>
    <button type="button" class="btn small" data-so="inbox" data-act="copy" data-copy="${esc(texto)}">${ic("copy", "sm")} Copiar texto</button>
    <div data-so="direct upload_post"><label>Quem pode ver<select name="privacy"><option value="" selected disabled>Escolha...</option>${(conta?.privacy_level_options || ["PUBLIC_TO_EVERYONE", "MUTUAL_FOLLOW_FRIENDS", "FOLLOWER_OF_CREATOR", "SELF_ONLY"]).filter((o) => PRIVACY[o]).map((o) => `<option value="${o}">${PRIVACY[o]}</option>`).join("")}</select></label>
      ${longo ? `<div class="callout" data-so="direct">${ic("alert")}<div>A sua conta só publica até ${fmtTime(max)} pela API. Use os rascunhos.</div></div>` : ""}
      <div class="field-label">Permitir que as pessoas</div><div class="allow">${deixa("allow_comment", "Comentem", conta?.comment_disabled)}${deixa("allow_duet", "Façam dueto", conta?.duet_disabled)}${deixa("allow_stitch", "Façam costura (stitch)", conta?.stitch_disabled)}</div>
      ${toggle("disclose", "Divulga algo comercial", "Ligue se o vídeo promove você, um produto seu ou outra marca.", proprio)}
      <div id="dis" class="disclose" hidden><label class="check"><input type="checkbox" name="brand_organic" ${proprio ? "checked" : ""}> <span><b>Sua marca</b><br><span class="muted small">Você está promovendo você ou o seu próprio negócio.</span></span></label><label class="check" id="bc"><input type="checkbox" name="brand_content"> <span><b>Conteúdo de marca</b><br><span class="muted small">Você está promovendo outra marca (parceria paga).</span></span></label><p class="help" id="dis-t"></p></div>
      ${toggle("is_aigc", "Avisar que usa IA", "Voz sintética ou imagens de IA. O TikTok exige para IA realista e recomenda nos outros casos.", v.meta?.ia !== false)}</div>
    <p class="help consent" id="cons"></p><div class="modal-foot"><button type="button" class="btn" data-act="close">Cancelar</button><button class="btn primary" id="pf-go"></button></div></form>`);
  const f = $("#pf"), marca = (n) => f.elements[n].checked;
  const acerta = () => {
    const modo = new FormData(f).get("mode"), dis = marca("disclose"), org = dis && marca("brand_organic"), bc = dis && marca("brand_content"), priv = f.elements.privacy, so = $('option[value="SELF_ONLY"]', priv);
    $$("[data-so]", f).forEach((el) => { el.hidden = !el.dataset.so.split(" ").includes(modo); }); $("#dis").hidden = !dis; $("#tt-n").textContent = `${[...f.elements.title.value].length}/2200`;
    if (so) { so.disabled = bc; so.textContent = bc ? `${PRIVACY.SELF_ONLY}: não vale para conteúdo de marca` : PRIVACY.SELF_ONLY; } if (bc && priv.value === "SELF_ONLY") priv.value = "";
    f.elements.brand_content.disabled = priv.value === "SELF_ONLY"; $("#bc").classList.toggle("off", f.elements.brand_content.disabled);
    $("#dis-t").innerHTML = bc ? "O vídeo sai marcado como <b>Parceria paga</b>." : org ? "O vídeo sai marcado como <b>Conteúdo promocional</b>." : "Escolha pelo menos uma opção.";
    const mus = `<a href="${TT_LINKS.music}" target="_blank" rel="noopener">Confirmação de Uso de Música</a>`; $("#cons").innerHTML = bc && modo !== "inbox" ? `Ao postar, você concorda com a <a href="${TT_LINKS.branded}" target="_blank" rel="noopener">Política de Conteúdo de Marca</a> e a ${mus} do TikTok.` : `Ao postar, você concorda com a ${mus} do TikTok.`;
    $("#pf-go").disabled = modo !== "inbox" && (!priv.value || (dis && !org && !bc) || (longo && modo === "direct")); $("#pf-go").innerHTML = `${ic("send", "sm")} ${modo === "inbox" ? "Mandar para o app" : "Postar"}`;
  };
  f.addEventListener("input", acerta); f.addEventListener("change", acerta); acerta();
  f.addEventListener("submit", (e) => { e.preventDefault(); const modo = new FormData(f).get("mode"), title = f.elements.title.value;
    ocupa($("#pf-go"), "Enviando…", () => mandaPost(id, modo === "inbox" ? { mode: "inbox", title } : { mode: modo, title, privacy: f.elements.privacy.value, disable_comment: !marca("allow_comment"), disable_duet: !marca("allow_duet"), disable_stitch: !marca("allow_stitch"), brand_organic: marca("disclose") && marca("brand_organic"), brand_content: marca("disclose") && marca("brand_content"), is_aigc: marca("is_aigc") })).catch((x) => { toast(x.message, true); acerta(); }); });
};
