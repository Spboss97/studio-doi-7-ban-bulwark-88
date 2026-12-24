"""The people of nguoi.gd as skinned .glb with their moves. python nguoi_glb.py RAW_DIR OUT_DIR"""
import json, os, struct, sys
import numpy as np
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); J = json.load(open(src + '/nguoi.json'))
STUFF = {0: 'wool', 1: 'hide', 2: 'steel', 3: 'haft', 4: 'skin', 5: 'hair', 6: 'eye', 7: 'bone', 8: 'gem', 9: 'lantern', 10: 'wool', 11: 'hide', 14: 'steel', 17: 'wool'}
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
for who, q in J.items():
    raw = open('%s/%s.raw' % (src, who), 'rb').read(); g = lambda k, t, w: np.frombuffer(raw[q['at'][k][0]:sum(q['at'][k])], t).reshape(-1, w); V, N, C, U2, I = g('v', '<f4', 3), g('nn', '<f4', 3), g('c', '<f4', 4), g('u2', '<f4', 2), g('i', '<i4', 3)[:, [0, 2, 1]]; UV = g('u', '<f4', 2); B, W = g('b', '<i4', q['per']), g('w', '<f4', q['per'])
    o = np.argsort(-W, 1)[:, :4]; B, W = np.take_along_axis(B, o, 1), np.take_along_axis(W, o, 1); W = W / np.maximum(W.sum(1, keepdims=True), 1e-6); B = np.where(W > 0, B, 0)
    r = U2[:, 0] % 512; slot = np.floor(r / 32 + .01).astype(int); kind = np.round(r - slot * 32).astype(int); pal = lin(np.array(q['pal'])); col = lin(np.clip(C[:, :3] * 2, 0, 1.6)) * pal[slot]; own = np.clip(-U2[:, 1:], 0, 1) * (kind != 6)[:, None]; col = col * (1 - own) + own * lin(np.clip(C[:, :3] * 2, 0, 1.6)) * pal[2]
    if 'face' in q:      # the painted face, taken up by the points themselves
        im = np.frombuffer(raw[q['at']['face'][0]:sum(q['at']['face'])], 'u1').reshape(q['face'][1], q['face'][0], 4) / 255.; f = (kind == 4) & (UV[:, 0] > 39.5); p = np.clip((UV[f] - 40) * [q['face'][0], q['face'][1]], 0, np.array(q['face']) - 1).astype(int); t = im[p[:, 1], p[:, 0]]; col[f] = col[f] * (1 - t[:, 3:]) + lin(t[:, :3]) * np.where(slot[f] > 0, 1, 0)[:, None] * pal[slot[f]] * t[:, 3:] + lin(t[:, :3]) * (slot[f] == 0)[:, None] * t[:, 3:]
    col = np.concatenate([np.clip(srgb(col), 0, 1), np.clip(C[:, 3:], 0, 1)], 1); blob = bytearray(); views, acc, prims, mats = [], [], [], []
    def put(a, comp, typ, target=None, **more):
        b = a.tobytes(); v = dict(buffer=0, byteOffset=len(blob), byteLength=len(b)); v.update({} if target is None else dict(target=target)); views.append(v); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=a.size if typ == 'SCALAR' else len(a), type=typ, **more)); blob.extend(b + b'\0' * (-len(b) % 4)); return len(acc) - 1
    name = np.array([STUFF.get(k, 'wool') for k in kind])
    for s in sorted(set(name)):
        f = I[name[I[:, 0]] == s]
        if not len(f): continue
        u, i = np.unique(f, return_inverse=True); v = V[u].astype('<f4'); n = N[u] / np.maximum(np.linalg.norm(N[u], axis=1, keepdims=True), 1e-6); mats.append(dict(name=s, doubleSided=s in ('hair', 'wool')))
        prims.append(dict(material=len(mats) - 1, indices=put(i.reshape(-1).astype('<u4'), 5125, 'SCALAR', 34963), attributes=dict(POSITION=put(v, 5126, 'VEC3', 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=put(n.astype('<f4'), 5126, 'VEC3', 34962), TEXCOORD_0=put(UV[u].astype('<f4'), 5126, 'VEC2', 34962), COLOR_0=put(np.round(col[u] * 255).astype('u1'), 5121, 'VEC4', 34962, normalized=True), JOINTS_0=put(B[u].astype('<u2'), 5123, 'VEC4', 34962), WEIGHTS_0=put(W[u].astype('<f4'), 5126, 'VEC4', 34962))))
    nb = len(q['bones']); off = np.array(q['off']); glob = np.zeros((nb, 3)); nodes = [dict(name=b, translation=[float(x) for x in off[i]]) for i, b in enumerate(q['bones'])]; roots = []
    for i, p in enumerate(q['parents']): glob[i] = off[i] + (glob[p] if p >= 0 else 0); (nodes[p].setdefault('children', []) if p >= 0 else roots).append(i)
    ib = np.tile(np.eye(4, dtype='<f4'), (nb, 1, 1)); ib[:, 3, :3] = -glob; anims = []
    if len(roots) > 1: nodes.append(dict(name='root_all', children=roots)); roots = [nb]
    body = len(nodes); nodes.append(dict(name=who, mesh=0, skin=0)); skin = dict(joints=list(range(nb)) + ([nb] if roots == [nb] else []), skeleton=roots[0], inverseBindMatrices=None)
    if roots == [nb]: ib = np.concatenate([ib, np.eye(4, dtype='<f4')[None]])
    skin['inverseBindMatrices'] = put(ib.astype('<f4').reshape(-1, 16), 5126, 'MAT4')
    for m, (steps, long) in q['moves'].items():
        a = g('m_' + m, '<f4', 7).reshape(steps, nb, 7); t = np.linspace(0, long, steps).astype('<f4'); ti = put(t, 5126, 'SCALAR', min=[0.], max=[float(long)]); ch, sa = [], []
        for i in range(nb):
            r = a[:, i, :4].copy(); r /= np.linalg.norm(r, axis=1, keepdims=True); s = np.cumprod(np.r_[1, np.where((r[1:] * r[:-1]).sum(1) < 0, -1, 1)]); r = r * s[:, None]
            sa.append(dict(input=ti, output=put(r.astype('<f4'), 5126, 'VEC4'), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path='rotation')))
            if np.abs(a[:, i, 4:] - off[i]).max() > 1e-5: sa.append(dict(input=ti, output=put(a[:, i, 4:].astype('<f4'), 5126, 'VEC3'), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path='translation')))
        anims.append(dict(name=m, channels=ch, samplers=sa))
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=roots + [body])], nodes=nodes, meshes=[dict(name=who, primitives=prims)], skins=[skin], animations=anims, materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode(); j += b' ' * (-len(j) % 4)
    open('%s/%s.glb' % (out, who), 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)); print(who, len(I), 'triangles', len(blob) >> 20, 'MB', list(q['moves']))
