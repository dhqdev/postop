/* Piloto automático: quando, com que visual, de onde vem o roteiro e quanto custa por mês. */
"use strict";

const DIAS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"];
let P = null; // o que veio de /api/piloto
routes["/piloto"] = async (_, vale) => {
  await dadosCanal(true); P = await api("/api/piloto"); if (!vale()) return;
  $("#view").innerHTML = pageHead("rocket", "Piloto automático", "Escolhe o tema, grava e posta sozinho, dentro do seu teto de gasto.") + `<div id="pl-topo"></div><div class="painel-in"><div id="pl"></div><div id="pl-lado"></div></div>`;
  pintaPiloto(); pintaResumo();
  every(15000, async () => { const n = await api("/api/piloto"); P.agenda = n.agenda; P.falta_para_postar = n.falta_para_postar; pintaResumo(); });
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
function pintaResumo() {
  const o = P.opcoes, pv = P.previsao, passa = P.teto_brl > 0 && pv.brl > P.teto_brl;
  $("#pl-topo").innerHTML = `<section class="card chave ${o.ligado ? "ligada" : ""}"><div class="grow"><h2>${o.ligado ? "Ligado" : "Desligado"}</h2><p>${esc(frasePiloto(o))}.</p></div><span class="small muted" id="pl-salvo" role="status"></span>
      <label class="switch gg"><input type="checkbox" id="pl-liga" ${o.ligado ? "checked" : ""} aria-label="Ligar o piloto automático"><span></span></label></section>
    ${P.falta_para_postar ? `<div class="callout">${ic("alert")}<div>${esc(P.falta_para_postar)} Sem isso o piloto grava, mas não consegue postar.</div><a class="btn small" href="#/tiktok">Resolver</a></div>` : ""}`;
  $("#pl-liga").onchange = (e) => { o.ligado = e.target.checked; pintaResumo(); guardaPiloto(); };
  $("#pl-lado").innerHTML = `<section class="card"><h2>Quanto vai custar</h2><div class="numerao">${fmtBrl(pv.brl)}<small>por mês</small></div>${P.teto_brl > 0 ? medidor(100 * pv.brl / P.teto_brl) : ""}
      <p class="small muted">${plural(pv.videos, "vídeo", "vídeos")} em 30 dias, em média ${fmtBrl(pv.por_video)} cada. ${passa ? `<span class="warn-text">Passa do seu teto de ${fmtBrl(P.teto_brl)}: quando o teto chegar, os visuais com IA param.</span>` : P.teto_brl > 0 ? `Teto do mês: ${fmtBrl(P.teto_brl)}.` : ""} <a href="#/custos">Mudar teto</a></p></section>
    <section class="card"><div class="section-head"><h2>Agenda</h2><button type="button" class="btn small" data-act="piloto-agora">${ic("film", "sm")} Gravar um agora</button></div>
      ${P.agenda.length ? `<div class="lista-ep">${P.agenda.map(linhaAgenda).join("")}</div>` : empty("calendar", "Agenda vazia", o.ligado ? "Escolha pelo menos um dia e um horário." : "Ligue o piloto para ver os próximos horários.")}
      <p class="small muted">Horário de ${P.fuso === "America/Sao_Paulo" ? "Brasília" : esc(P.fuso.split("/").pop().replace(/_/g, " "))}.${P.silencio ? ` A VM não grava das ${esc(P.silencio.replace("-", " às "))} h.` : ""}</p></section>`;
}
const PESO = ["não usar", "raro", "às vezes", "normal", "bastante", "muito"];
function pintaPiloto() {
  const o = P.opcoes, soma = () => Object.values(o.visuais).reduce((a, b) => a + b, 0) || 1;
  $("#pl").innerHTML = `
    <section class="card"><h2>Quando postar</h2><div class="field-label">Horários</div><div class="horas" id="pl-horas"></div>
      <div class="field-label" style="margin-top:16px">Dias</div><div class="chips" id="pl-dias">${DIAS.map((d, i) => `<label class="chip"><input type="checkbox" value="${i}" ${o.dias.includes(i) ? "checked" : ""}>${d}</label>`).join("")}</div></section>
    <section class="card"><h2>Visuais no rodízio</h2><p class="small muted">Quanto maior, mais vezes aparece. O valor é a previsão de um vídeo de 40 segundos.</p><div class="pesos">${state.canal.visuais.map((v) => `<div class="peso" data-k="${v.key}"><span class="kind">${ic(LOOK[v.key][1])}</span><span class="body"><b>${esc(v.nome)}</b><span class="small muted">${v.estimativa.gratis ? "sem custo" : `≈ ${preco(v.estimativa)} por vídeo`}</span></span>
      <span class="small muted parte"></span><span class="passador"><button type="button" class="icon-btn" data-d="-1" aria-label="Menos ${esc(v.nome)}">−</button><output></output><button type="button" class="icon-btn" data-d="1" aria-label="Mais ${esc(v.nome)}">+</button></span></div>`).join("")}</div>
      <div id="pl-papel"></div><div id="pl-ia"></div></section>
    <section class="card"><h2>De onde vem o roteiro</h2>${optionCards("roteiro", [["prontos_ia", "layers", "Prontos primeiro, depois IA", `${plural(P.prontos_livres, "roteiro livre", "roteiros livres")} e ${plural(P.ideias, "ideia guardada", "ideias guardadas")}. Quando acabar, a IA escreve.`], ["ia", "sparkle", "Sempre com IA", "Um roteiro novo por vídeo, usando as suas ideias antes. Cerca de R$ 0,01 cada."], ["prontos", "book", "Só os prontos", "Não gasta nada. Para quando eles acabarem."]], o.roteiro, "Origem do roteiro", "uma")}
      ${o.roteiro !== "prontos" && !P.openrouter ? `<div class="callout">${ic("key")}<div>Falta a chave do OpenRouter para a IA escrever.</div><a class="btn small" href="#/configuracoes?aba=openrouter">Colocar</a></div>` : ""}
      <div class="field-label" style="margin-top:16px">Tamanho dos roteiros da IA</div>${radioChips("tamanho_roteiro", [["curto", "Curto, cerca de 40 s"], ["medio", "Médio, mais de 1 min"]], o.tamanho_roteiro, "Tamanho")}<p class="help"><a href="#/temas">Escolher temas e ver ideias</a></p></section>
    <section class="card"><h2>Antes de postar</h2>${optionCards("aprovar", [["video", "eye", "Me mostra o vídeo", "Ele grava e espera o seu sim. Recomendado no começo."], ["roteiro", "text", "Me mostra o roteiro", "Você lê o texto, ele grava e posta."], ["nenhuma", "rocket", "Posta sozinho", "Sem parar em nenhuma etapa."]], o.aprovar, "Aprovação", "uma")}
      <div style="margin-top:18px">${faixa("antecedencia_h", "Gravar quantas horas antes", 1, 24, 1, o.antecedencia_h, " h")}</div></section>
    <section class="card"><h2>Seus produtos</h2>${faixa("produto_cada", "Citar um produto a cada", 0, 12, 1, o.produto_cada, " vídeos")}<p class="help" id="pl-prod"></p></section>`;
  const horas = () => { $("#pl-horas").innerHTML = o.horarios.map((h, i) => `<span class="hora"><input type="time" value="${esc(h)}" data-i="${i}" aria-label="Horário ${i + 1}"><button type="button" class="icon-btn" data-tira="${i}" aria-label="Tirar horário ${esc(h)}">${ic("x", "sm")}</button></span>`).join("") + (o.horarios.length < 6 ? `<button type="button" class="btn small" data-mais>${ic("plus", "sm")} Horário</button>` : ""); };
  const pesos = () => { $$(".peso").forEach((l) => { const n = o.visuais[l.dataset.k] || 0; $("output", l).textContent = PESO[n]; $(".parte", l).textContent = n ? `${Math.round(100 * n / soma())}%` : ""; l.classList.toggle("zero", !n); $('[data-d="-1"]', l).disabled = !n; $('[data-d="1"]', l).disabled = n >= 5; });
    $("#pl-ia").innerHTML = o.visuais.ia ? `<div class="field-label" style="margin-top:16px">No visual com IA</div>${radioChips("ia_modo", [["cenario", "Só cenários"], ["cena", "Cenas inteiras"], ["video", "Cenas em vídeo"]], o.ia_modo, "O que a IA faz")}${P.openrouter ? "" : `<p class="help warn-text">Sem a chave do OpenRouter, o piloto usa o Estúdio 3D no lugar.</p>`}` : ""; };
  const prod = () => { $("#pl-prod").innerHTML = o.produto_cada ? `Os produtos ativos entram em rodízio, com aviso de conteúdo promocional. <a href="#/produtos">Ver produtos</a>` : "O piloto não cita produtos."; };
  const formatos = () => { const el = $("#pl-papel"), quer = o.visuais.papel > 0; if (!!el.firstChild === quer) return; el.innerHTML = quer ? `<div class="field-label" style="margin-top:16px">Formatos de personagem no Papel</div>${gradeFormatos("formatos", o.formatos, "checkbox")}<p class="help">Marque mais de um para o piloto revezar, um por vídeo.</p>` : ""; if (quer) Mini.observa(el, "papel"); };
  horas(); pesos(); prod(); formatos();
  const raiz = $("#pl");
  raiz.onclick = (e) => {
    const tira = e.target.closest("[data-tira]"), passo = e.target.closest("[data-d]");
    if (tira) { o.horarios.splice(+tira.dataset.tira, 1); horas(); guardaPiloto(); pintaResumo(); }
    if (e.target.closest("[data-mais]")) { const usadas = new Set(o.horarios), sug = ["12:00", "19:00", "07:00", "21:00", "17:00", "09:00", "15:00"].find((h) => !usadas.has(h)); o.horarios = [...o.horarios, sug].sort(); horas(); guardaPiloto(); pintaResumo(); }
    if (passo) { const k = passo.closest(".peso").dataset.k; o.visuais[k] = Math.max(0, Math.min(5, (o.visuais[k] || 0) + Number(passo.dataset.d))); pesos(); formatos(); guardaPiloto(); }
  };
  raiz.onchange = (e) => {
    const n = e.target.name; if (e.target.type === "time") { if (!e.target.value) return; o.horarios[+e.target.dataset.i] = e.target.value; } else if (e.target.closest("#pl-dias")) o.dias = $$("#pl-dias input:checked").map((x) => +x.value);
    else if (n === "formatos") { const l = $$('[name="formatos"]:checked').map((x) => x.value); if (!l.length) { e.target.checked = true; return toast("Deixe pelo menos um formato marcado.", true); } o.formatos = l; }
    else if (n) o[n] = e.target.type === "range" ? Number(e.target.value) : e.target.value; else return;
    if (n === "produto_cada") prod(); if (n === "roteiro") pintaPiloto(); guardaPiloto(); pintaResumo();
  };
}
