"""The joints of a human arm, and a solver that finds, for a whole blow at once, how a man would really hold and swing the thing he has in his fist.
A shoulder is a ball that turns only so far in its socket; an elbow is a hinge that folds one way, its tip behind the arm; the forearm turns palm up to palm down
and no farther; a wrist gives a little. A blow is first told by where the fist is and where the blade points; lead() then moves both as little as it must."""
from clay import *

PALM = 1.30       # how far the forearm turns from thumb-ahead, either way (rad)
WRIST = .62       # between the forearm and the square to the shaft: a sword lies aslant in the palm
OUT, IN = .95, .30      # the turn of the upper arm in its socket, elbow outward and inward
dot = lambda a, b: (a * b).sum(-1)
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-7)
over = lambda x: np.maximum(0., x) ** 2


def spin(ax, a, v):
    """v turned by a about ax, row by row."""
    c, s = np.cos(a)[:, None], np.sin(a)[:, None]; return v * c + np.cross(ax, v) * s + ax * dot(ax, v)[:, None] * (1 - c)


def tip_of(d, q, e):
    """Where the tip of the elbow looks when the hand lies in direction d from the shoulder, all seen from the chest. q: the upper arm turned outward in its socket."""
    dn = np.array([0., -1., 0.]); r = np.array([0., 0., -1.]); c = -d[:, 1]; x = np.cross(dn, d); h = r * c[:, None] + np.cross(x, r) + x * (dot(x, r) / np.maximum(1 + c, .05))[:, None]; h = nrm(h - d * dot(h, d)[:, None]); return spin(d, e * q, h)


class Limb:
    """One arm of a body h, side S; everything in lengths of the body (metres / h.k)."""
    def __init__(s, h, S):
        s.e = 1 if S == 'L' else -1; k = h.k; m = np.array([s.e, 1, 1]); sk = h.sk; s.la, s.lb = np.linalg.norm(sk.off('fore' + S)) / k, np.linalg.norm(sk.off('hand' + S)) / k; off = sk.off('item' + S) * m / k; b = unit(A(.766, .643, 0)); z = np.cross(b, h.d2); z = unit(z if z[2] > 0 else -z); b = np.cross(z, h.d2); s.o = off @ h.d2, off @ b, off @ z

    def pose(s, a, T, fist, u, q):
        """a: shoulders, T: chest frames, fist and u: the shaft; q: the turn of the upper arm. Gives elbow, wrist, forearm, tip of the elbow (seen from the chest), turn of the forearm, slant of the shaft, reach."""
        f = nrm(fist - a)
        for _ in range(4):
            n = f - u * dot(f, u)[:, None]; mix = nrm(n + 1e-4); lean = np.arcsin(np.clip(dot(f, u), -1, 1)); g = .49 * np.tanh(lean / .49); c, s_ = np.cos(g)[:, None], np.sin(g)[:, None]; dh = mix * c + u * s_; zh = u * c - mix * s_; bh = np.cross(zh, dh) * s.e; w = fist - dh * s.o[0] - bh * s.o[1] - zh * s.o[2]
            D = w - a; L0 = np.linalg.norm(D, axis=1); L = np.clip(L0, abs(s.la - s.lb) + .02, (s.la + s.lb) * .999); d = D / L0[:, None]; dc = np.einsum('nji,nj->ni', T, d); tc = tip_of(dc, q, s.e); t = np.einsum('nij,nj->ni', T, tc); x = (s.la ** 2 + L ** 2 - s.lb ** 2) / (2 * L); r = np.sqrt(np.maximum(s.la ** 2 - x ** 2, 1e-6)); E = a + d * x[:, None] + t * r[:, None]; w = a + d * L[:, None]; f = nrm(w - E)
        crease = nrm(-(t - f * dot(t, f)[:, None])); th = zh - f * dot(zh, f)[:, None]; turn = np.arctan2(dot(np.cross(crease, th), f), dot(crease, th)); return E, w, f, tc, dc, turn, lean, L0 / (s.la + s.lb)

    def strain(s, tc, dc, turn, lean, reach, q):
        """What hurts."""
        high = smooth(.15, .60, dc[:, 1]); return 3. * over(np.abs(turn) - PALM) + 2.5 * over(np.abs(lean) - WRIST) + .05 * (q - .22) ** 2 + 6 * over(q - OUT - .35 * high) + 6 * over(-IN - q) + 3 * over(tc[:, 2] - .15) * (1 - high) + 3 * over(tc[:, 1] - .15) * smooth(-.45, -.15, dc[:, 2]) + 40 * over(reach - .985) + 8 * over(.50 - reach)


def near(p0, p1, q0, q1, n=9):
    """The least distance of two rows of sticks."""
    t = np.linspace(0, 1, n); P = p0[:, None] + (p1 - p0)[:, None] * t[None, :, None]; x = (q1 - q0)[:, None]; w = np.clip(((P - q0[:, None]) * x).sum(-1) / np.maximum((x * x).sum(-1), 1e-9), 0, 1)[..., None]; return np.linalg.norm(P - q0[:, None] - x * w, axis=-1).min(1)


def lead(R, L, aR, aL, T, at, u, qR, qL, both, help_, solid, hilt, blade, fixed=None, turns=260, rate=.012):
    """R, L: the limbs; aR, aL, T: shoulders and chest at every frame; at, u: fist and shaft as told; qR, qL: how the arms are turned to begin with; both: 1 where the left hand helps, help_ behind the right;
    solid: sticks (q0, q1, radius) of the body; hilt and blade: (from, to, radius) along the shaft. Gives at, u, qR, qL."""
    n = len(at); x = np.c_[np.zeros((n, 6)), qR, qL]; fixed = np.ones(n) if fixed is None else fixed; hold = np.array([1, 1, 1, .7, .7, .7, 0, 0.]); m1 = np.zeros_like(x); m2 = np.zeros_like(x); b = both > .5

    def cost(x):
        g = at + x[:, :3]; w = nrm(u + x[:, 3:6]); E, wr, f, tc, dc, tu, le, re = R.pose(aR, T, g, w, x[:, 6]); c = R.strain(tc, dc, tu, le, re, x[:, 6]) + fixed * (5. * dot(x[:, :3], x[:, :3]) + .8 * dot(x[:, 3:6], x[:, 3:6]))
        own = [(g + w * hilt[0], g + w * hilt[1], hilt[2]), (E * .3 + wr * .7, wr, .065)]
        for q0, q1, r in solid:
            for p0, p1, ro in own + [(g + w * blade[0], g + w * blade[1], blade[2])]: c = c + 60 * over(ro + r + .012 - near(p0, p1, q0, q1))
            c = c + 60 * over(.075 + r - near(E, E * .7 + wr * .3, q0, q1, 3))
        c = c + 60 * over(hilt[2] + .092 - near(*own[0][:2], aR * .55 + E * .45, E)); 
        if b.any():
            gl = g - w * help_; E2, w2, f2, t2, d2, u2, l2, r2 = L.pose(aL, T, gl, w, x[:, 7]); c2 = L.strain(t2, d2, u2, l2, r2, x[:, 7])
            for q0, q1, r in solid: c2 = c2 + 60 * over(.075 + r - near(E2 * .3 + w2 * .7, w2, q0, q1, 4))
            c = c + np.where(b, c2, 0)
        return c
    for i in range(turns):
        c0 = cost(x); G = np.zeros_like(x)
        for j in range(8 if b.any() else 7): y = x.copy(); y[:, j] += 1e-3; G[:, j] = (cost(y) - c0) / 1e-3
        p = np.pad(x, ((2, 2), (0, 0)), mode='edge'); dd = p[:-2] - 2 * p[1:-1] + p[2:]; G += 2 * 14. * (dd[:-2] - 2 * dd[1:-1] + dd[2:]) * np.array([1, 1, 1, .5, .5, .5, .12, .12]); v = np.diff(x, axis=0); g_ = np.zeros_like(x); g_[1:] += v; g_[:-1] -= v; G += 2 * g_ * np.array([2, 2, 2, 1, 1, 1, .25, .25])
        m1 = .9 * m1 + .1 * G; m2 = .97 * m2 + .03 * G ** 2; step = rate * (1 if i < turns * .6 else .35); x -= step * (m1 / (1 - .9 ** (i + 1))) / (np.sqrt(m2 / (1 - .97 ** (i + 1))) + 1e-4)
    return at + x[:, :3], nrm(u + x[:, 3:6]), x[:, 6], x[:, 7]

