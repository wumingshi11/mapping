"""Check both the Markdown source and the links parsed by markdown-it."""
import re
import argparse
from collections import Counter
from pathlib import Path
from urllib.parse import unquote
from markdown_it import MarkdownIt
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]


def check(local):
    base=ROOT/('output/local/markdown' if local else 'output/markdown')
    files=sorted(base.rglob('*.md'))
    md=MarkdownIt('commonmark').enable('table')
    ids={}
    links=[]
    totals=Counter()
    assert len(list((base/'chapters').glob('*.md')))==13
    assert len(list((base/'papers').glob('*.md')))==19
    for path in files:
        s=path.read_text(encoding='utf8')
        assert '192.168.80.' not in s and '\ufffd' not in s
        if not local:
            assert 'output/local' not in s and 'ijcai-fig' not in s
        if path.parent.name in ('papers','chapters'):
            body=s.split('## 参考答案')[0]
            titles=re.findall(r'^## (.+)',body,re.M)
            entries=re.findall(r'^- \[(.+?)\]\(#(?:topic-|s)[\d.]+\)',body,re.M)
            assert titles==entries and entries,(path,entries,titles)
        labels=re.findall(r'<a id="([^"]+)"></a>',s)
        ids[path]=set(labels)
        assert len(labels)==len(ids[path]),path
        for kind in ['a','q','s','ref-']:
            totals[kind]+=sum(bool(re.match(kind+r'P?\d',v)) for v in labels)
        formulas=re.findall(r'^\$\$\n([^\n]+)\n\$\$$',s,re.M)
        assert 2*len(formulas)==s.count('$$')
        totals['latex']+=len(formulas)
        # Math rendering is handled by the Markdown viewer's math extension.
        tokens=md.parse(re.sub(r'^\$\$\n([^\n]+)\n\$\$$','\nMATH\n',s,flags=re.M))
        assert sum(t.type=='heading_open' and t.tag=='h1' for t in tokens)==1
        for t in tokens:
            if t.type=='table_open':
                totals['tables']+=1
                start,end=t.map
                assert len(set(l.count('|') for l in s.splitlines()[start:end]))==1,path
            if t.type=='fence':
                totals['blocks']+=1
            for x in t.children or []:
                if x.type=='image':
                    totals['images']+=1
                    links.append((path,x.attrGet('src')))
                if x.type=='link_open':
                    links.append((path,x.attrGet('href')))
                if x.type=='text':
                    assert '](' not in x.content,(path,x.content)
        for tag in labels:
            if re.fullmatch(r'aP?\d+\.\d+',tag):
                assert ('q'+tag[1:]) in labels and f'](#{tag})' in s and f'](#q{tag[1:]})' in s
    for path,dest in links:
        if dest.startswith(('http://','https://')):
            totals['web']+=1
            continue
        fn,sep,fragment=unquote(dest).partition('#')
        target=(path.parent/fn).resolve() if fn else path
        assert target.exists(),(path,dest)
        if target.suffix=='.png':
            with Image.open(target) as im:
                im.verify()
        if fragment and target.suffix=='.md':
            assert fragment in ids[target],(path,dest)
        if not local:
            assert ROOT/'output'/'local' not in target.parents
        totals['links']+=1
    print(base, len(files),totals)
    assert totals['q']==totals['a']==189 and totals['s']==68
    assert totals['images']==(89 if local else 84)
    assert totals['tables']==(274 if local else 261)
    # Chapter 1 now sets the ray conversion as a LaTeX equation.
    assert (totals['latex'], totals['blocks'])==((327,214) if local else (320,190))
    assert set(ids)-{base/'README.md'}<={ (p.parent/unquote(dest).split('#')[0]).resolve()
        for p,dest in links if p==base/'README.md' and not dest.startswith('http') }


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local',action='store_true')
    check(parser.parse_args().local)
