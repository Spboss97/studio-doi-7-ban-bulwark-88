"""Cai fights, step 1, plain Python on the PC: the sword moves of the game before (tho/cu.raw, by quai.gd) carried over to Cai's bones; the drawing and the putting away of the sword are made here.   python danh.py CAI_MOI/lam
Five sets, each by itself: kiem (sword), riu (axe), cung (bow), dao (two knives), gay (staff). lam/di.json gets for each: X_idle (on guard), X_rut (draws), X_cat (puts away), its blows, X_hit; X_walk X_jog X_jump X_fall X_land: his own motions, the thing in his fist. lam/danh.json: how each lies in his hand, and when each blow strikes"""
import sys, json, os; import numpy as np; from scipy.spatial.transform import Rotation as Ro, Slerp
D = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(D + '/di.json')); J['clips'] = {k: v for k, v in J['clips'].items() if k in ('idle', 'walk', 'jog', 'jump', 'fall', 'land')}; names, par = J['names'], J['parents']; ix = {n: i for i, n in enumerate(names)}; NB = len(names); FPS = 30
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
CUR = {s: {k: curls(s, k)[0] for k in (1., .30)} for s in 'lr'}; HANDS = {s: curls(s, 1.)[1:] for s in 'lr'}      # palm, across (little finger to first), forward
def solve(turn, hips, fists):
    """turn: {bone: how it is turned against its rest, in the world}; the others keep to their parents; fists: {hand: how closed}. -> local matrices, world matrices"""
    G = np.zeros((NB, 4, 4)); L = np.zeros((NB, 4, 4)); cur = {b: (h, k) for h, k in fists.items() for b in CUR[h][1.]}
    for i, n in enumerate(names):
        p = par[i]; G[i] = (G[p] @ LREF[i]) if p >= 0 else REF[i]
        if n == 'pelvis_01': G[i][:3, 3] = hips
        if n in turn: G[i][:3, :3] = turn[n] @ R0[i]
        elif n in cur: h, k = cur[n]; a = CUR[h][.30][n]; b = CUR[h][1.][n]; G[i][:3, :3] = turn[h + 'Hand'] @ (b if k >= 1 else a if k <= 0 else mid(a, b, k)) @ R0[i]
        L[i] = inv(G[p]) @ G[i] if p >= 0 else G[i]
    return L, G
def arm(turn, G, s, to, hint, up=('Shldr', 'ForeArm', 'Hand')):      # two bones reach for a place; hint: where the joint between goes
    a, b, c = (ix[s + k] for k in up); A = G[a][:3, 3]; la, lb = np.linalg.norm(P0[b] - P0[a]), np.linalg.norm(P0[c] - P0[b]); v = to - A; far = np.linalg.norm(v); d = np.clip(far, abs(la - lb) * 1.02, (la + lb) * .998); v = u(v); x = (la * la - lb * lb + d * d) / (2 * d); h = hint - v * (hint @ v); E = A + v * x + u(h) * np.sqrt(max(la * la - x * x, 0)); W = A + v * d
    for n, i, j, f, t in ((s + up[0], a, b, A, E), (s + up[1], b, c, E, W)): was = turn[n] @ (P0[j] - P0[i]); turn[n] = between(was, t - f) @ turn[n]
    return max(0, far - d)
# --- how a shaft lies in each fist
_, Gf = solve({**{b: np.eye(3) for b in MAP}, 'pelvis_01': np.eye(3)}, P0[ix['pelvis_01']], dict(l=1., r=1.)); RI, _p = clip('idle_dao'); CENT, HELD, DW, AXIS = {}, {}, {}, {}
for s in 'lr':
    PALM, ACROSS, FORE = HANDS[s]; H_ = Gf[ix[s + 'Hand']]; pts = np.array([Gf[ix['%s%s%d' % (s, f, j)]][:3, 3] for f in ('Mid', 'Ring', 'Index') for j in (1, 2, 3)]); K0 = RI[0, old['hand' + S(s)]].T @ RI[0, old['item' + S(s)]]; sh = u(ALIGN[s + 'Hand'].T @ K0 @ np.array([0, 1., 0])); hinge = u(ACROSS)
    print('%s: shaft against the line of the knuckles %.0f degrees' % (s, np.degrees(np.arccos(min(1, abs(sh @ hinge)))))); sh = u(sh * .35 + hinge * np.sign(sh @ hinge) * .65); ed = u(FORE - sh * (FORE @ sh)); W = np.eye(4); W[:3, :3] = np.stack([np.cross(ed, sh), ed, sh], 1); W[:3, 3] = pts.mean(0) + PALM * .4; HELD[s] = inv(H_) @ W; DW[s] = W[:3, :3]; CENT[s] = W[:3, 3] - P0[ix[s + 'Hand']]; AXIS[s] = sh
def wanted(D_item): return D_item @ np.stack([np.cross([0, 0, -1.], [0, 1., 0]), [0, 0, -1.], [0, 1., 0]], 1)      # old: shaft ahead, edge down, when nothing is turned
hipO = O0[old['hips']]; legO = np.linalg.norm(O0[old['thighL']] - O0[old['shinL']]) + np.linalg.norm(O0[old['shinL']] - O0[old['footL']]); legN = np.linalg.norm(P0[ix['lThigh']] - P0[ix['lShin']]) + np.linalg.norm(P0[ix['lShin']] - P0[ix['lFoot']]); K = legN / legO; HIP = P0[ix['pelvis_01']]; print('his legs are %.2f of the old ones' % K)
SETS = dict(kiem=dict(hold='r', guard='idle_kiem', hit='hit_kiem', blows=(('slash1', .23), ('slash2', .23), ('stab', .28))), riu=dict(hold='r', both=1, guard='idle_nang', hit='hit_nang', blows=(('swing', .42), ('rise', .40), ('smash', .545)), low=-26, high=26),
            cung=dict(hold='l', guard='idle_cung', hit='hit_cung', blows=(('shoot', .56), ('shoot2', .51), ('volley', .70)), nock=dict(shoot=.17, shoot2=.155, volley=.26)), dao=dict(hold='rl', guard='idle_dao', hit='hit_dao', blows=(('cut1', .16), ('cut2', .16), ('cut3', .27))), gay=dict(hold='r', both=1, guard='idle', hit='hit', blows=(('cast', .40), ('sweep', .36), ('raise', .55)), low=-90, high=50))
def carry(m, q_):
    """an old clip on his bones, the weapon held as it was"""
    R, P = clip(m); out = []; short_ = [0, 0]; pull = []; secs = q['moves'][m][1]; name = m; nock, rel = (q_.get('nock', {}).get(m), dict(q_['blows']).get(m))
    for t in range(len(R)):
        turn = {b: R[t, old[o]] @ ALIGN.get(b, np.eye(3)) for b, o in MAP.items()}; turn['pelvis_01'] = R[t, old['hips']]; fists = {s: 1. if s in q_['hold'] else 0. for s in 'lr'}
        for s in q_['hold']: turn[s + 'Hand'] = wanted(R[t, old['item' + S(s)]]) @ DW[s].T
        hips = HIP + (P[t, old['hips']] - hipO) * K; _, G = solve(turn, hips, fists)
        for s in 'lr': fo = P0[ix[s + 'Foot']] + (P[t, old['foot' + S(s)]] - O0[old['foot' + S(s)]]) * K; short_[0] = max(short_[0], arm(turn, G, s, fo, turn[s + 'Shin'] @ np.array([0, 1., 0]), ('Thigh', 'Shin', 'Foot')))
        cen = lambda s: G[ix[s + 'Hand']][:3, 3] + turn[s + 'Hand'] @ CENT[s]; elbow = lambda s: G[ix[s + 'ForeArm']][:3, 3] - G[ix[s + 'Shldr']][:3, 3]
        if m == 'idle' and q_ is SETS['gay']:      # the staff stands on the ground beside him
            z = (turn['rHand'] @ AXIS['r']); foot_ = cen('r') - z * 112; to = G[ix['rHand']][:3, 3] - [0, 0, foot_[2] - .5]; arm(turn, G, 'r', to, elbow('r')); _, G = solve(turn, hips, fists)
        if q_.get('both'):      # the other hand on the shaft as well, where it was
            sh = R[t, old['itemR']] @ np.array([0, 1., 0]); d = P[t, old['itemL']] - P[t, old['itemR']]; s_ = d @ sh; w = float(1 - sm(9, 24, np.linalg.norm(d - sh * s_)))
            if w > 0:
                z = turn['rHand'] @ AXIS['r']; at = cen('r') + z * np.clip(s_ * 1.1, q_['low'], q_['high']); a = turn['lHand'] @ AXIS['l']; B = between(a, z * np.sign(a @ z)); turn['lHand'] = (mid(np.eye(3), B, w) if w < 1 else B) @ turn['lHand']; to = G[ix['lHand']][:3, 3] * (1 - w) + (at - turn['lHand'] @ CENT['l']) * w; short_[1] = max(short_[1], arm(turn, G, 'l', to, elbow('l'))); fists['l'] = w
        if nock:      # the string in the right hand, on the line of the arrow
            sec = t / (len(R) - 1) * secs; w = float(sm(nock - .05, nock + .06, sec) * sm(rel + .035, rel + .005, sec)); ar = turn['lHand'] @ DW['l'][:, 1]; bow = cen('l'); d = max(7.7, (bow - cen('r')) @ ar)
            if w > 0: to = G[ix['rHand']][:3, 3] * (1 - w) + (bow - ar * d + np.array([0, 0, 1.2]) - turn['rHand'] @ CENT['r']) * w; short_[1] = max(short_[1], arm(turn, G, 'r', to, elbow('r'))); fists['r'] = w * .85
            pull.append(round(float((d - 7.7) * w), 2))
        out.append(solve(turn, hips, fists)[0])
    print('  %s: %d frames; short by at most: foot %.1f, hand %.1f cm%s' % (m, len(out), *short_, '; pulls %s' % pull[::3] if pull else '')); return np.array(out)
lerp = lambda A, B, k: A if k <= 0 else B if k >= 1 else np.array([np.block([[mid(a[:3, :3], b[:3, :3], k), a[:3, 3:] * (1 - k) + b[:3, 3:] * k], [np.array([[0, 0, 0, 1.]])]]) for a, b in zip(A, B)])
F_ = np.diag([1., -1, 1]); REST = json.load(open(HERE + '/vu_khi.json')); pel = 'pelvis_01'; mine = mat(J['clips']['idle']['pose'])[0]; chest = [ix['abdomen'], ix['abdomen2'], ix['chest']]
def rest(n): M = np.eye(4); M[:3, :3] = F_ @ np.array(REST[n]['turn']) @ F_; M[:3, 3] = np.array(REST[n]['at']) * [100, -100, 100]; return M
def draws(n, q_, g0):
    """he takes it from its place and stands on guard. From the hip: the fist closes on the hilt and draws along the sheath; from the back: over the shoulder"""
    hip = n in ('kiem', 'dao'); TAKE, OUT_, END = (9, 15, 23) if hip else (10, 13, 24); F = []; miss = 0; Gg = world(g0[None])[0]; Gm = world(mine[None])[0]
    for t in range(END + 1):
        body = lerp(mine, g0, float(sm(3, END, t))); tw = (-24 if n == 'kiem' else 0) * float(sm(0, TAKE, t) * sm(OUT_ + 3, TAKE + 1, t)); fist = float(sm(4, TAKE, t))
        for i in chest: G = world(body[None])[0]; body[i][:3, :3] = inv(G[par[i]])[:3, :3] @ about([0, 0, 1], -tw / 3) @ G[i][:3, :3]
        for s in q_['hold']:
            for b in CUR[s][1.]: body[ix[b]] = lerp(mine[[ix[b]]], g0[[ix[b]]], fist)[0]
            if not 0 < t < END: continue
            G = world(body[None])[0]; free, guard = Gm[ix[s + 'Hand']], Gg[ix[s + 'Hand']]; sg = 1 if s == 'l' else -1; turn = {s + k: G[ix[s + k]][:3, :3] @ R0[ix[s + k]].T for k in ('Shldr', 'ForeArm', 'Hand')}
            if hip:
                W = G[ix[pel]] @ inv(REF[ix[pel]]) @ rest('dao_l' if n == 'dao' and s == 'l' else 'dao_r' if n == 'dao' else 'kiem'); at_ = W @ inv(HELD[s]); away = W.copy(); away[:3, 3] += -W[:3, 2] * (34 if n == 'kiem' else 24) + ([-4, 8, 6] if n == 'kiem' else [sg * 4, 12, 4]); away = away @ inv(HELD[s])
                A, B, k = (free, at_, float(sm(0, TAKE, t))) if t <= TAKE else (at_, away, float(((t - TAKE) / (OUT_ - TAKE)) ** 1.6)) if t <= OUT_ else (away, guard, float(sm(OUT_ - 1.5, END, t))); to = A[:3, 3] * (1 - k) + B[:3, 3] * k + (np.array([sg * 3 if n == 'dao' else 0, 9. if n == 'kiem' else 3, 4]) * np.sin(np.pi * k) if t <= TAKE else 0); RH = mid(A[:3, :3], B[:3, :3], k); e = arm(turn, G, s, to, np.array([sg * .75, -.35, -.55])); miss = max(miss, e if t in (TAKE, OUT_) else 0)
            else:
                C_ = G[ix['chest']] @ inv(REF[ix['chest']]); over = (C_ @ np.array([sg * 17., -17., 158., 1]))[:3]; up_ = (C_ @ np.array([sg * 34., 10., 176., 1]))[:3]      # behind the shoulder; above and beside the head
                p_ = [(0, free[:3, 3]), (5, (free[:3, 3] + up_) / 2 + [sg * 14, 12, 0]), (TAKE, over), (OUT_ + 2, up_), (END, guard[:3, 3])]; from scipy.interpolate import PchipInterpolator; to = PchipInterpolator([a for a, _ in p_], np.array([b for _, b in p_]))(t); k = float(sm(OUT_ - 1, END, t)); k0 = float(sm(0, TAKE - 2, t)); old_h = turn[s + 'ForeArm'].copy(); arm(turn, G, s, to, np.array([sg * .8, .45, .25]) * (1 - k) + np.array([sg * .7, -.3, -.6]) * k); wrist = turn[s + 'ForeArm'] @ inv(old_h) @ turn[s + 'Hand'] @ R0[ix[s + 'Hand']]; RH = mid(wrist, guard[:3, :3], k); RH = mid(free[:3, :3], RH, k0) if k0 < 1 else RH
            for k_ in ('Shldr', 'ForeArm', 'Hand'): i = ix[s + k_]; G = world(body[None])[0]; body[i][:3, :3] = inv(G[par[i]])[:3, :3] @ (turn[s + k_] @ R0[i] if k_ != 'Hand' else RH)
        F.append(body)
    print('  drawing: short of the hilt by %.1f cm' % miss); return np.array(F), TAKE / FPS, END / FPS
CL, NOTE = {}, dict(hands={s: dict(at=HELD[s][:3, 3].tolist(), quat=Ro.from_matrix(HELD[s][:3, :3]).as_quat().tolist()) for s in 'lr'}, sets={}); only = [a[4:] for a in sys.argv if a.startswith('chi=')]
for n, q_ in SETS.items():
    print(n); A = {'idle': carry(q_['guard'], q_)}; g0 = A['idle'][0]; note = dict(blows=[], hold=q_['hold'])
    for a, b in [(b, b) for b, _ in q_['blows']] + [('hit', q_['hit'])]:
        L = carry(b, q_); N = len(L); A[a] = np.array([lerp(F, g0, 1 - min(1, sm(0, 3, t), sm(N - 1, N - 4, t))) for t, F in enumerate(L)]); s_ = dict(q_['blows']).get(b); s_ and note['blows'].append(dict(name=b, strike=s_, nock=q_.get('nock', {}).get(b), long=(N - 1) / FPS))
    if n != 'gay': F, take, end = draws(n, q_, g0); A['rut'] = F; x = np.interp(np.linspace(0, len(F) - 1, 28), np.arange(len(F)), np.arange(len(F)))[::-1]; A['cat'] = np.array([lerp(F[int(v)], F[min(int(v) + 1, len(F) - 1)], v - int(v)) for v in x]); note.update(take=take, draws=end, puts=27 / FPS, lets=(1 - take / end) * 27 / FPS)
    KEEP = [ix[s + k] for s in ('lr' if q_.get('both') and n != 'gay' else q_['hold']) for k in ('Collar', 'Shldr', 'ForeArm', 'Hand')] + [ix[b] for s in ('lr' if q_.get('both') and n != 'gay' else q_['hold']) for b in CUR[s][1.]]; part = {} if q_.get('both') and n != 'gay' else {'Collar': .5, 'Shldr': .72, 'ForeArm': .8}
    for c in ('walk', 'jog', 'jump', 'fall', 'land'):
        L = mat(J['clips'][c]['pose'])
        for f in range(len(L)):
            for i in KEEP: k = part.get(names[i][1:], 1.); L[f, i, :3, :3] = mid(L[f, i, :3, :3], g0[i, :3, :3], k) if k < 1 else g0[i, :3, :3]
        A[c] = L
    for c, L in A.items():
        Gw = world(L); s = q_['hold'][0]; W = Gw[:, ix[s + 'Hand']] @ HELD[s]; lo, hi = dict(kiem=(-13, 86), riu=(-31, 56), cung=(-60, 60), dao=(-10, 40), gay=(-112, 73))[n]; e = np.concatenate([W[:, 2, 3] + W[:, 2, 2] * v for v in (lo, hi)]); rnd = c in ('idle', 'walk', 'jog', 'fall'); o = J['clips'].get(c, J['clips']['idle']); qd = Ro.from_matrix(L[..., :3, :3].reshape(-1, 3, 3)).as_quat().reshape(L.shape[:2] + (4,)); sg = np.cumprod(np.concatenate([np.ones((1, NB)), np.where((qd[1:] * qd[:-1]).sum(-1) < 0, -1, 1)]), 0)
        CL['%s_%s' % (n, c)] = dict(pose=np.round(np.concatenate([L[..., :3, 3], qd * sg[..., None]], -1), 6).tolist(), speed=o['speed'] if c in ('walk', 'jog', 'jump', 'fall') else 0., round=rnd, like=c if c in ('walk', 'jog', 'jump', 'fall', 'land') else None)
        print('  %s %d frames; fist %s; its ends %.0f..%.0f cm high' % (c, len(L), np.round(W[0, :3, 3]).astype(int).tolist(), e.min(), e.max()))
    NOTE['sets'][n] = note
J['clips'].update(CL); json.dump(J, open(D + '/di.json', 'w')); json.dump(NOTE, open(D + '/danh.json', 'w')); print('%d clips written' % len(J['clips']))
