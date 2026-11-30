from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 visual_on=np.array([.1,.5]);visual_off=np.array([.2,.65]);audio_on=np.array([.14,.58]);audio_off=np.array([.26,.76]);syllable=np.array([.4,.4]);weights=np.array([.9,.6])
 delta=audio_on-visual_on;ratio=(audio_off-audio_on)/(visual_off-visual_on);logratio=np.log(ratio);gap=(np.diff(audio_on)-np.diff(visual_on))/syllable[1:]
 normalized=delta/syllable;pooled=float(weights@np.array([1,3])/weights.sum());candidate=(normalized<.05)|(normalized>.15);candidate &= weights>=.5
 score=1+4/(1+np.exp(-np.array([0,math.log(3),math.log(1.5),.5])))
 assert np.allclose(normalized,[.1,.2]) and np.allclose(ratio,[1.2,1.2]) and candidate.tolist()==[False,True]
 return dict(visual_on=visual_on.tolist(),visual_off=visual_off.tolist(),audio_on=audio_on.tolist(),audio_off=audio_off.tolist(),syllable_duration=syllable.tolist(),delta_ms=(delta*1000).tolist(),normalized_delta=normalized.tolist(),duration_ratio=ratio.tolist(),log_duration_ratio=logratio.tolist(),normalized_gap=[None,float(gap[0])],joint_weight=weights.tolist(),relation_values=[1,3],pooled=pooled,scores=score.tolist(),reference_interval=[.05,.15],candidate=candidate.tolist())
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
