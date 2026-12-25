"""The bones and moves of the game's creature put into the body built by dung_hinh.py.  python gan_xuong.py RAW_DIR GLB_DIR OUT_DIR soi-0 ...
Every point takes the weights of the old skin nearest to it that faces the same way; then they are evened out over the new skin."""
import json, os, struct, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy import sparse
raw, src, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
KIND = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
MOUTH = {'coc_dam': ('head', ('jaw', 'throat'), 'tongue')}      # those whose mouth is shut in the picture: cut open along the lips, a mouth inside, the old tongue
EYES = {'soi': ('head', (.051, 1.125, .756), .017, [.95, .5, .06, 1])}      # eyes smeared in the picture: bone, where the left one sat, size, colour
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
    W = W.toarray().astype('f4'); f = back[F]; mouth = MOUTH.get(who.rsplit('-', 1)[0]); cut = np.zeros(len(P), bool); src_of = one
    def even(f, n): e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = sparse.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); A.data[:] = 1; return sparse.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    if mouth:
        bi = q['bones'].index; hd = bi(mouth[0]); jw = [bi(x) for x in mouth[1]]; tg = [i for i, x in enumerate(q['bones']) if x.startswith(mouth[2])]; W[:, tg] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
        top = W[:, hd] + sum(W[:, i] for i, x in enumerate(q['bones']) if x == 'head_nua'); low_ = W[:, jw].sum(1); field = top - low_; A = even(f, len(P))
        for _ in range(8): field = .3 * field + .7 * (A @ field)
        side = field[f].mean(1) > 0; has = np.zeros((len(P), 2), bool); has[f[side].ravel(), 1] = True; has[f[~side].ravel(), 0] = True; cut = has.all(1) & (top + low_ > .55)
        new = np.full(len(P), -1); new[cut] = len(P) + np.arange(cut.sum()); up = side[:, None] & cut[f]; f = np.where(up, new[f], f)      # on the line the upper lip gets points of its own
        W = np.concatenate([W, W[cut]]); PF = np.concatenate([field - 1e-6, np.full(cut.sum(), 1.)]); PF[:len(P)][cut] = -1; near_ = np.concatenate([top + low_, (top + low_)[cut]]) > .55; hn = q['bones'].index('head_nua') if 'head_nua' in q['bones'] else hd
        k = near_ & (PF > 0); W[k, hd] += W[k][:, jw].sum(1); W[np.ix_(k, jw)] = 0; k = near_ & (PF <= 0); W[k, jw[0]] += W[k, hd] + (W[k, hn] if hn != hd else 0); W[k, hd] = 0; W[k, hn] = 0
        P = np.concatenate([P, P[cut]]); src_of = np.concatenate([one, one[cut]]); print('  mouth cut at', int(cut.sum()), 'points, box', P[np.where(cut)[0]].min(0).round(2), P[np.where(cut)[0]].max(0).round(2))
    A = even(f, len(P))
    for _ in range(12): W = .5 * W + .5 * (A @ W)
    if mouth:      # points of the file: one for every pair of (old point of the file, lip it belongs to)
        key = F.astype(np.int64) * 2 + (f >= len(one)); uk, F2 = np.unique(key, return_inverse=True); F2 = F2.reshape(-1, 3); old_v = uk // 2; to = np.where(uk % 2 == 1, 0, back[old_v]); new = np.full(len(one), -1); new[np.where(cut)[0]] = len(one) + np.arange(cut.sum()); to = np.where(uk % 2 == 1, new[back[old_v]], to); back = to
        for k_ in list(at): a_ = acc[at[k_]]; x = get(at[k_])[old_v] if k_ != 'POSITION' else V[old_v]; at[k_] = put(x.astype('<f4'), 5126, a_['type'], 34962)
        V = V[old_v]; F = F2; prim['indices'] = put(F.reshape(-1).astype('<u4'), 5125, 'SCALAR', 34963); acc[at['POSITION']]['min'] = [0, 0, 0]; acc[at['POSITION']]['max'] = [1, 1, 1]
    B4 = np.argsort(-W, 1)[:, :4]; W4 = np.take_along_axis(W, B4, 1); lost = 1 - W4.sum(1); W4 /= W4.sum(1, keepdims=True); B4 = np.where(W4 > 1e-4, B4, 0); W4 = np.where(W4 > 1e-4, W4, 0); W4 /= W4.sum(1, keepdims=True)
    a = acc[at['POSITION']]; o = views[a['bufferView']]['byteOffset']; blob[o:o + V.nbytes] = V.tobytes(); a['min'], a['max'] = V.min(0).tolist(), V.max(0).tolist()
    at['JOINTS_0'] = put(B4[back].astype('<u2'), 5123, 'VEC4', 34962); at['WEIGHTS_0'] = put(W4[back].astype('<f4'), 5126, 'VEC4', 34962)
    if mouth:
        c = P[np.where(cut)[0]]; lo, hi = c.min(0), c.max(0); front = c[:, 2] > hi[2] - .35 * (hi[2] - lo[2]); deep = np.array([(lo[0] + hi[0]) / 2, np.median(c[front, 1]), lo[2] + .1 * (hi[2] - lo[2])]); e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); e, times = np.unique(e, axis=0, return_counts=True); e = e[times == 1]
        BV, BW, BF = [], [], []      # from each lip a sheet runs back into the throat: shut they lie on one another, open they are the hollow of the mouth
        for up in (1, 0):
            r_ = e[(e >= len(one)).all(1)] if up else e[(e < len(one)).all(1)]; r_ = r_ if up else r_[cut[r_].all(1)]; pts, r_ = np.unique(r_, return_inverse=True); r_ = r_.reshape(-1, 2); m_ = len(pts); base = sum(map(len, BV)); own = np.zeros(nb); own[hd if up else jw[0]] = 1; half_ = np.zeros(nb); half_[hd] = half_[jw[0]] = .5
            for t, rise, soft in ((0., 0., 0.), (.12, .012, .3), (.45, .03, .6), (.8, .02, .9), (1., 0., 1.)): BV.append(P[pts] * (1 - t) + deep * t + [0, (rise if up else -rise), 0]); BW.append(W[pts] * (1 - soft) + (own * (1 - t) + half_ * t) * soft)
            for k_ in range(4): p0, p1 = base + k_ * m_ + r_[:, 0], base + k_ * m_ + r_[:, 1]; BF += [np.stack([p0, p1, p1 + m_], 1), np.stack([p0, p1 + m_, p0 + m_], 1)]
        BV, BW, BF = np.concatenate(BV), np.concatenate(BW), np.concatenate(BF); bj = np.argsort(-BW, 1)[:, :4]; bw = np.take_along_axis(BW, bj, 1); bw /= bw.sum(1, keepdims=True); bj = np.where(bw > 0, bj, 0); BN = np.tile([0., .3, .954], (len(BV), 1))
        I0 = g('i', '<i4', 3)[:, [0, 2, 1]]; tw = np.asarray(old[:, tg].sum(1)).ravel(); tf = I0[(tw[I0] > .5).all(1)]; tu, ti_ = np.unique(tf, return_inverse=True); ob = np.argsort(-w0[tu], 1)[:, :4]; ow = np.take_along_axis(w0[tu], ob, 1); ow /= ow.sum(1, keepdims=True); ob = np.take_along_axis(b0[tu], ob, 1)
        for nm, vv, nn_, ff, jj, ww, col in (('mouth', BV, BN, BF, bj, bw, [.05, .008, .008, 1]), ('tongue', v0[tu] - [0, 0, .09], n0[tu], ti_.reshape(-1, 3), np.where(ow > 0, ob, 0), ow, [.55, .12, .12, 1])):
            vv = vv.astype('<f4'); J['materials'].append(dict(name='M_%s_%s' % (who.replace('-', '_'), nm), doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=col, metallicFactor=0., roughnessFactor=.6)))
            J['meshes'][0]['primitives'].append(dict(material=len(J['materials']) - 1, mode=4, indices=put(ff.reshape(-1).astype('<u4'), 5125, 'SCALAR', 34963), attributes=dict(POSITION=put(vv, 5126, 'VEC3', 34962, min=vv.min(0).tolist(), max=vv.max(0).tolist()), NORMAL=put(nn_.astype('<f4'), 5126, 'VEC3', 34962), TEXCOORD_0=put(np.zeros((len(vv), 2), '<f4'), 5126, 'VEC2', 34962), JOINTS_0=put(jj.astype('<u2'), 5123, 'VEC4', 34962), WEIGHTS_0=put(ww.astype('<f4'), 5126, 'VEC4', 34962))))
        print('  tongue', len(tf), 'triangles')
    eye = EYES.get(who.rsplit('-', 1)[0])
    if eye:
        th, ph = np.meshgrid(np.linspace(0, np.pi, 15), np.linspace(0, 2 * np.pi, 24, endpoint=False), indexing='ij'); ball = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1).reshape(-1, 3); r_, c_ = np.meshgrid(np.arange(14), np.arange(24), indexing='ij'); a0, a1 = (r_ * 24 + c_).ravel(), (r_ * 24 + (c_ + 1) % 24).ravel(); bf = np.concatenate([np.stack([a0, a0 + 24, a1], 1), np.stack([a1, a0 + 24, a1 + 24], 1)]); parts = {'eye': [], 'pupil': []}
        for sx in (1, -1):
            c = np.array(eye[1]) * [sx, 1, 1]; look = np.array([sx * .72, .12, .68]); look /= np.linalg.norm(look); rel = P - c; far = rel @ look; off_ = np.linalg.norm(rel - far[:, None] * look, axis=1); k = (off_ < eye[2] * .8) & (np.abs(far) < .08) & (PN @ look > .2); top_ = np.median(far[k]) if k.any() else 0.; print('  eye', sx, 'skin %.3f from the old eye, %d points' % (top_, k.sum())); c = c + look * (top_ - eye[2] * .35)
            parts['eye'].append((c + ball * eye[2], ball)); up_ = np.array([0, 1., 0]) - look * look[1]; up_ /= np.linalg.norm(up_); si = np.cross(up_, look); parts['pupil'].append((c + look * eye[2] * .8 + (ball[:, :1] * si * .3 + ball[:, 1:2] * up_ * .5 + ball[:, 2:] * look * .24) * eye[2], ball))
        for nm, col, glow in (('eye', eye[3], [.55, .24, .02]), ('pupil', [.01, .008, .006, 1], None)):
            vv = np.concatenate([x for x, _ in parts[nm]]).astype('<f4'); nn_ = np.concatenate([x for _, x in parts[nm]]).astype('<f4'); m = dict(name='M_%s_%s' % (who.replace('-', '_'), nm), pbrMetallicRoughness=dict(baseColorFactor=col, metallicFactor=0., roughnessFactor=.12), doubleSided=True); m.update(dict(emissiveFactor=glow) if glow else {}); J['materials'].append(m); jj = np.zeros((len(vv), 4), '<u2'); jj[:, 0] = q['bones'].index(eye[0]); ww = np.zeros((len(vv), 4), '<f4'); ww[:, 0] = 1
            J['meshes'][0]['primitives'].append(dict(material=len(J['materials']) - 1, mode=4, indices=put(np.concatenate([bf, bf + len(ball)]).reshape(-1).astype('<u4'), 5125, 'SCALAR', 34963), attributes=dict(POSITION=put(vv, 5126, 'VEC3', 34962, min=vv.min(0).tolist(), max=vv.max(0).tolist()), NORMAL=put(nn_, 5126, 'VEC3', 34962), TEXCOORD_0=put(np.zeros((len(vv), 2), '<f4'), 5126, 'VEC2', 34962), JOINTS_0=put(jj, 5123, 'VEC4', 34962), WEIGHTS_0=put(ww, 5126, 'VEC4', 34962))))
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
