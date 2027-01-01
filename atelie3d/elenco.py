"""O elenco em 3D: gente da Bíblia e gente de hoje, bonecos de vinil do mesmo estilo dos objetos.

Cada personagem é uma receita em ELENCO. `boneco(nome)` monta tudo que não se mexe; `bracos` e `rosto` são trocados a cada foto.
"""
from formas import DADOS, Forma
from kit import *  # noqa: F403

PI = math.pi
PELE = {1: '#f7cdb0', 2: '#eeb78f', 3: '#cf9068', 4: '#9c6242', 5: '#70452f'}
FRUTA = {1: '#f2a68e', 2: '#e2946f', 3: '#b5704c', 4: '#834b31', 5: '#5a3322'}  # o tom da orelha e do nariz
ZC = 1.46          # centro da cabeça
OURO = '#ffc233'


def _step(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def V(cor, rough=.42, coat=.4, sss=.14, **k):
    return mat(cor, rough, coat, sss, **k)


def pano(cor):
    return mat(cor, .72, .08, .12, sheen=.25)


def sobe(objs, dz=ZC):
    for o in objs:
        o.location.z += dz
    return objs


# --- cabeça ---------------------------------------------------------------------

class Cabeca:
    def __init__(self, r):
        self.r = r
        self.pele = mat(r.get('sombra', PELE[r.get('pele', 2)]), .5, .14, .3)
        self.rosa = mat(r.get('sombra', FRUTA[r.get('pele', 2)]), .5, .14, .3)
        base = melt([ball((0, 0, .04), (.52, .47, .48), self.pele), ball((0, -.05, -.16), (.455, .41, .35), self.pele)], .035, 14)
        self.face = Surface(base)
        self.pecas = [base]
        for s in (-1, 1):
            oe = r.get('orelha', 1)
            self.pecas.append(melt([ball((s * (.505 + .03 * (oe - 1)), .03, -.03), (.062 * oe, .10 * oe, .125 * oe), self.rosa)], .025, 3))
        self.pecas.append(self.nariz(r.get('nariz', 'botao')))
        self.cor_cabelo = r.get('cabelo', ('curto', '#3a2418'))[1]

    def nariz(self, tipo):
        y = self.face.front(0, -.10).y
        B = {
            'botao': [((0, -.012, -.10), (.062, .052, .050))],
            'miudo': [((0, -.006, -.11), (.046, .042, .038))],
            'batata': [((0, -.045, -.10), (.105, .088, .085))],
            'largo': [((0, -.030, -.11), (.066, .060, .052)), ((-.062, -.010, -.118), (.046, .044, .038)), ((.062, -.010, -.118), (.046, .044, .038))],
            'comprido': [((0, .012, .02), (.032, .040, .07)), ((0, -.018, -.06), (.042, .052, .075)), ((0, -.050, -.135), (.062, .062, .052))],
            'pontudo': [((0, .010, .00), (.030, .036, .06)), ((0, -.030, -.07), (.042, .055, .060)), ((0, -.085, -.125), (.042, .060, .036))],
            'adunco': [((0, .008, .03), (.034, .040, .06)), ((0, -.040, -.03), (.046, .058, .060)), ((0, -.060, -.11), (.052, .056, .055)), ((0, -.066, -.168), (.036, .036, .034))],
            'arrebitado': [((0, -.005, -.07), (.040, .040, .045)), ((0, -.034, -.095), (.052, .050, .040))],
            'quadrado': [((0, .006, -.01), (.046, .042, .06)), ((0, -.030, -.10), (.082, .062, .062))],
            'gota': [((0, .010, .00), (.030, .036, .06)), ((0, -.030, -.10), (.064, .060, .058))],
        }[tipo]
        return melt([ball((x, y + dy, z), tam, self.rosa, detail=3) for (x, dy, z), tam in B], .016, 4)

    # --- cabelo

    def _linha(self, p, nuca):
        frente = p.z - (.265 - .34 * max(0, abs(p.x) - .20) ** 1.4)
        lado = p.y - (-.13 + (.26 - p.z) * .34)
        return min(max(frente, lado), (p.z - nuca) * 1.5)

    def touca(self, m, cresce=.055, nuca=-.26, fofo=.0, linha=None, det=6):
        linha = linha or self._linha

        def f(d):
            p = self.face.out(d)
            k = _step(-.01, .10, linha(p, nuca))
            onda = fofo * (math.sin(p.x * 21 + p.z * 9) * math.sin(p.y * 19 + p.z * 13))
            return p + Vector(d) * (-.012 + (cresce + .03 * _step(.1, .5, p.z) + onda) * k)
        o = shape(f, m, detail=det, keep=lambda d: linha(self.face.out(d), nuca) > -.02)
        s = o.modifiers.new('s', 'SMOOTH')
        s.factor, s.iterations = .5, 5
        apply([o])
        return o

    def cabelo(self):
        estilo, cor = self.r.get('cabelo', ('curto', '#3a2418'))
        m = V(cor, .55, .15, .02)
        t = self.r.get('cabeca')
        t = t[0] if isinstance(t, tuple) else t
        if t in ('capacete', 'turbante', 'capuz', 'pano', 'veu', 'nemes'):
            estilo = 'baixo' if estilo != 'careca' else estilo
        if t in ('bone', 'obra', 'palha', 'boina', 'capelo') and estilo == 'curto':
            estilo = 'baixo'
        if t == 'veu':
            # só a franja aparece por baixo do véu
            return [melt([ball((x, -.415 + abs(x) * .34, .26 - abs(x) * .30), (.13, .07, .075), m, (0, x * 1.4, 0)) for x in (-.33, -.17, 0, .17, .33)], .025, 4)]
        if estilo == 'calvo':
            def linha(p, nuca):
                return min(p.y - (-.05 + (.1 - p.z) * .3), p.z - nuca, .12 - p.z)
            return [self.touca(m, .05, -.28, .012, linha)]
        if estilo == 'careca':
            return []
        out = [self.touca(m, .062, -.42 if estilo in ('longo', 'bob', 'rabo') else -.24, .016 if estilo == 'curto' else 0)]
        if estilo == 'curto':
            out.append(melt([ball((x, -.33 + abs(x) * .3, .43 - abs(x) * .22), (.15, .15, .10), m, (0, x * 1.6, 0)) for x in (-.24, -.05, .16, .30)], .03, 5))
        if estilo in ('longo', 'bob') and t not in ('coroa', 'obra', 'palha', 'boina', 'capelo'):
            # risca no meio, com as mechas caindo dos dois lados
            out.append(melt([tube([(s * .03, -.26, .545), (s * .24, -.385, .43), (s * .43, -.27, .20), (s * .525, -.07, -.10)], .092, m, [.75, 1.1, 1.05, .9]) for s in (-1, 1)], .026, 5))
        if estilo in ('longo', 'bob'):
            z = -.78 if estilo == 'longo' else -.38
            cachos = [tube([(s * .43, .00, .20), (s * .545, .02, -.10), (s * .52, .03, (z - .1) / 2), (s * (.44 if estilo == 'longo' else .47), -.02, z)], .125, m, [.9, 1.05, 1.1, .7]) for s in (-1, 1)]
            atras = [ball((0, .20, -.12), (.50, .30, .46), m)] + ([ball((0, .24, -.46), (.43, .22, .34), m)] if estilo == 'longo' else [])
            out.append(melt(cachos + atras, .035, 7))
        if estilo == 'cachos':
            pts = []
            for i in range(74):
                t, a = math.acos(1 - 2 * (i + .5) / 74), i * 2.399963
                d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
                p = self.face.out(d)
                if self._linha(p, -.24) > .03:
                    pts.append(ball(p + d * .04, .118, m, detail=3))
            out.append(melt(pts, .028, 3))
        if estilo == 'coque':
            out += [ball((0, .06, .66), (.20, .19, .17), m), ring((0, .05, .55), .13, .03, V('#7c5cff'), (0, 0, 0))]
        if estilo == 'rabo':
            # rabo de cavalo alto, aparecendo ao lado da cabeça, com elástico colorido
            if t is None:
                fio, elastico = [(.16, .20, .50), (.46, .26, .60), (.72, .24, .34), (.76, .20, -.02), (.66, .16, -.30)], (.30, .22, .575)
            else:  # por baixo do capacete
                fio, elastico = [(.34, .30, .02), (.58, .26, .04), (.72, .22, -.14), (.70, .18, -.36), (.60, .14, -.58)], (.50, .27, .035)
            out += [melt([tube(fio, .135, m, [.8, 1.05, 1.2, 1.05, .35])], .035, 6), ring(elastico, .105, .040, V('#ff6a55', .5, .2, .05), (0, 1.15 if t is None else 1.5, 0))]
        if estilo == 'chiquinha':
            for s in (-1, 1):
                out += [melt([tube([(s * .46, .02, .30), (s * .66, .02, .22), (s * .76, .00, -.04), (s * .68, -.02, -.34)], .135, m, [.7, 1.1, 1.15, .35])], .035, 6), ring((s * .545, .02, .275), .10, .038, V('#ff6a55', .5, .2, .05), (0, s * 1.25, 0))]
        if estilo in ('franja', 'rabo', 'chiquinha') and t is None:
            out.append(melt([ball((x, -.40 + abs(x) * .34, .27 - abs(x) * .06), (.13, .09, .13), m, (0, x, 0)) for x in (-.32, -.17, 0, .17, .32)], .03, 4))
        return out

    def barba(self):
        if 'barba' not in self.r:
            return []
        tipo, cor = self.r['barba']
        m = V(cor, .66, .05, .02)
        b = []
        for i in range(9):
            a = math.radians(-78 + i * 19.5)
            d = Vector((math.sin(a), -math.cos(a), -.72 - .16 * math.cos(a)))
            b.append(ball(self.face.out(d, -.01), .115 + .02 * math.cos(a), m, detail=3))
        b += [ball(self.face.out(Vector((math.sin(a), -math.cos(a), -1.5)), -.02), .13, m, detail=3) for a in (-.8, -.3, .3, .8)]
        if tipo in ('media', 'longa'):
            b += [ball((0, -.38, -.52), (.25, .15, .17), m), ball((0, -.38, -.62), (.17, .12, .14), m)]
        if tipo == 'longa':
            b += [ball((0, -.41, -.74), (.17, .115, .16), m), ball((0, -.42, -.90), (.105, .08, .13), m)]
        out = [melt(b, .026, 4)]
        y = self.face.front(0, -.165).y
        out.append(melt([ball((s * .085, y - .012 + .02, -.168), (.095, .045, .036), m, (0, s * .30, 0)) for s in (-1, 1)], .018, 3))
        return out

    # --- chapéus e afins

    def chapeu(self):
        t = self.r.get('cabeca')
        if not t:
            return []
        tipo, *cores = t if isinstance(t, tuple) else (t,)
        c1 = cores[0] if cores else OURO
        c2 = cores[1] if len(cores) > 1 else '#c1744a'
        if tipo == 'coroa':
            n = 7

            def faixa(u, v):
                a = 2 * PI * u - PI / 2
                h = .12 + .17 * (abs(((u * n) % 1) - .5) * 2)
                q = .445 + .05 * v
                return (math.cos(a) * q, math.sin(a) * q * .92, .335 + h * v)
            m = V(OURO, .25, .6, .08)
            return [sheet(faixa, m, n * 14, 6, .05), ring((0, 0, .35), .455, .036, V('#ffd66b', .25, .6, .08), (0, 0, 0), (1, .92, 1)), *[ball((math.cos(2 * PI * i / n - PI / 2) * .505, math.sin(2 * PI * i / n - PI / 2) * .465, .645), .042, V('#ffd66b', .25, .6, .08), detail=3) for i in range(n)],
                    *[ball((math.sin(a) * .487, -math.cos(a) * .45, .415), (.045, .035, .045), V(k, .1, 1, 0), detail=3) for a, k in ((0, '#ff4f68'), (-.8, '#4f9dff'), (.8, '#4f9dff'))]]
        if tipo in ('pano', 'veu', 'capuz'):
            m = pano(c1)

            def linha(p, nuca):
                frente = p.z - ((.235 if tipo != 'capuz' else .29) - .20 * abs(p.x))
                return max(frente, p.y - (-.20 if tipo != 'capuz' else -.27))
            cap = self.touca(m, .105 if tipo != 'capuz' else .13, -9, 0, linha)
            queda = melt([tube([(s * .50, -.05, .12), (s * .585, -.05, -.14), (s * .56, -.10, -.44), (s * .46, -.20, -.62)], .115, m, [.7, 1, 1.1, .8]) for s in (-1, 1)] + [ball((0, .20, -.16), (.545, .33, .44), m), ball((0, .22, -.44), (.52, .27, .26), m)], .035, 8)
            out = [cap, queda]
            if tipo == 'pano':
                out += [ring((0, .01, .27 + dz), .545, .036, V(c2, .5, .2, .05), (.10, 0, 0), (1, .95, 1)) for dz in (0, .065)]
            return out
        if tipo == 'turbante':
            m, m2 = pano(c1), pano(c2)
            return [self.touca(m, .07, .20), *[ring((0, .01, .30 + i * .075), .50 - i * .055, .078, m if i % 2 == 0 else m2, (.16, .10 * (-1) ** i, 0), (1, .94, 1)) for i in range(4)], ball((0, .02, .60), (.20, .19, .10), m)]
        if tipo == 'capacete':
            m = V(c1, .28, .6, .04, metal=.25)

            def linha(p, nuca):
                return max(p.z - .20, min(p.y + .10, p.z + .34))
            cr = V(c2, .55, .2, .08)
            return [self.touca(m, .085, -9, 0, linha), ring((0, .0, .235), .565, .036, V('#ffd66b', .25, .6, .08), (.06, 0, 0), (1, .93, 1)), *[tube([(0, -.55 * math.cos(a), .06 + .56 * math.sin(a)), (0, -.72 * math.cos(a), .10 + .80 * math.sin(a))], .072, cr, [1, .9]) for a in [PI * (.30 + .56 * i / 10) for i in range(11)]]]
        if tipo == 'bone':
            m = V(c1, .55, .2, .1)
            aba = shape(lambda d: (d.x * .40, d.y * .34, d.z * .035 - .10 * d.x * d.x), m, (0, -.60, .275), (.16, 0, 0))
            return [self.touca(m, .075, .21, 0, lambda p, n: p.z - .23), aba, ball((0, 0, .60), .04, m), *cruzinha(0, -.565, .40, .15, V('#ffffff', .4, .3, 0))]
        if tipo == 'headset':
            m, a = V('#1d2036', .35, .6, .02), V(c1, .4, .4, .1)
            q = [(math.sin(t) * .60, .03, math.cos(t) * .60 + .0) for t in [math.radians(-86 + 172 * i / 10) for i in range(11)]]
            return [tube(q, .042, m), *[puck((s * .585, .02, -.02), .155, .12, m, .05, (0, PI / 2, 0)) for s in (-1, 1)], *[puck((s * .65, .02, -.02), .09, .03, a, .012, (0, PI / 2, 0)) for s in (-1, 1)], tube([(-.60, -.06, -.10), (-.56, -.34, -.26), (-.34, -.50, -.29)], .018, m), ball((-.30, -.51, -.29), .042, m)]
        if tipo == 'aureola':
            return [ring((0, .04, .80), .30, .036, mat('#ffe27a', .3, .3, 0, glow=1.6), (.16, 0, 0))]
        if tipo == 'nemes':
            m, o = V('#2f6fd6', .4, .5, .05), V(OURO, .28, .6, .06)

            def linha(p, nuca):
                return max(p.z - (.22 - .1 * abs(p.x)), p.y + .19)
            aba = [melt([tube([(s * .46, -.06, .22), (s * .66, -.05, -.06), (s * .62, -.12, -.46), (s * .40, -.28, -.70)], .13, o, [.7, 1.1, 1.1, .7])], .035, 6) for s in (-1, 1)]
            return [self.touca(o, .10, -9, 0, linha), *aba, *[ring((0, .0, z), q, .026, m, (.12, 0, 0), (1, .94, 1)) for z, q in ((.27, .575), (.40, .50), (.51, .40))], *[ring((s * .635, -.075, z), .135, .026, m, (.1, 0, 0)) for s in (-1, 1) for z in (-.02, -.18, -.34)], ball((0, -.56, .38), (.05, .06, .09), m)]
        if tipo == 'obra':
            m = V(c1, .3, .6, .05)
            aba = shape(lambda d: (d.x * .66, d.y * .68, d.z * .04), m, (0, -.06, .235), (.08, 0, 0))
            return [self.touca(m, .125, .22, 0, lambda p, n: p.z - .22), aba, *[tube([(x, -.02 - .61 * math.cos(a), .20 + .48 * math.sin(a)) for a in [PI * (.10 + .8 * i / 10) for i in range(11)]], .034, m) for x in (-.13, 0, .13)]]
        if tipo == 'palha':
            m = pano(c1)
            aba = shape(lambda d: (d.x * .84, d.y * .80, d.z * .035 - .07 * (d.x * d.x + d.y * d.y)), m, (0, -.02, .315), (.10, 0, 0))
            return [self.touca(m, .10, .25, 0, lambda p, n: p.z - .25), aba, ring((0, -.01, .365), .54, .036, pano(c2), (.08, 0, 0), (1, .94, 1))]
        if tipo == 'boina':
            m = pano(c1)
            return [self.touca(m, .075, .23, 0, lambda p, n: p.z - .23), shape(lambda d: (d.x * .66, d.y * .60, d.z * .16), m, (.05, .03, .50), (.12, .12, 0)), ball((.03, .02, .67), .045, m)]
        if tipo == 'capelo':
            m, o = pano('#232a4a'), V(OURO, .35, .5, .05)
            return [self.touca(m, .075, .24, 0, lambda p, n: p.z - .24), box((0, 0, .635), (.98, .98, .05), m, .016, (.10, 0, PI / 4)), ball((0, -.01, .68), .042, o), tube([(0, -.01, .69), (.28, -.24, .70), (.45, -.38, .66), (.47, -.40, .40)], .017, o), tube([(.47, -.40, .43), (.47, -.405, .25)], .036, o, [.6, 1.2])]
        raise ValueError(tipo)

    def oculos(self):
        if 'oculos' not in self.r:
            return []
        m = V(self.r['oculos'], .3, .6, 0)
        out = []
        for s in (-1, 1):
            p = self.face.front(s * .185, .02)
            out += [ring((p.x, p.y - .075, .02), .122, .018, m, (PI / 2, 0, s * .30)), tube([(s * .30, p.y - .03, .03), (s * .50, -.05, .04)], .014, m)]
        return [*out, tube([(-.07, self.face.front(0, .03).y - .075, .04), (0, self.face.front(0, .03).y - .09, .055), (.07, self.face.front(0, .03).y - .075, .04)], .016, m)]

    # --- o que muda de foto para foto

    def rosto(self, cara):
        """olhos + sobrancelhas + boca. Caras: normal, pisca, fala, triste."""
        f, out = self.face, []
        tinta = mat(INK, .3, .4, 0)
        sob = V(self.r.get('sob', self.cor_cabelo if self.cor_cabelo.lower() not in ('#ffffff',) else '#d9d4e2'), .6, .1, 0)
        for s in (-1, 1):
            x = s * .185
            p = f.front(x, .02)
            if self.r.get('olhos') == 'maus':
                out.append(ball((x, p.y - .012, .02), (.088, .03, .048), mat('#ff2620', .4, 0, 0, glow=1.5)))
            elif cara == 'pisca':
                out.append(smile((x, p.y - .012, -.005), .078, .017, tinta, curve=.40))
            else:
                out.append(eye((x, p.y + .010, .015 if cara != 'triste' else .0), .080, 1.28 if cara != 'triste' else 1.05, yaw=s * .34))
            inc = {'triste': -.075, 'fala': .0}.get(cara, .008) if self.r.get('olhos') != 'maus' else .09
            zb = .185 + (.02 if cara == 'fala' else 0)
            a, b = (x - s * .085, zb - inc), (x + s * .085, zb + inc * .6 - .012)
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .022)
            out.append(tube([(q[0], f.front(q[0], q[1]).y - .006, q[1]) for q in (a, m, b)], .021, sob, [.8, 1, .7]))
        y = f.front(0, -.225).y
        fora = .035 if 'barba' in self.r else .004
        if cara == 'fala':
            b = [ball((0, y - fora, -.245), (.088, .032, .070), mat('#7c1f30', .4, .3, 0)), ball((0, y - fora - .018, -.282), (.055, .022, .026), mat('#f0797b', .4, .3, 0)), box((0, y - fora - .022, -.200), (.10, .022, .026), mat('#ffffff', .35, .4, 0), .010)]
            out += b
        else:
            curva = -.42 if cara == 'triste' or self.r.get('olhos') == 'maus' else .46
            out.append(smile((0, y - fora - .004, -.245 if curva > 0 else -.215), .112, .0185, mat('#7c2430', .4, .3, 0), curve=curva, bow=.05))
        if cara != 'triste' and 'barba' not in self.r and self.r.get('olhos') != 'maus':
            out += [cheek((s * .31, f.front(s * .31, -.12).y - .002, -.12), .070, FRUTA[self.r.get('pele', 2)], yaw=s * .62) for s in (-1, 1)]
        return sobe(out)


def cruzinha(x, y, z, h, m):
    return [box((x, y, z), (h * .22, h * .16, h), m, h * .06), box((x, y - .001, z + h * .2), (h * .66, h * .15, h * .22), m, h * .06)]


# --- corpo ------------------------------------------------------------------------

def _roda(perfil, m, fy=.84, fn=None):
    o = lathe(perfil, m)
    o.data.transform(Matrix.Scale(fy, 4, Vector((0, 1, 0))))
    return o


MODERNOS = ('terno', 'moletom', 'camiseta', 'vestido', 'social')
ROBE = [(0, 0), (.47, 0), (.535, .035), (.525, .12), (.475, .36), (.415, .62), (.36, .82), (.27, .97), (.15, 1.05), (0, 1.06)]
CURTO = [(0, .30), (.42, .30), (.465, .325), (.46, .38), (.44, .50), (.415, .62), (.36, .82), (.27, .97), (.15, 1.05), (0, 1.06)]
TORSO = [(0, .34), (.35, .34), (.405, .40), (.415, .58), (.385, .78), (.31, .94), (.16, 1.05), (0, 1.06)]


def _raio(perfil, z):
    pts = [p for p in perfil if p[1] > 0 or p[0] > .4]
    for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
    return pts[-1][0]


def perfil_de(r):
    return TORSO if r['roupa'][0] in MODERNOS else CURTO if r.get('curta') else ROBE


def corpo(r):
    tipo, c1, *resto = r['roupa']
    c2 = resto[0] if resto else '#fff3dc'
    pele = mat(PELE[r.get('pele', 2)], .5, .14, .3)
    out = []
    moderno = tipo in ('terno', 'moletom', 'camiseta', 'vestido', 'social')
    curta = not moderno and r.get('curta')
    perfil = perfil_de(r)
    base = _roda(perfil, pano(c1))
    frente = Surface(base)
    out.append(base)
    if moderno:
        calca = pano(r.get('calca', '#2b3358'))
        if tipo == 'vestido':
            out.append(_roda([(0, .20), (.50, .20), (.54, .25), (.40, .56), (.36, .64), (0, .64)], pano(c1)))
        for s in (-1, 1):
            out += [tube([(s * .17, 0, .46), (s * .18, -.01, .10)], .148, calca if tipo != 'vestido' else pele, [1.1, .95]), ball((s * .19, -.075, .075), (.155, .215, .095), V(r.get('sapato', '#ffffff'), .4, .4, .05))]
    elif curta:
        couro = V('#7a4b2c', .6, .2, .05)
        for s in (-1, 1):
            out += [tube([(s * .17, 0, .48), (s * .175, -.01, .08)], .115, pele, [1.1, .9]), ball((s * .185, -.075, .055), (.125, .19, .070), couro)]
            out += [tube([(s * .174, -.005, .24), (s * .175, -.01, .07)], .125, couro, [1.05, .95])] if r.get('bota') else [ring((s * .175, -.005, .14), .112, .020, couro)]
    else:
        out += [ball((s * .19, -.40, .045), (.13, .16, .062), V('#7a4b2c', .6, .2, .05)) for s in (-1, 1)]
    if tipo == 'listras':
        cores = resto or ['#ff6a55', '#ffc233', '#35c07d', '#3b82f6', '#8b5cf6']

        def cor(p):
            a = (math.atan2(p.x, -p.y / .84) / (2 * PI)) % 1
            return cores[int(a * 20) % len(cores)]
        fino = base.modifiers.new('f', 'SUBSURF')
        fino.levels = 2
        apply([base])
        paint(base, cor)
        base.data.materials.clear()
        base.data.materials.append(painted(.7, .08, .12))
    if tipo == 'tunica' or tipo == 'listras':
        z = .60
        out.append(ring((0, 0, z), _raio(perfil, z) + .004, .034, pano(r.get('faixa', '#b0562f')), (0, 0, 0), (1, .84, 1.35)))
        nz = z - .02
        p = frente.front(.10, nz)
        out += [tube([(p.x, p.y - .035, nz), (p.x + .02, p.y - .06, nz - .13), (p.x - .01 + .02 * k, p.y - .07 + .01 * k, nz - .27 + .03 * k)], .024, pano(r.get('faixa', '#b0562f'))) for k in (0, 1)]
    if 'manto' in r:
        m = pano(r['manto'])
        lado = r.get('manto_lado')

        def f(u, v):
            a = -PI / 2 + math.radians(38 - 26 * _step(.55, 1, v)) + (2 * PI - 2 * math.radians(38 - 26 * _step(.55, 1, v))) * u
            z = (.34 if curta else .10) + (.69 if curta else .93) * v
            q = _raio(perfil, z) + .045 + .012 * math.sin(a * 9) * (1 - v)
            return (math.cos(a) * q, math.sin(a) * q * .86, z)
        if lado:
            # faixa de pano por cima de um ombro, caindo na diagonal
            def g(u, v):
                x = -.27 + .56 * u + (v - .5) * .20
                z = 1.00 - .74 * u ** 1.15 + (v - .5) * .26 * (1 + .3 * u)
                q = frente.front(max(-.47, min(.47, x)), max(.06, z), .035)
                return q
            out.append(sheet(g, m, 26, 8, .035, smooth=4))
        out.append(sheet(f, m, 60, 16, .035))
    if tipo == 'armadura':
        o = V(c1, .3, .6, .04, metal=.25)
        out += [_roda([(0, .56), (.44, .56), (.45, .62), (.41, .82), (.31, .96), (.16, 1.06), (0, 1.07)], o), ring((0, 0, .57), .44, .04, V('#7a4b2c', .5, .3, .05), (0, 0, 0), (1, .84, 1.2))]
        out += [box((math.sin(a) * .465, -math.cos(a) * .40, .40), (.105, .035, .30), V('#8a5a34', .5, .3, .05), .015, (0, 0, a)) for a in [math.radians(-75 + 25 * i) for i in range(7)]]
        out += [ball((s * .33, 0, .92), (.17, .16, .13), o) for s in (-1, 1)]
    if tipo == 'pele':
        rng = random_(4)
        tufos = [ball((math.cos(a) * _raio(perfil, z) * .98, math.sin(a) * _raio(perfil, z) * .84, z), .085 + rng() * .025, pano(c1), detail=3) for z in ((.36, .48, .62, .76, .88) if curta else (.20, .34, .48, .62, .76, .88)) for a in [2 * PI * i / 15 + z * 3 for i in range(15)]]
        out.append(melt(tufos, .03, 2))
        out.append(ring((0, 0, .60), .47, .035, pano('#6b3f2a'), (0, 0, 0), (1, .86, 1.3)))
    if tipo == 'terno':
        branco, grav = pano('#ffffff'), V(c2, .45, .3, .05)
        out.append(drape(frente, lambda u, v: ((u - .5) * (.05 + .25 * v), .62 + .41 * v), .012, branco, 10, 14, .012))
        out.append(drape(frente, lambda u, v: ((u - .5) * (.075 - .03 * v + (.03 if v < .12 else 0)), .66 + .31 * v), .030, grav, 6, 14, .014))
        q = frente.front(0, .985, .04)
        out.append(ball((0, q.y, .985), (.045, .03, .036), grav))
        for s in (-1, 1):
            out.append(drape(frente, lambda u, v, s=s: (s * (.03 + .15 * v + .085 * u * math.sin(PI * min(1, v * 1.1)) ** .6), .60 + .42 * v), .020, pano(blend(c1, '#ffffff', .10)), 8, 14, .018))
        out += [ball((0, frente.front(0, z, .012).y, z), (.022, .012, .022), V('#20263f'), detail=3) for z in (.46, .54)]
    if tipo == 'moletom':
        m2 = pano(blend(c1, '#ffffff', .12))
        out += [ring((0, -.01, .985), .215, .068, m2, (.16, 0, 0), (1, .95, 1)), drape(frente, lambda u, v: ((u - .5) * (.40 - .10 * v), .44 + .17 * v), .016, m2, 10, 6, .016)]
        q = frente.front(0, .74, .022)
        w = V('#ffffff', .4, .3, 0)
        if r.get('marca', True):
            out += [*cruzinha(0, q.y, .74, .15, V(OURO, .3, .5, 0)), *[tube([(s * .095, q.y + .006, .80), (s * .155, q.y + .016, .74), (s * .095, q.y + .006, .68)], .014, w) for s in (-1, 1)]]
    if tipo in ('camiseta', 'vestido'):
        out.append(ring((0, 0, 1.0), .175, .028, pano(blend(c1, '#ffffff', .2)), (.1, 0, 0), (1, .9, 1)))
        if tipo == 'camiseta':
            q = frente.front(0, .74, .016)
            out += cruzinha(0, q.y, .74, .19, V(c2, .4, .3, 0))
        else:
            out.append(ring((0, 0, .62), .378, .026, pano(c2), (0, 0, 0), (1, .84, 1.2)))
    if tipo == 'social':
        out += [drape(frente, lambda u, v: ((u - .5) * .035, .40 + .60 * v), .012, pano(blend(c1, '#ffffff', .35)), 4, 14, .010), *[drape(frente, lambda u, v, s=s: (s * (.015 + .10 * u), .95 + .075 * v - .05 * u), .03, pano('#ffffff'), 6, 4, .016) for s in (-1, 1)]]
    if tipo not in ('terno', 'moletom', 'camiseta', 'vestido', 'social', 'armadura', 'pele'):
        out.append(drape(frente, lambda u, v: ((u - .5) * .20 * v, .84 + .20 * v), .008, pele, 8, 8, .008))
    if r.get('asas'):
        b = mat('#ffffff', .5, .2, .3)
        for s in (-1, 1):
            penas = []
            for i in range(7):
                t = i / 6
                a = math.radians(66 - 96 * t)
                c = .92 - .34 * t
                penas.append(tube([(s * .10, .34, .80), (s * (.10 + math.cos(a) * c * .6), .42, .84 + math.sin(a) * c * .62 + .10), (s * (.10 + math.cos(a) * c), .40, .82 + math.sin(a) * c)], .105, b, [.9, 1.05, .5]))
            out.append(melt(penas, .03, 4))
    out.append(tube([(0, .0, .98), (0, -.01, 1.14)], .15, pele))
    return out


def random_(semente):
    import random
    g = random.Random(semente)
    return g.random


POSES = {
    'parado': {-1: ((-.53, -.02, .66), (-.575, -.18, .47)), 1: ((.53, -.02, .66), (.575, -.18, .47))},
    'gesto': {-1: ((-.53, -.02, .66), (-.575, -.18, .47)), 1: ((.60, -.10, .74), (.80, -.24, 1.02))},
    'ora': {-1: ((-.50, -.20, .60), (-.075, -.52, .80)), 1: ((.50, -.20, .60), (.075, -.52, .80))},
    'festa': {-1: ((-.60, -.04, .98), (-.78, -.12, 1.34)), 1: ((.60, -.04, .98), (.78, -.12, 1.34))},
}


def na_mao(forma, nome, mao):
    objs = item(nome, mao)
    return objs if nome == 'violao' or not forma else forma.item(objs, mao, nome in ('cajado', 'lanca'))


def bracos(r, pose, forma=None):
    tipo, c1, *resto = r['roupa']
    pele = mat(PELE[r.get('pele', 2)], .5, .14, .3)
    manga = {'armadura': PELE[r.get('pele', 2)], 'pele': PELE[r.get('pele', 2)], 'camiseta': c1, 'listras': (resto or ['#ff6a55'])[0]}.get(tipo, r.get('manga', c1))
    moderno = tipo in ('terno', 'moletom', 'camiseta', 'vestido', 'social')
    out = []
    for s in (-1, 1):
        cot, pun = (Vector(p) for p in POSES[pose][s])
        omb = Vector((s * .27, 0, .88))
        larga = [1.05, 1.0, 1.0] if moderno or tipo in ('armadura', 'pele') else [1.0, 1.08, 1.16]
        if tipo in ('camiseta', 'vestido'):
            meio = omb.lerp(cot, .80)
            out += [tube([omb, omb.lerp(cot, .5) + Vector((s * .02, 0, .03)), meio], .125, pano(c1), [1.05, 1.08, 1.12]), tube([omb.lerp(cot, .6), cot, pun], .088, pele)]
        else:
            m = pele if tipo in ('armadura', 'pele') else pano(manga)
            out.append(tube([omb, cot, pun], .112, m, larga))
            if tipo == 'terno':
                out.append(tube([cot.lerp(pun, .86), cot.lerp(pun, 1.06)], .118, pano('#ffffff')))
            if tipo == 'armadura':
                out.append(tube([cot.lerp(pun, .30), cot.lerp(pun, .92)], .122, V(c1, .3, .6, .04, metal=.25)))
        d = (pun - cot).normalized()
        mao = pun + d * (.125 if tipo not in ('camiseta', 'vestido') else .06)
        dedao = Vector((0, -.05, .07)) if pose != 'ora' else Vector((-s * .0, -.07, .02))
        if pose == 'ora':
            out.append(melt([ball((s * .050, pun.y - .075, pun.z + .115), (.056, .090, .165), pele), ball((s * .055, pun.y - .15, pun.z + .08), (.042, .042, .08), pele)], .02, 3))
        else:
            out.append(melt([ball(mao, (.112, .104, .116), pele), ball(mao + dedao, (.048, .062, .054), pele)], .022, 4))
        if s == -1 and pose in ('parado', 'gesto') and r.get('item'):
            out += na_mao(forma, r['item'], mao)
        if s == 1 and pose in ('parado', 'gesto') and r.get('item2'):
            out += na_mao(forma, r['item2'], mao)
    return out


def item(nome, h):
    x, y, z = h
    mad = V('#9a5f33', .5, .35, .05)
    if nome == 'cajado':
        return [tube([(x, y - .05, .02), (x, y - .05, 1.30), (x, y - .05, 1.62), (x - .09, y - .05, 1.79), (x - .24, y - .05, 1.76), (x - .27, y - .05, 1.62)], .042, mad)]
    if nome == 'lanca':
        return [tube([(x, y - .05, .02), (x, y - .05, 2.0)], .034, mad), lathe([(0, .30), (.03, .24), (.075, .06), (.03, 0), (0, 0)], V('#cfd6ea', .25, .7, 0, metal=.4), (x, y - .05, 1.98))]
    if nome == 'martelo':
        return [tube([(x, y - .04, z - .16), (x, y - .07, z + .34)], .034, mad), box((x, y - .075, z + .36), (.28, .12, .13), V('#7d85ad', .3, .6, 0, metal=.3), .03)]
    if nome == 'tijolo':
        return [box((x, y - .13, z + .03), (.32, .18, .16), V('#d8895a', .7, .1, .06), .03)]
    if nome == 'rolo':
        return [puck((x, y - .12, z + .05), .078, .44, V('#ffe9bf', .65, .1, .15), .02, (0, PI / 2, 0)), *[puck((x + s * .25, y - .12, z + .05), .040, .09, mad, .02, (0, PI / 2, 0)) for s in (-1, 1)]]
    if nome == 'biblia':
        c = V('#7a2f3a', .5, .3, .05)
        return [box((x, y - .12, z + .09), (.30, .10, .38), c, .02), box((x + .012, y - .12, z + .09), (.285, .075, .36), V('#fff6e2', .7, .1, .1), .01), *cruzinha(x, y - .178, z + .10, .19, V(OURO, .3, .5, 0))]
    if nome == 'notebook':
        a = V('#ece8ff', .3, .5, 0)
        return [box((x + .06, y - .20, z + .08), (.50, .34, .035), a, .015), box((x + .06, y - .05, z + .25), (.50, .03, .34), a, .012, (-.2, 0, 0)), *cruzinha(x + .06, y - .02, z + .25, .1, V(OURO))]
    if nome == 'celular':
        return [box((x + .01, y - .12, z + .12), (.17, .035, .34), V('#1d2036', .25, .8, 0), .015), box((x + .01, y - .141, z + .12), (.145, .008, .30), mat('#8fe9ff', .4, .2, 0, glow=.9), .003)]
    if nome == 'harpa':
        o = V(OURO, .28, .6, .06)
        return [tube([(x - .10, y - .10, z - .02), (x - .20, y - .10, z + .26), (x - .10, y - .10, z + .52)], .030, o), tube([(x - .10, y - .10, z + .52), (x + .08, y - .10, z + .40), (x + .22, y - .10, z + .46)], .028, o), tube([(x - .10, y - .10, z - .02), (x + .10, y - .10, z + .12), (x + .22, y - .10, z + .46)], .036, mad), *[tube([(x - .08 + .055 * i, y - .10, z + .02 + .055 * i), (x - .10 + .062 * i, y - .10, z + .48 - .02 * i)], .005, V('#ffffff')) for i in range(1, 5)]]
    if nome == 'peixe':
        m = V('#4f9dff', .25, .7, .15)
        return [melt([ball((x - .02, y - .12, z + .05), (.22, .07, .11), m), tube([(x + .16, y - .12, z + .05), (x + .28, y - .12, z + .15)], .05, m, [1, .5]), tube([(x + .16, y - .12, z + .05), (x + .28, y - .12, z - .05)], .05, m, [1, .5])], .02, 4), ball((x - .14, y - .185, z + .08), .018, V(INK), detail=3)]
    if nome == 'escudo':
        return [puck((x + .10, y - .16, z + .16), .33, .07, V('#8a5a34', .5, .3, .05), .03, (PI / 2, 0, 0)), ring((x + .10, y - .19, z + .16), .32, .03, V(OURO, .3, .6, .05), (PI / 2, 0, 0)), ball((x + .10, y - .20, z + .16), (.09, .06, .09), V(OURO, .3, .6, .05))]
    if nome == 'espada':
        return [box((x, y - .08, z + .40), (.075, .03, .60), V('#e3e8f7', .18, .8, 0, metal=.45), .012), box((x, y - .08, z + .10), (.22, .06, .045), V(OURO, .3, .6, .05), .018)]
    if nome == 'cetro':
        return [tube([(x, y - .06, z - .30), (x, y - .06, z + .46)], .026, V(OURO, .28, .6, .05)), ball((x, y - .06, z + .52), .07, V('#ff4f68', .1, 1, 0))]
    if nome == 'caneca':
        c = V('#ff6a55', .35, .6, .1)
        return [puck((x, y - .11, z + .06), .095, .19, c, .025), ring((x - .11, y - .11, z + .06), .05, .018, c, (PI / 2, 0, 0))]
    if nome == 'microfone':
        return [tube([(x, y - .10, z - .08), (x - .01, y - .14, z + .24)], .036, V('#1d2036', .35, .6, .02)), ball((x - .012, y - .145, z + .32), .078, V('#cfd6ea', .35, .5, 0, metal=.35))]
    if nome == 'pena':
        return [tube([(x - .02, y - .11, z - .10), (x + .04, y - .14, z + .16), (x + .15, y - .14, z + .50)], .042, V('#ffffff', .6, .1, .1), [.22, 1.35, .25])]
    if nome == 'caixa':
        c = V('#d8a066', .7, .1, .05)
        return [box((x + .02, y - .22, z + .12), (.44, .30, .34), c, .03), box((x + .02, y - .22, z + .12), (.09, .306, .346), V('#8b5cf6', .5, .3, 0), .01)]
    if nome == 'bau':
        o = V(OURO, .28, .6, .06)
        return [box((x + .02, y - .16, z + .06), (.32, .22, .16), o, .025), puck((x + .02, y - .16, z + .14), .11, .32, V('#a8482f', .4, .4, .05), .02, (0, PI / 2, 0)), ball((x + .02, y - .28, z + .11), .034, V('#ff4f68', .1, 1, 0))]
    if nome == 'vaso':
        return [lathe([(0, 0), (.075, 0), (.135, .07), (.145, .14), (.085, .23), (.075, .27), (.105, .30), (.085, .30), (0, .27)], V('#c9744a', .5, .25, .05), (x + .01, y - .16, z - .04))]
    if nome == 'violao':
        m, e = V('#d08a45', .32, .6, .06), V('#3a2418', .4, .4, .03)
        return [melt([ball((-.30, -.47, .50), (.225, .075, .20), m), ball((-.10, -.47, .59), (.17, .070, .155), m)], .03, 4), puck((-.17, -.545, .56), .072, .012, e, .004, (PI / 2, 0, 0)), tube([(-.02, -.48, .63), (.60, -.40, .92)], .032, e), box((.68, -.39, .955), (.17, .05, .10), e, .02, (0, -.44, 0)), box((-.36, -.545, .47), (.03, .02, .13), e, .005, (0, -.44, 0))]
    raise ValueError(nome)


CAST, PRETO, CINZA, BRANCO, RUIVO, LOIRO = '#5a3420', '#241813', '#a9a6b4', '#f6f3fb', '#a8501f', '#d9a441'

ELENCO = {
    # Bíblia
    'jesus': dict(pele=3, cabelo=('longo', CAST), barba=('curta', CAST), roupa=('tunica', '#fbf6ec'), faixa='#d9b36a', manto='#c8463c', manto_lado=1),
    'moises': dict(pele=3, cabelo=('longo', BRANCO), barba=('longa', BRANCO), roupa=('tunica', '#d9622f'), faixa='#6b3f2a', manto='#8a3f22', item='cajado'),
    'noe': dict(pele=2, cabelo=('calvo', CINZA), barba=('media', CINZA), roupa=('tunica', '#5f9a5a'), faixa='#7a4b2c', item='martelo'),
    'davizinho': dict(pele=2, cabelo=('cachos', RUIVO), roupa=('tunica', '#e8c07a'), faixa='#b0562f', item='harpa', esc=.86),
    'golias': dict(pele=3, cabelo=('curto', PRETO), barba=('media', PRETO), roupa=('armadura', '#c98a3a'), cabeca=('capacete', '#c98a3a', '#c23b2e'), item='lanca', item2='escudo', olhos_mau=1, esc=1.34),
    'daniel': dict(pele=2, cabelo=('curto', CAST), barba=('curta', CAST), roupa=('tunica', '#7a55c7'), faixa=OURO, manto='#4b2f8f'),
    'jose': dict(pele=3, cabelo=('curto', PRETO), roupa=('listras', '#ff6a55', '#ff6a55', '#ffc233', '#35c07d', '#3b82f6', '#8b5cf6'), faixa='#fff3dc'),
    'neemias': dict(pele=3, cabelo=('curto', CAST), barba=('media', CAST), roupa=('tunica', '#3f7fbf'), faixa='#d8a24a', cabeca=('turbante', '#fbf3e2', '#e3c795'), item='tijolo'),
    'rei': dict(pele=2, cabelo=('longo', CAST), barba=('media', CAST), roupa=('tunica', '#7c2f9e'), faixa=OURO, manto='#d3373f', cabeca='coroa', item='cetro'),
    'rainha': dict(pele=2, cabelo=('longo', PRETO), roupa=('tunica', '#e0559a'), faixa=OURO, manto='#7a3fb0', cabeca='coroa'),
    'maria': dict(pele=3, cabelo=('curto', CAST), roupa=('tunica', '#f4e6d4'), faixa='#e6b35a', manto='#3f7fd6', cabeca=('veu', '#3f7fd6')),
    'mulher': dict(pele=3, cabelo=('curto', PRETO), roupa=('tunica', '#e58b4b'), faixa='#7a4b2c', cabeca=('veu', '#f3dcae')),
    'pastor_ovelhas': dict(pele=4, cabelo=('curto', PRETO), barba=('curta', PRETO), roupa=('tunica', '#d9c4a0'), faixa='#8a3f22', cabeca=('pano', '#fbf3e2', '#8a3f22'), item='cajado'),
    'anjo': dict(pele=1, cabelo=('cachos', LOIRO), roupa=('tunica', '#ffffff'), faixa=OURO, cabeca='aureola', asas=1),
    'paulo': dict(pele=2, cabelo=('calvo', CAST), barba=('media', CAST), roupa=('tunica', '#f1e4cb'), faixa='#a33d2f', manto='#a33d2f', manto_lado=1, item='rolo'),
    'pedro': dict(pele=3, cabelo=('cachos', CINZA), barba=('curta', CINZA), roupa=('tunica', '#4a90a4'), faixa='#e0c48c', item='peixe'),
    'elias': dict(pele=3, cabelo=('longo', CINZA), barba=('longa', CINZA), roupa=('pele', '#a8743f'), item='cajado'),
    'faraó': dict(pele=4, cabelo=('careca', PRETO), roupa=('tunica', '#fbf6ec'), faixa='#2f6fd6', cabeca='nemes', item='cetro', sob=PRETO),
    'soldado': dict(pele=2, cabelo=('curto', CAST), roupa=('armadura', '#b9bfd6'), cabeca=('capacete', '#b9bfd6', '#d3373f'), item='lanca'),
    # hoje
    'dev': dict(pele=3, cabelo=('curto', PRETO), barba=('curta', PRETO), roupa=('moletom', '#3b4a8f'), cabeca=('headset', '#5ff2e6'), item='caneca'),
    'devinha': dict(pele=2, cabelo=('coque', CAST), roupa=('moletom', '#ff7ab8'), oculos='#1d2036', item='notebook'),
    'jovem': dict(pele=5, cabelo=('cachos', PRETO), roupa=('camiseta', '#ffc233', '#1d2036'), item='celular'),
    'moca': dict(pele=1, cabelo=('longo', LOIRO), roupa=('vestido', '#35b3a0', '#ffffff')),
    'menino': dict(pele=2, cabelo=('curto', CAST), roupa=('camiseta', '#4f9dff', '#ffffff'), cabeca=('bone', '#ff6a55'), esc=.76, calca='#5a6390'),
    'menina': dict(pele=4, cabelo=('coque', PRETO), roupa=('vestido', '#ff9d42', '#ffffff'), esc=.74),
    'pastor': dict(pele=4, cabelo=('curto', PRETO), barba=('curta', PRETO), roupa=('terno', '#33406f', '#c23b52'), calca='#33406f', sapato='#2a1c16', item='biblia'),
    'avo': dict(pele=1, cabelo=('coque', '#dcd8e6'), roupa=('vestido', '#8f7bff', '#ffffff'), oculos='#c98a1b', sob='#bdb7cc'),
    'avô': dict(pele=2, cabelo=('calvo', '#dcd8e6'), barba=('curta', '#e9e6f0'), roupa=('social', '#6aa6d8'), calca='#7a6a5a', sapato='#5a3a26', oculos='#5a3a26'),
    'chefe': dict(pele=1, cabelo=('curto', '#7a4a2c'), roupa=('terno', '#4a4f63', '#ffc233'), calca='#4a4f63', sapato='#241813'),
    'hacker': dict(pele=2, cabelo=('curto', PRETO), roupa=('moletom', '#26293d'), marca=False, cabeca=('capuz', '#26293d'), olhos='maus', sombra='#443f63', sob='#1b1d2c', item='notebook', calca='#1b1d2c', sapato='#1b1d2c'),

    # povo da Bíblia: mesmos nomes do elenco de papel, para o mesmo roteiro servir nos dois visuais
    'adao': dict(pele=3, cabelo=('curto', PRETO), barba=('curta', PRETO), roupa=('pele', '#5aa356')),
    'eva': dict(pele=3, cabelo=('longo', CAST), roupa=('pele', '#86bf62')),
    'abraao': dict(pele=3, cabelo=('curto', CINZA), barba=('longa', CINZA), roupa=('tunica', '#f6ead0'), faixa='#3fa8a4', cabeca=('pano', '#f6ead0', '#3fa8a4'), manto='#3fa8a4', manto_lado=1),
    'sacerdote': dict(pele=3, cabelo=('curto', CAST), barba=('media', CAST), roupa=('tunica', '#ffffff'), faixa=OURO, cabeca=('turbante', '#ffffff', '#cfe0ff'), manto='#3b6fd6'),
    'escriba': dict(pele=3, cabelo=('curto', CAST), barba=('curta', CAST), roupa=('tunica', '#f6ead0'), faixa='#3f6fae', cabeca=('turbante', '#3f6fae', '#7fa6df'), item='pena'),
    'profeta': dict(pele=3, cabelo=('longo', BRANCO), barba=('longa', BRANCO), roupa=('tunica', '#a8764a'), faixa='#5a3a26', manto='#f6ead0', item='cajado'),
    'jose_nt': dict(pele=3, cabelo=('curto', CAST), barba=('media', CAST), roupa=('tunica', '#a8764a'), faixa='#5a3a26', manto='#3c8159', manto_lado=1, item='martelo'),
    'jesus_menino': dict(pele=3, cabelo=('curto', CAST), roupa=('tunica', '#fffaf0'), faixa='#d9614a', manto='#d9614a', manto_lado=1, esc=.74),
    'joao_batista': dict(pele=4, cabelo=('longo', PRETO), barba=('longa', PRETO), roupa=('pele', '#8a5a34')),
    'mago2': dict(pele=5, cabelo=('curto', PRETO), barba=('curta', PRETO), roupa=('tunica', '#2f8f5a'), faixa=OURO, manto='#e58b45', cabeca=('turbante', '#ffffff', '#dd5f45'), item='bau'),
    'semeador': dict(pele=4, cabelo=('curto', CAST), barba=('curta', CAST), roupa=('tunica', '#f0b73c'), faixa='#7a4b2c', cabeca=('palha', '#f0dcae', '#b0562f')),
    'trabalhador': dict(pele=4, cabelo=('curto', PRETO), barba=('curta', PRETO), roupa=('tunica', '#b07c4c'), faixa='#dd5f45', cabeca=('turbante', '#dd5f45', '#f08a70'), item='martelo'),
    'bezalel': dict(pele=4, cabelo=('curto', PRETO), barba=('curta', PRETO), roupa=('tunica', '#ea9a3e'), faixa='#7a4b2c', cabeca=('turbante', '#4a86cf', '#8fb8ea'), item='martelo'),
    'samaritana': dict(pele=4, cabelo=('longo', PRETO), roupa=('tunica', '#e58b45'), faixa='#fff3dc', cabeca=('veu', '#dd5f45')),
    'raquel': dict(pele=3, cabelo=('longo', CAST), roupa=('tunica', '#3fa8a4'), faixa='#fff3dc'),
    'homem': dict(pele=3, cabelo=('curto', CAST), barba=('media', CAST), roupa=('tunica', '#3f7fd0'), faixa='#e8c07a', manto='#a8764a', manto_lado=1),
    'moco': dict(pele=3, cabelo=('cachos', CAST), roupa=('tunica', '#f2c04d'), faixa='#7a4b2c'),
    'idoso': dict(pele=2, cabelo=('calvo', BRANCO), barba=('longa', BRANCO), roupa=('tunica', '#e6cfa3'), faixa='#7a4b2c', manto='#3f6fae'),
    'idosa': dict(pele=2, cabelo=('coque', '#e9e6f0'), roupa=('tunica', '#b08fd0'), faixa='#fff3dc', manto='#fbf3e1', sob='#bdb7cc'),
    'povo1': dict(pele=3, cabelo=('curto', PRETO), barba=('media', PRETO), roupa=('tunica', '#3f7fd0'), faixa='#6b3f2a', cabeca=('turbante', '#fff3dc', '#e3c795')),
    'povo3': dict(pele=4, cabelo=('curto', CAST), barba=('curta', CAST), roupa=('tunica', '#5fa05c'), faixa='#7a4b2c'),
    'povo4': dict(pele=4, cabelo=('longo', PRETO), roupa=('tunica', '#f0b73c'), faixa='#7a4b2c', cabeca=('veu', '#e8893e')),
    'povo5': dict(pele=4, cabelo=('cachos', PRETO), roupa=('tunica', '#dd5f45'), faixa='#7a4b2c', esc=.74),
    'povo7': dict(pele=3, cabelo=('chiquinha', CAST), roupa=('tunica', '#3fa8a4'), faixa='#fff3dc', esc=.74),
    'povo8': dict(pele=4, cabelo=('cachos', PRETO), barba=('media', PRETO), roupa=('tunica', '#e58b45'), faixa='#7a4b2c'),
    'povo9': dict(pele=2, cabelo=('longo', CINZA), roupa=('tunica', '#3f8459'), faixa='#cfe3b8', cabeca=('veu', '#a9cf97')),
    'povo10': dict(pele=5, cabelo=('curto', PRETO), barba=('curta', PRETO), roupa=('tunica', '#efc04f'), faixa='#e2703a', manto='#e2703a', manto_lado=1),
    'viajante': dict(pele=3, cabelo=('longo', CAST), barba=('curta', CAST), roupa=('tunica', '#e2cfa4'), faixa='#8c5a3c', manto='#8c9a4e', manto_lado=1),
    'oleiro': dict(pele=4, cabelo=('curto', CINZA), barba=('media', CINZA), roupa=('tunica', '#b5704a'), faixa='#fbf3e1', cabeca=('turbante', '#e58b45', '#f5b57e'), item='vaso'),
    'davi_rei': dict(pele=3, cabelo=('longo', RUIVO), barba=('curta', RUIVO), roupa=('tunica', '#3f7fd0'), faixa=OURO, manto='#f0b73c', cabeca='coroa', item='harpa'),
    'nabuco': dict(pele=4, cabelo=('longo', PRETO), barba=('longa', PRETO), roupa=('tunica', '#6a4aa0'), faixa=OURO, manto='#c23b52', cabeca='coroa', item='cetro'),
    'filisteu': dict(pele=3, cabelo=('curto', CAST), barba=('curta', CAST), roupa=('armadura', '#b07a45'), cabeca=('capacete', '#b07a45', '#3f7fd0'), item='lanca'),
    'irmao3': dict(pele=3, cabelo=('cachos', RUIVO), barba=('media', RUIVO), roupa=('tunica', '#7a5aa3'), faixa='#e8c07a'),
    # quem fez história
    'mendel': dict(pele=1, cabelo=('calvo', CAST), roupa=('tunica', '#3a2d2a'), faixa='#e8dcc2', oculos='#7a5a3a', item='pena'),
    'gutenberg': dict(pele=2, cabelo=('longo', CINZA), barba=('longa', CINZA), roupa=('tunica', '#96394a'), faixa='#5a3a26', cabeca=('boina', '#5a3a26')),
    'morse': dict(pele=1, cabelo=('longo', BRANCO), barba=('longa', BRANCO), roupa=('terno', '#2b2d3d', '#11131f'), calca='#2b2d3d', sapato='#11131f', sob='#d9d4e2'),
    'newton': dict(pele=1, cabelo=('longo', '#d8d2df'), roupa=('terno', '#96394a', '#ffffff'), calca='#5a2430', sapato='#241813', sob='#8d8796'),
    # gente de hoje
    'cientista': dict(pele=1, cabelo=('cachos', BRANCO), oculos='#1d2036', roupa=('terno', '#f4f6fb', '#d9614a'), calca='#4a4f63', sapato='#241813', sob='#bdb7cc'),
    'medica': dict(pele=4, cabelo=('rabo', PRETO), roupa=('terno', '#f4f6fb', '#7fd8d0'), calca='#3fa8a4', sapato='#ffffff'),
    'medico': dict(pele=3, cabelo=('curto', PRETO), roupa=('terno', '#f4f6fb', '#3b82f6'), calca='#3b4a6b', sapato='#ffffff'),
    'professora': dict(pele=3, cabelo=('bob', RUIVO), oculos='#7a2f3a', roupa=('vestido', '#5fa05c', '#fff3dc')),
    'professor': dict(pele=4, cabelo=('curto', CINZA), barba=('media', CINZA), oculos='#3a2418', roupa=('terno', '#a8764a', '#3c8159'), calca='#5a4630', sapato='#3a2418'),
    'dev2': dict(pele=5, cabelo=('cachos', PRETO), roupa=('camiseta', '#e58b45', '#ffffff'), calca='#35405c', item='notebook'),
    'gamer': dict(pele=1, cabelo=('curto', RUIVO), roupa=('moletom', '#3fa8a4'), cabeca=('headset', '#3ff0e0'), sapato='#dd5f45', esc=.94),
    'designer': dict(pele=2, cabelo=('bob', '#d66a8c'), oculos='#1d2036', roupa=('camiseta', '#f0b73c', '#ffffff'), calca='#2c2932', sapato='#dd5f45', item='notebook'),
    'engenheiro': dict(pele=3, cabelo=('curto', CAST), barba=('curta', CAST), roupa=('social', '#e58b45'), calca='#3a5794', sapato='#5a3a26', cabeca=('obra', '#ffc233')),
    'engenheira': dict(pele=4, cabelo=('rabo', PRETO), roupa=('social', '#8fc6e0'), calca='#3a5794', cabeca=('obra', '#ffffff')),
    'cantora': dict(pele=5, cabelo=('cachos', PRETO), roupa=('vestido', '#3fa8a4', '#ffc233'), item='microfone'),
    'musico': dict(pele=3, cabelo=('longo', CAST), barba=('curta', CAST), roupa=('camiseta', '#2c2932', '#ff6a55'), calca='#3a5794', item='violao'),
    'entregador': dict(pele=4, cabelo=('curto', PRETO), roupa=('camiseta', '#dd5f45', '#ffffff'), cabeca=('bone', '#dd5f45'), calca='#35405c', item='caixa'),
    'papai': dict(pele=3, cabelo=('curto', PRETO), barba=('curta', PRETO), roupa=('social', '#3f7fd0'), calca='#7a4b2c', sapato='#3a2418'),
    'mamae': dict(pele=3, cabelo=('longo', CAST), roupa=('vestido', '#f08a9a', '#ffffff')),
    'chefa': dict(pele=4, cabelo=('coque', PRETO), roupa=('terno', '#96394a', '#fff3dc'), calca='#96394a', sapato='#241813'),
    'lider': dict(pele=4, cabelo=('curto', PRETO), roupa=('social', '#f4f6fb'), calca='#7a4b2c', sapato='#3a2418', item='celular'),
    'missionaria': dict(pele=2, cabelo=('rabo', CAST), roupa=('social', '#8c9a4e'), calca='#e6cfa3', item='biblia'),
    'estudante': dict(pele=3, cabelo=('longo', CAST), roupa=('vestido', '#3f7fd0', '#ffffff'), cabeca='capelo'),
    'formando': dict(pele=4, cabelo=('curto', PRETO), roupa=('social', '#3a5794'), cabeca='capelo', calca='#2c2932'),
    'ansiosa': dict(pele=2, cabelo=('bob', PRETO), roupa=('moletom', '#b9c0cc')),
    'triste_hoje': dict(pele=2, cabelo=('longo', CAST), roupa=('moletom', '#6a7178')),
    'menino_tec': dict(pele=4, cabelo=('cachos', PRETO), roupa=('camiseta', '#3f7fd0', '#ffffff'), calca='#7a4b2c', sapato='#dd5f45', esc=.76),
    'menina_tec': dict(pele=1, cabelo=('chiquinha', LOIRO), roupa=('vestido', '#b79ad0', '#ffffff'), esc=.74),
}
ELENCO = {k.replace('ó', 'o').replace('ô', 'o_') if k in ('faraó', 'avô') else k: v for k, v in ELENCO.items()}
ELENCO['vovo_m'] = ELENCO.pop('avo_')
ELENCO['vovo_f'] = ELENCO.pop('avo')
FORMAS = DADOS['quem']
CARAS = ['normal', 'pisca', 'fala', 'triste']

# para o palco achar o boneco mais parecido com cada pessoa do elenco de papel
MULHERES = set('rainha maria mulher devinha moca vovo_f eva samaritana raquel idosa povo4 povo9 medica professora designer engenheira cantora mamae chefa missionaria estudante ansiosa'.split())
MENINOS, MENINAS = set('davizinho menino jesus_menino povo5 menino_tec'.split()), set('menina povo7 menina_tec'.split())
UNICOS = set('jesus golias jose farao anjo moises noe davizinho neemias pedro pastor_ovelhas hacker adao eva jesus_menino joao_batista mago2 semeador bezalel jose_nt escriba trabalhador oleiro davi_rei'.split())


def ficha(nome):
    """[sexo, é de hoje, pele, corte, cor do cabelo, barba, tipo de roupa, cor da roupa, chapéu, só serve para ele mesmo, corpo]"""
    r = ELENCO[nome]
    sexo = 'm' if nome in MULHERES else 'c' if nome in MENINOS else 'f' if nome in MENINAS else 'h'
    tipo, cor, *_ = r['roupa']
    chapeu = r.get('cabeca')
    chapeu = chapeu[0] if isinstance(chapeu, tuple) else chapeu
    return [sexo, int(tipo in ('terno', 'moletom', 'camiseta', 'vestido', 'social')), r.get('pele', 2), *r.get('cabelo', ('curto', '#3a2418')), r['barba'][0] if 'barba' in r else 0, tipo, cor, chapeu or 0, int(nome in UNICOS), FORMAS.get(nome, {}).get('corpo', '')]


def forma_de(nome):
    r = ELENCO[nome]
    perfil = perfil_de({**r, **FORMAS.get(nome, {})})
    return Forma(nome, lambda z: _raio(perfil, max(perfil[1][1] + .03, z)), r['roupa'][0] in MODERNOS)


def mao(nome, giro=math.radians(9), alto=math.radians(5)):
    """Onde a mão que segura as coisas aparece na foto, em cada pose: (x, altura), já com a silhueta de cada um."""
    forma, out = forma_de(nome), {}
    for pose, q in POSES.items():
        cot, pun = (Vector(p) for p in q[1])
        p = forma.corpo(Vector((0, pun.y - .10, pun.z + .04)) if pose == 'ora' else pun + (pun - cot).normalized() * .125)
        x, y, z = p.x, p.y, p.z + (.12 if pose in ('gesto', 'festa') else 0)
        out[pose] = (x * math.cos(giro) + y * math.sin(giro), (y * math.cos(giro) - x * math.sin(giro)) * math.sin(alto) + z * math.cos(alto))
    return out


def tem(nome):
    """O que já aparece na mão dele nas fotos."""
    r = ELENCO[nome]
    return [r[k][0] if isinstance(r[k], tuple) else r[k] for k in ('item', 'item2') if r.get(k)]


def boneco(nome):
    r, forma = ELENCO[nome], forma_de(nome)
    r = {**r, **{k: v for k, v in forma.q.items() if k in ('nariz', 'orelha', 'curta', 'bota')}}
    c = Cabeca(r)
    fixo = forma.aplica(sobe([*c.pecas, *c.cabelo(), *c.barba(), *c.chapeu(), *c.oculos()]), True)
    return r, c, [*fixo, *forma.aplica(corpo(r), False)], forma
