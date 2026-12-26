"""Body, legs and physics of Huyet Giap. y up, +z the way it looks, metres, 30 pictures a second.
The body follows keys. The feet are nailed to the ground and the legs are solved back from them. Neck, tail, wings and wing fingers are chains with weight, stiffness, damping and air drag, stepped 240 times a second. The wing's skin is hung between the fingers and filled by the wind."""
import json, numpy as np, numba as nb; from scipy.spatial.transform import Rotation as Ro, Slerp; from scipy.interpolate import PchipInterpolator
U = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
class Rig:
    def __init__(s, path):
        d = json.load(open(path)); s.names = d['names']; s.id = {k: i for i, k in enumerate(s.names)}; s.B = len(s.names); s.P = np.array([d['pos'][k] for k in s.names]) / 100; s.par = np.array([s.id[d['parents'][k]] if d['parents'][k] else -1 for k in s.names]); s.off = np.where(s.par[:, None] >= 0, s.P - s.P[s.par], s.P); s.web = d['web']; s.parents = d['parents']; s.scales = d['scales']
def rot(x=0, y=0, z=0):
    x, y, z = np.broadcast_arrays(*[np.radians(np.atleast_1d(np.asarray(a, float))) for a in (x, y, z)]); return Ro.from_euler('YXZ', np.stack([y, x, z], -1)).as_matrix()
def keys(N, *p):
    p = sorted(p); f, v = np.array([q[0] for q in p], float), np.array([q[1] for q in p], float); t = np.arange(N + 1.); return np.full(N + 1, v[0]) if len(p) < 2 else PchipInterpolator(f, v)(np.clip(t, f[0], f[-1]))
def spring(x, hz, z=.7, loop=False, r=0.):      # what the body does when it is asked for x: it lags, overshoots, settles
    x = np.asarray(x, float); w = 2 * np.pi * hz; y = x[0].copy() if x.ndim > 1 else float(x[0]); v = np.zeros_like(y) if x.ndim > 1 else 0.; o = np.empty_like(x); n = 16; N = len(x) - 1
    for c in range(4 if loop else 1):
        for f in range(N + 1):
            o[f] = y
            if f == N: break
            a, b = x[f], x[f + 1]
            for i in range(n): q = a + (b - a) * (i + 1) / n; v = v + (w * w * (q - y) - 2 * z * w * v + r * w * (b - a) * 30) / 30 / n; y = y + v / 30 / n
    return o
def frame(d, n): d = U(d); n = U(n - d * (n * d).sum(-1, keepdims=True)); return np.stack([d, n, np.cross(d, n)], -1)
T = lambda M: np.swapaxes(M, -1, -2)
ap = lambda M, v: np.einsum('...ij,...j->...i', M, v)
@nb.njit(cache=True)
def so3log(M):
    c = min(1., max(-1., (M[0, 0] + M[1, 1] + M[2, 2] - 1) / 2)); a = np.arccos(c); k = .5 if a < 1e-4 else a / (2 * np.sin(a)) if a < 3.05 else 1.; return np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) * k
@nb.njit(cache=True)
def so3exp(w):
    a = np.sqrt(w @ w) + 1e-12; x, y, z = w / a; s, c = np.sin(a), np.cos(a); C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
@nb.njit(cache=True)
def chains(Rb, Pb, Lt, par, ext, off, tip, hz, ze, kap, drag, nrm, wind, rad, cycles, sub, blow):
    """bones that hang on moving parents: Rb,Pb the outside parents by picture; Lt the wanted turn against the parent; tip the way to the bone's own end"""
    F, n = Lt.shape[0], Lt.shape[1]; R = np.zeros((n, 3, 3)); P = np.zeros((n, 3)); W = np.zeros((n, 3)); VJ = np.zeros((n, 3)); oR = np.zeros((F, n, 3, 3)); dt = 1. / 30 / sub; first = True; N = F - 1
    def base(f, u, e): A, B = Rb[f, e], Rb[min(f + 1, N), e]; return A @ so3exp(so3log(A.T @ B) * u), Pb[f, e] * (1 - u) + Pb[min(f + 1, N), e] * u
    for c in range(cycles):
        for f in range(F):
            if first:
                for i in range(n):
                    if par[i] >= 0: Q, p = R[par[i]].copy(), P[par[i]].copy()
                    else: Q, p = base(f, 0., ext[i])
                    P[i] = p + Q @ off[i]; R[i] = Q @ Lt[f, i]
                first = False
            for i in range(n): oR[f, i] = R[i]
            if f == N: break
            for s in range(sub):
                u = (s + 1.) / sub
                for i in range(n):
                    if par[i] >= 0: Q = R[par[i]].copy(); p = P[par[i]].copy(); wp = W[par[i]].copy()
                    else:
                        Q, p = base(f, u, ext[i]); q0, _ = base(f, 0., ext[i]); q1, _ = base(f, 1., ext[i]); wp = q0 @ so3log(q0.T @ q1) * 30
                    x = p + Q @ off[i]; v = (x - P[i]) / dt; a = (v - VJ[i]) / dt; m = np.sqrt(a @ a)
                    if m > 60: a = a * (60 / m)
                    VJ[i] = v; P[i] = x; L = Lt[f, i] @ so3exp(so3log(Lt[f, i].T @ Lt[f + 1, i]) * u); G = Q @ L; e = so3log(G @ R[i].T); w0 = 6.2831853 * hz[i]; r = R[i] @ tip[i]; l = np.sqrt(r @ r); d = r / l
                    tq = w0 * w0 * e - 2 * ze[i] * w0 * (W[i] - wp) - kap[i] / l * np.cross(d, a) + np.cross(d, blow[f, i]) / max(l, .35)
                    if drag[i] > 0:
                        nn = R[i] @ nrm[i]; vt = v + np.cross(W[i], r) * .7 - wind; vn = vt @ nn; tq = tq - drag[i] * vn * min(abs(vn), 14.) * np.cross(d, nn)
                    if rad[i] > 0:
                        y = x[1] + r[1]
                        if y < rad[i]: tq = tq + np.cross(d, np.array([0., 1., 0.])) * (rad[i] - y) * 900 - W[i] * 6
                    W[i] = W[i] + tq * dt; m = np.sqrt(W[i] @ W[i])
                    if m > 25: W[i] *= 25 / m
                    R[i] = so3exp(W[i] * dt) @ R[i]
    return oR
FORE, HIND = ('Shoulder', 'Arm', 'Elbow', 'Wrist', 'Palm'), ('Hip', 'Thigh', 'Knee', 'Hock', 'Heel'); FEET = ('fl', 'fr', 'hl', 'hr'); BALL = .42
# the wing in three rests, seen from the breastbone, left side: arm, forearm, four fingers. The folding order follows the wing of 'Alastor' (Vasian-Digital3D, CC-BY 4.0)
FOLD = np.array([(.24, .46, -.86), (.05, .14, .97), (.07, -.10, -.99), (.05, -.19, -.98), (.03, -.29, -.95), (.00, -.40, -.92)]); GLIDE = np.array([(.80, .30, -.52), (.80, .08, .59), (.965, .04, -.26), (.80, .0, -.60), (.52, -.05, -.85), (.13, -.10, -.98)])
# (in the air, 'Y' turns the shins with the body)
def leg_end(g, A, p, a, e, w_, ball, fp, yaw, air, body, fly, fr):
    Rf = rot(fp, yaw); Rf = np.where(air[:, None, None] > 0, Ro.from_rotvec(Ro.from_matrix(body).as_rotvec() * air[:, None]).as_matrix() @ Rf, Rf); pt = ball + ap(Rf, np.array([0, 0, -BALL])); pt = pt * (1 - air[:, None]) + fly * air[:, None]; v0 = g.P[a] - g.P[p]; ya = np.degrees(np.arctan2(body[:, 0, 2], body[:, 2, 2])) * air; Y = rot(0, ya); v = ap(T(Y), A - pt); tilt = np.degrees(np.arctan2(v[:, 2], v[:, 1]) - np.arctan2(v0[2], v0[1])) * (.55 if fr else .35) * (1 - .5 * air); lean_x = -np.degrees(np.arctan2(v[:, 0], v[:, 1]) - np.arctan2(v0[0], v0[1])) * .6 * (1 - air); Rm = Y @ rot(tilt + fp * (.55 if fr else .5), yaw * (1 - air), lean_x); wr = pt - ap(Rm, g.off[p]); lim = (np.linalg.norm(g.P[e] - g.P[a]) + np.linalg.norm(g.off[w_])) * .992; return wr, lim, np.linalg.norm(wr - A, axis=1), pt, Rm, Rf
def solve(g, c, face=None, loop=False, wind=0.):
    """g the rig, c the controls (arrays by picture). Gives world turns and places of all bones, and their stretch."""
    F = len(c['py']); N = F - 1; I = g.id; B = g.B; R = np.tile(np.eye(3), (F, B, 1, 1)); X = np.tile(g.P, (F, 1, 1)); S = np.ones((F, B, 3)); z = np.zeros(F); G = lambda k, d=0.: np.asarray(c.get(k, z + d), float)
    def put(k, M, p=None): i = I[k]; a = g.par[i]; R[:, i] = M; X[:, i] = (X[:, a] + ap(R[:, a], g.off[i]) if a >= 0 else 0) if p is None else p
    put('Root', np.tile(np.eye(3), (F, 1, 1)), np.tile(g.P[0], (F, 1))); Rp = rot(G('rx'), G('ry'), G('rz')); put('Pelvis', Rp, g.P[I['Pelvis']] + np.stack([G('px'), G('py'), G('pz')], -1)); q = Rp
    for k, w in (('Spine', .34), ('Sternum', .36), ('Chest', .30)): q = q @ rot(G('sp') * w, G('sy') * w, G('sr') * w); put(k, q)
    put('Haunch', Rp @ rot(G('tp') * .1, G('ty') * .06)); one = np.ones(1)
    lean, look = G('rx') + G('sp'), G('ry') + G('sy'); gz = G('gaze', .75)
    # chains: neck, tail, wings
    nk = ['Neck1', 'Neck2', 'Neck3', 'Nape', 'Head']; ny, npit = G('ny') - gz * look * .8, G('np') - gz * lean * .6; ch = [(k, w, h) for k, w, h in zip(nk, (.27, .27, .24, .22, 0), (3.4, 3.2, 3.0, 3.0, 3.6))]; names, Lt = [], []; opt = []
    for k, w, h in ch: M = rot(npit * w + G('n_' + k) + (G('n0') if k == 'Neck1' else 0), ny * w, G('nr') * w) if w else rot(G('hp') - gz * lean * .4, G('hy') - gz * look * .2, G('hz') - gz * (G('rz') + G('sr')) * .7); names.append(k); Lt.append(M); opt.append((h, .62, .10, 0, (0, 0, 0), .34))
    tail = ['Tail%02d' % i for i in range(16)]; ph = G('tph')
    for i, k in enumerate(tail):
        u = i / 15; y = G('ty') / 16 * (.5 + u) + G('tw') * np.sin(ph - u * 3.8) * (.35 + .8 * u); x = G('tp') / 16 + G('tcurl') * (u - .35) / 8 + G('tv') * np.sin(ph - u * 3.4 + 1.1) * (.3 + u); names.append(k); Lt.append(rot(x, y, 0)); opt.append((float(np.interp(u, [0, 1], [5.2, 3.2])), .72, .20, 0, (0, 0, 0), float(np.interp(u, [0, 1], [.50, .07]))))
    wing = {}
    for s, w in ((1, '_L'), (-1, '_R')):
        m = np.array([s, 1, 1.]); a = I['WingBase' + w], I['WingElbow' + w], I['WingWrist' + w]; tips = [g.P[I['Tip%d%s' % (j, w)]] for j in range(4)]; b0 = U(np.array([g.P[a[1]] - g.P[a[0]], g.P[a[2]] - g.P[a[1]]] + [t - g.P[a[2]] for t in tips])); side = 'l' if s > 0 else 'r'; get = lambda k, d=0.: G(k + side) if k + side in c else G(k, d); o = get('open')[:, None, None]; rs = get('raise')[:, None, None]; E = lambda t: t * t * (3 - 2 * t)
        d = U(FOLD[None] * (1 - E(o)) + GLIDE[None] * E(o) + np.array([.55, .30, 0]) * (4 * E(o) * (1 - E(o)))[..., [0, 0, 0]] * np.array([.5, .2, .6, .5, .4, .3])[None, :, None]); d = U(d * (1 - rs) + (b0 * m)[None] * rs)
        spread = get('fan')[:, None]; d[:, 2:] = U(d[:, 2:]); fl = np.stack([get('flap')] * 2 + [get('flap2') if 'flap2' in c or 'flap2' + side in c else get('flap')] * 4, 1); sw = get('sweep')[:, None] * np.ones((1, 6)); tw_ = get('twist')[:, None] * np.array([[.4, .7, 1, 1, 1, 1]]); Q = Ro.from_euler('ZYX', np.stack([fl, sw, tw_], -1).reshape(-1, 3), degrees=True).as_matrix().reshape(F, 6, 3, 3); d = ap(Q, d) * m; n = np.cross(d[:, 0], d[:, 1]); mm = np.cross(d[:, 2], d[:, 5]); n0 = np.cross(b0[0], b0[1]); m0 = np.cross(b0[2], b0[5]); Rs = R[:, I['Sternum']]
        W = [frame(d[:, 0], n) @ frame(b0[0], n0).T, frame(d[:, 1], n) @ frame(b0[1], n0).T]; h = [frame(d[:, 2 + j], mm) @ frame(b0[2 + j], m0).T for j in range(4)]; mid = d[:, 3] + d[:, 4]; W.append(frame(mid, mm) @ frame(b0[3] + b0[4], m0).T); prev = {'WingBase': None, 'WingElbow': W[0], 'WingWrist': W[1]}
        for k, M, hz, dr in (('WingBase', W[0], 4.2, .10), ('WingElbow', W[1], 4.2, .12), ('WingWrist', W[2], 4.6, .06)): names.append(k + w); Lt.append(M if prev[k] is None else T(prev[k]) @ M); opt.append((hz, .78, .14, dr, U(np.cross(b0[2], b0[5])) , 0.))
        for j in range(4):
            bend = G('bend') * (.6 + .2 * j)
            for q_, k in enumerate(('Finger', 'Phalanx', 'Hook', 'Tip')):
                names.append(k + str(j) + w); ax = U(np.cross(b0[2 + j], m0)); M = T(W[2]) @ h[j] if q_ == 0 else Ro.from_rotvec(np.radians(bend)[:, None] * ax).as_matrix(); Lt.append(M); opt.append(((5.0, 5.2, 4.8, 5.5)[q_], .62, .16, (.13, .17, .20, .16)[q_], U(m0), .04))
    ix = np.array([I[k] for k in names]); pos = {i: q for q, i in enumerate(ix)}; exts = [I['Chest'], I['Haunch'], I['Sternum']]; par = np.array([pos.get(g.par[i], -1) for i in ix]); ext = np.array([exts.index(g.par[i]) if p < 0 else 0 for i, p in zip(ix, par)]); tipv = []
    for i, k in zip(ix, names):
        kid = [q for q in ix if g.par[q] == i]; v = g.P[kid].mean(0) - g.P[i] if kid else g.P[I['Nose']] - g.P[i] if k == 'Head' else (g.P[i] - g.P[g.par[i]]) * (.9 if 'Tip' in k else 1); tipv.append(v)
    for e in exts:
        if names and e == I['Sternum']: pass
    Lt = np.stack(np.broadcast_arrays(*[np.broadcast_to(l, (F, 3, 3)) for l in Lt]), 1).copy(); w = np.array([[0., 0., wind]])[0]
    if loop: Lt[-1] = Lt[0]
    blow = np.zeros((F, len(ix), 3))      # a blow: (bone, picture, length in pictures, metres a second it would give). It runs up the chain to the body, weaker at each joint; the way down is the chain's own whip
    for k, f0, n_, dv in c.get('blows', ()):
        i, q_ = pos[I[k]], 1.
        while i >= 0: blow[f0:f0 + n_, i] += np.array(dv, float) * q_ * 30 / n_; i = par[i]; q_ *= .72
    oR = chains(R[:, exts].copy(), X[:, exts].copy(), Lt, par, ext, g.off[ix].copy(), np.array(tipv, float), np.array([o[0] for o in opt], float), np.array([o[1] for o in opt], float), np.array([o[2] for o in opt], float), np.array([o[3] for o in opt], float), np.array([o[4] for o in opt], float), w, np.array([o[5] for o in opt], float), 5 if loop else 1, 8, blow)
    if loop:      # the last thousandth of a turn that a ring does not close
        for i in range(len(ix)): e = Ro.from_matrix(oR[0, i] @ oR[-1, i].T).as_rotvec(); oR[:, i] = Ro.from_rotvec(np.linspace(0, 1, F)[:, None] * e).as_matrix() @ oR[:, i]
    if 'rest' in c:      # at both ends a move sits exactly in the pose the next one starts from
        for a, f0 in ((c['rest'], 0), (c['rest_end'] if 'rest_end' in c else c['rest'], N)):
            if a is None: continue
            k = np.clip(1 - np.abs(np.arange(F) - f0) / 12, 0, 1); k = k * k * (3 - 2 * k)
            for i, b in enumerate(ix): e = Ro.from_matrix(a['R'][b] @ T(oR[f0, i])).as_rotvec(); oR[:, i] = Ro.from_rotvec(k[:, None] * e).as_matrix() @ oR[:, i]
    for q_, i in enumerate(ix):      # last word to the ground: a tail, neck or claw that would sink is turned up until it lies on it
        k = names[q_]; put(k, oR[:, q_]); rad = opt[q_][5]
        if rad and k != 'Head':
            r = ap(oR[:, q_], np.array(tipv[q_])); L = np.linalg.norm(r, axis=1); d = r / L[:, None]; want = np.clip((rad - X[:, i, 1]) / L, -1, .9); a = np.arcsin(want) - np.arcsin(np.clip(d[:, 1], -1, 1))
            if a.max() > 0: ax = np.cross(d, [0., 1., 0.]); put(k, Ro.from_rotvec(U(ax) * np.maximum(a, 0)[:, None]).as_matrix() @ oR[:, q_])
    # legs
    miss = np.zeros((F, 4)); air = np.clip(G('air'), 0, 1)
    for q_, (nm, ks, s) in enumerate((('fl', FORE, '_L'), ('fr', FORE, '_R'), ('hl', HIND, '_L'), ('hr', HIND, '_R'))):
        a, b, e, w_, p = [I[k + s] for k in ks]; sg = 1 if s == '_L' else -1; fr = ks is FORE; foot = np.asarray(c.get(nm, np.zeros((F, 3)))); pit = G(nm + '_p'); A = X[:, g.par[a]] + ap(R[:, g.par[a]], g.off[a]); ball = g.P[p] + [0, 0, BALL] + foot; body = R[:, I['Chest' if fr else 'Pelvis']]; hang = np.array([sg * .16, -1.38, -.10] if fr else [sg * .18, -1.05, -1.25]) + np.stack([z, z, G('kick') * 0], -1); fly = A + ap(body, hang + np.stack([z, G(nm + '_ay'), G(nm + '_az')], -1)); yaw = G(nm + '_y'); down = (foot[:, 1] < .02) & (air < .01)
        for turn in range(5):      # a planted leg that is too short goes up on its toes, as an animal's does
            fp = pit + air * (48 if fr else 62); wr, lim, L, pt, Rm, Rf = leg_end(g, A, p, a, e, w_, ball, fp, yaw, air, body, fly, fr)
            if turn == 4: break
            need = np.where(down, np.maximum(L - lim * .995, 0), 0)
            if need.max() < .002: break
            need = np.convolve(np.pad(np.maximum.reduce([np.roll(np.pad(need, 3), i)[3:-3] for i in range(-2, 3)]), 2, 'edge'), np.ones(5) / 5, 'valid'); pit = np.minimum(pit + np.degrees(need / BALL) * 1.1, np.maximum(pit, 46))
        D = wr - A; miss[:, q_] = np.where(down, np.maximum(L - lim, 0), 0); l1, l2 = np.linalg.norm(g.P[e] - g.P[a]), np.linalg.norm(g.off[w_])
        l = np.clip(L, abs(l1 - l2) * 1.02 + .02, lim); u = U(D); pole = ap(body, np.array([sg * (.25 if fr else .35), .15, -1. if fr else 1.])); pole = U(pole - u * (pole * u).sum(1, keepdims=True)); x = (l1 * l1 - l2 * l2 + l * l) / (2 * l); y = np.sqrt(np.maximum(l1 * l1 - x * x, 1e-6)); el = A + u * x[:, None] + pole * y[:, None]; wr = A + u * l[:, None]; e0, w0 = g.P[e] - g.P[a], g.off[w_]; n0 = np.cross(e0, w0); n = np.cross(el - A, wr - el); R1 = frame(el - A, n) @ frame(e0, n0).T; R2 = frame(wr - el, n) @ frame(w0, n0).T; put(ks[0] + s, R1); put(ks[1] + s, R1); put(ks[2] + s, R2); put(ks[3] + s, Rm); put(ks[4] + s, Rf)
        cu = G(nm + '_c') + air * 22; fxa = np.degrees(np.arccos(np.clip((U(el - A) * U(wr - el)).sum(1), -1, 1))); f0 = np.degrees(np.arccos((U(e0) * U(w0)).sum())); k = np.clip((fxa - f0) / 60, -1, 1)
        for j in range(4):
            sp = sg * (j - 1.5); d1, d2, d3 = ('Digit', 'FingerJoint', 'Talon') if fr else ('Toe', 'ToeJoint', 'Claw'); M = Rf @ rot(-pit * (1 - air) + cu * .7, 0, 0) @ rot(0, sp * G('splay') * 0, 0); put(d1 + str(j) + s, M); M = M @ rot(cu); put(d2 + str(j) + s, M); put(d3 + str(j) + s, M @ rot(cu * .8))
        for m_, amt in (('Biceps', .10), ('Deltoid', .05), ('Forearm', .05)) if fr else (('Quadriceps', .08), ('Gluteal', .05), ('Calf', .09)): v_ = 1 + amt * k; S[:, I[m_ + s]] = np.stack([v_, 1 / np.sqrt(v_), v_], -1); R[:, I[m_ + s]] = R[:, g.par[I[m_ + s]]]; put(m_ + s, R[:, I[m_ + s]])
    # face, from the first version's small movements; then everything left goes with its parent
    done = {I[k] for k in ['Root', 'Pelvis', 'Spine', 'Sternum', 'Chest', 'Haunch'] + names} | {I[k + s] for s in ('_L', '_R') for k in FORE + HIND + ('Biceps', 'Deltoid', 'Forearm', 'Quadriceps', 'Gluteal', 'Calf')} | {i for i, k in enumerate(g.names) if k[:3] in ('Dig', 'Tal', 'Toe', 'Cla') or k.startswith(('FingerJoint', 'Mang'))}; Ld = {}
    for i, k in enumerate(g.names):
        if i in done: continue
        A_, L_, S_ = face(k) if face else (np.zeros((F, 3)), np.zeros((F, 3)), np.ones((F, 3))); a = g.par[i]; extra = rot(G('jaw')) if k == 'Jaw' else np.eye(3); R[:, i] = R[:, a] @ Ro.from_euler('xyz', A_, degrees=True).as_matrix() @ extra; X[:, i] = X[:, a] + ap(R[:, a], g.off[i] + L_); S[:, i] = S_
    skin_of_wing(g, R, X, G('open'), wind, loop, c); return R, X, S, miss
def skin_of_wing(g, R, X, openness, wind, loop, c):
    I = g.id; F = len(R); web = g.web; n = len(web); ids = np.array([I[w[0]] for w in web]); q = np.zeros((F, n, 3)); Rn = np.zeros((F, n, 3, 3)); r0 = g.P[ids]; width = np.zeros((F, n)); w0 = np.zeros(n); nrm = np.zeros((F, n, 3))
    for i, (name, j, cc, r, s, k, w) in enumerate(web):
        for b, u in zip(k, w): q[:, i] += u * (X[:, b] + ap(R[:, b], r0[i] - g.P[b]))
        Q = Ro.from_matrix(R[:, k].reshape(-1, 3, 3)).as_quat().reshape(F, len(k), 4); Q *= np.where((Q * Q[:, :1]).sum(-1, keepdims=True) < 0, -1, 1); a = (Q * np.array(w)[None, :, None]).sum(1); Rn[:, i] = Ro.from_quat(a / np.linalg.norm(a, axis=1, keepdims=True)).as_matrix(); lo = I['Tip%d%s' % (j, s)]; hi = I['Tip%d%s' % (j + 1, s)] if j < 3 else I['Haunch']; width[:, i] = np.linalg.norm(X[:, lo] - X[:, hi], axis=1); w0[i] = np.linalg.norm(g.P[lo] - g.P[hi]); m0 = U(np.cross(g.P[I['Tip0' + s]] - g.P[I['WingWrist' + s]], g.P[I['Tip3' + s]] - g.P[I['WingWrist' + s]])); m0 = m0 * (1 if s == '_L' else -1); nrm[:, i] = ap(Rn[:, i], m0)
    span = np.clip(width / w0, 0, 1.2); row = np.array([(.35, .75, 1.)[w[3]] for w in web]); slack = np.clip(1.05 - span, .06, .6) * row * np.minimum(w0, 2.2) * .22; d = np.zeros((n, 3)); v = np.zeros((n, 3)); D = np.zeros((F, n, 3)); sub = 6; dt = 1 / 30 / sub; hz = 6.2831853 * np.where(row > .9, 2.6, 3.4)[:, None]
    for cyc in range(4 if loop else 1):
        for f in range(F):
            D[f] = d
            if f == F - 1: break
            vel = (q[f + 1] - q[f]) * 30 - np.array([0, 0, wind]); vn = (vel * nrm[f]).sum(-1, keepdims=True); push = -.9 * vn * np.minimum(np.abs(vn), 12) * nrm[f] * np.clip(span[f], .1, 1)[:, None] + np.array([0, -5., 0]) * (1.1 - np.clip(span[f], 0, 1))[:, None]
            for s in range(sub): v = v + (push - hz * hz * d - 1.1 * hz * v) * dt; d = d + v * dt; l = np.linalg.norm(d, axis=1, keepdims=True); m = slack[f][:, None] + .10 * row[:, None]; over = l > m; d = np.where(over, d * m / (l + 1e-9), d); v = np.where(over, v * .6, v)
    if loop: D += np.linspace(0, 1, F)[:, None, None] * (D[0] - D[-1])
    elif 'rest' in c:
        for a, f0 in ((c['rest'], 0), (c['rest_end'], F - 1)):
            if a is None: continue
            k = np.clip(1 - np.abs(np.arange(F) - f0) / 10, 0, 1); k = (k * k * (3 - 2 * k))[:, None, None]; D += k * (a['X'][ids] - q[f0] - D[f0])
    x = q + D
    for i, (name, j, cc, r, s, k, w) in enumerate(web):
        a, b = (q[:, i] - q[:, i - 1], x[:, i] - x[:, i - 1]) if r else (q[:, i + 1] - q[:, i], x[:, i + 1] - x[:, i]); a, b = U(a), U(b); ax = np.cross(a, b); R[:, ids[i]] = Ro.from_rotvec(ax * .6).as_matrix() @ Rn[:, i]; X[:, ids[i]] = x[:, i]
def skinned(R, X, g, p, j, w, S=None):
    m = np.zeros((len(p), 3, 4)); M = np.concatenate([R if S is None else R * S[:, None, :], np.zeros((g.B, 3, 1))], 2); M[:, :, 3] = X - np.einsum('bij,bj->bi', M[:, :, :3], g.P)
    for k in range(4): m += M[j[:, k]] * w[:, k, None, None]
    return np.einsum('nij,nj->ni', m[:, :, :3], p) + m[:, :, 3]
