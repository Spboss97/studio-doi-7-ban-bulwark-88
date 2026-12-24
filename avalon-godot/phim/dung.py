"""The three opening films (COT-TRUYEN-MO-DAU.md, part 5), shot by shot.
python dung.py FILM[.SHOT] OUT [w=1920] [s=48] [step=1] [part=0/1] [at=1.5]     pictures of 24 a second; what is there already is not made again."""
import sys, time; from kho import *
A = dict(a.split('=') for a in sys.argv[3:] if '=' in a); FILM = sys.argv[1]; OUT = sys.argv[2]; Wd = int(A.get('w', 1920)); SMP = int(A.get('s', 48)); STEP = int(A.get('step', 1)); FPS = 24; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rng = np.random.default_rng(7); film, _, only = FILM.partition('.')
cd = bpy.data.cameras.new('may'); cam = put(bpy.data.objects.new('may', cd)); sc.camera = cam; cd.sensor_width = 36; cd.clip_end = 900; cd.clip_start = .02
def V3(*q): return np.array(q, float)
def shake(t, k, f=1.): return V3(*(k * (math.sin(t * f * a + b) + .6 * math.sin(t * f * a * 2.3 + b * 2)) for a, b in ((2.1, .3), (1.7, 2.1), (2.6, 4.4))))
class Lens:
    at = V3(0, 0, 0)
    def __call__(s, p, look, f=35, dof=None, stop=2.0, roll=0.): p = np.asarray(p, float); s.at = p; aim(cam, p, look); cam.rotation_euler.rotate_axis('Z', roll); cd.lens = f; cd.dof.use_dof = dof is not None; cd.dof.focus_distance = dof if dof else 10; cd.dof.aperture_fstop = stop; bpy.context.view_layer.update()
lens = Lens(); POST = {}
def post(**k): POST.clear(); POST.update(dict(bloom=.10, rays=.0, white=0., black=0., red=0., tone=(1., 1., 1.), exp=1., lid=0.), **k)

# ------------------------------------------------ what every shot on the cliff shares
class Castle:
    def __init__(s):
        s.parts = castle(); s.sea = sea(size=60, reps=9, res=int(A.get('sea', 12))); s.fire = Cards('ngon_lua', 'flame'); s.spark = Cards('tan_lua', 'spark'); s.mist = Cards('khoi', 'smoke'); s.ring = Cards('vong', 'ring'); s.beam = Cards('vet', 'streak'); s.dot = Cards('dom', 'spark'); s.lamps = {}
        s.sun = lamp('SUN', (0, 0, 0), (1., .42, .22), 2.4, .06, name='nhat_thuc'); s.key = lamp('AREA', (9, 9, 12), (.42, .58, 1.), 500, 5, look=(0, 1, 2), name='lanh'); s.rim = lamp('AREA', (-8, 5, -9), (1., .30, .12), 500, 3, look=(0, 1.5, 2), name='ria'); s.pt = [lamp('POINT', (0, -90, 0), (1, 1, 1), 0, .15, name='anh%d' % i) for i in range(3)]
        s.torch = [(sg * a, b, c) for sg in (-1, 1) for a, b, c in ((6.9, 5.05, -13), (17.8, 2.45, -3.1), (17.8, 2.45, 3.1), (17.8, 2.45, 9.6))]; s.tl = [lamp('POINT', V3(*q) + (0, .7, 0), (1., .40, .13), 240, .25, name='duoc') for q in s.torch]; n = 700; s.ember = (rng.uniform([-22, 0, -14], [22, 12, 13], (n, 3)), rng.uniform(.004, .014, n), rng.uniform(4, 26, n), rng.uniform(0, 6.3, (n, 3)))
        s.fl = lamp('AREA', (0, 26, 60), (.30, .40, .85), 0, 40, look=(0, 14, -15), name='xa'); s.up = None
    def heaven(s, hidden=1., up=38., power=1., back=False):
        k = (hidden, up, back); s.bg = sky(sky_image(hidden, int(A.get('sky', 6144)), up_=math.radians(up), back=back), power) if s.up != k else s.bg; s.up = k; s.bg.inputs[1].default_value = power; import kho; s.way = kho.SUN; s.sun.rotation_euler = (P(-s.way)).to_track_quat('-Z', 'Y').to_euler()
    def air(s, t, embers=1., wind=(1.2, .55, .3), box=None, fires=True):
        p, z, e, w = s.ember; lo, hi = V3(-22, 0, -14), V3(22, 12, 13); q = p + np.asarray(wind) * t + .5 * np.sin(w + t * 1.3); q = lo + (q - lo) % (hi - lo); k = int(len(p) * embers); c = np.array([1., .26, .05]); s.spark.lay(q[:k], z[:k], c, e[:k] * (.6 + .4 * np.sin(t * 7 + w[:k, 0])), lens.at, vel=np.asarray(wind) * .045 + .02 * np.cos(w[:k] + t * 1.3)) if k else s.spark.off()
        f = np.array(s.torch) + (0, .55, 0); s.fire.lay(np.repeat(f, 2, 0) + np.tile([[0, 0, 0], [.05, -.12, .04]], (8, 1)), np.tile([.62, .45], 8), (1., .20, .03), 8., lens.at, tall=1.5) if fires else s.fire.off()
        for i, l in enumerate(s.tl): l.data.energy = 240 * (.85 + .15 * math.sin(t * 11 + i * 2) + .08 * math.sin(t * 23 + i)) if fires else 0
        clock(t); s.sea.modifiers['song'].time = 1. + t * .8
    def clear(s): [c.off() for c in (s.mist, s.ring, s.beam, s.dot)]; [setattr(l.data, 'energy', 0) for l in s.pt]; s.fl.data.energy = 0; o = bpy.data.objects.get('tia'); o and setattr(o, 'hide_render', True); s.floor(0)
    def light(s, i, at, col, e, r=.15): o = s.pt[i]; o.location = P(at); o.data.color = tuple(col); o.data.energy = e; o.data.shadow_soft_size = r
    def floor(s, k, wave=99., col=(1., .10, .03)): n = castle_stuff(6).node_tree.nodes; n['nhip'].outputs[0].default_value = k; n['song'].outputs[0].default_value = wave; n['mau_nhip'].outputs[0].default_value = tuple(col) + (1,)
    def ground(s, x, z): h = sc.ray_cast(bpy.context.view_layer.depsgraph, P(x, 9., z), (0, 0, -1), distance=20.); return h[1].z if h[0] else 0.
def bolts(a, b, n, t, jag=.12, seed=0, seg=22):
    out = []
    for i in range(n): r = np.random.default_rng(int(t * 24) * 31 + i + seed); u = np.linspace(0, 1, seg)[:, None]; p = np.asarray(a) + (np.asarray(b) - np.asarray(a)) * u; w = np.cumsum(r.normal(size=(seg, 3)), 0); w = (w - w[-1] * u) * jag * np.linalg.norm(np.asarray(b) - np.asarray(a)) / math.sqrt(seg); out.append(p + w * np.sin(u * math.pi) ** .4)
    return out
GOLD, COLD, RED = np.array([1., .62, .22]), np.array([.35, .68, 1.]), np.array([1., .10, .03])
WINDC = (1, 0, .35)

class Belfry:      # the open bell chamber on the highest tower: a floor, eight posts, a roof, the bell and its rope
    O = V3(0, 62, -28)
    def __init__(s):
        def lathe(name, prof, mat, seg=48, at=(0, 0, 0)):
            pr = np.array(prof, float); a = np.linspace(0, 2 * np.pi, seg, False); v = np.stack([np.outer(pr[:, 0], np.cos(a)), np.repeat(pr[:, 1:2], seg, 1), np.outer(pr[:, 0], np.sin(a))], -1).reshape(-1, 3) + at; i = np.arange(len(pr) - 1)[:, None] * seg + np.arange(seg); j = np.arange(len(pr) - 1)[:, None] * seg + (np.arange(seg) + 1) % seg; f = np.stack([i, i + seg, j + seg, j], -1).reshape(-1, 4); k = len(v); return put(bpy.data.objects.new(name, mesh_of(name, v @ C.T, f, None, [mat], None, Mau=np.tile(np.array([[.09, .09, .12, 1]] if mat is not castle_stuff(3) else [[.55, .33, .10, 1]], 'f4'), (k, 1)), uv=np.stack([np.tile(a * 3, len(pr)), v[:, 1], a.repeat(0) if 0 else v[:, 1] * 0], -1).astype('f4'))))
        o = s.O; s.obs = [lathe('san_thap', [[0, 0], [3.6, 0], [3.6, -.5], [3.2, -.9], [3.0, -6]], castle_stuff(2), 8, o), lathe('mai', [[4.3, 6.2], [3.9, 6.6], [2.2, 9.], [.9, 13.], [.02, 17.]], castle_stuff(1), 8, o), lathe('go_mai', [[3.9, 5.5], [4.1, 5.8], [4.3, 6.2], [0, 6.25]], castle_stuff(2), 8, o)]
        for i in range(8): a = (i + .5) * math.pi / 4; s.obs.append(lathe('cot', [[.34, 0], [.34, .3], [.22, .5], [.20, 4.6], [.34, 5.0], [.42, 5.6]], castle_stuff(2), 16, o + V3(math.cos(a) * 3.2, 0, math.sin(a) * 3.2)))
        for i in range(8):
            if i in (1, 2): continue
            a0, a1 = (i + .5) * math.pi / 4, (i + 1.5) * math.pi / 4; p, q = [o + V3(math.cos(a) * 3.2, 1.0, math.sin(a) * 3.2) for a in (a0, a1)]; s.obs += [ob for ob in [tube_ob([p, q], .09)]]
        s.bell = lathe('chuong', [[0, 1.55], [.25, 1.55], [.55, 1.45], [.70, 1.1], [.76, .6], [.92, .2], [1.15, 0], [1.05, -.03], [.80, .3], [.62, .8], [.5, 1.3], [0, 1.4]], castle_stuff(3), 64); s.at = o + V3(0, 3.55, -.2); s.obs.append(s.bell); [setattr(q, 'hide_render', True) for q in s.obs]
        s.elen = Actor('elen', 2.); s.elen.hide()
    def show(s, t, pull, still=False):
        [setattr(q, 'hide_render', False) for q in s.obs]; a = pull * .42; s.bell.location = P(s.at + V3(0, 1.55, 0)) ; s.bell.rotation_euler = (a, 0, 0); m = s.bell.matrix_basis; s.bell.delta_location = (0, 0, 0); piv = P(s.at + V3(0, 1.55, 0)); from mathutils import Matrix; s.bell.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0, 0, -1.55))
        E = s.elen; o = s.O; b = o + V3(0, 0, .75); E.world(E.pose('idle', t, True), b + (0, 0, .15), math.pi); E.spin('spine', qrot(qax((1, 0, 0), -.10 - .28 * max(-pull, 0) + .1))); E.wind(t, (1, .1, .3), .30, 1.6); top = s.at + V3(0, .1, .35 + .5 * math.sin(a)); hy = 1.52 - .36 * pull * 1.; g = o + V3(0, hy, .42)
        E.reach('armL', 'foreL', 'handL', g + V3(-.03, .10, .02), (-.6, -.7, .3)); E.reach('armR', 'foreR', 'handR', g + V3(.03, -.12, .02), (.6, -.7, .3)); E.lay(); n = 14; u = np.linspace(0, 1, n)[:, None]; sway = .06 * math.sin(t * 2.2); line = top + (o + V3(sway, .12, .30) - top) * u + np.array([1, 0, 0]) * .05 * np.sin(u * 3.1 + t * 2) * (0 if still else 1); k = np.argmin(np.abs(line[:, 1] - g[1])); line[:, 2] += (g[2] - line[k, 2]) * np.exp(-((line[:, 1] - g[1]) / .8) ** 2); line[:, 0] -= line[k, 0] * np.exp(-((line[:, 1] - g[1]) / .5) ** 2); r = tube([line], .017, np.array([.30, .18, .09]), .06, 'day', {}); return g
    def gone(s): [setattr(q, 'hide_render', True) for q in s.obs]; s.elen.hide(); o = bpy.data.objects.get('day'); o and setattr(o, 'hide_render', True)
def tube_ob(path, r):
    p = np.array(path); o = tube([p], r, np.array([.05, .05, .06]), 0., 'lan_can%d' % rng.integers(1 << 30), {}); m = new_mat('sat'); n = N(m); finish(n, n('ShaderNodeBsdfPrincipled', i={'Base Color': (.05, .05, .06), 'Metallic': .7, 'Roughness': .4})); o.data.materials[0] = m; return o

SHOTS = {}
def shot(name, dur, sub=1):
    def d(f): SHOTS[name] = (dur, f, sub); return f
    return d
S_ = {}
def stage():
    if 'c' not in S_: S_['c'] = Castle(); S_['b'] = Belfry(); S_['v'] = Actor('vua', 1.); S_['a'] = Actor('cai_giap', 1.6)
    c = S_['c']; c.clear(); S_['b'].gone(); S_['a'].whole(); S_['v'].hide(); S_['a'].hide(); return c, S_['b'], S_['a'], S_['v']
def bare():
    if 'n' not in S_: S_['n'] = Actor('cai', .4)
    return S_['n']

# ================================================= film 1: before the castle
@shot('1.1', 7.0)
def f(t, c, b, a, k):
    u = ease(t / 7.); c.heaven(1., 30., 1.); fog(col=(.055, .016, .022), near=20, far=170, most=.80, low=-15, thick=9.); p = V3(mix(-9, 3, u), mix(-13.4, 16., u ** 1.7), mix(92, 34, u)); lens(p + shake(t, .05), (0, mix(3, 31, u ** 1.2), -16), mix(21, 24, u)); c.air(t, .6, (1.6, .4, .5)); c.fl.data.energy = 9000; c.sun.data.energy = 3.5
    r = np.random.default_rng(4); n = 34; q = r.uniform([-60, -15, 14], [60, -9, 60], (n, 3)) + V3(1.2 * t, 0, 0); c.mist.lay(q, r.uniform(5, 11, n), (.10, .035, .045), r.uniform(.10, .28, n), p, tall=.45); k.world(k.pose('idle', t), (0, c.ground(0, -8.5), -8.5)); k.lay()
    w = max(t - 3.4, 0); g = math.exp(-w * 1.1) if w > 0 else 0; c.ring.lay([(0, 64, -28)], 2 + w * 42, GOLD, 3.2 * g, p, flat=(0, 1, 0)) if g else None; post(bloom=.13, rays=.55, black=1 - ease(t / 1.2))
@shot('1.2', 4.2)
def f(t, c, b, a, k):
    c.heaven(1., 33., 1.); fog(near=25, far=260, most=.6, low=-15, thick=20.); pull = -math.cos(t * 1.85) if t < 9 else 0; p = V3(mix(1.0, -.7, ease(t / 4.2)), 62.5, -25.35 + .1 * t) + shake(t, .015); lens(p, (.0, mix(64.0, 64.6, t / 4.2), -28.1), 21); b.show(t, pull); c.sun.data.energy = 5.; c.air(t, .0, fires=False); c.light(0, (2.6, 63.5, -24.6), (.45, .6, 1.), 120, .8); c.light(1, (0, 64.2, -31), (1, .45, .2), 160, .5)
    r = np.random.default_rng(2); n = 90; q = r.uniform([-5, 61, -32], [5, 68, -23], (n, 3)); q[:, 0] = -5 + (q[:, 0] + 5 + t * 1.5) % 10; c.spark.lay(q, r.uniform(.004, .012, n), GOLD, r.uniform(3, 14, n), p, vel=(.06, .02, 0)); w = max(t - 1.7, 0); g = math.exp(-w * 1.5) if w else 0; c.ring.lay([b.at], 1 + w * 7, GOLD, 5 * g, p, flat=(0, .97, .25)) if g else None; post(bloom=.13, rays=.7)
@shot('1.3', 6.0)
def f(t, c, b, a, k):      # the stones light up, he rises, the armour closes over him
    c.heaven(1., 38., .8); fog(near=8, far=170, most=.7, low=-2, thick=6.); q = bare(); o = V3(0, 0, 5.2); m = ease((t - .7) / 1.8); up = q.pose('die', q.len('die')) if t < .6 else q.mixp(q.pose('rise', 0), q.pose('rise', min(max((t - 1.0) / 1.7, 0), 1) * q.len('rise')), 1.); up = q.mixp(up, q.pose('idle', t), ease((t - 2.6) / .8)); full = ease((t - 4.5) / .25)
    for z in ('giap', 'gang', 'ung', 'choang', 'mu'):
        if 'id' not in a.parts['mac_' + z]: a.split('mac_' + z, {'giap': 70, 'gang': 24, 'ung': 24, 'choang': 60, 'mu': 26}[z])
    when = {'ung': 2.2, 'giap': 2.7, 'gang': 3.1, 'choang': 3.4, 'mu': 3.8}; up2 = up if t < 2.6 else a.mixp(up, a.pose('idle', t), ease((t - 2.6) / .8)); a.world(up2, o, math.pi * .0); q.world(up, o, 0.)
    if t > 3.2: s = ease((t - 4.6) / .5); [x.spin('chest', qrot(qax((1, 0, 0), -.16 * s))) for x in (a, q)]
    a.wind(t, WINDC, .26, 1.4); q.wind(t, WINDC, .26, 1.4); tips = []
    for z, t0 in when.items():
        def fn(cn, r, t0=t0): d = np.clip((t - t0 - np.abs(r[:, 7]) * .28) / .75, 0, 1); d = 1 - (1 - d) ** 3; away = cn - (o + V3(0, 1, 0)); away = away / np.linalg.norm(away, axis=1, keepdims=True) * (2.2 + np.abs(r[:, :1])) + r[:, 1:4] * .7 + V3(0, .7, 0); sw = (1 - d)[:, None]; tw = np.cross(away, [0, 1., 0]) * .9; vis = (t > t0 - .5) * np.clip((t - t0 + .6) / .4, 0, 1); tips.append((cn + away * sw + tw * sw * (1 - sw), d, np.full(len(cn), float(vis)))); return away * sw + tw * sw * (1 - sw), r[:, 4:7] * 2.4 * sw, np.where(vis > 0, np.maximum(vis, .001), .001)
        a.shards('mac_' + z, fn)
    if full < .5: q.lay(hide=('treo_vk',)); a.lay(hide=('than',))
    else: a.whole(); a.lay(); q.hide()
    tips = tips or [(np.zeros((1, 3)), np.ones(1), np.zeros(1))]; p = np.concatenate([x[0] for x in tips]); d = np.concatenate([x[1] for x in tips]); vv = np.concatenate([x[2] for x in tips]); e = np.where((d < 1) & (vv > .1), 9 * (1 - d) + 2, 0) if full < .5 else d * 0; u = ease(t / 6.); eye = V3(mix(-3.4, 1.5, u), mix(.35, 1.25, u), 5.2 + mix(4.4, 3.2, u)) + shake(t, .015); lens(eye, (0, mix(.55, 1.38, ease((t - .8) / 2.4)), 5.2), mix(26, 34, u), dof=np.linalg.norm(eye - (0, 1.2, 5.2)), stop=2.8); c.air(t, .7)
    flash = math.exp(-max(t - 4.6, 0) * 3) if t > 4.6 else 0; c.beam.lay(p[e > 0], .035, GOLD, e[e > 0], eye, vel=(0, .10, .01)) if (e > 0).any() else None; g = .55 * smooth(.1, 1.4, t); c.floor(float(g) + flash, 1. + 5.5 * max(t - .15, 0), tuple(GOLD * (1, .75, .6))); c.light(0, o + (0, .25, .2), GOLD, 70 * float(g) + 380 * flash, .5); c.light(1, o + (0, 1.6, 1.2), GOLD, 260 * flash, .4); c.ring.lay([o + (0, .06, 0)], .5 + 9 * max(t - 4.6, 0), GOLD, 7 * flash, eye, flat=(0, 1, 0)) if flash > .02 else None
    n = 160; r = np.random.default_rng(9); an = r.uniform(0, 6.28, n); rr = r.uniform(.2, 3.4, n) ; h = (r.uniform(0, 4, n) + t * r.uniform(.5, 1.6, n)) % 4; c.spark.lay(np.stack([np.cos(an) * rr, h, np.sin(an) * rr + 5.2], 1), r.uniform(.004, .013, n), GOLD, r.uniform(3, 18, n) * float(g + .1), eye, vel=(0, .07, 0)); post(bloom=.12, rays=.25)
@shot('1.4', 5.2)
def f(t, c, b, a, k):      # the king upon the steps
    c.heaven(1., 38., .8); fog(near=8, far=120, most=.7, low=0, thick=6.); z = -8.6; y = c.ground(0, z); k.world(k.mixp(k.pose('phim_ngoi', t), k.pose('phim_dung', max(t - .7, 0)), ease((t - .7) / .4)), (0, .80, -10.)); k.wind(t, WINDC, .16); k.lay(); h = k.bone('head'); u = ease(t / 5.2); p = V3(mix(-1.1, .55, u), y + mix(.9, 1.55, u), z + mix(7.8, 5.0, u)) + shake(t, .012); lens(p, h + V3(0, mix(-.75, -.12, u), 0), mix(30, 42, u), dof=np.linalg.norm(h - p), stop=2.4); c.air(t, .8)
    r = np.random.default_rng(5); n = 26; q = r.uniform([-5, 0, -2], [5, .9, 2.6], (n, 3)) + V3(.35 * t, y, z); c.mist.lay(q, r.uniform(.8, 2.0, n), (.10, .028, .03), r.uniform(.10, .30, n), p, tall=.6); c.key.data.energy = 260; c.light(0, h + V3(-1.8, .5, 1.6), (.5, .62, 1.), 110, .5); post(bloom=.12, rays=.15, red=.05)
@shot('1.5', 3.8)
def f(t, c, b, a, k):      # Cai lifts the spear: its point wakes
    c.heaven(1., 38., .8, True); fog(near=8, far=150, most=.65, low=-2, thick=6.); o = V3(0, 0, 5.2); w = min(max((t - .5) / 1.5, 0), 1) * .5; A0 = a.pose('idle', t + 6); a.world(a.mixp(A0, a.pose('raise', w), ease((t - .4) / .6), 1 - .85 * a.under('claviL')), o, math.pi); a.wind(t, WINDC, .3, 1.5); a.lay(); tp, d = a.tip(); g = ease((t - 1.5) / .5) * (1 + .15 * math.sin(t * 17)); h = a.bone('head'); u = ease(t / 3.8); p = o + V3(mix(-1.5, -.8, u), mix(1.0, .85, u), mix(-3.4, -2.5, u)) + shake(t, .012); lens(p, h + V3(mix(0, .05, u), mix(.05, .42, u), 0), 32, dof=np.linalg.norm(h - p), stop=2.8); c.air(t, .8)
    c.light(0, tp - d * .15, COLD, 260 * g, .12); c.beam.lay([tp - d * .2] * 3, [.35, .22, .9], [COLD, COLD, (1, 1, 1)], [2.2 * g, 3 * g, .5 * g], p, spin=np.array([0, 1.57, .8])) if g > .02 else None; n = 90; r = np.random.default_rng(3); q = r.normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); L = r.uniform(.2, 1.7, n) * (1 - ((t * .9 + r.random(n)) % 1)); c.mist.off(); tube(bolts(tp, tp - d * 1.3, 4, t, .10), .0035, COLD, 22 * g) if g > .05 else None
    c.dot.lay(tp - d * .2 + q * L[:, None], .012, COLD, 22 * g, p, vel=q * .05) if g > .05 else None; c.key.data.energy = 700; post(bloom=.13, rays=.1)
@shot('1.6', 5.4)
def f(t, c, b, a, k):      # the king gathers himself: his shadow fills the court
    c.heaven(1., 30., .8); fog(near=8, far=130, most=.75, low=0, thick=7.); g = ease((t - .8) / 2.2); z = mix(-8.6, -3.4, ease((t - .3) / 2.6)); y = c.ground(0, z) ; k.world(k.mixp(k.pose('walk', t, True), k.pose('howl', max(t - 2.4, 0)), ease((t - 2.2) / .5)), (0, y, z)); k.wind(t, WINDC, .16 + .25 * g, 1 + g); k.lay(); a.world(a.pose('idle', t), (-1.0, 0, 5.2), math.pi - .1); a.wind(t, (-.4, .1, 1), .16 + .18 * g, 1.8); a.lay()
    u = ease(t / 5.4); p = V3(mix(1.0, .7, u), mix(.75, .4, u), mix(9.2, 8.6, u)) + shake(t, .01 + .03 * g, 1 + 2 * g); lens(p, (-.1, mix(1.7, 2.3, u), -3), mix(30, 28, u)); c.air(t, 1., (.6, .6 + 2 * g, 1.5 * g)); c.sun.data.energy = 2.4 + 6 * g; c.floor(.7 * g, 11 * g); r = np.random.default_rng(8); n = 70; an = r.uniform(0, 6.28, n); rr = .8 + ((r.uniform(0, 5, n) + t * 1.7) % 6); q = np.stack([np.cos(an + t * .4) * rr, y * .5 + r.uniform(.1, 1.6, n) * (rr / 4 + .3), z + np.sin(an + t * .4) * rr], 1); c.mist.lay(q, r.uniform(.7, 1.9, n), (.055, .010, .012), r.uniform(.3, .8, n) * g, p)
    h = k.bone('chest'); c.light(0, h + V3(0, .4, -1.2), RED, 1500 * g, .6); c.light(1, (0, .3, z + 2), RED, 200 * g, .8); tube(bolts(h + V3(0, .6, -.5), (3.4 * math.sin(int(t * 11) * 2.1), .02, z + 3.2 * math.cos(int(t * 11) * 1.7)), 3, t, .22) + bolts(h, (-3. * math.cos(int(t * 9)), .02, z + 2.), 2, t, .2, 50), .012, RED, 26 * g) if g > .4 and math.sin(t * 31) > -.35 else setattr(bpy.data.objects.get('tia') or cam, 'hide_render', True); c.key.data.energy = 350; post(bloom=.13, rays=.35, red=.12 * g)
@shot('1.7', 4.4, 3)
def f(t, c, b, a, k):      # both run; the weapons meet; white
    c.heaven(1., 38., .8); fog(near=9, far=130, most=.65, low=-2, thick=6.); hit = 3.0; s = min(t, hit); slow = max(t - hit, 0); u = s / hit; za = mix(11.6, 2.75, u); zk = mix(-7.6, .55, u ** 1.15); y = c.ground(0, zk) if zk < -4 else 0
    Ka = k.mixp(k.pose('run', t, True), k.pose('attack3', max(min(s - (hit - .86), .86), 0)), ease((s - 2.0) / .3)); k.world(Ka, (.25, y, zk)); k.wind(t, (0, .15, -1), .5, 2); k.lay(); Aa = a.mixp(a.pose('run', t, True), a.pose('thrust', max(s - (hit - .23), 0)), ease((s - 2.62) / .16)); a.world(Aa, (0, 0, za), math.pi); a.wind(t, (0, .25, 1), .75, 2.5); a.lay(); tp, d = a.tip(); w = ease(slow / .15); f_ = math.exp(-slow * 1.6) if slow else 0
    p = V3(mix(-14.0, -6.2, ease(u)), mix(1.3, 1.0, u), mix(3.0, 2.6, u)) + shake(t, .02 + .10 * f_, 3); lens(p, (0, 1.6, mix((za + zk) / 2, 1.75, u)), mix(25, 29, u)); c.air(t, 1.); r = np.random.default_rng(11); n = 40; m_ = r.random(n); back = np.where(r.random(n) < .5, za + 1.2 * m_ + .3, zk - 1.5 * m_ - .3); c.mist.lay(np.stack([r.normal(0, .5, n), .15 + .5 * m_, back], 1), .3 + .6 * m_, (.13, .06, .05), .32 * (1 - m_), p)
    c.light(0, tp, COLD, 220 + 9000 * f_, .15); c.light(1, tp + V3(0, .2, -.4), RED, 4000 * f_, .15); e = 9 * f_
    if slow: q = r.normal(size=(170, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); L = (.2 + 5.5 * slow ** .6 * r.uniform(.2, 1, 170)); c.beam.lay(tp + q * L[:, None] - V3(0, 1, 0) * slow ** 2 * 1.5, .016, np.where(r.random((170, 1)) < .5, COLD, GOLD), 26 * f_, p, vel=q * .16 * (.3 + f_)); c.ring.lay([tp, tp, (0, .08, 1.7)], [.3 + 3.6 * slow ** .7, .2 + 2.4 * slow ** .7, .3 + 8 * slow ** .7], [COLD, GOLD, GOLD], [3 * f_, 2 * f_, 5 * f_], p, flat=[(-.5, 0, 1), (-.6, .3, 1), (0, 1, 0)]); tube(bolts(tp, tp + V3(2.5, 1.7, .4), 3, t, .25) + bolts(tp, tp + V3(-1.5, 2.2, -.8), 3, t, .25, 9) + bolts(tp, (1.8, .02, 3.4), 2, t, .25, 19), .010, COLD, 40 * f_)
    c.key.data.energy = 500; post(bloom=.13 + .1 * f_, white=ease((t - 3.75) / .5))

# ================================================= film 2: the spear
def duel(a, k, t, move):      # he holds the point between two fingers; the man stands at the other end
    k.world(k.pose(move, t), (0, 0, 0)); k.wind(t, WINDC, .15); pt = k.bone('giua2L') * .5 + k.bone('tro2L') * .5; a.world(a.pose('thrust', .30), (0, 0, 0), math.pi); return pt, *a.tip()
def grip(a, pt, tp, d, t):      # moves the man so that his point lies in those fingers, his feet on the ground
    ha = a.bone('itemR'); tip, d = a.tip(); L = np.linalg.norm(tip - ha); up = min(max((pt[1] - ha[1]) / L, -.9), .9); h = V3(d[0], 0, d[2]); h = h / np.linalg.norm(h); a.spin('handR', qrot(qfrom(d, h * math.sqrt(1 - up * up) + V3(0, up, 0)))); a.T += V3(1, 0, 1) * (pt - a.tip()[0]); a.wind(t, (.5, .1, 1), .28, 1.3); return a.tip()
@shot('2.1', 3.4)
def f(t, c, b, a, k):
    c.heaven(1., 33., 1.); fog(near=25, far=260, most=.6, low=-15, thick=20.); stop = 1.5; pull = -math.cos(t * 2.1) if t < stop else -math.cos(stop * 2.1) + .05 * math.sin((t - stop) * 40) * math.exp(-(t - stop) * 4); g = b.show(t, pull, t > stop); p = V3(.62, 62.95, -25.75 - .1 * t) + shake(t, .008); lens(p, g + V3(-.05, .30, 0), 28, dof=np.linalg.norm(g - p), stop=2.2); c.sun.data.energy = 5.; c.air(t, 0, fires=False); c.light(0, (2.4, 64.6, -25), (.45, .6, 1.), 110, .8); c.light(1, (-.6, 64.2, -30), (1, .45, .2), 130, .5)
    w = max(t - stop, 0); f_ = math.exp(-w * 1.2) if w else 0; c.ring.lay([b.at], .8 + w * 5, GOLD, 5 * f_, p, flat=(0, .97, .25)) if f_ else None; post(bloom=.13, rays=.5, white=1 - ease(t / .5))
@shot('2.2', 3.6, 3)
def f(t, c, b, a, k):      # the thrust, and two fingers
    c.heaven(1., 38., .7); fog(near=8, far=130, most=.65, low=-2, thick=6.); hit = 1.5; s = max(t - hit, 0); pt, tp, d = duel(a, k, min(.17 + s * .7, 2.), 'phim_bat'); u = min(t / hit, 1); A0 = a.mixp(a.pose('run', t, True), a.pose('thrust', .30), ease((t - 1.05) / .4)); a.world(A0, (0, 0, 0), math.pi); tp, d = grip(a, pt, *a.tip(), t); a.T[:, 2] += (1 - u) * 5.6
    if t < hit: k.world(k.mixp(k.pose('idle', t), k.pose('phim_bat', max(t - hit + .17, 0)), ease((t - 1.15) / .25)), (0, 0, 0)); k.wind(t, WINDC, .15)
    k.lay(); a.lay(); tp, d = a.tip(); f_ = math.exp(-s * 2.2) if s else 0; p = mix(V3(-7.2, 1.0, 4.8), V3(-6.0, 1.2, 4.2), ease(t / 2.6)) + shake(t, .01 + .07 * f_, 3); lens(p, mix(V3(0, 1.7, 2.8), pt + V3(0, -1.15, .75), ease(t / 1.7)), mix(27, 34, ease(t / 2.4)), dof=np.linalg.norm(pt - p), stop=3.2); c.air(t, .8); c.light(0, tp + V3(-.1, .1, .1), COLD, 160 + 2600 * f_, .1)
    if s: r = np.random.default_rng(12); n = 120; q = r.normal(size=(n, 3)); q[:, 2] = np.abs(q[:, 2]); q /= np.linalg.norm(q, axis=1, keepdims=True); L = .1 + 3.2 * s ** .6 * r.uniform(.15, 1, n); c.beam.lay(tp + q * L[:, None] - V3(0, 1, 0) * s * s, .010, COLD, 34 * f_, p, vel=q * .2 * (.2 + f_)); c.ring.lay([tp, (0, .06, pt[2])], [.15 + 3.6 * s ** .6, .3 + 7 * s ** .6], [COLD, COLD], [7 * f_, 4 * f_], p, flat=[(0, .2, 1), (0, 1, 0)])
    c.key.data.energy = 420; post(bloom=.13 + .06 * f_, rays=.1)
@shot('2.3', 7.6)
def f(t, c, b, a, k):      # he bends his head and looks at the spear
    c.heaven(1., 38., .7); fog(near=6, far=110, most=.65, low=-2, thick=6.); pt, tp, d = duel(a, k, t * .84, 'phim_nghieng'); tp, d = grip(a, pt, tp, d, t); k.lay(); a.lay(); h = k.bone('head'); u = ease(t / 7.6); p = V3(mix(2.0, 1.6, u), mix(2.35, 2.6, u), pt[2] + mix(1.1, .75, u)) + shake(t, .008); lens(p, pt * mix(.5, .35, u) + h * mix(.5, .65, u) + V3(0, -.02, 0), mix(32, 34, u), dof=np.linalg.norm(mix(pt, h, ease((t - 2.2) / 1.2)) - p), stop=2.4); c.air(t, .7); c.light(0, tp + V3(.05, .12, .1), COLD, 22 * (1 + .12 * math.sin(t * 21)), .06); c.beam.lay([tp - d * .1] * 2, [.22, .4], COLD, [2., .7], p, spin=np.array([.3, 1.9])); c.light(1, h + V3(1.3, .25, 1.1), (1, .6, .4), 110, .3); c.key.data.energy = 260; post(bloom=.12)
@shot('2.4', 4.6)
def f(t, c, b, a, k):      # the light goes out of the point, down his fingers
    c.heaven(1., 38., .7); fog(near=6, far=110, most=.65, low=-2, thick=6.); pt, tp, d = duel(a, k, 5.2 + t * .26, 'phim_nghieng'); tp, d = grip(a, pt, tp, d, t + 3); g = ease((t - .5) / 2.2)
    if t >= 0: q = a.parts['treo_vk']; me = q['ob'].data; q.setdefault('own0', np.array([x.value for x in me.attributes['own'].data], 'f4')); q.setdefault('mat0', [m for m in me.materials]); dim = q.setdefault('dim', {}); [(dim.setdefault(i, m.copy() if False else m)) for i, m in enumerate(q['mat0'])]
    k.lay(); a.lay(); u = ease(t / 4.6); p = pt + V3(mix(.75, .95, u), mix(-.35, -.25, u), mix(1.05, 1.2, u)) + shake(t, .005); hd = a.bone('head'); m_ = float(t > 2.7); p = mix(p, hd + V3(-.80, -.05, -1.0) + shake(t, .005), m_); lens(p, mix(pt + V3(0, -.24, .06), hd + V3(.12, .06, 0), m_), mix(38, 36, u), dof=np.linalg.norm(mix(pt, hd, m_) - p), stop=2.8); c.air(t, .6); fl = (1 - g) * (.7 + .3 * math.sin(t * 40) * (t > .5)); c.light(0, tp + V3(-.05, .1, .1), COLD, 14 * fl, .06); n = 130; r = np.random.default_rng(6); s = (r.random(n) + t * .55) % 1; han = k.bone('handL'); el = k.bone('foreL'); path = lambda s: np.where(s[:, None] < .35, tp - d * .35 * (1 - s[:, None] / .35), np.where(s[:, None] < .6, tp + (han - tp) * ((s[:, None] - .35) / .25), han + (el - han) * ((s[:, None] - .6) / .4))); q = path(s) + r.normal(0, .035, (n, 3)) * (1 + np.sin(s * 9 + t * 5))[:, None]; q2 = path(np.minimum(s + .03, 1)) ; on = math.sin(min(max(t - .3, 0) / 3.0, 1) * math.pi) ; c.spark.lay(q, .011, COLD * .4 + np.array([.6, .6, .6]) * .3, 15 * on, p, vel=(q2 - path(s)) * .8); c.light(1, han, COLD, 12 * on, .1); SPEAR['k'] = 1 - g; c.light(2, hd + V3(-1.1, .3, -1.), (1, .62, .42), 45 * m_, .3); c.key.data.energy = 420; post(bloom=.12)
@shot('2.5', 3.0)
def f(t, c, b, a, k):      # eye to eye
    c.heaven(1., 38., .7); fog(near=6, far=110, most=.65, low=-2, thick=6.); l = ease(t / 1.8); pt, tp, d = duel(a, k, .3 + t * .9, 'phim_cui'); grip(a, pt, tp, d, t); SPEAR['k'] = 0; k.lay(); a.lay(); h = k.bone('head'); p = a.bone('head') + V3(.42, .16, .35) + shake(t, .006); lens(p, h + V3(0, -.05, 0), mix(30, 36, l), dof=np.linalg.norm(h - p), stop=2.4); c.air(t, .6); c.light(0, h + V3(-.9, .3, .9), (.5, .62, 1.), 35, .3); c.light(1, h + V3(.8, -.4, .5), RED, 25, .2); c.key.data.energy = 200; post(bloom=.12, red=.06 * l)
@shot('2.6', 5.6, 2)
def f(t, c, b, a, k):      # the blow; helm, shoulders, breast break one after the other
    c.heaven(1., 38., .7); fog(near=8, far=130, most=.7, low=-2, thick=6.); T0 = .9; tb = [1.70 - T0, 2.15 - T0, 2.60 - T0, 3.05 - T0]; hit = 3.82 - T0; s = max(t - hit, 0); sl = s * .55; SPEAR['k'] = 0; k.world(k.pose('phim_vo', t + T0 if t < hit else 3.82 + s * .6), (0, 0, 0)); beat = sum(math.exp(-(t - x) * 7) for x in tb if t >= x); k.wind(t, WINDC, .35, 1.6); k.lay(); ch = ease(t / hit); o = V3(0, 0, 4.4)
    for z in ('giap', 'gang', 'mu', 'choang'):
        if 'id' not in a.parts['mac_' + z]: a.split('mac_' + z, {'giap': 70, 'gang': 24, 'choang': 60, 'mu': 26}[z])
    a.world(a.mixp(a.pose('idle', t), a.pose('hit', min(s, .47) * .8 if s else .09), ease(s / .12) if s else .55 * min(beat, 1)), o + V3(0, .55 * sl * (2.4 - sl) * (s > 0), 1.5 * sl), math.pi, tilt=qrot(qax((1, 0, 0), .55 * ease(sl / 1.2)))); a.wind(t, (0, .2, 1), .2 + .7 * ease(s * 2), 2)
    n_ = bare(); n_.world(n_.mixp(n_.pose('idle', t), n_.pose('hit', min(s, .47) * .8 if s else .09), ease(s / .12) if s else .55 * min(beat, 1)), o + V3(0, .55 * sl * (2.4 - sl) * (s > 0), 1.5 * sl), math.pi, tilt=qrot(qax((1, 0, 0), .55 * ease(sl / 1.2)))); n_.wind(t, (0, .2, 1), .2 + .7 * ease(s * 2), 2); pp = []
    for z, t0 in zip(('mu', 'gang', 'giap', 'choang'), tb):
        def fn(cn, r, t0=t0): x = max(t - t0, 0) * .6; d = cn - (o + V3(0, .9, -.8)); d = d / np.linalg.norm(d, axis=1, keepdims=True); mv = (d * (1.6 + np.abs(r[:, :1]) * 1.3) + r[:, 1:4] * .5 + V3(0, .9, 1.3)) * x; mv[:, 1] -= 1.6 * x * x; pp.append((cn + mv, x)); return mv, r[:, 4:7] * 3.2 * x, np.ones(len(cn))
        a.shards('mac_' + z, fn)
    broke = t > tb[2]; a.lay(hide=('than',) if broke else ()); n_.lay(hide=('treo_vk',)) if broke else n_.hide(); f_ = math.exp(-s * 1.1) if s else 0; hand = k.bone('handL', (0, 0, .1)); p = mix(mix(V3(6.4, 1.35, 5.2), V3(5.2, 1.15, 5.6), ease(t / hit)), V3(5.0, .8, 8.2), ease((t - hit) / 2.6)) + shake(t, .01 + .08 * f_, 3); lens(p, mix(V3(0, 1.55, 2.5), a.bone('chest') + V3(0, .1, -.5), ease((t - hit + .6) / 1.2)), 26); c.air(t, 1., (.3, .8, 2. * ease(s))); c.light(0, hand, RED, 900 * ch * (s == 0) + 7000 * f_, .15); c.floor(.9 * (ch if not s else f_ + .2), 9 * ch); chest = o + V3(0, 1.2, 0)
    if beat > .02 and not s: i_ = sum(t >= x for x in tb) - 1; bp = a.bone(('head', 'claviR', 'chest', 'chest')[i_]); c.light(2, bp + V3(0, .2, -.8), GOLD, 900 * beat, .3)
    r = np.random.default_rng(13); n = 220; q = r.normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True)
    if not s: x = (r.random(n) + t * 1.3) % 1; c.beam.lay(hand + q * (2.6 * (1 - x) ** 1.5)[:, None], .012, RED, 24 * x * ch, p, vel=-q * .22); c.ring.lay([hand] * 2, [.25 + .1 * math.sin(t * 20), 1.4 * (1 - (t * 1.4) % 1)], RED, [6 * ch, 5 * ch], p); tube(bolts(hand, hand + V3(.9 * math.sin(t * 40), .8, .5), 3, t, .3), .006, RED, 30 * ch)
    else:
        L = .2 + 6 * (s * .6) ** .6 * r.uniform(.1, 1, n); q[:, 2] = np.abs(q[:, 2]) * 1.2; c.beam.lay(chest + q * L[:, None] - V3(0, 1, 0) * (s * .5) ** 2, .016, np.where(r.random((n, 1)) < .6, RED, GOLD), 40 * f_, p, vel=q * .3 * (.2 + f_)); c.ring.lay([chest - V3(0, 0, .5), chest, (0, .06, 4)], [.3 + 6 * (s * .6) ** .6, .2 + 3.5 * (s * .6) ** .6, .5 + 9 * (s * .6) ** .6], [RED, GOLD, RED], [3 * f_, 2 * f_, 6 * f_], p, flat=[(.9, .1, .45), (.8, .4, .45), (0, 1, 0)]); tube(bolts(hand, chest, 5, t, .16), .016 * f_ + .002, RED, 46 * f_) if s < 1.2 else setattr(bpy.data.objects.get('tia') or cam, 'hide_render', True)
        m = r.random(60); c.mist.lay(chest + q[:60] * (.4 + 3.4 * (s * .6) ** .6 * m)[:, None], .5 + 1.4 * s * .5 * m, (.10, .025, .022), .5 * (1 - m) * f_ + .08, p); c.light(1, chest + V3(0, .3, -.7), GOLD, 1500 * f_, .3)
    c.key.data.energy = 420; post(bloom=.13 + .08 * f_, rays=.2, red=.15 * ch, white=.9 * math.exp(-s * 9) if s else 0)
FALL = [(-.75, .16), (-.45, .24), (-.20, .11), (.06, .27), (.30, .15), (.52, .22), (.80, .12), (-.95, .3), (.97, .3)]
@shot('2.7', 4.2)
def f(t, c, b, a, k):      # nine lights over the sea, each to its own land
    c.heaven(1., 24., 1.); c.up = c.up; fog(col=(.05, .016, .024), near=30, far=260, most=.8, low=-15, thick=9.); p = V3(6, 5.5 + .5 * t, -46) + shake(t, .03); lens(p, (0, mix(9, 7, t / 4.2), -140), 20); c.air(t, 0, fires=False); c.sun.data.energy = 4; H, W_, G, Q = [], [], [], []
    for i, (x, h) in enumerate(FALL):
        s = max(t - .12 * i, 0) / 3.6; 
        if s <= 0: continue
        q = lambda s: V3(x * 190 * s * .9, 14 + h * 150 * s * (1.25 - s) * 1.6 - 8 * s, -36 - 190 * s); n = 46; ss = np.maximum(s - np.linspace(0, .16, n), 0); T = np.array([q(z) for z in ss]); fade = np.linspace(1, 0, n) ** 1.6; H.append(T); W_.append(.10 + .42 * s * fade); G.append(26 * fade * (1 - smooth(.86, 1, s))); Q.append(q(s))
    [H and tube(H, W_, np.where(np.arange(len(H))[:, None] % 3 == 0, COLD, GOLD), [9.] * len(H))]; Q and c.beam.lay(Q, 1.1, GOLD, 9, p, vel=(1.5, 0, 0)); post(bloom=.16, rays=.45)
@shot('2.8', 7.2, 2)
def f(t, c, b, a, k):      # over the edge: he grows small, the king stands against the dead sun
    c.heaven(1., 42., 1.); fog(near=12, far=150, most=.7, low=-15, thick=10.); SPEAR['k'] = 0; n_ = bare(); s = t; y = -1.2 - 1.05 * s - .10 * s * s; o = V3(.2, y, 21. + 1.1 * s); n_.world(n_.mixp(n_.pose('hit', .2), n_.pose('idle', t), .45), o, math.pi, tilt=qrot(qax((1, 0, 0), 1.05 + .13 * s))); n_.spin('claviL', qrot(qax((0, 0, 1), .5))); n_.spin('claviR', qrot(qax((0, 0, 1), -.35))); n_.spin('thighL', qrot(qax((1, 0, 0), -.45))); n_.spin('shinL', qrot(qax((1, 0, 0), .7))); n_.wind(t, (0, 1, -.1), 1.0, 2.4); n_.lay(); k.world(k.pose('idle', t), (0, .95, 13.3), 0); k.wind(t, WINDC, .22); k.lay()
    p = o + V3(mix(-1.3, -.8, ease(s / 7)), -2.0 - .12 * s, 2.7) + shake(t, .02, 2); lens(p, mix(V3(0, 2.6, 13.3), n_.bone('chest') + V3(0, -.1, 0), .86), 19, roll=.05 * math.sin(t * .5)); c.air(t, .4, (.4, 2.6, .3)); r = np.random.default_rng(15); n = 130; q = r.uniform([-5, -9, -5], [5, 9, 5], (n, 3)); q[:, 1] = -9 + (q[:, 1] + 9 + t * 5) % 18; c.beam.lay(o + q, .008, GOLD, r.uniform(2, 14, n), p, vel=(0, .16, 0)); c.light(0, o + V3(1.2, -1.2, 1.5), (.42, .58, 1.), 210, .8); c.light(1, (0, 3.5, 11.6), RED, 300, .4); c.key.data.energy = 200; post(bloom=.10, rays=.22, black=ease((t - 6.7) / .5) * .5)
@shot('2.9', 3.8)
def f(t, c, b, a, k):      # the water closes
    c.heaven(1., 24., 1.); fog(near=12, far=150, most=.75, low=-15, thick=9.); p = V3(2.2, -13.1, 39.5) + shake(t, .03); lens(p, (0, -13.9 + .8 * ease(t), 32), 27); c.air(t, 0, fires=False); c.sun.data.energy = 5; r = np.random.default_rng(16); n = 520; s = max(t - .25, 0); an = r.uniform(0, 6.28, n); v = np.stack([np.cos(an) * r.uniform(.2, 2.6, n), r.uniform(2.5, 9.5, n), np.sin(an) * r.uniform(.2, 2.6, n)], 1); q = V3(0, -15, 32) + v * s + V3(0, -4.9, 0) * s * s
    ok = q[:, 1] > -15.2; c.beam.lay(q[ok], r.uniform(.012, .05, n)[ok], (.55, .62, .72), .55, p, vel=((v + V3(0, -9.8, 0) * s) * .035)[ok]) if s and ok.any() else None; m = 46; h = r.random(m); c.mist.lay(V3(0, -15, 32) + np.stack([r.normal(0, .5 + .7 * s, m), 4.2 * h * min(s * 2.4, 1) * max(1.2 - .45 * s, .1), r.normal(0, .5 + .7 * s, m)], 1), .35 + .6 * h + .35 * s, (.17, .15, .19), .42 * math.exp(-s * .8) * (s > 0), p); c.ring.lay([(0, -14.75, 32)] * 3, [.4 + 2.1 * s, .3 + 1.4 * s, .2 + .8 * s], (.5, .55, .65), .7 * math.exp(-s * .6), p, flat=(0, 1, 0)) if s else None; c.light(0, (3, -10, 36), (.4, .55, 1), 500, 1.); post(bloom=.10, black=ease((t - 2.4) / 1.2))
SPEAR = {'k': 1.}
def spear():      # how much light is left in the spear
    for (s, pw), m in [(k, v) for k, v in _mats.items() if len(k) == 2 and k[0] != 'c']: pass
    for A_ in (S_.get('a'), S_.get('n'), S_['s'].cai if 's' in S_ else None):
        q = A_ and A_.parts['treo_vk']
        if not q: continue
        me = q['ob'].data
        if 'mm' not in q: q['mm'] = [m.copy() for m in me.materials]; [me.materials.__setitem__(i, m) for i, m in enumerate(q['mm'])]; q['e'] = [[(l.from_node, l.from_socket) for l in m.node_tree.links if l.to_socket.name == 'Emission Color'] for m in q['mm']]
        for m in q['mm']:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Strength'].default_value = SPEAR['k']
                if n.type == 'EMISSION': n.inputs['Strength'].default_value = SPEAR['k'] * 9
from kho import _mats

# ------------------------------------------------ the darkroom: glow, rays from the sun, tone, grain
def blur(im, k):
    for _ in range(k): h, w = im.shape[0] // 2 * 2, im.shape[1] // 2 * 2; im = im[:h, :w].reshape(h // 2, 2, w // 2, 2, 3).mean((1, 3))
    for ax in (0, 1):
        for _ in range(2): im = np.pad(im, [(2, 2) if i == ax else (0, 0) for i in range(3)], 'edge'); im = sum(np.take(im, np.arange(j, im.shape[ax] - 4 + j), ax) * q for j, q in enumerate((.06, .24, .40, .24, .06)))
    return im
def grow(im, H, W): y = np.clip((np.arange(H) + .5) / H * im.shape[0] - .5, 0, im.shape[0] - 1); x = np.clip((np.arange(W) + .5) / W * im.shape[1] - .5, 0, im.shape[1] - 1); y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int); y1, x1 = np.minimum(y0 + 1, im.shape[0] - 1), np.minimum(x0 + 1, im.shape[1] - 1); fy, fx = (y - y0)[:, None, None], (x - x0)[None, :, None]; a = im[y0]; b = im[y1]; r = a * (1 - fy) + b * fy; return r[:, x0] * (1 - fx) + r[:, x1] * fx
def tone(x): x = np.maximum(x, 0); a, b, c_, d, e = 2.51, .03, 2.43, .59, .14; return np.clip((x * (a * x + b)) / (x * (c_ * x + d) + e), 0, 1)
def develop(im, no):
    H, W, _ = im.shape; im = np.minimum(np.nan_to_num(im), 60.); q = POST; L = im.mean(2, keepdims=True); hot = im * np.clip((L - .55) / .8, 0, 1); hot = np.minimum(hot, 14.); g = 0.; top = int(math.log2(W / 60))
    for k in range(1, top + 1): g = g + grow(blur(hot, k), H, W) * (1. if k < 3 else .85)
    im = im + g * q['bloom'] * 1.25
    if q['rays']:
        import kho; s = cam.matrix_world.inverted() @ (cam.location + P(kho.SUN) * 500)
        k_ = 0.
        if s.z < 0: f = cd.lens / 36 * W; sx, sy = W / 2 + s.x / -s.z * f, H / 2 - s.y / -s.z * f; k_ = math.exp(-(max(abs(sx - W / 2) / W - .5, 0) + max(abs(sy - H / 2) / H - .5, 0)) * 7.); small = blur(np.minimum(im, 6.), 2); h, w, _ = small.shape; yy, xx = np.mgrid[0:h, 0:w].astype(float); cx, cy = sx / W * w, sy / H * h; m = np.clip((small.mean(2, keepdims=True) - .10) / .5, 0, 1) * np.exp(-(((xx - cx) / (w * .30)) ** 2 + ((yy - cy) / (w * .30)) ** 2))[..., None]; src = small * m; acc = 0.; n = 40
        if s.z < 0:
            for i in range(n): u = 1 - .75 * i / n; X = np.clip(cx + (xx - cx) * u, 0, w - 1).astype(int); Y = np.clip(cy + (yy - cy) * u, 0, h - 1).astype(int); acc = acc + src[Y, X] * (.965 ** i)
            im = im + grow(acc / n, H, W) * q['rays'] * 1.15 * k_
    im = im * q['exp'] * np.array(q['tone']); im = im + np.array([1., .06, .02]) * q['red'] * .10; y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x / W - .5) * 1.0) ** 2 + ((y / H - .5) * .55) ** 2); im = im * (1 - .55 * smooth(.28, .62, r))[..., None]; out = tone(im * 1.05); L = out.mean(2, keepdims=True); out = out + (np.array([.0, .012, .028]) * (1 - L) ** 4 + np.array([.02, .004, -.012]) * L) * .8; out = np.where(out <= .0031308, out * 12.92, 1.055 * np.maximum(out, 1e-9) ** (1 / 2.4) - .055); gr = np.random.default_rng(no).normal(0, 1, (H, W, 1)); out = out + gr * .012 * q.get('grain', 1.) * (1 - .5 * L); out = out * (1 - q['black']); out = out + (1 - out) * q['white']
    if q['lid']: o = 1 - q['lid']; yy = np.abs((np.arange(H) + .5) / H - .5)[:, None] * 2; xx = ((np.arange(W) + .5) / W - .5)[None] * 2; out = out * (1 - smooth(o * 1.25 * np.sqrt(np.maximum(1 - (xx * .8) ** 2, 0)) - .16, o * 1.25 * np.sqrt(np.maximum(1 - (xx * .8) ** 2, 0)) + .02, yy))[..., None]
    return np.clip(out, 0, 1)
def render(samples):
    sc.cycles.samples = samples; p = os.path.join(TMP, 'k%d.exr' % os.getpid()); sc.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); W, H = im.size; a = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)[::-1, :, :3].astype(float)
def machine():
    sc.render.engine = 'CYCLES'; sc.render.use_persistent_data = True; cy = sc.cycles; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transmission_bounces = 2; cy.transparent_max_bounces = 24; cy.volume_bounces = 0; cy.sample_clamp_indirect = 6.; cy.sample_clamp_direct = 0; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; sc.render.use_persistent_data = True; sc.render.resolution_x = Wd; sc.render.resolution_y = int(Wd * 804 / 1920) // 2 * 2; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.view_settings.view_transform = 'Standard'
    pr = bpy.context.preferences.addons.get('cycles')
    if pr and A.get('gpu') == '1':
        for kind in ('OPTIX', 'CUDA'):
            try: pr.preferences.compute_device_type = kind; pr.preferences.get_devices(); [setattr(d, 'use', d.type == kind) for d in pr.preferences.devices]; cy.device = 'GPU'; cy.denoiser = 'OPTIX' if kind == 'OPTIX' else 'OPENIMAGEDENOISE'; print('card', kind); break
            except Exception as e: print(kind, e)
def save(a, path): H, W, _ = a.shape; im = bpy.data.images.new('x', W, H, alpha=False); im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((H, W, 1))], 2).astype('f4').ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def main():
    machine(); i, n = map(int, A.get('part', '0/1').split('/')); end = time.time() + float(A.get('time', 1e9)); base = 0; job = []
    for nm, (dur, f, sub) in SHOTS.items():
        if not nm.startswith(film + '.'): continue
        k = round(dur * FPS); job += [(nm, f, j / FPS, base + j, sub) for j in (range(0, k, STEP) if 'at' not in A else [round(float(x) * FPS) for x in A['at'].split(',')])] if not only or nm == FILM else []; base += k
    for nm, f, t, no, sub in job[i::n]:
        path = os.path.join(OUT, 'p%s-%05d.png' % (film, no))
        if os.path.exists(path) or time.time() > end: continue
        if not os.path.exists(path + '.'): 
            t0 = time.time(); SPEAR['k'] = 1.; acc = 0.; sub = 1 if A.get('sub') == '0' else sub
            for j in range(sub): F = FIRST.get(nm.split('.')[0], stage)(); F[0].sun.data.energy = 2.4 if hasattr(F[0], 'key') else 2.6; F[0].rim.data.energy = 500 if hasattr(F[0], 'key') else 60; f(t + j / sub * .5 / FPS, *F); spear(); acc = acc + render(max(SMP // sub, 6))
            save(develop(acc / sub, no), path); print('%s %.2f -> %05d  %.0f s' % (nm, t, no, time.time() - t0), flush=True)

# ================================================= film 3: the beach, three days later
class Beach:
    def __init__(s):
        n = 420; u = np.linspace(-1, 1, n); x, z = np.meshgrid(np.sign(u) * np.abs(u) ** 1.8 * 60, np.sign(u) * np.abs(u) ** 1.8 * 60); p = np.stack([x, z], -1); h = .035 * fbm(p * 1.6, 5, 3) + .012 * np.sin(z * 11 + 3 * fbm(p * .8, 3, 8)) * smooth(-2.2, 1., z) + .28 * fbm(p * .16, 3, 5) * smooth(1, 9, z) + np.where(z < -1.2, (z + 1.2) * .055, (z + 1.2) * .030) ; h -= .05 * np.exp(-((x / 1.0) ** 2 + ((z - .1) / .42) ** 2)); s.h = lambda a, b: float(h[np.abs(u * 1 - np.sign(b) * (abs(b) / 60) ** (1 / 1.8)).argmin(), np.abs(u - np.sign(a) * (abs(a) / 60) ** (1 / 1.8)).argmin()]); v = np.stack([x, h, z], -1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * n + np.arange(n - 1); f = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4); m = new_mat('cat'); q = N(m); w = q('ShaderNodeNewGeometry'); g = q.noise(w, 420., 2.); y = q('ShaderNodeSeparateXYZ', w, out=1); wet = q.step(.2, 2.0, q.m('ADD', y, q.m('MULTIPLY', q.noise(w, .8, 4.), .9))); col = q.blend(wet, (.50, .36, .23), (.13, .088, .058)); col = q.mul(col, q.m('ADD', .55, q.m('MULTIPLY', g, .9))); finish(q, q('ShaderNodeBsdfPrincipled', i={'Base Color': col, 'Roughness': q.m('SUBTRACT', .92, q.m('MULTIPLY', wet, .72)), 'Normal': q('ShaderNodeBump', i={'Strength': .5, 'Distance': .004, 'Height': g})})); s.sand = put(bpy.data.objects.new('cat', mesh_of('cat', v @ C.T, f, None, [m])))
        s.sea = sea(low=-.075, size=40, reps=9, res=int(A.get('sea', 12)), wave=.5, wind=6., col=(.012, .10, .12), foam=1.6, rough=.2, name='bien_sang'); s.sea.location.y += 178; s.sun = lamp('SUN', (0, 0, 0), (1., .66, .38), 2.6, .012, name='mat_troi'); s.rim = lamp('AREA', (4, 4, 5), (.55, .72, 1.), 160, 5, look=(0, .3, 0), name='troi_xanh'); s.spark = Cards('nuoc', 'spark'); s.mist = Cards('hoi', 'smoke'); s.bird = None
        W = 4096 if int(A.get('sky', 6144)) > 3000 else 2048; path = os.path.join(TMP, 'sang2_%d.exr' % W)
        if not os.path.exists(path):
            H = W // 2; th = np.pi - (np.arange(W) + .5) / W * 2 * np.pi; ph = (np.arange(H) + .5) / H * np.pi - np.pi / 2; th, ph = np.meshgrid(th, ph); d = np.stack([np.cos(ph) * np.cos(th), np.sin(ph), -np.cos(ph) * np.sin(th)], -1); up = d[..., 1]; S = np.array([.30, .20, -.93]); S /= np.linalg.norm(S); an = np.arccos(np.clip(d @ S, -1, 1)); e = lambda a, b, k: np.array(a) * (1 - k[..., None]) + np.array(b) * k[..., None]; col = e((1.05, .66, .42), (.16, .33, .62), smooth(-.02, .5, up)); col += np.array([2.6, 1.3, .5]) * np.exp(-an * 4.5)[..., None] + np.array([7., 4.6, 2.4]) * np.exp(-(an / .022) ** 4)[..., None]; pp = np.stack([d[..., 0], d[..., 2]], -1) / (np.abs(up) + .12)[..., None]; c = fbm(pp * 1.1 + fbm(pp * .8, 3, 2)[..., None], 7, 6); cl = smooth(.50, .72, c) * smooth(.01, .12, up); col = col * (1 - .8 * cl[..., None]) + (e((.62, .52, .52), (1.5, 1.02, .72), smooth(.75, .5, c)) + np.array([2., 1.1, .5]) * np.exp(-an * 3.5)[..., None]) * (.8 * cl)[..., None]
            im = bpy.data.images.new('t', W, H, float_buffer=True, alpha=False); im.pixels.foreach_set(np.concatenate([col, np.ones(col.shape[:2] + (1,))], -1).astype('f4').ravel()); im.filepath_raw = path; im.file_format = 'OPEN_EXR'; im.save(); bpy.data.images.remove(im)
        sky(path, .42); import kho; kho.SUN = np.array([.30, .20, -.93]) / np.linalg.norm([.30, .20, -.93]); s.sun.rotation_euler = P(-kho.SUN).to_track_quat('-Z', 'Y').to_euler(); fog(col=(.46, .40, .38), near=16, far=320, most=.36, low=0, thick=9.); s.cai = Actor('cai', .4); s.mari = Actor('mari')
    def air(s, t): clock(t); s.sea.modifiers['song'].time = 3 + t * .7
    def people(s, t, his, hers):      # he lies on the sand, his head to the sea; she kneels at his side. his, hers = [(move, from when, its own time then, round and round)]; one goes over into the next
        def at(a, list_):
            out = None
            for m_, t0, t1, loop in list_:
                if out is not None and t <= t0: break
                q = a.pose(m_, max(t - t0, 0) + t1, loop); out = q if out is None else a.mixp(out, q, ease((t - t0) / .45))
            return out
        a, m = s.cai, s.mari; x, _, z, yaw = a.h['meta']['phim_mari']; a.world(at(a, his), (0, s.h(0, 0), 0), 0.); m.world(at(m, hers), (x, s.h(x, z), z), yaw); m.wind(t, (.4, .2, 1), .03, .5); return a, m, a.bone('head')
def beach():
    if 's' not in S_: S_['s'] = Beach()
    s = S_['s']; SPEAR['k'] = 0.; s.spark.off(); s.mist.off(); s.cai.hide(); s.mari.hide(); s.air(0); sc.cycles.sample_clamp_direct = 1.6; return (s,)      # else the sun on the wet sand burns a white hole in the picture
@shot('3.1', 9.5)
def f(t, s):      # black; a bell far away; "...eight... nine..."; the lids part; she bends over him against the sun
    s.air(t); a, m, hd = s.people(t, [('phim_nam', 0, 0, True)], [('phim_quy', 0, 0, True), ('phim_goi', 6.7, 0, False)]); m.lay(); p = hd + V3(-.16, .20, .12) + shake(t, .006, .7); F = m.bone('head'); lens(p, mix(V3(.10, 6, -5.5), F + V3(-.02, .06, 0), .55 + .45 * ease((t - 6.3) / 1.0)), 24, dof=np.linalg.norm(F - p), stop=2.0, roll=.12); o = max(ease((t - 5.4) / .5) * .30 * (1 - ease((t - 6.0) / .2)), ease((t - 6.4) / .8) * 1.4); post(bloom=.16 + .25 * (1 - ease((t - 6.3) / 2)), rays=.5, lid=1 - min(o, 1.4) if o < 1 else 0, black=1 if t < 5.3 else 0, exp=mix(2.2, 1.05, ease((t - 6.2) / 2.2)))
@shot('3.2', 6.0)
def f(t, s):      # the two of them, the sea and the morning
    s.air(t); a, m, hd = s.people(t, [('phim_mo_mat', 0, 2.6, False), ('phim_tinh', 3.3, 0, True)], [('phim_quy', 0, 0, True), ('phim_che_mieng', .7, 0, False), ('phim_quy', 4.8, 0, True)]); a.lay(); m.lay(); u = ease(t / 6.); p = V3(mix(-2.6, -1.9, u), mix(.62, .85, u), mix(2.9, 2.4, u)) + shake(t, .008); lens(p, (.15, .42, mix(.1, -.3, u)), 30, dof=np.linalg.norm(hd - p), stop=2.8); post(bloom=.09, rays=.22)
@shot('3.3', 5.0)
def f(t, s):      # his hand has not let go of the spear
    s.air(t + 6); a, m, hd = s.people(t, [('phim_tinh', 0, 1., True)], [('phim_goi_ba', 0, 0, False), ('phim_quy', 3.8, 0, True)]); a.lay(); m.lay(); g = a.bone('itemR'); u = ease(t / 5.); p = g + V3(mix(-.75, -.6, u), mix(.22, .30, u), mix(.75, .35, u)) + shake(t, .005); lens(p, g + V3(.05, .02, -.05), mix(40, 34, u), dof=np.linalg.norm(g - p), stop=2.); post(bloom=.09, rays=.2)
@shot('3.4', 6.5)
def f(t, s):      # the whole bay
    s.air(t + 11); a, m, hd = s.people(t, [('phim_ngoi_day', 0, 0, False), ('phim_ngoi', 4.6, 0, True)], [('phim_do_day', 0, 0, False), ('phim_do', 4.6, 0, True)]); a.lay(); m.lay(); u = ease(t / 6.5); p = V3(mix(-1.6, -3.6, u), mix(1.1, 3.6, u), mix(3.6, 8.5, u)) + shake(t, .01); lens(p, (.2, mix(.6, 1.2, u), -6), 26); post(bloom=.10, rays=.28, black=ease((t - 5.4) / 1.1))
FIRST = {'3': beach}
if __name__ == '__main__': main()
