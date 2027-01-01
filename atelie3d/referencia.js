/* Folha de referência do apresentador (três poses, fundo claro) para a IA de imagem manter o personagem.
   node atelie3d/referencia.js [roupa ...]   (precisa das peças já embaladas em app/static/estudio/3d) */
const fs = require('fs'), path = require('path');
const { abre, createCanvas, RAIZ } = require('../app/estudio/palco.js');
(async () => {
  const P = abre(); P.escala(1.6); for (const roupa of process.argv.slice(2).length ? process.argv.slice(2) : ['terno', 'moletom', 'camiseta']) {
    const L = P.LOOKS['3d'], C = { look: '3d', roteiro: '[=david.explica; david.acena; david.mostra]' }; L.veste({ roupa3d: roupa }); await L.carrega(C, ['=david.explica', 'david.acena', 'david.mostra']);
    if (!Object.keys(P.mapa3d().david.corpo).some(k => k.startsWith(roupa + '_mostra'))) { console.log('sem fotos de', roupa); continue; }
    const c = createCanvas(1536, 1024), x = c.getContext('2d'); x.fillStyle = '#EDEBF7'; x.fillRect(0, 0, 1536, 1024); const b = L.gente('david', 'david', 1, C);
    ['parado', 'acena', 'mostra'].forEach((pose, i) => { x.save(); x.translate(262 + i * 496, 930); x.scale(3.15, 3.15); b.desenha(x, { T: 3.1, up: 9, pose, pa: pose, itens: {}, anda: 0, fase: 0, vx: 1, dir: 1, olha: 0, ex: 'feliz' }); x.restore(); });
    const arq = path.join(RAIZ, '3d', 'david', `ref_${roupa}.jpg`); fs.writeFileSync(arq, c.toBuffer('image/jpeg', 88)); console.log(arq);
  }
})();
