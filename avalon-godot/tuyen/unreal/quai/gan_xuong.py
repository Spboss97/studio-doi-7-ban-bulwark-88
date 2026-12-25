"""The bones and moves of the game's creature put into the body built by dung_hinh.py.  python gan_xuong.py RAW_DIR GLB_DIR OUT_DIR soi-0 ...
Every point takes the weights of the old skin nearest to it that faces the same way; then they are evened out over the new skin."""
import json, os, struct, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy import sparse
raw, src, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
KIND = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
for who in sys.argv[4:]:
    q = json.load(open('%s/%s-xuong.json' % (raw, who))); d = open('%s/%s.raw' % (raw, who), 'rb').read(); g = lambda k, t, w: np.frombuffer(d[q['at'][k][0]:sum(q['at'][k])], t).reshape(-1, w)
    G = open('%s/%s.glb' % (src, who), 'rb').read(); nj = struct.unpack('<I', G[12:16])[0]; J = json.loads(G[20:20 + nj]); blob = bytearray(G[28 + nj:]); J['asset'] = dict(version='2.0'); acc, views = J['accessors'], J['bufferViews']; prim = J['meshes'][0]['primitives'][0]; at = prim['attributes']
    def get(k): a = acc[k]; o = views[a['bufferView']]['byteOffset']; return np.frombuffer(bytes(blob[o:o + a['count'] * WIDE[a['type']] * np.dtype(KIND[a['componentType']]).itemsize]), KIND[a['componentType']]).reshape(a['count'], -1)
    def put(a, comp, typ, target=None, **more):
        blob.extend(b'\0' * (-len(blob) % 4)); b = a.tobytes(); v = dict(buffer=0, byteOffset=len(blob), byteLength=len(b)); v.update({} if target is None else dict(target=target)); views.append(v); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=a.size if typ == 'SCALAR' else len(a), type=typ, **more)); blob.extend(b); return len(acc) - 1
    V = (get(at['POSITION']) * q['big'] + np.array(q['mid'])).astype('<f4'); N = get(at['NORMAL']); F = get(prim['indices']).reshape(-1, 3).astype(int); nb = len(q['bones'])
    v0, n0, b0, w0 = g('v', '<f4', 3), g('n', '<f4', 3), g('b', '<i4', 8), g('w', '<f4', 8); w0 = w0 / np.maximum(w0.sum(1, keepdims=True), 1e-6); n0 = n0 / np.maximum(np.linalg.norm(n0, axis=1, keepdims=True), 1e-6)
    old = sparse.csr_matrix((w0.ravel(), (np.repeat(np.arange(len(v0)), 8), b0.ravel())), (len(v0), nb))
    _, one, back = np.unique(np.round(V, 5), axis=0, return_index=True, return_inverse=True); back = back.reshape(-1); P, PN = V[one], N[one]      # points doubled along the seams of the picture are one point here
    dist, near = cKDTree(v0).query(P, k=24, workers=-1); face = np.einsum('nkj,nj->nk', n0[near], PN); s = np.maximum(dist[:, :1], .004 * q['big']) * 1.6; k = np.exp(-(dist / s) ** 2) * np.clip(face + .25, .04, 1); k /= k.sum(1, keepdims=True)
    W = sparse.csr_matrix((k.ravel(), (np.repeat(np.arange(len(P)), 24), near.ravel())), (len(P), len(v0))) @ old
    f = back[F]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = sparse.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P), len(P))); A.data[:] = 1; A = sparse.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    W = W.toarray().astype('f4')
    for _ in range(12): W = .5 * W + .5 * (A @ W)
    B4 = np.argsort(-W, 1)[:, :4]; W4 = np.take_along_axis(W, B4, 1); lost = 1 - W4.sum(1); W4 /= W4.sum(1, keepdims=True); B4 = np.where(W4 > 1e-4, B4, 0); W4 = np.where(W4 > 1e-4, W4, 0); W4 /= W4.sum(1, keepdims=True)
    a = acc[at['POSITION']]; o = views[a['bufferView']]['byteOffset']; blob[o:o + V.nbytes] = V.tobytes(); a['min'], a['max'] = V.min(0).tolist(), V.max(0).tolist()
    at['JOINTS_0'] = put(B4[back].astype('<u2'), 5123, 'VEC4', 34962); at['WEIGHTS_0'] = put(W4[back].astype('<f4'), 5126, 'VEC4', 34962)
    off = np.array(q['off']); glob = np.zeros((nb, 3)); J['nodes'] = [dict(name=b, translation=[float(x) for x in off[i]]) for i, b in enumerate(q['bones'])]; roots = []
    for i, p in enumerate(q['parents']): glob[i] = off[i] + (glob[p] if p >= 0 else 0); (J['nodes'][p].setdefault('children', []) if p >= 0 else roots).append(i)
    assert len(roots) == 1, roots; ib = np.tile(np.eye(4, dtype='<f4'), (nb, 1, 1)); ib[:, 3, :3] = -glob; name = who.replace('-', '_'); J['nodes'].append(dict(name=name, mesh=0, skin=0)); J['meshes'][0]['name'] = name; J['materials'][0]['name'] = 'M_' + name
    J['skins'] = [dict(joints=list(range(nb)), skeleton=roots[0], inverseBindMatrices=put(ib.reshape(-1, 16), 5126, 'MAT4'))]; J['scenes'] = [dict(nodes=roots + [nb])]; J['animations'] = []; low = 0
    for m, (steps, long, _) in q['moves'].items():
        a = g('m_' + m, '<f4', 7).reshape(steps, nb, 7).copy()
        for i, b in enumerate(q['bones']):
            if b.endswith('_nua'): j = q['bones'].index(b[:-4]); r = a[:, j, :4]; r = r * np.where(r[:, 3:] < 0, -1, 1) + [0, 0, 0, 1]; a[:, i, :4] = r / np.linalg.norm(r, axis=1, keepdims=True); a[:, i, 4:] = a[:, j, 4:]      # half-way bones: half the turn of their joint
        t = np.linspace(0, long, steps).astype('<f4'); ti = put(t, 5126, 'SCALAR', min=[0.], max=[float(long)]); ch, sa = [], []
        for i in range(nb):
            r = a[:, i, :4]; r = r / np.linalg.norm(r, axis=1, keepdims=True); s = np.cumprod(np.r_[1, np.where((r[1:] * r[:-1]).sum(1) < 0, -1, 1)]); r = r * s[:, None]
            sa.append(dict(input=ti, output=put(r.astype('<f4'), 5126, 'VEC4'), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path='rotation')))
            if np.abs(a[:, i, 4:] - off[i]).max() > 1e-5: sa.append(dict(input=ti, output=put(a[:, i, 4:].astype('<f4'), 5126, 'VEC3'), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path='translation')))
        J['animations'].append(dict(name=m, channels=ch, samplers=sa))
    blob.extend(b'\0' * (-len(blob) % 4)); J['buffers'] = [dict(byteLength=len(blob))]; j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4)
    open('%s/%s.glb' % (out, name), 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))
    print(who, len(P), 'points', len(F), 'triangles; far from the old skin: median %.1f cm, 99%% %.1f cm; weight beyond four bones: worst %.2f' % (np.median(dist[:, 0]) * 100, np.percentile(dist[:, 0], 99) * 100, lost.max()), len(blob) >> 20, 'MB', list(q['moves']))
