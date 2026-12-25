"""Cai walks, step 2, plain Python on the PC: the cloak swings through every motion.   python ao.py CAI_MOI/lam
lam/di.json (from chuyen.py: Cai's bones through each motion, as Unreal has them) -> lam/di_ao.json: where the bones of the cloak are, against the breast"""
import sys, json, os, subprocess, time, numpy as np
from scipy.spatial.transform import Rotation as Ro
D = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(D); T0 = time.time(); J = json.load(open(D + '/di.json')); names, par = J['names'], J['parents']; TALL = J['tall']
def mat(a): a = np.asarray(a, float).reshape(-1, len(names), 7); M = np.zeros(a.shape[:2] + (4, 4)); M[..., :3, :3] = Ro.from_quat(a[..., 3:].reshape(-1, 4)).as_matrix().reshape(a.shape[:2] + (3, 3)); M[..., :3, 3] = a[..., :3]; M[..., 3, 3] = 1; return M
REF = mat(J['ref'])[0]; S = np.diag([100 * TALL, -100 * TALL, 100 * TALL, 1.]); SI = np.linalg.inv(S); Q = np.load(D + '/than.npz'); mine = [n.rsplit('_', 1)[0] for n in Q['names']]; G0 = Q['G0'].astype(float)
def whole(a):      # from bone against bone to the whole body, and the body kept on the spot
    L = mat(a); G = L.copy()
    for i, p in enumerate(par):
        if p >= 0: G[:, i] = G[:, p] @ L[:, i]
    r = names.index('root'); return np.linalg.inv(G[:, r]) @ np.eye(4) if 0 else G - np.concatenate([np.zeros((len(G), 1, 4, 3)), (G[:, [r]][..., 3:] - G[:1, [r]][..., 3:]) * [[1], [1], [0], [0]]], -1)
clips = {}; LIKE = {c: q['like'] for c, q in J['clips'].items() if q.get('like')}; PART = [a[4:] for a in sys.argv if a.startswith('chi=')]      # chi=NAME_: only the clips so called
for c, q in J['clips'].items():
    if c in LIKE: continue
    if PART and not c.startswith(tuple(PART)): clips[c] = whole(q['pose']); continue
    G = whole(q['pose']); DM = SI @ G @ np.linalg.inv(REF) @ S; clips[c] = G; at = [names.index(n) if n in names else names.index('body_joint_0') for n in mine]
    AN = DM[:, at] @ G0; np.savez_compressed('%s/di_%s.npz' % (D, c), anim=AN.astype('f4'), speed=q['speed'], round=q['round']); h, f = AN[:, mine.index('head'), :3, 3], AN[:, [mine.index(k) for k in ('lFoot', 'rFoot')], 2, 3]
    print('%s %d frames, head %.2f..%.2f m high, lowest foot %.3f, a foot rises to %.2f' % (c, len(AN), h[:, 2].min(), h[:, 2].max(), f.min(), f.max()), flush=True)
    if c in ('walk', 'jog'):      # the steps must be even: when each foot is farthest forward, and how far apart those moments are
        e = []
        for k in ('lFoot', 'rFoot'): y = -(AN[:-1, mine.index(k), 1, 3] - AN[:-1, mine.index('pelvis'), 1, 3]); n_ = len(y); e += [(i / 30, k[0]) for i in range(n_) if y[i] == max(y[(i + j) % n_] for j in range(-6, 7))]
        e.sort(); T_ = (len(AN) - 1) / 30; g = [round(((e[(i + 1) % len(e)][0] - e[i][0]) % T_) * 1000) for i in range(len(e))]; print('  steps %s, ms apart %s' % (''.join(q[1] for q in e), g), flush=True)
RUN = "import sys, runpy; sys.path[:0] = [%s]; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')" % ', '.join(repr(p) for p in sys.path if p); todo = [c for c in clips if (not PART or c.startswith(tuple(PART))) and ('co' not in sys.argv or not os.path.exists('%s/di_%s_ao.npy' % (D, c)))]; ps = {}; bad = []
while todo or ps:      # three at a time
    while todo and len(ps) < 3: c = todo.pop(0); ps[c] = subprocess.Popen([sys.executable, '-c', RUN, HERE + '/xuong.py', D, 'di=' + c], cwd=HERE, stdout=open('%s/di_%s.log' % (D, c), 'w'), stderr=subprocess.STDOUT)
    for c in [c for c, p in ps.items() if p.poll() is not None]: r = ps.pop(c).returncode; r and bad.append(c); print('%s %d %.0fs %s' % (c, r, time.time() - T0, open('%s/di_%s.log' % (D, c)).read().strip().split('\n')[-1][:160]), flush=True)
    time.sleep(.5)
if bad: sys.exit('failed: %s' % bad)
if any(not os.path.exists('%s/di_%s_ao.npy' % (D, c)) for c in clips): print('%.0fs, more to come: %s' % (time.time() - T0, [c for c in clips if not os.path.exists('%s/di_%s_ao.npy' % (D, c))])); sys.exit()
import pickle, re; src = open(HERE + '/goi.py').read(); from vai import *      # the bones of the cloak are laid as goi.py lays them
X = pickle.load(open(D + '/xuong.pkl', 'rb')); bind = X['bind']; H, M = bind.shape[:2]; exec(src[src.index('br = np.round'):src.index('\ndef frames')].replace('C = X', '#')); exec(src[src.index('def frames(g):'):src.index('\nCB = frames')])
CB = frames(bind)[br][:, bc].reshape(-1, 4, 4); cape = ['cape_%02d_%02d' % (i, j) for i in range(len(br)) for j in range(len(bc))]; ch = names.index('chest'); at = [names.index(n) for n in cape]; out = dict(names=cape, clips={})
if 'ref' in J: e = np.abs((S @ CB @ [0, 0, 0, 1.])[:, :3] - REF[at][:, :3, 3]).max(); print('cloak bones where Unreal has them, within %.2f cm' % e)
for c, G in clips.items():
    CA = frames(np.load('%s/di_%s_ao.npy' % (D, c)).astype(float))[:, br][:, :, bc].reshape(len(G), -1, 4, 4); W = S @ CA @ np.linalg.inv(CB) @ SI @ REF[at]; L = np.linalg.inv(G[:, [ch]]) @ W; q = Ro.from_matrix(L[..., :3, :3].reshape(-1, 3, 3)).as_quat().reshape(L.shape[:2] + (4,)); s = np.cumprod(np.concatenate([np.ones((1, len(at))), np.where((q[1:] * q[:-1]).sum(-1) < 0, -1, 1)]), 0); q *= s[..., None]
    out['clips'][c] = np.round(np.concatenate([L[..., :3, 3], q], -1), 5).tolist(); z = CA[:, -16:, :3, 3]; print('%s: the hem %.2f..%.2f m behind, %.2f..%.2f m high' % (c, z[..., 1].mean(1).min(), z[..., 1].mean(1).max(), z[..., 2].min(), z[..., 2].max()))
out['clips'].update({c: out['clips'][l] for c, l in LIKE.items()}); json.dump(out, open(D + '/di_ao.json', 'w')); print('%.0fs done' % (time.time() - T0))
