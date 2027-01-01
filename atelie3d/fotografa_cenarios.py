"""python fotografa_cenarios.py <pasta> <altura> <amostras> [parte/total] [nomes...]: os cenários 9:16, já com o céu pintado."""
import os
import sys
import time

import kit
import numpy as np
from kit import bpy, math
from PIL import Image, ImageFilter

import cenarios
from bpy_extras.object_utils import world_to_camera_view

pasta, alt, n, *resto = sys.argv[1:]
os.makedirs(pasta, exist_ok=True)
H = int(alt)
W = round(H * 9 / 16)
parte = next((a for a in resto if '/' in a), '1/1')
i, t = map(int, parte.split('/'))
nomes = [a for a in resto if '/' not in a] or list(cenarios.TODOS)
QUADRO, DIST, ALTURA = 7.7, 14.0, 2.4      # metros de altura na linha dos pés; distância e altura da câmera


def camera():
    c = bpy.data.cameras.new('c')
    c.sensor_fit, c.sensor_height, c.lens = 'VERTICAL', 24, 24 * DIST / QUADRO
    c.shift_y = (QUADRO * .20 - ALTURA) / QUADRO
    o = bpy.data.objects.new('c', c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = (0, -DIST, ALTURA), (math.pi / 2, 0, 0)
    bpy.context.scene.camera = o
    return o


def ceu(nome):
    cores = [np.array([int(h[k:k + 2], 16) for k in (1, 3, 5)], float) for h in cenarios.CEUS[nome]]
    y = np.linspace(0, 1, H)[:, None]
    m = np.where(y < .38, cores[0] + (cores[1] - cores[0]) * (y / .38), cores[1] + (cores[2] - cores[1]) * np.clip((y - .38) / .30, 0, 1))
    im = Image.fromarray(np.repeat(m[:, None, :], W, 1).clip(0, 255).astype('uint8'), 'RGB')
    if nome in ('noite', 'espaco'):
        r = np.random.default_rng(3)
        est = Image.new('L', (W, H))
        px = est.load()
        for _ in range(420):
            x, yy = int(r.integers(0, W)), int((r.random() ** 1.3) * H * .66)
            px[x, yy] = int(r.integers(90, 255))
        brilho = est.filter(ImageFilter.GaussianBlur(H / 1400)).point(lambda v: min(255, v * 5))
        im.paste((255, 250, 235), (0, 0), brilho)
    return im


for nome in nomes[i - 1::t]:
    t0 = time.time()
    try:
        kit.reset()
        c = cenarios.TODOS[nome]()
        cam = camera()
        s = bpy.context.scene
        if os.environ.get('LINHAS'):
            s.render.threads_mode, s.render.threads = 'FIXED', int(os.environ['LINHAS'])
        s.render.resolution_x, s.render.resolution_y = W, H
        bpy.context.view_layer.update()
        q = world_to_camera_view(s, cam, kit.Vector((0, 0, 0)))
        kit.render(f'{pasta}/{nome}.cru.png', W, H, int(n))
        im = Image.open(f'{pasta}/{nome}.cru.png').convert('RGBA')
        f = ceu(c).convert('RGBA')
        f.alpha_composite(im)
        f.convert('RGB').save(f'{pasta}/{nome}.png')
        os.remove(f'{pasta}/{nome}.cru.png')
        print('ok', nome, round(time.time() - t0, 1), 'pés em', round(1 - q.y, 3), flush=True)
    except Exception as e:
        import traceback
        print('FALHOU', nome, type(e).__name__, e, traceback.format_exc()[-600:], flush=True)
