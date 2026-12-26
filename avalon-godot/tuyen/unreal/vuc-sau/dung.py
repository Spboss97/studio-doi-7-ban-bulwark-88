"""Builds the whole lord of the deep from its formulas, one command, and goes on where it stopped.
python dung.py <work dir> <out dir> [processes] [size divisor]     needs numba, scikit-image, xatlas, fast-simplification, scipy, pillow"""
import sys, os, subprocess, time, glob; from concurrent.futures import ThreadPoolExecutor
W, O = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 4; div = sys.argv[4] if len(sys.argv) > 4 else '1'; H = os.path.dirname(os.path.abspath(__file__)); d = {k: os.path.join(W, k) for k in ('hv', 'tho', 'uv', 'png', 'xong')}
for v in [*d.values(), O]: os.makedirs(v, exist_ok=True)
E = dict(os.environ, HV=d['hv'], THO=d['tho'], OMP_NUM_THREADS='1', NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', PYTHONIOENCODING='utf-8')
RUN = 'import sys, runpy; sys.path[:0] = %r; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")' % [H, os.environ.get('THU_VIEN', os.path.join(H, 'thu-vien'))]      # a boxed-in python (Windows, embedded) does not look here by itself
def go(name, *a):
    mark = os.path.join(d['xong'], name); t = time.time()
    if os.path.exists(mark): return
    r = subprocess.run([sys.executable, '-c', RUN, os.path.join(H, a[0]), *map(str, a[1:])], env=E, cwd=H, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: raise SystemExit(name + ' failed\n' + r.stderr[-2500:])
    open(mark, 'w').write(r.stdout); print('%-18s %4.0fs  %s' % (name, time.time() - t, (r.stdout.strip().splitlines() or [''])[-1][:110]), flush=True)
def all_(jobs, k=n):
    with ThreadPoolExecutor(k) as p: list(p.map(lambda j: go(*j), jobs))
SETS = ['da_chi', 'da_than', 'da_dau', 'canh', 'dong_vai', 'dong_hong', 'ha', 'vai', 'vuot', 'ngoc', 'mat']; T = time.time()
go('nong', 'xem_nong.py')                                                     # the formulas are compiled once, not by all at the same time
all_([('da_%d_%d' % (i, n), 'da.py', d['tho'], '%d/%d' % (i, n), 1) for i in range(n)])
all_([('trai_' + s, 'trai.py', d['tho'], d['uv'], s) for s in SETS])
go('may', 'xem_nong.py', d['tho'])                                            # the cloud for the shade, shared by all pictures
all_([('nung_' + s, 'nuong.py', d['tho'], d['uv'], d['png'], s, div) for s in SETS], min(n, 6))
go('ghep', 'ghep.py', d['tho'], d['uv'], d['png'], os.path.join(H, 'dong-tac.npz'), O); print('all done in %.0fs' % (time.time() - T))
