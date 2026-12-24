"""Frames of the windows: python3 khung.py OUT_DIR [name ...]. Every frame is a height field lit from the upper left, drawn at twice the size it has on a 1600 x 900 screen.
Whole windows: tui (bag, leather), ren (smith, steel and embers), thuoc (healer, green cloth), trai (campfire, planks). Stretched by scripts/frame.gd: khung, o_lom, nut_*. Cells: o_0 .. o_4 by rank, o_trong, o_chon, o_re, o_khoa."""
import sys, os, numpy as np
from scipy.ndimage import gaussian_filter as blur
from PIL import Image
F = np.float32
L = np.array([-0.42, -0.62, 0.66], F); L /= np.linalg.norm(L)
def grid(w, h): y, x = np.mgrid[0:h, 0:w].astype(F); return x + .5, y + .5
def rbox(x, y, cx, cy, hw, hh, r): a = np.abs(x - cx) - hw + r; b = np.abs(y - cy) - hh + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
def disc(x, y, cx, cy, r): return np.hypot(x - cx, y - cy) - r
def rhomb(x, y, cx, cy, a, b): return (np.abs(x - cx) / a + np.abs(y - cy) / b - 1) * a * b / np.hypot(a, b)
def on(d, w=1.2): return np.clip(.5 - d / w, 0, 1)
def noise(h, w, s, seed=0):
    r = np.random.default_rng(seed); a = blur(r.standard_normal((h, w)).astype(F), s, mode='wrap'); return a / a.std()
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
METAL = {'dong': ((.60, .40, .17), (1.0, .84, .52)), 'thep': ((.33, .33, .35), (.92, .92, .96)), 'co': ((.42, .42, .24), (.98, .92, .62)), 'go': ((.40, .25, .13), (.95, .74, .45)), 'sang': ((.78, .55, .22), (1., .93, .66))}
def light(h, base, shine, gloss=1.0, ao=5):
    gy, gx = np.gradient(h); n = np.stack([-gx, -gy, np.full_like(h, 1.6)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    d = np.clip(n @ L, 0, 1); hv = L + np.array([0, 0, 1], F); hv /= np.linalg.norm(hv); s = np.clip(n @ hv, 0, 1)
    env = .5 - .5 * n[..., 1] ; env = smooth(.25, .95, env)                       # what a metal sees above it is bright, below it dark
    occ = np.clip(1 + (h - blur(h, ao)) * .11, .35, 1.25)
    base = np.asarray(base, F); shine = np.asarray(shine, F)
    return ((.22 + .78 * d)[..., None] * base * (.62 + .75 * env)[..., None] + (.55 * gloss * s ** 28 + .16 * gloss * s ** 6)[..., None] * shine) * occ[..., None]
def over(rgb, a, col, k): k = np.clip(k, 0, 1)[..., None]; return rgb * (1 - k) + np.asarray(col, F) * k, np.maximum(a, k[..., 0])
def save(rgb, a, f):
    r = np.random.default_rng(5).random(rgb.shape[:2])[..., None] - .5; im = np.dstack([np.clip(rgb, 0, 1) * 255 + r, np.clip(a, 0, 1) * 255]).clip(0, 255).round().astype(np.uint8); Image.fromarray(im, 'RGBA').save(f); print(os.path.basename(f), im.shape[1], im.shape[0], os.path.getsize(f) // 1024, 'KB')

def gem(rgb, x, y, cx, cy, r, col):
    d = np.hypot(x - cx, y - cy) / r; m = np.clip((1 - d) * r / 1.5, 0, 1); z = np.sqrt(np.clip(1 - d * d, 0, 1)); col = np.asarray(col, F)
    lit = np.clip(((x - cx) * .5 + (y - cy) * .7) / r, 0, 1) ** 1.3 * z                 # light gathers on the far side of the stone
    c = col * (.28 + .5 * z)[..., None] + (col * .9 + .25) * lit[..., None] * .9; hi = np.exp(-(((x - cx + r * .36) / (r * .24)) ** 2 + ((y - cy + r * .42) / (r * .16)) ** 2)); return rgb * (1 - m[..., None]) + (c + hi[..., None] * .9) * m[..., None]

def knot(x, y, cx, cy, r):      # three loops over and under each other: the sign on Cai's cloak
    h = np.zeros_like(x); m = np.zeros_like(x, bool); t = np.linspace(0, 2 * np.pi, 220, endpoint=False); w = r * .13; X = (x - cx) / r; Y = (y - cy) / r; near = (np.abs(X) < 1.2) & (np.abs(Y) < 1.2)
    if not near.any(): return h
    px = (np.sin(t) + 2 * np.sin(2 * t)) / 3 * .95; py = (np.cos(t) - 2 * np.cos(2 * t)) / 3 * .95; up = -np.sin(3 * t)
    q = np.stack([X[near], Y[near]], -1); best = np.full(len(q), -9., F)
    for i in range(len(t)):
        d = np.hypot(q[:, 0] - px[i], q[:, 1] - py[i]) * r; best = np.maximum(best, np.where(d < w, np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)) * w * .8 + up[i] * w * .55 + w * .4, -9))
    h[near] = np.maximum(best, 0); return h

def braid(s, v, amp, step):      # two strands along a band
    a = s * np.pi / step; w = amp * .46; h = np.zeros_like(s)
    for p in (0, np.pi):
        d = np.abs(v - amp * .62 * np.sin(a + p)) / np.sqrt(1 + (amp * .62 * np.pi / step * np.cos(a + p)) ** 2); h = np.maximum(h, np.where(d < w, np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)) * w * .75 + (1 + np.cos(a + p)) * w * .32, 0))
    return h

PROF = np.array([[0, 0], [3, 6], [7, 10], [11, 9], [14, 4], [16, 3], [18, 5], [38, 5], [40, 3], [42, 4], [45, 9], [49, 10], [53, 6], [56, 0]], F)
WIDE = 56
def frame(W, H, top, metal, stone, back, plaque=0, arms=1.0, seed=1, mids=True):
    """top: room above the frame for the plaque"""
    x, y = grid(W, H + top); y = y - top; base, shine = METAL[metal]; cx = W / 2; hh = H + top
    out = rbox(x, y, W / 2, H / 2, W / 2 - 3, H / 2 - 3, 16); d = -out; h = np.interp(d, PROF[:, 0], PROF[:, 1]).astype(F); band = (d > 18) & (d < 38)
    side = np.minimum(np.minimum(x, W - x), 1e9) < np.minimum(y, H - y); s = np.where(side, y - H / 2, x - W / 2); h += np.where(band, braid(s, d - 28, 9.5, 24), 0) * mids
    u = np.minimum(x, W - x); v = np.minimum(y, H - y)                       # corners: u, v from the nearest corner
    p = np.minimum.reduce([disc(u, v, 52, 52, 50), rbox(u, v, 100 * arms, 29, 96 * arms, 25, 12), rbox(u, v, 29, 100 * arms, 25, 96 * arms, 12), disc(u, v, 196 * arms, 29, 21), disc(u, v, 29, 196 * arms, 21), rhomb(u, v, 226 * arms, 29, 26, 11), rhomb(u, v, 29, 226 * arms, 11, 26)])
    for q in ((W / 2, H), (0, H / 2), (W, H / 2)) if mids else ():                             # the middles of the sides
        a, b = np.abs(x - q[0]), np.abs(y - q[1]); a, b = (a, b) if q[1] == H else (b, a); p = np.minimum(p, np.minimum.reduce([rbox(a, b, 0, 29, 62, 23, 10), disc(a, b, 0, 34, 34), rhomb(a, b, 76, 29, 34, 12)]))
    if plaque:
        pw = plaque / 2; ax = np.abs(x - cx); p2 = np.minimum.reduce([rbox(ax, y, 0, 18, pw, 46, 10), rhomb(ax, y, pw, 18, 60, 46), disc(ax, y, pw - 6, 18, 56)]); p = np.minimum(p, p2)
    k = np.clip(-p, 0, 99); hp = np.interp(k, [0, 4, 8, 11, 13, 16, 99], [0, 13, 17, 16, 11, 13, 13]).astype(F); m = p < 0; h = np.where(m, np.maximum(hp, h * .3), h)
    scroll = np.where(m & (k > 15), 1.1 * np.cos(np.hypot(u - 52, v - 52) * .42), 0); h += np.where((u < 100) & (v < 100), scroll, 0)
    if plaque:
        inner = rbox(ax, y, 0, 18, pw - 70, 30, 6); h = np.where(inner < 0, 6 + np.clip(4 + inner, 0, 4), h); cu = p2 < 0
        h += knot(ax, y, pw - 6, 18, 40) * 1.0
    h += noise(hh, W, 1.0, seed) * .16 + noise(hh, W, 9, seed + 1) * .45
    h = blur(h, .7); rgb = light(h, base, shine); wear = noise(hh, W, 26, seed + 2); rgb *= (1 + .07 * wear)[..., None]
    cav = np.clip((blur(h, 4) - h) * .22, 0, 1); rgb = rgb * (1 - cav[..., None] * .75) + np.asarray((.05, .035, .03) if metal != 'co' else (.06, .16, .12), F) * cav[..., None] * .75      # dirt, or verdigris, in the hollows
    fm = np.maximum(on(out) * on(d - WIDE + .5), on(p)); fill = on(out) * smooth(WIDE - 6, WIDE, d)
    bg = back(x, y, W, H, hh); sh = blur(np.roll(np.roll(fm, 10, 0), 6, 1), 14); bg = bg * (1 - .72 * np.clip(sh, 0, 1))[..., None]
    if plaque: rgb = np.where((inner < -1)[..., None], np.asarray((.075, .055, .04), F) * (1 + .5 * smooth(40, -20, y))[..., None], rgb)
    rgb = bg * (1 - fm[..., None]) + rgb * fm[..., None]
    for a, b in ((52, 52), (W - 52, 52), (52, H - 52), (W - 52, H - 52)): rgb = gem(rgb, x, y, a, b, 20, stone)
    for a, b in ((cx, H - 34), (34, H / 2), (W - 34, H / 2)) if mids else (): rgb = gem(rgb, x, y, a, b, 13, stone)
    al = np.maximum(on(out), on(p)); drop = blur(np.pad(al, 0), 9) * .0; return rgb, al

def shade(x, y, W, H): return 1.12 - .62 * smooth(.35, 1.05, np.hypot((x / W - .5) * 1.25, (y / H - .45) * 1.25))
def leather(x, y, W, H, hh):
    n = blur(np.abs(noise(hh, W, 3.2, 11)), .8) + .5 * noise(hh, W, 14, 12); h = -np.abs(noise(hh, W, 4.5, 13)) * -1.1; rgb = light(blur(h, .8) * 1.4, (.125, .078, .050), (.5, .4, .3), .22); rgb *= (1 + .10 * n)[..., None]
    d = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)); s = np.where(np.minimum(x, W - x) < np.minimum(y, H - y), y, x); t = (np.abs(d - 74) < 2.6) & (np.mod(s, 26) < 17); rgb = np.where(((np.abs(d - 76) < 4) & ~t)[..., None], rgb * .6, rgb); rgb = np.where(t[..., None], np.asarray((.44, .31, .17), F), rgb); return rgb * shade(x, y, W, H)[..., None]
def steel(x, y, W, H, hh):
    r = np.random.default_rng(3); h = np.zeros((hh, W), F); q = noise(hh, W, 17, 21); h = np.maximum(q, -.35) * 2.0 + noise(hh, W, 1.1, 22) * .24 + noise(hh, W, (1.2, 26), 24) * .20; rgb = light(blur(h, 1), (.100, .098, .102), (.6, .62, .7), .30); em = np.exp(-((H - y) / (H * .24)) ** 1.3) * (1 + .22 * noise(hh, W, 60, 23)); rgb = rgb * shade(x, y, W, H)[..., None] + np.clip(em, 0, 2)[..., None] * np.asarray((.30, .085, .018), F)
    for i in range(170):      # sparks over the coals
        a, b = r.random() * W, H - 60 - r.random() ** 2.2 * H * .55; z = r.uniform(1.0, 2.6); i0, j0 = int(b) + hh - H, int(a); sl = (slice(max(i0 - 14, 0), i0 + 14), slice(max(j0 - 14, 0), j0 + 14)); g = np.hypot(x[sl] - a, y[sl] - b); rgb[sl] += (np.exp(-(g / z) ** 2) * .9 + np.exp(-(g / 7) ** 2) * .12)[..., None] * np.asarray((1., .5, .16), F) * r.uniform(.3, 1)
    return rgb
def herbs(x, y, W, H, hh):
    wv = (np.sin(x * 1.05) * np.sin(y * 1.05)) * .5 + noise(hh, W, 1.3, 31) * .3; rgb = light(wv * .7, (.046, .092, .070), (.3, .4, .32), .15); rgb *= (1 + .08 * noise(hh, W, 40, 32))[..., None]; r = np.random.default_rng(8); art = np.zeros((hh, W), F)
    def leaf(px, py, ang, ln, wd):
        i0, j0 = int(py) + hh - H, int(px); R = int(ln) + 4; sl = (slice(max(i0 - R, 0), max(i0 + R, 0)), slice(max(j0 - R, 0), max(j0 + R, 0))); a, b = x[sl] - px, y[sl] - py
        if a.size == 0: return
        t = (a * np.cos(ang) + b * np.sin(ang)) / ln; q = np.abs(-a * np.sin(ang) + b * np.cos(ang)); e = wd * np.sin(np.pi * np.clip(t, 0, 1)) ** .8; body = on(q - e, 2) * (t > 0) * (t < 1); vein = on(q - 1.0, 1.5) + .5 * (np.mod(t * 9 - q / wd * 1.2, 1) < .12); art[sl] = np.maximum(art[sl], body * (1 - .55 * np.clip(vein, 0, 1)))
    for sx, sy, a0, turn, n in ((90, H - 90, -1.15, .020, 26), (W - 90, H - 90, -1.99, -.020, 26), (130, H - 70, -.42, -.012, 20), (W - 130, H - 70, -2.72, .012, 20)):
        a, px, py = a0, sx, sy
        for i in range(n):
            px += np.cos(a) * 26; py += np.sin(a) * 26; a += turn; z = 1 - i / n * .6
            leaf(px, py, a + .85, 96 * z, 23 * z); leaf(px, py, a - .85, 96 * z, 23 * z); leaf(px - np.cos(a) * 26, py - np.sin(a) * 26, a, 30, 2.2)
    return rgb * shade(x, y, W, H)[..., None] + art[..., None] * np.asarray((.070, .125, .078), F)
def planks(x, y, W, H, hh):
    r = np.random.default_rng(4); ph = H / 7; i = np.floor(y / ph); f = y - i * ph; g = np.zeros((hh, W), F); one = noise(hh, W, (1.6, 60), 41) + .7 * noise(hh, W, (5, 160), 42); g = one * .55; j = np.minimum(f, ph - f); g += np.interp(j, [0, 3, 8], [-7, -1, 0]).astype(F); tone = np.array([r.uniform(.8, 1.2) for _ in range(12)], F)[(i.astype(int) + 2) % 12]
    rgb = light(blur(g, .7) * .8, (.122, .078, .047), (.5, .38, .26), .14) * tone[..., None]; w = np.exp(-(np.hypot(x - W * .12, (y - H) * 1.1) / (W * .42)) ** 2); return rgb * shade(x, y, W, H)[..., None] + w[..., None] * np.asarray((.13, .055, .015), F)
def plain(x, y, W, H, hh): return leather(x, y, W, H, hh) * .8

def cell(col, rank=-1, n=160):      # a square sunk into the metal: rim, groove, bed
    x, y = grid(n, n); d = -rbox(x, y, n / 2, n / 2, n / 2 - 2, n / 2 - 2, 14); col = np.asarray(col, F); rich = rank >= 0
    h = np.interp(d, [0, 2, 5, 8, 10, 12, 15, 16], [0, 5, 8, 7, 3, 5, 3, -5]).astype(F); u, v = np.minimum(x, n - x), np.minimum(y, n - y)
    if rank >= 2: q = np.minimum(disc(u, v, 15, 15, 12), 99); h = np.where(q < 0, np.interp(-q, [0, 3, 12], [3, 9, 12]), h)
    if rank >= 3: q = np.minimum(rhomb(np.abs(x - n / 2), v, 0, 8, 22, 9), rhomb(np.abs(y - n / 2), u, 0, 8, 22, 9)); h = np.where(q < 0, np.interp(-q, [0, 3, 9], [4, 10, 12]), h)
    m = np.asarray((.60, .43, .20), F) if not rich else np.asarray((.50, .38, .20), F) * .42 + col * .50; rgb = light(blur(h, .8), m if rank != -2 else np.asarray((.25, .23, .21), F), (1, .92, .75) if rich else (.9, .75, .5), 1.0 if rank != -2 else .4, 3)
    r = np.hypot(x - n / 2, y - n * .55) / (n * .62); bed = np.asarray((.052, .046, .043), F) * (1.5 - .8 * np.clip(r, 0, 1))[..., None]
    if rich: bed = bed + col * (np.clip(1 - r, 0, 1) ** 1.25 * .52 + .055)[..., None]
    e = d - 16; bed *= (.38 + .62 * smooth(0, 22, np.minimum(e, 99) - 3 * smooth(n * .7, n * .3, y)))[..., None]; bed += (np.exp(-((n - 17 - y) / 2.2) ** 2) * (np.abs(x - n / 2) < n / 2 - 22) * .10)[..., None] * (col if rich else np.asarray((.8, .7, .5), F))
    k = smooth(15, 17, d); rgb = rgb * (1 - k[..., None]) + bed * k[..., None]
    if rank >= 3:
        for a in (15, n - 15):
            for b in (15, n - 15): rgb = gem(rgb, x, y, a, b, 7, col)
    return rgb, on(-d)
def ring(col, n=192, pad=16, strong=1.0):      # laid over the chosen cell; reaches 8 px out of it on the screen
    x, y = grid(n, n); s = rbox(x, y, n / 2, n / 2, n / 2 - pad - 2, n / 2 - pad - 2, 14); g = np.exp(-(np.maximum(s, 0) / 7) ** 1.4) * .75 + 0; inn = np.exp(-(np.maximum(-s, 0) / 9) ** 1.2) * .55; a = np.where(s > 0, g, inn) * strong; line = on(np.abs(s + 1) - 2.6, 1.5); u, v = np.minimum(x, n - x), np.minimum(y, n - y); c = on(np.minimum(rbox(u, v, pad + 16, pad, 20, 4.5, 2), rbox(u, v, pad, pad + 16, 4.5, 20, 2)), 1.5) * (strong > .9)
    rgb = np.ones((n, n, 3), F) * np.asarray(col, F); rgb = rgb * (1 - np.maximum(line, c)[..., None]) + np.asarray((1, .95, .78), F) * np.maximum(line, c)[..., None]; return rgb, np.maximum(np.maximum(a, line * strong), c)

def slab(n, m, bed, sink, hi=0, glow=None, r=12, rim=12, thin=1.0):      # buttons and sunk fields, stretched
    x, y = grid(n, n); d = -rbox(x, y, n / 2, n / 2, n / 2 - 2, n / 2 - 2, r); k = rim / 12; h = np.interp(d / k, [0, 2, 5, 8, 10, 12, 14], [0, 5, 7, 5, 1, 3, 1]).astype(F); rgb = light(blur(h, .8), m[0], m[1], m[2], 3); t = y / n; bed = np.asarray(bed, F)
    f = bed * (1.25 - .5 * t if not sink else .80 + .35 * t)[..., None]; e = d - rim - 2
    if sink: f = f * (.45 + .55 * smooth(0, 26, e - 4 * smooth(n * .7, n * .3, y)))[..., None]
    else: f = f + (np.exp(-((y - rim - 5) / 2.4) ** 2) * smooth(4, 26, n / 2 - np.abs(x - n / 2) - rim) * .16)[..., None] * np.asarray((1, .9, .7), F)
    if glow is not None: f = f + np.asarray(glow, F) * (np.exp(-(np.maximum(e, 0) / 14)) * .8)[..., None]
    q = smooth(rim, rim + 2, d); return rgb * (1 - q[..., None]) + f * q[..., None], on(-d) * (1 - (1 - thin) * q)
def rule(w=600, n=20):      # the line under a heading
    x, y = grid(w, n); a = np.abs(x - w / 2); t = 1 - smooth(w * .12, w * .5, a); q = np.minimum(rhomb(a, y, 0, n / 2, 26, 8), rhomb(a, y, 40, n / 2, 11, 4)); k = np.maximum(on(np.abs(y - n / 2) - 1.6, 1.4) * t, on(q)); return np.ones((n, w, 3), F) * np.asarray((.80, .60, .30), F) * (1.25 - .6 * y / n)[..., None], k

R = [(.30, .74, .27), (.18, .50, 1.), (.62, .32, 1.), (1., .60, .10), (1., .20, .13)]
BR = ((.52, .36, .17), (1, .85, .55), .9); DK = ((.27, .22, .16), (.9, .75, .5), .5); GR = ((.17, .165, .16), (.6, .6, .6), .3)
JOBS = {
 'tui': lambda: frame(2960, 1600, 60, 'dong', (.75, .09, .07), leather, 1080, seed=1), 'ren': lambda: frame(2560, 1520, 60, 'thep', (1., .42, .08), steel, 1080, seed=2),
 'thuoc': lambda: frame(2560, 1520, 60, 'co', (.12, .70, .36), herbs, 1080, seed=3), 'trai': lambda: frame(2560, 1520, 60, 'dong', (1., .52, .12), planks, 1080, seed=4), 'khung': lambda: frame(1200, 900, 0, 'dong', (.75, .09, .07), plain, 0, .8, 5, False),
 'o_trong': lambda: cell((.5, .5, .5)), 'o_khoa': lambda: cell((.5, .5, .5), -2), 'o_chon': lambda: ring((1., .78, .35)), 'o_re': lambda: ring((1., .86, .6), strong=.55),
 'bang': lambda: slab(160, BR, (.075, .056, .044), True, r=16), 'o_lom': lambda: slab(160, DK, (.030, .025, .023), True, r=14, thin=.74), 'nut': lambda: slab(96, DK, (.135, .108, .085), False), 'nut_re': lambda: slab(96, BR, (.22, .165, .11), False, glow=(.16, .09, .03)), 'nut_chinh': lambda: slab(96, METAL['sang'] + (1.,), (.46, .27, .09), False, glow=(.16, .09, .02)), 'nut_chinh_re': lambda: slab(96, METAL['sang'] + (1.,), (.62, .38, .13), False, glow=(.26, .16, .05)), 'nut_an': lambda: slab(96, BR, (.24, .14, .05), True), 'nut_tat': lambda: slab(96, GR, (.070, .066, .064), True), 'vach': lambda: rule()}
def pointed(w, n, rim, bed, metal, glow=0.0):      # a plate with two points: what one may answer. Stretched in the middle
    x, y = grid(w, n); m = n / 2; a = np.abs(x - w / 2); s = np.maximum(np.abs(y - m) - m + 3, (a - w / 2 + 3 + np.abs(y - m) * .62) / np.hypot(1, .62)); d = -s; h = np.interp(d / rim * 12, [0, 2, 5, 8, 10, 12, 14], [0, 5, 7, 5, 1, 3, 1]).astype(F)
    rgb = light(blur(h, .7), *metal, 3); q = smooth(rim, rim + 1.6, d); f = np.asarray(bed, F) * (1.35 - .75 * y / n)[..., None] * np.ones((n, w, 1), F); f = f + (np.exp(-((y - rim - 6) / 3) ** 2) * .10)[..., None] * np.asarray((1, .85, .6), F); f = f + np.asarray((1., .62, .22), F) * (np.exp(-np.maximum(d - rim, 0) / 13) * glow)[..., None]
    return rgb * (1 - q[..., None]) + f * q[..., None], on(-d) * (1 - .10 * q)
def quiet(x, y, W, H, hh): g = np.exp(-((x / W - .5) / .42) ** 4 - ((y / H - .5) / .36) ** 4)[..., None]; return leather(x, y, W, H, hh) * (.95 - .62 * g) + np.asarray((.030, .023, .019), F) * g * .75      # smooth where words stand
def medal(n=600):      # a round frame for a face: its middle is open
    x, y = grid(n, n); c = n / 2; r = np.hypot(x - c, y - c); t = np.arctan2(y - c, x - c); R0 = 250; R1 = 200; k = R0 - r; h = np.interp(k, PROF[:, 0] * (R0 - R1) / WIDE, PROF[:, 1]).astype(F); mid = (R0 + R1) / 2 + 1; band = np.abs(r - mid) < 9; h += np.where(band, braid(t * mid, r - mid, 8.0, 2 * np.pi * mid / 72), 0); out = r - R0
    p = np.full_like(x, 99.)
    for i in range(8):
        a = i * np.pi / 4; u = np.abs(-np.sin(a) * (x - c) + np.cos(a) * (y - c)); v = np.cos(a) * (x - c) + np.sin(a) * (y - c); p = np.minimum(p, np.minimum(disc(u, v, 0, R0 - 22, 34), rhomb(u, v, 0, R0 + 6, 17, 38)) if i % 2 == 0 else rhomb(u, v, 0, R0 - 6, 30, 20))
    h = np.where(p < 0, np.maximum(np.interp(-p, [0, 4, 8, 11, 13, 16, 99], [0, 13, 17, 16, 11, 13, 13]), h * .3), h) + noise(n, n, 1.0, 5) * .16; h = blur(h, .7); rgb = light(h, *METAL['dong']); cav = np.clip((blur(h, 4) - h) * .22, 0, 1); rgb = rgb * (1 - cav[..., None] * .75) + np.asarray((.05, .035, .03), F) * cav[..., None] * .75
    for i in range(0, 8, 2): a = i * np.pi / 4; rgb = gem(rgb, x, y, c + np.cos(a) * (R0 - 22), c + np.sin(a) * (R0 - 22), 16, (.75, .09, .07))
    solid = np.maximum(on(out) * on(R1 - r), on(p)); sh = np.clip(blur(np.roll(solid, 10, 0), 12), 0, 1) * (r < R1) * .75; a = np.maximum(solid, sh); return rgb * solid[..., None], a
JOBS.update({'noi': lambda: frame(2600, 600, 0, 'dong', (.75, .09, .07), quiet, 0, arms=.62, seed=7, mids=False), 'chon': lambda: pointed(200, 88, 7, (.060, .048, .042), DK), 'chon_re': lambda: pointed(200, 88, 7, (.20, .125, .060), BR, .5), 'anh': medal})
for i, c in enumerate(R): JOBS['o_%d' % i] = lambda c=c, i=i: cell(c, i)
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for n in sys.argv[2:] or JOBS: a = JOBS[n](); save(a[0], a[1], '%s/%s.png' % (out, n))
