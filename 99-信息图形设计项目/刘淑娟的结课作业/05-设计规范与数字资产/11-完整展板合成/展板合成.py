#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compose the three verified module SVGs at their frozen logical positions.
Usage: python 展板合成.py --project <project dir> --modules <10-data module dir> --output <path to SVG>
Requires Python 3, ImageMagick. Source art and module SVGs unchanged.
"""
import argparse,base64,csv,copy,math,subprocess
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
from functools import lru_cache
ap=argparse.ArgumentParser()
ap.add_argument('--project',type=Path,required=True)
ap.add_argument('--modules',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
a=ap.parse_args(); project=a.project.resolve(); mods=a.modules.resolve();out=a.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
ns='http://www.w3.org/2000/svg';xl='http://www.w3.org/1999/xlink';ET.register_namespace('',ns);ET.register_namespace('xlink',xl)
def tag(t): return '{'+ns+'}'+t
def ele(t,**kw):return ET.Element(tag(t),{k.replace('_','-'):str(v) for k,v in kw.items()})
def sub(parent,t,**kw):n=ele(t,**kw);parent.append(n);return n
def text(parent,x,y,s,size,fill,weight=400,anchor='start',family=None):
    n=sub(parent,'text',x=x,y=y,font_size=size,font_weight=weight,fill=fill,text_anchor=anchor)
    if family:n.set('font-family',family)
    n.text=s;return n
def line(parent,x1,y1,x2,y2,color,width=1):return sub(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width)
def readcsv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
data=project/'03-基础数据集';assets=project/'05-设计规范与数字资产';human=assets/'08-人物插画'/'独立人物';prop=assets/'09-原形与标志物插画'
people=readcsv(data/'人物原子化索引_v0.3.csv');group=readcsv(data/'图鉴组与回目派生索引_v0.3.csv');cats=readcsv(data/'原形类别派生统计_v0.3.csv');mp=readcsv(prop/'12组卡片资产映射_v0.2.csv')
assert (len(people),len(group),len(cats))==(18,12,7)
tokens={r['名称']:r['HEX'] for r in readcsv(assets/'色彩令牌表_v0.1.csv')}
bg=tokens['背景'];ink=tokens['标题及关键文字'];body=tokens['正文'];muted=tokens['脚注与关键引线'];stroke=tokens['装饰分隔线'];light=tokens['弱底线']
serif='Noto Serif CJK SC, Source Han Serif SC, Songti SC, SimSun, serif'
sans='Noto Sans CJK SC, Source Han Sans SC, Microsoft YaHei, PingFang SC, sans-serif'
# source asset paths chosen in authoritative mapping
imgs={}
for r in people:
    fid=r['人物ID']
    if fid=='F18':
        p=prop/next(m['人形图说明'] for m in mp if m['证据组']=='G12')
    else:
        matches=list(human.glob(fid+'-*.png'));assert len(matches)==1
        p=matches[0]
    imgs[fid]=p
for m in mp:
    gid=m['证据组'];imgs['A'+gid[1:]]=prop/m['原形或身份推荐图']
    if m['标志物ID']!='未明确':
        for pid,p in zip(m['标志物ID'].split('；'),m['标志物推荐图'].split('；')):imgs[pid]=prop/p
assert len(imgs)==42 and all(p.is_file() for p in imgs.values())
assert '修订图' in str(imgs['A02']) and '修订图' in str(imgs['P07']) and '修订图' in str(imgs['F18'])
@lru_cache(maxsize=None)
def pack(p,w,h):
    # Mechanical resize of already-authored source art only; retain original identity and aspect ratio.
    bits=subprocess.check_output(['magick',str(p),'-resize',f'{w}x{h}>','-strip','-quality','95','jpeg:-'])
    return 'data:image/jpeg;base64,'+base64.b64encode(bits).decode()
root=ele('svg',width=1000,height=1650,viewBox='0 0 1000 1650',role='img',aria_labelledby='poster-title poster-desc')
sub(root,'title',id='poster-title').text='西游异女录——《西游记》女妖图鉴'
sub(root,'desc',id='poster-desc').text='18位选定女性精怪，12个证据组，7个研究分类；人形、原形或身份、标志性物件和主要情节回目。'
sub(root,'style').text=f'text:not([font-family]){{font-family:{sans}}}text{{font-variant-numeric:tabular-nums}}'
sub(root,'rect',x=0,y=0,width=1000,height=1650,fill=bg)
# A restrained title masthead, with 3 clearly labelled comparable summary counts.
hdr=sub(root,'g',id='masthead')
text(hdr,40,78,'西游异女录',60,ink,700,family=serif)
text(hdr,42,111,'《西游记》女妖图鉴',25,ink,500)
text(hdr,42,134,'人形、原形／身份、标志物与主要情节回目',14,body)
line(hdr,532,36,532,121,stroke)
for i,(n,label) in enumerate([(18,'选定个体'),(12,'证据组'),(7,'工作类别')]):
    x=610+i*140
    text(hdr,x,79,str(n),48,ink,700,'middle',sans)
    text(hdr,x,105,label,16,body,500,'middle')
    if i<2:line(hdr,x+70,48,x+70,107,light)
text(hdr,750,133,'广义女性精怪选定样本，非全书总数',13,muted,400,'middle')
line(root,40,145,960,145,muted,1.2)
sources=[('A','A-原形类别分布_v0.1.svg',145,290),('B','B-十二组人物图鉴卡片_v0.1.svg',435,835),('C','C-主要情节回目时间轴_v0.1.svg',1270,370)]
for module,name,y,h in sources:
    sr=ET.parse(mods/name).getroot()
    assert sr.get('width')=='1000' and int(sr.get('height'))==h
    dst=sub(root,'g',id='module-'+module,transform=f'translate(0 {y})',data_module=module,data_height=h)
    # Skip duplicated SVG root background and metadata; source positions remain unchanged.
    for ch in sr:
        if ch.tag in {tag('title'),tag('desc'),tag('style')}:continue
        if ch.tag==tag('rect') and ch.get('x')=='0' and ch.get('y')=='0' and ch.get('width')=='1000':continue
        child=copy.deepcopy(ch)
        if module=='A' and child.tag==tag('text') and '18个体' in (child.text or ''):
            child.text='同一零基线 · 证据组数另列'
        if module=='A' and child.tag==tag('text') and '非全书女妖总数' in (child.text or ''):
            child.text='类别为研究者编码；蛛形纲8人中含七蜘蛛精，按组计2组。'
        # Footnote/cards retain their evidence payload. Improve thumbnail quality by re-embedding
        # from verified original artwork, 5x display bounds, without altering the source files.
        for im in child.iter(tag('image')):
            aid=im.get('data-asset');assert aid in imgs
            w,h2=float(im.get('width')),float(im.get('height'))
            im.set('{'+xl+'}href',pack(imgs[aid],math.ceil(w*5),math.ceil(h2*5)))
        dst.append(child)
    if module in ['A','B']:line(root,40,y+h,960,y+h,stroke,1)
# Explicit in-poster source line and course owner; detailed citations remain in repository.
line(root,40,1630,960,1630,light)
text(root,40,1643,'资料：维基文库《西游记》百回本相关章节 · 原著外貌考据 v0.2 · 人物索引 v0.3',12,muted)
text(root,960,1643,'课程项目：刘淑娟',12,muted,500,'end')
# Verify data survives composition.
allnodes=list(root.iter())
bars=[n for n in allnodes if n.get('data-type')=='category-bar'];assert len(bars)==7
assert [int(n.get('data-count')) for n in bars]==[int(r['个体数_人']) for r in cats]
assert all(float(n.get('x'))==315 and float(n.get('width'))==55*int(n.get('data-count')) and float(n.get('height'))==15 for n in bars)
gcount=[n for n in allnodes if n.get('data-type')=='group-count']
assert [int(n.get('data-count')) for n in gcount]==[int(r['证据组数_组']) for r in cats]
marks=[n for n in allnodes if n.get('data-type') in ('chapter-point','chapter-range')];assert len(marks)==12
gby={r['证据组ID']:r for r in group}
def xp(c):return 290+(c-1)*650/99
for n in marks:
    g=gby[n.get('data-group')];s=int(g['主要情节起始回']);e=int(g['主要情节结束回'])
    assert (int(n.get('data-start')),int(n.get('data-end')))==(s,e)
    if s==e:assert n.get('data-type')=='chapter-point' and abs(float(n.get('cx'))-xp(s))<1e-5
    else:assert n.get('data-type')=='chapter-range' and abs(float(n.get('x1'))-xp(s))<1e-5 and abs(float(n.get('x2'))-xp(e))<1e-5
cards=[n for n in allnodes if n.tag==tag('g') and n.get('data-group')];assert len(cards)==12 and {n.get('data-group') for n in cards}==set(gby)
for n in cards:
    r=next(ch for ch in n if ch.tag==tag('rect'))
    assert (r.get('width'),r.get('height'))==('294','181')
assert len([n for n in allnodes if n.get('data-type')=='spider-unit'])==7
imgids=[n.get('data-asset') for n in root.iter(tag('image'))]
assert len(imgids)==42 and set(imgids)==set(imgs)
ET.ElementTree(root).write(out,encoding='utf-8',xml_declaration=True)
print('PASS: 1000×1650, 3 frozen modules, 7 exact bars + group counts, 12 equal cards + 42 mapped images, 7 spider units, 12 exact chapter marks. Corrected assets included.')
