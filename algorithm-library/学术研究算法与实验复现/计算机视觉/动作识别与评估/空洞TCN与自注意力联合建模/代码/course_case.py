"""Check the numeric classroom comparisons independently of the renderer."""
from pathlib import Path
from itertools import product
import math,json,shutil
R=Path(__file__).resolve().parent

def close(a,b):assert math.isclose(a,b,abs_tol=1e-9),(a,b)
def cases(ident,cfg):
 ch=cfg['chapters'][10];vs=ch['visuals']
 if ident=='002':
  speeds=[]
  for s in vs[0]['series']:
   speeds.append([(b-a)/(tb-ta) for a,b,ta,tb in zip(s['y'],s['y'][1:],s['x'],s['x'][1:])])
  assert speeds==[[2,2],[4,4]]
  assert vs[1]['values']==[2,4]
  return dict(speed=speeds,property='same positions do not imply same time derivatives')
 if ident=='003':
  results=[]
  for v in vs[:2]:
   a,b,c,d=v['equipment'];area=(c-a)*(d-b);qs=[]
   for x,y,z,w in v['persons']:qs.append(max(0,min(c,z)-max(a,x))*max(0,min(d,w)-max(b,y))/area)
   results.append(qs);assert qs.index(max(qs))==v['selected']
  assert results==vs[2]['values']==[[1,0],[0,1]]
  return dict(containment=results,property='geometry candidates change with equipment coordinates')
 if ident=='004':
  a,b=vs[0]['values'];weights=[1/11,10/11,0];u=sum(x*w for x,w in zip(a,weights));v=sum(x*w for x,w in zip(b,weights))
  close(u,v);close(u,42/11)
  return dict(condition_outputs=[u,v],invalid_weight=0,property='masked field cannot alter condition value')
 if ident=='005':
  ps=vs[0]['values'];assert all(all(a>=b for a,b in zip(p,p[1:])) for p in ps)
  scores=[1+sum(p) for p in ps]
  for x,y in zip(scores,vs[1]['values']):close(x,y)
  return dict(scores=scores,property='tail probability difference adds to continuous ordinal score')
 if ident=='006':
  a,b=[x['times'] for x in vs[0]['rows']];assert a==[40,52.5,82.5] and b==[40,92.5,122.5]
  lags=[x[1]-x[0] for x in [a,b]];dur=[x[2]-x[1] for x in [a,b]]
  assert lags==[12.5,52.5] and dur==[30,30]
  return dict(lags_ms=lags,onset_intervals_ms=dur,property='audio shift changes visual lag but preserves internal audio interval')
 if ident=='007':
  samples=vs[0]['samples'];active=vs[0]['active'];lo=(samples[0]+active[0])/2;hi=(active[-1]+samples[3])/2
  assert [lo,hi]==vs[1]['event']==[20,100]
  clipped=[max(lo,vs[0]['unit'][0]),min(hi,vs[0]['unit'][1])];assert clipped==vs[2]['event']==[30,90]
  return dict(midpoint_interval=[lo,hi],clipped_interval=clipped,property='unit constraints affect boundaries after activity grouping')
 if ident=='008':
  truth=[1,1,1,0,1,0,0,1,0,0];selected=vs[0]['values'];found=[sum(truth[i-1] for i in ids) for ids in selected]
  assert all(len(set(ids))==5 for ids in selected) and found==[4,3] and sum(truth)==5
  assert vs[1]['values']==[[4,5,0],[3,5,1]]
  return dict(coverage=[.5,.5],recall=[x/sum(truth) for x in found],low_risk_audit=[0,1],property='same budget can yield different detection and audit coverage')
 if ident=='009':
  p=vs[0]['values'];transition=vs[1]['values'];paths=[]
  for path in product(range(2),repeat=3):
   value=math.log(.5)+sum(math.log(p[i][s]) for i,s in enumerate(path))+sum(math.log(transition[a][b]) for a,b in zip(path,path[1:]))
   paths.append((value,path))
  best=max(paths)[1];greedy=[max(range(2),key=lambda k:row[k]) for row in p]
  assert best==(0,0,0) and greedy==[0,1,0]
  return dict(greedy=greedy,viterbi=best,merged_interval=[0,.375],property='optimal sequence need not equal pointwise maxima')
 if ident=='010':
  totals=[]
  for row in vs[0]['values']:
   total=sum(row[:-1]);close(total,row[-1]);totals.append(total)
  for total in totals:close(total,6.8)
  return dict(raw_scores=totals,property='equal predictions do not imply equal signed contributions')
 if ident=='011':
  values=[a/b for a,b in vs[0]['values']]
  for a,b in zip(values,vs[1]['values']):close(a,b)
  close(values[0],.1);close(values[1],.05)
  return dict(normalized_lags=values,absolute_lag=.04,property='same absolute lag differs relative to syllable duration')
 raise KeyError(ident)

def main():
 cfg=json.loads((R/'algorithm.json').read_text('utf8'))
 print(json.dumps(cases(cfg['course_case']['id'],cfg),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
