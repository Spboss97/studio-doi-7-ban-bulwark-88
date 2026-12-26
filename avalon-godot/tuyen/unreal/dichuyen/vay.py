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
# --- the charm lies on top of whatever he wears at the hips, thin coat or thick plates
charm = [A for s, m, F, A in parts if s == 'gear_charm']
if charm:
    Q = np.concatenate([A['POSITION'] for A in charm]).astype(float); cen = Q.mean(0); d_ = cen * [1, 0, 1] + [0, 0, .02]; d_ /= np.linalg.norm(d_); s_ = np.cross([0, 1, 0], d_); C_ = np.concatenate([A['POSITION'] for s, m, F, A in parts if s == 'gear_chest']).astype(float); C_ = C_[(np.abs((C_ - cen) @ s_) < np.abs((Q - cen) @ s_).max() + .004) & (C_ @ d_ > 0)]; need = []
    for y_ in np.linspace(Q[:, 1].min(), Q[:, 1].max(), 12):
        a_, b_ = np.abs(Q[:, 1] - y_) < .008, np.abs(C_[:, 1] - y_) < .008
        if a_.any() and b_.any(): need.append((C_[b_] @ d_).max() - (Q[a_] @ d_).min())
    for A in charm: A['POSITION'] = (A['POSITION'] + d_ * (max(need) + .003 if need else 0)).astype('<f4')
    print('charm moved', round(max(need) + .003, 4) if need else 0)
# --- what belongs to the skirt: hangs from the hips and goes with nothing but hips and thighs
own = [ix['pelvis'], ix['lThigh'], ix['rThigh']]; pel = rest[ix['pelvis'], :3, 3]; mine = []
for s, m, F, A in parts:
    P, J, W = A['POSITION'], A['JOINTS_0'], A['WEIGHTS_0']; ok = (np.where(np.isin(J, own), W, 0).sum(1) > .995) & (P[:, 1] < pel[1] + .16); ok &= s == 'gear_chest'; ok = (P[:, 1] < pel[1] + .16) if s == 'gear_charm' else ok; blue = (A['COLOR_0'][:, 0] < A['COLOR_0'][:, 2] * 1.2) if m == 'wool' else np.zeros(len(P), bool); mine.append(ok & ~blue)      # the top of the trousers is not the skirt
V = np.concatenate([A['POSITION'][k] for (s_, _, _, A), k in zip(parts, mine) if s_ != 'gear_charm']).astype(float); top, low = V[:, 1].max(), V[:, 1].min(); c = np.array([0., 0., np.median(V[:, 2])]); ang = lambda v: np.arctan2(v[:, 0] - c[0], v[:, 2] - c[2]) % (2 * np.pi)
y0 = min(top, pel[1] + .02); Y = np.linspace(y0, low, NR); an, rr = ang(V), np.hypot(V[:, 0] - c[0], V[:, 2] - c[2]); ring = np.zeros((NR, NC, 3)); inn = np.zeros((NR, NC)); ext = np.zeros((NR, NC))
for r in range(NR):
    for q in range(NC):
        a = q * 2 * np.pi / NC; d = np.abs((an - a + np.pi) % (2 * np.pi) - np.pi); w = np.exp(-(d / .12) ** 2 - ((V[:, 1] - Y[r]) / .03) ** 2) + 1e-9; R = (rr * w).sum() / w.sum(); n = w > .15; ring[r, q] = c + [np.sin(a) * R, Y[r] - c[1], np.cos(a) * R]; inn[r, q] = R - np.percentile(rr[n], 4) if n.sum() > 8 else .02; ext[r, q] = np.percentile(rr[n], 97) - R if n.sum() > 8 else 0      # how far cloth lies inward and plates stand outward of the ring
print('skirt points', len(V), 'from', round(top, 3), 'to', round(low, 3), 'round', np.round(np.hypot(ring[..., 0], ring[..., 2] - c[2]).mean(1), 3))
b0 = len(name); J_old, W_old = [], []
for (s, m, F, A), k in zip(parts, mine):
    if not k.any(): continue
    P = A['POSITION'][k].astype(float); P = np.repeat(P.mean(0)[None], len(P), 0) if s == 'gear_charm' else P      # a charm swings as one
    J_old.append(A['JOINTS_0'][k]); W_old.append(A['WEIGHTS_0'][k]); r = np.clip((y0 - P[:, 1]) / (y0 - low) * (NR - 1), 0, NR - 1 - 1e-6); a = ang(P) / (2 * np.pi) * NC; r0, a0 = r.astype(int), a.astype(int) % NC; fr, fa = r - r0, a - np.floor(a); a1 = (a0 + 1) % NC
    Jn = np.stack([b0 + r0 * NC + a0, b0 + r0 * NC + a1, b0 + (r0 + 1) * NC + a0, b0 + (r0 + 1) * NC + a1], 1); Wn = np.stack([(1 - fr) * (1 - fa), (1 - fr) * fa, fr * (1 - fa), fr * fa], 1); A['JOINTS_0'] = A['JOINTS_0'].astype('<u2'); A['JOINTS_0'][k] = Jn; A['WEIGHTS_0'][k] = Wn
# --- the shirt at the armholes goes with the vest's edge, and lies under it, or it tears through when he reaches out
from scipy.spatial import cKDTree
HARD = ('leather', 'steel', 'mail', 'scale', 'wood', 'fur'); vs = [p[3] for p in parts if p[0] == 'gear_chest' and p[1] in HARD]; vs = {k: np.concatenate([a[k] for a in vs]) for k in ('POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0')}; vk = (vs['POSITION'][:, 1] > 1.12) & (vs['JOINTS_0'] < len(name)).all(1); VP, VN, VJ, VW = [vs[k][vk] for k in ('POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0')]; kv = cKDTree(VP)
for (s, m, F, A), k in zip(parts, mine):
    if s != 'gear_chest' or m != 'linen': continue
    P = A['POSITION'].astype(float); q = np.where((P[:, 1] > 1.12) & ~k)[0]; d, i = kv.query(P[q], k=6); near = np.clip((.055 - d[:, 0]) / .045, 0, 1); near = near * near * (3 - 2 * near)
    u_, w_i = np.unique(P.round(4), axis=0, return_inverse=True); w_i = w_i.ravel(); f_ = w_i[np.asarray(F).reshape(-1, 3)]; e_ = np.sort(np.concatenate([f_[:, [0, 1]], f_[:, [1, 2]], f_[:, [2, 0]]]), 1); e_, c_n = np.unique(e_, axis=0, return_counts=True); rim_ = u_[np.unique(e_[c_n == 1])]; rim_ = rim_[(rim_[:, 1] > 1.12) & (kv.query(rim_)[0] < .06)]; print('open edge', len(rim_))      # the cut edge itself never leaves the vest
    e_n = np.clip((.06 - cKDTree(rim_).query(P[q])[0]) / .04, 0, 1) if len(rim_) else 0 * near; near = np.maximum(near, e_n * e_n * (3 - 2 * e_n))
    q, i, near, d = q[near > 0], i[near > 0], near[near > 0], d[near > 0]; W_ = np.zeros((len(q), len(name)))
    for e in range(6): [np.add.at(W_, (np.arange(len(q)), VJ[i[:, e]][:, c]), VW[i[:, e]][:, c] / 6 * near) for c in range(4)]
    [np.add.at(W_, (np.arange(len(q)), A['JOINTS_0'][q][:, c].astype(int)), A['WEIGHTS_0'][q][:, c] * (1 - near)) for c in range(4)]
    o_ = np.argsort(-W_, 1)[:, :4]; w_ = np.take_along_axis(W_, o_, 1); w_ /= w_.sum(1, keepdims=True); A['JOINTS_0'][q] = o_; A['WEIGHTS_0'][q] = w_; n_ = VN[i[:, 0]]; h_ = ((P[q] - VP[i[:, 0]]) * n_).sum(1); under_ = (h_ < 0) & (h_ > -.03) & (d[:, 0] < .02); P[q] -= n_ * (np.where(under_, np.clip(.014 + h_, 0, .014), 0))[:, None]; A['POSITION'] = P.astype('<f4'); print('shirt with the vest', len(q), int(under_.sum()))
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
hull = {}
for n_ in ['head', 'neck', 'chest', 'abdomen2', 'abdomen', 'pelvis', 'lThigh', 'rThigh', 'lShin', 'rShin', 'lShldr', 'rShldr', 'lCollar', 'rCollar', 'lForeArm', 'rForeArm']:
    Pn = [A['POSITION'][(np.where(A['JOINTS_0'] == ix[n_], A['WEIGHTS_0'], 0).sum(1) > .6)] for (s, m, F, A) in parts if s not in ('gear_cloak', 'gear_scarf', 'gear_shield') and m not in ('bone', 'glow', 'feather')]; Pn = np.concatenate(Pn).astype(float)
    if n_ == 'head': Pn = np.concatenate([Pn, rest[ix['head'], :3, 3] + np.array([[0, .19, -.02], [0, .10, -.13], [.09, .1, -.02], [-.09, .1, -.02], [0, .15, -.10], [0, .15, .07]])])
    if len(Pn) < 8: continue
    dr = np.random.default_rng(3).normal(size=(26, 3)); hull[n_] = np.round(Pn[np.unique((Pn @ dr.T).argmax(0))], 4).tolist()
rng = np.random.default_rng(1); pick = rng.choice(len(V), 900, False); Jo, Wo = np.concatenate(J_old)[pick], np.concatenate(W_old)[pick]
# the upper rows of the cloak lie on vest and shoulders: they go with what lies under them
from scipy.spatial import cKDTree
under = [(A['POSITION'], A['JOINTS_0'], A['WEIGHTS_0'], A['NORMAL']) for (s, m, F, A), k in zip(parts, mine) if s == 'gear_chest' and m in HARD + ('linen',)]; UP, UJ, UW, UN = [np.concatenate([u[i] for u in under]) for i in range(4)]; ok = (UP[:, 1] > 1.25) & np.isin(UJ, [ix[n] for n in ('chest', 'neck', 'abdomen2', 'lCollar', 'rCollar', 'lShldr', 'rShldr')]).all(1) | ((UP[:, 1] > 1.25) & (UW.max(1) > .999)); UP, UJ, UW, UN = UP[ok], UJ[ok], UW[ok], UN[ok]; kd = cKDTree(UP); on = []
PUSH = .022 if any(p[0] == 'gear_shoulders' for p in parts) else .060      # plate armour stands further out than the vest
COL = 0.5      # of the collar bone's swing only half: the cloak hangs over it
for r in range(6):
    for q in range(16):
        d, i = kd.query(rest[ix['cape_%02d_%02d' % (r, q)], :3, 3], k=12); w = {}
        for e in i:
            for a, b in zip(UJ[e], UW[e]):
                if b > .02: arm = name[a][1:] == 'Shldr'; g_ = name[a][0] + 'Collar' if arm else name[a]; w[g_] = w.get(g_, 0) + float(b) * (1 - 0.3 if arm else 1); w[name[a]] = w.get(name[a], 0) + (float(b) * 0.3 if arm else 0)      # with the collar bone rather than with the arm
        for g_ in ('lCollar', 'rCollar'):
            if g_ in w: b = w[g_] * COL; w['chest'] = w.get('chest', 0) + w[g_] - b; w[g_] = b
        z = sum(w.values()); c_ = rest[ix['cape_%02d_%02d' % (r, q)], :3, 3]; n_ = UN[i].mean(0); n_ /= np.linalg.norm(n_) + 1e-9; n_ *= np.sign(n_ @ (c_ - np.array([0, 1.30, 0.]))) or 1; gap = ((c_ - UP[i]) @ n_).min(); on.append([[[n, round(v / z, 4)] for n, v in w.items() if v / z > .02], np.round(n_ * np.clip(.022 - gap, 0, PUSH), 4).tolist(), np.round(n_, 4).tolist()])
json.dump(dict(cape_on=on, hull=hull, rows=NR, cols=NC, ring=np.round(ring, 5).tolist(), outer=np.round(np.clip(ext, 0, .05), 4).tolist(), inner=np.round(np.clip(inn, .004, .04), 4).tolist(), thick=thick, test=np.round(V[pick], 5).tolist(), test_l=np.round(np.where(Jo == ix['lThigh'], Wo, 0).sum(1), 4).tolist(), test_r=np.round(np.where(Jo == ix['rThigh'], Wo, 0).sum(1), 4).tolist()), open(D + '/vay.json', 'w')); print('cai.glb', len(blob) >> 20, 'MB', len(sk['joints']), 'bones')
