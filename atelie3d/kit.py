"""Peças de montar: formas arredondadas, materiais e luz usados por todos os modelos.

Convenções: Z para cima, a frente dos modelos olha para -Y, chão em z = 0.
"""
import math

import bpy  # antes do bmesh, que só existe depois dele
import bmesh
from mathutils import Euler, Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

_mats = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def _linear(hexa):
    h = hexa.lstrip('#')
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb) + (1.0,)


def mat(color, rough=0.45, coat=0.25, sss=0.12, metal=0.0, glow=0.0, sheen=0.0):
    key = (color, rough, coat, sss, metal, glow, sheen)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(f'm{len(_mats)}')
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    c = _linear(color)
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.18
    b.inputs['Sheen Weight'].default_value = sheen
    # o glTF guarda só a cor do brilho de tecido, não o peso
    b.inputs['Sheen Tint'].default_value = (sheen, sheen, sheen, 1)
    if sss and not metal:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.9, 0.45, 0.3)
        b.inputs['Subsurface Scale'].default_value = 0.12
    if glow:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = glow
    m.diffuse_color = c
    _mats[key] = m
    return m


def painted(rough=0.5, coat=0.12, sss=0.3):
    """Material que usa a cor pintada em cada vértice por `paint`."""
    m = mat('#ffffff', rough, coat, sss + 1e-6)
    nodes = m.node_tree.nodes
    if not any(n.type == 'VERTEX_COLOR' for n in nodes):
        c = nodes.new('ShaderNodeVertexColor')
        c.layer_name = 'Cor'
        b = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
        m.node_tree.links.new(c.outputs['Color'], b.inputs['Base Color'])
    return m


def blend(a, b, t):
    """Mistura duas cores em hexadecimal; devolve hexadecimal."""
    t = min(1, max(0, t))
    x, y = (tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (a, b))
    return '#%02x%02x%02x' % tuple(round(i + (j - i) * t) for i, j in zip(x, y))


def paint(o, fn):
    """Pinta a peça: fn(ponto) devolve a cor em hexadecimal."""
    a = o.data.color_attributes.new('Cor', 'FLOAT_COLOR', 'POINT')
    for v in o.data.vertices:
        a.data[v.index].color = _linear(fn(v.co))
    return o


class Surface:
    """Consulta a superfície de uma peça pronta, para vestir outras em cima dela."""

    def __init__(self, o):
        me = o.data
        self.tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])

    def out(self, d, grow=0.0):
        """Ponto mais afastado na direção `d`, a partir da origem."""
        d = Vector(d).normalized()
        hit = self.tree.ray_cast(d * 6, -d)[0]
        return (hit if hit else d * .5) + d * grow

    def front(self, x, z, grow=0.0):
        """Ponto da frente (-Y) nas coordenadas x e z."""
        hit = self.tree.ray_cast(Vector((x, -6, z)), Vector((0, 1, 0)))[0]
        if not hit:
            hit = self.tree.find_nearest(Vector((x, -.4, z)))[0]
        return hit + Vector((0, -grow, 0))


def sheet(fn, material, nu=40, nv=12, thick=0.0, smooth=0):
    """Folha macia: fn(u, v), de 0 a 1, devolve o ponto no espaço."""
    bm = bmesh.new()
    grid = [[bm.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bm.normal_update()
    # a frente da folha olha para fora do modelo
    if sum(f.normal.dot(f.calc_center_median() * Vector((1, 1, 0))) for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new('sheet')
    bm.to_mesh(me)
    bm.free()
    o = _obj(me, material)
    if smooth:
        s = o.modifiers.new('s', 'SMOOTH')
        s.factor, s.iterations = .5, smooth
    if thick:
        t = o.modifiers.new('t', 'SOLIDIFY')
        t.thickness, t.offset = thick, 1
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.limit_method, b.angle_limit = thick * .45, 3, 'ANGLE', 1.0
    apply([o])
    return o


def drape(surface, fn, grow, material, nu=40, nv=12, thick=0.0, smooth=0):
    """Pano sobre a frente de uma peça: fn(u, v) devolve (x, z), e a superfície dá a profundidade."""
    return sheet(lambda u, v: surface.front(*fn(u, v), grow), material, nu, nv, thick, smooth)


def _obj(mesh, material, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, name='o'):
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    if material:
        mesh.materials.append(material)
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    return o


def ball(loc, size, material, rot=(0, 0, 0), detail=4):
    """Esfera ou elipsoide; `size` é o raio ou (rx, ry, rz)."""
    if isinstance(size, (int, float)):
        size = (size,) * 3
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new('ball')
    bm.to_mesh(me)
    bm.free()
    return _obj(me, material, loc, rot)


def shape(fn, material, loc=(0, 0, 0), rot=(0, 0, 0), detail=5, keep=None):
    """Esfera esculpida: fn(direção) devolve o ponto. `keep(direção)` recorta a casca."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    if keep:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co.normalized())], context='VERTS')
    for v in bm.verts:
        v.co = Vector(fn(v.co.normalized()))
    bm.normal_update()
    me = bpy.data.meshes.new('shape')
    bm.to_mesh(me)
    bm.free()
    return _obj(me, material, loc, rot)


def box(loc, size, material, radius=0.1, rot=(0, 0, 0), seg=5):
    """Caixa de cantos bem redondos."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    r = min(radius, min(size) * 0.499)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    me = bpy.data.meshes.new('box')
    bm.to_mesh(me)
    bm.free()
    o = _obj(me, material, loc, rot)
    _weighted(o)
    return o


def _weighted(o):
    m = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    m.keep_sharp = False


def lathe(profile, material, loc=(0, 0, 0), rot=(0, 0, 0), steps=64):
    """Gira um perfil [(raio, z), ...] em volta do eixo Z."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-5:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z))
                          for a in (2 * math.pi * i / steps for i in range(steps))])
    for a, b in zip(rings, rings[1:]):
        for i in range(steps):
            j = (i + 1) % steps
            if len(a) == 1 and len(b) > 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1 and len(a) > 1:
                bm.faces.new((a[i], a[j], b[0]))
            elif len(a) > 1:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('lathe')
    bm.to_mesh(me)
    bm.free()
    return _obj(me, material, loc, rot)


def puck(loc, r, h, material, radius=0.08, rot=(0, 0, 0), steps=64):
    """Cilindro de borda redonda, com o centro em `loc`."""
    k = min(radius, r * 0.99, h / 2)
    prof = [(0, -h / 2)]
    n = 7
    for i in range(n + 1):
        a = -math.pi / 2 + (math.pi / 2) * i / n
        prof.append((r - k + k * math.cos(a), -h / 2 + k + k * math.sin(a)))
    for i in range(n + 1):
        a = (math.pi / 2) * i / n
        prof.append((r - k + k * math.cos(a), h / 2 - k + k * math.sin(a)))
    prof.append((0, h / 2))
    return lathe(prof, material, loc, rot, steps)


def ring(loc, r, thick, material, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=72, minor_segments=20,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def tube(points, r, material, radii=None, res=10):
    """Tubo macio passando pelos pontos, com pontas redondas. `radii` afina cada ponto."""
    cu = bpy.data.curves.new('tube', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 6
    cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, points)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.radius = radii[i] if radii else 1
    o = bpy.data.objects.new('tube', cu)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    me.materials.clear()
    t = _obj(me, material)
    caps = [ball(points[i], r * (radii[i] if radii else 1), material, detail=3) for i in (0, -1)]
    return join([t, *caps])


def extrude(outline, depth, material, bevel=0.05, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Placa a partir de um contorno (x, z), com a frente em -Y."""
    cu = bpy.data.curves.new('ex', 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    cu.extrude = max(depth / 2 - bevel, 0.001)
    cu.bevel_depth = bevel
    cu.bevel_resolution = 5
    for path in (outline if isinstance(outline[0][0], (list, tuple)) else [outline]):
        sp = cu.splines.new('POLY')
        sp.points.add(len(path) - 1)
        for p, (x, z) in zip(sp.points, path):
            p.co = (x, z, 0, 1)
        sp.use_cyclic_u = True
    return _from_curve(cu, material, loc, rot)


def rounded(points, r, n=6):
    """Arredonda as quinas de um contorno."""
    out = []
    pts = [Vector(p) for p in points]
    for i, p in enumerate(pts):
        a, b = pts[i - 1] - p, pts[(i + 1) % len(pts)] - p
        k = min(r, a.length * .45, b.length * .45)
        s, e = p + a.normalized() * k, p + b.normalized() * k
        for j in range(n + 1):
            t = j / n
            q = s * (1 - t) ** 2 + p * 2 * t * (1 - t) + e * t * t
            out.append((q.x, q.y))
    return out


def _from_curve(cu, material, loc, rot):
    o = bpy.data.objects.new('ex', cu)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    me.materials.clear()
    me.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    t = _obj(me, material, loc, rot, smooth=False)
    soften(t)
    return t


def text(body, size, depth, material, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.01):
    cu = bpy.data.curves.new('tx', 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = depth / 2
    cu.bevel_depth = bevel
    cu.offset = size * 0.025
    return _from_curve(cu, material, loc, rot)


def soften(o, angle=40):
    """Sombreado liso, menos nas quinas de verdade."""
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))


def join(objs, name=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    apply(objs)
    bpy.ops.object.join()
    o = bpy.context.object
    if name:
        o.name = name
    return o


def apply(objs):
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for m in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.context.view_layer.update()
        o.data.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            o.data.flip_normals()
        o.parent = None
        o.matrix_world = Matrix.Identity(4)


def melt(objs, voxel=0.045, smooth=8, material=None):
    """Funde as peças numa só, como massinha."""
    material = material or objs[0].data.materials[0]
    o = join(objs)
    m = o.modifiers.new('r', 'REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = voxel
    m.use_smooth_shade = True
    s = o.modifiers.new('s', 'SMOOTH')
    s.factor = 0.5
    s.iterations = smooth
    apply([o])
    o.data.materials.clear()
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
        p.material_index = 0
    return o


def pivot(o, at):
    """Muda o ponto em torno do qual a peça gira, sem tirar a peça do lugar."""
    at = Vector(at)
    o.data.transform(Matrix.Translation(-at))
    o.location = at
    return o


def part(objs, name, at, inside=None):
    """Junta as peças em uma parte que se mexe no site, girando em torno de `at`.

    `inside` é o nome da parte em que ela vai presa (os olhos vão junto com a cabeça).
    """
    o = pivot(join(list(objs)), at)
    o.name = name
    o['part'], o['inside'] = name, inside or ''
    return o


# --- rosto -----------------------------------------------------------------

INK = '#17131f'


def eye(loc, r, tall=1.25, look=(0, 0), depth=0.45, yaw=0):
    """Olho de vinil: oval preto brilhante com dois reflexos."""
    ink = mat(INK, 0.12, 1.0, 0)
    white = mat('#ffffff', 0.3, 0, 0, glow=0.9)
    parts = [
        ball((0, 0, 0), (r, r * depth, r * tall), ink),
        ball((-r * .32 + look[0], -r * depth * .82, r * .48 + look[1]), (r * .3, r * .16, r * .34), white, detail=3),
        ball((r * .3 + look[0], -r * depth * .84, -r * .42 + look[1]), (r * .15, r * .1, r * .16), white, detail=3),
    ]
    o = join(parts, 'eye')
    o.data.transform(Matrix.Rotation(yaw, 4, 'Z'))
    o.location = loc
    return o


def eyes(specs, inside=None):
    """Os dois olhos como partes, para piscar. Cada item: (peças, centro)."""
    return [part(objs, 'eye_' + side, at, inside) for side, (objs, at) in zip('lr', specs)]


def smile(loc, w, r, material=None, curve=0.35, tilt=0.0, bow=0.0):
    """Sorriso; `bow` acompanha a curva do rosto."""
    material = material or mat(INK, 0.3, 0.4, 0)
    pts = []
    for i in range(7):
        t = i / 6 * 2 - 1
        pts.append((loc[0] + t * w, loc[1] + bow * t * t, loc[2] + curve * w * (t * t) + tilt * t))
    return tube(pts, r, material)


def cheek(loc, r, color='#ff8fa3', yaw=0):
    return ball(loc, (r, r * .28, r * .68), mat(color, 0.7, 0, 0.2), rot=(0, 0, yaw), detail=3)


# --- luz, câmera e render ----------------------------------------------------

def _area(loc, target, size, power, color):
    li = bpy.data.lights.new('a', 'AREA')
    li.shape = 'DISK'
    li.size = size
    li.energy = power
    li.color = _linear(color)[:3]
    o = bpy.data.objects.new('a', li)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def studio(scale=1.0, target=(0, 0, 1)):
    """Luz de estúdio: uma principal quente, um preenchimento lilás e dois contornos."""
    s = scale
    t = Vector(target)
    k = s * s
    _area(t + Vector((-3.2, -4.2, 4.6)) * s, t, 3.2 * s, 520 * k, '#fff1df')
    _area(t + Vector((4.6, -3.0, 1.4)) * s, t, 4.0 * s, 170 * k, '#c9b8ff')
    _area(t + Vector((3.4, 3.8, 3.8)) * s, t, 2.2 * s, 420 * k, '#ffffff')
    _area(t + Vector((-4.0, 3.2, 2.0)) * s, t, 2.0 * s, 240 * k, '#d6c6ff')
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = _linear('#cfc8e6')
    bg.inputs[1].default_value = 0.55


def camera(loc, target, lens=70, shift=(0, 0)):
    c = bpy.data.cameras.new('c')
    c.lens = lens
    c.shift_x, c.shift_y = shift
    o = bpy.data.objects.new('c', c)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o


def frame(cam, objs, ratio, side=.05, top=.02, bottom=.08):
    """Aproxima a lente até as peças encherem a imagem, com margens em fração da largura."""
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    pts = [inv @ (o.matrix_world @ v.co) for o in objs for v in o.data.vertices]
    xs = [p.x / -p.z for p in pts]
    ys = [p.y / -p.z for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    wide = max(w / (1 - 2 * side), h / (ratio - top - bottom))
    cam.data.sensor_width = 36
    cam.data.lens = 36 / wide
    cam.data.shift_x = (max(xs) + min(xs)) / 2 / wide
    # a base fica sempre na mesma altura da imagem
    cam.data.shift_y = min(ys) / wide - bottom + ratio / 2


def ground(shadow=True, z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, z))
    o = bpy.context.object
    o.is_shadow_catcher = shadow
    return o


def render(path, w, h, samples=96):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.03
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.film_transparent = True
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


__all__ = [n for n in dir() if not n.startswith('_')] + ['Vector', 'Matrix', 'Euler', 'noise', 'math']
