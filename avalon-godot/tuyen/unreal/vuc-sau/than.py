"""The lord of the deep, piece by piece, after the owner's eight pictures (1 unit = 100 pixels; x to his left, y backwards, z up, soles at 0).
PARTS is the list; J holds where the bones turn (his left side; the right side is its mirror). Skin is one soft clay for each region, bronze is a sheet beaten over a base, barnacles grow on whatever they are dropped on."""
import os, numpy as np; from nen import *; from scipy.spatial import cKDTree
PARTS = []; J = {}
class Part:
    def __init__(s, name, bone, mat, f, c, lo, hi, cell=.014, tris=4000, mirror=False): s.name, s.bone, s.mat, s.f, s.c, s.lo, s.hi, s.cell, s.tris, s.mirror = name, bone, mat, f, c, np.array(lo, float), np.array(hi, float), cell, tris, mirror; PARTS.append(s)
C = lambda *c: (np.array(c, float) / 255) ** 2.2
mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
# ==== joints
J.update(pelvis=(0, .05, 5.0), spine=(0, .10, 5.85), chest=(0, .15, 6.75), neck=(0, .22, 8.0), head=(0, -.05, 8.55), jaw=(0, -.62, 8.05), clav=(.55, .35, 7.75), arm=(1.78, .47, 7.15), elbow=(2.32, .64, 5.86), wrist=(3.36, -.02, 4.68), thigh=(.98, .05, 4.62), knee=(1.27, .02, 3.0), ankle=(1.58, .32, 1.0), ball=(1.80, -.55, .38), wing=(.50, 1.0, 7.10))
FING = dict(Index=[(3.60, -.52, 4.02), (3.53, -.72, 3.74), (3.38, -.82, 3.38), (3.16, -.84, 2.84)], Middle=[(3.80, -.26, 3.96), (3.88, -.34, 3.60), (3.83, -.36, 3.18), (3.60, -.36, 2.62)], Little=[(3.90, .06, 3.90), (4.04, .06, 3.56), (4.05, .05, 3.24), (3.92, .04, 2.80)], Thumb=[(3.28, -.34, 4.48), (3.02, -.72, 4.28), (2.80, -1.00, 3.98), (2.70, -1.10, 3.42)])
TOE = [[(1.42, -.05, .78), (1.16, -.55, .56), (1.10, -.86, .36), (1.08, -1.26, .03)], [(1.56, -.10, .84), (1.48, -.72, .62), (1.47, -1.10, .40), (1.47, -1.58, .03)], [(1.74, -.08, .82), (1.98, -.66, .60), (2.06, -1.00, .39), (2.13, -1.46, .03)], [(1.86, .06, .70), (2.24, -.28, .50), (2.40, -.52, .34), (2.54, -.90, .03)]]
TEN = dict(A=[(.17, -.98, 8.36, .19), (.26, -1.30, 7.95, .18), (.35, -1.46, 7.45, .162), (.38, -1.52, 6.95, .135), (.27, -1.50, 6.52, .105), (.21, -1.50, 6.20, .075), (.27, -1.53, 5.98, .05), (.38, -1.55, 5.98, .027)],
    B=[(.36, -.88, 8.32, .16), (.56, -1.12, 7.92, .155), (.76, -1.24, 7.45, .138), (.80, -1.28, 6.98, .115), (.68, -1.27, 6.56, .092), (.65, -1.28, 6.26, .068), (.77, -1.31, 6.06, .045), (.88, -1.33, 6.13, .026)],
    C=[(.46, -.80, 8.36, .155), (.76, -1.02, 8.10, .155), (1.06, -1.12, 7.72, .142), (1.20, -1.16, 7.28, .118), (1.12, -1.18, 6.92, .094), (1.12, -1.20, 6.66, .070), (1.26, -1.23, 6.52, .046), (1.38, -1.25, 6.62, .026)],
    D=[(.52, -.55, 8.45, .13), (.74, -.62, 8.22, .125), (.84, -.70, 7.94, .10), (.80, -.78, 7.72, .07), (.70, -.82, 7.68, .045), (.66, -.82, 7.76, .026)])
NT = dict(A=7, B=7, C=7, D=4)
_bx = lambda px, py: (px, py)
RIB = [[(470, 185), (440, 130), (410, 85), (378, 52), (347, 38)], [(455, 215), (400, 160), (352, 118), (322, 96), (293, 88)], [(445, 226), (380, 182), (310, 152), (250, 155), (212, 187)], [(446, 246), (370, 221), (300, 215), (240, 236), (207, 282)], [(448, 268), (380, 266), (310, 282), (258, 316), (230, 372)], [(453, 290), (400, 302), (350, 332), (315, 384), (301, 452)], [(462, 306), (430, 332), (406, 372), (392, 420), (384, 482)]]
WU, WN = np.array([.755, .656, 0]), np.array([.656, -.755, 0])      # the wing lies in a plane: along WU and up; WN is its front
def wing3(px, py, cup=None): x = (512 - np.asarray(px, float)) / 100; z = (990 - np.asarray(py, float)) / 100; u = x / .755 - .4 * .656 / .755 * 0; u = (x + .4 * .656) / .755; w = -.42 + .16 * np.sin(np.clip((u - 1.1) / 3.4, 0, 1) * np.pi); return np.stack([u, z, w], -1)      # u, z, height over the plane
def w2p(q): q = np.asarray(q, float); return q[..., :1] * WU + q[..., 1:2] * [0, 0, 1.] + q[..., 2:3] * WN
RIBS = [cat(wing3(*np.array(r, float).T), 40) for r in RIB]      # (u, z, w) along each rib
# ==== stuffs
def skin(tone=0., pink=None, web=None, lump=1.):
    def c(P, N, bend):
        a, b = fbm(P, .9, 11), fbm(P + 5, 2.6, 21); k = cells(P + .05 * noise(P, 5, 5)[:, None], 7.5, 31)[0]; col = mix(np.broadcast_to(C(74, 70, 92), P.shape), C(104, 82, 114), sm(-.35, .55, a + .55 * b + tone + .010 * np.clip(bend, -20, 20))); col = mix(col, C(140, 94, 136), .50 * sm(.18, .75, fbm(P + 9, 1.5, 41) + .3 * b + tone)); col = mix(col, C(80, 84, 108), .55 * sm(.1, .6, fbm(P + 2, 1.2, 51) - tone)); col = col * (.62 + .46 * sm(0, .10, k))[:, None] * (.60 + .55 * sm(-14, 10, bend))[:, None] * (.82 + .36 * sm(-.6, .6, noise(P, 12, 61)))[:, None]
        sp = sm(.46, .62, noise(P, 17, 71)); col = mix(col, C(142, 128, 160), .45 * sp); wet = sm(-.4, .6, b); ro = .50 - .13 * wet + .10 * sm(.05, 0, k) - .06 * sp; me = 0 * a; em = 0 * P
        if pink is not None: t = pink(P); col = mix(col, mix(C(156, 98, 134), C(200, 142, 154), sm(-.4, .5, b)), t); ro = ro - .04 * t
        if web is not None: t = web(P); col = mix(col, mix(C(120, 66, 114), C(160, 92, 148), sm(-.4, .5, noise(P * [1, 1, .4], 9, 81))), t); ro = ro - .05 * t
        k2 = cells(P + .03 * noise(P, 9, 6)[:, None], 17, 33)[0]; col = col * (.98 * (1 - .42 * sm(.07, 0, k)) * (1 - .30 * sm(.06, 0, k2)) * (1 + .16 * sm(.10, .30, k2) * sm(.05, .2, k)) * (1 + .013 * np.clip(bend, -22, 12)))[:, None]      # dark in the furrows, lighter on the pebbles
        return col, ro, me, em
    return c
def bronze(H, old=0., rust=None):
    def c(P, N, bend):
        h = H(P); a, b, d = fbm(P, 1.6, 121), fbm(P, 5, 131, 4), fbm(P + 4, 11, 141); cav = np.clip(h + .012 * bend, 0, 1); col = mix(mix(C(64, 76, 72), C(102, 124, 114), sm(-.45, .5, a + .5 * b)), C(122, 148, 134), .6 * sm(.1, .7, b + .5 * d)); worn = sm(.52, .95, cav + .25 * b + .12 * d); col = mix(col, C(134, 142, 114), .55 * worn); ru = sm(.17, .46, b * .8 + .45 * a + .3 * d + (rust(P) if rust else 0) + old); col = mix(col, C(122, 80, 54), .66 * ru); col = col * (.70 + .42 * sm(.0, .45, cav + .25 * d + .12))[:, None]
        return col, .50 + .14 * sm(-.5, .5, d) + .14 * ru - .16 * worn, .34 + .22 * worn - .24 * ru, 0 * P
    return c
def horn(P, N, bend): a = fbm(P * [1, 1, .35], 8, 171, 4); return mix(mix(C(66, 48, 34), C(136, 112, 82), sm(-.5, .5, a)), C(190, 172, 138), .5 * sm(.2, .7, a + .01 * bend)), .30 + .12 * a, 0 * a, 0 * P
def shellc(P, N, bend): a = fbm(P, 9, 181); return mix(mix(C(104, 96, 84), C(186, 178, 160), sm(-.4, .5, a + .012 * np.clip(bend, -40, 40))), C(60, 52, 48), .55 * sm(.25, .6, noise(P, 21, 191))), .62 + .1 * a, 0 * a, 0 * P
def amethyst(P, N, bend): a, b = fbm(P, 3.5, 201), noise(P, 11, 211); v = sm(.05, 0, cells(P, 4, 221)[0]); col = mix(mix(C(66, 18, 96), C(152, 58, 186), sm(-.5, .5, a + .5 * b)), C(222, 160, 240), .45 * v); return col, .07 + .05 * np.abs(a), 0 * a, col * (.16 + .22 * sm(-.2, .6, a) + .2 * v)[:, None]
def eyes(P, N, bend): r = np.linalg.norm(N - unit((.18, -.97, .05)), axis=1); col = mix(C(255, 236, 255), C(150, 50, 230), sm(.25, 1.0, r)); return col, .08 + 0 * r, 0 * r, col * (1.0 - .55 * sm(.4, 1.2, r))[:, None]
def rag(P, N, bend): a, b = fbm(P * [1, 1, .3], 5, 231, 4), fbm(P, 1.8, 241); t = sm(4.0, 1.7, P[:, 2]); col = mix(mix(C(52, 42, 56), C(92, 76, 92), sm(-.5, .6, a + .4 * b)), C(120, 100, 92), .55 * t * sm(-.3, .5, b)); return col * (.8 + .3 * sm(-.5, .5, noise(P * [3, 3, 1], 22, 251)))[:, None], .84 + .06 * a, 0 * a, 0 * P
def maw(P, N, bend): a = fbm(P, 6, 261); return mix(C(16, 8, 18), C(60, 20, 44), sm(-.3, .6, a)), .35 + 0 * a, 0 * a, 0 * P
# ==== relief of the hide
def hide(P, fine, k=1.):
    q = P + .05 * noise(P, 5, 5)[:, None]; c = cells(q, 7.5, 31); d = .016 * fbm(P, 1.6, 300) - .0105 * sm(.16, 0, c[0]) + .004
    if fine: d = d - .0062 * sm(.06, 0, cells(P + .03 * noise(P, 9, 6)[:, None], 17, 33)[0]) - .0030 * fbm(P, 15, 310) - .0012 * noise(P, 46, 311) - .0030 * sm(.46, .62, noise(P, 17, 71))
    if fine: w = noise(P * [1, 1, 1.0] + .10 * noise(P, 3, 7)[:, None], 6, 8); d = d - .0050 * sm(.22, 0, np.abs(np.sin(9 * w + 6 * P[:, 2]))) * sm(-.3, .4, fbm(P, 1.3, 9))
    return d * k
# ==== torso, neck and upper arms (one skin down to the middle of the forearm)
T = Clay()
T.egg((0, .02, 5.0), (1.08, .84, .80)).egg((0, -.08, 5.75), (1.04, .92, .85), .3).egg((0, .12, 6.95), (1.38, 1.02, 1.02), .35)
T.egg((.60, -.62, 7.12), (.64, .46, .48), .07, (.35, 0, 1)).egg((1.02, .42, 6.45), (.46, .52, .90), .12, (.25, 0, 1)).egg((.72, .82, 7.25), (.56, .34, .60), .18).egg((.34, .80, 6.05), (.26, .24, .75), .16)
for z, w in ((6.36, .30), (5.96, .30), (5.58, .28)): T.egg((.27, -.92, z), (w * .92, .17, .21), .07)
for z in (6.42, 6.10, 5.80): T.egg((.84, -.58 + .05 * (6.4 - z), z), (.28, .26, .15), .08, (-.5, .3, 1))
T.bone((.15, .40, 8.05), (1.40, .46, 7.72), .52, .40, .25).bone((0, .32, 7.6), (0, .06, 8.55), .64, .50, .25).bone((.10, -.35, 8.3), (.42, -.62, 7.55), .16, .14, .16)
T.bone((0, 1.18, 5.3), (0, 1.30, 7.9), .10, .12, .26, -1).bone((0, -1.18, 5.3), (0, -1.12, 7.1), .035, .05, .12, -1)
T.egg((1.80, .47, 7.08), (.54, .60, .66), .22).bone((1.80, .47, 7.05), (2.30, .63, 5.92), .44, .36, .15).egg((1.94, .13, 6.45), (.36, .35, .54), .05, (-.38, -.1, 1)).egg((2.22, .88, 6.42), (.32, .34, .56), .05, (-.38, -.1, 1)).egg((2.38, .78, 5.86), (.26, .24, .24), .12)
AX = unit(np.array(J['wrist']) - J['elbow']); T.bone((2.34, .62, 5.84), (3.10, .15, 4.98), .37, .32, .15).egg((2.60, .34, 5.64), (.27, .28, .42), .12, AX)
T.egg((.55, .98, 7.15), (.26, .28, .75), .22)      # where the wing grows out
FC = np.array(J['elbow']) + AX * .95
def torso(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return np.maximum(T(P), (Q - FC) @ AX - 1e3 * ((Q[:, 0] < 2.0)))
Part('Nguoi', '*torso', 'da_than', lambda P, fine=0: torso(P) + hide(P, fine), skin(0.), (-3.4, -1.45, 4.35), (3.4, 1.65, 8.95), .021, 90000)
# ==== leg and foot
L = Clay(False)
L.egg((.66, .05, 4.72), (.74, .80, .72)).bone((.98, .03, 4.5), (1.22, -.02, 3.1), .62, .40, .2).egg((1.36, -.36, 3.98), (.36, .40, .80), .07, (.14, .1, 1)).egg((.84, -.42, 3.76), (.30, .34, .66), .06, (.22, .1, 1)).egg((1.08, -.60, 4.0), (.24, .20, .78), .05, (.18, .12, 1)).egg((1.10, .46, 3.90), (.46, .42, .80), .10, (.1, 0, 1))
L.egg((1.27, -.30, 2.98), (.30, .22, .30), .06).bone((1.27, .10, 3.0), (1.56, .30, 1.1), .42, .31, .2).egg((1.26, .56, 2.40), (.36, .44, .64), .08, (.12, .02, 1)).egg((1.60, .46, 2.36), (.32, .44, .68), .07, (.12, .05, 1)).egg((1.68, .02, 2.24), (.20, .26, .72), .06, (.12, .1, 1)).bone((1.30, -.24, 2.75), (1.52, .02, 1.3), .12, .10, .16)
L.egg((1.36, .36, 1.05), (.14, .16, .16), .12).egg((1.84, .34, 1.02), (.14, .16, .16), .12).egg((1.60, .34, .85), (.36, .42, .42), .2).egg((1.60, .62, .36), (.38, .38, .40), .18).bone((1.62, .15, .62), (1.80, -.55, .40), .42, .34, .2).bone((1.58, .72, 2.0), (1.60, .74, .7), .10, .11, .14)
for t in TOE: L.way([np.array(q) for q in t[:3]], (.20, .185, .165), .12); L.egg(np.array(t[1]) + [0, 0, .04], (.205, .20, .17), .06); L.egg(np.array(t[2]) + [0, .04, .0], (.20, .17, .18), .05)
for i in range(3): a, b = TOE[i], TOE[i + 1]; L.web(np.array(a[1]) * [1, 1, .55], np.array(b[1]) * [1, 1, .55], (np.array(a[2]) + b[2]) / 2 * [1, .93, .6], .07, .10); L.web(np.array(a[1]) * [1, 1, .55], np.array(a[2]) * [1, 1, .6], (np.array(a[2]) + b[2]) / 2 * [1, .93, .6], .05, .08); L.web(np.array(b[1]) * [1, 1, .55], np.array(b[2]) * [1, 1, .6], (np.array(a[2]) + b[2]) / 2 * [1, .93, .6], .05, .08)
def toeweb(P): q = [np.linalg.norm(P[:, :2] - (np.array(TOE[i][2]) + TOE[i + 1][2])[:2] / 2 - [0, .12], axis=1) for i in range(3)]; return sm(.30, .12, np.min(q, 0)) * sm(.52, .30, P[:, 2]) * .9
def leg(P): return smax(smax(L(P), P[:, 2] - 5.02, .03), .0 - P[:, 2], .05)
creases = lambda P, z0, z1, f: .012 * np.sin(P[:, 2] * f + 2 * noise(P, 1.5, 7)) * sm(z0 - .25, z0, P[:, 2]) * sm(z1 + .25, z1, P[:, 2])
Part('Chan', '*leg', 'da_chi', lambda P, fine=0: leg(P) + hide(P, fine) * sm(.0, .10, P[:, 2]) + creases(P, .75, 1.35, 42), skin(-.02, web=toeweb), (-.35, -1.35, -.06), (2.75, 1.15, 5.1), .018, 62000, True)
# ==== hand (from under the bracer)
H = Clay(False); H.bone((3.02, .19, 5.10), (3.42, -.08, 4.56), .33, .27, .1).egg((3.55, -.16, 4.24), (.27, .40, .34), .14, (.25, -.2, -1))
for n in ('Index', 'Middle', 'Little'): f = [np.array(q) for q in FING[n]]; H.way([np.array((3.42, -.08 + (f[0][1] + .1) * .55, 4.55)), *f[:3]], (.15, .135, .125, .115), .10); H.egg(f[0], (.165, .165, .15), .06).egg(f[1], (.15, .15, .125), .05).egg((f[1] + f[2]) / 2, (.138, .138, .09), .04).egg(f[2] + [0, 0, .06], (.14, .14, .12), .04)
f = [np.array(q) for q in FING['Thumb']]; H.way([np.array((3.42, -.12, 4.52)), *f[:3]], (.17, .165, .15, .125), .12).egg(f[1], (.175, .175, .15), .06).egg(f[2] + [.02, .02, .05], (.15, .15, .12), .05)
WEB = [('Thumb', 'Index'), ('Index', 'Middle'), ('Middle', 'Little')]; webs = []
for a, b in WEB:
    A, B_ = [np.array(q) for q in FING[a]], [np.array(q) for q in FING[b]]; m = (A[2] + B_[2]) / 2 * .55 + (A[0] + B_[0]) / 2 * .45
    for t in ((A[0], B_[0], m), (A[0], A[1] * .35 + A[2] * .65, m), (B_[0], B_[1] * .35 + B_[2] * .65, m)): H.web(*t, .022, .05); webs.append(t)
W_ = Clay(False); [W_.web(*t, .01, .01) for t in webs]
def handweb(P): return sm(.07, .015, W_(P)) * sm(.035, .11, np.min([cone(P, np.array(FING[n][i]), np.array(FING[n][i + 1]), .09, .09) for n in FING for i in (0, 1)], 0))
fold = lambda P: .010 * np.sin(38 * P[:, 2] + 3 * noise(P, 2, 8)) * sm(4.05, 3.8, P[:, 2])
Part('Tay', '*hand', 'da_chi', lambda P, fine=0: H(P) + .55 * hide(P, fine) * (1 - .8 * handweb(P)) + fold(P) * (1 - handweb(P)), skin(-.05, web=handweb), (2.55, -1.3, 3.05), (4.35, .6, 5.45), .013, 32000, True)
def claw(name, bone, a, tip, r, bow, tris=1300):
    a, tip = np.array(a, float), np.array(tip, float); m = (a + tip) / 2 + bow; L_ = Loft([(*(a * 1.12 - tip * .12), r * .8, r * .9, r * .9), (*(a * .8 + m * .2), r, r * 1.1, r * 1.1), (*m, r * .74, r * .8, r * .8), (*(m * .4 + tip * .6 + np.array(bow) * .3), r * .42, r * .45, r * .45), (*tip, .012, .012, .012)], (0, 0, 1) if abs((tip - a)[2]) < .8 * np.linalg.norm(tip - a) else (0, -1, 0), 2, 30)
    Part(name, bone, 'vuot', lambda P, fine=0: L_(P)[0] + (.003 * fbm(P * [1, 1, .4], 14, 330) if fine else 0), horn, L_.lo - .08, L_.hi + .08, .009, tris, True)
for i, t in enumerate(TOE): claw('VuotChan%d' % i, 'Toe', np.array(t[2]) + [0, .02, .02], t[3], (.125, .14, .14, .125)[i], (0, -.05, .13))
for n in FING: claw('VuotTay' + n, n + '3', FING[n][2], FING[n][3], .092, (.05, -.07, .03) if n != 'Thumb' else (-.05, -.07, .02))
# ==== head
G = Clay()
G.egg((0, -.06, 8.93), (.69, .98, .54)).egg((0, .22, 8.74), (.72, .78, .20), .14).egg((0, .72, 8.36), (.95, .55, .20), .07, sign=-1).bone((0, -.68, 8.72), (0, -.86, 8.22), .40, .30, .22).bone((0, -.2, 8.6), (0, -.1, 8.0), .52, .42, .15)
G.bone((0, -1.02, 8.98), (0, .55, 9.42), .05, .05, .12).egg((0, -.80, 9.27), (.09, .11, .06), .06).egg((0, -.52, 9.40), (.08, .10, .06), .06).egg((.17, -.72, 9.22), (.14, .16, .07), .08)
G.egg((.44, -.72, 8.50), (.20, .24, .14), .09).egg((.285, -1.04, 8.64), (.15, .13, .07), .04, sign=-1).bone((.10, -1.10, 8.70), (.30, -1.07, 8.83), .075, .115, .05).bone((.30, -1.07, 8.83), (.50, -.90, 8.80), .115, .10, .05).bone((.50, -.90, 8.80), (.55, -.74, 8.56), .10, .09, .06).bone((.12, -1.09, 8.55), (.38, -.99, 8.51), .05, .075, .04).bone((.04, -1.10, 8.78), (.06, -1.06, 8.98), .035, .03, .05)
for k, r in TEN.items(): r = np.array(r); G.way(r[:2, :3] * [[1, 1, 1], [1, 1, 1]], (r[0, 3] * 1.08, r[1, 3] * .90), .12)
G.egg((0, -1.02, 7.92), (.14, .22, .34), .08, sign=-1)
wr = lambda P: .011 * np.sin(30 * P[:, 2] + 22 * np.abs(P[:, 0]) + 3 * noise(P, 2, 9)) * sm(-.45, -.8, P[:, 1]) * sm(8.75, 8.5, P[:, 2]) + .010 * np.sin(34 * P[:, 2] + 14 * P[:, 1] + 4 * noise(P, 1.5, 10)) * sm(8.8, 9.0, P[:, 2]) * sm(.2, -.4, P[:, 1])
Part('Dau', 'Head', 'da_dau', lambda P, fine=0: G(P) + .7 * hide(P, fine) + wr(P), skin(.12), (-1.0, -1.65, 7.55), (1.0, 1.1, 9.6), .014, 44000)
for s in (1,): Part('Mat', 'Head', 'mat', lambda P, fine=0: np.linalg.norm((P - V3(.285, -.93, 8.635)) * [1, 1, 1.25], axis=1) - .115, eyes, (.12, -1.1, 8.45), (.45, -.7, 8.8), .007, 1100, True)
Part('Mo', 'Jaw', 'vuot', lambda P, fine=0: smax(ell(P, V3(0, -.78, 7.92), (.15, .30, .27)), -ell(P, V3(0, -.98, 7.74), (.05, .3, .16)), .03), lambda P, N, bend: (mix(C(30, 24, 28), C(64, 52, 48), sm(-.4, .5, fbm(P, 8, 262))), .3 + 0 * bend, 0 * bend, 0 * P), (-.3, -1.2, 7.5), (.3, -.35, 8.3), .010, 1600)
def tentacle(k):
    r = np.array(TEN[k]); Lt = Loft([(*q[:3], q[3], q[3], q[3]) for q in r], (0, 1, 0), 2, 70, (0, 0)); s = np.linspace(0, Lt.len, 400); rad = np.interp(s, Lt.L, Lt.R[:, 0]); n = np.r_[0, np.cumsum(np.diff(s) / (1.02 * rad[1:] + .010))]; s0 = .30 * Lt.len
    def suck(P):      # two rows of cups on the side that looks inwards and back; q = distance from the middle of a cup in its own size
        d, l, th, rr = Lt(P); q = np.interp(l, s, n); R = np.interp(l, s, rad); best = np.full(len(P), 9.); z = np.zeros(len(P))
        for row, a0 in enumerate((-.62, .62)):
            j = np.round(q - row * .5) + row * .5; lj = np.interp(j, n, s); a = (th - (np.pi - SGN[k]) - a0 + np.pi) % (2 * np.pi) - np.pi; m = np.hypot((l - lj), a * np.maximum(R, .02)) / (.44 * np.interp(lj, s, rad) + .006); best = np.minimum(best, np.where(lj > s0, m, 9))
        return d, best, R, l, th
    def f(P, fine=0): d, q, R, l, th = suck(P); ring = np.exp(-((q - .74) / .22) ** 2); return d - .30 * R * ring * (q < 1.6) + .16 * R * sm(.55, .2, q) + .05 * R * np.sin(l / np.maximum(R, .03) * 5.2 + 1.5 * noise(P, 3, 12)) * sm(1.1, 1.6, q) + .35 * hide(P, fine) * np.clip(R / .15, .2, 1) - (.02 * sm(.5, 0, l) if 0 else 0)
    def pinkish(P): d, q, R, l, th = suck(P); return np.maximum(sm(1.15, .9, q), .55 * sm(.25, .95, l / Lt.len) * sm(.4, 1.6, np.abs((th - (np.pi - SGN[k]) + np.pi) % (2 * np.pi) - np.pi) * -1 + 2.4)) * (1 - .55 * sm(.35, .1, q))
    Part('XucTu' + k, '*ten' + k, 'da_dau', f, skin(.16, pinkish), Lt.lo - .1, Lt.hi + .1, .010 if k != 'D' else .008, 15000 if k != 'D' else 6000, True); return Lt
SGN = dict(A=1.55, B=1.55, C=1.5, D=1.3); TL = {k: tentacle(k) for k in TEN}
# ==== wings
RT = [cKDTree(r) for r in RIBS]
_at = lambda r, t: np.array([np.interp(t, np.linspace(0, 1, len(r)), r[:, c]) for c in range(2)]); out = [_at(RIBS[0], 0) + [-.25, -.15]] + [_at(RIBS[0], t) for t in np.linspace(.1, .80, 9)]
for i in range(6):
    a, b = RIBS[i], RIBS[i + 1]; p0, p2 = _at(a, .82), _at(b, .80); m = (_at(a, .62) + _at(b, .62)) / 2; q = [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * (2 * m - (p0 + p2) / 2) * 1.0 + t * t * p2 for t in np.linspace(0, 1, 14)]; out += q
out += [_at(RIBS[6], t) + [-.10 * (1 - t), -.02] for t in np.linspace(.78, .3, 6)] + [np.array((1.05, 6.4)), np.array((.85, 6.8))]
WE = poly_edge(np.array(out), 200)
from scipy.interpolate import RBFInterpolator
_pts = np.concatenate([r[::5] for r in RIBS]); _h = RBFInterpolator(_pts[:, :2] + np.random.default_rng(0).normal(size=(len(_pts), 2)) * 1e-4, _pts[:, 2], smoothing=.02); _g = np.stack(np.meshgrid(np.arange(.3, 5.2, .05), np.arange(4.6, 10., .05)), -1); WH = Pic(_h(_g.reshape(-1, 2)).reshape(_g.shape[:2]), 20, -.3 * 20, -4.6 * 20)
HOLE = np.array([(2.35, 8.55, .07), (3.0, 8.35, .035), (3.55, 7.65, .06), (3.2, 6.6, .05), (2.55, 6.15, .07), (2.95, 5.95, .035), (1.95, 6.0, .05), (3.7, 7.25, .03)])
RC = [Loft([(*w2p(np.array([q[0], q[1], q[2]])), *([.108 * (1 - .52 * t) * (1 if t < .80 else max(.06, (1 - t) / .20) ** .75) + .006] * 3)) for t, q in zip(np.linspace(0, 1, 14), r[np.linspace(0, 39, 14).astype(int)])], WN, 2, 60, (0, 0)) for r in RIBS]
def wuv(P): return P @ WU, P[:, 2], P @ WN
def ribs_(P): D = np.stack([c(P)[:2] for c in RC]); return D[:, 0], D[:, 1]
def membrane(P):
    u, z, w = wuv(P); e = WE(u, z) + .05 * fbm(P, 3.2, 401) * 1.2 + .05 * sm(.1, .5, noise(P, 5.5, 402)); hole = np.min([h[2] * (1 + .35 * noise(P, 6, 403)) - np.hypot(u - h[0], z - h[1]) for h in HOLE], 0); return np.abs(w - WH(u, z) + .03 * np.sin(5 * u + 2 * z)) - .020 - .02 * sm(-.2, -1.2, e), smax(e, hole, .03)
def wing(P, fine=0):
    m, e = membrane(P); d = smax(m, e, .03); D, S = ribs_(P); r = D + .010 * np.sin(24 * S) * sm(3, 1, S) + .02 * sm(.12, .0, np.abs((S / 1.05) % 1 - .5)) * 0
    for q in r: d = smin(d, q, .07)
    if fine: u, z, w = wuv(P); v = sm(.045, 0, cells(np.stack([u * .55, z, 0 * u], 1), 2.6, 411)[0]); d = d - .007 * v + .006 * fbm(P * [.6, .6, 2.2], 5, 412) + .3 * hide(P, 1) * sm(.05, -.0, r.min(0))
    return d
def wingc(P, N, bend):
    u, z, w = wuv(P); D, S = ribs_(P); rib = sm(.05, .0, D.min(0)); tip = sm(2.9, 3.4, np.where(D.min(0) < .1, S[D.argmin(0), np.arange(len(P))] / np.array([c.len for c in RC])[D.argmin(0)] * 3.8, 0)); far = sm(-1.15, -.05, WE(u, z)); a, b = fbm(P, 1.6, 421), fbm(P * [.7, .7, 2.4], 4, 422); base = skin(-.1)(P, N, bend); col = mix(mix(C(80, 68, 96), C(134, 84, 118), sm(.15, .95, far + .35 * a)), C(176, 104, 134), .6 * sm(.65, 1.15, far + .3 * b)); col = col * (.76 + .4 * sm(-.5, .5, b))[:, None]; v = sm(.045, 0, cells(np.stack([u * .55, z, 0 * u], 1), 2.6, 411)[0]); col = mix(col, C(70, 54, 78), .55 * v); col = mix(col, base[0], rib * .85); col = mix(col, C(120, 84, 72), tip * rib); return col, .52 - .06 * b - .06 * rib, 0 * a, col * (.03 * (1 - rib) * far)[:, None]
lo = np.min([c.lo for c in RC], 0) - .15; hi = np.max([c.hi for c in RC], 0) + .15; Part('Canh', '*wing', 'canh', wing, wingc, lo, hi, .013, 62000, True)
# ==== bronze
def spiral(u, v, R, turns=2.6, a0=0., hand=1):      # a ram's-horn shell: height 0..1 and how far round (for ribs and rust)
    r = np.hypot(u, v) + 1e-6; th = hand * np.arctan2(v, u) - a0; b = .19; x = np.log(R / r) / (2 * np.pi * b) - th / (2 * np.pi); n = np.floor(x); q = x - n; big = (n + th / (2 * np.pi)) ; ok = (n >= 0) & (big < turns); r1 = R * np.exp(-b * 2 * np.pi * (n + th / (2 * np.pi))); r0 = r1 * np.exp(-b * 2 * np.pi); c = (r1 + r0) / 2; hw = (r1 - r0) / 2; h = np.sqrt(np.clip(1 - ((r - c) / hw) ** 2, 0, 1)) * (hw / (R * .35)); h = np.where(ok, h, 0); core = r < R * np.exp(-b * 2 * np.pi * turns); return np.where(core, .22, h), np.where(ok, big, 9), ok | core
def shell_h(u, v, R, **k): h, a, ok = spiral(u, v, R, **k); rib = .5 + .5 * np.cos(a * 2 * np.pi * 15); return h * (.80 + .20 * rib), a, ok
def curlline(u, v, R, w, a0=0., hand=1, b=.16, turns=1.5):      # a thin raised scroll
    r = np.hypot(u, v) + 1e-6; th = hand * np.arctan2(v, u) - a0; x = np.log(R / r) / (2 * np.pi * b) - th / (2 * np.pi); n = np.round(x); big = n + th / (2 * np.pi); d = np.abs(r - R * np.exp(-2 * np.pi * b * big)); ww = w * np.exp(-1.2 * np.maximum(big, 0) / turns); return np.where((big > 0) & (big < turns), np.sqrt(np.clip(1 - (d / ww) ** 2, 0, 1)), 0)
def sheet(name, bone, base, uv, outline, art=None, lo=None, hi=None, thick=.05, rise=.06, rim=.055, cell=.012, tris=9000, mirror=False, rust=None, edge_=None, back=-.02):
    E = poly_edge(outline) if edge_ is None else None
    def H_(P): u, v = uv(P); e = E(u, v) if E is not None else edge_(u, v); r = np.sqrt(np.clip(1 - ((e + rim * .55) / (rim * .62)) ** 2, 0, 1)); h = .15 + .60 * r; return np.maximum(h, art(u, v)) if art else h
    def f(P, fine=0): u, v = uv(P); e = E(u, v) if E is not None else edge_(u, v); d = base(P); h = H_(P); o = smax(d - thick - rise * h, e, .02); o = smax(o, -(d - back), .012); return o + (.0040 * fbm(P, 6, 320) + .0050 * sm(.30, .55, noise(P, 10, 321)) + .0012 * noise(P, 30, 322) if fine else 0)
    Part(name, bone, 'dong_vai' if name in ('GiapVai', 'GiapTay') else 'dong_hong', f, bronze(H_, rust=rust), lo, hi, cell, tris, mirror); return f
SC, SR = V3(1.62, .46, 7.10), V3(.86, .98, .96)
def sbase(P): return ell(P, SC, SR)
def suv(P): q = (P - SC) / SR; a = np.arctan2(-q[:, 1], q[:, 0]); e = np.arctan2(q[:, 2], np.hypot(q[:, 0], q[:, 1]) + 1e-9); return a, e * 1.0
SO = smooth2([(2.02, .60), (1.30, 1.02), (.3, 1.14), (-.6, 1.05), (-1.25, .72)], 40) + smooth2([(-1.25, .72), (-1.42, .1), (-1.38, -.42)], 14) + smooth2([(-1.38, -.42), (-1.0, -.28), (-.56, -.50)], 14) + smooth2([(-.56, -.50), (-.12, -.30), (.34, -.56)], 14) + smooth2([(.34, -.56), (.72, -.28), (1.02, -.44)], 14) + smooth2([(1.02, -.44), (1.35, -.12), (2.10, .02)], 14) + smooth2([(2.10, .02), (1.92, .32), (2.02, .60)], 10)
def sart(u, v):
    h = shell_h(u - .86, v - .28, .60, turns=2.4, a0=-1.0, hand=-1)[0] * 1.9; line = np.sqrt(np.clip(1 - ((v + .20 + .10 * np.sin(2.2 * u + .6)) / .035) ** 2, 0, 1)) * .6 * (u < .75); return np.maximum(h, line)
pauld = sheet('GiapVai', 'Pauldron', sbase, suv, SO, sart, (.65, -.85, 6.2), (2.85, 1.75, 8.35), .05, .095, .06, .012, 26000, True, lambda P: .16 * np.cos(shell_h(suv(P)[0] - .86, suv(P)[1] - .28, .60, turns=2.4, a0=-1.0, hand=-1)[1] * 2 * np.pi * 7.5))
# bracer: a cuff between two rings, higher on the outside
BA = np.array(J['elbow']) + AX * .50; BZ = AX; BX = unit(V3(.62, -.62, .48) - BZ * (V3(.62, -.62, .48) @ BZ)); BY = np.cross(BZ, BX)
def buv(P): q = P - BA; t = q @ BZ; a = np.arctan2(q @ BY, q @ BX); return a, t
def bbase(P): q = P - BA; t = q @ BZ; r = np.hypot(q @ BX, q @ BY); R = .43 - .13 * sm(-.1, .75, t) + .035 * sm(.78, 1.0, t) + .05 * sm(.1, -.2, t); return (r - R) * .95
def bedge(a, t): top = -.02 - .22 * np.exp(-((a) / .55) ** 2) - .05 * np.cos(3 * a); bot = .97 + .03 * np.cos(2 * a); return np.maximum(top - t, t - bot)
def bart(a, t): h = np.maximum(curlline((a - .55) * .42, t - .46, .27, .036, 1.2, 1), curlline((a + .72) * .42, t - .52, .22, .034, 2.2, -1)); h = np.maximum(h, curlline((np.abs(a) - 2.35) * .42, t - .42, .22, .032, .5, 1)); return np.maximum(h * .8, .55 * np.sqrt(np.clip(1 - ((t - .82) / .028) ** 2, 0, 1)))
brac = sheet('GiapTay', 'ForearmTwist', bbase, buv, None, bart, np.minimum(BA, BA + BZ) - .62, np.maximum(BA, BA + BZ) + .62, .035, .065, .06, .011, 19000, True, edge_=bedge)
# belt, its great shell, the hanging plate, the hip plates
BE = V3(1.17, 1.10, 1)
def ring(P, k=0.): q = P[:, :2] / (BE[:2]); r = np.hypot(q[:, 0], q[:, 1]) + 1e-9; return (r - 1) * 1.12 - k
def ruv(P): return np.arctan2(P[:, 0], -P[:, 1]), P[:, 2]
def redge(a, z): s = np.abs(a); top = 5.20 + .20 * sm(.45, .75, s) * sm(2.9, 2.5, s) * sm(-1, 1, 0 * s) + .03 * np.cos(9 * a); bot = 4.74 + .06 * np.cos(5 * a); return np.maximum(z - top, bot - z)
def rart(a, z): s = np.abs(a); y = z - 5.13; return np.maximum(.62 * np.sqrt(np.clip(1 - (y / .035) ** 2, 0, 1)), .5 * (np.hypot(((a * 1.15 + .2) % .4 - .2), z - 4.96) < .05))
belt = sheet('Dai', 'Pelvis', lambda P: ring(P), ruv, None, rart, (-1.45, -1.4, 4.5), (1.45, 1.4, 5.6), .05, .05, .055, .013, 20000, edge_=redge)
def boss(P, fine=0): u, z = P[:, 0], P[:, 2] - 5.05; h, a, ok = shell_h(u, z, .56, turns=2.7, a0=1.9, hand=-1); r = np.hypot(u, z); y = -(P[:, 1] + 1.14); d = np.maximum(y - .02 - .20 * h - .17 * np.sqrt(np.clip(1 - (r / .66) ** 2, 0, 1)), -y); return smax(d * .72, np.where(ok, r - .60, .56 * 0 + r - .50), .03) + (.004 * fbm(P, 7, 325) if fine else 0)
Part('OcDai', 'Pelvis', 'dong_hong', boss, bronze(lambda P: shell_h(P[:, 0], P[:, 2] - 5.05, .56, turns=2.7, a0=1.9, hand=-1)[0] * .75, rust=lambda P: .26 * np.cos(shell_h(P[:, 0], P[:, 2] - 5.05, .56, turns=2.7, a0=1.9, hand=-1)[1] * 2 * np.pi * 7.5)), (-.72, -1.62, 4.35), (.72, -1.05, 5.75), .010, 16000)
half = [(0, 4.86), (.46, 4.80), (.44, 4.60), (.36, 4.42), (.36, 3.72), (.40, 3.62), (.24, 3.48), (0, 3.08)]
TB = lambda P: -(P[:, 1] + 1.13 + .05 * (4.9 - P[:, 2])) - .10 * P[:, 0] ** 2 * -1
sheet('GiapTruoc', 'Tabard', TB, lambda P: (P[:, 0], P[:, 2]), half + [(-x, z) for x, z in half[::-1]], lambda u, v: np.maximum(curlline(u, v - 3.72, .13, .024, 0, 1), .62 * np.sqrt(np.clip(1 - ((np.maximum(np.abs(u) / .21, 0) * .62 + np.abs(v - 4.22) / .34 * .62 - .66) / .07) ** 2, 0, 1))), (-.6, -1.45, 2.95), (.6, -.95, 5.0), .045, .06, .05, .010, 9000)
def hips(z0, a0, a1, z1, name, bone, k, scal, tris):
    def base(P): z = P[:, 2]; return ring(P, k + .47 * np.maximum(4.95 - z, 0)) * .90
    n = 5; top = [(a0 + .1, z0), (a1 - .1, z0)]; low = []
    for i in range(n): u0, u1 = a1 + (a0 - a1) * i / n, a1 + (a0 - a1) * (i + 1) / n; low += [(u0 + (u1 - u0) * .02, z1 + .20 * abs((i / n) - .5) * 1.2), (u0 + (u1 - u0) * .5, z1 + .11 + .2 * abs(((i + .5) / n) - .5) * 1.2)]
    low.append((a0, z1 + .12)); o = [(a, z) for a, z in top + low]
    sheet(name, bone, base, ruv, o, lambda a, z: np.maximum(.45 * np.sqrt(np.clip(1 - ((np.abs(((a - a0) / (a1 - a0) * n) % 1 - .5) - .0) / .05) ** 2, 0, 1)) * (z < z0 - .15), 0), (.25, -2.2, z1 - .15), (2.6, 2.2, z0 + .15), .035, .05, .055, .013, tris, True)
hips(4.95, .56, 2.46, 3.98, 'HongTren', 'Tasset0', .12, .1, 24000); hips(4.35, .66, 2.40, 3.42, 'HongDuoi', 'Tasset1', .035, .1, 22000)
bk = [(0, 3.92), (.20, 4.12), (.30, 4.30), (.52, 4.22), (.66, 4.40), (.72, 4.72), (.50, 4.86), (.30, 5.22), (0, 5.34)]
sheet('GiapSau', 'Pelvis', lambda P: (P[:, 1] - 1.16 + .10 * P[:, 0] ** 2) - .04 * np.maximum(4.7 - P[:, 2], 0), lambda P: (P[:, 0], P[:, 2]), bk + [(-x, z) for x, z in bk[::-1]], lambda u, v: .55 * np.sqrt(np.clip(1 - ((np.abs(u) * .9 + np.abs(v - 4.95) - .30) / .04) ** 2, 0, 1)), (-.95, .9, 3.75), (.95, 1.5, 5.5), .05, .06, .05, .012, 9000)
# ==== gems
def crystal(name, bone, c, n, up, a, b, h, tris=500, mirror=False):      # a long six-sided stone with a table
    c = np.array(c, float); n = unit(n); up = np.array(up, float); up = unit(up - n * (up @ n)); s = np.cross(up, n); pl = [(s, a), (-s, a), (unit(s * b + up * a * 1.1), None), (unit(-s * b + up * a * 1.1), None), (unit(s * b - up * a * 1.1), None), (unit(-s * b - up * a * 1.1), None)]
    def f(P, fine=0):
        q = P - c; d = np.maximum(q @ n - h, -(q @ n) - .08)
        for k, (v, o) in enumerate(pl): o = o if o is not None else b * abs(v @ up); d = np.maximum(d, q @ v - o); w = unit(v * .72 + n * .70); d = np.maximum(d, q @ w - (o * .72 * .92 + h * .35 * .70 + .0))
        return d - .004
    Part(name, bone, 'ngoc', f, amethyst, c - max(a, b, h) * 1.25, c + max(a, b, h) * 1.25, .008, tris, mirror)
def on(base, uv0, inv): pass
def spot_ell(a, e, off=0.): q = V3(np.cos(e) * np.cos(a), -np.cos(e) * np.sin(a), np.sin(e)); p = SC + SR * q; n = unit(q / SR); return p + n * off, n
p, n = spot_ell(-.62, .72, .05); crystal('NgocVai', 'Pauldron', p, n, (0, .3, 1), .17, .25, .15, 520, True)
p = BA + BZ * .10 + BX * .46; crystal('NgocTay', 'ForearmTwist', p, BX, -BZ, .135, .22, .13, 520, True)
crystal('NgocTruoc', 'Tabard', (0, -1.22, 4.22), (0, -1, 0), (0, 0, 1), .125, .235, .09, 520); crystal('NgocSau', 'Pelvis', (0, 1.25, 4.93), (0, 1, 0), (0, 0, 1), .10, .18, .08, 520)
STUD = [(a, z, r) for a, z, r in ((.62, 5.18, .085), (.62, 4.96, .06), (.62, 4.74, .075), (1.55, 5.0, .12), (2.45, 5.0, .08), (2.75, 5.0, .06))]
sp = [np.array([BE[0] * np.sin(a) * 1.05, -BE[1] * np.cos(a) * 1.05, z]) for a, z, r in STUD]
Part('HatNgoc', 'Pelvis', 'ngoc', lambda P, fine=0: np.min([ell(P, c, (r, r, r * 1.15)) for c, (_, _, r) in zip(sp, STUD)], 0), amethyst, (.2, -1.45, 4.55), (1.5, 1.45, 5.4), .009, 2400, True)
Part('VanhNgoc', 'Pelvis', 'dong_hong', lambda P, fine=0: np.min([np.hypot(np.hypot((P - c) @ np.cross(unit(c * [1, 1, 0]), (0, 0, 1.)), (P - c)[:, 2] / 1.15) - r * 1.05, (P - c) @ unit(c * [1, 1, 0]) + .01) - .026 for c, (_, _, r) in zip(sp, STUD)], 0), bronze(lambda P: 0 * P[:, 0] + .7), (.2, -1.45, 4.5), (1.5, 1.5, 5.45), .009, 3600, True)
# ==== rags
def rags(name, bone, front, wide, z1, tris):
    s = -1 if front else 1
    def mid(P): x, z = P[:, 0], P[:, 2]; t = np.clip((5.0 - z) / 3.6, 0, 1); return (.96 + .22 * t if not front else .98 + .10 * t) - .16 * x ** 2 * (1 - .3 * t) + (.035 + .075 * t) * np.sin(x * 9.5 + 1.2 * np.sin(z * 1.1) + 1.0) + .05 * t * noise(P * [1.3, 0, .5], 1.3, 500)
    def bottom(x): return z1 + .5 * np.abs(np.sin(x * 4.1 + .8)) + 1.5 * sm(.25, 1.0, np.abs(x)) * (1 if front else .8)
    def f(P, fine=0):
        x, z = P[:, 0], P[:, 2]; w = P[:, 1] * s - mid(P); j = noise(P * [5, 0, .35], 2.2, 501); j = j + .8 * np.abs(noise(P * [9, 0, .5], 1.5, 506)); e = np.maximum(np.maximum(np.abs(x + .05 * noise(P, 1.2, 502)) - wide * (1 - .10 * sm(4.2, 2.5, z)), bottom(x) + 1.0 * j + .10 * noise(P * [14, 0, 2.5], 1, 503) - z), z - 5.0)
        if front: e = np.maximum(e, .13 - np.abs(np.abs(x) - .50) * 0 - 9 * (np.abs(x) < 9))      # one sheet behind the plate
        hole = .42 - np.abs(noise(P * [4.2, 0, 1.0], 1.4, 504) - .62) * 3 - sm(2.7, 3.7, z) * .7; e = np.maximum(e, hole * .25); return smax(np.abs(w) * .80 - .020, e, .015) + (.004 * noise(P * [30, 30, 6], 1, 505) if fine else 0)
    Part(name, bone, 'vai', f, rag, (-wide - .15, .55 if s > 0 else -1.5, z1 - .4), (wide + .15, 1.5 if s > 0 else -.55, 5.05), .0135, tris)
rags('VaiTruoc', '*front', True, .82, 1.55, 24000); rags('VaiSau', '*rear', False, .98, 1.45, 30000)
# ==== barnacles
def grow(name, bone, base, at, seed, mirror=True, tris=None, n=7, r=.22, size=(.035, .085), keep=None):
    """at: middles of colonies"""
    g = np.random.default_rng(seed); P, S = [], []
    for c in at:
        k = c[3] if len(c) > 3 else n
        for i in range(int(k)): s = size[0] + (size[1] - size[0]) * g.random() ** 1.7; s = s if i else size[1]; P.append(np.array(c[:3]) + g.normal(size=3) * r * (.55 if i else 0)); S.append(s)
    P, Nn = drop(lambda q: base(q), np.array(P)); S = np.array(S); ok = np.abs(base(P)) < .03
    for i in range(len(P)):      # none sits inside a bigger one
        for j in range(len(P)):
            if j != i and ok[i] and ok[j] and np.linalg.norm(P[i] - P[j]) < .75 * max(S[i], S[j]) and (S[i], i) < (S[j], j): ok[i] = False
    P, Nn, S = P[ok], Nn[ok], S[ok]; t = cKDTree(P); K = min(3, len(P)); ph = g.random(len(P)) * 6; U = np.cross(Nn, [.3, .2, 1.]); U /= np.linalg.norm(U, axis=1, keepdims=True); V_ = np.cross(Nn, U)
    def f(X, fine=0):
        _, i = t.query(X, K, workers=1); i = i.reshape(len(X), -1); d = np.full(len(X), 9.)
        for k in range(K): j = i[:, k]; q = X - P[j]; s = S[j]; h = (q * Nn[j]).sum(1) / s; a = np.arctan2((q * V_[j]).sum(1), (q * U[j]).sum(1)) + ph[j]; rr = np.linalg.norm(q - (h * s)[:, None] * Nn[j], axis=1) / s; R = 1.0 - .38 * np.clip(h, 0, 1.2) + .055 * np.cos(9 * a) + (.03 * np.cos(27 * a) if fine else 0); o = np.maximum((rr - R) * .85, h - .85 - .06 * np.cos(4 * a)); o = np.maximum(o, .36 - .28 * (.85 - h) - rr - 9 * (h < .25)); o = np.maximum(o, -h - .5); d = np.minimum(d, o * s)
        return d
    Part(name, bone, 'ha', f, shellc, P.min(0) - size[1] * 1.6, P.max(0) + size[1] * 1.6, size[1] * .13, tris or int(len(P) * 330), mirror); PARTS[-1].seat = P; return len(P)
pf = lambda q: pauld(q); COUNT = {}
def sp_(a, e): return tuple(spot_ell(a, e, .1)[0])
COUNT['vai'] = grow('HaVai', 'Pauldron', pf, [(*sp_(1.85, .72), 7), (*sp_(1.95, .2), 8), (*sp_(1.05, 1.05), 9), (*sp_(-.1, .95), 6), (*sp_(-1.15, .5), 7), (*sp_(-1.3, .05), 8), (*sp_(.98, -.3), 4), (*sp_(-.3, .0), 3), (*sp_(1.5, -.05), 4), (*sp_(-.62, -.35), 3)], 1, size=(.030, .10))
bp = lambda a, t: tuple(BA + BZ * t + .48 * (BX * np.cos(a) + BY * np.sin(a)))
COUNT['tay'] = grow('HaTay', 'ForearmTwist', brac, [(*bp(-.6, .05), 4), (*bp(.7, .0), 4), (*bp(.2, .95), 6), (*bp(-1.1, .95), 5), (*bp(1.6, .92), 5), (*bp(2.8, .9), 4), (*bp(1.7, .3), 3), (*bp(-1.9, .2), 3)], 2, r=.13, size=(.022, .068))
COUNT['khuyu'] = grow('HaKhuyu', 'Forearm', lambda q: torso(q) + hide(q, 0), [(2.72, .55, 5.75, 9), (2.62, .25, 5.85, 5)], 3, r=.17, size=(.022, .062))
COUNT['chan'] = grow('HaChan', 'Calf', lambda q: leg(q) + hide(q, 0), [(1.95, .25, 2.5, 11), (1.95, .1, 2.1, 6), (1.7, .7, 2.6, 5)], 4, r=.26, size=(.022, .075))
hb = lambda q: G(q) + .7 * hide(q, 0) + wr(q)
COUNT['dau'] = grow('HaDau', 'Head', hb, [(.5, -.05, 9.3, 9), (.62, .35, 9.1, 8), (.30, .55, 9.35, 5), (.55, .75, 8.9, 5), (.66, -.3, 9.0, 3)], 5, r=.20, size=(.022, .070))
COUNT['lung'] = grow('HaLung', 'Chest', lambda q: torso(q) + hide(q, 0), [(.33, 1.2, 7.35, 7), (.25, 1.2, 6.9, 5), (.4, 1.15, 6.2, 4)], 6, r=.17, size=(.022, .072))
COUNT['dai'] = grow('HaDai', 'Pelvis', belt, [(1.0, -.75, 5.05, 4), (1.2, -.35, 4.85, 5), (1.25, .5, 5.05, 4), (.85, .95, 4.95, 3)], 7, r=.12, size=(.03, .10))
ho = [p for p in PARTS if p.name in ('HongTren', 'HongDuoi')]
COUNT['hong0'] = grow('HaHong0', 'Tasset0', ho[0].f, [(1.5, -.7, 4.4, 5), (1.7, .1, 4.3, 6), (1.35, .9, 4.4, 5)], 8, r=.20, size=(.024, .080)); COUNT['hong1'] = grow('HaHong1', 'Tasset1', ho[1].f, [(1.6, -.8, 3.8, 5), (1.85, .1, 3.7, 6), (1.5, .95, 3.8, 5)], 9, r=.20, size=(.024, .075))
if __name__ == '__main__': print(len(PARTS), 'parts', sum(p.tris * (1 + p.mirror) for p in PARTS), 'triangles', COUNT); [print(k, sum(p.mat == k for p in PARTS)) for k in sorted({p.mat for p in PARTS})]
