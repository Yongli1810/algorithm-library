from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json
ROOT=Path(__file__).resolve().parent
dest=ROOT/'assets';dest.mkdir(exist_ok=True)
BG,FG,AC,PANEL,MUTED='#0c1929','#f2f7fa','#5de2ca','#204657','#b5c8d7'
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n)
records=[]
def begin():
 global im,d,bounds,arrows
 im=Image.new('RGB',(1600,660),BG);d=ImageDraw.Draw(im);bounds=[];arrows=[]
def text(x,y,s,n=43,color=FG,b=False):
 d.text((x,y),s,font=font(n,b),fill=color,anchor='mm');bounds.append(d.textbbox((x,y),s,font=font(n,b),anchor='mm'))
def box(x,y,w,h,title,sub='',active=True):
 d.rounded_rectangle((x,y,x+w,y+h),18,fill=PANEL,outline=AC if active else MUTED,width=6 if active else 2)
 text(x+w/2,y+h/2-(27 if sub else 0),title,43,AC if active else FG,True)
 if sub:text(x+w/2,y+h/2+42,sub,35,MUTED)
def arrow(x,y,x2,y2,active=True):
 ac=AC if active else MUTED;u=math.hypot(x2-x,y2-y);ux,uy=(x2-x)/u,(y2-y)/u;bx,by=x2-23*ux,y2-23*uy
 d.line((x,y,bx,by),fill=ac,width=6);d.polygon([(x2,y2),(bx-10*uy,by+10*ux),(bx+10*uy,by-10*ux)],fill=ac);arrows.append([x,y,x2,y2])
def finish(name):
 for x,y,xx,yy in arrows:
  for j in range(101):
   a=x+(xx-x)*j/100;b=y+(yy-y)*j/100
   assert not any(l-5<a<r+5 and t-5<b<u+5 for l,t,r,u in bounds),(name,'arrow-text overlap')
 for l,t,r,b in bounds:assert 0<=l<r<=1600 and 0<=t<b<=660,(name,'text out of bounds')
 im.save(dest/name);records.append({'name':name,'arrows':arrows,'text_bounds':bounds})
begin()
box(20,235,350,180,'来源题 a','样例A：a = 7')
box(600,50,520,150,'若 a 为 1…6','询问难度题',False)
box(600,420,520,150,'样例A：a = 7','后题跳答，c 为空白')
box(1260,420,320,150,'状态 s = 1','无法筹资跳答')
arrow(387,300,580,125,False);arrow(387,330,580,495);arrow(1140,495,1240,495)
finish('question_route.png')
begin()
box(20,240,350,170,'同一联合特征 x','来自样例A')
for j in range(3):
 yy=35+j*217
 box(650,yy,430,145,f'阈值模型 {j+1}',f'独立二分类任务 {j+1}')
 arrow(390,325,630,yy+72)
 arrow(1100,yy+72,1190,yy+72)
 text(1390,yy+72,f'P(Y > {j+1})',42,AC,True)
finish('threshold_models.png')
(dest/'asset_geometry.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
print('2 explanatory assets drawn and arrow/text geometry checked')
