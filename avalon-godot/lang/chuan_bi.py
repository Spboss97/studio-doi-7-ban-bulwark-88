"""Oakheart for Godot, first step: takes the village of tuyen/unreal/lang.py (Nguon/*.glb, map.json) and writes what lang/nau.gd cooks: every mesh once, light bodies of all that has leaves, how high the land is, where nobody can walk.
python chuan_bi.py NGUON_DIR OUT_DIR"""
import json, os, struct, sys
import numpy as np
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); M = json.load(open(src + '/map.json')); R = np.random.RandomState(3); NAMES = [m['name'] for m in M['meshes']]; AT = {}
for p in M['places']: AT.setdefault(p['mesh'], []).extend(p['at'])
def read(i):
    b = open('%s/m_%d.glb' % (src, i), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]; o = []
    def a(k, t, w): q = j['accessors'][k]; v = j['bufferViews'][q['bufferView']]; return np.frombuffer(d, t, q['count'] * w, v['byteOffset']).reshape(-1, w)
    for p in j['meshes'][0]['primitives']: t = p['attributes']; o.append([j['materials'][p['material']]['name'], a(t['POSITION'], '<f4', 3), a(t['NORMAL'], '<f4', 3), a(t['COLOR_0'], 'u1', 4) / 255., a(t['TEXCOORD_0'], '<f4', 2), a(p['indices'], '<u4', 1).reshape(-1, 3)])
    return o
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def cards(s, round_):      # leaves as four points each, blades as five; round_: their light is that of the whole crown
    k, V, N, C, U, I = s; t = V[I]; c = C[I]; u = U[I]; n = len(I)
    if k == 'grass': m = n // 3; P = np.stack([t[:m, 0], t[:m, 1], t[m:2 * m, 2], t[:m, 2], t[2 * m:, 2]], 1); K = np.stack([c[:m, 0], c[:m, 1], c[m:2 * m, 2], c[:m, 2], c[2 * m:, 2]], 1); W = np.tile([[0., 0], [0, 0], [.6, 0], [.6, 0], [1, 0]], (m, 1, 1)); F = [[0, 1, 3], [0, 3, 2], [2, 3, 4]]
    elif k == 'leaf' and np.allclose(t[:n // 2, 0], t[n // 2:, 0]): m = n // 2; P = np.concatenate([t[:m], t[m:, 2:]], 1); K = np.concatenate([c[:m], c[m:, 2:]], 1); W = np.zeros((m, 4, 2)); F = [[0, 1, 2], [0, 2, 3]]
    else: m = n; P, K, W, F = t, c, np.zeros((m, 3, 2)), [[0, 1, 2]]
    fl = unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); mid = P.mean(1)
    if round_: o = mid - [0, np.percentile(mid[:, 1], 35), 0]; o = unit(o * [1, 1.2, 1]); fl = fl * np.sign((fl * o).sum(1, keepdims=True) + 1e-9); fl = unit(fl * .55 + o * .8)
    else: fl = fl * np.sign(fl[:, 1:2] + 1e-9)
    if k == 'grass': fl = unit(fl * .4 + [0, 1., 0])
    return k, P, fl, K, W, np.array(F)
def few(q, share, grow):
    k, P, N, K, W, F = q; m = max(8, int(len(P) * share)); g = R.permutation(len(P))[:m]; P = P[g]; mid = P.mean(1, keepdims=True); 
    if k == 'grass': mid = mid * [1, 0, 1]
    return k, mid + (P - mid) * grow, N[g], K[g], W[g], F
def flat(q): k, P, N, K, W, F = q; m, w = P.shape[:2]; return [k, P.reshape(-1, 3), np.repeat(N, w, 0), K.reshape(-1, 4), W.reshape(-1, 2), (F[None] + np.arange(m)[:, None, None] * w).reshape(-1, 3)]
meshes = []
def write(name, variants):
    f = open('%s/%s.raw' % (out, name), 'wb'); r = []
    for v in variants:
        l = []
        for k, V, N, C, U, I in v:
            q = dict(stuff=k, at=[])
            for a in (V.astype('<f4'), N.astype('<f4'), C.astype('<f4'), U.astype('<f4'), I[:, [0, 2, 1]].astype('<i4')): b = a.tobytes(); q['at'].append([f.tell(), len(b)]); f.write(b)
            l.append(q)
        r.append(l)
    meshes.append(dict(name=name, variants=r))
G = None; high = None; places = {}
X0, Z0, NX, NZ, CELL = -84, -99, 1930, 1730, .1; wall = np.zeros((NX, NZ), bool); top = np.full((NX // 5, NZ // 5), -99., 'f4')
def land(x, z): gx, gz = np.clip((x + 150) / .6, 0, high.shape[0] - 1.001), np.clip((140 - z) / .6, 0, high.shape[1] - 1.001); i, j = gx.astype(int), gz.astype(int); a, b = gx - i, gz - j; return (high[i, j] * (1 - a) + high[i + 1, j] * a) * (1 - b) + (high[i, j + 1] * (1 - a) + high[i + 1, j + 1] * a) * b
def points(s):      # all over a mesh, no farther than a hand from each other
    o = []
    for k, V, N, C, U, I in s:
        if k in ('leaf', 'straw', 'grass', 'coal'): continue
        t = V[I].astype(float); a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; long = np.linalg.norm(t - t[:, [1, 2, 0]], axis=2).max(1); n = np.where(long > .12, np.ceil(a / .004 + long / .06), 0).astype(int); w = np.repeat(np.arange(len(t)), n); u, v = R.rand(len(w)), R.rand(len(w)); g = u + v > 1; u[g], v[g] = 1 - u[g], 1 - v[g]; o += [t.mean(1), t[w, 0] + (t[w, 1] - t[w, 0]) * u[:, None] + (t[w, 2] - t[w, 0]) * v[:, None]]
    return np.concatenate(o)
order = sorted(range(len(NAMES)), key=lambda i: NAMES[i] != 'ground')
for i in order:
    name = NAMES[i]; s = read(i)
    if name == 'ground':
        k, V, N, C, U, I = s[0]; n1 = int(np.sum(np.abs(V[:, 0] - V[0, 0]) < 1e-4)); high = V[:, 1].reshape(-1, n1); assert abs(V[0, 0] + 150) < 1e-3 and abs(V[0, 2] - 140) < 1e-3, V[0]; c = np.floor(V[I].mean(1)[:, [0, 2]] / 41).astype(int)
        for q in np.unique(c, axis=0): g = (c == q).all(1); u, f = np.unique(I[g], return_inverse=True); nm = 'ground_%d_%d' % tuple(q); write(nm, [[[k, V[u], N[u], C[u], V[u][:, [0, 2]], f.reshape(-1, 3)]]]); places[nm] = [[1., 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]]
        continue
    leafy = [q for q in s if q[0] in ('leaf', 'grass')]
    if leafy and name[:5] != 'house':
        stiff = [q for q in s if q[0] not in ('leaf', 'grass')]; c = [cards(q, name[:4] not in ('tuft', 'leav')) for q in leafy]
        v = [[flat(q) for q in c] + stiff]
        if name[:4] == 'tuft': v.append([flat(few(q, .4, 1.25)) for q in c])
        elif name[:5] == 'leave': v.append([flat(few(q, .5, 1.3)) for q in c])
        else: v += [[flat(few(q, .34, 1.62)) for q in c] + stiff, [flat(few(q, .10, 2.7)) for q in c] + stiff]
        write(name, v)
    elif name[:5] == 'burnt': write(name, [s, s, s])
    else: write(name, [s])
    if i in AT: places[name] = AT[i]
    if i not in AT or name.startswith(('tuft', 'leaves', 'shrub', 'cobble', 'smoke', 'falling', 'embers', 'log', 'stairs')): continue
    P = points(s); roof = name.startswith(('house', 'mill', 'forge', 'stake'))
    for a in AT[i]:
        A = np.array(a).reshape(4, 3); W = P @ A[:3] + A[3]; up = W[:, 1] - land(W[:, 0], W[:, 2]); x, z = ((W[:, 0] - X0) / CELL).astype(int), ((W[:, 2] - Z0) / CELL).astype(int); g = (x >= 0) & (z >= 0) & (x < NX) & (z < NZ); b = g & (up > .35) & (up < 1.75); wall[x[b], z[b]] = True
        if roof: np.maximum.at(top, (x[g] // 5, z[g] // 5), W[g, 1])
big = wall.copy(); r = 2.8
for dx in range(-3, 4):
    for dz in range(-3, 4):
        if dx * dx + dz * dz <= r * r + .5: big[max(dx, 0):NX + min(dx, 0), max(dz, 0):NZ + min(dz, 0)] |= wall[max(-dx, 0):NX + min(-dx, 0), max(-dz, 0):NZ + min(-dz, 0)]
f = open(out + '/dat.bin', 'wb'); [f.write(a) for a in (high.astype('<f4').tobytes(), big.astype('u1').tobytes(), top.astype('<f4').tobytes())]
# soft noise in a cube that joins on to itself, with every smaller size: the grain of all stuffs
n = 128; o = np.zeros((n,) * 3, 'f4'); t = np.arange(n) / 8.
for k in range(4):
    L = 16 * 2 ** k; g = R.rand(L, L, L).astype('f4'); p = t * 2 ** k; i0 = np.floor(p).astype(int); q = p - i0; q = (q * q * (3 - 2 * q)).astype('f4')
    for ax in range(3): sh = [1, 1, 1]; sh[ax] = n; w = q.reshape(sh); g = np.take(g, i0 % L, ax) * (1 - w) + np.take(g, (i0 + 1) % L, ax) * w
    o += g * .5 ** (k + 1)
fv = open(out + '/hat.bin', 'wb')
while True:
    fv.write(o.astype('<f2').tobytes())
    if o.shape[0] == 1: break
    m = o.shape[0] // 2; o = o.reshape(m, 2, m, 2, m, 2).mean((1, 3, 5))
json.dump(dict(meshes=meshes, places=places, high=dict(x0=-150, z0=140, step=.6, nx=high.shape[0], nz=high.shape[1]), wall=dict(x0=X0, z0=Z0, nx=NX, nz=NZ, cell=CELL), **{k: M[k] for k in ('gates', 'sails', 'people', 'lamps', 'hearth', 'smoke', 'cams', 'long')}), open(out + '/oak.json', 'w'))
print(len(meshes), 'meshes; closed %.1f %%' % (100 * big.mean()))
