"""Inside Crowspire: the great church (piers, arches, ribbed vaults, floor, throne of the Crow Knight) and the two houses beside it. The church's own axes: x across, y from the door (0) to the apse (47), z = 0 its floor; a side bay as qua.nave_bay (x along, wall of the aisle at y = 0, of the nave at 5.4, the middle of the nave at 11)."""
import numpy as np
import khoi
from khoi import Body, unit
import qua as Q
from qua import lay, beam, panel, ring_, bow, paving, fill, limb, wick, crow, plate, crown, arch, at
from rung import rot, pole, put_rock, smooth, mix
SPR, TOP_, WOOD = 14., 20.7, (.30, .21, .14)
prof = lambda t, k=.55: np.sqrt(np.clip(1 - ((np.clip(np.abs(t), 0, 1) + k) / (1 + k)) ** 2, 0, None)) / np.sqrt(1 - (k / (1 + k)) ** 2)      # a pointed arch: 1 in the middle, 0 at the foot
def web(b, P, col=.47, down=True, bands=None):      # a sheet of stone over a grid of points (n, m, 3), seen from below
    n, m = P.shape[:2]; i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'); k = (i * m + j).ravel(); F = np.vstack([np.c_[k, k + 1, k + m + 1], np.c_[k, k + m + 1, k + m]]); V = P.reshape(-1, 3); nz = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2].sum(); F = F if (nz < 0) == down else F[:, ::-1]
    c = np.full(len(V), col) if bands is None else col * (.90 + .16 * Q.at(*[np.sin(q * 127.1) * .5 + .5 for q in np.floor(bands.ravel() * 9)])); b.tris('gothic', V, F, c[:, None] * np.array([1.03, 1., .95]), V[:, :2], smooth=True); return b
def rib(b, P, w=.24, h=.30, col=.52): P = np.asarray(P, float); beam(b, P[:-1], P[1:], w, h, col=col); beam(b, P[:-1] - [0, 0, h * .55], P[1:] - [0, 0, h * .55], w * .5, h * .5, col=col); return b
def vault(b, x0, x1, y0, y1, spring, top, half=None, n=33):
    """a cross vault over x0..x1, y0..y1. half: only up to the middle in y (the other bay brings the rest)"""
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, (y0 + y1) / 2 if half else y1, n // 2 + 1 if half else n), indexing='ij'); u, v = 2 * (X - x0) / (x1 - x0) - 1, 2 * (Y - y0) / (y1 - y0) - 1; z = lambda u, v: spring + (top - spring) * np.maximum(prof(u), prof(v)); web(b, np.stack([X, Y, z(u, v)], -1), bands=np.where(prof(u) > prof(v), v, u + 5)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; t = np.linspace(0, 1, 15); e = 1 if half else 2
    for sx in (-1, 1):
        for sy in (-1, 1)[:e]: rib(b, np.c_[cx + sx * (1 - t) * (x1 - x0) / 2, cy + sy * (1 - t) * (y1 - y0) / 2, spring + (top - spring) * prof(1 - t) - .10])
    for x in (x0, x1): s = np.linspace(-1, 0 if half else 1, 15 if half else 27); rib(b, np.c_[np.full(len(s), x), cy + s * (y1 - y0) / 2, spring + (top - spring) * prof(s) - .12], .42, .36, .5)
    rib(b, [(x0, cy, top - .06), (x1, cy, top - .06)], .16, .18); half or rib(b, [(cx, y0, top - .06), (cx, y1, top - .06)], .16, .18); lay(b, [(cx, cy, top - .24)], (.34, .34, .16), rot(.78), .56); lay(b, [(cx, cy, top - .42)], (.2, .2, .1), col=.56); return b
def pier(b, x, y, top=SPR, low=6.3, r=.52, wall=None):
    """a bundle of shafts on a stepped foot; the shafts of the nave's side go on up to the vault. wall: the way towards the nave (angle)"""
    M = rot(.39); [lay(b, [(x, y, z)], (w, w, h), q, c) for z, w, h, c in ((.16, r + .34, .17, .44), (.42, r + .24, .1, .5), (.62, r + .14, .1, .47)) for q in (np.eye(3), rot(.785))]; n = 14; e = np.linspace(.7, low, n + 1)
    for k in range(n): [lay(b, [(x, y, (e[k] + e[k + 1]) / 2)], (r * .8, r * .8, (e[k + 1] - e[k]) / 2 * .99), rot(a), .42 + .03 * (k % 3), vary=.1) for a in (0, .785)]
    for i in range(8):
        a = i * np.pi / 4 + .39; c = np.array([x + np.cos(a) * r * 1.02, y + np.sin(a) * r * 1.02]); up = wall is not None and np.cos(a - wall) > .6; z = top if up else low; limb(b, 'gothic', [(*c, .7), (*c, 1.2), (*c, z * .5), (*c, z - .1)], [.13] * 4, 9, (.50, .49, .46), .01); [lay(b, [(*c, q)], (.17, .17, .07), rot(a), .54) for q in ((.78, 3.4, z - .1) if not up else (.78, 3.4, low, 10., z - .1))]
    for z, w, h in ((low - .28, r + .10, .1), (low - .1, r + .24, .12), (low + .1, r + .34, .1)): [lay(b, [(x, y, z)], (w, w, h), q, .52) for q in (np.eye(3), rot(.785))]
    for i in range(12): a = i * np.pi / 6; p = np.array([x + np.cos(a) * (r + .16), y + np.sin(a) * (r + .16), low - .42]); beam(b, p, p + [np.cos(a) * .16, np.sin(a) * .16, .28], .14, .07, up=(-np.sin(a), np.cos(a), 0), col=.52)      # leaves of the capital
    return b
def sconce(b, at_, a, n=3):      # an iron arm with candles on a wall; a: the way it looks
    p = np.asarray(at_, float); o = np.array([np.cos(a), np.sin(a), 0]); s = np.array([-o[1], o[0], 0]); b.beam('forged', p, p + o * .42, .035, .05, (.1, .1, .1)); b.beam('forged', p - [0, 0, .28], p + o * .34, .03, .03, (.1, .1, .1)); b.beam('forged', p + o * .42 - s * .3, p + o * .42 + s * .3, .05, .03, (.1, .1, .1))
    for i in range(n): c = p + o * .42 + s * (i - (n - 1) / 2) * .28; wax(b, c, .16 + .05 * (i % 2))
def wax(b, c, h, r=.035): c = np.asarray(c, float); limb(b, 'wax', [c, c + [0, 0, h * .5], c + [0, 0, h]], [r * 1.12, r, r * .97], 14, (.74, .68, .56), .08, end=True); wick(b, c + [0, 0, h], r)
def bay():      # one side bay: the pier at its near end, the arch to the aisle, a blind gallery, the vault of the aisle and half the nave's
    b = Body(); L = 5.5; pier(b, 0, 5.7, low=5.6, wall=np.pi / 2); w = panel(L, 5.6, 12.7, [(L / 2, 2.1, 0, 5.7)], y=5.4, b=b, seed=31)
    for y, s in ((5.36, 1), (6.04, -1)): ring_(b, L / 2, 2.1, 0, 5.7, y if s > 0 else y - .5, n=15, big=.36, out=.04)
    for z in (9.6, 12.5): m, l = fill(0, L, np.random.RandomState(2), .8, 1.3); lay(b, np.c_[m, np.full(len(m), 6.08), np.full(len(m), z)], np.c_[l * .99, np.full(len(m), .16), np.full(len(m), .1)], col=.52)
    for i in range(5):      # the blind gallery
        c = .9 + i * .92; q = bow(.34, 11.3, 5); P = np.c_[q[:, 0] + c, np.full(len(q), 6.06), q[:, 1]]; beam(b, P[:-1], P[1:], .1, .14, up=(0, 1, 0), col=.52); [lay(b, [(c + s * .36, 6.08, 10.5)], (.055, .07, .8), col=.52) for s in (-1, 1)]
    vault(b, 0, L, .6, 5.35, 5.8, 9.3); vault(b, 0, L, 5.9, 16.1, SPR, TOP_, half=True); lay(b, [(0, .75, z) for z in np.arange(.3, 5.7, .6)], (.26, .22, .29), col=.46); lay(b, [(0, .75, 5.85)], (.34, .3, .1), col=.53); sconce(b, (0, 6.42, 3.2), np.pi / 2); return b
def cross_way():      # under the great tower: four high arches, a wide vault; its middle at the origin
    b = Body(); h = 5.35
    for sx in (-1, 1):
        for sy in (-1, 1): pier(b, sx * h, sy * h, low=SPR, r=.72)
    vault(b, -h, h, -h, h, SPR, TOP_ + .1, n=45); s = np.linspace(-1, 1, 31); z = SPR + (TOP_ - SPR) * prof(s) - .1
    for k in (-1, 1): rib(b, np.c_[s * h, np.full(31, k * h), z], .95, .6, .48); rib(b, np.c_[np.full(31, k * h), s * h, z], .95, .6, .48)
    return b
def arm():      # inside of an arm of the cross, towards +x from the crossing (5.7) to its window (18.4); y -5.2..5.2
    b = Body(); [vault(b, x0, x1, -5.1, 5.1, SPR, TOP_) for x0, x1 in ((5.8, 12.1), (12.1, 18.4))]
    for s in (-1, 1): [lay(b, [(12.1, s * 5.0, z) for z in np.arange(.3, SPR, .62)], (.24, .2, .3), col=.46), lay(b, [(12.1, s * 5., SPR - .05)], (.36, .3, .12), col=.53)]; sconce(b, (12.1, s * 4.75, 3.1), -s * np.pi / 2)
    for y in (-3.4, 0, 3.4):      # the old kings of this house lie here
        lay(b, [(15.6, y, .22), (15.6, y, .55), (15.6, y, .98)], [(1.35, .62, .2), (1.2, .5, .34), (1.36, .64, .1)], col=np.array([.44, .40, .54]), stuff='marble'); limb(b, 'gothic', [(14.6, y, 1.2), (15.2, y, 1.26), (15.9, y, 1.24), (16.45, y, 1.2), (16.62, y, 1.24)], [.10, .17, .24, .20, .1], 12, (.5, .49, .47), .06); limb(b, 'gothic', [(16.6, y, 1.24), (16.75, y, 1.28), (16.92, y, 1.26)], [.08, .13, .07], 10, (.5, .49, .47), .03); beam(b, (14.9, y, 1.47), (16.35, y, 1.52), .07, .04, col=.52); beam(b, (16.1, y - .18, 1.50), (16.1, y + .18, 1.50), .06, .04, col=.52); [wax(b, (14.45 + .06 * i, y + (.42 if i % 2 else -.42), 1.08), .14 + .04 * i) for i in range(3)]
    return b
def apse_in():      # the round end: slender piers, a walk behind them, a vault of five folds
    b = Body(); n = 5; a = np.linspace(0, np.pi, n + 1); R = 5.35
    for t in a[1:-1]: pier(b, np.cos(t) * R, np.sin(t) * R, r=.42, low=5.4, wall=t + np.pi)
    for i in range(n):
        p, q = [np.array([np.cos(t), np.sin(t)]) * (R + .3) for t in (a[i], a[i + 1])]; L = np.linalg.norm(q - p); e = panel(L, 5.4, 12.7, [(L / 2, 1.15, 0, 5.7)], seed=40 + i); ring_(e, L / 2, 1.15, 0, 5.7, .52, n=11, big=.3, out=.0); d = unit(q - p); b.join(e, rot(np.arctan2(d[1], d[0])), (*(p - np.array([d[1], -d[0]]) * .3), 0)); v = np.linspace(-1, 1, 17); r = np.linspace(0, 1, 21); V, U = np.meshgrid(v, r, indexing='ij'); A = (a[i] + a[i + 1]) / 2 + V * np.pi / n / 2; k = np.cos(np.pi / n / 2) / np.cos(V * np.pi / n / 2); web(b, np.stack([np.cos(A) * U * R * k, np.sin(A) * U * R * k, SPR + (TOP_ - SPR) * np.maximum(prof(U), prof(V) * U ** .5)], -1), bands=U + V * 0)
        rr = np.linspace(R + .4, 10.6, 9); T, RR = np.meshgrid(np.linspace(a[i], a[i + 1], 9), rr, indexing='ij'); f = np.cos(np.pi / n / 2) / np.cos(T - (a[i] + a[i + 1]) / 2); web(b, np.stack([np.cos(T) * RR * f, np.sin(T) * RR * f, 6.2 + 2.9 * prof(2 * (RR - rr[0]) / (rr[-1] - rr[0]) - 1)], -1), bands=RR)
    t = np.linspace(0, 1, 13); [rib(b, np.c_[np.cos(q) * R * (1 - t), np.sin(q) * R * (1 - t), SPR + (TOP_ - SPR) * prof(1 - t) - .1]) for q in a]; lay(b, [(0, .1, TOP_ - .25)], (.42, .42, .2), rot(.4), .56); return b
def floor():      # great flags in two tones, a red runner from the door to the throne, the steps of the choir
    b = Body(); hall_ = np.array([(-4.2, .2), (4.2, .2), (4.2, 8.8), (10.6, 8.8), (10.6, 25.6), (18.6, 25.6), (18.6, 35.8), (10.6, 35.8), (10.6, 41.9), *[(np.cos(t) * 10.6, 41.9 + np.sin(t) * 10.6) for t in np.linspace(0, np.pi, 14)[1:-1]], (-10.6, 41.9), (-10.6, 35.8), (-18.6, 35.8), (-18.6, 25.6), (-10.6, 25.6), (-10.6, 8.8), (-4.2, 8.8)]); paving(b, hall_, .05, (.55, .95), 51, .004, col=.40)
    for k, y in enumerate((36.4, 36.85, 37.3)): lay(b, [(x, (y + 47.6) / 2 if 0 else y + .5, .05 + .09 + .18 * k) for x in np.arange(-4.4, 4.5, .8)], (.395, .55, .09), col=.48)
    q = np.array([(-4.8, 37.8), (4.8, 37.8), (4.8, 41.9), *[(np.cos(t) * 4.75, 41.9 + np.sin(t) * 4.75) for t in np.linspace(0, np.pi, 9)[1:-1]], (-4.8, 41.9)]); paving(b, q, .59, (.4, .7), 53, 0, col=.46); m = q[:, :]; [beam(b, (*p, .32), (*e, .32), .3, .52, col=.46) for p, e in zip(m, np.roll(m, -1, 0)) if p[1] > 37.9 or e[1] > 37.9]
    for r, z in ((2.5, .72), (2.0, .92), (1.55, 1.12)): n = 14; a = np.arange(n) * 2 * np.pi / n; lay(b, np.c_[np.cos(a) * (r - .3), 43.6 + np.sin(a) * (r - .3), np.full(n, z)], (.62 * r / 2.5 + .04, .42, .1), np.array([rot(q + np.pi / 2) for q in a]), .5); lay(b, [(0, 43.6, z)], (r - .6, r - .6, .098), rot(.4), .5)
    def runner(y0, y1, z, w=1.05): n = max(3, int((y1 - y0) / .25)); X, Y = np.meshgrid(np.linspace(-w, w, 9), np.linspace(y0, y1, n), indexing='ij'); Zz = z + .012 * np.sin(Y * 3.1 + X * 2) + .012; c = np.where(np.abs(X) > w * .82, .62, 1.)[..., None] * np.array([.42, .075, .06]); c = np.where((np.abs(np.abs(X) - w * .74) < w * .07)[..., None], np.array([.55, .40, .16]), c); i, j = np.meshgrid(np.arange(8), np.arange(n - 1), indexing='ij'); k = (i * n + j).ravel(); F = np.vstack([np.c_[k, k + n, k + n + 1], np.c_[k, k + n + 1, k + 1]]); b.tris('carpet', np.stack([X, Y, Zz], -1).reshape(-1, 3), F, (.8, .8, .8), np.stack([X / (2 * w) + .5, Y / (4 * w)], -1).reshape(-1, 2), smooth=True)
    runner(.6, 36.0, .115); runner(37.85, 41.0, .655); [runner(y, y + .46, .05 + .18 * (k + 1) + .035) for k, y in enumerate((35.96, 36.4, 36.85))]; return b
def west():      # behind the front: the open leaves of the great door, the gallery over the way in, the pipes of the organ
    b = Body(); hw, h = 1.9, 4.2
    for s in (-1, 1):
        q = Body(); n = 9; [q.box('plank', (.11 + i * .21, 0, .06 + h / 2), (.1, .055, h / 2), np.array(WOOD) * khoi.R.uniform(.8, 1.15)) for i in range(n)]; [q.box('iron', (hw / 2, .0, z), (hw / 2, .075, .05), (.10, .10, .11)) for z in (.5, 1.5, 2.6, 3.7)]; [q.box('iron', (.2 + i * .42, y, z), (.03, .03, .03), (.13, .13, .13)) for i in range(5) for z in (.5, 1.5, 2.6, 3.7) for y in (-.09, .09)]; b.join(q, rot(1.72 if s < 0 else np.pi - 1.72), (s * hw, .75, 0))
    k = bow(hw, h, 9); k = k[k[:, 1] >= h - .01]; plate(b, np.vstack([k, [(hw, h)], [(-hw, h)]]) if 0 else k, .3, pos=(0, .5, 0), col=.46); lay(b, [(0, .45, h + .02)], (hw + .1, .3, .16), col=.52); crow(b, (0, .32, h + .22), .85, .55, col=.5, up=.5)
    z = 7.6; lay(b, [(0, 8.2, z)], (4.3, .3, .3), col=.5); [beam(b, (x, 1., z + .1), (x, 8.2, z + .1), .3, .3, 'timber', .3) for x in np.arange(-3.9, 4, 1.3)]; [b.beam('plank', (-4.3, y, z + .3), (4.3, y, z + .3), .24, .05, np.array(WOOD) * khoi.R.uniform(.8, 1.1)) for y in np.arange(1., 8.3, .25)]; Q.balustrade(b, (-4.3, 8.2), (4.3, 8.2), z + .32, z + .32, tall=1.)
    for x in (-3.7, 3.7): lay(b, [(x, 8.1, q) for q in np.arange(.3, z - .3, .62)], (.4, .4, .3), col=.46); lay(b, [(x, 8.1, z - .35)], (.55, .55, .12), col=.53)
    for s in (-1, 1):      # the organ's two towers of pipes, the west window free between them
        b.box('oak', (s * 3.3, 3.2, z + 1.2), (.95, .6, .9), np.array(WOOD) * .8)
        for i in range(9): x = s * 3.3 + (i - 4) * .2; l = 3.2 + 2.6 * (1 - abs(i - 4) / 4); b.tube('pewter', [(x, 2.72 + .05 * abs(i - 4), z + 2.), (x, 2.72 + .05 * abs(i - 4), z + 2.35), (x, 2.72 + .05 * abs(i - 4), z + 2.4), (x, 2.72 + .05 * abs(i - 4), z + 2. + l)], [.03, .085, .09, .09], (.42, .40, .37), 10)
        carving(b, (s * 3.3, 2.59, z + 1.2), .42, .84, -np.pi / 2); b.box('oak', (s * 3.3, 3.3, z + 5.1), (1., .3, .08), np.array(WOOD) * .8)
    return b
def carving(b, c, w, h, a): s = np.array([-np.sin(a), np.cos(a), 0]); o = np.array([np.cos(a), np.sin(a), 0]); c = np.asarray(c, float); V = np.array([c - s * w - [0, 0, h], c + s * w - [0, 0, h], c + s * w + [0, 0, h], c - s * w + [0, 0, h]]); b.add('carved', V, np.tile(o, (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), (.8, .8, .8), np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float))      # a carved panel, looks along the angle a
def pew(kind=0):      # an oak bench 3.4 m long, looks to +y; 1: broken
    b = Body(); L = 1.7; c = np.array(WOOD) * 1.05; k = lambda: c * khoi.R.uniform(.85, 1.12)
    if kind: b.box('plank', (-.5, .1, .28), (1.1, .2, .03), k(), rot(.1)); b.box('plank', (.5, .5, .06), (1.3, .16, .03), k(), rot(-.5)); b.box('plank', (-1.65, 0, .55), (.045, .28, .55), k()); [b.box('plank', tuple(khoi.R.normal(size=2) * [.9, .5]) + (.03,), (khoi.R.uniform(.1, .5), .06, .02), k(), rot(khoi.R.rand() * 6)) for _ in range(7)]; return b
    b.box('oak', (0, 0, .46), (L, .21, .03), k()); b.box('oak', (0, -.25, .78), (L, .025, .14), k()); b.box('oak', (0, -.25, .98), (L, .035, .04), k()); b.box('oak', (0, -.2, .24), (L, .02, .16), k())
    for x in (-L, 0, L): b.box('oak', (x, -.02, .5 if x else .24), (.04, .29, .5 if x else .24), k()); x and (carving(b, (x + np.sign(x) * .043, -.02, .5), .25, .5, 0 if x > 0 else np.pi), carving(b, (x - np.sign(x) * .043, -.02, .76), .12, .24, np.pi if x > 0 else 0), b.box('oak', (x, -.02, 1.03), (.055, .18, .05), k()), limb(b, 'oak', [(x, -.02, 1.05), (x, -.02, 1.15), (x, -.02, 1.27)], [.05, .09, .02], 8, c, 0, end=True))
    return b
def chandelier(big=False):      # hangs from z = 0
    b = Body(); D = 11. if big else 12.2; R = 1.75 if big else 1.15; tiers = ((0, R, 18), (.62, R * .58, 9)) if big else ((0, R, 12),); y = np.arange(0, D - 1.6, .3); [b.tube('forged', np.array([(np.cos(t) * .05 * (i % 2), np.cos(t) * .05 * (1 - i % 2), -z - .15 + np.sin(t) * .17) for t in np.linspace(0, 6.29, 9)]), np.full(9, .014), (.1, .1, .1), 5) for i, z in enumerate(y)]
    for dz, r, n in tiers:
        a = np.linspace(0, 2 * np.pi, 31); b.beam('forged', np.c_[np.cos(a[:-1]) * r, np.sin(a[:-1]) * r, np.full(30, -D + dz)], np.c_[np.cos(a[1:]) * r, np.sin(a[1:]) * r, np.full(30, -D + dz)], .045, .15, (.11, .10, .10)); [b.beam('forged', (np.cos(t) * r, np.sin(t) * r, -D + dz), (0, 0, -D + 1.6), .025, .025, (.1, .1, .1)) for t in np.arange(4) * np.pi / 2 + .3]; [b.beam('forged', (np.cos(t) * r, np.sin(t) * r, -D + dz), (-np.cos(t) * r, -np.sin(t) * r, -D + dz), .03, .05, (.1, .1, .1)) for t in (0, 1.57)]
        for i in range(n): t = i * 2 * np.pi / n; p = (np.cos(t) * r, np.sin(t) * r, -D + dz + .08); b.beam('forged', p, np.add(p, (0, 0, .06)), .11, .11, (.12, .11, .10)); wax(b, np.add(p, (0, 0, .06)), khoi.R.uniform(.12, .24), .032)
    return b
def throne():      # the seat of the Crow Knight, looks to -y: black stone, iron blades, a crow with its wings over it
    b = Body(); d = .23; lay(b, [(0, .1, .3), (0, .05, .62), (0, .0, .74)], [(.95, .75, .3), (.8, .62, .06), (.74, .58, .08)], col=np.array([d, d * .95, d * .8]), stuff='black'); [lay(b, [(s * .82, -.05, .95), (s * .82, -.05, 1.24)], [(.13, .6, .24), (.17, .68, .06)], col=d, stuff='black') for s in (-1, 1)]; [crow(b, (s * .82, -.42, 1.28), .28, .25, 'black', d * 1.2, .2) for s in (-1, 1)]
    k = np.vstack([[(-.95, .3)], [(-1., 2.6)], [(-.72, 3.5)], [(-.3, 4.2)], [(0, 4.7)], [(.3, 4.2)], [(.72, 3.5)], [(1., 2.6)], [(.95, .3)]]); plate(b, k, .34, 'black', d, (0, .62, 0)); [beam(b, (p[0] * 1.03, .55, p[1]), (q[0] * 1.03, .55, q[1]), .14, .5, 'black', d * 1.25, (0, 1, 0)) for p, q in zip(k[:-1], k[1:])]; hang(b, (0, .40, 2.62), .47, 1.72, 1.24); cushion(b, (0, -.05, .82), .58, .46, .11)
    for i in range(15):      # swords of the beaten, points up, behind it
        a = -1.25 + 2.5 * i / 14; o = np.array([np.sin(a), 0, np.cos(a)]); p = np.array([0, .92, 1.9]) + o * 1.1; l = khoi.R.uniform(2.1, 3.3) * (1 - .22 * abs(a)); b.beam('steel', p, p + o * l, .085, .016, (.22, .22, .24), up=(0, 1, 0)); b.beam('steel', p + o * l, p + o * (l + .22), .045, .012, (.26, .26, .28), up=(0, 1, 0)); s = np.array([o[2], 0, -o[0]]); b.beam('steel', p - s * .2, p + s * .2, .04, .05, (.16, .14, .11))
    crow(b, (0, .55, 4.35), 1.15, 1.25, 'black', d * 1.15, 1.); return b
def hang(b, c, w, h, wide): V = np.asarray(c, float) + np.array([(-w, 0, 0), (w, 0, 0), (w, 0, -h), (-w, 0, -h)]); b.add('banner', V, np.tile([0, -1., 0], (4, 1)), np.array([[0, 2, 1], [0, 3, 2]]), (.8, .8, .8), np.array([[0, .0], [1, .0], [1, h / w / 5], [0, h / w / 5]]))
def cushion(b, c, w, l, h):      # stuffed velvet, its corners drawn in
    u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(-1, 1, 15), indexing='ij'); z = ((1 - u ** 4) * (1 - v ** 4)) ** .5; q = 1 - .05 * (np.abs(u * v)) ** 2; i, j = np.meshgrid(np.arange(14), np.arange(14), indexing='ij'); k = (i * 15 + j).ravel(); b.tris('velvet', np.asarray(c, float) + np.stack([u * w * q, v * l * q, z * h], -1).reshape(-1, 3), np.vstack([np.c_[k, k + 15, k + 16], np.c_[k, k + 16, k + 1]]), (.30, .05, .05), np.stack([u * w, v * l], -1).reshape(-1, 2), smooth=True)
def altar():      # before the throne's steps: a long stone table, a cloth, candles, an open book
    b = Body(); lay(b, [(0, 0, .12), (0, 0, .5), (0, 0, .98)], [(1.5, .7, .12), (1.25, .5, .36), (1.5, .68, .1)], col=np.array([.50, .30, .54]), stuff='marble'); [lay(b, [(x, y, .5)], (.09, .09, .36), rot(.78), .56, stuff='marble') for x in (-1.32, -.66, 0, .66, 1.32) for y in (-.55, .55)]
    X = np.linspace(-.62, .62, 11); S = np.array([(-.72, .62), (-.71, .95), (-.69, 1.095), (0, 1.095), (.69, 1.095), (.71, .95), (.72, .55)]); V = np.array([(x, y + .012 * np.sin(x * 14) * (z < 1), z) for x in X for y, z in S]); i, j = np.meshgrid(np.arange(10), np.arange(6), indexing='ij'); k = (i * 7 + j).ravel(); b.tris('banner', V, np.vstack([np.c_[k, k + 7, k + 8], np.c_[k, k + 8, k + 1]]), (.8, .8, .8), np.array([(x / 1.24 + .5, .515 - t * .32) for x in X for t in np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]]), smooth=True)
    for s in (-1, 1): [wax(b, (s * (.85 + .16 * i), .12 * (-1) ** i, 1.08), .22 + .09 * i, .045) for i in range(4)]
    [b.box('cloth', (s * .19, -.05, 1.135), (.18, .24, .02), (.78, .72, .58), rot(0)) for s in (-1, 1)]; limb(b, 'wax', [(0, .5, 1.08), (0, .5, 1.2), (0, .52, 1.3)], [.09, .11, .05], 10, (.72, .68, .56), .03, end=True); return b
def candelabrum():      # as tall as a man, seven lights
    b = Body(); [b.beam('brass', (np.cos(a) * .34, np.sin(a) * .34, .02), (0, 0, .4), .04, .04, (.11, .1, .1)) for a in (.5, 2.6, 4.7)]; b.tube('brass', [(0, 0, .3), (0, 0, .9), (0, 0, 1.), (0, 0, 1.1), (0, 0, 1.9)], [.028, .028, .06, .028, .024], (.12, .11, .10), 8)
    for i in range(7): x = (i - 3) * .17; t = np.linspace(0, 1, 7); z = 1.9 - .05 * abs(i - 3); i != 3 and b.tube('brass', np.c_[x * np.sin(t * 1.57), 0 * t, 1.35 + (z - 1.35) * (1 - np.cos(t * 1.57))], np.full(7, .016), (.12, .11, .10), 6); b.beam('brass', (x, 0, z), (x, 0, z + .03), .09, .09, (.12, .11, .10)); wax(b, (x, 0, z + .03), .16 + .03 * (i % 3), .028)
    return b
def books(b, p, w, rows, d=.3, seed=0, pitch=.42):      # a case of shelves against a wall at y = p[1], looks to -y
    rs = np.random.RandomState(seed); x0, y, z = p; h = rows * pitch + .12; [b.box('oak', (x0 + s * w / 2, y - d / 2, z + h / 2), (.035, d / 2, h / 2), np.array(WOOD) * .9) for s in (-1, 1)]; b.box('oak', (x0, y - .02, z + h / 2), (w / 2, .02, h / 2), np.array(WOOD) * .6)
    for k in range(rows + 1):
        b.box('oak', (x0, y - d / 2, z + .05 + k * pitch), (w / 2, d / 2, .018), np.array(WOOD))
        if k == rows: continue
        x = x0 - w / 2 + .06
        while x < x0 + w / 2 - .1:
            if rs.rand() < .12: x += rs.uniform(.08, .3); continue
            t, q = rs.uniform(.022, .055), rs.uniform(.22, .34); c = np.array([(.30, .10, .07), (.13, .17, .12), (.10, .12, .20), (.34, .25, .13), (.20, .13, .09), (.44, .38, .28)][rs.randint(6)]) * rs.uniform(.7, 1.15); o = rs.uniform(.09, .115); b.box('hide', (x + t / 2, y - d * .52, z + .068 + k * pitch + q / 2), (t / 2 * .94, o, q / 2), c); m = rs.randint(16); e = np.array([x + t / 2, y - d * .52 - o - .002, z + .068 + k * pitch]); V = e + np.array([(-t * .47, 0, 0), (t * .47, 0, 0), (t * .47, 0, q), (-t * .47, 0, q)]); b.add('spine', V, np.tile([0, -1., 0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), c, np.array([[m / 16, 1], [(m + 1) / 16, 1], [(m + 1) / 16, 0], [m / 16, 0]])); x += t
    return b
def table(b, c, L, W=1.0, a=0.):      # an oak table laid for a meal that nobody finished
    q = Body(); [q.box('plank', (0, (i - 1.5) * W / 4, .78), (L / 2, W / 8 * .97, .035), np.array(WOOD) * khoi.R.uniform(.9, 1.15)) for i in range(4)]; [(q.box('timber', (s * (L / 2 - .4), 0, .38), (.06, W * .36, .37), np.array(WOOD) * .9), q.box('timber', (s * (L / 2 - .4), 0, .06), (.08, W * .46, .06), np.array(WOOD) * .9)) for s in (-1, 1)]; q.box('timber', (0, 0, .3), (L / 2 - .4, .04, .06), np.array(WOOD) * .9); n = int(L / .75)
    for i in range(n):
        x = -L / 2 + (i + .6) * L / n
        for s in (-1, 1): t = np.linspace(0, 6.29, 13); q.tube('pewter', np.c_[x + np.cos(t) * .11, s * W * .3 + np.sin(t) * .11, np.full(13, .828)], np.full(13, .012), (.38, .36, .32), 5); q.box('pewter', (x, s * W * .3, .82), (.09, .09, .006), (.38, .36, .32), rot(.6)); limb(q, 'pewter', [(x + .2, s * W * .22, .815), (x + .2, s * W * .22, .87), (x + .2, s * W * .22, .95)], [.03, .022, .045], 9, (.40, .37, .30), 0, end=True)
        i % 2 == 0 and [wax(q, (x + .35 + .07 * k, .02 * k, .815), .1 + .05 * k) for k in range(2)]
    for s in (-1, 1): q.box('plank', (0, s * (W / 2 + .42), .46), (L / 2 - .15, .15, .028), np.array(WOOD) * 1.05); [q.box('timber', (e * (L / 2 - .6), s * (W / 2 + .42), .23), (.05, .12, .22), np.array(WOOD) * .9) for e in (-1, 1)]
    b.join(q, rot(a), c); return b
def barrel(b, c, r=.3, h=.85):
    c = np.asarray(c, float); n = 14; z = np.linspace(0, h, 6); w = r * (1 + .16 * np.sin(np.linspace(0, np.pi, 6)))
    for i in range(n): a = i * 2 * np.pi / n; b.beam('plank', c + np.c_[np.cos(a) * w[:-1], np.sin(a) * w[:-1], z[:-1]], c + np.c_[np.cos(a) * w[1:], np.sin(a) * w[1:], z[1:]], 2 * np.pi * r * 1.15 / n, .035, np.array(WOOD) * khoi.R.uniform(.85, 1.1), up=(np.cos(a), np.sin(a), 0))
    b.box('plank', c + [0, 0, h - .06], (r * .72, r * .72, .02), np.array(WOOD)); b.box('plank', c + [0, 0, h - .06], (r * .72, r * .72, .02), np.array(WOOD), rot(.78)); a = np.linspace(0, 6.2832, 17); [b.tube('iron', np.c_[c[0] + np.cos(a) * q, c[1] + np.sin(a) * q, np.full(17, c[2] + k)], np.full(17, .018), (.12, .11, .1), 5) for k, q in ((.1, r * 1.09), (h - .1, r * 1.09), (h * .36, r * 1.19), (h * .64, r * 1.19))]
def hearth(b, c, a, w=2.2):      # a stone fireplace, looks to -y before it is turned
    q = Body(); [lay(q, [(s * w / 2, -.35, z) for z in np.arange(.2, 1.7, .4)], (.24, .42, .195), col=.46) for s in (-1, 1)]; lay(q, [(0, -.38, 1.86)], (w / 2 + .42, .5, .17), col=.52); h = np.arange(2.2, 6.4, .42); [lay(q, [(0, -.2, z)], ((w / 2 + .2) * (1 - .10 * i * .6), .34 * (1 - .03 * i), .205), col=.44) for i, z in enumerate(h)]; lay(q, [(0, .02, .9)], (w / 2, .06, .8), col=.16); lay(q, [(0, -.55, .06)], (w / 2 + .3, .5, .08), col=.42); [pole(q, (-.5 + .1 * i, -.28 - .07 * i, .24 + .06 * i), (.5 - .06 * i, -.36 + .06 * i, .28 + .05 * i), .07, (.13, .085, .06), n=9, seed=i) for i in range(4)]; Q.coals(q, (0, -.30, .13), .56, 90, 3, .055); crow(q, (0, -.72, 2.03), .34, .4, col=.4, up=.3); b.join(q, rot(a), c)
def rug(b, c, w, l, col=(.34, .07, .06)): V = np.array([(c[0] + s * w / 2, c[1] + t * l / 2, c[2]) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); b.tris('carpet', V + [0, 0, .02], np.array([[0, 1, 2], [0, 2, 3]]), (.8, .8, .8), np.array([[0, 0], [1, 0], [1, l / w / 2], [0, l / w / 2]]))
def inside_hall(kind, L, W, h):
    """0: the knights' eating hall; 1: the scribe's house. x along it, the door in the side at -y as in qua.hall"""
    b = Body(); n = int(L / 3.4); s = L / n; rise = W * .72; y0, y1 = -W / 2 + .68, W / 2 - .68; paving(b, [(.5, y0), (L - .5, y0), (L - .5, y1), (.5, y1)], .05, (.4, .75), 61 + kind, .003, col=.40)
    for i in range(n + 1):      # the roof's timbers
        x = np.clip(s * i, .9, L - .9); T = lambda p, q, w=.24, d=.28: b.beam('timber', p, q, w, d, np.array(WOOD) * khoi.R.uniform(.85, 1.1)); T((x, y0 - .2, h - .5), (x, y1 + .2, h - .5), .26, .32); [T((x, e * (W / 2 - .6), h - .5), (x, 0, h + rise - .7)) for e in (-1, 1)]; T((x, 0, h - .4), (x, 0, h + rise - .8), .22, .22); [T((x, e * (W / 2 - .72), h - 2.2), (x, e * (W / 2 - 2.2), h - .6), .18, .22) for e in (-1, 1)]; [lay(b, [(x, e * (W / 2 - .66), h - 2.35)], (.2, .16, .18), col=.52) for e in (-1, 1)]
    for e in (-1, 1): [b.beam('timber', (.5, e * (W / 2 - .5) * (1 - t), h - .3 + rise * t * .93), (L - .5, e * (W / 2 - .5) * (1 - t), h - .3 + rise * t * .93), .16, .18, np.array(WOOD) * .9) for t in (.3, .62)]; V = np.array([(.3, e * (W / 2 - .1), h - .05), (L - .3, e * (W / 2 - .1), h - .05), (L - .3, 0, h + rise - .22), (.3, 0, h + rise - .22)]); F = np.array([[0, 1, 2], [0, 2, 3]]); nz = np.cross(V[1] - V[0], V[2] - V[0])[2]; b.tris('plank', V, F if nz < 0 else F[:, ::-1], np.array(WOOD) * .8, V[:, [0, 1]])
    hearth(b, (L - .62, 0, .05), -np.pi / 2); d = Body(); [d.box('plank', (.1 + i * .2, 0, 1.25), (.095, .045, 1.22), np.array(WOOD) * khoi.R.uniform(.85, 1.1)) for i in range(8)]; [d.box('iron', (.8, 0, z), (.78, .06, .04), (.1, .1, .1)) for z in (.5, 1.3, 2.1)]; b.join(d, rot(1.9), (s * 1.5 - .8, -W / 2 + .7, .05))
    if not kind:
        table(b, (L * .52, .9, .05), L * .56, 1.1); rug(b, np.array([L - 2.4, 0, .075]), 2., 3.); [barrel(b, (1.1 + .72 * i, y1 - .5 - .1 * (i % 2), .05)) for i in range(4)]; barrel(b, (1.4, y1 - .6, .92), .26, .7); [b.join(Q.banner_(i), np.eye(3), (s * (i + 1), y1 + .1, 6.6)) for i in range(n - 1)]
        for i in range(4): x = L * .3 + i * .5; b.beam('timber', (x, y1 - .1, .1), (x + .1, y1 + .05, 2.5), .04, .04, np.array(WOOD)); b.beam('iron', (x + .1, y1 + .05, 2.5), (x + .115, y1 + .06, 2.85), .02, .09, (.3, .3, .32))      # spears
        a = np.linspace(0, 6.2832, 15)
        for i in range(3): x = s * (i + 1); V = np.vstack([[(x, y1 - .12, 2.4)], np.c_[x + np.cos(a[:-1]) * .42, np.full(14, y1 - .02), 2.4 + np.sin(a[:-1]) * .42]]); b.tris('hide', V, np.array([[0, 1 + (k + 1) % 14, 1 + k] for k in range(14)])[:, ::-1], ((.30, .05, .05), (.12, .12, .14), (.36, .29, .16))[i], smooth=True); b.tube('iron', np.c_[x + np.cos(a) * .42, np.full(15, y1 - .03), 2.4 + np.sin(a) * .42], np.full(15, .03), (.3, .29, .28), 6)      # shields
    else:
        [books(b, (1.4 + i * 1.75, y1 + .08, .05), 1.6, 7, seed=i) for i in range(int((L - 2.6) / 1.75))]; q = Body(); books(q, (0, 0, 0), 2., 6, seed=20); b.join(q, rot(np.pi / 2), (.62, .6, .05)); table(b, (L * .55, -.2, .05), 2.6, 1.); rug(b, np.array([L * .55, -.2, .075]), 4.2, 2.8, (.10, .13, .22)); rs = np.random.RandomState(5)
        for i in range(34): c = np.array([(.30, .10, .07), (.13, .17, .12), (.34, .25, .13), (.44, .38, .28)][rs.randint(4)]); g = i % 5; b.box('hide', (L * .3 + g * .9 + rs.normal() * .05, y1 - .75 + rs.normal() * .06, .1 + (i // 5) * .055), (.14, .1, .025), c * rs.uniform(.7, 1.1), rot(rs.rand() * 6))
        for x in (0, .35): b.box('cloth', (L * .55 + x, -.25, .885), (.15, .2, .012), (.78, .72, .58), rot(x))
    c = chandelier(); b.join(c, np.eye(3) * .8, (L * .5, 0, h + 5.2 if not kind else h + 5.6)); [sconce(b, (x, y1 + .1, 3.1), -np.pi / 2) for x in (s + .95, s * (n - 1.) + .95)]; return b
BODY = dict(q_in_bay=(bay,), q_in_cross=(cross_way,), q_in_arm=(arm,), q_in_apse=(apse_in,), q_in_floor=(floor,), q_in_west=(west,), q_in_pew_0=(pew, 0), q_in_pew_1=(pew, 1), q_in_chand_0=(chandelier,), q_in_chand_1=(chandelier, True), q_in_throne=(throne,), q_in_altar=(altar,), q_in_candel=(candelabrum,), q_in_hall_0=(inside_hall, 0, 14., 8.4, 8.2), q_in_hall_1=(inside_hall, 1, 11., 7., 6.6))
def stand(C, fires, windows, burns, R):
    """C(name, u, v, z, turn, size, tilt): qua's own axes (the church's door at v = 25)"""
    Z, V0, X, Y = Q.TERR, 25., *Q.CC; light = lambda u, v, z, p, r: fires.append([u + X, v + V0 + Y, Z + z, p, r, 2900.])
    for n in ('floor', 'west'): C('q_in_' + n, 0, V0, Z)
    for v in (8.6, 14.1, 19.6, 36.2): C('q_in_bay', -11, V0 + v + 5.5, Z, -np.pi / 2); C('q_in_bay', 11, V0 + v, Z, np.pi / 2); [light(s * 4.2, v + (0 if s > 0 else 5.5), 3.6, 9., 8.) for s in (-1, 1)]; [light(s * 8.3, v + 2.7, 4.2, 5., 7.) for s in (-1, 1)]
    C('q_in_cross', 0, V0 + 30.7, Z); C('q_in_arm', 0, V0 + 30.7, Z); C('q_in_arm', 0, V0 + 30.7, Z, np.pi); C('q_in_apse', 0, V0 + 41.7, Z); C('q_in_throne', 0, V0 + 43.7, Z + 1.22, 0, 1.05); C('q_in_altar', 0, V0 + 39.4, Z + .6); [light(s * 13.5, 30.7, 4., 14., 11.) for s in (-1, 1)]
    for v in (11.35, 16.85, 22.35): C('q_in_chand_0', 0, V0 + v, Z + TOP_ - .3); light(0, v, TOP_ - 12.2, 42., 13.)
    C('q_in_chand_1', 0, V0 + 30.7, Z + TOP_ - .2); light(0, 30.7, TOP_ - 10.6, 75., 17.); light(0, 41.2, 3.4, 26., 9.); light(0, 46.4, 6., 14., 9.)
    for s in (-1, 1): C('q_in_candel', s * 2.9, V0 + 42.2, Z + .6, s * .5); C('q_in_candel', s * 3.3, V0 + 38.6, Z + .6, s * .2); C('q_in_candel', s * 3.4, V0 + 7.2, Z + .05, s * .3); C('q_statue_0', s * 9.6, V0 + 11.3, Z + .05, s * np.pi / 2 * -1, 1.); C('q_statue_1', s * 9.6, V0 + 22.3, Z + .05, s * np.pi / 2 * -1, 1.)
    for i, v in enumerate(np.arange(10.6, 23.6, 1.75)):
        for s in (-1, 1): k = R.rand(); C('q_in_pew_%d' % (k < .22), s * 3.05 + R.normal() * .05, V0 + v + R.normal() * .06, Z + .05, R.normal() * (.05 if k > .35 else .25), 1.)
    for s in (-1, 1):
        for i, v in enumerate((14.1, 19.6)): C('q_banner_%d' % (i % 2), s * 5.05, V0 + v + 2.75, Z + 9.4, -s * np.pi / 2, 1.15)
    for s in (-1, 1): [C('q_banner_%d' % (i % 2), s * 15.2, V0 + 30.7 + e * 5.05, Z + 11.5, 0 if e > 0 else np.pi, 1.7) for i, e in enumerate((-1, 1))]
    for i in range(9): C('q_candle_%d' % (i % 3), R.choice([-1, 1]) * R.uniform(6.4, 10), V0 + R.uniform(9.5, 40), Z + .05, i)
    # coloured day through the high windows: shafts in the dusty air
    for v in (8.6, 14.1, 19.6, 36.2):
        for s in (-1, 1): windows.append([s * 5.2 + X, V0 + v + 2.75 + Y, Z + 17., -s, 0, 2.2, 5., 70. if s < 0 else 50., 90. if s < 0 else 40., 24.])
    windows.append([X, V0 + 1.1 + Y, Z + 15.5, 0, 1, 4.6, 6., 60., 120., 30.])
    for n, u, v, z, a, k in (('q_in_hall_0', -54, 34, Q.WEST, .22, 1.), ('q_in_hall_1', 36, 32, Q.EAST, -.1, 1.), ('q_in_hall_1', -40, 56, Q.WEST, .9, 1.), ('q_in_hall_0', 40, 6, Q.EAST, 1.75, .9)):
        C(n, u, v, z, a, k); L, h = (14., 8.2) if n[-1] == '0' else (11., 6.6); c, s = np.cos(a), np.sin(a); [fires.append([u + X + (x * c - y * s) * k, v + Y + (x * s + y * c) * k, z + q * k, p, r, 2700. if q > 3 else 2150.]) for x, y, q, p, r in ((L * .5, 0, 3.8, 24., 9.), (L - 1.9, 0, 1.2, 26., 8.))]; x = L - 1.; burns.append([u + X + x * c * k, v + Y + x * s * k, z + .20 * k, 3, 1.35 * k, False])
