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
  self.text(58,78,self.c['title'],38,self.fg,True)
  self.d.line((58,139,1221,139),fill=self.ac,width=1)
  self.text(70,164,self.v['caption'],20,self.ac,True,maxw=800)
  for j,s in enumerate(self.c['keywords']):self.text(930,225+j*104,s,25,self.fg if j==k else self.muted,j==k,maxw=285)
  self.d.line((930,267+k*104,1190,267+k*104),fill=self.ac,width=3)
  self.text(74,526,self.v['takeaway'],25,self.ac,True,maxw=790)
  self.text(65,562,self.v['source'],11,self.muted,maxw=1150)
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
   self.text(430,y+14,it['value'],22,self.ac if active else self.fg,active,maxw=395)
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
   for n,s in enumerate(words):self.center(x+122.5,322+n*29,s,22,self.fg,True)
   self.center(x+122.5,410,sub,18,self.muted)
   if j<2:self.arrow(x+253,365,x+274,365)
 def draw(self):
  mode=self.v['type'];assert mode in ('sample','matrix','bars','image','pipeline')
  getattr(self,mode)();return self.im

def render(cfg,i,k,phase=1):return Scene(cfg,i,k,phase).draw()
def frame(cfg,i,k,progress=1):return render(cfg,i,k,progress)
