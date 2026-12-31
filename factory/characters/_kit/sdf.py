# أدوات النحت: أشكال ناعمة (SDF) ← مجسّم ← حلقات خطوط بتلفّ عليه
import numpy as np, sys, json, os
from skimage.measure import marching_cubes
lo=hi=H=X=Y=Z=None
def grid(l,h,H_):
    global X,Y,Z,lo,hi,H
    H=H_;lo=np.array(l,float);hi=np.array(h,float);n=np.ceil((hi-lo)/H).astype(int)
    X,Y,Z=[q.astype(np.float32) for q in np.meshgrid(*[lo[i]+H*np.arange(n[i]) for i in range(3)],indexing='ij')]
def ell(c,r,rot=0):
    x=X-c[0];y=Y-c[1];z=Z-c[2];a=np.radians(rot);ca,sa=np.cos(a),np.sin(a);x,y=x*ca+y*sa,-x*sa+y*ca
    k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2);k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6
    return k0*(k0-1)/k1
def cone(a,b,ra,rb,fz=1.):  # كبسولة بنص قطر متغيّر، fz = تفلطح جانبي
    a=np.array(a,float);b=np.array(b,float);d=b-a;px=X-a[0];py=Y-a[1];pz=(Z-a[2]);t=np.clip((px*d[0]+py*d[1]+pz*d[2])/(d@d),0,1)
    q=np.sqrt((px-t*d[0])**2+(py-t*d[1])**2+((pz-t*d[2])/fz)**2);return (q-(ra+(rb-ra)*t))*min(1,fz)
def path(ps,fz=1.,k=.03):
    r=None
    for (a,ra),(b,rb) in zip(ps[:-1],ps[1:]):
        c=cone(a,b,ra,rb,fz);r=c if r is None else sm(r,c,k)
    return r
def sm(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def sub(a,b,k):h=np.clip(.5-.5*(b+a)/k,0,1);return a+(-b-a)*h+k*h*(1-h)
def crv(P,m=7):  # منحنى ناعم خلال النقط
    P=[(np.array(p,float),r) for p,r in P];o=[]
    for i in range(len(P)-1):
        p0=P[max(0,i-1)];p1=P[i];p2=P[i+1];p3=P[min(len(P)-1,i+2)]
        for j in range(m):
            t=j/m;f=lambda a,b,c,d:.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3
            );o.append((f(p0[0],p1[0],p2[0],p3[0]),float(f(p0[1],p1[1],p2[1],p3[1]))))
    return o+[P[-1]]
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
def rings(v,f,nn,src,step,smooth=25,off=.004,minpts=6):
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);w=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1);N=len(v)
    A=coo_matrix((w,(e[:,0],e[:,1])),(N,N)).tocsr();A=A.maximum(A.T)
    d=dijkstra(A,indices=np.argmin(np.linalg.norm(v-np.array(src),axis=1)));m=np.isfinite(d);d[~m]=0
    W=(A>0).astype(float);W=W.multiply(1/np.maximum(1,W.sum(1)).reshape(-1,1)).tocsr() if False else (A>0).astype(float).tocsr();deg=np.asarray(W.sum(1)).ravel()
    for _ in range(smooth):d=.5*d+.5*(W@d)/np.maximum(deg,1)
    out=[]
    fd=d[f]
    for lv in np.arange(step,d.max(),step):
        s=fd>lv;c=s.sum(1);idx=np.where((c==1)|(c==2))[0]
        if not len(idx):continue
        seg={}
        ff=f[idx];ss=s[idx]
        lone=np.where(ss.sum(1)==1,ss.argmax(1),(~ss).argmax(1))
        a=ff[np.arange(len(ff)),lone];b=ff[np.arange(len(ff)),(lone+1)%3];q=ff[np.arange(len(ff)),(lone+2)%3]
        adj={}
        for i,j,k in zip(a,b,q):
            e1=(min(i,j),max(i,j));e2=(min(i,k),max(i,k));adj.setdefault(e1,[]).append(e2);adj.setdefault(e2,[]).append(e1)
        seen=set()
        for st in list(adj):
            if st in seen:continue
            loop=[st];seen.add(st);cur=st
            while True:
                nx=[x for x in adj[cur] if x not in seen]
                if not nx:break
                cur=nx[0];seen.add(cur);loop.append(cur)
            if len(loop)<minpts:continue
            E=np.array(loop);t=((lv-d[E[:,0]])/(d[E[:,1]]-d[E[:,0]]+1e-12))[:,None]
            P=v[E[:,0]]*(1-t)+v[E[:,1]]*t;Q=nn[E[:,0]]*(1-t)+nn[E[:,1]]*t
            P=np.vstack([P,P[:1]]);Q=np.vstack([Q,Q[:1]])
            L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=int(np.clip(L[-1]/.022,10,90));u=np.linspace(0,L[-1],n+1)
            P=np.stack([np.interp(u,L,P[:,i]) for i in range(3)],1);Q=np.stack([np.interp(u,L,Q[:,i]) for i in range(3)],1)
            for _ in range(3):P[1:-1]=.5*P[1:-1]+.25*(P[2:]+P[:-2])
            Q/=np.linalg.norm(Q,axis=1,keepdims=True)+1e-9;P=P+Q*off
            out.append((float(lv),np.hstack([P,Q])))
    return d,out

from scipy.ndimage import map_coordinates
def tomesh(B):
    v,f,_,_=marching_cubes(B,0,spacing=(H,)*3);v+=lo;g=np.gradient(B);ci=((v-lo)/H).T
    nn=np.stack([map_coordinates(q,ci,order=1) for q in g],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;return v,f,nn
def biggest(v,f,nn):
    A=coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),)*2);_,l=connected_components(A,False);k=np.argmax(np.bincount(l));m=l==k;ix=-np.ones(len(v),int);ix[m]=np.arange(m.sum());return v[m],ix[f[m[f[:,0]]]],nn[m]
def save(name,v,f,nn,src,step,off=.004):
    v,f,nn=biggest(v,f,nn);d,R=rings(v,f,nn,src,step,off=off)
    v.astype('<f4').tofile(f'd/{name}v.bin');nn.astype('<f4').tofile(f'd/{name}n.bin');f.astype('<u4').tofile(f'd/{name}f.bin');d.astype('<f4').tofile(f'd/{name}s.bin')
    np.concatenate([r for _,r in R]).astype('<f4').tofile(f'd/{name}r.bin');json.dump({'len':[len(r) for _,r in R],'lv':[a for a,_ in R],'max':float(d.max())},open(f'd/{name}r.json','w'));print(name,v.shape,len(R),sum(len(r) for _,r in R),d.max())
os.makedirs('d',exist_ok=True)
def ax():return X,Y,Z
def box():return lo,hi,H
