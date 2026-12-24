"""Footwork of the bosses (bộ pháp): the whole body goes somewhere while the hands do what they do, and the feet carry it there.
A move that is keyed on the spot stays as it is; Way says where the root goes meanwhile (lunges, side steps, turns, leaps), and Dance plans the feet: a foot stands where it was set down until it has to go, then it is lifted, flown and set down, one after the other. Nothing slides.
In a boss: C.bake(name, danced(m, f, secs, way), secs, ...) where f(t), t 0..1, gives the pose. All lengths are in units of the body (k), turns in radians, times in seconds."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from bones import *

TAU = 2 * np.pi
def _sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


class Way:
    """A road for the root, written blow by blow. Every call goes on from where the last one ended; home() brings him back to his place."""
    def __init__(s): s.P = [[0., 0., 0., 0.]]; s.up = []; s.low = []

    def _put(s, t, x, z, a):
        t = max(t, s.P[-1][0] + .04); s.P.append([t, x, z, a]); return s
    def at(s, t, x=None, z=None, a=None): p = s.P[-1]; return s._put(t, p[1] if x is None else x, p[2] if z is None else z, p[3] if a is None else a + TAU * round((p[3] - a) / TAU))      # the angle is where he looks, however often he has turned before
    def hold(s, t): return s.at(t)

    def lunge(s, t, z=.38, x=0., back=.14, a=0., wind=.50, stay=.16):
        """He gives way, then throws his weight ahead: the blow lands at t. x: the place aside, z: ahead, both where he ends."""
        p = s.P[-1]; w = min(wind, (t - p[0]) * .92)
        if t - w - p[0] > .10: s.hold(t - w)
        s._put(t - w * .42, p[1] * .6 + x * .4 - (x - p[1]) * .25, p[2] - back, p[3] - a * .8); s._put(t - .01, x, z, p[3] * 0 + a + round(p[3] / TAU) * TAU); return s._put(t + stay, x, z + .02, a * .8 + round(p[3] / TAU) * TAU)

    def spin(s, t0, t1, n=1, x=None, z=None):
        """Whole turns over the feet between t0 and t1."""
        p = s.P[-1]; b = round(p[3] / TAU) * TAU
        if t0 - p[0] > .06: s.hold(t0)
        q = s.P[-1]; x = q[1] if x is None else x; z = q[2] if z is None else z; m = 5; hop = (t1 - t0) / abs(n) < .95; e = 0.
        if hop: s.up.append((t0 + .04, t1 - .04, .10)); s.low += [(t0, .07), (t1 + .05, .09)]; m = 10; e = .035      # too quick for steps: he springs round, and turns only while he is off the ground
        for i in range(1, m + 1): u = i / m; w = float(.66 * u + .34 * _sm(0, 1, u)) if hop else float(_sm(0, 1, u)); s._put(q[0] + e + (t1 - 2 * e - q[0]) * u, q[1] + (x - q[1]) * (w if hop else u), q[2] + (z - q[2]) * (w if hop else u), q[3] + (b + n * TAU - q[3]) * (w if hop else .35 * u + .65 * w))
        return s

    def leap(s, t0, t1, h=.30, x=None, z=None, n=0):
        """Off the ground at t0, down at t1."""
        p = s.P[-1]; s.up.append((t0, t1, h)); s.low += [(t0 - .10, .10), (t1 + .07, .12)]; b = round(p[3] / TAU) * TAU
        if t0 - p[0] > .06: s.hold(t0 - .02)
        q = s.P[-1]
        for u in (.33, .66, 1.): s._put(t0 + (t1 - t0) * u, q[1] + ((q[1] if x is None else x) - q[1]) * u, q[2] + ((q[2] if z is None else z) - q[2]) * u, q[3] + (b + n * TAU - q[3]) * u)
        return s

    def home(s, secs, last=.18, slow=.85):
        p = s.P[-1]; b = round(p[3] / TAU) * TAU; go = min(slow, max(secs - last - p[0], .3))
        if secs - last - go - p[0] > .08: s.hold(secs - last - go)
        s._put(secs - last, 0, 0, b); s.P.append([max(secs, s.P[-1][0] + .02), 0, 0, b]); return s

    def road(s):
        P = np.array(s.P); return PchipInterpolator(P[:, 0], P[:, 1:], axis=0), P[-1, 0]


class _Enough(Exception): pass


class Dance:
    N = 120

    def __init__(s, m, f, secs, way=None, near=.055, quick=.30, lean=1.):
        s.m, s.secs = m, secs; n = s.n = int(np.ceil(secs * s.N)); s.f0 = np.array([m.foot[0], m.foot[2]]) / m.k; s.lean = lean; s.up = way.up if way else []; s.low = way.low if way else []
        if way: r, end = way.road(); X = r(np.clip(np.arange(n + 1) / s.N, 0, end))
        else: X = np.zeros((n + 1, 3))
        s.X = X; kk = int(secs * 30); L = {'L': [], 'R': []}      # what the keys ask of the feet
        for i in range(kk + 1):
            m.probe = {}
            try: f(min(i / 30 / secs, 1.))
            except _Enough: pass
            for S in 'LR': L[S].append(m.probe.get(S, L[S][-1] if L[S] else (0, 0, 0, 0, .2)))
            m.probe = None
        tt = np.arange(n + 1) / s.N; s.want = {S: np.stack([np.interp(tt, np.arange(kk + 1) / 30, np.array(L[S], float)[:, j]) for j in range(5)], 1) for S in 'LR'}
        air = np.zeros(n + 1, bool)
        for a, b, h in s.up: air |= (tt > a) & (tt < b)
        both = (s.want['L'][:, 2] > .03) & (s.want['R'][:, 2] > .03); air |= both; s.air = air
        G = {}      # where each foot would stand if it went with the body
        for S, g in (('L', 1), ('R', -1)):
            w = s.want[S]; q = np.stack([g * (s.f0[0] + w[:, 0]), s.f0[1] + w[:, 1]], 1); c, d = np.cos(X[:, 2]), np.sin(X[:, 2]); G[S] = np.stack([X[:, 0] + c * q[:, 0] + d * q[:, 1], X[:, 1] - d * q[:, 0] + c * q[:, 1], X[:, 2] + g * w[:, 4]], 1)
        s.out = {S: np.zeros((n + 1, 5)) for S in 'LR'}; now = {S: G[S][0].copy() for S in 'LR'}; fly = {S: None for S in 'LR'}; last = None
        size = lambda a, b: np.hypot(*(a[:2] - b[:2])) + .16 * abs(a[2] - b[2])
        for i in range(n + 1):
            for S in 'LR':
                o = 'R' if S == 'L' else 'L'; lone = s.want[S][i, 2] > .03
                if air[i] or lone: now[S] = G[S][i].copy(); fly[S] = None; s.out[S][i] = [*now[S], 0, 0]; continue
                if fly[S]:
                    i0, i1, a, b = fly[S]; u = (i - i0) / (i1 - i0)
                    if u >= 1: now[S] = b.copy(); fly[S] = None; last = S
                    else:
                        w = _sm(.03, .97, u); d = size(a, b); now[S] = a + (b - a) * w; s.out[S][i] = [*now[S], min(.15, .035 + .16 * d) * np.sin(np.pi * u) ** .8, min(.62, .18 + .9 * d) * (1 - _sm(.05, .55, u)) * _sm(0, .12, u) - min(.16, .3 * d) * np.sin(np.pi * np.clip((u - .55) / .45, 0, 1))]; continue
                s.out[S][i] = [*now[S], 0, 0]
            if air[i]: last = None; continue
            j = min(i + int(.24 * s.N), n); rest = n - i; e = {S: size(G[S][j], now[S]) for S in 'LR'}; e_now = {S: size(G[S][i], now[S]) for S in 'LR'}; far = near if rest > .7 * s.N else .012
            for S in sorted('LR', key=lambda q: -(e[q] + e_now[q] * .5 - (.10 if q == last else 0))):
                o = 'R' if S == 'L' else 'L'
                if fly[S] or s.want[S][i, 2] > .03 or max(e[S], e_now[S] * .8) < far: continue
                if fly[o] and not ((i - fly[o][0]) / (fly[o][1] - fly[o][0]) > .72 and max(e[S], e_now[S]) > .26): continue
                d = max(e[S], e_now[S]); T = int(np.clip(quick - .16 * (d - .25), .17, .34) * s.N); i1 = min(i + T, n)
                if i1 - i < 6: break
                k = min(i1 + int(.10 * s.N), n); nxt = np.flatnonzero(air[i:i1 + 1]); to = G[S][k].copy()
                if len(nxt): break      # he is about to leap: the feet wait for it
                if size(to, now[S]) < .012: continue
                fly[S] = (i, i1, now[S].copy(), to); break
        for S in 'LR':      # whatever is left at the end is taken back over the last steps
            d = G[S][n] - s.out[S][n, :3]; s.off = max(getattr(s, 'off', 0.), float(np.hypot(*d[:2]))); w = _sm(n - .30 * s.N, n, np.arange(n + 1))[:, None]; s.out[S][:, :3] += d * w
        v = np.gradient(X[:, :2], 1 / s.N, axis=0); a = np.gradient(v, 1 / s.N, axis=0); w_ = np.hanning(int(.16 * s.N) | 1); w_ /= w_.sum(); a = np.stack([np.convolve(a[:, i], w_, 'same') for i in range(2)], 1); c, d = np.cos(X[:, 2]), np.sin(X[:, 2]); s.push = np.stack([c * a[:, 0] - d * a[:, 1], d * a[:, 0] + c * a[:, 1]], 1); s.speed = np.convolve(np.hypot(*v.T), w_, 'same')

    def at(s, t):
        x = np.clip(t, 0, 1) * s.secs * s.N; i = min(int(x), s.n - 1); u = min(x - i, 1.); mix = lambda A_: A_[i] * (1 - u) + A_[i + 1] * u; X = mix(s.X); o = {}; ts = t * s.secs; y = sum(h * 4 * q * (1 - q) for a, b, h in s.up for q in (np.clip((ts - a) / (b - a), 0, 1),)); tuck = sum(.10 * (1 - np.abs(2 * q - 1) ** 5) for a, b, h in s.up for q in (np.clip((ts - a) / (b - a), 0, 1),))
        for S, g in (('L', 1), ('R', -1)):
            p = mix(s.out[S]); w = mix(s.want[S]); d = p[:2] - X[:2]; c, e = np.cos(X[2]), np.sin(X[2]); q = np.array([c * d[0] - e * d[1], e * d[0] + c * d[1]]); o[S] = (g * q[0] - s.f0[0], q[1] - s.f0[1], w[2] + p[3] + tuck * (1.25 if S == 'R' else .8), w[3] + p[4] + tuck * 5., g * (p[2] - X[2]))
        a = mix(s.push); low = .022 * min(mix(s.speed), 1.6) + sum(d * np.exp(-((ts - q) / .09) ** 2) for q, d in s.low); return X, y, o, (float(np.clip(.030 * a[1], -.16, .20)) * s.lean, float(np.clip(-.022 * a[0], -.12, .12)) * s.lean, -low)


def danced(m, f, secs, way=None, **o):
    """f with feet that step and, if there is a way, a body that goes it."""
    if 'leg' not in m.__dict__:      # the feet and the trunk of this mover from now on ask the dance first
        leg, trunk = m.leg, m.trunk; m.probe = m.step = None

        def leg_(p, side, dx=0., z=0., y=0., pitch=0., yaw=.16, knee=None, toe=None):
            S = side[-1]
            if m.probe is not None:
                m.probe[S] = (dx, z, y, pitch, yaw)
                if len(m.probe) == 2: raise _Enough
                return p
            if m.step: dx, z, y, pitch, yaw = m.step[2][S]
            return leg(p, side, dx, z, y, pitch, yaw, knee, toe)

        def trunk_(p, x=0., y=0., z=0., hip=(0, 0, 0), *a, **q):
            if m.step and m.probe is None: b = m.step[3]; x, z, hip = x + b[0], z + b[1], (hip[0], hip[1] + b[2], hip[2])
            return trunk(p, x, y, z, hip, *a, **q)
        m.leg, m.trunk = leg_, trunk_
    D = Dance(m, f, secs, way, **o)

    def g(t):
        m.step = D.at(t)
        try: p = f(t)
        finally: X, y = m.step[:2]; m.step = None
        if way: p.turn('root', 0, X[2], 0); p.move('root', X[0] * m.k, y * m.k, X[1] * m.k)
        return p
    if D.off > .10: print('BƯỚC: chân cuối động tác còn lệch %.2f' % D.off)
    return g
