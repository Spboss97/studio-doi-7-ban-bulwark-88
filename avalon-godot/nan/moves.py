"""Moves of people: standing, walking, running, speaking, working and fighting. Hands and feet reach for places, the rest follows."""
from human import *
from scipy.interpolate import PchipInterpolator

PI, TAU = np.pi, 2 * np.pi
_kc = {}


def kf(t, times, vals):
    """A smooth road through poses: vals[i] at times[i]."""
    key = (tuple(times), np.asarray(vals, float).tobytes())
    if key not in _kc: _kc[key] = PchipInterpolator(times, np.asarray(vals, float), axis=0)
    return _kc[key](np.clip(t, times[0], times[-1]))


def wave(t, n=1, ph=0.): return np.sin(TAU * (t * n + ph))
def pulse(t, a, b, c, d): return smooth(a, b, t) * (1 - smooth(c, d, t))


def aim_(a, b):
    """The shortest turn that brings a onto b."""
    x = np.cross(a, b); w = np.arctan2(np.linalg.norm(x), a @ b); return rot(unit(x), w) if w > 1e-5 else np.eye(3)


class Mover:
    def __init__(s, H, stoop=0., style=None): s.H = H; s.sk = H.sk; s.k = H.k; s.J = H.J; s.stoop = stoop; s.o = style or {}; s.foot = H.J['foot']

    def pose(s): p = Pose(s.sk); return p

    def trunk(s, p, x=0., y=0., z=0., hip=(0, 0, 0), hx=0., hy=0., hz=0., head=(0, 0, 0)):
        """x bends forward, y turns, z leans; the stoop is spread over the back and the head looks up again."""
        st = s.stoop; p.move('hips', *(A(*hip) * s.k)); p.turn('hips', hx, hy, hz); p.turn('spine', x * .45 + st * .45, y * .45, z * .5); p.turn('chest', x * .55 + st * .55, y * .55, z * .5); p.turn('neck', -st * .30 + head[0] * .4 + st * .35, head[1] * .4, head[2] * .4); p.turn('head', -st * .85 + head[0] * .6 - x * .5, head[1] * .6, head[2] * .6); return p

    def leg(s, p, side, dx=0., z=0., y=0., pitch=0., yaw=.16, knee=None, toe=None):
        """Foot placed at (dx outward, y up, z ahead) from where it rests. pitch>0 lifts the heel, the ball stays down."""
        g = 1 if side[-1] == 'L' else -1; m = A(g, 1, 1); f = s.foot * m + A(g * dx, y, z) * s.k; R = eul(0, g * yaw, 0) @ eul(pitch, 0, 0); b = (s.J['toe'] - s.foot) * m; Ry = eul(0, g * yaw, 0)
        if pitch > 0: f = f + Ry @ b - R @ b
        p.limb('thigh' + side, 'shin' + side, 'foot' + side, f, knee if knee is not None else (g * (.10 + yaw * .6), 0, 1), (0, 0, 1), R)
        if pitch > 0: p.turn('toe' + side, -pitch * .9 if toe is None else toe)
        return p

    def curl(s, p, side, a, b=None, thumb=None):
        g = 1 if side[-1] == 'L' else -1; b = a * 1.1 if b is None else b; ax = A(0, .25 * 0, 1); p.R['fing' + side] = rot((0, .12 * g, 1), -g * a); p.R['fing2' + side] = rot((0, .12 * g, 1), -g * b); p.R['thumb' + side] = eul(0, 0, -g * (a * .35 if thumb is None else thumb)) @ eul(0, -g * (a * .30 if thumb is None else thumb), 0); return p

    ease = True       # arms as a human has them; False: as everybody was made before 24/12
    roll = .5         # how much of the turn of a hand the forearm takes over, so that the wrist is not wrung like a wet cloth

    def reach(s, p, side, w):
        """A forearm folds up to 148 degrees and no further: a hand asked for nearer to its shoulder stays that far off."""
        if not s.ease: return w
        o = p.glob('arm' + side)[1]; la, lb = (np.linalg.norm(s.sk.off(n + side)) for n in ('fore', 'hand')); d = A(*w) - o; L = np.linalg.norm(d); m = np.sqrt(la * la + lb * lb - 2 * la * lb * np.cos(.56)); return w if L >= m else o + (d / L if L > 1e-3 else A(0, 0, 1.)) * m

    def shoulder(s, p, side, goal):
        """The collarbone goes along: up with a hand that is raised, forward with one that reaches far."""
        c = 'clavi' + side
        if not s.ease or not s.sk.has(c): return
        g = 1 if side[-1] == 'L' else -1; Rp, q = p.up(c); o = q + Rp @ s.sk.off(c); a = o + Rp @ s.sk.off('arm' + side); d = Rp.T @ (goal - a); full = sum(np.linalg.norm(s.sk.off(n + side)) for n in ('fore', 'hand')); L = np.linalg.norm(d); d = d / max(L, 1e-6); far = smooth(.55, 1.05, L / full); hi = .42 * smooth(-.15, 1.05, d[1]) * (.45 + .55 * far); fw = (.34 * smooth(.15, 1., d[2]) + .22 * smooth(.1, 1., -g * d[0])) * far - .20 * smooth(.25, 1., -d[2]) * far
        p.R[c] = eul(0, -g * fw, 0) @ eul(0, 0, g * hi)

    def trunk_in(s, p, X):
        """How deep points lie inside the trunk, the thickest bone counts."""
        X = np.asarray(X); out = np.zeros(X.shape[:-1])
        for b in ('hips', 'spine', 'chest', 'neck', 'head'):
            if not s.sk.has(b): continue
            a, e, r1, r2 = s.sk.cap[b]; R, o = p.glob(b); L = (X - o) @ R + s.sk.at(b); d = e - a; t = np.clip((L - a) @ d / max(d @ d, 1e-9), 0, 1); out = np.maximum(out, r1 + (r2 - r1) * t - np.linalg.norm(L - a - d * t[..., None], axis=-1))
        return out

    def easy(s, p, side, w, el, u=None, zt=None, Q=None, note=True):
        """Where the elbow goes. It hangs down and back from a low hand, out and forward from a high one; from there it swings only as far as wrist, forearm and ribs need it.
        u: a shaft held across the palm (zt: the side of the thumb at rest). Q: a hand whose turn is given."""
        sk = s.sk; kind = side + ('' if u is None else '|'); key = (side, kind, sk.calls.get(kind, 0)); road = sk.elbows.get(key, {}).get(sk.frame)
        if note: sk.calls[kind] = key[2] + 1
        if road is not None: return p.up('clavi' + side)[0] @ road
        g = 1 if side[-1] == 'L' else -1; a = p.glob('arm' + side)[1]; la, lb = (np.linalg.norm(s.sk.off(n + side)) for n in ('fore', 'hand')); d = A(*w) - a; L = np.clip(np.linalg.norm(d), abs(la - lb) + 1e-3, (la + lb) * .999); d = unit(d); e = unit(A(*el)); h = e - d * (e @ d); h = unit(h) if np.linalg.norm(h) > .05 else unit(np.cross(d, (1, .1, .2))); c = (la * la + L * L - lb * lb) / (2 * L); r = np.sqrt(max(la * la - c * c, 0)); bent = min(1., r / (.35 * la)); d2 = unit(s.sk.off('hand' + side)); Rc = p.up('clavi' + side)[0] if s.sk.has('clavi' + side) else p.up('arm' + side)[0]
        qs = np.linspace(-PI, PI, 73)[:-1]; x = np.cross(d, h); K = h * np.cos(qs)[:, None] + x * np.sin(qs)[:, None]; m = d * c + K * r; f = d * L - m; f = f / np.linalg.norm(f, axis=1)[:, None]
        dc = Rc.T @ d; up = smooth(0., .8, dc[1]); nat = Rc @ A(g * (.40 + .50 * up), -1 + .5 * up, -.45 + .80 * up); nat = nat - d * (nat @ d); ln = np.linalg.norm(nat); dev = np.arccos(np.clip(K @ nat / max(ln, 1e-6), -1, 1)) if ln > .15 else 0 * qs
        J = .02 * qs * qs + (.08 * dev ** 2 + .8 * np.maximum(dev - .85, 0) ** 2) * bent * min(1., ln / .4)
        if u is not None or Q is not None:
            ax = np.cross(d, K); bk = np.cross(ax, f); bk = bk / np.maximum(np.linalg.norm(bk, axis=1), 1e-9)[:, None]; rb = A(0, 0, -1.); rb = unit(rb - d2 * (rb @ d2)); rc = np.cross(d2, rb); zt = A(0, 0, 1.) if zt is None else zt; zf = f * (zt @ d2) + bk * (zt @ rb) + np.cross(f, bk) * (zt @ rc)
            if Q is None: bend = np.arcsin(np.clip(np.abs(f @ u), 0, 1)); T = np.tile(u, (len(qs), 1))
            else: bend = np.arccos(np.clip(f @ (Q @ d2), -1, 1)); T = np.tile(Q @ zt, (len(qs), 1))
            T = T - f * (T * f).sum(1)[:, None]; wide = np.linalg.norm(T, axis=1); T = T / np.maximum(wide, 1e-6)[:, None]; tw = np.arctan2((np.cross(zf, T) * f).sum(1), (zf * T).sum(1)); c_ = .05 * tw ** 2 + 1.3 * np.maximum(np.abs(tw) - 1.10, 0) ** 2; J = J + 3. * np.maximum(bend - .42, 0) ** 2 + c_ / (1 + c_ / 2.2) * smooth(.1, .5, wide)
        E = a + m; W_ = a + d * L; k = s.k; deep = [s.trunk_in(p, E + (W_ - E) * t) for t in (0., .3, .6)]; J = J + sum(np.maximum(q * (.92 if i else .8), 0) ** 2 for i, q in enumerate(deep)) * 260 / (k * k)
        if note and sk.frame is not None: sk.bends.setdefault(key, {})[sk.frame] = (J, K @ Rc, (A(*w) - a) @ Rc / k, None if u is None else u @ Rc)
        i = int(J.argmin()); y0, y1, y2 = J[i - 1], J[i], J[(i + 1) % len(qs)]; q = qs[i] + (qs[1] - qs[0]) * np.clip(.5 * (y0 - y2) / max(y0 - 2 * y1 + y2, 1e-9), -.5, .5); return h * np.cos(q) + x * np.sin(q)

    def yields(s, p, side, GH, G, shaft=None):
        """How far the hand turns round its forearm: what Clips.bake chose for this moment of the move (unwring, below), else what the pose itself asks, up to 100 degrees.
        A blow goes where it is aimed: where no wrist follows, the fist lies askew on the shaft and the shaft leans to it a little (20 degrees at most).
        Gives the turn of the hand, that of the shaft, and what the forearm shares."""
        sk = s.sk; d = unit(sk.off('hand' + side)); R = G.T @ GH; w = 2 * np.arctan2(A(R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]) @ d, 1 + np.trace(R)); w = (w + PI) % TAU - PI; ax = unit(G @ d); wide = 1. if shaft is None else float(smooth(.1, .8, np.linalg.norm(shaft - ax * (shaft @ ax)))); kind = side + ('' if shaft is None else '|'); key = (side, kind, sk.calls.get(kind, 1) - 1); T = sk.turns.get(key)
        if sk.frame is not None: sk.asked.setdefault(key, {})[sk.frame] = (w, wide, shaft is not None)
        n = T[sk.frame] if T is not None and sk.frame in T else np.clip(w, -1.75, 1.75); x = (n - w + PI) % TAU - PI
        return rot(ax, x), rot(ax, .35 * np.sin(2 * x) * wide) if shaft is not None else I3, n

    def share(s, p, side, w):
        """The forearm turns with the hand: what a hand is turned round it is spread over the whole forearm."""
        if s.roll: q = rot(unit(s.sk.off('hand' + side)), w * s.roll); p.R['fore' + side] = p.R['fore' + side] @ q; p.R['hand' + side] = q.T @ p.R['hand' + side]

    def hand(s, p, side, goal, elbow=None, turn=None, curl=.25, palm=None, along=None):
        """A free hand at goal (wrist). palm: where the palm looks, along: where the fingers point."""
        p.hold.pop(side, None); g = 1 if side[-1] == 'L' else -1; el = elbow if elbow is not None else (g * .55, -.35, -1.); w = A(*goal) * s.k; d2 = s.H.d2 * A(g, 1, 1); b = A(g * .766, .643, 0); Q = aim(d2, -b, A(*along), A(*(palm if palm is not None else (-g, 0, 0)))) if along is not None else None; s.shoulder(p, side, w); w = s.reach(p, side, w)
        if s.ease: el = s.easy(p, side, w, el, Q=Q)
        p.limb('arm' + side, 'fore' + side, 'hand' + side, w, el, (0, 0, -1))
        if along is not None: p.face('hand' + side, Q)
        elif turn is not None: p.turn('hand' + side, *turn)
        if s.ease and (along is not None or turn is not None):      # a free wrist gives way too: it never bends more than 32 degrees from the forearm
            Q = p.R['hand' + side]; v = Q @ d2; b_ = np.arccos(np.clip(unit(v) @ unit(d2), -1, 1)); x_ = np.cross(v, d2)
            if b_ > 1e-3 and np.linalg.norm(x_) > 1e-6: p.R['hand' + side] = rot(unit(x_), b_ - .56 * np.tanh(b_ / .56)) @ Q
            G = p.glob('fore' + side)[0]; B, _b, w_ = s.yields(p, side, G @ p.R['hand' + side], G); p.R['hand' + side] = G.T @ B @ G @ p.R['hand' + side]; s.share(p, side, w_)
        return s.curl(p, side, curl)

    def long(s, side):
        """From where to where the thing in a fist runs along its shaft (None: nothing long)."""
        c = s.__dict__.setdefault('_long', {})
        if side not in c:
            i = s.sk.i('item' + side); z = [(q.v[q.w[:, i] > .9] - s.sk.at('item' + side))[:, 2] for q in s.H.M.parts if q.w is not None and q.w.shape[1] > i and (q.w[:, i] > .9).any()] if hasattr(s.H, 'M') else []; z = np.concatenate(z) if z else np.zeros(1); c[side] = (z.min(), z.max()) if np.ptp(z) > .30 * s.k else None
        return c[side]

    def clear(s, p, side, goal, u):
        """What a fist holds goes past the body, not through it: hand and shaft give way by as much as the shaft would sink into trunk or thighs (9 cm at most)."""
        e = s.long(side)
        if not s.ease or e is None: return goal, u
        z = np.linspace(e[0], e[1], 13); z = z[np.abs(z) > .05 * s.k]; went = 0.; g0 = goal
        for _ in range(3):
            X = goal + u * z[:, None]; best = (0., None, 0.)
            for b in ('hips', 'spine', 'chest', 'thighL', 'thighR', 'head'):
                if not s.sk.has(b): continue
                a, c, r1, r2 = s.sk.cap[b]; R, o = p.glob(b); L = (X - o) @ R + s.sk.at(b); d = c - a; t = np.clip((L - a) @ d / max(d @ d, 1e-9), 0, 1); q = L - a - d * t[:, None]; n = np.linalg.norm(q, axis=1); dp = r1 + (r2 - r1) * t + .012 * s.k - n; i = int(dp.argmax())
                if dp[i] > best[0]: best = (dp[i], R @ (q[i] / max(n[i], 1e-6)), z[i])
            if best[1] is None: break
            v = best[1] * best[0]; w = v * .55; m = np.linalg.norm(goal + w - g0); goal = g0 + (goal + w - g0) * (1 if m < 1e-9 else .09 * s.k * np.tanh(m / (.09 * s.k)) / m); u = unit((u * best[2] + v * .5) * np.sign(best[2]))
        return goal, u

    def onto(s, p, side, goal, u):
        """A helping hand that means to be on the shaft of the other hand is on it, wherever that shaft really is."""
        for S, (g0, u0, u1, q) in getattr(p, 'held', {}).items():
            if S == side: continue
            r = goal - g0; t = r @ u0; w = smooth(.80, .97, abs(u @ u0)) * (1 - smooth(.07, .16, np.linalg.norm(r - u0 * t) / s.k))
            if w > 0:      # too far for this arm: the hand slides along the shaft to where it can hold it
                sh = p.glob('arm' + side)[1]; far = .93 * sum(np.linalg.norm(s.sk.off(n + side)) for n in ('fore', 'hand')) + .06 * s.k; r1 = (sh - q) @ u1; h2 = far ** 2 - np.sum((sh - q - u1 * r1) ** 2); half = np.sqrt(max(h2, 0.)); x = np.clip(t, r1 - half, r1 + half); t = x if x * t > 0 and abs(x) > .11 * s.k else t
            if w > 0: goal = goal * (1 - w) + (q + u1 * t) * w; B = aim_(u0, u1); u = unit(u * (1 - w) + B @ (u0 * np.sign(u @ u0)) * w)
        return goal, u

    def grip(s, p, side, goal, shaft, front=(0, 0, 1), elbow=None, curl=1.25, own=True, flip=False):
        """A fist round a shaft at goal. own: the thing lies in this hand (else this hand only helps)."""
        g = 1 if side[-1] == 'L' else -1; m = A(g, 1, 1); el = elbow if elbow is not None else (g * .6, -.45, -1.); goal = A(*goal) * s.k; u = unit(A(*shaft)); front = A(*front)
        g0, u0 = goal, u
        if s.ease: goal, u = s.clear(p, side, goal, u) if own else s.onto(p, side, goal, u)
        d2 = s.H.d2 * m; off = s.sk.off('item' + side); w = goal.copy(); bb = unit(A(.766, .643, 0)); zt = np.cross(bb, s.H.d2); zt = unit(zt if zt[2] > 0 else -zt) * m; zt = zt * (-1 if flip else 1); s.shoulder(p, side, w)
        for turn_ in range(4):
            w = s.reach(p, side, w)
            if s.ease and turn_ < 2: el = s.easy(p, side, w, el, u, zt, note=turn_ == 1)
            p.limb('arm' + side, 'fore' + side, 'hand' + side, w, el, (0, 0, -1)); G, _q = p.glob('fore' + side); fd = G @ d2; n = fd - u * (fd @ u); n = unit(n) if np.linalg.norm(n) > .15 else unit(A(g * -.2, 0, 1) - u * u[2]); mix = unit(n + 0 * fd); GH = aim(zt, d2, u, mix)
            if s.ease:      # a real fist holds a shaft aslant: it gives way to the forearm by up to 28 degrees, so the wrist does not break
                b_ = np.arccos(np.clip(unit(fd) @ mix, -1, 1)); x_ = np.cross(mix, fd)
                if b_ > 1e-3 and np.linalg.norm(x_) > 1e-6: GH = rot(unit(x_), .49 * np.tanh(b_ / .49)) @ GH
                B, Bu, w_ = s.yields(p, side, GH, G, u); GH = B @ GH
            w = goal - GH @ off
        p.face('hand' + side, GH)
        if s.ease:
            s.share(p, side, w_); u, front = Bu @ u, Bu @ front
            if own: s.sk.astray = max(getattr(s.sk, 'astray', 0.), np.degrees(np.arccos(np.clip(u @ u0, -1, 1))))
            if own: p.held = getattr(p, 'held', {}); p.held[side] = (g0, u0, u, p.glob('item' + side)[1])
        if own: p.face('item' + side, aim((0, 0, 1), (0, -1, 0), u, front))
        elif getattr(p, 'held', None): q = min((np.linalg.norm(np.cross(p.glob('item' + side)[1] - h[3], h[2])) for h in p.held.values())) / s.k; s.sk.short = max(getattr(s.sk, 'short', (0., 0)), (q, s.sk.frame or 0))
        q = GH.T @ u; q = q * (1 if q @ zt > 0 else -1); p.hold[side] = float((q @ d2) / max(q @ zt, .5))      # all three joints of every finger close on it (nguoi159.py)
        return s.curl(p, side, curl)

    def skirts(s, p, extra=0.):
        """The small bones round the hips follow the legs, so cloth never cuts into a thigh."""
        if not s.sk.has('sk0a'): return p
        G0 = p.glob('hips')[0]; D = {}
        for S in 'LR':
            a = p.glob('thigh' + S)[0] @ A(0, -1, 0); b = p.glob('shin' + S)[0] @ A(0, -1, 0); D[S] = (G0.T @ a, G0.T @ b)
        dn = A(0, -1, 0)
        for i in range(6):
            q = (i + .5) / 6 * TAU; d = A(np.sin(q), 0, np.cos(q)); own, oth = ('L', 'R') if d[0] > 0 else ('R', 'L'); share = .78 if abs(d[2]) > .5 else .15; ax = np.cross(dn, d)
            def led(k):      # the cloth goes where its own leg goes, and with the other one as far as that pushes the same sheet out
                o, x = D[own][k], D[oth][k]; g = o + (x - o) * share * smooth(0, .12, (x - o) @ d); away = smooth(.02, -.10, g @ d); return unit(dn + (g - dn) * (1 - .5 * away))
            up_ = led(0); lo_ = led(1); lo_ = unit(lo_ - d * min(lo_ @ d, 0.) * .8); Ra = rot(ax, extra) @ aim_(dn, up_); Rb = Ra.T @ rot(ax, extra) @ aim_(dn, lo_); v = np.array([Rb[2, 1] - Rb[1, 2], Rb[0, 2] - Rb[2, 0], Rb[1, 0] - Rb[0, 1]]); a = np.arccos(np.clip((np.trace(Rb) - 1) / 2, -1, 1))
            p.R['sk%da' % i] = Ra; p.R['sk%db' % i] = rot(unit(v), min(a, 1.1)) if a > 1e-4 else np.eye(3)
        return p

    # ---- going
    def go(s, t, stride=.62, lift=.10, duty=.62, bob=.022, lean=.05, sway=.022, width=0., arms=None, twist=.12, run=0., heel=.55, look=(0, 0, 0), yaw=.10):
        """One full cycle (two steps). t 0: the left heel strikes."""
        p = s.pose(); ph2 = np.cos(TAU * 2 * (t - .06 if not run else t - .16)); h = -bob * ph2 * (1 if not run else -1) - .012 - .02 * run; sw = sway * np.cos(TAU * (t - .28)); s.trunk(p, lean * .7, -twist * np.cos(TAU * t) * 1.0, -.03 * np.cos(TAU * (t - .28)), (sw, h, lean * .10), lean * .3, twist * .8 * np.cos(TAU * t), .045 * np.cos(TAU * (t - .28)) * (1 - .3 * run), (look[0] - lean * .3, look[1] + 0 * t, look[2]))
        for S, o in (('L', 0.), ('R', .5)):
            q = (t + o) % 1.; half = stride / 2
            if q < duty: a = q / duty; z = half - stride * a; y = 0.; pit = -.30 * (1 - smooth(0, .16, a)) * (1 - .6 * run) + heel * smooth(.55, 1., a) ** 1.4
            else: a = (q - duty) / (1 - duty); z = -half + stride * (a - np.sin(TAU * a) / TAU * .55); y = lift * np.sin(PI * a ** (.75 if not run else .62)); pit = heel * (1 - smooth(0, .55, a)) * 1.15 - .30 * smooth(.55, 1., a) * (1 - .6 * run)
            s.leg(p, S, width, z, y, pit, yaw)
        (arms or s.swing)(p, t, run); return s.skirts(p)

    def swing(s, p, t, run=0., amt=1., sides='LR'):
        for S, g, o in (('L', 1, 1.), ('R', -1, -1.)):
            if S in sides:
                a = -np.cos(TAU * t) * o * amt; R, q = p.glob('clavi' + S); sh = p.up('arm' + S); base = p.glob('arm' + S)[1] / s.k
                if run: s.hand(p, S, base + A(g * (.06 - .06 * max(a, 0)), -.30 + .08 * a, .10 + .27 * a), (g * .5, -.2, -1), curl=.9)
                else: s.hand(p, S, base + A(g * (.10 - .02 * a), -.475 + .02 * abs(a), .06 + .21 * a), (g * .5, -.1, -1), curl=.35)
        return p


def common(m, C, arms, talk, walk=dict(), run=None, idle=None, secs=4.2, wspeed=1.25, breath=1.):
    """The moves everyone has: idle, talk, walk, sometimes run. arms(p, t, mode) places the hands."""
    k = m.k; st = m.o

    def idle_(t):
        p = m.pose(); b = wave(t, 1) * breath; w = wave(t, 1, .13) * .5 + .5 * wave(t, 2, .4) * .3; m.trunk(p, .018 * b + st.get('bend', 0), st.get('turn', 0) + .02 * w, -.012 * w, (.012 * w + st.get('shift', .012), -.010 - .003 * b, st.get('hipz', 0)), 0, st.get('hipy', 0), .018 * w + st.get('hipr', .02), (st.get('nod', 0) - .02 * b, .07 * wave(t, 1, .3) + st.get('looky', 0), .02 * w + st.get('tilt', 0))); a = st.get('feet', ((.012, .02), (.012, -.03))); m.leg(p, 'L', a[0][0], a[0][1], yaw=.22); m.leg(p, 'R', a[1][0], a[1][1], yaw=.30); arms(p, t, 'idle'); return m.skirts(p)
    C.bake('idle', idle or idle_, secs)

    def talk_(t):
        p = m.pose(); b = wave(t, 2); e = wave(t, 3, .2) * .5 + wave(t, 5) * .3; m.trunk(p, .02 * b + st.get('bend', 0) + .02, .05 * wave(t, 1), -.02 * wave(t, 1, .1), (.012 * wave(t, 1), -.010, 0), 0, 0, .02 * wave(t, 1, .1), (.05 * e + st.get('nod', 0) * .3, .10 * wave(t, 1, .2), .05 * wave(t, 2, .1))); a = st.get('feet', ((.012, .02), (.012, -.03))); m.leg(p, 'L', a[0][0], a[0][1], yaw=.22); m.leg(p, 'R', a[1][0], a[1][1], yaw=.30); (talk or arms)(p, t, 'talk'); j = max(0, np.sin(TAU * t * 9)) * (.55 + .45 * np.sin(TAU * t * 4 + 1)); p.turn('jaw', .16 * j); return m.skirts(p)
    C.bake('talk', talk_, 4.0); w = dict(stride=.60, lift=.085, lean=.05); w.update(walk); C.bake('walk', lambda t: m.go(t, arms=lambda p, t, r: arms(p, t, 'walk'), **w), w['stride'] / w.get('duty', .62) * k / wspeed); m.sk.meta['speed'] = dict(walk=wspeed)
    if run: r = dict(stride=.86, lift=.26, duty=.36, bob=.040, lean=.24, sway=.012, twist=.20, run=1., heel=.95); r.update(run); v = r.pop('speed', 4.6); C.bake('run', lambda t: m.go(t, arms=lambda p, t, q: arms(p, t, 'run'), **r), r['stride'] / r['duty'] * k / v); m.sk.meta['speed']['run'] = v


def act(m, C, name, secs, times, rows, hands, marks=None, loop=False, jaw=None):
    """A keyed move. rows per time: (trunk bend, turn, lean, hip x, y, z, hip bend, hip turn, head bend, head turn, Lx, Lz, Ly, Lpitch, Rx, Rz, Ry, Rpitch)."""
    def fn(t):
        v = kf(t, times, rows); p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], 0, (v[8], v[9], 0)); m.leg(p, 'L', v[10], v[11], v[12], v[13], .2); m.leg(p, 'R', v[14], v[15], v[16], v[17], .3); hands(p, t)
        if jaw: p.turn('jaw', kf(t, *jaw))
        return m.skirts(p)
    C.bake(name, fn, secs, loop, marks=marks)


def fall(m, C, hands=None, secs=1.5, back=False):
    """Knees give way, then the body lies down."""
    k = m.k

    def fn(t):
        a = smooth(0, .42, t); b = smooth(.34, .86, t) ** 1.3; p = m.pose(); g = -1 if back else 1; hy = m.J['hips'][1] / k; bo = .02 * np.sin(PI * np.clip((t - .86) / .14, 0, 1)); drop = (.40 * a) * (1 - b) + (hy - .135) * b - bo; p.move('hips', 0, -drop * k, (.05 * a + g * .28 * b) * k); p.turn('hips', g * (.20 * a * (1 - b) + 1.50 * b), .10 * b, .12 * b); p.turn('spine', .25 * a * (1 - b) + .04 * b); p.turn('chest', .25 * a * (1 - b) + .03 * b); p.turn('neck', .2 * a * (1 - b)); p.turn('head', .3 * a - .15 * b, .7 * b)
        for S, q in (('L', 1), ('R', -1)): kn = 1.55 * a * (1 - b) + (.18 if q > 0 else .42) * b; p.turn('thigh' + S, -.72 * a * (1 - b) + (.02 if q > 0 else -.16) * b * g, 0, q * (.05 + .10 * b)); p.turn('shin' + S, kn * 1.0, 0, 0); p.turn('foot' + S, .45 * a * (1 - b) + .55 * b * (1 if not back else .6)); p.turn('arm' + S, (-.35 * a) * (1 - b) - .9 * b * (1 if not back else -.1), 0, -q * (.35 * a * (1 - b)) + q * (.5 if q > 0 else .12) * b); p.turn('fore' + S, -.5 * a * (1 - b) - .5 * b * (1 if q > 0 else .3)); m.curl(p, S, .5)
        if hands: hands(p, t)
        return p
    C.bake('die', fn, secs, False)


def flinch(m, C, arms, secs=.45):
    def fn(t): e = np.sin(PI * min(t * 1.6, 1)) if t < .625 else 0.; e = pulse(t, 0, .16, .3, 1.); p = m.pose(); m.trunk(p, -.20 * e, .35 * e, .08 * e, (0, -.03 * e, -.07 * e), -.05 * e, .1 * e, 0, (.28 * e, -.25 * e, .1 * e)); m.leg(p, 'L', .012, .02 + .02 * e); m.leg(p, 'R', .02, -.03 - .10 * e, .0, .25 * e); arms(p, t, 'idle'); return m.skirts(p)
    C.bake('hit', fn, secs, False)
