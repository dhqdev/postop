"""Os cenários 3D, em pé (9:16). O elenco pisa em z = 0, y = 0: tudo aqui fica atrás ou dos lados.

Na altura dos pés cabem uns 4,3 m de largura; o chão visto da câmera vai de y = -3 até o fundo.
"""
import random

from kit import *  # noqa: F403

import pecas
from pecas import V, cruz, gira, luz, ouro

PI = math.pi
CEUS = {
    'dia': ['#5fb4f5', '#a9dcff', '#e9f7ff'], 'tarde': ['#7a5bd6', '#ff9a76', '#ffe0a8'], 'noite': ['#0d1038', '#262a6e', '#5b4fa8'], 'deserto': ['#7cc3ef', '#ffe2b8', '#ffeccf'],
    'cinza': ['#2c3350', '#55608a', '#8f9ac0'], 'gloria': ['#4f9cf7', '#ffcf94', '#ffe9c0'], 'espaco': ['#080a22', '#1a1450', '#3a2482'], 'interior': ['#2a1f4f', '#2a1f4f', '#2a1f4f'], 'roxo': ['#2a1a5e', '#6a45c9', '#c58bff'],
}


def fosco(cor, rough=.8, **k):
    return mat(cor, rough, .04, .06, **k)


def poe(partes, x, y, z=0.0, esc=1.0, rz=0.0):
    o = gira(partes, (0, 0, rz), (0, 0, 0), esc)
    o.location = (x, y, z)
    return o


def chao(cor, rough=.6, y0=-7.0, y1=30.0, z=0.0, larg=60):
    return box((0, (y0 + y1) / 2, z - .1), (larg, y1 - y0, .2), fosco(cor, rough), .01)


def tabuas(c1, c2, y0=-7, y1=5, passo=.62):
    rnd = random.Random(4)
    out = []
    n = int(14 / passo)
    for i in range(n):
        x = -7 + (i + .5) * passo
        out.append(box((x, (y0 + y1) / 2, -.05), (passo * .975, y1 - y0, .1), mat(blend(c1, c2, rnd.random()), .42, .25, .03), .015))
    return out


def parede(cor, y=3.4, h=9, larg=16):
    return box((0, y + .1, h / 2), (larg, .2, h), fosco(cor, .85), .01)


def rodape(cor, y=3.4, h=.22):
    return box((0, y - .04, h / 2), (16, .1, h), fosco(cor, .5), .03)


def colina(x, y, rx, ry, h, cor, s=0.0):
    m = fosco(cor, .85)
    o = shape(lambda d: (d.x * rx, d.y * ry, max(0, d.z) * h * (1 + .05 * noise.noise(Vector((d.x * 2 + s, d.y * 2, 0))))), m, (x, y, -.05), detail=5)
    return o


def nuvem(x, y, z, e, cor='#ffffff'):
    m = mat(cor, .8, .02, .3)
    rnd = random.Random(int(x * 10 + z * 100))
    b = [ball((x + dx * e, y + rnd.uniform(-.1, .1) * e, z + dz * e), (r * e, r * e * .7, r * e * .84), m) for dx, dz, r in ((-.95, -.05, .42), (-.45, .16, .56), (.12, .26, .66), (.66, .10, .52), (1.10, -.06, .36), (.1, -.10, .60))]
    return melt(b, .07 * e, 6)


def planta(x, y, e=1.0, vaso='#ece8ff'):
    v = V('#3fae6a', .5, .2, .15)
    out = [lathe([(0, 0), (.26, 0), (.34, .46), (.30, .48), (0, .44)], V(vaso, .5, .3, .05))]
    for i in range(9):
        a, h = i * 2.4, .7 + .5 * ((i * 37) % 10) / 10
        out.append(tube([(0, 0, .4), (math.cos(a) * .16, math.sin(a) * .16, .4 + h * .7), (math.cos(a) * .42, math.sin(a) * .42, .4 + h)], .075, v, [.5, 1.2, .3], res=4))
    return poe(out, x, y, 0, e)


def arvore(x, y, e=1.0, cor='#4fae57'):
    c = fosco(cor, .75)
    rnd = random.Random(int(x * 31 + y * 7))
    copa = melt([ball((rnd.uniform(-.5, .5), rnd.uniform(-.3, .3), 1.7 + rnd.uniform(-.4, .5)), rnd.uniform(.42, .60), c, detail=3) for _ in range(9)], .06, 5)
    return poe([tube([(0, 0, 0), (0, 0, 1.4)], .14, fosco('#8a5a34'), [1.4, .9]), copa], x, y, 0, e)


def palmeira(x, y, e=1.0):
    v, t = fosco('#4a9f57', .6), fosco('#a8743f')
    out = [tube([(0, 0, 0), (.10, 0, .9), (.02, 0, 1.8), (.10, 0, 2.6)], .13, t, [1.3, 1, .9, .8])]
    for i in range(9):
        a = 2 * PI * i / 9
        out.append(tube([(.10, 0, 2.6), (.10 + math.cos(a) * .55, math.sin(a) * .55, 2.86), (.10 + math.cos(a) * 1.05, math.sin(a) * 1.05, 2.40)], .13, v, [.6, 1.1, .15], res=4))
    return poe(out, x, y, 0, e)


def pedra(x, y, r, cor='#b9a48c', s=0):
    return shape(lambda d: tuple(c * k * (1 + .16 * noise.noise(Vector(d) * 1.8 + Vector((s, 0, 0)))) for c, k in zip(d, (r, r * .8, r * .7))), fosco(cor, .9), (x, y, r * .25), detail=4)


def casinha(x, y, w, h, cor, rz=0.0, d=1.6):
    p, e = fosco(cor, .85), fosco('#5b3a2a', .8)
    out = [box((0, 0, h / 2), (w, d, h), p, .08), box((0, 0, h + .07), (w + .14, d + .14, .16), p, .06), box((-w * .18, -d / 2 - .01, .48), (.44, .08, .96), e, .04), box((w * .24, -d / 2 - .01, h * .64), (.30, .08, .34), e, .04)]
    return poe(out, x, y, 0, 1, rz)


def predio(x, y, w, h, cor, janela, acesas=.7, semente=0, d=1.4):
    rnd = random.Random(semente)
    out = [box((x, y, h / 2), (w, d, h), fosco(cor, .7), .05)]
    nx, nz = max(2, int(w / .42)), max(3, int(h / .52))
    for i in range(nx):
        for j in range(nz):
            on = rnd.random() < acesas
            out.append(box((x - w / 2 + (i + .5) * w / nx, y - d / 2 - .01, .30 + j * (h - .4) / nz + .1), (w / nx * .58, .04, .28), mat(janela if on else blend(cor, '#101020', .45), .4, .2, 0, glow=1.0 if on else 0), .02, seg=1))
    return out


def mesa(x, y, w=2.4, cor='#c9853f', h=.86, d=.95):
    m = V(cor, .45, .3, .05)
    return [box((x, y, h), (w, d, .09), m, .035), *[box((x + sx * (w / 2 - .12), y + sy * (d / 2 - .1), h / 2), (.09, .09, h), V('#2b2f4a', .4, .4, 0), .02) for sx in (-1, 1) for sy in (-1, 1)]]


def monitor(x, y, z, w=1.2, cor='#4f6bff', codigo=True):
    out = [box((x, y, z + w * .34), (w, .07, w * .60), V('#1d2036', .3, .6, 0), .035), box((x, y - .037, z + w * .34), (w * .93, .012, w * .52), mat('#161a38', .3, .5, 0, glow=.5), .008), box((x, y + .02, z + .04), (.12, .06, .22), V('#1d2036'), .02), box((x, y, z + .015), (.40, .24, .03), V('#1d2036'), .01)]
    if codigo:
        rnd = random.Random(int(x * 50))
        for i in range(6):
            xx = x - w * .40 + (.10 if i % 3 else 0) * w
            for _ in range(rnd.randint(1, 3)):
                c = rnd.uniform(.08, .26) * w
                if xx + c > x + w * .42:
                    break
                out.append(box((xx + c / 2, y - .048, z + w * (.53 - i * .072)), (c, .01, w * .026), luz(rnd.choice(['#ff7ab8', '#5ff2e6', '#ffc94d', '#ece8ff', '#8f7bff', '#7be3a5']), 1.4), .004, seg=1))
                xx += c + .03 * w
    return out


def janela(x, y, z, w, h, brilho='#a9dcff', forca=1.3, moldura='#ffffff', nx=2, nz=2):
    m = V(moldura, .5, .3, .05)
    out = [box((x, y, z), (w, .06, h), mat(brilho, .6, 0, 0, glow=forca), .01)]
    out += [box((x, y - .05, z + s * h / 2), (w + .16, .14, .10), m, .03) for s in (-1, 1)] + [box((x + s * w / 2, y - .05, z), (.10, .14, h + .16), m, .03) for s in (-1, 1)]
    return out + [box((x - w / 2 + w * i / nx, y - .05, z), (.05, .08, h), m, .015) for i in range(1, nx)] + [box((x, y - .05, z - h / 2 + h * i / nz), (w, .08, .05), m, .015) for i in range(1, nz)]


def prateleira(x, y, z, w, itens=True, cor='#c9853f', s=1):
    out = [box((x, y - .18, z), (w, .40, .07), V(cor, .45, .3, .05), .025)]
    rnd = random.Random(s)
    if itens:
        xx = x - w / 2 + .10
        while xx < x + w / 2 - .30:
            l = rnd.uniform(.08, .14)
            h = rnd.uniform(.30, .46)
            out.append(box((xx + l / 2, y - .17, z + .035 + h / 2), (l * .94, .26, h), V(rnd.choice(['#7c5cff', '#ff6a55', '#ffc233', '#35c07d', '#3b82f6', '#fbf9ff', '#ff7ab8']), .5, .25, .05), .015, seg=2))
            xx += l + (.28 if rnd.random() < .16 else 0)
    return out


def lampada_teto(x, y, z, cor='#ffc233'):
    return [tube([(x, y, z), (x, y, 9)], .015, V('#1d2036')), lathe([(0, .30), (.10, .28), (.34, 0), (.30, 0), (.08, .22), (0, .22)], V(cor, .4, .4, .05), (x, y, z - .3)), ball((x, y, z - .26), .11, mat('#fff0c0', .4, 0, 0, glow=6))]


def ponto(loc, forca, cor='#ffffff', tam=1.0, alvo=None):
    return _luz(loc, alvo or (0, 1, .8), tam, forca, cor)


def _luz(loc, alvo, tam, forca, cor):
    li = bpy.data.lights.new('a', 'AREA')
    li.shape, li.size, li.energy, li.color = 'DISK', tam, forca, _cor(cor)
    o = bpy.data.objects.new('a', li)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    return o


def _cor(h):
    rgb = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb)


def sol(forca=3.2, cor='#fff1da', ang=(50, 0, -38), suave=.12):
    li = bpy.data.lights.new('s', 'SUN')
    li.energy, li.color, li.angle = forca, _cor(cor), suave
    o = bpy.data.objects.new('s', li)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in ang)


def mundo(cor, forca=.7):
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (*_cor(cor), 1)
    bg.inputs[1].default_value = forca


# --- cenários: cada função devolve o céu (uma chave de CEUS) ---------------------------

def estudio():
    """O estúdio do canal: a marca acesa na parede, estante, planta e luz roxa."""
    tabuas('#c9925c', '#b57c48')
    parede('#4a35a8')
    rodape('#ece8ff')
    painel = box((0, 3.28, 3.35), (3.5, .16, 3.5), fosco('#5b43c4', .7), .6, seg=10)
    m, o = luz('#c9b6ff', 5), luz('#ffcf5c', 4.5)
    for s in (-1, 1):
        tube([(s * .72, 3.10, 4.18), (s * 1.22, 3.10, 3.42), (s * .72, 3.10, 2.66)], .075, m)
    cruz(0, 3.10, 3.42, 1.7, .15, o, .12)
    prateleira(-2.35, 3.38, 3.1, 1.1, s=3)
    prateleira(-2.35, 3.38, 4.3, 1.1, s=9)
    prateleira(2.35, 3.38, 3.1, 1.1, itens=False)
    prateleira(2.35, 3.38, 4.3, 1.1, s=5)
    poe(pecas.biblia(), 2.2, 3.12, 3.14, .30)
    poe(pecas.trofeu(), 2.62, 3.12, 3.14, .24)
    planta(-2.05, 2.5, 1.25)
    for p in monitor(1.95, 2.55, .86, 1.15):
        _ = p
    mesa(1.95, 2.55, 1.5)
    lampada_teto(-1.35, 1.6, 5.35, '#ff7ab8')
    lampada_teto(1.35, 1.6, 5.55, '#5ff2e6')
    ponto((-4, -6, 7), 900, '#fff1df', 4)
    ponto((5, -4, 4), 420, '#b9a2ff', 4)
    ponto((0, 1.6, 6.5), 260, '#c9b6ff', 2, (0, 3.3, 3))
    mundo('#8f7be0', .5)
    _ = painel
    return 'interior'


def quarto_dev():
    """Quarto de quem programa à noite: duas telas, fita de LED e a cidade na janela."""
    tabuas('#6a4a6f', '#5a3e62')
    parede('#2d2a5e')
    rodape('#46418a')
    mesa(0, 2.6, 3.6, '#e8dfff', .95, 1.1)
    monitor(-.72, 2.75, 1.0, 1.32)
    monitor(.80, 2.75, 1.0, 1.32)
    poe(pecas.teclado(), -.2, 2.18, .97, .34)
    poe(pecas.caneca(), 1.45, 2.25, .99, .15)
    box((0, 3.30, 2.35), (4.6, .04, .05), luz('#ff5cc8', 7), .01)
    box((0, 3.30, 5.6), (4.9, .04, .05), luz('#7c5cff', 7), .01)
    janela(0, 3.32, 3.95, 2.3, 1.9, '#2a2f7a', .9, '#ece8ff', 2, 1)
    for i, h in enumerate((.7, 1.1, .5, 1.3, .9, .6, 1.15)):
        box((-1.0 + i * .33, 3.25, 3.03 + h / 2), (.27, .02, h), mat('#171a45', .6, 0, 0), .005)
        for k in range(int(h / .2)):
            if (i * 3 + k) % 3:
                box((-1.0 + i * .33 + (.05 if k % 2 else -.05), 3.235, 3.10 + k * .2), (.05, .01, .06), luz('#ffd77a', 2.4), .002, seg=1)
    ball((.72, 3.24, 4.55), (.15, .02, .15), luz('#fff6d8', 2.2))
    prateleira(-2.35, 3.38, 3.6, 1.0, s=2, cor='#46418a')
    prateleira(-2.35, 3.38, 4.7, 1.0, s=12, cor='#46418a')
    prateleira(2.35, 3.38, 3.6, 1.0, s=6, cor='#46418a')
    poe(pecas.robo(), 2.35, 3.1, 4.74, .32)
    box((2.35, 3.2, 4.7), (1.0, .4, .07), V('#46418a'), .025)
    planta(2.25, 2.6, 1.1, '#ff7ab8')
    ponto((-4, -6, 6), 520, '#ffdcc0', 4)
    ponto((5, -3, 4), 420, '#7f9bff', 4)
    ponto((0, 1.9, 2.0), 80, '#ff8ad8', 1.5, (0, 3.4, 2.6))
    mundo('#5a55b8', .45)
    return 'interior'


def escritorio():
    """Escritório claro de startup."""
    chao('#d9d3ee', .35)
    parede('#f3efff')
    rodape('#c9c0ee')
    for x in (-1.55, 1.55):
        janela(x, 3.32, 3.6, 2.6, 3.2, '#bfe6ff', 1.6, '#ffffff', 2, 2)
        for i, h in enumerate((1.0, 1.7, .8, 1.4)):
            box((x - .95 + i * .62, 3.27, 2.0 + h / 2), (.52, .02, h), mat(('#9cc4ea', '#8ab6e2')[i % 2], .7, 0, 0, glow=.5), .005)
    mesa(-1.5, 2.3, 2.0, '#ffffff', .9)
    mesa(1.6, 2.3, 1.9, '#ffffff', .9)
    monitor(-1.5, 2.4, .94, 1.1)
    monitor(1.6, 2.4, .94, 1.1)
    planta(-2.65, 1.8, 1.2, '#ffc233')
    planta(2.7, 1.9, 1.5, '#7c5cff')
    for x, c in ((-1.4, '#ffc233'), (0, '#7c5cff'), (1.4, '#ff6a55')):
        lampada_teto(x, 1.7, 5.45, c)
    ponto((-4, -6, 7), 900, '#fff6ea', 5)
    ponto((5, -4, 5), 500, '#d5ccff', 5)
    mundo('#e6e0ff', .8)
    return 'dia'


def datacenter():
    """Corredor de servidores."""
    chao('#1c2150', .12)
    for s in (-1, 1):
        for i in range(6):
            y = -.6 + i * 1.75
            b = box((s * 2.55, y, 2.9), (1.4, 1.6, 5.8), V('#2a2f5e', .4, .4, 0), .06)
            _ = b
            for j in range(11):
                z = .45 + j * .48
                box((s * 1.845, y, z), (.05, 1.36, .36), V('#3a4180', .4, .4, 0), .02, seg=2)
                for k in range(4):
                    c = '#5ff2e6' if (i + j + k) % 5 else '#ff7ab8'
                    box((s * 1.81, y - .52 + k * .16, z), (.02, .07, .07), luz(c, 7), .008, seg=1)
    box((0, 10.2, 3), (9, .2, 8), mat('#5a4bff', .6, 0, 0, glow=1.4), .02)
    cruz(0, 10.0, 3.2, 3.0, .34, luz('#ffffff', 5), .1)
    for i in range(6):
        box((0, .3 + i * 1.75, 5.9), (1.3, .5, .06), luz('#cfe8ff', 5), .02)
    for x in (-1.15, 1.15):
        box((x, 3, .012), (.05, 20, .02), luz('#5ff2e6', 4), .005)
    ponto((-3, -6, 5), 520, '#dfe6ff', 4)
    ponto((4, -5, 4), 300, '#b9a2ff', 4)
    mundo('#3a3f9a', .5)
    return 'interior'


def igreja():
    """Dentro da igreja: vitral, cruz, bancos e luz entrando."""
    tabuas('#b97a45', '#a56a3a')
    parede('#f4e6cf', 5.4)
    box((0, 2, .015), (1.5, 12, .03), fosco('#b8324a', .9), .01)
    box((0, 4.6, .16), (6.4, 1.9, .32), V('#c98a52', .5, .3, .05), .05)
    cruz(0, 5.2, 4.0, 2.5, .24, V('#8a4f27', .5, .3, .05), .16)
    ring((0, 5.28, 4.42), 1.42, .10, luz('#ffd98a', 3.2), (PI / 2, 0, 0))
    cores = ['#ff6a55', '#ffc233', '#35c07d', '#3b82f6', '#8b5cf6', '#ff7ab8']
    for s in (-1, 1):
        for i in range(5):
            for j in range(3):
                box((s * 2.35 + (j - 1) * .34, 5.28, 2.6 + i * .56), (.30, .05, .50), mat(cores[(i * 2 + j) % 6], .4, .2, 0, glow=1.7), .02, seg=1)
        box((s * 2.35, 5.24, 5.62), (1.02, .05, .42), mat(cores[3], .4, .2, 0, glow=1.7), .20, seg=6)
        for y in (3.0, 1.55, .1):
            m = V('#8a4f27', .5, .3, .05)
            box((s * 2.35, y, .62), (2.1, .52, .10), m, .04)
            box((s * 2.35, y + .28, 1.00), (2.1, .10, .84), m, .04)
            box((s * 1.34, y + .08, .62), (.12, .66, 1.24), m, .05)
        poe(pecas.vela(), s * 1.35, 4.2, .32, .42)
    poe(pecas.biblia_aberta(), 0, 4.35, .95, .46)
    box((0, 4.5, .66), (.9, .5, .70), V('#8a4f27', .5, .3, .05), .06)
    ponto((-5, -5, 8), 900, '#ffedd0', 4)
    ponto((5, -4, 5), 420, '#ffd0a8', 4)
    ponto((0, 2.5, 8), 500, '#ffe6b0', 2.5, (0, 5.4, 3.4))
    mundo('#f1d6b8', .55)
    return 'interior'


def campo():
    """Campo verde, de qualquer época: serve ao Éden, às parábolas e ao parque de hoje."""
    colina(-5, 13, 8, 5, 3.2, '#7fcf7a', 1)
    colina(5.5, 15, 9, 5, 4.2, '#6bbf78', 2)
    colina(0, 10, 9, 4, 1.7, '#8ed97a', 3)
    chao('#7ccb5b', .85)
    for x, y, e in ((1.5, 9.4, 1.0), (.75, 10.4, .8), (2.1, 10.2, .9), (-2.6, 5.6, 1.3), (-1.7, 7.6, 1.0), (2.9, 4.6, 1.4), (3.4, 7.8, 1.1), (-3.6, 7.8, 1.2)):
        arvore(x, y, e)
    rnd = random.Random(3)
    for _ in range(46):
        x, y = rnd.uniform(-3.4, 3.4), rnd.uniform(-2.6, 5)
        if abs(x) > .9:
            ball((x, y, .05), (.05, .05, .05), fosco(rnd.choice(['#ffffff', '#ffd84d', '#ff7ab8', '#ff6a55'])), detail=2)
    tube([(.3, -4, .01), (.1, .5, .01), (.9, 3.6, .02), (1.0, 7, .25)], .34, fosco('#e8d3a2', .95), [1.5, 1.2, .8, .4], res=4).scale = (1, 1, .08)
    for x, z, e in ((-1.7, 6.4, .75), (1.7, 7.4, .85), (-.3, 7.9, .5)):
        nuvem(x * 1.5, 14, z, e * 1.25)
    sol(3.4)
    mundo('#bfe3ff', .9)
    return 'dia'


def deserto():
    """Dunas, pedras e sol forte."""
    colina(-4, 9, 7, 5, 1.9, '#f0bd78', 1)
    colina(5, 11, 8, 5, 2.7, '#e9ad66', 2)
    colina(0, 16, 12, 5, 3.4, '#e3a562', 5)
    chao('#f3c98a', .95)
    for x, y, r, s in ((-2.5, 2.4, .62, 1), (-1.9, 3.1, .34, 2), (2.7, 3.4, .74, 3), (2.0, 1.9, .24, 4), (1.6, 5.6, .5, 5)):
        pedra(x, y, r, '#c99b6a', s)
    c = V('#6aa65a', .6, .15, .1)
    poe([tube([(0, 0, 0), (0, 0, 1.7)], .20, c), tube([(0, 0, .8), (.46, 0, .9), (.50, 0, 1.4)], .13, c), tube([(0, 0, .6), (-.42, 0, .7), (-.46, 0, 1.1)], .12, c)], -2.1, 5.2, 0, 1.25)
    ball((1.5, 22, 7.9), (1.1, .1, 1.1), luz('#fff3c4', 3.4))
    sol(4.2, '#ffe2b4')
    mundo('#ffe6c4', .8)
    return 'deserto'


def monte():
    """O monte alto, com a trilha e as nuvens no topo."""
    m, n = fosco('#8a7fb0', .9), fosco('#ffffff', .7)

    def f(d, w, h, s, k=1.0):
        t = max(0, d.z)
        r = (1 - t) ** .82
        q = math.hypot(d.x, d.y) or 1
        g = (1 + .18 * noise.noise(Vector((d.x, d.y, t * 1.6 + s)) * 2.1)) * k
        return (d.x / q * w * r * g, d.y / q * w * .7 * r * g, t * h)
    shape(lambda d: f(d, 4.2, 8.2, 1), m, (.4, 12, 0), detail=6)
    shape(lambda d: tuple(c + (.05 if i == 2 else 0) for i, c in enumerate(f(d, 4.2, 8.2, 1, 1.03))), n, (.4, 12, 0), detail=6, keep=lambda d: d.z > .66 + .06 * math.sin(math.atan2(d.y, d.x) * 7))
    shape(lambda d: f(d, 3.4, 4.6, 4), fosco('#a094c4', .9), (-3.6, 14, 0), detail=6)
    shape(lambda d: f(d, 3.0, 3.8, 7), fosco('#9789bd', .9), (4.4, 14, 0), detail=6)
    chao('#cdb68f', .95)
    for x, y, r, s in ((-2.5, 2.6, .7, 1), (2.6, 2.9, .85, 2), (-1.8, 4.6, .4, 3), (1.9, 5.2, .5, 4), (-3.0, .6, .4, 6), (2.9, .4, .3, 7)):
        pedra(x, y, r, '#a99a8c', s)
    for x, y in ((-2.4, 6.6), (2.7, 7.0), (-3.4, 5.4)):
        arvore(x, y, .8, '#5f9a62')
    nuvem(-2.4, 9.5, 5.2, 1.1)
    nuvem(2.9, 9.5, 5.9, 1.1)
    nuvem(-.4, 9, 6.9, .7)
    sol(3.4, '#fff0d8')
    mundo('#c9c6f0', .85)
    return 'dia'


def _mar(cor, y0=1.4, amp=.10, z=0.0):
    def f(u, v):
        x, y = -16 + 32 * u, y0 + 34 * v ** 1.6
        return (x, y, z + amp * (math.sin(x * 1.3 + y * 1.7) + .6 * math.sin(x * 2.3 - y * 2.1)) * (1 - .5 * v))
    return sheet(f, mat(cor, .16, .9, .05), 200, 160)


def praia():
    """Beira do mar, com barco de pesca."""
    chao('#f6dba6', .95, y1=2.6)
    _mar('#2f9fe0', 2.0, .07, .03)
    tube([(-8, 2.0, .05), (-4, 1.85, .06), (-1.4, 2.1, .06), (1.2, 1.9, .06), (4, 2.1, .06), (8, 1.9, .05)], .10, mat('#ffffff', .8, 0, .2), res=5)
    poe(pecas.barco(), -1.55, 6.2, .05, 1.0, .3)
    colina(6, 20, 7, 4, 2.4, '#7fb59a', 2)
    colina(-7, 22, 8, 4, 1.8, '#8fc0a8', 5)
    palmeira(2.6, 2.0, 1.5)
    for x, y, r, s in ((2.1, 1.1, .3, 1), (-2.6, .8, .4, 2), (-2.2, 1.3, .22, 3)):
        pedra(x, y, r, '#b9a48c', s)
    for x, z, e in ((-2.2, 6.2, .75), (2.0, 7.2, .9)):
        nuvem(x, 14, z, e * 1.3)
    sol(3.6)
    mundo('#bfe6ff', .9)
    return 'dia'


def tempestade():
    """Mar bravo e céu fechado."""
    _mar('#1f4a7a', -7, .30, -.25)
    for i, (y, h) in enumerate(((4.5, .8), (7.5, 1.3), (11, 1.9))):
        def onda(u, v, y=y, h=h, i=i):
            x = -11 + 22 * u
            k = max(0, math.sin(x * .8 + i * 1.7)) ** 1.4
            return (x, y - 1.3 * v * k, -.4 + (h * k + .35) * v)
        sheet(onda, mat(('#2a5f96', '#25558a', '#204a7c')[i], .16, .9, .05), 120, 18, .25)
        tube([(-11 + 22 * u / 60, y - 1.35 * max(0, math.sin((-11 + 22 * u / 60) * .8 + i * 1.7)) ** 1.4, -.02 + h * max(0, math.sin((-11 + 22 * u / 60) * .8 + i * 1.7)) ** 1.4) for u in range(61)], .075, mat('#e6f3ff', .8, 0, .2), res=2)
    for x, y, z, e in ((-2.6, 10, 6.2, 1.5), (1.4, 11, 7.0, 1.7), (3.4, 9.5, 5.9, 1.2), (-.6, 12, 7.9, 1.8)):
        nuvem(x, y, z, e, '#5a628a')
    r = extrude(rounded([(.20, 2.10), (-.66, .92), (-.08, .92), (-.32, .02), (.70, 1.28), (.10, 1.28), (.52, 2.10)], .04), .10, luz('#fff3a8', 6), .03)
    r.location, r.scale = (1.6, 10.4, 3.5), (1.0, 1, 1.15)
    sol(1.5, '#cfd8ff')
    ponto((2, 4, 7), 700, '#dfe4ff', 3, (0, 3, 0))
    mundo('#7f8cc4', .7)
    return 'cinza'


def noite():
    """Noite de Belém: colinas azuis e a estrela."""
    colina(-4.5, 11, 7, 5, 2.4, '#3a4590', 1)
    colina(5, 13, 8, 5, 3.2, '#333c82', 2)
    chao('#48559e', .9)
    e = luz('#fff2b8', 7)
    ball((.9, 12, 6.5), (.24, .06, .24), e)
    for a in range(4):
        k = a * PI / 4
        c = 1.25 if a % 2 == 0 else .55
        tube([(.9 - math.sin(k) * c, 12, 6.5 - math.cos(k) * c), (.9, 12, 6.5), (.9 + math.sin(k) * c, 12, 6.5 + math.cos(k) * c)], .06, e, [.1, 1.2, .1], res=6)
    for x, y, w, h, rz in ((-2.5, 4.9, 1.3, 1.1, .1), (-1.15, 5.5, 1.1, 1.5, 0), (.45, 5.2, 1.4, 1.05, -.1), (1.85, 5.5, 1.1, 1.4, -.1), (3.0, 4.8, 1.2, 1.0, -.15)):
        c = casinha(x, y, w, h, '#8f86c9', rz)
        _ = c
        box((x + w * .24, y - .86, h * .64), (.28, .04, .32), luz('#ffd27a', 4), .03)
    palmeira(-2.7, 3.4, 1.15)
    palmeira(2.75, 3.0, 1.3)
    for x, y, r, s in ((-2.4, 2.4, .4, 1), (2.3, 1.9, .3, 3)):
        pedra(x, y, r, '#5a63a8', s)
    ponto((3, 6, 10), 1500, '#bcc8ff', 4, (0, 4, 0))
    ponto((-4, -6, 6), 520, '#d8d0ff', 5)
    mundo('#4a52ac', .7)
    return 'noite'


def aldeia():
    """Vila da época da Bíblia."""
    colina(0, 18, 14, 5, 3.0, '#d9b47c', 2)
    chao('#ecd0a0', .95)
    for x, y, w, h, c, rz in ((-2.7, 4.2, 1.9, 1.9, '#f3dfbd', .25), (2.8, 4.6, 2.0, 2.3, '#eed3a8', -.28), (-1.5, 8.4, 1.8, 1.8, '#e8cb9c', .1), (1.0, 9.6, 2.0, 2.7, '#f3dfbd', 0), (-3.6, 9.2, 2.0, 2.6, '#e3c390', .1), (3.9, 9.4, 2.0, 2.0, '#e8cb9c', 0)):
        casinha(x, y, w, h, c, rz)
    palmeira(-1.75, 5.8, 1.35)
    palmeira(1.9, 6.4, 1.6)
    poe(pecas.jarro(), -1.55, 2.6, 0, .36)
    poe(pecas.jarro(), -1.95, 2.3, 0, .30)
    p = fosco('#c9ad84', .95)
    lathe([(0, 0), (.62, 0), (.62, .62), (.48, .64), (.46, .30), (0, .30)], p, (2.0, 2.0, 0))
    for s in (-1, 1):
        tube([(2.0 + s * .52, 2.0, .5), (2.0 + s * .52, 2.0, 1.45)], .05, fosco('#8a5a34'))
    tube([(1.36, 2.0, 1.42), (2.64, 2.0, 1.42)], .05, fosco('#8a5a34'))
    for x, z, e in ((-1.9, 6.4, .75), (2.0, 7.5, .9)):
        nuvem(x, 15, z, e * 1.3)
    sol(3.6, '#ffeac8')
    mundo('#ffe9cf', .8)
    return 'deserto'


def palacio():
    """Salão do trono."""
    c1, c2 = mat('#efe2ff', .2, .5, .03), mat('#8f6fd6', .2, .5, .03)
    for i in range(12):
        for j in range(14):
            box((-6.6 + i * 1.2, -7.4 + j * 1.2, -.05), (1.19, 1.19, .1), c1 if (i + j) % 2 else c2, .01, seg=1)
    parede('#5a3a9a', 6.0)
    box((0, 2.0, .02), (1.7, 14, .04), fosco('#c23b52', .9), .01)
    for s in (-1, 1):
        for y in (4.6, 2.3):
            m = V('#fff6e2', .4, .4, .05)
            puck((s * 2.2, y, 3.4), .32, 6.8, m, .02)
            puck((s * 2.2, y, .18), .48, .36, ouro(), .08)
            puck((s * 2.2, y, 6.7), .50, .4, ouro(), .08)
        sheet(lambda u, v, s=s: (s * (.95 + .75 * u) + s * .12 * math.sin(v * 5), 5.75 + .10 * math.sin(u * 22), 8.4 - 6.6 * v), fosco('#c23b52', .8), 60, 20, .03)
    for i in range(3):
        box((0, 5.2 - i * .35, .12 + (2 - i) * .0 + .10 * (2 - i)), (3.4 - i * .1, 1.7 + i * .7, .2 + .2 * (2 - i)), V('#ece0ff', .35, .4, .04), .03)
    o, v = ouro(), fosco('#b8324a', .8)
    box((0, 5.35, .82), (1.56, 1.0, .46), o, .08)  # base: o trono pisa nos degraus
    box((0, 5.3, 1.25), (1.35, .9, .5), o, .08)
    box((0, 5.25, 1.52), (1.05, .8, .14), v, .06)
    box((0, 5.72, 2.45), (1.35, .22, 2.4), o, .14)
    box((0, 5.58, 2.40), (1.0, .06, 1.8), v, .10)
    for x, z, r in ((0, 3.82, .19), (-.52, 3.72, .12), (.52, 3.72, .12)):  # sem cruz: serve a faraó, a reis persas e a Davi
        ball((x, 5.72, z), (r, r, r), o)
    for s in (-1, 1):
        box((s * .68, 5.15, 1.75), (.18, .9, .5), o, .06)
    ponto((-4, -6, 8), 1000, '#ffeed8', 4)
    ponto((5, -4, 5), 420, '#c9b0ff', 4)
    ponto((0, 3, 8.4), 420, '#ffe2a8', 2, (0, 5.4, 1.5))
    mundo('#a88ae0', .55)
    return 'interior'


def caverna():
    """Caverna (ou prisão) com um facho de luz."""
    r = fosco('#4a4468', .95)

    def f(u, v):
        a = PI * (1.12 - 1.24 * u)
        y = -4 + 11 * v
        q = 3.5 - 1.1 * v + .8 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, y * .55)))
        return (math.cos(a) * q * .92, y, max(-.3, .2 + math.sin(a) * q * 2.05))
    sheet(f, r, 90, 60)
    shape(lambda d: tuple(c * k * (1 + .2 * noise.noise(Vector(d) * 2)) for c, k in zip(d, (4.5, 1.0, 7))), fosco('#3c3658', .95), (0, 8.2, 2), detail=5)
    chao('#5a5278', .95)
    for x, y, q, s in ((-2.2, 2.8, .7, 1), (2.3, 2.4, .8, 2), (-1.7, 4.6, .5, 3), (1.7, 4.8, .45, 5), (2.4, .6, .3, 6)):
        pedra(x, y, q, '#6a6290', s)
    for x, y, h, q in ((-1.6, 3.6, 1.5, .2), (-1.0, 5.0, 1.0, .15), (1.3, 4.0, 1.8, .22), (.5, 5.6, 1.1, .14), (2.0, 3.0, 1.1, .16)):
        lathe([(0, 0), (.02, 0), (q, h), (0, h)], r, (x, y, 7.1 - h - abs(x) * .55))
    poe(pecas.candeia(), -1.9, 2.3, .95, .26)
    ponto((1.2, 2.6, 6.2), 1500, '#ffe6b0', 1.4, (.2, 3.0, 0))
    ponto((.4, 5.8, 5.2), 700, '#ffdf9c', 1.0, (0, 7.6, 2.6))
    ponto((-3, -8, 5), 1500, '#cfc4ff', 4, (0, 2, 1.5))
    ponto((-1.9, 1.9, 1.7), 90, '#ffb35c', .5, (-1.6, 4, 1))
    mundo('#8f84c8', 1.0)
    return 'interior'


def circuito():
    """Dentro do computador: chips como prédios e trilhas de luz no chão."""
    chao('#101640', .25)
    rnd = random.Random(8)
    cores = ['#5ff2e6', '#ff7ab8', '#ffc94d', '#8f7bff', '#7be3a5']
    for i in range(34):
        x, y, c = rnd.uniform(-5, 5), rnd.uniform(-3, 14), rnd.choice(cores)
        pts = [(x, y, .015)]
        for _ in range(4):
            dx, dy = rnd.choice(((0, 1), (1, 0), (-1, 0), (.7, .7), (-.7, .7)))
            q = rnd.uniform(.5, 1.6)
            pts.append((pts[-1][0] + dx * q, pts[-1][1] + dy * q, .015))
        tube(pts, .025, luz(c, 3.2), res=1)
        ball(pts[-1], (.08, .08, .03), luz(c, 4.5), detail=2)
        ball(pts[0], (.08, .08, .03), luz(c, 4.5), detail=2)
    for x, y, w, h in ((-2.7, 3.2, 1.3, 1.9), (2.8, 3.6, 1.4, 2.6), (-2.2, 6.4, 1.4, 3.4), (2.0, 7.4, 1.5, 4.2), (-3.9, 8.6, 1.6, 5.2), (0.1, 10.6, 1.9, 5.6), (3.9, 10.0, 1.6, 6.2), (-1.7, 11.8, 1.4, 6.8)):
        c = rnd.choice(cores)
        box((x, y, h / 2), (w, 1.1, h), V('#262d6e', .35, .5, 0), .06)
        for j in range(int(h / .42)):
            box((x + rnd.uniform(-.12, .12) * w, y - .56, .28 + j * .42), (w * rnd.uniform(.30, .68), .02, .07), luz(c if rnd.random() < .7 else '#ffffff', 3), .01, seg=1)
        box((x, y - .3, h + .03), (w * .7, .5, .05), luz(c, 2.6), .01)
        for k in range(5):
            box((x - w / 2 + (k + .5) * w / 5, y - .62, .05), (.07, .16, .08), ouro(), .015, seg=1)
    poe(pecas.chip(), 0, 7.0, 6.6, .8)
    ponto((-4, -6, 6), 620, '#dfe0ff', 4)
    ponto((5, -3, 4), 300, '#8fe9ff', 4)
    mundo('#3a3fa8', .55)
    return 'espaco'


def nuvens():
    """Acima das nuvens, com muita luz."""
    rnd = random.Random(6)
    m = mat('#ffffff', .85, .02, .35)
    b = []
    for i in range(120):
        y = rnd.uniform(-5, 13)
        b.append(ball((rnd.uniform(-5.5 - y * .2, 5.5 + y * .2), y, -.42 + rnd.uniform(-.1, .05) + max(0, y - 2) * .05), (rnd.uniform(.7, 1.1), rnd.uniform(.7, 1.0), rnd.uniform(.36, .52)), m, detail=3))
    melt(b, .10, 5)
    for x, y, z, e in ((-2.9, 5.5, .7, 1.0), (2.9, 6.0, .9, 1.15), (-3.4, 9, 2.7, 1.2), (3.5, 10, 3.6, 1.3), (-2.0, 12, 5.6, .9), (2.4, 13, 7.0, 1.0)):
        nuvem(x, y, z, e * 1.1)
    ball((0, 24, 7.2), (2.2, .1, 2.2), luz('#fff6d2', 3.2))
    sol(3.0, '#ffe6c0', (58, 0, -32))
    mundo('#b9d4ff', .62)
    return 'gloria'


def espaco():
    """Plataforma na órbita, com a Terra e as estrelas."""
    puck((0, 1.0, -.16), 4.2, .32, V('#3a3f8a', .35, .5, 0), .1)
    ring((0, 1.0, .0), 4.1, .05, luz('#5ff2e6', 4))
    ring((0, 1.0, .0), 2.4, .025, luz('#8f7bff', 3))
    poe(pecas.globo(), -.9, 16, 3.4, 3.0, .6)
    ball((3.0, 14, 8.6), .62, fosco('#ffb27a', .7))
    ring((3.0, 14, 8.6), 1.02, .06, fosco('#ffd9a8', .6), (1.15, .3, 0), (1, 1, .4))
    ball((-2.6, 13, 9.6), .34, fosco('#c9a2ff', .7))
    poe(pecas.satelite(), 2.35, 8, 5.2, .62, -.2)
    ponto((-6, -6, 8), 1100, '#fff2e0', 4, (0, 3, 1))
    ponto((-12, 4, 10), 5200, '#fff2e0', 3, (-.9, 16, 6))
    ponto((6, 0, 5), 420, '#9a8cff', 4)
    mundo('#3a2f8a', .5)
    return 'espaco'


def cidade():
    """Rua da cidade, de dia."""
    _rua('#9aa3c9', '#cfe9ff', .8, ['#ffb38a', '#ffd98a', '#a9b8ff', '#8fd8c9', '#ffb0cf', '#c9b0ff'])
    for x, z, e in ((-1.7, 7.6, .7), (1.5, 8.6, .8)):
        nuvem(x * 1.2, 18, z, e * 1.3)
    sol(3.2)
    mundo('#cfe6ff', .9)
    return 'dia'


def cidade_noite():
    """A mesma rua, à noite."""
    _rua('#3a4080', '#ffd77a', .62, ['#454a96', '#3b4288', '#574aa8', '#3f5a9a', '#5a3f8f', '#4a4fa0'])
    ponto((-4, -6, 7), 620, '#ffe2c0', 4)
    ponto((5, -3, 6), 420, '#9a8cff', 4)
    mundo('#4a4fb0', .6)
    return 'noite'


def _rua(asfalto, janela_, acesas, cores):
    chao(asfalto, .7)
    for s in (-1, 1):
        box((s * 3.0, 6, .06), (2.4, 30, .16), fosco(blend(asfalto, '#ffffff', .35), .8), .04)
        for i in range(5):
            predio(s * 3.55, 2.6 + i * 2.6, 2.2, 4.4 + ((i * 7 + (s > 0) * 3) % 5) * 1.05, cores[(i * 2 + (s > 0)) % len(cores)], janela_, acesas, i * 9 + s, 2.4)
    for i in range(3):
        predio(-1.6 + i * 1.6, 16, 1.5, 6.2 + (i % 2) * 1.6, cores[(i + 3) % len(cores)], janela_, acesas, 40 + i)
    for i in range(7):
        box((0, -2.4 + i * 2.2, .006), (.13, 1.0, .012), fosco('#ffffff', .8), .004)
    noite_ = janela_ == '#ffd77a'
    for s in (-1, 1):
        for y in (3.4, 8.2):
            tube([(s * 1.95, y, 0), (s * 1.95, y, 3.1), (s * 1.45, y, 3.3)], .045, V('#2b2f4a', .5, .3, 0))
            ball((s * 1.40, y, 3.24), (.14, .14, .08), mat('#fff0c0', .4, 0, 0, glow=9 if noite_ else .6))
        arvore(s * 2.2, 5.6, .72)


def cafeteria():
    """Balcão de cafeteria, para conversa."""
    tabuas('#b5794a', '#a0683c')
    parede('#2f6f62')
    rodape('#24574d')
    box((0, 3.30, 4.55), (2.9, .10, 1.6), fosco('#23283f', .8), .05)
    for i in range(4):
        box((-.55, 3.24, 5.05 - i * .30), (1.2 - .15 * (i % 2), .02, .06), luz('#fff3dc', .8), .01)
        box((.98, 3.24, 5.05 - i * .30), (.36, .02, .06), luz('#ffc94d', .9), .01)
    box((0, 2.35, .62), (4.6, .9, 1.24), V('#e0a566', .5, .3, .05), .05)
    box((0, 2.30, 1.28), (4.8, 1.05, .12), V('#fff3dc', .3, .5, .05), .05)
    for i in range(11):
        box((-2.1 + i * .42, 1.88, .62), (.36, .04, 1.0), V('#c98a4f', .5, .3, .05), .02)
    box((-1.55, 2.4, 1.72), (1.0, .6, .76), V('#d3373f', .3, .6, .05), .10)
    puck((-1.55, 2.08, 1.86), .15, .08, V('#cfd3e6', .3, .6, 0, metal=.4), .02, (PI / 2, 0, 0))
    for i in range(3):
        poe(pecas.caneca(), .5 + i * .52, 2.25, 1.34, .16)
    prateleira(-2.3, 3.38, 3.4, 1.0, s=8)
    prateleira(2.3, 3.38, 3.4, 1.0, s=14)
    planta(2.55, 1.2, 1.1, '#ffc233')
    for x, c in ((-1.5, '#ffc233'), (0, '#ff6a55'), (1.5, '#ffc233')):
        lampada_teto(x, 1.9, 5.5, c)
        ponto((x, 1.7, 5.1), 60, '#ffd9a0', .5, (x, 2.3, 1))
    ponto((-4, -6, 7), 800, '#fff0d8', 4)
    ponto((5, -4, 5), 380, '#ffd0b0', 4)
    mundo('#c9b89a', .55)
    return 'interior'


def sala_aula():
    """Sala de aula com quadro grande."""
    tabuas('#d9a873', '#cc9860')
    parede('#ffe9c4')
    rodape('#d9a15c')
    box((0, 3.30, 3.7), (4.5, .10, 2.7), V('#b9713c', .5, .3, .05), .06)
    box((0, 3.24, 3.7), (4.2, .06, 2.4), fosco('#2f6b57', .9), .03)
    g = luz('#e9fff4', .7)
    for s in (-1, 1):
        tube([(-.05 + s * .35, 3.19, 4.35), (-.05 + s * .62, 3.19, 3.95), (-.05 + s * .35, 3.19, 3.55)], .025, g)
    cruz(-.05, 3.19, 3.93, .72, .05, g, .02)
    for i, (x, w) in enumerate(((-1.4, 1.0), (-1.4, .7), (1.35, 1.0), (1.35, .75))):
        box((x, 3.19, 4.45 - (i % 2) * .24), (w, .01, .035), g, .005)
    box((0, 3.16, 2.40), (3.0, .16, .06), V('#b9713c', .5, .3, .05), .02)
    mesa(-1.75, 2.1, 1.7, '#b9713c', .9)
    poe(pecas.globo(), -2.15, 2.1, .95, .28)
    for i, c in enumerate(('#ff6a55', '#3b82f6', '#ffc233')):
        box((-1.42, 2.1, 1.0 + i * .11), (.56 - i * .05, .38, .10), V(c, .5, .3, .05), .02)
    planta(2.4, 2.5, 1.35, '#7c5cff')
    box((2.35, 3.3, 5.7), (.7, .08, .7), V('#ffffff', .5, .3, .05), .3, seg=8)
    ponto((-4, -6, 7), 900, '#fff4e0', 4)
    ponto((5, -4, 5), 460, '#ffe0c0', 4)
    mundo('#ffeccf', .7)
    return 'interior'


def obra():
    """O muro sendo reconstruído (Neemias) e qualquer projeto em andamento."""
    chao('#e3c390', .95)
    rnd = random.Random(5)
    m = [fosco(c, .9) for c in ('#d9a873', '#cf9c66', '#e3b47f', '#c99660')]
    for j in range(9):
        for i in range(13):
            alt = 7 if abs(i - 6) > 3 else (5 if abs(i - 6) > 1 else 3)
            if j < alt - (1 if (i * 5) % 4 == 0 else 0):
                x = -5.4 + i * .9 + (.45 if j % 2 else 0)
                box((x, 5.2, .26 + j * .52), (.87, .8, .49), rnd.choice(m), .05, seg=2)
    a = fosco('#a8743f', .8)
    for x in (-2.6, -.95):
        tube([(x, 4.3, 0), (x, 4.3, 4.6)], .06, a)
    for z in (1.7, 3.2):
        box((-1.78, 4.35, z), (2.1, .55, .08), a, .02)
    for i in range(8):
        box((1.75, 4.45 - .02 * i, .32 + i * .42), (.60, .06, .06), a, .02)
    for s in (-1, 1):
        tube([(1.75 + s * .32, 4.2, 0), (1.75 + s * .32, 4.65, 3.7)], .045, a)
    for i, (x, y) in enumerate(((2.3, 2.6), (2.75, 2.7), (2.5, 2.65))):
        box((x, y, .16 + (i // 2) * .32), (.44, .3, .28), rnd.choice(m), .04)
    poe(pecas.martelo(), -2.2, 2.4, 0, .5)
    colina(0, 16, 14, 5, 3.6, '#cfa66c', 3)
    for x, z, e in ((-2.0, 6.7, .75), (2.0, 7.6, .9)):
        nuvem(x, 15, z, e * 1.3)
    sol(3.6, '#ffeac8')
    mundo('#ffe9cf', .8)
    return 'dia'


def fornalha():
    """Fogo por todos os lados."""
    chao('#4a2230', .8)
    r = fosco('#6a3440', .95)
    for j in range(16):
        for i in range(12):
            box((-5.2 + i * .95 + (.47 if j % 2 else 0), 5.0, .24 + j * .50), (.91, .6, .46), r, .05, seg=2)
    k = 0
    for y, n in ((3.8, 7), (2.7, 6)):
        for i in range(n):
            x = -3.0 + i * 6.0 / (n - 1)
            if abs(x) < .8 and y < 3:
                continue
            e = .85 + ((i * 7 + k) % 5) * .22
            for c, q, d, g in (('#ff3208', 1.0, 0, .45), ('#ff8412', .66, -.22, .75), ('#ffd23f', .38, -.36, 1.0)):
                o = shape(pecas._chama(0, q * e), mat(c, .5, 0, 0, glow=g), detail=4)
                o.location = (x, y + d, -.05)
            k += 3
    ponto((0, 3.0, 4), 700, '#ff9a4a', 3, (0, 4, 1))
    ponto((-4, -6, 5), 420, '#ffd0a0', 4)
    ponto((4, -5, 3), 300, '#ff8a5a', 4)
    mundo('#a8503a', .7)
    return 'interior'


TODOS = dict(estudio=estudio, quarto_dev=quarto_dev, escritorio=escritorio, datacenter=datacenter, igreja=igreja, campo=campo, deserto=deserto, monte=monte, praia=praia, tempestade=tempestade, noite=noite, aldeia=aldeia, palacio=palacio, caverna=caverna,
             circuito=circuito, nuvens=nuvens, espaco=espaco, cidade=cidade, cidade_noite=cidade_noite, cafeteria=cafeteria, sala_aula=sala_aula, obra=obra, fornalha=fornalha)
