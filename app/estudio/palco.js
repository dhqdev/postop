/* Abre o motor dos vídeos (o mesmo do painel) dentro do Node, sem navegador. */
const fs = require('fs'), path = require('path');
const { createCanvas, Path2D, GlobalFonts, loadImage } = require('@napi-rs/canvas');

const RAIZ = process.env.ESTUDIO_DIR || path.join(__dirname, '..', 'static', 'estudio');
const FONTES = [['baloo-2-latin-700-normal', 'Baloo 2'], ['baloo-2-latin-800-normal', 'Baloo 2'], ['jetbrains-mono-latin-700-normal', 'JetBrains Mono'], ['lora-latin-600-normal', 'Lora'], ['lora-latin-600-italic', 'Lora'], ['montserrat-latin-800-normal', 'Montserrat']];

let pronto = null;
function abre() {
  if (pronto) return pronto;
  for (const [arq, nome] of FONTES) GlobalFonts.registerFromPath(path.join(RAIZ, 'letras', arq + '.woff2'), nome);
  globalThis.document = { createElement: t => { if (t !== 'canvas') throw new Error('sem ' + t); return createCanvas(1, 1); } };
  globalThis.Path2D = Path2D;
  const lista = JSON.parse(fs.readFileSync(path.join(RAIZ, 'motor', 'lista.json'), 'utf8'));
  const fonte = lista.map(f => fs.readFileSync(path.join(RAIZ, 'motor', f + '.js'), 'utf8')).join('\n;\n') + '\n;return Papel;';
  const Papel = new Function(fonte)();
  // as fotos do visual 3D são lidas do disco, só as que a cena usa
  Papel.lerFoto = arq => loadImage(path.isAbsolute(arq) ? arq : path.join(RAIZ, arq));
  Papel.lerJson = arq => JSON.parse(fs.readFileSync(path.join(RAIZ, arq), 'utf8'));
  return pronto = Papel;
}
module.exports = { abre, createCanvas, loadImage, RAIZ };
