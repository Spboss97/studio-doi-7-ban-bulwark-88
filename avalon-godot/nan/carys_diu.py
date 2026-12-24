"""Năm động tác dìu Cai và chạy tới của dì Carys, nướng trên đúng bộ xương của nhan-vat/carys.res mà không cần model gốc (Peasant_Girl.fbx không để trong kho).
godot --headless --path . -s nan/xuong_ra.gd -- carys /tmp/carys_xuong.json;   XUONG=/tmp/carys_xuong.json python3 nan/carys_diu.py;   CHI=1 godot --headless --path . -s nan/thay.gd -- carys"""
import json, os
from npc import *
import xuong, bones, diu
D = json.load(open(os.environ['XUONG'])); NOI = {}
for i, (n, p, o) in enumerate(D['bones']): NOI[n] = A(*o) + (NOI[D['bones'][p][0]] if p >= 0 else 0)
HAI = {'neck': 'neck', 'head': 'head', 'clavi': 'claviL', 'arm': 'armL', 'fore': 'foreL', 'hand': 'handL', 'thigh': 'thighL', 'shin': 'shinL', 'foot': 'footL', 'toe': 'toeL'}


class Di(Human):
    def khop(s, J):
        for a, b in HAI.items(): J[a] = NOI[b].copy()
        s.d, s.d2 = unit(J['fore'] - J['arm']), unit(J['hand'] - J['fore'])


def dung():
    k0 = 1.73 / 1.78; h = Di(1.73, fem=1., headk=1.10 / ((.94 + .06 * k0) * .965), wide=.86, limb=.92, bust=.0, leg=1.02, seed=611); sk = h.sk; ten = [b[0] for b in D['bones']]
    def them(den):
        for n, p, o in D['bones'][:den]:
            if not sk.has(n): sk.add(n, D['bones'][p][0], NOI[n])
    h.M.parts.clear(); them(ten.index('khuyuL')); xuong.them(h); them(len(ten)); assert sk.names == ten, [(i, a, b) for i, (a, b) in enumerate(zip(sk.names, ten)) if a != b][:5]
    lech = max(np.linalg.norm(sk.at(n) - NOI[n]) for n in ten); sk.pos = [NOI[n].copy() for n in ten]; print('xương', len(ten), 'lệch lúc dựng %.3f' % lech); return h


if __name__ == '__main__':
    h = dung(); m = Mover(h, 0., dict(hipr=.050, shift=.026, tilt=.050, feet=((.0, .05), (.0, -.03)))); C = xuong.Clips(h.sk)
    diu.carys_clips(m, C); bones.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ra', 'carys.bin'), h.sk, None, C); print(list(C.all), h.sk.meta['duo'], h.sk.meta['speed'])
