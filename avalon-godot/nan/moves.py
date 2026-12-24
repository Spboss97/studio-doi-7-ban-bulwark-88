"""Moves of people: standing, walking, running, speaking, working and fighting. Hands and feet reach for places, the rest follows."""
import json
from human import *
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator, CubicSpline

PI, TAU = np.pi, 2 * np.pi
_kc = {}


def kf(t, times, vals):
    """A smooth road through poses: vals[i] at times[i]."""
    key = (tuple(times), np.asarray(vals, float).tobytes())
    if key not in _kc: _kc[key] = PchipInterpolator(times, np.asarray(vals, float), axis=0)
    return _kc[key](np.clip(t, times[0], times[-1]))


TUNE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chinh.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chinh.json')) else {}


def tuned(name, goals, dirs):
    """The keys of a blow with small changes found by trying thousands of them against the measures of fist, shaft and body (metres; and how much a direction leans): with these a real forearm can follow."""
    d = TUNE.get(name)
    if not d: return goals, dirs
    return [tuple(A(*q) + A(*e)) for q, e in zip(goals, d['q'])], [tuple(unit(A(*u)) + A(*e)) for u, e in zip(dirs, d['u'])]


def flow(t, times, vals, w=.5):
    """As kf, but it does not come to rest at every key: it swings a little past it, as an arm with weight does."""
    key = (tuple(times), np.asarray(vals, float).tobytes(), 'flow')
    if key not in _kc: _kc[key] = CubicSpline(times, np.asarray(vals, float), axis=0, bc_type='clamped')
    return kf(t, times, vals) * (1 - w) + _kc[key](np.clip(t, times[0], times[-1])) * w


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
        elif pitch < 0: q = A(0, -s.foot[1], -.068 * s.k); f = f + Ry @ q - R @ q      # toes up: he stands on the heel, the heel does not sink
        p.limb('thigh' + side, 'shin' + side, 'foot' + side, f, knee if knee is not None else (g * (.10 + yaw * .6), 0, 1), (0, 0, 1), R)
        if pitch > 0 and toe is None: p.face('toe' + side, Ry)      # the toes stay flat on the ground
        elif pitch > 0: p.turn('toe' + side, toe)
        return p

    def curl(s, p, side, a, b=None, thumb=None):
        g = 1 if side[-1] == 'L' else -1; b = a * 1.1 if b is None else b; ax = A(0, .25 * 0, 1); p.R['fing' + side] = rot((0, .12 * g, 1), -g * a); p.R['fing2' + side] = rot((0, .12 * g, 1), -g * b); p.R['thumb' + side] = eul(0, 0, -g * (a * .35 if thumb is None else thumb)) @ eul(0, -g * (a * .30 if thumb is None else thumb), 0); return p

    soft = False      # True (Cai): hips lead, the chest follows, then the arms; nothing stops dead (24/12)
    secs = 1.; drag = (0., 0.)      # how long the move is; how far the chest has just turned and bent: free arms come after it

    def way(s, t, times, vals, late=0.):
        """A road through poses. late: so many seconds behind the others (less than nought: before them); at both ends of the move all are together."""
        if not s.soft: return kf(t, times, vals)
        return flow(np.clip(t - late / s.secs * float(smooth(0, .16, t) * (1 - smooth(.80, 1., t))), 0, 1), times, vals)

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
        q = GH.T @ u; z_ = float(q @ zt); p.hold[side] = float((q @ d2) * z_ / max(z_ * z_, .25))      # all three joints of every finger close on it (nguoi159.py). A shaft lying along the palm has no slant to one side: there the number goes through nought, it does not leap from one end to the other
        return s.curl(p, side, curl)

    def skirts(s, p, extra=0., sat=0., floor=False, long=0.):
        """The small bones round the hips follow the legs, so cloth never cuts into a thigh. sat: how far he sits: the front lies on the thighs, the back under them, or spread on the floor. long: a skirt past the knees: 1 it hangs down from them, 2 (kneeling) it lies on the ground before and behind."""
        if not s.sk.has('sk0a'): return p
        G0 = p.glob('hips')[0]; D = {}
        for S in 'LR':
            a = p.glob('thigh' + S)[0] @ A(0, -1, 0); b = p.glob('shin' + S)[0] @ A(0, -1, 0); D[S] = (G0.T @ a, G0.T @ b)
        dn = A(0, -1, 0)
        for i in range(6):
            q = (i + .5) / 6 * TAU; d = A(np.sin(q), 0, np.cos(q)); own, oth = ('L', 'R') if d[0] > 0 else ('R', 'L'); share = .78 if abs(d[2]) > .5 else .15; ax = np.cross(dn, d)
            def led(k):      # the cloth goes where its own leg goes, and with the other one as far as that pushes the same sheet out
                o, x = D[own][k], D[oth][k]; g = o + (x - o) * share * smooth(0, .12, (x - o) @ d); away = smooth(.02, -.10, g @ d); return unit(dn + (g - dn) * (1 - .5 * away))
            up_ = led(0); lo_ = led(1); lo_ = unit(lo_ - d * min(lo_ @ d, 0.) * .8)
            if sat > 0:
                th = D[own][0]; low_ = d[2] < -.2; to = unit(G0.T @ A(d[0] * .3, -.24, 1)) if low_ and floor else unit(G0.T @ A(d[0] * .8, -.62, -.72)) if low_ and long > 1 else unit(G0.T @ A(d[0] * .55, -.85, .10)) if long > 1 and d[2] < .2 else th; up_ = unit(up_ * (1 - sat) + to * sat); lo_ = unit(lo_ * (1 - sat) + (to if low_ else unit(to + G0.T @ A(0, -.35, 0))) * sat)
                if long: lo_ = unit(lo_ * (1 - sat) + G0.T @ (unit(A(d[0] * .8, -.35, d[2] * .8)) if long > 1 else p.glob('shin' + own)[0] @ A(0, -1, 0) + A(d[0] * .25, 0, max(d[2], -.1) * .30)) * sat)
                if d[2] > .2: n = G0.T @ A(0, 1, 0); n = unit(n - th * (n @ th)); r = s.sk.off('sk%da' % i) - s.sk.off('thigh' + own); p.move('sk%da' % i, *(n * max(.088 * s.k - r @ n, 0) * sat))      # on the thigh, not in it
                elif not low_: p.move('sk%da' % i, *(G0.T @ A(d[0] * .012, .045, 0) * sat * s.k))
            Ra = rot(ax, extra) @ aim_(dn, up_); Rb = Ra.T @ rot(ax, extra) @ aim_(dn, lo_); v = np.array([Rb[2, 1] - Rb[1, 2], Rb[0, 2] - Rb[2, 0], Rb[1, 0] - Rb[0, 1]]); a = np.arccos(np.clip((np.trace(Rb) - 1) / 2, -1, 1))
            p.R['sk%da' % i] = Ra; p.R['sk%db' % i] = rot(unit(v), min(a, 1.1)) if a > 1e-4 else np.eye(3)
            if long > 1 and sat > 0:      # the hem comes to lie on the ground, not in it
                H, o = p.glob('sk%db' % i); y = H @ dn; l = (s.J['shin'][1] - .1 * s.k) * 1.12; low = (.050 * s.k - o[1]) / l
                if y[1] < low: f = unit(A(y[0], 0, y[2]) + G0 @ A(d[0], 0, d[2]) * .3); low = max(low, -.98); to = f * np.sqrt(1 - low * low) + A(0, low, 0); p.R['sk%db' % i] = p.glob('sk%da' % i)[0].T @ aim_(y, to) @ H
        return p

    # ---- going
    def go(s, t, stride=.62, lift=.10, duty=.62, bob=.022, lean=.05, sway=.022, width=0., arms=None, twist=.12, run=0., heel=.55, look=(0, 0, 0), yaw=.10, low=0.):
        """One full cycle (two steps). t 0: the left heel strikes."""
        p = s.pose(); ph2 = np.cos(TAU * 2 * (t - .06 if not run else t - .16)); h = -bob * ph2 * (1 if not run else -1) - .012 - .02 * run - low; sw = sway * np.cos(TAU * (t - .28)); c1 = twist * np.cos(TAU * t); c2 = twist * np.cos(TAU * (t - .035)) * 1.5 if s.soft else c1; nod = .018 * np.cos(TAU * 2 * (t - .12)) * s.soft; s.trunk(p, lean * .7 + nod, -c2, -.03 * np.cos(TAU * (t - .28)) * (1 + .5 * s.soft), (sw, h, lean * .10), lean * .3, .8 * c1, .045 * np.cos(TAU * (t - .28)) * (1 - .3 * run), (look[0] - lean * .3 - nod * .8, look[1] + (c2 - .8 * c1) * .8 * s.soft, look[2]))
        for S, o in (('L', 0.), ('R', .5)):
            q = (t + o) % 1.; half = stride / 2
            if q < duty: a = q / duty; z = half - stride * a; y = 0.; pit = -.30 * (1 - smooth(0, .16, a)) * (1 - .6 * run) + heel * smooth(.55, 1., a) ** 1.4
            else: a = (q - duty) / (1 - duty); z = -half + stride * (a - np.sin(TAU * a) / TAU * .55); y = lift * np.sin(PI * a ** (.75 if not run else .62)); pit = heel * (1 - smooth(0, .55, a)) * 1.15 - .30 * smooth(.55, 1., a) * (1 - .6 * run)
            s.leg(p, S, width, z, y, pit, yaw)
        (arms or s.swing)(p, t, run); return s.skirts(p)

    def swing(s, p, t, run=0., amt=1., sides='LR'):
        for S, g, o in (('L', 1, 1.), ('R', -1, -1.)):
            if S in sides:
                a = -np.cos(TAU * (t - .03 * s.soft)) * o * amt; R, q = p.glob('clavi' + S); sh = p.up('arm' + S); base = p.glob('arm' + S)[1] / s.k
                if s.soft:      # the elbow folds after the upper arm has gone, and the hand hangs behind both
                    b = -np.cos(TAU * (t - .10)) * o * amt; d = .5 + .5 * b; w_ = np.sin(TAU * (t - .08)) * o * amt
                    if run: s.hand(p, S, base + A(g * (.07 - .09 * max(b, 0)), -.33 + .10 * d + .03 * a, .10 + .28 * a), (g * .5, -.2, -1), turn=(.16 * w_, 0, 0), curl=.85 + .12 * b)
                    else: s.hand(p, S, base + A(g * (.10 - .035 * a), -.482 + .055 * d * d, .055 + .21 * a), (g * .5, -.1, -1), turn=(.20 * w_, 0, 0), curl=.36 + .08 * b)
                elif run: s.hand(p, S, base + A(g * (.06 - .06 * max(a, 0)), -.30 + .08 * a, .10 + .27 * a), (g * .5, -.2, -1), curl=.9)
                else: s.hand(p, S, base + A(g * (.10 - .02 * a), -.475 + .02 * abs(a), .06 + .21 * a), (g * .5, -.1, -1), curl=.35)
        return p


def common(m, C, arms, talk, walk=dict(), run=None, idle=None, secs=4.2, wspeed=1.25, breath=1.):
    """The moves everyone has: idle, talk, walk, sometimes run. arms(p, t, mode) places the hands."""
    k = m.k; st = m.o

    def easy_(t):
        """He stands as a man does (m.soft): breath lifts the chest first and the shoulders a moment later, his weight goes from one leg to the other, the head keeps level."""
        z = lambda n, ph=0.: wave(t, n, ph) - wave(0., n, ph)      # all begins where the blows begin
        p = m.pose(); b = z(2, -.05) * breath; b2 = z(2, -.10) * breath; w = z(1) + .18 * z(3, .2); l = z(1, -.06); a = st.get('feet', ((.012, .02), (.012, -.03)))
        m.trunk(p, -.028 * b + st.get('bend', 0), st.get('turn', 0) + .009 + .058 * l, -.005 - .044 * w, (.026 * w + .005 + st.get('shift', .012), -.010 - .003 * (z(2, .25) + 2) * float(smooth(0, .15, t) * (1 - smooth(.85, 1, t))), st.get('hipz', 0) + .005 * z(1, .2)), .006 * z(1, .1), st.get('hipy', 0) - .034 * w, .033 * w + st.get('hipr', .02), (st.get('nod', 0) + .020 * b2, .067 + .05 * z(1, .3) - .02 * l + st.get('looky', 0), .012 * w + st.get('tilt', 0)))
        m.leg(p, 'L', a[0][0], a[0][1], yaw=.22); m.leg(p, 'R', a[1][0], a[1][1], yaw=.30); m.drag = (.10 * (l - z(1, -.16)), .06 * b2); arms(p, t, 'idle'); m.drag = (0., 0.); return m.skirts(p)

    def idle_(t):
        p = m.pose(); b = wave(t, 1) * breath; w = wave(t, 1, .13) * .5 + .5 * wave(t, 2, .4) * .3; m.trunk(p, .018 * b + st.get('bend', 0), st.get('turn', 0) + .02 * w, -.012 * w, (.012 * w + st.get('shift', .012), -.010 - .003 * b, st.get('hipz', 0)), 0, st.get('hipy', 0), .018 * w + st.get('hipr', .02), (st.get('nod', 0) - .02 * b, .07 * wave(t, 1, .3) + st.get('looky', 0), .02 * w + st.get('tilt', 0))); a = st.get('feet', ((.012, .02), (.012, -.03))); m.leg(p, 'L', a[0][0], a[0][1], yaw=.22); m.leg(p, 'R', a[1][0], a[1][1], yaw=.30); arms(p, t, 'idle'); return m.skirts(p)
    C.bake('idle', idle or (easy_ if m.soft else idle_), secs)

    def talk_(t):
        p = m.pose(); b = wave(t, 2); e = wave(t, 3, .2) * .5 + wave(t, 5) * .3; m.trunk(p, .02 * b + st.get('bend', 0) + .02, .05 * wave(t, 1), -.02 * wave(t, 1, .1), (.012 * wave(t, 1), -.010, 0), 0, 0, .02 * wave(t, 1, .1), (.05 * e + st.get('nod', 0) * .3, .10 * wave(t, 1, .2), .05 * wave(t, 2, .1))); a = st.get('feet', ((.012, .02), (.012, -.03))); m.leg(p, 'L', a[0][0], a[0][1], yaw=.22); m.leg(p, 'R', a[1][0], a[1][1], yaw=.30); (talk or arms)(p, t, 'talk'); j = max(0, np.sin(TAU * t * 9)) * (.55 + .45 * np.sin(TAU * t * 4 + 1)); p.turn('jaw', .16 * j); return m.skirts(p)
    C.bake('talk', talk_, 4.0); w = dict(stride=.60, lift=.085, lean=.05); w.update(walk); C.bake('walk', lambda t: m.go(t, arms=lambda p, t, r: arms(p, t, 'walk'), **w), w['stride'] / w.get('duty', .62) * k / wspeed); m.sk.meta['speed'] = dict(walk=wspeed)
    if run: r = dict(stride=.86, lift=.26, duty=.36, bob=.040, lean=.24, sway=.012, twist=.20, run=1., heel=.95); r.update(run); v = r.pop('speed', 4.6); C.bake('run', lambda t: m.go(t, arms=lambda p, t, q: arms(p, t, 'run'), **r), r['stride'] / r['duty'] * k / v); m.sk.meta['speed']['run'] = v


def steps(times, rows, secs, near_=.085):
    """The feet of a keyed move really step: a foot stands where it was set down, small shifts are left out, a longer way is flown over the ground, and one foot goes after the other."""
    T = [float(t) for t in times]; Q = np.array([[float(x) for x in r] for r in rows]); fl = {}
    for S, c in (('L', 10), ('R', 14)):
        up = np.flatnonzero(np.abs(Q[:, c + 2]) > .02); i = int(up.max()) + 1 if len(up) else 0      # a leap that lifts the feet itself stays as it is, until he lands
        P = Q[:, c:c + 2].copy(); L = []; last = len(T) - 1; free = 1e9 if i > last else T[i] if i else -1.; i = i0 = min(i, last)      # the last row still in the air: he never lands in this move, the feet stay as they were keyed
        while i < last:
            if np.hypot(*(P[i + 1] - P[i])) < (near_ if i + 1 < last else 1e-3): P[i + 1] = P[i]; i += 1; continue
            j = i + 1; d = P[j] - P[i]
            while j < last and np.hypot(*(P[j + 1] - P[j])) > .02 and (P[j + 1] - P[j]) @ d > 0: j += 1      # further the same way: one step
            L.append([T[i], T[j], P[i].copy(), P[j].copy()]); i = j
        fl[S] = (P[i0], L, free)
    for a in fl['L'][1]:
        for b in fl['R'][1]:
            lo, hi = max(a[0], b[0]), min(a[1], b[1])
            if hi - lo < .02: continue
            one, two = (a, b) if a[1] < b[1] - .05 else (b, a) if b[1] < a[1] - .05 else (a, b) if np.hypot(*(a[3] - a[2])) > np.hypot(*(b[3] - b[2])) else (b, a)
            if (two[1] - one[1]) * secs > .08: two[0] = max(two[0], one[1] - .02)
            elif (hi - lo) * secs > .16: mid = (lo + hi) / 2; one[1] = mid + .02; two[0] = max(two[0], mid - .02)
    def at(t, S):
        p, L, free = fl[S]; y = 0.
        if t < free: return None
        for t0, t1, a, b in L:
            if t >= t1: p = b
            elif t > t0: u = (t - t0) / (t1 - t0); w = smooth(.04, .96, u); p = a + (b - a) * w; y = min(.075, .03 + .14 * np.hypot(*(b - a))) * np.sin(PI * u) ** .7; break
        return p[0], p[1], y
    return at


HIPS, FEET = .38, .45      # Cai's blows (m.soft): so much of the turn the hips take over from the back, the shoulders come round as far as before; so much of the hips' turn the feet follow. Measured beside Mixamo's fighters (24/12): their hips turn 95 to 103 degrees in a punch, a cut or a stab, his had turned 29 to 41


def act(m, C, name, secs, times, rows, hands, marks=None, loop=False, jaw=None, hips=None):
    """A keyed move. rows per time: (trunk bend, turn, lean, hip x, y, z, hip bend, hip turn, head bend, head turn, Lx, Lz, Ly, Lpitch, Rx, Rz, Ry, Rpitch)."""
    at = steps(times, rows, secs) if name != 'dash' and not loop else None; T_ = np.asarray(rows, float)

    def body(t):      # hips before chest, chest before head; the feet as they are told
        v = np.array(kf(t, times, rows))
        if m.soft:
            for c, e in ((slice(3, 8), -.050), (slice(0, 3), -.022), (slice(8, 10), .0)): v[c] = m.way(t, times, T_[:, c], e)
        return v
    m.secs = secs; hipped = m.soft and name != 'dash' and np.abs(T_[0, :10] - T_[-1, :10]).max() < .02

    def fn(t):
        m.secs = secs; v = body(t); p = m.pose(); yaw = 0.
        if hipped: d = (HIPS if hips is None else hips) * (v[1] - T_[0, 1]); v[1] -= d; v[7] += d; yaw = FEET * (v[7] - T_[0, 7])
        if m.soft: b = body(max(t - .075 / secs, 0.)); m.drag = (v[1] + v[7] - b[1] - b[7], v[0] + v[6] - b[0] - b[6])
        for S, c in (('L', 10), ('R', 14)):
            q = at(t, S) if at else None
            if q: v[c:c + 3] = q
        m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], 0, (v[8], v[9], 0)); m.leg(p, 'L', v[10], v[11], v[12], v[13], .2 + yaw); m.leg(p, 'R', v[14], v[15], v[16], v[17], .3 - yaw); hands(p, t); m.drag = (0., 0.)
        if jaw: p.turn('jaw', kf(t, *jaw))
        return m.skirts(p)
    C.bake(name, fn, secs, loop, marks=marks)


def set_down(p, S, G, o):
    """The thing of hand S lies where the world wants it (turn G, its bone at o), whatever the hand does."""
    b = 'item' + S; p.t.pop(b, None); p.face(b, G); R, q = p.up(b); p.t[b] = R.T @ (o - p.glob(b)[1])


def low_and_sit(m, C, arms, laid=None, seat=.44, lean=.34, low=.25, wspeed=1.15):
    """To creep bent low (crouch, sneak), to sit on a seat (sit_seat) and on the ground by a fire (sit_ground), with the ways down to it and up again (.._down, .._up).
    The root stays where his feet stood before; he sits meta.sit[name] metres behind it. laid: where the things of his hands lie by the fire, {side: (place, the way it points, front)}."""
    k = m.k; hy = m.J['hips'][1] / k

    def crouch(t):
        b = wave(t); p = m.pose(); m.trunk(p, lean + .035 * b, -.10 + .03 * wave(t, 1, .2), 0, (.01 + .010 * wave(t, 1, .3), -low - .010 * b, -.05), lean * .35, -.10, 0, (-lean * .55 - .02 * b, .08 + .10 * wave(t, 1, .4), 0)); m.leg(p, 'L', .05, .15, yaw=.20); m.leg(p, 'R', .05, -.17, 0, .30, yaw=.28); arms(p, t, 'crouch'); return m.skirts(p)
    C.bake('crouch', crouch, 3.6); w = dict(stride=.58, duty=.64, lift=.075, bob=.012, lean=lean, heel=.45, twist=.08, sway=.014, low=low, look=(-lean * .45, 0, 0)); C.bake('sneak', lambda t: m.go(t, arms=lambda p, t, r: arms(p, t, 'sneak'), **w), w['stride'] / w['duty'] * k / wspeed); m.sk.meta['speed']['sneak'] = wspeed; m.sk.meta['sit'] = dict(sit_seat=.43 * k, sit_ground=.40 * k)

    REL = .78      # when the hand lets go of what it lays down
    hand_ = [q for q in (laid or {})]; lean_ = 0. if len(hand_) != 1 else (.42 if hand_[0] == 'R' else -.42)      # he leans to the side where he lays it

    def way(down, back, feet, wide, tilt, bow, hands, floor, reach=0.):
        st = m.o.get('feet', ((.012, .02), (.012, -.03)))

        def sat(t, w, b=0.):      # w 0: he stands, 1: he sits. First the body leans over the feet, then the hips go back and down
            f = pulse(w, 0, .45, .55, 1.); g = smooth(0, 1, w); z = back * smooth(.0, .85, w); y = -down * smooth(.08, 1., w); p = m.pose()
            dip = pulse(w, .35, REL - .02, REL + .03, 1.) if floor else 0.; m.trunk(p, .50 * f + bow * g + .012 * b + (.16 if reach else .42) * dip, m.o.get('turn', 0) * (1 - g) - reach * .5 * dip, reach * dip, (.012 * (1 - g), y - .010 * (1 - g) - .002 * b, z), .28 * f + tilt * g, m.o.get('hipy', 0) * (1 - g), 0, (-.25 * f - (bow + tilt) * .35 * g + .02 * b, m.o.get('looky', 0) * (1 - g), 0))
            for i, S in enumerate('LR'):      # one foot after the other finds its place, while the hips are still high
                q = 1 if i == 0 else -1; e = smooth(.02, .30, w) if i == 0 else smooth(.28, .56, w); m.leg(p, S, st[i][0] * (1 - e) + wide * e, st[i][1] * (1 - e) + feet[i] * e, .14 * e * (1 - e), 0, yaw=(.22, .30)[i] * (1 - e) + .16 * e, knee=(q * (.20 + .15 * floor), .15 * g + .5 * g * floor, 1))
            hands(p, t, g, w); return m.skirts(p, sat=g, floor=floor)
        return sat
    seat_ = way(hy - seat / k - .105, -.43, (.035, -.005), .055, -.04, .07, lambda p, t, g, w: arms(p, t, 'sit', g), False)

    ARMS = ('clavi', 'arm', 'fore', 'hand', 'fing', 'fing2', 'thumb')
    def least(a, b): x = np.cross(a, b); n = np.linalg.norm(x); return rot(x / n, np.arctan2(n, a @ b)) if n > 1e-6 else np.eye(3)      # the least turn from a to b
    def lay(p, S, at, u1, fr, w):      # the hand brings the thing to its place. It rolls about its own length no more than it must to lie flat
        e = smooth(.05, REL - .02, w); g0 = 1 if S == 'L' else -1; q0 = lay.q[S]; u0 = lay.u[S]; f0 = lay.f[S]; u1 = unit(A(*u1)); K = least(u0, u1); x = rotvec(K); u = Rotation.from_rotvec(x * e).as_matrix(); roll = 0.
        if fr is not None: f1 = K @ f0; fr = A(*fr); fr = fr - u1 * (fr @ u1); fr = fr * (1 if fr @ f1 > 0 else -1); roll = np.arctan2(np.cross(f1, fr) @ u1, f1 @ fr)
        m.grip(p, S, q0 * (1 - e) + A(*at) * e + A(g0 * .10, .05, 0) * 4 * e * (1 - e), u @ u0, rot(u @ u0, roll * e) @ u @ f0, elbow=(g0 * .8, .1, -.6))
    def rotvec(K): return Rotation.from_matrix(K).as_rotvec()
    def arm_(p, S): R, w = p.glob('hand' + S); return R, w, p.glob('fore' + S)[1] - (p.glob('arm' + S)[1] + w) / 2
    ways = {}
    def turn_(p, what, n, a, e):      # from a towards where the bone is now, always round the same side
        a = Rotation.from_matrix(a); d = (a.inv() * Rotation.from_matrix(p.R.get(n, np.eye(3)))).as_rotvec(); r = np.linalg.norm(d); o = ways.get((what, n))
        if o is not None and r > 1.6 and d @ o < 0: d = d * (1 - TAU / r)
        ways[what, n] = d; p.R[n] = (a * Rotation.from_rotvec(d * e)).as_matrix()
    def by_fire(p, t, g, w):
        arms(p, t, 'idle')
        if not hasattr(lay, 'q'):      # where the hands are when he stands
            lay.q, lay.u, lay.f = {}, {}, {}; z = m.pose(); arms(z, 0., 'idle')
            for S in laid or {}: G, o = z.glob('item' + S); lay.q[S] = o / k; lay.u[S] = G @ A(0, 0, 1); lay.f[S] = -G @ A(0, 1, 0)
        for S, g0 in (('L', 1), ('R', -1)):
            has = S in (laid or {}); go_ = smooth(REL + .01, .99, w) if has else smooth(.15, .95, w)
            if has and w > 0:
                was = {n + S: p.R.get(n + S, np.eye(3)) for n in ARMS + ('item',)}; at0 = A(*p.t.get('item' + S, (0, 0, 0))); lay(p, S, *laid[S], min(w, REL)); e = smooth(0, .10, w)
                if e < 1:
                    for n in was: turn_(p, 'to', n, was[n], e)
                    p.t['item' + S] = at0 * (1 - e) + A(*p.t.get('item' + S, (0, 0, 0))) * e
            if go_ > 0:
                one = {n + S: p.R.get(n + S, np.eye(3)) for n in ARMS}; H0, w0, e0 = arm_(p, S); rub = wave(t, 3) * pulse(t % 1., .30, .38, .62, .70)
                m.hand(p, S, A(g0 * (.115 - .045 * pulse(t % 1., .30, .38, .62, .70)), .52 + .012 * wave(t, 1, .1 * g0) + .012 * g0 * rub, .20 + .015 * rub), (g0 * .8, -.5, -.3), along=(-g0 * .10, .80, .55), palm=(-g0 * (.15 + .8 * pulse(t % 1., .30, .38, .62, .70)), -.45, .80), curl=.22)
                if go_ < 1:
                    H1, w1, e1 = arm_(p, S)
                    for n in one: turn_(p, 'warm', n, one[n], go_)
                    d = rotvec(H0.T @ H1); r = np.linalg.norm(d); o = ways.get(('H', S)); d = d * (1 - TAU / r) if o is not None and r > 1.6 and d @ o < 0 else d; ways['H', S] = d
                    p.limb('arm' + S, 'fore' + S, 'hand' + S, w0 * (1 - go_) + w1 * go_ + A(g0 * .06, .03, .02) * 4 * go_ * (1 - go_) * k, unit(unit(e0) * (1 - go_) + unit(e1) * go_), (0, 0, -1), H0 @ Rotation.from_rotvec(d * go_).as_matrix())
        if w > REL:
            for S in laid or {}: set_down(p, S, *spot(S))
    def spot(S):      # exactly where the hand let go of it
        c = spot.__dict__.setdefault('c', {})
        if S not in c:
            was, now = m.sk.was, m.sk.now; m.sk.was, m.sk.now = {}, {}; c[S] = 0; q = ground(0., REL); c[S] = q.glob('item' + S); print(S, 'laid at', c[S][1].round(3), 'wanted', laid[S][0]) if abs(c[S][1][1] / k - laid[S][0][1]) > .02 else None; m.sk.was, m.sk.now = was, now
        return c[S]
    ground = way(hy - .118, -.40, (.12, .05), .085, -.22, .52, by_fire, True, lean_)
    for n, f, a, b, secs in (('sit_seat', seat_, .95, .85, 4.4), ('sit_ground', ground, 1.9, 1.7, 7.2)): C.bake(n + '_down', lambda t, f=f: f(0., t), a, False); C.bake(n, lambda t, f=f: f(t, 1., wave(t)), secs); C.bake(n + '_up', lambda t, f=f: f(0., 1. - t), b, False)


def above(m, p):
    """Feet and hands that would sink into the ground are laid on it."""
    k = m.k
    for S, g in (('L', 1), ('R', -1)):
        R, o = p.glob('foot' + S); T, q = p.glob('toe' + S); low = min([(o + R @ (A(0, -m.foot[1], z * k)))[1] for z in (-.068, .02)] + [q[1] - .024 * k, (q + T @ (A(0, -.022, .062) * k))[1]])
        if low < 0:
            hip = p.glob('thigh' + S)[1]; kn = p.glob('shin' + S)[1]; goal = o - A(0, low, 0); p.limb('thigh' + S, 'shin' + S, 'foot' + S, goal, kn - (hip + goal) / 2 + A(0, .02, .02), (0, 0, 1), R); p.face('toe' + S, T)
        H, w = p.glob('hand' + S); d = H @ (m.H.d2 * A(g, 1, 1)); L = .185 * k; h = max(w[1], .045 * k); y = max(d[1] * L, .018 * k - h) / L
        if h > w[1] + 1e-4 or y > d[1] + 1e-4:
            f = d * A(1, 0, 1); f = unit(f if np.linalg.norm(f) > .05 else A(g * .3, 0, 1)); to = f * np.sqrt(max(1 - y * y, 0)) + A(0, y, 0); sh = p.glob('arm' + S)[1]; el = p.glob('fore' + S)[1]; goal = A(w[0], h, w[2]); p.limb('arm' + S, 'fore' + S, 'hand' + S, goal, el - (sh + goal) / 2 + A(0, .03, 0), (0, 0, -1), aim_(d, to) @ H)
    return p


def fall(m, C, hands=None, secs=1.5, back=False, lie=.135):
    """Knees give way, then the body lies down. lie: how high the hips of the dead one are: more for a stout one."""
    k = m.k

    def fn(t):
        a = smooth(0, .42, t); b = smooth(.34, .86, t) ** 1.3; p = m.pose(); g = -1 if back else 1; hy = m.J['hips'][1] / k; bo = .02 * np.sin(PI * np.clip((t - .86) / .14, 0, 1)); drop = (.40 * a) * (1 - b) + (hy - lie) * b - bo; p.move('hips', 0, -drop * k, (.05 * a + g * .28 * b) * k); p.turn('hips', g * (.20 * a * (1 - b) + 1.50 * b), .10 * b, .12 * b); p.turn('spine', .25 * a * (1 - b) + .04 * b); p.turn('chest', .25 * a * (1 - b) + .03 * b); p.turn('neck', .2 * a * (1 - b)); p.turn('head', .3 * a - .15 * b, .7 * b)
        for S, q in (('L', 1), ('R', -1)): kn = 1.55 * a * (1 - b) + (.18 if q > 0 else .42) * b; p.turn('thigh' + S, -.72 * a * (1 - b) + (.02 if q > 0 else -.16) * b * g, 0, q * (.05 + .10 * b)); p.turn('shin' + S, kn * 1.0, 0, 0); p.turn('foot' + S, .45 * a * (1 - b) + .55 * b * (1 if not back else .6)); p.turn('arm' + S, (-.35 * a) * (1 - b) - .9 * b * (1 if not back else -.1), 0, -q * (.35 * a * (1 - b)) + q * (.5 if q > 0 else .12) * b); p.turn('fore' + S, -.5 * a * (1 - b) - .5 * b * (1 if q > 0 else .3)); m.curl(p, S, .5)
        above(m, p)
        if hands: hands(p, t)
        return p
    C.bake('die', fn, secs, False)


def flinch(m, C, arms, secs=.45):
    def fn(t): e = np.sin(PI * min(t * 1.6, 1)) if t < .625 else 0.; e = pulse(t, 0, .16, .3, 1.); p = m.pose(); e0 = pulse(max(t - .17, 0.), 0, .16, .3, 1.); m.drag = (.45 * (e - e0) * m.soft, -.25 * (e - e0) * m.soft); m.trunk(p, -.20 * e, .35 * e, .08 * e, (0, -.03 * e, -.07 * e), -.05 * e, .1 * e, 0, (.28 * e, -.25 * e, .1 * e)); m.leg(p, 'L', .012, .02 + .02 * e); m.leg(p, 'R', .02, -.03 - .10 * e, .16 * e * (1 - e), .25 * e); arms(p, t, 'idle'); m.drag = (0., 0.); return m.skirts(p)
    C.bake('hit', fn, secs, False)
