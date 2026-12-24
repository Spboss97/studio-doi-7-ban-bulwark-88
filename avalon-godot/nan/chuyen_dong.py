"""Đo mọi động tác của một người (nan/ra/TÊN.bin): chân trượt, chân lún đất, vòng lặp hở, khớp giật. python3 chuyen_dong.py [tên ...]
Chân trượt: khi đi và chạy, bàn chân chạm đất phải lùi đúng bằng tốc độ đi; ở động tác khác, bàn chân chạm đất phải đứng yên."""
import sys
import numpy as np
import soat


def look(n):
    h, g = soat.read(n); m = h['mesh']; v = g(m['v']).reshape(-1, 3); b = g(m['b'], np.int32).reshape(len(v), -1); w = g(m['w']).reshape(len(v), -1); N = [q[0] for q in h['bones']]; sp = h['meta'].get('speed', {}); out = []
    feet = {}
    for s in 'LR':
        k = [N.index(q) for q in ('foot' + s, 'toe' + s, 'heel_02_' + s) if q in N]; i = np.flatnonzero((np.where(np.isin(b, k), w, 0).sum(1) > .9) & (v[:, 1] < .035)); feet[s] = i[:: max(1, len(i) // 150)]
    for nm, c in h['clips'].items():
        n_ = max(int(round(c['secs'] * 60)), 8); t = np.linspace(0, c['secs'], n_ + 1); dt = t[1]; M = soat.poses(h, g, c, t); go = nm.split('_')[0]; pace = sp[nm] if nm in sp and nm not in ('walk', 'run', 'sneak') else sp.get('sneak', 0) if nm.startswith('sneak') else sp.get(go, 0) if go in ('walk', 'run') else 0; row = dict(slip=0., sink=0., gap=0., jerk=0., who='')
        for s, i in feet.items():
            p = np.einsum('vk,tvkij,vj->tvi', w[i], M[:, b[i]][..., :3, :3], v[i], optimize=True) + np.einsum('vk,tvki->tvi', w[i], M[:, b[i]][..., :3, 3]); y = p[..., 1]; row['sink'] = max(row['sink'], -y.min() * 1000)
            down = y < .012; d = np.diff(p, axis=0); d[..., 2] += pace * dt; on = down[1:] & down[:-1]
            if go in ('die', 'rise'): continue
            # one stretch of standing: how far the lowest points have drifted in all
            path = np.zeros(3)
            for k in range(n_):
                if on[k].sum() >= 4: path = path + d[k][on[k]].mean(0); row['slip'] = max(row['slip'], float(np.hypot(path[0], path[2])) * 1000)
                else: path = np.zeros(3)
        R = M[..., :3, :3]; dR = np.einsum('tbij,tbik->tbjk', R[:-1], R[1:]); a = np.degrees(np.arccos(np.clip((np.trace(dR, axis1=2, axis2=3) - 1) / 2, -1, 1))) / dt; j = np.abs(np.diff(a, axis=0)); z = np.unravel_index(j.argmax(), j.shape); row['jerk'] = float(j[z]); row['who'] = '%s lúc %.2f' % (N[z[1]], t[z[0]])
        if c.get('loop'): row['gap'] = float(np.linalg.norm(M[0, :, :3, 3] - M[-1, :, :3, 3], axis=1).max() * 1000)
        out.append((nm, row))
    return out


if __name__ == '__main__':
    for n in sys.argv[1:] or ['cai']:
        print(n, '— động tác: trượt mm, lún mm, hở vòng mm, giật độ/giây (khớp)')
        for nm, r in look(n): print('  %-12s %6.1f %6.1f %6.2f %7.0f  %s' % (nm, r['slip'], r['sink'], r['gap'], r['jerk'], r['who']))
