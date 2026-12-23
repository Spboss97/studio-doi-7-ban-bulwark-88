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

    def hand(s, p, side, goal, elbow=None, turn=None, curl=.25, palm=None, along=None):
        """A free hand at goal (wrist). palm: where the palm looks, along: where the fingers point."""
        p.hold.pop(side, None); g = 1 if side[-1] == 'L' else -1; el = elbow if elbow is not None else (g * .55, -.35, -1.); p.limb('arm' + side, 'fore' + side, 'hand' + side, A(*goal) * s.k, el, (0, 0, -1)); d2 = s.H.d2 * A(g, 1, 1); b = A(g * .766, .643, 0)
        if along is not None: p.face('hand' + side, aim(d2, -b, A(*along), A(*(palm if palm is not None else (-g, 0, 0)))))
        elif turn is not None: p.turn('hand' + side, *turn)
        if s.ease and (along is not None or turn is not None):      # a free wrist gives way too: it never bends more than 32 degrees from the forearm
            Q = p.R['hand' + side]; v = Q @ d2; b_ = np.arccos(np.clip(unit(v) @ unit(d2), -1, 1)); x_ = np.cross(v, d2)
            if b_ > 1e-3 and np.linalg.norm(x_) > 1e-6: p.R['hand' + side] = rot(unit(x_), b_ - .56 * np.tanh(b_ / .56)) @ Q
        return s.curl(p, side, curl)

    ease = True       # wrists are spared; False: as everybody was made before 24/12
    def easy(s, p, side, w, el, u):
        """The elbow swings round the line from shoulder to wrist until the forearm stands as square to the shaft as it can, without going far from where it was asked to be or into the ribs."""
        g = 1 if side[-1] == 'L' else -1; a = p.glob('arm' + side)[1]; la, lb = (np.linalg.norm(s.sk.off(n + side)) for n in ('fore', 'hand')); d = A(*w) - a; L = np.clip(np.linalg.norm(d), abs(la - lb) + 1e-3, (la + lb) * .999); d = unit(d); e = unit(A(*el)); h = unit(e - d * (e @ d)); c = (la * la + L * L - lb * lb) / (2 * L); r = np.sqrt(max(la * la - c * c, 0)); best = None
        for q in np.linspace(-1.3, 1.3, 53):
            k = rot(d, q) @ h; f = unit(d * L - (d * c + k * r)); bend = np.arcsin(np.clip(abs(f @ u), 0, 1)); cost = max(0., bend - .30) ** 2 + .055 * q * q + .6 * max(0., -.10 - g * k[0]) ** 2 + .5 * max(0., k[1] - .15) ** 2
            if best is None or cost < best[0]: best = (cost, k)
        return best[1]

    def grip(s, p, side, goal, shaft, front=(0, 0, 1), elbow=None, curl=1.25, own=True, flip=False):
        """A fist round a shaft at goal. own: the thing lies in this hand (else this hand only helps)."""
        g = 1 if side[-1] == 'L' else -1; m = A(g, 1, 1); el = elbow if elbow is not None else (g * .6, -.45, -1.); goal = A(*goal) * s.k; u = unit(A(*shaft)); d2 = s.H.d2 * m; off = s.sk.off('item' + side); w = goal.copy(); ax = A(0, 0, 1) * (-1 if flip else 1); bb = unit(A(.766, .643, 0)); zt = np.cross(bb, s.H.d2); zt = unit(zt if zt[2] > 0 else -zt) * m; zt = zt * (-1 if flip else 1)
        for turn_ in range(4):
            if s.ease and turn_ in (1, 2): el = s.easy(p, side, w, el, u)
            p.limb('arm' + side, 'fore' + side, 'hand' + side, w, el, (0, 0, -1)); G, _q = p.glob('fore' + side); fd = G @ d2; n = fd - u * (fd @ u); n = unit(n) if np.linalg.norm(n) > .15 else unit(A(g * -.2, 0, 1) - u * u[2]); mix = unit(n + 0 * fd); GH = aim(zt, d2, u, mix)
            if s.ease:      # a real fist holds a shaft aslant: it gives way to the forearm by up to 28 degrees, so the wrist does not break
                b_ = np.arccos(np.clip(unit(fd) @ mix, -1, 1)); x_ = np.cross(mix, fd)
                if b_ > 1e-3 and np.linalg.norm(x_) > 1e-6: GH = rot(unit(x_), .49 * np.tanh(b_ / .49)) @ GH
            w = goal - GH @ off
        p.face('hand' + side, GH)
        if own: p.face('item' + side, aim((0, 0, 1), (0, -1, 0), u, A(*front)))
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
                if run: s.hand(p, S, base + A(g * (.06 - .06 * max(a, 0)), -.30 + .10 * abs(a), .10 + .30 * a), (g * .5, -.2, -1), curl=.9)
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
