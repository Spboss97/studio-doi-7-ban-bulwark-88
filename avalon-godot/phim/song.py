"""What makes a body live. The moves of the game are poses one after another; here a whole shot of them is taken down first (no picture), then the body is given
weight: spine, neck, head, arms follow late and swing past; the hips give way when it lands and the feet stay where they stood; it breathes, it trembles;
cloaks, chains, hair, tails, feathers hang from it and swing by themselves. ra_mat.py asks for it for every shot; song=0 on the command line leaves it out."""
import math, re
import numpy as np
from kho import qrot, qfrom
FPS = 24; SUB = 6; DOWN = np.array([0, -1., 0])
class Seen(Exception): pass

# how often a second a part swings by itself, how fast that dies away (1 = at once), how far it may leave its pose (degrees), how much it hangs
KIND = {'skirt': (2.1, .38, 16, .0), 'hair': (1.7, .28, 40, .25), 'stiff': (3.0, .26, 16, .15), 'hang': (1.35, .13, 55, .9), 'cape': (1.15, .30, 34, .12), 'scarf': (1.25, .22, 45, .2)}
MORE = [(r'long(d)?\d', (2.5, .26, 13, 0)), (r'ngon(d)?\d', (2.1, .24, 18, 0)), (r'gio\d', (2.4, .27, 12, 0)), (r'luoi\d$', (2.6, .30, 18, 0)), (r'(mang|quat)', (2.2, .24, 17, 0)), (r'(canhb|nho)\d', (3.2, .20, 7, 0)), (r'buom', (1.2, .3, 28, 0)), (r'mong\d', (2.4, .3, 16, 0)), (r'(day|bia|lien|den|xich|khoa|treocong)\w*_\d', (1.4, .15, 45, .6))]
# the body itself: how quick each part follows its pose; slow = heavy
BODY = [(r'spine$', 5.), (r'spine', 4.6), (r'chest', 4.2), (r'neck', 3.6), (r'head', 3.1), (r'jaw$', 5.5), (r'(clavi|scap)', 4.2), (r'arm[LR]$', 3.8), (r'fore[LR]$', 3.4), (r'hand[LR]$', 3.), (r'(f_|fing|thumb|tro\d|giua\d|nhan\d|ut\d|cai\d)', 2.8), (r'co\d$', 3.4), (r'canh[AB]?[LR]$|canhd[LR]$', 2.7), (r'canh\d[LR]$', 2.9), (r'bong\d', 2.4)]
TAIL = r'duoi\d+$'
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def quat(m):      # turns as four numbers, any shape (..., 3, 3)
    t = m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]; x = np.stack([1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2], 1 + t], -1); k = x.argmax(-1)
    a, b, c = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]; d, e, f = m[..., 1, 0] + m[..., 0, 1], m[..., 0, 2] + m[..., 2, 0], m[..., 2, 1] + m[..., 1, 2]
    q = np.stack([np.stack([x[..., 0], d, e, a], -1), np.stack([d, x[..., 1], f, b], -1), np.stack([e, f, x[..., 2], c], -1), np.stack([a, b, c, x[..., 3]], -1)], -2); return nz(np.take_along_axis(q, k[..., None, None], -2)[..., 0, :])
def arc(a, b):      # the shortest turn from a to b, both of length one
    c = np.cross(a, b); w = 1 + (a * b).sum(-1, keepdims=True); return qrot(nz(np.concatenate([c, np.maximum(w, 1e-6)], -1)))
def follow(x, w, z):      # x (frames, parts, n) followed by something with a weight; w, z (parts, 1)
    o = np.empty_like(x); p = x[0].copy(); v = (x[min(1, len(x) - 1)] - x[0]) * FPS; o[0] = p; h = 1. / FPS / SUB
    p = p - v * 2 * z / w      # as if it had been moving before
    for f in range(1, len(x)):
        for j in range(1, SUB + 1): g = x[f - 1] + (x[f] - x[f - 1]) * j / SUB; v = (v + w * w * (g - p) * h) / (1 + 2 * z * w * h); p = p + v * h
        o[f] = p
    return o
def find(table, b): return next((v for r, v in table if re.match(r, b)), None)

class Life:
    def __init__(s, a, R, T, k, breath=1., nerve=1., gust=1.):
        s.a = a; F, n = R.shape[:2]; par = a.par; ix = a.ix; names = a.h['bones']; k = np.asarray(k, float); t = np.arange(F) / FPS; has = lambda b: b in ix
        rest = a.rest; tall = float(rest[:, 1].max() - rest[:, 1].min()) * float(k[0])
        L = np.empty((F, n, 3, 3)); l = np.empty((F, n, 3))
        for i, p in enumerate(par):
            if p < 0: L[:, i] = R[:, i]; l[:, i] = T[:, i]
            else: Q = R[:, p].transpose(0, 2, 1); L[:, i] = Q @ R[:, i]; l[:, i] = np.einsum('fij,fj->fi', Q, T[:, i] - T[:, p])
        # the body follows its poses late, and swings past them
        j = [i for i, b in enumerate(names) if find(BODY, b)]; w = 2 * math.pi * np.array([find(BODY, names[i]) for i in j])[:, None]; q = quat(L[:, j])
        for f in range(1, F): q[f] = np.where((q[f] * q[f - 1]).sum(-1, keepdims=True) < 0, -q[f], q[f])
        q = nz(follow(q, w, np.full_like(w, .46)))
        # breath and nerves: small turns of their own, never the same twice
        m = {names[i]: r for r, i in enumerate(j)}
        def add(b, ax, an):
            if b in m: h = an[:, None] / 2; e = np.concatenate([np.sin(h) * np.asarray(ax, float), np.cos(h)], -1); q[:, m[b]] = mul(q[:, m[b]], e)
        ph = sum(map(ord, a.name)) % 7; br = np.sin(2 * math.pi * .36 * t + ph) + .25 * np.sin(4 * math.pi * .36 * t + ph); d = math.radians(1) * breath
        for b, x in (('spine', -.5), ('chest', -1.5), ('neck', .9), ('head', .8)): add(b, (1, 0, 0), d * x * br)
        for b, x in (('claviL', 2.2), ('claviR', -2.2), ('armL', -.9), ('armR', .9)): add(b, (0, 0, 1), d * x * br)
        for u, (b, x) in enumerate((('neck', .7), ('head', 1.1), ('foreL', .7), ('foreR', .7), ('handL', 1.2), ('handR', 1.2), ('chest', .4))):
            for c in range(3): add(b, np.eye(3)[c], math.radians(x) * nerve * (.6 * np.sin(t * (2.3 + .37 * u + c) + u * 1.7 + c * 2.1 + ph) + .4 * np.sin(t * (6.1 + .9 * u + c) + u + c * 4.) + .22 * np.sin(t * (15.3 + u) + c * 1.3 + u * 2)))
        L[:, j] = qrot(q)
        # the hips: heavy, and they give way when what carries them stops short
        hip = ix['hips']; pr = par[hip]; gone = T[:, pr] if pr >= 0 else T[:, hip]; v = np.gradient(gone, 1 / FPS, axis=0) if F > 2 else gone * 0; acc = np.gradient(v, 1 / FPS, axis=0) if F > 2 else gone * 0; dip = np.zeros((F, 3)); x = np.zeros(3); u = np.zeros(3); w0 = 2 * math.pi * 1.9
        for f in range(1, F):
            for _ in range(SUB): u += (-np.clip(acc[f], -90, 90) * (.25, 1., .25) - w0 * w0 * x - 2 * .42 * w0 * u) / FPS / SUB; x = x + u / FPS / SUB
            dip[f] = x
        lim = .085 * tall; dip = lim * np.tanh(dip / lim); dip[:, 1] += .0035 * tall * br * breath; dip[:, 0] += .005 * tall * np.sin(t * .9 + ph) * nerve
        l[:, hip] = follow(l[:, hip:hip + 1], np.array([[2 * math.pi * 3.4]]), np.array([[.55]]))[:, 0]; up = R[:, pr] if pr >= 0 else np.tile(np.eye(3), (F, 1, 1)); l[:, hip] += np.einsum('fji,fj->fi', up, dip)
        N, X = s.stand(L, l)
        # the feet stay where they stood
        for sd in 'LR':
            for a_, b_, c_ in ((('thigh', 'shin', 'hock') if has('hockL') else ('thigh', 'shin', 'foot')),) + ((('arm', 'fore', 'paw'),) if has('pawL') else ()):
                if not all(has(q_ + sd) for q_ in (a_, b_, c_)): continue
                A, B, D = ix[a_ + sd], ix[b_ + sd], ix[c_ + sd]; goal = T[:, D]; A0 = X[:, A]; l1 = np.linalg.norm(X[:, B] - A0, axis=1, keepdims=True); l2 = np.linalg.norm(X[:, D] - X[:, B], axis=1, keepdims=True); g = goal - A0; ln = np.linalg.norm(g, axis=1, keepdims=True); ln_ = np.clip(ln, np.abs(l1 - l2) + .01, (l1 + l2) * .998); g = g / np.maximum(ln, 1e-6)
                e = T[:, B] - (T[:, A] + T[:, D]) / 2; e = e - g * (e * g).sum(1, keepdims=True); e = nz(e); y = (l1 ** 2 - l2 ** 2 + ln_ ** 2) / (2 * ln_); h = np.sqrt(np.maximum(l1 ** 2 - y ** 2, 0)); B1 = A0 + g * y + e * h; D1 = A0 + g * ln_
                Ra = arc(nz(X[:, B] - A0), nz(B1 - A0)) @ N[:, A]; Bv = np.einsum('fij,fj->fi', N[:, B], l[:, D]); Rb = arc(nz(Bv), nz(D1 - B1)) @ N[:, B]; pa = par[A]
                L[:, A] = N[:, pa].transpose(0, 2, 1) @ Ra; L[:, B] = Ra.transpose(0, 2, 1) @ Rb; L[:, D] = Rb.transpose(0, 2, 1) @ R[:, D]
        # what hangs on it
        hang = {}
        for q_ in a.h.get('springs', []):
            r, e = ix.get(q_['root']), ix.get(q_['end'])
            if r is None or e is None: continue
            kd = q_['kind'] if q_['kind'] != 'hair' or q_['stiff'] < 6 else 'stiff'; i = e
            while True:
                hang[i] = KIND[kd]
                if i == r or par[i] < 0: break
                i = par[i]
        for i, b in enumerate(names):
            if i not in hang and par[i] >= 0:
                c = find(MORE, b)
                if c: hang[i] = c
                elif re.match(TAIL, b) and names[par[i]] != 'goc': c = int(re.findall(r'\d+', b)[0]); hang[i] = (2.0 - .07 * c, .30, 5 + 1.1 * c, 0)
        ax = np.zeros((n, 3)); ln = np.zeros(n); kid = {}
        for i, p in enumerate(par): kid.setdefault(p, []).append(i)
        for i in range(n):
            o = [a.off[c] for c in kid.get(i, ()) if np.linalg.norm(a.off[c]) > .01]; o = o[0] if o else a.off[i]; m_ = float(np.linalg.norm(o)); ax[i] = o / m_ if m_ > 1e-4 else DOWN; ln[i] = max(m_, .03)
        deep = np.zeros(n, int); link = np.zeros(n, int)
        for i, p in enumerate(par):
            if p >= 0: deep[i] = deep[p] + 1
            if i in hang: link[i] = link[p] + 1 if p in hang else 1
        for lv in range(deep.max() + 1):
            on = [i for i in range(n) if deep[i] == lv]
            for i in on:
                p = par[i]
                if p < 0: N[:, i] = L[:, i]; X[:, i] = l[:, i]
                else: N[:, i] = N[:, p] @ L[:, i]; X[:, i] = X[:, p] + np.einsum('fij,fj->fi', N[:, p], l[:, i])
            on = [i for i in on if i in hang]
            if not on: continue
            c = np.array([hang[i] for i in on]); li = link[on]; w = (2 * math.pi * c[:, 0] * .95 ** (li - 1))[:, None]; z = c[:, 1][:, None]; far = np.radians(c[:, 2]); hg = c[:, 3][:, None]; ln_ = (ln[on] * float(k[0]))[:, None]
            D = np.einsum('fmij,mj->fmi', N[:, on], ax[on]); o = X[:, on]; sd = np.array([sum(map(ord, names[i].split('_')[0])) for i in on]); g = gust * np.minimum(c[:, 2] / 45, 1) * .11
            blow = g[None, :] * (np.sin(t[:, None] * 2.0 + sd - li * .6) + .5 * np.sin(t[:, None] * 4.7 + sd * 1.7 - li * .9)); side = np.stack([np.cos(sd), np.zeros(len(sd)), np.sin(sd)], -1)
            aim = nz(nz(D + hg * DOWN) + blow[..., None] * side); tip = o + aim * ln_; x = tip[0].copy(); v = (tip[min(1, F - 1)] - tip[0]) * FPS; new = np.empty_like(D); new[0] = aim[0]; h = 1 / FPS / SUB; lo = np.cos(far)
            for f in range(1, F):
                for u_ in range(1, SUB + 1):
                    e = u_ / SUB; b = o[f - 1] + (o[f] - o[f - 1]) * e; y = tip[f - 1] + (tip[f] - tip[f - 1]) * e; v = (v + w * w * (y - x) * h) / (1 + 2 * z * w * h); x1 = x + v * h; d = nz(x1 - b); d0 = nz(D[f - 1] + (D[f] - D[f - 1]) * e + 1e-9); cs = (d * d0).sum(-1); bad = cs < lo
                    if bad.any(): side_ = nz(d - d0 * cs[:, None]); d = np.where(bad[:, None], d0 * np.cos(far)[:, None] + side_ * np.sin(far)[:, None], d)
                    x1 = b + d * ln_; v = (x1 - x) / h; x = x1
                new[f] = d
            N[:, on] = arc(D, new) @ N[:, on]
        s.R, s.T, s.F = N, X, F
    def stand(s, L, l):
        N, X = np.empty_like(L), np.empty_like(l)
        for i, p in enumerate(s.a.par):
            if p < 0: N[:, i] = L[:, i]; X[:, i] = l[:, i]
            else: N[:, i] = N[:, p] @ L[:, i]; X[:, i] = X[:, p] + np.einsum('fij,fj->fi', N[:, p], l[:, i])
        return N, X
def mul(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)

NOW = {'dry': False, 'f': 0, 'life': {}, 'shot': None, 'part': None}
def wake(Actor):      # every body laid down after this lives
    old = Actor.lay
    def lay(s, *a, **k):
        if NOW['dry']: NOW['seen'] = (s, s.R.copy(), s.T.copy(), s.k); raise Seen
        q = NOW['life'].get(s.name); f = NOW['f']
        if q and f in q[1]: i = q[1][f]; s.R, s.T = q[0].R[i].copy(), q[0].T[i].copy()
        return old(s, *a, **k)
    Actor.lay = lay; way = Actor.world
    def world(s, A, at=(0, 0, 0), yaw=0., tilt=None, scale=1.):
        if not NOW['part'] or NOW['f'] < 0 or tilt is not None: return way(s, A, at, yaw, tilt, scale)
        A, at, yaw, more = NOW['part'](NOW['shot'], s, NOW['f'] / FPS, A, at, yaw); way(s, A, at, yaw, None, scale); more and more(); return s
    Actor.world = world
def take_down(call, frames, **how):      # call(frame) plays the shot once without a picture; then each body in it gets its life
    seq = {}; NOW['dry'] = True; NOW['life'] = {}
    for f in range(frames):
        NOW['f'] = f
        try: call(f)
        except Seen: s, R, T, k = NOW['seen']; seq.setdefault(s.name, []).append((f, s, R, T, k))
    NOW['dry'] = False
    for nm, q in seq.items(): NOW['life'][nm] = (Life(q[0][1], np.stack([x[2] for x in q]), np.stack([x[3] for x in q]), [x[4] for x in q], **{**how, **getattr(q[0][1], 'how', {})}), {x[0]: i for i, x in enumerate(q)})
