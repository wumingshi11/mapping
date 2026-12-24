"""Redwood chair occlusion experiment. Run with Python, numpy and Pillow.
Frame 2 supplies camera calibration and pose only until evaluation.
"""
from pathlib import Path
import numpy as np
from advanced_lab import read, F, C, q, move, TRAIN, TEST

U,V = np.meshgrid(np.arange(515,561),np.arange(182,216))
Y,X = np.indices((480,640))
def plane(depth):
    pts = (q*depth[...,None])[135:181,510:581].reshape(-1,3)
    pts = pts[np.isfinite(pts).all(1)]
    mid = pts.mean(0)
    n = np.linalg.eigh(np.cov(pts.T))[1][:,0]
    if n[2]<0: n=-n
    return n, n@mid

def uv(P):
    return F*P[...,:2]/P[...,2:]+C

def make_model(D,I,T):
    n,d = plane(D[0])
    rays=q[V,U]
    P=rays*(d/(rays@n))[...,None]
    # One reference-layer texel per ray. Foreground candidates only from frame 0.
    sel=(X>=498)&(X<590)&(Y>=177)&(Y<225)&(D[0]>1.25)&(D[0]<1.80)
    A=q[sel]*D[0][sel,None]
    col=I[0][sel]
    print("n,d,foreground count",n,d,len(A))
    return P,A,col,T

def render(model,i,radius=.65,offset=0.,clip=True):
    P,A,col,T=model
    H=np.linalg.inv(T[i])@T[0]
    H[0,3]+=offset
    B=move(P,H)
    a=move(A,H)
    px=uv(B)
    x,y=np.rint(px).astype(int).transpose(2,0,1)
    assert np.all((x>=0)&(x<640)&(y>=0)&(y<480))
    tg=np.ones(x.shape)
    fg=np.zeros(x.shape)
    # Sample at rounded image centres, splat at fractional centres.
    # Isotropic physical scale chosen to project to radius pixels in frame 0.
    S=uv(a)
    for k in np.argsort(a[:,2],kind='stable'):
        s=radius*A[k,2]/a[k,2]
        r2=((x-S[k,0])**2+(y-S[k,1])**2)/s**2
        opacity=np.where(r2<=9,.8*np.exp(-.5*r2),0.)
        if clip: opacity*=a[k,2]<B[...,2]
        fg+=tg*opacity*col[k]
        tg*=1-opacity
    return x,y,B[...,2],fg,tg

def train(D,I,T,model,r):
    # Analytic least-squares solution with one constant texture value per ray.
    obs=[]; f=[]; t=[]
    for i in TRAIN:
        x,y,_,fg,tr=render(model,i,r)
        obs.append(I[i,y,x]);f.append(fg);t.append(tr)
    obs,f,t=map(np.stack,(obs,f,t))
    w=(t**2).sum(0)
    b=np.divide((t*(obs-f)).sum(0),w,out=np.full_like(w,.5),where=w>1.e-4)
    return np.clip(b,0,1),obs.mean(0),w,obs,f,t

def inspect_model(model,D,I,T,r):
    b,base,w,obs,f,t=train(D,I,T,model,r)
    x,y,z,fg,tr=render(model,TEST,r)
    pred=fg+tr*b
    # Evaluation starts here. No GT masks in training or rendering.
    gt=I[TEST,y,x]
    e=z-D[TEST,y,x]
    occ=e>.05
    bg=abs(e)<.03
    ok=occ|bg
    out=tr<.5
    tp=(out&occ).sum();fp=(out&bg).sum();fn=(~out&occ).sum()
    def quality(p):
        return [round(float(-10*np.log10(((p-gt)[m]**2).mean())),3)
                for m in (np.ones_like(ok),bg,occ)]
    print("radius, unreliable, background, foreground, TP FP FN, IoU",r,(w<=1e-4).sum(),bg.sum(),occ.sum(),tp,fp,fn,round(tp/(tp+fp+fn),4))
    print("PSNR mean/hybrid (all, background, foreground)",quality(base),quality(pred))
    if r==.65:
        for u,v in [(520,197),(520,200),(525,195),(530,198)]:
            j,k=v-182,u-515
            print(u,v,'xyz',model[0][j,k],'[I,F,T]',np.column_stack([a[:,j,k] for a in (obs,f,t)]).round(6))
            print("weight,tex,mean,x,y,z,depth,fg,T,pred,gt",np.round([w[j,k],b[j,k],base[j,k],x[j,k],y[j,k],z[j,k],D[TEST,y[j,k],x[j,k]],fg[j,k],tr[j,k],pred[j,k],gt[j,k]],6))
    return pred,tr,b,base,gt,occ

def check_grad():
    # One Gaussian, one texel, two observations, known projected kernel.
    g=np.array([.2,.9]); c=.25; y=np.array([.72,.36])
    def loss(b,h):
        a=g/(1+np.exp(-h))
        return .5*np.sum((a*c+(1-a)*b-y)**2)
    b,h=.6,0.
    a=g*.5
    e=a*c+(1-a)*b-y
    grad=np.array([e@(1-a),e@((c-b)*g*.25)])
    eps=1e-5
    fd=np.array([loss(b+eps,h)-loss(b-eps,h),loss(b,h+eps)-loss(b,h-eps)])/(2*eps)
    assert np.max(abs(fd-grad))<1e-8
    print('gradient, finite difference, loss before/after',grad,fd,loss(b,h),loss(b-.5*grad[0],h-5*grad[1]))

def main():
    D,I,T=read(Path(__file__).with_name("SampleRedwoodRGBDImages.zip"))
    model=make_model(D,I,T)
    for r in [.35,.65,1.,1.4]:
        inspect_model(model,D,I,T,r)
    # Change all held-out image/depth values and verify identical prediction.
    b=train(D,I,T,model,.65)[0]
    test_d=D.copy();test_i=I.copy()
    test_d[TEST]=np.nan;test_i[TEST]=np.nan
    m=make_model(test_d,test_i,T)
    assert np.array_equal(b,train(test_d,test_i,T,m,.65)[0])
    assert all(np.array_equal(a,b) for a,b in zip(render(model,TEST),render(m,TEST)))
    check_grad()
    print("No held-out pixel values needed for synthesis.")
if __name__=='__main__':
    main()
