# How they fall: films 1c .. 11c, the same five shots for all, each with its own weather and its own way to go. Cai is in every one of them.
# c.1 he runs into the storm; c.2 he leaps; c.3 the blow, where time stands still; c.4 the fall, over his shoulder; c.5 the quiet after, and what is left goes up into the air.
NO = int(film[:-1])
if NO == 8:      # the Crow Knight does not die in his first fight: he comes apart into crows and is gone. His hill is told anew here in the words of ra_mat_dat.py
    def props(s, g):
        P_ = []; T_ = []; [P_.append(box_(p + (0, .45, 0), (g.uniform(.6, .95), g.uniform(1.0, 1.7), .22), g.normal(0, .3), i, g.normal(0, .12))) for i, p in enumerate(scatter(g, 44, 5., 20, 2.8))]; [P_.append(box_(p + (0, .05, 0), g.uniform(.2, .6, 3), g.uniform(0, 3), i + 90)) for i, p in enumerate(scatter(g, 40, 4., 13, 2.2))]; [tree_(T_, g, p + (0, -.2, 0), unit(V3(g.normal(0, .12), 1, 0)), g.uniform(1.5, 2.6), .22, 4) for p in scatter(g, 15, 9, 28, 4.6)]; still('bia_mo', P_, stony('da_', (.15, .155, .175), (.03, .035, .03), .7, .6)); still('cay', T_, stony('vo', (.05, .048, .055), (.012, .012, .016), .85, .8, True, 2.)); s.birds = Swarm('dan_qua')
    LAND = dict(soil=((.016, .016, .020), (.075, .072, .080)), wet=.4, crack=(1., .24, .05), ember=(1., .42, .14), props=props, seed=18, hills=.9, skies=dict(
        a=dict(up=14, tint=(.34, .52, 1.), cloud=(.012, .018, .034), glow=(.42, .50, .66), light=(.62, .78, 1.), rad=.15, seed=1, sun=2.4, fog=dict(col=(.013, .020, .038), near=6, far=50, most=.72)),
        b=dict(up=14, tint=(1., .30, .14), cloud=(.030, .010, .008), glow=(.95, .20, .035), light=(1., .36, .16), rad=.15, seed=1, sun=2.6, fog=dict(col=(.060, .016, .008), near=6, far=50, most=.72))))
    exec(compile(open(os.path.join(HERE, 'ra_mat_dat.py'), encoding='utf8').read(), 'ra_mat_dat.py', 'exec')); WARM = set()
def birds(y, t, n=170, wait=0.):      # what he is made of flies away
    g = R(23); s = np.maximum(t - wait - g.uniform(0, .55, n), 0); d = unit(np.c_[g.normal(.25, .8, n), g.uniform(.25, 1.3, n), g.normal(-.35, .7, n)]); p0 = np.c_[g.normal(0, .45, n), g.uniform(.4, 4., n), g.normal(0, .35, n)]; w = s[:, None]; p = p0 + d * (1.2 * w + 2.6 * w * w) + np.c_[np.sin(s * 3 + p0[:, 1] * 3), 0 * s, np.cos(s * 3 + p0[:, 1] * 3)] * .5 * np.minimum(w, 1); near = smooth(1.2, 3., np.linalg.norm(p - lens.at, axis=1)); y.birds.lay(p, unit(d + np.c_[np.cos(s * 3), 0 * s, -np.sin(s * 3)] * .4), g.uniform(.9, 1.7, n) * (s > 0) * near + 1e-4, t * 24 + g.uniform(0, 6, n), np.zeros(n))
WARM |= {'%dc.%d' % (NO, i) for i in (1, 2, 3, 4)}; CAIC = np.array([.55, .85, 1.])
HUE = {1: GREEN, 2: TEAL, 3: LAVA, 4: ACID, 5: BLOOD, 6: SNOW, 7: BOLT, 8: LAVA, 9: LAVA, 10: SUNC, 11: LAVA}[NO]; TALL = {4: 1.25, 9: 1.25}.get(NO, 1.); CHEST = {1: 2.3, 2: 2.6, 4: 3.4, 9: 2.7}.get(NO, 2.7); WET = LAND.get('water') is not None
def cai():
    if 'n' not in YARD: YARD['n'] = Actor('cai_giap', 1.6)
    return YARD['n']
def storm_(y, t, k):      # k 1: the weather of his second life; 0: what the place is when he is gone
    f = {1: lambda: (y.air(t, .3 + .6 * k, .22), y.blaze(t, 6.4, 46, (.05, 1., .32), .5 * k, (.3, .9)) if k > .05 else None), 2: lambda: (base(y, t, thick=.22), souls(y, t, 40, 7., 6., .3 + k), y.rain(t, (.4, .9, .95), 300, .35 * k) if k > .05 else None), 3: lambda: (y.air(t, .2 + .8 * k, .20, size=1 + .4 * k), y.blaze(t, 6.2, 44, None, .9 * k, (.3, .8)) if k > .05 else motes(y, t)),
         4: lambda: (base(y, t, thick=.22), fumes(y, t, .45 * k, 7., 50, 66, 3.) if k > .05 else None, y.rain(t, (.55, 1., .25), 400, .4 * k) if k > .05 else None), 5: lambda: (y.air(t, .3 + .6 * k, .18), candles(y, 9., .8 + .6 * k, (1., .06, .03) if k > .3 else (1., .42, .10)), pages(y, t, 60, 65, 3.6, 6., .3 + .7 * k, 1., 3. * k)), 6: lambda: (y.air(t, .2, .16), snow(y, 40 + t * (.15 + .5 * k), .6 * k, k=1.4), aurora(y, t, .5 + k)),
         7: lambda: (y.air(t, .2 + .6 * k, .2, wind=(4 * k, .2, 1)), storm(y, t, .15 + .85 * k)), 9: lambda: (ash(y, t, .25 + .75 * k), lava(y, t, 1.2 * k, 6, 4.4) if k > .05 else None), 10: lambda: (y.air(t, .4 + .6 * k, .18, size=1 + .4 * k), y.blaze(t, 6.2, 54, None, 1. * k, (.5, 1.3)) if k > .05 else None), 11: lambda: (road(y, t, k=.8 + .6 * k, thick=.18), y.blaze(t, 6., 48, None, .9 * k, (.4, 1.1)) if k > .05 else None)}.get(NO)
    f() if f else y.air(t, .3 + .6 * k, .22); y.disc.__setattr__('hide_render', True) if NO == 10 else None
def spear(y, n, t, k, trail=()):      # the point of his spear, and the streak it leaves
    p, d = n.tip(); y.c('mui_thuong', 'spark').lay([p, p - d * .25], [.05 + .05 * k, .04], CAIC, [7 * k + 1.5, 4 * k + 1], lens.at); k > .3 and y.light(y.pt, p + V3(0, .1, .3), CAIC, 45 * k); q = np.array(trail)
    if len(q) > 2: y.line('xoay', [q], .035, CAIC, 5. * k)
    return p
def flight(u): return V3(mix(.9, .25, u), mix(.0, CHEST - 1.15, math.sin(min(u * 1.12, 1.) * 1.571)), mix(5.2, 1.75 * TALL, u))      # his leap, u 0..1
def struck(b, t, at=(0, 0, 0)): b.world(b.pose('die', t), at, 0); return b
def halfway(n, u): return n.mixp(n.pose('run', .2), n.pose('slam', mix(.12, .36, u)), ease(u * 3))
def going(b, t):      # what is left of him comes apart and goes up; t: seconds
    q = b.parts['than']
    if 'ns' not in q: b.split('than', 1500, 7)
    def fn(c, r): e = ease_((t - .15 - .9 * np.clip(np.abs(c[:, 2]) * .12 + np.abs(c[:, 0]) * .10 + .35 * (r[:, 0] * .3 + .5), 0, 2)) / 1.5); up = np.c_[.35 * r[:, 1] + .5 * np.sin(t + c[:, 0]), .9 + .5 * np.abs(r[:, 2]), .35 * r[:, 3]] * (e ** 1.6 * 2.6)[:, None]; return up, r[:, 4:7] * (e * 2.2)[:, None], 1 - e ** 1.3
    b.shards('than', fn)
def lights(y, b, t, k=1., n=150, col=None):      # and turns to light on its way
    v = b.parts['than'].get('now')
    if v is None: return
    g = R(17); p0 = v[g.integers(0, len(v), n)]; w = np.clip((t - g.uniform(0, 1.6, n)) / 2.2, 0, 1); p = p0 + np.c_[.5 * np.sin(t * 1.3 + g.uniform(0, 6, n)) * w, 3.4 * w ** 1.2, .4 * np.cos(t + g.uniform(0, 6, n)) * w]; y.c('hoa_sang', 'spark').lay(p, g.uniform(.012, .034, n), HUE * .55 + np.array([.45, .42, .36]) if col is None else col, 9 * k * np.sin(w * 3.14), lens.at, vel=np.tile([[0, .07, 0]], (n, 1)))
def undo(y, b, t):      # c.4: what he was made of leaves him. t: seconds since the blow
    k = math.exp(-1.3 * t); h = b.bone('head')
    {1: lambda: y.spray(t, GREEN, 170, 7, 12, 90, h, (.4, 2.), -1.5, drag=.9), 2: lambda: (splash(y, max(t - 1.5, 0), 8, .9 * (t > 1.5), seed=93), y.spray(t, (.5, 1., .95), 90, 5, 8, 90, h, (.6, 2.), -2., drag=.8)), 3: lambda: (y.chips(t, 'rock', 90, 6, (.06, .4), 91, (0, 2.6, .2), 9, CLAY * .7, .6 * k, (1., .2, .03)), y.dust(max(t - 1.4, 0), (.15, .10, .06), 34, 6, .6 * (t > 1.4))),
     4: lambda: (splash(y, max(t - 1.3, 0), 10, 1. * (t > 1.3), seed=93), y.spray(t, ACID, 150, 8, 12, 90, h, (-.2, 1.2), 7.)), 5: lambda: (y.spray(t, (1., .03, .02), 150, 7, 4, 90, h, (-.2, 1.2), 8., size=1.4), y.chips(t, 'page', 120, 7, (.15, .3), 91, h, .8, (.62, .52, .40), 2.5 * k, (1., .12, .03), drag=0) if False else y.chips(t, 'page', 120, 7, (.15, .3), 91, h, .8, (.62, .52, .40), 2.5 * k, (1., .12, .03), stop=1.2)), 6: lambda: (y.chips(t, 'ice', 170, 9, (.1, .5), 91, (0, 2.4, 0), 5, ICE_ * .9, .5 * k, SNOW, rough=.06, spec=1.), y.dust(t, (.16, .21, .30), 28, 6, .5)),
     7: lambda: (arcs(y, t, [V3(math.sin(w) * 5, .05, math.cos(w) * 4) for w in np.arange(12) * .52], h, power=7 * k, duty=.7 * k, jag=.3), y.spray(t, (1., .42, .08), 170, 9, 18, 90, h, (-.2, 1.2), 8.)), 8: lambda: (birds(y, t, 170, 1.0), y.spray(t, (1., .42, .10), 150, 8, 16, 90, h, (-.2, 1.2), 7.)), 9: lambda: (y.spray(t, (1., .4, .07), 220, 11, 18, 90, (0, 2.6, .4), (-.2, 1.3), 7., size=1.3), y.dust(max(t - 1.5, 0), (.11, .07, .055), 44, 10, .7 * (t > 1.5)), y.ring(max(t - 1.5, 0), (1., .4, .1), 3 * (t > 1.5), 11)), 10: lambda: (halo(y, b, t, k, r=1.25 + 1.6 * t, n=24, power=6), y.ring(t, GOLD, 6, 12, h, 'vong2')), 11: lambda: (y.chips(t, 'slab', 90, 8, (.15, .5), 91, (0, 2.8, -.3), 8, (.14, .075, .04), 1.2 * k, EMB), y.spray(t, (1., .42, .10), 170, 9, 18, 90, h, (-.2, 1.2), 6.))}[NO]()
@shot('%dc.1' % NO, 1.7)
def f(t, y, a, b):      # into it
    n = cai(); u = t / 1.7; b.world(b.pose('howl', .75 + t * .8), (0, 0, 0), 0); b.lay(); glow(b, 1.); z = mix(10.2, 5.4, u); n.world(n.pose('run', t, True), (.9, 0, z), math.pi); n.wind(t, (.1, -.1, 1), .16, 2.); n.lay(); lens(V3(mix(2.7, 2.3, u), mix(1.0, .85, u), z + mix(3.6, 2.9, u)) + shake(t * 4, .02), (mix(.4, .3, u), mix(2.1, 2.3, u) * TALL, 1.), 25, roll=-.03); y.rims(1.2, front=50); storm_(y, t + 40, 1.); y.crack(5, 13); spear(y, n, t, .7); y.light(y.low, (0, .5, 1.8), HUE, 90); y.look((0, 3.4 * TALL, .5), HUE * .3 + .7, 40)
    if WET: s = t % .27; y.spray(s, (.8, 1., 1.), 60, 3.2, 4, int(t / .27), (.9, .05, z + .1), (.4, 1.6), size=1.3, name='chan')
    else: y.smoke(np.array([[.9 + .1 * math.sin(i * 5), .15 + .25 * (t - i * .13), 10.2 - 2.82 * i * .13] for i in range(int(t / .13) + 1)]), .35 + .3 * (t - np.arange(int(t / .13) + 1) * .13), y.mcol * 1.6, .45 * np.exp(-1.6 * (t - np.arange(int(t / .13) + 1) * .13)), 12, 'bui_chan')
    post(bloom=.14, rays=.5, exp=1.2, black=1 - ease(t / .25))
@shot('%dc.2' % NO, 1.2)
def f(t, y, a, b):      # off the ground; slower and slower
    n = cai(); u = 1 - (1 - t / 1.2) ** 1.7; w = u * .94; b.world(b.pose('attack1', .15 + .30 * u), (0, 0, 0), 0); b.lay(); glow(b, 1.2); o = flight(w); n.world(halfway(n, u), o, math.pi + .1); n.wind(t * .6, (0, -.5, 1), .32, 1.5); n.lay(); lens(V3(mix(5.4, 4.6, u), mix(.7, 1.1, u), mix(5.6, 5.0, u)) + shake(t * 2, .01), mix(V3(.6, 1.7, 2.6), V3(.1, CHEST + .35, 1.3), ease(u)), mix(23, 25, u), roll=.06); y.rims(1.3, front=80); storm_(y, 42 + t * .5, 1.); y.crack(5, 13); T_ = []
    for q in np.linspace(max(w - .35, 0), w, 12): n.world(halfway(n, q / .94), flight(q), math.pi + .1); T_.append(n.tip()[0])
    n.world(halfway(n, u), o, math.pi + .1); spear(y, n, t, .6 + 1.2 * u, T_); y.look(o + V3(0, 1.4, 0), (.85, .92, 1.), 60); post(bloom=.15, rays=.4, exp=1.22)
@shot('%dc.3' % NO, 1.0)
def f(t, y, a, b):      # the blow
    n = cai(); hit = .20; s = max(t - hit, 0); on = t >= hit; k = math.exp(-3.2 * s) * on; slow = s * .22; b.world(b.pose('attack1', .45) if not on else b.pose('die', .02 + slow), (0, 0, -.10 * (1 - math.exp(-5 * s))), 0); b.lay(); glow(b, 1.2 if not on else 2.4 * k + .5); w = .94 + .06 * min(t / hit, 1); o = flight(w) - V3(0, .25 * slow, 0); n.world(n.pose('slam', .36 + min(t / hit, 1) * .10 + slow * .2), o, math.pi + .1); n.wind(t * .5, (0, .4, 1), .34, 1.5); n.lay(); c = V3(.10, CHEST, .75 * TALL); lens(V3(mix(4.0, 3.5, t), mix(1.6, 1.8, t), mix(5.2, 4.6, t)) + shake(t * 3, .10 * k), c + V3(.15, -.15, .2), 29, roll=-.05 - .03 * k); y.rims(1.3 + 1.5 * k, front=70 + 90 * k); storm_(y, 43 + t * .15, 1.); y.crack(5 + 14 * k, 14); spear(y, n, t, 1.4)
    if on:
        g = R(5); m = 15; a_ = g.uniform(0, 6.283, m); L = g.uniform(.8, 4.6, m) * (1 - math.exp(-9 * s)); d = np.c_[np.cos(a_), np.sin(a_), .25 + 0 * a_]; y.c('tia_no', 'streak').lay(c + d * (L * .55)[:, None], g.uniform(.015, .045, m), CAIC * .5 + .5, 1.3 * k + .15, lens.at, vel=d * L[:, None]); y.spray(s * .30, CAIC * .4 + .6, 120, 15, 12, 71, c, (-1., 1.), 3., size=1.2); y.spray(s * .30, HUE, 220, 12, 26, 72, c, (-1., 1.), 3., size=1.6, name='tia2'); y.ring(s * .8, CAIC, 7, 7, c, 'vong_dam', 4.); y.light(y.pt, c + V3(.2, .1, .8), CAIC * .6 + .4, 420 * k + 40); q = np.linspace(-1, 1, 24); y.line('xoay', [c + np.c_[q * 1.5, -q * 1.9 + .35 * (1 - q * q), .35 + .3 * (1 - q * q)]], .035, CAIC * .5 + .5, 5 * k + .8)
    post(bloom=.15 + .10 * k, rays=.45 + .3 * k, exp=1.2 + .5 * k, white=.9 * math.exp(-16 * s) * on)
@shot('%dc.4' % NO, 3.2)
def f(t, y, a, b):      # the fall
    n = cai(); s = t + .1; k = math.exp(-1.0 * t); u = ease(t / 3.2); L = b.len('die'); sink = -2.6 * float(ease_((t - 1.5) / 2.2)) if NO in (2, 4) else 0.
    if NO == 8: b.world(b.pose('quy' if 'quy' in b.mv else 'phase', min(t * 1.1, 1.1)), (0, 0, 0), 0)
    else: struck(b, .10 + t * (L - .15) / 2.9, (0, sink, 0))
    b.wind(t, (0, .3, 1), .05)
    if NO == 8: going(b, (t - .7) * 1.6)
    b.lay(); glow(b, max(1.6 * k - .25, 0) * (.7 + .3 * math.sin(t * 27)) + .02); e = ease((t - 1.3) / .9); n.world(n.mixp(n.pose('slam', .62), n.pose('idle', t), e), (-1.55, 0, 4.7), math.pi - .25); n.wind(t, (.2, .2, 1), .30 * k + .08); n.lay(); lens(V3(mix(.6, .1, u), mix(.75, 1.25, u), mix(8.6, 9.3, u) + (1.2 if TALL > 1 else 0)) + shake(t * 3, .06 * math.exp(-3 * t) + .06 * math.exp(-4 * max(t - 1.7, 0)) * (t > 1.7) + .005), (mix(-.1, -.35, u), mix(2.2 * TALL, 1.35, u), 0), 27); y.rims(1.2 * (.5 + .5 * k), front=46); storm_(y, t + 44, k); y.crack(6 * k, 14); undo(y, b, s); spear(y, n, t, .6 * k); y.light(y.low, (0, .6, 1.6), HUE, 160 * k); y.look((-1.6, 1.4, 4.4), (.8, .88, 1.), 16); post(bloom=.14, rays=.5, exp=1.18 + .4 * math.exp(-7 * t), white=.35 * math.exp(-10 * t))
@shot('%dc.5' % NO, 4.0)
def f(t, y, a, b):      # quiet
    n = cai(); u = ease(t / 4.0); L = b.len('die')
    if NO == 8: b.hide(); birds(y, t + 2.2)
    elif NO in (2, 4): b.hide(); y.ring(t % 2.2, (.6, .9, .9), .7, 6, (0, .05, -.4), 'vong_tan', 1.4)
    else: struck(b, L, (.6, 0, -1.6)); b.lay(); lights(y, b, t - .5); going(b, t - .5); b.lay(); glow(b, .02)
    n.world(n.pose('idle', t + .4), (-1.05, 0, 3.3), .30); n.wind(t, (.7, .15, .4), .16); n.lay(); h = n.bone('head'); lens(V3(mix(-.2, .25, u), mix(1.0, 1.25, u), mix(7.3, 6.5, u)) + shake(t, .006), (mix(-.15, .05, u), mix(1.30, 1.45, u), 2.), 28); y.rims(.7, front=60); storm_(y, t + 50, 0.); y.look(h, (1., .93, .84), 26); y.light(y.pt, (.6, 1.4, -1.2), HUE * .5 + .5, 60 * math.sin(min(t / 3.6, 1) * 3.14)); spear(y, n, t, .12)
    if WET: y.ring(t % 1.9, (.7, .95, .95), .8, 1.6, (-1.05, .05, 3.3), 'vong_chan', 1.6)
    if NO in (2, 4): souls(y, t, 44, 5., 6., 1.4, 91, .12) if NO == 2 else bubbles(y, t, .6, 1.6, 50)
    if NO != 8 and 'birds' in y.__dict__: y.birds.off()
    post(bloom=.13, rays=.75, exp=1.28, black=ease((t - 3.7) / .3), white=.25 * math.exp(-5 * t))
