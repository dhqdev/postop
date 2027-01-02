/* PostOp: base do painel (ajudas, ícones, casca e rotas). JS puro, sem build. */
"use strict";

const VERSAO = document.documentElement.dataset.v || "0";
const $ = (sel, el = document) => el.querySelector(sel);
const $$ = (sel, el = document) => [...el.querySelectorAll(sel)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const state = { me: null, settings: null, canal: null, saldo: null, timer: null, queueTimer: null, videos: [], sai: null };

/* ------------------------------------------------------------ ícones (traço 1.75, 24x24) */
const ICONS = {
  home: '<path d="M3.5 10.5 12 3.5l8.5 7"/><path d="M5.5 9v11.5h13V9"/><path d="M10 20.5v-6h4v6"/>',
  film: '<rect x="3.5" y="3.5" width="17" height="17" rx="3.5"/><path d="M10 8.75v6.5l5.5-3.25z"/>',
  pulse: '<path d="M3 12h3.5l2.5-6.5 4.5 13 2.75-6.5H21"/>',
  sliders: '<path d="M4 7h9M17 7h3M4 12h3M11 12h9M4 17h11M19 17h1"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="17" r="2"/>',
  book: '<path d="M5 5.5A2 2 0 0 1 7 3.5h12v13.5H7a2 2 0 0 0-2 2z"/><path d="M5 19a1.5 1.5 0 0 0 1.5 1.5H19"/>',
  send: '<path d="M20.5 3.5 10 14"/><path d="M20.5 3.5 14 20.5l-4-6.5-6.5-4z"/>',
  logout: '<path d="M9.5 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h3.5"/><path d="M15.5 16.5 20 12l-4.5-4.5"/><path d="M20 12H9.5"/>',
  edit: '<path d="M4 20h4.5L19.25 9.25a2.1 2.1 0 0 0-3-3L5.5 17v3"/><path d="M14.5 8l2.5 2.5"/>',
  download: '<path d="M12 4v11"/><path d="M7.5 11 12 15.5l4.5-4.5"/><path d="M5 20h14"/>',
  trash: '<path d="M4.5 7h15"/><path d="M9.5 7V4.5h5V7"/><path d="M6.5 7l.9 12.5a1 1 0 0 0 1 .9h7.2a1 1 0 0 0 1-.9L17.5 7"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  x: '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
  check: '<path d="M5 12.5 9.5 17 19 7.5"/>',
  retry: '<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3"/><path d="M19.5 4.5v4h-4"/>',
  eye: '<path d="M2.75 12S6.25 5.5 12 5.5 21.25 12 21.25 12 17.75 18.5 12 18.5 2.75 12 2.75 12z"/><circle cx="12" cy="12" r="2.75"/>',
  link: '<path d="M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1"/>',
  sparkle: '<path d="M12 3.5l1.7 4.8 4.8 1.7-4.8 1.7L12 16.5l-1.7-4.8L5.5 10l4.8-1.7z"/><path d="M18.5 15.5l.6 1.4 1.4.6-1.4.6-.6 1.4-.6-1.4-1.4-.6 1.4-.6z"/>',
  music: '<path d="M9 18V5.5l11-2V16"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
  clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
  copy: '<rect x="8.5" y="8.5" width="11.5" height="11.5" rx="2.5"/><path d="M15.5 8.5V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v7.5a2 2 0 0 0 2 2h2.5"/>',
  chevron: '<path d="M6 9l6 6 6-6"/>',
  arrow: '<path d="M5 12h14"/><path d="M13 6l6 6-6 6"/>',
  coin: '<circle cx="12" cy="12" r="8.5"/><path d="M14.5 9.5c-.4-.9-1.3-1.5-2.5-1.5-1.4 0-2.5.8-2.5 2s1 1.6 2.5 2 2.5.8 2.5 2-1.1 2-2.5 2c-1.2 0-2.1-.6-2.5-1.5"/><path d="M12 6.5V8M12 16v1.5"/>',
  user: '<circle cx="12" cy="8.5" r="3.75"/><path d="M4.5 20.5c1.3-3.6 4.2-5.5 7.5-5.5s6.2 1.9 7.5 5.5"/>',
  globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17"/><path d="M12 3.5c2.3 2.4 3.5 5.2 3.5 8.5s-1.2 6.1-3.5 8.5c-2.3-2.4-3.5-5.2-3.5-8.5S9.7 5.9 12 3.5z"/>',
  key: '<circle cx="8" cy="15.5" r="3.75"/><path d="M10.7 12.8 19.5 4M16.5 7l2.5 2.5M14 9.5l2 2"/>',
  alert: '<path d="M10.3 4.3 2.9 17.5A2 2 0 0 0 4.6 20.5h14.8a2 2 0 0 0 1.7-3L13.7 4.3a2 2 0 0 0-3.4 0z"/><path d="M12 9.5v4M12 17h.01"/>',
  info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8h.01"/>',
  chip: '<rect x="6" y="6" width="12" height="12" rx="2.5"/><path d="M9.5 2.5V6M14.5 2.5V6M9.5 18v3.5M14.5 18v3.5M2.5 9.5H6M2.5 14.5H6M18 9.5h3.5M18 14.5h3.5"/>',
  phone: '<rect x="6.5" y="2.5" width="11" height="19" rx="2.75"/><path d="M11 18.25h2"/>',
  palette: '<path d="M12 3.5a8.5 8.5 0 1 0 0 17c1.1 0 1.75-.75 1.75-1.65 0-.45-.17-.85-.47-1.15a1.62 1.62 0 0 1 1.17-2.75h1.9A4.15 4.15 0 0 0 20.5 10.8C20.5 6.7 16.7 3.5 12 3.5z"/><circle cx="7.75" cy="11.5" r="1.1"/><circle cx="10.25" cy="7.6" r="1.1"/><circle cx="14.75" cy="7.6" r="1.1"/>',
  wand: '<path d="M4 20 14.5 9.5"/><path d="M13 8l3 3"/><path d="M17 3.5v2M20.5 7h-2M19.5 4.5 18 6M8 3.5v2M10 4.5H6"/>',
  image: '<rect x="3.5" y="3.5" width="17" height="17" rx="3"/><circle cx="9" cy="9" r="1.75"/><path d="M20.5 15.5 16 11l-9 9.5"/>',
  layers: '<path d="M12 3.5 21 8l-9 4.5L3 8z"/><path d="M3 12.5l9 4.5 9-4.5"/><path d="M3 16.5l9 4.5 9-4.5"/>',
  external: '<path d="M14 4h6v6"/><path d="M20 4 11 13"/><path d="M18 14v4.5a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 4 18.5v-11A1.5 1.5 0 0 1 5.5 6H10"/>',
  bulb: '<path d="M9.5 18h5M10.5 21h3"/><path d="M12 3a6 6 0 0 0-3.7 10.7c.7.6 1.2 1.4 1.2 2.3v.5h5V16c0-.9.5-1.7 1.2-2.3A6 6 0 0 0 12 3z"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
  star: '<path d="M12 3.75l2.5 5.1 5.6.8-4.05 3.95.95 5.6L12 16.55 6.99 19.2l.96-5.6L3.9 9.65l5.6-.8z"/>',
  /* canal */
  calendar: '<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 2.75v4M16 2.75v4"/>',
  rocket: '<path d="M12 15.5 8.5 12c1-4.5 4-8 11-8.5-.5 7-4 10-7.5 12z"/><path d="M8.5 12H4.75L7 8.5h3M12 15.5v3.75L15.5 17v-3M5 15.5c-1 1-1.25 3-1.25 4.75 1.75 0 3.75-.25 4.75-1.25"/><circle cx="14.75" cy="8.75" r="1.25"/>',
  bag: '<path d="M5.5 8h13l1 12.5h-15z"/><path d="M8.75 10.5V7a3.25 3.25 0 0 1 6.5 0v3.5"/>',
  shapes: '<rect x="3.5" y="13" width="7.5" height="7.5" rx="1.75"/><circle cx="17" cy="16.75" r="3.75"/><path d="M12 3.5l4.25 7h-8.5z"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
  dots: '<circle cx="5.5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="18.5" cy="12" r="1"/>',
  play: '<path d="M7.5 4.75v14.5L19.5 12z" fill="currentColor"/>',
  pause: '<path d="M8 5v14M16 5v14" stroke-width="3.5"/>',
  mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3M8.5 21h7"/>',
  stop: '<rect x="6.5" y="6.5" width="11" height="11" rx="2" fill="currentColor"/>',
  volume: '<path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.75 7.75 0 0 1 0 11"/>',
  mute: '<path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path d="M16 9.5l5 5M21 9.5l-5 5"/>',
  up: '<path d="M12 19V5.5"/><path d="M6 11l6-6 6 6"/>',
  down: '<path d="M12 5v13.5"/><path d="M6 13l6 6 6-6"/>',
  expand: '<path d="M9 4H4v5M15 4h5v5M9 20H4v-5M15 20h5v-5"/>',
  text: '<path d="M5 6.5V4.5h14v2M12 4.5v15M9 19.5h6"/>',
  card: '<rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="M7 10h6M7 14h9.5"/>',
  gauge: '<path d="M4.2 17.5a8.5 8.5 0 1 1 15.6 0"/><path d="M12 14l4-4.5"/><circle cx="12" cy="14.5" r="1.25"/>',
  code: '<path d="M8.5 7 3.5 12l5 5M15.5 7l5 5-5 5M13.5 4.5l-3 15"/>',
  sprout: '<path d="M12 20.5v-9"/><path d="M12 12C12 8 9 5.5 4 5.5c0 4.5 3 6.5 8 6.5z"/><path d="M12 14.5c0-3 2.5-5 7.5-5 0 3.75-3 5-7.5 5z"/>',
  bot: '<rect x="4.5" y="8" width="15" height="11" rx="3.5"/><path d="M12 8V4.5M9 13v1M15 13v1M2.5 12.5v3M21.5 12.5v3"/><circle cx="12" cy="3.5" r="1"/>',
  shield: '<path d="M12 3l7.5 2.75V11c0 4.75-3 8-7.5 10-4.5-2-7.5-5.25-7.5-10V5.75z"/><path d="M12 8v7M9 10.75h6"/>',
  briefcase: '<rect x="3.5" y="7.5" width="17" height="12" rx="2.5"/><path d="M9 7.5V5.75A1.25 1.25 0 0 1 10.25 4.5h3.5A1.25 1.25 0 0 1 15 5.75V7.5M3.5 12.5h17"/>',
  lock: '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V7.75a4 4 0 0 1 8 0v2.75M12 14.5v2.25"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.75v2M12 19.25v2M2.75 12h2M19.25 12h2M5.5 5.5l1.4 1.4M17.1 17.1l1.4 1.4M18.5 5.5l-1.4 1.4M6.9 17.1l-1.4 1.4"/>',
  help: '<circle cx="12" cy="12" r="8.5"/><path d="M9.6 9.6a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1.1.9-1.1 1.6v.5"/><path d="M12 17h.01"/>',
  flame: '<path d="M12 21c-4 0-6.75-2.75-6.75-6.5 0-3 1.75-5 3.25-6.75.25 1.5 1 2.5 2 3C10.25 7.5 11.5 4.75 14 3c-.25 2.5 1 4 2.5 5.75s2.25 3.5 2.25 5.75C18.75 18.25 16 21 12 21z"/>',
  radar: '<path d="M20 12a8 8 0 1 1-8-8"/><path d="M16 12a4 4 0 1 1-4-4"/><path d="M12 12 19.5 4.5"/><circle cx="12" cy="12" r="1" fill="currentColor"/>',
  burst: '<path d="M12 2.75l2.1 4.4 4.65-1.9-1.4 4.75 4 2.25-4.4 1.9 1.3 4.85-4.5-1.75L12 21.5l-1.75-4.25-4.5 1.75 1.3-4.85-4.4-1.9 4-2.25-1.4-4.75 4.65 1.9z"/>',
  bolt: '<path d="M13 2.75 5 13.5h6l-1 7.75L18.5 10H12.5z"/>',
  vitral: '<path d="M6 20.5V10a6 6 0 0 1 12 0v10.5z"/><path d="M12 4v16.5M6 12.5h12"/>',
  stamp: '<path d="M9 13.5c0-2-1.5-3-1.5-5.5a4.5 4.5 0 0 1 9 0c0 2.5-1.5 3.5-1.5 5.5"/><rect x="4.5" y="13.5" width="15" height="4" rx="1.25"/><path d="M5.5 20.75h13"/>',
  news: '<path d="M3.75 4.75h13v13.5a2 2 0 0 0 2 2H5.75a2 2 0 0 1-2-2z"/><path d="M16.75 9h3.5v9.25a1.75 1.75 0 0 1-3.5 0M7 8.5h6.5M7 12h6.5M7 15.5h4"/>',
  chalk: '<rect x="3" y="4" width="18" height="12.5" rx="1.75"/><path d="M6.5 12.5l3-4 2.5 3 2-2 3.5 3M8 20.5l1.5-4M16 20.5l-1.5-4"/>',
  ruler: '<path d="M3.5 15.5 15.5 3.5l5 5-12 12z"/><path d="M7 12l1.75 1.75M10 9l2.5 2.5M13 6l1.75 1.75"/>',
  gamepad: '<path d="M7.5 7h9a5 5 0 0 1 4.9 4l.6 4.25a2.6 2.6 0 0 1-4.6 2L15.5 15h-7l-1.9 2.25a2.6 2.6 0 0 1-4.6-2L2.6 11a5 5 0 0 1 4.9-4z"/><path d="M8 9.5v3M6.5 11h3M15 11h.01M17.5 11h.01"/>',
  grid: '<rect x="3.5" y="3.5" width="7" height="7" rx="1.25"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.25"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.25"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.25"/>',
  drop: '<path d="M12 3.25c3.5 4 6 7 6 10.25a6 6 0 0 1-12 0c0-3.25 2.5-6.25 6-10.25z"/><path d="M9 14a3 3 0 0 0 2.5 2.75"/>',
  megaphone: '<path d="M4 9.75v4.5h3.5L18 19V5L7.5 9.75z"/><path d="M8 14.25l1.25 5.25h2.5l-1-4.25M20.75 10v4"/>',
  scissors: '<circle cx="6.5" cy="6.5" r="2.75"/><circle cx="6.5" cy="17.5" r="2.75"/><path d="M8.75 8.25 20 17M8.75 15.75 20 7"/>',
  wallet: '<path d="M4 8V7a2.5 2.5 0 0 1 2.5-2.5H17V8"/><rect x="4" y="8" width="16.5" height="12" rx="2.5"/><path d="M16 14h.01"/>',
  sheet: '<rect x="3.5" y="4" width="17" height="16" rx="2.5"/><path d="M3.5 9.5h17M3.5 14.75h17M9.5 9.5V20"/>',
  tool: '<path d="M14.5 6.5a4.25 4.25 0 0 1 5.5-1l-2.75 2.75 1.5 1.5L21.5 7a4.25 4.25 0 0 1-5.75 5.5L8 20.25a1.75 1.75 0 0 1-2.5-2.5z"/>',
};
const ic = (name, cls = "") => `<svg class="i ${cls}" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name] || ICONS.sparkle}</svg>`;

/* ------------------------------------------------------------ utilidades */
/* quando o servidor recusa um campo, a explicação sai em português */
const CAMPO = { titulo: "Título", nome: "Nome", descricao: "Descrição", preco: "Preço", url: "Link", chamada: "Botão", fala: "Fala", assunto: "Assunto", angulo: "Descrição", referencia: "Versículo", legenda: "Legenda", title: "Texto do post", receita: "Personagem", username: "Usuário", password: "Senha" };
const RECUSA = {
  missing: () => "falta preencher", string_too_short: (c) => c.min_length > 1 ? `escreva pelo menos ${c.min_length} letras` : "falta preencher", string_too_long: (c) => `no máximo ${c.max_length} letras`,
  greater_than_equal: (c) => `o mínimo é ${c.ge}`, less_than_equal: (c) => `o máximo é ${c.le}`, too_long: (c) => `no máximo ${c.max_length} itens`,
};
async function api(path, opts = {}) {
  const o = { headers: {}, credentials: "same-origin", ...opts };
  if (o.body && !(o.body instanceof FormData)) { o.headers["Content-Type"] = "application/json"; o.body = JSON.stringify(o.body); }
  const r = await fetch(path, o);
  if (r.status === 401 && path !== "/api/login") { showLogin(); throw new Error("Sessão expirada"); }
  const data = r.headers.get("content-type")?.includes("json") ? await r.json() : await r.text();
  if (!r.ok) {
    let msg = data?.detail ?? data;
    if (Array.isArray(msg)) msg = msg.map((e) => { const c = (e.loc || []).at(-1); return `${CAMPO[c] || c}: ${RECUSA[e.type]?.(e.ctx || {}) || "valor não aceito"}`; }).join("; ");
    throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
  }
  return data;
}
const post = (path, body) => api(path, { method: "POST", body });

function toast(msg, err = false) {
  const t = $("#toast");
  t.innerHTML = `${ic(err ? "alert" : "check")}<span>${esc(msg)}</span>`;
  t.className = "toast" + (err ? " err" : "");
  clearTimeout(t._h); t._h = setTimeout(() => t.classList.add("hidden"), err ? 8000 : 3500);
}

let voltaFoco = null;
function modal(title, body, foot = "", cls = "") {
  if ($("#modal").classList.contains("hidden")) voltaFoco = document.activeElement;
  $("#modal-box").className = "modal-box " + cls;
  $("#modal-box").innerHTML = `<div class="modal-head"><h2 id="modal-t">${title}</h2>
    <button type="button" class="icon-btn" data-act="close" title="Fechar" aria-label="Fechar">${ic("x")}</button></div>
    ${body}${foot ? `<div class="modal-foot">${foot}</div>` : ""}`;
  $("#modal").classList.remove("hidden");
  const alvo = $("#modal-box [autofocus]") || $("#modal-box .modal-head button");
  alvo?.focus({ preventScroll: true });
}
function closeModal() {
  if ($("#modal").classList.contains("hidden")) return;
  $("#modal").classList.add("hidden"); $("#modal-box").innerHTML = "";
  voltaFoco?.focus?.({ preventScroll: true }); voltaFoco = null;
}
$("#modal").addEventListener("mousedown", (e) => { if (e.target.id === "modal") closeModal(); });
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeModal();
  if (e.key !== "Tab" || $("#modal").classList.contains("hidden")) return;
  const f = $$("#modal-box a[href], #modal-box button:not(:disabled), #modal-box input:not(:disabled), #modal-box select, #modal-box textarea").filter((x) => x.offsetParent);
  if (!f.length) return;
  const [a, z] = [f[0], f[f.length - 1]];
  if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
  else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
});

const FUSO = () => setting("timezone")?.value || "America/Sao_Paulo";
const naHora = (iso, op) => { const d = new Date(iso); try { return d.toLocaleString("pt-BR", { timeZone: FUSO(), ...op }); } catch { return d.toLocaleString("pt-BR", op); } };
const fmtDate = (iso) => iso ? naHora(iso) : "";
const rtf = new Intl.RelativeTimeFormat("pt-BR", { numeric: "auto" });
function fmtAgo(iso) {
  if (!iso) return "";
  const s = (new Date(iso).getTime() - Date.now()) / 1000;
  const a = Math.abs(s);
  if (a < 45) return "agora";
  if (a < 3600) return rtf.format(Math.round(s / 60), "minute");
  if (a < 86400) return rtf.format(Math.round(s / 3600), "hour");
  if (a < 604800) return rtf.format(Math.round(s / 86400), "day");
  return naHora(iso, { day: "2-digit", month: "2-digit", year: "numeric" });
}
/* "hoje, 19:00" / "amanhã, 19:00" / "sáb., 03/01, 19:00" */
function fmtQuando(iso) {
  if (!iso) return "";
  const dia = (d) => naHora(d, { day: "2-digit", month: "2-digit", year: "numeric" });
  const hora = naHora(iso, { hour: "2-digit", minute: "2-digit" });
  if (dia(iso) === dia(new Date())) return `hoje, ${hora}`;
  if (dia(iso) === dia(new Date(Date.now() + 864e5))) return `amanhã, ${hora}`;
  return `${naHora(iso, { weekday: "short", day: "2-digit", month: "2-digit" })}, ${hora}`;
}
function fmtUsd(n) {
  n = Number(n || 0);
  const digits = n > 0 && n < 0.995 ? (n < 0.01 ? 4 : 3) : 2;
  return "US$\u00a0" + n.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: digits });
}
/* centavos quebrados viram "menos de R$ 0,01" para não parecer de graça */
function fmtBrl(n) {
  n = Number(n || 0);
  if (n > 0 && n < 0.01) return "menos de R$\u00a00,01";
  return "R$\u00a0" + n.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}
const preco = (e) => e.usd > 0 ? fmtBrl(Math.max(e.brl, e.usd * e.dolar)) : "R$ 0,00";
const fmtDur = (s) => { s = Math.round(Number(s || 0)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
const fmtMin = (m) => m < 1 ? "menos de 1 min" : `${Math.round(m)} min`;
const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;
/* os nomes do acervo não têm acento (viram código); aqui eles ganham de volta para aparecer na tela */
const ACENTOS = Object.fromEntries(("abraão abençoa abraça adão água águas águia aliança anciãos andré arão araúna artesão árvore assírio assírios babilônia babilônio babilônios balaão balança balão balcão barnabé baú bebê belém berço bíblia cabeça café caído calendário calvário câmera cardápio cartão cemitério centurião céu chão código coração corações crachá crianças dragão dúvida débora egípcio egípcios eliú esaú escritório espaço estábulo estádio estêvão estúdio etíope faraó família gideão glória gráfico ídolo impressão incêndio incensário irmão irmãos irmãs isaías jacó jefté jericó jerusalém jó joão joás jônatas jordão josafá josé josué laboratório ladrão lâmpada lápide lázaro leão leãozinho líder lídia lírio ló luminária mãe mamãe maná manhã mão máquina médica médico miriã missionária moça moço moisés multidão música músico natã noé óculos onésimo palácio pão pãozinho paralítico pétalas pirâmide pó poço prisão púlpito prédio rádio relógio robô roboão ruína ruínas sabá salomão sandálias sansão satélite sério simeão sicômoro sofá tabernáculo tábuas telão telégrafo timóteo tomé três troféu túmulo túnica violão vírus viúva rã pássaros trovão absalão hamã amós lança âncora sarça estátua dança fumaça célula discípulos pássaro corça lê pé").split(" ").map((p) => [p.normalize("NFD").replace(/[\u0300-\u036f]/g, ""), p]));
Object.assign(ACENTOS, { arcoiris: "arco-íris", ebook: "e-book", casarocha: "casa na rocha", casab: "casa (outra)", cajadoalto: "cajado alto", sentatriste: "senta triste", abracae: "abraça alguém", apontae: "aponta (esquerda)", martelag: "martela forte", exclama: "exclamação", interroga: "interrogação", verm: "vermelha", nt: "(NT)", vovozinho: "vovozinho", solzinho: "solzinho", davizinho: "davi menino", ringlight: "ring light", qr: "QR code", ia: "IA", tv: "TV", vr: "óculos VR", popup: "pop-up" });
const NOMES = { vovo_f: "vovó", vovo_m: "vovô", vovo: "vovó", x: "xis", g: "grande", oculos_vr: "óculos VR", pilar_verm: "pilar vermelho", luz: "lâmpada acesa", desliza: "página desliza", vira: "vira a página", furo: "recorte no papel", tiras: "tiras de papel", sobe: "página sobe", cai: "página cai", amassa: "amassa o papel", rasga: "rasga o papel", aviao: "avião de papel", feed: "rolagem do feed", lado: "para o lado", corte: "corte seco", blocos: "blocos coloridos", pow: "estouro de gibi", quadrinhos: "quadrinhos", extra: "jornal girando", glitch: "interferência", varre: "risco de luz", iris: "círculo que fecha", mancha: "mancha de tinta", apaga: "apagador", carimbo: "carimbada", faixas: "faixas de cor", ziper: "zíper", enrola: "papel enrola", canal: "troca de canal", plantao: "plantão", g1: "gesto 1", g2: "gesto 2", g3: "gesto 3", g4: "gesto 4", g5: "gesto 5", g6: "gesto 6" };
const maiuscula = (t) => t.charAt(0).toUpperCase() + t.slice(1);
const bonito = (nome) => { const n = String(nome).replace(/^mascote_/, ""); return NOMES[n] || n.split("_").map((p) => { const [, a, d] = /^(.*?)(\d*)$/.exec(p); return (ACENTOS[a] || a) + (d ? ` ${d}` : ""); }).join(" ").trim(); };

const KIND = { canal: "Vídeo do canal", narracao: "Narração", tiktok_post: "Post no TikTok", radar: "Radar de assuntos", youtube: "Cortes (antigo)", anim2d: "Animação 2D (antigo)", prompt3d: "Vídeo 3D (antigo)" };
const KIND_ICON = { canal: "film", narracao: "mic", tiktok_post: "send", radar: "radar" };
/* visual: [nome, ícone]; os dois últimos já não existem, mas continuam nos vídeos antigos */
const LOOK = {
  papel: ["Papel", "layers"], gibi: ["Gibi", "burst"], neon: ["Neon", "bolt"], vitral: ["Vitral", "vitral"], cordel: ["Cordel", "stamp"], jornal: ["Jornal", "news"], giz: ["Giz na lousa", "chalk"],
  planta: ["Planta azul", "ruler"], game: ["Videogame", "gamepad"], hacker: ["Hacker", "code"], mosaico: ["Mosaico", "grid"], aquarela: ["Aquarela", "drop"], cartaz: ["Cartaz", "megaphone"], feltro: ["Feltro", "scissors"],
  ia: ["Arte com IA", "sparkle"], "3d": ["Estúdio 3D (aposentado)", "shapes"], cinema: ["Cinema (aposentado)", "film"],
};
/* o último visual usado neste aparelho, se ele ainda existir */
const lookPref = (k = "look") => { const v = pref(k, "papel"); return state.canal?.visuais.some((x) => x.key === v) ? v : "papel"; };
const STATUS = {
  queued: "na fila", running: "gravando", done: "concluído", error: "erro", canceled: "cancelado",
  uploading: "enviando", processing: "TikTok processando", published: "publicado", inbox: "nos rascunhos",
  roteiro: "rascunho", aprovar_roteiro: "ler roteiro", fila: "na fila", gravando: "gravando", aprovar_video: "aprovar vídeo",
  pronto: "pronto", postando: "postando", postado: "postado", erro: "erro",
};
const COR_STATUS = { fila: "queued", gravando: "running", postando: "running", aprovar_roteiro: "espera", aprovar_video: "espera", pronto: "done", postado: "done", erro: "error", roteiro: "queued" };
const badge = (s) => s ? `<span class="badge ${esc(COR_STATUS[s] || s)}">${esc(STATUS[s] || s)}</span>` : "";
const etiquetaLook = (k) => LOOK[k] ? `<span class="tag">${ic(LOOK[k][1], "sm")}${LOOK[k][0]}</span>` : "";
const PRIVACY = { SELF_ONLY: "Só eu (privado)", MUTUAL_FOLLOW_FRIENDS: "Amigos", FOLLOWER_OF_CREATOR: "Seguidores", PUBLIC_TO_EVERYONE: "Público" };

/* capa do vídeo; sem arquivo, um quadro com o ícone em vez de imagem quebrada */
const capaDe = (v) => v.thumb ? `<img src="${esc(v.thumb)}" alt="" loading="lazy">` : `<i class="sem-capa">${ic("film", "lg")}</i>`;
function empty(icon, title, text, actions = "") {
  return `<div class="empty">${ic(icon)}<b>${title}</b><div>${text}</div>${actions ? `<div class="row">${actions}</div>` : ""}</div>`;
}
const pref = (k, d) => { try { const v = localStorage.getItem("postop." + k); return v === null ? d : v; } catch { return d; } };
const savePref = (k, v) => { try { localStorage.setItem("postop." + k, v); } catch { /* sem armazenamento */ } };
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
function calma(fn, ms = 500) { let h; const f = (...a) => { clearTimeout(h); h = setTimeout(() => fn(...a), ms); }; f.ja = (...a) => { clearTimeout(h); return fn(...a); }; f.para = () => clearTimeout(h); return f; }

function pageHead(icon, title, text, acts = "") {
  return `<div class="page-head"><div class="head-icon">${ic(icon)}</div><div class="grow"><h1>${title}</h1><p>${text}</p></div>${acts ? `<div class="head-acts">${acts}</div>` : ""}</div>`;
}
const toggle = (name, title, desc, checked = false) => `<label class="toggle-row"><span class="t"><b>${title}</b>${desc ? `<span>${desc}</span>` : ""}</span>
  <span class="switch"><input type="checkbox" name="${name}" ${checked ? "checked" : ""}><span></span></span></label>`;
const radioChips = (name, opts, value, rotulo = "") => `<div class="chips" role="radiogroup" ${rotulo ? `aria-label="${esc(rotulo)}"` : ""}>${opts.map(([v, l, extra = ""]) =>
  `<label class="chip">${extra}<input type="radio" name="${name}" value="${esc(v)}" ${String(v) === String(value) ? "checked" : ""}>${l}</label>`).join("")}</div>`;
const optionCards = (name, opts, value, rotulo = "", cls = "") => `<div class="options ${cls}" role="radiogroup" ${rotulo ? `aria-label="${esc(rotulo)}"` : ""}>${opts.map(([v, icon, t, d, tag = ""]) =>
  `<label class="option"><input type="radio" name="${name}" value="${esc(v)}" ${v === value ? "checked" : ""}>${ic(icon)}
   <span><b>${t}</b><span class="d">${d}</span></span>${tag}</label>`).join("")}</div>`;
const faixa = (name, titulo, min, max, passo, valor, unidade = "") => `<div class="range"><label><span class="top"><span>${titulo}</span><output>${String(valor).replace(".", ",")}${unidade}</output></span>
  <input type="range" name="${name}" min="${min}" max="${max}" step="${passo}" value="${valor}" data-un="${unidade}" style="--p:${((valor - min) * 100) / (max - min)}%"></label></div>`;
document.addEventListener("input", (e) => {
  if (e.target.type !== "range") return;
  const r = e.target; r.style.setProperty("--p", `${((r.value - r.min) * 100) / (r.max - r.min)}%`);
  const o = r.closest("label")?.querySelector("output"); if (o) o.textContent = String(r.value).replace(".", ",") + (r.dataset.un || "");
});

/* ------------------------------------------------------------ casca: menu, saúde, fila */
const NAV = [
  ["", [["/", "home", "Início"]]],
  ["Criar", [["/criar", "wand", "Criar vídeo"], ["/temas", "bulb", "Temas e ideias"], ["/piloto", "rocket", "Piloto automático"]]],
  ["Canal", [["/videos", "film", "Vídeos"], ["/produtos", "bag", "Produtos"], ["/tiktok", "phone", "TikTok"]]],
  ["Estúdio", [["/personagem", "user", "Seu personagem"], ["/acervo", "shapes", "Acervo"]]],
  ["Controle", [["/custos", "coin", "Custos"], ["/fila", "pulse", "Fila"], ["/configuracoes", "sliders", "Configurações"]]],
];
const TABBAR = [["/", "home", "Início"], ["/criar", "wand", "Criar"], ["/videos", "film", "Vídeos"], ["/piloto", "rocket", "Piloto"]];
const conta = (r) => r === "/fila" ? '<span class="count hidden" data-count></span>' : r === "/videos" ? '<span class="count hidden" data-espera></span>' : "";
function renderShell() {
  $("#nav").innerHTML = NAV.map(([sec, items]) => (sec ? `<div class="nav-label">${sec}</div>` : "") +
    items.map(([r, i, l]) => `<a href="#${r}" data-route="${r}" title="${l}">${ic(i)}<span>${l}</span>${conta(r)}</a>`).join("")).join("");
  $("#tabbar").innerHTML = TABBAR.map(([r, i, l]) => `<a href="#${r}" data-route="${r}">${ic(i)}<span>${l}</span>${conta(r)}</a>`).join("") +
    `<button type="button" data-act="mais" id="tab-mais">${ic("menu")}<span>Mais</span><span class="count hidden" data-count></span></button>`;
  $("#topbar-actions").innerHTML = `<a class="icon-btn" href="#/fila" title="Fila" aria-label="Fila">${ic("pulse")}<span class="count hidden" data-count></span></a>`;
  $("#logout").innerHTML = ic("logout");
}
function menuMais() {
  const { path } = parseHash();
  modal("Mais", `<nav class="mais" aria-label="Todas as abas">${NAV.slice(1).map(([sec, items]) => `<div class="nav-label">${sec}</div><div class="mais-grade">${items.map(([r, i, l]) =>
    `<a href="#${r}" class="${r === path ? "active" : ""}">${ic(i)}<span>${l}</span></a>`).join("")}</div>`).join("")}</nav>`,
    `<button type="button" class="btn ghost small" data-act="logout">${ic("logout", "sm")} Sair</button>`, "folha");
}
function contagem(sel, n) { $$(sel).forEach((el) => { el.textContent = n; el.classList.toggle("hidden", !n); }); }
async function pollQueue() {
  if (!state.me || document.hidden) return;
  try { const s = await api("/api/stats"); contagem("[data-count]", (s.jobs.running || 0) + (s.jobs.queued || 0)); contagem("[data-espera]", s.espera || 0); } catch { /* tenta de novo já já */ }
}
async function loadSettings() {
  state.settings = await api("/api/settings");
  renderHealth();
  return state.settings;
}
async function dadosCanal(novo = false) {
  if (novo || !state.canal) state.canal = await api("/api/canal");
  $$("[data-canal]").forEach((el) => { el.textContent = state.canal.nome; });
  renderHealth();
  return state.canal;
}
const setting = (k) => state.settings?.fields.find((f) => f.key === k);
const valor = (k) => setting(k)?.value ?? "";
const temChave = () => Boolean(setting("openrouter_api_key")?.is_set);
/* de onde veio o saldo mostrado */
const FONTE_SALDO = { conta: "saldo da conta", informado: "pela sua conta", chave: "limite da chave" };
const DESTINO = { rascunho: "rascunhos do app do TikTok", direto: "publicação direta", upload_post: "Upload-Post", nao: "só guardar aqui" };
function renderHealth() {
  if (!state.settings) return;
  const key = temChave(), g = state.saldo, c = state.canal, pronto = c && !c.falta_para_postar, so = c?.publisher === "nao";
  const ia = !key ? ["off", "IA sem chave"] : g?.brl == null ? ["on", "IA conectada"] : [g.pouco ? "off" : "on", g.pouco ? `Saldo baixo: ${fmtBrl(g.brl)}` : `Saldo da IA: ${fmtBrl(g.brl)}`];
  const tk = so ? ["", "Só guarda os vídeos"] : pronto ? ["on", c.auto_post ? "Posta sozinho" : "TikTok conectado"] : ["off", "TikTok desconectado"];
  $("#health").innerHTML = `
    <a href="${key ? "#/custos" : "#/configuracoes?aba=openrouter"}"><span class="dot ${ia[0]}"></span>${ia[1]}</a>
    <a href="#/tiktok"><span class="dot ${tk[0]}"></span>${tk[1]}</a>`;
}
/* pergunta o saldo ao OpenRouter (o servidor guarda a resposta por cinco minutos) */
async function pedeSaldo(agora = false) { if (!temChave()) { state.saldo = null; return null; } state.saldo = await api(`/api/saldo${agora ? "?agora=true" : ""}`); renderHealth(); return state.saldo; }

/* ------------------------------------------------------------ login */
function showLogin() {
  state.me = null; clearInterval(state.timer); clearInterval(state.queueTimer);
  state.sai?.(); state.sai = null;
  $("#app").classList.add("hidden"); $("#login").classList.remove("hidden");
}
async function boot() {
  try { state.me = await api("/api/me"); } catch { return showLogin(); }
  $("#login").classList.add("hidden"); $("#app").classList.remove("hidden");
  renderShell();
  $("#version").textContent = "v" + state.me.version;
  await Promise.all([loadSettings().catch(() => {}), dadosCanal().catch(() => {})]);
  clearInterval(state.queueTimer); pollQueue(); state.queueTimer = setInterval(pollQueue, 8000);
  pedeSaldo().catch(() => {}); // sem esperar: o painel abre mesmo que o OpenRouter demore
  route();
}
$("#login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  const btn = $("button", e.target); btn.disabled = true;
  try {
    await post("/api/login", { username: f.get("username"), password: f.get("password") });
    $("#login-error").textContent = ""; boot();
  } catch (err) { $("#login-error").textContent = err.message; } finally { btn.disabled = false; }
});
async function logout() { try { await post("/api/logout"); } finally { closeModal(); showLogin(); } }
$("#logout").addEventListener("click", logout);

/* ------------------------------------------------------------ rotas */
const routes = {};
const ANTIGAS = { "/jobs": "/fila", "/tiktok-guia": "/tiktok", "/youtube": "/criar", "/anim2d": "/criar", "/prompt3d": "/criar", "/ideias": "/temas" };
function parseHash() {
  const h = location.hash.replace(/^#/, "") || "/";
  const [path, qs] = h.split("?");
  return { path, query: new URLSearchParams(qs || "") };
}
function vai(caminho) { if (location.hash === "#" + caminho) route(); else location.hash = caminho; }
async function route() {
  clearInterval(state.timer);
  const sai = state.sai; state.sai = null;
  closeModal();
  const { path, query } = parseHash();
  try { await sai?.(); } catch { /* a tela antiga já foi embora */ }
  if (ANTIGAS[path]) return void location.replace("#" + ANTIGAS[path]);
  $$("[data-route]").forEach((a) => { const on = a.dataset.route === path; a.classList.toggle("active", on); if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
  $("#tab-mais")?.classList.toggle("active", !TABBAR.some(([r]) => r === path));
  window.scrollTo(0, 0);
  const vez = (route.vez = (route.vez || 0) + 1);
  // cada tela recebe o seu "vale": respostas atrasadas não desenham por cima de outra tela
  const vale = state.vale = () => vez === route.vez;
  try { await (routes[path] || routes["/"])(query, vale); } catch (err) { if (state.me && vale()) toast(err.message, true); }
}
window.addEventListener("hashchange", () => { if (state.me) route(); });
function every(ms, fn) {
  const vale = state.vale, run = () => { if (vale()) Promise.resolve(fn()).catch(() => {}); };
  run(); clearInterval(state.timer); state.timer = setInterval(() => { if (!document.hidden) run(); }, ms);
}

/* ------------------------------------------------------------ ações (delegação de cliques) */
const ACTIONS = {
  close: () => closeModal(),
  logout: () => logout(),
  mais: () => menuMais(),
  copy: async (d) => { try { await navigator.clipboard.writeText(d.copy); toast("Copiado"); } catch { toast(d.copy); } },
};
document.addEventListener("click", async (e) => {
  const link = e.target.closest('a[href^="#/"]');
  if (link) { if (link.getAttribute("href") === location.hash) { e.preventDefault(); route(); } else if (!$("#modal").classList.contains("hidden")) closeModal(); }
  const el = e.target.closest("[data-act]");
  if (!el || !ACTIONS[el.dataset.act]) return;
  e.preventDefault();
  try { await ACTIONS[el.dataset.act](el.dataset, el); } catch (err) { toast(err.message, true); }
});
function refreshView() { const l = $("#list"); if (l) l._sig = ""; route(); }
function confirmBox(title, text, label, onOk, perigo = true) {
  modal(title, `<p class="muted">${text}</p>`,
    `<button type="button" class="btn" data-act="close">Cancelar</button><button type="button" class="btn ${perigo ? "danger" : "primary"}" id="ok">${label}</button>`);
  $("#ok").onclick = async () => { const b = $("#ok"); b.disabled = true; try { await onOk(); closeModal(); } catch (err) { toast(err.message, true); b.disabled = false; } };
}
/* roda uma tarefa com o botão travado e o rótulo trocado */
async function ocupa(btn, rotulo, fn) {
  const antes = btn.innerHTML; btn.disabled = true; btn.innerHTML = `<span class="roda"></span>${rotulo}`;
  try { return await fn(); } finally { btn.disabled = false; btn.innerHTML = antes; }
}
