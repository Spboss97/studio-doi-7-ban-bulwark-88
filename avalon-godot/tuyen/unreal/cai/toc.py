"""Cai anew, step 3: brown hair, strand by strand, with brows and a scalp shade.   python toc.py WORK_DIR   -> toc.npz (P strands x points x 3, R widths)"""
import sys; from vai import *
D = sys.argv[1]; Q = np.load(D + '/than.npz'); sd = np.load(D + '/than_d.npy'); rng = np.random.default_rng(11); smd = gaussian_filter(sd, .8); gr = [gaussian_filter(sd, 1.6, order=[int(i == a) for i in range(3)]) for a in range(3)]; grad = lambda p: unit(np.stack([at(g, p) for g in gr], -1))
pick = [i for i, m in enumerate(Q['mats']) if m in ('2_SkinHead', '1_SkinFace', '2_SkinNeck')]
def roots(n, mask, dens=None):
    V, N, F, o = [], [], [], 0
    for i in pick: V.append(Q['V%d' % i]); N.append(Q['N%d' % i]); F.append(Q['I%d' % i] + o); o += len(V[-1])
    V, N, F = map(np.concatenate, (V, N, F)); t = V[F]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); k = rng.choice(len(F), n * 14, p=a / a.sum()); u = rng.random((n * 14, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); w = np.c_[1 - u.sum(1), u]; p = (t[k] * w[..., None]).sum(1); m = unit((N[F[k]] * w[..., None]).sum(1)); ok = rng.random(len(p)) < mask(p, m); return p[ok][:n], m[ok][:n]
C = np.array([0., .015, 1.70]); ph = lambda p: np.degrees(np.abs(np.arctan2(p[:, 0], -(p[:, 1] - .015))))      # 0 in front, 180 behind
def scalp(p, m):      # the line of the hair round the head; soft at the edge
    a = ph(p); z = np.interp(a, [0, 18, 34, 48, 62, 76, 86, 97, 112, 128, 150, 180], [1.757, 1.758, 1.768, 1.750, 1.722, 1.684, 1.690, 1.722, 1.708, 1.655, 1.618, 1.612]); ear = (np.abs(p[:, 0]) > .0715) & (p[:, 2] < 1.722) & (p[:, 1] < .048) & (a > 72); return smooth(-.004, .007, p[:, 2] - z + .002 * np.sin(a * .9) + .003 * np.sin(p[:, 0] * 410 + 1) + rng.normal(size=len(p)) * .0028) * ~ear
K = 20
def grow(p, m, L, layer, curl, seed):
    r = np.random.default_rng(seed); n = len(p); side = np.tanh((p[:, 0] - .014 + r.normal(size=n) * .004) / .006) * (1 - .75 * smooth(.035, .085, p[:, 1])); up_ = smooth(1.70, 1.79, p[:, 2]); front = smooth(.045, -.03, p[:, 1]); d = unit(m * (.55 + .5 * up_ * front)[:, None] + np.c_[side * (.55 + .3 * front), .55 + .35 * front - .2 * (1 - up_), .10 * front * up_ - .5 * (1 - up_)] + r.normal(size=(n, 3)) * .06); P = np.zeros((n, K, 3)); P[:, 0] = p - m * .001; h = L / (K - 1)
    for i in range(1, K):
        t = i / (K - 1); q = P[:, i - 1] + d * h[:, None]; near = .45 + .55 * smooth(0, .045, np.abs(p[:, 0] - .014) + .05 * smooth(.04, .08, p[:, 1])); far = np.minimum(t * 5, 1) * (layer * near + .006 * smooth(1.66, 1.58, q[:, 2])); s = at(smd, q); g = grad(q); push = np.maximum(far - s, 0); q = q + g * push[:, None]
        q[:, 0] += np.where(q[:, 1] < -.045, side * .0022, 0) * (q[:, 2] < 1.745); q[:, 1] += np.where((q[:, 1] < -.035) & (q[:, 2] < 1.745), .0020, 0)      # off the brow and the eyes
        v = unit(q - P[:, i - 1]); P[:, i] = P[:, i - 1] + v * h[:, None]; d = unit(v * .80 + np.array([0, .02, -1.]) * (.13 + .22 * t) - g * .09 * (s > far + .006)[:, None])
    return P
def wave(P, L, amp, f, phase, ax): t = np.linspace(0, 1, K); T = unit(np.gradient(P, axis=1)); X = unit(np.cross(T, ax[:, None])); Y = np.cross(T, X); s = np.cumsum(np.r_[0, np.full(K - 1, 1 / (K - 1))]); w = 2 * np.pi * (f * L / .2)[:, None] * t + phase[:, None]; a = amp[:, None] * smooth(.08, .7, t); return P + X * (np.sin(w) * a)[..., None] + Y * (np.cos(w * .9) * a * .5)[..., None]
length = lambda p, r: np.interp(p[:, 2], [1.60, 1.66, 1.72, 1.78], [.075, .125, .185, .225]) * r
nc = 620; cp, cm = roots(nc, scalp); lay = rng.uniform(.003, .0125, nc) * (.5 + .5 * smooth(1.62, 1.74, cp[:, 2])); cl = length(cp, rng.uniform(.84, 1.10, nc)); G = grow(cp, cm, cl, lay, 0, 1); G = wave(G, cl, rng.uniform(.006, .0125, nc), rng.uniform(1.0, 1.6, nc), rng.uniform(0, 6.3, nc), unit(rng.normal(size=(nc, 3))))
n = 26000; p, m = roots(n, scalp); d, k = cKDTree(cp + np.c_[np.sign(cp[:, 0] - .014) * .03 * (cp[:, 1] < .04), cp[:, 0] * 0, cp[:, 0] * 0]).query(p + np.c_[np.sign(p[:, 0] - .014) * .03 * (p[:, 1] < .04), p[:, 0] * 0, p[:, 0] * 0], k=3); w = 1 / (d + .001) ** 2; w /= w.sum(1, keepdims=True)
L = cl[k[:, 0]] * rng.uniform(.80, 1.03, n); own = grow(p, m, L, lay[k[:, 0]] * rng.uniform(.75, 1.2, n), 0, 2); t = np.linspace(0, 1, K)[None, :, None]; off = (p - cp[k[:, 0]])[:, None]; g0 = G[k[:, 0]]; tuft = g0 + off * (1 - .72 * smooth(0, .9, t)) + rng.normal(size=(n, 1, 3)) * .0016 * t
c = smooth(.05, .75, t) * .92; P = own * (1 - c) + tuft * c; P += rng.normal(size=(n, 1, 3)) * .0009 * t; loose = rng.random(n) < .035; P[loose] = wave(P[loose], L[loose], rng.uniform(.004, .012, loose.sum()), rng.uniform(1, 2, loose.sum()), rng.uniform(0, 6, loose.sum()), unit(rng.normal(size=(loose.sum(), 3))))
q = P[:, 1:].reshape(-1, 3); s = at(sd, q); q += grad(q) * np.maximum(.0022 - s, 0)[:, None]; P[:, 1:] = q.reshape(n, K - 1, 3); R = np.interp(np.linspace(0, 1, K), [0, .15, .7, 1], [.8, 1, .85, .15])[None] * rng.uniform(.8, 1.15, (n, 1))
# brows: short hairs along two arches over the eyes
B = []
for g in (1, -1):
    m_ = 420; u = rng.random(m_) ** .9; x = -.0035 + g * (.013 + .040 * u); z = 1.7038 + .0065 * np.sin(np.clip(u * 1.15, 0, 1) * np.pi * .80) - .0045 * u ** 3 + rng.normal(size=m_) * .0017 * (1.15 - .8 * u); a = np.c_[x, np.full(m_, -.13), z]
    tr = BVHTree.FromPolygons(Q['V%d' % pick[-1]].tolist(), Q['I%d' % pick[-1]].tolist()) if Q['mats'][pick[-1]] == '1_SkinFace' else BVHTree.FromPolygons(Q['V%d' % [i for i in pick if Q['mats'][i] == '1_SkinFace'][0]].tolist(), Q['I%d' % [i for i in pick if Q['mats'][i] == '1_SkinFace'][0]].tolist())
    for i in range(m_):
        h = tr.ray_cast(a[i].tolist(), (0, 1, 0), .2)
        if h[0] is None: continue
        o, no = np.array(h[0]), np.array(h[1]); no *= -np.sign(no[1]) or 1; dr = unit(np.array([g * (.45 + .6 * u[i]), 0, .9 * (1 - u[i]) ** 1.3 - .22 * u[i]]) + rng.normal(size=3) * .16); dr = unit(dr - no * (dr @ no) + no * .22); l = rng.uniform(.006, .0095); tt = np.linspace(0, 1, 6)[:, None]; B.append(o - no * .0003 + dr * l * tt - no * l * .20 * tt ** 2)
B = np.array(B); np.savez_compressed(D + '/toc.npz', P=P.astype('f4'), R=R.astype('f4'), B=B.astype('f4'), clump=k[:, 0]); print(len(P), 'strands', len(B), 'brow hairs', P[..., 2].min(), P[..., 1].min())
