"""Redwood planar support, mip levels and sub-pixel footprint tests.
Run with --save for plots. Synthetic apertures and perturbations, measured RGB-D.
"""
from pathlib import Path
import sys,json
import numpy as np
from atlas_lab import read,make_model,sample,evaluate,fit,TEST,mesh,move,F,C

def run():
    D,I,T=read(Path(__file__).with_name("SampleRedwoodRGBDImages.zip"))
    hidden=D.copy(),I.copy()
    for x in hidden:x[TEST]=np.nan
    model=make_model(*hidden,T)
    n=48
    _,_,b,h=fit(model,hidden[1],n,'joint')[-1]
    pack=sample(model,TEST,n)
    ids,w,_,_,_,x,y,Z=pack
    output,tr=evaluate(pack,b,h)
    ref=I[TEST,y,x]
    wall=(b[ids]*w).sum(1)
    fg=Z-D[TEST,y,x]>.05
    proj=move(mesh(model),np.linalg.inv(T[TEST])@T[0])
    normal=np.cross(proj[1]-proj[0],proj[2]-proj[0])
    ray=np.column_stack([((np.stack([x,y],1)-C)/F),np.ones(len(x))])
    direct=(proj[0]@normal)/(ray@normal)
    assert np.max(abs(Z-direct))<1e-10
    # Compare full perspective lookup with affine interpolation.
    affine=sample(model,TEST,n,perspective=False)
    xy=np.mgrid[0:n,0:n][::-1].reshape(2,-1).T
    tex=lambda p:(p[1][...,None]*xy[p[0]]).sum(1)
    err=np.linalg.norm(tex(affine)-tex(pack),axis=1)
    approx=evaluate(affine,b,h)[0]
    print('depth check',np.max(abs(Z-direct)),'uv drift',np.percentile(err,[50,95,100]))
    def db(a):return -10*np.log10(np.mean((a-ref)**2))
    print('full, affine, wall',db(output),db(approx),db(wall))
    # Open a virtual rectangular hole in the middle of the patch. A constant
    # distant backdrop is deliberately inserted for rays going through it.
    delta=[]
    for width in range(0,25):
        open_=(x>=532-width//2)&(x<532+width-width//2)&(y>=186)&(y<212)
        diff=tr*(.15-wall)*open_
        delta.append([100*open_.mean(),100*np.abs(diff).mean(),100*np.abs(diff[fg]).mean(),100*np.abs(diff[~fg]).mean()])
    delta=np.array(delta)
    print('aperture',delta[::8])
    # Render the same learned texture after repeated 2x2 mean pooling.
    rows=[]
    for s in (48,24,12,6):
        p=sample(model,TEST,s)
        img=evaluate(p,b,h)[0]
        rows.append([s,db(img),100*np.mean(abs(img-output)),100*np.mean(abs(img[~fg]-ref[~fg]))])
        if s>6:b=b.reshape(s//2,2,s//2,2).mean((1,3)).ravel()
    print('mip stress',np.array(rows))
    shape=(34,46)
    raw=[ref,wall,output,fg.astype(float),1-tr,abs(output-ref)*8]
    return dict(hole=dict(axis=list(range(25)),all=delta[:,1].tolist(),occ=delta[:,2].tolist(),visible=delta[:,3].tolist()),
                grid=[np.clip(a.reshape(shape),0,1).tolist() for a in raw],pool=rows)

if __name__=='__main__':
    out=run()
    if '--save' in sys.argv:Path('atlas_runs.json').write_text(json.dumps(out,indent=1)+'\n',encoding='utf8',newline='\n')
