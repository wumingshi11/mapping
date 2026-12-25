"""Store the evaluated regions as a compact, reproducible numeric figure source."""
import numpy as np
from pathlib import Path
import json,sys
ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "output/pdf"
cache = ROOT / "tmp/pdfs"
sys.path.insert(0,str(LAB))
from atlas_lab import read,make_model,fit,sample,evaluate,TEST
def field(x,unit=1000.):
    return np.rint(np.nan_to_num(x,nan=-1.)*unit).astype(int).tolist()
d=np.load(cache/'discs.npz')
v=np.load(cache/'volumes.npz')
gt=v['gt']
assert np.array_equal(gt,d['gt'])
out={'depth':field(gt)}
for i in (0,2,4,5,6,8):
    out['v'+str(i)]=field(abs(v['pred'][i]-gt))
for k in ['dense-plane','dense-mean','coarse-plane','coarse-mean','wide-plane','wide-mean']:
    out[k]=field(abs(d[k]-gt))
D,I,T=read(LAB/'SampleRedwoodRGBDImages.zip')
model=make_model(D,I,T)
for size,mode,offset in [(48,'bare',0.),(48,'fixed',0.),(48,'joint',0.),(48,'joint',.012),(24,'joint',0.),(96,'joint',0.)]:
    _,_,b,h=fit(model,I,size,mode,offset)[-1]
    p=sample(model,TEST,size)
    if mode=='bare':p[3].fill(0)
    pred,tr=evaluate(p,b,h)
    gtcolor=I[TEST,p[6],p[5]]
    key=f"{size}-{mode}-{int(offset*1000)}"
    out[key]=field(pred,255.)
    out[key+'e']=field(abs(pred-gtcolor),255.)
    out[key+'t']=field(tr,255.)
out['obs']=field(gtcolor,255.)
(ROOT/'src/regions.json').write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf8',newline='\n')
