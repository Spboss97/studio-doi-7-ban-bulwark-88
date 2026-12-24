"""Heals the small faults that tuyen/thu-chuyen-dong.py finds in a packed body: GODOT=... python3 nan/lanh.py NAMES      (after mem.py; may be run again)
A body that dips into the ground is lifted while its feet stay; a foot that drags over the ground in a blow steps instead; in walk and run a planted foot goes back
exactly as fast as the ground does; a joint that snaps is eased over a few pictures; a fall comes to rest instead of stopping dead. What is clean is not touched."""
import os, sys, re, subprocess, tempfile, importlib.util
import numpy as np
from scipy.ndimage import gaussian_filter1d as gauss, maximum_filter1d as wide
from scipy.spatial.transform import Rotation as Rot
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); import mem
_s = importlib.util.spec_from_file_location('thu', ROOT + '/tuyen/thu-chuyen-dong.py'); thu = importlib.util.module_from_spec(_s); _s.loader.exec_module(thu)
T_ = mem.T_


def legs_of(b):
    q = 'q_' if b.N[0] == 'q_root' else ''; out = []
    for S in 'LR':
        for c in (('scap', 'arm', 'fore', 'paw'), ('thigh', 'shin', 'hock', 'hpaw'), ('thigh', 'shin', 'foot')) + ((('arm', 'fore', 'hand'),) if 'chanL1' in b.N or 'throat' in b.N or 'yem' in b.N else ()):
            if all(q + n + S in b.N for n in c): out.append([b.i(q + n + S) for n in c])
        out += [[b.i('leg%d%s%s' % (k, c, S)) for c in 'abc'] for k in range(4) if 'leg%dc%s' % (k, S) in b.N]
    return out


def ease(r, w, sig):
    """Rotations over time made softer where w is 1."""
    q = Rot.from_matrix(r).as_quat()
    for k in range(1, len(q)): q[k] *= 1 if q[k] @ q[k - 1] >= 0 else -1
    s = gauss(q, sig, axis=0, mode='nearest'); s = q + (s - q) * w[:, None]; return Rot.from_quat(s / np.linalg.norm(s, axis=1, keepdims=True)).as_matrix()


SOFT = {('coc_dam', 'run'): .45, ('ta_coc_dam', 'run'): .3}      # both feet of a leap at once: only so much, or the leap starts with a jolt


def arms(b, R, T, k, caps, held, loop, swing, out_):
    """An elbow that stands out as none can is turned back round the line from shoulder to hand; an arm or a weapon that lies inside the body is moved out of it."""
    did = False; run = lambda x, s: (np.concatenate([(y := gauss(x[:-1], s, axis=0, mode='wrap')), y[:1]]) if loop else gauss(x, s, axis=0, mode='nearest')); big = lambda x, s: np.r_[(y := wide(x[:-1], s, mode='wrap')), y[:1]] if loop else wide(x, s, mode='nearest')
    if 'chest' not in b.N: return False
    for S, g in (('L', 1.), ('R', -1.)):
        if any(q + S not in b.N for q in ('arm', 'fore', 'hand')): continue
        A, F, H = (b.i(q + S) for q in ('arm', 'fore', 'hand')); ch = b.i('chest'); I = b.i('item' + S) if 'item' + S in b.N else -1
        def put(D):      # turns the whole arm round the shoulder; the hand stays turned as it was
            G, X = b.fk(R, T); up = G[:, b.P[A]]; R[:, A] = T_(up) @ D @ G[:, A]; R[:, H] = T_(D @ G[:, b.P[H]]) @ G[:, H]
            if loop: R[-1] = R[0]
        for _ in range(6 if swing else 0):
            G, X = b.fk(R, T); C = G[:, ch]; loc = lambda x: np.einsum('kji,kj->ki', C, x); sh = loc(X[:, A]); el = loc(X[:, F]); wr = loc(X[:, H]); ax = wr - sh; ax /= np.linalg.norm(ax, axis=1, keepdims=True); e = el - sh; La = np.linalg.norm(e, axis=1); e = e - ax * (e * ax).sum(1, keepdims=True); up = np.clip(ax[:, 1] / .8, 0, 1); up = up * up * (3 - 2 * up)
            h = np.stack([g * (.40 + .5 * up), -1 + .5 * up, -.45 + .8 * up], 1); h = h - ax * (h * ax).sum(1, keepdims=True); ok = (np.linalg.norm(e, axis=1) > .16 * La) & (np.linalg.norm(h, axis=1) > .16); an = np.unwrap(np.arctan2((np.cross(e, h) * ax).sum(1), (e * h).sum(1))); an -= 2 * np.pi * np.round(np.median(an) / 2 / np.pi); over = np.where(ok, np.maximum(np.abs(an) - np.radians(58 if loop else 66), 0), 0)
            if np.degrees(over.max()) < (3 if _ else 14): break      # what is only a little wide is left alone
            sg = np.sign(an[over.argmax()]); w = run(big(over, 5), 2.5) * sg; put(Rot.from_rotvec(np.einsum('kij,kj->ki', C, ax) * w[:, None]).as_matrix()); did = True
        for _ in range(12 if out_ else 0):
            G, X = b.fk(R, T); push = np.zeros((len(R), 3)); P_ = np.zeros((len(R), 3)); deep = np.zeros(len(R)); arm_ = [(X[:, F] + (X[:, H] - X[:, F]) * t, .86, 0) for t in (.35, .7, 1., 1.25)]
            if I >= 0 and len(held[S]): arm_ += [(X[:, I] + np.einsum('kij,j->ki', G[:, I], p), .80, 1) for p in held[S]]
            for p, slim, thing in arm_:
                for bone, a, z, r in caps:
                    if bone.startswith('thigh') and not thing: continue
                    i = b.i(bone); l = np.einsum('kji,kj->ki', G[:, i], p - X[:, i]); dd = z - a; t = np.clip((l - a) @ dd / max(dd @ dd, 1e-9), 0, 1); v = l - a - t[:, None] * dd; m = np.linalg.norm(v, axis=1); x = r * slim - m - (.008 if not thing else .028) * k; bet = x > deep
                    deep = np.where(bet, x, deep); push[bet] = (np.einsum('kij,kj->ki', G[:, i], v / np.maximum(m, 1e-6)[:, None]) / np.maximum(np.linalg.norm(p - X[:, A], axis=1), .15 * k)[:, None])[bet]
                    if bet.any(): P_ = np.where(bet[:, None], p - X[:, A], P_)
            if deep.max() < (.004 if _ else .018) * k: break
            r_ = P_ / np.maximum(np.linalg.norm(P_, axis=1, keepdims=True), 1e-6); rv = np.cross(r_, push) * deep[:, None]; f = deep.argmax(); w = np.linalg.norm(rv, axis=1); axis = rv[f] / max(w[f], 1e-9); l_ = f; z_ = f
            while l_ > 0 and w[l_ - 1] > 0: l_ -= 1
            while z_ < len(w) - 1 and w[z_ + 1] > 0: z_ += 1
            if not loop: w = np.where((np.arange(len(w)) >= l_) & (np.arange(len(w)) <= z_), np.maximum((rv @ axis), 0), 0)
            s = run(big(w, 7), 2.5); put(Rot.from_rotvec(axis * np.minimum(s * 1.15, .30)[:, None]).as_matrix()); did = True
    return did


def share(b, V, B, W, ix, k, loose):
    """Skin that is pulled apart in some move: the points there and round about take a little of their neighbours' bones."""
    _, one = np.unique(np.round(V, 5), axis=0, return_inverse=True); one = one.ravel(); N = one.max() + 1; e = np.unique(np.sort(np.concatenate([ix[:, :2], ix[:, 1:], ix[:, [2, 0]]]), 1), axis=0); l0 = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); far = np.zeros(len(e))
    for c, (R, T) in b.C.items():
        f = np.unique(np.linspace(0, len(R) - 1, 9).astype(int)); G, X = b.fk(R[f], T[f]); M = np.concatenate([G, (X - np.einsum('kbij,bj->kbi', G, b.rest))[..., None]], 3)
        for m in M: p = thu.skinned(m[None], V, B, W)[0]; far = np.maximum(far, np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1) - l0)
    if far.max() < .13 * k: return None
    E = one[e]; bad = np.zeros(N, bool); bad[E[far > .08 * k].ravel()] = True
    for _ in range(3): bad[E[bad[E].any(1)].ravel()] = True
    near = bad.copy(); near[E[bad[E].any(1)].ravel()] = True; ids = np.nonzero(near)[0]; at = np.full(N, -1); at[ids] = np.arange(len(ids)); w = np.zeros((len(ids), len(b.N)), 'f4'); first = np.full(N, -1); first[one] = np.arange(len(V))
    for j in range(B.shape[1]): np.add.at(w, (np.arange(len(ids)), B[first[ids], j]), W[first[ids], j])
    q = E[(at[E] >= 0).all(1)]; q = at[q[q[:, 0] != q[:, 1]]]; n = np.zeros(len(ids)); np.add.at(n, q.ravel(), 1); mv = bad[ids]
    for _ in range(14): s = np.zeros_like(w); np.add.at(s, q[:, 0], w[q[:, 1]]); np.add.at(s, q[:, 1], w[q[:, 0]]); w[mv] += (.6 * (s / np.maximum(n, 1)[:, None] - w))[mv]
    v = np.nonzero(bad[one])[0]; ww = w[at[one[v]]]; o = np.argsort(-ww, 1)[:, :4]; x = np.take_along_axis(ww, o, 1); x /= x.sum(1, keepdims=True); u = np.round(x * 65535); u[:, 0] += 65535 - u.sum(1); return v, np.concatenate([o, u], 1), far.max() / k


def heal(n, d, wrong=()):
    h, V, B, W, ix, M, S = thu.read(f'{d}/{n}.bin'); b = mem.Beast_(f'{d}/{n}.mem'); q = 'q_' if b.N[0] == 'q_root' else ''; hi = b.i(q + 'hips'); legs = legs_of(b); size = h['size']; k = float(np.clip(h['tall'] * size / 1.7, .35, 4)) / size
    loose = set(h['loose']); some = np.linspace(0, len(V) - 1, min(len(V), 2600)).astype(int); firm = some[(W[some] * np.isin(B[some], list(loose) or [-1])).sum(1) < .3]; low = V[:, 1] < .12 * k; soles = {}; flies = n.replace('ta_', '') in thu.FLY
    feet = [b.i(f) for f in h['feet'] if f in b.N and not re.match('duoi|tail', f)]
    if not feet: top = B[np.arange(len(V)), W.argmax(1)]; feet = [int(i) for i in np.unique(top[V[:, 1] < .05 * k]) if re.match(r'(q_)?(foot|toe|h?paw|hoof|claw|leg\d|ngon|mong)', b.N[i])]
    for f in feet:
        if True:
            v = np.nonzero(low & ((W * (B == f)).sum(1) > .49))[0]
            if len(v): soles[f] = v[np.argsort(V[v, 1])[:60]]
    def of_leg(f):      # the leg a sole belongs to
        while f >= 0:
            for j, ch in enumerate(legs):
                if f == ch[-1]: return j
            f = b.P[f]
        return -1
    def skin(G, X, v): return thu.skinned(np.concatenate([G, (X - np.einsum('kbij,bj->kbi', G, b.rest))[..., None]], 3), V[v], B[v], W[v])
    caps = [(c['bone'], np.array(c['a'], float), np.array(c['b'], float), float(c['r'])) for c in b.h['shields'] if c['bone'] in ('hips', 'spine', 'spine_002', 'spine_005', 'chest', 'neck', 'head', 'thighL', 'thighR')]; held = {}
    for Sd in 'LR':
        v = np.nonzero((W * (B == b.i('item' + Sd))).sum(1) > .9)[0] if 'item' + Sd in b.N else np.zeros(0, int); held[Sd] = V[v[::max(1, len(v) // 90)]] - b.rest[b.i('item' + Sd)] if len(v) else []
    info = {c['name']: c for c in h['clips']}; done = {}
    only = os.environ.get('CHI', '').split()      # CHI="run slam": these moves and no others
    for c, (R, T) in b.C.items():
        if only and c not in only: continue
        q_ = info[c]; loop = q_['loop']; K = len(R); dt = q_['secs'] / (K - 1); kind = c.split('_')[0]; did = []; mode = 'wrap' if loop else 'nearest'
        def soft(x, s): return np.r_[y := gauss(x[:-1], s, mode='wrap'), y[:1]] if loop else gauss(x, s, mode='nearest')
        def broad(x, s): return np.r_[y := wide(x[:-1], s, mode='wrap'), y[:1]] if loop else wide(x, s, mode='nearest')
        if kind == 'die':
            G, X = b.fk(R, T); v = np.linalg.norm(X[-1] - X[-8], axis=1) / k / 7 / dt; v[list(loose)] = 0
            if v.max() > .3:      # the last third of a second runs out slowly
                t = np.arange(K) * dt; L = .34; e = q_['secs']; a = e - L; x = np.clip((t - a) / L, 0, 1); at = np.where(t < a, t, a + L * (x + x * x - x ** 3)) / dt; at = np.clip(at, 0, K - 1); i0 = np.minimum(at.astype(int), K - 2); f = at - i0
                A, Z = R[i0], R[i0 + 1]; dr = Rot.from_matrix((T_(A) @ Z).reshape(-1, 3, 3)).as_rotvec().reshape(K, -1, 3) * f[:, None, None]; R[:] = A @ Rot.from_rotvec(dr.reshape(-1, 3)).as_matrix().reshape(A.shape); T[:] = T[i0] * (1 - f)[:, None, None] + T[i0 + 1] * f[:, None, None]; did.append('rests')
            G, X = b.fk(R, T); y = skin(G, X, firm)[..., 1] / k; sunk = np.maximum(-np.percentile(y, 4, axis=1) - .055, 0)
            if sunk.max() > .02: up = soft(broad(sunk, 9), 5) * k; T[:, hi] += np.einsum('kji,kj->ki', G[:, b.P[hi]], np.outer(up, [0, 1, 0])); did.append('lifted %.0f' % (up.max() * 100))
        else:
            # joints that snap
            for _ in range(3):
                G, X = b.fk(R, T); dl = np.linalg.norm(np.diff(X, axis=0), axis=2) / k; wl = thu.angle(G); hit = np.zeros((K, len(b.N)))
                for x, least in ((dl, .045), (wl, .20)):
                    a = np.roll(x, 1, 0); z = np.roll(x, -1, 0); a[0] = x[1]; z[-1] = x[-2]; f, i = np.nonzero((x > least) & (x > 2.7 * np.maximum(a, z)))
                    for f_, i_ in zip(f, i):
                        if i_ in loose or b.N[i_].endswith('_nua'): continue
                        hit[max(f_ - 4, 0):f_ + 6, i_] = 1; p = b.P[i_]
                        if x is dl and p >= 0: hit[max(f_ - 4, 0):f_ + 6, p] = 1; hit[max(f_ - 4, 0):f_ + 6, b.P[p]] = 1 if b.P[p] >= 0 else 0
                for i, nm in enumerate(b.N):      # and hands that whirl faster than an eye follows
                    if re.fullmatch('(hand|fore)[LR]', nm) and not loop:
                        f = np.nonzero(wl[:, i] > .60)[0]
                        for f_ in f: hit[max(f_ - 5, 0):f_ + 7, i] = 1; hit[max(f_ - 5, 0):f_ + 7, b.P[i]] = 1
                if not hit.any(): break
                for i in np.nonzero(hit.any(0))[0]: R[:, i] = ease(R[:, i], gauss(hit[:, i], 1.2), 1.4); T[:, i] += (gauss(T[:, i], 1.4, axis=0, mode='nearest') - T[:, i]) * gauss(hit[:, i], 1.2)[:, None]
                if loop: R[-1], T[-1] = R[0], T[0]
                did.append('eased')
            if loop and kind in ('walk', 'run'):      # limbs that whirl, or change their pace where the round closes: eased round the circle
                for _ in range(4):
                    G, X = b.fk(R, T); v = np.diff(X, axis=0) / k; turn_ = np.linalg.norm(v[0] - v[-1], axis=1); usual = np.linalg.norm(np.diff(v, axis=0), axis=2).max(0); wl = thu.angle(G); hot = np.zeros((K - 1, len(b.N)))
                    for ch in legs:
                        for i in ch:
                            if turn_[i] > .024 and turn_[i] > 1.6 * usual[i]:
                                for i_ in ch[:-1]: hot[[0, 1, 2, 3, -1, -2, -3], i_] = 1
                    for i, nm in enumerate(b.N):
                        if re.fullmatch('(arm|fore|hand)[LR]', nm):
                            for f_ in np.nonzero(wl[:, i] > np.radians(19))[0]: hot[np.arange(f_ - 3, f_ + 5) % (K - 1), i] = 1
                    if not hot.any(): break
                    for i in np.nonzero(hot.any(0))[0]: r3 = ease(np.concatenate([R[:-1, i]] * 3), np.tile(gauss(hot[:, i], 1., mode='wrap'), 3), 1.3); R[:-1, i] = r3[K - 1:2 * K - 2]; R[-1, i] = R[0, i]
                    did.append('eased')
            if c in {q[0] for q in wrong} and arms(b, R, T, k, caps, held, loop, any(q[0] == c and 'khuỷu' in q[1] for q in wrong), any(q[0] == c and 'khuỷu' not in q[1] for q in wrong)): did.append('arms')
            G0, X0 = b.fk(R, T); goal = {j: X0[:, ch[-1]].copy() for j, ch in enumerate(legs)}; turn = {j: G0[:, ch[-1]].copy() for j, ch in enumerate(legs)}; moved = False
            if loop and kind in ('walk', 'run'):      # a foot that changes its pace all at once where the round closes
                for j in goal:
                    x = goal[j][:-1]; v = np.diff(goal[j], axis=0); usual = np.linalg.norm(np.diff(v, axis=0), axis=1).max()
                    if np.linalg.norm(v[0] - v[-1]) > max(.022 * k, 1.7 * usual): near = np.zeros(K - 1); near[[0, 1, 2, 3, -1, -2, -3]] = 1; near = gauss(near, 1.2, mode='wrap')[:, None]; x += (gauss(x, 1.8, axis=0, mode='wrap') - x) * near; goal[j][-1] = goal[j][0]; moved = True
            if soles and not flies and legs:
                sk = {f: skin(G0, X0, v) for f, v in soles.items()}; lead = {}; more_ = {}
                for f, v in soles.items():
                    j = of_leg(f); y = sk[f][..., 1].min(1) / k; down = y < V[v, 1].min() / k + .014; C = sk[f][:, :12].mean(1); vel = np.gradient(C, dt, axis=0)
                    if j < 0: continue
                    if kind in ('walk', 'run'):
                        dn = down[:-1]; e = np.diff(C[:, 2]) / dt + q_['speed'] / size
                        step_ = np.abs(np.diff(C[:, 2]) / dt + q_['speed'] / size); wrong_ = dn & (np.maximum(step_, np.roll(step_, 1)) > .8 * k)      # just landing or just leaving, yet not going with the ground: a little higher then
                        if dn.sum() > 3 and wrong_.any() and wrong_.sum() < .6 * dn.sum(): o = wrong_ * .026 * k; o = np.maximum(o, gauss(o, .8, mode='wrap')); more_[j] = np.maximum(more_.get(j, 0), np.r_[o, o[:1]]); moved = True
                        if j in lead: continue
                        if dn.sum() < 3 or dn.all() or np.abs(e[dn]).mean() < .25 * k: continue
                        r = int(np.nonzero(~dn)[0][0]); dn = np.roll(dn, -r); e = np.roll(e, -r); off = np.full(K - 1, np.nan); s = 0
                        while s < K - 1:
                            if not dn[s]: s += 1; continue
                            z = s
                            while z < K - 1 and dn[z]: z += 1
                            o = -np.r_[0, np.cumsum(e[s:z - 1])] * dt; off[s:z] = o - (o[0] + o[-1]) / 2; s = z
                        g = np.nonzero(~np.isnan(off))[0]; xs = np.arange(K - 1); o = np.interp(xs, np.r_[g - (K - 1), g, g + K - 1], np.tile(off[g], 3)); o = np.roll(np.clip(o, -.30 * k, .30 * k), r); goal[j][:, 2] += soft(np.r_[o, o[:1]], .7) * SOFT.get((n, c), 1.); lead[j] = 1; moved = True
                    elif kind not in thu.CALM + ('rise', 'dash', 'swim', 'stun'):
                        sp = np.hypot(vel[:, 0], vel[:, 2]); far = (sp * down).sum() * dt / k
                        if far > .15 and j not in lead: up = np.clip((sp / k - .15) / .35, 0, 1) * down; goal[j][:, 1] += np.minimum(soft(broad(up, 5), 1.6) * 1.15, 1) * .05 * k; lead[j] = 1; moved = True
                for j, o in more_.items(): goal[j][:, 1] += o
                for f in soles:
                    j = of_leg(f); y = sk[f][..., 1].min(1) / k; s = np.maximum(-y - .02, 0)
                    if j >= 0 and s.max() > .02: goal[j][:, 1] += soft(broad(s, 5), 1.5) * k; moved = True
                if moved: did.append('feet')
            lift = np.zeros(K); free = (n, c) in thu.MEANT; most = 0
            for round_ in range(4):      # the body out of the ground, the feet where they were
                if round_ or moved:
                    G, X = b.fk(R, T)
                    for j, ch in enumerate(legs): mem.reach(b, R, T, G, X, ch, goal[j], turn[j], loop)
                if free: break
                G, X = b.fk(R, T); s = np.maximum(-skin(G, X, firm)[..., 1].min(1) / k - .055, 0)
                if s.max() < .012: break
                up = soft(broad(s, 9), 3.5) * 1.1 * k; most = max(most, up.max()); T[:, hi] += np.einsum('kji,kj->ki', G[:, b.P[hi]], np.outer(up, [0, 1, 0]))
                if loop: T[-1] = T[0]
            if most: did.append('lifted %.0f' % (most * 100))
            if loop: R[-1], T[-1] = R[0], T[0]
        if did:
            done[c] = did
            for i, nm in enumerate(b.N):
                if nm.endswith('_nua'): j = b.i(nm[:-4]); R[:, i] = mem.halved(R[:, j]); T[:, i] = T[:, j]
    skin_ = share(b, V, B, W, ix, k, loose)
    if skin_: done['da'] = ['%d điểm, giãn nhất %.0f cm' % (len(skin_[0]), skin_[2] * 100)]
    if done: mem.write(b, f'{d}/{n}.moi', [], skin_[:2] if skin_ else None)
    print(n, '; '.join(c + ' ' + ', '.join(dict.fromkeys(q)) for c, q in done.items()) or 'clean', flush=True); return bool(done)


if __name__ == '__main__':
    from multiprocessing import Pool
    names = sys.argv[1:]; d = os.environ.get('TAM') or tempfile.mkdtemp(); run = lambda *a: subprocess.run([mem.GODOT, '--headless', '--path', ROOT, '-s', *a], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as X: list(X.map(lambda a: run(*a), [('nan/mem_ra.gd', '--', 'ra', d, *names)] + [('nan/do_chuyen_dong.gd', '--', d, *names[i::3]) for i in range(3) if names[i::3]]))
    with ThreadPoolExecutor(3) as X: seen = [r for q in X.map(lambda l: thu.arms(l) if l else [], [names[i::3] for i in range(3)]) for r in q if any(w in r[3] for w in ('khuỷu xòe', 'lún', 'xuyên'))]      # only arms that were found at fault
    with Pool(4) as p: ok = p.starmap(heal, [(n, d, [(r[1], r[3]) for r in seen if r[0] == n]) for n in names])
    good = [n for n, k in zip(names, ok) if k]; print(run('nan/mem_ra.gd', '--', 'vao', d, *good)[-900:] if good else '')
