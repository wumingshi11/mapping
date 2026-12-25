"""Continuous paper workshops. Each workshop owns its sources, tasks and answer key."""
from pathlib import Path

SRC=Path(__file__).resolve().parent
g=1.15
def button(b,x,y,w,text,p):
    b.txt(x,y,text,9.5,'B',b.teal,maxw=w)
    b.c.linkRect('',f'p{p}',(x-2,b.H-y-6,x+w,b.H-y+14),relative=0,thickness=0)

def unitfile(path):
    pieces=path.read_text(encoding='utf8').strip().split('\n%%\n')
    main=[a.strip() for a in pieces[0].splitlines() if a.strip()]
    return main[0].split('|'),main[1:],[[a.strip() for a in p.splitlines() if a.strip()] for p in pieces[1:]]

def layout(b,pages):
    global start,finish,units,meta,names,refs,answers,extras,reverse
    start=b.reading_start
    meta={};units={};names={};refs={};answers={};extras={};reverse={}
    books=sorted((SRC/'papers').glob('[0-9][0-9]-*.txt'))
    content=[]
    def page(a):
        p=start+len(content)
        content.append(['精讲 / 研读|讲义|']+a)
        return p
    page([])
    def part(idx,rows,sol=False):
        # Break only between paragraphs. Value new subsections, keep displays and units together.
        h=[height(b,r) for r in rows]
        n=len(rows); dp=[1e20]*n+[0];ends={}
        for i in range(n-1,-1,-1):
            used=0
            space=716 if i else 651
            for j in range(i+1,n+1):
                used+=h[j-1]
                if used>space:break
                a=rows[j-1];z=rows[j] if j<n else ''
                if a[0] in '>#' or (a[0]=='~' and j>1 and rows[j-2][0]=='>'):continue
                penalty=0
                if j<n:
                    if z.startswith(('>','#')):penalty-=6200
                    if z.startswith(('$','=')) and a[0] not in '=$':penalty+=24000
                    if z.startswith(('~','|','%')):penalty+=5500
                    if a[0] in '$=|':penalty+=3800
                if j==n and used<300 and i:penalty+=75000
                score=(space-used)**2*(.57 if j==n else 1)+penalty+46000+dp[j]
                if score<dp[i]:dp[i]=score;ends[i]=j
        assert 0 in ends,(idx,max(h))
        i=0
        while i<n:
            j=ends[i]
            p=page(rows[i:j]);meta[p]=(idx,i==0,sol)
            i=j
        return p
    keys=[]
    for idx,path in enumerate(books,1):
        (title,sub,anchor,read),rows,qs=unitfile(path)
        names[idx]=(title,sub,int(anchor),int(read))
        begin=start+len(content)
        for j,q in enumerate(qs,1):
            tag=f'P{idx:02d}.{j}'
            t,task=q[0].split('|')
            rows.append('!手推 '+tag+'　'+t+'|'+task)
            keys.append((tag,idx,t,q[1:]))
        last=part(idx,rows)
        units[idx]=(begin,last)
        for p in range(int(anchor),min(int(anchor)+2,256)):reverse.setdefault(p,begin)
    finish=start+len(content)-1
    b.reading_start+=len(content)
    b.reading_end+=len(content)
    ordered=pages[:start-3]+content+pages[start-3:]
    for p in range(start+1,finish+1):
        for row in ordered[p-3]:
            if row.startswith('!手推 P'):
                refs[row.split('　')[0].split()[1]]=p
    for tag,idx,t,ans in keys:
        if not ans:raise ValueError(tag)
        extras.setdefault(idx,[]).extend(['#'+tag+'　'+t]+ans)
    content=[]
    # Append the paper solutions in reading order after the original keys.
    saved=start;start=len(ordered)+3
    for idx,rows in extras.items():
        part(idx,rows,True)
    for i,a in enumerate(content,start):
        for line in a[1:]:
            if line.startswith('#P'):answers[line[1:].split('　')[0]]=i
    assert answers.keys()==refs.keys()
    start=saved
    print('WORKSHOPS',units,'questions',len(answers))
    return ordered+content

def height(b,r):
    if r[0]=='@':return 232.
    return b.body([r],g,start=0)+8*g

def draw(b,p,rows):
    if p==start:
        b.c.bookmarkPage('p'+str(p))
        b.c.addOutlineEntry('论文精讲与实验',f'p{p}',level=0)
        b.frame(p,'研读路径  /  从原文到对照实验')
        b.txt(b.L,87,'带着一个可检验的问题读论文',23,'B',b.navy)
        b.para('从左侧题名进入精讲，右侧页码回到正文。先推一遍原文省略的步骤，再核对实验。第 8–10 讲可连读，第 12–13 讲看传感器融合，第 14–19 讲看前馈几何。',103,11.7,'C',b.ink,20)
        y=161
        for i,(title,sub,anchor,rd) in names.items():
            u,v=units[i]
            step=min(40.,540/len(names))
            if i%2:b.rect(b.L,y,b.B,step-1,b.paper)
            b.txt(b.L+8,y+step*.64,f'{i:02}',10,'D',b.teal)
            b.txt(b.L+35,y+step*.64,title,11.5,'B',b.navy,maxw=305)
            b.txt(b.R-90,y+step*.64,f'{u}–{v}',10.5,'D',b.teal,'r')
            b.c.linkRect('',f'p{u}',(b.L,b.H-y-step,b.R-86,b.H-y),relative=0,thickness=0)
            button(b,b.R-71,y+step*.64,66,f'正文 {anchor}',anchor)
            y+=step
        button(b,b.L,730,120,'目录  /  2',2)
        button(b,b.L+157,730,150,f'译文与专题  /  {b.reading_start}',b.reading_start)
        button(b,b.R-120,730,118,f'精讲解答  /  {min(answers.values())}',min(answers.values()))
        b.para('随书命令从本书仓库根目录运行。原作者命令在相应项目中执行。带 P 的题目在卷末有推导。',749,10.5,'C',b.gray,16)
        return
    idx,first,sol=meta[p]
    title,sub,anchor,rd=names[idx]
    if sol and p==min(answers.values()):b.c.addOutlineEntry('论文精讲手推答案',f'p{p}',level=0)
    b.c.bookmarkPage('p'+str(p))
    if first:b.c.addOutlineEntry(f'P{idx:02}  '+title,f'p{p}',level=1)
    b.frame(p,('精讲解答' if sol else '论文精讲')+f'  /  {idx:02}   '+title.split('　')[0])
    b.c.linkRect('','p2',(b.L,b.H-43,b.L+200,b.H-18),relative=0,thickness=0)
    y=60
    if first:
        b.txt(b.L,85,title,21,'B',b.navy,maxw=b.B)
        b.txt(b.L,109,('回看计算过程，点击题号返回原题。' if sol else sub),11,'C',b.teal,maxw=b.B)
        y=125
    for r in rows:
        if r[0]=='@':
            from plates import chart
            chart(b,r[1:],y)
        elif r.startswith('!手推 P'):
            tag=r.split('　')[0].split()[1]
            b.body([r.replace('!手推 P','!推算 P')],g,True,y)
            button(b,b.R-82,y+19,78,'解答 / '+str(answers[tag]),answers[tag])
        else:
            b.body([r],g,True,y)
            if r.startswith('#P') and sol:
                tag=r.split('　')[0][1:]
                b.c.linkRect('',f'p{refs[tag]}',(b.L,b.H-y-26,b.R-91,b.H-y),relative=0,thickness=0)
                button(b,b.R-90,y+21,86,'原题 / '+str(refs[tag]),refs[tag])
        y+=height(b,r)
    print('study',p,idx,round(y))
    assert y<778,(p,y)
    b.rect(b.L-1,796,180,28,b.white)
    button(b,b.L,812,116,'精讲索引  /  '+str(start),start)
    button(b,b.L+156,812,115,'正文  /  '+str(anchor),anchor)
    if sol:button(b,b.R-146,812,105,'本讲  /  '+str(units[idx][0]),units[idx][0])
    else:
        k=rd if rd<=b.reading_end-b.reading_start else (20 if idx==9 else 18)
        if b.local_reader:k={11:36,12:42}.get(idx,k)
        button(b,b.R-146,812,105,'论文阅读  /  '+str(b.reading_start+k),b.reading_start+k)
