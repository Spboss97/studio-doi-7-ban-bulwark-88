"""A creature of the game made ready for Unreal: its own body, bones and moves stay, with more to it (bark that is really furrowed, a thicker crown, fine hairs over the tufts) and the colours of autumn.
python nang_cap.py RAW_DIR OUT_DIR phu_02-0 ta_soi-0      RAW_DIR from quai_raw.gd.   One slot of material for every stuff (M_bark, M_leaf ...).
For the materials: uv0 = as in the game, uv1 = red, green, uv2 = blue, open sky, uv3 = own light, chance of the piece (hair: how far along it + 2)."""
import json, struct, sys
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.csgraph import connected_components
RNG = np.random.default_rng(7); GRID = RNG.random((64, 64, 64)).astype('f4')
def noise(p): return ndimage.map_coordinates(GRID, (np.asarray(p, 'f8') % 64).T, order=1, mode='grid-wrap')
def lin(c): return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
def unit(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
STUFF = {0: 'cloth', 1: 'leather', 2: 'metal', 3: 'wood', 4: 'skin', 5: 'fur', 6: 'eye', 7: 'bone', 8: 'gem', 9: 'glow', 10: 'feather', 11: 'hide'}
# what each one is made into: colours of the slots anew, which cloth is leaf, how much more there is
PLAN = {'phu_02': dict(pal={1: (.46, .37, .29), 4: (1., .93, .80)}, bark=[(3, 1)], leaf=[(0, 4), (0, 0)], moss=[(5, 0)], crown=2, hairs=0, hairs_of=[]),
        'ta_soi': dict(pal={1: (.37, .32, .27), 2: (.35, .245, .15), 4: (.42, .13, .09)}, bark=[(3, 0)], leaf=[(0, 0)], moss=[(5, 0)], crown=0, hairs=34000, down=60000, hairs_of=[(5, 1), (5, 2)])}
AUTUMN = np.array([[.74, .52, .17], [.66, .41, .14], [.52, .27, .11], [.80, .62, .24], [.42, .30, .14]])
class Body:      # points with everything that belongs to them
    def __init__(s, **k): s.__dict__.update(k)
    def take(s, i): return Body(**{k: v[i] for k, v in s.__dict__.items()})
    def __len__(s): return len(s.v)
def join(l): return Body(**{k: np.concatenate([getattr(b, k) for b in l]) for k in l[0].__dict__})
def weld(v): _, a, b = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); return a, b.reshape(-1)
def pieces(v, f):
    a, b = weld(v); e = b[f]; n = len(a); g = sparse.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (n, n)); return connected_components(g, False)[1][b]
def smooth_normals(v, f):
    a, b = weld(v); g = b[f]; c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros((len(a), 3)); [np.add.at(n, g[:, k], c) for k in range(3)]; return unit(n)[b]
def finer(b, f):      # every triangle into four
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, k = np.unique(e, axis=0, return_inverse=True); k = k.reshape(3, -1) + len(b); m = Body(**{q: ((w[u[:, 0]] + w[u[:, 1]]) / 2).astype(w.dtype) for q, w in b.__dict__.items()}); m.n = unit(m.n); b = join([b, m]); a, c, d = f.T
    return b, np.concatenate([np.stack([a, k[0], k[2]], 1), np.stack([k[0], c, k[1]], 1), np.stack([k[2], k[1], d], 1), np.stack([k[0], k[1], k[2]], 1)])
def furrow(b, f):
    size = np.zeros(len(b)); p = pieces(b.v, f); lo = np.full((p.max() + 1, 3), 9.); hi = -lo; np.minimum.at(lo, p, b.v); np.maximum.at(hi, p, b.v); size = np.sort(hi - lo, 1)[:, 0][p]; b, f = finer(b.__class__(**b.__dict__, size=size), f); size = b.size; del b.__dict__['size']
    old = smooth_normals(b.v, f); q = b.v * [1, 1, 1]; wob = noise(q * 5)[:, None] * 1.3; r1 = 1 - np.abs(noise(q * [17, 3.6, 17] + wob) * 2 - 1); r2 = 1 - np.abs(noise(q * [38, 9, 38] + wob + 9) * 2 - 1); h = (r1 ** 2 * .7 + r2 ** 2 * .3 - .45) * np.minimum(.040, .10 * size); b.v = (b.v + old * h[:, None]).astype('f4')
    b.n = unit(b.n + (smooth_normals(b.v, f) - old) * 1.); b.ao = np.clip(b.ao * (.62 + .75 * r1 ** 1.5), 0, 1); return b, f
def thicker(b, f, times):      # each leaf again, turned and moved a little on its twig
    p = pieces(b.v, f); mid = np.stack([np.bincount(p, b.v[:, k]) for k in range(3)], 1) / np.bincount(p)[:, None]; B, F = [b], [f]; n = len(b)
    for t in range(times):
        k = len(mid); ax = unit(RNG.normal(size=(k, 3))); an = RNG.uniform(.6, 2.4, k); c, s = np.cos(an)[:, None], np.sin(an)[:, None]; size = RNG.uniform(.8, 1.35, k)[:, None]; go = RNG.normal(size=(k, 3)) * .055
        def turn(x): a = ax[p]; return x * c[p] + np.cross(a, x) * s[p] + a * (a * x).sum(1, keepdims=True) * (1 - c[p])
        d = b.take(slice(None)); d.v = (turn(b.v - mid[p]) * size[p] + mid[p] + go[p]).astype('f4'); d.n = turn(b.n); B.append(d); F.append(f + n * (t + 1))
    return join(B), np.concatenate(F)
def hairs(b, f, many):      # fine hairs that grow out of the tufts and lie as they lie
    v0, v1, v2 = b.v[f[:, 0]], b.v[f[:, 1]], b.v[f[:, 2]]; u = b.uv[f][:, :, 0]; du1, du2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; dv = b.uv[f][:, :, 1]; dv1, dv2 = dv[:, 1] - dv[:, 0], dv[:, 2] - dv[:, 0]; det = du1 * dv2 - du2 * dv1; ok = np.abs(det) > 1e-9; run = np.where(ok[:, None], ((v1 - v0) * dv2[:, None] - (v2 - v0) * dv1[:, None]) * np.sign(det)[:, None], 0); area = np.linalg.norm(np.cross(v1 - v0, v2 - v0), axis=1); good = (np.linalg.norm(run, axis=1) > 1e-9) & (np.abs(u) < 32).all(1); pr = area * good; t = RNG.choice(len(f), many, p=pr / pr.sum()); w = RNG.dirichlet((1, 1, 1), many); i = f[t]
    # which way is the tip: where the hair stands freer of the body (more open sky)
    a = b.ao[f]; slope = ((a[:, 1] - a[:, 0]) * dv2 - (a[:, 2] - a[:, 0]) * dv1) * np.sign(det); way = np.sign(np.bincount(np.zeros(len(f), int), slope * area * good))[0] or 1; mix = lambda x: (x[i] * w.reshape(many, 3, *([1] * (x.ndim - 1)))).sum(1); P = mix(b.v); N = unit(mix(b.n)); D = unit(run[t]) * way; back = (D[:, 2] > .6) & (D[:, 1] > -.3); D = unit(D + N * RNG.uniform(.05, .45, (many, 1)) + RNG.normal(size=(many, 3)) * .16 + [0, -.10, 0]); L = RNG.uniform(.035, .095, many)[:, None]; side = unit(np.cross(D, N + RNG.normal(size=(many, 3)) * .4)); wide = RNG.uniform(.0009, .0019, many)[:, None]
    V, NN, AL = [], [], []
    for s in (0., .4, .75, 1.):
        c = P + D * L * s + np.array([0, -1., 0]) * L * .32 * s * s; k = wide * (1 - s * .8); V += [c - side * k] if s < 1 else [c]; V += [c + side * k] if s < 1 else []; NN += [unit(N * .8 + D * .2)] * (2 if s < 1 else 1); AL += [np.full(many, s)] * (2 if s < 1 else 1)
    near = i[np.arange(many), w.argmax(1)]; o = b.take(np.tile(near, 7)); o.v = np.concatenate(V).astype('f4'); o.n = np.concatenate(NN); al = np.concatenate(AL); shade = np.tile(RNG.uniform(.75, 1.5, many), 7)[:, None]; o.c = o.c * shade * (.75 + .75 * al[:, None]); o.ao = np.clip(o.ao * .5 + .3 + .4 * al, 0, 1); o.own = np.zeros(len(al), 'f4'); o.luck = al + 2; q = np.arange(many); F = []
    for a_, b_, c_ in ((0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4), (4, 5, 6)): F.append(np.stack([q + a_ * many, q + b_ * many, q + c_ * many], 1))
    print('   hairs', many, 'tip towards', way, 'mean direction', D.mean(0).round(2)); return o, np.concatenate(F)
def down(b, f, many):      # short hair on what is bare between the tufts: legs, flanks, muzzle; it lies backwards and down
    p = pieces(b.v, f); big = np.bincount(p[f[:, 0]], minlength=p.max() + 1)[p[f[:, 0]]] > 350; v0, v1, v2 = b.v[f[:, 0]], b.v[f[:, 1]], b.v[f[:, 2]]; area = np.linalg.norm(np.cross(v1 - v0, v2 - v0), axis=1) * big; t = RNG.choice(len(f), many, p=area / area.sum()); w = RNG.dirichlet((1, 1, 1), many); i = f[t]; mix = lambda x: (x[i] * w.reshape(many, 3, *([1] * (x.ndim - 1)))).sum(1); P = mix(b.v); N = unit(mix(b.n)); z = P[:, 2]; face = z > np.quantile(b.v[:, 2], .97); leg = P[:, 1] < .75
    lie = np.where(face[:, None], [0, -.15, -1.], np.where(leg[:, None], [0, -1., -.25], [0, -.55, -.8])); lie = lie - N * (lie * N).sum(1, keepdims=True); D = unit(unit(lie) + N * RNG.uniform(.12, .5, (many, 1)) + RNG.normal(size=(many, 3)) * .13); L = np.where(face, RNG.uniform(.008, .017, many), np.where(leg, RNG.uniform(.018, .038, many), RNG.uniform(.028, .055, many)))[:, None]; side = unit(np.cross(D, N)); wide = np.where(face, .0008, .0015)[:, None] * RNG.uniform(.7, 1.3, (many, 1)); V = [P - side * wide, P + side * wide, P + D * L * .6 - side * wide * .7, P + D * L * .6 + side * wide * .7, P + D * L + [0, -.004, 0]]; near = i[np.arange(many), w.argmax(1)]; o = b.take(np.tile(near, 5)); o.v = np.concatenate(V).astype('f4'); o.n = np.tile(unit(N * .85 + D * .15), (5, 1)); al = np.repeat([0, 0, .6, .6, 1.], many); o.c = o.c * np.tile(RNG.uniform(.6, 1.45, many), 5)[:, None] * (.8 + .5 * al[:, None]); o.ao = np.clip(o.ao * .6 + .2 + .35 * al, 0, 1); o.own = np.zeros(len(al), 'f4'); o.luck = al + 2; q = np.arange(many)
    print('   down', many, 'on', int(big.sum()), 'triangles, face', int(face.sum()), 'legs', int(leg.sum())); return o, np.concatenate([np.stack([q + a_ * many, q + b_ * many, q + c_ * many], 1) for a_, b_, c_ in ((0, 1, 2), (1, 3, 2), (2, 3, 4))])
class Glb:
    def __init__(s): s.blob = bytearray(); s.acc = []; s.views = []
    def put(s, a, comp, typ, target=None, **more):
        s.blob.extend(b'\0' * (-len(s.blob) % 4)); b = a.tobytes(); v = dict(buffer=0, byteOffset=len(s.blob), byteLength=len(b)); v.update({} if target is None else dict(target=target)); s.views.append(v); s.acc.append(dict(bufferView=len(s.views) - 1, componentType=comp, count=a.size if typ == 'SCALAR' else len(a), type=typ, **more)); s.blob.extend(b); return len(s.acc) - 1
def make(raw, out, who):
    q = json.load(open('%s/%s-xuong.json' % (raw, who))); d = open('%s/%s.raw' % (raw, who), 'rb').read(); g = lambda k, t, w: np.frombuffer(d[q['at'][k][0]:sum(q['at'][k])], t).reshape(-1, w); plan = PLAN[who.rsplit('-', 1)[0]]
    pal = np.array(q['pal']); [pal.__setitem__(k, c) for k, c in plan['pal'].items()]; u2 = g('uv2', '<f4', 2); r = u2[:, 0] % 512; slot = np.floor(r / 32 + .01).astype(int); kind = np.round(r - slot * 32).astype(int); C = g('c', '<f4', 4); base = np.clip(C[:, :3] * 2, 0, 1.6); own = u2[:, 1].copy(); col = lin(base) * lin(pal[slot]); k = ((own < 0) & (kind != 6)); second = lin(base) * lin(pal[2]); t = np.where(k, np.clip(-own, 0, 1), 0)[:, None]; col = col * (1 - t) + second * t; own[k] = 0
    all_ = Body(v=g('v', '<f4', 3).copy(), n=unit(g('n', '<f4', 3)), uv=g('uv', '<f4', 2).copy(), c=col, ao=C[:, 3].astype('f8'), own=own.astype('f4'), luck=np.zeros(len(col)), b=g('b', '<i4', 8), w=g('w', '<f4', 8)); F = g('i', '<i4', 3)[:, [0, 2, 1]]; kf, sf = kind[F[:, 0]], slot[F[:, 0]]; parts = {}
    def part(sel):
        f = F[sel]; i, f = np.unique(f, return_inverse=True); return all_.take(i), f.reshape(-1, 3)
    def add(name, b, f): parts.setdefault(name, []).append((b, f))
    for a in np.unique(kf):
        for s in np.unique(sf[kf == a]):
            b, f = part((kf == a) & (sf == s)); key = (int(a), int(s)); name = STUFF.get(int(a), 'cloth'); p = pieces(b.v, f); luck = RNG.random(p.max() + 1); b.luck = luck[p]
            if key in plan['bark']: name = 'bark'; b, f = furrow(b, f)
            elif key in plan['leaf'] or key in plan['moss']:
                l = b.c @ [.3, .6, .1]; green = b.c[:, 1] > b.c[:, 0] * 1.02; name = 'leaf' if key in plan['leaf'] else 'moss'
                if name == 'leaf':
                    if key == (0, 4): b, f = thicker(b, f, plan['crown']); p = pieces(b.v, f); luck = RNG.random(p.max() + 1); b.luck = luck[p]; l = b.c @ [.3, .6, .1]; green[:] = True; green = np.ones(len(b), bool)
                    w = np.stack([np.interp(b.luck, np.linspace(0, 1, 5), AUTUMN[[3, 0, 1, 4, 2], j]) for j in range(3)], 1); tone = np.clip(l / max(np.median(l[green]) if green.any() else 1, 1e-4), .5, 1.4)[:, None]; b.c = np.where(green[:, None], lin(w) * tone, b.c)
                else: tone = np.clip(l / max(np.median(l), 1e-4), .45, 1.5)[:, None]; w = np.where((b.luck < .45)[:, None], [.075, .076, .026], [.135, .092, .038]); b.c = w * tone
            add(name, b, f)
    if plan['hairs']:
        l = [part((kf == a) & (sf == s)) for a, s in plan['hairs_of']]; b = join([x[0] for x in l]); f = np.concatenate([l[0][1], l[1][1] + len(l[0][0])]); add('hair', *hairs(b, f, plan['hairs'])); add('hair', *down(b, f, plan['down']))
    G = Glb(); mats, prims, nb, n = [], [], len(q['bones']), 0
    for name, l in sorted(parts.items()):
        b = join([x[0] for x in l]); at = np.cumsum([0] + [len(x[0]) for x in l]); f = np.concatenate([x[1] + o for x, o in zip(l, at)]); n += len(f); ww = np.zeros((len(b), 0)); o = np.argsort(-b.w, 1)[:, :4]; w = np.take_along_axis(b.w, o, 1); w = w / w.sum(1, keepdims=True); j = np.where(w > 1e-5, np.take_along_axis(b.b, o, 1), 0); w = np.where(w > 1e-5, w, 0); w /= w.sum(1, keepdims=True); f4 = lambda x: np.ascontiguousarray(x).astype('<f4'); v = f4(b.v)
        mats.append(dict(name='M_' + name, doubleSided=name in ('leaf', 'moss', 'hair', 'fur', 'cloth', 'feather'), pbrMetallicRoughness=dict(metallicFactor=.9 if name == 'metal' else 0., roughnessFactor=.8), **(dict(emissiveFactor=[1., .7, .3]) if name == 'glow' else {}))); c8 = np.concatenate([np.clip(b.c, 0, 1), np.ones((len(b), 1))], 1)
        prims.append(dict(material=len(mats) - 1, mode=4, indices=G.put(f.reshape(-1).astype('<u4'), 5125, 'SCALAR', 34963), attributes=dict(POSITION=G.put(v, 5126, 'VEC3', 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=G.put(f4(unit(b.n)), 5126, 'VEC3', 34962), COLOR_0=G.put(f4(c8), 5126, 'VEC4', 34962), TEXCOORD_0=G.put(f4(b.uv), 5126, 'VEC2', 34962), TEXCOORD_1=G.put(f4(b.c[:, :2]), 5126, 'VEC2', 34962), TEXCOORD_2=G.put(f4(np.stack([b.c[:, 2], b.ao], 1)), 5126, 'VEC2', 34962), TEXCOORD_3=G.put(f4(np.stack([b.own, b.luck], 1)), 5126, 'VEC2', 34962), JOINTS_0=G.put(j.astype('<u2'), 5123, 'VEC4', 34962), WEIGHTS_0=G.put(f4(w), 5126, 'VEC4', 34962)))); print('   %-8s %7d points %7d triangles' % (name, len(b), len(f)))
    off = np.array(q['off']); glob = np.zeros((nb, 3)); nodes = [dict(name=b, translation=[float(x) for x in off[i]]) for i, b in enumerate(q['bones'])]; roots = []
    for i, p in enumerate(q['parents']): glob[i] = off[i] + (glob[p] if p >= 0 else 0); (nodes[p].setdefault('children', []) if p >= 0 else roots).append(i)
    assert len(roots) == 1, roots; ib = np.tile(np.eye(4, dtype='<f4'), (nb, 1, 1)); ib[:, 3, :3] = -glob; name = who.replace('-', '_'); nodes.append(dict(name=name, mesh=0, skin=0)); skin = dict(joints=list(range(nb)), skeleton=roots[0], inverseBindMatrices=G.put(ib.reshape(-1, 16), 5126, 'MAT4')); anims = []
    for m, (steps, long, _) in q['moves'].items():
        a = g('m_' + m, '<f4', 7).reshape(steps, nb, 7).copy()
        for i, b in enumerate(q['bones']):
            if b.endswith('_nua'): j = q['bones'].index(b[:-4]); r = a[:, j, :4]; r = r * np.where(r[:, 3:] < 0, -1, 1) + [0, 0, 0, 1]; a[:, i, :4] = unit(r); a[:, i, 4:] = a[:, j, 4:]      # half-way bones: half the turn of their joint
        ti = G.put(np.linspace(0, long, steps).astype('<f4'), 5126, 'SCALAR', min=[0.], max=[float(long)]); ch, sa = [], []
        for i in range(nb):
            r = unit(a[:, i, :4]); s = np.cumprod(np.r_[1, np.where((r[1:] * r[:-1]).sum(1) < 0, -1, 1)]); r = r * s[:, None]; sa.append(dict(input=ti, output=G.put(r.astype('<f4'), 5126, 'VEC4'), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path='rotation')))
            if np.abs(a[:, i, 4:] - off[i]).max() > 1e-5: sa.append(dict(input=ti, output=G.put(a[:, i, 4:].astype('<f4'), 5126, 'VEC3'), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path='translation')))
        anims.append(dict(name=m, channels=ch, samplers=sa))
    G.blob.extend(b'\0' * (-len(G.blob) % 4)); J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=roots + [nb])], nodes=nodes, meshes=[dict(name=name, primitives=prims)], materials=mats, skins=[skin], animations=anims, accessors=G.acc, bufferViews=G.views, buffers=[dict(byteLength=len(G.blob))]); j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4)
    open('%s/%s.glb' % (out, name), 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(G.blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(G.blob), 0x004E4942) + bytes(G.blob)); print(who, n, 'triangles', len(G.blob) >> 20, 'MB', list(q['moves']))
if __name__ == '__main__': [make(sys.argv[1], sys.argv[2], w) for w in sys.argv[3:]]
