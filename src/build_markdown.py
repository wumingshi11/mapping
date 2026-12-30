"""Build a linked Chinese Markdown edition directly from the textbook sources."""
import argparse
from collections import defaultdict, Counter
from io import BytesIO
from pathlib import Path
import os
import re
import shutil
from urllib.parse import quote

import pypdfium2 as pdfium
import build_pdf as b
import flow
import plates
import study

ROOT = b.ROOT
PAPER_IDS = ('mvs fusion poisson nerf-neus 3dgs 2dgs pgsr surface-gs '
             'mesh-gaussian gstex gaussian-slam lic lightning-lm dust3r '
             'vggt pi3 vggt-omega metric-depth capstone').split()
EXTRA = {1:[1,11], 3:[1], 4:[2,7,13], 5:[8], 6:[9,10], 8:[9],
         9:[8,10], 10:[9], 11:[13,19], 12:[14]}
MATH = '$$'
FENCE = chr(96)*3


def anchor(key):
    return f'<a id="{key}"></a>'


def esc(text):
    return text.replace('&','&amp;').replace('<','&lt;').replace('*',r'\*').replace('~~',r'\~\~')


def link(label, dest):
    return '['+label+']('+dest+')'


def matrix(rows):
    lines = ['| '+' | '.join(r)+' |' for r in rows]
    lines.insert(1,'| '+' | '.join(['---']*len(rows[0]))+' |')
    return '\n'.join(lines)


def write(path, blocks):
    path.parent.mkdir(exist_ok=True,parents=True)
    text = '\n\n'.join(x.strip() for x in blocks if x.strip())+'\n'
    path.write_text('\n'.join(l.rstrip() for l in text.split('\n')),encoding='utf8',newline='\n')


def build_figures(root,pages):
    """Render just the illustration areas. Keep captions as selectable text."""
    root.mkdir(exist_ok=True,parents=True)
    stream = BytesIO()
    b.c = b.Canvas(stream,pagesize=b.A4,pageCompression=1)
    labels = {}
    specs = []
    for block in pages.values():
        for row in block[1:]:
            if not row.startswith('@'):
                continue
            key,sep,cap = row[1:].partition('|')
            if key in labels:
                continue
            if sep:
                b.pic(key,0)
                h = 132
                title = cap.split('。')[0]
            else:
                h = 185
                if key in ('rendering','residual'):
                    title = '前景与墙面合成' if key=='rendering' else '遮挡分区与合成误差'
                else:
                    title = plates.spec(key)[0]
                captions = []
                def capture(t,y,*args,**kwargs):
                    captions.append(t)
                    return y
                original = b.para
                try:
                    b.para = capture
                    plates.chart(b,key,0)
                finally:
                    b.para = original
                cap, = captions
            b.c.showPage()
            specs.append((key,h))
            labels[key] = title,cap
    b.c.save()
    with pdfium.PdfDocument(stream.getvalue()) as doc:
        for page,(key,h) in zip(doc,specs,strict=True):
            try:
                bitmap = page.render(scale=3,crop=(b.L,b.H-h,b.L,0))
                im = bitmap.to_pil().convert('RGB')
                assert sum(hi-lo for lo,hi in im.getextrema())>100,key
                im.save(root/(key+'.png'))
                bitmap.close()
            finally:
                page.close()
    return labels


class Book:
    def __init__(self,local):
        self.local = local
        b.local_reader = local
        b.folder = ROOT/'output'/('local' if local else 'pdf')
        self.base = (b.folder if local else ROOT/'output')/'markdown'
        self.pdf = b.folder/'三维重建与混合建图.pdf'
        src = b.read_pages(ROOT/'src'/'course.txt')
        core = flow.layout(b,b.chapter_lessons(b.expanded(src)))
        self.pages = dict(enumerate(study.layout(b,b.add_reader(core)),3))
        self.docs = {}
        self.by_page = {}
        self.sections = {}
        self.targets = {}
        self.papers = {}
        self.chapters = {}
        self.counts = Counter()
        self.questions = {}
        self.answers = {}
        self.plan()

    def add(self,name,title,body,key=()):
        body,key = list(body),list(key)
        self.docs[name] = title,body,key
        for p in body+key:
            assert p not in self.by_page
            self.by_page[p]=name
        return name

    def plan(self):
        self.add('guide.md','导读 · 从一条射线到一张地图',[3,4])
        grouped = defaultdict(list)
        keys = defaultdict(list)
        for p,(ch,_,sec,_) in b.flow_meta.items():
            grouped[ch].append(p)
            for r in self.pages[p][1:]:
                if r.startswith(':'):
                    sec = r[1:]
                    self.sections[sec.split('　')[0]]=sec
        for p in range(b.reading_end+1,min(study.answers.values())):
            ch=int(re.search(r'第 (\d+) 章',self.pages[p][0])[1])
            keys[ch].append(p)
        for ch,title in enumerate(flow.names,1):
            path = 'chapters/%02d-%s.md'%(ch,title.replace(' ','-'))
            self.chapters[ch]=self.add(path,f'第 {ch} 章　{title}',grouped[ch],keys[ch])
        for n,slug in enumerate(PAPER_IDS,1):
            title,sub,ref,offset = study.names[n]
            first,last = study.units[n]
            path = f'papers/{n:02}-{slug}.md'
            self.papers[n] = self.add(path,f'第 {n} 讲　{title}',range(first,last+1),
                [p for p,(i,_,ans) in study.meta.items() if ans and i==n])
        self.add('references.md','符号、参考文献与公开数据',range(max(b.flow_meta)+1,study.start))
        for n,(start,end,title,sub) in enumerate(b.reading_index,1):
            self.add(f'reading/{n:02}.md',title,range(b.reading_start+start,b.reading_start+end+1))
        assert set(self.pages)-set(self.by_page)=={study.start,b.reading_start}
        for p in range(max(b.flow_meta)+1,study.start):
            for r in self.pages[p][1:]:
                m=re.match(r'&\[(\d+[a-z]?)\]',r)
                if m:
                    assert m[1] not in self.targets,m[1]
                    self.targets[m[1]]=p
        self.related = defaultdict(list)
        for n,(_,_,ref,_) in study.names.items():
            self.related[b.flow_meta[ref][0]].append(n)
        for ch,extra in EXTRA.items():
            self.related[ch]=sorted(set(self.related[ch]+extra))

    def url(self,path,part=''):
        if path==self.current and part:
            return '#'+part
        rel=Path(os.path.relpath(self.base/path,(self.base/self.current).parent)).as_posix()
        return rel+('#'+part if part else '')

    def page_label(self,text,p):
        return link(text,self.pdfurl(p)) if self.local else text

    def pdfurl(self,p):
        return Path(os.path.relpath(self.pdf,(self.base/self.current).parent)).as_posix()+f'#page={p}'

    def text(self,s):
        s=esc(s)
        if self.p<=b.reading_start+21:
            def cite(m):
                return link('〔'+m[1]+'〕',self.url('references.md','ref-'+m[1])) if m[1] in self.targets else m[0]
            s=re.sub(r'(?<![\w.])\[(\d+[a-z]?)\]',cite,s)
            def page(m):
                p=int(m[2])
                if p not in b.flow_meta:
                    return m[0]
                return link(m[0],self.url(self.by_page[p],'p'+str(p)))
            if self.p>=study.start:
                s=re.sub(r'(?<!原文)(第 *)(\d+)(?:[–、]\d+)* *页',page,s)
        return s

    def row(self,row,solution):
        a,z = row[0],row[1:]
        self.counts[a]+=1
        if a==':':
            sec=z.split('　')[0]
            return anchor('s'+sec)+'\n\n## '+esc(z)
        if a in '>#' and self.current.startswith('papers/') and not solution:
            self.topic+=1
            return anchor('topic-'+str(self.topic))+'\n\n## '+esc(z)
        if a=='>':
            return '### '+esc(z)
        if a=='#':
            if solution:
                tag=z.split('　')[0]
                assert tag not in self.answers and tag in self.questions,tag
                self.answers[tag]=self.current
                return anchor('a'+tag)+'\n\n### '+esc(z)+'\n\n'+link('返回原题','#q'+tag)
            return ('#### ' if self.current.startswith('chapters/') else '### ')+esc(z)
        if a=='~':
            return '> '+self.text(z)
        if a=='$':
            return MATH+'\n'+z+'\n'+MATH
        if a=='=':
            return FENCE+'text\n'+z+'\n'+FENCE
        if a=='%':
            lang = ('bash' if re.match(r'(python |cd |mkdir |git |bash |roslaunch |source |[A-Z]+=|APP=|BIN=|CMD=)',z)
                    else 'python' if z.startswith(('from ','import ','def ','# scripts/')) else 'text')
            return FENCE+lang+'\n'+z.replace('|','\n')+'\n'+FENCE
        if a=='|':
            return matrix([[self.text(x.strip()) for x in r.split('|')] for r in z.split(';')])
        if a=='!':
            title,body=z.split('|',1)
            if title.startswith('手推 '):
                tag=title[3:].split('　')[0]
                assert tag not in self.questions
                self.questions[tag]=self.current
                return (anchor('q'+tag)+'\n\n> **'+esc(title.replace('手推 P','推算 P'))+'**\n>\n> '+
                        self.text(body)+'\n>\n> '+link('查看推导','#a'+tag))
            return '> **'+self.text(title)+'**\n>\n> '+self.text(body)
        if a=='&':
            title,url=z.split('|')
            if url[0].isdigit():
                url='https://arxiv.org/abs/'+url
            prefix=''
            m=re.match(r'\[(\d+[a-z]?)\]\s*',title)
            if m:
                prefix=anchor('ref-'+m[1])+'\n\n**〔'+m[1]+'〕** '
                title=title[m.end():]
            return prefix+link(esc(title),quote(url,safe=":/?#&=+%@-._~"))
        if a in '@^':
            if a=='@':
                k,_,desc=z.partition('|')
                label,cap=self.images[k]
                desc=desc or cap
            else:
                assert self.local
                ix,_,desc=z.split('|')
                k='ijcai-fig'+ix
                label='Hybrid Mesh-Gaussian 图 '+ix
                shutil.copyfile(b.folder/(k+'.png'),self.base/'assets'/(k+'.png'))
            label=label.replace('[','').replace(']','')
            return '!'+link(esc(label),self.url('assets/'+k+'.png'))+'\n\n'+self.text(desc)
        return self.text(row)

    def nav(self):
        seq=list(self.docs)
        i=seq.index(self.current)
        links=[link('教材目录',self.url('README.md'))]
        if i:
            prev=seq[i-1]
            links.insert(0,link('← '+self.docs[prev][0].split('　')[0],self.url(prev)))
        if i+1<len(seq):
            nxt=seq[i+1]
            links.append(link(self.docs[nxt][0].split('　')[0]+' →',self.url(nxt)))
        return '　·　'.join(links)

    def document(self,name):
        self.current=name
        title,body,keys=self.docs[name]
        self.p=body[0]
        out=['# '+title,self.nav(),self.page_label(f'对照 PDF 第 {body[0]}–{body[-1]} 页',body[0])+
             '　·　'+link('符号和文献',self.url('references.md','p256'))+'　·　'+link('公开数据',self.url('references.md','p264'))]
        if name.startswith('chapters/'):
            ch=b.flow_meta[self.p][0]
            toc=[link(t,'#s'+n) for n,t in self.sections.items() if n.startswith(str(ch)+'.')]
            toc.append(link(f'本章手推题解答（{sum(r.startswith("#") for p in keys for r in self.pages[p][1:])} 道）','#answers'))
            out+=['\n'.join('- '+s for s in toc)]
            related=[link(study.names[n][0].split('　')[0],self.url(self.papers[n])) for n in self.related[ch]]
            if related:
                out+=['**配套精讲**　'+' · '.join(related)]
            readings=sorted({b.reading_start+b.reading_links[p] for p in body if p in b.reading_links})
            if readings:
                out+=['**延伸阅读**　'+' · '.join(link(self.pages[p][0].split('|')[1],self.url(self.by_page[p],'p'+str(p))) for p in readings)]
        elif name.startswith('papers/'):
            n=study.meta[self.p][0]
            self.topic=0
            _,sub,ref,offset=study.names[n]
            read=b.reading_start+({11:36,12:42}.get(n,offset) if self.local else (20 if n==9 else offset))
            out+=[self.text(sub),link('回看 '+b.flow_meta[ref][2],self.url(self.by_page[ref],'p'+str(ref)))+
                  '　·　'+link(self.docs[self.by_page[read]][0],self.url(self.by_page[read],'p'+str(read)))+
                  '　·　'+link('推算题解答','#answers')]
            topics=[r[1:] for p in body for r in self.pages[p][1:] if r.startswith(('#','>'))]
            out+=['\n'.join('- '+link(esc(t),'#topic-'+str(i)) for i,t in enumerate(topics,1))]
        else:
            out+=['\n'.join('- '+link(self.pages[p][0].split('|')[1],'#p'+str(p)) for p in body)]
            if name.startswith('reading/'):
                n=int(Path(name).stem)
                out+=[b.reading_index[n-1][-1]]
                if 8<=n<=10:
                    out+=['非官方节译。原文链接、作者和节选范围见各节。译文按原作的 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可提供。']
                paired={1:[1,2,3],2:[4,5,6,7,10],3:[8,9],4:[8,12,13],5:[14,15,16,17,18],
                        6:[11,12],7:[9,19],8:[11],9:[4,5,6],10:[10,16],11:[11],12:[12],13:[12],14:[9]}
                out+=['**配套精讲**　'+' · '.join(link(study.names[i][0].split('　')[0],self.url(self.papers[i])) for i in paired[n])]
            if name=='references.md':
                out+=[link('配套实验程序与 Redwood 样例',self.url(b.ROOT/'output'/'pdf'))]
        for p in body+keys:
            self.p=p
            if keys and p==keys[0]:
                out+=[anchor('answers'),'## 参考答案',self.page_label(f'对照 PDF 第 {keys[0]}–{keys[-1]} 页',p)]
            head,*rows=self.pages[p]
            out.append(anchor('p'+str(p)))
            if p not in b.flow_meta and p not in study.meta and p not in keys:
                sec,t,desc=head.split('|')
                out+=['## '+esc(t)]
                if name.startswith('reading/'):
                    out+=[esc(sec.split(' / ')[1])]
                if desc:
                    out+=[self.text(desc)]
            out.extend(self.row(r,p in keys) for r in rows)
        out+=['---',link('返回开头','#top')+'　·　'+self.nav()]
        out.insert(0,anchor('top'))
        write(self.base/name,out)

    def index(self):
        self.current='README.md'
        out=['# 三维重建 · 从激光几何到混合训练',
             (link('A4 教材 PDF',self.pdfurl(1))+'　·　' if self.local else '')+'[导读与五帧实例](guide.md)　·　[符号与文献](references.md)　·　[实训数据](references.md#p264)',
             '每章独立成文。先读章首目录，做完手推题后点击「查看推导」，再从答案返回原题。数字页码对应按本目录排印的 PDF，文献编号链接到书末来源。',
             '随书命令从仓库根目录执行，单独给出工作目录的实验按文中说明运行。数学块可在 GitHub 或支持 LaTeX 的 Markdown 阅读器中查看。',
             '## 正文']
        header=['章节','小节','PDF 页码','手推题']
        lines=[header]
        for ch,path in self.chapters.items():
            title,body,keys=self.docs[path]
            lines.append([link(title,path),str(sum(n.startswith(str(ch)+'.') for n in self.sections)),
                          self.page_label(f'{body[0]}–{body[-1]}',body[0]),link(str(list(self.questions.values()).count(path)),path+'#answers')])
        out+=[matrix(lines),'## 论文精讲与实训']
        lines=[['精讲','对应正文','PDF 页码']]
        for n,path in self.papers.items():
            title,body,keys=self.docs[path]
            ref=study.names[n][2]
            lines.append([link(title,path),link(b.flow_meta[ref][2],self.by_page[ref]+'#p'+str(ref)),
                          self.page_label(f'{body[0]}–{body[-1]}',body[0])])
        out+=[matrix(lines),'## 论文对读与中文译文']
        lines=[['阅读材料','内容','PDF 页码']]
        for n,(start,end,t,sub) in enumerate(b.reading_index,1):
            lines.append([link(t,f'reading/{n:02}.md'),sub,f'{b.reading_start+start}–{b.reading_start+end}'])
        out+=[matrix(lines)]
        write(self.base/self.current,out)

    def build(self):
        if (self.base/'chapters'/'14-SLAM.md').exists():
            raise SystemExit('当前 Markdown 已分为 14 章。旧排版原稿只有 13 章，已停止覆盖。请直接编辑 Markdown。')
        self.images=build_figures(self.base/'assets',self.pages)
        for name in self.docs:
            self.document(name)
        assert self.questions==self.answers and len(self.questions)==189
        assert len(self.sections)==68
        self.index()
        print(self.base, len(self.docs)+1,'documents',len(self.questions),'exercises',
              {s:self.counts[s] for s in '@^|%$=&'},'refs',len(self.targets),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local',action='store_true',help='Use the additional translations in output/local.')
    Book(parser.parse_args().local).build()
