"""Looks for faults of movement in every body and every move, and writes them down for whoever owns the body: nan/LOI-CHUYEN-DONG.md
python3 tuyen/thu-chuyen-dong.py [names]        (all bodies: about a minute; with names it only prints; tu-thu: tries itself on a spoilt body)
GODOT=path of Godot. Measures are taken 60 times a second and are given for a person 1.7 m tall: a body twice as tall may err twice as far."""
import os, sys, json, struct, subprocess, tempfile, glob, re, shutil
import numpy as np
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GODOT = os.environ.get('GODOT', 'godot'); CALM = ('idle', 'talk', 'listen', 'work', 'rest', 'crouch', 'guard')
FLY = ('qua_sat', 'hon_lanh', 'doi_do', 'dom_lua')
MEANT = {('phu_04', 'attack1'), ('phu_04', 'rise')}      # it digs itself in and comes up again
WHEEL = ('quang', 'quang2')      # wheels of ten equal rays: a tenth of a turn, where the loop closes, cannot be seen
CARRIED = {('phu_03', 'attack3'), ('mari', 'diu_di'), ('mari', 'diu_thu')}   # the game carries it over the ground as fast as its legs run (rival.gd, 8.5 m/s); Mari leading Cai is moved by duo.gd (trial.gd measures her planted feet there), and in diu_thu her foot slips in the sand on purpose
OWNER = [('Quản lý 1', r'phu_0[123]|linh_khien|cung_gai|ky_si'), ('Quản lý 2', r'phu_0[456]|(ta_)?linh_xuong|(ta_)?hon_lanh|tu_si_suong'), ('Quản lý 3', r'phu_0[78]|(ta_)?doi_do|(ta_)?dom_lua|(ta_)?qua_sat'), ('Quản lý 4', r'phu_09|phu_10|(ta_)?soi|(ta_)?nhen_dem|(ta_)?coc_dam'), ('Chủ Tọa và họa sĩ (trùm chính)', r'trum_.*')]
def owner(n): return next((o for o, r in OWNER if re.fullmatch(r, n)), 'Chưa giao: Cai, đồng đội, dân làng')


def read(path):
    b = open(path, 'rb').read(); k = struct.unpack('<I', b[:4])[0]; h = json.loads(b[4:4 + k]); o = 4 + k; N = h['points']; p = h['per']
    def take(t, n):
        nonlocal o; a = np.frombuffer(b, t, n, o); o += n * 4; return a
    V = take('<f4', 3 * N).reshape(N, 3); B = take('<i4', p * N).reshape(N, p); W = take('<f4', p * N).reshape(N, p); ix = take('<i4', int(take('<u4', 1)[0])).reshape(-1, 3); M = take('<f4', int(take('<u4', 1)[0])).reshape(-1, len(h['bones']), 3, 4); S = np.frombuffer(b, '<f4', -1, o)
    return h, V, B, W, ix, M, S


def skinned(M, V, B, W):
    """M: frames x bones x 3 x 4 -> frames x points x 3"""
    Q = np.einsum('fbij,bj->fbi', M[..., :3], np.zeros((M.shape[1], 3))); out = np.zeros((len(M), len(V), 3), np.float32); H = np.concatenate([V, np.ones((len(V), 1), np.float32)], 1)
    for j in range(B.shape[1]):
        use = W[:, j] > 0
        if use.any(): out[:, use] += np.einsum('fvij,vj->fvi', M[:, B[use, j]], H[use] * W[use, j, None], optimize=True)
    return out


def angle(R):
    """Turn from each frame to the next, in radians. R: frames x bones x 3 x 3"""
    A = R / np.maximum(np.linalg.norm(R, axis=2, keepdims=True), 1e-9); t = np.einsum('fbij,fbij->fb', A[1:], A[:-1]); return np.arccos(np.clip((t - 1) / 2, -1, 1))


def spoil(h, M):
    """Puts one fault of each kind into a healthy body, to see whether they are found."""
    M = M.copy(); at = {}; o = 0
    for c in h['clips']: at[c['name']] = (o, c['frames']); o += c['frames']
    leg = h['bones'].index('pawL'); arm = next(i for i, b in enumerate(h['bones']) if b.startswith('head')); a, n = at['attack1']; M[a + n // 2:, arm, 0, 3] += 0; M[a + n // 2:a + n, arm, 0, 3] += .3
    a, n = at['hit']; M[a:a + n, :, 1, 3] -= .3
    a, n = at['die']; M[a + n - 1, :, 1, 3] += .8
    a, n = at['walk']; M[a:a + n, :, 2, 3] -= np.arange(n)[:, None] * .05
    a, n = at['idle']; M[a:a + n, leg, 0, 3] += np.linspace(0, 3., n); return M


def look(path, broken=False):
    h, V, B, W, ix, M, S = read(path); os.remove(path); M = spoil(h, M) if broken else M; n = h['id']; size = h['size']; k = float(np.clip(h['tall'] * size / 1.7, .35, 4)) / size; names = h['bones']; rest = np.array(h['rest'], np.float32); loose = set(h['loose']); firm = np.array([i not in loose for i in range(len(names))]); twin = np.array([names.index(q) if (q := re.sub('[LR](?=(_nua)?$)', lambda m: 'R' if m[0] == 'L' else 'L', b)) in names else i for i, b in enumerate(names)]); out = []
    def bad(clip, at, what, heavy): out.append([n, clip, None if at is None else round(float(at), 2), what, bool(heavy)])
    feet = [names.index(f) for f in h['feet'] if f in names and not re.match('duoi|tail', f)]; soles = {}; low = V[:, 1] < .12 * k
    if not feet:   # not written in the body: the bones that carry skin on the ground at rest
        top = B[np.arange(len(V)), W.argmax(1)]; feet = [i for i in np.unique(top[V[:, 1] < .05 * k]) if re.match(r'(foot|toe|h?paw|hoof|claw|leg\d|ngon|mong)', names[i])]
    for f in feet:
        v = np.nonzero(low & ((W * (B == f)).sum(1) > .49))[0]
        if len(v): soles[f] = v[np.argsort(V[v, 1])[:60]]
    flies = n.replace('ta_', '') in FLY or not soles; some = np.linspace(0, len(V) - 1, min(len(V), 2600)).astype(int); firm_v = some[(W[some] * np.isin(B[some], list(loose) or [-1])).sum(1) < .3]
    e = np.unique(np.sort(np.concatenate([ix[:, :2], ix[:, 1:], ix[:, [2, 0]]]), 1), axis=0); l0 = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); o = 0
    for c in h['clips']:
        F = c['frames']; m = M[o:o + F]; o += F; dt = c['dt']; nm = c['name']; kind = nm.split('_')[0]; step = dt * 60
        P = np.einsum('fbij,bj->fbi', m[..., :3], rest) + m[..., 3]
        if not np.isfinite(P).all(): bad(nm, 0, 'khớp bay mất (số không hợp lệ)', True); continue
        Pw = np.concatenate([P, P[:1]]) if c['loop'] else P; Rw = np.concatenate([m[..., :3], m[:1, ..., :3]]) if c['loop'] else m[..., :3]
        d = np.linalg.norm(np.diff(Pw, axis=0), axis=2) / k / step; w = angle(Rw) / step
        for x, least, much, unit in ((d, .05, .14, 'm'), (w, .22, .6, 'rad')):   # one step much greater than those before and after it: a jerk
            if len(x) < 5: continue
            a = np.roll(x, 1, 0); b = np.roll(x, -1, 0)
            if not c['loop']: a[0] = x[1]; b[-1] = x[-2]
            if c['loop'] and unit == 'rad': x = x.copy(); x[-1, [i for i, q in enumerate(names) if q in WHEEL]] = 0
            j = np.where((x > least) & (x > 3.2 * np.maximum(a, b)) & firm, x, 0); f, i = np.unravel_index(j.argmax(), j.shape)
            if j[f, i] > 0: seam = c['loop'] and f == len(x) - 1; bad(nm, f * dt, f"{'giật ở chỗ lặp' if seam else 'giật'}: `{names[i]}` nhảy " + (f'{j[f, i] * 100:.0f} cm' if unit == 'm' else f'{np.degrees(j[f, i]):.0f}°') + ' trong một khung hình', j[f, i] > much)
        if c['loop'] and len(P) > 6:   # the round closes, but does the movement go on at the same pace?
            q = np.diff(Pw, axis=0); turn = np.linalg.norm(q[0] - q[-1], axis=1) / k / step; usual = np.linalg.norm(np.diff(q, axis=0), axis=2).max(0) / k / step; usual = np.maximum(usual, usual[twin]); j = np.where(firm & (turn > .025) & (turn > 1.8 * usual), turn, 0); i = j.argmax()
            if j[i] > 0: bad(nm, c['secs'], f'khựng ở chỗ lặp: `{names[i]}` đổi tốc độ đột ngột {j[i] * 60:.1f} m/s', j[i] > .06)
        every = max(1, round(F / 24)); pick = np.arange(0, F, every); Y = skinned(m[pick], V[firm_v], B[firm_v], W[firm_v])[..., 1] / k; lo = Y.min(1)
        if kind != 'die' and lo.min() < -.09 and (n, nm) not in MEANT:
            f = lo.argmin(); v = firm_v[Y[f].argmin()]; b = names[B[v][W[v].argmax()]]; arm = b.startswith('item'); bad(nm, pick[f] * dt, f"{'vũ khí cắm xuống đất' if arm else 'chìm đất'} {-lo.min() * 100:.0f} cm (`{b}`)", lo.min() < (-.60 if arm else -.20))
        if soles:
            sk = {f: skinned(m, V[v], B[v], W[v]) for f, v in soles.items()}; Yl = np.stack([sk[f][..., 1].min(1) for f in soles]) / k; floor = np.array([V[v, 1].min() for v in soles.values()]) / k; lowest = Yl.min(0)
            if kind in CALM + ('walk',) and not flies and lowest.min() > .035: bad(nm, None, f'đi trên không: bàn chân không lúc nào thấp hơn {lowest.min() * 100:.0f} cm', lowest.min() > .08)
            if kind != 'die' and lowest.min() < -.045 and lo.min() >= -.09: f = lowest.argmin(); bad(nm, f * dt, f'bàn chân chìm {-lowest.min() * 100:.0f} cm', lowest.min() < -.10)
            C = np.stack([sk[f][:, :12].mean(1) for f in soles]); down = Yl < floor[:, None] + .012; both = down[:, 1:] & down[:, :-1]; vel = np.diff(C, axis=1) / dt
            if kind in ('walk', 'run') and not flies:
                vel = vel.copy(); vel[..., 2] += c['speed'] / size; sp = np.hypot(vel[..., 0], vel[..., 2])
                if both.sum() < 4: bad(nm, None, 'hầu như không có bàn chân nào chạm đất', kind == 'walk')
                elif sp[both].mean() > .40 * k: bad(nm, None, f'chân trượt trên đất, trung bình {sp[both].mean():.1f} m/s', sp[both].mean() > 1.0 * k)
            elif not flies and kind not in ('die', 'rise', 'dash', 'swim', 'stun'):
                sp = np.where(both, np.hypot(vel[..., 0], vel[..., 2]), 0); far = sp.sum(1) * dt / k; f = far.argmax(); calm = kind in CALM
                if far[f] > (.10 if calm else .30) and (n, nm) not in CARRIED: bad(nm, sp[f].argmax() * dt, f'chân đang đứng mà trượt tổng cộng {far[f] * 100:.0f} cm (`{names[list(soles)[f]]}`)', far[f] > (.25 if calm else .90) and nm != 'xoay')
        if kind == 'die':
            Yd = skinned(m[-1:], V[firm_v], B[firm_v], W[firm_v])[0][:, 1] / k; q = np.linalg.norm(P[-1] - P[-min(8, F - 1)], axis=1) / k / (min(8, F - 1) - 1) / dt
            if Yd.min() > .05: bad(nm, c['secs'], f'chết rồi còn lơ lửng, chỗ thấp nhất cách đất {Yd.min() * 100:.0f} cm', Yd.min() > .12)
            if np.percentile(Yd, 4) < -.08: bad(nm, c['secs'], f'xác chìm dưới đất ({(Yd < -.05).mean() * 100:.0f} phần trăm thân)', np.percentile(Yd, 25) < -.08)
            i = np.where(firm, q, 0).argmax()
            if q[i] > .35: bad(nm, c['secs'], f'hết động tác chết mà `{names[i]}` còn đang chạy {q[i]:.1f} m/s rồi dừng khựng', q[i] > 1.0)
        for f in np.linspace(0, F - 1, 6).astype(int)[1 if not c['loop'] else 0:]:   # skin that tears
            p = skinned(m[f:f + 1], V, B, W)[0]; g = (np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1) - l0) / k; i = g.argmax()
            if g[i] > .16: a, b_ = B[e[i, 0]][W[e[i, 0]].argmax()], B[e[i, 1]][W[e[i, 1]].argmax()]; bad(nm, f * dt, f'da hoặc vải bị kéo giãn {g[i] * 100:.0f} cm giữa `{names[a]}` và `{names[b_]}`', g[i] > .35); break
    if len(S):   # cloth, hair, tails that swing by themselves
        S = S.reshape(-1, len(h['loose']), 6); o = 0; seen = 0; q0 = np.array([np.linalg.norm(rest[i] - rest[h['parent'][i]]) for i in h['loose']])
        for nm, F in h['live']:
            s = S[o:o + F]; o += F; seen += 1
            if not np.isfinite(s).all(): bad(nm, 0, 'vải hoặc tóc bay mất khỏi thân (chạy như trong game)', True); break
            st = np.abs(np.linalg.norm(s[..., 3:], axis=2) - q0) / k / size; f, i = np.unravel_index(st.argmax(), st.shape)
            if st[f, i] > .05: bad(nm, f / 60, f'dây hoặc vải `{names[h["loose"][i]]}` rời khỏi chỗ buộc {st[f, i] * 100:.0f} cm', st[f, i] > .15)
            a = s[..., :3]; a = np.diff(a, axis=0) * 60 / k / size; shake = np.linalg.norm(np.diff(a, axis=0), axis=2); flip = ((a[1:] * a[:-1]).sum(2) < 0) & (shake > .5)   # it turns back from one picture to the next
            half = flip[60:] if nm == 'idle' and len(flip) > 100 else flip; r = half.mean(0); i = r.argmax()
            if r[i] > .16: bad(nm, None, f'`{names[h["loose"][i]]}` rung bần bật ({r[i] * 60:.0f} lần mỗi giây)', r[i] > .4)
    return n, out, [len(h['clips']), sum(c['frames'] for c in h['clips'])]


def godot(*w): return subprocess.run([GODOT, '--headless', '--path', HOME, '-s', *w], capture_output=True, text=True, timeout=600).stdout


ARM = {'khuyu': ('khuỷu xòe {}° so với chỗ nó tự buông', 40), 'chim': ('cẳng tay hoặc bàn tay lún vào người {} cm', 7), 'vukhi': ('vũ khí xuyên người {} cm', 7), 'van': ('cổ tay vặn {}° quanh cẳng tay', 150), 'roi': ('bàn tay phụ rời cán {} cm', 7), 'giat': ('tay quay {}° trong một khung hình', 60), 'gap': ('khuỷu gập quá, {}°', 160)}
def arms(names):
    out = []
    for l in godot('nan/do_tay.gd', '--', *names, 'chi-tiet').splitlines():
        m = re.match(r'\s{5,}(\S+) (\S+): (.*)', l)
        if not m: continue
        for q in m[3].split('; '):
            g = re.match(r'([a-z]+) (\d+) \((.*)\)', q.replace('vu khi', 'vukhi'))
            if not g or g[1] not in ARM: continue
            t = re.search(r'([\d.]+)s', g[3]); side = re.search(r'\b([LR])', g[3].split('s ')[-1]); x = int(g[2]); heavy = x > ARM[g[1]][1] if g[1] != 'khuyu' else x > 150
            out.append([m[1], m[2], float(t[1]) if t else None, ARM[g[1]][0].format(x) + (' (tay trái)' if side and side[1] == 'L' else ' (tay phải)' if side else ''), heavy])
    return out


if __name__ == '__main__':
    want = sys.argv[1:]
    if want == ['tu-thu']:
        d = tempfile.mkdtemp(prefix='chuyen-dong-'); godot('nan/do_chuyen_dong.gd', '--', d, 'soi'); r = look(d + '/soi.bin', True)[1]; shutil.rmtree(d); bad = 0
        for clip, word in (('attack1', 'giật'), ('hit', 'chìm đất'), ('die', 'lơ lửng'), ('walk', 'trượt'), ('idle', 'trượt'), ('idle', 'giật ở chỗ lặp'), ('idle', 'kéo giãn')):
            ok = any(q[1] == clip and word in q[3] and (q[4] or word == 'kéo giãn') for q in r); bad += not ok; print('ok  ' if ok else 'FAIL', 'a fault put in by hand is found:', clip, word)
        sys.exit(bad > 0)
    names = want or sorted(os.path.basename(f)[:-4] for f in glob.glob(HOME + '/nhan-vat/*.res') if '-' not in os.path.basename(f)); d = tempfile.mkdtemp(prefix='chuyen-dong-'); cores = max(2, min(4, os.cpu_count() or 2)); rows = []; seen = [0, 0]; lots = [names[i::cores * 3] for i in range(cores * 3) if names[i::cores * 3]]
    with ThreadPoolExecutor(cores) as T, ProcessPoolExecutor(cores) as X:
        extra = [T.submit(arms, lot) for lot in [names[i::3] for i in range(3)] if lot]
        def lot_(l): godot('nan/do_chuyen_dong.gd', '--', d, *l); return [X.submit(look, f'{d}/{n}.bin') for n in l]
        done = [q for fs in T.map(lot_, lots) for q in fs]
        for f in done: n, r, c = f.result(); rows += r; seen[0] += c[0]; seen[1] += c[1]
        for f in extra: rows += f.result()
    shutil.rmtree(d); rows.sort(key=lambda r: (names.index(r[0]), not r[4], r[1], r[2] or 0)); heavy = sum(r[4] for r in rows); say = lambda r: f"| {r[1]} | {'cả động tác' if r[2] is None else f'{r[2]:.2f}'} | {r[3]} | {'**nặng**' if r[4] else 'nhẹ'} |"
    print(f'{len(names)} bodies, {seen[0]} moves, {seen[1]} pictures looked at: {len(rows)} faults, {heavy} heavy')
    if want: [print(r[0], say(r)) for r in rows]; sys.exit(int(heavy > 0))
    t = [f'# Lỗi chuyển động của mọi thân\n\nBài dò tự viết tệp này, đừng sửa bằng tay: `python3 tuyen/thu-chuyen-dong.py`. Chỉ dò lại thân mình vừa sửa: thêm tên, ví dụ `python3 tuyen/thu-chuyen-dong.py soi phu_01`.\n\nĐã dò {len(names)} thân, {seen[0]} động tác, {seen[1]} khung hình: **{len(rows)} lỗi, {heavy} lỗi nặng**. Số đo đã quy về người cao 1,7 m.\n\nMáy chỉ đo được con số. Lỗi "nhẹ" có thể là cố ý (cú vung mạnh, con vật lết chân), nên xem hình rồi hãy sửa.\n']
    t.append('| Người sửa | Thân có lỗi | Nặng | Nhẹ |\n|---|---|---|---|'); all_ = [o for o, _ in OWNER] + [owner('')]
    for o in all_: q = [r for r in rows if owner(r[0]) == o]; t.append(f'| {o} | {len({r[0] for r in q})} | {sum(r[4] for r in q)} | {sum(not r[4] for r in q)} |')
    for o in all_:
        q = [r for r in rows if owner(r[0]) == o]; t.append(f'\n## {o}\n'); clean = [n for n in names if owner(n) == o and not any(r[0] == n for r in q)]
        if clean: t.append('Không thấy lỗi: ' + ', '.join(f'`{n}`' for n in clean) + '.\n')
        for n in names:
            z = [r for r in q if r[0] == n]
            if z: t.append(f'\n### `{n}`\n\n| Động tác | Giây | Lỗi | Mức |\n|---|---|---|---|'); t += [say(r) for r in z]
    open(HOME + '/nan/LOI-CHUYEN-DONG.md', 'w', encoding='utf-8').write('\n'.join(t) + '\n')
