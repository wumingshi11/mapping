"""Transmittance supervision on the real Redwood crop. Run from any directory.
Deliberately fixes the two triangles, splat geometry and colors. CPU, NumPy only.
"""
from pathlib import Path
import json
import numpy as np
from atlas_lab import read, make_model, sample, evaluate, TRAIN, TEST

def extra(p,b,h,y,mode,k,locked=None):
    idx,w,ids,g=p[:4]
    r=(w*b[idx]).sum(1)-y
    s=1/(1+np.exp(-h[ids]))
    a=s*g
    T=(1-a).prod(axis=0)
    M=1/(1+np.exp(-k*(T-.5)))
    dT=k*M*(1-M)
    if mode=='flat': M,dT=np.ones_like(T),0.
    if mode=='linear': M,dT=T,1.
    if mode=='stop': M,dT=(M if locked is None else locked),0.
    db=np.bincount(idx.ravel(),(w*(M*r)[:,None]).ravel(),minlength=len(b))
    dh=-.5*r*r*dT*T*a*(1-s)/(1-a)
    return .5*(M@(r*r)),db,np.bincount(ids.ravel(),dh.ravel(),minlength=len(h)),M

def sweep():
    D,I,T=read(Path(__file__).with_name('SampleRedwoodRGBDImages.zip'))
    hidden=D.copy(),I.copy()
    for x in hidden:x[TEST]=np.nan
    model=make_model(*hidden,T)
    out={}
    for size in (24,48,96):
        P=[sample(model,i,size) for i in TRAIN]
        Y=[I[i,p[6],p[5]] for i,p in zip(TRAIN,P)]
        mass=sum(np.bincount(p[0].ravel(),p[1].ravel(),minlength=size**2) for p in P)
        test=sample(model,TEST,size)
        x,y,z=test[-3:]
        fg=z-D[TEST,y,x]>.05
        bg=abs(z-D[TEST,y,x])<.03
        assert (fg|bg).all()
        for mode,k,weight,start,end in [('base',10,0,0,0),('flat',10,.2,20,80),('linear',10,.2,20,80),
            ('stop',10,.2,20,80),('live',10,.2,20,80),('live',10,.2,0,60),('live',10,.2,0,160),
            ('live',10,1,20,80),('live',30,.2,20,80),('stop',10,1,20,80)]:
            b=np.full(size**2,.5)
            h=np.full(len(model[1]),np.log(4.))
            key=f'{size}-{mode}-{k}-{weight}-{start}-{end}'
            rows=[]
            if size==48 and mode!='base' and start==20 and weight==.2 and k==10:
                rng=np.random.default_rng(338)
                db,dh=rng.normal(size=len(b)),rng.normal(size=len(h))
                f=lambda t,locked=None:extra(P[0],b+t*db,h+t*dh,Y[0],mode,k,locked)
                L,B,H,M=f(0)
                step=1e-6
                num=(f(step,M)[0]-f(-step,M)[0])/(2*step)
                assert abs(num-B@db-H@dh)<1e-6
                print(mode,'directional check',round(num,8),round(B@db+H@dh,8))
            for it in range(161):
                L,B,H=map(sum,zip(*(evaluate(p,b,h,obs) for p,obs in zip(P,Y))))
                if it in [0,20,40,60,80,100,120,140,160]:
                    pred,tr=evaluate(test,b,h)
                    e=(pred-I[TEST,y,x])**2
                    occ=tr<.5
                    wall=(test[1]*b[test[0]]).sum(1)
                    row=[it,L/3128,*[-10*np.log10(z.mean()) for z in (e,e[fg],e[bg])],
                         (occ&fg).sum()/(occ|fg).sum(),tr[fg].mean(),tr[bg].mean(),
                         np.mean(abs(wall[bg]-I[TEST,y[bg],x[bg]])),np.mean(h)]
                    rows.append([round(float(a),9) for a in row])
                if it==160: break
                if start<=it<end:
                    for p,obs in zip(P,Y):
                        _,db,dh,_=extra(p,b,h,obs,mode,k)
                        B+=weight*db
                        H+=weight*dh
                b=np.clip(b-.8*B/np.maximum(mass,.5),0,1)
                h=np.clip(h-4*H,-8,8)
            out[key]=rows
            print(key,np.round(rows[-1][2:8],5))
    assert abs(out['48-base-10-0-0-0'][-1][2]-33.2452045)<1e-5
    return out
if __name__=='__main__':
    result=sweep()
    if '--save' in __import__('sys').argv:
        Path('mask_runs.json').write_text(json.dumps(result,indent=1)+'\n',encoding='utf8',newline='\n')
