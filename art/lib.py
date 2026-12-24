"""Shared Blender helpers for The Kingdom of Lost Things.
Everything visible in the game is generated from these scripts. No image-generating AI,
no downloaded models or textures: only geometry, noise, light and brush filters."""
import bpy, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, 'art', 'tex')
PREV = os.path.join(ROOT, 'art', 'preview')
ASSETS = os.path.join(ROOT, 'game', 'assets')
TAU = math.tau

def lin(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c):
    c = np.clip(np.asarray(c, float), 0, None)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def hexc(h):
    """hex string -> linear rgb"""
    h = h.lstrip('#')
    return lin([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)])
def mix(a, b, t):
    return np.asarray(a) * (1 - t) + np.asarray(b) * t

# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.use_denoising = True
    s.view_settings.view_transform = 'Standard'
    s.world = bpy.data.worlds.new('w')
    return s

def world_color(rgb, strength=1.0):
    w = bpy.context.scene.world
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    out = next((n for n in w.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = (*rgb, 1); bg.inputs[1].default_value = strength

def mesh_obj(name, verts, faces, colors=None, uvs=None, smooth=False, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if colors is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        c = np.ones((len(verts), 4), np.float32); c[:, :3] = colors
        a.data.foreach_set('color', c.ravel())
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if mat: me.materials.append(mat)
    return ob

def fast_mesh(name, verts, quads, colors=None, smooth=True, mat=None):
    """numpy-only path for big grids"""
    verts = np.asarray(verts, np.float32); quads = np.asarray(quads, np.int32)
    k = quads.shape[1]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.ravel())
    me.loops.add(quads.size); me.loops.foreach_set('vertex_index', quads.ravel())
    me.polygons.add(len(quads))
    me.polygons.foreach_set('loop_start', np.arange(0, quads.size, k, dtype=np.int32))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(quads), bool))
    me.update(calc_edges=True)
    if colors is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        c = np.ones((len(verts), 4), np.float32); c[:, :3] = colors
        a.data.foreach_set('color', c.ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    return ob

def vcol_material(name='vcol', translucent=0.0, rough=1.0):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree; nt.nodes.clear()
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(at.outputs['Color'], d.inputs['Color'])
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    last = d
    if translucent:
        t = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(at.outputs['Color'], t.inputs['Color'])
        mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = translucent
        nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); last = mx
    nt.links.new(last.outputs[0], out.inputs[0])
    return m

def sun(direction, color, strength, angle=0.1):
    """direction = the way the light travels"""
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.color = tuple(color); l.angle = angle
    o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(Vector(direction).normalized())
    return o

def render_to_array(path, w, h, samples=48, transparent=False):
    s = bpy.context.scene
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100
    s.cycles.samples = samples
    s.render.film_transparent = transparent
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    from PIL import Image
    return np.asarray(Image.open(path)).astype(np.float32) / 255

# ---------------------------------------------------------------- noise (all periodic)
def spectral(n, beta=2.0, lo=1, hi=None, seed=0, aniso=(1, 1)):
    """tileable noise made by shaping white noise in frequency space; 0..1"""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((n, n)))
    fy = np.fft.fftfreq(n, 1 / n)[:, None] * aniso[1]; fx = np.fft.fftfreq(n, 1 / n)[None] * aniso[0]
    k = np.hypot(fx, fy); k[0, 0] = 1
    a = k ** (-beta / 2); a[k < lo] = 0
    if hi: a = a * np.exp(-(k / hi) ** 4)
    a[0, 0] = 0
    z = np.real(np.fft.ifft2(f * a))
    z = (z - z.mean()) / (z.std() + 1e-9)
    return np.clip(z * .2 + .5, 0, 1)

def box(a, r):
    """wrapping box blur of radius r"""
    if r < 1: return a
    k = 2 * r + 1
    for ax in (0, 1):
        p = np.concatenate([np.take(a, range(-r - 1, 0), ax), a, np.take(a, range(0, r), ax)], ax).astype(np.float64)
        c = np.cumsum(p, ax)
        n = a.shape[ax]
        a = (np.take(c, range(k, k + n), ax) - np.take(c, range(0, n), ax)) / k
    return a

def kuwahara(img, r=4, sharp=8.0):
    """brush-stroke filter: each pixel takes the calmest of its neighbouring patches"""
    lum = img[..., :3] @ np.array([.3, .59, .11])
    m = box(img, r); l1 = box(lum, r); l2 = box(lum * lum, r)
    v = np.maximum(l2 - l1 * l1, 0)
    acc = 0; wsum = 0
    d = r
    offs = [(-d, -d), (-d, d), (d, -d), (d, d), (0, d), (0, -d), (d, 0), (-d, 0)]
    for oy, ox in offs:
        mv = np.roll(m, (oy, ox), (0, 1)); vv = np.roll(v, (oy, ox), (0, 1))
        w = 1.0 / (1e-5 + vv) ** (sharp / 4)
        acc = acc + mv * w[..., None]; wsum = wsum + w
    return acc / wsum[..., None]

def save_img(path, a, quality=90):
    from PIL import Image
    a8 = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    im = Image.fromarray(a8)
    if path.endswith('.webp'): im.save(path, quality=quality, method=6)
    else: im.save(path)

def down(a, k=2):
    h, w = a.shape[:2]
    return a.reshape(h // k, k, w // k, k, *a.shape[2:]).mean((1, 3))
