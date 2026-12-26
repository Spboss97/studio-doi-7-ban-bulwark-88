"""Amber Vale: the forest of rung.py with the land round about it, a circle five times as large (radius 159 m, 79 400 m2). The old 126 x 126 m stay as they are in the middle.
Nine places in a ring, each with one thing of its own: Mirror Tarn and its fall (N), Elder Oak (NE), Coral Bay, open to the sea (E), the Drowned Mere (SE), Woodcutters' Camp (SSE), Dragonfall (SSW), the Standing Stones (SW), the Broken Watch (W), Lantern-cap Hollow (NW). Due south, through a pass, a headland with the chair's Oakheart Village (../lang.py, as it is) and its harbour.
rong.py [dat] [cho] [names...] -> Nguon/rong.json, r_cao.f32, r_lop_*.f32 and the new bodies. Run rung.py first."""
import json, os, sys, time, zlib
from multiprocessing import Pool
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, map_coordinates, gaussian_filter, maximum_filter, label, binary_dilation
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/lang']
import rung as r, khoi, lang as L, qua as Q, trong as TRONG, vach as V
from rung import OUT, HERE, WOOD, smooth, mix, n2, curve, inside, dist, plateau, at, limb, wander, put_rock, pole, band, stones, leafy, oak, unit, rot, fbm, Body
N, NY, HALF, TOP, LOW, RAD, HOLD = 2647, 5860, 165.375, 425.25, -307.125, 159., 60.      # the same 0.125 m between two heights as before; inside HOLD nothing changes
OLD = r.ground; OLDLIE = r.lie; LEVEL = r.LEVEL; TARN_Z, MERE_Z, SEA = 14.9, -4.4, -5.

# ---- the plan ----
def flow(p, step=.08):      # a water course: a smooth way, its height and width never overshooting
    p = np.asarray(p, float); c = curve(p[:, :2], .02); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; k = [0]
    for q in p[1:]: j = k[-1] + 1; k.append(j + int(np.argmin(np.linalg.norm(c[j:] - q[:2], axis=1))))
    u = np.linspace(0, l[-1], int(l[-1] / step)); return np.stack([np.interp(u, l, c[:, 0]), np.interp(u, l, c[:, 1]), PchipInterpolator(l[k], p[:, 2])(u), PchipInterpolator(l[k], p[:, 3])(u)], 1)
NORTH = flow([(-36, 122, 14.9, 1.6), (-32.5, 115, 14.6, 1.2), (-29.5, 109, 14.2, 1.1), (-27.4, 104.6, 13.9, 1.3), (-27, 103.6, 13.4, 1.4), (-26.7, 102.4, 7.7, 1.7), (-26.3, 101, 7.1, 2.7), (-25.8, 98, 7., 3.1), (-25.4, 94.5, 6.9, 1.8), (-26.2, 89, 6.5, 1.1), (-25.8, 82, 6., 1.1), (-23.6, 74, 5.3, 1.2), (-22, 66, 4.6, 1.3)])
EAST = flow([(46, -12, -.76, 1.7), (52, -13.5, -.77, 1.8), (58, -16.5, -.85, 1.5), (65, -21, -1.1, 1.3), (72, -26.5, -1.4, 1.3), (78.5, -32.5, -1.8, 1.4), (82.2, -37, -2., 1.5), (82.9, -37.9, -2.2, 1.6), (83.9, -39.2, -4.1, 1.9), (85.2, -41, -4.38, 2.7), (88, -45, -4.4, 3.6), (92, -50, -4.4, 4.5)])
TARN = curve([(-36, 119), (-29, 123), (-27, 130), (-31, 138), (-39, 141), (-47, 138), (-50, 131), (-45, 123)], close=True)
MERE = curve([(84, -47), (92, -41), (104, -39), (116, -42), (125, -49), (131, -60), (128, -74), (119, -86), (107, -92), (96, -91), (88, -85), (83, -75), (80, -63), (81, -54)], close=True)
SHORE = curve([(196, -52), (172, -36), (152, -29), (139, -19), (129, -6), (123, 8), (123.5, 22), (129, 35), (139, 46), (153, 54), (173, 62), (196, 80)]); HEAD = curve([(-28, -118), (-52, -140), (-72, -168), (-84, -205), (-81, -238), (-64, -266), (-36, -284), (-6, -290), (20, -287), (44, -283), (58, -276), (80, -240), (92, -222), (95, -198), (92, -170), (82, -143), (56, -128), (28, -116)], close=True); BASE = -.5; KEY = 2.; VAT = np.array([-8., -222.]); YARD = (60., -252.); QA, QB = np.array([58., -276.]), np.array([80., -240.]); QUAY = np.linspace(QA, QB, 80)      # the headland, where the village stands on it, its harbour
BAY = np.vstack([SHORE[:, :2], [(900, 900), (900, -900)]])      # the coast, and what is sea
HIGH = [('hard', curve([(-50, 107), (-43, 104.4), (-35, 103.6), (-27, 103), (-19, 103.8), (-9, 104), (3, 107), (15, 109), (28, 114), (39, 121)])), ('soft', np.array([(62, 150), (40, 175), (-60, 175), (-92, 150), (-72, 118)]))]
LOOP = curve([(-104, 38), (-114, 12), (-116, -24), (-105, -56), (-84, -78), (-60, -98), (-28, -107), (4, -110), (34, -111), (58, -105), (69, -89), (71, -68), (67, -46), (64.5, -30), (66, -16), (74, 2), (86, 22), (91, 46), (87, 70), (70, 86), (50, 91), (28, 90), (4, 87), (-14, 86.5), (-25.8, 85.6), (-40, 84), (-60, 80), (-80, 68), (-96, 52)], close=True)
WAYS = [LOOP] + [curve(q) for q in ([(-66, 31), (-77, 34.5), (-90, 38), (-104, 38)], [(64, 60), (71, 65.5), (79, 70), (87, 70)], [(-66, -45), (-73, -54), (-79, -65), (-84, -78)], [(4, -66), (4.5, -80), (3, -96), (4, -110)],
    [(69, -89), (75, -86.5), (80, -82), (84, -77.5)], [(87, 70), (92, 76), (97, 81.5), (101, 84)], [(-84, -78), (-88.5, -81), (-93, -84), (-98, -87)], [(36, -111), (37.5, -116), (38, -121), (38, -126)], [(-60, 80), (-67, 91), (-69, 102), (-62, 113), (-53, 118), (-47, 120)], [(-104, 38), (-110, 44), (-116, 50), (-119, 54)], [(-114, 12), (-118, 15), (-122, 18), (-126, 21)], [(89.5, 34), (96, 31), (104, 26), (111, 18), (114, 9)], [(-28, -107), (-34, -112), (-41, -116.5), (-47, -119.5)], [(4, -110), (-3, -116), (-9, -125), (-13, -134), (-12, -144), (-9.6, -153), (-7.7, -161), (-4.8, -169)], [(44.2, -253.05), (47.5, -254.3), (52, -254.8), (57.5, -254), (64, -250)], Q.PASS)]
EVEN = {12: 9., 14: 9., 15: 5.}
PLACE = dict(tower=(-122, 60, 13, 13), nave=(-128, 23, 13, 8.5), stones=(-101, -89, 16, 7), dragon=(-50, -123, 16, 5), camp=(38, -131, 17, 4.5), elder=(105, 90, 15, 11.5), hollow=(-84, 98, 13, 8.5))      # x, y, how wide it lies flat, how high
r.STREAM = np.vstack([NORTH, r.STREAM]); r.ROADS = r.ROADS + WAYS
ZONE = lambda x, y, cx, cy, w: np.exp(-(np.hypot(x - cx, y - cy) / w) ** 4)
def coast(x, y): d, _ = dist(SHORE, x, y); return np.where(inside(BAY, x, y), d, -d)      # metres out to sea, less than 0 on land
def head(x, y): d, _ = dist(HEAD, x, y); return np.where(inside(HEAD, x, y), d, -d)      # metres in from the foot of the headland's bank
def rim(x, y, sh=None):
    """the headland's edge: rocky bluffs with a ledge, and between them coves with a beach -> how far in from its broken line, how much of a cove (0..1), where the water meets it"""
    sh = head(x, y) if sh is None else sh; q = smooth(9, 26, dist(QUAY, x, y)[0]); s = sh + q * (5.5 * n2(x, y, .055, 91) + 1.7 * n2(x, y, .21, 92)); c = smooth(.07, .19, n2(x, y, .019, 93)) * q * smooth(-158, -178, y); return s, c, mix(mix(.9, 0., q), 3., smooth(.6, .97, c)), q
def round_(x, y): a = np.arctan2(y, x); u, v = np.cos(a) * 160, np.sin(a) * 160; return 162.3 - np.clip(9 * (n2(u, v, .035, 97) + .12), 0, 7) - 1.6 * (n2(u, v, .14, 98) + .4)      # how far out the great circle reaches
def solid(x, y):
    """metres in from the sea's edge, anywhere: the great circle, the headland, the crow's land; less than 0 in the water -> that, and how much of a sheer cliff the edge is"""
    x, y = np.asarray(x, float), np.asarray(y, float); a = round_(x, y) - np.hypot(x, y); s, c, w0, q = rim(x, y); s = np.where(y < -100, s - w0, -99); n = np.where(y > 110, Q.shore_in(x, y), -99); f = np.maximum(np.maximum(a, s), n); own = (s > a - 1.) & (y < -100); cliff = np.where(own, (1 - c) * q, 1.); bay = (x > 90) & (np.abs(y - 14) < 100); k = -coast(x, y); return np.where(bay, np.minimum(f, k), f), np.where(bay & (k < 26), smooth(12, 26, k), cliff)
_LINE = []
def line():
    """the coast as one closed walk, the sea on its right hand (east side southwards...): every quarter metre a point"""
    if not _LINE:
        st = 1.; xs, ys = np.arange(-172, 172 + st, st), np.arange(-306, 424 + st, st); F = solid(*np.meshgrid(xs, ys))[0]; f = lambda p: map_coordinates(F, [[(p[1] - ys[0]) / st], [(p[0] - xs[0]) / st]], order=1, mode='nearest')[0]; p = np.array([-150., 0.])
        def g(p): return np.array([f(p + [.6, 0]) - f(p - [.6, 0]), f(p + [0, .6]) - f(p - [0, .6])]) / 1.2
        for _ in range(60): d = g(p); p = p - d * f(p) / max(d @ d, .2) * .7
        l = [p]
        for i in range(12000):
            d = g(p); d = d / (np.linalg.norm(d) + 1e-9); q = p + np.array([-d[1], d[0]]) * -.25      # land (the rise of F) stays on the left hand
            for _ in range(3): e = g(q); q = q - np.clip(f(q) / max(e @ e, .25), -.4, .4) * e
            l.append(q); p = q
            if i > 400 and np.linalg.norm(q - l[0]) < .3: break
        q = np.array(l); q = np.stack([gaussian_filter1d(q[:, i], 4., mode='wrap') for i in (0, 1)], 1); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]; t = np.arange(0, u[-1], .22); _LINE.append(np.stack([np.interp(t, u, np.r_[q[:, i], q[0, i]]) for i in (0, 1)], 1))
    return _LINE[0]
def village(x, y):      # the height the village was laid on
    h = np.full(np.shape(x), BASE); m = (y < -112) & (np.abs(x) < 125); h[m] += L.h(np.stack([x[m], y[m]], 1) - VAT); f = np.exp(-(np.hypot(x - YARD[0], y - YARD[1]) / 12.) ** 4); f = np.maximum(f, smooth(9, 5, dist(QUAY, x, y)[0])); return mix(h, SEA + KEY - .05, f)
def high(x, y):      # the northern height: a cliff to the south that dies away at both ends, long slopes elsewhere
    p = np.vstack([q[:, :2] for _, q in HIGH]); l = np.vstack([HIGH[0][1][-1:, :2], HIGH[1][1], HIGH[0][1][:1, :2]]); l = np.vstack([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / .3))) for a, b in zip(l[:-1], l[1:])]); return np.where(inside(p, x, y), smooth(0, .55, dist(HIGH[0][1], x, y)[0]) * smooth(0, 20, dist(_L.setdefault('soft', l), x, y)[0]), 0)
_L = {}
def wide(x, y):      # the new land before roads
    rad = np.hypot(x, y); rough = n2(x, y, .11) * .9; h = 6.3 + 17 * n2(x, y, .011, 70) + 7 * n2(x, y, .031, 71) + 1.6 * n2(x, y, .11); h = h - 7.5 * np.exp(-(np.hypot(x - 104, y + 64) / 47) ** 2) - 6.5 * np.exp(-(np.hypot(x - 118, y - 14) / 42) ** 2)
    for cx, cy, w, z in PLACE.values(): h = mix(h, z + rough * .35, np.exp(-(np.hypot(x - cx, y - cy) / w) ** 6))
    a = high(x, y); h = h + a * (7.4 + n2(x, y, .1, 72) * 1.5)
    ds, i = dist(r.STREAM, x, y); h = mix(r.STREAM[i, 2] + .75 + .3 * rough, h, smooth(2.5, 13, ds)); sea = coast(x, y); gap = np.where(y < 0, smooth(17, 30, np.abs(x + 11)), smooth(5, 15, dist(WAYS[16], x, y)[0])); h = h + smooth(142, 157, rad + 8 * n2(x, y, .042, 301) + 3.2 * n2(x, y, .15, 302)) * (15 + 22 * n2(x, y, .045, 73)) * smooth(3, 24, -sea) * gap; south = y < -100; h = np.where(south, mix(h, village(x, y), np.maximum(smooth(156, 165, rad), smooth(116, 152, rad) * (1 - gap)) * smooth(-34, -14, head(x, y))), h)
    beach = SEA + np.where(sea > 0, -.075 * np.minimum(sea, 8) - 2.6 * smooth(8, 34, sea) + n2(x, y, .16, 74) * .5 * smooth(3, 10, sea), .075 * np.minimum(-sea, 17) + smooth(6, 15, -sea) * (.35 + n2(x, y, .13, 75) * 1.3)); return mix(beach, h, smooth(13, 38, -sea + 5 * n2(x, y, .06, 76))), a, ds, i
def bare(x, y): s = np.maximum(np.abs(x), np.abs(y)); w = smooth(HOLD, 80, s); h, a, ds, i = wide(x, y); return mix(OLD(x, y), h, w), w, a, ds, i
WAY_Z = None
def shored(x, y): h = bare(x, y)[0]; rough = n2(x, y, .11) * .9; return basin(basin(h, x, y, TARN, TARN_Z, 9., rough)[0], x, y, MERE, MERE_Z, 25., rough)[0]
def ways():      # every road keeps to an even slope: the land under it, smoothed along the way
    global WAY_Z
    if WAY_Z is not None: return WAY_Z
    WAY_Z = [gaussian_filter1d(shored(q[:, 0], q[:, 1]), EVEN.get(k, 6.) / .12, mode='wrap' if k == 0 else 'nearest') for k, q in enumerate(WAYS)]; v = WAY_Z[0]; loop = lambda k, e: v[dist(LOOP, at(WAYS[k][e, 0]), at(WAYS[k][e, 1]))[1][0]]
    for x, y, w in ((65, -21, 17.), (-26, 85.6, 11.)): i = np.flatnonzero(np.hypot(LOOP[:, 0] - x, LOOP[:, 1] - y) < w); v[i] = np.linspace(v[i[0]], v[i[-1]], len(i))      # level where a bridge carries the road over
    q = np.hypot(LOOP[:, 0] + 26, LOOP[:, 1] - 85.6); v += (7. - v[np.argmin(q)]) * smooth(17, 3.5, q)      # and above the brook it crosses
    for k, z in ((9, TARN_Z + .55), (10, 0), (16, 14.6)): WAY_Z[k] = np.linspace(loop(k, 0), z or WAY_Z[k][-1], len(WAYS[k]))      # up to the tarn, up to the tower: one even climb
    for k in range(1, len(WAYS)):      # a road that leaves the ring begins at the ring's height
        q = WAYS[k]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
        for e, t in ((0, s), (-1, s[-1] - s)):
            if dist(LOOP, at(q[e, 0]), at(q[e, 1]))[0][0] < 2: WAY_Z[k] = WAY_Z[k] + (loop(k, e) - WAY_Z[k][e]) * smooth(min(20, s[-1] * .7), .5, t)
    Q.PASSZ[0] = WAY_Z[16]; return WAY_Z
def basin(h, x, y, shore, z, far, rough):      # a lake lets the land come down to it
    d, _ = dist(shore, x, y); d = np.where(inside(shore, x, y), d, -d); h = mix(z + .55 + .3 * rough, h, smooth(1.5, far, -d)); h = mix(z - .12 + (h - z) * .12, h, np.where(d > 0, 0, smooth(0, 3.2, -d + n2(x, y, .5, 31) * 1.6))) - np.where(d > 0, 2.2 * smooth(0, 9, d) + .1, 0); return h, d
PAD = [(28.5, -132.5), (39., -139.6), (49., -132.8), (51.33, -263.14), (66.5, -237.14), (43.6, -124.8)]; _PADZ = []      # the log houses and the well: level ground under each
def pads(h, x, y):
    if not _PADZ: _PADZ.append(None); z = [float(np.median(ground(px + np.array([0, 2.5, -2.5, 0, 0]), py + np.array([0, 0, 0, 2.5, -2.5])))) for px, py in PAD]; _PADZ[0] = z
    if _PADZ[0] is None: return h
    for (px, py), z in zip(PAD, _PADZ[0]): d = np.hypot(x - px, y - py); h = np.where(d < 9.5, mix(z, h, smooth(4.7, 9.4, d)), h)
    return h
def ground(x, y, all_=False):
    x, y = np.asarray(x, float), np.asarray(y, float); h, w, a, ds, i = bare(x, y); rad = np.hypot(x, y); rough = n2(x, y, .11) * .9; fine = n2(x, y, .62, 5) * .22 + n2(x, y, 2.3, 9) * .06; q = [dist(l, x, y) for l in WAYS]; D = np.stack([k[0] for k in q]); dr = D.min(0); near = 1 / (D + .35) ** 3; Z = sum(m * v[k[1]] for m, v, k in zip(near, ways(), q)) / near.sum(0); sea = coast(x, y); fine = fine * mix(.3, 1, smooth(9, 26, -sea))
    h, dt = basin(h, x, y, TARN, TARN_Z, 9., rough); h, dm = basin(h, x, y, MERE, MERE_Z, 25., rough); own = np.maximum(w, smooth(60.5, 63.5, np.maximum(np.abs(x), np.abs(y)))) * np.where(y < -135, np.where(x > 40, smooth(45.5, 53, x), smooth(-160, -150, y)), 1); h = mix(h, mix(Z, h, smooth(2.2, 9, dr)), own); fine = fine * np.where(y < -150, .45, 1); way = np.exp(-(dr / 1.9) ** 4); h = h + w * (fine * (1 - .75 * way) - way * .1 - .085 * np.exp(-((dr - .72) / .17) ** 2) * (.55 + 1.1 * (n2(x, y, .35, 12) + .4)))
    for S, on, v in ((r.STREAM, (y > 58) * 1., 0), (EAST, 1., 14.)):      # beds
        s, i = dist(S, x, y); zw, hw = S[i, 2], S[i, 3] * (1 + n2(x, y, .5, 3) * .7); k = np.where(np.isin(i, (0, len(S) - 1)), 0, 1) if v else 1
        if v: h = np.where(x > 47, mix(zw + .7 + .3 * rough, h, smooth(1.8, v - 10. * np.exp(-(np.hypot(x - 65, y + 21) / 11) ** 4), s)), h)
        bed = zw - .5 - .12 * (1 - np.clip(s / hw, 0, 1)) + n2(x, y, 1.9, 21) * .28; t = smooth(.5, 1, s / (hw + .75)); h = np.where((s < 6) & (np.asarray(on) > 0), np.minimum(mix(bed, h, t), h) if v else mix(bed, h, t), h)
        if v: de, he = s, hw
    sh = head(x, y); hb = h; at_ = (sh > -60) & (sh < 34) & (y < -110)
    if np.any(at_):
        X, Y, H0 = x[at_], y[at_], h[at_]; s, c, _, q = rim(X, Y, sh[at_]); bot = SEA - 2.3 + n2(X, Y, .3, 78) * .8; old = mix(bot, H0, smooth(0, 1.8, sh[at_]))
        bluff = mix(-14., H0 + (3.6 + 5 * n2(X, Y, .045, 99)) * smooth(24, 7, s) * smooth(-160, -182, Y), smooth(-1., 0., s)); cove = mix(SEA + .115 * (np.maximum(s, -12) - 3.) + .16 * n2(X, Y, .3, 96) * smooth(1, 6, s), H0, smooth(8.5, 21, s)); hb = h.copy(); hb[at_] = mix(old, mix(bluff, cove, c), q)
    hb = np.where(sh <= -60, SEA - 2.3, hb); hb = hb - 5 * smooth(-3, -16, sh); h = mix(h, hb, smooth(156, 162, rad) * smooth(-30, -18, sh) * (y < 0))
    t = smooth(153, 163, rad) * (y > 100); q = np.zeros_like(h); far = t > 0; nn = None
    if far.any(): nn = Q.ground(x[far], y[far]); q[far] = nn[0]
    edge = round_(x, y) - rad; bays = (x > 90) & (np.abs(y - 14) < 100) & (coast(x, y) > -14); away = np.where(y < -100, smooth(-.5, -2.5, rim(x, y, sh)[0]) * np.where(rim(x, y, sh)[3] < .5, smooth(-8, -26, sh), 1), 1) if np.min(y) < -100 else 1.
    h = mix(h, -46., np.where(bays, smooth(161.5, 169, rad), smooth(0., -1., edge)) * away * (1 - t)); h = mix(h, q, t)      # past the mountains the land ends, but in the north the crow's land begins
    if np.min(y) < -110: h = pads(h, x, y)
    if not all_: return h
    dold = np.min([dist(l, x, y)[0] for l in r.ROADS], 0); dl, _ = dist(r.LAKE, x, y); dl = np.where(inside(r.LAKE, x, y), dl, -dl); up, _ = plateau(r.UP, x, y, 9.); _, si = dist(r.STREAM, x, y); hw = r.STREAM[si, 3] * (1 + n2(x, y, .5, 3) * .9)
    return h, dict(dr=dold, ds=ds, hw=hw, de=de, he=he, dl=np.maximum(np.maximum(dl, dt), dm), r=np.hypot(x * .95, y), up=np.maximum(up, a), w=w, rad=rad, sea=sea, sh=sh, edge=edge, cove=rim(x, y, sh)[1] if np.min(y) < -140 else 0 * x, north=(t, far, nn))
_H = []
def lie(x, y):
    if not _H: _H.append(np.fromfile(OUT + '/r_cao.f32', '<f4').reshape(NY, N))
    k = (N - 1) / (2 * HALF); return map_coordinates(_H[0], [(TOP - np.asarray(y, float)) * k, (np.asarray(x, float) + HALF) * k], order=1, mode='nearest')
r.ground, r.lie = ground, lie      # every sculptor of rung.py now stands on this land
def h1(i, k): v = np.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - np.floor(v)
def crags(x, y, h, st):
    """a steep slope is rock, not clay: ribs and gullies down it, beds that stand out as steps, split into blocks. Flat ground, roads, water's edge, the old map and the fortress stay as they are"""
    g = gaussian_filter(h, 5, mode='nearest'); gy, gx = np.gradient(g, st); S = np.hypot(gx, gy); k = smooth(.62, 1.05, S)
    m = (k > .01) & (np.maximum(np.abs(x), np.abs(y)) > 60)
    if not m.any(): return h
    full, x, y, h, S, k = h.copy(), x[m], y[m], h[m], S[m], k[m]; road = np.min([dist(q, x, y)[0] for q in [*WAYS, *Q.NW]], 0); k = k * smooth(2.4, 5.5, road) * smooth(60, 67, np.maximum(np.abs(x), np.abs(y))) * smooth(1.6, 4.5, dist(line(), x, y)[0]) * (solid(x, y)[0] > 0) * smooth(1.2, 3.5, np.minimum(dist(NORTH, x, y)[0], dist(EAST, x, y)[0]))
    if y.max() > 160: k = k * smooth(3., 9., -Q.gorge(x, y))
    a, b, c = n2(x, y, .10, 311), n2(x, y, .27, 312), n2(x, y, .8, 317); amp = k * np.minimum(S, 1.8); z = h + (5.5 * (.15 - np.abs(a)) + 2.6 * (.13 - np.abs(b)) + .8 * (.12 - np.abs(c)) + .16 * n2(x, y, 2.3, 313)) * amp
    def beds(z, T, warp, block, s):      # broken beds: how high, how far they stand out and where they break changes along the wall
        u = (z + warp + block) / T; i = np.floor(u); f = u - i; e = .30 + .35 * h1(i, s); p = np.where(f < e, .20 * f / e, .20 + .80 * smooth(0, 1, (f - e) / (1 - e))); return T * (p - f) * (.35 + .65 * h1(i, s + 1))
    w1, w2 = n2(x + 1.5 * b, y + 1.5 * a, .16, 316), n2(x, y, .62, 318); big = beds(z, 4.1, 5.5 * n2(x, y, .045, 314) + 1.2 * b, 1.5 * np.floor(w1 * 7) / 7, 1.); small = beds(z, 1.15, 2.6 * n2(x, y, .09, 315), .8 * np.floor(w2 * 6) / 6, 5.) * smooth(-.12, .22, n2(x, y, .13, 319)); full[m] = np.where(k > 0, z + (big * .8 + small * .75) * k, h); return full
def drain():
    """hollows in the sand that lie below the sea but have no way to it would show the water through the beach: filled"""
    f = OUT + '/r_cao.f32'; h = np.fromfile(f, '<f4').reshape(NY, N); c = (N - 1) / (2 * HALF); q = h[::2, ::2] < SEA + .10; l, _ = label(q); n = np.bincount(l.ravel()); i, j = np.mgrid[0:q.shape[0], 0:q.shape[1]]; x, y = j * 2 / c - HALF, TOP - i * 2 / c; mere = (x > 76) & (x < 136) & (y > -98) & (y < -30); bad = q & (n < 60000)[l] & ~mere; m = np.repeat(np.repeat(binary_dilation(bad, iterations=2), 2, 0), 2, 1)[:NY, :N]; h[m] = np.maximum(h[m], SEA + .26); h.tofile(f); _H.clear(); print('hollows filled: %d cells' % m.sum())
def paint(W, steep):      # rock wherever the land is steep, nothing growing or lying there; right beside it grass, not a carpet of leaves that would hang over the ledge
    wide_ = maximum_filter(steep, 15); s = maximum_filter(steep, 5); k = smooth(.80, 1.05, s); t = smooth(.95, 1.25, wide_); m = (W['Leaf'] + W['Earth']) * t * .8; W['Leaf'] = W['Leaf'] * (1 - .8 * t); W['Earth'] = W['Earth'] * (1 - .8 * t); W['Moss'] = W['Moss'] + m; W = {n: q * (1 - k) for n, q in W.items()}; W['Sand'] = W['Sand'] + k; return W
def strip(j): print("row %d" % j[0], flush=True); return strip_(j)
def strip_(j):
    v = np.linspace(-HALF, HALF, N); a, b = max(j[0] - 17, 0), min(j[1] + 17, NY); x, y = np.meshgrid(v, TOP - np.arange(a, b) * (v[1] - v[0]))
    if y.min() > 164: h, *q = Q.ground(x, y); h = crags(x, y, h, v[1] - v[0]); gy, gx = np.gradient(h, v[1] - v[0]); c = slice(j[0] - a, j[1] - a); t = np.hypot(gx, gy); return h[c].astype('<f4'), {n: w[c].astype('<f4') for n, w in paint(Q.layers(x, y, h, *q, t, None), t).items()}
    h, k = ground(x, y, True); h = crags(x, y, h, v[1] - v[0]); c = slice(j[0] - a, j[1] - a); gy, gx = np.gradient(h, v[1] - v[0]); steep = np.hypot(gx, gy); f = lambda s, o: n2(x, y, s, o); Zn = lambda n, s=1.: ZONE(x, y, PLACE[n][0], PLACE[n][1], PLACE[n][2] * s)
    trees = np.array([q[:2] for q in r.OAKS.values()] + [PLACE['elder'][:2]]); under = np.exp(-(dist(trees, x, y)[0] / 4.2) ** 2); water = np.minimum(k['ds'] - k['hw'], np.where(x > 46, k['de'] - k['he'], 99)); w = k['w']; sand = smooth(-19, -14, k['sea'] + f(.12, 77) * 14); meadow = smooth(-34, -24, k['sea']) * smooth(-12, -17, k['sea']) * w; burnt = Zn('dragon', 1.5) * w; north = smooth(70, 100, y) * w
    path = smooth(2.15, 1.05, k['dr'] + f(.7, 40) * 1.7) * (water > .3); shore = np.maximum(smooth(1.7, .2, water + f(.6, 41) * 1.6), smooth(-2.1, -.2, k['dl'] + f(.6, 42) * 2.4)); wet = np.maximum(smooth(7, 1.5, water + 1), smooth(-7, -1.5, k['dl'])); rim = smooth(24, 36, k['r'])
    moss = smooth(.02, .2, f(.21, 43) + .16 * wet + .1 * rim + .1 * k['up'] - .12 + .34 * meadow + .07 * north + .08 * Zn('stones') + .1 * Zn('hollow') - .5 * burnt - .05 * w) * .95; leaf = smooth(-.03, .16, f(.3, 44) + .2 * under + .17 * rim - .02 - .1 * w - .25 * meadow - .3 * burnt + .3 * Zn('elder', 1.6) - .2 * Zn('camp', .8)); leaf = np.maximum(leaf * .95, .12); W = {}; rest = np.ones_like(h)
    floor = np.clip(Zn('tower', .8) + Zn('nave', .9), 0, 1) * smooth(-.05, .12, f(.4, 45)) * .6; bareearth = np.clip(Zn('camp', .62) + Zn('stones', .45), 0, 1) * smooth(-.12, .05, f(.3, 46)) * .8
    town = (y < -128) & (k['sh'] > -30); on = np.zeros_like(h); 
    if town.any(): q = np.stack([x[town], y[town]], 1) - VAT; d = np.min([dist(l['line'], q[:, 0], q[:, 1])[0] - l['wide'] / 2 for l in L.ROADS], 0); d = np.minimum(d, np.hypot(*q.T) - L.PLAZA); d = np.minimum(d, L.houses_off(q) - .6); import nha_trong as NT, dong as G; d = np.minimum(d, NT.taken(x[town], y[town], .35, 1.8) + f(.42, 52)[town] * 2.4 + f(1.3, 53)[town] * .8); on[town] = np.maximum(smooth(1., -.3, d + f(.6, 48)[town] * 1.6), smooth(-.75, .05, G.tilled(x[town], y[town]) + f(1.1, 51)[town] * .5))
    out = smooth(158, 163, k['rad']) * (k['sh'] > -30); shore2 = np.maximum(smooth(SEA + 1.3, SEA + .5, h + f(.5, 47) * .6), k['cove'] * smooth(SEA + 2.6, SEA + 1.5, h + f(.35, 47) * 1.5)) * out; sand = np.maximum(sand, shore2 * smooth(.95, .6, steep)); path = np.maximum(path, np.maximum(on, np.exp(-(np.hypot(x - YARD[0], y - YARD[1]) / 13.) ** 6) * smooth(-.2, .05, f(.3, 49))) * out); moss = moss * (1 - .45 * out) * (h > SEA + .7); leaf = leaf * (h > SEA + .7) * smooth(0, -.8, k['dl']); moss = moss * smooth(0, -.8, k['dl'])
    lawn = smooth(16, 5, np.maximum(k['edge'], np.where(y < -110, k['sh'], -99))) * (h > SEA + 3) * (1 - k['cove']) * smooth(-.12, .05, f(.25, 50)); moss = np.maximum(moss, lawn * .95)
    for n, q in (('Sand', sand), ('Path', np.maximum(path, bareearth)), ('Gravel', np.maximum(shore, floor)), ('Moss', moss), ('Leaf', leaf)): W[n] = np.clip(q, 0, 1) * rest; rest = rest - W[n]
    W['Earth'] = rest; t, far, nn = k['north']
    if far.any():
        o = Q.layers(x[far], y[far], h[far], *nn[1:], steep[far], None)
        for n in W: g = W[n].copy(); g[far] = mix(W[n][far], o[n], t[far]); W[n] = g
    W = paint(W, steep); return h[c].astype('<f4'), {n: q[c].astype('<f4') for n, q in W.items()}
def land(pool, part=None):      # part: only the rows between these y (from, to, from, to ...), the rest is kept; files of a smaller land first grow to the north
    e = np.linspace(0, NY, 181 if part else 61).astype(int)
    if part:
        for f in ['r_cao'] + ['r_lop_' + n for n in ('Path', 'Gravel', 'Moss', 'Leaf', 'Earth', 'Sand')]:
            o = np.fromfile(OUT + '/%s.f32' % f, '<f4')
            if len(o) < N * NY: np.concatenate([np.zeros(N * NY - len(o), '<f4'), o]).tofile(OUT + '/%s.f32' % f)
        j = [q for q in zip(e[:-1], e[1:]) if any(q[1] > (TOP - max(w)) * 8 and q[0] < (TOP - min(w)) * 8 for w in zip(part[::2], part[1::2]))]; p = pool.map(strip, j, 1); put_ = lambda f, l: (lambda o: ([o.__setitem__(slice(*q), v) for q, v in zip(j, l)], o.tofile(f)))(np.fromfile(f, '<f4').reshape(NY, N)); put_(OUT + '/r_cao.f32', [q[0] for q in p]); [put_(OUT + '/r_lop_%s.f32' % n, [q[1][n] for q in p]) for n in p[0][1]]; drain(); print('land renewed in %d parts' % len(j)); return
    p = pool.map(strip, list(zip(e[:-1], e[1:])), 1); h = np.vstack([q[0] for q in p]); h.tofile(OUT + '/r_cao.f32')
    for n in p[0][1]: np.vstack([q[1][n] for q in p]).tofile(OUT + '/r_lop_%s.f32' % n)
    drain(); print('land %.2f .. %.2f' % (h.min(), h.max()))

# ---- bodies ----
def course(b, line, up=1.):
    """a sheet of water down its bed, a fall hangs as a curtain: u along it (metres, up and down too), v across; colour as in rung.waters"""
    s = line; t = unit(np.gradient(s[:, :2], axis=0)); q = np.stack([-t[:, 1], t[:, 0]], 1); n = 17; v = np.linspace(-1, 1, n); w = s[:, 3] + .8; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s[:, :3], axis=0), axis=1))]; flat = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s[:, :2], axis=0), axis=1))]; fall = np.abs(np.gradient(s[:, 2], flat)); soft = np.convolve(np.pad(fall, 10, 'edge'), np.ones(21) / 21, 'valid'); hang = smooth(.5, 2., soft)
    P = s[:, None, :2] + q[:, None] * (v[None] * (w * (1 - .3 * hang))[:, None])[..., None]; P = P + t[:, None] * ((n2(P[..., 0] * 2.2, np.repeat(v[None], len(s), 0) * 3, 1., 61)) * hang[:, None] * .7)[..., None]; z = s[:, 2][:, None] + n2(P[..., 0], P[..., 1], 1.3, 60) * np.clip(soft, .02, .12)[:, None] * 1.6 + hang[:, None] * .12; deep = z - lie(P[..., 0], P[..., 1])
    foam = np.clip(smooth(.03, .4, np.convolve(np.pad(fall, 30, 'edge'), np.ones(61) / 61, 'valid'))[:, None] * .95 + smooth(.22, .03, deep) * .4 + .15, 0, 1); C = np.stack([foam, np.clip(deep, 0, 1), np.zeros_like(foam), np.ones_like(foam)], -1); V = np.concatenate([P, z[..., None]], -1); m = len(s); ii, jj = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); k = (ii * n + jj).ravel(); F = np.concatenate([np.stack([k, k + n + 1, k + 1], 1), np.stack([k, k + n, k + n + 1], 1)]); X = V.reshape(-1, 3)
    if np.cross(X[F[0, 1]] - X[F[0, 0]], X[F[0, 2]] - X[F[0, 0]])[2] < 0: F = F[:, ::-1]
    A = np.zeros_like(X); f = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); [np.add.at(A, F[:, i], f) for i in range(3)]; b.add('stream', X, unit(A), F, C.reshape(-1, 4), np.stack([np.repeat(L[:, None], n, 1), v[None] * w[:, None]], -1).reshape(-1, 2)); return b
def brook(which): return course(Body(), np.vstack([NORTH, r.STREAM[len(NORTH):len(NORTH) + 4]]) if which == 'n' else EAST)
def pond(which):
    p, z = (TARN, TARN_Z) if which == 'n' else (MERE, MERE_Z); c = p.mean(0); q = c + (p[::4] - c) * 1.07; n = len(q); V = np.array([[*c, z - .012]] + [[*e, z - .012] for e in q]); i = np.arange(n); F = np.stack([np.zeros(n, int), i + 1, (i + 1) % n + 1], 1); F = F if np.cross(V[1] - V[0], V[2] - V[0])[2] > 0 else F[:, ::-1]; b = Body(); b.add('lake', V, np.tile([0, 0, 1.], (n + 1, 1)), F, (1, 1, 1), V[:, :2]); return b
def basalt(seed):      # standing pillars either side of the northern fall, stepped like organ pipes
    rs = np.random.RandomState(seed); b = Body(); q = HIGH[0][1]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    for row, (off, low, step) in enumerate(((.35, 0., 1.), (-.75, .3, 1.1), (-1.8, .62, 1.3))):
        s = rs.rand()
        while s < l[-1] - 1:
            w = rs.uniform(.8, 1.45) * step; i = min(np.searchsorted(l, s + w / 2), len(q) - 2); p = q[i]; t = unit(q[i + 1] - q[i]); o = np.array([-t[1], t[0]]); s += w * .9; o = o if o[1] > 0 else -o; c = p + o * off + rs.normal(size=2) * .12
            if np.min(np.linalg.norm(NORTH[:, :2] - c, axis=1)) < 2.1 or (row and rs.rand() < .18): continue
            foot = float(ground(at((p - o * 3)[0]), at((p - o * 3)[1]))[0]); top = float(ground(at((p + o * 1.6)[0]), at((p + o * 1.6)[1]))[0]); h = (top - foot) * (1 - low * rs.uniform(.7, 1.3)) + rs.uniform(-.1, .55) * (row == 0);
            if h > .5: put_rock(b, rs.randint(9999), (w * .56, w * .56, h / 2 + .3), np.stack([[*t, 0], [*(o if t[0] * o[1] - t[1] * o[0] > 0 else -o), 0], [0, 0, 1.]], 1) @ rot(rs.normal() * .15), (*c, foot + h / 2 - .3), np.full(3, rs.uniform(.36, .5)), n=20, cuts=9, rough=.035)
    return b
def tower(seed=3):      # a round watch-tower, one side of it fallen
    rs = np.random.RandomState(seed); b = Body(); R0 = 4.3; M, P, H = [], [], []; gap = 2.2; top = lambda a: 3. + 8.2 * smooth(-.55, .75, np.cos(a - gap - np.pi)) + .8 * np.sin(a * 5) * .6
    for k in range(34):
        z = -.35 + k * .335; n = 44; a0 = (k % 2) * np.pi / n + rs.rand() * .03
        for rr, th in ((R0, .27), (R0 - .5, .24)):
            for i in range(n):
                a = a0 + i * 2 * np.pi / n
                if z > top(a) + rs.normal() * .16: continue
                if abs(np.angle(np.exp(1j * (a + 1.2)))) < .165 and z < 2.25: continue
                if any(abs(np.angle(np.exp(1j * (a - w)))) < .06 and zz < z < zz + 1.25 for w, zz in ((-.2, 4.6), (4.2, 3.4), (5.4, 6.2), (4.7, 7.6), (.9, 2.2))): continue
                M.append(rot(a + np.pi / 2 + rs.normal() * .02)); P.append((np.cos(a) * rr, np.sin(a) * rr, z)); H.append((np.pi * rr / n * .965, th, .162))
    for i in range(20): a = 2.9 + i * .21; M.append(rot(a)); P.append((np.cos(a) * 3.05, np.sin(a) * 3.05, .1 + i * .3)); H.append((.62, .3, .1))      # the stair
    for i in range(330): a = gap + rs.normal() * .55; d = R0 + abs(rs.normal()) * 3.6 - 1.4; M.append(rot(rs.rand() * 6.3) @ np.linalg.qr(np.eye(3) + rs.normal(size=(3, 3)) * .5)[0]); P.append((np.cos(a) * d, np.sin(a) * d, .08 + max(0, 1.5 - abs(d - R0) * .5) * rs.rand())); H.append(np.array([.3, .24, .16]) * rs.uniform(.55, 1.15))
    M = np.array(M); d = np.linalg.det(M) < 0; M[d, :, 1] *= -1; stones(b, P, np.array(H), M, .46); a = -1.2; put_rock(b, 5, (.85, .34, .22), rot(a + np.pi / 2), (np.cos(a) * 4.2, np.sin(a) * 4.2, 2.42), n=14)
    for i in range(3): pole(b, (np.cos(i + 3.6) * 3.7, np.sin(i + 3.6) * 3.7, 4.2 + .1 * i), (np.cos(i * .8 + 5.3) * 3.5, np.sin(i * .8 + 5.3) * 3.5, 4.1), .13, np.array(WOOD) * .8, seed=i)
    return b
def arcade(seed, n=4, lost=()):      # a row of pointed arches along x, the wall over them worn down
    rs = np.random.RandomState(seed); b = Body(); M, P, H = [], [], []; S, w = 3.5, .5; L = n * S; crest = lambda x: 5.2 + 1.6 * np.sin(x * .55 + seed) + .7 * np.sin(x * 1.7)
    I = np.eye(3); broken = lambda x: any(abs(x - (i + .5) * S) < S * .56 for i in lost)
    for i in range(n + 1):
        for k in range(11): z = -.3 + k * .3; e = .1 if k in (0, 1, 10) else 0.; [(M.append(rot(rs.normal() * .02)), P.append((i * S + sx * (.26 + e / 2), sy * (.26 + e / 2), z)), H.append((.25 + e / 2, .25 + e / 2, .147))) for sx in (-1, 1) for sy in (-1, 1)]
    for i in range(n):
        if i in lost: continue
        a, c = i * S + w, (i + 1) * S - w; R0 = (c - a) * .92
        for cx, sg in ((a + R0, -1), (c - R0, 1)):
            for t in np.linspace(.03, np.arccos(np.clip((R0 - (c - a) / 2) / R0, -1, 1)), 8): ct, st = np.cos(t), np.sin(t); M.append(np.array([[sg * ct, 0, -st], [0, 1, 0], [st, 0, sg * ct]])); P.append((cx + sg * ct * (R0 + .17), 0, 3. + st * (R0 + .17))); H.append((.2, .42, .175))
    z = 3.2; under = [(-9., L + 9.)]
    while z < 7.6:
        x = -.5 + rs.rand() * .3; now = []
        while x < L + .5:
            l = rs.uniform(.35, .65); c = x + l / 2; i = int(np.clip(c // S, 0, n - 1)); a, e = i * S + w, (i + 1) * S - w; R0 = (e - a) * .92; hole = max(np.hypot(c - (a + R0), z - 3.) , np.hypot(c - (e - R0), z - 3.)) < R0 + .36 and a - .1 < c < e + .1
            held = sum(max(0, min(x + l, v) - max(x, u)) for u, v in under) > .5 * l
            if hole and not broken(c): now.append((x, x + l))      # the ring of the arch bears what is over it
            if not hole and held and z < crest(c) + rs.normal() * .12 and not broken(c): now.append((x, x + l)); [(M.append(rot(rs.normal() * .015)), P.append((c, y, z)), H.append((l / 2 * .97, .2, .145))) for y in (-.2, .2)]
            x += l
        z += .3; under = now
    for i in range(90): p = (rs.uniform(-1, L + 1), rs.normal() * 1.5, rs.uniform(.02, .16)); M.append(np.linalg.qr(np.eye(3) + rs.normal(size=(3, 3)) * .5)[0]); P.append(p); H.append(np.array([.29, .2, .15]) * rs.uniform(.5, 1.1))
    M = np.array(M); d = np.linalg.det(M) < 0; M[d, :, 1] *= -1; stones(b, np.array(P) - [L / 2, 0, 0], np.array(H), M, .47); return b
def flags(seed, A=6., B=13.):      # what is left of a paved floor
    rs = np.random.RandomState(seed); b = Body(); M, P, H = [], [], []
    for x in np.arange(-B / 2, B / 2, .66):
        for y in np.arange(-A / 2, A / 2, .66):
            if rs.rand() < .74 - .25 * abs(y) / A: M.append(rot(rs.normal() * .04) @ np.linalg.qr(np.eye(3) + rs.normal(size=(3, 3)) * .03)[0]); P.append((x, y, .0 + rs.normal() * .02)); H.append((.315, .315, .07))
    M = np.array(M); M *= np.sign(np.einsum('nii->ni', M))[:, None, :]; stones(b, P, np.array(H), M, .42); return b
def menhir(seed, h=1.9, runes=True):      # a standing stone, signs cut into one face that shine at night
    rs = np.random.RandomState(seed + 40); b = Body(); S, _, F = khoi._cube(26, 5.); V = S * [.62, .36, h]; z = np.clip((V[:, 2] - h * .35) / h, 0, 1); V[:, 0] *= 1 - .45 * z ** 1.5; V[:, 0] += .16 * np.sin(V[:, 2] * 1.1 + seed); V = V + (fbm(V * 1.4 + seed * 3, 5)[:, None] - .5) * unit(S) * .34; V[:, 2] += h - .55; _, inv = np.unique(np.round(S * 9973).astype(int), axis=0, return_inverse=True); inv = inv.reshape(-1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.zeros((inv.max() + 1, 3)); [np.add.at(A, inv[F[:, i]], n) for i in range(3)]; b.add('rock', V, unit(A)[inv], F, (.56, .56, .55), V[:, :2])
    if runes:
        for k in range(4):
            c = np.array([.16 * np.sin((.9 + k * .42) * 1.1 + seed), 0, .95 + k * .42])
            for j in range(rs.randint(2, 4)):
                a = rs.choice([0, .8, 1.57, 2.35]); d = np.array([np.cos(a), 0, np.sin(a)]) * .11; o = c + [rs.normal() * .05, 0, rs.normal() * .05]; near_ = V[np.argsort(np.linalg.norm(V[:, [0, 2]] - o[[0, 2]], axis=1) + 9 * (V[:, 1] > 0))[:6], 1].mean(); b.beam('shine', o - d + [0, near_ - .004, 0], o + d + [0, near_ - .004, 0], .03, .022, (.25, .70, 1.))
    return b
def lintel(seed): b = Body(); put_rock(b, 300 + seed, (2.4, .46, .3), n=30, cuts=12); return b
def altar(seed):      # two stones, a slab, candles
    b = Body(); put_rock(b, 311 + seed, (.24, .42, .4), pos=(-.65, 0, .3), n=16); put_rock(b, 317 + seed, (.24, .42, .4), pos=(.65, 0, .3), n=16); put_rock(b, 331 + seed, (1.25, .62, .13), pos=(0, 0, .8), n=26, cuts=10); rs = np.random.RandomState(seed)
    for i in range(9): x, y, h = rs.uniform(-.95, .95), rs.uniform(-.4, .4), rs.uniform(.08, .24); limb(b, 'leaf', [(x, y, .88), (x, y, .92 + h / 2), (x, y, .92 + h)], [.035, .032, .03], 10, (.86, .8, .66), 0, end=True); Q.wick(b, (x, y, .92 + h), .03)
    return b
def cabin(seed, L=6., W=4.4, open_=False):      # open_: no boards in the doorway, a leaf of its own hangs there. A log house: walls of round logs, a shake roof, a stone chimney, light in the window
    rs = np.random.RandomState(seed); b = Body(); q, h0 = .135, .25; n = 9; door, win = (.5, 1.5), (-2., -1.1)
    for k in range(n):
        z = h0 + k * q * 1.86
        for y in (-W / 2, W / 2):
            cuts = [(-L / 2 - .35, L / 2 + .35)]
            if y < 0: cuts = [(-L / 2 - .35, door[0]), (door[1], L / 2 + .35)] if k < 8 else cuts; cuts = [e for c in cuts for e in ([(c[0], win[0]), (win[1], c[1])] if c[0] < win[0] < c[1] and 3 <= k < 7 else [c])]
            [pole(b, (x0, y, z), (x1, y, z + rs.normal() * .01), q, np.array(WOOD) * rs.uniform(.75, 1.05), n=12, seed=k + x0) for x0, x1 in cuts]
        [pole(b, (x, -W / 2 - .35, z + q * .93), (x, W / 2 + .35, z + q * .93), q, np.array(WOOD) * rs.uniform(.75, 1.05), n=12, seed=k + x) for x in (-L / 2, L / 2)]
    top = h0 + n * q * 1.86; rise = 1.75
    for x in (-L / 2, L / 2):      # gables
        for k in range(7): u = (k + .5) / 7; z = top + u * rise; pole(b, (x, -W / 2 * (1 - u), z), (x, W / 2 * (1 - u), z), .125, np.array(WOOD) * rs.uniform(.75, 1.), n=10, seed=k)
    sl = np.hypot(W / 2 + .55, rise * (W / 2 + .55) / (W / 2)); ang = np.arctan2(rise, W / 2); M, P, H, C = [], [], [], []
    for sg in (-1, 1):
        for c in range(13):
            u = (c + .5) / 13; x = -L / 2 - .65 + rs.rand() * .1
            while x < L / 2 + .6:
                w = rs.uniform(.16, .34); y = sg * (W / 2 + .55) * (1 - u); z = top + rise + .16 - abs(y) * np.tan(ang); T = np.array([[1, 0, 0], [0, np.cos(ang) * -sg, np.sin(ang) * sg], [0, np.sin(ang), np.cos(ang)]]); T[:, 0] *= np.sign(np.linalg.det(T)); lift = rs.uniform(.0, .03)
                if rs.rand() > -1: M.append(T @ np.linalg.qr(np.eye(3) + rs.normal(size=(3, 3)) * .02)[0] * 1.); P.append((x + w / 2, y, z + lift)); H.append((w / 2 * .97, sl / 13 * .72, .022)); C.append(np.array((.40, .37, .34)) * rs.uniform(.6, 1.1))
                x += w
        for c in range(9): u = (c + .5) / 9; y = sg * (W / 2 + .5) * (1 - u); z = top + rise + .09 - abs(y) * np.tan(ang); b.beam('plank', (-L / 2 - .55, y, z), (L / 2 + .55, y, z), sl / 9 * 1.03, .03, np.array(WOOD) * .62, up=(0, sg * np.sin(ang), np.cos(ang)))      # boards under the shakes: no daylight between them
    M = np.array(M); d = np.linalg.det(M) < 0; M[d, :, 0] *= -1; b.stamp('plank', khoi.BOX, M, P, np.array(H), np.array(C)); pole(b, (-L / 2 - .7, 0, top + rise + .2), (L / 2 + .7, 0, top + rise + .2), .1, np.array(WOOD) * .8)
    for y in (-W / 2, W / 2): [pole(b, (x, y, top), (x, y * .02, top + rise + .1), .07, WOOD, n=8) for x in (-L / 2 - .5, L / 2 + .5)]
    for i in range(0 if open_ else 5): b.beam('plank', (door[0] + .1 + i * .2, -W / 2 + .02, .22), (door[0] + .1 + i * .2, -W / 2 + .02, 2.2), .05, .19, np.array(WOOD) * rs.uniform(.7, 1.), up=(1, 0, 0))
    [pole(b, (x, -W / 2 - .04, .1), (x, -W / 2 - .04, 2.4), .07, WOOD, n=8) for x in door]; pole(b, (door[0] - .15, -W / 2 - .05, 2.42), (door[1] + .15, -W / 2 - .05, 2.42), .08, WOOD, n=8)
    z0, z1 = h0 + 2.6 * q * 1.86, h0 + 6.6 * q * 1.86; b.box('pane', ((win[0] + win[1]) / 2, -W / 2 + .06, (z0 + z1) / 2), ((win[1] - win[0]) / 2, .01, (z1 - z0) / 2), (.62, .27, .08)); [b.beam('plank', p0, p1, .06, .06, np.array(WOOD) * .8) for p0, p1 in (((win[0], -W / 2 - .03, z0), (win[1], -W / 2 - .03, z0)), ((win[0], -W / 2 - .03, z1), (win[1], -W / 2 - .03, z1)), ((win[0], -W / 2 - .03, z0), (win[0], -W / 2 - .03, z1)), ((win[1], -W / 2 - .03, z0), (win[1], -W / 2 - .03, z1)), (((win[0] + win[1]) / 2, -W / 2 - .02, z0), ((win[0] + win[1]) / 2, -W / 2 - .02, z1)), ((win[0], -W / 2 - .02, (z0 + z1) / 2), (win[1], -W / 2 - .02, (z0 + z1) / 2)))]
    M, P, H = [], [], []
    for k in range(17):      # chimney
        w = .62 if k < 7 else .4; z = -.1 + k * .28
        for i in range(8): a = i * np.pi / 4 + k * .4; M.append(rot(a)); P.append((L / 2 + .55 + np.cos(a) * w * .6, .6 + np.sin(a) * w * .6, z)); H.append((.17, .25 if k < 7 else .17, .138))
    for i in range(26): a = i / 26 * (2 * L + 2 * W); p = (-L / 2 + a, -W / 2) if a < L else (L / 2, -W / 2 + a - L) if a < L + W else (L / 2 - (a - L - W), W / 2) if a < 2 * L + W else (-L / 2, W / 2 - (a - 2 * L - W)); M.append(rot(rs.rand() * 6)); P.append((*p, -.12 if open_ else .02)); H.append((.24, .2, .17))
    [(M.append(rot(rs.normal() * .1)), P.append((1. + rs.normal() * .05, -W / 2 - .45 - i * .4, .1 - i * .06)), H.append((.55, .2, .09))) for i in range(2)]; stones(b, P, np.array(H), np.array(M), .45); return b
def stilts(seed, A=8., B=6.6, h=2.6):      # a platform over the water that carries a house
    rs = np.random.RandomState(seed); b = Body(); [pole(b, (x, y, -h - 1.6), (x + rs.normal() * .05, y, .02), .14, np.array(WOOD) * .8, seed=x + y) for x in np.linspace(-A / 2 + .3, A / 2 - .3, 4) for y in (-B / 2 + .3, 0, B / 2 - .3)]; [pole(b, (-A / 2, y, -.08), (A / 2, y, -.08), .11, np.array(WOOD) * .85, seed=y) for y in (-B / 2 + .3, 0, B / 2 - .3)]
    x = -A / 2
    while x < A / 2: w = rs.uniform(.17, .28); b.beam('plank', (x + w / 2, -B / 2 + rs.normal() * .06, .05), (x + w / 2, B / 2 + rs.normal() * .06, .05 + rs.normal() * .008), w * .95, .05, np.array(WOOD) * rs.uniform(.7, 1.1), wob=.3); x += w
    return b
def pier(seed, L=15., W=1.7):      # along +x from the shore, z = 0 its deck
    rs = np.random.RandomState(seed); b = Body(); x = 0.
    while x < L: w = rs.uniform(.16, .27); (rs.rand() > .05) and b.beam('plank', (x + w / 2, -W / 2 + rs.normal() * .06, 0), (x + w / 2, W / 2 + rs.normal() * .06, rs.normal() * .012), w * .94, .05, np.array(WOOD) * rs.uniform(.65, 1.1), wob=.35); x += w
    [pole(b, (0, y, -.12), (L, y, -.12), .08, np.array(WOOD) * .8, seed=y) for y in (-W / 2 + .2, W / 2 - .2)]
    for i, x in enumerate(np.arange(.4, L, 2.2)):
        for y in (-W / 2 - .05, W / 2 + .05): pole(b, (x, y, -3.8), (x + rs.normal() * .05, y + rs.normal() * .04, rs.choice([.15, .5, .95])), .105, np.array(WOOD) * rs.uniform(.7, .95), seed=x + y)
    [band(b, (x, W / 2 + .05, .1), .125) for x in (4.8, 11.4)]; return b
def boat(seed, L=4.2):      # a clinker rowing boat
    rs = np.random.RandomState(seed); b = Body(); t = np.linspace(-1, 1, 25); wide_ = .74 * (1 - np.abs(t) ** 2.6); keel = -.02 + .34 * np.abs(t) ** 3; gun = .56 + .26 * np.abs(t) ** 2.4
    for sg in (-1, 1):
        for k in range(6):
            u0, u1 = k / 6, (k + 1.16) / 6
            def row(u, out): y = sg * (wide_ * np.sin(np.minimum(u, 1) * np.pi / 2) ** .75 + out); return np.stack([t * L / 2, y, keel + (gun - keel) * (1 - np.cos(np.minimum(u, 1) * np.pi / 2)) ** .9], 1)
            A, B_ = row(u0, .0 + .018), row(u1, .018 * (k % 2) + .012); V = np.vstack([A, B_, A - [0, sg * .022, 0], B_ - [0, sg * .022, 0]]); n = len(t); i = np.arange(n - 1); F = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)]); G = F[:, ::-1] + 2 * n; e = np.concatenate([np.stack([i + n, i + n + 1, i + 3 * n + 1], 1), np.stack([i + n, i + 3 * n + 1, i + 3 * n], 1)]); F = np.vstack([F, G, e]); F = F if sg < 0 else F[:, ::-1]; b.tris('plank', V, F, np.array(WOOD) * rs.uniform(.7, 1.), np.stack([V[:, 0], V[:, 2] * 2 + k], 1))
        limb(b, 'plank', np.stack([t * L / 2, sg * wide_, gun + .01], 1), np.full(25, .035), 8, np.array(WOOD) * .8, 0)
    for x in (-1.1, 0., 1.05): w = .74 * (1 - abs(2 * x / L) ** 2.6) * .93; b.beam('plank', (x, -w, .36), (x, w, .36), .24, .035, np.array(WOOD) * .95)
    for sg in (-1, 1): pole(b, (-1.2, sg * .25, .42), (1.3, sg * .5, .5), .025, np.array(WOOD) * 1.1, n=8, seed=sg); b.beam('plank', (1.2, sg * .49, .5), (1.85, sg * .56, .52), .14, .02, np.array(WOOD) * 1.1)
    return b
def plankbridge(seed, L=8., W=2.3):      # timber over a brook, along x: three beams on trestles, planks that make one even floor, posts bolted to the outer beams, rails that run from post to post
    rs = np.random.RandomState(seed); b = Body(); z = lambda x: .30 * (1 - np.minimum((2 * np.abs(x) / L), 1.12) ** 2); q = np.linspace(-L / 2 - .7, L / 2 + .7, 23); up = lambda x: unit(np.array([1.2 * x / L * 2 / L * (abs(x) < L * .56), 0, 1.]))
    for y in (-W / 2 + .16, 0, W / 2 - .16): limb(b, 'timber', np.stack([q, 0 * q + y, z(q) - .19], 1), np.full(23, .135), 14, np.array(WOOD) * .8, .05, end=True)
    x = -L / 2 - .55
    while x < L / 2 + .55: w = rs.uniform(.19, .27); m = x + w / 2; t = rs.normal() * .004; b.beam('plank', (m, -W / 2 - .06 + rs.normal() * .03, z(m) + t), (m, W / 2 + .06 + rs.normal() * .03, z(m) + t), w - .012, .07, np.array(WOOD) * rs.uniform(.72, 1.1), up=up(m), wob=.05); x += w
    n = max(3, int(round(L / 2.1)) + 1); X = np.linspace(-L / 2 - .30, L / 2 + .30, n)
    for y in (-W / 2 - .13, W / 2 + .13):
        for i, x in enumerate(X): e = i in (0, n - 1); pole(b, (x, y, z(x) - (1.5 if e else .52)), (x, y, z(x) + 1.12), .075 if e else .062, np.array(WOOD) * .95, n=11, seed=0.); e or b.beam('timber', (x, y - np.sign(y) * .42, z(x) - .16), (x, y + np.sign(y) * .02, z(x) - .16), .09, .09, np.array(WOOD) * .8)
        for u, v in zip(X[:-1], X[1:]):
            for h, r_ in ((.52, .042), (.98, .052)): k = .09; limb(b, 'timber', [(u - k, y, z(u) + h), ((u + v) / 2, y, (z(u) + z(v)) / 2 + h - .012), (v + k, y, z(v) + h)], [r_] * 3, 9, np.array(WOOD) * .95, .05, end=True)
        for x in X: [band(b, (x, y, z(x) + h), .085, k=3) for h in (.52, .98)]
    for x in ((0,) if L < 9 else (-L / 6, L / 6)):      # trestles in the bed
        for sy in (-1, 1): pole(b, (x, sy * (W / 2 - .16), z(x) - .2), (x, sy * (W / 2 + .12), -3.2), .10, np.array(WOOD) * .7, n=11, seed=0.)
        b.beam('timber', (x, -W / 2 - .1, z(x) - .36), (x, W / 2 + .1, z(x) - .36), .16, .16, np.array(WOOD) * .75)
    return b
def ribbon(b, c, half, top, low, col=(.26, .25, .235), stuff='block'):      # a solid body along a way: what fills a wall of cut stone and shows in its joints
    c = np.asarray(c, float); d = unit(np.gradient(c, axis=0)); o = np.c_[-d[:, 1], d[:, 0]] * half; n = len(c); top = np.broadcast_to(top, n); P = np.stack([np.c_[c - o, 0 * top + low], np.c_[c - o, top], np.c_[c + o, top], np.c_[c + o, 0 * top + low]], 1).reshape(-1, 3); F = []
    for i in range(n - 1):
        for k in range(3): a_, b_ = i * 4 + k, i * 4 + 4 + k; F += [[a_, b_, b_ + 1], [a_, b_ + 1, a_ + 1]]
    F += [[0, 1, 2], [0, 2, 3]] + [[4 * n - 4 + i for i in t] for t in ([0, 2, 1], [0, 3, 2])]; F = np.array(F); m = P[F[2]]; F = F if np.cross(m[1] - m[0], m[2] - m[0])[2] > 0 else F[:, ::-1]; b.tris(stuff, P, F, col); return b
def disc(b, c, R0, top, low, col=(.26, .25, .235), stuff='block', n=48):
    w = np.linspace(0, 2 * np.pi, n, endpoint=False); q = np.c_[c[0] + np.cos(w) * R0, c[1] + np.sin(w) * R0]; P = np.vstack([np.c_[q, np.full(n, top)], np.c_[q, np.full(n, low)], [[*c, top]]]); i = np.arange(n); j = (i + 1) % n; b.tris(stuff, P, np.vstack([np.c_[i, j, np.full(n, 2 * n)], np.c_[i, i + n, j + n], np.c_[i, j + n, j]]), col); return b
def lane_fence():
    """a low fence either side of the two roads into the village, one body, built where it stands: a post every two metres, two rails from post to post, whatever way the ground goes"""
    rs = np.random.RandomState(12); b = Body(); K = np.array(WOOD)
    for q, lo, hi in ((WAYS[14], 9., 47.), (WAYS[15], 1., 9.)):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]; m = int(round((hi - lo) / 2.05)) + 1; t = np.linspace(lo, hi, m); c = np.stack([np.interp(t, l, q[:, i]) for i in (0, 1)], 1); d = unit(np.gradient(c, axis=0)); o = np.c_[-d[:, 1], d[:, 0]]
        for s in (-1, 1):
            e = c + o * s * 3.5; g = lie(e[:, 0], e[:, 1]); H = g + rs.uniform(.98, 1.08, m); [pole(b, (*e[i], g[i] - .55), (*e[i], H[i]), .068 + rs.rand() * .012, K * rs.uniform(.75, .95), n=10, seed=0.) for i in range(m)]
            for i in range(m - 1):
                u, v = np.r_[e[i], g[i]], np.r_[e[i + 1], g[i + 1]]; k = unit(v - u) * .10
                for h in (.44, .84): dz = [rs.uniform(-.02, .02) for _ in (0, 1)]; limb(b, 'timber', [u - k + [0, 0, h + dz[0]], (u + v) / 2 + [0, 0, h - .015], v + k + [0, 0, h + dz[1]]], [.043, .046, .04], 8, K * rs.uniform(.85, 1.05), .06, end=True)
            for i in range(m): [band(b, (*e[i], g[i] + h), .08, k=2) for h in (.44, .84)]
    return b
def well(seed):
    rs = np.random.RandomState(seed); b = Body(); M, P, H = [], [], []
    for k in range(5):
        for i in range(13): a = (i + k * .5) * 2 * np.pi / 13; M.append(rot(a + np.pi / 2)); P.append((np.cos(a) * .82, np.sin(a) * .82, -.12 + k * .24)); H.append((.2, .17, .117))
    stones(b, P, np.array(H), np.array(M), .47); b.tube('iron', [(0, 0, .35), (0, 0, .352)], [.66, .66], (.02, .03, .04), 20)
    for y in (-.95, .95): pole(b, (0, y, -.3), (0, y, 2.15), .075, WOOD, seed=y)
    pole(b, (0, -1.05, 1.55), (0, 1.25, 1.55), .07, WOOD); limb(b, 'rope', [(.02, .1, 1.5), (.03, .1, 1.), (.02, .1, .75)], [.015] * 3, 6, (.45, .38, .28), 0); b.tube('plank', [(.02, .1, .5), (.02, .1, .62), (.02, .1, .76)], [.11, .125, .135], WOOD, 12)
    for sg in (-1, 1):
        for i in range(9): y = -1.3 + i * .29; b.beam('plank', (0, y + .14, 2.55), (sg * .95, y + .14, 2.02), .27, .03, np.array(WOOD) * rs.uniform(.6, 1.), wob=.3)
    return b
def fire(seed):      # a ring of stones, crossed logs, flames
    rs = np.random.RandomState(seed); b = Body()
    for i in range(13): a = i * .483; put_rock(b, 60 + i, (.17, .14, .13), rot(a), (np.cos(a) * .72, np.sin(a) * .72, .05), (.35, .34, .33), n=10, cuts=9)
    for i in range(7):      # logs leaning together: wood outside, burnt through where the fire has them
        a = i * .9 + rs.normal() * .12; p, q = np.array((np.cos(a) * .58, np.sin(a) * .58, .03)), np.array((-np.cos(a + .5) * .10, -np.sin(a + .5) * .10, rs.uniform(.42, .64))); k = rs.uniform(.28, .42); pole(b, p, p + (q - p) * k, .056, (.16, .13, .11), n=9, seed=i); o = Body(); pole(o, p + (q - p) * (k - .03), q, .052, n=9, seed=i); b.join(Q.burnt(o))
    Q.coals(b, (0, 0, .03), .46, 54, 7, .06); [Q.coals(b, (np.cos(a) * .3, np.sin(a) * .3, .22), .02, 1, i, .05) for i, a in enumerate(np.arange(7) * .9)]
    return b
def woodpile(seed):
    rs = np.random.RandomState(seed); b = Body()
    for k in range(5):
        for i in range(9 - k): rr = rs.uniform(.09, .13); y = (i - (8 - k) / 2) * .245; z = .1 + k * .205; pole(b, (-.62 + rs.normal() * .05, y, z), (.62 + rs.normal() * .05, y, z), rr, np.array(WOOD) * rs.uniform(.6, 1.), n=11, seed=i + k * 9)
        for sx in (-1, 1): [b.tube('cut', [(sx * .672, (i - (8 - k) / 2) * .245, .1 + k * .205), (sx * .676, (i - (8 - k) / 2) * .245, .1 + k * .205)], [.1, .001], (.62, .5, .36), 11) for i in range(9 - k)]
    return b
def relic(kind):      # what an old battle left: 0 spears, 1 a banner, 2 shield and sword
    rs = np.random.RandomState(kind + 80); b = Body(); K = (.34, .3, .27)
    def spear(p, d, L=2.5): p, d = np.array(p, float), unit(np.array(d, float)); e = p + d * L; pole(b, p, e, .022, np.array(WOOD) * .8, n=8); s = unit(np.cross(d, [.3, .8, .1])); V = [e, e + d * .12 + s * .055, e + d * .42, e + d * .12 - s * .055, e + d * .1 + np.cross(s, d) * .015, e + d * .1 - np.cross(s, d) * .015]; b.tris('iron', V, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]], K)
    if kind == 0: [spear((rs.normal() * .5, rs.normal() * .5, -.3), (rs.normal() * .45, rs.normal() * .45, 1), rs.uniform(1.9, 2.7)) for i in range(4)]
    if kind == 1:
        pole(b, (0, 0, -.4), (.35, .05, 3.7), .04, np.array(WOOD) * .8, n=10); pole(b, (.28, -.5, 3.4), (.36, .62, 3.42), .025, WOOD, n=8); m, n = 22, 16; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); y = -.45 + u; z = 3.38 - v * (1.7 + .35 * np.sin(u * 9) + .3 * np.sin(u * 23)); x = .3 + .16 * np.sin(v * 5 + u * 3) * v + .1 * v; V = np.stack([x, y, z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); k = (i * n + j).ravel(); keep = rs.rand(len(k)) > .1 * (V[k, 2] < 2.6); k = k[keep]; F = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)]); b.tris('leaf', V, F, np.array((.40, .07, .05)) * (1 - .4 * v.reshape(-1, 1)), np.stack([u, v], -1).reshape(-1, 2), True)
    if kind == 2:
        a = np.linspace(0, 2 * np.pi, 25)[:-1]; T = np.linalg.qr(np.array([[1, .2, .5], [0, 1, .3], [-.6, .1, 1.]]))[0]; T = T * np.sign(np.diag(T)); ring = lambda q, h: np.stack([np.cos(a) * q, np.sin(a) * q, 0 * a + h], 1) @ T.T + [0, 0, .22]; V = np.vstack([ring(.02, .1), ring(.12, .08), ring(.14, .04), ring(.46, .0), ring(.46, -.03), ring(.02, -.02)]); n = 24; i = np.arange(n); F = np.vstack([np.concatenate([np.stack([i + k * n, i + (k + 1) * n, (i + 1) % n + (k + 1) * n], 1), np.stack([i + k * n, (i + 1) % n + (k + 1) * n, (i + 1) % n + k * n], 1)]) for k in range(5)]); b.tris('plank', V, F, np.array(WOOD) * .8, V[:, :2]); b.tris('iron', np.vstack([ring(.02, .115), ring(.13, .09)]), F[:2 * n], K); s = np.array([.7, .3, 0]); d = unit(np.array([.12, .1, 1.])); b.beam('iron', s - d * .2, s + d * .75, .055, .012, (.4, .38, .36)); b.beam('iron', s + d * .75 - [.12, 0, 0], s + d * .75 + [.12, 0, 0], .03, .03, K); pole(b, s + d * .75, s + d * .95, .018, WOOD, n=7)
    return b
BONE = (.62, .58, .50)
def dragon(seed):      # its bones, half sunk in the earth: spine along x, the skull at +x
    rs = np.random.RandomState(seed); b = Body(); t = np.linspace(0, 1, 90); p = np.stack([(t - .5) * 21, 1.7 * np.sin(t * 5.2) * (1 - t * .3), .12 + 2.35 * np.exp(-((t - .57) / .17) ** 2) + .5 * smooth(.8, 1, t)], 1); d = unit(np.gradient(p, axis=0)); s = unit(np.cross(d, [0, 0, 1.])); u = np.cross(s, d); girth = .1 + .3 * np.exp(-((t - .57) / .27) ** 2)
    for i in range(0, 90, 2):
        g = girth[i]; T = np.stack([d[i], -s[i], u[i]], 1); put_rock(b, 900 + i, (.13, g * .8, g * .75), T, p[i], np.array(BONE) * rs.uniform(.8, 1.1), n=10, cuts=10); limb(b, 'bone', wander(rs, p[i], u[i] - d[i] * .45, g * rs.uniform(2.2, 3.1), 5, .06), np.linspace(g * .3, g * .08, 6), 8, BONE, .1, end=True)
    b.p['bone'] = b.p.get('bone', []) + b.p.pop('rock', [])
    for k, i in enumerate(range(37, 70, 3)):      # ribs
        size = 2.75 * np.exp(-((k - 5) / 6.) ** 2)
        for sg in (-1, 1):
            if (k, sg) in ((2, 1), (8, -1)): continue
            a = np.linspace(0, rs.uniform(2.2, 2.75), 22); q = p[i] + s[i] * sg * (np.sin(a) * size * .82)[:, None] + u[i] * (np.cos(a) * .55 * size - .55 * size)[:, None] - np.array([0, 0, 1]) * (a ** 1.5 * size * .33)[:, None] - d[i] * (a * .28)[:, None]; limb(b, 'bone', q, np.linspace(.125, .05, 22), 12, np.array(BONE) * rs.uniform(.85, 1.1), .16, end=True)
    for sg in (-1, 1):      # the long bones of the wings, spread on the ground
        o = p[60]; w = np.array([o + s[60] * sg * .4, o + s[60] * sg * 2.6 + [-.9, 0, .5], o + s[60] * sg * 4.8 + [.6, 0, -1.2], o + s[60] * sg * 6.2 + [1.4, 0, -2.2]]); limb(b, 'bone', curve(w[:, :], .15), np.linspace(.2, .11, len(curve(w, .15))), 12, BONE, .14)
        for j in range(4): e = w[3 if j else 2] + [-(1.8 + j * 1.6), sg * (4.6 - j * .9), -.1]; m = (w[3] + e) / 2 + [.6, sg * .7, .55]; c = curve([w[3], (w[3] * 2 + m) / 3 + [0, 0, .2], m, e], .15); limb(b, 'bone', c, np.linspace(.1, .02, len(c)), 9, np.array(BONE) * .95, .1)
    h = p[-1]; f = unit(d[-1] * [1, 1, 0] + [0, 0, -.12]); q = unit(np.cross(f, [0, 0, 1.])); v = np.cross(q, f); T = np.stack([f, -q, v], 1); at_ = lambda x, y, z: h + T @ np.array([x, y, z], float); L = Body()
    put_rock(L, 951, (.62, .52, .44), T, at_(.35, 0, .1), BONE, n=30, cuts=12); put_rock(L, 953, (.95, .3, .2), T, at_(1.35, 0, .02), BONE, n=30, cuts=14); put_rock(L, 957, (1.05, .27, .1), T @ np.array([[np.cos(.22), 0, np.sin(.22)], [0, 1, 0], [-np.sin(.22), 0, np.cos(.22)]]), at_(1.15, 0, -.45), BONE, n=24, cuts=10); [put_rock(L, 960 + i, (.24, .13, .12), T, at_(.75, sg * .38, .32), np.array(BONE) * .95, n=12) for i, sg in enumerate((-1, 1))]
    b.p['bone'] += L.p['rock']
    for sg in (-1, 1):
        [limb(b, 'bone', curve([at_(.1, sg * .3, .4 - k * .16), at_(-.5, sg * (.5 + k * .1), .75 - k * .3), at_(-1.2, sg * (.62 + k * .2), .85 - k * .4), at_(-1.9 + k * .5, sg * (.55 + k * .25), .7 - k * .35)], .08), np.linspace(.13 - k * .03, .02, len(curve([at_(.1, sg * .3, .4 - k * .16), at_(-.5, sg * (.5 + k * .1), .75 - k * .3), at_(-1.2, sg * (.62 + k * .2), .85 - k * .4), at_(-1.9 + k * .5, sg * (.55 + k * .25), .7 - k * .35)], .08))), 12, np.array(BONE) * .7, .2, end=True) for k in range(3)]
        [limb(b, 'bone', [at_(x, sg * .22, -.1), at_(x + .02, sg * .23, -.2), at_(x + .05, sg * .22, -.3)], [.035, .024, .003], 7, (.75, .72, .62), 0) for x in np.linspace(.75, 2.15, 9)]
    return b
def caps(seed):      # tall mushrooms that shine blue
    rs = np.random.RandomState(seed + 60); b = Body()
    for i in range(rs.randint(4, 7)):
        a = i * 2.4 + rs.rand(); H = rs.uniform(.7, 1.3) if i else rs.uniform(1.8, 2.9); o = np.array([np.cos(a), np.sin(a), 0]) * (0 if i == 0 else rs.uniform(.6, 1.3)); q = wander(rs, o - [0, 0, .1], (rs.normal() * .14, rs.normal() * .14, 1), H, 10, .07, .04); limb(b, 'leaf', q, np.linspace(.1, .055, 11) * (.6 + H * .45), 14, (.62, .60, .55), .1); c = q[-1]; W = H * rs.uniform(.3, .42); n = 28; w = np.linspace(0, 2 * np.pi, n + 1); rr = W * (1 + .06 * np.sin(w * 5 + seed)); tip = unit(q[-1] - q[-3])
        def lathe(stuff, prof, col, flip): V = np.stack([np.stack([np.cos(w) * rr * k, np.sin(w) * rr * k, np.full(n + 1, z * W)], 1) for k, z in prof]); V = V.reshape(-1, 3) + c + np.outer(V.reshape(-1, 3)[:, 0], [0, 0, tip[0]]); m = len(prof); ii, jj = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); k = (ii * (n + 1) + jj).ravel(); F = np.concatenate([np.stack([k, k + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + n + 1], 1)]); C = np.repeat(np.array(col, float) * .42, n + 1, 0); b.tris(stuff, V, F[:, ::-1] if flip else F, C, V[:, :2], True)
        lathe('shine', [(1., -.22), (.97, -.05), (.85, .14), (.62, .30), (.34, .39), (.02, .42)], [(.30, .85, 1.), (.16, .62, .95), (.10, .42, .80), (.09, .34, .70), (.10, .36, .72), (.12, .4, .75)], False); lathe('shine', [(1., -.22), (.7, -.08), (.1, .02)], [(.3, .85, 1.), (.22, .62, .75), (.2, .5, .6)], True)
    return b
def drift(kind):      # leaves that fall for ever (their stuff moves them), or fire-flies: 24 m square, 10 m high
    rs = np.random.RandomState(5 + (kind == 'fly')); b = Body(); n = 420 if kind == 'drift' else 150; P = np.stack([rs.uniform(-12, 12, n), rs.uniform(-12, 12, n), np.full(n, 10.) if kind == 'drift' else rs.uniform(.5, 3.6, n)], 1); C = np.stack([rs.rand(n), rs.rand(n), rs.rand(n)], 1)
    if kind == 'drift': r.leaves(b, 'drift', P, rs.normal(size=(n, 3)), rs.uniform(.07, .11, n), ('elm', 'brown', 'maple', 'red'), C, .25, rs, plain=True)
    else: V = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1.)]) * .022; F = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]); b.add('fly', (P[:, None] + V[None]).reshape(-1, 3), np.tile(unit(V), (n, 1)), (F[None] + np.arange(n)[:, None, None] * 6).reshape(-1, 3), np.repeat(C, 6, 0), np.zeros((n * 6, 2)))
    return b
def sea():
    """the sea all round the land: finely woven in the bay and about the headland, wide outside. uv = (metres from the water's edge, depth in metres)"""
    b = Body()
    def sheet(X, Y, take):
        rad = np.hypot(X, Y); c, sh = coast(X, Y), head(X, Y); land_ = (np.abs(X) < HALF - .3) & (Y > LOW + .3) & (Y < TOP - .3); deep = np.where(land_, SEA - lie(X, Y), 40.); fs, cl = solid(X, Y); d = -fs - 1.6 * cl; d = np.clip(np.where((X > 95) & (Y > -60) & (Y < 90) & (rad >= 176), np.minimum(c, 60), d), -9, 60); ok = (d > -2.6) | (deep > -.3); n = X.shape[1]; i, j = np.meshgrid(np.arange(X.shape[0] - 1), np.arange(n - 1), indexing='ij'); k = (i * n + j).ravel(); o = (ok & (rad > 95)).ravel(); q = [k, k + 1, k + n, k + n + 1]; mx, my = X.ravel()[q].mean(0), Y.ravel()[q].mean(0); k = k[(o[q].any(0)) & take(mx, my)]; F = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)]); u, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 3); V = np.stack([X, Y, np.full(X.shape, SEA)], -1).reshape(-1, 3)[u]; b.add('sea', V, np.tile([0, 0, 1.], (len(V), 1)), F, (1, 1, 1), np.stack([d.ravel()[u], deep.ravel()[u]], 1))
    boxes = ((100, 172, -48, 80), (-104, 120, -312, -128), (-166, 166, 100, 430)); hit = lambda x, y: np.any([(x > a) & (x < c) & (y > e) & (y < g) for a, c, e, g in boxes], 0)
    for a, c, e, g in boxes: st = .45 if g < 200 else .8; v, w = np.linspace(a, c, int((c - a) / st)), np.linspace(e, g, int((g - e) / st)); sheet(*np.meshgrid(v, w), lambda x, y: x > -1e9)
    def far(k):
        l = list(k)
        while l[-1] < 2600: l.append(l[-1] + max(8, (l[-1] - 190) * .3))
        l = l[::-1]
        while l[-1] > -2600: l.append(l[-1] - max(8, (-l[-1] - 320) * .3))
        return np.array(sorted(l))
    mid = lambda a, c: np.linspace(a, c, max(2, int((c - a) / 7)))[:-1]; xs = far(np.r_[mid(-166, -104), mid(-104, 100), mid(100, 120), mid(120, 172), 172.]); ys = far(np.r_[mid(-312, -128), mid(-128, -48), mid(-48, 80), mid(80, 100), mid(100, 430), 430.]); sheet(*np.meshgrid(xs, ys), lambda x, y: ~hit(x, y)); return b
def quay(seed, A=41., B=4.4):      # a wall of cut stone in the water, paved on top; along x, its face at -y
    rs = np.random.RandomState(seed); b = Body(); M, P, H = [], [], []
    for k in range(11):
        z = -.17 - k * .33; x = -A / 2 - rs.rand() * .4
        while x < A / 2: w = rs.uniform(.5, 1.05); M.append(rot(rs.normal() * .012)); P.append((x + w / 2, -B / 2 - .02 * k + rs.normal() * .02, z)); H.append((w / 2 * .975, .3, .16)); x += w
        for x in (-A / 2, A / 2): [(M.append(rot(rs.normal() * .012)), P.append((x, y, z)), H.append((.3, .42, .16))) for y in np.arange(-B / 2 + .5, B / 2, .87)]
    x = -A / 2 - .2
    while x < A / 2 + .2: w = rs.uniform(.8, 1.4); M.append(rot(rs.normal() * .01)); P.append((x + w / 2, -B / 2 + .02, .06)); H.append((w / 2 * .98, .42, .13)); x += w
    stones(b, P, np.array(H), np.array(M), .5); M, P, H = [], [], []
    for x in np.arange(-A / 2, A / 2, .5):
        y = -B / 2 + .48
        while y < B / 2: w = rs.uniform(.35, .62); M.append(rot(rs.normal() * .03)); P.append((x + rs.normal() * .02, y + w / 2, -.06 + rs.normal() * .012)); H.append((.24, w / 2 * .97, .1)); y += w
    stones(b, P, np.array(H), np.array(M), .42)
    ribbon(b, [(-A / 2 + .12, .12), (0, .12), (A / 2 - .12, .12)], B / 2 - .22, -.04, -3.7)      # solid behind its face: no water between the flags
    for x in np.arange(-A / 2 + 2, A / 2, 4.2): pole(b, (x, -B / 2 + .35, -.2), (x + rs.normal() * .02, -B / 2 + .35, .62), .13, np.array(WOOD) * .75, n=14, seed=x); band(b, (x, -B / 2 + .35, .34), .15)
    return b
def road_stones():      # cobbles that lead from the woods to the village's north gate, thicker and thicker, and from its south-east gate to the quay
    rs = np.random.RandomState(8); b = Body(); P, H, A = [], [], []
    for q, w, full in ((WAYS[14], 4.4, lambda y, x: smooth(-122, -150, y)), (WAYS[15], 5.2, lambda y, x: 1. + 0 * y)):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]; t = np.arange(.1, l[-1], .245); c = np.stack([np.interp(t, l, q[:, i]) for i in (0, 1)], 1); d = unit(np.gradient(c, axis=0)); o = np.c_[-d[:, 1], d[:, 0]]
        for i in range(len(t)): k = rs.uniform(.24, .46, 22); u = np.cumsum(k) - k / 2 - w / 2; g = u < w / 2; u, k = u[g], k[g]; p = c[i] + np.outer(u, o[i]) + rs.normal(0, .005, (len(u), 2)); edge = np.clip((w / 2 - np.abs(u)) / .9, 0, 1); keep = n2(p[:, 0], p[:, 1], .45, 70) + .5 + .55 * edge - .30 > .95 - .95 * full(p[:, 1], p[:, 0]) + .1 * rs.rand(len(u)); P.append(p[keep]); H.append(np.c_[k[keep] / 2 - .007, np.full(keep.sum(), .117), np.full(keep.sum(), .1)]); A.append(np.full(keep.sum(), np.arctan2(o[i, 1], o[i, 0])))
    P, H, A = np.concatenate(P), np.concatenate(H), np.concatenate(A); z = lie(P[:, 0], P[:, 1]); gx = (lie(P[:, 0] + .4, P[:, 1]) - lie(P[:, 0] - .4, P[:, 1])) / .8; gy = (lie(P[:, 0], P[:, 1] + .4) - lie(P[:, 0], P[:, 1] - .4)) / .8; up = unit(np.stack([-gx, -gy, np.ones(len(P))], 1)); x = np.stack([np.cos(A), np.sin(A), 0 * A], 1); x = unit(x - up * (x * up).sum(1, keepdims=True)); M = np.stack([x, np.cross(up, x), up], -1); stones(b, np.c_[P, z - .062 + rs.rand(len(P)) * .009], H, M, .36); return b
MOLE = curve([QA + (QA - QB) / np.linalg.norm(QA - QB) * t + np.array([-1.62, .99]) for t in (-1.5, 3.)] + [(56.4, -285.2), (63, -290.6), (73, -293.6), (83.6, -291.8), (90.2, -287.6), (93.6, -285)], .06)[:, :2]; BEACON = np.array([96.5, -282.5])
def mole(seed, w=3.2):
    """the stone way out to the lighthouse, laid where it stands (z = 0 the quay's top): walls of cut stone in the sea, flags on them, a kerb, a round floor about the tower"""
    rs = np.random.RandomState(seed); b = Body(); M, P, H = [], [], []; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(MOLE, axis=0), axis=1))]; at2 = lambda t: np.stack([np.interp(t, l, MOLE[:, i]) for i in (0, 1)], -1); end = l[np.argmax(np.linalg.norm(MOLE - BEACON, axis=1) < 4.4)]; top = lambda t: -.45 * smooth(4, 16, t)
    way = lambda t: unit(at2(np.minimum(t + .3, l[-1])) - at2(np.maximum(t - .3, 0)))
    for t in np.arange(.2, end, .46):
        d = way(t); o = np.array([-d[1], d[0]]); a = np.arctan2(d[1], d[0]); c = at2(t); y = -w / 2 + .3 - rs.rand() * .2
        while y < w / 2 - .25: k = min(rs.uniform(.42, .85), w / 2 - .2 - y); k > .15 and (M.append(rot(a + rs.normal() * .02)), P.append((*(c + o * (y + k / 2)), top(t) - .07 + rs.normal() * .012)), H.append((.222, k / 2 * .97, .1))); y += k
    for s in (-1, 1):
        for k in range(12):
            t = rs.rand() * .5
            while t < end: g = rs.uniform(.6, 1.15); m = t + g / 2; d = way(m); o = np.array([-d[1], d[0]]) * s; k == 0 and M.append(rot(np.arctan2(d[1], d[0]))) or k and M.append(rot(np.arctan2(d[1], d[0]) + rs.normal() * .015)); P.append((*(at2(m) + o * (w / 2 - .12 + .035 * k)), top(m) + (.06 if k == 0 else -.30 - (k - 1) * .33))); H.append((g / 2 * .98, .27 if k else .24, .15 if k == 0 else .162)); t += g
    z = -.45; cx, cy = BEACON
    for r0, r1, n in ((1.9, 2.75, 16), (2.78, 3.6, 22), (3.62, 4.4, 28)): [(M.append(rot(a + np.pi / 2)), P.append((cx + np.cos(a) * (r0 + r1) / 2, cy + np.sin(a) * (r0 + r1) / 2, z - .07 + rs.normal() * .012)), H.append((np.pi * (r0 + r1) / 2 / n * 1.01, (r1 - r0) / 2 * .98, .1))) for a in np.arange(n) * 2 * np.pi / n + rs.rand()]
    e = at2(end) - BEACON; open_ = np.arctan2(e[1], e[0])
    for k in range(12):
        n = 30; rr = 4.42 + .035 * k
        for a in (np.arange(n) + .5 * (k % 2)) * 2 * np.pi / n:
            if k == 0 and abs(np.angle(np.exp(1j * (a - open_)))) < .42: continue
            M.append(rot(a + np.pi / 2)); P.append((cx + np.cos(a) * rr, cy + np.sin(a) * rr, z + (.06 if k == 0 else -.30 - (k - 1) * .33))); H.append((np.pi * rr / n * .985, .27, .15 if k == 0 else .162))
    t = np.arange(-.2, end + .5, .4); ribbon(b, at2(t), w / 2 - .22, top(t) - .045, -6.5); disc(b, BEACON, 4.42, z - .045, -6.5)      # solid within: mortar in the joints, no water
    stones(b, P, np.array(H), np.array(M), .5); return b
_P = {}
def painted(n, x, y):      # how much of one layer lies there
    if n not in _P: _P[n] = np.fromfile(OUT + '/r_lop_%s.f32' % n, '<f4').reshape(NY, N)
    k = (N - 1) / (2 * HALF); return map_coordinates(_P[n], [(TOP - np.asarray(y, float)) * k, (np.asarray(x, float) + HALF) * k], order=1, mode='nearest')
_SHUT = []
def girdle(lie):      # along the whole coast: line, way out, brow, how much of the wall of beds stands there, and 0 where it begins or stops, 1 from five metres on. Gaps under three metres are walled
    if not _SHUT:
        from scipy.ndimage import grey_closing
        l = line(); m = len(l); d = unit(np.gradient(np.take(l, np.arange(-40, m + 40), axis=0, mode='wrap'), axis=0))[40:-40]; o = np.c_[d[:, 1], -d[:, 0]]; tp = np.max([lie(*(l - o * w).T) for w in (-1.2, -.8, -.4, 0., .25, .5, .75)], 0); tp = np.maximum(gaussian_filter1d(tp, 3, mode='wrap'), gaussian_filter1d(tp, 1, mode='wrap')); cl = solid(*(l - o * .5).T)[1]; q = rim(*(l - o * .5).T)[3]; w = smooth(SEA + .55, SEA + 1.0, tp) * smooth(.15, .4, np.where(l[:, 1] < -165, q, cl)); w = grey_closing(w, 13, mode='wrap'); H_ = [lie(*(l - o * u).T) for u in (0., .75, 1.5)]; own = grey_closing(((H_[0] < SEA + .4) & (H_[2] - H_[1] > .9)).astype(np.uint8), 13, mode='wrap') > 0; own &= gaussian_filter1d(own * 1., 6, mode='wrap') > .3      # own: a slope that goes down into the water by itself wants no wall before it; the walls on either side run on into it
        for k in range(1, 40): tp = np.maximum(tp, np.maximum(np.roll(tp, k), np.roll(tp, -k)) - .5 * k)      # no step in the brow steeper than two to one: the skin would be dragged long there
        off = np.r_[w, w, w] <= .06; w = np.where(own, 0, w); i = np.arange(3 * m); a = np.maximum.accumulate(np.where(off, i, -10 ** 6)); c = np.minimum.accumulate(np.where(off, i, 10 ** 6)[::-1])[::-1]; _SHUT.append((l, o, tp, w, smooth(0, 5., np.minimum(i - a, c - i)[m:2 * m] * .25 - .4), own))
    return _SHUT[0]
def cliffs(i, n):
    """a stretch of the coast: the wall of beds before the land's edge"""
    l, o, tp, w, fold, own = girdle(lie); m = len(l); k = np.arange(i * m // n - 1, (i + 1) * m // n + 1) % m; p, o, tp, w, fold, own = [q[k] for q in (l, o, tp, w, fold, own)]; b = Body(); on = np.flatnonzero(w > .02)
    for g in np.split(on, np.flatnonzero(np.diff(on) > 1) + 1):
        if len(g) > 12:
            bare_ = np.max([painted('Sand', *(p[g] - o[g] * u).T) for u in (1., 2., 3.)], 0); A = dict(p=p[g], t=tp[g], w=w[g], f=fold[g], s=smooth(.55, .15, gaussian_filter1d(bare_, 4, mode='nearest')))
            for e, at_, back in ((g[0] - 1, 0, 1), (g[-1] + 1, -1, -1)):      # beside such a slope: round a quarter of a circle and into it, seven metres, so that its end lies deep in the land and never stands free in the sea
                if not 0 <= e < len(p) or not own[e]: continue
                j_ = A['f'][::back] < .9999; j_ = len(j_) if j_.all() else int(np.argmin(j_)); A['f'] = A['f'].copy(); A['f'][::back][:j_] = 1.      # the wall itself must not sink where this carries it on
                far = 9 * back + (at_ if back > 0 else -1); q = A['p'][at_]; d = unit((q - A['p'][far])[None])[0]; a_ = np.arange(1, 29)[:, None] * .25 / 4.5; more = dict(p=q + d * 4.5 * np.sin(a_) - o[g[at_]] * 4.5 * (1 - np.cos(a_)), t=np.full(28, A['t'][at_]), w=np.ones(28), f=np.ones(28), s=np.full(28, A['s'][at_])); A = {n_: np.concatenate([more[n_][::-1], A[n_]] if back > 0 else [A[n_], more[n_]]) for n_ in A}
            t_, w_ = A['t'], A['w']; b.join(V.wall(A['p'], mix(SEA - 3.4, t_ + .12, w_), mix(SEA - 3.6, SEA - 9., w_), SEA, lambda x, y: lie(x, y) - (1 - w_) * (t_ + 3.6 - SEA), fold=A['f'], land=lie, grassy=A['s']))
    if not b.p: b.box('cliff', (0, 0, -60), (.1, .1, .1), (.5, .5, .5))
    return b
CHUNKS = 28
def crane(seed):      # a jib of timber with a load on its rope, reaching along +x
    b = Body(); K = np.array(WOOD) * .85; pole(b, (0, 0, -.4), (0, 0, 4.6), .17, K, n=16); [pole(b, (np.cos(a) * 1.1, np.sin(a) * 1.1, 0), (0, 0, 1.7), .09, K, n=10, seed=a) for a in np.arange(.8, 7, 1.571)]; pole(b, (-1.5, 0, 3.5), (4.6, 0, 5.3), .12, K, n=14, seed=2); pole(b, (0, 0, 1.9), (2.7, 0, 4.65), .09, K, n=12, seed=3); limb(b, 'rope', [(-1.4, 0, 3.6), (0, 0, 4.75), (4.5, 0, 5.36)], [.02] * 3, 6, (.5, .42, .3), 0); limb(b, 'rope', [(4.45, 0, 5.2), (4.46, 0, 3.4), (4.45, 0, 1.95)], [.022] * 3, 6, (.5, .42, .3), 0)
    c = np.array([4.45, 0, 1.2]); [b.beam('plank', c + [-.42, y, z], c + [.42, y, z], .19, .05, K * 1.2, up=(0, abs(z) < .3, 1), wob=.2) for z in (-.4, .4) for y in (-.3, -.1, .1, .3)]; [b.beam('plank', c + [-.42, sy * .42, z], c + [.42, sy * .42, z], .05, .19, K * 1.1) for sy in (-1, 1) for z in (-.3, -.1, .1, .3)]; [b.beam('plank', c + [sx * .42, -.4, z], c + [sx * .42, .4, z], .05, .19, K) for sx in (-1, 1) for z in (-.3, -.1, .1, .3)]; [limb(b, 'rope', [c + [sx * .42, sy * .42, .4], (4.45, 0, 1.95)], [.015] * 2, 5, (.5, .42, .3), 0) for sx in (-1, 1) for sy in (-1, 1)]; b.tube('timber', [(-1.1, -.5, 1.), (-1.1, .5, 1.)], [.2, .2], K, 14); pole(b, (-1.1, -.55, 0), (-1.1, -.55, 1.2), .06, K, n=8); pole(b, (-1.1, .55, 0), (-1.1, .55, 1.2), .06, K, n=8); return b
def netrack(seed):      # nets hung up to dry
    rs = np.random.RandomState(seed); b = Body(); [pole(b, (x, 0, -.3), (x + rs.normal() * .05, 0, 2.1), .06, WOOD, n=9, seed=x) for x in (-2.2, 0, 2.2)]; pole(b, (-2.5, 0, 2.), (2.5, 0, 2.05), .045, WOOD, n=9)
    q = lambda u, v: np.array([-2.2 + 4.4 * u, .12 * np.sin(u * 9) * v + .5 * v * v, 2.03 - v * (1.55 + .25 * np.sin(u * 7)) + .1 * np.sin(u * 14) * v])
    for i in range(26): [b.tube('rope', [q(u, v) for v in np.linspace(0, 1, 9)], [.008] * 9, (.52, .46, .36), 4) for u in [i / 25]]
    for j in range(1, 11): b.tube('rope', [q(u, j / 10) for u in np.linspace(0, 1, 27)], [.008] * 27, (.50, .44, .34), 4)
    for i in range(6): p = q(i / 5, 1.); b.tube('cut', [p - [.09, 0, 0], p, p + [.09, 0, 0]], [.05, .065, .05], (.75, .32, .14), 10)
    return b
def lighthouse(seed):      # a round tower on the mole's end, a light in its glass
    rs = np.random.RandomState(seed); b = Body(); M, P, H = [], [], []
    for k in range(27):
        z = -.6 + k * .34; R0 = 2.05 - .028 * k; n = 26
        for i in range(n):
            a = (i + (k % 2) * .5) * 2 * np.pi / n
            if abs(np.angle(np.exp(1j * a))) < .24 and .3 < z < 2.4: continue
            M.append(rot(a + np.pi / 2 + rs.normal() * .02)); P.append((np.cos(a) * R0, np.sin(a) * R0, z)); H.append((np.pi * R0 / n * .97, .26, .165))
    for i in range(24): a = i * 2 * np.pi / 24; M.append(rot(a + np.pi / 2)); P.append((np.cos(a) * 1.75, np.sin(a) * 1.75, 8.72)); H.append((.25, .55, .11))
    for i in range(20): a = i * 2 * np.pi / 20; M.append(rot(a + np.pi / 2)); P.append((np.cos(a) * 1.22, np.sin(a) * 1.22, 8.5)); H.append((.205, .30, .13))      # the course that carries the gallery
    [(M.append(rot(a)), P.append((0, 0, 8.68)), H.append((1.25, .62, .12))) for a in (0, .785, 1.571, 2.356)]; b.tube('iron', [(0, 0, 8.7), (0, 0, 9.06)], [.24, .16], (.24, .22, .2), 12)
    disc(b, (0, 0), 1.83, 8.55, -.9)
    stones(b, P, np.array(H), np.array(M), .56); [b.beam('plank', (1.95, y, .2), (1.95, y, 2.35), .05, .2, np.array(WOOD) * .8, up=(0, 1, 0)) for y in (-.4, -.2, 0, .2, .4)]
    for i in range(12): a = i * np.pi / 6; q = np.array([np.cos(a), np.sin(a), 0]); b.beam('iron', q * 2.1 + [0, 0, 8.8], q * 2.1 + [0, 0, 9.75], .045, .045, (.24, .22, .2)); e = np.array([np.cos(a + np.pi / 6), np.sin(a + np.pi / 6), 0]); [b.beam('iron', q * 2.1 + [0, 0, z], e * 2.1 + [0, 0, z], .035, .035, (.24, .22, .2)) for z in (9.3, 9.75)]
    for i in range(8): a = i * np.pi / 4; q = np.array([np.cos(a), np.sin(a), 0]); b.beam('timber', q * .98 + [0, 0, 8.8], q * .98 + [0, 0, 10.7], .11, .11, WOOD)
    w = np.linspace(0, 2 * np.pi, 9)
    for i in range(8): V = [(np.cos(w[i]) * 1.5, np.sin(w[i]) * 1.5, 10.6), (np.cos(w[i + 1]) * 1.5, np.sin(w[i + 1]) * 1.5, 10.6), (0, 0, 12.1)]; b.tris('plank', V, [[0, 1, 2]], (.42, .2, .14)); b.tris('plank', V, [[0, 2, 1]], (.3, .16, .12))
    limb(b, 'iron', [(0, 0, 9.02), (0, 0, 9.12), (0, 0, 9.3), (0, 0, 9.46)], [.2, .44, .56, .6], 16, (.12, .11, .10), .02); Q.coals(b, (0, 0, 9.36), .46, 26, 5, .075); pole(b, (0, 0, 12.), (0, 0, 12.9), .03, WOOD, n=6); return b
def sloop(seed):      # a fishing boat with one mast, her sail rolled on the yard; bow at +x, water at z = 0
    rs = np.random.RandomState(seed); b = Body(); A = 4.9; G = np.array(WOOD); wid = lambda x: 1.45 * (1 - np.abs(x / A) ** (2.4 if x > 0 else 4.)) + .03; hi = lambda x: 1.45 + (.75 if x > 0 else .35) * np.abs(x / A) ** 2.2; side = lambda x, sg, u: np.array([x + (.45 * u * max(x / A, 0) ** 3), sg * wid(x) * np.sin(min(u, 1) * np.pi / 2) ** .6, -.62 + hi(x) * (1 - np.cos(u * np.pi / 2)) ** .95]); X = np.linspace(-A, A, 41)
    for sg in (-1, 1):
        for r_ in range(12):
            u = r_ / 12; P_ = np.array([side(x, sg, u) for x in X]); Q = np.array([side(x, sg, u + .088) for x in X]) + [0, sg * .012, 0]; o = np.array([0, -sg * .05, .01]); V = np.vstack([P_, Q, P_ + o, Q + o]); n = len(X); k = np.arange(n - 1); F = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)]); T = np.concatenate([np.stack([k + n, k + n + 1, k + 3 * n + 1], 1), np.stack([k + n, k + 3 * n + 1, k + 3 * n], 1)]); F = np.vstack([F, F[:, ::-1] + 2 * n, T]); b.tris('plank', V, F if sg < 0 else F[:, ::-1], (np.array((.24, .36, .38)) if r_ in (9, 10) else G) * rs.uniform(.75, 1.1), np.stack([V[:, 0], V[:, 2] * 2 + r_], 1))
        limb(b, 'timber', np.array([side(x, sg, 1.) + [0, 0, .04] for x in X]), np.full(41, .06), 8, G * .75, 0); [limb(b, 'timber', [side(x, sg, u) - [0, sg * .06, 0] for u in np.linspace(.1, .98, 8)], [.045] * 8, 6, G * .7, 0) for x in np.linspace(-4., 3.9, 10)]
    limb(b, 'timber', [side(A, 1, u) * [1, 0, 1] + [.04, 0, 0] for u in np.linspace(0, 1.08, 8)], np.full(8, .09), 8, G * .7, 0, end=True); limb(b, 'timber', [side(-A, 1, u) * [1, 0, 1] - [.04, 0, 0] for u in np.linspace(0, 1., 8)], np.full(8, .09), 8, G * .7, 0, end=True)
    for x in np.arange(-A + .5, A - .5, .23): w = wid(x) * .9; b.beam('plank', (x, -w, .16), (x, w, .16), .215, .04, G * rs.uniform(.75, 1.1), wob=.2)
    [b.beam('plank', (x, -wid(x) * .97, .5), (x, wid(x) * .97, .5), .3, .05, G) for x in (-3.4, -1.2, 2.5)]; pole(b, (.7, 0, -.4), (.55, 0, 7.), .1, G * 1.1, n=14); pole(b, (.62, -.12, 1.5), (-3.6, .1, 1.9), .06, G, n=10)
    q = np.linspace(0, 1, 25); limb(b, 'leaf', np.stack([.45 - 3.8 * q, -.1 + .16 * q, 1.72 + .38 * q + .03 * np.sin(q * 25)], 1), .15 + .035 * np.sin(q * 25), 12, (.80, .74, .62), .12, end=True); [b.tube('rope', [(.45 - 3.8 * v, -.1 + .16 * v + .19 * np.cos(a), 1.72 + .38 * v + .19 * np.sin(a)) for a in np.linspace(0, 6.28, 9)], [.012] * 9, (.5, .42, .3), 4) for v in np.linspace(.08, .95, 7)]
    [limb(b, 'rope', [(.56, 0, 6.7), e], [.012] * 2, 5, (.42, .36, .28), 0) for e in ((A + .3, 0, 1.5), (-A, 0, 1.2), (.2, 1.42, .85), (.2, -1.42, .85), (1.2, 1.38, .9), (1.2, -1.38, .9))]; b.beam('timber', (-A - .12, 0, .95), (-A - .22, 0, -.75), .34, .06, G * .8, up=(0, 1, 0)); pole(b, (-A - .15, 0, 1.), (-A + 1.3, .2, 1.15), .035, G, n=8); return b
def slab(b, seed, half, M, pos, col, n=20): put_rock(b, seed, half, M, pos, col, n=n, cuts=11, rough=.045)
GOLD = np.array((.56, .50, .42))
def crag(seed):      # beds of warm stone, one on the other, stepped and split
    rs = np.random.RandomState(seed + 500); b = Body(); z = -.3; k = 0; c = np.zeros(2)
    for bed in range(5 + seed % 2):
        t = rs.uniform(.38, .72); rad = 2.7 * (1 - bed * .155) * rs.uniform(.9, 1.1); m = max(1, int(7 - bed * 1.2)); a0 = rs.rand() * 6; c = c + rs.normal(size=2) * .22
        for i in range(m): a = a0 + i * 2 * np.pi / m; e = rad * (.62 if m > 1 else 0) * rs.uniform(.8, 1.15); w = rad * (.62 if m > 1 else .8) * rs.uniform(.8, 1.2); q = np.linalg.qr(np.eye(3) + rs.normal(size=(3, 3)) * .05)[0]; q = q * np.sign(np.diag(q)); slab(b, seed * 100 + k, (w, w * rs.uniform(.6, .9), t * .62), rot(a + rs.normal() * .4) @ q, (*(c + np.array([np.cos(a), np.sin(a)]) * e), z + t / 2 + rs.normal() * .06), GOLD * rs.uniform(.86, 1.12)); k += 1
        z += t * .86
    for i in range(9): a = rs.rand() * 6.28; w = rs.uniform(.25, .7); slab(b, seed * 100 + 60 + i, (w, w * .7, w * .42), rot(rs.rand() * 6), (np.cos(a) * 3.5, np.sin(a) * 3.4, .05), GOLD * rs.uniform(.85, 1.1), 14)
    b.p['sandrock'] = b.p.pop('rock'); return b
def chalk(seed): b = Body(); put_rock(b, 660 + seed, (1.15, .85, .62), pos=(0, 0, .1), col=np.array((.50, .48, .44)), n=22, cuts=13); b.p['cliff'] = [(*q[:4], q[4] * 0) for q in b.p.pop('rock')]; return b
def gold_rock(seed): b = Body(); put_rock(b, 640 + seed, (.95, .7, .42), pos=(0, 0, .22), col=GOLD, n=26, cuts=13); b.p['sandrock'] = b.p.pop('rock'); return b
def sea_arch(seed):      # a doorway in the last rib of a headland, beds of stone right through it
    rs = np.random.RandomState(seed); b = Body(); t = np.linspace(-.1, 1.12, 70); a = np.pi * t; p = np.stack([-np.cos(a) * 5.6 - .8 * (t > .5) * (t - .5), .8 * np.sin(a * 1.4), np.sin(a) * 7.2 - .3], 1); rad = 1.25 + 1.9 * np.abs(np.cos(a)) ** 1.8 + .35 * np.sin(t * 13)
    def worn(V, ring): bed = np.abs(((V[..., 2] + n2(V[..., 0], V[..., 1], .3, 8) * 1.6) * 1.25) % 1 - .5) * 2; return V + ring * ((fbm(V * .5 + 7, 5) - .5) * 2.3 + (.5 - np.abs(fbm(V * 1.5 + 3, 4) - .5) * 2) * .35 - .28 * smooth(.62, .98, bed) - .15)[..., None]
    limb(b, 'rock', p, rad, 170, GOLD * 1.02, .06, 1., 0., worn, seed)
    for i in range(22): sx = rs.choice([-1, 1]); k = rs.uniform(.35, 1.5); slab(b, 700 + i, (k, k * .8, k * .5), rot(rs.rand() * 6), (sx * 6.3 + rs.normal() * 1.6, rs.normal() * 2.1, k * .2), GOLD * rs.uniform(.85, 1.1), 18)
    b.p['sandrock'] = b.p.pop('rock'); return b
def coral(kind):      # 0, 1 antlers (purple, red); 2, 3 brain corals (yellow, green); 4 a fan; 5 tables; 6 tubes
    rs = np.random.RandomState(kind + 330); b = Body()
    if kind in (0, 1):
        col = np.array(((.72, .34, .86), (1., .36, .30))[kind])
        def g(p, d, L, w, k):
            q = wander(rs, p, d, L, 5, .16, .05); limb(b, 'coral', q, np.linspace(w, w * .72, 6), 9, col * (.62 + .14 * k), .12, end=True)
            if k < 3: [g(q[-1 - (j > 1)], unit(q[-1] - q[-2]) + rs.normal(size=3) * .75 + [0, 0, .25], L * rs.uniform(.62, .9), w * .78, k + 1) for j in range(rs.randint(2, 4))]
        for i in range(7): a = i * .9; g(np.array([np.cos(a) * .16, np.sin(a) * .16, -.1]), (np.cos(a) * .7, np.sin(a) * .7, 1), .34, .05, 0)
    if kind in (2, 3):
        P, _, F = khoi._cube(74, 2.); P = unit(P); keys, inv = np.unique(np.round(P * 9973).astype(int), axis=0, return_inverse=True); inv = inv.reshape(-1); f = P * 3.4 + (fbm(P * 2.2 + kind * 5, 3)[:, None] - .5) * 7; w = np.sin(f[:, 0] * 5 + 2.2 * np.sin(f[:, 1] * 3.1)) * np.cos(f[:, 2] * 3.6 + 1.7 * np.sin(f[:, 0] * 2.7)); ridge = smooth(-.32, .32, w); V = P * [.62, .56, .46] * (1 + .065 * ridge + (fbm(P * 1.4 + kind, 3) - .5) * .3)[:, None] + [0, 0, .24]; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.zeros((len(keys), 3)); [np.add.at(A, inv[F[:, i]], n) for i in range(3)]; lo, hi = (((.50, .36, .08), (1., .82, .24)), ((.20, .42, .32), (.62, .86, .55)))[kind - 2]; b.add('coral', V, unit(A)[inv], F, np.array(lo) + (np.array(hi) - lo) * ridge[:, None], V[:, :2])
    if kind == 4:
        for s in range(2):
            def fan(p, a, L, w, k):
                q = p + np.array([np.sin(a), rs.normal() * .06, np.cos(a)]) * L; limb(b, 'coral', [p, (p + q) / 2 + rs.normal(size=3) * .012, q], [w, w * .85, w * .72], 6, np.array((.98, .46, .22)) * (.7 + .06 * k), .1, end=True)
                if k < 6: [fan(q, a + e + rs.normal() * .12, L * .86, w * .74, k + 1) for e in ((-.36, .36) if k % 3 != 2 else (-.42, .02, .42))]
            c = Body(); keep, b = b, c; fan(np.array([0, 0, -.08]), 0., .24, .04, 0); b = keep; b.join(c, rot(s * 1.1), (s * .3, s * .25, 0))
    if kind == 5:
        for i in range(4):
            c = np.array([rs.normal() * .32, rs.normal() * .32, .22 + i * .15]); m = 40; w = np.linspace(0, 2 * np.pi, m + 1); rr = (.62 - i * .09) * (1 + .1 * np.sin(w * 3 + i) + .05 * np.sin(w * 11 + i)); limb(b, 'coral', [(c[0], c[1], -.1), (c[0], c[1], c[2] * .6), c], [.07, .06, .16], 9, (.40, .55, .60), .1); pr = [(.0, .012), (.5, .02), (.94, .05), (1., .035), (.95, .01), (.3, -.045)]; V = np.concatenate([np.stack([c[0] + np.cos(w) * rr * k, c[1] + np.sin(w) * rr * k, np.full(m + 1, c[2] + z)], 1) for k, z in pr]); ii, jj = np.meshgrid(np.arange(len(pr) - 1), np.arange(m), indexing='ij'); k = (ii * (m + 1) + jj).ravel(); F = np.concatenate([np.stack([k, k + m + 1, k + m + 2], 1), np.stack([k, k + m + 2, k + 1], 1)]); b.tris('coral', V, F, np.repeat(np.array([(.30, .56, .66), (.34, .62, .72), (.70, .90, .92), (.74, .92, .94), (.3, .5, .56), (.22, .4, .46)]), m + 1, 0), V[:, :2], True)
    if kind == 6:
        for i in range(13): a = i * 2.4; d = .09 * np.sqrt(i); h = rs.uniform(.28, .75); p = np.array([np.cos(a) * d, np.sin(a) * d, -.08]); e = p + [np.cos(a) * d * .7, np.sin(a) * d * .7, h]; rr = rs.uniform(.045, .075); limb(b, 'coral', [p, (p + e) / 2, e], [rr * .75, rr * .9, rr * 1.12], 14, (.94, .62, .20), .08); u = unit(e - p); b.tube('coral', [e + u * .002, e - u * .07], [rr * 1.05, rr * .5], (.34, .14, .06), 14)
    return b
def palm(seed, H=6.6):      # leans to the sea (+x)
    rs = np.random.RandomState(seed + 440); b = Body(); t = np.linspace(0, 1, 60); H = H + seed * .7; lean = 1.5 + seed * .75; p = np.stack([lean * t ** 1.7 + .12 * np.sin(t * 6), .14 * np.sin(t * 5 + seed), H * t - .4 * t], 1); rad = (.21 - .09 * t + .17 * np.exp(-t * 11)) * (1 + .055 * (np.arange(60) % 3 == 0)); limb(b, 'timber', p, rad, 18, (.60, .54, .46), .05); c = p[-1]; n = 19
    for i in range(n):
        a = i * 2.39996; up = 1.1 - 1.75 * (i / n) ** .9; L = rs.uniform(2.5, 3.2); u = np.linspace(0, 1, 26); d = np.array([np.cos(a), np.sin(a), 0]); th = up - u * rs.uniform(1.15, 1.6); st = L / 25; q = c + np.cumsum(np.vstack([np.zeros(3), (np.cos(th)[:, None] * d + np.sin(th)[:, None] * [0, 0, 1])[:-1] * st]), 0); limb(b, 'leaf', q, np.linspace(.035, .006, 26), 5, (.36, .38, .15), 0); s = np.array([-d[1], d[0], 0]); T = unit(np.gradient(q, axis=0)); P, D, W, C = [], [], [], []; old = i > n - 4
        for j in np.linspace(2, 25, 46):
            k = int(j); o = q[k] + (q[min(k + 1, 25)] - q[k]) * (j - k)
            for sg in (-1, 1): P.append(o); D.append(s * sg + T[k] * .62 + [0, 0, -.30 + rs.normal() * .08]); W.append(.92 * np.sin(np.pi * (.12 + .84 * j / 25)) ** .75 * rs.uniform(.85, 1.08)); C.append(np.array((.52, .42, .16) if old else (.25, .37, .12)) * rs.uniform(.72, 1.15))
        leafy(b, 'leaf', np.array(P), np.array(D), np.array(W), np.array(W) * .085, np.array(C), -.16)
    for i in range(6): a = i * 1.05; put_rock(b, 480 + i, (.13, .13, .15), pos=c + [np.cos(a) * .2, np.sin(a) * .2, -.2], col=(.34, .26, .12), n=10, cuts=3)
    b.p['timber'] += b.p.pop('rock'); return b
def singe(b, heat=1.):      # what the fire left on the wood, in the colours: x bare brown wood, y ash, z glow in the cracks; the tone comes from its stuff
    for n in ('charwood', 'cut'):
        l = b.p.pop(n, [])
        for V, N, F, C, U in l: a = np.clip((n2(V[:, 0], V[:, 1] + V[:, 2] * .35, 1.1, 401) + .10) * 5, 0, 1) * smooth(.8, 3.5, V[:, 2]) * .8 + (.35 if n == 'cut' else 0); s = np.clip((n2(V[:, 0] * 1.3, V[:, 2] + V[:, 1], 1.9, 402) + .06) * 5, 0, 1) * (.35 + .65 * np.clip(N[:, 2], 0, 1)); g = heat * smooth(1.6, .1, V[:, 2]) * np.clip(n2(V[:, 0], V[:, 1] + V[:, 2], 1.6, 403) * 6 + .5, 0, 1); b.p.setdefault('charwood', []).append((V, N, F, np.stack([np.clip(a, 0, 1), s, g, 1 + 0 * a], 1).astype('f4'), U))
    return b
def splinters(b, rs, c, r, h, n=11):      # where a trunk broke: long teeth of torn wood
    for i in range(n): a = i * 6.283 / n + rs.normal() * .2; k = r * rs.uniform(.55, .95); p = np.asarray(c, float) + [np.cos(a) * k, np.sin(a) * k, -.12]; q = p + [np.cos(a) * .05 * h, np.sin(a) * .05 * h, h * rs.uniform(.25, 1.)]; limb(b, 'charwood', [p, p + (q - p) * .5 + rs.normal(size=3) * .02, q], [r * .30, r * .19, .006], 6, (1, 1, 1), .1, seed=i)
def burnt_tree(seed):      # a tree the fire went through: a hollow at its foot, the crown gone, stubs and a few long bare boughs
    b = Body(); rs = np.random.RandomState(seed + 600); H = rs.uniform(6.4, 8.8); m = int(H * 7); t = np.linspace(0, 1, m); z = -.4 + (H + .4) * t; lean = rs.normal(size=2) * .35; c = np.c_[lean[0] * t ** 1.6 + .10 * np.sin(t * 5 + seed), lean[1] * t ** 1.6 + .10 * np.sin(t * 4 + seed * 2), z]; R0 = rs.uniform(.25, .33); r = R0 * (1 - .52 * t); side = rs.rand() * 6.28
    def lobes(V, ring): a = np.arctan2(ring[..., 1], ring[..., 0]); zz = z[:, None]; return V + ring * (R0 * (.95 * np.exp(-np.maximum(zz + .1, 0) / .42) * (.55 + .45 * np.cos(a * 5 + seed)) - .85 * np.exp(-(np.angle(np.exp(1j * (a - side))) / .42) ** 2) * smooth(1.7, .5, zz)))[..., None]
    limb(b, 'charwood', c, r, 30, (1, 1, 1), .22, tile=.8, lobes=lobes, seed=seed * 1.7); splinters(b, rs, c[-1], r[-1], 1.1)
    def go(p, d, L, w, k):
        l = wander(rs, p, d, L, max(5, int(L * 4)), .22, .03, .25); e = np.linspace(1, .35 if k == 0 and rs.rand() < .5 else .08, len(l)) * w; limb(b, 'charwood', l, e, (12, 8, 6)[k], (1, 1, 1), .16, tile=.6, seed=rs.rand() * 9, end=True)
        if k < 2:
            for i in range((4, 3)[k]): j = int(len(l) * rs.uniform(.3, .95)); s = unit(l[min(j + 1, len(l) - 1)] - l[j - 1]); v = rs.normal(size=3); v = unit(v - s * (v @ s)); go(l[j], s * .6 + v * .9 + [0, 0, .1], L * rs.uniform(.3, .55), e[j] * .62, k + 1)
    for i in range(int(rs.randint(8, 12))):
        j = int(m * rs.uniform(.30, .97)); a = i * 2.4 + rs.normal() * .3; short = rs.rand() < .4; go(c[j], [np.cos(a), np.sin(a), rs.uniform(.05, .7)], rs.uniform(.25, .7) if short else rs.uniform(1.2, 2.7) * (1.15 - .4 * t[j]), r[j] * rs.uniform(.32, .5), 2 if short else 0)
    return singe(b, .8)
def burnt_stump(seed):
    b = Body(); rs = np.random.RandomState(seed + 640); H = rs.uniform(.7, 1.25); m = 16; t = np.linspace(0, 1, m); z = -.3 + (H + .3) * t; R0 = rs.uniform(.30, .38); lob = lambda V, ring: V + ring * (R0 * 1.0 * np.exp(-np.maximum(z[:, None] + .05, 0) / .3) * (.5 + .5 * np.cos(np.arctan2(ring[..., 1], ring[..., 0]) * 5 + seed)))[..., None]; limb(b, 'charwood', np.c_[.04 * np.sin(t * 4), 0 * t, z], R0 * (1 - .16 * t), 28, (1, 1, 1), .22, tile=.8, lobes=lob, seed=seed); c = np.array([.04 * np.sin(4), 0, H]); r = R0 * .84; a = np.linspace(0, 6.2832, 25)[:-1]; V = np.vstack([[c - [0, 0, .28]], np.c_[c[0] + np.cos(a) * r * .55, c[1] + np.sin(a) * r * .55, np.full(24, H - .2)], np.c_[c[0] + np.cos(a) * r, c[1] + np.sin(a) * r, np.full(24, H + .0)]]); i = np.arange(24); j = (i + 1) % 24; b.tris('charwood', V, np.vstack([np.c_[0 * i, 1 + i, 1 + j], np.c_[1 + i, 25 + i, 25 + j], np.c_[1 + i, 25 + j, 1 + j]]), (1, 1, 1), V[:, :2] * 1.5, smooth=True); splinters(b, rs, c, r * 1.02, .42, 17); return singe(b, 1.)
def burnt_log(seed):      # a trunk that fell in the fire, along x
    b = Body(); rs = np.random.RandomState(seed + 660); L = 4.6; m = 30; t = np.linspace(0, 1, m); c = np.c_[(t - .5) * L, .16 * np.sin(t * 3.4 + seed), .17 + .05 * np.sin(t * 5)]; r = .23 - .09 * t; limb(b, 'charwood', c, r, 22, (1, 1, 1), .24, tile=.7, seed=seed * 3., end=True)
    for i in range(7): j = int(m * rs.uniform(.15, .95)); a = rs.uniform(.2, 2.9); d = np.array([.3, np.cos(a), np.sin(a)]); limb(b, 'charwood', wander(rs, c[j], d, rs.uniform(.25, .95), 5, .2), np.linspace(1, .3, 6) * r[j] * .42, 8, (1, 1, 1), .16, tile=.6, seed=i, end=True)
    return singe(b, 1.)
def broadleaf(seed):      # long shining leaves in a crown, fern-like
    rs = np.random.RandomState(seed + 470); b = Body()
    for i in range(17):
        a = i * 2.39996; L = rs.uniform(.95, 1.6); u = np.linspace(0, 1, 15); up = 1.25 - .75 * i / 17; th = up - u * rs.uniform(1., 1.7); d = np.array([np.cos(a), np.sin(a), 0]); q = np.cumsum(np.vstack([[0, 0, .02], (np.cos(th)[:, None] * d + np.sin(th)[:, None] * [0, 0, 1])[:-1] * L / 14]), 0); s = np.array([-d[1], d[0], 0]); w = .17 * np.sin(np.pi * np.clip(u * .93 + .06, 0, 1)) ** .7 * (1 + .12 * (np.arange(15) % 2)); T = unit(np.gradient(q, axis=0)); up_ = np.cross(T, s); V = np.stack([q - s * w[:, None] + up_ * w[:, None] * .35, q, q + s * w[:, None] + up_ * w[:, None] * .35], 1).reshape(-1, 3); F = [f for j in range(14) for k in (0, 1) for f in ([3 * j + k, 3 * j + k + 1, 3 * j + k + 4], [3 * j + k, 3 * j + k + 4, 3 * j + k + 3])]; col = mix(np.array((.21, .31, .13)), np.array((.33, .32, .13)), rs.rand() ** 2) * rs.uniform(.75, 1.15); old_ = (smooth(.72, 1., u) * rs.uniform(.2, 1.))[:, None, None]; C_ = (col * np.array([.82, 1.25, .82])[None, :, None]) * (1 - old_) + np.array((.42, .30, .13)) * old_; b.tris('leaf', V, F, C_.reshape(-1, 3), np.tile([[0, 0], [.5, .5], [1, 1]], (15, 1)), True)
    return b
def hibiscus(seed):      # a green bush full of pink flowers
    rs = np.random.RandomState(seed + 490); b = Body()
    for i in range(34):
        a = rs.rand() * 6.28; e = rs.uniform(.25, 1.45); q = wander(rs, (0, 0, -.03), (np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)), rs.uniform(.45, .85), 7, .13, .03); limb(b, 'leaf', q, np.linspace(.01, .004, 8), 4, (.34, .30, .16), 0); k = 20; r.leaves(b, 'leafage', q[rs.randint(2, 8, k)] + rs.normal(size=(k, 3)) * .035, rs.normal(size=(k, 3)) + [0, 0, .35], rs.uniform(.11, .17, k), ('green',), np.array((.62, .66, .56)) * rs.uniform(.7, 1.25, (k, 1)), .3, rs)
        if i % 2 == 0:
            f = unit(q[-1] - q[-3] + [0, 0, .35]); s = unit(np.cross(f, [.2, .9, .3])); t = np.cross(f, s); c = q[-1] + f * .05; w = np.arange(5) * 1.2566 + rs.rand(); D = np.cos(w)[:, None] * s + np.sin(w)[:, None] * t; pink = np.array(((.98, .20, .46), (1., .30, .40), (.95, .16, .55))[i % 3])
            for dd in D: h = np.cross(f, dd); V = [c, c + dd * .055 + h * .05 + f * .035, c + dd * .055 - h * .05 + f * .035, c + dd * .115 + h * .052 + f * .035, c + dd * .115 - h * .052 + f * .035, c + dd * .14 + f * .02]; b.tris('leaf', V, [[0, 2, 1], [1, 2, 4], [1, 4, 3], [3, 4, 5]], np.array([pink * .55, pink, pink, pink, pink, pink * 1.05]), np.tile([.2, .5], (6, 1)), True)
            limb(b, 'leaf', [c, c + f * .06, c + f * .11], [.006, .006, .009], 5, (1., .82, .25), 0)
    return b
def dune(seed):      # a tuft of yellow-green beach grass
    rs = np.random.RandomState(seed + 520); b = Body(); n = 60
    for i in range(n): a = rs.rand() * 6.28; h = rs.uniform(.25, .6); t = np.linspace(0, 1, 5); p = np.array([np.cos(a), np.sin(a), 0]) * rs.uniform(0, .13) - [0, 0, .04]; c = p + np.stack([np.cos(a) * t ** 1.8 * h * .75, np.sin(a) * t ** 1.8 * h * .75, t * h * (1 - .28 * t)], 1); s = np.array([-np.sin(a), np.cos(a), 0]) * .009; V = np.stack([c - s * (1 - t[:, None] ** 2), c + s * (1 - t[:, None] ** 2)], 1).reshape(-1, 3); b.tris('leaf', V, [f for j in range(4) for f in ([2 * j, 2 * j + 1, 2 * j + 3], [2 * j, 2 * j + 3, 2 * j + 2])], np.array(((.58, .62, .20), (.70, .64, .28), (.44, .56, .17))[i % 3]), np.repeat(t, 2)[:, None] * [0, 1.] + [.5, 0], True)
    return b
def star(seed):      # a starfish
    b = Body(); w = np.linspace(0, 2 * np.pi, 61); rr = .05 + .085 * np.abs(np.cos(w * 2.5)) ** 2.2; pr = ((0, .034), (.45, .028), (.8, .017), (1., .0), (1., -.02)); V = np.concatenate([np.stack([np.cos(w) * rr * k, np.sin(w) * rr * k, np.full(61, z + .004)], 1) for k, z in pr]); ii, jj = np.meshgrid(np.arange(4), np.arange(60), indexing='ij'); k = (ii * 61 + jj).ravel(); F = np.concatenate([np.stack([k, k + 61, k + 62], 1), np.stack([k, k + 62, k + 1], 1)]); b.tris('coral', V, F, np.repeat(np.array([(1., .62, .34), (.98, .42, .16), (.95, .33, .12), (.9, .3, .1), (.8, .3, .1)]), 61, 0), V[:, :2], True); return b
def shell(kind):      # 0 a scallop, 1 a turret
    b = Body()
    if kind == 0:
        n, m = 48, 9; a = np.linspace(-1.15, 1.15, n + 1); V = np.concatenate([np.stack([np.sin(a) * k * .085, np.cos(a) * k * .1, .008 + .034 * np.sin(np.pi * min(k * .8 + .1, 1)) + .0035 * k * np.cos(a * 22)], 1) for k in np.linspace(.04, 1, m)]); ii, jj = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); k = (ii * (n + 1) + jj).ravel(); F = np.concatenate([np.stack([k, k + n + 2, k + n + 1], 1), np.stack([k, k + 1, k + n + 2], 1)]); band_ = np.repeat(np.linspace(0, 1, m), n + 1); b.tris('coral', V, F[:, ::-1], np.stack([1 - .05 * band_, .80 - .22 * np.abs(np.sin(band_ * 9)), .68 - .22 * np.abs(np.sin(band_ * 9))], 1), V[:, :2], True)
    else: t = np.linspace(0, 1, 90); a = t * 2 * np.pi * 5; b.tube('coral', np.stack([t * .15 - .07, np.cos(a) * .026 * (1 - t), np.sin(a) * .026 * (1 - t) + .028], 1), .027 * (1 - t) + .002, (.94, .80, .60), 10)
    return b
def wreck(seed):      # an old ship's hull, half buried: keel along x, one side still planked
    rs = np.random.RandomState(seed); b = Body(); A = 6.5; X = np.linspace(-A, A, 15); G = np.array(WOOD) * .8; wid = lambda x: 2.15 * (1 - np.abs(x / A) ** 2.7) + .12; hi = lambda x: 2.15 + 1.15 * np.abs(x / A) ** 2.2; roll = np.array([[1, 0, 0], [0, np.cos(.3), -np.sin(.3)], [0, np.sin(.3), np.cos(.3)]]); side = lambda x, sg, u: np.array([x + .0 * u, sg * wid(x) * np.sin(min(u, 1) * np.pi / 2) ** .62, -.75 + hi(x) * (1 - np.cos(u * np.pi / 2))]) @ roll.T
    limb(b, 'timber', np.array([side(x, 1, 0.) for x in np.linspace(-A, A, 30)]), np.full(30, .17), 10, G, .1); [limb(b, 'timber', [side(s * A, 1, 0.), side(s * A, 1, .4) + [s * .3, 0, .2], side(s * A, 1, .8) + [s * .7, 0, .5], side(s * A, 1, 1.) + [s * .95, 0, .95]], [.17, .16, .15, .12], 10, G, .1, end=True) for s in (-1, 1)]
    for i, x in enumerate(X):
        for sg in (-1, 1): e = rs.uniform(.55, .95) if sg < 0 else rs.uniform(.85, 1.05); limb(b, 'timber', [side(x, sg, u) for u in np.linspace(0, e, 12)], np.linspace(.115, .075, 12), 8, G * rs.uniform(.8, 1.15), .1, end=True)
    for sg in (-1, 1):
        for r_ in range(11):
            u = .1 + r_ * .083; x = -A * .97
            while x < A * .95:
                l = rs.uniform(1.5, 3.4); e = min(x + l, A * .97); chance = (.93 - .4 * (u > .8)) if sg > 0 else .62 * (u < .5)
                if rs.rand() < chance and not (sg > 0 and -1.5 < (x + e) / 2 < .9 and .35 < u < .75):
                    q = np.linspace(x + .02, e - .02, max(3, int((e - x) / .4))); P = np.array([side(v, sg, u) for v in q]) + (np.array([0, sg * .1, 0]) @ roll.T); Q = np.array([side(v, sg, u + .078) for v in q]) + (np.array([0, sg * .1, 0]) @ roll.T); n = len(q); o = np.array([0, -sg * .045, .01]) @ roll.T; V = np.vstack([P, Q, P + o, Q + o]); k = np.arange(n - 1); F = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)]); T = np.concatenate([np.stack([k + n, k + n + 1, k + 3 * n + 1], 1), np.stack([k + n, k + 3 * n + 1, k + 3 * n], 1)]); F = np.vstack([F, F[:, ::-1] + 2 * n, T]); b.tris('plank', V, F if sg < 0 else F[:, ::-1], G * rs.uniform(.7, 1.25), np.stack([V[:, 0], V[:, 2] * 1.5 + r_], 1))
                x = e
    for x in (-3.6, -2.7, 2.9, 4.1): b.beam('plank', side(x, -1, .72), side(x, 1, .78), .24, .07, G)
    pole(b, (.8, .2, -.6), (2.9, -2.9, 3.7), .15, G, n=14, seed=3); pole(b, (2.1, -2.7, 2.1), (3.1, -.9, 3.4), .06, G, n=9, seed=4); return b
NEW = dict(crow=Q.q_make, burnt_tree=burnt_tree, burnt_stump=burnt_stump, burnt_log=burnt_log, oak=oak, brook=brook, pond=pond, basalt=basalt, tower=tower, arcade=arcade, flags=flags, menhir=menhir, lintel=lintel, altar=altar, cabin=cabin, stilts=stilts, pier=pier, boat=boat, plankbridge=plankbridge, well=well, fire=fire, woodpile=woodpile, relic=relic, dragon=dragon, caps=caps, drift=drift, sea=sea, crag=crag, gold_rock=gold_rock, chalk=chalk, sea_arch=sea_arch, coral=coral, palm=palm, broadleaf=broadleaf, hibiscus=hibiscus, dune=dune, star=star, shell=shell, wreck=wreck, road_stones=road_stones, lane_fence=lane_fence, quay=quay, crane=crane, netrack=netrack, lighthouse=lighthouse, cliffs=cliffs, needle=V.needle, sea_gate=V.gate_, mole=mole, sloop=sloop)
def make(j):
    name, fn, a = j; r.R = np.random.RandomState(zlib.crc32(name.encode())); khoi.R = np.random.RandomState(zlib.crc32(name.encode()) ^ 5); t = time.time(); b = NEW[fn](*a); b.glb(OUT + '/%s.glb' % name, name); print('%-14s %8d  %.1f s' % (name, b.count(), time.time() - t), flush=True); return name, b.count()

# ---- where everything stands ----
SOLID = ('basalt', 'tower', 'arcade', 'flags', 'menhir', 'lintel', 'altar', 'sea_arch', 'crag', 'gold_rock', 'chalk', 'vach', 'needle', 'sea_gate', 'gorge', 'palm', 'wreck', 'cabin', 'stilts', 'pier', 'boat', 'timber_bridge', 'timber_long', 'lane_fence', 'quay', 'mole', 'crane', 'lighthouse', 'sloop', 'well', 'woodpile', 'dragon', 'elder', 'oakg', 'q_')
def stand_all(places, lamps, trees_, fires, windows, burns):
    R = np.random.RandomState(159); old = json.load(open(OUT + '/rung.json'))
    def put(name, x, y, yaw=0., size=1., dz=0., tilt=0., z=None): places.append(dict(mesh=name, x=float(x), y=float(y), z=float((lie(at(x), at(y))[0] if z is None else z) + dz), yaw=float(np.degrees(yaw)), size=float(size), tilt=float(tilt)))
    def lamp(x, y, a): put('lamp', x, y, a); z = places[-1]['z']; c, s = np.cos(a), np.sin(a); lamps.append([x + .82 * c, y + .82 * s, z + 2.12])
    clear = lambda x, y, d=1.: (dist(EAST, x, y)[0] > 2.6 + d) & (np.min([dist(l, x, y)[0] for l in WAYS], 0) > 1.4 + d)
    for p in old['places']:      # the old map as it is, but nothing in the new river or on the new roads
        x, y = p['x'], p['y']; edge = max(abs(x), abs(y)) > 44
        if p['mesh'] in ('lantern',) or (edge and p['mesh'].startswith(('rock', 'snag', 'reed')) and not clear(at(x), at(y), .3)[0]): continue
        p = dict(p); p['z'] += float(lie(at(x), at(y))[0] - OLDLIE(at(x), at(y))[0]) if edge else 0.; places.append(p)
    lamps += old['lamps']; o = old['trees']; xy = np.array([(t['x'], t['y']) for t in o]); ok = clear(xy[:, 0], xy[:, 1], 1.6)
    for t, k in zip(o, ok):
        if k: t['z'] = float(lie(at(t['x']), at(t['y']))[0]) - .08; trees_.append(t)
    # roads and the ring
    d = lambda a, b: np.arctan2(b[1] - a[1], b[0] - a[0])
    for (x, y), W, k, name in (((-25.8, 85.6), NORTH, 7.4, 'timber_bridge'), ((65, -22), EAST, 12.6, 'timber_long')): i = int(np.argmin(np.linalg.norm(LOOP - [x, y], axis=1) + (dist(W, LOOP[:, 0], LOOP[:, 1])[0]) * 3)); p, q = LOOP[i], LOOP[(i + 20) % len(LOOP)]; a = d(p, q); e = [float(lie(at(p[0] + s * np.cos(a) * k * .5), at(p[1] + s * np.sin(a) * k * .5))[0]) for s in (-1, 1)]; put(name, *p, a, k / 8. if k < 9 else 1., .06, z=np.mean(e), tilt=np.degrees(np.arctan2(e[1] - e[0], k)))
    for x, y, a in ((-101.5, 41, 2.6), (84.4, 72.5, 1.2), (-81, -75, .8), (7.4, -107.2, 2.), (-57.4, 82.6, 1.), (68, -48.5, .1)): put('sign', x, y, a)
    for x, y, a in ((-100.7, 34.4, 1.), (87.6, 66.4, .4), (-86.6, -80.6, 2.), (-1., -111.4, 1.2), (66, -86.4, 2.4), (-22, 88.5, .2), (63, -18, 2.6), (-119, -20, 1.5), (93.6, 46, 0.), (52, 88.4, .4)): lamp(x, y, a)
    for i, (x, y) in enumerate(((-90, 40.4), (79, 72.4), (-74.6, -52), (6.6, -82), (-108.6, -52), (40, -109), (-42, 86.4), (82.4, 14))): put('milestone_%d' % (i % 2), x, y, i)
    for x, y, a in ((61, -101.6, 2.4), (-118.6, 4, 1.4), (24, 87.6, 3.1), (-32, -104.6, .3)): put('bench', x, y, a)
    # N: the tarn, the fall, the pillars
    for n in ('brook_n', 'brook_e', 'pond_n', 'pond_e', 'basalt', 'elder'): places.append(dict(mesh=n, x=0., y=0., z=0., yaw=0., size=1., tilt=0.))
    for i in range(46):      # stones in and by the pool under the fall, along the brook
        j = R.randint(60, len(NORTH) - 1); s = R.choice([-1, 1]); t = unit(NORTH[j + 1, :2] - NORTH[j, :2]); p = NORTH[j, :2] + np.array([-t[1], t[0]]) * s * (NORTH[j, 3] + R.uniform(-.1, 1.5)); put('rock_%d' % R.choice([2, 3, 3, 4, 4, 5]), *p, R.rand() * 6, R.uniform(.8, 1.7), -.05)
    for x, y, k in ((-29.8, 100.6, 2.6), (-23.2, 100.4, 2.3), (-30.4, 97., 1.7), (-21.8, 96.8, 1.9), (-24., 104.8, 1.6), (-30.4, 105., 1.8)): put('rock_%d' % (k > 2), x, y, x * 2, k * .6)
    # NE: the elder oak
    ex, ey = PLACE['elder'][:2]; put('altar', ex - 5.6, ey - 6.2, .9, 1.25); [put('menhir_%d' % (i % 4), ex + np.cos(a) * 11.5, ey + np.sin(a) * 11.5, a - np.pi / 2, .62, -.1, R.normal() * 5) for i, a in enumerate(np.arange(0, 6.2, .57)) if abs(np.angle(np.exp(1j * (a - 4.1)))) > .45]
    for x, y, a in ((98, 79.4, .6), (100.6, 90.6, .2), (110., 83., 2.4)): lamp(x, y, a)
    for i in range(34): a = R.rand() * 6.28; k = R.uniform(6, 15); put('gold_%d' % (i % 2), ex + np.cos(a) * k, ey + np.sin(a) * k, a, R.uniform(.9, 1.7))
    # E: Coral Bay
    places.append(dict(mesh='sea', x=0., y=0., z=0., yaw=0., size=1., tilt=0.)); g = R.uniform([98, -46], [160, 76], (60000, 2)); s = coast(g[:, 0], g[:, 1]); way = np.min([dist(l, g[:, 0], g[:, 1])[0] for l in WAYS], 0); rr = np.hypot(*g.T); taken = []
    def pick(lo, hi, n, apart, far=159., road=1.5):      # n spots between two distances from the water's edge
        l = []
        for (x, y) in g[(s > lo) & (s < hi) & (way > road) & (rr < far)][R.permutation(int(((s > lo) & (s < hi) & (way > road) & (rr < far)).sum()))]:
            if len(l) == n: break
            if all(np.hypot(x - q[0], y - q[1]) > apart + q[2] for q in taken) and all(np.hypot(x - q[0], y - q[1]) > apart for q in l): l.append((x, y))
        return l
    put('sea_arch', 133.5, 20.5, 1.9, 1., z=SEA - .9); taken.append((133.5, 20.5, 6)); put('wreck', 121.6, -5.5, 2.1, 1., .1, 0); taken.append((121.6, -5.5, 7.5))
    for x, y, k, z in ((107.5, 5, 0, 1.15), (110, 32, 1, 1.05), (121, 44, 2, 1.3), (131, 56, 0, 1.5), (142, 63, 1, 1.5), (122, -21, 1, 1.2), (134, -31, 2, 1.45), (146, -38, 0, 1.5), (99, 18, 2, .8)): put('crag_%d' % k, x, y, x * 1.7, z, -.35); taken.append((x, y, 3.6 * z)); [put(('hibiscus_%d' if j % 3 else 'broadleaf_%d') % (j % 2), x + np.cos(j * 1.3 + x) * 3.3 * z, y + np.sin(j * 1.3 + x) * 3. * z, j, R.uniform(.8, 1.35), -.05) for j in range(6)]
    reef = [(127.6, 1.5, 0, .95), (133, -9, 1, 1.), (131.5, 9.5, 2, .8), (142, 5, 0, 1.25), (134.5, 34, 1, .85), (146, 34, 2, 1.2), (146, -14, 2, 1.05), (152, 14, 1, 1.5), (156, 42, 0, 1.6), (154, -20, 0, 1.4)]
    for x, y, k, z in reef:
        put('crag_%d' % k, x, y, x * 2.3, z, -.55); taken.append((x, y, 2.5 * z))
        for j in range(16): a = j * 2.4 + x; e = R.uniform(2.6, 4.9) * z; put('coral_%d' % R.choice([0, 0, 1, 1, 2, 3, 4, 5, 6]), x + np.cos(a) * e, y + np.sin(a) * e, a, R.uniform(.55, 1.15) * (.8 + .3 * z), -.06)
    for x, y in pick(5, 32, 60, 2.2): put('coral_%d' % R.randint(7), x, y, R.rand() * 6, R.uniform(.5, 1.2), -.06)
    palms = pick(-23, -6.5, 34, 4.2); taken += [(x, y, .6) for x, y in palms]
    for i, (x, y) in enumerate(palms): e = SHORE[int(np.argmin(np.linalg.norm(SHORE[:, :2] - [x, y], axis=1))), :2]; put('palm_%d' % (i % 3), x, y, np.arctan2(e[1] - y, e[0] - x) + R.normal() * .7, R.uniform(.85, 1.2), -.12)
    for i, (x, y) in enumerate(pick(-30, -10, 46, 1.6)): put(('hibiscus_%d', 'broadleaf_%d', 'hibiscus_%d')[i % 3] % (i % 2), x, y, R.rand() * 6, R.uniform(.7, 1.3), -.05)
    for i, (x, y) in enumerate(pick(-26, -5, 150, .8)): put('dune_%d' % (i % 2), x, y, R.rand() * 6, R.uniform(.7, 1.4), -.03)
    for i, (x, y) in enumerate(pick(-11, 1.5, 120, .5)): put(('star', 'star', 'shell_0', 'shell_1', 'shell_1')[i % 5], x, y, R.rand() * 6, R.uniform(.7, 1.6), .0)
    for i, (x, y) in enumerate(pick(-9, 6, 90, .9)): put('gold_rock_%d' % (i % 3), x, y, R.rand() * 6, R.uniform(.25, 1.) ** 1.5 * 1.3, -.08)
    put('boat', 118.6, 13.4, 2.7, 1.05, .04, 11); lamp(113.6, 4.6, .4); put('bench', 112.5, 12.8, .35)
    # SE: the drowned wood
    a = d((84, -77.5), (99, -70)); put('pier', 84.6, -77.2, a, 1., z=MERE_Z + .75); e = np.array([84.6, -77.2]) + 15. * np.array([np.cos(a), np.sin(a)]); c = e + np.array([np.cos(a), np.sin(a)]) * 3.9; put('stilts', *c, a, 1., z=MERE_Z + .7); put('cabin_1', *(c + np.array([-np.sin(a), np.cos(a)]) * .8), a, .92, z=MERE_Z + .62); q = np.array([np.cos(a), np.sin(a)]); n = np.array([-q[1], q[0]]); lamp(*(np.array([84.6, -77.2]) - q * .8 + n * 1.5), a + 1.2); lamp(*(e - n * 2.75 + q * .85), a - np.pi / 2); lamps[-1][2] += MERE_Z + .7 - places[-1]['z']; places[-1]['z'] = MERE_Z + .7; put('boat', *(np.array([84.6, -77.2]) + q * 8 - n * 1.9), a + .12, 1., z=MERE_Z - .12); put('boat', 100.6, -86.6, 2.2, 1., z=MERE_Z - .28, tilt=17); put('boat', 82.4, -66.6, 1.2, 1., .1, 9)
    w = R.uniform(-1, 1, (900, 2)) * [27, 28] + [106, -66]; dm = np.where(inside(MERE, w[:, 0], w[:, 1]), dist(MERE, w[:, 0], w[:, 1])[0], -1); g = [c, e]; k = 0
    for (x, y), s in zip(w, dm):
        if 1.5 < s < 13 and np.min(np.linalg.norm(np.array(g) - [x, y], axis=1)) > (4.2 if len(g) > 2 else 7) and dist(EAST, at(x), at(y))[0][0] > 4 and np.linalg.norm(np.array([84.6, -77.2]) + q * 8 - [x, y]) > 9: g.append([x, y]); put('snag_%d' % (k % 3), x, y, R.rand() * 6, R.uniform(.55, 1.), 0, R.normal() * 9); k += 1
        if k > 52: break
    xs, ys = R.uniform(76, 136, 14000), R.uniform(-97, -34, 14000); hs = lie(xs, ys); ok = (hs - MERE_Z > -.4) & (hs - MERE_Z < .16) & (n2(xs, ys, .2, 80) > .0) & (dist(WAYS[5], xs, ys)[0] > 2)
    for i, (x, y) in enumerate(np.stack([xs, ys], 1)[ok][:420]): put('reed_%d' % (i % 3), x, y, R.rand() * 6, R.uniform(.8, 1.35))
    # S: the camp
    cx, cy = PLACE['camp'][:2]; put('cabin_0', cx - 9.5, cy - 1.5, .35); put('cabin_1', cx + 1, cy - 8.6, 3.0 - np.pi); put('cabin_2', cx + 11, cy - 1.8, 1.9 - np.pi); put('well', cx + 5.6, cy + 6.2, .4); put('fire', cx + .4, cy + .8, 0); fires.append([cx + .4, cy + .8, float(lie(at(cx), at(cy))[0]) + 1., 24., 11.]); lamp(cx - 4.4, cy + 6.4, 5.); [put('woodpile', x, y, a, 1.) for x, y, a in ((cx - 4.8, cy - 5.4, .4), (cx - 3.2, cy - 5.9, .2), (cx + 7.2, cy - 6.8, 2.1), (cx - 13.8, cy + 3.4, 1.8))]
    for i in range(5): a = i * 1.15 + .4; put('trunk_%d' % (i % 2), cx + .4 + np.cos(a) * 2.7, cy + .8 + np.sin(a) * 2.7, a + 1.57, .42, .02)
    for i in range(46):
        a = R.rand() * 6.28; k = R.uniform(13, 24); x, y = cx + np.cos(a) * k, cy + np.sin(a) * k
        if clear(at(x), at(y), .6)[0] and np.hypot(x, y) < 149: put('stump_%d' % (i % 2), x, y, a, R.uniform(.7, 1.1), -.06)
    for i in range(7): a = R.uniform(2.4, 6.6); put('trunk_%d' % (i % 2), cx + np.cos(a) * 17, cy + np.sin(a) * 15, R.rand() * 6, 1.)
    # SSW: the dragon
    dx, dy = PLACE['dragon'][:2]; put('dragon', dx, dy, .55, 1.12, -.08)
    for i in range(54): a = R.rand() * 6.28; k = R.uniform(3.5, 19); put('relic_%d' % R.choice([0, 0, 1, 2, 2]), dx + np.cos(a) * k * 1.15, dy + np.sin(a) * k * .8, R.rand() * 6, R.uniform(.9, 1.15), 0, R.normal() * 6)
    for i in range(80): a = R.rand() * 6.28; k = 16 * np.sqrt(R.rand()); put('ember_%d' % (i % 3), dx + np.cos(a) * k * 1.2, dy + np.sin(a) * k * .85, a, R.uniform(.8, 1.6), .02)
    # SW: the standing stones
    sx, sy = PLACE['stones'][:2]; n = 15; S = 9.6
    tops = [float(menhir(i, 1.75 + .12 * i).p['rock'][0][0][:, 2].max()) for i in range(4)]; bear = {q % n for i in (1, 3, 7, 8, 13) for q in (i, i + 1)}; level = max(float(lie(at(sx + np.cos(i * 2 * np.pi / n + .1) * S), at(sy + np.sin(i * 2 * np.pi / n + .1) * S))[0]) for i in bear) + 3.3
    for i in range(n):
        a = i * 2 * np.pi / n + .1
        if abs(np.angle(np.exp(1j * (a - .75)))) < .16: continue
        fell = i in (5, 11)
        if i in bear: x, y = sx + np.cos(a) * S, sy + np.sin(a) * S; g = float(lie(at(x), at(y))[0]) - .15; put('menhir_%d' % (i % 4), x, y, a - np.pi / 2, (level - g) / tops[i % 4], z=g)      # as tall as it must be to carry its stone
        else: put('menhir_%d' % (i % 4), sx + np.cos(a) * S, sy + np.sin(a) * S, a - np.pi / 2, 1.05, -.1 if not fell else .25, 82. if fell else R.normal() * 2.5)
        if i in (1, 3, 7, 8, 13): m = a + np.pi / n; put('lintel_%d' % (i % 2), sx + np.cos(m) * S, sy + np.sin(m) * S, m - np.pi / 2, 1.34, z=level + .40 - .17)
    for i in range(5): a = i * 1.257 + .75; put('menhir_%d' % ((i + 1) % 4), sx + np.cos(a) * 4.6, sy + np.sin(a) * 4.6, a - np.pi / 2, 1.42, -.2, R.normal() * 2)
    put('altar', sx, sy, .75, 1.5); [put('blue_%d' % (i % 2), sx + np.cos(i * 2.4) * k, sy + np.sin(i * 2.4) * k, i, R.uniform(.9, 1.7)) for i, k in enumerate(np.sqrt(np.linspace(4, 150, 110)))]
    # W: the broken watch and the nave
    tx, ty = PLACE['tower'][:2]; put('tower', tx, ty, 0., 1.05, .05); lamp(tx + 4.3, ty - 6.4, 2.4); nx, ny = PLACE['nave'][:2]; a = 1.9; q = np.array([np.cos(a), np.sin(a)]); m = np.array([-q[1], q[0]]); put('arcade_0', *(np.array([nx, ny]) + m * 3.6), a); put('arcade_1', *(np.array([nx, ny]) - m * 3.6), a); put('flags', nx, ny, a, 1., .03); put('altar', *(np.array([nx, ny]) + q * 6.2), a + 1.57, 1.3); lamp(*(np.array([nx, ny]) - q * 8.4 + m * 2.2), a)
    # NW: the hollow of lantern-caps
    hx, hy = PLACE['hollow'][:2]
    for i in range(44):
        a = R.rand() * 6.28; k = 15 * np.sqrt(R.rand()); x, y = hx + np.cos(a) * k, hy + np.sin(a) * k
        if clear(at(x), at(y), .5)[0]: put('caps_%d' % (i % 4), x, y, a, R.uniform(.45, 1.25), -.03)
    for i in range(26): a = R.rand() * 6.28; k = R.uniform(3, 17); put('blue_%d' % (i % 2), hx + np.cos(a) * k, hy + np.sin(a) * k, a, R.uniform(.8, 1.4))
    for i in range(6): put('trunk_%d' % (i % 2), hx + R.normal() * 8, hy + R.normal() * 8, R.rand() * 6, 1.1)
    # S: the harbour below the village
    q = unit(QB - QA); n = np.array([q[1], -q[0]]); mid = (QA + QB) / 2; top = SEA + KEY; ang = np.arctan2(q[1], q[0]); out = np.arctan2(n[1], n[0]); put('quay', *(mid - n * 1.9), ang, 1., z=top); W = lambda s, o: mid + q * s + n * o
    for s, k in ((-11.5, 1.), (4.5, 1.15)): put('pier', *W(s, .2), out, k, z=top - .12); [put(k, 0, 0, z=0) for k in ('road_stones', 'lane_fence')] if s < 0 else None
    put('sloop', *W(-3.6, 9.4), out + .05, 1., z=SEA - .05); put('sloop', *W(12.6, 11.), out + np.pi - .08, .86, z=SEA - .05); put('sloop', 112, -262, .7, 1.05, z=SEA - .05)
    for s, o, a, k in ((-15.4, 6., .1, 1.), (-14.9, 11.5, -.2, 1.), (1.6, 13.6, 3.3, 1.05), (17.6, 5.5, .5, 1.)): put('boat', *W(s, o), out + a, k, z=SEA - .14)
    put('crane', *W(-5.6, -1.6), out, 1., z=top); put('netrack', *W(9.5, -7.4), ang + .2, 1.); put('netrack', *W(13.6, -6.4), ang - .1, .9); put('cabin_2', *W(-13.6, -12.4), ang, 1.); put('cabin_1', *W(16.5, -13.), ang + .25, 1.); put('boat', *W(5., -8.4), ang + .4, 1., .12, 158); put('fire', *W(1.5, -13.5), 0, .8); fires.append([*W(1.5, -13.5), SEA + KEY + .9, 24., 11.])
    for s, o, a in ((-17., -2.6, out), (0., -2.8, out), (17.4, -2.8, out)): lamp(*W(s, o), a); places[-1]['z'] = top; lamps[-1][2] = top + 2.12
    put('mole', 0, 0, z=top); put('lighthouse', *BEACON, 2.4, 1., z=SEA + 1.1); fires.append([*BEACON, SEA + 11.3, 24., 11.]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(MOLE, axis=0), axis=1))]
    for i, t in enumerate((7., 18., 29., 39.)): j = int(np.searchsorted(l, t)); d_ = unit(MOLE[j + 5] - MOLE[j - 5]); o = np.array([-d_[1], d_[0]]) * (1 if i % 2 else -1); lamp(*(MOLE[j] + o * 1.28), np.arctan2(-o[1], -o[0])); lamps[-1][2] += top - .45 * smooth(4, 16, t) - places[-1]['z']; places[-1]['z'] = float(top - .45 * smooth(4, 16, t))
    for i in range(150):      # sea-worn rock heaped against the way and the tower's foot, never over the way
        j = R.randint(60, len(MOLE) - 5); d_ = unit(MOLE[j + 4] - MOLE[j - 4]); s_ = R.choice([-1, 1]); k = R.uniform(2.6, 4.6); c = MOLE[j] + np.array([-d_[1], d_[0]]) * s_ * k
        if np.hypot(*(c - BEACON)) < 6.4 or dist(QUAY, at(c[0]), at(c[1]))[0][0] < 5.5: continue
        put('rock_%d' % R.choice([0, 0, 1, 1, 2]), *c, R.rand() * 6, R.uniform(.9, 1.6), z=SEA + .75 - (k - 2.6) * .85 + R.normal() * .15 - .9, tilt=R.normal() * 12)
    for i in range(34): a = R.rand() * 6.28; k = R.uniform(5.9, 7.6); c = BEACON + np.array([np.cos(a), np.sin(a)]) * k; dist(MOLE, at(c[0]), at(c[1]))[0][0] > 3.1 and put('rock_%d' % (i % 3), *c, a, R.uniform(1.2, 2.), z=SEA - .2 - (k - 5.9) * .7)
    # the headland's edge: photographed rock on the bluffs, boulders below, sand, driftwood and dune grass in the coves
    g = R.uniform([-100, -306], [104, -150], (60000, 2)); s_, c_, _, q_ = rim(g[:, 0], g[:, 1]); far = (np.hypot(*g.T) > 164) & (q_ > .75) & (dist(MOLE, g[:, 0], g[:, 1])[0] > 6); taken = []; inward = lambda x, y: unit(np.array([head(at(x + .8), at(y))[0] - head(at(x - .8), at(y))[0], head(at(x), at(y + .8))[0] - head(at(x), at(y - .8))[0]]))
    for n_, (lo, hi, a, b, sz, dz, N_) in {'rock_2 %d': (2., 9., .5, 1.1, (.35, 1.1), -.12, 60)}.items():
        for i, (x, y) in enumerate(g[far & (s_ > lo) & (s_ < hi) & (c_ >= a) & (c_ < b)][-N_:]): put('rock_%d' % R.choice([0, 1, 1, 2]) if ' ' not in n_ else 'rock_%d' % R.choice([2, 3, 4]), x, y, R.rand() * 6, R.uniform(*sz), dz)
    cove = far & (c_ > .75); [put('dune_%d' % (i % 2), x, y, i, R.uniform(.7, 1.4), -.03) for i, (x, y) in enumerate(g[cove & (s_ > 8) & (s_ < 17)][:170])]; [put(('star', 'shell_0', 'shell_1')[i % 3], x, y, i, R.uniform(.7, 1.5)) for i, (x, y) in enumerate(g[cove & (s_ > 1) & (s_ < 7)][:60])]; [put('trunk_%d' % (i % 2), x, y, R.rand() * 6, R.uniform(.45, .8), .02) for i, (x, y) in enumerate(g[cove & (s_ > 4.5) & (s_ < 8)][:9])]
    l = g[cove & (s_ > 5) & (s_ < 6.5)]; [put('boat', x, y, R.rand() * 6, 1., .1, 9) for x, y in l[20:22]]; [put(('rust_%d', 'scrub_%d')[i % 2] % (i % 3), x, y, i, R.uniform(.6, 1.2), -.05) for i, (x, y) in enumerate(g[far & (s_ > 5) & (s_ < 9) & (c_ < .4)][:150])]
    for x, y, a in ((-56.5, -204, 3.1), (-42, -262, 4.), (66, -160, .6)): put('bench', x, y, a)
    for x, y, a in ((-16.6, -140, .1), (-6.4, -149.5, 3.)): lamp(x, y, a)
    put('sign', -1.4, -119, 1.2)
    # living air
    for x, y in ((104, 88), (92, 96), (112, 78), (76, 82), (-6, 2), (12, 20), (-24, 14), (-60, 60), (60, 40), (-90, -30), (30, -90), (-126, 30)): put('drift', x, y, 0, 1., .0)
    for x, y in ((-101, -89), (-84, 98), (-92, 90), (104, 90), (92, -72), (112, -60), (-38, 122), (-26, 96), (18, -10)): put('fly', x, y, 0, 1., .2)
    [places.append(dict(mesh='vach_%02d' % i, x=0., y=0., z=0., yaw=0., size=1., tilt=0.)) for i in range(CHUNKS)]; l = line(); o = np.roll(l, -4, 0) - np.roll(l, 4, 0); o = unit(np.c_[o[:, 1], -o[:, 0]]); near = lambda x, y: int(np.argmin(np.hypot(l[:, 0] - x, l[:, 1] - y))); face_ = lambda i: np.arctan2(o[i, 1], o[i, 0])
    i = near(-118, -108); put('sea_gate', *(l[i] - o[i] * 1.), face_(i), 1.15, z=SEA); put('needle_1', *(l[i] + o[i] * 31.), 1., 1., z=SEA); i = near(-160, 30); put('needle_0', *(l[i] + o[i] * 13), 2., 1., z=SEA); i = near(120, 112); put('needle_1', *(l[i] + o[i] * 16), 4., .85, z=SEA); i = near(-128, 300); put('needle_0', *(l[i] + o[i] * 12), .6, 1.2, z=SEA); i = near(100, 370); put('sea_gate', *(l[i] - o[i]), face_(i), 1., z=SEA); put('needle_1', *(l[i] + o[i] * 27), 3., 1., z=SEA)
    top_ = lie(*(l - o * 2).T); cl = solid(*(l - o * .5).T)[1]
    for i in R.permutation(len(l))[:520]:      # what fell from them lies at their foot in the surf
        if top_[i] > SEA + 3 and cl[i] > .7: k = R.uniform(5.2, 9.5); c = l[i] + o[i] * k + R.normal(size=2) * .6; dist(MOLE, at(c[0]), at(c[1]))[0][0] > 7 and put('chalk_%d' % R.randint(4), *c, R.rand() * 6, R.uniform(.5, 1.9) * (1.2 - .06 * k), z=SEA - .1 - (k - 5) * .12 + R.normal() * .2, tilt=R.normal() * 14)
    for i in range(130): a = R.rand() * 6.28; k = R.uniform(141, 151); x, y = np.cos(a) * k, np.sin(a) * k; clear(at(x), at(y), 1)[0] and not (y < 0 and abs(x + 11) < 15) and coast(at(x), at(y))[0] < -12 and not inside(TARN, at(x), at(y))[0] and put('rock_%d' % R.choice([0, 1, 1, 3, 3]), x, y, a * 5, R.uniform(1., 2.2), -.15)
    g = R.uniform(-150, 150, (900, 2)); g = g[(np.max(np.abs(g), 1) > 62) & (np.hypot(*g.T) < 148)]; ok = clear(g[:, 0], g[:, 1], .8) & (lie(g[:, 0], g[:, 1]) > MERE_Z + .3) & (coast(g[:, 0], g[:, 1]) < -24); near = np.min([np.hypot(g[:, 0] - c[0], g[:, 1] - c[1]) - c[2] for c in PLACE.values()], 0)
    for i, (x, y) in enumerate(g[ok & (near > -2)][:230]): put('rock_%d' % R.choice([1, 2, 3, 3, 4, 4, 5]), x, y, R.rand() * 6, R.uniform(.8, 1.8), -.08)
    # the woods: each side of the land has trees of its own
    v = np.arange(-162, 162, 3.7); X, Y = np.meshgrid(v, v); X[::2] += 1.85; c = np.stack([X.ravel(), Y.ravel()], 1) + R.uniform(-1.25, 1.25, (X.size, 2)); x, y = c.T; rad = np.hypot(x, y); s = np.maximum(np.abs(x), np.abs(y)); deg = np.degrees(np.arctan2(y, x)) % 360; h = lie(x, y)
    near = np.min([np.hypot(x - q[0], y - q[1]) - q[2] * k for q, k in zip(PLACE.values(), (.75, .8, .85, .95, .95, .95, .55))], 0); T = np.array([(t['x'], t['y']) for t in trees_]); wet = np.min([np.where(inside(l, x, y), 0, dist(l, x, y)[0]) for l in (TARN, MERE, r.LAKE)], 0)
    slope = np.hypot(lie(x + .7, y) - h, lie(x, y + .7) - h) / .7; ok = (round_(x, y) - rad > 1.5) & (s > 56) & (near > 0) & clear(x, y, 1.9) & (dist(r.STREAM, x, y)[0] > 3.4) & (wet > 2.4) & (dist(T, x, y)[0] > 2.8) & (np.min([dist(l, x, y)[0] for l in r.ROADS], 0) > 3) & (slope < .72) & ~r.in_the_way(x, y); sea = coast(x, y); ok &= sea < -17; meadow = smooth(-38, -20, sea); burnt = np.exp(-(np.hypot(x - PLACE['dragon'][0], y - PLACE['dragon'][1]) / 34) ** 4)
    thick = np.where(rad > 146, .92, .62 + 1.1 * n2(x, y, .03, 90)) * (1 - .8 * meadow) * (1 - .45 * burnt); ok &= R.rand(len(x)) < thick
    side = {'fir': np.where((deg > 72) & (deg < 150), .78, np.where((deg > 295) | (deg < 20), .3, np.where((deg > 20) & (deg < 72), .1, .42))), 'snag': np.where(burnt > .3, .72, .06), 'oakg': np.where((deg > 195) & (deg < 240), .10, .02)}
    kind = np.where(R.rand(len(x)) < side['snag'], 'snag', np.where(R.rand(len(x)) < side['oakg'], 'oakg', np.where(R.rand(len(x)) < side['fir'], 'fir', 'gold')))
    for i in np.where(ok)[0]:
        t = dict(kind=str(kind[i]), x=float(x[i]), y=float(y[i]), z=float(h[i]) - .1, yaw=float(R.rand() * 360), size=float(R.uniform(.75, 1.25)), hue=float(R.rand()), n=int(R.randint(99)))
        if burnt[i] > .3 and t['kind'] != 'snag': t['kind'] = 'snag'
        trees_.append(t)
    t = [q for q in trees_ if q['kind'] == 'oakg' and max(abs(q['x']), abs(q['y'])) > 62]; [trees_.remove(q) for q in t if min(dist(w, at(q['x']), at(q['y']))[0][0] for w in WAYS) < 5.5]      # wide low boughs
    x, y, z_, w = [np.array([f(q) for q in trees_]) for f in (lambda q: q['x'], lambda q: q['y'], lambda q: q['size'], lambda q: {'oakg': 2.7, 'snag': .28}.get(q['kind'], .42))]; a = np.arange(12) * np.pi / 6; w = w * z_; g = lie(x[:, None] + np.cos(a) * w[:, None], y[:, None] + np.sin(a) * w[:, None]); lo, hi = g.min(1), g.max(1); c = lie(x, y); out = []
    for i, q in enumerate(trees_):
        if q['kind'] == 'oakg' and (hi[i] - lo[i] > .75 or c[i] - lo[i] > .4): q['kind'] = 'gold'; u = .42 * q['size']; k = lie(x[i] + np.cos(a) * u, y[i] + np.sin(a) * u); lo[i], hi[i] = k.min(), k.max()
        if q['kind'] != 'oakg' and hi[i] - lo[i] > .95: out.append(i); continue
        q['z'] = float(lo[i] - (.12 if q['kind'] == 'oakg' else .05))
    trees_[:] = [q for i, q in enumerate(trees_) if i not in set(out)]; print('trees left out on steep ground: %d' % len(out))
    b = [(p['x'], p['y'], 7. if p['mesh'] == 'timber_long' else 4.6) for p in places if p['mesh'].startswith('timber_')]; [places.remove(p) for p in list(places) if p['mesh'].startswith(('rock', 'trunk', 'stump', 'snag')) and any(np.hypot(p['x'] - x, p['y'] - y) < k for x, y, k in b)]      # nor through a bridge
    [places.remove(p) for p in list(places) if p['mesh'] == 'rock_3' and np.hypot(p['x'] - 73, p['y'] - 85) < 5.5]
    Q.stand(put, lamp, lamps, fires, windows, burns, trees_, lie, np.random.RandomState(292))
    # nothing that one could walk into stands on a road of the new land
    for p in places:
        x, y = p['x'], p['y']
        if max(abs(x), abs(y)) < 62 or y > 172 or not p['mesh'].startswith(('sign', 'lamp', 'milestone', 'bench', 'rock', 'trunk', 'menhir', 'boat', 'stump', 'woodpile')) or p['z'] < SEA: continue
        for _ in range(4):
            q = [dist(w, at(p['x']), at(p['y'])) for w in WAYS]; d = np.array([v[0][0] for v in q]); k = int(np.argmin(d))
            far = 1.95 + (1.2 * p['size'] if p['mesh'].startswith('rock') else 0.)
            if d[k] >= far: break
            c = WAYS[k][q[k][1][0], :2]; o = np.array([p['x'], p['y']]) - c
            if np.hypot(*o) < .05: o = np.array([1., .3])
            o = c + unit(o) * (far + .1); p['z'] += float(lie(at(o[0]), at(o[1]))[0] - lie(at(p['x']), at(p['y']))[0]); p['x'], p['y'] = float(o[0]), float(o[1])
        if (p['x'], p['y']) != (x, y):
            for l in lamps:
                if p['mesh'] == 'lamp' and np.hypot(l[0] - x, l[1] - y) < 1.5: l[0] += p['x'] - x; l[1] += p['y'] - y; l[2] += float(lie(at(p['x']), at(p['y']))[0] - lie(at(x), at(y))[0])
    settle(places, trees_)
    foot, a_ = 0, np.arange(8) * np.pi / 4      # a trunk stands on the lowest ground under its foot; none on a wall of rock
    for l_, k_ in ((trees_, lambda t: True), (places, lambda p: p['mesh'].startswith(('palm', 'reed')))):
        T_ = [t for t in l_ if k_(t)]; x_, y_ = np.array([t['x'] for t in T_]), np.array([t['y'] for t in T_]); r_ = .42 * np.array([t.get('size', 1.) for t in T_]); L_ = lie(x_[:, None] + np.cos(a_) * r_[:, None], y_[:, None] + np.sin(a_) * r_[:, None]); low = L_.min(1); bad = {id(t) for t, d_ in zip(T_, L_.max(1) - low) if d_ > 1.1}
        for t, z_ in zip(T_, low):
            if t['z'] > z_ - .04: t['z'] = float(z_ - .08); foot += 1
        l_[:] = [t for t in l_ if id(t) not in bad]; print('trunks set down', foot, 'taken off the rock', len(bad))
    for n_, x, y, a_, k_, z_ in (('rock_0', 154.2, -45.9, .4, 1.15, -4.7), ('rock_1', 152.9, -47.0, 2.1, 1.3, -4.2), ('rock_1', 155.7, -46.2, 4., 1.25, -5.1), ('rock_2', 154.1, -47.8, 1.2, 1.2, -5.0), ('rock_0', 157.5, -47.0, 3., .9, -5.5)): put(n_, x, y, a_, k_, z=z_)      # boulders before the step where the sand of the bay ends
WIDTH = dict(rock_0=1.7, rock_1=1.2, rock_2=.85, rock_3=.55, rock_4=.5, rock_5=.4, trunk=1.5, stump=.5, crag=2.4, gold_rock=.9, dune=.35, hibiscus=.7, broadleaf=.6, reed=.3, blue=.2, gold=.25, caps=.4, relic=.35, bench=.8, woodpile=.9, netrack=1.2, ember=.3, rust=.4, scrub=.4, menhir=.5, milestone=.3, sign=.2, lamp=.2, coral=.4, q_tomb=.45, q_gnarl=1., q_grave=.9, q_crypt=2.6, arcade=2.5, altar=.8, star=.2, shell=.2)
HARD = dict(cabin=3.6, stilts=3., lamp=.35, sign=.35, bench=.9, milestone=.35, altar=1.6, menhir=.7, woodpile=1.2, well=1.2, timber_=5., q_tomb=.7, q_grave=.7, q_crypt=2.6, fire=1.1, netrack=1.4, tower=5.)      # how far from its middle a thing fills the ground
p_small = lambda n: n.startswith('rock_') and n[5] in '2345'
def settle(places, trees_):
    """nothing hangs over a slope: what lies loose goes down to the lowest ground under its foot; small plants on a wall of rock are left out"""
    key = lambda n: n if n in WIDTH else next((k for k in sorted(WIDTH, key=len, reverse=True) if n.startswith(k + '_') or n == k), None); a = np.arange(8) * np.pi / 4; l = [p for p in places if key(p['mesh'])]; x, y, w = [np.array([f(p) for p in l]) for f in (lambda p: p['x'], lambda p: p['y'], lambda p: WIDTH[key(p['mesh'])] * p['size'])]; c = lie(x, y); g = np.sort(lie(x[:, None] + np.cos(a) * w[:, None], y[:, None] + np.sin(a) * w[:, None]), 1); down = np.minimum(g[:, 1] - c, 0); steep = (g[:, -2] - g[:, 1]) / (2 * w); n = gone = 0; out = set()
    for i, p in enumerate(l):
        if not -.75 < p['z'] - c[i] < .75 or p['mesh'].startswith('q_crow'): continue      # laid at a height of its own
        big = p['mesh'].startswith(('rock', 'chalk', 'stump', 'trunk', 'q_gnarl')); most = .8 if big else .7
        if steep[i] > most and not p['mesh'].startswith(('lamp', 'sign', 'bench', 'milestone', 'menhir', 'altar', 'arcade', 'crag', 'q_grave', 'q_crypt', 'woodpile', 'netrack')): out.add(id(p)); continue
        if p['mesh'][:5] == 'rock_' and p['mesh'][5] in '2345' and steep[i] > .5: out.add(id(p)); continue      # a loose stone would have rolled down
        if down[i] < -.05: p['z'] += float(max(down[i], -1.1 * w[i] - .2)) * (1. if not big else 1.05); n += 1
    # loose stones: none on a road, none in a house, a tomb, a lamp or a bench; every one bedded in the lowest ground under it
    stone = [i for i, p in enumerate(l) if p['mesh'].startswith(('rock_', 'gold_rock', 'chalk')) and id(p) not in out and c[i] > SEA - .2]; small = {i for i in stone if p_small(l[i]['mesh'])}; road = np.min([dist(q, x[stone], y[stone])[0] for q in [*WAYS, *Q.NW]], 0) if stone else []
    hard = [(p['x'], p['y'], next(v for k, v in HARD.items() if p['mesh'].startswith(k)) * p['size']) for p in places if p['mesh'].startswith(tuple(HARD))]; from scipy.spatial import cKDTree; T = cKDTree(np.array(hard)[:, :2]); R_ = np.array(hard)[:, 2]; bed = 0
    for i, r_ in zip(stone, road):
        p = l[i]; k = T.query_ball_point((x[i], y[i]), 8.); touch = any(np.hypot(hard[j][0] - x[i], hard[j][1] - y[i]) < R_[j] + w[i] * .55 for j in k)
        if i in small and (r_ < 1.25 + w[i] or touch): out.add(id(p)); continue
        low = float(g[i, 0]) - .10 * w[i]
        if p['z'] > low: p['z'] = low; bed += 1
    ins_ = 0
    for i, p in enumerate(l):      # a boulder, a stump, a fallen trunk of any size stays out of houses, wells, tombs and off the bridges
        if id(p) in out or not p['mesh'].startswith(('rock_', 'gold_rock', 'chalk', 'stump', 'trunk', 'snag', 'q_gnarl', 'scrub', 'rust')): continue
        if any(R_[j] > .9 and np.hypot(hard[j][0] - x[i], hard[j][1] - y[i]) < R_[j] + min(w[i], 3.5) * .85 for j in T.query_ball_point((x[i], y[i]), 10.)): out.add(id(p)); ins_ += 1
    house = [(q['x'], q['y'], 4.4 * q['size']) for q in places if q['mesh'].startswith('cabin')]; n_ = len(trees_); trees_[:] = [t for t in trees_ if not any(np.hypot(t['x'] - a_, t['y'] - b_) < k_ for a_, b_, k_ in house)]
    print('out of houses and things: %d, trees %d' % (ins_, n_ - len(trees_)))
    print('loose stones: %d, bedded %d' % (len(stone), bed)); places[:] = [p for p in places if id(p) not in out]
    for p in places:
        if p['mesh'].startswith('q_crow') and p['z'] - lie(at(p['x']), at(p['y']))[0] > .5 and p['y'] < 215:      # a crow goes with the stone it sits on
            t = min((q for q in l if q['mesh'].startswith('q_tomb')), key=lambda q: np.hypot(q['x'] - p['x'], q['y'] - p['y'])); i = l.index(t); p['z'] += float(t['z'] - (c[i] - .05))
    print('settled %d, left out %d' % (n, len(out)))
def panes(f):      # the windows of one house of the village: middle, which way it looks, width, height (its own axes: y is up)
    import struct; d = open(f, 'rb').read(); l = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + l]); B = d[28 + l:]; o = []
    for p in j['meshes'][0]['primitives']:
        if j['materials'][p['material']]['name'] != 'dark': continue
        a = j['accessors'][p['attributes']['POSITION']]; v = j['bufferViews'][a['bufferView']]; P = np.frombuffer(B, '<f4', a['count'] * 3, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 24, 3) if a['count'] % 24 == 0 else np.zeros((0, 24, 3))
        for q in P:
            lo, hi = q.min(0), q.max(0); c, s = (lo + hi) / 2, hi - lo; k = 0 if s[0] < s[2] else 2
            if s[k] < .1 and s[1] > .45 and s[2 - k] > .4: n = np.sign(c[k]); o.append([*(c + np.array([n * .16 if i == k else 0 for i in range(3)])), n if k == 0 else 0, n if k == 2 else 0, s[2 - k], s[1]])
    return sorted(o, key=lambda e: e[1])[:5]
def oakheart():
    """the chair's village, stone for stone as it was built (lang/Nguon/map.json): moved to the headland; what would stand in the sea, on the rim, in the harbour is left out, some of its barrels and crates go to the quay"""
    f = HERE + '/lang/Nguon/map.json'
    if not os.path.exists(f): print('no village here'); return
    m = json.load(open(f)); names = [q['name'] for q in m['meshes']]; go = lambda x, z, y: [x + VAT[0], z + BASE, y - VAT[1]]; g = np.random.RandomState(5); gone = 0
    for p in m['places']:
        n = names[p['mesh']]; a = np.array(p['at'], float); one = n.startswith(('ground', 'cobble', 'rails', 'stairs', 'drywall', 'falling')); x, y = a[:, 9] + VAT[0], -a[:, 11] + VAT[1]; k = np.ones(len(a), bool)
        if not one:
            tall = n.startswith(('autumn', 'birch', 'spruce', 'burnt')); k = (head(x, y) > (10. if tall else 7.)) & ((np.hypot(x, y) > (167 if tall else 163.5)) | (n.startswith(('gate', 'stake', 'fence', 'palisade')) & (y < -145))) & (np.hypot(x - YARD[0], y - YARD[1]) > (15 if tall else 12)) & (dist(QUAY, x, y)[0] > 9) & (np.min([dist(l, x, y)[0] for l in WAYS[14:16]], 0) > (6.2 if tall else 0 if n.startswith(('gate', 'stake', 'palisade')) else 2.4)); gone += int((~k).sum())
        a = a[k]
        if not one and len(a) and not n.startswith(('gate', 'stake', 'fence', 'palisade', 'house', 'mill')):      # near the edge everything follows the land as it is now
            x, y = x[k], y[k]; e = head(x, y) < 40; was = BASE + L.h(np.stack([x, y], 1) - VAT); now = lie(x, y); steep = np.hypot(lie(x + .4, y) - now, lie(x, y + .4) - now) / .4; big = n.startswith(('autumn', 'birch', 'spruce', 'burnt', 'log', 'stump')); a[:, 10] += np.where(e, now - was, 0); stay = ~e | ((now > SEA + (2.4 if big else 1.2)) & (steep < (.55 if big else .9))); gone += int((~stay).sum()); a = a[stay]
        a[:, 9] += VAT[0]; a[:, 10] += BASE; a[:, 11] -= VAT[1]; p['at'] = a.tolist()
    q = unit(QB - QA); n = np.array([q[1], -q[0]]); mid = (QA + QB) / 2
    for name, w in (('barrel', 16), ('crate', 14)):
        l = next(p for p in m['places'] if names[p['mesh']] == name)['at']
        for i in range(w): c = mid + q * g.choice([-9, 2, 9.6, 15]) + n * -3.1 + g.normal(size=2) * [.9, .8]; a, s = g.rand() * 6.3, g.uniform(.85, 1.1); l.append([s * np.cos(a), 0, s * -np.sin(a), 0, s, 0, s * np.sin(a), 0, s * np.cos(a), c[0], SEA + KEY, -c[1]])
    entry = lambda n: next(p for p in m['places'] if names[p['mesh']] == n)['at']; turned = lambda x, y, z, a, s=1.: [s * np.cos(a), 0, s * -np.sin(a), 0, s, 0, s * np.sin(a), 0, s * np.cos(a), float(x), float(z), float(-y)]
    small = entry('gate_small'); i = int(np.argmin([v[11] for v in small])); entry('gate_big').append(small.pop(i))      # the north gate, where the new road comes in, is a great one now
    m['places'] = [p for p in m['places'] if p['at'] and names[p['mesh']] != 'ground']; m['gates'] = [[*go(*v[:3]), *v[3:]] for v in m['gates']]; m['sails']['eye'] = go(*m['sails']['eye'])
    for w in m['people']: w['eye'] = go(*w['eye']); w.update(way=[[*go(*v[:3]), v[3]] for v in w['way']]) if 'way' in w else None
    m['lamps'] = [go(*v) for v in m['lamps']]; m['hearth'] = [go(*v) for v in m['hearth']]; m['smoke'] = [[*go(*v[:3]), v[3]] for v in m['smoke']]
    for c in m['cams']: c['eye'] = go(*c['eye'])
    m['panes'] = {q['name']: panes(HERE + '/lang/Nguon/m_%d.glb' % i) for i, q in enumerate(m['meshes']) if q['name'].startswith('house')}
    import nha_trong as NT; NT.settle(m, names)
    json.dump(m, open(HERE + '/lang/Nguon/lang.json', 'w'), default=float); print('village: %d copies, %d left out' % (sum(len(p['at']) for p in m['places']), gone))
def main():
    t0 = time.time(); only = sys.argv[1:]; say = lambda s: print('%5.1f s  %s' % (time.time() - t0, s), flush=True); jobs = []; keep = lambda name, fn, *a: jobs.append((name, fn, a)); ex, ey = PLACE['elder'][:2]
    keep('elder', 'oak', ex, ey, 23., 21); [keep('oakg_%d' % i, 'oak', 0., 0., 7.6 + .8 * i, 31 + i, 1) for i in range(4)]; [keep('%s_%s' % (k, w), k, w) for k in ('brook', 'pond') for w in 'ne']; keep('basalt', 'basalt', 7); keep('tower', 'tower'); keep('arcade_0', 'arcade', 1, 4, (2,)); keep('arcade_1', 'arcade', 2, 4, (0, 3)); keep('flags', 'flags', 1); [keep('menhir_%d' % i, 'menhir', i, 1.75 + .12 * i) for i in range(4)]; [keep('lintel_%d' % i, 'lintel', i) for i in range(2)]; keep('altar', 'altar', 1); keep('sea', 'sea'); keep('sea_arch', 'sea_arch', 4); keep('wreck', 'wreck', 5); keep('star', 'star', 0); [keep('%s_%d' % (k, i), k, i) for k, n in (('crag', 3), ('gold_rock', 3), ('chalk', 4), ('coral', 7), ('palm', 3), ('broadleaf', 2), ('hibiscus', 2), ('dune', 2), ('shell', 2)) for i in range(n)]; [keep('cabin_%d' % i, 'cabin', i, 6. - .5 * i, 4.4) for i in range(3)]; keep('stilts', 'stilts', 1); keep('pier', 'pier', 2); keep('boat', 'boat', 3); keep('timber_bridge', 'plankbridge', 4); keep('timber_long', 'plankbridge', 8, 12.6); keep('road_stones', 'road_stones'); keep('lane_fence', 'lane_fence'); [keep(k, k, 6) for k in ('quay', 'crane', 'netrack', 'lighthouse', 'mole', 'sloop')]; keep('well', 'well', 5); keep('fire', 'fire', 6); keep('woodpile', 'woodpile', 7); [keep('relic_%d' % i, 'relic', i) for i in range(3)]; keep('dragon', 'dragon', 9); [keep('caps_%d' % i, 'caps', i) for i in range(4)]; keep('drift', 'drift', 'drift'); keep('fly', 'drift', 'fly')
    [keep('chay_%d' % i, 'burnt_tree', i) for i in range(4)]; [keep('goc_chay_%d' % i, 'burnt_stump', i) for i in range(2)]; [keep('than_chay_%d' % i, 'burnt_log', i) for i in range(2)]
    [keep(n, 'crow', n) for n in (*Q.BODY, *TRONG.BODY)]; [keep('vach_%02d' % i, 'cliffs', i, CHUNKS) for i in range(CHUNKS)]; [keep('needle_%d' % i, 'needle', i + 1, 15. + 5 * i, 3.6 + i) for i in range(2)]; keep('sea_gate', 'sea_gate', 1); [keep('gorge_%d' % i, 'crow', 'gorge_%d' % i) for i in range(4)]
    book = OUT + '/so_rong.json'; meshes = json.load(open(book)) if os.path.exists(book) else {}; todo = [j for j in jobs if not only or any(j[0].startswith(o) for o in only)]
    part = next((o for o in only if o.startswith('dat:')), None)
    if not only or 'dat' in only or part:
        with Pool(int(os.environ.get('NAN', 0)) or min(10, os.cpu_count())) as pool: land(pool, part and [float(v) for v in part[4:].split(',')]); say('land')
    if todo:
        with Pool(int(os.environ.get('NAN', 0)) or min(10, os.cpu_count())) as pool: meshes.update(pool.map(make, todo, 1)); say('bodies')
    stand_all(places := [], lamps := [], trees_ := [], fires := [], windows := [], burns := []); lodges = [p for p in places if p['mesh'].startswith('cabin')]; import nha_trong as NT; places[:] = [p for p in places if not p['mesh'].startswith('cabin') and not (p['y'] < -128 and p['mesh'].startswith(('dune', 'scrub', 'rust', 'rock_', 'stump', 'fallen', 'trunk')) and NT.filled(p['x'], p['y'], .5 * p['size'] + .2))]; oakheart(); json.dump(meshes, open(book, 'w')); old = json.load(open(OUT + '/rung.json')); meshes = {j[0]: meshes.get(j[0], 0) for j in jobs}
    json.dump(dict(meshes={**old['meshes'], **meshes}, new=list(meshes), solid=SOLID, places=places, trees=trees_, lamps=lamps, fires=fires, burns=burns + [[p['x'], p['y'], p['z'] + .1, 0, p['size'], True] for p in places if p['mesh'] == 'fire'] + [[*BEACON, SEA + 1.1 + 9.42, 2, 1.05, False]], lodges=lodges, windows=windows, level=LEVEL, half=HALF, top=TOP, n=N, ny=NY, low=LOW, zs=20., radius=RAD), open(OUT + '/rong.json', 'w'), default=float); say('%d new bodies, %d places, %d trees, %d lamps, %.1f M triangles new; the circle %.0f m2 = %.2f times the old map' % (len(meshes), len(places), len(trees_), len(lamps), sum(meshes.values()) / 1e6, np.pi * RAD ** 2, np.pi * RAD ** 2 / 126 ** 2))
if __name__ == '__main__': main()
