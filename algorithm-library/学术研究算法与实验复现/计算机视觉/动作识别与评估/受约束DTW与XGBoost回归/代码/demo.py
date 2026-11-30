from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 sequence=np.array([0,1,2.]);reference=np.array([0,0,1,2.]);cost=(sequence[:,None]-reference[None,:])**2
 dp=np.full((3,4),np.inf);dp[0,0]=cost[0,0];parents={}
 rho=max(.3,1/(len(sequence)-1),1/(len(reference)-1))
 for i in range(3):
  for j in range(4):
   if i==0 and j==0:continue
   if abs(i/2-j/3)>rho:continue
   choices=[(dp[a,b],a,b) for a,b in [(i-1,j-1),(i-1,j),(i,j-1)] if a>=0 and b>=0]
   value,a,b=min(choices);dp[i,j]=cost[i,j]+value;parents[i,j]=(a,b)
 path=[(2,3)]
 while path[-1]!=(0,0):path.append(parents[path[-1]])
 path=path[::-1];aligned=[float(np.mean([sequence[i] for i,j in path if j==u])) for u in range(4)]
 contributions=[.6,-.2,.4];raw=6+sum(contributions);score=min(10,max(0,raw));display_ref=6.5;display_offset=6-display_ref
 assert np.allclose(aligned,reference) and abs(score-6.8)<1e-12
 return dict(sequence=sequence.tolist(),reference=reference.tolist(),cost=cost.tolist(),accumulated=[[None if not math.isfinite(v) else v for v in row] for row in dp.tolist()],path=path,aligned=aligned,original_time=[0,.5,1],original_velocity=[2,2],base=6,contributions=contributions,raw=raw,score=score,display_reference=display_ref,display_baseline_offset=display_offset)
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
