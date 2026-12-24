"""What the opening films are built from: bodies, castle, sky, sea, stuffs, sparks. Everything is given in the metres of the game (y up) and turned for Blender here."""
import os, json, math
import numpy as np, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.environ.get('PHIM_SO', os.path.join(HERE, 'so')); TMP = os.environ.get('PHIM_TAM', os.path.join(HERE, 'tam')); os.makedirs(TMP, exist_ok=True)
C = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]], np.float32)
def P(x, y=None, z=None): v = x if y is None else (x, y, z); return Vector((v[0], -v[2], v[1]))
def lin(c): c = np.asarray(c, np.float32); return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
def hexc(h): return lin([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ease(t): t = min(max(t, 0.), 1.); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t

# ------------------------------------------------ nodes in few words
class N:
    def __init__(s, mat): s.nt = mat.node_tree; s.nt.nodes.clear()
    def __call__(s, kind, *ins, out=0, **props):
        n = s.nt.nodes.new(kind); named = props.pop('i', {})
        for k, v in props.items(): setattr(n, k, v)
        for k, v in list(enumerate(ins)) + list(named.items()):
            if v is None: continue
            if hasattr(v, 'links'): s.nt.links.new(v, n.inputs[k])
            else:
                q = n.inputs[k]
                if q.type == 'RGBA' and not hasattr(v, '__len__'): v = (v, v, v, 1)
                elif q.type == 'RGBA' and len(v) == 3: v = tuple(v) + (1,)
                q.default_value = v
        return n.outputs[out] if len(n.outputs) else None
    def m(s, op, a, b=None, c=None, clamp=False): return s('ShaderNodeMath', a, b, c, operation=op, use_clamp=clamp)
    def attr(s, name, alpha=False): return s('ShaderNodeAttribute', attribute_name=name, out=3 if alpha else 0)
    def fac(s, name): return s('ShaderNodeAttribute', attribute_name=name, out=2)
    def noise(s, vec, scale, detail=3., rough=.55, dist=0.): return s('ShaderNodeTexNoise', i={'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist})
    def step(s, a, b, x): return s('ShaderNodeMapRange', x, a, b, 0., 1., interpolation_type='SMOOTHSTEP')
    def mul(s, col, k): return s('ShaderNodeVectorMath', col, (k, k, k) if isinstance(k, (int, float)) else k, operation='MULTIPLY')
    def blend(s, f, a, b): n = s.nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; [s.nt.links.new(v, n.inputs[k]) if hasattr(v, 'links') else setattr(n.inputs[k], 'default_value', v if k == 0 else tuple(v)[:3] + (1,)) for k, v in ((0, f), (6, a), (7, b))]; return n.outputs[2]

FOG = {'col': (.05, .018, .03), 'near': 6., 'far': 260., 'most': .75, 'low': -15., 'thick': 12.}; _fog = None
def fog_group():
    """Haze between the lens and the thing: thicker far away and near the water. Without grain, for it is only a colour."""
    global _fog
    if _fog: return _fog
    g = bpy.data.node_groups.new('suong', 'ShaderNodeTree'); g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    class W: node_tree = g
    n = N(W); a = g.nodes.new('NodeGroupInput'); z = g.nodes.new('NodeGroupOutput'); val = {}
    for k in ('near', 'far', 'most', 'low', 'thick'): v = g.nodes.new('ShaderNodeValue'); v.name = k; v.outputs[0].default_value = FOG[k]; val[k] = v.outputs[0]
    col = g.nodes.new('ShaderNodeRGB'); col.name = 'col'; col.outputs[0].default_value = tuple(FOG['col']) + (1,)
    d = n('ShaderNodeCameraData', out=2); far = n.m('DIVIDE', n.m('MAXIMUM', n.m('SUBTRACT', d, val['near']), 0.), val['far']); h = n('ShaderNodeSeparateXYZ', n('ShaderNodeNewGeometry'), out=2)
    low = n.m('EXPONENT', n.m('MULTIPLY', n.m('DIVIDE', n.m('MAXIMUM', n.m('SUBTRACT', h, val['low']), 0.), val['thick']), -1.)); k = n.m('MULTIPLY', far, n.m('ADD', 1., n.m('MULTIPLY', low, 2.5)))
    f = n.m('MULTIPLY', n.m('SUBTRACT', 1., n.m('EXPONENT', n.m('MULTIPLY', k, -1.))), val['most']); f = n.m('MULTIPLY', f, n('ShaderNodeLightPath')); em = n('ShaderNodeEmission', col.outputs[0], 1.)
    g.links.new(n('ShaderNodeMixShader', f, a.outputs[0], em), z.inputs[0]); _fog = g; return g
def fog(**k):
    g = fog_group(); FOG.update(k)
    for q, v in FOG.items(): g.nodes[q].outputs[0].default_value = tuple(v) + (1,) if q == 'col' else v
def finish(n, sh): g = n.nt.nodes.new('ShaderNodeGroup'); g.node_tree = fog_group(); n.nt.links.new(sh, g.inputs[0]); n('ShaderNodeOutputMaterial', g.outputs[0])

_mats = {}
def new_mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; return m
NAMES = 'vai da kim_loai go da_nguoi toc mat xuong da_quy phat_sang long da_thu ma lua giap_luoi vay_rong'.split()
def stuff(s, power=1.):
    """The stuffs of the bodies, the same sixteen as in shaders/actor.gdshaderinc, but for a camera that comes close."""
    if (s, power) in _mats: return _mats[s, power]
    m = new_mat(NAMES[s]); n = N(m); r = n.attr('rest'); col = n.attr('Mau'); ao = n.fac('ao'); own = n.fac('own'); big = n.noise(r, 6., 4.); fine = n.noise(r, 70., 4.); hair = None
    rough, metal, bump, k, em, sss, coat, sheen = .7, 0., fine, .15, None, 0., 0., 0.
    if s == 0: weave = n('ShaderNodeTexNoise', i={'Vector': n.mul(r, (260., 40., 260.)), 'Scale': 1., 'Detail': 2.}); col = n.mul(col, n.m('ADD', .55, n.m('MULTIPLY', big, .75))); bump = n.m('ADD', n.m('MULTIPLY', weave, .35), fine); k = .22; rough = .88; sheen = .35
    elif s == 1: col = n.mul(col, n.m('ADD', .45, n.m('MULTIPLY', big, .95))); cr = n('ShaderNodeTexVoronoi', i={'Vector': r, 'Scale': 210.}); bump = n.m('ADD', n.m('MULTIPLY', cr, .5), fine); rough = n.m('ADD', .38, n.m('MULTIPLY', fine, .35)); k = .25
    elif s == 2: sc = n.noise(n.mul(r, (90., 420., 90.)), 1., 3.); col = n.mul(col, n.m('ADD', .55, n.m('MULTIPLY', big, .75))); col = n.blend(n.step(.60, .74, n.noise(r, 14., 5.)), col, (.05, .035, .03)); metal = .96; rough = n.m('ADD', .16, n.m('ADD', n.m('MULTIPLY', big, .22), n.m('MULTIPLY', sc, .14))); bump = n.noise(r, 24., 4.); k = .10
    elif s == 3: g = n.noise(n.mul(r, (140., 9., 140.)), 1., 4., dist=.6); col = n.mul(col, n.m('ADD', .35, n.m('MULTIPLY', g, 1.2))); bump = g; k = .3; rough = .55
    elif s == 4: pore = n.noise(r, 900., 2.); col = n.mul(col, n.m('ADD', .82, n.m('MULTIPLY', n.noise(r, 60., 4.), .36))); bump = n.m('ADD', n.m('MULTIPLY', pore, .25), n.m('MULTIPLY', fine, .3)); k = .10; rough = n.m('ADD', .36, n.m('MULTIPLY', fine, .24)); sss = .16; coat = .06
    elif s == 5: uv = n.attr('uv'); st = n.noise(n.mul(uv, (14., 900., 1.)), 1., 3.); col = n.mul(col, n.m('ADD', .35, n.m('MULTIPLY', st, 1.3))); bump = st; k = .5; rough = .34; sheen = .2
    elif s == 6:
        uv = n.attr('uv'); q = n('ShaderNodeVectorMath', uv, operation='LENGTH', out=1); q = n.m('MULTIPLY', q, .8); iris = n.mul(col, n.m('ADD', .35, n.m('MULTIPLY', n.noise(n.mul(uv, (26., 26., 1.)), 1., 3.), 1.5)))
        white = n.blend(n.step(.44, .50, q), iris, (.62, .60, .57)); col = n.blend(n.step(.155, .18, q), (.004, .003, .003), white); col = n.blend(n.m('MULTIPLY', n.m('SUBTRACT', n.step(.37, .45, q), n.step(.46, .54, q)), .75), col, (.02, .015, .012)); rough = .04; k = 0.; coat = 1.
    elif s == 7: g = n.noise(n.mul(r, (38., 90., 38.)), 1., 4.); col = n.mul(col, n.m('ADD', .5, n.m('MULTIPLY', g, .8))); bump = g; k = .3; rough = .5; sss = .05
    elif s == 8: col = n.mul(col, n.m('ADD', .5, n.m('MULTIPLY', big, .9))); rough = .14; k = .08; em = n.mul(col, .5 * power); coat = .5
    elif s == 9: em = n.mul(col, 9. * power)
    elif s == 10: b = n.noise(n.mul(n.attr('uv'), (300., 14., 1.)), 1., 2.); col = n.mul(col, n.m('ADD', .45, n.m('MULTIPLY', b, .9))); bump = b; k = .3; rough = .42; sheen = .3
    elif s in (11, 15): v = n('ShaderNodeTexVoronoi', i={'Vector': r, 'Scale': 70. if s == 11 else 44.}); col = n.mul(col, n.m('ADD', .4, n.m('MULTIPLY', v, 1.3))); bump = v; k = .5; rough = .38; metal = .3 if s == 15 else 0.
    elif s == 14: v = n('ShaderNodeTexVoronoi', i={'Vector': n.mul(r, (118., 150., 118.)), 'Scale': 1.}); col = n.mul(col, n.step(.15, .55, v)); bump = v; k = .8; metal = .9; rough = .32
    if s in (12, 13):      # cloth of ghosts, fire: mostly light, thin where one looks straight through
        up = n('ShaderNodeSeparateXYZ', r, out=1); T = n('ShaderNodeValue'); n.nt.nodes[-1].name = 'gio'; w = n.noise(n('ShaderNodeVectorMath', n.mul(r, (9., 5., 9.)), n('ShaderNodeCombineXYZ', 0., T, 0.), operation='SUBTRACT'), 1., 4.); face = n('ShaderNodeLayerWeight', .35, out=1)
        a = n.m('MULTIPLY', n.m('SUBTRACT', 1., face, clamp=True), n.step(.34, .62, w)) if s == 13 else n.m('ADD', .35, n.m('MULTIPLY', face, .6)); hot = n.blend(n.m('MULTIPLY', a, .5), col, (1., .85, .55)) if s == 13 else col
        finish(n, n('ShaderNodeMixShader', a, n('ShaderNodeBsdfTransparent'), n('ShaderNodeEmission', hot, (14. if s == 13 else 2.) * power)))
    else:
        col = n.mul(col, n.m('ADD', .35, n.m('MULTIPLY', ao, .65))) if s not in (6, 9) else col; gl = n.mul(col, n.m('MULTIPLY', n.m('MAXIMUM', own, 0.), 6. * power)); em = n('ShaderNodeVectorMath', gl, em, operation='ADD') if em else gl
        nrm = n('ShaderNodeBump', i={'Strength': k, 'Distance': .004, 'Height': bump}) if k else None
        i = {'Base Color': col, 'Roughness': rough, 'Metallic': metal, 'Emission Color': em, 'Emission Strength': 1., 'Subsurface Weight': sss, 'Coat Weight': coat, 'Coat Roughness': .03, 'Sheen Weight': sheen}
        if nrm: i['Normal'] = nrm
        if sss: i['Subsurface Radius'] = (.012, .004, .002); i['Subsurface Scale'] = 1.
        finish(n, n('ShaderNodeBsdfPrincipled', i=i))
    _mats[s, power] = m; return m

def castle_stuff(s):
    if ('c', s) in _mats: return _mats['c', s]
    m = new_mat('thanh_%d' % s); n = N(m); w = n('ShaderNodeNewGeometry'); uv = n.attr('uv'); col = n.attr('Mau'); big = n.noise(w, .45, 5.); fine = n.noise(w, 6., 7.); rough, metal, k, D, em, h = .8, 0., .5, .05, None, fine
    if s in (0, 1, 6):      # stones in courses
        a, b, j = {0: (.95, .46, .022), 1: (.34, .30, .012), 6: (1.3, 1.05, .03)}[s]; br = n.nt.nodes.new('ShaderNodeTexBrick'); br.offset = .5; br.squash = 1.; n.nt.links.new(uv if s != 6 else n('ShaderNodeVectorRotate', w, i={'Angle': .0}), br.inputs['Vector'])
        for q, v in (('Scale', 1.), ('Mortar Size', j), ('Mortar Smooth', .35), ('Bias', 0.), ('Brick Width', a), ('Row Height', b)): br.inputs[q].default_value = v
        br.inputs['Color1'].default_value = (.45, .45, .45, 1); br.inputs['Color2'].default_value = (1.25, 1.25, 1.3, 1); br.inputs['Mortar'].default_value = (.16, .16, .17, 1); col = n('ShaderNodeVectorMath', col, br.outputs[0], operation='MULTIPLY')
        run = n.noise(n.mul(uv, (2.6, .16, 1.)), 1., 5.); col = n.mul(col, n.m('ADD', .45, n.m('MULTIPLY', fine, .95))); col = n.mul(col, n.m('SUBTRACT', 1., n.m('MULTIPLY', n.step(.52, .74, run), .6))); h = n.m('ADD', n.m('MULTIPLY', n.m('SUBTRACT', 1., br.outputs[1]), .7), n.m('MULTIPLY', fine, .5)); rough = n.m('SUBTRACT', .85, n.m('MULTIPLY', n.step(.45, .7, run), .4)); k = .8
        if s == 1: rough = n.m('ADD', .22, n.m('MULTIPLY', fine, .4))
        if s == 6:      # the court: wet stone, the crown of ten points laid in gold
            q = n('ShaderNodeVectorMath', w, P(0, 0, 2.5), operation='SUBTRACT'); x = n('ShaderNodeSeparateXYZ', q); y = x.node.outputs[1]; R = n.m('SQRT', n.m('ADD', n.m('MULTIPLY', x, x), n.m('MULTIPLY', y, y))); A = n.m('DIVIDE', n.m('ARCTAN2', y, x), 6.28318); line = 0.
            for r0 in (9.35, 8.55, 3.6): line = n.m('MAXIMUM', line, n.m('SUBTRACT', 1., n.step(.045, .085, n.m('ABSOLUTE', n.m('SUBTRACT', R, r0)))))
            kk = n.m('MULTIPLY', n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('ADD', n.m('MULTIPLY', A, 10.), 20.)), .5)), 2.); tip = n.m('ADD', 3.6, n.m('MULTIPLY', n.m('POWER', kk, 1.6), 4.95)); ins = n.m('MULTIPLY', n.m('GREATER_THAN', R, 3.6), n.m('LESS_THAN', R, 8.6)); line = n.m('MAXIMUM', line, n.m('MULTIPLY', ins, n.m('SUBTRACT', 1., n.step(.05, .16, n.m('ABSOLUTE', n.m('SUBTRACT', R, tip))))))
            line = n.m('MULTIPLY', line, n.step(.30, .46, n.noise(w, 2.2, 3.))); col = n.blend(line, col, (.45, .26, .05)); metal = n.m('MULTIPLY', line, .9); wet = n.step(.45, .62, n.noise(w, .32, 4.)); rough = n.m('SUBTRACT', .62, n.m('MULTIPLY', wet, .54)); h = n.m('MULTIPLY', h, n.m('SUBTRACT', 1., n.m('MULTIPLY', wet, .75)))
            pu = n('ShaderNodeValue'); n.nt.nodes[-1].name = 'nhip'; pu.default_value = .0; hue = n('ShaderNodeRGB'); n.nt.nodes[-1].name = 'mau_nhip'; hue.default_value = (1., .10, .03, 1); wave = n('ShaderNodeValue'); n.nt.nodes[-1].name = 'song'; wave.default_value = 99.; lit = n.m('MULTIPLY', pu, n.m('SUBTRACT', 1., n.step(0., 1.5, n.m('SUBTRACT', R, wave)))); em = n.mul(n.mul(hue, line), n.m('MULTIPLY', lit, 14.))
    elif s == 2: col = n.mul(col, n.m('ADD', .4, n.m('MULTIPLY', n.m('ADD', big, fine), .55))); k = .55
    elif s == 3: col = n.mul(col, n.m('ADD', .4, n.m('MULTIPLY', fine, .8))); metal = .95; rough = n.m('ADD', .18, n.m('MULTIPLY', fine, .3)); k = .25
    elif s == 4:
        g = n('ShaderNodeTexBrick', i={'Vector': uv, 'Scale': 1., 'Mortar Size': .02, 'Brick Width': .32, 'Row Height': .42, 'Color1': (.55, .55, .55, 1), 'Color2': (1.3, 1.3, 1.3, 1), 'Mortar': (.01, .01, .01, 1)}); em = n.mul(n('ShaderNodeVectorMath', col, g, operation='MULTIPLY'), 7.); rough = .15; k = 0.
    elif s == 5: bed = n.noise(n.mul(w, (.35, .35, 1.7)), 1., 6.); crack = n('ShaderNodeTexVoronoi', i={'Vector': n.mul(w, (.5, .5, .22)), 'Scale': 1.}, feature='DISTANCE_TO_EDGE'); col = n.mul(col, n.m('ADD', .25, n.m('MULTIPLY', n.m('ADD', bed, fine), .65))); col = n.mul(col, n.m('ADD', .35, n.m('MULTIPLY', n.step(0., .12, crack), .65))); h = n.m('ADD', n.m('MULTIPLY', bed, 1.), n.m('ADD', fine, n.step(0., .1, crack))); k = .9; D = .35; rough = n.m('ADD', .3, n.m('MULTIPLY', fine, .6))
    elif s == 20: rough = .8; k = .3; h = n.noise(n.mul(uv, (240., 240., 1.)), 1., 2.); D = .01
    elif s in (8, 9):      # every stone dressed by itself; 9: a moulding, with its joints
        run = n.noise(n.mul(w, (2.2, 2.2, .18)), 1., 5.); chip = n.noise(w, 2.6, 6.); col = n.mul(col, n.m('ADD', .35, n.m('MULTIPLY', n.m('ADD', fine, chip), .75))); col = n.mul(col, n.m('SUBTRACT', 1., n.m('MULTIPLY', n.step(.52, .74, run), .6))); h = n.m('ADD', n.m('MULTIPLY', chip, .5), n.m('MULTIPLY', fine, .6)); rough = n.m('SUBTRACT', .85, n.m('MULTIPLY', n.step(.45, .7, run), .4)); k = .7; D = .035
        if s == 9: x = n('ShaderNodeSeparateXYZ', uv); f_ = n.m('FRACT', n.m('DIVIDE', x, .62)); j = n.step(.0, .025, n.m('MINIMUM', f_, n.m('SUBTRACT', 1., f_))); col = n.mul(col, n.m('ADD', .15, n.m('MULTIPLY', j, .85))); h = n.m('ADD', h, j)
    elif s == 10: em = n.mul((1., .035, .008), n.m('ADD', .1, n.m('MULTIPLY', n.noise(w, .8, 4.), 1.1))); rough = .9; k = 0.      # the hall behind the bars of the gate
    elif s == 11: v = n('ShaderNodeTexVoronoi', i={'Vector': uv, 'Scale': 3.2}); em = n.mul((1., .16, .035), n.m('ADD', 1.2, n.m('MULTIPLY', v, 6.))); rough = .15; k = 0.      # the rose window
    elif s == 12: em = n.mul(col, 9.); k = 0.      # coals, eyes, burning stones
    else: metal = .7; rough = n.m('ADD', .3, n.m('MULTIPLY', fine, .3))
    i = {'Base Color': col, 'Roughness': rough, 'Metallic': metal}
    if em: i['Emission Color'] = em; i['Emission Strength'] = 1.
    if k: i['Normal'] = n('ShaderNodeBump', i={'Strength': k, 'Distance': D, 'Height': h})
    finish(n, n('ShaderNodeBsdfPrincipled', i=i)); _mats['c', s] = m; return m

# ------------------------------------------------ meshes
def put(ob, me=None): bpy.context.scene.collection.objects.link(ob); return ob
def attr_(me, name, kind, dom, a): q = me.attributes.new(name, kind, dom); q.data.foreach_set('vector' if kind == 'FLOAT_VECTOR' else 'color' if kind == 'FLOAT_COLOR' else 'value', np.ascontiguousarray(a, np.float32).ravel())
def mesh_of(name, v, f, n=None, mats=(), mi=None, **at):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', np.asarray(f, np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1], dtype=np.int32))
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', mi.astype(np.int32))
    for k, a in at.items(): attr_(me, k, 'FLOAT' if a.ndim == 1 else 'FLOAT_VECTOR' if a.shape[1] == 3 else 'FLOAT_COLOR', 'POINT', a)
    me.update(); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    if n is not None: me.normals_split_custom_set_from_vertices(n.astype(np.float32))
    return me

class Data:
    def __init__(s, name): s.h = json.load(open(os.path.join(SRC, name + '.json'))); s.b = open(os.path.join(SRC, name + '.bin'), 'rb').read()
    def get(s, p, k, t, w): return np.frombuffer(s.b[p[k][0]:p[k][0] + p[k][1]], t).reshape(-1, w) if k in p else None
def tris(v, n, f):      # so that every face looks where its normals look
    g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); bad = (g * n[f].sum(1)).sum(1) < 0; f = f.copy(); f[bad] = f[bad][:, [0, 2, 1]]; return f

def castle():
    d = Data('lau_dai'); out = {}
    for p in d.h['parts']:
        v, n, f = d.get(p, 'v', 'f4', 3) @ C.T, d.get(p, 'n', 'f4', 3) @ C.T, d.get(p, 'ix', 'i4', 3); c = lin(d.get(p, 'c', 'f4', 4)[:, :3]); u = d.get(p, 'uv', 'f4', 2); k = np.round(d.get(p, 'uv2', 'f4', 2)[f[:, 0], 0]).astype(int); f = tris(v, n, f)
        if p['name'] == 'co': k[:] = 20
        ks = sorted(set(k.tolist())); me = mesh_of(p['name'], v, f, n, [castle_stuff(q) for q in ks], np.searchsorted(ks, k), Mau=np.c_[c, np.ones(len(c))].astype('f4'), uv=np.c_[u, u[:, :1] * 0]); out[p['name']] = put(bpy.data.objects.new(p['name'], me))
    return out

def qm(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def qrot(q): x, y, z, w = np.moveaxis(q, -1, 0); return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))
def qax(ax, a): ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); return np.r_[ax * math.sin(a / 2), math.cos(a / 2)]
def qfrom(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); c = np.cross(a, b); w = 1 + a @ b
    return qax([1, 0, .01], math.pi) if w < 1e-5 else np.r_[c, w] / np.linalg.norm(np.r_[c, w])

class Actor:
    all_ = []; flat = False
    """One body. pose(move, t) gives (places, turns) of the bones in their parents; show(pose, at, yaw) lays the skin."""
    def __init__(s, name, power=1.):
        Actor.all_.append(s); d = s.d = Data(name); h = s.h = d.h; s.name = name; s.par = h['parents']; s.off = np.array(h['offsets'], np.float32); s.ix = {b: i for i, b in enumerate(h['bones'])}; s.rest = s.off.copy(); s.parts = {}; s.t = 0.
        for i, p in enumerate(s.par):
            if p >= 0: s.rest[i] += s.rest[p]
        s.mv = {k: np.frombuffer(d.b[m['at'][0]:m['at'][0] + m['at'][1]], 'f4').reshape(m['frames'], -1, 7) for k, m in h['moves'].items()}
        for p in h['parts']:
            v, n, f = d.get(p, 'v', 'f4', 3), d.get(p, 'n', 'f4', 3), d.get(p, 'ix', 'i4', 3); c = d.get(p, 'c', 'f4', 4); uv = d.get(p, 'uv', 'f4', 2); u2 = d.get(p, 'uv2', 'f4', 2); g = np.floor(u2[:, 0] / 512 + .001); r = u2[:, 0] - g * 512; sl = np.floor(r / 32 + .01).astype(int); kd = np.round(r - sl * 32).astype(int)
            pal = lin(np.array(p['pal'])); col = lin(np.minimum(c[:, :3] * 2, 1.6)) * pal[np.clip(sl, 0, 15)]; own = np.maximum(u2[:, 1], 0); col = np.where(((kd == 0) & (col[:, 0] < col.max(1) * .99))[:, None], .55 * np.array([1., .97, .90]) * (.6 + .8 * np.clip(c[:, :3].mean(1, keepdims=True), 0, 1)), col) if name == 'elen' else col; own[(kd == 9) | (kd == 13) | (kd == 6)] = 0; f = tris(v, n, f)
            if p['name'] == 'than' and h.get('hide'): gone = np.array([(h['hide'] >> (int(q) - 1)) & 1 if q > .5 else 0 for q in g[f[:, 0]]], bool); f = f[~gone]
            k = kd[f[:, 0]]; ks = sorted(set(k.tolist())); me = mesh_of(name + '_' + p['name'], v @ C.T, f, n @ C.T, [stuff(q, power) for q in ks], np.searchsorted(ks, k), Mau=np.c_[col, np.ones(len(col))].astype('f4'), ao=c[:, 3].copy(), own=own.astype('f4'), rest=v.copy(), uv=np.c_[uv, uv[:, :1] * 0]); ob = put(bpy.data.objects.new(name + '_' + p['name'], me))
            q = s.parts[p['name']] = {'ob': ob, 'v': v, 'n': n, 'f': f, 'p': p}
            if p['bn']: q['b'], q['w'] = d.get(p, 'b', 'i4', p['bn'])[:, :4], d.get(p, 'w', 'f4', p['bn'])[:, :4]
        s.sway = [(i, int(b.split('_')[-1]) if '_' in b and b.split('_')[-1].isdigit() else 1, b) for b, i in s.ix.items() if b.startswith(('cape', 'scarf', 'sk', 'toc', 'duoi', 'day', 'khan', 'hong'))]
    def len(s, m): return (len(s.mv[m]) - 1) / 30.
    def pose(s, m, t, loop=False):
        a = s.mv[m]; L = len(a) - 1; x = t * 30.; x = x % L if loop else min(max(x, 0.), L - 1e-4); i = int(x); k = x - i; p, q = a[i], a[i + 1]; r0, r1 = p[:, 3:], q[:, 3:]; r1 = np.where((r0 * r1).sum(1, keepdims=True) < 0, -r1, r1); r = r0 + (r1 - r0) * k; return p[:, :3] + (q[:, :3] - p[:, :3]) * k, r / np.linalg.norm(r, axis=1, keepdims=True)
    def mixp(s, A, B, k, only=None): b1 = np.where((A[1] * B[1]).sum(1, keepdims=True) < 0, -B[1], B[1]); w = np.full((len(s.par), 1), k, np.float32); w = w if only is None else w * only; r = A[1] + (b1 - A[1]) * w; return A[0] + (B[0] - A[0]) * w, r / np.linalg.norm(r, axis=1, keepdims=True)
    def under(s, *roots): w = np.zeros((len(s.par), 1), np.float32); r = {s.ix[q] for q in roots}; [w.__setitem__(i, 1.) for i, p in enumerate(s.par) if i in r or (p >= 0 and w[p] > 0)]; return w
    def turn(s, A, b, q): i = s.ix.get(b); r = A[1].copy(); r[i] = qm(np.asarray(q, float), r[i]) if i is not None else r[i]; return A[0], r
    def world(s, A, at=(0, 0, 0), yaw=0., tilt=None, scale=1.):
        R = np.empty((len(s.par), 3, 3)); T = np.empty((len(s.par), 3)); L = qrot(A[1]); cy, sy = math.cos(yaw), math.sin(yaw); B = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); B = B if tilt is None else tilt @ B
        for i, p in enumerate(s.par):
            if p < 0: R[i] = B @ L[i]; T[i] = B @ (A[0][i] * scale) + np.asarray(at, float)
            else: R[i] = R[p] @ L[i]; T[i] = T[p] + R[p] @ (A[0][i] * scale)
        s.R, s.T, s.k = R, T, scale; return s
    def reach(s, up, low, hand, goal, pole=(0, -1, 0)):      # the arm put where it must be; the hand keeps its own turn. goal: where the wrist goes
        a, b, c = s.ix[up], s.ix[low], s.ix[hand]; g = np.asarray(goal, float); A0, B0, C0 = s.T[a].copy(), s.T[b].copy(), s.T[c].copy(); l1, l2 = np.linalg.norm(B0 - A0), np.linalg.norm(C0 - B0); d = g - A0; L = min(max(np.linalg.norm(d), abs(l1 - l2) + .01), (l1 + l2) * .999); d /= np.linalg.norm(d); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - x * x, 0)); e = np.asarray(pole, float); e = e - d * (e @ d); e /= np.linalg.norm(e); B1 = A0 + d * x + e * h; C1 = A0 + d * L
        for i, o0, o1, n0, n1 in ((a, A0, B0, A0, B1), (b, B0, C0, B1, C1)):
            Q = qrot(qfrom(o1 - o0, n1 - n0)); w = s.under_i(i)
            for j in w:
                if i == b and False: continue
            s._set = Q; new = {j: (Q @ s.R[j], n0 + Q @ (s.T[j] - o0)) for j in w}
            for j, (r, t) in new.items(): s.R[j], s.T[j] = r, t
            if i == a: C0 = s.T[c].copy(); B0 = s.T[b].copy()
        return C1
    def under_i(s, i):
        out = [i]; on = {i}
        for j in range(i + 1, len(s.par)):
            if s.par[j] in on: on.add(j); out.append(j)
        return out
    def spin(s, bone, Q, about=None):      # turns a bone and all below it, in the world
        i = s.ix[bone]; o = s.T[i].copy() if about is None else np.asarray(about, float); [(s.R.__setitem__(j, Q @ s.R[j]), s.T.__setitem__(j, o + Q @ (s.T[j] - o))) for j in s.under_i(i)]
    def wind(s, t, force=(0, 0, -1.), k=.12, gust=1.):      # cloth and hair in the wind: every link turns a little more than the one it hangs on
        f = np.asarray(force, float); f = f / np.linalg.norm(f)
        for i, link, b in s.sway:
            col = sum(map(ord, b.split('_')[0])); a = k * (.55 + .45 * math.sin(t * 2.1 * gust + col - link * .55) + .25 * math.sin(t * 5.3 * gust + col * 1.7 - link * .9)); down = np.array([0, -1., 0]); ax = np.cross(down, f); u_ = np.linalg.norm(ax)
            if u_ < 1e-3: o = s.T[i] - s.T[0]; ax = np.cross(down, np.array([o[0], 0, o[2] + 1e-4])); u_ = np.linalg.norm(ax)      # wind from below: it swells outward all round, there is no side to lean to
            ax = ax / max(u_, 1e-6); s.spin(b, qrot(qax(ax, a * (1.6 if b.startswith('scarf') else .30 if b.startswith('sk') else 1.)))); 
    def bone(s, b, off=(0, 0, 0)): i = s.ix[b]; return s.T[i] + s.R[i] @ np.asarray(off, float)
    def tip(s):      # where the point of what he holds is, and which way it looks
        p = s.parts['treo_vk']['p']; i = s.ix[p['bone']]; X = np.array(p['at']); B = X[:3].T; q = np.array([0, p['tip'], 0.]); return s.T[i] + s.R[i] @ (B @ q + X[3]), s.R[i] @ B @ np.array([0, 1., 0])
    def lay(s, hide=()):
        for name, q in s.parts.items():
            ob = q['ob']; off = name in hide or (name == 'than' and 'than' in hide); ob.hide_render = ob.hide_viewport = off
            if off: continue
            if 'b' in q:
                b, w = q['b'], q['w']; v = np.zeros_like(q['v'], dtype=np.float32); n = np.zeros_like(v); R = s.R.astype('f4'); D = (s.T - np.einsum('nij,nj->ni', s.R, s.rest * s.k)).astype('f4'); V = q['v'] * s.k
                M = (R[b] * w[..., None, None]).sum(1); v = np.einsum('nij,nj->ni', M, V) + (D[b] * w[..., None]).sum(1); n = np.einsum('nij,nj->ni', M, q['n'])
            else: p = q['p']; X = np.array(p['at']); B = X[:3].T; i = s.ix[p['bone']]; M = s.R[i] @ B; v = q['v'] * s.k @ M.T + s.T[i] + s.R[i] @ X[3] * s.k; n = q['n'] @ M.T
            if q.get('go'): v, n = q['go'](v, n)
            q['now'] = v
            if s.flat: continue
            n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); me = ob.data; old = q.get('was'); me.vertices.foreach_set('co', (v @ C.T).astype('f4').ravel()); me.normals_split_custom_set_from_vertices((n @ C.T).astype('f4')); me.update()
        return s
    def split(s, name, seeds, seed=1):
        """Breaks a piece of armour into shards that can fly: q['id'] says which shard a point belongs to. The bodies wear the same picture as before until 'go' moves them."""
        q = s.parts[name]; v, f = q['v'], q['f']; r = np.random.default_rng(seed); c = v[f].mean(1); sd = c[r.choice(len(c), min(seeds, len(c)), False)]; k = np.concatenate([((x[:, None] - sd[None]) ** 2).sum(2).argmin(1) for x in np.array_split(c, max(1, len(c) // 4000))]); key = f.astype(np.int64) * len(sd) + k[:, None]; u, inv = np.unique(key, return_inverse=True); vi = (u // len(sd)).astype(int); q['id'] = (u % len(sd)).astype(int); q['ns'] = len(sd); q['seeds'] = sd
        me = q['ob'].data; at = {}
        for a in ('Mau', 'ao', 'own', 'rest', 'uv'): A = me.attributes[a]; w = 1 if A.data_type == 'FLOAT' else 3 if A.data_type == 'FLOAT_VECTOR' else 4; z = np.empty(len(v) * w, 'f4'); A.data.foreach_get('value' if w == 1 else 'vector' if w == 3 else 'color', z); at[a] = z.reshape(-1, w)[vi] if w > 1 else z[vi]
        mi = np.empty(len(f), 'i4'); me.polygons.foreach_get('material_index', mi); F = inv.reshape(-1, 3); q['v'], q['n'], q['f'] = v[vi], q['n'][vi], F
        for a in ('b', 'w'):
            if a in q: q[a] = q[a][vi]
        q['ob'].data = mesh_of(me.name + 'x', q['v'] @ C.T, F, q['n'] @ C.T, list(me.materials), mi, **at); q['r'] = r.normal(size=(len(sd), 8)); return q
    def shards(s, name, fn):
        """fn(middle (k,3), chance (k,8)) -> (shift (k,3), axis*angle (k,3), size (k,)) for every shard"""
        q = s.parts[name]; n_ = q['ns']; i = q['id']; w = np.bincount(i, minlength=n_)
        def go(v, n):
            c = np.stack([np.bincount(i, v[:, j], n_) for j in range(3)], 1) / np.maximum(w, 1)[:, None]; d, a, k = fn(c, q['r']); an = np.linalg.norm(a, axis=1); ax = a / np.maximum(an, 1e-6)[:, None]; R = qrot(np.c_[ax * np.sin(an / 2)[:, None], np.cos(an / 2)])[i]; return np.einsum('nij,nj->ni', R, (v - c[i])) * np.broadcast_to(k, n_)[i][:, None] + c[i] + d[i], np.einsum('nij,nj->ni', R, n)
        q['go'] = go
    def whole(s): [q.pop('go', None) for q in s.parts.values()]
    def hide(s, yes=True): [setattr(q['ob'], 'hide_render', yes) for q in s.parts.values()]

# ------------------------------------------------ sky and sea
def _vn(p, seed=0):      # soft noise on numpy, any shape (...,2)
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); H = lambda x, y: ((np.sin((x * 127.1 + y * 311.7 + seed * 74.7) % 6283.) * 43758.5453) % 1.); a = H(i[..., 0], i[..., 1]); b = H(i[..., 0] + 1, i[..., 1]); c = H(i[..., 0], i[..., 1] + 1); d = H(i[..., 0] + 1, i[..., 1] + 1); return (a + (b - a) * f[..., 0]) * (1 - f[..., 1]) + (c + (d - c) * f[..., 0]) * f[..., 1]
def fbm(p, o=6, seed=0):
    s, a, t = 0., .5, 0.; p = np.asarray(p, float)
    for k in range(o): s = s + a * _vn(p, seed + k); t += a; a *= .5; p = p * 2.03 + 17.3
    return s / t
SUN = np.array([0, .62, -.78]); SUN = SUN / np.linalg.norm(SUN); R_SUN = .165
def sky_image(hidden=1., W=6144, shift=0., name='troi', up_=None, back=False):
    global SUN
    if up_ is not None: SUN = np.array([0, math.sin(up_), math.cos(up_) if back else -math.cos(up_)]); name += '%s%02d' % ('b' if back else '_', round(math.degrees(up_)))
    path = os.path.join(TMP, '%s_%d_%03d.exr' % (name, W, round(hidden * 100)))
    if not os.path.exists(path):
        H = W // 2; th = np.pi - (np.arange(W) + .5) / W * 2 * np.pi; ph = (np.arange(H) + .5) / H * np.pi - np.pi / 2; th, ph = np.meshgrid(th, ph); x, y, z = np.cos(ph) * np.cos(th), np.cos(ph) * np.sin(th), np.sin(ph); v = np.stack([x, z, -y], -1); up = v[..., 1]; cosa = np.clip(v @ SUN, -1, 1); ang = np.arccos(cosa); near = np.maximum(cosa, 0)
        S = smooth; e3 = lambda a, b, k: np.asarray(a) * (1 - k[..., None]) + np.asarray(b) * k[..., None]
        col = e3((.060, .020, .040), (.0045, .0050, .016), S(-.02, .55, up)); col += np.array([.55, .12, .06]) * (np.exp(-np.abs(up) * 9.) * (.25 + .75 * near ** 2))[..., None]; rng = np.random.default_rng(3); k = 5200; sx, sy = rng.integers(0, W, k), rng.integers(H // 2, H, k); m = rng.random(k) ** 6 * 5 + .12; col[sy, sx] += np.array([.8, .85, 1.]) * m[:, None]
        p = np.stack([v[..., 0], v[..., 2]], -1) / (np.abs(up) + .16)[..., None]; w1 = fbm(p * 1.1 + 5, 4, 9); c = fbm(p * 1.5 + w1[..., None] * 1.3 + shift, 8, 1); cl = S(.44, .66, c) * S(0., .12, up); cl2 = S(.38, .52, c) * (1 - S(.52, .68, c)) * S(0., .1, up); cc = e3((.010, .007, .016), (.045, .018, .028), S(.4, .75, c)); cc += np.array([2.4, .52, .20]) * (cl2 * np.exp(-ang * 2.6))[..., None] + np.array([.40, .07, .05]) * np.exp(-ang * 2.1)[..., None] * .5
        d = v - SUN; r_ = np.cross(SUN, [0, 1., 0]) * (-1 if SUN[2] > 0 else 1); r_ /= np.linalg.norm(r_); u_ = np.cross(r_, SUN); a = np.arctan2(d @ r_, d @ u_); per = lambda f, s_: fbm(np.stack([np.cos(a) * f + 30, np.sin(a) * f + ang * 1.2 + 30], -1), 5, s_); ray = per(3.2, 4) * .6 + per(9., 5) * .4; o = np.maximum(ang - R_SUN, 0)
        cor = np.exp(-o * 38) * 7. + np.exp(-o * (5.5 + 6 * (1 - ray))) * S(.34, .70, ray) * 2.6 + np.exp(-o * 3.2) * .22; fire = e3((1., .20, .06), (1., .78, .55), np.exp(-o * 40)); col = col * (1 - (cl * .93)[..., None]) + cc * (cl * .93)[..., None]; col += fire * (cor * (1 - .70 * cl) * (ang > R_SUN))[..., None]
        disc = 1 - S(R_SUN - .0016, R_SUN + .0004, ang); col = col * (1 - (disc * hidden)[..., None]) + np.array([.0012, .001, .002]) * (disc * hidden)[..., None]; bead = np.exp(-((ang - R_SUN - .001) * 330) ** 2) * np.exp(-((a - .85) * 6) ** 2); col += np.array([90., 70., 48.]) * bead[..., None] * (1. if hidden > .5 else 2.); col = np.where(up[..., None] < -.02, col * 0 + np.array([.012, .006, .010]), col)
        im = bpy.data.images.new('t', W, H, float_buffer=True, alpha=False); im.pixels.foreach_set(np.concatenate([col, np.ones(col.shape[:2] + (1,))], -1).astype('f4').ravel()); im.filepath_raw = path; im.file_format = 'OPEN_EXR'; im.save(); bpy.data.images.remove(im)
    return path
def sky(path, power=1.):
    w = bpy.context.scene.world or bpy.data.worlds.new('troi'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(path, check_existing=True); b = nt.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value = power; o = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(e.outputs[0], b.inputs[0]); nt.links.new(b.outputs[0], o.inputs[0]); return b

def sea(low=-15., size=60, reps=7, res=13, wave=1.6, wind=14., col=(.006, .012, .020), foam=.45, name='bien', rough=.07):
    me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)], [], []); ob = put(bpy.data.objects.new(name, me)); ob.location = (0, 0, low); m = ob.modifiers.new('song', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = m.repeat_y = reps; m.spatial_size = size; m.size = 1.; m.resolution = m.viewport_resolution = res; m.wave_scale = wave; m.wind_velocity = wind; m.choppiness = 1.1; m.wave_scale_min = .02; m.use_foam = True; m.foam_layer_name = 'bot'; m.foam_coverage = .12
    ob.location = (-size * reps / 2 + size / 2, -size * reps / 2 + size / 2, low); mt = new_mat(name); n = N(mt); w = n('ShaderNodeNewGeometry'); f = n('ShaderNodeSeparateColor', n.attr('bot')); fine = n.noise(w, 3.2, 8., .65); fo = n.m('MULTIPLY', n.step(.05, .55, f), n.step(.38, .66, n.noise(w, 1.6, 8., .7))); fo = n.m('MULTIPLY', fo, foam); b = n('ShaderNodeBump', i={'Strength': .35, 'Distance': .12, 'Height': fine})
    finish(n, n('ShaderNodeBsdfPrincipled', i={'Base Color': n.blend(fo, col, (.55, .58, .62)), 'Roughness': n.m('ADD', rough, n.m('MULTIPLY', fo, .6)), 'IOR': 1.33, 'Specular IOR Level': .6, 'Normal': b})); ob.data.materials.append(mt); ob.modifiers['song'].time = 1.; return ob

# ------------------------------------------------ light
def lamp(kind, at, col, power, size=.3, look=None, name='den'):
    l = bpy.data.lights.new(name, kind); l.color = tuple(col); l.energy = power
    if kind == 'SUN': l.angle = size
    elif kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = put(bpy.data.objects.new(name, l)); o.location = P(at)
    if look is not None: o.rotation_euler = (P(look) - P(at)).to_track_quat('-Z', 'Y').to_euler()
    return o
def aim(o, at, look): o.location = P(at); o.rotation_euler = (P(look) - P(at)).to_track_quat('-Z', 'Y').to_euler()

# ------------------------------------------------ sparks, smoke, rays: flat cards that face the lens, rebuilt for every picture
class Cards:
    """kind: spark (a hot dot, stretched along its way), smoke (soft torn puff), flame, ring, streak"""
    def __init__(s, name, kind):
        s.kind = kind; m = new_mat(name); n = N(m); uv = n.attr('uv'); col = n.attr('Mau'); a = n.fac('own'); sd = n.fac('ao'); q = n('ShaderNodeSeparateXYZ', uv); x, y = q, q.node.outputs[1]; r = n('ShaderNodeVectorMath', uv, operation='LENGTH', out=1)
        if kind == 'spark': k = n.m('POWER', n.m('SUBTRACT', 1., r, clamp=True), 1.6)
        elif kind == 'smoke': w = n.noise(n('ShaderNodeCombineXYZ', n.m('ADD', x, n.m('MULTIPLY', sd, 91.)), y, n.m('MULTIPLY', sd, 37.)), 1.7, 6., .6, .4); k = n.m('MULTIPLY', n.step(1., .15, n.m('ADD', r, n.m('MULTIPLY', n.m('SUBTRACT', w, .5), 1.1))), n.step(.30, .68, w))
        elif kind == 'flame':
            T = n('ShaderNodeValue'); n.nt.nodes[-1].name = 'gio'; w = n.noise(n('ShaderNodeCombineXYZ', n.m('ADD', n.m('MULTIPLY', x, 1.7), n.m('MULTIPLY', sd, 91.)), n.m('SUBTRACT', y, n.m('MULTIPLY', T, 2.6)), n.m('MULTIPLY', T, .7)), 1.5, 5., .6, .5); up = n.m('MULTIPLY', n.m('ADD', y, 1.), .5); wide = n.m('MULTIPLY', n.m('SUBTRACT', 1., up), .75); k = n.step(.42, -.05, n.m('ADD', n.m('SUBTRACT', n.m('ABSOLUTE', n.m('ADD', x, n.m('MULTIPLY', n.m('SUBTRACT', w, .5), n.m('MULTIPLY', up, 1.6)))), wide), n.m('MULTIPLY', n.m('SUBTRACT', .6, w), 1.1))); k = n.m('MULTIPLY', k, n.step(-1., -.8, y)); col = n.blend(n.step(.35, 1., k), col, (1., .72, .30))
        elif kind == 'ring': w = n.noise(n.mul(uv, 3.), 1., 5.); k = n.m('MULTIPLY', n.step(.80, .955, r), n.step(1., .965, r)); k = n.m('MULTIPLY', k, n.m('ADD', .35, w))
        elif kind == 'streak': k = n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1., n.m('ABSOLUTE', y), clamp=True), 2.4), n.step(1., .2, n.m('ABSOLUTE', x)))
        k = n.m('MULTIPLY', k, n.m('MINIMUM', a, 1.)); g = n.m('MAXIMUM', a, 1.) if kind != 'smoke' else 1.
        n('ShaderNodeOutputMaterial', n('ShaderNodeMixShader', k, n('ShaderNodeBsdfTransparent'), n('ShaderNodeEmission', col, g))); s.mat = m; s.ob = put(bpy.data.objects.new(name, bpy.data.meshes.new(name))); s.ob.visible_shadow = False; s.ob.visible_diffuse = kind != 'smoke'; s.name = name
    def lay(s, p, size, col, power, cam, vel=None, seed=None, flat=None, tall=1., spin=None):
        """p (n,3) places in the game's metres, size, col, power: one or n; vel: way and length of the streak; flat: a normal for cards that lie on something."""
        p = np.atleast_2d(np.asarray(p, float)); k = len(p); size = np.broadcast_to(size, k).astype(float); col = np.broadcast_to(col, (k, 3)); power = np.broadcast_to(power, k); seed = np.arange(k) * .618 % 1 if seed is None else np.broadcast_to(seed, k); eye = np.asarray(cam, float)
        if flat is not None: f = np.broadcast_to(np.asarray(flat, float), (k, 3)); a = np.cross(f, np.where(np.abs(f[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]])); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(f, a)
        else:
            f = eye - p; f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-6)
            if vel is not None: b = np.broadcast_to(np.asarray(vel, float), (k, 3)); L = np.linalg.norm(b, axis=1, keepdims=True); b = b / np.maximum(L, 1e-6); a = np.cross(b, f); a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6); b = b * np.maximum(1., L / np.maximum(size[:, None], 1e-6))
            else: a = np.cross([0, 1., 0], f); a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6); b = np.cross(f, a) if tall == 1. else np.tile([0, 1., 0], (k, 1))
        if spin is not None: c, z = np.cos(spin), np.sin(spin); c, z = np.broadcast_to(c, k)[:, None], np.broadcast_to(z, k)[:, None]; a, b = a * c + b * z, b * c - a * z
        S = size[:, None]; b = b * tall; v = np.stack([p - a * S - b * S, p + a * S - b * S, p + a * S + b * S, p - a * S + b * S], 1).reshape(-1, 3); F = np.arange(k * 4).reshape(-1, 4); uv = np.tile([[-1., -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], (k, 1)); old = s.ob.data
        s.ob.data = mesh_of(s.name, (v @ C.T), F, None, [s.mat], None, uv=uv.astype('f4'), Mau=np.repeat(np.c_[col, np.ones(k)], 4, 0).astype('f4'), own=np.repeat(power, 4).astype('f4'), ao=np.repeat(seed, 4).astype('f4')); bpy.data.meshes.remove(old); s.ob.hide_render = False
    def off(s): s.ob.hide_render = True
def clock(t):
    for m in bpy.data.materials:
        if m.node_tree and 'gio' in m.node_tree.nodes: m.node_tree.nodes['gio'].outputs[0].default_value = t
def tube(paths, r, col, power, name='tia', keep={}):      # bolts of lightning, threads: lines with a thickness that glow
    m = keep.get(name)
    if m is None or m.name not in bpy.data.materials: m = keep[name] = new_mat(name); n = N(m); n('ShaderNodeOutputMaterial', n('ShaderNodeEmission', n.attr('Mau'), n.fac('own')))
    V, F, c, w = [], [], [], []; o = 0
    for i, p in enumerate(paths):
        p = np.asarray(p, float); k = len(p); d = np.gradient(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); a = np.cross(d, [.31, .82, .47]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(d, a); rr = np.broadcast_to(r[i] if hasattr(r, '__len__') else r, k)[:, None]
        for j in range(5): q = 2 * np.pi * j / 5; V.append(p + (a * math.cos(q) + b * math.sin(q)) * rr)
        for j in range(5): x = np.arange(k - 1); F.append(np.stack([o + j * k + x, o + ((j + 1) % 5) * k + x, o + ((j + 1) % 5) * k + x + 1, o + j * k + x + 1], 1))
        o += 5 * k; c.append(np.tile(np.broadcast_to(col[i] if np.ndim(col) == 2 else col, (1, 3)), (5 * k, 1))); w.append(np.full(5 * k, power[i] if hasattr(power, '__len__') else power))
    ob = bpy.data.objects.get(name) or put(bpy.data.objects.new(name, bpy.data.meshes.new(name))); old = ob.data; c = np.concatenate(c); ob.data = mesh_of(name, np.concatenate(V) @ C.T, np.concatenate(F), None, [m], None, Mau=np.c_[c, np.ones(len(c))].astype('f4'), own=np.concatenate(w).astype('f4')); bpy.data.meshes.remove(old); ob.hide_render = False; return ob
