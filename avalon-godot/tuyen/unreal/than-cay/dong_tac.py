"""The moves: python dong_tac.py <parts dir> -> dong_tac.npz (for each move, frame and bone a turn and a shift) and a check by numbers.
Values are written for the left side (+x) and mirrored: rx- lifts an arm forwards, ry+ towards the body, rz+ backwards. 30 pictures a second."""
import sys; import numpy as np; from scipy.interpolate import PchipInterpolator, CubicSpline; from xuong import *
FPS = 30; NB = len(B); CH = {}
def rot(rx, ry, rz): a, b, c = np.radians([rx, ry, rz]); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Z @ Y @ X
def swing(a, b):      # the smallest turn that brings a onto b
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c + 1e-9)
def leg(R, t, G, s, goal):
    """goal: ankle shift x y z, pitch on the toes (+) or heel (-), yaw"""
    e = '_l' if s > 0 else '_r'; h, k, a = [HEAD[ID[n + e]] for n in ('thigh', 'calf', 'foot')]; gx, gy, gz, pit, yaw = goal; F = rot(pit, 0, yaw * s); piv = np.array([1.94 * s, -1.45 if pit > 0 else 1.0, .0]); A = F @ (a - piv) + piv + [gx * s, gy, gz]; H = R @ h + t; l1, l2 = np.linalg.norm(k - h), np.linalg.norm(a - k); d = A - H; L = np.linalg.norm(d); short = max(0, L - .998 * (l1 + l2)); L = min(L, .998 * (l1 + l2)); u = d / np.linalg.norm(d); p = (l1 ** 2 - l2 ** 2 + L ** 2) / (2 * L); q = np.sqrt(max(l1 ** 2 - p ** 2, 0)); f = R @ np.array([0, -1., 0]); o = np.array([s, 0, 0.]); f = f - u * (f @ u); f /= np.linalg.norm(f); o = o - u * (o @ u); o = o - f * (o @ f); o /= np.linalg.norm(o); w = min(.32 / max(q, .32), 1.); pole = o * w + f * np.sqrt(1 - w * w); K = H + u * p + pole * q
    R1 = swing(R @ (k - h), K - H) @ R; R2 = swing(R1 @ (a - k), A - K) @ R1; A2 = K + R2 @ (a - k); G[ID['thigh' + e]] = (R1, H - R1 @ h); G[ID['calf' + e]] = (R2, K - R2 @ k); G[ID['foot' + e]] = (F, A2 - F @ a); j = HEAD[ID['ball' + e]]; T = rot(-max(pit, 0) * .85, 0, 0); X = F @ j + A2 - F @ a; G[ID['ball' + e]] = (F @ T, X - F @ T @ j); return short
def pose(c):
    G = [None] * NB; G[0] = (np.eye(3), np.zeros(3)); g = lambda n, d=(0, 0, 0): np.asarray(c.get(n, d), float); short = 0
    for i in range(1, NB):
        n = NAME[i]; s = -1 if n.endswith('_r') else 1
        if n.split('_')[0] in ('thigh', 'calf', 'foot', 'ball'): 
            if n.startswith('thigh'): short = max(short, leg(*G[ID['pelvis']], G, s, g('foot' + n[-2:], (0, 0, 0, 0, 0))))
            continue
        r = g(n)
        if n[-2:] in ('_l', '_r') and n[:-2] in ('clavicle', 'upperarm', 'lowerarm', 'hand'): r = r * [1, s, s]
        elif n.split('_0')[0] in ('thumb', 'index', 'middle', 'ring', 'pinky'): q = np.ravel(g('curl' + n[-2:], 0.))[0]; k = int(n.split('_0')[1][0]); spread = np.ravel(g('spread' + n[-2:], 0.))[0]; r = np.array([dict(index=-1.2, middle=-.4, ring=.4, pinky=1.2, thumb=0)[n.split('_0')[0]] * spread * (k == 1), q * (.6, 1., .7)[k - 1] * s * (-.7 if n[0] == 't' else 1), 0])
        R = rot(*r); Rp, tp = G[PAR[i]]; j = HEAD[i]; X = Rp @ j + tp + (g('body') if n == 'pelvis' else 0); Q = Rp @ R; G[i] = (Q, X - Q @ j)
    return np.array([x[0] for x in G]), np.array([x[1] for x in G]), short
SOFT = [(['beard_%s_0%d' % (n, k) for k in (1, 2, 3)], 1.5, .30, .30, True) for n in 'lmr'] + [(['skirt_01', 'skirt_02'], 1.1, .22, .75, False)]
def hang(R, t, loop):      # beard and moss swing after the body
    n = len(R); rounds = 3 if loop else 1; dt = 1 / FPS / 4
    for names, hz, damp, grav, chest in SOFT:
        k = (6.283 * hz) ** 2; c = 2 * damp * 6.283 * hz; tip = [None] * len(names); vel = [np.zeros(3) for _ in names]
        for rnd in range(rounds):
            for f in range(n - 1 if loop else n):
                for m, b in enumerate(names):
                    i = ID[b]; p = PAR[i]; j = HEAD[i]; J = R[f, p] @ j + t[f, p]; L = np.linalg.norm(TAIL[i] - j); d = R[f, p] @ (TAIL[i] - j); aim = d * (1 - grav) + np.array([0, 0, -1.]) * L * grav; rest = (TAIL[i] - j) * (1 - grav) + np.array([0, 0, -1.]) * L * grav; aim = swing(rest, aim) @ (TAIL[i] - j) if grav else d; goal = J + aim
                    if tip[m] is None: tip[m] = goal.copy()
                    for _ in range(4): vel[m] += (k * (goal - tip[m]) - c * vel[m]) * dt; tip[m] = tip[m] + vel[m] * dt
                    q = tip[m]
                    if chest: s2 = ID['spine_02']; z = R[f, s2].T @ (q - t[f, s2]); z[1] = min(z[1], -1.56); q = R[f, s2] @ z + t[f, s2]
                    e = q - J; Q = swing(d, J + e / np.linalg.norm(e) * L - J) @ R[f, p]; tip[m] = J + e / np.linalg.norm(e) * L; R[f, i] = Q; t[f, i] = J - Q @ j
    if loop: R[-1], t[-1] = R[0], t[0]
    return R, t
BASE = dict(body=(0, .05, -.24), upperarm_l=(-4, 6, 0), upperarm_r=(-4, 6, 0), lowerarm_l=(-14, 0, 0), lowerarm_r=(-14, 0, 0), curl_l=(8,), curl_r=(8,), jaw=(-12, 0, 0), foot_l=(0, 0, 0, 0, 0), foot_r=(0, 0, 0, 0, 0))
def make(name, T, keys=None, fn=None, loop=False):
    n = int(round(T * FPS)) + 1; tt = np.arange(n) / FPS; cu = {}
    for ch, l in (keys or {}).items():
        base = np.array(BASE.get(ch, (0,) if ch[:4] in ('curl', 'spre', 'land') else (0, 0, 0)), float); x = [a[0] for a in l]; y = [np.array(a[1:], float) + base for a in l]
        if x[0] > 0: x.insert(0, 0); y.insert(0, base)
        if x[-1] < T and not loop: x.append(T); y.append(y[-1] if name == 'die' else base)
        cu[ch] = PchipInterpolator(x, np.array(y))(np.clip(tt, 0, x[-1]))
    Rs, ts, short, cs = [], [], 0, []
    for f in range(n):
        c = {k: np.array(v, float) for k, v in BASE.items()}; c.update({k: v[f] for k, v in cu.items()})
        if fn:
            for k, v in fn(f / (n - 1)).items(): c[k] = np.asarray(v, float) + (c[k] if k in c else 0)
        cs.append(c)
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    for e in ('_l', '_r'):      # claws rest on the ground, never in it: the elbow gives way
        tips = [i for i, m in enumerate(NAME) if m.endswith('_03' + e)]; need = np.zeros(n)
        for c in cs:      # 'land': the shoulder lets the arm down until the claws touch
            w = float(np.ravel(c.get('land', 0))[0])
            if w > .01:
                q = dict(c); up = c['upperarm' + e]
                for a in np.arange(0, 100, 1.5):
                    q['upperarm' + e] = up + [a, 0, 0]; R, t, _ = pose(q)
                    if min((R[i] @ TAIL[i] + t[i])[2] for i in tips) < .12: break
                c['upperarm' + e] = up + [a * w, 0, 0]
        for f, c in enumerate(cs):
            q = dict(c)
            for a in range(0, 80, 2):
                q['lowerarm' + e] = c['lowerarm' + e] - [a, 0, 0]; R, t, _ = pose(q)
                if min((R[i] @ TAIL[i] + t[i])[2] for i in tips) > .08: break
            need[f] = a
        if need.any(): need = gaussian_filter1d(maximum_filter1d(need, 5, mode='nearest'), 1.2, mode='nearest'); [c.__setitem__('lowerarm' + e, c['lowerarm' + e] - [w, 0, 0]) for c, w in zip(cs, need)]; print(name, e, 'elbow gives %.0f' % need.max())
    for c in cs: R, t, s = pose(c); Rs.append(R); ts.append(t); short = max(short, s)
    R, t = hang(np.array(Rs), np.array(ts), loop); CH[name] = (R, t, loop); print('%-8s %3d pictures, leg too short by %.3f' % (name, n, short)); return R, t
S_ = lambda p, k=0.: np.sin(6.2832 * (p + k))
def idle(p): b = S_(p * 2); return dict(body=(.09 * S_(p), .02 * S_(p, .2), .035 * b), pelvis=(0, 1.2 * S_(p), 1.0 * S_(p, .1)), spine_01=(1.0 * b, -1.0 * S_(p), 0), spine_02=(-1.6 * b, -.6 * S_(p), 1.2 * S_(p, .1)), spine_03=(-1.4 * S_(p * 2, -.06), 0, 1.2 * S_(p)), neck_01=(1.5 * S_(p * 2, -.12), 0, 2.5 * S_(p, -.1)), head=(1.8 * S_(p * 2, -.16), 1.2 * S_(p, .2), 3.0 * S_(p, -.15)), jaw=(2.5 * S_(p * 2, -.1), 0, 0), clavicle_l=(0, -1.6 * b, 0), clavicle_r=(0, -1.6 * b, 0), upperarm_l=(2 * S_(p, .1), 1.5 * S_(p * 2, -.1), 0), upperarm_r=(-2 * S_(p, .05), 1.5 * S_(p * 2, -.1), 0), lowerarm_l=(-3 * S_(p, 0), 0, 0), lowerarm_r=(3 * S_(p, 0), 0, 0), curl_l=(5 * S_(p, -.1),), curl_r=(5 * S_(p, .35),))
def gait(stride, stay, lift, sway, bob, lean, arm, low, pit):
    def step(p):
        p = p % 1
        if p < stay: u = p / stay; y = stride * (u - .5); k = sm(.72, 1, u); return (0, y, 0, pit * k - 9 * sm(.12, 0, u), 0)
        u = (p - stay) / (1 - stay); v = u * u * (3 - 2 * u); q = stay and stride / stay * (1 - stay); y = stride * (.5 - v) + q * (2 * u ** 3 - 3 * u * u + u); return (-.10 * np.sin(np.pi * u), y, lift * np.sin(np.pi * u) ** 1.15, pit * (1 - sm(0, .55, u)) - 9 * sm(.6, 1, u), 0)
    def f(p):
        a = S_(p, .25 - stay / 2); b = np.cos(4 * np.pi * (p - stay / 2 + .25)); return dict(foot_l=step(p), foot_r=step(p + .5), body=(sway * S_(p, .25 - stay / 2), 0, -low + bob * np.cos(4 * np.pi * (p - stay / 2))), pelvis=(lean * .4, 3.5 * a, -7 * S_(p, .25)), spine_01=(lean * .3, -2.5 * a, 4 * S_(p, .25)), spine_02=(lean * .3 + 1.5 * b, -2 * a, 7 * S_(p, .22)), spine_03=(lean * .2, 0, 6 * S_(p, .19)), neck_01=(-lean * .4, 0, -4 * S_(p, .2)), head=(-lean * .5 - 1.5 * b, 0, -5 * S_(p, .2)), upperarm_l=(arm * S_(p, .20) + 0, 0, 0), upperarm_r=(-arm * S_(p, .20), 0, 0), lowerarm_l=(-6 + arm * .5 * S_(p, .10), 0, 0), lowerarm_r=(-6 - arm * .5 * S_(p, .10), 0, 0), hand_l=(arm * .4 * S_(p, .02), 0, 0), hand_r=(-arm * .4 * S_(p, .02), 0, 0), curl_l=(6 * S_(p, .1),), curl_r=(-6 * S_(p, .1),), jaw=(3 * b, 0, 0))
    return f
def all_moves():
    make('idle', 4., fn=idle, loop=True); make('walk', 1.6, fn=gait(2.3, .62, .75, .24, .07, 9, 17, .16, 20), loop=True); make('run', .93, fn=gait(2.8, .46, 1.10, .16, .14, 36, 38, .42, 30), loop=True)
    W = lambda *l: list(l)
    make('attack1', 1.6, dict(body=W((.45, -.25, .18, -.12), (.70, .22, -.45, -.30), (.95, .22, -.45, -.30)), pelvis=W((.45, 0, 0, -10), (.70, 6, 0, 12), (.95, 6, 0, 14)), spine_01=W((.45, -2, 0, -10), (.70, 6, 0, 10), (.95, 6, 0, 12)), spine_02=W((.47, -4, 0, -15), (.72, 7, 0, 16), (.95, 7, 0, 20)), spine_03=W((.47, -4, 0, -13), (.73, 7, 0, 14), (.98, 7, 0, 18)), head=W((.45, 0, 0, 24), (.72, -8, 0, -18), (.95, -8, 0, -22)), jaw=W((.45, 0, 0, 0), (.68, 20, 0, 0), (1.0, 14, 0, 0)), clavicle_r=W((.47, 0, -14, 8), (.72, 0, 4, -12)), upperarm_r=W((.48, -38, -48, 34), (.72, -66, -8, -30), (.92, -40, 34, -38)), lowerarm_r=W((.48, -62, 0, 0), (.70, -30, 0, 0), (.92, -28, 0, 0)), hand_r=W((.50, 18, 0, 0), (.72, -16, 0, 0)), curl_r=W((.45, -14), (.74, 6), (.95, 22)), spread_r=W((.45, 9), (.72, 7)), upperarm_l=W((.45, -16, -6, -10), (.72, 24, -20, 18), (.95, 24, -20, 18)), lowerarm_l=W((.45, -20, 0, 0), (.72, -26, 0, 0)), foot_l=W((.34, 0, 0, 0, 0, 0), (.50, 0, -.45, .45, 0, 0), (.66, 0, -.85, 0, 0, 0), (1.10, 0, -.85, 0, 0, 0), (1.28, 0, -.40, .35, 0, 0), (1.46, 0, 0, 0, 0, 0))))
    both = lambda n, l: {n + '_l': l, n + '_r': list(l)}
    make('attack2', 2.4, dict(land=W((.80, 0), (.95, 1), (1.40, 1), (1.65, 0)), body=W((.65, 0, .22, .02), (.95, 0, -.25, -1.15), (1.35, 0, -.25, -1.20), (1.75, 0, -.1, -.6)), pelvis=W((.65, -5, 0, 0), (.95, 16, 0, 0), (1.35, 17, 0, 0)), spine_01=W((.65, -6, 0, 0), (.95, 14, 0, 0), (1.35, 15, 0, 0)), spine_02=W((.65, -8, 0, 0), (.95, 15, 0, 0), (1.35, 16, 0, 0)), spine_03=W((.67, -9, 0, 0), (.97, 13, 0, 0), (1.35, 14, 0, 0)), neck_01=W((.65, 4, 0, 0), (.97, -14, 0, 0), (1.35, -12, 0, 0)), head=W((.65, -8, 0, 0), (.97, -22, 0, 0), (1.35, -18, 0, 0)), jaw=W((.5, 4, 0, 0), (.9, 22, 0, 0), (1.3, 14, 0, 0)), **both('clavicle', W((.66, 0, -16, 0), (.95, 0, 4, 0))), **both('upperarm', W((.35, -70, -14, 0), (.68, -150, 4, 0), (.95, -122, 6, -12), (1.35, -120, 6, -12), (1.8, -40, 0, 0))), **both('lowerarm', W((.68, -34, 0, 0), (.95, 12, 0, -48), (1.35, 12, 0, -48))), **both('hand', W((.70, 16, 0, 0), (.96, 6, 0, -22), (1.35, 6, 0, -22))), **both('curl', W((.6, 10), (.95, -6), (1.35, 6))), **both('spread', W((.6, 0), (.95, 9), (1.35, 7)))))
    make('attack3', 1.9, dict(body=W((.55, .75, .12, -.10), (.78, .30, -.10, -.42), (1.05, .10, -.05, -.42)), pelvis=W((.55, -4, 7, 0), (.80, 10, 0, 0), (1.05, 9, 0, 0)), spine_01=W((.55, 2, -7, 0), (.80, 8, 0, 0)), spine_02=W((.55, 2, -6, 0), (.80, 10, 0, 0), (1.05, 8, 0, 0)), spine_03=W((.55, -3, -3, 0), (.82, 8, 0, 0)), head=W((.55, 6, 0, 0), (.82, -16, 0, 0), (1.2, -12, 0, 0)), jaw=W((.55, 2, 0, 0), (.80, 20, 0, 0), (1.2, 12, 0, 0)), **both('upperarm', W((.55, -26, -34, 0), (.82, 12, -22, 8), (1.1, 10, -18, 6))), **both('lowerarm', W((.55, -40, 0, 0), (.82, -14, 0, 0))), **both('curl', W((.55, -8), (.85, 12))), foot_r=W((.15, 0, 0, 0, 0, 0), (.55, -.35, -.55, 1.75, 16, 0), (.78, -.10, -.55, 0, 0, 0), (1.25, -.10, -.55, 0, 0, 0), (1.45, -.05, -.25, .30, 0, 0), (1.65, 0, 0, 0, 0, 0))))
    shake = lambda p: (lambda k: dict(head=(1.6 * k * np.sin(p * 200), 0, 2.2 * k * np.sin(p * 151)), spine_03=(.5 * k * np.sin(p * 170), 0, 0), jaw=(1.6 * k * np.sin(p * 230), 0, 0)))(sm(.27, .33, p) * sm(.75, .65, p))
    make('howl', 3., dict(body=W((.55, 0, -.10, -.55), (.95, 0, .10, -.02), (2.05, 0, .10, -.05)), pelvis=W((.55, 8, 0, 0), (.95, -4, 0, 0), (2.05, -4, 0, 0)), spine_01=W((.55, 9, 0, 0), (.95, -6, 0, 0), (2.05, -6, 0, 0)), spine_02=W((.55, 11, 0, 0), (.95, -9, 0, 0), (2.05, -8, 0, 0)), spine_03=W((.57, 9, 0, 0), (.97, -9, 0, 0), (2.05, -8, 0, 0)), neck_01=W((.55, 8, 0, 0), (.97, -8, 0, 0), (2.05, -8, 0, 0)), head=W((.55, 10, 0, 0), (1.0, -16, 0, 0), (2.05, -15, 0, 0)), jaw=W((.55, -4, 0, 0), (.95, 26, 0, 0), (2.05, 25, 0, 0)), **both('clavicle', W((.55, 0, 5, 0), (.97, 0, -9, 8), (2.05, 0, -8, 8))), **both('upperarm', W((.55, -28, 12, -8), (.98, -10, -38, 26), (2.05, -12, -36, 24))), **both('lowerarm', W((.55, -34, 0, 0), (.98, -40, 0, 0), (2.05, -38, 0, 0))), **both('curl', W((.55, 24), (.98, -12), (1.6, 4), (2.05, -8))), **both('spread', W((.55, 0), (.98, 10), (2.05, 9)))), fn=shake)
    make('hit', .66, dict(body=W((.12, .10, .28, -.16), (.3, .06, .18, -.12)), pelvis=W((.12, -4, 0, 6)), spine_02=W((.13, -10, 0, 9), (.32, -5, 0, 5)), spine_03=W((.14, -9, 0, 8), (.34, -4, 0, 4)), head=W((.10, 12, 0, -6), (.22, -14, 0, 10)), jaw=W((.12, 18, 0, 0)), **both('upperarm', W((.15, -16, -16, 6))), **both('lowerarm', W((.17, -20, 0, 0))), **both('curl', W((.14, -10)))))
    make('stun', 2.6, fn=lambda p: dict(body=(.20 * S_(p), .05 * S_(p, .25), -.34 + .05 * S_(p * 2)), pelvis=(7, 2.5 * S_(p), 0), spine_01=(8, 2 * S_(p), 0), spine_02=(9 + 1.5 * S_(p, .25), 3 * S_(p, -.05), 0), spine_03=(8, 3 * S_(p, -.1), 3 * S_(p, .2)), neck_01=(8, 5 * S_(p, -.12), 0), head=(9 + 7 * S_(p, .1), 9 * S_(p, -.15), 6 * S_(p, .1)), jaw=(3 + 3 * S_(p, .3), 0, 0), upperarm_l=(-22 + 5 * S_(p, -.1), 2, 0), upperarm_r=(-22 - 5 * S_(p, -.1), 2, 0), lowerarm_l=(8 + 4 * S_(p, -.2), 0, 0), lowerarm_r=(8 - 4 * S_(p, -.2), 0, 0), curl_l=(6,), curl_r=(6,)), loop=True)
    make('die', 3.6, dict(land=W((1.6, 0), (2.3, 1), (3.6, 1)), body=W((.35, .15, .25, -.10), (.75, -.15, .1, -.7), (1.25, 0, -.10, -1.62), (1.45, 0, -.12, -1.55), (2.3, 0, -.25, -1.66), (3.6, 0, -.25, -1.68)), pelvis=W((.35, -8, 0, 5), (1.25, 6, 0, 0), (2.3, 14, 0, 0)), spine_01=W((.35, -8, 0, 4), (1.25, 5, 0, 0), (2.3, 15, 0, 0), (3.2, 17, 0, 0)), spine_02=W((.35, -10, 0, 5), (1.3, 8, 0, 0), (2.35, 17, 0, 0), (3.2, 19, 0, 0)), spine_03=W((.38, -8, 0, 4), (1.35, 8, 0, 0), (2.4, 14, 0, 0), (3.2, 16, 0, 0)), neck_01=W((.4, -8, 0, 0), (1.35, 8, 0, 0), (2.45, 14, 4, 0)), head=W((.4, -14, 0, 8), (1.4, 10, 0, 0), (2.5, 16, 8, 0), (3.3, 18, 9, 0)), jaw=W((.4, 24, 0, 0), (1.4, 8, 0, 0), (2.6, 0, 0, 0)), **both('upperarm', W((.4, -30, -30, 10), (1.3, -14, -6, 0), (2.3, -112, 2, -12), (3.2, -118, 4, -12))), **both('lowerarm', W((.4, -34, 0, 0), (1.35, -10, 0, 0), (2.35, 14, 0, -48), (3.2, 16, 0, -50))), **both('hand', W((1.4, 0, 0, 0), (2.4, 0, 0, -20), (3.2, 0, 0, -22))), **both('curl', W((.4, -10), (1.4, 10), (2.5, 14))), **both('foot', W((.60, 0, 0, 0, 0, 0), (1.25, .12, .75, .10, 30, 8), (2.3, .12, .80, .10, 32, 8), (3.6, .12, .80, .10, 32, 8)))))
def skin(v, i, w, R, t): return np.einsum('nk,nkab,nb->na', w, R[i], v) + np.einsum('nk,nka->na', w, t[i])
if __name__ == '__main__':
    D = sys.argv[1]; all_moves(); np.savez(D + '/dong_tac.npz', **{k + x: v for k, m in CH.items() for x, v in (('_R', m[0]), ('_t', m[1]))}); T, H, N = [np.load('%s/%s.npz' % (D, k)) for k in ('than', 'dau', 'nang')]; f = T['f'][::23]; u, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); v, i, w = T['v'][u], N['than_i'][u], N['than_w'][u]; e = f[:, [0, 1]]; L0 = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); hv, hi, hw = H['v'][::60], N['dau_i'][::60], N['dau_w'][::60]
    foot = {s: (v[:, 2] < .25) & (v[:, 0] * s > 0) for s in (1, -1)}; tag = T['tags'][T['sid'][u]]; hand = np.char.startswith(tag, 'f')
    for k, (R, t, loop) in CH.items():
        lo, low_hand, worst, slide = 9, 9, 0, 0
        for q in range(0, len(R), 2):
            p = skin(v, i, w, R[q], t[q]); l = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1) / np.maximum(L0, .012); worst = max(worst, np.quantile(l, .9995)); lo = min(lo, p[:, 2].min()); low_hand = min(low_hand, p[hand, 2].min())
        end = np.abs(np.einsum('bij,bj->bi', R[0], HEAD) + t[0] - np.einsum('bij,bj->bi', R[-1], HEAD) - t[-1]).max(); print('%-8s lowest %.2f, claws lowest %.2f, stretch %.2f, first to last %.3f' % (k, lo, low_hand, worst, end))
