# who can walk where: hard bodies as voxels, a body .34 wide and 1.75 high that climbs .42
import os, sys; names_=sys.argv[1:]; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import numpy as np, nha_trong as T, json
from scipy import ndimage as nd
from multiprocessing import Pool
h=.06; Sp=T.spots()
def pts(s):
    out=[]
    V,F=T_mesh(s.h); a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; L=np.maximum(np.linalg.norm(b-a,axis=1),np.maximum(np.linalg.norm(c-a,axis=1),np.linalg.norm(c-b,axis=1))); n=np.maximum(np.ceil(L/.045).astype(int),1)
    for k in np.unique(n):
        i,j=np.meshgrid(np.arange(k+1),np.arange(k+1),indexing='ij'); m=i+j<=k; u,w=i[m]/k,j[m]/k; q=n==k; out.append((a[q][:,None]+(b-a)[q][:,None]*u[None,:,None]+(c-a)[q][:,None]*w[None,:,None]).reshape(-1,3))
    return np.concatenate(out)
def T_mesh(b):
    V,F,o=[],[],0
    for st,l in b.p.items():
        for e in l: v,f=np.asarray(e[0]),np.asarray(e[2]).reshape(-1,3); V.append(v); F.append(f+o); o+=len(v)
    return np.concatenate(V),np.concatenate(F)
def one(k):
    s=T.make(k,Sp[k][5]); P=pts(s); dz=Sp[k][5][0]; lo=np.array([P[:,0].min()-1.6,P[:,1].min()-2.2,min(P[:,2].min(),dz)-.3]); hi=P.max(0)+[1.6,1.6,.5]; n=np.ceil((hi-lo)/h).astype(int)+1; G=np.zeros(n,bool); i=((P-lo)/h).astype(int); G[i[:,0],i[:,1],i[:,2]]=True
    if k!='lodge_5': G[:,:,int((dz-lo[2])/h)]=True      # the land
    else: G[:,:,int((-.05-lo[2])/h)]=True
    top=G&~np.roll(G,-1,2); r=int(.32/h); y,x=np.ogrid[-r:r+1,-r:r+1]; disc=(x*x+y*y<=(.32/h)**2)
    H,st=int(1.75/h),int(.42/h); low=np.zeros_like(G); acc=np.zeros(n[:2]+0,int)
    fat=np.stack([nd.binary_dilation(G[:,:,z],disc) for z in range(n[2])],-1); cs=np.concatenate([np.zeros((*n[:2],1),int),np.cumsum(fat,-1)],-1)
    z=np.arange(n[2]); a=np.minimum(z+1+st,n[2]); b=np.minimum(z+1+H,n[2]); free=(cs[:,:,b]-cs[:,:,a])==0; ok=top&free
    # flood by columns: neighbours whose tops differ less than a step
    seen=np.zeros_like(G); y0=2; zz=np.where(ok[n[0]//2,y0])[0]; cur=np.zeros_like(G); 
    d=s.cua[0]; ang=d[3]; px,py=(d[0]+.46*np.cos(ang)*1.+1.3*np.sin(ang), d[1]+.46*np.sin(ang)-1.3*np.cos(ang)); ix,iy=int((px-lo[0])/h),int((py-lo[1])/h); c=np.where(ok[ix,iy])[0]
    if not len(c): return k,'no ground before the door',None
    cx=np.concatenate([np.zeros((*n[:2],st+1),int),np.cumsum(ok,-1)],-1); ext=(cx[:,:,st+1:]-cx[:,:,:-st-1])>0      # each standing place reaches up one step: neighbours whose reaches touch are one walk
    lab,_=nd.label(ext); seen=ok&(lab==lab[ix,iy,c[0]])
    zf=lo[2]+z*h; A=[]
    ai,ci=getattr(s,'ai',3),getattr(s,'ci',2.5); X=lo[0]+np.arange(n[0])*h; Y=lo[1]+np.arange(n[1])*h; ins=(np.abs(X)[:,None]<ai)&(np.abs(Y)[None]<ci)
    for z0,z1 in ((-.25,.35),(2.4,2.9)):
        m=(zf>z0+getattr(s,'z',0))&(zf<z1+getattr(s,'z',0)); a_=(seen[:,:,m].any(-1)&ins).sum()*h*h; b_=(ok[:,:,m].any(-1)&ins).sum()*h*h; A.append((float(round(a_,1)),float(round(b_,1))))
    R=[]
    for c in s.cua:      # may one stand on both sides of every door
        for sd in (-1,1): p=(c[0]+c[5]*0+np.cos(c[3])*.46-np.sin(c[3])*sd*.7,c[1]+np.sin(c[3])*.46+np.cos(c[3])*sd*.7,c[2]); i=[int((p[q]-lo[q])/h) for q in range(3)]; R.append(bool(seen[i[0]-3:i[0]+4,i[1]-3:i[1]+4,max(i[2]-14,0):i[2]+8].any()))
    F=[np.abs(0) for _ in ()]; f=[]
    for l in s.lua: q=[int((l[q]-lo[q])/h) for q in range(3)]; w=int(1.3/h); f.append(bool(seen[max(q[0]-w,0):q[0]+w,max(q[1]-w,0):q[1]+w].any()))
    return k,'below %s above %s (reached, standable m2)'%tuple(A),(R,f)
if __name__=='__main__':
    with Pool(int(os.environ.get('NAN', 0)) or 6) as p:
        for k,t,x in p.imap(one,[k for k in T.names() if not k.startswith('sap') and (not names_ or k.startswith(tuple(names_)))]): print('%-10s'%k,t,'doors',x and ''.join('.X'[not q] for q in x[0]),'fires',x and ''.join('.X'[not q] for q in x[1]),flush=True)
