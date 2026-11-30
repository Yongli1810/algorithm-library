from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 duration=5;words=10;pause_duration=1;pause_count=2;latency=.5;overlap=0
 timing=[duration,60*words/duration,pause_duration/duration,60*pause_count/duration,latency,overlap/duration]
 probabilities=np.array([.9,.8,.4,.1]);score=float(1+probabilities.sum());target=np.clip(3.5-np.arange(1,5),0,1)
 counts=np.array([4,1]);base=np.minimum(3,np.sqrt(5/(2*counts)));weights=base/(counts@base/5)
 assert abs(score-3.2)<1e-12 and np.allclose(target,[1,1,.5,0]) and abs(counts@weights/5-1)<1e-12
 return dict(timing=timing,timing_units=['秒','词/分钟','比例','次/分钟','秒','比例'],probabilities=probabilities.tolist(),fluency=score,soft_target=target.tolist(),group_counts=counts.tolist(),group_weights=weights.tolist(),six_scores=[3.4,3.2,3.0,3.6,3.1,3.5],holistic=3.5,roles=['考官','学习者'],learner_turn=[2.5,7.5])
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
