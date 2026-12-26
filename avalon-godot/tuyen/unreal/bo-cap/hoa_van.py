"""The goldsmith's drawings: winged scarab, figures, picture writing. Each gives a height (0..1) and where the blue enamel sits."""
import numpy as np; from PIL import Image, ImageDraw; from scipy.ndimage import distance_transform_edt, gaussian_filter
class Board:
    def __init__(s, w, h, ppu): s.w, s.h, s.p = w, h, ppu; s.n = (int(h * ppu), int(w * ppu)); s.H = np.zeros(s.n, np.float32)
    def xy(s, P): return [((x + s.w / 2) * s.p, (y + s.h / 2) * s.p) for x, y in P]
    def mask(s, draw): im = Image.new('L', (s.n[1], s.n[0])); draw(ImageDraw.Draw(im)); return np.asarray(im) > 127
    def poly(s, P): return s.mask(lambda d: d.polygon(s.xy(P), fill=255))
    def line(s, P, w): q = s.xy(P); r = w * s.p / 2; return s.mask(lambda d: (d.line(q, fill=255, width=max(1, int(w * s.p)), joint='curve'), [d.ellipse((x - r, y - r, x + r, y + r), fill=255) for x, y in (q[0], q[-1])]))
    def oval(s, x, y, a, b): return s.mask(lambda d: d.ellipse([*s.xy([(x - a, y - b)])[0], *s.xy([(x + a, y + b)])[0]], fill=255))
    def raise_(s, m, h, bevel, add=False):      # a pillow with a soft shoulder
        c = s.crop(m)
        if c is None: return
        k = np.minimum(distance_transform_edt(m[c]) / (bevel * s.p), 1); k = np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)) * h; s.H[c] = s.H[c] + k if add else np.maximum(s.H[c], k)
    def crop(s, m):      # only the piece the stroke covers
        y, x = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0)); return None if not len(y) else (slice(max(y[0] - 1, 0), y[-1] + 2), slice(max(x[0] - 1, 0), x[-1] + 2))
    def cut(s, m, h, bevel=.006): 
        c = s.crop(m)
        if c is not None: s.H[c] = s.H[c] - h * np.minimum(distance_transform_edt(m[c]) / (bevel * s.p), 1)
def arc(cx, cy, r, a0, a1, n=24, k=1.): t = np.radians(np.linspace(a0, a1, n)); return [(cx + r * np.cos(x), cy + r * k * np.sin(x)) for x in t]
def feathers(b, root, rows, mir=1):
    """a fan of feathers: rows of (inner radius, outer radius, first angle, last angle, how many, height). The fan closes on itself like the wings of the pictures."""
    x0, y0 = root
    for r0, r1, a0, a1, n, h in rows:
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n; m = (u0 + u1) / 2; q0, q1, qm = [np.radians(a0 + (a1 - a0) * u) for u in (u0 + .06 / n, u1 - .06 / n, m)]; R = r1(m) if callable(r1) else r1; Q = r0(m) if callable(r0) else r0; P = lambda r, a: (mir * (x0 + r * np.cos(a)), y0 + r * np.sin(a)); w = b.poly([P(Q, q0), P(R * .90, q0), P(R * .975, (q0 + qm) / 2), P(R, qm), P(R * .975, (q1 + qm) / 2), P(R * .90, q1), P(Q, q1)]); b.raise_(w, h, .035); b.cut(b.line([P(Q * 1.02, qm), P(R * .94, qm)], .008), .16)
G = {}
def glyph(f): G[f.__name__] = f; return f
@glyph
def eye(L): return [L([(-.45, 0), (-.2, -.2), (.15, -.2), (.45, .02), (.1, .12), (-.2, .1), (-.45, 0)]), L([(-.5, -.32), (0, -.42), (.5, -.25)]), L([(0, -.05), (.02, .02)], 2.6), L([(-.02, .12), (-.05, .45)]), L([(.05, .12), (.3, .4), (.42, .3)])]
@glyph
def ankh(L): return [L([(0, .0), (-.18, -.25), (0, -.48), (.18, -.25), (0, 0), (0, .5)]), L([(-.3, .04), (.3, .04)])]
@glyph
def water(L): return [L([(-.5 + .125 * i, y + (.08 if i % 2 else -.08)) for i in range(9)]) for y in (-.25, 0, .25)]
@glyph
def reed(L): return [L([(0, .5), (0, -.1)]), L([(0, -.1), (-.14, -.3), (.05, -.5), (.12, -.2), (0, -.1)], 1.4)]
@glyph
def sun(L): return [L([(.3 * np.cos(a), .3 * np.sin(a)) for a in np.linspace(0, 6.3, 16)]), L([(0, 0), (.02, 0)], 1.8)]
@glyph
def bird(L): return [L([(-.4, .3), (-.1, .1), (.0, -.25), (.12, -.42), (.3, -.36)], 1.3), L([(0, -.2), (.2, .05), (.1, .25), (-.42, .3)], 1.6), L([(.02, .25), (.02, .5), (.2, .5)]), L([(-.12, .25), (-.12, .5), (.03, .5)])]
@glyph
def snake(L): return [L([(-.5, .35), (-.3, .2), (-.1, .35), (.1, .2), (.25, .3), (.3, -.1), (.2, -.35), (.4, -.45)], 1.3)]
@glyph
def hill(L): return [L([(-.45, .3), (-.45, .0), (.45, .0), (.45, .3)]), L([(-.3, -.3), (.3, -.3)]), L([(0, -.3), (0, 0)])]
@glyph
def owl(L): return [L([(-.2, .4), (-.25, -.1), (-.12, -.42), (.12, -.42), (.22, -.1), (.1, .4), (-.2, .4)]), L([(-.06, -.25), (-.05, -.25)], 1.6), L([(.08, -.25), (.09, -.25)], 1.6), L([(-.2, .1), (.12, .1)])]
@glyph
def crook(L): return [L([(-.1, .5), (-.1, -.3), (.05, -.5), (.2, -.35), (.12, -.2)]), L([(.25, .5), (.25, 0)])]
def write(b, x, y, size, name, h, w=.10, rot=0., cut=False):
    c, s = np.cos(rot), np.sin(rot); L = lambda P, k=1.: ([(x + (p * c - q * s) * size, y + (p * s + q * c) * size) for p, q in P], w * size * k)
    for P, k in G[name](L): m = b.line(P, k); b.cut(m, h, k * .5) if cut else b.raise_(m, h, k * .5)
def person(b, x, y, H, h, mir=1, kind=0):      # a figure walking in profile, y down to the feet
    Q = lambda P: [(x + mir * p * H, y + q * H) for p, q in P]; R = lambda P, k=.02: b.raise_(b.poly(Q(P)), h, k)
    R([(-.10, -.80), (.10, -.80), (.055, -.50), (-.055, -.50)]); R([(-.06, -.52), (.06, -.52), (.13, -.30), (-.08, -.30)]); R([(-.07, -.32), (-.01, -.32), (-.06, -.02), (.03, 0), (-.12, 0)]); R([(.05, -.32), (.11, -.32), (.13, -.02), (.22, 0), (.08, 0)]); c = Q([(0.02, -.90)])[0]; b.raise_(b.oval(*c, .05 * H, .065 * H), h * 1.1, .02); R([(-.09, -.96), (.02, -.985), (.0, -.84), (-.09, -.80)]); R([(.05, -.90), (.10, -.885), (.05, -.87)])
    W = lambda P, k: b.raise_(b.line(Q(P), k * H), h, k * H * .5)
    if kind == 0: W([(.09, -.77), (.2, -.62), (.26, -.74)], .04); W([(-.09, -.77), (-.13, -.6), (-.1, -.45)], .04); W([(.27, -1.0), (.27, 0)], .022); b.raise_(b.oval(*Q([(0.0, -1.05)])[0], .07 * H, .07 * H), h, .02)
    if kind == 1: W([(.09, -.77), (.22, -.80), (.24, -1.0)], .04); W([(-.09, -.77), (.05, -.62), (.2, -.66)], .04); R([(-.07, -.96), (.07, -.96), (.03, -1.18), (-.03, -1.2)])
    if kind == 2: W([(.09, -.77), (.16, -.58), (.28, -.58)], .04); W([(-.09, -.77), (-.2, -.62), (-.24, -.8)], .04); R([(.05, -.92), (.16, -.86), (.05, -.83)]); W([(.30, -.7), (.30, -.4)], .05)
def inside(m, w, p): return distance_transform_edt(m) > w * p
def rays(b, m, cx, cy, n, w):      # thin gold bars standing between the enamel
    o = np.zeros(b.n, bool)
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False): o |= b.line([(cx + .1 * np.cos(a), cy + .1 * np.sin(a)), (cx + 3 * np.cos(a), cy + 3 * np.sin(a))], w)
    return o & m
def finish(b, plate, enamel): H = gaussian_filter(b.H, .0022 * b.p); return dict(h=H.astype(np.float32), plate=plate, enamel=enamel & ~(b.H > .12), ppu=b.p)
def band(b, plate, w):      # border: a rope at both sides with writing between, the writing is added by the caller
    d = distance_transform_edt(plate) / b.p; r = lambda c, k: np.sqrt(np.clip(1 - ((d - c) / k) ** 2, 0, 1)); b.H = np.maximum(b.H, np.maximum(.75 * r(.026, .024), .62 * r(w - .012, .018)) * plate); b.H = np.maximum(b.H, np.where((d < w) & plate, .22, 0)); return (d < w) & plate
def along(P, step):      # places evenly along a way, with the direction
    P = np.array(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, int(s[-1] / step)); u = (np.arange(n) + .5) / n * s[-1]; x, y = [np.interp(u, s, P[:, k]) for k in (0, 1)]; e = .02; a = np.arctan2(np.interp(u + e, s, P[:, 1]) - np.interp(u - e, s, P[:, 1]), np.interp(u + e, s, P[:, 0]) - np.interp(u - e, s, P[:, 0])); return zip(x, y, a)
from nen import cat
def smooth(P, m=160): return [tuple(q) for q in cat(np.c_[np.array(P, float), np.zeros(len(P))], m)[:, :2]]
NAMES = list('eye water ankh reed sun bird hill snake owl crook'.split())
def shield(ppu=900):      # the back plate; y runs to the tail
    b = Board(3.0, 2.9, ppu); half = smooth([(0, -1.03), (.10, -.93), (.34, -.90), (.55, -.84)], 40) + smooth([(.55, -.84), (.80, -.86), (1.02, -.80)], 30) + smooth([(1.02, -.80), (1.04, -.62), (1.13, -.46)], 30) + smooth([(1.13, -.46), (1.04, -.12), (1.08, .30), (1.31, .84)], 60) + smooth([(1.31, .84), (1.18, .94), (1.12, 1.02)], 20) + smooth([(1.12, 1.02), (.72, 1.03), (.35, 1.16), (0, 1.17)], 60)
    out = half + [(-x, y) for x, y in half[::-1]]; plate = b.poly(out); w = .17; rim = band(b, plate, w); d = distance_transform_edt(plate) / b.p
    mid = b.H * 0
    from skimage import measure
    c = max(measure.find_contours(d, w * .5 + .006), key=len)[:, ::-1] / b.p - [b.w / 2, b.h / 2]
    for i, (x, y, a) in enumerate(along(c[::3], .115)): write(b, x, y, .085, NAMES[(i * 7) % 10], .42, .15, a)
    field = plate & ~rim; bars = rays(b, field, 0, -.12, 72, .013); b.raise_(bars, .30, .006)
    for s in (-1, 1):      # wings: long feathers curling round to the tail, then two shorter rows over their roots
        feathers(b, (.17, .02), [(.36, lambda u: .80 - .10 * np.sin(u * np.pi) ** 2 * 0 + .02 * np.cos(9 * u), -62, 76, 21, .55), (.28, .56, -66, 82, 15, .72), (.2, .40, -70, 88, 11, .86)], s); b.raise_(b.line([(s * x, y) for x, y in smooth([(.10, -.36), (.30, -.62), (.62, -.72), (.86, -.56)], 40)], .06), .95, .03); b.raise_(b.poly([(s * x, y) for x, y in smooth([(.30, .72), (.42, .92), (.36, 1.0)], 12) + smooth([(.36, 1.0), (.22, .82), (.18, .6)], 12)]), .6, .03)
        b.raise_(b.oval(s * .25, .02, .14, .23), 1.0, .07); b.cut(b.oval(s * .25, .02, .09, .175), .85, .012)
    b.raise_(b.poly([(-.085, .10), (.085, .10), (.06, .55), (.09, .95), (0, 1.02), (-.09, .95), (-.06, .55)]), .95, .04); b.cut(b.line([(0, .25), (0, .92)], .02), .3)
    b.raise_(b.poly(smooth([(0, -.92), (.15, -.72), (.12, -.45), (.05, -.32), (-.05, -.32), (-.12, -.45), (-.15, -.72), (0, -.92)], 60)), 1.0, .05); b.raise_(b.oval(0, -.10, .20, .245), 1.0, .05)
    en = field | b.oval(0, -.62, .075, .15); b.cut(b.oval(0, -.62, .075, .15), 1.0, .008); b.cut(b.oval(0, -.10, .135, .18), 1.0, .008)
    for s in (-1, 1): en |= b.oval(s * .25, .02, .085, .17)
    return finish(b, plate, en)
def hand(ppu=900):      # the plate of the claw: u along the hand (to the fingers), v around it; minus v = the inner, upper side with the wings, plus v = the outer side with the figures
    b = Board(2.0, 3.0, ppu); P = smooth([(-.86, -1.02), (-.60, -1.20), (-.20, -1.22), (.10, -1.10)], 40) + smooth([(.10, -1.10), (.25, -.72), (.56, -.40), (.78, -.30)], 40) + smooth([(.78, -.30), (.72, .10), (.82, .52), (.80, 1.16)], 40) + smooth([(.80, 1.16), (.30, 1.24), (-.30, 1.20), (-.52, 1.12)], 30) + smooth([(-.52, 1.12), (-.60, .82), (-.88, .68), (-.90, 0), (-.86, -1.02)], 60)
    plate = b.poly(P); w = .11; rim = band(b, plate, w); d = distance_transform_edt(plate) / b.p; field = plate & ~rim; split = smooth([(-.85, .30), (-.2, .34), (.4, .22), (.80, .12)], 40); up = b.poly(split + [(1, -1.5), (-1, -1.5)]); b.raise_(b.line(split, .06) & plate, .7, .03)
    from skimage import measure
    c = max(measure.find_contours(d, w * .5 + .008), key=len)[:, ::-1] / b.p - [b.w / 2, b.h / 2]
    for i, (x, y, a) in enumerate(along(c[::3], .085)): write(b, x, y, .05, NAMES[(i * 3) % 10], .34, .16, a)
    en = field & up; b.raise_(rays(b, en, -.18, -.36, 64, .013), .3, .006); g = (-.16, -.40)
    fan = [(.36, lambda u: .74 - .22 * u, -150, 62, 23, .55), (.27, .52, -156, 70, 17, .72), (.19, .37, -165, 78, 12, .86)]; feathers(b, g, fan, 1); b.raise_(b.oval(*g, .21, .185), 1.0, .05); b.cut(b.oval(*g, .145, .125), 1.0, .008); en |= b.oval(*g, .145, .125)
    b.raise_(b.poly(smooth([(-.02, -.22), (.10, .0), (.30, .16), (.52, .12), (.66, .05), (.50, .0), (.34, -.02), (.20, -.16), (.08, -.32)], 60)), .9, .04); b.raise_(b.line(smooth([(-.34, -.32), (-.50, -.14), (-.46, .10), (-.30, .2)], 30), .05), .8, .025)
    b.raise_(field & ~up, .20, .02)
    for i, (x, k) in enumerate(((-.28, 0), (.00, 1), (.26, 2), (.52, 0))): person(b, x, .98 - .02 * i, .56, .62, 1, k)
    for i, y in enumerate((.50, .64, .78, .92, 1.04)): write(b, -.43 if y > .72 else -.46, y, .085, NAMES[(i * 3 + 1) % 10], .5, .13)
    for i in range(3):
        for j in range(2): q = b.poly([(-.80 + j * .125, .42 + i * .085), (-.70 + j * .125, .42 + i * .085), (-.70 + j * .125, .485 + i * .085), (-.80 + j * .125, .485 + i * .085)]); b.H[q] = 0; en |= q
    en2 = en & up | en & (b.xy([(0, 0)])[0][0] > 0) & ~up & (np.arange(b.n[1])[None] < (.42) * b.p); return finish(b, plate, en2 & plate)
def cap(ppu=900):      # over the poison bulb: u across, v towards the sting
    b = Board(1.9, 1.9, ppu); P = smooth([(0, .84), (.24, .58), (.42, .42)], 24) + smooth([(.42, .42), (.62, .50), (.80, .36), (.86, .0)], 30) + smooth([(.86, .0), (.70, -.18), (.58, -.52), (0, -.62)], 40); P = P + [(-x, y) for x, y in P[::-1]]; plate = b.poly(P); rim = band(b, plate, .09); b.raise_(plate & ~rim, .16, .02)
    for x in (-.36, -.125, .125, .36): b.raise_(b.line(smooth([(x, -.50), (x * 1.06, 0), (x * .72, .48)], 24), .022), .55, .011)
    for i in range(6): write(b, 0, -.42 + i * .16, .125, NAMES[(i * 3) % 10], .62, .13)
    for s in (-1, 1):
        for i in range(5): write(b, s * (.235 - .014 * i), -.40 + i * .16, .105, NAMES[(i * 7 + (s > 0) * 4) % 10], .55, .13)
        for i in range(3): write(b, s * .60, -.02 + i * .15, .13, NAMES[(i * 3 + 5) % 10], .55, .13)
    b.raise_(b.line([(0, -.60), (0, -.52)], .05), .8, .025); [b.raise_(b.oval(x, y, .024, .024), .9, .024) for s in (-1, 1) for x, y in ((s * .46, -.48), (s * .70, .36), (s * .74, -.06))]; return finish(b, plate, np.zeros(b.n, bool))
def strip(ppu=900):      # a frieze of writing to run along every narrow band: u 3 units, v -.1 .. .1
    b = Board(3.0, .2, ppu)
    for i in range(30): write(b, -1.45 + i * .1, 0, .085, NAMES[(i * 7 + i // 10) % 10], 1., .15)
    return gaussian_filter(b.H, 2).astype(np.float32)
if __name__ == '__main__':
    import sys; o = sys.argv[1]
    for n, f in ((sys.argv[2], globals()[sys.argv[2]]),) if sys.argv[2] != 'strip' else (): d = f(); np.savez_compressed('%s/%s.npz' % (o, n), **d); e = d['enamel'][..., None]; h = d['h'][..., None]; Image.fromarray((np.where(d['plate'][..., None], np.where(e, [40, 50, 160], np.clip(h * 200 + 50, 0, 255) * [1, .85, .55]), 90)).astype('u1')).resize((d['h'].shape[1] // 3, d['h'].shape[0] // 3)).save('%s/%s.png' % (o, n))
    if sys.argv[2] == 'strip': np.save(o + '/strip.npy', strip())
