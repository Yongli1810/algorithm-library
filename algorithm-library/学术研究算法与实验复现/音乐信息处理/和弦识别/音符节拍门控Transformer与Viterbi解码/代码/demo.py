from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 notes=[(60,0,.125),(64,.0625,.1875),(67,0,.25)];interval=(0,.125)
 duration=[max(0,min(e,interval[1])-max(s,interval[0]))/(interval[1]-interval[0]) for _,s,e in notes]
 attention=softmax(np.log(duration));chroma=np.zeros(12)
 for (pitch,_,_),d in zip(notes,duration):chroma[pitch%12]+=d
 hnote=float(attention@np.array([1,2,3]));fused=.25*hnote+.75*1
 emissions=np.array([[.6,.4],[.45,.55],[.6,.4]]);transitions=np.array([[.9,.1],[.1,.9]])
 dp=np.log(emissions[0]);back=[]
 for t in range(1,3):
  score=dp[:,None]+np.log(transitions);parent=score.argmax(axis=0);dp=score.max(axis=0)+np.log(emissions[t]);back.append(parent)
 path=[int(dp.argmax())]
 for parent in back[::-1]:path.append(int(parent[path[-1]]))
 path=path[::-1]
 assert np.allclose(duration,[1,.5,1]) and np.allclose(attention,[.4,.2,.4]) and path==[0,0,0]
 return dict(notes=notes,interval=interval,duration=duration,chroma=chroma.tolist(),attention=attention.tolist(),note_feature=hnote,fusion_gate=.25,fused=fused,emissions=emissions.tolist(),transitions=transitions.tolist(),greedy=['C','G','C'],viterbi=['C' if i==0 else 'G' for i in path],merged_interval=[0,.375],label='C:maj/C')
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
