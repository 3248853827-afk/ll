#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Technical refinement of v0.4. Original image payload and all data coordinates unchanged.
python 长卷精修与核验_v0.5.py --input <v0.4.svg> --output <v0.5.svg>
"""
import argparse,collections
from pathlib import Path
from xml.etree import ElementTree as E
p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
N='http://www.w3.org/2000/svg';X='http://www.w3.org/1999/xlink';E.register_namespace('',N);E.register_namespace('xlink',X)
def tag(t):return '{'+N+'}'+t
def add(g,t,**kw):return E.SubElement(g,tag(t),{k.replace('_','-'):str(v) for k,v in kw.items()})
def write(g,x,y,s,size=14,fill='#5B5146',**kw):
 t=add(g,'text',x=x,y=y,font_size=size,fill=fill,**kw);t.text=s;return t
R=E.parse(a.input).getroot();assert R.get('viewBox')=='0 0 1350 1650'
def art():return [n.get('{'+X+'}href') for n in R.iter(tag('image'))]
types=('individual-bar','evidence-bar','basis-bar','chapter-point','chapter-range','chapter-index-label','group-index-point','illustration-locator')
def semantic():
  return [(n.tag,tuple(sorted((k,v) for k,v in n.attrib.items() if k.startswith('data-'))), tuple(n.get(x) for x in ('x','y','width','height','cx','cy','r','x1','y1','x2','y2'))) for n in R.iter() if n.get('data-type') in types]
before=semantic();original=art();assert len(original)==1
texts=list(R.iter(tag('text')));nums0=collections.Counter(float(n.get('font-size')) for n in texts)
for n in texts:
  if float(n.get('font-size'))<14:n.set('font-size','14')
  if n.text=='雪鬓白帕；金嵌宝耳环':n.text='老妈妈儿；雪鬓白帕'
  if n.text=='钗环；绣球与玉杵':n.text='钗环；绣球与羊脂玉杵'
  if n.text=='资料：维基文库《西游记》百回本 · 外貌考据 v0.2 · 人物与派生统计 v0.3' or n.text=='作者：刘淑娟':n.set('y','1628')
notes=next(t for t in R if t.get('id')=='notes')
write(notes,32,1605,'造型提示：九尾狐狸原著为老妈妈儿；玉兔捣药杵为羊脂玉。插画年龄、道具与色彩以考据文字为准。',15)
Q=next(t for t in R if t.get('id')=='quantitative-data')
# Distinguish short intervals from single-chapter points: thinner interval line, vertical endpoint ticks at exact x.
ranges=[n for n in Q if n.get('data-type')=='chapter-range'];assert len(ranges)==10
for n in ranges:
  n.set('stroke-width','2');n.set('stroke-linecap','butt')
  for x in (n.get('x1'),n.get('x2')):
    y=float(n.get('y1'));add(Q,'line',x1=x,y1=y-3,x2=x,y2=y+3,stroke=n.get('stroke'),stroke_width='1.3',data_role='chapter-interval-cap',data_for_group=n.get('data-group'))
# Redraw matching legend with endpoint caps, not an exaggerated quantitative length.
legend=next(t for t in Q if t.tag==tag('line') and t.get('x1')=='1110' and t.get('y1')=='1128')
legend.set('stroke-width','2');legend.set('stroke-linecap','butt')
for x in (1110,1135):add(Q,'line',x1=x,y1=1125,x2=x,y2=1131,stroke='#326C64',stroke_width='1.3')
write(Q,1040,1453,'分段条按各自总数归一化（100%）。',14,'#797063')
# Preserve all encoded values and coordinates, and the exact embedded visual payload.
assert before==semantic() and original==art()
assert len([n for n in R.iter() if n.get('data-role')=='chapter-interval-cap'])==2*len(ranges)
nums1=collections.Counter(float(n.get('font-size')) for n in R.iter(tag('text')))
assert min(nums1)==14
a.output.parent.mkdir(parents=True,exist_ok=True);E.ElementTree(R).write(a.output,encoding='utf-8',xml_declaration=True)
print('PASS: original image payload, data-count and data coordinates match v0.4; interval caps 20; font sizes',dict(sorted(nums0.items())),'->',dict(sorted(nums1.items())))
