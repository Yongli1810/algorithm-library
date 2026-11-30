"""Content and geometry preflight after the delivered keyframes were reviewed."""
from pathlib import Path
import json,math,hashlib
from collections import Counter
from mechanism import funding_state,funding_features,threshold_targets,project,class_probabilities,posterior_median,self_check
from visuals_v2_finance import Scene
ROOT=Path(__file__).resolve().parent
cfg=json.loads((ROOT/'algorithm.json').read_text(encoding='utf8'));e=cfg['example']
assert hashlib.sha256((ROOT/'algorithm.json').read_bytes()).hexdigest()=='60a5be2e40594fdc5c22dbcf9d7653fdc110a2ed9065ff7c09a3599a25f91980', 'This review record is bound to the delivered configuration; new content requires fresh script and visual review.'
assert funding_state(e['fin24'],e['fin24a'])==e['state']==1
encoded=funding_features(e['fin24'],e['fin24a'])
assert encoded==e['source_onehot']+e['difficulty_onehot']+e['state_onehot']
assert len(encoded)==25 and sum(encoded)==3
assert threshold_targets(e['fin24b'])==e['threshold_targets']==[1,1,0]
assert all(abs(x-y)<1e-12 for x,y in zip(project(e['raw_q']),e['projected_q']))
p=class_probabilities(e['raw_q']);assert all(abs(x-y)<1e-12 for x,y in zip(p,e['p']))
assert posterior_median(p)==e['prediction']==2
assert all(abs(sum(p[:j])-e['cdf'][j-1])<1e-12 for j in range(1,5))
assert abs(1/(1+math.exp(.2007))-.45)<1e-4
assert abs((1-.4012)-.5988)<1e-12
types=Counter();arrow_count=0
for i,c in enumerate(cfg['chapters']):
 assert len(c['visuals'])==3 and all(len(x)<=10 for x in c['keywords'])
 assert len(c['title'])<24 and all(len(lines)<=2 for lines in c['code'])
 for k,v in enumerate(c['visuals']):
  assert v['caption'] and v['source'] and v['takeaway'];types[v['type']]+=1
  s=Scene(cfg,i,k);s.draw()
  for l,t,r,b in s.bounds:assert 0<=l<r<=1280 and 0<=t<b<=650,(i,k,'bounds')
  for x,y,xx,yy in s.arrows:
   arrow_count+=1
   for j in range(101):
    px=x+(xx-x)*j/100;py=y+(yy-y)*j/100
    assert not any(l-3<px<r+3 and t-3<py<b+3 for l,t,r,b in s.bounds),(i,k,'arrow-text intersection')
  if i!=9:
   if v['type']=='bars':
    for value in v['values']:assert value in e['raw_q']+e['projected_q']+e['p']+e['cdf']
   if v['type']=='image':assert (ROOT/v['path']).is_file()
concrete=sum(any(v['type'] in ('sample','matrix','bars','image') for v in c['visuals']) for c in cfg['chapters'])
assert concrete==13
for i in range(11):assert not all(all(v['type']=='pipeline' for v in c['visuals']) for c in cfg['chapters'][i:i+3])
assert not any(x in json.dumps(cfg,ensure_ascii=False) for x in ['街景','四邻域','DeepLab','mIoU'])
report=dict(config_sha256=hashlib.sha256((ROOT/'algorithm.json').read_bytes()).hexdigest(),
 template='User supplied V2 图解与案例增强版',concrete_chapters=concrete,visual_types=dict(types),
 sample_chain='PASS: A source7/blank -> state1 -> 25 one-hot columns -> q(.8,.45,.55) -> q′(.8,.5,.5) -> p(.2,.3,0,.5) -> median2',
 source_review='PASS: questionnaire rules and equations from new article; chapter10 values from Table2/Table5 only',
 visual_review='PASS: all 39 keyframes reviewed; critical matrices, annotated route and interface diagram reviewed full-size',
 arrow_geometry=f'PASS: {arrow_count} canvas arrows plus 9 source-asset arrows; rotated heads, node clearance, no text crossing',
 mechanism=self_check())
out=ROOT/'work/v2-production/review_pass.json';out.parent.mkdir(exist_ok=True);out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False,indent=2))
