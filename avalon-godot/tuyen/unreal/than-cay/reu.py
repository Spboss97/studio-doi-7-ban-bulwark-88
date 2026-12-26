"""Moss in hanging tongues and its fine blades, mushrooms, teeth, eyes, the light in the chest. python reu.py than.npz dau.npz <cell> <blades> <out dir>"""
import sys, time; import numpy as np; from khoi import *
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def where(v, n):      # how thick the moss stands, 0..1
    x, f, z = np.abs(v[:, 0]), -v[:, 1], v[:, 2]; no, nz = np.sign(v[:, 0]) * n[:, 0], n[:, 2]; nf = -n[:, 1]; p = noise(v * 1.3 + 5); m = np.zeros(len(v))
    arm = smooth(1.45, 1.9, x); back = smooth(.1, -.5, f)
    m = np.maximum(m, smooth(6.2, 6.85, z + .7 * p + .25 * nz - .45 * smooth(-.6, -1.1, f)) * np.maximum(back, smooth(.8, 1.4, x) * smooth(1.05, .55, f - .4 * nz)) * smooth(-.45, .1, nz + .3 * no - .25 * nf + .3))      # shoulders and the hump
    m = np.maximum(m, smooth(6.3, 6.9, z + 1.1 * p) * smooth(-.75, -1.2, f) * smooth(1.6, .8, x))      # down the back
    line = 3.02 + (4.75 - z) * .62; m = np.maximum(m, arm * smooth(5.05, 4.75, z + .3 * p) * smooth(3.45, 3.8, z + .3 * p) * smooth(-.25, .35, no * .8 + nz * .6 - .35 * nf + .25 * p) * (x > 2.4))      # forearm
    hip = smooth(4.95, 4.6, z + .2 * p) * smooth(3.45, 4.05, z + .5 * p) * (x < 2.2); m = np.maximum(m, hip * np.maximum(smooth(.95, 1.35, x), smooth(.1, -.4, f) * .62) * smooth(.42, .62, p + .30 * smooth(.9, 1.5, x) + .05))
    m = np.maximum(m, smooth(4.25, 4.05, z) * smooth(3.45, 3.6, z) * smooth(.50, .25, x) * .8)      # the cloth of moss between the legs
    m = np.maximum(m, smooth(3.2, 2.95, z + .4 * p) * smooth(2.35, 2.6, z + .4 * p) * (x < 2.9) * smooth(.12, .3, p + .25 * nf + .15))      # knees
    foot = (z < 1.5) * (x < 3.6) * smooth(.66, .8, noise(v * 2.1 + 40)) * smooth(-.1, .5, nz) * .55; m = np.maximum(m, foot); return m
def drips(c, v, n, m, count, long, thick):
    w = np.clip(m - .25, 0, 1); i = RNG.choice(len(v), count, p=w / w.sum()); low = np.array([0, 0, -1.])
    for q in i:
        p, k = v[q].copy(), n[q]; nz = k[2]; L = long * RNG.uniform(.4, 1.) * (1.35 if nz < .25 else .8) * (1.5 if RNG.random() < .1 else 1); r = thick * RNG.uniform(.6, 1.3); s = 12; P = [p - k * r * .2]; d = low - k * (low @ k); d = d / (np.linalg.norm(d) + 1e-6)
        for a in range(1, s): u = a / s; e = d * (1 - u ** 1.4) + low * u ** 1.4 + k * .55 * (1 - u) ** 2 + RNG.normal(size=3) * .13; P.append(P[-1] + e / np.linalg.norm(e) * L / s)
        P = np.array(P); P[:, 2] = np.maximum(P[:, 2], .02); c.strand(P, r * np.interp(np.linspace(0, 1, s), [0, .25, .6, 1], [.8, 1, .62, .10]), 0)
def near(v, p): return ((v - p) ** 2).sum(1).argmin()
def lathe(prof, seg=40): t = np.linspace(0, 2 * np.pi, seg, endpoint=False); v = np.concatenate([np.stack([r * np.cos(t), r * np.sin(t), np.full(seg, z)], 1) for r, z in prof]); a = np.arange(seg); b = (a + 1) % seg; f = []; [f.extend([np.stack([a + k * seg, b + k * seg, b + k * seg + seg], 1), np.stack([a + k * seg, b + k * seg + seg, a + k * seg + seg], 1)]) for k in range(len(prof) - 1)]; uv = np.concatenate([np.stack([t / 6.2832, np.full(seg, k / (len(prof) - 1))], 1) for k in range(len(prof))]); return v, np.concatenate(f), uv
def mushroom(R, H, base, tilt, sd):
    """cap (blue, spotted), gills (lit), stem (lit)"""
    r = np.random.default_rng(sd); t = np.linspace(0, np.pi / 2, 16); cap = [(max(.001, R * np.sin(a)), H + R * .60 * np.cos(a) ** .9 - .10 * R * (a / 1.57) ** 6) for a in t] + [(R * 1.0, H - .15 * R), (R * .95, H - .16 * R)]; g = [(R * .95, H - .16 * R), (R * .7, H - .06 * R), (R * .4, H - .01 * R), (R * .16, H - .01 * R)]; stem = [(R * .40, -.12), (R * .32, 0), (R * .24, H * .3), (R * .20, H * .65), (R * .23, H * .94), (R * .30, H)]; out = []
    up = np.array([tilt[0], tilt[1], 1.]); up /= np.linalg.norm(up); X = np.cross([0, 1, 0], up); X /= np.linalg.norm(X); M = np.stack([X, np.cross(up, X), up], 1); bend = np.array([r.normal(), r.normal(), 0]) * .10
    for name, prof, seg in (('cap', cap, 48), ('gills', g, 96), ('stem', stem, 24)):
        v, f, uv = lathe(prof, seg)
        if name == 'cap': f = f[:, ::-1]; v[:, 2] += (noise(v / R * 1.4 + sd) - .5) * .12 * R; uv = np.stack([v[:, 0] / R * .5 + .5, v[:, 1] / R * .5 + .5], 1)
        if name == 'gills': f = f; v[:, 2] += np.where(np.arange(len(v)) % 2, .035 * R, 0) * (np.hypot(v[:, 0], v[:, 1]) < .93 * R)
        v = v + bend * (np.clip(v[:, 2:3] / H, 0, 1) ** 2 - 1) * H; out.append((name, v @ M.T + base, f, uv))
    return out
def spots(): # x, z in the front picture (or side for the arm), size: clusters as in the pictures; mirrored
    l = []
    for x, y, z, R in ((2.12, -.3, 6.95, .42), (1.72, -.3, 6.85, .22), (2.52, -.2, 6.72, .25), (2.05, -.42, 6.58, .20), (2.62, -.28, 6.42, .13), (2.34, -.35, 6.45, .12), (1.82, -.3, 6.50, .10), (1.0, 1.35, 7.0, .34), (.70, 1.55, 6.75, .22), (1.28, 1.5, 6.65, .19), (.92, 1.65, 6.45, .15), (1.15, 1.7, 6.35, .10),
                       (3.45, .30, 4.85, .13), (3.62, .35, 4.62, .25), (3.35, .05, 4.62, .14), (3.80, .62, 4.55, .12), (4.02, .35, 4.05, .16), (3.95, -.02, 3.95, .16), (4.22, .55, 3.70, .15), (3.75, .95, 4.3, .17), (3.98, 1.0, 3.95, .14),
                       (1.98, -.72, 2.95, .25), (1.70, -.78, 2.72, .20), (2.18, -.62, 2.68, .20), (1.98, -.88, 2.5, .13), (1.66, -.82, 2.48, .12), (2.3, -.45, 2.45, .1)): l += [((x, y, z), R), ((-x, y, z), R * .97)]
    return l
if __name__ == '__main__':
    T = np.load(sys.argv[1]); H = np.load(sys.argv[2]); h, blades, out = float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; t = time.time(); v, n = T['v'], T['n']; m = where(v, n); hv, hn = H['v'], H['n']; ax = np.abs(hv[:, 0])
    crown = smooth(7.93, 8.0, hv[:, 2]) * (ax < .30) * (hv[:, 1] > -1.62) * (hv[:, 2] < 8.32) * smooth(-.1, .3, hn[:, 2] - hn[:, 1] * .4); horn = (ax > .62) * smooth(7.9, 8.0, hv[:, 2]) * smooth(.15, .6, hn[:, 2]) * smooth(.62, .74, noise(hv * 2.3 + 9)) * (hv[:, 2] < 8.45); beard = (hv[:, 2] < 7.2) * (hv[:, 1] < -1.2) * smooth(.68, .78, noise(hv * 3.1 + 70)) * .5
    c = Clay(); drips(c, v, n, m, 5200, .50, .095); edge = np.where((m > .2) & (n[:, 2] < .45), np.exp(-((m - .5) / .2) ** 2) + .15, 0) + .25; drips(c, v, n, edge, 620, 1.0, .062); drips(c, hv, hn, np.maximum(crown, horn * .7), 420, .17, .042); drips(c, hv, hn, beard, 130, .34, .028)
    low = (ax > 1.0) * smooth(-.2, -.7, hn[:, 2]) * (hv[:, 2] > 7.7) * smooth(.45, .6, noise(hv * 3 + 3)); drips(c, hv, hn, low, 60, .50, .026); print(c.count, 'tongues')
    g = skin(c, h, .02, cut=lambda D, lo, h: np.maximum(D, -(lo[2] + np.arange(D.shape[2]) * h)[None, None], out=D)); f = g['f']; w = normals(g['v'], f); b = noise(g['v'] / .055) * .6 + noise(g['v'] / .025) * .4; g['v'] = g['v'] + w * ((b - .45) * .05)[:, None]; g['n'] = normals(g['v'], f); g['h'] = b; print('moss %.0fs' % (time.time() - t), len(g['v'])); np.savez(out + '/reu.npz', **g)
    # blades
    V, N, G_near = g['v'], g['n'], g['near']; A = np.linalg.norm(np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]), axis=1) * (g['far'][f].mean(1) < .72); q = RNG.choice(len(f), blades, p=A / A.sum()); W = RNG.dirichlet((1, 1, 1), blades); P = (V[f[q]] * W[..., None]).sum(1); K = (N[f[q]] * W[..., None]).sum(1); K /= np.linalg.norm(K, axis=1, keepdims=True); d = K * RNG.uniform(.35, 1., (blades, 1)) + np.array([0, 0, -.75]) + RNG.normal(size=(blades, 3)) * .28; d /= np.linalg.norm(d, axis=1, keepdims=True); S = np.cross(d, RNG.normal(size=(blades, 3))); S /= np.linalg.norm(S, axis=1, keepdims=True); L = RNG.uniform(.022, .062, (blades, 1)) * np.where(RNG.random((blades, 1)) < .08, 1.6, 1); r = .0034 * RNG.uniform(.7, 1.5, (blades, 1)); mid = P + d * L * .55; tip = P + d * L + np.array([0, 0, -.25]) * L
    bv = np.stack([P - S * r, P + S * r, mid - S * r * .8, mid + S * r * .8, tip], 1).reshape(-1, 3); a = np.arange(blades)[:, None] * 5; bf = np.concatenate([a + [0, 1, 3], a + [0, 3, 2], a + [2, 3, 4]]); al = np.tile([0, 0, .55, .55, 1.], blades); tone = np.repeat(RNG.random(blades), 5); np.savez(out + '/la.npz', v=bv.astype('f4'), f=bf.astype('i4'), n=np.repeat(K, 5, 0).astype('f4'), uv=np.stack([np.tile([0, 1, .1, .9, .5], blades), al], 1).astype('f4'), h=al.astype('f4'), luck=tone.astype('f4'), near=np.repeat((G_near[f[q]] * W).sum(1), 5).astype('f4'))
    parts = {k: ([], [], [], 0) for k in ('cap', 'gills', 'stem', 'tooth')}; count = {k: 0 for k in parts}; WHO = {k: [] for k in parts}; BASE = []
    def put(k, vv, ff, uu): parts[k][0].append(vv); parts[k][1].append(ff + count[k]); parts[k][2].append(uu); count[k] += len(vv); WHO[k].append(np.full(len(vv), len(BASE) - 1))
    allv = np.concatenate([V[::3], v[::4]]); alln = np.concatenate([N[::3], n[::4]])
    L_ = spots(); [L_.append(((s * x, y, z), R)) for s in (-1, 1) for x, y, z, R in ((.42, -1.42, 8.2, .15), (.30, -1.50, 8.12, .07), (.54, -1.36, 8.2, .06), (1.45, .15, 8.2, .08))]; allv = np.concatenate([allv, hv[::3]]); alln = np.concatenate([alln, hn[::3]])
    for j, (p, R) in enumerate(L_):
        i = near(allv, np.array(p))
        if p[1] < 0 and p[2] < 7.5 or abs(p[0]) > 2.0 and p[2] > 6.3:
            c_ = (np.abs(allv[:, 0] - p[0]) < .10) & (np.abs(allv[:, 2] - p[2]) < .10); i = np.flatnonzero(c_)[allv[c_, 1].argmin()] if c_.any() else i
        b_, k = allv[i], alln[i]; tl = np.array([k[0] * .30, min(k[1], .3) * .30]); Hh = R * RNG.uniform(1.10, 1.40); b_ = b_ + k * [.05, .10, 0] + (k * .10 if p[1] > .3 else 0)
        BASE.append(b_)
        for name, vv, ff, uu in mushroom(R, Hh, b_ - k * .03, tl, j): put(name, vv, ff, uu)
        for e in range(2 if R > .15 else 1):      # little ones at the foot
            q_ = b_ + RNG.normal(size=3) * R * [.9, .9, .4]; i2 = near(allv, q_); r2 = R * RNG.uniform(.2, .34)
            BASE.append(allv[i2])
            for name, vv, ff, uu in mushroom(r2, r2 * 1.5, allv[i2], tl + RNG.normal(size=2) * .2, j * 9 + e): put(name, vv, ff, uu)
    for s, z, fz, xs in ((1, 7.335, -1, np.linspace(-.17, .17, 8)), (-1, 6.995, 1, np.linspace(-.17, .17, 8))):      # teeth
        for i, x in enumerate(xs):
            big = i in (1, 6); l = (.115 if big else .062) * RNG.uniform(.85, 1.1); r = .023 if not big else .026; vv, ff, uu = lathe([(r, -.03), (r * 1.05, .2 * l), (r * .8, .6 * l), (r * .35 if not big else r * .3, .93 * l), (.001, l)], 14); vv[:, 1] *= .8; vv[:, 2] *= fz; ff = ff if fz > 0 else ff[:, ::-1]; put('tooth', vv + [x, -1.60 + 1.3 * x * x, z - .10 * (abs(x) / .17) ** 2 * s * .5], ff, uu)
    for k, (a_, b_, u_, _) in parts.items(): vv, ff = np.concatenate(a_), np.concatenate(b_); np.savez(out + '/%s.npz' % k, v=vv, f=ff, uv=np.concatenate(u_), who=np.concatenate(WHO[k]), base=np.array(BASE), n=normals(vv, ff)); print(k, len(vv))
    print('all %.0fs' % (time.time() - t))
