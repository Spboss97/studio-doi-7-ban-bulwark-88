"""How well the ends of the sea walls are sunk into the land. python dau-vach.py CHUNK..."""
import sys; sys.path[:0]=['.','..']
import numpy as np, rong as W, time, khoi, rung as r
t=time.time()
l,o,tp,w,g,own=W.girdle(W.lie); m=len(l); e=np.flatnonzero((g<.02)&(np.roll(g,1)>=.02)|(g<.02)&(np.roll(g,-1)>=.02)); print(m,'ends',[(round(a),round(b)) for a,b in l[e]])
for i in map(int,sys.argv[1:]):
    b=W.cliffs(i,W.CHUNKS); P=np.concatenate([q[0] for q in b.p.get('cliff',[])]); F=len(P); k=np.arange(i*m//28-1,(i+1)*m//28+1)%m
    # how much of what lies within 1.6 m of an end still stands out of the land
    from scipy.spatial import cKDTree
    d=cKDTree(l[g<.05]).query(P[:,:2])[0] if (g<.05).any() else np.full(F,99.); z=P[:,2]-W.lie(P[:,0],P[:,1]); c=d<1.6; print(i,F,'near an end',c.sum(),'out of the land',(z[c]>.02).sum(),'max',z[c].max() if c.any() else 0, 'where', [tuple(np.round(q, 1)) for q in P[c][np.argsort(-z[c])[:400:130]]] if c.any() else 0,'%.0f s'%(time.time()-t))
