from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 probability=[.95,.90,.85,.80,.65,.55,.40,.30,.20,.10];ids=list(range(1,11));truth=[1,1,1,0,1,0,0,1,0,0]
 low=[i for i,p in zip(ids,probability) if p<.5];medium=[i for i,p in zip(ids,probability) if .5<=p<.8];high=[i for i,p in zip(ids,probability) if p>=.8]
 total=math.floor(.5*len(ids)+.5);audit=min(math.floor(.1*total+.5),len(low));nh=min(len(high),total-audit);nm=min(len(medium),total-audit-nh)
 nlow=total-nh-nm;selected=high[:nh]+medium[:nm]+random.Random(61).sample(low,nlow)
 detected=sum(truth[i-1] for i in selected);recall=detected/sum(truth)
 assert total==5 and audit==1 and len(set(selected))==total
 return dict(ids=ids,probability=probability,truth=truth,low=low,medium=medium,high=high,quota=total,reserved_low=audit,layer_quotas=[nh,nm,nlow],selected=selected,detected=detected,total_defects=sum(truth),coverage=total/len(ids),recall=recall,pressure=[2,4,6,4],dt=.005,rectangle_integral=.005*sum([2,4,6,4]))
def self_check():
    result=compute_core()
    def finite(x):
        if isinstance(x,float):assert math.isfinite(x)
        elif isinstance(x,dict):
            for v in x.values():finite(v)
        elif isinstance(x,(list,tuple)):
            for v in x:finite(v)
    finite(result)
    return {"result":"PASS","scope":"deterministic synthetic mechanism; no model training"}
def main():
    out=Path(__file__).resolve().parent/'outputs';out.mkdir(exist_ok=True)
    result=compute_core();check=self_check()
    (out/'demo_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    (out/'demo_check.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(check,ensure_ascii=False))
if __name__=='__main__':main()
