"""Render the numeric arrays measured by the Redwood exercises as vector cell plots."""
from functools import lru_cache
from pathlib import Path
import json

@lru_cache(None)
def measurements():
    return json.loads(Path(__file__).with_name("regions.json").read_text(encoding='utf8'))

series={
    'lab_grid':[('depth','实测深度'),('v0','5 / 20'),('v2','10 / 40'),('v4','20 / 40')],
    'lab_gate':[('depth','实测深度'),('v5','至少 1 帧'),('v6','至少 2 帧'),('v8','至少 4 帧')],
    'lab_disc':[('depth','实测深度'),('dense-plane','密盘过半'),('dense-mean','密盘期望'),('wide-plane','宽盘过半')],
    'lab_pair':[('coarse-plane','稀疏过半'),('coarse-mean','稀疏期望'),('wide-plane','宽盘过半'),('wide-mean','宽盘期望')],
    'lab_render':[('obs','第 2 帧观测'),('48-bare-0','仅网格'),('48-fixed-0','固定前景'),('48-joint-0','联合更新')],
    'lab_error':[('48-bare-0e','仅网格'),('48-fixed-0e','固定前景'),('48-joint-0e','联合更新'),('48-joint-12e','错位 12 mm')],
    'lab_scale':[('24-joint-0e','24 × 24'),('48-joint-0e','48 × 48'),('96-joint-0e','96 × 96'),('48-joint-0t','透射率 T')],
}

def color(key,v):
    if v<0:return '#D0D7DF'
    if key=='depth':
        return '#16374C' if v<1800 else '#97C4C1'
    if key[0].isdigit() and key.endswith('e'):
        return ['#143551','#15827F','#FFBE59','#BF4629'][int(v>3)+int(v>10)+int(v>20)]
    if key[0].isdigit() or key=='obs':
        return '#'+('%02x'%v)*3
    return ['#163650','#047F75','#FFC363','#C94C2D'][int(v>5)+int(v>20)+int(v>100)]

def panels(b,name,u,v):
    for i,(key,label) in enumerate(series[name]):
        data=measurements()[key]
        assert len(data)==46*34
        x=u+3+i*120
        for row in range(34):
            lo=0
            while lo<46:
                col=color(key,data[row*46+lo])
                end=lo+1
                while end<46 and color(key,data[row*46+end])==col:end+=1
                b.rect(x+2.4*lo,v+2.4*row,2.4*(end-lo)+.08,2.48,col)
                lo=end
        b.txt(x+55,v+100,label,10,'B',b.navy,'m',111)
