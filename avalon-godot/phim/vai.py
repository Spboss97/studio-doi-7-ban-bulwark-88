"""What each boss acts in each shot. The films were first made with the body standing in one pose or roaring in place; here the body gets a part to play instead:
it lunges in and strikes at the very moment the ground breaks, then roars; it coils before it looks up; on its knees it writhes; risen again, it strikes at once.
A part takes the pose, place and turn the shot asked for and gives back its own; song.py calls it. vai=0 on the command line leaves the parts out."""
import math
import numpy as np
from kho import qrot, qax, ease
HIT = {1: .35, 2: .35, 3: .45, 4: .35, 5: .35, 6: .35, 7: .40, 8: .42, 9: .55, 10: .45, 11: .40}      # when the ground breaks in N a.5; in every N b.5 it is .5
MARK = {'attack3': .86, 'tram': .80, 'xoay': 1.0, 'blast': .68}      # when a move strikes; the others all at 1.05
ENTER = {8: ('attack1', 1.75, 1.), 4: ('attack1', 2.0, .85), 10: ('tram', 1.75, 1.05)}      # N a.5: the move, when he leaves it to roar, how quick
AGAIN = {8: ('great8', 9., 1.), 4: ('great7', 2.3, 1.), 10: ('xoay', 1.7, 1.), 9: ('attack2', 2.15, .85), 6: ('great5', 2.1, 1.), 5: ('great3', 1.9, 1.), 3: ('attack2', 1.5, 1.), 11: ('great5', 1.9, 1.05), 2: ('great4', 1.9, 1.05), 7: ('great5', 1.9, 1.05)}      # N b.5
RISE = {10: 'attack3', 9: 'attack1'}      # N b.4: what he strikes with as soon as he stands
X, Y, Z = np.eye(3)
def beats(a, t, *B, fade=.24):      # (start, move, from, speed, last): one move flowing into the next; a last pose is held but never still
    P = None
    for i, (at, mv, m0, sp, *e) in enumerate(B):
        if i and t < at: break
        L = a.len(mv); e = min(e[0] if e else L, L); m = m0 + (t - at) * sp; m = m if m < e else e + .09 * math.sin((m - e) * 2.1); q = a.pose(mv, max(min(m, L), 0)); P = q if P is None else a.mixp(P, q, ease((t - at) / fade))
    return P
def spasm(t, at, d=4.2): return sum(math.exp(-d * (t - x)) * min((t - x) / .07, 1) for x in at if t > x)
def chain(a):      # the back and the neck, from the hips up
    i = a.par[a.ix['head']]; C = []; nm = a.h['bones']
    while i >= 0 and a.par[i] > 0: C.append(nm[i]); i = a.par[i]
    return C[::-1]
def writhe(a, t, k, e=0., yaw=0., lean=0.):      # back, neck, limbs and wings fight against what is done to them; lean > 0 forward
    n = lambda f, p: .6 * math.sin(t * f + p) + .4 * math.sin(t * f * 1.73 + p * 2.1); w = k * (.5 + .9 * e); C = chain(a); m = len(C); c, s = math.cos(yaw), math.sin(yaw); ax, az = (c, 0, -s), (s, 0, c); T = lambda x, q: qrot(qax(x, q))
    for j, b in enumerate(C): o = j * .4; a.spin(b, T(ax, (1.1 * w * (.7 * n(4.6, o) - .35 * e) + lean) / m) @ T(az, 1.1 * w * n(3.9, 1.7 + o) / m) @ T(Y, .9 * w * n(3.3, 4. + o) / m))
    a.spin('head', T(Y, .40 * w * n(7.3, .6)) @ T(az, .30 * w * n(6.1, 2.2)) @ T(ax, -.20 * w * (.5 + n(5.7, 1.)))); 'jaw' in a.ix and a.spin('jaw', T(ax, .08 + .22 * min(w, 1.2) * (.6 + .4 * math.sin(t * 12))))
    for sd, z in (('L', 1), ('R', -1)):
        if 'handL' in a.ix: [a.spin(q + sd, T(az, w * r * n(f, z * 1.3 + r)) @ T(ax, w * r * n(f * .8, z * 2.7))) for q, r, f in (('arm', .30, 4.1), ('fore', .38, 5.3), ('hand', .4, 8.))]
        [a.spin(q + sd, T(az, z * .24 * w * (n(7.7, z * .5) + .4 * e))) for q in ('canhA', 'canh', 'canhd') if q + sd in a.ix]
def part(no, shot, a, t, A, at, yaw):      # gives back (pose, place, turn, what to do to the bones afterwards)
    film, k = shot.split('.'); half = film[-1]; k = int(k); at = np.array(at, float); more = None
    if half == 'a':
        if k == 5:
            h = HIT[no]
            if no == 9: return beats(a, t, (0, 'attack2', 1.05 - h * .85, .85, 2.35)), at + Z * -.9 * (1 - ease(t / h)), yaw, None
            mv, out, sp = ENTER.get(no, ('attack1', 1.25, 1.12)); return beats(a, t, (0, mv, max(MARK.get(mv, 1.05) - h * sp, 0), sp), (out, 'howl', .55, 1.05, 1.32), fade=.34), at + Z * (0 if no == 4 else -1.0) * (1 - ease(t / h) ** 1.4), yaw, None
        if k == 4:      # head down and aside; then the eyes find us
            e = ease((t - .42) / .34); A = a.mixp(A, a.pose('howl', .95), .30 * e)
            def more(): u = 1 - e; c, s = math.cos(yaw), math.sin(yaw); T = lambda x, q: qrot(qax(x, q)); neck = [b for b in chain(a) if b.startswith(('neck', 'co', 'spine_005'))] or ['neck']; [a.spin(b, T((c, 0, -s), (.34 * u if no != 8 else 0) / len(neck)) @ T(Y, .30 * u / len(neck))) for b in neck if b in a.ix]; a.spin('head', T((s, 0, c), .20 * u) @ T(Y, .22 * u)); 'jaw' in a.ix and a.spin('jaw', T((c, 0, -s), .20 * e * (.7 + .3 * math.sin(t * 21))))
            return A, at, yaw, more
        if no == 9 and k == 1: return a.pose('attack2', 1.55 + .48 * math.sin(t * 7.5)), at, yaw, None
        if no == 9 and k == 3: return beats(a, t, (0, 'attack1', .02, .62)), at, yaw, None
        if no == 6 and k == 2: return beats(a, t, (0, 'howl', .0, .42)), at, yaw, None
        if no == 6 and k == 3: return beats(a, t, (0, 'attack2', .85, 1.)), at, yaw, None
        if no == 3 and k == 3 and t >= .22: return beats(a, t, (.0, 'attack2', .70, 1.05)), at, yaw, None
    if half == 'b':
        if k == 1: q = ease(t / .5); e = spasm(t + .03, (.0, .62)); return a.mixp(a.pose('hit', min(t * .9, .5)), A, q), at + Z * -.35 * (1 - math.exp(-5 * t)), yaw + .22 * math.exp(-2 * t) * min(t / .1, 1), lambda: writhe(a, t, .55, e, yaw)
        if k == 2: u = ease(t / 1.6); e = spasm(t, (.25, .85, 1.3)); return A, at, yaw, lambda: writhe(a, t + 3, .30 + .35 * u, .8 * e, yaw, .18 * math.sin(t * 5.))
        if k == 3: u = min(t / 1.0, 1.); return A, at, yaw, lambda: writhe(a, t * 1.35 + 6, .45 + .35 * u, .5 + .5 * math.sin(t * 17) * u, yaw, -.95 * u * u)
        if k == 4:
            mv = RISE.get(no, 'attack1'); st = .60; w = MARK.get(mv, 1.05); mid = 'quy' if no == 10 else 'phase'; m0, sp, e = (2.3, .9, 2.75) if no == 10 else (1.35, 1.25, 2.05); return beats(a, t, (0, mid, m0, sp, e), (st, mv, w - .68, 1.), fade=.3), at, yaw, None
        if k == 5: mv, out, sp = AGAIN.get(no, ('attack2', 1.5, 1.05)); return beats(a, t, (0, mv, max(MARK.get(mv, 1.05) - .5 * sp, 0), sp), (out, 'howl', .55, 1.05, 1.32), fade=.34), at + Z * (0 if no == 4 else -.9) * (1 - ease(t / .5) ** 1.4), yaw, None
    return A, at, yaw, None
