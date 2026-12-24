# Names, words and sounds of the other bosses' films. Read twice by ra_mat_ghep.py: first for WHO, then, with its instruments at hand, for score(film).
WHO = {1: ('THE GRAVEWARDEN HART', 'Kẻ cõng nghĩa địa của ngày mai', 'Những nấm mồ đứng dậy', '6AFF29'), 2: ('THE FERRYMAN', 'Kẻ thu khuôn mặt làm tiền đò', 'Những kẻ không trả nổi tiền đò', 'CCD91A'), 3: ('THE STONE KNIGHT', 'Người cuối cùng còn đứng gác', 'Cánh cổng đóng lên lưng người gác', '3A7AFF'),
       4: ('THE DEEP LAKE SERPENT', 'Thứ nằm dưới đáy hồ', 'Mặt hồ sôi lên', '1AFF6B'), 5: ('THE RED ABBOT', 'Người đếm những đứa trẻ', 'Trang cuối viết bằng máu', '2418FF'), 6: ('THE FROST QUEEN', 'Mùa đông không chịu tan', 'Băng vỡ từ bên trong', 'FFD18C'), 7: ('THE THUNDER SMITH', 'Nhịp búa của trời giông', 'Nhát búa cuối giáng lên chính mình', 'FF9E66'),
       9: ('THE ASH DRAGON', 'Ngọn lửa cuối cùng của phương Bắc', 'Tro tàn nhớ lại ngọn lửa', '1550FF'), 10: ('THE NAMELESS KING', 'Người đã dập tắt mặt trời', 'The Quenched Sun', '3A8CFF'), 11: ('THE GATEKEEPER', 'Không ai đi qua mà còn đứng thẳng', 'Cánh cửa đã mở ra từ bên trong', '2458FF')}      # name, words of the first act (those of scripts/entrance.gd), words of the second, glow behind the name (blue, green, red)
FALL = [2.0, 1.8, 2.8, 1.7, 5.0]      # the shots of ra_mat_nga.py, the same for all
def films(here):      # how long the shots are is written over the shots themselves
    out = {}
    for k, (name, one, two, col) in WHO.items():
        src = open('%s/ra_mat_%02d.py' % (here, k), encoding='utf8').read()
        for f, say in (('a', one), ('b', two)): d = [float(x) for x in re.findall(r"^@shot\('%d%s\.\d', ([\d.]+)\)" % (k, f), src, re.M)]; out['%d%s' % (k, f)] = dict(dur=d, name=name, title=say, at=sum(d[:-1]) + 1.15, col=col)
    for k in list(WHO) + [8]: out['%dc' % k] = dict(dur=FALL, name='', title='', at=0., col='FFFFFF')      # he dies: no words over it
    return out
def score(film):
    k, one = int(film[:-1]), film[-1] == 'a'; fade = lambda x, a=.1, b=.4: x * np.minimum(np.minimum(np.arange(len(x)) / (a * SR), (len(x) - np.arange(len(x))) / (b * SR)), 1)
    def water(d, v=1.): t = tt(d); return (band(noise(d), 200, 1600) * (.4 + .3 * np.sin(t * 2.1)) * .30 + band(noise(d), 1600, 5200) * .06) * np.minimum(np.minimum(t, d - t) / .5, 1) * v
    def splash(d=1.8): t = tt(d); return band(noise(d), 180, 6200) * (np.exp(-t * 4.) + .35 * np.exp(-t * 1.4)) * np.minimum(t / .02, 1) + boom(d, 90, 34)[:len(t)] * .5
    def drops(a, b, m, v=.12):
        for _ in range(m): f = rng.uniform(500, 1700); t = tt(.16); put(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / .16)) / SR) * np.exp(-t * 26), rng.uniform(a, b), v * rng.uniform(.3, 1), rng.uniform(-.8, .8), .8)
    def chimes(a, b, m, lo=1500, hi=5200, v=.10): [put(np.sin(2 * np.pi * rng.uniform(lo, hi) * (t := tt(rng.uniform(.4, 1.3)))) * np.exp(-t * rng.uniform(4, 9)), rng.uniform(a, b), v * rng.uniform(.3, 1), rng.uniform(-.9, .9), 1.) for _ in range(m)]
    def shatter(h, v=1.): put(crack(1.5, 14000), h, 1.1 * v, 0, .7); chimes(h, h + 1.4, 60, 1800, 8200, .22 * v)
    def rubble(h, v=1., m=26): [put(band(noise(.12), 90, rng.uniform(500, 1800)) * np.exp(-tt(.12) * 34), h + rng.exponential(.45), v * rng.uniform(.2, .9), rng.uniform(-.8, .8), .5) for _ in range(m)]
    def thunder(h, v=1.): t = tt(3.4); g = np.exp(-t * 1.3) * (.55 + .45 * np.abs(band(noise(3.4), None, 7)) * 60 / 3).clip(0, 1.6); put(crack(1.1, 12000), h, 1.5 * v, rng.uniform(-.3, .3), .7); put(band(noise(3.4), 28, 260) * g * 1.6, h + .02, 1.5 * v, 0, .7); put(spark(.7), h + .03, .9 * v)
    def pages(a, b, m, v=.2): [put(band(noise(.10), 1200, 7000) * np.sin(np.linspace(0, np.pi, int(.10 * SR))) ** 2, rng.uniform(a, b), v * rng.uniform(.3, 1), rng.uniform(-.9, .9), .4) for _ in range(m)]
    def chain(a, b, m, v=.12): [put(steel(rng.uniform(1500, 3600), .30), rng.uniform(a, b), v * rng.uniform(.3, 1), rng.uniform(-.7, .7), .5) for _ in range(m)]
    def rain(d, v=1.): return fade(band(noise(d), 900, 9000) * .11 + band(noise(d), 200, 900) * .06, .6, .6) * v
    def blow(d, v=1.): t = tt(d); return band(noise(d), 60, 2600) * (.7 + .3 * band(noise(d), None, 14) * 12).clip(.2, 1.5) * np.minimum(t / .18, 1) * np.clip((d - t) / .6, 0, 1) * v
    # what each is made of: bed under all, what the first blow is, how he cries
    f, long_, cry = {1: (128, 2.4, 1.2), 2: (74, 2.6, 1.2), 3: (58, 2.4, 1.3), 4: (92, 2.4, 1.3), 5: (104, 2.3, .9), 6: (230, 2.3, .8), 7: (66, 2.3, 1.4), 8: (62, 2.4, 1.3), 9: (44, 2.9, 1.9), 10: (52, 2.7, 1.5), 11: (60, 2.4, 1.3)}[k]
    base = {1: D2, 2: D2 * .944, 3: D2, 4: D2 * .891, 5: D2 * 1.122, 6: D2 * 1.189, 7: D2, 8: D2, 9: D2 * .841, 10: D2 * .944, 11: D2}[k]; key = base / D2; ch = lambda *n: [q * key for q in n]; choir = {6: (700, 1300, 2800), 5: (420, 900, 2300)}.get(k, (600, 1040, 2400))
    {1: lambda: put(wind(LEN, 1.), 0, .9, -.2), 2: lambda: (put(water(LEN), 0, 1.1), put(wind(LEN, .6), 0, .6)), 3: lambda: (put(wind(LEN, .8), 0, .8, .2), put(fire(LEN, .7), 0, .4)), 4: lambda: (put(water(LEN, .9), 0, 1.), drops(0, LEN, 26, .10)), 5: lambda: (put(fire(LEN, .8), 0, .5), put(voice(ch(D3, F3), LEN, att=1.), 0, .9, 0, 1.)), 6: lambda: put(wind(LEN, 1.7 if one else 1.2), 0, 1.2, .1), 7: lambda: (put(fade(rain(LEN) * np.clip(1.25 - tt(LEN)[:len(rain(LEN))] / 9., .25, 1) if film[-1] == 'c' else rain(LEN)), 0, 1.), put(wind(LEN, .9), 0, .8)), 8: lambda: put(wind(LEN, 1.), 0, .9), 9: lambda: (put(fire(LEN, 1.6), 0, .9), put(band(noise(LEN), 24, 90) * .5, 0, .8)), 10: lambda: (put(wind(LEN, .6), 0, .7), put(fire(LEN, .8), 0, .5)), 11: lambda: (put(wind(LEN, .9), 0, .9), put(fire(LEN, .7), 0, .5, -.4))}[k]()
    hero = at(5, 0)
    if film[-1] == 'c':      # his death
        s2, s3, s4, f5 = at(2, 0), at(3, 0), at(4, 0), at(5, 0); down = f5 + (2.1 if k == 8 else 1.55); f4 = f5
        put(strings(ch(D2, D2 * 1.06, A2), s4 + .2, att=.3, bright=1300), 0, 1.6, 0, .6); put(rise(s4 - s3, 40, 120), s3, .5)
        for i, h in enumerate((0., .70, 1.32)): put(boom(1.8, 170, 34), h, 1.5, 0, .6); put(crack(1.1), h, .9, rng.uniform(-.3, .3), .5); put(steel(rng.uniform(800, 1500), 1.6), h, .5, rng.uniform(-.4, .4), .8); put(roar(.62, f * (1.12 - .05 * i)), h + .05, 1.1 * cry, 0, .7)
        put(roar(1.6, f * 1.18), s2 + .05, 1.25 * cry, 0, .6); [put(spark(.5), s2 + x, .3) for x in (.05, .62, 1.15)]
        for h, v in ((s3 + .33, 1.2), (s3 + 1.84, 1.5)): put(boom(2.4, 110, 26), h, v, 0, .7); rubble(h, .35, 12)
        put(roar(.9, f * .82), s3 + .45, .8 * cry, 0, .6); put(roar(1.1, f * .95), s3 + .85, 1.1 * cry, 0, .7); put(roar(.7, f * .72), s3 + 1.95, .8 * cry, 0, .7)
        put(roar(long_ + .2, f * 1.05), s4 + .05, 1.8 * cry, 0, 1.); put(rise(1.35, 90, 900), s4, .9, 0, .5); put(boom(2.6, 160, 26), s4 + 1.35, 1.2, 0, .8)
        put(roar(1.7, f * .62), f5 + .1, 1.0 * cry, 0, .9); put(boom(3., 100, 24), down, 1.7, 0, .8)
        {1: lambda: (chain(f4, f5, 30, .10), rubble(down, .5, 14)), 2: lambda: (put(splash(3.), down, 1.8, 0, .7), drops(down + .5, LEN - .5, 40, .14)), 3: lambda: (rubble(f4, .7, 20), rubble(down, 1.3, 60)), 4: lambda: (put(splash(3.), down, 2.2, 0, .7), drops(down + .5, LEN - .5, 60, .14)), 5: lambda: (pages(f4, f5, 80, .3), put(bell(131., 7.), down, .9, 0, 1.2)), 6: lambda: (shatter(f4, .8), shatter(down, 1.), chimes(f5, LEN - 1, 26, 2200, 6200, .10)), 7: lambda: (put(spark(1.8), f4, 1.1), thunder(f4 + .5, .8), put(steel(330, 2.6), down, .9, .2, .9)), 8: lambda: (caws(down, f5 + 2., 44, .42), put(wings(3.2, 110), down, 1.8)), 9: lambda: (put(blow(1.5, .8), f4, 1.), rubble(down, 1.3, 60)), 10: lambda: (put(steel(210, 3.), down, 1.1, 0, .9), chimes(f4, f5, 30, 900, 3000, .10)), 11: lambda: (chain(f4, down + .8, 70, .18), rubble(down, .9, 40), put(steel(150, 3.), down + .1, .9, 0, .9))}[k]()
        for h, v in ((f5 + 2.55, .5), (f5 + 3.25, .32)): put(roar(.8, f * .55), h, v * cry, 0, .8); put(band(noise(.9), 180, 900) * np.sin(np.pi * tt(.9) / .9) ** 2, h, .5 * v, 0, .5)      # breath
        [put(drum(44), h, v, 0, .5) for h, v in ((f5 + .4, .8), (f5 + 1.1, .7), (f5 + 1.95, .55), (f5 + 2.95, .4), (f5 + 4.05, .25))]; put(bell(98. * key, 6.), f5 + 3.7, .45, 0, 1.1); return
    if one:
        put(bell(98. * key, 7.), .2, .75, -.2, 1.1); put(strings(ch(D2, D2 * 1.06), hero, bright=800), .3, 1.4, 0, .5); s2, s3, s4 = at(2, 0), at(3, 0), at(4, 0)
        def land(h, v=1.): put(boom(3.2, 130, 26), h, 1.8 * v, 0, .7); put(crack(1.6), h, 1. * v, 0, .6)
        if k == 1: chain(.8, s3, 20, .10); [put(bell(rng.uniform(500, 900), 2., .1), t, .10, rng.uniform(-.6, .6), 1.) for t in (.9, 1.6, 2.4, 3.1, 3.8, 5.8, 6.4)]; [put(drum(46), s3 + t, .9, 0, .7) for t in (.15, .85)]; put(rise(2.2, 60, 260), s2, .6)
        if k == 2: put(rise(2.0, 40, 170), .3, .9); drops(.4, s2, 40, .16); put(whoosh(.6, 100, 1400, .9), s2 - .5, .8); put(splash(2.4), s2 + .10, 2.0, 0, .6); land(s2 + .12, .6); drops(s2 + .6, hero, 34, .10); put(steel(190, 2.2), s3 + .3, .35, .2, .9)
        if k == 3: [put(whoosh(.22, 400, 3000, .3), .8 + .16 * i, .30, -.8 + .2 * i, .6) for i in range(9)]; rubble(s2, .5, 40); put(rise(1.6, 45, 200), s2, 1.); land(s3 + .22, 1.1); rubble(s3 + .25, 1.1, 50); put(steel(520, 2.), s3 + .5, .6, .2, .8)
        if k == 4: put(water(2.3, 1.6), 0, .8, -.6); put(rise(1.5, 36, 150), 1.2, 1.); drops(s2, s3, 60, .20); put(splash(2.8), s3, 2.2, 0, .6); land(s3, .8); put(blow(1.1, .4), s4 + .2, .8)
        if k == 5: [put(bell(131., 6.), t, .75, 0, 1.2) for t in (s2 + .1, s3 + .28)]; pages(.6, hero, 60, .22); put(voice(ch(D3, F3, A3, D4), 5., att=1.2), s2 - .4, 1.3, 0, 1., ); land(s3 + .27, .6)
        if k == 6: put(whoosh(1.0, 300, 4200, .9), s2 - .6, .8); put(back(bell(784., 1.2, .1)), max(s2 - .85, 0), .5); chimes(s2 + .35, s3, 30, 2200, 6200, .12); land(s3 + .2, .7); shatter(s3 + .22, .7); chimes(s4, hero, 14, 1800, 4200, .08); put(blow(1.2, .16), s4 + .4, .7)
        if k == 7: thunder(.45, .5); thunder(1.10, .7); thunder(1.72, .9); thunder(s2 + .15, 1.5); land(s2 + .16, 1.); put(steel(330, 2.4), s2 + .9, .7, .2, .9); [put(steel(420, 1.2), s3 + t, .5, 0, .8) for t in (.0, .55, 1.1)]; put(spark(3.), s3, .7); thunder(s3 + .7, .5)
        if k == 9: put(whoosh(2.0, 60, 900, .55), .5, 1.6); [put(whoosh(.55, 60, 700, .5), t, 1.2, p, .5) for t, p in ((.7, -.5), (1.25, 0), (1.8, .5))]; put(whoosh(.5, 120, 2600, .95), s2 - .06, 1.4); land(s2 + .42, 1.5); rubble(s2 + .45, 1.2, 60); put(roar(1.3, 34), s3 + .1, .8, 0, .6); put(blow(1.2, .3), s4 + .2, .7)
        if k == 10: put(rise(2.4, 200, 60), .3, .8); put(back(bell(98., 2.4))[-int(2.4 * SR):], .0, .9, 0, .8); put(whoosh(.5, 200, 1800, .3), 1.75, .7); put(strings(ch(D2, D2 * 1.06, A2 * .944), 6., bright=600), 1.8, 2., 0, .5); [put(drum(40), s2 + t, 1.1, 0, .8) for t in (.0, .9, 1.8, 2.7)]; [put(steel(260, 1.4), s2 + t, .28, .2, .8) for t in (.9, 2.7)]; put(voice(ch(D3, F3), 5., att=1.5), s2, 1.2, 0, 1.)
        if k == 11: [put(whoosh(.2, 400, 3000, .3), .25 + .18 * i, .25, .5 * (-1) ** i, .6) for i in range(9)]; [put(steel(700 + 160 * i, .6), s2 + .15 + .26 * i, .5, -.2, .6) for i in range(4)]; chain(s2, s3, 16, .12); put(steel(170, 2.6), s3 + .2, 1., -.3, .9); put(fade(band(np.sign(np.sin(2 * np.pi * np.cumsum(70 + 40 * np.sin(tt(1.2) * 5)) / SR)), 200, 1500), .1, .3), s3 + .22, .35, -.3, .7); land(s3 + .35, .6); put(blow(1.6, .5), s3 + .35, 1., -.4)
        put(bell(196. * key, 4., .2), s4 + .6, .55, 0, 1.); put(rise(1.0, 70, 300), hero - 1.0, .8); h = hero + .40
        if k == 9: put(blow(2.2, 1.3), hero + .55, 1.5, 0, .5)
        if k == 7: [thunder(hero + t, .8) for t in (.4, 1.15, 2.)]
        if k in (2, 4): put(splash(2.), h, 1., 0, .6)
        if k == 6: shatter(h, .5)
        if k == 5: put(bell(131., 6.), h, .8, 0, 1.2); pages(h, h + 2.4, 50, .25)
        if k == 11: chain(h, h + 1.6, 40, .14)
        if k == 3: rubble(h, .8, 36); put(steel(760, 2.2), h, .5, .1, .9)
        put(boom(3., 150, 28), h, 1.4, 0, .8); put(roar(long_, f), h - .10, 1.4 * cry, 0, .9); put(strings(ch(D2, A2, D3, F3), 3.4, att=.25, bright=2300), h, 1.9, 0, .6); put(voice(ch(D3, F3, A3, D4), 3.4, vow=choir, att=.4), h, 1.6, 0, .9); put(bell(98. * key), F_['at'], 1.1, 0, 1.); [put(drum(50), h + t, .9, 0, .5) for t in (.0, .9, 1.2, 2.1)]
    else:
        s2, s3, burst = at(2, 0), at(3, 0), at(4, 0); put(steel(700, 1.6), 0, .7, .2, .7); put(boom(2., 110, 30), 0, 1.2); put(roar(1.0, f * .9), .02, .5 * cry, 0, .7); put(strings(ch(D2, D2 * 1.06, A2 * .944), burst + .4, bright=1100), 0, 1.8, 0, .5); q = np.cumsum(np.linspace(.42, .11, 22)); [put(drum(42), t, .85, 0, .6) for t in q[q < burst - .1]]
        put(voice(ch(D3, A3, D4, F4), burst - s2 + .5, vow=choir, att=1.4), s2, 1.5, 0, 1.); put(rise(burst - s2, 48, 520), s2, 1.3, 0, .5); put(back(bell(196. * key, 1.3, .1))[-int(1.3 * SR):], burst - 1.3, .8, 0, .5)
        if k == 1: chain(.2, burst, 30, .14); rubble(s2, .7, 30)
        if k == 2: put(splash(1.6), .75, 1., 0, .6); put(water(burst - s2, 2.4), s2, 1.4); drops(s2, burst, 40, .14)
        if k == 3: [(put(steel(rng.uniform(140, 230), 1.6), s2 + .39 + .085 * i, .6, rng.uniform(-.7, .7), .8), put(boom(.8, 90, 34), s2 + .39 + .085 * i, .5)) for i in range(14)]; rubble(s2, .7, 40)
        if k == 4: put(water(burst - s2, 2.), s2, 1.3); drops(.6, burst, 120, .20); put(fade(band(noise(burst - s2), 3000, 9000) * .3), s2, .7)
        if k == 5: pages(.1, burst, 70, .22); [put(bell(131., 3.), t, .55, 0, 1.2) for t in np.arange(.3, burst, .62)]; put(water(burst - s2, 1.), s2, .7)
        if k == 6: chimes(s2, burst, 90, 1800, 7000, .13); [put(crack(.35, 9000), t, rng.uniform(.2, .6), rng.uniform(-.6, .6), .6) for t in s3 + np.sort(rng.random(12)) ** .5 * 1.15]
        if k == 7: [put(steel(rng.uniform(900, 2200), .9), s2 + t, .3, rng.uniform(-.8, .8), .7) for t in np.linspace(.1, 1.6, 12)]; put(spark(burst - s2), s2, 1.2); thunder(s2 + .5, .6); thunder(s2 + 1.2, .8)
        if k == 9: rubble(.7, .8, 30); [put(blow(1.2, .5), s2 + .2 + .2 * i, .6, (-1) ** i * .6, .5) for i in range(6)]
        if k == 10: put(steel(210, 2.6), .8, .8, 0, .9); chimes(s2, burst, 40, 900, 3000, .10); put(blow(burst - s2, .5), s2, .8)
        if k == 11: chain(s2, burst, 90, .18); rubble(.05, .5, 20); [put(boom(.6, 100, 40), s3 + t, .7) for t in (.1, .4, .62, .8)]
        h = burst; put(boom(3.6, 180, 24), h, 2.1, 0, .8); put(crack(2.), h, 1.4, 0, .7); put(steel(980, 2.6), h, .6, 0, .9); put(whoosh(1.4, 120, 3200, .2), h, 1.1)
        {1: lambda: rubble(h, 1., 40), 2: lambda: put(splash(3.), h, 2., 0, .6), 3: lambda: rubble(h, 1.2, 60), 4: lambda: put(splash(3.), h, 2., 0, .6), 5: lambda: (pages(h, h + 2.4, 60, .3), put(bell(131., 7.), h, .9, 0, 1.2)), 6: lambda: shatter(h, 1.4), 7: lambda: thunder(h, 1.6), 9: lambda: (rubble(h, 1.2, 60), put(blow(2.4, 1.2), h, 1.4)), 10: lambda: put(blow(2.6, 1.), h, 1.3), 11: lambda: (rubble(h, 1., 50), put(blow(2.2, .9), h, 1.2))}[k]()
        if k in (3, 9, 10, 11): put(fire(LEN - h, 2.2), h, .9, -.3)
        if k == 7: [thunder(hero + t, .8) for t in (.5, 1.05, 1.35, 1.9, 2.4)]
        if k == 9: put(blow(2.2, 1.5), hero + .5, 1.6, 0, .5)
        h = hero + .42; put(roar(long_ + .3, f * .88), h, 1.7 * cry, 0, .9); put(boom(2.8, 140, 26), h + .1, 1.3, 0, .8); L = LEN - burst - .1; put(strings(ch(D2, A2, D3, F3, Bb3), L, att=.2, bright=3000), burst, 2.2, 0, .6); put(voice(ch(D3, F3, A3, D4, F4), L, vow=choir, att=.3), burst + .1, 1.9, 0, .9); put(bell(98. * key), F_['at'], 1.2, 0, 1.); [put(drum(52), burst + .9 + .3 * i, .8, 0, .5) for i in range(12)]
