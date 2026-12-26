"""Puts the dragon together in Blender: a material with its own pictures for every stuff, light, camera. python canh.py <parts dir> <pictures dir> <out .blend or -> <png prefix or -> <size> <samples> <views>"""
import sys, math, bpy, numpy as np; from mathutils import Vector
D, PIC, blend, png, size, spp, views = sys.argv[1:8]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
STRONG = dict(da=.7, vay=.7, vang=.7, sung=.6, mang=.8, vuot=.5, rang=.4, mieng=.8, mat=.1); SHINE = dict(mang=.10, mat=1.6)
def material(n):
    m = bpy.data.materials.new('M_' + n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; L = t.links.new
    def pic(k, data): e = t.nodes.new('ShaderNodeTexImage'); e.image = bpy.data.images.load('%s/%s_%s.png' % (PIC, n, k), check_existing=True); e.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return e.outputs['Color']
    c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Color'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L(pic('mau', 0), x.inputs[6]); L(c.outputs['Color'], x.inputs[7]); L(x.outputs[2], b.inputs['Base Color']); L(pic('nham', 1), b.inputs['Roughness']); k = t.nodes.new('ShaderNodeNormalMap'); k.uv_map = 'UVMap'; k.inputs['Strength'].default_value = STRONG[n]; L(pic('noi', 1), k.inputs['Color']); L(k.outputs['Normal'], b.inputs['Normal'])
    if n in SHINE: L(pic('sang', 0), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = SHINE[n]
    m.use_backface_culling = n != 'mang'; return m
MATS = {n: material(n) for n in STRONG}; ROOT = bpy.data.objects.new('RongBaSung', None); sc.collection.objects.link(ROOT)
def thing(name, d, uv, col, slots, which=None):
    v, f = d['v'], d['f'].astype('i4'); me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f4').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, 'i4')); [me.materials.append(MATS[s]) for s in slots]
    if which is not None: me.polygons.foreach_set('material_index', which.astype('i4'))
    u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', (uv if len(uv) == f.size else uv[f.ravel()]).astype('f4').ravel()); c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); col = np.broadcast_to(np.asarray(col, float), (len(v), 3)) if np.ndim(col) < 2 else col; c.data.foreach_set('color', np.concatenate([np.clip(col, 0, 4), np.ones((len(v), 1))], 1).astype('f4').ravel()); me.update(); me.validate(); me.shade_smooth()
    if 'n' in d and name not in ('Than', 'Dau', 'Canh'): me.normals_split_custom_set_from_vertices((d['n'] / (np.linalg.norm(d['n'], axis=1, keepdims=True) + 1e-9)).astype('f4'))
    o = bpy.data.objects.new(name, me); o.parent = ROOT; sc.collection.objects.link(o); return o
P = {k: dict(np.load('%s/%s.npz' % (D, k))) for k in ('than', 'dau', 'vay', 'vaydau', 'bung', 'mang', 'canh', 'dot', 'sung', 'vuot', 'rang', 'luoi', 'mat')}
def box(d, s):      # the picture is laid from the side each face looks at
    v, f = d['v'], d['f']; n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); a = np.abs(n).argmax(1); q = v[f]; o = np.empty((len(f), 3, 2))
    for k, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))): m = a == k; o[m] = q[m][..., [i, j]] / s
    return o.reshape(-1, 2)
shade = lambda d, lo=.35: ((lo + (1 - lo) * np.clip((.80 - d['near']) / .34, 0, 1)) * (.5 + .5 * np.clip((.90 - d['far']) / .5, 0, 1)) * 1.25)[:, None]
from scipy.spatial import cKDTree
T = P['than']; tr = cKDTree(T['v']); shT = shade(T); under = lambda b: shT[tr.query(b, workers=4)[1]]
thing('Than', T, box(T, .62), shT * np.array([1., .95, .95]), ['da'])
H = P['dau']; v = H['v']; gum = (v[:, 2] < 2.835) & (v[:, 1] < -.70) & (np.abs(v[:, 0]) < np.interp(v[:, 1], [-1.55, -1.3, -.9, -.7], [.01, .062, .100, .10])) & (v[:, 2] > 2.64); f = H['f']; c = shade(H, .3) * (.35 + .65 * np.clip((H['eye'] - .042) / .05, 0, 1))[:, None] * np.array([1.0, .92, .90]); thing('Dau', H, box(H, .34), c, ['da', 'mieng'], gum[f].all(1))
def scaled(name, d, sh, red):
    l = d['luck']; r = (l * 7.13) % 1; u = d['uv'].copy(); w = (r < red); u[:, 0] = (u[:, 0] + w) * .5; k = (.86 + .30 * ((l * 3.77) % 1))[:, None]; thing(name, d, u, sh * k * np.array([1.05, 1, 1]), ['vay'])
d = P['vay']; b = d['base']; wing_ = (np.abs(b[:, 0]) > .28) & (b[:, 2] > 2.05) & (b[:, 1] > -.3);  limb = (np.abs(b[:, 0]) > .42) & ~wing_; scaled('Vay', d, np.where(wing_[:, None], 1.0, .35 + .65 * under(b)), np.where(wing_, .12, np.where(limb, .46, .34))); scaled('VayDau', P['vaydau'], 1.0, .45)
d = P['bung']; thing('Bung', d, d['uv'], (.85 + .3 * d['luck'])[:, None] * np.ones(3), ['vang'])
d = P['mang']; u = np.stack([d['s'], .015 + .97 * d['t'] / max(d['t'].max(), 1e-6)], 1); fl = np.isin(d['cell'], (1, 3)); u[fl, 0] = 1 - u[fl, 0]; w = thing('Mang', d, u, 1., ['mang'])
C = P['canh']; thing('Canh', C, box(C, .5), shade(C, .5) * np.array([.50, .62, .62]), ['da']); d = P['dot']; thing('Dot', d, d['uv'], (.50, .42, .36), ['sung']); d = P['sung']; thing('Sung', d, d['uv'] * [2, 1], np.array([[.82, .80, .78], [1.05, 1.05, 1.05], [.60, .40, .34]])[np.round(d['kind']).astype(int)], ['sung'])
for n, k, s in (('Vuot', 'vuot', 'vuot'), ('Rang', 'rang', 'rang'), ('Luoi', 'luoi', 'mieng'), ('Mat', 'mat', 'mat')): thing(n, P[k], P[k]['uv'], 1., [s])
print('whole', sum(len(o.data.polygons) for o in ROOT.children))
def lamp(kind, p, e, s, col=(1, 1, 1), at=(0, .6, 2.)): l = bpy.data.lights.new('Den', kind); l.energy = e; l.color = col; (setattr(l, 'size', s) if kind == 'AREA' else setattr(l, 'shadow_soft_size', s)); o = bpy.data.objects.new('Den', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
lamp('AREA', (4, -6, 9), 900, 2.4, (1, .97, .92)); lamp('AREA', (-7, -5, 4), 260, 4, (.92, .96, 1)); lamp('AREA', (5, 8, 6), 620, 3, (1, .97, .92)); lamp('AREA', (-6, 6, 7), 420, 3); lamp('AREA', (0, 0, -3), 60, 5)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.24, .24, .25, 1)
me = bpy.data.meshes.new('Nen'); me.from_pydata([(-60, -40, 0), (60, -40, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('Nen', me); sc.collection.objects.link(o); o.is_shadow_catcher = True
sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(spp); y.use_denoising = True; y.max_bounces = 4; y.use_adaptive_sampling = True; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.render.film_transparent = True
V = dict(ben=((30, 1.4, 2.6), (0, 1.4, 2.8), 30 / 6.7), cheo=((-13, -26, 5.4), (-.1, .7, 2.6), 29 / 8.6), truoc=((0, -30, 3.4), (0, 0, 2.8), 30 / 8.6), sau=((14, 26, 9), (0, 1, 2.5), 31 / 7.4), tren=((0, 1.5, 30), (0, 1.501, 2), 30 / 7.2), mat=((13, -26, 5), (.02, -1.02, 3.2), 28 / 1.75), matben=((30, -1, 3.4), (0, -.95, 3.2), 30 / 1.75), nguc=((9, -28, 3.5), (0, -.3, 1.7), 29 / 2.8), chan=((14, -26, 4), (.45, -.3, .5), 29 / 1.6), lung=((10, 14, 18), (0, .6, 1.7), 24 / 2.8))
cam = bpy.data.cameras.new('May'); cam.sensor_width = 36; co = bpy.data.objects.new('May', cam); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x = sc.render.resolution_y = int(size)
def look(k): e, t, z = V[k]; co.location = e; co.rotation_euler = (Vector(t) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = 36 * z * 1.0; o.hide_render = k == 'tren'
look('cheo')
if blend != '-': bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
if png != '-':
    from PIL import Image
    for k in views.split(','): look(k); sc.render.filepath = png + k + '.png'; bpy.ops.render.render(write_still=True); a = Image.open(sc.render.filepath).convert('RGBA'); g = Image.new('RGBA', a.size, (132, 132, 132, 255)); Image.alpha_composite(g, a).convert('RGB').save(png + k + '.png')
