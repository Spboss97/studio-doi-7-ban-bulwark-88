"""The stuffs the new equipment needs besides linen, wool, leather and brass (those come from goi.py): squares that repeat.
python chat_lieu.py OUT_DIR   -> <stuff>_n.png (bumps), <stuff>_a.png (light and dark, times the colour of the piece)"""
import sys, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter; from scipy.spatial import cKDTree
out = sys.argv[1]; n = 1024; y, x = np.mgrid[:n, :n] / n; unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True); smooth = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))
def grain(s, seed): a = gaussian_filter(np.random.default_rng(seed).normal(size=(n, n)), s, mode='wrap'); return (a - a.mean()) / a.std()
def save(k, a): Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype('u1')).save('%s/%s.png' % (out, k))
def stuff(k, h, amp, tone): gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * amp, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * amp; save(k + '_n', unit(np.stack([-gx, gy, np.ones_like(h)], -1)) * .5 + .5); save(k + '_a', np.repeat(np.clip(tone, 0, 1)[..., None], 3, 2))
# hammered steel: shallow dents, fine brushing, some scratches
r = np.random.default_rng(2); sc = np.zeros((n, n))
for _ in range(70): a = r.random() * np.pi; q = np.linspace(0, r.uniform(20, 200), 400); o = r.random(2) * n; sc[(o[0] + np.sin(a) * q).astype(int) % n, (o[1] + np.cos(a) * q).astype(int) % n] = r.uniform(.3, 1)
sc = gaussian_filter(sc, .7, mode='wrap'); dent = grain(26, 3); stuff('steel', .25 * dent + .05 * grain((.6, 6), 4) - .8 * sc, 1.1, .93 + .012 * dent + .02 * grain((.6, 9), 5) - .06 * smooth(1.2, 2.6, grain(40, 6)) + .12 * sc)
# mail: rings, every other row leaning the other way
m = 14; h = np.full((n, n), -.25)
for i in range(2 * m):
    for j in range(-1, m + 1):
        cx, cy = (j + .5 * (i % 2) + .25) / m, (i + .5) / (2 * m); dx, dy = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5; k = (np.abs(dx) < .06) & (np.abs(dy) < .06); u, v = dx[k] * m, dy[k] * m; rr = np.hypot(u, v * 1.05); t = np.clip(1 - ((rr - .40) / .13) ** 2, 0, 1) ** .5; lean = (.35 if i % 2 else -.35) * u; h[k] = np.maximum(h[k], np.where(t > 0, t * .55 + lean + .1, -.25))
stuff('mail', gaussian_filter(h, .8, mode='wrap'), 5., .25 + .75 * smooth(-.25, .55, h))
# scales, like tiles on a roof: each hides the root of the one below
m = 9; H = np.zeros((n, n)); T = np.ones((n, n)); best = np.full((n, n), -1.); r = np.random.default_rng(5)
for i in range(2 * m):
    for j in range(m):
        cx, cy = (j + .5 * (i % 2)) / m, i / (2 * m); dx, dy = ((x - cx + .5) % 1 - .5) * m, ((y - cy + .5) % 1 - .5) * m; e = np.hypot(dx / .56, dy / .70); top = (e < 1) & (dy > 0) & (dy > best); H = np.where(top, .9 * dy - .14 * smooth(.80, 1., e) + .10 * (1 - np.abs(dx) * 1.6), H); T = np.where(top, r.uniform(.78, 1) * (1 - .55 * smooth(.80, 1., e)) * (.45 + .55 * smooth(.1, .5, dy)), T); best = np.where(top, dy, best)
stuff('scale', gaussian_filter(H, 1., mode='wrap'), 9., T * (.95 + .03 * grain(3, 7)))
g = grain((3, 60), 11) + .6 * grain((1.2, 40), 12); crack = smooth(.0, .22, np.abs(grain((9, 120), 13))); stuff('wood', .5 * g + 1.4 * crack, 1.3, .62 + .30 * crack + .06 * g)
po = smooth(1.6, 2.6, grain(2.2, 21)); stuff('bone', .25 * grain((22, 5), 22) - .8 * po + .3 * grain(40, 23), 1.2, .90 + .05 * grain(30, 24) - .30 * po - .06 * smooth(.6, 2, grain((40, 8), 25)))
p = np.random.default_rng(31).random((420, 2)); pp = np.concatenate([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); d, k = cKDTree(pp).query(np.c_[y.ravel(), x.ravel()], k=2); f = np.random.default_rng(32).random(420)[k[:, 0] % 420].reshape(n, n); ed = np.clip((d[:, 1] - d[:, 0]).reshape(n, n) * 60, 0, 1); stuff('stone', f * 2. + .4 * ed, 1., .80 + .15 * f + .05 * ed)
s_ = grain((.8, 26), 41); stuff('fur', s_, 1.2, .82 + .12 * s_); b = np.sin((y * 90 + np.abs(x * 8 % 1 - .5) * 9) * 2 * np.pi); stuff('feather', b * .5 + .2 * grain((1, 6), 51), .8, .88 + .07 * b); stuff('glow', 0 * x, 1., 1 + 0 * x); print('stuffs')
