"""The guardian scorpion, plate by plate. Every part belongs to one bone and has one stuff. PARTS is the list; JOINT holds where the bones turn (creature's left side; the right side is its mirror)."""
import os, numpy as np; from nen import *
HV = os.environ.get('HV', '/tmp/hv'); PARTS = []; JOINT = {}
class Part:
    def __init__(s, name, bone, mat, f, c, lo, hi, cell=.012, tris=4000, mirror=False): s.name, s.bone, s.mat, s.f, s.c, s.lo, s.hi, s.cell, s.tris, s.mirror = name, bone, mat, f, c, np.array(lo, float), np.array(hi, float), cell, tris, mirror; PARTS.append(s)
_art = {}
def art(n):
    if n not in _art:
        if n == 'strip': _art[n] = Pic(np.load(HV + '/strip.npy'), 900)
        else: d = np.load('%s/%s.npz' % (HV, n)); p = float(d['ppu']); _art[n] = dict(h=Pic(d['h'], p), e=Pic(edge(d['plate'], p), p, out=1.), b=Pic(d['enamel'].astype(np.float32), p))
    return _art[n]
C = lambda *c: (np.array(c, float) / 255) ** 2.2      # the colours below are as seen; light is reckoned straight
mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]
# ---- stuffs: what a point looks like (colour in straight light, roughness, metal, own light)
def stone(P, N, bend, dark=0., worn=0., tip=0.):      # night-blue stone with gold in its cracks, worn to bronze at the edges
    w = P + .10 * np.stack([noise(P, 2.1, 5), noise(P, 2.1, 6), noise(P, 2.1, 7)], 1); a, b = fbm(P, 1.1, 11), fbm(P, 3.7, 21); k = cells(w, 2.3, 31)[0]; k2 = cells(w + 9, 5.2, 41)[0]; col = mix(np.broadcast_to(C(19, 19, 24), P.shape), C(34, 35, 48), sm(-.30, .60, a + .35 * b)); col = mix(col, C(50, 62, 88), .45 * sm(.16, .75, fbm(P + 3, 1.7, 51) + .12 * N[:, 2])); col = mix(col, C(56, 42, 70), .40 * sm(.22, .70, fbm(P + 7, 1.5, 61))); col = col * (.80 + .45 * sm(-.6, .6, noise(P, 13, 71)))[:, None] * (1 - .55 * dark)
    pat = sm(.30, .58, .46 * fbm(P + 5, 1.6, 81, 4) + .60 * fbm(P, 6.5, 91, 4) + worn + .30 * np.clip(bend * .03, -.5, .8) - .12 * np.maximum(N[:, 2], 0) - tip); grain_ = sm(-.7, .7, fbm(P, 16, 95)); br = mix(C(60, 48, 39), C(130, 110, 86), grain_); vein = np.maximum(sm(.022, .006, k) * sm(-.05, .25, noise(P, 1.3, 101) + .12), .8 * sm(.016, .004, k2) * sm(.1, .35, noise(P, 1.9, 111))) * (1 - tip)
    col = mix(col, br, pat * .82); col = mix(col, C(166, 138, 96), vein * .8); rough = .31 + .12 * sm(-.5, .5, b) + .34 * pat + .1 * vein; return col, rough, .55 * vein + .12 * pat, 0 * P
def gold(h, enamel=None, old=0.):
    def c(P, N, bend):
        H = h(P); cav = np.clip(H * 1.15 + bend * .012, 0, 1); a, b = fbm(P, 2.3, 121), fbm(P, 11, 131); col = mix(mix(C(52, 42, 31), C(134, 114, 82), sm(0, .40, cav)), C(186, 164, 124), sm(.38, 1, cav)); col = col * (.80 + .38 * sm(-.6, .6, a))[:, None]; grime = sm(.10, .55, a * .7 + b * .45 - .5 * cav + old); col = mix(col, C(62, 45, 30), .75 * grime); rough = .42 + .10 * sm(-.6, .6, b) + .30 * grime - .06 * cav; metal = .80 - .50 * grime
        if enamel is not None: e = enamel(P); q = sm(-.6, .6, noise(P, 7, 141)); blue = mix(C(30, 36, 112), C(66, 74, 184), q); chip = sm(.42, .6, fbm(P + 2, 4, 151)); blue = mix(blue, C(70, 58, 52), chip * .7); col = mix(col, blue, e); rough = rough * (1 - e) + e * (.24 + .4 * chip); metal = metal * (1 - e)
        return col, rough, metal, 0 * P
    return c
def flesh(P, N, bend): a = fbm(P, 4, 161); return mix(C(44, 32, 26), C(112, 84, 62), sm(-.5, .5, a + bend * .02)), .62 + .12 * a, 0 * a, 0 * P
def horn(P, N, bend): a = fbm(P * [1, 1, .4], 7, 171); return mix(C(30, 22, 20), C(88, 68, 52), sm(-.5, .5, a + bend * .01)), .42 + .12 * a, 0 * a, 0 * P
def lapis(P, N, bend): a = fbm(P, 5, 181); g = sm(.52, .62, noise(P, 34, 191)); return mix(mix(C(24, 26, 96), C(70, 66, 178), sm(-.5, .6, a)), C(196, 160, 90), g * .7), .10 + .1 * g, .6 * g, 0 * P
def venom(P, N, bend):
    a, b = fbm(P, 2.6, 201), fbm(P + 4, 6, 211); t = sm(5.95, 4.5, P[:, 2]); col = mix(mix(C(48, 92, 8), C(116, 180, 16), sm(-.5, .5, a)), C(180, 226, 70), sm(.15, .6, b + .15 * t)); v = sm(.05, .0, cells(P, 1.7, 221)[0]); col = mix(col, C(200, 240, 110), .3 * v); return col, .12 + .08 * np.abs(a), 0 * a, col * (.10 + .22 * sm(-.3, .6, b) + .14 * t)[:, None]
def eyes(P, N, bend): r = np.linalg.norm(N - np.array([0, -.94, .34]), axis=1); col = mix(C(60, 200, 50), C(8, 44, 12), sm(.15, 1.0, r)); return col, .06 + 0 * r, 0 * r, col * (.5 - .45 * sm(.2, 1.1, r))[:, None]
# ---- relief of the stone
def chips(P, fine, k=1.):
    d = .020 * fbm(P, 1.7, 300) ; t = cells(P + .06 * noise(P, 3, 301)[:, None], 2.0, 302); d = d + .11 * np.clip(t[2], -.25, .25) + .012 * sm(.05, 0, t[0])
    if fine: w = P + .10 * np.stack([noise(P, 2.1, 5), noise(P, 2.1, 6), noise(P, 2.1, 7)], 1); d = d + .0060 * sm(.022, .004, cells(w, 2.3, 31)[0]) + .0040 * sm(.016, .004, cells(w + 9, 5.2, 41)[0]) + .0045 * fbm(P, 9, 310) + .0012 * noise(P, 42, 311) + .0026 * sm(.35, .6, noise(P, 15, 312))
    return d * k
def B(*L): lo = np.min([l.lo for l in L], 0) - .12; hi = np.max([l.hi for l in L], 0) + .12; return lo, hi
def stony(name, bone, F, lo, hi, cell=.014, tris=9000, mirror=False, k=1., **q): Part(name, bone, 'vo_da', lambda P, fine=0: F(P) + chips(P, fine, k), lambda P, N, b: stone(P, N, b, **q), lo, hi, cell, tris, mirror)
def plate(name, bone, base, mask, height, lo, hi, thick=.045, rise=.05, cell=.010, tris=9000, mirror=False, enamel=None, old=0., soft=.03):      # a sheet of gold beaten over the stone
    def f(P, fine=0):
        d = base(P); H = height(P); o = smax(d - thick - rise * H, mask(P), soft); o = smax(o, -(d + .05), .01)
        return o + (.0022 * fbm(P, 8, 320) + .0035 * sm(.35, .6, noise(P, 11, 321)) if fine else 0)
    Part(name, bone, 'vang', f, gold(height, enamel, old), lo, hi, cell, tris, mirror)
def gem(name, bone, base, uv, c, r, h, lo, hi, mirror=False):      # a polished stone standing on the plate
    def f(P, fine=0): u, v = uv(P); q = np.sqrt(((u - c[0]) / r[0]) ** 2 + ((v - c[1]) / r[1]) ** 2 + ((base(P) - .05) / h) ** 2); return (q - 1) * min(*r, h)
    Part(name, bone, 'men_lam', f, lapis, lo, hi, .007, 1500, mirror)
def ribs(a, b, r, n=5, up=(0, 0, 1)):      # soft folded skin of a joint
    L = Loft([(*a, r[0], r[1], r[1]), (*((a + b) / 2), r[0] * 1.04, r[1] * 1.04, r[1] * 1.04), (*b, r[0], r[1], r[1])], up, 2, 20); return L, lambda P, fine=0: (lambda q: q[0] + .022 * r[1] * np.cos(q[1] / L.len * 6.283 * n) + (.004 * fbm(P, 12, 330) if fine else 0))(L(P))
def joint_skin(name, bone, a, b, r, mirror=False, n=5, tris=1200, up=(0, 0, 1)): L, f = ribs(np.array(a, float), np.array(b, float), r, n, up); Part(name, bone, 'khop', f, flesh, *B(L), max(.010, r[1] * .03), tris, mirror)
strip = lambda u, v, w: art('strip')((u + 1.5) % 3 - 1.5, v / w * .055)
def frame_plate(name, bone, L, half, r, w, point=0., th0=0., lo=None, hi=None, tris=7000, thick=.040, drop=0., old=.0, mirror=False):      # a gold frame laid on the back of a ring: half = (half length, half way round)
    R = (L.R[:, 0].max() + L.R[:, 1].max()) / 2
    def uv(P): d, s, th, _ = L(P); th = (th - th0 + np.pi) % (2 * np.pi) - np.pi; return d, th * R, s - L.len / 2 - drop
    def ring(P):
        d, u, v = uv(P); e = np.abs(box2(u, v, half[1], half[0], r)) - w
        if not point: e = np.maximum(np.abs(box2(u, v, half[1], half[0], r)) - w * (1 - .42 * sm(1.1, .7, np.abs(u))), -(v + half[0] * .55) - .6 * sm(.9, 1.5, np.abs(u)))
        if point: e = np.minimum(e, np.maximum(np.abs(u) / .9 + (v + half[0]) * 1.0 - point, -(v + half[0]) - w * .8))      # the little shield in the middle of the leading edge
        return e
    def height(P):
        d, u, v = uv(P); e = box2(u, v, half[1], half[0], r); side = np.abs(np.abs(u) - half[1]) < np.abs(np.abs(v) - half[0]); q = np.clip(1 - np.abs(np.abs(e) - w + .016) / .020, 0, 1); n = strip(np.where(side, v, u), e, w); riv = (np.hypot((u + .22 * R) % (.44 * R) - .22 * R, v - half[0]) < .02); return np.maximum(np.sqrt(q) * .75, .42 * n + .10)
    lo_, hi_ = B(L); plate(name, bone, lambda P: L(P)[0], ring, height, lo_ if lo is None else lo, hi_ if hi is None else hi, thick, .035, .012, tris, mirror, old=old, soft=.02)
# ==== body
JOINT['body'] = V3(0, .2, 2.45)
BODY = Loft([(0, 1.62, 2.55, .80, .55, .55), (0, 1.25, 2.55, 1.14, .80, .72), (0, .6, 2.52, 1.30, .88, .78), (0, -.2, 2.45, 1.22, .78, .72), (0, -.75, 2.38, 1.10, .62, .60), (0, -1.10, 2.33, .88, .45, .42), (0, -1.42, 2.27, .52, .24, .22)], (0, 0, 1), 2.5, 60)
SX = lambda P: np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)
def body(P):
    Q = SX(P); d = BODY(P)[0]
    for y, z, r in ((-.72, 2.18, .27), (-.12, 2.20, .31), (.52, 2.22, .33), (1.10, 2.26, .29)): d = smin(d, ell(Q, V3(1.08, y, z), (.36, r, .25)), .16)      # a lobe over every leg
    d = smin(d, ell(Q, V3(.40, -1.16, 2.46), (.34, .34, .17)), .12); d = smin(d, ell(Q, V3(.86, -.92, 2.38), (.30, .26, .20)), .12); d = smin(d, cone(Q, V3(.0, -1.40, 2.40), V3(0, -.95, 2.66), .07, .10), .10); d = smin(d, cone(Q, V3(.52, -1.36, 2.56), V3(.70, -.85, 2.72), .05, .11), .10)
    d = smax(d, -cone(Q, V3(.24, -1.52, 2.44), V3(.36, -.9, 2.80), .045, .05), .10); d = smax(d, -ell(Q, V3(.47, -1.48, 2.47), (.17, .12, .10)), .06); d = smax(d, -ell(Q, V3(.0, -1.55, 2.02), (.42, .30, .20)), .10); return d
for i in range(5): pass
stony('Than', 'body', body, (-1.62, -1.85, 1.6), (1.62, 1.75, 3.55), .016, 42000)
sh = lambda P: (P[:, 0], P[:, 1] - .03)
top = lambda P: smin(BODY(P)[0], body(P), .02) + 1e3 * (P[:, 2] < 2.3)
plate('KhienLung', 'body', top, lambda P: art('shield')['e'](*sh(P)), lambda P: art('shield')['h'](*sh(P)), (-1.5, -1.15, 2.5), (1.5, 1.35, 3.62), .07, .075, .010, 60000, enamel=lambda P: art('shield')['b'](*sh(P)))
gem('NgocLung', 'body', top, sh, (0, -.10), (.13, .175), .115, (-.2, -.3, 2.9), (.2, .15, 3.6)); gem('NgocTran', 'body', top, sh, (0, -.62), (.07, .145), .075, (-.15, -.8, 2.8), (.15, -.4, 3.4)); 
for k, (x, y, z, r) in enumerate(((.375, -1.465, 2.52, .088), (.565, -1.36, 2.56, .092), (.150, -1.50, 2.38, .088))):
    c = V3(x, y + .03, z); Part('Mat%d' % k, 'body', 'mat', lambda P, fine=0, c=c, r=r: np.linalg.norm(P - c, axis=1) - r, eyes, c - .11, c + .11, .007, 900, True); Part('HocMat%d' % k, 'body', 'khop', lambda P, fine=0, c=c, r=r: np.hypot(np.hypot(P[:, 0] - c[0], P[:, 2] - c[2]) - r * 1.04, P[:, 1] - c[1] - .012) - .017 + (.003 * noise(P, 20, 1) if fine else 0), flesh, c - .16, c + .16, .008, 700, True)
# under the body: hips, breastbone, combs
HIP = [(1.02, -.55), (1.12, .10), (1.10, .72), (1.0, 1.28)]; hipL = []
for i, (x, y) in enumerate(HIP): hipL.append(Loft([(.16, -.45 + i * .30, 1.86, .15, .13, .15), (x * .55, (-.45 + i * .30) * .5 + y * .5, 1.88, .22, .16, .19), (x, y, 1.98, .24, .22, .22)], (0, 0, 1), 2.4, 24))
for i, L in enumerate(hipL): stony('Hong%d' % i, 'body', lambda P, L=L: L(P)[0], *B(L), .013, 3000, True, .6, worn=.10)
def breast(P): Q = SX(P); d = ell(Q, V3(.0, -.62, 1.80), (.34, .34, .13)); d = smin(d, ell(Q, V3(0, .05, 1.78), (.15, .36, .11)), .05); d = smin(d, ell(Q, V3(0, .55, 1.78), (.24, .24, .11)), .05); return smax(d, -(np.abs(P[:, 0]) + 0) * .0 - 9, .1)
stony('Uc', 'body', breast, (-.5, -1.1, 1.55), (.5, .95, 2.0), .012, 4000, False, .5, worn=.35)
def comb(P, fine=0):      # the feeling combs behind the legs
    a, b = V3(.12, .72, 1.74), V3(.66, 1.22, 1.70); u = (b - a) / np.linalg.norm(b - a); v = V3(-u[1], u[0], 0); q = P - a; s = q @ u; t = q @ v; L = np.linalg.norm(b - a); d = cone(P, a, b, .085, .05); k = np.clip(np.round(s / .058), 0, 11) * .058; w = np.stack([s - k, t, q[:, 2]], 1); tooth = cone(w, V3(0, 0, 0), V3(0, .185, -.03), .027, .017); return np.minimum(d, tooth)
JOINT['comb'] = V3(.14, .74, 1.76); Part('Luoc', 'comb', 'rang', comb, horn, (-.12, .55, 1.55), (.85, 1.55, 1.9), .009, 6000, True)
# mouth
JOINT['fang'] = V3(.16, -1.25, 2.12); f1 = Loft([(.15, -1.21, 2.16, .12, .13, .13), (.17, -1.49, 2.10, .15, .15, .16), (.15, -1.69, 1.94, .11, .11, .12), (.09, -1.78, 1.72, .05, .06, .06), (.05, -1.75, 1.56, .012, .012, .012)], (0, 0, 1), 2, 30); Part('Rang', 'fang', 'rang', lambda P, fine=0: f1(P)[0] + .022 * fbm(P * [1, 1, .5], 5, 340) + (.003 * fbm(P * [1, 1, .4], 16, 341) if fine else 0), horn, *B(f1), .008, 3000, True)
JOINT['palp1'] = V3(.36, -1.25, 2.06); JOINT['palp2'] = V3(.43, -1.67, 1.98)
g1 = Loft([(.36, -1.19, 2.08, .10, .10, .10), (.40, -1.43, 2.04, .13, .13, .13), (.43, -1.67, 1.98, .105, .105, .105)], (0, 0, 1), 2.3, 20); g2 = Loft([(.43, -1.63, 2.0, .09, .09, .09), (.45, -1.83, 1.90, .115, .115, .115), (.44, -1.95, 1.72, .08, .08, .08), (.39, -1.95, 1.50, .035, .035, .035), (.35, -1.89, 1.36, .008, .008, .008)], (0, 0, 1), 2, 30)
stony('Xuc1', 'palp1', lambda P: g1(P)[0], *B(g1), .009, 2000, True, .5, worn=.15); stony('Xuc2', 'palp2', lambda P: g2(P)[0], *B(g2), .008, 2600, True, .4, worn=.05)
# ==== belly rings and tail
RING = [V3(0, *q) for q in ((1.42, 2.52), (1.93, 2.57), (2.43, 2.64), (2.92, 2.74), (3.38, 2.88), (3.76, 3.06), (4.20, 4.12), (4.22, 5.20), (3.78, 6.12), (2.94, 6.64), (1.98, 6.70))]
SIZE = [(1.24, .84, .72), (1.21, .83, .72), (1.17, .83, .72), (1.12, .84, .72), (1.06, .84, .70), (1.00, .78, .72), (.86, .64, .60), (.77, .60, .56), (.69, .55, .50), (.60, .47, .44)]
rings = []
for i in range(10):
    a, b = RING[i], RING[i + 1]; u = (b - a) / np.linalg.norm(b - a); ln = np.linalg.norm(b - a); up = np.cross(u, V3(1, 0, 0)); up = up if (up @ V3(0, .5, 1) > 0 if i < 5 else True) else -up
    if i >= 5: out = (a + b) / 2 - V3(0, 2.6, 4.9); up = up if up @ out > 0 else -up      # the back of the tail looks outwards of the curl
    w, h, l = SIZE[i]; nxt = SIZE[min(i + 1, 9)][0] / w; bone = 'meso%d' % (i + 1) if i < 5 else 'tail%d' % (i - 4); JOINT[bone] = a; tail = i >= 5; o0, o1 = (.10, .16) if tail else (.10, .20)
    prof = [(-o0, .74), (.02, .86), (.16, 1.0), (.5, 1.09), (.84, 1.03), (1 + o1 * .4, .92), (1 + o1, .78)] if tail else [(-o0, .80), (.04, .90), (.18, .99), (.5, 1.03), (.85, 1.05), (1 + o1 * .5, 1.03), (1 + o1, .96)]; L = Loft([(*(a + u * ln * t), w * k, h * k, l * k) for t, k in prof], up, 2.5, 40, (.7, .35)); rings.append((L, up, bone)); back = 1 if (np.cross(up, u) @ V3(1, 0, 0)) > 0 else -1
    def F(P, L=L, tail=tail, w=w):
        d, s, th, r = L(P); t = s / L.len; d = d - .030 * np.exp(-(th / .16) ** 2) * sm(.1, .4, t) + .018 * np.exp(-((np.abs(th) - .62) / .10) ** 2) * sm(.15, .4, t); d = d + .030 * np.exp(-((t - .20) / .035) ** 2); return d - (.028 * np.exp(-((np.abs(th) - 1.95) / .13) ** 2) if tail else .02 * np.exp(-((np.abs(th) - 1.5) / .12) ** 2))
    stony(('Bung%d' % (i + 1)) if i < 5 else 'Duoi%d' % (i - 4), bone, F, *B(L), .016, 15000, False, 1., worn=.0 if tail else -.03)
    R = (w + h) / 2; frame_plate(('VienBung%d' % (i + 1)) if i < 5 else 'VienDuoi%d' % (i - 4), bone, L, (L.len * (.385 if tail else .36), R * (1.95 if tail else 1.72)), .42 if tail else .16, .064 if tail else .058, point=.17 if tail else 0, tris=12000, drop=.03 if tail else .0)
    if i < 5 and i > 0:      # gold under the belly, a line with a double bow
        def under(P, L=L, R=R): d, s, th, _ = L(P); u_ = ((th - np.pi + np.pi) % (2 * np.pi) - np.pi) * R; v = s - L.len * .60 - .05 * np.cos(u_ * 6.5); return np.maximum(np.abs(v) - .05, np.abs(u_) - .80)
        def hu(P, L=L, R=R): d, s, th, _ = L(P); u_ = (th % (2 * np.pi) - np.pi) * R; v = s - L.len * .60 - .05 * np.cos(u_ * 6.5); return np.maximum(np.clip(1 - np.abs(np.abs(v) - .036) / .014, 0, 1), .5 * (np.abs((u_ * 20) % 1 - .5) < .25))
        def under(P, L=L, R=R): d, s, th, _ = L(P); u_ = (th % (2 * np.pi) - np.pi) * R; v = s - L.len * .60 - .05 * np.cos(u_ * 6.5); return np.maximum(np.abs(v) - .05, np.abs(u_) - .80)
        lo, hi = B(L); hi = hi.copy(); hi[2] = 2.6; plate('DaiBung%d' % (i + 1), bone, lambda P, L=L: L(P)[0], under, hu, lo, hi, .03, .025, .011, 5000, soft=.015)
    if i: r = (min(w, SIZE[i - 1][0]) * .86, min(h, SIZE[i - 1][1]) * .84); pu = (RING[i] - RING[i - 1]) / np.linalg.norm(RING[i] - RING[i - 1]) + u; pu /= np.linalg.norm(pu); joint_skin('KhopDuoi%d' % i, bone, a - pu * .17, a + pu * .17, r, n=4, tris=2400, up=up)
# the poison bulb, its helmet, the sting
JOINT['telson'] = RING[10]; TU = V3(0, .25, 1); TEL = Loft([(0, 2.06, 6.70, .42, .36, .36), (0, 1.75, 6.68, .57, .50, .47), (0, 1.30, 6.62, .66, .58, .56), (0, .85, 6.40, .61, .55, .50), (0, .52, 6.10, .45, .41, .36), (0, .36, 5.86, .28, .26, .22)], TU, 2.3, 44); stony('Bau', 'telson', lambda P: TEL(P)[0], *B(TEL), .014, 12000, k=.9)
def cuv(P): d, s, th, r = TEL(P); return th * .60, s - 1.02
CAPB = Loft([(0, 1.55, 6.70, .64, .55, .5), (0, 1.05, 6.56, .67, .59, .5), (0, .55, 6.24, .60, .55, .4), (0, .31, 5.88, .43, .37, .3), (0, .20, 5.62, .29, .23, .10)], TU, 2.3, 40, (0, 0))
def cuv(P): d, s, th, r = CAPB(P); return th * .54, s - .86
plate('MuDuoi', 'telson', lambda P: CAPB(P)[0], lambda P: art('cap')['e'](*cuv(P)), lambda P: art('cap')['h'](*cuv(P)), *B(CAPB), .045, .055, .009, 26000)
JOINT['sting'] = V3(0, .52, 6.02); ST = Loft([(0, .62, 6.12, .26, .24, .24), (0, .42, 5.86, .255, .25, .23), (0, .20, 5.50, .205, .21, .18), (0, .12, 5.14, .135, .14, .12), (0, .17, 4.80, .065, .068, .06), (0, .28, 4.50, .006, .006, .006)], (0, -1, .3), 2, 44, (0, 0)); Part('Nocdoc', 'sting', 'ngoc_doc', lambda P, fine=0: ST(P)[0] + .012 * fbm(P, 2.4, 350) + (.0025 * fbm(P, 9, 351) if fine else 0), venom, *B(ST), .010, 9000)
# ==== arms with claws
A = [V3(.62, -1.16, 2.04), V3(1.08, -1.34, 2.02), V3(1.86, -1.44, 1.90), V3(2.50, -1.66, 1.72), V3(2.66, -2.16, 1.62)]
for i, n in enumerate(('arm1', 'arm2', 'arm3', 'hand')): JOINT[n] = A[i] if i < 3 else A[4]
JOINT['arm3'] = A[2]; JOINT['arm4'] = A[3]
def limb(a, b, r0, r1, bulge, up=(0, 0, 1), over=.12, flat=.92, e=2.5, m=26, bow=0.): u = b - a; n = np.asarray(up, float); return Loft([(*(a + u * t + n * bow * np.sin(np.pi * np.clip(t, 0, 1))), k, k * flat, k * flat) for t, k in ((-over, r0 * .72), (0, r0 * .92), (.25, (r0 * .7 + r1 * .3) * bulge), (.6, (r0 * .4 + r1 * .6) * bulge), (.9, r1 * 1.02), (1 + over, r1 * .80))], up, e, m, (.6, .4))
def cuff(name, bone, L, w, pt, tris=2600, mirror=True, front=0, old=.26, thick=.022):      # a worn collar with a point on the back of the limb
    R = L.R[:, 0].max(); q = lambda P: L(P); at = (lambda s: L.len * .90 - s) if not front else (lambda s: s - L.len * .10)
    def mask(P): d, s, th, _ = q(P); v = at(s); return np.maximum(v - w - pt * np.maximum(0, 1 - np.abs(th) / .75), -v - .02)
    def height(P): d, s, th, _ = q(P); v = at(s); m = v - w - pt * np.maximum(0, 1 - np.abs(th) / .75); return np.maximum(np.clip(1 - np.abs(m + .022) / .018, 0, 1), .25 + .1 * noise(P, 9, 9))
    plate(name, bone, lambda P: q(P)[0], mask, height, *B(L), thick, .018, max(.008, R * .035), tris, mirror, old=old, soft=.012)
def thorns(L, spec):      # rows of little thorns: (way 0..1, angle, length)
    T = []
    for t, th, ln in spec: p, d = L.spot(t * L.len, th, -.02); T.append((p, p + d * ln + L.T[int(t * (len(L.T) - 1))] * ln * .55, ln * .30))
    return lambda P, d: [d := smin(d, cone(P, a, b, r, .004), .02) for a, b, r in T][-1] if T else d
def shaft(name, bone, L, spec, cell, tris, k=.7, **q):
    th = thorns(L, spec); f = lambda P: (lambda o: th(P, o[0] - .05 * L.R[:, 0].max() * np.exp(-(o[2] / .3) ** 2)))(L(P)); lo, hi = B(L); stony(name, bone, f, lo - .08, hi + .08, cell, tris, True, k, **q)
arms = [limb(A[0], A[1], .27, .30, 1.10), limb(A[1], A[2], .30, .36, 1.12, bow=.02), limb(A[2], A[3], .37, .38, 1.12), limb(A[3], A[4], .36, .40, 1.05, over=.2)]
for i, L in enumerate(arms): n = 'arm%d' % (i + 1); shaft('Tay%d' % (i + 1), n, L, [(t, a, .10) for t in (.4, .62, .8) for a in (1.4, -1.4)] if i in (1, 2) else [], .011, 5500, worn=.02); cuff('VongTay%d' % (i + 1), n, L, .07, .10 if i in (1, 2) else 0, 3200, thick=.03)
for i in range(1, 4): u = (A[i + 1] - A[i - 1]); u /= np.linalg.norm(u); joint_skin('KhopTay%d' % i, 'arm%d' % (i + 1), A[i] - u * .14, A[i] + u * .14, (.29, .27), True, 4, 1300)
u = V3(.1, -1, -.15); u /= np.linalg.norm(u); joint_skin('KhopTay4', 'hand', A[4] - u * .16, A[4] + u * .16, (.33, .31), True, 4, 1500)
BIG = 1.14
def big(rows): c = np.r_[A[4], 0, 0, 0]; return [c + (np.array(q, float) - c) * BIG for q in rows]      # the claws are the heaviest thing on it
OPEN = V3(-.58, -.10, .80); OPEN /= np.linalg.norm(OPEN)      # from the fixed finger to the moving one: up and to the middle
HAND = Loft(big([(2.700, -2.04, 1.580, 0.30, 0.30, 0.32), (2.668, -2.24, 1.539, 0.58, 0.58, 0.62), (2.610, -2.60, 1.466, 0.76, 0.76, 0.88), (2.540, -3.04, 1.376, 0.76, 0.72, 0.98), (2.479, -3.42, 1.299, 0.62, 0.44, 0.86), (2.440, -3.66, 1.250, 0.46, 0.14, 0.66)]), OPEN, 2.3, 50, (.5, .8)); O = -OPEN
FIX = Loft(big([(2.72, -2.92, 1.00, .56, .46, .46), (2.70, -3.36, .74, .51, .40, .42), (2.54, -3.82, .58, .41, .29, .34), (2.18, -4.22, .50, .29, .19, .24), (1.70, -4.52, .52, .17, .12, .14), (1.16, -4.70, .62, .012, .012, .012)]), OPEN, 2.2, 50, (1, 0))
MOV = Loft(big([(2.28, -3.08, 1.84, .32, .28, .28), (2.22, -3.44, 1.86, .39, .33, .29), (2.06, -3.88, 1.74, .33, .28, .25), (1.76, -4.26, 1.50, .23, .195, .17), (1.42, -4.52, 1.22, .13, .11, .10), (1.08, -4.66, .94, .010, .010, .010)]), OPEN, 2.2, 50, (1, 0)); JOINT['claw'] = big([(2.32, -3.14, 1.78, 0, 0, 0)])[0][:3]
def teeth(L, th, spec): T = [(*L.spot(t * L.len, th, -.03), h) for t, h in spec]; return lambda P, d: [d := smin(d, cone(P, p, p + v * h, h * .52, .012), .035) for p, v, h in T][-1]
tf = teeth(FIX, 0., ((.36, .15), (.45, .19), (.54, .14), (.62, .16), (.70, .11), (.78, .10), (.86, .07))); tm = teeth(MOV, np.pi, ((.26, .11), (.36, .15), (.46, .17), (.56, .12), (.65, .13), (.74, .09), (.83, .06)))
def handf(P): d = smin(HAND(P)[0], FIX(P)[0], .16); d = smax(d, -ell(P, big([(2.16, -3.56, 1.58, 0, 0, 0)])[0][:3], (.38, .58, .34)), .10); return tf(P, d)
lo, hi = B(HAND, FIX); stony('Cang', 'hand', handf, lo, hi, .014, 26000, True, 1., worn=-.02); lo, hi = B(MOV); stony('Mong', 'claw', lambda P: tm(P, MOV(P)[0]), lo - .05, hi + .05, .011, 11000, True, .8, worn=-.10)
HO = float(os.environ.get('HO', '1.1'))
def huv(P): d, s, th, r = HAND(P); return s / BIG - .86, (th - HO) * .78      # plus = the outer side
plate('KhienCang', 'hand', lambda P: HAND(P)[0], lambda P: (lambda u, v: np.where(u < -.95, 9., art('hand')['e'](u, v)))(*huv(P)), lambda P: art('hand')['h'](*huv(P)), *B(HAND), .055, .060, .010, 42000, True, enamel=lambda P: art('hand')['b'](*huv(P)), soft=.02)
gem('NgocCang', 'hand', lambda P: HAND(P)[0], huv, (-.16, -.40), (.138, .118), .10, *B(HAND), True)
# ==== legs
KNEE = [V3(2.30, -.70, 2.62), V3(2.62, .26, 2.72), V3(2.52, 1.28, 2.72), V3(2.02, 2.28, 2.66)]; ANK = [V3(3.05, -1.26, 1.22), V3(3.50, .10, 1.25), V3(3.46, 1.74, 1.25), V3(2.78, 3.36, 1.22)]; TOE = [V3(3.36, -1.66, 0), V3(4.02, -.08, 0), V3(4.02, 1.98, 0), V3(3.10, 4.02, 0)]
for i in range(4):
    H = V3(HIP[i][0], HIP[i][1], 1.98); K, N, E = KNEE[i], ANK[i], TOE[i]; side = np.cross(K - H, N - K); side /= np.linalg.norm(side); up = lambda a, b: (lambda q: q if q[2] + .6 * np.dot(q, (E - H) * [1, 1, 0]) > 0 else -q)(np.cross(side, (b - a) / np.linalg.norm(b - a))); M = N + (E - N) * .50 + V3(0, 0, .05); s = 1 + .04 * (i - 1.5); JOINT.update({'leg%d_1' % i: H, 'leg%d_2' % i: K, 'leg%d_3' % i: N, 'leg%d_4' % i: M, 'leg%d_end' % i: E})
    L1 = limb(H, K, .205 * s, .215 * s, 1.18, up(H, K), .08, 1.1, m=30, bow=.09); L2 = limb(K, N, .205 * s, .140 * s, 1.10, up(K, N), .07, 1.08, m=30, bow=.05); L3 = limb(N, M, .138 * s, .098 * s, 1.08, up(N, M), .12, 1.05, m=22); v = up(M, E); L4 = Loft([(*(M - (M - E) * -.10), .085, .085, .085), (*(M + (E - M) * .25 + v * .03), .090, .090, .090), (*(M + (E - M) * .65 + v * .035), .055, .055, .055), (*E, .006, .006, .006)], v, 2, 24, (1, 0))
    shaft('Dui%d' % i, 'leg%d_1' % i, L1, [(t, a, .09) for t in (.35, .55, .75) for a in (2.4,)], .0115, 5500, worn=.0); shaft('Ong%d' % i, 'leg%d_2' % i, L2, [(t, a, .10) for t in (.3, .48, .66, .82) for a in (2.2, -2.2)], .010, 5500, worn=.02); shaft('Co%d' % i, 'leg%d_3' % i, L3, [(t, a, .06) for t in (.4, .7) for a in (2.4, -2.4)], .0075, 3000, worn=.10); lo, hi = B(L4); stony('Vuot%d' % i, 'leg%d_4' % i, lambda P, L4=L4: L4(P)[0], lo, hi, .0065, 1800, True, .3, dark=.6, tip=.35)
    cuff('VongDui%d' % i, 'leg%d_1' % i, L1, .06, .22, 3000, thick=.02); cuff('VongOng%d' % i, 'leg%d_2' % i, L2, .10, .20, 3000, thick=.02); cuff('VongGoi%d' % i, 'leg%d_2' % i, L2, .06, .16, 2600, front=1, thick=.018); cuff('VongCo%d' % i, 'leg%d_3' % i, L3, .05, .06, 1800, thick=.014)
    for j, (p, a, b, r) in enumerate(((K, H, N, .178 * s), (N, K, M, .122 * s), (M, N, E, .083 * s))): u = (p - a) / np.linalg.norm(p - a) + (b - p) / np.linalg.norm(b - p); u /= np.linalg.norm(u); joint_skin('KhopChan%d%d' % (i, j), 'leg%d_%d' % (i, j + 2), p - u * r * .6, p + u * r * .6, (r, r), True, 3, 800, up=side)
    joint_skin('KhopHong%d' % i, 'leg%d_1' % i, H - V3(.12, 0, .02), H + (K - H) * .10, (.20, .20), True, 4, 900)
if __name__ == '__main__': print(len(PARTS), 'parts', sum(p.tris * (1 + p.mirror) for p in PARTS), 'triangles', len(JOINT), 'joints'); [print(k, sum(p.mat == k for p in PARTS)) for k in sorted({p.mat for p in PARTS})]
