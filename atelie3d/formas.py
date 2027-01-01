"""Formas dos bonecos: entorta corpo e cabeça já montados, para cada um ter a sua silhueta.

Os corpos (varapau, barril, armario...) e os rostos (longo, quadrado...) são os mesmos do motor de papel: `node exporta_formas.js` grava em formas.json.
"""
import json
import math
from pathlib import Path

from mathutils import Vector

DADOS = json.loads((Path(__file__).parent / 'formas.json').read_text())
L0 = [46.5, 41.5, 39.5, 36, 33, 20]          # meia-largura de fábrica no papel: barra, quadril, cintura, peito, ombro, gola
ZL = [.05, .40, .60, .76, .90, 1.03]         # as mesmas alturas no boneco
ZC, UN = 1.46, .008                          # meio da cabeça; uma unidade do papel vale isto aqui


def lim(v, a=0.0, b=1.0):
    return min(b, max(a, v))


def _linha(X, Y):
    """Curva suave que passa pelos pontos (para a largura não fazer quina)."""
    n = len(X)
    m = [0 if i in (0, n - 1) else (Y[i + 1] - Y[i - 1]) / (X[i + 1] - X[i - 1]) for i in range(n)]

    def f(v):
        if v <= X[0]:
            return Y[0]
        if v >= X[-1]:
            return Y[-1]
        i = next(k for k in range(n - 1) if v <= X[k + 1])
        h = X[i + 1] - X[i]
        t = (v - X[i]) / h
        return (2 * t**3 - 3 * t**2 + 1) * Y[i] + (t**3 - 2 * t**2 + t) * h * m[i] + (-2 * t**3 + 3 * t**2) * Y[i + 1] + (t**3 - t**2) * h * m[i + 1]
    return f


def _reta(X, Y):
    def f(v):
        i = 0
        while i < len(X) - 2 and v > X[i + 1]:
            i += 1
        return Y[i] + (Y[i + 1] - Y[i]) * (v - X[i]) / (X[i + 1] - X[i])
    return f


class Forma:
    def __init__(self, nome, raio, moderno):
        q = DADOS['quem'].get(nome, {})
        self.q = q
        f = {'perna': 52, 'tronco': 61, 'pesc': 0, 'cab': 1, 'L': L0, 'braco': 1, 'cai': 0, **DADOS['corpo'].get(q.get('corpo'), {})}
        c = {'nt': 2, 'nb': 2, 'a': 0, 'sx': 1, 'st': 1, 'sb': 1, **DADOS['rosto'].get(q.get('rosto'), {})}
        self.f, self.c, self.raio, self.moderno = f, c, raio, moderno
        perna, tronco = .40 * f['perna'] / 52, .50 * f['tronco'] / 61
        omb, pesc = perna + tronco, max(-.06, f['pesc'] * UN)
        self.cab = f['cab'] * .93            # no 3D a cabeça de fábrica já é grande demais
        self.N = omb + .16 + pesc
        self.Z = _reta([0, .10, .40, .90, 1.0, 1.06, 2.0], [0, .10, perna, omb, omb + .10, self.N, self.N + .94])
        self.K = _linha(ZL, [a / b for a, b in zip(f['L'], L0)])
        self.C = self.N + .40 * self.cab * (.35 + .65 * c['sb']) - f['cai'] * UN
        self.kb = f['braco'] ** .8

    def corpo(self, p):
        """Um ponto do corpo ou dos braços."""
        k, h = self.K(p.z), self.raio(min(1.05, max(.05, p.z)))
        a = abs(p.x)
        x = a * k if a <= h else h * k + (a - h) * self.kb
        prof = 1 + (k - 1) * .8
        return Vector((math.copysign(x, p.x), p.y * prof, self.Z(p.z)))

    def cabeca(self, p):
        """Um ponto da cabeça, do cabelo ou do chapéu (medido a partir do chão)."""
        c, d = self.c, p - Vector((0, 0, ZC))
        u, v = d.x / .52, -(d.z + .02) / .50        # v cresce para baixo, como no papel
        r = math.hypot(u, v)
        if r < 1e-4:
            q, v2 = 1, 0
        else:
            a, b, n = abs(u) / r, abs(v) / r, c['nt'] if v < 0 else c['nb']
            q = (a**n + b**n) ** (-1 / n)
            q += (1 - q) * lim((r - 1.25) / 1.1) * .8
            v2 = 1 - .75 * lim((v - 1) / 1.3) if v > 1 else max(v, -.8 + .35 * lim((-v - .8) / .8))
        sx = c['sx'] * (1 + c['a'] * v2)
        x = d.x * q * sx
        z = -.02 + (d.z + .02) * q * (c['st'] if v < 0 else c['sb'])
        y = d.y * (1 + (c['sx'] - 1) * .45) * (1 + (q - 1) * .5)
        return Vector((x, y, z)) * self.cab + Vector((0, 0, self.C))

    def frente(self, z):
        """Até onde a barriga vem para a frente, na altura z (já entortada)."""
        if z > self.Z(1.0):
            return 0
        lo, hi = 0.0, 1.06
        for _ in range(14):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if self.Z(m) < z else (lo, m)
        return self.raio(max(.05, lo)) * .84 * (1 + (self.K(lo) - 1) * .8)

    def topo(self):
        return self.C + .50 * self.cab * self.c['st']

    def item(self, objs, mao, alto):
        """O que está na mão vai junto com ela, sem entortar; cajado e lança ficam do tamanho da pessoa."""
        import bpy
        bpy.context.view_layer.update()
        novo, k = self.corpo(Vector(mao)), (self.C + .5) / 1.96 if alto else 1
        for o in objs:
            m = o.matrix_world.copy()
            for v in o.data.vertices:
                p = m @ v.co
                v.co = Vector((novo.x + p.x - mao[0], novo.y + p.y - mao[1], p.z * k if alto else novo.z + p.z - mao[2]))
            o.matrix_world.identity()
            o.location, o.rotation_euler, o.scale, o.parent = (0, 0, 0), (0, 0, 0), (1, 1, 1), None
            o.data.update()
            o['pronto'] = 1
        return objs

    def aplica(self, objs, cabeca):
        import bpy
        bpy.context.view_layer.update()
        for o in objs:
            if o.get('pronto'):
                continue
            m = o.matrix_world.copy()
            me = o.data
            if cabeca and o.name.startswith('eye'):       # o olho só anda e muda de tamanho, sem esticar
                meio = sum(((m @ v.co) for v in me.vertices), Vector()) / len(me.vertices)
                novo, k = self.cabeca(meio), self.cab * (.5 + .5 * min(1.1, self.c['sx']))
                for v in me.vertices:
                    v.co = novo + (m @ v.co - meio) * k
            else:
                f, ok = self.cabeca if cabeca else self.corpo, None
                for v in me.vertices:                     # pontas de pano muito finas às vezes nascem sem lugar: ficam no vizinho
                    p = m @ v.co
                    ok = f(p) if p.length < 99 else ok or Vector((0, 0, self.N))
                    v.co = ok
                if cabeca:                                # barba e cabelo compridos passam por fora do peito
                    fora = 0
                    for v in me.vertices:
                        if v.co.y < 0 and v.co.z < self.N - .05 and abs(v.co.x) < .35:
                            fora = max(fora, self.frente(v.co.z) * math.sqrt(max(0, 1 - (v.co.x / (self.raio(.8) * self.K(.8))) ** 2)) + .03 + v.co.y + .10)
                    if fora > 0:
                        for v in me.vertices:
                            if v.co.y < .1:
                                v.co.y -= fora * lim((self.N + .12 - v.co.z) / .25)
            o.matrix_world.identity()
            o.location, o.rotation_euler, o.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
            o.parent = None
            me.update()
        bpy.context.view_layer.update()
        return objs
