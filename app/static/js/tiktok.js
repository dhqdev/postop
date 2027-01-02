/* TikTok: por onde o vídeo sai, a conexão da conta e o passo a passo. */
"use strict";

const CAMINHOS = [
  ["auto", "sparkle", "Automático", "Usa o melhor caminho que você já conectou: o Upload-Post, se ele estiver ligado; senão, os rascunhos do app.", "Recomendado"],
  ["rascunho", "phone", "Rascunhos do app", "Chega como notificação no seu celular. Você toca, confere e publica em público.", "Grátis, 1 toque"],
  ["direto", "send", "Direto pela API", "Posta sozinho. Mas o TikTok só deixa sair como privado até aprovar o seu app.", "Grátis, só privado"],
  ["upload_post", "rocket", "Upload-Post", "Posta sozinho e em público, por um serviço de terceiros que você contrata e conecta.", "≈ US$ 16 a 24/mês"],
  ["nao", "download", "Não postar", "Só guarda aqui. Você baixa e sobe na mão.", "Grátis"],
];
routes["/tiktok"] = async (q, vale) => {
  const [s, c] = await Promise.all([loadSettings(), dadosCanal(true)]); if (!vale()) return;
  if (q.get("ok")) toast("Conta do TikTok conectada"); if (q.get("erro")) toast("TikTok: " + q.get("erro"), true); if (q.get("ok") || q.get("erro")) history.replaceState(null, "", "#/tiktok");
  const t = s.tiktok, escolha = c.publisher_escolha, real = c.publisher, up = Boolean(setting("upload_post_key")?.is_set && valor("upload_post_user"));
  $("#view").innerHTML = pageHead("phone", "TikTok", "Todo vídeo pode sair sozinho. Escolha por onde e conecte a sua conta.") +
    `<section class="card chave ${c.auto_post && !c.falta_para_postar && real !== "nao" ? "ligada" : ""}"><div class="grow"><h2>${c.auto_post ? "Todo vídeo vai sozinho" : "Você posta cada vídeo"}</h2><p>${esc(comoSai(c))}</p></div><label class="switch gg"><input type="checkbox" id="tk-auto" ${c.auto_post ? "checked" : ""} aria-label="Mandar todo vídeo sozinho para o TikTok"><span></span></label></section>
    ${avisoParados(c.parados || 0)}
    <section class="card"><h2>Por onde postar</h2>${optionCards("publisher", CAMINHOS.map(([k, i, n, d, p]) => [k, i, n, d, `<span class="tag ${k === "upload_post" ? "paid" : "free"}">${p}</span>`]), escolha, "Como postar", "uma")}
      ${c.falta_para_postar ? `<div class="callout">${ic("alert")}<div>${esc(c.falta_para_postar.replace("na aba TikTok", "aqui embaixo"))}</div></div>` : escolha === "nao" ? "" : `<div class="callout ok">${ic("check")}<div>Tudo pronto${escolha === "auto" ? `: hoje sai por <b>${esc(DESTINO[real])}</b>` : " para postar por este caminho"}.</div></div>`}
      ${escolha === "direto" ? `<label style="margin-top:14px">Privacidade dos posts automáticos<select id="tk-priv">${Object.entries(PRIVACY).map(([k, n]) => `<option value="${k}" ${k === valor("tiktok_default_privacy") ? "selected" : ""}>${n}</option>`).join("")}</select><span class="help">Antes da aprovação do TikTok, só “Só eu” funciona, e a sua conta precisa estar privada na hora do post.</span></label>` : ""}</section>
    ${["auto", "upload_post"].includes(escolha) ? `<section class="card"><h2>Upload-Post: o único jeito de sair em público sem tocar em nada</h2><p class="small muted">É uma empresa separada, paga, que publica com um app já aprovado pelo TikTok. Você cria a conta lá, conecta o seu TikTok e cola a chave aqui. Pense bem: ela passa a ter permissão para postar na sua conta. O TikTok não entra no plano grátis dela.</p>
      <form id="f-up"><div class="row"><label>Chave (API key) ${up ? `<span class="tag free">salva</span>` : ""}<input type="password" name="upload_post_key" autocomplete="off" placeholder="${setting("upload_post_key")?.is_set ? esc(setting("upload_post_key").hint) + " (vazio mantém)" : "cole aqui"}"></label><label>Nome do perfil<input name="upload_post_user" value="${esc(valor("upload_post_user"))}" placeholder="o perfil que você criou lá"></label></div><div class="row"><button class="btn primary">Salvar</button><a class="btn ghost" href="https://www.upload-post.com/" target="_blank" rel="noopener">${ic("external", "sm")} Abrir o site</a></div></form></section>` : ""}
    <section class="card"><h2>Conta pela API oficial do TikTok</h2>${t.connected ? `<div class="callout ok">${ic("check")}<div>Conectada ${t.display_name ? `como <b>${esc(t.display_name)}</b>` : ""}${t.username ? ` (@${esc(t.username)})` : ""}</div></div>${["video.publish", "video.upload"].filter((x) => !(t.scope || "").split(",").includes(x)).map((x) => `<div class="callout">${ic("alert")}<div>Falta a permissão <b>${x}</b>. Adicione no TikTok Developers e reconecte.</div></div>`).join("")}<div class="row"><a class="btn" href="/api/tiktok/connect">${ic("retry", "sm")} Reconectar</a><button type="button" class="btn danger" id="tk-sai">Desconectar</button></div>`
      : `<p class="muted">${t.configured ? "Chaves salvas. Falta autorizar a conta:" : "Siga o passo a passo abaixo. Leva uns 15 minutos, uma vez só."}</p>${t.configured ? `<a class="btn primary" href="/api/tiktok/connect">${ic("link", "sm")} Conectar conta do TikTok</a>` : ""}`}
      <form id="f-tk" style="margin-top:18px"><div class="row"><label>Client key<input name="tiktok_client_key" value="${esc(valor("tiktok_client_key"))}" autocomplete="off"></label><label>Client secret ${setting("tiktok_client_secret")?.is_set ? `<span class="tag free">salvo</span>` : ""}<input type="password" name="tiktok_client_secret" autocomplete="off" placeholder="${setting("tiktok_client_secret")?.is_set ? "vazio mantém" : "cole aqui"}"></label></div><button class="btn">Salvar chaves</button></form></section>
    ${guiaTikTok(t)}`;
  const guarda = async (values, msg) => { state.settings = await api("/api/settings", { method: "PUT", body: { values } }); toast(msg); route(); };
  $$('[name="publisher"]').forEach((r) => r.addEventListener("change", () => guarda({ publisher: r.value }, "Salvo").catch((x) => toast(x.message, true))));
  $("#tk-auto").onchange = (e) => guarda({ auto_post: e.target.checked ? "sim" : "nao" }, e.target.checked ? "Os próximos vídeos vão sozinhos" : "Agora você decide vídeo por vídeo").catch((x) => toast(x.message, true));
  $("#tk-priv")?.addEventListener("change", (e) => guarda({ tiktok_default_privacy: e.target.value }, "Salvo").catch((x) => toast(x.message, true)));
  for (const f of ["#f-up", "#f-tk"]) $(f)?.addEventListener("submit", (e) => { e.preventDefault(); guarda(Object.fromEntries([...new FormData(e.target)].filter(([k, v]) => v || k !== "upload_post_key" && k !== "tiktok_client_secret")), "Chaves salvas").catch((x) => toast(x.message, true)); });
  $("#tk-sai")?.addEventListener("click", () => confirmBox("Desconectar a conta?", "O painel para de postar até você conectar de novo.", "Desconectar", async () => { await post("/api/tiktok/disconnect"); route(); }));
};
/* em uma frase, o que acontece com um vídeo quando a gravação termina */
function comoSai(c) {
  if (c.publisher === "nao") return "O caminho está em “Não postar”: os vídeos ficam guardados aqui.";
  if (!c.auto_post) return "Os vídeos ficam em Vídeos até você tocar em Postar. O piloto continua postando nos horários dele.";
  if (c.falta_para_postar) return "Falta conectar uma conta. Até lá, os vídeos ficam guardados aqui.";
  return { upload_post: "Gravou, postou: sai em público pelo Upload-Post, sem você tocar em nada.", direto: "Gravou, postou: sai direto pela API. Até o TikTok aprovar o seu app, só você vê o post.", rascunho: "Gravou, mandou: chega como notificação no app do TikTok do seu celular. Você toca e publica." }[c.publisher] || "";
}
function guiaTikTok(t) {
  const base = state.me.public_url, cp = (x) => `<div class="copy"><code>${esc(x)}</code><button type="button" class="btn small" data-act="copy" data-copy="${esc(x)}">${ic("copy", "sm")} Copiar</button></div>`;
  return `<details class="card guia" ${t.connected ? "" : "open"}><summary><h2>${ic("book", "sm")} Passo a passo da API oficial</h2></summary><ol class="steps">
      <li><b class="st">Crie a conta de desenvolvedor</b>Entre em <a href="https://developers.tiktok.com/" target="_blank" rel="noopener">developers.tiktok.com</a> com o TikTok que vai postar.</li>
      <li><b class="st">Crie o app</b>Em <i>Manage apps</i>, toque em <i>Connect an app</i>. Dê um nome (PostOp, por exemplo), ícone, categoria e descrição.</li>
      <li><b class="st">Preencha os endereços</b><div class="small muted">Site</div>${cp(base)}<div class="small muted">Termos de uso</div>${cp(base + "/termos")}<div class="small muted">Política de privacidade</div>${cp(base + "/privacidade")}Em <i>Platforms</i>, marque <b>Web</b>.</li>
      <li><b class="st">Adicione os produtos</b><b>Login Kit</b> e <b>Content Posting API</b>. Para postar direto, ligue também <b>Direct Post</b>.</li>
      <li><b class="st">Cole o Redirect URI</b>Em <i>Login Kit</i>, <i>Web</i>, exatamente assim:${cp(t.redirect_uri)}</li>
      <li><b class="st">Escolha as permissões</b><code>user.info.basic</code> <code>video.upload</code> <code>video.publish</code></li>
      <li><b class="st">Use o Sandbox</b>No topo da página do app, crie um <b>Sandbox</b> e coloque a sua conta em <i>Target users</i>. É o que permite testar sem esperar aprovação.</li>
      <li><b class="st">Copie as chaves</b><b>Client key</b> e <b>Client secret</b> do Sandbox, cole no formulário acima e salve.</li>
      <li><b class="st">Conecte</b>Toque em <b>Conectar conta do TikTok</b> e autorize.</li></ol></details>
    <details class="card guia"><summary><h2>${ic("info", "sm")} O que o TikTok permite</h2></summary><ul class="limites">
      <li><b>Público sem tocar em nada:</b> só para apps auditados. A regra do TikTok diz que não aceita ferramenta feita para postar na conta do próprio dono, então conte com a recusa. Para isso existem os rascunhos e o Upload-Post.</li>
      <li><b>Rascunhos:</b> no máximo 5 esperando em 24 horas. Publique ou descarte no app para liberar.</li>
      <li><b>Direto:</b> cerca de 15 posts por dia por conta.</li>
      <li><b>Produto seu no vídeo:</b> precisa do aviso de conteúdo promocional. O painel marca sozinho.</li>
      <li><b>IA:</b> o selo “gerado por IA” vai ligado quando a voz é sintética ou a cena é de IA. Com a sua voz e os visuais por código, você decide.</li></ul></details>
    <details class="card guia"><summary><h2>${ic("alert", "sm")} Se der erro</h2></summary><dl class="erros">${[["redirect_uri mismatch", "O endereço no TikTok precisa ser idêntico ao de cima, com https e sem barra no fim."], ["scope_not_authorized", "Faltou uma permissão. Adicione no app e reconecte a conta."], ["unaudited_client_can_only_post_to_private_accounts", "Você tentou postar direto sem o app aprovado. Use os rascunhos, ou deixe a conta privada."], ["spam_risk_too_many_pending_share", "Já tem 5 vídeos esperando nos rascunhos do app."], ["spam_risk_too_many_posts", "Passou do limite diário de posts da conta."], ["O vídeo não aparece", "O TikTok leva alguns minutos para processar. O status muda sozinho aqui."]].map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join("")}</dl></details>`;
}
