"""Hai dì cháu dìu Cai bị thương. Mari thử một mình, trượt chân, gọi dì Carys; dì chạy tới đỡ bên kia; đếm ba tiếng rồi cùng đứng lên, dìu đi lết, đỡ ngồi xuống ghế.
Mỗi người nặn riêng, nhưng khi nướng động tác đều dựng cả thế của người kia, nên tay chạm đúng chỗ ở mọi khung hình. Khung chung: gốc của Cai ở (0, 0, 0) nhìn về +z;
Mari bên trái anh, ở meta.duo của cô; Carys bên phải, cũng theo meta.duo của cô. Thế của Cai và Mari không phụ thuộc Carys, nên thay thân Carys thì chỉ nướng lại Carys.
Cai:   diu_thu > diu_cho (lặp) > diu_den > diu_day > diu_di (lặp) > diu_ngoi > dau_ngoi (ngồi thở, lặp). Đi một mình: dau_dung, dau_di.
Mari:  diu_thu, diu_cho, diu_den, diu_day, diu_di, diu_ngoi, cùng độ dài.     Carys: diu_chay (chạy tới, lặp), rồi diu_den, diu_cho, diu_day, diu_di, diu_ngoi, cùng độ dài.
Chân trái của Cai bị thương: kéo lê, không nhấc nổi; tay trái quàng vai Mari; tay phải không buông cây thương, đuôi thương kéo lê sau lưng."""
from moves import *

SIDE = A(.465, 0, .09)      # Mari đứng cách Cai (mét)
STEP, SECS = .50, 1.75       # một vòng hai bước: mét, giây
THU, CHO, DEN, DAY, NGOI = 7.6, 3.2, 6.0, 5.0, 5.2      # giây
SIDE2 = A(-.51, 0, -.03)      # chỗ của Carys
TALL2 = 1.66
BUTT = 1.14      # từ nắm tay tới đuôi cây thương
SEAT = .44
BACK = .32      # xoay lưng xong, hai người còn lùi chừng này mới chạm ghế
KC, KM = 1.76 / 1.78, 1.62 / 1.78      # cỡ người của Cai và Mari
# thân: gập, xoay, nghiêng | hông x, y, z | hông gập, xoay, nghiêng | đầu gập, xoay, nghiêng | chân trái ra ngoài, trước, cao, gót | chân phải như thế
LIMP = lambda t: None


def foot(t, a, b, lead, S, lift, heel, drag=0.):
    """Bàn chân đứng yên trên đất lùi đúng bằng quãng người đi; nhấc trong khoảng a..b."""
    q = (t - a) % 1.; w = b - a
    if q >= w: u = (q - w) / (1 - w); return lead - S * (q - w), 0., heel * smooth(.62, 1., u) ** 1.3
    u = q / w; z0 = lead - S * (1 - w); e = u - np.sin(TAU * u) / TAU * (.8 if not drag else .55)
    return z0 + (lead - z0) * e, lift * np.sin(PI * u) ** .8, heel + (drag - heel) * smooth(0, .3, u) if u < .5 and drag else (drag or heel) * (1 - smooth(.45, 1., u))


def bump(t, c, w): d = (t - c + .5) % 1. - .5; return np.exp(-(d / w) ** 2)


def cai_go(t, alone=0.):
    """Chân phải bước vội vì chân trái không chịu được sức nặng, rồi người ngả tới, kéo lê chân trái theo."""
    S = STEP / KC * (1 - .20 * alone); R = foot(t, .06, .28, .20 * (1 - .2 * alone), S, .055, .30); L = foot(t, .42, .84, .015, S, .004, .12, .50); hurt = bump(t, .17, .10); pull = bump(t, .62, .15)
    return np.array([.36 + .10 * hurt + .05 * pull + .06 * alone, -.10 + .10 * pull - .06 * hurt, -.13 * hurt * (1 - alone) - (.05 + .12 * pull) * (1 - alone) + alone * (.10 + .10 * hurt),
        .030 * hurt * (1 - alone) - .035 * (1 - hurt) * alone - .02 * alone, -.055 - .050 * hurt - .012 * pull, .005 + .03 * bump(t, .35, .14) - .02 * pull, .16, .10 * hurt - .14 * pull, -.05 * hurt + .11 * pull,
        .22 + .16 * hurt - .26 * bump(t, .74, .13), -.05 + .05 * wave(t, 1, .1), .06 * hurt - .05, .035, L[0], L[1], L[2], .01, R[0], R[1], R[2]])


def mari_go(t):
    R = foot(t, .40, .66, .16, STEP / KM, .045, .45); L = foot(t, .90, 1.16, .16, STEP / KM, .045, .45); load = bump(t, .17, .12); pull = bump(t, .62, .15)
    return np.array([.17 + .07 * load + .03 * pull, .06 - .05 * pull, .05 + .05 * load, .012 - .020 * load + .012 * pull, -.045 - .030 * load, .0, .06, .05 * wave(t, 1), .03,
        .02 + .05 * load, -.34 + .16 * bump(t, .80, .14), .10 * load, .02, L[0], L[1], L[2], .0, R[0], R[1], R[2]])


C0, M0 = cai_go(0.), mari_go(0.); CS, MS = C0.copy(), M0.copy()
CS[:12] = (.40, -.05, -.05, .0, -.075, -.01, .14, 0, .0, .22, -.05, 0); MS[:12] = (.18, .04, .06, -.01, -.06, 0, .06, 0, .02, .04, -.34, .05)


def mirror(v):
    """Thế của người đứng bên kia: đổi trái và phải."""
    v = np.array(v, float); s = A(1, -1, -1, -1, 1, 1, 1, -1, -1, 1, -1, -1); return np.concatenate([v[:12] * s, v[16:], v[12:16]])


def carys_go(t, k):
    """Dì khỏe hơn cháu: lưng thẳng hơn, bước cùng chân với Mari, mắt trông chừng cả hai."""
    R = foot(t, .40, .66, .16, STEP / k, .050, .45); L = foot(t, .90, 1.16, .16, STEP / k, .050, .45); load = bump(t, .17, .12); pull = bump(t, .62, .15)
    return np.array([.13 + .05 * load + .03 * pull, .26 + .05 * pull, -.05 - .04 * load, -.010 + .016 * load - .010 * pull, -.040 - .022 * load, .0, .05, -.05 * wave(t, 1), -.02,
        .02 + .04 * load, .06 - .20 * bump(t, .55, .16), -.08 * load, .02, L[0], L[1], L[2], .0, R[0], R[1], R[2]])


def feet(v, L, R): v = np.array(v, float); return np.concatenate([v, L, R])


# ---- trên cát: thử một mình, chờ, dì tới
YG, ZG = -.92 + .125, -.60      # hông Cai khi ngồi bệt
CG = A(.36, 0, -.10, .02, YG, ZG, -.20, 0, 0, .40, -.10, -.10, .05, .34, 0, -.25, *C0[16:])      # ngồi bệt, gục đầu
MG = A(.34, -.20, .10, -.01, -.50, -.70, .10, -.05, 0, .10, -.45, .08, .03, -.18, 0, 0, .0, -.74, 0, 1.05)      # quỳ gối phải sát bên anh


def with_(v, **k):
    """v với vài số đổi đi: b gập, y xoay, z nghiêng; hx hy hz hông; hb hông gập; nx ny nz đầu."""
    v = np.array(v, float); n = dict(b=0, y=1, z=2, hx=3, hy=4, hz=5, hb=6, nx=9, ny=10, nz=11)
    for q, x in k.items(): v[n[q]] = x
    return v


def cai_thu(t):
    """Gượng theo cô được nửa người, run lên, rồi rơi phịch xuống."""
    x = t * THU; B = [CG, with_(CG, b=.42, nx=.24, ny=.20), with_(CG, b=.72, y=.05, z=.02, hz=ZG + .02, hb=.12, nx=-.10, ny=.05, nz=0), with_(CG, b=.86, y=.06, z=.04, hx=.04, hy=-.50, hz=-.42, hb=.34, nx=-.30, ny=0, nz=0), with_(CG, b=.88, y=.05, z=.06, hx=.05, hy=-.46, hz=-.39, hb=.34, nx=-.22, ny=0, nz=.05),
        with_(CG, b=.80, y=.02, z=.10, hx=.05, hy=-.66, hz=-.52, hb=.20, nx=.05, ny=.05, nz=.1), with_(CG, b=.56, z=.02, hx=.03, hy=YG - .004, hz=ZG - .01, hb=-.10, nx=.62, ny=0, nz=.05), with_(CG, b=.30, nx=.26, ny=-.05), CG, CG]
    v = np.array(kf(x, [0, .8, 1.5, 2.35, 3.0, 3.25, 3.46, 3.95, 4.8, THU], B)); j = pulse(x, 2.1, 2.5, 2.95, 3.1); v[4] += .006 * j * wave(x * 5.5); v[9] += .03 * j * wave(x * 6.5, 1, .2); b = wave((x - 4.4) / 1.45) * smooth(4.4, 5.2, x) * smooth(THU, THU - .5, x); v[0] += .035 * b; v[9] -= .03 * b; return v


def mari_thu(t):
    """Chống một chân, gồng lưng kéo; bàn chân phải lún rồi trượt dài ra sau, cô khuỵu gối. Thở, rồi ngoái về phía làng mà gọi."""
    x = t * THU; B = [MG, with_(MG, b=.30, nx=.0, ny=-.50), with_(MG, b=.46, y=-.05, hy=-.51, hz=-.68, hb=.16, nx=-.12, ny=-.30, nz=.05), with_(MG, b=.46, y=.02, z=.12, hx=.01, hy=-.35, hz=-.48, hb=.16, nx=-.20, ny=-.20, nz=0), with_(MG, b=.34, y=.04, z=.16, hx=.02, hy=-.31, hz=-.45, hb=.10, nx=-.34, ny=-.10, nz=.05),
        with_(MG, b=.62, y=0, z=.10, hx=.01, hy=-.44, hz=-.55, hb=.30, nx=.0, ny=-.1, nz=.1), with_(MG, b=.70, y=-.05, z=.06, hy=-.53, hz=-.68, hb=.26, nx=.30, ny=-.10, nz=.05), with_(MG, b=.44, nx=.16, ny=-.50), with_(MG, b=.30, nx=.02, ny=-.60), with_(MG, b=.16, y=.30, z=.02, hy=-.49, hb=.02, nx=-.16, ny=.95, nz=-.05), with_(MG, b=.18, y=.30, z=.02, hy=-.49, hb=.03, nx=-.10, ny=.98, nz=-.05), MG]
    v = np.array(kf(x, [0, .8, 1.5, 2.35, 3.0, 3.25, 3.50, 4.0, 4.9, 5.55, 6.8, THU], B)); j = pulse(x, 2.1, 2.5, 2.95, 3.1); v[4] += .005 * j * wave(x * 5.5, 1, .1)
    s = smooth(1.15, 1.75, x); d = smooth(2.98, 3.42, x); sink = .012 * pulse(x, 2.3, 2.95, 3.1, 3.4); z = -.74 + .38 * s - .38 * d; v[16:] = (.03 * d * (1 - smooth(3.6, 4.6, x)), z, .075 * np.sin(PI * s) - sink, 1.05 * (1 - s) + .30 * pulse(x, 2.4, 2.95, 2.96, 3.0) + 1.05 * smooth(2.98, 3.36, x)); return v


def cai_cho(t): b = wave(t); return CG + A(.045 * b, 0, 0, 0, .003 * b, 0, 0, 0, 0, -.05 * b, .04 * wave(t, 1, .3), 0, *[0] * 8)
def mari_cho(t): b = wave(t, 1, .1); return MG + A(.030 * b, .02 * wave(t, 1, .4), 0, 0, 0, 0, 0, 0, 0, -.02 * b, .10 * wave(t, 1, .55), 0, *[0] * 8)


def cai_den(t):
    """Dì luồn tay sau lưng thì anh hơi nảy lên, ngước nhìn người lạ rồi lại gục."""
    x = t * DEN; g = pulse(x, 2.0, 2.5, 2.9, 3.6); e = pulse(x, 1.2, 1.9, 3.0, 4.0); v = cai_cho(x / CHO); v[:12] += A(-.10 * g, 0, .02 * g, 0, .010 * g, .01 * g, 0, 0, 0, -.42 * e, -.38 * e, .06 * e); w = smooth(DEN - .8, DEN, x); return v * (1 - w) + CG * w


def mari_den(t):
    """Nhìn dì mừng rỡ, xê người lấy lại thế, gật đầu."""
    x = t * DEN; e = pulse(x, .2, .7, 3.0, 3.6); g = pulse(x, 2.7, 3.2, 3.6, 4.2); n = pulse(x, 4.4, 4.7, 4.8, 5.1); v = mari_cho(x / CHO); v[:12] += A(-.08 * e + .08 * g, 0, 0, 0, .012 * g, .02 * g, 0, 0, 0, -.22 * e + .16 * n, -.28 * e, 0); w = smooth(DEN - .7, DEN, x); return v * (1 - w) + MG * w


YG2 = with_(mirror(MG), y=.30, nx=.05, ny=.32)
def carys_cho(t, k): b = wave(t, 1, .2); return YG2 + A(.028 * b, 0, 0, 0, 0, 0, 0, 0, 0, -.02 * b, .05 * wave(t), 0, *[0] * 8)      # nằm dưới diu_den và diu_day khi hai động tác nối nhau
def carys_stand(): return A(.10, 0, 0, 0, -.020, 0, .02, 0, 0, .12, .25, 0, .02, .02, 0, 0, .02, -.04, 0, 0)
def carys_den(t, k):
    """Đứng khựng lại, quỳ xuống bên phải anh, một tay nắm bắp tay, một tay luồn sau lưng, nói với cháu, rồi sửa lại thế."""
    x = t * DEN; S = carys_stand(); D = with_(S, b=.42, hy=-.24, hz=-.34, hb=.22, nx=-.05, ny=.40); K = YG2; B = [S, with_(S, b=.22, hy=-.05, nx=.2, ny=.45), D, with_(K, b=.40, nx=.0, ny=.55), with_(K, b=.44, y=.28, hz=-.68, nx=-.02, ny=.40), with_(K, b=.30, nx=-.14, ny=.62), with_(K, b=.30, nx=-.12, ny=.60), with_(K, b=.38, nx=.08, ny=.35), K]
    v = np.array(kf(x, [0, .25, .75, 1.35, 2.3, 3.1, 4.2, 5.0, DEN], B)); s = smooth(.15, .85, x); q = smooth(.75, 1.25, x)      # gối trái, phía anh, lùi về sau mà quỳ; chân phải lùi theo
    v[12:16] = S[12:16] * (1 - s) + K[12:16] * s + A(0, 0, .06 * np.sin(PI * s), .25 * np.sin(PI * s)); v[16:] = S[16:] * (1 - q) + K[16:] * q + A(0, 0, .035 * np.sin(PI * q), 0); return v


# ---- một, hai, ba: cùng đứng dậy
ONE, TWO, UP = .35, 1.25, 2.20      # giây
def rock(x): return pulse(x, ONE - .1, ONE + .22, ONE + .32, TWO - .15), pulse(x, TWO - .05, TWO + .25, TWO + .38, UP - .12)


def cai_day(t):
    """Nhún theo tiếng một, tiếng hai; tiếng ba thì dồn sang chân phải mà lên."""
    x = t * DAY; T = [0, UP - .25, UP, UP + .55, UP + 1.15, UP + 1.95, DAY]
    B = [CG[:12], (.52, 0, -.06, .02, YG, ZG, -.12, 0, 0, .26, 0, -.05), (.76, .03, -.03, .02, YG + .02, ZG + .03, .12, 0, 0, -.12, .03, 0), (.86, .04, -.05, .01, -.50, -.40, .34, 0, .02, -.28, 0, 0), (.66, .02, -.07, .0, -.23, -.14, .28, 0, 0, -.14, 0, 0), (.46, -.04, -.08, -.01, -.10, -.02, .18, 0, 0, .30, -.05, .03), C0[:12]]
    b = np.array(kf(x, T, B)); r1, r2 = rock(x); b += (r1 * .7 + r2) * A(.20, 0, 0, 0, .010, .02, .06, 0, 0, -.16, 0, 0); s = smooth(UP + .55, UP + 1.95, x); L = A(.05, .34, 0, -.25) * (1 - s) + C0[12:16] * s; L[3] += .45 * np.sin(PI * s); L[2] += .004 * np.sin(PI * s); return np.concatenate([b, L, C0[16:]])


def lift_day(t, M_, lag=0.):
    """Người đỡ bên trái Cai: đặt bàn chân phải lên trước, ngực áp sát anh, nâng bằng chân. Bên kia thì soi gương (mirror)."""
    x = t * DAY - lag; T = [0, UP - .25, UP, UP + .55, UP + 1.15, UP + 1.95, DAY]
    B = [MG[:12], (.44, -.12, .08, -.01, -.50, -.69, .14, 0, 0, .0, -.40, .05), (.52, -.05, .08, -.01, -.49, -.65, .18, 0, 0, -.14, -.28, .03), (.44, .02, .10, .01, -.32, -.44, .16, 0, 0, -.18, -.25, 0), (.30, .04, .11, .02, -.16, -.17, .10, 0, 0, -.08, -.28, 0), (.20, .04, .08, .01, -.07, -.01, .07, 0, 0, .04, -.40, .05), M_[:12]]
    b = np.array(kf(x, T, B)); r1, r2 = rock(x); b += (r1 * .7 + r2) * A(.10, .04, 0, 0, .012, .02, .04, 0, 0, -.12, .05, 0); s = smooth(UP - .30, UP + .22, x); q = smooth(UP + .60, UP + 1.15, x); q2 = smooth(UP + 1.15, UP + 1.75, x)
    L = A(.03, -.18, 0, 0) * (1 - q) + M_[12:16] * q + A(0, 0, .035, 0) * np.sin(PI * q); R = A(.0, -.74, 0, 1.05) * (1 - s) + A(0, -.36, 0, 0) * s * (1 - q2) + M_[16:] * s * q2 + A(0, 0, .075, 0) * np.sin(PI * s) + A(0, 0, .03, 0) * np.sin(PI * q2); return np.concatenate([b, L, R])


def mari_day(t): return lift_day(t, M0)
def carys_day(t, k):
    w = smooth(0, .6, t * DAY); v = mirror(lift_day(t, mirror(carys_go(0., k)), .05)); d = YG2 - mirror(MG); v = v + d * (1 - w); v[1] += .22 * w * smooth(DAY, UP + 1.6, t * DAY); return v


# ---- đỡ ngồi xuống ghế
HY = .92
def seated(t=0.):
    b = wave(t); return np.array([.34 + .030 * b, -.06, .07, 0, -HY + SEAT / .9888 + .105, -.43 - BACK, -.02, 0, 0, .34 - .03 * b + .10 * bump(t, .5, .08), -.12 + .05 * wave(t, 1, .3), .10, .07, .20 - BACK, 0, -.10, .02, -.055 - BACK, 0, 0])
def cai_ngoi(t):
    """Lùi chạm ghế, hạ dần giữa hai người, đoạn cuối buông người, rồi mới thở ra."""
    e = seated(); T = [0, .12, .26, .42, .52, .60, .72, 1]
    back = A(*[0] * 5, 1, *[0] * 6) * BACK; B = [C0[:12], CS[:12] - back * .45, (.58, -.10, -.08, .0, -.12, -.10 - BACK, .26, 0, 0, .10, -.30, 0), (.78, -.14, -.10, 0, -.26, -.30 - BACK, .34, 0, .02, -.05, -.20, 0), (.70, -.10, -.06, 0, e[4] + .035, -.42 - BACK, .24, 0, .02, -.20, -.05, 0), (.42, -.04, .0, 0, e[4] - .008, -.43 - BACK, .04, 0, 0, .34, 0, .05), (.26, -.04, .06, 0, e[4], -.43 - BACK, -.06, 0, 0, -.22, .10, .12), e[:12]]
    b = np.array(kf(t, T, B)); s = smooth(.05, .16, t); q = smooth(.44, .64, t); R = C0[16:] * (1 - s) + e[16:] * s + A(0, 0, .03, 0) * np.sin(PI * s); u = smooth(.17, .26, t); L1 = A(.05, -.02 - BACK, 0, .10); L = C0[12:16] * (1 - u) + L1 * u; L = L * (1 - q) + e[12:16] * q; L[2] += .012 * np.sin(PI * q); return np.concatenate([b, L, R])


def mari_ngoi(t):
    T = [0, .12, .26, .42, .52, .60, .72, .86, 1]
    B = [M0[:12], MS[:12], (.30, -.10, .06, -.01, -.10, -.02, .12, -.05, 0, .06, -.50, .05), (.44, -.18, .06, -.02, -.24, -.08, .22, -.08, 0, .02, -.50, .08), (.52, -.22, .05, -.02, -.31, -.12, .28, -.10, 0, .0, -.50, .10), (.54, -.24, .05, -.02, -.33, -.13, .28, -.10, 0, .02, -.55, .12), (.46, -.26, .02, -.02, -.24, -.10, .22, -.10, 0, .04, -.60, .12), (.22, -.22, .0, 0, -.06, -.02, .10, -.08, 0, .16, -.62, .08), (.05, -.12, 0, .01, -.014, 0, .02, -.04, .02, .16, -.50, .05)]
    B = [np.array(r, float) - A(*[0] * 5, 1, *[0] * 6) * BACK * n for r, n in zip(B, (0, .5, 1, 1, 1, 1, .95, .35, 0))]
    b = np.array(kf(t, T, B)); s = smooth(.03, .15, t); q = smooth(.15, .27, t); L = M0[12:16] * (1 - s) + A(.05, .14 - BACK, 0, 0) * s + A(0, 0, .035, 0) * np.sin(PI * s); R = M0[16:] * (1 - q) + A(.03, -.12 - BACK, 0, .10) * q + A(0, 0, .035, 0) * np.sin(PI * q); w = smooth(.80, .92, t); L = L * (1 - w) + A(.02, .05, 0, 0) * w + A(0, 0, .03, 0) * np.sin(PI * w); w2 = smooth(.72, .83, t); R = R * (1 - w2) + A(.02, -.04, 0, 0) * w2 + A(0, 0, .04, 0) * np.sin(PI * w2); return np.concatenate([b, L, R])


def carys_ngoi(t, k): w = smooth(.0, .10, t); v = mirror(mari_ngoi(t)); v[1] += .22 * pulse(t, 0, .10, .44, .56); return carys_go(0., k) * (1 - w) + v * w


def alone(t): b = wave(t); v = CS.copy(); v[:12] = (.40 + .03 * b, -.10, .08, -.045, -.065 - .006 * b, -.01, .14, 0, .06, .26 - .04 * b, -.05 + .06 * wave(t, 1, .3), .04); v[12:] = (.05, .06, 0, .22, .02, -.05, 0, 0); return v


def body(m, v, near=0., up=0.):      # near: hông xa nhau, vai tựa vào nhau
    p = m.pose(); m.trunk(p, v[0], v[1], v[2] - .07 * near, v[3:6] - A(.02, 0, 0) * near, v[6], v[7], v[8], v[9:12] + A(0, 0, .05) * near); low = .7 * up * smooth(.35, .62, -v[4])
    for S, g, i, yaw in (('L', 1, 12, .26), ('R', -1, 16, .18)): m.leg(p, S, v[i], v[i + 1], v[i + 2], v[i + 3], yaw=yaw, knee=(g * (.10 + yaw * .6 + .10 * low), low, 1 - .7 * low))      # up: ngồi bệt thì gối co lên trời, không xoãi ra hai bên
    return p


class Pair:
    """Cai, Mari và Carys trong một khung. Ai nướng động tác thì đưa Mover của mình vào, hai người kia là thân mẫu cùng cỡ."""
    def __init__(s, cai=None, mari=None, carys=None):
        s.c = cai or Mover(Human(1.76, headk=1.12, wide=1.0, limb=1.04, seed=2)); s.m = mari or Mover(Human(1.62, fem=1., headk=1.09, wide=.92, limb=.88, bust=.50, leg=1.0, seed=418, full=False)); s.a = carys
    BODY = dict(diu_thu=(cai_thu, mari_thu, THU), diu_cho=(cai_cho, mari_cho, CHO), diu_den=(cai_den, mari_den, DEN), diu_day=(cai_day, mari_day, DAY), diu_di=(cai_go, mari_go, SECS), diu_ngoi=(cai_ngoi, mari_ngoi, NGOI))
    AUNT = dict(diu_cho=carys_cho, diu_den=carys_den, diu_day=carys_day, diu_di=carys_go, diu_ngoi=carys_ngoi)
    LOOPS = ('diu_cho', 'diu_di')

    def ribs(s, p, w=1., t=0.):      # tay phải ôm sườn trái
        G, o = p.glob('chest'); k = s.c.k; q = (o + G @ (A(-.050, -.060, .168) * k)) / k; ax = unit(G @ A(.86, .10, .16)); pl = unit(G @ A(-.05, -.60, -.80))
        if w >= 1: s.c.hand(p, 'R', q, (-.9, -.35, .15), along=ax, palm=pl, curl=.32); return
        return q, ax, pl

    def spear(s, p, name, t):
        """Tay phải Cai không buông cây thương: buông thõng, đuôi thương chạm đất ở sau lưng. Ngồi bệt thì nắm tay và cán nằm trên cát cạnh hông."""
        c, k = s.c, s.c.k; sh = p.glob('armR')[1]; h = p.glob('hips')[1]; low = smooth(.50, .22, h[1]); sit = smooth(.62, .50, h[1]) * (name == 'diu_ngoi'); beat = .025 * bump(t, .17, .12) if name == 'diu_di' else 0.
        hang = sh + A(-.050, -.500, .035 + beat) * k; hang[0] = hang[0] * (1 - sit) + min(hang[0], -.335) * sit; down = A(-.300, .055, h[2] + .06); g = hang * (1 - low) + down * low; g[1] = max(g[1], .055)
        r = np.clip((g[1] - .018) / BUTT, -.95, .95); a = -.05 + .11 * sit; u = A(np.sin(a) * np.sqrt(1 - r * r), r, np.cos(a) * np.sqrt(1 - r * r)); c.grip(p, 'R', g / k, u, (0, 1, 0), elbow=(-.6, .1, -.9)); return p

    def both(s, name, t):
        """Thế của Cai và Mari trong khung chung, đã đủ tay."""
        fc, fm, secs = s.BODY[name]; c, m = s.c, s.m; kc, km = c.k, m.k
        off = smooth(.66, .80, t) if name == 'diu_ngoi' else 0.; let = smooth(.72, .90, t) if name == 'diu_ngoi' else 0.; pc, pm = body(c, fc(t), 1 - off, up=float(name != 'diu_ngoi')), body(m, fm(t), let - 1)
        # tay trái Cai quàng sau gáy Mari, cổ tay vắt qua vai bên kia
        pc.turn('claviL', 0, .10 * (1 - off), .16 * (1 - off)); G, o = pm.glob('clavi' + 'L'); a = pm.glob('armL')[1] + SIDE; W = a + A(.000, .030, .030); al, pl = unit(A(.10, -.62, .78)), unit(A(-.10, -.78, -.62)); el = A(.0, .05, -1.)
        if off:
            Q, th = pc.glob('shinL'); R2, th2 = pc.glob('thighL'); lap = th * .62 + th2 * .38 + A(.01, .100, .0); W = W * (1 - off) + lap * off + A(.05, .10, .10) * np.sin(PI * off); al = unit(al * (1 - off) + A(-.15, -.25, .95) * off); pl = unit(pl * (1 - off) + A(0, -1, -.2) * off); el = el * (1 - off) + A(.8, -.2, -.8) * off
        c.hand(pc, 'L', W / kc, el, along=al, palm=pl, curl=.38)
        s.spear(pc, name, t)
        # tay phải Mari vòng sau lưng Cai, giữ thắt lưng bên kia
        G, o = pc.glob('spine'); at = o + G @ (A(-.020, .000, -.146) * kc) - SIDE; ax = unit(G @ A(-.93, .02, .28)); pl = unit(G @ A(.25, .05, 1.)); hang = pm.glob('armR')[1] + A(-.115, -.43, .06); w = 1 - let; pm.turn('claviR', 0, .12 * w, 0)
        m.hand(pm, 'R', (at * w + hang * (1 - w) + A(-.02, .02, -.10) * 4 * w * (1 - w)) / km, A(-.1, -.7, -1.), along=unit(ax * w + A(-.05, -1, .15) * (1 - w)), palm=unit(pl * w + A(1, 0, 0) * (1 - w)), curl=.34)
        # tay trái Mari giữ cổ tay Cai trên vai mình; lúc gọi dì thì đưa lên khum bên miệng; lúc cúi đỡ anh ngồi thì buông ra, chống tay lên đùi mình, anh ngồi yên rồi mới đứng thẳng, thả tay
        H, h = pc.glob('handL'); F, f = pc.glob('foreL'); let2 = smooth(.80, .94, t) if name == 'diu_ngoi' else 0.; u = unit(h - f); at = h + A(.060, -.105, .070) - SIDE; hang = pm.glob('armL')[1] + A(.115, -.43, .06); w = 1 - let2; al, pl, el = A(-.45, .85, -.15), A(-.25, -.10, -1), A(.65, -.9, -.2); cu = .62
        if name == 'diu_thu':
            q = pulse(t * THU, 4.9, 5.55, 6.7, 7.4)
            if q: Gh, oh = pm.glob('head'); mo = oh + Gh @ (A(.085, -.105, .115) * km); at = at * (1 - q) + mo * q + A(.05, 0, .10) * 4 * q * (1 - q); al = al * (1 - q) + Gh @ A(-.12, .70, .62) * q; pl = pl * (1 - q) + Gh @ A(-.95, -.05, -.25) * q; el = el * (1 - q) + A(.8, -.7, -.1) * q; cu = cu * (1 - q) + .30 * q
        if name == 'diu_ngoi':
            q = smooth(.40, .56, t); T0, o0 = pm.glob('thighL'); o1 = pm.glob('shinL')[1]; C, _o = pm.glob('chest'); th = unit(o1 - o0); up_ = A(.25, 1, .1); up_ = unit(up_ - th * (up_ @ th)); on = o0 + (o1 - o0) * .66 + up_ * .125 * km - th * .06; at = at * (1 - q) + on * q + A(.10, .0, .16) * 4 * q * (1 - q)
            al = al * (1 - q) + unit(th + A(-.35, 0, 0)) * q; pl = pl * (1 - q) - up_ * q; el = el * (1 - q) + A(1., .1, -.5) * q; cu = .62 * (1 - q) + .22 * q
        fr = pm.glob('chest')[0] @ A(.10, 0, .12) * 4 * w * (1 - w)
        m.hand(pm, 'L', (at * w + hang * (1 - w) + fr) / km, el * w + A(.65, -.9, -.2) * (1 - w), along=unit(al * w + A(.05, -1, .15) * (1 - w)), palm=unit(pl * w + A(-1, 0, 0) * (1 - w)), curl=cu * w + .3 * (1 - w))
        if name != 'diu_ngoi' or w > .01: pm.ne = .24 * w
        return pc, pm

    def aunt(s, name, t):
        """Thế của Carys: tay trái luồn sau lưng Cai, trên tay Mari; tay phải nắm bắp tay phải của anh. Trong khung của chính cô."""
        m, k, kc = s.a, s.a.k, s.c.k; pc = s.both(name, t)[0]; x = t * DEN; first = name == 'diu_den'; last = name == 'diu_ngoi'
        back = smooth(1.75, 2.75, x) if first else 1 - smooth(.72, .90, t) if last else 1.; hold = smooth(1.05, 1.75, x) if first else 1 - smooth(.42, .58, t) if last else 1.; p = body(m, s.AUNT[name](t, k), back)
        # tay trái
        G, o = pc.glob('chest'); at = o + G @ (A(-.010, .055, -.232) * kc) - SIDE2; ax = unit(G @ A(.95, -.12, .16)); pl = unit(G @ A(-.15, .05, 1.)); hang = p.glob('armL')[1] + A(.10, -.44, .08) * k; w = back; p.turn('claviL', 0, -.12 * w, 0)
        m.hand(p, 'L', (at * w + hang * (1 - w) + A(-.06, -.04, -.16) * 4 * w * (1 - w)) / k, A(.1, -.6, -1.), along=unit(ax * w + A(.05, -1, .15) * (1 - w)), palm=unit(pl * w + A(-1, 0, 0) * (1 - w)), curl=.34)
        # tay phải
        e, a = pc.glob('foreR')[1], pc.glob('armR')[1]; at = e * .66 + a * .34 + A(-.080, -.030, .095) - SIDE2; hang = p.glob('armR')[1] + A(-.10, -.44, .08) * k; w = hold; al, pl, el, cu = A(.85, .25, .10), A(.25, -.05, -1.), A(-1., -.6, .15), .62; rest = A(-.05, -1, .15), A(1, 0, 0), A(-.6, -.8, -.4), .32
        if last:      # như Mari: chống tay lên đùi mình, anh ngồi yên rồi mới đứng thẳng
            q = smooth(.40, .56, t); w = 1 - smooth(.80, .94, t); o0 = p.glob('thighR')[1]; o1 = p.glob('shinR')[1]; th = unit(o1 - o0); up_ = A(-.25, 1, .1); up_ = unit(up_ - th * (up_ @ th)); on = o0 + (o1 - o0) * .66 + up_ * .125 * k - th * .06; at = at * (1 - q) + on * q + A(-.10, .0, .16) * 4 * q * (1 - q)
            al = al * (1 - q) + unit(th + A(.35, 0, 0)) * q; pl = pl * (1 - q) - up_ * q; el = el * (1 - q) + A(-1., .1, -.5) * q; cu = .62 * (1 - q) + .22 * q
        fr = p.glob('chest')[0] @ A(-.08, 0, .12) * 4 * w * (1 - w)
        m.hand(p, 'R', (at * w + hang * (1 - w) + fr) / k, el * w + rest[2] * (1 - w), along=unit(al * w + rest[0] * (1 - w)), palm=unit(pl * w + rest[1] * (1 - w)), curl=cu * w + rest[3] * (1 - w)); p.ne = .24 * back; return p


def pain(p, t, amt):
    """Nhăn mặt vì đau, chỉ bằng xương mặt."""
    sk = p.sk
    for S, g in (('L', 1), ('R', -1)):
        for n, d in (('brow_T_%s_003', (-1.6, -1.6, .3)), ('brow_T_%s_002', (-1.0, -.8, 0)), ('brow_B_%s_003', (-1.4, -1.8, .3)), ('lips_%s', (1.6, -.6, -.4)), ('cheek_T_%s_001', (0, 1.4, .3))):
            b = n % S
            if sk.has(b): p.move(b, *(A(g, 1, 1) * A(*d) * .001 * amt))
        if sk.has('lid' + S): p.turn('lid' + S, .34 * amt, 0, 0)
    if sk.has('jaw'): p.turn('jaw', .05 + .05 * amt, 0, 0)
    return p


SAT = dict(diu_thu=lambda t: .75 - .25 * pulse(t * THU, 1.5, 2.6, 3.1, 3.46), diu_cho=lambda t: .75, diu_den=lambda t: .75, diu_day=lambda t: .75 - .75 * smooth(UP + .1, UP + 1.6, t * DAY), diu_di=lambda t: 0., diu_ngoi=lambda t: smooth(.30, .56, t))
HURT = dict(diu_thu=lambda t: .35 + .65 * pulse(t * THU, 1.5, 2.3, 3.6, 4.6), diu_cho=lambda t: .4 + .15 * wave(t), diu_den=lambda t: .4 + .5 * pulse(t * DEN, 2.0, 2.5, 2.9, 3.6), diu_day=lambda t: .4 + .6 * pulse(t * DAY, UP - .2, UP + .3, UP + 1.3, DAY - .4), diu_di=lambda t: .35 + .65 * bump(t, .17, .12) + .4 * bump(t, .62, .12), diu_ngoi=lambda t: .4 + .6 * pulse(t, .26, .42, .62, .74))


def cai_clips(m, C):
    from phim import cloak; d = Pair(cai=m); low = ('diu_thu', 'diu_cho', 'diu_den', 'diu_day'); m.sk.meta['nam'] = list(low) + [n for n in m.sk.meta.get('nam', []) if n not in low]      # áo choàng nằm trên cát sau lưng: dựng sẵn trong động tác
    def sh(p, **q): p = m.skirts(p, **q); return cloak(m, p, -1.) if q.get('floor') else p
    m.sk.meta['duo'] = [float(x) for x in SIDE]; m.sk.meta['sit']['diu_ngoi'] = m.sk.meta['sit']['dau_ngoi'] = (.43 + BACK) * m.k; m.sk.meta['speed']['diu_di'] = STEP / SECS; m.sk.meta['speed']['dau_di'] = STEP * .8 / (SECS * 1.1)
    for n, (_, _, secs) in d.BODY.items():
        C.bake(n, lambda t, n=n: sh(pain(d.both(n, t)[0], t, HURT[n](t)), sat=SAT[n](t), floor=n not in ('diu_di', 'diu_ngoi')), secs, n in d.LOOPS, fps=60 if n == 'diu_di' else 30)

    def own(f, sat, seat_=False):
        def g(t):
            p = body(m, f(t)); d.spear(p, 'diu_ngoi', 1.) if seat_ else d.ribs(p); a = p.glob('armL')[1]
            if seat_: Q, th = p.glob('shinL'); R2, th2 = p.glob('thighL'); m.hand(p, 'L', (th * .62 + th2 * .38 + A(.01, .100, 0)) / m.k, (.8, -.2, -.8), along=unit(A(-.15, -.25, .95)), palm=unit(A(0, -1, -.2)), curl=.38)
            else: m.hand(p, 'L', a / m.k + A(.10, -.45, .10 + .05 * wave(t, 1, .3)), (.6, -.1, -1), curl=.4)
            return sh(pain(p, t, .35 + .3 * bump(t, .2, .12)), sat=sat)
        return g
    C.bake('dau_ngoi', own(seated, 1., True), 3.4); C.bake('dau_dung', own(alone, 0.), 3.4); C.bake('dau_di', own(lambda t: cai_go(t, 1.), 0.), SECS * 1.1, fps=60)


def aside(p, g=1):      # váy phía Cai ép vào, không trùm lên chân anh. g: 1 người bên trái anh, -1 bên phải
    for i, w in ((3, .5), (4, 1.), (5, .7)):
        b = 'sk%da' % (i if g > 0 else 5 - i)
        if p.sk.has(b): p.R[b] = eul(0, 0, g * getattr(p, 'ne', 0.) * w) @ p.R.get(b, I3)
    return p


def says(p, t, beats, *spans):
    """Hàm và môi động trong những quãng có lời (giây đã chia cho độ dài)."""
    w = max([pulse(t, a, a + .02, b - .02, b) for a, b in spans] + [0.])
    if w > .01:
        if p.sk.has('jaw'): p.turn('jaw', .15 * w * np.sin(PI * (t * beats % 1.)) ** 2 * (.7 + .3 * np.sin(TAU * t * beats * .37)), 0, 0)
        if hasattr(p.sk, 'face'): import xuong; xuong.lips(p, t, beats, w, 1.)
    return p


# quãng có lời, giây: scripts/duo.gd phát lời đúng những lúc này
TALK = dict(diu_thu=((.2, 1.9), (3.9, 5.0), (5.5, 6.9)), diu_day=((ONE, ONE + .4), (TWO, TWO + .4), (UP, UP + .5)))
TALK2 = dict(diu_den=((.5, 3.4), (4.2, 5.7)))
def spoken(p, n, t, secs, T): return says(p, t, secs * 2.6, *[(a / secs, b / secs) for a, b in T[n]]) if n in T else p


def mari_clips(m, C):
    d = Pair(mari=m)
    def skirted(p): return aside(m.skirts(p, sat=.8 * smooth(.10, .42, -p.t['hips'][1] / m.k), long=1.))      # khi cô thấp người, váy nằm trên đùi
    m.sk.meta["duo"] = [float(-x) for x in SIDE]; m.sk.meta['speed']['diu_di'] = STEP / SECS
    for n, (_, _, secs) in d.BODY.items(): C.bake(n, lambda t, n=n, secs=secs: spoken(skirted(d.both(n, t)[1]), n, t, secs, TALK), secs, n in d.LOOPS, fps=60 if n == 'diu_di' else 30)


def carys_clips(m, C):
    """Gọi trong tệp nặn của Carys sau common(...). Cần xương người và hai tay không."""
    d = Pair(carys=m); k = m.k; meta = m.sk.meta; meta['duo'] = [float(-x) for x in SIDE2]; meta.setdefault('speed', {})
    def skirted(p): return aside(m.skirts(p, sat=.45 * smooth(.10, .42, -p.t['hips'][1] / k), long=1.), -1)
    for n in d.AUNT: secs = d.BODY[n][2]; C.bake(n, lambda t, n=n, secs=secs: spoken(skirted(d.aunt(n, t)), n, t, secs, TALK2), secs, n in d.LOOPS, fps=60 if n == 'diu_di' else 30)
    run = dict(stride=.66, lift=.17, duty=.42, bob=.030, lean=.20, sway=.012, twist=.16, run=1., heel=.85); v = 3.0; C.bake('diu_chay', lambda t: m.go(t, **run), run['stride'] / run['duty'] * k / v, fps=60); meta['speed'].update(diu_di=STEP / SECS, diu_chay=v)


def carys_tam():
    """Thân tạm cho dì Carys tới khi có carys.res: người đàn bà dan_0 không xách giỏ, ghi ra ra/carys_tam.bin."""
    import people, os; common_, finish_ = people.common, Human.finish
    def common(m, C, *a, **q): common_(m, C, lambda p, t, mode: m.swing(p, t) if mode == 'walk' else [m.hand(p, S, p.glob('arm' + S)[1] / m.k + A(g * .10, -.46, .07), curl=.35) for S, g in (('L', 1), ('R', -1))], *a[1:], **q); carys_clips(m, C)
    def finish(h, path, C=None, *a, **q): b = h.sk.i('basket'); h.M.parts = [z for z in h.M.parts if z.w is None or z.w.shape[1] <= b or z.w[:, b].max() < .5]; return finish_(h, os.path.join(os.path.dirname(path), 'carys_tam.bin'), C, *a, **q)
    people.common, Human.finish = common, finish; people.dan_0()


if __name__ == '__main__': carys_tam()
