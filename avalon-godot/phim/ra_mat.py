"""Two short films for a boss, made in Blender: how he comes (8a) and how he turns from play 1 to play 2 (8b). The number is his throne.
godot --headless --path . -s phim/xuat.gd -- phim/so trum_08        his two bodies as numbers
python ra_mat.py 8a[.SHOT] OUT [w=1280] [s=20] [step=1] [part=0/1] [at=1.5]     pictures, 24 a second; then ra_mat_ghep.py: names, sound, one file"""
from dung import *
import dung, kho, re
AMB, ICE, FIRE = np.array([1., .50, .12]), np.array([.42, .62, 1.]), np.array([1., .24, .04])
R = lambda seed: np.random.default_rng(seed)
def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ------------------------------------------------ night
def night(name, up, tint, cloud, glow, W=4096, rad=.150, seed=1):
    """A sky with one great moon low over the fields, behind torn clouds."""
    M = np.array([0, math.sin(up), -math.cos(up)]); path = os.path.join(TMP, '%s_%d.exr' % (name, W))
    if not os.path.exists(path):
        H = W // 2; th = np.pi - (np.arange(W) + .5) / W * 2 * np.pi; ph = (np.arange(H) + .5) / H * np.pi - np.pi / 2; th, ph = np.meshgrid(th, ph); v = np.stack([np.cos(ph) * np.cos(th), np.sin(ph), -np.cos(ph) * np.sin(th)], -1); y = v[..., 1]; an = np.arccos(np.clip(v @ M, -1, 1)); S = smooth; tint = np.array(tint)
        col = tint * (.010 + .045 * np.exp(-np.abs(y) * 5.))[..., None]; r = R(3); k = 4200; m = r.random(k) ** 7 * 3 + .06; col[r.integers(H // 2, H, k), r.integers(0, W, k)] += np.array([.8, .88, 1.]) * m[:, None]
        rx = np.array([1., 0, 0]); ry = np.cross(rx, M) * -1; p = np.stack([(v @ rx) / rad, (v @ ry) / rad], -1); e = np.clip(1 - (p ** 2).sum(-1), 0, 1) ** .5; q = p * 1.5 + 7; mare = S(.42, .62, fbm(q, 5, 21)); pock = fbm(q * 5, 4, 5); face = (1.05 - .55 * mare) * (.75 + .5 * pock) * (.45 + .55 * e); disc = (1 - S(rad * .992, rad * 1.004, an)) * (v @ M > 0)
        moon = glow * face[..., None] * disc[..., None]; o = np.maximum(an - rad, 0); halo = glow * (np.exp(-o * 30) * .42 + np.exp(-o * 8) * .13 + np.exp(-o * 2.6) * .035)[..., None]
        g = np.stack([v[..., 0], v[..., 2]], -1) / (np.abs(y) + .10)[..., None]; w1 = fbm(g * .8 + 3, 4, 9); c = fbm(g * np.array([.55, 1.5]) + w1[..., None] * 1.1, 7, seed); den = S(.46, .66, c) * S(-.01, .10, y); edge = S(.40, .54, c) * (1 - S(.54, .70, c)) * S(-.01, .1, y)
        body = np.array(cloud) * (.35 + .9 * S(.4, .8, c))[..., None] + glow * (edge * np.exp(-an * 3.6) * .34 + den * np.exp(-an * 2.6) * .035)[..., None]; col = (col + halo + moon) * (1 - den * .90)[..., None] + body * den[..., None]; col = np.where(y[..., None] < -.02, tint * .012, col)
        im = bpy.data.images.new('t', W, H, float_buffer=True, alpha=False); im.pixels.foreach_set(np.concatenate([col, np.ones(col.shape[:2] + (1,))], -1).astype('f4').ravel()); im.filepath_raw = path; im.file_format = 'OPEN_EXR'; im.save(); bpy.data.images.remove(im)
    kho.SUN = M; return path

# ------------------------------------------------ meshes that change with every picture
def dull(name, col=None, rough=.6, spec=.5, metal=0., glow=True):
    m = new_mat(name); n = N(m); c = n.attr('Mau') if col is None else col; i = {'Base Color': c, 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec}
    if glow: i['Emission Color'] = n.attr('hot'); i['Emission Strength'] = 1.
    finish(n, n('ShaderNodeBsdfPrincipled', i=i)); return m
class Swarm:
    """Crows by the hundred: a body, a beak, a fan of a tail, two wings of two joints with torn tips."""
    def __init__(s, name='bay'):
        V, F, A = [], [], []      # A: side (-1, 0, 1)
        def add(v, f, a): o = sum(len(q) for q in V); V.append(np.array(v, float)); F.extend([[i + o for i in q] for q in f]); A.extend([a] * len(v))
        ring = lambda z, rx, ry, y=0.: [[math.cos(k * math.pi / 3) * rx, y + math.sin(k * math.pi / 3) * ry, z] for k in range(6)]
        prof = [(-.24, .015, .012, .0), (-.12, .055, .045, .0), (.02, .070, .062, -.004), (.14, .052, .050, .008), (.20, .042, .042, .020), (.255, .036, .034, .024), (.285, .016, .017, .018), (.355, .002, .003, .004)]; v = sum([ring(*q) for q in prof], []); add(v, [[i * 6 + k, i * 6 + (k + 1) % 6, i * 6 + 6 + (k + 1) % 6, i * 6 + 6 + k] for i in range(len(prof) - 1) for k in range(6)], 0)
        add([[-.03, 0, -.18], [.03, 0, -.18], [.10, .005, -.42], [.035, .01, -.46], [-.035, .01, -.46], [-.10, .005, -.42]], [[0, 1, 2, 3], [0, 3, 4, 5]], 0)
        for sd in (-1, 1):
            x = lambda *q: [[a * sd, 0, b] for a, b in q]
            add(x((.03, .10), (.18, .17), (.32, .13), (.32, -.13), (.18, -.19), (.03, -.13)), [[0, 1, 4, 5], [1, 2, 3, 4]], sd)
            for k in range(6): a0 = -.06 + .175 * k; b = lambda u, w, a_=a0: (.31 + math.cos(a_) * u + math.sin(a_) * w, .105 - .042 * k - math.sin(a_) * u + math.cos(a_) * w); L = .47 - .035 * k; add(x(b(-.02, .034), b(L * .7, .042), b(L, .004), b(L * .75, -.040), b(-.02, -.034)), [[0, 1, 2, 3], [0, 3, 4, 4]], sd)
        s.V, s.F, s.A = np.concatenate(V), F, np.array(A); s.F = np.array([q if len(q) == 4 else q + q[-1:] for q in F]); t = np.concatenate([s.F[:, [0, 1, 2]], s.F[:, [0, 2, 3]]]); s.F = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; s.name = name; s.mat = dull(name, rough=.42, spec=.6); s.ob = put(bpy.data.objects.new(name, bpy.data.meshes.new(name)))
    def lay(s, p, d, size=1., beat=0., fold=0., hot=0., bank=0.):
        """p, d (n,3): where and which way; beat: phase of the wings; fold 0..1: wings laid to the body; hot: how much they burn"""
        p = np.atleast_2d(p); n = len(p); size = np.broadcast_to(size, n) * smooth(2.6, 4.2, np.linalg.norm(p - lens.at, axis=1)); d = unit(np.broadcast_to(d, (n, 3))); size = np.broadcast_to(size, n); beat = np.broadcast_to(beat, n); fold = np.broadcast_to(fold, n); hot = np.broadcast_to(hot, n); bank = np.broadcast_to(bank, n)
        side = unit(np.cross([0, 1., 0], d) + 1e-6); up = np.cross(d, side); c, z = np.cos(bank)[:, None], np.sin(bank)[:, None]; side, up = side * c + up * z, up * c - side * z
        V = np.repeat(s.V[None], n, 0); W = s.A != 0; x = np.abs(V[:, W, 0]); a1 = np.where(fold > 0, -1.1 * fold, .15 + .75 * np.sin(beat))[:, None]; a2 = np.where(fold > 0, -.3, a1[:, 0] + .55 * np.sin(beat - 1.1))[:, None]; x1, x2 = np.minimum(x, .30), np.maximum(x - .30, 0); k = (1 - .75 * fold)[:, None]
        nx = (np.cos(a1) * x1 + np.cos(a2) * x2) * k + .0; V[:, W, 1] = np.sin(a1) * x1 + np.sin(a2) * x2; V[:, W, 0] = nx * s.A[W]; V[:, W, 2] = V[:, W, 2] - x2 * 1.1 * fold[:, None]
        v = p[:, None] + (side[:, None] * V[..., :1] + up[:, None] * V[..., 1:2] + d[:, None] * V[..., 2:]) * size[:, None, None]; m = len(s.V); f = (s.F[None] + np.arange(n)[:, None, None] * m).reshape(-1, 3); g = np.repeat(np.array([[.010, .012, .020, 1]]), n * m, 0); e = np.repeat(hot, m)[:, None] * np.tile(np.abs(s.V[:, :1]) * 2.2 + .15, (n, 1)); old = s.ob.data
        s.ob.data = mesh_of(s.name, v.reshape(-1, 3) @ C.T, f, None, [s.mat], None, Mau=g.astype('f4'), hot=np.c_[e * FIRE, np.ones(n * m)].astype('f4')); s.ob.data.polygons.foreach_set('use_smooth', np.zeros(len(f), bool)); bpy.data.meshes.remove(old); s.ob.hide_render = False
    def off(s): s.ob.hide_render = True
class Fire(Cards):
    """A tongue of fire: wide and clear at the foot, white at the heart, torn to red tips that end inside the card."""
    def __init__(s, name):
        super().__init__(name, 'spark'); s.kind = 'flame'; m = new_mat(name + '_'); n = N(m); uv = n.attr('uv'); a = n.fac('own'); sd = n.fac('ao'); x = n('ShaderNodeSeparateXYZ', uv); y = x.node.outputs[1]; T = n('ShaderNodeValue'); n.nt.nodes[-1].name = 'gio'; up = n.m('MULTIPLY', n.m('ADD', y, 1.), .5)
        w = n.noise(n('ShaderNodeCombineXYZ', n.m('ADD', n.m('MULTIPLY', x, 1.5), n.m('MULTIPLY', sd, 91.)), n.m('SUBTRACT', n.m('MULTIPLY', y, 1.1), n.m('MULTIPLY', T, 2.4)), n.m('MULTIPLY', T, .6)), 1.6, 5., .6, .5); bend = n.m('ABSOLUTE', n.m('ADD', x, n.m('MULTIPLY', n.m('SUBTRACT', w, .5), n.m('MULTIPLY', up, 2.2))))
        wide = n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1., up, clamp=True), .8), .62); d = n.m('SUBTRACT', n.m('SUBTRACT', 1., n.m('DIVIDE', bend, n.m('ADD', wide, .02)), clamp=True), n.m('MULTIPLY', n.m('MULTIPLY', up, 1.5), n.m('SUBTRACT', 1., w)), clamp=True); d = n.m('MULTIPLY', d, n.m('MULTIPLY', n.step(1., .72, up), n.step(0., .22, up)))
        own = n.attr('Mau'); col = n.blend(n.step(.02, .30, d), n.mul(own, (.75, .22, .22)) if name in ('ngon_lua', 'vong_lua') and film[0] == '8' else n.mul(own, .55), own); col = n.blend(n.step(.28, .75, d), col, n('ShaderNodeVectorMath', own, (.16, .36, .14), operation='ADD')); k = n.m('MULTIPLY', n.step(.0, .28, d), n.m('MINIMUM', a, 1.)); n('ShaderNodeOutputMaterial', n('ShaderNodeMixShader', k, n('ShaderNodeBsdfTransparent'), n('ShaderNodeEmission', col, n.m('ADD', .5, n.m('MULTIPLY', d, n.m('MULTIPLY', a, 4.)))))); s.mat = m
class Down:
    """Loose feathers, each a bent blade with a shaft."""
    def __init__(s, name='long_vu'):
        t = np.linspace(0, 1, 8); w = .17 * np.sin(np.pi * np.clip(t * .88 + .08, 0, 1)) ** .6; w[0] = .012; V = [[x * w[i], -.10 * abs(x) * w[i] * 4 - .22 * t[i] ** 2, t[i] - .45] for i in range(8) for x in (-1, 0, .75)]; s.V = np.array(V); s.F = np.array([[i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3] for i in range(7) for k in range(2)]); s.t = np.repeat(t, 3); s.e = np.tile([1, 0, 1], 8); s.name = name; s.mat = dull(name, rough=.38, spec=.7); s.ob = put(bpy.data.objects.new(name, bpy.data.meshes.new(name)))
    def lay(s, p, turn, size, hot=0.):      # turn (n,3): an axis times an angle
        n = len(p); size = np.broadcast_to(size, n) * smooth(1.1, 2.2, np.linalg.norm(p - lens.at, axis=1)); a = np.linalg.norm(turn, axis=1); ax = turn / np.maximum(a, 1e-6)[:, None]; Q = qrot(np.c_[ax * np.sin(a / 2)[:, None], np.cos(a / 2)]); m = len(s.V); v = p[:, None] + np.einsum('nij,mj->nmi', Q, s.V) * np.broadcast_to(size, n)[:, None, None]; f = (s.F[None] + np.arange(n)[:, None, None] * m).reshape(-1, 4); h = np.repeat(np.broadcast_to(hot, n), m) * np.tile(np.where(s.e > 0, .25 + 1.3 * s.t ** 2, 1.6), n); old = s.ob.data
        s.ob.data = mesh_of(s.name, v.reshape(-1, 3) @ C.T, f, None, [s.mat], None, Mau=np.repeat(np.array([[.012, .014, .024, 1]]), n * m, 0).astype('f4'), hot=np.c_[h[:, None] * FIRE * 5, np.ones(n * m)].astype('f4')); bpy.data.meshes.remove(old); s.ob.hide_render = False
    def off(s): s.ob.hide_render = True

# ------------------------------------------------ the burnt churchyard
def still(name, parts, mat):      # many small meshes laid down as one: [(v, f), ...]
    o = 0; V, F = [], []
    for v, f in parts: V.append(v); F.append(np.asarray(f) + o); o += len(v)
    v = np.concatenate(V); return put(bpy.data.objects.new(name, mesh_of(name, v @ C.T, np.concatenate(F), None, [mat], None, Mau=np.tile(np.array([[.1, .1, .1, 1]], 'f4'), (len(v), 1)))))
def beam_(a, b, r, r2=None, seed=0, seg=9):      # a charred timber, or a branch
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, seg); d = unit(b - a); u = unit(np.cross(d, [.3, .1, .9])); w = np.cross(d, u); g = R(seed); k = 7; q = np.arange(k) * 2 * np.pi / k; rr = (r + ((r if r2 is None else r2) - r) * t)[:, None] * (1 + g.normal(0, .13, (seg, k))); v = (a + (b - a) * t[:, None])[:, None] + (u * np.cos(q)[:, None] + w * np.sin(q)[:, None])[None] * rr[..., None]; i = np.arange(seg - 1)[:, None] * k + np.arange(k); j = np.arange(seg - 1)[:, None] * k + (np.arange(k) + 1) % k
    return v.reshape(-1, 3), np.stack([i, j, j + k, i + k], -1).reshape(-1, 4)
def slab(w, h, d, seed):      # a gravestone with a round head, chipped
    n = 26; g = R(seed); a = np.linspace(0, math.pi, n - 2); top = np.c_[np.cos(a) * w, h - w * .8 + np.sin(a) * w * .8]; out = np.r_[[[w, -.4]], top, [[-w, -.4]]]; out *= 1 + g.normal(0, .010, out.shape); V, F = [], []
    for z, k in ((-d, .955), (-d * .86, 1.), (d * .86, 1.), (d, .955)): V.append(np.c_[(out - [0, h / 2]) * k + [0, h / 2], np.full(n, z)])
    mid = [np.c_[(out - [0, h / 2]) * 0 + [0, h / 2], np.full(n, z)] for z in (-d, d)]; V = [mid[0]] + V + [mid[1]]; v = np.concatenate(V)
    for r in range(5): i = np.arange(n); j = (i + 1) % n; F.append(np.stack([r * n + i, r * n + j, r * n + n + j, r * n + n + i], 1))
    return v, np.concatenate(F)
def rune(g):      # one scraped letter: a stem and what branches from it, about one high
    out = [np.array([[0, 0], [0, 1.]])]
    for _ in range(g.integers(1, 4)): y = g.uniform(.2, .95); s = g.choice([-1, 1]); out.append(np.array([[0, y], [s * g.uniform(.25, .45), y + g.uniform(-.35, .35)]]))
    return out
class Yard:
    def __init__(s):
        g = R(8); n = 320; u = np.linspace(-1, 1, n); q = np.sign(u) * np.abs(u) ** 1.9 * 70; x, z = np.meshgrid(q, q); p = np.stack([x, z], -1); h = s.height(x, z); v = np.stack([x, h, z], -1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * n + np.arange(n - 1); f = np.stack([i, i + n, i + n + 1, i + 1], -1).reshape(-1, 4)
        m = new_mat('tro'); k = N(m); w = k('ShaderNodeNewGeometry'); big = k.noise(w, .5, 6.); fine = k.noise(w, 7., 8., .65); grit = k.noise(w, 60., 3.); wet = k.step(.52, .64, k.noise(w, .33, 5.)); col = k.blend(k.step(.35, .7, fine), (.010, .010, .013), (.085, .085, .095)); col = k.mul(col, k.m('ADD', .35, big)); col = k.mul(col, k.m('SUBTRACT', 1., k.m('MULTIPLY', wet, .6))); rough = k.m('SUBTRACT', .85, k.m('MULTIPLY', wet, .73))
        cr = k('ShaderNodeTexVoronoi', i={'Vector': k('ShaderNodeVectorMath', k.mul(w, .75), k('ShaderNodeVectorMath', k('ShaderNodeTexNoise', i={'Vector': w, 'Scale': 1.6, 'Detail': 4.}, out=1), (.55, .55, 0.), operation='MULTIPLY'), operation='ADD'), 'Scale': 1.}, feature='DISTANCE_TO_EDGE'); flat = k.mul(w, (1., 1., 0.)); far = k('ShaderNodeVectorMath', flat, operation='LENGTH', out=1)
        reach = k('ShaderNodeValue'); k.nt.nodes[-1].name = 'song'; reach.default_value = 0.; heat = k('ShaderNodeValue'); k.nt.nodes[-1].name = 'nhip'; heat.default_value = 0.; line = k.m('SUBTRACT', 1., k.step(.0, .050, cr)); lit = k.m('MULTIPLY', k.m('MULTIPLY', line, k.m('SUBTRACT', 1., k.step(-1.2, 0., k.m('SUBTRACT', far, reach)))), k.step(.36, .56, k.noise(w, 1.1, 4.)))
        em = k.mul((1., .30, .05), k.m('MULTIPLY', lit, heat)); hgt = k.m('ADD', k.m('MULTIPLY', fine, .8), k.m('ADD', k.m('MULTIPLY', grit, .12), k.m('MULTIPLY', line, -.5))); finish(k, k('ShaderNodeBsdfPrincipled', i={'Base Color': col, 'Roughness': rough, 'Emission Color': em, 'Emission Strength': 1., 'Normal': k('ShaderNodeBump', i={'Strength': .7, 'Distance': .06, 'Height': hgt})})); s.soil = m; put(bpy.data.objects.new('dat', mesh_of('dat', v @ C.T, f, None, [m])))
        m = new_mat('bia'); k = N(m); w = k('ShaderNodeNewGeometry'); a, b = k.noise(w, 2.4, 6.), k.noise(w, 22., 6.); run = k.noise(k.mul(w, (5., 5., .5)), 1., 4.); col = k.mul((.16, .165, .18), k.m('ADD', .25, k.m('MULTIPLY', a, 1.1))); col = k.blend(k.step(.55, .75, run), col, (.015, .017, .016)); finish(k, k('ShaderNodeBsdfPrincipled', i={'Base Color': col, 'Roughness': k.m('ADD', .35, k.m('MULTIPLY', b, .5)), 'Normal': k('ShaderNodeBump', i={'Strength': .6, 'Distance': .03, 'Height': k.m('ADD', a, b)})})); stone = m
        m = new_mat('than'); k = N(m); w = k('ShaderNodeNewGeometry'); v_ = k('ShaderNodeTexVoronoi', i={'Vector': k.mul(w, (9., 9., 4.)), 'Scale': 1.}, feature='DISTANCE_TO_EDGE'); b = k.noise(w, 30., 5.); e = k.m('MULTIPLY', k.m('SUBTRACT', 1., k.step(0., .07, v_)), k.step(.55, .7, k.noise(w, .9, 4.))); s.coal = m; finish(k, k('ShaderNodeBsdfPrincipled', i={'Base Color': k.mul((.03, .027, .026), k.m('ADD', .4, b)), 'Roughness': .62, 'Emission Color': k.mul((1., .16, .02), k.m('MULTIPLY', e, 5.)), 'Emission Strength': 1., 'Normal': k('ShaderNodeBump', i={'Strength': .8, 'Distance': .02, 'Height': k.m('ADD', v_, b)})}))
        # stones in broken rings round the open middle, all turned to it; the first row is what the camera passes
        s.stones = []; parts = []; k = 0
        for ring, cnt in ((6.6, 9), (9.4, 13), (12.8, 17), (17., 20)):
            for i in range(cnt):
                a = (i + .5 + g.uniform(-.28, .28)) / cnt * 2 * np.pi; r = ring + g.uniform(-.7, .7); at = V3(math.sin(a) * r, 0, math.cos(a) * r)
                if abs(at[0]) < 2.6 and at[2] > 0: continue      # the way in stays open
                at[1] = float(s.height(at[0], at[2])); w_, h_ = g.uniform(.34, .52), g.uniform(.85, 1.5); yaw = math.atan2(-at[0], -at[2]) + g.uniform(-.35, .35); tilt = g.normal(0, .10, 2); v, f = slab(w_, h_, .085, 100 + k); k += 1; Q = qrot(qax((0, 1, 0), yaw)) @ qrot(qax((1, 0, 0), tilt[0])) @ qrot(qax((0, 0, 1), tilt[1])); parts.append((v @ Q.T + at, f)); s.stones.append((at, Q, w_, h_))
        still('cac_bia', parts, stone); parts = []; sd = 0
        for cx, cz, yaw, w_, d_, hh in ((-13, -15, .35, 5., 6., 3.), (12.5, -18, -.3, 6., 7., 3.4), (-24, -8, 1.1, 5., 7., 3.), (23, -7, -1., 5., 6., 3.2), (1.5, -34, 0., 7., 8., 4.)):      # what is left of the houses
            Q = qrot(qax((0, 1, 0), yaw)); T = lambda x, y, z: Q @ V3(x, y, z) + V3(cx, 0, cz)
            for i in range(4):
                z = -d_ / 2 + d_ * i / 3
                for sg in (-1, 1): sd += 1; top = hh * g.uniform(.45, 1.); parts.append(beam_(T(sg * w_ / 2, -.4, z), T(sg * w_ / 2 + g.normal(0, .15), top, z), .13, .09, sd)); g.random() < .72 and top > hh * .7 and parts.append(beam_(T(sg * w_ / 2, top, z), T(sg * .1, hh + w_ * .55 * g.uniform(.8, 1.), z + g.normal(0, .2)), .10, .06, sd + 500))
            parts.append(beam_(T(0, hh + w_ * .5, -d_ / 2), T(.3, hh + w_ * .42, d_ / 6), .10, .07, sd + 900)); parts.append(beam_(T(-w_ / 2, hh * .8, -d_ / 2), T(-w_ / 2, hh * .7, d_ / 2), .10, .07, sd + 901)); [parts.append(beam_(T(g.uniform(-w_, w_) * .5, .1, g.uniform(-d_, d_) * .5), T(g.uniform(-w_, w_) * .6, g.uniform(.1, 1.2), g.uniform(-d_, d_) * .6), .10, .06, sd + 910 + j)) for j in range(5)]
        def tree(a, d, L, r, k):
            b = a + d * L; parts.append(beam_(a, b, r, r * .68, g.integers(1 << 30), 5))
            if k: [tree(b, unit(d + g.normal(0, .48, 3) + (0, .10, 0)), L * g.uniform(.62, .84), r * .66, k - 1) for _ in range(2 if k > 1 else 3)]
        for x, z, L in ((-7.6, -9.5, 1.9), (8.6, -11., 2.2), (-17, 3, 2.), (16.5, 1, 2.1), (4.5, -24, 2.3)): tree(V3(x, -.3, z), unit(V3(g.normal(0, .1), 1, 0)), L, .20, 5)
        still('go_chay', parts, s.coal); s.fires = [V3(-13, .3, -15), V3(12.5, .3, -18), V3(-24, .3, -8), V3(23, .3, -7), V3(1.5, .3, -34)]
        s.sun = lamp('SUN', (0, 0, 0), ICE, 2.6, .05, name='trang'); s.key = lamp('AREA', (4.5, 3.4, 8), ICE, 160, 4, look=(0, 2, 0), name='mat'); s.rl = lamp('AREA', (-6, 5.5, -5.5), ICE, 900, 2.5, look=(0, 2.4, 0), name='ria_trai'); s.rr = lamp('AREA', (6, 5.5, -5.5), ICE, 900, 2.5, look=(0, 2.4, 0), name='ria_phai'); s.low = lamp('POINT', (0, .5, 1.2), AMB, 0, .5, name='duoi'); s.pt = lamp('POINT', (0, 2, 1), AMB, 0, .4, name='lua'); s.fl = [lamp('POINT', q + V3(0, 1.4, 0), (1., .36, .10), 500, .8, name='chay') for q in s.fires]
        s.crow = Swarm(); s.crow2 = Swarm('dau'); s.down = Down(); s.fire = Fire('ngon_lua'); s.spark = Cards('tan_lua', 'spark'); s.mist = Cards('suong_thap', 'smoke'); s.puff = Cards('khoi', 'smoke'); s.ring = Cards('vong', 'ring'); s.ray = Cards('vet', 'streak'); s.dot = Cards('dom', 'spark'); s.sky_ = None; n = 420; s.em = (g.uniform([-16, 0, -20], [16, 9, 12], (n, 3)), g.uniform(.006, .018, n), g.uniform(3, 18, n), g.uniform(0, 6.3, (n, 3))); n = 46; s.fogs = (np.c_[g.uniform(-22, 22, n), g.uniform(.1, .9, n), g.uniform(-26, 6, n)], g.uniform(2.5, 5.5, n)); s.g = g
    @staticmethod
    def height(x, z): p = np.stack([np.asarray(x, float), np.asarray(z, float)], -1); r = np.hypot(x, z); return (.55 * (fbm(p * .16 + 40, 4, 5) - .5) + .10 * (fbm(p * .9 + 40, 4, 6) - .5)) * smooth(2.5, 9., r) + 1.2 * smooth(26, 60, r)
    def sky(s, kind):
        if s.sky_ != kind: s.path = night('trang_lanh3', math.radians(14), (.34, .52, 1.), (.012, .018, .034), np.array([.30, .38, .52])) if kind == 'lanh' else night('trang_mau3', math.radians(14), (1., .30, .14), (.030, .010, .008), np.array([.95, .20, .035])); s.bg = sky(s.path, 1.); s.sky_ = kind
        s.sun.rotation_euler = P(-kho.SUN).to_track_quat('-Z', 'Y').to_euler(); c = ICE if kind == 'lanh' else FIRE; s.sun.data.color = tuple(c); fog(**(dict(col=(.011, .018, .036), near=6, far=50, most=.70, low=0, thick=3.2) if kind == 'lanh' else dict(col=(.050, .011, .004), near=6, far=50, most=.70, low=0, thick=3.6)))
    def clear(s): [q.off() for q in (s.crow, s.crow2, s.down, s.puff, s.ring, s.ray, s.dot) + ((s.fire2,) if hasattr(s, 'fire2') else ())]; s.low.data.energy = s.pt.data.energy = 0; s.crack(0, 0); [setattr(bpy.data.objects.get(q), 'hide_render', True) for q in ('tia', 'ten') if bpy.data.objects.get(q)]
    def crack(s, heat, reach): n = s.soil.node_tree.nodes; n['nhip'].outputs[0].default_value = heat; n['song'].outputs[0].default_value = reach
    def rims(s, k, c=ICE, front=160): s.rl.data.energy = s.rr.data.energy = 2600 * k; s.rl.data.color = s.rr.data.color = tuple(c); s.key.data.energy = front * 3.2
    def air(s, t, embers=.5, mist=(.020, .031, .056), thick=.20, fires=1.):
        p, z, e, w = s.em; wd = V3(1.0, .7, .5); lo, hi = V3(-16, 0, -20), V3(16, 9, 12); q = lo + (p + wd * t + .4 * np.sin(w + t * 1.4) - lo) % (hi - lo); k = int(len(p) * embers); s.spark.lay(q[:k], z[:k], np.array([1., .26, .05]), e[:k] * (.6 + .4 * np.sin(t * 7 + w[:k, 0])), lens.at, vel=wd * .04 + .02 * np.cos(w[:k] + t)) if k else s.spark.off()
        q, z = s.fogs; c = q + V3(.35, 0, .12) * t; far = smooth(1.5, 7., np.linalg.norm(c - lens.at, axis=1)); s.mist.lay(c, z, np.array(mist), thick * far, lens.at, tall=.42)
        f = np.repeat(np.array(s.fires), 6, 0) + s.off_; s.fire.lay(f, np.tile([1.6, 1.1, .8, .7, 1.3, .6], 5), (1., .17, .022), 1.1 * fires, lens.at, tall=1.7); [setattr(l.data, 'energy', 500 * fires * (.85 + .15 * math.sin(t * 11 + i * 2))) for i, l in enumerate(s.fl)]; clock(t)
    off_ = np.tile(R(4).uniform([-2.6, .1, -2.4], [2.6, 1.0, 2.4], (6, 3)), (5, 1))
def strokes(paths, r, col, power, name='ten'): return tube([np.linspace(a[0], a[1], 4) for a in paths], r, col, power, name)
def glow(a, k, own=1.):      # how hot what shines on him is (eyes, cracks, names)
    for q in a.parts.values():
        for m in q['ob'].data.materials:
            if m.name.startswith('phat_sang'): [setattr(n.inputs[1], 'default_value', (9 * k,) * 3) for n in m.node_tree.nodes if n.type == 'VECT_MATH' and n.operation == 'MULTIPLY' and not n.inputs[1].is_linked]
YARD = {}
def yard(sky_='lanh'):
    if 'y' not in YARD: YARD['y'] = Yard(); YARD['a'] = Actor('trum_08', 1.); YARD['b'] = Actor('trum_08_2', 1.001)      # another power, so that each has materials of its own
    y, a, b = YARD['y'], YARD['a'], YARD['b']; y.clear(); a.hide(); b.hide(); y.sky(sky_); return y, a, b
def perched(y, t, leave=9e9):      # crows on the stones and what they do when they are startled
    g = R(12); i = np.arange(0, len(y.stones), 2); top = np.array([y.stones[k][0] + y.stones[k][1] @ V3(0, y.stones[k][3] + .05, 0) for k in i]); n = len(i); yaw = g.uniform(0, 6.3, n); d = np.c_[np.sin(yaw), np.full(n, .35), np.cos(yaw)]; u = np.maximum(t - leave - g.uniform(0, .35, n), 0)[:, None]; to = unit(V3(0, 9, -3) - top); w = np.minimum(u * 3, 1); return top + to * (3.2 * u + 5. * u * u) + (0, 1, 0) * np.sin(np.minimum(u * 2.5, 1.57)) * .5, unit(d * (1 - w) + to * w), 1.15, t * 26 + yaw * 3, np.where(u[:, 0] > 0, 0., 1.)
for f_ in ['ra_mat_%02d.py' % int(film[:-1])] + ['ra_mat_nga.py'] * (film[-1] == 'c'): exec(compile(open(os.path.join(HERE, f_), encoding='utf8').read(), f_, 'exec'))      # a: he comes, b: his second life, c: he falls

def depth(near=1.5, far=40.):      # for an AI that paints over the film: how far everything is, near is white. Sparks, mist, flames and glowing lines are left out
    m = bpy.data.materials.get('do_sau')
    if m is None: m = new_mat('do_sau'); n = N(m); z = n('ShaderNodeCameraData', out=1); v = n.m('DIVIDE', n.m('SUBTRACT', n.m('DIVIDE', 1., z), 1 / far), 1 / near - 1 / far, clamp=True); n('ShaderNodeOutputMaterial', n('ShaderNodeEmission', v, 1.))
    away = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and any(q and q.node_tree and any(k.type == 'BSDF_TRANSPARENT' for k in q.node_tree.nodes) or q and q.name.startswith(('soi_', 'tia', 'ten')) for q in o.data.materials)]; [setattr(o, 'hide_render', True) for o in away]
    layer = sc.view_layers[0]; w = sc.world; layer.material_override = m; sc.world = None; x = render(1); layer.material_override = None; sc.world = w; [setattr(o, 'hide_render', False) for o in away]; return np.clip(np.repeat(x[..., :1], 3, 2), 0, 1) ** (1 / 2.2)
class Nul:      # stands for the whole place when only the bodies matter
    def __getattr__(s, k):
        if k.startswith('__'): raise AttributeError(k)
        return s
    def __call__(s, *a, **k): return s
    def __getitem__(s, k): return s
    def __setitem__(s, k, v): pass
    def __iter__(s): return iter(())      # or a loop over it would never end
    def __setattr__(s, k, v): pass
    __lt__ = __gt__ = __le__ = __ge__ = lambda s, o: False
    __add__ = __radd__ = __mul__ = __rmul__ = __sub__ = __rsub__ = __truediv__ = __neg__ = lambda s, *a: s
def quick(W=640):      # the bodies alone, drawn flat in a moment, to judge how they move: kieu=dong
    import cv2; H = int(W * 804 / 1920) // 2 * 2; im = np.full((H, W, 3), (.10, .11, .13)); c = np.array(cam.matrix_world); R_, o = c[:3, :3], c[:3, 3]; f = cd.lens / 36 * W; tr = lambda v: (v @ C.T - o) @ R_; px = lambda q: np.c_[W / 2 + f * q[:, 0] / -q[:, 2], H / 2 - f * q[:, 1] / -q[:, 2]]; pic = (im * 255).astype(np.uint8)
    for u in np.arange(-14, 14.1, 1.):
        for q in (np.stack([np.full(57, u), np.zeros(57), np.linspace(-14, 14, 57)], 1), np.stack([np.linspace(-14, 14, 57), np.zeros(57), np.full(57, u)], 1)): q = tr(q); q = q[q[:, 2] < -.3]; len(q) > 1 and cv2.polylines(pic, [px(q).astype(np.int32)], False, (70, 66, 60), 1, cv2.LINE_AA)
    tri, col, dep = [], [], []
    for a in Actor.all_:
        for q in a.parts.values():
            if q['ob'].hide_render or 'now' not in q: continue
            v = tr(q['now']); F = q['f']; F = F[::1 + len(F) // 60000]; F = F[(v[F][:, :, 2] < -.05).all(1)]; n = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); sh = np.clip(.16 + .62 * np.abs(n @ unit(V3(-.5, .7, .6))) + .25 * np.abs(n[:, 0]), 0, 1); tri.append(px(v)[F]); dep.append(v[F][:, :, 2].mean(1)); col.append(sh)
    if tri:
        tri, col, dep = np.concatenate(tri), np.concatenate(col), np.concatenate(dep); g = np.array([(i, j, 3 - i - j) for i in range(4) for j in range(4 - i)]) / 3.; q = np.einsum('kj,fjc->kfc', g, tri).reshape(-1, 2); d = np.tile(dep, len(g)); c_ = np.tile(col, len(g)); Z = np.full(H * W, -1e9)      # each face as ten dots, the nearest wins
        for dx, dy in ((0, 0), (1, 1)):
            x, y = (q[:, 0] + dx * .7).astype(int), (q[:, 1] + dy * .7).astype(int); ok = (x >= 0) & (x < W) & (y >= 0) & (y < H) & (np.abs(q).max(1) < 9000); i = y[ok] * W + x[ok]; dd = d[ok]; cc = c_[ok]
            if not len(i): continue
            o_ = np.argsort(dd); i, dd, cc = i[o_], dd[o_], cc[o_]; last = np.full(H * W, -1); last[i] = np.arange(len(i)); m = last >= 0; m &= np.where(m, dd[last], -1e9) > Z; Z[m] = dd[last[m]]; pic.reshape(-1, 3)[m] = (cc[last[m], None] * np.array([215, 235, 235])).astype(np.uint8)
    return pic[:, :, ::-1] / 255.
class Kit:
    """kieu=ai: what another AI needs to paint over a film (bo_quay/). For every picture: mau (the colours, without flash, fade, grain; softer glow), sau (depth, near is white), mat_na (the boss white, all else black), net (outlines). What was left out is written to bu.json, so that lap.py can put it back."""
    def __init__(s):
        s.note = {}; s.path = os.path.join(OUT, 'bu%s.json' % A.get('part', '').replace('/', '_')); [os.makedirs(os.path.join(OUT, q), exist_ok=True) for q in ('mau', 'sau', 'mat_na', 'net')]; w, h = map(int, A.get('khung', '16:9').split(':')); sc.render.resolution_y = int(Wd * h / w) // 2 * 2
        m = s.mat = new_mat('do_ai'); n = N(m); z = n('ShaderNodeCameraData', out=1); near, far = 1.5, 40.; v = n.m('DIVIDE', n.m('SUBTRACT', n.m('DIVIDE', 1., z), 1 / far), 1 / near - 1 / far, clamp=True); g = n('ShaderNodeNewGeometry'); d = n('ShaderNodeVectorMath', g.node.outputs['Normal'], g.node.outputs['Incoming'], operation='DOT_PRODUCT', out=1); n('ShaderNodeOutputMaterial', n('ShaderNodeEmission', n('ShaderNodeCombineXYZ', v, n('ShaderNodeObjectInfo', out='Object Index'), n.m('ABSOLUTE', d)), 1.))
    def take(s, nm, no):
        import cv2; q = 'p%s-%05d.png' % (film, no); keep = {k: float(POST.get(k, 0)) for k in ('white', 'black', 'lid')}; POST.update(white=0., black=0., lid=0., bloom=POST['bloom'] * .6, rays=POST['rays'] * .6, grain=0.); save(develop(render(SMP), no), os.path.join(OUT, 'mau', q))
        mine = {id(p['ob']) for k in Actor.all_ for p in k.parts.values()}; [setattr(o, 'pass_index', int(id(o) in mine)) for o in bpy.data.objects]
        for k in Actor.all_:
            for p in k.parts.values(): p['ob'].pass_index = 1
        away = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and any(q_ and q_.node_tree and any(k.type == 'BSDF_TRANSPARENT' for k in q_.node_tree.nodes) or q_ and q_.name.startswith(('soi_', 'tia', 'ten')) for q_ in o.data.materials) and o.pass_index == 0]; [setattr(o, 'hide_render', True) for o in away]
        layer = sc.view_layers[0]; w = sc.world; dof = cd.dof.use_dof; layer.material_override = s.mat; sc.world = None; sc.cycles.use_denoising = False; cd.dof.use_dof = False; x = render(4); sc.cycles.use_denoising = True; cd.dof.use_dof = dof; layer.material_override = None; sc.world = w; [setattr(o, 'hide_render', False) for o in away]
        d = np.clip(x[..., 0], 0, 1) ** (1 / 2.2); b = np.clip(x[..., 1], 0, 1); f = np.clip(x[..., 2], 0, 1); u8 = lambda a: (a * 255).astype(np.uint8); c_, lab, st, _ = cv2.connectedComponentsWithStats((d > .03).astype(np.uint8)); bits = np.isin(lab, np.where(st[:, 4] < d.size * .0004)[0]) & (b < .5); d = np.where(bits, 0, d); f = np.where(bits, 0, f); three = lambda a: np.repeat(a[..., None], 3, 2); e = cv2.Canny(cv2.GaussianBlur(u8(d), (3, 3), 0), 12, 36) | cv2.Canny(cv2.GaussianBlur(u8(f), (3, 3), 0), 70, 170)
        for k, a in (('sau', d), ('mat_na', b), ('net', cv2.GaussianBlur(e, (3, 3), 0) / 255.)): save(three(a), os.path.join(OUT, k, q))
        s.note['%d' % no] = keep; s.write()
    def write(s):
        import json; old = json.load(open(s.path)) if os.path.exists(s.path) else {}; json.dump({**old, **s.note}, open(s.path, 'w'))
def portraits():      # kieu=nguoi: each of his two bodies alone before grey, from four sides, for an AI that has to know what he looks like
    a, b = yard('lanh')[1:]; [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.type in ('MESH', 'LIGHT', 'CURVE')]; W = bpy.data.worlds.new('xam'); W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.16, .165, .175, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 1.; sc.world = W; sc.render.resolution_x = sc.render.resolution_y = Wd; POST.clear(); post(bloom=.05, exp=1.15); POST['grain'] = 0.
    lamp('AREA', (5, 6, 7), (1., .96, .9), 1500, 5, look=(0, 2, 0), name='n1'); lamp('AREA', (-7, 4, 3), (.75, .85, 1.), 700, 5, look=(0, 2, 0), name='n2'); lamp('AREA', (0, 7, -7), (1., 1., 1.), 1800, 4, look=(0, 2, 0), name='n3')
    for k, c in (('man1', a), ('man2', b)):
        a.hide(); b.hide(); c.hide(False); c.world(c.pose('idle', .5), (0, 0, 0), 0); c.lay(); glow(c, .5); v = np.concatenate([p['now'] for p in c.parts.values() if 'now' in p and not p['ob'].hide_render]); lo, hi = np.percentile(v, .5, 0), np.percentile(v, 99.5, 0); mid = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2; h = c.bone('head')
        def fit(yaw, up, at): d = unit(V3(math.sin(yaw), up, math.cos(yaw))); sx = unit(np.cross([0, 1., 0], d)); q = v[::7] - at; return float((np.maximum(np.abs(q @ sx), np.abs(q @ np.cross(d, sx))) / .36 + q @ d).max()) * 1.06      # as near as he still fits
        for nm, yaw, at, dist, up in (('truoc', 0, mid, fit(0, .12, mid), .12), ('cheo', .7, mid, fit(.7, .18, mid), .18), ('sau_lung', math.pi - .35, mid, fit(math.pi - .35, .15, mid), .15), ('mat', .25, h, max(r * .95, 1.6), .05)): path = os.path.join(OUT, '%s-%s.png' % (k, nm)); lens(at + V3(math.sin(yaw) * dist, up * dist, math.cos(yaw) * dist), at, 50); save(develop(render(SMP), 0), path); print(path, flush=True)
def go():
    machine(); sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 28; i, n = map(int, A.get('part', '0/1').split('/')); base = 0; job = []
    for nm, (dur, f, sub) in SHOTS.items():
        if not nm.startswith(film + '.'): continue
        k = round(dur * FPS); job += [(nm, f, j / FPS, base + j) for j in (range(0, k, STEP) if 'at' not in A else [round(float(x) * FPS) for x in A['at'].split(',')])] if not only or nm == FILM else []; base += k
    kit = A.get('kieu') == 'ai' and Kit(); folder = os.path.join(OUT, 'net') if kit else OUT
    if A.get('kieu') == 'nguoi': return portraits()
    import song, vai; alive = A.get('song') != '0'; last = None; fast = A.get('kieu') == 'dong'; alive and song.wake(Actor)
    if fast: YARD['y'] = Nul(); Actor.flat = True; two = globals().get('BODY') or 'trum_08'; YARD['a'] = Actor(two, 1.); YARD['b'] = Actor(two + '_2', 1.001)
    if fast:
        def soft(fn):
            def g(*a, **k):
                try: return fn(*a, **k)
                except song.Seen: raise
                except Exception: return Nul()
            return g
        G = globals(); keep = {id(q[1]) for q in SHOTS.values()}; [G.__setitem__(k, soft(v)) for k, v in list(G.items()) if type(v).__name__ == 'function' and id(v) not in keep and k not in ('go', 'save', 'quick', 'yard')]
    for nm, f, t, no in job[i::n]:
        path = os.path.join(folder, 'p%s-%05d.png' % (film, no))
        if os.path.exists(path): continue
        t0 = time.time(); sky_ = 'mau' if nm in WARM else 'lanh'
        if alive and nm != last: song.NOW['shot'] = nm; song.NOW['part'] = (lambda *q: vai.part(int(re.match(r'\d+', film)[0]), *q)) if A.get('vai') != '0' else None; song.take_down((soft if fast else lambda q: q)(lambda j: f(j / FPS, *yard(sky_))), round(SHOTS[nm][0] * FPS)); last = nm; print('%s lives  %.1f s' % (nm, time.time() - t0), flush=True)
        song.NOW['f'] = round(t * FPS)
        if fast:
            two = []
            for q in ((-1, song.NOW['f']) if A.get('song') == '2' else (song.NOW['f'],)):      # song=2: left as it was, right alive
                song.NOW['f'] = q
                try: f(t, *yard(sky_))
                except Exception as e: err = e
                two.append(quick(Wd))
            save(np.concatenate(two, 1), path); continue
        f(t, *yard(sky_)); [setattr(m.cycles, 'emission_sampling', 'NONE') for m in bpy.data.materials]
        if kit: kit.take(nm, no); print('%s %.2f -> %05d  %.0f s' % (nm, t, no, time.time() - t0), flush=True); continue
        save(depth() if A.get('kieu') == 'sau' else develop(render(SMP), no), path); print('%s %.2f -> %05d  %.0f s' % (nm, t, no, time.time() - t0), flush=True)
if __name__ == '__main__': go()
