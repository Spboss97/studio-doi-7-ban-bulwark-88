"""Solve all moves, four at a time: giai.py <work dir> [names]   (numpy, scipy, numba)"""
import sys, os; work = os.path.abspath(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; os.environ['NUMBA_NUM_THREADS'] = '1'; sys.path.insert(0, here)
import numpy as np; from multiprocessing import Pool; import vat_ly as v, chieu as q
g = v.Rig(here + '/xuong.json'); soft = v.Soft(g)
def one(a):
    n, i = a; R, X, m, c, p = q.run(g, soft, n, i); np.savez(work + '/d_%s.npz' % n, R=R.astype('f4'), X=X.astype('f4'), p=p.astype('f4'), **{'c_' + k: x for k, x in c.items()}); return n, {k: (round(float(x.max()), 3), int(x.argmax())) for k, x in m.items() if x.max() > .012}, p[0]
if __name__ == '__main__':
    L = sys.argv[2:] or list(q.CLIPS); i = one(('Idle', None)); print(i[:2])
    with Pool(4) as P: [print(*r[:2]) for r in P.imap(one, [(n, i[2]) for n in L if n != 'Idle'], 1)]
