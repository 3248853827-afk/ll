#!/usr/bin/env python3
"""Re-layout v0.2 with the student's authentic re-review direction. No source asset changes.
python 返修展板.py --input v0.2.svg --output v0.3.svg
"""
import argparse,re,collections
from xml.etree import ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
N='http://www.w3.org/2000/svg';X='http://www.w3.org/1999/xlink';E.register_namespace('',N);E.register_namespace('xlink',X)
def tag(n):return '{'+N+'}'+n
def add(g,n,**kw):
    return E.SubElement(g,tag(n),{k.replace('_','-'):str(v) for k,v in kw.items()})
def text(g,x,y,s,size=14,fill='#263C35',weight=400,anchor='start',serif=False,**kw):
    t=add(g,'text',x=x,y=y,font_size=size,fill=fill,font_weight=weight,text_anchor=anchor,**kw)
    if serif:t.set('font-family','Noto Serif CJK SC, Songti SC, SimSun, serif')
    t.text=s;return t
def line(g,x1,y1,x2,y2,stroke='#E5E1D9',w=1,**kw):return add(g,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=stroke,stroke_width=w,**kw)
def rect(g,x,y,w,h,fill,**kw):return add(g,'rect',x=x,y=y,width=w,height=h,fill=fill,**kw)
root=E.parse(a.input).getroot();assert root.get('viewBox')=='0 0 1000 1650'
ink='#263C35';muted='#686B64';body='#564C40';green='#566B5D';red='#A43B30';bg='#F8F7F2'
A,B,C=[next(n for n in root if n.get('id')=='module-'+i) for i in 'ABC']
arts=lambda: {n.get('data-asset'):n.get('{'+X+'}href') for n in root.iter(tag('image'))}
before=arts();assert len(before)==42
bars=[n for n in A if n.get('data-type')=='category-bar'];counts=[n for n in A if n.get('data-type')=='group-count']
catdata=[(b.get('data-category'),int(b.get('data-count')),int(g.get('data-count'))) for b,g in zip(bars,counts)]
assert len(catdata)==7 and sum(c[1] for c in catdata)==18 and sum(c[2] for c in catdata)==12
cards=[n for n in B if n.get('data-group')];assert len(cards)==12
meta={}
for c in cards:
    txt=list(c.iter(tag('text')));name=txt[0].text;cats,n,ch=txt[2].text.split(' · ')
    meta[c.get('data-group')]=(name,cats,int(n[:-1]),ch)
oldmarks={n.get('data-group'):(int(n.get('data-start')),int(n.get('data-end'))) for n in C if n.get('data-type') in ('chapter-point','chapter-range')}
assert len(oldmarks)==12
oldspider=[tuple(sorted(n.attrib.items())) for n in B.iter() if n.get('data-type')=='spider-unit']
assert len(oldspider)==7
# A: direct independent quantitative axes, shared scale length per unit, same category rows.
for n in list(A):A.remove(n)
A.set('data-height','270')
text(A,40,36,'A　人数与证据组双口径比较',26,ink,700,serif=True)
text(A,960,35,'蛛形纲：8人 · 2组（含七蜘蛛精）',16,red,600,'end')
for x,head,colour in [(220,'个体数（人）',ink),(605,'证据组数（组）',ink)]:
    text(A,x,60,head,16,colour,600)
    for i in (0,2,4,6,8):
        xp=x+32*i;text(A,xp,79,str(i),14,muted,400,'middle')
        line(A,xp,83,xp,239,'#B8B7AD' if i==0 else '#E5E1D9')
for i,(cat,n,g) in enumerate(catdata):
    y=88+i*22;col=red if i==0 else green
    text(A,40,y+14,cat,17,ink,600 if i==0 else 500)
    rect(A,220,y,32*n,15,col,data_type='category-bar',data_category=cat,data_count=n)
    text(A,220+32*n+9,y+14,str(n),16,col,700)
    rect(A,605,y,32*g,15,col,fill_opacity='.20',stroke=col,stroke_width=1.5,data_type='evidence-bar',data_category=cat,data_count=g)
    text(A,605+32*g+9,y+14,str(g),16,col,700)
text(A,40,260,'口径：每人一条个体记录；七蜘蛛精共用一个证据组。类别为研究者工作编码。',14,muted)
# B: larger content / illustrations while holding 3×4 group architecture and evidence.
B.set('transform','translate(0 415)');B.set('data-height','885')
bt=[n for n in B if n.tag==tag('text')]
bt[0].text='B　人形 · 原形／身份 · 标志物'
bt[1].text='按类别浏览；以G编号查阅下方回目索引'
bt[2].text='原著＝文本提炼；图像＝原创转译（尺寸不计量）；未明确＝证据不足。'
bt[2].set('font-size','14')
for i,c in enumerate(cards):
    gid=c.get('data-group');name,cat,num,ch=meta[gid]
    c.set('transform',f'translate({[40,353,666][i%3]} {66+206*(i//3)})')
    rr=next(n for n in c if n.tag==tag('rect'));rr.set('height','194');rr.set('stroke','#A43B30' if gid=='G09' else '#B8B7AD');rr.set('stroke-width','1.4' if gid=='G09' else '1')
    # A header/metadata field rather than arbitrary decorative badges.
    h=E.Element(tag('rect'),{'x':'1','y':'1','width':'292','height':'46','fill':'#EEE0D8' if gid=='G09' else '#E9ECE4','rx':'4'})
    c.insert(1,h)
    for n in c:
        k=n.tag.split('}')[-1]
        if k=='image':
            aid=n.get('data-asset')
            if aid.startswith('F'):
                if gid=='G09':
                    n.set('height','54');n.set('y','50' if float(n.get('y'))<90 else '105')
                else:n.set('height','117')
            elif aid.startswith('A'):n.set('height','40');n.set('y','49')
            elif aid.startswith('P'):
                n.set('height',str(float(n.get('height'))+5));n.set('y',str(float(n.get('y'))+4))
        elif k=='line' and n.get('y1')=='155':n.set('y1','168');n.set('y2','168')
        elif k=='text':
            y=float(n.get('y'));size=float(n.get('font-size'))
            if y==172:n.set('y','185')
            elif y==99:n.set('y','103')
            elif y in (119,122,135,139,145,149,150):n.set('y',str(y+7))
            if size<14:n.set('font-size','14')
            if y==23 and gid=='G09':n.set('fill',red)
    # Keep exactly seven same-size count symbols; move baseline after prop.
    for n in c.iter():
        if n.get('data-type')=='spider-unit':
            n.set('cy',str(float(n.get('cy'))+7));n.set('fill',red)
# C: direct cross-reference same category–G-code–chapter, suitable for F18 and G11 labels.
C.set('transform','translate(0 1300)');C.set('data-height','340')
for n in list(C):C.remove(n)
text(C,40,34,'C　类别 × 主要情节回目索引',26,ink,700,serif=True)
text(C,960,32,'G编号与人物图鉴一一对应',14,muted,400,'end')
text(C,40,53,'证据组',14,muted);text(C,97,53,'人物／群像',14,muted);text(C,225,53,'类别',14,muted);text(C,350,53,'回目',14,muted)
def xp(c):return 350+(c-1)*590/99
for tick in (1,20,40,60,80,100):
    x=xp(tick);text(C,x,72,str(tick),14,muted,400,'middle');line(C,x,77,x,293,'#B8B7AD' if tick in (1,100) else '#E5E1D9',.8)
for i,(gid,(s,e)) in enumerate(sorted(oldmarks.items())):
    y=87+i*18;name,cat,num,ch=meta[gid];col=red if gid=='G09' else green
    if gid=='G09':rect(C,40,y-10,900,18,'#EEE0D8',fill_opacity='.58')
    text(C,40,y+5,gid,14,red if gid=='G09' else muted,500)
    text(C,97,y+5,name,15,ink,600 if gid=='G09' else 500)
    text(C,225,y+5,cat,14,body)
    line(C,350,y,940,y,'#E5E1D9',.7)
    attrs=dict(data_group=gid,data_start=s,data_end=e)
    if s==e:add(C,'circle',cx=xp(s),cy=y,r=4.5,fill=col,data_type='chapter-point',**attrs)
    else:line(C,xp(s),y,xp(e),y,col,5,stroke_linecap='round',data_type='chapter-range',**attrs)
    text(C,xp(s)-10,y+5,f'{s}回' if s==e else f'{s}–{e}回',14,body,500,'end')
add(C,'circle',cx=46,cy=313,r=4.5,fill=green);text(C,60,318,'单回',14,muted)
line(C,119,313,148,313,green,5,stroke_linecap='round');text(C,160,318,'情节起止回（非逐回出现、非频率）',14,muted)
text(C,960,318,'朱红：七蜘蛛精及其所属类别',14,red,400,'end')
# Global separation and footer positions.
for n in root:
    if n.tag==tag('line') and n.get('y1') in ('435','1270'):
        y='415' if n.get('y1')=='435' else '1300';n.set('y1',y);n.set('y2',y)
# Numeric and asset invariants; geometry is intentionally re-scaled.
assert before==arts()
newcat=[(n.get('data-category'),int(n.get('data-count'))) for n in A if n.get('data-type')=='category-bar']
newgroup=[(n.get('data-category'),int(n.get('data-count'))) for n in A if n.get('data-type')=='evidence-bar']
assert newcat==[(a,b) for a,b,c in catdata] and newgroup==[(a,c) for a,b,c in catdata]
for n in A:
    if n.get('data-type') in ('category-bar','evidence-bar'):
        assert float(n.get('width'))==32*int(n.get('data-count')) and float(n.get('x'))==(220 if n.get('data-type')=='category-bar' else 605)
assert {n.get('data-group'):(int(n.get('data-start')),int(n.get('data-end'))) for n in C if n.get('data-type') in ('chapter-point','chapter-range')}==oldmarks
for n in C:
    if n.get('data-type')=='chapter-point':assert abs(float(n.get('cx'))-xp(int(n.get('data-start'))))<1e-6
    if n.get('data-type')=='chapter-range':assert abs(float(n.get('x1'))-xp(int(n.get('data-start'))))<1e-6 and abs(float(n.get('x2'))-xp(int(n.get('data-end'))))<1e-6
assert len([n for n in B.iter() if n.get('data-type')=='spider-unit'])==7
assert len(cards)==12 and len({c.get('data-group') for c in cards})==12
a.output.parent.mkdir(parents=True,exist_ok=True);E.ElementTree(root).write(a.output,encoding='utf-8',xml_declaration=True)
print('PASS: 42 original image payloads identical; 7+7 bars exact; 12 cards + 12 timeline marks; 7 spider-unit dots; 18/12/7 preserved')
print('Minimum text logical px:',min(float(n.get('font-size')) for n in root.iter(tag('text'))))
