"""Shared mesh texture + splats. A CPU experiment on the bundled Redwood sample.
Only geometry from frame 0, no target masks or target colors in any optimizer.
"""
from pathlib import Path
import json
import numpy as np
from chair import read, make_model, uv, move, F, C, TRAIN, TEST

def mesh(model):
    # Four corners are the rays in camera 0 intersected with the fitted wall.
    P = model[0]
    n = np.cross(P[0,-1]-P[0,0], P[-1,0]-P[0,0])
    n /= np.linalg.norm(n)
    q = np.array([[477,150],[597,150],[597,245],[477,245]])
    ray = np.column_stack([(q-C)/F,np.ones(4)])
    return ray*((n@P[0,0])/(ray@n))[:,None]

def sample(model,i,size,near=.65,shift=0.,perspective=True):
    """Rasterize two triangles, keeping integer pixels in the target camera."""
    _,A,col,T=model
    H=np.linalg.inv(T[i])@T[0]
    H[0,3]+=shift
    V=move(mesh(model),H)
    corners=np.array([[0,0],[1,0],[1,1],[0,1]])*(size-1)
    y,x=np.mgrid[182:216,515:561].reshape(2,-1)
    p=np.column_stack([x,y])
    tex=np.full((len(x),2),np.nan)
    depth=np.zeros(len(x))
    for ids in [[0,1,2],[0,2,3]]:
        v=V[ids]
        # beta = [x,y,1] inv([[x_i,y_i,1]]).  Z = 1 / sum(beta / z).
        beta=np.column_stack([p,np.ones(len(x))])@np.linalg.inv(np.column_stack([uv(v),np.ones(3)]))
        ok=(beta.min(1)>=-1e-10)&(depth==0)
        t=beta[ok]/v[:,2]
        depth[ok]=1/t.sum(1)
        tex[ok]=(t*depth[ok,None] if perspective else beta[ok])@corners[ids]
    assert np.all(depth>0) and np.all((tex>=0)&(tex<size-1))
    j,k=np.floor(tex).astype(int).T
    u,v=(tex-np.floor(tex)).T
    idx=(k*size+j)[:,None]+[0,1,size,size+1]
    w=np.column_stack([(1-u)*(1-v),u*(1-v),(1-u)*v,u*v])
    # Sparse list of covered pixels per Gaussian in camera space.
    a=move(A,H)
    order=np.argsort(a[:,2],kind="stable")
    centers=uv(a)[order]
    radius=near*A[order,2]/a[order,2]
    d2=((p[:,None]-centers)**2).sum(2)/radius**2
    row,rank=np.where((d2<=9)&(a[order,2][None,:]<depth[:,None]))
    m=np.bincount(row,minlength=len(p))
    slot=np.arange(len(row))-(m.cumsum()-m)[row]
    ids=np.zeros((m.max(),len(x)),dtype=int)
    g=np.zeros_like(ids,dtype=float)
    ids[slot,row]=order[rank]
    g[slot,row]=np.exp(-.5*d2[row,rank])
    assert np.allclose(w.sum(1),1)
    return idx,w,ids,g,col[ids],x,y,depth

def evaluate(pack,b,h,truth=None):
    idx,w,ids,g,c,x,y,z=pack
    wall=(b[idx]*w).sum(1)
    s=1/(1+np.exp(-h[ids]))
    a=s*g
    trans=np.vstack([np.ones(len(x)),np.cumprod(1-a,axis=0)])
    pred=(trans[:-1]*a*c).sum(0)+trans[-1]*wall
    if truth is None:return pred,trans[-1]
    e=pred-truth
    db=np.bincount(idx.ravel(),(w*(trans[-1]*e)[:,None]).ravel(),minlength=len(b))
    suffix=wall
    dh=np.zeros_like(a)
    for j in reversed(range(len(a))):
        dh[j]=e*trans[j]*(c[j]-suffix)*a[j]*(1-s[j])
        suffix=a[j]*c[j]+(1-a[j])*suffix
    return .5*(e@e),db,np.bincount(ids.ravel(),dh.ravel(),minlength=len(h))

def fit(model,I,size,mode,shift=0.,steps=160):
    packs=[sample(model,i,size,shift=shift if i==3 else 0) for i in TRAIN]
    b=np.full(size**2,.5)
    h=np.full(len(model[1]),np.log(4.))
    if mode=='bare':
        for pack in packs:pack[3].fill(0)
    def loss(b,h):
        values=[evaluate(p,b,h,I[i,p[6],p[5]]) for i,p in zip(TRAIN,packs)]
        return [sum(v) for v in zip(*values)]
    if size==48 and mode=='joint' and not shift:
        rng=np.random.default_rng(33)
        for db,dh in [(rng.normal(size=len(b)),0),(0,rng.normal(size=len(h)))]:
            eps=1e-5
            _,gb,gh=loss(b,h)
            diff=(loss(b+eps*db,h+eps*dh)[0]-loss(b-eps*db,h-eps*dh)[0])/(2*eps)
            exact=(gb*db).sum()+(gh*dh).sum()
            assert abs(exact-diff)<1e-6,(exact,diff)
            print("directional derivative",exact,diff)
    # Diagonal preconditioner uses fixed, unoccluded footprint weights.
    count=sum(np.bincount(p[0].ravel(),p[1].ravel(),minlength=len(b)) for p in packs)
    if mode=='joint' and not shift:
        support=sum(np.bincount(p[0].ravel(),(p[1]*evaluate(p,b,h)[1][:,None]).ravel(),
                                minlength=len(b)) for p in packs)
        print('support',size,(count>0).sum(),np.median(support[count>0]))
    records=[]
    for step in range(steps+1):
        L,gb,gh=loss(b,h)
        if step in (0,20,steps):records.append([step,2*L/(len(packs)*len(packs[0][5])),b.copy(),h.copy()])
        if step<steps:
            b=np.clip(b-.8*gb/np.maximum(count,.5),0,1)
            if mode=='joint':h=np.clip(h-4*gh,-8,8)
    return records

def main():
    D,I,T=read(Path(__file__).with_name("SampleRedwoodRGBDImages.zip"))
    model=make_model(D,I,T)
    for i in range(len(T)):
        idx,w,_,_,_,x,y,_=sample(model,i,48)
        k=(x==520)&(y==197)
        print('texture at (520,197)',i,idx[k],w[k])
    out={}
    for size in [24,48,96]:
        for mode,offset in [('bare',0.),('fixed',0.),('joint',0.),('joint',.012)]:
            rec=fit(model,I,size,mode,offset)
            p=sample(model,TEST,size)
            if mode=='bare':p[3].fill(0)
            xx,yy,z=p[-3:]
            fg=z-D[TEST,yy,xx]>.05
            bg=abs(z-D[TEST,yy,xx])<.03
            rows=[]
            for step,mse,b,h in rec:
                pred,t=evaluate(p,b,h)
                err=(pred-I[TEST,yy,xx])**2
                psnr=[float(-10*np.log10(e.mean())) for e in [err,err[fg],err[bg]]]
                occ=t<.5
                iou=(occ&fg).sum()/(fg|(occ&bg)).sum()
                rows.append([step,mse,*psnr,float(iou)])
            key=f"{size}-{mode}-{int(offset*1000)}"
            out[key]=rows
            print(key,rows)
            if size==48 and mode=='joint' and not offset:
                print('mask',fg.sum(),bg.sum(),'grid',p[2].shape,'history',rows)
                D2=D.copy();I2=I.copy()
                D2[TEST]=I2[TEST]=np.nan
                other=make_model(D2,I2,T)
                _,_,b2,h2=fit(other,I2,size,mode)[-1]
                assert np.array_equal(b,b2) and np.array_equal(h,h2)
                assert np.array_equal(pred,evaluate(sample(other,TEST,size),b2,h2)[0])
                print("PASS held-out data replacement")
    if '--save' in __import__('sys').argv:
        Path('atlas-results.json').write_text(json.dumps(out,indent=2))

if __name__=='__main__':main()
