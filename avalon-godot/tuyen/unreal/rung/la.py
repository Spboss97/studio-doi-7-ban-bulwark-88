"""Real autumn leaves, photographed one by one (ambientCG LeafSet007 008 011 012 015 021 024 027, CC0), cut out and laid
1. each into a cell of its own, stem down, tip up -> La/T_LaRoi_C (colour + cut-out), La/T_LaRoi_N, Nguon/la.json (how wide each is, so that a card can hug it): loose leaves, bushes
2. over the green leaves of the engine's own tree (its picture La/goc_C.tga, taken out by dung_rung.leaf_out) -> La/T_LaCay_C, La/T_LaCay_N.
Run with the engine's python, numpy, scipy, Pillow in py/."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/py')
import numpy as np
from PIL import Image
from scipy.ndimage import label, map_coordinates, distance_transform_edt, find_objects
Image.MAX_IMAGE_PIXELS = None; OUT = HERE + '/La'; os.makedirs(OUT, exist_ok=True); load = lambda f, m: np.asarray(Image.open(f).convert(m)).astype('f4') / 255.
def axis(m):      # a cut-out leaf (mask in its picture) -> stem end, unit way to the tip, length, widest half, how much of the length is bare stem
    y, x = np.nonzero(m); p = np.stack([x, y], 1).astype(float); c = p.mean(0); u = np.linalg.eigh(np.cov((p - c).T))[1][:, 1]; t = (p - c) @ u; s = (p - c) @ np.array([-u[1], u[0]]); lo, hi = t.min(), t.max(); k = 60; b = np.clip(((t - lo) / (hi - lo) * k).astype(int), 0, k - 1); w = np.array([np.ptp(s[b == i]) if (b == i).any() else 0. for i in range(k)])
    if w[-8:].mean() < w[:8].mean(): u, t, s, w = -u, -t, -s, w[::-1]; lo, hi = t.min(), t.max()
    bare = int(np.argmax(w > .16 * w.max())) / k; return c + u * lo + np.array([-u[1], u[0]]) * np.median(s), u, hi - lo, w.max() / 2, bare
def leaves(n, most=99):
    d = HERE + '/Tai/la/LeafSet%s/' % n; a = load(d + 'Opacity.jpg', 'L'); a = np.where(a > .12, a, 0); l, k = label(a > .5); size = np.bincount(l.ravel()); r = []
    for i, box in enumerate(find_objects(l), 1):
        if size[i] < 2e-3 * a.size: continue
        m = np.zeros(a.shape, bool); m[box] = l[box] == i; r.append((box[0].start // 300, box[1].start, axis(m), np.where(distance_transform_edt(~m[box[0], :]) < 3, 1, 0) if 0 else (box, i)))
    r = sorted(r, key=lambda q: q[:2])[:most]; c, no = load(d + 'Color.jpg', 'RGB'), load(d + 'NormalDX.jpg', 'RGB') * 2 - 1; ix = distance_transform_edt(a < .6, return_distances=False, return_indices=True); c = c[ix[0], ix[1]]
    return [(c, a * (distance_transform_edt(l != i) < 4), no, ax) for _, _, ax, (_, i) in r]
def lay(leaf, X, Y, base, way, length, half):      # the leaf over a picture's points X, Y: its stem at base, its tip along way
    c, a, no, (o, u, L, w, bare) = leaf; o = o + u * L * max(bare - .22, 0); L = L * (1 - max(bare - .22, 0)); v = np.array([-u[1], u[0]]); e = np.array([-way[1], way[0]]); dx, dy = X - base[0], Y - base[1]; t = (dx * way[0] + dy * way[1]) / length * L; s = (dx * e[0] + dy * e[1]) / half * w; q = [o[1] + t * u[1] + s * v[1], o[0] + t * u[0] + s * v[0]]; g = lambda p: map_coordinates(p, q, order=1, mode='constant'); near = lambda p: map_coordinates(p, q, order=1, mode='nearest')
    C = np.stack([near(c[..., i]) for i in range(3)], -1); n = np.stack([g(no[..., i]) for i in range(2)], -1); nt, ns = n[..., 0] * u[0] + n[..., 1] * u[1], n[..., 0] * v[0] + n[..., 1] * v[1]; return C, g(a), np.stack([nt * way[0] + ns * e[0], nt * way[1] + ns * e[1]], -1)
def save(name, C, A, N, small=False):
    ix = distance_transform_edt(A < .45, return_distances=False, return_indices=True); C = C[ix[0], ix[1]]; N = np.where(A[..., None] < .45, 0, N); z = np.sqrt(np.clip(1 - (N ** 2).sum(-1), 0, 1)); q = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype('u1'); Image.fromarray(np.dstack([q(C), q(A)])).save(OUT + '/%s_C.png' % name); Image.fromarray(np.dstack([q(N * .5 + .5), q(z * .5 + .5)])).save(OUT + '/%s_N.png' % name); print(name, C.shape, 'covered %.2f' % (A > .5).mean())
SETS = (('elm', '007', 6), ('brown', '008', 6), ('horn', '011', 6), ('oak', '012', 8), ('beech', '015', 3), ('maple', '021', 8), ('red', '027', 9), ('green', '024', 9)); got = {k: leaves(n, m) for k, n, m in SETS}; print({k: len(v) for k, v in got.items()})
G, S = 8, 512; C, A, N = np.zeros((G * S, G * S, 3), 'f4'), np.zeros((G * S, G * S), 'f4'), np.zeros((G * S, G * S, 2), 'f4'); book = {}; k = 0
for name, l in got.items():
    for q in l:
        i, j = divmod(k, G); y, x = np.mgrid[0:S, 0:S].astype(float); L, w, bare = q[3][2], q[3][3], q[3][4]; L = L * (1 - max(bare - .22, 0)); f = S * .95 / max(L, 2 * w); c, a, n = lay(q, x, y, (S / 2, S / 2 + L * f / 2), (0., -1.), L * f, w * f); s = (slice(i * S, i * S + S), slice(j * S, j * S + S)); C[s], A[s], N[s] = c, a, n; K = 6; m = a > .3
        rows = np.nonzero(m.any(1))[0]; e = np.linspace(rows[0], rows[-1] + 1, K); X = []
        for r in range(K): p = m[int(max(e[max(r - 1, 0)], 0)):int(e[min(r + 1, K - 1)]) + 1].any(0).nonzero()[0]; X.append([float((j * S + p[0] - 2) / (G * S)), float((j * S + p[-1] + 3) / (G * S)), float((i * S + e[r]) / (G * S))])
        book.setdefault(name, []).append(dict(mid=float((j + .5) / G), rows=X)); k += 1
save('T_LaRoi', C, A, N); json.dump(book, open(HERE + '/Nguon/la.json', 'w')); print(k, 'leaves')
f = OUT + '/goc_C.tga'
if os.path.exists(f):
    a = np.asarray(Image.open(f).resize((2048, 2048), Image.LANCZOS)).astype('f4') / 255.; C, A, N = a[..., :3].copy() * [.9, .62, .25], a[..., 3].copy(), np.zeros((2048, 2048, 2), 'f4'); l, _ = label(a[..., 3] > .5); size = np.bincount(l.ravel()); use = [got['elm'][0], got['brown'][3], got['elm'][2], got['brown'][4], got['elm'][4], got['brown'][5], got['elm'][5], got['brown'][2], got['elm'][1], got['brown'][3]]; n = 0
    for i, box in enumerate(find_objects(l), 1):
        if size[i] < 4000: continue
        m = l[box] == i; o, u, L, w, bare = axis(m); y0, x0 = box[0].start, box[1].start; g = (slice(max(y0 - 6, 0), min(box[0].stop + 6, 2048)), slice(max(x0 - 6, 0), min(box[1].stop + 6, 2048))); y, x = np.mgrid[g].astype(float); c, al, no = lay(use[n % len(use)], x - x0, y - y0, o, u, L, w * 1.0); mine = distance_transform_edt(l[g] != i) < 6; A[g] = np.where(l[g] == i, 0, A[g]); A[g] = np.where(mine, np.maximum(al, 0), A[g]); C[g] = np.where(mine[..., None], c, C[g]); N[g] = np.where(mine[..., None], no, N[g]); n += 1
    save('T_LaCay', C, A, N); print(n, 'leaves of the tree changed')
