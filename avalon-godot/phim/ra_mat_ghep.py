"""Puts a boss's film together: the pictures of ra_mat.py, his name in the letters of the game, and a sound made from numbers.
python ra_mat_ghep.py 8a FRAMES-FOLDER OUT.mp4 [w=1280]     OUT.ogv next to it is what the game plays. Needs ffmpeg with libass and libtheora, numpy, scipy."""
import sys, os, re, glob, subprocess, tempfile, wave
film, folder, out = sys.argv[1:4]; A = dict(q.split('=') for q in sys.argv[4:]); here = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp(); W = int(A.get('w', 1280))
FILMS = {'8a': dict(dur=[2.4, 1.8, 1.6, 1.8, 3.6], name='THE CROW KNIGHT', title='Kẻ săn những cái tên', at=8.75, col='3FA9FF'),      # when the name comes; the glow behind it, blue-green-red
         '8b': dict(dur=[1.5, 1.8, 1.3, 1.8, 3.4], name='THE CROW KNIGHT', title='Những cái tên trở về', at=7.15, col='2A6BFF')}
MORE = compile(open(here + '/ra_mat_tieng.py', encoding='utf8').read(), 'ra_mat_tieng', 'exec'); exec(MORE); FILMS.update(films(here))      # the ten others
F_ = FILMS[film]; DUR = F_['dur']
# the instruments are those of tieng.py: everything there that stands before its first word
src = open(here + '/tieng.py', encoding='utf8').read().split('\nSAY = []')[0]; src = re.sub(r"DUR = \{.*?\}\[film\]", 'DUR = %r' % DUR, src); src = src.replace('int(film)', '%d' % (int(film[:-1]) * 10 + ord(film[-1]) - 96)).replace('TAIL = 1.5', 'TAIL = .4'); keep, sys.argv = sys.argv, ['', film, out, '']; exec(src); sys.argv = keep
def caw(f=470, d=.34): t = tt(d); u = t / d; ph = np.cumsum(f * (1.12 - .38 * u + .10 * np.sin(np.pi * u)) * (1 + .05 * band(noise(d), None, 160) * 6)) / SR; x = (2 * (ph % 1) - 1) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 74 * t))) + noise(d) * .30; y = band(x, 900, 1500) + .7 * band(x, 1900, 2900) + .15 * x; return y * np.minimum(u / .08, 1) * np.clip((1 - u) / .35, 0, 1) * .55
def caws(a, b, k, vol=.3, far=.6): [put(caw(rng.uniform(380, 560), rng.uniform(.24, .42)), rng.uniform(a, b), vol * rng.uniform(.3, 1), rng.uniform(-.9, .9), far) for _ in range(k)]
def wings(d, dense=30, v=1.):      # many wings: soft beats that never fall together
    x = np.zeros(int(d * SR)); L = int(.09 * SR); e = np.sin(np.linspace(0, np.pi, L)) ** 1.6
    for _ in range(int(d * dense)): i = rng.integers(0, max(len(x) - L, 1)); x[i:i + L] += band(noise(.09)[:L], 180, rng.uniform(900, 2600)) * e * rng.uniform(.3, 1)
    return x * np.minimum(np.minimum(tt(d) / .25, (d - tt(d)) / .25), 1) * v * .5
def roar(d=2.4, f=62, v=1.):      # a man's low cry and a great bird's, together
    t = tt(d); u = t / d; g = f * (1 + .55 * np.sin(np.pi * np.minimum(u * 1.3, 1)) - .25 * u) * (1 + .03 * band(noise(d), None, 30) * 8); ph = np.cumsum(g) / SR; x = sum((2 * ((ph * k) % 1) - 1) * a for k, a in ((1, 1), (1.01, .8), (2.02, .6), (3.98, .4))); x = np.tanh(x * 1.4) + band(noise(d), 300, 4200) * .8 * (.6 + .4 * np.sin(2 * np.pi * 31 * t)); y = band(x, 240, 560) + .8 * band(x, 850, 1350) + .5 * band(x, 2200, 3300) + .5 * band(x, 45, 160); return y * np.minimum(u / .06, 1) * np.clip((1 - u) / .5, 0, 1) ** 1.3 * v * .55
def back(x): return x[::-1]
put(fire(LEN), 0, .55, .3); put(wind(LEN, 1.), 0, .9, -.2)
if film[:-1] != '8' or film[-1] == 'c': score(film)
elif film == '8a':
    put(bell(98., 7.), .25, .8, -.2, 1.1); put(strings([D2, D2 * 1.06], 7.2, bright=800), .3, 1.5, 0, .5); caws(.5, 1.2, 7, .5); put(wings(2.6, 34), .5, .8, -.3); caws(1.2, 4.1, 26, .30); put(wings(2.5, 80), 2.0, 1.2, .2); put(whoosh(2.2, 120, 1900, .85), 2.0, .9); put(rise(2.0, 50, 240), 2.2, .9); put(spark(1.1), 3.1, .5)
    put(whoosh(.55, 200, 4200, .9), 4.02, 1.2); h = at(3, .38); put(boom(3.2, 130, 26), h, 1.9, 0, .7); put(crack(1.6), h, 1.1, 0, .6); put(steel(620, 1.6), h + .02, .6, .1, .8); put(crack(1.2, 3000), h + .16, .6, -.4, .6); put(wings(1.1, 60), h + .1, .7); caws(h + .2, h + 1.1, 6, .3)
    put(bell(196., 4., .2), at(4, .74), .7, 0, 1.); put(steel(2300, 1.4), at(4, .74), .25, .1, .9); [put(drum(46), at(4, t), .8, 0, .7) for t in (.1, .9)]; put(rise(.9, 70, 300), at(4, 1.3), .8)
    h = at(5, .42); put(boom(3., 150, 28), h, 1.6, 0, .8); put(roar(2.5), h - .10, 1.7, 0, .9); put(wings(1.6, 90), h, 1.3); put(whoosh(1.0, 160, 2600, .3), h - .1, 1.); caws(h + .1, h + 2.4, 18, .32); put(strings([D2, A2, D3, F3], 3.6, att=.25, bright=2300), h, 2.0, 0, .6); put(voice([D3, F3, A3, D4], 3.6, att=.4), h, 1.7, 0, .9); put(bell(98.), F_['at'], 1.1, 0, 1.); [put(drum(50), h + t, .9, 0, .5) for t in (.0, .9, 1.2, 2.1)]
else:
    put(steel(700, 1.6), 0, .8, .2, .7); put(boom(2., 110, 30), 0, 1.2); put(strings([D2, D2 * 1.06, A2 * .944], 6.4, bright=1100), 0, 1.9, 0, .5); [put(drum(42), t, .9, 0, .7) for t in (.15, .5, 1.1, 1.45, 2.3, 2.65, 3.3, 3.6, 3.85, 4.05, 4.2, 4.32)]; caws(.2, 1.6, 8, .35); put(wings(1.4, 30), 0, .6); put(crack(.9, 3000), .85, .5, -.2)
    for k in range(18): t = at(2, .10 + .06 * k); put(np.sin(2 * np.pi * N(74 + (0, 3, 7, 10, 12)[k % 5]) * tt(1.6)) * np.exp(-tt(1.6) * 3.2) * .5, t, .17, -.8 + .09 * k, 1.1); put(whoosh(.8, 700, 5200, .5), t + .42, .13, -.8 + .09 * k, .6)
    put(voice([D3, A3, D4, F4], 3.4, att=1.6), at(2, .2), 1.6, 0, 1.); put(rise(2.9, 48, 520), at(2, .2), 1.3, 0, .5); put(spark(1.0), at(3, .3), .8); h = at(4, 0); put(back(bell(196., 1.3, .1))[-int(1.3 * SR):], h - 1.3, .8, 0, .5)
    put(boom(3.6, 180, 24), h, 2.2, 0, .8); put(crack(2.), h, 1.5, 0, .7); put(steel(980, 2.6), h, .9, 0, .9); put(fire(LEN - h, 2.), h, .8, -.3); put(wings(1.8, 90), h, 1.2); caws(h + .2, h + 4.6, 24, .3); put(whoosh(1.4, 120, 3200, .2), h, 1.1)
    h = at(5, .3); put(roar(2.8, 54), h, 2.0, 0, .9); put(boom(2.8, 140, 26), h + .1, 1.3, 0, .8); put(strings([D2, A2, D3, F3, Bb3], 4.8, att=.2, bright=3000), at(4, .0), 2.3, 0, .6); put(voice([D3, F3, A3, D4, F4], 4.8, att=.3), at(4, .1), 2.0, 0, .9); put(bell(98.), F_['at'], 1.2, 0, 1.); [put(drum(52), at(4, .9 + .3 * i), .8, 0, .5) for i in range(12)]
t = tt(3.0); ir = np.stack([band(noise(3.0), 120, 4200) * np.exp(-t * 2.2) for _ in range(2)], 1); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); x = bus + .9 * np.stack([fftconvolve(wet[:, k], ir[:, k])[:n] for k in range(2)], 1); x = x - sosfilt(butter(1, 24, fs=SR, output='sos'), x, axis=0); x = np.tanh(x * .95 / max(np.percentile(np.abs(x), 99.7), 1e-3) * .8) * np.minimum((LEN - np.arange(n) / SR) / .8, 1)[:, None] * .92
w = wave.open(tmp + '/t.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close(); print('sound %.2f s, peak %.2f, mean %.3f' % (LEN, np.abs(x).max(), np.sqrt((x ** 2).mean())))
# his name: it comes out of a glow, draws apart slowly, a line opens under it
ts = lambda s: '%d:%02d:%05.2f' % (s // 3600, s // 60 % 60, s % 60); a = F_['at']; b = sum(DUR) - .08; ms = int((b - a) * 1000); Y = 606; line = 'm 0 2 l 440 0 l 880 2 l 440 4'; E = []
def ev(l, a_, s, tags, text): E.append('Dialogue: %d,%s,%s,%s,,0,0,0,,{%s}%s' % (l, ts(a_), ts(b), s, tags, text))
ev(1, a, 'Ten', r'\pos(960,%d)\1c&H%s&\3c&H%s&\bord9\blur16\1a&H40&\3a&H50&\fad(120,320)\fsp10\t(0,%d,\fsp26)' % (Y, F_['col'], F_['col'], ms), F_['name']); ev(2, a, 'Ten', r'\pos(960,%d)\blur7\fscx112\fscy112\fad(90,320)\fsp10\t(0,260,\blur0.6\fscx100\fscy100)\t(0,%d,\fsp26)' % (Y, ms), F_['name'])
ev(2, a + .22, 'Ten', r'\pos(960,%d)\an5\p1\fscx0\fad(100,320)\t(0,420,\fscx100)\1c&H%s&\blur1' % (Y + 74, F_['col']), line); ev(0, a + .10, 'Danh', r'\pos(960,%d)\1a&HFF&\3c&H000000&\3a&H50&\bord26\blur22\fad(300,320)' % (Y + 112), F_['title']); ev(2, a + .40, 'Danh', r'\pos(960,%d)\fad(380,320)\blur0.5' % (Y + 112), F_['title'])
E = E if F_['name'] else []
open(tmp + '/p.ass', 'w', encoding='utf8').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 804\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Ten,Alegreya,150,&H00E4F2FA,&H0,&H90000000,&H90000000,1,0,0,0,100,100,10,0,1,2.5,0,5,0,0,0,1\nStyle: Danh,Alegreya,66,&H00E4F2FA,&H0,&H50000000,&H90000000,1,1,0,0,100,100,3,0,1,2,0,5,0,0,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n' + '\n'.join(E) + '\n')
got = sorted(glob.glob(os.path.join(glob.escape(folder), 'p%s-*.png' % film))); no = [int(os.path.basename(f)[-9:-4]) for f in got]; end = round(sum(DUR) * 24); assert got, 'no pictures'
with open(tmp + '/l.txt', 'w') as f:      # pictures that are missing are shown longer, so a rough cut may have only every n-th
    for i, (g, k) in enumerate(zip(got, no)): f.write("file '%s'\nduration %.5f\n" % (os.path.abspath(g), ((no[i + 1] if i + 1 < len(no) else end) - k) / 24))
    f.write("file '%s'\n" % os.path.abspath(got[-1]))
h = round(W * 804 / 1920 / 2) * 2; chu = os.path.join(here, '..', 'giao-dien', 'chu'); vf = 'fps=24,scale=%d:%d:flags=lanczos,ass=%s/p.ass:fontsdir=%s,tpad=stop_mode=add:stop_duration=0.4:color=black' % (W, h, tmp, os.path.abspath(chu)); ff = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', tmp + '/l.txt', '-i', tmp + '/t.wav', '-vf', vf]
subprocess.run(ff + ['-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
if out.endswith('.mp4') and not A.get('nhap'): subprocess.run(ff + ['-c:v', 'libtheora', '-q:v', '8', '-g', '24', '-pix_fmt', 'yuv420p', '-c:a', 'libvorbis', '-q:a', '5', '-shortest', out[:-4] + '.ogv'], check=True)
print(out, len(got), 'pictures of', end, '%.1f MB' % (os.path.getsize(out) / 1e6))
