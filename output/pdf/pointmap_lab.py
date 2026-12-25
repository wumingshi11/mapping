"""Redwood controlled calibration of point maps. No pretrained weights.
Reconstruct camera-0 coordinates using perturbed source depths, never target pixels.
"""
from pathlib import Path
import numpy as np
from advanced_lab import read, move, q, F, C, TEST
from view_order import compare

def estimate(src,dst):
    x=src-src.mean(0)
    y=dst-dst.mean(0)
    u,s,v=np.linalg.svd(x.T@y)
    flip=np.eye(3)
    flip[-1,-1]=np.sign(np.linalg.det(v.T@u.T))
    R=v.T@flip@u.T
    scale=(s@np.diag(flip))/(x*x).sum()
    t=dst.mean(0)-scale*(R@src.mean(0))
    return scale,R,t,s

def run():
    D,I,T=read(Path(__file__).with_name('SampleRedwoodRGBDImages.zip'))
    y,x=np.indices(D[0].shape)
    keep=(x%4==0)&(y%4==0)&np.isfinite(D[0])
    P=q[keep]*D[0][keep,None]
    X=x[keep]
    z=P[:,2]
    anchor=X<240
    test=X>=400
    M=np.linalg.inv(T[TEST])@T[0]
    def target(p):
        proj=move(p,M)
        return F*proj[:,:2]/proj[:,2:]+C
    print('training, test',anchor.sum(),test.sum())
    alt=q[keep].copy()
    alt[:,:2]/=1.05
    for label,pred in [('global',P*1.1),('local',P*(1+.1*test[:,None])),
                       ('inverse',P/(1+.04*z[:,None])),('focal',alt*z[:,None])]:
        scale,R,t,s=estimate(pred[anchor],P[anchor])
        corrected=scale*(pred@R.T)+t
        xyz=1000*np.linalg.norm(corrected-P,axis=1)
        px=np.linalg.norm(target(corrected)-target(P),axis=1)
        print(label, np.round([scale,np.median(xyz[anchor]),np.median(xyz[test]),
                         np.percentile(xyz[test],95),np.median(px[test]),np.percentile(px[test],95)],5))
        if label=='global':assert xyz.max()<1e-7
    for mm in (0,2,5,10):
        t=T.copy()
        t[3,0,3]+=mm/1000
        a=compare(T,t)
        print('frame 3 shift',mm,np.round([a['rot95_deg'],a['trans50'],a['trans95'],a['baseline_ratio']],6))
    print('center range m',np.ptp(T[:,:3,3],axis=0))

if __name__=='__main__':run()
