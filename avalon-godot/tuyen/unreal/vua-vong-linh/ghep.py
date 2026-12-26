"""Put the new bones, weights and moves into the king's own .glb; its mesh and 4K textures are copied as they are.   ghep.py <old .glb> <out dir>   (python with numpy and scipy)"""
import sys, os, json, struct, csv, base64, shutil, numpy as np
old, out = sys.argv[1:]; here = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, here); import xuong_moi as xm
b = open(old, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = memoryview(b)[28 + n:]; blob = bytearray(); views, accs = [], []
def raw(i): v = J['bufferViews'][i]; o = v.get('byteOffset', 0); return B[o:o + v['byteLength']]
def arr(i): a = J['accessors'][i]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(raw(a['bufferView']), t, a['count'] * k, a.get('byteOffset', 0)).reshape(-1, k)
def view(x, target=None): views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(x), **({'target': target} if target else {}))); blob.extend(x); blob.extend(bytes(-len(blob) % 4)); return len(views) - 1
def acc(x, typ, comp, target=None, lim=False, norm=False): x = np.ascontiguousarray(x); assert np.isfinite(x).all(); m = x.reshape(len(x), -1); accs.append(dict(bufferView=view(x.tobytes(), target), componentType=comp, type=typ, count=len(x), **(dict(min=m.min(0).tolist(), max=m.max(0).tolist()) if lim else {}), **({'normalized': True} if norm else {}))); return len(accs) - 1
def keep(i, target): a = dict(J['accessors'][i]); a['bufferView'] = view(raw(a['bufferView']), target); accs.append(a); return len(accs) - 1
prims = J['meshes'][0]['primitives']; old_names = [J['nodes'][i]['name'] for i in J['skins'][0]['joints']]; assert old_names == xm.OLD['names'], 'this .glb is not the first version of the king'
FIRST = (919689, 935695, 4460, 5952); secs = []
for i, p in enumerate(prims): a = p['attributes']; P = arr(a['POSITION']); assert 0 <= len(P) - FIRST[i] < 3000, ('the mesh is not the one this skeleton was made for', i, len(P)); secs.append((P, arr(a['TEXCOORD_0']), arr(a['JOINTS_0']).astype(int), arr(a['WEIGHTS_0']).astype(float)))
cut = [tuple(x[:f] for x in s) for s, f in zip(secs, FIRST)]; rig = xm.skeleton(*cut[1]); known = json.load(open(here + '/xuong.json')); assert rig['names'] == known['names']; far = max(np.abs(np.array(rig['pos'][k]) - known['pos'][k]).max() for k in rig['names']); print('joints against the solved skeleton, furthest', round(float(far), 3), 'cm'); assert far < .5; rig = known
W = []
for s, (j, w), f in zip(secs, xm.weights(cut, rig), FIRST): m = len(s[0]) - f; W.append(xm.tail(s[0], (np.concatenate([j, np.zeros((m, 4), j.dtype)]), np.concatenate([w, np.zeros((m, 4), w.dtype)])), f))
names = rig['names']; N = len(names); idx = {k: i for i, k in enumerate(names)}; rest = np.array([rig['pos'][k] for k in names]) / 100; par = [idx[rig['parents'][k]] if rig['parents'][k] else -1 for k in names]; bind = np.array([rest[i] - (rest[a] if a >= 0 else 0) for i, a in enumerate(par)])
for im in J['images']: im['bufferView'] = view(raw(im['bufferView']))
used = np.zeros(N, int)
for p, (j, w) in zip(prims, W):
    p['attributes'] = {k: keep(a, 34962) for k, a in p['attributes'].items() if k not in ('JOINTS_0', 'WEIGHTS_0')}; p['attributes'].update(JOINTS_0=acc(j, 'VEC4', 5123, 34962), WEIGHTS_0=acc(w, 'VEC4', 5126, 34962)); p['indices'] = keep(p['indices'], 34963)
    for k in range(4): used += np.bincount(j[w[:, k] > 0, k], minlength=N)
ib = np.tile(np.eye(4, dtype='f4'), (N, 1, 1)); ib[:, 3, :3] = -rest; J['skins'] = [dict(name='Rig_VongLinh', skeleton=0, joints=list(range(N)), inverseBindMatrices=acc(ib, 'MAT4', 5126))]
J['nodes'] = [dict(name=k, translation=bind[i].tolist()) for i, k in enumerate(names)] + [dict(name='SK_VongLinh', skin=0, mesh=0)]; J['scenes'] = [dict(name='VongLinh', nodes=[0, N])]
for i, a in enumerate(par):
    if a >= 0: J['nodes'][a].setdefault('children', []).append(i)
D = np.load(here + '/dong-tac.npz'); clips = [k[2:] for k in D.files if k.startswith('q_')]; J['animations'] = []; moved = np.zeros(N)
def off(c, i): q = D['q_' + c][:, i] / 32767; return abs(q - [0, 0, 0, 1]).max() > 3e-4, abs(D['t_' + c][:, i] / 5000 - bind[i]).max() > 3e-4, abs(D['s_' + c][:, i] - 1).max() > 2e-3
live = np.array([np.any([off(c, i) for c in clips], 0) for i in range(N)])      # a bone moved by any move is written in every move, so none is left standing where the last one put it
for c in clips:
    q, t, s = D['q_' + c], (D['t_' + c] / 5000).astype('f4'), D['s_' + c].astype('f4'); F = len(q); a = dict(name=c, channels=[], samplers=[]); tm = acc((np.arange(F) / 30).astype('f4'), 'SCALAR', 5126, lim=True)
    for i in range(N):
        Q = q[:, i].astype('f4'); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
        for path, x, d, typ in (('rotation', Q, [0, 0, 0, 1], 'VEC4'), ('translation', t[:, i], bind[i], 'VEC3'), ('scale', s[:, i], [1, 1, 1], 'VEC3')):
            if not live[i, ('rotation', 'translation', 'scale').index(path)]: continue
            if abs(x - np.array(d)).max() < 6e-4: x = x.copy(); x[:, 0] += 6e-4      # half a millimetre off rest, or Godot drops the track and the bone keeps the last move's pose
            if abs(x - x[0]).max() < 2.5e-4: k = acc(x[[0, -1]], typ, 5126); ti = acc(np.array([0, (F - 1) / 30], 'f4'), 'SCALAR', 5126, lim=True)
            else: k = acc(x, typ, 5126); ti = tm
            moved[i] = max(moved[i], float(np.ptp(x, axis=0).max())); a['channels'].append(dict(sampler=len(a['samplers']), target=dict(node=i, path=path))); a['samplers'].append(dict(input=ti, output=k, interpolation='LINEAR'))
    J['animations'].append(a)
J['bufferViews'], J['accessors'], J['buffers'] = views, accs, [dict(byteLength=len(blob))]; J['asset']['generator'] = 'Vua Vong Linh | re-rigged'; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
for k in ('Model', 'QA', 'Preview'): os.makedirs(os.path.join(out, k), exist_ok=True)
glb = os.path.join(out, 'Model', 'VongLinh.glb')
with open(glb, 'wb') as f: f.write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(js) + len(blob), len(js), 0x4e4f534a)); f.write(js); f.write(struct.pack('<I4s', len(blob), b'BIN\0')); f.write(blob)
rows = [[k, rig['parents'][k], int(used[i]), round(float(moved[i]), 5), *np.round(rest[i] * 100, 2).tolist()] for i, k in enumerate(names)]
with open(os.path.join(out, 'QA', 'Rig.csv'), 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(['Bone', 'Parent', 'Vertices', 'Motion_range', 'X_cm', 'Y_cm', 'Z_cm']); w.writerows(rows)
z = open(glb, 'rb').read(); n = 6 << 20; tri = sum(J['accessors'][p['indices']]['count'] // 3 for p in prims)
for i in range(0, len(z), n): open(os.path.join(out, 'Preview', 'part%d.js' % (i // n)), 'w').write('window.readArmor("' + base64.b64encode(z[i:i + n]).decode() + '");')
open(os.path.join(out, 'Preview', 'info.js'), 'w', encoding='utf8').write('window.VL=' + json.dumps(dict(bytes=len(z), joints=[r[:3] for r in rows], hulls=json.load(open(here + '/khung-hinh.json')), triangles=tri), separators=(',', ':')))
if os.path.isdir(here + '/trang'): [shutil.copyfile(os.path.join(here, 'trang', a), os.path.join(out, b_)) for a, b_ in (('Xem-Vong-Linh.html', 'Xem-Vong-Linh.html'), ('viewer.js', 'Preview/viewer.js'), ('Skills.csv', 'QA/Skills.csv'))]
print('bones', N, 'without skin', [k for k, u in zip(names, used) if not u], 'moves', len(clips), 'triangles', tri, 'glb', round(len(z) / 1e6, 1), 'MB')
