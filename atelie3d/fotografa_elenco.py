"""python fotografa_elenco.py <pasta> [parte/total] [--rapido] [--fichas] [--mascotes] [nomes...]: cada personagem em 4 poses e 4 caras.

Sai uma foto por pose e, por cima dela, um remendo pequeno com o rosto de cada cara.
--fichas: só atualiza a descrição de cada um (sexo, pele, cabelo, roupa, lugar da mão), sem fotografar de novo.
--mascotes: fotografa os objetos com rosto (mascotes.py) em vez das pessoas; saem como mascote_<nome>.
"""
import json
import os
import sys

import kit
from kit import *  # noqa: F403

import elenco
import mascotes
from bpy_extras.object_utils import world_to_camera_view

PXU, LARG, ALT, MEIO = int(os.environ.get('PXU', 190)), 3.7, 3.5, Vector((0, 0, 1.55))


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
    if '--fichas' in resto and '--mascotes' in resto:
        for nome in mascotes.TODOS:
            f = f'{pasta}/mascote_{nome}.base.json'
            if os.path.isfile(f):
                kit.reset()
                with open(f) as a:
                    b = json.load(a)
                b['mao'] = {k: [round(q, 2) for q in v] for k, v in mascotes.Mascote(nome).mao().items()}
                with open(f, 'w') as a:
                    json.dump(b, a)
        return
    if '--fichas' in resto:
        for nome in elenco.ELENCO:
            f = f'{pasta}/{nome}.base.json'
            if os.path.isfile(f):
                with open(f) as a:
                    b = json.load(a)
                b['ficha'] = elenco.ficha(nome)
                b['mao'], b['tem'] = {k: [round(q, 2) for q in v] for k, v in elenco.mao(nome).items()}, elenco.tem(nome)
                with open(f, 'w') as a:
                    json.dump(b, a)
        return
    bichos = '--mascotes' in resto
    resto = [a for a in resto if not a.startswith('--')]
    parte = next((a for a in resto if '/' in a), '1/1')
    i, t = map(int, parte.split('/'))
    nomes = [a for a in resto if '/' not in a] or list(mascotes.TODOS if bichos else elenco.ELENCO)
    n = 6 if rapido else 16
    for nome in nomes[i - 1::t]:
        try:
            kit.reset()
            if bichos:
                masc = mascotes.Mascote(nome)
                fixo, topo, esc, ficha, mao, na_mao = masc.corpo, masc.topo(), .92, [], masc.mao(), []
                faz_bracos, faz_rosto, arq = masc.bracos, masc.rosto, f'{pasta}/mascote_{nome}'
            else:
                r, cab, fixo, forma = elenco.boneco(nome)
                topo, esc, ficha, arq = round(forma.topo(), 3), r.get('esc', 1), elenco.ficha(nome), f'{pasta}/{nome}'
                mao, na_mao = elenco.mao(nome), elenco.tem(nome)
                faz_bracos = lambda p, r=r, forma=forma: forma.aplica(elenco.bracos(r, p, forma), False)  # noqa: E731
                faz_rosto = lambda c, cab=cab, forma=forma: forma.aplica(cab.rosto(c), True)  # noqa: E731
            kit.studio(1.0, (0, 0, 1.0))
            cam = camera_fixa()
            s = bpy.context.scene
            if os.environ.get('LINHAS'):
                s.render.threads_mode, s.render.threads = 'FIXED', int(os.environ['LINHAS'])
            bpy.context.view_layer.update()
            W, H = s.render.resolution_x, s.render.resolution_y
            pe = world_to_camera_view(s, cam, Vector((0, 0, 0)))
            json.dump({'pe': (pe.x * W, (1 - pe.y) * H), 'pxu': PXU, 'larg': W, 'alt': H, 'esc': esc, 'topo': topo, 'ficha': ficha, 'mao': {k: [round(q, 2) for q in v] for k, v in mao.items()}, 'tem': na_mao}, open(arq + '.base.json', 'w'))
            for pose in elenco.POSES if not rapido else ('gesto',):
                br = faz_bracos(pose)
                for cara in elenco.CARAS if not rapido else ('normal',):
                    f = faz_rosto(cara)
                    fotografa(cam, [*fixo, *br, *f] if cara == 'normal' else f, f'{arq}.{pose}' + ('' if cara == 'normal' else '.' + cara), n, 8 if cara == 'normal' else 16)
                    for o in f:
                        bpy.data.objects.remove(o)
                for o in br:
                    bpy.data.objects.remove(o)
            print('ok', nome, flush=True)
        except Exception as e:
            import traceback
            print('FALHOU', nome, type(e).__name__, e, traceback.format_exc()[-700:], flush=True)


if __name__ == '__main__':
    main()
