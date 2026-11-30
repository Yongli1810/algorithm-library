"""Renderer for the supplied V2 visuals schema, with one-way calculation animation.
The original V2 renderer is preserved in work/template-original/visuals_v2.py.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from functools import lru_cache
import math
ROOT=Path(__file__).resolve().parent
@lru_cache(None)
def f(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n)

class Scene:
 def __init__(self,cfg,i,k,phase=1):
  self.i=i;self.k=k;self.c=cfg['chapters'][i];self.v=self.c['visuals'][k];self.phase=min(1,max(0,phase))
  dark=self.c['theme']=='dark';self.dark=dark
  self.bg,self.fg,self.ac,self.panel,self.muted=('#0c1929','#f2f7fa','#5de2ca','#204657','#b5c8d7') if dark else ('#f4f8f7','#183342','#00766a','#dff1eb','#425f68')
  self.im=Image.new('RGB',(1280,720),self.bg);self.d=ImageDraw.Draw(self.im);self.bounds=[];self.arrows=[]
  self.d.rectangle((0,0,1280,7),fill=self.ac)
  self.text(58,32,'算法讲解  /  '+cfg['name'],18,self.ac,True)
  self.text(58,78,self.c['title'],38,self.fg,True,maxw=1163)
  self.d.line((58,139,1221,139),fill=self.ac,width=1)
  self.text(70,164,self.v['caption'],20,self.ac,True,maxw=800)
  for j,s in enumerate(self.c['keywords']):self.text(930,225+j*104,s,25,self.fg if j==k else self.muted,j==k,maxw=285)
  self.d.line((930,267+k*104,1190,267+k*104),fill=self.ac,width=3)
  self.text(74,526,self.v['takeaway'],25,self.ac,True,maxw=790)
  if cfg.get('show_sources_on_screen',True):self.text(65,562,self.v.get('source_display',self.v['source']),11,self.muted,maxw=1150)
  self.d.rounded_rectangle((65,580,1217,650),10,fill='#142d3b')
  for j,line in enumerate(self.c['code'][k]):self.text(87,587+j*29,line,22,'#eef8f6',maxw=1105)
 def text(self,x,y,s,n=22,color=None,b=False,anchor='lt',maxw=None):
  s=str(s)
  if maxw is not None:assert f(n,b).getlength(s)<=maxw,(self.i,self.k,'text overflow',s)
  self.d.text((x,y),s,font=f(n,b),fill=color or self.fg,anchor=anchor)
  self.bounds.append(self.d.textbbox((x,y),s,font=f(n,b),anchor=anchor))
 def center(self,x,y,s,n=22,color=None,b=False):self.text(x,y,s,n,color,b,anchor='mm')
 def arrow(self,x,y,x2,y2,color=None):
  ac=color or self.ac;dist=math.hypot(x2-x,y2-y);assert dist>15
  ux,uy=(x2-x)/dist,(y2-y)/dist;bx,by=x2-11*ux,y2-11*uy
  self.d.line((x,y,bx,by),fill=ac,width=3)
  self.d.polygon([(x2,y2),(bx-5*uy,by+5*ux),(bx+5*uy,by-5*ux)],fill=ac)
  self.arrows.append([x,y,x2,y2])
 def notes(self,items,y=414):
  for n,s in enumerate(items):self.text(80,y+30*n,s,18,self.muted,maxw=780)
 def sample(self):
  v=self.v;self.text(80,211,v.get('sample_id','样例A'),25,self.ac,True)
  for j,it in enumerate(v['items']):
   y=255+j*64;active=j==v.get('highlight',-1)
   self.d.rounded_rectangle((80,y,845,y+51),8,fill=self.panel,outline=self.ac if active else None,width=3)
   self.text(98,y+14,it['label'],22,maxw=310)
   value=it['value'];lines=['']
   for ch in value:
    if f(22,active).getlength(lines[-1]+ch)>395:lines.append('')
    lines[-1]+=ch
   assert len(lines)<=2,(self.i,self.k,'sample value overflow',value)
   for n,line in enumerate(lines):self.text(430,y+(4 if len(lines)==2 else 14)+n*25,line,22,self.ac if active else self.fg,active,maxw=395)
 def matrix(self):
  v=self.v;rows=v['rows'];cols=v['columns'];vals=v['values'];nc=len(cols);nr=len(rows);cw=640/nc
  assert len(vals)==nr and all(len(r)==nc for r in vals)
  y0=300 if nr==1 else 275 if nr==2 else 265;rh=62 if nr<3 else 50
  for cc,s in enumerate(cols):
   assert f(19).getlength(str(s))<cw-3,(self.i,self.k,'column overflow',s)
   self.center(220+(cc+.5)*cw,y0-26,s,19,self.muted)
  active=v.get('active_cells',[])
  for rr,row in enumerate(vals):
   self.text(80,y0+rr*rh+rh/2-11,rows[rr],21,maxw=134)
   for cc,value in enumerate(row):
    x=220+cc*cw;y=y0+rr*rh;on=[rr,cc] in active
    self.d.rounded_rectangle((x+2,y,x+cw-3,y+rh-8),4,fill=self.ac if on else self.panel)
    s=f'{value:.{v["digits"]}f}' if isinstance(value,float) and 'digits' in v else str(value)
    assert f(22).getlength(s)<cw-8,(self.i,self.k,'cell overflow',s)
    self.center(x+cw/2,y+(rh-8)/2,s,22,self.bg if on else self.fg,on)
  self.notes(v.get('notes',[]),y=max(407,y0+nr*rh+30))
 def bars(self):
  v=self.v;values=list(v['values']);scale=v.get('scale',1);p=self.phase
  if v.get('operation')=='pava_pair':values=[a+(b-a)*p for a,b in zip(v['from_values'],values)]
  selected=v.get('highlight',0);selected=[selected] if isinstance(selected,int) else selected
  if v.get('operation')=='cumulative_scan':selected=[0 if p<.5 else 1]
  self.text(80,211,v['unit'],18,self.muted,maxw=780)
  if v.get('badge'):self.text(845,210,v['badge'],20,self.ac,True,anchor='rt')
  base=455;h=190;left=122;right=850;count=len(values);span=(right-left)/count
  self.d.line((left,254,left,base,right,base),fill=self.muted,width=1)
  for val in [0,scale/2,scale]:
   yy=base-h*val/scale;self.d.line((left-5,yy,left,yy),fill=self.muted,width=1)
   label=f'{val:g}';self.text(left-13,yy,label,17,self.muted,anchor='rm')
  for j,(label,val) in enumerate(zip(v['labels'],values)):
   cx=left+(j+.5)*span;bw=min(112,span*.58);yy=base-h*val/scale
   if val>0:self.d.rectangle((cx-bw/2,yy,cx+bw/2,base),fill=self.ac if j in selected else self.panel)
   s=f'{val:.{v.get("digits",2)}f}';self.center(cx,yy-20,s,23,self.ac,True)
   assert f(21).getlength(label)<span-8,(self.i,self.k,'bar label overflow',label)
   self.center(cx,base+27,label,21)
  if 'threshold' in v:
   yy=base-h*v['threshold']/scale;self.d.line((left,yy,right,yy),fill=self.ac,width=3)
   self.text(left+8,yy-22,'决策边界 0.50',17,self.ac)
  self.notes(v.get('notes',[]),y=500)
 def image(self):
  v=self.v;p=ROOT/v['path'];assert p.is_file(),f'Missing required explanatory image: {p}'
  pic=Image.open(p).convert('RGB');pic=ImageOps.contain(pic,(800,310));x=65+(800-pic.width)//2;y=205+(310-pic.height)//2
  self.im.paste(pic,(x,y))
  for mark in v.get('annotations',[]):
   a,b,w,h=mark['rect'];assert 0<=a<=1 and 0<=b<=1 and a+w<=1 and b+h<=1
   rect=(x+a*pic.width,y+b*pic.height,x+(a+w)*pic.width,y+(b+h)*pic.height)
   self.d.rectangle(rect,outline=self.ac,width=3)
   self.text(rect[0],rect[1]-24,mark['label'],18,self.ac,True)
 def pipeline(self):
  v=self.v
  for j,(lab,sub) in enumerate(zip(v['nodes'],v.get('subtitles',['']*3))):
   x=65+j*282
   self.d.rounded_rectangle((x,280,x+245,450),12,fill=self.panel)
   # Real function names are rendered on two lines if needed.
   words=lab.replace('class_probabilities','class_\nprobabilities').replace('posterior_median','posterior_\nmedian').split('\n')
   for n,s in enumerate(words):
    assert f(22,True).getlength(s)<=229,(self.i,self.k,'node overflow',s)
    self.center(x+122.5,322+n*29,s,22,self.fg,True)
   self.center(x+122.5,410,sub,18,self.muted)
   if j<2:self.arrow(x+253,365,x+274,365)
 def curves(self):
  v=self.v;left,right,top,base=145,850,275,465
  self.d.line((left,top,left,base,right,base),fill=self.muted,width=2)
  for x in [0,.5,1]:
   xx=left+(right-left)*x/v['xmax'];self.d.line((xx,base,xx,base+5),fill=self.muted,width=1);self.center(xx,base+21,f'{x:g}',18,self.muted)
  for y in [0,1,2]:
   yy=base-(base-top)*y/v['ymax'];self.text(left-15,yy,f'{y:g}',18,self.muted,anchor='rm')
  self.text(80,211,v['ylabel'],18,self.muted);self.text(850,492,v['xlabel'],18,self.muted,anchor='rt')
  for j,s in enumerate(v['series']):
   color=[self.ac,'#bd660c'][j];coords=[(left+(right-left)*x/v['xmax'],base-(base-top)*y/v['ymax']) for x,y in zip(s['x'],s['y'])]
   self.d.line(coords,fill=color,width=4)
   for x,y in coords:self.d.ellipse((x-5,y-5,x+5,y+5),fill=color)
   self.d.line((285+j*280,237,315+j*280,237),fill=color,width=4);self.text(327+j*280,225,s['label'],19,color,maxw=235)
 def relation_boxes(self):
  v=self.v;s=1.13;ox,oy=300,275
  colors=[self.ac,'#a86c12']
  for j,box in enumerate(v['persons']):
   a,b,c,d=box;rect=(ox+a*s,oy+b*s,ox+c*s,oy+d*s)
   self.d.rectangle(rect,outline=colors[j],width=3)
   self.text(ox+a*s,oy-34,'人员'+str(j+1),21,colors[j],True)
  a,b,c,d=v['equipment'];self.d.rectangle((ox+a*s,oy+b*s,ox+c*s,oy+d*s),fill='#476bba',outline='#234980',width=2)
  self.text(80,211,'蓝框表示待关联的装备位置',19,self.muted,maxw=770)
  self.text(610,330,'候选人员 '+str(v['selected']+1),23,self.ac,True,maxw=240)
  self.text(610,375,'先筛候选 再计算关系',20,self.muted,maxw=250)
 def event_timeline(self):
  v=self.v;left,right=250,850;colors=[self.ac,'#b76814','#7660b1']
  for j,row in enumerate(v['rows']):
   yy=285+j*125;self.text(80,yy-12,row['label'],19,self.fg,maxw=160)
   self.d.line((left,yy,right,yy),fill=self.muted,width=2)
   for k,t in enumerate(row['times']):
    xx=left+(right-left)*t/v['xmax'];self.d.ellipse((xx-6,yy-6,xx+6,yy+6),fill=colors[k])
    self.center(xx,yy+(-28 if k!=1 else 29),f'{t:g}',19,colors[k],True)
  for k,s in enumerate(['唇动','爆破','元音']):
   xx=270+k*175;self.d.ellipse((xx,475,xx+10,485),fill=colors[k]);self.text(xx+20,470,s,18,colors[k])
  self.text(850,473,'毫秒',18,self.muted,anchor='rt')
 def interval_demo(self):
  v=self.v;left,right=220,850;at=lambda t:left+(right-left)*t/v['xmax']
  u0,u1=map(at,v['unit']);e0,e1=map(at,v['event'])
  self.text(80,272,'音素单元',20,self.muted,maxw=130);self.d.rounded_rectangle((u0,270,u1,310),6,fill=self.panel,outline=self.ac,width=2)
  self.center((u0+u1)/2,290,f"{v['unit'][0]}—{v['unit'][1]} ms",20,self.ac,True)
  self.text(80,360,'事件区间',20,self.muted,maxw=130);self.d.rounded_rectangle((e0,355,e1,395),6,fill=self.ac)
  self.center((e0+e1)/2,375,f"{v['event'][0]}—{v['event'][1]} ms",20,self.bg,True)
  self.text(80,441,'活动采样',20,self.muted,maxw=130);self.d.line((left,445,right,445),fill=self.muted,width=1)
  for t in v['samples']:
   xx=at(t);on=t in v['active'];self.d.ellipse((xx-6,439,xx+6,451),fill=self.ac if on else self.panel,outline=self.ac if on else self.muted,width=2)
   self.center(xx,475,str(t),18,self.muted)
 def draw(self):
  mode=self.v['type'];assert mode in ('sample','matrix','bars','image','pipeline','curves','relation_boxes','event_timeline','interval_demo')
  getattr(self,mode)()
  assert all(0<=a<=c<=1280 and 0<=b<=d<=650 for a,b,c,d in self.bounds),(self.i,self.k,'text outside teaching area',self.bounds)
  assert all(65<=a<c<=865 and 200<=b<=515 and 200<=d<=515 for a,b,c,d in self.arrows),(self.i,self.k,'arrow outside figure')
  return self.im

def render(cfg,i,k,phase=1):return Scene(cfg,i,k,phase).draw()
def frame(cfg,i,k,progress=1):return render(cfg,i,k,progress)
