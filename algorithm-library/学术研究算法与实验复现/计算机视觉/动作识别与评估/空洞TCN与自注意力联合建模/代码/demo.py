from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 t=np.array([0,.5,1]);raw=np.array([0,np.nan,4]);repaired=np.interp(t,t[np.isfinite(raw)],raw[np.isfinite(raw)])
 normalized=repaired/2;velocity=np.r_[0,np.diff(normalized)/np.diff(t)]
 deviation=np.array([1,2,3,4,5.]);upper=np.repeat(10.,5);norm=np.minimum(deviation/upper,1);weights=np.repeat(.2,5)
 score=100*(1-weights@norm);contributions=100*weights*norm
 assert np.allclose(repaired,[0,2,4]) and np.allclose(velocity,[0,2,2]) and abs(score-70)<1e-10
 return dict(time=t.tolist(),raw=[0,None,4],repaired=repaired.tolist(),normalized=normalized.tolist(),velocity=velocity.tolist(),deviation=deviation.tolist(),upper=upper.tolist(),normalized_deviation=norm.tolist(),weights=weights.tolist(),deduction=contributions.tolist(),score=score,main_deviation='落地稳定性')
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
