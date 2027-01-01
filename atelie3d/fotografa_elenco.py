"""python fotografa_elenco.py <pasta> [parte/total] [--rapido] [--fichas] [nomes...]: cada personagem em 4 poses e 4 caras.

Sai uma foto por pose e, por cima dela, um remendo pequeno com o rosto de cada cara.
--fichas: só atualiza a descrição de cada um (sexo, pele, cabelo, roupa), sem fotografar de novo.
"""
import json
import os
import sys

import kit
from kit import *  # noqa: F403

import elenco
from bpy_extras.object_utils import world_to_camera_view

PXU, LARG, ALT, MEIO = int(os.environ.get('PXU', 190)), 3.0, 2.9, Vector((0, 0, 1.12))


def camera_fixa():
    dist, c = 18.0, bpy.data.cameras.new('c')
    c.sensor_width, c.sensor_fit, c.lens = 36, 'HORIZONTAL', 36 * dist / LARG
    o = bpy.data.objects.new('c', c)
    bpy.context.collection.objects.link(o)
    a, g = math.radians(5), math.radians(9)
    o.location = MEIO + Vector((math.sin(g) * math.cos(a), -math.cos(g) * math.cos(a), math.sin(a))) * dist
    o.rotation_euler = (MEIO - o.location).to_track_quat('-Z', 'Y').to_euler()
    s = bpy.context.scene
    s.camera = o
    s.render.resolution_x, s.render.resolution_y = round(LARG * PXU), round(ALT * PXU)
    return o


def fotografa(cam, objs, saida, n, folga=8):
    s = bpy.context.scene
    bpy.context.view_layer.update()
    W, H = s.render.resolution_x, s.render.resolution_y
    pts = []
    for o in objs:
        v = o.data.vertices
        for i in range(0, len(v), max(1, len(v) // 1200)):
            q = world_to_camera_view(s, cam, o.matrix_world @ v[i].co)
            pts.append((q.x * W, (1 - q.y) * H))
    x0, x1 = max(0, int(min(p[0] for p in pts)) - folga), min(W, int(max(p[0] for p in pts)) + folga)
    y0, y1 = max(0, int(min(p[1] for p in pts)) - folga), min(H, int(max(p[1] for p in pts)) + folga)
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.samples, c.use_denoising, c.max_bounces, c.use_adaptive_sampling, c.adaptive_threshold = n, True, 5, True, .04
    r = s.render
    r.film_transparent, r.use_persistent_data = True, True
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGBA'
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H
    r.filepath = saida + '.png'
    bpy.ops.render.render(write_still=True)
    json.dump({'x': x0, 'y': y0, 'w': x1 - x0, 'h': y1 - y0}, open(saida + '.json', 'w'))


def main():
    pasta, *resto = sys.argv[1:]
    os.makedirs(pasta, exist_ok=True)
    rapido = '--rapido' in resto
    if '--fichas' in resto:
        for nome in elenco.ELENCO:
            f = f'{pasta}/{nome}.base.json'
            if os.path.isfile(f):
                with open(f) as a:
                    b = json.load(a)
                b['ficha'] = elenco.ficha(nome)
                with open(f, 'w') as a:
                    json.dump(b, a)
        return
    resto = [a for a in resto if a != '--rapido']
    parte = next((a for a in resto if '/' in a), '1/1')
    i, t = map(int, parte.split('/'))
    nomes = [a for a in resto if '/' not in a] or list(elenco.ELENCO)
    n = 6 if rapido else 16
    for nome in nomes[i - 1::t]:
        try:
            kit.reset()
            r, cab, fixo = elenco.boneco(nome)
            kit.studio(1.0, (0, 0, 1.0))
            cam = camera_fixa()
            s = bpy.context.scene
            if os.environ.get('LINHAS'):
                s.render.threads_mode, s.render.threads = 'FIXED', int(os.environ['LINHAS'])
            bpy.context.view_layer.update()
            W, H = s.render.resolution_x, s.render.resolution_y
            pe = world_to_camera_view(s, cam, Vector((0, 0, 0)))
            json.dump({'pe': (pe.x * W, (1 - pe.y) * H), 'pxu': PXU, 'larg': W, 'alt': H, 'esc': r.get('esc', 1), 'ficha': elenco.ficha(nome)}, open(f'{pasta}/{nome}.base.json', 'w'))
            for pose in elenco.POSES if not rapido else ('gesto',):
                br = elenco.bracos(r, pose)
                for cara in elenco.CARAS if not rapido else ('normal',):
                    f = cab.rosto(cara)
                    fotografa(cam, [*fixo, *br, *f] if cara == 'normal' else f, f'{pasta}/{nome}.{pose}' + ('' if cara == 'normal' else '.' + cara), n, 8 if cara == 'normal' else 16)
                    for o in f:
                        bpy.data.objects.remove(o)
                for o in br:
                    bpy.data.objects.remove(o)
            print('ok', nome, flush=True)
        except Exception as e:
            import traceback
            print('FALHOU', nome, type(e).__name__, e, traceback.format_exc()[-700:], flush=True)


main()
