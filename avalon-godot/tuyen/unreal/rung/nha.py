"""The houses of Amber Vale that one can walk into: Oakheart's fifteen, a tavern, the elder's great house, shops, the mill, the log houses, and what is left of the farms outside the palisade; the stalls on the square too. This file makes the bodies (house parts); nha_trong.py furnishes them and says where each stands.
Every house has its own frame: the ridge along x, the front at -y, its floor at z = 0. Besides the body to look at (b) a plain one to stand on (c) is made: walls with their openings, floors, a ramp for each stair."""
import os, numpy as np
import khoi, do_vat as D
import rung as r
from khoi import Body, BOX, STONE, SOFT, unit, rot, f2, noise, fbm
from qua import lay, wick, coals
from rung import limb, pole, put_rock
from do_vat import OAK, CHAR, PLASTER, GREY, tint, stones, planks, slope, lathe, lathe_disc
X, Y, Z = np.eye(3); H1, F2, UP = 2.5, 2.62, 2.3      # top of the stone walls, the upper floor, how tall the upper walls are
SIZE = {l.split()[0]: np.array(l.split()[1:], float) for l in open(os.path.dirname(os.path.abspath(__file__)) + '/nha_do.txt') if l.strip()}
def U(a, b): return khoi.R.uniform(a, b)
def cut(l, z0, z1, holes):      # a wall of length l with openings -> plain rectangles (u0, u1, z0, z1)
    e = sorted({0., l, *(min(max(v, 0), l) for h in holes for v in h[:2])}); o = []
    for u0, u1 in zip(e[:-1], e[1:]):
        if u1 - u0 < 1e-4: continue
        m = (u0 + u1) / 2; z = z0; q = []
        for lo, hi in sorted((max(h[2], z0), min(h[3], z1)) for h in holes if h[0] <= m <= h[1] and h[3] > z0 and h[2] < z1):
            if lo > z + 1e-4: q.append((z, lo))
            z = max(z, hi)
        if z < z1 - 1e-4: q.append((z, z1))
        for a in q:
            p = next((p for p in o if abs(p[1] - u0) < 1e-6 and p[2:] == [*a]), None)
            if p: p[1] = u1
            else: o.append([u0, u1, *a])
    return o
def slab(b, stuff, rects, z0, z1, col, low=None, lowcol=None, along='x'):      # a floor, its picture running on over all the pieces; low: the stuff seen from below
    for x0, x1, y0, y1 in rects:
        V = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float); uv = V if along == 'x' else V[:, ::-1]; t = np.c_[V, np.full(4, z1)]; l = np.c_[V, np.full(4, z0)]; b.tris(stuff, t, [[0, 1, 2], [0, 2, 3]], col, uv); b.tris(low or stuff, l, [[0, 2, 1], [0, 3, 2]], col if lowcol is None else lowcol, uv)
        for i in range(4): j = (i + 1) % 4; W = np.array([l[i], l[j], t[j], t[i]]); b.tris(low or stuff, W, [[0, 1, 2], [0, 2, 3]], col if lowcol is None else lowcol, np.array([(0, z0), (np.linalg.norm(V[j] - V[i]), z0), (np.linalg.norm(V[j] - V[i]), z1), (0, z1)]))
def nails(b, P, n, s=.011): P = np.atleast_2d(P); b.stamp('iron', BOX, np.eye(3), P + np.asarray(n) * .006, np.full((len(P), 3), s), (.10, .085, .07))
def candle(b, p, h=.14, r_=.022, dish=True):
    p = np.asarray(p, float); dish and lathe(b, 'brass', [(.0, .001), (.055, .003), (.062, .018), (.056, .018), (.05, .008), (.0, .008)], (.8, .8, .8), 14, p); limb(b, 'wax', [p + [0, 0, .004], p + [0, 0, h * .5], p + [0, 0, h]], [r_ * 1.15, r_, r_ * .96], 12, (.86, .80, .66), .08, end=True); wick(b, p + [0, 0, h], r_)
def cloth(b, stuff, col, C, uv=1., both=True, seed=0):      # a grid of points (n, m, 3) as a sheet
    n, m = C.shape[:2]; i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'); k = (i * m + j).ravel(); F = np.vstack([np.c_[k, k + m, k + m + 1], np.c_[k, k + m + 1, k + 1]]); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[:, m // 2], axis=0), axis=1))]; e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[n // 2], axis=0), axis=1))]; W = np.stack(np.meshgrid(a, e, indexing='ij'), -1).reshape(-1, 2) * uv; V = C.reshape(-1, 3); b.tris(stuff, V, F, col, W, True); both and b.tris(stuff, V, F[:, ::-1], np.asarray(col) * .8, W, True)
def cover(b, stuff, col, x0, x1, y0, y1, z, hang=(.25, .25, .25, .25), seed=0, puff=0., uv=1.):      # a cloth over a flat thing, hanging down at its edges (-x, +x, -y, +y)
    rs = np.random.RandomState(seed); k = 7; ax = lambda a, e, h0, h1: np.r_[[a] * k if h0 else [], np.linspace(a, e, 23), [e] * k if h1 else []]; dz = lambda h0, h1: np.r_[np.linspace(h0, h0 / k, k) if h0 else [], np.zeros(23), np.linspace(h1 / k, h1, k) if h1 else []]; px, py = ax(x0, x1, hang[0], hang[1]), ax(y0, y1, hang[2], hang[3]); zx, zy = dz(hang[0], hang[1]), dz(hang[2], hang[3]); A, B = np.meshgrid(px, py, indexing='ij'); dx, dy = np.meshgrid(zx, zy, indexing='ij'); d = np.maximum(dx, dy); w = noise(np.stack([A * 9 + seed, B * 9, d * 2], -1)) - .5; ox = np.where(dx > 0, np.sign(A - (x0 + x1) / 2) * (.012 + .05 * np.abs(w) * dx * 4), 0); oy = np.where(dy > 0, np.sign(B - (y0 + y1) / 2) * (.012 + .05 * np.abs(w) * dy * 4), 0); u, v = np.clip((A - x0) / (x1 - x0), 0, 1), np.clip((B - y0) / (y1 - y0), 0, 1); bump = puff * (16 * u * (1 - u) * v * (1 - v)) ** .35 * (1 + .35 * w); C = np.stack([A + ox, B + oy, z + .008 + bump - d + .012 * w * (d == 0)], -1); cloth(b, stuff, col, C, uv)
def curtain(b, at_, d, n, w, h, stuff, col, seed=0):      # hangs at one side of a window; d along the wall, n into the room
    t = np.linspace(0, 1, 26); z = np.linspace(0, 1, 9); f = .022 * np.sin(t * w * 95 + seed); C = np.asarray(at_, float) + np.einsum('i,k->ik', t * w, d)[:, None] + (f[:, None] * (.55 + .45 * z[None]))[..., None] * np.asarray(n) - (z * h)[None, :, None] * Z; cloth(b, stuff, col, C)
def sack(b, p, h=.62, w=.24, seed=0, col=(.62, .52, .36), full=None):      # a filled sack, tied, or open and full of something
    rs = np.random.RandomState(seed); n = 22; a = np.linspace(0, 2 * np.pi, n + 1); z = np.array([0, .02, .12, .3, .5, .68, .8, .86, .92, 1.]) if not full else np.array([0, .02, .12, .3, .5, .7, .82, .86, .84, .80]); q = np.array([.02, .8, 1., 1.06, 1.03, .92, .62, .24, .30, .42]) if not full else np.array([.02, .8, 1., 1.05, 1.02, .97, .96, 1.04, 1.0, .9]); A, T = np.meshgrid(a, np.arange(10), indexing='ij'); o = noise(np.stack([np.cos(A) * 2 + seed, np.sin(A) * 2, z[T] * 3], -1)) - .5; R_ = w * q[T] * (1 + .28 * o); C = np.stack([np.cos(A) * R_, np.sin(A) * R_ * .85, z[T] * h * (1 + .08 * o)], -1); C[-1] = C[0]; cloth(b, 'sack', col, C + np.asarray(p, float), 1., bool(full))
    if full: m = 90; e = rs.rand(m) * 6.28; k = np.sqrt(rs.rand(m)) * w * .9; b.stamp(full[0], SOFT, np.eye(3), np.c_[np.cos(e) * k, np.sin(e) * k * .85, h * .80 + (1 - k / w) * .06 + rs.rand(m) * .015] + np.asarray(p, float), np.full((m, 3), full[1]), tint(full[2], m, .3))
    else: b.tube('rope', np.asarray(p, float) + np.c_[np.cos(a) * w * .25, np.sin(a) * w * .21, np.full(n + 1, h * .86)], np.full(n + 1, .012), (.5, .4, .26), 5)
def herbs(b, p, h=.42, col=(.30, .36, .16), seed=0, head=None, n=70):      # a bundle hung up to dry, its stalks upwards; p: the string's upper end
    rs = np.random.RandomState(seed); p = np.asarray(p, float); b.tube('rope', [p, p - Z * .10], [.004, .004], (.5, .4, .26), 4); o = p - Z * .10; a = rs.rand(n) * 6.28; s = rs.uniform(.03, .13, n) * (h / .42); T = o + np.c_[np.cos(a) * s, np.sin(a) * s, -h * rs.uniform(.65, 1., n)]; F = o + np.c_[np.cos(a) * .012, np.sin(a) * .012, rs.uniform(0, .05, n)]; b.beam('herb', F, T, .004, .004, tint(np.asarray(col) * .8, n, .3)); m = n * 9; i = rs.randint(0, n, m); t = rs.uniform(.35, 1., m)[:, None]; P = F[i] + (T[i] - F[i]) * t; x = unit(rs.normal(size=(m, 3)) + [0, 0, -.8]); y = unit(np.cross(x, rs.normal(size=(m, 3)))); q = rs.uniform(.018, .036, (m, 1)); V = np.stack([P, P + x * q + y * q * .35, P + x * q * 2, P + x * q - y * q * .35], 1).reshape(-1, 3); k = np.arange(m)[:, None] * 4; b.tris('herb', V, np.concatenate([k + [0, 1, 2], k + [0, 2, 3], k + [0, 2, 1], k + [0, 3, 2]]), np.repeat(tint(col, m, .35), 4, 0), V[:, [2, 0]]); head is not None and b.stamp('herb', SOFT, np.eye(3), T, np.full((n, 3), .013), tint(head, n, .25)); b.tube('rope', o - Z * .015 + np.c_[np.cos(np.arange(9) * .785) * .02, np.sin(np.arange(9) * .785) * .02, np.zeros(9)], np.full(9, .005), (.5, .4, .26), 4)
def loaf(b, p, kind=0, turn=0.):      # 0 round, 1 long; scored on top
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 25), np.linspace(0, 1, 9), indexing='ij'); k = np.sin(v * np.pi / 2 * 1.06); L_, W_ = ((.13, .13), (.21, .075))[kind]; h = (.085, .07)[kind]; x = np.cos(u) * k * L_; y = np.sin(u) * k * W_; z = h * np.cos(v * np.pi / 2) ** .6; z = z - .010 * np.exp(-((np.abs((x if kind else (x + y) * .7) * 14 % 1 - .5)) / .10) ** 2) * (v < .75); C = np.stack([x, y, z], -1) @ rot(turn).T + np.asarray(p, float); cloth(b, 'crust', (.62, .38, .17), C, 1., False)
def cheese(b, p, r_=.17, h=.10, col=(.80, .60, .22), wedge=False): e = 2 * np.pi * (.82 if wedge else 1); a = np.linspace(0, e, 29); q = np.array([(0, 0), (.97, 0), (1, .08), (1, .92), (.97, 1), (0, 1)]); A, T = np.meshgrid(a, np.arange(6), indexing='ij'); C = np.stack([np.cos(A) * q[T, 0] * r_, np.sin(A) * q[T, 0] * r_, q[T, 1] * h], -1) + np.asarray(p, float); cloth(b, 'wax', col, C, 1., False); wedge and [b.tris('wax', np.asarray(p, float) + np.array([(0, 0, 0), (np.cos(t) * r_, np.sin(t) * r_, 0), (np.cos(t) * r_, np.sin(t) * r_, h), (0, 0, h)]), [[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]], (.88, .74, .40)) for t in (0, e)]
def pot(b, p, r_=.2, h=.24, stuff='forged', col=(.7, .7, .7), feet=True, soup=None):      # a cauldron
    p = np.asarray(p, float); lathe(b, stuff, [(.001, 0), (r_ * .6, .01), (r_ * .95, h * .25), (r_, h * .5), (r_ * .88, h * .85), (r_ * .82, h * .93), (r_ * .93, h), (r_ * .88, h), (r_ * .76, h * .9), (r_ * .85, h * .55)], col, 22, p); soup is not None and lathe(b, 'wax', [(.001, h * .72), (r_ * .85, h * .7)][::-1], soup, 18, p); feet and [b.beam('iron', p + [np.cos(a) * r_ * .7, np.sin(a) * r_ * .7, h * .12], p + [np.cos(a) * r_ * .85, np.sin(a) * r_ * .85, -.07], .025, .025, (.12, .11, .1)) for a in (.5, 2.6, 4.7)]; a = np.linspace(0, np.pi, 11); b.tube('iron', p + np.c_[np.cos(a) * r_ * .88, 0 * a, h * .92 + np.sin(a) * r_ * .9], np.full(11, .008), (.12, .11, .1), 5)
def roll(b, p, l, r_, stuff, col, a=0.):      # cloth on a roll
    d = np.array([np.cos(a), np.sin(a), 0]) * l / 2; p = np.asarray(p, float); t = np.linspace(0, 1, 2); b.tube(stuff, [p - d, p + d], [r_, r_], col, 16)
    for s in (-1, 1): n = unit(d) * s; e = np.cross(n, Z); w = np.arange(17) * np.pi / 8; V = np.vstack([[p + d * s], p + d * s + np.outer(np.cos(w), e) * r_ + np.outer(np.sin(w), Z) * r_]); F = np.array([[0, i, i + 1] for i in range(1, 17)]); b.tris(stuff, V, F, np.asarray(col) * .7, V[:, [0, 2]]); b.tris(stuff, V, F[:, ::-1], np.asarray(col) * .7, V[:, [0, 2]])
def fish(b, p, l=.3, a=0., col=(.42, .46, .48), M=None): t = np.linspace(0, 1, 9); w = np.array([.01, .5, .85, 1, .92, .7, .42, .2, .16]) * l * .13; A = np.linspace(0, 2 * np.pi, 13); C = np.stack([np.repeat((t * l - l / 2)[:, None], 13, 1), np.outer(w * .55, np.cos(A)), np.outer(w, np.sin(A))], -1); M = rot(a) @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]) if M is None else M; cloth(b, 'scale', col, C @ M.T + np.asarray(p, float), 1., False); V = np.array([(l * .48, 0, 0), (l * .64, 0, .09 * l * 2), (l * .60, 0, 0), (l * .64, 0, -.09 * l * 2)]) @ M.T + np.asarray(p, float); b.tris('scale', V, [[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]], np.asarray(col) * .7)
def letters(b, text, c, h, n=(0, -1., 0), stuff='brass', col=(1, 1, 1), t=.018, deep=.02):      # raised letters on a board, c: the middle of the line
    G = dict(A='0,0 .5,1 1,0;.2,.38 .8,.38', B='0,0 0,1 .7,1 .85,.88 .85,.64 .7,.53 0,.53;.7,.53 .95,.4 .95,.14 .75,0 0,0', C='1,.82 .75,1 .25,1 0,.75 0,.25 .25,0 .75,0 1,.18', D='0,0 0,1 .6,1 1,.7 1,.3 .6,0 0,0', E='.9,1 0,1 0,0 .9,0;0,.52 .7,.52', F='.9,1 0,1 0,0;0,.52 .7,.52', G='1,.82 .75,1 .25,1 0,.75 0,.25 .25,0 .75,0 1,.2 1,.45 .6,.45', H='0,0 0,1;1,0 1,1;0,.52 1,.52', I='.5,0 .5,1;.25,0 .75,0;.25,1 .75,1', K='0,0 0,1;.95,1 0,.42;.3,.6 1,0', L='0,1 0,0 .9,0', M='0,0 .1,1 .5,.35 .9,1 1,0', N='0,0 0,1 1,0 1,1', O='.25,0 0,.25 0,.75 .25,1 .75,1 1,.75 1,.25 .75,0 .25,0', P='0,0 0,1 .7,1 .95,.85 .95,.62 .7,.47 0,.47', R='0,0 0,1 .7,1 .95,.85 .95,.65 .7,.5 0,.5;.55,.5 1,0', S='.95,.85 .7,1 .25,1 .03,.82 .08,.62 .9,.4 .97,.18 .72,0 .22,0 0,.16', T='0,1 1,1;.5,1 .5,0', U='0,1 0,.25 .25,0 .75,0 1,.25 1,1', V='0,1 .5,0 1,1', W='0,1 .22,0 .5,.65 .78,0 1,1', Y='0,1 .5,.5 1,1;.5,.5 .5,0', X='0,0 1,1;0,1 1,0')
    n = np.asarray(n, float); d = np.cross(Z, n) * 1.; d = -d if 0 else d; w = h * .62; step = w + h * .24; wide = [step if e != ' ' else step * .55 for e in text]; u = -sum(wide) / 2 + h * .12
    for e, k in zip(text, wide):
        for q in G.get(e, '').split(';'):
            if q: P = np.array([[float(v) for v in o.split(',')] for o in q.split()]); W = np.asarray(c, float) + np.outer(u + P[:, 0] * w, d) + np.outer((P[:, 1] - .5) * h, Z) + n * deep / 2; e_ = unit(np.diff(W, axis=0)) * t * .4; b.beam(stuff, W[:-1] - e_, W[1:] + e_, t, deep, col, n)
        u += k

class Nha:
    """one house: b to look at, c to stand on, do: things that are models (name, x, y, z, turn, size, pitch, roll), den: lights (x, y, z, strength, reach, kind), lua: fires, cua: doors, khoi: chimneys that smoke, win: lit windows"""
    def __init__(s, name, L=9., W=6.): s.name = name; s.L, s.W, s.a, s.c = L, W, L / 2, W / 2; s.b, s.h = Body(), Body(); s.do, s.den, s.lua, s.cua, s.khoi, s.win, s.dat = [], [], [], [], [], [], []; s.ai, s.ci = s.a - .28, s.c - .28; s.A, s.C = s.a + .28, s.c + .28; s.Ai, s.Ci = s.A - .16, s.C - .16; s.z = 0.
    def hard(s, at_, half, M=None): s.h.box('go', at_, half, (.5, .5, .5), M)
    def put(s, key, x, y, z=0., a=0., k=1., pitch=0., roll=0., solid=None):
        s.do.append([key, float(x), float(y), float(z + s.z), float(a), float(k), float(pitch), float(roll)]); q = SIZE.get(key)
        if q is not None and not pitch and not roll:
            e = q * k; big = max(e[3] - e[0], e[4] - e[1]) > .42 and e[5] - e[2] > .3
            if big if solid is None else solid: m = rot(a) @ [(e[0] + e[3]) / 2, (e[1] + e[4]) / 2, 0]; s.dat.append([key, x + m[0], y + m[1], z + s.z, (e[3] - e[0]) / 2, (e[4] - e[1]) / 2, e[5], a]); s.hard((x + m[0], y + m[1], z + s.z + (e[2] + e[5]) / 2), ((e[3] - e[0]) / 2, (e[4] - e[1]) / 2, (e[5] - e[2]) / 2), rot(a))
        return s
    def on(s, key, side, u, z=0., k=1., off=0., up=False, turn=0.):      # its back against a wall: N the back wall, S the front one, E, O the gables
        ex, ey = (s.Ai, s.Ci) if up else (s.ai, s.ci); q = SIZE[key][4] * k + off; x, y, a = dict(N=(u, ey - q, 0.), S=(u, -ey + q, np.pi), E=(ex - q, u, -np.pi / 2), O=(-ex + q, u, np.pi / 2))[side]; return s.put(key, x, y, z + (F2 if up else 0), a + turn, k)
    def light(s, x, y, z, power=6., reach=4., kind='nen'): s.den.append([float(x), float(y), float(z + s.z), float(power), float(reach), kind])
    def candle(s, x, y, z, h=.14, lit=True, power=5., reach=3.8): candle(s.b, (x, y, z + s.z), h); lit and s.light(x, y, z + h + .10, power, reach)
    def lamp(s, x, y, z, k=.62, lit=True): s.put('vintage_oil_lamp', x, y, z, U(0, 6), k); lit and s.light(x, y, z + .52 * k + .04, 9., 5., 'den')
    def solid(s, x, y, w, d, h, a=0., name='own', z=0.): s.dat.append([name, x, y, z + s.z, w / 2, d / 2, h, a]); s.hard((x, y, z + s.z + h / 2), (w / 2, d / 2, h / 2), rot(a))
    # ---- walls ----
    def pane(s, at_, d, n, w, h, front, back, lit=True, shut=None, sill=.2, bars='timber'):
        """a window right through a wall: leaded glass, lit from within as seen outside, day as seen inside. front, back: how far the wall reaches out and in from the point given"""
        b = s.b; at_ = np.asarray(at_, float) + [0, 0, s.z]; M = np.stack([d, -n, Z], -1); mid, deep = (front - back) / 2, (front + back) / 2; b.box('pane', at_ + n * .005, (w / 2, .006, h / 2), (.62, .27, .08), M); b.box('daylight', at_ - n * .035, (w / 2, .006, h / 2), (.6, .7, .8), M)
        for k in (-1, 1): b.box(bars, at_ + d * k * (w / 2 + .02) + n * mid, (.035, deep, h / 2 + .05), tint(OAK, 1)[0], M); b.box(bars, at_ + Z * k * (h / 2 + .02) + n * mid, (w / 2 + .05, deep, .035), tint(OAK, 1)[0], M)
        for o in (.03, -.06): b.box('beam', at_ + n * o, (.018, .016, h / 2), OAK, M); b.box('beam', at_ + n * o, (w / 2, .016, .018), OAK, M)
        b.box(bars, at_ - Z * (h / 2 + .05) + n * (front + .06), (w / 2 + .12, .11, .03), tint(OAK * 1.05, 1)[0], M); b.box('board', at_ - Z * (h / 2 + .03) - n * (back + .05), (w / 2 + .10, .08, .022), tint(OAK * 1.3, 1)[0], M)
        if shut is not None:      # boarded shutters, opened flat against the wall
            for k in (-1, 1):
                o = at_ + d * k * (w * .75 + .10) + n * (front + .02 + sill * .0); m = 3; e = w / 2 / m
                for i in range(m): b.box('paint', o + d * (i - 1) * e, (e / 2 - .004, .014, h / 2 + .02 * U(.6, 1.2)), tint(shut, 1, .10)[0], M)
                for z in (-.32, .32): b.box('paint', o + Z * z * h + n * .024, (w / 4 - .01, .012, .035), np.asarray(shut) * .8, M); b.box('forged', o + Z * z * h - d * k * w * .16 + n * .04, (w * .12, .005, .014), (.7, .7, .7), M)
        lit and s.win.append([*(at_ + n * (front + .12)), *n[:2], w, h])
    def wall(s, p, q, z0, z1, holes, inner, icol, field=True, col=GREY, low=0.):
        """field stones outside, rubble and lime between, a skin of its own inside. holes (from, to, low, high)"""
        p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); d2 = (q - p) / l; d, n = np.array([*d2, 0]), np.array([d2[1], -d2[0], 0]); M = np.stack([d, -n, Z], -1); field and stones(s.b, p, q, z0 + s.z, z1 + s.z, [(a, e, lo + s.z, hi + s.z) for a, e, lo, hi in holes], col=col); w = lambda u, z, o: np.array([*(p + d2 * u), z + s.z]) + n * o
        for a, e, lo, hi in cut(l, z0, z1, holes): s.b.box('mortar', w((a + e) / 2, (lo + hi) / 2, -.12), ((e - a) / 2, .12, (hi - lo) / 2), (.23, .21, .185), M); s.hard(w((a + e) / 2, (lo + hi) / 2, -.05), ((e - a) / 2, .23, (hi - lo) / 2), M)
        for a, e, lo, hi in cut(l, low, z1, holes): s.b.box(inner, w((a + e) / 2, (lo + hi) / 2, -.26), ((e - a) / 2, .02, (hi - lo) / 2), icol, M)
        return w, d, n
    def frame(s, a, e, z0, z1, panes, inner, icol, soot=0., shut=None, dead=()):
        """an upper wall: posts, rails and braces filled with clay, a skin inside with the same posts showing. panes: bays with a window; dead: bays whose window is not seen inside"""
        b = s.b; z0, z1 = z0 + s.z, z1 + s.z; a, e = np.array(a, float), np.array(e, float); l = np.linalg.norm(e - a); d2 = (e - a) / l; d, n = np.array([*d2, 0]), np.array([d2[1], -d2[0], 0]); M = np.stack([d, -n, Z], -1); m = np.array([*(a + e) / 2, (z0 + z1) / 2]); h = z1 - z0; b.box('plaster', m - n * .06, [l / 2, .07, h / 2], PLASTER * U(.88, 1.04) * (1 - soot), M); b.box(inner, m - n * .145, [l / 2, .015, h / 2], icol, M); s.hard(m - n * .06 - [0, 0, 0], (l / 2, .10, h / 2), M); k = max(2, round(l / 1.35)); P = lambda u, z, o=.035: np.array([*(a + d2 * u), z]) + n * o; bay = l / k; c = lambda: tint(OAK * (1 - soot), 1)
        for i in range(k + 1): w = U(.15, .2); b.beam('timber', P(i * bay, z0), P(i * bay, z1), w, .13, c(), n, STONE, .05); b.beam('beam', P(i * bay, z0, -.16), P(i * bay, z1, -.16), w * .9, .07, tint(OAK, 1), n, STONE, .04)
        for z in (z0 + .08, z1 - .08): b.beam('timber', P(-.12, z), P(l + .12, z), .18, .15, c(), n, STONE, .05); b.beam('beam', P(.0, z, -.165), P(l, z, -.165), .15, .08, tint(OAK, 1), n, STONE, .04)
        for i in range(k):
            if i in panes: w = min(.72, bay * .56); s.pane(P(i * bay + bay / 2, (z0 + z1) / 2 + .10 - s.z, 0), d, n, w, h * .42, .07, .19 if i not in dead else .10, True, shut if bay > 1.2 else None); b.beam('timber', P(i * bay, z0 + h * .25 - .06), P((i + 1) * bay, z0 + h * .25 - .06), .1, .1, c(), n); continue
            if i in (0, k - 1): t = i == 0; b.beam('timber', P(i * bay + (.06 if t else bay - .06), z1 - .15), P(i * bay + (bay - .06 if t else .06), z0 + .15), .13, .1, c(), n, STONE, .05); b.beam('beam', P(i * bay + (.06 if t else bay - .06), z1 - .15, -.16), P(i * bay + (bay - .06 if t else .06), z0 + .15, -.16), .12, .06, tint(OAK, 1), n, STONE, .04)
            else: b.beam('timber', P(i * bay, z0 + h * .52), P((i + 1) * bay, z0 + h * .52), .12, .1, c(), n, STONE, .05)
    def door(s, x, y, a=0., leaf=0, wide=1., side=-1, out=.17, back=.30, plain=False, z=0., prompt=True):
        """a doorway in a wall whose outer side looks to -y (turned by a), its leaf swings inwards. side: -1 hinges on the left as one comes in; wide 1 or a pair (2)"""
        b, q = s.b, Body(); w = .5 if wide < 2 else .98; h = 2.08; mid, deep = (back - out) / 2, (back + out) / 2 + .02; z += s.z
        for k in (-1, 1): q.box('timber' if not plain else 'beam', (k * (w + .05), mid, h / 2), (.055, deep, h / 2 + .04), tint(OAK, 1)[0]); 
        q.box('timber' if not plain else 'beam', (0, mid, h + .06), (w + (.34 if not plain else .1), deep, .085), tint(OAK * .95, 1)[0])
        if not plain: q.box('stone', (0, -out + .10, -.07), (w + .12, .26, .075), GREY * .95); [q.box('forged', (k * (w + .2), -out - .012, h + .06), (.02, .006, .02), (.6, .6, .6)) for k in (-1, 1)]
        q.box('floorwood' if plain else 'stone', (0, back - .06, -.045), (w + .02, .20, .05), (.5, .5, .5) if plain else GREY); b.join(q, rot(a), (x, y, z)); M = rot(a)
        for e in ((side,) if wide < 2 else (-1, 1)):
            o = M @ [e * (w - .012), back - .05, .012]; s.cua.append([x + o[0], y + o[1], z + .012, a if e < 0 else a + np.pi, leaf, 1 if e < 0 else -1, bool(prompt and e == ((side,) if wide < 2 else (-1, 1))[0])])
    def steps(s, x, ground, a=0., y=None, w=.75, out=.17):      # stone steps from the sill down to the land there (metres under the floor)
        y = -s.c if y is None else y; q = max(1, int(np.ceil((-ground - .05) / .2))); M = rot(a)
        for i in range(q): t = -.02 - .19 * i; o = np.array([0, -out - .16 - .31 * i, 0]); H = (w + .10 * i, .20, .095 + (.25 if i == q - 1 else .1)); c = M @ o + [x, y, t - H[2] + s.z]; lay(s.b, [c + M @ [k * H[0] * .5, 0, 0] for k in (-1, 1)], (H[0] * .5 - .006, H[1], H[2]), M, .46, .03, .03, 'stone'); s.hard(c, H, M)
    # ---- the parts of a house ----
    def shell(s, roof='shingle', inner='lime', icol=(.86, .82, .74), floor='floorwood', fcol=(.5, .5, .5), up='floorwood', dx=0., front=(2.2,), back=(2.2,), gable=(-.6,), S=1, drop=.3, shut=(.20, .30, .24), holes=((.3, .4), (.7, .45)), stair=True, two=False, soot=0., leaf=0, storeys=2, rich=0, land=-.3, hy=-.25, dormer=False, hw=1.9, kind=0, smoke=False, scol=GREY, plan=None, lamp_=True):
        b = s.b; a, c = s.a, s.c; s.S, s.dx, s.hy, s.hw = S, dx, hy, hw; base = -drop - .35; cor = [(-a, -c), (a, -c), (a, c), (-a, c)]; w = .5 if not two else .98; h = .82
        gaps = [[(a + dx - w - .08, a + dx + w + .08, 0., 2.16)] + [(a + x - .39, a + x + .39, .98, 1.86) for x in front], [], [(a - x - .37, a - x + .37, 1.25, 1.97) for x in back], []]; k = 3 if S > 0 else 1; gaps[k] = [((c - y if k == 3 else c + y) - .37, (c - y if k == 3 else c + y) + .37, 1.02, 1.82) for y in gable]
        for k in range(4):
            W_, d, n = s.wall(cor[k], cor[(k + 1) % 4], base, H1, gaps[k], inner, icol, col=scol)
            for g in gaps[k]:
                if g[2] > .5: s.pane(W_((g[0] + g[1]) / 2, (g[2] + g[3]) / 2, 0) - [0, 0, s.z], d, n, g[1] - g[0] - .08, g[3] - g[2] - .08, .20, .30, True, shut if k == 0 else None); W2 = W_((g[0] + g[1]) / 2, g[3] + .09, .06); b.box('timber', W2, ((g[1] - g[0]) / 2 + .16, .16, .075), tint(OAK, 1)[0], np.stack([d, -n, Z], -1))
        for u in cor: q = np.array(u) * (1 + .0); [lay(b, [(q[0] - np.sign(q[0]) * (.12 if i % 2 else .02), q[1] - np.sign(q[1]) * (.02 if i % 2 else .12), base + .15 + i * .3 + s.z)], ((.19, .33) if i % 2 == 0 else (.33, .19)) + (.147,), None, .5, .03, .02, 'stone') for i in range(int((H1 - base) / .3))]      # corner stones
        s.door(dx, -c, 0., leaf, 2 if two else 1); s.steps(dx, land, w=.75 if not two else 1.25); s.floor(floor, fcol); s.hard((0, 0, -.1 + s.z), (a - .1, c - .1, .1))
        if lamp_: s.outlamp(dx + (.95 if not two else 1.45), -c - .17)
        if storeys == 1: s.top(roof, H1, a, c, holes, inner, icol, soot, shut, gable_pane=True, ow=.45); s.hearth(kind, hw, hy, smoke); return s
        z0, z1 = H1 + .04, H1 + .04 + UP; A, C = s.A, s.C; n = int(round(2 * a / 1.05))
        if stair: s.stairs(up, fcol)
        else: slab(b, up, [(-A + .05, A - .05, -C + .05, C - .05)], H1 + s.z, F2 + s.z, fcol, 'board', OAK * 1.2); s.hard((0, 0, (H1 + F2) / 2 + s.z), (A - .05, C - .05, .06))
        ox = getattr(s, 'gap', None)
        for x in np.linspace(-a + .12, a - .12, n + 1): y1 = C + .1 if not ox or not (ox[0] - .05 < x < ox[1] + .05) else ox[2]; b.beam('timber', [x, -C - .1, H1 - .07 + s.z], [x, y1, H1 - .07 + s.z], .15, .17, OAK * .95, shape=STONE, wob=.05); y1 < C and b.beam('timber', [x, c - .2, H1 - .07 + s.z], [x, C + .1, H1 - .07 + s.z], .15, .17, OAK * .95, shape=STONE, wob=.05)
        for y in (-c, c): b.beam('timber', [-A - .1, y, H1 - .05 + s.z], [A + .1, y, H1 - .05 + s.z], .2, .16, OAK * .9, shape=STONE, wob=.05)
        if s.W > 7.5: b.beam('beam', [-a + .2, 0, H1 - .24 + s.z], [a - .2, 0, H1 - .24 + s.z], .24, .22, OAK * .9, shape=STONE, wob=.03); [s.post(x, 0) for x in (plan or (-a * .42, a * .42))]
        cu = [(-A, -C), (A, -C), (A, C), (-A, C)]
        for k in range(4): l = 2 * (A if k % 2 == 0 else C); m = max(2, round(l / 1.35)); hot = k == (1 if S > 0 else 3); s.frame(cu[k], cu[(k + 1) % 4], z0, z1, ((1, m - 2) if m > 4 else (1,)) if k % 2 == 0 else (() if hot else (m // 2,)), inner, icol, soot * khoi.R.rand(), shut)
        s.top(roof, z1, A, C, holes, inner, icol, soot, shut); s.hearth(kind, hw, hy, smoke)
        for x in np.linspace(-A * .62, A * .62, 3 if A < 6 else 5): b.beam('beam', [x, -C + .1, z1 + s.z - .02], [x, C - .1, z1 + s.z - .02], .16, .18, OAK, shape=STONE, wob=.05)
        return s
    def post(s, x, y, h=H1 - .3, z=0.): s.b.beam('beam', [x, y, z + s.z], [x, y, z + h + s.z], .2, .2, OAK * .95, X, STONE, .04); [s.b.beam('beam', [x + k * .55, y, z + h + s.z - .02], [x, y, z + h - .55 + s.z], .1, .1, OAK) for k in (-1, 1)]; s.b.box('stone', (x, y, z + .06 + s.z), (.17, .17, .06), GREY); s.dat.append(['post', x, y, z + s.z, .12, .12, h, 0.]); s.hard((x, y, z + s.z + h / 2), (.11, .11, h / 2))
    def floor(s, stuff, col, along='x'): slab(s.b, stuff, [(-s.a + .2, s.a - .2, -s.c + .2, s.c - .2)], -.08 + s.z, s.z, col, along=along)
    def outlamp(s, x, y, z=2.0): s.b.beam('forged', [x, y, z + .32 + s.z], [x, y - .34, z + .32 + s.z], .025, .025, (.6, .6, .6)); s.b.beam('forged', [x, y, z + .02 + s.z], [x, y - .26, z + .30 + s.z], .018, .018, (.6, .6, .6)); s.b.tube('iron', [[x, y - .31, z + .32 + s.z], [x, y - .31, z + .24 + s.z]], [.006, .006], (.1, .1, .1), 5); s.do.append(['lantern', x, y - .31, z - .26 + s.z, U(0, 3), 1.05, 0., 0.]); s.light(x, y - .36, z + .0, 11., 7.5, 'ngoai')
    def stairs(s, stuff, fcol, x0=None, w=.95, dir_=None, wall=True):
        """thirteen steps along the back wall, away from the hearth; the upper floor with its opening and a rail about it"""
        b = s.b; S = s.S; d = -S if dir_ is None else dir_; n = 13; t = .25; x0 = S * .55 if x0 is None else x0; y1 = s.ci - .01; y0 = y1 - w; ym = (y0 + y1) / 2; rise = F2 / n; z = s.z; s.st = (x0, d, y0, y1, n * t)
        for i in range(n - 1): x = x0 + d * (i + .5) * t; b.box('board', (x + d * .0, ym, (i + 1) * rise - .022 + z), (t / 2 + .015, w / 2, .022), tint(OAK * 1.35, 1, .15)[0]); b.box('board', (x - d * t / 2 + d * .01, ym, (i + .5) * rise - .02 + z), (.009, w / 2 - .02, rise / 2 - .01), tint(OAK * .9, 1)[0])
        e0, e1 = np.array([x0 - d * .02, 0, -.0 + z]), np.array([x0 + d * (n - .0) * t, 0, F2 - .02 + z]); up = unit(np.cross(e1 - e0, Y) * -d); up = up if up[2] > 0 else -up
        for y in (y0 + .03, y1 - .03): b.beam('beam', e0 + [0, y, .0] + up * -.08, e1 + [0, y, 0] + up * -.08, .05, .28, OAK * .95, up)
        g = [x0 + d * .62, x0 + d * (n - .5) * t]; g = [min(g), max(g)]; s.gap = (g[0], g[1], y0 - .04); A, C = s.A - .05, s.C - .05; slab(b, stuff, [(-A, A, -C, y0 - .04), (-A, g[0], y0 - .04, C), (g[1], A, y0 - .04, C), (g[0], g[1], y1 + .02, C)], H1 + z, F2 + z, fcol, 'board', OAK * 1.2)
        for q in ((-A, A, -C, y0 - .04), (-A, g[0], y0 - .04, C), (g[1], A, y0 - .04, C), (g[0], g[1], y1 + .02, C)): s.hard(((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, (H1 + F2) / 2 + z), ((q[1] - q[0]) / 2, (q[3] - q[2]) / 2, (F2 - H1) / 2))
        L_ = np.hypot(n * t, F2); ex = unit(np.array([d * n * t, 0, F2])); nn = np.cross(ex, Y); nn = nn if nn[2] > 0 else -nn; mid = np.array([x0 + d * n * t / 2, ym, F2 / 2 + z]); s.hard(mid - nn * .06, (L_ / 2, w / 2, .06), np.stack([ex, np.cross(nn, ex), nn], -1)); q = np.array([x0 + d * n * t, ym, F2 - .06 + z])
        for i in (1, 5, 9, 12): x = x0 + d * (i + .5) * t; h = (i + 1) * rise; b.beam('beam', [x, y0 + .03, h + z], [x, y0 + .03, h + .92 + z], .055, .055, OAK * 1.1, X)
        b.beam('beam', [x0 + d * 1.3 * t, y0 + .03, 2 * rise + .88 + z], [x0 + d * 12.7 * t, y0 + .03, 13 * rise + .90 + z], .06, .07, OAK * 1.15, up); a_, b_ = (g[0], g[1]); near = g[0] if d > 0 else g[1]
        for x in np.linspace(a_ + .03, b_ - .03, 9): b.beam('beam', [x, y0 - .09, F2 + z], [x, y0 - .09, F2 + .9 + z], .045, .045, OAK * 1.1, X)
        b.beam('beam', [a_ - .03, y0 - .09, F2 + .92 + z], [b_ + .03, y0 - .09, F2 + .92 + z], .07, .06, OAK * 1.15); [b.beam('beam', [near - d * .05, y, F2 + z], [near - d * .05, y, F2 + .9 + z], .045, .045, OAK * 1.1, X) for y in np.linspace(y0 - .05, y1 - .05, 5)]; b.beam('beam', [near - d * .05, y0 - .09, F2 + .92 + z], [near - d * .05, y1, F2 + .92 + z], .07, .06, OAK * 1.15); s.hard(((a_ + b_) / 2, y0 - .09, F2 + .47 + z), ((b_ - a_) / 2, .03, .47)); s.hard((near - d * .05, ym, F2 + .47 + z), (.03, w / 2, .47)); x = x0 + d * (.62 + (n - .5) * t) / 2; s.dat.append(['stair', x0 + d * n * t / 2 + d * .3, ym, z, n * t / 2 - .3, w / 2, 2.2, 0.])
    def top(s, kind, z1, A, C, holes, inner, icol, soot, shut, gable_pane=True, ow=.42, back=True):
        """gables, rafters, thatch or shakes; what was torn open is closed with wide boards, nailed on in a hurry"""
        b = s.b; z1 = z1 + s.z; rise = C * 1.08; zr = z1 + rise; s.zr = zr; S = s.S
        for e in (-1, 1):
            x = e * A; V = np.array([[x, -C, z1 - .05], [x, C, z1 - .05], [x, 0, zr]]); F = [[0, 1, 2]] if e > 0 else [[0, 2, 1]]; b.tris('plaster', V, F, PLASTER * .95 * (1 - soot), V[:, 1:]); W_ = V - [e * .16, 0, 0]; b.tris(inner, W_, [F[0][::-1]], icol, W_[:, 1:]); u = [e, 0, 0]
            for o, st, th in ((x + e * .035, 'timber', .12), (x - e * .17, 'beam', .07)):
                for p, q in (((0, z1), (0, zr - .1)), ((-C * .5, z1 + rise * .5), (C * .5, z1 + rise * .5)), ((-C * .5, z1), (0, z1 + rise * .5)), ((C * .5, z1), (0, z1 + rise * .5)), ((-C, z1), (0, zr)), ((C, z1), (0, zr))): b.beam(st, [o, *p], [o, *q], .15, th, tint(OAK, 1), u, STONE, .05)
            if gable_pane and e != S: s.pane((x, C * .26, z1 + rise * .24 - s.z), np.array([0, e, 0.]), np.array(u, float), .5, .55, .09, .19, True, None)
            M = np.array([[0, e, 0.], [-e, 0, 0.], [0, 0, 1.]]).T; s.h.tris('go', np.vstack([V, W_]), [[0, 1, 2], [0, 2, 1], [3, 4, 5], [3, 5, 4]], (.5, .5, .5))
        ex = .4; run = C + ow; sl = np.hypot(run, run * 1.08); zt = zr + .12; lr = 2 * (A + ex); H = [(q[0] * lr, q[1] * sl, 1. + .35 * khoi.R.rand(), .8 + .3 * khoi.R.rand()) for q in holes]; s.roof = (zt, lr, sl)
        for sd in (-1, 1):
            dn = unit(np.array([0, sd * 1., -1.08])); xx = np.array([-sd * 1., 0, 0]); tp = np.array([sd * lr / 2, 0, zt]); own = H if sd < 0 else ([(lr * .55, sl * .45, .7, .7)] if back and holes else []); slope(b, tp, xx, dn, lr, sl, own, kind); n = np.cross(xx, -dn); M = np.stack([xx, -dn, n], -1); b.box('board', tp + xx * lr / 2 + dn * (sl / 2 - .03) + n * .012, (lr / 2 - .03, sl / 2 - .04, .009), OAK * 1.15, M); s.hard(tp + xx * lr / 2 + dn * sl / 2 + n * .05, (lr / 2, sl / 2, .07), M)
            [s.patch(tp, xx, dn, n, q, kind) for q in own]
        if kind == 'shingle':
            for sd in (-1, 1): d = unit(np.array([0, sd, -1.08])); b.stamp('plank', BOX, np.stack([X * -sd, d, np.cross(X * -sd, d)], -1), [0, 0, zt + .13] + d * .12, [lr / 2, .14, .02], OAK * .8)
        else:
            b.tube('thatch', np.c_[np.linspace(-lr / 2 - .22, lr / 2 + .22, 30), .03 * (khoi.R.rand(30) - .5), zt + .16 + .05 * khoi.R.rand(30)], np.full(30, .27), [.42, .33, .2], 12)
            for x in np.arange(-lr / 2 + .3, lr / 2, .95):
                for sd in (-1, 1): d = unit(np.array([0, sd, -1.08])); q = np.array([x + .05 * sd, 0, zt + .42]); b.beam('timber', q - d * .38, q + d * 1.0, .06, .06, OAK * .8, shape=STONE, wob=.2)
        for sd in (-1, 1):      # boards along the gables' edges
            d = unit(np.array([0, sd, -1.08])); [b.beam('timber', [e * (lr / 2 - .02), 0, zt - .02], np.array([e * (lr / 2 - .02), 0, zt - .02]) + d * sl, .05, .2, OAK * .85, np.cross(d, X) * (1 if np.cross(d, X)[2] > 0 else -1)) for e in (-1, 1)]
    def patch(s, tp, x, dn, n, hole, kind):
        """wide boards over a torn place, crooked, overlapping like clapboards, held by laths; more of them nailed under the rafters"""
        b = s.b; R = khoi.R; u0, v0, ru, rv = hole; lift = .37 if kind == 'thatch' else .15; at_ = lambda u, v, h: tp + x * u + dn * v + n * h; v = v0 - rv * 1.25; k = 0; ends = []
        while v < v0 + rv * 1.25:
            w = R.uniform(.24, .38); l = ru * 1.42 * R.uniform(.88, 1.12); g = R.normal(0, .025) + (R.rand() < .15) * R.normal(0, .06); o = u0 + R.normal(0, .10); e = np.cos(g) * x + np.sin(g) * dn; t = unit(dn * 1. + n * .10); t = unit(t - e * (t @ e)); m = np.cross(e, -t); b.box('patch', at_(o, v + w / 2, lift + .015 * (k % 2)), (l, w / 2 + .03, .017), tint(np.array([.46, .37, .26]), 1, .35)[0], np.stack([e, -t, m], -1)); [nails(b, at_(o + a * l, v + w / 2 + c, lift + .015 * (k % 2) + .018) , n) for a in (-.93, -.90, .9, .94) for c in (-.07, .07)]; v += w * .93; k += 1
        for a in (-.72, .02, .75): o = u0 + a * ru + R.normal(0, .05); g = R.normal(0, .05); b.beam('patch', at_(o, v0 - rv * 1.32, lift + .05), at_(o + g, v0 + rv * 1.3, lift + .05), .13, .032, tint(np.array([.40, .31, .21]), 1, .3), n); nails(b, [at_(o + g * t, v0 + rv * (t * 2.4 - 1.2), lift + .068) for t in np.linspace(.04, .96, 7)], n, .012)
        for i in range(4): o = v0 - rv * .8 + i * rv * .55; b.beam('patch', at_(u0 - ru * U(.8, 1.1), o + U(-.1, .1), -.185), at_(u0 + ru * U(.8, 1.1), o + U(-.1, .1), -.185), U(.18, .28), .025, tint(np.array([.5, .40, .28]), 1, .3), n)
    def stack(s, x, y, z0, z1, wx, wy, stuff='stone', smoke=False):
        b = s.b; z0, z1 = z0 + s.z, z1 + s.z
        for a, e in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): stones(b, (x + a[0] * wx, y + a[1] * wy), (x + e[0] * wx, y + e[1] * wy), z0, z1, size=.34, deep=.12, col=GREY * .92)
        b.box('mortar', [x, y, (z0 + z1) / 2 - .05], [wx - .02, wy - .02, (z1 - z0) / 2 - .05], (.20, .185, .165)); s.hard((x, y, (z0 + z1) / 2), (wx + .08, wy + .08, (z1 - z0) / 2))
        for k in (-1, 1): b.beam('stone', [x - wx - .12, y + k * wy, z1 + .05], [x + wx + .12, y + k * wy, z1 + .05], .24, .13, GREY * .8, shape=STONE, wob=.1); b.beam('stone', [x + k * wx, y - wy, z1 + .05], [x + k * wx, y + wy, z1 + .05], .24, .13, GREY * .8, shape=STONE, wob=.1)
        lathe(b, 'brickpot', [(.17, 0), (.15, .08), (.14, .40), (.165, .44), (.165, .48), (.12, .48), (.11, .1)], (.55, .30, .20), 14, (x, y, z1)); smoke and s.khoi.append([x, y, z1 + .5])
    def hearth(s, kind=0, w=1.9, y=0., smoke=False, S=None, lit=True, cook=True, tall=None, x=None):
        """fire place against a gable, its chimney right up through the roof. kind 0 brick with an oak beam, 1 field stones, 2 lime plastered hood"""
        b = s.b; S = s.S if S is None else S; q = Body(); dp = .74; ow, oh = w * .31, .98; col = GREY * .95; T = lambda u, d, z: (rot(-S * np.pi / 2) @ np.array([u, -d, 0])) + [S * s.ai if x is None else x, y, z + s.z]      # its own frame: the wall at y = 0, the room at -y
        if kind == 1:
            for e in (-1, 1): stones(q, (e * w / 2 if e < 0 else ow, -dp), (-ow if e < 0 else w / 2, -dp), 0, 1.25, size=.34, deep=.13, col=col); stones(q, (e * (w / 2), -dp if e > 0 else 0), (e * w / 2, 0 if e > 0 else -dp), 0, 1.25, size=.36, deep=.13, col=col); q.box('mortar', (e * (w / 2 + ow) / 2, -dp / 2, .62), ((w / 2 - ow) / 2, dp / 2, .62), (.22, .20, .18))
            stones(q, (-w / 2, -dp), (w / 2, -dp), 1.22, H1 - .02, size=.4, deep=.12, col=col); [stones(q, (e * (w / 2 - .02), -dp if e > 0 else 0), (e * (w / 2 - .02), 0 if e > 0 else -dp), 1.25, H1 - .02, size=.4, deep=.12, col=col) for e in (-1, 1)]; q.box('mortar', (0, -dp / 2, (1.2 + H1) / 2), (w / 2, dp / 2, (H1 - 1.2) / 2), (.22, .20, .18))
        else:
            st, cl = ('brick', (.62, .55, .50)) if kind == 0 else ('lime', (.84, .80, .72)); [q.box(st, (e * (w / 2 + ow) / 2, -dp / 2, .6), ((w / 2 - ow) / 2, dp / 2, .6), cl) for e in (-1, 1)]; n = 7; zz = np.linspace(1.2, H1, n + 1); [q.box(st, (0, -dp / 2 * (1 - .28 * i / n), (zz[i] + zz[i + 1]) / 2), (w / 2 * (1 - .34 * i / n), dp / 2 * (1 - .28 * i / n), (zz[1] - zz[0]) / 2 + .002), cl) for i in range(n)] if kind == 2 else q.box(st, (0, -dp / 2 * .9, (1.2 + H1) / 2), (w / 2 * .94, dp / 2 * .9, (H1 - 1.2) / 2), cl); lay(q, [(e * (ow + .06), -dp + .02, z) for e in (-1, 1) for z in np.arange(.13, 1.1, .25)], (.10, .06, .12), None, .48, .02, .01, 'stone')
        q.box('soot', (0, -.05, oh / 2 + .1), (ow, .04, oh / 2 + .12), (.05, .045, .04)); [q.box('soot', (e * ow, -dp / 2, oh / 2), (.012, dp / 2 - .02, oh / 2 + .02), (.06, .05, .045)) for e in (-1, 1)]; q.box('soot', (0, -dp / 2, 1.16), (ow, dp / 2 - .03, .04), (.03, .028, .025)); q.beam('beam', (-w / 2 - .14, -dp + .02, 1.16), (w / 2 + .14, -dp + .02, 1.16), .26, .22, OAK * .85, shape=STONE, wob=.04); q.box('beam', (0, -dp - .02, 1.30), (w / 2 + .2, .19, .03), OAK * 1.1)
        n = 8; lay(q, [((i + .5) * (w + .3) / n - (w + .3) / 2, -dp - .02 - .22, .015) for i in range(n)], ((w + .3) / n / 2 - .006, .26, .05), None, .42, .02, .02, 'stone'); q.box('soot', (0, -dp / 2, .03), (ow, dp / 2, .035), (.10, .09, .08)); [q.beam('forged', (e * .24, -dp + .08, .09), (e * .24, -.12, .09), .03, .03, (.6, .6, .6)) for e in (-1, 1)]; [q.beam('forged', (e * .24, -dp + .08, .05), (e * .24, -dp + .08, .33), .03, .03, (.6, .6, .6)) for e in (-1, 1)]; rs = np.random.RandomState(int(abs(y * 77) + w * 100 + s.L * 10))
        [pole(q, (-.36 + .04 * i, -.22 - .10 * (i % 3), .13 + .085 * (i // 3) + rs.rand() * .02), (.36 - .05 * i, -.26 - .10 * (i % 3) + rs.normal() * .05, .14 + .085 * (i // 3) + rs.rand() * .03), .052, (.13, .085, .06), n=9, seed=i, stuff='charwood') for i in range(5)]; coals(q, (0, -.32, .07), .30, 46, 3 + int(w * 10), .045)
        if cook: q.beam('forged', (-ow + .05, -.10, .1), (-ow + .05, -.10, oh - .02), .035, .035, (.6, .6, .6), X); q.beam('forged', (-ow + .05, -.10, oh - .1), (.04, -.42, oh - .1), .028, .035, (.6, .6, .6)); q.beam('forged', (-ow + .05, -.10, oh - .35), (-ow * .5, -.24, oh - .1), .018, .02, (.6, .6, .6)); q.tube('iron', [(0, -.40, oh - .1), (0, -.40, oh - .2)], [.007, .007], (.1, .1, .1), 5); pot(q, (0, -.40, .46), .155, .20, soup=(.45, .24, .10))
        b.join(q, rot(-S * np.pi / 2), T(0, 0, 0)); s.HE = T; s.hw = w; p = T(0, .31, .0); lit and (s.lua.append([*(p + [0, 0, .12]), .46]), s.den.append([*(T(0, .62, .55)), 34., 8.5, 'lo'])); m = T(0, dp / 2, H1 / 2); s.hard(m, (dp / 2 + .03, w / 2 + .05, H1 / 2)); s.dat.append(['hearth', m[0], m[1], s.z, dp / 2 + .05, w / 2 + .08, H1, 0.])
        if tall == 0: return s      # its flue goes out through the wall, to a chimney that stands outside
        top_ = (s.zr - s.z + .75) if tall is None else tall; xs = S * (s.ai - .47) if x is None else x - S * .47; wy = .46; X1 = S * (s.Ai - .0); cx = (S * (s.ai - .92) + X1) / 2 if x is None else xs; s.stack(cx, y, H1 - .02, F2 + UP + 1.2 if top_ > 6 else H1 + .5, abs(X1 - S * (s.ai - .92)) / 2 if x is None else .46, wy); s.stack(cx, y, F2 + UP + 1.1 if top_ > 6 else H1 + .4, top_, .44, .42, smoke=smoke); s.dat.append(['stack', cx, y, F2 + s.z, .6, .56, 3., 0.]); return s
