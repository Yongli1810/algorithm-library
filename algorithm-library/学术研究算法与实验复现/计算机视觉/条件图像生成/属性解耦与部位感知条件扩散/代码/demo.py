from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 mask=np.array([1,1,0]);prior=np.array([.1,1,1]);logits=np.where(mask,np.log(prior),-np.inf);attention=softmax(logits)
 value=np.array([2,4,99]);condition=float(attention@value)
 x0=1.;epsilon=.5;alpha_t=.64;alpha_s=.81;xt=math.sqrt(alpha_t)*x0+math.sqrt(1-alpha_t)*epsilon
 reconstructed=(xt-math.sqrt(1-alpha_t)*epsilon)/math.sqrt(alpha_t)
 xs=math.sqrt(alpha_s)*reconstructed+math.sqrt(1-alpha_s)*epsilon
 assert abs(reconstructed-x0)<1e-12 and attention[2]==0
 return dict(fields=['共享发色','眼镜类型','眼镜颜色'],mask=mask.tolist(),spatial_prior=prior.tolist(),attention=attention.tolist(),values=value.tolist(),condition=condition,glasses_type=11,edit={'target':'发色','before':1,'after':2,'same_noise':True},x0=x0,epsilon=epsilon,alpha_t=alpha_t,alpha_s=alpha_s,xt=xt,reconstructed=reconstructed,next_state=xs)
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
