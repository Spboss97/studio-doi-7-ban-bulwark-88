"""The bones of the scorpion and how they are posed. All bones lie along the world's axes at rest, so a pose is one turning vector for each bone, in its parent's frame."""
import numpy as np, than; from scipy.spatial.transform import Rotation as R; from scipy.optimize import least_squares; from scipy.interpolate import PchipInterpolator
V = lambda *a: np.array(a, float); J = than.JOINT; NAMES, PAR, POS = [], [], []
def bone(n, up, p): NAMES.append(n); PAR.append(NAMES.index(up) if up else -1); POS.append(np.array(p, float))
bone('Root', None, (0, 0, 0)); bone('Body', 'Root', J['body'])
for i in range(1, 6): bone('Belly%d' % i, 'Belly%d' % (i - 1) if i > 1 else 'Body', J['meso%d' % i])
for i in range(1, 6): bone('Tail%d' % i, 'Tail%d' % (i - 1) if i > 1 else 'Belly5', J['tail%d' % i])
bone('Telson', 'Tail5', J['telson']); bone('Sting', 'Telson', J['sting'])
SIDE = {'_L': V(1, 1, 1), '_R': V(-1, 1, 1)}
for s, m in SIDE.items():
    bone('Fang' + s, 'Body', J['fang'] * m); bone('Palp1' + s, 'Body', J['palp1'] * m); bone('Palp2' + s, 'Palp1' + s, J['palp2'] * m); bone('Comb' + s, 'Body', J['comb'] * m)
    for i in range(1, 5): bone('Arm%d%s' % (i, s), 'Arm%d%s' % (i - 1, s) if i > 1 else 'Body', J['arm%d' % i] * m)
    bone('Hand' + s, 'Arm4' + s, J['hand'] * m); bone('Claw' + s, 'Hand' + s, J['claw'] * m)
    for i in range(4):
        for k, n in enumerate(('Coxa', 'Tibia', 'Ankle', 'Toe')): bone('Leg%d_%s%s' % (i + 1, n, s), ('Leg%d_%s%s' % (i + 1, ('Coxa', 'Tibia', 'Ankle')[k - 1], s)) if k else 'Body', J['leg%d_%d' % (i, k + 1)] * m)
POS = np.array(POS); N = len(NAMES); IX = {n: i for i, n in enumerate(NAMES)}; OFF = np.array([POS[i] - (POS[a] if a >= 0 else 0) for i, a in enumerate(PAR)])
def of_part(p, s='_L'):      # which bone a part of the clay rides on
    b = p.bone; side = s if p.mirror else ''
    if b[:4] == 'meso': return 'Belly' + b[4:]
    if b[:3] == 'leg': return 'Leg%d_%s%s' % (int(b[3]) + 1, ('Coxa', 'Tibia', 'Ankle', 'Toe')[int(b[5]) - 1], s)
    n = b[0].upper() + b[1:]; return n + side if n + side in IX else n
TIP = V(0, .28, 4.50); GRIP = than.big([(1.75, -4.05, 1.10, 0, 0, 0)])[0][:3]; CHAIN = ['Belly%d' % i for i in range(1, 6)] + ['Tail%d' % i for i in range(1, 6)] + ['Telson', 'Sting']; CP = np.array([POS[IX[n]] for n in CHAIN] + [TIP]); ARM = ['Arm1', 'Arm2', 'Arm3', 'Arm4', 'Hand']; AP = np.array([POS[IX[n + '_L']] for n in ARM] + [GRIP])
def run(pts, rv):      # follow a chain: points of the joints and the turning of the last bone, in the body's frame
    Q = np.eye(3); p = pts[0].copy(); o = [p]
    for i in range(len(rv)): Q = Q @ R.from_rotvec(rv[i]).as_matrix(); p = p + Q @ (pts[i + 1] - pts[i]); o.append(p)
    return np.array(o), Q
# ---- tail: 12 bones, each bends (about x) and swings (about its own upright); the last, the sting, only bends
NT = len(CHAIN)
def tail_rv(a): return np.stack([a[:NT], np.zeros(NT), a[NT:]], 1)
_memo = {}
def tail_to(tip, way=None, start=None, soft=.10, wway=.45, clear=1.):      # bend the tail so that the sting's point is at tip (body's frame) and looks along way
    key = ('t', tuple(np.round(tip, 3)), None if way is None else tuple(np.round(way, 3)), soft, wway)
    if key in _memo: return _memo[key]
    lim = np.radians([16] * 5 + [38, 40, 42, 44, 44, 50, 26] + [9] * 5 + [20] * 5 + [22, 5]); w = way / np.linalg.norm(way) if way is not None else None; d0 = (TIP - CP[-2]) / np.linalg.norm(TIP - CP[-2])
    def cost(a):
        P, Q = run(CP, tail_rv(a)); mid = np.concatenate([P[6:], (P[6:-1] + P[7:]) / 2]); e = np.linalg.norm((mid - V(0, .05, 2.45)) / V(1.75, 2.15, 1.62), axis=1); r = [5 * (P[-1] - tip), soft * a / lim * 1.6, .5 * soft * np.diff(a[:NT], n=2), 3 * np.maximum(0, 1 - e) * clear, 6 * np.maximum(0, np.abs(a) - lim)]
        if w is not None: r.append(wway * (Q @ d0 - w))
        return np.concatenate(r)
    best = None
    for s in ([start] if start is not None else [np.zeros(2 * NT), np.r_[np.full(5, .1), np.full(7, -.1), np.zeros(NT)], np.r_[np.full(5, -.1), np.full(7, .2), np.zeros(NT)]]):
        q = least_squares(cost, s, max_nfev=60)
        if best is None or q.cost < best.cost: best = q
    P, _ = run(CP, tail_rv(best.x)); miss = np.linalg.norm(P[-1] - tip); _memo[key] = best.x
    if miss > .12: print('   tail misses', np.round(tip, 2), 'by', round(miss, 2))
    return best.x
def curl(belly=0., low=0., mid=0., end=0., swing=0., sting=0.):      # degrees; plus opens the curl backwards and up... minus closes it over the back
    a = np.zeros(2 * NT); a[:5] = belly / 5; a[5:7] = low / 2; a[7:9] = mid / 2; a[9:11] = end / 2; a[11] = sting; a[NT:NT + 5] = swing * .25 / 5; a[NT + 5:NT + 11] = swing * .75 / 6; return np.radians(a)
# ---- arm, made for the left one; the right one is its mirror
def arm_to(d, turn=(0, 0, 0), stiff=.10):      # move the grip by d from rest (body's frame), hand turned by (pitch down, inwards, roll) in degrees
    key = ('a', tuple(np.round(d, 3)), tuple(turn), stiff)
    if key in _memo: return _memo[key]
    goal = GRIP + d; Q0 = R.from_euler('xzy', [turn[0], -turn[1], turn[2]], degrees=True).as_matrix(); lim = np.radians([[40, 25, 60], [40, 40, 50], [35, 35, 55], [35, 35, 50], [40, 45, 45]])
    def cost(a): a = a.reshape(5, 3); P, Q = run(AP, a); return np.concatenate([4 * (P[-1] - goal), 1.6 * (Q - Q0).ravel(), (stiff * a / lim * 1.5).ravel(), 5 * np.maximum(0, np.abs(a) - lim).ravel(), 3 * np.maximum(0, .55 - P[2:5, 0]), 2 * np.maximum(0, .55 - P[1:5, 2]), 5 * np.maximum(0, P[2:5, 1] - AP[2:5, 1] - V(.02, .04, .10)), 3 * np.maximum(0, P[2:4, 0] - AP[2:4, 0] - .25)])
    q = least_squares(cost, np.zeros(15), max_nfev=80); P, _ = run(AP, q.x.reshape(5, 3)); miss = np.linalg.norm(P[-1] - goal); _memo[key] = q.x
    if miss > .22: print('   claw misses', np.round(d, 2), turn, 'by', round(miss, 2))
    return q.x
# ---- a leg: hip, knee and ankle by the law of the triangle, foot and toe keep their bend
def leg_rest(i): return [J['leg%d_%d' % (i, k)] for k in (1, 2, 3, 4)] + [J['leg%d_end' % i]]
LEG = [leg_rest(i) for i in range(4)]; unit = lambda a: a / (np.linalg.norm(a) + 1e-12)
def frame(d, side): d = unit(d); s = unit(side - d * (side @ d)); return np.stack([d, s, np.cross(d, s)], 1)
rotz = lambda a: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.]])
def leg_to(i, s, foot, H, Rb):      # hip place and body turn in the world; gives the world turning of the four bones and the foot that was reached
    m = SIDE[s]; H0, K0, N0, M0, E0 = [p * m for p in LEG[i]]; f0, f1 = E0 - H0, foot - H; ang = np.arctan2(f1[1], f1[0]) - np.arctan2(f0[1], f0[0]); ang = (ang + np.pi) % (2 * np.pi) - np.pi; near = np.hypot(*f1[:2]); ang *= min(1, near / .8); Z = rotz(ang); r = np.clip(near / np.hypot(*f0[:2]) - 1, -.8, .6) * .55 + np.clip((f1[2] - f0[2]) / 3, -.5, .5) * .5; ax = Z @ unit(np.cross(V(0, 0, 1), V(f0[0], f0[1], 0))); T = R.from_rotvec(-ax * r).as_matrix() @ Z      # the foot leans out when it reaches far
    l1, l2 = np.linalg.norm(K0 - H0), np.linalg.norm(N0 - K0); A = foot + T @ (N0 - E0); d = A - H; L = np.linalg.norm(d); short = L > (l1 + l2) * .995; L_ = np.clip(L, abs(l1 - l2) + .05, (l1 + l2) * .995); u = unit(d); A = H + u * L_
    k0 = (K0 - H0) - unit(N0 - H0) * ((K0 - H0) @ unit(N0 - H0)); pole = Z @ unit(k0); pole = unit(.7 * pole + .3 * (Rb @ unit(k0))); pole = unit(pole - u * (pole @ u)); c = (L_ ** 2 + l1 ** 2 - l2 ** 2) / (2 * L_); K = H + u * c + pole * np.sqrt(max(l1 ** 2 - c * c, 0)); side0 = np.cross(K0 - H0, N0 - K0); side = np.cross(K - H, A - K); side = side * np.sign(side @ (Z @ side0) + 1e-12)
    R1 = frame(K - H, side) @ frame(K0 - H0, side0).T; R2 = frame(A - K, side) @ frame(N0 - K0, side0).T; E = A + T @ (E0 - N0); return R1, R2, T, T, E, short
"""turning vectors -> world places"""
def fk(rv, body_p, body_R):      # rv [N,3] local; the body itself is given in the world
    Rw, P = np.zeros((N, 3, 3)), np.zeros((N, 3)); Rw[0] = np.eye(3); M = R.from_rotvec(rv).as_matrix()
    for i in range(1, N): a = PAR[i]; Rw[i], P[i] = (body_R, body_p) if i == 1 else (Rw[a] @ M[i], P[a] + Rw[a] @ OFF[i])
    return Rw, P
