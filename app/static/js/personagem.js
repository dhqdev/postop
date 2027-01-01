/* Seu personagem: o apresentador de todos os vídeos. */
"use strict";

const CABELOS = [["topete", "Topete"], ["curto", "Curto"], ["cachos", "Cachos"], ["medio", "Médio"], ["longo", "Longo"], ["calvo", "Entradas"], ["careca", "Careca"]];
const COR_CABELO = [["#4A2E1E", "castanho escuro"], ["#1E1713", "preto"], ["#6B4226", "castanho"], ["#8C5A2B", "castanho claro"], ["#B8860B", "loiro"], ["#8A8A8E", "grisalho"], ["#E8E6E1", "branco"]].map(([c, n]) => [c, c, n]);
const BARBAS = [["completo", "Cheia curta"], ["curta", "Curta"], ["media", "Média"], ["longa", "Longa"], ["cavanhaque", "Cavanhaque"], ["", "Sem barba"]];
const PELES = [["1", "#F9D9C2", "muito clara"], ["2", "#F1C3A0", "clara"], ["3", "#D9A074", "média"], ["4", "#A9714B", "morena"], ["5", "#6E4630", "negra"]];
const COR_ROUPA = [["#8E9AAC", "cinza azulado"], ["#2F3550", "azul noite"], ["#2B2A33", "grafite"], ["#1F4E79", "azul marinho"], ["#4F6DA0", "azul"], ["#3F7D5A", "verde"], ["#8C3B3B", "vinho"], ["#C79A3B", "mostarda"], ["#E9E4DA", "creme"]].map(([c, n]) => [c, c, n]);
/* corpo, rosto e nariz do boneco de papel; "david" é o que foi desenhado a partir da foto */
const CORPOS = [["david", "O da foto"], ["comum", "Comum"], ["alto", "Alto"], ["atleta", "Atleta"], ["forte", "Forte"], ["magrelo", "Magro"], ["varapau", "Varapau"], ["baixinho", "Baixinho"], ["fofo", "Fofo"], ["barril", "Barril"], ["cabecudo", "Cabeçudo"], ["bolinha", "Redondinho"]];
const ROSTOS = [["david", "O da foto"], ["oval", "Oval"], ["retangular", "Retangular"], ["quadrado", "Quadrado"], ["longo", "Comprido"], ["triangular", "Triangular"], ["coracao", "Coração"], ["largo", "Largo"], ["queixudo", "Queixudo"]];
const NARIZES = [["gota", "O da foto"], ["botao", "Botão"], ["batata", "Batata"], ["comprido", "Comprido"], ["pontudo", "Pontudo"], ["adunco", "Curvado"], ["arrebitado", "Arrebitado"], ["largo", "Largo"]];
const POSES_VE = [["acena", "Acena"], ["explica", "Explica"], ["aponta", "Aponta"], ["pensa", "Pensa"], ["joinha", "Joinha"], ["ora", "Ora"]];
function leReceita(r) { // texto -> campos
  const q = r.split(/\s+/), [cor, corte] = (q[1] || "castanho/topete").split("/"), v = Object.fromEntries(q.slice(2).map((x) => { const [k, ...z] = x.split(":"); return [k, z]; }));
  return { pele: q[0].slice(1), cor, corte, barba: v.barba?.[0] || "", grossa: v.sob?.[0] === "grossa", oculos: v.cabeca?.find((x) => ["oculos", "escuros"].includes(x)) || "", corpo: v.corpo?.[0] || "david", rosto: v.rosto?.[0] || "david", nariz: v.nariz?.[0] || "gota", resto: q.slice(2).filter((x) => !/^(barba|corbarba|sob|cabeca|corpo|rosto|nariz):/.test(x)) };
}
const fazReceita = (p) => [`h${p.pele}`, `${p.cor}/${p.corte}`, p.barba && `barba:${p.barba}`, p.grossa && "sob:grossa", ...p.resto, p.oculos && `cabeca:${p.oculos}`, `corpo:${p.corpo}`, `rosto:${p.rosto}`, `nariz:${p.nariz}`].filter(Boolean).join(" ");
const corDaRoupa = (p) => p.resto.find((x) => x.startsWith("roupa:"))?.split(":")[1] || "#8E9AAC";
/* bolinhas de cor: [valor, cor em CSS, nome para leitor de tela] */
const pastilhas = (name, cores, atual, rotulo) => `<div class="cores" role="radiogroup" aria-label="${rotulo}">${cores.map(([v, cor, nome]) => `<label class="cor" style="--c:${cor}" title="${nome}"><input type="radio" name="${name}" value="${v}" aria-label="${nome}" ${v === atual ? "checked" : ""}><span></span></label>`).join("")}</div>`;

routes["/personagem"] = async (_, vale) => {
  const c = await dadosCanal(); await Motor.abre(); if (!vale()) return;
  const salvo = c.personagem || {}; let p = leReceita(salvo.receita || RECEITA_PADRAO), roupa = salvo.roupa3d || "terno", look = pref("pgLook", "papel"), pose = "acena", mexeu = false;
  $("#view").innerHTML = pageHead("user", "Seu personagem", "É você quem apresenta todos os vídeos, em qualquer visual.") +
    `<div class="editor pg"><section class="ed-previa"><div class="chips centro">${radioChips("pglook", [["papel", "Papel"], ["cinema", "Cinema"], ["3d", "3D"]], look, "Visual")}</div><div id="pg-palco"></div><div class="chips centro">${radioChips("pgpose", POSES_VE, pose, "Pose")}</div></section>
      <section class="ed-corpo" id="pg-op"></section></div><div class="actionbar pg-barra"><div class="sum" id="pg-aviso"></div><button type="button" class="btn ghost" id="pg-volta">Voltar ao original</button><button type="button" class="btn primary lg" id="pg-salva">${ic("check", "sm")} Salvar</button></div>`;
  const palco = caixaPalco($("#pg-palco"));
  const ve = () => { const r = { receita: fazReceita(p), roupa3d: roupa }; Motor.veste(r); return palco.poe([{ fundo: "estudio", etiqueta: "", roteiro: `[=david@50x1.75.${pose}] Um dois três quatro cinco seis sete oito nove dez.` }], { look, legendas: false, quieto: true, repete: true, volSons: 0, traje: r.receita + roupa }).then(() => { if (!palco.on) return palco.toca(); }).catch((e) => toast(e.message, true)); };
  const pinta = () => {
    $("#pg-op").innerHTML = `<div class="card"><h2>Roupa</h2>${optionCards("roupa", [["terno", "user", "Terno", "O da sua foto"], ["moletom", "user", "Moletom", "Dev em casa"], ["camiseta", "user", "Camiseta", "Bem casual"]], roupa, "Roupa", "tres")}<p class="help">Vale para os três visuais. Dá para trocar em cada vídeo também.</p></div>
      <div class="card"><h2>Forma <span class="tag">só no Papel</span></h2><div class="field-label">Corpo</div>${radioChips("corpo", CORPOS, p.corpo, "Corpo")}<div class="field-label">Rosto</div>${radioChips("rosto", ROSTOS, p.rosto, "Formato do rosto")}<div class="field-label">Nariz</div>${radioChips("nariz", NARIZES, p.nariz, "Nariz")}</div>
      <div class="card"><h2>Cabelo e cores <span class="tag">só no Papel</span></h2><div class="field-label">Cabelo</div>${radioChips("corte", CABELOS, p.corte, "Corte")}<div class="field-label">Cor do cabelo e da barba</div>${pastilhas("corcab", COR_CABELO, p.cor, "Cor do cabelo")}
        <div class="field-label">Barba</div>${radioChips("barba", BARBAS, p.barba, "Barba")}<div class="field-label">Óculos</div>${radioChips("oculos", [["", "Sem"], ["oculos", "De grau"], ["escuros", "Escuros"]], p.oculos, "Óculos")}
        <div class="field-label">Pele</div>${pastilhas("pele", PELES, p.pele, "Tom de pele")}<div class="field-label">Cor da roupa</div>${pastilhas("corroupa", COR_ROUPA, corDaRoupa(p), "Cor da roupa")}${toggle("grossa", "Sobrancelha marcada", "", p.grossa)}</div>
      <div class="card"><h2>${ic("info", "sm")} De onde ele veio</h2><p class="small muted">O desenho usa a foto e o boneco 3D que já estavam no seu site pessoal. É uma versão em desenho animado, não uma cópia realista. No Cinema e no 3D o corpo e o rosto são fixos: mudar pede modelar o boneco de novo, com fotos de frente e de lado.</p></div>`;
  };
  const avisa = () => { $("#pg-aviso").innerHTML = mexeu ? "Mudanças ainda não salvas" : look !== "papel" ? "No Cinema e no 3D mudam só a roupa e a pose" : "Aparece assim nos próximos vídeos"; };
  pinta(); avisa(); ve(); state.sai = () => { palco.acabaTudo(); Motor.veste(state.canal?.personagem); };
  $(".editor.pg").onchange = (e) => {
    const n = e.target.name, v = e.target.type === "checkbox" ? e.target.checked : e.target.value; if (!n) return;
    if (n === "pglook") { look = v; savePref("pgLook", v); } else if (n === "pgpose") pose = v; else {
      mexeu = true; if (n === "roupa") { roupa = v; p.resto = ROUPA_PAPEL[v].split(" "); pinta(); $(`[name="roupa"][value="${v}"]`)?.focus(); } else if (n === "corroupa") p.resto = p.resto.map((x) => x.startsWith("roupa:") ? ["roupa", v, ...x.split(":").slice(2)].join(":") : x); else if (n === "corcab") p.cor = v; else p[n] = v;
    } avisa(); ve();
  };
  $("#pg-volta").onclick = () => { p = leReceita(RECEITA_PADRAO); roupa = "terno"; mexeu = true; pinta(); avisa(); ve(); };
  $("#pg-salva").onclick = (e) => ocupa(e.currentTarget, "Salvando…", async () => { state.canal.personagem = await api("/api/personagem", { method: "PUT", body: { receita: fazReceita(p), roupa3d: roupa } }); mexeu = false; avisa(); toast("Personagem salvo"); }).catch((x) => toast(x.message, true));
};
