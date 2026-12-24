#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage 09 technical legibility refinement, not human wheel scoring.
python 展板精修与核验.py --input <v0.1.svg> --output <v0.2.svg>
"""
import argparse,collections,math
from pathlib import Path
from xml.etree import ElementTree as ET
ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
ns='http://www.w3.org/2000/svg';xl='http://www.w3.org/1999/xlink';ET.register_namespace('',ns);ET.register_namespace('xlink',xl)
def tg(t):return '{'+ns+'}'+t
def nodes(r,t):return list(r.iter(tg(t)))
r=ET.parse(a.input).getroot();assert r.get('viewBox')=='0 0 1000 1650'
def fs(t):return float(t.get('font-size'))
def snapshot(r):
    result={}
    for n in r.iter():
        typ=n.get('data-type')
        if typ in ('category-bar','group-count','chapter-point','chapter-range','spider-unit'):
            result.setdefault(typ,[]).append(tuple(sorted(n.attrib.items())))
    return result
before=snapshot(r)
images_before={n.get('data-asset'):n.get('{'+xl+'}href') for n in nodes(r,'image')}
cards=[n for n in nodes(r,'g') if n.get('data-group')]
assert len(cards)==12
counts0=collections.Counter(fs(t) for t in nodes(r,'text'))
# Give nearly all card labels at least 14 logical px. Compact, auxiliary type labels and
# the two-prop captions use 13–13.5 to avoid collisions inside a frozen 294×181 card.
for card in cards:
    gid=card.get('data-group')
    for t in nodes(card,'text'):
        old=fs(t);x=float(t.get('x'));y=float(t.get('y'));s=t.text or ''
        if old>=14:continue
        new=14
        if y==133 or y==145 or y==148 or s=='1点=1人':new=13.0 if y!=145 else 13.5
        t.set('font-size',str(new))
        if y==133:t.set('y','135')
        if y==148:t.set('y','149')
        if y==62:t.set('y','63')
    if gid=='G09':
        # Add an explicit shared evidence qualifier without changing the count.
        for t in nodes(card,'text'):
            if (t.text or '')=='群体：蛾眉翠袖':t.text='共用证据：蛾眉翠袖'
# Enlarge small module and timeline labels without moving data marks. Keep footer safely within board.
for t in nodes(r,'text'):
    if t in [x for c in cards for x in nodes(c,'text')]:continue
    old=fs(t);s=t.text or ''
    if old<14:
        if s.startswith('资料：') or s.startswith('课程项目：'):
            t.set('font-size','13');t.set('y','1643')
        elif s=='人形与图符不编码数量；“未明确”表示本轮无充分依据。':t.set('font-size','13')
        else:t.set('font-size','14')
    if s.startswith('课程项目：'):t.text='作者：刘淑娟'
    if s=='《西游记》女妖图鉴':t.set('font-size','26')
# Preserve semantic data and all source image payloads, IDs and transforms exactly.
after=snapshot(r)
assert before==after,'data geometry changed'
assert images_before=={n.get('data-asset'):n.get('{'+xl+'}href') for n in nodes(r,'image')}
counts1=collections.Counter(fs(t) for t in nodes(r,'text'))
for c in cards:
    rect=next(n for n in c if n.tag==tg('rect'))
    assert (rect.get('width'),rect.get('height'))==('294','181')
assert len(images_before)==42
a.output.parent.mkdir(parents=True,exist_ok=True)
ET.ElementTree(r).write(a.output,encoding='utf-8',xml_declaration=True)
print('v0.1 font-size counts',dict(sorted(counts0.items())))
print('v0.2 font-size counts',dict(sorted(counts1.items())))
print('PASS: data marks identical, 42 artwork payloads identical, 12 card sizes retained; no scores generated.')
