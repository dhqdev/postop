/* FORMAS: o que faz uma pessoa ser diferente da outra antes mesmo da roupa.
   CORPO   perna (chão ao quadril), tronco (quadril ao ombro), pesc (pescoço), cab (tamanho da cabeça),
           L = meia-largura em [barra, quadril, cintura, peito, ombro, gola], braco/mao/pe (grossura), inc (postura), cai (cabeça baixa)
   ROSTO   nt/nb = quina em cima e embaixo (2 redondo, 4 quadrado, 1.5 pontudo), a = afina (+ em cima, - embaixo), sx largura, st testa, sb queixo
   Na receita de uma pessoa: "corpo:varapau rosto:longo nariz:comprido olho:caido orelha:1.3 ruga:1 sardas:1 curta:1" */
Object.assign(Papel.FORMA, {
  varapau: { perna: 88, tronco: 82, pesc: 9, cab: .82, L: [28, 22, 20, 21, 21, 12], braco: .74, mao: .86, pe: .9, abre: 12 },
  alto: { perna: 82, tronco: 78, pesc: 6, cab: .84, L: [38, 31, 28, 30, 31, 16], braco: .92, mao: .95, abre: 15 },
  atleta: { perna: 78, tronco: 78, pesc: 4, cab: .8, L: [36, 29, 27, 41, 47, 21], braco: 1.18, mao: 1.05, abre: 17 },
  armario: { perna: 60, tronco: 96, pesc: 0, cab: .76, L: [54, 50, 53, 62, 62, 28], braco: 1.5, mao: 1.35, pe: 1.3, abre: 24 },
  barril: { perna: 40, tronco: 80, pesc: 0, cab: .88, L: [48, 56, 62, 52, 37, 20], braco: 1.1, abre: 20 },
  bolinha: { perna: 26, tronco: 60, pesc: 0, cab: .92, L: [44, 55, 58, 49, 34, 20], braco: 1.02, abre: 19, pe: .95 },
  pera: { perna: 54, tronco: 68, pesc: 3, cab: .86, L: [52, 52, 41, 29, 25, 15], braco: .86, mao: .9, abre: 18 },
  ampulheta: { perna: 76, tronco: 66, pesc: 6, cab: .84, L: [36, 35, 22, 29, 26, 13], braco: .76, mao: .84, pe: .84, abre: 12 },
  esguia: { perna: 92, tronco: 70, pesc: 11, cab: .78, L: [42, 25, 18, 21, 21, 10], braco: .68, mao: .8, pe: .8, abre: 11 },
  tijolo: { perna: 34, tronco: 58, pesc: 0, cab: .98, L: [43, 43, 43, 43, 41, 24], braco: 1.16, mao: 1.1, abre: 20 },
  baixinho: { perna: 30, tronco: 48, pesc: 0, cab: 1.02, L: [36, 34, 33, 31, 29, 18], braco: .95, abre: 15 },
  curvado: { perna: 42, tronco: 62, pesc: -14, cab: .94, L: [40, 34, 35, 38, 40, 24], braco: .86, mao: .95, inc: 5, cai: 7, adiante: 6, abre: 15 },
  comum: { perna: 66, tronco: 70, pesc: 3, cab: .88, L: [41, 35, 32, 33, 32, 17], braco: .96, abre: 16 },
  forte: { perna: 62, tronco: 74, pesc: 1, cab: .86, L: [46, 41, 42, 44, 43, 22], braco: 1.22, mao: 1.1, pe: 1.1, abre: 19 },
  // o apresentador: ombro largo, cintura justa, pescoço à mostra
  david: { perna: 80, tronco: 76, pesc: 9, cab: .9, L: [35, 29.5, 28.5, 35.5, 39, 18], braco: 1, mao: .98, pe: .96, abre: 15, nuca: 11.5 },
  // crianças (o motor ainda as reduz para 74%)
  cabecudo: { perna: 34, tronco: 42, pesc: 0, cab: 1.16, L: [33, 30, 29, 27, 26, 17], braco: .9, abre: 14 },
  magrelo: { perna: 74, tronco: 56, pesc: 4, cab: 1, L: [26, 22, 20, 21, 21, 12], braco: .76, mao: .9, abre: 12 },
  fofo: { perna: 30, tronco: 50, pesc: 0, cab: 1.1, L: [42, 46, 47, 40, 31, 19], braco: 1.05, abre: 17 },
  espichado: { perna: 84, tronco: 62, pesc: 5, cab: .94, L: [32, 27, 25, 27, 27, 14], braco: .84, abre: 13 }
});
Object.assign(Papel.ROSTO, {
  oval: { nt: 2, nb: 1.9, a: -.05, sx: .9, st: 1.06, sb: 1.18 },
  longo: { nt: 2.4, nb: 2.2, a: 0, sx: .8, st: 1.12, sb: 1.34 },
  quadrado: { nt: 2.9, nb: 3.8, a: .04, sx: 1, st: .96, sb: 1.02 },
  retangular: { nt: 2.8, nb: 3.3, a: .03, sx: .87, st: 1.06, sb: 1.2 },
  triangular: { nt: 2.3, nb: 1.55, a: -.24, sx: 1.06, st: 1, sb: 1.18 },
  pera: { nt: 1.9, nb: 2.7, a: .26, sx: 1.02, st: 1.08, sb: 1.08 },
  largo: { nt: 2.3, nb: 2.5, a: .02, sx: 1.2, st: .9, sb: .92 },
  coracao: { nt: 2.5, nb: 1.6, a: -.18, sx: 1.08, st: .98, sb: 1.04 },
  ovo: { nt: 2, nb: 2, a: -.14, sx: .94, st: 1.28, sb: 1.02 },
  losango: { nt: 1.62, nb: 1.6, a: 0, sx: 1.12, st: 1.06, sb: 1.12 },
  queixudo: { nt: 2.1, nb: 3, a: .14, sx: .9, st: .98, sb: 1.34 },
  david: { nt: 2.25, nb: 2.35, a: -.03, sx: .9, st: .98, sb: 1.24, oy: .6, ny: -.4 }
});

/* ELENCO: que corpo e que rosto cada um tem. "corpo rosto nariz extras..." ("-" = de fábrica). Quem não está aqui ganha
   uma forma sorteada pelo nome (sempre a mesma), conforme a idade e o tipo de roupa. */
(() => {
  const { GENTE, receita, hash } = Papel, VELHO = 'ruga:1 olho:caido', SAND = 'curta:1';
  const DE = {
    // o começo
    adao: 'atleta retangular botao curta:1', eva: 'ampulheta oval miudo', adao2: 'atleta retangular botao curta:1', eva2: 'ampulheta oval miudo', caim: 'armario quadrado adunco junta:1 curta:1', abel: 'varapau oval botao curta:1',
    noe: 'barril ovo batata ruga:1', mulher_noe: 'bolinha - batata ruga:1', filho_noe: 'atleta quadrado botao curta:1',
    abraao: 'alto longo comprido ruga:1', sara: 'esguia oval pontudo ruga:1', lo: 'barril pera batata', isaque: 'magrelo oval botao curta:1', isaque_velho: 'curvado longo adunco ' + VELHO, rebeca: 'ampulheta coracao arrebitado', servo: 'tijolo quadrado largo curta:1',
    jaco: 'varapau triangular comprido curta:1', jaco_velho: 'curvado triangular comprido ' + VELHO, esau: 'armario quadrado batata sobra:1.5 curta:1', raquel: 'esguia losango miudo', visitante: 'alto oval comprido',
    jose: 'comum oval botao', jose_egito: 'atleta oval botao', jose_preso: 'varapau oval botao', farao: 'forte retangular adunco',
    irmao1: 'armario quadrado batata', irmao2: 'varapau longo comprido', irmao3: 'barril largo batata', irmao4: 'tijolo pera largo', irmao5: 'atleta losango adunco', benjamim: 'fofo - botao curta:1', copeiro: 'varapau ovo comprido', padeiro: 'bolinha largo batata',
    jo: 'curvado longo comprido ' + VELHO, jo_feliz: 'forte longo comprido ruga:1', elifaz: 'barril pera batata', bildade: 'varapau triangular comprido', zofar: 'baixinho ovo batata ruga:1', eliu: 'atleta oval botao',
    // êxodo e juízes
    moises: 'alto retangular adunco ruga:1', moises2: 'alto retangular adunco ruga:1', miria: 'esguia oval largo', miria_menina: 'magrelo oval botao', princesa: 'ampulheta losango miudo', arao: 'barril retangular adunco ruga:1', escravo: 'varapau oval largo curta:1', capataz: 'armario queixudo quadrado curta:1',
    sacerdote: 'comum oval comprido', hur: 'tijolo largo batata', josue: 'atleta quadrado largo curta:1 bota:marrom', calebe: 'forte queixudo quadrado', balaao: 'barril triangular adunco', artesao: 'tijolo quadrado batata curta:1',
    raabe: 'ampulheta coracao arrebitado', espia1: 'varapau triangular pontudo curta:1', espia2: 'bolinha largo batata', debora: 'forte oval largo', baraque: 'atleta retangular botao curta:1', gideao: 'baixinho ovo botao curta:1', jefte: 'forte quadrado adunco', sansao: 'armario queixudo quadrado alto:1.04 curta:1', dalila: 'ampulheta coracao miudo', filisteu: 'armario pera batata curta:1 bota:marrom',
    noemi: 'curvado oval pontudo ruga:1', rute: 'comum oval botao', boaz: 'forte oval comprido', ana: 'pera triangular miudo', eli: 'barril pera batata ' + VELHO, samuel_menino: 'cabecudo - botao', samuel: 'alto longo comprido ruga:1',
    saul: 'atleta queixudo adunco alto:1.02', davi: 'comum coracao botao alto:.82 curta:1', davizinho: 'comum coracao botao alto:.82 curta:1', davi_rei: 'atleta coracao botao', golias: 'armario queixudo quadrado alto:1.42 curta:1 bota:#7C5A20', jonatas: 'alto oval botao', abigail: 'pera oval arrebitado', mefibosete: 'baixinho triangular comprido', absalao: 'alto losango comprido', nata: 'curvado longo adunco ruga:1', arauna: 'tijolo largo batata',
    // reis e profetas
    salomao: 'forte oval adunco', rainha_saba: 'esguia longo largo', mae1: 'baixinho oval botao', mae2: 'varapau triangular pontudo', acabe: 'bolinha pera batata', jezabel: 'esguia triangular pontudo', viuva: 'varapau oval comprido', elias: 'varapau longo adunco', eliseu: 'tijolo ovo batata', naama: 'atleta quadrado botao curta:1 bota:marrom', serva: 'magrelo oval botao', nabote: 'tijolo pera batata',
    rei: 'barril largo batata', joas: 'fofo - botao', josias: 'cabecudo oval botao', ezequias: 'alto retangular comprido', josafa: 'forte quadrado adunco', asa: 'comum losango largo', roboao: 'baixinho queixudo batata', senaqueribe: 'armario retangular adunco', jabez: 'comum coracao botao',
    isaias: 'alto longo comprido ruga:1', jeremias: 'varapau oval comprido', baruque: 'baixinho largo botao', ebede: 'atleta oval largo', ezequiel: 'tijolo retangular adunco', oleiro: 'barril largo batata curta:1', daniel: 'alto retangular comprido', sadraque: 'atleta oval botao', mesaque: 'varapau longo comprido', abede: 'baixinho largo largo', nabuco: 'armario quadrado adunco', belsazar: 'bolinha pera batata', dario: 'barril longo comprido', ciro: 'alto losango adunco',
    esdras: 'curvado ovo comprido ruga:1', neemias: 'forte retangular botao', ester: 'esguia oval miudo', assuero: 'barril quadrado quadrado', mardoqueu: 'tijolo largo batata ruga:1', hama: 'varapau triangular pontudo sobra:1.3', zorobabel: 'forte retangular batata', ageu: 'curvado longo batata ' + VELHO, zacarias: 'comum oval comprido',
    oseias: 'comum losango comprido', gomer: 'ampulheta coracao arrebitado', amos: 'tijolo quadrado batata curta:1', jonas: 'bolinha largo batata', joel: 'alto oval adunco', miqueias: 'varapau retangular comprido', habacuque: 'comum triangular pontudo', escriba: 'varapau ovo comprido', profeta: 'alto longo adunco ruga:1',
    // Novo Testamento
    maria: 'comum oval miudo', jose_nt: 'forte retangular botao', isabel: 'bolinha oval batata ruga:1', simeao: 'curvado longo comprido ' + VELHO, anjo: 'alto oval botao', miguel: 'atleta retangular botao', serafim: 'esguia losango miudo', pastor1: 'tijolo quadrado batata curta:1', pastor2: 'varapau oval comprido curta:1', pastor3: 'magrelo oval botao curta:1', mago1: 'curvado longo comprido ruga:1', mago2: 'alto oval largo', mago3: 'barril largo batata', herodes: 'barril pera adunco',
    jesus: 'alto oval comprido', jesus_vivo: 'alto oval comprido', jesus_rei: 'alto oval comprido', jesus_menino: 'magrelo oval botao', joao_batista: 'atleta triangular adunco curta:1',
    pedro: 'armario quadrado batata', andre: 'alto retangular botao', tiago: 'tijolo largo largo', joao: 'varapau oval botao', mateus: 'baixinho ovo batata', tome: 'comum losango pontudo', madalena: 'esguia coracao miudo', marta: 'pera oval botao', samaritana: 'ampulheta losango botao', samaritano: 'forte retangular comprido', viajante: 'varapau oval botao curta:1', zaqueu: 'bolinha largo batata alto:.78', nicodemos: 'curvado ovo adunco ruga:1', bartimeu: 'varapau triangular comprido', leproso: 'varapau oval botao', paralitico: 'comum pera botao', lazaro: 'alto oval comprido',
    filho: 'varapau coracao botao', pai: 'forte longo comprido ruga:1', irmao_velho: 'tijolo queixudo quadrado', semeador: 'comum retangular batata curta:1', soldado: 'atleta quadrado botao curta:1 bota:marrom', centuriao: 'armario retangular quadrado curta:1 bota:marrom', pilatos: 'barril retangular adunco', rico: 'bolinha largo batata',
    saulo: 'tijolo ovo adunco', paulo: 'tijolo ovo adunco', paulo_velho: 'curvado ovo adunco ' + VELHO, silas: 'alto oval largo', barnabe: 'barril largo batata', timoteo: 'varapau oval botao', lidia: 'pera losango miudo', estevao: 'comum oval botao', filipe: 'atleta retangular botao', etiope: 'alto longo largo', carcereiro: 'armario queixudo batata curta:1', ananias: 'varapau pera comprido', loide: 'bolinha oval batata ruga:1', eunice: 'comum coracao botao', timoteo_menino: 'fofo - botao curta:1', grego: 'alto ovo pontudo', agripa: 'barril quadrado adunco', filemom: 'tijolo largo batata', onesimo: 'magrelo oval botao curta:1', joao_velho: 'curvado oval botao ' + VELHO,
    // povo
    povo1: 'barril largo batata', povo2: 'comum coracao botao', povo3: 'atleta retangular largo curta:1', povo4: 'pera oval largo', povo5: 'cabecudo - botao curta:1', povo6: 'curvado longo adunco ruga:1', povo7: 'magrelo oval botao', povo8: 'tijolo quadrado batata', povo9: 'bolinha - batata ruga:1', povo10: 'varapau longo largo curta:1', menino: 'cabecudo - botao curta:1', menina: 'espichado oval botao', mulher: 'comum losango miudo', homem: 'forte retangular comprido', homem2: 'tijolo queixudo largo curta:1', moco: 'varapau coracao botao curta:1', moca: 'esguia oval miudo', noiva: 'ampulheta coracao miudo', noivo: 'alto retangular botao', idoso: 'curvado longo batata ' + VELHO, idosa: 'curvado queixudo adunco ' + VELHO, mae: 'pera oval botao', pobre: 'varapau longo comprido',
    ladrao: 'varapau triangular pontudo curta:1', trabalhador: 'armario quadrado largo curta:1', guarda: 'armario queixudo quadrado curta:1 bota:marrom', babilonio: 'atleta retangular adunco curta:1 bota:marrom', assirio: 'forte quadrado adunco curta:1 bota:marrom', egipcio: 'alto oval largo curta:1', baal1: 'varapau triangular pontudo', baal2: 'barril ovo batata', baal3: 'armario largo adunco', musica: 'ampulheta oval miudo', pescador: 'forte quadrado batata curta:1', atleta: 'atleta oval largo curta:1', construtor: 'tijolo largo batata curta:1',
    // a turma de hoje
    vovo: 'bolinha - batata ruga:1', vovozinho: 'curvado ovo batata ' + VELHO, papai: 'barril retangular botao', mamae: 'pera oval botao', menina_hoje: 'cabecudo - botao', menino_hoje: 'magrelo oval botao sardas:1 orelha:1.3', jovem_hoje: 'varapau longo largo', moca_hoje: 'ampulheta oval largo',
    dev: 'varapau longo comprido', devinha: 'baixinho oval botao', dev2: 'barril largo largo', gamer: 'magrelo triangular pontudo alto:.9 sardas:1', hacker: 'varapau triangular pontudo', designer: 'esguia coracao miudo', cientista: 'varapau ovo batata ruga:1', chefe: 'bolinha pera batata', chefa: 'ampulheta retangular largo', influencer: 'ampulheta losango arrebitado', entregador: 'atleta oval largo', engenheiro: 'tijolo quadrado batata', engenheira: 'forte oval largo',
    pastor: 'forte retangular comprido', pastora: 'comum oval botao', lider: 'atleta oval largo', musico: 'alto longo comprido', cantora: 'barril oval largo', jovem: 'varapau coracao botao', missionaria: 'comum coracao botao sardas:1', vovo_f: 'bolinha - batata ruga:1', vovo_m: 'curvado retangular batata ' + VELHO, professor: 'alto ovo largo', professora: 'varapau oval pontudo sardas:1', medica: 'esguia oval largo', medico: 'alto quadrado botao', estudante: 'baixinho oval botao', formando: 'alto retangular largo', cozinheira: 'barril largo batata', menino_tec: 'cabecudo oval botao', menina_tec: 'espichado oval miudo sardas:1', triste_hoje: 'varapau oval botao', ansiosa: 'comum coracao miudo',
    gutenberg: 'forte longo adunco', morse: 'alto longo comprido ruga:1', pascal: 'varapau longo adunco', ada: 'esguia oval miudo', mendel: 'bolinha largo batata', newton: 'varapau longo pontudo', marinheiro: 'armario quadrado batata', artaxerxes: 'forte retangular adunco', bezalel: 'atleta retangular largo curta:1', aoliabe: 'bolinha largo batata', rainha: 'esguia oval miudo', pastor_ovelhas: 'tijolo quadrado batata curta:1'
  };
  const veste = (nome, txt) => { // junta a forma à receita
    const r = receita(txt); if (r.corpo || r.rosto || r.mascote) return txt; let d = DE[nome];
    if (!d) { const h = hash(nome), pega = (L, k) => L[(h >>> k) % L.length], velho = r.cab === 'branco' || r.cab === 'cinza', hoje = ['camisa', 'terno', 'moletom', 'social', 'jaleco', 'vestido', 'saia', 'macacao', 'jaqueta', 'regata', 'polo'].includes(r.tipo);
      const corpo = 'cf'.includes(r.sexo) ? pega(['cabecudo', 'magrelo', 'fofo', 'espichado'], 1) : velho ? pega(['curvado', 'alto', 'barril', 'bolinha', 'varapau'], 1) : r.armadura ? pega(['atleta', 'armario', 'forte'], 1) : r.sexo === 'm' ? pega(['esguia', 'ampulheta', 'pera', 'comum', 'bolinha', 'alto', 'baixinho'], 1) : pega(['varapau', 'alto', 'atleta', 'forte', 'barril', 'tijolo', 'comum', 'baixinho', 'armario', 'bolinha'], 1);
      d = corpo + ' ' + pega(r.sexo === 'm' ? ['oval', 'coracao', 'losango', '-', 'longo'] : ['oval', 'longo', 'quadrado', 'retangular', 'triangular', 'pera', 'largo', 'ovo', 'losango', 'queixudo'], 7) + ' ' + pega(r.sexo === 'm' ? ['miudo', 'botao', 'arrebitado', 'largo'] : ['botao', 'batata', 'largo', 'comprido', 'pontudo', 'adunco', 'quadrado'], 13) + (velho ? ' ruga:1' : '') + (!hoje && r.sexo !== 'm' && h % 3 === 0 ? ' curta:1' : ''); }
    const [c, f, n, ...x] = d.split(' '); let base = txt; for (const q of x) base = base.replace(new RegExp(`(^|\\s)${q.split(':')[0]}:\\S+`), ''); return [base, c !== '-' && 'corpo:' + c, f !== '-' && 'rosto:' + f, 'nariz:' + n, ...x].filter(Boolean).join(' ');
  };
  for (const n of Object.keys(GENTE)) if (!/^david/.test(n) || n === 'davizinho') GENTE[n] = veste(n, GENTE[n]);
  Papel.daForma = veste; Papel.semForma = Object.keys(GENTE).filter(n => !DE[n] && !/^david/.test(n));
})();
