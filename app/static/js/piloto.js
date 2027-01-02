/* Piloto automático: quando, com que visual, de onde vem o roteiro e quanto custa por mês. */
"use strict";

const DIAS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"];
let P = null; // o que veio de /api/piloto
routes["/piloto"] = async (_, vale) => {
  await dadosCanal(true); P = await api("/api/piloto"); if (!vale()) return;
  $("#view").innerHTML = pageHead("rocket", "Piloto automático", "Escolhe o assunto, escreve, grava e posta sozinho, dentro do seu teto de gasto.") + `<div id="pl-topo"></div><div class="painel-in"><div id="pl"></div><div id="pl-lado"></div></div>`;
  pintaPiloto(); pintaResumo();
  every(15000, async () => { const n = await api("/api/piloto"); Object.assign(P, { agenda: n.agenda, falta_para_postar: n.falta_para_postar, parados: n.parados, quentes: n.quentes, radar: n.radar }); pintaResumo(); });
};
/* as opções da tela são sempre o mesmo objeto: a resposta do servidor não pode trocá-lo, senão a mudança seguinte se perde */
const guardaPiloto = calma(async () => {
  const s = $("#pl-salvo"); if (s) s.textContent = "salvando…";
  try { const n = await api("/api/piloto", { method: "PUT", body: P.opcoes }); if (!$("#pl")) return; P = { ...n, opcoes: P.opcoes }; pintaResumo(); if ($("#pl-salvo")) $("#pl-salvo").textContent = "salvo"; }
  catch (e) { toast(e.message, true); P = await api("/api/piloto"); if ($("#pl")) { pintaPiloto(); pintaResumo(); } }
}, 450);
function frasePiloto(o) {
  const n = o.horarios.length, d = o.dias.length === 7 ? "todos os dias" : o.dias.length === 5 && !o.dias.some((x) => x > 4) ? "de segunda a sexta" : o.dias.map((x) => DIAS[x].toLowerCase()).join(", ");
  return n && o.dias.length ? `${plural(n, "vídeo", "vídeos")} por dia, às ${o.horarios.join(", ").replace(/, ([^,]*)$/, " e $1")}, ${d}` : "Escolha horários e dias";
}
/* vídeos prontos que ninguém marcou: um toque dá um horário da agenda para cada um */
const avisoParados = (n) => n > 0 && !state.canal.falta_para_postar ? `<div class="callout">${ic("film")}<div><b>${plural(n, "vídeo pronto", "vídeos prontos")}</b> sem horário para postar.</div><button type="button" class="btn small primary" data-act="marca-parados">${ic("calendar", "sm")} Marcar horários</button></div>` : "";
ACTIONS["marca-parados"] = (_, el) => ocupa(el, "Marcando…", async () => { const r = await post("/api/piloto/espalhar"); toast(r.marcados ? `${plural(r.marcados, "vídeo entrou", "vídeos entraram")} na agenda, um por horário` : "Nenhum vídeo parado"); refreshView(); }).catch((x) => toast(x.message, true));
function pintaResumo() {
  const o = P.opcoes, pv = P.previsao, passa = P.teto_brl > 0 && pv.brl > P.teto_brl;
  $("#pl-topo").innerHTML = `<section class="card chave ${o.ligado ? "ligada" : ""}"><div class="grow"><h2>${o.ligado ? "Ligado" : "Desligado"}</h2><p>${esc(frasePiloto(o))}.</p></div><span class="small muted" id="pl-salvo" role="status"></span>
      <label class="switch gg"><input type="checkbox" id="pl-liga" ${o.ligado ? "checked" : ""} aria-label="Ligar o piloto automático"><span></span></label></section>
    ${P.falta_para_postar ? `<div class="callout">${ic("alert")}<div>${esc(P.falta_para_postar)} Sem isso o piloto grava, mas não consegue postar.</div><a class="btn small" href="#/tiktok">Resolver</a></div>` : avisoParados(P.parados)}`;
  $("#pl-liga").onchange = (e) => { o.ligado = e.target.checked; pintaResumo(); guardaPiloto(); };
  $("#pl-lado").innerHTML = `<section class="card"><h2>Quanto vai custar</h2><div class="numerao">${fmtBrl(pv.brl)}<small>por mês</small></div>${P.teto_brl > 0 ? medidor(100 * pv.brl / P.teto_brl) : ""}
      <p class="small muted">${plural(pv.videos, "vídeo", "vídeos")} em 30 dias, em média ${fmtBrl(pv.por_video)} cada.${pv.radar_brl > 0 ? ` O radar de notícias entra com ${fmtBrl(pv.radar_brl)}.` : ""} ${passa ? `<span class="warn-text">Passa do seu teto de ${fmtBrl(P.teto_brl)}: quando o teto chegar, os visuais com IA param.</span>` : P.teto_brl > 0 ? `Teto do mês: ${fmtBrl(P.teto_brl)}.` : ""} <a href="#/custos">Mudar teto</a></p></section>
    <section class="card"><div class="section-head"><h2>Agenda</h2><button type="button" class="btn small" data-act="faz-video">${ic("film", "sm")} Gravar um agora</button></div>
      ${P.agenda.length ? `<div class="lista-ep">${P.agenda.map(linhaAgenda).join("")}</div>` : empty("calendar", "Agenda vazia", o.ligado ? "Escolha pelo menos um dia e um horário." : "Ligue o piloto para ver os próximos horários.")}
      <p class="small muted">Horário de ${P.fuso === "America/Sao_Paulo" ? "Brasília" : esc(P.fuso.split("/").pop().replace(/_/g, " "))}.${P.silencio ? ` A VM não grava das ${esc(P.silencio.replace("-", " às "))} h.` : ""}</p></section>
    ${P.quentes.length ? `<section class="card"><div class="section-head"><h2>${ic("flame", "sm")} Próximos assuntos quentes</h2><a class="btn ghost small" href="#/temas">Ver todos</a></div><div class="lista-ep">${P.quentes.map((i) => `<div class="ep"><span class="kind">${ic(iconeTema(i.tema))}</span><span class="body"><b class="t">${esc(i.titulo)}</b><span class="meta">${fonteDe(i)}</span></span></div>`).join("")}</div></section>` : ""}`;
}
const PESO = ["fora", "raro", "às vezes", "normal", "bastante", "muito"];
function pintaPiloto() {
  const o = P.opcoes, soma = () => Object.values(o.visuais).reduce((a, b) => a + b, 0) || 1;
  $("#pl").innerHTML = `
    <section class="card"><h2>Quando postar</h2><div class="field-label">Horários</div><div class="horas" id="pl-horas"></div>
      <div class="field-label" style="margin-top:16px">Dias</div><div class="chips" id="pl-dias">${DIAS.map((d, i) => `<label class="chip"><input type="checkbox" value="${i}" ${o.dias.includes(i) ? "checked" : ""}>${d}</label>`).join("")}</div></section>
    <section class="card"><h2>Assuntos</h2>${faixa("quentes", "Polêmicas e assuntos do momento", 0, 100, 5, o.quentes, "%")}<p class="help" id="pl-quentes"></p>
      <div class="field-label" style="margin-top:16px">Radar de notícias</div>${radioChips("radar", [["diario", "Todo dia"], ["semanal", "Toda semana"], ["nao", "Não procurar"]], o.radar, "Radar de notícias")}<p class="help" id="pl-radar"></p>
      <p class="help"><a href="#/temas">Escolher os temas e ver o que está em alta</a></p></section>
    <section class="card"><div class="section-head"><h2>Visuais no rodízio</h2><button type="button" class="btn small ghost" data-todos>Todos iguais</button></div><p class="small muted">Toque em + para aparecer mais vezes. Os ${state.canal.visuais.filter((v) => v.gratis).length} primeiros não custam nada.</p><div class="pesos">${state.canal.visuais.map((v) => `<div class="peso" data-k="${v.key}" title="${esc(v.descricao)}"><img src="${capaLook(v.key)}" alt="" width="45" height="60" loading="lazy"><span class="body"><b>${esc(v.nome)}</b><span class="small muted parte"></span></span>
      <span class="passador"><button type="button" class="icon-btn" data-d="-1" aria-label="Menos ${esc(v.nome)}">−</button><output></output><button type="button" class="icon-btn" data-d="1" aria-label="Mais ${esc(v.nome)}">+</button></span></div>`).join("")}</div>
      <div id="pl-ia"></div><div class="field-label" style="margin-top:18px">Formatos de personagem</div>${gradeFormatos("formatos", o.formatos, "checkbox")}<p class="help">Marque mais de um para o piloto revezar, um por vídeo. Tesoura, pixel e sombra são só do visual Papel.</p></section>
    <section class="card"><h2>De onde vem o roteiro</h2>${optionCards("roteiro", [["prontos_ia", "layers", "Prontos primeiro, depois IA", `${plural(P.prontos_livres, "roteiro livre", "roteiros livres")} e ${plural(P.ideias, "ideia guardada", "ideias guardadas")}. Quando acabar, a IA escreve.`], ["ia", "sparkle", "Sempre com IA", "Um roteiro novo por vídeo, usando as suas ideias antes. Cerca de R$ 0,01 cada."], ["prontos", "book", "Só os prontos", "Não gasta nada. Para quando eles acabarem."]], o.roteiro, "Origem do roteiro", "uma")}
      ${o.roteiro !== "prontos" && !P.openrouter ? `<div class="callout">${ic("key")}<div>Falta a chave do OpenRouter para a IA escrever.</div><a class="btn small" href="#/configuracoes?aba=openrouter">Colocar</a></div>` : ""}
      <div class="field-label" style="margin-top:16px">Tamanho dos roteiros da IA</div>${radioChips("tamanho_roteiro", [["curto", "Curto, cerca de 40 s"], ["medio", "Médio, mais de 1 min"]], o.tamanho_roteiro, "Tamanho")}</section>
    <section class="card"><h2>Antes de postar</h2>${optionCards("aprovar", [["nenhuma", "rocket", "Posta sozinho", "Escreve, grava e posta no horário, sem esperar por você."], ["radar", "flame", "Só os de notícia esperam o meu ok", "O resto vai sozinho. Os assuntos do momento param no Início para você ver."], ["video", "eye", "Me mostra todo vídeo", "Ele grava e espera o seu sim."], ["roteiro", "text", "Me mostra o roteiro", "Você lê o texto, ele grava e posta."]], o.aprovar, "Aprovação", "uma")}
      <div style="margin-top:18px">${faixa("antecedencia_h", "Gravar quantas horas antes", 1, 24, 1, o.antecedencia_h, " h")}</div></section>
    <section class="card"><h2>Seus produtos</h2>${faixa("produto_cada", "Citar um produto a cada", 0, 12, 1, o.produto_cada, " vídeos")}<p class="help" id="pl-prod"></p></section>`;
  const horas = () => { $("#pl-horas").innerHTML = o.horarios.map((h, i) => `<span class="hora"><input type="time" value="${esc(h)}" data-i="${i}" aria-label="Horário ${i + 1}"><button type="button" class="icon-btn" data-tira="${i}" aria-label="Tirar horário ${esc(h)}">${ic("x", "sm")}</button></span>`).join("") + (o.horarios.length < 6 ? `<button type="button" class="btn small" data-mais>${ic("plus", "sm")} Horário</button>` : ""); };
  const pesos = () => { $$(".peso").forEach((l) => { const n = o.visuais[l.dataset.k] || 0; $("output", l).textContent = PESO[n]; const v = visualDe(l.dataset.k).estimativa; $(".parte", l).textContent = [n ? `${Math.round(100 * n / soma())}%` : "", v.gratis ? "" : `≈ ${preco(v)}`].filter(Boolean).join(" · ") || "grátis"; l.classList.toggle("zero", !n); $('[data-d="-1"]', l).disabled = !n; $('[data-d="1"]', l).disabled = n >= 5; });
    $("#pl-ia").innerHTML = o.visuais.ia ? `<div class="field-label" style="margin-top:16px">No Arte com IA</div>${radioChips("ia_modo", [["cenario", "Só cenários"], ["cena", "Cenas inteiras"], ["video", "Cenas em vídeo"]], o.ia_modo, "O que a IA faz")}${P.openrouter ? "" : `<p class="help warn-text">Sem a chave do OpenRouter (ou sem saldo), entra um visual grátis no lugar.</p>`}` : ""; };
  const prod = () => { $("#pl-prod").innerHTML = o.produto_cada ? `Os produtos ativos entram em rodízio, com aviso de conteúdo promocional. <a href="#/produtos">Ver produtos</a>` : "O piloto não cita produtos."; };
  const assuntos = () => {
    const n = Math.round(o.quentes / 10); $("#pl-quentes").textContent = n ? `De cada 10 vídeos, uns ${n} saem de polêmica, atualidade e do que o radar achar. O resto reveza os outros temas.` : "O piloto reveza todos os temas por igual.";
    $("#pl-radar").innerHTML = o.radar === "nao" ? "As polêmicas vêm só dos roteiros prontos e das suas ideias." : !P.openrouter ? `Falta a chave do OpenRouter para o radar funcionar. <a href="#/configuracoes?aba=openrouter">Colocar</a>` : o.roteiro === "prontos" ? "Com “Só os prontos”, o radar fica parado." : `Procura na web, confere a fonte e a IA escreve em cima do fato.${P.radar?.quando ? ` Última busca: ${esc(fmtQuando(P.radar.quando))}.` : ""}`;
  };
  horas(); pesos(); prod(); assuntos(); Mini.observa($("#pl"), "papel");
  const raiz = $("#pl");
  raiz.onclick = (e) => {
    const tira = e.target.closest("[data-tira]"), passo = e.target.closest("[data-d]");
    if (tira) { o.horarios.splice(+tira.dataset.tira, 1); horas(); guardaPiloto(); pintaResumo(); }
    if (e.target.closest("[data-mais]")) { const usadas = new Set(o.horarios), sug = ["12:00", "19:00", "07:00", "21:00", "17:00", "09:00", "15:00"].find((h) => !usadas.has(h)); o.horarios = [...o.horarios, sug].sort(); horas(); guardaPiloto(); pintaResumo(); }
    if (passo) { const k = passo.closest(".peso").dataset.k; o.visuais[k] = Math.max(0, Math.min(5, (o.visuais[k] || 0) + Number(passo.dataset.d))); pesos(); guardaPiloto(); }
    if (e.target.closest("[data-todos]")) { for (const v of state.canal.visuais) o.visuais[v.key] = v.gratis ? 1 : 0; pesos(); guardaPiloto(); }
  };
  raiz.onchange = (e) => {
    const n = e.target.name; if (e.target.type === "time") { if (!e.target.value) return; o.horarios[+e.target.dataset.i] = e.target.value; } else if (e.target.closest("#pl-dias")) o.dias = $$("#pl-dias input:checked").map((x) => +x.value);
    else if (n === "formatos") { const l = $$('[name="formatos"]:checked').map((x) => x.value); if (!l.length) { e.target.checked = true; return toast("Deixe pelo menos um formato marcado.", true); } o.formatos = l; }
    else if (n) o[n] = e.target.type === "range" ? Number(e.target.value) : e.target.value; else return;
    if (n === "produto_cada") prod(); if (n === "quentes" || n === "radar") assuntos(); if (n === "roteiro") pintaPiloto(); guardaPiloto(); pintaResumo();
  };
}
