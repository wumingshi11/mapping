"""Reproduce the clone experiment in chapter 8. Uses the bundled public Redwood sample."""
from pathlib import Path
import numpy as np
from chair import read, make_model, move, uv, TEST, train, render

def duplicate(model, mode, r=.65):
    P,A,col,T=model
    H=np.linalg.inv(T[TEST])@T[0]
    B=move(P,H)
    a=move(A,H)
    x,y=np.rint(uv(B)).astype(int).transpose(2,0,1)
    fg=np.zeros(x.shape)
    trans=np.ones(x.shape)
    centers=uv(a)
    for k in np.argsort(a[:,2],kind='stable'):
        s=r*A[k,2]/a[k,2]
        d=((x-centers[k,0])**2+(y-centers[k,1])**2)/s**2
        g=np.where((d<=9)&(a[k,2]<B[...,2]),np.exp(-.5*d),0.)
        alpha=.8*g
        if mode=='same': child=alpha
        elif mode=='half': child=alpha/2
        elif mode=='center': child=(1-np.sqrt(.2))*g
        elif mode=='ray': child=1-np.sqrt(1-alpha)
        else: raise ValueError(mode)
        for _ in range(2):
            fg+=trans*child*col[k]
            trans*=1-child
    return fg,trans

def main():
    D,I,T=read(Path(__file__).with_name("SampleRedwoodRGBDImages.zip"))
    model=make_model(D,I,T)
    b=train(D,I,T,model,.65)[0]
    x,y,z,f,t=render(model,TEST,.65)
    original=f+t*b
    print("mode     mean|dT| max|dT| mean|dC| max|dC| flips PSNR")
    for mode in ['base','same','half','center','ray']:
        fg,tr=(f,t) if mode=='base' else duplicate(model,mode)
        pred=fg+tr*b
        dt=np.abs(t-tr)
        dc=np.abs(pred-original)
        flips=np.count_nonzero((tr<.5)!=(t<.5))
        psnr=-10*np.log10(np.mean((pred-I[TEST,y,x])**2))
        print(f"{mode:8} {dt.mean():.7f} {dt.max():.7f} {dc.mean():.7f} {dc.max():.7f} {flips} {psnr:.3f}")
        if mode=='ray':assert dt.max()<1e-12 and dc.max()<1e-12
        if mode in ['same','center']:assert np.all(tr<=t+1e-14)
        if mode=='half':assert np.all(tr>=t-1e-14)
    print('PASS')
if __name__=='__main__':main()
