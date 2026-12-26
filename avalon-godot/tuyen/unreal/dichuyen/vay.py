"""Cai's things put together, and a ring of bones of its own for the skirt, so that a lifted thigh carries it instead of coming through.
python vay.py DIR   : DIR/gear_*.glb + DIR/body.glb (from cai-moi/goi.py) -> DIR/cai.glb and DIR/vay.json (the ring, how thick the legs are, points to measure by)"""
import sys, json, struct, glob, os, numpy as np
D = sys.argv[1]; NC, NR = 24, 6; TY = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; CN = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
class G:
    def __init__(s, f): d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; s.j = json.loads(d[20:20 + n]); s.b = d[28 + n:]
    def a(s, i): a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; return np.frombuffer(s.b, TY[a['componentType']], a['count'] * CN[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, CN[a['type']])
body = G(D + '/body.glb'); j = body.j; blob = bytearray(body.b); acc, views = j['accessors'], j['bufferViews']; nodes = j['nodes']; sk = j['skins'][0]; name = [nodes[i]['name'] for i in sk['joints']]; ix = {n: i for i, n in enumerate(name)}
ib = body.a(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); rest = np.linalg.inv(ib); prims = j['meshes'][0]['primitives']
parts = []
for f in sorted(glob.glob(D + '/gear_*.glb')):
    if 'strap' in f and 'deo' not in sys.argv: continue      # the strap for axe and bow only when he carries them (deo)
    g = G(f); assert [g.j['nodes'][i]['name'] for i in g.j['skins'][0]['joints']] == name, f
    for p in g.j['meshes'][0]['primitives']: parts.append((os.path.basename(f)[:-4], g.j['materials'][p['material']]['name'], g.a(p['indices']).copy(), {k: g.a(v).copy() for k, v in p['attributes'].items()}))
# --- what belongs to the skirt: hangs from the hips and goes with nothing but hips and thighs
own = [ix['pelvis'], ix['lThigh'], ix['rThigh']]; pel = rest[ix['pelvis'], :3, 3]; mine = []
for s, m, F, A in parts:
    P, J, W = A['POSITION'], A['JOINTS_0'], A['WEIGHTS_0']; ok = (np.where(np.isin(J, own), W, 0).sum(1) > .995) & (P[:, 1] < pel[1] + .16); ok &= s == 'gear_chest'; mine.append(ok)
V = np.concatenate([A['POSITION'][k] for (_, _, _, A), k in zip(parts, mine)]).astype(float); top, low = V[:, 1].max(), V[:, 1].min(); c = np.array([0., 0., np.median(V[:, 2])]); ang = lambda v: np.arctan2(v[:, 0] - c[0], v[:, 2] - c[2]) % (2 * np.pi)
y0 = min(top, pel[1] + .02); Y = np.linspace(y0, low, NR); an, rr = ang(V), np.hypot(V[:, 0] - c[0], V[:, 2] - c[2]); ring = np.zeros((NR, NC, 3)); inn = np.zeros((NR, NC))
for r in range(NR):
    for q in range(NC):
        a = q * 2 * np.pi / NC; d = np.abs((an - a + np.pi) % (2 * np.pi) - np.pi); w = np.exp(-(d / .12) ** 2 - ((V[:, 1] - Y[r]) / .03) ** 2) + 1e-9; R = (rr * w).sum() / w.sum(); n = w > .15; ring[r, q] = c + [np.sin(a) * R, Y[r] - c[1], np.cos(a) * R]; inn[r, q] = R - np.percentile(rr[n], 4) if n.sum() > 8 else .02
print('skirt points', len(V), 'from', round(top, 3), 'to', round(low, 3), 'round', np.round(np.hypot(ring[..., 0], ring[..., 2] - c[2]).mean(1), 3))
b0 = len(name); J_old, W_old = [], []
for (s, m, F, A), k in zip(parts, mine):
    if not k.any(): continue
    P = A['POSITION'][k].astype(float); J_old.append(A['JOINTS_0'][k]); W_old.append(A['WEIGHTS_0'][k]); r = np.clip((y0 - P[:, 1]) / (y0 - low) * (NR - 1), 0, NR - 1 - 1e-6); a = ang(P) / (2 * np.pi) * NC; r0, a0 = r.astype(int), a.astype(int) % NC; fr, fa = r - r0, a - np.floor(a); a1 = (a0 + 1) % NC
    Jn = np.stack([b0 + r0 * NC + a0, b0 + r0 * NC + a1, b0 + (r0 + 1) * NC + a0, b0 + (r0 + 1) * NC + a1], 1); Wn = np.stack([(1 - fr) * (1 - fa), (1 - fr) * fa, fr * (1 - fa), fr * fa], 1); A['JOINTS_0'] = A['JOINTS_0'].astype('<u2'); A['JOINTS_0'][k] = Jn; A['WEIGHTS_0'][k] = Wn
root = next(i for i, n in enumerate(nodes) if n.get('name') == 'pelvis'); L = ib[ix['pelvis']]; new = []
for r in range(NR):
    for q in range(NC): M = np.eye(4); M[:3, 3] = ring[r, q]; l = L @ M; from_ = l[:3, :3]; t = np.trace(from_); w = np.sqrt(max(1 + t, 1e-9)) / 2; qx = [(from_[2, 1] - from_[1, 2]) / (4 * w), (from_[0, 2] - from_[2, 0]) / (4 * w), (from_[1, 0] - from_[0, 1]) / (4 * w), w] if w > .1 else None; assert qx; nodes.append(dict(name='vay_%02d_%02d' % (r, q), translation=l[:3, 3].tolist(), rotation=[float(v) for v in qx])); nodes[root].setdefault('children', []).append(len(nodes) - 1); sk['joints'].append(len(nodes) - 1); new.append(np.linalg.inv(M))
def put(a, comp, typ, **more): a = np.ascontiguousarray(a); blob.extend(b'\0' * (-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=a.size if typ == 'SCALAR' else len(a), type=typ, **more)); blob.extend(a.tobytes()); return len(acc) - 1
sk['inverseBindMatrices'] = put(np.concatenate([ib, new]).transpose(0, 2, 1).astype('<f4').reshape(-1, 16), 5126, 'MAT4')
for m in sorted({p[1] for p in parts}):      # one piece for each stuff
    ps = [p for p in parts if p[1] == m]; o = np.cumsum([0] + [len(p[3]['POSITION']) for p in ps]); A = {k: np.concatenate([p[3][k] for p in ps]) for k in ps[0][3]}; j['materials'].append(dict(name=m)); at = {}
    for k, v in A.items(): at[k] = put(v.astype({'COLOR_0': 'u1', 'JOINTS_0': '<u2'}.get(k, '<f4')), {'COLOR_0': 5121, 'JOINTS_0': 5123}.get(k, 5126), 'VEC%d' % v.shape[1], **(dict(min=v.min(0).tolist(), max=v.max(0).tolist()) if k == 'POSITION' else dict(normalized=True) if k == 'COLOR_0' else {}))
    prims.append(dict(material=len(j['materials']) - 1, indices=put(np.concatenate([p[2].reshape(-1) + a for p, a in zip(ps, o)]).astype('<u4'), 5125, 'SCALAR'), attributes=at))
j['buffers'] = [dict(byteLength=len(blob))]; t = json.dumps(j).encode(); t += b' ' * (-len(t) % 4); blob.extend(b'\0' * (-len(blob) % 4)); open(D + '/cai.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(blob)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))
# --- how thick the legs are, trousers and all, along the thigh
B = np.concatenate([A['POSITION'] for (s, m, F, A) in parts if s == 'gear_boots']).astype(float); thick = {}
for s in 'lr':
    a, b = rest[ix[s + 'Thigh'], :3, 3], rest[ix[s + 'Shin'], :3, 3]; u = (B - a) @ (b - a) / ((b - a) @ (b - a)); d = np.linalg.norm(B - a - np.clip(u, 0, 1)[:, None] * (b - a), axis=1); side = np.sign(B[:, 0]) == np.sign(a[0]); thick[s] = [round(float(np.percentile(d[(np.abs(u - k) < .06) & side & (d < .2)], 90)), 4) if ((np.abs(u - k) < .06) & side & (d < .2)).sum() > 20 else None for k in np.linspace(0, 1, 6)]
print('legs, trousers and all', thick)
rng = np.random.default_rng(1); pick = rng.choice(len(V), 900, False); Jo, Wo = np.concatenate(J_old)[pick], np.concatenate(W_old)[pick]
json.dump(dict(rows=NR, cols=NC, ring=np.round(ring, 5).tolist(), inner=np.round(np.clip(inn, .004, .04), 4).tolist(), thick=thick, test=np.round(V[pick], 5).tolist(), test_l=np.round(np.where(Jo == ix['lThigh'], Wo, 0).sum(1), 4).tolist(), test_r=np.round(np.where(Jo == ix['rThigh'], Wo, 0).sum(1), 4).tolist()), open(D + '/vay.json', 'w')); print('cai.glb', len(blob) >> 20, 'MB', len(sk['joints']), 'bones')
