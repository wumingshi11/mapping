"""Experiments for the paper workshops. All reference images are local.
Only last-stage diagnostics consume target depth. Units: metres, source pixels.
"""
from pathlib import Path
import numpy as np
from advanced_lab import read, move, q, F, C, TEST, TRAIN
import json

def corr(x,y):
    x=x-x.mean(1,keepdims=True)
    y=y-y.mean(1,keepdims=True)
    return (x*y).sum(1)/np.sqrt((x*x).sum(1)*(y*y).sum(1)+1e-8)

def interp(I,u,v):
    i=np.floor(u).astype(int)
    j=np.floor(v).astype(int)
    a=u-i
    b=v-j
    return (I[j,i]*(1-a)+I[j,i+1]*a)*(1-b)+(I[j+1,i]*(1-a)+I[j+1,i+1]*a)*b

def run():
    D,I,T=read(Path(__file__).with_name("SampleRedwoodRGBDImages.zip"))
    # Per-reference-pixel frontoparallel planes, evaluated in all four images.
    y,x=np.mgrid[40:440:8,48:592:8].reshape(2,-1)
    z=D[0,y,x]
    ok=np.isfinite(z)&(z>1.2)&(z<3.5)
    x,y,z=x[ok],y[ok],z[ok]
    dv,du=np.mgrid[-3:4,-3:4].reshape(2,1,-1)
    rays=q[y[:,None]+dv,x[:,None]+du]
    src=I[0,y[:,None]+dv,x[:,None]+du]
    edge=np.nanmax(D[0,y[:,None]+dv,x[:,None]+du],1)-np.nanmin(D[0,y[:,None]+dv,x[:,None]+du],1)>.1
    M=np.linalg.inv(T)@T[0]
    depths=np.arange(-120,121,10)
    result={}
    proj=lambda a:F*a[...,:2]/a[...,2:]+C
    valid=np.ones_like(edge)
    for j in (1,2,3,4):
        for step in [-.12,.12]:
            u,v=proj(move(rays*(z[:,None,None]+step),M[j])).transpose(2,0,1)
            valid&=((u>0)&(u<639)&(v>0)&(v<479)).all(1)
    x,y,z,rays,src,edge=[a[valid] for a in [x,y,z,rays,src,edge]]
    result['groups']={}
    masks=dict(all=z>0,edge=edge,flat=(src.std(1)<.01)&~edge,
               rich=(src.std(1)>.035)&~edge)
    for k,v in masks.items():
        result['groups'][k]=int(v.sum())
    print(result['groups'])
    scores=[]
    for j in (1,2,3,4):
        rows=[]
        for mm in depths:
            u,v=proj(move(rays*(z[:,None,None]+mm*.001),M[j])).transpose(2,0,1)
            target=interp(I[j],u,v)
            r=corr(src,target)
            rows.append(np.array([np.mean(abs(src-target),1),1-r,1-r*r,target[:,24]]))
        scores.append(rows)
    a=np.array(scores)
    assert np.allclose(corr(src,-src),-corr(src,src))
    var=np.var(np.concatenate((a[:,:,3],np.broadcast_to(src[:,24],(1,len(depths),len(z))))),axis=0)
    result['mm']=depths.tolist()
    for label,loss in [('sad',a[:,:,0].mean(0)),('ncc',a[:,:,1].mean(0)),('sq',a[:,:,2].mean(0)),
             ('short',a[0,:,1]),('long',a[3,:,1]),('var',var)]:
        result[label]={}
        best=depths[np.argmin(loss,axis=0)]
        for group,mask in masks.items():
            sub=best[mask]
            e=np.abs(sub)
            result[label][group]=dict(curve=loss[:,mask].mean(1).tolist(),
                stats=[float(np.median(e)),float(e.mean()),float(np.mean(e<=20)),float(np.mean(e==120))],
                hist=np.bincount((sub+120)//10,minlength=25).tolist())
        print(label, np.round([result[label][g]['stats'] for g in masks],4).tolist())
    # Projection round trip on known target depth, with a fixed reference domain.
    back=[]
    for j in (1,2,3,4):
        U=move(q[y,x]*z[:,None],M[j])
        uv=proj(U)
        u,v=np.rint(uv).astype(int).T
        zz=D[j,v,u]
        ray=np.column_stack([(uv-C)/F,np.ones(len(z))])
        W=move(ray*zz[:,None],np.linalg.inv(M[j]))
        e=np.linalg.norm(proj(W)-np.stack([x,y],1),axis=1)
        back.append([e,abs(zz-U[:,2])*1000])
    result['cycle']={}
    for group,mask in masks.items():
        counts=[]
        for eps in (.1,.25,.5,1,2):
            p,d=np.array(back).transpose(1,0,2)[:,:,mask]
            ok=p<eps
            counts.append([eps,int((ok.sum(0)>=2).sum()),int(((ok&(d<20)).sum(0)>=2).sum()),
                int((ok&(d>=100)).sum())])
        result['cycle'][group]=counts
        print('cycle',group,counts)
    # Rendering after a registration offset. Pixel groups are kept fixed.
    X=move(q[y,x]*z[:,None],M[TEST])
    u,v=proj(X).T
    j,k=np.rint(u).astype(int),np.rint(v).astype(int)
    keep=(abs(D[TEST,k,j]-X[:,2])<.02)&(u>25)&(u<614)
    ref=I[0,y[keep],x[keep]]
    tg=I[TEST]
    result['alignment']={}
    for gain,offset in [(1,0),(1.1,.03),(.8,.04)]:
        rec=[]
        for delta in np.arange(-20,21):
            f0=interp(tg,u[keep]+delta*.001*F/X[keep,2],v[keep])
            current=gain*f0+offset
            A=np.stack([current,np.ones(len(current))],1)
            g,b=np.linalg.lstsq(A,ref,rcond=None)[0]
            r=current-ref
            rfit=current*g+b-ref
            rec.append([int(delta),np.mean(r*r)*1e4,np.mean(rfit*rfit)*1e4,g,b])
        result['alignment'][str(gain)]=rec
        print('alignment',len(ref),gain,np.round(np.array(rec)[[0,20,40]],5).tolist())
    return result
if __name__=='__main__':
    data=run()
    if '--save' in __import__('sys').argv:
        Path('plane_runs.json').write_text(json.dumps(data,indent=1)+'\n',encoding='utf8',newline='\n')
