"""Mais objetos 3D do canal: bichos, casa, comida, palco e o que os roteiros prontos pedem. Mesmas regras de `pecas.py`.

Os bichos de quatro patas ficam de lado, com a cabeça à direita e o rosto virado para quem assiste, como os de papel.
"""
from pecas import *  # noqa: F403
from pecas import _chama, _nuvem, _squircle

AGUA, GRAMA, FOLHA, TERRA = '#4f9dff', '#7ccb5b', '#4faf56', '#7a4a2c'


def aco(cor='#aab0c8'):
    return V(cor, .25, .6, 0, metal=.45)


def madeira(cor=MADEIRA):
    return V(cor, .55, .25, .05)


def tinta():
    return V(TINTA, .3, .5, 0)


def _fogo(x, y, z, e):
    """Uma chama de três cores com o pé em (x, y, z) e 2 × e de altura."""
    return [shape(_chama(z, k * e, y + f * e), V(cor, .35, .3, .1, glow=g), (x, 0, 0), detail=5) for k, cor, g, f in ((1, '#ff5a36', .7, 0), (.70, '#ffa53d', .9, -.16), (.42, '#ffe07a', 1.3, -.30))]


def _macio(perfil, n=6):
    """Passa uma curva suave pelos pontos de um perfil, para a peça torneada não ficar facetada."""
    P, out = [perfil[0], *perfil, perfil[-1]], []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(n):
            u = i / n
            out.append(tuple(.5 * (2 * q + (r - p) * u + (2 * p - 5 * q + 4 * r - s) * u * u + (3 * q - p - 3 * r + s) * u ** 3) for p, q, r, s in zip(a, b, c, d)))
    return [(max(0, r), z) for r, z in [*out, perfil[-1]]]


def _solta(partes, rot, at, esc=1.0):
    """Peça feita na origem, girada ali mesmo e levada para `at`."""
    o = gira(partes, rot, (0, 0, 0), esc)
    o.location = at
    return o


def _coloca(partes, x, y, z, esc):
    return _solta(partes, (0, 0, 0), (x, y, z), esc)


def _sobrancelhas(x, y, z, d, m=None):
    return [tube([(x + s * d * 1.45, y + .06, z + .10), (x + s * d * .55, y, z)], .026, m or V(INK, .3, .4, 0)) for s in (-1, 1)]


# --- tecnologia ------------------------------------------------------------
def firewall():
    rnd, out = random.Random(5), []
    cor = lambda: V(rnd.choice(('#e2553f', '#f0704f', '#cf4433')), .6, .2, .08)  # noqa: E731
    for j in range(4):
        for i in range(5 if j % 2 == 0 else 4):
            out.append(box((-.92 + i * .46 + (0 if j % 2 == 0 else .23), 0, .17 + j * .32), (.43, .46, .29), cor(), .045))
        if j % 2:
            out += [box((s * 1.03, 0, .17 + j * .32), (.21, .46, .29), cor(), .045) for s in (-1, 1)]
    for x, e in ((-.80, .36), (-.28, .52), (.28, .42), (.80, .50)):
        out += _fogo(x, 0, 1.24, e)
    return out


def virus():
    m, e, c = V('#86d04b', .4, .5, .2), V('#5aa82c', .45, .4, .15), Vector((0, 0, 1.06))
    out = [ball(c, .70, m, detail=5)]
    for i in range(20):
        t, a = math.acos(1 - 2 * (i + .5) / 20), i * 2.399
        d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
        if d.y > -.62:
            out += [tube([tuple(c + d * .62), tuple(c + d * .92)], .065, e), ball(c + d * .97, .125, m)]
    return [*out, *[eye((s * .22, -.66, 1.14), .095, yaw=s * .35) for s in (-1, 1)], *_sobrancelhas(0, -.665, 1.32, .24), smile((0, -.69, .84), .17, .027, bow=.05)]


def senha():
    out = [box((0, .04, .50), (2.44, .22, .94), V(ROXO, .3, .6, .1), .17, seg=8), box((0, -.04, .50), (2.26, .24, .76), V(BRANCO, .35, .5, .12), .14, seg=8)]
    out += [ball((-.84 + i * .27, -.17, .50), (.088, .05, .088), tinta()) for i in range(5)]
    return out + [tube([(.70, -.20, .54), (.70, -.20, .68), (.82, -.20, .78), (.94, -.20, .68), (.94, -.20, .54)], .035, aco()), box((.82, -.21, .42), (.38, .14, .30), ouro(), .06), ball((.82, -.285, .44), (.04, .02, .05), tinta())]


def monitor():
    c = tinta()
    out = [box((0, 0, 1.36), (2.3, .16, 1.42), c, .07), box((0, -.075, 1.36), (2.14, .03, 1.26), V('#1b2050', .25, .7, 0, glow=.25), .01), box((0, .02, .50), (.18, .14, .50), aco(), .05), box((0, 0, .10), (.96, .52, .10), aco(), .045)]
    linhas = ((('#ff7ab8', .34), ('#fbf9ff', .44)), (('#5ff2e6', .40), ('#ffc233', .24)), (('#8ef0a8', .66),), (('#ff6a55', .24), ('#fbf9ff', .50)), (('#8f7bff', .46),))
    for j, lin in enumerate(linhas):
        x = -.90 + .12 * (j in (1, 2))
        for cor, w in lin:
            out.append(box((x + w / 2, -.095, 1.80 - j * .21), (w, .02, .085), V(cor, .4, .3, 0, glow=.7), .009))
            x += w + .09
    return out + [box((.66, -.10, 1.62), (.60, .03, .44), V('#2c3580', .3, .6, 0, glow=.2), .014), *cruz(.66, -.125, 1.62, .30, .055, V(OURO, .3, .5, 0, glow=.7), .02)]


def tablet():
    t = [box((0, 0, 1.06), (1.56, .14, 2.06), V('#2b2f4a', .25, .8, 0), .068, seg=8), box((0, -.068, 1.06), (1.38, .03, 1.86), V(PAPEL, .5, .3, 0, glow=.2), .01), box((0, -.09, 1.84), (1.38, .03, .30), V(CORAL, .35, .5, .05, glow=.2), .01), *cruz(-.52, -.11, 1.84, .20, .04, V(BRANCO, .4, .3, 0, glow=.4), .015)]
    for i, (w, cor) in enumerate(((1.12, '#b9b2a6'), (1.0, '#b9b2a6'), (.84, '#ffc233'), (1.12, '#b9b2a6'), (.62, '#b9b2a6'), (1.04, '#b9b2a6'), (.90, '#b9b2a6'))):
        t.append(box((-.56 + w / 2, -.09, 1.52 - i * .19), (w, .02, .07), V(cor, .5, .2, 0), .008))
    return [gira(t, (0, 0, -.16))]


def cartao():
    t = [box((0, 0, .78), (2.2, .09, 1.38), V(ROXO, .25, .8, .1), .044, seg=6), box((0, -.045, 1.14), (2.2, .012, .24), tinta(), .004), box((-.72, -.05, .78), (.36, .03, .28), ouro(), .03), box((-.38, -.05, .36), (1.08, .02, .08), V(LILAS, .4, .4, 0), .008)]
    t += [puck((x, -.055 - .004 * i, .38), .17, .03, V(c, .3, .6, .1), .01, (PI / 2, 0, 0)) for i, (x, c) in enumerate(((.70, CORAL), (.88, OURO)))]
    return [gira(t, (0, -.10, -.16), (0, 0, .7))]


def ringlight():
    m = aco('#5a607a')
    return [ring((0, 0, 1.66), .56, .105, mat('#fff3d0', .4, .2, 0, glow=2.0), (PI / 2, 0, 0)), box((0, -.04, 1.66), (.34, .08, .62), tinta(), .035), box((0, -.085, 1.66), (.29, .012, .54), V('#4f6bff', .3, .6, 0, glow=.6), .005), tube([(0, .04, 1.36), (0, .04, .42)], .045, m), puck((0, .04, 1.06), .075, .12, m, .03), *[tube([(0, .04, .48), (x, y, .05)], .04, m) for x, y in ((-.44, -.16), (.44, -.16), (0, .46))]]


def telegrafo():
    o, e = ouro(), aco()
    return [box((0, 0, .15), (2.3, .94, .28), madeira('#8a4f27'), .07), box((-.05, 0, .31), (1.90, .58, .05), o, .02), *[box((-.34, s * .17, .52), (.20, .09, .42), o, .035) for s in (-1, 1)], tube([(-.34, -.26, .62), (-.34, .26, .62)], .045, e), tube([(-.86, 0, .60), (-.34, 0, .64), (.40, 0, .74), (.86, 0, .72)], .065, o),
            puck((-.84, 0, .46), .09, .24, e, .03), puck((.50, 0, .42), .11, .20, e, .03), puck((.88, 0, .80), .10, .12, o, .03), puck((.88, 0, .92), .25, .13, tinta(), .06), *[ring((-.02, 0, .38 + i * .05), .10, .018, e) for i in range(6)], *[puck((x, -.34, .33), .055, .05, e, .02) for x in (-.9, .9)]]


def radio():
    m, c = madeira('#a5622f'), V('#ffe9c4', .5, .2, .1)
    out = [box((0, 0, .76), (2.2, .78, 1.34), m, .16, seg=7), box((0, -.36, .76), (1.96, .10, 1.10), madeira('#c98648'), .05), puck((-.46, -.42, .76), .44, .06, c, .025, (PI / 2, 0, 0)), *[ring((-.46, -.455, .76), r, .018, V('#b98a52', .6, .1, 0), (PI / 2, 0, 0)) for r in (.12, .23, .34)], box((.50, -.42, 1.04), (.72, .05, .28), c, .02), box((.42, -.45, 1.04), (.035, .03, .24), V('#ff4f4a', .3, .5, 0), .01)]
    out += [puck((x, -.45, .52), .14, .11, V('#5b3520', .35, .5, 0), .04, (PI / 2, 0, 0)) for x in (.30, .72)] + [tube([(.74, .16, 1.40), (1.06, .16, 2.10)], .03, aco()), ball((1.06, .16, 2.12), .055, aco())]
    return out + [box((s * .78, 0, .06), (.30, .50, .12), V('#5b3520', .5, .2, 0), .04) for s in (-1, 1)]


def pendrive():
    v = V('#ff4f4a', .25, .7, .1)
    t = [box((0, 0, .78), (.92, .34, 1.46), v, .16, seg=8), box((0, 0, 1.66), (.60, .22, .52), aco(), .03), *[box((s * .13, -.11, 1.74), (.10, .02, .15), tinta(), .008) for s in (-1, 1)], *cruz(0, -.175, .74, .50, .10, V(BRANCO, .35, .5, 0, glow=.2), .03)]
    return [gira(t, (0, .16, -.14), (0, 0, .8))]


def caixa_som():
    c = V('#2b2f4a', .45, .3, 0)
    out = [box((0, 0, 1.12), (1.24, .86, 2.20), c, .08)]
    for z, r in ((1.72, .25), (.78, .46)):
        out += [ring((0, -.43, z), r, .045, aco(), (PI / 2, 0, 0)), puck((0, -.42, z), r, .05, V('#14162a', .5, .2, 0), .02, (PI / 2, 0, 0)), ball((0, -.43, z), (r * .42, .10, r * .42), V(ROXO, .3, .6, .1, glow=.25))]
    return out


def popup():
    out = [box((0, 0, 1.02), (2.3, .16, 1.60), V(BRANCO, .4, .4, .1), .07), box((0, -.03, 1.66), (2.3, .16, .34), V('#ff4f4a', .3, .6, .1), .07), *[tube([(.98 - .08 * s, -.13, 1.74), (.98 + .08 * s, -.13, 1.58)], .025, V(BRANCO, .4, .3, 0), res=2) for s in (-1, 1)]]
    out += [extrude(rounded([(-.34, 0), (.34, 0), (0, .58)], .07), .09, V(OURO, .3, .6, .05), .03, (-.66, -.11, .84)), text('!', .42, .04, tinta(), (-.66, -.18, 1.06), bevel=.012), *[box((.42 - .08 * (i % 2), -.09, 1.34 - i * .17), (1.10 - .16 * (i % 2), .02, .07), V('#b9b2c8', .5, .2, 0), .008) for i in range(3)]]
    return [*out, box((.52, -.10, .54), (.84, .08, .30), V(VERDE, .3, .6, .1), .035), box((.52, -.145, .54), (.50, .02, .07), V(BRANCO, .4, .3, 0), .008)]


def lousa():
    m, g = madeira('#a8643a'), V(BRANCO, .7, .05, .05)
    t = [box((0, 0, 1.36), (2.4, .12, 1.44), m, .05), box((0, -.05, 1.36), (2.20, .06, 1.24), V('#2f7a55', .7, .1, .05), .02), tube([(-.42, -.09, 1.62), (-.72, -.09, 1.36), (-.42, -.09, 1.10)], .035, g), tube([(.42, -.09, 1.62), (.72, -.09, 1.36), (.42, -.09, 1.10)], .035, g), *cruz(0, -.09, 1.36, .58, .075, V('#ffe07a', .6, .1, .05), .03)]
    return [*t, *[tube([(s * .96, .02, .70), (s * 1.06, .02, 0)], .055, m, res=2) for s in (-1, 1)], box((0, -.10, .66), (1.5, .14, .05), m, .02), *[tube([(x, -.13, .71), (x + .16, -.13, .71)], .025, V(c, .7, .05, .05), res=2) for x, c in ((-.40, BRANCO), (-.10, '#ffe07a'))]]


# --- casa, cidade e palco --------------------------------------------------
def _casa(telha):
    par, tel, br = V('#ffeccb', .55, .15, .2), V(telha, .4, .4, .1), V(BRANCO, .5, .2, .1)
    out = [puck((0, .05, .05), 1.28, .10, V(GRAMA, .7, .05, .2), .045), box((0, 0, .70), (1.66, 1.12, 1.24), par, .05), extrude([(-.83, 0), (.83, 0), (0, .66)], 1.08, par, .02, (0, 0, 1.30)), box((.50, .22, 1.92), (.22, .22, .52), V('#c9764a', .6, .1, .05), .03)]
    out += [box((s * .48, 0, 1.64), (1.30, 1.38, .13), tel, .055, (0, s * .675, 0)) for s in (-1, 1)]
    out += [box((0, -.575, .50), (.40, .07, .80), madeira(), .03), ball((.12, -.625, .50), .035, ouro())]
    for s in (-1, 1):
        out += [box((s * .54, -.57, .84), (.38, .05, .38), br, .02), box((s * .54, -.595, .84), (.30, .03, .30), mat('#8fd8ff', .2, .7, 0, glow=.45), .01), box((s * .54, -.612, .84), (.03, .02, .30), br, .006), box((s * .54, -.612, .84), (.30, .02, .03), br, .006)]
    return out


def casa():
    return _casa(CORAL)


def casa2():
    return _casa('#4f8fd6')


def predio():
    c, v, a = V('#2fa7a0', .4, .4, .1), mat('#ffe08a', .3, .4, 0, glow=.9), V('#1d6f74', .25, .7, 0)
    out = [box((0, 0, 1.36), (1.14, .92, 2.72), c, .05), box((0, 0, 2.76), (1.24, 1.02, .10), V('#248a86', .4, .4, .05), .035), box((.20, .1, 2.92), (.40, .34, .26), V('#248a86', .4, .4, .05), .03), box((0, -.47, .24), (.34, .05, .42), a, .02)]
    for j in range(7):
        out += [box((-.39 + i * .26, -.47, .70 + j * .29), (.17, .03, .19), a if (i * 3 + j * 5) % 7 < 3 else v, .012) for i in range(4)]
        out += [box((.575, -.28 + i * .28, .70 + j * .29), (.03, .17, .19), a if (i + j * 2) % 3 else v, .012) for i in range(3)]
    return out


def templo():
    p, o = V('#fff3dc', .55, .15, .2), ouro()
    out = [box((0, 0, .08 + i * .15), (2.44 - i * .20, 1.36 - i * .16, .16), p, .03) for i in range(2)] + [box((0, .22, .98), (1.72, .74, 1.34), V('#f0d9b0', .6, .1, .15), .02), box((0, -.16, .84), (.40, .06, 1.04), madeira('#8a4f27'), .02)]
    for x in (-.86, -.46, .46, .86):
        out += [puck((x, -.36, .98), .115, 1.24, p, .02), box((x, -.36, .36), (.29, .29, .09), p, .02), box((x, -.36, 1.60), (.29, .29, .09), o, .02)]
    return out + [box((0, 0, 1.74), (2.20, 1.16, .18), o, .03), extrude([(-1.12, 0), (1.12, 0), (0, .48)], 1.12, p, .025, (0, 0, 1.85)), puck((0, -.59, 2.01), .13, .06, o, .02, (PI / 2, 0, 0))]


def coluna():
    p, o = V('#fff6e6', .5, .2, .2), ouro()
    return [box((0, 0, .08), (.86, .86, .16), o, .03), puck((0, 0, .22), .38, .14, p, .06), puck((0, 0, 1.24), .28, 2.0, p, .02), *[tube([(.275 * math.cos(a), .275 * math.sin(a), .32), (.275 * math.cos(a), .275 * math.sin(a), 2.16)], .034, p, res=2) for a in [2 * PI * i / 16 for i in range(16)]], puck((0, 0, 2.26), .38, .14, p, .06), box((0, 0, 2.40), (.90, .90, .16), o, .03)]


def trono():
    o, v = ouro(), V('#d9363e', .5, .3, .15, sheen=.3)
    out = [box((0, 0, .09), (1.66, 1.20, .18), V('#8f2f4a', .6, .1, .05), .04), box((0, 0, .46), (1.34, .96, .58), o, .06), box((0, -.10, .82), (1.04, .84, .20), v, .09), extrude(rounded([(-.67, 0), (.67, 0), (.67, 1.46), (0, 1.86), (-.67, 1.46)], .22), .20, o, .06, (0, .40, .62)), extrude(rounded([(-.47, 0), (.47, 0), (.47, 1.06), (0, 1.36), (-.47, 1.06)], .18), .10, v, .04, (0, .26, .86))]
    for s in (-1, 1):
        out += [box((s * .62, -.06, 1.02), (.18, .86, .14), o, .06), box((s * .62, -.40, .86), (.14, .14, .34), o, .04), ball((s * .62, -.46, 1.04), .13, o), ball((s * .62, .40, 2.14), .11, o)]
    return out + [ball((0, .30, 2.38), .10, V('#ff4f8a', .15, .9, .1)), ball((0, .40, 2.56), .12, o)]


def pulpito():
    m, e = madeira('#b9713c'), madeira('#8a4f27')
    out = [box((0, 0, .07), (1.20, .90, .14), e, .04), extrude([(-.42, 0), (.42, 0), (.56, 1.44), (-.56, 1.44)], .70, m, .04, (0, 0, .12)), gira([box((0, -.04, 1.66), (1.46, .96, .12), e, .04), box((-.27, -.06, 1.76), (.54, .66, .06), V(PAPEL, .7, .1, .1), .025, (0, -.10, 0)), box((.27, -.06, 1.76), (.54, .66, .06), V(PAPEL, .7, .1, .1), .025, (0, .10, 0))], (.30, 0, 0), (0, 0, 1.62))]
    return [*out, *cruz(0, -.38, .92, .72, .13, ouro(), .06)]


def sofa():
    m, c = V('#4f6fe6', .6, .1, .12, sheen=.3), V('#6f8cff', .6, .1, .15, sheen=.3)
    return [box((0, .22, .72), (2.3, .42, 1.06), m, .17), box((0, -.06, .34), (2.3, .98, .40), m, .12), *[box((s * .48, -.12, .60), (.94, .82, .26), c, .11) for s in (-1, 1)], *[box((s * 1.14, -.06, .56), (.34, 1.02, .78), m, .15) for s in (-1, 1)], *[puck((s * .98, y, .06), .07, .14, madeira('#5b3520'), .03) for s in (-1, 1) for y in (-.40, .24)]]


def estante():
    m, rnd, out = madeira('#8a4f27'), random.Random(9), []
    out += [box((0, .16, 1.20), (1.90, .08, 2.36), madeira('#6b3a1e'), .02), *[box((s * .95, 0, 1.20), (.11, .50, 2.40), m, .03) for s in (-1, 1)], *[box((0, 0, .08 + j * .76), (1.90, .50, .10), m, .03) for j in range(4)]]
    for j in range(3):
        x = -.84
        while x < .74:
            w, h = rnd.uniform(.11, .18), rnd.uniform(.44, .60)
            out.append(box((x + w / 2, -.04, .14 + j * .76 + h / 2), (w, .34, h), V(rnd.choice((CORAL, ROXO, VERDE, AZUL, OURO, CREME, ROSA)), .5, .25, .08), .02))
            x += w + .012
    return out


def violao():
    m, e, c = V('#e08a3c', .25, .8, .08), madeira('#6b3a1e'), V('#fff3dc', .4, .3, 0)
    corpo = melt([puck((0, 0, .60), .58, .32, m, .07, (PI / 2, 0, 0)), puck((0, 0, 1.16), .43, .32, m, .07, (PI / 2, 0, 0)), box((0, 0, .88), (.62, .32, .40), m, .05)], .03, 8)
    out = [corpo, puck((0, -.165, .98), .17, .02, V('#3a1d10', .6, .1, 0), .008, (PI / 2, 0, 0)), ring((0, -.17, .98), .19, .018, c, (PI / 2, 0, 0)), box((0, -.18, .48), (.42, .05, .09), e, .02), box((0, -.14, 1.86), (.17, .12, 1.16), e, .03), box((0, -.12, 2.54), (.28, .11, .36), e, .04)]
    out += [tube([(x, -.215, .48), (x * .8, -.215, 2.40)], .008, c, res=2) for x in (-.06, -.02, .02, .06)] + [puck((s * .18, -.12, z), .035, .12, aco(), .015, (0, PI / 2, 0)) for s in (-1, 1) for z in (2.44, 2.56, 2.66)]
    return [gira(out, (0, .16, -.10), (0, 0, .4))]


def mesa():
    m, e = madeira('#b9713c'), madeira('#8a4f27')
    return [box((0, 0, .92), (2.5, 1.0, .14), m, .05), box((0, 0, .80), (2.16, .76, .12), e, .03), *[box((x, y, .40), (.15, .15, .80), e, .04) for x in (-1.04, 1.04) for y in (-.34, .34)]]


def cama():
    m, a, b = madeira('#a8643a'), V('#4f8fe6', .6, .1, .15, sheen=.3), V(BRANCO, .6, .1, .25)
    return [box((0, 0, .34), (2.5, 1.10, .20), m, .05), box((1.26, 0, .66), (.14, 1.16, 1.20), m, .06), box((-1.26, 0, .44), (.14, 1.16, .76), m, .06), box((0, 0, .54), (2.36, 1.02, .28), b, .11), box((-.40, -.01, .62), (1.62, 1.12, .32), a, .12), box((.44, -.01, .64), (.24, 1.13, .32), V('#cfe2ff', .6, .1, .2), .10), shape(lambda d: tuple(c * s for c, s in zip(_squircle(d, 3.2), (.30, .42, .15))), b, (.90, 0, .82), (0, -.16, 0))]


def escada():
    m = madeira('#d9a24a')
    t = [tube([(s * .40, 0, .05), (s * .28, 0, 2.6)], .065, m, res=2) for s in (-1, 1)] + [tube([(-.38 + i * .016, 0, .36 + i * .33), (.38 - i * .016, 0, .36 + i * .33)], .045, m, res=2) for i in range(7)]
    return [gira(t, (-.14, 0, .05))]


def placa():
    m, e = madeira('#c98648'), madeira('#8a4f27')
    return [tube([(-.10, .04, 0), (-.10, .04, 2.0)], .085, e, res=2), extrude(rounded([(-1.06, -.40), (.66, -.40), (1.12, 0), (.66, .40), (-1.06, .40)], .07), .16, m, .045, (-.02, -.08, 1.62)), *[tube([(-.90, -.172, 1.62 + z), (.60, -.172, 1.62 + z)], .012, e, res=2) for z in (-.16, .14)], *[ball((-.10, -.175, 1.62 + z), (.045, .02, .045), aco()) for z in (-.28, .28)], shape(lambda d: (d.x * .42, d.y * .34, max(0, d.z) * .20), V(GRAMA, .75, .05, .2), (-.10, .04, 0))]


def poco():
    rnd, out, m = random.Random(8), [puck((0, 0, .42), .74, .84, V('#7f86a0', .8, .05, .05), .04), puck((0, 0, .80), .60, .10, V(AGUA, .1, .9, .1), .02)], madeira('#8a4f27')
    for j in range(3):
        for i in range(13):
            a = 2 * PI * (i + .5 * (j % 2)) / 13
            out.append(box((.76 * math.cos(a), .76 * math.sin(a), .16 + j * .28), (.20, .34, .25), V(rnd.choice(('#9aa0b4', '#adb3c6', '#8a90a6')), .8, .06, .05), .06, (0, 0, a)))
    out += [box((s * .70, 0, 1.36), (.12, .14, 1.30), m, .03) for s in (-1, 1)] + [tube([(-.70, 0, 1.72), (.70, 0, 1.72)], .055, m), tube([(0, 0, 1.70), (0, 0, 1.30)], .025, V('#f3e2b8', .7, .1, 0)), lathe([(0, 0), (.14, 0), (.18, .28), (.15, .28), (.12, .06), (0, .06)], m, (0, 0, 1.02))]
    return out + [box((s * .47, 0, 2.14), (1.14, .96, .09), V(CORAL, .45, .3, .1), .035, (0, s * .50, 0)) for s in (-1, 1)]


def bau():
    m, o = madeira('#a8643a'), ouro()
    out = [box((0, 0, .46), (1.96, 1.10, .92), m, .06), *[box((x, 0, .46), (.14, 1.13, .95), o, .03) for x in (-.80, .80)], box((0, 0, .90), (1.99, 1.13, .10), o, .03)]
    tampa = extrude([(.55 * math.cos(PI * i / 16), .46 * math.sin(PI * i / 16)) for i in range(17)], 1.96, m, .05, (0, 0, 0), (0, 0, PI / 2))
    out.append(gira([tampa], (-.90, 0, 0), (0, 0, 0)))
    out[-1].location = (0, .46, 1.24)
    rnd = random.Random(3)
    out += [puck((rnd.uniform(-.78, .78), rnd.uniform(-.40, .30), .98 + rnd.uniform(0, .12)), .15, .05, o, .02, (rnd.uniform(-.7, .7), rnd.uniform(-.6, .6), 0)) for _ in range(26)]
    return out + [ball((x, y, 1.10), .11, V(c, .1, 1, .1)) for x, y, c in ((-.40, -.20, '#ff4f6a'), (.34, -.26, '#4f9dff'), (.02, .0, '#35c07d'))] + [box((0, -.57, .76), (.28, .08, .34), o, .04), ball((0, -.615, .76), (.045, .02, .06), tinta())]


def balanca():
    o, out = ouro(), []
    a, b = (-.92, 0, 2.02), (.92, 0, 1.78)
    out += [lathe([(0, 0), (.50, 0), (.52, .07), (.30, .15), (.11, .28), (0, .30)], o), tube([(0, 0, .24), (0, 0, 2.02)], .065, o, res=2), ball((0, 0, 2.10), .13, o), tube([a, (0, 0, 1.95), b], .05, o)]
    for x, y, z in (a, b):
        out += [lathe([(0, 0), (.22, .03), (.38, .16), (.36, .17), (.20, .07), (0, .05)], o, (x, y, z - 1.04)), *[tube([(x, y, z), (x + .36 * math.cos(q), .36 * math.sin(q), z - .88)], .014, o, res=2) for q in (.5, 2.6, 4.7)]]
    return out


def arca_alianca():
    o, e = ouro(), V('#e0a52e', .3, .5, .05)
    out = [box((0, 0, .66), (1.84, .96, .86), o, .05), box((0, 0, 1.12), (1.98, 1.10, .12), e, .04), box((0, 0, .24), (1.98, 1.10, .10), e, .04), *[tube([(-1.5, s * .54, .52), (1.5, s * .54, .52)], .06, madeira('#8a4f27'), res=2) for s in (-1, 1)], *[box((x, -.485, .68), (.05, .04, .62), e, .015) for x in (-.62, .62)], *[box((0, -.485, z), (1.26, .04, .05), e, .015) for z in (.40, .96)]]
    for s in (-1, 1):
        out += [melt([ball((s * .66, 0, 1.36), (.20, .18, .22), o), ball((s * .64, 0, 1.50), (.14, .13, .18), o)], .03, 6), ball((s * .62, -.02, 1.78), .145, o), *[shape(lambda d, s=s: (d.x * .40, d.y * .05, d.z * .17 * (1 + .35 * d.x * s)), o, (s * .36, y, 1.80), (0, s * .62, 0)) for y in (-.13, .13)]]
    return out


# --- natureza e Bíblia -----------------------------------------------------
def arvore2():
    c, t = V('#5cbf5a', .6, .1, .2), madeira()
    copa = melt([ball((x, y, z), r, c) for x, y, z, r in ((0, 0, 1.66, .62), (-.56, .02, 1.42, .46), (.56, .02, 1.44, .48), (.20, -.22, 1.34, .46), (-.24, .1, 2.0, .40), (.30, .1, 1.96, .38))], .045, 6)
    return [tube([(0, 0, 0), (.03, 0, .66), (0, 0, 1.2)], .18, t, [1.5, 1, .9]), tube([(.02, 0, .66), (.26, -.04, 1.06)], .09, t), copa, *[ball((x, y, z), (.16, .05, .09), V('#86dc7c', .55, .1, .2), (0, .5, 0)) for x, y, z in ((-.50, -.42, 1.62), (.06, -.60, 1.72), (.52, -.44, 1.66))]]


def arbusto():
    c = V(FOLHA, .65, .1, .2)
    return [melt([ball((x, y, z), r, c) for x, y, z, r in ((-.72, 0, .44, .44), (0, .04, .74, .66), (.72, 0, .48, .48), (.34, -.26, .44, .42), (-.34, -.26, .42, .42))], .045, 6), *[ball((x, y, z), (.14, .05, .08), V('#86dc7c', .55, .1, .2), (0, .5, 0)) for x, y, z in ((-.70, -.42, .60), (.02, -.55, .96), (.66, -.46, .64))]]


def palmeira():
    t, f = madeira('#b07a45'), V('#3fae55', .5, .2, .2)
    out = [tube([(-.14, 0, 0), (.02, 0, .8), (.12, 0, 1.5), (.10, 0, 2.06)], .15, t, [1.35, 1.0, .9, .85]), *[ring((-.11 + .17 * min(1, z / 1.3), 0, z), .155, .022, madeira('#8a5a30')) for z in (.34, .62, .90, 1.18, 1.46, 1.74)]]
    for i, (a, e) in enumerate(((.2, 1.0), (1.2, .9), (2.2, .95), (3.1, 1.05), (4.1, 1.0), (4.9, .9), (5.6, 1.05))):
        dx, dy = math.cos(a) * e, math.sin(a) * e * .8
        folha = tube([(.10, 0, 2.08), (.10 + dx * .42, dy * .42, 2.34), (.10 + dx * .84, dy * .84, 2.16), (.10 + dx * 1.06, dy * 1.06, 1.80)], .13, f, [.6, 1.0, .8, .12])
        out.append(folha)
    return out + [ball((.10 + x, y, 1.98), .11, V('#7a4a2c', .5, .3, .05)) for x, y in ((-.12, -.14), (.10, -.16), (.0, .14))]


def cacto():
    m = V('#3f9f5a', .55, .15, .15)
    out = [tube([(0, 0, .02), (0, 0, 1.94)], .30, m, [1.0, .95], res=4), tube([(.20, 0, .86), (.66, 0, .90), (.72, 0, 1.24), (.72, 0, 1.46)], .17, m), tube([(-.20, 0, .64), (-.64, 0, .68), (-.70, 0, 1.0), (-.70, 0, 1.20)], .17, m)]
    out += [tube([(x, y, z), (x * 1.0, y - .08, z + .03)], .018, V('#fff3dc', .5, .1, 0), [1, .3], res=2) for z in (.34, .70, 1.06, 1.42, 1.78) for x, y in ((-.14, -.27), (.14, -.27))]
    return out + [ball((math.cos(a) * .12, math.sin(a) * .12, 2.24), (.10, .10, .07), V('#ff7ab8', .4, .3, .2)) for a in [2 * PI * i / 6 for i in range(6)]] + [ball((0, 0, 2.28), .07, V(OURO, .4, .3, .1))]


def _flor(cor, miolo=OURO):
    f, p = V(FOLHA, .5, .2, .2), V(cor, .5, .2, .3)
    out = [tube([(0, 0, 0), (.04, 0, .6), (0, 0, 1.34)], .065, f)]
    out += [shape(lambda d, s=s: (d.x * .34, d.y * .05, d.z * .15 * (1 - .4 * d.x * s)), f, (s * .34, 0, .62 + .1 * (s > 0)), (0, -s * .5, 0)) for s in (-1, 1)]
    out += [ball((math.sin(a) * .42, -.04, 1.70 + math.cos(a) * .42), (.20, .09, .27), p, (0, a, 0)) for a in [2 * PI * i / 9 for i in range(9)]]
    return out + [ball((0, -.10, 1.70), (.24, .15, .24), V(miolo, .5, .2, .1))]


def flor():
    return _flor(BRANCO)


def flor_verm():
    return _flor('#ff5a4f')


def flor_azul():
    return _flor('#5b8cff')


def flor_rosa():
    return _flor('#ff8fbf')


def lirio():
    f = V(FOLHA, .5, .2, .2)
    return [tube([(0, 0, 0), (.03, 0, .6), (0, 0, 1.30)], .06, f), *[tube([(0, 0, .18), (s * .34, 0, .66), (s * .46, 0, 1.16)], .12, f, [.5, 1.1, .12]) for s in (-1, 1)], _solta([lathe([(0, 0), *_macio([(.07, 0), (.20, .24), (.27, .56), (.46, .84), (.62, .92)]), (.44, .80), (.20, .50), (0, .30)], V(BRANCO, .45, .2, .35)), *[tube([(x * .3, y * .3, .34), (x, y, .94)], .028, V(OURO, .5, .2, .1), [.8, 1.7], res=3) for x, y in ((0, -.14), (-.13, .06), (.13, .06))]], (.62, 0, .25), (0, 0, 1.26))]


def cipreste():
    c = V('#2f8a55', .65, .1, .15)
    return [tube([(0, 0, 0), (0, 0, .5)], .12, madeira('#7a4a2c'), res=2), lathe([(0, .30), *_macio([(.30, .32), (.44, .74), (.38, 1.34), (.20, 2.02), (.0, 2.56)])], c), *[tube([(r * math.cos(a), r * math.sin(a), z), (r * .86 * math.cos(a), r * .86 * math.sin(a), z + .30)], .035, V('#46a86c', .6, .1, .2), [.3, 1, .2][:2], res=3) for r, z, a in ((.43, .70, 4.3), (.42, .96, 5.1), (.37, 1.30, 4.6), (.30, 1.62, 5.2), (.43, .82, 3.8))]]


def videira():
    m, f, u = madeira('#7a4a2c'), V(FOLHA, .5, .2, .2), V('#8a5be0', .25, .7, .2)
    out = [tube([(-.90, .04, 0), (-.90, .04, 2.0)], .055, m, res=2), tube([(.90, .04, 0), (.90, .04, 2.0)], .055, m, res=2), tube([(-1.06, .04, 1.86), (1.06, .04, 1.86)], .05, m, res=2), tube([(-.10, 0, 0), (.08, -.04, .6), (-.06, -.06, 1.2), (.06, -.04, 1.82)], .10, madeira('#5b3520'), [1.3, 1, .9, .8]), tube([(-.86, -.06, 1.90), (-.3, -.10, 2.0), (.3, -.10, 1.88), (.86, -.06, 1.96)], .05, madeira('#5b3520'))]
    out += [shape(lambda d: (d.x * .25, d.y * .06, d.z * .22 * (1 + .25 * math.cos(3 * math.atan2(d.x, d.z)))), f, (x, -.16, z), (.2, q, 0)) for x, z, q in ((-.84, 1.98, .3), (-.44, 2.06, -.3), (0, 2.02, .2), (.42, 1.98, -.2), (.84, 2.04, .3), (-.62, 1.72, .5), (.22, 1.70, -.5), (.70, 1.70, .1))]
    for x0 in (-.46, .48):
        for j, n in enumerate((4, 3, 3, 2, 1)):
            out += [ball((x0 + (i - (n - 1) / 2) * .16, -.14 + .07 * (i % 2), 1.50 - j * .15), .098, u, detail=3) for i in range(n)]
    return out


def vara_florida():
    out = [tube([(0, 0, 0), (.03, 0, 1.2), (-.02, 0, 2.5)], .065, madeira('#8a5a30'), [1.2, 1, .8])]
    for x, z in ((.20, .96), (-.20, 1.34), (.20, 1.68), (-.18, 2.02), (.10, 2.40)):
        out += [tube([(0, 0, z - .12), (x * .8, -.04, z)], .028, V(FOLHA, .5, .2, .2), res=3), *[ball((x + math.sin(a) * .10, -.10, z + math.cos(a) * .10), (.075, .045, .075), V('#ffc2dc', .5, .2, .3)) for a in [2 * PI * i / 5 for i in range(5)]], ball((x, -.15, z), .05, V(OURO, .5, .2, .1)), ball((x * .5, -.06, z - .16), (.10, .035, .06), V(FOLHA, .5, .2, .2), (0, -2.2 * x, 0))]
    return out


def capim():
    f, g = V(FOLHA, .55, .2, .2), V('#7ed06a', .55, .2, .2)
    return [tube([(x * .35, y, 0), (x * .7, y, h * .6), (x * 1.3, y, h)], .11, f if i % 2 else g, [1, .8, .1]) for i, (x, y, h) in enumerate(((-.62, .0, .80), (-.34, -.06, 1.24), (.0, .02, 1.56), (.34, -.06, 1.16), (.64, .0, .78), (-.14, -.12, .86), (.18, -.12, .92)))]


def toco():
    m, c, f = madeira('#7a4a2c'), V('#e6bd84', .6, .1, .05), V('#6cc24a', .5, .2, .2)
    out = [lathe([(0, 0), *_macio([(1.0, 0), (.78, .16), (.68, .50), (.66, .90)]), (0, .90)], m), puck((0, 0, .90), .62, .05, c, .02), *[ring((0, 0, .925), r, .014, V('#c98f56', .6, .1, .05)) for r in (.18, .32, .46)]]
    return [*out, tube([(.04, 0, .90), (.08, 0, 1.24), (.02, 0, 1.56)], .05, f), *[shape(lambda d, s=s: (d.x * .28, d.y * .06, d.z * .14 * (1 - .4 * d.x * s)), f, (.02 + s * .26, 0, 1.64), (0, -s * .5, 0)) for s in (-1, 1)]]


def _espiga(x, y, z, lean, m, h=1.0):
    """Uma espiga de trigo: haste até z e os grãos em cima."""
    out = [tube([(x * .25, y, 0), (x * .7, y, z * .55), (x, y, z)], .03, V('#d9a93a', .6, .1, .05), res=4)]
    for i in range(5):
        for s in (-1, 1):
            out.append(ball((x + lean * i * .11 + s * .085, y, z + .06 + i * .135 * h), (.070, .065, .115), m, (0, s * .45 + lean, 0), detail=3))
    return [*out, ball((x + lean * .60, y, z + .78 * h), (.06, .06, .12), m, (0, lean, 0), detail=3)]


def trigo():
    m = V('#ffc94d', .5, .2, .1)
    return [*_espiga(-.42, .0, 1.20, -.16, m), *_espiga(0, -.08, 1.46, 0, m), *_espiga(.42, .0, 1.16, .16, m), shape(lambda d: (d.x * .40, d.y * .30, max(0, d.z) * .14), V(TERRA, .8, .05, .05))]


def feixe():
    m, h = V('#ffc94d', .5, .2, .1), V('#e0ae3e', .6, .1, .05)
    out = []
    for i in range(22):
        a, r = i * 2.399, .44 * math.sqrt((i + .5) / 22)
        x, y = math.cos(a) * r, math.sin(a) * r * .8
        out += [tube([(x * 1.15, y * 1.15, .02), (x * .48, y * .48, .80), (x * 1.35, y * 1.35, 1.40)], .045, h, res=4), *[ball((x * (1.40 + k * .16) + s * .05, y * (1.40 + k * .16), 1.44 + k * .13), (.055, .055, .095), m, (0, s * .4, 0), detail=2) for k in range(4) for s in (-1, 1)]]
    return [*out, ring((0, 0, .80), .27, .075, V(CORAL, .5, .2, .1), (0, 0, 0), (1.05, .86, 1)), ball((.0, -.29, .80), (.11, .07, .10), V(CORAL, .5, .2, .1))]


def semente():
    return [lathe([(0, 0), *_macio([(.26, .01), (.54, .20), (.68, .56), (.59, .96), (.36, 1.34), (.13, 1.62), (.0, 1.74)])], V('#c98648', .35, .5, .1)), shape(lambda d: (d.x * .09, d.y * .05, d.z * .30), V('#f0c48c', .3, .5, .1), (-.26, -.53, .78), (.10, .28, 0))]


def pedra():
    f = lambda e, s: lambda d: tuple(c * k * (1 + .11 * noise.noise(Vector(d) * 1.8 + Vector((s, 0, 0)))) for c, k in zip(_squircle(d, 2.7), e))  # noqa: E731
    return [shape(f((1.04, .76, .68), 1), V('#9aa0b4', .8, .06, .05), (-.08, 0, .58), detail=6), shape(f((.34, .30, .24), 7), V('#adb3c6', .8, .06, .05), (.96, -.30, .20), detail=5), ball((-.36, -.58, 1.0), (.22, .05, .10), V('#c3c8d8', .7, .1, .05), (.5, -.3, 0))]


def espinheiro():
    m, p, out = madeira('#7a4a2c'), V('#f3e2b8', .5, .2, .05), []
    galhos = [[(0, 0, 0), (.02, 0, .5), (-.06, 0, 1.0), (.04, 0, 1.56), (-.04, 0, 1.96)], [(0, 0, .30), (-.40, -.06, .66), (-.66, -.02, 1.16), (-.94, -.04, 1.44)], [(0, 0, .30), (.42, -.06, .62), (.64, -.02, 1.14), (.96, -.04, 1.38)], [(-.04, 0, .70), (-.34, -.10, 1.24), (-.42, -.04, 1.74)], [(0, 0, .74), (.34, -.10, 1.20), (.46, -.04, 1.76)], [(-.30, 0, .58), (-.80, .02, .74), (-1.06, 0, .98)], [(.30, 0, .58), (.80, .02, .70), (1.06, 0, .94)]]
    for g in galhos:
        out.append(tube(g, .085, m, [1.25 - .85 * i / (len(g) - 1) for i in range(len(g))]))
        for i, (a, b) in enumerate(zip(g, g[1:])):
            for k, t in enumerate((.35, .85)):
                q, s = Vector(a).lerp(Vector(b), t), 1 if (i + k) % 2 else -1
                out.append(tube([tuple(q), tuple(q + Vector((s * .17, -.07, .10)))], .034, p, [1, .1], res=2))
    return out


def lua():
    R, r, dx, cz = .98, .80, .46, 1.06
    a, b = .940, 1.423
    fora = [(R * math.cos(t), R * math.sin(t)) for t in [a + (2 * PI - 2 * a) * i / 48 for i in range(49)]]
    dentro = [(dx + r * math.cos(t), r * math.sin(t)) for t in [2 * PI - b - (2 * PI - 2 * b) * i / 40 for i in range(1, 40)]]
    m, c = V('#ffe9a6', .5, .2, .1, glow=.55), V('#f0cf78', .6, .1, .05, glow=.35)
    return [extrude(fora + dentro, .40, m, .13, (.22, 0, cz)), *[ball((.22 + x, -.19, cz + z), (q, .03, q), c) for x, z, q in ((-.72, .10, .13), (-.55, -.48, .10), (-.58, .52, .085))]]


def coluna_nuvem():
    m = V(BRANCO, .5, .2, .35)
    return [melt([ball((math.sin(i * 2.2) * .13, math.cos(i * 1.7) * .08, .38 + i * .32), .42 - .012 * i, m) for i in range(8)] + [ball((s * .36, -.05, .34 + .62 * k + (.3 if s > 0 else 0)), .26, m) for k in range(4) for s in (-1, 1)], .045, 8)]


def coluna_fogo():
    return [o for i in range(5) for o in _fogo(.07 * (-1) ** i, 0, .44 * i, .62 - .05 * i)]


def tres_cruzes():
    m = madeira()
    return [shape(lambda d: (d.x * 1.30, d.y * .74, max(0, d.z) * .60), V(GRAMA, .75, .05, .2), (0, .05, 0), detail=6), *cruz(0, -.05, 1.34, 1.76, .16, m), *cruz(-.80, 0, .94, 1.12, .115, m), *cruz(.80, 0, .94, 1.12, .115, m)]


def _altar(fogo):
    rnd, out = random.Random(4), []
    for j, (n, w) in enumerate(((5, .46), (4, .48), (3, .54))):
        out += [box(((i - (n - 1) / 2) * w, 0, .18 + j * .33), (w - .03, .94 - .10 * j, .32), V(rnd.choice(('#9aa0b4', '#8a90a6', '#adb3c6')), .8, .06, .05), .09, (0, rnd.uniform(-.04, .04), 0)) for i in range(n)]
    return out if not fogo else [*out, tube([(-.60, -.14, 1.10), (.58, -.06, 1.16)], .085, madeira(), res=2), tube([(-.54, .12, 1.18), (.60, -.20, 1.10)], .085, madeira('#8a4f27'), res=2), *_fogo(-.24, 0, 1.10, .46), *_fogo(.28, .06, 1.10, .38)]


def altar():
    return _altar(True)


def altar_pedra():
    return _altar(False)


def candelabro():
    o = ouro()
    out = [lathe([(0, 0), (.48, 0), (.50, .07), (.30, .15), (.10, .28), (0, .30)], o), tube([(0, 0, .22), (0, 0, 1.60)], .065, o, res=2), *[tube([(r * math.cos(a), 0, 1.50 + r * math.sin(a)) for a in [PI + PI * i / 12 for i in range(13)]], .052, o) for r in (.32, .64, .96)], ball((0, 0, .54), .11, o), ball((0, 0, .86), .10, o), ball((0, 0, 1.18), .10, o)]
    for i in range(-3, 4):
        out += [puck((i * .32, 0, 1.60), .105, .15, o, .04), *_fogo(i * .32, 0, 1.66, .17)]
    return out


def tocha():
    m = madeira('#8a4f27')
    return [gira([tube([(0, 0, .05), (0, 0, 1.30)], .13, m, [.62, 1.0], res=3), puck((0, 0, 1.36), .22, .22, aco('#7a8098'), .05), *[ring((0, 0, z), .125, .025, V('#f3e2b8', .7, .1, 0)) for z in (.62, .70)]], (0, .10, 0)), *_fogo(.14, 0, 1.44, .50)]


def fogueira():
    m, e, out = madeira('#8a4f27'), madeira('#6b3a1e'), []
    for i in range(11):
        a = 2 * PI * i / 11
        out.append(ball((math.cos(a) * .92, math.sin(a) * .62, .13), (.22, .18, .15), V('#9aa0b4' if i % 2 else '#8a90a6', .8, .06, .05)))
    out += [tube([(-.68, -.20, .16), (.52, .12, .44)], .10, m, res=2), tube([(.68, -.22, .16), (-.50, .12, .46)], .10, e, res=2), tube([(0, -.42, .16), (.02, .30, .50)], .10, m, res=2)]
    return out + _fogo(0, 0, .26, .82) + _fogo(-.38, -.06, .26, .46) + _fogo(.40, -.06, .26, .50)


def berco():
    m, e, p = madeira('#b9713c'), madeira('#8a4f27'), V('#ffd966', .6, .1, .05)
    out = [extrude([(-.78, 0), (.78, 0), (1.02, .56), (-1.02, .56)], .10, m, .03, (0, y, .56)) for y in (-.42, .42)] + [box((0, 0, .60), (1.56, .86, .10), e, .03), *[box((s * .92, 0, .84), (.10, .86, .58), m, .03, (0, s * .40, 0)) for s in (-1, 1)]]
    out += [tube([(x - .30, y, .05), (x + .30, y, .74)], .07, e, res=2) for x in (-.56, .56) for y in (-.40, .40)] + [tube([(x + .30, y, .05), (x - .30, y, .74)], .07, e, res=2) for x in (-.56, .56) for y in (-.40, .40)]
    rnd = random.Random(6)
    out += [shape(lambda d: (d.x * .90, d.y * .40, max(0, d.z) * .34), p, (0, 0, .96)), *[tube([(x, y, 1.02), (x + rnd.uniform(-.16, .16), y - .05, 1.34 + rnd.uniform(-.08, .10))], .026, p, [1, .4], res=2) for x, y in [(rnd.uniform(-.84, .84), rnd.uniform(-.36, .30)) for _ in range(34)]]]
    return out


def arca_obra():
    c, d, t = V('#b9713c', .5, .3, .06), madeira('#8a4f27'), madeira('#d9a24a')
    out = [melt([shape(lambda q: (q.x * 1.30, q.y * .60, (q.z if q.z < 0 else q.z * .1) * .62 + .12 * abs(q.x) ** 3), c, (0, 0, .70), detail=6)], .04, 5)]
    for i in range(9):
        x = -1.08 + i * .27
        h = .56 - .10 * abs(x)
        out += [tube([(x, y * (1 - .28 * x * x), .70), (x * 1.04, y * 1.10 * (1 - .28 * x * x), .70 + h)], .042, d, res=2) for y in (-.56, .56)]
    out += [tube([(x, y * 1.10 * (1 - .28 * x * x), 1.26 - .10 * abs(x)) for x in [-1.10 + i * .22 for i in range(11)]], .045, t) for y in (-.56, .56)]
    escada = gira([tube([(s * .15, 0, 0), (s * .15, 0, 1.76)], .035, t, res=2) for s in (-1, 1)] + [tube([(-.15, 0, .2 + i * .25), (.15, 0, .2 + i * .25)], .025, t, res=2) for i in range(6)], (-.20, 0, .10))
    escada.location = (.62, -.92, .02)
    faixa = lambda z: [(1.30 * math.sin(a) * math.sqrt(1 - z * z), -.60 * math.cos(a) * math.sqrt(1 - z * z) - .012, .70 - .62 * z + .12 * abs(math.sin(a) * math.sqrt(1 - z * z)) ** 3) for a in [-1.35 + i * .225 for i in range(13)]]  # noqa: E731
    return [*out, escada, box((-.40, -.10, .96), (1.0, .30, .07), t, .02, (0, .05, .10)), *[tube(faixa(z), .016, d) for z in (.22, .46, .68)]]


def panela():
    m, out = V('#565c76', .35, .6, 0), []
    out += [lathe([(0, .10), *_macio([(.40, .11), (.76, .32), (.94, .72), (.88, 1.06)]), (.96, 1.13), (.95, 1.19), (.88, 1.21), (.80, 1.16), (.78, 1.04), (0, 1.04)], m), puck((0, 0, 1.06), .79, .06, V('#c4532e', .2, .7, .1), .02), *[tube([(s * .88, 0, 1.02), (s * 1.20, 0, 1.06), (s * 1.18, 0, .74), (s * .92, 0, .74)], .065, m) for s in (-1, 1)], *[tube([(math.cos(a) * .44, math.sin(a) * .36, .22), (math.cos(a) * .56, math.sin(a) * .46, .03)], .09, m, res=2) for a in (-2.4, -.74, 1.57)]]
    out += [ball((x, y, 1.09), r, V(c, .4, .3, .1)) for x, y, r, c in ((-.34, -.30, .11, '#ffa53d'), (.20, -.44, .10, '#7ccb5b'), (.44, -.10, .12, '#ffa53d'), (-.04, -.10, .09, '#7ccb5b'))]
    v = V(BRANCO, .6, .1, .35)
    return out + [tube([(x, 0, 1.36), (x + .12, 0, 1.60), (x - .06, 0, 1.86), (x + .08, 0, 2.14)], .06, v, [.6, 1, .9, .3]) for x in (-.26, .28)]


def pao():
    m, c = V('#d98f45', .5, .25, .15), V('#ffe2ad', .6, .1, .2)
    f = lambda d: (d.x * 1.14, d.y * .60, (d.z if d.z > 0 else d.z * .25) * .70)  # noqa: E731
    out = [shape(f, m, (0, 0, .20), detail=6)]
    for x in (-.52, 0, .52):
        out.append(tube([(x - .17, -.46 * math.sqrt(1 - (x / 1.3) ** 2), .48), (x, -.36 * math.sqrt(1 - (x / 1.3) ** 2), .70 * math.sqrt(1 - (x / 1.14) ** 2) + .10), (x + .17, -.06, .70 * math.sqrt(1 - ((x + .17) / 1.14) ** 2) + .20)], .070, c, [.4, 1, .4]))
    return out


def _cesto(paes):
    m, e, p = V('#c98648', .65, .1, .05), V('#a5622f', .65, .1, .05), V('#e0a050', .5, .25, .15)
    r = lambda z: .66 + .20 * (z / .84)  # noqa: E731
    out = [lathe([(0, .02), (.62, .03), (.66, .10), (.86, .84), (.80, .84), (.60, .14), (0, .12)], e), *[ring((0, 0, .10 + i * .125), r(.10 + i * .125) + .01, .052, m, (0, 0, 0), (1, 1, .9)) for i in range(7)], *[tube([(r(.06) * 1.05 * math.cos(a), r(.06) * 1.05 * math.sin(a), .06), (r(.84) * 1.06 * math.cos(a), r(.84) * 1.06 * math.sin(a), .84)], .036, e, res=2) for a in [2 * PI * i / 18 for i in range(18)]]]
    out += [shape(lambda d: (d.x * .40, d.y * .28, d.z * .25), p, (x, y, z), (0, q, q)) for x, y, z, q in ((-.38, -.20, .94, .3), (.36, -.24, .96, -.3), (0, .18, 1.06, .1), (.02, -.36, .98, .0))] if paes else []
    return [*out, tube([(.86 * math.cos(a), 0, .80 + 1.0 * math.sin(a)) for a in [PI * i / 12 for i in range(13)]], .06, m)]


def cesto():
    return _cesto(True)


def cesto_vazio():
    return _cesto(False)


def moedas():
    o, e, out = ouro(), V('#f0a92e', .3, .5, .05), []
    for x, y, n in ((-.62, .10, 5), (.08, -.30, 3), (.66, .08, 7)):
        out += [puck((x + .02 * math.sin(i * 2), y, .09 + i * .165), .42, .15, o if i % 2 == 0 else e, .045) for i in range(n)]
        out += [puck((x, y, .09 + n * .165 - .085), .30, .02, e, .008)]
    return [*out, *_moeda_em_pe(-.16, -.74)]


def _moeda_em_pe(x, y):
    o = gira([puck((0, 0, .42), .42, .13, ouro(), .045, (PI / 2, 0, 0)), ring((0, -.07, .42), .27, .035, V('#f0a92e', .3, .5, .05), (PI / 2, 0, 0)), puck((0, -.07, .42), .13, .05, V('#f0a92e', .3, .5, .05), .02, (PI / 2, 0, 0))], (-.20, 0, .25))
    o.location = (x, y, 0)
    return [o]


def _espiga(x, y, z):
    """Espiga de trigo bordada, no lugar de um símbolo."""
    m = V('#f3cf6b', .5, .2, .1)
    return [tube([(x, y, z), (x, y - .02, z + .50)], .022, m, res=2), ball((x, y - .03, z + .55), (.045, .03, .075), m), *[ball((x + s * .07, y - .02, z + .22 + i * .11), (.04, .03, .072), m, (0, s * .55, 0)) for i in range(3) for s in (-1, 1)]]


def saco():
    m, e = V('#d2a368', .8, .03, .1), V('#8a5a30', .7, .05, .05)
    return [lathe([(0, 0), *_macio([(.52, 0), (.80, .16), (.93, .50), (.86, .90), (.62, 1.24), (.34, 1.42), (.26, 1.52), (.38, 1.72), (.54, 1.92)]), (.46, 1.90), (.20, 1.66), (0, 1.62)], m), ring((0, 0, 1.49), .29, .065, e), *_espiga(0, -.93, .34), tube([(.20, -.22, 1.50), (.34, -.36, 1.30), (.30, -.42, 1.14)], .035, e)]


def mochila():
    v, e, c = V('#3fae6a', .6, .1, .12), V('#2c8a52', .6, .1, .1), V('#8a5a30', .6, .15, .05)
    corpo = shape(lambda d: tuple(k * s for k, s in zip(_squircle(d, 4), (.78, .44, .96))), v, (0, 0, 1.0), detail=6)
    bolso = shape(lambda d: tuple(k * s for k, s in zip(_squircle(d, 4), (.60, .20, .36))), e, (0, -.42, .58), detail=6)
    out = [corpo, bolso, tube([(-.20, .0, 1.92), (-.16, 0, 2.14), (.16, 0, 2.14), (.20, 0, 1.92)], .055, c), tube([(-.56, -.40, 1.36), (0, -.46, 1.42), (.56, -.40, 1.36)], .03, _ziper()), box((0, -.64, .76), (.20, .05, .12), ouro(), .02), tube([(-.46, -.62, .80), (.46, -.62, .80)], .022, _ziper())]
    return out + [tube([(s * .62, .20, 1.72), (s * .94, .18, 1.10), (s * .70, .20, .34)], .085, c) for s in (-1, 1)] + [*cruz(0, -.455, 1.66, .24, .05, V(BRANCO, .5, .2, .1), .03)]


def _ziper():
    return V('#1f6b3e', .5, .2, 0)


def corrente():
    return [ring((-.92 + i * .46, 0, .34), .22, .072, aco('#9aa2bd' if i % 2 else '#c3c9de'), (PI / 2, 0, 0) if i % 2 == 0 else (.35, 0, 0), (1.45, 1, 1)) for i in range(5)]


def isca():
    a, o = aco(), V(PAPEL, .5, .2, .15)
    out = [tube([(.16, 0, 3.0), (.16, 0, 1.98)], .020, V('#e9e5f8', .4, .3, 0), res=2), ring((.16, 0, 1.92), .07, .026, a, (PI / 2, 0, 0)), tube([(.16, 0, 1.86), (.16, 0, 1.22), (.06, 0, .98), (-.18, 0, .92), (-.36, 0, 1.06), (-.38, 0, 1.30)], .055, a, [1, 1, 1, 1, .9, .3])]
    out += [box((-.04, -.14, .62), (1.50, .14, 1.0), o, .05), tube([(-.74, -.215, 1.06), (-.04, -.235, .60), (.66, -.215, 1.06)], .022, V('#d9c9a0', .6, .1, 0), res=2)]
    return out + [puck((-.04, -.24, .58), .25, .08, V('#ff4f4a', .25, .7, .1), .03, (PI / 2, 0, 0)), text('!', .40, .05, V(BRANCO, .35, .4, 0, glow=.3), (-.04, -.30, .58), bevel=.012)]


def sarca():
    m = madeira('#7a4a2c')
    return [tube([(0, 0, 0), (0, 0, .50)], .11, m), *[tube([(0, 0, .30), (s * .46, 0, .66)], .07, m) for s in (-1, 1)], melt([ball((x, y, z), r, V(FOLHA, .65, .1, .2)) for x, y, z, r in ((-.60, 0, .78, .40), (0, .06, 1.10, .56), (.60, 0, .80, .42), (.30, -.22, .74, .36), (-.30, -.22, .72, .36))], .045, 6),
            *_fogo(-.62, -.16, .78, .44), *_fogo(0, -.10, 1.06, .62), *_fogo(.62, -.16, .80, .46), *_fogo(-.26, -.42, .58, .36), *_fogo(.30, -.42, .60, .38)]


def fruto():
    m = V('#ff4f4a', .22, .8, .15)
    return [shape(lambda d: (d.x * .80 * (1 + .10 * d.z), d.y * .74 * (1 + .10 * d.z), d.z * .74 - .26 * math.exp(-((d.x ** 2 + d.y ** 2) * 9)) * (1 if d.z > 0 else -.6)), m, (0, 0, .76), detail=6), tube([(0, 0, 1.22), (.03, 0, 1.48), (.12, 0, 1.68)], .05, madeira('#7a4a2c')), shape(lambda d: (d.x * .34, d.y * .05, d.z * .16 * (1 - .4 * d.x)), V(FOLHA, .45, .3, .2), (.40, 0, 1.58), (0, -.35, 0)), ball((-.34, -.60, 1.06), (.13, .05, .17), V('#ffd0c9', .2, .6, .2), (.3, -.2, -.4))]


def copo():
    o = ouro()
    return [lathe([(0, 0), *_macio([(.42, 0), (.46, .06), (.30, .15), (.11, .32), (.10, .62), (.24, .80), (.52, 1.02), (.60, 1.40), (.58, 1.78)]), (.52, 1.78), (.52, 1.60), (0, 1.60)], o), puck((0, 0, 1.62), .525, .06, V('#a3203f', .1, .9, .1), .02), ring((0, 0, .56), .13, .05, o), *[ball((.585 * math.sin(a), -.585 * math.cos(a), 1.24), .085, V(c, .12, .9, .1)) for a, c in ((-.75, '#4f9dff'), (0, '#e0304a'), (.75, '#4fc27a'))]]


def casab():
    p, m = V('#f0d3a0', .75, .05, .15), madeira('#8a4f27')
    arco = lambda w, h, mt, loc: extrude([(-w, 0), (w, 0)] + [(w * math.cos(PI * i / 14), h + w * math.sin(PI * i / 14)) for i in range(15)], .08, mt, .015, loc)  # noqa: E731
    out = [box((0, 0, .78), (2.10, 1.30, 1.56), p, .09), box((0, 0, 1.58), (2.24, 1.42, .18), V('#e0b97c', .75, .05, .12), .07), arco(.27, .58, m, (0, -.65, .02))]
    out += [arco(.15, .20, V('#4a2f22', .7, .05, 0), (s * .68, -.65, .86)) for s in (-1, 1)] + [tube([(x, -.60, 1.40), (x, -.82, 1.40)], .05, m, res=2) for x in (-.80, -.40, 0, .40, .80)]
    return out


def muralha():
    rnd, p, out = random.Random(12), ('#e0b97c', '#d6ab6b', '#eac88f'), []
    cor = lambda: V(rnd.choice(p), .75, .05, .1)  # noqa: E731
    for j in range(4):
        out += [box((-.95 + i * .38 + (.19 if j % 2 else 0), .06, .17 + j * .32), (.36, .50, .30), cor(), .04) for i in range(5 if j % 2 else 6)]
    out += [box((-.95 + i * .38, .06, 1.42), (.22, .46, .22), cor(), .04) for i in range(6)]
    for s in (-1, 1):
        out += [box((s * 1.18, 0, .94), (.62, .78, 1.88), cor(), .05), *[box((s * 1.18 + dx, dy, 1.98), (.18, .18, .22), cor(), .03) for dx in (-.22, 0, .22) for dy in (-.30, .30)], box((s * 1.18, -.40, 1.30), (.14, .04, .34), V('#4a2f22', .7, .05, 0), .02)]
    return [*out, extrude([(-.32, 0), (.32, 0)] + [(.32 * math.cos(PI * i / 14), .56 + .32 * math.sin(PI * i / 14)) for i in range(15)], .12, madeira('#8a4f27'), .02, (0, -.22, .02)), *[box((x, -.29, .40), (.02, .02, .80), madeira('#5b3520'), .005) for x in (-.16, 0, .16)]]


def nuvem_escura():
    return [_nuvem(V('#7f88ab', .55, .15, .15), 1.05, 1.15)]


def luz():
    m, out = V('#fff6d0', .4, .2, .1, glow=2.2), []
    for i in range(16):
        a, L = 2 * PI * i / 16, 1.02 if i % 2 == 0 else .74
        out.append(tube([(math.sin(a) * .42, 0, 1.08 + math.cos(a) * .42), (math.sin(a) * L, 0, 1.08 + math.cos(a) * L)], .060, V('#ffd86b', .4, .2, .1, glow=1.4), [1, .12], res=2))
    return [ball((0, 0, 1.08), .36, m, detail=5), *out]


def planta():
    f = V('#3fae55', .5, .2, .2)
    folhas = [tube([(0, 0, .72), (math.cos(a) * .22 * e, math.sin(a) * .16, .72 + .62 * h), (math.cos(a) * .62 * e, math.sin(a) * .34, .72 + 1.16 * h)], .135, f, [.7, 1.1, .12]) for a, e, h in ((.1, 1, .72), (1.0, .8, 1.0), (1.9, .6, 1.16), (2.6, .9, .92), (3.2, 1, .70), (4.2, .8, .86), (5.3, .8, .90))]
    return [lathe([(0, 0), (.36, .01), (.40, .05), (.52, .62), (.60, .64), (.60, .82), (.50, .82), (.48, .72), (0, .72)], V('#d9784a', .6, .15, .06)), *folhas]



# --- instrumentos, ferramentas e escritório ---------------------------------
def machado():
    m, a = madeira('#a8643a'), aco('#b9c0d6')
    return [gira([tube([(0, 0, 0), (.04, 0, 1.2), (0, 0, 2.24)], .085, m, [1.15, .9, 1]), box((.06, 0, 1.92), (.34, .26, .38), aco('#8a92ab'), .05), extrude(rounded([(.16, 1.76), (.50, 1.56), (.78, 1.46), (.86, 1.92), (.78, 2.38), (.50, 2.28), (.16, 2.08)], .10), .14, a, .06)], (0, -.18, 0), (0, 0, .6))]


def serrote():
    a, m = aco('#c3c9de'), madeira('#c9783c')
    dentes = [(1.30 - i * .105 + (.0525 if k else 0), .62 - (.085 if k else 0) - .10 * (i * .105 / 1.9)) for i in range(18) for k in (0, 1)]
    return [gira([extrude([(-.60, 1.12), (1.30, .86), *dentes, (-.60, .50)], .05, a, .012), extrude(rounded([(-1.20, .34), (-.56, .40), (-.50, 1.20), (-1.0, 1.24), (-1.26, .90)], .14), .18, m, .06), extrude(rounded([(-1.02, .60), (-.78, .62), (-.76, .98), (-.98, 1.0)], .08), .20, V('#5b3520', .6, .1, 0), .02)], (0, 0, 0))]


def lanca():
    return [tube([(0, 0, 0), (0, 0, 2.3)], .055, madeira('#a8643a'), res=2), lathe([(0, .62), (.02, .56), (.155, .16), (.06, 0), (0, 0)], aco('#c3c9de'), (0, 0, 2.28), steps=6), *[ring((0, 0, z), .06, .022, ouro()) for z in (2.18, 2.26)]]


def pedrinhas():
    return [ball(l, r, V(c, .55, .3, .08), (0, 0, q)) for l, r, c, q in (((-.76, 0, .22), (.38, .30, .22), '#9aa0b4', .2), ((-.18, -.28, .20), (.34, .28, .20), '#b6bccd', -.3), ((.44, -.22, .23), (.38, .30, .23), '#8a90a6', .4), ((.96, .06, .20), (.32, .28, .20), '#adb3c6', 0), ((.10, .0, .58), (.34, .28, .20), '#a3a9bc', -.2))]


def arco():
    m, c = madeira('#a8643a'), V('#fff3dc', .5, .2, .1)
    pts = [(.0 + .74 * math.cos(a), 0, 1.24 + 1.24 * math.sin(a)) for a in [-PI / 2 + PI * i / 12 for i in range(13)]]
    return [tube([(-.10, 0, .0), *pts[1:-1], (-.10, 0, 2.48)], .065, m, [.6, .8] + [1.1] * 9 + [.8, .6]), tube([(-.06, 0, .04), (-.34, 0, 1.24), (-.06, 0, 2.44)], .014, c, res=1), box((.74, 0, 1.24), (.17, .17, .42), V('#5b3520', .6, .1, 0), .05),
            tube([(-.34, -.06, 1.24), (1.16, -.06, 1.24)], .030, madeira('#d9a24a'), res=2), lathe([(0, .26), (.02, .22), (.095, 0), (0, 0)], aco(), (1.14, -.06, 1.24), (0, PI / 2, 0)), *[box((-.22, -.06, 1.24 + s * .07), (.26, .03, .12), V(CORAL, .5, .2, .1), .01, (0, s * .35, 0)) for s in (-1, 1)]]


def pandeiro():
    o = [ring((0, 0, 0), .92, .11, madeira('#c9783c'), (0, 0, 0), (1, 1, 1.5)), puck((0, 0, .06), .88, .06, V('#fff3dc', .6, .1, .2), .02), *[puck((.96 * math.cos(a), .96 * math.sin(a), 0), .17, .07, ouro(), .025) for a in [2 * PI * i / 8 for i in range(8)]]]
    return [_em_pe([*o, box((0, .0, .10), (.11, .72, .03), ouro(), .012), box((0, .14, .102), (.46, .11, .03), ouro(), .012)], 1.10)]


def _em_pe(partes, z):
    o = gira(partes, (PI / 2 - .10, 0, .15), (0, 0, 0))
    o.location = (0, 0, z)
    return o


def tambor():
    v, o, c = V('#e2453c', .45, .4, .1), ouro(), V('#fff3dc', .6, .1, .2)
    out = [lathe([(0, .10), (.70, .10), (.86, 1.34), (0, 1.34)], v), ring((0, 0, .14), .72, .07, o), ring((0, 0, 1.32), .87, .075, o), puck((0, 0, 1.36), .84, .06, c, .025)]
    for i in range(12):
        a, b = 2 * PI * i / 12, 2 * PI * (i + .5) / 12
        out += [tube([(.89 * math.cos(a), .89 * math.sin(a), 1.28), (.75 * math.cos(b), .75 * math.sin(b), .18)], .022, c, res=2), tube([(.75 * math.cos(b), .75 * math.sin(b), .18), (.89 * math.cos(a + PI / 6), .89 * math.sin(a + PI / 6), 1.28)], .022, c, res=2)]
    return out + [o_ for s in (-1, 1) for o_ in (tube([(s * .10, -.10, 1.50), (s * .78, .24, 1.96)], .038, madeira('#d9a24a'), res=2), ball((s * .08, -.11, 1.48), .085, c))]


def flauta():
    m = madeira('#c9783c')
    return [gira([tube([(-1.16, 0, .5), (1.16, 0, .5)], .125, m, res=2), *[ring((x, 0, .5), .125, .03, ouro(), (0, PI / 2, 0)) for x in (-1.06, -.62, 1.06)], *[ball((-.30 + i * .22, -.115, .53), (.045, .03, .045), V('#3a1d10', .5, .2, 0)) for i in range(6)]], (0, -.22, 0), (0, 0, .5))]


def remo():
    return [gira([tube([(0, 0, .5), (0, 0, 2.5)], .05, madeira('#c98648'), res=2), extrude(rounded([(-.15, 0), (.15, 0), (.20, .62), (.05, .86), (-.05, .86), (-.20, .62)], .07), .08, madeira('#8a4f27'), .03)], (0, .12, 0))]


def armadura():
    a, e, o = aco('#c3c9de'), aco('#8e97b4'), ouro()
    peito = [(-.84, 2.02), (-.44, 2.16), (-.26, 1.94), (0, 1.86), (.26, 1.94), (.44, 2.16), (.84, 2.02), (.92, 1.46), (.72, .60), (-.72, .60), (-.92, 1.46)]
    out = [extrude(rounded(peito, .10), .56, a, .17), box((0, 0, .50), (1.52, .60, .24), o, .08), *[extrude(rounded([(x - .22, .10), (x + .22, .10), (x + .20, .46), (x - .20, .46)], .05), .44, e, .05) for x in (-.50, 0, .50)]]
    out += [tube([(0, -.285, 1.70), (0, -.30, 1.20), (0, -.285, .68)], .026, e), *[tube([(0, -.30, 1.20), (s * .34, -.30, 1.08), (s * .78, -.285, 1.26)], .026, e) for s in (-1, 1)], *cruz(0, -.31, 1.54, .40, .08, o, .05)]
    return [*out, *[ball((s * .94, 0, 1.86), (.30, .36, .24), e, (0, s * .35, 0)) for s in (-1, 1)], *[tube([(s * .72, -.34, 1.76), (s * .98, -.36, 1.62), (s * 1.18, -.20, 1.62)], .035, o) for s in (-1, 1)]]


def caderno():
    v, p = V('#ff5a4f', .4, .4, .1), V(PAPEL, .6, .1, .1)
    t_ = [box((0, 0, 1.06), (1.50, .20, 2.0), p, .03), box((0, -.10, 1.06), (1.58, .05, 2.08), v, .024), box((0, .10, 1.06), (1.58, .05, 2.08), v, .024), box((.06, -.135, 1.50), (.86, .03, .46), p, .012), *[box((.06 - .08 * i, -.155, 1.58 - .15 * i), (.60 - .16 * i, .015, .05), V('#b9b2c8', .5, .2, 0), .006) for i in range(2)], *[ring((-.78, 0, .24 + i * .235), .13, .028, aco(), (PI / 2, 0, 0)) for i in range(8)]]
    return [gira([*t_, *cruz(.06, -.14, .74, .44, .09, V(BRANCO, .4, .3, .1), .03)], (0, 0, -.18))]


def caneta():
    b, a = V('#3f7bff', .25, .7, .1), aco('#c3c9de')
    return [gira([lathe([(0, 0), (.03, .02), (.13, .36), (0, .36)], a), lathe([(0, .34), (.14, .34), (.165, .44), (.165, 1.60), (0, 1.60)], b), lathe([(0, 1.56), (.18, 1.56), (.18, 2.30), (.13, 2.40), (0, 2.40)], V('#1f4fb8', .25, .7, .1)), box((.18, -.06, 2.0), (.07, .09, .62), a, .03), ring((0, 0, 1.58), .17, .025, a)], (0, .30, 0), (0, 0, .2))]


def jornal():
    p, k = V('#f7f2e4', .8, .05, .05), V('#4a4658', .6, .1, 0)
    out = [box((.05, .05, 1.0), (2.06, .06, 1.66), V('#e6dfcc', .8, .05, .05), .02), box((0, 0, 1.0), (2.10, .06, 1.70), p, .02), text('BOAS NOVAS', .29, .03, k, (0, -.045, 1.64), bevel=.004), box((0, -.035, 1.46), (1.86, .02, .025), k, .004), box((-.50, -.035, .98), (.86, .03, .70), V('#8fb8e8', .5, .2, .1), .01), *cruz(-.50, -.055, .98, .50, .09, V(OURO, .4, .4, 0), .02)]
    return [*out, *[box((.48, -.035, 1.28 - i * .15), (.84 - .18 * (i == 4), .02, .05), V('#a9a3b4', .6, .1, 0), .005) for i in range(5)], *[box((0 - .2 * (i == 1), -.035, .48 - i * .14), (1.84 - .4 * (i == 1), .02, .05), V('#a9a3b4', .6, .1, 0), .005) for i in range(2)]]


def cracha():
    v = V('#ff5a4f', .5, .3, .1)
    return [*[tube([(s * .20, .0, 1.66), (s * .36, .02, 2.10), (s * .46, .02, 2.66)], .045, v) for s in (-1, 1)], box((0, 0, 1.62), (.44, .08, .14), aco(), .03), box((0, 0, .80), (1.16, .10, 1.56), V(BRANCO, .4, .4, .1), .049, seg=7), box((0, -.012, 1.38), (1.16, .10, .40), v, .049, seg=7), puck((0, -.06, .86), .28, .04, V('#ffd9ae', .5, .2, .2), .015, (PI / 2, 0, 0)), *[eye((s * .09, -.085, .90), .028) for s in (-1, 1)], smile((0, -.085, .80), .07, .012), *[box((0, -.06, .42 - i * .13), (.70 - .22 * i, .02, .055), V('#b9b2c8', .5, .2, 0), .006) for i in range(2)], *cruz(0, -.075, 1.38, .24, .05, V(BRANCO, .4, .3, .1), .02)]


def impressora():
    c, e = V('#d7dcec', .35, .5, .1), V('#8e97b4', .35, .5, .05)
    return [box((0, 0, .62), (2.1, 1.16, .86), c, .14, seg=7), box((0, -.02, .98), (1.80, 1.0, .16), e, .06), box((0, -.56, .58), (1.50, .10, .12), tinta(), .03), _solta([box((0, 0, .46), (1.30, .03, .96), V(PAPEL, .7, .1, .1), .012), *[box((-.10 * (i % 2), -.02, .76 - i * .15), (.96 - .2 * (i % 2), .012, .05), V('#b9b2c8', .5, .2, 0), .004) for i in range(4)]], (-.16, 0, 0), (0, .22, .98)), _solta([box((0, -.34, 0), (1.30, .70, .03), V(PAPEL, .7, .1, .1), .012)], (.20, 0, 0), (0, -.56, .50)), ball((.86, -.585, .86), .05, V('#35e08a', .3, .4, 0, glow=1.2)), box((.56, -.585, .86), (.34, .02, .10), V('#3fd0ff', .3, .5, 0, glow=.5), .01)]


def antena():
    a, v = aco('#9aa2bd'), V('#ff4f4a', .3, .5, 0, glow=.8)
    f = lambda z: .44 * (1 - z / 2.3) + .03  # noqa: E731
    out = [tube([(sx * f(0), sy * f(0), 0), (sx * f(2.0), sy * f(2.0), 2.0)], .038, a, res=2) for sx in (-1, 1) for sy in (-1, 1)]
    for i in range(5):
        z0, z1 = .1 + i * .38, .1 + (i + 1) * .38
        for s in (-1, 1):
            out += [tube([(-f(z0) * s, -f(z0), z0), (f(z1) * s, -f(z1), z1)], .020, a, res=2), tube([(s * f(z0), -f(z0) * s, z0), (s * f(z1), f(z1) * s, z1)], .020, a, res=2)]
        out.append(tube([(-f(z1), -f(z1), z1), (f(z1), -f(z1), z1)], .022, a, res=2))
    out += [ball((0, 0, 2.16), .10, v), tube([(0, 0, 1.9), (0, 0, 2.1)], .03, a, res=2)]
    return out + [tube([(s * r * math.cos(q), 0, 2.16 + r * math.sin(q)) for q in [-.7 + .175 * i for i in range(9)]], .035, V('#4f9dff', .3, .5, .05, glow=.7)) for s in (-1, 1) for r in (.38, .62, .86)]


def cabo():
    b, a = V('#3f7bff', .35, .5, .1), V('#2b2f4a', .35, .5, 0)
    pts = [(-.84, 0, .48), (-.50, 0, .48), (-.20, -.05, .86), (.10, -.10, .52), (-.10, -.16, .24), (-.34, -.08, .44), (.10, .05, .78), (.50, 0, .48), (.84, 0, .48)]
    return [tube(pts, .068, b), *[o for s in (-1, 1) for o in (box((s * 1.0, 0, .48), (.40, .20, .30), a, .07), box((s * 1.28, 0, .48), (.22, .11, .20), aco(), .02), tube([(s * .80, 0, .48), (s * .70, 0, .48)], .09, a, res=2))]]


def mesa_dev():
    m, e, c = madeira('#c98648'), aco('#5a607a'), tinta()
    out = [box((0, 0, .90), (2.5, .96, .11), m, .04), *[tube([(s * 1.06, y, .86), (s * 1.16, y * 1.15, 0)], .05, e, res=2) for s in (-1, 1) for y in (-.36, .36)], box((.06, .20, 1.56), (1.16, .08, .70), c, .035), box((.06, .155, 1.56), (1.06, .03, .60), V('#1b2050', .25, .7, 0, glow=.3), .01), box((.06, .24, 1.10), (.12, .07, .34), e, .03), box((.06, .20, .965), (.46, .26, .04), e, .015)]
    for j, lin in enumerate(((('#ff7ab8', .18), ('#fbf9ff', .30)), (('#5ff2e6', .26), ('#ffc233', .14)), (('#8ef0a8', .42),), (('#8f7bff', .28),))):
        x = -.40 + .07 * (j in (1, 2))
        for cor, w in lin:
            out.append(box((x + w / 2, .135, 1.77 - j * .13), (w, .012, .05), V(cor, .4, .3, 0, glow=.7), .005))
            x += w + .05
    out += [*cruz(.40, .13, 1.62, .24, .045, V(OURO, .3, .5, 0, glow=.7), .012), box((.02, -.20, .975), (.86, .28, .05), V('#e6e9f6', .4, .4, .1), .02), *[box((-.34 + i * .105, -.27 + j * .09, 1.005), (.085, .07, .02), V(BRANCO, .4, .4, .1), .008) for i in range(8) for j in range(3)], ball((.66, -.20, .99), (.09, .13, .06), V(BRANCO, .3, .6, .1)), puck((1.0, -.06, 1.06), .11, .22, V(CORAL, .3, .5, .1), .03), ring((1.12, -.06, 1.07), .07, .02, V(CORAL, .3, .5, .1), (PI / 2, 0, 0))]
    return out + [box((-.94, .04, .985 + i * .085), (.44 - .04 * i, .32, .08), V(k, .5, .3, .1), .02, (0, 0, .1 * i)) for i, k in enumerate((ROXO, OURO, CORAL))]


def lapide():
    p = V('#aab0c4', .8, .05, .05)
    return [extrude([(-.66, 0), (.66, 0)] + [(.66 * math.cos(PI * i / 20), 1.16 + .66 * math.sin(PI * i / 20)) for i in range(21)], .34, p, .07, (0, 0, .10)), box((0, 0, .09), (1.66, .66, .20), V('#8a90a6', .8, .05, .05), .05), *cruz(0, -.18, 1.24, .74, .13, V('#7f86a0', .8, .05, .05), .04), *[ball((s * .76, -.26, .14), (.24, .18, .14), V(GRAMA, .7, .05, .2)) for s in (-1, 1)]]


# --- casa e palco, segunda parte -------------------------------------------
def cadeira():
    m, e = madeira('#b9713c'), madeira('#8a4f27')
    return [box((0, 0, .92), (.96, .90, .11), m, .04), *[box((s * .40, -.36, .45), (.12, .12, .90), e, .03) for s in (-1, 1)], *[box((s * .40, .38, 1.08), (.12, .12, 2.16), e, .03) for s in (-1, 1)], *[box((0, .38, z), (.78, .08, .20), m, .03) for z in (1.36, 1.68, 2.0)], *[box((0, y, .40), (.74, .07, .07), e, .02) for y in (-.36, .38)]]


def cadeira_gamer():
    c, v, a = V('#2b2f4a', .5, .3, .05), V('#ff4f4a', .5, .3, .1), aco('#5a607a')
    costas = lambda w, h, d, m_, y, z: shape(lambda q: tuple(k * s for k, s in zip(_squircle(q, 4), (w, d, h))), m_, (0, y, z), (-.10, 0, 0), detail=6)  # noqa: E731
    out = [costas(.52, .78, .15, c, .36, 1.72), costas(.24, .66, .10, v, .25, 1.70), costas(.30, .13, .10, c, .16, 2.18), box((0, -.06, .90), (1.0, .98, .22), c, .09), box((0, -.10, .96), (.50, .86, .18), v, .07), puck((0, 0, .52), .07, .62, a, .02), *cruz(0, .10, 1.72, .36, .07, V(BRANCO, .4, .3, .1), .03)]
    for i in range(5):
        a_ = 2 * PI * i / 5 - PI / 2
        out += [tube([(0, 0, .24), (.56 * math.cos(a_), .56 * math.sin(a_), .15)], .055, a, res=2), ball((.60 * math.cos(a_), .60 * math.sin(a_), .08), .085, tinta())]
    return out + [o for s in (-1, 1) for o in (box((s * .60, -.02, 1.22), (.15, .58, .08), c, .035), box((s * .60, .06, 1.04), (.07, .12, .32), a, .02))]


def quadro():
    m = madeira('#a8643a')
    return [box((0, 0, 1.06), (2.2, .12, 1.72), V('#9fd4ff', .5, .2, .1), .01), *[box((0, -.03, 1.06 + s * .86), (2.40, .22, .18), m, .05) for s in (-1, 1)], *[box((s * 1.11, -.03, 1.06), (.18, .22, 1.90), m, .05) for s in (-1, 1)], ball((.52, -.05, 1.44), (.17, .04, .17), V(OURO, .4, .3, 0, glow=.5)), extrude([(-1.02, .28), (1.02, .28), (1.02, .66), (.56, .88), (.10, .70), (-.40, 1.02), (-1.02, .66)], .04, V('#5cbf5a', .6, .1, .15), .01, (0, -.07, 0)), *cruz(-.40, -.09, 1.16, .34, .07, V(BRANCO, .4, .3, .1), .02)]


def abajur():
    m = madeira('#8a5a30')
    return [lathe([(0, 0), (.36, 0), (.38, .05), (.12, .14), (0, .15)], m), tube([(0, 0, .1), (0, 0, 1.5)], .05, m, res=2), lathe([(.62, 0), (.36, .80), (.33, .80), (.58, .02)], V('#ffe2a0', .6, .1, .4, glow=.9), (0, 0, 1.36)), *[ring((0, 0, z), r, .022, ouro()) for z, r in ((1.37, .61), (2.15, .35))], ball((0, 0, 1.66), .16, V('#fff6d8', .4, .1, 0, glow=2.5)), tube([(.20, -.30, 1.40), (.20, -.30, 1.16)], .012, ouro(), res=2), ball((.20, -.30, 1.13), .035, ouro())]


def bandeira():
    v = V(ROXO, .55, .15, .15)
    return [tube([(-.84, 0, 0), (-.84, 0, 2.5)], .055, madeira('#8a4f27'), res=2), ball((-.84, 0, 2.56), .10, ouro()), sheet(lambda a, b: (-.80 + 1.66 * a, -.16 * math.sin(a * 5.4) * (.3 + .7 * a), 1.36 + 1.0 * b - .10 * a + .05 * math.sin(a * 5.4)), v, 30, 12, .05), *_cruz_em(.02, -.20, 1.82, .62)]


def _cruz_em(x, y, z, h):
    o = gira(cruz(0, 0, 0, h, h * .19, V(BRANCO, .4, .3, .15), .05), (0, 0, .22), (0, 0, 0))
    o.location = (x, y, z)
    return [o]


def vitral():
    arco_ = lambda w, h: [(-w, 0), (w, 0)] + [(w * math.cos(PI * i / 20), h + w * math.sin(PI * i / 20)) for i in range(21)]  # noqa: E731
    out, rnd = [extrude(arco_(.80, 1.50), .20, madeira('#8a5a30'), .06), extrude(arco_(.68, 1.50), .06, V('#2b2240', .4, .5, 0), .01, (0, -.09, .08))], random.Random(3)
    cores = ('#ff5a5a', '#ffb03d', '#35c07d', '#4f9dff', '#8a5be0', '#ff7ab8', '#3fd0d8')
    for j in range(9):
        for i in range(5):
            x, z = -.52 + i * .26, .24 + j * .24
            if z < 1.5 or x * x + (z - 1.58) ** 2 < .34:
                out.append(box((x, -.125, z), (.235, .03, .215), V(rnd.choice(cores), .2, .7, .1, glow=.55), .012, (0, rnd.choice((0, 0, .0)), 0)))
    return [*out, *cruz(0, -.16, 1.20, 1.10, .17, V('#fff6d8', .35, .5, .1, glow=.5), .05)]


def banca():
    m, e, out = madeira('#a8643a'), madeira('#8a4f27'), []
    out += [box((0, 0, .42), (2.2, .90, .84), m, .04), *[box((s * .98, .20, 1.30), (.10, .10, 1.50), e, .02) for s in (-1, 1)], *[box((x, -.46, .42), (.02, .02, .80), e, .005) for x in (-.66, -.22, .22, .66)]]
    for i in range(7):
        c = V('#ff5a4f' if i % 2 == 0 else BRANCO, .55, .1, .15)
        x = -1.08 + i * .36
        out += [gira([box((0, 0, 0), (.35, 1.0, .07), c, .02)], (.34, 0, 0), (0, 0, 0)), ball((x, -.56, 1.80), (.175, .05, .14), c)]
        out[-2].location = (x, -.10, 1.98)
    cores = ('#ff5a4f', '#ffa53d', '#ffd34d', '#7ccb5b', '#8a5be0', '#ff5a4f', '#ffa53d')
    return out + [ball((-.90 + i * .30, y, .98 + z), .17, V(k, .3, .6, .15)) for i, k in enumerate(cores) for y, z in ((-.26, 0), (.08, .06))]


def cerca():
    m, e = madeira('#c98648'), madeira('#a8643a')
    return [*[box((0, .05, z), (2.7, .08, .15), e, .03) for z in (.36, .76)], *[extrude(rounded([(-.11, 0), (.11, 0), (.11, 1.0), (0, 1.16), (-.11, 1.0)], .03), .09, m, .025, (x, -.03, 0)) for x in (-1.10, -.66, -.22, .22, .66, 1.10)]]


def poste():
    a = V('#2b2f4a', .4, .5, 0)
    return [lathe([(0, 0), (.24, 0), (.24, .08), (.12, .22), (0, .24)], a), tube([(0, 0, .1), (0, 0, 2.0), (.08, 0, 2.36), (.34, 0, 2.50), (.60, 0, 2.50)], .06, a), lathe([(0, 0), (.26, 0), (.20, .12), (.07, .20), (0, .20)], a, (.66, 0, 2.38)), ball((.66, 0, 2.38), (.19, .19, .10), mat('#ffe9ae', .3, .2, 0, glow=4))]


def holofote():
    a, c, z = V('#2b2f4a', .4, .5, 0), aco('#5a607a'), 1.42
    luz_ = _solta([puck((0, 0, 0), .46, .80, a, .09, (PI / 2, 0, 0)), ring((0, -.42, 0), .46, .06, aco(), (PI / 2, 0, 0)), puck((0, -.42, 0), .40, .06, mat('#fff0c4', .3, .2, 0, glow=3), .02, (PI / 2, 0, 0)), *[box((s * .51, .05, 0), (.06, .20, .20), aco(), .02) for s in (-1, 1)]], (-.10, 0, .35), (0, 0, z))
    return [luz_, tube([(-.56, .05, z), (-.58, .05, z - .46), (0, .05, z - .64), (.58, .05, z - .46), (.56, .05, z)], .045, c), tube([(0, .05, z - .64), (0, .05, .42)], .06, c, res=2), *[tube([(0, .05, .56), (x, y, .05)], .045, c, res=2) for x, y in ((-.50, -.24), (.50, -.24), (0, .50))]]


# --- Bíblia, segunda parte -------------------------------------------------
def tigela():
    m = V('#c9783c', .5, .3, .08)
    return [lathe([(0, 0), (.38, 0), (.40, .08), *_macio([(.52, .12), (.92, .44), (1.10, .86)]), (1.02, .88), (.84, .50), (0, .46)], m), puck((0, 0, .74), .96, .07, V('#c4402e', .25, .6, .1), .02), *[ball((x, y, .79), r, V(c, .4, .3, .1)) for x, y, r, c in ((-.40, -.30, .10, '#ffa53d'), (.24, -.42, .11, '#7ccb5b'), (.46, .02, .10, '#ffa53d'), (-.10, -.04, .09, '#fff3dc'))], ring((0, 0, .62), .985, .030, V('#fff3dc', .5, .2, .1))]


def jarro_luz():
    return [*jarro(), *_fogo(0, 0, 1.80, .48)]


def cacos():
    m, e = V('#c8764a', .55, .25, .08), V('#8f4a2c', .6, .1, .05)
    out = []
    for at, rot, pts in (((-.72, .0, .16), (.9, .2, .3), [(-.40, -.30), (.36, -.34), (.46, .14), (.10, .36), (-.34, .22)]), ((.66, .05, .18), (.8, -.3, -.2), [(-.44, -.28), (.40, -.24), (.30, .26), (-.10, .38), (-.46, .10)]), ((.02, -.24, .20), (1.0, .1, .0), [(-.34, -.28), (.34, -.30), (.38, .20), (-.04, .34)]), ((.06, .20, .52), (.5, .5, .2), [(-.36, -.26), (.30, -.32), (.34, .22), (-.24, .32)])):
        o = gira([extrude(rounded(pts, .05), .13, m, .035), extrude(rounded([(x * .72, z * .72) for x, z in pts], .05), .02, e, .004, (0, .066, 0))], rot, (0, 0, 0))
        o.location = at
        out.append(o)
    return [*out, *[ball((x, y, .05), (.07, .06, .045), m) for x, y in ((-.20, -.52), (.42, -.46), (1.16, -.20), (-1.16, -.22))]]


def mesa_farta():
    pano = V(BRANCO, .7, .05, .25)
    out = [*mesa(), box((0, 0, 1.0), (2.56, 1.06, .05), pano, .02), box((0, -.53, .86), (2.56, .03, .30), pano, .012), box((0, -.548, .76), (2.56, .02, .05), V(CORAL, .5, .2, .1), .006)]
    return [*out, _coloca(pao(), -.78, -.08, 1.02, .40), _coloca(uvas(), .46, -.10, 1.00, .30), _coloca(copo(), 1.0, -.10, 1.02, .28), _coloca(jarro(), -.10, .06, 1.02, .36)]


def _bebe(x, z):
    p, b = V('#e0a876', .5, .2, .25), V('#fff6ea', .7, .05, .3)
    return [shape(lambda d: (d.x * .66 + .30, d.y * .34, d.z * .30), b, (x, 0, z), (0, -.10, 0)), ball((x - .44, -.10, z + .16), (.29, .27, .28), p), shape(lambda d: (d.x * .34, d.y * .32, d.z * .33), b, (x - .44, -.06, z + .17), detail=6, keep=lambda d: d.y > -.42 or d.z > .62), *[tube([(x - .44 + s * .11 - .045, -.365, z + .17), (x - .44 + s * .11, -.375, z + .145), (x - .44 + s * .11 + .045, -.365, z + .17)], .014, V(INK, .3, .4, 0), res=4) for s in (-1, 1)], smile((x - .44, -.375, z + .06), .05, .011, bow=.05), *[cheek((x - .44 + s * .17, -.335, z + .08), .045, yaw=s * .4) for s in (-1, 1)], tube([(x - .16, -.33, z + .06), (x + .28, -.36, z + .02), (x + .76, -.24, z - .02)], .020, V('#9fc4ff', .6, .1, .1))]


def bebe():
    return _bebe(0, .36)


def cestinho_bebe():
    m, e = V('#b9783f', .65, .1, .05), V('#8a5a30', .65, .1, .05)
    f = lambda z: .78 + .26 * z / .60  # noqa: E731
    out = [lathe([(0, .02), (.74, .03), (1.02, .58), (.96, .58), (.70, .12), (0, .10)], e), *[ring((0, 0, .08 + i * .125), f(.08 + i * .125), .055, m if i % 2 else V('#c98f56', .65, .1, .05)) for i in range(5)]]
    o = gira(out, (0, 0, 0), (0, 0, 0))
    o.scale = (1.18, .74, 1)
    return [o, *_bebe(.10, .58)]


def lenha():
    out, c = [], V('#e6bd84', .6, .1, .05)
    for i, (y, z) in enumerate(((-.24, .19), (.18, .19), (-.03, .53))):
        m = madeira(('#8a5a30', '#7a4a2c', '#9a6a3e')[i])
        out += [puck((0, y, z), .19, 2.2, m, .03, (0, PI / 2, 0)), *[puck((s * 1.10, y, z), .155, .03, c, .008, (0, PI / 2, 0)) for s in (-1, 1)], *[ring((1.118, y, z), r, .010, V('#c98f56', .6, .1, 0), (0, PI / 2, 0)) for r in (.05, .10)]]
    return [*out, *[ring((x, -.03, .32), .42, .040, V('#f3e2b8', .7, .1, 0), (0, PI / 2, 0), (1.0, .98, 1)) for x in (-.56, .56)]]


def templo_ruina():
    p, q = V('#efe2c8', .75, .05, .1), V('#d9c49c', .75, .05, .1)
    out = [box((0, 0, .10), (2.6, 1.1, .20), q, .04)]
    for x, h in ((-.92, 1.70), (-.34, .74), (.30, 1.30), (.90, .46)):
        out += [box((x, 0, .26), (.38, .38, .12), q, .03), puck((x, 0, .30 + h / 2), .135, h, p, .03), *[tube([(x + .13 * math.cos(a), .13 * math.sin(a), .34), (x + .13 * math.cos(a), .13 * math.sin(a), .28 + h)], .018, p, res=1) for a in [2 * PI * i / 10 for i in range(10)]], shape(lambda d: (d.x * .14, d.y * .14, d.z * .09 * (1 + .9 * d.x)), p, (x, 0, .30 + h), detail=4)]
    out += [box((-.92, 0, 2.06), (.40, .40, .14), q, .03), gira([puck((0, 0, 0), .135, .80, p, .03, (0, PI / 2, 0))], (0, 0, .5), (0, 0, 0))]
    out[-1].location = (.52, -.60, .14)
    return [*out, *[box((x, y, .09), (.24, .20, .18), q, .05, (0, 0, a)) for x, y, a in ((-.66, -.66, .4), (1.16, -.58, -.3))]]


def piramide():
    rnd, out = random.Random(2), [box((0, 0, .04), (2.9, 2.2, .08), V('#e6c98f', .85, .03, .1), .03)]
    n = 10
    for j in range(n):
        w, z = 2.5 * (1 - j / n), .08 + j * .185
        out.append(box((0, 0, z + .0925), (w, w * .86, .18), V(rnd.choice(('#e8c07a', '#dfb36a', '#f0cb88')), .8, .04, .1), .022))
        k = max(2, round(w / .36))
        out += [box((-w / 2 + (i + .5) * w / k + (.06 if j % 2 else 0), -w * .43 - .003, z + .0925), (.012, .012, .15), V('#b98a4a', .8, .03, 0), .002) for i in range(k)]
    return [*out, lathe([(0, .26), (.18, 0), (0, 0)], ouro(), (0, 0, .08 + n * .185 - .02), (0, 0, PI / 4), steps=4)]


def porta_luz():
    p, g = V('#e8cf9f', .7, .05, .1), mat('#fff3c4', .4, .1, 0, glow=2.2)
    arco_ = lambda w, h: [(-w, 0), (w, 0)] + [(w * math.cos(PI * i / 20), h + w * math.sin(PI * i / 20)) for i in range(21)]  # noqa: E731
    out = [extrude(arco_(.86, 1.34), .34, p, .06), extrude(arco_(.60, 1.34), .08, g, .01, (0, -.15, .0)), box((0, -.10, .05), (1.96, .70, .12), V('#d9b97c', .7, .05, .1), .03)]
    return [*out, *[box((.73 * math.cos(a), -.185, 1.34 + .73 * math.sin(a)), (.03, .02, .24), V('#b98f52', .7, .05, 0), .004, (0, PI / 2 - a, 0)) for a in [PI * i / 8 for i in range(9)]], *[box((s * .73, -.185, z), (.24, .02, .03), V('#b98f52', .7, .05, 0), .004) for s in (-1, 1) for z in (.44, .88)]]


def serpente_bronze():
    m, b = madeira('#7a4a2c'), V('#d9812e', .25, .6, .05, metal=.35)
    helice = [(.20 * math.cos(a), .20 * math.sin(a) - .02, .50 + a * .125) for a in [i * .5 for i in range(25)]]
    X, Y, Z = .30, -.24, 2.34
    return [tube([(0, 0, 0), (0, 0, 2.5)], .075, m, res=2), tube([(-.46, 0, 2.12), (.46, 0, 2.12)], .065, m, res=2), tube([(.34, -.02, .30), *helice, (.10, -.20, 2.14), (X, Y + .06, Z)], .075, b, [.3, *[1] * 25, 1.05, 1.1]), ball((X + .05, Y, Z + .02), (.17, .14, .12), b), *[eye((X + .06 + s * .07, Y - .125, Z + .05), .030, yaw=s * .3) for s in (-1, 1)], shape(lambda d: (d.x * .42, d.y * .32, max(0, d.z) * .18), V(TERRA, .8, .05, .05))]


def idolo():
    m, e, o = V('#b98548', .55, .2, .05), V('#7a5230', .6, .1, .05), ouro()
    return [box((0, 0, .18), (1.24, .96, .36), V('#8a90a6', .8, .05, .05), .05), box((0, 0, .80), (.78, .62, .92), V('#a5713a', .55, .2, .05), .06), box((0, 0, 1.56), (.88, .70, .70), m, .07), *[box((s * .20, -.36, 1.66), (.20, .05, .12), e, .02) for s in (-1, 1)], box((0, -.36, 1.38), (.40, .05, .10), e, .02), box((0, -.38, 1.52), (.11, .10, .18), m, .03), *[box((s * .47, -.10, .86), (.17, .30, .60), m, .05) for s in (-1, 1)], box((0, 0, 1.95), (.92, .74, .12), o, .03), *[lathe([(0, .30), (.02, .27), (.15, 0), (0, 0)], o, (x, -.26, 2.0), steps=4) for x in (-.32, 0, .32)]]


def rocha_agua():
    a = V('#5bb8ff', .08, .9, .15)
    out = [*pedra()]
    return [*out, tube([(.28, -.62, .86), (.44, -.84, .70), (.52, -.94, .36), (.56, -.98, .06)], .13, a, [.7, 1, 1.1, 1.4]), tube([(.20, -.66, .80), (.30, -.90, .50), (.34, -1.0, .06)], .07, V('#a8dcff', .1, .9, .2), [.7, 1, 1.2]), shape(lambda d: (d.x * .96, d.y * .46, max(0, d.z) * .08), a, (.50, -1.04, 0)), *[ball((x, y, z), r, a) for x, y, z, r in ((.16, -1.10, .22, .055), (.80, -1.10, .26, .065), (.92, -1.0, .14, .05), (.66, -.98, .96, .045))]]


def _carro(cor, fogo):
    c, o, m = V(cor, .4, .4, .1), ouro(), madeira('#8a4f27')
    out = [extrude(rounded([(-.92, .62), (.56, .62), (.66, 1.44), (.50, 1.50), (.30, 1.22), (-.92, 1.28)], .08), .84, c, .06), extrude(rounded([(-.90, 1.20), (.32, 1.14), (.48, 1.42), (.66, 1.44), (.50, 1.56), (.28, 1.28), (-.92, 1.34)], .04), .90, o, .03), *[tube([(.50, y, .72), (1.10, y, .74), (1.56, y * .4, .92)], .055, m) for y in (-.16, .16)], *cruz(-.20, -.45, .94, .46, .09, o, .05)]
    for y in (-.56, .56):
        out += [ring((-.24, y, .50), .46, .060, m, (PI / 2, 0, 0)), puck((-.24, y, .50), .11, .16, o, .04, (PI / 2, 0, 0)), *[tube([(-.24, y, .50), (-.24 + .44 * math.cos(a), y, .50 + .44 * math.sin(a))], .032, o if fogo else m, res=2) for a in [2 * PI * i / 8 for i in range(8)]]]
    return out


def carruagem():
    return _carro('#3b56c9', False)


def carro_fogo():
    return [*_carro('#ff8a2e', True), *_fogo(-.96, -.10, 1.0, .46), *_fogo(-.62, .10, 1.26, .50), *_fogo(-1.06, .24, .60, .40), *_fogo(-.14, .16, 1.22, .36), *_fogo(-.24, -.66, .30, .22)]


def mel():
    m, h, t_ = V('#d99a4e', .4, .4, .1), V('#ffb51f', .1, .9, .2, glow=.15), madeira('#8a4f27')
    out = [lathe([(0, 0), *_macio([(.52, 0), (.82, .20), (.92, .62), (.80, 1.08), (.60, 1.30)]), (.60, 1.46), (.52, 1.46), (0, 1.40)], m), ring((0, 0, 1.44), .58, .09, t_), puck((0, 0, 1.44), .52, .06, h, .02)]
    for a, L in ((-2.3, .34), (-1.85, .62), (-1.45, .44), (-1.05, .74), (-.7, .30)):
        r1 = .66
        out.append(tube([(r1 * math.cos(a), r1 * math.sin(a), 1.44), ((r1 + .16) * math.cos(a), (r1 + .16) * math.sin(a), 1.20), ((r1 + .26) * math.cos(a), (r1 + .26) * math.sin(a), 1.20 - L)], .10, h, [1, 1, 1.15]))
    return [*out, tube([(.06, .0, 1.42), (.42, .06, 2.30)], .045, t_, res=2), *[ring((.10 + .05 * i, .01 * i, 1.56 + i * .12), .15, .04, t_, (0, .38, 0)) for i in range(3)], *[puck((x, -.945, z), .10, .05, V('#fff3dc', .5, .2, .1), .01, (PI / 2, 0, 0), steps=6) for x, z in ((-.10, .56), (.10, .56), (0, .73))]]


def cetro():
    o = ouro()
    return [gira([tube([(0, 0, 0), (0, 0, 1.96)], .062, o, res=2), ball((0, 0, .02), .10, o), *[ring((0, 0, z), .075, .028, o) for z in (.5, 1.10, 1.76, 1.86)], lathe([(0, 0), (.10, .02), (.24, .22), (.20, .30), (0, .30)], o, (0, 0, 1.94)), *[lathe([(0, .30), (.02, .26), (.085, 0), (0, 0)], o, (.20 * math.cos(a), .20 * math.sin(a), 2.18), (.3 * math.sin(a) * -1, .3 * math.cos(a), 0)) for a in [2 * PI * i / 5 - PI / 2 for i in range(5)]], ball((0, 0, 2.36), .17, V('#ff3f5f', .1, 1, .1))], (0, .12, 0))]


def tijolo():
    b, e = V('#d98a5a', .75, .06, .08), V('#8f4a2c', .75, .05, .05)
    t_ = [box((0, 0, .72), (2.1, .50, 1.24), b, .08)]
    torre = [(-.70, .34), (-.70, .84), (-.44, .84), (-.44, .68), (-.20, .68), (-.20, 1.02), (0, 1.20), (.20, 1.02), (.20, .68), (.44, .68), (.44, .84), (.70, .84), (.70, .34), (-.70, .34)]
    return [gira([*t_, *[tube([(a[0], -.255, a[1] - .02), (b_[0], -.255, b_[1] - .02)], .030, e, res=1) for a, b_ in zip(torre, torre[1:])], tube([(-.10, -.255, .32), (-.10, -.255, .48), (0, -.255, .56), (.10, -.255, .48), (.10, -.255, .32)], .026, e)], (0, 0, -.14))]


def sandalias():
    m, e = V('#c98f56', .65, .1, .05), V('#7a4a2c', .6, .15, .05)
    def pe():
        sola = [(.27 * math.cos(a) * (1 + .18 * math.sin(a)), .62 * math.sin(a)) for a in [2 * PI * i / 28 for i in range(28)]]
        return [gira([extrude(sola, .13, e, .05), extrude([(x * .9, z * .93) for x, z in sola], .05, m, .02, (0, -.07, 0))], (-PI / 2, 0, 0), (0, 0, 0)), tube([(-.25, .22, .08), (-.16, .16, .30), (.16, .16, .30), (.25, .22, .08)], .055, e), tube([(-.24, -.14, .08), (-.10, .0, .26), (.12, .16, .28)], .050, e), tube([(.24, -.14, .08), (.10, .0, .26), (-.12, .16, .28)], .050, e)]
    out = []
    for x, g in ((-.46, .30), (.50, -.10)):
        o = gira(pe(), (.42, 0, g), (0, 0, 0), 1.25)
        o.location = (x, 0, .28)
        out.append(o)
    return out


def manto():
    c, e = V('#8f5f3c', .8, .03, .12, sheen=.4), V('#6b4226', .8, .03, .1)
    def corpo(u, v):
        a, h = 2 * PI * u, v
        r = (.34 + .86 * (1 - h) ** .9) * (1 + .09 * math.cos(a * 9) * (1 - h * .8))
        return (r * math.cos(a), r * .52 * math.sin(a), .04 + 1.84 * h)
    return [sheet(corpo, c, 120, 24, .05), ring((0, 0, 1.88), .30, .085, e, (0, 0, 0), (1.05, .58, 1)), ball((0, -.24, 1.82), .085, ouro()), tube([(0, -.26, 1.78), (.03, -.56, .9), (0, -.66, .10)], .030, e)]


# --- sinais e ideias -------------------------------------------------------
def estrelas():
    out = []
    for x, z, r, q in ((-.92, 1.52, .30, .1), (-.30, 1.84, .42, -.1), (.44, 1.58, .32, .2), (1.02, 1.90, .26, -.2), (-.62, .90, .26, .2), (.10, 1.10, .30, 0), (.78, .92, .36, .1)):
        pts = [((r if i % 2 == 0 else r * .48) * math.cos(PI / 2 + i * PI / 5 + q), (r if i % 2 == 0 else r * .48) * math.sin(PI / 2 + i * PI / 5 + q)) for i in range(10)]
        out.append(extrude(rounded(pts, r * .14, 5), .16, V('#ffcb3d', .25, .7, .1, glow=.25), .05, (x, 0, z - .3)))
    return out


def gota():
    return [lathe([(0, 0), *_macio([(.30, .02), (.62, .26), (.72, .62), (.58, 1.06), (.28, 1.56), (.05, 1.98), (0, 2.06)])], V('#4fb4ff', .08, 1, .2)), shape(lambda d: (d.x * .10, d.y * .05, d.z * .24), V('#e6f6ff', .1, .9, .2, glow=.3), (-.34, -.56, .78), (.05, .25, 0))]


def anel():
    o, j = ouro(), V('#4f9dff', .08, 1, .1, glow=.15)
    return [ring((0, 0, .78), .66, .125, o, (PI / 2, 0, 0)), lathe([(0, 0), (.16, 0), (.26, .18), (0, .18)], o, (0, 0, 1.40)), lathe([(0, 0), (.36, .34), (.24, .50), (0, .50)], j, (0, 0, 1.48), steps=8), *[tube([(.20 * math.cos(a), .20 * math.sin(a), 1.50), (.33 * math.cos(a), .33 * math.sin(a), 1.82)], .032, o, res=2) for a in [PI / 4 + PI / 2 * i for i in range(4)]]]


def coracao_pedra():
    for p_ in coracao():
        p_.data.materials.clear()
        p_.data.materials.append(V('#9aa0b4', .85, .05, .05))
    e = V('#5a607a', .8, .03, 0)
    return [tube([(.06, -.41, 1.86), (-.10, -.455, 1.52), (.10, -.47, 1.28), (-.08, -.45, .94), (.06, -.40, .62)], .030, e, [1.2, 1, 1, .8, .3], res=1), tube([(.10, -.47, 1.28), (.38, -.42, 1.16), (.50, -.38, .98)], .022, e, [1, .8, .3], res=1), tube([(-.10, -.455, 1.52), (-.40, -.43, 1.44), (-.56, -.38, 1.56)], .022, e, [1, .8, .3], res=1)]


def coracao_partido():
    v, zz = V('#ff4f68', .22, .8, .2), [(0, 1.44), (-.18, 1.18), (.13, .94), (-.12, .64), (.02, .11)]
    def lado(s):
        pts = [(1.06 * 16 * math.sin(a) ** 3 / 17, 1.12 + 1.02 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17) for a in [PI * i / 30 for i in range(2, 30)]]
        borda = [(s * x, z) for x, z in pts]
        meio = list(reversed(zz))
        o = gira([extrude(rounded([zz[0], *borda, *meio[:-1]], .045, 4) if s > 0 else list(reversed(rounded([zz[0], *borda, *meio[:-1]], .045, 4))), .46, v, .15)], (0, s * .16, 0), (0, 0, .1))
        o.location.x += s * .11
        return o
    return [lado(-1), lado(1)]


def prumo():
    return [tube([(0, 0, 3.0), (0, 0, 1.0)], .022, V('#f3e2b8', .7, .1, 0), res=2), puck((0, 0, .98), .16, .16, ouro(), .04), lathe([(0, 0), (.02, .03), (.25, .56), (.25, .70), (.14, .82), (0, .84)], aco('#7a8098'), (0, 0, .12))]


def louros():
    f, e, out = V('#5cbf5a', .45, .3, .15), V('#3f9a4a', .45, .3, .1), []
    for s in (-1, 1):
        ramo = [(s * .86 * math.cos(a), 0, 1.08 + .92 * math.sin(a)) for a in [-PI / 2 + .12 + i * .22 for i in range(12)]]
        out.append(tube(ramo, .035, madeira('#7a8a4a')))
        for i, (x, y, z) in enumerate(ramo[1:]):
            a = -PI / 2 + .12 + (i + 1) * .22
            for k in (-1, 1):
                out.append(shape(lambda d: (d.x * .085, d.y * .035, d.z * .20), f if (i + k) % 2 else e, (x + s * k * .11 * math.cos(a), -.03 * k, z + k * .11 * math.sin(a)), (0, s * (-a + k * .55), 0), detail=3))
    return [*out, ball((-.15, -.06, .17), (.17, .07, .10), V('#ff4f4a', .4, .4, .1), (0, .35, 0)), ball((.15, -.06, .17), (.17, .07, .10), V('#ff4f4a', .4, .4, .1), (0, -.35, 0)), ball((0, -.09, .16), .07, V('#e03a3a', .4, .4, .1))]


def olho():
    b = V(BRANCO, .15, .9, .15)
    return [shape(lambda d: (d.x * 1.16, d.y * .40, d.z * .62 * (1 - abs(d.x) ** 2.4 * .75)), b, (0, 0, 1.0), detail=6), ball((0, -.34, 1.0), (.40, .12, .40), V('#4f9dff', .15, .9, .1)), ball((0, -.43, 1.0), (.22, .06, .22), tinta()), ball((-.10, -.475, 1.12), (.085, .03, .085), V('#ffffff', .3, 0, 0, glow=.9)), *[tube([(x * .9, -.12, 1.0 + .62 * math.sqrt(1 - (x / 1.16) ** 2) * (1 - abs(x / 1.16) ** 2.4 * .75) + .02), (x * 1.22, -.18, 1.90 - .32 * abs(x))], .045, tinta(), [1, .5], res=2) for x in (-.70, -.24, .24, .70)]]


TODAS = dict(firewall=firewall, virus=virus, senha=senha, popup=popup, lousa=lousa, monitor=monitor, tablet=tablet, cartao=cartao, ringlight=ringlight,
             telegrafo=telegrafo, radio=radio, pendrive=pendrive, caixa_som=caixa_som, casa=casa, casa2=casa2, predio=predio, templo=templo, coluna=coluna,
             trono=trono, pulpito=pulpito, violao=violao, sofa=sofa, estante=estante, casab=casab, muralha=muralha, mesa=mesa, cama=cama, escada=escada,
             placa=placa, poco=poco, bau=bau, balanca=balanca, arca_alianca=arca_alianca, arvore2=arvore2, arbusto=arbusto, palmeira=palmeira, cacto=cacto,
             flor=flor, trigo=trigo, feixe=feixe, semente=semente, pedra=pedra, espinheiro=espinheiro, lua=lua, coluna_nuvem=coluna_nuvem, coluna_fogo=coluna_fogo,
             tres_cruzes=tres_cruzes, nuvem_escura=nuvem_escura, luz=luz, planta=planta, sarca=sarca, fruto=fruto, copo=copo, altar=altar, altar_pedra=altar_pedra,
             candelabro=candelabro, tocha=tocha, fogueira=fogueira, berco=berco, arca_obra=arca_obra, panela=panela, pao=pao, cesto=cesto, cesto_vazio=cesto_vazio,
             moedas=moedas, saco=saco, mochila=mochila, corrente=corrente, isca=isca, machado=machado, serrote=serrote, lanca=lanca, pedrinhas=pedrinhas,
             arco=arco, pandeiro=pandeiro, tambor=tambor, flauta=flauta, remo=remo, armadura=armadura, caderno=caderno, caneta=caneta, jornal=jornal,
             cracha=cracha, impressora=impressora, antena=antena, cabo=cabo, mesa_dev=mesa_dev, lapide=lapide, cadeira=cadeira, cadeira_gamer=cadeira_gamer,
             quadro=quadro, abajur=abajur, bandeira=bandeira, vitral=vitral, banca=banca, cerca=cerca, poste=poste, holofote=holofote, tigela=tigela,
             jarro_luz=jarro_luz, cacos=cacos, mesa_farta=mesa_farta, bebe=bebe, cestinho_bebe=cestinho_bebe, lenha=lenha, templo_ruina=templo_ruina,
             piramide=piramide, porta_luz=porta_luz, serpente_bronze=serpente_bronze, idolo=idolo, rocha_agua=rocha_agua, carruagem=carruagem,
             carro_fogo=carro_fogo, mel=mel, cetro=cetro, tijolo=tijolo, sandalias=sandalias, manto=manto, estrelas=estrelas, gota=gota, anel=anel,
             coracao_pedra=coracao_pedra, coracao_partido=coracao_partido, prumo=prumo, louros=louros, olho=olho, flor_verm=flor_verm, flor_azul=flor_azul,
             flor_rosa=flor_rosa, lirio=lirio, cipreste=cipreste, videira=videira, vara_florida=vara_florida, capim=capim, toco=toco)
