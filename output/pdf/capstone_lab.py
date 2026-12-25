"""Controlled end-to-end ablation. Perturbed point map to shared mesh + splats.
CPU only. Hides test frame before creating any seed or optimizing appearance.
Run --save to store measured curves under capstone_runs.json in cwd.
"""
import json,sys
import numpy as np
from pathlib import Path
from atlas_lab import read,make_model,evaluate,sample,fit,TEST
from chair import uv

def run():
    D,I,T=read(Path(__file__).with_name("SampleRedwoodRGBDImages.zip"))
    depth,obs=D.copy(),I.copy()
    depth[TEST]=obs[TEST]=np.nan
    model=make_model(depth,obs,T)
    P,A,col,_=model
    Z=sample(model,TEST,48)
    x,y,z=Z[-3:]
    near=z-D[TEST,y,x]>.05
    far=abs(z-D[TEST,y,x])<.03
    assert (near|far).all()
    reference=I[TEST,y,x]
    points=uv(A)
    def score(new,b,h):
        p=sample(new,TEST,48)
        image,tr=evaluate(p,b,h)
        e=(image-reference)**2
        iou=np.count_nonzero(near&(tr<.5))/np.count_nonzero(near|(tr<.5))
        return [-10*np.log10(e.mean()),-10*np.log10(e[near].mean()),-10*np.log10(e[far].mean()),iou]
    _,_,b0,h0=fit(model,obs,48,'joint')[-1]
    rows=[]
    for pc in range(-8,9):
        centers=A*(1+pc/100)
        assert abs(uv(centers)-points).max()<1.e-8
        altered=(P,centers,col,T)
        orig=score(altered,b0,h0)
        _,l1,b,h=fit(altered,obs,48,'joint')[-1]
        after=score(altered,b,h)
        _,l2,b,h=fit(altered,obs,48,'fixed')[-1]
        fixed=score(altered,b,h)
        rows.append([pc,1000*np.median(np.linalg.norm(centers-A,axis=1)),*orig,l1,*after,l2,*fixed])
    B=np.array(rows)
    print('pc,mm,frozen(total,near,far,iou),mse,joint(total,near,far,iou),mse,fixed(total,near,far,iou)')
    print(np.round(B[::4],6))
    print('best offsets',B[np.argmax(B[:,[2,3,5,7,8,10,12,13,15]],axis=0),0])
    print('min mse',B[np.argmin(B[:,[6,11]],axis=0),0])
    assert np.allclose(B[8,2:6],B[8,7:11]) and abs(B[8,2]-33.2452045)<1.e-5
    out={'rows':B.tolist()}
    for metric,i in zip(['score','near','far','iou'],range(2,6)):
        out['seed'+metric]=dict(axis=B[:,0].tolist(),freeze=B[:,i].tolist(),joint=B[:,i+5].tolist(),fixed=B[:,i+10].tolist())
    return out
if __name__=='__main__':
    result=run()
    if '--save' in sys.argv:Path('capstone_runs.json').write_text(json.dumps(result,indent=1)+'\n',encoding='utf8',newline='\n')
