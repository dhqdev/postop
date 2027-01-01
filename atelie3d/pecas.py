"""Os objetos 3D do canal: tecnologia e fé, no mesmo estilo de brinquedo do site do David.

Cada função monta uma peça em cima do chão (z = 0), de frente para -Y, com uns 2 m de altura, e devolve as partes.
"""
import random

from kit import *  # noqa: F403

PI = math.pi
ROXO, LILAS, TINTA, CIANO, OURO, CORAL, ROSA = '#7c5cff', '#ece8ff', '#1d2036', '#5ff2e6', '#ffc233', '#ff6a55', '#ff7ab8'
VERDE, AZUL, CREME, MADEIRA, BRANCO, CINZA, PAPEL = '#35c07d', '#3b82f6', '#fff0d2', '#a8643a', '#fbf9ff', '#c9c4dc', '#fff6e2'


def V(cor, rough=.35, coat=.5, sss=.12, **k):
    return mat(cor, rough, coat, sss, **k)


def ouro():
    return mat(OURO, .25, .6, .08)


def luz(cor, forca=1.6):
    return mat(cor, .4, 0, 0, glow=forca)


def gira(partes, rot=(0, 0, 0), at=(0, 0, 0), esc=1.0):
    """Junta as partes e gira tudo em torno de `at`."""
    o = pivot(join([p for p in partes if p]), at)
    o.rotation_euler = rot
    o.scale = (esc,) * 3
    return o


def cruz(x, y, z, h, e, m, prof=None):
    """Cruz com o centro da haste em (x, y, z) e altura h."""
    p = prof or e
    return [box((x, y, z), (e, p, h), m, min(e, p) * .34), box((x, y, z + h * .20), (h * .64, p * .94, e), m, min(e, p) * .32)]


def painel(w, h, z, cor, barra=None, prof=.18, y=0):
    """Janela de computador, com a barra e as três bolinhas."""
    out = [box((0, y, z), (w, prof, h), V(cor, .3, .5, .05), .08)]
    if barra:
        out.append(box((0, y - .035, z + h / 2 - .15), (w, prof, .30), V(barra, .3, .5, .05), .08))
        for i, c in enumerate(('#ff6a55', '#ffc233', '#35c07d')):
            out.append(ball((-w / 2 + .20 + i * .17, y - .035 - prof / 2, z + h / 2 - .15), (.055, .03, .055), V(c, .3, .5, 0), detail=3))
    return out


def linhas(specs, y, r=.045):
    """Traços coloridos, como código na tela: (x, z, comprimento, cor)."""
    return [box((x + c / 2, y, z), (c, .05, r * 2), luz(k, .9), .024) for x, z, c, k in specs]


CODIGO = [(-.62, .30, .30, '#ff7ab8'), (-.26, .30, .52, '#5ff2e6'), (-.46, .12, .42, '#ffc94d'), (.02, .12, .34, '#ece8ff'),
          (-.46, -.06, .64, '#8f7bff'), (-.46, -.24, .30, '#5ff2e6'), (-.10, -.24, .46, '#7be3a5'), (-.62, -.42, .36, '#ff7ab8')]


# --- tecnologia ----------------------------------------------------------------

def notebook():
    casco, escuro = V(LILAS, .3, .5, 0, metal=.1), V(TINTA, .25, .7, 0)
    base = [box((0, 0, .07), (2.1, 1.35, .12), casco, .055), box((0, .10, .135), (1.8, .72, .02), escuro, .01)]
    base += [box((-.78 + i * .195, .34 - j * .19, .155), (.15, .14, .035), V('#3a3f63', .4, .3, 0), .02) for i in range(9) for j in range(3)]
    base += [box((0, -.48, .137), (.55, .26, .015), V('#d2cbec', .3, .4, 0), .02)]
    tampa = [box((0, 0, .68), (2.1, .09, 1.36), casco, .05), box((0, -.045, .69), (1.94, .02, 1.20), escuro, .02)]
    tampa += [box((x + c / 2, -.062, .72 + z), (c, .02, .085), luz(k, 1.3), .02) for x, z, c, k in [(a * 1.1, b * 1.05, d * 1.1, e) for a, b, d, e in CODIGO]]
    t = gira(tampa, (-.22, 0, 0))
    t.location = (0, .64, .10)
    return [*base, t]


def _celular(tela):
    corpo = [box((0, 0, 1.08), (1.08, .15, 2.12), V('#2b2f4a', .25, .8, 0), .072, seg=8), box((0, -.066, 1.08), (.98, .04, 2.0), V(TINTA, .15, 1, 0), .02)]
    corpo.append(box((0, -.092, 1.96), (.26, .012, .06), V('#05060f', .2, .5, 0), .006))
    return [gira(corpo + tela, (0, 0, -.18), (0, 0, 0))]


def celular():
    cores = ['#ff6a55', '#ffc233', '#35c07d', '#3b82f6', '#8b5cf6', '#ff7ab8', '#5ff2e6', '#fbf9ff', '#ff9d42', '#7be3a5', '#8f7bff', '#ffe28a']
    t = [box((-.31 + (i % 3) * .31, -.094, 1.66 - (i // 3) * .33), (.23, .03, .23), V(c, .35, .4, 0, glow=.35), .014) for i, c in enumerate(cores)]
    t += [box((0, -.094, .30), (.84, .02, .28), V('#4a4f78', .3, .3, 0), .01)]
    return _celular(t)


def celular_chat():
    t = []
    for z, w, s, c in ((1.62, .52, -1, '#4a4f78'), (1.34, .60, 1, '#35c07d'), (1.06, .44, -1, '#4a4f78'), (.72, .64, 1, '#35c07d')):
        t.append(box((s * (.44 - w / 2), -.096, z), (w, .03, .20), V(c, .35, .4, 0, glow=.45), .014))
        t.append(box((s * (.44 - w / 2) - .03, -.114, z), (w * .66, .012, .035), luz('#fbf9ff', .8), .005))
    t.append(box((0, -.096, .26), (.84, .03, .15), V('#fbf9ff', .4, .3, 0), .014))
    return _celular(t)


def celular_biblia():
    t = [box((0, -.094, 1.08), (.90, .02, 1.72), V('#fff6e2', .5, .2, 0, glow=.25), .01), *[box((-.04 * (i % 2), -.108, 1.28 - i * .14), (.66 - .08 * (i % 3), .012, .045), V('#8a6a4a', .6, 0, 0), .005) for i in range(6)]]
    t += cruz(0, -.12, 1.64, .36, .075, V('#c98a1b', .3, .5, 0), .03)
    return _celular(t)


def servidor():
    casco, escuro = V('#3a3f66', .35, .6, 0), V(TINTA, .25, .7, 0)
    out = [box((0, 0, 1.06), (1.34, 1.0, 2.0), casco, .09), box((0, -.47, 1.08), (1.16, .10, 1.80), escuro, .04)]
    for i in range(5):
        z = .36 + i * .36
        out.append(box((0, -.53, z), (1.06, .08, .28), V('#555b8c', .35, .5, 0), .035))
        for j, c in enumerate(('#7be3a5', '#5ff2e6', '#ffc94d' if i == 2 else '#7be3a5')):
            out.append(ball((-.42 + j * .13, -.575, z), (.036, .02, .036), luz(c, 3), detail=3))
        out += [box((.12 + k * .10, -.575, z), (.045, .02, .15), escuro, .01) for k in range(4)]
    return [*out, *[box((x, -.1, .05), (.2, .5, .10), escuro, .04) for x in (-.46, .46)]]


def _nuvem(m, z=1.0, e=1.0):
    return melt([ball((0, 0, z), (.70 * e, .50 * e, .62 * e), m), ball((-.62 * e, 0, z - .14 * e), (.46 * e, .40 * e, .42 * e), m), ball((.62 * e, 0, z - .10 * e), (.52 * e, .42 * e, .46 * e), m),
                 ball((.26 * e, .04, z + .30 * e), (.46 * e, .40 * e, .42 * e), m), box((0, 0, z - .34 * e), (1.7 * e, .62 * e, .42 * e), m, .2 * e)], .045, 12)


def nuvem():
    return [_nuvem(V(BRANCO, .45, .25, .3), 1.05, 1.15)]


def nuvem_dados():
    m = V('#8f7bff', .35, .5, .2)
    seta = extrude(rounded([(0, .52), (.36, .12), (.15, .12), (.15, -.42), (-.15, -.42), (-.15, .12), (-.36, .12)], .04), .16, V(BRANCO, .3, .6, .1), .05, (0, -.62, .92))
    return [_nuvem(m, 1.05, 1.15), seta]


def robo():
    casco, claro, vidro, ciano = V('#6d5bff', .3, .7, .15), V(LILAS, .35, .5, .2), V('#141a33', .12, 1, 0), luz(CIANO, 2.2)
    out = [box((0, 0, 1.52), (1.50, 1.06, 1.06), claro, .38, seg=10), box((0, -.44, 1.52), (1.20, .26, .76), vidro, .125, seg=8)]
    out += [ball((x, -.575, 1.58), (.10, .03, .15), ciano) for x in (-.27, .27)] + [smile((0, -.58, 1.37), .12, .024, ciano)]
    out += [puck((x, 0, 1.52), .24, .18, casco, .07, (0, PI / 2, 0)) for x in (-.80, .80)]
    out += [tube([(0, 0, 2.0), (0, 0, 2.28)], .04, casco), ball((0, 0, 2.36), .12, V('#ff7ab8', .4, .3, 0, glow=.5))]
    out += [shape(lambda d: (d.x * (.56 - .08 * d.z), d.y * .44, d.z * .50), casco, (0, 0, .62))]
    out += cruz(0, -.44, .66, .36, .09, V(BRANCO, .35, .4, .1), .05)
    out += [tube([(-.5, 0, .82), (-.84, -.08, .98), (-.98, -.16, 1.24)], .11, claro), tube([(.5, 0, .82), (.80, -.12, .62), (.84, -.34, .72)], .11, claro)]
    return out + [ball((x, -.06, .14), (.24, .32, .15), claro) for x in (-.28, .28)]


def robo_mau():
    casco, claro, vidro, verm = V('#4b4f63', .35, .5, 0), V('#8d92a8', .35, .5, 0), V('#1a1016', .12, 1, 0), luz('#ff4b3e', 3)
    out = [box((0, 0, 1.52), (1.50, 1.06, 1.06), claro, .24, seg=8), box((0, -.44, 1.52), (1.20, .26, .70), vidro, .10, seg=8)]
    for s in (-1, 1):
        out += [tube([(s * .40, -.58, 1.70), (s * .16, -.585, 1.60)], .035, verm), ball((s * .27, -.575, 1.54), (.08, .03, .07), verm), puck((s * .80, 0, 1.52), .24, .18, casco, .05, (0, PI / 2, 0))]
        out += [tube([(s * .5, 0, .82), (s * .92, -.08, .84), (s * .98, -.38, 1.08)], .11, claro), ball((s * .28, -.06, .14), (.24, .32, .15), casco)]
    out += [smile((0, -.58, 1.34), .16, .026, verm, curve=-.35), shape(lambda d: (d.x * (.56 - .08 * d.z), d.y * .44, d.z * .50), casco, (0, 0, .62))]
    return [*out, tube([(0, 0, 2.0), (.10, 0, 2.16), (-.04, 0, 2.30)], .04, casco), ball((-.04, 0, 2.36), .10, verm)]


def chip():
    placa, pino = V('#2f8f6b', .4, .4, 0), ouro()
    out = [box((0, 0, 1.02), (1.9, .16, 1.9), placa, .10), box((0, -.12, 1.02), (1.16, .16, 1.16), V(TINTA, .25, .8, 0), .07), text('IA', .72, .06, luz(CIANO, 1.8), (0, -.22, 1.0))]
    for i in range(6):
        p = -.62 + i * .25
        out += [box((p, -.06, 1.02 + s * .78), (.09, .10, .26), pino, .03) for s in (-1, 1)] + [box((s * .78, -.06, 1.02 + p), (.26, .10, .09), pino, .03) for s in (-1, 1)]
    return out


def cadeado():
    m = ouro()
    arco = tube([(-.46, 0, 1.0), (-.46, 0, 1.50), (-.30, 0, 1.86), (0, 0, 1.98), (.30, 0, 1.86), (.46, 0, 1.50), (.46, 0, 1.0)], .125, V('#cfd3e6', .25, .7, 0, metal=.35))
    return [arco, box((0, 0, .62), (1.46, .62, 1.20), m, .24, seg=8), ball((0, -.31, .74), (.15, .06, .15), V(TINTA, .3, .5, 0)), box((0, -.31, .50), (.12, .10, .36), V(TINTA, .3, .5, 0), .04)]


def chave():
    m = ouro()
    k = [ring((0, 0, 1.52), .36, .13, m, (PI / 2, 0, 0)), tube([(0, 0, 1.18), (0, 0, .16)], .10, m), box((.20, 0, .28), (.34, .17, .16), m, .05), box((.17, 0, .56), (.26, .17, .14), m, .05)]
    return [gira(k + cruz(0, -.02, 1.52, .42, .085, m, .10), (0, -.38, 0), (0, 0, 1.0))]


def escudo():
    def contorno(e):
        p = [(-.86, 1.86), (0, 2.02), (.86, 1.86), (.86, 1.02), (.46, .36), (0, .06), (-.46, .36), (-.86, 1.02)]
        return rounded([(x * e, 1.05 + (z - 1.05) * e) for x, z in p], .22, 8)
    return [extrude(contorno(1), .30, ouro(), .09), extrude(contorno(.84), .20, V('#4f6bff', .3, .6, .1), .06, (0, -.12, 0)), *cruz(0, -.24, 1.10, 1.0, .19, V(BRANCO, .3, .5, .1), .12)]


def codigo():
    return [*painel(2.2, 1.66, .98, '#22264a', '#3a3f70'), *linhas([(x * 1.32, .86 + z * 1.12, c * 1.3, k) for x, z, c, k in CODIGO], -.10)]


def tag():
    """</> gigante."""
    m, c = V(ROXO, .3, .6, .12), V(CIANO, .3, .5, 0, glow=.4)
    return [tube([(s * .55, 0, 1.62), (s * 1.05, 0, 1.0), (s * .55, 0, .38)], .16, m) for s in (-1, 1)] + [tube([(.24, 0, 1.78), (-.24, 0, .22)], .15, c)]


def marca():
    """A marca do canal: a cruz entre os sinais do código."""
    m = V(ROXO, .3, .6, .12)
    return [tube([(s * .62, 0, 1.66), (s * 1.12, 0, 1.02), (s * .62, 0, .38)], .16, m) for s in (-1, 1)] + cruz(0, -.02, 1.0, 1.60, .28, ouro(), .26)


def terminal():
    t = painel(2.2, 1.6, .96, '#12131f', '#2d3050')
    g = luz('#7be3a5', 1.6)
    return [*t, tube([(-.82, -.10, 1.18), (-.60, -.10, 1.02), (-.82, -.10, .86)], .048, g), box((-.28, -.10, .86), (.36, .05, .075), g, .02), *linhas([(-.84, .56, .5, '#5ff2e6'), (-.26, .56, .7, '#ece8ff')], -.10)]


def bug():
    verm, preto = V('#ff4f4a', .25, .8, .1), V(TINTA, .25, .7, 0)
    casco = shape(lambda d: (d.x * .82, d.y * .92, (d.z if d.z > 0 else d.z * .2) * .74), verm, (0, .1, .34))
    out = [casco, tube([(0, -.72, .52), (0, -.30, .99), (0, .2, 1.09), (0, .8, .72)], .03, preto), ball((0, -.86, .46), (.44, .34, .36), preto)]
    for x, y, r in ((-.40, -.24, .15), (.40, -.24, .15), (-.46, .30, .17), (.46, .30, .17)):
        z = .34 + .74 * math.sqrt(max(0, 1 - (x / .82) ** 2 - ((y - .1) / .92) ** 2))
        out.append(ball((x, y, z), (r, r, .05), preto, rot=(-(y - .1) * -.7, x * .8, 0)))
    for s in (-1, 1):
        out += [tube([(s * .6, y, .30), (s * 1.0, y - .06, .34), (s * 1.10, y - .10, .05)], .055, preto) for y in (-.38, .12, .60)]
        out += [tube([(s * .18, -1.0, .74), (s * .34, -1.14, 1.04)], .035, preto), ball((s * .35, -1.15, 1.07), .075, preto), ball((s * .17, -1.15, .54), (.115, .06, .13), V('#ffffff', .2, .6, 0)), ball((s * .15, -1.205, .54), (.055, .03, .07), preto)]
    return out


def wifi():
    m = V(AZUL, .3, .6, .1)
    out = [ball((0, 0, .34), .20, m)]
    for r in (.66, 1.12, 1.58):
        out.append(tube([(r * math.sin(a), 0, .30 + r * math.cos(a)) for a in [math.radians(-46 + 92 * i / 8) for i in range(9)]], .125, m))
    return out


def roteador():
    casco = V(BRANCO, .35, .5, .1)
    out = [box((0, 0, .30), (1.9, .90, .38), casco, .16, seg=8), box((0, -.44, .30), (1.4, .06, .10), V(TINTA, .3, .5, 0), .02)]
    out += [ball((-.5 + i * .25, -.475, .30), (.034, .02, .034), luz('#7be3a5', 3), detail=3) for i in range(5)]
    for x, a in ((-.76, -.14), (0, 0), (.76, .14)):
        out += [tube([(x, .34, .42), (x + a, .36, 1.62)], .07, V('#3a3f66', .35, .5, 0))]
    for r in (.30, .52):
        out.append(tube([(r * math.sin(a), .3, 1.60 + r * math.cos(a)) for a in [math.radians(-42 + 84 * i / 6) for i in range(7)]], .05, V(CIANO, .4, .3, 0, glow=.7)))
    return out


def engrenagem():
    pts, n = [], 8
    for i in range(n):
        a = 2 * PI * i / n
        for da, r in ((-.27, .80), (-.17, 1.04), (.17, 1.04), (.27, .80)):
            t = a + da + PI / 2 + PI / n
            pts.append((r * math.cos(t), r * math.sin(t)))
    furo = [(.36 * math.cos(-2 * PI * i / 40), .36 * math.sin(-2 * PI * i / 40)) for i in range(40)]
    return [extrude([rounded(pts, .12, 4), furo], .46, V('#8a90b5', .3, .6, 0, metal=.25), .09, (0, 0, 1.06))]


def lampada():
    vidro = V('#ffe07a', .15, .9, 0, glow=1.0)
    bulbo = lathe([(0, 1.0), (.26, .98), (.34, 1.0), (.42, 1.18), (.64, 1.44), (.70, 1.70), (.62, 1.98), (.40, 2.20), (0, 2.30)], vidro, (0, 0, -.16))
    rosca = [puck((0, 0, z), .33, .13, V('#aab0c8', .3, .6, 0, metal=.4), .05) for z in (.76, .62, .48)]
    raios = [tube([(math.sin(a) * .98, 0, 1.50 + math.cos(a) * .98), (math.sin(a) * 1.22, 0, 1.50 + math.cos(a) * 1.22)], .055, V(OURO, .3, .5, 0, glow=.6)) for a in (-1.45, -.85, .85, 1.45)]
    return [bulbo, *rosca, puck((0, 0, .36), .17, .14, V(TINTA, .4, .3, 0), .05), *raios]


def cursor():
    p = [(-.55, 1.98), (-.55, .42), (-.16, .76), (.12, .10), (.42, .22), (.14, .90), (.66, .94)]
    return [extrude(rounded(p, .07), .24, V(BRANCO, .3, .6, .1), .07), extrude(rounded([(x * 1.17 + .01, 1.02 + (z - 1.02) * 1.14) for x, z in p], .10), .14, V(TINTA, .3, .6, 0), .05, (0, .10, 0))]


def mouse():
    c = shape(lambda d: (d.x * .58, d.y * .92, (d.z if d.z > 0 else d.z * .25) * .56), V(BRANCO, .3, .6, .1), (0, 0, .16), detail=6)
    return [gira([c, tube([(0, -.88, .30), (0, -.60, .52), (0, -.16, .705)], .016, V(CINZA, .4, .3, 0)), box((0, -.52, .58), (.12, .30, .14), V(ROXO, .3, .6, 0), .055, (.42, 0, 0)), tube([(0, .88, .3), (.05, 1.3, .16), (-.4, 1.7, .08)], .045, V(CINZA, .4, .3, 0))], (0, 0, .5))]


def teclado():
    out = [box((0, 0, .13), (2.4, .98, .22), V(LILAS, .35, .5, 0), .09)]
    cores = {(0, 0): CORAL, (3, 11): VERDE, (2, 11): ROXO}
    for j in range(3):
        for i in range(12):
            out.append(box((-1.045 + i * .19, .30 - j * .20, .27), (.155, .165, .11), V(cores.get((j, i), BRANCO), .4, .3, .05), .04, seg=3))
    out += [box((-.1, -.31, .27), (1.1, .165, .11), V(BRANCO, .4, .3, .05), .04), box((.86, -.31, .27), (.52, .165, .11), V(ROXO, .4, .3, .05), .04), box((-.92, -.31, .27), (.36, .165, .11), V(CIANO, .4, .3, .05), .04)]
    return [gira(out, (.42, 0, 0), (0, 0, .1))]


def fone():
    esc, al = V(TINTA, .35, .6, .05), V(ROXO, .4, .4, .1)
    out = [tube([(-.84, 0, .74), (-.80, 0, 1.42), (-.42, 0, 1.92), (0, 0, 2.05), (.42, 0, 1.92), (.80, 0, 1.42), (.84, 0, .74)], .11, esc)]
    for s in (-1, 1):
        out += [puck((s * .84, 0, .66), .46, .30, esc, .12, (0, PI / 2, 0)), puck((s * .66, 0, .66), .40, .20, al, .09, (0, PI / 2, 0)), puck((s * 1.0, 0, .66), .24, .06, al, .02, (0, PI / 2, 0))]
    return out


def microfone():
    corpo, grade = V(TINTA, .3, .6, 0), V('#8a90b5', .35, .6, 0, metal=.4)
    cab = shape(lambda d: (d.x * .46, d.y * .46, d.z * .56), grade, (0, 0, 1.62), detail=5)
    aneis = [ring((0, 0, 1.62 + h), .46 * math.sqrt(1 - (h / .56) ** 2) + .004, .016, V('#5d6284', .4, .4, 0)) for h in (-.36, -.24, -.12, 0, .12, .24, .36)]
    return [cab, *aneis, puck((0, 0, 1.12), .42, .13, ouro(), .05), lathe([(0, .44), (.24, .46), (.36, 1.04), (.36, 1.10), (0, 1.10)], corpo), tube([(0, 0, .5), (0, .02, .12)], .07, grade), puck((0, 0, .08), .54, .15, corpo, .06)]


def camera_foto():
    corpo, lente = V(TINTA, .4, .5, 0), V('#8a90b5', .3, .6, 0, metal=.3)
    return [box((0, 0, .80), (1.90, .70, 1.24), corpo, .18, seg=7), box((-.05, .02, 1.50), (.66, .52, .30), corpo, .10), box((0, -.03, .82), (1.92, .70, .50), V('#5a4bd6', .5, .3, 0), .06), puck((0, -.42, .80), .52, .34, lente, .08, (PI / 2, 0, 0)), puck((0, -.60, .80), .42, .16, corpo, .06, (PI / 2, 0, 0)),
            ball((0, -.62, .80), (.33, .10, .33), V('#4f6bff', .08, 1, 0)), ball((-.11, -.71, .92), (.07, .02, .07), luz('#ffffff', 1.2), detail=3), puck((.66, 0, 1.46), .16, .14, V(CORAL, .35, .5, 0), .05), ball((-.72, -.36, 1.20), (.07, .04, .07), luz('#ff4b3e', 2.4), detail=3)]


def drone():
    c, e = V(BRANCO, .35, .5, .1), V(TINTA, .35, .5, 0)
    out = [box((0, 0, 1.0), (.90, .80, .36), c, .16, seg=7), ball((0, -.42, .90), (.17, .14, .17), e), ball((0, -.53, .90), (.08, .05, .08), V(CIANO, .2, .8, 0, glow=.8))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * .98, sy * .62
            out += [tube([(sx * .36, sy * .26, 1.04), (x, y, 1.12)], .075, c), puck((x, y, 1.18), .12, .26, e, .05), shape(lambda d: (d.x * .52, d.y * .075, d.z * .018), V(ROXO, .4, .3, 0), (x, y, 1.34), (0, 0, .5 * sx)), ball((x, y, 1.36), .055, e)]
        out.append(tube([(sx * .34, -.1, .84), (sx * .48, -.1, .46), (sx * .48, .22, .46)], .04, e))
    return out


def _bateria(n, cor):
    out = [box((0, 0, 1.0), (1.02, .62, 1.80), V('#dfe2f2', .2, .8, 0), .20, seg=8), puck((0, 0, 1.98), .24, .16, V('#8a90b5', .3, .6, 0, metal=.3), .05), box((0, -.27, 1.0), (.84, .14, 1.60), V(TINTA, .3, .6, 0), .06)]
    return out + [box((0, -.345, .40 + i * .40), (.68, .06, .30), V(cor, .35, .5, 0, glow=.9), .025) for i in range(n)]


def bateria():
    return _bateria(1, '#ff4b3e')


def bateria_cheia():
    return _bateria(4, '#4be08e')


def tomada():
    c = V(BRANCO, .35, .5, .1)
    pl = [box((0, 0, 1.24), (.84, .52, .72), V(ROXO, .35, .5, .1), .18, seg=7), *[puck((s * .22, 0, 1.80), .075, .46, V('#cfd3e6', .25, .7, 0, metal=.4), .035) for s in (-1, 1)], tube([(0, 0, .94), (0, 0, .62), (.30, 0, .26), (.86, 0, .16)], .085, c)]
    return [gira(pl, (0, .22, 0), (0, 0, 1.0))]


def foguete():
    c, v = V(BRANCO, .3, .6, .1), V(CORAL, .3, .6, .1)
    out = [lathe([(0, .50), (.30, .50), (.46, .80), (.52, 1.20), (.44, 1.66), (.24, 2.04), (0, 2.26)], c), lathe([(0, 2.27), (.12, 2.18), (.27, 2.0), (.375, 1.80), (.36, 1.78), (0, 1.78)], v),
           puck((0, -.47, 1.36), .22, .10, ouro(), .04, (PI / 2 - .06, 0, 0)), ball((0, -.52, 1.36), (.155, .05, .155), V('#4f9dff', .1, 1, 0)), lathe([(0, .36), (.22, .34), (.29, .50), (0, .52)], V(TINTA, .4, .4, 0)),
           lathe([(0, -.06), (.10, .10), (.20, .30), (.13, .40), (0, .40)], V('#ff9d42', .4, 0, 0, glow=2.2)), lathe([(0, .10), (.06, .20), (.11, .32), (.06, .40), (0, .40)], V('#ffe28a', .4, 0, 0, glow=2.6), (0, -.14, 0))]
    for a in (0, 2.2, -2.2):
        f = extrude(rounded([(.36, 1.02), (.80, .52), (.82, .22), (.34, .58)], .06), .12, v, .045)
        f.rotation_euler = (0, 0, a - PI / 2 + .35)
        out.append(f)
    return [gira(out, (0, .30, 0), (0, 0, 1.05))]


def satelite():
    c, p = ouro(), V('#3b5bdb', .25, .8, 0)
    out = [box((0, 0, 1.0), (.62, .62, .78), c, .10), shape(lambda d: (d.x * .40, d.y * .40, (d.z if d.z < 0 else 0) * .22), V(BRANCO, .35, .5, .1), (0, 0, 1.66)), tube([(0, 0, 1.4), (0, 0, 1.72)], .03, V(CINZA)), ball((0, 0, 1.76), .06, V(CORAL))]
    for s in (-1, 1):
        out += [tube([(s * .3, 0, 1.0), (s * .52, 0, 1.0)], .05, V(CINZA)), *[box((s * (.76 + i * .42), 0, 1.0), (.38, .06, .70), p, .02) for i in range(2)]]
        out += [box((s * (.76 + i * .42), -.035, 1.0 + z), (.38, .01, .018), V('#9db4ff', .4, .3, 0), .004) for i in range(2) for z in (-.17, 0, .17)]
    return [gira(out, (.15, -.36, 0), (0, 0, 1.0))]


def sino():
    m = ouro()
    b = [lathe([(0, 1.90), (.12, 1.90), (.22, 1.80), (.50, 1.62), (.62, 1.24), (.68, .74), (.92, .50), (.90, .40), (0, .40)], m), ball((0, 0, .32), .20, V('#e08900', .3, .5, 0)), ring((0, 0, 1.98), .12, .055, m, (PI / 2, 0, 0))]
    return [gira(b, (0, -.16, 0), (0, 0, 1.9)), ball((.66, -.40, 1.72), .30, V('#ff4f4a', .3, .7, .1)), text('1', .42, .05, V(BRANCO, .4, .3, 0, glow=.5), (.68, -.71, 1.71))]


def _squircle(d, n=3.0):
    return d * (abs(d.x) ** n + abs(d.y) ** n + abs(d.z) ** n) ** (-1 / n)


def _balao(w, h, d, m, loc, lado):
    b = shape(lambda v: tuple(c * s for c, s in zip(_squircle(v), (w, d, h))), m)
    t = tube([(lado * w * .40, 0, -h * .7), (lado * w * .62, 0, -h * 1.10), (lado * w * .86, 0, -h * 1.32)], .20, m, [1.3, .8, .15])
    o = melt([b, t], .035, 10, m)
    o.location = loc
    return o


def chat():
    return [_balao(1.02, .72, .40, V(VERDE, .3, .6, .15), (-.10, 0, 1.18), -1), *[ball((-.10 + x, -.40, 1.20), (.13, .08, .13), V(BRANCO, .35, .4, 0, glow=.3)) for x in (-.40, 0, .40)]]


def coracao():
    def f(d):
        a = math.atan2(d.x, d.z)
        k = math.hypot(d.x, d.z)
        x = 16 * math.sin(a) ** 3 / 17
        z = (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17
        e = k ** .8
        return (x * e * 1.05, d.y * .42 * (1 - .15 * k), z * e * 1.02 + .02)
    o = shape(f, V('#ff4f68', .22, .8, .2), (0, 0, 1.12), detail=6)
    s = o.modifiers.new('s', 'SMOOTH')
    s.factor, s.iterations = .5, 6
    apply([o])
    return [o]


def curtir():
    pele, manga = V('#ffd09a', .45, .2, .25), V(AZUL, .35, .5, .1)
    m = melt([box((.22, 0, .92), (1.0, .60, .96), pele, .26), tube([(-.05, 0, 1.24), (.04, -.02, 1.70), (.10, -.02, 2.0)], .22, pele, [1.1, 1, .9]), *[tube([(.10, -.18, .56 + i * .26), (.74, -.20, .56 + i * .26)], .155, pele) for i in range(4)]], .04, 8)
    return [m, box((-.66, 0, .90), (.50, .76, 1.14), manga, .12)]


def email():
    c = V(BRANCO, .4, .4, .1)
    out = [box((0, 0, .86), (2.1, .26, 1.44), c, .10), tube([(-.96, -.15, 1.48), (0, -.17, .82), (.96, -.15, 1.48)], .035, V(CINZA, .4, .3, 0)), ball((0, -.16, .86), (.27, .08, .27), V('#ff4f4a', .3, .6, .1)), *cruz(0, -.25, .85, .30, .07, V(CREME, .4, .3, 0), .03)]
    return out


def pasta():
    m, e = V('#ffb93d', .35, .5, .12), V('#f09a1a', .4, .4, .1)
    return [box((0, .10, .82), (2.0, .16, 1.42), e, .10), box((-.52, .10, 1.52), (.86, .16, .34), e, .09), box((.03, 0, 1.0), (1.72, .05, 1.30), V(PAPEL, .6, .1, .1), .02), gira([box((0, 0, .60), (2.08, .16, 1.20), m, .10)], (.16, 0, 0), (0, -.12, 0))]


def arquivo():
    p = [(-.74, 2.06), (.36, 2.06), (.78, 1.64), (.78, .04), (-.74, .04)]
    return [extrude(rounded(p, .08), .18, V(BRANCO, .45, .3, .1), .05), extrude(rounded([(.36, 2.02), (.36, 1.64), (.74, 1.64)], .03), .16, V(CINZA, .4, .4, 0), .03, (0, -.05, 0)), *[box((-.08 - .06 * (i % 2), -.10, 1.36 - i * .24), (1.0 - .12 * (i % 2), .03, .085), V('#8f7bff' if i % 3 else CORAL, .4, .3, 0), .012) for i in range(5)]]


def lixeira():
    m = V('#7d85ad', .35, .5, 0)
    return [lathe([(0, .02), (.52, .02), (.58, .08), (.72, 1.50), (.68, 1.54), (0, 1.50)], m), *[tube([(math.sin(a) * .58, -math.cos(a) * .58, .22), (math.sin(a) * .70, -math.cos(a) * .70, 1.36)], .035, V('#5d6488', .4, .4, 0)) for a in (-1.0, -.5, 0, .5, 1.0)], puck((0, 0, 1.62), .82, .16, m, .07), tube([(-.24, 0, 1.68), (-.22, 0, 1.88), (.22, 0, 1.88), (.24, 0, 1.68)], .055, V('#5d6488', .4, .4, 0))]


def lupa():
    m = V(ROXO, .3, .6, .1)
    k = [ring((0, 0, 1.40), .62, .12, m, (PI / 2, 0, 0)), puck((0, 0, 1.40), .60, .06, V('#cfeaff', .05, 1, 0), .02, (PI / 2, 0, 0)), tube([(0, 0, .72), (0, 0, .56)], .10, V('#cfd3e6', .3, .6, 0, metal=.3)), tube([(0, 0, .56), (0, 0, -.16)], .15, V(TINTA, .35, .5, 0)), tube([(-.34, -.05, 1.62), (-.16, -.05, 1.78)], .04, luz('#ffffff', .9))]
    return [gira(k, (0, -.72, 0), (0, 0, 1.0))]


def ampulheta():
    mad, vidro, areia = V(MADEIRA, .4, .5, .05), V('#d9efff', .06, 1, 0), V('#ffc35a', .6, .1, .1)
    out = [puck((0, 0, z), .74, .17, mad, .07) for z in (.10, 2.02)] + [tube([(math.sin(a) * .62, -math.cos(a) * .62, .16), (math.sin(a) * .62, -math.cos(a) * .62, 1.96)], .05, mad) for a in (.9, 2.4, -.9, -2.4)]
    out += [lathe([(0, .20), (.50, .22), (.52, .50), (.30, .86), (.07, 1.06), (.30, 1.26), (.52, 1.62), (.50, 1.90), (0, 1.92)], vidro)]
    return out + [lathe([(0, .19), (.53, .21), (.545, .46), (.30, .60), (0, .74)], areia), lathe([(0, 1.05), (.09, 1.07), (.32, 1.26), (.46, 1.42), (0, 1.46)], areia)]


def despertador():
    m, c = V(CORAL, .3, .6, .1), V(BRANCO, .35, .4, .1)
    out = [puck((0, 0, .98), .82, .50, m, .16, (PI / 2, 0, 0)), puck((0, -.24, .98), .66, .10, c, .03, (PI / 2, 0, 0)), tube([(0, -.32, .98), (0, -.32, 1.40)], .045, V(TINTA)), tube([(0, -.32, .98), (.28, -.32, .86)], .045, V(TINTA)), ball((0, -.33, .98), .075, V(TINTA))]
    out += [ball((math.sin(a) * .54, -.30, .98 + math.cos(a) * .54), (.035, .02, .035), V(TINTA), detail=3) for a in [PI * i / 6 for i in range(12)]]
    for s in (-1, 1):
        out += [shape(lambda d: (d.x * .34, d.y * .34, (d.z if d.z > 0 else 0) * .30), ouro(), (s * .56, 0, 1.68), (0, s * .62, 0)), tube([(s * .46, 0, .36), (s * .64, 0, .06)], .08, V(TINTA))]
    return [*out, tube([(-.14, 0, 1.84), (-.12, 0, 2.02), (.12, 0, 2.02), (.14, 0, 1.84)], .045, V(TINTA))]


def calendario():
    out = [box((0, 0, .92), (1.84, .30, 1.70), V(BRANCO, .4, .4, .1), .12), box((0, -.03, 1.56), (1.84, .30, .46), V(CORAL, .35, .5, .1), .12)]
    out += [tube([(x, -.02, 1.62), (x, -.10, 1.90)], .06, V(TINTA)) for x in (-.5, .5)]
    for i in range(12):
        out.append(box((-.60 + (i % 4) * .40, -.165, 1.10 - (i // 4) * .34), (.26, .05, .23), V(ROXO if i == 6 else '#d9d3f0', .4, .3, 0), .02))
    return out


def qr():
    out = [box((0, 0, 1.0), (1.96, .18, 1.96), V(BRANCO, .4, .4, .1), .12)]
    k, rnd, n = V(TINTA, .4, .4, 0), random.Random(7), 9
    alto = {(i, j) for i in range(n) for j in range(n)}
    for ox, oz in ((0, 0), (6, 0), (0, 6)):
        cx, cz = -.66 + (ox + 1) * .165, 1.66 - (oz + 1) * .165
        out += [box((cx, -.10, cz), (.48, .05, .48), k, .02), box((cx, -.115, cz), (.31, .05, .31), V(BRANCO, .4, .4, .1), .02), box((cx, -.13, cz), (.16, .05, .16), V(ROXO, .4, .4, 0), .02)]
        alto -= {(ox + a, oz + b) for a in range(-1, 4) for b in range(-1, 4)}
    return out + [box((-.66 + i * .165, -.10, 1.66 - j * .165), (.15, .05, .15), k, .02, seg=2) for i, j in sorted(alto) if rnd.random() < .56]


def carrinho():
    m, r = V(AZUL, .3, .6, .1), V(TINTA, .35, .5, 0)
    out = [tube([(-1.16, 0, 1.80), (-.86, 0, 1.78), (-.52, 0, .66), (.72, 0, .62)], .07, r)]
    cesta = extrude(rounded([(-.80, 1.52), (1.02, 1.52), (.78, .80), (-.58, .80)], .08), .78, m, .07)
    out += [cesta, *[tube([(-.62 + i * .32, -.42, 1.44), (-.48 + i * .27, -.42, .90)], .028, V('#a9c8ff', .4, .4, 0)) for i in range(6)]]
    out += [box((-.25, .02, 1.72), (.5, .42, .5), V(CORAL, .35, .5, .1), .06), box((.36, 0, 1.66), (.44, .4, .4), ouro(), .05)]
    return out + [puck((x, y, .24), .20, .12, r, .05, (PI / 2, 0, 0)) for x in (-.38, .60) for y in (-.28, .28)]


def presente():
    c, f = V(ROXO, .35, .5, .12), ouro()
    out = [box((0, 0, .66), (1.50, 1.36, 1.20), c, .08), box((0, 0, 1.34), (1.68, 1.54, .34), V('#9279ff', .35, .5, .12), .08), box((0, 0, .72), (.30, 1.40, 1.30), f, .04), box((0, 0, 1.36), (.32, 1.58, .37), f, .04)]
    return out + [gira([ring((s * .34, 0, 1.72), .24, .085, f, (PI / 2, 0, 0), (1.3, .8, 1))], (0, s * .30, 0), (0, 0, 1.6)) for s in (-1, 1)] + [ball((0, 0, 1.62), (.15, .15, .13), f)]


def moeda():
    return [gira([puck((0, 0, 1.0), .96, .26, ouro(), .09, (PI / 2, 0, 0)), ring((0, -.13, 1.0), .78, .05, V('#f29f05', .3, .5, .1), (PI / 2, 0, 0)), text('$', 1.15, .10, V('#e08900', .3, .5, .1), (0, -.17, 1.0))], (0, 0, .28), (0, 0, 1))]


def trofeu():
    m = ouro()
    out = [lathe([(0, .86), (.14, .86), (.18, 1.0), (.52, 1.26), (.66, 1.62), (.68, 2.04), (.60, 2.06), (0, 1.96)], m), lathe([(0, .30), (.42, .32), (.40, .44), (.14, .56), (.12, .88), (0, .88)], m), box((0, 0, .17), (1.06, .90, .32), V('#4a2f6e', .35, .5, .05), .07)]
    for s in (-1, 1):
        out.append(tube([(s * .62, 0, 1.90), (s * 1.0, 0, 1.84), (s * .92, 0, 1.44), (s * .42, 0, 1.24)], .075, m))
    return out + cruz(0, -.66, 1.62, .46, .10, V(BRANCO, .3, .5, 0), .06)


def estrela():
    pts = []
    for i in range(10):
        a, r = PI / 2 + i * PI / 5, 1.06 if i % 2 == 0 else .50
        pts.append((r * math.cos(a), r * math.sin(a)))
    return [extrude(rounded(pts, .16, 7), .44, V('#ffcb3d', .25, .7, .1), .16, (0, 0, 1.0))]


def alvo():
    out = [puck((0, .02 * i, 1.02), r, .20, V(c, .35, .5, .05), .05, (PI / 2, 0, 0)) for i, (r, c) in enumerate(((.30, '#ff4f4a'), (.56, BRANCO), (.80, '#ff4f4a'), (1.02, BRANCO)))]
    return out + [tube([(.02, -.10, 1.04), (.78, -.86, 1.66)], .045, V(MADEIRA)), *[extrude(rounded([(0, 0), (.30, .10), (.34, -.08), (.04, -.16)], .02), .03, V(AZUL), .01, (.68, -.76, 1.60 + s * .05), (0, -.5, s * .6)) for s in (-1, 1)]]


def caneca():
    c = V(CORAL, .35, .6, .12)
    out = [lathe([(0, 0), (.58, 0), (.66, .08), (.70, 1.34), (.66, 1.42), (.60, 1.38), (.58, 1.18), (0, 1.18)], c), puck((0, 0, 1.20), .60, .06, V('#4a2c1d', .2, .8, 0), .02), ring((.82, 0, .72), .34, .105, c, (PI / 2, 0, 0)), *cruz(0, -.70, .74, .58, .13, V(CREME, .4, .3, 0), .05)]
    return out + [tube([(x, 0, 1.52), (x + .10, 0, 1.76), (x - .04, 0, 1.98), (x + .06, 0, 2.18)], .045, V('#ffffff', .8, 0, 0, glow=.25), [.6, 1, .9, .3]) for x in (-.2, .16)]


def disquete():
    c = V('#4f6bff', .35, .5, .1)
    return [extrude(rounded([(-.92, .06), (.92, .06), (.92, 1.66), (.68, 1.92), (-.92, 1.92)], .08), .24, c, .06), box((.0, -.10, 1.56), (1.0, .10, .60), V('#cfd3e6', .3, .6, 0, metal=.3), .04), box((.24, -.14, 1.56), (.22, .06, .42), V(TINTA), .02), box((0, -.10, .60), (1.40, .10, .88), V(BRANCO, .45, .3, .1), .04), *[box((0, -.155, .78 - i * .20), (1.12, .02, .05), V('#a9a3c9', .5, .2, 0), .008) for i in range(3)]]


def oculos_vr():
    c = V(BRANCO, .3, .6, .1)
    return [box((0, 0, 1.0), (1.86, .90, 1.0), c, .34, seg=9), box((0, -.42, 1.0), (1.62, .22, .76), V('#141a33', .1, 1, 0), .10, seg=7), tube([(-.88, .1, 1.05), (-.96, .8, 1.1), (0, 1.4, 1.16), (.96, .8, 1.1), (.88, .1, 1.05)], .12, V(TINTA, .5, .3, 0)), *[ball((x, -.535, 1.0), (.10, .03, .10), luz(CIANO, 1.8)) for x in (-.4, .4)]]


def controle():
    c = V(ROXO, .3, .6, .12)
    corpo = melt([box((0, 0, 1.0), (1.5, .52, .80), c, .24), ball((-.76, 0, .82), (.44, .36, .62), c, (0, .38, 0)), ball((.76, 0, .82), (.44, .36, .62), c, (0, -.38, 0))], .04, 10)
    b = V(BRANCO, .35, .4, 0)
    out = [corpo, box((-.60, -.34, 1.08), (.36, .10, .12), b, .03), box((-.60, -.34, 1.08), (.12, .10, .36), b, .03)]
    return out + [ball((.60 + dx, -.36, 1.08 + dz), (.085, .05, .085), V(k, .3, .5, 0)) for dx, dz, k in ((0, .16, '#ffc233'), (0, -.16, '#35c07d'), (.16, 0, '#ff4f4a'), (-.16, 0, '#4f9dff'))] + [puck((x, -.32, .76), .17, .14, V(TINTA), .05, (PI / 2, 0, 0)) for x in (-.27, .27)]


def grafico():
    out = [box((0, 0, .06), (2.2, .60, .12), V(LILAS, .4, .4, .1), .05)]
    out += [box((-.78 + i * .52, 0, .12 + h / 2), (.36, .40, h), V(c, .3, .6, .1), .09) for i, (h, c) in enumerate(((.46, '#5ff2e6'), (.80, '#4f9dff'), (1.16, '#8f7bff'), (1.62, '#ff7ab8')))]
    return out + [tube([(-.98, -.36, .74), (-.40, -.36, 1.10), (.06, -.36, 1.02), (.80, -.36, 2.0)], .055, ouro()), extrude(rounded([(0, .22), (.22, -.12), (-.22, -.12)], .03), .12, ouro(), .035, (.88, -.36, 2.06), (0, .62, 0))]


def play():
    return [box((0, 0, 1.0), (2.2, .40, 1.56), V('#ff4f4a', .3, .7, .1), .19, seg=9), extrude(rounded([(-.28, .42), (.46, 0), (-.28, -.42)], .08), .22, V(BRANCO, .3, .6, .1), .06, (0, -.20, 1.0))]


def _sinal(t, cor, z=1.0):
    return [text(t, 2.7, .42, V(cor, .28, .7, .1), (0, 0, z), bevel=.07)]


def interroga():
    m = V(ROXO, .28, .7, .1)
    return [tube([(-.60, 0, 1.52), (-.50, 0, 1.94), (-.04, 0, 2.18), (.48, 0, 1.98), (.58, 0, 1.56), (.26, 0, 1.18), (.02, 0, .94), (0, 0, .66)], .20, m), ball((0, 0, .20), .24, m)]


def exclama():
    return _sinal('!', CORAL)


def certo():
    return [puck((0, .06, 1.0), 1.0, .34, V(VERDE, .3, .6, .1), .13, (PI / 2, 0, 0)), tube([(-.46, -.18, .98), (-.12, -.20, .66), (.50, -.18, 1.38)], .125, V(BRANCO, .35, .5, .1))]


def errado():
    return [puck((0, .06, 1.0), 1.0, .34, V('#ff4f4a', .3, .6, .1), .13, (PI / 2, 0, 0)), *[tube([(-.38 * s, -.19, 1.38), (.38 * s, -.19, .62)], .125, V(BRANCO, .35, .5, .1)) for s in (-1, 1)]]


def raio():
    return [extrude(rounded([(.20, 2.10), (-.66, .92), (-.08, .92), (-.32, .02), (.70, 1.28), (.10, 1.28), (.52, 2.10)], .06), .34, V('#ffc72e', .25, .7, .05), .10)]


def _chama(z=0, e=1.0, y=0):
    def f(d):
        t = (d.z + 1) / 2
        r = math.sin(PI * min(1, t ** .72)) ** .8 * .62 + .02
        q = math.hypot(d.x, d.y) or 1
        return ((d.x / q * r + .10 * math.sin(t * 5)) * e, d.y / q * r * .72 * e + y, (t * 2.0) * e + z)
    return f


def fogo():
    a = shape(_chama(), V('#ff5a36', .35, .3, .1, glow=.7), detail=6)
    b = shape(_chama(.04, .70, -.16), V('#ffa53d', .35, .3, .1, glow=.9), detail=6)
    return [a, b, shape(_chama(.06, .42, -.30), V('#ffe07a', .35, .3, .1, glow=1.3), detail=6)]


def ponte():
    m, c = V(CORAL, .35, .5, .1), V('#ffb09f', .4, .4, .1)
    out = [tube([(-1.5, 0, .62), (0, 0, .82), (1.5, 0, .62)], .11, c), box((0, 0, .70), (2.5, .74, .12), V(LILAS, .4, .4, .1), .05)]
    for s in (-1, 1):
        out += [box((s * .72, y, 1.02), (.15, .15, 2.0), m, .05) for y in (-.36, .36)] + [box((s * .72, 0, 1.78), (.15, .80, .14), m, .05)]
    for y in (-.36, .36):
        out += [tube([(-1.45, y, .72), (-.72, y, 1.94)], .035, c), tube([(-.72, y, 1.94), (-.36, y, 1.22), (0, y, 1.02), (.36, y, 1.22), (.72, y, 1.94)], .035, c), tube([(.72, y, 1.94), (1.45, y, .72)], .035, c)]
        out += [tube([(x, y, .74), (x, y, 1.02 + 1.55 * x * x)], .018, c) for x in (-.5, -.25, 0, .25, .5)]
    return out


def cubo():
    m = [V(c, .3, .6, .1) for c in ('#4f9dff', '#8f7bff', '#5ff2e6', '#ff7ab8')]
    return [box((x, y, z), (.66, .66, .66), m[i % 4], .11) for i, (x, y, z) in enumerate(((-.36, 0, .33), (.36, .02, .33), (0, .0, 1.03), (.38, .5, 1.03)))]


# --- fé ------------------------------------------------------------------------

def biblia():
    capa, pag = V('#7a2f3a', .5, .3, .05), V(PAPEL, .7, .1, .1)
    k = [box((0, .20, 1.04), (1.56, .10, 2.04), capa, .045), box((0, -.20, 1.04), (1.56, .10, 2.04), capa, .045), box((.03, 0, 1.04), (1.44, .32, 1.92), pag, .03), box((-.75, 0, 1.04), (.10, .50, 2.04), capa, .045)]
    k += cruz(.03, -.26, 1.12, .92, .15, ouro(), .06) + [box((.42, -.02, -.02), (.12, .03, .26), V(CORAL, .5, .2, .1), .01), *[box((.03, -.255, 1.04 + s * .90), (1.24, .02, .03), ouro(), .008) for s in (-1, 1)]]
    return [gira(k, (0, 0, .34))]


def biblia_aberta():
    capa, pag = V('#7a2f3a', .5, .3, .05), V(PAPEL, .7, .1, .1)
    out = []
    for s in (-1, 1):
        def folha(u, v, s=s):
            x = u * 1.10
            return (s * x, -.62 + v * 1.36, .10 + .26 * math.sin(PI * min(1, u * 1.04)) ** .8 * (1 - .30 * u))
        out += [sheet(folha, pag, 26, 4, .10), box((s * .58, .06, .05), (1.20, 1.50, .07), capa, .03)]
        for i in range(6):
            y = .50 - i * .19
            out.append(tube([(s * x, y, .125 + .26 * math.sin(PI * min(1, x / 1.10 * 1.04)) ** .8 * (1 - .30 * x / 1.10) + .10) for x in (.24, .5, .76, .94 - .1 * (i % 2))], .016, V('#a98a63', .7, 0, 0)))
    out += [box((0, -.02, .13), (.05, 1.40, .10), capa, .02), tube([(.02, -.60, .22), (.03, -.80, .12), (.05, -.96, -.02)], .035, V(CORAL, .5, .2, .1))]
    return [gira(out, (.62, 0, 0), (0, 0, 0))]


def cruz_madeira():
    m = V('#9a5a30', .5, .35, .05)
    return [*cruz(0, 0, 1.18, 2.10, .32, m), shape(lambda d: (d.x * .98, d.y * .66, (d.z if d.z > 0 else 0) * .32), V('#7ccb5b', .7, .05, .2), (0, 0, 0))]


def cruz_ouro():
    return cruz(0, 0, 1.10, 2.10, .36, ouro())


def igreja():
    parede, telha, quente, porta, grama = V('#fffaf2', .55, .15, .25), V(ROXO, .4, .4, .12), mat('#ffc65c', .3, .4, 0, glow=1.3), V(MADEIRA, .5, .25, .1), V('#7ccb5b', .7, .05, .2)
    out = [puck((0, .1, .10), 1.30, .20, grama, .09), extrude([(-.72, 0), (.72, 0), (.72, .80), (0, 1.42), (-.72, .80)], 1.3, parede, .05, (0, .24, .18))]
    out += [box((s * .42, .24, 1.33), (1.10, 1.52, .13), telha, .055, (0, s * .71, 0)) for s in (-1, 1)] + [box((0, -.48, 1.02), (.58, .46, 1.70), parede, .06)]
    ch = lathe([(0, .62), (.05, .58), (.46, .02), (.44, -.04), (0, -.04)], telha, (0, -.48, 1.88), (0, 0, PI / 4), 4)
    soften(ch, 30)

    def arco(w, h, d, m, loc):
        return extrude([(-w, 0), (w, 0)] + [(w * math.cos(PI * i / 16), h + w * math.sin(PI * i / 16)) for i in range(17)], d, m, .015, loc)
    out += [ch, *cruz(0, -.48, 2.66, .44, .08, ouro()), arco(.17, .36, .10, porta, (0, -.71, .18)), arco(.10, .14, .08, quente, (0, -.71, 1.32)), arco(.09, .22, .08, quente, (-.50, -.42, .56)), arco(.09, .22, .08, quente, (.50, -.42, .56))]
    return out + [melt([ball((x, -.42, .56), (.22, .22, .30), grama), ball((x, -.42, .84), (.15, .15, .22), grama)], .035, 5) for x in (-1.0, 1.0)]


def pomba():
    b, bico = V(BRANCO, .5, .2, .3), V('#ffa53d', .4, .4, .1)
    corpo = melt([ball((0, 0, 1.0), (.62, .40, .44), b, (0, -.25, 0)), ball((-.52, -.02, 1.38), (.29, .27, .28), b), tube([(.40, 0, .92), (.86, 0, .78), (1.14, 0, .74)], .20, b, [1.1, .85, .5])], .035, 10)
    asa = [melt([tube([(.0, s * .26, 1.12), (.22, s * .62, 1.62), (.46, s * .78, 2.02)], .20, b, [1.0, .9, .4]), tube([(.18, s * .26, 1.10), (.48, s * .58, 1.48), (.82, s * .74, 1.76)], .18, b, [1.0, .9, .4]), tube([(.32, s * .22, 1.02), (.68, s * .48, 1.24), (1.02, s * .60, 1.42)], .15, b, [1, .9, .4])], .035, 6) for s in (-1, 1)]
    ramo = [tube([(-.74, -.10, 1.30), (-1.0, -.16, 1.16), (-1.16, -.18, 1.22)], .022, V('#5a9a4a')), *[ball((-.90 - i * .10, -.15, 1.18 + (.08 if i % 2 else -.05)), (.085, .03, .045), V('#6cc24a', .5, .2, .2), (0, .5 if i % 2 else -.5, 0)) for i in range(4)]]
    return [corpo, *asa, lathe([(0, 0), (.02, .02), (.075, .20), (0, .20)], bico, (-.98, -.02, 1.34), (0, PI / 2 + .2, 0)), ball((-.62, -.255, 1.44), (.042, .03, .05), V(INK, .15, 1, 0)), *ramo]


def ovelha():
    la, cara_, pe = V('#fffaf0', .75, .05, .3, sheen=.4), V('#5b4a4a', .5, .3, .1), V('#4a3a3a', .5, .3, .05)
    rnd = random.Random(3)
    b = [ball((0, .16, .98), (.74, .74, .60), la)]
    for i in range(38):
        t, a = math.acos(1 - 2 * (i + .5) / 38), i * 2.399
        d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
        b.append(ball((d.x * .70, .16 + d.y * .70, .98 + d.z * .56), .235 + rnd.random() * .05, la, detail=3))
    corpo = melt(b, .045, 3)
    cab = ball((0, -.76, 1.22), (.34, .32, .42), cara_, (.18, 0, 0))
    topo = melt([ball((x, -.62, 1.60 + z), .19, la) for x, z in ((-.20, 0), (0, .07), (.20, 0), (-.1, .10), (.1, .1))], .04, 3)
    return [corpo, cab, topo, *[ball((s * .40, -.66, 1.34), (.20, .09, .10), cara_, (0, s * .35, 0)) for s in (-1, 1)], *[eye((s * .14, -1.055, 1.28), .072, yaw=s * .4) for s in (-1, 1)], smile((0, -1.075, 1.08), .07, .016, V('#f7d9d9', .5, .2, 0)),
            *[tube([(x, y, .54), (x, y, .12)], .105, pe) for x in (-.34, .34) for y in (-.18, .52)]]


def leao():
    pelo, juba, claro = V('#f0a94a', .6, .08, .2, sheen=.3), V('#a85a24', .65, .06, .15, sheen=.3), V('#ffe3b5', .6, .08, .2)
    corpo = melt([ball((0, .24, .62), (.50, .52, .60), pelo), ball((0, -.02, .86), (.42, .40, .42), pelo), *[ball((s * .42, .22, .32), (.27, .42, .32), pelo) for s in (-1, 1)], *[tube([(s * .22, -.28, .80), (s * .24, -.42, .16)], .17, pelo) for s in (-1, 1)]], .04, 10)
    j = melt([ball((0, .06, 1.50), (.72, .46, .70), juba)] + [ball((math.sin(a) * .70, .02, 1.50 + math.cos(a) * .68), (.26, .30, .26), juba) for a in [2 * PI * i / 13 for i in range(13)]], .045, 6)
    cab = melt([ball((0, -.26, 1.50), (.52, .44, .48), pelo), ball((0, -.62, 1.34), (.26, .20, .18), claro)], .035, 8)
    return [corpo, j, cab, ball((0, -.80, 1.42), (.11, .07, .075), V('#5b2f22', .2, .9, 0)), smile((0, -.80, 1.26), .10, .020), *[eye((s * .21, -.665, 1.60), .088, yaw=s * .5) for s in (-1, 1)], *[ball((s * .46, -.10, 1.94), (.15, .10, .15), pelo) for s in (-1, 1)], *[ball((x, y, .12), (.19, .24, .13), claro) for x, y in ((-.25, -.52), (.25, -.52), (-.52, -.22), (.52, -.22))], tube([(0, .7, .4), (.46, .96, .56), (.84, .86, 1.0)], .07, pelo), ball((.87, .85, 1.06), (.14, .14, .18), juba)]


def peixe():
    m, n = V('#4f9dff', .25, .7, .15), V('#ffc94d', .35, .5, .1)
    corpo = shape(lambda d: (d.x * .92, d.y * .38, d.z * .60 * (1 - .22 * d.x)), m, (-.14, 0, 1.0), detail=6)
    return [corpo, melt([tube([(.60, 0, 1.0), (1.02, 0, 1.34), (1.18, 0, 1.58)], .15, n, [1, .95, .3]), tube([(.60, 0, 1.0), (1.02, 0, .66), (1.18, 0, .42)], .15, n, [1, .95, .3])], .03, 6), melt([tube([(-.32, 0, 1.50), (.10, 0, 1.76), (.34, 0, 1.52)], .10, n, [.7, 1, .4])], .03, 5), eye((-.62, -.30, 1.12), .10, yaw=-.55), smile((-.80, -.285, .88), .08, .018, bow=.05), ball((-.10, -.38, .90), (.20, .05, .12), n, (0, .4, 0)), *[ball((-1.16 - i * .10, -.05, 1.34 + i * .26), .06 + i * .02, V('#cfeaff', .08, 1, 0)) for i in range(3)]]


def arca():
    c, d, t = V('#b9713c', .5, .3, .06), V('#8a4f27', .55, .25, .05), V('#e0a35c', .5, .3, .06)
    corpo = melt([shape(lambda q: (q.x * 1.24, q.y * .60, (q.z if q.z < 0 else q.z * .1) * .78 + .16 * abs(q.x) ** 3), c, (0, 0, .92), detail=6)], .04, 5)
    out = [corpo, *[tube([(x * 1.24 * math.sqrt(max(0, 1 - (z / .80) ** 2)), -.615 * math.sqrt(max(0, 1 - x * x)) * math.sqrt(max(0, 1 - (z / .80) ** 2)) - .012, .92 - z + .16 * abs(x) ** 3) for x in [-.92 + i * .184 for i in range(11)]], .018, d) for z in (.18, .36, .54)]]
    out += [box((0, .02, 1.18), (1.42, .74, .52), t, .06), *[box((s * .36, .02, 1.60), (.98, .94, .09), d, .035, (0, s * .52, 0)) for s in (-1, 1)], *[box((x, -.36, 1.20), (.20, .05, .22), V(TINTA, .3, .5, 0), .03) for x in (-.42, 0, .42)]]
    out += [ball((-.42, -.40, 1.20), (.075, .06, .085), V('#f0a94a')), ball((.42, -.40, 1.19), (.075, .06, .075), V(BRANCO))]
    return out + [tube([(-1.5 + i * .30, -.52 + .06 * (i % 2), .16 + .06 * (i % 2)) for i in range(11)], .13, V('#4f9dff', .2, .8, .1))]


def arcoiris():
    out = [tube([(r * math.cos(a), 0, .30 + r * math.sin(a)) for a in [PI * i / 12 for i in range(13)]], .088, V(c, .35, .5, .1)) for r, c in ((1.42, '#ff5d5d'), (1.255, '#ffa53d'), (1.09, '#ffd84d'), (.925, '#4fd08a'), (.76, '#4f9dff'), (.595, '#9a7bff'))]
    n = V(BRANCO, .5, .2, .3)
    return out + [melt([ball((s * 1.0 + dx, -.10, .30 + dz), r, n) for dx, dz, r in ((-.28, 0, .26), (0, .10, .33), (.28, 0, .26), (.05, -.08, .28))], .04, 8) for s in (-1, 1)]


def tabuas():
    m, l = V('#b9b3c6', .75, .08, .05), V('#6f6883', .8, 0, 0)
    out = []
    for s in (-1, 1):
        p = [(-.46, .04), (.46, .04), (.46, 1.44)] + [(.46 * math.cos(PI * i / 14), 1.44 + .46 * math.sin(PI * i / 14)) for i in range(1, 14)] + [(-.46, 1.44)]
        k = [extrude(p, .26, m, .05)] + [box((0, -.135, 1.50 - i * .26), (.60 - .08 * (i % 2), .03, .055), l, .01) for i in range(5)]
        o = gira(k, (0, s * .06, s * -.10), (0, 0, 0))
        o.location = (s * .52, 0, 0)
        out.append(o)
    return out


def pergaminho():
    p, r = V('#ffe9bf', .65, .1, .15), V('#c9853f', .45, .4, .05)
    k = [sheet(lambda u, v: ((u - .5) * 1.5, .05 * math.sin(v * PI * 2), 1.80 - 1.56 * v), p, 6, 20, .05), *[box((-.05 * (i % 2), -.06, 1.46 - i * .22), (1.06 - .14 * (i % 2), .02, .05), V('#a07a4a', .7, 0, 0), .008) for i in range(5)]]
    for z in (1.84, .20):
        k += [puck((0, 0, z), .16, 1.56, p, .04, (0, PI / 2, 0)), *[puck((s * .90, 0, z), .10, .28, r, .05, (0, PI / 2, 0)) for s in (-1, 1)]]
    return [gira(k, (0, 0, .15))]


def coroa():
    m, claro, n = ouro(), V('#ffd66b', .25, .6, .08), 7

    def faixa(u, v):
        a = 2 * PI * u - PI / 2
        bico = abs(((u * n) % 1) - .5) * 2
        h = .62 + .92 * bico ** 1.15
        r = .84 + .16 * v * (.4 + h / 1.6)
        return (math.cos(a) * r, math.sin(a) * r, .22 + (h - .22) * v)
    out = [sheet(faixa, m, n * 24, 10, .10), ring((0, 0, .26), .87, .085, claro), ring((0, 0, .60), .91, .05, claro)]
    for i in range(n):
        a = 2 * PI * i / n - PI / 2
        out.append(ball((math.cos(a) * 1.0, math.sin(a) * 1.0, 1.60), .115, claro))
        a += PI / n
        out.append(ball((math.cos(a) * .92, math.sin(a) * .92, .43), (.10, .10, .11), V(('#ff4f68', '#4f9dff', '#35c07d', '#8b5cf6')[i % 4], .1, 1, 0)))
    return [gira(out, (.10, 0, 0), (0, 0, .5))]


def coroa_espinhos():
    m, out, rnd = V('#7a5236', .6, .15, .05), [], random.Random(5)
    for f in (0, 2.1, 4.2):
        out.append(tube([(math.cos(a) * (.84 + .07 * math.sin(a * 5 + f)), math.sin(a) * (.84 + .07 * math.sin(a * 5 + f)), .60 + .10 * math.cos(a * 5 + f)) for a in [2 * PI * i / 36 for i in range(37)]], .06, m, res=4))
    for i in range(26):
        a = 2 * PI * i / 26
        d = Vector((math.cos(a), math.sin(a), rnd.uniform(-.7, 1.0))).normalized()
        p = Vector((math.cos(a) * .88, math.sin(a) * .88, .60))
        out.append(tube([p, p + d * .36], .045, m, [1, .15], res=3))
    return [gira(out, (.30, 0, 0), (0, 0, .5), 1.05)]


def ceia():
    c = ouro()
    out = [lathe([(0, 0), (.42, .02), (.40, .10), (.10, .22), (.09, .74), (.20, .86), (.46, 1.06), (.52, 1.56), (.46, 1.58), (.42, 1.40), (0, 1.36)], c, (-.52, 0, 0)), puck((-.52, 0, 1.42), .44, .05, V('#8a1f3a', .15, .9, 0), .02)]
    pao = melt([ball((.62, -.10, .36), (.62, .40, .34), V('#d98a3c', .55, .2, .15))], .04, 4)
    return [*out, pao, *[tube([(.62 + x - .10, -.44, .46), (.62 + x + .02, -.30, .66), (.62 + x + .10, -.05, .72)], .035, V('#ffdca0', .7, .05, .1)) for x in (-.28, 0, .28)]]


def uvas():
    u, f = V('#7a3fb0', .2, .8, .15), V('#6cc24a', .5, .2, .2)
    pts = [(x * .34 + (j % 2) * .17, y, 1.40 - j * .27) for j, n in enumerate((4, 4, 3, 2, 1)) for x in [k - (n - 1) / 2 for k in range(n)] for y in (-.16, .16)]
    return [*[ball((x, y, z), .215, u, detail=3) for x, y, z in pts], tube([(0, 0, 1.5), (.06, 0, 1.80), (.26, 0, 2.02)], .06, V(MADEIRA)), shape(lambda d: (d.x * .50, d.y * .10, d.z * .36 * (1 + .25 * math.sin(math.atan2(d.z, d.x) * 5))), f, (-.42, -.10, 1.80), (0, .3, 0))]


def candeia():
    c = V('#c1744a', .55, .25, .08)
    corpo = melt([shape(lambda d: (d.x * .80, d.y * .56, d.z * .34), c, (.10, 0, .42)), tube([(-.50, 0, .46), (-.92, 0, .60)], .20, c, [1.1, .8])], .035, 8)
    o = shape(_chama(.66, .42), V('#ffa53d', .35, .2, .1, glow=1.6), detail=5)
    i = shape(_chama(.70, .24, -.10), V('#ffe58a', .35, .2, .1, glow=2.4), detail=5)
    for q in (o, i):
        q.location.x = -.98
    return [gira([corpo, puck((.10, 0, .10), .42, .16, c, .06), ring((.86, 0, .52), .24, .07, c, (PI / 2, 0, 0)), puck((.10, 0, .76), .22, .07, V('#a55c36', .5, .3, .05), .03), o, i], (0, 0, 0), (0, 0, 0), 1.12)]


def harpa():
    m = ouro()
    out = [tube([(-.62, 0, .10), (-.72, 0, 1.0), (-.56, 0, 1.76), (-.30, 0, 2.06)], .11, m), tube([(-.30, 0, 2.06), (.10, 0, 1.78), (.44, 0, 1.92), (.82, 0, 1.74)], .11, m), tube([(-.62, 0, .10), (.10, 0, .66), (.62, 0, 1.24), (.82, 0, 1.74)], .15, V('#c9853f', .4, .5, .05)), ball((-.30, 0, 2.08), .15, m)]
    for i in range(8):
        t = (i + 1) / 9
        out.append(tube([(-.50 + 1.22 * t, 0, .22 + 1.40 * t ** 1.05), (-.36 + 1.12 * t, 0, 1.96 - .22 * math.sin(t * PI) + (-.08 if t < .5 else -.04))], .012, V(BRANCO, .3, .5, 0)))
    return out


def trombeta():
    m = V('#ecd9b6', .4, .5, .1)
    pts = [(-1.12, 0, .52), (-.62, 0, .46), (0, 0, .62), (.52, 0, 1.06), (.84, 0, 1.76)]
    return [tube(pts, .30, m, [.26, .42, .66, .92, 1.25]), ring((-1.06, 0, .52), .075, .035, ouro(), (0, PI / 2, 0)), ring((-.30, 0, .53), .165, .04, ouro(), (0, PI / 2 - .2, 0)), ball((.90, -.02, 1.98), (.30, .33, .12), V('#6b4a2f', .6, .1, 0), (0, .42, 0))]


def jarro():
    c, e = V('#c8764a', .55, .25, .08), V('#a65a34', .55, .25, .06)
    return [lathe([(0, 0), (.36, .02), (.46, .14), (.72, .62), (.74, .96), (.50, 1.36), (.32, 1.54), (.32, 1.74), (.46, 1.90), (.40, 1.92), (.24, 1.74), (0, 1.66)], c), *[ring((0, 0, z), r, .035, e) for z, r in ((.80, .745), (1.02, .71))], *[tube([(s * .36, 0, 1.70), (s * .80, 0, 1.56), (s * .70, 0, 1.08)], .075, c) for s in (-1, 1)]]


def jarro_trincado():
    o = jarro()
    f = V('#ffd45e', .3, .4, 0, glow=1.4)
    pts = [[(-.22, 1.30), (-.05, 1.08), (-.24, .88), (.02, .62), (-.10, .36)], [(-.05, 1.08), (.26, .98), (.38, .78)], [(.02, .62), (.30, .46)]]
    raio_ = lambda z: .745 if .6 < z < 1.0 else .745 - abs(z - .8) * .42  # noqa: E731
    for p in pts:
        o.append(tube([(x, -math.sqrt(max(.01, raio_(z) ** 2 - x * x)) - .002, z) for x, z in p], .026, f, res=3))
    return o


def tumulo():
    r, e, g = V('#a59fb5', .8, .05, .05), V('#1b1626', .9, 0, 0), V('#7ccb5b', .7, .05, .2)
    morro = shape(lambda d: tuple(c * s * (1 + .10 * noise.noise(Vector(d) * 2.2)) for c, s in zip((d.x, d.y, d.z if d.z > 0 else d.z * .1), (1.26, .92, 1.62))), r, (0, .28, .10), detail=5)
    pedra = gira([puck((0, 0, 0), .60, .24, V('#c3bdd2', .8, .05, .05), .10, (PI / 2, 0, 0))], (0, 0, -.2))
    pedra.location = (.98, -.80, .62)
    return [puck((0, .1, .06), 1.46, .14, g, .06), morro, puck((-.12, -.52, .66), .52, .50, e, .05, (PI / 2, 0, 0)), puck((-.12, -.54, .66), .41, .52, V('#ffe58a', .5, 0, 0, glow=1.6), .05, (PI / 2, 0, 0)), pedra, *[ball((x, -.86, .16), (.10, .10, .09), V(c, .5, .2, .1), detail=3) for x, c in ((-.86, ROSA), (-.70, '#ffd84d'), (.40, ROSA))]]


def broto():
    t, v = V('#7a4a2c', .8, .05, .05), V('#6cd05a', .4, .4, .25)
    terra = shape(lambda d: (d.x * .98, d.y * .74, (d.z if d.z > 0 else d.z * .2) * .50), t, (0, 0, .10), detail=5)

    def folha(s, z, e, a):
        o = shape(lambda d: (d.x * .54 * e, d.y * .06 * e, d.z * .28 * e * (1 - .30 * d.x)), v, (0, 0, 0), detail=5)
        o.data.transform(Matrix.Translation((.50 * e, 0, 0)))
        o.rotation_euler = (0, -a, 0 if s > 0 else PI)
        o.location = (0, 0, z)
        return o
    return [terra, tube([(0, 0, .5), (.03, 0, 1.0), (0, 0, 1.50)], .075, v), folha(1, 1.42, 1.0, .62), folha(-1, 1.42, 1.0, .62), folha(1, 1.0, .62, .30)]


def arvore():
    c, t = V('#5cbf5a', .6, .1, .2), V(MADEIRA, .6, .15, .05)
    copa = melt([ball((x, y, z), r, c) for x, y, z, r in ((0, 0, 1.62, .58), (-.50, .02, 1.34, .44), (.50, .02, 1.34, .46), (.18, -.20, 1.26, .46), (-.2, .1, 1.9, .36), (.26, .1, 1.86, .34))], .045, 6)
    return [tube([(0, 0, 0), (.02, 0, .60), (0, 0, 1.1)], .17, t, [1.4, 1, .9]), copa, *[ball((x, y, z), .10, V('#ff4f4a', .25, .7, .1)) for x, y, z in ((-.42, -.38, 1.42), (.10, -.62, 1.46), (.54, -.38, 1.30), (.12, -.46, 1.92), (-.28, -.42, 1.74))]]


def montanha():
    m, n = V('#7f8bc9', .75, .06, .08), V(BRANCO, .6, .15, .25)

    def f(d, w, h, s):
        t = max(0, d.z)
        r = (1 - t) ** .85
        q = math.hypot(d.x, d.y) or 1
        k = 1 + .10 * noise.noise(Vector((d.x, d.y, t * 1.5 + s)) * 2.4)
        return (d.x / q * w * r * k, d.y / q * w * .62 * r * k, t * h)
    a = shape(lambda d: f(d, 1.06, 2.06, 1), m, (-.18, .1, 0), detail=6)
    b = shape(lambda d: f(d, .74, 1.24, 5), V('#95a0dc', .75, .06, .08), (.72, -.18, 0), detail=6)
    neve = shape(lambda d: tuple(c * (1.035 if i < 2 else 1.0) + (.02 if i == 2 else 0) for i, c in enumerate(f(d, 1.06, 2.06, 1))), n, (-.18, .1, 0), detail=6, keep=lambda d: d.z > .64 + .07 * math.sin(math.atan2(d.y, d.x) * 6))
    return [a, b, neve]


def espada():
    lam, m = V('#e3e8f7', .18, .8, 0, metal=.45), ouro()
    k = [extrude(rounded([(-.15, .74), (.15, .74), (.15, 1.94), (0, 2.24), (-.15, 1.94)], .02), .10, lam, .045), box((0, 0, .70), (.86, .20, .15), m, .065), tube([(0, 0, .66), (0, 0, .24)], .085, V('#6b3f2a', .6, .2, .05)), ball((0, 0, .15), .135, m)]
    return [gira(k, (0, .38, 0), (0, 0, 1.1))]


def capacete():
    m, v = ouro(), V('#ff4f4a', .5, .2, .1)
    casco = shape(lambda d: (d.x * .72, d.y * .80, d.z * .78), m, (0, 0, .98), detail=6, keep=lambda d: not (d.y < -.30 and d.z < .12) and d.z > -.55)
    s = casco.modifiers.new('t', 'SOLIDIFY')
    s.thickness = .07
    apply([casco])
    return [casco, box((0, -.80, .80), (.15, .09, .66), m, .035), ring((0, -.02, 1.08), .75, .045, V('#ffd66b', .25, .6, .08)), *[tube([(0, .74 * math.cos(a) * -1, 1.0 + .82 * math.sin(a)), (0, 1.0 * math.cos(a) * -1, 1.02 + 1.14 * math.sin(a))], .10, v, [1, .8]) for a in [PI * (.26 + .66 * i / 11) for i in range(12)]]]


def funda():
    c, p = V('#8a5a34', .6, .2, .05), V('#aeb4c6', .7, .1, .05)
    return [tube([(-.80, 0, 1.90), (-.62, 0, 1.0), (-.20, 0, .42), (.20, 0, .42), (.62, 0, 1.0), (.70, 0, 1.86)], .05, c), shape(lambda d: (d.x * .46, d.y * .30, (d.z if d.z < 0 else 0) * .34), c, (0, 0, .62)), ball((0, -.02, .70), (.27, .25, .24), p), *[ball((x, -.4, .16), (.22, .19, .15), p) for x in (-.62, .56, .98)]]


def casa_rocha():
    r = V('#8d8aa5', .8, .05, .05)
    base = shape(lambda d: tuple(c * s * (1 + .12 * noise.noise(Vector(d) * 1.9)) for c, s in zip(_squircle(d, 4), (1.10, .86, .42))), r, (0, .05, .42), detail=5)
    par, tel = V('#fff3dc', .55, .15, .2), V(CORAL, .4, .4, .1)
    return [base, box((0, 0, 1.24), (1.06, .86, .76), par, .06), *[box((s * .34, 0, 1.78), (.86, 1.06, .11), tel, .045, (0, s * .70, 0)) for s in (-1, 1)], extrude([(-.50, 0), (.50, 0), (0, .42)], .80, par, .02, (0, 0, 1.60)), box((-.16, -.43, 1.10), (.26, .06, .46), V(MADEIRA, .5, .3, .05), .025), box((.28, -.43, 1.30), (.24, .06, .24), mat('#ffc65c', .3, .4, 0, glow=1.2), .02), tube([(-1.4 + i * .28, -.72 + .05 * (i % 2), .12 + .06 * (i % 2)) for i in range(11)], .11, V('#4f9dff', .2, .8, .1))]


def porta():
    m, l = V(MADEIRA, .5, .35, .05), V('#fff0b8', .5, 0, 0, glow=2.4)
    arco = lambda w, h: [(-w, 0), (w, 0), (w, h)] + [(w * math.cos(PI * i / 18), h + w * math.sin(PI * i / 18)) for i in range(1, 18)] + [(-w, h)]  # noqa: E731
    f = gira([extrude(arco(.56, 1.26), .12, m, .03), ball((.42, -.10, .86), .06, ouro()), *[box((0, -.07, z), (.80, .03, .05), V('#7a4322', .5, .3, 0), .01) for z in (.40, 1.20)]], (0, 0, -1.0), (-.56, 0, 0))
    f.location = (-.62, -.12, .06)
    return [extrude(arco(.80, 1.30), .30, V('#e8dff7', .5, .3, .1), .05), extrude(arco(.60, 1.28), .34, l, .02, (0, -.01, .04)), f, puck((0, -.30, .04), 1.0, .08, V('#fff0b8', .5, 0, 0, glow=.7), .03)]


def ancora():
    m = V('#5b6ea8', .35, .6, 0, metal=.25)
    return [ring((0, 0, 1.92), .20, .075, m, (PI / 2, 0, 0)), tube([(0, 0, 1.74), (0, 0, .30)], .115, m), tube([(-.52, 0, 1.46), (.52, 0, 1.46)], .09, m), tube([(-.88, 0, .88), (-.66, 0, .40), (0, 0, .16), (.66, 0, .40), (.88, 0, .88)], .125, m), *[lathe([(0, .32), (.03, .28), (.20, 0), (0, 0)], m, (s * .90, 0, .84), (0, s * -.20, 0)) for s in (-1, 1)]]


def globo():
    mar, terra = V('#3f8dff', .2, .8, .1), V('#5fd07a', .5, .2, .15)
    out = [ball((0, 0, 1.06), .98, mar, detail=5)]
    out.append(shape(lambda d: tuple(c * 1.012 for c in Vector(d) * .98), terra, (0, 0, 1.06), detail=7, keep=lambda d: noise.noise(Vector((d.x, d.y, d.z)) * 1.7 + Vector((3.1, 1.2, .4))) > .06))
    return out


def sol():
    m = V('#ffc52e', .3, .4, .1, glow=.8)
    return [ball((0, 0, 1.06), .62, m, detail=5), *[tube([(math.sin(a) * .80, 0, 1.06 + math.cos(a) * .80), (math.sin(a) * 1.06, 0, 1.06 + math.cos(a) * 1.06)], .10, V('#ffa92e', .3, .4, .1, glow=.6), [1.1, .7]) for a in [2 * PI * i / 10 for i in range(10)]]]


def baleia():
    m, b = V('#4a7fd6', .3, .6, .15), V('#eaf2ff', .4, .4, .2)
    corpo = melt([shape(lambda d: (d.x * 1.02, d.y * .66, d.z * .62), m, (-.18, 0, .74)), tube([(.56, 0, .80), (.98, 0, 1.10), (1.14, 0, 1.44)], .30, m, [1.1, .75, .45]), tube([(1.14, 0, 1.44), (.86, 0, 1.70)], .15, m, [1, .5]), tube([(1.14, 0, 1.44), (1.46, 0, 1.62)], .15, m, [1, .5])], .045, 10)
    return [corpo, shape(lambda d: (d.x * .84, d.y * .58, d.z * .40), b, (-.34, -.09, .56)), eye((-.80, -.44, .92), .085, yaw=-.75), smile((-.92, -.40, .70), .12, .02, bow=.10), ball((-.10, -.66, .44), (.30, .07, .14), m, (.4, .5, 0)), *[tube([(-.22, 0, 1.34), (-.22 + s * .10, 0, 1.70), (-.22 + s * .34, 0, 1.78), (-.22 + s * .42, 0, 1.62)], .07, V('#a9dcff', .15, .9, 0), [.7, 1, 1, .6]) for s in (-1, 1)]]


def babel():
    c, e = V('#e0a566', .6, .15, .1), V('#5b3a2a', .7, .1, 0)
    out, z = [], 0
    for i, r in enumerate((1.02, .84, .68, .52, .36)):
        h = .46 - i * .02
        out.append(puck((0, 0, z + h / 2), r, h, c, .05))
        for j in range(5):
            a = -PI / 2 + (j - 2) * .52
            out.append(box((math.cos(a) * r, math.sin(a) * r, z + h * .46), (.13 * (1 - i * .08), .08, .24), e, .03, (0, 0, a + PI / 2)))
        z += h - .02
    return out + [box((.06, 0, z + .10), (.40, .40, .24), c, .04), box((-.10, .02, z + .26), (.18, .18, .20), c, .03)]


def barco():
    c, v = V('#b9713c', .5, .3, .06), V(BRANCO, .55, .1, .2)
    casco = melt([shape(lambda q: (q.x * 1.10, q.y * .46, (q.z if q.z < 0 else q.z * .1) * .58 + .18 * abs(q.x) ** 3), c, (0, 0, .70), detail=6)], .04, 5)
    vela = sheet(lambda u, x: (.10 + u * .88 * (1 - x) + .02, -.18 * math.sin(PI * u) * (1 - x), .92 + 1.26 * x), v, 14, 14, .03)
    vela2 = sheet(lambda u, x: (-.10 - u * .62 * (1 - x), -.14 * math.sin(PI * u) * (1 - x), .92 + 1.02 * x), V(CORAL, .55, .1, .2), 14, 14, .03)
    return [casco, tube([(0, 0, .6), (0, 0, 2.26)], .055, V(MADEIRA)), vela, vela2, *cruz(.42, -.22, 1.32, .36, .07, V(ROXO, .4, .4, .1), .03), tube([(-1.4 + i * .28, -.46 + .05 * (i % 2), .22 + .06 * (i % 2)) for i in range(11)], .12, V('#4f9dff', .2, .8, .1))]


def cajado():
    return [tube([(.10, 0, 0), (.10, 0, 1.40), (.10, 0, 1.80), (-.10, 0, 2.10), (-.42, 0, 2.06), (-.50, 0, 1.76)], .095, V('#9a5f33', .5, .35, .05))]


def tenda():
    p, f = V('#f0d2a0', .7, .08, .15), V('#c1744a', .6, .15, .05)
    c = lathe([(0, 1.80), (.06, 1.74), (.50, 1.10), (1.16, .04), (1.10, 0), (0, 0)], p, steps=10)
    soften(c, 20)
    return [c, tube([(0, 0, 1.6), (0, 0, 2.10)], .04, V(MADEIRA)), extrude(rounded([(-.34, 0), (.34, 0), (0, 1.0)], .02), .10, V('#5b3a2a', .8, 0, 0), .02, (0, -1.10, .02), (-.53, 0, 0)), *[ring((0, 0, z), r, .03, f) for z, r in ((.34, .96), (.80, .69))]]


def vela():
    m = V('#fff3dc', .5, .2, .4)
    ch, ci = shape(_chama(1.42, .36), V('#ffa53d', .35, .2, .1, glow=1.8), detail=5), shape(_chama(1.46, .20, -.08), V('#ffe58a', .35, .2, .1, glow=2.6), detail=5)
    return [puck((0, 0, .10), .66, .16, ouro(), .06), puck((0, 0, .78), .34, 1.24, m, .08), tube([(.22, -.26, 1.34), (.24, -.30, 1.08)], .06, m, [1, .8]), tube([(0, 0, 1.38), (0, 0, 1.52)], .025, V(TINTA)), ch, ci]


def martelo():
    k = [tube([(0, 0, .10), (0, 0, 1.70)], .11, V('#b9713c', .5, .35, .05), [1.15, .9]), box((0, 0, 1.74), (.96, .36, .40), V('#7d85ad', .3, .6, 0, metal=.3), .09), puck((-.52, 0, 1.74), .24, .20, V('#8a92ba', .3, .6, 0, metal=.3), .06, (0, PI / 2, 0))]
    return [gira(k, (0, .40, 0), (0, 0, 1.0))]


def muro():
    rnd, out = random.Random(2), []
    for j in range(5):
        for i in range(5 if j % 2 == 0 else 4):
            if j == 4 and i > 1:
                continue
            x = -.92 + i * .46 + (0 if j % 2 == 0 else .23)
            out.append(box((x, 0, .17 + j * .32), (.43, .46, .29), V(rnd.choice(('#d8895a', '#c9764a', '#e29a69')), .7, .1, .06), .045))
    return [*out, gira([box((.62, -.02, 1.66), (.43, .46, .29), V('#ffc94d', .6, .2, .06), .045)], (0, .32, 0), (.62, 0, 1.66))]


def prensa():
    m, e = V('#a8643a', .5, .35, .05), V('#7a4527', .55, .3, .05)
    out = [box((s * .74, 0, 1.06), (.22, .34, 2.12), m, .06) for s in (-1, 1)] + [box((0, 0, 1.98), (1.80, .42, .26), m, .07), box((0, 0, .52), (1.70, .80, .22), m, .07), box((0, -.10, .69), (1.10, .90, .12), V(TINTA, .4, .3, 0), .03)]
    out += [box((0, -.12, .77), (.92, .74, .04), V(PAPEL, .7, .1, .1), .01), *[box((0, -.12 + .22 - i * .11, .795), (.66 - .1 * (i % 2), .035, .01), V('#6b5a4a', .7, 0, 0), .004) for i in range(5)]]
    out += [tube([(0, 0, 1.90), (0, 0, 1.22)], .12, V('#8a92ba', .3, .6, 0, metal=.3)), box((0, -.04, 1.14), (1.0, .70, .18), e, .05), tube([(0, 0, 1.52), (.55, -.42, 1.50), (.98, -.66, 1.46)], .06, V('#8a92ba', .3, .6, 0, metal=.3)), ball((1.0, -.68, 1.46), .12, e)]
    return out + [box((s * .74, 0, .08), (.40, .70, .16), e, .06) for s in (-1, 1)]


def smartwatch():
    c = V(TINTA, .3, .7, 0)
    p = V(CORAL, .5, .3, .1)
    out = [box((0, .04, 1.68), (.62, .16, .86), p, .075), box((0, .04, .36), (.62, .16, .86), p, .075), box((0, 0, 1.02), (1.08, .30, 1.22), V('#8a92ba', .25, .7, 0, metal=.35), .14, seg=8), box((0, -.12, 1.02), (.94, .12, 1.08), c, .055, seg=6), puck((.57, 0, 1.16), .10, .08, V('#cfd3e6', .3, .6, 0, metal=.35), .03, (0, PI / 2, 0))]
    return [gira([*out, tube([(-.34, -.20, 1.02), (-.14, -.20, 1.02), (-.05, -.20, 1.26), (.06, -.20, .76), (.15, -.20, 1.02), (.34, -.20, 1.02)], .032, luz('#ff7ab8', 1.8)), text('7', .34, .02, luz(BRANCO, 1.0), (0, -.19, 1.36))], (0, 0, -.12))]


def tv():
    c = V(TINTA, .3, .6, 0)
    return [box((0, 0, 1.16), (2.2, .18, 1.40), c, .07), box((0, -.085, 1.16), (2.06, .03, 1.26), V('#4f6bff', .25, .7, 0, glow=.35), .01), extrude(rounded([(-.22, .32), (.34, 0), (-.22, -.32)], .06), .06, V(BRANCO, .3, .5, 0, glow=.3), .02, (0, -.13, 1.16)), box((0, 0, .32), (.20, .14, .40), c, .05), box((0, -.02, .10), (1.0, .50, .10), c, .045)]


def pino():
    m = V('#ff4f4a', .25, .7, .1)
    return [lathe([(0, .16), (.05, .22), (.30, .78), (.56, 1.24), (.62, 1.52), (.52, 1.86), (.28, 2.06), (0, 2.12)], m), puck((0, -.50, 1.52), .25, .26, V(BRANCO, .35, .5, .1), .08, (PI / 2, 0, 0)), shape(lambda d: (d.x * .42, d.y * .30, d.z * .05), V('#8a7fc0', .6, .1, 0), (0, 0, .08))]


def quebra_cabeca():
    def peca(cor, x, z, rot, pinos):
        m = V(cor, .3, .6, .12)
        base = [box((0, 0, 0), (.88, .30, .88), m, .07)] + [puck((dx * .56, 0, dz * .56), .185, .28, m, .06, (PI / 2, 0, 0)) for dx, dz in pinos]
        o = melt(base, .03, 5, m)
        o.rotation_euler, o.location = (0, rot, 0), (x, 0, z)
        return o
    return [peca(ROXO, -.48, .62, 0, [(0, 1)]), peca(CIANO, .46, .62, 0, [(-1, 0)]), peca('#ffc233', -.48, 1.56, 0, [(1, 0)]), peca('#ff7ab8', .72, 1.72, .36, [(0, -1)])]


def megafone():
    m, b = V(CORAL, .3, .6, .1), V(BRANCO, .35, .5, .1)
    c = lathe([(0, 0), (.24, 0), (.28, .10), (.72, 1.24), (.78, 1.30), (.70, 1.34), (.64, 1.26), (.22, .22), (0, .22)], b, (0, 0, 0), (0, PI / 2, 0))
    k = [c, puck((-.16, 0, 0), .30, .44, m, .10, (0, PI / 2, 0)), ring((1.31, 0, 0), .75, .055, m, (0, PI / 2, 0)), tube([(-.02, 0, -.26), (-.10, 0, -.78)], .115, m), ball((.62, 0, 0), .20, m)]
    o = gira(k, (0, -.30, .42), (0, 0, 0))
    o.location = (-.34, 0, 1.0)
    return [o, *[tube([(1.08 + d, -.78 - d * .3, 1.42 + z * .7), (1.26 + d, -.84 - d * .3, 1.46 + z)], .05, ouro()) for d, z in ((0, .34), (.10, .02), (0, -.30))]]


def capelo():
    c = V('#2b2f5a', .45, .4, .05)
    topo = box((0, 0, 1.36), (1.9, 1.9, .13), c, .05)
    return [gira([topo, lathe([(0, .72), (.62, .74), (.60, .82), (.56, 1.32), (0, 1.32)], c), ball((0, 0, 1.45), (.10, .10, .06), ouro()), tube([(0, 0, 1.45), (.50, -.45, 1.46), (.80, -.80, 1.40), (.82, -.84, .92)], .032, ouro()), lathe([(0, 0), (.10, .02), (.075, .30), (0, .32)], ouro(), (.82, -.84, .62))], (.20, 0, .50), (0, 0, 1.0), 1.05)]


def ebook():
    t = [box((0, -.094, 1.04), (1.24, .02, 1.70), V('#fff6e2', .5, .2, 0, glow=.22), .008), box((0, -.108, 1.44), (.98, .02, .62), V(ROXO, .35, .5, .1), .008), *[box((-.05 * (i % 2), -.108, .98 - i * .14), (.94 - .12 * (i % 2), .012, .05), V('#8a6a4a', .6, 0, 0), .005) for i in range(5)]]
    return [gira([box((0, 0, 1.04), (1.44, .15, 2.0), V('#2b2f4a', .25, .8, 0), .072, seg=8), *t, *cruz(0, -.13, 1.40, .42, .085, ouro(), .03)], (0, 0, -.18))]


def planilha():
    out = [box((0, 0, 1.0), (2.0, .16, 1.70), V(BRANCO, .4, .4, .1), .07), box((0, -.03, 1.66), (2.0, .16, .36), V(VERDE, .35, .5, .1), .07)]
    for j in range(5):
        for i in range(4):
            cor = '#cfeedd' if i == 0 else ('#ffe39a' if (i, j) in ((2, 1), (3, 3)) else '#e9e5f8')
            out.append(box((-.72 + i * .48, -.09, 1.32 - j * .25), (.43, .04, .20), V(cor, .5, .2, 0), .012))
    return out


def caixa():
    c, f = V('#d9a066', .65, .1, .06), V('#8f7bff', .4, .4, .05)
    return [box((0, 0, .72), (1.60, 1.30, 1.36), c, .05), box((0, 0, .73), (.30, 1.315, 1.375), f, .02), extrude(rounded([(0, .22), (.20, 0), (.08, 0), (.08, -.22), (-.08, -.22), (-.08, 0), (-.20, 0)], .02), .03, V('#8a5a34', .6, .1, 0), .008, (.52, -.655, .52)), *cruz(-.50, -.66, .52, .40, .085, V('#8a5a34', .6, .1, 0), .03)]


def rede():
    c, out = V('#caa06a', .6, .1, .05), []
    q = lambda a, t: ((.30 + .86 * t) * math.cos(a), (.24 + .56 * t) * math.sin(a), 1.90 - 1.62 * t + .10 * math.sin(a * 6) * t)  # noqa: E731
    for i in range(14):
        out += [tube([q(2 * PI * i / 14 + s * t * .9, t) for t in [k / 7 for k in range(8)]], .022, c, res=3) for s in (-1, 1)]
    out += [tube([q(2 * PI * i / 36, 1) for i in range(37)], .045, c), ring((0, 0, 1.92), .27, .05, c, (0, 0, 0), (1.1, .9, 1))]
    px = V('#4f9dff', .25, .7, .15)
    return out + [melt([ball((x, y, z), (.26, .11, .16), px), tube([(x + .20, y, z), (x + .38, y, z + .13)], .06, px, [1, .5]), tube([(x + .20, y, z), (x + .38, y, z - .13)], .06, px, [1, .5])], .025, 5) for x, y, z in ((-.40, -.2, .62), (.22, -.32, .86), (-.02, .1, .44))]


TECNOLOGIA = dict(notebook=notebook, celular=celular, celular_chat=celular_chat, celular_biblia=celular_biblia, servidor=servidor, nuvem=nuvem, nuvem_dados=nuvem_dados, robo=robo, robo_mau=robo_mau, chip=chip, cadeado=cadeado, chave=chave,
                  escudo=escudo, codigo=codigo, tag=tag, marca=marca, terminal=terminal, bug=bug, wifi=wifi, roteador=roteador, engrenagem=engrenagem, lampada=lampada, cursor=cursor, mouse=mouse, teclado=teclado, fone=fone, microfone=microfone,
                  camera=camera_foto, drone=drone, bateria=bateria, bateria_cheia=bateria_cheia, tomada=tomada, foguete=foguete, satelite=satelite, sino=sino, chat=chat, coracao=coracao, curtir=curtir, email=email, pasta=pasta, arquivo=arquivo,
                  lixeira=lixeira, lupa=lupa, ampulheta=ampulheta, despertador=despertador, calendario=calendario, qr=qr, carrinho=carrinho, presente=presente, moeda=moeda, trofeu=trofeu, estrela=estrela, alvo=alvo, caneca=caneca, disquete=disquete,
                  oculos_vr=oculos_vr, controle=controle, grafico=grafico, play=play, interroga=interroga, exclama=exclama, certo=certo, errado=errado, raio=raio, fogo=fogo, ponte=ponte, cubo=cubo,
                  martelo=martelo, prensa=prensa, smartwatch=smartwatch, tv=tv, pino=pino, quebra_cabeca=quebra_cabeca, megafone=megafone, capelo=capelo, ebook=ebook, planilha=planilha, caixa=caixa)
FE = dict(biblia=biblia, biblia_aberta=biblia_aberta, cruz=cruz_madeira, cruz_ouro=cruz_ouro, igreja=igreja, pomba=pomba, ovelha=ovelha, leao=leao, peixe=peixe, arca=arca, arcoiris=arcoiris, tabuas=tabuas, pergaminho=pergaminho, coroa=coroa,
          coroa_espinhos=coroa_espinhos, ceia=ceia, uvas=uvas, candeia=candeia, harpa=harpa, trombeta=trombeta, jarro=jarro, jarro_trincado=jarro_trincado, tumulo=tumulo, broto=broto, arvore=arvore, montanha=montanha, espada=espada,
          capacete=capacete, funda=funda, casa_rocha=casa_rocha, porta=porta, ancora=ancora, globo=globo, sol=sol, baleia=baleia, babel=babel, barco=barco, cajado=cajado, tenda=tenda, vela=vela, muro=muro, rede=rede)
TODAS = {**TECNOLOGIA, **FE}
