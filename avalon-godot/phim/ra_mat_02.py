# The Old Ferryman. 2a: a lantern under black water, the keel of a boat, and a man under the boat. 2b: he shuts himself in it, the river turns round him, and what comes up has the arms of all who could not pay.
exec(open(os.path.join(HERE, 'ra_mat_dat.py'), encoding='utf8').read())
def props(s, g):
    reed = []; [reed.append(beam_(p + (0, -.3, 0), p + V3(g.normal(0, .25), g.uniform(.7, 2.1), g.normal(0, .25)), .022, .006, i, 4)) for i, c in enumerate(scatter(g, 46, 6., 17, 2.4)) for p in c + g.normal(0, .5, (7, 3)) * [1, 0, 1]]; still('say', reed, stony('lau', (.10, .11, .08), (.03, .035, .03), .8)); wood = []; s.lan = []
    for i, p in enumerate(scatter(g, 20, 6., 20, 2.6)): wood.append(beam_(p + (0, -1, 0), p + V3(g.normal(0, .2), g.uniform(.8, 2.4), g.normal(0, .2)), .12, .10, 90 + i))
    for x, z in ((-4.6, -3.5), (4.9, -5.), (-7., -9.), (7.6, -11.), (-3.2, -15.)): wood += [beam_((x, -1, z), (x + .1, 2.6, z), .08, .06, int(90 + z)), beam_((x, 2.5, z), (x + .55 * np.sign(-x), 2.7, z), .05, .04, 5)]; s.lan.append(V3(x + .55 * np.sign(-x), 2.35, z))
    for k in range(9): z = -5 - k * 1.1; wood.append(box_((-10.5, .55 + .05 * math.sin(k * 3), z), (4.6, .10, .9), .05, k))
    for cx, cz, yw, roll in ((6.2, -7.5, .8, .5), (-8.2, -5.0, -1.9, .35)):      # drowned boats, ribs and all
        Q = qrot(qax((0, 1, 0), yw)) @ qrot(qax((1, 0, 0), roll))
        for q in np.linspace(-1, 1, 9): w = 1.0 * (1 - abs(q) ** 2.4) + .05; wood.append(pipe_([Q @ V3(q * 2.5, .9 * (1 - .75 * math.cos(a) ** 1) - .3 + .5 * q * q, w * math.sin(a)) + V3(cx, 0, cz) for a in np.linspace(-1.5, 1.5, 9)], .045, 6, 3))
        [wood.append(pipe_([Q @ V3(q * 2.5, .9 * (1 - .75 * math.cos(a)) - .3 + .5 * q * q, (1.0 * (1 - abs(q) ** 2.4) + .05) * math.sin(a)) + V3(cx, 0, cz) for q in np.linspace(-1, 1, 12)], .05, 6, 4)) for a in (-1.5, -.9, 0, .9, 1.5)]
    still('go_muc', wood, stony('go_', (.060, .062, .055), (.012, .018, .018), .7, .8, True, 1.6)); far = []; [tree_(far, g, p + (0, -.5, 0), V3(0, 1, 0), g.uniform(2., 3.4), .3, 3) for p in scatter(g, 14, 24, 40, 6)]; still('bo_xa', far, stony('vo', (.05, .06, .06), (.01, .015, .015), .9))
def base(y, t, **k): y.air(t, .35, k.get('thick', .30), size=1.); y.c('den_treo', 'spark').lay(np.array(y.lan) + .03 * np.sin(t * 2 + np.arange(5))[:, None], .20, TEAL, 9, lens.at)
def souls(y, t, n=30, r=7., h=4.5, k=1., seed=8, spin=.25):      # lost ones: pale lights with a tail
    g = R(seed); a = g.uniform(0, 6.3, n) + t * spin * g.uniform(.6, 1.6, n); q = r * g.uniform(.35, 1., n); p = np.c_[np.sin(a) * q, .4 + (h * g.random(n) + t * .5) % h, np.cos(a) * q]; y.c('hon', 'spark').lay(p, g.uniform(.03, .075, n) * smooth(1.5, 4., np.linalg.norm(p - lens.at, axis=1)), (.30, 1., .90), 3. * k * (.6 + .4 * np.sin(t * 4 + a * 5)), lens.at, vel=np.c_[.5 * np.cos(a), -1. + 0 * a, -.5 * np.sin(a)] * .20)
def drops(y, t, A_, n=90, seed=4, k=1.): g = R(seed); p = np.c_[g.normal(0, .8, n), (g.uniform(0, 4.6, n) - 7 * t) % 4.6, g.normal(0, .7, n)]; y.c('giot', 'spark').lay(p, .012, (.6, .95, 1.), 2.2 * k, lens.at, vel=np.tile([[0, -.09, 0]], (n, 1)))
def splash(y, s, v=8., k=1., at=(0, 0, 0), seed=11): y.spray(s, (.5, .9, 1.), 260, v, 3.5 * k, seed, V3(*at) + (0, .1, 0), (.6, 2.2), size=1.7, name='nuoc', decay=1.); y.dust(s, (.16, .24, .27), 26, v * .55, .5 * k, seed + 1, at, 'bot', 1.4)
def arms(y, t, u, n=9, r=2.6, seed=71, power=.7, h=2.6):      # hands of water that come up out of the river
    g = R(seed); P_, W = [], []
    for i in range(n):
        a = i / n * 6.283 + g.uniform(-.2, .2); e = float(ease_((u - .05 * (i % 5)) / .5)); H = h * g.uniform(.7, 1.2) * e
        if e < .02: continue
        q = np.linspace(0, 1, 18)[:, None]; d = V3(math.sin(a), 0, math.cos(a)); s = V3(d[2], 0, -d[0]); at_ = lambda q: d * (r * (1 - .10 * q) - .9 * q * q) + V3(0, 1, 0) * H * q + s * .28 * np.sin(q * 4 + t * 3 + i); arm = at_(q); P_.append(arm); W.append(power)
        for f in range(4): b = arm[-1]; o = s * (f - 1.5) * .17 - d * .10; w = np.linspace(0, 1, 8)[:, None]; P_.append(b + o * w * 1.3 + V3(0, 1, 0) * .46 * e * w - d * .34 * w * w * (1 + .3 * math.sin(t * 5 + f + i))); W.append(power)
    if P_: y.line('tay', P_, .050, (.10, .62, .60), W); y.line('gan', P_, .064, (.05, .30, .30), [w * .35 for w in W]) if False else None
LAND = dict(water=(.004, .012, .014), crack=TEAL * .9, ember=(.3, 1., .9), props=props, seed=12, skies=dict(
    a=dict(up=11, tint=(.20, .42, .52), cloud=(.008, .018, .024), glow=(.20, .36, .42), light=(.50, .85, 1.), rad=.12, seed=7, sun=1.6, fog=dict(col=(.010, .024, .032), near=5, far=40, most=.85, thick=3.2)),
    b=dict(up=11, tint=(.08, .60, .60), cloud=(.004, .026, .028), glow=(.09, .60, .56), light=(.25, 1., .95), rad=.12, seed=9, sun=2.2, fog=dict(col=(.005, .045, .048), near=5, far=42, most=.80, thick=3.6))))
WARM = {'2b.4', '2b.5'}
@shot('2a.1', 2.2)
def f(t, y, a, b):
    u = ease(t / 2.2); lens(V3(mix(-1.6, -.6, u), mix(.42, .75, u), mix(8.6, 7.0, u)) + shake(t, .012), (0, mix(1.6, .8, u), -3), 28); y.rims(.12, front=14); base(y, t); souls(y, t, 16, k=ease(t)); e = ease((t - .5) / 1.3); y.crack(16 * e * (.85 + .15 * math.sin(t * 9)), 1. + 3.6 * e); y.light(y.low, (0, .35, .3), TEAL, 130 * e)
    g = R(3); n = 60; q = (g.random(n) + t * .9) % 1; an = g.uniform(0, 6.3, n); r = 1.6 * g.random(n) ** .5; y.c('bong', 'ring').lay(np.c_[np.sin(an) * r, np.full(n, .04), np.cos(an) * r], .03 + .22 * q, TEAL, 1.8 * e * (1 - q), lens.at, flat=(0, 1, 0)); post(bloom=.14, rays=.5, exp=1.4, black=1 - ease(t / .45))
@shot('2a.2', 1.8)
def f(t, y, a, b):
    u = ease(t / 1.3); s = max(t - .12, 0); a.world(a.pose('phase', 1.32), (0, mix(-3.4, -.12, u), 0), .5 * (1 - u)); a.lay(); glow(a, .6); lens(V3(2.0, mix(.45, .7, u), mix(6.3, 5.8, u)) + shake(t * 3, .05 * math.exp(-1.6 * t)), (0, mix(.8, 1.5, u), 0), 27, roll=.03); y.rims(1., front=40); base(y, t + 3); souls(y, t + 3, 20); splash(y, s, 9.); drops(y, t, a, k=ease(t * 2)); y.crack(14, 5); y.light(y.low, (0, .4, 1.8), TEAL, 160); y.ring(s, (.6, 1., 1.), 1.6, 8, (0, .06, 0), fade=1.6); post(bloom=.13, rays=.5, exp=1.4)
@shot('2a.3', 1.7)
def f(t, y, a, b):
    u = ease(t / 1.7); a.world(a.pose('phase', 1.35 + min(t * .75, 1.0)), (0, -.1, 0), 0); a.lay(); glow(a, .7); lens(V3(mix(-2.6, -1.5, u), mix(.5, 1.7, u), mix(4.3, 4.6, u)) + shake(t, .012), (0, mix(1.2, 2.6, u), 0), 27); y.rims(1.1, front=34); base(y, t + 6); souls(y, t + 6, 24); drops(y, t + 2, a, 130); y.crack(10, 5); y.light(y.low, (0, .4, 1.5), TEAL, 110); y.ring(t, (.6, 1., 1.), .9, 6, (0, .06, 0), fade=1.4); post(bloom=.14, rays=.5, exp=1.4)
@shot('2a.4', 1.4)
def f(t, y, a, b):
    u = ease(t / 1.4); a.world(a.pose('idle', .5 + t), (0, 0, 0), 0); a.lay(); h = a.bone('head'); e = ease((t - .45) / .3); glow(a, .25 + 1.3 * e); p = h + V3(mix(.55, .30, u), mix(-.30, -.16, u), mix(2.0, 1.45, u)); lens(p + shake(t, .005), h + V3(0, .04, .1), 36, dof=1.55, stop=1.8); y.rims(.8, front=22); base(y, t + 8); drops(y, t + 3, a, 60); y.look(h, TEAL, 5 * e); y.light(y.pt, h + V3(0, .1, .7), TEAL, 6 * e); g = R(6); n = 7; y.smoke(h + np.c_[g.normal(0, .1, n), -.2 + .15 * t * g.random(n), .4 + .3 * g.random(n)], .15 + .15 * t, (.05, .15, .15), .20 * e); post(bloom=.17, rays=.3, exp=1.45)
@shot('2a.5', 3.2)
def f(t, y, a, b):
    s = max(t - .35, 0); on = t >= .35; k = math.exp(-2.4 * s) * on; u = ease(t / 3.2); a.world(play(a, 'howl', t, 1.25), (0, 0, 0), 0); a.lay(); glow(a, .8 + k); lens(V3(mix(1.1, -.4, u), mix(.42, .6, u), mix(6.2, 7.6, ease(t / 1.2))) + shake(t * 2.6, .035 * k + .006), (0, 2.25, 0), 25); y.rims(1.1 + .6 * k, front=60); base(y, t + 10, thick=.24); y.crack(9 + 12 * k, 9); y.light(y.low, (0, .4, 1.5), TEAL, 80 + 200 * k); y.look((0, 3.1, .5), (.7, 1., .95), 30)
    if on: splash(y, s, 9, .8); y.ring(s, TEAL, 5, 10, (0, .08, 0)); souls(y, s + 2, 60, 2. + 6 * (1 - math.exp(-2 * s)), 6., 1.4, 18, .9)
    post(bloom=.15 + .08 * k, rays=.55, exp=1.35 + .3 * k, black=ease((t - 2.9) / .3))
@shot('2b.1', 1.3)
def f(t, y, a, b):
    u = ease(t / 1.3); a.world(a.pose('phase', 1.05 * u), (0, 0, 0), .3); a.lay(); glow(a, .3 + .5 * abs(math.sin(t * 23))); lens(V3(mix(-3.2, -2.7, u), mix(1.6, .7, u), mix(5.2, 4.7, u)) + shake(t * 2, .02), (0, mix(2.4, 1.2, u), 0), 27, roll=.04); y.rims(.9, front=36); base(y, t + 20); drops(y, t, a, 60); y.crack(7, 4); y.line('xoay', helix(t, 5, 4.6, 2.6, .06, .10, .5, 1.6, seed=1), .014, TEAL, 2.2 * u); splash(y, max(t - .75, 0), 5, .7 * (t > .75)); post(bloom=.13, rays=.4, exp=1.35 + .6 * math.exp(-t * 9), white=.5 * math.exp(-t * 14))
@shot('2b.2', 1.7)
def f(t, y, a, b):      # from above: the river turns
    u = ease(t / 1.7); a.world(a.pose('phase', 1.05 + .30 * u), (0, -.35 * u, 0), .3 - 2.6 * u * u); a.lay(); glow(a, .5); an = mix(-.5, .6, u); lens(V3(math.sin(an) * 7.4, mix(3.0, 5.2, u), math.cos(an) * 7.4) + shake(t, .02), (0, .8, 0), 25, roll=mix(0, .12, u)); y.rims(1., front=30); base(y, t + 23); y.crack(12 + 16 * u, 3 + 6 * u); y.light(y.low, (0, .5, 1.6), TEAL, 180 * u)
    y.line('xoay', helix(t * (1 + u), 9, 6.2, 1.3, .08, .10, 1.1, 2.6, 60), .014, TEAL, 2.2 * ease(t / .4)); g = R(8); n = 150; q = (g.random(n) + t * .55) % 1; an2 = g.uniform(0, 6.3, n) + q * 7 + t * 2; r = 6.4 * (1 - q) + 1.; y.c('bot_xoay', 'spark').lay(np.c_[np.sin(an2) * r, .08 + .5 * q ** 3, np.cos(an2) * r], g.uniform(.02, .05, n), (.6, 1., 1.), 4 * np.sin(q * 3.14), lens.at, vel=np.c_[np.cos(an2), 0 * an2, -np.sin(an2)] * .35); souls(y, t, 50, 5.5 * (1 - .5 * u), 3.5, 1.3, 28, 2.4); arms(y, t, (t - .75) / .9, 11, 2.9); post(bloom=.16, rays=.3, exp=1.4)
@shot('2b.3', 1.1)
def f(t, y, a, b):      # the hands close over the boat
    u = t / 1.1; a.world(a.pose('phase', 1.33), (0, -.35 - .25 * u + .03 * math.sin(t * 50) * u, 0), -2.3 - 1.2 * u); a.lay(); glow(a, 1. + 2 * u); lens(V3(mix(1.6, .5, u), mix(.8, 1.1, u), mix(6.4, 4.9, u)) + shake(t * 3, .01 + .05 * u * u), (0, mix(1.6, 1.4, u), 0), 27, roll=-.05 * u); y.rims(1. + u, TEAL, 30); base(y, t + 25); y.crack(26 + 40 * u * u, 9); arms(y, t, .8, 13, mix(2.7, 1.5, ease(u)), 72, .9 + 1.4 * u * u, 3.0); y.gather(t, TEAL, 130, 5., 4., 8 + 10 * u, mid=(0, 1.3, 0), speed=1.3); y.line('xoay', helix(t * 2, 8, 5., .8, .08, 2.4, 1.2, 3., 50), .010, TEAL, 2 + 3 * u); y.light(y.low, (0, .5, 1.6), TEAL, 200 + 500 * u ** 3); y.light(y.pt, (0, 1.4, 1.2), TEAL, 160 * u ** 3); post(bloom=.16 + .06 * u, rays=.35, exp=1.35 + .5 * u ** 3, white=ease((t - .94) / .15))
@shot('2b.4', 1.7)
def f(t, y, a, b):
    k = math.exp(-2.4 * t); u = ease(t / 1.7); b.world(b.pose('phase', 1.35 + min(t * .8, .95)), (0, 0, 0), 0); b.lay(); glow(b, .8 + 1.2 * k); lens(V3(mix(-.6, -1.4, u), mix(1.1, .6, u), mix(4.8, 8.2, 1 - math.exp(-3 * t))) + shake(t * 3, .07 * k + .008), (0, mix(2.0, 2.6, u), 0), 25, roll=.05 * k * math.sin(t * 34)); y.rims(1.2 + k, TEAL, 46); base(y, t + 27, thick=.22); y.crack(30 * k + 8, 14); splash(y, t, 14, 1.6, seed=51); y.ring(t, TEAL, 7, 11, (0, .1, 0)); y.chips(t + .05, 'needle', 46, 11, (.4, 1.4), 52, (0, 1.6, 0), 6, (.06, .06, .055), rough=.7); y.spray(t, TEAL, 160, 12, 16, 53, (0, 1.8, 0), (-.2, 1.2), 2., drag=1.6); arms(y, t, 1. - .5 * t, 12, 3. + 2.6 * u, 74, 1.0 * k + .6, 3.4); souls(y, t + 4, 90, 2 + 7 * (1 - math.exp(-2 * t)), 6., 1.6, 58, .8); y.column(t, TEAL, 30, 1.6, 9, 4 * k); y.light(y.low, (0, .5, 1.6), TEAL, 80 + 260 * k); post(bloom=.15 + .06 * k, rays=.5, exp=1.2 + .2 * k, white=math.exp(-8 * t))
@shot('2b.5', 3.2)
def f(t, y, a, b):
    s = max(t - .5, 0); k = math.exp(-3 * s) * (t > .5); u = ease(t / 3.2); b.world(play(b, 'howl', t, 1.3), (0, 0, 0), 0); b.lay(); glow(b, .9 + .6 * k + .1 * math.sin(t * 9)); lens(V3(mix(-1.2, .4, u), mix(.42, .6, u), mix(7.4, 8.8, u)) + shake(t * 2.6, .04 * k + .008), (0, 2.6, 0), 25); y.rims(1.2 + .7 * k, TEAL, 56); base(y, t + 30, thick=.22); y.crack(9 + 12 * k, 14); arms(y, t, 1., 11, 4.6, 75, .6, 2.7); souls(y, t + 6, 80, 7., 6.5, 1.4, 68, .5); y.ring(s, TEAL, 5 * (t > .5), 10, (0, .1, 0)); splash(y, s, 9, .8 * (t > .5), seed=61); y.rain(t, (.4, .9, .95), 320, .35); y.look((0, 3.2, .6), (.6, 1., .95), 30); y.light(y.low, (0, .4, 1.6), TEAL, 60 + 120 * k); y.line('xoay', helix(t * .8, 7, 7., 3., .07, .08, .8, 1.2, 50), .016, TEAL, 2.4); post(bloom=.15, rays=.55, exp=1.3 + .3 * k, black=ease((t - 2.9) / .3))
