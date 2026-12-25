"""Cai anew, step 3: brown hair, strand by strand, with brows and a scalp shade.   python toc.py WORK_DIR   -> toc.npz (P strands x points x 3, R widths)"""
import sys; from vai import *
D = sys.argv[1]; Q = np.load(D + '/than.npz'); Q0 = np.load(D + '/than_goc.npz'); sd = np.load(D + '/than_d.npy'); rng = np.random.default_rng(11); smd = gaussian_filter(sd, .8); gr = [gaussian_filter(sd, 1.6, order=[int(i == a) for i in range(3)]) for a in range(3)]; grad = lambda p: unit(np.stack([at(g, p) for g in gr], -1))
pick = [i for i, m in enumerate(Q['mats']) if m in ('2_SkinHead', '1_SkinFace', '2_SkinNeck')]
def roots(n, mask, dens=None):      # chosen on the pattern, set on his own face
    V, N, F, o = [], [], [], 0; V0 = np.concatenate([Q0['V%d' % i] for i in pick])
    for i in pick: V.append(Q['V%d' % i]); N.append(Q['N%d' % i]); F.append(Q['I%d' % i] + o); o += len(V[-1])
    V, N, F = map(np.concatenate, (V, N, F)); t, t0 = V[F], V0[F]; a = np.linalg.norm(np.cross(t0[:, 1] - t0[:, 0], t0[:, 2] - t0[:, 0]), axis=1); k = rng.choice(len(F), n * 14, p=a / a.sum()); u = rng.random((n * 14, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); w = np.c_[1 - u.sum(1), u]; p = (t[k] * w[..., None]).sum(1); m = unit((N[F[k]] * w[..., None]).sum(1)); ok = rng.random(len(p)) < mask((t0[k] * w[..., None]).sum(1), m); return p[ok][:n], m[ok][:n]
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
bad = ((ph(P[:, 2:].reshape(-1, 3)).reshape(n, -1) < 42) & (P[:, 2:, 2] < 1.752) & (P[:, 2:, 1] < -.05)).any(1); P, R, k = P[~bad], R[~bad], k[~bad]; print(bad.sum(), 'strands off the brow')      # none lies across the forehead
# brows: full and dark, along two arches over the eyes; and their shade on the skin
from PIL import Image
tri = lambda *w: (lambda i: BVHTree.FromPolygons(np.concatenate([Q['V%d' % j] for j in i]).tolist(), np.concatenate([Q['I%d' % j] + o for j, o in zip(i, np.cumsum([0] + [len(Q['V%d' % j]) for j in i]))]).tolist()))([j for j, m in enumerate(Q['mats']) if m in w]); face, eyes = tri('1_SkinFace'), tri('5_Sclera', '5_Iris', '5_Pupil', '5_Cornea', '5_Lacrimal'); fi = list(Q['mats']).index('1_SkinFace'); FV, FI, FU = (Q['%s%d' % (c, fi)] for c in 'VIU'); im = np.asarray(Image.open(D + '/goc_7.jpg').convert('RGB')).astype(float); S = im.shape[0]; ink = np.zeros((S, S)); B = []
# the brows painted on the pattern's skin go: what lies round them closes over
from scipy.interpolate import LinearNDInterpolator; from skimage.restoration import inpaint_biharmonic
near = (FV[:, 2] > 1.66) & (FV[:, 2] < 1.76) & (FV[:, 1] < -.02); uvp = np.c_[FU[near, 0] * S, (1 - FU[near, 1]) * S]; x0, y0 = np.floor(uvp.min(0)).astype(int); x1, y1 = np.ceil(uvp.max(0)).astype(int); gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w3 = LinearNDInterpolator(uvp, FV[near])(gx, gy); ox = np.abs(w3[..., 0] + .0035); uu = np.clip((ox - .013) / .040, 0, 1); zc = 1.7038 + .0065 * np.sin(np.clip(uu * 1.15, 0, 1) * np.pi * .80) - .0045 * uu ** 3; old = (ox > .0065) & (ox < .0605) & (w3[..., 2] > zc - .0052) & (w3[..., 2] < zc + .0085); part = im[y0:y1, x0:x1]; soft_ = np.stack([gaussian_filter(np.where(old, 0, part[..., c]), 2.) / np.maximum(gaussian_filter((~old).astype(float), 2.), 1e-3) for c in range(3)], -1); low = inpaint_biharmonic(np.where(old[..., None], 0, soft_) / 255, old, channel_axis=-1) * 255; src = part - np.stack([gaussian_filter(part[..., c], 2.5) for c in range(3)], -1); hi = (w3[..., 2] > 1.728) & (w3[..., 2] < 1.750) & (ox < .035); pool = src[hi]; tile = np.roll(src, 0, 0); fine = pool[rng.integers(0, len(pool), old.shape)]; fine = np.stack([gaussian_filter(fine[..., c], .7) for c in range(3)], -1); a_ = gaussian_filter(old.astype(float), 1.2)[..., None]; im[y0:y1, x0:x1] = part * (1 - a_) + np.clip(low + fine * 1.5, 0, 255) * a_
for g in (1, -1):
    m_ = 800; u = rng.random(m_) ** .92; x = -.0035 + g * (.0115 + .0335 * u); z = 1.7148 + .0046 * np.sin(np.clip(u * 1.1, 0, 1) * np.pi * .78) - .0026 * u ** 3 + np.clip(rng.normal(size=m_), -1.7, 1.7) * .0021 * (1.15 - .80 * u); a = np.c_[x, np.full(m_, -.14), z]
    for i in range(m_):
        h = face.ray_cast(a[i].tolist(), (0, 1, 0), .2)
        if h[0] is None: continue
        o, no = np.array(h[0]), np.array(h[1]); no *= -np.sign(no[1]) or 1; dr = unit(np.array([g * (.45 + .6 * u[i]), 0, .9 * (1 - u[i]) ** 1.3 - .22 * u[i]]) + rng.normal(size=3) * .15); dr = unit(dr - no * (dr @ no) + no * .20); l = rng.uniform(.0055, .0088); tt = np.linspace(0, 1, 6)[:, None]; B.append(o - no * .0003 + dr * l * tt - no * l * .19 * tt ** 2)
        q = FV[FI[h[2]]]; e = np.linalg.lstsq(np.r_[q.T, np.ones((1, 3))], np.r_[o, 1], rcond=None)[0]; t = e @ FU[FI[h[2]]]; ink[int(np.clip((1 - t[1]) * S, 0, S - 1)), int(np.clip(t[0] * S, 0, S - 1))] += 1
B = np.array(B); ink = gaussian_filter(ink, S / 1024 * 4.5); ink = np.clip(ink / np.percentile(ink[ink > ink.max() * .1], 60), 0, 1)[..., None] * .42; Image.fromarray((im * (1 - ink) + np.array([66, 24, 17]) * ink).round().astype('u1')).save(D + '/anh_7.jpg', quality=96)
# lashes, one by one, from the very rim of the lids
E = []; iris = Q['V%d' % list(Q['mats']).index('5_Iris')]
for g in (1, -1):
    xs = np.linspace(.0125, .0440, 64); rim = []
    for x in xs:
        zz = np.arange(1.680, 1.7135, .00018); hit = []
        for z in zz: a = (-.0035 + g * x, -.14, z); f_, e_ = face.ray_cast(a, (0, 1, 0), .2), eyes.ray_cast(a, (0, 1, 0), .2); hit.append((e_[0] is not None and (f_[0] is None or e_[3] < f_[3]), f_[0]))
        op = [i for i, h in enumerate(hit) if h[0]]
        if len(op) < 4 or op[0] == 0 or op[-1] == len(hit) - 1 or hit[op[0] - 1][1] is None or hit[op[-1] + 1][1] is None: continue
        rim.append((x, *hit[op[-1] + 1][1], *hit[op[0] - 1][1]))
    rim = np.array(rim); rim = np.stack([gaussian_filter(c, 1.2, mode='nearest') for c in rim.T], -1); s0, s1 = rim[0, 0], rim[-1, 0]; print('lid', g, len(rim), rim[0].round(4), rim[-1].round(4))
    for up, cnt, lo, hi in ((1, 135, .0074, .0104), (0, 60, .0032, .0048)):
        t = np.clip((np.arange(cnt) + rng.uniform(-.4, .4, cnt)) / (cnt - 1), 0, 1); t = t if up else .12 + .88 * t; x = s0 + (s1 - s0) * t; o = np.stack([np.interp(x, rim[:, 0], rim[:, c]) for c in ((1, 2, 3) if up else (4, 5, 6))], -1); l = rng.uniform(lo, hi, cnt) * (.55 + .45 * np.sin(np.pi * np.clip(.12 + .80 * t, 0, 1)) + .15 * t); fan = g * (-.30 + 1.05 * t) + rng.normal(size=cnt) * .10; tt = np.linspace(0, 1, 8)[None, :, None]; l = l[:, None, None]
        d0 = unit(np.c_[fan * .7, np.full(cnt, -1.), np.full(cnt, -.12 if up else -.45) + rng.normal(size=cnt) * .07])[:, None]; lift = np.c_[fan * .25, np.full(cnt, .18), np.full(cnt, .95 if up else -.25)][:, None]; E.append(o[:, None] + np.array([0, -.0002, 0]) + d0 * l * tt * (1 - .28 * tt) + lift * l * .62 * tt ** 2)
E = np.concatenate(E); np.savez_compressed(D + '/toc.npz', P=P.astype('f4'), R=R.astype('f4'), B=B.astype('f4'), E=E.astype('f4'), clump=k[:, 0]); print(len(P), 'strands', len(B), 'brow hairs', len(E), 'lashes')
