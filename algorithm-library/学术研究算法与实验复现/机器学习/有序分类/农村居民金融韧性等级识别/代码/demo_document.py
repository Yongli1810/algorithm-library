"""Numerical companion to the academic algorithm explanation. Standard library only."""
from pathlib import Path
import argparse,json,math
from mechanism import funding_state,funding_features,threshold_targets,project,class_probabilities,posterior_median,self_check
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
 q=[.80,.45,.55];state=funding_state(7,None);e=funding_features(7,None);p=class_probabilities(q);median=posterior_median(p)
 result={'scope':'specified classroom operator inputs; no trained CatBoost inference','input':{'funding_source':7,'funding_difficulty':None,'teaching_target':3,'specified_threshold_probabilities':q},'state':state,'emergency_feature_columns':len(e),'emergency_feature_vector':e,'one_count':sum(e),'threshold_targets':threshold_targets(3),'projected_probabilities':project(q),'class_probabilities':p,'cumulative_probabilities':[sum(p[:j]) for j in range(1,5)],'posterior_median_class':median,'class_description':'about one month','absolute_rank_error_to_teaching_target':abs(median-3),'argmax_class':1+max(range(4),key=p.__getitem__),'chained_violation_projection':project([.2,.8,.6])}
 assert state==1 and len(e)==25 and sum(e)==3 and result['threshold_targets']==[1,1,0]
 assert result['projected_probabilities']==[.8,.5,.5] and median==2
 assert all(math.isclose(a,b,abs_tol=1e-12) for a,b in zip(p,[.2,.3,0,.5]))
 assert result['absolute_rank_error_to_teaching_target']==1 and result['argmax_class']==4
 assert all(math.isclose(x,1.6/3,abs_tol=1e-12) for x in result['chained_violation_projection'])
 if args.check:result['mechanism_checks']=self_check()
 root=Path(__file__).resolve().parent;out=root/'outputs/demo_document_result.json';out.parent.mkdir(exist_ok=True)
 out.write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
