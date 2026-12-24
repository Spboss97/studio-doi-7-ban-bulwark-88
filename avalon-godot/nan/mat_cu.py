"""Nét mặt và xương đỡ khớp cho những thân nặn mặt bằng head.py (đồng đội, npc_01..10, dân làng), không cần hình mẫu.
hop(h, sk, mood): thay cho Clips(sk). Lần ghi động tác đầu tiên, khi người đã mặc xong, nó đặt trường cơ mặt theo chính xương mặt chuẩn,
thêm xương đỡ (xuong.them), rồi mỗi động tác đều có nét mặt: đứng thì khẽ cười và chớp nhướng, nói thì môi theo lời, đánh thì nghiến, trúng đòn và ngã thì nhăn."""
import os
from human import *
from moves import *
import nguoi159, zlib
# cơ của xuong.MUSC đặt ở đâu: tên cơ -> (xương mặt chuẩn, 0 đầu hay 1 đuôi)
AT = dict(mayT=('brow_B_L_002', 1), mayG=('brow_B_L_001', 1), mayN=('brow_B_L', 0), miD=('lid_B_L_001', 0), ma=('cheek_T_L', 1), canh=('nose_L', 1), mep=('lip_T_L_001', 1), moiT=('lip_T_L', 1), moiD=('lip_B_L', 1), cam=('chin_L', 0))


def co_mat(h):
    """Trường cơ mặt cho bộ 159: mỗi xương mặt nghe những cơ gần hai đầu nó."""
    import xuong
    sk, F = h.sk, h.sk.full; T = nguoi159.TAKES; k = h.hk; names = []; ms = []
    for S, g in xuong.SIDES:
        for nm, pa, i, rx, ry, amt, of in xuong.MUSC: b, e = AT[nm]; names.append(nm + S); ms.append((F.pos[b][e] * A(g, 1, 1), rx, ry, amt, of, g))
    def hx(p, of):
        w = []
        for c, rx, ry, amt, of_, g in ms:
            mid = abs(p[0]) < 1e-4; x = np.exp(-((((p[0] - c[0]) / (rx * (1.5 if mid else 1))) ** 2 + ((p[1] - c[1]) / ry) ** 2) ** 1.15)); w.append(x * amt * (of_ in (of, 'both')) * smooth(c[2] - .050, c[2] - .022, p[2]) * (.5 if mid else smooth(-.005, .005, p[0] * g)))
        return np.array(w)
    sk.face = k; sk.mus = names; sk.pullers = []; ride = {a for a, _ in F.riders}
    for n in nguoi159.FACE:
        if n.startswith(('face', 'teeth', 'tongue')) or T[n].startswith('lid'): continue
        a, b = F.pos[n]; wa, wb = (w / max(w.sum(), 1) / .85 for w in (hx(a, T[n]), hx(b, T[n]))); sk.pullers.append((n, a * k, b * k, wa, wb, n in ride))


def net(h, g):
    """Nét mặt cho từng động tác. g: cuoi, nheo, cau, lo, may."""
    import xuong
    fc = xuong.face; wv = wave
    def noi(p, t): fc(p, smile=g['cuoi'] + .15 * wv(t, 1), up=g['may'] * max(0, wv(t, 2, .1)) ** 2, squint=g['nheo'], frown=g['cau'], worry=g['lo']); xuong.lips(p, t, 9, .55, g['hat'])
    def dung(p, t): fc(p, smile=g['cuoi'] * .8 + .08 * wv(t, 1), squint=g['nheo'], up=.14 * max(0, wv(t, 2, .3)), frown=g['cau'], worry=g['lo'])
    def gang(p, t): s = np.sin(PI * np.clip(t, 0, 1)) ** .6; fc(p, frown=.9 * s + g['cau'] * (1 - s), squint=.6 * s, sneer=.7 * s, tension=.6 * s, smile=g['cuoi'] * .5 * (1 - s))
    def dau(p, t): s = smooth(0, .15, t); fc(p, frown=.7 * s, squint=.8 * s, worry=.5 * s, e=.6 * s)
    return {'idle': dung, 'talk': noi, 'walk': lambda p, t: fc(p, smile=g['cuoi'] * .5, squint=g['nheo'], frown=g['cau'], worry=g['lo']), 'run': lambda p, t: fc(p, frown=.35, squint=.35, tension=.4, o=.25), 'attack1': gang, 'skill': gang, 'hit': dau, 'die': dau, 'rise': lambda p, t: fc(p, frown=.6 * (1 - t), squint=.5 * (1 - t), tension=.5 * (1 - t), smile=g['cuoi'] * .8 * t),
            '*': lambda p, t: fc(p, smile=g['cuoi'] * .4, squint=g['nheo'] + .15, frown=g['cau'] + .1)}


def hop(h, mood=None):
    import xuong
    g = dict(cuoi=.25, nheo=.12, cau=0., lo=0., may=.35, hat=float(zlib.crc32(repr(sorted((mood or {}).items())).encode()) % 7)); g.update(mood or {})
    class Hop(xuong.Clips):
        def bake(s, name, fn, *a, **k):
            if not getattr(h.sk, 'them', False): co_mat(h); xuong.them(h)
            if os.environ.get('CHI') and name not in os.environ['CHI'].split(','): return
            super().bake(name, fn, *a, **k)
    return Hop(h.sk, net(h, g))
