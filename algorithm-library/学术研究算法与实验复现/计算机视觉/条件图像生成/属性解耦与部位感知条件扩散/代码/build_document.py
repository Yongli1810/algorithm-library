from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from copy import deepcopy
import json,hashlib
ROOT=Path(__file__).resolve().parent
REFERENCE=ROOT/'materials/academic_template.docx'
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W='{'+NS['w']+'}'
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
 z=ZipFile(REFERENCE);parts={n:z.read(n) for n in z.namelist()}
 doc=etree.fromstring(parts['word/document.xml']);body=doc.find('w:body',NS)
 ps=body.findall('w:p',NS);tables=body.findall('w:tbl',NS)
 assert len(tables)==15 and len(ps)==33
 for index,text in data['paragraphs'].items():replace_paragraph(ps[int(index)],text)
 for index,rows in data['tables'].items():fill_rows(tables[int(index)],rows)
 # T11's metric/unit column is an explicit editable header slot.
 if data.get('metric_header'):cell_text(tables[11].findall('w:tr',NS)[0].findall('w:tc',NS)[2],data['metric_header'])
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
 report={'template_sha256':hashlib.sha256(REFERENCE.read_bytes()).hexdigest(),'changed_parts':['word/document.xml'],'preserved_parts':len(unchanged),'tables':15,'section_geometry':'unchanged','final':str(target)}
 (project/'work/doc-template-fidelity.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 print(target)
 return target

if __name__=='__main__':
 import sys
 project=Path(sys.argv[1]);build(project,json.loads((project/'doc_data.json').read_text(encoding='utf8')))
