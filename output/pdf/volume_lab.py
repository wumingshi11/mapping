"""A metric projective TSDF: voxel integration, trilinear sampling, first hit.
Data from Open3D SampleRedwoodRGBDImages.zip. NumPy and Pillow only.
"""
from pathlib import Path
import numpy as np
from advanced_lab import read, TRAIN, TEST, q, move, project

def integrate(D,T,cell,mu,error):
    # Grid tuples in z,y,x order; volume uses the coordinates of camera 0.
    origin=np.array([.42,-.36,1.48])
    shape=np.ceil(np.array([.72,.44,.68])/cell).astype(int)
    z,y,x=np.indices(shape)
    grid=np.stack([x,y,z],axis=-1).reshape(-1,3)*cell+origin
    A=np.zeros(len(grid))
    W=np.zeros(len(grid))
    for i in TRAIN:
        H=np.linalg.inv(T[i])@T[0]
        if i==3:H[0,3]+=error
        P=move(grid,H)
        u,v,valid=project(P)
        s=D[i,v,u]-P[:,2]
        valid &= np.isfinite(s)&(s>=-mu)
        A[valid]+=np.minimum(s[valid]/mu,1.)
        W[valid]+=1
    return (A/np.maximum(W,1)).reshape(shape),W.reshape(shape),origin

def predict(D,T,cell,mu,error=0.,minimum=1):
    F,W,O=integrate(D,T,cell,mu,error)
    y,x=np.mgrid[182:216,515:561].reshape(2,-1)
    rays=q[y,x]
    H=np.linalg.inv(T[0])@T[TEST]
    hits=np.full(len(x),np.nan)
    prev=np.full(len(x),np.nan)
    step=cell/2
    for z in np.arange(1.52,2.16,step):
        g=(move(rays*z,H)-O)/cell
        j=np.floor(g).astype(int)
        valid=((j>=0)&(j+1<np.array(F.shape[::-1]))).all(axis=1)
        u,v,w=(g-j).T
        ix,iy,iz=np.clip(j,0,np.array(F.shape[::-1])-2).T
        value=np.zeros(len(j))
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    ww=(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
                    valid &= W[iz+c,iy+b,ix+a]>=minimum
                    value+=ww*F[iz+c,iy+b,ix+a]
        cross=np.isnan(hits)&valid&(prev>0)&(value<=0)
        hits[cross]=z-step+step*prev[cross]/(prev[cross]-value[cross])
        prev=np.where(valid,value,np.nan)
    return hits

def main():
    D,_,T=read(Path(__file__).with_name('SampleRedwoodRGBDImages.zip'))
    params=[(5,20,0,1),(10,20,0,1),(10,40,0,1),(10,80,0,1),(20,40,0,1),
            (10,40,12,1),(10,40,12,2),(10,40,12,3),(10,40,12,4)]
    train=D.copy()
    train[TEST]=np.nan
    preds=np.array([predict(train,T,c/1000,m/1000,e/1000,k) for c,m,e,k in params])
    assert np.allclose(preds[2],predict(D,T,.01,.04),equal_nan=True)
    y,x=np.mgrid[182:216,515:561].reshape(2,-1)
    gt=D[TEST,y,x]
    near=np.nanmin(np.stack([D[TEST,y+i,x+j] for i in (-1,0,1) for j in (-1,0,1)]),0)
    far=np.nanmax(np.stack([D[TEST,y+i,x+j] for i in (-1,0,1) for j in (-1,0,1)]),0)
    common=np.isfinite(gt)&np.isfinite(preds).all(axis=0)
    edge=(far-near>.1)&np.isfinite(gt)
    print('valid, edge, common',np.isfinite(gt).sum(),edge.sum(),common.sum())
    for param,pred in zip(params,preds):
        e=np.abs(pred-gt)*1000
        print(param,np.isfinite(e).sum(),np.isfinite(e[edge]).sum(),np.round([np.nanmedian(e),np.nanmean(e),np.nanpercentile(e,95),np.mean(e[common]),np.nanmean(e[edge])],3),int((e>100).sum()))
    err=(preds[0]-gt)*1000
    print('first: too far, too near, edge failures, P90',
          (err>100).sum(),(err<-100).sum(),(np.abs(err[edge])>100).sum(),
          np.nanpercentile(abs(err),90))
    assert np.nanmax(abs(preds[8]-preds[5]))<1e-9
    if '--save' in __import__('sys').argv:
        np.savez('volumes.npz',gt=gt,pred=preds,edge=edge)

if __name__=='__main__':main()
