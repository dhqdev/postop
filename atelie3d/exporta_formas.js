// node atelie3d/exporta_formas.js: leva para os bonecos 3D os corpos e rostos do motor de papel (um lugar só para mudar).
const fs = require('fs'), path = require('path');
const { abre } = require('../app/estudio/palco.js');
const P = abre(), nomes = [...new Set(fs.readFileSync(path.join(__dirname, 'elenco.py'), 'utf8').match(/^ {4}'[^']+': dict\(/gm).map(l => l.match(/'([^']+)'/)[1]))];
const IGUAL = { avo: 'vovo_f', 'avô': 'vovo_m', moca: 'moca_hoje', menino: 'menino_hoje', menina: 'menina_hoje', 'faraó': 'farao' }, quem = {};
for (const n of nomes) {
  const g = P.GENTE[IGUAL[n] || n]; if (!g) { console.error('sem par no papel:', n); continue; } const r = P.receita(g), o = {};
  for (const k of ['corpo', 'rosto', 'nariz', 'orelha', 'curta', 'bota', 'olho', 'ruga', 'sardas']) if (r[k] != null) o[k] = isNaN(r[k]) ? r[k] : +r[k];
  quem[n === 'avo' ? 'vovo_f' : n === 'avô' ? 'vovo_m' : n === 'faraó' ? 'farao' : n] = o;
}
fs.writeFileSync(path.join(__dirname, 'formas.json'), JSON.stringify({ corpo: P.FORMA, rosto: P.ROSTO, quem }, null, 1) + '\n'); console.log(Object.keys(quem).length, 'bonecos');
