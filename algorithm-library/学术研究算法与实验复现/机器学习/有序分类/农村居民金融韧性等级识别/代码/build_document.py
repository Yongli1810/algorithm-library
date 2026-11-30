from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from copy import deepcopy
import json,hashlib
ROOT=Path(__file__).resolve().parent
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W='{'+NS['w']+'}'
M='{http://schemas.openxmlformats.org/officeDocument/2006/math}'

def mr(text):
 r=etree.Element(M+'r');props=etree.SubElement(r,M+'rPr');etree.SubElement(props,M+'sty').set(M+'val','p');etree.SubElement(r,M+'t').text=text;return r
def expression(*items):
 e=etree.Element(M+'e')
 for x in items:e.append(mr(x) if isinstance(x,str) else x)
 return e
def sub(base,index):
 e=etree.Element(M+'sSub');e.append(expression(base));x=etree.SubElement(e,M+'sub');x.append(mr(index));return e
def tilde():
 a=etree.Element(M+'acc');p=etree.SubElement(a,M+'accPr');etree.SubElement(p,M+'chr').set(M+'val','̃');a.append(expression('q'));return a
def squared(*items):
 e=etree.Element(M+'sSup');e.append(expression(*items));x=etree.SubElement(e,M+'sup');x.append(mr('2'));return e
def total(index,upper,*items):
 e=etree.Element(M+'nary');p=etree.SubElement(e,M+'naryPr');etree.SubElement(p,M+'chr').set(M+'val','∑');etree.SubElement(p,M+'limLoc').set(M+'val','undOvr')
 lo=etree.SubElement(e,M+'sub');lo.append(mr(index));hi=etree.SubElement(e,M+'sup');hi.append(mr(upper));e.append(expression(*items));return e
def limit(base,*items):
 e=etree.Element(M+'limLow');e.append(expression(base));lim=etree.SubElement(e,M+'lim')
 for x in items:lim.append(mr(x) if isinstance(x,str) else x)
 return e
def native_equations(cell,complexity=False):
 source=cell.find('w:p',NS);pr=deepcopy(source.find('w:pPr',NS));rp=source.find('w:r/w:rPr',NS);rp=deepcopy(rp)
 def line(label,*items):
  p=etree.SubElement(cell,W+'p')
  if pr is not None:p.append(deepcopy(pr))
  r=etree.SubElement(p,W+'r')
  if rp is not None:r.append(deepcopy(rp))
  etree.SubElement(r,W+'t').text=label
  math=etree.SubElement(p,M+'oMath')
  for x in items:math.append(mr(x) if isinstance(x,str) else x)
 if complexity:
  power=etree.Element(M+'sSup');power.append(expression('2'));expo=etree.SubElement(power,M+'sup');expo.append(sub('h','k'))
  line('推理时间：','O(n[d + ',total('k=1','K−1',sub('T','k'),sub('h','k')),' + K])')
  line('模型空间：','O(',total('k=1','K−1',sub('T','k'),power),')')
  return
 line('阈值：',sub('z','k'),' = I(y > k)，',sub('q','k'),' = σ(',sub('F','k'),'(x))')
 line('树集成：',sub('F','k'),'(x) = ',sub('b','k'),' + η',total('t=1','Tₖ',sub('f','kt'),'(x)'))
 line('损失：','L = ',total('k=1','3','BCE(',sub('z','k'),'，',sub('q','k'),')'))
 line('投影：',tilde(),' = ',limit('arg min','v∈C'),' ',total('k=1','3',squared('(',sub('v','k'),' − ',sub('q','k'),')')))
 line('约束：','C = {v : 1 ≥ ',sub('v','1'),' ≥ ',sub('v','2'),' ≥ ',sub('v','3'),' ≥ 0}')
 line('差分：',sub('p','1'),' = 1 − ',sub(tilde(),'1'),'，',sub('p','4'),' = ',sub(tilde(),'3'))
 line('中间类：',sub('p','j'),' = ',sub(tilde(),'j−1'),' − ',sub(tilde(),'j'),'，j=2,3')
 line('决策：','ŷ = min { j : ',total('r=1','j',sub('p','r')),' ≥ 0.5 }')
def replace_paragraph(p,text):
 runs=p.findall('w:r',NS)
 prototype=deepcopy(runs[0].find('w:rPr',NS)) if runs and runs[0].find('w:rPr',NS) is not None else None
 for child in list(p):
  if child.tag!=W+'pPr':p.remove(child)
 run=etree.SubElement(p,W+'r')
 if prototype is not None:run.append(prototype)
 for i,line in enumerate(str(text).split('\n')):
  if i:etree.SubElement(run,W+'br')
  t=etree.SubElement(run,W+'t');t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');t.text=line
def cell_text(cell,text):
 ps=cell.findall('w:p',NS);p=ps[0]
 for extra in ps[1:]:cell.remove(extra)
 replace_paragraph(p,text)
def fill_rows(table,rows,keep_first=False):
 trs=table.findall('w:tr',NS);sources=trs[1:]
 for tr in sources:table.remove(tr)
 for i,row in enumerate(rows):
  tr=deepcopy(sources[i%len(sources)])
  for tc,value in zip(tr.findall('w:tc',NS),row):cell_text(tc,value)
  # Keep the source cell borders, widths, paragraph rhythm and shading.
  table.append(tr)
def build(project,data):
 project=Path(project);out=project/'outputs';out.mkdir(exist_ok=True)
 reference=project/'materials/academic_template.docx'
 z=ZipFile(reference);parts={n:z.read(n) for n in z.namelist()}
 doc=etree.fromstring(parts['word/document.xml']);body=doc.find('w:body',NS)
 ps=body.findall('w:p',NS);tables=body.findall('w:tbl',NS)
 assert len(tables)==15 and len(ps)==33
 for index,text in data['paragraphs'].items():replace_paragraph(ps[int(index)],text)
 for index,rows in data['tables'].items():fill_rows(tables[int(index)],rows)
 # T11's metric/unit column is an explicit editable header slot.
 if data.get('metric_header'):cell_text(tables[11].findall('w:tr',NS)[0].findall('w:tc',NS)[2],data['metric_header'])
 if data.get('native_equations'):
  native_equations(tables[4].findall('w:tr',NS)[2].findall('w:tc',NS)[1])
  native_equations(tables[12].findall('w:tr',NS)[1].findall('w:tc',NS)[1],complexity=True)
 serialized=etree.tostring(doc,xml_declaration=True,encoding='UTF-8',standalone=True)
 parts['word/document.xml']=serialized
 target=out/(data['name']+'_算法讲解与代码演示_学术版.docx')
 with ZipFile(target,'w') as dest:
  for info in z.infolist():dest.writestr(deepcopy(info),parts[info.filename])
 check=ZipFile(target)
 unchanged=[n for n in parts if n!='word/document.xml']
 assert all(check.read(n)==z.read(n) for n in unchanged)
 assert etree.tostring(doc.find('.//w:sectPr',NS))==etree.tostring(etree.fromstring(z.read('word/document.xml')).find('.//w:sectPr',NS))
 text=''.join(doc.xpath('.//w:t/text()',namespaces=NS))
 assert '【填写' not in text and '【参数' not in text and '【变量' not in text and '【实测' not in text
 report={'template_sha256':hashlib.sha256(reference.read_bytes()).hexdigest(),'changed_parts':['word/document.xml'],'preserved_parts':len(unchanged),'tables':15,'section_geometry':'unchanged','native_math_objects':len(doc.findall('.//'+M+'oMath')),'final':str(target)}
 (project/'work/doc-template-fidelity.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 print(target)
 return target

if __name__=='__main__':
 import sys
 project=Path(sys.argv[1]);build(project,json.loads((project/'doc_data.json').read_text(encoding='utf8')))
