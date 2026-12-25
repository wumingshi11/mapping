"""Photometric registration with fixed source points and a frozen mask.
Reference odometry and target depth are used only to define a diagnostic oracle.
"""
from pathlib import Path
import numpy as np
from advanced_lab import read, move, q, F, C, TEST

def main():
    D,I,T=read(Path(__file__).with_name('SampleRedwoodRGBDImages.zip'))
    y,x=np.where(np.isfinite(D[0]))
    A=move(q[y,x]*D[0,y,x,None],np.linalg.inv(T[TEST])@T[0])
    z=A[:,2]
    u,v=(F*A[:,:2]/z[:,None]+C).T
    ok=(x>0)&(x<639)&(z>1)&(u>14)&(u<625)&(v>1)&(v<478)
    j,k=np.rint(u[ok]).astype(int),np.rint(v[ok]).astype(int)
    ok[ok]=abs(D[TEST,k,j]-z[ok])<.02
    f=I[TEST]
    u,v,z,ref=u[ok],v[ok],z[ok],I[0,y[ok],x[ok]]
    k=v.astype(int)
    def sample(dx):
        t=u+dx*F/z
        j=t.astype(int)
        left=(1-v+k)*f[k,j]+(v-k)*f[k+1,j]
        right=(1-v+k)*f[k,j+1]+(v-k)*f[k+1,j+1]
        return left+(t-j)*(right-left)-ref,(right-left)*F/z
    r,g=sample(0.)
    e=1e-6
    a=sample(e)[0]
    b=sample(-e)[0]
    smooth=abs((u+.5)%1-.5)>e*F/z
    assert np.max(abs((a-b)[smooth]/(2*e)-g[smooth]))<1e-6
    print('central difference passed:',smooth.sum())
    # Use source contrast for grouping, never a perturbed target derivative.
    contrast=abs(I[0,y[ok],x[ok]+1]-I[0,y[ok],x[ok]-1])/2
    masks=[contrast<=.005,contrast>=.05,np.ones(len(z),bool)]
    offsets=np.arange(-24,25,1)
    losses=np.array([[np.mean(res[m]**2) for m in masks]
                     for res in (sample(i/1000)[0] for i in offsets)])
    for i,m in enumerate(masks):
        print(['flat','edge','all'][i],m.sum(),'best mm',offsets[losses[:,i].argmin()],
              'MSE x 10000 at -12,-6,0,6,12',np.round(1e4*losses[12:37:6,i],4))
        for mm in [0,3,12]:
            r,g=sample(mm/1000)
            delta=-(r[m]@g[m])/(g[m]@g[m])
            print('initial, step, final (mm), mean g^2',mm,round(delta*1000,5),
                  round(mm+delta*1000,5),round(np.mean(g[m]**2),4))

if __name__=='__main__':main()
