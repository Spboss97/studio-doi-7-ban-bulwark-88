"""Cai's way of moving, step 1 (cloud trial): the upper body's poses of the game before, on Cai's own bones, for Godot. The legs are not here: di_cai.gd puts every step itself.
python mau.py CAI.glb WORK_DIR [kiem|dao|riu|thuong|cung|gay]   (WORK_DIR/tho from quai.gd, WORK_DIR/vu_khi.json) -> WORK_DIR/mau.json"""
import sys, json, struct, os, re; import numpy as np; from scipy.spatial.transform import Rotation as Ro
GLB, D = sys.argv[1], os.path.abspath(sys.argv[2]); KIT = sys.argv[3] if len(sys.argv) > 3 else 'kiem'; b = open(GLB, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); N = j['nodes']; pa = {c: i for i, x in enumerate(N) for c in x.get('children', [])}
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
S_ = g['SETS']      # with another weapon: the same names of motions, so that di_cai.gd need not care, and the places where the things rest
S_['thuong'] = dict(S_['riu'], blows=(('thrust', None), ('swing', .42), ('rise', .40)), low=-42, high=30)
K = S_[KIT]; tail = dict(kiem='_kiem', dao='_dao', riu='_nang', thuong='_nang', cung='_cung', gay='')[KIT]; bare = dict(K, hold='', both=0); OUT = {}
KEPT = dict(kiem=('kiem', 'bao_kiem', 'moc'), dao=('dao_l', 'dao_r', 'bao_dao_l', 'bao_dao_r', 'moc_dao'), riu=('riu', 'day', 'vong_riu'), thuong=('thuong', 'day'), cung=('cung', 'day', 'vong_cung', 'ong_ten', 'moc_ten'), gay=())[KIT]
for name, src_ in dict(idle_kiem='idle' + tail, hit_kiem='hit' + tail, **{k: b_ for k, (b_, _) in zip(('slash1', 'slash2', 'stab'), K['blows'])}, dash_kiem='dash' + tail, walk_kiem='walk' + tail, run_kiem='run' + tail, die_kiem='die' + tail).items(): OUT[name] = g['carry'](src_, K)
if KIT == 'kiem': OUT['drink_kiem'] = g['carry']('drink_kiem', K)
for name in ('idle_tay', 'walk_tay', 'run_tay'): OUT[name] = g['carry'](name, bare)
g['J']['clips'] = dict(idle=dict(pose=[[seven(M) for M in OUT['idle_tay'][0]]])); exec(src[a:z], g); F, take, end = g['draws'](KIT, K, OUT['idle_kiem'][0]); OUT['rut'] = F
some = ['pelvis_01'] + [k for k in g['MAP']] + sorted(g['CUR']['l'][1.]) + sorted(g['CUR']['r'][1.]); ii = [names.index(s) for s in some]
def godot(L): M = C @ L @ C; q = Ro.from_matrix(M[..., :3, :3].reshape(-1, 3, 3)).as_quat().reshape(M.shape[:-2] + (4,)); return M[..., :3, 3] / 100, q
def soft(q):      # an arm that flips over from one picture to the next in the game before (up to 160 degrees) turns over a few pictures instead
    from scipy.ndimage import gaussian_filter1d as ga
    for b_, nme in enumerate(some):
        if nme[1:] not in ('Collar', 'Shldr', 'ForeArm', 'Hand') or len(q) < 5: continue
        for turn in range(3):
            x = q[:, b_].copy()
            for f in range(1, len(x)): x[f] *= 1 if x[f] @ x[f - 1] >= 0 else -1
            d = np.degrees(2 * np.arccos(np.clip(np.abs((x[1:] * x[:-1]).sum(1)), 0, 1))); hot = np.r_[d, 0] > 42; hot |= np.r_[0, d] > 42
            if not hot.any(): break
            m = np.clip(ga(hot.astype(float), 1.2) * 2.5, 0, 1)[:, None]; m[0] = m[-1] = 0; y = ga(x, 1.3, axis=0, mode='nearest'); x = x * (1 - m) + y * m; q[:, b_] = x / np.linalg.norm(x, axis=1, keepdims=True)
    return q
clips = {}
for k, L in OUT.items(): p, q = godot(np.asarray(L)[:, ii]); q = soft(q); W_ = g['world'](np.asarray(L)); clips[k] = dict(feet=[[[round(float(v), 4) for v in (w[names.index(s + 'Toe')][0, 3] / 100, w[names.index(s + 'Toe')][1, 3] / 100)] for s in 'lr'] for w in W_], n=len(p), hip=np.round(p[:, 0], 5).ravel().tolist(), rot=np.round(q, 5).ravel().tolist()); print(k, len(p), 'hips', np.round(p[:, 0].min(0), 2), np.round(p[:, 0].max(0), 2))
def fist(s):
    H = C @ g['HELD'][s] @ C; H[:3, 3] /= 100; return dict(at=H[:3, 3].tolist(), quat=Ro.from_matrix(H[:3, :3]).as_quat().tolist())
T = json.load(open(D + '/vu_khi.json')); blows = {k: t_ if t_ else .42 * (len(OUT[k]) - 1) / 30 for k, (_, t_) in zip(('slash1', 'slash2', 'stab'), K['blows'])}
json.dump(dict(bones=some, clips=clips, held=fist('r'), held_l=fist('l'), kit=KIT, rest={k: T[k] for k in KEPT}, take=take, draws=end, strike=blows, nock={k: K.get('nock', {}).get(b_) for k, (b_, _) in zip(('slash1', 'slash2', 'stab'), K['blows'])}), open(D + '/mau.json', 'w')); print('held', fist('r'), take, end, blows)
