"""The sound of the opening films, made from numbers alone (no samples), and the words under the picture.
python tieng.py FILM OUT.wav OUT.ass        needs numpy and scipy. The times are those of the shots in dung.py."""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; film, out, ass = sys.argv[1:4]; rng = np.random.default_rng(int(film))
DUR = {'1': [7.0, 4.2, 6.0, 5.2, 3.8, 5.4, 4.4], '2': [3.4, 3.6, 7.6, 4.6, 3.0, 5.6, 4.2, 7.2, 3.8], '3': [9.5, 6.0, 5.0, 6.5]}[film]; T0 = np.r_[0, np.cumsum(DUR)]; TAIL = 1.5; LEN = T0[-1] + TAIL; n = int(LEN * SR); bus = np.zeros((n, 2)); wet = np.zeros((n, 2)); at = lambda s, t: T0[s - 1] + t
def band(x, lo=None, hi=None, o=2): x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x) if lo else x; return sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x) if hi else x
def noise(d): return rng.normal(size=int(d * SR))
def tt(d): return np.arange(int(d * SR)) / SR
def put(x, t, vol=1., pan=0., room=.3):
    i = int(t * SR); j = 0
    if i < 0: j = -i; i = 0
    x = x[j:j + max(n - i, 0)]; g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414; bus[i:i + len(x)] += x[:, None] * g * vol; wet[i:i + len(x)] += x[:, None] * g[::-1] * vol * room
def bell(f=98., d=9., hard=1.):      # hum, prime, tierce, quint, nominal and what lies above; every partial a pair that beats
    t = tt(d); x = 0.
    for k, a, z in ((.5, .55, 1.), (1., .8, .75), (1.183, .75, .62), (1.506, .35, .45), (2., 1., .40), (2.514, .4, .26), (2.662, .3, .22), (3.011, .35, .17), (4.166, .25, .10), (5.433, .18, .07), (6.796, .12, .05), (8.215, .08, .035)):
        for s in (-1, 1): x = x + a * .5 * np.sin(2 * np.pi * f * k * (1 + s * .0011 / k ** .5) * t + rng.uniform(0, 6)) * np.exp(-t / (d * z * .42))
    return (x + hard * band(noise(d), 900, 5200) * np.exp(-t * 60) * .5) * np.minimum(t * 700, 1) * .32
def boom(d=2.6, f0=120., f1=30.): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 14)) / SR) * np.exp(-t * 2.1) + band(noise(d), 40, 420) * np.exp(-t * 5) * 1.6
def crack(d=1.3, hi=9000): t = tt(d); return band(noise(d), 500, hi) * (np.exp(-t * 26) + .28 * np.exp(-t * 5))
def steel(f=1900., d=1.8): t = tt(d); return sum(a * np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6)) * np.exp(-t * z) for k, a, z in ((1, 1, 3.), (1.47, .8, 4.), (2.09, .7, 5.5), (2.56, .6, 7), (3.39, .4, 9), (4.1, .3, 12))) * .22 + band(noise(d), 2500) * np.exp(-t * 45) * .5
def whoosh(d=1.2, lo=200, hi=2600, peak=.6): t = tt(d); u = t / d; env = np.where(u < peak, (u / peak) ** 2.2, ((1 - u) / (1 - peak)) ** 1.5); a, b = band(noise(d), lo, hi * .4), band(noise(d), lo * 2.5, hi); return (a * (1 - env) + b * env) * env
def wind(d, v=1.): t = tt(d); x = noise(d); g = .5 + .3 * np.sin(t * .7 + 1) + .2 * np.sin(t * 1.9); y = band(x, 120, 700) * g + band(noise(d), 700, 1500) * np.maximum(g - .55, 0) * .8; e = np.minimum(np.minimum(t / 1.2, (d - t) / 1.2), 1); return y * e * v * .35
def sea(d, every=6., v=1.):
    t = tt(d); x = band(noise(d), 60, 480) * .5; w = 0.
    for k in np.arange(-1, d / every + 1): u = (t - k * every - rng.uniform(-.7, .7)) / every; e = np.where((u > 0) & (u < 1), np.minimum(u / .28, 1) ** 2 * np.clip(1 - u, 0, 1) ** 1.6, 0); w = w + band(noise(d), 300, 5200) * e * 1.5 + band(noise(d), 50, 260) * e
    e = np.minimum(np.minimum(t / 1.5, (d - t) / 1.2), 1); return (x * .5 + w * .5) * e * v * .32
def fire(d, v=1.): t = tt(d); x = band(noise(d), 80, 600) * .16; p = (rng.random(len(t)) < 5 / SR) * rng.uniform(.3, 1, len(t)); c = fftconvolve(p, band(noise(.012), 900, 5200) * np.exp(-tt(.012) * 420), 'full')[:len(t)]; e = np.minimum(np.minimum(t, d - t) / .8, 1); return (x + c * .45) * e * v * .5
def spark(d, v=1.): t = tt(d); g = np.maximum(np.sin(t * 61 + 5 * np.sin(t * 17)), 0) ** 3; return band(np.sign(np.sin(2 * np.pi * 97 * t)) * .4 + noise(d), 900, 7000) * g * np.minimum(np.minimum(t, d - t) / .15, 1) * v * .25
def voice(notes, d, v=1., vow=(600, 1040, 2400), att=1.6):      # a choir without words
    t = tt(d); x = 0.
    for f in notes:
        for s in range(5): y = f * (1 + rng.normal(0, .0035)) ; ph = 2 * np.pi * np.cumsum(y * (1 + .0045 * np.sin(2 * np.pi * rng.uniform(4.6, 5.6) * t + rng.uniform(0, 6)))) / SR; x = x + sum(np.sin(ph * k + rng.uniform(0, 6)) / k ** 1.15 for k in range(1, 14) if f * k < 5000)
    y = sum(sosfilt(butter(1, (f * .86, f * 1.16), 'band', fs=SR, output='sos'), x) * a for f, a in zip(vow, (1., .55, .22))) + x * .05; e = np.minimum(t / att, 1) * np.minimum((d - t) / 1.8, 1); return y * np.maximum(e, 0) * v * .05 / len(notes) ** .5
def strings(notes, d, v=1., att=1.2, bright=1700):
    t = tt(d); x = 0.
    for f in notes:
        for s in range(4): x = x + 2 * ((f * (1 + rng.normal(0, .003)) * t + rng.random()) % 1) - 1
    e = np.minimum(t / att, 1) * np.minimum((d - t) / 1.5, 1); return band(x, 50, bright) * np.maximum(e, 0) * v * .035 / len(notes) ** .5
def drum(f=52.): t = tt(1.1); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.exp(-t * 30))) / SR) * np.exp(-t * 4.5) + band(noise(1.1), 60, 900) * np.exp(-t * 28) * .5
def rise(d, f0=60, f1=420): t = tt(d); u = t / d; ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (u ** 1.6)) / SR; return (np.sin(ph) + .5 * np.sin(ph * 1.51) + band(noise(d), 300, 3500) * .5) * u ** 2.4 * .5
N = lambda m: 440 * 2 ** ((m - 69) / 12); D2, A2, D3, F3, A3, Bb3, C4, D4, E4, F4, A4 = (N(m) for m in (38, 45, 50, 53, 57, 58, 60, 62, 64, 65, 69))
SAY = []
def say(s, a, b, who, text): SAY.append((at(s, a), at(s, b), who, text))

if film == '1':
    put(sea(8.5, 5.), 0, 1.1); put(wind(LEN), 0, .9, -.2); put(bell(98.), at(1, 3.4), 1.3, 0, .9); put(strings([D2, A2, D3], 12), .5, 1.2, 0, .5); put(voice([D3, A3], 9), 2.8, 1.3, 0, .8)
    put(bell(98., 6.), at(2, 1.7), .35, .3, .9); put(fire(sum(DUR[2:])), at(3, 0), .6, .4)
    put(whoosh(1.6, 150, 1600, .8), at(3, .1), .5); put(voice([D3, F3, A3, D4], 7.5), at(3, .3), 1.3, 0, .8)
    for i, (t, f) in enumerate(((2.75, 1500), (3.0, 1720), (3.3, 1350), (3.5, 1900), (3.75, 1600), (4.0, 2100), (4.35, 1800))): put(whoosh(.6, 500, 5000, .85), at(3, t - .5), .28, (-1) ** i * .6); put(steel(f, 1.2), at(3, t), .42, (-1) ** i * .4, .5)
    put(boom(2.8), at(3, 4.6), .9, 0, .6); put(bell(196., 5., .3), at(3, 4.6), .5, 0, .8)
    put(strings([D2, D2 * 1.06, A2 * .944], 15.2, bright=700), at(4, 0), 1.9, 0, .5)
    for t in (0.6, 2.2, 3.8): put(drum(44), at(4, t), .9, 0, .7)
    put(spark(2.3), at(5, 1.5), .7, -.3); put(rise(1.4, 200, 900), at(5, .4), .3); put(voice([D4, A4], 3.6, att=.8), at(5, 1.2), .8, 0, .8)
    put(rise(3.4, 40, 160), at(6, 0), 1.0, 0, .5); put(boom(3.4, 90, 26), at(6, 2.4), 1.2, 0, .7); put(spark(2.4), at(6, 2.9), .7, .3); put(wind(5.4, 1.8), at(6, 0), .9)
    for k in range(12): put(drum(58 if k % 3 else 46), at(7, .15 + k * .235), .55 + .05 * k, .2 * (-1) ** k, .4)
    put(strings([D2, D3, F3, Bb3], 3.6, att=.3, bright=2600), at(7, 0), 2.2, 0, .5); put(whoosh(1.0, 200, 4200, .9), at(7, 2.1), 1.); put(boom(3., 160, 28), at(7, 3.0), 1.7, 0, .8); put(crack(), at(7, 3.0), 1.1, 0, .6); put(steel(1500, 2.6), at(7, 3.0), 1.2, 0, .8); put(bell(98.), at(7, 3.1), 1.3, 0, 1.)
    say(4, .7, 4.6, 'VUA KHÔNG TÊN', 'Mười năm. Ngươi đến muộn quá, Người Giữ Cổng.'); say(5, .7, 2.6, 'CAI', 'Thả Elen ra.'); say(6, .8, 3.6, 'VUA KHÔNG TÊN', 'Ta chưa từng khóa con bé.')
elif film == '2':
    put(bell(98., 10.), .15, 1.3, 0, 1.); put(wind(LEN), 0, .8); put(crack(.4, 2600), at(1, 1.5), .5, .1, .5); put(voice([D3, A3], 4.), 0, 1.0, 0, .8); put(fire(sum(DUR[1:6])), at(2, 0), .5, .4)
    for k in range(6): put(drum(56), at(2, .1 + k * .23), .7, 0, .4)
    put(whoosh(1.1, 250, 5000, .92), at(2, .5), 1.); put(steel(2300, 3.), at(2, 1.5), 1.2, 0, 1.); put(boom(2.6, 150, 32), at(2, 1.5), 1.3, 0, .7); put(crack(.8), at(2, 1.5), .7)
    put(strings([D2, D2 * 1.06, A2 * .944], 15.4, bright=620), at(3, 0), 2.0, 0, .5); put(spark(7.6), at(3, 0), .16)
    for t in (.9, 4.4): put(drum(42), at(3, t), .8, 0, .8)
    x = rise(2.8, 90, 900)[::-1]; put(x, at(4, .4), .8, 0, .6); put(spark(1.6), at(4, .4), .4); put(voice([A3, D4], 4.4, att=1.), at(4, .4), .9, 0, .9); put(strings([D3, F3, A3], 4.6, bright=1100), at(4, 1.8), 1.2, 0, .6)
    put(drum(40), at(5, .1), 1., 0, .8); put(rise(1.4, 50, 700), at(6, 0), 1.4, 0, .5); put(spark(1.4), at(6, 0), .9)
    for k, t in enumerate((1.35, 1.70, 2.10, 2.55)): put(boom(2.6 if k else 3.6, 170 - 20 * k, 28), at(6, t), 1.6 if not k else .9, 0, .8); put(steel(1200 + 330 * k, 2.4), at(6, t), .95, (-1) ** k * .5, .9); put(crack(1.2), at(6, t), .9, (-1) ** k * .4, .6)
    for k in range(26): put(steel(rng.uniform(1800, 5200), .8), at(6, 1.5 + rng.gamma(2., .6)), rng.uniform(.06, .22), rng.uniform(-.9, .9), .8)
    put(voice([D3, F3, A3, D4, F4], 12.5, att=1.), at(6, 2.2), 1.9, 0, .9); put(strings([D2, A2, D3, F3], 12.5, bright=1500), at(6, 2.2), 1.6, 0, .6); put(sea(12, 5.), at(7, 0), .7)
    for k in range(9): put(whoosh(1.6, 300, 3800, .35), at(7, .12 * k), .34, -.9 + k * .22, .7); put(bell(392 * 2 ** (k / 12.), 2.4, .2), at(7, 2.9 + .12 * k), .10, -.9 + k * .22, .9)
    put(wind(7.2, 2.4), at(8, 0), 1.1); put(rise(6.9, 60, 260)[::1] * .6, at(8, .2), .6); put(boom(3.2, 110, 24), at(9, .25), 1.7, 0, .6); s = noise(3.); put(band(s, 200, 7000) * np.exp(-tt(3.) * 2.0), at(9, .25), .9, 0, .5); put(band(noise(4.6), 40, 210) * np.minimum(tt(4.6) * 1.2, 1) * np.maximum(1 - tt(4.6) / 4.6, 0), at(9, .8), 1.0)
    say(1, 1.7, 3.2, 'ELEN', '…chín…'); say(3, .5, 3.2, 'VUA KHÔNG TÊN', 'Haha, cây thương của ngươi tốt thật đấy.'); say(3, 3.5, 7.2, 'VUA KHÔNG TÊN', 'Nhưng tiếc thay, nó là do ta tạo ra.'); say(4, 2.4, 4.4, 'CAI', 'Đây là thương của cha ta.'); say(5, .7, 2.7, 'VUA KHÔNG TÊN', 'Cái cán thì phải.'); say(8, .8, 3.0, 'VUA KHÔNG TÊN', 'Ghế thứ mười vẫn trống.'); say(8, 3.3, 6.6, 'VUA KHÔNG TÊN', 'Khi nào nhớ ra mình là ai, hãy quay lại.')
else:
    put(sea(LEN, 6.5), 0, 1.3, -.1); put(band(bell(98., 10.), None, 520), at(1, 1.6), .6, -.3, 1.4); put(wind(LEN - 5, .5), 5, .7); put(whoosh(1.4, 300, 2400, .7), at(1, 5.9), .25)
    def gull(f=1300, d=.55): t = tt(d); u = t / d; return np.sin(2 * np.pi * np.cumsum(f * (1 + .45 * np.sin(np.pi * u) - .3 * u)) / SR) * np.sin(np.pi * u) ** .7 * .5
    for t, p in ((8.2, .5), (8.9, .55), (9.7, .6), (15.4, -.6), (16.2, -.55), (22.6, .3), (23.3, .35), (24.0, .4)): put(gull(1250 + 60 * p) + .3 * gull(2550, .5 + .05)[:int(.55 * SR)], t, .10, p, 1.1)
    put(strings([N(50), N(57), N(66)], 9, att=3., bright=1300), at(1, 6.3), .9, 0, .7); put(strings([N(55), N(59), N(62), N(66)], 9, att=2.5, bright=1500), at(2, 4.6), .9, 0, .7); put(voice([N(62), N(66), N(69)], 9.5, att=3.), at(3, 2.5), .9, 0, .9)
    for i, m in enumerate((74, 78, 81, 78, 74, 71, 74, 69)): t = tt(3.); put(np.sin(2 * np.pi * N(m) * t) * np.exp(-t * 2.4) * .4 + np.sin(4 * np.pi * N(m) * t) * np.exp(-t * 4) * .12, at(2, .3 + i * 1.05), .22, -.2 + .05 * i, .9)
    say(1, .5, 3.6, '', 'Ba ngày sau'); say(1, 3.9, 5.2, 'MARI', '…tám… chín…'); say(1, 6.9, 9.3, 'MARI', 'Mười. Này, anh gì ơi! Dậy đi!'); say(2, 1.4, 4.6, 'MARI', 'Lạ thật. Trước giờ em toàn đếm đến chín thôi.'); say(3, 1.4, 4.2, 'MARI', 'Bà ơi! Anh ấy thở rồi!')
# ------------------------------------------------ the hall: early steps, a long dark tail
t = tt(3.4); ir = np.stack([band(noise(3.4), 120, 4200) * np.exp(-t * 1.9) for _ in range(2)], 1); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); room = np.stack([fftconvolve(wet[:, k], ir[:, k])[:n] for k in range(2)], 1); x = bus + room * .9; x = x - sosfilt(butter(1, 24, fs=SR, output='sos'), x, axis=0); e = np.minimum((LEN - np.arange(n) / SR) / TAIL, 1)[:, None]; x = np.tanh(x * .95 / max(np.percentile(np.abs(x), 99.7), 1e-3) * .8) * e * .92
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close(); print(out, round(LEN, 2), 's, peak', round(np.abs(x).max(), 2), 'mean', round(float(np.sqrt((x ** 2).mean())), 3))
ts = lambda s: '%d:%02d:%05.2f' % (s // 3600, s // 60 % 60, s % 60)
with open(ass, 'w', encoding='utf8') as f:
    f.write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Loi,Liberation Serif,46,&H00E6EEF2,&H0,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,2,0,2,120,120,38,1\nStyle: Giua,Liberation Serif,72,&H00D8E2EA,&H0,&H00000000,&H80000000,0,0,0,0,100,100,6,0,1,0,0,5,120,120,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    for a, b, who, s in SAY: f.write('Dialogue: 0,%s,%s,%s,,0,0,0,,{\\fad(220,260)}%s%s\n' % (ts(a), ts(b), 'Loi' if who else 'Giua', '{\\fs28\\c&H5FB4D8&}%s   {\\r}' % who if who else '', s))
