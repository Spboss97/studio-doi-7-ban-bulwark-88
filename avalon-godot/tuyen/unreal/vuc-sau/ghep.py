"""Skins, pictures, bones and moves into one .glb, and the pieces the page reads.   ghep.py <parts> <uv> <pictures> <moves .npz> <out dir>   (HV like than.py)
1 unit of the pictures = .36 m; y up, front = +z, his left = +x. Skin follows up to four bones."""
import sys, os, json, struct, csv, base64, shutil, numpy as np, xuong as x, than, trai, nuong
D, U, A, M, out = sys.argv[1:6]; S_, ax = x.S_, x.ax; here = os.path.dirname(os.path.abspath(__file__)); blob = bytearray(); views, accs = [], []
def view(b, target=None): views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); blob.extend(bytes(-len(blob) % 4)); return len(views) - 1
def acc(a, typ, comp, target=None, lim=False, norm=False): a = np.ascontiguousarray(a); assert np.isfinite(a).all(); m = a.reshape(len(a), -1); accs.append(dict(bufferView=view(a.tobytes(), target), componentType=comp, type=typ, count=len(a), **(dict(min=m.min(0).tolist(), max=m.max(0).tolist()) if lim else {}), **({'normalized': True} if norm else {}))); return len(accs) - 1
SETS = dict(da_than='Skin_Body', da_chi='Skin_Limbs', da_dau='Skin_Head', canh='Wing', dong_vai='Bronze_Arms', dong_hong='Bronze_Belt', vai='Cloth', vuot='Claw', ha='Barnacle', ngoc='Gem', mat='Eye'); prims, mats, imgs, texs = [], [], [], []; used = np.zeros(x.N, int); cloud = [[] for _ in range(x.N)]; tri = 0
def pic(p): imgs.append(dict(name='T_Abyss_' + p, mimeType='image/png', bufferView=view(open('%s/%s.png' % (A, p), 'rb').read()))); texs.append(dict(source=len(imgs) - 1, sampler=0)); return len(texs) - 1
for s, name in SETS.items():
    V, Nn, T, F, B, W = [], [], [], [], [], []; n = 0; z = np.load('%s/%s.npz' % (U, s))
    for p, v, N, uv, f in nuong.parts(D, U, s):
        q = np.load('%s/%s.npz' % (D, p.name)); w0 = x.weights(p, q['v'].astype(float), q['f'])[z[p.name + '.m']]
        for side in ('_L', '_R') if p.mirror else ('_L',):
            m = [1, 1, 1] if side == '_L' else [-1, 1, 1]; w = w0 if side == '_L' else w0[:, np.argsort(x.FLIP)]; b, k = x.four(w); V.append(v * m); Nn.append(N * m); T.append(uv); F.append((f if side == '_L' else f[:, ::-1]) + n); B.append(b); W.append(k); n += len(v)
            for c in range(4): used += np.bincount(b[k[:, c] > 0, c], minlength=x.N)
            t = b[:, 0]; [cloud[i].append((v * m)[t == i]) for i in np.unique(t)]
    V, Nn, T, F, B, W = [np.concatenate(q) for q in (V, Nn, T, F, B, W)]; J = B.astype('u1'); W = W.astype('u1'); tri += len(F)
    prims.append(dict(attributes=dict(POSITION=acc((ax(V) * S_).astype('f4'), 'VEC3', 5126, 34962, True), NORMAL=acc(ax(Nn).astype('f4'), 'VEC3', 5126, 34962), TEXCOORD_0=acc(T.astype('f4'), 'VEC2', 5126, 34962), JOINTS_0=acc(J, 'VEC4', 5121, 34962), WEIGHTS_0=acc(W, 'VEC4', 5121, 34962, norm=True)), indices=acc(F.astype('u4').ravel(), 'SCALAR', 5125, 34963), material=len(mats)))
    orm = pic(s + '_nham'); m = dict(name='M_Abyss_' + name, **({'doubleSided': True} if s in ('canh', 'vai') else {}), pbrMetallicRoughness=dict(baseColorTexture=dict(index=pic(s + '_mau')), metallicRoughnessTexture=dict(index=orm)), normalTexture=dict(index=pic(s + '_noi')), occlusionTexture=dict(index=orm))
    if s in ('mat', 'ngoc'): m.update(emissiveTexture=dict(index=pic(s + '_sang')), emissiveFactor=[1, 1, 1])
    mats.append(m); print(s, 'vertices', len(V), 'triangles', len(F))
rest = ax(x.POS) * S_; bind = ax(x.OFF) * S_; ib = np.tile(np.eye(4, dtype='f4'), (x.N, 1, 1)); ib[:, 3, :3] = -rest
nodes = [dict(name=k, translation=bind[i].tolist()) for i, k in enumerate(x.NAMES)] + [dict(name='SK_Abyss', skin=0, mesh=0)]
for i, a in enumerate(x.PAR):
    if a >= 0: nodes[a].setdefault('children', []).append(i)
Z = np.load(M); clips = [k[2:] for k in Z.files if k.startswith('q_')]; from chieu import CLIPS; clips = [k for k in CLIPS if k in clips]; anims = []; moved = np.zeros(x.N); hull = {}; dirs = np.random.default_rng(2).normal(size=(120, 3)); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True); ext = [ax(np.concatenate(c)[np.unique((np.concatenate(c) @ dirs.T).argmax(0))] - x.POS[i]) * S_ if c else np.zeros((1, 3)) for i, c in enumerate(cloud)]
from scipy.spatial.transform import Rotation as R
for c in clips:
    q = Z['q_' + c].astype('f4') / 32767; q /= np.linalg.norm(q, axis=2, keepdims=True); g = q; b = Z['b_' + c]; F = len(q); tm = acc((np.arange(F) / 30).astype('f4'), 'SCALAR', 5126, lim=True); a = dict(name=c, channels=[], samplers=[])
    def track(i, path, v, typ): a['channels'].append(dict(sampler=len(a['samplers']), target=dict(node=i, path=path))); a['samplers'].append(dict(input=tm, output=acc(v.astype('f4'), typ, 5126), interpolation='LINEAR'))
    track(1, 'translation', b, 'VEC3')
    for i in range(1, x.N):
        v = g[:, i].copy()
        if np.abs(v - [0, 0, 0, 1]).max() < 6e-4: v[:, 0] += 6e-4      # a hair off rest, or Godot drops the track and the bone keeps the last move's pose
        moved[i] = max(moved[i], np.ptp(v, axis=0).max()); track(i, 'rotation', v, 'VEC4')
    anims.append(a); pts = []
    for f in range(0, F, 3):
        Rw = np.zeros((x.N, 3, 3)); P = np.zeros((x.N, 3)); Rw[0] = np.eye(3); L = R.from_quat(q[f]).as_matrix()
        for i in range(1, x.N): k = x.PAR[i]; Rw[i] = Rw[k] @ L[i]; P[i] = b[f] if i == 1 else P[k] + Rw[k] @ bind[i]
        pts.append(np.concatenate([P[i] + ext[i] @ Rw[i].T for i in range(1, x.N) if len(ext[i]) > 1 or np.any(ext[i])]))
    pts = np.concatenate(pts); hull[c] = np.round(pts[np.unique((pts @ dirs.T).argmax(0))] * 1000).astype(int).ravel().tolist()
skin = [dict(name='Rig_Abyss', skeleton=0, joints=list(range(x.N)), inverseBindMatrices=acc(ib, 'MAT4', 5126))]
G = dict(asset=dict(version='2.0', generator='Avalon abyss lord'), scene=0, scenes=[dict(name='Abyss', nodes=[0, x.N])], nodes=nodes, meshes=[dict(name='SK_Abyss', primitives=prims)], skins=skin, materials=mats, textures=texs, images=imgs, samplers=[dict(magFilter=9729, minFilter=9987)], animations=anims, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))]); js = json.dumps(G, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
for k in ('Model', 'QA', 'Preview'): os.makedirs(os.path.join(out, k), exist_ok=True)
glb = out + '/Model/VucSau.glb'
with open(glb, 'wb') as f: f.write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(js) + len(blob), len(js), 0x4e4f534a)); f.write(js); f.write(struct.pack('<I4s', len(blob), b'BIN\0')); f.write(blob)
rows = [[k, x.NAMES[x.PAR[i]] if i else '', int(used[i]), round(float(moved[i]), 4), *np.round(rest[i] * 100, 2).tolist()] for i, k in enumerate(x.NAMES)]
with open(out + '/QA/Rig.csv', 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(['Bone', 'Parent', 'Vertices', 'Motion_range', 'X_cm', 'Y_cm', 'Z_cm']); w.writerows(rows)
z = open(glb, 'rb').read(); n = 6 << 20
for i in range(0, len(z), n): open(out + '/Preview/part%d.js' % (i // n), 'w').write('window.readArmor("' + base64.b64encode(z[i:i + n]).decode() + '");')
P_ = lambda v: np.round(ax(np.asarray(v, float)) * S_, 5).tolist(); g = json.dumps(dict(bytes=len(z), joints=[r[:3] for r in rows], hulls=hull, triangles=tri), separators=(',', ':')); open(out + '/Preview/info.js', 'w', encoding='utf8').write('window.VL=' + g)
if os.path.isdir(here + '/trang'): [shutil.copyfile(here + '/trang/' + a, out + '/' + b_) for a, b_ in (('Xem-Vuc-Sau.html', 'Xem-Vuc-Sau.html'), ('viewer.js', 'Preview/viewer.js'), ('Skills.csv', 'QA/Skills.csv')) if os.path.exists(here + '/trang/' + a)]
print('bones', x.N, 'without skin', [k for k, u in zip(x.NAMES, used) if not u], 'moves', len(clips), 'triangles', tri, 'glb', round(len(z) / 1e6, 1), 'MB')
