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
    for p in g.j['meshes'][0]['primitives']: parts.append((os.path.basename(f)[:-4], g.j['materials'][p['material']]['name'], g.a(p['indices']).reshape(-1, 3).copy(), {k: g.a(v).copy() for k, v in p['attributes'].items()}))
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
# --- shirt and sleeves were three layers that ran into each other (now one, ao_lien.py) at the shoulder: there all of them go as one, by the place alone and not by the piece, or each tears through the next when he lifts an arm
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
SKN = [({k: body.a(v) for k, v in p['attributes'].items()}) for p in j['meshes'][0]['primitives'] if j['materials'][p['material']]['name'] in ('under', 'skin_limb', 'skin_torso')]; SV, SJ, SW_ = [np.concatenate([a[k] for a in SKN]) for k in ('POSITION', 'JOINTS_0', 'WEIGHTS_0')]; q = SV[:, 1] > .95; SV, SJ, SW_ = SV[q].astype(float), SJ[q].astype(int), SW_[q]
_, u_ = np.unique((SV / .011).round().astype(int), axis=0, return_index=True); SV, SJ, SW_ = SV[u_], SJ[u_], SW_[u_]; ST = np.zeros((len(SV), len(name)), np.float32); [np.add.at(ST, (np.arange(len(SV)), SJ[:, c_]), SW_[:, c_]) for c_ in range(4)]; skt = cKDTree(SV); elbow = {s_: (rest[ix[s_ + 'Shldr'], :3, 3], rest[ix[s_ + 'ForeArm'], :3, 3]) for s_ in 'lr'}
for (s, m, F, A), k in zip(parts, mine):
    if s != 'gear_chest' or m != 'linen': continue
    P = A['POSITION'].astype(float); q = np.where((P[:, 1] > 1.07) & ~k)[0]; d, i = skt.query(P[q], k=72); g = np.exp(-((d - d[:, :1] * .7) / .034) ** 2); g /= g.sum(1, keepdims=True); W_ = np.asarray(csr_matrix((g.ravel(), i.ravel(), np.arange(0, i.size + 1, 72)), (len(q), len(ST))) @ ST); t = np.zeros(len(q))
    for s_, (a_, b_) in elbow.items(): x_ = P[q] * [1 if s_ == 'l' else -1, 1, 1]; u = (P[q] - a_) @ (b_ - a_) / ((b_ - a_) ** 2).sum(); t = np.maximum(t, np.where(x_[:, 0] > .05, np.clip((u - .45) / .4, 0, 1), 0))      # from the middle of the upper arm on the sleeve goes as it did
    t = t * t * (3 - 2 * t); W_ *= (1 - t)[:, None]; [np.add.at(W_, (np.arange(len(q)), A['JOINTS_0'][q][:, c_].astype(int)), A['WEIGHTS_0'][q][:, c_] * t) for c_ in range(4)]
    o_ = np.argsort(-W_, 1)[:, :4]; w_ = np.take_along_axis(W_, o_, 1); w_ /= w_.sum(1, keepdims=True); A['JOINTS_0'][q] = o_; A['WEIGHTS_0'][q] = w_; print('shirt as one', len(q))
# --- the shirt at the armholes goes with the vest's edge, and lies under it, or it tears through when he reaches out
from scipy.spatial import cKDTree
HARD = ('leather', 'steel', 'mail', 'scale', 'wood', 'fur'); arms_ = [ix['lShldr'], ix['rShldr']]
def cloth_of(slots, low, on_arm):      # the hard things there: those that hang on the arm, or those that do not
    vs = [p[3] for p in parts if p[0] in slots and p[1] in HARD]; vs = {k: np.concatenate([a[k] for a in vs]) for k in ('POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0')}; h = np.where(np.isin(vs['JOINTS_0'], arms_), vs['WEIGHTS_0'], 0).sum(1); k = (vs['POSITION'][:, 1] > low) & (vs['JOINTS_0'] < len(name)).all(1) & ((h > .3) == on_arm); k[k] = ((vs['POSITION'][k] - SV[skt.query(vs['POSITION'][k])[1]]) * vs['NORMAL'][k]).sum(1) > 0; return [vs[q][k].astype(float) if q != 'JOINTS_0' else vs[q][k].astype(int) for q in ('POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0')]
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
for (s, m, F, A), k in zip(parts, mine):
    if s != 'gear_chest' or m != 'linen' or not (A['POSITION'][:, 1] > 1.12).any(): continue
    P = A['POSITION'].astype(float); q = np.where((P[:, 1] > 1.12) & ~k)[0]; W_ = np.zeros((len(q), len(name))); [np.add.at(W_, (np.arange(len(q)), A['JOINTS_0'][q][:, c].astype(int)), A['WEIGHTS_0'][q][:, c]) for c in range(4)]; free = np.ones(len(q))
    for (VP, VN, VJ, VW), full, end, gap in ((cloth_of(('gear_chest',), 1.12, False), .020, .060, .012), (cloth_of(('gear_chest', 'gear_shoulders'), 1.30, True), .022, .050, .010)):      # first the coat, then, where the coat has no say, the plates on the arm
        if len(VP) < 300: continue
        kv = cKDTree(VP); d, i = kv.query(P[q], k=12); n_ = VN[i].mean(1); n_ /= np.maximum(np.linalg.norm(n_, axis=1, keepdims=True), 1e-6); h_ = ((P[q] - VP[i].mean(1)) * n_).sum(1); near = ease((end - d[:, 0]) / (end - full)) * ease((.016 - h_) / .012) * free; free = free - near      # what faces the coat from outside, as the sleeve does beside the ribs, is not under it
        T_ = np.zeros_like(W_); [np.add.at(T_, (np.arange(len(q)), VJ[i[:, e]][:, c]), VW[i[:, e]][:, c] / 12) for e in range(12) for c in range(4)]; W_ = W_ * (1 - near)[:, None] + T_ * near[:, None]
        n1 = VN[i[:, 0]]; h1 = ((P[q] - VP[i[:, 0]]) * n1).sum(1); room = np.maximum(skt.query(P[q])[0] - .006, 0); push = np.where((h1 < .004) & (h1 > -.03) & (d[:, 0] < .02), np.clip(gap + h1, 0, gap), 0); P[q] -= n1 * np.minimum(push, room)[:, None]; print('shirt with it', int((near > .02).sum()), int((push > 0).sum()))
        if full == .020: bare = (d[:, 0] > .022) | (h1 > -.001) | (near < .9); deep = np.zeros(len(P), bool); deep[q] = cKDTree(P[q][bare]).query(P[q])[0] > .040; F[:] = np.where(deep[F].all(1)[:, None], F[:, :1], F); print('never seen under the coat', int(deep.sum()))      # that much of the shirt nobody sees: gone, so it cannot come through
    o_ = np.argsort(-W_, 1)[:, :4]; w_ = np.take_along_axis(W_, o_, 1); w_ /= w_.sum(1, keepdims=True); A['JOINTS_0'][q] = o_; A['WEIGHTS_0'][q] = w_; A['POSITION'] = P.astype('<f4')
# --- the top of the trousers, never seen under the skirt, lies close to him, or it comes through the linen when he lifts a knee
LG = np.concatenate([body.a(p['attributes']['POSITION']) for p in j['meshes'][0]['primitives'] if j['materials'][p['material']]['name'] in ('under', 'skin_limb', 'skin_torso')]).astype(float); lgt = cKDTree(LG)
for s, m, F, A in parts:
    if s != 'gear_boots' or m != 'wool': continue
    P = A['POSITION'].astype(float); q = np.where(P[:, 1] > .70)[0]; d, i = lgt.query(P[q], k=6); away = P[q] - LG[i].mean(1); away /= np.maximum(np.linalg.norm(away, axis=1, keepdims=True), 1e-6); r_ = np.minimum(np.maximum(d[:, 0] - .004, 0), .022) * ease((P[q][:, 1] - .70) / .08); P[q] -= away * r_[:, None]; A['POSITION'] = P.astype('<f4'); print('trousers closer by', np.percentile(r_, [50, 90, 100]).round(4))
root = next(i for i, n in enumerate(nodes) if n.get('name') == 'pelvis'); L = ib[ix['pelvis']]; new = []
for r in range(NR):
    for q in range(NC): M = np.eye(4); M[:3, 3] = ring[r, q]; l = L @ M; from_ = l[:3, :3]; t = np.trace(from_); w = np.sqrt(max(1 + t, 1e-9)) / 2; qx = [(from_[2, 1] - from_[1, 2]) / (4 * w), (from_[0, 2] - from_[2, 0]) / (4 * w), (from_[1, 0] - from_[0, 1]) / (4 * w), w] if w > .1 else None; assert qx; nodes.append(dict(name='vay_%02d_%02d' % (r, q), translation=l[:3, 3].tolist(), rotation=[float(v) for v in qx])); nodes[root].setdefault('children', []).append(len(nodes) - 1); sk['joints'].append(len(nodes) - 1); new.append(np.linalg.inv(M))
# --- the shield gets a bone of its own, so that it can be slung on his back: where it lies there
SHIELD = [A for s, m, F, A in parts if s == 'gear_shield']; back_ = None
if SHIELD:
    fa = ix['lForeArm']; kb = len(sk['joints']); nodes.append(dict(name='khien')); nodes[sk['joints'][fa]].setdefault('children', []).append(len(nodes) - 1); sk['joints'].append(len(nodes) - 1); new.append(ib[fa])
    Q = np.concatenate([A['POSITION'] for A in SHIELD]).astype(float); A_, B_ = rest[fa, :3, 3], rest[ix['lHand'], :3, 3]
    for A in SHIELD: A['JOINTS_0'] = np.tile(np.array([kb, 0, 0, 0], '<u2'), (len(A['POSITION']), 1)); A['WEIGHTS_0'] = np.tile(np.array([1, 0, 0, 0], '<f4'), (len(A['POSITION']), 1))
    y_ = (A_ - B_) / np.linalg.norm(A_ - B_); far_ = Q.mean(0) - (A_ + B_) / 2; z_ = far_ - y_ * (far_ @ y_); z_ /= np.linalg.norm(z_); R0 = np.stack([np.cross(y_, z_), y_, z_], 1); tilt = np.radians(-14); yb = np.array([np.sin(tilt), np.cos(tilt), 0]); zb = np.array([0, 0, -1.]); R1 = np.stack([np.cross(yb, zb), yb, zb], 1); R = R1 @ R0.T
    q0 = (Q - Q.mean(0)) @ R.T; hi_, lo_ = q0.max(0), q0.min(0); mid = np.array([0, min(1.50 - hi_[1], 1.27), 0]); C_ = np.concatenate([A['POSITION'][A['POSITION'][:, 1] > .95] for s, m, F, A in parts if s in ('gear_chest', 'gear_shoulders', 'gear_scarf') and m not in ('fur', 'feather')]).astype(float); C_ = C_[C_[:, 2] < 0]; cell = lambda v: [tuple(c_) for c_ in np.round(v[:, :2] / .02).astype(int).tolist()]; front, rear = {}, {}
    for c_, z in zip(cell(C_), C_[:, 2]): front[c_] = min(front.get(c_, 9), z)
    for c_, z in zip(cell(q0 + mid), q0[:, 2]): rear[c_] = max(rear.get(c_, -9), z)
    mid[2] = np.percentile([front[c_] - z for c_, z in rear.items() if c_ in front], 3) - .022; M_ = np.eye(4); M_[:3, :3] = R; M_[:3, 3] = mid - R @ Q.mean(0); inner = float(np.percentile(list(rear.values()), 60)) + mid[2]
    back_ = dict(back=(M_ @ rest[fa]).tolist(), mid=[0, float(mid[1]), inner + .004], wide=float(min(hi_[0], -lo_[0]) * .92), high=float(min(hi_[1], -lo_[1]) * .92)); print('shield on his back at', mid.round(3), 'size', (hi_ - lo_).round(2))
def put(a, comp, typ, **more): a = np.ascontiguousarray(a); blob.extend(b'\0' * (-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=a.size if typ == 'SCALAR' else len(a), type=typ, **more)); blob.extend(a.tobytes()); return len(acc) - 1
# --- the forearm turns along its whole length, not all at once at the wrist: two more bones, half and all of the hand's turn
TW = {}
for s_ in 'lr':
    fa = ix[s_ + 'ForeArm']; TW[s_] = len(sk['joints'])
    for e_ in '12': nodes.append(dict(name=s_ + 'Xoan' + e_)); nodes[sk['joints'][fa]].setdefault('children', []).append(len(nodes) - 1); sk['joints'].append(len(nodes) - 1); new.append(ib[fa])
def wring(P, J, W):
    J, W = J.astype(int), W.astype(float); full = np.zeros((len(P), 12)); jj = np.zeros((len(P), 12), int); full[:, :4] = W; jj[:, :4] = J
    for s_ in 'lr':
        fa = ix[s_ + 'ForeArm']; E_, H_ = rest[fa, :3, 3], rest[ix[s_ + 'Hand'], :3, 3]; f_ = np.clip((((P - E_) @ (H_ - E_)) / ((H_ - E_) @ (H_ - E_)) - .10) / .82, 0, 1); on_ = J == fa; w_ = np.where(on_, W, 0).sum(1); full[:, :4][on_] = 0; k_ = 4 if s_ == 'l' else 8
        for c_, (b_, g_) in enumerate(((fa, np.clip(1 - 2 * f_, 0, 1)), (TW[s_], 1 - np.abs(2 * f_ - 1)), (TW[s_] + 1, np.clip(2 * f_ - 1, 0, 1)))): jj[:, k_ + c_] = b_; full[:, k_ + c_] = w_ * g_
    o_ = np.argsort(-full, 1, kind='stable')[:, :4]; w_ = np.take_along_axis(full, o_, 1); return np.where(w_ > 0, np.take_along_axis(jj, o_, 1), 0).astype('<u2'), (w_ / w_.sum(1, keepdims=True)).astype('<f4')
for s, m, F, A in parts:
    if s != 'gear_shield': A['JOINTS_0'], A['WEIGHTS_0'] = wring(A['POSITION'].astype(float), A['JOINTS_0'], A['WEIGHTS_0'])
for p_ in prims:
    at = p_['attributes']; J_, W_ = wring(body.a(at['POSITION']).astype(float), body.a(at['JOINTS_0']), body.a(at['WEIGHTS_0'])); at['JOINTS_0'] = put(J_, 5123, 'VEC4'); at['WEIGHTS_0'] = put(W_, 5126, 'VEC4')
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
thick = {s_: [None if t_ is None else round(t_ + .014, 4) for t_ in q_] for s_, q_ in thick.items()}; print('legs, trousers and all', thick)
hull = {}
for n_ in ['head', 'neck', 'chest', 'abdomen2', 'abdomen', 'pelvis', 'lThigh', 'rThigh', 'lShin', 'rShin', 'lShldr', 'rShldr', 'lCollar', 'rCollar', 'lForeArm', 'rForeArm']:
    Pn = [A['POSITION'][(np.where(np.isin(A['JOINTS_0'], [ix[n_]] + ([TW[n_[0]], TW[n_[0]] + 1] if n_[1:] == 'ForeArm' else [])), A['WEIGHTS_0'], 0).sum(1) > .6)] for (s, m, F, A) in parts if s not in ('gear_cloak', 'gear_scarf', 'gear_shield') and m not in ('bone', 'glow', 'feather')]; Pn = np.concatenate(Pn).astype(float)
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
json.dump(dict(shield=back_, cape_on=on, hull=hull, rows=NR, cols=NC, ring=np.round(ring, 5).tolist(), outer=np.round(np.clip(ext, 0, .05), 4).tolist(), inner=np.round(np.clip(inn, .004, .04), 4).tolist(), thick=thick, test=np.round(V[pick], 5).tolist(), test_l=np.round(np.where(Jo == ix['lThigh'], Wo, 0).sum(1), 4).tolist(), test_r=np.round(np.where(Jo == ix['rThigh'], Wo, 0).sum(1), 4).tolist()), open(D + '/vay.json', 'w')); print('cai.glb', len(blob) >> 20, 'MB', len(sk['joints']), 'bones')
