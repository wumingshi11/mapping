"""Compact perturbation experiments for the reconstruction reader.
All quantities here are deterministic. Run python output/pdf/study_lab.py --save.
"""
from pathlib import Path
import json
import numpy as np
from advanced_lab import read, q, F, C, move, TEST
from volume_lab import integrate
from pointmap_lab import estimate
from plane_sweep import interp

def groups(D,I,T):
    results={}
    def save(name,xx,**data):
        assert all(len(xx)==len(a) and np.isfinite(a).all() for a in data.values())
        results[name]={'axis':np.asarray(xx).tolist(),**{k:np.asarray(a).tolist() for k,a in data.items()}}
    zaxis=np.arange(1.54,2.081,.005)
    for offset in (0.,.012):
        slices={}
        field,W,O=integrate(D,T,.005,.02,offset)
        for u,v in [(520,197),(520,200),(540,197)]:
            j=np.rint((zaxis[:,None]*q[v,u]-O)/.005).astype(int)
            x,y,z=j.T
            ok=W[z,y,x]>0
            slices[str(v*1000+u)]=np.where(ok,field[z,y,x],-2)
        save('tsdf'+str(offset),np.round(zaxis*1000),**slices)
    # Graph on reference pixels. Dirichlet smoothing across a missing strip.
    L=np.diag([1]+[2]*39+[1])-np.eye(41,k=1)-np.eye(41,k=-1)
    line=D[0,174:215,520].copy()
    valid=np.isfinite(line)
    mask=valid.copy()
    center=np.nanargmax(abs(np.diff(line)))
    mask[center-3:center+5]=False
    line=np.nan_to_num(line)
    jump=L.copy()
    jump[center,center]-=1
    jump[center+1,center+1]-=1
    jump[center,center+1]=jump[center+1,center]=0.
    def smooth(l,w):return np.linalg.solve(l+w*np.diag(mask.astype(float)),w*mask*line)
    save('strip',np.arange(174,215),obs=line,soft=smooth(L,.2),strong=smooth(L,50),cut=smooth(jump,50))
    print('gap',174+center,line[center: center+2])
    # NeuS crossing and sampling phase using a real observed axial depth.
    d=D[TEST,197,520]
    r=np.arange(-60,61)*.001
    def density(z,s):
        p=1/(1+np.exp(s*z))
        return s*p*(1-p)
    save('sharp',r*1000,s50=density(r,50),s100=density(r,100),s200=density(r,200))
    phase=np.arange(41)*.0005
    def slab(w,step):
        a=(np.arange(-10,11)[None,:]*step+phase[:,None])+d
        sd=np.abs(a-d)-w*.5
        occ=1/(1+np.exp(-500*sd))
        return 1-np.prod(np.minimum(1,occ[:,1:]/occ[:,:-1]),axis=1)
    save('slab',phase*1000,w4=slab(.004,.02),w12=slab(.012,.02),fine=slab(.004,.005))
    # Angular footprint and the density split decision.
    x=np.arange(-40,41)*.1
    a=.8*np.exp(-x*x/2)
    save('clone',x,one=a,two=1-(1-a)**2,half=1-(1-a*.5)**2,peak=1-(1-(1-np.sqrt(.2))*a/.8)**2)
    ratio=np.arange(0,101)/100
    save('split',ratio,net=np.abs(2*ratio-1),abs=np.ones_like(ratio),rms=np.sqrt(1-(2*ratio-1)**2))
    # Intersection and blending.
    x=np.linspace(-.3,.3,61)
    save('incline',x,plane=2/(1-.75*x),linear=2+1.5*x,constant=np.ones_like(x)*2)
    a=np.linspace(0,1,101)
    save('layers',a,mean=2-.35*a,median=np.where(a>=.5,1.65,2.),param=(2*(1-a)+1.65*.6*a)/(1-.4*a))
    # Spatial profiles of plane supervision and tessellation.
    x=np.linspace(0,.2,41)
    save('curve',x*1000,small=1000*(np.sqrt(.25**2+x*x)-.25),large=1000*(np.sqrt(1+x*x)-1),flat=x*0)
    lam=np.linspace(0,10,51)
    save('bind',lam,x=30*(4+lam)/(4+5*lam),y=30*lam/(4+5*lam),gap=120/(4+5*lam))
    # Time alignment: linearised information with the mean removed.
    v=np.linspace(.01,2,60)
    save('clock',v,bad=1000*.005*np.sqrt(2)/v,good=1000*.005*np.sqrt(2)/(4+v))
    # Rendering residual after a change of assumed visibility.
    y,x=np.where(np.isfinite(D[0]))
    A=move(q[y,x]*D[0,y,x,None],np.linalg.inv(T[TEST])@T[0])
    u,v=(F*A[:,:2]/A[:,2:]+C).T
    good=(u>17)&(u<622)&(v>2)&(v<477)&(A[:,2]>1.)
    x,y,A,u,v=[a[good] for a in (x,y,A,u,v)]
    keep=abs(D[TEST,np.rint(v).astype(int),np.rint(u).astype(int)]-A[:,2])<.02
    dx=np.arange(-24,25)
    losses=[]
    for s in dx:
        e=interp(I[TEST],u+s*.001*F/A[:,2],v)-I[0,y,x]
        hub=np.where(abs(e)<.03,e*e,.06*abs(e)-.0009)
        losses.append([e@e/len(e),np.mean(e[keep]**2),hub.mean(),hub[keep].mean()])
    loss=1.e4*np.array(losses)
    save('reg',dx,raw=loss[:,0],mask=loss[:,1],huber=loss[:,2],both=loss[:,3])
    print('registration',len(x),int(keep.sum()),dx[loss.argmin(0)],loss[24])
    # Local scale drift and length of support in the left anchor region.
    y,x=np.indices(D[0].shape)
    sel=(x%4==0)&(y%4==0)&np.isfinite(D[0])
    pts=q[sel]*D[0][sel,None]
    x=x[sel]
    left=x<240
    right=x>=400
    errors=[]
    for bias in np.arange(21)*.005:
        pred=pts*(1+bias*right[:,None])
        row=[]
        for w in (left,np.ones_like(left),right):
            s,R,t,_=estimate(pred[w],pts[w])
            err=1000*np.linalg.norm(s*(pred@R.T)+t-pts,axis=1)
            row.extend([np.median(err[left]),np.median(err[right])])
        errors.append(row)
    save('scale',np.arange(21)*.5,**dict(zip(['ll','lr','al','ar','rl','rr'],np.array(errors).T)))
    # Attention and relative scale, ideal arithmetic.
    n=np.arange(2,65)
    save('attention',n,local=n*1024**2/1e6,globalfull=(n*1024)**2/1e6,hybrid=(.75*(n*1024)**2+.25*(n*8)**2)/1e6)
    e=np.arange(0,31)
    save('auc',e,strict=np.maximum(0,1-e/3),loose=np.maximum(0,1-e/30))
    return results

if __name__=='__main__':
    result=groups(*read(Path(__file__).with_name("SampleRedwoodRGBDImages.zip")))
    if '--save' in __import__('sys').argv:
        Path('study_runs.json').write_text(json.dumps(result,indent=1)+'\n',encoding='utf8',newline='\n')
