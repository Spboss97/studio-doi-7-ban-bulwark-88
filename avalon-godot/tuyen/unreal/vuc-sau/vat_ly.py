"""Body and physics of the lord of the deep. y up, +z the way he looks, +x his left, metres, 30 pictures a second.
Pelvis, chest, head, hands and feet follow keys; a planted foot stays and the leg is solved back from it. Tentacles are strings of weights that want to hold a keyed curl and writhe; rags are strings that only hang. Both have gravity, water-thick air and the body to lie on. Wings follow keys, and their ribs come late like whips."""
import json, numpy as np, numba as nb, xuong as x; from scipy.spatial.transform import Rotation as Ro; from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d as gf
SIDE = x.SIDE; 
U = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12); T = lambda a: np.swapaxes(a, -1, -2); mv = lambda R, v: np.einsum('...ij,...j->...i', R, v)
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
def limb(d0, A0, C0, h0, d1, A1, C1, h1):      # turn of a bone in a bent limb; the plane's upright never flips, however sharp the bend
    f = lambda d, n: np.stack([U(d), n, np.cross(U(d), n)], -1); return f(d1, U(np.cross(C1 - A1, h1))) @ T(f(d0, U(np.cross(C0 - A0, h0))))
def two_bone(A, C, l1, l2, pole, lim=.996):
    """joint between A and C; pole = where it points"""
    v = C - A; L = np.linalg.norm(v, axis=-1, keepdims=True); m = (l1 + l2) * lim; miss = np.maximum(L - m, 0); L_ = np.clip(L, abs(l1 - l2) * 1.02 + .02, m); d = v / (L + 1e-9); c = (l1 * l1 + L_ * L_ - l2 * l2) / (2 * l1 * L_); c = np.clip(c, -1, 1); p = pole - (pole * d).sum(-1, keepdims=True) * d; p = U(p); K = A + d * l1 * c + p * l1 * np.sqrt(1 - c * c); return K, A + d * L_, p, miss[..., 0]
class Rig:
    def __init__(s):
        s.names = x.NAMES; s.id = x.IX; s.B = x.N; s.P = x.P_M; s.par = x.PAR; s.p = {k: s.P[i] for k, i in s.id.items()}; P = s.p; off = lambda A, K, C: U((K - A) - ((K - A) @ U(C - A)) * U(C - A)); s.pole = {}
        for a in SIDE: s.pole['arm' + a] = off(P['UpperArm' + a], P['Forearm' + a], P['Hand' + a]); s.pole['leg' + a] = off(P['Thigh' + a], P['Calf' + a], P['Foot' + a]); d = U(P['Middle1' + a] - P['Hand' + a]); f = U(P['Index1' + a] - P['Little1' + a]); b = np.cross(f, d) * (1 if a == '_L' else -1); s.pole['point' + a] = d; s.pole['back' + a] = U(b); s.pole['knuckle' + a] = U(f - (f @ d) * d)
        q = np.array([(1.60, 1.02, 0), (1.32, .8, 0), (1.90, .8, 0), (1.42, .2, 0), (1.9, .2, 0)]); s.sole = {'_L': x.ax(q) * x.S_}; q = np.array([(1.08, -1.26, .02), (1.47, -1.58, .02), (2.13, -1.46, .02), (2.54, -.90, .02), (1.2, -.62, 0), (2.2, -.4, 0), (1.5, -.9, .06)]); s.tip = {'_L': x.ax(q) * x.S_}
        for d in (s.sole, s.tip): d['_R'] = d['_L'] * [-1, 1, 1]
def hold(a, lim): m = np.linalg.norm(a, axis=1, keepdims=True); return a * np.minimum(1, np.radians(lim) / (m + 1e-9))
def late(a, n, loop):      # the same series, n pictures later
    t = np.arange(len(a)) - n; return np.interp(t % (len(a) - 1) if loop else np.maximum(t, 0), np.arange(len(a)), a)
GUARD = (((0, 2.44, -.04), (.60, .52, .45)), ((0, 2.58, .40), (.50, .50, .30)), ((0, 3.16, .06), (.40, .40, .50)), ((0, 1.80, .06), (.52, .30, .52)))
def solve(g, c, N):
    """c: arrays from chieu.py -> world turns R[f, bone] and places X[f, bone]; the strings come after"""
    n = N + 1; P = g.p; R = np.tile(np.eye(3), (n, g.B, 1, 1)); X = np.tile(g.P, (n, 1, 1)); I = g.id; loop = c['loop']
    def put(k, r, at=None): i = I[k]; j = g.par[i]; R[:, i] = r; X[:, i] = X[:, j] + mv(R[:, j], g.P[i] - g.P[j]) if at is None else at
    Y = rot(0, c['turn']); put('Root', np.eye(3), np.zeros((n, 3))); pelR = Y @ rot(*c['hip'].T); pel = mv(Y, c['at'] * [1, 0, 1]) + [0, 1, 0] * (c['at'] * [0, 1, 0] + P['Pelvis'] * [0, 1, 0]); legs = {}
    for s, a in ((1, '_L'), (-1, '_R')):      # feet first: they say how high the hip can be. The lowest claw or heel stands on the floor
        F = c['foot' + a]; W = Y if c['spinfeet'] else np.eye(3); fr = W @ rot(F[:, 4], F[:, 3], F[:, 5]); b0 = P['Toe' + a]; ball = mv(W, F[:, [0, 1, 2]] * [1, 0, 1]); toe = np.maximum(F[:, 4], 0) * np.clip(1 - F[:, 1] / .12, 0, 1) * np.clip((95 - F[:, 4]) / 25, 0, 1) + c['toe' + a]; tr = fr @ rot(-toe); down = np.minimum((np.einsum('fij,kj->fki', fr, g.sole[a] - b0)[..., 1]).min(1), (np.einsum('fij,kj->fki', tr, g.tip[a] - b0)[..., 1]).min(1)); ball[:, 1] = F[:, 1] - down; legs[a] = (fr, ball + mv(fr, P['Foot' + a] - b0), tr)
    l1 = {a: np.linalg.norm(P['Calf' + a] - P['Thigh' + a]) for a in SIDE}; l2 = {a: np.linalg.norm(P['Foot' + a] - P['Calf' + a]) for a in SIDE}; low = np.zeros(n)
    for a in SIDE:
        h = pel + mv(pelR, P['Thigh' + a] - P['Pelvis']); d = legs[a][1] - h; m = (l1[a] + l2[a]) * .992; fl = np.linalg.norm(d[:, [0, 2]], axis=1); ok = np.sqrt(np.maximum(m * m - fl * fl, .01)); low = np.maximum(low, np.where(c['air'] > .5, 0, h[:, 1] - legs[a][1][:, 1] - ok))
    pel[:, 1] -= low; put('Pelvis', pelR, pel); t = c['torso']; put('Spine', pelR @ rot(*(t * .45).T)); put('Chest', pelR @ rot(*t.T)); ch = R[:, I['Chest']]; miss = {}
    hd = Y @ rot(*c['head'].T); rel = hold(rv(T(ch) @ hd), 62); put('Neck', ch @ vr(rel * .45)); put('Head', ch @ vr(rel)); H = R[:, I['Head']]; put('Jaw', H @ rot(c['jaw']))
    for s, a in ((1, '_L'), (-1, '_R')):
        fr, an, tr = legs[a]; hip = pel + mv(pelR, P['Thigh' + a] - P['Pelvis']); yaw = np.radians(c['foot' + a][:, 3] + s * 12); W = Y if c['spinfeet'] else np.eye(3); fwd = U(mv(W, np.stack([np.sin(yaw), 0 * yaw, np.cos(yaw)], 1)) + mv(pelR, np.array([s * .30, 0, .55])) + mv(pelR, c['knee' + a])); fwd = U(fwd * [1, .3, 1]); ld = an - hip; fwd = mv(swing(np.tile([0., -1., 0.], (n, 1)), ld), fwd); K, an, p, e = two_bone(hip, an, l1[a], l2[a], fwd); miss['foot' + a] = e
        if (K[:, 1] < .19).any() and c['air'].max() < .5:      # a knee that would go under the floor is let out sideways
            ax_ = U(an - hip); out = U(mv(pelR, np.array([s * 1., 0, 0])) - (mv(pelR, np.array([s * 1., 0, 0])) * ax_).sum(1, keepdims=True) * ax_); mid = K - p * ((K - hip) * p).sum(1, keepdims=True); h = ((K - hip) * p).sum(1, keepdims=True); lo_, hi_ = np.zeros((n, 1)), np.ones((n, 1))
            for it in range(18): tt = (lo_ + hi_) / 2; pp = U(p * (1 - tt) + out * tt); bad = (mid + pp * h)[:, 1:2] < .19; lo_ = np.where(bad, tt, lo_); hi_ = np.where(bad, hi_, tt)
            tt = np.where(K[:, 1:2] < .19, hi_, 0); p = U(p * (1 - tt) + out * tt); K = mid + p * h
        u0, f0 = P['Calf' + a] - P['Thigh' + a], P['Foot' + a] - P['Calf' + a]; h0 = g.pole['leg' + a]; th = limb(u0, P['Thigh' + a], P['Foot' + a], h0, K - hip, hip, an, p); ca = limb(f0, P['Thigh' + a], P['Foot' + a], h0, an - K, hip, an, p); put('Thigh' + a, th); put('Calf' + a, ca); put('Knee' + a, th @ vr(rv(T(th) @ ca) * .5)); put('Foot' + a, fr, X[:, I['Calf' + a]] + mv(ca, f0)); put('Toe' + a, tr)
        r = rv(swing(u0, mv(T(pelR), K - hip))); fw, bk, ou = np.minimum(r[:, 0], 0), np.maximum(r[:, 0], 0), np.maximum(s * r[:, 2], 0) * s; sp = np.stack      # the three leaves of the hip armour give way to the thigh
        for t_, v in (('F', (fw * .86, 0 * fw, ou * .35)), ('S', (fw * .34 + bk * .3, 0 * fw, ou * .75 + s * .16 * np.abs(r[:, 0]))), ('B', (bk * .85, 0 * fw, ou * .35))):
            v = hold(np.stack(v, 1), 80); b0, b1 = 'Tasset%s0%s' % (t_, a), 'Tasset%s1%s' % (t_, a); o0 = pel + mv(pelR, P[b0] - P['Pelvis']); q0 = U(P[b0] * [1, 0, 1]); near = np.zeros(n) + 9.; best = v.copy(); found = np.zeros(n, bool)
            for z in np.r_[1:-.61:-.1]:      # the lowest edge stays off the floor: it lies flatter on the body
                w_ = v * z if z > 0 else np.stack([z * np.radians(60) * np.sign(q0[2] if t_ != 'S' else 0) * -1 + 0 * v[:, 0], 0 * v[:, 0], z * np.radians(60) * (t_ == 'S') * -s + 0 * v[:, 0]], 1); Y_ = np.min([(o0 + mv(pelR @ vr(w_ * .72), P[b1] - P[b0]) + mv(pelR @ vr(w_), np.array([0, -.30, 0]) + q0 * e))[:, 1] for e in (.0, .12)], 0); ok = (Y_ > .03) & ~found; best[ok] = w_[ok]; found |= ok; up_ = ~found & (Y_ > near); best[up_] = w_[up_]; near = np.where(found, near, np.maximum(np.where(near > 8, -9, near), Y_))
            v = best if loop else gf(best, 1.5, axis=0, mode='nearest'); put(b0, pelR @ vr(v * .72)); put(b1, pelR @ vr(v))
        # arm
        aw = c['aim' + a][:, :1]; gw = c['ground' + a][:, :1]; w = np.maximum(aw, gw); up, el, wr = P['UpperArm' + a], P['Forearm' + a], P['Hand' + a]; a1, a2 = np.linalg.norm(el - up), np.linalg.norm(wr - el); u0, f0 = el - up, wr - el; pole = mv(ch, c['elbow' + a]); goal = X[:, I['Chest']] + mv(ch, c['hand' + a] - P['Chest'])
        sh0 = X[:, I['Chest']] + mv(ch, up - P['Chest']); goal = goal * (1 - w) + ((sh0 + mv(Y, c['aim' + a][:, 1:])) * aw + mv(Y, c['ground' + a][:, 1:]) * gw) / np.maximum(aw + gw, 1e-6) * w
        Mh = ch @ vr(rv(T(ch) @ Y) * w); Hr = Mh @ align(g.pole['point' + a], g.pole['back' + a], c['point' + a], c['back' + a]); cu_ = np.clip(c['curl' + a].mean(1, keepdims=True), 0, 1); PTS = [(np.zeros(3), .13, 0), (P['Middle1' + a] - wr, .12, 0), (P['Middle3' + a] - wr, .09, .45), (P['Thumb2' + a] - wr, .08, 0), ((P['Thumb3' + a] - wr) * 1.1, .07, .25), (P['Index3' + a] - wr, .08, .45)]; legc = [(hip, K, .25), (K, an, .20)]
        for it in range(6):      # wrist, palm and claws stay out of thigh and shin; the wrist out of ribs, tentacles, head and belly
            for A_, B_, rad in legc:
                for of_, r_, k_ in PTS:
                    q = goal + mv(Hr, of_) * (1 - k_ * cu_); d = B_ - A_; tt = np.clip(((q - A_) * d).sum(1, keepdims=True) / (d * d).sum(1, keepdims=True), 0, 1); o = q - A_ - tt * d; l = np.linalg.norm(o, axis=1, keepdims=True); side = mv(pelR, np.array([s * 1., 0, .35])); goal = goal + U(o + side * .12) * np.maximum(rad + r_ - l, 0) * .7
            for cc, rad in GUARD: L = mv(T(ch), goal - X[:, I['Chest']]) + P['Chest'] - np.array(cc); q = np.linalg.norm(L / (np.array(rad) + .10), axis=1, keepdims=True); goal = np.where((q < 1) & (gw < .5), X[:, I['Chest']] + mv(ch, np.array(cc) + L / np.maximum(q, .05) - P['Chest']), goal)
        for it in range(3):
            d = mv(T(ch), goal - sh0); q = hold(rv(swing(U(wr - up), d)) * .24, 22); put('Clavicle' + a, ch @ vr(q)); sh = X[:, I['Clavicle' + a]] + mv(R[:, I['Clavicle' + a]], up - P['Clavicle' + a]); ad = U(goal - sh); pj = pole - (pole * ad).sum(1, keepdims=True) * ad ; ee = np.minimum(np.minimum(np.arange(n), n - 1 - np.arange(n)), 5)[:, None] / 5 if not loop else 1.; pj = pj * (1 - ee) + ee * gf(pj, 2.2, axis=0, mode='wrap' if loop else 'nearest'); E, W, p, e = two_bone(sh, goal, a1, a2, pj)
        miss['hand' + a] = e; h0 = g.pole['arm' + a]; ua = limb(u0, up, wr, h0, E - sh, sh, W, p); fa = limb(f0, up, wr, h0, W - E, sh, W, p); put('UpperArm' + a, ua); put('Elbow' + a, ua @ vr(rv(T(ua) @ fa) * .5)); put('Forearm' + a, fa); cR = R[:, I['Clavicle' + a]]; r = rv(swing(u0, mv(T(cR), E - sh))); put('Pauldron' + a, cR @ vr(r * .5))
        M = ch @ vr(rv(T(ch) @ Y) * w); hr = M @ align(g.pole['point' + a], g.pole['back' + a], c['point' + a], c['back' + a]); ax_ = U(f0); q = T(fa) @ hr; sw = swing(ax_, mv(q, ax_)); tw = np.unwrap(rv(T(sw) @ q) @ ax_); tw = tw - 2 * np.pi * np.round(tw[0] / 2 / np.pi); z = np.clip((np.arange(n) - (n - 28)) / 24, 0, 1); tw = tw - 2 * np.pi * np.round((tw[-1] - tw[0]) / 2 / np.pi) * z * z * (3 - 2 * z); k = np.clip(tw, -np.radians(115), np.radians(115)); r = rv(sw)
        if not loop: ends = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 4., 0, 1); k = k + (gf(k, 1.4, mode='nearest') - k) * ends; r = r + (gf(r, 1.2, axis=0, mode='nearest') - r) * ends[:, None]
        hr = fa @ vr(hold(r, 62)) @ vr(ax_ * k[:, None]); put('ForearmTwist' + a, fa @ vr(ax_ * (k * .6)[:, None])); put('Hand' + a, hr); cu, op = c['curl' + a], c['spread' + a]; kn, pt = g.pole['knuckle' + a], g.pole['point' + a]
        for z, nm in enumerate(x.FN):
            v = cu[:, z] - .35; par = hr; D = U(P[nm + '2' + a] - P[nm + '1' + a])
            if nm == 'Thumb': pc = (P['Middle1' + a] + P['Hand' + a]) / 2 - g.pole['back' + a] * .10; axis = U(np.cross(D, U(pc - P['Thumb2' + a]))); deg = (34, 40, 40)
            else: axis = U(np.cross(D, -g.pole['back' + a])); deg = (74, 82, 56)
            for q in (1, 2, 3): e = axis * np.radians(v * deg[q - 1])[:, None]; e = e + (g.pole['back' + a] * np.radians(op * (6, 0, -8, 9)[z] * s)[:, None] if q == 1 else 0); par = par @ vr(e); put(nm + str(q) + a, par)
        # wing: sweep about the upright, lift about the front, then the fan opens and the ribs come after
        fl, li, fan, cup = c['flap'], c['lift'], c['fan'], c['cup']; nrm = x.ax(np.array(than_n)) * [s, 1, 1]; put('Wing' + a, ch @ rot(0, -s * fl) @ rot(0, 0, s * li) @ rot(c['tilt']))
        for r_ in range(7):
            th0 = ANG[r_] - ANG[3]; base = R[:, I['Wing' + a]] @ vr(nrm * (s * np.radians(th0) * (fan - 1))[:, None]); cur = base
            for k_ in range(3): lag = late(fl, 1.3 * (k_ + 1) + .25 * abs(r_ - 3), loop) - late(fl, 1.3 * k_ + .25 * abs(r_ - 3), loop); bend = lag * .8 + cup * (.35, .55, .5)[k_] + c['flutter'] * np.sin(2 * np.pi * c['beat'] * np.arange(n) / N - .8 * k_ - .55 * r_); cur = cur @ rot(0, -s * np.clip(bend, -38, 38)); put('Rib%d%d%s' % (r_, k_, a), cur)
    return R, X, miss
from than import WN as than_n, RIBS as _R
ANG = [np.degrees(np.arctan2(r[32][1] - r[0][1], r[32][0] - r[0][0])) for r in _R]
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
    """everything that hangs: strings of points, one per bone plus a tip. kind 'ten' holds a keyed curl, 'rag' only hangs"""
    def __init__(s, g, kind):
        s.g = g; s.kind = kind; s.x = []; s.pin = []; s.w = []; s.floor = []; s.ch = []; e = []; lim = []; P = g.p; host = 'Head' if kind == 'ten' else 'Pelvis'; s.host = g.id[host]; s.of = []
        def string(bones, tip, w, fl):
            Q = [P[b] for b in bones] + [tip]; a = len(s.x)
            for i, q in enumerate(Q): s.x.append(q); s.pin.append(i < 1); s.w.append(w[0] * (1 - i / len(Q)) ** 2 + w[1]); s.floor.append(fl * (1 - .75 * i / len(Q)) + .01 if kind == 'ten' else fl)
            for i in range(len(Q) - 1): e.append((a + i, a + i + 1, 1.))
            for i in range(len(Q) - 2): e.append((a + i, a + i + 2, .25 if kind == 'ten' else .12))
            for i in range(len(Q) - 2): lim.append((len(e), .84 * (np.linalg.norm(Q[i + 1] - Q[i]) + np.linalg.norm(Q[i + 2] - Q[i + 1])))); e.append((a + i, a + i + 2, -1.))      # no sharper bend than some 65 degrees
            s.ch.append((bones, a)); return a
        if kind == 'ten':
            for a in SIDE:
                for k in 'ABCD': n = x.NTB[k]; t = x.ax(np.array(x.TEN[k][-1][:3])) * x.S_ * [1 if a == '_L' else -1, 1, 1]; string(['Tent%s%d%s' % (k, i, a) for i in range(n)], t, (1500, 190), .07); s.of.append((k, a))
        else:
            for k in x.CX:
                G = [string(['%s%d%d' % (k, c, r) for r in range(4)], x.ax(np.array([x.CX[k][c], x.cy(k, x.CZ[4]), x.CZ[4]])) * x.S_, (70, 4), .10) for c in range(5)]
                for c in range(4):
                    for r in range(5): e.append((G[c] + r, G[c + 1] + r, .5)); r and (e.append((G[c] + r, G[c + 1] + r - 1, .2)), e.append((G[c] + r - 1, G[c + 1] + r, .2)))
        s.x = np.array(s.x); s.pin = np.array(s.pin); s.w = np.array(s.w, float); s.floor = np.array(s.floor); s.ci, s.cj = np.array([q[0] for q in e]), np.array([q[1] for q in e]); s.ck = np.array([q[2] for q in e], float); s.cl = np.linalg.norm(s.x[s.ci] - s.x[s.cj], axis=1); s.cl[[q[0] for q in lim]] = [q[1] for q in lim]; K = []; L = lambda *q: x.ax(np.array(q, float)) * x.S_
        for a, sg in (('_L', 1), ('_R', -1)):
            m = np.array([sg, 1, 1]); r = x.S_
            if kind == 'ten': K += [('Pauldron' + a, L(1.62, .46, 7.2) * m, L(1.62, .46, 7.0) * m, .95 * r + .05), ('UpperArm' + a, P['UpperArm' + a], P['Forearm' + a], .42 * r + .05), ('ForearmTwist' + a, P['Forearm' + a], P['Hand' + a], .47 * r + .05), ('Hand' + a, P['Hand' + a], P['Middle1' + a], .33 * r + .04), ('Middle2' + a, P['Middle1' + a], P['Middle3' + a], .3 * r + .03), ('Thigh' + a, P['Thigh' + a], P['Calf' + a], .60 * r + .05)]
            else: K += [('Thigh' + a, P['Thigh' + a] + L(-.05, -.10, -.2) * m, P['Calf' + a], .60 * r), ('Thigh' + a, L(1.0, -.32, 4.2) * m, L(1.0, -.30, 3.6) * m, .56 * r), ('Calf' + a, P['Calf' + a], P['Foot' + a], .42 * r), ('Foot' + a, P['Foot' + a], P['Toe' + a], .36 * r)]
        if kind == 'ten': K += [('Chest', L(-.60, -.10, 7.15), L(.60, -.10, 7.15), .98 * x.S_ + .05), ('Spine', L(-.35, -.05, 5.95), L(.35, -.05, 5.95), .94 * x.S_ + .05), ('Pelvis', L(-.3, 0, 5.05), L(.3, 0, 5.05), 1.18 * x.S_ + .05), ('Pelvis', L(0, -1.1, 5.05), L(0, -1.2, 5.05), .5 * x.S_ + .04)]
        else: K += [('Pelvis', L(-.3, 0, 4.7), L(.3, 0, 4.7), .80 * x.S_)]
        s.capb = np.array([g.id[k] for k, *_ in K]); s.A0 = np.array([q[1] for q in K]); s.B0 = np.array([q[2] for q in K]); s.rad = np.array([q[3] for q in K]); d = s.B0 - s.A0; v = s.x[:, None] - s.A0; u = np.clip((v * d).sum(-1) / ((d * d).sum(-1) + 1e-9), 0, 1); s.room = np.linalg.norm(v - u[..., None] * d, axis=-1) - .003
        if kind == 'rag':
            for b, a in s.ch: s.room[a + 2:a + 5] = np.maximum(s.room[a + 2:a + 5], s.rad * .92)
    def goal(s, R, X, c):
        g = s.g; n = len(R); H = R[:, s.host]; base = X[:, s.host]; o = np.zeros((n, len(s.x), 3)); N = n - 1
        if s.kind == 'rag': return base[:, None] + np.einsum('fij,kj->fki', H, s.x - g.P[s.host])
        for j, (bones, a) in enumerate(s.ch):
            k, sd = s.of[j]; sg = 1 if sd == '_L' else -1; m = len(bones); Q = H; o[:, a] = base + mv(H, s.x[a] - g.P[s.host]); t = np.arange(n) / N * 2 * np.pi * c['writhe_n']; ph = 1.9 * j + .7 * (sg > 0)
            for i in range(m):
                u = (i + 1) / m; w = c['writhe'] * (.4 + .8 * u); wx, wz = w * (np.sin(t - 1.05 * i + ph) + .35 * np.sin(2 * t - .8 * i + 2.1 * ph)), w * .8 * np.sin(t - .95 * i + 1.7 * ph + 1.3)
                e = 'ABCD'.index(k); reach = c['reach'] / m * (1.5 - u) * (1., 1., .9, .6)[e]; fan = c['open'] / m * (.35, .75, 1.1, .8)[e] * (1.4 - .8 * u); cu = c['coil'] / m * 2 * u * u
                Q = Q @ rot(-(reach + cu) + wx, 0, sg * fan + wz); o[:, a + i + 1] = o[:, a + i] + mv(Q, s.x[a + i + 1] - s.x[a + i])
        return o
    def run(s, R, X, c, loop, start=None, sub=8):
        sub = 14
        n = len(R); G = s.goal(R, X, c); at = lambda V: X[:, s.capb] + mv(R[:, s.capb], V - s.g.P[s.capb]); q = sim(n, s.x, s.pin, G, s.w, s.x, s.ci, s.cj, s.cl, s.ck, at(s.A0), at(s.B0), s.rad, s.room, c['wind'], sub, 2.2 if s.kind == 'ten' else 1.6, 5 if loop else 1, s.floor, loop, G[0] if start is None else start, start is not None); w = np.minimum(np.arange(n), 3)[:, None, None] / 3 if not loop else 1.; return q * (1 - w) + w * gf(q, 1.3 if s.kind == 'ten' else .9, axis=0, mode='nearest') if not loop else np.concatenate([(z := gf(q[:-1], 1.3 if s.kind == 'ten' else .9, axis=0, mode='wrap')), z[:1]])
    def bones(s, R, X, p):
        g = s.g; H = R[:, s.host]
        for q, (bones, a) in enumerate(s.ch):
            prev = H; c = q % 5; pan = s.kind == 'rag'; lo_, hi_ = (s.ch[q - c][1], s.ch[q - c + 4][1]) if pan else (0, 0)
            for r, b in enumerate(bones):
                d0 = s.x[a + r + 1] - s.x[a + r]; d1 = p[:, a + r + 1] - p[:, a + r]
                if pan: w = lambda z: (z[..., hi_ + r, :] + z[..., hi_ + r + 1, :]) - (z[..., lo_ + r, :] + z[..., lo_ + r + 1, :]); w0 = w(s.x); w0 = w0 - U(d0) * (w0 @ U(d0)); w1 = w(p); wide = np.linalg.norm(w1, axis=1); ax_ = U(d1); w1 = w1 - ax_ * (w1 * ax_).sum(1, keepdims=True); prev = vr(hold(rv(swing(mv(prev, d0), d1)), 100)) @ prev; ax_ = U(mv(prev, d0)); q0 = mv(prev, w0); tw = np.arctan2((np.cross(q0, w1) * ax_).sum(1), (q0 * w1).sum(1)) * np.clip(np.linalg.norm(w1, axis=1) / wide * 2.5 - 1, 0, 1); prev = vr(ax_ * np.radians(24) * np.tanh(tw / np.radians(24))[:, None]) @ prev
                else: prev = vr(hold(rv(swing(mv(prev, d0), d1)), 62)) @ prev
                i = g.id[b]; j = g.par[i]; R[:, i] = prev; X[:, i] = X[:, j] + mv(R[:, j], g.P[i] - g.P[j])
        if s.kind == 'rag': i = g.id['Tabard']; a = s.ch[2][1]; R[:, i] = swing(mv(H, s.x[a + 2] - s.x[a]), p[:, a + 2] - p[:, a]) @ H; X[:, i] = X[:, s.host] + mv(H, g.P[i] - g.P[s.host])
def local(g, R): par = np.maximum(g.par, 0); q = T(R[:, par]) @ R; q[:, 0] = R[:, 0]; return q
def fk(g, q, b):      # packed turns and the hip's way -> world, to check what is really stored
    R = np.zeros_like(q); X = np.zeros((len(q), g.B, 3)); R[:, 0] = np.eye(3)
    for i in range(1, g.B): j = g.par[i]; R[:, i] = R[:, j] @ q[:, i]; X[:, i] = b if i == 1 else X[:, j] + mv(R[:, j], g.P[i] - g.P[j])
    return R, X
