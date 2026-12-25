"""Projective surfels from one Redwood frame. Deliberately no optimization."""
from pathlib import Path
import numpy as np
from advanced_lab import F,C,q,move,read,TEST
from chair import uv

def predict(D,T,spacing,limit,rad,planes):
    H=np.linalg.inv(T[TEST])@T[0]
    P=q*D[0,:,:,None]
    y,x=np.mgrid[182:216,515:561].reshape(2,-1)
    # Sample source grid, local 5x5 covariance with a depth-edge guard.
    v,u=np.mgrid[166:234:spacing,490:590:spacing].reshape(2,-1)
    i,j=np.mgrid[-2:3,-2:3].reshape(2,-1)
    pts=P[v[:,None]+i,u[:,None]+j]
    cent=P[v,u]
    ok=np.abs(pts[:,:,2]-cent[:,2,None])<limit
    wt=ok/np.maximum(1,ok.sum(1,keepdims=True))
    avg=np.sum(np.nan_to_num(pts)*wt[:,:,None],1)
    diff=np.nan_to_num(pts-avg[:,None])
    cov=np.einsum('nki,nkj,nk->nij',diff,diff,wt)
    eig,R=np.linalg.eigh(cov)
    sel=(ok.sum(1)>=8)&np.isfinite(cent).all(1)&(eig[:,1]>1e-10)
    centers=move(cent[sel],H)
    normals=R[sel,:,0]@H[:3,:3].T
    scale=cent[sel,2]/F*rad
    order=np.argsort(centers[:,2],kind='stable')
    xy=uv(centers)
    a=np.column_stack([x,y])
    rays=q[y,x]
    tr=np.ones(len(x));mean=np.zeros_like(tr)
    med=np.full_like(tr,np.nan)
    byid=np.full(len(x),-1)
    for m in order:
        hit=np.flatnonzero(((a-xy[m])**2).sum(1)<=(4*rad)**2)
        if not len(hit):continue
        c=centers[m]
        n=normals[m]
        den=rays[hit]@n
        t=np.divide(n@c,den,out=np.zeros_like(den),where=abs(den)>.10)
        diff=rays[hit]*t[:,None]-c
        rho=(diff*diff).sum(1)/scale[m]**2
        valid=(t>0)&(rho<9.)
        idx=hit[valid]
        alpha=.85*np.exp(-.5*rho[valid])
        z=t[valid] if planes else np.full(len(idx),c[2])
        take=tr[idx]>.5
        med[idx[take]]=z[take]
        byid[idx[take]]=m
        mean[idx]+=tr[idx]*alpha*z
        tr[idx]*=1-alpha
    valid=tr<=.5
    med[~valid]=np.nan
    mean=np.divide(mean,1-tr,out=np.full_like(mean,np.nan),where=valid)
    return med,mean,tr,byid

def main():
    D,_,T=read(Path(__file__).with_name("SampleRedwoodRGBDImages.zip"))
    y,x=np.mgrid[182:216,515:561].reshape(2,-1)
    obs=D.copy()
    obs[1:]=np.nan
    preds={}
    for name,step,limit,r in [('dense',1,.04,.65),('coarse',3,.04,1.8),
                              ('wide',3,.04,3.),('cross',3,1.,1.8)]:
        first=predict(obs,T,step,limit,r,True)
        second=predict(obs,T,step,limit,r,False)
        assert np.array_equal(first[2],second[2]) and np.array_equal(first[3],second[3])
        preds[name+'-center']=second[0]
        preds[name+'-plane']=first[0]
        preds[name+'-mean']=first[1]
    gt=D[TEST,y,x]
    arr=np.stack(list(preds.values()))
    common=np.isfinite(arr).all(0)&np.isfinite(gt)
    print('common',common.sum())
    for tag,p in preds.items():
        e=abs(p-gt)*1000
        print(tag,np.isfinite(e).sum(),np.round([np.nanmedian(e),np.nanmean(e),np.nanpercentile(e,95),np.mean(e[common])],3),int((e>100).sum()))
    if '--save' in __import__('sys').argv:
        np.savez('discs.npz',gt=gt,**preds)
if __name__=='__main__':main()
