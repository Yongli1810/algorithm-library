from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 persons=np.array([[0,0,100,200],[80,0,180,200]],float);equipment=np.array([30,10,50,30.])
 geometry=[]
 for p in persons:
  wh=p[2:]-p[:2];center=(p[2:]+p[:2])/2;ec=(equipment[2:]+equipment[:2])/2;ewh=equipment[2:]-equipment[:2]
  inter=np.prod(np.maximum(0,np.minimum(p[2:],equipment[2:])-np.maximum(p[:2],equipment[:2])))
  distance=np.linalg.norm((ec-center)/wh);contain=inter/np.prod(ewh);iou=inter/(np.prod(wh)+np.prod(ewh)-inter)
  geometry.append(dict(distance=float(distance),containment=float(contain),iou=float(iou),candidate=bool(distance<=.6 and contain>=.5)))
 alpha=np.array([.2,.3,.5]);gate=np.array([1,.5,.25]);features=np.array([2,4,8]);fused=float(np.sum(alpha*gate*features))
 assert [g['candidate'] for g in geometry]==[True,False] and abs(fused-2)<1e-12
 return dict(persons=persons.tolist(),equipment=equipment.tolist(),geometry=geometry,alpha=alpha.tolist(),gate=gate.tolist(),features=features.tolist(),preprojection_fusion=fused,relation_probabilities=[.85,.05,.10],relation='人员1—安全帽')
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
