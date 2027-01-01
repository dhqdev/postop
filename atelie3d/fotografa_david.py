"""Fotografa o apresentador em 3D, em pedaços que o palco monta quadro a quadro.

python fotografa_david.py <pasta> [corpo:terno|corpo:moletom|corpo:camiseta|cabeca] [--rapido] [--so pose1,pose2]

Cada peça sai como PNG com fundo transparente e um .json com o lugar dela. `embala.py` transforma tudo em WebP.
"""
import json
import os
import sys

import kit
from kit import *  # noqa: F403

import corpo
import rosto
from bpy_extras.object_utils import world_to_camera_view

ESC = .94          # tamanho da cabeça, como no site
ALTO = Vector((0, -.04, 2.0))
PESCOCO = Vector((0, .02, 1.22))
PXU = 200          # pixels por unidade (a cabeça sai maior, em PXU_CABECA)
PXU_CABECA = 260
LARG, ALT = 5.8, 5.6   # o que a câmera vê, em unidades
MEIO = Vector((0, 0, .72))
GIROS = [-26, -17, -8.5, 0, 8.5, 17, 26]


def camera_fixa(pxu):
    dist = 20.0
    c = bpy.data.cameras.new('c')
    c.sensor_width = 36
    c.sensor_fit = 'HORIZONTAL'
    c.lens = 36 * dist / LARG
    o = bpy.data.objects.new('c', c)
    bpy.context.collection.objects.link(o)
    a = math.radians(3.2)
    o.location = MEIO + Vector((0, -math.cos(a), math.sin(a))) * dist
    o.rotation_euler = (MEIO - o.location).to_track_quat('-Z', 'Y').to_euler()
    s = bpy.context.scene
    s.camera = o
    s.render.resolution_x, s.render.resolution_y = round(LARG * pxu), round(ALT * pxu)
    return o


def px(cam, p):
    """Ponto do mundo -> pixel da foto inteira (origem em cima, à esquerda)."""
    s = bpy.context.scene
    q = world_to_camera_view(s, cam, Vector(p))
    return q.x * s.render.resolution_x, (1 - q.y) * s.render.resolution_y


def ajusta(amostras):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = amostras
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 5
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = .04
    s.render.film_transparent = True
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    s.render.image_settings.compression = 30
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    s.render.use_persistent_data = True


def fotografa(cam, objs, saida, extra=None, folga=10):
    """Fotografa só o retângulo onde as peças aparecem."""
    s = bpy.context.scene
    bpy.context.view_layer.update()
    W, H = s.render.resolution_x, s.render.resolution_y
    xs, ys = [], []
    for o in objs:
        m = o.matrix_world
        v = o.data.vertices
        passo = max(1, len(v) // 1500)
        for i in range(0, len(v), passo):
            x, y = px(cam, m @ v[i].co)
            xs.append(x)
            ys.append(y)
    x0, x1 = max(0, int(min(xs)) - folga), min(W, int(max(xs)) + folga)
    y0, y1 = max(0, int(min(ys)) - folga), min(H, int(max(ys)) + folga)
    r = s.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H
    r.filepath = saida + '.png'
    bpy.ops.render.render(write_still=True)
    json.dump({'x': x0, 'y': y0, 'w': x1 - x0, 'h': y1 - y0, **(extra or {})}, open(saida + '.json', 'w'))
    print('ok', os.path.basename(saida), x1 - x0, 'x', y1 - y0, flush=True)


def some(objs, camera_ve=True, existe=True):
    for o in objs:
        o.hide_render = not existe
        o.visible_camera = camera_ve


def cabeca_no_lugar():
    pecas = rosto.head()
    eixo = bpy.data.objects.new('pescoco', None)
    bpy.context.collection.objects.link(eixo)
    eixo.location = PESCOCO
    for o in pecas:
        prende(o, eixo)
    return pecas, eixo


def prende(o, eixo):
    o.data.transform(Matrix.Scale(ESC, 4))
    o.location = o.location * ESC + ALTO - PESCOCO
    o.parent = eixo


def main():
    pasta, *resto = sys.argv[1:]
    os.makedirs(pasta, exist_ok=True)
    rapido = '--rapido' in resto
    so = next((resto[i + 1].split(',') for i, a in enumerate(resto) if a == '--so'), None)
    alvo = next((a for a in resto if a.startswith(('corpo:', 'cabeca'))), 'corpo:terno')
    n = 12 if rapido else 40 if alvo == 'cabeca' else 16
    kit.reset()
    kit.studio(1.5, (0, .1, 1.0))
    pxu = PXU_CABECA if alvo == 'cabeca' else PXU
    cam = camera_fixa(pxu)
    ajusta(n)
    pecas, eixo = cabeca_no_lugar()
    b0 = rosto.boca('sorriso')
    prende(b0, eixo)
    if alvo == 'cabeca':
        tr = corpo.tronco('terno')
        some(tr, camera_ve=False)
        bocas = {'sorriso': b0}
        for f in rosto.BOCAS[1:]:
            bocas[f] = rosto.boca(f)
            prende(bocas[f], eixo)
        nome = {o.name: o for o in pecas}
        olho = {sd: [nome['david_eye_' + sd], nome['david_lid_' + sd], nome['david_under_' + sd]] for sd in 'lr'}
        sob = {sd: nome['david_brow_' + sd] for sd in 'lr'}
        zb = {sd: sob[sd].location.z for sd in 'lr'}

        def boca(q):
            for k, o in bocas.items():
                o.hide_render = k != q

        def olhar(q):
            (rx, rz), cima, baixo, (dz, inc) = rosto.OLHOS[q]
            for sd, s in (('l', -1), ('r', 1)):
                e, t, u = olho[sd]
                e.rotation_euler = (rx, 0, rz)
                t.rotation_euler = (cima, 0, 0)
                u.rotation_euler = (-baixo, 0, 0)
                sob[sd].location.z = zb[sd] + dz
                sob[sd].rotation_euler = (0, -s * inc, 0)
        json.dump({'pescoco': px(cam, PESCOCO), 'pxu': pxu, 'giros': GIROS, 'larg': LARG * pxu, 'alt': ALT * pxu}, open(f'{pasta}/cabeca_base.json', 'w'))
        for gi, g in enumerate(GIROS):
            if rapido and g not in (0, 17):
                continue
            eixo.rotation_euler = (0, 0, math.radians(g))
            boca('fechada')
            olhar('aberto')
            fotografa(cam, [*pecas, *bocas.values()], f'{pasta}/cabeca_{gi}')
            for q in rosto.BOCAS:
                boca(q)
                fotografa(cam, list(bocas.values()), f'{pasta}/boca_{gi}_{q}', folga=14)
            boca('fechada')
            for q in rosto.OLHOS:
                olhar(q)
                fotografa(cam, [*olho['l'], *olho['r'], *sob.values()], f'{pasta}/olhos_{gi}_{q}', folga=26)
            olhar('aberto')
        return
    roupa = alvo.split(':')[1]
    tr = corpo.tronco(roupa)
    some([*pecas, b0], camera_ve=False)
    pe, pesc = px(cam, (0, 0, corpo.CHAO)), px(cam, PESCOCO)
    json.dump({'pe': pe, 'pescoco': pesc, 'pxu': pxu, 'larg': LARG * pxu, 'alt': ALT * pxu, 'topo': px(cam, (0, 0, 3.05))}, open(f'{pasta}/base.json', 'w'))
    for pose, (_, _, ancora) in corpo.POSES.items():
        if so and pose not in so:
            continue
        passos = [(0, 1.0)] if pose == 'neutro' else [(0, .34), (1, .74), (2, 1.0)]
        if rapido:
            passos = passos[-1:]
        elif roupa != 'terno':      # as outras roupas têm só o meio e o fim do gesto
            passos = passos[-2:]
        for i, k in passos:
            if os.path.exists(f'{pasta}/{roupa}_{pose}_{i}.json'):
                continue
            br = corpo.bracos(pose, k, roupa)
            ex = {'mao': px(cam, ancora)} if ancora else {}
            fotografa(cam, [*tr, *br], f'{pasta}/{roupa}_{pose}_{i}', ex)
            for o in br:
                bpy.data.objects.remove(o)


main()
