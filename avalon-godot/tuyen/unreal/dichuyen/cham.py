"""Does anything go through anything? Every picture of a run, on the real surfaces.
godot ... XUONG=run.f32 (san.gd writes all bones), then: python cham.py cai.glb run.f32 [every] [first] [weapon]  -> for each pair, how many pictures, how deep, where the worst is
A point is through a cloth when it stands on the far side of the nearest piece of it; it is inside a limb when it is behind its skin."""
import sys, json, struct, os, numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
TY = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; CN = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
CHILD = dict(pelvis='abdomen', abdomen='abdomen2', abdomen2='chest', chest='neck', neck='head', **{s + a: s + b for s in 'lr' for a, b in [('Thigh', 'Shin'), ('Shin', 'Foot'), ('Foot', 'Toe'), ('Shldr', 'ForeArm'), ('ForeArm', 'Hand'), ('Collar', 'Shldr')]})
def load(f):
    d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); b = d[28 + n:]
    def a(i): q = j['accessors'][i]; v = j['bufferViews'][q['bufferView']]; return np.frombuffer(b, TY[q['componentType']], q['count'] * CN[q['type']], v.get('byteOffset', 0) + q.get('byteOffset', 0)).reshape(-1, CN[q['type']])
    return j, a
def pieces(f):      # name -> place, bones, weights, triangles
    j, a = load(f); sk = j['skins'][0]; nm = [j['nodes'][i]['name'] for i in sk['joints']]; ib = a(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); out = {}
    fam = np.array([n.split('_')[0] for n in nm])
    for p in j['meshes'][0]['primitives']:
        m = j['materials'][p['material']]['name']; A = p['attributes']; P, J, W, F, N = a(A['POSITION']), a(A['JOINTS_0']).astype(int), a(A['WEIGHTS_0']), a(p['indices']).reshape(-1, 3), a(A['NORMAL']); C = a(A['COLOR_0'])[:, :3].astype(float) if 'COLOR_0' in A else np.ones((len(P), 3))
        if m in ('eyewhite', 'iris', 'cornea', 'mouth', 'teeth', 'gums', 'lash', 'lip', 'brass'): continue
        if m in ('skin_limb', 'under'):      # hands, and all the rest of his body
            dom = np.array([nm[a] for a in J[np.arange(len(J)), W.argmax(1)]]); hd = np.array([n not in CHILD and n[1:4] not in ('Foo', 'Toe', 'Big') and 'pelvis' not in n and 'abdomen' not in n for n in dom]) & (np.abs(P[:, 0]) > .3)
            for k, q in (('hand', hd), ('body', ~hd)):
                if q.any(): f_ = F[q[F].all(1)]; r = np.cumsum(q) - 1; out.setdefault(k, []).append((P[q], J[q], W[q], r[f_], N[q]))
            continue
        _, w = np.unique(np.round(P, 4), axis=0, return_inverse=True); w = w.ravel(); G = w[F]; _, l = connected_components(coo_matrix((np.ones(len(G) * 2), (np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]])), shape=(w.max() + 1,) * 2), False); l = l[w]
        for c in np.unique(l):
            q = l == c
            if q.sum() < 60: continue
            s = {}
            for g in np.unique(fam): s[g] = W[q][fam[J[q]] == g].sum() / q.sum()
            top = max(s, key=s.get); lo, hi = P[q].min(0), P[q].max(0); arm = s.get('rForeArm', 0) + s.get('lForeArm', 0) + s.get('lHand', 0) + s.get('rHand', 0); blue = m == 'wool' and C[q].mean(0)[0] < C[q].mean(0)[2] * 1.2
            if m not in ('leather', 'linen', 'wool', 'skin_limb', 'skin_face', 'skin_torso'):      # the things of trang_bi.py: named by where they sit
                if q.sum() < 400 and m in ('bone', 'glow', 'feather', 'fur'): continue
                m = 'leather'
            shield = m == 'leather' and max(s.get('khien', 0), s.get('lForeArm', 0)) > .999 and hi[1] - lo[1] > .30
            k = 'shield' if shield else 'skirt_' + m if top == 'vay' else 'cape' if top == 'cape' else 'trousers' if blue else 'hand' if m == 'skin_limb' else 'bracer' if m == 'leather' and arm > .8 else 'sleeve' if m == 'linen' else 'pouch' if m == 'leather' and lo[1] > .95 and hi[1] < 1.1 and hi[0] - lo[0] < .1 else 'pads' if m == 'leather' and lo[1] > 1.3 else 'boot' if m == 'leather' and hi[1] < .6 else 'helm' if m == 'leather' and s.get('head', 0) > .9 else 'vest' if m == 'leather' and q.sum() > 15000 else 'scarf' if m == 'wool' and lo[1] > 1.4 else 'head' if m in ('skin_face', 'skin_torso') else None
            if k: f_ = F[q[F[:, 0]]]; r = np.cumsum(q) - 1; o = out.setdefault(k, []); o.append((P[q], J[q], W[q], r[f_], N[q]))
    res = {}
    for k, o in out.items(): c = np.cumsum([0] + [len(x[0]) for x in o]); res[k] = [np.concatenate([x[i] for x in o]) for i in range(3)] + [np.concatenate([x[3] + b for x, b in zip(o, c)]), np.concatenate([x[4] for x in o])]
    return nm, ib, res
#        whose points    crossed by what: a line from the bone inside him to the point on his skin; what crosses it is inside him
RAYS = [(a, b) for a in ('trousers', 'boot', 'vest', 'sleeve', 'bracer', 'hand', 'head', 'pads') for b in ('cape', 'skirt_linen', 'skirt_leather') if not (a in ('head', 'pads') and b != 'cape')] + [('skirt_linen', 'cape'), ('skirt_leather', 'cape'), ('pouch', 'cape'), ('hand', 'pouch'), ('hand', 'trousers'), ('hand', 'vest'), ('bracer', 'trousers'), ('bracer', 'pouch'), ('bracer', 'vest'), ('trousers', 'boot2'), ('sleeve', 'trousers')] + [(k, 'shield') for k in ('vest', 'skirt_leather', 'skirt_linen', 'trousers', 'cape', 'head', 'pads')] + [('body', k) for k in ('trousers', 'boot', 'vest', 'sleeve', 'skirt_leather', 'skirt_linen', 'cape')]
if __name__ == '__main__':
    import bpy; from mathutils.bvhtree import BVHTree
    glb, run = sys.argv[1:3]; every = int(sys.argv[3]) if len(sys.argv) > 3 else 3; first = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    nm, ib, S = pieces(glb); names = json.load(open(run + '.json')); at = [names.index(n) if n in names else 0 for n in nm]; M = np.fromfile(run, '<f4').reshape(-1, len(names) + 2, 3, 4); rng = np.random.default_rng(1); rest = np.linalg.inv(ib); ix = {n: i for i, n in enumerate(nm)}; pel = ix['pelvis']; sub, core, poly = {}, {}, {}
    for k, (P, J, W, F, N) in S.items():
        s = sub[k] = np.sort(rng.choice(len(P), min(len(P), 900), False)); poly[k] = F.tolist(); C = np.zeros((len(s), 3)); JC, WC = J[s].copy(), W[s].copy()
        for e, i in enumerate(s):
            b = nm[J[i][W[i].argmax()]]
            if b.startswith('vay'): C[e] = [0, P[i][1], rest[pel][2, 3]]; JC[e], WC[e] = pel, [1, 0, 0, 0]; continue
            a = rest[ix[b], :3, 3]; c = rest[ix[CHILD[b]], :3, 3] if b in CHILD else a; d = c - a; u = np.clip((P[i] - a) @ d / max(d @ d, 1e-9), 0, 1); C[e] = a + d * u
        core[k] = (C, JC, WC)
    def skin(T, P, J, W): X = np.einsum('nk,nkab->nab', W, T[J]); return np.einsum('nab,nb->na', X[:, :, :3], P) + X[:, :, 3]
    def through(T):      # -> per pair: which points, and how far the skin stands out past the cloth
        V = {k: skin(T, *v[:3]) for k, v in S.items()}; O = {k: skin(T, *core[k]) for k in core}; tr, out = {}, {}
        for a, b in RAYS:
            if a not in V or b not in V: continue
            if b not in tr: tr[b] = BVHTree.FromPolygons(V[b].tolist(), poly[b])
            o, q = O[a], V[a][sub[a]]; d = q - o; l = np.linalg.norm(d, axis=1); d = d / np.maximum(l, 1e-6)[:, None]; r = np.zeros(len(q))
            for i, (x, y, z) in enumerate(zip(o.tolist(), d.tolist(), l.tolist())):
                if z > .01: h = tr[b].ray_cast(x, y, z - .003)[3]; r[i] = z - h if h is not None else 0
            out[a, b] = r
        return V, out, tr
    def bar(T4, a, b, V, tr):      # a straight thing (scabbard, blade): how much of it lies in a limb
        p, q = (T4[:, :3] @ (e if len(np.shape(e)) else [0, e, 0]) + T4[:, 3] for e in (a, b)); d = (q - p) / np.linalg.norm(q - p); res = {}
        for k in ('trousers', 'boot', 'hand', 'bracer', 'sleeve', 'vest', 'head', 'cape', 'skirt_linen', 'skirt_leather'):
            if k not in V: continue
            t = tr.get(k) or tr.setdefault(k, BVHTree.FromPolygons(V[k].tolist(), poly[k])); u, hs, L = 0., [], np.linalg.norm(q - p)
            while u < L and len(hs) < 12:
                h = t.ray_cast((p + d * u).tolist(), d.tolist(), L - u)
                if h[3] is None: break
                u += h[3]; hs.append(u); u += .002
            res[k] = hs[-1] - hs[0] + .001 if hs else 0
        return res
    kit = sys.argv[5] if len(sys.argv) > 5 else 'kiem'      # name, whose place, from, to
    BARS = dict(kiem=[('scabbard', -2, .04, .755), ('blade', -1, .02, .715)], dao=[('blade', -1, .02, .40), ('blade left', -2, .02, .40)], riu=[('shaft', -1, -.31, .36), ('axe edge', -1, (0, .17, .145), (0, .36, .145))], thuong=[('shaft', -1, -.60, .55)], cung=[('bow', -1, -.58, -.08), ('bow up', -1, .08, .58)], gay=[('shaft', -1, -1.06, .60)])[kit]
    I = np.broadcast_to(np.eye(4)[:3], (len(nm), 3, 4)); base = through(I)[1]; tot = {}
    for f in range(first, len(M), every):
        V, out, tr = through(np.einsum('jab,jbc->jac', M[f][at], ib))
        for (a, b), r in out.items(): out[a, b] = np.where(base[a, b] > 0, 0, r)      # what already crosses as he was made is not a fault of the motion
        for k in V: r = -V[k][sub[k]][:, 1] - .01; out[k, 'GROUND'] = np.where(r > 0, r, 0)
        for nme, m4, a, b in [(n_, M[f][i_], a_, b_) for n_, i_, a_, b_ in BARS]:
            if kit == 'kiem' and nme == 'blade' and np.linalg.norm(M[f][-1][:, 3] - M[f][-2][:, 3]) < .05: continue      # it is in the scabbard
            for k, v in [q for q in bar(m4, a, b, V, tr).items() if not (nme != 'scabbard' and q[0] == 'hand')]: out[nme, k] = np.array([v])
        for k, r in out.items(): t = tot.setdefault(k, [0, 0, 0., 0, 0, 0]); n = int((r > 0).sum()); t[0] += n > len(r) * .003; t[1] += n; t[4] = max(t[4], n / len(r)); t[5] += n / len(r); (t.__setitem__(2, r.max()), t.__setitem__(3, f)) if r.max() > t[2] else None
    n = len(range(first, len(M), every)); print('%-30s %9s %8s %7s %6s  worst at' % ('whose skin <- what is in it', 'pictures', 'mean %', 'most %', 'mm'))
    for (a, b), t in sorted(tot.items(), key=lambda x: -x[1][5]):
        if t[0]: print('%-30s %4d/%4d %7.2f %7.1f %6.0f  %d' % (a + ' <- ' + b, t[0], n, 100 * t[5] / n, 100 * t[4], t[2] * 1000, t[3]))
