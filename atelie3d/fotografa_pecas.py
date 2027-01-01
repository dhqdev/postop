"""python fotografa_pecas.py <pasta> <altura> <amostras> [parte/total] [nomes...]: uma foto transparente por objeto.

`altura` é o tamanho, em pixels, de uma peça de 2 m (a medida da maioria). Só o retângulo da peça é fotografado; o .json diz
onde ficam o chão e o centro. `parte/total` divide o trabalho entre processos: 1/2 faz metade, 2/2 a outra.
"""
import json
import os
import sys
import time

import bichos
import kit
import pecas
import pecas_mais
from bpy_extras.object_utils import world_to_camera_view
from kit import bpy

pasta, altura, n, *resto = sys.argv[1:]
os.makedirs(pasta, exist_ok=True)
PXU = int(altura) / 2
parte = next((a for a in resto if '/' in a), '1/1')
TODAS = {**pecas.TODAS, **pecas_mais.TODAS, **bichos.TODAS}
nomes = [a for a in resto if '/' not in a] or list(TODAS)
i, t = map(int, parte.split('/'))
LADO, DIST = 4.6, 9.5       # metros que a câmera enxerga na distância da peça


def foto(nome):
    kit.reset()
    TODAS[nome]()
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    kit.studio(1.0, (0, 0, 1.0))
    cam = kit.camera((1.5, -9.2, 2.6), (0, 0, 1.08), 36 * DIST / LADO)
    s = bpy.context.scene
    if os.environ.get('LINHAS'):
        s.render.threads_mode, s.render.threads = 'FIXED', int(os.environ['LINHAS'])
    lado = round(LADO * PXU)
    s.render.resolution_x = s.render.resolution_y = lado
    bpy.context.view_layer.update()
    pts = []
    for o in objs:
        v = o.data.vertices
        for k in range(0, len(v), max(1, len(v) // 1500)):
            q = world_to_camera_view(s, cam, o.matrix_world @ v[k].co)
            pts.append((q.x * lado, (1 - q.y) * lado))
    f = 10
    x0, x1 = max(0, int(min(p[0] for p in pts)) - f), min(lado, int(max(p[0] for p in pts)) + f)
    y0, y1 = max(0, int(min(p[1] for p in pts)) - f), min(lado, int(max(p[1] for p in pts)) + f)
    r = s.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / lado, x1 / lado, 1 - y1 / lado, 1 - y0 / lado
    pe = world_to_camera_view(s, cam, kit.Vector((0, 0, 0)))
    kit.render(f'{pasta}/{nome}.png', lado, lado, int(n))
    json.dump({'x': x0, 'y': y0, 'w': x1 - x0, 'h': y1 - y0, 'pe': (pe.x * lado, (1 - pe.y) * lado), 'pxu': PXU}, open(f'{pasta}/{nome}.json', 'w'))


for nome in nomes[i - 1::t]:
    if os.path.exists(f'{pasta}/{nome}.json'):      # já fotografada: apague o .json para refazer
        continue
    t0 = time.time()
    try:
        foto(nome)
        print('ok', nome, round(time.time() - t0, 1), flush=True)
    except Exception as e:  # segue para a próxima e mostra qual falhou
        print('FALHOU', nome, type(e).__name__, e, flush=True)
