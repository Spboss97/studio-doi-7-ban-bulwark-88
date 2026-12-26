"""Solve all moves again, four at a time, and pack them: giai.py <src folder of the first version> <work dir>   (numpy, scipy, numba)
The face still uses the small movements of the first version's motion.py, which reads work/rig.json of that project: run from a folder that has it."""
import sys, os, json; src, work = [os.path.abspath(x) for x in sys.argv[1:3]]; here = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; os.environ.update(HG_SRC=src, NUMBA_NUM_THREADS='1'); sys.path[:0] = [here, src]
import numpy as np, subprocess; from multiprocessing import Pool; import vat_ly as v, chieu as q
def one(a): n, i, f = a; R, X, S, m, c = q.run(v.Rig(work + '/rig2.json'), n, i, f); np.savez(work + '/d_%s.npz' % n, R=R.astype('f4'), X=X.astype('f4'), S=S.astype('f4'), m=m); return n, float(m.max()), R[0].astype(float), X[0]
if __name__ == '__main__':
    import xuong_moi as xm; json.dump(xm.skeleton(xm.create()), open(work + '/rig2.json', 'w')); b = [one((n, None, None)) for n in ('Idle', 'Flight')]; i, f = [dict(R=x[2], X=x[3]) for x in b]
    with Pool(4) as P: print([r[:2] for r in P.map(one, [(n, i, f) for n in q.CLIPS if n not in ('Idle', 'Flight')], 1) if r[1] > .004] or 'every planted foot reaches the ground')
    subprocess.check_call([sys.executable, here + '/dong_bo.py', work, work + '/rig2.json', here])
