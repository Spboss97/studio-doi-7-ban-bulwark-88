"""A human skull with its sutures, eye sockets, arches and teeth, in the head's own measure; for every body of bones. Called through skull() of beasts_men.py."""
from beasts import *
import clans

mix = lambda a, b, t: a * (1 - t) + b * t


def teeth(y, row, up_, rad=(.0315, .036), z0=.0455, gone=(), col=(1, 1, 1), slot=6):
    """One row of teeth on the arch of a jaw: broad cutters, pointed eye-teeth, blunt grinders."""
    W = (.0078, .0064, .0076, .0066, .0070, .0092, .0090) if up_ else (.0056, .0060, .0068, .0068, .0072, .0094, .0090); H_ = (.0158, .0144, .0168, .0142, .0134, .0128, .0120) if up_ else (.0118, .0122, .0136, .0122, .0116, .0112, .0106); T = []; g = np.random.default_rng(5 + up_)
    for s in (1, -1):
        a = 0.
        for i, (w, h) in enumerate(zip(W, H_)):
            r = np.hypot(rad[0] * np.cos(a), rad[1] * np.sin(a)); da = w / r; m = a + da / 2; a += da
            if (s * (i + 1)) in gone: continue
            x, z = np.sin(m) * rad[0] * s, z0 + np.cos(m) * rad[1]; sg = -1 if up_ else 1; t = .5 if i < 3 else 1.
            y_ = np.array([-.004, 0, .35 * h, .75 * h, h]); wd = np.array([.60, .74, .96, 1., .30 if i == 2 else .86 if i < 3 else .80]) * w * .49; dp = np.array([.62, .70, .72, .55 * t + .20, .22 * t + .12]) * (.0072 + .0022 * (i > 3)) * .62
            q = tube(np.stack([0 * y_, sg * y_, 0 * y_], 1), np.stack([wd, dp], 1), 7, ref=np.tile(A(1, 0, 0), (5, 1)), stuff=BONE, slot=slot, col=np.asarray(col, float) * g.uniform(.86, 1.08)); q.n = normals(q.v, q.f); q.n = -q.n if (q.n * (q.v - q.v.mean(0))).sum() < 0 else q.n; q.col = q.col * (.62 + .38 * smooth(0, .35, np.abs(q.v[:, 1]) / h))[:, None]; T.append(wind(q).map(rot((0, 1, 0), s * m) @ rot((0, 0, 1), g.normal() * .05), A(x, y, z)))
    return join(T)


def so(h, gape=0., slot=6, col=(1, 1, 1), tris=5200, crack=0, gone=(4, -5, 14, -12)):
    col = np.asarray(col, float); c = Clay((-.11, .00, -.16), (.11, .27, .13), .0029)
    c.ball((0, .166, -.034), (.0735, .0745, .0930), 0); c.ball((0, .172, .030), (.0590, .0540, .0520), .035); c.ball((.030, .188, -.055), (.044, .048, .055), .03, sym=True); c.ball((0, .118, -.070), (.052, .040, .046), .03); c.cone((0, .110, -.020), (0, .088, .020), .040, .026, .03)
    c.ball((.077, .150, .034), (.017, .036, .034), .018, '-', sym=True)      # the hollow of the temple
    c.path([(-.056, .137, .058), (-.036, .1445, .078), (-.014, .1415, .0845), (0, .1415, .083), (.014, .1415, .0845), (.036, .1445, .078), (.056, .137, .058)], [.0062, .0078, .0078, .0072, .0078, .0078, .0062], .011)
    c.path([(.0565, .137, .058), (.0570, .124, .052), (.0540, .108, .056)], [.0062, .0056, .0080], .008, sym=True); c.ball((.0455, .1005, .0600), (.0165, .0120, .0135), .012, sym=True); c.path([(.050, .101, .057), (.0645, .1035, .036), (.0700, .1080, .010), (.0665, .1130, -.014)], [.0078, .0052, .0045, .0055], .007, sym=True)
    c.ball((0, .085, .0560), (.0290, .0270, .0270), .014); c.ball((.020, .098, .0660), (.016, .016, .013), .012, sym=True); a = np.linspace(-1.35, 1.35, 15); c.path(np.stack([np.sin(a) * .0310, 0 * a + .0665, .0445 + np.cos(a) * .0345], 1), [.0068] * 15, .009)
    c.ball((.0665, .098, -.030), (.0120, .0200, .0140), .012, sym=True)
    for s in (1, -1): c.ball((s * .0320, .1215, .0760), (.0178, .0162, .0230), .004, '-', turn=rot((0, 1, 0), s * .28) @ rot((0, 0, 1), -s * .16)); c.ball((s * .0260, .1200, .0520), (.0085, .0095, .0160), .006, '-')
    c.path([(0, .144, .077), (0, .128, .0815), (0, .1130, .0900)], [.0100, .0080, .0062], .007); c.path([(.0095, .132, .072), (.0135, .112, .073), (.0190, .096, .072)], [.0060, .0055, .0070], .006, sym=True)
    c.cone((0, .1080, .1010), (0, .0960, .0960), .0040, .0088, .004, '-'); c.ball((.0062, .0885, .0880), (.0068, .0074, .0170), .003, '-', sym=True); c.path([(0, .108, .078), (0, .086, .0815)], [.0017, .0017], .001); c.ball((0, .066, .030), (.0205, .0130, .0310), .006, '-'); c.ball((.034, .082, .076), (.0085, .0100, .0080), .010, '-', sym=True)
    if crack: z = np.random.default_rng(crack); y = np.linspace(.150, .232, 9); x = .020 + np.cumsum(z.normal(size=9)) * .0055; p0 = c.hit(np.stack([x, y, 0 * y + .16], 1), A(0, -.25, -1) / np.hypot(.25, 1)); c.path(p0, np.linspace(.0026, .0010, 9), .001, '-'); c.path(np.stack([p0[4], p0[4] + A(.012, .006, -.004), p0[4] + A(.026, .004, -.016)]), [.0018, .0014, .0008], .001, '-')
    c.bend(lambda v: (fbm(v, 60) - .5) * .0014 + (fbm(v + 3, 22) - .5) * .0016, .012); p = c.part(tris, stuff=BONE, slot=slot, col=col); v = p.v
    ax = np.abs(v[:, 0]); e = np.linalg.norm((v - A(0, .1215, 0)) * A(0, 1, 0) + (ax - .032)[:, None] * A(1, 0, 0), axis=1); deep = lambda q, o, r0, r1: smooth(r0, r1, np.linalg.norm(q - o, axis=1)); s_ = np.stack([ax, v[:, 1], v[:, 2]], 1)
    k = (.10 + .90 * deep(s_, A(.030, .1215, .058), .012, .027)) * (.12 + .88 * deep(s_, A(.003, .091, .074), .008, .0165)); st = fbm(v + 9, 34); seam = np.minimum(np.abs(v[:, 2] - .012 - .006 * np.sin(v[:, 0] * 420) - .16 * (v[:, 1] - .24)) + 9 * (v[:, 1] < .165), np.abs(v[:, 0] - .0022 * np.sin(v[:, 2] * 560)) + 9 * ((v[:, 2] > .012) | (v[:, 1] < .19))); k *= 1 - .42 * smooth(.0022, .0006, seam); p.col = p.col * k[:, None] * (.80 + .34 * st)[:, None] * mix(A(1, 1, 1), A(.80, .66, .46), (.55 * smooth(.56, .74, fbm(v + 5, 18)) + .35 * smooth(.095, .062, v[:, 1]))[:, None]); h.onhead(p)
    j = Clay((-.09, -.02, -.04), (.09, .13, .11), .0029); u = curve([(-.0605, .046, .010), (-.050, .0285, .034), (-.031, .0185, .062), (-.012, .0150, .0755), (0, .0145, .0775), (.012, .0150, .0755), (.031, .0185, .062), (.050, .0285, .034), (.0605, .046, .010)], 26); j.path(u, [.0088] * 26, .004); u2 = u + A(0, .0095, -.001); j.path(u2[3:-3], [.0068] * 20, .008); j.ball((0, .0085, .0780), (.0165, .0090, .0080), .010); j.ball((.012, .0070, .0755), (.007, .006, .006), .006, sym=True)
    j.path([(.0600, .040, .013), (.0625, .062, .003), (.0640, .082, -.003), (.0655, .099, -.0085)], [.0090, .0078, .0060, .0062], .008, sym=True); j.path([(.0600, .044, .022), (.0610, .066, .016), (.0600, .087, .017)], [.0072, .0064, .0038], .008, sym=True); j.ball((.0655, .1000, -.0095), (.0085, .0060, .0060), .005, sym=True); j.bend(lambda v: (fbm(v + 7, 60) - .5) * .0014, .010)
    q = j.part(2000, stuff=BONE, slot=slot, col=col * .95); q.col = q.col * (.78 + .36 * fbm(q.v + 4, 34))[:, None] * mix(A(1, 1, 1), A(.80, .66, .46), (.5 * smooth(.55, .72, fbm(q.v + 2, 20)))[:, None]); h.onhead(q, 'jaw')
    h.onhead(teeth(.0615, 0, True, gone=gone[:2], col=col * 1.04, slot=slot)); h.onhead(teeth(.0335, 1, False, rad=(.0300, .0330), gone=[i - 10 * np.sign(i) for i in gone[2:]], col=col, slot=slot), 'jaw'); return c


def mat(h, r=.0060, z=.052, glow=.9, y=.1215, x=.0300):
    """A small light far back in each socket, and its shine on the bone round it."""
    for g in (1, -1): h.onhead(clans.orb_((g * x, y, z + .004), r, 14, stuff=GLOW, slot=5, glow=glow)); h.onhead(clans.orb_((g * x, y, z - .004), A(r * 1.9, r * 1.7, r * .8), 12, stuff=GLOW, slot=5, glow=glow * .30))
