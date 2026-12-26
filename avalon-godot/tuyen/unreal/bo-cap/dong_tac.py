"""The moves of the scorpion, 30 pictures a second, in the pictures' units (front = -y).   dong_tac.py <out .npz> [names]   needs HV like than.py and THO = folder of skins; several can run at once on different names, gop.py joins them
A move is keys for the body, tail, arms and feet; feet that stand do not slip, a blow speeds up until it lands, joints nearer the body lead the ones further out."""
import sys, os, json, csv, numpy as np, xuong as x, va_cham; from xuong import V, R, IX, N; from scipy.interpolate import PchipInterpolator
FPS = 30; FEET = [(i, s) for s in ('_L', '_R') for i in range(4)]; HOME = {(i, s): x.LEG[i][4] * x.SIDE[s] * V(1, 1, 0) for i, s in FEET}; BP = x.POS[1]; EVEN = {(0, '_L'), (1, '_R'), (2, '_L'), (3, '_R')}; sm = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
d_ = x.unit(V(1.08, -5.03, 1.0) - x.POS[IX['Claw_L']]); CLAW_AX = x.unit(np.cross(d_, V(0, 0, 1)))
def keys(K, F, lead=None):      # K: [(frame, vector, hit)]; lead: how early each number moves inside a stretch
    K = sorted({k[0]: k for k in K}.values(), key=lambda k: k[0]); t = [k[0] for k in K]; v = [np.asarray(k[1], float) for k in K]; T, Y = [t[0]], [v[0]]
    for a in range(1, len(K)):
        if K[a][2]:      # a blow: slow away, fastest where it lands
            for u, w in ((.4, .12), (.7, .40)): T.append(t[a - 1] + (t[a] - t[a - 1]) * u); Y.append(v[a - 1] + (v[a] - v[a - 1]) * w)
        T.append(t[a]); Y.append(v[a])
    f = np.arange(F + 1.); Y = np.array(Y).reshape(len(T), -1); n = Y.shape[1]; T = np.array(T, float); t = np.array(t, float)
    if len(T) == 1: return np.repeat(Y, F + 1, 0)
    p = PchipInterpolator(T, Y, axis=0); fc = np.clip(f, T[0], T[-1])
    if lead is None: return p(fc)
    i = np.clip(np.searchsorted(t, fc, 'right') - 1, 0, len(t) - 2); u = (fc - t[i]) / (t[i + 1] - t[i]); out = np.zeros((F + 1, n)); s = np.sin(np.pi * u) ** 2
    for k in range(n): out[:, k] = p(t[i] + (u - lead[k] * s) * (t[i + 1] - t[i]))[:, k]
    return out
class Clip:
    def __init__(s, name, F, hits=(), loop=False): s.name, s.F, s.hits, s.loop = name, F, hits, loop; s.B = [(0, np.zeros(6), 0), (F, np.zeros(6), 0)]; s.Tl = [(0, np.zeros(2 * x.NT), 0), (F, np.zeros(2 * x.NT), 0)]; s.A = {k: [(0, np.zeros(15), 0), (F, np.zeros(15), 0)] for k in x.SIDE}; s.C = {k: [(0, [0.], 0), (F, [0.], 0)] for k in x.SIDE}; s.air = {k: [] for k in FEET}; s.steps = {k: [] for k in FEET}; s.tread = None; s.face = [(0, [0., 0.], 0), (F, [0., 0.], 0)]; s.shake = []; s.alive = 1.; s._b = None
    def put(s, L, f, v, hit): L[:] = [k for k in L if k[0] != f] + [(f, v, hit)]
    def body(s, f, x_=0, y=0, z=0, pitch=0, yaw=0, roll=0, hit=0): s.put(s.B, f, V(x_, y, z, pitch, yaw, roll), hit); s._b = None; return s
    def pose(s, f):
        if s._b is None: s._b = keys(s.B, s.F)
        b = s._b[int(f)]; return BP + b[:3], R.from_euler('zxy', [b[4], b[3], b[5]], degrees=True).as_matrix()
    def inside(s, f, p): P, Q = s.pose(f); return Q.T @ (V(*p) - P) + BP
    def tail(s, f, v=None, hit=0, **k): s.put(s.Tl, f, x.curl(**k) if v is None else v, hit); return s
    def sting(s, f, p, way=None, hit=0, body=False, **k):      # the sting's point to a place in the world
        P, Q = s.pose(f); s.put(s.Tl, f, x.tail_to(V(*p) if body else s.inside(f, p), None if way is None else (V(*way) if body else Q.T @ V(*way)), **k), hit); return s
    def arm(s, f, side, d=(0, 0, 0), turn=(0, 0, 0), hit=0, open=None, world=None):      # d: grip from rest, x outwards; world: a place in the world instead
        for q in ('_L', '_R') if side == 'LR' else ('_' + side,):
            e = V(*d)
            if world is not None: e = s.inside(f, world) * x.SIDE[q] - x.GRIP
            s.put(s.A[q], f, x.arm_to(e, turn), hit)
            if open is not None: s.put(s.C[q], f, [open], hit)
        return s
    def claw(s, side, *K):
        for q in ('_L', '_R') if side == 'LR' else ('_' + side,): [s.put(s.C[q], k[0], [k[1]], len(k) > 2) for k in K]
        return s
    def hold(s, *a):      # everything that stands at a frame is held until another
        for f, g in a:
            for L in (s.B, s.Tl, s.A['_L'], s.A['_R']):
                for k in [k for k in L if k[0] == f]: s.put(L, g, k[1], 0)
        s._b = None; return s
    def lift(s, feet, *K): [s.air[q].append((f, V(w, *o) * np.r_[1, x.SIDE[q[1]]], hit)) for q in feet for f, w, o, hit in K]; return s      # foot off the ground, carried by the body: weight, offset from its place
    def gait(s, f0, f1, T, high=.55):      # feet that follow the body, four at a time
        s.B.sort(key=lambda k: k[0])
        n = max(2, round((f1 - f0) / (T / 2))); h = (f1 - f0) / n; T = 2 * h      # whole steps only
        for j in range(n):
            a, b, last = f0 + j * h, f0 + (j + 1) * h, j >= n - 2; P, Q = s.pose(int(round(min(b + T * .28, s.F) if not last else s.F if f1 >= s.F - 14 else f1))); Z = x.rotz(np.arctan2(Q[1, 1], Q[0, 1]) - np.pi / 2)
            for q in FEET:
                if (q in EVEN) == (j % 2 == 0): s.steps[q].append((a, b, Z @ (HOME[q] - BP * V(1, 1, 0)) + P * V(1, 1, 0), high))
        return s
    def step(s, i, side, a, b, off=(0, 0), high=.6): q = (i, '_' + side); s.steps[q].append((a, b, HOME[q] + V(off[0] * x.SIDE[q[1]][0], off[1], 0), high)); return s
    def jolt(s, f, k=1., w=(0, 0, -1)): s.shake.append((f, k, V(*w))); return s
    # ---- all pictures
    def feet(s):
        F = s.F; f = np.arange(F + 1.); out = {}; clash = []
        for q in FEET:
            p = np.repeat(HOME[q][None], F + 1, 0)
            if s.tread:      # walking on the spot: the ground runs under it
                T, stride, st, high = s.tread; ph = ((f / T) + (0 if q in EVEN else .5) + .06 * q[0]) % 1; on = ph < st; u = np.where(on, ph / st, (ph - st) / (1 - st)); v = st / (1 - st); h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = 1 - h00; h11 = u ** 3 - u ** 2; yy = np.where(on, u - .5, h00 * .5 + h01 * -.5 + (h10 + h11) / v); p = p + np.stack([0 * yy, yy * stride + (.42, .22, .16, .12)[q[0]], np.where(on, 0, high * np.sin(np.pi * u) ** 2)], 1)
            cur = HOME[q]; last = 0
            for a, b, e, h in sorted(s.steps[q], key=lambda k: k[0]):
                assert a >= last - 1e-6, (s.name, q, 'steps cross', a, last); u = np.clip((f - a) / (b - a), 0, 1); w = sm(u); m = f >= a; p[m] = cur + (e - cur) * w[m, None]; p[:, 2] = np.where(m & (f <= b), h * np.sin(np.pi * u) ** 2 * (1 + .25 * np.cos(np.pi * u)), np.where(m, 0, p[:, 2])); cur, last = e, b
            if np.abs(cur - HOME[q]).max() > .02 and s.name != 'Die': clash.append((q, (cur - HOME[q]).round(2)))
            out[q] = p
        if clash: print('  ', s.name, 'feet not home:', clash)
        return out
    def solve(s):
        F = s.F; f = np.arange(F + 1.); t = f / FPS; b = keys(s.B, F); arch = np.linspace(.0, .24, x.NT); tl = keys(s.Tl, F, np.r_[arch, arch]); al = {q: keys(s.A[q], F, np.repeat([.0, .05, .10, .14, .18], 3)) for q in x.SIDE}; cl = {q: keys(s.C[q], F)[:, 0] for q in x.SIDE}; face = keys(s.face, F)
        L = F / FPS; per = lambda sec: 2 * np.pi * max(1, round(L / sec)) * f / F; free = np.ones(F + 1)      # small life of its own; whole turns in a clip, so ends meet; still at the blows
        for a, e in s.hits: free *= 1 - .9 * sm((f - a + 8) / 7) * sm((e + 7 - f) / 6)
        alive = 1 - sm((f - 20) / 60) if s.name == 'Die' else np.ones(F + 1); life = alive * free; ends = sm(f / 8) * sm((F - f) / 8) if not s.loop else 1.; br = per(3.3)
        for k in range(x.NT): tl[:, k] += np.radians(.55 * np.sin(br - .28 * k) * life * (1 + k / 12)); tl[:, x.NT + k] += np.radians((.35 + .10 * k) * np.sin(per(5.2) - .33 * k) * life)
        b[:, 2] += .035 * np.sin(br) * life; b[:, 3] += .35 * np.sin(br + .8) * life
        for q, h in (('_L', 0.), ('_R', 1.9)): al[q] = al[q].copy(); al[q][:, 0] += np.radians(.8 * np.sin(br - .5 - h * .3) * life); al[q][:, 12] += np.radians(1.4 * np.sin(br - 1.1 - h * .4) * life); cl[q] = cl[q] + (1.2 + 1.2 * np.sin(per(2.6) + h)) * life
        for a, k, w in s.shake:      # the ground answers: body, tail and arms ring for half a second
            u = np.maximum(f - a, 0) / FPS; r = np.where(f >= a, np.exp(-6.5 * u) * np.sin(2 * np.pi * 5.2 * u), 0) * sm((F - f) / 10); b[:, :3] += np.outer(r, w) * .16 * k; b[:, 3] += 1.4 * k * r
            for j in range(5, x.NT): uj = np.maximum(f - a - .5 * (j - 4), 0) / FPS; tl[:, j] += np.radians(1.5 * k * np.exp(-4.5 * uj) * np.sin(2 * np.pi * 3.8 * uj)) * sm((F - f) / 10) * (f > a)
            for q in x.SIDE: al[q][:, 0] += np.radians(1.2 * k * r); al[q][:, 12] += np.radians(1.8 * k * r)
        # the tail hangs behind when the body is thrown about
        P = b[:, :3]; acc = np.gradient(np.gradient(P, axis=0), axis=0) * FPS ** 2; aw = np.gradient(np.gradient(np.unwrap(np.radians(b[:, 4])))) * FPS ** 2
        for j in range(5, x.NT - 1):
            w0 = 2 * np.pi * (2.9 - .10 * (j - 5)); z = .34; xs = np.zeros(2); vs = np.zeros(2)
            for n in range(2 * (F + 1) if s.loop else F + 1):
                i = n % (F + 1); A = V(acc[i, 1] * .010 - acc[i, 2] * .006, acc[i, 0] * .010 - aw[i] * .030) * w0
                for _ in range(4): vs += (A - w0 * w0 * xs - 2 * z * w0 * vs) / FPS / 4; xs += vs / FPS / 4
                c = np.clip(xs, -.10, .10) * free[i] * (ends[i] if not s.loop else 1); tl[i, j] += c[0]; tl[i, x.NT + j] += c[1]
        def turns(i):
            rv = np.zeros((N, 3)); a = x.tail_rv(tl[i])
            for k, n in enumerate(x.CHAIN): rv[IX[n]] = a[k]
            for q, m in x.SIDE.items():
                M = V(1, m[0], m[0])
                for k, n in enumerate(x.ARM): rv[IX[n + q]] = al[q][i, 3 * k:3 * k + 3] * M
                rv[IX['Claw' + q]] = CLAW_AX * np.radians(cl[q][i]) * M
            return rv
        rot = lambda b: R.from_euler('zxy', [b[4], b[3], b[5]], degrees=True).as_matrix(); va_cham.fix(turns, b, al, tl, s.loop, s.name, rot)
        if s.name != 'Die':      # end just where it began
            g = sm((f - max(0, F - 14)) / min(14, F))
            for v in (tl, al['_L'], al['_R'], b): r = v[-1] - v[0]; r = (r + 180) % 360 - 180 if v is b else r; v -= np.outer(g, r)
        feet = s.feet(); airs = {q: keys(s.air[q], F) if s.air[q] else np.zeros((F + 1, 4)) for q in FEET}
        q4 = np.zeros((F + 1, N, 4)); pos = np.zeros((F + 1, N, 3)); far = 0; tips = np.zeros((F + 1, 8, 3)); planted = np.zeros((F + 1, 8), bool)
        for i in range(F + 1):
            Bp = BP + b[i, :3]; Br = rot(b[i]); rv = turns(i)
            for q, m in x.SIDE.items():
                h = 0 if m[0] > 0 else 1; lv = alive[i]
                rv[IX['Palp1' + q]] = V(np.radians(3.5 * np.sin(per(1.4)[i] + 2 * h) * lv - 9 * face[i, 1]), 0, np.radians(4 * np.sin(per(2.)[i] + h) * lv + 6 * face[i, 1]) * m[0]); rv[IX['Palp2' + q]] = V(np.radians(5 * np.sin(per(1.4)[i] + 2 * h - .9) * lv - 10 * face[i, 1]), 0, 0); rv[IX['Fang' + q]] = V(np.radians(3 * np.sin(per(1.05)[i] + np.pi * h) * lv - 13 * face[i, 0]), 0, np.radians(5 * face[i, 0]) * m[0]); rv[IX['Comb' + q]] = V(np.radians(2 * np.sin(per(1.7)[i] + h) * lv), 0, np.radians(3 * np.sin(per(2.3)[i] + h) * lv) * m[0])
            Rw, P = x.fk(rv, Bp, Br)
            for k, (l, q) in enumerate(FEET):
                E = feet[(l, q)][i]; w, *o = airs[(l, q)][i]; w = np.clip(w, 0, 1); up = Bp + Br @ (HOME[(l, q)] + V(*o) - BP); goal = E * (1 - w) + up * w; j = [IX['Leg%d_%s%s' % (l + 1, n, q)] for n in ('Coxa', 'Tibia', 'Ankle', 'Toe')]
                H = Bp + Br @ (x.POS[j[0]] - BP); R1, R2, R3, R4, got, short = x.leg_to(l, q, goal, H, Br); tips[i, k] = got; planted[i, k] = w < 1e-3 and E[2] < 1e-3; far = max(far, np.linalg.norm(got - goal) if w < .5 else 0)
                for c, (jj, Q) in enumerate(zip(j, (R1, R2, R3, R4))): P[jj] = H if c == 0 else P[j[c - 1]] + Rw[j[c - 1]] @ x.OFF[jj]; Rw[jj] = Q
            loc = np.array([Rw[k] if x.PAR[k] < 0 else Rw[x.PAR[k]].T @ Rw[k] for k in range(N)]); q4[i] = R.from_matrix(loc).as_quat(); pos[i] = x.OFF; pos[i, 1] = P[1]
        for i in range(1, F + 1): q4[i] *= np.where((q4[i] * q4[i - 1]).sum(-1) < 0, -1, 1)[:, None]
        ok = lambda k: planted[1:, k] & planted[:-1, k] & np.array([not any(a < i < b or a < i - 1 < b or (a >= i - 1 and b <= i) for a, b, *_ in s.steps[FEET[k]]) for i in range(1, F + 1)]); slip = max([np.linalg.norm(np.diff(tips[:, k, :2], axis=0)[ok(k)], axis=1).max(initial=0) for k in range(8)]) if not s.tread else 0; jump = np.degrees(2 * np.arccos(np.clip(np.abs((q4[1:] * q4[:-1]).sum(-1)), 0, 1))); w = np.unravel_index(jump.argmax(), jump.shape)
        return q4, pos, dict(name=s.name, frames=F, reach=round(float(far), 3), slip=round(float(slip), 4), fastest='%s %d° at %d' % (x.NAMES[w[1]], jump.max(), w[0]))
from chieu import CLIPS
def one(n): c = CLIPS[n](); return n, c.solve(), c.hits
if __name__ == '__main__':
    out = sys.argv[1]; want = [n for n in CLIPS if len(sys.argv) < 3 or any(a in n for a in sys.argv[2:])]
    res = [one(n) for n in want]
    D = {}
    for n, (q, t, info), hits in res: D['q_' + n] = np.round(q * 32767).astype('i2'); D['b_' + n] = t[:, 1].astype('f4'); print(info)
    np.savez_compressed(out, **D)
