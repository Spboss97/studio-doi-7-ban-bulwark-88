"""Bước một của năm người mới: chỉ có dáng người, đứng chữ T (tay dang ngang, chân rạng), mặc áo lót trơn. Soát lỗi xong mới may đồ (thi_dan.py).
Mỗi người một tầm vóc riêng; da liền một lớp từ cổ tới ngón chân, vải lót là lớp rời.   python3 than_t.py TÊN   [RAYS=8]   ra ra/t_TÊN.bin"""
import os, sys
import carys_than as cn
from carys_than import *
from mari import soft_face, _sculpt, FACE as BASE
import mau, mat_moi
H = mau.H; NU = (ct.THIGH_, ct.SHIN_, cn.UPPER, cn.LOWER)
import importlib.util as _u
_s = _u.spec_from_file_location('ct_goc', ct.__file__); _g = _u.module_from_spec(_s); _s.loader.exec_module(_g); NAM = (_g.THIGH_, _g.SHIN_, _g.UPPER, _g.LOWER)      # số đo chi của đàn ông, chưa bị carys_than sửa
cham = lambda q, a: tuple(tuple((t, x * a, b * a, o, f) for t, x, b, o, f in R) for R in q)
_c = _u.spec_from_file_location('cb_goc', ct.co_bap.__file__); _cb = _u.module_from_spec(_c); _c.loader.exec_module(_cb); CO = _cb.flesh      # thớ cơ đàn ông, carys_than đã tắt
P_ = {      # tầm vóc
    'chu_thanh': dict(tall=1.70, fem=1., headk=.965, wide=.98, limb=.93, leg=1., seed=711, chi=cham(NU, .97), R=[(.83, .152, .108, -.014), (.88, .188, .122, -.020), (.94, .188, .124, -.018), (1.00, .170, .116, -.008), (1.06, .148, .106, .004), (1.12, .136, .101, .008), (1.18, .138, .102, .004), (1.25, .152, .106, -.001), (1.32, .158, .104, -.010), (1.39, .146, .092, -.019), (1.44, .104, .075, -.024), (1.485, .056, .056, -.024)], nguc=.92, da='d9ab8e'),
    'chu_trang_suc': dict(tall=1.52, fem=1., headk=1.02, wide=1.02, limb=1.0, leg=.965, seed=723, chi=cham(NU, 1.06), R=[(.83, .166, .120, -.014), (.88, .206, .138, -.016), (.94, .208, .142, -.010), (1.00, .194, .140, .002), (1.06, .176, .132, .014), (1.12, .166, .124, .014), (1.18, .162, .118, .008), (1.25, .166, .114, .002), (1.32, .166, .108, -.008), (1.39, .150, .095, -.018), (1.44, .106, .077, -.024), (1.485, .057, .057, -.024)], nguc=.98, da='a86f48'),
    'linh_gac': dict(tall=1.83, fem=0., headk=.99, wide=1.04, limb=1.04, leg=1., seed=737, chi=NAM, R=None, da='bd8562'),
    'tre_trai': dict(tall=1.32, fem=0., headk=.885, wide=.90, limb=.90, leg=.965, seed=741, tre=1., chi=cham(NAM, .90), R=[(.83, .128, .096, -.010), (.88, .146, .106, -.012), (.94, .146, .108, -.010), (1.00, .138, .104, -.002), (1.06, .132, .102, .004), (1.12, .131, .100, .004), (1.18, .134, .100, .000), (1.25, .141, .101, -.005), (1.32, .142, .098, -.011), (1.39, .126, .086, -.018), (1.44, .090, .070, -.023), (1.485, .052, .052, -.024)], nguc=0., da='e0a988'),
    'tre_gai': dict(tall=1.38, fem=0., headk=.870, wide=.88, limb=.86, leg=.985, seed=753, tre=1., chi=cham(NAM, .86), R=[(.83, .126, .094, -.010), (.88, .144, .104, -.012), (.94, .143, .105, -.010), (1.00, .134, .100, -.002), (1.06, .127, .097, .003), (1.12, .126, .096, .003), (1.18, .130, .096, .000), (1.25, .137, .098, -.005), (1.32, .138, .095, -.011), (1.39, .122, .084, -.018), (1.44, .088, .069, -.023), (1.485, .050, .050, -.024)], nguc=0., da='d59a74'),
}


def khoi(h, tay=True):
    """Khối lớn theo bảng số đo của từng người, rồi nét nhỏ: xương đòn, rãnh lưng, bả vai."""
    q_ = P_[h.ten]; J, k, up = h.J, h.k, h.up; o = lambda *q: A(*q) * k; P = lambda x, y, z: A(x * k, up(y), z * k); rz = lambda a: rot((0, 0, 1), a); W = h.wide; T_, S__, UP_, LO_ = q_['chi']; ct.THIGH_, ct.SHIN_ = T_, S__
    ct.co_bap.flesh = CO if q_['R'] is None else (lambda *a, **k: None)
    if q_['R'] is None: return ct.torso(h) if tay else khong_tay(h, ct.torso(h))
    c = Clay(A(-.62 * k, .04, -.25 * k), A(.62 * k, up(1.56), .24 * k), .0045 * k); c.loft([(up(y), x * k, d * k, m * k) for y, x, d, m in q_['R']], 0, pw=2.2); be = 1 if q_.get('tre') else 0; s = .88 if be else 1.
    c.cone(J['clavi'] + o(.02, -.006, -.014), J['arm'] + o(-.006, -.004, 0), .039 * k * s, .040 * k * s, .042, sym=True); c.ball(J['arm'] + o(.006 * s, -.030 * s, 0), A(.044, .070, .049) * k * s, .030, turn=rz(.45), sym=True); c.ball(P(.076 * W, 1.340, -.076 * s), A(.058, .076, .026) * k * s, .045, turn=rz(-.18), sym=True)
    c.ball(P(.076, .905, -.074 * s), A(.078, .084, .054) * k * s, .040, sym=True); c.ball(P(0, .862, -.004), A(.054, .050, .074) * k * s, .045)
    if q_['nguc']: n = q_['nguc']; c.ball(P(.074, 1.283, .072), A(.067, .068, .062) * k * n, .034, turn=rz(.12), sym=True); c.ball(P(.090, 1.350, .046), A(.070, .060, .030) * k, .050, turn=rz(.35), sym=True)
    ct.legs(c, J, k, k); S_, E_, H_ = J['arm'], J['fore'], J['hand']; bd = A(.766, .643, 0)
    if tay: ct.stem(c, S_, E_, bd, UP_, k, .024); ct.stem(c, E_, H_, bd, LO_, k, .016); c.ball(E_ + bd * .007 * k * s + o(0, 0, -.031 * s), A(.011, .015, .011) * k * s, .014, turn=np.stack([bd, h.d, A(0, 0, 1)], 1), sym=True)
    n = h.napeclay; g = np.meshgrid(*c.ax, indexing='ij'); m = (g[1] > up(1.36)) & (np.abs(g[0]) < .23 * k) & (np.abs(g[2]) < .16 * k); q = np.stack([e[m] for e in g], 1); w = smooth(up(1.415), up(1.462), q[:, 1]) * smooth(.150, .100, np.abs(q[:, 0]) / k); c.d[m] = np.float32(c.d[m] * (1 - w) + n.at(q) * w); c.cone(P(.040, 1.488, -.036), P(.142 * W, 1.436, -.024), .024 * k * s, .024 * k * s, .040, sym=True); a_ = .55 if be else 1.

    def fine_(p):
        X = p / k - A(0, up(0) / k, 0); x, y, z = np.abs(X[:, 0]), X[:, 1], X[:, 2]; fr, bk = smooth(-.01, .02, z), smooth(.0, -.03, z); e = y - (1.446 + .16 * np.maximum(x - .02, 0) + .008 * np.sin(np.clip(x / .13, 0, 1) * PI)); on = smooth(.012, .026, x) * smooth(.160, .125, x) * fr
        r = on * (.0042 * np.exp(-(e / .0080) ** 2) - .0040 * np.exp(-((e - .021) / .014) ** 2)); r -= .0040 * np.exp(-(x / .011) ** 2 - ((y - 1.448) / .014) ** 2) * fr; r -= .0050 * np.exp(-(x / .014) ** 2) * bk * smooth(.96, 1.03, y) * smooth(1.44, 1.36, y); r += .0030 * np.exp(-((x - (.062 + .16 * (y - 1.27))) / .011) ** 2) * bk * smooth(1.24, 1.28, y) * smooth(1.41, 1.37, y); return r * a_
    c.bend(fine_); return c


def khong_tay(h, c):
    """Bỏ hai cánh tay khỏi khối, để làm vải lót."""
    J, k = h.J, h.k; x = np.abs(c.ax[0])[:, None, None]; y = c.ax[1][None, :, None]; c.d = np.maximum(c.d, np.float32(x - (.205 * h.wide + .02 * smooth(h.up(1.25), h.up(1.38), y)) * k)); return c


def lot(name):
    """Hình cắt vải lót: người lớn áo ba lỗ và quần tới gối; trẻ con áo cộc cổ cao và quần dài quá gối."""
    if not P_[name].get('tre'): return VEST0, SHORT0
    def ao(X, d): x, y, z = np.abs(X[:, 0]), X[:, 1], X[:, 2]; return (y > .900 + d) & (y < 1.448 + .25 * (x / .082) ** 7 - d) & (x < np.interp(y, [.90, 1.05, 1.22, 1.30, 1.36, 1.42, 1.50], [.26, .215, .178, .158, .146, .136, .130]) - d)
    def quan(X, d): x, y = np.abs(X[:, 0]), X[:, 1]; return (y < 1.012 - d) & (y > .440 + d) & (x < .30)
    return ao, quan


VEST0, SHORT0 = cn.vest_, cn.shorts_


def tao(name, toc=None):
    """Người đủ xương, mặt đã nặn; chưa có thân. Trả về (h, mm)."""
    q = P_[name]; h = Human(q['tall'], fem=q['fem'], headk=q['headk'], wide=q['wide'], limb=q['limb'], leg=q['leg'], bust=0., seed=q['seed']); h.ten = name; lc.sink(h, .024); F = dict(BASE, **MAT_[name]); H.sculpt = soft_face
    try: mm = mau.like(h, name, F, q['da'])
    finally: H.sculpt = _sculpt
    h.face_skin = [p for p in h.M.parts if p.stuff[0] == SKIN][0]; h.tone = mm.tone; h.mau_da = ''.join('%02x' % int(round(x * 255)) for x in np.clip(mm.tone, 0, 1)); return h, mm


MAT_ = {'chu_thanh': dict(iris='7f93a0', haircol='8a8580', lash=.25), 'chu_trang_suc': dict(iris='4a2f1c', haircol='1d1512', lash=.55), 'linh_gac': dict(iris='5a6a4a', haircol='3a2616', lash=.15), 'tre_trai': dict(iris='4f7f9a', haircol='9a6e3a', lash=.35), 'tre_gai': dict(iris='6b4a26', haircol='3a2418', lash=.45)}


def than(h):
    """Nặn thân, chân, tay."""
    cn.torso = khoi; cn.vest_, cn.shorts_ = lot(h.ten); lc.nape(h, h.tone); c = cn.body(h, h.mau_da); ct.foot(h, h.mau_da); h.hands(skin=h.mau_da, tris=6000); return c


def shape(name):
    import toc_moi
    h, mm = tao(name); toc_moi.TOC[name](h, mm); than(h); toc_moi.SAU.get(name, lambda h, mm: None)(h, mm); return h


if __name__ == '__main__':
    name = sys.argv[1]; h = shape(name); m = Mover(h, 0., {}); xuong.them(h); C = xuong.Clips(h.sk, {}); h.softly = lambda p, ao, was=h.softly: diu_bong(h, p, was(p, ao))

    def dung(t): p = m.pose(); return p
    C.bake('idle', dung, 1.0); C.bake('chu_t', lambda t: chu_t(m, h), 1.0); h.sk.meta.update(tall=P_[name]['tall']); h.sk.was = {}; print('==', name); kiem(h, dict(nghi=Pose(h.sk), chu_t=chu_t(m, h))); finish(h, 't_' + name, C)
