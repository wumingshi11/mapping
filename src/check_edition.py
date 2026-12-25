from pathlib import Path
import json, re, sys
from pypdf import PdfReader
root=Path('tmp/pdfs')
m={int(i):v for i,v in json.loads((root/'locations.json').read_text()).items()}
for which in (['pdf','local'] if '--local' in sys.argv else ['pdf']):
 f=Path('output',which,'三维重建与混合建图.pdf')
 d=PdfReader(f)
 pages=[p.extract_text() for p in d.pages]
 assert len(pages)==len(d.pages),(len(pages),len(d.pages))
 print(which,len(pages),[(i,m[i]) for i in [5,13,25,35,44,53,61,71,86,99,109,130,148,169]])
 ids={p.indirect_reference.idnum:i for i,p in enumerate(d.pages,1)}
 targets={}
 for i,p in enumerate(d.pages,1):
  targets[i]=[]
  for link in p.get('/Annots',[]):
   dest=link.get_object().get('/Dest')
   if dest:targets[i].append(ids[dest[0].idnum])
 guide=m[169]+9
 start=next(i for i,p in enumerate(pages,1) if i>guide and '点击下方各行进入专题' in p)
 answer=start+(60 if which=='local' else 36)
 for i in range(5,m[169]):
  assert 2 in targets[i],i
  assert len(pages[i-1].replace(' ',''))>115,(i,pages[i-1])
  assert '192.168.80.' not in pages[i-1]
  for match in re.findall(r'解答\s*/\s*(\d+)',pages[i-1]):
   assert int(match) in targets[i] and i in targets[int(match)],(i,match,targets[i],targets[int(match)])
 q=sum(sum(k>=answer for k in targets[i]) for i in range(5,m[169]))
 a=sum(sum(5<=k<m[169] for k in targets[i]) for i in range(answer,answer+30))
 print('q/a',q,a,'appendix',start,'answers',answer,'sections',sum(1 for x in d.outline if type(x)==list for y in x if hasattr(y,'title') and re.match(r'^\d+\.',y.title)))
 assert a==q==111,(a,q)
 sections=[y for x in d.outline if type(x)==list for y in x if hasattr(y,'title') and re.match(r'^\d+\.',y.title)]
 assert len(sections)==68
 for x in sections:
  t=d.get_destination_page_number(x)
  assert ''.join(x.title.split()) in ''.join(pages[t].split()),(x.title,t)
 print('verified all',len(sections),'section destinations')
 for ref in [5,13,25,35,44,53,61,71,86,99,109,130,148,169]:assert m[ref] in targets[2]
 for i,p in enumerate(pages,1):
  if i>=5:assert re.search(r'\b0?'+str(i)+r'\s*$',p,re.M),i
  assert '192.168.80.' not in p and '\ufffd' not in p
 (root/(which+'-full.txt')).write_text('\f'.join(pages),encoding='utf8')
 qs={};ans={}
 for j,t in enumerate(pages,1):
  if 5<=j<m[169]:
   for tag in re.findall(r'手推\s*(\d+\.\d+)',t):
    assert tag not in qs
    qs[tag]=j
  if answer<=j<answer+30:
   for tag,back in re.findall(r'\n(\d+\.\d+)　[^\n]+\n回到第\s*(\d+)\s*页',t):
    assert tag not in ans
    ans[tag]=j
    assert qs[tag]==int(back) and j in targets[qs[tag]] and qs[tag] in targets[j],(tag,j,back)
 assert len(qs)==111 and qs.keys()==ans.keys(),(qs.keys()-ans.keys())
 print('verified question numbering and individual links',len(ans))
 assert guide in targets[2] and start in targets[2] and answer in targets[2]
 tags={};sol={};expected=set()
 units=sorted(Path('src/papers').glob('[0-9][0-9]-*.txt'))
 def flat(x):return re.sub(r'\s','',x)
 for n,file in enumerate(units,1):
  parts=file.read_text(encoding='utf8').split('\n%%\n')
  title,_,anchor,offset=parts[0].splitlines()[0].split('|')
  p,= [i for i in targets[guide] if guide<i<start and flat(title) in flat(pages[i-1])]
  assert p in targets[int(anchor)],(title,p,anchor)
  assert int(anchor) in targets[guide] and int(anchor) in targets[p]
  for k in range(1,len(parts)):expected.add(f'P{n:02d}.{k}')
 for i in range(guide+1,start):
  assert guide in targets[i] and any(start<x<answer for x in targets[i]),i
  for tag in re.findall(r'推算\s*(P\d+\.\d+)',pages[i-1]):
   assert tag not in tags
   tags[tag]=i
 for i in range(answer+30,len(pages)+1):
  assert guide in targets[i]
  for tag in re.findall(r'P\d+\.\d+',pages[i-1]):
   assert tag not in sol
   sol[tag]=i
 assert tags.keys()==sol.keys()==expected,(expected-tags.keys(),expected-sol.keys())
 for t,i in tags.items():
  assert sol[t] in targets[i] and i in targets[sol[t]],(t,i,sol[t])
 print('PASS',len(units),'paper workshops',len(tags),'problems',guide,start,answer,answer+30)
 if which=='pdf':public=len(pages)
 else:assert len(pages)==public+24
 assert all(abs(float(p.mediabox.width)-595.28)<.1 and abs(float(p.mediabox.height)-841.89)<.1 for p in d.pages)
 nlinks=0
 for i in range(start,answer):
  assert not re.search(r'\n回到第\s*\d+\s*页',pages[i-1])
  for v in re.findall(r'正文\s*/\s*(\d+)',pages[i-1]):
   assert int(v) in targets[i] and 5<=int(v)<256
   nlinks+=1

  if i>start:assert start in targets[i],i
 print('PASS paper links',nlinks,'A4 pages',len(pages))
