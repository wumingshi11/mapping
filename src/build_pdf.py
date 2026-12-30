from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor,Color
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
import math, random, re, sys
from math import sin,cos,pi,exp,sqrt
from functools import lru_cache
ROOT = Path(__file__).resolve().parents[1]
local_reader = False
folder = ROOT / 'output' / 'local'
if __name__ == '__main__':
    import book_paths as book
    local_reader = book.has_appendix
    out = book.pdf
for name,file,num in [('C','msyh.ttc',0),('B','msyhbd.ttc',0),('M','cambria.ttc',1),('A','arial.ttf',0),('D','arialbd.ttf',0),('K','consola.ttf',0)]:
    pm.registerFont(TTFont(name,'C:/Windows/Fonts/'+file,subfontIndex=num))
W,H=A4
running_title = '从激光几何到混合训练'
home_page = 'p2'
questions={};solutions={}
if __name__ == '__main__':
    from io import BytesIO
    buffer = BytesIO()
    c=Canvas(buffer,pagesize=A4,pageCompression=1)
    c.setTitle('三维重建 · 从激光几何到混合训练')
    c.setAuthor('三维重建 · 春季研习教材')

navy='#112C41'; ink='#203847';gray='#496572';lite='#EAF2F3';paper='#F4F8F8'; teal='#00776E';red='#B94E2E'; gold='#FFB16B';blue='#295E99';white='#FFFFFF';muted='#96B2BB';mint='#5CE3C5'
L=47;R=W-L;B=R-L
missing=set()
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,a,b,col=gray,w=1,dash=None):
    c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.setDash(dash or []);c.line(x,H-y,a,H-b);c.setDash([])
def poly(pts,col,stroke=None,sw=.6):
    p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
    for x,y in pts[1:]:p.lineTo(x,H-y)
    p.close();c.setFillColor(HexColor(col));c.setStrokeColor(HexColor(stroke or col));c.setLineWidth(sw);c.drawPath(p,fill=1,stroke=bool(stroke))
def dot(x,y,r=2,col=red):
    c.setFillColor(HexColor(col));c.circle(x,H-y,r,stroke=0,fill=1)
def ell(x,y,rx,ry,angle=0,col=teal,alpha=.45):
    c.saveState();c.translate(x,H-y);c.rotate(angle)
    c.setFillAlpha(alpha);c.setFillColor(HexColor(col));c.ellipse(-rx,-ry,rx,ry,fill=1,stroke=0);c.restoreState()
@lru_cache(None)
def ft(ch,f):
    for g in [f,'M','C']:
        if ord(ch) in pm.getFont(g).face.charWidths:return g
    missing.add(ch);return 'C'
@lru_cache(None)
def wd(ch,f,s):return pm.stringWidth(ch,ft(ch,f),s)
def width(t,f,s):return sum(wd(a,f,s) for a in t)
def txt(x,y,t,s=10,f='C',col=ink,align='l',maxw=2000):
    t=str(t);w=width(t,f,s)
    if w>maxw:s*=maxw/w;w=maxw
    if s<7.8: print('small',c.getPageNumber(),round(s,1),t[:40])
    x-=w*dict(l=0,m=.5,r=1)[align]
    if x<-.1 or x+w>W+.1:print('x-over',t)
    c.setFillColor(HexColor(col))
    start=0
    while start<len(t):
        g=ft(t[start],f);k=start+1
        while k<len(t) and ft(t[k],f)==g:k+=1
        part=t[start:k];c.setFont(g,s);c.drawString(x,H-y,part);x+=pm.stringWidth(part,g,s);start=k
def wrap(t,w,s,f):
    chunks=re.findall(r'[a-zA-Z0-9_./+\-]*[0-9][a-zA-Z0-9_./+\-]*(?:%|°)?[，。）》】、！？：；”]*|[a-zA-Z0-9_./+\-]+(?:%|°)?|.',t);res=[];u='';d=0
    for z in chunks:
        a=width(z,f,s)
        if d+a>w and u:
            if z in '，。）》】、！？：；”%°）' or u[-1] in '《（“【':
                h=u[-1];u=u[:-1];res.append(u);u=h+z;d=width(u,f,s);continue
            res.append(u.rstrip());u='';d=0
        if not u and z==' ':continue
        u+=z;d+=a
    if u:res.append(u.rstrip())
    return res
def para(t,y,s=11,f='C',col=ink,lead=19,x=L,w=B,draw=True):
    for u in wrap(t,w,s,f):
        if draw:txt(x,y+s,u,s,f,col,maxw=w)
        y+=lead
    return y
def arrow(x,y,x1,y1,col=teal,sw=1.4):
    line(x,y,x1,y1,col,sw);a=math.atan2(y1-y,x1-x)
    poly([(x1,y1)]+[(x1-6*cos(a+i),y1-6*sin(a+i)) for i in (-.44,.44)],col)
def ground(x,y,cols=7,rows=4):
    for i in range(cols+1):line(x+16*i,y,x+16*i+9*rows,y-10*rows,teal,.75)
    for j in range(rows+1):line(x+9*j,y-j*10,x+9*j+cols*16,y-j*10,teal,.75)

@lru_cache(None)
def equation(expression):
    # Render math with the vector paths of STIX via Matplotlib. No external TeX.
    import matplotlib as mpl
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    with mpl.rc_context({'mathtext.fontset':'stix'}):
        p=TextPath((0,0),'$'+expression+'$',size=15,prop=FontProperties(family='STIXGeneral'),usetex=False)
    return p, p.get_extents()

def mathblock(expr,y,g,draw):
    p,box=equation(expr)
    k=min(g,(B-22)/box.width)
    h=max(35*g,box.height*k+17*g)
    if draw:
        if k < .74:print('tiny formula',c.getPageNumber(),round(k,2))
        rect(L,y,B,h,lite)
        c.saveState()
        c.translate(W/2-k*(box.x0+box.x1)/2,H-y-h/2-k*(box.y0+box.y1)/2)
        c.scale(k,k)
        path=c.beginPath()
        x=z=0
        for a,cmd in p.iter_segments(curves=True,simplify=False):
            if cmd==1:path.moveTo(*a)
            if cmd==2:path.lineTo(*a)
            if cmd==3:
                m,n,r,t=a
                path.curveTo((x+2*m)/3,(z+2*n)/3,(r+2*m)/3,(t+2*n)/3,r,t)
            if cmd==4:path.curveTo(*a)
            if cmd==79:path.close()
            if len(a): x,z=a[-2:]
        c.setFillColor(HexColor(navy))
        c.drawPath(path,fill=1,stroke=0,fillMode=1)
        c.restoreState()
    return y+h+8*g

@lru_cache(None)
def results():
    import json
    return json.loads(Path(__file__).with_name('results.json').read_text(encoding='utf8'))

def charts(name,t,l,pt,u,v):
    if name=='schur':
        rows=[[1,0,0,1,0],[1,1,1,0,0],[0,1,0,1,1],[0,0,1,0,1]]
        # No point is shared by camera 1 and camera 4.
        for s in range(2):
            xx=40+265*s
            for j in range(5-s):
                t(xx+30*j+13,7,('相机' if s else '点')+str(j+1),gray,s=8)
                for i in range(4):
                    if j==0:t(xx-20,25+18*i,'相机'+str(i+1),gray,s=8.4)
                    hit=rows[i][j] if not s else sum(a*b for a,b in zip(rows[i],rows[j]))
                    rect(u+xx+30*j,v+12+18*i,27,16, (teal if i==j else blue) if s and hit else '#E0E9EF')
                    if hit and not s:pt(xx+13+30*j,20+18*i,3.7,teal)
            t(xx+63,103,['原始观测','约化后的相机块'][s],navy)
        t(235,48,'消去路标',teal);l(207,56,263,56,teal,1.4);l(257,52,263,56,teal);l(257,60,263,56,teal)
        return
    def panel(x,title,xs,ys,top,labels):
        t(x+102,7,title,navy,s=9)
        for j,m in enumerate([0,top/2,top]):
            yy=84-j*31.5
            t(x-5,yy+3,'%g'%m,gray,'r',8)
            l(x,yy,x+193,yy,'#C2D4DD',.65)
        for k,values in enumerate(ys):
            color=[teal,red,blue][k]
            pos=[(x+193*(s-xs[0])/(xs[-1]-xs[0]),84-63*a/top) for s,a in zip(xs,values)]
            for a,b in zip(pos,pos[1:]):l(*a,*b,color,1.6)
            if len(xs)<22:
                for a,b in pos:pt(a,b,1.5,color)
        for j,label in labels:t(x+193*j,98,label,gray,s=8.5)
    if name=='wallrun':
        r=results()
        for j in (0,1):
            panel(24+241*j,['点到面残差中位数 / mm','相对日志的平移差 / mm'][j],list(range(13)),
                  [[a[2+j] for a in r[k]] for k in ('robust','wall')],[14,32][j],[(0,'0'),(.5,'第 6 步'),(1,'12')])
    elif name=='texrun':
        r=results()['profile']['rows']
        for j in (0,1):
            panel(24+241*j,['训练区灰度 RMSE','拟合纹理后的灰度 RMSE'][j],[a[0] for a in r],
                  [[a[k] for a in r] for k in ([1,3] if j==0 else [1,2])],[5,4][j],[(0,'−4'),(.5,'偏移 0 px'),(1,'4')])
    elif name=='logit':
        xs=[(j-100)/100 for j in range(201)]
        for j in (0,1):
            ys=[]
            for a in (1,.25):
                F=[1/(1+exp(12*a*x)) for x in xs]
                ys.append(F if not j else [12*a*f*(1-f) for f in F])
            panel(24+241*j,['穿过表面时的 Φ','每米终止概率密度'][j],xs,ys,[1,3][j],[(0,'−1'),(.5,'零点'),(1,'+1 m')])
    elif name=='flip':
        xs=[.01*i-1 for i in range(201)]
        ys=[[.648 if x<0 else .168 for x in xs],[.168+.48/(1+exp(x/.13)) for x in xs]]
        panel(24,'像素红色分量',xs,ys,1,[(0,'−1'),(.5,'深度差 0'),(1,'1')])
        for j,(title,a,b) in enumerate([('红在前',red,blue),('蓝在前',blue,red)]):
            x=301+j*103
            t(x,10,title,navy)
            rect(u+x-32,v+24,64,13,a);rect(u+x-32,v+48,64,13,b)
            t(x,83,['红 0.648','红 0.168'][j],red)
            t(x,99,['蓝 0.168','蓝 0.648'][j],blue)
    else: raise KeyError(name)


@lru_cache(None)
def chair_panels():
    from contextlib import redirect_stdout
    from io import StringIO
    sys.path.insert(0,str(ROOT/'output'/'pdf'))
    import chair as a
    import numpy as np
    from PIL import Image
    from reportlab.lib.utils import ImageReader
    D,I,T=a.read(ROOT/'output'/'pdf'/'SampleRedwoodRGBDImages.zip')
    with redirect_stdout(StringIO()):
        model=a.make_model(D,I,T)
        pred,tr,b,base,gt,occ=a.inspect_model(model,D,I,T,.65)
    def panel(A):
        return ImageReader(Image.fromarray(np.rint(255*np.clip(A,0,1)).astype('uint8')))
    views=[]
    for i in (0,1,2,4):
        pt=a.move(a.q[197,520]*D[0,197,520],np.linalg.inv(T[i])@T[0])
        x,y=a.uv(pt)
        views.append((panel(I[i,177:217,490:550]),x-490+.5,y-177+.5))
    return panel(I[0,90:330,200:640]),views,[panel(x) for x in (gt,base,pred,tr)]

def chair_pic(name,t,l,pt,u,v):
    def show(im,x,y,w,h):
        c.drawImage(im,u+x,H-v-y-h,width=w,height=h)
    def cross(x,y):
        for col,sw in [(white,3),(teal,1.6)]:
            l(x-6,y,x+6,y,col,sw);l(x,y-6,x,y+6,col,sw)
    if name=='chairgap':
        for y,d in [(19,'1.98 m'),(88,'1.68 m')]:
            t(65,y+3,d,gray,'r');l(72,y,440,y,'#BED0D2',.5)
        for j,z in enumerate([1.682,1.682,1.979,1.979,1.965,1.965,1.965,1.965]):
            y=88-(z-1.68)*230;x=92+47*j
            if j:l(xx,yy,x,y,red if j==2 else teal,1.6)
            pt(x,y,2.9,teal);t(x,105,str(194+j),gray)
            xx,yy=x,y
        t(99,69,'扶手',navy);t(331,47,'背景墙',navy);t(199,66,'跨层误连',red)
        return
    full,views,comp=chair_panels()
    if name=='chairscene':
        show(full,26,0,198,108);cross(26+320.5*.45,107.5*.45)
        im,x,y=views[0]
        show(im,280,0,162,108);cross(280+2.7*x,2.7*y)
        return
    for j in range(4):
        x0=1+120*j
        if name=='chairviews':
            im,x,y=views[j];show(im,x0,4,114,76);cross(x0+x*1.9,4+y*1.9)
            label=['第 0 帧','第 1 帧','第 2 帧','第 4 帧'][j]
        else:
            show(comp[j],x0,1,114,84)
            label=['留出观测','颜色均值','分层合成','透射率'][j]
        t(x0+57,101,label,navy)

def chapter_lessons(pages):
    global main_number
    blocks=read_pages(ROOT/'src'/'lessons.txt')
    # New exercises belong to the unit they conclude. The key's source IDs
    # stay fixed when an earlier exercise is inserted or moved.
    extras=read_pages(ROOT/'src'/'problems.txt')
    extra_key=[]
    for part in extras:
        anchor=int(part[0])
        assert part[1].startswith('!手推 ') and part[2].startswith('#')
        assert part[1].split('　')[0][4:]==part[2].split('　')[0][1:]
        extra_key.extend(part[2:])
    pages.append(['参考答案 / 补充题|推导|']+extra_key)
    ordered=[];main_number={}
    for i,p in enumerate(pages,3):
        for part in blocks:
            if int(part[0])==i:ordered.append(part[1:])
        main_number[i]=len(ordered)+3
        ordered.append(p)
    assert len(ordered)==len(pages)+len(blocks)
    # Rebuild the answer key in question order, keeping each solution together.
    key={}
    for p in pages:
        if p[0].startswith('参考答案'):
            for t in p[1:]:
                if t.startswith('#'):
                    label=t[1:].split('　')[0];key[label]=[]
                key[label].append(t)
    chapters=['相机观测','稠密重建','体融合','局部平面','网格','可微纹理','神经场','三维高斯','二维高斯','共享几何','混合训练','融合建图','前馈几何']
    ordered=[q for q in ordered if not q[0].startswith('参考答案')]
    answers=[];ns=[0]*13
    for p in ordered:
        for part in extras:
            if p is ordered[int(part[0])-3]:p.append(part[1])
        for k,row in enumerate(p):
            if not row.startswith('!手推 '): continue
            head,question=row.split('|',1)
            for old in re.findall(r'\d+\.\d+',head):
                j=int(old.split('.')[0])-1;ns[j]+=1
                new=str(j+1)+'.'+str(ns[j])
                head=head.replace(old,new,1)
                answers.append((j,new,['#'+new+key[old][0][1+len(old):]]+key[old][1:]))
            p[k]=head+'|'+question
    assert len(answers)==len(key)==94+len(extras)
    i=0
    while i<len(answers):
        j,start,_=answers[i];rows=[]
        # Keep answer groups within one chapter.
        stop=i
        while stop<len(answers) and answers[stop][0]==j: stop+=1
        while i<stop:
            start=answers[i][1];rows=[]
            count=0
            size=math.ceil((stop-i)/math.ceil((stop-i)/5))
            while i<stop:
                trial=rows+answers[i][2]
                if rows and (body(trial,.965)>758 or count>=size):break
                rows=trial;count+=1;i+=1
            ordered.append([f'参考答案 / 第 {j+1} 章|{chapters[j]}　·　{start}–{answers[i-1][1]}|题号依正文出现顺序排列。点击小标题可以回到对应题目。']+rows)
    return ordered

def pic(name,y):
    rect(L,y,B,132,paper);u=L+12;v=y+12
    def t(x,h,z,col=ink,a='m',s=9):txt(u+x,v+h,z,s,'C',col,a)
    def l(x,h,z,k,col=gray,s=1):line(u+x,v+h,u+z,v+k,col,s)
    def pt(x,h,r=2.5,col=red):dot(u+x,v+h,r,col)
    def ar(x,h,z,k,col=teal):arrow(u+x,v+h,u+z,v+k,col)
    if name.startswith('lab_'):
        import figures
        return figures.panels(sys.modules[__name__],name,u,v)
    if name=='clonecurve':
        for idx in range(2):
            x0=15+idx*237
            base=[91,74][idx]
            unit=[77,199][idx]
            l(x0,8,x0,96);l(x0,base,x0+199,base)
            for j,(color,label) in enumerate([(navy,'原核'),(red,'原值复制'),(teal,'只保中心'),(blue,'峰值减半')]):
                def curve(x):
                    a=.8*x
                    b=(1-sqrt(.2))*x
                    return base-unit*([a,2*a-a*a,2*b-b*b,a-a*a/4][j]-idx*a)
                for k in range(100):
                    l(x0+1.98*k,curve(k/100),x0+1.98*(k+1),curve((k+1)/100),color,1.4)
                if idx==0:t(31+j*53,108,label,color)
            t(x0+212,base+4,'G')
            t(x0+125,8,['有效不透明度','与原核之差'][idx],navy)
        return
    def e(x,h,a,b,q=0,col=teal,op=.44):ell(u+x,v+h,a,b,q,col,op)
    if name.startswith('chair'):return chair_pic(name,t,l,pt,u,v)
    if name in {'schur','logit','wallrun','texrun','flip'}:
        return charts(name,t,l,pt,u,v)
    if name=='flow':
        for x,labels in [(6,['双目 / 多视图','RGB-D / 激光']),(167,['相机与深度','体融合与网格']),(329,['NeRF / GS','几何约束与混合'])]:
            for i,label in enumerate(labels):
                yy=10+60*i
                rect(u+x,v+yy,136,31,[navy,teal][i])
                t(x+68,yy+20,label,white,'m',10)
        for x in [145,306]:
            for h in [25,85]:ar(x,h,x+19,h,navy)
        ar(146,85,164,29,red);ar(235,44,235,67,teal);ar(397,44,397,67,teal)
    if name=='stereo':
        for j in range(2):
            x=112+j*245
            for o in [-55,55]:
                l(x+o-25,70,x+o+25,70,gray,.8);pt(x+o,90,3,navy)
                l(x+o,90,x,12+40*(1-j),[navy,red][j],1.3)
                pt(x+o*(1-20/(78-40*(1-j))),70,2,teal)
            l(x-55,90,x+55,90,gray,.6);pt(x,12+40*(1-j),3,[navy,red][j]);t(x,104,['近点 · 大视差','远点 · 小视差'][j])
    if name=='tile':
        for i in range(8):l(15+27*i,9,15+27*i,90,muted,.6)
        for j in range(4):l(15,9+27*j,204,9+27*j,muted,.6)
        e(110,45,69,20,15,teal,.55);e(93,57,40,19,-32,red,.64)
        for x1,y1,x2,y2 in [(96,36,123,36),(96,63,123,63),(96,36,96,63),(123,36,123,63)]:l(x1,y1,x2,y2,navy,1.7)
        ar(214,50,254,50,navy);t(110,105,'一个椭圆可跨越多个图块')
        l(278,50,457,50,navy);pt(280,50,3,navy);e(332,50,15,27,-20,red,.8);e(410,50,16,32,15,teal,.8)
        t(333,95,'z = 3 m');t(410,95,'z = 6 m');t(278,71,'相机')
    if name=='profile':
        from zipfile import ZipFile
        from PIL import Image
        from io import BytesIO
        with ZipFile(ROOT / 'output' / 'pdf' / 'SampleRedwoodRGBDImages.zip') as fp:
            im=Image.open(BytesIO(fp.read('depth/00000.png')))
            sample=[im.getpixel((j,240)) for j in range(640)]
        for k in [1,1.5,2,2.5,3]:
            yy=90-(k-1)*40
            t(26,yy+3,str(k)+' m',gray,'r',8);l(33,yy,464,yy,'#BCCED3',.5)
        for k in [0,160,320,480,639]:
            t(33+k*.67,105,str(k),gray,'m',8)
        for j,d in enumerate(sample):
            if d:
                if j>0 and sample[j-1]:l(33+(j-1)*.67,130-.040*sample[j-1],33+j*.67,130-.040*d,teal,1.2)
                else:pt(33+j*.67,130-.040*d,1.1,teal)
    if name=='ray':
        l(32,88,443,88,navy);l(386,3,386,96,teal,2)
        l(32,88,386,9,red,1.7);l(143,26,143,97,blue,1.7)
        l(377,88,377,79,navy);l(377,79,386,79,navy)
        for x,y in [(32,88),(143,63.23),(386,9)]:pt(x,y,2.4,red)
        t(32,104,'光心 O');t(143,17,'成像平面',blue);t(242,28,'沿射线量程 ρ = 10 m',red)
        t(220,104,'光轴深度 z = 8 m');t(400,12,'P');t(428,50,'偏移 6 m',teal)
        t(121,58,'p');t(421,103,'墙面',teal);t(304,65,'示意图，未按比例',gray,'m',8)
    if name=='splat':
        e(105,52,78,25,23);e(105,52,48,15,23,teal,.65);ar(105,52,183,19);ar(105,52,89,16,red);pt(105,52);t(105,104,'三维椭球的主轴截面');ar(204,52,259,52);t(231,38,'J R',teal)
        for i in range(10):l(297+14*i,6,297+14*i,90,'#B8CED2',.45)
        for i in range(7):l(297,6+i*14,423,6+i*14,'#B8CED2',.45)
        for i in range(10,0,-1):e(361,49,5.8*i,2.1*i,-25,blue,.13)
        pt(361,49);t(361,104,'像面上的椭圆足迹')
    if name=='depth':
        for k in range(2):
            x=15+238*k;l(x,85,x+195,85);l(x,12,x,85)
            for j in range(3):
                a=x+45+50*j;t(a,100,str(9+j)+' m')
                h=[(0,64,0),(32,0,32)][k][j]
                if h:rect(u+a-9,v+85-h,18,h,teal if k==0 else red);t(a,79-h,'1' if h==64 else '0.5')
            t(x+100,11,['单个表面','双层伪影'][k])
    if name=='disc':
        for k in range(2):
            x=10+240*k;pt(x,53)
            for a in (-1,0,1):l(x,53,x+190,53+35*a,'#9DB1BD')
            l(x+99,8,x+159,98,navy,1.5)
            if k==0:
                e(x+129,53,55,14,-56);l(x+129,20,x+129,86,red,1.6)
                for j in (-1,0,1):pt(x+129,53+j*129*35/190)
            else:
                for j in (-1,0,1):
                    d=129/(1-j*35/190/1.5);pt(x+d,53+j*d*35/190)
            t(x+60,105,['中心深度近似','射线逐像素求交'][k])
    if name=='pca':
        rng=random.Random(52)
        for j in range(3):
            x=j*157+79
            for _ in range(95):
                a=rng.uniform(-53,53);b=rng.uniform(-1,1)*[2.8,19,35][j];pt(x+a,47-.22*a+b,1.25,teal)
            ar(x,47,x+60,34,navy);ar(x,47,x-7,13,red)
            t(x,105,['线状邻域','平面邻域','体状邻域'][j])
    if name=='mesh':
        rng=random.Random(7)
        for k in range(3):
            pts=[(12+k*160+j*37+rng.random()*9,7+i*32+rng.random()*11) for i in range(3) for j in range(4)]
            if k:
                for i in [0,1,2,4,5,6]:
                    if k==2 and i in [1,5]:continue
                    for a,b in [(0,1),(1,4),(4,0),(4,5),(5,1)]:l(*pts[i+a],*pts[i+b],teal,.95)
            for a,b in pts:pt(a,b,2,navy)
            t(72+160*k,105,['投影点','候选三角面','剔除跨缝连接'][k])
    if name=='uv':
        for dx,vs in [(0,[(20,78),(100,5),(186,65)]),(253,[(15,78),(43,10),(180,78)])]:
            ps=[(u+dx+a,v+b) for a,b in vs];poly(ps,'#C6E6E2',teal,1)
            for i,(a,b) in enumerate(vs):pt(dx+a,b,2.8,navy);t(dx+a+11,b+2,('U' if dx else 'V')+str(i))
            for i in range(1,5):
                s=i/5;l(dx+vs[0][0]*(1-s)+vs[1][0]*s,vs[0][1]*(1-s)+vs[1][1]*s,dx+vs[2][0]*(1-s)+vs[1][0]*s,vs[2][1]*(1-s)+vs[1][1]*s,teal,.5)
            pt(dx+sum(a*k for (a,b),k in zip(vs,[.2,.3,.5])),sum(b*k for (a,b),k in zip(vs,[.2,.3,.5])),4)
        ar(201,49,247,49);t(99,103,'三角面上的点');t(354,103,'图集内的采样点')
    if name=='sdf':
        l(15,51,458,51);l(235,0,235,95,navy,.7)
        for x in range(115,356,4):l(x,51+(x-235)*.375,x+2,51+(x-233)*.375,blue,1.2)
        l(20,21,155,21,teal,2);l(155,21,315,81,teal,2);l(315,81,450,81,teal,2)
        t(68,13,'+1  自由侧',teal);t(406,98,'−1  背侧',teal);t(245,13,'零交叉',navy,'l');t(155,102,'D − τ');t(315,102,'D + τ');pt(235,51);t(412,41,'深度 z')
    if name=='shape':
        for k in range(2):
            x=13+238*k;l(x,60,x+193,60,teal,2)
            a=26 if not k else 0;e(x+96,60,77,5,a,red,.55);pt(x+96,60)
            for i in [-60,-40,40,60]:
                q=60-i*math.tan(math.radians(a));l(x+96+i,q,x+96+i,60,red,.8);pt(x+96+i,q,2,red)
            t(x+96,10,['中心在零集上','盘面采样也在零集上'][k]);t(x+95,105,['倾角仍有误差','切向尺度受曲率限制'][k],gray)
    if name=='hybrid':
        l(20,63,456,63);l(328,3,328,91,teal,4);pt(20,63,4,navy);t(22,83,'相机');t(327,104,'纹理墙面');t(210,13,'前景高斯');t(401,17,'遮挡区域',gray)
        for i,x in enumerate([120,170,230,405]):
            e(x,63,14,30,[15,-38,33,-10][i],red if i<3 else gray);t(x,98,['0.3','0.5','0.2','跳过'][i])
        t(292,42,'T = 0.28',teal)
    if name=='grad':
        for k in range(2):
            x=9+245*k;l(x,87,x+193,87);l(x,12,x,87)
            for j in range(100):
                def fun(b):return 87-72*(b if not k else 1/(1+exp(-10*(b-.5))))
                l(x+j*1.9,fun(j/100),x+(j+1)*1.9,fun((j+1)/100),[teal,red][k],1.8)
            t(x+101,11,['纹理梯度倍率 T','辅助掩码 M(T)'][k]);t(x,103,'0');t(x+95,103,'0.5');t(x+190,103,'1')
    if name=='delta':
        for i,(z,a) in enumerate(zip(['Campus','Sculpture','Culture','Drive','Station','SYSU','CBD'],[.387,.068,3.310,-.180,.206,-.266,4.618])):
            x=20+i*68;h=a*14;rect(u+x,v+73-max(h,0),23,abs(h),teal if a>0 else red);t(x+11,67-h if a>0 else 88,f'{a:+.2f}',ink,'m',8);t(x+11,105,z,gray,'m',8)
        l(0,73,475,73,navy,.6)
    if name=='loop':
        for k in range(2):
            x=117+241*k
            for j in range(64):
                a=2*pi*j/64;b=a+2*pi/64;dr=0 if k else .42
                l(x+87*cos(a),54+32*sin(a)+dr*(j-32),x+87*cos(b),54+32*sin(b)+dr*(j-31),teal,1.8)
                if j%6==0:pt(x+87*cos(a),54+32*sin(a)+dr*(j-32),2.6,navy)
            t(x,56,['轨迹首尾错开','子图随锚点校正'][k]);pt(x+87,54-32*dr,3);pt(x+87,54+32*dr,3)

    if name=='feed':
        for j,row in enumerate([('已知相机','平面假设与匹配','融合多视图深度'),('图像对','局部点图与描述子','对齐到全局'),('整组图像','交替注意力','深度与位姿')]):
            yy=3+38*j
            for x,word in zip([0,163,333],row):
                rect(u+x,v+yy,138,27,[navy,teal,blue][j])
                t(x+69,yy+17,word,white,'m',9.7)
            for x in (141,304): ar(x,yy+13,x+17,yy+13,gray)
    if name=='permutation':
        for i,label in enumerate(['图像 A','图像 B','图像 C']):
            col=[teal,blue,red][i]
            a=18+34*i
            b=18+34*((i+1)%3)
            for x,h in [(0,a),(164,b),(325,a)]:
                rect(u+x,v+h-12,144,25,col)
                t(x+72,h+4,[label,'推理  ·  '+label,'恢复 ID  ·  '+label][[0,164,325].index(x)],white)
            ar(145,a,163,b,col)
            ar(309,b,324,a,col)
    if name=='registers':
        for idx,label in enumerate(['完整的跨帧交互','仅寄存器跨帧交互']):
            base=34+idx*247
            for i in range(2):
                for a in range(4):
                    for b in range(4):
                        if not idx or (a==0 and b==0):
                            l(base+80*i,10+a*20,base+80*(i+1),10+b*20,red if a==b==0 else '#B2C7D4',1.6 if a==b==0 else .65)
            for i in range(3):
                for q in range(4):pt(base+i*80,10+20*q,5.1,red if q==0 else blue)
            t(base+80,99,label,navy,'m',10)
    if name=='field':
        def fn(k,x):
            a=.92/(1+exp(-(x-76)/17))
            b=.83/(1+exp(-(x-154)/20))
            return [a,b,min(a,b)][k]
        for i in range(2):
            o=14+i*242
            l(o,84,o+211,84);l(o,84,o,4)
            l(o,46,o+211,46,'#A0B5C1',.6)
            for k in ([0,1] if i==0 else [2]):
                for x in range(210):l(o+x,84-76*fn(k,x),o+x+1,84-76*fn(k,x+1),[blue,red,teal][k],1.55)
            t(o+105,103,['两视角分别查询','取最小值，阈值 0.5'][i],navy)
def cover():
    rect(0,0,W,H,navy)
    txt(L,62,'3D RECONSTRUCTION    /    13 CHAPTERS',11,'D',mint);txt(R,62,'激光 · 视觉 · 惯性融合',11,'C',white,'r');line(L,80,R,80,'#496070',.6)
    txt(L-3,176,'三维重建',57,'B',white)
    txt(L,231,'从激光几何到混合训练',27,'C',white)
    txt(L,272,'MVS    /    Mesh    /    SDF    /    3DGS    /    2DGS    /    Hybrid    /    Feed-forward',13,'A',mint)
    rng=random.Random(7)
    def pt(i,j):
        x=26+12.3*i+5*j
        y=568-3.5*i+8*j-76*exp(-((i-13)**2+(j-6)**2)/54)+36*sin((i+1)/5+j/6)
        return x,y
    for j in range(24):
        for i in range(36):
            x,y=pt(i,j)
            if i<8:
                dot(x,y,1.7,mint)
            elif i<23:
                for a,b in [(1,0),(0,1),(1,1)]:
                    line(x,y,*pt(i+a,j+b),'#53CDBE' if a*b==0 else '#367577',.62)
            else:
                ell(x,y,10+rng.random()*4,4+rng.random()*2,12+13*cos(j/5),gold if i>28 else '#88DCD0',.23+rng.random()*.58)
    line(L,737,R,737,'#496070',.6)
    txt(L,771,'SLAM 与三维视觉',15,'B',white);txt(L,799,'几何推导    /    论文读表    /    工程实验    /    习题与解答',10,'C',mint)
    c.bookmarkPage('p1');c.addOutlineEntry('三维重建','p1');c.showPage()
def frame(n,section):
    txt(L,35,'三维重建',10,'B',navy);txt(L+60,35,running_title,9,'C',gray);txt(R,35,section,9,'B',teal,'r')
    line(L,47,R,47,'#C5D6DA',.7);line(L,792,R,792,'#C5D6DA',.7)
    txt(L,812,'3D RECONSTRUCTION     /     SPRING STUDY',8,'D',gray);txt(R,814,'%02d'%n,11,'D',teal,'r')
def table(rows,y,draw):
    d=[z.split('|') for z in rows];m=len(d[0]);assert all(len(z)==m for z in d),rows
    ws=[max(width(a[i],'B',9.4) for a in d)+20 for i in range(m)]
    total=sum(ws);ws=[z+(B-total)/m if total<B else z*B/total for z in ws]
    for i,row in enumerate(d):
        h=23 if i else 25
        if draw:
            rect(L,y,B,h,navy if not i else lite if i%2 else paper);x=L
            for j,(a,w) in enumerate(zip(row,ws)):
                txt(x+9,y+h/2+3.5,a,9.5,'B' if not i else 'C',white if not i else ink,maxw=w-15);x+=w
        y+=h
    return y
def body(lines,factor,draw=False,start=126,*,answers=False,paper=None):
    y=start;g=factor;s=11.4*g;lead=19.7*g
    for raw in lines:
        z=raw[1:];a=raw[0]
        if a==':':
            if draw:
                key='s'+z.split('　')[0]
                c.bookmarkHorizontalAbsolute(key,H-y+4)
                c.addOutlineEntry(z,key,level=1)
                txt(L,y+19,z,16.5,'B',teal,maxw=B)
                line(L,y+28,R,y+28,'#B7D5D3',.75)
            y+=35
        elif a=='>':
            if draw:txt(L,y+17,z,14.3,'B',navy,maxw=B)
            y+=25
        elif a=='#':
            y+=5*g
            if draw:rect(L,y+3,3,13,teal);txt(L+10,y+14*g,z,13.4*g,'B',navy)
            if draw and paper and (paper,z.split('　')[0]) in paper_units:
                unit=paper_units[paper,z.split('　')[0]]
                target=next(page for page,meta in flow_meta.items() if meta[0]==unit) if isinstance(unit,int) else next(page for page,meta in flow_meta.items() if meta[2].split('　')[0]==unit)
                txt(R-4,y+14*g,'正文  /  '+str(target),8.8,'C',teal,'r')
                c.linkRect('',f'p{target}',(L,H-y-21,R,H-y+2),relative=0,thickness=0)
            if draw and answers and z.split('　')[0] in questions:
                tag=z.split('　')[0]
                c.linkRect('','p'+str(questions[tag]),(L,H-y-21,R,H-y+2),relative=0,thickness=0)
                txt(R-4,y+14*g,'回到第 '+str(questions[tag])+' 页',8.8,'C',teal,'r')
            y+=24*g
        elif a=='$':
            y=mathblock(z,y,g,draw)
        elif a=='=':
            if draw:
                rect(L,y,B,34*g,lite);txt(W/2,y+22*g,z,14.6*g,'M',navy,'m',B-16)
            y+=42*g
        elif a=='^':
            key,sw,desc=z.split('|')
            from PIL import Image
            im=book.source/'assets'/('ijcai-fig'+key+'.png')
            with Image.open(im) as fig:ratio=fig.height/fig.width
            w=min(B,float(sw)*g);h=w*ratio
            if draw:c.drawImage(str(im),(W-w)/2,H-y-h,w,h)
            y=para(desc,y+h+6,9.4,'C',gray,15.0,draw=draw)+8
        elif a=='@':
            name,desc=z.split('|')
            if draw:pic(name,y)
            y+=139
            y=para(desc,y,9.2,'C',gray,14.5,draw=draw)+7*g
        elif a=='!':
            tag,st=z.split('|');h=para(st,0,s*.93,'C',ink,lead*.92,L+14,B-28,False)+37*g
            if draw:
                rect(L,y,B,h,'#FCF2E9');rect(L,y,2.5,h,red);txt(L+14,y+17*g,tag,10*g,'B',red)
                if tag.startswith('手推 '):
                    num=tag[3:].split('　')[0].split('–')[0]
                    dest=solutions[num]
                    txt(R-12,y+17*g,'解答  /  '+str(dest),9*g,'B',red,'r')
                    c.linkRect('','p'+str(dest),(L,H-y-h,R,H-y),relative=0,thickness=0)
                para(st,y+24*g,s*.93,'C',ink,lead*.92,L+14,B-28)
            y+=h+8*g
        elif a=='~':
            y=para(z,y,9.3*g,'C',gray,15.1*g,draw=draw)+6*g
        elif a=='|':
            y=table(z.split(';'),y,draw)+9*g
        elif a=='%':
            ls=z.split('|');h=(16*len(ls)+16)*g
            if draw:
                rect(L,y,B,h,navy)
                for i,st in enumerate(ls):txt(L+12,y+(19+i*16)*g,st,10.2*g,'K',mint if st.lstrip().startswith('#') else white,maxw=B-22)
            y+=h+10*g
        elif a=='&':
            title,url=z.split('|')
            if url[0].isdigit():url='https://arxiv.org/abs/'+url
            if draw:
                txt(L,y+13,title,11.2,'B',navy,maxw=B);txt(L,y+30,url,9,'A',teal,maxw=B)
                c.linkURL(url,(L,H-y-35,R,H-y+1),relative=0,thickness=0)
            y+=43*g
        else:y=para(raw,y,s,'C',ink,lead,draw=draw)+8*g
    return y-8*g
def read_pages(path):
    return [[l.strip() for l in part.splitlines() if l.strip()]
            for part in path.read_text(encoding='utf8').split('%%') if part.strip()]


def add_reader(pages):
    global reading_start, reading_end, reading_index, reading_links
    first_answer = next(i for i,a in enumerate(pages) if a[0].startswith('参考答案 /'))
    reading_start=first_answer+3
    thematic=read_pages(Path(__file__).with_name('readings.txt'))
    companion=read_pages(Path(__file__).with_name('reader.txt'))
    assert len(thematic)==14 and len(companion)==16
    def fix_page(m):
        return re.sub(r'\d+',lambda t:str(main_number[int(t[0])]),m[0])
    for a in thematic:
        for j,row in enumerate(a):
            a[j]=re.sub(r'(?<![\d–、])\d+(?:[–、]\d+)* *页',fix_page,row)
    methods=read_pages(ROOT/'src'/'methods_zh.txt')
    selected=read_pages(folder/'selected.txt')[:11]+read_pages(folder/'mesh_zh.txt') if local_reader else []
    if local_reader:assert len(selected)==24
    for block in companion+methods+selected:
        ident,header=block[0].split(' / ',1)
        group='论文对读' if ident.isdigit() else '中文节译'
        if ident.startswith('E'):header='会议正文中译　'+header
        block[0]=group+' / '+ident+'　'+header
    book=[['阅读索引 / 论文附录|专题阅读与中文节译|']]+thematic+companion+methods+selected
    reading_end=reading_start+len(book)-1
    # Offsets from the appendix cover, relative to the reading index.
    reading_index=[
        (1,3,'稠密重建与网格','COLMAP · MVSNet · KinectFusion · Poisson'),
        (4,7,'辐射场、曲面与贴图','NeRF · NeuS · 3DGS · 2DGS · PGSR · GStex'),
        (8,9,'Mesh + GS 专题','SuGaR · OMeGa · Hybrid Mesh-Gaussian'),
        (10,11,'激光与视觉融合','GS-SDF · R3LIVE · FAST-LIVO2'),
        (12,14,'前馈几何','DUSt3R · MASt3R-SLAM · π³ · VGGT-Ω'),
        (15,19,'五篇对读　跟踪与建图','Gaussian-SLAM · MonoGS · Gaussian-LIC / LIC2'),
        (20,21,'五篇对读　混合渲染','联合优化、透射率掩码与消融'),
        (22,30,'A　Gaussian-SLAM','子图、跟踪、建图和实验　·　正文与附录节译')]
    reading_index.extend([(31,33,'方法中译　几何与高斯','NeuS §3.2、3DGS §5.2、2DGS §4.1–4.2 节选'),(34,35,'方法中译　纹理与点图','GStex §3.2、π³ §3.1–3.2 节选')])
    if local_reader:
        reading_index.extend([
            (36,38,'B　MonoGS','位姿雅可比、共视窗口与地图优化'),
            (39,41,'C　Gaussian-LIC','连续时间里程计与在线高斯地图'),
            (42,46,'D　Gaussian-LIC2','相机因子、深度补全与几何监督'),
            (47,59,'E　Hybrid Mesh-Gaussian','会议正文中译　·　图 1–5 与表 1–5')])
    assert reading_start+reading_index[-1][1]==reading_end
    reading_links={11:1,21:2,36:3,49:4,57:5,70:6,79:7,81:8,83:10,89:9,90:9,100:20,
                   103:11,104:22,105:16,109:17,119:12,123:13,128:14}
    if local_reader:
        reading_links.update({90:53,91:54,96:54,97:55,98:58,100:58,104:36,105:39,109:42})
    reading_links.update({51:31,64:32,71:33,89:34,123:35})
    reading_links={main_number[k]:v for k,v in reading_links.items()}
    return pages[:first_answer]+book+pages[first_answer:]


def reading_cover(n):
    c.bookmarkPage('p'+str(n))
    c.addOutlineEntry('论文附录　阅读索引','p'+str(n),level=0)
    frame(n,'论文附录  /  阅读索引')
    c.linkRect('',home_page,(L,H-43,L+185,H-19),relative=0,thickness=0)
    study.button(sys.modules[__name__],R-139,812,105,'精讲索引  /  '+str(study.start),study.start)
    txt(L,84,'论文阅读与中文译文',24,'B',navy)
    txt(L,109,'点击下方各行进入专题。页脚可返回本索引，正文中的对应章节也有直达入口。',10.6,'C',teal)
    y=130
    step=31 if local_reader else 40
    for j,(a,b,topic,detail) in enumerate(reading_index):
        start=reading_start+a
        accent=a in (8,47)
        rect(L,y,B,step-1,('#FAEEE2' if accent else paper if not j%2 else lite))
        txt(L+9,y+step*.61,topic,10.3,'B',red if accent else navy,maxw=146)
        txt(L+164,y+step*.61,detail,9.3,'C',ink,maxw=B-230)
        txt(R-9,y+step*.61,f'{start}–{reading_start+b}',10,'D',teal,'r')
        c.linkRect('',f'p{start}',(L,H-y-step,R,H-y),relative=0,thickness=0)
        y+=step
    y+=20
    txt(L,y,'译文范围与出处',12.4,'B',navy)
    y=para('专题中的 NeuS、3DGS、2DGS、GStex 和 π³ 除摘要节译外，另收入这五篇的方法段中译。A 组为 Gaussian-SLAM 正文和附录节译。以上六篇依原文 CC BY 4.0 许可翻译和节选，署名、版本和原文链接列在对应页。',y+10,10.4,'C',ink,16.8)
    y+=7
    label='CC BY 4.0　许可与署名说明'
    txt(L,y+12,label,10,'B',teal)
    c.linkURL('https://creativecommons.org/licenses/by/4.0/',(L,H-y-16,L+220,H-y+1),relative=0,thickness=0)
    y+=25
    if local_reader:
        y=para('B 至 D 组为方法和实验节译。E 组译自本地 IJCAI 会议版，含摘要、正文、图表和致谢，书目从略。B 至 E 仅用于个人研习。',y,10.4,'C',ink,16.8)+5
    y=para('“中文导读”“译注”和阅读练习为教材编写内容。译文中的“我们”指原论文作者。论文的式号、图号和实验数值按各篇原文理解。各篇中文版本均为非官方译文。',y,10.4,'C',gray,16.8)
    assert y<780,y


# A paper section number is scoped to its article, never to the exercise key.
paper_units={
    ('A4','3.2'):8, ('A5','3.3'):'8.2', ('A6','3.4'):'12.3',
    ('H1','4.1'):9, ('H1','4.2'):9, ('J1','3.2'):'13.2',
    ('D3','6.1'):12, ('D3','6.2'):'12.3', ('D4','7.2'):'12.4',
    ('E3','2.1'):8, ('E5','3.1'):8, ('E6','3.3'):'11.5',
    ('E7','3.4'):'11.2', ('E9','4.1'):'11.5', ('E9','4.2'):'11.5',
    ('E10','4.3'):'11.5', ('E11','4.4'):'11.5', ('E11','4.5'):'11.5',
    ('E8','3.4'):'11.2', ('J1','3.1'):'13.2',
}
def makepage(n,a):
    header,*lines=a;sec,title,sub=header.split('|')
    if home_page=='p2' and (n==study.start or n in study.meta):return study.draw(sys.modules[__name__],n,lines)
    if n in globals().get('flow_meta',{}):
        import flow
        return flow.draw(sys.modules[__name__],n,lines)
    if home_page=='p2' and n==reading_start:
        reading_cover(n)
        return
    frame(n,sec.replace('中文节译 / E','中文译文 / E'))
    if home_page=='p2':
        def reading_button(text,number):
            txt(R-43,813,text,9,'B',teal,'r')
            c.linkRect('',f'p{number}',(R-186,H-824,R-36,H-796),relative=0,thickness=0)
        if reading_start<n<=reading_end:
            reading_button('返回论文索引  /  '+str(reading_start),reading_start)
            offset=n-reading_start
            lectures={1:1,2:2,3:3,4:4,5:5,6:6,7:7,8:8,9:9,10:8,11:13,12:14,13:16,14:17,15:11,16:12,17:12,18:12,19:12,20:9,21:9,31:4,32:5,33:6,34:10,35:16}
            lecture=lectures.get(offset,11 if offset<=38 else 12 if offset<=46 else 9)
            if local_reader and n in (reading_start+8,reading_start+9,reading_start+20,reading_start+21):
                txt(L+204,813,'混合论文中译',9,'B',red)
                c.linkRect('',f'p{reading_start+47}',(L+198,H-824,L+278,H-796),relative=0,thickness=0)
            else:
                paper_start=study.units[lecture][0]
                study.button(sys.modules[__name__],L+204,813,108,'配套精讲  /  '+str(paper_start),paper_start)
        elif n in reading_links:
            ix=reading_start+reading_links[n]
            reading_button(('Mesh + GS 译文' if reading_links[n]>=47 else '方法中译' if 31<=reading_links[n]<=35 else '论文附录')+'  /  '+str(ix),ix)
    c.linkRect('',home_page,(L,H-43,L+185,H-19),relative=0,thickness=0)
    c.bookmarkPage('p'+str(n))
    group=sec.split(' / ')[0]
    if home_page=='p2' and group!=getattr(makepage,'last',None):
        makepage.last=group
        titles=['观测与不确定性','稠密重建与束调整','体融合','平面配准','网格与拓扑','可微纹理','辐射场与 SDF','三维高斯','表面高斯','混合几何','联合训练','融合 SLAM','前馈重建']
        c.addOutlineEntry(group+('  '+titles[int(group)-1] if group.isdigit() else ''),'p'+str(n),level=0)
    if group=='中文节译':
        tag=sec.split(' / ')[1].split('　')[0]
        name=dict(A='Gaussian-SLAM',B='MonoGS',C='Gaussian-LIC',D='Gaussian-LIC2',E='Hybrid Mesh-Gaussian',F='NeuS',G='3DGS',H='2DGS',I='GStex',J='π³')[tag[0]]
        if tag[1:]=='1':c.addOutlineEntry(name,'p'+str(n),level=1)
        c.addOutlineEntry(tag+'  '+title,'p'+str(n),level=2)
    else:c.addOutlineEntry(title,'p'+str(n),level=int(home_page=='p2'))
    txt(L,83,title,23,'B',navy,maxw=B);txt(L,108,sub,10.5,'C',teal,maxw=B)
    scale=1.09
    while body(lines,scale)>769 and scale>.805:scale-=.005
    paper=sec.split(' / ')[1].split('　')[0] if home_page=='p2' and sec.startswith('中文节译 / ') else None
    y=body(lines,scale,True,answers=sec.startswith('参考答案 /'),paper=paper)
    print(n,round(scale,3),round(y))
    if scale<.89 or y<460: print('density',n,round(scale,3),round(y),title)
    if y>775:raise ValueError(('OVER',n,y,title))

def expanded(pages):
    supplemental=Path(__file__).with_name('seminar.txt').read_text(encoding='utf8')
    after={}
    for s in supplemental.split('%%'):
        a=[l.strip() for l in s.splitlines() if l.strip()]
        if not a:continue
        anchor=int(a.pop(0))
        assert 3<=anchor<=len(pages)+2
        after.setdefault(anchor,[]).append(a)
    return [q for n,p in enumerate(pages,3) for q in [p]+after.get(n,[])]


def toc(pages):
    frame(2,'目录  /  春季研习')
    txt(L,88,'从一条射线到一张有尺度的地图',22,'B',navy)
    txt(L,113,'第 3–4 页介绍发展脉络与实验。每章从一个具体问题开始，末尾用公开数据检验。',10.3,'C',gray)
    items=[('相机观测', '一个点如何投到下一帧', 'Redwood  ·  重投影'), ('稠密重建', '从多张照片找出可信深度', 'Middlebury 与 COLMAP'), ('体融合', '把重复测距融合成同一表面', 'Redwood  ·  四帧融合'), ('局部平面', '一面墙能约束哪些运动', 'Redwood  ·  平面拟合'), ('网格', '哪些点之间应该连成面', 'Redwood  ·  网格断边'), ('可微纹理', '怎样把多幅照片写回同一张贴图', 'Redwood  ·  梯度核对'), ('神经场', '用颜色找出表面需要什么条件', 'LLFF Fern  ·  辐射场'), ('3DGS', '怎样用椭球预测新视角', 'DTU  ·  留出视角'), ('2DGS', '怎样从局部盘恢复可测量的表面', 'DTU  ·  提面与测距'), ('共享几何', '多个高斯怎样服从同一曲面', 'Replica  ·  插值与外推'), ('混合训练', '如何分开前景与网格纹理', 'Redwood  ·  CPU 与 CUDA'), ('融合建图', '地图何时能帮助定位', 'Retail_Street  ·  图集对照'), ('前馈几何','怎样验证网络给出的几何初值','DTU  ·  换序与初值')]
    key=min(solutions.values())
    for j,(a,b,d) in enumerate(items+[('附录','符号、文献与公开数据入口',f'手推题答案见第 {key}–{len(pages)+2} 页')]):
        ix=next(i+3 for i,p in enumerate(pages) if p[0].startswith('%02d '%(j+1) if j<13 else '附录'))
        y=135+j*40
        if j%2==0:rect(L,y,B,39,paper)
        txt(L+9,y+26,'%02d'%(j+1) if j<13 else '+',11,'D',teal);txt(L+38,y+26,a,11,'B',navy)
        txt(L+119,y+26,b,10.1,'C',ink);txt(L+317,y+26,d,9.5,'C',gray);txt(R-12,y+26,'%02d'%ix,10,'D',teal,'r')
        c.linkRect('',f'p{ix}',(L,H-y-40,(L+304 if j==13 else R),H-y),relative=0,thickness=0)
    rect(L,700,B,33,lite)
    study.button(sys.modules[__name__],L+10,721,232,f'论文精讲与实训　{study.start}–{study.finish}',study.start)
    txt(L+267,721,'专题阅读与中文译文',10.6,'B',teal)
    txt(R-12,721,f'{reading_start}–{reading_end}',10.8,'D',teal,'r')
    c.linkRect('',f'p{reading_start}',(L+250,H-733,R,H-700),relative=0,thickness=0)
    para('文献编号对应书末来源。论文原表、本书实测和课程目标分别标注。手推题与答案可以双向跳转。点击左上角书名返回目录。',742,9.8,'C',gray,15)
    c.linkRect('',f'p{key}',(L+306,H-695,R-40,H-655),relative=0,thickness=0)
    c.linkRect('','p3',(L,H-120,R,H-96),relative=0,thickness=0)
    c.bookmarkPage('p2');c.addOutlineEntry('目录与实训','p2');c.showPage()
if __name__ == '__main__':
    pages=[[l.strip() for l in p.splitlines() if l.strip()] for p in Path(__file__).with_name('course.txt').read_text(encoding='utf8').strip().split('%%') if p.strip()]
    import flow,study
    pages=add_reader(flow.layout(sys.modules[__name__],chapter_lessons(expanded(pages))))
    pages=study.layout(sys.modules[__name__],pages)
    import markdown_print
    markdown_print.apply(sys.modules[__name__],pages)
    for i,p in enumerate(pages,3):
        if i in study.meta:continue
        for row in p[1:]:
            if row.startswith('!手推 '):
                for num in re.findall(r'[0-9]+[.][0-9]+',row.split('|')[0]):questions[num]=i
            if row.startswith('#') and p[0].startswith('参考答案'):solutions[row[1:].split('　')[0]]=i
    assert set(questions)==set(solutions) and len(questions)==94+len(read_pages(ROOT/'src'/'problems.txt')),(questions.keys() ^ solutions.keys(),len(questions))
    cover();toc(pages)
    for j,a in enumerate(pages):makepage(j+3,a);c.showPage()
    assert not missing,missing
    c.save()
    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(dir=out.parent, suffix='.part', delete=False) as stream:
        stage = Path(stream.name)
        stream.write(buffer.getbuffer())
    try:
        stage.replace(out)
    finally:
        stage.unlink(missing_ok=True)
    print(out, 'pages', len(pages)+2)
