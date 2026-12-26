"""What the scorpion does: 6 plain moves, 8 skills of the first half, the waking, 11 skills of the second half."""
import numpy as np
def C(*a, **k): from dong_tac import Clip; return Clip(*a, **k)
ALL = [(i, s) for s in ('_L', '_R') for i in range(4)]; FRONT = [(0, '_L'), (0, '_R')]; DOWN = (0, -.35, -.94)
# ---- plain
def idle(): c = C('Idle', 180, loop=True); c.body(60, z=-.05, yaw=1.6).body(120, z=.02, yaw=-1.4).arm(70, 'L', (.05, .06, .10), (-3, 0, 0), open=9).arm(110, 'R', (.05, .08, .12), (-3, 0, 0), open=10).arm(62, 'R').arm(130, 'L').tail(50, mid=-3, swing=7).tail(125, mid=2, swing=-7, sting=5); return c
def walk(): return _go('Walk', 32, 1.35, .60, .50, 1.)
def run(): return _go('Run', 14, 1.60, .52, .55, 1.4)
def _go(name, T, stride, st, high, k):
    c = C(name, T, loop=True); c.tread = (T, stride, st, high); lean = 0 if T > 20 else 3.; z = 0 if T > 20 else -.16; F = T
    for j in range(5): f = j * T / 4; s = (0, 1, 0, -1, 0)[j]; c.body(f, x_=.05 * s * k, z=z - (.06 if j % 2 else 0) * k, pitch=lean + (.5 if j % 2 else -.4) * k, yaw=1.1 * s * k, roll=1.1 * s * k); up = .55 if T < 20 else .16; c.arm(f, 'L', (.10, .22 + .10 * s, up), (-8, 0, 0), open=6).arm(f, 'R', (.10, .22 - .10 * s, up), (-8, 0, 0), open=6); c.tail(f, low=-3 if T < 20 else 0, mid=4 if T < 20 else 0, swing=-9 * s * k)
    return c
def hit(): c = C('Hit', 34); c.body(4, y=.42, z=-.10, pitch=-7, yaw=6, roll=-4, hit=1).body(13, y=.16, z=-.04, pitch=-2, yaw=2).arm(6, 'L', (.25, .7, .5), (-12, 0, 0), open=20).arm(5, 'R', (.35, .8, .7), (-14, 0, 0), open=24).tail(7, mid=9, low=8, swing=14, sting=8).tail(18, mid=-3, low=-2, swing=-5); c.jolt(4, .7); c.face.append((6, [1, 1], 0)); return c
def stun():
    c = C('Stun', 120); c.body(14, y=.2, z=-.62, pitch=5, roll=3)
    for f, s in ((38, 1), (62, -1), (86, 1)): c.body(f, y=.1, z=-.66, pitch=6, yaw=3 * s, roll=-4 * s)
    c.body(100, z=-.4, pitch=3)
    for f, s in ((16, 1), (40, -1), (64, 1), (90, -1)): c.arm(f, 'L', (.30 + .06 * s, .18, .55), (4, 0, 0), open=13).arm(f + 2, 'R', (.30 - .06 * s, .22, .55), (5, 0, 0), open=11); c.tail(f + 3, low=14, mid=-6, end=-9, swing=30 * s, sting=-6)
    c.face.append((20, [.7, 1], 0)); c.face.append((90, [.7, 1], 0)); return c
def die():
    c = C('Die', 112); c.body(7, y=.5, z=.35, pitch=-13, roll=5, hit=1).body(20, y=.45, z=.30, pitch=-11, roll=-5).body(33, y=.35, z=-.45, pitch=3, roll=-4).body(47, y=.25, z=-1.27, pitch=2.5, roll=3.5, hit=1).body(56, y=.25, z=-1.38, pitch=1.5, roll=2.5).body(66, y=.25, z=-1.46, pitch=2, roll=3).body(112, y=.25, z=-1.47, pitch=2, roll=3); c.jolt(47, 1.1)
    c.arm(9, 'LR', (.5, .5, 1.9), (-38, -10, 0), open=30).arm(24, 'L', (.4, .6, 1.5), (-20, 0, 0), open=16).arm(22, 'R', (.5, .5, 1.7), (-30, 0, 0), open=26)
    for f, h in ((49, 1), (60, 0), (112, 0)): c.arm(f, 'L', (.30, .45, 1.66), (3, 0, 0), hit=h, open=5).arm(f + (2 if h else 0), 'R', (.42, .55, 1.68), (3, -6, 0), hit=h, open=12)
    c.tail(10, low=10, mid=16, end=10, swing=-20).tail(26, low=6, mid=-10, end=-20, swing=25)
    for f, h in ((58, 1), (64, 0), (112, 0)): c.sting(f, (3.0, 7.2 if f != 64 else 7.1, .45 if f != 64 else .62), (.75, .5, -.25), hit=h, clear=1.5)
    c.jolt(58, .4)
    for n, q in enumerate(ALL): a = 24 + 2.2 * ((n * 5) % 8); i = q[0]; c.lift([q], (a, 0, (0, 0, 0), 0), (a + 13, 1, (-.10, (.0, .05, .05, .0)[i], 2.1), 0), (47 + n % 3, 1, (-.55, (-.05, .05, .1, .1)[i], 1.68), 0), (70 + n, 1, (-1.0, (-.1, .05, .15, .2)[i], 1.62), 0), (112, 1, (-1.0, (-.1, .05, .15, .2)[i], 1.62), 0))
    c.face += [(10, [1, 1], 0), (112, [.5, .3], 0)]; c.alive = .0; c.F_open = True; return c
# ---- first half
def s01():
    c = C('S01_ClawR', 56, ((21, 26),)); c.body(13, y=.45, z=-.12, yaw=-15, pitch=-1).body(21, y=-1.05, z=-.05, yaw=9, pitch=3, hit=1).body(28, y=-.95, z=-.05, yaw=8, pitch=2)
    c.arm(13, 'R', (.75, 1.25, .75), (-14, -12, 0), open=30).arm(21, 'R', (-1.05, -.95, .42), (2, 8, 0), hit=1).arm(28, 'R', (-.95, -.8, .5), (0, 6, 0)); c.claw('R', (18, 32), (23, -11, 1), (30, -11), (38, 6)); c.arm(14, 'L', (.1, .2, .25), (-6, 0, 0)).arm(22, 'L', (.55, .55, .5), (-10, 0, 0)); c.tail(14, mid=-6, swing=16).tail(24, mid=8, low=5, swing=-14); c.gait(9, 47, 14); c.jolt(23, .5); return c
def s02():
    c = C('S02_Shears', 68, ((27, 34),)); c.body(17, y=.7, z=.22, pitch=-9).body(27, y=-1.15, z=-.22, pitch=5, hit=1).body(36, y=-1.05, z=-.2, pitch=4)
    c.arm(17, 'LR', (1.25, .75, 1.15), (-24, -34, 0), open=32).arm(27, 'LR', (-.72, -.75, .62), (0, 0, 0), hit=1).arm(36, 'LR', (-.62, -.65, .66), (-2, 0, 0)); c.claw('LR', (24, 34), (30, -11, 1), (37, -10), (46, 6)); c.tail(17, low=6, mid=12, end=6).tail(29, low=-4, mid=-6, end=-6); c.gait(10, 58, 14); c.jolt(29, .9); return c
def s03():
    c = C('S03_Sting', 64, ((25, 32),)); c.body(15, y=.75, z=.12, pitch=-7).body(25, y=-.62, z=.08, pitch=9, hit=1).body(33, y=-.6, z=.08, pitch=9)
    c.sting(15, (0, 1.9, 8.3), (0, -.7, .5), body=True).sting(25, (0, -5.6, .12), (0, -.62, -.78), hit=1).sting(32, (0, -5.6, .10), (0, -.62, -.78)); c.sting(41, (0, -3.2, 3.4), (0, -.7, -.6)); c.arm(15, 'LR', (.35, .4, .35), (-10, -8, 0), open=14).arm(25, 'LR', (1.05, .75, .75), (-10, -30, 0), open=18).arm(34, 'LR', (1.0, .75, .7), (-10, -28, 0), open=14); c.gait(9, 54, 14); c.jolt(25, .9); return c
def s04():
    c = C('S04_Needles', 92, ((24, 28), (39, 43), (56, 62))); c.arm(14, 'LR', (.75, .5, .6), (-12, -20, 0), open=14).arm(66, 'LR', (.95, .6, .65), (-12, -26, 0), open=16)
    c.body(14, y=.2, z=.1, pitch=-4, yaw=7).body(24, y=-.35, z=.05, pitch=6, yaw=9, hit=1).body(31, y=-.1, z=.12, pitch=0, yaw=-4).body(39, y=-.4, z=.05, pitch=6, yaw=-9, hit=1).body(48, y=.45, z=.2, pitch=-6).body(56, y=-.8, z=.05, pitch=9, hit=1).body(63, y=-.75, z=.05, pitch=9)
    c.sting(15, (.5, -.2, 7.4), (0, -.9, -.2), body=True).sting(24, (1.5, -4.6, .15), (.1, -.6, -.78), hit=1).sting(27, (1.5, -4.6, .15), (.1, -.6, -.78)).sting(33, (-.3, -1.3, 6.4), (0, -.9, -.3), body=True).sting(39, (-1.5, -4.6, .15), (-.1, -.6, -.78), hit=1).sting(42, (-1.5, -4.6, .15), (-.1, -.6, -.78)).sting(49, (0, .8, 8.0), (0, -.8, .3), body=True).sting(56, (0, -5.6, .12), (0, -.62, -.78), hit=1).sting(62, (0, -5.6, .12), (0, -.62, -.78)); c.gait(8, 84, 14, .45); c.jolt(24, .4).jolt(39, .4).jolt(56, 1.); return c
def s05():
    c = C('S05_ShieldSlam', 76, ((31, 40),)); c.body(18, y=.75, z=.62, pitch=-19).body(23, y=.78, z=.66, pitch=-20).body(31, y=-.55, z=-.35, pitch=5, hit=1).body(41, y=-.5, z=-.32, pitch=4); c.arm(18, 'LR', (.05, .75, 2.5), (-52, -4, 0), open=8).arm(23, 'LR', (.05, .8, 2.6), (-55, -4, 0), open=4); c.arm(31, 'LR', world=None, d=(-.15, -.35, .80), turn=(-4, 0, 0), hit=1).arm(41, 'LR', (-.1, -.3, .78), (-4, 0, 0)); c.claw('LR', (31, -8, 1), (41, -8), (50, 6)); c.tail(22, low=8, mid=10, end=6).tail(33, low=-8, mid=-10, end=-6)
    c.lift(FRONT, (10, 0, (0, 0, 0), 0), (20, 1, (.40, -.15, 1.5), 0), (24, 1, (.40, -.15, 1.5), 0), (31, 0, (0, 0, 0), 1)); c.gait(35, 66, 15, .4); c.jolt(31, 1.5); return c
def s06():
    c = C('S06_TailSweep', 78, ((29, 41),)); c.body(17, y=.1, z=-.35, yaw=25, roll=-3).body(29, z=-.45, yaw=5, roll=0).body(41, z=-.35, yaw=-33, roll=4).body(50, z=-.2, yaw=-28)
    c.sting(17, (3.9, 1.6, 4.6), (.5, -.8, -.1), body=True).sting(28, (3.0, -4.6, 1.75), (-.7, -.7, -.1), wway=.2).sting(34, (0, -5.7, 1.75), (-.9, -.45, -.1), wway=.2).sting(40, (-3.6, -4.4, 1.75), (-.9, .1, 0), wway=.2).sting(50, (-3.9, .6, 4.4), (-.5, -.5, .3), body=True); c.arm(17, 'LR', (.7, .85, .55), (-10, -22, 0), open=10).arm(29, 'LR', (.95, .75, .35), (-8, -28, 0), open=12).arm(43, 'LR', (.95, .75, .35), (-8, -28, 0), open=12); c.gait(5, 72, 8.5, .45); c.jolt(41, .3); return c
def s07():
    c = C('S07_Venom', 88, ((32, 62),)); c.body(20, y=.55, z=.25, pitch=-8).body(32, y=.1, z=.15, pitch=-1, hit=1).body(62, y=.15, z=.12, pitch=-1).body(47, y=.1, z=.15, pitch=-1)
    c.sting(20, (0, 1.4, 7.8), (0, -.9, .3), body=True)
    for f, a in ((32, -.75), (47, 0.), (62, .75)): c.sting(f, (1.1 * a, -2.5, 6.2), (np.sin(a), -np.cos(a), -.30), wway=1.2, hit=f == 32)
    c.arm(20, 'LR', (.5, .5, .5), (-10, -14, 0), open=16).arm(34, 'LR', (.85, .55, .55), (-10, -24, 0), open=20).arm(62, 'LR', (.85, .55, .55), (-10, -24, 0), open=20); c.gait(8, 80, 16, .4); c.face += [(32, [1, 1], 0), (62, [1, 1], 0)]; c.jolt(32, .6); return c
def s08():
    c = C('S08_Charge', 92, ((28, 46),)); c.body(18, y=1.0, z=-.35, pitch=2).body(24, y=1.1, z=-.38, pitch=3).body(45, y=-6.4, z=-.12, pitch=4, hit=0).body(52, y=-6.9, z=-.25, pitch=2).body(58, y=-6.7, z=-.1, pitch=0).body(88, y=0)
    c.arm(20, 'LR', (.45, 1.15, .85), (-14, -10, 0), open=18).arm(30, 'LR', (-.25, -.55, .80), (-6, 0, 0), hit=1).arm(43, 'LR', (-.30, -.6, .80), (-6, 0, 0), open=30); c.claw('LR', (30, 30), (43, 32), (48, -10, 1), (56, -8), (66, 6)); c.arm(52, 'LR', (-.65, -.45, .85), (-6, 0, 0)); c.tail(22, low=-8, mid=-10, end=-8).tail(34, low=16, mid=10, end=-6).tail(49, low=-10, mid=-12, end=-8); c.gait(8, 24, 12, .4).gait(25, 50, 5.6, .42).gait(53, 90, 9, .45); c.jolt(47, 1.2); return c
def s09():
    c = C('S09_Burrow', 148, ((88, 98),)); D = -9.2; c.body(14, z=.25, pitch=-3); c.body(24, z=-.9, pitch=8).body(48, y=-1.2, z=D, pitch=6).body(78, y=-4.6, z=D, pitch=-14).body(90, y=-5.0, z=1.7, pitch=-24, hit=0).body(96, y=-5.2, z=1.9, pitch=-13).body(105, y=-5.4, z=-.45, pitch=4, hit=1).body(113, y=-5.4, z=-.3, pitch=2).body(142, y=0)
    c.arm(12, 'LR', (.1, -.2, .5), (6, 0, 0), open=10).arm(17, 'L', (.3, .5, .9), (16, 0, 0)).arm(17, 'R', (.0, -.3, .55), (16, 0, 0)).arm(23, 'L', (.0, -.3, 1.3), (16, 0, 0)).arm(23, 'R', (.3, .5, 1.5), (16, 0, 0)).arm(34, 'LR', (.1, .5, 2.0), (-30, 0, 0)).arm(78, 'LR', (-.2, .4, 2.3), (-58, 0, 0), open=0).arm(92, 'LR', (.75, .3, 2.2), (-50, -22, 0), open=32).arm(105, 'LR', (.25, -.3, .85), (-4, 0, 0), hit=1, open=10).arm(113, 'LR', (.25, -.3, .75), (-4, 0, 0), open=8)
    c.tail(24, low=6, mid=6).tail(48, low=20, mid=14, end=8).tail(78, low=18, mid=10, end=8).tail(94, low=4, mid=-4).tail(107, low=-10, mid=-12, end=-8)
    c.lift(ALL, (12, 0, (0, 0, 0), 0))
    for q in ALL: k = (q[0] % 2 == 0) == (q[1] == '_L'); a = 13 if k else 16; c.air[q] = []; c.lift([q], (a, 0, (0, 0, 0), 0), (a + 6, .8, (-.2, .2, 1.1), 0), (a + 12, 1, (-.1, -.2, 1.0), 0), (48, 1, (-.7, .1, 1.5), 0), (86, 1, (-.6, .2, .5), 0), (97, 1, (.05, 0, -.4), 0), (105, 0, (0, 0, 0), 1))
    for q in ALL: c.steps[q].append((50, 80, None, 0))
    c.landing = 105; c.jolt(105, 1.7); c.gait(114, 146, 10, .45); return _land(c)
def _land(c):      # feet that come down where the body lands
    from dong_tac import HOME, BP; from xuong import V, rotz
    P, Q = c.pose(c.landing + 5); Z = rotz(np.arctan2(Q[1, 1], Q[0, 1]) - np.pi / 2)
    for q in ALL: c.steps[q] = [(a, b, Z @ (HOME[q] - BP * V(1, 1, 0)) + P * V(1, 1, 0) if e is None else e, h) for a, b, e, h in c.steps[q]]
    return c
# ---- the waking
def s10():
    c = C('S10_SunWakes', 156, ((74, 112),)); c.body(20, y=.15, z=-.85, pitch=6).body(46, y=.1, z=-.95, pitch=7).body(70, y=.95, z=.95, pitch=-25, hit=0).body(92, y=1.0, z=1.05, pitch=-27).body(112, y=.95, z=.98, pitch=-25).body(124, y=-.1, z=-.45, pitch=3, hit=1).body(133, y=0, z=-.3, pitch=2)
    c.arm(22, 'LR', (-.35, .75, .85), (4, 14, 0), open=-8).arm(46, 'LR', (-.45, .85, .90), (4, 16, 0), open=-10).arm(70, 'LR', (1.35, .8, 2.3), (-40, -40, 0), open=34).arm(92, 'LR', (1.45, .85, 2.45), (-44, -42, 0), open=36).arm(112, 'LR', (1.35, .8, 2.3), (-40, -40, 0), open=34).arm(124, 'LR', (.35, -.1, .75), (-4, -6, 0), hit=1, open=6).arm(133, 'LR', (.3, -.1, .62), (-4, -6, 0))
    c.tail(24, low=-8, mid=-14, end=-14).tail(46, low=-9, mid=-16, end=-16).sting(72, (0, 2.6, 9.0), (0, -.25, 1), body=True).sting(112, (0, 2.6, 9.05), (0, -.25, 1), body=True).tail(127, low=-6, mid=-8)
    c.lift(FRONT, (52, 0, (0, 0, 0), 0), (70, 1, (.50, -.2, 1.7), 0), (92, 1, (.60, -.2, 1.9), 0), (113, 1, (.50, -.2, 1.7), 0), (124, 0, (0, 0, 0), 1)); c.face += [(70, [1, 1], 0), (112, [1, 1], 0)]; c.gait(130, 152, 14, .4); c.jolt(124, 1.5); return c
# ---- second half
def s11():
    c = C('S11_Swarm', 100, ((36, 72),)); c.body(22, y=.3, z=-.5, pitch=3).body(36, y=-.1, z=.35, pitch=-9).body(72, y=-.05, z=.35, pitch=-9).body(54, y=-.05, z=.42, pitch=-10)
    c.arm(22, 'LR', (-.45, .55, .75), (4, 12, 0), open=-8).arm(36, 'LR', (1.25, .25, 1.35), (-30, -42, 0), open=34).arm(54, 'LR', (1.35, .30, 1.5), (-32, -44, 0), open=30).arm(72, 'LR', (1.25, .25, 1.35), (-30, -42, 0), open=34); c.tail(22, low=-6, mid=-8, end=-8).tail(40, low=8, mid=12, end=8, swing=10).tail(56, low=8, mid=12, end=8, swing=-10).tail(72, low=8, mid=12, end=8); c.face += [(36, [1, 1], 0), (72, [1, 1], 0)]; c.gait(8, 30, 14, .35).gait(74, 94, 13, .35); return c
def s12():
    c = C('S12_SunRay', 116, ((44, 84),)); c.body(28, y=.55, z=.1, pitch=-6).body(44, y=.35, z=-.1, pitch=1, yaw=14).body(84, y=.35, z=-.1, pitch=1, yaw=-14).body(94, y=.2, z=0)
    c.sting(28, (0, .2, 8.0), (0, -.6, .8), body=True).sting(38, (0, .1, 8.1), (0, -.6, .8), body=True)
    for f, a in ((44, .62), (54, .34), (64, 0.), (74, -.34), (84, -.62)): c.sting(f, (.9 * np.sin(a), -2.3, 6.0), (np.sin(a) * 6.5, -6.5 * np.cos(a), -4.6), wway=1.5)
    c.arm(28, 'LR', (.55, .7, .7), (-10, -14, 0), open=12).arm(46, 'LR', (1.0, .7, .55), (-8, -28, 0), open=20).arm(84, 'LR', (1.0, .7, .55), (-8, -28, 0), open=20); c.gait(10, 42, 16, .4).gait(46, 106, 15, .4); c.face += [(46, [1, 1], 0), (84, [1, 1], 0)]; return c
def s13():
    c = C('S13_TombSeal', 104, ((40, 72),)); c.body(20, y=.35, z=.35, pitch=-11).body(32, y=-.35, z=-.6, pitch=8, hit=1).body(72, y=-.35, z=-.62, pitch=8).body(84, z=-.1, pitch=1); c.arm(20, 'LR', (.65, .5, 1.9), (-34, -16, 0), open=26).arm(32, 'LR', (.35, -.15, 1.32), (8, -4, 0), hit=1, open=-10).arm(72, 'LR', (.35, -.15, 1.34), (8, -4, 0), open=-10).arm(82, 'LR', (.3, .1, .8), (-6, 0, 0), open=8); c.tail(20, low=8, mid=10).tail(36, low=6, mid=16, end=12, swing=12).tail(54, low=6, mid=16, end=12, swing=-12).tail(70, low=6, mid=16, end=12, swing=10); c.gait(8, 30, 15, .35).gait(76, 98, 14, .35); c.jolt(32, 1.3); return c
def s14():
    c = C('S14_Aegis', 124, ((30, 88),)); c.body(26, y=.35, z=-.62, pitch=3).body(40, y=.55, z=-.66, pitch=2, hit=0).body(44, y=.72, z=-.66, pitch=0, hit=1).body(52, y=.4, z=-.64, pitch=3).body(59, y=.62, z=-.66, pitch=0, hit=1).body(66, y=.4, z=-.64, pitch=3).body(80, y=.6, z=-.7, pitch=1).body(88, y=-.55, z=.12, pitch=-3, hit=1).body(97, y=-.45, z=.08, pitch=-2)
    for f in (26, 80): c.arm(f - (3 if f == 80 else 0), 'LR', (-.42, .72, 1.18), (-26, 14, 0), open=-10)
    c.arm(44, 'LR', (-.42, 1.0, 1.15), (-26, 14, 0), hit=1).arm(52, 'LR', (-.42, .72, 1.18), (-26, 14, 0)).arm(59, 'LR', (-.42, 1.0, 1.15), (-26, 14, 0), hit=1).arm(66, 'LR', (-.42, .72, 1.18), (-26, 14, 0)); c.arm(89, 'LR', (1.25, .05, 1.0), (-18, -34, 0), open=34).arm(97, 'LR', (1.35, .15, 1.0), (-18, -42, 0), open=30); c.tail(28, low=-6, mid=-9, end=-8).tail(80, low=-7, mid=-10, end=-9).tail(91, low=10, mid=12, end=6); c.gait(6, 26, 13, .3).gait(82, 116, 13, .4); c.jolt(44, .4).jolt(59, .4).jolt(88, .9); return c
def s15():
    c = C('S15_Sandstorm', 132, ((30, 100),)); c.body(20, z=-.45, yaw=24).body(30, z=-.35, yaw=8)
    for k in range(1, 9): c.body(30 + 8.75 * k, z=-.30, yaw=8 - 368 * k / 8, roll=2.5)
    c.body(108, z=-.35, yaw=-372).body(118, z=-.1, yaw=-360).body(132, yaw=-360); c.arm(20, 'LR', (.6, .35, .6), (-10, -20, 0), open=10).arm(36, 'LR', (1.55, .55, .85), (-14, -46, 0), open=30).arm(98, 'LR', (1.55, .55, .85), (-14, -46, 0), open=30).tail(20, low=-6, mid=-8, swing=30); c.sting(40, (0, 7.2, 4.3), (.5, .8, -.1), body=True).sting(96, (0, 7.2, 4.3), (.5, .8, -.1), body=True); c.gait(6, 28, 11, .4).gait(28.5, 128, 6.6, .45); return c
def s16():
    c = C('S16_TombFall', 122, ((62, 72),)); c.body(22, y=.4, z=-1.05, pitch=-3).body(27, y=.4, z=-1.1, pitch=-4).body(34, y=-.5, z=.75, pitch=-16).body(48, y=-3.6, z=5.2, pitch=-6).body(56, y=-5.2, z=4.6, pitch=7).body(64, y=-6.2, z=-.75, pitch=4, hit=1).body(73, y=-6.2, z=-.55, pitch=3).body(80, y=-6.0, z=-.2).body(118, y=0)
    c.arm(24, 'LR', (.35, .6, .95), (-8, -8, 0), open=8).arm(36, 'LR', (.5, .5, .4), (10, -10, 0)).arm(50, 'LR', (1.1, .6, 2.1), (-36, -30, 0), open=34).arm(64, 'LR', (.35, -.25, 1.32), (-2, -6, 0), hit=1, open=-8).arm(74, 'LR', (.35, -.25, 1.15), (-2, -6, 0), open=-8).arm(84, 'LR', (.2, 0, .3), open=8); c.tail(24, low=-8, mid=-12, end=-10).tail(38, low=16, mid=16, end=10).tail(52, low=6, mid=6).tail(66, low=-10, mid=-14, end=-10)
    for q in ALL: c.lift([q], (32, 0, (0, 0, 0), 0), (39, 1, (-.3, .5, -.55), 0), (50, 1, (-.7, .1, .9), 0), (58, 1, (.0, -.1, .1), 0), (64, 0, (0, 0, 0), 1)); c.steps[q].append((40, 56, None, 0))
    c.landing = 64; c.gait(80, 120, 9, .45); c.jolt(64, 2.); return _land(c)
def s17():
    H = [(26, .9, -4.6), (34, -1.0, -5.2), (42, 1.15, -4.7), (50, -1.15, -4.8), (62, 0, -5.9)]; c = C('S17_Flurry', 100, tuple((h[0], h[0] + (2 if h[0] < 60 else 6)) for h in H)); c.arm(16, 'LR', (.9, .75, .65), (-10, -26, 0), open=16).arm(70, 'LR', (1.1, .85, .75), (-10, -30, 0), open=20); c.body(16, y=.3, z=.15, pitch=-4)
    c.sting(16, (0, -.4, 7.2), (0, -.9, -.2), body=True)
    for i, (f, a, b) in enumerate(H):
        big = f == 62; c.body(f, y=-.45 - (.4 if big else 0), z=.05, pitch=6 + 3 * big, yaw=a * 5, hit=1)
        c.sting(f, (a, b, .14), (a * .08, -.6, -.78), hit=1)
        if not big: c.sting(f + (4 if f < 50 else 5), (a * .1, -2.4 if f < 50 else .6, 5.2 if f < 50 else 7.8), (0, -.85, -.5 if f < 50 else .2), body=True); c.body(f + (4 if f < 50 else 5), y=-.25 if f < 50 else .5, z=.12, pitch=1 if f < 50 else -7)
    c.sting(68, (0, -5.9, .12), (0, -.6, -.78)).body(69, y=-.82, z=.05, pitch=9); c.gait(6, 92, 14, .4); c.jolt(26, .3).jolt(34, .3).jolt(42, .3).jolt(50, .3).jolt(62, 1.2); return c
def s18():
    c = C('S18_Judgement', 116, ((22, 30), (56, 66))); c.body(13, y=.6, z=-.1, pitch=-3).body(23, y=-1.12, z=-.1, pitch=3, hit=1).body(34, y=-.9, z=.0, pitch=1).body(47, y=-.55, z=.35, pitch=-8).body(56, y=-.75, z=.05, pitch=1, hit=1).body(66, y=-.75, z=.05, pitch=1).body(80, y=-.9, z=.15, pitch=-3)
    c.arm(13, 'LR', (.95, .9, .8), (-14, -26, 0), open=32).arm(23, 'LR', (-.70, -.8, .72), (0, 0, 0), hit=1).arm(47, 'LR', (-.66, -.55, 1.55), (-14, 0, 0)).arm(56, 'LR', (-.66, -.55, 1.45), (-14, 0, 0)).arm(68, 'LR', (-.66, -.55, 1.45), (-14, 0, 0)).arm(80, 'LR', (.95, .0, 1.2), (-16, -34, 0), open=34); c.claw('LR', (20, 34), (26, -8, 1), (70, -8), (76, 34), (82, 34), (92, 6))
    c.tail(24, low=4, mid=4).sting(46, (0, .4, 8.2), (0, -.75, .3), body=True).sting(56, (0, -5.35, 2.25), (0, -.75, -.62), hit=1).sting(66, (0, -5.35, 2.2), (0, -.75, -.62)).sting(78, (0, -1.8, 5.8), (0, -.8, -.4), body=True); c.gait(8, 34, 13, .4).gait(82, 108, 13, .4); c.jolt(26, .8).jolt(56, .9); return c
def s19():
    c = C('S19_Obelisks', 112, ((40, 80),)); c.body(22, y=.25, z=-.4, pitch=2).body(38, y=.6, z=.65, pitch=-20).body(44, y=.6, z=.68, pitch=-21).body(52, y=-.1, z=-.5, pitch=5, hit=1).body(60, y=0, z=-.3, pitch=3).body(80, y=0, z=-.3, pitch=3); c.arm(22, 'LR', (.1, .4, .55), (4, 0, 0), open=-8).arm(38, 'LR', (.95, .8, 2.3), (-46, -26, 0), open=30).arm(44, 'LR', (.95, .8, 2.35), (-46, -26, 0), open=30).arm(52, 'LR', (.4, -.1, 1.05), (4, -6, 0), hit=1, open=-8).arm(80, 'LR', (.4, -.1, .85), (4, -6, 0), open=-8); c.sting(38, (0, 2.2, 8.6), (0, -.5, .9), body=True).sting(46, (0, 2.2, 8.6), (0, -.5, .9), body=True).tail(56, low=-6, mid=-6).tail(80, low=2, mid=4)
    c.lift(FRONT, (26, 0, (0, 0, 0), 0), (38, 1, (.45, -.2, 1.6), 0), (45, 1, (.45, -.2, 1.6), 0), (52, 0, (0, 0, 0), 1)); c.gait(84, 106, 14, .4); c.jolt(52, 1.6); return c
def s20():
    c = C('S20_Eclipse', 176, ((52, 108), (118, 130))); c.body(30, y=.3, z=-.7, pitch=5).body(52, y=.9, z=.55, pitch=-16).body(96, y=1.0, z=.72, pitch=-19).body(106, y=1.35, z=.75, pitch=-22).body(118, y=-1.1, z=-.35, pitch=9, hit=1).body(130, y=-1.05, z=-.35, pitch=8).body(146, y=-.4, z=-.1, pitch=1)
    c.arm(30, 'LR', (-.35, .6, .85), (2, 12, 0), open=-8).arm(52, 'LR', (.8, 1.0, 2.6), (-55, -20, 0), open=30).arm(96, 'LR', (.6, 1.0, 2.8), (-60, -14, 0), open=34).arm(106, 'LR', (.7, 1.15, 2.7), (-58, -18, 0), open=36).arm(118, 'LR', (.45, -.2, .95), (6, -10, 0), hit=1, open=20).arm(130, 'LR', (.45, -.2, .95), (6, -10, 0), open=14); c.tail(30, low=-8, mid=-12, end=-12).sting(52, (0, .9, 8.4), (0, -.45, .9), body=True).sting(96, (0, .9, 8.5), (0, -.45, .9), body=True).sting(106, (0, 2.6, 8.4), (0, .1, 1), body=True).sting(118, (0, -4.4, 2.6), (0, -.9, -.35), hit=1).sting(130, (0, -4.4, 2.5), (0, -.9, -.35))
    c.lift(FRONT, (36, 0, (0, 0, 0), 0), (52, 1, (.45, -.2, 1.6), 0), (96, 1, (.50, -.2, 1.75), 0), (107, 1, (.50, -.2, 1.8), 0), (118, 0, (0, 0, 0), 1)); c.face += [(52, [1, 1], 0), (120, [1, 1], 0)]; c.gait(134, 168, 14, .4); c.jolt(118, 2.); return c
CLIPS = dict(Idle=idle, Walk=walk, Run=run, Hit=hit, Stun=stun, Die=die, S01_ClawR=s01, S02_Shears=s02, S03_Sting=s03, S04_Needles=s04, S05_ShieldSlam=s05, S06_TailSweep=s06, S07_Venom=s07, S08_Charge=s08, S09_Burrow=s09, S10_SunWakes=s10, S11_Swarm=s11, S12_SunRay=s12, S13_TombSeal=s13, S14_Aegis=s14, S15_Sandstorm=s15, S16_TombFall=s16, S17_Flurry=s17, S18_Judgement=s18, S19_Obelisks=s19, S20_Eclipse=s20)
