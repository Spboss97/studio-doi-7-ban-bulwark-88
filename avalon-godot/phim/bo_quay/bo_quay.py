"""The camera kit: Blender films a boss in layers that any AI can paint over, and what the AI gives back becomes a film of the game again.
python bo_quay.py quay 9a [9b ...]     film it: colours, depth, mask, outlines, portraits and words -> RA/<boss>/<film>/
python bo_quay.py goi 9a               pack only (the pictures are there already)
python bo_quay.py lap 9a [w=1280]      put it together: what lies in RA/<boss>/<film>/AI-VE/ (9a.mp4, or 9a.1.mp4 ... 9a.5.mp4), Blender's own for every shot that is missing
Options: w=1280 s=24 gpu=1 may=1 (how many at a time) buoc=1 (every n-th picture, to try). RA: folder BO_QUAY, else ./ra"""
import sys, os, re, json, glob, shutil, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); PHIM = os.path.dirname(HERE); LIB = os.environ.get('BO_QUAY_LIB'); LIB and sys.path.insert(0, LIB); sys.path.insert(0, HERE)
from loi_ta import BOSS, words
RA = os.path.abspath(os.environ.get('BO_QUAY', os.path.join(HERE, 'ra'))); FPS = 24; LAYERS = {'mau': 'mau', 'sau': 'do-sau', 'mat_na': 'mat-na', 'net': 'net-vien'}; KIND = {'a': 'ra-mat', 'b': 'sang-man-2', 'c': 'guc-nga'}; LEAST = 3.25      # seconds; most services take nothing shorter than 3
def ffmpeg():
    if os.environ.get('FFMPEG'): return os.environ['FFMPEG']
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def ff(*a): subprocess.run([ffmpeg(), '-loglevel', 'error', '-y', *map(str, a)], check=True)
def shots(film):
    k = int(film[:-1])
    if film[-1] == 'c': return [2.0, 1.8, 2.8, 1.7, 5.0]
    return [float(x) for x in re.findall(r"^@shot\('%s\.\d', ([\d.]+)\)" % film, open(os.path.join(PHIM, 'ra_mat_%02d.py' % k), encoding='utf8').read(), re.M)]
def place(film): return os.path.join(RA, '%02d %s' % (int(film[:-1]), BOSS[int(film[:-1])]['name']), '%s %s' % (film, KIND[film[-1]]))
def raw(film): return os.path.join(RA, '_hinh', film)
def camera(*a):      # one run of ra_mat.py; run through -c, so that it finds the kit's own libraries also in a Python that ignores PYTHONPATH
    code = 'import sys, runpy; L=%r; L and sys.path.insert(0, L); sys.path.insert(0, %r); sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")' % (LIB, PHIM); return subprocess.Popen([sys.executable, '-c', code, os.path.join(PHIM, 'ra_mat.py'), *a], cwd=PHIM)
def quay(film, o):
    out = raw(film); n = int(o.get('may', 1)); extra = ['w=' + o.get('w', '1280'), 's=' + o.get('s', '24'), 'gpu=' + o.get('gpu', '0')]; t = time.time(); who = os.path.join(RA, '_hinh', 'nguoi', film[:-1])
    if len(glob.glob(who + '/*.png')) < 8: camera(film[:-1] + 'a', who, 'kieu=nguoi', 'w=1024', *extra[1:]).wait()
    ps = [camera(film, out, 'kieu=ai', 'step=' + o.get('buoc', '1'), 'part=%d/%d' % (i, n), *extra) for i in range(n)]; bad = [p.wait() for p in ps]; assert not any(bad), 'the camera stopped: %s' % bad; print('%s filmed in %.0f min' % (film, (time.time() - t) / 60), flush=True)
def goi(film, o):
    d = shots(film); ks = [round(x * FPS) for x in d]; src = raw(film); to = place(film); os.makedirs(os.path.join(to, 'AI-VE'), exist_ok=True); have = sorted(int(f[-9:-4]) for f in glob.glob(src + '/net/p*.png')); assert have, 'no pictures in ' + src; near = lambda n: max([h for h in have if h <= n] or have[:1]); tmp = os.path.join(src, '_l.txt')
    def clip(kind, a, k, out, least=0):      # pictures a .. a+k; a clip that is too short holds its last picture, lap.py cuts that off again
        with open(tmp, 'w', encoding='utf8') as f:
            for j in range(max(k, least)): f.write("file '%s'\nduration %.6f\n" % (os.path.join(src, kind, 'p%s-%05d.png' % (film, near(a + min(j, k - 1)))).replace('\\', '/'), 1 / FPS))
        ff('-f', 'concat', '-safe', 0, '-i', tmp, '-vf', 'fps=%d' % FPS, '-frames:v', max(k, least), '-c:v', 'libx264', '-crf', 14 if kind == 'mau' else 16, '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out)
    whole = os.path.join(to, 'ca-phim'); os.makedirs(whole, exist_ok=True); a = 0; [clip(k, 0, sum(ks), os.path.join(whole, '%s_%s.mp4' % (film, v))) for k, v in LAYERS.items()]; open(os.path.join(whole, 'loi-ta.txt'), 'w', encoding='utf8').write(words(film, 0))
    for i, k in enumerate(ks):
        c = os.path.join(to, 'canh-%d' % (i + 1)); os.makedirs(c, exist_ok=True); [clip(q, a, k, os.path.join(c, '%s.%d_%s.mp4' % (film, i + 1, v)), round(LEAST * FPS)) for q, v in LAYERS.items()]
        for nm, j in (('dau', 0), ('giua', k // 2), ('cuoi', k - 1)): shutil.copy(os.path.join(src, 'mau', 'p%s-%05d.png' % (film, near(a + j))), os.path.join(c, 'hinh-%s.png' % nm))
        open(os.path.join(c, 'loi-ta.txt'), 'w', encoding='utf8').write(words(film, i + 1)); a += k
    bu = {}; [bu.update(json.load(open(f))) for f in glob.glob(src + '/bu*.json')]; json.dump(dict(film=film, dur=d, fps=FPS, bu=bu), open(os.path.join(to, 'canh.json'), 'w')); os.remove(tmp)
    who = os.path.join(os.path.dirname(to), 'nhan-vat'); os.makedirs(who, exist_ok=True); [shutil.copy(f, who) for f in glob.glob(os.path.join(RA, '_hinh', 'nguoi', film[:-1], '*.png'))]; shutil.copy(os.path.join(HERE, 'HUONG-DAN.md'), RA); print('packed', to, flush=True)
def lap(film, o):
    import cv2, numpy as np; to = place(film); info = json.load(open(os.path.join(to, 'canh.json'))); ks = [round(x * FPS) for x in info['dur']]; W = int(o.get('w', 1280)); H = round(W * 804 / 1920 / 2) * 2; ai = os.path.join(to, 'AI-VE'); tmp = os.path.join(raw(film), 'lap'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    def read(p):
        c = cv2.VideoCapture(p); q = []
        while True:
            ok, im = c.read()
            if not ok: break
            q.append(im)
        fps = c.get(cv2.CAP_PROP_FPS) or FPS; assert q, 'cannot read ' + p; return q, fps
    find = lambda nm: next((f for e in ('mp4', 'mov', 'webm', 'mkv') for f in sorted(glob.glob(os.path.join(glob.escape(ai), nm + '*.' + e)))), None); all_ = next((f for e in ('mp4', 'mov', 'webm', 'mkv') for f in sorted(glob.glob(os.path.join(glob.escape(ai), film + '*.' + e))) if not re.match(re.escape(film) + r'\.\d', os.path.basename(f))), None); whole = all_ and read(all_)[0]; a = 0; pic = {}; told = []
    for i, k in enumerate(ks):
        f = find('%s.%d' % (film, i + 1)); length = max(k, round(LEAST * FPS))
        if f: q = read(f)[0]; get = lambda j: q[min(round(j / max(length - 1, 1) * (len(q) - 1)), len(q) - 1)]; told.append('shot %d: AI, %s' % (i + 1, os.path.basename(f)))      # whatever number of pictures came back, first is first and last is last
        elif whole: get = lambda j, a=a: whole[min(round((a + j) / max(sum(ks) - 1, 1) * (len(whole) - 1)), len(whole) - 1)]; told.append('shot %d: AI, whole film' % (i + 1))
        else: q = read(os.path.join(to, 'canh-%d' % (i + 1), '%s.%d_mau.mp4' % (film, i + 1)))[0]; get = lambda j: q[min(j, len(q) - 1)]; told.append('shot %d: Blender' % (i + 1))
        for j in range(k):
            im = get(j).astype(np.float32) / 255; h, w = im.shape[:2]; s = max(W / w, H / h); im = cv2.resize(im, (max(round(w * s), W), max(round(h * s), H)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4); y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2; im = im[y:y + H, x:x + W]; b = info['bu'].get(str(a + j)) or {}
            if not b and a + j: b = pic.get(a + j - 1, {})
            pic[a + j] = b; im = im * (1 - b.get('black', 0)); im = im + (1 - im) * b.get('white', 0); cv2.imwrite(os.path.join(tmp, 'p%s-%05d.png' % (film, a + j)), (np.clip(im, 0, 1) * 255).astype(np.uint8))
        a += k
    print('\n'.join(told), flush=True); out = os.path.join(to, '%s_HOAN-CHINH.mp4' % film); env = dict(os.environ, FFMPEG=ffmpeg()); code = 'import sys, runpy; L=%r; L and sys.path.insert(0, L); sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")' % LIB; subprocess.run([sys.executable, '-c', code, os.path.join(PHIM, 'ra_mat_ghep.py'), film, tmp, out, 'w=%d' % W], check=True, env=env); shutil.rmtree(tmp); print('done', out)
if __name__ == '__main__':
    do = sys.argv[1] if len(sys.argv) > 1 else ''; o = dict(q.split('=', 1) for q in sys.argv[2:] if '=' in q); fs = [q for q in sys.argv[2:] if '=' not in q]
    if do not in ('quay', 'goi', 'lap') or not fs: sys.exit(__doc__)
    if fs == ['tat-ca']: fs = ['%d%s' % (n, k) for k in 'abc' for n in range(1, 12)]
    for f in fs: do == 'quay' and quay(f, o); do in ('quay', 'goi') and goi(f, o); do == 'lap' and lap(f, o)
