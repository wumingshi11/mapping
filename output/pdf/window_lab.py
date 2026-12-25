"""Controlled forward-geometry studies. Ground truth is used to synthesize
perturbations, not to train any model. Only CPU, NumPy, and the Redwood excerpt.
"""
import json,sys
from pathlib import Path
import numpy as np
from advanced_lab import read,q,F,TEST
from view_order import compare

def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)

def attn(x,chunk=None):
    n,d=x.shape
    score=lambda z:x@z.T/np.sqrt(d)
    if chunk is None:
        v=score(x)
        e=np.exp(v-v.max(1,keepdims=True))
        return (e/e.sum(1,keepdims=True))@x
    a=np.zeros_like(x)
    m=np.full((n,1),-np.inf)
    z=np.zeros((n,1))
    for i in range(0,n,chunk):
        k=x[i:i+chunk]
        v=score(k)
        M=np.maximum(m,v.max(1,keepdims=True))
        r=np.exp(m-M)
        e=np.exp(v-M)
        z=z*r+e.sum(1,keepdims=True)
        a=a*r+e@k
        m=M
    return a/z

def run():
    D,I,T=read(Path(__file__).with_name('SampleRedwoodRGBDImages.zip'))
    out={}
    def add(name,x,**fields):
        assert all(len(x)==len(a) and np.isfinite(a).all() for a in fields.values())
        out[name]={k:np.asarray(v).tolist() for k,v in dict(axis=x,**fields).items()}
    y,x=np.indices(D[0].shape)
    mask=(x%4==0)&(y%4==0)&np.isfinite(D[0])
    P=q[mask]*D[0][mask,None]
    # Sim3 radial perturbations and distance loss
    M=np.linalg.inv(T[TEST])@T[0]
    records=[]
    for beta in np.arange(21)*.005:
        def chord(t):
            X=P@M[:3,:3].T
            a,b=X+t,X*(1+beta)+t
            return np.median(np.linalg.norm(unit(a)-unit(b),axis=1))*1e3
        records.append([chord(np.zeros(3)),chord(M[:3,3]),chord(np.array([.2,0,0])),
                         np.median(np.linalg.norm(beta*P,axis=1))*1000])
    A=np.array(records)
    add('bearing',np.arange(21)/2,pure=A[:,0],real=A[:,1],long=A[:,2])
    print('bearing',len(P),M[:3,3],A[::10])
    assert np.max(A[:,0])<1e-10
    # Residual sensitivity of two competing camera parameterizations.
    radius=np.hypot(*(P[:,:2]/P[:,2:]).T)
    rows=[]
    for lo in np.arange(0,.7,.05):
        select=(radius>=lo)&(radius<lo+.05)
        assert select.any()
        alt=P.copy()
        alt[:,:2]/=1.05
        shift=P.copy()
        shift[:,0]-=20*P[:,2]/F
        def med(a):return np.median(np.linalg.norm(a[select]-P[select],axis=1))*1000
        rows.append([med(alt),med(shift),med(P*1.05)])
    A=np.array(rows)
    add('radius',np.arange(len(A))*.05+.025,f=A[:,0],center=A[:,1],scale=A[:,2])
    print('radius',A[[0,6,-1]])
    # One token / frame, low-dimensional measured thumbnail features.
    z=I[:,100:400,120:520].reshape(5,3,100,4,100).mean((2,4))
    x=(z.reshape(5,12)-z.mean())/z.std()
    b=np.linspace(-1,1,x.shape[1])
    err=[]
    for amp in np.arange(21)/10:
        def predict(z):
            h=z.copy()
            h[0]+=amp*b
            return attn(h)
        base=predict(x)
        row=[]
        for i in range(1,5):
            idx=np.roll(np.arange(5),-i)
            alt=predict(x[idx])[np.argsort(idx)]
            row.append(np.sqrt(np.mean((base-alt)**2)))
        err.append(row)
    print('order test',np.array(err)[::10])
    assert np.max(err[0])<1.e-12
    add('order',np.arange(21)/10,**dict(zip('abcd',np.array(err).T)))
    # Generate one feature per 4x4 patch in a 40x48 crop per frame.
    X=I[:,168:208,512:560].reshape(5,10,4,12,4).transpose(0,1,3,2,4).reshape(-1,16)
    X=(X-X.mean())/X.std()
    direct=attn(X)
    for k in (7,32,128,600):
        gap=abs(attn(X,k)-direct).max()
        print('chunk',k,gap)
        assert gap<1.e-10
    # Per-camera pose consistency after local corruption. 1 cm shift in T[3].
    rows=[]
    for mm in range(21):
        poses=T.copy()
        poses[3,0,3]+=mm/1000
        a=compare(T,poses)
        rows.append([a['trans50'],a['trans95'],a['baseline_ratio']])
    print('shift',np.array(rows)[::5])
    add('pairshift',np.arange(21),median=np.array(rows)[:,0],p95=np.array(rows)[:,1])
    return out
if __name__=='__main__':
    out=run()
    if '--save' in sys.argv:Path('window_runs.json').write_text(json.dumps(out,indent=1)+'\n',encoding='utf8',newline='\n')
