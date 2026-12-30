"""Continuous chapter typesetting. Source IDs are independent of printed page numbers."""
import re
from pathlib import Path

# Each section may span any number of pages. Keys identify source units.
sections = {
5:'像素反投影、光轴深度与射线量程',7:'时间偏移、位姿扰动与深度噪声的像素误差',10:'实训　跨帧重投影与遮挡检验',
13:'平行双目测距与 SGM 视差估计',16:'从 SfM 到 MVS　相机位姿、束调整与尺度',19:'多视图匹配代价、深度采样与 MVSNet',23:'实训　双目与多视重建',
25:'TSDF 的符号、截断与加权融合',28:'零交叉提面、相机跟踪与回环重融合',31:'TSDF 零点的统计解释与截断偏差',33:'实训　用留出帧评估深度误差与覆盖率',
35:'平面拟合与协方差特征值判别',37:'有限平面上的高斯和纹理',39:'点到面配准的可观测性',42:'实训　单墙配准的退化与平面拟合范围',
44:'点云三角剖分与网格拓扑检查',47:'Poisson 表面重建与等值面求导',49:'离散场求解、法向梯度与网格简化',51:'实训　检查伪面与断边',
53:'可见性、UV 坐标与透视校正插值',55:'双线性采样的梯度与曝光补偿',57:'纹理求解和轮廓导数',59:'实训　区分相机错位与纹理误差',
61:'NeRF 的体渲染积分、位置编码与分层采样',64:'从密度到 SDF　终止概率与表面定位偏差',67:'NeuS 的离散权重、差分步长与采样误差',70:'实训　LLFF Fern 留出视角的边缘质量',
71:'从体渲染到 3DGS 的屏幕投影',72:'高斯参数化、SfM 初始化与图块分配',73:'透视投影与二维协方差',74:'透射率、颜色合成与图块光栅化',75:'高斯参数的反向传播与有限差分检验',78:'期望深度的多解性与高斯参数更新',80:'自适应增密、分裂与剪枝',82:'变焦时的采样误差与抗混叠',83:'鱼眼投影的无迹变换与逐射线响应',84:'锚点特征共享与视角条件解码',85:'实训　高斯复制的影响与 DTU 新视角评测',
86:'2DGS 的射线求交与盘面坐标',89:'交点深度求导与法向一致性',91:'深度畸变损失的定义、计算与深度输出',94:'DTU 上的网格提取与几何评估',96:'高斯峰值、盘面交点与 PGSR 平面深度',98:'实训　2DGS 网格提取与点面距离评估',
99:'网格绑定与隐式场约束的梯度路径',102:'GS-SDF 的盘面约束与曲率偏差',105:'GOF 占据场与回环后的高斯变形',107:'实训　曲面误差与 Replica 视角外推',
109:'网格纹理与前景高斯的表示分工',111:'深度裁切、颜色合成与联合梯度',114:'纹理消元后位姿的可辨识性',116:'半透明表面、遮挡排序与纹理监督',119:'混合渲染的效率、消融与错位实验',123:'实训 A–B　已知遮挡下的纹理与透明度优化',125:'实训 C　预测遮挡与墙面纹理估计',128:'实训 D–E　联合优化与留出视角评估',
130:'多传感器顺序更新与地图反馈',133:'Gaussian-LIC 与 LIC2 的连续轨迹和惯性约束',136:'渲染位姿观测、深度补全与配准不确定性',139:'LIC2 的轨迹评估、观测相关性与建图性能',142:'回环校正与 Lightning-LM 离线建图',145:'实训　固定轨迹比较平面图集与高斯建图',
148:'DUSt3R 点图与 MASt3R-SLAM 配准',152:'VGGT 与 π³ 的参考系、换序和尺度对齐',156:'置信度校准、换序稳定性与注意力开销',160:'位姿与深度评测、模型消融与米制输入',163:'点图的 Sim(3) 对齐与激光里程计约束',166:'实训　输入换序与 3DGS 初始化对照'}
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
