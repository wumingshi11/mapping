"""三维重建 · Redwood 实训配套程序（第 1、4、5、6、11 章）

依赖 Python 3.10+、NumPy、Pillow。运行 python redwood.py 或直接传入 zip 文件路径。
默认查找与本文件放在一起的 SampleRedwoodRGBDImages.zip。
无需解压，无需 GPU。只读取本地公开数据包，不发送数据，不启动训练服务。
试验定义与课本一致。第 11 章使用第 2 帧的深度作已知遮挡标签。
这是按纹素拟合的教学模型，不是完整的高斯光栅化器。
"""
import sys
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import numpy as np
from PIL import Image
file=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("SampleRedwoodRGBDImages.zip")
if not file.is_file():
    raise SystemExit("请按教材第 71 页 [20] 下载数据并保留压缩包，将路径作为参数传入。")
Z=ZipFile(file)
D=np.stack([np.array(Image.open(BytesIO(Z.read(f'depth/{i:05d}.png')))) for i in range(5)])*.001
C=np.stack([np.array(Image.open(BytesIO(Z.read(f'color/{i:05d}.jpg')))) for i in range(5)])/255.
T=np.loadtxt([l for j,l in enumerate(Z.read('odometry.log').decode().splitlines()) if j%5]).reshape(5,4,4)
y,x=np.indices((480,640))
V=(D>0)&(D<4)
Q=np.stack([(x-319.5)/525,(y-239.5)/525,np.ones_like(x)],-1)
P=Q*D[0,...,None]
def project(P,a,b):
 M=np.linalg.inv(b)@a
 U=P@M[:3,:3].T+M[:3,3]
 uv=np.rint(U[...,:2]*525/np.maximum(U[...,2:],1e-5)+[319.5,239.5]).astype(int)
 u,v=uv[...,0],uv[...,1]
 ok=(U[...,2]>0)&(u>=0)&(u<640)&(v>=0)&(v<480)
 return u.clip(0,639),v.clip(0,479),U[...,2],ok

print("第 1 章 / 重投影。按源点统计，列依次为有效数、中位误差 mm、P95 mm、30 mm 内比例")
print("五帧有效像素", V.sum(axis=(1,2)))
for i in (2,4):
    for label,a,b in [("正确",T[0],T[i]),("恒等",T[0],T[0]),("反向",T[i],T[0])]:
        u,v,z,ok=project(P,a,b)
        mask=V[0] & ok & V[i,v,u]
        err=np.abs(D[i,v,u][mask]-z[mask])*1000
        print(label, i, mask.sum(), *np.round(np.percentile(err,[50,95]),3), round(float(np.mean(err<30)),5))

print("第 4 章 / 点数、法向、RMS mm、P95 mm")
for end in (100,200):
    patch=P[(x>=280)&(x<520)&(y>=32)&(y<end)&V[0]]
    centered=patch-patch.mean(0)
    val,vec=np.linalg.eigh(centered.T @ centered/len(patch))
    normal=vec[:,0]*np.sign(vec[2,0])
    print(len(patch),np.round(normal,6),round(float(1000*np.sqrt(val[0])),4),
          round(float(1000*np.percentile(abs(centered@normal),95)),4))

print("第 5 章 / 深度极差阈值 mm、保留面数、深度跨度 >100 mm 的面数")
depth_mm=np.rint(D[0]*1000).astype(np.int32)
a,b,c,d=depth_mm[:-1,:-1],depth_mm[:-1,1:],depth_mm[1:,:-1],depth_mm[1:,1:]
faces=np.concatenate([np.stack([a,b,c]),np.stack([b,d,c])],axis=1)
span=np.ptp(faces,axis=0)
valid=(faces.min(0)>0)&(faces.max(0)<4000)
for limit in (4000,20,40,80):
    keep_faces=valid & (span<=limit)
    print(limit,keep_faces.sum(),(keep_faces & (span>100)).sum())

print("第 6 章 / 单点双线性采样")
texels=C[0,253:255,290:292,0].reshape(-1)
target=C[2,251,285,0]
coeff=np.array([.28,.12,.42,.18])
def loss(t):
    return .5*(coeff@t-target)**2
grad=(coeff@texels-target)*coeff
eps=1e-5
fd=np.array([(loss(texels+eps*delta)-loss(texels-eps*delta))/(2*eps) for delta in np.eye(4)])
print("颜色、目标、最大梯度误差、一步后损失比",texels*255,target*255,abs(fd-grad).max(),
      loss(texels-grad)/max(loss(texels),1e-20))

print("第 11 章 A / 由平面上的采样点生成逐帧遮挡标记")

# fixed grid on the plane for the five cameras
m=(x>=280)&(x<520)&(y>=32)&(y<100)&V[0]
A=P[m]
mu=A.mean(0)
w,r=np.linalg.eigh(np.cov(A.T,bias=True))
n=r[:,0]*np.sign(r[2,0])
X=Q*(mu@n/(Q@n))[...,None]
roi=(x>=280)&(x<520)&(y>=32)&(y<310)
E=[]; I=[]
for ii in range(5):
 u,v,z,ok=project(X[roi],T[0],T[ii])
 e=z-D[ii,v,u]
 e[~(ok&V[ii,v,u])]=np.nan
 E.append(e);I.append(C[ii,v,u])
e=np.array(E);I=np.array(I)
bg=np.abs(e)<.03
fg=e>.05
tr=np.array([0,1,3,4]);k=2
keep=(fg[tr].any(0)&bg[tr].any(0))
print("背景/前景数、筛选数、第 2 帧背景/前景数",bg.sum(1),fg.sum(1),keep.sum(), np.sum(bg[2]&keep),np.sum(fg[2]&keep))

# A ray-wise local model for texture and foreground alpha
# shape (frames, texels, RGB)
J=I[:,keep]; E=e[:,keep]
b=bg[:,keep]; f=fg[:,keep]; vld=b|f
w=vld[tr,:,None]
def mean_color(weight):
    return (J[tr]*weight).sum(0)/weight.sum(0)
flat=mean_color(w); front=mean_color(f[tr,:,None]); back=mean_color(b[tr,:,None])
# 用 24 个样本检查前景 logit 与背景红色通道。每个样本选择有遮挡的一个训练视角。
sel=np.argsort(np.linalg.norm(flat-front,axis=1))[-24:]
choice=tr[np.argmax(f[tr][:,sel],axis=0)]
bg_rgb=flat[sel]
fg_rgb=front[sel]
ref=J[choice,sel]
def local(b,h):
    a=1/(1+np.exp(-h))
    return .5*np.sum((a*fg_rgb+(1-a)*b-ref)**2,axis=1)
r=.5*(fg_rgb+bg_rgb)-ref
dh=.25*np.sum(r*(fg_rgb-bg_rgb),axis=1)
db=.5*r[:,0]
fdh=(local(bg_rgb,eps)-local(bg_rgb,-eps))/(2*eps)
delta=np.array([eps,0,0])
fdb=(local(bg_rgb+delta,0)-local(bg_rgb-delta,0))/(2*eps)
print("logit / 纹理梯度最大误差",abs(fdh-dh).max(),abs(fdb-db).max())
print("漏掉背景项时，logit 最大误差",abs(fdh-.25*np.sum(r*fg_rgb,axis=1)).max())

print("第 11 章 B / 步数、PSNR [全部/背景/前景] dB、训练 MSE")
def quality(pred):
    col=J[k]
    return [round(float(-10*np.log10(np.mean((pred[m]-col[m])**2))),3) for m in (vld[k],b[k],f[k])]
def fit(use_mask):
    # use single trainable logit per ray group, shared across frames
    # per-texel logit initialized at zero, texture init as flat
    tex=flat.copy(); h=np.zeros((len(tex),1))
    def forward():
        a=f[...,None]/(1+np.exp(-h))
        return a, a*front+(1-a)*tex
    out=[]
    for it in range(301):
        a,pred=forward()
        residual=(pred[tr]-J[tr])*w
        A=a[tr]
        gate=1/(1+np.exp(-10*(.5-A))) if use_mask else 0
        dt=(residual*(1-A)+.1*gate*w*(tex-J[tr])).sum(0)
        dh=(residual*(front-tex)*A*(1-A)).sum((0,2))[:,None]
        if it in (0,10,30,100,300):out.append([it,quality(pred[k]),round(float((residual**2).sum()/(3*w.sum())),7)])
        if it==300:break
        tex-=.2*dt
        h-=5*dh
    print("C" if use_mask else "B")
    for row in out:
        print(*row)
    return tex,h,pred
print("A",quality(flat))
t0,h0,p0=fit(False)
t1,h1,p1=fit(True)
