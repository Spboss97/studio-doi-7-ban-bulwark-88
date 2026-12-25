"""Oakheart Village for Unreal, laid out from the owner's four pictures (oakheart.json: the four cameras and the places, solved together). python lang.py PROJECT_DIR -> Nguon/*.glb and map.json"""
import json, os, sys
import numpy as np
import do_vat as D
from khoi import *
HERE = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(HERE + '/oakheart.json')); K = 1.6; AT = {k: np.array(v[:2]) * K for k, v in J['at'].items()}; CAM = J['cam']
def eye(k):
    yaw, pit, d, tx, ty, f = CAM[k]; fw = np.array([np.sin(yaw) * np.cos(pit), np.cos(yaw) * np.cos(pit), -np.sin(pit)]); r = np.array([np.cos(yaw), -np.sin(yaw), 0]); return np.array([tx, ty, 0]) * K - fw * d * K, fw, r, np.cross(r, fw), f
def P(k, pts, z=0.):      # from a place in picture k to the place on the ground (or z metres above)
    o, fw, r, u, f = eye(k); q = np.atleast_2d(np.asarray(pts, float)); v = fw + np.outer((q[:, 0] - 672) / 1344 / f, r) - np.outer((q[:, 1] - 378) / 1344 / f, u); return (o + v * ((z - o[2]) / v[:, 2])[:, None])[:, :2]
def smooth(l, step=.5):
    l = np.asarray(l, float)
    for _ in range(3): l = np.concatenate([l[:1], np.stack([l[:-1] * .75 + l[1:] * .25, l[:-1] * .25 + l[1:] * .75], 1).reshape(-1, 2), l[-1:]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; t = np.arange(0, d[-1], step); return np.stack([np.interp(t, d, l[:, i]) for i in (0, 1)], 1)
# ---- the plan
MILL, FORGE = AT['mill'], AT['forge']
def cobbled(l, w): return dict(line=smooth(l), wide=w, stone=1.)
def dirt(l, w, s=.25): return dict(line=smooth(l), wide=w, stone=s)
main_w = P(0, [(-60, 325), (90, 345), (250, 372), (400, 392), (520, 402)]); main_e = P(0, [(660, 440), (760, 490), (900, 535), (1080, 588), (1344, 652), (1500, 690)])
ringc = MILL + np.array([2., -1.]); ang = np.radians(np.arange(118, -160, -12)); ring = ringc + np.c_[np.cos(ang), np.sin(ang)] * [19.5, 17.5]
ROADS = [cobbled(main_w, 5.2), cobbled(main_e, 5.4), dirt(P(0, [(-40, 760), (90, 700), (230, 610), (360, 520), (470, 450), (520, 430)]), 4.6, .5), dirt(P(0, [(640, 360), (655, 300), (640, 240), (690, 175), (640, 110), (585, 50), (560, -20)]), 4.6, .3), dirt(ring, 4.2, .22), dirt(P(0, [(700, 400), (760, 345), (800, 325)]), 4, .35), dirt(np.array([ring[-7], ring[-7] + [4, -8], *P(0, [(985, 470), (1010, 545)])]), 4, .2), dirt(P(0, [(1090, 200), (1180, 130), (1280, 80), (1400, 40)]), 4.2, .4)]
PLAZA = 10.5
HOUSES = dict(  # picture, two ends of its ridge there; how it is built
    a=(0, (270, 110), (340, 75), dict(roof='thatch', L=8.5)), b=(0, (455, 45), (550, 28), dict(chim=(.12, .4), L=9.)), c=(0, (513, 108), (603, 118), dict(roof='thatch', lean='side', L=8.)), d=(0, (487, 205), (595, 197), dict(roof='thatch', lean='front', L=9.)),
    e=(2, (110, 515), (230, 460), dict(roof='thatch', dormer=True, lean='side', L=9.)), f=(2, (245, 392), (360, 452), dict(chim=(.68, -.5), L=9.)), g=(2, (370, 652), (520, 722), dict(L=8.5)), h=(2, (525, 573), (690, 570), dict(chim=(.2, .5), lean='side', L=9.)),
    i=(0, (470, 460), (625, 452), dict(wing=5.6, L=9.6)), j=(3, (1235, 488), (1340, 480), dict(roof='thatch', chim=(.85, .4), scaffold=True, L=9.)), k=(3, (1095, 610), (1195, 572), dict(chim=(.2, .5), L=9.5)), l=(3, (738, 588), (742, 650), dict(roof='thatch', lean='side', L=8.5)),
    m=(3, (525, 557), (640, 622), dict(chim=(.3, -.4), lean='front', L=9.)), n=(3, (305, 480), (440, 412), dict(roof='thatch', scaffold=True, L=9.)), o=(0, (830, 320), (970, 345), dict(wing=6.2, L=10.2)))
turn = {}
for k, (c, p, q, how) in HOUSES.items():
    d = np.diff(P(c, [p, q], 8.8), axis=0)[0]; a = np.arctan2(d[1], d[0]); face = -AT[k] if k not in 'io' else np.array([-.2, -1.]); f = np.array([np.sin(a), -np.cos(a)]); turn[k] = a if f @ face > 0 else a + np.pi
STAIR = unit(P(0, [(790, 312)])[0] - P(0, [(832, 250)], 3.)[0]); FENCES = [P(0, l) for l in ([(412, 585), (440, 625), (500, 645), (600, 642), (655, 600), (668, 540)], [(757, 538), (860, 572)], [(1050, 545), (1130, 562), (1205, 580), (1248, 500), (1240, 440), (1200, 415)], [(1020, 612), (1150, 648)], [(97, 295), (130, 268), (165, 255)], [(0, 425), (40, 390), (80, 372)], [(300, 400), (390, 436)], [(975, 400), (995, 440), (960, 480), (900, 512)], [(290, 575), (345, 530)], [(610, 168), (642, 185), (618, 222)], [(1290, 195), (1335, 230), (1330, 270)])]
a_ = np.radians(np.arange(75, -75, -9)); FENCES += [ringc + np.c_[np.cos(a_), np.sin(a_)] * [16.3, 14.4]]; WALLS = [P(0, [(12, 515), (60, 528), (120, 540), (200, 562), (285, 580)]), P(1, [(1125, 500), (1140, 560), (1170, 620), (1170, 670), (1095, 725)])]
LAMPS = P(0, [(132, 330), (403, 372), (397, 448), (426, 570), (796, 556), (1022, 540), (998, 212), (722, 300), (806, 420), (1140, 350)]); STALLS = [P(0, [(615, 345)])[0], P(0, [(668, 350)])[0], P(0, [(728, 405)])[0], P(0, [(708, 442)])[0], P(0, [(515, 440)])[0], P(0, [(568, 446)])[0]]
def h(p):      # how high the land is
    p = np.asarray(p, float); x, y = p[..., 0], p[..., 1]; far = np.clip((np.hypot(x - 8, y - 8) - 45) / 60, 0, 1); z = (f2(x, y, .06, 3) - .5) * (.7 + 5 * far) + (f2(x, y, .35, 8) - .5) * .22; r = np.hypot((x - MILL[0]) / 1.12, y - MILL[1]) + (f2(x, y, .22, 30) - .5) * 2.4; t = np.clip((12.2 - r) / 4.6, 0, 1); return z * (1 - t) + 3.1 * t * t * (3 - 2 * t)
def road(p):      # 0 to 1: how much of a road is here, and how much of it is stone
    p = np.asarray(p, float); on, st = np.zeros(len(p)), np.zeros(len(p)); w = (f2(p[:, 0], p[:, 1], .5, 40) - .5) * 1.6
    for q in ROADS: d = near(p, q['line'][::3]) + w; o = np.clip((q['wide'] / 2 + .7 - d) / 1.1, 0, 1); on = np.maximum(on, o); st = np.maximum(st, o * q['stone'])
    o = np.clip((PLAZA + 1 - np.hypot(p[:, 0], p[:, 1]) + w) / 1.6, 0, 1); return np.maximum(on, o), np.maximum(st, o)
SE = P(0, [(560, 700), (740, 610), (900, 600), (1100, 660), (1344, 730)])
def burnt(p):
    p = np.asarray(p, float); below = np.interp(p[:, 0], SE[:, 0], SE[:, 1]) - p[:, 1]; a = np.clip((below + 1) / 5, 0, 1) * np.clip((p[:, 0] - SE[0, 0] + 2) / 6, 0, 1); c = P(0, [(120, 190)])[0]; b = np.clip((15 - np.hypot(*(p - c).T)) / 6, 0, 1); return np.clip(np.maximum(a, b) + (f2(p[:, 0], p[:, 1], .12, 60) - .5) * .9 * (np.maximum(a, b) > 0), 0, 1)
def houses_off(p, more=0.):
    o = np.full(len(p), 99.)
    for k in HOUSES: q = (p - AT[k]) @ rot(turn[k])[:2, :2]; L = HOUSES[k][3]['L'] / 2; w = HOUSES[k][3].get('wing', 0); o = np.minimum(o, np.maximum(np.abs(q[:, 0]) - L, np.maximum(q[:, 1] - 3, -q[:, 1] - 3 - max(w - 1, 0))))
    return np.minimum(o, np.hypot(*(p - FORGE).T) - 3.6)
def ground(x0=-150, x1=175, y0=-140, y1=165, s=.6):
    X_, Y_ = np.meshgrid(np.arange(x0, x1 + .01, s), np.arange(y0, y1 + .01, s), indexing='ij'); p = np.stack([X_.ravel(), Y_.ravel()], 1); on, st = road(p); bu = burnt(p); x, y = p.T; n1, n2, n3 = f2(x, y, .5, 1), f2(x, y, 2.2, 5), f2(x, y, .13, 9); off = houses_off(p); z = h(p) - .07 * on + (n2 - .5) * .10
    grass = np.array([.30, .245, .115]) * (.7 + .6 * n2)[:, None] + np.outer(n3 - .5, [.12, .02, -.05]); earth = np.array([.215, .165, .115]) * (.65 + .7 * n1)[:, None]; worn = np.clip(np.maximum(on * 1.5, np.clip((1.4 - off) / 1.6, 0, 1)) + (n1 - .5) * .7, 0, 1)[:, None]; c = grass * (1 - worn) + earth * worn; c = c * (1 - .30 * np.clip(st, 0, 1))[:, None]; k = np.clip(bu * 1.25 * (1 - on * .7) + (n1 - .5) * .5 * (bu > 0), 0, 1)[:, None]; c = c * (1 - k) + np.array([.135, .115, .10]) * (.5 + 1. * n2)[:, None] * k
    b = Body(); n = Y_.shape[1]; i, j = np.meshgrid(np.arange(X_.shape[0] - 1), np.arange(n - 1), indexing='ij'); q = (i * n + j).ravel(); b.tris('earth', np.c_[p, z], np.concatenate([np.stack([q, q + n, q + n + 1], 1), np.stack([q, q + n + 1, q + 1], 1)]), np.clip(c, 0, 1), p, True); return b
def paving():
    A, Mx, H = [], [], []
    for q in ROADS:
        l = q['line']; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; t = np.arange(.1, d[-1] - .1, .27); c = np.stack([np.interp(t, d, l[:, i]) for i in (0, 1)], 1); x = unit(np.gradient(c, axis=0)); y = np.c_[-x[:, 1], x[:, 0]]
        for i in range(len(t)):
            w = R.uniform(.24, .46, 40); u = np.cumsum(w) - w / 2 - q['wide'] / 2 - R.rand() * .3; g = np.abs(u) < q['wide'] / 2 + .1; u, w = u[g], w[g]; p = c[i] + np.outer(u, y[i]) + R.normal(0, .015, (len(u), 2)); edge = np.clip((q['wide'] / 2 - np.abs(u)) / .9, 0, 1); keep = (np.hypot(*p.T) > PLAZA - .4) & (f2(p[:, 0], p[:, 1], .45, 70) + .35 * edge - .30 > .95 - .95 * q['stone'] + .1 * R.rand(len(u))); A.append(p[keep]); H.append(np.c_[w[keep] / 2 - .012, np.full(keep.sum(), .122)]); Mx.append(np.full(keep.sum(), np.arctan2(y[i, 1], y[i, 0])))
    for r in np.arange(1.75, PLAZA, .27):
        w = R.uniform(.24, .46, int(2 * np.pi * r / .24)); u = np.cumsum(w) / r; g = u < 2 * np.pi; u, w = u[g] - w[g] / r / 2, w[g]; p = np.c_[np.cos(u), np.sin(u)] * r; keep = f2(p[:, 0], p[:, 1], .5, 80) + .4 * np.clip((PLAZA - r) / 3, 0, 1) > .44; A.append(p[keep]); H.append(np.c_[w[keep] / 2 - .012, np.full(keep.sum(), .122)]); Mx.append(u[keep] + np.pi / 2)
    A, H, Mx = np.concatenate(A), np.concatenate(H), np.concatenate(Mx); _, one = np.unique(np.round(A / .2).astype(int), axis=0, return_index=True); A, H, Mx = A[one], H[one], Mx[one]; g = (houses_off(A) > .3) & (A[:, 0] > -84) & (A[:, 0] < 109); A, H, Mx = A[g], H[g], Mx[g]; n = len(A); c = np.array([.36, .34, .31]) * (1 + (R.rand(n, 1) - .5) * .5) * (.7 + .55 * f2(A[:, 0], A[:, 1], .4, 90))[:, None]; b = {}
    for q in np.unique((A // 24).astype(int), axis=0): g = ((A // 24).astype(int) == q).all(1); m = g.sum(); a = Mx[g]; tl = R.normal(0, .035, (m, 2)); M = np.stack([np.c_[np.cos(a), np.sin(a), tl[:, 0]], np.c_[-np.sin(a), np.cos(a), tl[:, 1]], np.c_[-tl[:, 0] * np.cos(a) + tl[:, 1] * np.sin(a), -tl[:, 0] * np.sin(a) - tl[:, 1] * np.cos(a), np.ones(m)]], -1); e = Body(); e.stamp('cobble', COB, M, np.c_[A[g], h(A[g]) - .115 + R.rand(m) * .025], np.c_[H[g], np.full(m, .10)], c[g], .12); b['cobble_%d_%d' % tuple(q)] = e
    return b
C_ = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]])
class Land:
    def __init__(s): s.body, s.at = {}, {}
    def one(s, name, b, p=(0, 0), a=0., z=None, k=1., tilt=None):
        if b is not None and name not in s.body: s.body[name] = b
        p = np.asarray(p, float); M = rot(a) * k if tilt is None else tilt @ rot(a) * k; s.at.setdefault(name, []).append((M, np.array([p[0], p[1], (float(h(p[:2])) if z is None else z)])))
def outline():
    """the line of the palisade round all the houses, and where the roads go through it: (points, [centre, way out, half its width, big])"""
    c = np.concatenate([AT[k] + np.array([[-HOUSES[k][3]['L'] / 2, -3 - HOUSES[k][3].get('wing', 0)], [HOUSES[k][3]['L'] / 2, -3 - HOUSES[k][3].get('wing', 0)], [HOUSES[k][3]['L'] / 2, 3], [-HOUSES[k][3]['L'] / 2, 3]]) @ rot(turn[k])[:2, :2].T for k in HOUSES]); a = np.radians(np.arange(0, 360, 2)); u = np.c_[np.cos(a), np.sin(a)]; far = (c @ u.T).max(0) + 5.5
    for _ in range(14): far = np.maximum(far, (np.roll(far, 1) + np.roll(far, -1)) / 2 * .999)      # no sharp corners
    d = (np.roll(far, -1) - np.roll(far, 1)) / np.radians(4); l = u * far[:, None] + np.c_[-u[:, 1], u[:, 0]] * d[:, None]; l = np.r_[l, l[:1]]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; q = np.arange(0, t[-1], .1); l = np.stack([np.interp(q, t, l[:, i]) for i in (0, 1)], 1); gates = []
    for i, big in ((0, True), (1, True), (2, False), (3, False), (7, False)):
        r = ROADS[i]['line']; e = np.linalg.norm(r[:, None] - l[None], axis=2); k = np.unravel_index(e.argmin(), e.shape)[0]; w = unit(r[min(k + 4, len(r) - 1)] - r[max(k - 4, 0)]); w = w * np.sign(w @ (r[k] - [8, 14])); gates.append((r[k], w, 2.7 if big else 2.2, big))
    return l, gates
def palisade(w):
    l, gates = outline(); n = len(l); open_ = np.zeros(n, bool); ways = []; g_ = np.random.RandomState(12); S_ = [D.stake(i, 3.1 + .13 * i, .15 + .008 * (i % 3)) for i in range(6)]
    for i, (c, u, half, big) in enumerate(gates):
        w.one('gate_big' if big else 'gate_small', None if ('gate_big' if big else 'gate_small') in w.body else D.gate(half, big), c, np.arctan2(u[1], u[0]) - np.pi / 2, z=float(h(c)) - .03); x = np.array([u[1], -u[0]]); k = np.linalg.norm(l - c, axis=1); near_ = k < half + 3.2; open_ |= near_
        post = half + (.62 if big else .5)
        for s in (-1, 1): e = l[near_][np.argsort(-((l[near_] - c) @ x * s))[0]]; p = c + x * s * post; m = max(2, int(np.linalg.norm(e - p) / .1)); ways.append(p + (e - p) * np.linspace(0, 1, m)[:, None])
    k = np.roll(np.arange(n), -int(np.argmax(open_))); run = []
    for i in k:
        if open_[i]: (ways.append(l[run]) if len(run) > 5 else None); run = []
        else: run.append(i)
    if len(run) > 5: ways.append(l[run])
    for j, q in enumerate(ways):
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; at = np.arange(.13, t[-1], .262); p = np.stack([np.interp(at, t, q[:, i]) for i in (0, 1)], 1); v = unit(np.gradient(p, axis=0)) if len(p) > 1 else np.array([[1., 0]]); inn = np.c_[-v[:, 1], v[:, 0]]; inn = inn * np.sign(((np.array([8, 14]) - p) * inn).sum(1, keepdims=True)); z = h(p)
        for a, e, zz in zip(p, inn, z): i = g_.randint(6); lean = np.eye(3); lean[:, 2] = unit(np.array([*g_.normal(0, .018, 2), 1])); w.one('stake_%d' % i, S_[i], a + e * g_.normal(0, .02), g_.rand() * 6.28, z=float(zz) - .05, k=g_.uniform(.94, 1.06), tilt=lean)
        b = Body(); s = list(range(0, len(p) - 1, 8)) + [len(p) - 1]
        for a, e in zip(s[:-1], s[1:]):
            for up in (.95, 2.25): pa, pe = [*(p[a] + inn[a] * .24), z[a] + up], [*(p[e] + inn[e] * .24), z[e] + up]; b.beam('timber', pa, pe, .13, .15, tint_(D.OAK), shape=STONE, wob=.08); D.rope(b, np.array(pa) - [*(inn[a] * .1), 0], [*v[a], 0], .24, .11)
            if a % 16 == 8 and len(p) > 24: b.beam('timber', [*(p[a] + inn[a] * 1.35), z[a] - .2], [*(p[a] + inn[a] * .3), z[a] + 2.2], .15, .15, tint_(D.OAK), up=(*v[a], 0), shape=STONE, wob=.08)
        w.one('rails_%d' % j, b, z=0.)
    line = np.concatenate(ways)[::3]; gp = np.array([c for c, *_ in gates])      # nothing grows where it stands
    for name in list(w.at):
        if not name.startswith(('tuft', 'autumn', 'birch', 'spruce', 'burnt', 'shrub', 'rock', 'stump', 'log', 'embers', 'fence', 'leaves', 'barrel')): continue
        room = 2.6 if name.startswith(('autumn', 'birch', 'spruce', 'burnt')) else 1.3 if name.startswith(('shrub', 'rock', 'stump', 'log', 'embers', 'fence')) else .25; o = np.array([t[:2] for _, t in w.at[name]]); d = np.full(len(o), 99.)
        for i in range(0, len(line), 60): d = np.minimum(d, np.linalg.norm(o[:, None] - line[None, i:i + 60], axis=2).min(1))
        if room > .3: d = np.minimum(d, np.linalg.norm(o[:, None] - gp[None], axis=2).min(1) - (8.5 if room > 2 else 4.2))
        keep = [q for q, e in zip(w.at[name], d) if e > room]
        for (M, t), e in zip(w.at[name], d):      # a tree that stood in the way stands farther out now
            if room < 2 or e > room: continue
            for far in (3.2, 4.4, 5.6, 6.8):
                p = t[:2] + unit(t[:2] - np.array([8., 14.])) * (far + g_.rand())
                if np.linalg.norm(line - p, axis=1).min() > 2.8 and np.linalg.norm(gp - p, axis=1).min() > 11 and np.linalg.norm(p - [8, 14]) > np.linalg.norm(line - [8, 14], axis=1)[np.linalg.norm(line - p, axis=1).argmin()] and min(np.linalg.norm(r['line'] - p, axis=1).min() for r in ROADS) > 4: keep.append((M, np.array([*p, float(h(p)) + t[2] - float(h(t[:2]))]))); break
        w.at[name] = keep
    w.gates = [[*c, float(h(c)), *u, half, big] for c, u, half, big in gates]
def build():
    w = Land(); T = lambda l, f: [f(i) for i in range(l)]; b = ground(); w.one('ground', b, z=0.); [w.one(k, v, z=0.) for k, v in paving().items()]
    for k, q in HOUSES.items(): holes = tuple((R.uniform(.16, .42) + .42 * i, R.uniform(.3, .55)) for i in range(2)); w.one('house_' + k, D.house(W=6., holes=holes, soot=R.uniform(0, .35), **q[3]), AT[k], turn[k])
    base, cap, sails, tip = D.mill(); a = np.arctan2(STAIR[1], STAIR[0]) + np.pi / 2; w.one('mill', base, MILL, a, 3.0); w.one('mill_cap', cap, MILL, a - .75, 3.0 + 8.6); w.body['mill_sails'] = sails; t = rot(a - .75) @ tip; w.sails = (np.array([*MILL, 11.6]) + t, rot(a - .75) @ np.array([0, -1., 0])); w.one('forge', D.forge(), FORGE, .5); w.one('well', D.well(), (0, 0), .35); w.one('cart', D.cart(), P(0, [(515, 370)])[0], 1.2)
    cloths = [[.60, .54, .42], [.40, .30, .21], [.55, .47, .35]]; [w.one('stall_%d' % (i % 3), D.stall(cloths[i % 3]) if i < 3 else None, p, np.arctan2(p[1], p[0]) - np.pi / 2 + R.uniform(-.1, .1)) for i, p in enumerate(STALLS)]
    s = Body(); top = MILL + STAIR * 4.2; n = 17      # stairs of logs up the knoll
    for i in range(n): p = top + STAIR * i * .52; q = np.array([-STAIR[1], STAIR[0]]); z = max(float(h(p)), 0) + .05; s.beam('timber', [*(p - q * R.uniform(.85, 1.)), z], [*(p + q * R.uniform(.85, 1.)), z], .30, .2, tint_(D.OAK), shape=STONE, wob=.12)
    w.one('stairs', s, z=0.)
    for i, p in enumerate(LAMPS): w.one('lamp', D.lamp() if i == 0 else None, p, np.arctan2(-p[1], -p[0]))
    F = T(3, lambda i: D.fence()); k = 0
    for l in FENCES:
        l = smooth(l, 2.4)
        for p, q in zip(l[:-1], l[1:]):
            if road(((p + q) / 2)[None])[0][0] > .55 or R.rand() < .05: continue
            w.one('fence_%d' % (k % 3), F[k % 3], p, np.arctan2(*(q - p)[::-1])); k += 1
    s = Body()
    for l in WALLS:
        l = smooth(l, .34)
        for p in l:
            for j, z in enumerate((.1, .35, .58, .78)):
                for e in ((-.2, .2) if j < 3 else (0,)): g = R.uniform(.7, 1.15); s.stamp('stone', STONE, rot(R.rand() * 6), [p[0] + e + R.normal(0, .05), p[1] + R.normal(0, .07), float(h(p)) + z], np.array([.23, .18, .14]) * g, D.GREY * R.uniform(.65, 1.05) * [.95, .93, .88], .25)
    w.one('drywall', s, z=0.); rocks = T(6, lambda i: D.rock(i + 1)); sa = np.arctan2(STAIR[1], STAIR[0])
    for a in np.arange(0, 2 * np.pi, .125):
        if abs((a - sa + np.pi) % (2 * np.pi) - np.pi) < .22 or f2(np.array(a), np.array(0.), 1.1, 3) < .36: continue
        for r, z in ((11.2, 0.), (10.3, .8), (9.5, 1.7)): e = R.uniform(-.7, .7); p = MILL + np.array([np.cos(a) * 1.12, np.sin(a)]) * (r + e); i = R.randint(6); w.one('rock_%d' % i, rocks[i], p, R.rand() * 6, float(h(p)) - .45, R.uniform(1.0, 1.7))
    BA, CR, WO, BE = D.barrel(), D.crate(), D.woodpile(), D.bench()
    for k in HOUSES:      # what stands about a house
        L = HOUSES[k][3]['L'] / 2; M = rot(turn[k])[:2, :2]; o = AT[k]
        for j in range(R.randint(2, 5)): w.one('barrel', BA, o + M @ [R.uniform(1.3, L - .3), -3.75 - R.rand() * .4], R.rand() * 6)
        for j in range(R.randint(1, 4)): w.one('crate', CR, o + M @ [-L + .4 + j * .85, 3.8 + R.rand() * .3], R.uniform(-.3, .3), k=R.uniform(.8, 1.1))
        w.one('woodpile' if R.rand() < .6 else 'bench', None, o + M @ [-L * .55, -3.9 if 'lean' not in HOUSES[k][3] else 3.9], turn[k])
    w.body['woodpile'], w.body['bench'] = WO, BE
    # ---- what grows
    N = 90000; p = np.c_[R.uniform(-84, 109, N), R.uniform(-74, 99, N)]; on, st = road(p); off = houses_off(p); bu = burnt(p); mid = np.hypot(p[:, 0] - 14, p[:, 1] - 14); clump = f2(p[:, 0], p[:, 1], .35, 100); free = (on < .25) & (off > .4) & (np.hypot(*(p - MILL).T) > 4.6)
    g = free & (R.rand(N) < np.clip((clump - .33) * 3.2, .08, 1)) & (R.rand(N) > bu * .93) & (np.abs((p - MILL) @ np.array([-STAIR[1], STAIR[0]])) > 1.2)[()] ; tu = T(5, lambda i: D.tuft(i, 38, .36 + .05 * i, .45 + .1 * i))
    for q in p[g]: i = R.randint(5); w.one('tuft_%d' % i, tu[i], q, R.rand() * 6, k=R.uniform(.75, 1.35))
    tr = dict(autumn=T(4, lambda i: D.tree(10 + i, 'autumn')), burnt=T(4, lambda i: D.tree(20 + i, 'burnt')), birch=T(2, lambda i: D.tree(30 + i, 'birch')), spruce=T(2, lambda i: D.tree(40 + i, 'spruce'))); got = np.zeros((0, 2)); trees = []
    q = p[(on < .03) & (off > 4.2) & (np.hypot(*(p - ringc).T) > 23) & (np.hypot(*p.T) > 24)]; b_ = burnt(q); away = np.hypot(q[:, 0] - 10, q[:, 1] - 10)
    for u, e, r in zip(q, b_, away):
        if R.rand() > (.9 if e > .3 else np.clip((r - 40) / 34, .008, .5)): continue
        if len(got) and np.hypot(*(got - u).T).min() < (6.5 if e > .3 else 6.0): continue
        got = np.r_[got, u[None]]; kind = 'burnt' if R.rand() < e * 1.3 else ('spruce' if u[1] > 38 and R.rand() < .28 else 'birch' if R.rand() < .28 else 'autumn'); i = R.randint(len(tr[kind])); w.one('%s_%d' % (kind, i), tr[kind][i], u, R.rand() * 6, k=R.uniform(.75, 1.2)); trees.append((u, kind))
        if len(got) > 900: break
    for u in np.c_[R.uniform(-148, 173, 5200), R.uniform(-138, 163, 5200)]:      # the wood goes on beyond the village
        if -84 < u[0] < 109 and -74 < u[1] < 99 or R.rand() < .62 or road(u[None])[0][0] > .05: continue
        kind = 'burnt' if burnt(u[None])[0] > .4 else ('spruce' if R.rand() < .3 else 'birch' if R.rand() < .25 else 'autumn'); i = R.randint(len(tr[kind])); w.one('%s_%d' % (kind, i), None, u, R.rand() * 6, k=R.uniform(.8, 1.25))
    lv = T(4, lambda i: D.fallen(i)); n = 0
    for u, kind in trees:
        if kind in ('autumn', 'birch'): [w.one('leaves_%d' % (j % 4), lv[j % 4], u + R.normal(0, 2.2, 2), R.rand() * 6, k=R.uniform(.6, 1.0)) for j in range(8)]
    q = p[(clump > .5) & (off > .15) & (bu < .3)][:3800]; [w.one('leaves_%d' % (i % 4), lv[i % 4], u, R.rand() * 6, k=R.uniform(.6, 1.0)) for i, u in enumerate(q)]
    sh = [D.shrub(1, [.56, .30, .08]), D.shrub(2, [.44, .19, .07]), D.shrub(3, [.50, .38, .12])]; q = p[free & (off > 1) & (clump > .5) & (R.rand(N) < .012) & (bu < .7) & (np.hypot(*p.T) > 15)][:260]; [w.one('shrub_%d' % (i % 3), sh[i % 3], u, R.rand() * 6, k=R.uniform(.6, 1.2)) for i, u in enumerate(q)]
    q = p[(on < .1) & (off > 1.5) & (R.rand(N) < .004)][:170]; [w.one('rock_%d' % (i % 6), rocks[i % 6], u, R.rand() * 6, float(h(u)) - .12, R.uniform(.25, .95)) for i, u in enumerate(q)]
    st_ = Body(); st_.tube('charbark', [[0, 0, -.3], [.02, 0, .4], [0, .05, 1.1], [.06, .02, 1.7]], [.42, .32, .27, .05], [.07, .06, .055], 11); n = 26; a = R.rand(n) * 6.28; st_.stamp('coal', STONE, np.eye(3), np.c_[np.cos(a) * .29, np.sin(a) * .29, R.uniform(.2, 1.1, n)], np.full((n, 3), .035), [1., .30, .05, .2], .5)
    log = Body(); log.tube('charbark', [[-2.4, 0, .16], [-.8, .12, .2], [.9, -.05, .17], [2.3, .1, .22]], [.21, .19, .17, .12], [.07, .06, .055], 9); em = Body(); n = 40; em.stamp('coal', STONE, np.eye(3), np.c_[R.normal(0, .35, (n, 2)), R.rand(n) * .06], np.full((n, 3), .045), np.where(R.rand(n, 1) < .5, [[1., .30, .05, .15]], [[.05, .045, .04, 1.]]), .5)
    q = p[(bu > .6) & (on < .05) & (off > 2)]; [w.one(*(('stump', st_) if i % 3 == 0 else ('log', log) if i % 3 == 1 else ('embers', em)), u, R.rand() * 6, k=R.uniform(.7, 1.2)) for i, u in enumerate(q[:150])]
    palisade(w); return w
def tint_(c): return D.tint(c, 1)[0]
LONG = 90      # seconds of the round that the walkers go; the sails turn eleven times in it
def yaw(d): return float(np.degrees(np.arctan2(-d[1], d[0])))      # Unreal's, for a direction on my ground
def people():
    """who stands where and does what; who walks goes a closed way, one place a second"""
    o = []; stall = lambda i, x, y: STALLS[i] + rot(np.arctan2(STALLS[i][1], STALLS[i][0]) - np.pi / 2 + 0)[:2, :2] @ [x, y]
    def stands(who, clip, p, to, rate=1.): p, to = np.array(p, float), np.array(to, float); o.append(dict(who=who, clip=clip, eye=(C_ @ np.array([*p, float(h(p))])).tolist(), yaw=yaw(to - p) - 90, rate=rate))
    def walks(who, line, speed, rounds=1, start=0.):
        l = np.asarray(line, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; t = (np.arange(LONG + 1) / LONG * rounds + start) * d[-1]; q = np.stack([np.interp(t % d[-1], d, l[:, i]) for i in (0, 1)], 1); u = np.stack([np.interp((t + .5) % d[-1], d, l[:, i]) for i in (0, 1)], 1) - np.stack([np.interp((t - .5) % d[-1], d, l[:, i]) for i in (0, 1)], 1)
        a = np.degrees(np.unwrap(np.arctan2(-u[:, 1], u[:, 0]))) - 90; o.append(dict(who=who, clip='walk', rate=float(d[-1] * rounds / LONG / speed), eye=(C_ @ np.array([*q[0], float(h(q[0]))])).tolist(), yaw=float(a[0]), way=[[*(C_ @ np.array([*p, float(h(p))])).tolist(), float(y)] for p, y in zip(q, a)])); print(who, 'walks', round(d[-1] * rounds), 'm, rate', round(o[-1]['rate'], 2))
    F = lambda x, y: FORGE + rot(.5)[:2, :2] @ [x, y]
    stands('smith', 'work', F(-.3, .42), F(-.3, -.3)); stands('grocer', 'idle', [-3.2, -6.4], [-1., 0]); stands('herbalist', 'work', stall(0, 0, .35), [0, 0]); stands('peddler', 'talk', stall(3, .1, -1.9), stall(3, 0, 0)); stands('armourer', 'talk', stall(3, 0, .3), stall(3, .1, -1.9)); stands('bram', 'talk', [-3.1, 2.5], [-4.5, 3.6]); stands('granny', 'talk', [-4.5, 3.6], [-3.1, 2.5]); stands('wenna', 'work', [6.5, -20.5], [9.5, -23])
    c = np.radians(np.linspace(0, 360, 49)); walks('farmer', ringc + np.c_[np.cos(c), np.sin(c)] * [18.9, 16.9], 1.2); r = smooth(main_w)[::4]; n = unit(np.gradient(r, axis=0)); n = np.c_[-n[:, 1], n[:, 0]]; r, n = r[r[:, 0] > -47], n[r[:, 0] > -47]; walks('woman', np.concatenate([r + n, (r - n)[::-1], (r + n)[:1]]), 1.1, 1, .3); return o
def falling():
    """leaves in the air: each a small card over its own spot; the material lets it sink, drift and tumble, then lifts it up again"""
    b = Body(); n = 420; p = np.c_[R.uniform(-45, 55, n), R.uniform(-40, 58, n)]; s = .06; V = (np.c_[p, h(p) + .02][:, None] + np.array([[-s, -s, 0], [s, -s, 0], [s, s, 0], [-s, s, 0]])).reshape(-1, 3); q = np.arange(n)[:, None] * 4; b.tris('falling', V, np.concatenate([q + [0, 1, 2], q + [0, 2, 3]]), np.repeat(np.c_[R.rand(n), R.rand(n), R.rand(n), np.ones(n)], 4, 0), np.tile([[0., 0.], [1, 0], [1, 1], [0, 1]], (n, 1)), True); return b
def smokes(w):
    """where it rises: the mouths of the chimneys whose hearth is lit, and some of the ember heaps: [x, y, z, how strong]"""
    o = []
    for k in 'fhkmj': q = HOUSES[k][3]; x, y = q['chim'][0] * q['L'] - q['L'] / 2, q['chim'][1] * 3.28; e = AT[k] + rot(turn[k])[:2, :2] @ [x, y]; o.append([*e, float(h(AT[k])) + 8.36 + .75 - abs(q['chim'][1]) * 1.24, 1.])
    o.append([*(FORGE + rot(.5)[:2, :2] @ [2.9, .55]), float(h(FORGE)) + 5.25, 1.]); e = [t for M, t in w.at.get('embers', []) if np.hypot(*(t[:2] - [10, 5])) < 62]; return o + [[*t, .4] for t in e[::4]]
def puffs(strong):
    """thirty soft cards; the material moves, turns and swells them. colour: when each one starts, its own luck, how strong"""
    b = Body(); n = 30; V = np.tile([[-.5, 0, -.5], [.5, 0, -.5], [.5, 0, .5], [-.5, 0, .5]], (n, 1)); q = np.arange(n)[:, None] * 4; c = np.repeat(np.c_[np.arange(n) / n, R.rand(n), np.full(n, strong), np.ones(n)], 4, 0); b.tris('smoke', V, np.concatenate([q + [0, 1, 2], q + [0, 2, 3]]), c, np.tile([[0., 1.], [1, 1], [1, 0], [0, 0]], (n, 1)), True); return b
if __name__ == '__main__':
    out = sys.argv[1] + '/Nguon'; os.makedirs(out, exist_ok=True); w = build(); w.body['smoke_strong'], w.body['smoke_thin'] = puffs(1.), puffs(.4); w.one('falling', falling(), z=0.); names = list(w.body); tri = 0
    for i, n in enumerate(names): w.body[n].glb('%s/m_%d.glb' % (out, i), n); tri += w.body[n].count()
    conv = lambda M, t: [float(round(v, 5)) for v in (*(C_ @ M @ C_.T).T.ravel(), *(C_ @ t))]; lamp = [C_ @ (t + M @ np.array([.72, 0, 2.33])) for M, t in w.at['lamp']]
    json.dump(dict(wide=0, meshes=[dict(name=n, kind='lang') for n in names], places=[dict(mesh=names.index(k), at=[conv(*q) for q in v]) for k, v in w.at.items()], gates=[[*(C_ @ np.array(g[:3])).tolist(), *(C_ @ np.array([g[3], g[4], 0.])).tolist(), g[5], g[6]] for g in w.gates], sails=dict(eye=(C_ @ w.sails[0]).tolist(), yaw=yaw(w.sails[1])), long=LONG, people=people(), lamps=[l.tolist() for l in lamp], hearth=[(C_ @ np.array([*FORGE, 1.3])).tolist()], smoke=[[*(C_ @ np.array(s[:3])).tolist(), s[3]] for s in smokes(w)], cams=[dict(eye=(C_ @ eye(k)[0]).tolist(), fw=(C_ @ eye(k)[1]).tolist(), fov=float(np.degrees(2 * np.arctan(.5 / eye(k)[4])))) for k in range(4)] + [dict(eye=(C_ @ np.array(e, float)).tolist(), fw=(C_ @ unit(np.array(t, float) - e)).tolist(), fov=f) for e, t, f in (([-10.5, -.6, 2.0], [4, 4.5, 1.7], 70.), ([*(FORGE + rot(.5)[:2, :2] @ [-3.6, -3.4]), 1.9], [*FORGE, 1.2], 62.), ([1, 2.5, 2.4], [*MILL, 8.8], 66.))]), open(out + '/map.json', 'w'))
    print(len(names), 'meshes', tri, 'triangles', sum(len(v) for v in w.at.values()), 'copies')
