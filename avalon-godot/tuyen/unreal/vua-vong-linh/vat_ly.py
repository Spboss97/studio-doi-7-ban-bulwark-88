"""Body and physics of the Undead King. y up, +z the way he looks, +x his left, metres, 30 pictures a second.
Pelvis, chest, head, both hands and both feet follow keys. A planted foot stays where it is and the leg is solved back from it; arms are solved back from the wrists. Cloth, hair and pendants are strings of weights with real gravity, air and body, stepped 240 times a second; their bones then follow the strings."""
import json, numpy as np, numba as nb; from scipy.spatial.transform import Rotation as Ro; from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d as gf
from xuong_moi import COLS, LOCK, cl, S as SIDE
U = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12); T = lambda a: np.swapaxes(a, -1, -2); mv = lambda R, v: np.einsum('...ij,...j->...i', R, v); BALL = np.array([.045, -.30, .175])
class Rig:
    def __init__(s, path):
        d = json.load(open(path)); s.names = d['names']; s.id = {k: i for i, k in enumerate(s.names)}; s.B = len(s.names); s.P = np.array([d['pos'][k] for k in s.names]) / 100; s.par = np.array([s.id[d['parents'][k]] if d['parents'][k] else -1 for k in s.names]); s.p = {k: s.P[i] for k, i in s.id.items()}; s.order = []; done = {-1}
        while len(s.order) < s.B:
            for i in range(s.B):
                if i not in done and s.par[i] in done: s.order.append(i); done.add(i)
def rot(x=0, y=0, z=0):
    x, y, z = np.broadcast_arrays(*[np.radians(np.atleast_1d(np.asarray(a, float))) for a in (x, y, z)]); return Ro.from_euler('YXZ', np.stack([y, x, z], -1)).as_matrix()
def keys(N, p):
    """p = [(picture, value or tuple)]"""
    p = sorted({q[0]: q for q in p}.values(), key=lambda q: q[0]); f = np.array([q[0] for q in p], float); v = np.array([q[1] for q in p], float); t = np.arange(N + 1.); f = np.r_[f[0] - 4, f, f[-1] + 4]; v = np.concatenate([v[:1], v, v[-1:]])      # starts and ends at rest
    return np.repeat(v[:1], N + 1, 0) if len(p) < 2 else PchipInterpolator(f, v)(np.clip(t, f[1], f[-2]))
def rv(R): return Ro.from_matrix(R).as_rotvec()
def vr(v): return Ro.from_rotvec(v).as_matrix()
def swing(a, b):      # the shortest turn from direction a to direction b
    a, b = np.broadcast_arrays(U(a), U(b)); c = np.cross(a, b); s = np.linalg.norm(c, axis=-1, keepdims=True); ang = np.arctan2(s, (a * b).sum(-1, keepdims=True)); return vr(c / (s + 1e-9) * ang)
def frame(d, h): d = U(d); n = U(np.cross(d, h)); return np.stack([d, n, np.cross(d, n)], -1)      # d kept, h only gives the plane
def align(d0, h0, d1, h1): return frame(d1, h1) @ T(frame(d0, h0))
def two_bone(A, C, l1, l2, pole, lim=.996):
    """joint between A and C; pole = where it points"""
    v = C - A; L = np.linalg.norm(v, axis=-1, keepdims=True); m = (l1 + l2) * lim; miss = np.maximum(L - m, 0); L_ = np.clip(L, abs(l1 - l2) * 1.02 + .02, m); d = v / (L + 1e-9); c = (l1 * l1 + L_ * L_ - l2 * l2) / (2 * l1 * L_); c = np.clip(c, -1, 1); p = pole - (pole * d).sum(-1, keepdims=True) * d; p = U(p); K = A + d * l1 * c + p * l1 * np.sqrt(1 - c * c); return K, A + d * L_, p, miss[..., 0]
def solve(g, c, N):
    """c: arrays from chieu.py -> world rotations R[f, bone], places X[f, bone]"""
    n = N + 1; P = g.p; R = np.tile(np.eye(3), (n, g.B, 1, 1)); X = np.zeros((n, g.B, 3)); I = g.id; sR = {}
    def put(k, r, at=None): i = I[k]; j = g.par[i]; R[:, i] = r; X[:, i] = X[:, j] + mv(R[:, j], g.P[i] - g.P[j]) if at is None else at
    Y = rot(0, c['turn']); put('Root', np.eye(3), np.zeros((n, 3))); pelR = Y @ rot(*c['hip'].T); pel = mv(Y, c['at'] * [1, 0, 1]) + [0, 1, 0] * (c['at'] * [0, 1, 0] + P['Pelvis'] * [0, 1, 0]); legs = {}
    for s, a in ((1, '_L'), (-1, '_R')):      # feet first: they say how high the hip can be
        F = c['foot' + a]; W = Y if c['spinfeet'] else np.eye(3); fr = W @ rot(F[:, 4], F[:, 3], F[:, 5]); b0 = BALL * [s, 1, 1]; ball = mv(W, F[:, [0, 1, 2]]) + [0, .04, 0] + [0, 1, 0] * (.29 * np.sin(np.radians(np.clip(-F[:, 4:5], 0, 60))) + .082 * (1 - np.cos(np.radians(np.clip(F[:, 4:5], 0, 90)))) + .022 * np.sin(np.radians(np.clip(F[:, 4:5], 0, 90)))); legs[a] = (fr, ball - mv(fr, b0)); 
    l1 = {a: np.linalg.norm(P['Calf' + a] - P['Thigh' + a]) for a in SIDE}; l2 = {a: np.linalg.norm(P['Foot' + a] - P['Calf' + a]) for a in SIDE}; low = np.zeros(n)
    for a in SIDE:
        h = pel + mv(pelR, P['Thigh' + a] - P['Pelvis']); d = legs[a][1] - h; m = (l1[a] + l2[a]) * .992; fl = np.linalg.norm(d[:, [0, 2]], axis=1); ok = np.sqrt(np.maximum(m * m - fl * fl, .01)); low = np.maximum(low, np.where(c['air'] > .5, 0, h[:, 1] - legs[a][1][:, 1] - ok))
    pel[:, 1] -= low; put('Pelvis', pelR, pel); t = c['torso']; put('Spine', pelR @ rot(*(t * .42).T)); put('Chest', pelR @ rot(*t.T)); ch = R[:, I['Chest']]; miss = {}
    hd = Y @ rot(*c['head'].T); rel = rv(T(ch) @ hd); q = np.linalg.norm(rel, axis=1, keepdims=True); rel *= np.minimum(1, np.radians(72) / (q + 1e-9)); put('Neck', ch @ vr(rel * .4)); put('Head', ch @ vr(rel)); H = R[:, I['Head']]; put('Jaw', H @ rot(c['jaw'])); [put('Eye' + a, H) for a in SIDE]
    for s, a in ((1, '_L'), (-1, '_R')):
        fr, an = legs[a]; hip = pel + mv(pelR, P['Thigh' + a] - P['Pelvis']); fl = (fr @ np.array([0, 0, 1.])) ; fwd = U(U(c['foot' + a][:, 3:4] * 0 + (np.eye(3) if not c['spinfeet'] else Y) @ np.array([0, 0, 1.])) * .35 + U(np.stack([np.sin(np.radians(c['foot' + a][:, 3])), 0 * low, np.cos(np.radians(c['foot' + a][:, 3]))], 1) if not c['spinfeet'] else mv(Y, np.stack([np.sin(np.radians(c['foot' + a][:, 3])), 0 * low, np.cos(np.radians(c['foot' + a][:, 3]))], 1))) + mv(pelR, np.array([s * .34, 0, .55])) + mv(pelR, c['knee' + a]))
        K, an, p, e = two_bone(hip, an, l1[a], l2[a], fwd); miss['foot' + a] = e
        if (K[:, 1] < .22).any() and c['air'].max() < .5:      # a knee that would go under the floor is let out sideways
            ax = U(an - hip); out = U(mv(pelR, np.array([s * 1., 0, 0])) - (mv(pelR, np.array([s * 1., 0, 0])) * ax).sum(1, keepdims=True) * ax); mid = K - p * ((K - hip) * p).sum(1, keepdims=True); h = ((K - hip) * p).sum(1, keepdims=True); lo_, hi_ = np.zeros((n, 1)), np.ones((n, 1))
            for it in range(18): tt = (lo_ + hi_) / 2; pp = U(p * (1 - tt) + out * tt); bad = (mid + pp * h)[:, 1:2] < .22; lo_ = np.where(bad, tt, lo_); hi_ = np.where(bad, hi_, tt)
            tt = np.where(K[:, 1:2] < .22, hi_, 0); p = U(p * (1 - tt) + out * tt); K = mid + p * h
        u0, f0 = P['Calf' + a] - P['Thigh' + a], P['Foot' + a] - P['Calf' + a]; h0 = np.array([s * .22, .0, 1.]); th = align(u0, h0, K - hip, p); ca = align(f0, h0, an - K, p); put('Thigh' + a, th); put('Calf' + a, ca); put('Foot' + a, fr); put('Toe' + a, fr @ rot(-c['toe' + a])); put('Knee' + a, th @ vr(rv(T(th) @ ca) * .5))
        r = rv(swing(u0, mv(T(pelR), K - hip))); fw = np.clip(-r[:, :1] / .5, 0, 1); k = .24 + .52 * np.maximum(fw, np.clip(np.linalg.norm(r, axis=1, keepdims=True) - .2, 0, 1) * (r[:, :1] < .15)); w = r * k      # the blades follow a thigh that comes up, one after another
        for b, v in enumerate((.46, .32, .22)): put('Tasset%d' % b + a, R[:, I['Pelvis' if b == 0 else 'Tasset%d' % (b - 1) + a]] @ vr(w * v))
        # arm
        gw, aw = c['ground' + a][:, :1], c['aim' + a][:, :1]; w = np.maximum(gw, aw); goal0 = X[:, I['Chest']] + mv(ch, c['hand' + a] - P['Chest']); goal = goal0; up, el, wr = P['UpperArm' + a], P['Forearm' + a], P['Hand' + a]; a1, a2 = np.linalg.norm(el - up), np.linalg.norm(wr - el); u0, f0 = el - up, wr - el
        for it in range(2):      # keep forearm and elbow out of ribs and head
            sh0 = X[:, I['Chest']] + mv(ch, up - P['Chest']); full = sh0 + mv(Y, c['aim' + a][:, 1:]); goal = goal * (1 - w) + (full * aw + mv(Y, c['ground' + a][:, 1:]) * gw) / np.maximum(aw + gw, 1e-6) * w if it == 0 else goal; d = mv(T(ch), goal - sh0); q = rv(swing(U(u0 + f0), d)); q = q * .24; lim = np.radians(24); m = np.linalg.norm(q, axis=1, keepdims=True); q *= np.minimum(1, lim / (m + 1e-9)); put('Clavicle' + a, ch @ vr(q)); sh = X[:, I['Clavicle' + a]] + mv(R[:, I['Clavicle' + a]], up - P['Clavicle' + a]); E, W, p, e = two_bone(sh, goal, a1, a2, mv(ch, c['elbow' + a]))
            for cc, rad in ((np.array([0, 2.38, .02]), np.array([.36, .42, .30])), (np.array([0, 3.0, .06]), np.array([.24, .30, .25]))):
                L = mv(T(ch), goal - X[:, I['Chest']]) + P['Chest'] - cc; q = np.linalg.norm(L / rad, axis=1, keepdims=True); goal = np.where((q < 1) & (w < .5), X[:, I['Chest']] + mv(ch, cc + L / np.maximum(q, .05) - P['Chest']), goal)
        miss['hand' + a] = e; h0 = np.array([0, 0, -1.]) + np.array([s * .25, 0, 0]); ua = align(u0, h0, E - sh, p); fa = align(f0, h0, W - E, p); put('UpperArm' + a, ua); put('Elbow' + a, ua @ vr(rv(T(ua) @ fa) * .5)); put('Forearm' + a, fa)
        cR = R[:, I['Clavicle' + a]]; r = rv(swing(u0, mv(T(cR), E - sh))); put('Pauldron' + a, cR @ vr(r * .56))
        f1, b1 = c['point' + a], c['back' + a]; M = ch @ vr(rv(T(ch) @ Y) * w); hr = M @ align(np.array([s * .25, -.968, 0]), np.array([0, 0, 1.]), f1, b1); ax = U(f0); q = T(fa) @ hr; sw = swing(ax, mv(q, ax)); tw = rv(T(sw) @ q) @ ax; tw = np.unwrap(tw); z = np.clip((np.arange(n) - (n - 28)) / 24, 0, 1); tw = tw - 2 * np.pi * np.round((tw[-1] - tw[0]) / 2 / np.pi) * z * z * (3 - 2 * z); k = np.clip(tw, -np.radians(125), np.radians(125)); r = rv(sw); ends = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 4., 0, 1) if not c['loop'] else 0; k = k + (gf(k, 1.4, mode='nearest') - k) * ends; r = r + (gf(r, 1.2, axis=0, mode='nearest') - r) * (ends[:, None] if not c['loop'] else 0); m = np.linalg.norm(r, axis=1, keepdims=True); r *= np.minimum(1, np.radians(68) / (m + 1e-9)); hr = fa @ vr(r) @ vr(ax * k[:, None]); put('ForearmTwist' + a, fa @ vr(ax * (k * .62)[:, None])); put('Hand' + a, hr)
        cu, op = c['curl' + a], c['spread' + a]
        for z, name in enumerate(('Index', 'Middle', 'Ring', 'Little', 'Thumb')):
            v = cu[:, z]; par = hr
            for q in (1, 2, 3):
                if z < 4: r = rot(v * (62, 84, 58)[q - 1] - (1 - v) * (20, 10, 6)[q - 1], 0, (op * (1.5 - z) * -s * -7) if q == 1 else 0)
                else: r = rot(v * (26, 22, 34)[q - 1], s * v * (38, 12, 0)[q - 1], -s * op * 14 if q == 1 else 0)
                par = par @ r; put(name + str(q) + a, par)
    return R, X, miss
@nb.njit(cache=True, fastmath=True)
def sim(n, x, pin, goal, w2, rest, ci, cj, cl_, ck, A, B, rad, room, wind, sub, drag, cycles, floor, loop, x0, use0):
    M = goal.shape[1]; out = np.zeros((n, M, 3)); p = (x0 if use0 else goal[0]).copy(); o = p.copy(); h = 1 / 30 / sub
    for cy in range(cycles):
        for f in range(n):
            if cy == cycles - 1: out[f] = p
            if f == n - 1:
                if not loop or cy == cycles - 1: break
                continue
            for s in range(sub):
                t = (s + 1) / sub
                for i in range(M):
                    if pin[i]:
                        for k in range(3): o[i, k] = p[i, k]; p[i, k] = goal[f, i, k] * (1 - t) + goal[f + 1, i, k] * t
                        continue
                    vx = (p[i, 0] - o[i, 0]) / h; vy = (p[i, 1] - o[i, 1]) / h; vz = (p[i, 2] - o[i, 2]) / h; ph = .7 * i + (f + t) * .21
                    rx = vx - wind[f, 0] - .25 * np.sin(ph * 1.1); ry = vy - wind[f, 1]; rz = vz - wind[f, 2] - .3 * np.sin(ph); q = drag * (1 + .55 * np.sqrt(rx * rx + ry * ry + rz * rz)); q = min(q, 40.)
                    ax = -q * rx; ay = -q * ry - 9.81 * .75; az = -q * rz
                    gx = goal[f, i, 0] * (1 - t) + goal[f + 1, i, 0] * t; gy = goal[f, i, 1] * (1 - t) + goal[f + 1, i, 1] * t; gz = goal[f, i, 2] * (1 - t) + goal[f + 1, i, 2] * t
                    ax += w2[i] * (gx - p[i, 0]); ay += w2[i] * (gy - p[i, 1]); az += w2[i] * (gz - p[i, 2])
                    sp = 1.; v2 = vx * vx + vy * vy + vz * vz
                    if v2 > 144: sp = 12 / np.sqrt(v2)
                    o[i, 0], o[i, 1], o[i, 2] = p[i, 0], p[i, 1], p[i, 2]
                    p[i, 0] += (vx * sp + ax * h) * h; p[i, 1] += (vy * sp + ay * h) * h; p[i, 2] += (vz * sp + az * h) * h
                for it in range(5):
                    for e in range(len(ci)):
                        a, b = ci[e], cj[e]; dx = p[b, 0] - p[a, 0]; dy = p[b, 1] - p[a, 1]; dz = p[b, 2] - p[a, 2]; L = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
                        if ck[e] < 0 and L > cl_[e]: continue
                        wa = 0. if pin[a] else 1.; wb = 0. if pin[b] else 1.
                        if wa + wb == 0: continue
                        g = (L - cl_[e]) / L * abs(ck[e]) / (wa + wb); p[a, 0] += dx * g * wa; p[a, 1] += dy * g * wa; p[a, 2] += dz * g * wa; p[b, 0] -= dx * g * wb; p[b, 1] -= dy * g * wb; p[b, 2] -= dz * g * wb
                    for i in range(M):
                        if pin[i]: continue
                        for c in range(A.shape[1]):
                            r = min(rad[c], room[i, c])
                            if r < .02: continue
                            a0 = A[f, c, 0] * (1 - t) + A[f + 1, c, 0] * t; a1 = A[f, c, 1] * (1 - t) + A[f + 1, c, 1] * t; a2 = A[f, c, 2] * (1 - t) + A[f + 1, c, 2] * t; b0 = B[f, c, 0] * (1 - t) + B[f + 1, c, 0] * t - a0; b1 = B[f, c, 1] * (1 - t) + B[f + 1, c, 1] * t - a1; b2 = B[f, c, 2] * (1 - t) + B[f + 1, c, 2] * t - a2
                            qx = p[i, 0] - a0; qy = p[i, 1] - a1; qz = p[i, 2] - a2; u = (qx * b0 + qy * b1 + qz * b2) / (b0 * b0 + b1 * b1 + b2 * b2 + 1e-9); u = min(1., max(0., u)); qx -= u * b0; qy -= u * b1; qz -= u * b2; d = np.sqrt(qx * qx + qy * qy + qz * qz) + 1e-9
                            if d < r:
                                g = (r - d) / d; p[i, 0] += qx * g; p[i, 1] += qy * g; p[i, 2] += qz * g; o[i, 0] += qx * g * .85; o[i, 1] += qy * g * .85; o[i, 2] += qz * g * .85
                        if p[i, 1] < floor[i]: p[i, 1] = floor[i]; o[i, 1] = floor[i]; o[i, 0] = p[i, 0] - (p[i, 0] - o[i, 0]) * .35; o[i, 2] = p[i, 2] - (p[i, 2] - o[i, 2]) * .35
    return out
class Soft:
    """everything that hangs: strings of points, one per bone plus a tip"""
    def __init__(s, g):
        s.g = g; s.x = []; s.pin = []; s.host = []; s.w = []; s.floor = []; s.ch = []; e = []
        def string(bones, host, w, tip, pins=1, fl=.03):
            P = [g.p[b] for b in bones]; P.append(P[-1] + (P[-1] - P[-2]) * tip); a = len(s.x)
            for i, q in enumerate(P): s.x.append(q); s.pin.append(i < pins); s.host.append(g.id[host]); s.w.append(w[0] * (1 - i / len(P)) ** 2 + w[1]); s.floor.append(fl)
            for i in range(len(P) - 1): e.append((a + i, a + i + 1, 1.))
            for i in range(len(P) - 2): e.append((a + i, a + i + 2, .12))
            s.ch.append((bones, a, host)); return a
        s.grid = {}
        for k, (cs, rows) in COLS.items():
            w = dict(Shroud=(55, 3.5), Train=(70, 3.5), Sash=(55, 3.5), Tabard=(80, 7)).get(k, (90, 9)); s.grid[k] = [string([cl(k, c, r) for r in range(rows)], 'Pelvis', w, 1.) for c in range(len(cs))]
            for c in range(len(cs) - 1):
                a, b = s.grid[k][c], s.grid[k][c + 1]
                for r in range(rows + 1): e.append((a + r, b + r, .5)); r and (e.append((a + r, b + r - 1, .2)), e.append((a + r - 1, b + r, .2)))
        for i in range(11): string(['Lock%02d_%d' % (i, k) for k in range(LOCK)], 'Head', (420, 16 if i in (0, 10) else 9), .9)
        for a in SIDE:
            for c in (0, 1): string(['Chain%d' % c + a, 'Chain%db' % c + a], 'Pelvis', (6, 2), 1.)
        s.x = np.array(s.x); s.pin = np.array(s.pin); s.host = np.array(s.host); s.w = np.array(s.w, float); s.floor = np.array(s.floor); s.ci = np.array([q[0] for q in e]); s.cj = np.array([q[1] for q in e]); s.ck = np.array([q[2] for q in e], float); s.cl = np.linalg.norm(s.x[s.ci] - s.x[s.cj], axis=1); s.hostP = g.P[s.host]
        s.caps = []
        for a, sg in (('_L', 1), ('_R', -1)):
            p = g.p; s.caps += [('Thigh' + a, p['Thigh' + a] + [0, -.04, 0], p['Calf' + a] * .85 + p['Thigh' + a] * .15, .185), ('Tasset1' + a, p['Thigh' + a] + [sg * .035, .0, 0], p['Thigh' + a] + [sg * .075, -.25, 0], .215), ('Knee' + a, p['Calf' + a] + [0, .03, .03], p['Calf' + a] + [0, -.03, .03], .17), ('Calf' + a, p['Calf' + a], p['Foot' + a], .125), ('Foot' + a, p['Foot' + a], p['Toe' + a], .11), ('Pauldron' + a, [sg * .40, 2.60, 0], [sg * .42, 2.52, 0], .21), ('UpperArm' + a, p['UpperArm' + a], p['Forearm' + a], .15)]
        s.caps += [('Pelvis', np.array([-.12, 1.9, 0]), np.array([.12, 1.9, 0]), .22), ('Chest', np.array([-.14, 2.48, 0]), np.array([.14, 2.48, 0]), .235), ('Chest', np.array([-.12, 2.25, 0]), np.array([.12, 2.25, 0]), .21), ('Head', np.array([0, 2.99, .06]), np.array([0, 2.93, .06]), .13)]
        s.capb = np.array([g.id[k] for k, *_ in s.caps]); s.A0 = np.array([a for _, a, b, r in s.caps], float); s.B0 = np.array([b for _, a, b, r in s.caps], float); s.rad = np.array([r for *_, r in s.caps]); d = s.B0 - s.A0; v = s.x[:, None] - s.A0; u = np.clip((v * d).sum(-1) / ((d * d).sum(-1) + 1e-9), 0, 1); s.room = np.linalg.norm(v - u[..., None] * d, axis=-1) - .004
        for k in COLS:
            for a in s.grid[k]: s.room[a + 2:a + COLS[k][1] + 1] = np.maximum(s.room[a + 2:a + COLS[k][1] + 1], s.rad * .92)
    def run(s, R, X, wind, loop, start=None, sub=8):
        n = len(R); goal = X[:, s.host] + mv(R[:, s.host], s.x - s.hostP); A = X[:, s.capb] + mv(R[:, s.capb], s.A0 - s.g.P[s.capb]); B = X[:, s.capb] + mv(R[:, s.capb], s.B0 - s.g.P[s.capb]); return sim(n, s.x, s.pin, goal, s.w, s.x, s.ci, s.cj, s.cl, s.ck, A, B, s.rad, s.room, wind, sub, 1.3, 5 if loop else 1, s.floor, loop, goal[0] if start is None else start, start is not None)
    def bones(s, R, X, p):
        """points -> bone turns and places; the bone sits on its point"""
        g = s.g; h = {k: (R[:, g.id[k]], X[:, g.id[k]]) for k in ('Pelvis', 'Head')}
        for bones, a, host in s.ch:
            panel = next((k for k in COLS if bones[0].startswith(k + '_')), None); prev = h[host][0]; m = len(bones)
            for r, b in enumerate(bones):
                d0 = s.x[a + r + 1] - s.x[a + r]; d1 = p[:, a + r + 1] - p[:, a + r]
                if panel: G = s.grid[panel]; q = lambda z: (z[..., G[-1] + r, :] + z[..., G[-1] + r + 1, :]) - (z[..., G[0] + r, :] + z[..., G[0] + r + 1, :]); prev = align(d0, q(s.x), d1, q(p))
                else: prev = swing(mv(prev, d0), d1) @ prev
                i = g.id[b]; R[:, i] = prev; X[:, i] = p[:, a + r]
def local(g, R, X):
    par = np.maximum(g.par, 0); q = T(R[:, par]) @ R; t = mv(T(R[:, par]), X - X[:, par]); q[:, 0] = R[:, 0]; t[:, 0] = X[:, 0]; return q, t
def skinmats(g, R, X): M = np.zeros((*R.shape[:2], 4, 4)); M[..., :3, :3] = R; M[..., :3, 3] = X - mv(R, g.P); M[..., 3, 3] = 1; return M
