"""Heads: a skull with jaw, cheeks, lids, lips and ears, eyes that turn and blink, hair, beards and brows laid lock by lock.
Built around the head joint at 0; the crown is near y .235 for a grown man. The caller moves and scales it."""
from clay import *

FACE = dict(jaw=1., chin=1., cheek=1., nose=1., nosew=1., nosel=1., bridge=0., lip=1., mouthw=1., brow=1., eye=1., eyey=0., slant=0., age=0., fat=0., thin=0., ear=1., open=1., smile=0., long=1., fem=0., young=0.)
EY = A(.0325, .1085, .0715); ER = .0158


def sculpt(o):
    """The bare head as clay."""
    q = {**FACE, **o}; F = q['fem']; Yg = q['young']; ag = q['age']; fat = q['fat']; th = q['thin']; c = Clay((-.125, -.115, -.135), (.125, .255, .15), .0024); L = q['long']
    c.ball((0, .150, -.016), (.0765, .0865, .0955), 0); c.ball((0, .118, .018), (.0665, .080, .0735), .03)                       # skull, front of the skull
    c.ball((0, .166, .040), (.056, .046, .045), .03)                                                                          # forehead
    jw = .0495 * q['jaw'] * (1 - .10 * F) + .006 * fat; jy = .040 - .006 * (L - 1)
    c.cone((jw, jy, .004), (.0145 * q['chin'], .005 - .012 * (L - 1), .066), .020, .0155, .03, sym=True); c.cone((jw, jy, .004), (jw + .006, .092, -.008), .020, .022, .03, sym=True)
    c.ball((0, .046, .042), (.045, .042, .042), .035); c.ball((0, .000 - .012 * (L - 1), .0725 + .003 * q['chin'] - .003 * F), (.0165 * q['chin'], .0145, .0135), .018)                  # muzzle, chin
    c.ball((.041, .078, .056), (.0225 * q['cheek'] + .004 * Yg, .0195 + .004 * fat + .003 * Yg, .0195), .028, sym=True)                       # cheek bones
    if fat > 0: c.ball((.042, .045, .044), (.023 * fat, .026 * fat, .022 * fat), .03, sym=True); c.ball((0, -.006, .035), (.040 * fat, .022 * fat, .036 * fat), .03)
    if th + ag > .3: a = .5 * th + .6 * ag; c.ball((.054, .046, .054), (.013, .026, .013 * a + .004), .025, '-', sym=True); c.ball((.069, .135, .048), (.008, .022, .018), .02, '-', sym=True)
    b = q['brow'] * (1 - .55 * F - .3 * Yg); c.cone((.012, .1265, .0905), (.050, .1295, .071), .0080 * b, .0066 * b, .018, sym=True)            # brows
    e = EY + A(0, q['eyey'], 0); c.ball(e + A(-.001, .0015, .0215), (.0235, .0150, .0165), .014, '-', sym=True)                        # sockets
    c.ball(e + A(-.0175, -.006, .0155), (.007, .009, .008), .010, '-', sym=True)
    # nose
    n, nw, nl = q['nose'], q['nosew'], q['nosel']; tip = A(0, .071 - .006 * (nl - 1) * 2 + .003 * F + .003 * Yg - .004 * ag, .0935 + .0135 * n); br = A(0, .1175, .0835 + .0025 * n)
    c.cone(br, tip * .45 + br * .55 + A(0, 0, .002 + .005 * q['bridge']), .0072 * nw, .0076 * nw, .012); c.cone(tip * .45 + br * .55 + A(0, 0, .002 + .005 * q['bridge']), tip, .0076 * nw, .0088 * nw, .010); c.ball(tip, (.0098 * nw, .0085, .0088), .006)
    c.ball((.0108 * nw, tip[1] - .0035, tip[2] - .0105), (.0066 * nw, .0068, .0090), .006, sym=True); c.ball((.0062 * nw, tip[1] - .0098, tip[2] - .0060), (.0030, .0036, .0044), .003, '-', sym=True)
    # mouth
    mz = .0850 - .001 * F; my = .0375 - .006 * (L - 1); mw = .0252 * q['mouthw']; sm = q['smile'] + .35; lp = q['lip'] * (1 - .45 * ag); c.ball((0, my, mz - .014), (.030, .021, .016), .018)
    up = [(-mw, my + .0040 * sm - .0005, mz - .0080), (-mw * .5, my + .0030, mz - .0020), (-.0035, my + .0050, mz + .0010), (0, my + .0042, mz + .0012), (.0035, my + .0050, mz + .0010), (mw * .5, my + .0030, mz - .0020), (mw, my + .0040 * sm - .0005, mz - .0080)]
    lo = [(-mw * .85, my - .0010 + .0034 * sm, mz - .0085), (-mw * .45, my - .0050, mz - .0015), (0, my - .0060, mz + .0002), (mw * .45, my - .0050, mz - .0015), (mw * .85, my - .0010 + .0034 * sm, mz - .0085)]
    c.path(curve(up, 12), spread([.0016, .0038 * lp, .0040 * lp, .0036 * lp, .0040 * lp, .0038 * lp, .0016], 12), .005); c.path(curve(lo, 10), spread([.0018, .0046 * lp, .0052 * lp, .0046 * lp, .0018], 10), .005)
    slit = curve([(-mw * 1.04, my + .0046 * sm, mz - .0068), (-mw * .5, my - .0006, mz + .0010), (0, my - .0004, mz + .0045), (mw * .5, my - .0006, mz + .0010), (mw * 1.04, my + .0046 * sm, mz - .0068)], 14); c.path(slit, spread([.0010, .0013, .0014, .0013, .0010], 14), .0025, '-')
    c.ball((0, my - .0140, mz + .0015), (.013, .0042, .005), .008, '-'); c.cone((0, my + .0125, mz + .0045), (0, my + .0220, mz + .0060), .0020, .0016, .006, '-')
    # age: folds beside the nose, lines on the forehead, bags, sunken lids
    if ag > .05:
        c.path(curve([(.0155, .068, .0935), (.0265, .052, .0840), (.0310, .033, .0725)], 9), spread([.0012, .0026 * ag + .0008, .0012], 9), .005, '-', sym=True)
        for i, y in enumerate((.158, .168, .179)): c.path(curve([(-.034, y - .002, .0720 - i * .003), (-.012, y + .0015, .0862 - i * .004), (.012, y, .0862 - i * .004), (.034, y - .002, .0720 - i * .003)], 9), spread([.0006, .0013 * ag, .0013 * ag, .0006], 9), .004, '-')
        c.path(curve([e + A(-.014, -.0125, .013), e + A(0, -.0165, .0145), e + A(.014, -.0115, .008)], 8), spread([.001, .0030 * ag, .001], 8), .006, sym=True); c.path(curve([e + A(-.013, -.017, .0135), e + A(.001, -.0215, .0140), e + A(.016, -.0155, .006)], 8), spread([.0006, .0014 * ag, .0006], 8), .004, '-', sym=True)
        for d in ((.022, .003), (.0215, -.003), (.0205, -.008)): c.cone(e + A(d[0], d[1], .000), e + A(d[0] + .010, d[1] * 2.2, -.010), .0009 * ag, .0005, .003, '-', sym=True)
        c.cone((.005, .1230, .0955), (.0055, .1370, .0945), .0011 * ag, .0008, .004, '-', sym=True); c.cone((.012, -.012, .040), (.020, -.055, .010), .0075 * ag, .0055 * ag, .012, sym=True)
    # ears
    s = q['ear']; T = rot((0, 1, 0), .42) @ rot((1, 0, 0), -.16); m = A(.0745 + .004 * fat, .100, -.010)
    c.ball(m, (.0055, .0265 * s, .0160 * s), .006, turn=T, sym=True); c.ball(m + A(.006, .003, .0025), (.0045, .0185 * s, .0095 * s), .004, '-', turn=T, sym=True); c.ball(m + A(.003, -.004, .003), (.0036, .009 * s, .0040 * s), .003, turn=T, sym=True); c.ball(m + A(-.001, -.022 * s, .006), (.0050, .0072, .0062), .006, sym=True)
    # neck
    nk = .052 * (1 - .16 * F - .12 * Yg) + .008 * fat; c.cone((0, .045, -.022), (0, -.115, -.026), nk, nk * 1.10, .028)
    if F < .5 and Yg < .5: c.ball((0, -.034, .024), (.008, .010, .008), .014)
    # the ball of the eye pushes the lids out; the slit between them
    c.ball(e, ER * q['eye'] + .0024, .007, sym=True); return c, q, e


def eyecut(c, q, e):
    """Opens the lids: an almond window in front of each eye."""
    w, h = .0150 * q['eye'], .0056 * q['eye'] * q['open'] * (1 + .10 * q['fem'] + .12 * q['young']); sl = .06 + q['slant']

    def fn(x, y, z):
        X = np.abs(x) - e[0]; Y = y - e[1] - X * sl; t = np.clip(X / w, -1, 1); top = h * 1.0 * (1 - np.abs(t) ** 2.3) * (1 - .10 * t); bot = -h * .74 * (1 - np.abs(t) ** 2.0) * (1 + .20 * t); return np.maximum(np.maximum(Y - top, bot - Y), np.maximum((np.abs(X) - w), (e[2] + ER * .30) - z)) * .8
    c.put(fn, (-.06, e[1] - .02, e[2]), (.06, e[1] + .02, e[2] + .06), .0012, '-')


def paint(v, col, o, q, e, skin):
    """Colour of the skin: warm nose, cheeks and ears, lips, shadow round the eyes, spots of age, stubble."""
    g = lambda c, r: np.exp(-(((v - A(*c)) / A(*np.broadcast_to(r, (3,)))) ** 2).sum(1))[:, None]; ab = v.copy(); ab[:, 0] = np.abs(ab[:, 0]); h = lambda c, r: np.exp(-(((ab - A(*c)) / A(*np.broadcast_to(r, (3,)))) ** 2).sum(1))[:, None]
    red = hexc(o.get('blush', 'c4574a')); c = np.tile(skin, (len(v), 1)); mz = .0850; my = .0375 - .006 * (q['long'] - 1); mix = lambda a, b, t: a * (1 - t) + b * t; f = o.get('ruddy', 1.)
    c = mix(c, c * [1.05, 1.02, .93], g((0, .175, .06), (.07, .04, .06)) * .8); c = mix(c, red, h((.043, .068, .07), (.021, .017, .03)) * .26 * f); c = mix(c, red, g((0, .070, .108), (.014, .014, .02)) * .28 * f); c = mix(c, red, h((.082, .100, -.008), (.014, .03, .03)) * .26); c = mix(c, red, g((0, .000, .08), (.018, .012, .02)) * .13)
    c = mix(c, c * [.74, .60, .60], h(e + A(0, .004, .012), (.021, .0105, .02)) * (.55 - .25 * q['fem'])); c = mix(c, c * [.80, .66, .68], h(e + A(-.002, -.0135, .014), (.018, .006, .02)) * (.30 + .45 * q['age']) * (1 - .7 * q['fem']))
    lip = hexc(o.get('lips', 'a8584c')); mw = .0252 * q['mouthw']; lm = np.exp(-((v[:, 0] / mw / .92) ** 4 + ((v[:, 1] - my + .0005) / .0082) ** 4))[:, None] * smooth(mz - .013, mz - .006, v[:, 2])[:, None]; c = mix(c, lip, lm * o.get('lipc', .78)); c = mix(c, c * .45, np.exp(-((v[:, 0] / mw / 1.02) ** 6 + ((v[:, 1] - my + .0003) / .0015) ** 2))[:, None] * smooth(mz - .014, mz - .008, v[:, 2])[:, None] * .8)
    if o.get('stubble'): n = noise(v, 700)[:, None]; b = smooth(.070, .035, v[:, 1] + .35 * np.maximum(0, .03 - ab[:, 0]))[:, None] * smooth(-.02, .012, v[:, 2])[:, None] * smooth(-.05, -.02, v[:, 1])[:, None] * (1 - lm); c = mix(c, c * [.62, .60, .62], b * o['stubble'] * (.55 + .45 * n))
    if q['age'] > .4: n = fbm(v, 42)[:, None]; c = mix(c, c * [.84, .70, .60], smooth(.60, .70, n) * .55 * q['age'])
    if o.get('freckles'): n = noise(v, 330)[:, None]; c = mix(c, c * [.72, .50, .40], smooth(.70, .80, n) * h((.035, .078, .08), (.03, .016, .04)) * o['freckles'])
    if o.get('dirt'): n = fbm(v, 26)[:, None]; c = mix(c, hexc('3a2d25'), smooth(.52, .70, n) * o['dirt'])
    return c * (.93 + .14 * fbm(v, 34)[:, None])


def brows(c, e, q, col, o, seed=3):
    g = np.random.default_rng(seed); n = 34; t = np.sort(g.random(n)); th = o.get('browthick', 1.); y = e[1] + .0185 + .0045 * np.sin(t * 2.6) + o.get('browup', 0) + .001 * q['age']; X = e[0] - .021 + t * .044 * o.get('browlong', 1); r = np.stack([X, y + g.uniform(-.0022, .0022, n) * th - .004 * t + (t - .5) * o.get('browtilt', 0.), np.full(n, .13)], 1); r = c.hit(r, A(0, 0, -1), .0004); d = np.stack([.5 + t, .55 - t * 1.0, -.25 * t], 1); nn = c.slope(r); k = locks(r + nn * .0005, d + nn * .22, .0105 * (1 + .25 * o.get('browbush', 0)), .00125 * th, .55, 4, 4, (1, -.35, -.6), .25, seed=seed, col=col, norm=nn, stuff=HAIR, keep=lambda p, t: p); return join([k, k.copy().flip()])


def lashes(e, q):
    w, h = .0153 * q['eye'], .0056 * q['eye'] * q['open'] * (1 + .10 * q['fem'] + .12 * q['young']); out = []; sl = .06 + q['slant']; R = ER * q['eye'] + .0024
    for up in (1, 0):
        x = np.linspace(-w * .98, w * 1.03, 13); t = np.clip(x / w, -1, 1); y = (h * 1.0 * (1 - np.abs(t) ** 2.3) * (1 - .1 * t) if up else -h * .74 * (1 - np.abs(t) ** 2) * (1 + .2 * t)) + x * sl; z = np.sqrt(np.maximum(R * R - x * x - y * y, 1e-6)); P = np.stack([x, y, z], 1) * 1.012 + e
        r = (.00115 if up else .00055) * (1 + .5 * q['fem']) * q.get('lash', 1.) * np.sin(np.pi * np.linspace(.08, .97, 13)) ** .4; k = tube(P, np.stack([r, r * .8], 1), 5, ref=(0, 0, 1), col=(.10, .07, .06) if up else (.34, .20, .17), stuff=HAIR); out.append((k, up))
    return out


def eyeball(e, q, iris, blind=False):
    """uv holds the place on the eye, measured from its axis; the shader draws iris, pupil and shine."""
    r = ER * q['eye']; n = 12; a = np.arange(21) / 20 * 2 * np.pi; ph = np.linspace(0, 1.75, n); s = np.sin(ph); v = np.stack([s[:, None] * np.cos(a), s[:, None] * np.sin(a), np.broadcast_to(np.cos(ph)[:, None], (n, 21))], -1); bul = 1 + .03 * np.exp(-(ph / .42) ** 4)[:, None, None]; i, j = np.meshgrid(np.arange(n - 1), np.arange(20), indexing='ij'); k = (i * 21 + j).ravel(); f = np.concatenate([np.stack([k, k + 1, k + 21], 1), np.stack([k + 1, k + 22, k + 21], 1)])
    uv = np.stack([ph[:, None] * np.cos(a), ph[:, None] * np.sin(a)], -1).reshape(-1, 2); return wind(Part((v * bul * r).reshape(-1, 3) + e, f, v.reshape(-1, 3), uv=uv, stuff=EYE, col=hexc(iris), glow=0))


def head(sk, M, o, at, k=1., skin='d9a27c', detail=9000):
    """Puts a whole head on the model. at: head joint. Returns the clay in its own space for hair and hats."""
    skin = hexc(skin); c, q, e = sculpt(o); bald = c.like(); eyecut(c, q, e); p = c.part(detail, stuff=SKIN); inside = ((p.v[:, 2] < e[2] + .004) & (np.abs(np.abs(p.v[:, 0]) - e[0]) < .016) & (np.abs(p.v[:, 1] - e[1]) < .010) & (p.v[:, 2] > e[2] - .02)); p.col = paint(p.v, p.col, o, q, e, skin); p.col[inside] *= .25
    out = dict(clay=bald, q=q, e=e, k=k, at=A(*at)); S = lambda r: r.map(None, at, k)
    # jaw and upper lids move with their own bones
    W = np.zeros((len(p.v), len(sk.names))); v = p.v; ax = np.abs(v[:, 0]); my = .0375 - .006 * (q['long'] - 1); up = (v[:, 1] - my + .0002); jaw = smooth(.0016, -.0016, up) * smooth(.030, .070, v[:, 2]) * smooth(-.045, -.02, v[:, 1]) * 1.; jaw = np.maximum(jaw, smooth(.03, -.005, v[:, 1]) * smooth(.02, .06, v[:, 2]) * smooth(-.045, -.015, v[:, 1])); jaw *= smooth(.052, .030, ax); nk = smooth(-.010, -.085, v[:, 1] - .25 * v[:, 2]); hd = 1 - nk; jaw = np.minimum(jaw, hd); W[:, sk.i('neck')] = nk; W[:, sk.i('jaw')] = jaw
    for S1, sg in (('L', 1), ('R', -1)):
        d = v - e * A(sg, 1, 1); R = np.linalg.norm(d, axis=1); far, top_ = (.0200, (.0190, .0035)) if q.get('softlid') else (.0062, (.0165, .0085)); lid = smooth(ER * q['eye'] + far, ER * q['eye'] + (.0060 if q.get('softlid') else .0030), R) * smooth(-.0006, .0016, d[:, 1] - sg * d[:, 0] * .06) * smooth(*top_, d[:, 1]) * (d[:, 2] > .001); W[:, sk.i('lid' + S1)] = lid * hd; hd = hd * (1 - lid)
    W[:, sk.i('head')] = np.maximum(hd - jaw, 0); W /= W.sum(1, keepdims=True); M.add(S(p), w=W)
    for sg, B in ((1, 'L'), (-1, 'R')):
        y = eyeball(e, q, o.get('iris', '5a3d26')); 
        if sg < 0: y.v[:, 0] -= 2 * e[0]
        if o.get('blind'): y.glow[:] = -1
        M.add(S(y), 'eye' + B)
        for l, u in lashes(e, q): l = l if sg > 0 else wind(l.flip()); M.add(S(l), 'lid' + B if u else 'head')
    if o.get('brows', True): M.add(S(brows(bald, e, q, hexc(o.get('browcol', o.get('haircol', '4a2f1e'))), o)), 'head')
    return out



def mouth(sk, M, h, at, k):
    """Teeth and a tongue behind the closed lips, so that their bones have something to carry when a mouth opens."""
    q = h['q']; y = .0375 - .006 * (q['long'] - 1); w = .0205 * q['mouthw']
    def arc(y0, y1, z): t = np.linspace(-1.15, 1.15, 13); P = np.stack([w * np.sin(t), 0 * t + (y0 + y1) / 2, z - w * .95 * (1 - np.cos(t))], 1); return tube(P, np.tile([abs(y1 - y0) / 2, .0018], (13, 1)), 6, ref=np.tile(A(0, 0, 1), (13, 1)) * 1., shape=None, stuff=BONE, col=hexc('d9cdb6'))
    for n, a, b, z in (('teeth_T', y + .0005, y + .0085, .0690), ('teeth_B', y - .0005, y - .0075, .0670)): p = arc(a, b, z).map(None, at, k); p.mouth = n; M.add(p, 'head' if n == 'teeth_T' else 'jaw', soft=0)
    t = np.linspace(0, 1, 7)[:, None]; p = tube(A(0, y - .004, .056) * (1 - t) + A(0, y - .007, .022) * t, np.array([(.004, .002), (.010, .0035), (.012, .004), (.012, .0045), (.012, .005), (.011, .005), (.008, .004)]), 8, ref=np.tile(A(1, 0, 0), (7, 1)) * 1., stuff=SKIN, col=hexc('a5524c')).map(None, at, k); p.mouth = 'tongue'; M.add(p, 'jaw', soft=0)


# ---- hair
def cap(h, line, lift=.004, tris=2500, col=(1, 1, 1), res=None):
    """A thin shell of hair on the skull; line(p) > 0 where hair grows."""
    c = h['clay'].like(); c.d -= lift; x, y, z = np.meshgrid(*c.ax, indexing='ij'); m = line(np.stack([x, y, z], -1).astype(float)); c.d = np.maximum(c.d, np.float32(-m)); p = c.part(tris, col=col, stuff=HAIR); d = p.v - A(0, .22, -.04); p.uv = np.stack([np.linalg.norm(d, axis=1), np.arctan2(d[:, 0], d[:, 2]) * .09 + 3], 1); return p


def scalp(h, n, line, seed=0, crown=(0, .235, -.045)):
    """n points spread over the hairy part of the head, each with the way the hair lies there (away from the crown)."""
    g = np.random.default_rng(seed); i = np.arange(n * 5) + .5; ph = np.arccos(1 - 2 * i / (n * 5)); th = np.pi * (1 + 5 ** .5) * i; d = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1); o = A(0, .13, -.01); p = h['clay'].hit(o + d * .17, -d, .001); ok = line(p) > .002; p = p[ok]; w = 1 + 3 * np.exp(-line(p) / .010) * (p[:, 2] > .01); p = p[g.choice(len(p), min(n, len(p)), False, w / w.sum())]; nn = h['clay'].slope(p); f = p - A(*crown); f = unit(f - nn * (f * nn).sum(1, keepdims=True)); return p, nn, f


def fringe(high=.168, side=.105, back=.02, temple=.03):
    """Where hair grows: above the forehead line, before the ears, down to the nape."""
    def line(p):
        x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; front = y - (high - .9 * np.maximum(x - temple, 0) * (z > .02)); mid = y - side; rear = y - back; t = smooth(.045, .015, z); u = smooth(-.005, -.035, z); return front * (1 - t) + (mid * (1 - u) + rear * u) * t
    return line


def outside(h, lift=.004, hug=0., until=.6, hat=None):
    """Keeps a lock from sinking into the head; hug holds it close to the skull at first; hat (height, tilt): a brim it stays under."""
    c = h['clay']

    def keep(p, t):
        if hug and t < until: d = c.at(p[None])[0]; p = p - c.slope(p[None])[0] * max(d - lift * 1.6, 0) * hug * (1 - t / until)
        if hat is not None: p[1] = min(p[1], hat[0] + hat[1] * p[2])
        for _ in range(2):
            d = c.at(p[None])[0]
            if d < lift: p = p + c.slope(p[None])[0] * (lift - d)
        return p
    return keep


def hairdo(H_, line, col, tip, layers, seed=0, crown=(.012, .234, -.050), sweep=0., wild=.10, curl=.06, under=.6, shell=.0065, keep=.0065, flow=None, size=None, bend=(0, -1, -.05), segs=7, sides=5, back=None, vary=.18, bind='head', hat=None, hug=0., until=.6):
    """A whole head of hair. layers: (how many, long, wide, lift, droop) from the skin outwards. The hair lies away from the crown;
    sweep throws the front to one side, flow(p, n, dir) may turn it further, size(p) makes it longer or shorter in places."""
    h = H_.h; c = hexc(col); line_ = line if hat is None else (lambda q: np.minimum(line(q), hat[0] + hat[1] * q[..., 2] - q[..., 1])); H_.onhead(cap(h, line_, shell, 2600, c * under)); kp = outside(h, keep, hug, until, hat); g = np.random.default_rng(seed)
    for i, (n, L, W, li, dr) in enumerate(layers):
        p, nn, f = scalp(h, n, line_, seed + i, crown); fr = smooth(.015, .075, p[:, 2])[:, None] * smooth(.12, .17, p[:, 1])[:, None]; cl = np.stack([noise(p + 5 * k, 34) for k in range(3)], 1) * 2 - 1; cl -= cl.mean(0); d = f + nn * li + cl * wild * 2.4 + g.normal(size=p.shape) * wild * .45 + A(sweep, 0, 0) * fr
        if flow is not None: d = flow(p, nn, d)
        ln = L * g.uniform(.78, 1.15, len(p)) * (1 if size is None else size(p)); H_.onhead(locks(p + nn * (shell * .8), d, ln, W * g.uniform(.8, 1.2, len(p)), .36, segs, sides, bend, dr, curl, seed + 20 + i, col=c * (.86 + .10 * i), tipcol=hexc(tip) * (.86 + .10 * i), norm=nn, vary=vary, stuff=HAIR, keep=kp))
