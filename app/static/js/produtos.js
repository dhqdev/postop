/* Produtos: o que o canal vende. Entram nos vídeos, no post e na página de links. */
"use strict";

routes["/produtos"] = async (_, vale) => {
  const [c, lista] = await Promise.all([dadosCanal(true), api("/api/produtos")]); if (!vale()) return; state.produtos = lista;
  $("#view").innerHTML = pageHead("bag", "Produtos", "Seus e-books, cursos, planilhas ou serviços. O vídeo mostra, a legenda chama, a página de links leva.", `<button type="button" class="btn primary" data-act="produto">${ic("plus", "sm")} Novo produto</button>`) +
    `<div id="pr"></div><section class="card"><div class="section-head"><h2>${ic("link", "sm")} Página de links</h2></div><p class="muted small">Uma página simples e pública com os produtos ativos, para colocar na bio do TikTok. Só o que está ativo aparece; o painel continua fechado com a sua senha.</p>
      ${toggle("links_on", "Página no ar", "", Boolean(c.links))}<div id="pr-link"></div></section>`;
  const link = () => { const u = `${state.me.public_url}/links`; $("#pr-link").innerHTML = state.canal.links ? `<div class="copy"><code>${esc(u)}</code><button type="button" class="btn small" data-act="copy" data-copy="${esc(u)}">${ic("copy", "sm")} Copiar</button><a class="btn small" href="${esc(u)}" target="_blank" rel="noopener">${ic("external", "sm")} Abrir</a></div>` : ""; };
  const pinta = () => {
    $("#pr").innerHTML = state.produtos.length ? `<div class="produtos">${state.produtos.map((p) => `<article class="produto ${p.ativo ? "" : "off"}">${p.imagem ? `<img src="${esc(p.imagem)}" alt="">` : `<span class="sem-foto">${ic("bag", "lg")}</span>`}
      <div class="body"><h3>${esc(p.nome)}</h3><p class="small muted">${esc(p.descricao.slice(0, 140))}</p><p>${p.preco ? `<b>${esc(p.preco)}</b> · ` : ""}<span class="small muted">${plural(p.cliques, "clique", "cliques")}</span>${p.ativo ? "" : ` <span class="tag">pausado</span>`}${p.url ? "" : ` <span class="tag warn-text">sem link</span>`}</p>
      <div class="actions"><button type="button" class="btn small primary" data-act="produto-video" data-id="${p.id}">${ic("wand", "sm")} Criar vídeo</button><button type="button" class="icon-btn" data-act="produto" data-id="${p.id}" aria-label="Editar ${esc(p.nome)}" title="Editar">${ic("edit")}</button><button type="button" class="icon-btn danger" data-act="produto-apaga" data-id="${p.id}" aria-label="Apagar ${esc(p.nome)}" title="Apagar">${ic("trash")}</button></div></div></article>`).join("")}</div>`
      : `<section class="card">${empty("bag", "Nenhum produto ainda", "Cadastre o primeiro e o piloto passa a citar nos vídeos, com o aviso de conteúdo promocional que o TikTok pede.", `<button type="button" class="btn primary" data-act="produto">${ic("plus", "sm")} Cadastrar produto</button>`)}</section>`;
  };
  pinta(); link(); state.poeProdutos = async () => { state.produtos = await api("/api/produtos"); if ($("#pr")) pinta(); };
  $('[name="links_on"]').onchange = async (e) => { try { state.settings = await api("/api/settings", { method: "PUT", body: { values: { links_on: e.target.checked ? "sim" : "nao" } } }); await dadosCanal(true); link(); toast(e.target.checked ? "Página no ar" : "Página fechada"); } catch (x) { toast(x.message, true); } };
};
ACTIONS.produto = (d) => {
  const p = state.produtos.find((x) => x.id === Number(d.id)) || { nome: "", descricao: "", preco: "", url: "", chamada: "LINK NA BIO", fala: "", ativo: true, imagem: "" }; let id = p.id, foto = null;
  modal(id ? "Editar produto" : "Novo produto", `<form id="fpr"><div class="pr-topo"><label class="pr-foto" title="Trocar imagem"><span id="pr-img">${p.imagem ? `<img src="${esc(p.imagem)}" alt="">` : ic("image", "lg")}</span><input type="file" accept="image/*" hidden><small>Imagem</small></label>
      <div class="grow"><label>Nome<input name="nome" required maxlength="200" value="${esc(p.nome)}" placeholder="Ex.: Devocional do Dev"></label><div class="row"><label>Preço<input name="preco" maxlength="60" value="${esc(p.preco)}" placeholder="R$ 29,90"></label><label>Selo no vídeo<input name="chamada" maxlength="24" value="${esc(p.chamada)}"></label></div></div></div>
    <label>Link de compra<input name="url" inputmode="url" maxlength="500" value="${esc(p.url)}" placeholder="https://"></label><label>O que é, para quem é<textarea name="descricao" rows="3" maxlength="4000">${esc(p.descricao)}</textarea></label>
    <label style="margin-bottom:8px">Fala do vídeo<textarea name="fala" rows="2" maxlength="600" placeholder="O que você diz quando mostra o produto">${esc(p.fala)}</textarea></label><button type="button" class="btn small" id="pr-fala">${ic("sparkle", "sm")} Escrever com IA (menos de R$ 0,01)</button>
    ${toggle("ativo", "Ativo", "Aparece na página de links e o piloto pode citar.", p.ativo)}<div class="modal-foot"><button type="button" class="btn" data-act="close">Cancelar</button><button class="btn primary" id="pr-ok">Salvar</button></div></form>`);
  const f = $("#fpr"), dados = () => { const x = Object.fromEntries(new FormData(f)); return { nome: x.nome, descricao: x.descricao, preco: x.preco, url: x.url, chamada: x.chamada, fala: x.fala, ativo: x.ativo === "on" }; };
  const guarda = async () => { const r = id ? await api(`/api/produtos/${id}`, { method: "PUT", body: dados() }) : await post("/api/produtos", dados()); id = r.id; if (foto) { const b = new FormData(); b.append("file", foto); await api(`/api/produtos/${id}/imagem`, { method: "POST", body: b }); foto = null; } await state.poeProdutos?.(); return r; };
  $('input[type="file"]', f).onchange = (e) => { foto = e.target.files[0]; if (foto) { const im = new Image(); im.alt = ""; im.src = URL.createObjectURL(foto); $("#pr-img").replaceChildren(im); } };
  $("#pr-fala").onclick = (e) => { if (!f.reportValidity()) return; ocupa(e.currentTarget, "Escrevendo…", async () => { await guarda(); const r = await post(`/api/produtos/${id}/fala`); f.elements.fala.value = r.fala; toast(`Escrita por ${fmtBrl(r.brl)}`); }).catch((x) => toast(x.message, true)); };
  f.onsubmit = (e) => { e.preventDefault(); ocupa($("#pr-ok"), "Salvando…", async () => { await guarda(); closeModal(); toast("Produto salvo"); }).catch((x) => toast(x.message, true)); };
};
ACTIONS["produto-apaga"] = (d) => confirmBox("Apagar este produto?", "Ele sai da página de links e dos próximos vídeos.", "Apagar", async () => { await api(`/api/produtos/${d.id}`, { method: "DELETE" }); await state.poeProdutos?.(); toast("Apagado"); });
/* um vídeo inteiro sobre o produto: abre o pedido para a IA já preenchido, ou uma cena pronta sem IA */
ACTIONS["produto-video"] = async (d) => {
  const p = state.produtos.find((x) => x.id === Number(d.id)), semIa = async () => {
    const e = await post("/api/episodios", { visual: pref("look", "papel"), tema: "ferramentas", titulo: p.nome, produto_id: p.id, roteiro: { titulo: p.nome, tema: "ferramentas", legenda: p.descricao.slice(0, 200) || p.nome, hashtags: "#codigodafe #fe #tecnologia", musica: "codigo", cenas: [
      { fundo: "quarto_dev", etiqueta: "", texto: "[=david@50x1.5.digita; som tecla .4] Eu passo o dia no *computador*. [david.pensa; titulo:E A *FÉ*?] E a minha fé, fica pra quando sobra tempo?" },
      { fundo: "estudio", etiqueta: "", texto: `[=david@27x1.15.mostra; produto:@] ${p.fala || `Foi por isso que eu criei o ${p.nome}.`}` },
      { fundo: "estudio", etiqueta: "", texto: "[=david@50x1.4.aponta; siga:@] O link está na bio. E segue o canal, que amanhã tem mais." }] } });
    closeModal(); vai(`/criar?id=${e.id}`);
  };
  modal(`Vídeo sobre ${esc(p.nome)}`, `<p class="muted">Por onde começar?</p><div class="options"><button type="button" class="option" id="pv-ia" ${temChave() ? "" : "disabled"}>${ic("sparkle")}<span><b>A IA escreve</b><span class="d">${temChave() ? "Um roteiro completo que leva ao produto. Cerca de R$ 0,01." : "Precisa da chave do OpenRouter."}</span></span></button><button type="button" class="option" id="pv-eu">${ic("edit")}<span><b>Modelo pronto</b><span class="d">Três cenas para você ajustar. Sem custo.</span></span></button></div>`);
  $("#pv-eu").onclick = () => semIa().catch((e) => toast(e.message, true));
  $("#pv-ia").onclick = (ev) => ocupa(ev.currentTarget, "Escrevendo… leva uns 20 s", async () => { const assunto = `Um problema real de quem é cristão e vive no digital, que o produto "${p.nome}" ajuda a resolver. ${p.descricao}`.slice(0, 1900), r = await post("/api/roteiros/escrever", { tema: "ferramentas", assunto, produto_id: p.id, tamanho: "curto" }), e = await post("/api/episodios", { visual: pref("look", "papel"), tema: "ferramentas", titulo: r.roteiro.titulo, roteiro: r.roteiro, produto_id: p.id }); closeModal(); toast(`Roteiro escrito por ${fmtBrl(r.brl)}`); vai(`/criar?id=${e.id}`); }).catch((e) => toast(e.message, true));
};
