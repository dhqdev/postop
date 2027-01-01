"""O rosto do David, igual ao do site dele (sobre-mim), com bocas de falar e olhos que mudam de expressão."""
from kit import *  # noqa: F403

PI = math.pi


def _step(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


SKIN, BLUSH, HAIR = '#f6c3a2', '#f09c84', '#21150f'
FACE = None  # superfície do rosto, guardada por head() para as bocas


def _thin(o, triangles):
    """Tira o excesso de triângulos só das peças muito finas; a pele fica inteira, para não ganhar furinhos."""
    m = o.modifiers.new('d', 'DECIMATE')
    m.ratio = min(1, triangles / sum(len(p.vertices) - 2 for p in o.data.polygons))
    apply([o])
    return o


def _bump(p, c, r):
    """1 no centro `c`, caindo até 0 na distância `r`."""
    return max(0, 1 - (Vector(p) - Vector(c)).length / r) ** 1.5


def skull():
    """O rosto dele: testa alta, maçãs altas de quem sorri e maxilar que fecha no queixo."""
    clay = mat(SKIN)
    parts = [ball((0, .10, .30), (.74, .80, .68), clay), ball((0, -.09, -.12), (.68, .66, .70), clay),
             ball((0, -.17, -.48), (.52, .52, .38), clay), ball((0, -.40, -.76), (.30, .26, .20), clay)]
    for s in (-1, 1):
        parts += [ball((s * .37, -.08, -.42), (.24, .36, .28), clay), ball((s * .33, -.47, -.20), (.24, .20, .20), clay)]
    return melt(parts, .032, 34)


def _hairline(x):
    """Altura onde o cabelo começa na testa; as entradas sobem dos lados."""
    x = abs(x)
    return .66 + .06 * _step(.10, .42, x) - .26 * _step(.47, .67, x)


def _temple(z):
    """Até onde o cabelo dos lados vem para a frente, em y."""
    return -.50 + (.7 - z) * .38


def _side(p):
    """Quanto do lado da cabeça é cabelo raspado (degradê), de 0 a 1."""
    edge = _temple(p.z)
    return _step(edge - .05, edge + .09, p.y) * _step(-.22, .14, p.z) * _step(.40, .56, abs(p.x) + max(0, p.y))


def _mouth(x, z):
    """Distância até a pele limpa em volta da boca; negativa por dentro."""
    return ((abs(x) / .345) ** 2.5 + (abs(z + .572) / .188) ** 2.5) ** (1 / 2.5) - 1


def _goatee(x, z):
    """Cavanhaque: bigode que desce pelos cantos da boca e fecha no queixo. Positivo por dentro."""
    ax = abs(x)
    top = -.325 + .014 * math.exp(-((ax - .10) / .08) ** 2) - 1.1 * max(0, ax - .22) ** 1.6
    side = .405 - .17 * _step(-.62, -.96, z)
    return min(top - z, (side - ax), _mouth(x, z) * .22)


def head():
    base = skull()
    face = Surface(base)

    def tone(p):
        c = SKIN
        pink = max(_bump(p, (s * .42, -.62, -.20), .36) for s in (-1, 1)) * .34
        c = blend(c, BLUSH, pink)
        if p.y < .15:
            # barba por fazer no maxilar e em volta do cavanhaque
            jaw = _step(-.26, -.52, p.z) * _step(.10, -.05, p.y)
            c = blend(c, '#cf9d82', jaw * .34 * _step(-.25, .1, _mouth(p.x, p.z)))
            if p.y < -.12:
                c = blend(c, '#4f382d', _step(-.01, .035, _goatee(p.x, p.z)) * .8)
        fade = _side(p)
        c = blend(blend(c, '#6e4a37', fade * 2), '#1a1310', fade * 2 - 1)
        top = _step(-.03, .05, p.z - _hairline(p.x)) if p.y < 0 else _step(-.45, .05, p.z)
        return blend(c, '#1a1310', top * _step(-.05, .35, p.z - .15))
    paint(base, tone)
    base.data.materials.clear()
    base.data.materials.append(painted(.58, .0, .3))
    parts = [base]
    skin = mat(SKIN, .5, .12, .3)
    rosy = mat('#eeac8d', .5, .12, .35)

    # nariz
    parts.append(melt([tube([(0, -.665, .10), (0, -.745, -.04), (0, -.80, -.14)], .078, skin, [.45, .8, 1]), ball((0, -.815, -.165), (.108, .098, .088), skin),
                       ball((-.088, -.745, -.19), (.066, .078, .054), skin), ball((.088, -.745, -.19), (.066, .078, .054), skin)], .016, 9, skin))
    # orelhas à mostra
    for s in (-1, 1):
        ear = melt([ball((0, 0, 0), (.045, .10, .155), rosy), ring((0, .01, .01), .105, .030, rosy, (0, PI / 2, 0), (1.45, 1, 1)),
                    ball((-s * .05, -.02, -.02), (.07, .08, .14), rosy)], .018, 5, rosy)
        ear.rotation_euler = (.12, s * .14, s * -.42)
        ear.location = (s * .755, .05, -.10)
        parts.append(ear)

    # cabelo curto, com volume só em cima
    dark = mat(HAIR, .58, .05, .0)

    def edges(p):
        """Distância até a linha da frente (testa e têmporas) e até o degradê de baixo."""
        front = max(p.z - _hairline(p.x), p.y - _temple(p.z) - .03)
        return front, p.z - (.31 - .16 * _step(.0, .7, p.y))

    def k_of(p):
        return min(edges(p))

    def hair(d):
        p = face.out(d)
        front, side = edges(p)
        k = _step(0, .12, front) * (.08 + .92 * _step(.04, .48, side))
        top = _step(.30, .80, p.z)
        quiff = _step(.45, .85, p.z) * _step(.25, -.45, p.y)
        lock = math.sin((p.x * 1.0 + p.y * .55) * 17 + 1.5 * math.sin(p.y * 4)) * .5 + .5
        g = -.010 + .012 * _step(0, .03, front) * _step(.0, .10, side) + (.045 + .06 * top + .055 * quiff) * (.84 + .16 * lock) * k
        q = p + Vector(d) * g
        q.x += .05 * quiff * k
        q.y -= .03 * quiff * k
        return q
    crown = shape(hair, dark, detail=7, keep=lambda d: k_of(face.out(d)) > -.022)
    m = crown.modifiers.new('s', 'SMOOTH')
    m.factor, m.iterations = .5, 6
    apply([crown])
    parts.append(_thin(crown, 8500))

    # cavanhaque
    fuzz = mat('#2a1c16', .78, .0, .0)

    def mask(d):
        p = face.out(d)
        return _goatee(p.x, p.z) if p.y < -.10 else -1

    def beard(d):
        return face.out(d, -.014 + .036 * _step(-.016, .05, mask(d)))
    goat = shape(beard, fuzz, detail=7, keep=lambda d: d.z < 0 and d.y < 0 and mask(d) > -.035)
    m = goat.modifiers.new('s', 'SMOOTH')
    m.factor, m.iterations = .5, 9
    apply([goat])
    parts.append(_thin(goat, 7000))

    global FACE
    FACE = face
    h = join(parts, 'david_head')

    brow = mat('#241914', .65, .08, .05)
    out = [h]
    for s, side in ((-1, 'l'), (1, 'r')):
        out += _eye(face, s, side)
        # sobrancelhas grossas, mais cheias perto do nariz
        pts = [(s * .150, .306), (s * .26, .328), (s * .40, .322), (s * .550, .246)]
        b = tube([face.front(x, z, .010) for x, z in pts], .036, brow, [.80, 1.12, 1, .35])
        b.name = 'david_brow_' + side
        out.append(pivot(b, face.front(s * .34, .27)))
    return out


def _eye(face, s, side):
    """Olho castanho com pálpebras. O globo gira para olhar; a pálpebra de cima gira para piscar."""
    r = .196
    at = face.front(s * .300, .045) + Vector((0, r * .70, 0))
    turn = Matrix.Rotation(s * .16, 4, 'Z')

    globe = ball((0, 0, 0), r, mat('#fffaf5', .12, .9, .05), detail=4)
    pieces = [globe]
    for angle, k, color in ((.68, 1.008, '#2b1710'), (.61, 1.018, '#7a4a29'), (.36, 1.028, '#0f0a08')):
        disc = [(r * k * math.sin(angle * i / 6), r * k * math.cos(angle * i / 6)) for i in range(7)]
        pieces.append(lathe(disc[::-1], mat(color, .1, 1, 0), rot=(PI / 2, 0, 0), steps=40))
    white = mat('#ffffff', .3, 0, 0, glow=.9)
    # os reflexos ficam rentes ao olho, para a pálpebra passar por cima deles
    for x, z, size in ((-.052, .064, .036), (.052, -.052, .0155)):
        d = Vector((x, -math.sqrt(r * r - x * x - z * z), z)).normalized()
        pieces.append(ball(d * r * 1.034, (size, .004, size * 1.06), white, d.to_track_quat('-Y', 'Z').to_euler(), detail=3))
    e = join(pieces, 'david_eye_' + side)
    e.location = at

    def lid(lo, hi, k, color):
        """Casca entre dois ângulos, medidos da frente (0) para cima."""
        def ok(d):
            return lo < math.atan2(d.z, -d.y) < hi
        return shape(lambda d: Vector(d) * r * k, mat(color, .5, .1, .3), detail=5, keep=ok)

    def rim(angle, k, t, color):
        pts = [(math.cos(a) * r * k, -math.sin(a) * r * k * math.cos(angle), math.sin(a) * r * k * math.sin(angle)) for a in [PI * i / 12 for i in range(13)]]
        return tube(pts, t, mat(color, .5, .1, .1), [.5] + [1] * 11 + [.5])
    top = join([lid(.80, 2.9, 1.072, '#ecb192'), rim(.80, 1.066, .017, '#22140f')], 'david_lid_' + side)
    under = join([lid(-2.9, -.60, 1.045, '#efb797'), rim(-.60, 1.035, .006, '#e2a88c')], 'david_under_' + side)
    for o in (top, under):
        o.data.transform(turn)
        o.location = at
    return [e, top, under]


# --- bocas ------------------------------------------------------------------
# meia largura, altura do lábio de cima no meio, curva dele, altura do lábio de baixo no meio
FORMAS = {
    'sorriso': (.328, -.432, .42, -.575),
    'a': (.235, -.432, .55, -.700),
    'e': (.285, -.436, .46, -.606),
    'i': (.262, -.450, .40, -.548),
}
LINHAS = {'fechada': (.262, -.512, .62), 'reta': (.190, -.500, .10), 'triste': (.205, -.462, -.72)}


def boca(forma):
    """Uma boca pronta, colada no rosto. Precisa de head() antes."""
    lip, cima = mat('#dd9a86', .5, .15, .25), mat('#a8614f', .5, .15, .2)
    escuro, dente, lingua = mat('#5b1f22', .45, .2, .05), mat('#ffffff', .22, .7, .1), mat('#e4706c', .45, .3, .3)
    f = FACE
    if forma in LINHAS:
        w, z0, k = LINHAS[forma]
        xs = [i / 8 * 2 - 1 for i in range(9)]
        pts = [f.front(x * w, z0 + k * (x * w) ** 2, .004) for x in xs]
        baixo = [f.front(x * w * .62, z0 - .052 + k * .8 * (x * w * .62) ** 2, .002) for x in xs]
        return join([tube(pts, .017, mat('#8d4a3d', .5, .15, .2), [.35, .8, 1, 1.05, 1.05, 1.05, 1, .8, .35]),
                     tube(baixo, .020, lip, [.3, .6, .9, 1.1, 1.15, 1.1, .9, .6, .3])], 'boca_' + forma)
    if forma == 'o':
        cx, r, h = -.560, .118, .128
        anel = [(r * math.cos(a), cx + h * math.sin(a)) for a in (2 * PI * i / 20 for i in range(21))]
        fundo = drape(f, lambda u, v: (r * v * math.cos(u * 2 * PI), cx + h * v * math.sin(u * 2 * PI)), .005, escuro, 36, 8)
        lg = drape(f, lambda u, v: (r * .62 * v * math.cos(u * 2 * PI), cx - h * .42 + h * .42 * v * math.sin(u * 2 * PI)), .009, lingua, 30, 6)
        return join([fundo, lg, tube([f.front(x, z, .004) for x, z in anel], .021, lip)], 'boca_o')
    w, z0, k0, z1 = FORMAS[forma]
    k1 = k0 + (z0 - z1) / (w * w)

    def up(x):
        return z0 + k0 * x * x

    def low(x):
        return min(up(x), z1 + k1 * x * x)
    partes = []
    x = lambda u: (u * 2 - 1) * w  # noqa: E731
    if forma == 'sorriso':
        partes.append(drape(f, lambda u, v: (x(u), up(x(u)) * (1 - v) + low(x(u)) * v), .006, dente, 44, 8))
    else:
        partes.append(drape(f, lambda u, v: (x(u), up(x(u)) * (1 - v) + low(x(u)) * v), .004, escuro, 44, 10))
        alt = .062 if forma == 'a' else .056
        partes.append(drape(f, lambda u, v: (x(u) * .93, up(x(u) * .93) - v * min(alt, up(x(u) * .93) - low(x(u) * .93))), .010, dente, 40, 5))
        t = .62
        partes.append(drape(f, lambda u, v: (x(u) * t, low(x(u) * t) + v * min(.105 if forma == 'a' else .045, (up(x(u) * t) - low(x(u) * t)) * .5)
                                             * (1 - (u * 2 - 1) ** 2) ** .5), .008, lingua, 30, 6))
    xs = [i / 8 * 2 - 1 for i in range(9)]
    partes.append(tube([f.front(q * w * .985, up(q * w * .985) + .006, .003) for q in xs], .014, cima, [.4, .7, .9, 1, .9, 1, .9, .7, .4]))
    partes.append(tube([f.front(q * w * .97, low(q * w * .97) - .014, .002) for q in xs], .021, lip, [.35, .6, .9, 1.1, 1.15, 1.1, .9, .6, .35]))
    return join(partes, 'boca_' + forma)


BOCAS = ['sorriso', 'fechada', 'a', 'e', 'i', 'o', 'reta', 'triste']
FECHA = 1.36  # quanto a pálpebra de cima gira até encostar na de baixo
# olhar (giro x, giro y), pálpebra de cima, pálpebra de baixo, sobrancelha (altura, inclinação para dentro)
OLHOS = {
    'aberto': ((0, 0), 0, 0, (0, 0)),
    'meio': ((.04, 0), .62, 0, (-.004, 0)),
    'fechado': ((.10, 0), FECHA, 0, (-.012, 0)),
    'alegre': ((0, 0), .16, -.20, (.045, 0)),
    'surpreso': ((0, 0), -.20, .12, (.095, 0)),
    'serio': ((0, 0), .22, -.06, (-.030, .20)),
    'triste': ((.03, 0), .30, 0, (.030, -.30)),
    'cima': ((-.24, .10), -.10, 0, (.050, 0)),
    'esquerda': ((0, -.34), 0, 0, (.012, 0)),
    'direita': ((0, .34), 0, 0, (.012, 0)),
    'baixo': ((.24, 0), .34, 0, (0, 0)),
}
