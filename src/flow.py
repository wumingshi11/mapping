"""Continuous chapter typesetting. Source IDs are independent of printed page numbers."""
import re
from pathlib import Path

# Each section may span any number of pages. Keys identify source units.
sections = {
5:'一条射线还缺什么信息',7:'从采样时间到像素误差',10:'验证可见性与变换方向',
13:'一条扫描线上的深度竞争',16:'多视几何和束调整',19:'从匹配代价到深度分布',23:'实训　双目与多视重建',
25:'融合的量与符号',28:'提取表面和更新轨迹',31:'融合器的统计假设',33:'实训　检查留出深度',
35:'平面估计与可靠性',37:'有限平面上的高斯和纹理',39:'点到面配准的可观测性',42:'实训　墙面退化与支持域',
44:'从近邻到拓扑',47:'从法向到隐式曲面',49:'离散求解与退化三角形',51:'实训　检查伪面与断边',
53:'可见性和透视插值',55:'纹素更新与曝光',57:'纹理求解和轮廓导数',59:'实训　拆开错位与颜色误差',
61:'射线积分与神经表达',64:'距离场与终止概率',67:'零集附近的离散误差',70:'实训　留出视角的叶片边缘',
71:'从体渲染到显式基元',72:'参数化、初始化与容量',73:'透视投影与椭圆足迹',74:'合成权重和并行光栅化',75:'反向传播与数值核对',78:'深度歧义与模型容量',80:'复制、分裂和剪枝',82:'采样与抗混叠',83:'非线性相机与射线响应',84:'共享特征与条件解码',85:'实训　结构变化与留出评测',
86:'盘面与射线的交点',89:'交点的导数与法向',91:'深度畸变与权重',94:'导出网格与几何评估',96:'由体到面及平面近似',98:'实训　从图像到点面距离',
99:'共享几何的参数化',102:'距离场如何约束盘面',105:'占据、变形与回环',107:'实训　检查曲面与外推',
109:'网格与高斯怎样分工',111:'从合成到联合更新',114:'消元与可辨识性',116:'遮挡边界与训练日程',119:'对照实验与因果解释',123:'实训　已知遮挡',125:'实训　预测遮挡',128:'实训　联合优化与留出画质',
130:'地图参与定位的条件',133:'连续轨迹与惯性观测',136:'图像怎样进入估计器',139:'实证比较与信息复用',142:'回环修正与离线后端',145:'实训　解耦轨迹与地图',
148:'点图、相机与配准',152:'参考系和尺度的选择',156:'置信度与计算预算',160:'模型比较与测距输入',163:'接入里程计的条件',166:'实训　验证初值与换序'}
names=['相机观测与误差','稠密重建与束调整','距离场融合','平面与配准','网格与拓扑','可微纹理','辐射场与有符号距离','三维高斯泼溅','表面高斯','共享几何','网格与高斯联合训练','多传感器融合建图','前馈几何与 SLAM']

def layout(b,original):
    inserts={}
    for part in (b.read_pages(Path(__file__).with_name('continuity.txt'))+
                 b.read_pages(Path(__file__).with_name('workshop.txt'))):
        n,where=part[0].split()
        inserts.setdefault((int(n),where),[]).extend(part[1:])
    groups={}
    for n,block in enumerate(original,3):
        if not re.match(r'^\d\d /',block[0]):continue
        h,t,s=block[0].split('|')
        ch=int(h[:2])
        groups.setdefault(ch,[]).append((n,t,s,block[1:]))
    assert set(groups)==set(range(1,14))
    result=original[:2]
    old_number={3:3,4:4}
    b.flow_meta={}
    b.flow_factor=1.10
    for ch,units in groups.items():
        rows=[];ids=[];topics=[];si=0
        name=names[ch-1]
        def put(row):
            row=row.replace('下一页','下文').replace('上一页','前文').replace('本页','本节')
            rows.append(row);ids.append(n);topics.append(label)
        for n,title,sub,body in units:
            if n in sections:
                si+=1;label=f'{ch}.{si}　{sections[n]}'
                put(':'+label)
            if n==85:
                put('>复制一层后，墙面还能露出多少')
                put('~公开数据 Redwood [20]。先测一次结构操作的瞬时影响，再在 DTU 上考察训练的长期结果。')
                for row in inserts.pop((n,'before')):put(row)
            put('>'+title)
            if sub:put('~'+sub)
            for row in inserts.pop((n,'before'),[]):put(row)
            for row in body:
                if not row.startswith('!手推 ') or '　研习题' not in row:put(row)
            for row in inserts.pop((n,'after'),[]):put(row)
            for row in body:
                if row.startswith('!手推 ') and '　研习题' in row:put(row.replace('　研习题','　'))
        # Choose paragraph boundaries over the whole chapter. Avoid detached
        # headings, formula prompts, captions and short tail pages.
        g=b.flow_factor
        h=[b.body([row],g)+8*g-126 for row in rows]
        count=len(rows)
        dp=[1e100]*count+[0];edges={}
        for i in reversed(range(count)):
            start=132 if i==0 else 64
            space=777-start;used=0
            for j in range(i+1,count+1):
                used+=h[j-1]
                if used>space:break
                last=rows[j-1];nxt=rows[j] if j<count else ''
                if last[0] in '#:>' or (last.startswith('~') and j>=2 and rows[j-2][0]=='>'):continue
                if j<count and used<space*.54:continue
                penalty=0
                if j<count:
                    if count-j<14 and sum(h[j:])<space and nxt.startswith('#') and used>space*.72:penalty-=24000
                    if nxt[0] in '$=' and last[0] not in '$=':penalty+=5300
                    if nxt[0]=='~':penalty+=5300
                    if nxt[0]=='!':penalty+=1600
                    if nxt[0] in '#>':penalty-=650
                    if nxt[0]==':':penalty-=2800
                    if last[0] in '=|$' and nxt[0] not in '>#!:':penalty+=1000
                cost=dp[j]+11500+(space-used)**2*(.18 if j==count else 1)+penalty
                if cost<dp[i]:dp[i]=cost;edges[i]=j
        i=0
        while i<count:
            j=edges[i]
            p=len(result)+3
            for ref in ids[i:j]:old_number.setdefault(ref,p)
            b.flow_meta[p]=(ch,name,topics[i],i==0)
            result.append([f'{ch:02d} / {name}|{topics[i]}|']+rows[i:j])
            i=j
    assert not inserts,inserts.keys()
    for n,a in enumerate(original,3):
        if n>=169:
            old_number[n]=len(result)+3
            result.append(a)
    assert set(range(3,169))<=old_number.keys()
    b.main_number={k:old_number[v] for k,v in b.main_number.items() if v in old_number}
    if b.local_reader is False and b.__name__=='__main__':
        import json
        (b.ROOT/'tmp/pdfs').mkdir(parents=True,exist_ok=True)
        (b.ROOT/'tmp/pdfs/locations.json').write_text(json.dumps(old_number))
    return result

def draw(b,n,rows):
    ch,title,topic,opening=b.flow_meta[n]
    b.frame(n,f'{ch:02d}  /  {title}     ·     {topic.split("　",1)[0]}')
    b.c.bookmarkPage('p'+str(n))
    b.c.linkRect('','p2',(b.L,b.H-43,b.L+185,b.H-19),relative=0,thickness=0)
    if opening:
        b.c.addOutlineEntry(f'{ch:02d}  {title}','p'+str(n),level=0)
        b.txt(b.L,83,f'第 {ch} 章',12,'B',b.teal)
        b.txt(b.L,116,title,24,'B',b.navy)
    if n in b.study.reverse:
        b.study.button(b,b.L+204,812,130,'配套精讲  /  '+str(b.study.reverse[n]),b.study.reverse[n])
    if n in b.reading_links:
        dest=b.reading_start+b.reading_links[n]
        b.txt(b.R-38,812,'论文阅读  /  '+str(dest),9,'B',b.teal,'r')
        b.c.linkRect('',f'p{dest}',(b.R-179,b.H-822,b.R-30,b.H-796),relative=0,thickness=0)
    y=b.body(rows,b.flow_factor,True,132 if opening else 64)
    assert y<=777,(n,y)
    print('chapter',n,ch,round(y))
