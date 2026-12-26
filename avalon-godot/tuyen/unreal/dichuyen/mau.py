"""Cai's way of moving, step 1 (cloud trial): the upper body's poses of the game before, on Cai's own bones, for Godot. The legs are not here: di_cai.gd puts every step itself.
python mau.py CAI.glb WORK_DIR   (WORK_DIR/tho from quai.gd, WORK_DIR/vu_khi.json) -> WORK_DIR/mau.json"""
import sys, json, struct, os, re; import numpy as np; from scipy.spatial.transform import Rotation as Ro
GLB, D = sys.argv[1], os.path.abspath(sys.argv[2]); b = open(GLB, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); N = j['nodes']; pa = {c: i for i, x in enumerate(N) for c in x.get('children', [])}
keep = [i for i in range(len(N)) if N[i]['name'] != 'Cai' and not N[i]['name'].startswith('cape')]; keep.sort(key=lambda i: (N[i]['name'] != 'root', i)); names = [N[i]['name'] for i in keep]; at = {i: k for k, i in enumerate(keep)}
G = {}
def glob(i):
    if i in G: return G[i]
    M = np.eye(4); x = N[i]; M[:3, :3] = Ro.from_quat(x.get('rotation', [0, 0, 0, 1])).as_matrix(); M[:3, 3] = x.get('translation', [0, 0, 0]); G[i] = glob(pa[i]) @ M if i in pa else M; return G[i]
C = np.eye(4); C[:3, :3] = [[1, 0, 0], [0, 0, 1], [0, 1, 0]]
def ue(M): M = C @ M @ C; M = M.copy(); M[:3, 3] *= 100; return M
REF = [ue(glob(i)) for i in keep]; par = [at.get(pa.get(i, -1), -1) for i in keep]; par[names.index('abdomen_012')] = names.index('pelvis_01')      # the trunk goes with the hips
seven = lambda M: [*M[:3, 3], *Ro.from_matrix(M[:3, :3]).as_quat()]; json.dump(dict(names=names, parents=par, ref=[seven(M) for M in REF], clips={}), open(D + '/di.json', 'w'))
src = open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/di/danh.py').read(); a = src.index('F_ = np.diag'); z = src.index('CL, NOTE'); g = dict(__file__=D + '/danh.py', __name__='danh'); sys.argv = ['danh.py', D]; exec(src[:a], g)
K = g['SETS']['kiem']; bare = dict(K, hold=''); OUT = {}
for name, q in (('idle_kiem', K), ('hit_kiem', K), ('slash1', K), ('slash2', K), ('stab', K), ('dash_kiem', K), ('walk_kiem', K), ('run_kiem', K), ('drink_kiem', K), ('die_kiem', K), ('idle_tay', bare), ('walk_tay', bare), ('run_tay', bare)): OUT[name] = g['carry'](name, q)
g['J']['clips'] = dict(idle=dict(pose=[[seven(M) for M in OUT['idle_tay'][0]]])); exec(src[a:z], g); F, take, end = g['draws']('kiem', K, OUT['idle_kiem'][0]); OUT['rut'] = F
some = ['pelvis_01'] + [k for k in g['MAP']] + sorted(g['CUR']['l'][1.]) + sorted(g['CUR']['r'][1.]); ii = [names.index(s) for s in some]
def godot(L): M = C @ L @ C; q = Ro.from_matrix(M[..., :3, :3].reshape(-1, 3, 3)).as_quat().reshape(M.shape[:-2] + (4,)); return M[..., :3, 3] / 100, q
clips = {}
for k, L in OUT.items(): p, q = godot(np.asarray(L)[:, ii]); W_ = g['world'](np.asarray(L)); clips[k] = dict(feet=[[[round(float(v), 4) for v in (w[names.index(s + 'Toe')][0, 3] / 100, w[names.index(s + 'Toe')][1, 3] / 100)] for s in 'lr'] for w in W_], n=len(p), hip=np.round(p[:, 0], 5).ravel().tolist(), rot=np.round(q, 5).ravel().tolist()); print(k, len(p), 'hips', np.round(p[:, 0].min(0), 2), np.round(p[:, 0].max(0), 2))
H = C @ g['HELD']['r'] @ C; H[:3, 3] /= 100; T = json.load(open(D + '/vu_khi.json')); 
json.dump(dict(bones=some, clips=clips, held=dict(at=H[:3, 3].tolist(), quat=Ro.from_matrix(H[:3, :3]).as_quat().tolist()), rest={k: T[k] for k in ('kiem', 'bao_kiem', 'moc')}, take=take, draws=end, strike=dict(K['blows'])), open(D + '/mau.json', 'w')); print('held', H.round(3).tolist(), take, end)
