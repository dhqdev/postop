/* Início: o que espera por você, o que está em alta, o que vem por aí, o dinheiro e como a VM está. */
"use strict";

const medidor = (pct, { teto = false } = {}) => { const p = Math.max(0, Math.min(100, pct)), n = p >= 90 ? "ruim" : p >= 70 ? "atencao" : ""; return `<div class="medidor ${n}" role="img" aria-label="${Math.round(p)} por cento"><span style="width:${p ? Math.max(1.5, p) : 0}%"></span>${teto ? "<i></i>" : ""}</div>`; };
const bloco = (id, icone, titulo, link = "", rotulo = "Ver tudo") => `<section class="card bloco"><div class="section-head"><h2>${ic(icone, "sm")} ${titulo}</h2>${link ? `<a class="btn ghost small" href="${link}">${rotulo}</a>` : ""}</div><div id="${id}"></div></section>`;

routes["/"] = async (_, vale) => {
  const c = await dadosCanal(true);
  if (!vale()) return;
  const h = Number(naHora(new Date(), { hour: "2-digit", hour12: false })), oi = h < 12 ? "Bom dia" : h < 18 ? "Boa tarde" : "Boa noite";
  $("#view").innerHTML = `<div class="heroi"><div class="heroi-t"><h1>${oi}!</h1><p id="in-frase">Vamos preparar o próximo vídeo do ${esc(c.nome)}?</p>
      <div class="row"><a class="btn primary lg" href="#/criar">${ic("wand", "sm")} Criar vídeo</a><button type="button" class="btn lg" data-act="faz-video">${ic("rocket", "sm")} Piloto faz um agora</button></div></div>
      <canvas width="420" height="420" data-mini="heroi:david" aria-hidden="true"></canvas></div>
    <div id="in-passos"></div><div id="in-espera"></div><div id="in-parados"></div>
    <div class="painel-in"><div>${bloco("in-agenda", "calendar", "Próximos posts", "#/piloto", "Piloto")}${bloco("in-videos", "film", "Últimos vídeos", "#/videos")}${bloco("in-alta", "flame", "Em alta agora", "#/temas")}</div>
      <div>${bloco("in-gasto", "wallet", "Gasto e saldo da IA", "#/custos", "Custos")}${bloco("in-vm", "gauge", "Sua VM agora")}${bloco("in-fila", "pulse", "Fila", "#/fila")}</div></div>`;
  Mini.observa($(".heroi"), "papel");
  state.sai = () => { Mini.vigia?.disconnect(); Mini.fila = []; };
  const pinta = (id, html) => { const el = $("#" + id); if (el && el._h !== html) { el._h = html; el.innerHTML = html; } };
  every(9000, async () => {
    const d = await api("/api/inicio"); if (!$("#in-agenda")) return;
    // primeiros passos: somem quando tudo estiver feito
    const posta = d.publisher === "nao" || !c.falta_para_postar, passos = [[d.openrouter, "Chave da IA", "Para escrever roteiros novos. Os prontos já funcionam sem ela.", "#/configuracoes?aba=openrouter"], [posta, "Conectar o TikTok", "Para o painel postar por você.", "#/tiktok"], [d.total_videos > 0, "Gravar o primeiro vídeo", "Escolha um roteiro pronto e toque em gravar.", "#/criar"], [d.piloto, "Ligar o piloto automático", "Ele grava e posta nos horários que você escolher.", "#/piloto"]], ok = passos.filter((p) => p[0]).length;
    pinta("in-passos", ok === passos.length ? "" : `<section class="card"><div class="section-head"><h2>Primeiros passos</h2><span class="muted small">${ok} de ${passos.length}</span></div><div class="passos">${passos.map(([f, t, x, l]) => `<a class="passo ${f ? "feito" : ""}" href="${l}"><span class="bola">${ic(f ? "check" : "arrow", "sm")}</span><span><b>${t}</b><span class="small muted">${x}</span></span></a>`).join("")}</div></section>`);
    pinta("in-espera", (d.esperando.length || d.erros.length) ? `<section class="card destaque"><div class="section-head"><h2>${ic("eye", "sm")} Esperando você</h2></div><div class="lista-ep">${d.esperando.map((e) => `<div class="ep"><span class="kind">${ic(LOOK[e.visual]?.[1] || "film")}</span><span class="body"><b class="t">${esc(e.titulo)}</b><span class="meta">${e.status === "aprovar_video" ? "Vídeo pronto para você ver" : "Roteiro para você ler"}${e.quando ? ` · posta ${esc(fmtQuando(e.quando))}` : ""}</span></span>
        ${e.status === "aprovar_video" ? `<button type="button" class="btn small primary" data-act="ep-ve" data-id="${e.id}">${ic("play", "sm")} Ver e aprovar</button>` : `<a class="btn small primary" href="#/criar?id=${e.id}">${ic("edit", "sm")} Ler roteiro</a>`}</div>`).join("")}
        ${d.erros.map((e) => `<div class="ep"><span class="kind erro">${ic("alert")}</span><span class="body"><b class="t">${esc(e.titulo)}</b><span class="err">${esc((e.erro || "Não deu certo.").slice(0, 180))}</span></span><button type="button" class="btn small" data-act="ep-tenta" data-id="${e.id}">${ic("retry", "sm")} Tentar de novo</button><button type="button" class="icon-btn danger" data-act="ep-some" data-id="${e.id}" aria-label="Tirar da lista">${ic("x")}</button></div>`).join("")}</div></section>` : "");
    pinta("in-agenda", d.proximos.length ? `<div class="lista-ep">${d.proximos.map(linhaAgenda).join("")}</div>` : empty("calendar", d.piloto ? "Nada marcado" : "O piloto está desligado", d.piloto ? "Confira os dias e horários do piloto." : "Ligue para o canal postar sozinho, ou agende um vídeo você mesmo.", `<a class="btn small" href="#/piloto">${ic("rocket", "sm")} Abrir piloto</a>`));
    pinta("in-videos", d.videos.length ? `<div class="tiras">${d.videos.map((v) => `<a class="tira" href="#/videos?novo=${v.id}">${capaDe(v)}<span>${esc(v.title)}</span></a>`).join("")}</div>` : empty("film", "Nenhum vídeo ainda", "O primeiro aparece aqui."));
    const resta = d.teto_brl - d.mes_brl;
    pinta("in-gasto", `<div class="numerao">${fmtBrl(d.mes_brl)}${d.teto_brl > 0 ? `<small>de ${fmtBrl(d.teto_brl)}</small>` : ""}</div>${d.teto_brl > 0 ? medidor(100 * d.mes_brl / d.teto_brl) : ""}<p class="small muted">${d.teto_brl > 0 ? resta > 0 ? `Ainda cabem ${fmtBrl(resta)}. Ao chegar no teto, só os visuais grátis continuam.` : "Teto atingido. Os visuais sem IA continuam funcionando." : "Sem teto definido."}</p><div class="dupla"><div><span class="small muted">Hoje</span><b>${fmtBrl(d.hoje_brl)}</b></div><div><span class="small muted">Saldo no OpenRouter</span>${linhaSaldo(d.saldo)}</div></div>`);
    pinta("in-parados", avisoParados(d.parados));
    pinta("in-alta", d.quentes.length ? `<div class="ideias">${d.quentes.slice(0, 3).map(linhaQuente).join("")}</div>` : d.openrouter ? empty("radar", "Nada no radar agora", "Ele procura as notícias que estão dividindo opiniões, com a fonte.", `<a class="btn small" href="#/temas">${ic("radar", "sm")} Abrir o radar</a>`) : empty("flame", "Polêmicas prontas para gravar", "Com a chave da IA, o radar traz as notícias do dia. Sem ela, já tem roteiro pronto.", `<a class="btn small" href="#/criar?modo=prontos&tema=polemica">${ic("flame", "sm")} Ver os prontos</a>`));
    const m = d.maquina, linha = (n, p, x) => p == null ? "" : `<div class="vm"><span>${n}</span>${medidor(p)}<b>${x}</b></div>`;
    pinta("in-vm", linha("Processador", m.carga, `${m.carga}%`) + linha("Memória", m.ram_pct, `${String(m.ram_livre_gb).replace(".", ",")} GB livres`) + linha("Disco", m.disco_pct, `${m.disco_livre_gb} GB livres`) + `<p class="small muted">Grava um vídeo por vez, com ${setting("render_cores")?.value === "2" ? "2 núcleos" : "1 núcleo"}, em prioridade baixa.${valor("quiet_hours") ? ` Silêncio: ${esc(valor("quiet_hours"))} h.` : ""}</p>`);
    pinta("in-fila", d.fila.length ? `<div class="lista-ep">${d.fila.map((j) => `<div class="ep"><span class="kind">${ic(KIND_ICON[j.kind] || "pulse")}</span><span class="body"><b class="t">${esc(j.title)}</b><span class="meta">${esc(j.stage || STATUS[j.status])}</span>${j.status === "running" ? `<div class="progress"><div style="width:${Number(j.progress) || 2}%"></div></div>` : ""}</span></div>`).join("")}</div>` : `<p class="small muted" style="margin:0">Nada gravando agora.</p>`);
  });
};
/* quanto resta na conta do OpenRouter, com a origem do número */
const linhaSaldo = (x) => !x?.tem_chave ? `<a href="#/configuracoes?aba=openrouter">colocar a chave</a>` : x.fonte ? `<b class="${x.pouco ? "warn-text" : ""}">${fmtBrl(x.brl)}</b>` : `<a href="#/custos">ver como mostrar</a>`;
const linhaAgenda = (a) => a.episodio ? `<a class="ep" href="${a.episodio.video_id ? "#/videos?novo=" + a.episodio.video_id : "#/criar?id=" + a.episodio.id}"><span class="kind">${ic(LOOK[a.episodio.visual]?.[1] || "film")}</span><span class="body"><b class="t">${esc(a.episodio.titulo)}</b><span class="meta">${esc(fmtQuando(a.quando))} · ${LOOK[a.episodio.visual]?.[0] || ""}</span></span>${badge(a.episodio.status)}</a>`
  : `<div class="ep vago"><span class="kind">${ic("rocket")}</span><span class="body"><b class="t">${esc(fmtQuando(a.quando))}</b><span class="meta">O piloto escolhe e grava ${new Date(a.grava_em) < new Date() ? "agora há pouco" : esc(fmtQuando(a.grava_em))}</span></span></div>`;

ACTIONS["ep-some"] = async (d) => { await api(`/api/episodios/${d.id}`, { method: "DELETE" }); refreshView(); };

/* assistir e decidir: o vídeo do piloto esperando o seu sim */
ACTIONS["ep-ve"] = async (d) => {
  const e = await api(`/api/episodios/${d.id}`), v = (await api(`/api/videos?job_id=${e.job_id}`))[0];
  if (!v) return toast("Não achei o arquivo deste vídeo.", true);
  modal(esc(e.titulo), `<div class="ve"><video src="${esc(v.url)}" poster="${esc(v.thumb)}" controls playsinline autoplay></video><div>
      <p class="muted">${esc(v.caption || "")}</p><p class="small">${esc(v.hashtags || "")}</p>
      <p class="small muted">${etiquetaLook(e.visual)} ${fmtDur(v.duration)} · custou ${fmtBrl(v.gasto?.brl || 0)} de IA</p>
      <div class="callout ${state.canal.falta_para_postar ? "" : "ok"}">${ic(state.canal.falta_para_postar ? "alert" : "send")}<div>${state.canal.falta_para_postar ? esc(state.canal.falta_para_postar) : e.quando && new Date(e.quando) > new Date() ? `Aprovando, ele vai <b>${esc(fmtQuando(e.quando))}</b> (${esc(DESTINO[state.canal.publisher])}).` : `Aprovando, ele vai agora (${esc(DESTINO[state.canal.publisher])}).`}</div></div>
      <div class="pilha"><button type="button" class="btn primary block" id="ve-sim">${ic("check", "sm")} Aprovar</button><a class="btn block" href="#/criar?id=${e.id}">${ic("edit", "sm")} Mudar e gravar de novo</a><button type="button" class="btn ghost block" id="ve-nao">${ic("trash", "sm")} Descartar</button></div></div></div>`, "", "larga");
  $("#ve-sim").onclick = (ev) => ocupa(ev.currentTarget, "Aprovando…", async () => { await post(`/api/episodios/${e.id}/aprovar`); closeModal(); toast("Aprovado"); pollQueue(); refreshView(); }).catch((x) => toast(x.message, true));
  $("#ve-nao").onclick = () => confirmBox("Descartar este vídeo?", "O arquivo e o roteiro são apagados. O horário fica vago.", "Descartar", async () => { await api(`/api/episodios/${e.id}`, { method: "DELETE" }); await api(`/api/videos/${v.id}`, { method: "DELETE" }); toast("Descartado"); pollQueue(); refreshView(); });
};
