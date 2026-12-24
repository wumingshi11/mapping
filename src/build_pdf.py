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
local_reader = __name__ == '__main__' and '--local' in sys.argv
folder = ROOT / 'output' / ('local' if local_reader else 'pdf')
folder.mkdir(exist_ok=True,parents=True)
out=folder/'三维重建.pdf'
for name,file,num in [('C','msyh.ttc',0),('B','msyhbd.ttc',0),('M','cambria.ttc',1),('A','arial.ttf',0),('D','arialbd.ttf',0),('K','consola.ttf',0)]:
    pm.registerFont(TTFont(name,'C:/Windows/Fonts/'+file,subfontIndex=num))
W,H=A4
running_title = '从激光几何到混合训练'
home_page = 'p2'
questions={};solutions={}
if __name__ == '__main__':
    c=Canvas(str(out),pagesize=A4,pageCompression=1)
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
    chunks=re.findall(r'[a-zA-Z0-9_./+\-]+(?:%|°)?|.',t);res=[];u='';d=0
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


def pic(name,y):
    rect(L,y,B,132,paper);u=L+12;v=y+12
    def t(x,h,z,col=ink,a='m',s=9):txt(u+x,v+h,z,s,'C',col,a)
    def l(x,h,z,k,col=gray,s=1):line(u+x,v+h,u+z,v+k,col,s)
    def pt(x,h,r=2.5,col=red):dot(u+x,v+h,r,col)
    def ar(x,h,z,k,col=teal):arrow(u+x,v+h,u+z,v+k,col)
    def e(x,h,a,b,q=0,col=teal,op=.44):ell(u+x,v+h,a,b,q,col,op)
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
        l(25,84,435,84,navy);l(388,6,388,95,teal,3);l(25,84,388,12,red,1.8);pt(25,84);pt(388,12);l(143,25,143,96,blue,2);pt(143,60);t(37,103,'光心 O');t(140,16,'成像平面',blue);t(260,27,'沿射线量程 ρ',red);t(275,100,'光轴深度 z');t(423,16,'P');t(438,64,'墙面',teal);t(119,56,'p')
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
def body(lines,factor,draw=False):
    y=126;g=factor;s=11.4*g;lead=19.7*g
    for raw in lines:
        z=raw[1:];a=raw[0]
        if a=='#':
            y+=5*g
            if draw:rect(L,y+3,3,13,teal);txt(L+10,y+14*g,z,13.4*g,'B',navy)
            if draw and z.split('　')[0] in questions:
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
    selected=read_pages(folder/'selected.txt') if local_reader else []
    if local_reader:assert len(selected)==14
    for block in companion+selected:
        ident,header=block[0].split(' / ',1)
        group='论文对读' if ident.isdigit() else '中文节译'
        block[0]=group+' / '+ident+'　'+header
    book=[['阅读索引 / 论文附录|专题阅读与中文节译|']]+thematic+companion+selected
    reading_end=reading_start+len(book)-1
    # Offsets from the appendix cover, with one cover shared across both builds.
    reading_index=[
        (1,3,'稠密重建与网格','COLMAP · MVSNet · KinectFusion · Poisson'),
        (4,7,'辐射场、曲面与贴图','NeRF · NeuS · 3DGS · 2DGS · PGSR · GStex'),
        (8,9,'Mesh + GS 专题','SuGaR · OMeGa · Hybrid Mesh-Gaussian'),
        (10,11,'激光与视觉融合','GS-SDF · R3LIVE · FAST-LIVO2'),
        (12,14,'前馈几何','DUSt3R · MASt3R-SLAM · π³ · VGGT-Ω'),
        (15,19,'五篇对读　跟踪与建图','Gaussian-SLAM · MonoGS · Gaussian-LIC / LIC2'),
        (20,21,'五篇对读　混合渲染','联合优化、透射率掩码与消融'),
        (22,30,'A　Gaussian-SLAM','子图、跟踪、建图和实验　·　正文与附录节译')]
    if local_reader:
        reading_index.extend([
            (31,33,'B　MonoGS','位姿雅可比、共视窗口与地图优化'),
            (34,36,'C　Gaussian-LIC','连续时间里程计与在线高斯地图'),
            (37,41,'D　Gaussian-LIC2','相机因子、深度补全与几何监督'),
            (42,44,'E　Hybrid Mesh-Gaussian','网格与高斯混合表示　·　方法与实验节译')])
    assert reading_start+reading_index[-1][1]==reading_end
    reading_links={11:1,21:2,36:3,49:4,57:5,70:6,79:7,81:8,83:10,89:9,90:9,100:20,
                   103:11,104:22,105:16,109:17,119:12,123:13,128:14}
    if local_reader:
        reading_links.update({91:42,96:43,97:44,104:31,105:34,109:37})
    return pages[:first_answer]+book+pages[first_answer:]


def reading_cover(n):
    c.bookmarkPage('p'+str(n))
    c.addOutlineEntry('论文附录　阅读索引','p'+str(n),level=0)
    frame(n,'论文附录  /  阅读索引')
    c.linkRect('',home_page,(L,H-43,L+185,H-19),relative=0,thickness=0)
    txt(L,84,'专题阅读与中文节译',24,'B',navy)
    txt(L,109,'点击下方各行进入专题。页脚可返回本索引，正文中的对应章节也有直达入口。',10.6,'C',teal)
    y=130
    step=36 if local_reader else 47
    for j,(a,b,topic,detail) in enumerate(reading_index):
        start=reading_start+a
        accent=a in (8,42)
        rect(L,y,B,step-1,('#FAEEE2' if accent else paper if not j%2 else lite))
        txt(L+9,y+step*.61,topic,10.3,'B',red if accent else navy,maxw=146)
        txt(L+164,y+step*.61,detail,9.3,'C',ink,maxw=B-230)
        txt(R-9,y+step*.61,f'{start}–{reading_start+b}',10,'D',teal,'r')
        c.linkRect('',f'p{start}',(L,H-y-step,R,H-y),relative=0,thickness=0)
        y+=step
    y+=20
    txt(L,y,'译文范围与出处',12.4,'B',navy)
    y=para('专题中的 NeuS、3DGS、2DGS、GStex 和 π³ 各含摘要节译。A 组为 Gaussian-SLAM 正文和附录节译。以上六篇依原文 CC BY 4.0 许可翻译和节选，署名、版本和原文链接列在对应页。',y+10,10.4,'C',ink,16.8)
    y+=7
    label='CC BY 4.0　许可与署名说明'
    txt(L,y+12,label,10,'B',teal)
    c.linkURL('https://creativecommons.org/licenses/by/4.0/',(L,H-y-16,L+220,H-y+1),relative=0,thickness=0)
    y+=25
    if local_reader:
        y=para('B 至 E 组依据本地论文节译，供个人研习。保留主要方法和实验选段，部分图表与相关工作省略。上述六篇的许可不延伸至 B 至 E 组。',y,10.4,'C',ink,16.8)+5
    y=para('“中文导读”“译注”和阅读练习为教材编写内容。译文中的“我们”指原论文作者。论文的式号、图号和实验数值按各篇原文理解。所有译文均为非官方节译。',y,10.4,'C',gray,16.8)
    assert y<780,y


def makepage(n,a):
    header,*lines=a;sec,title,sub=header.split('|')
    if home_page=='p2' and n==reading_start:
        reading_cover(n)
        return
    frame(n,sec)
    if home_page=='p2':
        def reading_button(text,number):
            txt(R-43,813,text,9,'B',teal,'r')
            c.linkRect('',f'p{number}',(R-186,H-824,R-36,H-796),relative=0,thickness=0)
        if reading_start<n<=reading_end:
            reading_button('返回论文索引  /  '+str(reading_start),reading_start)
            if local_reader and n in (reading_start+8,reading_start+9,reading_start+20,reading_start+21):
                txt(L+204,813,'混合论文节译',9,'B',red)
                c.linkRect('',f'p{reading_start+42}',(L+198,H-824,L+278,H-796),relative=0,thickness=0)
        elif n in reading_links:
            ix=reading_start+reading_links[n]
            reading_button(('Mesh + GS 节译' if reading_links[n] in (42,43,44) else '论文附录')+'  /  '+str(ix),ix)
    c.linkRect('',home_page,(L,H-43,L+185,H-19),relative=0,thickness=0)
    c.bookmarkPage('p'+str(n))
    group=sec.split(' / ')[0]
    if home_page=='p2' and group!=getattr(makepage,'last',None):
        makepage.last=group
        titles=['观测与不确定性','稠密重建与束调整','体融合','平面配准','网格与拓扑','可微纹理','辐射场与 SDF','三维高斯','表面高斯','混合几何','联合训练','融合 SLAM','前馈重建']
        c.addOutlineEntry(group+('  '+titles[int(group)-1] if group.isdigit() else ''),'p'+str(n),level=0)
    if group=='中文节译':
        tag=sec.split(' / ')[1].split('　')[0]
        name=dict(A='Gaussian-SLAM',B='MonoGS',C='Gaussian-LIC',D='Gaussian-LIC2',E='Hybrid Mesh-Gaussian')[tag[0]]
        if tag.endswith('1'):c.addOutlineEntry(name,'p'+str(n),level=1)
        c.addOutlineEntry(tag+'  '+title,'p'+str(n),level=2)
    else:c.addOutlineEntry(title,'p'+str(n),level=int(home_page=='p2'))
    txt(L,83,title,23,'B',navy,maxw=B);txt(L,108,sub,10.5,'C',teal,maxw=B)
    scale=1.09
    while body(lines,scale)>769 and scale>.805:scale-=.005
    y=body(lines,scale,True)
    print(n,round(scale,3),round(y))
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
    frame(2,'目录  /  春季研习计划')
    txt(L,88,'从一条射线到一张有尺度的地图',22,'B',navy)
    txt(L,113,'第 3–4 页给出技术脉络和贯穿全书的五帧实验。有 SLAM 经验可从第 8、11 或 13 章切入。',10.3,'C',gray)
    items=[('相机与观测', '射线、时间与标定', 'Redwood  ·  重投影'), ('稠密重建', '双目、SGM、SfM 与 MVS', 'Middlebury 与 COLMAP'), ('体融合', 'TSDF、提面与 KinectFusion', 'Redwood  ·  四帧融合'), ('局部平面', 'PCA、NDT 与有限支持域', 'Redwood  ·  平面拟合'), ('Mesh', '剖分、拓扑与 Poisson', 'Redwood  ·  网格断边'), ('可微纹理', 'UV、光栅化与曝光', 'Redwood  ·  梯度核对'), ('神经场', 'NeRF、神经 SDF 与 NeuS', 'LLFF Fern  ·  辐射场'), ('3DGS', '投影、合成、增密与剪枝', 'DTU  ·  留出视角'), ('2DGS', '盘面求交、法向与几何消融', 'DTU  ·  提面与测距'), ('几何约束', 'SuGaR、OMeGa 与 GS-SDF', 'Replica  ·  插值与外推'), ('混合训练', '像素合成与联合优化', 'Redwood  ·  遮挡分层'), ('融合建图', 'LIC2、回环与 Lightning-LM', 'Retail_Street  ·  图集对照'), ('前馈几何','VGGT、π³ 与 VGGT-Ω','DTU  ·  换序与初值')]
    key=min(solutions.values())
    for j,(a,b,d) in enumerate(items+[('附录','符号、文献与公开数据入口',f'手推题答案见第 {key}–{len(pages)+2} 页')]):
        ix=next(i+3 for i,p in enumerate(pages) if p[0].startswith('%02d '%(j+1) if j<13 else '附录'))
        y=135+j*40
        if j%2==0:rect(L,y,B,39,paper)
        txt(L+9,y+26,'%02d'%(j+1) if j<13 else '+',11,'D',teal);txt(L+38,y+26,a,11,'B',navy)
        txt(L+119,y+26,b,10.1,'C',ink);txt(L+317,y+26,d,9.5,'C',gray);txt(R-12,y+26,'%02d'%ix,10,'D',teal,'r')
        c.linkRect('',f'p{ix}',(L,H-y-40,(L+304 if j==13 else R),H-y),relative=0,thickness=0)
    rect(L,700,B,33,lite)
    txt(L+10,721,'论文附录　·　专题阅读与中文节译',11.3,'B',teal)
    txt(R-12,721,f'{reading_start}–{reading_end}',10.8,'D',teal,'r')
    c.linkRect('',f'p{reading_start}',(L,H-733,R,H-700),relative=0,thickness=0)
    para('文献编号对应书末来源。论文原表、本书实测和课程目标分别标注。手推题与答案可以双向跳转。点击左上角书名返回目录。',742,9.8,'C',gray,15)
    c.linkRect('',f'p{key}',(L+306,H-695,R-40,H-655),relative=0,thickness=0)
    c.linkRect('','p3',(L,H-120,R,H-96),relative=0,thickness=0)
    c.bookmarkPage('p2');c.addOutlineEntry('目录与周计划','p2');c.showPage()
if __name__ == '__main__':
    pages=[[l.strip() for l in p.splitlines() if l.strip()] for p in Path(__file__).with_name('course.txt').read_text(encoding='utf8').strip().split('%%') if p.strip()]
    pages=add_reader(expanded(pages))
    for i,p in enumerate(pages,3):
        for row in p[1:]:
            if row.startswith('!手推 '):
                for num in re.findall(r'[0-9]+[.][0-9]+',row.split('|')[0]):questions[num]=i
            if row.startswith('#') and p[0].startswith('参考答案'):solutions[row[1:].split('　')[0]]=i
    assert set(questions)==set(solutions) and len(questions)==94,(questions.keys() ^ solutions.keys(),len(questions))
    cover();toc(pages)
    for j,a in enumerate(pages):makepage(j+3,a);c.showPage()
    assert not missing,missing
    c.save();print('missing',missing,'pages',len(pages)+2)
