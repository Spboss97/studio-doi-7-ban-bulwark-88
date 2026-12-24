"""Makes creatures limber. A body whose back, hips and neck never bend looks carved out of wood however fast its legs run, so every move of a packed body gets, from what its own feet and wings do:
- a trunk that works with the legs: hips and shoulders swing against each other, the back bends and stretches in a gallop, weight goes over the foot that stands;
- a blow of the whole body: it draws back, throws itself forward, runs out and comes to rest;
- weight: neck, head, jaw, ears, tail and belly come after the body and swing past (a spring in every one of them);
- bones half way in every joint that bends much, so that skin does not crease there, and flesh that swings under soft bodies.
Feet stay where they stood: the legs reach for the old places again. Length and strike marks of the moves stay.
GODOT=... python3 nan/mem.py soi ta_soi        bodies must be fresh from pack.gd / xa.gd (a limber one is not made limber twice)"""
import json, os, subprocess, sys, tempfile
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bones import thin

HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.environ.get('GODOT', 'godot'); TAU = 2 * np.pi
QUAD, MAN, SPIDER, TOAD, BIRD, SPOOK = 'quad man spider toad bird spook'.split()
KIND = {'soi': QUAD, 'ky_si': QUAD, 'linh_xuong': MAN, 'linh_khien': MAN, 'cung_gai': MAN, 'tu_si_suong': MAN, 'hon_lanh': SPOOK, 'dom_lua': SPOOK, 'nhen_dem': SPIDER, 'coc_dam': TOAD, 'qua_sat': BIRD, 'doi_do': BIRD,
        'phu_01': MAN, 'phu_02': MAN, 'phu_03': SPIDER, 'phu_04': MAN, 'phu_05': MAN, 'phu_06': MAN, 'phu_07': MAN, 'phu_08': QUAD}
SLACK = {'tu_si_suong': .035, 'ky_si': .012}      # feet under a long robe may slip a little
MUCH = {'phu': .75, 'ta': .9}      # those that were given more life by hand need less
# how fast a part answers (times a second) and how soon it comes to rest (1: without swinging past)
LAG = {'neck': (5.2, .62), 'neck2': (4.6, .56), 'head': (4.2, .52), 'jaw': (6, .5), 'earL': (4, .3), 'earR': (4, .3), 'abdomen': (2.6, .42), 'palpL': (4, .4), 'palpR': (4, .4), 'crest': (4, .3), 'snout': (6, .4), 'tail1': (3, .4), 'throat': (3.4, .35), 'yem': (3.2, .35), 'song0': (3, .4), 'duoi0': (2.6, .4), 'duoi1': (2.6, .4), 'mieu': (3.2, .4), 'tomb': (3.4, .5), 'tr0': (3, .5), 'tr1': (3, .5), 'tr2': (3, .5), 'crow': (4, .4)}
FLESH = {'soi': 1, 'ta_soi': 1, 'coc_dam': 1, 'ta_coc_dam': 1, 'ky_si': 1, 'ta_ky_si': 1, 'qua_sat': 1, 'ta_qua_sat': 1, 'doi_do': 1, 'phu_08': 1}


def eul(p, y, r): return Rot.from_euler('ZXY', np.stack(np.broadcast_arrays(r, p, y), -1)).as_matrix()      # pitch: nose down; yaw: nose to the left; roll: left side up
def T_(m): return np.swapaxes(m, -1, -2)
def norm_(x): x = x - (x.max() + x.min()) / 2; return x / max(np.abs(x).max(), 1e-6)


class Beast_:
    def __init__(s, path):
        f = open(path, 'rb').read(); n = int.from_bytes(f[:4], 'little'); s.h = json.loads(f[4:4 + n]); s.N = s.h['bones']; s.P = [int(p) for p in s.h['parents']]; s.off = np.array(s.h['offs']); B = len(s.N); s.C = {}
        for c, q in s.h['clips'].items(): K = int(q['K']); a = np.frombuffer(f, 'f4', K * B * 7, 4 + n + int(q['at'])).reshape(K, B, 7).astype(float); s.C[c] = [Rot.from_quat(a[..., :4].reshape(-1, 4)).as_matrix().reshape(K, B, 3, 3), a[..., 4:].copy()]
        s.rest = np.zeros((B, 3))
        for i, p in enumerate(s.P): s.rest[i] = s.off[i] + (s.rest[p] if p >= 0 else 0)

    def i(s, n): return s.N.index(n)
    def fk(s, R, T):
        G = np.zeros_like(R); X = np.zeros_like(T)
        for i, p in enumerate(s.P):
            if p < 0: G[:, i], X[:, i] = R[:, i], T[:, i]
            else: G[:, i] = G[:, p] @ R[:, i]; X[:, i] = X[:, p] + np.einsum('kij,kj->ki', G[:, p], T[:, i])
        return G, X


def reach(b, R, T, G, X, chain, goal, Gfoot, loop, rounds=22):
    """Bends a leg (chain: its joints from the hip on, the foot last) until the foot is at goal again and as it was turned. Gives how far it still is.
    What the joints do for that is smoothed over the frames, or a leg that is nearly straight would snap from one way of bending to another."""
    p0 = b.P[chain[0]]; Gp = G[:, p0]; Xp = X[:, p0]; n = len(chain); was = R[:, chain].copy(); hip = Xp + np.einsum('kij,kj->ki', Gp, T[:, chain[0]]); long = sum(np.linalg.norm(b.off[i]) for i in chain[1:]); d = goal - hip; m = np.linalg.norm(d, axis=1, keepdims=True); lim = .992 * long; near = hip + d * np.where(m > .95 * lim, .95 * lim + .05 * lim * np.tanh((m - .95 * lim) / (.05 * lim)), m) / np.maximum(m, 1e-9)
    def run():
        g, x = Gp, Xp; gs, xs = [], []
        for i in chain: x = x + np.einsum('kij,kj->ki', g, T[:, i]); g = g @ R[:, i]; gs.append(g); xs.append(x)
        return gs, xs
    def bend(rounds, to):
        for _ in range(rounds):
            for j in range(n - 2, -1, -1):
                gs, xs = run(); a = xs[-1] - xs[j]; c = to - xs[j]; ax = np.cross(a, c); s_ = np.linalg.norm(ax, axis=1); w = np.arctan2(s_, (a * c).sum(1)); D = Rot.from_rotvec(ax / np.maximum(s_, 1e-9)[:, None] * np.clip(w, 0, .12)[:, None]).as_matrix(); up = Gp if j == 0 else gs[j - 1]; R[:, chain[j]] = T_(up) @ D @ gs[j]
    for times, wide in ((rounds, 3), (8, 2), (6, 1), (4, 0)):
        bend(times, near)
        if wide:
            for j in range(n - 1):
                e = Rot.from_matrix(R[:, chain[j]] @ T_(was[:, j])).as_rotvec()
                for _ in range(wide * 2):
                    q = np.concatenate([e[-2:-1], e, e[1:2]]) if loop else np.concatenate([e[:1], e, e[-1:]]); e = .25 * q[:-2] + .5 * e + .25 * q[2:]
                R[:, chain[j]] = Rot.from_rotvec(e).as_matrix() @ was[:, j]
    gs, xs = run(); R[:, chain[-1]] = T_(gs[-2]) @ Gfoot; return np.linalg.norm(xs[-1] - goal, axis=1)


def spring(target, f, z, loop, sub=4):
    """What hangs on a spring follows target (K turns); a move that goes round is played until it closes."""
    K = len(target); w0 = TAU * f; h = 1 / 60 / sub; R = target[0].copy(); w = np.zeros(3); out = np.zeros_like(target); rounds = 4 if loop else 1; N = K - 1 if loop else K
    for r in range(rounds):
        for k in range(N):
            out[k] = R; nx = target[(k + 1) % N if loop else min(k + 1, K - 1)]; now = target[k]; d = Rot.from_matrix(nx @ now.T).as_rotvec()
            for q in range(sub): aim = Rot.from_rotvec(d * (q + 1) / sub).as_matrix() @ now; e = Rot.from_matrix(aim @ R.T).as_rotvec(); w = w + h * (w0 * w0 * e - 2 * z * w0 * w); R = Rot.from_rotvec(w * h).as_matrix() @ R
    if loop: out[-1] = out[0]
    return out


def thrust_(t, secs, ts):
    """The road of a blow: back, forth, out, to rest."""
    ts = np.clip(ts, .12, secs - .12); rest = secs - ts; return PchipInterpolator([-1, 0, ts * .58, ts * .80, ts + .02, ts + .02 + .16 * rest, ts + .5 * rest, ts + .76 * rest, secs, secs + 1], [0, 0, -1, -.72, 1, .82, .10, -.14, 0, 0])(t)


def halved(R):
    """Half of every turn. Past half a round the short way is suddenly the other way: the turn is followed through, not looked at frame by frame."""
    q = Rot.from_matrix(R).as_quat(); q *= np.where(q[:1, 3:] < 0, -1, 1)
    for k in range(1, len(q)): q[k] *= 1 if q[k] @ q[k - 1] >= 0 else -1
    s_ = np.linalg.norm(q[:, :3], axis=1); a = np.arctan2(s_, q[:, 3]) / 2; a = np.minimum(a, .62); return Rot.from_quat(np.column_stack([q[:, :3] / np.maximum(s_, 1e-9)[:, None] * np.sin(a)[:, None], np.cos(a)])).as_matrix()


# where a head, a weapon or a hanging chain would go into the ground or fly: this much and no more
CAP = {('soi', 'attack2'): .5, ('coc_dam', 'attack2'): .5, ('ky_si', 'attack2'): .05, ('hon_lanh', 'attack1'): .02, ('linh_khien', 'attack1'): .7, ('linh_xuong', 'attack2'): .7, ('ta_soi', 'attack1'): .5, ('ta_soi', 'attack2'): .5, ('ta_soi', 'howl'): .3, ('ta_cung_gai', 'attack2'): .4, ('ta_linh_xuong', 'attack2'): .5, ('phu_01', 'attack2'): .3, ('phu_02', 'attack2'): .2, ('phu_02', 'attack3'): .5, ('phu_04', 'attack2'): .2, ('phu_04', 'attack3'): .3, ('phu_06', 'attack1'): .4, ('phu_06', 'attack2'): .4, ('phu_06', 'attack3'): .4, ('phu_08', 'attack2'): .3, ('phu_05', 'attack3'): .5}


def limber(b, name):
    base = name.replace('ta_', ''); kind = KIND[base]; much = MUCH.get(name.split('_')[0], 1.); q = 'q_' if b.N[0] == 'q_root' else ''; has = lambda n: n in b.N; I = b.i
    trunk = [q + n for n in ('hips', 'spine', 'spine_002', 'chest', 'neck', 'neck2', 'spine_005', 'head') if has(q + n)]; hi = I(q + 'hips'); size = max(b.rest[I(trunk[-1])][1], .5); leg = b.rest[hi][1]
    if kind == QUAD: legs = {S + e: [I(q + n + S) for n in c] for S in 'LR' for e, c in (('f', ('scap', 'arm', 'fore', 'paw')), ('h', ('thigh', 'shin', 'hock', 'hpaw')))}
    elif kind == SPIDER: legs = {S + str(k): [I('leg%d%s%s' % (k, c, S)) for c in 'abc'] for S in 'LR' for k in range(4)}
    elif kind == TOAD: legs = {S + e: [I(n + S) for n in c] for S in 'LR' for e, c in (('f', ('arm', 'fore', 'hand')), ('h', ('thigh', 'shin', 'foot')))}
    elif kind == MAN: legs = {S + 'h': [I(n + S) for n in ('thigh', 'shin', 'foot')] for S in 'LR'}
    else: legs = {}
    riders = [n for n in ('spine', 'chest', 'neck', 'head') if q and has(n)]; ref = b.C['idle'][0][0]; report = {}
    for c, (R0, T0) in b.C.items():
        if c.startswith('die') or c == 'rise': continue
        info = b.h['clips'][c]; loop = info['loop']; K = len(R0); t = np.linspace(0, info['secs'], K); G0, X0 = b.fk(R0, T0); w1 = TAU * t / info['secs']; go = 'walk' if c == 'walk' else 'run' if c == 'run' else ''
        tip = {}
        for k_, ch in legs.items():      # a spider's leg ends beyond its last joint
            tip[k_] = X0[:, ch[-1]]
        for amp, bow in [(a, d) for a in (1., .75, .5, .3) for d in (0., .03, .06, .09)] + [(.15, 0.), (0., 0.)]:      # legs too short for it: first the body sinks a little, then it does less
            A = much * amp * CAP.get((name, c), 1.); D = {n: [np.zeros(K), np.zeros(K), np.zeros(K)] for n in trunk + riders + (['abdomen'] if has('abdomen') else [])}; move = np.zeros((K, 3)); R = R0.copy(); T = T0.copy()
            def add(n, p=0, y=0, r=0):
                if q + n in D: n = q + n
                if n in D: D[n][0] += p; D[n][1] += y; D[n][2] += r
            if loop and go and kind in (QUAD, MAN, TOAD) and legs:
                z = lambda k_: norm_(tip[k_][:, 2]); lift = lambda k_: np.maximum(tip[k_][:, 1] - tip[k_][:, 1].min(), 0) / max(np.ptp(tip[k_][:, 1]), 1e-6)
                zh = (tip['Lh'] - tip['Rh'])[:, 2] / leg; lh = lift('Lh') - lift('Rh')
                if kind == QUAD:
                    zf = (tip['Lf'] - tip['Rf'])[:, 2] / leg; lf = lift('Lf') - lift('Rf'); st = norm_((tip['Lf'] + tip['Rf'] - tip['Lh'] - tip['Rh'])[:, 2]); gal = np.ptp((tip['Lf'] + tip['Rf'] - tip['Lh'] - tip['Rh'])[:, 2]) / leg; gal = min(gal / 1.2, 1)
                    zh, zf = np.clip(zh, -.9, .9), np.clip(zf, -.9, .9); add('hips', .20 * gal * st * A, -.17 * zh * A, -.075 * lh * A); add('spine', 0, -.03 * (zh + zf) * A, 0); add('chest', -.15 * gal * st * A, -.15 * zf * A, -.07 * lf * A); add('neck', .05 * gal * st * A, -.06 * zf * A, -.02 * lf * A); add('neck2', .05 * gal * st * A, 0, 0)
                    nod = .05 * np.cos(2 * w1 + .6) * (1 - gal); add('neck', nod * A); add('neck2', nod * A * .6); move[:, 0] = -.030 * leg * (lh + lf) / 2 * A; move[:, 1] = -.045 * leg * gal * st * A + .012 * leg * np.cos(2 * w1) * (1 - gal) * A
                elif kind == MAN:
                    zh = np.clip(zh, -.8, .8); e = 1.25 if go == 'run' else 1.
                    for n, sign in (('hips', -1), ('spine', -1), ('spine_002', 1), ('chest', 1)):      # the hip goes with the leg, the shoulder against it. Where it was made the other way round, that is taken out first, or the two would cancel and leave a plank
                        if has(n):
                            yaw = np.unwrap(np.arctan2(G0[:, I(n), 0, 2], G0[:, I(n), 2, 2])); k0 = (yaw - yaw.mean()) @ (zh - zh.mean()) / max((zh - zh.mean()) @ (zh - zh.mean()), 1e-9)
                            if k0 * sign < 0: add(n, 0, -k0 * (zh - zh.mean()) * amp)
                    add('hips', 0, -.20 * e * zh * A, -.065 * lh * A); add('spine', 0, -.02 * zh * A, -.01 * lh * A); add('spine_002', 0, .08 * zh * A, .01 * lh * A); add('chest', .03 * np.cos(2 * w1) * A, .17 * e * zh * A, .045 * lh * A); add('neck', 0, .06 * zh * A, .02 * lh * A); add('head', -.02 * np.cos(2 * w1) * A, 0, .015 * lh * A); move[:, 0] = -.032 * leg * lh * A
                else:      # a hop: the nose goes up with the leap and down with the fall
                    v = np.gradient(X0[:, hi, 1]) if not loop else np.gradient(np.r_[X0[-2:-1, hi, 1], X0[:, hi, 1], X0[1:2, hi, 1]])[1:-1]; v = v / max(np.abs(v).max(), 1e-6) if np.ptp(X0[:, hi, 1]) > .03 else v * 0; add('hips', -.17 * v * A); add('chest', -.22 * v * A); add('head', -.10 * v * A, .05 * np.sin(w1) * A)
            elif loop and go and kind == SPIDER:
                up = {k_: np.maximum(X0[:, ch[2], 1] - np.min(X0[:, ch[2], 1]), 0) / leg for k_, ch in legs.items()}; l = sum(up[k_] * (1 if k_[0] == 'L' else -1) for k_ in up); f = sum(up[k_] * (1.5 - int(k_[1:])) for k_ in up); a = sum(up.values())
                add('hips', -.05 * norm_(f) * A, .05 * np.sin(w1) * A, -.055 * norm_(l) * A); add('abdomen', .05 * norm_(a) * A, -.13 * np.sin(w1 - .7) * A, .07 * norm_(l) * A); move[:, 0] = -.02 * size * norm_(l) * A; move[:, 1] = .02 * size * norm_(a) * A
            elif loop and kind == BIRD:
                wing = norm_((X0[:, I('wing3L'), 1] + X0[:, I('wing3R'), 1]) / 2 - X0[:, hi, 1]); vw = norm_(np.gradient(np.r_[wing[-2], wing, wing[1]])[1:-1]); a = {'walk': .8, 'run': 1.}.get(c, .8) * A; big = np.linalg.norm(b.rest[I('wing3L')] - b.rest[I('wing1L')])
                move[:, 1] = -.11 * big * wing * a; move[:, 2] = -.04 * big * vw * a; add('hips', .16 * vw * a, 0, .03 * np.sin(w1) * a); add('chest', .09 * vw * a, 0, .03 * np.sin(w1) * a); add('neck', -.05 * vw * a, .03 * np.sin(w1) * a); add('head', -.06 * vw * a, .05 * np.sin(w1) * a)
            elif loop and kind == SPOOK:
                a = {'walk': 1., 'run': 1.2}.get(c, .8) * A; move[:, 0] = .035 * size * np.sin(w1) * a; move[:, 1] = .022 * size * np.sin(2 * w1 + .5) * a; add('hips', .03 * np.sin(2 * w1) * a, .08 * np.cos(w1) * a, -.08 * np.cos(w1) * a); add('spine', .04 * np.sin(2 * w1 - .5) * a, .05 * np.cos(w1 - .5) * a, -.05 * np.cos(w1 - .5) * a); add('chest', .06 * np.sin(2 * w1 - 1) * a, -.07 * np.cos(w1 - .8) * a, .05 * np.cos(w1 - .9) * a); add('neck', .03 * np.sin(2 * w1 - 1.4) * a, 0, .05 * np.cos(w1 - 1.3) * a); add('head', -.03 * np.sin(2 * w1 - 1.8) * a, .07 * np.sin(w1 - 1.2) * a, .07 * np.cos(w1 - 1.7) * a)
            elif loop:      # it stands: weight from foot to foot, breath, a look round
                a = A * (.8 if kind == MAN else 1.); move[:, 0] = .018 * leg * np.sin(w1) * a; move[:, 1] = -.008 * leg * (1 - np.cos(2 * w1)) * a; add('hips', .012 * np.sin(2 * w1) * a, .035 * np.sin(w1 + .4) * a, .030 * np.sin(w1) * a); add('spine', .012 * np.sin(2 * w1 - .3) * a, 0, .005 * np.sin(w1) * a); add('chest', -.030 * np.sin(2 * w1 - .6) * a, -.045 * np.sin(w1 - .3) * a, -.022 * np.sin(w1 - .3) * a); add('neck', .02 * np.sin(2 * w1 - 1) * a, .06 * np.sin(w1 - .8) * a, -.01 * np.sin(w1 - .6) * a); add('neck2', .02 * np.sin(2 * w1 - 1.2) * a, .05 * np.sin(w1 - 1.1) * a); add('head', .015 * np.sin(2 * w1 - 1.5) * a, .08 * np.sin(w1 - 1.3) * a, .035 * np.sin(w1 - 1.5) * a); add('abdomen', .06 * np.sin(2 * w1 - .8) * a, .05 * np.sin(w1 - .9) * a, 0)
            else:
                env = np.clip(np.minimum(t, info['secs'] - t) / .14, 0, 1); env = env * env * (3 - 2 * env); gain = {'hit': .8}.get(c, .55 if kind == MAN else .5) * A
                for n in trunk[1:] + riders:      # what the back already does it does more
                    i = I(n); d = Rot.from_matrix(R0[:, i] @ ref[i].T).as_rotvec(); m = np.linalg.norm(d, axis=1, keepdims=True); more = d * gain * env[:, None]; more *= np.minimum(1, .22 / np.maximum(np.linalg.norm(more, axis=1, keepdims=True), 1e-9)); R[:, i] = Rot.from_rotvec(more).as_matrix() @ R[:, i]
                go_ = T0[:, hi] - b.C['idle'][1][0, hi]; move += np.clip(go_ * .45 * A * env[:, None], -.10 * leg, .10 * leg)
                if c.startswith('attack') or c.startswith('phase'):
                    ts = info['marks'].get('strike', info['secs'] * .4); late = lambda d: thrust_(t - d, info['secs'], ts); w = late(0.); back = np.minimum(w, 0); far_ = {QUAD: .20, SPIDER: .15, TOAD: .12, MAN: .07, BIRD: .16, SPOOK: .10}[kind] * leg
                    move[:, 2] += far_ * w * A; move[:, 1] += .11 * leg * back * A * (kind != BIRD)
                    if kind == QUAD: add('hips', .13 * w * A); add('spine', .06 * late(.015) * A); add('chest', (.05 * late(.03) - .13 * back) * A); add('neck', .13 * late(.04) * A); add('neck2', .15 * late(.055) * A); add('head', -.06 * late(.075) * A)
                    elif kind in (SPIDER, TOAD): add('hips', (.10 * w + .14 * back) * A); add('chest', .10 * late(.02) * A); add('head', -.08 * late(.04) * A); add('abdomen', -.24 * late(.05) * A)
                    elif kind == MAN: add('hips', .05 * w * A); add('spine', .05 * late(.02) * A); add('spine_002', .03 * late(.03) * A); add('chest', .09 * late(.035) * A); add('neck', .04 * late(.06) * A); add('head', -.05 * late(.07) * A)
                    else: add('hips', .10 * w * A); add('spine', .06 * late(.02) * A); add('chest', .11 * late(.03) * A); add('neck', .06 * late(.05) * A); add('head', -.07 * late(.07) * A)
                    if riders: add('hips', 0); [D[n].__setitem__(0, D[n][0] + e * late(.04) * A) for n, e in zip(riders, (.05, .10, .05, -.03)) if n in D]
            move[:, 1] -= bow * leg * (1 if loop else env)
            # the turns are told as the world sees them; each bone takes what its parent has not already given it
            T[:, hi] = T0[:, hi] + move; G, X = b.fk(R, T)
            W = {n: eul(*D[n]) for n in D}; done = {}
            for i, p in enumerate(b.P):
                n = b.N[i]
                if n in W:
                    a = p
                    while a >= 0 and b.N[a] not in W: a = b.P[a]
                    mine = W[n] if a < 0 or n in riders[:1] else T_(W[b.N[a]]) @ W[n]; g = G[:, i]; up = G[:, p] if p >= 0 else np.eye(3)[None]; R[:, i] = T_(up) @ mine @ up @ R[:, i]
            if kind == BIRD and loop:      # the wing is a whip: its tip comes last
                for S in 'LR':
                    for n, d in (('wing2', .035), ('wing3', .07), ('fan0', .10), ('fan1', .10), ('fan2', .10), ('fin0', .10), ('fin1', .10), ('fin2', .10), ('fin3', .10), ('fin0b', .13), ('fin1b', .13), ('fin2b', .13), ('fin3b', .13)):
                        if has(n + S): i = I(n + S); r = R[:-1, i]; sh = int(round(d * (K - 1) * .8)); r = np.roll(r, sh, 0); m = Rot.from_matrix(r).mean().as_matrix(); r = Rot.from_rotvec(Rot.from_matrix(r @ m.T).as_rotvec() * (1 + .22 * A)).as_matrix() @ m; R[:-1, i] = r; R[-1, i] = r[0]
            for i, p in enumerate(b.P):      # what comes after the body
                n = b.N[i]; k_ = n[len(q):] if q and n.startswith(q) else n
                if q and not n.startswith(q) and n in ('neck', 'head', 'jaw'): k_ = n
                if A > 0 and k_ in LAG and not any(s_['root'] == n for s_ in b.h['springs']):
                    f, zt = LAG[k_]; f = f * (1.35 if go == 'run' else 1.) / (1.15 if name[:3] in ('ta_', 'phu') else 1.); G, X = b.fk(R, T); g = spring(G[:, i], f, zt, loop); r = T_(G[:, p]) @ g; e = Rot.from_matrix(r @ T_(R[:, i])).as_rotvec(); m = np.linalg.norm(e, axis=1, keepdims=True); e *= np.minimum(1, .30 / np.maximum(m, 1e-9)); R[:, i] = Rot.from_rotvec(e).as_matrix() @ R[:, i]
                    if not loop: x = np.clip((info['secs'] - t) / .12, 0, 1)[:, None]; R[:, i] = Rot.from_rotvec(Rot.from_matrix(R[:, i] @ T_(R0[:, i])).as_rotvec() * x).as_matrix() @ R0[:, i]
            G, X = b.fk(R, T); worst = 0.
            for k_, ch in legs.items():
                y = X0[:, ch[-1], 1]; air = np.clip((y - y.min()) / (.07 * leg), 0, 1); worst = max(worst, (reach(b, R, T, G, X, ch, X0[:, ch[-1]], G0[:, ch[-1]], loop) * (1 - .88 * air)).max())      # a foot in the air need not be so exact
            quick = lambda q: max(np.arccos(np.clip((np.trace(T_(q[:-1, i]) @ q[1:, i], axis1=1, axis2=2) - 1) / 2, -1, 1)).max() for ch in legs.values() for i in ch) if legs else 0.
            if quick(R) > max(.42, 1.45 * quick(R0)): worst += 1.; continue      # a leg that snaps is worse than a stiff back
            if worst < SLACK.get(base, .008) * max(size, 1): break
        if loop: R[-1] = R[0]; T[-1] = T[0]
        b.C[c] = [R, T]; report[c] = (amp, worst, bow)
    return report


def more_bones(b, name):
    """Half-way bones for the joints that bend most, and flesh. Their moves are half of what the joint does."""
    q = 'q_' if b.N[0] == 'q_root' else ''; got = []; names = ['spine', 'chest', 'neck', 'neck2', 'head', 'armL', 'armR', 'foreL', 'foreR', 'thighL', 'thighR', 'shinL', 'shinR', 'hockL', 'hockR', 'abdomen', 'wing1L', 'wing1R', 'wing2L', 'wing2R'] + ['leg%d%s%s' % (k, c, S) for k in range(4) for c in 'ab' for S in 'LR']
    if name[:3] != 'phu' and not b.h['meta'].get('far'):
        for n in names:
            n = q + n
            if n in b.N and b.P[b.i(n)] >= 0: i = b.i(n); p = b.P[i]; got.append(dict(kind='half', name=n + '_nua', parent=p, of=i, off=b.off[i].tolist()))
    if name in FLESH:
        hips = b.i(q + 'hips'); top = [b.i(q + n) for n in ('hips', 'spine', 'chest') if q + n in b.N]; h, c = b.rest[hips], b.rest[b.i(q + 'chest')]; up = min(h[1], c[1]); z0, z1 = sorted((h[2], c[2])); mid = (h + c) / 2; hold = b.i(q + 'spine') if q + 'spine' in b.N else hips; d = .36 * up
        got.append(dict(kind='flesh', name='bung_thit', parent=hold, off=(mid - b.rest[hold] + [0, .02 * up, 0]).tolist(), y0=float(mid[1] - .02 * up), y1=float(mid[1] - .34 * up), z0=float(z0 - .10 * up), z1=float(z1 + .30 * up), soft=float(.30 * up), k=.62, **{'from': top}))
        b.h['springs'].append(dict(root='bung_thit', end='bung_thit', tip=[0., float(-d), 0.], r=.04, stiff=3.4, drag=.30, grav=0., kind='flesh'))
    return got


def write(b, path, more, skin=None):
    buf = []; at = [0]
    def put(a): x = np.ascontiguousarray(a, 'f4').tobytes(); buf.append(x); r = [at[0], len(x)]; at[0] += len(x); return r
    B = len(b.N); h = dict(more=more, springs=b.h['springs'], meta=dict(mem=1), clips={})
    for c, (R, T) in b.C.items():
        K = len(R); info = b.h['clips'][c]; t = np.linspace(0, info['secs'], K); tr = []; al = [(i, R[:, i]) for i in range(B)] + [(B + j, halved(R[:, m['of']])) for j, m in enumerate(more) if m['kind'] == 'half']
        for i, r in al:
            x = Rot.from_matrix(r).as_quat()
            for k in range(1, K): x[k] *= 1 if x[k] @ x[k - 1] >= 0 else -1
            if np.abs(x[:, :3]).max() > 5e-5: k = thin(x, .0011); tr.append([i, 0, put(t[k]), put(x[k])])
        for i in range(B):
            if np.abs(T[:, i] - b.off[i]).max() > 5e-5: k = thin(T[:, i], .0005); tr.append([i, 1, put(t[k]), put(T[k, i])])
        for j, m in enumerate(more):
            if m['kind'] == 'half' and np.abs(T[:, m['of']] - b.off[m['of']]).max() > 5e-5: x = T[:, m['of']]; k = thin(x, .0005); tr.append([B + j, 1, put(t[k]), put(x[k])])
        h['clips'][c] = dict(secs=info['secs'], loop=info['loop'], marks=info['marks'], tracks=tr)
    if skin: h["skin"] = [put(skin[0]), put(skin[1])]
    j = json.dumps(h).encode(); open(path, 'wb').write(len(j).to_bytes(4, 'little') + j + b''.join(buf))


def one(n, d):
    b = Beast_(f'{d}/{n}.mem')
    if b.h['meta'].get('mem'): print(n, 'đã mềm rồi: đóng gói lại từ đầu rồi hãy làm'); return False
    r = limber(b, n); m = more_bones(b, n); write(b, f'{d}/{n}.moi', m); print(n, ' '.join('%s %.2f-%.2f/%.0fmm' % (c, a, d_, w * 1000) for c, (a, w, d_) in r.items()), '+%d xương' % len(m), flush=True); return True


if __name__ == '__main__':
    from multiprocessing import Pool
    names = sys.argv[1:]; d = os.environ.get('TAM') or tempfile.mkdtemp(); root = os.path.dirname(HERE); run = lambda *a: subprocess.run([GODOT, '--headless', '--path', root, '-s', 'nan/mem_ra.gd', '--', *a], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout
    print('\n'.join(l for l in run('ra', d, *names).splitlines() if 'KHAC' in l or 'ERROR' in l))
    with Pool(int(os.environ.get('NHANH', 4))) as p: ok = p.starmap(one, [(n, d) for n in names])
    good = [n for n, k in zip(names, ok) if k]; print('\n'.join(l for l in run('vao', d, *good).splitlines() if l.startswith(('mem', 'LA', 'MAT')))) if good else None
