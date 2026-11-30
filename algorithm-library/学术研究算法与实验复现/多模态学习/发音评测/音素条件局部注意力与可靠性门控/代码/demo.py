from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 beta=(.04-.0325)/(.0425-.0325);interpolated=(1-beta)*1+beta*3
 valid=np.array([0,1,0],bool);alpha=softmax(np.where(valid,[0,0,0],-np.inf));branches=np.array([[1,0],[0,2],[1,1]]);pre_ln=alpha@branches;fused=(pre_ln-pre_ln.mean())/np.sqrt(pre_ln.var()+1e-5)
 time=np.array([0,.04,.08,.12,.16]);prob=np.array([.1,.8,.9,.2,.1]);active=np.flatnonzero(prob>=.5);initial=[(time[active[0]-1]+time[active[0]])/2,(time[active[-1]]+time[active[-1]+1])/2];event=[max(initial[0],.03),min(initial[1],.09)]
 scores=[100/(1+math.exp(-1)),100/(1+math.exp(-.5))]
 assert abs(interpolated-2.5)<1e-12 and np.allclose(event,[.03,.09]) and np.allclose(alpha,[0,1,0])
 return dict(video_query=.04,audio_neighbors=[.0325,.0425],audio_values=[1,3],beta=beta,interpolated_audio=interpolated,branch_validity=valid.astype(int).tolist(),alpha=alpha.tolist(),pre_layernorm=pre_ln.tolist(),fused=fused.tolist(),time=time.tolist(),deviation_probability=prob.tolist(),initial_event=initial,event=event,event_type='非插入偏差',scores=scores)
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
