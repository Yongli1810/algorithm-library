from pathlib import Path
import math,random,json
import numpy as np

def softmax(x):
 a=np.asarray(x,float);a=np.exp(a-a.max());return a/a.sum()

def compute_core():
 video_t=np.array([0,40,80,120]);valid=np.array([1,1,0,1],bool);lip_p=np.array([.1,.7,.9,.2])
 audio_t=np.array([12.5,22.5,32.5,42.5,52.5,62.5,72.5,82.5,92.5,102.5]);burst_p=np.array([.02,.02,.04,.08,.6,.08,.04,.04,.04,.04]);vowel_p=np.array([.01,.01,.02,.03,.05,.08,.1,.6,.06,.04])
 lip=float(video_t[np.argmax(np.where(valid,lip_p,-np.inf))]);burst=float(audio_t[np.argmax(burst_p)]);vowel=float(audio_t[np.argmax(np.where(audio_t>=burst,vowel_p,-np.inf))])
 attention=softmax([0,math.log(2),0]);cross=float(attention@np.array([1,2,3]));lag=burst-lip;vot=vowel-burst
 assert lip==40 and burst==52.5 and vowel==82.5 and lag==12.5 and vot==30
 return dict(video_time=video_t.tolist(),valid=valid.astype(int).tolist(),lip_probability=lip_p.tolist(),audio_time=audio_t.tolist(),burst_probability=burst_p.tolist(),vowel_probability=vowel_p.tolist(),lip=lip,burst=burst,vowel=vowel,lag=lag,vot_like=vot,local_attention=attention.tolist(),cross_feature=cross,query_residual=1+cross)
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
