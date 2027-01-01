"""Mascotes 3D: as coisas do canal com rosto, braços e pernas (os mesmos 41 do visual Papel).

Cada função monta o corpo em pé, de frente para -Y, e devolve as partes e as medidas:
    rosto  (x, z, tamanho)   onde ficam os olhos
    ombro  (x, z)            de onde saem os braços (x é a distância do meio)
    perna  (x, z)            de onde saem as pernas
    sapato, membro           cores; `topo` é a altura total
"""
import random

from kit import *  # noqa: F403
from mathutils.bvhtree import BVHTree

PI = math.pi
TINTA, BRANCO, CREME, OURO, CORAL, ROXO, LILAS, AZUL, VERDE = '#1d2036', '#fbf9ff', '#fff3dc', '#ffc233', '#ff6a55', '#7c5cff', '#dcd4ff', '#3b82f6', '#35c07d'
VIDRO, MEMBRO, LUVA, METAL = '#c9ecff', '#3a2f55', '#ffffff', '#b9bfd6'
POSES, CARAS = ('parado', 'gesto', 'festa', 'ora'), ('normal', 'pisca', 'fala', 'triste')


def V(cor, rough=.35, coat=.5, sss=.12, **k):
    return mat(cor, rough, coat, sss, **k)


def tela(cor=VIDRO):
    return V(cor, .3, .5, 0, glow=.28)


def metal(cor=METAL):
    return V(cor, .28, .6, 0, metal=.35)


def estica(partes, esc=1.0, sobe=0.0):
    """Aplica escala (em torno do chão) e altura numa peça já pronta."""
    o = join([p for p in partes if p])
    o.data.transform(Matrix.Translation((0, 0, sobe)) @ Matrix.Scale(esc, 4))
    return o


def coracaozinho(x, y, z, e, m):
    return [melt([ball((x + s * .30 * e, y, z + .16 * e), (.36 * e, .14 * e, .34 * e), m, (0, s * .5, 0)) for s in (-1, 1)] + [tube([(x + s * .30 * e, y, z + .10 * e), (x, y, z - .46 * e)], .20 * e, m, [1.3, .35]) for s in (-1, 1)], .022 * max(.6, e * 2), 3)]


def cruz(x, y, z, h, e, m):
    return [box((x, y, z), (e, e * .7, h), m, e * .3), box((x, y - .001, z + h * .20), (h * .64, e * .66, e), m, e * .3)]


# --- tecnologia -----------------------------------------------------------------------

def celular():
    p = [box((0, 0, 1.26), (1.02, .24, 1.62), V('#232a4d', .25, .7, 0), .11, seg=8), box((0, -.118, 1.27), (.88, .03, 1.42), tela(), .014, seg=3), box((0, -.138, 1.90), (.26, .03, .06), V(TINTA), .014)]
    p += [box((-.285 + i * .19, -.138, .70), (.135, .03, .135), V(c, .35, .4, 0, glow=.2), .014) for i, c in enumerate((CORAL, OURO, VERDE, '#8f7bff'))]
    return p, dict(rosto=(0, 1.40, 1.12), ombro=(.50, 1.16), perna=(.25, .48), sapato=AZUL, topo=2.07)


def notebook():
    p = [box((0, .10, 1.20), (1.60, .12, 1.10), V('#aeb4d4', .3, .6, 0), .055, seg=6), box((0, .035, 1.21), (1.42, .03, .92), tela(), .014, seg=3), box((0, -.30, .60), (1.66, .84, .12), V('#c6cae2', .35, .5, 0), .05)]
    for j in range(3):
        p += [box((-.62 + i * .155, -.22 - j * .15, .665), (.12, .11, .04), V('#8d93b8', .4, .4, 0), .018) for i in range(9)]
    return p, dict(rosto=(0, 1.26, 1.05), ombro=(.78, 1.02), perna=(.30, .54), sapato='#ff9d42', topo=1.76)


def robo():
    a, c = V('#8fb0dc', .3, .6, .08), V('#b5cdec', .3, .6, .08)
    p = [box((0, 0, 1.70), (1.14, .84, .86), c, .24, seg=9), box((0, -.40, 1.70), (.90, .10, .62), tela('#e6f7ff'), .048, seg=6), box((0, 0, .90), (.90, .66, .74), a, .16, seg=8), puck((0, 0, 1.27), .17, .14, metal(), .04)]
    p += [puck((s * .60, 0, 1.70), .15, .12, V(ROXO, .3, .6, 0), .05, (0, PI / 2, 0)) for s in (-1, 1)] + [tube([(0, 0, 2.1), (0, 0, 2.32)], .035, metal()), ball((0, 0, 2.38), .09, V(CORAL, .3, .5, 0, glow=.4))]
    p += [box((0, -.33, .95), (.42, .06, .34), V(BRANCO, .35, .4, 0), .028), *coracaozinho(0, -.37, .95, .24, V('#ff4f68', .3, .7, 0))]
    return p, dict(rosto=(0, 1.72, 1.0), ombro=(.45, 1.10), perna=(.22, .56), sapato='#54658c', membro='#6b7fa8', topo=2.47)


def nuvem():
    m = V('#f3f5ff', .5, .2, .3)
    return [melt([ball((x, 0, z), (r, r * .82, r), m) for x, z, r in ((0, 1.05, .60), (-.56, .92, .40), (.58, .92, .42), (.28, 1.38, .42), (-.24, 1.34, .40), (.0, .86, .44))], .04, 10)], dict(rosto=(0, 1.08, 1.1), ombro=(.86, .88), perna=(.28, .58), sapato=AZUL, topo=1.82)


def bateria():
    p = [box((0, 0, 1.20), (.94, .56, 1.42), V('#eceaf8', .3, .6, .05), .20, seg=9), puck((0, 0, 1.97), .22, .18, metal(), .05), box((0, -.27, 1.20), (.74, .06, 1.20), V('#cfd6ea', .3, .5, 0), .028), box((0, -.295, 1.02), (.68, .05, .78), V('#6fd98a', .3, .5, 0, glow=.3), .024)]
    return p, dict(rosto=(0, 1.14, 1.0), ombro=(.46, 1.10), perna=(.22, .52), sapato='#2b8a57', topo=2.06)


def cadeado():
    p = [tube([(-.38, 0, 1.3), (-.38, 0, 1.70), (-.25, 0, 1.96), (0, 0, 2.05), (.25, 0, 1.96), (.38, 0, 1.70), (.38, 0, 1.3)], .105, metal('#cfd3e6')), box((0, 0, .98), (1.28, .62, 1.0), V(OURO, .28, .6, .05), .20, seg=9)]
    p += [ball((sx * .52, -.31, .98 + sz * .38), .035, V('#c98a1b', .3, .5, 0), detail=2) for sx in (-1, 1) for sz in (-1, 1)]
    return p, dict(rosto=(0, 1.02, 1.12), ombro=(.62, .96), perna=(.27, .52), sapato='#b0344a', topo=2.16)


def bug():
    v, e = V('#7fcf52', .35, .5, .12), V('#3f8a35', .4, .4, .05)
    p = [ball((0, 0, 1.12), (.70, .60, .68), v, detail=5), ball((0, -.17, 1.10), (.48, .46, .46), V('#a9e07f', .4, .4, .1), detail=5)]
    p += [ball((math.sin(a) * .57, -.16 + .10 * abs(math.cos(a)), 1.12 + math.cos(a) * .55), (.14, .12, .14), e, detail=3) for a in (.55, 1.55, 2.5, -.55, -1.55, -2.5)]
    p += [tube([(s * .18, 0, 1.72), (s * .28, 0, 1.94), (s * .42, -.02, 2.06)], .032, e) for s in (-1, 1)] + [ball((s * .44, -.02, 2.08), .075, V(CORAL, .3, .6, 0)) for s in (-1, 1)]
    p += [tube([(s * .60, .05, z), (s * .86, .05, z + .06), (s * .96, .02, z - .12)], .035, e) for s in (-1, 1) for z in (1.34, 1.14)]
    return p, dict(rosto=(0, 1.13, 1.05), ombro=(.62, .92), perna=(.25, .52), sapato='#2f5f2a', membro='#2f5f2a', topo=2.16)


def roteador():
    p = [box((0, 0, .86), (1.62, .66, .58), V(BRANCO, .3, .6, .1), .17, seg=9)] + [tube([(s * .62, .12, 1.0), (s * .66, .12, 1.72)], .055, V('#4a5072', .35, .5, 0)) for s in (-1, 1)]
    p += [ball((s * .60, -.325, .98), .032, V(VERDE, .3, .4, 0, glow=1.2), detail=2) for s in (-1, 1)] + [ball((s * .50, -.325, .98), .026, V('#c9cfe2'), detail=2) for s in (-1, 1)]
    p += [tube([(math.sin(a) * r, .1, 1.24 + math.cos(a) * r) for a in (-.75, -.38, 0, .38, .75)], .045, V('#58d6c9', .35, .4, 0, glow=.5)) for r in (.22, .42, .62)]
    return p, dict(rosto=(0, .87, .88), ombro=(.78, .84), perna=(.32, .60), sapato='#1fa59a', topo=1.94)


def chip():
    p = [box((0, 0, 1.14), (1.22, .30, 1.22), V('#2f9e6d', .35, .5, .05), .10, seg=6), box((0, -.15, 1.14), (.88, .06, .88), V('#e3f7ea', .35, .5, .05), .028)]
    o = V(OURO, .28, .6, .05)
    for i in range(4):
        t = -.42 + i * .28
        p += [box((t, 0, 1.14 + s * .66), (.12, .12, .20), o, .03) for s in (-1, 1)] + [box((s * .66, 0, 1.14 + t), (.20, .12, .12), o, .03) for s in (-1, 1)]
    return p, dict(rosto=(0, 1.15, 1.05), ombro=(.64, .98), perna=(.24, .50), sapato='#ffb02e', topo=1.90)


def servidor():
    c, e = V('#4f5a80', .3, .6, 0), V('#2b3252', .3, .6, 0)
    p = [box((0, 0, 1.30), (1.08, .66, 1.68), c, .10, seg=6)]
    for z in (1.90, .72):
        p += [box((0, -.325, z), (.90, .04, .30), e, .018), *[ball((-.34 + i * .10, -.35, z), .028, V(k, .3, .4, 0, glow=1.2), detail=2) for i, k in enumerate((VERDE, '#5ff2e6', OURO))], *[box((.16, -.35, z + .05 - .10 * i), (.34, .02, .03), V('#7f8bb8'), .008) for i in range(2)]]
    p.append(box((0, -.325, 1.31), (.90, .05, .72), tela('#eef2ff'), .022))
    return p, dict(rosto=(0, 1.34, 1.08), ombro=(.54, 1.12), perna=(.26, .50), sapato='#1d2440', topo=2.14)


def janela():
    p = [box((0, 0, 1.16), (1.56, .22, 1.26), V('#3c4473', .3, .6, 0), .10, seg=6), box((0, -.105, 1.06), (1.38, .04, .94), V(BRANCO, .4, .4, .05), .018)]
    p += [ball((-.60 + i * .15, -.115, 1.67), (.048, .025, .048), V(c, .3, .5, 0), detail=3) for i, c in enumerate((CORAL, OURO, VERDE))] + [box((.24, -.115, 1.67), (.80, .03, .12), V('#6a74a8', .35, .4, 0), .014)]
    p.append(text('</>', .19, .012, V(ROXO, .4, .4, 0), (.48, -.132, 1.40), bevel=.002))
    return p, dict(rosto=(0, 1.04, 1.08), ombro=(.76, .98), perna=(.28, .54), sapato='#8f5cff', topo=1.79)


def mouse():
    c = V('#eceef8', .28, .7, .08)
    p = [shape(lambda d: (d.x * .58, d.y * .42, d.z * .74), c, (0, 0, 1.16), detail=6), shape(lambda d: (d.x * .588, d.y * .428, d.z * .75), V('#c3cae2', .3, .6, .05), (0, 0, 1.16), detail=6, keep=lambda d: d.z > .36)]
    p += [box((0, -.30, 1.66), (.11, .16, .26), V('#4a5072', .3, .6, 0), .05, (-.55, 0, 0)), tube([(0, 0, 1.88), (.02, 0, 2.10), (.14, 0, 2.20), (.20, 0, 2.42)], .035, V('#aab3cf'))]
    return p, dict(rosto=(0, 1.06, 1.02), ombro=(.52, 1.0), perna=(.22, .52), sapato=CORAL, topo=2.0)


def pendrive():
    p = [box((0, 0, 1.10), (.72, .36, 1.22), V('#7a4fc9', .3, .6, .05), .13, seg=8), box((0, 0, 1.84), (.48, .22, .40), metal('#d5d9e8'), .03), box((0, -.17, 1.28), (.56, .05, .62), V('#c9aef5', .35, .5, .05), .022)]
    p += [box((s * .11, -.105, 1.90), (.09, .03, .10), V(TINTA), .012) for s in (-1, 1)] + [box((0, -.18, .74), (.20, .04, .09), V('#4c2f8a'), .018)]
    return p, dict(rosto=(0, 1.30, .80), ombro=(.35, 1.04), perna=(.18, .50), sapato='#4c2f8a', topo=2.04)


def camera():
    e = V('#2c3358', .3, .6, 0)
    p = [box((0, 0, 1.0), (1.42, .50, .96), e, .15, seg=8), box((-.08, 0, 1.52), (.56, .40, .22), e, .07), box((0, -.01, 1.30), (1.44, .51, .13), V('#ff9d42', .3, .5, 0), .03), box((.50, 0, 1.53), (.24, .22, .12), V(CORAL, .3, .6, 0), .05)]
    p += [puck((0, -.30, .98), .52, .22, V('#171b33', .25, .8, 0), .07, (PI / 2, 0, 0)), puck((0, -.40, .98), .43, .08, tela('#dff3ff'), .03, (PI / 2, 0, 0)), ball((-.56, -.25, 1.36), .045, V(OURO, .3, .5, 0, glow=.5), detail=3)]
    return p, dict(rosto=(0, 1.0, .90), ombro=(.70, .96), perna=(.28, .54), sapato='#171b33', topo=1.64)


def sino():
    m = V(OURO, .26, .6, .08)
    p = [lathe([(0, 1.98), (.10, 1.98), (.22, 1.90), (.44, 1.70), (.54, 1.34), (.60, .96), (.80, .76), (.79, .66), (.70, .63), (0, .63)], m), ball((0, 0, .58), .16, V('#c98a1b', .3, .5, 0)), ball((0, 0, 2.02), .10, V('#e59a1f', .3, .5, 0))]
    p += [ball((.52, -.30, 1.84), .23, V('#ff4f4a', .3, .7, .05)), text('1', .32, .04, V('#ffffff', .4, .3, 0, glow=.5), (.535, -.535, 1.835))]
    return p, dict(rosto=(0, 1.28, 1.08), ombro=(.60, 1.04), perna=(.20, .60), sapato='#a8643a', topo=2.12)


def _squircle(d, n=3.2):
    return d * (abs(d.x) ** n + abs(d.y) ** n + abs(d.z) ** n) ** (-1 / n)


def chat():
    m = V('#7ed18c', .3, .6, .12)
    b = shape(lambda v: tuple(c * s for c, s in zip(_squircle(v), (.84, .38, .62))), m, (0, 0, 1.22))
    t = tube([(-.50, 0, .76), (-.64, 0, .58), (-.80, 0, .46)], .16, m, [1.3, .8, .2])
    return [melt([b, t], .034, 8, m), *[ball((x, -.36, 1.66), (.055, .04, .055), V('#3f9a57'), detail=3) for x in (-.16, 0, .16)]], dict(rosto=(0, 1.22, 1.12), ombro=(.80, 1.08), perna=(.27, .62), sapato='#2b8a57', topo=1.86)


def envelope():
    c, d = V('#fff4df', .4, .4, .1), V('#e9d2a8', .45, .3, .05)
    p = [box((0, 0, 1.04), (1.48, .28, 1.04), c, .09, seg=6), tube([(-.68, -.15, 1.50), (0, -.17, 1.18), (.68, -.15, 1.50)], .028, d), *coracaozinho(0, -.19, 1.24, .30, V('#ff4f5e', .3, .7, 0))]
    return p, dict(rosto=(0, .92, 1.0), ombro=(.74, .92), perna=(.28, .52), sapato=CORAL, topo=1.57)


def pasta():
    a, b = V('#f0a92c', .35, .5, .05), V('#ffcf5c', .35, .5, .08)
    p = [box((0, .14, 1.06), (1.44, .14, 1.06), a, .06), box((-.46, .14, 1.62), (.50, .14, .20), a, .06), box((.02, .03, 1.22), (1.22, .06, 1.02), V(BRANCO, .5, .2, 0), .025, (0, .04, 0)), box((0, -.01, 1.16), (1.22, .05, .98), V('#e9f1ff', .5, .2, 0), .022, (0, -.03, 0)), box((0, -.12, .96), (1.50, .16, .88), b, .07, seg=6)]
    return p, dict(rosto=(0, .99, 1.08), ombro=(.74, .92), perna=(.28, .54), sapato='#3c5bd0', topo=1.78)


def _estrela4(r, k=.36, n=10):
    pts = []
    for i in range(4):
        a, b = PI / 2 - i * PI / 2, PI / 2 - (i + 1) * PI / 2
        for j in range(n):
            t = j / n
            x = r * ((1 - t) ** 2 * math.cos(a) + 2 * t * (1 - t) * k * (math.cos(a) + math.cos(b)) * .5 + t * t * math.cos(b))
            z = r * ((1 - t) ** 2 * math.sin(a) + 2 * t * (1 - t) * k * (math.sin(a) + math.sin(b)) * .5 + t * t * math.sin(b))
            pts.append((x, z))
    return pts


def ia():
    p = [extrude(rounded(_estrela4(1.0, .62), .07, 4), .40, V('#9a6bff', .25, .7, .1), .13, (0, 0, 1.42)), ball((0, -.06, 1.42), (.46, .24, .46), V('#cdb4ff', .3, .6, .1), detail=5)]
    p += [extrude(rounded(_estrela4(r, .3), .01, 3), .07, V(OURO, .3, .5, 0, glow=.6), .025, (x, -.05, z)) for x, z, r in ((-.72, 2.10, .17), (.74, 2.16, .22), (.86, .88, .13))]
    return p, dict(rosto=(0, 1.44, .92), ombro=(.30, 1.02), perna=(.13, .66), sapato='#6b45c9', topo=2.42)


def controle():
    m = V('#7d68e8', .3, .6, .1)
    p = [melt([box((0, 0, 1.10), (1.24, .46, .62), m, .22, seg=8), ball((-.66, 0, .88), (.32, .28, .36), m), ball((.66, 0, .88), (.32, .28, .36), m), ball((-.58, 0, 1.12), (.36, .27, .32), m), ball((.58, 0, 1.12), (.36, .27, .32), m)], .034, 8)]
    p += [ball((0, -.10, 1.08), (.40, .24, .33), V('#b7a8ff', .35, .5, .1), detail=5), box((-.62, -.27, 1.14), (.26, .08, .08), V('#2c2452'), .03), box((-.62, -.27, 1.14), (.08, .085, .26), V('#2c2452'), .03)]
    p += [ball((.62 + dx, -.255, 1.14 + dz), (.058, .045, .058), V(c, .3, .6, 0), detail=3) for dx, dz, c in ((0, .12, OURO), (.12, 0, CORAL), (0, -.12, VERDE), (-.12, 0, '#4f9dff'))]
    return p, dict(rosto=(0, 1.11, .84), ombro=(.86, .92), perna=(.26, .72), sapato='#2c2452', topo=1.46)


def fone():
    p = [ball((0, 0, 1.16), (.64, .58, .66), V('#ffb3ad', .4, .4, .2), detail=5), tube([(math.sin(a) * .72, 0, 1.20 + math.cos(a) * .76) for a in (-1.5, -1.0, -.5, 0, .5, 1.0, 1.5)], .075, V('#2c3766', .3, .6, 0))]
    p += [puck((s * .70, 0, 1.16), .24, .22, V('#35b8b0', .3, .6, .05), .08, (0, PI / 2, 0)) for s in (-1, 1)] + [puck((s * .58, 0, 1.16), .20, .10, V('#2c3766', .35, .5, 0), .04, (0, PI / 2, 0)) for s in (-1, 1)]
    return p, dict(rosto=(0, 1.17, 1.15), ombro=(.56, .88), perna=(.22, .56), sapato='#2c3766', topo=2.04)


def foguete():
    c, v = V(BRANCO, .3, .6, .08), V(CORAL, .3, .6, .08)
    p = [lathe([(0, .58), (.36, .58), (.48, .84), (.54, 1.24), (.48, 1.70), (.36, 1.98), (0, 2.02)], c), lathe([(0, 2.50), (.05, 2.46), (.20, 2.24), (.375, 1.94), (.36, 1.91), (0, 1.91)], v), lathe([(.505, .96), (.545, 1.0), (.552, 1.08), (.545, 1.14)], V('#3c6fd8', .3, .6, 0))]
    p += [puck((0, -.47, 1.52), .40, .16, V('#3c6fd8', .3, .6, 0), .06, (PI / 2, 0, 0)), puck((0, -.54, 1.52), .33, .08, tela('#dff3ff'), .03, (PI / 2, 0, 0))]
    for s in (-1, 1):
        p.append(extrude(rounded([(s * .40, 1.06), (s * .82, .70), (s * .86, .44), (s * .38, .64)], .06), .14, v, .05))
    return p, dict(rosto=(0, 1.54, .76), ombro=(.50, 1.16), perna=(.19, .56), sapato=CORAL, topo=2.5)


# --- fé e vida ------------------------------------------------------------------------

def biblia():
    c, o = V('#d84a45', .4, .4, .05), V(OURO, .28, .6, .05)
    p = [box((0, -.21, 1.24), (1.14, .09, 1.56), c, .04, seg=5), box((0, .21, 1.24), (1.14, .09, 1.56), c, .04, seg=5), box((-.55, 0, 1.24), (.10, .44, 1.56), c, .05, seg=6), box((.02, 0, 1.24), (1.02, .36, 1.46), V('#fff6e2', .6, .1, .05), .02)]
    f = [(-.44, .58), (.46, .58), (.46, 1.90), (-.44, 1.90)]
    p += [tube([(a[0], -.262, a[1]), (b[0], -.262, b[1])], .014, o) for a, b in zip(f, f[1:] + f[:1])] + cruz(.01, -.27, 1.72, .26, .055, o)
    p.append(box((.30, .0, .44), (.10, .03, .20), V(OURO, .5, .2, 0), .01))
    return p, dict(rosto=(0, 1.22, 1.08), ombro=(.57, 1.10), perna=(.25, .50), sapato='#8a2a2e', topo=2.02)


def rolo():
    c, r = V('#ffe6b4', .6, .1, .12), V('#b9783f', .45, .4, .05)
    p = [box((0, 0, 1.22), (1.12, .16, 1.30), c, .05)] + [box((0, -.085, z), (w, .02, .035), V('#c79a5a', .7, 0, 0), .008) for z, w in ((1.66, .72), (1.58, .56), (.84, .70), (.76, .52))]
    for z in (1.92, .58):
        p += [puck((0, 0, z), .155, 1.24, c, .05, (0, PI / 2, 0)), *[puck((s * .72, 0, z), .09, .22, r, .04, (0, PI / 2, 0)) for s in (-1, 1)]]
    return p, dict(rosto=(0, 1.24, 1.08), ombro=(.56, 1.10), perna=(.25, .48), sapato='#8a5a35', topo=2.08)


def tabuas():
    m, e = V('#bdb6b0', .75, .05, .05), V('#7d7570', .8, 0, 0)
    p = []
    for s in (-1, 1):
        arco = [(s * .345 + .315 * math.cos(t), 1.66 + .26 * math.sin(t)) for t in [PI * i / 14 for i in range(15)]]
        p.append(extrude([(s * .345 + .315, .54), *arco, (s * .345 - .315, .54)], .30, m, .05))
        for z in (1.62, 1.72, .72, .62):
            p.append(box((s * .345, -.155, z), (.34 - .08 * (z in (1.72, .62)), .02, .03), e, .006))
    return p, dict(rosto=(0, 1.18, 1.12), ombro=(.62, 1.04), perna=(.28, .50), sapato='#7d7570', topo=1.92)


def lampada():
    v = V('#ffe27d', .18, .8, .05, glow=.55)
    p = [lathe([(0, .96), (.27, .95), (.33, .99), (.40, 1.14), (.60, 1.38), (.68, 1.66), (.60, 1.96), (.40, 2.17), (.18, 2.26), (0, 2.28)], v), *[puck((0, 0, z), .30, .13, metal('#9aa2c0'), .05) for z in (.88, .75, .62)], ball((0, -.08, 1.64), (.52, .56, .50), V('#fff2bd', .2, .7, .05, glow=.5), detail=5)]
    return p, dict(rosto=(0, 1.66, 1.08), ombro=(.36, 1.08), perna=(.16, .58), sapato='#6d7593', topo=2.28)


def candeia():
    m = V('#c9753f', .55, .25, .12)
    p = [melt([ball((0, 0, .98), (.70, .46, .34), m), tube([(.50, 0, 1.02), (.78, 0, 1.12), (.96, 0, 1.24)], .15, m, [1.3, .9, .7]), puck((0, 0, 1.24), .30, .10, m, .04)], .032, 8), ring((-.74, 0, 1.06), .17, .055, m, (PI / 2, 0, 0))]
    p += [lathe([(0, 1.26), (.09, 1.32), (.13, 1.42), (.08, 1.56), (0, 1.74)], V('#ffb02e', .4, 0, 0, glow=2.2), (1.0, 0, 0)), lathe([(0, 1.28), (.05, 1.33), (.07, 1.40), (.03, 1.50), (0, 1.56)], V('#fff0b0', .4, 0, 0, glow=2.8), (1.0, -.06, 0))]
    return p, dict(rosto=(-.03, 1.0, .92), ombro=(.64, .92), perna=(.24, .70), sapato='#8a4a26', topo=1.74)


def coracao():
    def f(d):
        a, k = math.atan2(d.x, d.z), math.hypot(d.x, d.z)
        x, z = 16 * math.sin(a) ** 3 / 17, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17
        e = k ** .8
        return (x * e * .86, d.y * .40 * (1 - .15 * k), z * e * .84 + .02)
    o = shape(f, V('#ff4f5e', .24, .8, .15), (0, 0, 1.30), detail=6)
    s = o.modifiers.new('s', 'SMOOTH')
    s.factor, s.iterations = .5, 6
    apply([o])
    return [o], dict(rosto=(0, 1.38, 1.15), ombro=(.66, 1.16), perna=(.17, .66), sapato='#b0273a', topo=1.94)


def pao():
    k = [(-.70, .50), (.70, .50), (.74, 1.02), (.90, 1.16), (.86, 1.42), (.56, 1.58), (0, 1.64), (-.56, 1.58), (-.86, 1.42), (-.90, 1.16), (-.74, 1.02)]
    d = [(x * .86, 1.07 + (z - 1.07) * .84) for x, z in k]
    return [extrude(rounded(k, .16, 6), .56, V('#d98a3d', .5, .25, .12), .12), extrude(rounded(d, .14, 6), .12, V('#ffdba0', .6, .1, .15), .04, (0, -.25, 0))], dict(rosto=(0, 1.08, 1.12), ombro=(.78, .92), perna=(.28, .52), sapato='#9a5a28', topo=1.64)


def peixe():
    m, c = V('#4f9be8', .28, .7, .1), V('#3774cf', .3, .6, .08)
    p = [shape(lambda d: (d.x * .78, d.y * .44, d.z * (.52 - .10 * max(0, d.x))), m, (-.06, 0, 1.12), detail=6), ball((-.24, -.14, 1.12), (.44, .34, .40), V('#9fd3ff', .3, .6, .1), detail=5)]
    p += [extrude(rounded([(.56, 1.12), (.98, 1.62), (1.10, 1.56), (.96, 1.14), (1.08, .70), (.96, .64)], .07), .14, c, .05), extrude(rounded([(-.36, 1.52), (-.02, 1.84), (.34, 1.72), (.40, 1.46)], .08), .12, c, .045)]
    p += [tube([(x, -.40 + .10 * abs(x), 1.28), (x + .07, -.42 + .10 * abs(x), 1.12), (x, -.40 + .10 * abs(x), .96)], .020, c) for x in (.26, .42)]
    return p, dict(rosto=(-.26, 1.14, .92), ombro=(.54, .96), perna=(.24, .68), sapato='#3c5bd0', topo=1.84)


def semente():
    v = V('#63c25a', .35, .5, .15)
    p = [lathe([(0, .58), (.26, .60), (.44, .78), (.48, 1.02), (.38, 1.28), (.18, 1.50), (0, 1.58)], V('#c98a4f', .45, .35, .12)), ball((0, -.08, 1.0), (.36, .38, .32), V('#e8b377', .45, .3, .12), detail=5), tube([(0, 0, 1.54), (.02, 0, 1.78), (0, 0, 1.98)], .04, v)]
    for s in (-1, 1):
        f = shape(lambda d: (d.x * .30, d.y * .07, d.z * .15 * (1 - .35 * d.x)), v, (s * .27, 0, 2.10), (0, s * -.55 + (0 if s > 0 else PI), 0), detail=4)
        p.append(f)
    return p, dict(rosto=(0, 1.03, .90), ombro=(.42, .96), perna=(.17, .58), sapato='#2b8a57', topo=2.3)


def sal():
    p = [lathe([(0, .52), (.56, .52), (.60, .58), (.50, 1.46), (0, 1.46)], V(BRANCO, .3, .6, .08)), lathe([(0, 1.44), (.50, 1.44), (.53, 1.50), (.50, 1.72), (.36, 1.90), (0, 1.97)], metal('#9fa8c4'))]
    p += [ball((math.sin(a) * r, -abs(math.cos(a)) * r * .9 - (.0 if r else .0), h), .032, V(TINTA), detail=2) for a, r, h in ((-.9, .36, 1.84), (.9, .36, 1.84), (0, .36, 1.845), (-.5, .46, 1.72), (.5, .46, 1.72))]
    return p, dict(rosto=(0, 1.04, 1.06), ombro=(.52, 1.0), perna=(.24, .52), sapato=AZUL, topo=1.97)


def pedra():
    r, m = random.Random(5), V('#a9a6ab', .8, .05, .03)
    pts = [Vector((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b))) for a, b in ((r.uniform(0, 2 * PI), math.acos(r.uniform(-1, 1))) for _ in range(46))]

    def f(d):
        k = min(1.0 / max(.25, d.dot(q)) for q in pts) * .92
        return (d.x * .84 * k, d.y * .58 * k, (d.z * .62 if d.z > 0 else d.z * .42) * k)
    return [shape(f, m, (0, 0, .96), detail=6), ball((0, -.10, .98), (.44, .44, .36), V('#c4c1c6', .75, .05, .03), detail=5)], dict(rosto=(0, 1.0, 1.02), ombro=(.74, .88), perna=(.26, .58), sapato='#6d6a72', topo=1.56)


def casa():
    p = [box((0, 0, .92), (1.24, .84, .84), V('#ffe9c6', .5, .3, .08), .06), extrude(rounded([(-.90, 1.24), (.90, 1.24), (0, 1.98)], .08), 1.06, V(CORAL, .4, .4, .05), .07), box((.44, .1, 1.78), (.20, .24, .44), V('#a8643a', .5, .3, .05), .03)]
    p += [puck((0, -.54, 1.50), .15, .06, V('#ffffff', .4, .4, 0), .02, (PI / 2, 0, 0)), puck((0, -.57, 1.50), .11, .04, tela(), .01, (PI / 2, 0, 0))]
    return p, dict(rosto=(0, .94, 1.0), ombro=(.62, .88), perna=(.26, .52), sapato='#3c5bd0', topo=2.0)


def estrela():
    pts = [((.94 if i % 2 == 0 else .46) * math.cos(PI / 2 + i * PI / 5), (.94 if i % 2 == 0 else .46) * math.sin(PI / 2 + i * PI / 5)) for i in range(10)]
    return [extrude(rounded(pts, .15, 7), .46, V('#ffc93a', .26, .7, .08), .16, (0, 0, 1.28)), ball((0, -.06, 1.26), (.44, .26, .40), V('#ffe08a', .3, .6, .08), detail=5)], dict(rosto=(0, 1.28, 1.0), ombro=(.48, 1.06), perna=(.30, .62), sapato='#ff9d42', topo=2.22)


def chave():
    o = V(OURO, .26, .6, .08)
    p = [puck((0, 0, 1.86), .56, .30, o, .10, (PI / 2, 0, 0)), puck((0, -.12, 1.86), .43, .14, V('#ffe08a', .3, .6, .08), .05, (PI / 2, 0, 0)), box((0, 0, .98), (.20, .20, 1.0), o, .07), box((.20, 0, .72), (.28, .17, .13), o, .04), box((.17, 0, .98), (.22, .17, .12), o, .04)]
    return p, dict(rosto=(0, 1.87, .98), ombro=(.08, 1.30), perna=(.10, .52), sapato='#b9781f', topo=2.42)


def mundo():
    c = (0, 0, 1.22)
    p = [ball(c, .72, V('#4f9be8', .22, .8, .1), detail=5), shape(lambda d: tuple(Vector(d) * .730), V('#63c25a', .5, .2, .12), c, detail=7, keep=lambda d: noise.noise(Vector((d.x, d.y, d.z)) * 1.7 + Vector((3.1, 1.2, .4))) > .06 and not (d.y < -.5 and abs(d.x) < .62 and abs(d.z) < .5))]
    p.append(ball((0, -.24, 1.22), (.48, .53, .42), V('#a8dcff', .25, .7, .1), detail=5))
    return p, dict(rosto=(0, 1.24, 1.08), ombro=(.66, 1.02), perna=(.25, .58), sapato='#2b8a57', topo=1.94)


def relogio():
    m = V('#35b8b0', .3, .6, .08)
    p = [puck((0, 0, 1.20), .74, .46, m, .15, (PI / 2, 0, 0)), puck((0, -.21, 1.20), .60, .10, V(CREME, .35, .4, .08), .03, (PI / 2, 0, 0))]
    p += [box((math.sin(a) * .51, -.265, 1.20 + math.cos(a) * .51), (.035, .02, .10), V(TINTA), .01, (0, a, 0)) for a in [PI * i / 6 for i in range(12)]]
    for s in (-1, 1):
        p.append(shape(lambda d: (d.x * .28, d.y * .28, (d.z if d.z > 0 else 0) * .25), V(OURO, .26, .6, .08), (s * .46, 0, 1.84), (0, s * .55, 0)))
    return [*p, tube([(0, 0, 1.92), (0, 0, 2.12)], .035, V('#2c3766')), ball((0, 0, 2.14), .07, V('#2c3766'))], dict(rosto=(0, 1.22, 1.08), ombro=(.68, 1.04), perna=(.26, .54), sapato='#2c3766', topo=2.2)


def cafe():
    c = V('#f0594f', .32, .6, .1)
    p = [lathe([(0, .52), (.44, .52), (.52, .60), (.56, 1.62), (.52, 1.68), (.47, 1.64), (.45, 1.50), (0, 1.50)], c), puck((0, 0, 1.54), .47, .06, V('#4a2c1d', .2, .8, 0), .02), ring((.66, 0, 1.08), .25, .085, c, (PI / 2, 0, 0)), ball((0, -.14, 1.06), (.41, .44, .35), V('#ff9a8a', .35, .5, .1), detail=5)]
    p += [tube([(x, 0, 1.78), (x + .08, 0, 1.94), (x - .03, 0, 2.08), (x + .05, 0, 2.22)], .035, V('#ffffff', .8, 0, 0, glow=.3), [.6, 1, .9, .3]) for x in (-.15, .12)]
    return p, dict(rosto=(0, 1.09, 1.0), ombro=(.52, 1.02), perna=(.22, .52), sapato='#8a4a26', topo=1.70)


def presente():
    a, b, o = V('#9a6bff', .35, .5, .08), V('#7a45d8', .35, .5, .08), V(OURO, .3, .6, .05)
    p = [box((0, 0, .98), (1.22, .92, .94), a, .07), box((0, 0, 1.54), (1.38, 1.06, .28), b, .07), box((0, 0, 1.545), (.24, 1.08, .29), o, .05)]
    p += [melt([tube([(0, 0, 1.70), (s * .22, 0, 1.94), (s * .50, 0, 1.96), (s * .46, 0, 1.76), (0, 0, 1.70)], .075, o)], .025, 4) for s in (-1, 1)] + [ball((0, -.02, 1.75), .12, o)]
    return p, dict(rosto=(0, 1.0, 1.10), ombro=(.62, .94), perna=(.26, .54), sapato=OURO, topo=2.04)


def engrenagem():
    pts, n = [], 8
    for i in range(n):
        for da, r in ((-.27, .64), (-.17, .84), (.17, .84), (.27, .64)):
            t = 2 * PI * i / n + da + PI / 2 + PI / n
            pts.append((r * math.cos(t), r * math.sin(t)))
    return [extrude(rounded(pts, .10, 4), .46, V('#8f9abf', .3, .6, 0, metal=.2), .09, (0, 0, 1.28)), puck((0, -.14, 1.28), .50, .24, V('#dfe5f5', .35, .5, .05), .07, (PI / 2, 0, 0))], dict(rosto=(0, 1.30, 1.05), ombro=(.62, 1.10), perna=(.24, .60), sapato='#5a648c', topo=2.12)


TODOS = {f.__name__: f for f in (celular, notebook, robo, nuvem, bateria, cadeado, bug, roteador, chip, servidor, janela, mouse, pendrive, camera, sino, chat, envelope, pasta, ia, controle, fone, foguete, biblia, rolo, tabuas, lampada, candeia, coracao, pao, peixe, semente, sal, pedra, casa, estrela, chave, mundo, relogio, cafe, presente, engrenagem)}


# --- rosto, braços e pernas ------------------------------------------------------------

class Frente:
    """Acha a frente (-Y) do corpo em qualquer ponto (x, z), para colar o rosto."""

    def __init__(self, objs):
        bpy.context.view_layer.update()
        v, f = [], []
        g = bpy.context.evaluated_depsgraph_get()
        for o in objs:
            e = o.evaluated_get(g)
            me, n = e.to_mesh(), len(v)
            v += [o.matrix_world @ q.co for q in me.vertices]
            f += [[n + i for i in p.vertices] for p in me.polygons]
            e.to_mesh_clear()
        self.v, self.arv = v, BVHTree.FromPolygons(v, f)

    def y(self, x, z):
        h = self.arv.ray_cast(Vector((x, -6, z)), Vector((0, 1, 0)))[0]
        return h.y if h else self.arv.find_nearest(Vector((x, -.6, z)))[0].y


class Mascote:
    def __init__(self, nome):
        self.nome = nome
        self.corpo, self.m = TODOS[nome]()
        self.frente = Frente(self.corpo)
        ombro, perna = self.m['ombro'], self.m['perna']
        self.membro = V(self.m.get('membro', MEMBRO), .45, .35, .05)
        self.luva = V(LUVA if 'membro' not in self.m or nome == 'bug' else '#dfe7f6', .45, .35, .12)
        self.fundo = min(self.frente.y(x, ombro[1]) for x in (-.15, 0, .15))
        sap = V(self.m['sapato'], .35, .5, .08)
        for s in (-1, 1):
            x, z = s * perna[0], perna[1]
            self.corpo += [tube([(x, 0, z + .10), (x * 1.04, 0, z * .55), (x * 1.08, 0, .12)], .082, self.membro), shape(lambda d: (d.x * .165, d.y * .25 - .05, (d.z if d.z > 0 else d.z * .55) * .15), sap, (x * 1.10, -.04, .085), detail=4)]

    def rosto(self, cara):
        """Olhos, sobrancelhas, bochechas e boca."""
        fx, fz, e = self.m['rosto']
        y, out = self.frente.y, []
        tinta, escuro = mat(INK, .3, .4, 0), mat('#7c1f30', .4, .3, 0)
        p = lambda x, z, d=0.0: (x, y(x, z) - d, z)  # noqa: E731
        for s in (-1, 1):
            x = fx + s * .20 * e
            if cara == 'pisca':
                q = p(x, fz, .012)
                out.append(smile((x, q[1], fz - .005), .082 * e, .019 * e, tinta, curve=.42))
            else:
                out.append(eye(p(x, fz, .004), .092 * e, 1.28 if cara != 'triste' else 1.06, depth=.34, yaw=0))
            inc, zb = (-.06 if cara == 'triste' else .010) * e, fz + (.225 if cara == 'fala' else .20) * e
            a, b = (x - s * .085 * e, zb - inc), (x + s * .085 * e, zb + inc * .6 - .012)
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .022 * e)
            out.append(tube([p(*q, .006) for q in (a, m, b)], .020 * e, tinta, [.8, 1, .7]))
            if cara != 'triste':
                q = p(fx + s * .36 * e, fz - .135 * e, .0)
                out.append(ball(q, (.078 * e, .020, .052 * e), mat('#ff7f93', .6, .1, .1), detail=3))
        z = fz - .20 * e
        if cara == 'fala':
            q = p(fx, z)
            out += [ball((fx, q[1] - .004, z - .01), (.095 * e, .030, .082 * e), escuro), ball((fx, q[1] - .022, z - .048 * e), (.058 * e, .020, .030 * e), mat('#f0797b', .4, .3, 0))]
        else:
            k, w = (-.42 if cara == 'triste' else .52), .115 * e
            out.append(tube([p(fx + t * w, z + (.03 if k < 0 else -.02) * e + k * w * (t * t), .008) for t in (-1, -.66, -.33, 0, .33, .66, 1)], .0195 * e, tinta))
        return out

    def bracos(self, pose):
        ox, oz = self.m['ombro']
        fz, f = self.m['rosto'][1], self.fundo
        out = []
        for s in (-1, 1):
            omb = Vector((s * (ox - .04), 0, oz))
            if pose == 'parado':
                cot, pun = (ox + .19, -.06, oz - .22), (ox + .13, -.16, oz - .46)
            elif pose == 'gesto':
                cot, pun = ((ox + .27, -.10, oz - .14), (ox + .40, -.26, oz + .22)) if s > 0 else ((ox + .24, -.10, oz - .18), (ox + .36, -.26, oz - .30))
            elif pose == 'festa':
                cot, pun = (ox + .26, -.02, oz + .10), (ox + .30, -.06, oz + .54)
            else:
                cot, pun = (ox + .10, min(-.20, f * .5), oz - .24), (.085, min(f, self.frente.y(0, min(oz - .06, fz - .48))) - .24, min(oz - .10, fz - .52))
            cot, pun = Vector((s * cot[0], cot[1], cot[2])), Vector((s * pun[0], pun[1], pun[2]))
            out.append(tube([omb, cot, pun], .072, self.membro))
            d = (pun - cot).normalized()
            if pose == 'ora':
                out.append(melt([ball((s * .062, pun.y - .05, pun.z + .09), (.066, .095, .150), self.luva), ball((s * .060, pun.y - .13, pun.z + .05), (.045, .045, .075), self.luva)], .02, 3))
            else:
                mao, ded = pun + d * .10, Vector((-s * .07, -.05, .06)) if pose != 'parado' else Vector((0, -.08, .04))
                out.append(melt([ball(mao, (.130, .118, .130), self.luva), ball(mao + ded, (.055, .060, .070), self.luva)], .022, 4))
        return out

    def topo(self):
        return self.m['topo']

    def mao(self):
        """Onde fica a mão que segura as coisas em cada pose: (x, altura)."""
        (ox, oz), fz = self.m['ombro'], self.m['rosto'][1]
        return {'parado': (ox + .12, oz - .54), 'gesto': (ox + .43, oz + .30), 'festa': (ox + .31, oz + .64), 'ora': (0, min(oz - .10, fz - .52) + .09)}
