"""Cai fights, step 1, plain Python on the PC: the sword moves of the game before (tho/cu.raw, by quai.gd) carried over to Cai's bones; the drawing and the putting away of the sword are made here.   python danh.py CAI_MOI/lam
lam/di.json gets more clips: k_idle (on guard), rut (draws), cat (puts away), slash1 slash2 stab hit; k_walk k_jog k_jump k_fall k_land (his own motions, the sword in his fist). lam/danh.json: how the sword lies in his hand"""
import sys, json, os, numpy as np; from scipy.spatial.transform import Rotation as Ro, Slerp
D = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(D + '/di.json')); names, par = J['names'], J['parents']; ix = {n: i for i, n in enumerate(names)}; NB = len(names); FPS = 30
u = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def mat(a): a = np.asarray(a, float).reshape(-1, NB, 7); M = np.zeros(a.shape[:2] + (4, 4)); M[..., :3, :3] = Ro.from_quat(a[..., 3:].reshape(-1, 4)).as_matrix().reshape(a.shape[:2] + (3, 3)); M[..., :3, 3] = a[..., :3]; M[..., 3, 3] = 1; return M
def world(L): G = L.copy(); [G.__setitem__((slice(None), i), G[:, p] @ L[:, i]) for i, p in enumerate(par) if p >= 0]; return G
REF = mat(J['ref'])[0]; inv = np.linalg.inv; LREF = np.stack([inv(REF[p]) @ REF[i] if p >= 0 else REF[i] for i, p in enumerate(par)]); P0 = REF[:, :3, 3]; R0 = REF[:, :3, :3]
def between(a, b): a, b = u(a), u(b); v = np.cross(a, b); s = np.linalg.norm(v); return np.eye(3) if s < 1e-7 else Ro.from_rotvec(v / s * np.arctan2(s, a @ b)).as_matrix()
about = lambda ax, deg: Ro.from_rotvec(u(ax) * np.radians(deg)).as_matrix(); mid = lambda A, B, t: Slerp([0, 1], Ro.from_matrix(np.stack([A, B])))([t]).as_matrix()[0]
# --- the old bones: at rest all unturned; Godot x, y up, z ahead -> Unreal x, z ahead (y), y up (z)
q = json.load(open(HERE + '/tho/nguoi.json'))['cu']; raw = np.memmap(HERE + '/tho/cu.raw', 'u1', 'r'); C = np.array([[1., 0, 0], [0, 0, 1], [0, 1, 0]]); old = {n: i for i, n in enumerate(q['bones'])}; off = np.array(q['off']); op = q['parents']; O0 = np.zeros((len(op), 3))
for i, p in enumerate(op): O0[i] = off[i] + (O0[p] if p >= 0 else 0)
def clip(m):
    steps, _ = q['moves'][m]; a, b = q['at']['m_' + m]; v = np.frombuffer(raw[a:a + b].tobytes(), '<f4').reshape(steps, len(op), 7).astype(float); L = np.zeros((steps, len(op), 4, 4)); L[..., :3, :3] = Ro.from_quat(v[..., :4].reshape(-1, 4)).as_matrix().reshape(steps, len(op), 3, 3); L[..., :3, 3] = v[..., 4:]; L[..., 3, 3] = 1; G = L.copy()
    for i, p in enumerate(op):
        if p >= 0: G[:, i] = G[:, p] @ L[:, i]
    return C @ G[..., :3, :3] @ C, G[..., :3, 3] @ C.T * 100
O0 = O0 @ C.T * 100; S = lambda s: s.upper()
MAP = {'abdomen': 'spine', 'abdomen2': 'spine_002', 'chest': 'chest', 'neck': 'neck', 'head': 'head'}; ALIGN = {}
for s in 'lr':
    for a, b, a2, b2 in (('Collar', None, 'clavi', None), ('Shldr', 'ForeArm', 'arm', 'fore'), ('ForeArm', 'Hand', 'fore', 'hand'), ('Thigh', 'Shin', 'thigh', 'shin'), ('Shin', 'Foot', 'shin', 'foot'), ('Foot', None, 'foot', None), ('Toe', None, 'toe', None)):
        MAP[s + a] = a2 + S(s); ALIGN[s + a] = between(P0[ix[s + b]] - P0[ix[s + a]], O0[old[b2 + S(s)]] - O0[old[a2 + S(s)]]) if b else np.eye(3)
    fr = lambda h, m, i, p: (lambda f, w: (lambda k: np.stack([f, k, np.cross(f, k)], 1))(u(w - f * (w @ f))))(u(m - h), i - p)
    ALIGN[s + 'Hand'] = fr(O0[old['hand' + S(s)]], O0[old['fing' + S(s)]], O0[old['f_index_01_' + S(s)]], O0[old['f_pinky_01_' + S(s)]]) @ fr(P0[ix[s + 'Hand']], P0[ix[s + 'Mid1']], P0[ix[s + 'Index1']], P0[ix[s + 'Pinky1']]).T; MAP[s + 'Hand'] = 'hand' + S(s)
# --- a fist
def curls(s, k):      # each finger bone's turn, seen from the hand at rest
    out = {}; bend = sum(u(P0[ix[s + f + '3']] - P0[ix[s + f + '2']]) - u(P0[ix[s + f + '2']] - P0[ix[s + f + '1']]) for f in ('Index', 'Mid', 'Ring', 'Pinky')); fw = u(P0[ix[s + 'Mid1']] - P0[ix[s + 'Hand']]); ac = u(P0[ix[s + 'Index1']] - P0[ix[s + 'Pinky1']]); n = u(np.cross(fw, ac)); n = n * np.sign(n @ bend)
    for f, degs in (('Index', (62, 78, 45)), ('Mid', (68, 82, 48)), ('Ring', (72, 82, 48)), ('Pinky', (76, 78, 45)), ('Thumb', (18, 34, 38))):
        Q = np.eye(3)
        for j, d in enumerate(degs):
            b = s + f + str(j + 1); d0 = u(P0[ix[s + f + str(min(j + 2, 3))]] - P0[ix[s + f + str(min(j + 1, 2))]]); ax = np.cross(d0, n) if f != 'Thumb' else np.cross(d0, u(n * .75 - ac * .75 - fw * .1)); Q = Q @ about(ax, d * k); out[b] = Q.copy()
    return out, n, ac, fw
FIST, PALM, ACROSS, FORE = curls('r', 1.); LOOSE = curls('l', .30)[0]; PRE = {b: '%s_x' % b for b in ()}
def solve(turn, hips, fist=1.):
    """turn: {bone: how it is turned against its rest, in the world}; the others keep to their parents. -> local matrices"""
    G = np.zeros((NB, 4, 4)); L = np.zeros((NB, 4, 4)); cur = {**{b: ('rHand', v) for b, v in FIST.items()}, **{b: ('lHand', v) for b, v in LOOSE.items()}}
    for i, n in enumerate(names):
        p = par[i]; G[i] = (G[p] @ LREF[i]) if p >= 0 else REF[i]
        if n == 'pelvis_01': G[i][:3, 3] = hips
        if n in turn: G[i][:3, :3] = turn[n] @ R0[i]
        elif n in cur:
            h, v = cur[n]; k = 1. if h == 'lHand' else fist; G[i][:3, :3] = turn[h] @ (mid(np.eye(3), v, k) if k < 1 else v) @ R0[i]
        L[i] = inv(G[p]) @ G[i] if p >= 0 else G[i]
    return L, G
def arm(turn, G, s, to, hint, up=('Shldr', 'ForeArm', 'Hand')):      # two bones reach for a place; hint: where the joint between goes
    a, b, c = (ix[s + k] for k in up); A = G[a][:3, 3]; la, lb = np.linalg.norm(P0[b] - P0[a]), np.linalg.norm(P0[c] - P0[b]); v = to - A; d = min(np.linalg.norm(v), (la + lb) * .998); v = u(v); x = (la * la - lb * lb + d * d) / (2 * d); h = hint - v * (hint @ v); E = A + v * x + u(h) * np.sqrt(max(la * la - x * x, 0)); W = A + v * d
    for n, i, j, f, t in ((s + up[0], a, b, A, E), (s + up[1], b, c, E, W)): was = turn[n] @ (P0[j] - P0[i]); turn[n] = between(was, t - f) @ turn[n]
    return np.linalg.norm(to - A) - d
# --- the sword in the fist
rel = lambda b: inv(REF[ix['rHand']])[:3, :3]
_, Gf = solve({**{b: np.eye(3) for b in MAP}, 'pelvis_01': np.eye(3)}, P0[ix['pelvis_01']]); pts = np.array([Gf[ix['r%s%d' % (f, j)]][:3, 3] for f in ('Mid', 'Ring', 'Index') for j in (1, 2, 3)]); centre = pts.mean(0) + PALM * .4; tips = Gf[ix['rMid3']][:3, 3]
RI, PI_ = clip('idle_kiem'); hr, it = old['handR'], old['itemR']; K0 = RI[0, hr].T @ RI[0, it]; H_ = Gf[ix['rHand']]
shaft = u(ALIGN['rHand'].T @ K0 @ np.array([0, 1., 0])); hinge = u(ACROSS); print('shaft against the line of the knuckles: %.0f degrees' % np.degrees(np.arccos(abs(shaft @ hinge)))); shaft = u(shaft * .35 + hinge * np.sign(shaft @ hinge) * .65); edge = u(FORE - shaft * (FORE @ shaft))      # it lies across the palm, its edge the way the knuckles look
def held():      # the weapon's own axes (x side, -y (Unreal +y) edge, z shaft) in the world at rest, then against the hand
    Z = shaft; Y = edge; X = np.cross(Y, Z); W = np.eye(4); W[:3, :3] = np.stack([X, Y, Z], 1); W[:3, 3] = centre; return inv(H_) @ W
HELD = held(); DW = R0[ix['rHand']] @ HELD[:3, :3]      # the weapon as the hand at rest holds it
def wanted(D_item): return D_item @ np.stack([np.cross([0, 0, -1.], [0, 1., 0]), [0, 0, -1.], [0, 1., 0]], 1)      # old: shaft ahead, edge down, when nothing is turned
# --- an old clip on his bones
hipO = O0[old['hips']]; legO = np.linalg.norm(O0[old['thighL']] - O0[old['shinL']]) + np.linalg.norm(O0[old['shinL']] - O0[old['footL']]); legN = np.linalg.norm(P0[ix['lThigh']] - P0[ix['lShin']]) + np.linalg.norm(P0[ix['lShin']] - P0[ix['lFoot']]); K = legN / legO; HIP = P0[ix['pelvis_01']]; print('his legs are %.2f of the old ones' % K)
def carry(m):
    R, P = clip(m); out = []; short_ = 0
    for t in range(len(R)):
        turn = {b: R[t, old[o]] @ ALIGN.get(b, np.eye(3)) for b, o in MAP.items()}; turn['pelvis_01'] = R[t, old['hips']]; turn['rHand'] = wanted(R[t, it]) @ DW.T; hips = HIP + (P[t, old['hips']] - hipO) * K; _, G = solve(turn, hips)
        for s in 'lr': fo = P0[ix[s + 'Foot']] + (P[t, old['foot' + S(s)]] - O0[old['foot' + S(s)]]) * K; short_ = max(short_, arm(turn, G, s, fo, turn[s + 'Shin'] @ np.array([0, 1., 0]), ('Thigh', 'Shin', 'Foot')))
        out.append(solve(turn, hips)[0])
    print('%s: %d frames, a foot misses its place by %.1f cm at most' % (m, len(out), short_)); return np.array(out)
CL = {}; CL['k_idle'] = carry('idle_kiem'); g0 = CL['k_idle'][0]
for a, b in (('slash1', 'slash1'), ('slash2', 'slash2'), ('stab', 'stab'), ('hit', 'hit_kiem')):
    L = carry(b); n = len(L); w = lambda t: 1 - min(1, sm(0, 3, t), sm(n - 1, n - 4, t))      # begins and ends just as he stands on guard
    CL[a] = np.array([[l if abs(w(t)) < 1e-6 else np.block([[mid(l[:3, :3], g[:3, :3], w(t)), (l[:3, 3:] * (1 - w(t)) + g[:3, 3:] * w(t))], [np.array([[0, 0, 0, 1.]])]]) for l, g in zip(F, g0)] for t, F in enumerate(L)])
# --- he draws: the hand goes to the hilt, takes it, brings it out along the sheath and up, and stands on guard
RESTS = json.load(open(HERE + '/vu_khi.json'))['kiem']; F_ = np.diag([1., -1, 1]); SH = np.eye(4); SH[:3, :3] = F_ @ np.array(RESTS['turn']) @ F_; SH[:3, 3] = np.array(RESTS['at']) * [100, -100, 100]; pel = 'pelvis_01'; SHP = inv(REF[ix[pel]]) @ SH      # the sheathed sword, against the hips
mine = mat(J['clips']['idle']['pose'])[0]; Gi, Gg = world(mine[None])[0], world(g0[None])[0]; TAKE, OUT_, END = 9, 15, 23; F = []; over = 0
blend = lambda A, B, k: np.array([np.block([[mid(a[:3, :3], b[:3, :3], k), a[:3, 3:] * (1 - k) + b[:3, 3:] * k], [np.array([[0, 0, 0, 1.]])]]) for a, b in zip(A, B)])
way = []; chest = [ix['abdomen'], ix['abdomen2'], ix['chest']]
for t in range(END + 1):
    body = blend(mine, g0, float(sm(3, END, t))); tw = -24 * float(sm(0, TAKE, t) * sm(OUT_ + 3, TAKE + 1, t)); fist = float(sm(4, TAKE, t))      # the breast turns to the left hip, and back
    for i in chest: G = world(body[None])[0]; p = par[i]; body[i][:3, :3] = inv(G[p])[:3, :3] @ about([0, 0, 1], -tw / 3) @ G[i][:3, :3]
    for b, v in FIST.items(): i = ix[b]; j = par[i]; body[i] = mine[i] if fist == 0 else np.block([[mid(mine[i][:3, :3], g0[i][:3, :3], fist), g0[i][:3, 3:]], [np.array([[0, 0, 0, 1.]])]])
    G = world(body[None])[0]; at_hilt = G[ix[pel]] @ SHP; pulled = at_hilt.copy(); pulled[:3, 3] -= at_hilt[:3, 2] * 34; pulled[:3, 3] += [-4, 8, 6]; H0 = lambda W: W @ inv(HELD); free = world(mine[None])[0][ix['rHand']]; guard = Gg[ix['rHand']]
    if t <= TAKE: A, B, k = free, H0(at_hilt), float(sm(0, TAKE, t))
    elif t <= OUT_: A, B, k = H0(at_hilt), H0(pulled), float(((t - TAKE) / (OUT_ - TAKE)) ** 1.6)
    else: A, B, k = H0(pulled), guard, float(sm(OUT_ - 1.5, END, t))
    to = A[:3, 3] * (1 - k) + B[:3, 3] * k + (np.array([0, 9., 4]) * np.sin(np.pi * k) if t <= TAKE else 0); RH = mid(A[:3, :3], B[:3, :3], k)
    if 0 < t < END:
        turn = {n: G[ix[n]][:3, :3] @ R0[ix[n]].T for n in ('rShldr', 'rForeArm', 'rHand')}; e = arm(turn, G, 'r', to, np.array([-.75, -.25, -.55])); over = max(over, e if t in (TAKE, OUT_) else 0)
        for n in ('rShldr', 'rForeArm', 'rHand'): i = ix[n]; G = world(body[None])[0]; body[i][:3, :3] = inv(G[par[i]])[:3, :3] @ (turn[n] @ R0[i] if n != 'rHand' else RH)
    F.append(body); G = world(body[None])[0]; way.append((t, np.round((G[ix['rHand']] @ HELD)[:3, 3] - (G[ix[pel]] @ SHP)[:3, 3]).astype(int).tolist()))
CL['rut'] = np.array(F); print('drawing: the hand falls short of the hilt by %.1f cm; fist from hilt %s' % (over, way[::3])); s = np.interp(np.linspace(0, END, 28), np.arange(END + 1), np.arange(END + 1))[::-1]; CL['cat'] = np.array([blend(F[int(x)], F[min(int(x) + 1, END)], x - int(x)) for x in s])
# --- his own gait with the sword in his fist
KEEP = [ix[n] for n in ('rCollar', 'rShldr', 'rForeArm', 'rHand')] + [ix[b] for b in FIST]
for c in ('walk', 'jog', 'jump', 'fall', 'land'):
    L = mat(J['clips'][c]['pose'])
    for f in range(len(L)):
        for i in KEEP: k = {ix['rShldr']: .72, ix['rForeArm']: .8, ix['rCollar']: .5}.get(i, 1.); L[f, i, :3, :3] = mid(L[f, i, :3, :3], g0[i, :3, :3], k) if k < 1 else g0[i, :3, :3]
    CL['k_' + c] = L
for c, L in CL.items():
    Gw = world(L); s = ix['rHand']; W = Gw[:, s] @ HELD; tip = W[:, :3, 3] + W[:, :3, 2] * 86; o = J['clips'].get(c[2:] if c[:2] == 'k_' else 'idle', J['clips']['idle']); qd = Ro.from_matrix(L[..., :3, :3].reshape(-1, 3, 3)).as_quat().reshape(L.shape[:2] + (4,)); sg = np.cumprod(np.concatenate([np.ones((1, NB)), np.where((qd[1:] * qd[:-1]).sum(-1) < 0, -1, 1)]), 0); J['clips'][c] = dict(pose=np.round(np.concatenate([L[..., :3, 3], qd * sg[..., None]], -1), 6).tolist(), speed=o['speed'] if c[:2] == 'k_' and c != 'k_idle' else 0., round=c in ('k_idle', 'k_walk', 'k_jog', 'k_fall'))
    print('%s %d frames; hand %s, tip %s cm; tip low %.0f high %.0f, head %.0f' % (c, len(L), np.round(W[0, :3, 3]).astype(int).tolist(), np.round(tip[0]).astype(int).tolist(), tip[:, 2].min(), tip[:, 2].max(), Gw[0, ix['head'], 2, 3]))
json.dump(J, open(D + '/di.json', 'w')); json.dump(dict(at=HELD[:3, 3].tolist(), quat=Ro.from_matrix(HELD[:3, :3]).as_quat().tolist(), take=TAKE / FPS, draws=END / FPS), open(D + '/danh.json', 'w')); print('det %.2f' % np.linalg.det(HELD[:3, :3]), 'written')
