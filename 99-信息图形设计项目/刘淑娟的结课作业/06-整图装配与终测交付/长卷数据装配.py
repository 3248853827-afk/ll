#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render a verified, editable data overlay around the approved visual concept.
python 长卷数据装配.py --data <project/03-基础数据集> --art <破形长卷原图.png> --output <svg>
The generated illustration source is embedded unchanged (no retouching or clipping of artwork).
"""
import argparse,base64,csv,collections
from pathlib import Path
from xml.etree import ElementTree as E
p=argparse.ArgumentParser()
p.add_argument('--data',type=Path,required=True)
p.add_argument('--art',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
def rows(name):
    with open(a.data/name,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
people=rows('人物原子化索引_v0.3.csv')
groups=rows('图鉴组与回目派生索引_v0.3.csv')
cats=rows('原形类别派生统计_v0.3.csv')
evidence=rows('女妖怪外貌考据数据_v0.2.csv')
assert (len(people),len(groups),len(cats),len(evidence))==(18,12,7,18)
assert len({r['人物ID'] for r in people})==18
assert {r['人物ID'] for r in people}=={r['人物ID'] for r in evidence}
G={r['证据组ID']:r for r in groups}
assert list(G)==[f'G{i:02}' for i in range(1,13)]
bygroup=collections.defaultdict(list)
for r in people:bygroup[r['证据组ID']].append(r)
for gid,g in G.items():
    z=bygroup[gid];assert int(g['个体数_人'])==len(z)
    assert all(r['原形类别']==g['原形类别'] and r['主要地点']==g['主要地点'] for r in z)
    assert int(g['主要情节起始回'])==min(int(r['主要情节起始回']) for r in z)
    assert int(g['主要情节结束回'])==max(int(r['主要情节结束回']) for r in z)
assert len(bygroup['G09'])==7
for c in cats:
    z=[r for r in people if r['原形类别']==c['原形类别']]
    assert len(z)==int(c['个体数_人'])
    assert len({r['证据组ID'] for r in z})==int(c['证据组数_组'])
    assert abs(float(c['个体占比_百分数'])-100*len(z)/18)<.006
# Print only previously reviewed evidence snippets. Shorten by semantic extraction, not inference.
short={
'G01':'少女柳眉、杏眼；三种伪装',
'G02':'雪鬓白帕；金嵌宝耳环',
'G03':'容貌未明确；鱼类为推断',
'G04':'十指纤纤；三股钢叉',
'G05':'团花手帕；芭蕉扇',
'G06':'高髻翠袖；一枝香兰',
'G07':'龙王之女；九叶灵芝草',
'G08':'浅红裙；一枝杏花',
'G09':'群体蛾眉、翠袖；共用证据',
'G10':'容貌娇俊；逃走时无兵器',
'G11':'云髻；绿绒花比甲',
'G12':'钗环；绣球与玉杵'}
assert set(short)==set(G)
N='http://www.w3.org/2000/svg';X='http://www.w3.org/1999/xlink'
E.register_namespace('',N);E.register_namespace('xlink',X)
def tag(s):return '{'+N+'}'+s
def add(g,t,**kw):return E.SubElement(g,tag(t),{k.replace('_','-'):str(v) for k,v in kw.items()})
def txt(g,x,y,s,size=15,fill='#25483F',weight=400,anchor='start',serif=False,**kw):
    t=add(g,'text',x=x,y=y,font_size=size,fill=fill,font_weight=weight,text_anchor=anchor,**kw);t.text=s
    if serif:t.set('font-family','Noto Serif CJK SC, Songti SC, serif')
    return t
def line(g,x1,y1,x2,y2,stroke='#C9B89B',w=1,**kw):return add(g,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=stroke,stroke_width=w,**kw)
def rect(g,x,y,w,h,fill,**kw):return add(g,'rect',x=x,y=y,width=w,height=h,fill=fill,**kw)
def circle(g,x,y,r,fill,**kw):return add(g,'circle',cx=x,cy=y,r=r,fill=fill,**kw)
def chapter(s,e):return str(s)+'回' if s==e else f'{s}–{e}回'
bg='#F9F1EB';ink='#234940';teal='#326C64';body='#5B5146';muted='#797063';gold='#B8995F';light='#D6C7AD';red='#9D4637'
W,H=1350,1650
R=E.Element(tag('svg'),{'width':str(W),'height':str(H),'viewBox':f'0 0 {W} {H}','role':'img','aria-label':'西游异女录：选定18个体、12证据组、7工作类别。'})
add(R,'title').text='西游异女录——《西游记》女妖图鉴：破形长卷数据合成候选'
add(R,'desc').text='左：按主要情节章回排列的12组人物、地点、考据提炼。中：原创艺术转译。右：7类别个体及证据组数、回目索引、分类证据性质。'
add(R,'style').text='text{font-family:Noto Sans CJK SC, Source Han Sans SC, sans-serif;font-variant-numeric:tabular-nums}'
rect(R,0,0,W,H,bg)
# A complete unchanged artwork placed at native aspect ratio; only the blank paper perimeter
# is softly blended into wider page background. No subject/outline is clipped.
defs=add(R,'defs')
gx=add(defs,'linearGradient',id='edgeX',x1='0%',y1='0%',x2='100%',y2='0%')
for o,v in [(0,0),(.025,1),(.975,1),(1,0)]:add(gx,'stop',offset=str(o),stop_color='white',stop_opacity=v)
gy=add(defs,'linearGradient',id='edgeY',x1='0%',x2='0%',y1='0%',y2='100%')
for o,v in [(0,0),(.012,1),(.988,1),(1,0)]:add(gy,'stop',offset=str(o),stop_color='white',stop_opacity=v)
mx=add(defs,'mask',id='paperX',maskUnits='userSpaceOnUse',x=132,y=25,width=1086,height=1448)
rect(mx,132,25,1086,1448,'url(#edgeX)')
my=add(defs,'mask',id='paperY',maskUnits='userSpaceOnUse',x=132,y=25,width=1086,height=1448)
rect(my,132,25,1086,1448,'url(#edgeY)')
paper=add(R,'g',id='original-illustration',mask='url(#paperY)')
image=add(paper,'image',x=132,y=25,width=1086,height=1448,preserveAspectRatio='xMidYMid meet',mask='url(#paperX)',data_art='original-visual-concept')
image.set('{'+X+'}href','data:image/png;base64,'+base64.b64encode(a.art.read_bytes()).decode())
# Shared heading pattern. Design sidebars use open dividers, no bounding rectangular crop.
L=add(R,'g',id='group-index')
Q=add(R,'g',id='quantitative-data')
def heading(g,x,y,title,end):
    circle(g,x+4,y-8,4,red)
    txt(g,x+18,y,title,22,ink,700,serif=True)
    line(g,x,y+13,end,y+13,gold,1.1)
heading(L,32,199,'章回人物索引',277)
txt(L,32,235,'按主要情节回目排序 · 对应画中G编号',13,muted)
x0=40;x=65;step=98;y0=261
line(L,x0,y0+10,x0,y0+10+11*step,teal,1.4)
for i,g in enumerate(groups):
    gid=g['证据组ID'];n=int(g['个体数_人']);s=int(g['主要情节起始回']);e=int(g['主要情节结束回']);y=y0+i*step
    col=red if gid=='G09' else teal
    circle(L,x0,y+10,5.5,col,data_group=gid,data_type='group-index-point')
    txt(L,x,y+8,gid,14,col,700)
    txt(L,277,y+8,chapter(s,e),14,col,600,'end',data_type='chapter-index-label',data_group=gid,data_start=s,data_end=e)
    txt(L,x,y+31,g['组名称'],20,ink,700,serif=True,data_group=gid)
    txt(L,x,y+51,f"{g['原形类别']} · {n}人 · {g['主要地点']}",14,body,500)
    txt(L,x,y+72,short[gid],14,body)
    if i<11:line(L,x,y+83,277,y+83,light,.65)
# Small direct identifiers sit in available paper pockets beside the free-form painting.
# They are locator labels, not encodings of the number of people or inferred attributes.
tags=add(R,'g',id='illustration-locators')
locations=[(322,281),(992,326),(333,429),(998,492),(327,611),(1001,730),
           (334,826),(994,875),(322,1028),(1003,1050),(327,1191),(1004,1304)]
for gid,(xx,yy) in zip(G,locations):
    col=red if gid=='G09' else teal
    rect(tags,xx-20,yy-12,40,19,'#F9F1EB',rx=9,fill_opacity='.94',stroke='#C9B89B',stroke_width='.65')
    txt(tags,xx,yy+2,gid,12,col,700,'middle',data_type='illustration-locator',data_group=gid)
# Right, A: two aligned, independent count encodings. Shared visual scale, explicit units.
heading(Q,1040,199,'双口径类别统计',1320)
txt(Q,1040,234,'实心：个体数（人）',14,body)
rect(Q,1180,223,13,10,teal)
txt(Q,1040,254,'空心：证据组数（组）',14,body)
rect(Q,1180,243,13,10,bg,stroke=teal,stroke_width=1.2)
bx=1129;unit=20
for k in (0,2,4,6,8):
    xp=bx+k*unit
    txt(Q,xp,278,str(k),13,muted,400,'middle')
    line(Q,xp,285,xp,616,light,.65 if k else 1.25)
for i,c in enumerate(cats):
    name=c['原形类别'];n=int(c['个体数_人']);gn=int(c['证据组数_组']);y=293+i*46
    col=red if name=='蛛形纲' else teal
    txt(Q,1040,y+20,name,16,ink,600)
    rect(Q,bx,y,unit*n,13,col,data_type='individual-bar',data_category=name,data_count=n)
    rect(Q,bx,y+17,unit*gn,11,'none',stroke=col,stroke_width=1.4,data_type='evidence-bar',data_category=name,data_count=gn)
    txt(Q,bx+unit*n+8,y+11,str(n),14,col,700)
    txt(Q,bx+unit*gn+8,y+28,str(gn),14,col,600)
txt(Q,1040,644,'蛛形纲：8人，其中7人为七蜘蛛精。',14,red,600)
txt(Q,1040,665,'按证据组计为2组，不是8份独立记载。',14,body)
# Right, B: one row per evidence group. Exact chapter coordinate. Category column connects A and B.
heading(Q,1040,717,'类别 × 主要情节回目',1320)
txt(Q,1040,752,'G编号与左侧条目对应',14,muted)
sx=1148;ex=1318;yaxis=775;axis_w=ex-sx
def xp(k):return sx+(k-1)*axis_w/99
txt(Q,1040,yaxis-1,'编号',13,muted)
txt(Q,1080,yaxis-1,'类别',13,muted)
for k in (1,25,50,75,100):
    xx=xp(k);txt(Q,xx,yaxis,str(k),12,muted,400,'middle')
    line(Q,xx,yaxis+8,xx,1109,light,.7)
for i,g in enumerate(groups):
    gid=g['证据组ID'];s=int(g['主要情节起始回']);e=int(g['主要情节结束回']);y=793+i*27
    col=red if gid=='G09' else teal
    txt(Q,1040,y+5,gid,14,col,600)
    txt(Q,1080,y+5,g['原形类别'],13,body)
    line(Q,sx,y,ex,y,light,.6)
    attrs=dict(data_group=gid,data_start=s,data_end=e)
    if s==e:circle(Q,xp(s),y,4.0,col,data_type='chapter-point',**attrs)
    else:line(Q,xp(s),y,xp(e),y,col,4.2,stroke_linecap='round',data_type='chapter-range',**attrs)
circle(Q,1044,1128,3.7,teal);txt(Q,1055,1133,'单回',13,body)
line(Q,1110,1128,1135,1128,teal,4.2,stroke_linecap='round');txt(Q,1143,1133,'起止回（非逐回出场）',13,body)
# Right, C: classify the researcher-assigned evidence basis, not appearance / strength.
heading(Q,1040,1190,'分类依据的两类口径',1320)
basis=lambda r: '身份归类' if r['分类证据性质'].startswith('身份归类') else '原形称谓'
assert all(r['分类证据性质'].startswith(('身份归类','依据原形称谓归类')) for r in people)
individual=collections.Counter(basis(r) for r in people)
groupbasis=collections.Counter(basis(z[0]) for z in bygroup.values())
assert all(len({basis(r) for r in z})==1 for z in bygroup.values())
assert individual=={'原形称谓':14,'身份归类':4} and groupbasis=={'原形称谓':8,'身份归类':4}
rect(Q,1040,1216,12,12,teal);txt(Q,1059,1227,'原形称谓归类',14,body)
rect(Q,1175,1216,12,12,gold);txt(Q,1194,1227,'身份归类',14,body)
for j,(count,cap,total) in enumerate([(individual,'18 个体',18),(groupbasis,'12 证据组',12)]):
    yy=1247+j*63;x=1040;w=280
    txt(Q,x,yy,cap,15,ink,600)
    for cat,col in [('原形称谓',teal),('身份归类',gold)]:
        val=count[cat];ww=w*val/total
        rect(Q,x,yy+9,ww,24,col,data_type='basis-bar',data_unit=cap,data_basis=cat,data_count=val)
        txt(Q,x+ww/2,yy+27,str(val),15,'#FFFDF7' if col==teal else ink,700,'middle');x+=ww
txt(Q,1040,1389,'身份归类包括：斑衣鳜婆、铁扇公主、',13,body)
txt(Q,1040,1409,'玉面公主、万圣公主。',13,body)
txt(Q,1040,1432,'此为研究者工作分类，不是生物学体系。',13,muted)
# Footer lower band as interpretive key; original picture remains source art, not evidence.
g=add(R,'g',id='notes')
line(g,32,1500,1320,1500,gold,1.1)
txt(g,32,1530,'图例及口径',18,ink,700,serif=True)
txt(g,32,1557,'选定样本：18个体 / 12证据组 / 7工作类别，并非全书女性精怪普查。七蜘蛛精编号仅作内部索引。',15,body)
txt(g,32,1581,'考据提炼依据《西游记》相关章回；中央画为原创审美转译，服饰色彩、造型和具体场景并非原著实录。',15,body)
txt(g,32,1605,'资料：维基文库《西游记》百回本 · 外貌考据 v0.2 · 人物与派生统计 v0.3',14,muted)
txt(g,1320,1605,'作者：刘淑娟',16,ink,600,'end')
# Logical invariants are derived from source, not image generation.
for n in R.iter():
    dt=n.get('data-type')
    if dt in ('individual-bar','evidence-bar'):
        assert float(n.get('width'))==unit*int(n.get('data-count')) and float(n.get('x'))==bx
    elif dt=='chapter-point':assert abs(float(n.get('cx'))-xp(int(n.get('data-start'))))<1e-7
    elif dt=='chapter-range':
        assert abs(float(n.get('x1'))-xp(int(n.get('data-start'))))<1e-7
        assert abs(float(n.get('x2'))-xp(int(n.get('data-end'))))<1e-7
counts=collections.Counter(n.get('data-type') for n in R.iter())
assert counts['individual-bar']==counts['evidence-bar']==7
assert counts['group-index-point']==counts['chapter-index-label']==counts['illustration-locator']==12
assert counts['chapter-point']+counts['chapter-range']==12
assert counts['basis-bar']==4
assert image.get('{'+X+'}href').split(',',1)[1]==base64.b64encode(a.art.read_bytes()).decode()
a.output.parent.mkdir(parents=True,exist_ok=True)
E.ElementTree(R).write(a.output,encoding='utf-8',xml_declaration=True)
print('PASS: 18 individuals, 12 groups, 7 categories, 7 spiders share G09; 14+4 individuals / 8+4 groups by evidence basis; 7+7 bars and 12 chapter marks exact; original image bytes identical.')
