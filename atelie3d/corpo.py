"""O corpo inteiro do apresentador: roupas, braços de borracha, mãos e gestos.

O tronco e a roupa social seguem o personagem do site do David. Medidas: ombro em z = .50, cabeça em z = 2.0,
sola do sapato em z = CHAO. Nas posições, x positivo é sempre "para fora do corpo", nos dois lados.
"""
from kit import *  # noqa: F403

PI = math.pi
CHAO = -1.98
OMBRO = Vector((.72, .02, .48))
PELE, PELE2 = '#f6c3a2', '#e5ac8c'

ROUPAS = {
    'terno': dict(tecido='#6d86b3', lapela='#5a739f', camisa='#eef5ff', gravata='#45b0ee', calca='#5a6f98', sapato='#3a2a22', sola='#231a16'),
    'moletom': dict(tecido='#39406b', lapela='#4a5387', camisa='#f2efff', gravata='#8b5cf6', calca='#3b4a68', sapato='#f4f1fb', sola='#cfc7e6'),
    'camiseta': dict(tecido='#8b5cf6', lapela='#7a4be6', camisa='#ffffff', gravata='#ffc94d', calca='#33415f', sapato='#ffffff', sola='#d5cfe8'),
}


def _step(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _marca(chest, cor_letra, cor_cruz, z=.30, esc=1.0):
    """A marca do canal no peito: < cruz >."""
    k = mat(cor_letra, .5, .1, .1)
    ouro = mat(cor_cruz, .4, .3, .1)
    out = []
    for s in (-1, 1):
        pts = [(s * .17, z + .14), (s * .31, z), (s * .17, z - .14)]
        out.append(tube([chest.front(x * esc, z + (q - z) * esc, .012) for x, q in pts], .030 * esc, k))
    out.append(tube([chest.front(0, z + q * esc, .014) for q in (.17, .05, -.17)], .030 * esc, ouro))
    out.append(tube([chest.front(x * esc, z + .06 * esc, .014) for x in (-.095, 0, .095)], .030 * esc, ouro))
    return out


def tronco(roupa):
    """Tronco, pescoço, pernas e sapatos, já vestidos."""
    c = ROUPAS[roupa]
    pano = mat(c['tecido'], .72, .03, .05, sheen=.3)
    partes = [ball((0, .08, .10), (.80, .49, .86), pano), ball((-.58, .06, .48), (.32, .34, .32), pano), ball((.58, .06, .48), (.32, .34, .32), pano),
              ball((0, .10, .70), (.46, .36, .26), pano), ball((0, .07, -.50), (.66, .43, .34), pano)]
    torso = melt(partes, .045, 10)
    chest = Surface(torso)
    calca = mat(c['calca'], .78, .02, .05, sheen=.25)
    pele = mat(PELE2, .5, .12, .3)
    out = [torso, tube([(0, .06, .70), (0, .02, 1.25)], .285, pele, [1.02, .98])]

    pernas = melt([ball((0, .06, -.82), (.56, .38, .30), calca)] +
                  [tube([(s * .27, .05, -.80), (s * .30, .02, -1.25), (s * .31, .03, -1.74)], .245, calca, [1.05, .98, .92]) for s in (-1, 1)], .04, 8)
    out.append(pernas)
    couro, sola = mat(c['sapato'], .35 if roupa == 'terno' else .55, .5 if roupa == 'terno' else .2, .05), mat(c['sola'], .6, .1, 0)
    for s in (-1, 1):
        sap = melt([ball((s * .33, -.17, -1.84), (.215, .36, .155), couro), ball((s * .32, .05, -1.78), (.205, .22, .19), couro)], .03, 8)
        out += [sap, box((s * .33, -.12, -1.945), (.44, .80, .075), sola, .035)]
        if roupa != 'terno':
            branco = mat('#ffffff' if roupa == 'moletom' else '#8b5cf6', .5, .1, .1)
            for i in range(3):
                out.append(tube([(s * .33 - .10, -.17 - i * .09, -1.705 - i * .025), (s * .33, -.19 - i * .09, -1.685 - i * .028), (s * .33 + .10, -.17 - i * .09, -1.705 - i * .025)], .018, branco))

    if roupa == 'terno':
        camisa, seda = mat(c['camisa'], .6, .05, .1), mat(c['gravata'], .35, .35, .05, sheen=.3)
        top, end = .92, -.05
        out.append(drape(chest, lambda u, v: ((u * 2 - 1) * (.33 * (1 - v) + .02), top + (end - top) * v), .014, camisa, 20, 24))
        out.append(drape(chest, lambda u, v: ((u * 2 - 1) * (.052 + .06 * v), top - .10 + (end - top + .06) * v), .040, seda, 8, 24, .03))
        out.append(extrude(rounded([(-.074, .066), (.074, .066), (.036, -.066), (-.036, -.066)], .03), .13, seda, .05, (0, -.365, .868), (-.12, 0, 0)))
        lapela = mat(c['lapela'], .72, .03, .05, sheen=.3)
        for s in (-1, 1):
            def dobra(u, v, s=s):
                z = .73 + (end - .73) * v
                wide = .24 * (1 - _step(.55, 1, v)) + .02
                if .33 < v < .40:
                    wide -= .10
                return s * (.27 * (1 - v) + .015 + wide * u), z + .04 * u * (1 - v)
            out.append(drape(chest, dobra, .024, lapela, 10, 40, .028))
        for s in (-1, 1):
            def gola(u, v, s=s):
                a = .13 + .30 * v * (1 - u) ** 3 + (PI - .13) * u
                wide = .315 + .10 * v + .03 * v * (1 - u) ** 4
                z = 1.13 - .07 * (1 - u) ** 2 - v * (.15 + .13 * (1 - u) ** 5)
                return s * wide * math.sin(a), .04 - wide * .98 * math.cos(a), z
            out.append(sheet(gola, camisa, 36, 6, .03))
        # abertura do paletó, botões e lenço
        out.append(tube([chest.front(.0, z, .004) for z in (-.06, -.30, -.55, -.76)], .011, mat(c['lapela'], .7, 0, 0)))
        for z in (-.16, -.38):
            p = chest.front(.055, z, .02)
            out.append(puck(p, .034, .03, mat('#46597d', .4, .4, 0), .01, (PI / 2, 0, 0)))
    elif roupa == 'moletom':
        capuz = mat(c['lapela'], .75, .02, .05, sheen=.3)
        for s in (-1, 1):
            out.append(tube([(0, .34, 1.10), (s * .30, .22, 1.08), (s * .42, -.06, .98), (s * .30, -.33, .84), (s * .05, -.44, .70)], .105, capuz, [1.5, 1.5, 1.25, 1.0, .72]))
        out.append(ball((0, .42, .84), (.44, .20, .30), capuz))
        corda = mat('#f2efff', .6, .1, .1)
        for s in (-1, 1):
            p = [chest.front(s * .13, .66, .03), chest.front(s * .15, .50, .03), chest.front(s * .14, .30 + .04 * s, .03)]
            out += [tube(p, .017, corda), ball(p[-1], .028, mat('#ffc94d', .3, .5, 0), detail=3)]
        out.append(drape(chest, lambda u, v: ((u * 2 - 1) * (.30 + .12 * v), -.20 - .34 * v), .018, capuz, 24, 12, .03))
        out.append(tube([(math.sin(a) * .62, .07 - math.cos(a) * .40, -.72) for a in [2 * PI * i / 24 for i in range(25)]], .075, capuz))
        out += _marca(chest, '#f2efff', '#ffc94d', .10, .92)
    else:
        gola = mat(c['lapela'], .7, .03, .05, sheen=.2)
        out.append(tube([(math.sin(a) * .335, .05 - math.cos(a) * .345, .93 + .05 * math.cos(a) * -1) for a in [2 * PI * i / 24 for i in range(25)]], .045, gola))
        out += _marca(chest, '#ffffff', '#ffd45e', .20, 1.1)
    return out


# --- mãos ---------------------------------------------------------------------

def _dedo(x, modo, r=.050):
    if modo == 'reto':
        return [(x, -.08, .01), (x * 1.30, -.28, .02), (x * 1.55, -.44 + abs(x) * .55, .0)], [1, .98, .90]
    if modo == 'junto':
        return [(x, -.08, .01), (x * 1.02, -.28, .015), (x * .98, -.43 + abs(x) * .5, .0)], [1, .98, .90]
    if modo == 'leve':
        return [(x, -.08, .01), (x * 1.02, -.25, -.005), (x * .96, -.39 + abs(x) * .4, -.075)], [1, .98, .90]
    if modo == 'meio':
        return [(x, -.09, .01), (x * 1.05, -.25, .0), (x * 1.05, -.31, -.12), (x, -.27, -.20)], [1, 1, .95, .9]
    return [(x, -.09, .01), (x, -.215, -.01), (x, -.215, -.115), (x, -.10, -.135)], [1, 1.02, 1, .9]


GESTOS = {  # quais dedos ficam retos, do lado do polegar para fora; e o polegar
    'aberta': ('reto', 'reto', 'reto', 'reto', 'fora'), 'junta': ('junto',) * 4 + ('colado',), 'aponta': ('junto', 'fecha', 'fecha', 'fecha', 'dobra'),
    'dois': ('reto', 'reto', 'fecha', 'fecha', 'dobra'), 'tres': ('reto', 'reto', 'reto', 'fecha', 'dobra'), 'punho': ('fecha',) * 4 + ('dobra',),
    'joinha': ('fecha',) * 4 + ('alto',), 'segura': ('meio',) * 4 + ('fora',), 'solta': ('leve',) * 4 + ('colado',),
}


def mao(s, gesto, punho, dedos, palma):
    """Mão com os dedos na direção `dedos` e a palma virada para `palma`. s = -1 esquerda da tela, 1 direita."""
    pele = mat(PELE, .5, .12, .3)
    partes = [ball((0, 0, 0), (.165, .18, .105), pele)]
    g = GESTOS[gesto]
    xs = (-.122, -.042, .042, .122)
    for x, modo in zip(xs, g):
        pts, rr = _dedo(x * s, modo)  # o primeiro dedo é o do lado do polegar
        partes.append(tube(pts, .050, pele, rr))
    pol = {'fora': [(-s * .09, .04, 0), (-s * .23, -.05, .0), (-s * .29, -.17, .0)], 'colado': [(-s * .10, .05, -.02), (-s * .19, -.06, -.04), (-s * .19, -.19, -.06)],
           'dobra': [(-s * .10, .04, -.04), (-s * .13, -.10, -.13), (-s * .02, -.17, -.17)], 'alto': [(-s * .08, .02, 0), (-s * .22, -.01, .0), (-s * .37, .01, .0)]}[g[4]]
    partes.append(tube(pol, .056, pele, [1.05, 1, .95]))
    o = melt(partes, .016, 4)
    f, n = Vector(dedos).normalized(), Vector(palma)
    n = (n - f * n.dot(f)).normalized()
    m = Matrix((f.cross(n), -f, -n)).transposed().to_4x4()
    o.data.transform(Matrix.Scale(1.16, 4))
    o.data.transform(m)
    o.location = Vector(punho) + f * .19
    return o


# --- braços e gestos -------------------------------------------------------------

def L(cot, pun, gesto='aberta', dedos=(0, -1, 0), palma=(-1, 0, 0)):
    return dict(cot=cot, pun=pun, gesto=gesto, dedos=dedos, palma=palma)


SOLTO = L((1.03, -.02, .00), (1.05, -.27, -.50), 'solta', (-.08, -.22, -1), (-1, -.1, .1))
FALANDO = L((1.06, -.18, .02), (.70, -.72, .26), 'aberta', (-.10, -1, .30), (-1, .05, .25))
ABERTO = L((1.10, -.16, .06), (1.24, -.70, .32), 'aberta', (.45, -.80, .30), (-.25, -.15, 1))
BARRIGA = L((1.02, -.16, -.02), (.52, -.64, -.12), 'solta', (-.85, -.50, .05), (-.2, .9, -.3))
ALTO = L((1.14, -.18, .32), (1.18, -.44, .86), 'aponta', (0, -.08, 1), (-.25, -1, 0))

# nome: (esquerda da tela, direita da tela, onde fica o que ele segura)
POSES = {
    'neutro': (SOLTO, SOLTO, None),
    'fala1': (FALANDO, FALANDO, None),
    'fala2': (BARRIGA, ABERTO, None),
    'fala3': (ABERTO, BARRIGA, None),
    'fala4': (BARRIGA, L((1.10, -.20, .16), (1.00, -.76, .60), 'aponta', (-.05, -.30, 1), (-.6, -.7, 0)), None),
    'acena': (SOLTO, L((1.14, -.10, .30), (1.36, -.28, .86), 'aberta', (.12, -.04, 1), (0, -1, 0)), None),
    'aponta': (BARRIGA, L((1.16, -.12, .32), (1.66, -.36, .50), 'aponta', (1, -.16, .22), (0, -.35, -1)), None),
    'apontae': (L((1.16, -.12, .32), (1.66, -.36, .50), 'aponta', (1, -.16, .22), (0, -.35, -1)), BARRIGA, None),
    'cima': (BARRIGA, ALTO, None),
    'conta2': (BARRIGA, {**ALTO, 'gesto': 'dois'}, None),
    'conta3': (BARRIGA, {**ALTO, 'gesto': 'tres'}, None),
    'mostra': (ABERTO, ABERTO, None),
    'duvida': (L((1.04, -.16, .02), (1.42, -.44, .36), 'aberta', (.80, -.40, .42), (-.2, -.4, 1)),) * 2 + (None,),
    'ora': (L((.98, -.30, -.02), (.125, -.92, .30), 'junta', (-.02, -.28, 1), (-1, 0, 0)),) * 2 + (None,),
    'festa': (L((1.18, -.04, .72), (1.40, -.12, 1.28), 'aberta', (.16, -.04, 1), (0, -1, 0)),) * 2 + (None,),
    'segura': (L((1.02, -.28, -.04), (.60, -.84, .08), 'segura', (-.30, -.80, .35), (-.55, .15, .8)),) * 2 + ((0, -1.12, .22),),
    'oferece': (SOLTO, L((1.12, -.16, .06), (1.40, -.66, .30), 'aberta', (.50, -.85, .10), (0, .05, 1)), (1.53, -.88, .42)),
    'oferecee': (L((1.12, -.16, .06), (1.40, -.66, .30), 'aberta', (.50, -.85, .10), (0, .05, 1)), SOLTO, (-1.53, -.88, .42)),
    'joinha': (SOLTO, L((1.10, -.20, .08), (1.06, -.76, .42), 'joinha', (-.35, -1, 0), (-1, .35, 0)), None),
    'pensa': (L((1.00, -.24, -.04), (-.12, -.74, .00), 'solta', (-1, -.10, .05), (.1, 1, -.2)), L((.94, -.46, .00), (.40, -.86, .52), 'aponta', (-.30, .02, 1), (.2, 1, 0)), None),
    'cruza': (L((.98, -.30, .02), (-.16, -.90, .12), 'solta', (-1, .02, .10), (0, 1, -.1)), L((.98, -.28, -.04), (-.04, -.74, .00), 'solta', (-1, .0, .10), (0, 1, -.1)), None),
    'coracao': (SOLTO, L((1.00, -.26, .00), (.20, -.72, .30), 'junta', (-1, -.02, .16), (0, 1, 0)), None),
    'le': (L((1.02, -.28, -.06), (.62, -.86, .02), 'segura', (-.15, -.62, .75), (-.65, .35, .6)),) * 2 + ((0, -1.10, .34),),
    'celular': (SOLTO, L((1.02, -.28, .02), (.62, -.88, .30), 'segura', (-.10, -.25, 1), (-.45, 1, 0)), (.56, -1.10, .62)),
    'susto': (L((1.08, -.18, .34), (1.18, -.46, .84), 'aberta', (.14, -.10, 1), (0, -1, 0)),) * 2 + (None,),
}


def _v(s, p):
    return Vector((p[0] * s, p[1], p[2]))


def _mist(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def braco(s, l0, l1, k, roupa):
    """Um braço entre as posições l0 e l1 (k de 0 a 1): manga, punho da camisa e mão."""
    c = ROUPAS[roupa]
    cot, pun = _mist(l0['cot'], l1['cot'], k), _mist(l0['pun'], l1['pun'], k)
    ded = _mist(Vector(l0['dedos']).normalized(), Vector(l1['dedos']).normalized(), k)
    pal = _mist(Vector(l0['palma']).normalized(), Vector(l1['palma']).normalized(), k)
    if Vector(ded).length < .05:
        ded = (0, -1, 0)
    gesto = l1['gesto'] if k > .45 else l0['gesto']
    a, b, p = _v(s, OMBRO), _v(s, cot), _v(s, pun)
    pano = mat(c['tecido'], .72, .03, .05, sheen=.3)
    d1, d2 = (b - a), (p - b)
    pts = [a - d1 * .10, a.lerp(b, .45), b - d1.normalized() * .12, b + d2.normalized() * .12, b.lerp(p, .62), p]
    out = []
    if roupa == 'camiseta':
        pele = mat(PELE, .5, .12, .3)
        out.append(tube([a, a.lerp(b, .5), b - d1.normalized() * .10, b + d2.normalized() * .10, b.lerp(p, .6), p + d2.normalized() * .04], .150, pele, [1, 1, .98, .96, .90, .80]))
        out.append(melt([tube([a - d1 * .10, a.lerp(b, .40), a.lerp(b, .78)], .225, pano, [1.05, 1.03, 1.0])], .035, 6))
        fim = a.lerp(b, .80)
        q = d1.normalized().to_track_quat('Z', 'Y').to_euler()
        out.append(ring(fim, .205, .022, mat(c['lapela'], .7, .03, .05), q))
    else:
        out.append(melt([tube(pts, .200, pano, [1.10, 1.06, .97, .95, .90, .82])], .035, 6))
        d = d2.normalized()
        q = d.to_track_quat('Z', 'Y').to_euler()
        if roupa == 'terno':
            out.append(puck(p + d * .035, .158, .13, mat(c['camisa'], .6, .05, .1), .03, q))
        else:
            out.append(puck(p + d * .01, .168, .15, mat(c['lapela'], .75, .02, .05), .05, q))
        out.append(tube([p, p + d * .15], .10, mat(PELE, .5, .12, .3)))
    out.append(mao(s, gesto, p + d2.normalized() * .06, _v(s, ded), _v(s, pal)))
    return out


def bracos(pose, k, roupa, de='neutro'):
    e0, d0, _ = POSES[de]
    e1, d1, _ = POSES[pose]
    return [*braco(-1, e0, e1, k, roupa), *braco(1, d0, d1, k, roupa)]
