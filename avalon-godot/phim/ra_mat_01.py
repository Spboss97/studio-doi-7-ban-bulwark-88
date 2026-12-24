# The Grave Stag. 1a: stones rise in the wood, two lamps come swinging through the mist, and the whole graveyard walks in on four legs. 1b: he kneels, the graves give their dead back to him, and his antlers catch a green fire.
exec(open(os.path.join(HERE, 'ra_mat_dat.py'), encoding='utf8').read())
def props(s, g):
    parts = []
    for p in scatter(g, 34, 8.5, 34, 2.6): tree_(parts, g, p + (0, -.4, 0), unit(V3(g.normal(0, .08), 1, g.normal(0, .06))), g.uniform(2.2, 3.4), g.uniform(.20, .38), 4 if np.linalg.norm(p) < 20 else 3, .42, .12)
    still('rung', parts, stony('vo_cay', (.075, .080, .070), (.012, .020, .014), .85, .9, True, 2.)); s.graves = [(p + (0, float(s.height(p[0], p[2])) , 0), g.uniform(-.35, .35), g.normal(0, .10), slab(g.uniform(.32, .5), g.uniform(.8, 1.5), .085, 200 + i)) for i, p in enumerate(scatter(g, 40, 4.2, 15, 1.9))]; s.moss = stony('bia_', (.17, .19, .175), (.03, .05, .035), .7)
def graves(y, up):      # up(i, place): how far out of the ground, 0 to 1
    P_ = []
    for i, (p, yaw, tl, (v, f)) in enumerate(y.graves): k = up(i, p); Q = qrot(qax((0, 1, 0), yaw)) @ qrot(qax((0, 0, 1), tl)); P_.append((v @ Q.T + p + (0, -1.7 * (1 - k), 0), f))
    o = bpy.data.objects.get('bia_moc'); o and bpy.data.objects.remove(o); still('bia_moc', P_, y.moss)
def wisps(y, t, n=40, k=1., at=(0, 0, 0), r=9., seed=8, h=4., name='hon'): g = R(seed); a = g.uniform(0, 6.3, n) + t * g.uniform(-.5, .5, n); q = r * g.uniform(.25, 1., n); p = np.c_[np.sin(a) * q, .5 + h * g.random(n) + .3 * np.sin(t * 1.6 + a * 3), np.cos(a) * q] + V3(*at); y.c(name, 'spark').lay(p, g.uniform(.03, .10, n), GREEN, 9 * k * (.6 + .4 * np.sin(t * 5 + a * 5)), lens.at)
def leaves(y, t, n=60, seed=9, out=0., col=(.05, .09, .03), hot=0.): g = R(seed); p = np.c_[g.uniform(-7, 7, n), (g.uniform(0, 7, n) - t * g.uniform(.5, 1.1, n)) % 7, g.uniform(-6, 5, n)] + np.c_[.5 * np.sin(t * 1.6 + np.arange(n)), 0 * np.arange(n), 0 * np.arange(n)]; p = p + unit(p) * out; y.b('la', 'leaf', rough=.5).lay(p, g.uniform(.12, .28, n) * smooth(1., 2.2, np.linalg.norm(p - lens.at, axis=1)), turn=g.normal(size=(n, 3)) * 1.5 + g.normal(size=(n, 3)) * t * 1.6, col=col, hot=hot * g.random(n), hcol=GREEN)
def horns(A_): return A_.bone('head', (.9, 1.1, 0)), A_.bone('head', (-.9, 1.1, 0))
LAND = dict(soil=((.010, .014, .009), (.060, .072, .050)), wet=.45, crack=GREEN * 1., ember=(.25, 1., .45), props=props, seed=11, skies=dict(
    a=dict(up=13, tint=(.26, .46, .52), cloud=(.014, .024, .028), glow=(.28, .44, .40), light=(.62, .95, .88), rad=.13, seed=4, fog=dict(col=(.014, .028, .032), near=4, far=34, most=.86, thick=3.4)),
    b=dict(up=13, tint=(.10, .75, .35), cloud=(.006, .030, .014), glow=(.12, .74, .30), light=(.25, 1., .48), rad=.13, seed=4, fog=dict(col=(.010, .055, .026), near=5, far=38, most=.80, thick=3.4))))
WARM = {'1b.4', '1b.5'}
@shot('1a.1', 2.2)
def f(t, y, a, b):
    u = ease(t / 2.2); graves(y, lambda i, p: ease_((t - .35 - .045 * i) / .35) if i % 5 else 1.); lens(V3(mix(1.2, .5, u), mix(.5, .8, u), mix(9.2, 7.6, u)) + shake(t, .012), (0, 1.9, -6), 27); y.rims(.15, front=22); y.air(t, .5, .34); wisps(y, t, 34, ease(t / 1.), r=10); leaves(y, t); y.crack(5 * u, 3 + 9 * u); y.light(y.low, (0, .8, -7), GREEN, 260 * ease((t - 1.2) / .8)); post(bloom=.13, rays=.5, exp=1.35, black=1 - ease(t / .45))
@shot('1a.2', 2.0)
def f(t, y, a, b):
    graves(y, lambda i, p: 1.); u = t / 2.; z = mix(-13., -7.2, u); a.world(a.pose('walk', t * .8, True), (0, 0, z), 0); a.lay(); glow(a, .55); L_, R_ = horns(a); lens(V3(-1.3, .75, 4.2) + shake(t, .010), (0, mix(2.3, 2.6, u), z), 58, dof=4.2 - z, stop=2.2); y.rims(.5, front=12); y.air(t + 3, .5, .42); wisps(y, t + 2, 40, .9, (0, 0, z), 6.); leaves(y, t + 2, 70); y.light(y.low, (0, 1., z - 1.6), GREEN, 900); y.light(y.pt, (.8, 2.5, z + 1.2), (1., .55, .2), 60); post(bloom=.17, rays=.6, exp=1.35)
@shot('1a.3', 1.5)
def f(t, y, a, b):
    graves(y, lambda i, p: 1.); z = mix(-3.4, -.6, t / 1.5); hit = max(math.sin(t * 9.4), 0) ** 6; a.world(a.pose('walk', t * .8 + .3, True), (0, 0, z), .12); a.lay(); glow(a, .5); lens(V3(1.5, .34, 2.9) + shake(t * 3, .012 + .03 * hit), (-.1, 1.05, z + .3), 30); y.rims(.7, front=26); y.air(t + 6, .8, .30); y.crack(6 + 14 * hit, 3.2); y.light(y.low, (0, .25, z + 1.), GREEN, 30 + 60 * hit)
    g = R(5); n = 260; p = np.c_[g.normal(0, 1.2, n), 0 * g.random(n), z + g.uniform(-2.5, 1.0, n)]; k = ease_((z + .9 - p[:, 2]) / .5); y.b('mam', 'leaf').lay(p + np.c_[0 * k, .10 * k, 0 * k], (.03 + .13 * k) * g.uniform(.5, 1.3, n), axis=np.c_[g.normal(0, .5, n), np.full(n, .9), g.normal(0, .5, n)], col=(.03, .14, .06), hot=.28 * k, hcol=GREEN); wisps(y, t + 4, 40, 1., (0, 0, z), 4., 18); post(bloom=.16, rays=.4, exp=1.3)
@shot('1a.4', 1.4)
def f(t, y, a, b):
    graves(y, lambda i, p: 1.); u = ease(t / 1.4); a.world(a.pose('idle', .5 + t), (0, 0, 0), 0); a.spin('head', qrot(qax((1, 0, 0), .40 * (1 - ease((t - .15) / .7))))); a.lay(); h = a.bone('head'); e = ease((t - .5) / .3); glow(a, .35 + 1.2 * e); p = h + V3(mix(1.25, .85, u), mix(-.35, -.15, u), mix(2.7, 2.2, u)); lens(p + shake(t, .005), h + V3(-.05, .10, .2), 31, dof=2.3, stop=2.); y.rims(.9, front=30); y.air(t + 8, .8, .24); wisps(y, t, 30, 1., (0, 1.5, 0), 3.5); y.look(h, GREEN, 18 * e)
    y.line('chi', [np.c_[np.sin(np.linspace(0, 16, 90) + t) * .10 + np.linspace(.95, -.95, 90), h[1] + .75 + .22 * np.cos(np.linspace(0, 9, 90)), h[2] + .10 * np.cos(np.linspace(0, 16, 90) + t)]], .008, (1., .05, .04), 7. * ease((t - .3) / .4)); post(bloom=.16, rays=.3, exp=1.4)
@shot('1a.5', 3.2)
def f(t, y, a, b):
    graves(y, lambda i, p: 1.); s = max(t - .35, 0); on = t >= .35; k = math.exp(-2.4 * s) * on; u = ease(t / 3.2); a.world(play(a, 'howl', t, 1.25), (0, 0, 0), .0); a.lay(); glow(a, .7 + 1.2 * k); lens(V3(mix(-1.0, .5, u), mix(.45, .60, u), mix(5.8, 6.9, ease(t / 1.2))) + shake(t * 2.6, .035 * k + .006), (0, 2.35, 0), 25, roll=.02 * math.sin(t * 30) * k); y.rims(.9 + .6 * k, front=44); y.air(t + 10, 1., .24); y.crack(3.5 + 9 * k, 12); y.light(y.low, (0, .5, 1.4), GREEN, 25 + 120 * k); y.look((0, 3.4, .6), (1., .85, .6), 30)
    if on: y.ring(s, GREEN, 5); y.dust(s, (.03, .06, .045), k=.35); wisps(y, s, 90, 1.2, (0, 0, -1), 2. + 7 * (1 - math.exp(-2 * s)), 28, 6.); leaves(y, t, 110, 19, 5 * (1 - math.exp(-2.4 * s)), hot=.5)
    post(bloom=.15 + .08 * k, rays=.55, exp=1.3 + .3 * k, black=ease((t - 2.9) / .3))
@shot('1b.1', 1.3)
def f(t, y, a, b):
    graves(y, lambda i, p: 1.); u = ease(t / 1.3); a.world(a.pose('phase', .95 * u), (0, 0, 0), -.35); a.lay(); glow(a, .35 + .4 * abs(math.sin(t * 24))); lens(V3(mix(3.3, 2.6, u), mix(1.5, .8, u), mix(5.6, 4.6, u)) + shake(t * 2, .02), (0, mix(2.6, 1.2, u), 0), 28, roll=-.04); y.rims(.9, front=30); y.air(t + 20, .8, .28); y.crack(2.5, 5); leaves(y, t + 4, 80); y.chips(max(t - .55, 0), 'slab', 30, 3.5, (.05, .2), 3, (0, 1.6, -.4), col=(.16, .18, .16)); y.dust(max(t - .8, 0), (.03, .05, .04), 24, 4., .5 * (t > .8)); post(bloom=.13, rays=.4, exp=1.35 + .6 * math.exp(-t * 9), white=.5 * math.exp(-t * 14))
@shot('1b.2', 1.7)
def f(t, y, a, b):
    graves(y, lambda i, p: 1.); u = ease(t / 1.7); a.world(a.pose('phase', .95 + .35 * u), (0, 0, 0), 0); a.lay(); glow(a, .4 + u); lens(V3(mix(-3.8, -2.2, u), mix(.7, 2.0, u), mix(8.8, 7.0, u)) + shake(t, .012), (mix(-1., 0, u), 1.3, 0), 28); y.rims(.7, front=20); y.air(t + 23, 1., .30); y.crack(4 + 8 * u, 2 + 9 * u); L_, R_ = horns(a); P_, W = [], []
    for i, (p, *_) in enumerate(y.graves):      # out of every grave a thread of light, to one antler or the other
        w = (t - .10 - .02 * i) / .8
        if w <= 0: continue
        e = np.linspace(max(0, (w - 1) * 1.1), min(w, 1), 26)[:, None]; c = p + V3(0, .3, 0); q = (L_, R_)[int(p[0] < 0)]; m = (c + q) / 2 + V3(0, 1.6 + .4 * math.sin(i), 0); i < 30 and P_.append((1 - e) ** 2 * c + 2 * e * (1 - e) * m + e * e * q + .06 * np.sin(e * 25 + t * 9 + i)); i < 30 and W.append(2. + 2.5 * u)
    y.line('hon', P_, .012, GREEN, W); wisps(y, t, 70, 1., (0, 0, 0), 7 * (1 - .6 * u), 38); y.light(y.low, (0, .6, 1.2), GREEN, 90 * u); post(bloom=.17, rays=.4, exp=1.35)
@shot('1b.3', 1.0)
def f(t, y, a, b):
    graves(y, lambda i, p: 1.); u = t / 1.; a.world(a.pose('phase', 1.3 + .04 * math.sin(t * 40) * u), (0, 0, 0), .08); a.lay(); glow(a, 1. + 3 * u); h = a.bone('head'); L_, R_ = horns(a); lens(V3(mix(1.5, .6, u), h[1] + .5, h[2] + mix(4.3, 3.3, u)) + shake(t * 3, .01 + .04 * u * u), h + V3(0, .55, 0), 27, roll=.05 * u); y.rims(1. + u, GREEN, 30); y.air(t + 25, 1.); y.crack(6 + 9 * u * u, 11)
    g = R(6); n = 60; q = (L_ if 1 else 0) + 0; w = g.random(n); c = np.where((np.arange(n) % 2)[:, None] > 0, L_, R_) + g.normal(0, .36, (n, 3)) * [1.2, .5, .3] + (0, .25, 0); y.c('gac_lua', 'flame').lay(c, .06 + .26 * u * g.random(n), (.05, 1., .32), .7 * ease(t / .3), lens.at, tall=1.9); y.gather(t, GREEN, 130, 4., 4., 9 + 12 * u, mid=tuple(h + V3(0, .7, 0)), speed=1.3); y.light(y.pt, h + V3(0, .9, .9), GREEN, 30 + 160 * u ** 3); g2 = R(int(t * 24)); y.line('set', [q for c in (L_, R_) for q in bolts(c, c + g2.normal(size=3) * .9, 2, t, .3, int(g2.integers(99)))], .010, GREEN, 16 * u); post(bloom=.16 + .06 * u, rays=.35, exp=1.3 + .5 * u ** 3, white=ease((t - .84) / .15))
def ghostfire(y, A_, t, k=1.): g = R(16); n = 46; c = np.where((np.arange(n) % 2)[:, None] > 0, horns(A_)[0], horns(A_)[1]) + g.normal(0, .42, (n, 3)) * [1.2, .5, .3] + (0, .25, 0); y.c('gac_lua', 'flame').lay(c, .10 + .28 * g.random(n) * k, (.05, 1., .32), .55, lens.at, tall=1.9)
@shot('1b.4', 1.6)
def f(t, y, a, b):
    graves(y, lambda i, p: 1.); k = math.exp(-2.4 * t); u = ease(t / 1.6); b.world(b.pose('phase', 1.35 + min(t * .8, .95)), (0, 0, 0), 0); b.lay(); glow(b, .8 + 1.2 * k); ghostfire(y, b, t); lens(V3(mix(.6, 1.3, u), mix(1.2, .6, u), mix(5.8, 9.2, 1 - math.exp(-3 * t))) + shake(t * 3, .07 * k + .008), (0, mix(2.7, 3.0, u), 0), 25, roll=.05 * k * math.sin(t * 34)); y.rims(1.1 + k, GREEN, 40); y.air(t + 27, .5, .24, size=1.4); y.look((0, 2.6, .5), (1., .74, .46), 95); y.crack(14 * k + 4, 14); y.ring(t, GREEN, 7, 10); y.dust(t, (.02, .07, .035), 30, 7.5, .5); y.chips(t + .05, 'slab', 60, 11, (.15, .5), 52, (0, 1.6, 0), 5, (.16, .18, .16), .5, GREEN); y.spray(t, GREEN, 200, 12, 18, 53, (0, 1.8, 0), (-.2, 1.2), 2., drag=1.6); y.blaze(t, .9 + 6 * (1 - math.exp(-2.6 * t)), 56, (.05, 1., .32), 1.1); y.column(t, GREEN, 30, 1.4, 9, 5 * k); y.light(y.low, (0, .5, 1.3), GREEN, 30 + 110 * k); post(bloom=.15 + .06 * k, rays=.5, exp=1.15 + .2 * k, white=math.exp(-8 * t))
@shot('1b.5', 3.2)
def f(t, y, a, b):
    graves(y, lambda i, p: 1.); s = max(t - .5, 0); k = math.exp(-3 * s) * (t > .5); u = ease(t / 3.2); b.world(play(b, 'howl', t, 1.3), (0, 0, 0), 0); b.lay(); glow(b, .9 + .6 * k + .1 * math.sin(t * 9)); ghostfire(y, b, t); lens(V3(mix(1.2, -.4, u), mix(.42, .6, u), mix(8.6, 9.4, u)) + shake(t * 2.6, .04 * k + .008), (0, 2.95, 0), 25); y.rims(1.1 + .7 * k, GREEN, 44); y.air(t + 30, .5, .24, size=1.4); y.crack(4 + 5 * k, 14); y.blaze(t, 5.4, 50, (.05, 1., .32), 1.05, open_=.45); y.ring(s, GREEN, 5 * (t > .5)); wisps(y, t, 80, 1.1, (0, 0, -1), 6.5, 48, 6.); leaves(y, t, 60, hot=1.2); y.look((0, 2.8, .5), (1., .74, .46), 95)
    g = R(63); n = 26; an = np.arange(n) / n * 6.283 + t * .5; p = np.c_[np.sin(an) * 3.9, 3.0 + .9 * np.sin(an * 3 + t), np.cos(an) * 2.2 - 2.2]; y.b('bia_bay', 'block').lay(p, np.c_[np.full(n, .34), np.full(n, .55), np.full(n, .09)] * g.uniform(.7, 1.3, (n, 1)), turn=np.c_[.2 * np.sin(an + t), an, .3 * np.cos(an * 2 + t)], col=(.16, .18, .165), hot=.10, hcol=GREEN); y.light(y.low, (0, .5, 1.3), GREEN, 25 + 70 * k); post(bloom=.15, rays=.55, exp=1.2 + .3 * k, black=ease((t - 2.9) / .3))
