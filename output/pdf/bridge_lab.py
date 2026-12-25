"""Paired experiments, Redwood RGB-D 5-frame excerpt. CPU, no learned weights.
All perturbations generated below are synthetic. The measured depth and camera
trajectory are references only. Run with --save to export JSON to cwd.
"""
import json,sys
from pathlib import Path
import numpy as np
from advanced_lab import read, q, F, C, move, TEST
from atlas_lab import sample, make_model, TRAIN
from plane_sweep import interp

def run(D,I,T):
    out={}
    def add(name,x,**fields):
        assert all(len(x)==len(a) and np.isfinite(a).all() for a in fields.values())
        out[name]={k:np.asarray(v).tolist() for k,v in dict(axis=x,**fields).items()}
    hidden=D.copy(),I.copy()
    for a in hidden:a[TEST]=np.nan
    model=make_model(*hidden,T)
    # Effective observations for each texel, before and after occlusion.
    sizes=np.arange(12,121,6)
    records=[]
    for size in sizes:
        def support(i):
            ids,w,_,g=sample(model,i,size)[:4]
            vis=np.prod(1-.8*g,axis=0)
            hist=lambda a:np.bincount(ids.ravel(),a.ravel(),minlength=size**2)
            return hist(w),hist((w*vis[:,None])**2)
        raw,H=map(np.array,zip(*(support(i) for i in TRAIN)))
        active,info=support(TEST)
        records.append([np.sum(raw.sum(0)>0),np.sum(H.sum(0)>.1),
                    np.sum((H>.1).sum(0)>=2),100*info[H.sum(0)<=.1].sum()/info.sum()])
    A=np.array(records)
    add('foot',sizes,raw=A[:,0],info=A[:,1],multi=A[:,2])
    add('weak',sizes,ratio=A[:,3])
    for n in (24,48,96):print('foot',n,A[sizes==n])
    # Generate six analytic columns for a left camera perturbation.
    y,x=np.where(np.isfinite(D[0]))
    X=move(q[y,x]*D[0,y,x,None],np.linalg.inv(T[TEST])@T[0])
    def proj(a):return (F*a[:,:2]/a[:,2:]+C).T
    u,v=proj(X)
    ok=(u>17)&(u<622)&(v>2)&(v<477)&(X[:,2]>1.)
    x,y,X,u,v=[a[ok] for a in (x,y,X,u,v)]
    valid=abs(D[TEST,np.rint(v).astype(int),np.rint(u).astype(int)]-X[:,2])<.02
    smooth=valid&(np.abs(u-np.rint(u))>.002)&(np.abs(v-np.rint(v))>.002)
    X,u,v,x,y=[a[smooth] for a in (X,u,v,x,y)]
    obs=I[TEST]
    def pred(a):return interp(obs,*proj(a))
    res=pred(X)-I[0,y,x]
    h=.001
    U=(interp(obs,u+h,v)-interp(obs,u-h,v))/(2*h)
    V=(interp(obs,u,v+h)-interp(obs,u,v-h))/(2*h)
    g=F*np.stack([U,V,-(U*X[:,0]+V*X[:,1])/X[:,2]],1)/X[:,2:]
    J=np.column_stack([g,np.cross(X,g)])
    errors=[]
    for j in range(6):
        def f(t):
            e=np.eye(3)[j%3]
            if j<3:return pred(X+t*e)
            return pred(X*np.cos(t)+np.cross(e,X)*np.sin(t)+(X@e)[:,None]*e*(1-np.cos(t)))
        e=1.e-7
        errors.append(float(np.max(abs((f(e)-f(-e))/(2*e)-J[:,j]))))
    print('six columns',len(X),errors)
    assert max(errors)<2.e-5
    # Singular values after eliminating gain and bias. Fixed per-group normalisation.
    E=np.column_stack([pred(X),np.ones(len(X))])
    def fit(sel):
        M=J[sel]
        W=E[sel]
        Z=M-W@np.linalg.lstsq(W,M,rcond=None)[0]
        s=np.linalg.svd(Z,compute_uv=False)/np.sqrt(len(Z))
        d=np.linalg.lstsq(np.column_stack([M,W]),-res[sel],rcond=None)[0]
        print('eig',len(Z),s,'step',d[:6]*1000)
        return s
    allp=np.ones(len(X),bool)
    add('eig',np.arange(1,7),all=fit(allp),low=fit(np.hypot(U,V)<.005),high=fit(np.hypot(U,V)>.05))
    # Known depth + assigned timing. Simulate two motions with a common extrinsic error.
    z=X[::13,2]
    rng=np.random.default_rng(23)
    noise=rng.standard_normal((2,len(z)))*.4
    t=np.arange(-8,25)
    time={}
    for label,speeds in [('constant',[2.,2.]),('near',[2.,2.2]),('reverse',[2.,-2.])]:
        a=np.broadcast_to(F/z,(2,len(z)))
        b=a*np.array(speeds)[:,None]
        measured=a*.006+b*.008+noise
        cost=[]
        offset=[]
        for dt in t*.001:
            y0=measured-b*dt
            p=(a*y0).sum()/(a*a).sum()
            offset.append(p*1000)
            cost.append(np.mean((y0-p*a)**2))
        est=np.linalg.lstsq(np.stack([a.ravel(),b.ravel()],1),measured.ravel(),rcond=None)
        print(label,len(z),est[2],est[0]*1000,np.array(cost)[::8],np.array(offset)[::8])
        time[label]=np.array(cost)
    add('delay',t,**time)
    assert np.ptp(time['constant'])<1e-10
    # LiDAR-like sparse checks. Vary bias of a correlated point-map prediction.
    Y,X=np.indices(D[0].shape)
    mask=(X%4==0)&(Y%4==0)&np.isfinite(D[0])
    P=q[mask]*D[0][mask,None]
    x=X[mask]; y=Y[mask]
    right=x>=400
    A=(x%20==0)&(y%20==0)
    ref=~A
    H=np.linalg.inv(T[TEST])@T[0]
    def warp(p):return proj(move(p,H)).T
    print('anchors',A.sum(),ref.sum(),(A&right).sum(),(ref&right).sum())
    def evaluate(pred,w):
        # Weighted similarity via an orientation-preserving SVD
        w=w[:,None]/w.sum()
        a=(pred*w).sum(0); b=(P*w).sum(0)
        M=(pred-a).T@(w*(P-b))
        U,s,V=np.linalg.svd(M)
        sign=np.array([1,1,np.sign(np.linalg.det(V.T@U.T))])
        R=V.T@np.diag(sign)@U.T
        scale=(s@sign)/(((pred-a)**2*w).sum())
        return scale*((pred-a)@R.T)+b
    rec=[]
    bias=np.arange(21)*.005
    for beta in bias:
        pred=P*(1.2*(1+beta*right[:,None]))
        row=[]
        for w in (A*(~right),A.astype(float),A*np.where(right,10.,1.)):
            xyz=evaluate(pred,w)
            sel=right&ref
            e=1000*np.linalg.norm(xyz-P,axis=1)
            px=np.linalg.norm(warp(xyz)-warp(P),axis=1)
            row.extend([np.median(e[sel]),np.median(px[sel]),np.median(e[ref&~right]),np.mean(e[sel]<50)*100])
        rec.append(row)
    B=np.array(rec)
    for k,name in enumerate(('right','pixel','left','passrate')):
        add(name,100*bias,outside=B[:,k],all=B[:,4+k],favoured=B[:,8+k])
    print('anchors trial @0,5,10%',B[::10])
    assert np.max(B[0].reshape(3,4)[:,:3])<1e-6
    return out

if __name__=='__main__':
    out=run(*read(Path(__file__).with_name('SampleRedwoodRGBDImages.zip')))
    if '--save' in sys.argv:
        Path('bridge_runs.json').write_text(json.dumps(out,indent=1)+'\n',encoding='utf8',newline='\n')
