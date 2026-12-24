# The Crow Knight. 8a: the crows leave the stones, wind themselves into one, and what falls out of them is he. 8b: the names he has scraped away come back to him and burn.
# Read by ra_mat.py, which gives the yard (y), his two bodies (a, b), the lens and the shots.
WARM = {'8b.4', '8b.5'}
def way(fn, t): p = fn(t); return p, fn(t + .03) - p + 1e-5
def flock(n, seed): g = R(seed); return g.uniform(0, 2 * np.pi, n), g.random(n), g.random(n), g.uniform(0, 6.3, n), g.uniform(.85, 1.5, n)
def stream(t, n=430, seed=5, T=2.4, mid=(0, 8.5, -3.)):      # from every side to one point, turning as they come
    a, q, w, ph, z = flock(n, seed); mid = V3(*mid)
    def at(t): u = np.clip((t + .5 - .9 * w) / T, 0, 1.2); r = (12 + 24 * q) * (1 - u ** 1.5 * .93); an = a + 2.6 * u ** 1.4 + .4 * np.sin(ph); return np.c_[np.sin(an) * r, mix(1.5 + 9 * w, mid[1] + 3 * (q - .5), ease_(u)) + .35 * np.sin(t * 3 + ph), np.cos(an) * r * .9 + mid[2]]
    return way(at, t) + (z, t * 22 + ph)
def ease_(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def whirl(t, n=520, seed=6, r0=6.5, r1=1.3, T=1.8, top=13., turn=5.5):      # the pillar of crows, closing
    a, q, w, ph, z = flock(n, seed); r_ = lambda t: mix(r0, r1, ease_(t / T) ** 1.3) * (.45 + .75 * q)
    def at(t): r = r_(t); an = a + turn * t * (1 + .9 * ease_(t / T)) * (1.25 - .5 * q); hy = 1.2 + (top - 1.2) * w; k = 1 + .55 * (hy / top) ** 2; return np.c_[np.sin(an) * r * k, hy + .4 * np.sin(ph + t * 2), np.cos(an) * r * k - 1.5]
    p, d = way(at, t); return p, d, z, t * 24 + ph
def burst(t, n=300, seed=7, at=(0, 2.2, -.4), v=11., up=.35, front=1.):      # away from him, all at once
    a, q, w, ph, z = flock(n, seed); s = V3(*at); d = unit(np.c_[np.sin(a), up + .9 * (w - .3), np.cos(a) * front]); f = lambda t: s + d * ((v * (.5 + .8 * q)) * (t + .35 * t * t) + .5)[:, None] + np.c_[0 * a, .3 * np.sin(t * 4 + ph), 0 * a]; p, e = way(f, t); return p, e, z, t * 28 + ph
def blown(t, n, seed, at, v=5., fall=2.2, up=.7, size=1.):      # feathers thrown out, then sinking and turning
    g = R(seed); d = unit(np.c_[g.normal(size=n), g.uniform(-.1, 1., n) * up, g.normal(size=n)]); sp = v * g.uniform(.3, 1.1, n); k = (1 - np.exp(-2.2 * t)) / 2.2; p = np.asarray(at) + d * (sp * k)[:, None] + g.normal(size=(n, 3)) * .25; p[:, 1] = np.maximum(p[:, 1] - fall * .5 * np.maximum(t - .25, 0) ** 1.3 * g.uniform(.4, 1., n), .03); tw = g.normal(size=(n, 3)) * 1.4 + g.normal(size=(n, 3)) * t * 2.2; return p, tw, size * g.uniform(.22, .55, n)
def ringed(y, t, at, r, col, k): y.ring.lay([at], [r], col, [k], lens.at, flat=(0, 1, 0))
def dust(y, t, n=34, seed=9, col=(.10, .12, .17), v=6., at=(0, .3, 0), k=.6, grow_=1.):
    g = R(seed); a = np.arange(n) / n * 2 * np.pi + g.uniform(-.1, .1, n); r = v * (1 - np.exp(-2.4 * t)) * g.uniform(.55, 1.1, n); y.puff.lay(np.c_[np.sin(a) * r, .25 + .6 * g.random(n) + t * .5, np.cos(a) * r] + V3(*at), (.5 + 1.3 * t * grow_) * g.uniform(.7, 1.3, n), np.array(col), k * math.exp(-1.0 * t), lens.at, seed=g.random(n))
def letters(y):      # the names on the backs of the stones: (middle, two axes, strokes)
    if 'ten' not in YARD:
        g = R(77); L = []
        for i, (at, Q, w, h) in enumerate(y.stones):
            for row in (.70, .50):
                n = 5; [L.append((at + Q @ V3((k - (n - 1) / 2) * w * .34, h * row - .07, -.098), Q @ V3(-1, 0, 0), Q @ V3(0, 1, 0), rune(g), i, g.uniform(.12, .16))) for k in range(n)]
        YARD['ten'] = L
    return YARD['ten']
def write(L, place, r, col, power):      # place(j) -> (middle, size, light) or None
    P_, W = [], []
    for j, (c, ax, ay, st, i, z) in enumerate(L):
        q = place(j)
        if q is None or q[2] <= .01: continue
        for s in st: P_.append([q[0] + (ax * s[0][0] + ay * s[0][1]) * z * q[1], q[0] + (ax * s[1][0] + ay * s[1][1]) * z * q[1]]); W.append(q[2])
    if P_: strokes(P_, r, col, W)
HEART = V3(0, 1.7, .1)
def coil(j, t, n=1.):      # a letter's way round him, closing
    g = (j * .618034) % 1; h = (j * .381966) % 1; return V3(math.sin(g * 6.283 + t * 5.5) * n, .25 + 3.4 * h, math.cos(g * 6.283 + t * 5.5) * n)

# ================================================= 8a: he comes
@shot('8a.1', 2.4)
def f(t, y, a, b):      # an empty churchyard, a moon; the crows leave the stones, others come from everywhere
    u = ease(t / 2.4); lens(V3(mix(-2.3, -1.5, u), mix(.55, .95, u), mix(8.6, 6.4, u)) + shake(t, .012), (mix(-.2, 0, u), mix(2.0, 3.4, u), -8), 25); y.rims(.15, front=30); y.air(t, .35)
    p, d, z, bt, fo = perched(y, t, .55); q = stream(t - .7, T=2.2); y.crow.lay(np.r_[p, q[0]], np.r_[d, q[1]], np.r_[np.full(len(p), z), q[2]], np.r_[bt, q[3]], np.r_[fo, 0 * q[2]])
    g = R(31); n = 16; s = np.c_[g.uniform(-3.4, 1.6, n), g.uniform(1.2, 3.6, n), g.uniform(1.5, 6.6, n)]; s[0] = (-1.35, 1.75, 6.2); y.down.lay(s + np.c_[.25 * np.sin(t * 1.7 + g.uniform(0, 6, n)), np.full(n, -.42 * t), 0 * s[:, 0]], g.normal(size=(n, 3)) * 1.2 + np.array([.5, 1.3, .8]) * t, g.uniform(.2, .34, n)); post(bloom=.13, rays=.35, black=1 - ease(t / .45), exp=1.25)
@shot('8a.2', 1.8)
def f(t, y, a, b):      # inside the pillar, looking up
    u = ease(t / 1.8); lens(V3(mix(1.9, .9, u), .45, mix(6.8, 5.6, u)) + shake(t, .02 + .05 * u), (0, mix(4.2, 6.4, u), -2.2), 20, roll=mix(-.05, .12, u)); y.rims(.3, front=40); y.air(t + 3, .8); q = whirl(t); y.crow.lay(q[0], q[1], q[2], q[3], bank=.7)
    g = R(33); n = 70; an = g.uniform(0, 6.3, n) + t * 3.4; r = mix(5.5, 1.6, u) * g.uniform(.5, 1.3, n); hy = g.uniform(.5, 11, n); y.puff.lay(np.c_[np.sin(an) * r, hy, np.cos(an) * r - 1.5], g.uniform(.8, 1.9, n), np.array([.020, .028, .050]), .55 * min(t * 2 + .2, 1), lens.at, seed=g.random(n)); y.down.lay(np.c_[np.sin(an[:40] * 1.2) * r[:40] * 1.2, hy[:40] * .7, np.cos(an[:40] * 1.2) * r[:40] * 1.2 - 1.], g.normal(size=(40, 3)) * (1 + 2 * t), g.uniform(.25, .5, 40))
    if t > .6: k = (t - .6) / 1.2; g2 = R(int(t * 24)); e = [V3(0, g2.uniform(3, 11), -1.5) for _ in range(3)]; tube([q for c in e for q in bolts(c, c + V3(g2.uniform(-3, 3), g2.uniform(-3, 3), g2.uniform(-1, 1)), 1, t, .3, int(g2.integers(99)))], .012, AMB, 26. * k * float(g2.random() < .75)); y.pt.location = P(0, 6.5, -1.5); y.pt.data.color = tuple(AMB); y.pt.data.energy = 1400 * k * g2.uniform(.3, 1)
    post(bloom=.14, rays=.4, exp=1.25, black=ease((t - 1.68) / .12) * .85)
@shot('8a.3', 1.6)
def f(t, y, a, b):      # he falls
    hit = .38; h = 13 * (1 - min(t / hit, 1) ** 1.6); s = max(t - hit, 0); k = math.exp(-3.2 * s) * (t >= hit); lens(V3(1.5, .55, mix(7.6, 7.0, ease(t / 1.6))) + shake(t * 3, .10 * k), (0, mix(3.4, 1.75, ease(t / hit)), 0), 26, roll=.05 * k * math.sin(t * 40)); y.air(t + 6, 1.); y.rims(.9, front=120)
    a.world(a.pose('phase', mix(1.18, 1.34, ease(s / .9))), (0, h - .10 * k, 0), .12); a.lay(); glow(a, .12)
    c = whirl(min(t, .5) * .5 + 1.5, 260, 8, 3., .9, 1.5, 12.); v = c[0] + V3(0, h * .55, 0); w = burst(s + .10, 130, 9, (0, .9, 0), 19., .10) if s else None
    if s: y.crow.lay(w[0], w[1], w[2], w[3], hot=0.)
    else: y.crow.lay(v, np.tile([[0., -1, .15]], (len(v), 1)) + unit(c[1]) * .5, c[2], c[3], .55)
    if s:
        ringed(y, s, (0, .16, 0), .6 + 9. * (1 - math.exp(-3. * s)), AMB, 4. * math.exp(-3.6 * s)); dust(y, s, v=8.5, k=.75); y.crack(9 * math.exp(-1.5 * s) + 1.5, 9. * (1 - math.exp(-3.5 * s))); p, tw, z = blown(s, 110, 10, (0, 1.0, 0), 15., 2., .8); y.down.lay(p, tw, z)
        g = R(11); n = 150; d = unit(np.c_[g.normal(size=n), g.uniform(.3, 1.4, n), g.normal(size=n)]); vv = g.uniform(3, 11, n)[:, None]; p = d * vv * s; p[:, 1] = np.maximum(p[:, 1] - 4.9 * s * s, .02); y.dot.lay(p, g.uniform(.012, .035, n), AMB, 40 * math.exp(-2.2 * s) * g.random(n), lens.at, vel=(d * vv - np.array([0, 9.8 * s, 0])) * .035); y.low.data.energy = 380 * math.exp(-4 * s) + 30
    post(bloom=.13, rays=.3, exp=1.2 + .8 * k, white=.55 * math.exp(-16 * s) * (t >= hit), black=(1 - ease(t / .08)) * .8)
@shot('8a.4', 1.8)
def f(t, y, a, b):      # the beak comes up, the eyes light
    u = ease(t / 1.8); q = a.pose('idle', 1 + t * .8); a.world(q, (0, 0, 0), .0); n_ = .62 * (1 - ease((t - .25) / .9)); a.spin('neck', qrot(qax((1, 0, 0), n_))); a.spin('head', qrot(qax((1, 0, 0), n_ * .4))); a.wind(t, (1, 0, .3), .05); a.lay(); hd = a.bone('head', (0, .16, .15)); e = ease((t - .72) / .22) * (1 + 1.2 * math.exp(-max(t - .9, 0) * 6)); glow(a, .02 + .75 * e)
    p = hd + V3(mix(.95, .62, u), mix(-.18, -.06, u), mix(2.05, 1.60, u)) + shake(t, .005); lens(p, hd + V3(-.05, -.06, 0), 42, dof=np.linalg.norm(hd - p) - .15, stop=1.6); y.rims(1.1, front=85); y.air(t + 8, .8); y.pt.location = P(hd + V3(0, .02, .55)); y.pt.data.color = tuple(AMB); y.pt.data.energy = 9 * e
    g = R(14); n = 9; y.puff.lay(hd + np.c_[g.normal(0, .05, n), -.12 - .05 * g.random(n) + .1 * t, .35 + .28 * g.random(n) * (1 + t)], .10 + .22 * np.clip(t - .9, 0, 1) * g.uniform(.6, 1.2, n), np.array([.10, .12, .17]), .22 * ease((t - .9) / .3), lens.at); s, tw, z = blown(t * .5 + .5, 26, 15, hd + V3(0, .3, .2), 2.2, .9, .8); y.down.lay(s, tw, z * .55); post(bloom=.16, rays=.25, exp=1.35)
@shot('8a.5', 3.6)
def f(t, y, a, b):      # wings, all of him, and his name
    s = max(t - .42, 0); u = ease(t / 3.6); on = t >= .42; k = math.exp(-2.6 * s) * on; m = a.pose('howl', min(t * .92, 1.35) if t < 1.47 else 1.35 + .22 * math.sin((t - 1.47) * 1.4)); a.world(m, (0, 0, 0), 0.); a.wind(t, (0, .1, 1), .10, 1.2); a.lay(); glow(a, .7 + 1.2 * k)
    lens(V3(mix(-.55, .55, u), mix(.50, .62, u), mix(6.9, 8.3, ease(t / 1.2)) + .3 * u) + shake(t * 2.6, .035 * k + .006), (0, 2.12, 0), 25, roll=.02 * math.sin(t * 30) * k); y.rims(1. + .5 * k, front=150); y.air(t + 10, 1.); y.low.data.energy = 40 + 220 * k; y.pt.location = P(.5, 2.9, 2.1); y.pt.data.color = tuple(AMB); y.pt.data.energy = 45 + 60 * k; y.crack(2.2 + 6 * k, 9)
    c = burst(s, 210, 17, (0, 2.2, -2.2), 12., .5, .25) if on else None; o = whirl(1.0 + t * .35, 150, 18, 17., 13., 6., 11., .8); o = (o[0] + V3(0, 1.5, -14), o[1], o[2], o[3]); y.crow.lay(np.r_[c[0], o[0]] if on else o[0], np.r_[c[1], o[1]] if on else o[1], np.r_[c[2], o[2]] if on else o[2], np.r_[c[3], o[3]] if on else o[3])
    if on: ringed(y, s, (0, .16, 0), .8 + 8.5 * (1 - math.exp(-2.4 * s)), AMB, 3.5 * math.exp(-2.8 * s)); dust(y, s, 30, 19, v=7., k=.22); p, tw, z = blown(s, 130, 20, (0, 2.0, -.6), 13., 1.5, .8); y.down.lay(p, tw, z)
    post(bloom=.14 + .1 * k, rays=.55, exp=1.3 + .35 * k, black=ease((t - 3.3) / .3))

# ================================================= 8b: from play 1 to play 2
@shot('8b.1', 1.5)
def f(t, y, a, b):      # his first life is spent
    u = ease(t / 1.5); a.world(a.pose('phase', .95 * ease(t / 1.35)), (0, 0, 0), -.10); a.wind(t, (1, 0, .4), .06); a.lay(); fl = .25 + .75 * max(math.sin(t * 31) * math.sin(t * 13), 0); glow(a, fl); hd = a.bone('head'); lens(V3(mix(3.1, 2.6, u), mix(1.15, .75, u), mix(5.9, 5.2, u)) + shake(t * 2, .02), (.1, mix(2.0, 1.55, u), 0), 27, roll=-.03); y.rims(.9, front=110); y.air(t + 20, 1.); y.crack(1.6, 5.)
    p, tw, z = blown(t + .25, 90, 41, (0, 2.1, 0), 4.2, 2.4, .7); y.down.lay(p, tw, z); g = R(42); n = 26; q = g.random(n); y.puff.lay(np.c_[g.normal(0, .55, n), 1. + 1.8 * q + t * .9, g.normal(0, .3, n)], .3 + .7 * q + .3 * t, np.array([.014, .016, .026]), .5, lens.at, seed=q); c = whirl(.2 + t * .3, 130, 43, 12., 10., 5., 9., 1.6); y.crow.lay(*c); post(bloom=.13, rays=.3, exp=1.3 + .6 * math.exp(-t * 9), white=.5 * math.exp(-t * 14), red=.7 * math.exp(-t * 6))
@shot('8b.2', 1.8)
def f(t, y, a, b):      # the scraped stones: the names light up and leave
    u = ease(t / 1.8); L = letters(y); a.world(a.pose('phase', 1.0 + .3 * u), (0, 0, 0), 0.); a.lay(); eye = V3(mix(-5.15, -4.5, u), mix(.95, 1.3, u), mix(10.9, 10.0, u)); lens(eye + shake(t, .012), (mix(-3.6, -1.7, u), mix(1.0, 1.5, u), mix(2.7, 0, u)), 30); y.rims(.7, front=60); y.air(t + 23, 1.); y.crack(1.6 + 2 * u, 6 + 4 * u)
    def place(j):
        c = L[j][0]; d = np.linalg.norm(c - eye); wake = .10 + .055 * max(d - 1.5, 0) + .012 * (j % 10); go = wake + .42 + .02 * (j * 7 % 13); q = ease((t - wake) / .18); w = (t - go) / .85
        if w <= 0: return c, 1., 4.5 * q * (1 + 2 * math.exp(-max(t - wake, 0) * 9))
        if w >= 1: return None
        e = w * w * (2.2 - 1.2 * w); g = (j * .618) % 1; m = c * .55 + V3(math.sin(g * 40) * 1.1, 2.4 + 1.6 * g, math.cos(g * 40) * .8); return (1 - e) ** 2 * c + 2 * e * (1 - e) * m + e * e * coil(j, t, .75), 1.25 - .35 * e, 7.
    write(L, place, .0075, AMB, None); e = ease((t - .7) / 1.); y.low.data.energy = 260 * e; glow(a, .3 + .8 * e); y.pt.location = P(eye + V3(.2, .5, -.9)); y.pt.data.energy = 14 * ease((t - .1) / .3) * (1 - .6 * u); g = R(45); n = 90; q = (g.random(n) + t * .7) % 1; an = g.uniform(0, 6.3, n) + q * 3; r = 7.5 * (1 - q) + .5; y.dot.lay(np.c_[np.sin(an) * r, .4 + 2.6 * q * g.random(n) + .5 * np.sin(an * 2) ** 2, np.cos(an) * r], g.uniform(.008, .02, n), AMB, 12 * e * np.sin(q * 3.14), lens.at); post(bloom=.17, rays=.3, exp=1.3)
@shot('8b.3', 1.3)
def f(t, y, a, b):      # wrapped in his wings, he takes them all
    u = t / 1.3; e = ease(u); L = letters(y)[::4]; a.world(a.pose('phase', 1.30 + .03 * math.sin(t * 40) * u), (0, 0, 0), .15 * u); a.lay(); glow(a, .7 + 2 * e); an = mix(.35, -.35, e); r = mix(6.6, 5.0, e); lens(V3(math.sin(an) * r, mix(1.0, 1.3, e), math.cos(an) * r) + shake(t * 3, .01 + .05 * u * u), (0, 1.55, 0), 30, roll=.05 * u); y.rims(1. + e, mix(ICE, FIRE, e), front=70); y.air(t + 25, 1.); y.crack(3 + 12 * u ** 2, 10.)
    write(L, lambda j: (coil(j * 4, t * (1 + u) + 1.8, mix(1.9, .55, e) * (1 + .3 * ((j * 37) % 10) / 10)), 1.1, 5. + 9 * u * u), .010, AMB, None); y.pt.location = P(0, 1.6, .75); y.pt.data.energy = 25 + 120 * u ** 3; y.low.data.energy = 90 + 420 * u ** 3
    g = R(47); n = 160; q = (g.random(n) + t * 1.4) % 1; aa = g.uniform(0, 6.3, n) + q * 4; rr = 4.8 * (1 - q) ** 1.3 + .35; p = np.c_[np.sin(aa) * rr, .1 + 3.4 * g.random(n), np.cos(aa) * rr]; y.dot.lay(p, g.uniform(.010, .026, n), AMB, 14 * np.sin(q * 3.14) * (.4 + u), lens.at, vel=unit(HEART - p) * .16)
    if u > .3: g2 = R(int(t * 24) + 5); tube([q for _ in range(6) for q in bolts(HEART + g2.normal(0, .3, 3), HEART + unit(g2.normal(size=3)) * g2.uniform(1.4, 2.6), 1, t, .3, int(g2.integers(999)))], .011, AMB, 22. * u)
    y.ray.lay(np.tile(HEART, (12, 1)) + unit(g.normal(size=(12, 3))) * 1.2, .05 + .10 * u, AMB, 7 * max(u - .45, 0) * 2, lens.at, vel=unit(R(48).normal(size=(12, 3))) * 2.4) if u > .45 else None; post(bloom=.15 + .07 * u, rays=.3, exp=1.25 + .5 * u ** 3, white=ease((t - 1.12) / .18), tone=(1., 1 - .15 * u, 1 - .34 * u))
@shot('8b.4', 1.8)
def f(t, y, a, b):      # what opens is another
    k = math.exp(-2.4 * t); u = ease(t / 1.8); b.world(b.pose('phase', 1.32 + min(t * .92, .95)), (0, 0, 0), .0); b.wind(t, (0, .3, 1), .12, 1.5); b.lay(); glow(b, .8 + .9 * k); lens(V3(mix(-.5, -1.1, u), mix(1.2, .62, u), mix(4.4, 7.9, 1 - math.exp(-3 * t))) + shake(t * 3, .07 * k + .008), (0, mix(1.8, 2.1, u), 0), 25, roll=.05 * k * math.sin(t * 34)); y.rims(1.1 + k, mix(FIRE, AMB, .4), front=130); y.air(t + 27, 1., (.16, .045, .018), .22, 1.6); y.crack(8 * k + 2.4, 13)
    g = R(51); n = 64; an = np.arange(n) / n * 6.283 * 3; r = (.9 + 6.2 * (1 - np.exp(-2.6 * t))) * g.uniform(.85, 1.15, n); keep_ = np.cos(an) < .35; y.fire2 = y.fire2 if hasattr(y, 'fire2') else Fire('vong_lua'); y.fire2.lay(np.c_[np.sin(an) * r, .35 + 0 * r, np.cos(an) * r], g.uniform(.5, 1.2, n) * (1.3 * math.exp(-1.0 * t)), np.array([1., .20, .03]), 1.2 * keep_, lens.at, tall=1.7); ringed(y, t, (0, .2, 0), .8 + 10 * (1 - math.exp(-2.8 * t)), AMB, 6 * math.exp(-3 * t)); dust(y, t, 30, 52, (.10, .035, .016), 7.5, k=.55)
    p, tw, z = blown(t + .06, 170, 53, (0, 1.9, -.4), 16., 1.3, .85); y.down.lay(p, tw, z, np.clip(R(54).random(170) * 2.2 - .5, 0, 1) * math.exp(-.5 * t)); c = burst(t + .05, 170, 55, (0, 2.1, -1.6), 13., .45, .35); y.crow.lay(*c, hot=np.clip(R(56).random(170) * 2 - .6, 0, 1) * 1.6); L = letters(y)[::3]; write(L, lambda j: (HEART + unit(R(600 + j).normal(size=3) * (1, .7, 1)) * (.5 + (4 + 5 * ((j * 31) % 10) / 10) * (1 - math.exp(-1.8 * t))), 1.6, 9 * math.exp(-1.5 * t)), .011, AMB, None)
    n = 260; d = unit(np.c_[g.normal(size=n), g.uniform(-.2, 1.2, n), g.normal(size=n)]); vv = g.uniform(3, 13, n)[:, None]; p = HEART + d * vv * (1 - math.exp(-1.6 * t)) / 1.6; p[:, 1] = np.maximum(p[:, 1] - 1.6 * t * t, .03); y.dot.lay(p, g.uniform(.012, .035, n), AMB, 15 * math.exp(-1.3 * t) * g.random(n), lens.at, vel=d * vv * .03 * math.exp(-1.6 * t)); y.low.data.energy = 70 + 200 * k; y.pt.location = P(0, 2.2, 1.6); y.pt.data.energy = 50 * k; post(bloom=.14 + .06 * k, rays=.45, exp=1.05 + .15 * k, white=math.exp(-8 * t), tone=(1., .95, .88))
@shot('8b.5', 3.4)
def f(t, y, a, b):      # the names burn in his feathers
    u = ease(t / 3.4); k = math.exp(-3 * max(t - .5, 0)) * (t > .5); b.world(b.pose('howl', min(t * 1.05 + .12, 1.35) if t < 1.17 else 1.35 + .22 * math.sin((t - 1.17) * 1.4)), (0, 0, 0), 0.); b.wind(t, (0, .2, 1), .13, 1.5); b.lay(); glow(b, .8 + .7 * k + .1 * math.sin(t * 9)); lens(V3(mix(.9, -.4, u), mix(.42, .60, u), mix(7.2, 8.7, u)) + shake(t * 2.6, .04 * k + .008), (0, 2.12, 0), 25); y.rims(1.2 + .8 * k, mix(FIRE, AMB, .4), front=140); y.air(t + 30, 1., (.16, .045, .018), .22, 1.8); y.crack(2.6 + 4 * k + .5 * math.sin(t * 6), 13)
    q = whirl(1.0 + t * .5, 200, 61, 4.4, 4.4, 6., 5.5, 1.5); a_, r_, w_, ph, z = flock(210, 62); an = a_ + t * (.55 + .3 * r_); rr = 3.0 + 2.2 * r_; p = np.c_[np.sin(an) * rr * 1.25, 3.2 + np.cos(an) * rr, -5.5 - 2 * w_]; d = np.c_[np.cos(an) * 1.25, -np.sin(an), 0 * an]; keep = p[:, 1] > .9; y.crow.lay(p[keep], d[keep], z[keep] * .9, (t * 20 + ph)[keep], hot=np.clip(w_ * 2 - .9, 0, 1)[keep] * 1.6)
    g = R(63); n = 54; an = np.arange(n) / n * 6.283; r = 5.2 + g.uniform(-.8, .8, n); keep = np.cos(an) < .45; y.fire2 = y.fire2 if hasattr(y, 'fire2') else Fire('vong_lua'); y.fire2.lay(np.c_[np.sin(an) * r, .4 + 0 * r, np.cos(an) * r - .8][keep], (g.uniform(.5, 1.25, n) * (1 + .5 * k))[keep], np.array([1., .17, .022]), 1.2, lens.at, tall=1.7)
    n = 80; q = (g.random(n) + t * .16) % 1; s = np.c_[g.uniform(-5.5, 5.5, n), 6.5 * q, g.uniform(-3, 4.2, n)]; y.down.lay(s, g.normal(size=(n, 3)) * 1.5 + g.normal(size=(n, 3)) * t, g.uniform(.16, .36, n), np.clip(g.random(n) * 2 - .5, 0, 1)); L = letters(y)[::5]; write(L, lambda j: (lambda q, an: (V3(math.sin(an) * (1.9 + 1.6 * q), .3 + 5.2 * q, math.cos(an) * (1.9 + 1.6 * q) - .6), 1.3, 6 * math.sin(3.14 * q) * smooth(.35, -.15, math.cos(an))))((((j * .618) % 1) + t * .22) % 1, j * 2.4 + t * 1.2), .010, AMB, None); y.low.data.energy = 70 + 180 * k; y.pt.location = P(.5, 2.9, 2.1); y.pt.data.color = tuple(AMB); y.pt.data.energy = 40 + 50 * k; post(bloom=.14, rays=.45, exp=1.15 + .3 * k, tone=(1., .95, .88), black=ease((t - 3.1) / .3))
