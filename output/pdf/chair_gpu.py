"""CUDA 11.8+ and a compatible GPU. Example command in this directory:
nvcc -ccbin g++-11 -O2 -arch=sm_89 -Xcompiler -fPIC --shared chair.cu -o chair.so.cuda
python3 chair_gpu.py
"""
import ctypes as ct
from chair import *

def pack(model, i, I, radius):
    P,A,col,T=model
    H=np.linalg.inv(T[i])@T[0]
    B=move(P,H)
    a=move(A,H)
    px=np.rint(uv(B)).reshape(-1,2)
    order=np.argsort(a[:,2],kind='stable')
    s=radius*A[order,2]/a[order,2]
    r2=(((px[:,None]-uv(a[order]))/s[None,:,None])**2).sum(2)
    good=(r2<=9)&(a[order,2]<B[...,2].reshape(-1,1))
    j,k=np.nonzero(good)
    g=np.zeros((len(px),int(good.sum(1).max()),2))
    slot=np.cumsum(good,axis=1)[j,k]-1
    g[j,slot,0]=np.exp(-.5*r2[j,k])
    g[j,slot,1]=col[order[k]]
    x,y=px.astype(int).T
    # The target slot of the final view stays zero on device.
    return g,(I[i,y,x] if i!=TEST else np.zeros(len(px))),x,y,B[...,2].ravel()

def experiment(radius):
    D,I,T=read(Path(__file__).with_name("SampleRedwoodRGBDImages.zip"))
    model=make_model(D,I,T)
    rows=[pack(model,i,I,radius) for i in (*TRAIN,TEST)]
    n=U.size;m=max(len(row[0][0]) for row in rows)
    data=np.zeros((n,5,2*m+1))
    for i,(g,c,x,y,z) in enumerate(rows):
        data[:,i,:2*g.shape[1]]=g.reshape(n,-1)
        data[:,i,-1]=c
    out=np.zeros((n,12))
    solve=ct.CDLL(str(Path(__file__).with_name("chair.so.cuda").resolve())).train
    solve.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int,ct.c_int,ct.c_double]
    print("r",radius,"rays",n,"layers",m,"bytes",data.nbytes+out.nbytes)
    for steps,mode,lam in [(0,0,0),(300,2,0),(300,1,0),(30,0,0),(300,0,0),(300,0,.1)]:
        status=solve(data.ctypes.data,out.ctypes.data,n,m,steps,mode,lam)
        if status:raise RuntimeError(status)
        if steps==0:
            *_,fg,tr=render(model,TEST,radius)
            np.testing.assert_allclose(out[:,4],(fg+.5*tr).ravel(),atol=1e-10,rtol=0)
        e=z-D[TEST,y,x]; occ=e>.05; bg=np.abs(e)<.03
        assert (occ|bg).all()
        predicted=out[:,9]<.5
        iou=(predicted&occ).sum()/(predicted|occ).sum()
        error=(out[:,4]-I[TEST,y,x])**2
        psnr=[round(float(-10*np.log10(error[idx].mean())),3) for idx in (occ|bg,bg,occ)]
        train_mse=((out[:,:4]-data[:,:4,-1])**2).mean()
        print(steps,mode,lam,'%.8f'%train_mse,psnr,'%.5f'%iou)
if __name__=="__main__":
    for r in (.35,.65,1.): experiment(r)
