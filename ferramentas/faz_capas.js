/* Refaz as figurinhas dos visuais que o painel mostra nas listas (app/static/estudio/capas/<visual>.webp).

   node ferramentas/faz_capas.js            todas
   node ferramentas/faz_capas.js gibi neon  só estas

   Rode de novo quando a cara de um visual mudar. Precisa do `npm ci` feito em app/estudio. */
const fs = require('fs'), path = require('path');
const { abre, createCanvas, loadImage, RAIZ } = require('../app/estudio/palco.js');

const PASTA = path.join(RAIZ, 'capas'), L = 270, A = 360;
// a mesma cena em todos, com o cenário que combina com cada um
const FUNDO = { papel: 'campo', gibi: 'cidade', neon: 'noite', vitral: 'igreja', cordel: 'deserto', jornal: 'estudio', giz: 'estudio', planta: 'obras', game: 'campo', hacker: 'datacenter', mosaico: 'mar', aquarela: 'jardim', cartaz: 'cidade', feltro: 'parque', ia: 'jardim' };
const CENA = '[=david@33x1.5.explica; =biblia@77x1.75; =notebook@76,-118x1.25; ~pomba@17,29; ~coracao@80,24] Um dois *Deus* quatro cinco seis sete oito.';

async function quadro(P, look, fundo, roteiro, mais = {}) {
  const q = await P.prepara({ ref: 'capa', look, fundo, roteiro, etiqueta: '', primeira: true, ultima: true, op: { legendas: false, abertura: 'nenhuma', aderecos: 'nenhum', camera: 'parada' }, ...mais });
  q.quadro(1.8); q.quadro(1.9); return q.canvas;
}

(async () => {
  const P = abre(), pedidos = process.argv.slice(2), todos = P.catalogo().visuais; P.escala(1); fs.mkdirSync(PASTA, { recursive: true });
  for (const look of pedidos.length ? pedidos : todos) {
    const mais = {};
    if (look === 'ia') { // sem gastar com IA: uma aquarela daqui mesmo faz o papel da ilustração
      const arte = await quadro(P, 'aquarela', 'jardim', '[fx luz] Um dois três quatro cinco.'), im = await loadImage(arte.toBuffer('image/jpeg', 92)), ler = P.lerFoto; P.lerFoto = async a => a === 'exemplo' ? im : ler(a); mais.imagem = 'exemplo';
    }
    const c = await quadro(P, look, FUNDO[look] || 'campo', CENA, mais), s = createCanvas(L, A), x = s.getContext('2d'); x.imageSmoothingQuality = 'high';
    x.drawImage(c, 20, 228, 680, 680 * A / L, 0, 0, L, A); const saida = path.join(PASTA, `${look}.webp`); fs.writeFileSync(saida, s.toBuffer('image/webp', 82)); console.log(look, Math.round(fs.statSync(saida).size / 1024) + ' KB');
  }
})().catch(e => { console.error(e); process.exit(1); });
