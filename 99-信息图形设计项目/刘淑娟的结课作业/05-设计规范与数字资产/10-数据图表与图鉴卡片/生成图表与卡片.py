#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate exact SVG data charts and card module. Run in repo with:
python 生成图表与卡片.py --project /path/to/刘淑娟的结课作业 --output /path/to/new/output
Requires Python 3 and ImageMagick (only resamples existing authored assets for SVG previews).
PNG previews can be generated separately with Inkscape. Source PNGs are never modified.
"""
import argparse, base64, csv, math, subprocess
from pathlib import Path
from html import escape
from collections import Counter
from functools import lru_cache
import xml.etree.ElementTree as ET

ap=argparse.ArgumentParser()
ap.add_argument('--project',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
a=ap.parse_args(); root=a.project.resolve(); out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
data=root/'03-基础数据集'; assets=root/'05-设计规范与数字资产'; humans=assets/'08-人物插画'/'独立人物'; prop=assets/'09-原形与标志物插画'
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
cat=rows(data/'原形类别派生统计_v0.3.csv')
groups=rows(data/'图鉴组与回目派生索引_v0.3.csv')
people=rows(data/'人物原子化索引_v0.3.csv')
mapping={r['证据组']:r for r in rows(prop/'12组卡片资产映射_v0.2.csv')}
tokens={r['名称']:r['HEX'] for r in rows(assets/'色彩令牌表_v0.1.csv')}
bg=tokens['背景']; ink=tokens['标题及关键文字']; body=tokens['正文']; accent=tokens['重点数据']; green=tokens['一般数据']; muted=tokens['脚注与关键引线']; line=tokens['装饰分隔线']; faint=tokens['弱底线']
byid={g['证据组ID']:g for g in groups}
assert len(people)==18 and len(groups)==12 and len(cat)==7
assert len({p['人物ID'] for p in people})==18 and len(byid)==12 and set(mapping)==set(byid)
pc=Counter(p['原形类别'] for p in people); gc=Counter(g['原形类别'] for g in groups); gpc=Counter(p['证据组ID'] for p in people)
for c in cat: assert (int(c['个体数_人']),int(c['证据组数_组']))==(pc[c['原形类别']],gc[c['原形类别']])
for g in groups: assert int(g['个体数_人'])==gpc[g['证据组ID']] and 1<=int(g['主要情节起始回'])<=int(g['主要情节结束回'])<=100
assert sum(pc.values())==18 and sum(gc.values())==12
font='Noto Sans CJK SC, Microsoft YaHei, PingFang SC, sans-serif'
serif='Noto Serif CJK SC, Songti SC, SimSun, serif'
def txt(x,y,s,size=16,color=ink,weight=400,anchor='start',family=None,**kwargs):
    extras=' '.join(f'{k.replace("_","-")}="{escape(str(v),quote=True)}"' for k,v in kwargs.items())
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}"'+(f' font-family="{family}"' if family else '')+f' {extras}>{escape(str(s))}</text>'
def rect(x,y,w,h,fill,stroke=None,rx=0,**kwargs):
    extras=' '.join(f'{k.replace("_","-")}="{escape(str(v),quote=True)}"' for k,v in kwargs.items())
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="1"' if stroke else '')+f' {extras}/>'
def ln(x1,y1,x2,y2,stroke=line,width=1,cap='butt',**kwargs):
    extras=' '.join(f'{k.replace("_","-")}="{escape(str(v),quote=True)}"' for k,v in kwargs.items())
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="{cap}" {extras}/>'
def circ(x,y,r,fill,**kwargs):
    extras=' '.join(f'{k.replace("_","-")}="{escape(str(v),quote=True)}"' for k,v in kwargs.items())
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extras}/>'
def svg(w,h,title,desc,parts):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><style>text:not([font-family]){{font-family:{font}}}text{{font-variant-numeric:tabular-nums}}</style>{rect(0,0,w,h,bg)}'+''.join(parts)+'</svg>\n'
def save(name,w,h,title,desc,parts):
    path=out/(name+'.svg');path.write_text(svg(w,h,title,desc,parts),encoding='utf-8');return path
def header(title,sub=None):
    p=[txt(40,41,title,26,ink,700,family=serif)]
    if sub:p.append(txt(960,39,sub,13,muted,400,'end'))
    return p
@lru_cache(maxsize=None)
def imgdata(path,maxw,maxh):
    # Keep original files untouched. Raster thumbnails are compressed only for embedded SVG artwork.
    b=subprocess.check_output(['magick',str(path),'-resize',f'{maxw}x{maxh}>','-strip','-quality','93','jpeg:-'])
    return 'data:image/jpeg;base64,'+base64.b64encode(b).decode()
def img(path,x,y,w,h,ident=None):
    assert path.is_file(),path
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" xlink:href="{imgdata(path,math.ceil(w*3),math.ceil(h*3))}"'+(f' data-asset="{escape(ident)}"' if ident else '')+'/>'
def chapter(g):
    s,e=g['主要情节起始回'],g['主要情节结束回']
    return s+'回' if s==e else s+'–'+e+'回'
def hum(fid):
    if fid=='F18':return prop/mapping['G12']['人形图说明']
    pp=list(humans.glob(fid+'-*.png'));assert len(pp)==1,(fid,pp);return pp[0]
def pfiles(gid):
    m=mapping[gid]
    if m['标志物ID']=='未明确':return []
    return list(zip(m['标志物ID'].split('；'),[prop/p for p in m['标志物推荐图'].split('；')]))
# Display labels are abbreviated from confirmed evidence, not extra data.
origin={
'G01':('本相','骷髅骨骸','原著：少女柳眉杏眼','据27回'),
'G02':('本相','九尾狐狸','原著：雪鬓白帕','据34回'),
'G03':('推断','鳜鱼类','容貌：未明确','据48、49回'),
'G04':('本相','蝎子','原著：纤指','据55回'),
'G05':('身份','罗刹女','原著：团花手帕','据59、61回'),
'G06':('身份','狐王之女','原著：高髻翠袖','据60、61回'),
'G07':('身份','龙王之女','原著：容貌美丽','据62、63回'),
'G08':('本相','杏树','原著：浅红裙','据64回'),
'G09':('本相','七只蜘蛛','群体：蛾眉翠袖','据72、73回'),
'G10':('本相','白面狐狸','原著：容貌娇俊','据78、79回'),
'G11':('称谓','金鼻白毛鼠','原著：云髻绿比甲','据80、82、83回'),
'G12':('本相','月宫玉兔','原著：钗环首饰','据93、95回')}
propnames={
'P01':('青砂罐','剧情物件'),'P02':('绿瓷瓶','剧情物件'),'P03':('幌金绳','法宝'),'P04':('三股钢叉','兵器'),
'P05':('芭蕉扇','法宝'),'P06':('香兰','识别物'),'P07':('九叶灵芝草','剧情物件'),'P08':('杏花枝','识别物'),
'P09':('蛛丝','能力关联'),'P10':('绿花比甲','服饰识别'),'P11':('羊脂玉捣药杵','器物／兵器'),'P12':('绣球','剧情物件')}
# A: common zero and 55 logical px per person; group count is separate.
p=header('A　原形与身份类别','18个体　/　12证据组　/　7工作类别')
p+=[txt(315,60,'个体数（人）',14,muted),txt(900,60,'证据组数（组）',14,muted,400,'middle')]
for n in range(0,9,2):
    x=315+n*55;p+=[txt(x,80,n,13,muted,400,'middle'),ln(x,84,x,251,muted if n==0 else faint)]
for i,c in enumerate(cat):
    y=86+i*24;n=int(c['个体数_人']);g=int(c['证据组数_组']);color=accent if c['原形类别']=='蛛形纲' else green
    p+=[txt(40,y+14,c['原形类别'],17,ink,500),rect(315,y,n*55,15,color,data_type='category-bar',data_category=c['原形类别'],data_count=n),txt(315+n*55+10,y+14,n,16,color,600),txt(900,y+14,g,16,ink,500,'middle',data_type='group-count',data_count=g)]
p+=[txt(40,274,'类别为研究者编码；蛛形纲8人含七蜘蛛精，按组计2组。非全书女妖总数。',14,muted)]
save('A-原形类别分布_v0.1',1000,290,'原形与身份类别分布','横条是人数，独立右列是组数，七个分类。',p)
# C: chapter timeline from 1 to 100; line endpoints are exact linear positions.
p=header('C　主要情节回目索引','1–100回　｜　按证据组排列')
x0,x1=290,940
def xpos(n):return x0+(n-1)*(x1-x0)/99
for n in [1,20,40,60,80,100]:
    x=round(xpos(n),6);p+=[ln(x,67,x,306,faint if n not in [1,100] else line),txt(x,61,n,13,muted,400,'middle')]
p+=[ln(x0,67,x1,67,muted)]
for i,g in enumerate(groups):
    y=83+i*20;gid=g['证据组ID'];s=int(g['主要情节起始回']);e=int(g['主要情节结束回']);xs=round(xpos(s),6);xe=round(xpos(e),6)
    p+=[txt(40,y+5,gid,12,muted),txt(82,y+5,g['组名称'],15,ink,500),ln(x0,y,x1,y,faint,0.7)]
    if s==e:p+=[circ(xs,y,4.5,green,data_type='chapter-point',data_group=gid,data_start=s,data_end=e)]
    else:p+=[ln(xs,y,xe,y,green,5,'round',data_type='chapter-range',data_group=gid,data_start=s,data_end=e)]
    # Label left of every mark to keep late groups within boundary.
    p+=[txt(xs-10,y+5,chapter(g),13,body,500,'end')]
p+=[circ(46,324,4.5,green),txt(60,329,'单回',13,muted),ln(124,324,153,324,green,5,'round'),txt(164,329,'主要情节起止回',13,muted),txt(40,352,'区间仅表示主要情节的起止回，不保证其间每回均出现；不表示出场频率。',14,muted)]
save('C-主要情节回目时间轴_v0.1',1000,370,'主要情节回目线性索引','横坐标从第1回到100回；12组起止回据定稿数据。',p)
# D: relationship matrix, not an exhaustive list of novel props.
p=header('人物与标志物关联','12证据组　·　12项已选图符')
p+=[txt(40,64,'按人物组查阅；图符仅作识别，器物／服饰／能力关联均注明性质。',15,muted)]
p+=[rect(40,79,920,34,faint,rx=3),txt(52,102,'证据组 / 人物',14,ink,600),txt(334,102,'标志性物件及性质',14,ink,600)]
for i,g in enumerate(groups):
    gid=g['证据组ID'];y=117+i*59;pf=pfiles(gid)
    p+=[ln(40,y+57,960,y+57,faint),txt(52,y+18,gid,12,muted),txt(52,y+40,g['组名称'],18,ink,500)]
    # use only the evidence-linked images; missing groups are explicitly unknown.
    if not pf:p+=[txt(334,y+32,'未明确（不虚构标志物）',16,muted)]
    for j,(pid,path) in enumerate(pf):
        x=334+j*292;name,typ=propnames[pid]
        p+=[img(path,x,y+3,74,50,pid),txt(x+84,y+23,name,16,ink,600),txt(x+84,y+44,pid+' · '+typ,13,muted)]
p+=[txt(40,848,'12件为本项目选定识别资产，不是全书器物数量；G03、G10为未明确，非“没有”。',14,muted)]
save('D-人物与标志物关联_v0.1',1000,866,'人物与标志物关联矩阵','12个证据组与12项选定图符，2组代表物未明确。',p)
# B: 12 equal cards; categories adjacency follows frozen low-fidelity reading order.
order=['G04','G09','G02','G06','G10','G11','G12','G03','G08','G01','G07','G05']
assert set(order)==set(byid)
p=header('B　人物目录','原著＝文本提炼　编码＝研究归类　图像＝原创转译')
p+=[txt(960,58,'人形与图符不编码数量；“未明确”表示本轮无充分依据。',12,muted,400,'end')]
for j,gid in enumerate(order):
    g=byid[gid];x=40+(j%3)*313;y=66+(j//3)*194;count=int(g['个体数_人'])
    p.append(f'<g data-group="{gid}" transform="translate({x} {y})">')
    p+=[rect(0,0,294,181,bg,line,5),txt(10,23,g['组名称'],18 if len(g['组名称'])>=7 else 20,ink,700),txt(284,21,gid,12,muted,500,'end'),txt(10,41,f"{g['原形类别']} · {count}人 · {chapter(g)}",14,body,500),ln(10,47,284,47,faint)]
    ids=[r['人物ID'] for r in people if r['证据组ID']==gid]
    if gid=='G09':
        for k,fid in enumerate(ids):
            # 4 + 3 in two rows; all seven complete figures, no visual claim of individual original traits.
            rr=0 if k<4 else 1;cc=k if k<4 else k-4;xx=9+(cc*27)+(0 if rr==0 else 13.5);yy=50+rr*49
            p.append(img(hum(fid),xx,yy,26,48,fid))
    else:p.append(img(hum(ids[0]),10,49,110,104,ids[0]))
    typ,oname,evidence,source=origin[gid]
    opath=prop/mapping[gid]['原形或身份推荐图']
    p+=[img(opath,124,50,53,35,'A'+gid[1:]),txt(181,62,typ,11,muted),txt(181,80,oname,13.5,ink,600),txt(124,99,evidence,13,body)]
    pf=pfiles(gid)
    if not pf:
        p+=[txt(124,122,'标志物：未明确',13,muted),txt(124,139,'献策：结冰' if gid=='G03' else '逃走时手中无兵器',12,body)]
    elif len(pf)==1:
        pid,path=pf[0];name,pt=propnames[pid]
        p+=[img(path,124,104,48,31,pid),txt(176,119,name,12.8,ink,500),txt(176,133,pt,10.5,muted)]
    else:
        for k,(pid,path) in enumerate(pf):
            xx=124+k*80;name,pt=propnames[pid]
            if pid=='P11':name='白玉捣药杵'
            p+=[img(path,xx+15,103,49,29,pid),txt(xx+40,145,name,11.3,ink,500,'middle')]
    if gid=='G06':p.append(txt(124,148,'另称：玉面狸精',11,muted))
    if gid=='G09':
        for k in range(7):p.append(circ(128+k*10,146,3.3,green,data_type='spider-unit'))
        p.append(txt(202,150,'1点=1人',10.5,muted))
    p+=[ln(10,155,284,155,faint),txt(10,172,g['主要地点'],12.5,muted),txt(284,172,source,12,muted,400,'end'),'</g>']
save('B-十二组人物图鉴卡片_v0.1',1000,835,'西游异女录·人物目录','12等面积人物卡，18个人形，七蜘蛛精共享证据组；每卡包含人物、身份/原形、证据、标志物、地点及回目。',p)
# Validate actual SVG geometry and asset IDs rather than just data input.
ns={'s':'http://www.w3.org/2000/svg'}
def parse(n):return ET.parse(out/(n+'.svg')).getroot()
A=parse('A-原形类别分布_v0.1');bars=A.findall('.//s:rect[@data-type="category-bar"]',ns)
assert len(bars)==7 and all(float(b.attrib['x'])==315 and float(b.attrib['width'])==55*int(b.attrib['data-count']) and float(b.attrib['height'])==15 for b in bars)
assert [int(b.attrib['data-count']) for b in bars]==[int(c['个体数_人']) for c in cat]
C=parse('C-主要情节回目时间轴_v0.1');marks=[x for x in C.iter() if x.get('data-type') in ('chapter-point','chapter-range')];assert len(marks)==12
for e in marks:
    gid=e.get('data-group');g=byid[gid];s=int(g['主要情节起始回']);t=int(g['主要情节结束回'])
    assert int(e.get('data-start'))==s and int(e.get('data-end'))==t
    if s==t:assert e.get('data-type')=='chapter-point' and abs(float(e.get('cx'))-xpos(s))<1e-5
    else:assert e.get('data-type')=='chapter-range' and abs(float(e.get('x1'))-xpos(s))<1e-5 and abs(float(e.get('x2'))-xpos(t))<1e-5
B=parse('B-十二组人物图鉴卡片_v0.1');ident=[x.get('data-asset') for x in B.findall('.//s:image',ns)]
assert len(ident)==42 and len(set(ident))==42 # 18 persons + 12 forms + 12 prop icons
assert len(B.findall('.//s:g[@data-group]',ns))==12 and len(B.findall('.//s:circle[@data-type="spider-unit"]',ns))==7
D=parse('D-人物与标志物关联_v0.1');assert len(D.findall('.//s:image',ns))==12
print('PASS: 7 exact bars; 12 exact timeline marks; 12 equal cards with all 18 persons and 24 icon assets; 7 counting points; 12 relation icons; 2 explicitly unknown groups.')
