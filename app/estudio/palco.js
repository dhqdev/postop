/* Abre o motor dos vídeos (o mesmo do painel) dentro do Node, sem navegador. */
const fs = require('fs'), path = require('path');
const { createCanvas, Path2D, GlobalFonts, loadImage, clearAllCache } = require('@napi-rs/canvas');

const RAIZ = process.env.ESTUDIO_DIR || path.join(__dirname, '..', 'static', 'estudio');
const FONTES = JSON.parse(fs.readFileSync(path.join(RAIZ, 'letras', 'lista.json'), 'utf8')); // a mesma lista que a prévia do painel usa

let pronto = null;
function abre() {
  if (pronto) return pronto;
  for (const [arq, nome] of FONTES) GlobalFonts.registerFromPath(path.join(RAIZ, 'letras', arq + '.woff2'), nome);
  globalThis.document = { createElement: t => { if (t !== 'canvas') throw new Error('sem ' + t); return createCanvas(1, 1); } };
  globalThis.Path2D = Path2D; globalThis.SERVIDOR = true;
  const lista = JSON.parse(fs.readFileSync(path.join(RAIZ, 'motor', 'lista.json'), 'utf8'));
  const fonte = lista.map(f => fs.readFileSync(path.join(RAIZ, 'motor', f + '.js'), 'utf8')).join('\n;\n') + '\n;return Papel;';
  const Papel = new Function(fonte)();
  // fotos (produto, desenhos feitos por IA) são lidas do disco, só as que a cena usa
  Papel.lerFoto = arq => loadImage(path.isAbsolute(arq) ? arq : path.join(RAIZ, arq));
  return pronto = Papel;
}
module.exports = { abre, createCanvas, loadImage, clearAllCache, RAIZ };
