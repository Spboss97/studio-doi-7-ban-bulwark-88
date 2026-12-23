"""Bones: the skeleton, how the skin hangs on it, poses with limbs that reach for a place, and moves baked frame by frame.
Every bone rests unturned (only moved), so a turn in a pose is always about the world's own axes: x right-to-left, y up, z ahead."""
import json, os, pickle, re, numpy as np
from scipy import sparse
from scipy.spatial.transform import Rotation
from clay import A, unit, rot, smooth, join, Part, wind
from nguoi159 import other, FAR

I3 = np.eye(3)


def eul(x=0, y=0, z=0): return rot((0, 1, 0), y) @ rot((1, 0, 0), x) @ rot((0, 0, 1), z)


def aim(rest_dir, rest_hint, d, h):
    """The turn that takes a limb lying along rest_dir (bending towards rest_hint) to d (bending towards h)."""
    def B(a, b): a = unit(a); c = unit(np.cross(a, b)); return np.stack([a, np.cross(c, a), c], 1)
    return B(d, h) @ B(rest_dir, rest_hint).T


def between(a, b, most=9.):
    a, b = unit(a), unit(b); c = np.cross(a, b); s = np.linalg.norm(c); ang = min(np.arctan2(s, a @ b), most); return I3 if s < 1e-7 else rot(c, ang)


class Skel:
    def __init__(s): s.names = []; s.parent = []; s.pos = []; s.cap = {}; s.springs = []; s.shields = []; s.meta = {}; s.was = {}; s.now = {}; s.full = None; s.old = {}      # old: where fingers were thought to be when only two bones and a thumb carried them; the wrist is still shared out that way


    def add(s, name, parent, pos, tail=None, r=.03, r2=None):
        s.names.append(name); s.parent.append(s.names.index(parent) if parent else -1); s.pos.append(A(*pos)); s.cap[name] = (A(*pos), A(*(tail if tail is not None else pos)), r, r if r2 is None else r2); return name

    def chain(s, name, parent, pts, r=.02, **spring):
        """A row of bones that swings by itself (spring) behind its parent."""
        got = []
        for i in range(len(pts) - 1): got.append(s.add('%s%d' % (name, i + 1), parent if i == 0 else got[-1], pts[i], pts[i + 1], r))
        if spring: s.springs.append(dict(root=got[0], end=got[-1], tip=(A(*pts[-1]) - A(*pts[-2])).tolist(), r=r, **spring))
        return got

    def shield(s, bone, a, b, r): s.shields.append(dict(bone=bone, a=(A(*a) - s.at(bone)).tolist(), b=(A(*b) - s.at(bone)).tolist(), r=r))
    def i(s, n): return s.names.index(n)
    def at(s, n): return s.pos[s.i(n)]
    def has(s, n): return n in s.names
    def off(s, n): i = s.i(n); return s.pos[i] - (s.pos[s.parent[i]] if s.parent[i] >= 0 else 0)

    def weigh(s, p, bones, eps=.014, power=4., soft=6, true=False):
        """Soft weights of a part on some bones: near bones pull hard, then the borders are smoothed along the skin."""
        W = np.zeros((len(p.v), len(s.names)))
        if isinstance(bones, str): W[:, s.i(bones)] = 1; return W
        for b in bones:
            a, c, r1, r2 = s.cap[b] if true else s.old.get(b, s.cap[b]); d = c - a; L = max(d @ d, 1e-9); t = np.clip(((p.v - a) @ d) / L, 0, 1); q = np.linalg.norm(p.v - a - d * t[:, None], axis=1) - (r1 + (r2 - r1) * t); W[:, s.i(b)] = 1 / (np.maximum(q, 0) + eps) ** power
        W /= W.sum(1, keepdims=True)
        if soft and len(bones) > 1:   # points that share a place share their weights
            key = np.unique(np.round(p.v / 2e-4).astype(int), axis=0, return_inverse=True)[1].ravel(); n = key.max() + 1; f = key[p.f]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); M = sparse.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); M.data[:] = 1; cnt = np.maximum(np.asarray(M.sum(1)).ravel(), 1); Q = np.zeros((n, W.shape[1])); np.add.at(Q, key, W); Q /= np.bincount(key, minlength=n)[:, None]
            for _ in range(soft): Q = .5 * Q + .5 * (M @ Q) / cnt[:, None]
            W = Q[key]
        return W


def along(sk, p, bones, t, base=None):
    """Weights that run down a chain: t 0 at its root, 1 at its end; base: a bone that holds the very top."""
    W = np.zeros((len(p.v), len(sk.names))); b = ([base] if base else []) + list(bones); x = np.clip(np.asarray(t, float), 0, 1) * (len(b) - 1 if base else len(b)) - (0 if base else .5); x = np.clip(x, 0, len(b) - 1); i = np.minimum(x.astype(int), max(len(b) - 2, 0)); f = x - i; q = np.arange(len(x)); ids = np.array([sk.i(n) for n in b]); W[q, ids[i]] += 1 - f; W[q, ids[np.minimum(i + 1, len(b) - 1)]] += f; return W


class Model:
    def __init__(s, sk): s.sk = sk; s.parts = []

    def add(s, p, bind=None, col=None, stuff=None, slot=None, glow=None, eps=.014, soft=6, w=None, mirror=False):
        """bind: one bone (stiff), several (soft). mirror: also its twin on the other side."""
        if col is not None: p.col = p.col * np.asarray(col)
        if stuff is not None: p.stuff[:] = stuff
        if slot is not None: p.slot[:] = slot
        if glow is not None: p.glow[:] = glow
        p.w = w if w is not None else s.sk.weigh(p, bind if bind is not None else p.bind, eps, soft=soft); s.parts.append(p)
        if mirror:
            q = p.copy().flip(); sw = lambda n: other(n) if s.sk.has(other(n)) else n; q.w = p.w[:, [s.sk.i(sw(n)) for n in s.sk.names]]; s.parts.append(wind(q))
        return p

    def whole(s):
        if s.sk.full: [s.sk.full.spread(q) for q in s.parts]      # what hung on the old bones is shared with the new ones
        p = join(s.parts); p.w = np.concatenate([q.w for q in s.parts]); return p


def shade(p, rays=40, far=.22, others=None, seed=1):
    """How much open sky each point sees (1 all, 0 none)."""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    v, f = p.v, p.f
    if others is not None: f = np.concatenate([f, others.f + len(v)]); v = np.concatenate([v, others.v])
    g = np.random.default_rng(seed); it = RayMeshIntersector(trimesh.Trimesh(v, f, process=False)); N = len(p.v); hit = np.zeros(N); w = 0
    for _ in range(rays):
        d = unit(p.n + unit(g.normal(size=(N, 3))) * .98); o = p.v + p.n * .0025 + d * .0015; loc = it.intersects_location(o, d, multiple_hits=False); q = np.zeros(N)
        if len(loc[0]): q[loc[1]] = 1 - smooth(far * .35, far, np.linalg.norm(loc[0] - o[loc[1]], axis=1))
        hit += q
    return 1 - hit / rays


class Pose:
    def __init__(s, sk): s.sk = sk; s.R = {}; s.t = {}; s.hold = {}      # hold: which fist holds a shaft, and how far aslant

    def turn(s, b, x=0, y=0, z=0): s.R[b] = s.R.get(b, I3) @ eul(x, y, z); return s
    def move(s, b, *d): s.t[b] = s.t.get(b, np.zeros(3)) + A(*d); return s

    def glob(s, b):
        i = s.sk.i(b); L = s.R.get(b, I3); o = s.sk.off(b) + s.t.get(b, 0); p = s.sk.parent[i]
        if p < 0: return L, o
        R, q = s.glob(s.sk.names[p]); return R @ L, q + R @ o

    def up(s, b): i = s.sk.parent[s.sk.i(b)]; return s.glob(s.sk.names[i]) if i >= 0 else (I3, np.zeros(3))
    def face(s, b, G): s.R[b] = s.up(b)[0].T @ G; return s   # sets the turn of a bone as seen from the world

    def keep(s, a, d, hint, Rp, fast=.40):
        """Where the elbow or knee points: to hint, but it swings there from where it was a frame ago and never flips over."""
        h = hint - d * (hint @ d); far = np.linalg.norm(h) / max(np.linalg.norm(hint), 1e-9); old = s.sk.was.get(a); h = unit(h) if far > 1e-6 else unit(np.cross(d, (1, 0, 0)))
        if old is not None:
            o = Rp @ old; o = o - d * (o @ d)
            if np.linalg.norm(o) > 1e-3: o = unit(o); w = np.arctan2(np.cross(o, h) @ d, o @ h); w = np.clip(w, -fast, fast) * smooth(.03, .30, far); h = o * np.cos(w) + np.cross(d, o) * np.sin(w)
        s.sk.now[a] = Rp.T @ h; return h

    def swing(s, a, d, Rp, fast=.60):
        """Where a limb points: a place reached for may pass close by the shoulder, the arm still takes its time to come round."""
        old = s.sk.was.get('>' + a)
        if old is not None:
            o = Rp @ old; w = np.arccos(np.clip(o @ d, -1, 1))
            if w > fast: x = d - o * (o @ d); x = x if np.linalg.norm(x) > 1e-3 else np.cross(o, (1, 0, .1)); d = o * np.cos(fast) + unit(x) * np.sin(fast)
        s.sk.now['>' + a] = Rp.T @ d; return d

    def limb(s, a, b, e, goal, hint, rest_hint=(0, 0, 1), end=None, slack=.999):
        """Bends a and b so that joint e comes to goal, the knee or elbow pointing to hint."""
        u, v = s.sk.off(b), s.sk.off(e); la, lb = np.linalg.norm(u), np.linalg.norm(v); Rp, _ = s.up(a); _, p = s.glob(a); d = A(*goal) - p; L = np.clip(np.linalg.norm(d), abs(la - lb) + 1e-3, (la + lb) * slack); o = s.sk.was.get('=' + a, L); L = np.clip(L, o - .22 * (la + lb), o + .22 * (la + lb)); s.sk.now['=' + a] = L; d = s.swing(a, unit(d), Rp); h = s.keep(a, d, A(*hint), Rp); c = (la * la + L * L - lb * lb) / (2 * la * L); m = d * c * la + h * np.sqrt(max(1 - c * c, 0)) * la; rh = A(*rest_hint)
        ax = np.cross(d, h); G = aim(u, rh, m, np.cross(ax, m)); s.R[a] = Rp.T @ G; w = d * L - m; G2 = aim(v, rh, w, np.cross(ax, w)); s.R[b] = G.T @ G2
        if end is not None: s.R[e] = G2.T @ end
        return s


def calm(q, loop, fast=.62):
    """Spreads a turn that is too quick over the frames around it. None when nothing is."""
    q = q.copy(); done = False
    for _ in range(400):
        for k in range(1, len(q)):
            if q[k] @ q[k - 1] < 0: q[k] *= -1
        if loop and q[-1] @ q[0] < 0: pass      # half a turn more in a round: the ends still are the same place
        w = 2 * np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(1)), 0, 1)); bad = w > fast
        if not bad.any(): break
        done = True; m = np.zeros(len(q), bool); m[1:] |= bad; m[:-1] |= bad; m |= np.r_[m[1:], False] | np.r_[False, m[:-1]]; a, b = np.r_[q[-2:-1], q[:-1]] if loop else np.r_[q[:1], q[:-1]], np.r_[q[1:], q[1:2]] if loop else np.r_[q[1:], q[-1:]]
        a = a * np.sign((a * q).sum(1) + 1e-12)[:, None]; b = b * np.sign((b * q).sum(1) + 1e-12)[:, None]; r = a + 2 * q + b; r /= np.linalg.norm(r, axis=1, keepdims=True)
        if loop: m[0] = m[-1] = m[0] | m[-1]
        else: m[0] = m[-1] = False
        q[m] = r[m]
        if loop: q[-1] = q[0]
    return q if done else None


class Later(dict):
    """Moves that are being baked elsewhere; whoever asks for one waits for it."""
    def get_(s, k):
        v = dict.__getitem__(s, k)
        if callable(v): v = v(); dict.__setitem__(s, k, v)
        return v
    __getitem__ = get_
    def get(s, k, d=None): return s.get_(k) if k in s else d
    def items(s): return [(k, s.get_(k)) for k in s]
    def values(s): return [s.get_(k) for k in s]


WRIST = np.radians(59.)


class Clips:
    def __init__(s, sk): s.sk = sk; s.all = Later(); s.run = []

    def bake(s, name, fn, secs, loop=True, fps=30, marks=None):
        """NHANH=4: every move is baked by a copy of this program, four at a time. The numbers are the same."""
        if s.sk.full and re.match(r'(walk|run|sneak|hit|thrust|stab|slam)', name): fps = max(fps, 60)      # a heel leaves the ground faster than 30 pictures a second can tell
        most = int(os.environ.get('NHANH', 0))
        if most < 2: return s.bake_(name, fn, secs, loop, fps, marks)
        while len(s.run) >= most: s.run.pop(0)()
        r, w = os.pipe(); pid = os.fork()
        if pid == 0:
            os.close(r)
            try: s.bake_(name, fn, secs, loop, fps, marks); out = pickle.dumps(dict.__getitem__(s.all, name), 4)
            except BaseException: import traceback; traceback.print_exc(); out = b''
            with os.fdopen(w, 'wb') as f: f.write(out)
            os._exit(0)
        os.close(w); got = []

        def wait():
            if not got:
                with os.fdopen(r, 'rb') as f: got.append(f.read())
                os.waitpid(pid, 0)
            if not got[0]: raise RuntimeError('move ' + name + ' failed')
            return pickle.loads(got[0]) if isinstance(got[0], bytes) else got[0]
        s.run.append(wait); s.all[name] = wait

    def bake_(s, name, fn, secs, loop=True, fps=30, marks=None):
        n = max(int(round(secs * fps)), 2); K = n + 1; Q = np.tile(I3, (K, len(s.sk.names), 1, 1)); T = np.zeros((K, len(s.sk.names), 3)); used = set(); moved = set()
        sk = s.sk; sk.was, sk.now = {}, {}; ask = fn; fn = (lambda t: sk.full.drive(ask(t))) if sk.full else ask
        for k in range(n if loop else 0): sk.now = {}; fn(k / n); sk.was = sk.now      # a turn that repeats begins as it ends
        for k in range(K):
            sk.now = {}; p = fn(k / n if not loop or k < n else 0.); sk.was = sk.now
            for b, R in p.R.items(): Q[k, s.sk.i(b)] = R; used.add(b)
            for b, t in p.t.items(): T[k, s.sk.i(b)] = t; moved.add(b)
        sk.was, sk.now = {}, {}
        if loop: Q[n] = Q[0]
        if sk.full:      # a new bone that never leaves its place needs no track
            for b in [b for b in used if b in sk.full.idle and np.abs(Q[:, sk.i(b)] - I3).max() < 1e-4]: used.discard(b)
            for b in [b for b in moved if b in sk.full.idle and np.abs(T[:, sk.i(b)]).max() < 5e-5]: moved.discard(b)
        if name == 'die':      # limbs that stop reaching and go limp do it over some frames
            for b in used:
                x = calm(Rotation.from_matrix(Q[:, sk.i(b)]).as_quat(), loop, .5)
                if x is not None: Q[:, sk.i(b)] = Rotation.from_quat(x).as_matrix()
        G = np.zeros_like(Q)
        for i, pa in enumerate(sk.parent): G[:, i] = Q[:, i] if pa < 0 else G[:, pa] @ Q[:, i]
        for i, b in enumerate(sk.names):      # fists, feet and what they hold turn no faster than a wrist can
            if re.match(r'(q_)?(hand|item|shield|arrow|foot|paw|hpaw|slate)x?[LR]?$', b) and (b in used or sk.names[sk.parent[i]] in used):
                x = calm(Rotation.from_matrix(G[:, i]).as_quat(), loop)
                if x is not None: G[:, i] = Rotation.from_quat(x).as_matrix(); used.add(b)
                Q[:, i] = np.swapaxes(G[:, sk.parent[i]], 1, 2) @ G[:, i]
                if sk.full and b[:4] == 'hand' and len(b) == 5:      # no wrist bends further than a wrist can
                    d = unit(sk.off(b)); x = Q[:, i] @ d; a = np.arccos(np.clip(x @ d, -1, 1)); over = a > WRIST
                    if over.any(): Q[over, i] = Rotation.from_rotvec(unit(np.cross(x[over], d)) * (a[over] - WRIST)[:, None]).as_matrix() @ Q[over, i]; G[:, i] = G[:, sk.parent[i]] @ Q[:, i]
            elif sk.parent[i] >= 0: G[:, i] = G[:, sk.parent[i]] @ Q[:, i]
        q = Rotation.from_matrix(Q.reshape(-1, 3, 3)).as_quat().reshape(K, -1, 4)
        for k in range(1, K): flip = (q[k] * q[k - 1]).sum(-1) < 0; q[k][flip] *= -1
        s.all[name] = dict(secs=n / fps, loop=loop, fps=fps, q=q, t=T, used=[b for b in s.sk.names if b in used], moved=[b for b in s.sk.names if b in moved], marks=marks or {})


def thin(keys, tol):
    """Which keys to keep so that straight lines between them stay within tol."""
    n = len(keys); keep = [0]; i = 0
    while i < n - 1:
        j = i + 1
        while j + 1 < n and j - i < 12:
            t = np.linspace(0, 1, j + 2 - i)[:, None]
            if np.abs(keys[i] * (1 - t) + keys[j + 1] * t - keys[i:j + 2]).max() > tol: break
            j += 1
        keep.append(j); i = j
    return np.array(keep)


def save(path, sk, whole=None, clips=None, ao=None, extra=None):
    """Writes one body for Godot: a small text head and the numbers after it."""
    buf = []; at = [0]; head = dict(extra or {})

    q_ = lambda a, n: np.round(np.asarray(a, float) * n) / n   # short numbers pack small

    def put(a, kind): b = np.ascontiguousarray(a, dtype=kind).tobytes(); buf.append(b); r = [at[0], len(b)]; at[0] += len(b); return r
    head['bones'] = [[n, p, (sk.pos[i] - (sk.pos[p] if p >= 0 else 0)).round(6).tolist()] for i, (n, p) in enumerate(zip(sk.names, sk.parent))]; head['springs'] = sk.springs; head['shields'] = sk.shields; head['meta'] = {**sk.meta, **(dict(far=[[sk.i(a), sk.i(b)] for a, b in FAR.items() if sk.has(a)]) if sk.full else {})}
    if sk.full: head['ends'] = sk.full.ends()
    if whole is not None:
        p = whole; W = p.w
        if W is not None: o = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, o, 1); w = w / np.maximum(w.sum(1, keepdims=True), 1e-9); w = sk.full.short(o, w) if sk.full else np.round(w * 128); w /= w.sum(1, keepdims=True)
        c = np.column_stack([np.clip(p.col * .5, 0, 1), ao if ao is not None else np.ones(len(p.v))])
        head['mesh'] = dict(n=len(p.v), v=put(q_(p.v, 8192), 'f4'), nn=put(q_(p.n, 1024), 'f4'), c=put(c, 'f4'), uv=put(q_(np.where((p.stuff == 6)[:, None], p.uv, p.uv % 64), 8192), 'f4'), uv2=put(q_(np.column_stack([p.stuff + p.slot * 32 + p.group * 512, p.glow]), 256), 'f4'), rest=put(np.column_stack([p.v, p.edge]), 'f2'), ix=put(p.f, 'i4'), **(dict(b=put(o, 'i4'), w=put(w, 'f4')) if W is not None else {}))
    head['clips'] = {}
    for n, c in (clips.all if clips else {}).items():
        tr = []
        for b in c['used']:
            q = c['q'][:, sk.i(b)]; k = thin(q, .0012); tr.append([sk.i(b), 0, put(k / c['fps'], 'f4'), put(q_(q[k], 16384), 'f4')])
        for b in c['moved']:
            q = c['t'][:, sk.i(b)] + sk.off(b); k = thin(q, .0005); tr.append([sk.i(b), 1, put(k / c['fps'], 'f4'), put(q[k], 'f4')])
        head['clips'][n] = dict(secs=c['secs'], loop=c['loop'], tracks=tr, marks=c['marks'])
    h = json.dumps(head).encode(); open(path, 'wb').write(len(h).to_bytes(4, 'little') + h + b''.join(buf))
