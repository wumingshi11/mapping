"""Use the Markdown edition for print content, with existing print layout and index metadata."""
from html import unescape
from pathlib import Path
import re
from urllib.parse import unquote


def plain(s):
    s = re.sub(r'\[〔(\d+[a-z]?)〕\]\([^)]+\)',r'[\1]',s)
    s = re.sub(r'\[(第 *\d+(?:[–、]\d+)* *页)\]\([^)]+\)',r'\1',s)
    return unescape(s.replace(r'\*','*').replace(r'\~','~'))


def decode(blocks, original):
    # The template specifies print style, figure dimensions and code vs. pseudocode.
    typ = original[0]
    item = next(blocks)
    if typ in ':>#':
        assert item.startswith('##'),item
        return typ+plain(item.lstrip('# '))
    if typ=='$':
        assert item.startswith('$$\n') and item.endswith('\n$$'),item
        return '$'+item[3:-3]
    if typ in '%=':
        assert item.startswith(chr(96)*3),item
        return typ+'|'.join(item.splitlines()[1:-1])
    if typ=='|':
        lines=item.splitlines()
        assert lines[1].startswith('| ---'),item
        return '|'+ ';'.join('|'.join(plain(c.strip()) for c in l[1:-1].split('|')) for l in [lines[0]]+lines[2:])
    if typ=='!':
        title,content = item.split('\n>\n')[:2]
        assert title.startswith('> **') and title.endswith('**'),title
        return '!'+plain(title[4:-2]).replace('推算 P','手推 P')+'|'+plain(content[2:])
    if typ=='~':
        assert item.startswith('> '),item
        return '~'+plain(item[2:])
    if typ in '@^':
        key=Path(item.rsplit('](',1)[1][:-1]).stem
        cap=plain(next(blocks))
        if typ=='^':
            assert key=='ijcai-fig'+original[1:].split('|')[0]
            return original.rsplit('|',1)[0]+'|'+cap
        if '|' not in original:
            assert key==original[1:]
            return '@'+key
        return '@'+key+'|'+cap
    if typ=='&':
        m=re.fullmatch(r'(?:\*\*〔(\d+[a-z]?)〕\*\* )?\[(.*)\]\((.*)\)',item)
        assert m,item
        url=unquote(m[3])
        if original.split('|')[-1][0].isdigit():
            url=url.removeprefix('https://arxiv.org/abs/')
        return '&'+('['+m[1]+'] ' if m[1] else '')+plain(m[2])+'|'+url
    return plain(item)


def apply(b, pages):
    base=(b.folder if b.local_reader else b.ROOT/'output')/'markdown'
    seen=set()
    total=0
    for file in sorted(base.rglob('*.md')):
        doc=file.read_text(encoding='utf8')
        if file.name=='README.md':
            continue
        parts=re.split(r'^<a id="p(\d+)"></a>$',doc,flags=re.M)
        for i in range(1,len(parts),2):
            p=int(parts[i])
            assert p not in seen,p
            seen.add(p)
            section=parts[i+1].split('<a id="answers">')[0].split('\n---\n')[0]
            blocks=iter(z for z in re.split(r'\n\n+',section.strip()) if not z.startswith(('<a id=', '[返回原题]')))
            head,*template=pages[p-3]
            if p not in b.flow_meta and p not in b.study.meta and not head.startswith('参考答案'):
                sec,title,desc=head.split('|')
                title=plain(next(blocks).removeprefix('## '))
                if file.parent.name=='reading':
                    next(blocks)
                if desc:
                    desc=plain(next(blocks))
                head='|'.join((sec,title,desc))
            rows=[]
            for old in template:
                try:
                    row=decode(blocks,old)
                except Exception as e:
                    raise ValueError((file,p,old)) from e
                rows.append(row)
            assert not list(blocks),(file,p)
            pages[p-3]=[head]+rows
            total+=len(rows)
    assert seen==set(range(3,len(pages)+3))-{b.study.start,b.reading_start}
    print('Markdown',len(seen),'content pages',total,'blocks read')
