"""A texture set of its own for every stuff: <name>_mau (colour), <name>_noi (normal), <name>_nham (roughness), <name>_sang (light, where it shines). All tile. python anh_chat.py <dir> <size>"""
import sys, os; import numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
OUT, N = sys.argv[1], int(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
def pn(seed, cx, cy, N=N):      # noise that tiles; cx, cy = how many waves across and along the picture
    r = np.random.default_rng(seed).normal(size=(N, N)); fy, fx = np.fft.fftfreq(N)[:, None] * N, np.fft.rfftfreq(N)[None] * N; k = np.sqrt((fx / cx) ** 2 + (fy / cy) ** 2); a = np.fft.irfft2(np.fft.rfft2(r) * np.exp(-(k - 1) ** 2 * 1.4) * (k > 0), (N, N)); a /= a.std(); return .5 + .5 * np.tanh(a * .8)
rid = lambda a: 1 - np.abs(2 * a - 1)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
C = lambda *c: np.array(c, float) / 255
def mix(a, b, t): return a + (b - a) * t[..., None]
def save(name, col, h, rough, up=1., light=None):
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * up * N / 512, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * up * N / 512; n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); im = lambda a, k: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save('%s/%s_%s.png' % (OUT, name, k)); im(col, 'mau'); im(n * .5 + .5, 'noi'); im(np.broadcast_to(rough, h.shape), 'nham')
    if light is not None: im(light, 'sang')
def wood(name, dark, mid, pale, s, fibres=1.):
    warp = (pn(s, 2, 2) - .5) * .06 * N; X = (np.arange(N)[None] + warp).astype(int) % N; Y = np.arange(N)[:, None]
    a, b, c = pn(s + 1, 9 * fibres, 2)[Y, X], pn(s + 2, 26 * fibres, 4)[Y, X], pn(s + 3, 80 * fibres, 7)[Y, X]; crack = sm(.80, .97, rid(pn(s + 4, 7 * fibres, 1.6)[Y, X])) * sm(.35, .6, pn(s + 5, 3, 3)); h = .42 * a + .33 * rid(b) + .25 * c - .16 * crack; t = sm(.12, .85, h); col = mix(mix(dark, mid, sm(0, .55, t)), pale, sm(.55, 1, t)); col *= (.86 + .28 * pn(s + 6, 4, 2))[..., None]; col = mix(col, col * C(255, 214, 170), pn(s + 7, 2, 2) * .5); save(name, col, h, .92 - .18 * t, 5.)
def bark(): wood('vo_go', C(44, 33, 25), C(116, 92, 70), C(172, 148, 122), 10)
def face(): wood('go_mat', C(96, 68, 46), C(142, 108, 76), C(176, 142, 106), 30, 1.3)
def claw(): a, b, c = pn(50, 14, 1.5), pn(51, 60, 3), pn(52, 3, 3); h = .5 * a + .3 * b; save('vuot', mix(C(96, 74, 56), C(156, 130, 104), sm(.05, .85, h + .25 * (c - .5))), h, .42 + .2 * b, 2.2)
def moss():
    a, b, c = pn(60, 16, 10), pn(61, 60, 34), pn(62, 4, 4); h = .4 * a + .45 * b + .15 * c; t = sm(.2, .8, h); save('reu', mix(mix(C(26, 32, 8), C(84, 98, 20), sm(0, .55, t)), C(146, 156, 44), sm(.5, 1, t)) * (.8 + .4 * c)[..., None], h, .95, 6.)
def blade():      # along the blade upwards: dark root, light tip; across: chances of colour
    y = 1 - np.linspace(0, 1, N)[:, None] * np.ones((1, N)); c = pn(65, 12, .8); save('la_reu', mix(mix(C(52, 58, 14), C(116, 124, 30), sm(0, .6, y)), C(178, 176, 70), sm(.55, 1, y) * (.4 + .6 * c)) * (.75 + .5 * c)[..., None], c * .2, .85, .5)
def cap():
    y, x = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1; r = np.hypot(x, y); g = np.random.default_rng(3); sp = np.zeros((N, N)); w = (pn(70, 9, 9) - .5) * .035
    for i in range(150): R = g.choice([.014, .026, .045, .07], p=[.40, .30, .20, .10]) * g.uniform(.8, 1.2); a, d = g.uniform(0, 6.28), .80 * g.uniform(0, 1) ** .55; e = np.hypot((x - d * np.cos(a)) * 1.0, (y - d * np.sin(a)) * g.uniform(.8, 1.2)) + w; sp = np.maximum(sp, sm(R * 1.25, R * .7, e))
    c, f = pn(71, 7, 7), pn(72, 50, 50); col = mix(mix(C(15, 24, 84), C(38, 66, 176), c * .8 + .2 * f), C(74, 58, 160), sm(.55, .9, pn(73, 3, 3)) * .45); col = mix(col, C(120, 136, 170), sm(.93, .99, r) * .7); lit = mix(col, C(112, 226, 246), sp); save('mu_nam', lit, .25 * f + .6 * sp, .26 + .12 * f + .2 * sp, 1.6, C(70, 215, 245) * (sp * .75)[..., None] + C(18, 40, 130) * .12)
def gills(): a = pn(75, 40, 1.2); y = np.linspace(0, 1, N)[:, None]; col = mix(C(28, 150, 160), C(120, 246, 235), a); save('phien_nam', col, a, .5, 3., col * (.45 + .55 * y)[..., None])
def stem(): a = pn(77, 24, 1.5); y = 1 - np.linspace(0, 1, N)[:, None]; col = mix(C(46, 140, 140), C(150, 240, 226), a); save('than_nam', col, a, .5, 2.5, col * (.22 + .78 * sm(.1, 1, y * np.ones((1, N))))[..., None])
def tooth(): y = 1 - np.linspace(0, 1, N)[:, None] * np.ones((1, N)); a = pn(80, 10, 2); save('rang', mix(C(104, 74, 44), C(214, 196, 158), sm(.0, .6, y + .3 * (a - .5))), a * .4, .32 + .1 * a, 1.5)
def mouth(): a, b = pn(84, 8, 8), pn(85, 30, 12); save('mieng', mix(C(16, 6, 5), C(74, 26, 22), a * .7 + b * .3), a * .5 + b * .5, .35, 3.)
def eye():      # u = way from the middle of the pupil, v = around it
    x = np.linspace(0, 1, N)[None] * np.ones((N, 1)); a = pn(88, 3, 40); col = mix(mix(C(236, 255, 255), C(40, 236, 232), sm(.0, .22, x)), C(4, 40, 48), sm(.22, .55, x + .12 * (a - .5))); save('mat', col, a * .1, .08, .4, col * (1 - sm(.3, .7, x))[..., None])
def light(): a = rid(pn(90, 5, 5)); b = pn(91, 14, 14); col = mix(C(16, 170, 176), C(190, 255, 250), sm(.45, 1, a * .8 + b * .2)); save('loi_sang', col, a * .5 + b * .2, .12, 2., col)
with ThreadPoolExecutor(3) as e: [q.result() for q in [e.submit(k) for k in (bark, face, claw, moss, blade, cap, gills, stem, tooth, mouth, eye, light)]]
print(len(os.listdir(OUT)), 'pictures')
