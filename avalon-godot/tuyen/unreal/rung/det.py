"""Pictures made for Crowspire alone, drawn here from nothing: a woven carpet, an embroidered velvet, a carved oak panel, the backs of old books. det.py DIR [size 1 or .25] -> DIR/avalon_*/{Diffuse,nor_dx,arm}.jpg (arm: shade, roughness, metal)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, zoom
TO = sys.argv[1] if len(sys.argv) > 1 else 'Tai/chat'; K = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; R = np.random.RandomState(7)
G = lambda a, s: gaussian_filter(a, s, mode='wrap')
def noise(h, w, s, sx=None): n = G(R.normal(size=(h, w)).astype('f4'), (s * K, (sx or s) * K)); return n / (n.std() + 1e-9)
def clouds(h, w, s, n=4): return sum(noise(h, w, s / 2 ** i) * .5 ** i for i in range(n)) / 1.6
class Draw:      # shapes in 0..1 of the width, drawn twice as fine -> a soft mask
    def __init__(s, h, w): s.h, s.w = h, w; s.im = Image.new('L', (w * 2, h * 2)); s.d = ImageDraw.Draw(s.im); s.k = w * 2
    def poly(s, p, v=255): s.d.polygon([(float(x) * s.k, float(y) * s.k) for x, y in p], fill=v)
    def line(s, p, t, v=255): p = [(float(x) * s.k, float(y) * s.k) for x, y in p]; s.d.line(p, fill=v, width=max(1, int(t * s.k)), joint='curve'); [s.d.ellipse((x - t * s.k / 2, y - t * s.k / 2, x + t * s.k / 2, y + t * s.k / 2), fill=v) for x, y in (p[0], p[-1])]
    def disc(s, x, y, r, v=255, t=0): b = [(x - r) * s.k, (y - r) * s.k, (x + r) * s.k, (y + r) * s.k]; s.d.ellipse(b, outline=v, width=int(t * s.k)) if t else s.d.ellipse(b, fill=v)
    def out(s): return np.asarray(s.im.resize((s.w, s.h), Image.LANCZOS), 'f4') / 255
def leaf(p, a, l, w, bend=0., n=12):      # a pointed leaf or a feather from p along the angle a
    t = np.linspace(0, 1, n); d = np.array([np.cos(a), np.sin(a)]); o = np.array([-d[1], d[0]]); m = np.asarray(p) + d * (t * l)[:, None] + o * (bend * l * t ** 2)[:, None]; k = w * np.sin(np.pi * t ** .8) ** .8; return np.vstack([m + o * k[:, None], (m - o * k[:, None])[::-1]])
def crow(d, x, y, k, v=255, cut=0):      # as on a coat of arms: wings spread, head to one side; k: half its span
    P = lambda *q: [(x + a * k, y + b * k) for a, b in q]
    for s in (-1, 1):
        arm = np.array([(s * .12, -.18), (s * .38, -.46), (s * .72, -.60), (s * .97, -.52)])
        for i in range(11): t = i / 10; j = min(int(t * 3), 2); f = t * 3 - j; p = arm[j] * (1 - f) + arm[j + 1] * f; a = np.pi / 2 - s * (.02 + .62 * t ** 1.3); q = leaf((x + p[0] * k, y + p[1] * k), a, k * (.62 + .30 * np.sin(t * 2.6)), k * .05, -s * .08); d.poly(q, v); cut is not None and d.line([(x + p[0] * k, y + (p[1] + .1) * k), q[11]], .008 * k, cut)
        for i in range(8): t = i / 7; j = min(int(t * 3), 2); f = t * 3 - j; p = arm[j] * (1 - f) + arm[j + 1] * f; d.poly(leaf((x + p[0] * k, y + (p[1] - .03) * k), np.pi / 2 - s * .4 * t, k * .30, k * .05), v)
        d.line([(x + a * k, y + b * k) for a, b in arm], .085 * k, v); [d.line(P((s * .07, .40), (s * .13, .60)), .035 * k, v)] and [d.line(P((s * .13, .60), (s * .13 + e, .70)), .022 * k, v) for e in (-.07, 0, .07)]
    d.poly(P((-.13, -.34), (.13, -.34), (.20, -.05), (.14, .30), (0, .46), (-.14, .30), (-.20, -.05)), v); [d.poly(leaf((x, y + .36 * k), np.pi / 2 + e, .46 * k, .045 * k), v) for e in (-.34, -.17, 0, .17, .34)]
    d.disc(x + .02 * k, y - .46 * k, .135 * k, v); d.poly(P((.10, -.55), (.40, -.44), (.10, -.37)), v); d.poly(P((-.12, -.42), (-.10, -.2), (.14, -.2), (.13, -.42)), v); cut is not None and d.disc(x + .06 * k, y - .49 * k, .025 * k, cut)
def crown(d, x, y, k, v=255): d.poly([(x - k, y), (x - k * 1.1, y - k * .8), (x - k * .55, y - k * .4), (x, y - k * 1.05), (x + k * .55, y - k * .4), (x + k * 1.1, y - k * .8), (x + k, y)], v); d.line([(x - k, y + k * .16), (x + k, y + k * .16)], k * .16, v); [d.disc(x + e * k * 1.1, y - h * k, .11 * k, v) for e, h in ((-1, .86), (0, 1.12), (1, .86))]
def vine(d, x0, y0, L, amp, wave, t, v=255, down=True):      # a running stem with leaves and berries
    n = int(L / wave * 24); s = np.linspace(0, L, n); o = amp * np.sin(s / wave * 2 * np.pi); at = lambda a, b: (x0 + b, y0 + a) if down else (x0 + a, y0 + b); d.line([at(a, b) for a, b in zip(s, o)], t, v)
    for i in range(int(round(L / wave * 2))): c = (i + .5) * wave / 2; e = 1 if i % 2 == 0 else -1; p = at(c, amp * e); [d.poly(leaf(p, (np.pi / 2 if down else 0) + q, amp * 1.25, amp * .27, .25 * np.sign(q)), v) for q in (e * (-1 if down else 1) * -2.3 * -1, e * (-1 if down else 1) * 2.75, e * (1 if down else -1) * -.75)]; d.disc(*at(c, -amp * e * .35), amp * .2, v)
def normal(h, k): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5      # DirectX: green looks down the picture
def save(name, c, h, k, rough, metal, shade=None):
    d = os.path.join(TO, 'avalon_' + name); os.makedirs(d, exist_ok=True); o = np.ones_like(h) if shade is None else shade; w = lambda a, f, q: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(os.path.join(d, f), quality=q, subsampling=0); w(c, 'Diffuse.jpg', 93); w(normal(h, k), 'nor_dx.jpg', 95); w(np.stack([o, rough, metal], -1), 'arm.jpg', 93); print(name, h.shape)
M3 = lambda a: a[..., None]
C = lambda *q: np.array(q, 'f4')
def carpet():      # 2.1 m x 4.2 m, wool knots of 4 mm; it runs on lengthwise
    w, h = int(2048 * K), int(4096 * K); D = lambda: Draw(h, w); a = D(); e = .035
    for x in (0., 1.): [a.line([(abs(x - q), -.1), (abs(x - q), 2.1)], t) for q, t in ((.022, .010), (.140, .010), (.155, .004), (.010, .004))]
    for x in (.081, .919): vine(a, x, 0, 2., .032, .25, .007)
    gold = a.out(); b = D(); [b.poly([(x0, -.1), (x1, -.1), (x1, 2.1), (x0, 2.1)]) for x0, x1 in ((.027, .135), (.865, .973))]; band = b.out(); dm = D()      # the damask of the field: an ogee net with a flower in each eye
    for i in range(-1, 5):
        for j in range(-1, 18):
            x, y = .5 + (i - 1.5 + .5 * (j % 2)) * .2333, j * .125
            if not .16 < x < .84: continue
            [dm.line([(x + s * .1166 * np.sin(np.pi * t), y + .125 * (2 * t - 1)) for t in np.linspace(0, 1, 16)], .006) for s in (-1, 1)]; [dm.poly(leaf((x, y + .035), -np.pi / 2 + q, .085 * (1 - .25 * abs(q)), .013, q * .3)) for q in (-1.1, -.55, 0, .55, 1.1)]; dm.poly(leaf((x, y + .03), np.pi / 2, .05, .010)); dm.disc(x, y + .032, .009)
    net = dm.out(); r = D(); ring, ink = D(), D()
    for y in (.5, 1.5): r.disc(.5, y, .27); ring.disc(.5, y, .268, t=.012); ring.disc(.5, y, .236, t=.005); [ring.disc(.5 + .252 * np.cos(q), y + .252 * np.sin(q), .0065) for q in np.arange(32) * np.pi / 16]; crow(ink, .5, y + .035, .172); crown(ring, .5, y - .165, .028)
    for y in (0., 1., 2.): [ring.poly(leaf((.5, y), q, .115 if i % 2 == 0 else .075, .017)) for i, q in enumerate(np.arange(8) * np.pi / 4)]; ring.disc(.5, y, .02)
    r, ring, ink = r.out(), ring.out(), ink.out(); step = max(1, int(round(4 * K))); kn = lambda m: np.repeat(np.repeat(m[step // 2::step, step // 2::step], step, 0), step, 1)[:h, :w] * .7 + m * .3; gold, band, net, r, ring, ink = map(kn, (gold, band, net, r, ring, ink)); fig = np.maximum(gold, ring)
    c = np.ones((h, w, 3), 'f4') * C(.40, .055, .050); c += M3(net * (1 - r)) * C(.20, .035, .02); c = c * (1 - M3(band)) + C(.055, .050, .075) * M3(band); c = c * (1 - M3(r)) + C(.24, .026, .030) * M3(r); c = c * (1 - M3(fig)) + C(.68, .47, .18) * M3(fig); c = c * (1 - M3(ink)) + C(.045, .042, .05) * M3(ink)
    p = R.normal(size=(h // step + 1, w // step + 1)).astype('f4'); knot = np.repeat(np.repeat(p, step, 0), step, 1)[:h, :w]; c *= 1 + M3(knot) * .075; row = np.repeat(R.normal(size=h // (step * 8) + 1), step * 8)[:h]; c *= 1 + (G(row, 6 * K)[:, None, None]) * .10      # every knot and every dye of wool a little different
    x = np.linspace(0, 1, w, endpoint=False)[None]; walk = np.exp(-((x - .5) / .17) ** 2) * (.55 + .45 * np.clip(clouds(h, w, 90), -1, 1)); lum = c.mean(-1, keepdims=True); c = c * (1 - M3(walk) * .28) + (lum * .6 + C(.21, .17, .13) * .55) * M3(walk) * .28; bare = np.clip((clouds(h, w, 22) + walk * 1.5 - 2.6) * 1.6, 0, 1); thread = .5 + .5 * np.sign(np.sin(np.arange(h) * np.pi / (2 * K))[:, None]); c = c * (1 - M3(bare)) + C(.30, .20, .13) * M3(bare * (.75 + .25 * thread)); stain = np.clip(clouds(h, w, 60) - 1.05, 0, 1); c *= 1 - M3(stain) * .45; c *= 1 + M3(clouds(h, w, 160)) * .07
    u, v = (np.arange(w) % step) / step * 2 - 1, (np.arange(h) % step) / step * 2 - 1; tuft = (1 - .5 * np.abs(u)[None] ** 2) * (1 - .5 * np.abs(v)[:, None] ** 2); H = (tuft * (.55 + .12 * knot) + noise(h, w, 1.2) * .16 + np.maximum(fig, ink) * .5 - bare * .7); save('carpet', c * (.80 + .20 * M3(tuft)), H, 1.1, np.clip(.94 - fig * .10 + noise(h, w, 2) * .02, 0, 1), np.zeros((h, w)), np.clip(.72 + .28 * tuft, 0, 1))
def velvet():      # a hanging of 1.24 m x 3.1 m: a crow sewn in black silk and gold thread on dark red velvet
    w, h = int(1024 * K), int(2560 * K); D = lambda: Draw(h, w); L = 2.5; g, k, g2 = D(), D(), D()
    for q, t in ((.045, .014), (.135, .008)): g.line([(q, .04 + q), (q, L)], t); g.line([(1 - q, .04 + q), (1 - q, L)], t); g.line([(q, .04 + q), (1 - q, .04 + q)], t)
    for x in (.09, .91): vine(g, x, .20, 2.4, .026, .22, .008)
    vine(g, .16, .13, .72, .020, .16, .007, down=False); crow(g2, .5, .90, .285, 255, 255); crow(k, .5, .90, .270, 255, 0); crown(g, .5, .44, .075)
    for i in range(24):
        for j in range(4): x, y = .26 + .16 * j + .08 * (i % 2), 1.42 + i * .085
        for j in range(4 - i % 2):
            x, y = .26 + .16 * j + .08 * (i % 2), 1.46 + i * .092
            if y < 2.48: g.poly(leaf((x, y), np.pi / 2, .042, .008)); g.line([(x, y - .01), (x, y + .048)], .0022)
    g, k, g2 = g.out(), k.out(), g2.out(); au = np.maximum(g, np.clip(g2 - k, 0, 1)); y, x = np.mgrid[0:h, 0:w].astype('f4') / K; st = .5 + .5 * np.sin((x * .8 + y * .62) * 1.35 + clouds(h, w, 40) * 1.5); st2 = .5 + .5 * np.sin((y - np.abs(x - 512) * .35) * 1.25)
    nap = clouds(h, w, 34) * .6 + noise(h, w, 3, 1.2) * .25; c = C(.30, .030, .034) * M3(1 + nap * .24); fold = np.clip(clouds(h, w, 120) - .5, 0, 1); c = c * (1 - M3(fold) * .25) + C(.30, .12, .09) * M3(fold) * .25; c = c * (1 - M3(k)) + C(.050, .050, .060) * M3(k * (.6 + .7 * st2)); tar = np.clip(.75 + clouds(h, w, 30) * .22, .3, 1.1); c = c * (1 - M3(au)) + C(.80, .56, .22) * M3(au * (.5 + .55 * st) * tar); c *= 1 - M3(np.clip((y / (2560) - .82) * 3, 0, .5) * np.clip(.6 + clouds(h, w, 50) * .5, 0, 1))
    e = np.maximum(au, k); H = G(e, 2.2 * K) * 3. + au * st * .55 + k * st2 * .45 + (1 - e) * noise(h, w, 1.1) * .22; under = np.clip(G(e, 5 * K) - e, 0, 1); save('velvet', c * (1 - .55 * M3(under)), H, 1.2, np.clip(.86 - au * .42 - k * .38, 0, 1), np.clip(au * .75, 0, 1), 1 - .5 * under)
def carved():      # a panel of tracery cut into oak, .5 m x 1 m: two lancets, a rose with a crow's feather wheel, a frame
    w, h = int(1024 * K), int(2048 * K); y, x = np.mgrid[0:h, 0:w].astype('f4') / (1024 * K); f = Draw(h, w); f.poly([(.08, .08), (.92, .08), (.92, 1.92), (.08, 1.92)]); q = Draw(h, w)
    def arch(d, c, hw, y0, y1, v): t = np.linspace(0, np.arccos(.7 / 1.7), 14); R0 = hw * 1.7; l = [(c - hw + R0 - R0 * np.cos(a), y0 - R0 * np.sin(a)) for a in t]; d.poly([(c - hw, y1)] + l + [(2 * c - a, b) for a, b in l[::-1]] + [(c + hw, y1)], v)
    arch(q, .5, .36, .78, 1.84, 255); o = q.out(); q = Draw(h, w); [arch(q, .5 + s * .178, .15, 1.13, 1.78, 255) for s in (-1, 1)]; q.disc(.5, .70, .175); i = q.out(); q = Draw(h, w); [q.poly(leaf((.5 + .03 * np.cos(a), .70 + .03 * np.sin(a)), a, .135, .030, .25)) for a in np.arange(8) * np.pi / 4]; q.disc(.5, .70, .034)
    for s in (-1, 1):
        for yy in np.arange(1.24, 1.76, .13): [q.poly(leaf((.5 + s * .178, yy + .05), -np.pi / 2 + e, .10, .018, e * .4)) for e in (-.8, 0, .8)]
        q.poly(leaf((.5 + s * .28, .42), -np.pi / 2 + s * .2, .2, .04, s * .3)); q.poly(leaf((.5 + s * .22, .34), -np.pi / 2 + s * 1.1, .2, .035, s * .3))
    lf = q.out(); s = 9 * K; soft = lambda m, a: np.clip(G(m, a * K), 0, 1); H = -soft(f.out(), 5) * 2.0 - soft(o, 6) * 2.4 - soft(i, 6) * 2.4 + soft(lf, 6) * 3.2; H *= s; cav = np.clip((G(H, 14 * K) - H) / s * .55, 0, 1); grain = noise(h, w, 40, 1.4) * .5 + noise(h, w, 14, .8) * .3; H = H + grain * .5; ed = np.clip((H - G(H, 7 * K)) / s, 0, 1)
    c = C(.34, .20, .105) * M3((1 + grain * .13 + clouds(h, w, 120) * .10) * (1 - .72 * cav)) + C(.20, .13, .07) * M3(np.clip(ed * 1.4, 0, 1)); save('carved', c, H, .55, np.clip(.42 + cav * .42 + grain * .05, 0, 1), np.zeros((h, w)), 1 - .7 * cav)
def spines(n=16):      # the backs of old books side by side: raised bands, gilt lines, a small gilt mark, cracks. Their leather's colour comes from the body
    w, h = int(2048 * K), int(1024 * K); cw = w // n; D = Draw(h, w); B = np.zeros((h, w), 'f4'); y, x = np.mgrid[0:h, 0:w].astype('f4'); u = (x % cw) / cw * 2 - 1; v = y / h
    for i in range(n):
        x0, x1 = i / n, (i + 1) / n; m = R.randint(3, 6); z = np.sort(np.linspace(.12, .88, m)); c = (x0 + x1) / 2; g = R.rand() < .8; col = (x // cw) == i
        for q in z: B += col * np.exp(-((v - q) / .011) ** 2); g and [D.line([(x0 + .003, (q + e) * .5), (x1 - .003, (q + e) * .5)], .0014) for e in (-.02, .02)]
        if g:
            for a, b in zip(z[:-1], z[1:]):
                p = (a + b) / 4; t = R.randint(4)
                if t == 0: [D.poly(leaf((c, p), e, .014, .003)) for e in np.arange(6) * np.pi / 3]
                elif t == 1: crow(D, c, p, .019, 255, None)
                elif t == 2: [D.line([(c - l, p + e), (c + l, p + e)], .002) for l, e in ((.014, -.012), (.018, -.004), (.011, .004), (.015, .012))]
                else: D.disc(c, p, .012, t=.0015); D.poly(leaf((c, p + .008), -np.pi / 2, .016, .003))
    g = D.out() * np.clip(.85 + clouds(h, w, 12) * .4, 0, 1); cr = noise(h, w, 9, 1.6); crack = np.clip(np.abs(cr) * -9 + 1, 0, 1) * np.clip(clouds(h, w, 40) + .3, 0, 1); pore = noise(h, w, 1.6); wear = np.clip(np.abs(u) * 3 - 2.35 + clouds(h, w, 20) * .4, 0, 1) + np.clip((np.abs(v - .5) - .47) * 30, 0, 1) * .6; wear = np.clip(wear, 0, 1); c = np.ones((h, w, 3), 'f4') * .50 * M3(1 + clouds(h, w, 30) * .13 + pore * .05 - crack * .4); c = c * (1 - M3(wear) * .6) + C(.66, .52, .38) * M3(wear) * .6; c = c * (1 - M3(g)) + C(.86, .62, .25) * M3(g)
    H = 60 * K * (np.sqrt(np.clip(1 - u ** 2 * .92, 0, 1)) * .55) + G(np.clip(B, 0, 1), 2 * K) * 9 * K + pore * .35 - crack * 2.2 * K; save('spines', c, H, .35, np.clip(.52 + wear * .25 + pore * .04 - g * .18, 0, 1), np.clip(g * .85, 0, 1), np.clip(1 - np.abs(u) ** 6 * .6, 0, 1))
def window():      # one light of a stained window, 1 : 3: a crow in a wheel, a hooded king, a rose, on blue quarries, red and gold along the sides
    w, h = int(1024 * K), int(3072 * K); k = w * 2; im = Image.new('RGB', (k, h * 2), (20, 30, 90)); d = ImageDraw.Draw(im); Le = Image.new('L', im.size); e = ImageDraw.Draw(Le); X = lambda p: [(float(a) * k, float(b) * k) for a, b in p]
    B, R_, Go, Gr, Wh, Pu, Sk, Ink = (30, 62, 190), (190, 14, 20), (240, 170, 40), (24, 130, 62), (236, 226, 196), (110, 34, 130), (226, 170, 120), (14, 12, 16)
    def seg(p, c, t=.009, j=.28): v = 1 + R.uniform(-j, j); q = [int(min(255, max(0, u * v * (1 + R.uniform(-.1, .1))))) for u in c]; d.polygon(X(p), fill=tuple(q)); e.polygon(X(p), fill=0); p = X(list(p) + [p[0], p[1]]); e.line(p, fill=255, width=int(t * k), joint='curve')
    pol = lambda c, r, a: (c[0] + r * np.cos(a), c[1] + r * np.sin(a)); arc = lambda c, r, a, b, n=7: [pol(c, r, q) for q in np.linspace(a, b, n)]; g = .1125
    for i in range(-1, 9):
        for j in range(-1, 28): x, y = .1 + i * g + (j % 2) * g / 2, j * g; seg([(x, y - g), (x + g / 2, y), (x, y + g), (x - g / 2, y)], B if R.rand() < .8 else ((20, 100, 170) if R.rand() < .6 else (70, 40, 160)), .007, .38)
    def wheel(c, r, a1, a2, inner, n=16): [seg(arc(c, r, q, q + 2 * np.pi / n, 5) + arc(c, r * .82, q + 2 * np.pi / n, q, 5), a1 if i % 2 else a2) for i, q in enumerate(np.arange(n) * 2 * np.pi / n)]; [seg(arc(c, r * .82, q, q + 2 * np.pi / 12, 5) + [c], inner) for q in np.arange(12) * 2 * np.pi / 12]
    c = (.5, .52); wheel(c, .37, R_, Go, (150, 16, 24)); m = Draw(h, w); crow(m, .5, .545, .255, 255, 0); crown(m, .5, .345, .045); cr = m.im
    c = (.5, 1.52); [seg([(.5 + s * .02, 1.0), (.5 + s * .33, 1.32), (.5 + s * .37, 1.55), (.5 + s * .33, 1.78), (.5 + s * .02, 2.05), (.5 + s * .02, 1.97), (.5 + s * .27, 1.74), (.5 + s * .30, 1.55), (.5 + s * .27, 1.36), (.5 + s * .02, 1.08)], Go) for s in (-1, 1)]; [seg([(.5, 1.52), pol((.5, 1.52), .30, q), pol((.5, 1.52), .30, q + .53)], (150, 16, 24)) for q in np.arange(12) * .5236]; seg([(.5, 1.08), (.40, 1.2), (.60, 1.2)], (150, 16, 24)); [seg(arc((.5, 1.27), .115, q, q + .785, 4) + arc((.5, 1.27), .07, q + .785, q, 4), Go) for q in np.arange(8) * .785]; seg([(.43, 1.27), (.45, 1.20), (.5, 1.17), (.55, 1.20), (.57, 1.27), (.56, 1.36), (.44, 1.36)], Pu); seg([(.46, 1.26), (.5, 1.225), (.54, 1.26), (.53, 1.32), (.5, 1.345), (.47, 1.32)], Sk, .006)
    seg([(.455, 1.225), (.44, 1.16), (.475, 1.195), (.5, 1.145), (.525, 1.195), (.56, 1.16), (.545, 1.225)], Go, .006); [seg([(.5, 1.36), (.5 + s * .07, 1.36), (.5 + s * .16, 1.44), (.5 + s * .175, 1.66), (.5 + s * .09, 1.62), (.5 + s * .07, 1.50), (.5, 1.50)], Pu) for s in (-1, 1)]; [seg([(.5 + a, 1.5), (.5 + a + .07, 1.5), (.5 + a * 1.7 + .10, 1.95), (.5 + a * 1.7, 1.97)], Wh if i % 2 else (190, 180, 210)) for i, a in enumerate((-.14, -.07, 0., .07))]; seg([(.488, 1.44), (.512, 1.44), (.508, 1.93), (.5, 1.96), (.492, 1.93)], (180, 196, 214), .006, .1); seg([(.42, 1.47), (.58, 1.47), (.58, 1.49), (.42, 1.49)], Go, .006); [seg([(.5 + s * .02, 1.42), (.5 + s * .07, 1.42), (.5 + s * .07, 1.47), (.5 + s * .02, 1.47)], Sk, .005) for s in (-1, 1)]
    c = (.5, 2.52); wheel(c, .37, Go, R_, B); [seg([c, pol(c, .15, q - .36), pol(c, .285, q - .16), pol(c, .30, q), pol(c, .285, q + .16), pol(c, .15, q + .36)], R_ if i % 2 else Wh) for i, q in enumerate(np.arange(8) * np.pi / 4)]; seg(arc(c, .075, 0, 6.2832, 15), Go)
    for y in (.0, 1.02, 2.03, 3.0):      # leaves between
        for s in (-1, 1): seg(leaf((.5 + s * .16, y + .02), -s * .5 + (0 if s > 0 else np.pi), .2, .035, .2), Gr); seg(leaf((.5 + s * .16, y - .02), s * .5 + (0 if s > 0 else np.pi), .2, .035, -.2), Gr)
    for s in (0, 1):
        for i in range(20): y = i * .15; f = lambda x: x if s == 0 else 1 - x; seg([(f(-.02), y), (f(.075), y), (f(.075), y + .15), (f(-.02), y + .15)], (R_, Go, Gr)[i % 3]); seg([(f(.075), y), (f(.1), y), (f(.1), y + .15), (f(.075), y + .15)], Wh, .007)
    c = np.asarray(im.resize((w, h), Image.LANCZOS), 'f4') / 255; lead = np.asarray(Le.resize((w, h), Image.LANCZOS), 'f4') / 255; z = np.asarray(cr.resize((w, h), Image.LANCZOS), 'f4') / 255; y = np.arange(h)[:, None] / w; z2 = z * (y < .362); z1 = z * (y >= .362); c = c * (1 - M3(z1)) + C(.03, .026, .035) * M3(z1); c = c * (1 - M3(z2)) + C(.95, .70, .20) * M3(z2); lead *= 1 - z2
    st = noise(h, w, 30, 3) * .5 + clouds(h, w, 26) * .6; dirt = np.clip(G(lead, 7 * K) * 1.5 - lead, 0, 1); bub = np.clip(noise(h, w, 2.2) - 2.3, 0, 1); c *= (1 + M3(st) * .16) * (1 - M3(dirt) * .45) * (1 + M3(bub) * .5); c *= 1 - M3(np.clip(clouds(h, w, 70) - .9, 0, 1)) * .35; H = G(lead, 1.6 * K) * 2.6 + st * .5 + bub * .8; save('window', np.clip(c, 0, 1), H, .7, np.clip(.10 + dirt * .4 + z1 * .3, 0, 1), np.clip(lead, 0, 1), 1 - dirt * .3)
if __name__ == '__main__':
    for f in (carpet, velvet, carved, spines, window): f() if len(sys.argv) < 4 or f.__name__ in sys.argv[3:] else 0
