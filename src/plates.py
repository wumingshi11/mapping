"""Vector plots drawn from experiment logs. Curves never read PDF text."""
import numpy as np,json
from pathlib import Path
from functools import lru_cache
@lru_cache(None)
def db(key):
    return json.loads(Path(__file__).with_name(key+'.json').read_text(encoding='utf8'))

def spec(name):
    if name=='hole':
        d=db('atlas_runs')['hole']
        return '平均亮度改变量绝对值 × 100','开口宽度 / px',d['axis'],[('全图',d['all']),('近物',d['occ']),('墙面',d['visible'])],'在第 2 帧的投影上人为开孔，令孔内背景为 0.15。每条线的分母是各自区域总面积，包含未改变的像素。'
    if name.startswith('mask'):
        m=db('mask_runs')
        keys=['base-10-0-0-0','flat-10-0.2-20-80','stop-10-0.2-20-80','live-10-0.2-20-80']
        lab=['无辅助','常量','停止梯度','完整路径']
        field={'mask_psnr':2,'mask_fg':6,'mask_mse':1,'mask_wall':4,'mask_iou':5}[name]
        data=[np.array(m['48-'+k])[1:] for k in keys]
        unit={2:'全区 PSNR / dB',6:'遮挡区平均透射率',1:'光度均方误差',4:'墙面 PSNR / dB',5:'遮挡 IoU'}[field]
        return unit,'更新次数',data[0][:,0],[(l,d[:,field]) for l,d in zip(lab,data)],'Redwood　48 × 48 图集，四条曲线使用同一初值。辅助监督仅在第 20 到第 79 次更新时启用。'
    d=db('plane_runs')
    if name.startswith('align'):
        field=1 if name=='align_raw' else 2
        return ('直接比较' if field==1 else '拟合增益和偏置后')+'　MSE × 10000','平移 / mm',np.arange(-20,21),[(k+' 倍',np.array(v)[:,field]) for k,v in d['alignment'].items()],'Redwood　3015 个投影点，当前图分别保持原样、增亮并加 0.03、变暗并加 0.04。补偿后三条线重合。'
    if name.startswith('mvs'):
        _,field,group=name.split('_')
        if field=='hist':
            return '每个候选被选为最优的点数','候选偏移 / mm',d['mm'],[(l,d[k][group][field]) for k,l in [('short','第 1 帧'),('long','第 4 帧'),('ncc','四帧平均')]],'Redwood　同一视图使用 7 × 7 窗口，候选为实测光轴深度加横轴偏移。两端堆积时要检查搜索范围。'
        return '平均代价','候选偏移 / mm',d['mm'],[(l,d[group][k][field]) for k,l in [('all','全体'),('edge','深度边缘'),('rich','强纹理'),('flat','弱纹理')]],'Redwood　各组独立平均。横坐标为相对实测深度的偏移，曲线极小处不等于逐像素最优位置的平均。'
    from evidence import series
    return series(name)

def matrix(b,name,y):
    from PIL import Image
    from reportlab.lib.utils import ImageReader
    k=0 if name=='rendering' else 3
    labels=['实测灰度','只读墙纹理','透射合成','实测深度分区','预测不透明度','绝对误差 × 8']
    b.rect(b.L,y,b.B,183,b.paper)
    for j,a in enumerate(db('atlas_runs')['grid'][k:k+3]):
        x=b.L+9+j*158
        v=np.rint(np.asarray(a)*255).astype(np.uint8)
        im=Image.fromarray(v).resize((460,340),resample=0)
        b.c.drawImage(ImageReader(im),x,b.H-y-147,146,146*34/46)
        b.txt(x+73,y+25,labels[k+j],11,'B',b.navy,'m')
        b.txt(x+73,y+167,['目标图','不经前景','前景与背景','白为近物','白为不透明','白为偏差大'][k+j],9,'C',b.gray,'m')
    b.para('随书 Redwood 第 2 帧，46 × 34 像素原位放大。'+('三幅图来自同一裁剪。墙纹理与前景透明度由四帧共同优化。' if not k else '分区由深度仅在评分时生成。误差值放大八倍后在白色处截断。'),y+191,9.6,'C',b.gray,14.5)

def chart(b,name,y):
    if name in ['rendering','residual']:return matrix(b,name,y)
    title,xlab,x,series,caption=spec(name)
    x=np.array(x,float)
    series=[(label,np.asarray(vals,float)) for label,vals in series]
    assert all(x.shape==a.shape and np.isfinite(a).all() for _,a in series)
    colors=[b.navy,b.red,b.teal,'#8155A1','#BC762B']
    v=np.concatenate([a for _,a in series])
    lo,hi=v.min(),v.max()
    span=max(hi-lo,1e-8)
    lo-=span*.04;hi+=span*.04
    x0=b.L+63;w=b.B-84
    b.rect(b.L,y,b.B,185,b.paper)
    b.txt(b.L+11,y+17,title,10.4,'B',b.navy,maxw=202)
    for i,(l,_) in enumerate(series):
        a=b.L+217+i*(b.B-218)/len(series)
        b.line(a,y+13,a+10,y+13,colors[i],2)
        b.txt(a+13,y+16.5,l,9.3,'C',b.ink,maxw=(b.B-218)/len(series)-15)
    def X(t):return x0+w*(t-x.min())/(x.max()-x.min())
    def Y(t):return y+143-108*(t-lo)/(hi-lo)
    for t in np.linspace(v.min(),v.max(),5):
        b.line(x0,Y(t),x0+w,Y(t),'#D0DCE2',.55)
        b.txt(x0-6,Y(t)+3,f'{t:.5g}',8.9,'A',b.gray,'r',52)
    for t in x[np.unique(np.linspace(0,len(x)-1,min(8,len(x))).round().astype(int))]:
        b.txt(X(t),y+157,f'{t:.4g}',9,'A',b.gray,'m')
    b.txt(x0+w/2,y+177,xlab,9.6,'C',b.ink,'m')
    for j,(_,a) in enumerate(series):
        for i in range(len(x)-1):
            b.line(X(x[i]),Y(a[i]),X(x[i+1]),Y(a[i+1]),colors[j],1.4)
        if len(x)<=30:
            for t,vv in zip(x,a):b.dot(X(t),Y(vv),1.9,colors[j])
    assert b.para(caption,y+191,9.6,'C',b.gray,14.5)<=y+231,caption
