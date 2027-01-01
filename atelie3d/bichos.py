"""Bichos 3D do canal. Mesmas regras de `pecas.py`.

Os de quatro patas ficam de lado, com a cabeça à direita e o rosto virado para quem assiste, como os de papel.
"""
from pecas import *  # noqa: F403
from pecas import _squircle
from pecas_mais import FOLHA, _fogo, _sobrancelhas, aco, pao, tinta

# --- bichos ----------------------------------------------------------------
def _corpo4(m, casco, gordo=1.0, perna=.60, comp=.42):
    """Corpo de quatro patas, de lado, com a cabeça à direita; devolve as partes e a altura do meio do corpo."""
    z, g = perna + .40 * gordo, .6 + .4 * gordo
    corpo = melt([ball((x, .06, z + dz), (.46, .40 * gordo, .42 * gordo), m) for x, dz in ((-comp, 0), (0, -.02), (comp, .03))], .045, 8)
    pes = [(x, y) for x in (-comp - .10, comp + .04) for y in (-.17, .27)]
    return [corpo, *[tube([(x, y, z - .12), (x, y, .16)], .125 * g, m, res=2) for x, y in pes], *[puck((x, y, .09), .145 * g, .18, casco, .05) for x, y in pes]], z


def _gado(pelo, escuro, gordo=1.0, chifre=1.0, manchas=False, sino=False, costelas=False, todo=None):
    m, e = todo or V(pelo, .6, .12, .2), todo or V(escuro, .6, .12, .08)
    out, z = _corpo4(m, todo or V('#4a3330', .5, .3, .05), gordo)
    X, Y, Z = .78, -.30, z + .50
    out += [melt([ball((X, Y, Z), (.31, .28, .32), m), tube([(.44, .0, z + .16), (X - .06, Y + .12, Z - .08)], .15 if costelas else .23, m)], .04, 6), ball((X, Y - .25, Z - .17), (.235, .17, .16), V('#ffe08a', .3, .5, .1) if todo else V('#ffb3b8', .5, .3, .2))]
    out += [eye((X + s * .135, Y - .262, Z + .07), .060, yaw=s * .4) for s in (-1, 1)] + [ball((X + s * .085, Y - .405, Z - .13), (.026, .015, .036), V(escuro, .6, .12, .08)) for s in (-1, 1)] + [smile((X, Y - .42, Z - .24), .075, .014, curve=-.35 if costelas else .35, bow=.1)]
    c = todo or V('#f3e2b8', .5, .3, .1)
    out += [tube([(X + s * .17, Y + .04, Z + .25), (X + s * (.17 + .19 * chifre), Y + .02, Z + .25 + .11 * chifre), (X + s * (.17 + .19 * chifre), Y + .02, Z + .25 + .31 * chifre)], .062, c, [1, .8, .25]) for s in (-1, 1)] + [ball((X + s * .40, Y + .08, Z + .12), (.17, .07, .095), m, (0, s * .35, 0)) for s in (-1, 1)]
    out += [tube([(-.84, .08, z + .16), (-1.06, .05, z - .06), (-1.04, .02, z - .46)], .042, m), ball((-1.04, .02, z - .54), (.075, .07, .12), e)]
    if costelas:
        out += [tube([(-.44 + i * .19, -.155, z + .18), (-.44 + i * .19, -.20, z), (-.44 + i * .19, -.15, z - .18)], .020, V('#8f7663', .7, .05, .05)) for i in range(5)]
    if manchas:
        out += [ball((-.42, -.315, z + .12), (.27, .07, .20), e, (.15, 0, 0)), ball((.12, -.325, z - .12), (.20, .05, .15), e), ball((X - .15, Y - .175, Z + .19), (.13, .10, .13), e)]
    return out + ([ball((.62, -.24, z - .10), .085, ouro())] if sino else [])


def vaca():
    return _gado('#fffaf3', '#6b4030', manchas=True, sino=True)


def vaca_magra():
    return _gado('#b9a08c', '#6b4030', .60, costelas=True)


def boi():
    return _gado('#a5622f', '#5b3520', 1.08, 1.35)


def bezerro():
    return _gado('#d99a5c', '#fff3dc', .92, .30, manchas=True)


def bezerro_ouro():
    p = V('#9aa0b4', .8, .06, .05)
    return [box((0, .05, .20), (2.2, 1.10, .40), p, .06), gira(_gado('', '#a5701c', 1.0, 1.0, todo=ouro()), (0, 0, 0), (0, 0, 0))]


def _bode(pelo, mancha):
    m, e, c = V(pelo, .6, .12, .2), V(mancha, .6, .12, .15), V('#8a7a63', .5, .3, .08)
    out, z = _corpo4(m, V('#4a3330', .5, .3, .05), .76, .60, .36)
    X, Y, Z = .74, -.28, z + .58
    out += [melt([ball((X, Y, Z), (.25, .24, .28), m), tube([(.36, .02, z + .08), (X - .06, Y + .12, Z - .12)], .20, m)], .04, 6), ball((X, Y - .20, Z - .14), (.17, .15, .13), V('#fff3dc', .5, .2, .2)), ball((-.30, -.21, z + .08), (.24, .06, .19), e)]
    out += [eye((X + s * .12, Y - .222, Z + .06), .056, yaw=s * .4) for s in (-1, 1)] + [ball((X, Y - .345, Z - .10), (.05, .025, .035), V('#5b3a33', .3, .6, 0)), smile((X, Y - .35, Z - .18), .06, .013, bow=.1)]
    out += [tube([(X + s * .09, Y + .06, Z + .22), (X + s * .15, Y + .14, Z + .48), (X + s * .26, Y + .28, Z + .68)], .062, c, [1, .8, .25]) for s in (-1, 1)] + [ball((X + s * .32, Y + .06, Z + .06), (.15, .06, .075), m, (0, s * .25, 0)) for s in (-1, 1)]
    return [*out, tube([(X, Y - .20, Z - .24), (X, Y - .22, Z - .46)], .065, V('#fff3dc', .6, .1, .2), [1, .2], res=3), tube([(-.72, .08, z + .18), (-.90, .06, z + .34)], .075, m, [1, .5], res=3)]


def bode():
    return _bode('#b9854f', '#fff3dc')


def cabrito():
    return _bode('#fffaf3', '#c98648')


def porco():
    m, e = V('#ffa9b8', .5, .25, .2), V('#d9788a', .5, .25, .1)
    out, z = _corpo4(m, e, 1.02, .30, .36)
    X, Y, Z = .68, -.30, z + .22
    out += [ball((X, Y, Z), (.40, .36, .37), m), puck((X, Y - .36, Z - .06), .16, .14, V('#ff8fa3', .45, .3, .2), .05, (PI / 2, 0, 0)), *[ball((X + s * .058, Y - .435, Z - .06), (.026, .012, .042), e) for s in (-1, 1)], *[eye((X + s * .20, Y - .315, Z + .10), .062, yaw=s * .4) for s in (-1, 1)], smile((X, Y - .36, Z - .25), .08, .014, bow=.1)]
    out += [lathe([(0, .30), (.03, .28), (.15, 0), (0, 0)], m, (X + s * .22, Y + .02, Z + .26), (.25, s * .55, 0)) for s in (-1, 1)]
    return [*out, tube([(-.80 - .10 * math.sin(a * .5) - .05 * i / 12, .05 + .07 * math.cos(a), z + .16 + .09 * math.sin(a)) for i, a in enumerate([i * .8 for i in range(13)])], .032, m)]


def elefante():
    m, e, c = V('#9aa6c4', .6, .12, .15), V('#7f8aab', .6, .1, .08), V('#ffb3c0', .6, .1, .2)
    out, z = _corpo4(m, e, 1.22, .56, .46)
    X, Y, Z = .86, -.34, z + .34
    out += [ball((X, Y, Z), (.43, .38, .43), m), tube([(X, Y - .30, Z - .06), (X + .03, Y - .50, Z - .34), (X + .08, Y - .54, Z - .72), (X + .26, Y - .54, Z - .92), (X + .42, Y - .54, Z - .82)], .15, m, [1.25, 1.05, .85, .72, .6])]
    out += [ball((X + s * .50, Y + .14, Z + .06), (.33, .08, .40), m, (0, 0, s * .25)) for s in (-1, 1)] + [ball((X + s * .50, Y + .065, Z + .05), (.22, .04, .28), c, (0, 0, s * .25)) for s in (-1, 1)]
    out += [eye((X + s * .19, Y - .335, Z + .10), .066, yaw=s * .4) for s in (-1, 1)] + [tube([(X + s * .17, Y - .30, Z - .18), (X + s * .21, Y - .48, Z - .32), (X + s * .20, Y - .58, Z - .26)], .045, V('#fff6e2', .3, .5, .1), [1, .8, .3]) for s in (-1, 1)]
    return [*out, tube([(-1.02, .10, z + .18), (-1.20, .08, z - .10), (-1.18, .06, z - .42)], .042, m), ball((-1.18, .06, z - .48), (.06, .05, .09), e)]


def girafa():
    m, e = V('#ffc95c', .55, .15, .15), V('#a5622f', .6, .1, .08)
    out, z = _corpo4(m, e, .66, .98, .30)
    X, Y, Z = .82, -.16, z + 1.32
    out += [melt([tube([(.34, .05, z), (.58, -.02, z + .44), (.74, -.08, z + .92), (.80, -.12, z + 1.22)], .17, m, [1.35, 1.05, .9, .85]), ball((X, Y, Z), (.23, .22, .23), m), ball((X + .03, Y - .18, Z - .11), (.16, .16, .125), m)], .04, 6), ball((X + .03, Y - .26, Z - .13), (.145, .11, .10), V('#ffe9bd', .5, .2, .2))]
    out += [eye((X + s * .115, Y - .195, Z + .07), .052, yaw=s * .4) for s in (-1, 1)] + [smile((X + .03, Y - .365, Z - .17), .055, .012, bow=.1)] + [ball((X + .03 + s * .045, Y - .365, Z - .09), (.016, .010, .022), e) for s in (-1, 1)]
    out += [o for s in (-1, 1) for o in (tube([(X + s * .09, Y + .04, Z + .18), (X + s * .10, Y + .04, Z + .38)], .032, m, res=2), ball((X + s * .10, Y + .04, Z + .41), .055, e), ball((X + s * .29, Y + .05, Z + .12), (.13, .05, .065), m, (0, s * .35, 0)))]
    manchas = [(-.50, .05), (-.24, -.08), (-.16, .14), (.08, -.02), (.30, .10), (.24, -.14)]
    out += [ball((x, .06 - .255 * math.sqrt(max(.05, 1 - (q / .29) ** 2)), z + q), (.095, .035, .085), e) for x, q in manchas]
    return [*out, *[ball((x, y, z + q), (.065, .035, .075), e) for x, y, q in ((.50, -.215, .36), (.62, -.21, .60), (.68, -.225, .82), (.77, -.24, 1.0))], tube([(-.68, .08, z + .14), (-.84, .06, z - .08), (-.82, .04, z - .36)], .034, m), ball((-.82, .04, z - .42), (.05, .05, .09), e)]


def _cavalo(pelo, crina, focinho, orelha=.20, pano=None):
    m, c, f = V(pelo, .55, .15, .15), V(crina, .6, .1, .08), V(focinho, .55, .2, .2)
    out, z = _corpo4(m, c, .84, .74)
    X, Y, Z = .84, -.20, z + .74
    out += [melt([tube([(.46, .04, z + .08), (.62, -.04, z + .42), (.76, -.12, z + .68)], .23, m, [1.25, 1, .9]), ball((X - .03, Y, Z), (.26, .25, .28), m)], .04, 6), ball((X + .01, Y - .23, Z - .16), (.19, .19, .155), f)]
    out += [eye((X - .03 + s * .125, Y - .225, Z + .07), .058, yaw=s * .4) for s in (-1, 1)] + [ball((X + .01 + s * .07, Y - .405, Z - .12), (.022, .014, .030), V(INK, .3, .4, 0)) for s in (-1, 1)] + [smile((X + .01, Y - .415, Z - .22), .06, .013, bow=.1)]
    out += [tube([(X - .03 + s * .14, Y + .06, Z + .20), (X - .03 + s * .19, Y + .05, Z + .24 + orelha * .5), (X - .03 + s * .20, Y + .05, Z + .26 + orelha)], .05 + orelha * .10, m, [.9, 1, .35]) for s in (-1, 1)]
    out += [melt([ball(q, r, c) for q, r in (((X - .05, Y + .0, Z + .27), .11), ((X - .18, Y + .12, Z + .18), .13), ((X - .30, Y + .18, Z - .04), .13), ((X - .40, Y + .22, Z - .26), .13), ((X - .50, Y + .24, Z - .46), .12))], .035, 5), tube([(-.84, .08, z + .14), (-1.06, .06, z - .06), (-1.06, .04, z - .50)], .105, c, [.7, 1.1, .4])]
    if pano:
        k = lambda d: abs(d.x) < .60 and d.z > -.15  # noqa: E731
        out += [shape(lambda d: (d.x * .56 - .06, d.y * .375 + .06, d.z * .385 + z - .005), V(pano, .6, .1, .1, sheen=.3), detail=6, keep=k), shape(lambda d: (d.x * .57 - .06, d.y * .382 + .06, d.z * .392 + z - .005), ouro(), detail=6, keep=lambda d: abs(d.x) < .60 and -.15 < d.z < -.02)]
    return out


def jumento():
    return _cavalo('#a9a3ad', '#4d4650', '#e8e2e6', .36, '#e2553f')


def cavalo():
    return _cavalo('#a5622f', '#43261a', '#d9a98a')


def cavalo_branco():
    return _cavalo('#fbf9ff', '#e6d3b0', '#ffd6cf')


def camelo():
    m, e, c = V('#dca85f', .6, .12, .15), V('#a5713a', .6, .1, .08), V('#d9363e', .6, .1, .1, sheen=.3)
    out, z = _corpo4(m, e, .84, .80)
    X, Y, Z = .98, -.20, z + .88
    out += [melt([tube([(.46, .05, z - .02), (.78, -.02, z + .06), (.86, -.06, z + .46), (.94, -.14, z + .78)], .19, m, [1.3, 1.05, .9, .9]), ball((X, Y, Z), (.25, .24, .24), m), ball((X + .05, Y - .20, Z - .09), (.19, .19, .145), m)], .04, 6), shape(lambda d: (d.x * .36 - .06, d.y * .30 + .06, d.z * .46 + z + .36), m)]
    out += [eye((X + s * .125, Y - .215, Z + .08), .055, yaw=s * .4) for s in (-1, 1)] + [ball((X + .05 + s * .06, Y - .385, Z - .05), (.020, .014, .028), V(INK, .3, .4, 0)) for s in (-1, 1)] + [smile((X + .05, Y - .395, Z - .15), .07, .013, bow=.1)]
    out += [ball((X + s * .24, Y + .06, Z + .20), (.07, .05, .10), m, (0, s * .5, 0)) for s in (-1, 1)] + [ball((X - .02, Y + .02, Z + .24), (.16, .14, .09), e), tube([(-.84, .08, z + .12), (-1.02, .06, z - .10), (-1.0, .04, z - .42)], .045, m), ball((-1.0, .04, z - .50), (.07, .06, .11), e)]
    k = lambda d: abs(d.x) < .74 and d.z > -.30  # noqa: E731
    return out + [shape(lambda d: (d.x * .43 - .06, d.y * .375 + .06, d.z * .56 + z + .30), c, detail=6, keep=k), shape(lambda d: (d.x * .44 - .06, d.y * .383 + .06, d.z * .57 + z + .30), ouro(), detail=6, keep=lambda d: abs(d.x) < .74 and -.30 < d.z < -.20)]


def _pet(pelo, claro, escuro, orelha='ponta', rabo='gato', nariz='#3a2420', olho_escuro=False, coleira=False, bigode=False, pintas=False):
    m, c, e = V(pelo, .6, .1, .2, sheen=.2), V(claro, .6, .1, .2), V(escuro, .6, .1, .08)
    X, Y, Z = .40, -.26, 1.22
    out = [melt([ball((-.30, .06, .66), (.42, .34, .34), m), ball((.14, .04, .70), (.40, .34, .36), m), ball((.34, -.06, .92), (.28, .26, .26), m)], .04, 8)]
    out += [tube([(x, y, .54), (x, y, .12)], .115, m, res=2) for x in (-.50, .24) for y in (-.14, .24)] + [ball((x, y - .04, .09), (.14, .17, .10), c) for x in (-.50, .24) for y in (-.14, .24)]
    out += [shape(lambda d: tuple(k * s for k, s in zip(_squircle(d, 2.3), (.48, .40, .41))), m, (X, Y, Z), detail=6), melt([ball((X + s * .09, Y - .36, Z - .12), (.14, .11, .11), c) for s in (-1, 1)], .025, 5), ball((X, Y - .465, Z - .04), (.065, .04, .048), V(nariz, .2, .8, 0)), smile((X, Y - .47, Z - .17), .07, .014, bow=.1)]
    out += [eye((X + s * .19, Y - .365, Z + .06), .075, yaw=s * .35) for s in (-1, 1)]
    rosa = V('#ffb3b8', .6, .1, .2)
    for s in (-1, 1):
        if orelha == 'ponta':
            out += [lathe([(0, .34), (.03, .32), (.17, 0), (0, 0)], m, (X + s * .27, Y + .04, Z + .28), (0, s * .30, 0)), lathe([(0, .24), (.02, .22), (.10, 0), (0, 0)], rosa, (X + s * .27, Y - .055, Z + .29), (.06, s * .30, 0))]
        elif orelha == 'caida':
            out.append(ball((X + s * .47, Y - .02, Z + .10), (.13, .15, .28), e, (0, -s * .30, 0)))
        elif orelha == 'redonda':
            out += [ball((X + s * .34, Y + .06, Z + .36), (.17, .11, .17), m), ball((X + s * .34, Y - .035, Z + .36), (.10, .04, .10), c)]
        else:
            out += [ball((X + s * .19, Y + .06, Z + .74), (.125, .08, .42), m, (0, s * .16, 0)), ball((X + s * .19, Y - .005, Z + .74), (.07, .035, .32), rosa, (0, s * .16, 0))]
        if bigode:
            out += [tube([(X + s * .22, Y - .40, Z - .09 + d), (X + s * .48, Y - .36, Z - .09 + d * 2.2)], .010, V(BRANCO, .5, .1, 0), res=2) for d in (-.03, .03)]
    if olho_escuro:
        out += [ball((X - .19, Y - .30, Z + .10), (.16, .10, .17), e), eye((X - .19, Y - .385, Z + .06), .075, yaw=-.35)]
    if coleira:
        out += [ring((.36, -.10, .92), .27, .045, V('#ff4f4a', .4, .4, .05), (.45, 0, 0)), puck((.38, -.38, .80), .075, .03, ouro(), .012, (PI / 2, 0, 0))]
    if pintas:
        for x in (-.56, -.36, -.16, .04, .22):
            for z in (.54, .72, .88):
                x1, q = x + (.08 if z == .72 else 0), 1 - ((x + .08) / .64) ** 2 - ((z - .68) / .35) ** 2
                out += [ball((x1, .05 - .335 * math.sqrt(q), z), (.050, .022, .044), e)] if q > .12 else []
        out += [ball((X + x, Y - .355 + .10 * abs(x), Z + z), (.040, .020, .034), e) for x, z in ((-.10, .28), (.10, .28), (0, .33), (-.30, .22), (.30, .22))]
    rabos = {'gato': lambda: [tube([(-.64, .10, .76), (-.94, .08, .96), (-.90, .06, 1.30), (-.70, .06, 1.46)], .075, m), ball((-.68, .06, 1.48), .095, c)],
             'cao': lambda: [tube([(-.66, .10, .80), (-.88, .08, 1.0), (-.92, .06, 1.26)], .085, m, [1, .9, .5])],
             'peludo': lambda: [tube([(-.60, .10, .74), (-.90, .08, .82), (-1.08, .06, 1.10), (-1.02, .05, 1.38)], .19, m, [.5, 1.15, 1.2, .8]), ball((-1.0, .05, 1.44), (.155, .15, .20), c, (0, .15, 0))],
             'tufo': lambda: [tube([(-.64, .10, .76), (-.94, .08, .88), (-1.0, .06, 1.20)], .052, m), ball((-1.0, .06, 1.30), (.11, .10, .15), e)],
             'pompom': lambda: [ball((-.76, .10, .74), .18, c)], 'curto': lambda: [ball((-.72, .10, .80), .12, m)]}
    return out + rabos[rabo]()


def gato():
    return _pet('#f5a94e', '#fff6e2', '#d9822e', nariz='#ff8fa3', bigode=True)


def cachorro():
    return _pet('#e0b07c', '#fff6e2', '#8a5230', 'caida', 'cao', olho_escuro=True, coleira=True)


def leoa():
    return _pet('#f0b45c', '#fff0cf', '#8a5230', 'redonda', 'tufo')


def leopardo():
    return _pet('#f5bd5a', '#fff3d6', '#5b3a22', 'redonda', 'tufo', pintas=True)


def urso():
    return _pet('#8f5f3c', '#e0bd92', '#5b3a22', 'redonda', 'curto')


def lobo():
    return _pet('#8790a8', '#eef1f8', '#5a6178', 'ponta', 'peludo')


def raposa():
    return _pet('#f07f3a', '#fff6e8', '#5b3520', 'ponta', 'peludo')


def coelho():
    return _pet('#efe3da', '#ffffff', '#b9a08c', 'longa', 'pompom', nariz='#ff8fa3')


def macaco():
    m, c = V('#7f5233', .6, .1, .15), V('#f0c896', .6, .15, .2)
    out = [ball((0, 0, .72), (.42, .34, .50), m), ball((0, -.21, .70), (.27, .16, .34), c), ball((0, -.04, 1.52), (.47, .39, .43), m), melt([ball((s * .15, -.28, 1.60), (.20, .15, .20), c) for s in (-1, 1)] + [ball((0, -.32, 1.37), (.27, .15, .17), c)], .03, 6)]
    for s in (-1, 1):
        out += [eye((s * .15, -.425, 1.60), .072, yaw=s * .2), ball((s * .49, .0, 1.54), (.16, .08, .18), m), ball((s * .49, -.06, 1.54), (.10, .04, .12), c), tube([(s * .34, 0, .98), (s * .74, -.04, 1.10), (s * .80, -.04, 1.58)], .105, m), ball((s * .80, -.04, 1.72), .125, c), tube([(s * .20, -.02, .40), (s * .32, -.10, .14)], .14, m, res=2), ball((s * .34, -.20, .10), (.17, .24, .10), c)]
    return [*out, *[ball((s * .035, -.475, 1.44), (.016, .010, .022), V(INK, .3, .4, 0)) for s in (-1, 1)], smile((0, -.475, 1.35), .11, .018, bow=.1), tube([(-.30, .2, .42), (-.86, .2, .36), (-1.06, .18, .72), (-.84, .16, .92)], .06, m)]


def serpente():
    m, b, ink = V('#4cb653', .35, .6, .15), V('#e3ef74', .45, .3, .1), V(INK, .3, .4, 0)
    P = [(-1.20, .04, .14), (-.88, -.06, .30), (-.52, .0, .18), (-.14, -.08, .32), (.24, -.02, .20), (.62, -.08, .34), (.66, -.04, .78), (.46, -.08, 1.20)]
    R = [.30, .70, .95, 1.05, 1.10, 1.08, .98, .86]
    X, Y, Z = .42, -.20, 1.50
    out = [tube(P, .20, m, R), tube([(x, y - .165 * r, z + .07 * (i < 6)) for i, ((x, y, z), r) in enumerate(zip(P, R))], .052, b, [.3, 1, 1, 1, 1, 1, .9, .7]), shape(lambda d: tuple(k * s for k, s in zip(_squircle(d, 2.4), (.44, .36, .31))), m, (X, Y, Z), detail=6)]
    out += [eye((X + s * .18, Y - .325, Z + .07), .078, yaw=s * .35) for s in (-1, 1)] + _sobrancelhas(X, Y - .345, Z + .20, .19) + [smile((X, Y - .365, Z - .11), .16, .020, bow=.10)]
    r = V('#ff4f4a', .3, .5, .05)
    return out + [tube([(X, Y - .36, Z - .15), (X + .02, Y - .50, Z - .28)], .024, r, res=2), *[tube([(X + .02, Y - .50, Z - .28), (X + .02 + s * .06, Y - .56, Z - .38)], .018, r, [1, .4], res=2) for s in (-1, 1)]]


def _ave(cor, asa, bico, tam=.20):
    b, a, k = V(cor, .5, .25, .15), V(asa, .5, .25, .12), V(bico, .4, .4, .1)
    corpo = melt([ball((0, 0, 1.0), (.62, .40, .44), b, (0, .25, 0)), ball((.52, -.02, 1.38), (.30, .28, .29), b), tube([(-.40, 0, .92), (-.86, 0, .80), (-1.16, 0, .78)], .20, b, [1.1, .85, .5])], .035, 10)
    asas = [melt([tube([(0, s * .26, 1.12), (-.22, s * .62, 1.62), (-.46, s * .78, 2.02)], .20, a, [1, .9, .4]), tube([(-.18, s * .26, 1.10), (-.48, s * .58, 1.48), (-.82, s * .74, 1.76)], .18, a, [1, .9, .4]), tube([(-.32, s * .22, 1.02), (-.68, s * .48, 1.24), (-1.02, s * .60, 1.42)], .15, a, [1, .9, .4])], .035, 6) for s in (-1, 1)]
    return [corpo, *asas, lathe([(0, 0), (.02, .02), (.42 * tam, tam), (0, tam)], k, (.80 + tam, -.02, 1.33), (0, -PI / 2 - .2, 0)), ball((.64, -.245, 1.45), (.085, .04, .095), V(BRANCO, .3, .5, 0)), ball((.655, -.280, 1.45), (.048, .02, .058), V(INK, .15, 1, 0)), ball((.67, -.298, 1.475), .014, V('#ffffff', .3, 0, 0, glow=.9))]


def corvo():
    return _ave('#3a3748', '#2a2836', '#8a90a6', .30)


def passaro():
    return _ave('#4f9dff', '#2f78d6', '#ffa53d')


def aguia():
    o = _ave('#7a4a2c', '#5b3520', '#ffc233', .34)
    return [*o, shape(lambda d: (d.x * .315, d.y * .295, d.z * .305), V(BRANCO, .5, .2, .25), (.52, -.02, 1.38), detail=6, keep=lambda d: d.x * .25 + d.z > -.35)]


def _galinaceo(pelo, asa, rabo):
    m, v, o = V(pelo, .55, .15, .2), V('#ff4f4a', .4, .4, .1), V('#ffc233', .4, .4, .05)
    out = [melt([ball((-.08, 0, .96), (.56, .42, .46), m), tube([(.20, 0, 1.06), (.44, -.02, 1.42), (.50, -.04, 1.66)], .26, m, [1.2, .9, .85]), ball((.52, -.05, 1.78), (.25, .23, .24), m)], .04, 8), *[ball((.40 + i * .11, -.04, 2.06 + .05 * (i == 1)), (.085, .05, .12), v) for i in range(3)], lathe([(0, 0), (.02, .02), (.10, .26), (0, .26)], o, (.98, -.05, 1.74), (0, -PI / 2 - .15, 0)), *[ball((.74, -.05 + s * .05, 1.56), (.06, .045, .11), v) for s in (-1, 1)]]
    out += [eye((.62, -.245, 1.84), .055, yaw=.35), ball((-.12, -.38, .98), (.34, .10, .24), V(asa, .55, .15, .1), (0, .3, 0))]
    for i, (c, a) in enumerate(rabo):
        q = .55 if pelo == '#fffaf3' else 1
        out.append(tube([(-.46, (i - 1.5) * .07, 1.06), (-.46 - .46 * q * math.cos(a), (i - 1.5) * .10, 1.10 + .62 * q * math.sin(a)), (-.46 - (.86 * math.cos(a) + .16) * q, (i - 1.5) * .12, 1.10 + .80 * q * math.sin(a))], .12, V(c, .45, .3, .1), [.8, 1.1, .35]))
    return out + [tube([(x, y, .60), (x, y, .08)], .045, o, res=2) for x, y in ((-.16, -.14), (.08, .16))] + [tube([(x, y, .05), (x + .20, y + d, .04)], .036, o, [1, .5], res=2) for x, y in ((-.16, -.14), (.08, .16)) for d in (-.12, 0, .12)]


def galo():
    return _galinaceo('#f09a3e', '#d9702e', (('#1f7a5a', 1.15), ('#2f9f6a', .85), ('#ff5d4f', .55), ('#1f7a5a', 1.40)))


def galinha():
    return _galinaceo('#fffaf3', '#f0dcc0', (('#fffaf3', 1.15), ('#f0dcc0', .85), ('#fffaf3', .55), ('#f0dcc0', 1.40)))


def pintinho():
    m, o = V('#ffd84d', .55, .15, .25), V('#ff9a3d', .4, .4, .1)
    out = [ball((0, 0, .84), (.62, .54, .58), m), ball((.14, -.06, 1.34), (.44, .40, .40), m), lathe([(0, 0), (.02, .02), (.09, .20), (0, .20)], o, (.34, -.62, 1.28), (-PI / 2 - .1, 0, .35)), ball((-.38, -.38, .88), (.26, .10, .20), V('#f5bd33', .55, .15, .15), (0, .3, 0))]
    out += [eye((.14 + s * .18 + .05, -.43, 1.42), .062, yaw=s * .35 + .1) for s in (-1, 1)] + [tube([(x, -.05, .36), (x, -.08, .07)], .042, o, res=2) for x in (-.18, .18)] + [tube([(x, -.08, .05), (x + d, -.26, .04)], .034, o, [1, .6], res=2) for x in (-.18, .18) for d in (-.10, .02, .14)]
    return [*out, *[tube([(.12 + d * .5, -.02, 1.70), (.12 + d, .0, 1.86)], .035, m, [1, .3], res=2) for d in (-.10, .02, .14)]]


def ninho():
    rnd, e, out = random.Random(4), V('#9a6a3e', .7, .08, .05), []
    out.append(lathe([(0, .04), (.70, .06), (1.06, .34), (1.14, .58), (1.0, .60), (.80, .36), (0, .30)], V('#7a5230', .75, .05, .05)))
    for i in range(70):
        a, z = rnd.uniform(0, 2 * PI), rnd.uniform(.10, .60)
        r, d = .78 + .62 * z, rnd.uniform(.20, .42)
        out.append(tube([(r * math.cos(a - d), r * math.sin(a - d), z + rnd.uniform(-.06, .06)), ((r + .06) * math.cos(a), (r + .06) * math.sin(a), z), (r * math.cos(a + d), r * math.sin(a + d), z + rnd.uniform(-.06, .08))], .028, e if i % 3 else V('#c98f56', .7, .08, .05), res=3))
    for x in (-.56, .04, .62):
        o = gira(pintinho(), (0, 0, 0), (0, 0, 0), .52)
        o.location = (x, -.06 + .10 * abs(x), .12)
        out.append(o)
    return out


def corvo_pao():
    o = gira(pao(), (0, .25, 0), (0, 0, 0), .26)
    o.location = (1.16, -.06, 1.10)
    return [*corvo(), o]


def cavalo_fogo():
    return [*_cavalo('#ff8a3d', '#ffd34d', '#ffe6b0'), *_fogo(.42, .12, 1.56, .34), *_fogo(.64, .02, 1.94, .28), *_fogo(-1.06, .05, .90, .36), *_fogo(-.50, .16, 1.34, .28), *_fogo(-.10, .18, 1.36, .32)]


def carneiro():
    c = V('#d9b36a', .5, .25, .1)
    return [*ovelha(), *[tube([(s * .16, -.70, 1.62), (s * .44, -.72, 1.72), (s * .64, -.76, 1.50), (s * .60, -.82, 1.22), (s * .42, -.88, 1.20), (s * .42, -.90, 1.36)], .095, c, [1, 1.1, 1, .85, .6, .3]) for s in (-1, 1)]]


def ra():
    m, c, e = V('#5fc95a', .35, .55, .2), V('#d6f2a0', .4, .4, .2), V('#3fa04a', .4, .5, .15)
    out = [melt([ball((0, .10, .50), (.66, .50, .48), m), ball((0, -.06, .96), (.58, .46, .36), m), *[ball((s * .31, -.10, 1.28), .23, m) for s in (-1, 1)]], .04, 8), ball((0, -.34, .48), (.42, .20, .34), c)]
    for s in (-1, 1):
        out += [eye((s * .31, -.315, 1.31), .115, yaw=s * .12), melt([ball((s * .68, .08, .32), (.34, .36, .30), e), ball((s * .90, -.14, .12), (.34, .22, .11), e)], .035, 6), tube([(s * .36, -.30, .52), (s * .38, -.50, .12)], .095, m, res=2), *[ball((s * .38 + d, -.60, .07), (.065, .11, .055), m) for d in (-.10, 0, .10)]]
    return [*out, smile((0, -.515, .92), .34, .024, bow=.14)]


def gafanhoto():
    m, e = V('#8fd14f', .4, .5, .2), V('#5aa82c', .4, .5, .12)
    out = [tube([(-1.16, .02, .62), (-.60, 0, .74), (0, -.02, .78), (.42, -.04, .80)], .22, m, [.35, .85, 1.05, .95]), ball((.72, -.08, .96), (.32, .29, .30), m), ball((-.34, -.16, .90), (.66, .09, .15), e, (0, -.10, 0))]
    out += [eye((.72 + s * .15 + .03, -.335, 1.02), .068, yaw=s * .35) for s in (-1, 1)] + [smile((.75, -.365, .86), .08, .015, bow=.1)] + [tube([(.72 + s * .10, -.10, 1.22), (.84 + s * .14, -.12, 1.52), (1.14 + s * .12, -.12, 1.70)], .026, e, [1, .9, .5]) for s in (-1, 1)]
    for y in (-.22, .24):
        out += [tube([(-.06, y, .74), (-.48, y * 1.4, 1.34), (-.52, y * 1.4, 1.34), (-.82, y * 1.5, .05)], .075, e, [1.3, 1, .9, .6], res=5)] + [tube([(x, y, .64), (x + .10, y * 1.5, .40), (x + .06, y * 1.7, .05)], .042, e, res=4) for x in (.10, .38)]
    return out


def formiga():
    m, e = V('#a8452f', .35, .6, .12), V('#6b2a1e', .35, .6, .08)
    out = [ball((-.76, .04, .74), (.46, .36, .36), m), ball((-.10, .02, .62), (.26, .22, .22), m), ball((.54, -.08, .84), (.38, .34, .34), m), tube([(-.40, .04, .68), (.24, -.02, .70)], .10, m, res=2)]
    out += [eye((.54 + s * .17 + .03, -.385, .92), .076, yaw=s * .35) for s in (-1, 1)] + [smile((.57, -.425, .74), .09, .016, bow=.1)] + [tube([(.54 + s * .12, -.10, 1.14), (.66 + s * .18, -.12, 1.42), (.92 + s * .18, -.12, 1.52)], .030, e, [1, .9, .7]) for s in (-1, 1)]
    return out + [tube([(x, y * .5, .60), (x + d, y, .58), (x + d * 1.6, y * 1.35, .04)], .042, e, res=4) for x, d in ((-.26, -.22), (-.08, .02), (.10, .24)) for y in (-.34, .36)]


def abelha():
    m, e, w = V('#ffc93d', .45, .4, .2), V('#3a2a26', .45, .4, .08), V('#eaf6ff', .15, .8, .3)
    f = lambda k: lambda d: (d.x * .64 * k, d.y * .45 * k, d.z * .45 * k)  # noqa: E731
    out = [shape(f(1), m, (-.14, 0, 1.0), detail=6), *[shape(f(1.02), e, (-.14, 0, 1.0), detail=6, keep=lambda d, a=a: abs(d.x - a) < .14) for a in (-.58, -.08)], ball((.56, -.08, 1.10), (.37, .34, .35), m), lathe([(0, .30), (.02, .28), (.10, 0), (0, 0)], e, (-.72, 0, 1.0), (0, -PI / 2, 0))]
    out += [ball((-.12 + s * .16, .10 + .10 * s, 1.68), (.20, .05, .38), w, (0, s * .35 - .15, 0)) for s in (-1, 1)] + [eye((.56 + s * .16 + .03, -.385, 1.16), .074, yaw=s * .35) for s in (-1, 1)] + [smile((.59, -.425, .99), .10, .016, bow=.1), *[cheek((.58 + s * .24, -.35, 1.00), .065, yaw=s * .5) for s in (-1, 1)]]
    return out + [o for s in (-1, 1) for o in (tube([(.58 + s * .12, -.10, 1.42), (.66 + s * .18, -.12, 1.62)], .026, e, res=2), ball((.67 + s * .19, -.12, 1.66), .05, e))]


def lagarta():
    a, b, e = V('#8ed65a', .4, .45, .2), V('#5fb544', .4, .45, .15), V('#3f8a34', .4, .4, .08)
    out = [ball((-1.02 + i * .40, .02, .42 + .10 * (i % 2)), (.33, .33, .34), b if i % 2 else a) for i in range(5)] + [ball((.98, -.10, .74), (.44, .40, .41), a)]
    out += [ball((-1.02 + i * .40, y, .08 + .03 * (i % 2)), (.07, .08, .10), e) for i in range(5) for y in (-.20, .22)] + [eye((.98 + s * .18 + .03, -.465, .82), .082, yaw=s * .35) for s in (-1, 1)] + [smile((1.01, -.505, .62), .11, .017, bow=.1), *[cheek((1.0 + s * .29, -.42, .62), .07, yaw=s * .5) for s in (-1, 1)]]
    return out + [o for s in (-1, 1) for o in (tube([(.98 + s * .14, -.10, 1.10), (1.02 + s * .22, -.12, 1.36)], .030, e, res=2), ball((1.03 + s * .23, -.12, 1.40), .055, e))]


def dragao():
    m, e, c, o = V('#e0463c', .45, .35, .15), V('#a82a3a', .5, .3, .1), V('#ffd27a', .5, .25, .15), V('#fff3dc', .4, .4, .1)
    out = [melt([ball((0, .04, .72), (.48, .42, .62), m), ball((0, -.04, 1.52), (.42, .38, .36), m), ball((0, -.34, 1.38), (.30, .24, .19), m), ball((0, 0, 1.18), (.28, .26, .30), m)], .04, 8), ball((0, -.25, .66), (.34, .22, .46), c), *[tube([(-.26 + .03 * abs(i - 1), -.455 + .02 * abs(i - 1), .46 + i * .20), (0, -.485 + .02 * abs(i - 1), .44 + i * .20), (.26 - .03 * abs(i - 1), -.455 + .02 * abs(i - 1), .46 + i * .20)], .014, V('#d99a3d', .5, .2, .1)) for i in range(3)]]
    asa = [(0, 0), (.30, .58), (1.0, .82), (.86, .44), (1.06, .16), (.70, .14), (.56, -.14), (.32, .0)]
    for s in (-1, 1):
        out += [extrude([(s * x, z) for x, z in (asa if s > 0 else asa[::-1])], .09, e, .035, (s * .30, .26, .98), (0, 0, s * .15)), eye((s * .17, -.36, 1.62), .072, yaw=s * .3), ball((s * .09, -.575, 1.42), (.030, .016, .024), e), tube([(s * .18, -.02, 1.80), (s * .28, .04, 2.02), (s * .24, .06, 2.16)], .065, o, [1, .8, .25]), lathe([(0, .10), (.01, .09), (.035, 0), (0, 0)], o, (s * .14, -.53, 1.27), (PI, 0, 0)), ball((s * .28, -.24, .12), (.20, .28, .13), m), tube([(s * .36, -.14, .96), (s * .50, -.34, .80)], .09, m, res=3)]
    return [*out, *_sobrancelhas(0, -.385, 1.76, .19), tube([(.24, .34, .34), (.72, .32, .20), (1.04, .28, .40), (1.06, .26, .72)], .14, m, [1.2, 1, .7, .45]), lathe([(0, .30), (.02, .28), (.15, 0), (0, 0)], e, (1.06, .26, .72), (0, 0, 0))]


def borboleta():
    l, c, a, out = V('#ff8a3d', .4, .4, .15), V('#fff6e2', .5, .2, .2), V('#ffd34d', .4, .4, .15), []
    for s in (-1, 1):
        out += [shape(lambda d, s=s: (d.x * .54, d.y * .06, d.z * .46), l, (s * .56, 0, 1.46), (0, -s * .45, s * .22), detail=5), shape(lambda d: (d.x * .40, d.y * .055, d.z * .36), a, (s * .46, 0, .74), (0, s * .45, s * .22), detail=5), ball((s * .62, -.07, 1.50), (.20, .04, .18), c), ball((s * .48, -.065, .72), (.13, .035, .12), l)]
        out.append(tube([(s * .04, -.06, 1.72), (s * .16, -.10, 2.0), (s * .30, -.10, 2.10)], .022, tinta()))
    return [*out, tube([(0, -.05, .56), (0, -.06, 1.20), (0, -.06, 1.62)], .10, V('#4a3330', .5, .3, .05), [.5, 1, 1.1]), ball((0, -.08, 1.74), .135, V('#4a3330', .5, .3, .05)), *[ball((s * .30, -.10, 2.11), .045, tinta()) for s in (-1, 1)], *[eye((s * .06, -.205, 1.76), .032, yaw=s * .2) for s in (-1, 1)]]


TODAS = dict(vaca=vaca, vaca_magra=vaca_magra, boi=boi, bezerro=bezerro, bezerro_ouro=bezerro_ouro, bode=bode, cabrito=cabrito, porco=porco, elefante=elefante,
             girafa=girafa, jumento=jumento, cavalo=cavalo, cavalo_branco=cavalo_branco, camelo=camelo, cavalo_fogo=cavalo_fogo, gato=gato, cachorro=cachorro,
             leoa=leoa, leopardo=leopardo, urso=urso, lobo=lobo, raposa=raposa, coelho=coelho, macaco=macaco, carneiro=carneiro, serpente=serpente, corvo=corvo,
             corvo_pao=corvo_pao, passaro=passaro, aguia=aguia, galo=galo, galinha=galinha, pintinho=pintinho, ninho=ninho, ra=ra, gafanhoto=gafanhoto,
             formiga=formiga, abelha=abelha, lagarta=lagarta, dragao=dragao, borboleta=borboleta)
